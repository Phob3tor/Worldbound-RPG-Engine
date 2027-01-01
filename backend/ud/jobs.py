from typing import Literal
import asyncio,copy,os,secrets,time,json
from threading import RLock
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select,func,case
from .db import Session,Job,Account,Character,get_db,now,uid
from .auth import account
from .config import flag
from .generation_settings import normalize_generation_settings, DEFAULT_BIO_PROFILE,image_prompt_text
from .comfy import ComfyClient,load_profiles,profile_graph,validate_graph,extract_output,WorkflowError,validate_url
from .rpg import foundation,image_prompt,biography_prompt,biography_system_prompt,_fiction_facts,restrict_generated_alias,finalize,local_bio,TOKEN_TYPES
from . import llm_management as llm
from .media import store_image
from .content import current_pack,module_scope,active_module_id,read
from .names import choose_name,name_key,name_text
from .progression import is_progression,TOKENS,spend
from .gear_rules import gear_lock
router=APIRouter(prefix="/api")
# The application deliberately runs one Uvicorn worker. Serialize name
# reservations, queue changes and the claim of a waiting job.
queue_lock=RLock()

def reserved_names(db,owner,exclude=None):
    used={name_key(n) for n in db.scalars(select(Character.name).where(Character.owner==owner))}
    for j in db.scalars(select(Job).where(Job.owner==owner,Job.status!="complete")):
        if j.id==exclude or j.payload.get("test") or j.payload.get("target") or j.payload.get("queue_hidden"):continue
        pair=j.payload.get("base",{}).get("assigned_name")
        if pair:used.add(name_key(name_text(pair)))
    return used

def target_name(state):
    return {k:state["identity"][k] for k in ("first_name","last_name")}

def own(db,id,owner):
    j=db.get(Job,id)
    if not j or j.owner!=owner:raise HTTPException(404,"Job not found")
    return j
def serialize(j):
    return {"id":j.id,"status":j.status,"step":j.step,"created":j.created,"updated":j.updated,"payload":j.payload,"result":j.result,"error":j.error}
def client(s):
    if s.get("comfy_mode","mock")=="mock":return ComfyClient(os.getenv("UD_MOCK_URL","http://127.0.0.1:8188"))
    return ComfyClient(s.get("comfy_url","http://host.docker.internal:8188"))
def settings_params(s,base,kind,attempt=0,truncated=False):
    if kind=="portrait":
        p={k:s.get(k) for k in ("model","clip_l","t5","vae","width","height","steps","guidance","lora","lora_strength")}
        p.update(prompt=image_prompt(base),seed=base["seed"])
    else:
        include_traits=s.get("bio_include_traits",True) is not False
        from .rpg import narrative_biography_facts
        from .narrative_text import language_token
        from .prompts import render
        language=language_token(s.get("bio_language","en"));facts=narrative_biography_facts(base,include_traits=include_traits)
        user=render("biography_user",language=language,facts=json.dumps(facts,ensure_ascii=False,separators=(',',':')))
        p=llm.llm_params(s,biography_system_prompt(),user,base["seed"]%2147483647,
                         template_id="biography",values={"language":language,"facts":facts},attempt=attempt,truncated=truncated)
    return p
def graph_for(s,base,kind,attempt=0,truncated=False):
    s=normalize_generation_settings(s)
    if kind=="portrait":
        from .art_direction import image_settings,compose_prompt
        from .flux import image_graph
        seed_override=s.get("_portrait_seed_override")
        override={"seed_mode":"fixed","seed":seed_override} if type(seed_override) is int else None
        effective=image_settings(s,"character_portrait",overrides=override,subject=base)
        composed=compose_prompt(effective,"character_portrait",image_prompt(base))
        effective={**effective,"negative_prompt":" ".join(x for x in (effective.get("negative_prompt"),composed.get("negative_prompt")) if x)}
        return image_graph(effective,composed["prompt"],base["seed"],composed=True)
    name=llm.profile_name(s)
    p,g,h=profile_graph(name,s.get("workflow_overrides",{}).get(name),settings_params(s,base,kind,attempt,truncated))
    if p["kind"]!=kind:raise WorkflowError("Wrong profile type")
    return name,p,g,h
