"""Generate gear presentation asynchronously with the shared local ComfyUI worker.

Loot rolls are complete before this queue runs. Only image, description, and
generation metadata may change here; combat bonuses never depend on an LLM.
"""
import asyncio
import copy
import json
import os
import time
import secrets
from pydantic import BaseModel,Field
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from .auth import account
from .comfy import ComfyClient, WorkflowError, extract_output, profile_graph, validate_graph
from .db import Account, Entry, Session, get_db
from .gear_rules import gear_lock
from .generation_settings import DEFAULT_BIO_PROFILE, normalize_generation_settings,image_prompt_text
from .media import store_image
from .prompts import render
from . import llm_management as llm
from .content import module_scope

router = APIRouter(prefix="/api/gear")
PORTRAIT_STYLE="gray-centered-v2"
LEGACY_PORTRAIT_STYLE="gray-v1"
MAX_ART_REFRESH=180
RARITY = {1:"common", 2:"uncommon", 3:"rare", 4:"epic", 5:"legendary", 6:"mythic"}


def item_payload(gear):
    """Fixed descriptive facts only, never ask a model to invent statistics."""
    from .content import read
    category=gear.get("category")
    rules=read("gear_rules",{});c=rules.get("categories",{}).get(category,{})
    rarities=rules.get("rarities",[]);rank=gear.get("rarity")
    rarity=rarities[rank-1] if type(rank) is int and 1<=rank<=len(rarities) else RARITY.get(rank,"rare")
    result={
        "name":str(gear.get("name","Mystery item"))[:160],
        "slot":str(gear.get("slot","accessory"))[:60],
        "visual":str(gear.get("visual") or gear.get("slot","accessory"))[:400],
        "rarity":str(rarity).lower()[:60],
        "set":str(gear.get("set_id") or "none")[:80],
        "category":str(c.get("name") or gear.get("category_name") or category or gear.get("slot","accessory"))[:100],
        "category_prompt":str(c.get("prompt",""))[:700],
    }
    from .personal_background import config as background_config
    if background_config() and (gear.get("slot")=="personal_keepsake" or category=="personal_keepsake"):
        result["keepsake_context"]="Optional short fictional memory of ordinary personal meaning (family, friendship, craft, hope, a letter or keepsake), not a verified historical event, magical effect, actual owner biography or tactical instrument. Preserve item facts and never invent a tragedy or gameplay effect."
    return result


def art_prompt(gear):
    from .asset_prompt_quality import enabled,item_values,final_text
    values=item_payload(gear)
    if enabled() and isinstance(gear.get("visual"),str):
        # Portable gear visual facts can be longer than the old text-only
        # biography summary. Preserve the full bounded visual specification
        # for the image path so the selected set/material is not cut off.
        values["visual"]=gear["visual"][:1000]
    return final_text(render("item_portrait",**item_values(values)))


def text_prompt(gear, language):
    languages={"en":"English","de":"German","fr":"French","es":"Spanish","it":"Italian"}
    return render("item_user",language=languages.get(language,"English"),facts=json.dumps(item_payload(gear),ensure_ascii=False))


def parse_description(raw):
    """Accept only a complete JSON object containing a bounded description."""
    try:return llm.description_result(raw)
    except (ValueError,TypeError) as e:raise WorkflowError("Local LLM did not generate a complete gear description JSON object: "+str(e)) from None


def params_for(settings, gear, stage, attempt=0,truncated=False):
    seed = int(gear["seed"]) % 2147483648
    if stage == "portrait":
        p = {k: settings.get(k) for k in ("model", "clip_l", "t5", "vae", "width", "height", "steps", "guidance", "lora", "lora_strength")}
        # Gear is square, respecting the configured size ceiling and model profile.
        dim = settings.get("width", 256)
        seed=int(gear.get("generation",{}).get("art_seed",seed))%2147483648
        p.update(prompt=art_prompt(gear), seed=seed, width=dim, height=dim)
    else:
        language={"en":"English","de":"German","fr":"French","es":"Spanish","it":"Italian"}.get(settings.get("bio_language","en"),"English")
        p=llm.llm_params(settings,render("item_system"),text_prompt(gear,settings.get("bio_language","en")),seed,
                         template_id="item",values={"language":language,"facts":item_payload(gear)},attempt=attempt,token_cap=512,truncated=truncated)
    return p


