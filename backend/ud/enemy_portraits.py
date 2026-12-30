"""Owner-local, bounded enemy art queue. The battle engine never submits GPU jobs."""
import asyncio
import copy
import hashlib
import os
import re
import time
from fastapi import APIRouter, Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .comfy import ComfyClient, WorkflowError, extract_output, profile_graph, validate_graph
from .content import classes,read,module_scope,active_module_id,max_rank,max_level,current_pack
from .prompts import render,definitions
from .db import Account, Character, Entry, Job, Media, Session, get_db
from .generation_settings import normalize_generation_settings
from .gear_rules import gear_lock
from .media import store_image
from .generation_settings import image_prompt_text
from .shared_assets import (canonical_enemy,shared_pending,shared_records,shared_variants,find_variant,shared_bytes,store_shared,
                            visible_shared,is_shared_id,shared_path)
from .rpg import foundation, image_prompt

from .art_direction import image_settings,enemy_category,signature_for,settings_signature,remember_variant,generation_prompt,portable_variant_history
from . import flux
router=APIRouter(prefix="/api/enemy-portraits")
KIND="enemy_portrait"
VARIANTS=2
GENDERS=("female","male","nonbinary")
MAX_PENDING=180
CATEGORIES=("pool","campaign","boss","custom")


def stable_seed(text):
    return int.from_bytes(hashlib.sha256(str(text).encode()).digest()[:4],"big")%2147483648


def _pool_profiles():
    profiles=read("species",{})
    if profiles:return profiles
    config=read("factions",{})
    if config.get("assignment")=="explicit":
        return {k:v for k,v in config.get("factions",{}).items() if v.get("appearance") or v.get("name_pool")}
    return {}

def _genders():
    weights=read("character_rules",{}).get("gender_weights")
    return tuple(k for k,v in weights.items() if v>0) if weights else GENDERS

def _subtype_pool(profile):
    # Explicit module opt-in; nonbiological elemental/crafted forms also
    # require distinct portraits, not a random one from the same people.
    if profile.get("portrait_pool_subtypes") or profile.get("nonbiological") or profile.get("biological") is False:
        return [s for s in profile.get("subtypes",[]) if s.get("weight",1)>0]
    return []

def pool_key(archetype,gender,seed,faction_id=None,subtype_id=None):
    genders=_genders()
    gender=gender if gender in (*GENDERS,*genders) else genders[stable_seed(seed)%len(genders)]
    profile=_pool_profiles().get(faction_id,{})
    subtype=(f":{subtype_id}" if subtype_id in {s["id"] for s in _subtype_pool(profile)} else "")
    return f"pool:{archetype}:{gender}"+(f":{faction_id}" if profile and faction_id else "")+subtype+f":{stable_seed(seed)%VARIANTS}"


def _spec(key,kind,label,**data):
    return {"key":key,"kind":kind,"label":str(label)[:200],**data}


