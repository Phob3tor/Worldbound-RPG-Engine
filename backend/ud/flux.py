"""Profile-local FLUX configuration and a serial, persisted image test laboratory.

Workflow JSON remains authoritative. Optional graph extensions use mapped input
anchors; incompatible graphs are rejected, never silently rewritten.
"""
import asyncio, copy, hashlib, json, os, re, secrets, time
from typing import Literal
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, func
from .auth import account
from .comfy import ComfyClient, WorkflowError, profile_graph, load_profiles, validate_graph
from .content import active_module_id, read, module_scope
from .db import Account, Job, Session, get_db, now, uid
from .gear_rules import gear_lock
from .generation_settings import image_prompt_text

router=APIRouter(prefix="/api/flux")
CATEGORIES=("character_portrait","reusable_opponent","boss_portrait","equipment","item","material","ability_icon","class_icon","faction_icon","status_icon","token","currency","campaign_background","battle_background","dungeon_background","raid_background","module_cover","profile_picture","generic_icon","vehicle_portrait","nemesis_portrait","crisis_background","building_background")
LEGACY=("portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance","lora","lora_strength","workflow_overrides","comfy_mode","comfy_url")
DEFAULTS={"cfg":None,"seed_mode":"character","batch_size":1,"output_format":"jpeg","jpeg_quality":80,"image_compression":True,"request_timeout":600,"retry_count":1,"release_model":False,"queue_limit":1000}
FLUX_FIELDS=("model","clip_l","t5","vae","width","height","steps","cfg","flux_guidance","sampler","scheduler","denoise","batch_size","model_precision","text_encoder_precision","negative_prompt")
PARAM_NAMES=set(FLUX_FIELDS)|set(DEFAULTS)|{"portrait_profile","seed","lora_preset","lora_ids"}
ID_PATTERN=r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}$"
def valid_model_name(v):
    # Filename/subfolder relative to ComfyUI's model roots. No host paths,
    # URLs, or path escapes accepted by this manager.
    if not isinstance(v,str) or not v.strip() or len(v)>400 or ":" in v or v.startswith(("/", "\\")) or ".." in v.replace("\\","/").split("/") or "\x00" in v:
        raise ValueError("Use a relative ComfyUI model filename")
    return v

class Params(BaseModel):
    model_config=ConfigDict(extra="forbid")
    portrait_profile:str|None=Field(default=None,pattern=ID_PATTERN)
    model:str|None=Field(default=None,max_length=400)
    clip_l:str|None=Field(default=None,max_length=400)
    t5:str|None=Field(default=None,max_length=400)
    vae:str|None=Field(default=None,max_length=400)
    width:int|None=Field(default=None,ge=64,le=1536,multiple_of=16)
    height:int|None=Field(default=None,ge=64,le=1536,multiple_of=16)
    steps:int|None=Field(default=None,ge=1,le=100)
    cfg:float|None=Field(default=None,ge=0,le=20)
    flux_guidance:float|None=Field(default=None,ge=0,le=20)
    sampler:str|None=Field(default=None,max_length=100)
    scheduler:str|None=Field(default=None,max_length=100)
    denoise:float|None=Field(default=None,ge=0,le=1)
    seed:int|None=Field(default=None,ge=0,le=2**53-1)
    seed_mode:Literal["character","random","fixed"]|None=None
    batch_size:int|None=Field(default=None,ge=1,le=8)
    model_precision:str|None=Field(default=None,max_length=100)
    text_encoder_precision:str|None=Field(default=None,max_length=100)
    negative_prompt:str|None=Field(default=None,max_length=6000)
    output_format:Literal["jpeg","png","webp"]|None=None
    jpeg_quality:int|None=Field(default=None,ge=40,le=100)
    image_compression:bool|None=None
    request_timeout:int|None=Field(default=None,ge=15,le=7200)
    retry_count:int|None=Field(default=None,ge=0,le=5)
    release_model:bool|None=None
    queue_limit:int|None=Field(default=None,ge=1,le=1000)
    lora_preset:str|None=Field(default=None,max_length=80)
    lora_ids:list[str]|None=Field(default=None,max_length=32)

class LoRA(BaseModel):
    model_config=ConfigDict(extra="forbid")
    id:str=Field(pattern=ID_PATTERN)
    model:str=Field(min_length=1,max_length=400)
    display_name:str=Field(default="",max_length=150)
    description:str=Field(default="",max_length=1000)
    enabled:bool=True
    model_strength:float=Field(default=.8,ge=-3,le=3)
    clip_strength:float=Field(default=0,ge=-3,le=3)
    trigger_words:str|list[str]=Field(default="")
    model_family:str=Field(default="flux",max_length=80)
    order:int=Field(default=0,ge=0,le=1024)
    modules:list[str]=Field(default_factory=list,max_length=100)
    artstyles:list[str]=Field(default_factory=list,max_length=100)
    categories:list[str]=Field(default_factory=list,max_length=24)
    preview:str|None=Field(default=None,max_length=256)

class Preset(BaseModel):
    model_config=ConfigDict(extra="forbid")
    id:str=Field(pattern=ID_PATTERN)
    name:str=Field(min_length=1,max_length=150)
    lora_ids:list[str]=Field(default_factory=list,max_length=32)
    modules:list[str]=Field(default_factory=list,max_length=100)
    artstyles:list[str]=Field(default_factory=list,max_length=100)
    categories:list[str]=Field(default_factory=list,max_length=24)
    enabled:bool=True

class ParameterPreset(BaseModel):
    model_config=ConfigDict(extra="forbid")
    id:str=Field(pattern=ID_PATTERN)
    name:str=Field(min_length=1,max_length=150)
    parameters:Params=Field(default_factory=Params)

