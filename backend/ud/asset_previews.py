"""Optional owner-local, persistent asset trial gallery.

Jobs use the same validated image graphs and serial worker as regular assets.
A trial never writes a module's shared index or a roster/gear record. Only the
explicit confirm endpoint may promote a successful, accepted canonical image,
then begin missing-only mass generation using existing restartable plans.
"""
from __future__ import annotations
import copy
import hashlib
import json
import random
import secrets
from types import SimpleNamespace
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select,func
from .auth import account
from .db import Account,Entry,Job,Media,Session,get_db,uid,now
from .content import read,module_scope,active_module_id,current_pack,max_rank,max_level
from .gear_rules import gear_lock
from .generation_settings import normalize_generation_settings
from . import flux,art_direction as art
from .portrait_visual import redact_workflow
from .media import read_media_bytes

router=APIRouter(prefix="/api/asset-previews")
PLAN_KIND="asset_preview_plan";ITEM_KIND="asset_preview_item"
MAX_TOTAL=180;MAX_ACTIVE=5
GROUPS=("character_per_species","enemy","boss","background","equipment","ability","token","faction","building","mutation","colony")
DEFAULT_COUNTS={"character_per_species":2,"enemy":2,"boss":2,"background":2,"equipment":2,"ability":2,"token":1,"faction":1,"building":0,"mutation":0,"colony":0}
ACTIVE={"queued","running","paused"};PLAN_ACTIVE={"dispatching","running","paused"}
MAX_SEED=2**53-1

class Counts(BaseModel):
    model_config=ConfigDict(extra="forbid")
    character_per_species:int=Field(default=2,ge=0,le=6)
    enemy:int=Field(default=2,ge=0,le=12)
    boss:int=Field(default=2,ge=0,le=12)
    background:int=Field(default=2,ge=0,le=12)
    equipment:int=Field(default=2,ge=0,le=12)
    ability:int=Field(default=2,ge=0,le=12)
    token:int=Field(default=1,ge=0,le=12)
    faction:int=Field(default=1,ge=0,le=12)
    building:int=Field(default=0,ge=0,le=12)
    mutation:int=Field(default=0,ge=0,le=12)
    colony:int=Field(default=0,ge=0,le=12)

class Start(BaseModel):
    model_config=ConfigDict(extra="forbid")
    counts:Counts=Field(default_factory=Counts)
    background_width:Literal[512,768,1024]|None=None
    icon_size:Literal[128,256,384]|None=None
    seed:int|None=Field(default=None,ge=0,le=MAX_SEED)
    style_id:str|None=Field(default=None,max_length=96)
    overrides:flux.Params|None=None

class Variant(BaseModel):
    model_config=ConfigDict(extra="forbid")
    seed_mode:Literal["original","new"]="original"
    seed:int|None=Field(default=None,ge=0,le=MAX_SEED)
    style_id:str|None=Field(default=None,max_length=96)
    overrides:flux.Params|None=None

class Decision(BaseModel):
    decision:Literal["accepted","rejected","pending"]
class SelectVariant(BaseModel):
    job_id:str=Field(max_length=32)
class Control(BaseModel):
    action:Literal["pause","resume","cancel"]
class Confirm(BaseModel):
    model_config=ConfigDict(extra="forbid")
    confirm:bool=False
    include_backgrounds:bool=True
    include_enemies:bool=True
    style_id:str|None=Field(default=None,max_length=96)
    overrides:flux.Params|None=None
    background_width:Literal[512,768,1024]|None=None
    icon_size:Literal[128,256,384]|None=None


def _hash(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str,allow_nan=False).encode()).hexdigest()
def _seed(text):return int.from_bytes(hashlib.sha256(str(text).encode()).digest()[:4],"big")%2147483648

def _latest(db,a,plan_id=None):
    stmt=select(Entry).where(Entry.owner==a.id,Entry.kind==PLAN_KIND,Entry.data["module_id"].as_string()==a.module_id)
    if plan_id:stmt=stmt.where(Entry.id==plan_id)
    return db.scalar(stmt.order_by(Entry.created.desc(),Entry.id.desc()).limit(1))
def _items(db,a,plan):
    return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==ITEM_KIND,Entry.data["plan_id"].as_string()==plan.id).order_by(Entry.created,Entry.id)))
def _owned_item(db,a,item_id):
    item=db.get(Entry,item_id)
    if not item or item.owner!=a.id or item.kind!=ITEM_KIND:raise HTTPException(404,"Preview item not found")
    plan=_latest(db,a,item.data.get("plan_id"))
    if not plan:raise HTTPException(404,"Preview item not found")
    latest=_latest(db,a)
    if latest and latest.id!=plan.id:raise HTTPException(409,"Historical preview sessions are read-only")
    return item,plan

