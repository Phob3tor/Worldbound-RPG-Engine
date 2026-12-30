"""Owner-local restyling. Shared module art is handled by art_direction."""
import copy
import secrets
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel
from sqlalchemy import select,func
from .db import Account,Character,Entry,Job,Media,Session,get_db,uid,now
from .auth import account
from .content import current_pack,active_module_id
from .generation_settings import normalize_generation_settings
from .jobs import queue_lock,update,graph_for
from .gear_rules import gear_lock
from .flux import queue_limit,graph_metadata,image_client,wait_image,download_image,release_after_image
from .art_direction import image_settings
from .comfy import extract_output,WorkflowError
from .media import store_image

router=APIRouter(prefix="/api/art-direction/private")
KINDS=("private_character","private_gear","private_avatar")

def _entity(db,a,kind,key):
    if kind=="private_avatar":
        return a if key==a.id else None
    if kind=="private_character":
        o=db.get(Character,key)
        return o if o and o.owner==a.id and not o.deleted else None
    if kind=="private_gear":
        o=db.get(Entry,key)
        return o if o and o.owner==a.id and o.kind=="gear" else None
    return None

def _parts(o,kind):
    if kind=="private_character":return o.portrait,o.state
    if kind=="private_gear":return o.data.get("image"),o.data
    return o.settings.get("avatar"),o.settings

def _generated(db,a,o,kind,mid,info):
    if not mid:return False
    if info.get("private_art_manual"):return False
    if info.get("private_art_current",{}).get("id")==mid:return True
    if kind=="private_gear":
        return bool(info.get("generation",{}).get("portrait_style") or info.get("generation",{}).get("portrait_hash"))
    # Known successful jobs provide reliable evidence for old releases.
    if db.scalar(select(Job.id).where(Job.owner==a.id,Job.status=="complete",Job.result["portrait"].as_string()==mid).limit(1)):return True
    return False

def private_targets(db,a,include_missing=False,replace_manual=False):
    candidates=[("private_character",o.id,o) for o in db.scalars(select(Character).where(Character.owner==a.id,Character.deleted.is_(False)))]
    candidates += [("private_gear",o.id,o) for o in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear"))]
    candidates += [("private_avatar",a.id,a)]
    out=[]
    for kind,key,o in candidates:
        mid,info=_parts(o,kind)
        if (mid and (replace_manual or _generated(db,a,o,kind,mid,info))) or (not mid and include_missing):
            out.append({"kind":kind,"key":key,"source":mid})
    return out

def _job(db,a,target,plan_id):
    return db.scalar(select(Job).where(Job.owner==a.id,Job.payload["private_art_plan"].as_string()==plan_id,
                   Job.payload["private_art_kind"].as_string()==target["kind"],Job.payload["private_art_key"].as_string()==target["key"]).order_by(Job.created.desc()).limit(1))

def private_target_status(db,a,target,plan_id):
    j=_job(db,a,target,plan_id)
    if not j:return "pending"
    if j.status=="cancelled":return "skipped"
    if j.status=="complete" and not j.result.get("applied"):return "skipped"
    return j.status

def queue_private_target(db,a,target,settings,plan_id):
    kind,key=target["kind"],target["key"]
    existing=_job(db,a,target,plan_id)
    if existing:return existing.status
    o=_entity(db,a,kind,key)
    if not o:return "skipped"
    current,info=_parts(o,kind)
    if current!=target.get("source"):return "skipped"
    pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(("queued","running"))))
    if pending>=queue_limit(settings):return "busy"
    for j in db.scalars(select(Job).where(Job.owner==a.id,Job.status.in_(("queued","running")))):
        if j.payload.get("private_art_key")==key or (kind=="private_character" and j.payload.get("target")==key) or (kind=="private_avatar" and j.payload.get("profile_avatar")):return "busy"
    if kind=="private_gear" and info.get("generation",{}).get("status") in ("queued","running"):return "busy"
    payload={"private_art_plan":plan_id,"private_art_kind":kind,"private_art_key":key,"source_image":current,
             "test":True,"queue_hidden":True,"generation":"portrait","module_id":a.module_id,
             "settings":copy.deepcopy(normalize_generation_settings(settings)),"content_pack":copy.deepcopy(current_pack())}
    if kind=="private_character":payload["base"]=copy.deepcopy(info)
    elif kind=="private_gear":payload["gear"]=copy.deepcopy(info)
    else:
        previous=db.scalar(select(Job).where(Job.owner==a.id,Job.status=="complete",Job.result["portrait"].as_string()==current,Job.payload["profile_avatar"].as_boolean().is_(True)).order_by(Job.created.desc()).limit(1)) if current else None
        payload["subject"]=info.get("private_art_current",{}).get("subject") or (previous.payload.get("subject","") if previous else "")
        payload["base"]={"seed":info.get("private_art_current",{}).get("metadata",{}).get("seed") or (previous.payload["base"]["seed"] if previous else secrets.randbelow(2147483648))}
    db.add(Job(id=uid(),owner=a.id,payload=payload,result={}))
    db.flush()
    return "queued"

