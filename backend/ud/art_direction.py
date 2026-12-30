"""Non-destructive art direction profiles and module/shared asset variant controls.

Settings are stored in the account's existing JSON, no migration or remote code.
Composition is declarative; no template can execute Python or access objects.
"""
from __future__ import annotations
import copy
import hashlib
import json
import re
import time
from string import Template
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from .auth import account
from .db import Account, Entry, Media, Job, get_db
from .content import active_module_id, read, module_path, current_pack
from .gear_rules import gear_lock
from .generation_settings import image_prompt_text

router=APIRouter(prefix="/api/art-direction")
CATEGORIES=("character_portrait","reusable_opponent","boss_portrait","equipment","item","material",
    "ability_icon","class_icon","faction_icon","status_icon","token","currency","campaign_background",
    "battle_background","dungeon_background","raid_background","module_cover","profile_picture","generic_icon")
# Style descriptions intentionally contain only visual media instructions, never world lore.
_STYLE_ROWS=(
("photorealistic","Photorealistic","Photorealistic image, true-to-life material surfaces, realistic optics and natural textures."),
("cinematic-photography","Cinematic Photography","Cinematic live-action still, carefully controlled lighting, depth of field, filmic contrast and atmospheric lens rendering."),
("realistic-painting","Realistic Digital Painting","Realistic digital painting, subtle expressive brushwork, precise anatomy and physically plausible light."),
("fantasy-illustration","Fantasy Illustration","Rich fantasy illustration with painterly forms, illustrative lighting and finely rendered ornamental details."),
("western-comic","Western Comic","Western comic-book rendering, crisp ink contours, bold color blocks, dynamic illustrated lighting."),
("graphic-novel","Graphic Novel","Atmospheric graphic novel art, deliberate ink lines, textured shadows and sophisticated limited palette."),
("anime","Anime","Detailed anime-style illustration, expressive shapes, clear linework, crisp colorful shading."),
("manga","Manga","Japanese manga rendering, fine expressive black ink, delicate screen tones, clean panel-free composition."),
("cel-shading","Cel Shading","Clean cel-shaded artwork, sharply separated light and shadow, simplified readable shapes."),
("3d-render","3D Render","High-quality 3D render, realistic material shaders, ambient occlusion, clean studio or environmental light."),
("stylized-3d","Stylized 3D","Stylized three-dimensional art, gently exaggerated forms, clean sculpted surfaces and soft shading."),
("oil-painting","Oil Painting","Traditional oil painting, subtle canvas texture, layered impasto brushwork, luminous glazed colors."),
("watercolor","Watercolor","Traditional watercolor, translucent washes, subtle pigment granulation, softly bleeding edges."),
("dark-fantasy-painting","Dark Fantasy Painting","Dark fantasy painting, expressive atmospheric shadows, textured brushwork, restrained highlights."),
("horror-illustration","Horror Illustration","Atmospheric horror illustration, unsettling contrast, expressive shapes, non-graphic dramatic lighting."),
("pixel-art","Pixel Art","Handcrafted retro pixel art, discrete crisp pixels, coherent limited palette, no smoothing or antialiasing."),
("retro-rpg","Retro RPG Artwork","Retro RPG concept art, handcrafted fantasy-game illustrative treatment, high readability, limited colors."),
("classical-sculpture","Classical Sculpture","Classical sculptural rendering, carved forms and refined relief, luminous stone surface treatment."),
("greek-vase","Ancient Greek Vase Painting","Ancient Greek vase-painting aesthetic, ornamental linear silhouettes and terracotta-and-black pigment treatment."),
("sword-and-sandal","Classic Sword and Sandal Cinema","Classic 1960s–1980s mythological sword-and-sandal cinema still, vintage color film, practical-costume texture and optical lighting."),
("vintage-film","Vintage Film Photography","Vintage analog film photography, soft grain, gently faded colors, subtle optical halation."),
("noir","Noir","Film-noir aesthetic, high contrast chiaroscuro, restrained highlights and dramatic silhouette."),
)
BUILTINS={i:{"id":i,"name":n,"prompt":p,"negative_prompt":"","favorite":False,"builtin":True,"composition":"","prefix":"","suffix":""} for i,n,p in _STYLE_ROWS}
# Old templates combine setting and rendering. Remove only recognizable medium phrases
# when a style is explicitly selected; preserve era, setting, anatomy and composition.
_STYLE_PHRASES=re.compile(r"\b(?:quality illustrated RPG character portrait|graphic[ -]novel (?:illustration|art|environment art)|comic[ -]book illustration|hand[ -]painted cinematic fantasy illustration|hand[ -]painted high fantasy illustration|hand[ -]painted collectible art|hand[ -]painted fantasy game-interface art|painted panoramic art|painted scene|finely painted (?:illustrated history graphic novel|Roman-era historical illustration)|historically inspired illustrated classical antiquity|historically inspired relief engraving|refined historical collectible illustration|original gothic urban-horror illustration|gothic occult collectible illustration|dark gothic urban-horror environmental illustration|dark gothic urban illustrated environment|gothic occult urban dark fantasy illustration|dark gothic urban-horror illustration|gothic urban fantasy illustrated graphic novel|painterly fantasy game portrait|cinematic landscape illustration|stylized graphic novel illustration|classical antique illustration)\b",re.I)
_ID=re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}")
_TEXT_FIELDS=("prefix","suffix","positive_prompt","negative_prompt","composition")