def _job(db,a,job_id,item=None):
    j=db.get(Job,job_id) if job_id else None
    if not j or j.owner!=a.id or not j.payload.get("asset_preview") or item is not None and j.payload.get("asset_preview_item")!=item.id:return None
    return j

def _public_variant(j,decision=None,db=None):
    r=j.result or {};p=j.payload;meta=r.get("metadata",{}) or p.get("profile",{}).get("_effective",{})
    image=r.get("portrait") or next(iter(r.get("images",[])),None);m=db.get(Media,image) if db is not None and image else None
    if db is not None and image and (not m or m.owner!=j.owner):image=None;m=None
    params=meta.get("parameters",meta)
    return {"job_id":j.id,"image":image,"prompt":redact_workflow(meta.get("prompt")),"seed":meta.get("seed"),"style_id":meta.get("artstyle"),"configuration_id":p.get("configuration_id"),"status":j.status,"decision":decision or "pending","error":redact_workflow(j.error),"seconds":r.get("seconds"),"created":j.created,"width":m.width if m else params.get("width"),"height":m.height if m else params.get("height"),"mode":meta.get("mode",p.get("settings",{}).get("comfy_mode","mock"))}

def _public_item(db,a,item):
    d=item.data;render=d.get("render",{});j=_job(db,a,d.get("job_id"),item)
    meta=render.get("profile",{}).get("_effective",{})
    base={"id":item.id,"kind":d["kind"],"label":d["label"],"category":d["category"],"key":d.get("key"),"species":d.get("species"),"namespace":d.get("namespace"),"subject":d.get("subject"),"reusable":bool(d.get("reusable")),"decision":d.get("decision","pending"),"status":d.get("status","waiting"),"image":None,"prompt":redact_workflow(meta.get("prompt")),"seed":meta.get("seed"),"style_id":meta.get("artstyle"),"configuration_id":render.get("configuration_id"),"error":None,"order":d.get("order",0),"variants":[],"width":meta.get("width"),"height":meta.get("height"),"mode":render.get("settings",{}).get("comfy_mode","mock")}
    if j:base.update(_public_variant(j,d.get("decision"),db))
    history=[]
    for row in d.get("history",[]):
        if row.get("job_id")==d.get("job_id"):continue
        old=_job(db,a,row.get("job_id"),item)
        if old:history.append(_public_variant(old,row.get("decision"),db))
    base["variants"]=history
    return base

def _gallery(db,a,plan=None):
    plan=plan or _latest(db,a)
    history=[{"id":p.id,"status":p.data.get("status"),"created":p.created,"module_id":p.data.get("module_id")} for p in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==PLAN_KIND,Entry.data["module_id"].as_string()==a.module_id).order_by(Entry.created.desc()).limit(30))]
    from .mission_backgrounds import building_catalog
    building_count=len(building_catalog())
    catalog=read("prompts",{}).get("catalog",{})
    mutation_count=len(catalog.get("mutation_art",{}));colony_count=len(catalog.get("colony_art",{}))
    result={"plan":None,"items":[],"defaults":{**DEFAULT_COUNTS,"building":min(2,building_count)},"limits":{"total":MAX_TOTAL,"character_per_species":6,"other":12,"species_count":len({p.get("species",k) for k,p in read("species",{}).items()}) or 1,"building_count":building_count,"building":min(12,building_count),"mutation_count":mutation_count,"colony_count":colony_count,"mutation":min(12,mutation_count),"colony":min(12,colony_count)},"history":history}
    if not plan:return result
    items=sorted((_public_item(db,a,i) for i in _items(db,a,plan)),key=lambda i:i["order"])
    counts={k:sum(i["status"]==k for i in items) for k in ("waiting","queued","running","paused","complete","failed","cancelled")}
    counts.update(total=len(items),**{k:sum(i["decision"]==k for i in items) for k in ("accepted","rejected","pending")})
    d=plan.data;result.update(items=items,plan={"id":plan.id,"status":d["status"],"module_id":d["module_id"],"config":d["config"],"counts":counts,"created":plan.created,"confirmed":d.get("confirmed"),"confirmed_config":d.get("confirmed_config"),"reuse":d.get("reuse"),"planned":d.get("planned"),"error":d.get("error")})
    return result

@router.get("")
def gallery(plan_id:str|None=Query(None,max_length=32),db=Depends(get_db),a:Account=Depends(account)):
    plan=_latest(db,a,plan_id)
    if plan_id and not plan:raise HTTPException(404,"Preview session not found")
    return _gallery(db,a,plan)