def private_control(db,a,plan_id,action):
    rows=db.scalars(select(Job).where(Job.owner==a.id,Job.payload["private_art_plan"].as_string()==plan_id))
    changed=0
    for j in rows:
        if action=="pause" and j.status=="queued":j.status=j.step="paused"
        elif action=="resume" and j.status=="paused":j.status=j.step="queued"
        elif action=="cancel" and j.status in ("paused","queued"):j.status=j.step="cancelled"
        else:continue
        j.updated=now();changed+=1
    db.flush()
    return changed


def _set(o,kind,mid,info):
    if kind=="private_character":o.portrait=mid;o.state=info
    elif kind=="private_gear":o.data={**info,"image":mid}
    else:o.settings={**info,"avatar":mid}

def _variant(mid,info,kind):
    if not mid:return None
    v=info.get("private_art_current",{})
    if v.get("id")==mid:return copy.deepcopy(v)
    meta=info.get("generation",{}).get("portrait" if kind=="private_character" else "portrait_metadata",{})
    return {"id":mid,"metadata":copy.deepcopy(meta),"created":now(),"manual":bool(info.get("private_art_manual"))}

def _apply(o,kind,new):
    old,info=_parts(o,kind);info=copy.deepcopy(info)
    history=[v for v in info.get("private_art_history",[]) if v.get("id") not in (new["id"],old)]
    if old and old!=new["id"]:history.append(_variant(old,info,kind))
    info["private_art_history"]=history
    info["private_art_current"]=copy.deepcopy(new)
    info["private_art_manual"]=bool(new.get("manual"))
    _set(o,kind,new["id"],info)

async def execute_private(id,owner,payload,result):
    kind=payload["private_art_kind"];s=payload["settings"]
    try:
        if kind=="private_character":
            category="character_portrait";effective=image_settings(s,category)
            _,p,g,_=graph_for(s,payload["base"],"portrait")
        elif kind=="private_gear":
            from .gear_generation import graph_for as gear_graph
            category="equipment";effective=image_settings({**s,"height":s.get("width",256)},category)
            _,p,g,_=gear_graph(s,payload["gear"],"portrait")
        else:
            from .profile_avatar import avatar_graph
            category="profile_picture";size=min(s.get("width",256),s.get("height",256))
            effective=image_settings({**s,"width":size,"height":size},category)
            p,g,_=avatar_graph(s,payload)
        cl=image_client(effective)
        result["metadata"]=graph_metadata(p,g,effective)
        if not result.get("portrait"):
            outputs=await wait_image(cl,g,effective,result,
                  persist=lambda patch,step:update(id,step="restyle: "+step,result=result),
                  progress=lambda step:update(id,step="restyle: "+step))
            raw=await download_image(cl,extract_output(outputs,p),effective)
            with Session() as db:
                j=db.get(Job,id)
                if not j or j.status=="cancelled":return
                result["portrait"]=store_image(db,owner,raw,"worldbound-restyle",quality=effective.get("jpeg_quality",80),format=effective.get("output_format","jpeg"),compression=effective.get("image_compression",True))
                j.result=copy.deepcopy(result);db.commit()
            await release_after_image(cl,effective)
        with queue_lock,gear_lock,Session() as db:
            j=db.get(Job,id);a=db.get(Account,owner)
            if not j or not a or j.status=="cancelled":return
            o=_entity(db,a,kind,payload["private_art_key"])
            result["applied"]=bool(o and _parts(o,kind)[0]==payload.get("source_image"))
            if result["applied"]:
                _apply(o,kind,{"id":result["portrait"],"metadata":result["metadata"],"created":now(),**({"subject":payload["subject"]} if kind=="private_avatar" else {})})
            j.result=copy.deepcopy(result);j.status=j.step="complete";j.updated=now();db.commit()
    except Exception as e:
        update(id,status="failed",step="failed",result=result,error=str(e)[:2000])

def _variants(db,a,o,kind):
    mid,info=_parts(o,kind)
    return {"current":mid,"variants":[x for x in [*info.get("private_art_history",[]),_variant(mid,info,kind)] if x and (m:=db.get(Media,x["id"])) and m.owner==a.id]}

@router.get("/{kind}/{key}")
def variants(kind:str,key:str,db=Depends(get_db),a:Account=Depends(account)):
    o=_entity(db,a,kind,key)
    if not o:raise HTTPException(404,"Asset not found")
    return _variants(db,a,o,kind)

class SelectVariant(BaseModel):
    id:str

@router.post("/{kind}/{key}/select")
def choose_variant(kind:str,key:str,c:SelectVariant,db=Depends(get_db),a:Account=Depends(account)):
    with queue_lock,gear_lock:
        o=_entity(db,a,kind,key)
        if not o:raise HTTPException(404,"Asset not found")
        v=next((v for v in _variants(db,a,o,kind)["variants"] if v["id"]==c.id),None)
        if not v:raise HTTPException(404,"Variant not found")
        if _parts(o,kind)[0]!=c.id:_apply(o,kind,v);db.commit()
        return _variants(db,a,o,kind)