class ConfigPatch(BaseModel):
    model_config=ConfigDict(extra="forbid")
    parameters:Params|None=None
    categories:dict[str,Params|None]|None=None
    loras:list[LoRA]|None=Field(default=None,max_length=256)
    presets:list[Preset]|None=Field(default=None,max_length=100)
    parameter_presets:list[ParameterPreset]|None=Field(default=None,max_length=100)

class TestRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    prompt:str=Field(default="",max_length=16000)
    manual_prompt:str|None=Field(default=None,max_length=16000)
    category:str="character_portrait"
    artstyle:str|None=Field(default=None,max_length=80)
    module_id:str|None=Field(default=None,max_length=80)
    seed:int|None=Field(default=None,ge=0,le=2**53-1)
    overrides:Params=Field(default_factory=Params)
    subject:dict|None=None
    character_id:str|None=Field(default=None,max_length=100)
    enemy_key:str|None=Field(default=None,max_length=400)
    legacy_prompt:bool=False
    rule_manager:bool=False

def config_for(s):
    stored=s.get("flux_config")
    if not isinstance(stored,dict):
        stored={}
        if s.get("lora") and (s.get("portrait_profile") or "").endswith("_lora"):
            stored["loras"]=[{"id":"legacy","model":s["lora"],"display_name":"Legacy LoRA","model_strength":s.get("lora_strength",.8),"clip_strength":0,"model_family":"flux","trigger_words":"","enabled":True}]
    return {k:copy.deepcopy(stored.get(k,default)) for k,default in (("parameters",{}),("categories",{}),("loras",[]),("presets",[]),("parameter_presets",[]))}

def validate_config(value):
    """Also used by portable profile import."""
    v=ConfigPatch.model_validate(value)
    c=v.model_dump(exclude_none=True)
    byid=set()
    for entry in v.loras or []:
        if entry.id in byid:raise ValueError("Duplicate LoRA identifier: "+entry.id)
        byid.add(entry.id);valid_model_name(entry.model)
        t=entry.trigger_words
        if sum(map(len,t))>1500 if isinstance(t,list) else len(t)>1500:raise ValueError("LoRA trigger words exceed 1500 characters")
        if any(x not in CATEGORIES for x in entry.categories):raise ValueError("Unknown LoRA category")
        if any(len(x)>80 for x in entry.modules+entry.artstyles):raise ValueError("LoRA scope too long")
    presets=set()
    for pr in v.presets or []:
        if pr.id in presets:raise ValueError("Duplicate LoRA preset identifier: "+pr.id)
        presets.add(pr.id)
        if any(x not in byid for x in pr.lora_ids):raise ValueError("LoRA preset refers to missing LoRA")
        if any(x not in CATEGORIES for x in pr.categories):raise ValueError("Unknown preset category")
    for cat in (v.categories or {}):
        if cat not in CATEGORIES:raise ValueError("Unknown image category: "+cat)
    parameter_preset_ids=set()
    for entry in v.parameter_presets or []:
        if entry.id in parameter_preset_ids:raise ValueError("Duplicate FLUX parameter preset identifier: "+entry.id)
        parameter_preset_ids.add(entry.id)
    for p in [v.parameters]+list((v.categories or {}).values())+[entry.parameters for entry in v.parameter_presets or []]:
        if not p:continue
        for key in ("model","clip_l","t5","vae"):
            val=getattr(p,key)
            if val is not None:valid_model_name(val)
        if p.lora_preset and p.lora_preset not in presets:raise ValueError("Unknown LoRA preset")
        if p.lora_ids is not None and any(x not in byid for x in p.lora_ids):raise ValueError("Unknown LoRA identifier")
    return {k:c.get(k,default) for k,default in (("parameters",{}),("categories",{}),("loras",[]),("presets",[]),("parameter_presets",[]))}

def matching(record, module, style, category):
    return all(not record.get(key) or value in record[key] for key,value in (("modules",module),("artstyles",style),("categories",category)))

def image_settings(settings,category,artstyle=None,overrides=None):
    """Flatten the snapshot, applying explicit global/category/job overrides.
    Old profile defaults and module defaults are retained if fields are absent.
    """
    if category not in CATEGORIES:raise WorkflowError("Unknown image category: "+str(category))
    s=copy.deepcopy(settings)
    c=config_for(s)
    global_=c["parameters"] or {}
    category_=c["categories"].get(category) or {}
    # Do not let resolution overrides from a different category bleed into this one.
    config={**global_,**category_,**(overrides or {})}
    config={k:v for k,v in config.items() if k in PARAM_NAMES and v is not None}
    config=Params.model_validate(config).model_dump(exclude_none=True)
    for k in ("model","clip_l","t5","vae"):
        if k in config:valid_model_name(config[k])
    for key,value in DEFAULTS.items():s.setdefault(key,value)
    s.update(config)
    if s.get("cfg") is None:s["cfg"]=s.get("guidance",1.0)
    s["_category"]=category;s["_artstyle"]=artstyle
    s["_explicit_flux_params"]=sorted(config)
    module=active_module_id()
    loras=c["loras"]
    selected=None
    if "lora_ids" in config:selected=config["lora_ids"]
    elif config.get("lora_preset"):
        preset=next((x for x in c["presets"] if x.get("id")==config["lora_preset"]),None)
        if not preset:raise WorkflowError("Unknown LoRA preset")
        if not preset.get("enabled",True) or not matching(preset,module,artstyle,category):raise WorkflowError("Selected LoRA preset does not match this asset scope")
        selected=preset["lora_ids"]
    else:
        presets=[p for p in c["presets"] if p.get("enabled",True) and matching(p,module,artstyle,category) and any(p.get(k) for k in ("modules","artstyles","categories"))]
        if presets:
            presets.sort(key=lambda p:sum(bool(p.get(k)) for k in ("modules","artstyles","categories")),reverse=True)
            selected=presets[0]["lora_ids"]
    ids={x.get("id"):x for x in loras}
    if selected is not None and any(k not in ids for k in selected):raise WorkflowError("LoRA selection refers to unknown identifier")
    if overrides and "lora_ids" in overrides:
        chosen=[x for x in loras if x["id"] in (selected or [])]
    else:chosen=[x for x in loras if x.get("enabled",True) and matching(x,module,artstyle,category) and (selected is None or x["id"] in selected)]
    order={k:i for i,k in enumerate(selected or [])}
    chosen.sort(key=lambda x:(int(x.get("order",0)),order.get(x["id"],0),x["id"]))
    # Preserve the old single LoRA only while the advanced manager has not
    # explicitly configured a list (including an explicitly empty list).
    if "flux_config" not in s and selected is None and s.get("lora") and (s.get("portrait_profile") or "").endswith("_lora"):
        chosen=[{"id":"legacy","model":s["lora"],"display_name":"Legacy LoRA","model_strength":s.get("lora_strength",.8),"clip_strength":0,"model_family":"flux","trigger_words":"","enabled":True}]
    if len(chosen)>32:raise WorkflowError("Maximum 32 active LoRAs per image")
    s["_loras"]=copy.deepcopy(chosen)
    return s

