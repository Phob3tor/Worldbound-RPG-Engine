"""Generation timing for the single, durable generation worker.

Queue state is the authority for which assets still need work. Telemetry is an
append-only (per generation run) set of checkpointed durations, independent of
the browser. No prompt, user text, model output or remote URL enters telemetry.
"""
from __future__ import annotations

import asyncio
import copy
import hashlib
import json
import logging
import math
import os
import time
from collections import defaultdict
from contextvars import ContextVar
from statistics import median
from typing import Literal

from fastapi import APIRouter,Depends
from sqlalchemy import event,inspect,select,func
from .auth import account
from .db import Account,Entry,Job,GenerationTiming,Session,get_db,uid

router=APIRouter(prefix="/api/generation")
LOG=logging.getLogger(__name__)
ACTIVE={"queued","running","paused"}
TERMINAL={"complete","failed","cancelled","skipped"}
ENTRY_NAMES={"gear":"gear","enemy_portrait":"enemy","mission_background":"background","relationship":"relationship","discovery_artifact":"artifact","implant":"implant"}
PLAN_KIND="art_generation_plan"
PREVIEW_PLAN_KIND="asset_preview_plan"
META="_timing"
MIN_SAMPLES=3
MAX_SAMPLES=24
_live=ContextVar("generation_timing",default=None)
_keys=ContextVar("request_timing_keys",default=None)

def _meta(container,previous,status,ts,batch,new=False,plan=False):
    """Attach an inexpensive batch identifier and pause ledger to queue snapshots."""
    m=dict(container.get(META) or {})
    old=(previous or {}).get("status")
    if not m and status in ACTIVE|{"dispatching"}:
        m={"id":uid(),"batch":batch,"enqueued":ts,"pauses":[]}
    elif m and status=="queued" and old=="complete" and not plan:
        m={"id":uid(),"batch":batch,"enqueued":ts,"pauses":[]}
    if not m:return None
    if status=="paused" and not m.get("pause_started"):
        m["pause_started"]=ts
    elif status!="paused" and m.get("pause_started"):
        start=m.pop("pause_started")
        m["pauses"]=[*m.get("pauses",[]),[start,ts]][-200:]
    if status in TERMINAL and old!=status:m["finished"]=ts
    elif status in ACTIVE|{"dispatching"}:m.pop("finished",None)
    return m

@event.listens_for(Session,"before_flush")
def _queue_metadata(db,flush_context,instances):
    # One request normally enqueues a batch in one transaction. Explicit
    # master-plan IDs link work enqueued over multiple, restartable refills.
    batch=uid();ts=time.time()
    for row in list(db.new)+list(db.dirty):
        if isinstance(row,Job):
            p=dict(row.payload or {});state=row.status or "queued"
            if row in db.new:p.pop(META,None)
            old_status=inspect(row).attrs.status.history.deleted
            previous={"status":old_status[0]} if old_status else {"status":state}
            m=_meta(p,previous,state,ts,p.get("private_art_plan") or p.get("asset_preview_plan") or batch)
            if m and m!=p.get(META):row.payload={**p,META:m}
        elif isinstance(row,Entry) and (row.kind in ENTRY_NAMES or row.kind in (PLAN_KIND,PREVIEW_PLAN_KIND)):
            data=dict(row.data or {});plan=row.kind in (PLAN_KIND,PREVIEW_PLAN_KIND)
            g=data if plan else dict(data.get("generation") or {})
            state=g.get("status")
            if not state:continue
            if row in db.new:g.pop(META,None)
            hist=inspect(row).attrs.data.history.deleted
            previous=hist[0] if hist else data
            if not plan:previous=previous.get("generation",{})
            m=_meta(g,previous,state,ts,g.get("batch_id") or batch,plan=plan)
            if m and m!=g.get(META):
                row.data={**data,META:m} if plan else {**data,"generation":{**g,META:m}}