def update(id,status=None,step=None,result=None,error=None):
    with Session() as db:
        j=db.get(Job,id)
        if not j:return
        if status:j.status=status
        if step:j.step=step
        if result is not None:j.result=copy.deepcopy(result)
        j.error=error;j.updated=now();db.commit()
async def execute_job(id):
    with Session() as db:
        j=db.get(Job,id)
        if not j:return
        a=db.get(Account,j.owner)
        if not a:
            update(id,status="failed",step="failed",error="Profile no longer available")
            return
        module_id=a.module_id
        pack=copy.deepcopy(j.payload.get("content_pack") or {})
    try:
        from .module_registry import valid_module
        if not valid_module(module_id):raise WorkflowError("Required module is unavailable or invalid")
        with module_scope(module_id,pack):
            await _execute_job(id)
    except asyncio.CancelledError:raise
    except Exception as e:
        update(id,status="failed",step="failed",error=str(e)[:2000])

async def _execute_job(id):
    with Session() as db:
        j=db.get(Job,id)
        if not j:return
        payload=copy.deepcopy(j.payload);result=copy.deepcopy(j.result);owner=j.owner
    if payload.get("personal_story"):
        from .personal_background import execute_story
        return await execute_story(id,owner,payload,result)
    if payload.get("chronicle_lore"):
        from .chronicle import execute_job as execute_chronicle
        return await execute_chronicle(id,owner,payload,result)
    if payload.get("rivalry_art"):
        from .rivalries import execute_art
        return await execute_art(id,owner,payload,result)
    if payload.get("vehicle_art"):
        from .expedition_vehicles import execute_vehicle_art
        return await execute_vehicle_art(id,owner,payload,result)
    if payload.get("costume_art"):
        from .costumes import execute_costume_art
        return await execute_costume_art(id,owner,payload,result)
    if payload.get("private_art_plan"):
        from .private_art import execute_private
        return await execute_private(id,owner,payload,result)
    if payload.get("llm_lab"):
        return await llm.execute_lab(id,owner,payload,result)
    if payload.get("flux_test") or payload.get("asset_preview"):
        from .flux import execute_test
        return await execute_test(id,owner,payload,result)
    if payload.get("profile_avatar"):
        from .profile_avatar import execute_avatar
        return await execute_avatar(id,owner,payload,result)
    original_settings=payload["settings"]
    s=normalize_generation_settings(original_settings)
    if original_settings.get("bio_profile")=="llama_server" and not result.get("identity"):
        # Resubmit an unfinished legacy server job with the new graph; keep portraits.
        result.pop("bio_prompt_id",None)
        payload["settings"]=s
        with Session() as db:
            j=db.get(Job,id);j.payload=copy.deepcopy(payload);j.result=copy.deepcopy(result);db.commit()
    base=payload["base"];cl=client(s)
    mode=payload.get("generation","full");target=payload.get("target")
    try:
        from .career_identity import bind_number
        if bind_number(base,target or id):
            with Session() as db:
                j=db.get(Job,id);j.payload=copy.deepcopy(payload);db.commit()
        # Assign names for legacy unfinished jobs once; jobs already completed
        # on an older release retain their names and portrait.
        if not base.get("assigned_name") and not result.get("identity") and mode in ("full","bio"):
            with queue_lock, Session() as db:
                if target:
                    c=db.get(Character,target)
                    if not c or c.owner!=owner:raise WorkflowError("Character no longer exists")
                    base["assigned_name"]=target_name(c.state)
                else:
                    base["assigned_name"]=choose_name(base,set() if payload.get("test") else reserved_names(db,owner,id))
                j=db.get(Job,id);j.payload=copy.deepcopy(payload);db.commit()
        from .identity_rules import enabled as identity_enabled,allocate_alias
        if identity_enabled() and "assigned_alias" not in base and not result.get("identity") and mode in ("full","bio"):
            with queue_lock,gear_lock,Session() as db:
                if target:
                    c=db.get(Character,target)
                    if not c or c.owner!=owner:raise WorkflowError("Character no longer exists")
                    base["assigned_alias"]=c.state.get("identity",{}).get("alias","")
                else:allocate_alias(db,owner,base,set() if payload.get("test") else None,exclude_job=id)
                j=db.get(Job,id);j.payload=copy.deepcopy(payload);db.commit()
        # Keep each completed stage durable; resuming a known prompt does not resubmit it.
        for kind in ("portrait","bio"):
            if mode not in ("full",kind):continue
            if (kind=="portrait" and result.get("portrait")) or (kind=="bio" and result.get("identity")):continue
            name,p,g,h=graph_for(s,base,kind)
            if kind=="portrait":
                from .flux import graph_metadata,image_client,release_after_image,download_image,wait_image
                from .art_direction import image_settings
                image_s=image_settings(s,"character_portrait",subject=base)
                cl=image_client(image_s)
                art_metadata=graph_metadata(p,g,image_s);params=art_metadata["parameters"]
            else:
                cl=client(s);cl.timeout=llm.timeout(s)
                params={k:v for k,v in settings_params(s,base,kind).items() if k in p.get("map",{})}
            if not (result.get(kind+"_prompt_id") and kind in result.get("metadata",{})):
                result.setdefault("metadata",{})[kind]={**(art_metadata if kind=="portrait" else {}),"profile":name,"hash":h,"module_id":active_module_id(),"parameters":params,"mode":s.get("comfy_mode","mock"),"models":{node:{k:v for k,v in x["inputs"].items() if "name" in k or k=="model" and isinstance(v,str)} for node,x in g.items()}}
            if kind=="portrait":
                started=time.monotonic()
                # Legacy v1.3 development snapshots used a shorter marker.
                if result.get("portrait_submitting") and not result.get("portrait_prompt_id"):
                    result["portrait_prompt_id_submitting"]=True
                outputs=await wait_image(cl,g,image_s,result,
                    persist=lambda patch,step:update(id,step="portrait: "+step,result=result),
                    progress=lambda step:update(id,step="portrait: "+step))
                data=extract_output(outputs,p)
                raw=await download_image(cl,data,image_s)
                with Session() as db:
                    result["portrait"]=store_image(db,owner,raw,quality=image_s.get("jpeg_quality",80),format=image_s.get("output_format","jpeg"),compression=image_s.get("image_compression",True))
                    j=db.get(Job,id);j.result=copy.deepcopy(result);db.commit()
                await release_after_image(cl,image_s)
                result["portrait_seconds"]=round(time.monotonic()-started,3);update(id,step="portrait: complete",result=result)
                continue
            from .generation_timing import begin_phase
            begin_phase("text",s)
            attempts=llm.retry_count(s)
            for attempt in range(attempts):
                started=time.monotonic();pid=result.get(kind+"_prompt_id")
                if not pid:
                    if kind=="bio" and attempt:
                        params=settings_params(s,base,kind,attempt,result.get("bio_truncated",False))
                        p,g,h=profile_graph(name,s.get("workflow_overrides",{}).get(name),params)
                        result["metadata"][kind]["parameters"]={k:v for k,v in params.items() if k in p.get("map",{})}
                    if result.get(kind+"_submitting"):
                        raise WorkflowError(f"{kind}: previous submission stopped before prompt id was received. Retry explicitly to avoid duplicate generation.")
                    update(id,step=f"{kind}: validating",result=result)
                    errors=validate_graph(g,await cl.objects())
                    if errors:raise WorkflowError("; ".join(errors)[:2000])
                    result[kind+"_submitting"]=True;update(id,step=f"{kind}: submitting",result=result)
                    pid=await cl.submit(g);result[kind+"_prompt_id"]=pid;result[kind+"_submitting"]=False;update(id,step=f"{kind}: submitted",result=result)
                outputs=await cl.wait(pid,lambda step:update(id,step=f"{kind}: {step}"))
                data=extract_output(outputs,p)
                metrics=llm.extract_metrics(outputs,p)
                result["bio_metrics"]=metrics
                try:
                    candidate=restrict_generated_alias(base,llm.biography_result(data,base.get("assigned_name")))
                    if read("prompts",{}).get("fixed_identity_tags"):candidate["specialization_tags"]=[]
                    from .narrative_text import validate_biography
                    result["identity"]=validate_biography(base,candidate,s.get("bio_language","en"))
                except Exception as e:
                    result["invalid_bio"]=str(e)[:800];result["raw_bio"]=str(data)[:32000]
                    result["bio_truncated"]=llm.likely_truncated(data,metrics)
                    result.pop("bio_prompt_id",None);update(id,result=result,step="bio: invalid JSON, retrying")
                    if attempt==attempts-1:
                        if llm.fallback_enabled(s):
                            from .narrative_text import fallback_biography
                            result["identity"]=fallback_biography(base,s.get("bio_language","en"));result["metadata"][kind]["fallback"]="local template"
                        else:raise WorkflowError("LLM output did not match biography schema: "+str(e)[:500])
                    else:continue
                result[kind+"_seconds"]=round(time.monotonic()-started,3);update(id,step=f"{kind}: complete",result=result)
                break
        from .gear_rules import gear_lock
        with queue_lock, gear_lock, Session() as db:
            j=db.get(Job,id)
            if not j or j.status=="cancelled":return
            # job ID doubles as unique ID for a newly recruited character.
            if payload.get("test"):
                pass
            elif target:
                c=db.get(Character,target)
                if not c or c.owner!=owner:raise WorkflowError("Character no longer exists")
                st=copy.deepcopy(c.state)
                if result.get("portrait") and ("source_image" not in payload or c.portrait==payload["source_image"]):
                    # Respect a concurrent manual upload; keep any previous image
                    # as an independently selectable private variant.
                    from .private_art import _apply
                    _apply(c,"private_character",{"id":result["portrait"],"metadata":result.get("metadata",{}).get("portrait",{}),"created":now()})
                    st=copy.deepcopy(c.state)
                elif result.get("portrait"):
                    result["portrait_skipped"]=True
                if result.get("identity"):
                    # A biography regeneration never renames an existing character.
                    st["identity"]={**result["identity"],**target_name(st),**({"alias":st["identity"].get("alias","")} if identity_enabled() else {})}
                    result["identity"]=st["identity"]
                st.setdefault("generation",{}).update({k:v for k,v in result.get("metadata",{}).items() if k!="portrait" or not result.get("portrait_skipped")});c.state=st;result["character"]=c.id
            else:
                c=db.get(Character,id)
                if not c:
                    st=finalize(base,result["identity"]);bind_number(st,id);st["generation"]=result.get("metadata",{});st["generated_at"]=now()
                    c=Character(id=id,owner=owner,name=(st["identity"]["first_name"]+" "+st["identity"]["last_name"]).strip(),rank=st["rank"],archetype=st["archetype"],level=st["level"],state=st,portrait=result.get("portrait"),enemy=payload.get("enemy",False));db.add(c)
                    if not c.enemy:
                        from .frontier_systems import record_character
                        record_character(db.get(Account,owner),st)
                result["character"]=id
            j.result=copy.deepcopy(result);j.status="complete";j.step="complete";j.error=None;j.updated=now();db.commit()
    except asyncio.CancelledError:raise
    except Exception as e:update(id,status="failed",step="failed",result=result,error=str(e)[:2000])