def queue_limit(settings):
    return max(1,min(1000,int(config_for(settings)["parameters"].get("queue_limit") or settings.get("queue_limit") or 1000)))

def _mapping(p,g,key):
    loc=p.get("map",{}).get(key)
    if not isinstance(loc,list) or len(loc)!=2:return None
    node,k=map(str,loc)
    if node not in g or k not in g[node]["inputs"]:return None
    return node,k

def _set(p,g,key,val,required=False):
    m=_mapping(p,g,key)
    if m:
        g[m[0]]["inputs"][m[1]]=val
        return True
    if required:raise WorkflowError(f"Workflow does not support parameter '{key}'; provide a mapping or choose another workflow")
    return False

def _new_id(g):
    i=1
    while str(i) in g:i+=1
    return str(i)

def _link(value,g):
    return isinstance(value,list) and len(value)==2 and isinstance(value[0],str) and value[0] in g and type(value[1]) is int

def _anchors(p,g):
    anchor=p.get("lora_chain",{})
    sampler=anchor.get("sampler")
    text=anchor.get("encoder")
    if sampler is None:
        m=_mapping(p,g,"cfg") or _mapping(p,g,"guidance")
        sampler=m[0] if m and g[m[0]]["class_type"]=="KSampler" else None
    if text is None:
        m=_mapping(p,g,"prompt")
        text=m[0] if m and g[m[0]]["class_type"] in ("CLIPTextEncode","CLIPTextEncodeFlux") else None
    if sampler is not None:sampler=str(sampler)
    if text is not None:text=str(text)
    if sampler not in g or text not in g or "model" not in g[sampler]["inputs"] or "positive" not in g[sampler]["inputs"] or "clip" not in g[text]["inputs"]:
        return None,None
    return sampler,text

def _implicit_mapping(p,g):
    # For older worldbound API graphs, derive optional input locations from
    # existing mapped seed, latent width and CFG. No fixed node identifiers.
    for source,fields in (("seed",{"sampler":"sampler_name","scheduler":"scheduler","denoise":"denoise","cfg":"cfg"}),("width",{"batch_size":"batch_size"}),("model",{"model_precision":"weight_dtype"}),("clip_l",{"text_encoder_precision":"dtype"})):
        m=_mapping(p,g,source)
        if m:
            for field,input_ in fields.items():
                if input_ in g[m[0]]["inputs"]:p["map"].setdefault(field,[m[0],input_])

def _unwrap_chain(p,g,sampler,text):
    # Supplied _lora graphs have one legacy loader between model and sampler.
    # A mapped LoraLoader can be bypassed safely; other custom LoRA nodes must
    # specify a compatible base graph themselves.
    inputs=g[sampler]["inputs"]
    model=inputs["model"];clip=g[text]["inputs"]["clip"]
    while _link(model,g) and g[model[0]]["class_type"] in ("LoraLoaderModelOnly","LoraLoader"):
        nid=model[0];node=g[nid]
        if not _link(node["inputs"].get("model"),g):raise WorkflowError("Unsupported existing LoRA chain")
        model=node["inputs"]["model"]
        if _link(clip,g) and clip[0]==nid:clip=node["inputs"].get("clip")
        # Repoint all existing references (including custom negative encoder).
        for x in g.values():
            for field,val in x["inputs"].items():
                if _link(val,g) and val[0]==nid:
                    if val[1]==0:x["inputs"][field]=model
                    elif val[1]==1 and _link(clip,g):x["inputs"][field]=clip
                    else:raise WorkflowError("Unsupported output in existing LoRA chain")
        del g[nid]
    if not _link(model,g) or not _link(clip,g):raise WorkflowError("LoRA chain needs model and CLIP links")
    return copy.deepcopy(model),copy.deepcopy(clip)

def _family_ok(lora,name,model):
    family=str(lora.get("model_family","flux")).lower().strip().replace("-","_").replace(" ","_")
    if family in ("","any","flux","flux1","flux_1"):return True
    identity=(name+" "+str(model)).lower()
    return family in ("gguf","fp8","schnell","dev","flux_gguf","flux_fp8","flux_schnell","flux_dev") and family.split("_")[-1] in identity