def _text(x,n=4000):
    return str(x or "")[:n]

def _id(x):
    return x if isinstance(x,str) and _ID.fullmatch(x) else None

def _style(row):
    if not isinstance(row,dict) or not _id(row.get("id")):raise ValueError("Invalid artstyle ID")
    sid=row["id"]
    result={k:_text(row.get(k,BUILTINS.get(sid,{}).get(k,"")),4000) for k in ("name","prompt","negative_prompt","composition","prefix","suffix")}
    if not result["name"] or not result["prompt"]:raise ValueError("Style name and prompt are required")
    result["name"]=result["name"][:100]
    result.update(id=sid,favorite=bool(row.get("favorite")),builtin=sid in BUILTINS)
    if row.get("workflow_profile"):
        w=_id(row["workflow_profile"])
        if not w:raise ValueError("Invalid workflow profile")
        result["workflow_profile"]=w
    return result

def normalize(config):
    if not isinstance(config,dict):raise ValueError("Art Direction configuration must be an object")
    if len(json.dumps(config,ensure_ascii=False))>500_000:raise ValueError("Art Direction configuration too large")
    result={k:_text(config.get(k)) for k in _TEXT_FIELDS}
    styles=config.get("styles",[])
    if not isinstance(styles,list) or len(styles)>150:raise ValueError("At most 150 artstyles supported")
    styles=[_style(r) for r in styles]
    if len({s["id"] for s in styles})!=len(styles):raise ValueError("Duplicate artstyle ID")
    result["styles"]=styles
    hidden=config.get("hidden_styles",[])
    result["hidden_styles"]=[s for s in hidden if s in BUILTINS][:len(BUILTINS)] if isinstance(hidden,list) else []
    ids=(set(BUILTINS)|{s["id"] for s in styles})-set(result["hidden_styles"])
    def permitted(v):return v if isinstance(v,str) and v in ids else None
    result["global_style"]=permitted(config.get("global_style"))
    for name in ("module_styles","category_styles"):
        data=config.get(name,{})
        if not isinstance(data,dict):raise ValueError("Invalid style assignment")
        result[name]={k:v for k,v in data.items() if (k in CATEGORIES if name=="category_styles" else _id(k)) and permitted(v)}
    result["module_category_styles"]={}
    for module,values in (config.get("module_category_styles") or {}).items():
        if _id(module) and isinstance(values,dict):result["module_category_styles"][module]={k:v for k,v in values.items() if k in CATEGORIES and permitted(v)}
    result["module_templates"]={}
    for module,values in (config.get("module_templates") or {}).items():
        if not _id(module) or not isinstance(values,dict):continue
        for category,t in values.items():
            if category not in CATEGORIES or not isinstance(t,str) or not t:continue
            if len(t)>4000:raise ValueError("Template too long")
            try:
                # A style template must keep the authored module content intact.
                placeholders=Template(t).get_identifiers()
                if "content" not in placeholders or any(v not in ("content","module","category") for v in placeholders):raise ValueError("Template requires $content; allowed placeholders are $content, $module and $category")
                Template(t).substitute(content="",module="",category="")
            except (ValueError,KeyError) as exc:raise ValueError(str(exc)) from exc
            result["module_templates"].setdefault(module,{})[category]=t
    return result

def configuration(settings):
    try:return normalize(settings.get("art_direction") or {})
    except (ValueError,TypeError,AttributeError):return normalize({})

def styles(config):
    result={k:dict(v) for k,v in BUILTINS.items()}
    for row in config.get("styles",[]):result[row["id"]]=dict(row)
    for k in config.get("hidden_styles",[]):result.pop(k,None)
    return result

def resolve_style(settings,category,style_id=None):
    if category not in CATEGORIES:category="generic_icon"
    c=configuration(settings);module=active_module_id();available=styles(c)
    default_style=read("generation",{}).get("artstyle")
    if isinstance(default_style,dict):default_style=default_style.get(category,default_style.get("global"))
    selected=style_id or c["module_category_styles"].get(module,{}).get(category) or c["category_styles"].get(category) or c["module_styles"].get(module) or c["global_style"] or default_style
    if style_id and style_id not in available:raise ValueError("Unknown artstyle")
    return available.get(selected),c