def catalog(db,a):
    """Finite planned keys, with no inference and no portrait creation."""
    items={}
    # Prefer named identities before the reusable pool, so useful images
    # appear early even when a customized campaign exceeds the batch cap.
    from .arena import mission_list
    from .bosses import definitions
    for ch in mission_list(db,a):
        for m in ch.get("missions",[]):
            if m.get("opponents"):continue  # actual saved characters below
            mid=str(m["id"])
            try:
                rank=int(m["rank"]);level=int(m["level"]);size=min(5,max(1,int(m["size"])))
                if not 1<=rank<=max_rank() or not 1<=level<=max_level():continue
            except (ValueError,TypeError,KeyError):continue
            from .campaign_elites import elite_mission
            elite=elite_mission(mid)
            for i in range(size):
                key=f"campaign:{mid}:{i}"
                items[key]=_spec(key,"campaign",elite["encounter"][i]["name"] if elite else f"{m.get('name',mid)} · {i+1}",mission_id=mid,rank=rank,level=level,size=size,index=i)
    # Named bosses have a single distinctive portrait shared across tiers;
    # randomly generated minions use the normal class/gender pool.
    for b in definitions():
        key=f"boss:{b['id']}:0"
        items[key]=_spec(key,"boss",b["name"],boss_id=b["id"],archetype=b["archetype"],description=str(b.get("description",""))[:300],portrait_hint=str(b.get("portrait_hint",""))[:300],**{k:b[k] for k in ("gender","faction_id","subtype","form") if k in b})
    chars=db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==True,Character.deleted==False))
    for c in chars:
        key=f"custom:{c.id}"
        items[key]=_spec(key,"custom",c.name,character_id=c.id,existing=c.portrait)
    # Match the generated portrait to the faction/species, not merely class.
    species=_pool_profiles()
    from .compatibility import matrix
    class_matrix=matrix() if species else {}
    for cid,cl in classes().items():
        available=[(fid,sp) for fid,sp in species.items() if cid in class_matrix.get(fid,{}).get("classes",[])]
        for fid,sp in available if species else [(None,{})]:
            subtype_profiles=_subtype_pool(sp)
            for subtype in subtype_profiles or [{}]:
                sid=subtype.get("id")
                if sid and cid not in class_matrix.get(fid,{}).get("subtypes",{}).get(sid,[]):continue
                for gender in _genders():
                    for variant in range(VARIANTS):
                        key=f"pool:{cid}:{gender}"+(f":{fid}" if fid else "")+(f":{sid}" if sid else "")+f":{variant}"
                        label=f"{cl['name']} · "+(f"{sp.get('name',fid)} · " if fid else "")+(f"{subtype.get('name',sid)} · " if sid else "")+f"{gender} · {variant+1}"
                        items[key]=_spec(key,"pool",label,archetype=cid,gender=gender,variant=variant,**({"faction_id":fid} if fid else {}),**({"subtype":sid} if sid else {}))
    return dict(sorted(items.items(),key=lambda kv: (0 if kv[1]["kind"]=="custom" else 1,)))


def _cache(db,owner):
    rows=db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND))
    # Prefer a completed usable row if an older archive introduced duplicates.
    result={}
    for e in rows:
        key=e.data.get("key")
        if isinstance(key,str) and (key not in result or (e.data.get("image") and not result[key].data.get("image"))):
            result[key]=e
    return result


def _images(db,owner,rows):
    account=db.get(Account,owner)
    images={k:v["id"] for k,v in visible_shared(db,account,KIND,"enemy").items()} if account else {}
    if account:images.update({k:e.data["image"] for k,e in rows.items() if is_shared_id(e.data.get("image")) and shared_path(account.module_id,e.data["image"])})
    ids={e.data.get("image") for e in rows.values() if e.data.get("image") and not is_shared_id(e.data.get("image"))}
    if ids:
        valid=set(db.scalars(select(Media.id).where(Media.owner==owner,Media.id.in_(ids))))
        images.update({k:e.data["image"] for k,e in rows.items() if e.data.get("image") in valid})
    return images


def _pending_character_jobs(db,owner):
    rows=db.scalars(select(Job).where(Job.owner==owner,Job.status.in_(["queued","running"])))
    return {j.payload.get("target") for j in rows if j.payload.get("target") and j.payload.get("generation","full") in ("portrait","full")}