def image_graph(settings,prompt,seed,*,composed=False,lab=False):
    """Return profile name, effective profile, validated-shape graph, digest.
    Call validate_graph against real backend before submission.
    """
    s=settings
    name=s.get("portrait_profile","flux_fp8")
    params={k:s.get(k) for k in ("model","clip_l","t5","vae","width","height","steps","guidance","lora","lora_strength")}
    p,g,source_sha=profile_graph(name,s.get("workflow_overrides",{}).get(name),params,composed=True)
    if p["kind"]!="portrait":raise WorkflowError("Wrong profile type; choose an image workflow")
    _implicit_mapping(p,g)
    explicit=set(s.get("_explicit_flux_params",[]))
    for key in ("model","clip_l","t5","vae","width","height","steps"):
        if key in explicit and s.get(key) is not None:_set(p,g,key,s[key],required=True)
    # Legacy guidance field was CFG, never FLUX guidance.
    cfg=s.get("cfg",s.get("guidance"))
    if cfg is not None:
        if not _set(p,g,"cfg",cfg):
            _set(p,g,"guidance",cfg,required="cfg" in explicit)
    for key in ("sampler","scheduler","denoise","batch_size","model_precision","text_encoder_precision"):
        if s.get(key) is not None:
            _set(p,g,key,s[key],required=key in explicit and (key!="batch_size" or s[key]!=1))
    # Single-asset generation takes only one image; support actual multi-image
    # output in the test lab, not discarded production batches.
    batch=int(s.get("batch_size") or 1)
    if batch>1 and not lab:raise WorkflowError("Batch size above 1 is supported in the FLUX lab; normal asset jobs require one image")
    if s.get("output_format","jpeg") not in ("jpeg","png","webp"):
        raise WorkflowError("Unsupported image format")
    if s.get("seed_mode")=="fixed" and s.get("seed") is None:raise WorkflowError("Set a fixed seed or choose random/character seed mode")
    seed=int(s.get("seed") if s.get("seed_mode")=="fixed" else s.get("_random_image_seed",seed) if s.get("seed_mode")=="random" else seed)
    _set(p,g,"seed",seed,required=True)
    sampler,text=_anchors(p,g)
    loras=s.get("_loras",[])
    legacy_chain=bool(sampler and _link(g[sampler]["inputs"].get("model"),g) and g[g[sampler]["inputs"]["model"][0]]["class_type"] in ("LoraLoader","LoraLoaderModelOnly"))
    # Old callers with no flattened settings still use their original graph.
    if "_loras" not in s and legacy_chain and s.get("lora"):
        loras=[{"id":"legacy","model":s["lora"],"model_strength":s.get("lora_strength",.8),"clip_strength":0,"model_family":"flux","trigger_words":""}]
    if loras or legacy_chain:
        if not sampler or not text:raise WorkflowError("This workflow lacks LoRA model/CLIP anchors; supply the lora_chain mapping")
        model,clip=_unwrap_chain(p,g,sampler,text)
        base_clip=copy.deepcopy(clip)
        for lora in loras:
            valid_model_name(lora["model"])
            if not _family_ok(lora,name,s.get("model")):raise WorkflowError(f"LoRA {lora['model']} declares an incompatible model family")
            nid=_new_id(g)
            ms=float(lora.get("model_strength",.8));cs=float(lora.get("clip_strength",0))
            if cs:
                g[nid]={"class_type":"LoraLoader","inputs":{"model":model,"clip":clip,"lora_name":lora["model"],"strength_model":ms,"strength_clip":cs}}
                model=[nid,0];clip=[nid,1]
            else:
                g[nid]={"class_type":"LoraLoaderModelOnly","inputs":{"model":model,"lora_name":lora["model"],"strength_model":ms}}
                model=[nid,0]
        g[sampler]["inputs"]["model"]=model
        for node in g.values():
            if node["class_type"] in ("CLIPTextEncode","CLIPTextEncodeFlux") and node["inputs"].get("clip")==base_clip:node["inputs"]["clip"]=clip
        g[text]["inputs"]["clip"]=clip
    if not composed:prompt=image_prompt_text(prompt)
    triggers=[]
    for lora in loras:
        words=lora.get("trigger_words","")
        for word in words if isinstance(words,list) else [words]:
            if word.strip() and word.strip() not in triggers:triggers.append(word.strip())
    if triggers:
        prompt += ", "+", ".join(triggers)
        if "NATURAL ANIMAL STUDY." in prompt:
            prompt += ". Keep the exact stated natural animal species, anatomy and proportions; rendering style only."
        elif "FICTIONAL MICROFORM STUDY." in prompt:
            prompt += ". Keep the exact authored fictional microform shape, faceless structures and optical proportions; rendering style only."
    _set(p,g,"prompt",prompt,required=True)
    # FLUX's dual-encoder node has separate CLIP-L and T5 text inputs. A
    # mapped positive prompt must reach both when the other input is literal;
    # otherwise stale default text can defeat the authored species anatomy.
    positive_location=_mapping(p,g,"prompt")
    if positive_location:
        node,field=positive_location
        if g[node]["class_type"]=="CLIPTextEncodeFlux" and field in ("clip_l","t5xxl"):
            other="t5xxl" if field=="clip_l" else "clip_l"
            if isinstance(g[node]["inputs"].get(other),str):
                g[node]["inputs"][other]=prompt;p["map"]["positive_"+other]=[node,other]
    negative=s.get("negative_prompt")
    if negative:
        # FLUX native flow guidance is not classifier-free negative guidance.
        # A custom mapped negative input is authoritative. Only a genuine
        # KSampler with explicitly usable CFG can support the optional legacy
        # dual-conditioning branch; never invent it for arbitrary FLUX nodes.
        mapped_negative=_mapping(p,g,"negative_prompt")
        if not mapped_negative:
            if not sampler or not text or g[sampler].get("class_type") not in ("KSampler","KSamplerAdvanced"):
                raise WorkflowError("This workflow cannot encode a negative prompt; select a mapped custom workflow")
            if cfg is None or cfg<=1:raise WorkflowError("Negative prompt requires CFG above 1 in the provided KSampler workflows")
        if not _set(p,g,"negative_prompt",negative):
            nid=_new_id(g);g[nid]={"class_type":"CLIPTextEncode","inputs":{"text":negative,"clip":copy.deepcopy(g[text]["inputs"]["clip"])}}
            old=g[sampler]["inputs"].get("negative")
            g[sampler]["inputs"]["negative"]=[nid,0]
            # Remove former zero-out branch if it has no other consumers.
            if _link(old,g) and g[old[0]]["class_type"]=="ConditioningZeroOut" and not any(_link(v,g) and v[0]==old[0] for n in g.values() for v in n["inputs"].values()):del g[old[0]]
        if not mapped_negative and cfg is not None and cfg<=1:raise WorkflowError("Negative prompt requires CFG above 1 in the provided KSampler workflows")
    flux_guidance=s.get("flux_guidance")
    if flux_guidance is not None:
        if not _set(p,g,"flux_guidance",flux_guidance):
            if not sampler:raise WorkflowError("Workflow does not support FLUX Guidance; choose a mapped workflow")
            nid=_new_id(g);g[nid]={"class_type":"FluxGuidance","inputs":{"conditioning":copy.deepcopy(g[sampler]["inputs"]["positive"]),"guidance":float(flux_guidance)}}
            g[sampler]["inputs"]["positive"]=[nid,0]
    # Remove stale mapping entries that bypassed the original fixed LoRA node.
    p["map"]={k:v for k,v in p["map"].items() if _mapping(p,g,k)}
    effective={}
    for k in p["map"]:
        m=_mapping(p,g,k)
        if m:effective[k]=copy.deepcopy(g[m[0]]["inputs"][m[1]])
    effective.update(prompt_version=s.get("_preview_prompt_version","1.20"),seed=seed,prompt=prompt,negative_prompt=negative or "",loras=copy.deepcopy(loras),flux_guidance=flux_guidance,cfg=cfg,category=s.get("_category"),artstyle=s.get("_artstyle"),output_format=s.get("output_format","jpeg"),jpeg_quality=s.get("jpeg_quality",80),image_compression=s.get("image_compression",True))
    # Record original file digest AND final graph hash incl all applied parameters.
    digest=hashlib.sha256((source_sha+json.dumps(g,sort_keys=True,ensure_ascii=False,separators=(",",":"))).encode()).hexdigest()
    p["_effective"]=effective;p["_source_sha256"]=source_sha;p["_graph_sha256"]=digest;p["_profile"]=name
    return name,p,g,digest

