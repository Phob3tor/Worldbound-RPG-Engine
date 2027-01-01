"""Owner-local restyling. Shared module art is handled by art_direction."""
import copy
import secrets
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from typing import Literal
from sqlalchemy import select,func
from .db import Account,Character,Entry,Job,Media,Session,get_db,uid,now
from .auth import account
from .content import current_pack,active_module_id
from .generation_settings import normalize_generation_settings
from .jobs import queue_lock,update,graph_for
from .gear_rules import gear_lock
from .flux import queue_limit,graph_metadata,image_client,wait_image,download_image,release_after_image
from .art_direction import image_settings,freeze_policy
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

def current_portrait_seed(db,a,o):
    """Use actual recorded seed of current picture, not character identity seed.
    Old releases may have recorded the seed only in a completed job result.
    """
    info=o.state;mid=o.portrait
    candidates=[]
    current=info.get("private_art_current",{})
    if current.get("id")==mid:candidates.append(current.get("metadata",{}))
    previous=db.scalar(select(Job).where(Job.owner==a.id,Job.status=="complete",Job.result["portrait"].as_string()==mid).order_by(Job.updated.desc()).limit(1)) if mid else None
    if previous:
        m=previous.result.get("metadata",{});candidates.append(m.get("portrait",m))
    if not info.get("private_art_manual"):candidates.append(info.get("generation",{}).get("portrait",{}))
    for meta in candidates:
        if not isinstance(meta,dict):continue
        seed=meta.get("seed",meta.get("parameters",{}).get("seed"))
        if type(seed) is int and 0<=seed<=2**53-1:return seed
    seed=info.get("seed",0)
    return seed if type(seed) is int and 0<=seed<=2**53-1 else 0


def selected_seed(db,a,o,mode):
    old=current_portrait_seed(db,a,o)
    if mode=="original":return old
    new=secrets.randbelow(2147483648)
    return (new+1)%2147483648 if new==old else new

def queue_private_target(db,a,target,settings,plan_id,*,show_queue=False,seed_mode=None):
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
             "test":True,"queue_hidden":not show_queue,"generation":"portrait","module_id":a.module_id,
             "settings":freeze_policy(normalize_generation_settings(settings)),"content_pack":copy.deepcopy(current_pack())}
    if kind=="private_character":
        payload["base"]=copy.deepcopy(info)
        if show_queue:payload["target"]=key
        if seed_mode:payload["settings"]["_portrait_seed_override"]=target["image_seed"] if type(target.get("image_seed")) is int else selected_seed(db,a,o,seed_mode)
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
    if v.get("id")==mid:out=copy.deepcopy(v)
    else:
        meta=info.get("generation",{}).get("portrait" if kind=="private_character" else "portrait_metadata",{})
        out={"id":mid,"metadata":copy.deepcopy(meta),"created":now(),"manual":bool(info.get("private_art_manual"))}
    if kind=="private_character":
        from .identity_rules import enabled,variant_descriptor
        if enabled() and "costume" not in out:out["costume"]=variant_descriptor(info,out)
    return out

def _apply(o,kind,new):
    old,info=_parts(o,kind);info=copy.deepcopy(info)
    if kind=="private_character":
        from .identity_rules import enabled,active_costume,costume_definition
        if enabled() and "costume" not in new:
            new=copy.deepcopy(new)
            new["costume"]=costume_definition(info,"custom","Manually supplied portrait; preserve the wearer's physical identity",name="Manual portrait") if new.get("manual") else copy.deepcopy(active_costume(info))
    history=[v for v in info.get("private_art_history",[]) if v.get("id") not in (new["id"],old)]
    if old and old!=new["id"]:history.append(_variant(old,info,kind))
    info["private_art_history"]=history
    info["private_art_current"]=copy.deepcopy(new)
    info["private_art_manual"]=bool(new.get("manual"))
    _set(o,kind,new["id"],info)

def _alternative_form(state):
    from .narrative_identity import validate_state
    try:validate_state(state)
    except ValueError:return None
    return state.get("narrative_identity",{}).get("alternative_form")

class AlternativePortrait(BaseModel):
    replace:bool=False

