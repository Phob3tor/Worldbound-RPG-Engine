"""Installation-level shared world art. No game account, private media or roster access.

By default, local installation visitors may configure or queue canonical assets.
An explicitly enabled optional operator gate retains key-based protection.
The existing serial GPU worker executes this durable independent queue. A public
image-only cover route exposes exactly the current generated module banner.
"""
from __future__ import annotations
import copy,hashlib,hmac,json,os,secrets,tempfile,time
from pathlib import Path
from threading import RLock
from types import SimpleNamespace
from urllib.parse import quote
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Request,Response,Query
from fastapi.responses import FileResponse
from pydantic import BaseModel,ConfigDict,Field
from . import __version__,art_direction as art,flux,enemy_portraits as ep,mission_backgrounds as mb
from .auth import rate
from .comfy import load_profiles,validate_url,extract_output
from .config import DATA,flag
from .content import module_scope,read
from .generation_settings import default_generation_settings
from .module_registry import discover,get_module,valid_module,DEFAULT_MODULE
from .shared_assets import shared_records,shared_path,store_shared,LOCK as SHARED_LOCK,canonical_background,canonical_enemy
from .gear_rules import gear_lock

router=APIRouter(prefix="/api/global-art")
COOKIE="wb_art_operator"; TTL=3600; MAX_ITEMS=60000; STATE_FILE=DATA/"global-art.json"
LOCK=RLock();_CACHE=None;_CATALOGS={}
GROUPS=("preview","enemy","background","icon")
class EmptyCatalogDB:
    """Only module-defined catalog rows; no SQL calls or personal data."""
    def scalars(self,*args,**kwargs):return []
    def scalar(self,*args,**kwargs):return None
DB=EmptyCatalogDB()

def _key():
    value=os.getenv("WB_ART_OPERATOR_KEY") or os.getenv("UD_SETUP_KEY") or ""
    return value if len(value)>=12 else ""
def _protected():
    return flag("WB_ART_REQUIRE_OPERATOR_KEY")
def _enabled():
    return not _protected() or bool(_key())
def _operator(req):
    if not _protected():return True
    key=_key()
    if not key:return False
    token=req.cookies.get(COOKIE,"")
    try:
        payload,sig=token.rsplit(".",1)
        expires,nonce=payload.split(":",1)
        expected=hmac.new(key.encode(),payload.encode(),hashlib.sha256).hexdigest()
        return int(expires)>=int(time.time()) and int(expires)<=int(time.time())+TTL+10 and len(nonce)==32 and hmac.compare_digest(sig,expected)
    except (ValueError,TypeError):return False
def authorized(req:Request):
    if not _enabled():raise HTTPException(503,"The optional operator protection requires a key of at least 12 characters.")
    if not _operator(req):raise HTTPException(401,"Unlock installation art management first")
    if req.method not in ("GET","HEAD","OPTIONS") and req.headers.get("x-wb-art-operator")!="1":raise HTTPException(403,"Missing operator request header")
    return True
class Unlock(BaseModel):
    key:str=Field(max_length=1000)
@router.post("/unlock")
def unlock(c:Unlock,req:Request,res:Response):
    if req.headers.get("x-wb-art-operator")!="1":raise HTTPException(403,"Missing operator request header")
    if not _protected():return {"authorized":True,"expires_in":None}
    rate(req)
    key=_key()
    if not key:raise HTTPException(503,"The optional operator protection requires a key of at least 12 characters.")
    if not hmac.compare_digest(key.encode(),c.key.encode()):raise HTTPException(401,"Invalid installation art operator key")
    payload=f"{int(time.time())+TTL}:{secrets.token_hex(16)}"
    token=payload+"."+hmac.new(key.encode(),payload.encode(),hashlib.sha256).hexdigest()
    res.set_cookie(COOKIE,token,httponly=True,samesite="strict",secure=flag("UD_SECURE_COOKIE"),max_age=TTL,path="/api/global-art")
    return {"authorized":True,"expires_in":TTL}
@router.post("/logout")
def logout(res:Response,_=Depends(authorized)):
    res.delete_cookie(COOKIE,path="/api/global-art");return {"authorized":not _protected()}

def _connections():
    values={"external":("Host ComfyUI (Docker host)","http://host.docker.internal:8188"),"managed":("Managed ComfyUI container","http://comfy:8188"),"local":("Local ComfyUI (same host)","http://127.0.0.1:8188"),"mock":("Mock (test only)",os.getenv("UD_MOCK_URL","http://127.0.0.1:8188"))}
    custom=os.getenv("WB_ART_COMFY_URL")
    if custom:
        try:values["configured"]=("Installation-configured ComfyUI",validate_url(custom))
        except ValueError:pass
    return values
