"""Private cosmetic costume variants for identity-enabled character worlds.

Uses the existing owner media store and private-art history. Generation jobs
are hidden from recruitment, run through the same serial worker, and only
append a variant after successful image creation. Selecting a variant is an
explicit separate action. No changes to character mechanics are performed.
"""
from __future__ import annotations
import asyncio,copy,hashlib,secrets,time
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select,func
from .auth import account
from .db import Account,Character,Job,Media,Session,get_db,uid,now
from .content import current_pack,active_module_id
from .gear_rules import gear_lock
from .identity_rules import enabled,catalog,view,assign,active_costume,variant_descriptor,costume_definition,with_costume,validate_profile,MAX_VARIANTS
from .generation_settings import normalize_generation_settings
from .art_direction import image_settings,compose_prompt
from .comfy import extract_output,WorkflowError
from .flux import queue_limit,image_graph,graph_metadata,image_client,wait_image,download_image,release_after_image
from .media import store_image

router=APIRouter(prefix="/api/characters")

def _get(db,a,id,mutate=False):
    row=db.get(Character,id)
    if not row or row.owner!=a.id or (mutate and row.deleted):raise HTTPException(404,"Character not found")
    if not enabled():raise HTTPException(409,"Costume identities are disabled in this module")
    return row

def _public(db,a,row):
    from .private_art import _variants
    data=_variants(db,a,row,"private_character");items=[]
    for variant in data["variants"]:
        v=copy.deepcopy(variant);v["costume"]=variant_descriptor(row.state,v);items.append(v)
    jobs=[]
    for j in db.scalars(select(Job).where(Job.owner==a.id,Job.payload["costume_art"].as_boolean().is_(True),Job.payload["target"].as_string()==row.id).order_by(Job.created.desc()).limit(30)):
        if j.status=="complete" and j.result.get("applied"):continue
        jobs.append({"id":j.id,"name":j.payload.get("costume",{}).get("name","Costume"),"preset":j.payload.get("costume",{}).get("preset"),"status":j.status,"step":j.step,"error":j.error,"created":j.created})
    return {**catalog(),"identity":view(row.state),"active":data["current"],"variants":items,"jobs":jobs}

def _with_identity(row):
    # Explicit user actions can initialize an older opted-in save without
    # changing any name or mechanics. Merely opening the dossier is read-only.
    s=copy.deepcopy(row.state)
    if "identity_profile" not in s or "base_costume" not in s:
        old=s.get("identity",{}).get("alias","");assign(s);s["assigned_alias"]=old
    return s

def _variant_count(row):return len(row.state.get("private_art_history",[]))+(1 if row.portrait else 0)

def _ensure_capacity(db,a,row):
    pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(("queued","running","paused")),Job.payload["costume_art"].as_boolean().is_(True),Job.payload["target"].as_string()==row.id)) or 0
    if _variant_count(row)+pending>=MAX_VARIANTS:raise HTTPException(409,"Costume variant limit reached; remove an unused variant first")

def _record(state,descriptor):
    from .chronicle import record
    key=descriptor.get("preset","custom")
    if key=="custom":key="custom:"+hashlib.sha256(descriptor.get("custom_prompt","").encode()).hexdigest()[:16]
    record(state,"costume_unlocked",key=key,details={"costume":descriptor.get("name",key)})

def _append(row,variant):
    state=_with_identity(row);history=list(state.get("private_art_history",[]))
    # Idempotent on a recovered worker and safe if the same media is already
    # active/known for this character. Never overwrite the active portrait.
    if row.portrait==variant["id"] or any(v.get("id")==variant["id"] for v in history):return False
    if _variant_count(row)>=MAX_VARIANTS:raise ValueError("Costume variant limit reached")
    history.append(copy.deepcopy(variant));state["private_art_history"]=history
    _record(state,variant["costume"]);row.state=state
    return True

@router.get("/{id}/costumes")
def list_costumes(id:str,db=Depends(get_db),a:Account=Depends(account)):
    return _public(db,a,_get(db,a,id))

class Generate(BaseModel):
    model_config=ConfigDict(extra="forbid")
    preset:str=Field(default="original",max_length=64)
    prompt:str=Field(default="",max_length=1600)
    name:str|None=Field(default=None,min_length=1,max_length=80)
    seed_mode:Literal["original","new"]="original"
    seed:int|None=Field(default=None,ge=0,le=2**53-1)
    style_id:str|None=Field(default=None,max_length=96)