def background_category(item):
    key=item.get("key","") if isinstance(item,dict) else str(item)
    category=item.get("category") if isinstance(item,dict) else key.split(":",1)[0]
    if key.startswith("scene-mode:trial"):return "dungeon_background"
    if key.startswith("scene-mode:championship"):return "raid_background"
    return {"campaign":"campaign_background","chapter":"campaign_background","raid":"raid_background","boss":"dungeon_background",
        "generic":"battle_background","reward":"battle_background","expedition":"battle_background","tower":"battle_background",
        "scene-mode":"battle_background","challenge":"battle_background","summon":"reusable_opponent","material":"material","token":"token",
        "currency":"currency","class":"class_icon","faction":"faction_icon","species":"faction_icon","group":"faction_icon","patron":"faction_icon","ability":"ability_icon","status":"status_icon",
        "component":"item","enchantment":"item","recipe":"item","socket":"item","item-set":"equipment",
        "dungeon":"dungeon_background","module-cover":"module_cover"}.get(category,"generic_icon" if category not in ("shop","talent-background","craft-station-background") else "battle_background")

def enemy_category(item):
    kind=item.get("kind") if isinstance(item,dict) else str(item)
    return "boss_portrait" if kind=="boss" else "reusable_opponent"

def compose_prompt(settings,category,content,override=None):
    """Return exact composed positive/negative prompts plus inspectable layers."""
    override=override or {}
    snapshot=settings.get("_art_direction_snapshot")
    if snapshot and snapshot.get("category")==category and not override:
        c=snapshot["config"];style=snapshot["style"];override=snapshot.get("overrides") or {}
    else:style,c=resolve_style(settings,category,override.get("style_id"))
    module=active_module_id()
    content=_text(content,16000)
    if style:
        content=_STYLE_PHRASES.sub("world-appropriate visual",content)
    template=c["module_templates"].get(module,{}).get(category)
    if template:content=Template(template).substitute(content=content,module=module,category=category)
    # Module's setting prefix/suffix must be preserved. Explicit override is an
    # advanced per-job action, not an ordinary artstyle change.
    module_content=image_prompt_text(content)
    parts=[]
    def add(label,value):
        if value:parts.append({"label":label,"text":str(value)})
    add("Prefix",c["prefix"]);add("Job prefix",_text(override.get("prefix")));add("Style prefix",(style or {}).get("prefix"))
    add("Module & subject",module_content)
    add("Artstyle",(style or {}).get("prompt"))
    if style:add("Render priority","Use the selected rendering medium for the entire image. Keep the module's era, anatomy, equipment, setting and composition unchanged.")
    add("Composition",c["composition"]);add("Style composition",(style or {}).get("composition"))
    add("Positive additions",c["positive_prompt"]);add("Job additions",_text(override.get("positive_prompt")))
    add("Style suffix",(style or {}).get("suffix"));add("Suffix",c["suffix"])
    add("Job suffix",_text(override.get("suffix")))
    prompt=" ".join(p["text"] for p in parts)
    if override.get("manual_prompt"):prompt=_text(override["manual_prompt"],16000);parts=[{"label":"Explicit manual override","text":prompt}]
    negative=" ".join(x for x in (c["negative_prompt"],(style or {}).get("negative_prompt"),_text(override.get("negative_prompt"))) if x)
    if len(prompt)>16000 or len(negative)>8000:raise ValueError("Composed prompt too long")
    return {"prompt":prompt,"negative_prompt":negative,"parts":parts,"style_id":(style or {}).get("id"),"category":category,"module_id":module}

def image_settings(settings,category,prompt=None,overrides=None):
    from . import flux
    style,c=resolve_style(settings,category,(overrides or {}).get("style_id"))
    # Preferences are snapped at enqueue time. Exclude unrelated styles/configs.
    module=active_module_id()
    explicit=bool((overrides or {}).get("style_id") or c["module_category_styles"].get(module,{}).get(category) or c["category_styles"].get(category) or c["module_styles"].get(module) or c["global_style"])
    snapshot={**{k:c[k] for k in _TEXT_FIELDS},"module_templates":{module:{category:c["module_templates"].get(module,{}).get(category)}}}
    request={k:_text(v,16000 if k=="manual_prompt" else 4000) for k,v in (overrides or {}).items() if k in ("manual_prompt","positive_prompt","negative_prompt","prefix","suffix") and v}
    values=copy.deepcopy(settings)
    values["_art_direction_snapshot"]={"category":category,"style":style,"config":snapshot,"explicit_style":explicit,"overrides":request}
    flux_overrides=dict(overrides or {})
    if style and style.get("workflow_profile"):
        category_flux=values.get("flux_config",{}).get("categories",{}).get(category) or {}
        if not (flux_overrides.get("portrait_profile") or category_flux.get("portrait_profile")):
            flux_overrides["portrait_profile"]=style["workflow_profile"]
    resolved=flux.image_settings(values,category,(style or {}).get("id"),overrides=flux_overrides)
    resolved["_art_direction_snapshot"]=values["_art_direction_snapshot"]
    if prompt is not None:
        composition=compose_prompt(resolved,category,prompt)
        if composition["negative_prompt"]:resolved["negative_prompt"]=" ".join(x for x in (resolved.get("negative_prompt"),composition["negative_prompt"]) if x)
    return resolved