def _hash(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()

_IMAGE_FIELDS=("model","clip_l","t5","vae","width","height","steps","guidance","cfg","flux_guidance","sampler","scheduler","denoise","model_precision","text_encoder_precision","batch_size","lora","lora_strength","release_model","output_format","image_compression","jpeg_quality","retry_count")
_LORA_FIELDS=("model","model_strength","clip_strength","model_family")
_TEXT_FIELDS=("llm_model","llm_context_size","llm_gpu_layers","llm_keep_gpu_loaded","temperature","max_tokens","top_p","top_k","min_p","repetition_penalty","dtype","device_map","backend","max_retries","increase_tokens")

def _flow_key(settings,profile):
    # Include source file digest and mapping overrides; never store the file
    # path or any mapped string in public results.
    from .comfy import profile_graph
    override=settings.get("workflow_overrides",{}).get(profile)
    try:_,_,source=profile_graph(profile,override)
    except Exception:source=None
    return {"name":profile,"sha":source,"mapping":override}

def _image_settings(s,category):
    if s.get("_category")==category:return s
    from .art_direction import image_settings
    if category=="equipment":s={**s,"height":s.get("width",256)}
    elif category=="profile_picture":
        size=min(s.get("width",256),s.get("height",256));s={**s,"width":size,"height":size}
    return image_settings(s,category)

def fingerprint(settings,category,phase):
    """Comparable work only: mode/server, model, workflow, size, steps,
    LoRA stack and other speed-relevant execution configuration."""
    mode=settings.get("comfy_mode","mock")
    url=os.getenv("UD_MOCK_URL","http://127.0.0.1:8188") if mode=="mock" else settings.get("comfy_url","http://host.docker.internal:8188")
    fields={"phase":phase,"category":category,"server":str(url).rstrip("/"),"mode":mode}
    if phase=="image":
        s=_image_settings(settings,category)
        fields.update(parameters={k:s.get(k) for k in _IMAGE_FIELDS},loras=[{k:l.get(k) for k in _LORA_FIELDS} for l in s.get("_loras",[]) if isinstance(l,dict)],workflow=_flow_key(s,s.get("portrait_profile","flux_fp8")))
        return _hash(fields),max(1,min(8,int(s.get("batch_size") or 1)))
    from .llm_management import resolved_parameters,profile_name
    overrides=settings.get("_timing_llm_overrides")
    params=resolved_parameters(settings,overrides)
    fields.update(parameters={k:params.get(k) for k in _TEXT_FIELDS},workflow=_flow_key(settings,profile_name(settings,overrides)),language=settings.get("bio_language","en"))
    return _hash(fields),1

def _phase(category,phase,settings,done=False):
    try:
        from .content import active_module_id
        cache=_keys.get()
        k=(active_module_id(),category,phase,_hash(settings)) if cache is not None else None
        if cache is not None and k in cache:key,units=cache[k]
        else:
            key,units=fingerprint(settings,category,phase)
            if cache is not None:cache[k]=(key,units)
    except Exception:key,units=None,1
    return {"category":category,"phase":phase,"key":key,"units":units,"done":bool(done)}

def _job_specs(j):
    p=j.payload or {};r=j.result or {};s=p.get("settings",{})
    if p.get("personal_story"):return [_phase("personal_story","text",s,j.status=="complete")]
    if p.get("chronicle_lore"):return [_phase("chronicle_text","text",s,r.get("chronicle_text") and j.status=="complete")]
    if p.get("costume_art"):return [_phase("character_portrait","image",s,r.get("portrait") and j.status=="complete")]
    if p.get("rivalry_art"):
        nemesis=p.get("activity_kind")=="nemesis"
        return [_phase(p.get("_category") or ("nemesis_portrait" if nemesis else "crisis_background"),"image",s,r.get("portrait") and j.status=="complete")] if p.get("phase")=="image" else [_phase(("nemesis_description" if nemesis else "crisis_description"),"text",s,r.get("description") and j.status=="complete")]
    if p.get("asset_preview"):return [_phase(s.get("_category") or "character_portrait","image",s,r.get("images") and j.status=="complete")]
    if p.get("vehicle_art"):return [_phase("vehicle_portrait","image",s,r.get("portrait") and j.status=="complete")]
    kind=p.get("private_art_kind")
    if kind:
        cat={"private_character":"character_portrait","private_gear":"equipment","private_avatar":"profile_picture"}.get(kind,"character_portrait")
        return [_phase(cat,"image",s,r.get("portrait"))]
    if p.get("flux_test"):return [_phase(s.get("_category") or "character_portrait","image",s,r.get("images") and j.status=="complete")]
    if p.get("llm_lab"):return [_phase("llm_test","text",{**s,"_timing_llm_overrides":p.get("request",{}).get("parameters",{})},j.status=="complete" and r.get("valid"))]
    if p.get("profile_avatar"):return [_phase("profile_picture","image",s,r.get("portrait"))]
    mode=p.get("generation","full")
    specs=[]
    if mode in ("full","portrait"):specs.append(_phase("character_portrait","image",s,r.get("portrait")))
    if mode in ("full","bio"):specs.append(_phase("biography","text",s,r.get("identity")))
    return specs

def _entry_specs(e,fallback=None):
    from .art_direction import background_category,enemy_category
    d=e.data;g=d.get("generation",{});s=g.get("settings") or fallback or {}
    if e.kind in ("discovery_artifact","implant"):
        return [_phase("equipment","image",s,g.get("image_done")),_phase("artifact_description" if e.kind=="discovery_artifact" else "implant_description","text",s,g.get("lore_done"))]
    if e.kind=="enemy_portrait":return [_phase(enemy_category(d),"image",s,g.get("status")=="complete")]
    if e.kind=="mission_background":
        task=g.get("task","image");specs=[]
        if task in ("image","both"):specs.append(_phase(background_category(d),"image",s,g.get("image_done")))
        if task in ("lore","both"):specs.append(_phase("asset_description","text",s,g.get("lore_status")=="complete"))
        return specs
    if e.kind=="gear":
        out=[_phase("equipment","image",s,d.get("image") and not g.get("regenerate_portrait"))]
        if not g.get("portrait_only"):out.append(_phase("gear_description","text",s,g.get("description_generated")))
        return out
    return [_phase("relationship_story","text",s,g.get("status")=="complete")]

def _raw(row):
    if isinstance(row,Job):
        p=row.payload;r=row.result or {}
        b=p.get("base") or {};n=b.get("assigned_name") or r.get("identity") or {}
        label=(p.get("asset_preview_label") or " ".join(str(n.get(k,"")) for k in ("first_name","last_name")).strip()
               or p.get("private_art_kind") or ("Vehicle portrait" if p.get("vehicle_art") else None) or ("Chronicle text" if p.get("chronicle_lore") else None) or ("Costume portrait" if p.get("costume_art") else None) or ((("Rival portrait" if p.get("activity_kind")=="nemesis" else "Crisis art") if p.get("phase")=="image" else ("Rival story" if p.get("activity_kind")=="nemesis" else "Crisis story")) if p.get("rivalry_art") else None) or ("FLUX test" if p.get("flux_test") else "LLM test" if p.get("llm_lab") else "Profile picture" if p.get("profile_avatar") else "Character"))
        namespace="preview" if p.get("asset_preview") else "private" if p.get("private_art_kind") or p.get("vehicle_art") or p.get("chronicle_lore") or p.get("rivalry_art") or p.get("costume_art") else "lab" if p.get("flux_test") or p.get("llm_lab") else "private" if p.get("profile_avatar") else "recruit"
        return {"id":row.id,"owner":row.owner,"namespace":namespace,"status":row.status,"step":row.step,"label":label,
                "meta":p.get(META,{}),"plan":p.get("private_art_plan") or p.get("asset_preview_plan"),"created":row.created,"updated":row.updated,
                "settings":p.get("settings",{}),"pack":p.get("content_pack"),"module":p.get("module_id")}
    d=row.data;g=d.get("generation",{})
    return {"id":row.id,"owner":row.owner,"namespace":ENTRY_NAMES[row.kind],"status":g.get("status"),"step":g.get("step"),
            "label":d.get("label") or d.get("name") or row.name,"meta":g.get(META,{}),"plan":g.get("batch_id"),
            "created":row.created,"updated":g.get("updated",row.created),"settings":g.get("settings",{}),"pack":d.get("content_pack"),"module":d.get("module_id")}

def _specs(row,module,settings=None):
    from .content import module_scope
    r=_raw(row)
    with module_scope(r.get("module") or module,r.get("pack")):
        return _job_specs(row) if isinstance(row,Job) else _entry_specs(row,settings)

class _Run:
    def __init__(self,id,owner,namespace,batch,resource,created,data,specs,module,pack,settings):
        self.id,self.owner,self.namespace,self.batch,self.resource,self.created=id,owner,namespace,batch,resource,created
        self.data=copy.deepcopy(data or {});self.specs=specs;self.module=module;self.pack=pack;self.settings=settings
        self.data.setdefault("phases",{});self.data.setdefault("active_seconds",0)
        self.data["active_category"]=None
        self.output_anchor=None
        self.last=time.monotonic();self.persisted=0
        self.data.setdefault("started",time.time())
        self.data.setdefault("requested",[s["category"] for s in specs if not s["done"]])
    def tick(self,force=False):
        t=time.monotonic();delta=max(0,t-self.last);self.last=t
        self.data["active_seconds"]+=delta
        category=self.data.get("active_category")
        if category:self.data["phases"][category]["seconds"]+=delta
        if force or t-self.persisted>=1.5:self.persist()
    def persist(self,status="running"):
        try:
            with Session() as db:
                row=db.get(GenerationTiming,self.id)
                if not row:
                    row=GenerationTiming(id=self.id,owner=self.owner,namespace=self.namespace,batch=self.batch,resource=self.resource,created=self.created);db.add(row)
                row.data=copy.deepcopy(self.data);row.updated=time.time();row.status=status
                row.finished=row.updated if status in TERMINAL else None
                db.commit()
            self.persisted=time.monotonic()
        except Exception as exc:
            # Telemetry is optional; a database error here must not lose a
            # character or discard a successfully generated image.
            LOG.warning("Generation timing checkpoint failed: %s",type(exc).__name__)
    def begin(self,phase,settings):
        self.tick()
        chosen=next((x for x in self.specs if x["phase"]==phase),None)
        if not chosen:return
        category=chosen["category"];old=self.data.get("active_category")
        if old and old!=category and self.data["phases"][old].get("outputs",0):
            self.data["phases"][old]["status"]="complete"
        self.data["active_category"]=category
        state=self.data["phases"].setdefault(category,{"phase":phase,"seconds":0.0,"outputs":0,"attempts":0,"pids":[],"status":"running"})
        # The effective settings passed by each engine stage are authoritative.
        # Use the same queued key for settings resolution; if actual settings
        # differ, never mix unlike runtimes.
        try:
            from .content import module_scope
            with module_scope(self.module,self.pack):
                key,units=fingerprint(settings or self.settings,category,phase)
        except Exception:key,units=chosen["key"],chosen["units"]
        if state.get("key") and state["key"]!=key:
            # Retry with changed settings: retain total active time, but do
            # not contaminate the new configuration's predictive sample.
            state={"phase":phase,"seconds":0.0,"outputs":0,"attempts":0,"pids":[],"status":"running"}
            self.data["phases"][category]=state
        state.update(key=key,expected_units=units,status="running")
        # Safe metadata for distinguishing history; do not retain paths, raw
        # service endpoints, prompts, model output or original request JSON.
        try:
            from .content import module_scope
            with module_scope(self.module,self.pack):
                config=settings or self.settings
                if phase=="image":
                    config=_image_settings(config,category)
                    state["config"]={"mode":config.get("comfy_mode","mock"),"profile":config.get("portrait_profile"),
                        **{k:config.get(k) for k in ("width","height","steps","batch_size")}}
                    from .comfy import profile_graph
                    profile_name=config.get("portrait_profile","flux_fp8")
                    p,_,_=profile_graph(profile_name,config.get("workflow_overrides",{}).get(profile_name))
                    spec=p["output"];self.output_anchor=(str(spec["node"]),spec["key"])
                else:
                    from .llm_management import profile_name
                    state["config"]={"mode":config.get("comfy_mode","mock"),"profile":profile_name(config,config.get("_timing_llm_overrides"))}
        except Exception:pass
        self.persist()
    def finish(self,status,specs):
        self.tick()
        bycat={s["category"]:s for s in specs}
        for category,state in self.data["phases"].items():
            success=bycat.get(category,{}).get("done",False)
            if success and state.get("outputs",0)>0:state["status"]="complete"
            elif status=="complete" and state.get("outputs",0)>0 and category!="llm_test":state["status"]="complete"
            elif status in TERMINAL:state["status"]="failed" if status=="failed" or category=="llm_test" else "cancelled"
        self.data["active_category"]=None
        self.persist(status)

async def execute(resource,fn,is_job=True):
    """Wrap a claimed job without changing its durable engine semantics."""
    cls=Job if is_job else Entry
    run=None
    try:
        with Session() as db:
            row=db.get(cls,resource)
            if row:
                r=_raw(row);a=db.get(Account,r["owner"])
                if a:
                    m=r["meta"];key=m.get("id") or resource;previous=db.get(GenerationTiming,key)
                    if previous and (previous.owner!=a.id or previous.resource!=resource):
                        key=uid();previous=None
                    restored=copy.deepcopy(previous.data) if previous else {}
                    if previous and previous.status in ("running","interrupted"):
                        # The remote prompt may have kept executing while this
                        # application was offline. Preserve measured runtime and
                        # output counts, but don't train ETA on that partial
                        # observation of an otherwise successful generation.
                        for state in restored.get("phases",{}).values():
                            if state.get("status")!="complete":state["partial_observation"]=True
                    run=_Run(key,a.id,r["namespace"],m.get("batch") or r["plan"] or resource,resource,m.get("enqueued",r["created"]),
                             restored,_specs(row,a.module_id,a.settings),r.get("module") or a.module_id,r.get("pack"),r["settings"])
                    run.persist()
    except Exception as exc:LOG.warning("Could not start generation timing: %s",type(exc).__name__)
    token=_live.set(run)
    interrupted=False
    try:return await fn(resource)
    except asyncio.CancelledError:
        interrupted=True;raise
    finally:
        _live.reset(token)
        if run:
            try:
                with Session() as db:
                    row=db.get(cls,resource)
                    status=_raw(row)["status"] if row else "cancelled"
                    final_specs=_specs(row,run.module) if row else []
                run.finish("interrupted" if interrupted or status=="running" else status,final_specs)
            except Exception as exc:LOG.warning("Could not finalize generation timing: %s",type(exc).__name__)

def begin_phase(phase,settings):
    run=_live.get()
    if run:
        try:run.begin(phase,settings)
        except Exception as exc:LOG.warning("Could not begin timing phase: %s",type(exc).__name__)

def heartbeat():
    run=_live.get()
    if run:run.tick()

def submitted():
    run=_live.get()
    if run:
        category=run.data.get("active_category")
        if category:
            run.data["phases"][category]["attempts"]+=1
            run.tick(True)

def observed_output(prompt_id,outputs):
    """Count actual returned images. Multiple nodes can expose the same batch;
    count the largest descriptor list, not previews plus saves."""
    run=_live.get()
    if not run or not isinstance(outputs,dict):return
    category=run.data.get("active_category")
    if not category:return
    st=run.data["phases"][category]
    pid=_hash(str(prompt_id))
    if pid in st["pids"]:return
    st["pids"]=[*st["pids"],pid][-64:]
    if st["phase"]=="image":
        anchor=run.output_anchor
        mapped=outputs.get(anchor[0],{}).get(anchor[1]) if anchor and isinstance(outputs.get(anchor[0]),dict) else None
        def count(items):
            return len(items) if isinstance(items,list) and items and all(isinstance(item,dict) and item.get("filename") for item in items) else 0
        images=count(mapped) if mapped is not None else max((count(items) for node in outputs.values() if isinstance(node,dict) for items in node.values()),default=0)
        st["outputs"]+=images
    else:st["outputs"]+=1
    run.tick(True)

def _records(db,owner):
    rows=[]
    for j in db.scalars(select(Job).where(Job.owner==owner)):
        if j.payload.get("queue_hidden") and not any(j.payload.get(k) for k in ("private_art_kind","profile_avatar","flux_test","llm_lab","asset_preview","vehicle_art","chronicle_lore","rivalry_art","costume_art")):continue
        row=_raw(j)
        if row["meta"] or row.get("plan") or row["status"] in ACTIVE:rows.append((row,j))
    for e in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind.in_(tuple(ENTRY_NAMES)))):
        row=_raw(e)
        if row["meta"] or row.get("plan") or row["status"] in ACTIVE:rows.append((row,e))
    return rows