def _config(a,request,previous=None):
    old=previous or {};sizes=a.settings.get("asset_queue_sizes",{})
    width=request.background_width or old.get("background_width") or sizes.get("width",768)
    icon=request.icon_size or old.get("icon_size") or sizes.get("icon_size",256)
    if width not in (512,768,1024) or icon not in (128,256,384):raise ValueError("Invalid preview asset dimensions")
    style=request.style_id if "style_id" in request.model_fields_set else old.get("style_id")
    overrides=request.overrides.model_dump(exclude_none=True) if request.overrides is not None else copy.deepcopy(old.get("overrides",{}))
    if overrides.get("batch_size",1)!=1:raise ValueError("Asset previews and regular assets require one image per workflow")
    return {"background_width":width,"icon_size":icon,"style_id":style,"overrides":overrides}

def _overrides(config):
    return {**config.get("overrides",{}),**({"style_id":config["style_id"]} if config.get("style_id") else {})}

def _fingerprint(settings,p,g,h):
    # Effective prompt, model paths, mapped workflow file digest, all node
    # inputs (including exact seed and LoRA chain), encoding and backend.
    # Network host is hashed inside this opaque local ID, never returned raw.
    return _hash({"graph_sha256":h,"profile":p.get("_profile"),"source":p.get("_source_sha256"),"style":p.get("_effective",{}).get("artstyle"),"mode":settings.get("comfy_mode","mock"),"server":settings.get("comfy_url") if settings.get("comfy_mode","mock")!="mock" else "mock","format":settings.get("output_format","jpeg"),"quality":settings.get("jpeg_quality",80),"compression":bool(settings.get("image_compression",True))})


def _build(db,a,recipe,config,*,image_seed=None,force=False,catalogs=None,strict_seed=False):
    """Use actual production prompt graphs; force only the trial image seed.
    In confirmation, a current fixed global seed cannot be bypassed by an
    accepted variant unless the chosen generation configuration also matches.
    """
    from . import enemy_portraits as ep,mission_backgrounds as mb,gear_generation
    from .rpg import image_prompt_data
    settings=normalize_generation_settings(a.settings);overrides=_overrides(config)
    kind=recipe["kind"];namespace=recipe.get("namespace");category=recipe["category"]
    profile_owner=SimpleNamespace(settings=settings,module_id=a.module_id);data=None;subject=recipe.get("subject")
    if namespace=="enemy":
        items=(catalogs or {}).get("enemy") or ep.catalog(db,a);spec=items.get(recipe["key"])
        if not spec:raise ValueError("Enemy definition no longer exists")
        data=ep._prepare(db,a,spec,diagnostic=True);subject=data.pop("diagnostic",{}).get("subject")
        content=data["prompt"];natural_seed=data["seed"];s=art.for_subject(ep._settings(profile_owner,category,overrides),data.get("rule_subject"))
    elif namespace=="background":
        items=(catalogs or {}).get("background") or mb.catalog(db,a);spec=items.get(recipe["key"])
        if not spec:raise ValueError("Catalog asset no longer exists")
        data={**spec,"prompt":mb.prompt_for(spec)};content=data["prompt"];natural_seed=_seed(spec["key"])
        row=mb._cache(db,a.id).get(spec["key"])
        if row and type(row.data.get("seed")) is int:natural_seed=row.data["seed"]
        s=mb._settings(profile_owner,config["background_width"],config["icon_size"] if spec["category"] in mb.SQUARE_TYPES else None,category,overrides)
        from .art_rules import asset_scope
        s=art.for_subject(s,asset_scope(spec))
    elif kind=="character":
        base=recipe["base"];info=image_prompt_data(base);subject=info["subject"];content=info["content"];natural_seed=base["seed"]
        s=art.image_settings(settings,category,overrides=overrides,subject=base)
    elif kind=="equipment":
        gear=recipe["gear"];content=gear_generation.art_prompt(gear);natural_seed=gear["seed"]%2147483648
        s=art.image_settings({**settings,"height":settings.get("width",256)},category,overrides=overrides)
    else:raise ValueError("Unknown preview type")
    if int(s.get("batch_size",1))!=1:raise ValueError("Preview requires one image per workflow; choose batch size 1")
    if image_seed is None:
        image_seed=secrets.randbelow(2147483648) if s.get("seed_mode")=="random" else natural_seed
    if type(image_seed) is not int or not 0<=image_seed<=MAX_SEED:raise ValueError("Invalid image seed")
    if strict_seed and s.get("seed_mode")=="fixed" and s.get("seed")!=image_seed:raise ValueError("Fixed seed differs from the accepted preview")
    # Keep an unforced signature snapshot to ensure normal engine sharing.
    signature=art.settings_signature(s)
    effective=dict(s)
    if force:effective.update(seed_mode="fixed",seed=image_seed)
    elif effective.get("seed_mode")=="random":effective["_random_image_seed"]=image_seed
    if namespace=="enemy":
        data["seed"]=image_seed;name,p,g,h=ep.graph_for(effective,data)
    elif namespace=="background":
        data["seed"]=image_seed;name,p,g,h=mb.graph_for(effective,data)
    else:
        composed=art.compose_prompt(effective,category,content)
        if kind=="equipment":effective["negative_prompt"]=composed["negative_prompt"] or effective.get("negative_prompt","")
        else:effective["negative_prompt"]=" ".join(x for x in (effective.get("negative_prompt"),composed["negative_prompt"]) if x)
        name,p,g,h=flux.image_graph(effective,composed["prompt"],image_seed,composed=True)
    return {"settings":effective,"profile":p,"graph":g,"hash":h,"configuration_id":_fingerprint(effective,p,g,h),"regular_signature":signature,"seed":p["_effective"]["seed"],"data":data,"subject":subject}