def _status(db,a,items=None,rows=None):
    if items is None:items=catalog(db,a)
    if rows is None:rows=_cache(db,a.id)
    images=_images(db,a.id,rows)
    manual_jobs=_pending_character_jobs(db,a.id)
    cats={k:dict(total=0,ready=0,missing=0,queued=0,running=0,failed=0) for k in CATEGORIES}
    failures=[];details=[]
    snapshots=_snapshots(a,items);signatures=_signature_map(items,snapshots)
    pending=shared_pending(db,KIND,a.module_id,signatures)
    shared=visible_shared(db,a,KIND,"enemy")
    for key,spec in items.items():
        cat=cats[spec["kind"]];cat["total"]+=1
        e=rows.get(key);g=e.data.get("generation",{}) if e else {}
        canonical=canonical_enemy(spec);other=pending.get(key) if canonical else None
        if other is not None:g=other.data.get("generation",{})
        image=spec.get("existing") or images.get(key)
        status=g.get("status","missing")
        if image:
            cat["ready"]+=1
            if status in ("queued","running","failed","paused"):cat[status]=cat.get(status,0)+1
            else:status="complete"
        elif status in ("queued","running","failed","paused"):
            cat[status]=cat.get(status,0)+1
            if status=="failed" and len(failures)<12:
                failures.append({"key":key,"label":spec["label"],"error":str(g.get("error","Generation failed"))[:800]})
        elif spec.get("character_id") in manual_jobs:
            cat["queued"]+=1;status="queued"
        else:cat["missing"]+=1;status="missing"
        meta=shared.get(key,{}) if is_shared_id(image) else {}
        if is_shared_id(image) and meta.get("id")!=image:meta=next((v for v in shared_variants("enemy",key,a.module_id) if v.get("id")==image),{})
        record=e.data if e else {}
        details.append({"key":key,"label":spec["label"],"kind":spec["kind"],"image":image,"status":status,
                        "shared":bool(meta),"share_on_generate":canonical,"manual":bool(record.get("manual") or spec.get("existing")),
                        "module_id":a.module_id,"seed":meta.get("seed",record.get("seed")),"prompt":meta.get("prompt") or g.get("metadata",{}).get("prompt") or record.get("prompt"),
                        "error":str(g.get("error") or "")[:800],"style_id":meta.get("style_id") or g.get("metadata",{}).get("artstyle"),"seconds":meta.get("seconds",g.get("seconds")),"bytes":meta.get("bytes",0),"mode":meta.get("mode",g.get("mode"))})
    counts={k:sum(c.get(k,0) for c in cats.values()) for k in ("total","ready","missing","queued","running","failed","paused")}
    current_pending=sum(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in rows.values())
    max_pending=min(MAX_PENDING,flux.queue_limit(a.settings))
    counts["capacity"]=max(0,max_pending-current_pending)
    return {**counts,"categories":cats,"failures":failures,"variants":VARIANTS,"max_pending":max_pending,"items":details,"module_id":a.module_id,"bytes":shared_bytes(a.module_id)}


def _prepare(db,a,spec,mission_cache=None):
    """Create the prompt once, from exact deterministic campaign identities
    or a saved character. Persist only bounded prompt and key metadata.
    """
    key=spec["key"];kind=spec["kind"];seed=stable_seed(key)
    if kind=="custom":
        c=db.get(Character,spec["character_id"])
        if not c or c.owner!=a.id or not c.enemy or c.deleted:
            raise WorkflowError("Saved enemy is no longer available")
        try:prompt=image_prompt(c.state)
        except (KeyError,TypeError):
            prompt=render("enemy_fallback",name=c.name,archetype=c.archetype)
        seed=int(c.state.get("seed",seed))%2147483648
    elif kind=="campaign":
        from .arena import enemies
        from .campaign_elites import elite_mission,opponents as elite_opponents,portrait_prompt
        m=spec["mission_id"];elite=elite_mission(m)
        if mission_cache is None:mission_cache={}
        if m not in mission_cache:
            fixed_seed=sum(ord(c)*97 for c in m)
            mission_cache[m]=elite_opponents(elite) if elite else enemies(fixed_seed+67,spec["rank"],spec["level"],spec["size"])
        c=mission_cache[m][spec["index"]];prompt=portrait_prompt(elite,spec["index"],c) if elite else image_prompt(c["state"])
        seed=int(c["state"]["seed"])%2147483648
    elif kind=="pool":
        b=foundation(seed,"custom",{"rank":1,"archetype":spec["archetype"],"gender":spec["gender"],**({"faction_id":spec["faction_id"]} if spec.get("faction_id") else {}),**({"subtype":spec["subtype"]} if spec.get("subtype") else {})})
        prompt=image_prompt(b)
    else:
        hints=definitions()["boss_hints"]
        hint=spec.get("portrait_hint") or hints.get(spec["boss_id"],hints["default"])
        from .faction_rules import FACTIONS
        faction=FACTIONS.get(spec.get("faction_id"),{})
        if faction:
            profile=_pool_profiles().get(spec.get("faction_id"),{})
            actor="Adult-presenting nonbiological being" if profile.get("biological") is False or profile.get("nonbiological") else f"Adult {spec.get('gender','person')}"
            hint+=f". {actor} from {faction.get('name',spec['faction_id'])}. {faction.get('theme','')}"
            subtype=next((x for x in profile.get("subtypes",[]) if x.get("id")==spec.get("subtype")),{})
            if subtype:hint+=". Subtype: "+subtype.get("name",spec["subtype"])+". "+subtype.get("portrait_hint",subtype.get("traits",""))
            if spec.get("form"):hint+=". Form: "+str(spec["form"])
        elif spec.get("gender"):hint+=f". Adult {spec['gender']}"
        prompt=render("boss_portrait",label=spec["label"],hint=hint,archetype=classes().get(spec["archetype"],{}).get("name",spec["archetype"]),description=spec["description"])
    return {"key":key,"kind":kind,"label":spec["label"],"spec":{k:v for k,v in spec.items() if k not in ("existing",)},
            "prompt":render("enemy_prefix",portrait=prompt)[:3000],"seed":seed}