async def worker():
    # One shared worker for recruits and all background art/lore queues.
    # After three recruits, let a background job run. Rotate all queues.
    # background work whenever both queues have entries.
    from .generation_timing import execute as timed_execute
    from .gear_generation import resume_gear_jobs, claim_gear, execute_gear
    from .enemy_portraits import resume_enemy_portraits, claim_enemy_portrait, execute_enemy_portrait
    from .mission_backgrounds import resume_backgrounds, claim_background, execute_background
    from .relationship_lore import resume_relationship_jobs, claim_relationship, execute_relationship
    with Session() as db:
        for j in db.scalars(select(Job).where(Job.status=="running")):j.status="queued";j.step="resuming"
        db.commit()
    resume_gear_jobs();resume_enemy_portraits();resume_backgrounds();resume_relationship_jobs()
    from .global_art import resume_global,claim_global,execute_global
    resume_global()
    from .discovery_museum import resume_jobs as resume_museum, claim_job as claim_museum, execute_job as execute_museum
    resume_museum()
    from .implants import resume_jobs as resume_implants,claim_job as claim_implants,execute_job as execute_implants
    resume_implants()
    recruit_streak=0;turn=0
    background=((claim_gear,execute_gear),(claim_enemy_portrait,execute_enemy_portrait),(claim_background,execute_background),(claim_relationship,execute_relationship),(claim_global,execute_global),(claim_museum,execute_museum),(claim_implants,execute_implants))
    async def background_once():
        nonlocal turn
        for offset in range(len(background)):
            index=(turn+offset)%len(background)
            claim,execute=background[index];id=claim()
            if id:
                turn=(index+1)%len(background)
                if claim==claim_global:await execute(id)
                else:await timed_execute(id,execute,is_job=False)
                return True
        return False
    while True:
        from .art_direction import fill_private_plan
        from .asset_previews import fill_preview_plan
        fill_private_plan();fill_preview_plan()
        id=None
        if recruit_streak>=3 and await background_once():
            recruit_streak=0
            continue
        with queue_lock, Session() as db:
            j=db.scalar(select(Job).where(Job.status=="queued").order_by(Job.created,Job.id).limit(1))
            if j:j.status="running";j.updated=now();id=j.id;db.commit()
        if id:
            recruit_streak=min(3,recruit_streak+1)
            await timed_execute(id,execute_job)
            continue
        if await background_once():recruit_streak=0
        else:
            recruit_streak=0
            await asyncio.sleep(.35)