def _defaults():
    with module_scope(DEFAULT_MODULE):s=default_generation_settings()
    connections=_connections();url=s.get("comfy_url")
    conn="mock" if s.get("comfy_mode")=="mock" else next((k for k,(_,u) in connections.items() if k!="mock" and u==url),"external")
    return {"connection":conn,**{k:s[k] for k in ("portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance")},
            "background_width":768,"icon_size":256,"styles":{},"flux_config":{},"jpeg_quality":80,"enemy_pool_mode":"detailed","enemy_pool_overrides":{}}
def _state():
    global _CACHE
    if _CACHE is None:
        if STATE_FILE.exists():
            if STATE_FILE.is_symlink() or STATE_FILE.stat().st_size>64*1024*1024:raise ValueError("Invalid installation art state")
            _CACHE=json.loads(STATE_FILE.read_text())
            if not isinstance(_CACHE,dict) or not isinstance(_CACHE.get("settings"),dict):raise ValueError("Invalid installation art state")
        else:_CACHE={"settings":_defaults(),"plan":None}
    return _CACHE
def _save():
    data=_state()
    DATA.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".global-art-",suffix=".tmp",dir=DATA)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(data,f,ensure_ascii=False,separators=(",",":"),allow_nan=False);f.flush();os.fsync(f.fileno())
        os.chmod(tmp,0o600);os.replace(tmp,STATE_FILE)
    finally:Path(tmp).unlink(missing_ok=True)
def _settings_view():
    with LOCK:s=copy.deepcopy(_state()["settings"])
    s.setdefault("enemy_pool_mode","detailed");s.setdefault("enemy_pool_overrides",{})
    with module_scope(DEFAULT_MODULE):profiles=[{"id":k,"name":v.get("name",k)} for k,v in load_profiles().items() if v.get("kind")=="portrait"]
    defaults={}
    for mid,rec in discover().items():
        if rec.get("valid"):
            style=rec["data"].get("generation",{}).get("artstyle")
            defaults[mid]=style.get("global") if isinstance(style,dict) else style
    return {"settings":s,"connections":[{"id":k,"label":name} for k,(name,_) in _connections().items()],
            "profiles":profiles,"styles":[{"id":k,"name":v["name"]} for k,v in art.BUILTINS.items()],"module_defaults":defaults}
class Settings(BaseModel):
    model_config=ConfigDict(extra="forbid")
    connection:str|None=None;portrait_profile:str|None=None
    model:str|None=None;clip_l:str|None=None;t5:str|None=None;vae:str|None=None
    width:int|None=Field(default=None,ge=64,le=1536,multiple_of=16)
    height:int|None=Field(default=None,ge=64,le=1536,multiple_of=16)
    steps:int|None=Field(default=None,ge=1,le=100);guidance:float|None=Field(default=None,ge=0,le=20)
    background_width:Literal[512,768,1024]|None=None
    icon_size:Literal[128,256,384]|None=None
    styles:dict[str,str]|None=None
    enemy_pool_mode:Literal["compact","detailed"]|None=None
    enemy_pool_overrides:dict[str,Literal["compact","detailed"]]|None=None
    flux_config:dict|None=None
    art_direction:dict|None=None
    jpeg_quality:int|None=Field(default=None,ge=40,le=100)
@router.get("/settings")
def settings(_=Depends(authorized)):return _settings_view()
@router.get("/rule-catalog")
def rule_catalog(module_id:str=Query(...,max_length=80),_=Depends(authorized)):
    from .art_rules import catalogue
    try:return catalogue(module_id)
    except ValueError as exc:raise HTTPException(422,str(exc))
@router.post("/rule-preview")
def rule_preview(c:flux.TestRequest,_=Depends(authorized)):
    if c.character_id or c.enemy_key:raise HTTPException(422,"Installation preview uses only public module subjects")
    mid=c.module_id or DEFAULT_MODULE
    if not valid_module(mid):raise HTTPException(422,"Unknown module")
    try:
        with LOCK:cfg=copy.deepcopy(_state()["settings"])
        with module_scope(mid):
            a=_profile(mid,cfg)
            c.overrides.batch_size=1
            s,actual,seed,info=flux.lab_context(a,c,DB)
            name,p,g,h=flux.image_graph(s,actual["prompt"],seed,composed=True,lab=True)
            metadata=flux.graph_metadata(p,g,s);diagnostic=flux.lab_diagnostics(s,actual,seed,info,p,g)
            from .portrait_visual import redact_workflow
            return redact_workflow({**metadata,**diagnostic,"profile":name,"hash":h,"warnings":["Mock backend: no AI inference"] if s.get("comfy_mode")=="mock" else []})
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:800])
# Test images are isolated from canonical module assets and every profile.
# The same serial GPU worker persists the exact graph and submitted prompt ID.
def _rule_test_public(x):
    return {k:x[k] for k in ("id","module_id","status","decision","created","error") if k in x}|{"result":{"portrait":x["id"] if x.get("status")=="complete" else None,"decision":x.get("decision")}}

@router.get("/rule-tests")
def rule_tests(_=Depends(authorized)):
    with LOCK:return {"tests":[_rule_test_public(x) for x in reversed(list(_state().get("rule_tests",{}).values()))]}