def _settings(a,category="reusable_opponent",overrides=None):
    s=normalize_generation_settings(a.settings)
    keys=("comfy_mode","comfy_url","portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance","lora","lora_strength","workflow_overrides","art_direction","flux_config")
    return image_settings({k:copy.deepcopy(s[k]) for k in keys if k in s},category,overrides=overrides)

def _snapshots(a,items,overrides=None):
    return {category:_settings(a,category,overrides) for category in {enemy_category(item) for item in items.values()}}

def _signature_map(items,snapshots):
    signatures={k:signature_for(v) for k,v in snapshots.items()}
    return {k:signatures[enemy_category(item)] for k,item in items.items()}

def graph_for(s,data):
    category=enemy_category(data)
    if not s.get("_art_direction_snapshot"):s=image_settings(s,category)
    s=dict(s);composition=generation_prompt(s,category,data["prompt"])
    return flux.image_graph(s,composition["prompt"],int(data["seed"]),composed=True)

def _client(s):return flux.image_client(s)


@router.get("")
def preview(db=Depends(get_db),a:Account=Depends(account)):
    return _status(db,a)


class QueueOptions(BaseModel):
    retry_failed:bool=False
    restart_unfinished:bool=False
    keys:list[str]|None=None
    regenerate:bool=False
    replace_manual:bool=False
    style_id:str|None=None
    prompt_overrides:dict=Field(default_factory=dict)


class EnemyImage(BaseModel):
    key:str
    media_id:str

@router.put("/image")
def assign_image(options:EnemyImage,db=Depends(get_db),a:Account=Depends(account)):
    from fastapi import HTTPException
    with gear_lock:
        spec=catalog(db,a).get(options.key);m=db.get(Media,options.media_id)
        if not spec or not m or m.owner!=a.id:raise HTTPException(404,"Unknown enemy portrait or image")
        row=_cache(db,a.id).get(options.key)
        if row and row.data.get("generation",{}).get("status") in ("queued","running","paused"):
            raise HTTPException(409,"Wait for or cancel queued generation before uploading replacement")
        if spec.get("kind")=="custom":
            c=db.get(Character,spec["character_id"])
            if not c or c.owner!=a.id:raise HTTPException(404,"Enemy missing")
            c.portrait=m.id
        data={"key":options.key,"kind":spec["kind"],"label":spec["label"],"spec":{k:v for k,v in spec.items() if k!="existing"},
              "image":m.id,"manual":True,"variants":remember_variant(row.data) if row else [],"module_id":a.module_id,"generation":{"status":"complete","step":"manual upload","mode":"manual"}}
        if row:row.data=data
        else:db.add(Entry(owner=a.id,kind=KIND,name=options.key,data=data))
        db.commit()
        return _status(db,a)

@router.post("/queue")
def queue(options:QueueOptions=QueueOptions(),db=Depends(get_db),a:Account=Depends(account)):
    try:return queue_impl(options,db,a)
    except ValueError as exc:raise HTTPException(422,str(exc)[:800])