def _queued_at(row):return row["meta"].get("enqueued",row["created"])
def _batch(row):return row.get("plan") or row["meta"].get("batch") or row["id"]

def _latest_plans(db,owner):
    plans={}
    for plan in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind.in_((PLAN_KIND,PREVIEW_PLAN_KIND))).order_by(Entry.created.desc(),Entry.id.desc())):
        plans.setdefault(plan.name,plan)
    return list(plans.values())

def _plan_virtuals(plan,a,existing):
    from .content import module_scope
    from .art_direction import background_category,enemy_category
    from . import mission_backgrounds,enemy_portraits
    from types import SimpleNamespace
    d=plan.data;ns=plan.name;st="paused" if d.get("status")=="paused" else "queued"
    settings=d.get("settings") or a.settings;profile=SimpleNamespace(settings=settings,module_id=a.module_id)
    meta={**d.get(META,{}),"enqueued":plan.created}
    base={"id":plan.id,"owner":a.id,"namespace":ns,"status":st,"step":"waiting","label":"Waiting for dispatch",
          "meta":meta,"plan":plan.id,"created":plan.created,"updated":plan.created}
    specs={}
    overrides={**d.get("prompt_overrides",{}),**({"style_id":d["style_id"]} if d.get("style_id") else {})}
    with module_scope(a.module_id,d.get("content_pack")):
        for i,target in enumerate(d.get("remaining",[])):
            if ns=="preview":
                category=target.get("category","character_portrait") if isinstance(target,dict) else "character_portrait"
                spec=_phase(category,"image",target.get("settings",settings) if isinstance(target,dict) else settings)
                yield {**base,"id":plan.id+":virtual:"+str(i),"specs":[spec],"virtual":True,"timing":{}}
                continue
            if ns=="private":
                category={"private_character":"character_portrait","private_gear":"equipment","private_avatar":"profile_picture"}.get(target.get("kind"),"character_portrait") if isinstance(target,dict) else "character_portrait"
                if category not in specs:specs[category]=_phase(category,"image",settings)
            elif ns=="enemy":
                category=enemy_category(str(target).split(":",1)[0])
                if category not in specs:specs[category]=_phase(category,"image",enemy_portraits._settings(profile,category,overrides))
            else:
                key=str(target);kind=key.split(":",1)[0]
                category=background_category({"key":key,"category":kind})
                if category not in specs:
                    sizes=settings.get("asset_queue_sizes",{})
                    snap=mission_backgrounds._settings(profile,sizes.get("width",768),sizes.get("icon_size",256) if kind in mission_backgrounds.SQUARE_TYPES else None,category,overrides)
                    specs[category]=_phase(category,"image",snap)
            phases=[specs[category]]
            if ns=="background" and kind in mission_backgrounds.LORE_TYPES:
                if d.get("lore_only"):phases=[]
                if d.get("lore_only") or d.get("include_lore"):
                    if "asset_description" not in specs:specs["asset_description"]=_phase("asset_description","text",settings)
                    phases.append(specs["asset_description"])
            yield {**base,"id":plan.id+":virtual:"+str(i),"specs":phases,"virtual":True,"timing":{}}
    # Plan keys that became unavailable, were already concurrently generated,
    # or intentionally cancelled remain in the denominator, not as pending.
    missing=max(0,int(d.get("total",0))-existing-len(d.get("remaining",[])))
    cancelled=min(missing,int(d.get("cancelled_remaining",0)))
    for i in range(missing):
        yield {**base,"id":plan.id+":resolved:"+str(i),"status":"cancelled" if i<cancelled else "skipped",
               "specs":[],"virtual":True,"timing":{}}