class Config(BaseModel):
    language:str|None=None;bio_language:str|None=None;bio_include_traits:bool|None=Field(default=None,strict=True);comfy_mode:str|None=None;comfy_url:str|None=None
    portrait_profile:str|None=None;bio_profile:str|None=None;width:int|None=Field(default=None,ge=64,le=1536,multiple_of=16)
    height:int|None=Field(default=None,ge=64,le=1536,multiple_of=16);steps:int|None=Field(default=None,ge=1,le=100)
    guidance:float|None=Field(default=None,ge=0,le=20);model:str|None=None;clip_l:str|None=None;t5:str|None=None;vae:str|None=None;lora:str|None=None
    lora_strength:float|None=Field(default=None,ge=-3,le=3);llm_model:str|None=None
    llm_context_size:int|None=Field(default=None,ge=1024,le=32768,multiple_of=256)
    llm_gpu_layers:int|None=Field(default=None,ge=-1,le=256);llm_keep_gpu_loaded:bool|None=None
    temperature:float|None=Field(default=None,ge=0,le=2);max_tokens:int|None=Field(default=None,ge=32,le=4096)
    workflow_overrides:dict|None=None;sandbox_free:bool|None=None;display:str|None=Field(default=None,min_length=1,max_length=100);avatar:str|None=None