def queue_impl(options,db,a,*,plan_settings=None,batch_id=None,summary=False):
    # Same lock as character/gear mutations and portable import. No model call.
    from .jobs import queue_lock
    if options.prompt_overrides.get("manual_prompt") and len(options.keys or [])!=1:raise HTTPException(422,"Manual prompt override requires exactly one asset")
    overrides={**options.prompt_overrides,**({"style_id":options.style_id} if options.style_id else {})}
    with queue_lock,gear_lock:
        db.refresh(a)
        items=catalog(db,a);rows=_cache(db,a.id);images=_images(db,a.id,rows);manual=_pending_character_jobs(db,a.id)
        from types import SimpleNamespace
        profile=a if plan_settings is None else SimpleNamespace(settings=plan_settings,module_id=a.module_id)
        snapshots=_snapshots(profile,items,overrides);signatures=_signature_map(items,snapshots);pending=shared_pending(db,KIND,a.module_id,signatures)
        capacity=max(0,min(MAX_PENDING,flux.queue_limit(profile.settings))-sum(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in rows.values()))
        queued=0;added_keys=[];blocked_keys=[];mission_cache={}
        keys=list(dict.fromkeys(options.keys)) if options.keys is not None else list(items)
        if len(keys)>2000 or any(k not in items for k in keys):raise HTTPException(422,"Unknown enemy portrait selection")
        if options.regenerate and not options.keys:raise HTTPException(422,"Select portraits to regenerate")
        for key in keys:
            spec=items[key]
            if queued>=capacity:break
            if (spec.get("existing") and not (options.regenerate and options.replace_manual)) or (key in images and not options.regenerate and not options.retry_failed) or spec.get("character_id") in manual:continue
            e=rows.get(key);oldgen=e.data.get("generation",{}) if e else {}
            canonical=canonical_enemy(spec)
            if canonical and key in pending:blocked_keys.append(key);continue
            if e and e.data.get("manual") and not options.replace_manual:continue
            if oldgen.get("status") in ("queued","running","paused"):continue
            if oldgen.get("status")=="failed" and not options.retry_failed and not options.regenerate:continue
            if key in images and not options.regenerate and oldgen.get("status")!="failed":continue
            try:data=_prepare(db,a,spec,mission_cache)
            except Exception:
                # A changed/deleted custom mission won't block the rest.
                continue
            settings=copy.deepcopy(snapshots[enemy_category(spec)])
            if options.regenerate or settings.get("seed_mode")=="random":
                import secrets
                data["seed"]=secrets.randbelow(2147483648)
            gen={"status":"queued","step":"waiting","settings":settings,"mode":settings.get("comfy_mode","mock"),"signature":signatures[key],"batch_id":batch_id}
            if (not options.restart_unfinished and oldgen.get("settings")==settings and oldgen.get("prompt_id")
                and oldgen.get("status")=="failed" and "Timed out" in str(oldgen.get("error",""))
                and e.data.get("prompt")==data["prompt"]):
                gen["prompt_id"]=oldgen["prompt_id"]
            old_image=spec.get("existing") or images.get(key)
            old_data=e.data if e else {"image":old_image,"manual":bool(spec.get("existing"))}
            data.update(image=old_image,generation=gen,shared=canonical,module_id=a.module_id,**({"content_pack":copy.deepcopy(current_pack())} if current_pack() else {}),regenerate_shared=bool(options.regenerate or (e and e.data.get("regenerate_shared"))),
                        replace_manual=bool(options.replace_manual),manual=bool(old_data.get("manual")),variants=remember_variant(old_data))
            if e:e.data=data
            else:
                e=Entry(owner=a.id,kind=KIND,name=key,data=data);db.add(e)
            queued+=1;added_keys.append(key)
        db.commit()
        result={"added":queued,"added_keys":added_keys,"blocked_keys":blocked_keys}
        return result if summary else {**_status(db,a),**result}


@router.post("/cancel")
def cancel(db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        count=0
        for e in _cache(db,a.id).values():
            g=e.data.get("generation",{})
            if g.get("status") in ("queued","paused"):
                e.data={**e.data,"generation":{**g,"status":"cancelled","step":"cancelled"}}
                count+=1
        from .art_direction import cancel_master_namespace
        cancel_master_namespace(db,a,"enemy")
        db.commit()
        return {**_status(db,a),"cancelled":count}


def _get(db,id):
    e=db.get(Entry,id)
    return e if e and e.kind==KIND else None


def _write(db,e,patch=None,fields=None):
    d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
    g.update(patch or {});g["updated"]=time.time()
    d["generation"]=g;d.update(fields or {})
    e.data=d;db.commit()


def _update(id,patch=None,fields=None):
    with gear_lock,Session() as db:
        e=_get(db,id)
        if not e:return False
        _write(db,e,patch,fields);return True


def resume_enemy_portraits():
    with gear_lock,Session() as db:
        for e in db.scalars(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="running")):
            d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
            if g.get("submitting"):
                g.update(status="failed",step="failed",error="Generation stopped during submission. Retry explicitly.",submitting=False)
            else:g.update(status="queued",step="resuming",error=None)
            d["generation"]=g;e.data=d
        db.commit()