def _samples(db,owner):
    samples=defaultdict(list);history={}
    # Bounded scan and sample windows even on an installation generating
    # millions of assets. Retain the full local history in the DB/backup.
    query=select(GenerationTiming).where(GenerationTiming.owner==owner).order_by(GenerationTiming.updated.desc()).limit(8000)
    for row in db.scalars(query):
        for category,s in row.data.get("phases",{}).items():
            seconds=s.get("seconds");key=s.get("key");units=s.get("outputs",0)
            if s.get("status")!="complete" or s.get("partial_observation") or not key or not units or not isinstance(seconds,(int,float)) or not math.isfinite(seconds) or seconds<=0:continue
            if len(samples[key])<MAX_SAMPLES:samples[key].append((seconds,units))
            group=history.setdefault((category,key),{"config":s.get("config",{}),"records":[]})
            if len(group["records"])<MAX_SAMPLES:group["records"].append((seconds,units if s.get("phase")=="image" else 1,s.get("phase")))
    return samples,history

def robust_average(samples):
    """Recency-weighted, winsorized durations. Sustained changes in load
    move the estimate rather than one unusually slow cold-start dominating."""
    if len(samples)<MIN_SAMPLES:return None
    values=[float(s[0]) for s in samples]
    center=median(values)
    mad=median(abs(x-center) for x in values)
    span=max(center*.75,3*mad,.1)
    clipped=[min(center+span,max(.001,center-span,x)) for x in values]
    weights=[.9**i for i in range(len(values))]
    return sum(v*w for v,w in zip(clipped,weights))/sum(weights)