def graph_for(settings, gear, stage, attempt=0,truncated=False):
    if stage=="portrait":
        from .art_direction import image_settings,compose_prompt
        from .flux import image_graph
        raw=art_prompt(gear)
        # Preserve old square defaults unless the new category explicitly sets a size.
        effective=image_settings({**settings,"height":settings.get("width",256)},"equipment")
        actual=compose_prompt(effective,"equipment",raw)
        effective["negative_prompt"]=actual["negative_prompt"] or effective.get("negative_prompt","")
        return image_graph(effective,actual["prompt"],params_for(settings,gear,stage,attempt)["seed"],composed=True)
    name = llm.profile_name(settings)
    p,g,h = profile_graph(name,settings.get("workflow_overrides",{}).get(name),params_for(settings,gear,stage,attempt,truncated))
    if p["kind"] != stage:
        raise WorkflowError("Wrong gear workflow profile type")
    return name,p,g,h


def _client(settings):
    if settings.get("comfy_mode","mock")=="mock":
        return ComfyClient(os.getenv("UD_MOCK_URL","http://127.0.0.1:8188"))
    return ComfyClient(settings.get("comfy_url","http://host.docker.internal:8188"))


def _settings(a):
    s = normalize_generation_settings(a.settings)
    keys=("comfy_mode","comfy_url","portrait_profile","bio_profile","model","clip_l","t5","vae","width","height","steps","guidance",
          "lora","lora_strength","llm_model","llm_context_size","llm_gpu_layers","llm_keep_gpu_loaded","temperature","max_tokens",
          "bio_language","workflow_overrides","llm","flux_config","art_direction")
    return {k:copy.deepcopy(s[k]) for k in keys if k in s}


def _row(db,id,owner=None):
    e=db.get(Entry,id)
    if not e or e.kind!="gear" or (owner is not None and e.owner!=owner):
        return None
    return e


def _write(db,e,patch=None,fields=None):
    """Caller owns gear_lock and a fresh DB transaction."""
    data=copy.deepcopy(e.data)
    generation=dict(data.get("generation") or {})
    generation.update(patch or {})
    generation["updated"]=time.time()
    data["generation"]=generation
    data.update(fields or {})
    e.data=data
    db.commit()


def _update(id, patch=None, fields=None):
    with gear_lock,Session() as db:
        e=_row(db,id)
        if not e:
            return False
        _write(db,e,patch,fields)
        return True


def resume_gear_jobs():
    """Only known prompt IDs can be recovered automatically."""
    with gear_lock,Session() as db:
        running=list(db.scalars(select(Entry).where(Entry.kind=="gear",Entry.data["generation"]["status"].as_string()=="running")))
        for e in running:
            data=copy.deepcopy(e.data)
            g=dict(data.get("generation") or {})
            if g.get("submitting"):
                g.update(status="failed",step="failed",error="Generation stopped during prompt submission; retry manually to avoid duplicate requests.",submitting=False)
            else:
                g.update(status="queued",step="resuming",error=None)
            data["generation"]=g
            e.data=data
        db.commit()


def claim_gear():
    """Called from jobs.worker after its recruitment queue lock is released."""
    with gear_lock,Session() as db:
        e=db.scalar(select(Entry).where(Entry.kind=="gear",Entry.data["generation"]["status"].as_string()=="queued")
                    .order_by(Entry.created,Entry.id).limit(1))
        if not e:
            return None
        a=db.get(Account,e.owner)
        if not a:
            return None
        g=e.data.get("generation") or {}
        s=g.get("settings") or _settings(a)
        _write(db,e,{"status":"running","step":"starting","error":None,"mode":s.get("comfy_mode","mock"),"settings":s})
        return e.id


async def execute_gear(id):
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
            await _execute_gear(id)
    except asyncio.CancelledError:raise
    except Exception as exc:
        _update(id,{"status":"failed","step":"failed","error":str(exc)[:2000],"submitting":False})