@router.post("/rule-tests")
def start_rule_test(c:flux.TestRequest,_=Depends(authorized)):
    if c.character_id or c.enemy_key:raise HTTPException(422,"Installation preview uses only public module subjects")
    mid=c.module_id or DEFAULT_MODULE
    if not valid_module(mid):raise HTTPException(422,"Unknown module")
    try:
        with LOCK:
            state=_state();tests=state.setdefault("rule_tests",{})
            if any(x["status"] in ("queued","running") for x in tests.values()):raise HTTPException(409,"An installation test is already queued")
            if len(tests)>=100:raise HTTPException(409,"Discard older installation tests first")
            cfg=copy.deepcopy(state["settings"])
            with module_scope(mid):
                a=_profile(mid,cfg);c.overrides.batch_size=1;c.rule_manager=True
                settings,actual,seed,info=flux.lab_context(a,c,DB)
                name,p,g,h=flux.image_graph(settings,actual["prompt"],seed,composed=True,lab=True)
            test_id=secrets.token_hex(16)
            tests[test_id]={"id":test_id,"module_id":mid,"status":"queued","decision":None,"created":time.time(),"settings":settings,"graph":g,"profile":p,"render":{}}
            _save();return {"id":test_id}
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:800])

def _rule_test_file(id):
    if len(id)!=32 or any(ch not in "0123456789abcdef" for ch in id):raise HTTPException(404,"Test not found")
    return DATA/"global-art-tests"/(id+".jpg")

@router.get("/rule-tests/{id}/image")
def rule_test_image(id:str,_=Depends(authorized)):
    path=_rule_test_file(id)
    with LOCK:
        x=_state().get("rule_tests",{}).get(id)
        if not x or x.get("status")!="complete" or not path.is_file() or path.is_symlink():raise HTTPException(404,"Test not found")
    return FileResponse(path,media_type="image/jpeg",headers={"X-Content-Type-Options":"nosniff","Cache-Control":"private, no-store"})

@router.post("/rule-tests/{id}/decision")
def decide_rule_test(id:str,c:flux.TestDecision,_=Depends(authorized)):
    path=_rule_test_file(id)
    with LOCK:
        tests=_state().get("rule_tests",{});x=tests.get(id)
        if x is None:raise HTTPException(404,"Test not found")
        if x["status"] in ("queued","running"):raise HTTPException(409,"Wait for the test to finish")
        if c.decision=="saved":
            if x["status"]!="complete" or not path.is_file():raise HTTPException(409,"Only completed tests can be saved")
            x["decision"]="saved"
        else:
            path.unlink(missing_ok=True);tests.pop(id)
        _save();return {"decision":c.decision}

async def _execute_rule_test(id):
    try:
        with LOCK:x=copy.deepcopy(_state()["rule_tests"][id])
        with module_scope(x["module_id"]):
            s=x["settings"];p=x["profile"];g=x["graph"];render=x["render"]
            def persist(patch,step):
                with LOCK:
                    _state()["rule_tests"][id]["render"].update(patch);_save()
            cl=flux.image_client(s)
            output=await flux.wait_image(cl,g,s,render,pid_key="prompt_id",persist=persist)
            raw=await flux.download_image(cl,extract_output(output,p),s)
            await flux.release_after_image(cl,s)
            from PIL import Image
            import io
            if len(raw)>32*1024*1024:raise ValueError("Test image too large")
            with Image.open(io.BytesIO(raw)) as im:
                if im.width*im.height>16_000_000:raise ValueError("Test image too large")
                path=_rule_test_file(id);path.parent.mkdir(parents=True,exist_ok=True)
                with LOCK:
                    temp=path.with_suffix(".tmp")
                    try:im.convert("RGB").save(temp,format="JPEG",quality=int(s.get("jpeg_quality",80)));os.replace(temp,path)
                    finally:temp.unlink(missing_ok=True)
                    x=_state()["rule_tests"][id];x["status"]="complete";_save()
    except Exception as e:
        with LOCK:
            x=_state().get("rule_tests",{}).get(id)
            if x:x.update(status="failed",error=type(e).__name__+": installation test generation failed; check approved connection and workflow.");_save()

@router.get("/rule-settings")
def rule_settings(_=Depends(authorized)):
    with LOCK:c=copy.deepcopy(_state()["settings"].get("art_direction") or {})
    return {"config":art.normalize(c),"styles":list(art.styles(art.normalize(c)).values()),"categories":list(art.CATEGORIES),"modules":[{"id":mid,"name":r["name"]} for mid,r in discover().items() if r.get("valid")]}
@router.put("/rule-settings")
def save_rule_settings(config:dict,_=Depends(authorized)):
    patch(Settings(art_direction=config),_=True)
    return rule_settings(_=True)

