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
    "battle_background","dungeon_background","raid_background","module_cover","profile_picture","generic_icon","vehicle_portrait","nemesis_portrait","crisis_background","building_background")
# Style descriptions intentionally contain only visual media instructions, never world lore.
_STYLE_ROWS=(
("photorealistic","Photorealistic","Photorealistic image, true-to-life material surfaces, realistic optics and natural textures."),
("wildlife-photography","Wildlife Photography","Naturalistic wildlife photography, true-to-life colors, fine organic detail, atmospheric natural light, documentary optics."),
("cinematic-nature-photography","Cinematic Nature Photography","Cinematic nature photography, atmospheric environmental light, natural depth of field and filmic tonal contrast."),
("naturalistic-illustration","Naturalistic Illustration","Naturalistic field-guide illustration, precise biological structures, subtle textured color, clean legibility."),
("documentary-photography","Documentary Photography","Documentary photography, observational framing, honest texture, balanced ambient light."),
("wildlife-comic","Wildlife Comic Illustration","Wildlife comic illustration, naturalistic silhouettes, crisp ink and rich but believable colors."),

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
_STYLE_ROWS += (
("color-microscopy","Color Microscopy","Scientific-inspired color microscopy art, detailed translucent textures, luminous contours and subtle optic depth."),
("fluorescence-microscopy","Fluorescence Microscopy","Vivid layered fluorescent accents on dark, optical glow and clear structures."),
("electron-microscopy-art","Electron Microscopy Inspired","Stylized grayscale textured relief, fine surface contrast and monochrome depth."),
("scientific-3d","Scientific 3D Visualization","Scientific-inspired dimensional rendering with detailed translucent surfaces and sophisticated shading."),
("darkfield-microscopy","Darkfield Microscopy","Luminous outlines over deep black, strong silhouette and scattered optical glints."),
("photorealistic-macro","Photorealistic Macro","Macro optics and naturalistic texture, narrow depth of field without distorting shape."),
("cinematic-microscopic","Cinematic Microscopic Art","Cinematic optical lighting, atmospheric depth, subtle chromatic highlights."),
("biological-illustration","Biological Illustration","Clean detailed biological-inspired illustration, accurate authored silhouette, polished color."),
("abstract-bioluminescence","Abstract Bioluminescent Art","Abstract iridescent glow with dark field, layered luminous hues, clear readable shape."),
)
_STYLE_ROWS += (
("cinematic-gothic-western","Cinematic Gothic Western","Desaturated cinematic Western still, muted sepia, atmospheric dust and mist, refined chiaroscuro and eerie lantern light, subtle vintage film texture."),
("vintage-western-photo","Vintage Western Photography","Vintage Western-era photographic aesthetic, soft tonal range, authentic period optics, faded sepia and fine analog grain."),
("gothic-oil-painting","Gothic Oil Painting","Rich gothic oil brushwork, layered dark pigment, fine highlighted surfaces and restrained atmospheric contrast."),
("dark-western-comic","Dark Western Comic","Handcrafted dark Western comic illustration, crisp ink contours, rich shadow masses and restrained earthy colors."),
("cinematic-photorealism","Cinematic Photorealism","Realistic cinematic optics, natural material detail, graded lighting and atmospheric depth."),
("antique-photo-portrait","Antique Photographic Portrait","Antique photographic print, warm monochrome, delicate silver grain, honest optical contrast and subtle edge falloff."),
("stylized-horror-art","Stylized Horror Illustration","Stylized eerie atmospheric illustration, controlled chiaroscuro and readable silhouette, non-graphic uncanny shapes."),
("pulp-western-art","Pulp Western Illustration","Vintage pulp illustration, bold shapes, textured hand-painted pigments, readable contours and earthy tonal palette."),
)
# Surreal media presets are optional, not new global defaults.
_STYLE_ROWS += (
("cinematic-surrealism","Cinematic Surrealism","Cinematic surrealism, soft uncanny optical depth, expressive midnight blue and silver tonal grading, luminous dreamlike atmospheric lighting."),
("dreamlike-photography","Dreamlike Photography","Dreamlike photography, soft optical halation, subtly uncanny exposure and gentle depth of field."),
("surrealist-oil-painting","Surrealist Oil Painting","Surrealist oil painting, precise surfaces, luminous glazes, subtle brushwork and impossible light."),
("liminal-space-photography","Liminal Space Photography","Liminal-space photography, reflective stillness, quiet perspective, softly uncanny light and photographic detail."),
("abstract-dream-illustration","Abstract Dream Illustration","Abstract dream illustration, refined expressive shapes, delicate linework and luminous color."),
("gothic-surrealism","Gothic Surrealism","Gothic surreal art, restrained contrast, intricate dark material textures and subtle silver highlights."),
("nostalgic-analog-photography","Nostalgic Analog Photography","Nostalgic analog photography, soft faded color, gentle silver grain and tender atmospheric halation."),
("watercolor-reverie","Watercolor Reverie","Traditional dreamlike watercolor, translucent washes, delicate pigment granulation and flowing edges."),
("experimental-collage","Experimental Collage","Experimental collage, tactile layered paper textures, optical overlaps and carefully composed contrasts."),
("ethereal-digital-painting","Ethereal Digital Painting","Ethereal digital painting, delicately luminous pigment-like transitions, finely detailed soft-edged forms."),
("dreamlike-3d-render","Dreamlike 3D Render","Dreamlike three-dimensional art, polished surreal material shaders, atmospheric depth and sculptural lighting."),
)
# Period media presets do not change global or existing world defaults.
_STYLE_ROWS += (
("classic-espionage-cinema","Classic Espionage Cinema","Classic 1960s–1970s international thriller cinema aesthetic, subtle analog film grain, elegant warm film lighting, gently desaturated shadows, restrained retro color grading."),
("1960s-technicolor-inspired","1960s Technicolor Inspired","Rich period color-film inspired palette, warm saturated highlights, layered color and vintage optical rendering."),
("1970s-thriller-photography","1970s Thriller Photography","1970s analog thriller still photography, textured grain, subdued warm shadows, atmospheric period optical depth."),
("vintage-intelligence-dossier","Vintage Intelligence Dossier","Archival mid-century portrait aesthetic, matte paper tonality, subtle silver grain, refined restrained contrast, clean framing."),
("retro-editorial-photography","Retro Editorial Photography","Mid-century editorial photography, refined studio tonality, soft directional period lighting and warm muted pigment."),
("classic-cinema-portrait","Classic Cinema Portrait","Classic cinema portrait rendering, soft directional light, delicate film grain, warm natural skin tones, cinematic composition."),
("noir-espionage","Noir Espionage","Restrained film-noir rendering, deep shadow and silver highlights, understated analog texture and atmospheric contrast."),
("retro-pulp-illustration","Retro Pulp Illustration","Mid-century pulp illustration, confident brushwork and simplified dramatic forms, textured ink and rich period pigment."),
("mid-century-poster-art","Mid-Century Poster Art","Original mid-century graphic poster style, clean geometric shapes, tactile printed pigments, harmonized restrained colors, no lettering."),
)
# Office satire media presets are optional, not new global defaults.
_STYLE_ROWS += (
("cinematic-bureaucratic-fantasy","Cinematic Bureaucratic Fantasy","Cinematic supernatural office fantasy, refined warm amber lighting and deep burgundy shadows, antique ivory and brass tonal palette, sophisticated atmospheric contrast."),
("gothic-office-photography","Gothic Office Photography","Gothic-inspired photographic styling, subdued optics, warm practical-light glow, rich dark texture and quiet atmosphere."),
("surreal-administrative-painting","Surreal Administrative Painting","Surreal administrative fine-art painting, precise ornamental surfaces, softly luminous pigments, carefully composed impossible perspective."),
("dark-comedy-illustration","Dark Comedy Illustration","Atmospheric dark-comedy illustration, expressive graphic shapes, rich subdued pigments, clean readable silhouettes and subtle visual wit."),
("victorian-supernatural-bureaucracy","Victorian Supernatural Bureaucracy","Victorian-inspired illustrated aesthetic, intricate antique material detail, fine warm pigment, brass and muted parchment tone."),
("celestial-renaissance-painting","Celestial Renaissance Painting","Renaissance-inspired oil painting technique, luminous glazed colors, refined chiaroscuro, layered brushwork and subtle warm tonal composition."),
("infernal-corporate-portrait","Infernal Corporate Portrait","Elegant corporate-portrait optical styling, dramatic warm side lighting, restrained deep red and charcoal grading, sophisticated studio composition."),
("retro-office-fantasy","Retro Office Fantasy","Retro office illustration, muted analogue color palette, retro photographic grain or tactile pigment, balanced geometric composition."),
("satirical-comic-illustration","Satirical Comic Illustration","Original satirical comic illustration, confident ink outlines, expressive proportions, sophisticated warm color blocks, no lettering or speech bubbles."),
)
# Classical-antiquity-specific media presets keep actual depicted era separate.
_STYLE_ROWS += (
("renaissance-inspired-oil-painting","Renaissance-Inspired Classical Oil Painting","Richly layered traditional oil pigments, visible brushwork, Renaissance-inspired balanced composition of classical antiquity, warm natural earth tones, subtle chiaroscuro, expressive faces, calm contemplative atmosphere, entirely original composition."),
("classical-academic-painting","Classical Academic Painting","Classical academic fine-art painting, meticulous draftsmanship, naturalistic form, balanced warm pigments, original graceful composition."),
("renaissance-fresco-inspired","Renaissance Fresco Inspired","Matte fresco-like pigments, mineral texture, proportioned balanced shapes, subdued warm classical palette, original composition."),
("ancient-greek-vase-painting","Ancient Greek Vase Painting","Ancient Greek pottery-inspired decorative red and black figure technique, terracotta pigment, clear stylized silhouettes and rhythmic original ornament."),
("classical-marble-sculpture","Classical Marble Sculpture","Original classical marble sculptural appearance, softly lit ivory stone, subtle chisel texture, graceful volume and restrained composition."),
("charcoal-portrait","Charcoal Portrait","Fine original charcoal drawing, soft smoky tonal gradients, expressive strokes and visible paper grain."),
("antique-engraving","Antique Engraving","Original antique copperplate-inspired engraving, rich crosshatching, fine restrained linework, warm paper tones, no printed lettering."),
("historical-digital-illustration","Historical Digital Illustration","Refined historical digital illustration, nuanced naturalistic detail, warm grounded tones and readable elegant shapes."),
("cinematic-antiquity","Cinematic Antiquity","Cinematic antiquity rendering, natural golden-hour light, subtle atmospheric contrast and realistic original classical composition."),
)
# Original staged 1940s photographs, not real archival documents.
_STYLE_ROWS += (
("1940s-colorized-historical-photography","1940s Colorized Historical Photography","Original staged period-inspired colorized photography, realistic individual facial features and natural proportions, lightly desaturated earthy colors, subtle analog film grain, natural ambient daylight, restrained documentary composition, authentic material texture; fictional reenactment rather than genuine archive photography."),
)
# Original interwar expedition and museum media; era belongs to subject prompts.
_STYLE_ROWS += (
("1930s-pulp-adventure-cinematography","1930s Pulp Adventure Cinematography","Original 1930s-inspired historical adventure cinematography, warm richly layered earth tones, subtle analog film grain, realistic textured materials and faces, dramatic yet natural sunlight or lamplight, adventurous atmospheric composition, restrained romanticized film still aesthetic."),
("interwar-expedition-photography","Interwar Expedition Photography","Original staged period-inspired expedition photography, subdued natural colors, tactile canvas and leather texture, subtle film grain, human-scale documentary framing."),
("vintage-adventure-oil-painting","Vintage Adventure Oil Painting","Original layered oil pigments, bold warm earth colors, naturalistic adventure lighting, visible brushwork, evocative classical composition."),
("art-deco-travel-illustration","Art Deco Travel Illustration","Original interwar travel-inspired geometric illustration, strong clean silhouettes, harmonious muted turquoise and amber, elegant graphic composition, no lettering."),
("museum-catalog-photography","Museum Catalog Photography","Original neutral museum collection photography aesthetic, soft even lighting, realistic material patina, readable shapes and subtle textures, uncluttered composition."),
("archival-sepia-study","Archival Sepia Study","Original staged archival-inspired sepia tonal study, warm soft monochrome, vintage photographic texture, restrained composition, not a genuine historical document."),
("expedition-watercolor","Expedition Watercolor","Original watercolor field-study aesthetic, expressive washes, restrained earth and turquoise pigments, visible paper grain and clear natural shapes."),
("antique-natural-history-engraving","Antique Natural History Engraving","Original fine engraving-like linework, tactile warm paper, precise crosshatching and restrained detail, no lettering."),
("supernatural-pulp-illustration","Supernatural Pulp Illustration","Original historical adventure illustration with expressive inking, warm amber shadows and restrained uncanny color accents, distinct complete silhouettes."),
)
# Original retro television media; actual existence form takes precedence.
_STYLE_ROWS += (
("analog-broadcast-80s","1980s Analog Broadcast","Original 1980s analog television aesthetic. Use the actual medium specified by the subject and setting, gently restrained analog color or painted color texture as appropriate."),
("traditional-animation-cel","Traditional Animation Cel","Traditional hand-inked animation contours, flat painted pigments and simple cel shadows, expressively composed original silhouettes."),
("practical-effects-tv","Practical Effects Television","Classic handcrafted film-prop material, tactile sculptural cues, soft theatrical tungsten light and delicate analog color grain."),
("stop-motion-miniature","Stop Motion Miniature","Handmade stop-motion miniature staging, carefully painted model texture, gentle period studio lighting and cinematic tabletop depth."),
("vhs-archive-still","VHS Archive Still","Subtle analog tape color grading, soft original period optical texture, slightly faded colors and a quiet archived still-image presentation."),
("retro-neon-tv","Retro Neon Television","Original 1980s neon-inspired color grading, electric cyan and magenta accents, soft optical highlights and restrained period broadcast depth."),
("analog-signal-geometry","Analog Signal Geometry","Original static interference-inspired graphic textures, delicate colored signal bands and geometric abstract halation. No flashing or movement."),
)
# Original staged period illustration / photography options, available globally.
_STYLE_ROWS += (
("cinematic-cyberpunk-photography","Cinematic Cyberpunk Photography","Original cinematic photography of a speculative future city. Realistic individually assigned faces and mechanical or synthetic material textures, atmospheric cyan and magenta reflections, warm amber light, diverse urban daylight and night scenes, faithful original body morphology."),
("victorian-gothic-circus","Victorian Gothic Surrealism – Cinematic Historical Photography","Original theatrical staged 1900s-style cinematic historical photograph. Warm gaslight, velvet, brass, subtle analog grain and layered period light, with diverse atmospheric moods suitable for the specified performance."),
("photography","Photography","Original photographic rendering, realistic optical depth, natural material textures and balanced exposure."),
("digital-painting","Digital Painting","Detailed original digital painting with expressive brushwork, textured color and coherent lighting."),
("comic-book","Comic Book","Original comic-book artwork, bold inked contours, defined colors and readable composition."),
("cel-animation","Cel Animation","Traditional cel animation medium with painted color planes and clear hand-drawn contour lines."),
("1980s-broadcast-photography","1980s Broadcast Photography","Original period television-studio photography, warm tungsten light, gentle analog video contrast, authentic material texture."),
("surreal-oil-painting","Surreal Oil Painting","Original surreal oil painting, rich layered pigments, softly uncanny lighting and tactile canvas texture."),
("fantasy-painting","Fantasy Painting","Original richly painted fantasy illustration, detailed material surfaces and atmospheric brushwork."),
("historical-photography","Historical Photography","Original historical period-inspired photographic optics, natural material detail and gentle analog grain."),
("stop-motion-photography","Stop-Motion Photography","Authentic crafted model cinematography, controlled miniature depth, tactile materials and soft stage light."),
("clay-animation","Clay Animation","Hand-sculpted clay miniature aesthetic, modeled material traces, practical lighting and expressive tactile shapes."),
("dark-fantasy-3d","Dark Fantasy 3D Render","Atmospheric dimensional render with sculptural depth, restrained dark-fantasy lighting and the exact specified subject material."),
("science-fiction-3d","Science-Fiction 3D Render","Original science-fiction dimensional rendering, precise readable forms, coherent material shaders and practical atmospheric optics."),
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
    if "description" in row:result["description"]=_text(row.get("description"),1500)
    if "compatible_models" in row:
        from .flux import valid_model_name
        models=row.get("compatible_models")
        if not isinstance(models,list) or len(models)>64:raise ValueError("Invalid compatible image models")
        result["compatible_models"]=list(dict.fromkeys(valid_model_name(x) for x in models))
    if "parameters" in row:
        from .flux import Params,valid_model_name
        try:params=Params.model_validate(row["parameters"]).model_dump(exclude_none=True)
        except Exception as e:raise ValueError("Invalid preset parameters: "+str(e)[:800])
        for k in ("model","clip_l","t5","vae"):
            if k in params:valid_model_name(params[k])
        result["parameters"]=params
    if "loras" in row:
        from .flux import LoRA,valid_model_name
        if not isinstance(row["loras"],list) or len(row["loras"])>32:raise ValueError("At most 32 preset LoRAs")
        try:loras=[LoRA.model_validate(x).model_dump() for x in row["loras"]]
        except Exception as e:raise ValueError("Invalid preset LoRAs: "+str(e)[:800])
        if len(set(x["id"] for x in loras))!=len(loras):raise ValueError("Duplicate preset LoRA ID")
        for x in loras:valid_model_name(x["model"])
        result["loras"]=loras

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
    from .art_rules import normalize as normalize_rules
    result.update(normalize_rules(config,ids,CATEGORIES))
    return result

def configuration(settings):
    try:
        c=normalize(settings.get("art_direction") or {})
        if c.get("rule_mode")=="inherit_installation":
            from .art_rules import installation_policy
            inherited=settings.get("_installation_art_rules") if "_installation_art_rules" in settings else installation_policy()
            inherited=normalize(inherited or {})
            if inherited.get("rule_mode")=="inherit_installation":raise ValueError("Installation policy cannot inherit itself")
            return inherited if inherited else normalize({})
        return c
    except (ValueError,TypeError,AttributeError):return normalize({})

def styles(config):
    result={k:dict(v) for k,v in BUILTINS.items()}
    for row in config.get("styles",[]):result[row["id"]]=dict(row)
    for k in config.get("hidden_styles",[]):result.pop(k,None)
    return result

def _resolve_style(settings,category,style_id=None,subject=None):
    if category not in CATEGORIES:category="generic_icon"
    c=configuration(settings);module=active_module_id();available=styles(c)
    default_style=read("generation",{}).get("artstyle")
    if isinstance(default_style,dict):default_style=default_style.get(category,default_style.get("global"))
    from .art_rules import choose,MODULE_DEFAULT
    decision=choose(c,available,subject,category,module,style_id,default_style)
    if decision is None:
        selected=style_id or (subject or {}).get("artstyle_override") or c["module_category_styles"].get(module,{}).get(category) or c["category_styles"].get(category) or c["module_styles"].get(module) or c["global_style"] or default_style
        if selected==MODULE_DEFAULT:
            selected=default_style;decision={"style_id":selected,"source":"character" if not style_id else "job","explicit":False}
        else:
            if style_id and style_id not in available:raise ValueError("Unknown artstyle")
            if selected not in available and not style_id and (subject or {}).get("artstyle_override"):
                selected=c["module_category_styles"].get(module,{}).get(category) or c["category_styles"].get(category) or c["module_styles"].get(module) or c["global_style"] or default_style
            explicit=bool(style_id or ((subject or {}).get("artstyle_override") in available) or c["module_category_styles"].get(module,{}).get(category) or c["category_styles"].get(category) or c["module_styles"].get(module) or c["global_style"])
            decision={"style_id":selected,"source":"character" if (subject or {}).get("artstyle_override") in available and not style_id else "job" if style_id else "legacy" if explicit else "module_default","explicit":explicit}
    return available.get(decision["style_id"]),c,decision

def resolve_style(settings,category,style_id=None,subject=None):
    style,c,_=_resolve_style(settings,category,style_id,subject)
    return style,c

def background_category(item):
    key=item.get("key","") if isinstance(item,dict) else str(item)
    category=item.get("category") if isinstance(item,dict) else key.split(":",1)[0]
    if key.startswith("scene-mode:trial"):return "dungeon_background"
    if key.startswith("scene-mode:championship"):return "raid_background"
    return {"campaign":"campaign_background","chapter":"campaign_background","raid":"raid_background","boss":"dungeon_background",
        "generic":"battle_background","reward":"battle_background","expedition":"battle_background","tower":"battle_background",
        "scene-mode":"battle_background","challenge":"battle_background","summon":"reusable_opponent","contact":"reusable_opponent","vehicle-type":"vehicle_portrait","material":"material","token":"token",
        "currency":"currency","class":"class_icon","faction":"faction_icon","species":"faction_icon","group":"faction_icon","patron":"faction_icon","ability":"ability_icon","status":"status_icon",
        "component":"item","enchantment":"item","recipe":"item","socket":"item","item-set":"equipment",
        "dungeon":"dungeon_background","module-cover":"module_cover","building":"building_background","habitat":"battle_background","adaptation":"item","module-logo":"generic_icon","mutation":"generic_icon","colony":"generic_icon","pact":"generic_icon","relic":"item","argument":"ability_icon","fallacy":"status_icon","topic":"generic_icon","treatise":"item"}.get(category,"generic_icon" if category not in ("shop","talent-background","craft-station-background") else "battle_background")

def enemy_category(item):
    kind=item.get("kind") if isinstance(item,dict) else str(item)
    return "boss_portrait" if kind=="boss" else "reusable_opponent"

_ANIMAL_CONFLICT=re.compile(r"(?i)\b(?:humanoid|anthropomorph\w+|human[- ]?(?:face|skin|body|anatomy|figure|character)|warriors?|hero(?:ic|es)?|armor|armour|weapons?|clothing|costumes?|uniforms?|helmets?|swords?|rifles?|pistols?|guns?|firearms?|boots?|head[- ]and[- ]shoulders|standing upright|handsome man|beautiful woman|human-shaped|character portrait)\b")
_MEDIA=re.compile(r"(?i)\b(?:photography|photorealistic|cinematic|digital painting|painting|illustration|anime|manga|comic|3D render|pixel art|watercolor|oil painting|sculpture|film noir|noir)\b")
def _animal_visual_addition(value):
    """Style media remain selectable; discard contradictory subject directions.
    Never mutate the saved user style, workflow profile, or LoRA chain.
    """
    if not value:return ""
    value=re.sub(r"(?i)mythological sword-and-sandal cinema","vintage cinema",str(value))
    value=re.sub(r"(?i)head[- ]and[- ]shoulders(?: portrait)?","complete animal silhouette in its natural posture",value)
    parts=[]
    for clause in re.split(r"[.;\n]",value):
        if not clause.strip():continue
        if _ANIMAL_CONFLICT.search(clause):
            medium=list(dict.fromkeys(_MEDIA.findall(clause)))
            if medium:parts.append("Rendering medium: "+", ".join(medium))
        else:parts.append(clause.strip())
    return ". ".join(parts)+("." if parts else "")

def compose_prompt(settings,category,content,override=None):
    """Return exact composed positive/negative prompts plus inspectable layers."""
    override=override or {}
    snapshot=settings.get("_art_direction_snapshot")
    snapshot_used=bool(snapshot and snapshot.get("category")==category and not override)
    if snapshot_used:
        c=snapshot["config"];style=snapshot["style"];override=snapshot.get("overrides") or {}
    else:style,c=resolve_style(settings,category,override.get("style_id"))
    module=active_module_id()
    explicit_style=(snapshot.get("explicit_style",False) if snapshot_used else _resolve_style(settings,category,override.get("style_id"))[2]["explicit"])
    decision=snapshot.get("rule_decision") if snapshot_used else None
    rule_subject=snapshot.get("rule_subject",{}) if snapshot_used else {}
    from .animal_subject import enabled as animal_enabled
    from .micro_subject import enabled as micro_enabled
    portrait_category=category in ("character_portrait","reusable_opponent","boss_portrait","nemesis_portrait","profile_picture")
    micro=bool(portrait_category and micro_enabled() and "FICTIONAL MICROFORM STUDY." in content)
    natural=bool(micro or portrait_category and animal_enabled() and "NATURAL ANIMAL STUDY." in content)
    def natural_addition(value):
        if micro:
            # Keep medium-only text when a user style attempts incompatible morphology.
            value=re.sub(r"(?i)head[- ]and[- ]shoulders(?: portrait)?","whole microform silhouette",str(value or ""))
            clauses=re.split(r"[.;\n]",value)
            return ". ".join(_animal_visual_addition(c) if not re.search(r"(?i)\b(?:eyes?|face|mouth|smile|legs?|arms?|paws?|fur|feathers?|animal|humanoid|person|people|man|woman)\b",c) else " ".join(dict.fromkeys(_MEDIA.findall(c))) for c in clauses if c.strip())
        return _animal_visual_addition(value)
    if not isinstance(content,str) or len(content)>16000:raise ValueError("Prompt content exceeds the supported length")
    from .media_subject import PORTRAIT_CATEGORIES, rules as media_rules, unpack as unpack_media, protected_addition
    media_spec=(snapshot.get("subject_visual_styles",{}) if snapshot_used else media_rules()) if category in PORTRAIT_CATEGORIES else {}
    content,media_form,media_network=unpack_media(media_spec,content)
    # Automatically composed character subjects carry bounded provenance even
    # if no user art-rule is configured. Raw user-entered prompts do not.
    from .portrait_visual import unpack_marker
    structured=None
    if category in PORTRAIT_CATEGORIES:content,structured=unpack_marker(content)
    # New opt-in rule resolver protects all structured portrait anatomy, not
    # only authored TV/circus forms. The original prompt remains authoritative.
    generic_identity=bool(structured or (rule_subject and decision and category in PORTRAIT_CATEGORIES))
    generic_form=None
    if structured:generic_form=dict(structured)
    elif generic_identity:
        profiles=read("species",{})
        p=profiles.get(rule_subject.get("faction_id"),{}) or next((p for p in profiles.values() if p.get("species")==rule_subject.get("species")),{})
        v=p.get("visual",{})
        generic_form={"protected":bool(v.get("nonhumanoid") or v.get("genderless") or p.get("nonbiological") or p.get("biological") is False or str(rule_subject.get("species","human")).lower() not in ("human","humans",""))}
    media_identity=bool(media_form)
    if media_identity and media_spec.get("renderer") in ("carnival","neon"):
        # Carnival permits freely selected media while its subject anatomy is
        # immutable. Keep that independent from the default medium flag.
        media_form={**media_form,"protected":True,**({"neon":True} if media_spec.get("renderer")=="neon" else {})}
    def safe_addition(value):
        return natural_addition(value) if natural else protected_addition(value,media_form or generic_form) if media_identity or generic_identity else value
    if style and not (structured or media_identity or natural):
        content=_STYLE_PHRASES.sub("world-appropriate visual",content)
    template=c["module_templates"].get(module,{}).get(category)
    if template:
        if natural or media_identity or generic_identity:
            # Module-local user templates may add styling, never replace the
            # exact authored taxon/shape content with another subject.
            extras=Template(template).substitute(content="",module=module,category=category)
            content=" ".join(x for x in (content,safe_addition(extras)) if x)
        else:content=Template(template).substitute(content=content,module=module,category=category)
    # Module's setting prefix/suffix must be preserved. Explicit override is an
    # advanced per-job action, not an ordinary artstyle change.
    module_content=image_prompt_text(content)
    parts=[]
    def add(label,value):
        if not value:return
        value=str(value)
        if (structured or media_identity) and any(value.strip().rstrip('.').casefold()==x['text'].strip().rstrip('.').casefold() for x in parts):return
        parts.append({"label":label,"text":value})
    add("Module & subject",module_content)
    def extra(label,value):add(label,safe_addition(value))
    extra("Prefix",c["prefix"]);extra("Job prefix",_text(override.get("prefix")));extra("Style prefix",(style or {}).get("prefix"))
    extra("Artstyle",(style or {}).get("prompt"))
    if media_identity and not explicit_style:
        if isinstance(media_network,dict):extra("Network default style",media_network.get("prompt"))
        extra("Existence form default medium",media_form.get("default_medium"))
    # Default species-directed rendering is an authored media accent, not an
    # additional style or workflow override. Explicit user style assignments
    # suppress it, including an explicit selection of this module's default.
    if not explicit_style and category in ("character_portrait","reusable_opponent","boss_portrait"):
        species_rendering=(snapshot.get("species_rendering",{}) if snapshot_used and "species_rendering" in snapshot else read("generation",{}).get("species_rendering",{}))
        if isinstance(species_rendering,dict):
            for species_id,medium in species_rendering.items():
                label=species_id.replace("_"," ").replace("-"," ")
                if (structured and structured.get("species")==species_id) or re.search(r"(?i)\bOne distinct "+re.escape(label)+r" character\b",content):
                    # Authored species-specific medium is compatible by definition; preserve
                    # its positive material cues and explicit exclusions (e.g. paper, not living skin).
                    add("Species rendering medium",str(medium)[:1000])
                    break
    if style and micro:add("Render priority","Use the selected rendering medium only; keep the exact fictional microform shape and authored optical structures unchanged.")
    elif style:
        if natural:priority="Use the selected rendering medium only; keep the exact specified natural anatomy, proportions and habitat unchanged."
        elif category in PORTRAIT_CATEGORIES:priority="Use the selected rendering medium only; preserve the exact character identity, anatomy, era and individual composition."
        else:priority="Use the selected rendering medium for the exact described subject or environment; preserve its material, period, setting and framing."
        add("Render priority",priority)
    extra("Composition",c["composition"]);extra("Style composition",(style or {}).get("composition"))
    extra("Positive additions",c["positive_prompt"]);extra("Job additions",_text(override.get("positive_prompt")))
    extra("Style suffix",(style or {}).get("suffix"));extra("Suffix",c["suffix"])
    extra("Job suffix",_text(override.get("suffix")))
    if style and category in ("character_portrait","reusable_opponent","boss_portrait"):
        add("Species priority","Rendering style and composition must preserve the exact fictional morphology, decorative structures and intact silhouette." if micro else "Rendering style and general composition preferences must preserve the specified species, anatomical structure, manifestation and species-specific framing.")
    if natural:
        if override.get("manual_prompt"):extra("Manual render guidance (subject preserved)",_text(override["manual_prompt"],16000))
        if category in ("character_portrait","reusable_opponent","boss_portrait","nemesis_portrait","profile_picture"):
            add("Natural anatomy priority","Preserve the precise fictional microform silhouette and visible structures. Faceless non-anthropomorphic specimen; no anthropomorphic reinterpretation." if micro else "Preserve the exact named natural animal, species-specific silhouette, normal limb number and proportions in every rendering medium; no anthropomorphic reinterpretation.")
    if media_identity:
        if override.get("manual_prompt"):extra("Manual render guidance (subject preserved)",_text(override["manual_prompt"],16000))
        add("Immutable visual identity",media_form.get("required"))
        add("Visual priority","The exact authored character form and its visual substance take precedence over style, affiliation, additions and framing. Apply the requested artistic treatment to the original form, not to a newly substituted human character.")
    if generic_identity and not media_identity and not natural:
        if override.get("manual_prompt"):extra("Manual render guidance (subject preserved)",_text(override["manual_prompt"],16000))
        add("Immutable visual identity","Apply the chosen artistic medium to the exact authored anatomy, species, body construction, proportions, individual identity, clothing and visual details. Do not substitute any unrelated character, generic human, or human-like version of an object or creature.")
    prompt=" ".join(p["text"] for p in parts)
    if override.get("manual_prompt") and not natural and not media_identity and not generic_identity:prompt=_text(override["manual_prompt"],16000);parts=[{"label":"Explicit manual override","text":prompt}]
    negative=" ".join(x for x in (c["negative_prompt"],(style or {}).get("negative_prompt"),_text(override.get("negative_prompt"))) if x)
    if len(prompt)>16000 or len(negative)>8000:raise ValueError("Composed prompt too long")
    return {"prompt":prompt,"negative_prompt":negative,"parts":parts,"style_id":(style or {}).get("id"),"category":category,"module_id":module,**({"rule_decision":decision} if decision else {})}

def freeze_policy(settings):
    from .art_rules import installation_policy
    result=copy.deepcopy({k:v for k,v in settings.items() if k not in {"custom_game","fluid_interface"}})
    if (result.get("art_direction") or {}).get("rule_mode")=="inherit_installation" and "_installation_art_rules" not in result:
        result["_installation_art_rules"]=installation_policy()
    return result

def image_settings(settings,category,prompt=None,overrides=None,subject=None):
    from . import flux
    from .art_rules import scope_row,installation_policy
    original=copy.deepcopy({k:v for k,v in settings.items() if k not in {"custom_game","scenario_paths_state","operation_paths_state","agent_network_state","department_bureau_state","scholarly_academy_state","regional_campaign_state","fluid_interface","_art_direction_snapshot","_art_rule_source"}})
    if (original.get("art_direction") or {}).get("rule_mode")=="inherit_installation" and "_installation_art_rules" not in original:
        original["_installation_art_rules"]=installation_policy()
    subject=scope_row(subject) if isinstance(subject,dict) else {}
    style,c,decision=_resolve_style(original,category,(overrides or {}).get("style_id"),subject)
    module=active_module_id()
    explicit=decision["explicit"]
    snapshot={**{k:c[k] for k in _TEXT_FIELDS},"module_templates":{module:{category:c["module_templates"].get(module,{}).get(category)}}}
    request={k:_text(v,16000 if k=="manual_prompt" else 4000) for k,v in (overrides or {}).items() if k in ("manual_prompt","positive_prompt","negative_prompt","prefix","suffix") and v}
    values=copy.deepcopy(original)
    if (overrides or {}).get("profile_variant") is True:values["_art_variant_configured"]=True
    values["_art_direction_snapshot"]={"category":category,"style":style,"config":snapshot,"explicit_style":explicit,"overrides":request}
    rules_active=bool(c.get("rule_mode") or subject.get("artstyle_override"))
    if rules_active:
        values["_art_direction_snapshot"]["rule_decision"]=decision
        values["_art_direction_snapshot"]["rule_subject"]=subject
        # Freeze the complete rule policy in queue-time snapshots so later
        # edits cannot change pending jobs. Category signatures remain stable.
        values["_art_direction_snapshot"]["rule_policy"]={k:c.get(k) for k in ("rule_mode","rules","uniform_scope","global_style","styles","module_styles","category_styles","module_category_styles")}
        if c.get("rule_mode") and not subject:
            values["_art_rule_source"]={"settings":original,"overrides":copy.deepcopy(overrides or {})}
    from .media_subject import PORTRAIT_CATEGORIES,rules as media_rules
    media_styles=media_rules()
    if media_styles and category in PORTRAIT_CATEGORIES:values["_art_direction_snapshot"]["subject_visual_styles"]=copy.deepcopy(media_styles)
    media_accents=read("generation",{}).get("species_rendering",{})
    if media_accents and category in ("character_portrait","reusable_opponent","boss_portrait"):
        values["_art_direction_snapshot"]["species_rendering"]={} if explicit else copy.deepcopy(media_accents)
    flux_overrides={**((style or {}).get("parameters") or {}),**(overrides or {})}
    if style and style.get("workflow_profile"):
        category_flux=values.get("flux_config",{}).get("categories",{}).get(category) or {}
        if not (flux_overrides.get("portrait_profile") or category_flux.get("portrait_profile")):
            flux_overrides["portrait_profile"]=style["workflow_profile"]
    if style and "loras" in style and "lora_ids" not in (overrides or {}):
        cfg=flux.config_for(values)
        names=set(x.get("id") for x in cfg["loras"])
        inline=[]
        for i,x in enumerate(style["loras"]):
            # Scope inline models to this preset; IDs cannot collide with
            # profile LoRA selections. Preserve actual strengths and order.
            row=copy.deepcopy(x);base="style-"+hashlib.sha256((style["id"]+":"+row["id"]).encode()).hexdigest()[:20]
            while base in names:base+="x"
            names.add(base);row["id"]=base;inline.append(row)
        values["flux_config"]={**cfg,"loras":[*cfg["loras"],*inline]}
        flux_overrides["lora_ids"]=[x["id"] for x in inline if x.get("enabled",True)]
    resolved=flux.image_settings(values,category,(style or {}).get("id"),overrides=flux_overrides)
    if style and style.get("compatible_models") and resolved.get("model") not in style["compatible_models"]:
        raise ValueError("Selected artstyle preset is incompatible with the configured image model")
    resolved["_art_direction_snapshot"]=values["_art_direction_snapshot"]
    if prompt is not None:
        composition=compose_prompt(resolved,category,prompt)
        if composition["negative_prompt"]:resolved["negative_prompt"]=" ".join(x for x in (resolved.get("negative_prompt"),composition["negative_prompt"]) if x)
    return resolved

def for_subject(settings,subject):
    """Finalize a queued category snapshot for one concrete structured subject.
    The neutral category signature covers the same frozen policy and selects
    the owner-specific variant without replacing installation artwork."""
    source=settings.get("_art_rule_source")
    if not source or not subject:return settings
    category=settings["_art_direction_snapshot"]["category"]
    resolved=image_settings(source["settings"],category,overrides=source.get("overrides"),subject=subject)
    if "output_format" not in resolved.get("_explicit_flux_params",[]) and "output_format" in settings:
        resolved["output_format"]=settings["output_format"]
    resolved["_art_rule_variant_signature"]=settings_signature(settings)
    return resolved

def settings_signature(s):
    """Fingerprint only effective image settings (never network credentials)."""
    if settings_hash:=s.get("_art_rule_variant_signature"):return settings_hash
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
        if "species_rendering" in art:data["art"]["species_rendering"]=art["species_rendering"]
        if "subject_visual_styles" in art:data["art"]["subject_visual_styles"]=art["subject_visual_styles"]
        if "rule_policy" in art:data["art"]["rule_policy"]=art["rule_policy"]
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
    config=normalize(a.settings.get("art_direction") or {})
    effective_config=configuration(a.settings)
    categories=[c for c in CATEGORIES if c not in {"vehicle_portrait","nemesis_portrait","crisis_background"} or read("world_rules",{}).get({"vehicle_portrait":"expedition_vehicles","nemesis_portrait":"nemesis","crisis_background":"crises"}[c],{}).get("enabled")]
    if not read("settlement",{}).get("enabled"):categories.remove("building_background")
    return {"config":config,"styles":list({**styles(config),**styles(effective_config)}.values()),"defaults":{"styles":list(BUILTINS.values())},
        "categories":categories,"module_id":a.module_id,"module_default":read("generation",{}).get("artstyle"),
        "effective_styles":{category:(resolve_style(a.settings,category)[0] or {}).get("id") for category in categories},
        "priority":"job override > profile module/category > profile category > profile module > profile global > module default",
        "subject_visual_styles":read("generation",{}).get("subject_visual_styles") or None,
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

@router.get("/rule-catalog")
def rule_catalog(module_id:str=Query(...,max_length=80),a:Account=Depends(account)):
    from .art_rules import catalogue
    try:return catalogue(module_id)
    except ValueError as exc:raise HTTPException(422,str(exc))
@router.get("/rule-settings")
def rule_settings(a:Account=Depends(account)):
    from .module_registry import discover
    return {**_response(a),"modules":[{"id":mid,"name":r["name"]} for mid,r in discover().items() if r.get("valid")]}
@router.put("/rule-settings")
def save_rule_settings(config:dict,db=Depends(get_db),a:Account=Depends(account)):
    save_config(config,db=db,a=a)
    return rule_settings(a=a)

class CharacterStyle(BaseModel):
    style_id:str|None=None
@router.get("/rule-characters")
def rule_characters(db=Depends(get_db),a:Account=Depends(account)):
    from .db import Character
    from .art_rules import scope_row
    return {"characters":[{"id":x.id,"name":x.name,"portrait":x.portrait,**scope_row(x.state,x.id)} for x in db.scalars(select(Character).where(Character.owner==a.id,Character.deleted.is_(False)).order_by(Character.name,Character.id))]}
@router.put("/character-style/{character_id}")
def character_style(character_id:str,c:CharacterStyle,db=Depends(get_db),a:Account=Depends(account)):
    from .db import Character
    from .jobs import queue_lock
    from .art_rules import MODULE_DEFAULT
    with queue_lock,gear_lock:
        row=db.get(Character,character_id)
        if not row or row.owner!=a.id or row.deleted:raise HTTPException(404,"Character not found")
        sid=c.style_id
        if sid and sid!=MODULE_DEFAULT and sid not in styles(configuration(a.settings)):raise HTTPException(422,"Unknown artstyle")
        state=copy.deepcopy(row.state)
        if sid:state["artstyle_override"]=sid
        else:state.pop("artstyle_override",None)
        row.state=state;db.commit()
        return {"id":row.id,"style_id":sid}
class Preview(BaseModel):
    category:str
    content:str=Field(default="",max_length=16000)
    style_id:str|None=None
    overrides:dict=Field(default_factory=dict)
    subject:dict|None=None
    character_id:str|None=None
    enemy_key:str|None=None
    legacy_prompt:bool=False

@router.post("/preview")
def preview(p:Preview,a:Account=Depends(account),db=Depends(get_db)):
    if p.category not in CATEGORIES:raise HTTPException(422,"Unknown asset category")
    try:
        from .portrait_visual import request_content
        from .flux import image_graph,lab_diagnostics
        overrides={**p.overrides,**({"style_id":p.style_id} if p.style_id else {})}
        seed=int(overrides.get("seed",1))
        if "seed" in overrides:overrides["seed_mode"]="fixed"
        snap=image_settings(a.settings,p.category,overrides=overrides)
        if snap.get("seed_mode")=="random":snap["_random_image_seed"]=seed
        info=request_content(db,a,p.subject,p.character_id,p.enemy_key,p.content,seed,p.legacy_prompt)
        if info.get("rule_subject"):
            snap=image_settings(a.settings,p.category,overrides=overrides,subject=info["rule_subject"])
            if snap.get("seed_mode")=="random":snap["_random_image_seed"]=seed
        if p.legacy_prompt:snap["_preview_prompt_version"]="legacy-comparison"
        result=compose_prompt(snap,p.category,info["content"])
        graph_settings=dict(snap)
        negatives=" ".join(dict.fromkeys(x for x in (snap.get("negative_prompt"),result["negative_prompt"]) if x))
        if negatives:graph_settings["negative_prompt"]=negatives
        try:
            _,profile,g,_=image_graph(graph_settings,result["prompt"],seed,composed=True)
            actual=profile.get("_effective",{})
            info=lab_diagnostics(graph_settings,result,seed,info,profile,g)
            result.update(info)
            result["prompt"]=actual.get("prompt",result["prompt"])
            result["negative_prompt"]=actual.get("negative_prompt",result["negative_prompt"])
            result["warnings"]=list(info.get("visual_warnings",[]))
            if info.get("workflow_redacted"):result["warnings"].append("Credential-bearing inputs were redacted from export; generation uses the actual workflow.")
        except ValueError as exc:
            result.update({k:v for k,v in info.items() if k not in ("content",)})
            result["warnings"]=[str(exc)[:800]]
        from .portrait_visual import redact_workflow
        return redact_workflow(result)
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:800])

def has_variant_preferences(settings):
    """Old unconfigured profiles continue seeing their legacy shared library."""
    snap=settings.get("_art_direction_snapshot",{})
    config=snap.get("config",{})
    return bool(snap.get("rule_policy") or snap.get("explicit_style") or snap.get("overrides") or any(config.get(k) for k in _TEXT_FIELDS) or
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
                **{k:v for k,v in g.get("metadata",{}).items() if k in ("prompt","seed","style_id","artstyle","profile","workflow_sha256","graph_sha256","category","prompt_version")}})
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
                elif request.action=="resume" and data["status"]=="paused":data.update(status="dispatching",error=None)
                elif request.action=="cancel":data["status"]="cancelled";data["cancelled_remaining"]=len(data.get("remaining",[]));data["remaining"]=[]
                plan.data=data
        db.commit()
    # Do not interrupt a shared Comfy server or another profile's current job.
    return {"changed":changed,"action":request.action,"namespace":request.namespace,"running_finishes":True}