def _sample(rows,n,rng):
    return rng.sample(list(rows),min(n,len(rows))) if rows and n else []

def _recipes(db,a,counts,seed,catalogs):
    from .rpg import foundation
    from .compatibility import candidates
    from .gear_rules import roll_gear
    from . import enemy_portraits as ep,mission_backgrounds as mb
    from .shared_assets import canonical_enemy,canonical_background
    rng=random.Random(seed);recipes=[]
    grouped={}
    for fid,profile in read("species",{}).items():grouped.setdefault(profile.get("species",fid),[]).append((fid,profile))
    if not grouped:grouped={"human":[(None,{})]}
    for species,profiles in grouped.items():
        n=counts["character_per_species"]
        choices=[]
        for fid,profile in profiles:
            if not fid:choices.append((None,None,None,[]));continue
            for sub in profile.get("subtypes",[]):
                allowed=list(candidates(fid,sub["id"]))
                if sub.get("weight",1)<=0 or not allowed:continue
                for form in sub.get("forms",[]):
                    if form.get("weight",1)>0:choices.append((fid,sub["id"],form["value"],allowed))
        rng.shuffle(choices)
        for i in range(n):
            if not choices:continue
            fid,sid,form,allowed=choices[i%len(choices)]
            opts={"rank":min(3,max_rank())}
            if fid:
                opts.update(faction_id=fid,subtype=sid,form=form,archetype=rng.choice(allowed))
                p=next(x for k,x in profiles if k==fid)
                if not p.get("visual",{}).get("genderless") and not p.get("nonbiological") and not p.get("biological") is False:
                    opts["gender"]=("female","male")[i%2]
            else:opts["gender"]=("female","male")[i%2]
            b=foundation(rng.randrange(2147483648),"custom",opts)
            label=(f"{b.get('subtype_name') or species.replace('_',' ').title()} · {b.get('form') or b['archetype']}")[:200]
            recipes.append({"kind":"character","category":"character_portrait","label":label,"species":species,"base":b,"reusable":False})
    ec=catalogs["enemy"];bc=catalogs["background"]
    for kind,kind_set in (("enemy",{"pool","campaign"}),("boss",{"boss"})):
        rows=[x for x in ec.values() if x["kind"] in kind_set and canonical_enemy(x)]
        if not rows:rows=[x for x in ec.values() if x["kind"] in kind_set]
        for spec in _sample(rows,counts.get(kind,0),rng):
            recipes.append({"kind":kind,"namespace":"enemy","category":art.enemy_category(spec),"key":spec["key"],"label":spec["label"],"reusable":canonical_enemy(spec)})
    for kind,types in (("background",({"generic","campaign","boss","raid","habitat","module-cover"} if read("prompts",{}).get("subject_kind") in ("natural_animal","fictional_microform") else {"generic","campaign","boss","raid"})),("ability",{"ability"}),("token",{"token"}),("faction",{"faction","group","module-logo"}),("building",{"building"}),("mutation",{"mutation"}),("colony",{"colony"})):
        rows=[x for x in bc.values() if x["category"] in types and canonical_background(x)]
        if not rows:rows=[x for x in bc.values() if x["category"] in types]
        for spec in _sample(rows,counts.get(kind,0),rng):
            recipes.append({"kind":kind,"namespace":"background","category":art.background_category(spec),"key":spec["key"],"label":spec["label"],"reusable":canonical_background(spec)})
    adaptation_rows=[x for x in bc.values() if x["category"]=="adaptation"]
    shared_equipment=min(1,counts["equipment"]) if adaptation_rows else 0
    for spec in _sample(adaptation_rows,shared_equipment,rng):
        recipes.append({"kind":"equipment","namespace":"background","category":art.background_category(spec),"key":spec["key"],"label":spec["label"],"reusable":canonical_background(spec)})
    for _ in range(counts["equipment"]-shared_equipment):
        gear=roll_gear(rng.randrange(2147483648),enemy_rank=min(3,max_rank()),level=min(20,max_level()))
        recipes.append({"kind":"equipment","category":"equipment","label":gear["name"],"gear":gear,"reusable":False})
    if not recipes:raise ValueError("Select at least one available preview")
    if len(recipes)>MAX_TOTAL:raise ValueError(f"Maximum {MAX_TOTAL} previews per session")
    return recipes