@router.patch("/settings")
def patch(c:Settings,_=Depends(authorized)):
    d=c.model_dump(exclude_none=True)
    try:
        if d.get("connection",_state()["settings"]["connection"]) not in _connections():raise ValueError("Unknown approved connection")
        if "portrait_profile" in d:
            with module_scope(DEFAULT_MODULE):
                if load_profiles().get(d["portrait_profile"],{}).get("kind")!="portrait":raise ValueError("Unknown image workflow profile")
        for k in ("model","clip_l","t5","vae"):
            if k in d:flux.valid_model_name(d[k])
        if "styles" in d:
            if len(d["styles"])>100 or any(not valid_module(k) or v and v not in art.BUILTINS for k,v in d["styles"].items()):raise ValueError("Unknown world/style")
            d["styles"]={k:v for k,v in d["styles"].items() if v}
        if "enemy_pool_overrides" in d and (len(d["enemy_pool_overrides"])>100 or any(not valid_module(k) for k in d["enemy_pool_overrides"])):raise ValueError("Unknown world in enemy pool overrides")
        if "art_direction" in d:
            d["art_direction"]=art.normalize(d["art_direction"])
            if d["art_direction"].get("rule_mode")=="inherit_installation":raise ValueError("An installation policy cannot inherit itself")
            # Workflow references only installed graph profiles; no untrusted
            # graph file paths or URLs from profile exports.
            for preset in d["art_direction"].get("styles",[]):
                profile=preset.get("workflow_profile") or preset.get("parameters",{}).get("portrait_profile")
                if profile:
                    with module_scope(DEFAULT_MODULE):
                        if load_profiles().get(profile,{}).get("kind")!="portrait":raise ValueError("Unknown installed image workflow")
        if "flux_config" in d:
            d["flux_config"]=flux.validate_config(d["flux_config"])
            # Fixed single-image jobs, no credentials, no arbitrary workflows.
            for c_ in [d["flux_config"].get("parameters",{}),*d["flux_config"].get("categories",{}).values()]:
                if isinstance(c_,dict) and c_.get("portrait_profile"):
                    with module_scope(DEFAULT_MODULE):
                        if load_profiles().get(c_["portrait_profile"],{}).get("kind")!="portrait":raise ValueError("Unknown image workflow")
    except (ValueError,TypeError,KeyError) as e:raise HTTPException(422,str(e)[:800])
    with LOCK:
        _state()["settings"].update(d);_save()
    return _settings_view()

def _profile(mid,config):
    s=default_generation_settings();conn=config["connection"]
    if conn not in _connections():raise ValueError("Installation connection no longer configured")
    s.update({k:config[k] for k in ("portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance")})
    s.update(comfy_mode="mock" if conn=="mock" else "live",comfy_url=_connections()[conn][1],flux_config=copy.deepcopy(config.get("flux_config",{})),
             art_direction=copy.deepcopy(config.get("art_direction") or {}))
    s["art_direction"]["module_styles"]={**copy.deepcopy(config.get("styles",{})),**s["art_direction"].get("module_styles",{})}
    # Never inherit an arbitrary profile workflow override.
    s.pop("workflow_overrides",None)
    return SimpleNamespace(id="installation-art",module_id=mid,settings=s,game_mode="progression")
@router.post("/connect")
async def connect(_=Depends(authorized)):
    try:
        with LOCK:c=copy.deepcopy(_state()["settings"])
        with module_scope(DEFAULT_MODULE):result=await flux.image_client(_profile(DEFAULT_MODULE,c).settings).connection()
        return {"ok":True,"nodes":result.get("nodes",[]),"models":result.get("models",{}),"mode":"mock" if c["connection"]=="mock" else "live"}
    except Exception:raise HTTPException(502,"Could not connect to the selected, installation-approved ComfyUI service")

def _pool_mode(mid,config):
    return config.get("enemy_pool_overrides",{}).get(mid,config.get("enemy_pool_mode","detailed"))


def _selected_catalog(mid,config):
    full=_catalog(mid)
    return {**full,"enemy":ep.compact_catalog(full["enemy"])} if _pool_mode(mid,config)=="compact" else full


def _catalog(mid):
    rec=get_module(mid)
    if not rec or not rec.get("valid"):raise ValueError("Module unavailable")
    stamp=id(rec["data"]);cached=_CATALOGS.get(mid)
    if cached and cached[0]==stamp:return cached[1]
    with module_scope(mid):
        a=SimpleNamespace(id="installation-art",module_id=mid,settings={},game_mode="progression")
        backgrounds={k:v for k,v in mb.catalog(DB,a).items() if canonical_background(v)}
        enemies={k:v for k,v in ep.catalog(DB,a).items() if v["kind"]!="custom" and canonical_enemy(v)}
        value={"background":backgrounds,"enemy":enemies}
    _CATALOGS[mid]=(stamp,value)
    return value
def _cover(mid):
    if not valid_module(mid):raise ValueError("Module unavailable")
    with module_scope(mid):return mb.module_cover_spec(mid)