@router.post("/{id}/costumes/generate")
def generate(id:str,b:Generate,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    from .private_art import selected_seed
    from .rpg import image_prompt_data
    with queue_lock,gear_lock:
        db.refresh(a);row=_get(db,a,id,True);_ensure_capacity(db,a,row)
        pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(("queued","running","paused")))) or 0
        if pending>=queue_limit(a.settings):raise HTTPException(409,"Generation queue is full")
        try:
            state=_with_identity(row);descriptor=costume_definition(state,b.preset,b.prompt,b.name)
            if b.seed is not None:seed=b.seed
            else:seed=selected_seed(db,a,row,b.seed_mode)
            snapshot=with_costume(state,descriptor);raw=normalize_generation_settings(a.settings)
            overrides={"seed_mode":"fixed","seed":seed,"batch_size":1,**({"style_id":b.style_id} if b.style_id else {})}
            effective=image_settings(raw,"character_portrait",overrides=overrides,subject=snapshot)
            composed=compose_prompt(effective,"character_portrait",image_prompt_data(snapshot)["content"])
            effective={**effective,"negative_prompt":" ".join(dict.fromkeys(x for x in (effective.get("negative_prompt"),composed.get("negative_prompt")) if x))}
            _,profile,graph,h=image_graph(effective,composed["prompt"],seed,composed=True)
        except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:800])
        job=Job(id=uid(),owner=a.id,payload={"costume_art":True,"target":row.id,"test":True,"queue_hidden":True,"generation":"portrait","module_id":a.module_id,"base":{"seed":seed,"archetype":row.archetype,"rank":row.rank,"assigned_name":{k:state["identity"][k] for k in ("first_name","last_name")}},"costume":descriptor,"profile":profile,"graph":graph,"hash":h,"settings":effective,"content_pack":copy.deepcopy(current_pack())},result={})
        db.add(job);db.commit();return _public(db,a,row)

async def execute_costume_art(id,owner,payload,result):
    from .jobs import queue_lock,update
    settings=payload["settings"];profile=payload["profile"];graph=payload["graph"]
    try:
        client=image_client(settings);started=time.monotonic()
        if not result.get("metadata"):result["metadata"]=graph_metadata(profile,graph,settings)
        if not result.get("portrait"):
            outputs=await wait_image(client,graph,settings,result,persist=lambda patch,step:update(id,step="costume: "+step,result=result),progress=lambda step:update(id,step="costume: "+step))
            raw=await download_image(client,extract_output(outputs,profile),settings)
            with Session() as db:
                j=db.get(Job,id)
                if not j or j.status=="cancelled":return
                result["portrait"]=store_image(db,owner,raw,"worldbound-costume",quality=settings.get("jpeg_quality",80),format=settings.get("output_format","jpeg"),compression=settings.get("image_compression",True));j.result=copy.deepcopy(result);db.commit()
            await release_after_image(client,settings)
        with queue_lock,gear_lock,Session() as db:
            j=db.get(Job,id);a=db.get(Account,owner)
            if not j or not a or j.status=="cancelled":return
            row=db.get(Character,payload["target"])
            if not row or row.owner!=owner or row.deleted:raise WorkflowError("Character no longer exists")
            descriptor=copy.deepcopy(payload["costume"])
            variant={"id":result["portrait"],"metadata":copy.deepcopy(result["metadata"]),"created":now(),"manual":False,"costume":descriptor}
            _append(row,variant);result["applied"]=True;result["character"]=row.id;result["seconds"]=round(time.monotonic()-started,3)
            j.result=copy.deepcopy(result);j.status=j.step="complete";j.error=None;j.updated=now();db.commit()
    except asyncio.CancelledError:raise
    except Exception as e:update(id,status="failed",step="failed",result=result,error=(str(e) or type(e).__name__)[:2000])

class Upload(BaseModel):
    model_config=ConfigDict(extra="forbid")
    media_id:str=Field(min_length=1,max_length=64)
    name:str=Field(default="Uploaded costume",min_length=1,max_length=80)
    prompt:str=Field(default="Manually supplied costume portrait",max_length=1600)
    preset:str=Field(default="custom",max_length=64)

@router.post("/{id}/costumes/upload")
def upload(id:str,b:Upload,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);_ensure_capacity(db,a,row)
        m=db.get(Media,b.media_id)
        if not m or m.owner!=a.id:raise HTTPException(404,"Image not found")
        if row.portrait==m.id or any(v.get("id")==m.id for v in row.state.get("private_art_history",[])):raise HTTPException(409,"Image already exists in this costume gallery")
        try:
            descriptor=costume_definition(_with_identity(row),b.preset,b.prompt or "Manually supplied costume portrait",b.name)
            _append(row,{"id":m.id,"metadata":{},"manual":True,"created":now(),"costume":descriptor});db.commit()
        except ValueError as e:raise HTTPException(422,str(e))
        return _public(db,a,row)