def _target(item):
    r=item.data["render"]
    return {"item_id":item.id,"category":item.data["category"],"settings":r["settings"]}

@router.post("/start")
def start(request:Start,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    from . import mission_backgrounds as mb,enemy_portraits as ep
    with queue_lock,gear_lock:
        db.refresh(a);previous=_latest(db,a)
        if previous and previous.data.get("status") in PLAN_ACTIVE:raise HTTPException(409,"Finish or cancel the current preview session first")
        try:
            cfg=_config(a,request);seed=request.seed if request.seed is not None else secrets.randbelow(2147483648)
            cfg.update(counts=request.counts.model_dump(),seed=seed)
            catalogs={"enemy":ep.catalog(db,a),"background":mb.catalog(db,a)}
            recipes=_recipes(db,a,cfg["counts"],seed,catalogs);pid=uid();items=[]
            for i,recipe in enumerate(recipes):
                forced=(request.seed+i)% (MAX_SEED+1) if request.seed is not None else None
                render=_build(db,a,recipe,cfg,image_seed=forced,force=forced is not None,catalogs=catalogs)
                items.append(Entry(id=uid(),owner=a.id,kind=ITEM_KIND,name=recipe["label"],data={"plan_id":pid,"order":i,"kind":recipe["kind"],"category":recipe["category"],"key":recipe.get("key"),"label":recipe["label"],"namespace":recipe.get("namespace"),"species":recipe.get("species"),"subject":render.get("subject"),"reusable":recipe["reusable"],"recipe":recipe,"render":render,"decision":"pending","status":"waiting","history":[]}))
        except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc)[:800])
        plan=Entry(id=pid,owner=a.id,kind=PLAN_KIND,name="preview",data={"module_id":a.module_id,"status":"dispatching","config":cfg,"content_pack":copy.deepcopy(current_pack()),"total":len(items),"remaining":[_target(i) for i in items],"dispatched":0,"settings":{},"created":now()})
        db.add_all([plan,*items]);db.commit()
        return _gallery(db,a,plan)


def fill_preview_plan():
    """Refill a small bounded shared worker queue; persisted pending items are
    not lost if the browser or engine restarts. No unapproved asset activation.
    """
    from .jobs import queue_lock
    from .module_registry import valid_module
    with queue_lock,gear_lock,Session() as db:
        plans=list(db.scalars(select(Entry).where(Entry.kind==PLAN_KIND,Entry.data["status"].as_string().in_(("dispatching","running"))).order_by(Entry.created,Entry.id)))
        for plan in plans:
            try:
                a=db.get(Account,plan.owner);d=copy.deepcopy(plan.data)
                if not a or a.module_id!=d.get("module_id") or not valid_module(a.module_id):continue
                active=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.payload["asset_preview_plan"].as_string()==plan.id,Job.status.in_(tuple(ACTIVE)))) or 0
                remaining=d.get("remaining",[])
                if not remaining:
                    if not active and d["status"]!="review":plan.data={**d,"status":"review"};db.commit()
                    continue
                pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(tuple(ACTIVE)))) or 0
                if active>=MAX_ACTIVE or pending>=flux.queue_limit(a.settings):continue
                target=remaining[0];item=db.get(Entry,target.get("item_id"))
                if not item or item.owner!=a.id or item.kind!=ITEM_KIND or item.data.get("plan_id")!=plan.id:
                    plan.data={**d,"remaining":remaining[1:],"skipped":d.get("skipped",0)+1};db.commit();continue
                with module_scope(a.module_id,d.get("content_pack")):
                    data=copy.deepcopy(item.data);r=data["render"];jid=uid()
                    payload={"asset_preview":True,"asset_preview_plan":plan.id,"asset_preview_item":item.id,"asset_preview_label":data["label"],"test":True,"queue_hidden":True,"module_id":a.module_id,"content_pack":copy.deepcopy(d.get("content_pack",{})),"settings":r["settings"],"graph":r["graph"],"profile":r["profile"],"hash":r["hash"],"configuration_id":r["configuration_id"],"base":{"seed":r["seed"]},"generation":"portrait"}
                    db.add(Job(id=jid,owner=a.id,payload=payload,result={}))
                    item.data={**data,"job_id":jid,"status":"queued"}
                    plan.data={**d,"status":"dispatching" if len(remaining)>1 else "running","remaining":remaining[1:],"dispatched":d.get("dispatched",0)+1};db.commit();return
            except Exception as exc:
                pid=plan.id;db.rollback();row=db.get(Entry,pid)
                if row:row.data={**row.data,"status":"paused","error":redact_workflow(str(exc)[:800])};db.commit()