def _pending_info(spec,row,samples):
    status=row["status"];s=row["timing"].get("phases",{}).get(spec["category"],{})
    if spec["done"] or s.get("status")=="complete":return "complete",0.0,0
    if status=="complete":return "failed" if s.get("status")=="failed" else "complete",0.0,0
    if status in TERMINAL:return status,0.0,0
    current=row["timing"].get("active_category")
    group=samples.get(spec["key"],[])
    duration=robust_average(group)
    if status=="running":
        # Only the actually executing phase is running; a subsequent
        # biography is still queued while its portrait is rendering.
        phase_status="running" if current==spec["category"] else "queued"
        if phase_status=="running" and duration is not None:
            duration=max(duration*.25,duration-float(s.get("seconds",0)))
    else:phase_status=status
    return phase_status,duration,len(group)

def _seconds(value):return int(round(value)) if value is not None else None
def _sum_duration(values):return sum(values) if all(v is not None for v in values) else None

def _coverage(rows,samples):
    categories=defaultdict(lambda:{"total":0,**{k:0 for k in ACTIVE|TERMINAL},"durations":[],"sample_count":0,"actual_seconds":0.0,"actual_units":0})
    totals={k:0 for k in ACTIVE|TERMINAL}
    pending=[];produced=text=0;actual_image_time=0.0;current=None
    for row in rows:
        status=row["status"]
        if status not in totals:continue
        totals[status]+=1
        data=row["timing"];phase_state=data.get("phases",{})
        if status=="running" and not row.get("virtual"):
            current={"label":row["label"],"category":data.get("active_category") or (row["specs"][0]["category"] if row["specs"] else row["namespace"]),
                     "phase":phase_state.get(data.get("active_category"),{}).get("phase"),"step":row.get("step")}
        actuals=list(phase_state.items())
        for _,state in actuals:
            units=state.get("outputs",0)
            if state.get("phase")=="image":
                produced+=units
                if units:actual_image_time+=state.get("seconds",0)
            elif state.get("status")=="complete":text+=1
        for spec in row["specs"]:
            category=spec["category"];c=categories[category];c["total"]+=1
            state=phase_state.get(category,{})
            phase_status,duration,n=_pending_info(spec,row,samples)
            c[phase_status]+=1
            c["sample_count"]=max(c["sample_count"],n or len(samples.get(spec["key"],[])))
            if phase_status in ACTIVE:
                pending.append(duration);c["durations"].append(duration)
            if state.get("status")=="complete" and state.get("outputs"):
                c["actual_seconds"]+=state["seconds"];c["actual_units"]+=state["outputs"] if state.get("phase")=="image" else 1
        # If a legacy pending job could not resolve its intended stages, leave
        # ETA unknown rather than presenting a misleading zero.
        if status in ACTIVE and not row["specs"]:pending.append(None)
    output=[]
    for category,c in categories.items():
        durations=c.pop("durations");secs=c.pop("actual_seconds");units=c.pop("actual_units")
        done=sum(c[k] for k in TERMINAL)
        output.append({"category":category,**c,"remaining":c["total"]-done,"percent":round(100*done/max(c["total"],1),1),
                       "average_seconds":round(secs/units,1) if units else None,"estimated_remaining_seconds":_seconds(_sum_duration(durations))})
    return totals,output,pending,produced,text,actual_image_time,current

