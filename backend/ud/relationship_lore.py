"""Optional local ComfyUI relationship story generation, shared durable worker.

Only flavour text can be written by a model: pair members, gameplay counters,
affinity and earned combat bonuses stay server-authoritative.
"""
import asyncio,copy,json,secrets,os,time
from sqlalchemy import select
from fastapi import HTTPException
from .db import Entry,Account,Session
from .relationships import KIND,_owned_characters,_presentation,relationship_type
from .gear_rules import gear_lock
from .generation_settings import normalize_generation_settings,DEFAULT_BIO_PROFILE
from .comfy import ComfyClient,WorkflowError,profile_graph,validate_graph,extract_output
from .gear_generation import parse_description
from .prompts import render
from . import llm_management as llm
from .content import module_scope

def _row(db,id,owner=None):
    e=db.get(Entry,id)
    if not e or e.kind!=KIND or (owner is not None and e.owner!=owner):return None
    return e

def _settings(a):
    s=normalize_generation_settings(a.settings)
    keys=("comfy_mode","comfy_url","bio_profile","llm_model","llm_context_size","llm_gpu_layers",
          "llm_keep_gpu_loaded","temperature","max_tokens","bio_language","workflow_overrides","llm")
    return {k:copy.deepcopy(s[k]) for k in keys if k in s}

def _patch(db,row,patch,story=None):
    d=copy.deepcopy(row.data);gen=dict(d.get("generation") or {})
    gen.update(patch);gen["updated"]=time.time();d["generation"]=gen
    if story is not None:d["generated_story"]=story
    row.data=d;db.commit()

def _update(id,patch,story=None):
    with gear_lock,Session() as db:
        row=_row(db,id)
        if not row:return False
        _patch(db,row,patch,story);return True

def request_story(db,a,id):
    with gear_lock:
        row=_row(db,id,a.id)
        if not row:raise HTTPException(404,"Relationship not found")
        db.refresh(row)
        if row.data.get("generation",{}).get("status") in ("queued","running"):raise HTTPException(409,"Relationship story is already queued")
        chars=_owned_characters(db,a.id,row.data["members"])
        if len(chars)!=2:raise HTTPException(404,"Relationship members unavailable")
        d=row.data;ids=d["members"]
        context={"names":[chars[x].name for x in ids],"classes":[chars[x].archetype for x in ids],
                 "relationship":relationship_type(d),"together":d["together"],"wins":d["wins"],"losses":d["losses"],
                 "draws":d["draws"],"player_lore":d.get("lore","")[:500]}
        from .groupings import group_fields
        from .relationships import relationship_label,relationship_context
        context["relationship_label"]=relationship_label(d)
        context["relationship_context"]=relationship_context(d)
        context["shared_training_sessions"]=d.get("training",0)
        context["affiliations"]=[group_fields(chars[x].state)["group_labels"] for x in ids]
        context["origins"]=[chars[x].state.get("origin","") for x in ids]
        from .narrative_text import member_context,shared_events,compact_facts
        context["participants"]=[member_context(chars[x].state) for x in ids]
        context["recorded_shared_events"]=[{k:e[k] for k in ("mode","outcome","location","previous_type","type") if k in e} for e in d.get("history",[])[-10:] if isinstance(e,dict)]
        context["shared_chronicle_events"]=shared_events(chars[ids[0]].state,chars[ids[1]].state)
        from .career_identity import bio_facts as career_bio
        career=[career_bio(chars[x].state).get("employee_dossier") for x in ids]
        if all(career):
            context["professional_personnel"]=[{k:v for k,v in c.items() if k!="employee_number"} for c in career]
        from .intellectual_identity import bio_facts as intellectual_bio
        intellectual=[intellectual_bio(chars[x].state).get("intellectual_dossier") for x in ids]
        if all(intellectual):context["fictional_scholars"]=intellectual
        from .personal_background import bio_facts as personal_bio
        backgrounds=[personal_bio(chars[x].state).get("personal_dossier") for x in ids]
        if all(backgrounds):context["fictional_personal_backgrounds"]=backgrounds
        from .expedition_identity import bio_facts as expedition_bio
        explorers=[expedition_bio(chars[x].state).get("expedition_dossier") for x in ids]
        if all(explorers):
            context["fictional_explorers"]=explorers
            from .chronicle import events_for
            # Include only actual bounded shared discovery events, no generated lore.
            left={e["key"]:e for e in events_for(chars[ids[0]]) if e["event"].startswith("expedition_") or e["event"] in ("research_milestone","restoration_milestone","region_discovered")}
            right={e["key"] for e in events_for(chars[ids[1]])}
            context["shared_expedition_records"]=[{"kind":e["event"],"summary":e["summary"]} for k,e in left.items() if k in right][-25:]
        context=compact_facts(context,11500)
        settings=_settings(a)
        row.data={**d,"generation":{"status":"queued","seed":secrets.randbelow(2147483648),"context":context,
                 "settings":settings,"mode":settings.get("comfy_mode","mock"),"updated":time.time()}}
        db.commit()
        return _presentation(row,chars)