@router.patch("/settings")
def save_settings(c:Config,db=Depends(get_db),a:Account=Depends(account)):
    d=c.model_dump(exclude_none=True)
    if d.get("comfy_mode", "mock") not in ("mock","live"):raise HTTPException(422,"Choose mock or live")
    if "comfy_url" in d:
        if not flag("UD_ALLOW_CUSTOM_COMFY_HOSTS",True):raise HTTPException(403,"Custom Comfy hosts disabled")
        try:validate_url(d["comfy_url"])
        except Exception as e:raise HTTPException(422,str(e))
    if is_progression(a) and d.get("sandbox_free"):raise HTTPException(403,"Free promotions require a Sandbox profile")
    display=d.pop("display",None)
    if "avatar" in d:
        from .db import Media
        m=db.get(Media,d["avatar"])
        if not m or m.owner!=a.id:raise HTTPException(422,"Invalid avatar")
    with gear_lock:
        db.refresh(a)
        if display is not None:a.display=display
        if "avatar" in d:d["private_art_manual"]=True;d["private_art_current"]={}
        a.settings=normalize_generation_settings({**normalize_generation_settings(a.settings),**d});db.commit();return a.settings
@router.get("/workflows")
def workflows(a:Account=Depends(account)):
    try:return load_profiles()
    except Exception as e:raise HTTPException(422,str(e))