@router.get("/alternative-portrait/{character_id}")
def alternative_portrait_status(character_id:str,db=Depends(get_db),a:Account=Depends(account)):
    o=_entity(db,a,"private_character",character_id)
    if not o:raise HTTPException(404,"Character not found")
    form=_alternative_form(o.state)
    if not form:raise HTTPException(422,"No authored alternate appearance")
    current=o.state.get("alternative_portraits",{}).get(form)
    if current and not (m:=db.get(Media,current)):current=None
    if current and m.owner!=a.id:current=None
    job=db.scalar(select(Job).where(Job.owner==a.id,Job.payload["private_art_key"].as_string()==character_id,Job.payload["alternative_form"].as_string()==form).order_by(Job.created.desc()).limit(1))
    return {"form":form,"image":current,"status":job.status if job else ("complete" if current else "missing"),"error":job.error if job else None}

@router.post("/alternative-portrait/{character_id}")
def queue_alternative_portrait(character_id:str,options:AlternativePortrait=AlternativePortrait(),db=Depends(get_db),a:Account=Depends(account)):
    # This is explicit owner-local generation. Alternate forms never enter a
    # module batch and neither ordinary appearance nor primary portrait changes.
    with queue_lock,gear_lock:
        o=_entity(db,a,"private_character",character_id)
        if not o:raise HTTPException(404,"Character not found")
        form=_alternative_form(o.state)
        if not form:raise HTTPException(422,"No authored alternate appearance")
        current=o.state.get("alternative_portraits",{}).get(form)
        if current and not options.replace:
            from .media import media_path
            m=db.get(Media,current)
            if m and m.owner==a.id and media_path(a.id,current):return {"form":form,"image":current,"status":"complete"}
        active=list(db.scalars(select(Job).where(Job.owner==a.id,Job.status.in_(("queued","running","paused")))))
        for job in active:
            if job.payload.get("private_art_key")==character_id or job.payload.get("target")==character_id:
                if job.payload.get("alternative_form")==form:return {"id":job.id,"form":form,"status":job.status}
                raise HTTPException(409,"Finish the current character portrait job first")
        if len(active)>=queue_limit(a.settings):raise HTTPException(409,"Generation queue is full")
        base=copy.deepcopy(o.state);base["form"]=form
        payload={"private_art_plan":"individual-form-"+uid(),"private_art_kind":"private_character","private_art_key":character_id,
            "alternative_form":form,"source_image":current,"test":True,"generation":"portrait","module_id":a.module_id,
            "settings":freeze_policy(normalize_generation_settings(a.settings)),"content_pack":copy.deepcopy(current_pack()),"base":base}
        job=Job(id=uid(),owner=a.id,payload=payload,result={});db.add(job);db.commit()
        return {"id":job.id,"form":form,"status":job.status}

async def execute_private(id,owner,payload,result):
    kind=payload["private_art_kind"];s=payload["settings"]
    try:
        if kind=="private_character":
            category="character_portrait";effective=image_settings(s,category,subject=payload["base"])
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
        if not result.get("portrait_prompt_id") or not result.get("metadata"):result["metadata"]=graph_metadata(p,g,effective)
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
            alternate=payload.get("alternative_form")
            if alternate and kind=="private_character":
                result["applied"]=bool(o and _alternative_form(o.state)==alternate and o.state.get("alternative_portraits",{}).get(alternate)==payload.get("source_image"))
                if result["applied"]:
                    # Immutable private Media is retained, no form/identity or
                    # ordinary portrait write, even if a battle is in progress.
                    o.state={**o.state,"alternative_portraits":{**o.state.get("alternative_portraits",{}),alternate:result["portrait"]}}
                    result["character"]=payload["private_art_key"]
            else:
                result["applied"]=bool(o and _parts(o,kind)[0]==payload.get("source_image"))
                if result["applied"]:
                    _apply(o,kind,{"id":result["portrait"],"metadata":result["metadata"],"created":now(),**({"subject":payload["subject"]} if kind=="private_avatar" else {})})
                    if kind=="private_character":result["character"]=payload["private_art_key"]
            j.result=copy.deepcopy(result);j.status=j.step="complete";j.updated=now();db.commit()
    except Exception as e:
        update(id,status="failed",step="failed",result=result,error=str(e)[:2000])