def claim_enemy_portrait():
    from .art_direction import fill_plan
    fill_plan("enemy",Session)
    with gear_lock,Session() as db:
        e=db.scalar(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="queued")
                    .order_by(Entry.created,Entry.id).limit(1))
        if not e:return None
        a=db.get(Account,e.owner)
        if not a:return None
        from .module_registry import valid_module
        if not valid_module(a.module_id):
            _write(db,e,{"status":"failed","step":"failed","error":"Required module unavailable or invalid"});return None
        with module_scope(a.module_id):
            if e.data.get("shared") and not canonical_enemy(e.data.get("spec",{})):
                _write(db,e,{"status":"failed","step":"failed","error":"Shared enemy definition no longer canonical"});return None
            if e.data.get("shared") and not e.data.get("regenerate_shared"):
                existing=find_variant("enemy",e.data.get("key"),e.data.get("generation",{}).get("signature"),a.module_id,allow_legacy=not e.data.get("generation",{}).get("signature"))
                if existing:
                    _write(db,e,{"status":"complete","step":"existing module portrait","error":None},{"image":existing["id"],"manual":False});return None
            settings=e.data.get("generation",{}).get("settings") or _settings(a,enemy_category(e.data))
            _write(db,e,{"status":"running","step":"starting","error":None,"settings":settings,"mode":settings.get("comfy_mode","mock")})
        return e.id


def _custom(db,e):
    if e.data.get("kind")!="custom":return None
    c=db.get(Character,e.data.get("spec",{}).get("character_id"))
    if not c or c.owner!=e.owner or not c.enemy or c.deleted:
        raise WorkflowError("Saved enemy is no longer available")
    db.refresh(c)
    return c


async def execute_enemy_portrait(id):
    with Session() as db:
        e=_get(db,id)
        if not e:return
        a=db.get(Account,e.owner)
        if not a:return
        module_id=a.module_id;pack=copy.deepcopy(e.data.get("content_pack") or {})
    try:
        from .module_registry import valid_module
        if not valid_module(module_id):raise WorkflowError("Required module is unavailable or invalid")
        with module_scope(module_id,pack):
            await _execute_enemy_portrait(id)
    except asyncio.CancelledError:raise
    except Exception as exc:
        _update(id,{"status":"failed","step":"failed","error":str(exc)[:2000],"submitting":False})


async def _execute_enemy_portrait(id):
    try:
        with gear_lock,Session() as db:
            e=_get(db,id)
            if not e:return
            c=_custom(db,e)
            if c is not None and c.portrait and not (e.data.get("replace_manual") and c.portrait==e.data.get("image")):
                _write(db,e,{"status":"complete","step":"existing portrait","error":None},{"image":c.portrait})
                return
            data=copy.deepcopy(e.data);owner=e.owner
        gen=data["generation"];settings=gen["settings"];cl=_client(settings);started=time.monotonic()
        name,p,graph,digest=graph_for(settings,data)
        metadata=gen.get("metadata") if gen.get("prompt_id") else None
        if metadata is None:metadata=flux.graph_metadata(p,graph,settings)
        _update(id,{"step":"validating","profile":name,"hash":digest,"metadata":metadata})
        if gen.get("submitting") and not gen.get("prompt_id"):gen["prompt_id_submitting"]=True
        def persist(patch,step):
            _update(id,{**patch,"step":step,"submitting":patch.get("prompt_id_submitting",False)})
        outputs=await flux.wait_image(cl,graph,settings,gen,pid_key="prompt_id",persist=persist,progress=lambda step:_update(id,{"step":step}))
        raw=await flux.download_image(cl,extract_output(outputs,p),settings)
        release=await flux.release_after_image(cl,settings)
        with gear_lock,Session() as db:
            e=_get(db,id)
            if not e:return
            c=_custom(db,e)
            # If the user added a portrait while the GPU ran, do not overwrite it.
            mid=c.portrait if c is not None and c.portrait and not (data.get("replace_manual") and c.portrait==data.get("image")) else None
            if not mid and data.get("shared") and canonical_enemy(data.get("spec",{})):
                mid=store_shared(active_module_id(),"enemy",data["key"],raw,{"prompt":metadata["prompt"],"seed":metadata["seed"],"style_id":metadata.get("artstyle"),"signature":settings_signature(settings),"family":"configured" if gen.get("signature") else "legacy","seconds":round(time.monotonic()-started,3),"format":settings.get("output_format","jpeg"),
                        "settings":{**settings,**(metadata.get("parameters") or {})},"mode":settings.get("comfy_mode","mock"),"profile":name,"hash":digest,"workflow_sha256":metadata.get("workflow_sha256")})
            if not mid:mid=store_image(db,owner,raw,"enemy-"+id+".jpg",quality=settings.get("jpeg_quality",80),format=settings.get("output_format","jpeg"),compression=settings.get("image_compression",True))
            if c is not None and (not c.portrait or (data.get("replace_manual") and c.portrait==data.get("image"))):c.portrait=mid
            _write(db,e,{"status":"complete","step":"complete","error":None,"submitting":False,"seconds":round(time.monotonic()-started,3),"metadata":metadata,"model_release":release},{"image":mid,"manual":False})
    except asyncio.CancelledError:raise
    except Exception as e:
        _update(id,{"status":"failed","step":"failed","error":str(e)[:2000],"submitting":False})