@router.post("/comfy/connect")
async def connect(a:Account=Depends(account)):
    try:return await client(a.settings).connection()
    except Exception as e:raise HTTPException(502,f"Could not connect: {str(e)[:800]}")
@router.post("/comfy/validate")
async def validate(a:Account=Depends(account)):
    try:
        obj=await client(a.settings).objects();response={}
        for kind in ("portrait","bio"):
            name,p,g,h=graph_for(a.settings,foundation(123),kind)
            response[kind]={"profile":name,"hash":h,"errors":validate_graph(g,obj)}
        return response
    except Exception as e:raise HTTPException(422,str(e)[:1200])
class Recruit(BaseModel):
    count:int=Field(default=1,ge=1,le=200)
    token:str="standard"
    overrides:dict=Field(default_factory=dict)
    seed:int|None=Field(default=None,ge=0,le=2147483647)
    test:bool=False
    generation:str="full"
    target:str|None=None
    enemy:bool=False
    seed_mode:Literal["original","new"]|None=None
@router.post("/jobs")
def recruit(c:Recruit,db=Depends(get_db),a:Account=Depends(account)):
    with queue_lock,gear_lock:
        db.refresh(a)
        return _recruit(c,db,a)

def _recruit(c,db,a):
    if c.generation not in ("full","portrait","bio") or c.token not in TOKEN_TYPES:raise HTTPException(422,"Invalid generation mode/token")
    if c.generation!="full" and not c.target and not c.test:raise HTTPException(422,"Select a character or test mode")
    pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(["queued","running"])))
    from .flux import queue_limit
    limit=queue_limit(a.settings)
    if pending+c.count>limit:raise HTTPException(409,f"Queue limit {limit}; wait for pending jobs")
    target=None
    if c.target:
        target=db.get(Character,c.target)
        if not target or target.owner!=a.id or target.deleted:raise HTTPException(404,"Character not found")
        if c.count!=1:raise HTTPException(422,"One regeneration per request")
    paid=is_progression(a) and not c.test and not target
    rarity_policy=None
    if not target and c.token in TOKENS:
        from .recruitment import policy
        try:rarity_policy=policy(a)
        except (ValueError,KeyError,TypeError) as e:raise HTTPException(422,str(e)[:800])
        if not c.test and not paid and c.overrides.get("rank") not in (None,""):
            raise HTTPException(422,"Rank token rarity cannot be overridden; use a Custom Sandbox recruit")
    if paid:
        if c.token not in TOKENS or c.overrides or c.seed is not None or c.enemy:
            raise HTTPException(403,"Progression recruitment requires earned rank tokens and random characters")
        spend(a,c.token,c.count)
    custom_recruitment=None
    if paid and a.game_mode=="custom":
        from .custom_game import snapshot as game_snapshot
        snap=game_snapshot(a)
        custom_recruitment={"revision":snap["revision"],"schema_version":1,
                            "rule":copy.deepcopy(snap["rules"]["recruitment"]["pity"][c.token]),
                            "probabilities":copy.deepcopy(snap["rules"]["recruitment"]["rarity_probabilities"][c.token]),
                            "starter_grant":False,"token":c.token}
    ids=[]
    used=set() if c.test or target else reserved_names(db,a.id)
    from .identity_rules import enabled as identity_enabled,reserved_aliases,allocate_alias
    aliases=set() if c.test or target or not identity_enabled() else reserved_aliases(db,a.id)
    for i in range(c.count):
        job_id=uid()
        try:
            forced=False
            seed=(c.seed+i)%2147483648 if c.seed is not None else secrets.randbelow(2147483648)
            if paid:
                from .pity import roll as pity_roll,counters as pity_counters,enabled as pity_enabled
                if custom_recruitment is not None:
                    recruitment_snapshot={**custom_recruitment,"protection_active":pity_enabled(a) and rarity_policy[c.token].pity_enabled,
                        "misses_before":pity_counters(a,rarity_policy).get(c.token,0)}
                base,forced=pity_roll(a,seed,c.token,rarity_policy)
                if custom_recruitment is not None:
                    recruitment_snapshot.update(misses_after=pity_counters(a,rarity_policy).get(c.token,0),rank=base["rank"],pity_guaranteed=forced)
            else:base=copy.deepcopy(target.state) if target else foundation(seed,"custom" if c.test and c.overrides.get("rank") not in (None,"") and rarity_policy is not None else c.token,c.overrides,rarity_policy=rarity_policy)
            if not target and not c.test and rarity_policy is not None and (not rarity_policy[c.token].allowed(base["rank"]) or base["original_rank"]!=base["rank"]):
                raise ValueError("Recruitment rank outside configured token range")
            base["assigned_name"]=target_name(target.state) if target else choose_name(base,used)
            from .intellectual_identity import academy_snapshot
            if target and c.generation in ("full","bio"):
                from .narrative_text import relationship_snapshot as narrative_relationships
                existing_relationships=narrative_relationships(db,a,target)
                if existing_relationships:base["_narrative_relationship_context"]=existing_relationships
                academic=academy_snapshot(db,a,target)
                if academic:base["_intellectual_academy_context"]=academic
                from .personal_background import relationship_snapshot
                related=relationship_snapshot(db,a,target)
                from .expedition_identity import config as expedition_config,biography_snapshot
                if expedition_config():
                    if related:base["_expedition_relationship_context"]=related
                    recorded=biography_snapshot(target)
                    if recorded:base["_expedition_discovery_context"]=recorded
                elif related:base["_personal_relationship_context"]=related
            from .career_identity import bind_number
            bind_number(base,target.id if target else job_id)
            if identity_enabled():
                if target:base["assigned_alias"]=target.state.get("identity",{}).get("alias","")
                else:allocate_alias(db,a.id,base,aliases)
        except Exception as e:raise HTTPException(422,str(e))
        from .art_direction import freeze_policy
        job_settings={**freeze_policy(normalize_generation_settings(a.settings)),"_random_image_seed":secrets.randbelow(2147483648)}
        job_settings.pop("custom_game",None)
        if target and c.seed_mode:
            from .private_art import selected_seed
            job_settings["_portrait_seed_override"]=selected_seed(db,a,target,c.seed_mode)
        j=Job(id=job_id,owner=a.id,payload={"base":base,"module_id":active_module_id(),"settings":job_settings,**({"source_image":target.portrait} if target else {}),"test":c.test,"generation":c.generation,"target":c.target,"enemy":c.enemy,"content_pack":current_pack(),**({"recruit_token":c.token} if not c.test and not target and not c.enemy else {}),**({"paid_token":c.token,"pity_guaranteed":forced} if paid else {}),**({"custom_recruitment":recruitment_snapshot} if custom_recruitment is not None else {})},result={});db.add(j);ids.append(j.id)
    db.commit();return {"ids":ids}