def _group(namespace,item):
    if namespace=="enemy":return "enemy"
    if item["category"]=="module-cover":return "preview"
    return "icon" if item["category"] in mb.SQUARE_TYPES else "background"
def _url(mid,ns,key):
    return f"/api/global-art/image/{quote(mid,safe='')}/{ns}/{quote(key,safe='')}"
def _preview_urls():
    result={}
    for mid,rec in discover().items():
        if not rec.get("valid"):continue
        row=shared_records("background",mid).get("module-cover:cover")
        if row:result[mid]="/api/global-art/preview/"+quote(mid,safe="")+"?v="+row["id"]
    return result
@router.get("/status")
def status(req:Request):
    return {"enabled":_enabled(),"protected":_protected(),"authorized":_operator(req),"engine_version":__version__,"previews":_preview_urls(),"capabilities":{"replace_existing":True}}
def _file(mid,ns,key):
    if ns not in ("background","enemy") or not valid_module(mid):raise HTTPException(404,"Asset unavailable")
    row=shared_records(ns,mid).get(key)
    f=shared_path(mid,row["id"]) if row else None
    if not f:raise HTTPException(404,"Asset unavailable")
    return FileResponse(f,headers={"X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'none'; sandbox","Cache-Control":"private, no-store"})
@router.get("/preview/{module_id}")
def public_preview(module_id:str):
    # The sole public generated image is the world selection cover.
    return _file(module_id,"background","module-cover:cover")
@router.get("/image/{module_id}/{namespace}/{key:path}")
def operator_image(module_id:str,namespace:str,key:str,_=Depends(authorized)):
    return _file(module_id,namespace,key)
@router.get("/inventory")
def inventory(module_id:str=Query(...,max_length=80),_=Depends(authorized)):
    try:
        with LOCK:cfg=copy.deepcopy(_state()["settings"])
        catalog=_selected_catalog(module_id,cfg)
    except ValueError as e:raise HTTPException(404,str(e))
    rows=[];categories={g:{"id":g,"label":g.title(),"total":0,"ready":0,"missing":0} for g in GROUPS}
    for namespace,items in catalog.items():
        records=shared_records(namespace,module_id)
        for key,item in items.items():
            group=_group(namespace,item);meta=records.get(key);ready=bool(meta)
            cats=categories[group];cats["total"]+=1;cats["ready"]+=int(ready);cats["missing"]+=int(not ready)
            url=_url(module_id,namespace,key)+"?v="+meta["id"] if ready else None
            rows.append({"module_id":module_id,"namespace":namespace,"key":key,"category":group,"asset_category":item.get("category",item.get("kind")),"label":item["label"],"ready":ready,"image":url,"preview_url":url})
    return {"module_id":module_id,"categories":list(categories.values()),"items":rows}

class Start(BaseModel):
    model_config=ConfigDict(extra="forbid")
    module_ids:list[str]=Field(min_length=1,max_length=100)
    categories:list[Literal["preview","enemy","background","icon","all"]]=Field(min_length=1,max_length=5)
    replace_existing:bool=False
    confirm_replace:bool=False
    confirm_token:str|None=None
class Control(BaseModel):
    action:Literal["pause","resume","cancel","retry"]
    use_current_settings:bool=False

def _public_plan(plan):
    if not plan:return None
    items=plan["items"];groups={};counts={k:0 for k in ("queued","running","complete","skipped","failed","cancelled")};by_world={}
    for x in items:
        status=x["status"];counts[status]=counts.get(status,0)+1
        w=by_world.setdefault(x["module_id"],{"total":0,"complete":0,"failed":0,"skipped":0,"cancelled":0,"remaining":0})
        group=groups.setdefault(x["group"],{"total":0,"complete":0,"failed":0,"skipped":0,"cancelled":0,"remaining":0})
        group["total"]+=1
        if status in ("complete","failed","skipped","cancelled"):group[status]+=1
        if status in ("queued","running"):group["remaining"]+=1
        w["total"]+=1
        if status in ("complete","failed","skipped","cancelled"):w[status]+=1
        if status in ("queued","running"):w["remaining"]+=1
    current=next((x for x in items if x["status"]=="running"),None)
    remaining=counts["queued"]+counts["running"]
    timings=plan.get("timings",[]);eta=round(sum(timings)/len(timings)*remaining,1) if timings and remaining else (0 if not remaining else None)
    if plan["status"]=="paused" or plan.get("retry_after",0)>time.time():eta=None
    return {"id":plan["id"],"status":plan["status"],"total":len(items),"completed":counts["complete"],"skipped":counts["skipped"],"failed":counts["failed"],"remaining":remaining,"eta_seconds":eta,"counts":counts,"worlds":by_world,"groups":groups,"created":plan.get("created"),"elapsed_seconds":round(max(0,(plan.get("finished") or time.time())-plan.get("created",time.time())),1),"average_seconds":round(sum(timings)/len(timings),2) if timings else None,
            "retry_after":plan.get("retry_after") if plan.get("retry_after",0)>time.time() else None, "current":{k:current.get(k) for k in ("module_id","key","label","namespace","step")} if current else None,
            "errors":[{"module_id":x["module_id"],"key":x["key"],"label":x["label"],"error":x.get("error")} for x in items if x["status"]=="failed"][:100],"replace_existing":plan["replace_existing"]}