def _editable(plan):
    if plan.data.get("status") in ("confirmed","cancelled"):raise HTTPException(409,"Start a new preview session")

@router.post("/{item_id}/regenerate")
def regenerate(item_id:str,request:Variant,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        db.refresh(a);item,plan=_owned_item(db,a,item_id);_editable(plan)
        d=copy.deepcopy(item.data);p=copy.deepcopy(plan.data);j=_job(db,a,d.get("job_id"),item)
        if (j and j.status in ACTIVE) or any(t["item_id"]==item.id for t in p.get("remaining",[])):raise HTTPException(409,"Wait for this preview generation")
        if p.get("status")=="paused":raise HTTPException(409,"Resume the preview session first")
        cfg=copy.deepcopy(p["config"])
        if "style_id" in request.model_fields_set:cfg["style_id"]=request.style_id
        if request.overrides is not None:cfg["overrides"]=request.overrides.model_dump(exclude_none=True)
        previous=(j.payload.get("profile",{}).get("_effective",{}).get("seed") if j else d["render"]["seed"])
        seed=request.seed if request.seed is not None else previous if request.seed_mode=="original" else secrets.randbelow(2147483648)
        if request.seed is None and request.seed_mode=="new" and seed==previous:seed=(seed+1)%2147483648
        try:r=_build(db,a,d["recipe"],cfg,image_seed=seed,force=True)
        except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc)[:800])
        hist=[x for x in d.get("history",[]) if x.get("job_id")!=(j.id if j else None)]
        if j:hist.append({"job_id":j.id,"decision":d.get("decision","pending")})
        item.data={**d,"render":r,"subject":r.get("subject"),"decision":"pending","status":"waiting","job_id":None,"history":hist[-100:]}
        p["remaining"]=[*p.get("remaining",[]),_target(item)];p["total"]+=1;p["status"]="dispatching";plan.data=p;db.commit()
        return _gallery(db,a,plan)