@router.get("/jobs")
def jobs(limit:int=Query(100,ge=1,le=200),db=Depends(get_db),a:Account=Depends(account)):
    q=select(Job).where(Job.owner==a.id,Job.payload["queue_hidden"].as_boolean().is_not(True));rows=db.scalars(q.order_by(case((Job.status=="running",0),(Job.status=="queued",1),else_=2),Job.created.desc()).limit(limit)).all()
    counts=dict(db.execute(select(Job.status,func.count(Job.id)).where(Job.owner==a.id,Job.payload["queue_hidden"].as_boolean().is_not(True)).group_by(Job.status)).all())
    return {"counts":counts,"jobs":[serialize(j) for j in rows]}
class ClearQueue(BaseModel):
    include_waiting:bool=False

@router.post("/jobs/clear")
def clear_queue(c:ClearQueue,db=Depends(get_db),a:Account=Depends(account)):
    # Hide from queue only; retain analytics, portraits, and completed characters.
    states=["complete","failed","cancelled"]+ (["queued"] if c.include_waiting else [])
    with queue_lock:
        rows=db.scalars(select(Job).where(Job.owner==a.id,Job.status.in_(states),Job.payload["queue_hidden"].as_boolean().is_not(True))).all()
        cancelled=0;cleared=0
        for j in rows:
            # Paid attempts are already rolled. Keep them recoverable instead of
            # refunding and allowing reroll abuse or hiding a failed generation.
            if j.payload.get("paid_token") and j.status!="complete":
                if j.status=="queued":j.status="cancelled";j.step="cancelled";j.updated=now();cancelled+=1
                continue
            if j.status=="queued":j.status="cancelled";j.step="cancelled";j.updated=now();cancelled+=1
            j.payload={**j.payload,"queue_hidden":True};cleared+=1
        db.commit()
    return {"cleared":cleared,"cancelled":cancelled}