def _pause_time(rows,now):
    ranges=[]
    for r in rows:
        m=r["meta"]
        ranges.extend((float(a),float(b)) for a,b in m.get("pauses",[]) if a<=b)
        if m.get("pause_started"):ranges.append((m["pause_started"],now))
    if not ranges:return 0
    result=0;a,b=sorted(ranges)[0]
    for c,d in sorted(ranges)[1:]:
        if c<=b:b=max(b,d)
        else:result+=b-a;a,b=c,d
    return result+b-a

def _timing_for(row,record,module,timings,settings):
    """Combine authoritative queue state with a completed timing run, not
    character/gear images left over from a previous regeneration."""
    data=timings.get(row["meta"].get("id") or row["id"],{})
    specs=_specs(record,module,settings)
    requested=data.get("requested")
    if requested is not None:specs=[s for s in specs if s["category"] in requested]
    elif row["status"] in ACTIVE:specs=[s for s in specs if not s["done"]]
    return {**row,"timing":data,"specs":specs}

@router.get("/timing")
def timing(namespace:Literal["all","enemy","background","gear","recruit","master","private","lab","relationship","preview","artifact","implant"]="all",db=Depends(get_db),a:Account=Depends(account)):
    token=_keys.set({})
    try:return _timing(namespace,db,a)
    finally:_keys.reset(token)