def graph_metadata(p,g,s):
    from .portrait_visual import redact_workflow
    e=redact_workflow(copy.deepcopy(p.get("_effective",{})))
    return {**({"rule_decision":s["_art_direction_snapshot"]["rule_decision"]} if s.get("_art_direction_snapshot",{}).get("rule_decision") else {}),"prompt":e.get("prompt"),"prompt_version":e.get("prompt_version"),"seed":e.get("seed"),"parameters":e,"loras":e.get("loras",[]),"artstyle":e.get("artstyle"),"category":e.get("category"),"module_id":active_module_id(),"profile":p.get("_profile"),"workflow_sha256":p.get("_source_sha256"),"graph_sha256":p.get("_graph_sha256"),"mode":s.get("comfy_mode","mock")}

def image_client(s):
    url=os.getenv("UD_MOCK_URL","http://127.0.0.1:8188") if s.get("comfy_mode","mock")=="mock" else s.get("comfy_url","http://host.docker.internal:8188")
    timeout=s.get("request_timeout") or config_for(s)["parameters"].get("request_timeout") or 600
    return ComfyClient(url,timeout=int(timeout))

async def wait_image(cl,graph,s,state,pid_key="portrait_prompt_id",persist=None,progress=None):
    """Submit or resume one image request. Only retry definitive node errors.
    A network error or timeout may have an active server job; never duplicate
    that work automatically. Persist each transition before/after POST.
    """
    from .generation_timing import begin_phase
    begin_phase("image",s)
    submitting_key=pid_key+"_submitting"
    retry_key=pid_key+"_retries"
    retry_count=max(0,min(5,int(s.get("retry_count") or 0)))
    def save(patch,step):
        state.update(patch)
        if persist:persist(patch,step)
    if state.get(submitting_key) and not state.get(pid_key):
        raise WorkflowError("Interrupted during image prompt submission; retry manually to avoid duplicate requests")
    while True:
        pid=state.get(pid_key)
        if not pid:
            # GET is idempotent and can be retried on transient network failures.
            for attempt in range(retry_count+1):
                try:
                    errors=validate_graph(graph,await cl.objects())
                    break
                except (httpx.RequestError,httpx.HTTPStatusError):
                    if attempt>=retry_count:raise
                    await asyncio.sleep(min(4,2**attempt))
            if errors:raise WorkflowError("; ".join(errors)[:2000])
            save({submitting_key:True},"submitting")
            pid=await cl.submit(graph)
            save({pid_key:pid,submitting_key:False},"submitted")
        try:return await cl.wait(pid,progress)
        except WorkflowError as e:
            count=int(state.get(retry_key) or 0)
            if "node execution error" not in str(e) or count>=retry_count:raise
            save({pid_key:None,retry_key:count+1,submitting_key:False},f"explicit node error; retry {count+1}/{retry_count}")