class Estimate(BaseModel):
    namespace:str
    keys:list[str]|None=Field(default=None,max_length=20000)
    regenerate:bool=False
    replace_manual:bool=False
    include_missing:bool=True
    shared_only:bool=False
    master_scope:bool=False
    width:int|None=None
    icon_size:int|None=None
    style_id:str|None=None
    prompt_overrides:dict=Field(default_factory=dict)

@router.post("/estimate")
def estimate(request:Estimate,db=Depends(get_db),a:Account=Depends(account)):
    from .generation_timing import preflight
    if request.width is not None and request.width not in (512,768,1024):raise HTTPException(422,"Unsupported landscape size")
    if request.icon_size is not None and request.icon_size not in (128,256,384):raise HTTPException(422,"Unsupported icon size")
    if request.namespace=="private":
        from .private_art import private_targets
        targets=private_targets(db,a,include_missing=request.include_missing,replace_manual=request.replace_manual)
        all_targets=private_targets(db,a,include_missing=request.include_missing,replace_manual=True) if not request.replace_manual else targets
        seconds,n=preflight(db,a,"private",targets)
        return {"count":len(targets),"missing":0,"manual_skipped":len(all_targets)-len(targets),"estimated_seconds":seconds,"estimated_bytes":None,"sample_count":n,"size_sample_count":0,"max_pending":5}
    api=_asset_api(request.namespace)
    status=api._status(db,a);selected=set(request.keys or []) if request.keys is not None else None
    if selected is not None and selected-{item["key"] for item in status["items"]}:raise HTTPException(404,"Unknown asset in selection")
    count=manual_skipped=missing=0;targets=[]
    for item in status["items"]:
        if selected is not None and item["key"] not in selected:continue
        if request.shared_only and not item.get("share_on_generate"):continue
        if request.master_scope and request.namespace=="enemy" and item.get("kind")=="custom":continue
        if not request.include_missing and not item.get("image"):continue
        if not (item.get("image") or item.get("bundled_url")):missing+=1
        if item.get("manual") and not request.replace_manual:manual_skipped+=1;continue
        if not request.master_scope and item.get("status") in ("queued","running","paused"):continue
        if request.regenerate or not (item.get("image") or item.get("bundled_url")):count+=1;targets.append(item)
    overrides={**request.prompt_overrides,**({"style_id":request.style_id} if request.style_id else {})}
    try:seconds,n=preflight(db,a,request.namespace,targets,request.width,request.icon_size,overrides)
    except (ValueError,TypeError) as exc:raise HTTPException(422,str(exc)[:800])
    sizes=[]
    sizes=[item["bytes"] for item in status["items"] if isinstance(item.get("bytes"),(float,int)) and item.get("bytes")>0 and item.get("mode")==a.settings.get("comfy_mode")]
    from statistics import median
    return {"count":count,"missing":missing,"manual_skipped":manual_skipped,
            "estimated_seconds":seconds,"estimated_bytes":round(median(sizes)*count) if sizes else None,
            "sample_count":n,"size_sample_count":len(sizes),"max_pending":status["max_pending"]}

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