@router.get("/queue")
def queue(_=Depends(authorized)):
    with LOCK:return {"plan":_public_plan(_state().get("plan"))}
def _plan_selection(c,cfg):
    items=[];groups=set(GROUPS) if "all" in c.categories else set(c.categories)
    for mid in dict.fromkeys(c.module_ids):
        try:
            if groups=={"preview"}:
                cover=_cover(mid);catalog={"background":{cover["key"]:cover}}
            else:catalog=_selected_catalog(mid,cfg)
        except ValueError as e:raise HTTPException(422,str(e))
        for namespace,rows in catalog.items():
            records=shared_records(namespace,mid)
            for key,item in rows.items():
                group=_group(namespace,item)
                if group not in groups:continue
                source=records.get(key,{}).get("id")
                if source and not c.replace_existing:continue
                seed=secrets.randbelow(2147483648) if source and c.replace_existing else int.from_bytes(hashlib.sha256((mid+":"+namespace+":"+key).encode()).digest()[:4],"big")%2147483648
                items.append({"module_id":mid,"namespace":namespace,"key":key,"label":item["label"],"group":group,"source":source,"seed":seed,"status":"queued","step":"waiting","render":{}})
                if len(items)>MAX_ITEMS:raise HTTPException(422,"Installation plan exceeds 60000 assets; select fewer categories or worlds")
    items.sort(key=lambda x:(GROUPS.index(x["group"]),x["module_id"],x["key"]))
    token=hashlib.sha256(json.dumps({"settings":cfg,"targets":[[x["module_id"],x["namespace"],x["key"],x["source"]] for x in items],"replace":c.replace_existing},sort_keys=True,ensure_ascii=False,separators=(",",":"),default=str).encode()).hexdigest()
    return items,token
@router.post("/queue/estimate")
def estimate(c:Start,_=Depends(authorized)):
    with LOCK:
        state=_state();cfg=copy.deepcopy(state["settings"])
        items,token=_plan_selection(c,cfg)
        timings=(state.get("plan") or {}).get("timings",[])
        eta=round(sum(timings)/len(timings)*len(items),1) if timings else None
        return {"count":len(items),"estimated_seconds":eta,"confirm_token":token}
@router.post("/queue")
def start(c:Start,_=Depends(authorized)):
    if c.replace_existing and not c.confirm_replace:raise HTTPException(422,"Confirm replacing canonical generated assets")
    with LOCK:
        state=_state();old=state.get("plan")
        if old and (old["status"] in ("running","paused","queued") or any(x["status"]=="running" for x in old["items"])):raise HTTPException(409,"Finish or cancel the current installation plan")
        cfg=copy.deepcopy(state["settings"]);items,token=_plan_selection(c,cfg)
        if c.confirm_token is not None and not hmac.compare_digest(token,c.confirm_token):raise HTTPException(409,"Installation image selection changed; estimate again")
        state["plan"]={"id":secrets.token_hex(16),"status":"queued" if items else "complete","items":items,"cursor":0,"settings":cfg,"replace_existing":c.replace_existing,"timings":[],"created":time.time()}
        if not items:state["plan"]["finished"]=time.time()
        _save();return {"plan":_public_plan(state["plan"])}
@router.post("/queue/control")
def control(c:Control,_=Depends(authorized)):
    with LOCK:
        plan=_state().get("plan")
        if not plan:raise HTTPException(404,"No installation plan")
        status=plan["status"]
        if c.action=="pause":
            if status not in ("queued","running"):raise HTTPException(409,"Plan is not active")
            plan["status"]="paused"
        elif c.action=="resume":
            if status!="paused":raise HTTPException(409,"Plan is not paused")
            plan["status"]="queued";plan.pop("retry_after",None)
        elif c.action=="cancel":
            if status not in ("queued","running","paused"):raise HTTPException(409,"Plan is not active")
            plan["status"]="cancelled";plan["finished"]=time.time()
            for x in plan["items"]:
                if x["status"]=="queued":x["status"]="cancelled"
        else:
            if status not in ("complete","cancelled") or any(x["status"]=="running" for x in plan["items"]):raise HTTPException(409,"Wait for the current plan")
            failed=[x for x in plan["items"] if x["status"]=="failed"]
            if not failed:raise HTTPException(409,"No unsuccessful assets to retry")
            for x in failed:
                x.update(status="queued",step="retrying",error=None)
                # Preserve known prompt IDs after wait/download interruptions;
                # explicit changed settings or definitive failures restart.
                if c.use_current_settings or x.get("retry_kind")=="restart" or not x.get("render",{}).get("prompt_id"):
                    x["render"]={}
            if c.use_current_settings:plan["settings"]=copy.deepcopy(_state()["settings"])
            plan.update(status="queued",cursor=0);plan.pop("finished",None)
        _save();return {"plan":_public_plan(plan)}