def _timing(namespace,db,a):
    """Actual work across the visible active batch(es), or its last completed
    batch. Master regeneration plans include not-yet-dispatched keys."""
    now=time.time();raws=_records(db,a.id)
    plans=[p for p in _latest_plans(db,a.id) if (namespace=="all" or namespace==p.name or namespace=="master" and p.name!="preview")]
    # Only current plan(s) are part of the ordinary queue. Older master
    # histories remain available as timing samples, not unfinished requests.
    active_plans=[p for p in plans if p.data.get("status") in ACTIVE|{"dispatching"}]
    plan_ids={p.id for p in active_plans}
    visible=[(r,obj) for r,obj in raws if (namespace=="all" or r["namespace"]==namespace or namespace=="master" and r["plan"] and r["namespace"]!="preview") and (not r["plan"] or r["plan"] in {p.id for p in plans})]
    active_batches={_batch(r) for r,_ in visible if r["status"] in ACTIVE}|plan_ids
    if not active_batches:
        candidates=[(_queued_at(r),_batch(r)) for r,_ in visible]
        candidates.extend((p.created,p.id) for p in plans)
        if candidates:
            latest=max(candidates)[1]
            active_batches={latest}
            # One master action can create three parallel plan records.
            plan=next((p for p in plans if p.id==latest),None)
            if plan and plan.data.get(META,{}).get("batch"):
                active_batches|={p.id for p in plans if p.data.get(META,{}).get("batch")==plan.data[META]["batch"]}
    chosen=[(r,obj) for r,obj in visible if _batch(r) in active_batches]
    # Keep all children of the same master action even if one namespace
    # finished earlier and another is still generating.
    matching_plans=[p for p in plans if p.id in active_batches]
    master_batches={p.data.get(META,{}).get("batch") for p in matching_plans}-{None}
    extra={p.id for p in plans if p.data.get(META,{}).get("batch") in master_batches}-active_batches
    if extra:
        chosen.extend((r,obj) for r,obj in visible if _batch(r) in extra)
        matching_plans.extend(p for p in plans if p.id in extra)
    timings={r.id:r.data for r in db.scalars(select(GenerationTiming).where(GenerationTiming.owner==a.id,GenerationTiming.id.in_([r["meta"].get("id") or r["id"] for r,_ in chosen])))} if chosen else {}
    rows=[_timing_for(r,obj,a.module_id,timings,a.settings) for r,obj in chosen]
    for p in matching_plans:
        rows.extend(_plan_virtuals(p,a,sum(r.get("plan")==p.id for r in rows)))
    samples,history=_samples(db,a.id)
    counts,categories,remaining,images,texts,image_seconds,current=_coverage(rows,samples)
    total=sum(counts.values());finished=sum(counts[k] for k in TERMINAL);pending=total-finished
    active=sum(r["timing"].get("active_seconds",0) for r in rows)
    first=min([_queued_at(r) for r in rows]+[p.created for p in matching_plans],default=now)
    last=now if pending else max([r["meta"].get("finished",r.get("updated",first)) or first for r in rows]+[first])
    elapsed=max(0,last-first)
    # Include other outstanding work in the same profile that takes the
    # serial worker ahead of this selection (recruitment has priority).
    contending=0;contention_times=[]
    if pending and namespace!="all":
        selected_ids={r["id"] for r in rows}
        ceiling=max((_queued_at(r) for r in rows),default=now)
        others=[(r,obj) for r,obj in raws if r["id"] not in selected_ids and r["status"] in ("running","queued")
                and (r["status"]=="running" or r["namespace"]=="recruit" or _queued_at(r)<=ceiling)]
        for r,obj in others:
            contending+=1
            for spec in _specs(obj,a.module_id,a.settings):
                if not spec["done"]:
                    vals=samples.get(spec["key"],[])
                    contention_times.append(robust_average(vals))
    # The worker is serial across accounts. Do not expose other profiles'
    # names, settings, models or results; only account-agnostic congestion.
    # Since other profiles' generation times are private, an unknown delay
    # correctly leaves the total ETA unknown until their work ahead clears.
    external=0
    if pending:
        external=(db.scalar(select(func.count(Job.id)).where(Job.owner!=a.id,Job.status.in_(("running","queued")))) or 0)
        external+=(db.scalar(select(func.count(Entry.id)).where(Entry.owner!=a.id,Entry.kind.in_(tuple(ENTRY_NAMES)),Entry.data["generation"]["status"].as_string().in_(("running","queued")))) or 0)
        if external:contention_times.append(None)
    remaining_seconds=_sum_duration(remaining+contention_times) if pending else 0
    history_rows=[]
    for (category,key),group in list(history.items())[:80]:
        records=group["records"];config=group["config"]
        seconds=sum(x[0] for x in records);units=sum(x[1] for x in records)
        history_rows.append({"category":category,"configuration_id":key[:12],
               **{k:config[k] for k in ("mode","profile","width","height","steps","batch_size") if k in config},
               "sample_count":len(records),"average_seconds":round(seconds/units,1) if units else None,
               "images_per_minute":round(60*units/seconds,1) if seconds and records[0][2]=="image" else None})
    avg=image_seconds/images if images else None
    pause_rows=rows+[{"meta":p.data.get(META,{})} for p in matching_plans]
    retry_attempts=sum(max(0,p.get("attempts",0)-1) for r in rows for p in r["timing"].get("phases",{}).values())
    partial_samples=sum(bool(p.get("partial_observation")) for r in rows for p in r["timing"].get("phases",{}).values())
    return {"namespace":namespace,"total":total,**counts,"retry_attempts":retry_attempts,"partial_samples":partial_samples,"remaining":pending,"percent":round(finished*100/total,1) if total else 0.0,
            "successful_percent":round(counts["complete"]*100/total,1) if total else 0.0,
            "elapsed_seconds":_seconds(elapsed),"active_seconds":_seconds(active),"paused_seconds":_seconds(_pause_time(pause_rows,last)),
            "average_seconds":round(avg,1) if avg is not None else None,
            "estimated_remaining_seconds":_seconds(remaining_seconds),"estimated_total_seconds":_seconds(elapsed+remaining_seconds) if remaining_seconds is not None else None,
            "estimated_completion_at":_seconds(now+remaining_seconds) if remaining_seconds is not None and pending and not counts["paused"] else None,
            "images_per_minute":round(images*60/image_seconds,1) if image_seconds else None,
            "sample_count":max((c["sample_count"] for c in categories),default=0),"estimating":bool(pending and remaining_seconds is None),
            "produced_images":images,"text_completed":texts,"current":current,"categories":sorted(categories,key=lambda r:r["category"]),"history":history_rows,
            "contending_tasks":contending+external,"shared_worker_busy":bool(external),"queued_ahead_seconds":_seconds(_sum_duration(contention_times))}