async def download_image(cl,descriptor,s):
    # Retrying GET /view cannot duplicate inference. Never automatically
    # repeat an ambiguous POST /prompt or timeout of known running prompt.
    for attempt in range(int(s.get("retry_count") or 0)+1):
        try:return await cl.image(descriptor)
        except (httpx.RequestError,httpx.HTTPStatusError):
            if attempt>=int(s.get("retry_count") or 0):raise
            await asyncio.sleep(min(4,2**attempt))

async def release_after_image(cl,s):
    """Explicit opt-in only: /free affects whole shared backend, so avoid
    doing it while the external Comfy queue reports work."""
    if not s.get("release_model"):return None
    if s.get("comfy_mode","mock")=="mock":return "mock: no GPU to release"
    try:
        queue=await cl.get("/queue")
        if queue.get("queue_running") or queue.get("queue_pending"):return "Skipped: ComfyUI has active jobs"
        async with httpx.AsyncClient(base_url=cl.url,timeout=15,trust_env=False) as c:
            r=await c.post("/free",json={"unload_models":True,"free_memory":True});r.raise_for_status()
        return "Requested model release"
    except Exception as e:return "Model release not available: "+str(e)[:200]

def profile_catalog(objects=None):
    output={}
    for name in load_profiles():
        try:p,g,_=profile_graph(name)
        except Exception as e:output[name]={"error":str(e)};continue
        if p.get("kind")!="portrait":continue
        _implicit_mapping(p,g);sampler,text=_anchors(p,g)
        supported={field:bool(_mapping(p,g,field)) for field in FLUX_FIELDS}
        for key in ("negative_prompt","flux_guidance"):
            supported[key]=supported[key] or bool(sampler and text)
        supported["loras"]=bool(sampler and text)
        for k in ("seed_mode","seed","request_timeout","retry_count","release_model","queue_limit","output_format","jpeg_quality","image_compression"):supported[k]=True
        options={}
        if objects is not None:
            for field in FLUX_FIELDS:
                loc=_mapping(p,g,field)
                if loc:
                    spec=objects.get(g[loc[0]]["class_type"],{}).get("input",{})
                    rule=spec.get("required",{}).get(loc[1]) or spec.get("optional",{}).get(loc[1])
                    if not rule:supported[field]=False
                    elif isinstance(rule[0],list):options[field]=rule[0]
            if "FluxGuidance" not in objects and not _mapping(p,g,"flux_guidance"):supported["flux_guidance"]=False
            if "LoraLoader" not in objects and "LoraLoaderModelOnly" not in objects:supported["loras"]=False
        output[name]={**p,"supported":supported,"options":options,"clip_lora_supported":objects is None or "LoraLoader" in objects}
    return output

@router.get("")
def get_flux(a:Account=Depends(account)):
    return config_for(a.settings)

@router.patch("")
def save_flux(patch:ConfigPatch,db=Depends(get_db),a:Account=Depends(account)):
    try:
        with gear_lock:
            db.refresh(a)
            c=config_for(a.settings)
            delta=patch.model_dump(exclude_unset=True)
            for key,changes in delta.items():
                if key=="parameters":
                    if changes is None:c[key]={}
                    else:
                        for k,v in changes.items():
                            if v is None:c[key].pop(k,None)
                            else:c[key][k]=v
                elif key=="categories":
                    if changes is None:c[key]={}
                    else:
                        for cat,v in changes.items():
                            if v is None:c[key].pop(cat,None)
                            else:
                                target=c[key].setdefault(cat,{})
                                for k,x in v.items():
                                    if x is None:target.pop(k,None)
                                    else:target[k]=x
                else:c[key]=changes or []
            c=validate_config(c)
            from .art_direction import pin_visible_variants
            pinned=pin_visible_variants(db,a)
            a.settings={**pinned,"flux_config":c};db.commit()
            return c
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:2000])

@router.get("/catalog")
async def catalog(a:Account=Depends(account)):
    try:
        cl=image_client(a.settings);response=await cl.connection();objects=await cl.objects()
        response["profiles"]=profile_catalog(objects)
        response["samplers"]=objects.get("KSampler",{}).get("input",{}).get("required",{}).get("sampler_name",[[]])[0]
        response["schedulers"]=objects.get("KSampler",{}).get("input",{}).get("required",{}).get("scheduler",[[]])[0]
        for k in ("samplers","schedulers"):
            if not isinstance(response[k],list):response[k]=[]
        return response
    except Exception as e:
        return {"models":{},"nodes":[],"stats":{},"profiles":profile_catalog(),"backend_error":str(e)[:800]}

def lab_context(a,c,db=None):
    from .art_direction import image_settings as art_settings, compose_prompt
    from .portrait_visual import request_content
    raw=copy.deepcopy(a.settings)
    overrides=c.overrides.model_dump(exclude_none=True)
    # Explicit request seed beats a fixed global seed for visual comparisons.
    seed=c.seed if c.seed is not None else (overrides.get("seed") if overrides.get("seed_mode")=="fixed" else secrets.randbelow(2147483648))
    if c.seed is not None:overrides.update(seed=c.seed,seed_mode="fixed")
    if c.artstyle is not None:overrides["style_id"]=c.artstyle
    if c.manual_prompt:overrides["manual_prompt"]=c.manual_prompt
    if c.category not in CATEGORIES:raise ValueError("Unknown image category")
    if (c.subject is not None or c.character_id or c.enemy_key) and c.category not in ("character_portrait","reusable_opponent","boss_portrait"):
        raise ValueError("Structured species previews require a portrait category")
    s=art_settings(raw,c.category,overrides=overrides)
    # Persist a stable image seed, including random mode, for this preview/test.
    if s.get("seed_mode")=="fixed" and type(s.get("seed")) is int:seed=s["seed"]
    if s.get("seed_mode")=="random":s["_random_image_seed"]=seed
    info=request_content(db,a,c.subject,c.character_id,c.enemy_key,c.prompt,seed,c.legacy_prompt)
    if info.get("rule_subject"):
        s=art_settings(raw,c.category,overrides=overrides,subject=info["rule_subject"])
        if s.get("seed_mode")=="random":s["_random_image_seed"]=seed
    if c.legacy_prompt:s["_preview_prompt_version"]="legacy-comparison"
    actual=compose_prompt(s,c.category,info["content"])
    if actual.get("negative_prompt"):
        s["negative_prompt"]=" ".join(dict.fromkeys(x for x in (s.get("negative_prompt"),actual["negative_prompt"]) if x))
    return s,actual,seed,info