def _find_variant(db,a,row,media_id):
    from .private_art import _variants
    v=next((x for x in _variants(db,a,row,"private_character")["variants"] if x["id"]==media_id),None)
    if not v:raise HTTPException(404,"Costume variant not found")
    v["costume"]=variant_descriptor(row.state,v)
    return v

@router.post("/{id}/costumes/{media_id}/select")
def select_variant(id:str,media_id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    from .private_art import _apply
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);v=_find_variant(db,a,row,media_id)
        if row.portrait!=media_id:
            row.state=_with_identity(row);_apply(row,"private_character",v);db.commit()
        return _public(db,a,row)

class EditCostume(BaseModel):
    model_config=ConfigDict(extra="forbid")
    name:str|None=Field(default=None,min_length=1,max_length=80)
    favorite:bool|None=Field(default=None,strict=True)

@router.patch("/{id}/costumes/{media_id}")
def edit_variant(id:str,media_id:str,b:EditCostume,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);variant=_find_variant(db,a,row,media_id);s=_with_identity(row)
        costume=copy.deepcopy(variant["costume"])
        if b.name is not None:
            if not b.name.strip():raise HTTPException(422,"Costume name is empty")
            costume["name"]=b.name.strip()
        if b.favorite is not None:costume["favorite"]=b.favorite
        variant["costume"]=costume
        if row.portrait==media_id:s["private_art_current"]=variant
        else:s["private_art_history"]=[variant if v.get("id")==media_id else v for v in s.get("private_art_history",[])]
        row.state=s;db.commit();return _public(db,a,row)

@router.delete("/{id}/costumes/{media_id}")
def delete_variant(id:str,media_id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);_find_variant(db,a,row,media_id)
        if row.portrait==media_id:raise HTTPException(409,"Choose another active portrait before deleting this variant")
        s=copy.deepcopy(row.state);s["private_art_history"]=[v for v in s.get("private_art_history",[]) if v.get("id")!=media_id];row.state=s
        # Media may be referenced by an old history, portable import or another
        # owner's asset selection. Delete the variant reference only, never
        # physically remove a possibly still referenced file.
        db.commit();return _public(db,a,row)

@router.post("/{id}/costumes/jobs/{job_id}/retry")
def retry_job(id:str,job_id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);j=db.get(Job,job_id)
        if not j or j.owner!=a.id or not j.payload.get("costume_art") or j.payload.get("target")!=row.id:raise HTTPException(404,"Costume job not found")
        if j.status not in ("failed","cancelled"):raise HTTPException(409,"Only failed or cancelled costume jobs may be retried")
        _ensure_capacity(db,a,row);pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(("queued","running","paused")))) or 0
        if pending>=queue_limit(a.settings):raise HTTPException(409,"Generation queue is full")
        j.result={k:v for k,v in j.result.items() if k in ("portrait","metadata")} if j.result.get("portrait") else {};j.status=j.step="queued";j.error=None;j.updated=now();db.commit();return _public(db,a,row)

@router.post("/{id}/costumes/jobs/{job_id}/cancel")
def cancel_job(id:str,job_id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);j=db.get(Job,job_id)
        if not j or j.owner!=a.id or not j.payload.get("costume_art") or j.payload.get("target")!=row.id:raise HTTPException(404,"Costume job not found")
        if j.status!="queued":raise HTTPException(409,"Only waiting costume jobs can be cancelled")
        j.status=j.step="cancelled";j.updated=now();db.commit();return _public(db,a,row)

class IdentityEdit(BaseModel):
    model_config=ConfigDict(extra="forbid")
    visibility:Literal["public","secret","allies"]|None=None
    weaknesses:list[str]|None=Field(default=None,max_length=10)
    nemeses:list[str]|None=Field(default=None,max_length=10)
    events:list[str]|None=Field(default=None,max_length=10)
    alias_reason:str|None=Field(default=None,max_length=500)

@router.patch("/{id}/identity-profile")
def edit_profile(id:str,b:IdentityEdit,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        row=_get(db,a,id,True);s=_with_identity(row);p={**s["identity_profile"],**b.model_dump(exclude_none=True)}
        try:validate_profile(p)
        except ValueError as e:raise HTTPException(422,str(e))
        s["identity_profile"]=p;row.state=s;db.commit();return _public(db,a,row)