def preflight(db,a,namespace,targets,width=None,icon_size=None,overrides=None):
    """Same comparable-sample estimator as the live queue, for requests not
    yet enqueued. The caller has already selected eligible catalog assets."""
    from . import mission_backgrounds,enemy_portraits
    from .art_direction import background_category,enemy_category
    from .content import module_scope
    from types import SimpleNamespace
    sizes=a.settings.get("asset_queue_sizes",{})
    width=width or sizes.get("width",768);icon_size=icon_size or sizes.get("icon_size",256)
    profile=SimpleNamespace(settings=a.settings,module_id=a.module_id)
    samples,_=_samples(db,a.id);expected=[];counts=[];specs={}
    with module_scope(a.module_id):
        for item in targets:
            if namespace=="background":
                category=background_category(item)
                if category not in specs:specs[category]=_phase(category,"image",mission_backgrounds._settings(profile,width,icon_size if item.get("category") in mission_backgrounds.SQUARE_TYPES else None,category,overrides))
            elif namespace=="enemy":
                category=enemy_category(item)
                if category not in specs:specs[category]=_phase(category,"image",enemy_portraits._settings(profile,category,overrides))
            else:
                category={"private_character":"character_portrait","private_gear":"equipment","private_avatar":"profile_picture"}.get(item.get("kind"),"character_portrait")
                if category not in specs:specs[category]=_phase(category,"image",a.settings)
            rows=samples.get(specs[category]["key"],[])
            counts.append(len(rows));expected.append(robust_average(rows))
    return _seconds(_sum_duration(expected)),min(counts,default=0)