def _variants(db,a,o,kind):
    mid,info=_parts(o,kind)
    return {"current":mid,"variants":[x for x in [*info.get("private_art_history",[]),_variant(mid,info,kind)] if x and (m:=db.get(Media,x["id"])) and m.owner==a.id]}

class PortraitSelection(BaseModel):
    ids:list[str]|None=Field(default=None,max_length=10000)
    species:str|None=Field(default=None,max_length=150)
    faction:str|None=Field(default=None,max_length=150)
    all:bool=False
    seed_mode:Literal["original","new"]="original"
    replace_manual:bool=False
    include_missing:bool=False

@router.post("/portraits")
def queue_portraits(c:PortraitSelection,db=Depends(get_db),a:Account=Depends(account)):
    """Persist the selection, then dispatch small batches through the existing
    private-art plan worker across browser/server restarts."""
    from .content import read
    from .faction_rules import faction_for
    from .groupings import groups_for
    if not (c.ids or c.species or c.faction or c.all):raise HTTPException(422,"Select characters, a species, a faction or the whole module")
    if c.ids is not None and not c.ids:raise HTTPException(422,"Select at least one character")
    with queue_lock,gear_lock:
        db.refresh(a)
        rows=list(db.scalars(select(Character).where(Character.owner==a.id,Character.deleted.is_(False)).order_by(Character.created,Character.id)))
        wanted=set(c.ids or [])
        if wanted and not wanted<={o.id for o in rows}:raise HTTPException(404,"Character not found")
        if c.species:
            profiles=read("species",{})
            known_species={p["species"] for p in profiles.values()} or {"human"}
            if c.species not in known_species and c.species not in profiles:raise HTTPException(422,"Unknown species")
        if c.faction:
            from .groupings import definitions
            known=set(read("factions").get("factions",{}))|{m["id"] for dim in definitions() for m in dim.get("members",[])}
            if c.faction not in known:raise HTTPException(422,"Unknown faction")
        from .art_direction import PLAN_KIND,_latest_plan
        previous=_latest_plan(db,a.id,"private")
        if previous and previous.data.get("status") in ("dispatching","running","paused"):
            raise HTTPException(409,"Finish or cancel the existing private portrait generation plan first")
        targets=[];ids=[];skipped=matched=0
        for row in rows:
            if wanted and row.id not in wanted:continue
            if c.species and c.species not in (row.state.get("species","human"),row.state.get("faction_id")):continue
            if c.faction and c.faction!=faction_for(row.state) and c.faction not in groups_for(row.state).values():continue
            matched+=1;mid,info=_parts(row,"private_character")
            if not mid and not (c.include_missing or wanted):skipped+=1;continue
            if mid and not c.replace_manual and not _generated(db,a,row,"private_character",mid,info):skipped+=1;continue
            targets.append({"kind":"private_character","key":row.id,"source":mid,"image_seed":selected_seed(db,a,row,c.seed_mode)})
        plan_id=uid()
        data={"status":"dispatching" if targets else "complete","total":len(targets),"remaining":copy.deepcopy(targets),"dispatched":0,"dispatched_targets":[],"skipped":0,"settings":freeze_policy(a.settings),"content_pack":copy.deepcopy(current_pack()),"show_queue":True,"seed_mode":c.seed_mode,"selection":"portraits"}
        entry=Entry(id=plan_id,owner=a.id,kind=PLAN_KIND,name="private",data=copy.deepcopy(data));db.add(entry);db.flush()
        for target in targets:
            if len(ids)>=5:break
            status=queue_private_target(db,a,target,data["settings"],plan_id,show_queue=True,seed_mode=c.seed_mode)
            if status=="queued":
                job=_job(db,a,target,plan_id)
                if job:ids.append(job.id)
                data["remaining"].remove(target);data["dispatched_targets"].append(target);data["dispatched"]+=1
            elif status!="busy":
                data["remaining"].remove(target);data["skipped"]+=1
        if not data["remaining"]:data["status"]="running" if ids else "complete"
        entry.data=copy.deepcopy(data);db.commit()
        return {"added":len(targets)-data["skipped"],"dispatched":len(ids),"ids":ids,"skipped":skipped+data["skipped"],"remaining":len(data["remaining"]),"matched":matched,"selection_id":plan_id}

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