class ItemControl(BaseModel):
    plan_id:str=Field(max_length=64)
    index:int=Field(ge=0,lt=MAX_ITEMS)
    action:Literal["cancel","retry"]

@router.get("/queue/items")
def queue_items(status:Literal["queued","running","failed","complete","skipped","cancelled"]="failed",
                offset:int=Query(0,ge=0,le=MAX_ITEMS),limit:int=Query(50,ge=1,le=100),_=Depends(authorized)):
    with LOCK:
        plan=_state().get("plan")
        if not plan:return {"plan_id":None,"total":0,"items":[]}
        count=0;rows=[]
        for i,x in enumerate(plan["items"]):
            if x["status"]!=status:continue
            if count>=offset and len(rows)<limit:
                rows.append({"index":i,**{k:x.get(k) for k in ("module_id","key","label","status","step","error")}})
            count+=1
        return {"plan_id":plan["id"],"total":count,"items":rows}

@router.post("/queue/item")
def item_control(c:ItemControl,_=Depends(authorized)):
    with LOCK:
        plan=_state().get("plan")
        if not plan or plan["id"]!=c.plan_id or c.index>=len(plan["items"]):raise HTTPException(409,"Installation plan changed; refresh")
        x=plan["items"][c.index]
        if c.action=="cancel":
            if x["status"]!="queued":raise HTTPException(409,"Only waiting assets can be cancelled")
            x.update(status="cancelled",step="cancelled")
        else:
            if x["status"] not in ("failed","cancelled"):raise HTTPException(409,"Only unsuccessful assets can be retried")
            x.update(status="queued",step="retrying",error=None)
            if x.get("retry_kind")=="restart" or not x.get("render",{}).get("prompt_id"):x["render"]={}
            plan["cursor"]=min(c.index,plan.get("cursor",c.index))
            if plan["status"]!="paused":plan["status"]="queued"
            plan.pop("finished",None);plan.pop("retry_after",None)
        _save();return {"plan":_public_plan(plan)}


def resume_global():
    with LOCK:
        try:
            state=_state();plan=state.get("plan")
            for x in state.get("rule_tests",{}).values():
                if x["status"]=="running":x["status"]="queued";_save()
        except Exception:return
        if not plan:return
        changed=False
        for i,x in enumerate(plan["items"]):
            if x["status"]=="running":
                x.update(status="cancelled" if plan["status"]=="cancelled" else "queued",step="resuming")
                plan["cursor"]=min(i,plan.get("cursor",i));changed=True
        if changed:_save()
def claim_global():
    if not _enabled():return None
    with LOCK:
        try:
            state=_state();plan=state.get("plan")
            for x in state.get("rule_tests",{}).values():
                if x["status"]=="queued":x["status"]="running";_save();return ("rule-test",x["id"])
        except Exception:return None
        if not plan or plan["status"] not in ("queued","running"):return None
        if plan.get("retry_after",0)>time.time():return None
        for i in range(plan.get("cursor",0),len(plan["items"])):
            x=plan["items"][i]
            if x["status"]=="queued":
                x.update(status="running",step="preparing");plan.update(status="running",cursor=i+1);_save()
                return (plan["id"],i)
        plan["status"]="complete";plan["finished"]=time.time();_save();return None
def _update(task,patch=None,step=None):
    with LOCK:
        plan=_state().get("plan")
        if not plan or plan["id"]!=task[0]:return
        x=plan["items"][task[1]]
        if patch:x["render"].update(patch)
        if step:x["step"]=str(step)[:200]
        if patch:_save()
def _finish(task,status,reason=None,seconds=None,retry_kind=None):
    with LOCK:
        plan=_state().get("plan")
        if not plan or plan["id"]!=task[0]:return
        x=plan["items"][task[1]];x.update(status=status,step=status,error=reason,retry_kind=retry_kind)
        if status=="complete":plan.pop("retry_after",None)
        if status=="complete" and seconds is not None:plan["timings"]=(plan.get("timings",[])+[seconds])[-100:]
        if plan["status"]!="cancelled" and not any(y["status"] in ("queued","running") for y in plan["items"]):plan["status"]="complete";plan["finished"]=time.time()
        _save()
def _source(x):
    return shared_records(x["namespace"],x["module_id"]).get(x["key"],{}).get("id")