async def _execute_gear(id):
    with gear_lock,Session() as db:
        e=_row(db,id)
        if not e:
            return
        gear=copy.deepcopy(e.data)
        owner=e.owner
    g=gear.get("generation") or {}
    try:
        s=g["settings"]
        cl=_client(s)
        # Store presentation stages independently, to keep a completed image
        # even if a description fails (or the process restarts).
        for stage in ("portrait","bio"):
            if stage=="portrait" and gear.get("image") and not g.get("regenerate_portrait"):
                continue
            if stage=="bio" and (g.get("description_generated") or g.get("portrait_only")):
                continue
            pid_key=stage+"_prompt_id"
            attempts=llm.retry_count(s) if stage=="bio" else 1
            if stage=="bio":
                from .generation_timing import begin_phase
                begin_phase("text",s)
                cl=_client(s);cl.timeout=llm.timeout(s)
            else:
                from .art_direction import image_settings
                from .flux import image_client,graph_metadata,download_image,release_after_image,wait_image
                image_s=image_settings({**s,"height":s.get("width",256)},"equipment")
                if image_s.get("seed_mode")=="random" and "art_seed" not in g and not g.get(pid_key):
                    g["art_seed"]=secrets.randbelow(2147483648)
                    gear.setdefault("generation",{})["art_seed"]=g["art_seed"]
                    if not _update(id,{"art_seed":g["art_seed"]}):return
                cl=_client(image_s);cl.timeout=image_s.get("request_timeout",600)
            for attempt in range(attempts):
                name,p,graph,digest=graph_for(s,gear,stage,attempt,g.get("bio_truncated",False))
                patch={f"{stage}_profile":name,f"{stage}_hash":digest,
                       f"{stage}_seed":params_for(s,gear,stage,attempt)["seed"]}
                if stage=="portrait":
                    meta=graph_metadata(p,graph,image_s)
                    patch.update(portrait_prompt=meta["prompt"],portrait_seed=meta["seed"],portrait_metadata=meta)
                started=time.monotonic()
                pid=g.get(pid_key)
                if stage=="portrait":
                    if not pid and not _update(id,{**patch,"step":"portrait: validating"}):return
                    def persist_image(changes,step):
                        more={**changes,"step":"portrait: "+step}
                        if "portrait_prompt_id_submitting" in changes:more["submitting"]=changes["portrait_prompt_id_submitting"]
                        if changes.get(pid_key):
                            more["portrait_request_style"]=PORTRAIT_STYLE
                            g["portrait_request_style"]=PORTRAIT_STYLE
                        if not _update(id,more):raise WorkflowError("Gear item no longer available")
                    outputs=await wait_image(cl,graph,image_s,g,pid_key=pid_key,persist=persist_image,
                        progress=lambda step:_update(id,{"step":"portrait: "+step}))
                else:
                    if not pid:
                        if not _update(id,{**patch,"step":stage+": validating"}):
                            return
                        errors=validate_graph(graph,await cl.objects())
                        if errors:
                            raise WorkflowError("; ".join(errors)[:2000])
                        # Persist the ambiguous state before the irreversible POST.
                        if not _update(id,{"step":stage+": submitting","submitting":True}):
                            return
                        pid=await cl.submit(graph)
                        g[pid_key]=pid
                        # A submitted job may resume across upgrades. Record the art
                        # prompt version used when submitting, not the current version
                        # at the time its already-generated image is retrieved.
                        request_style={"portrait_request_style":PORTRAIT_STYLE} if stage=="portrait" else {}
                        g.update(request_style)
                        if not _update(id,{pid_key:pid,"submitting":False,"step":stage+": submitted",**request_style}):
                            return
                    outputs=await cl.wait(pid,lambda step:_update(id,{"step":stage+": "+step}))
                raw=extract_output(outputs,p)
                elapsed=round(time.monotonic()-started,3)
                if stage=="portrait":
                    image=await download_image(cl,raw,image_s)
                    with gear_lock,Session() as db:
                        e=_row(db,id,owner)
                        if not e:
                            return
                        # Commit media and its reference together. Never duplicate
                        # a stage that is already complete.
                        mid=e.data.get("image")
                        if not mid or e.data.get("generation",{}).get("regenerate_portrait"):
                            mid=store_image(db,owner,image,"gear-"+id+".jpg",quality=image_s.get("jpeg_quality",80),format=image_s.get("output_format","jpeg"),compression=image_s.get("image_compression",True))
                        _write(db,e,{"portrait_seconds":elapsed,"step":"portrait: complete","portrait_style":g.get("portrait_request_style",LEGACY_PORTRAIT_STYLE),"regenerate_portrait":False},{"image":mid})
                        gear["image"]=mid
                        g["regenerate_portrait"]=False
                    await release_after_image(cl,image_s)
                else:
                    try:
                        desc=parse_description(raw)
                    except WorkflowError:
                        g.pop(pid_key,None);g["bio_truncated"]=llm.likely_truncated(raw,llm.extract_metrics(outputs,p))
                        if not _update(id,{pid_key:None,"bio_truncated":g["bio_truncated"],"raw_bio":str(raw)[:16000],"step":"bio: invalid JSON, retrying"}):
                            return
                        if attempt==attempts-1:
                            if llm.fallback_enabled(s):
                                from .narrative_text import fallback_description
                                info=item_payload(gear);desc=fallback_description(s.get("bio_language","en"),info["name"])
                                _update(id,{"bio_fallback":"local template"})
                            else:raise
                        else:continue
                    if not _update(id,{"description_generated":True,"bio_seconds":elapsed,"step":"bio: complete"},{"description":desc}):
                        return
                    g["description_generated"]=True
                break
        status=g.get("portrait_return_status","complete") if g.get("portrait_only") else "complete"
        error=g.get("portrait_return_error") if status=="failed" else None
        _update(id,{"status":status,"step":status,"error":error,"submitting":False,"portrait_only":False,
                    "portrait_return_status":None,"portrait_return_error":None})
    except asyncio.CancelledError:
        # Leave the durable running state (and known prompt ID), for recovery.
        raise
    except Exception as e:
        _update(id,{"status":"failed","step":"failed","error":str(e)[:2000],"submitting":False})