def _fill(cache,cid,gender,seed,fixed=None,faction_id=None,subtype_id=None):
    if fixed and fixed in cache:return fixed,cache[fixed]
    key=pool_key(cid,gender,seed,faction_id,subtype_id)
    if key in cache:return key,cache[key]
    # Some variants may have completed before another. Deterministic
    # same-class/gender fallback while the queue runs.
    sibling=key.rsplit(":",1)[0]+":"+str(1-int(key.rsplit(":",1)[1]))
    return key,cache.get(sibling)


def apply_enemy_portraits(db,account,enemies,*,fixed_key=None):
    cache=_images(db,account.id,_cache(db,account.id))
    for i,c in enumerate(enemies):
        # Saved enemy characters always use their own portrait.
        if c.get("id"):
            key=f"custom:{c['id']}";c["portrait_key"]=key
            if not c.get("portrait"):c["portrait"]=cache.get(key)
            continue
        st=c["state"];fixed=f"{fixed_key}:{i}" if fixed_key else None
        key,mid=_fill(cache,st["archetype"],st.get("gender"),st.get("seed",i),fixed,st.get("faction_id"),st.get("subtype"))
        # Preserve the fixed key even when the reusable pool is incomplete.
        c["portrait_key"]=fixed or key
        if not c.get("portrait"):c["portrait"]=mid
    return enemies


def apply_snapshot_portraits(db,account,state):
    """Hydrate a missing portrait in old or in-progress snapshots only."""
    summons=[u for u in state.get("units",[]) if u.get("summon") and not u.get("portrait")]
    if summons:
        from .mission_backgrounds import background_map
        shared=background_map(db,account)
        for u in summons:u["portrait"]=shared.get(u.get("asset_key") or "summon:"+str(u.get("summon_id","")))
    if not any(u.get("side")=="B" and not u.get("portrait") and not u.get("summon") for u in state.get("units",[])):return state
    cache=_images(db,account.id,_cache(db,account.id))
    for i,u in enumerate([u for u in state.get("units",[]) if u.get("side")=="B" and not u.get("summon")]):
        if u.get("portrait"):continue
        if u.get("character"):
            c=db.get(Character,u["character"])
            if c and c.owner==account.id:u["portrait"]=c.portrait or cache.get(f"custom:{c.id}")
            continue
        fixed=u.get("portrait_key")
        if not fixed:
            if state.get("mission"):fixed=f"campaign:{state['mission']}:{i}"
            elif state.get("boss_id"):fixed=f"boss:{state['boss_id']}:{i}"
        seed=u.get("appearance_seed") if u.get("appearance_seed") is not None else f"{state.get('seed')}:{u.get('name')}:{i}"
        _,mid=_fill(cache,u["archetype"],u.get("gender"),seed,fixed,u.get("faction_id"),u.get("subtype"))
        u["portrait"]=mid
    return state