def settings_signature(s):
    """Fingerprint only effective image settings (never network credentials)."""
    fields=("comfy_mode","portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance",
        "sampler","scheduler","cfg","flux_guidance","denoise","model_precision","text_encoder_precision",
        "lora","lora_strength","_loras","_artstyle","output_format","jpeg_quality","image_compression","seed_mode","batch_size",
        "negative_prompt","seed","_art_direction_snapshot")
    art=s.get("_art_direction_snapshot",{})
    data={k:copy.deepcopy(s[k]) for k in fields if k in s and k!="_art_direction_snapshot"}
    if data.get("seed_mode")!="fixed":data.pop("seed",None)
    if isinstance(data.get("_loras"),list):
        data["_loras"]=[{k:v for k,v in lora.items() if k in ("model","model_strength","clip_strength","trigger_words","model_family")} for lora in data["_loras"] if isinstance(lora,dict)]
    if art:
        config=art.get("config",{});category=art.get("category")
        data["art"]={"category":category,"style":{k:v for k,v in (art.get("style") or {}).items() if k not in ("name","favorite","builtin")},"settings":{k:config.get(k) for k in _TEXT_FIELDS},
                     "template":config.get("module_templates",{}).get(active_module_id(),{}).get(category),"overrides":art.get("overrides",{})}
    profile=s.get("portrait_profile","flux_fp8")
    overrides=s.get("workflow_overrides",{}).get(profile,{})
    # File content SHA detects a replacement workflow with the same filename.
    try:
        from .comfy import load_profiles
        from .config import WORKFLOWS
        spec=load_profiles().get(profile,{})
        root=module_path() if spec.get("module_file") and not overrides.get("file") else WORKFLOWS
        path=(root/(overrides.get("file") or spec.get("file",""))).resolve()
        file_sha=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_relative_to(root.resolve()) and path.is_file() and path.stat().st_size<=2*1024*1024 else None
    except Exception:file_sha=None
    data["workflow"]={"overrides":overrides,"sha":file_sha};data["module"]=active_module_id()
    encoded=json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str,allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()

def _response(a):
    config=configuration(a.settings)
    return {"config":config,"styles":list(styles(config).values()),"defaults":{"styles":list(BUILTINS.values())},
        "categories":list(CATEGORIES),"module_id":a.module_id,"module_default":read("generation",{}).get("artstyle"),
        "effective_styles":{category:(resolve_style(a.settings,category)[0] or {}).get("id") for category in CATEGORIES},
        "priority":"job override > profile module/category > profile category > profile module > profile global > module default",
        "placeholders":["$content","$module","$category"]}

@router.get("")
def get_config(a:Account=Depends(account)):
    return _response(a)

@router.put("/settings")
def save_config(config:dict,db=Depends(get_db),a:Account=Depends(account)):
    try:config=normalize(config)
    except (ValueError,TypeError,AttributeError) as e:raise HTTPException(422,str(e)[:800])
    with gear_lock:
        db.refresh(a);a.settings={**pin_visible_variants(db,a),"art_direction":config};db.commit()
    return _response(a)

class Preview(BaseModel):
    category:str
    content:str=Field(max_length=16000)
    style_id:str|None=None
    overrides:dict=Field(default_factory=dict)

@router.post("/preview")
def preview(p:Preview,a:Account=Depends(account)):
    if p.category not in CATEGORIES:raise HTTPException(422,"Unknown asset category")
    try:
        overrides={**p.overrides,**({"style_id":p.style_id} if p.style_id else {})}
        snap=image_settings(a.settings,p.category,overrides=overrides)
        result=compose_prompt(snap,p.category,p.content)
        from .flux import image_graph
        graph_settings=dict(snap)
        negatives=" ".join(dict.fromkeys(x for x in (snap.get("negative_prompt"),result["negative_prompt"]) if x))
        if negatives:graph_settings["negative_prompt"]=negatives
        try:
            _,profile,_,_=image_graph(graph_settings,result["prompt"],int(overrides.get("seed",1)),composed=True)
            actual=profile.get("_effective",{})
            if actual.get("prompt")!=result["prompt"]:
                result["parts"].append({"label":"LoRA trigger words","text":actual.get("prompt","")[len(result["prompt"]):].lstrip(", ")})
                result["prompt"]=actual.get("prompt",result["prompt"])
            result["negative_prompt"]=actual.get("negative_prompt",result["negative_prompt"])
            result["warnings"]=[]
        except ValueError as exc:result["warnings"]=[str(exc)]
        return result
    except ValueError as e:raise HTTPException(422,str(e))

def has_variant_preferences(settings):
    """Old unconfigured profiles continue seeing their legacy shared library."""
    snap=settings.get("_art_direction_snapshot",{})
    config=snap.get("config",{})
    return bool(snap.get("explicit_style") or snap.get("overrides") or any(config.get(k) for k in _TEXT_FIELDS) or
        config.get("module_templates",{}).get(active_module_id(),{}).get(snap.get("category")) or
        settings.get("flux_config") or settings.get("lora_config") or settings.get("_loras") or settings.get("_art_variant_configured"))