def resume_relationship_jobs():
    with gear_lock,Session() as db:
        for row in db.scalars(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="running")):
            d=copy.deepcopy(row.data);g=dict(d.get("generation",{}))
            if g.get("submitting"):
                g.update(status="failed",submitting=False,error="Generation stopped during submission. Generate again to retry.")
            else:g.update(status="queued",error=None)
            d["generation"]=g;row.data=d
        db.commit()

def claim_relationship():
    with gear_lock,Session() as db:
        row=db.scalar(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="queued")
                      .order_by(Entry.created,Entry.id).limit(1))
        if not row:return None
        _patch(db,row,{"status":"running","error":None});return row.id

def _graph(settings,context,seed,attempt=0,truncated=False):
    lang={"en":"English","de":"German","fr":"French","es":"Spanish","it":"Italian"}.get(settings.get("bio_language"),"English")
    from .narrative_text import json_facts
    prompt=render("relationship_user",language=lang,facts=json_facts(context,11500))
    params=llm.llm_params(settings,render("relationship_system"),prompt,seed%2147483648,template_id="relationship",values={"language":lang,"facts":context},token_cap=512,attempt=attempt,truncated=truncated)
    name=llm.profile_name(settings)
    p,g,_=profile_graph(name,settings.get("workflow_overrides",{}).get(name),params)
    if p["kind"]!="bio":raise WorkflowError("Wrong relationship story workflow")
    return p,g

async def execute_relationship(id):
    with Session() as db:
        e=_row(db,id)
        if not e:return
        a=db.get(Account,e.owner)
        if not a:return
        module_id=a.module_id
    try:
        from .module_registry import valid_module
        if not valid_module(module_id):raise WorkflowError("Required module is unavailable or invalid")
        with module_scope(module_id):
            await _execute_relationship(id)
    except asyncio.CancelledError:raise
    except Exception as exc:
        _update(id,{"status":"failed","error":str(exc)[:1200],"submitting":False})

async def _execute_relationship(id):
    with gear_lock,Session() as db:
        row=_row(db,id)
        if not row:return
        g=copy.deepcopy(row.data.get("generation") or {})
    try:
        settings=g["settings"];context=g["context"]
        url=os.getenv("UD_MOCK_URL","http://127.0.0.1:8188") if settings.get("comfy_mode")=="mock" else settings.get("comfy_url","http://host.docker.internal:8188")
        cl=ComfyClient(url);cl.timeout=llm.timeout(settings);pid=g.get("prompt_id")
        from .generation_timing import begin_phase
        begin_phase("text",settings)
        attempts=llm.retry_count(settings)
        for attempt in range(attempts):
            profile,graph=_graph(settings,context,g["seed"],attempt,g.get("bio_truncated",False))
            if not pid:
                errors=validate_graph(graph,await cl.objects())
                if errors:raise WorkflowError("; ".join(errors)[:1200])
                if not _update(id,{"submitting":True}):return
                pid=await cl.submit(graph)
                if not _update(id,{"prompt_id":pid,"submitting":False}):return
            result=await cl.wait(pid)
            raw=extract_output(result,profile)
            try:
                from .narrative_text import validate_shared_story
                story=validate_shared_story(parse_description(raw),context)
            except (WorkflowError,ValueError):
                pid=None;g["bio_truncated"]=llm.likely_truncated(raw,llm.extract_metrics(result,profile))
                if not _update(id,{"prompt_id":None,"bio_truncated":g["bio_truncated"],"raw_bio":str(raw)[:16000]}):return
                if attempt==attempts-1:
                    if llm.fallback_enabled(settings):
                        from .narrative_text import fallback_description
                        story=fallback_description(settings.get("bio_language","en"),context["names"][0],"relationship",context["names"][1])
                        _update(id,{"bio_fallback":"local template"})
                    else:raise
                else:continue
            _update(id,{"status":"complete","error":None,"submitting":False},story)
            return
    except asyncio.CancelledError:raise
    except Exception as exc:_update(id,{"status":"failed","error":str(exc)[:1200],"submitting":False})