def portable_cache_data(data,character_ids,media_ids):
    """Validate/sanitize imported cache records. Incomplete work requires a
    fresh explicit Settings click; never resume a prompt from another host.
    """
    if not isinstance(data,dict):raise ValueError("Invalid enemy portrait cache record")
    kind=data.get("kind")
    if kind not in CATEGORIES:raise ValueError("Invalid enemy portrait kind")
    raw=data.get("spec")
    if not isinstance(raw,dict):raise ValueError("Invalid enemy portrait spec")
    label=str(data.get("label","Enemy"))[:200]
    spec={}
    def string(key,maxlen=100):
        v=raw.get(key)
        if not isinstance(v,str) or not v or len(v)>maxlen:raise ValueError("Invalid enemy portrait key")
        return v
    def number(key,lo,hi):
        v=raw.get(key)
        if type(v) is not int or not lo<=v<=hi:raise ValueError("Invalid enemy portrait index")
        return v
    if kind=="custom":
        cid=string("character_id")
        if cid not in character_ids:return None # purged saved enemy
        spec["character_id"]=cid;key=f"custom:{cid}"
    elif kind=="campaign":
        mid=string("mission_id")
        spec={"mission_id":mid,"index":number("index",0,4),"rank":number("rank",1,max_rank()),"level":number("level",1,max_level()),"size":number("size",1,5)}
        if spec["index"]>=spec["size"]:raise ValueError("Invalid enemy portrait mission index")
        key=f"campaign:{mid}:{spec['index']}"
    elif kind=="boss":
        bid=string("boss_id")
        spec={"boss_id":bid,"archetype":string("archetype",80),"description":str(raw.get("description",""))[:300]}
        key=f"boss:{bid}:0"
    else:
        cid=string("archetype",80);gender=string("gender",16);variant=number("variant",0,VARIANTS-1)
        if gender not in (*GENDERS,*_genders()):raise ValueError("Invalid enemy portrait gender")
        spec={"archetype":cid,"gender":gender,"variant":variant}
        faction_id=raw.get("faction_id")
        if faction_id is not None:
            if faction_id not in _pool_profiles():raise ValueError("Invalid enemy portrait faction")
            spec["faction_id"]=faction_id
        subtype_id=raw.get("subtype")
        if subtype_id is not None:
            if not isinstance(subtype_id,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,79}",subtype_id):raise ValueError("Invalid enemy portrait subtype")
            if not faction_id:raise ValueError("Subtype requires a people")
            spec["subtype"]=subtype_id
        key=f"pool:{cid}:{gender}"+(f":{faction_id}" if faction_id else "")+(f":{subtype_id}" if subtype_id else "")+f":{variant}"
    if data.get("key")!=key:raise ValueError("Enemy portrait key/spec mismatch")
    image=data.get("image")
    if image and (not isinstance(image,str) or image not in media_ids) and not (is_shared_id(image) and shared_path(active_module_id(),image)):
        image=None # an old cache may point to a deleted image; keep other data
    gen=data.get("generation",{})
    if not isinstance(gen,dict):gen={}
    generation={"status":"complete" if image else "cancelled","step":"imported" if image else "waiting for explicit generation"}
    if gen.get("mode") in ("mock","live"):generation["mode"]=gen["mode"]
    return {"key":key,"kind":kind,"label":label,"spec":_spec(key,kind,label,**spec),"seed":stable_seed(key),"image":image,"manual":bool(data.get("manual") and image),"shared":bool(is_shared_id(image)),"module_id":active_module_id(),"variants":portable_variant_history(data,media_ids),"generation":generation}


def remap_cache_key(data):
    spec=data["spec"];kind=data["kind"]
    if kind=="custom":key=f"custom:{spec['character_id']}"
    elif kind=="campaign":key=f"campaign:{spec['mission_id']}:{spec['index']}"
    elif kind=="boss":key=f"boss:{spec['boss_id']}:0"
    else:key=f"pool:{spec['archetype']}:{spec['gender']}"+(f":{spec['faction_id']}" if spec.get("faction_id") else "")+(f":{spec['subtype']}" if spec.get("subtype") else "")+f":{spec['variant']}"
    data["key"]=spec["key"]=key
    return key