def portable_art_settings(s):
    out={}
    if "art_direction" in s:
        out["art_direction"]=normalize(s["art_direction"])
    sizes=s.get("asset_queue_sizes")
    if isinstance(sizes,dict) and sizes.get("width") in (512,768,1024) and sizes.get("icon_size") in (128,256,384):
        out["asset_queue_sizes"]={"width":sizes["width"],"icon_size":sizes["icon_size"]}
    if isinstance(s.get("asset_variants"),dict):
        from .shared_assets import is_shared_id
        choices={}
        for namespace,mapping in s["asset_variants"].items():
            if namespace not in ("background","enemy") or not isinstance(mapping,dict):continue
            choices[namespace]={k:v for k,v in list(mapping.items())[:6000] if isinstance(k,str) and 0<len(k)<=300 and is_shared_id(v)}
        out["asset_variants"]=choices
    return out

def signature_for(s):
    return settings_signature(s) if has_variant_preferences(s) else None

def generation_prompt(settings,category,content):
    composed=compose_prompt(settings,category,content)
    if composed["negative_prompt"]:settings["negative_prompt"]=" ".join(dict.fromkeys(x for x in (settings.get("negative_prompt"),composed["negative_prompt"]) if x))
    return composed

def remember_variant(data,metadata=None):
    """Preserve old private media and metadata across queue row replacement."""
    record=data.get("image")
    rows=[dict(v) for v in data.get("variants",[]) if isinstance(v,dict) and v.get("id")]
    if record:
        from .shared_assets import is_shared_id
        # Shared images are immutable and listed in module index; private ones
        # need a per-account history entry.
        if not is_shared_id(record) and not any(v["id"]==record for v in rows):
            g=data.get("generation",{})
            rows.append({"id":record,"manual":bool(data.get("manual")),"prompt":data.get("prompt"),"seed":data.get("seed"),
                "width":g.get("width"),"height":g.get("height"),"created":g.get("updated",time.time()),"mode":g.get("mode"),
                **{k:v for k,v in g.get("metadata",{}).items() if k in ("prompt","seed","style_id","artstyle","profile","workflow_sha256","graph_sha256","category")}})
    return rows[-200:]

def _asset_api(namespace):
    from . import mission_backgrounds,enemy_portraits
    if namespace=="background":return mission_backgrounds
    if namespace=="enemy":return enemy_portraits
    raise HTTPException(422,"Unknown asset namespace")

@router.get("/variants")
def variant_list(namespace:str,key:str=Query(max_length=300),db=Depends(get_db),a:Account=Depends(account)):
    from .shared_assets import shared_variants
    api=_asset_api(namespace)
    item=api.catalog(db,a).get(key)
    if not item:raise HTTPException(404,"Unknown asset")
    row=api._cache(db,a.id).get(key)
    variants=shared_variants(namespace,key,a.module_id)
    if row:
        variants.extend(v for v in remember_variant(row.data) if (m:=db.get(Media,v["id"])) and m.owner==a.id)
    dedup={v["id"]:v for v in variants}
    selected=(api.background_map(db,a).get(key) if namespace=="background" else item.get("existing") or api._images(db,a.id,api._cache(db,a.id)).get(key))
    return {"variants":sorted(dedup.values(),key=lambda v:v.get("created") or 0,reverse=True),"selected":selected}

class SelectVariant(BaseModel):
    namespace:str
    key:str=Field(max_length=300)
    id:str=Field(max_length=64)
    replace_manual:bool=False

@router.put("/variant")
def select_variant(request:SelectVariant,db=Depends(get_db),a:Account=Depends(account)):
    from .shared_assets import is_shared_id
    api=_asset_api(request.namespace)
    with gear_lock:
        item=api.catalog(db,a).get(request.key)
        if not item:raise HTTPException(404,"Unknown asset")
        row=api._cache(db,a.id).get(request.key)
        if row and row.data.get("generation",{}).get("status") in ("queued","running","paused"):
            raise HTTPException(409,"Finish or cancel the queued job before changing variant")
        if row and row.data.get("manual") and row.data.get("image")!=request.id and not request.replace_manual:
            raise HTTPException(409,"Explicit confirmation required to replace uploaded art")
        candidates=variant_list(request.namespace,request.key,db,a)["variants"]
        selected=next((v for v in candidates if v["id"]==request.id),None)
        if not selected:raise HTTPException(404,"Unknown or inaccessible variant")
        data={**item,"module_id":a.module_id,"image":request.id,"manual":bool(selected.get("manual")),
              "variants":remember_variant(row.data) if row else [],"shared":is_shared_id(request.id),
              "generation":{"status":"complete","step":"selected variant","mode":selected.get("mode"),"width":selected.get("width"),"height":selected.get("height")}}
        if request.namespace=="enemy":
            data["spec"]={k:v for k,v in item.items() if k!="existing"}
        if row:
            data["lore"]=row.data.get("lore",{});row.data=data
        else:db.add(Entry(owner=a.id,kind=api.KIND,name=request.key,data=data))
        if request.namespace=="enemy" and item.get("kind")=="custom":
            from .db import Character
            c=db.get(Character,item["character_id"])
            if c and c.owner==a.id:c.portrait=request.id
        db.commit()
    return variant_list(request.namespace,request.key,db,a)