@router.post("/jobs/{id}/retry")
def retry(id:str,options:dict|None=None,db=Depends(get_db),a:Account=Depends(account)):
    with queue_lock:
        return _retry(id,options,db,a)

def _retry(id,options,db,a):
    j=own(db,id,a.id)
    if is_progression(a) and not any(j.payload.get(k) for k in ("paid_token","test","target")):raise HTTPException(403,"Unpaid recruitment cannot be retried in Progression")
    if j.payload.get("queue_hidden"):raise HTTPException(409,"This job was cleared from the queue")
    if j.status not in ("failed","cancelled"):raise HTTPException(409,"Only unsuccessful jobs can retry")
    # Keep successful image. Known prompt ID retried on timeout, not on explicit node failure.
    r=copy.deepcopy(j.result)
    options=options or {}
    if options.get("use_current_settings") or j.step=="imported":
        from .art_direction import freeze_policy
        settings={**freeze_policy(normalize_generation_settings(a.settings)),"_random_image_seed":j.payload.get("settings",{}).get("_random_image_seed",secrets.randbelow(2147483648))}
        settings.pop("custom_game",None)
        j.payload={**j.payload,"settings":settings}
    if options.get("use_current_settings") or options.get("restart_unfinished") or j.step=="imported" or "node execution error" in (j.error or "") or "rejected" in (j.error or ""):
        for k in ("portrait","bio"):
            if not r.get("portrait" if k=="portrait" else "identity"):r.pop(k+"_prompt_id",None)
    for k in ("portrait","bio"):
        if r.pop(k+"_submitting",False):r.pop(k+"_prompt_id",None)
    if r.pop("portrait_prompt_id_submitting",False):r.pop("portrait_prompt_id",None)
    r.pop("portrait_prompt_id_retries",None)
    j.result=r;j.status="queued";j.step="retrying";j.error=None;j.updated=now();db.commit();return serialize(j)
@router.post("/jobs/{id}/cancel")
def cancel(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with queue_lock:
        j=own(db,id,a.id)
        if j.payload.get("asset_preview"):raise HTTPException(409,"Control preview jobs from the Asset Preview Gallery")
        if j.status!="queued":raise HTTPException(409,"Only queued jobs can be cancelled (shared Comfy server not interrupted)")
        j.status="cancelled";j.step="cancelled";db.commit();return serialize(j)