class RuleSelection(BaseModel):
    ids:list[str]=Field(default_factory=list,max_length=10000)
    faction:str|None=None
    species:str|None=None
    subtype:str|None=None
    prompt_version:str|None=None
    all_characters:bool=False
    categories:list[str]=Field(default_factory=list,max_length=32)
    include_missing:bool=False
    confirm_token:str|None=None

def _rule_selection(db,a,c):
    from .db import Character
    from .private_art import private_targets
    from .art_rules import scope_row,asset_scope
    from .generation_timing import preflight
    if not set(c.categories)<=set(CATEGORIES):raise HTTPException(422,"Unknown asset category")
    if c.prompt_version not in (None,"","legacy","1.20","missing"):raise HTTPException(422,"Unknown prompt version")
    from .db import Job
    from .shared_assets import shared_prompt_versions
    def matches_scope(st):
        if c.faction and c.faction not in ({st.get("faction_id")}|set(st.get("groups",{}).values())):return False
        if c.species and c.species not in (st.get("species"),st.get("faction_id")):return False
        if c.subtype and c.subtype!=st.get("subtype"):return False
        return True
    def version_match(mid,meta):
        if not c.prompt_version:return True
        if not mid:return c.prompt_version=="missing"
        meta=meta if isinstance(meta,dict) else {}
        return (meta.get("prompt_version") or (meta.get("parameters") or {}).get("prompt_version") or "legacy")==c.prompt_version
    scoped=bool(c.faction or c.species or c.subtype)
    private_meta={}
    if c.prompt_version:
        # A previous completed job is authoritative for old private art; the
        # active media ID prevents later failed jobs from changing this filter.
        for job in db.scalars(select(Job).where(Job.owner==a.id,Job.status=="complete").order_by(Job.updated)):
            mid=job.result.get("portrait")
            if mid:
                m=job.result.get("metadata") or {}
                private_meta[mid]=m.get("portrait",m)
    wanted=set(c.ids);rows={x.id:x for x in db.scalars(select(Character).where(Character.owner==a.id,Character.deleted.is_(False)))}
    if wanted-set(rows):raise HTTPException(404,"Character not found")
    private=[]
    for target in private_targets(db,a,include_missing=c.include_missing,replace_manual=False):
        kind=target["kind"];key=target["key"]
        if kind=="private_character":
            if not (wanted or c.all_characters or "character_portrait" in c.categories or (scoped and not c.categories)):continue
            if wanted and key not in wanted:continue
            st=scope_row(rows[key].state)
            if not matches_scope(st):continue
            state=rows[key].state
            current=state.get("private_art_current",{})
            mid=target.get("source")
            meta=current.get("metadata",{}) if current.get("id")==mid else private_meta.get(mid,state.get("generation",{}).get("portrait",{}))
            if version_match(mid,meta):private.append(target)
        elif kind=="private_gear" and "equipment" in c.categories and not scoped:
            row=db.get(Entry,key);state=row.data if row else {}
            mid=target.get("source");cur=state.get("private_art_current",{})
            meta=cur.get("metadata",{}) if cur.get("id")==mid else private_meta.get(mid,state.get("generation",{}).get("portrait_metadata",{}))
            if version_match(mid,meta):private.append(target)
        elif kind=="private_avatar" and "profile_picture" in c.categories and not scoped:
            mid=target.get("source");cur=a.settings.get("private_art_current",{})
            if version_match(mid,cur.get("metadata",{}) if cur.get("id")==mid else private_meta.get(mid,{})):private.append(target)
    result={"private":private};src={};estimates={}
    for namespace in ("enemy","background"):
        eligible_categories=set(c.categories)-{"character_portrait","profile_picture"}
        if not eligible_categories:result[namespace]=[];continue
        api=_asset_api(namespace);items=api.catalog(db,a);cache=api._cache(db,a.id)
        images=api._images(db,a.id,cache) if namespace=="enemy" else api.background_map(db,a)
        select_category=enemy_category if namespace=="enemy" else background_category
        filtered=[];mission_cache={};shared_meta=shared_prompt_versions(namespace,a.module_id) if c.prompt_version else {}
        for key,item in items.items():
            row=cache.get(key)
            if select_category(item) not in eligible_categories:continue
            if namespace=="enemy" and item.get("kind")=="custom":continue
            if row and (row.data.get("manual") or row.data.get("generation",{}).get("status") in ("queued","running","paused")):continue
            mid=images.get(key)
            if not c.include_missing and not mid:continue
            if scoped:
                if namespace=="background":
                    state=asset_scope(item)
                else:
                    state=scope_row(item)
                    # Use exact reusable identity parameters where present.
                    # Only unresolved campaign/group selectors need the deterministic
                    # portrait preparation path; do not generate or enqueue anything.
                    enough=(not c.species or state.get("species")) and (not c.subtype or state.get("subtype")) and (not c.faction or state.get("groups") or state.get("faction_id")==c.faction)
                    if not enough:
                        try:state=api._prepare(db,a,item,mission_cache=mission_cache).get("rule_subject",{})
                        except (ValueError,TypeError,KeyError):continue
                if not matches_scope(state):continue
            local_meta=row.data.get("generation",{}).get("metadata",{}) if row and row.data.get("image")==mid else {}
            if not version_match(mid,shared_meta.get(mid,local_meta)):continue
            filtered.append(item)
        result[namespace]=filtered;src[namespace]={x["key"]:images.get(x["key"]) for x in filtered}
    for namespace,targets in result.items():
        seconds,n=preflight(db,a,namespace,targets,overrides={"profile_variant":True} if namespace!="private" else None)
        estimates[namespace]={"count":len(targets),"estimated_seconds":seconds,"sample_count":n}
    # Confirmation binds exact IDs, source variants and plan settings, not just
    # a count. A change between estimate and start requires a fresh estimate.
    keys={k:[{"key":x["key"],"source":x.get("source") if k=="private" else src[k][x["key"]]} for x in targets] for k,targets in result.items()}
    encoded=json.dumps({"keys":keys,"config":{k:v for k,v in freeze_policy(a.settings).items() if k in {"art_direction","flux_config","workflow_overrides","asset_queue_sizes","_installation_art_rules","portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance","lora","lora_strength","comfy_mode"}},"scope":c.model_dump(exclude={"confirm_token"})},ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
    token=hashlib.sha256(encoded.encode()).hexdigest()
    count=sum(len(x) for x in result.values())
    durations=[v["estimated_seconds"] for v in estimates.values() if v["count"]]
    seconds=round(sum(durations),1) if durations and all(v is not None for v in durations) else None
    return result,src,{"count":count,"estimated_seconds":seconds,"namespaces":estimates,"confirm_token":token}

@router.post("/rule-selection/estimate")
def rule_selection_estimate(c:RuleSelection,db=Depends(get_db),a:Account=Depends(account)):
    return _rule_selection(db,a,c)[2]
@router.post("/rule-selection/start")
def rule_selection_start(c:RuleSelection,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    if not c.confirm_token:raise HTTPException(422,"Estimate and confirm the exact image selection first")
    with queue_lock,gear_lock:
        db.refresh(a)
        selections,sources,estimate=_rule_selection(db,a,c)
        if c.confirm_token!=estimate["confirm_token"]:raise HTTPException(409,"Image selection changed; estimate again")
        if not estimate["count"]:raise HTTPException(422,"No eligible images")
        for namespace,items in selections.items():
            if not items:continue
            previous=_latest_plan(db,a.id,namespace)
            if previous and previous.data.get("status") in ("dispatching","running","paused"):raise HTTPException(409,"Finish or cancel the existing regeneration plan first")
        for namespace,items in selections.items():
            if not items:continue
            keys=copy.deepcopy(items) if namespace=="private" else [x["key"] for x in items]
            data={"status":"dispatching","total":len(keys),"remaining":keys,"dispatched":0,"dispatched_targets":[],"skipped":0,
                  "replace_manual":False,"settings":freeze_policy(a.settings),"content_pack":copy.deepcopy(current_pack()),"seed_mode":"original",
                  "regenerate":True,"prompt_overrides":{"profile_variant":True},"selection":"rule-manager"}
            if namespace!="private":data["expected_sources"]=sources[namespace]
            db.add(Entry(owner=a.id,kind=PLAN_KIND,name=namespace,data=data))
        db.commit()
        return {**estimate,"plan":get_master_plan(db,a)}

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
                  "dispatched":0,"dispatched_targets":[],"skipped":0,"replace_manual":request.replace_manual,"settings":freeze_policy(a.settings),"content_pack":copy.deepcopy(current_pack())}
            db.add(Entry(owner=a.id,kind=PLAN_KIND,name=namespace,data=data))
        db.commit()
    return get_master_plan(db,a)

def bulk_plan_status(db,a,namespace):
    """Small persistent plan summary, including work beyond the pending cap."""
    plan=_latest_plan(db,a.id,namespace)
    if not plan:return None
    return _plan_progress(db,plan)

def start_bulk_plan(namespace,options,db,a,summary=False):
    """Capture a finite asset selection once, then dispatch it in bounded waves.

    No browser timer is required. Existing failures are not retried forever;
    one explicitly requested attempt per key is recorded. Model/style/language
    and resolution settings are immutable for this plan.
    """
    from .jobs import queue_lock
    api=_asset_api(namespace)
    with queue_lock,gear_lock:
        db.refresh(a)
        previous=_latest_plan(db,a.id,namespace)
        if previous and previous.data.get("status") in ("dispatching","running","paused"):
            raise HTTPException(409,"Finish or cancel the existing asset generation plan first")
        if options.regenerate and not options.keys:raise HTTPException(422,"Select specific images to regenerate")
        if options.prompt_overrides.get("manual_prompt") and len(options.keys or [])!=1:
            raise HTTPException(422,"Manual prompt override requires exactly one asset")
        if namespace=="background":
            if options.width not in (512,768,1024) or options.icon_size not in (128,256,384):
                raise HTTPException(422,"Choose a supported asset resolution")
            a.settings={**a.settings,"asset_queue_sizes":{"width":options.width,"icon_size":options.icon_size}}
        status=api._status(db,a)
        items={i["key"]:i for i in status["items"]}
        keys=list(dict.fromkeys(options.keys)) if options.keys is not None else list(items)
        if len(keys)>20000 or any(k not in items for k in keys):
            raise HTTPException(422,"Unknown or excessive asset selection")
        if getattr(options,"lore_only",False) and options.keys and any(not items[k].get("lore_enabled") for k in keys):
            raise HTTPException(422,"Selected assets do not support generated descriptions")
        selected=[];sources={}
        lore_only=bool(getattr(options,"lore_only",False))
        include_lore=bool(getattr(options,"include_lore",False))
        for key in keys:
            i=items[key];state=i.get("status")
            if state in ("queued","running","paused"):continue
            if options.retry_failed and state!="failed" and i.get("lore_status")!="failed":continue
            if state=="failed" and not (options.retry_failed or options.regenerate or lore_only):continue
            manual=i.get("manual") and not options.replace_manual
            image=not lore_only and not manual and (options.regenerate or options.retry_failed and state=="failed" or not(i.get("image") or i.get("bundled_url")))
            lore=(lore_only or include_lore or options.retry_failed and i.get("lore_status")=="failed") and i.get("lore_enabled") and (options.regenerate or i.get("lore_status")=="failed" and options.retry_failed or not i.get("description_ai"))
            if not (image or lore):continue
            selected.append(key);sources[key]=i.get("image")
        payload={"status":"dispatching" if selected else "complete","total":len(selected),"remaining":selected,
            "dispatched":0,"dispatched_targets":[],"skipped":0,"bulk":True,"regenerate":bool(options.regenerate),
            "retry_failed":bool(options.retry_failed),"restart_unfinished":bool(options.restart_unfinished),
            "replace_manual":bool(options.replace_manual),"lore_only":lore_only,"include_lore":include_lore,
            "style_id":options.style_id,"prompt_overrides":copy.deepcopy(options.prompt_overrides),
            "settings":freeze_policy(a.settings),"content_pack":copy.deepcopy(current_pack())}
        if namespace=="enemy":payload["seed_mode"]=options.seed_mode
        if options.regenerate:payload["expected_sources"]=sources
        plan=Entry(owner=a.id,kind=PLAN_KIND,name=namespace,data=payload);db.add(plan);db.commit()
        result={"added":len(selected),"planned":len(selected),"selection_id":plan.id,"bulk_plan":bulk_plan_status(db,a,namespace)}
        return result if summary else {**status,**result}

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
            tagged_rows={key:row.data.get("generation",{}).get("status") for key,row in rows.items() if row.data.get("generation",{}).get("batch_id")==plan.id}
            tagged=list(tagged_rows.values())
            # queue_impl commits child rows before the plan cursor. If the
            # process stops between commits, recover the cursor without
            # submitting the same completed/failed image a second time.
            recovered=set(remaining)&set(tagged_rows)
            if recovered:
                remaining=[key for key in remaining if key not in recovered]
                data["remaining"]=remaining;data["dispatched"]+=len(recovered)
                plan.data=copy.deepcopy(data);db.commit()
            if not remaining:
                if not any(x in ("queued","running","paused") for x in tagged):
                    plan.data={**data,"status":"complete"};db.commit()
                elif data["status"]!="running":plan.data={**data,"status":"running"};db.commit()
                continue
            # A modest refill maintains recruitment priority and avoids creating
            # thousands of persistent jobs with full graph snapshots at once.
            from .flux import queue_limit
            active=sum(t in ("queued","running","paused") for t in tagged)
            if data.get("bulk"):
                # Ordinary bulk generation uses the existing per-namespace
                # safety cap, waiting for this wave to finish before refilling.
                if active:continue
                capacity=max(0,min(api.MAX_PENDING,queue_limit(data["settings"]))-len(pending))
            else:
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
                    current=api.catalog(db,a,mode=api.pool_mode(data["settings"])) if namespace=="enemy" else api.catalog(db,a)
                    valid=[k for k in available if k in current]
                    if data.get("regenerate") is False and not (data.get("retry_failed") or data.get("include_lore") or data.get("lore_only")):
                        # Confirmed first-generation preview plan is missing-only,
                        # including artwork another process created while waiting.
                        current_images=api._images(db,a.id,api._cache(db,a.id)) if namespace=="enemy" else api.background_map(db,a)
                        valid=[k for k in valid if k not in current_images and not (namespace=="background" and api._bundled_asset(k))]
                    if "expected_sources" in data:
                        # A new upload/variant selection while the plan waited
                        # must not be overwritten by this older selection.
                        current_images=api._images(db,a.id,api._cache(db,a.id)) if namespace=="enemy" else api.background_map(db,a)
                        valid=[k for k in valid if (current[k].get("existing") or current_images.get(k))==data["expected_sources"].get(k)]
                    settings=data["settings"]
                    args={"keys":valid,"regenerate":bool(data.get("regenerate",True)),"replace_manual":bool(data.get("replace_manual")),"retry_failed":bool(data.get("retry_failed",False))}
                    args.update({k:data[k] for k in ("style_id","prompt_overrides") if k in data and data[k] is not None})
                    if namespace=="enemy" and data.get("seed_mode") is not None:args["seed_mode"]=data["seed_mode"]
                    if data.get("restart_unfinished"):args["restart_unfinished"]=True
                    if namespace=="background":
                        sizes=settings.get("asset_queue_sizes",{})
                        args.update(width=sizes.get("width",768),icon_size=sizes.get("icon_size",256),
                            include_lore=bool(data.get("include_lore")),lore_only=bool(data.get("lore_only")))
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
                        status=queue_private_target(db,a,target,data["settings"],plan.id,show_queue=bool(data.get("show_queue")),seed_mode=data.get("seed_mode"))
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