class QueueControl(BaseModel):
    namespace:str
    action:str

@router.post("/queue-control")
def queue_control(request:QueueControl,db=Depends(get_db),a:Account=Depends(account)):
    api=None if request.namespace=="private" else _asset_api(request.namespace)
    states={"pause":("queued","paused"),"resume":("paused","queued"),"cancel":(None,"cancelled")}
    if request.action not in states:raise HTTPException(422,"Unknown queue action")
    source,target=states[request.action]
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        changed=0
        for row in (api._cache(db,a.id).values() if api else []):
            g=row.data.get("generation",{})
            if (source is not None and g.get("status")==source) or (source is None and g.get("status") in ("queued","paused")):
                row.data={**row.data,"generation":{**g,"status":target,"step":"waiting" if target=="queued" else target,"updated":time.time()}}
                changed+=1
        for plan in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==PLAN_KIND,Entry.name==request.namespace)):
            data=copy.deepcopy(plan.data)
            if data.get("status") in ("dispatching","running","paused"):
                if request.namespace=="private":
                    from . import private_art
                    callback=getattr(private_art,"private_control",None)
                    if callback:changed+=int(callback(db,a,plan.id,request.action) or 0)
                if request.action=="pause":data["status"]="paused"
                elif request.action=="resume" and data["status"]=="paused":data["status"]="dispatching"
                elif request.action=="cancel":data["status"]="cancelled";data["cancelled_remaining"]=len(data.get("remaining",[]));data["remaining"]=[]
                plan.data=data
        db.commit()
    # Do not interrupt a shared Comfy server or another profile's current job.
    return {"changed":changed,"action":request.action,"namespace":request.namespace,"running_finishes":True}

class Estimate(BaseModel):
    namespace:str
    keys:list[str]|None=Field(default=None,max_length=10000)
    regenerate:bool=False
    replace_manual:bool=False
    include_missing:bool=True
    shared_only:bool=False
    master_scope:bool=False

@router.post("/estimate")
def estimate(request:Estimate,db=Depends(get_db),a:Account=Depends(account)):
    if request.namespace=="private":
        from .private_art import private_targets
        targets=private_targets(db,a,include_missing=request.include_missing,replace_manual=request.replace_manual)
        all_targets=private_targets(db,a,include_missing=request.include_missing,replace_manual=True) if not request.replace_manual else targets
        return {"count":len(targets),"missing":0,"manual_skipped":len(all_targets)-len(targets),"estimated_seconds":None,"estimated_bytes":None,"sample_count":0,"size_sample_count":0,"max_pending":5}
    api=_asset_api(request.namespace)
    status=api._status(db,a);selected=set(request.keys or []) if request.keys is not None else None
    if selected is not None and selected-{item["key"] for item in status["items"]}:raise HTTPException(404,"Unknown asset in selection")
    count=manual_skipped=missing=0
    for item in status["items"]:
        if selected is not None and item["key"] not in selected:continue
        if request.shared_only and not item.get("share_on_generate"):continue
        if request.master_scope and request.namespace=="enemy" and item.get("kind")=="custom":continue
        if not request.include_missing and not item.get("image"):continue
        if not (item.get("image") or item.get("bundled_url")):missing+=1
        if item.get("manual") and not request.replace_manual:manual_skipped+=1;continue
        if not request.master_scope and item.get("status") in ("queued","running","paused"):continue
        if request.regenerate or not (item.get("image") or item.get("bundled_url")):count+=1
    timings=[item["seconds"] for item in status["items"] if isinstance(item.get("seconds"),(int,float)) and item.get("seconds")>=0 and item.get("mode")==a.settings.get("comfy_mode") and item.get("status")=="complete"]
    sizes=[]
    sizes=[item["bytes"] for item in status["items"] if isinstance(item.get("bytes"),(float,int)) and item.get("bytes")>0 and item.get("mode")==a.settings.get("comfy_mode")]
    from statistics import median
    return {"count":count,"missing":missing,"manual_skipped":manual_skipped,
            "estimated_seconds":round(median(timings)*count) if timings else None,"estimated_bytes":round(median(sizes)*count) if sizes else None,
            "sample_count":len(timings),"size_sample_count":len(sizes),"max_pending":status["max_pending"]}

def pin_visible_variants(db,a):
    """Changing style/model must never hide or overwrite already visible images."""
    from .shared_assets import visible_shared
    result=dict(a.settings);choices=copy.deepcopy(result.get("asset_variants") or {})
    for namespace,kind in (("background","mission_background"),("enemy","enemy_portrait")):
        current=visible_shared(db,a,kind,namespace)
        old=choices.setdefault(namespace,{})
        for key,row in current.items():old[key]=row["id"]
    result["asset_variants"]=choices
    return result