def lab_settings(a,c):
    s,actual,seed,_=lab_context(a,c)
    return s,actual["prompt"],seed


def lab_diagnostics(s,actual,seed,info,p,g):
    from .art_direction import compose_prompt
    from .portrait_visual import workflow_diagnostics,redact_workflow,diagnostic_warnings
    meta=p.get("_effective",{});final=meta.get("prompt",actual["prompt"])
    parts=list(actual["parts"])
    if final!=actual["prompt"]:
        parts.append({"label":"LoRA trigger words","text":final[len(actual["prompt"]):].lstrip(", ")})
    original=compose_prompt(s,actual["category"],info["original_content"])["prompt"]
    # The same style/prefix/suffix and LoRA words surround the legacy input.
    if final.startswith(actual["prompt"]):original+=final[len(actual["prompt"]):]
    result={**({"rule_decision":actual["rule_decision"]} if actual.get("rule_decision") else {}),"parts":parts,"subject_parts":info.get("subject_parts",[]),"visual_definition":info.get("visual_definition"),"subject":info.get("subject"),"prompt_version":meta.get("prompt_version","1.20"),**{k:info[k] for k in ("template_id","visible_age","actual_age","age_model","previous_prompt_version","age") if k in info},"content":info["content"],"original_content":info["original_content"],"original_prompt":original,"previous_prompt":info.get("previous_prompt"),"seed":meta.get("seed",seed),"visual_warnings":diagnostic_warnings(s,info),**workflow_diagnostics(p,g)}
    # Avoid exposing credentials inside custom workflow values or diagnostic text.
    return redact_workflow(result)

def _lab_scope(a,c):
    from .module_registry import valid_module
    module=c.module_id or a.module_id
    if not valid_module(module):raise WorkflowError("Unknown or unavailable module")
    return module

@router.get("/subjects")
def subjects(module_id:str|None=None,a:Account=Depends(account)):
    from .module_registry import valid_module
    from .content import classes
    from .character_rules import DEFAULT_GENDER
    mid=module_id or a.module_id
    if not valid_module(mid):raise HTTPException(422,"Unknown module")
    with module_scope(mid):
        from .compatibility import matrix
        return {"species":read("species",{}),"factions":[{"id":k,**v} for k,v in read("factions").get("factions",{}).items()],"classes":list(classes().values()),"genders":list(read("character_rules",{}).get("gender_weights",DEFAULT_GENDER)),"compatibility_matrix":matrix(),"vehicles_enabled":bool(read("world_rules",{}).get("expedition_vehicles",{}).get("enabled"))}

@router.post("/preview")
async def preview(c:TestRequest,a:Account=Depends(account),db=Depends(get_db)):
    try:
        with module_scope(_lab_scope(a,c)):
            if c.rule_manager:c.overrides.batch_size=1
            s,actual,seed,info=lab_context(a,c,db)
            name,p,g,h=image_graph(s,actual["prompt"],seed,composed=True,lab=True)
            m=graph_metadata(p,g,s);diagnostic=lab_diagnostics(s,actual,seed,info,p,g);warnings=list(diagnostic.get("visual_warnings",[]))
            errors=[]
            try:errors=validate_graph(g,await image_client(s).objects())
            except Exception as exc:warnings.append("Could not check installed nodes: "+str(exc)[:300])
            if s.get("comfy_mode","mock")=="mock":warnings.append("Mock backend: no AI inference")
            if diagnostic.get("workflow_redacted"):warnings.append("Credential-bearing inputs were redacted from export; generation itself uses the actual workflow.")
            from .portrait_visual import redact_workflow
            return {**m,**diagnostic,"profile":name,"graph":diagnostic["workflow"],"hash":h,"warnings":redact_workflow(warnings),"errors":redact_workflow(errors)}
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:1500])

@router.post("/tests")
def start_test(c:TestRequest,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    try:
        with module_scope(_lab_scope(a,c)),queue_lock:
            db.refresh(a)
            pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(("queued","running"))))
            if pending>=queue_limit(a.settings):raise HTTPException(409,"Queue is full")
            if c.rule_manager:c.overrides.batch_size=1
            s,actual,seed,info=lab_context(a,c,db)
            name,p,g,h=image_graph(s,actual["prompt"],seed,composed=True,lab=True)
            # Snapshot actual graph and prompt, so changing a preset later
            # or restarting the engine does not mutate an accepted test.
            payload={"flux_test":True,"test":True,"queue_hidden":True,"module_id":active_module_id(),"settings":s,"graph":g,"profile":p,"hash":h,"base":{"seed":seed},"request":c.model_dump(exclude_none=True),"generation":"portrait"}
            j=Job(id=uid(),owner=a.id,payload=payload,result={});db.add(j);db.commit();return {"id":j.id}
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:1500])

def _public_test(j):
    from .jobs import serialize
    v=serialize(j)
    # Return useful test input, not private connection URLs/workflow internals.
    v["payload"]={"request":j.payload.get("request"),"module_id":j.payload.get("module_id")}
    return v