@router.post("/{item_id}/decision")
def decide(item_id:str,request:Decision,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        item,plan=_owned_item(db,a,item_id);_editable(plan);d=item.data;j=_job(db,a,d.get("job_id"),item)
        if request.decision!="pending" and (not j or j.status!="complete" or not j.result.get("portrait")):raise HTTPException(409,"Only completed preview images can be accepted or rejected")
        item.data={**d,"decision":request.decision};db.commit();return _gallery(db,a,plan)

@router.post("/{item_id}/select")
def select_variant(item_id:str,request:SelectVariant,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        item,plan=_owned_item(db,a,item_id);_editable(plan);d=copy.deepcopy(item.data);current=_job(db,a,d.get("job_id"),item)
        if (current and current.status in ACTIVE) or any(t["item_id"]==item.id for t in plan.data.get("remaining",[])):raise HTTPException(409,"Wait for this preview generation")
        j=_job(db,a,request.job_id,item)
        if not j or j.status!="complete" or not j.result.get("portrait"):raise HTTPException(404,"Preview variant not available")
        hist=[x for x in d.get("history",[]) if x.get("job_id")!=j.id and (not current or x.get("job_id")!=current.id)]
        if current and current.id!=j.id:hist.append({"job_id":current.id,"decision":d.get("decision","pending")})
        item.data={**d,"job_id":j.id,"decision":"pending","history":hist[-100:],"status":"complete"};db.commit();return _gallery(db,a,plan)

@router.post("/control")
def control(request:Control,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        plan=_latest(db,a)
        if not plan:raise HTTPException(404,"Preview session not found")
        _editable(plan);p=copy.deepcopy(plan.data)
        for j in db.scalars(select(Job).where(Job.owner==a.id,Job.payload["asset_preview_plan"].as_string()==plan.id)):
            if request.action=="pause" and j.status=="queued":j.status=j.step="paused"
            elif request.action=="resume" and j.status=="paused":j.status="queued";j.step="waiting"
            elif request.action=="cancel" and j.status in ("queued","paused"):j.status=j.step="cancelled"
        if request.action=="pause" and p["status"] in PLAN_ACTIVE:p["status"]="paused"
        elif request.action=="resume" and p["status"]=="paused":p["status"]="dispatching"
        elif request.action=="cancel":
            for t in p.get("remaining",[]):
                item=db.get(Entry,t["item_id"])
                if item and item.owner==a.id:item.data={**item.data,"status":"cancelled"}
            p["cancelled_remaining"]=len(p.get("remaining",[]));p["remaining"]=[];p["status"]="cancelled"
        plan.data=p;db.commit();return _gallery(db,a,plan)


def _current_catalog(db,a):
    from . import enemy_portraits as ep,mission_backgrounds as mb
    cats={"background":mb.catalog(db,a),"enemy":ep.catalog(db,a)}
    cache={"background":mb._cache(db,a.id),"enemy":ep._cache(db,a.id)}
    imgs={"background":mb.background_map(db,a),"enemy":ep._images(db,a.id,cache["enemy"])}
    return cats,cache,imgs


def _publish(db,a,item,job,current,cache,config):
    """Promote one approved exact-render private image to a canonical key."""
    from . import enemy_portraits as ep,mission_backgrounds as mb
    from .shared_assets import store_shared,canonical_background,canonical_enemy,shared_pending
    d=item.data;ns=d.get("namespace");key=d.get("key");spec=current[ns][key];api=mb if ns=="background" else ep
    if not (canonical_background(spec) if ns=="background" else canonical_enemy(spec)):raise ValueError("Account-local or synthetic sample")
    row=cache[ns].get(key);old=row.data if row else {};oldgen=old.get("generation",{})
    if oldgen.get("status") in ACTIVE or key in shared_pending(db,api.KIND,a.module_id):raise ValueError("Asset already has queued generation")
    mid=job.result.get("portrait");m=db.get(Media,mid)
    if not m or m.owner!=a.id:raise ValueError("Preview image no longer available")
    raw=read_media_bytes(a.id,mid)
    if not raw:raise ValueError("Preview image file missing")
    expected=_build(db,a,d["recipe"],config,image_seed=job.payload["profile"]["_effective"]["seed"],force=True,catalogs=current,strict_seed=True)
    if expected["configuration_id"]!=job.payload.get("configuration_id"):
        raise ValueError("Model, workflow, prompt, style, LoRA, resolution or output configuration changed")
    s=expected["settings"];p=expected["profile"];meta=flux.graph_metadata(p,expected["graph"],s)
    owner_sig=expected["regular_signature"]
    shared=store_shared(a.module_id,ns,key,raw[1],{"prompt":meta["prompt"],"seed":meta["seed"],"style_id":meta.get("artstyle"),"signature":owner_sig,"family":"configured" if art.has_variant_preferences(s) else "legacy","seconds":job.result.get("seconds"),"format":s.get("output_format","jpeg"),"settings":s,"mode":s.get("comfy_mode","mock"),"profile":meta.get("profile"),"hash":expected["hash"],"workflow_sha256":meta.get("workflow_sha256")},preencoded=True)
    data=expected["data"] or {};data={**data,"seed":meta["seed"],"image":shared,"manual":False,"shared":True,"module_id":a.module_id,"variants":art.remember_variant(old),"generation":{"status":"complete","step":"approved asset preview","metadata":meta,"mode":s.get("comfy_mode","mock"),"signature":owner_sig,"seconds":job.result.get("seconds"),"image_done":True,"width":s["width"],"height":s["height"],"task":"image"}}
    if ns=="background":data["lore"]=old.get("lore",{});data["generation"]["lore_status"]="missing"
    if row:row.data=data
    else:db.add(Entry(owner=a.id,kind=api.KIND,name=key,data=data))
    return shared

@router.post("/confirm")
def confirm(request:Confirm,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    from . import mission_backgrounds as mb,enemy_portraits as ep
    if request.confirm is not True:raise HTTPException(422,"Explicit confirmation required before full generation")
    if not request.include_backgrounds and not request.include_enemies:raise HTTPException(422,"Choose at least one full-generation asset family")
    with queue_lock,gear_lock:
        db.refresh(a);plan=_latest(db,a)
        if not plan:raise HTTPException(404,"Preview session not found")
        p=copy.deepcopy(plan.data)
        if p.get("status")=="confirmed":return {**p["reuse"],"planned":p.get("planned",{}),"plans":p.get("plans",{}),"gallery":_gallery(db,a,plan)}
        if p.get("status")!="review":raise HTTPException(409,"Wait for the preview queue to finish before confirmation")
        families=[ns for ns,include in (("background",request.include_backgrounds),("enemy",request.include_enemies)) if include]
        for ns in families:
            existing=art._latest_plan(db,a.id,ns)
            if existing and existing.data.get("status") in PLAN_ACTIVE:raise HTTPException(409,"Finish or cancel the current full-generation plan before starting another")
        try:cfg=_config(a,request,p.get("config",{}))
        except ValueError as exc:raise HTTPException(422,str(exc))
        cats,cache,images=_current_catalog(db,a);sources={ns:set(images[ns]) for ns in families}
        for ns in families:
            if ns=="background":sources[ns].update(k for k in cats[ns] if mb._bundled_asset(k))
        # Validate one actual production graph in each selected effective
        # category before publishing anything. A changed custom workflow or
        # unavailable mapping must not launch thousands of malformed jobs.
        try:
            for ns in families:
                seen=set()
                for key,spec in cats[ns].items():
                    if key in sources[ns] or ns=="enemy" and spec.get("kind")=="custom":continue
                    category=art.enemy_category(spec) if ns=="enemy" else art.background_category(spec)
                    if category in seen:continue
                    seen.add(category)
                    _build(db,a,{"kind":"enemy" if ns=="enemy" else "background","category":category,"namespace":ns,"key":key},cfg,catalogs=cats)
        except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,"Full-generation configuration: "+str(exc)[:650])
        reasons=[];reused=0;reused_by={ns:0 for ns in families};rejected_seeds={ns:{} for ns in families}
        for item in _items(db,a,plan):
            d=item.data;ns=d.get("namespace");key=d.get("key")
            if d.get("decision")=="rejected" and ns in families and key in cats[ns] and key not in sources[ns]:
                j=_job(db,a,d.get("job_id"),item)
                prior=(j.payload.get("profile",{}).get("_effective",{}).get("seed") if j else None)
                new=secrets.randbelow(2147483648)
                if new==prior:new=(new+1)%2147483648
                rejected_seeds[ns][key]=new
            if d.get("decision")!="accepted":continue
            j=_job(db,a,d.get("job_id"),item)
            reason=None
            if ns not in families or not d.get("reusable"):reason="Test-only or unselected asset"
            elif not j or j.status!="complete":reason="Preview is not complete"
            elif key not in cats[ns]:reason="Asset no longer exists"
            elif key in sources[ns]:reason="Existing artwork retained"
            else:
                try:
                    mid=_publish(db,a,item,j,cats,cache,cfg);sources[ns].add(key);reused+=1;reused_by[ns]+=1
                    reasons.append({"id":item.id,"key":key,"label":d["label"],"status":"reused","image":mid})
                except (ValueError,TypeError,OSError) as exc:reason=redact_workflow(str(exc)[:300])
            if reason:reasons.append({"id":item.id,"key":key,"label":d["label"],"status":"skipped","reason":reason})
        # Do not regenerate existing/bundled/user-uploaded assets. Ordinary
        # fill_plan waits for shared pending work and skips concurrent uploads.
        full_settings=copy.deepcopy(a.settings);full_settings["asset_queue_sizes"]={"width":cfg["background_width"],"icon_size":cfg["icon_size"]};full_settings["_preview_rejected_seeds"]=rejected_seeds
        plans={};planned={}
        for ns in families:
            keys=[k for k,spec in cats[ns].items() if k not in sources[ns] and not (ns=="enemy" and spec.get("kind")=="custom")]
            pid=uid();data={"status":"dispatching" if keys else "complete","total":len(keys),"remaining":keys,"dispatched":0,"dispatched_targets":[],"skipped":0,"replace_manual":False,"regenerate":False,"retry_failed":True,"style_id":cfg.get("style_id"),"prompt_overrides":cfg.get("overrides",{}),"settings":copy.deepcopy(full_settings),"content_pack":copy.deepcopy(current_pack()),"preview_session":plan.id}
            db.add(Entry(id=pid,owner=a.id,kind=art.PLAN_KIND,name=ns,data=data));plans[ns]=pid;planned[ns]=len(keys)
        outcome={"reused":reused,"skipped":sum(x["status"]=="skipped" for x in reasons),"reasons":reasons,"reused_by_namespace":reused_by,"rejected_new_seed_candidates":sum(len(v) for v in rejected_seeds.values())}
        plan.data={**p,"status":"confirmed","confirmed":now(),"confirmed_config":cfg,"reuse":outcome,"planned":planned,"plans":plans};db.commit()
        return {**outcome,"planned":planned,"plans":plans,"gallery":_gallery(db,a,plan)}