PLAN_KIND="art_generation_plan"
class MasterPlan(BaseModel):
    include_missing:bool=False
    include_backgrounds:bool=True
    include_enemies:bool=True
    include_private:bool=True
    replace_manual:bool=False

def _latest_plan(db,owner,namespace):
    return db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==PLAN_KIND,Entry.name==namespace).order_by(Entry.created.desc(),Entry.id.desc()).limit(1))

def _plan_progress(db,plan):
    data=plan.data
    counts={k:0 for k in ("queued","running","paused","complete","failed","cancelled","skipped")}
    if plan.name=="private":
        for job in db.scalars(select(Job).where(Job.owner==plan.owner,Job.payload["private_art_plan"].as_string()==plan.id)):
            status="skipped" if job.status=="cancelled" or (job.status=="complete" and not job.result.get("applied")) else job.status
            if status in counts:counts[status]+=1
    else:
        api=_asset_api(plan.name)
        for row in api._cache(db,plan.owner).values():
            g=row.data.get("generation",{})
            if g.get("batch_id")==plan.id and g.get("status") in counts:counts[g["status"]]+=1
    return {**counts,"id":plan.id,"total":data.get("total",0),"dispatched":data.get("dispatched",0),
        "remaining":len(data.get("remaining",[])),"skipped":data.get("skipped",0)+counts.get("skipped",0),"cancelled_remaining":data.get("cancelled_remaining",0),
        "status":data.get("status","complete"),"error":data.get("error"),"created":plan.created}

@router.get("/regenerate-all")
def get_master_plan(db=Depends(get_db),a:Account=Depends(account)):
    plans={}
    for namespace in ("background","enemy","private"):
        plan=_latest_plan(db,a.id,namespace)
        if plan:plans[namespace]=_plan_progress(db,plan)
    return {"plans":plans,"active":any(p["status"] in ("dispatching","running","paused") for p in plans.values())}

@router.post("/regenerate-all")
def start_master_plan(request:MasterPlan,db=Depends(get_db),a:Account=Depends(account)):
    if not request.include_backgrounds and not request.include_enemies and not request.include_private:raise HTTPException(422,"Select at least one asset family")
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        db.refresh(a)
        for namespace,include in (("background",request.include_backgrounds),("enemy",request.include_enemies),("private",request.include_private)):
            if not include:continue
            previous=_latest_plan(db,a.id,namespace)
            if previous and previous.data.get("status") in ("dispatching","running","paused"):raise HTTPException(409,"Finish or cancel the existing regeneration plan first")
        for namespace,include in (("background",request.include_backgrounds),("enemy",request.include_enemies),("private",request.include_private)):
            if not include:continue
            if namespace=="private":
                from .private_art import private_targets
                keys=private_targets(db,a,include_missing=request.include_missing,replace_manual=request.replace_manual)
            else:
                api=_asset_api(namespace);items=api._status(db,a)["items"]
                keys=[i["key"] for i in items if not (namespace=="enemy" and i.get("kind")=="custom") and (request.include_missing or i.get("image")) and (request.replace_manual or not i.get("manual"))]
            # Snapshotted settings, including module defaults, are used throughout
            # this persistent plan even if the account later changes selection.
            data={"status":"dispatching" if keys else "complete","total":len(keys),"remaining":keys,
                  "dispatched":0,"dispatched_targets":[],"skipped":0,"replace_manual":request.replace_manual,"settings":copy.deepcopy(a.settings),"content_pack":copy.deepcopy(current_pack())}
            db.add(Entry(owner=a.id,kind=PLAN_KIND,name=namespace,data=data))
        db.commit()
    return get_master_plan(db,a)