@router.post("/{id}/retry")
def retry(id:str,options:dict|None=None,db=Depends(get_db),a:Account=Depends(account)):
    """Explicit retry, using current settings; already completed stages survive."""
    with gear_lock:
        e=_row(db,id,a.id)
        if not e:
            raise HTTPException(404,"Gear item not found")
        db.refresh(e)
        if e.data.get("generation",{}).get("status")!="failed":
            raise HTTPException(409,"Only failed gear generation can be retried")
        g=e.data.get("generation") or {}
        db.refresh(a)
        s=_settings(a)
        changed=s!=g.get("settings")
        error=g.get("error") or ""
        patch={"settings":s,"mode":s.get("comfy_mode","mock"),"status":"queued","step":"retrying","error":None,"submitting":False,"portrait_prompt_id_submitting":False,"portrait_prompt_id_retries":0}
        # A known prompt from an unchanged host can be resumed after timeout.
        # On explicit node failure/rejection or settings changes reset only
        # the unfinished stage, preserving successful images and descriptions.
        if (options or {}).get("restart_unfinished") is True or changed or "node execution error" in error or "rejected" in error or "missing in /history" in error or "Output empty" in error:
            if not e.data.get("image") or g.get("regenerate_portrait"):
                patch["portrait_prompt_id"]=None
            if not g.get("description_generated"):
                patch["bio_prompt_id"]=None
        _write(db,e,patch)
        return {"id":e.id,"status":"queued"}



class ArtRefresh(BaseModel):
    ids:list[str]|None=Field(default=None,max_length=MAX_ART_REFRESH)


def _art_status(db,a):
    rows=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")))
    items=[e for e in rows if e.data.get("image")]
    pending=sum(e.data.get("generation",{}).get("status") in ("queued","running") for e in rows)
    counts={"total":len(items),"ready":0,"missing":0,"queued":0,"running":0,"failed":0,"capacity":max(0,MAX_ART_REFRESH-pending)}
    for e in items:
        g=e.data.get("generation",{})
        if g.get("portrait_style")==PORTRAIT_STYLE:counts["ready"]+=1
        if g.get("regenerate_portrait") and g.get("status") in ("queued","running","failed"):
            counts[g["status"]]+=1
        elif g.get("portrait_style")!=PORTRAIT_STYLE and g.get("status") not in ("queued","running"):
            counts["missing"]+=1
    return counts


@router.get("/regenerate-images/status")
def art_refresh_status(db=Depends(get_db),a:Account=Depends(account)):
    return _art_status(db,a)


@router.post("/regenerate-images")
def regenerate_images(options:ArtRefresh=ArtRefresh(),db=Depends(get_db),a:Account=Depends(account)):
    """Explicit item art only. Keep the existing illustration/lore/stats
    until a successful replacement is available. Bulk is idempotent on
    items already generated with the current centered gray-background prompt.
    """
    with gear_lock:
        db.refresh(a)
        rows=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear").order_by(Entry.created,Entry.id)))
        by_id={e.id:e for e in rows}
        if options.ids is not None and any(i not in by_id for i in options.ids):raise HTTPException(404,"Gear item not found")
        selected=list(dict.fromkeys(options.ids)) if options.ids is not None else [e.id for e in rows]
        cap=_art_status(db,a)["capacity"];added=0;s=_settings(a)
        for id in selected:
            if added>=cap:break
            e=by_id[id];d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
            if not d.get("image") or g.get("status") in ("queued","running"):continue
            if options.ids is None and g.get("portrait_style")==PORTRAIT_STYLE:continue
            # Preserve a previous non-art biography failure rather than
            # falsely marking its lore as completed.
            return_status=g.get("portrait_return_status") if g.get("portrait_only") else None
            return_error=g.get("portrait_return_error") if g.get("portrait_only") else None
            if return_status is None:
                return_status="failed" if g.get("status")=="failed" and not g.get("description_generated") else "complete"
                return_error=g.get("error") if return_status=="failed" else None
            g.update(status="queued",step="portrait refresh: waiting",error=None,submitting=False,
                     settings=s,mode=s.get("comfy_mode","mock"),portrait_prompt_id=None,portrait_prompt_id_submitting=False,portrait_prompt_id_retries=0,art_seed=secrets.randbelow(2147483648),
                     regenerate_portrait=True,portrait_only=True,portrait_return_status=return_status,portrait_return_error=return_error)
            d["generation"]=g;e.data=d;added+=1
        db.commit()
        return {**_art_status(db,a),"added":added}