async def execute_global(task):
    if task[0]=="rule-test":return await _execute_rule_test(task[1])
    start_time=time.monotonic()
    try:
        with LOCK:
            plan=_state()["plan"]
            if plan["id"]!=task[0]:return
            x=copy.deepcopy(plan["items"][task[1]]);cfg=copy.deepcopy(plan["settings"])
        if _source(x)!=x["source"]:_finish(task,"skipped");return
        with module_scope(x["module_id"]):
            spec=_cover(x["module_id"]) if x["namespace"]=="background" and x["key"]=="module-cover:cover" else _catalog(x["module_id"])[x["namespace"]].get(x["key"])
            if not spec:raise ValueError("Canonical asset no longer available")
            a=_profile(x["module_id"],cfg)
            job_seed=x.get("seed",int.from_bytes(hashlib.sha256((x["module_id"]+":"+x["key"]).encode()).digest()[:4],"big")%2147483648)
            overrides={"batch_size":1,"jpeg_quality":cfg.get("jpeg_quality",80),"seed_mode":"fixed","seed":job_seed}
            if x["namespace"]=="enemy":
                if not canonical_enemy(spec):raise ValueError("Only canonical module enemies may be generated")
                data=ep._prepare(DB,a,spec)
                settings=ep._settings(a,art.enemy_category(spec),{**overrides,"width":cfg["width"],"height":cfg["height"]})
                settings=art.for_subject(settings,data.get("rule_subject"))
                name,p,g,digest=ep.graph_for(settings,data)
            else:
                if not canonical_background(spec):raise ValueError("Only canonical module artwork may be generated")
                icon=cfg["icon_size"] if spec["category"] in mb.SQUARE_TYPES else None;width=cfg["background_width"]
                seed=int.from_bytes(hashlib.sha256((x["module_id"]+":"+x["key"]).encode()).digest()[:4],"big")%2147483648
                data={**spec,"prompt":mb.prompt_for(spec),"seed":seed}
                settings=mb._settings(a,width,icon,art.background_category(spec),{**overrides,"width":icon or width,"height":icon or width*9//16})
                from .art_rules import asset_scope
                settings=art.for_subject(settings,asset_scope(spec))
                name,p,g,digest=mb.graph_for(settings,data)
            metadata=flux.graph_metadata(p,g,settings);gen=x["render"]
            fingerprint=hashlib.sha256((str(metadata.get("graph_sha256"))+"|"+settings.get("comfy_url","")+"|"+settings.get("comfy_mode","")).encode()).hexdigest()
            if gen.get("fingerprint") and gen["fingerprint"]!=fingerprint:raise ValueError("Generation configuration changed while queued; retry explicitly")
            gen["fingerprint"]=fingerprint;_update(task,{"fingerprint":fingerprint},"validating")
            cl=flux.image_client(settings)
            # Known prompt identifiers are persisted before waiting; ambiguous
            # submissions are only retried by explicit operator action.
            outputs=await flux.wait_image(cl,g,settings,gen,pid_key="prompt_id",persist=lambda patch,step:_update(task,patch,step),progress=lambda step:_update(task,step=step))
            raw=await flux.download_image(cl,extract_output(outputs,p),settings)
            await flux.release_after_image(cl,settings)
            with gear_lock,SHARED_LOCK,LOCK:
                plan=_state()["plan"]
                if plan["id"]!=task[0] or plan["status"]=="cancelled":_finish(task,"cancelled");return
                # Check source again after GPU work to avoid races with normal
                # per-profile queues or a different operator changing the asset.
                if _source(x)!=x["source"]:_finish(task,"skipped");return
                seconds=round(time.monotonic()-start_time,3)
                store_shared(x["module_id"],x["namespace"],x["key"],raw,{"prompt":metadata.get("prompt"),"seed":metadata["seed"],"style_id":metadata.get("artstyle"),"signature":art.settings_signature(settings),"family":"installation","seconds":seconds,"format":settings.get("output_format","jpeg"),"settings":{**settings,**(metadata.get("parameters") or {})},"mode":settings.get("comfy_mode"),"profile":name,"hash":digest,"workflow_sha256":metadata.get("workflow_sha256")})
                _finish(task,"complete",seconds=seconds)
    except Exception as e:
        # Validation/download GET failures are safe to resume by persisted ID
        # (or before POST). Ambiguous POSTs must never be resubmitted silently.
        import httpx
        transient=isinstance(e,httpx.RequestError) or isinstance(e,httpx.HTTPStatusError) and e.response.status_code>=500
        if transient:
            with LOCK:
                current=_state().get("plan")
                if current and current["id"]==task[0]:
                    item=current["items"][task[1]];render=item.get("render",{})
                    if not render.get("prompt_id_submitting") or render.get("prompt_id"):
                        if current["status"]=="cancelled":item.update(status="cancelled",step="cancelled")
                        else:
                            item.update(status="queued",step="waiting for ComfyUI",error=None)
                            current["cursor"]=min(task[1],current.get("cursor",task[1]))
                            current["retry_after"]=time.time()+30
                        _save();return
        # Never disclose URLs, secrets, prompts or raw service exception data.
        code=type(e).__name__
        message=str(e).casefold()
        restart=any(k in message for k in ("node execution error","rejected","configuration changed","interrupted during image prompt submission"))
        _finish(task,"failed",f"{code}: installation image generation failed; check approved connection, model/workflow compatibility, or retry.",retry_kind="restart" if restart else "resume")