def fill_plan(namespace,session_factory=None):
    """Refill a limited number of normal queue jobs; restart-safe and serial.

    Existing jobs are allowed to finish before the plan revisits their key.
    No unbounded submission: the shared worker invokes this before a claim.
    """
    from .jobs import queue_lock
    from .db import Session
    from .content import module_scope
    from .module_registry import valid_module
    api=_asset_api(namespace)
    with queue_lock,gear_lock,(session_factory or Session)() as db:
        plans=list(db.scalars(select(Entry).where(Entry.kind==PLAN_KIND,Entry.name==namespace,Entry.data["status"].as_string().in_(("dispatching","running"))).order_by(Entry.created,Entry.id)))
        for plan in plans:
            a=db.get(Account,plan.owner)
            if not a or not valid_module(a.module_id):continue
            data=copy.deepcopy(plan.data);remaining=data.get("remaining",[])
            rows=api._cache(db,a.id)
            pending={key for key,row in rows.items() if row.data.get("generation",{}).get("status") in ("queued","running","paused")}
            tagged=[row.data.get("generation",{}).get("status") for row in rows.values() if row.data.get("generation",{}).get("batch_id")==plan.id]
            if not remaining:
                if not any(x in ("queued","running","paused") for x in tagged):
                    plan.data={**data,"status":"complete"};db.commit()
                elif data["status"]!="running":plan.data={**data,"status":"running"};db.commit()
                continue
            # A modest refill maintains recruitment priority and avoids creating
            # thousands of persistent jobs with full graph snapshots at once.
            from .flux import queue_limit
            active=sum(t in ("queued","running","paused") for t in tagged)
            if active>8:continue
            capacity=max(0,min(24-active,min(api.MAX_PENDING,queue_limit(data["settings"]))-len(pending)))
            if capacity==0:continue
            available=[]
            for key in remaining:
                if key not in pending:available.append(key)
                if len(available)>=capacity:break
            if not available:continue
            try:
                with module_scope(a.module_id,data.get("content_pack")):
                    current=api.catalog(db,a)
                    valid=[k for k in available if k in current]
                    settings=data["settings"]
                    args={"keys":valid,"regenerate":True,"replace_manual":bool(data.get("replace_manual"))}
                    if namespace=="background":
                        sizes=settings.get("asset_queue_sizes",{})
                        args.update(width=sizes.get("width",768),icon_size=sizes.get("icon_size",256))
                    if valid:
                        result=api.queue_impl(api.QueueOptions(**args),db,a,plan_settings=settings,batch_id=plan.id,summary=True)
                        added_keys=set(result["added_keys"])
                        blocked_keys=set(result.get("blocked_keys",[]))
                    else:added_keys=set();blocked_keys=set()
            except Exception as exc:
                db.rollback()
                plan=db.get(Entry,plan.id)
                if plan:plan.data={**data,"status":"paused","error":str(exc)[:800]};db.commit()
                continue
            handled=set(available)-blocked_keys
            data["remaining"]=[k for k in remaining if k not in handled]
            data["dispatched"]+=len(added_keys)
            data["skipped"]+=len(handled-added_keys)
            data["status"]="dispatching" if data["remaining"] else "running"
            plan.data=data;db.commit()
            return

def fill_private_plan():
    """Private portraits, gear and avatars join the same serial worker."""
    from .jobs import queue_lock
    from .db import Session
    from .content import module_scope
    from .module_registry import valid_module
    from .private_art import queue_private_target,private_target_status
    with queue_lock,gear_lock,Session() as db:
        plans=list(db.scalars(select(Entry).where(Entry.kind==PLAN_KIND,Entry.name=="private",Entry.data["status"].as_string().in_(("dispatching","running"))).order_by(Entry.created,Entry.id)))
        for plan in plans:
            a=db.get(Account,plan.owner)
            if not a or not valid_module(a.module_id):continue
            data=copy.deepcopy(plan.data);remaining=data.get("remaining",[])
            try:
                with module_scope(a.module_id,data.get("content_pack")):
                    from sqlalchemy import func
                    active=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.payload["private_art_plan"].as_string()==plan.id,Job.status.in_(("queued","running","paused")))) or 0
                    if not remaining:
                        if not active:plan.data={**data,"status":"complete"};db.commit()
                        continue
                    if active>=5:continue
                    # Only one private target is dispatched per worker pass.
                    for target in remaining:
                        status=queue_private_target(db,a,target,data["settings"],plan.id)
                        if status=="busy":continue
                        data["remaining"].remove(target)
                        if status=="queued":
                            data["dispatched"]+=1;data["dispatched_targets"].append(target)
                        else:data["skipped"]+=1
                        data["status"]="dispatching" if data["remaining"] else "running"
                        plan.data=data;db.commit();return
            except Exception as exc:
                db.rollback();plan=db.get(Entry,plan.id)
                if plan:plan.data={**data,"status":"paused","error":str(exc)[:800]};db.commit()

def portable_variant_history(data,media_ids):
    """Keep local variant history on profile export/import without remote IDs."""
    result=[]
    for row in data.get("variants",[])[:200] if isinstance(data.get("variants"),list) else []:
        if not isinstance(row,dict) or not isinstance(row.get("id"),str) or row["id"] not in media_ids:continue
        cleaned={"id":row["id"],"manual":bool(row.get("manual"))}
        for key in ("prompt","style_id","artstyle","profile","workflow_sha256","graph_sha256","category","mode"):
            if isinstance(row.get(key),str):cleaned[key]=row[key][:16000 if key=="prompt" else 400]
        for key in ("seed","width","height","created"):
            if isinstance(row.get(key),(int,float)) and 0<=row[key]<2**64:cleaned[key]=row[key]
        result.append(cleaned)
    return result

def cancel_master_namespace(db,a,namespace):
    for plan in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==PLAN_KIND,Entry.name==namespace)):
        data=plan.data
        if data.get("status") in ("dispatching","running","paused"):
            plan.data={**data,"status":"cancelled","cancelled_remaining":len(data.get("remaining",[])),"remaining":[]}