@router.get("/tests")
def list_tests(limit:int=Query(50,ge=1,le=100),db=Depends(get_db),a:Account=Depends(account)):
    rows=db.scalars(select(Job).where(Job.owner==a.id,Job.payload["flux_test"].as_boolean().is_(True)).order_by(Job.created.desc()).limit(limit))
    return {"tests":[_public_test(j) for j in rows if j.result.get("decision")!="discarded"]}

class TestDecision(BaseModel):
    decision:Literal["saved","discarded"]
@router.post("/tests/{id}/decision")
def decide_test(id:str,c:TestDecision,db=Depends(get_db),a:Account=Depends(account)):
    """Save/discard a completed single-picture rule trial, never in the roster.

    Unreferenced discarded test images are deleted. If the owner explicitly
    attached an image elsewhere, keep it and report preservation.
    """
    from .jobs import queue_lock
    from .db import Character,Entry,Media,Battle
    from .config import MEDIA
    from .media import media_lock
    with queue_lock,gear_lock,media_lock:
        j=db.get(Job,id)
        if not j or j.owner!=a.id or not j.payload.get("flux_test") or not j.payload.get("request",{}).get("rule_manager"):raise HTTPException(404,"Rule test not found")
        if j.status not in ("complete","failed","cancelled"):raise HTTPException(409,"Finish the test first")
        if j.result.get("decision")=="discarded":raise HTTPException(409,"Test already discarded")
        result=copy.deepcopy(j.result);result["decision"]=c.decision
        removed=[];retained=[]
        if c.decision=="discarded":
            candidates=set(result.get("images") or [])
            if result.get("portrait"):candidates.add(result["portrait"])
            # Conservative exact-ID string scan across owner records; preserve
            # any referenced media, including backups/gear/portrait variants.
            records=[a.settings]
            records.extend([x.state,x.portrait] for x in db.scalars(select(Character).where(Character.owner==a.id)))
            records.extend(x.data for x in db.scalars(select(Entry).where(Entry.owner==a.id)))
            records.extend(x.state for x in db.scalars(select(Battle).where(Battle.owner==a.id)))
            records.extend([x.payload,x.result] for x in db.scalars(select(Job).where(Job.owner==a.id,Job.id!=j.id)))
            serialized=json.dumps(records,default=str)
            for mid in candidates:
                m=db.get(Media,mid)
                if not m or m.owner!=a.id or mid in serialized:retained.append(mid);continue
                db.delete(m);removed.append(mid)
            result.pop("images",None);result.pop("portrait",None)
        j.result=result;db.commit()
        for mid in removed:
            if re.fullmatch(r"[a-f0-9]{32}",mid):
                for suffix in (".jpg",".webp",".native.webp",".png",".thumb.jpg",".thumb.webp"):
                    (MEDIA/a.id/(mid+suffix)).unlink(missing_ok=True)
        return {"decision":c.decision,"removed":len(removed),"retained":len(retained)}

@router.post("/tests/{id}/retry")
def retry_test(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    with queue_lock:
        j=db.get(Job,id)
        if not j or j.owner!=a.id or not j.payload.get("flux_test"):raise HTTPException(404,"Test not found")
        if j.status not in ("failed","cancelled"):raise HTTPException(409,"Only unsuccessful tests can be retried")
        r=copy.deepcopy(j.result)
        # Explicit execution errors/rejections may be submitted afresh;
        # known timeout IDs resume. Ambiguous submissions require manual retry.
        if "node execution error" in (j.error or "") or "rejected" in (j.error or "") or r.get("submitting") or r.get("prompt_id_submitting"):
            r.pop("prompt_id",None);r.pop("submitting",None);r.pop("prompt_id_submitting",None);r.pop("prompt_id_retries",None)
        j.result=r;j.status="queued";j.step="retrying";j.error=None;j.updated=now();db.commit();return _public_test(j)

async def execute_test(id,owner,payload,result):
    from .jobs import update
    from .media import store_image
    s=payload["settings"];p=payload["profile"];g=payload["graph"]
    try:
        with module_scope(payload["module_id"]):
            cl=image_client(s);started=time.monotonic()
            result["metadata"]=graph_metadata(p,g,s)
            # Old pre-release lab rows may have used one generic submitting flag.
            if result.get("submitting") and not result.get("prompt_id"):result["prompt_id_submitting"]=True
            outputs=await wait_image(cl,g,s,result,pid_key="prompt_id",
                persist=lambda patch,step:update(id,step="FLUX lab: "+step,result=result),
                progress=lambda step:update(id,step="FLUX lab: "+step))
            descriptors=outputs.get(str(p["output"]["node"]),{}).get(p["output"]["key"],[])
            if not isinstance(descriptors,list) or not descriptors:raise WorkflowError("No FLUX lab images returned")
            images=list(result.get("images") or [])
            for i,desc in enumerate(descriptors[:8]):
                if i<len(images):continue
                raw=await download_image(cl,desc,s)
                with Session() as db:
                    mid=store_image(db,owner,raw,filename="flux-lab."+({"jpeg":"jpg"}.get(s.get("output_format"),s.get("output_format","jpg"))),quality=s.get("jpeg_quality",80),format=s.get("output_format","jpeg"),compression=s.get("image_compression",True))
                    images.append(mid);result["images"]=images;result["portrait"]=images[0]
                    j=db.get(Job,id);j.result=copy.deepcopy(result);db.commit()
            result["seconds"]=round(time.monotonic()-started,3)
            result["model_release"]=await release_after_image(cl,s)
            update(id,status="complete",step="complete",result=result)
    except asyncio.CancelledError:raise
    except Exception as exc:update(id,status="failed",step="failed",result=result,error=str(exc)[:2000])
