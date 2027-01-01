"""Owner-local landscape art, reward backgrounds and square RPG icons in the shared GPU queue."""
import asyncio
import copy
import hashlib
import json
import os
import secrets
import time
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .comfy import ComfyClient,WorkflowError,extract_output,profile_graph,validate_graph
from .db import Account,Entry,Media,Session,get_db
from .generation_settings import normalize_generation_settings,DEFAULT_BIO_PROFILE
from .gear_rules import gear_lock
from .media import store_image,media_path
from .content import read,module_scope,active_module_id,module_path,current_pack
from .prompts import render,catalog_text,catalog_value
from .generation_settings import image_prompt_text
from .shared_assets import (canonical_background,shared_pending,shared_records,shared_variants,find_variant,shared_bytes,store_shared,
                            visible_shared,is_shared_id,shared_path,shared_lore,store_shared_lore)

from .art_direction import (image_settings,compose_prompt,background_category,signature_for,settings_signature,remember_variant,generation_prompt,portable_variant_history)
from . import flux
router=APIRouter(prefix="/api/mission-backgrounds")
KIND="mission_background"
MAX_PENDING=600
ICON_CATEGORIES=("token","currency","material","class","ability","status","faction","rarity","species")
CATEGORIES=("generic","campaign","boss","raid","reward","chapter","expedition","tower","shop")+ICON_CATEGORIES
EXTRA_ICON_CATEGORIES=("damage","category","talent","talent-tree","achievement","fame","group","item-set","craft-station","craft-category","recipe","socket","component","enchantment","resource","patron","adaptation","module-logo","mutation","colony","pact","relic","seal","form","jurisdiction","argument","fallacy","topic","treatise","mission-icon","implant")
EXTRA_BACKGROUNDS=("talent-background","scene-mode","challenge","craft-station-background","module-cover","building","habitat","vehicle-type")
PORTRAIT_TYPES=("summon","contact")
ICON_TYPES=ICON_CATEGORIES+EXTRA_ICON_CATEGORIES
SQUARE_TYPES=ICON_TYPES+PORTRAIT_TYPES
ALL_CATEGORIES=CATEGORIES+EXTRA_ICON_CATEGORIES+EXTRA_BACKGROUNDS+PORTRAIT_TYPES
LORE_TYPES=("material","component","enchantment","summon","recipe","craft-station","craft-category","item-set","socket","resource")


def scene_key(category,spec):
    if category=="generic":return "generic:"+spec["scene"]
    if category=="campaign":return "campaign:"+spec["mission_id"]
    if category=="boss":return "boss:"+spec["boss_id"]
    if category=="raid":return "raid:"+spec["raid_id"]+":"+spec["stage_id"]
    if category=="reward":return "reward:"+spec["group"]+":"+spec["id"]
    return category+":"+spec["id"]


def _entry(category,label,scene_name,description="",lore_description=None,**spec):
    data={"category":category,"label":str(label)[:200],"scene":str(scene_name)[:40],
          "description":str(description)[:700],"asset_type":"icon" if category in ICON_TYPES else ("portrait" if category in PORTRAIT_TYPES else "background"),"spec":spec}
    if lore_description is not None:data["lore_description"]=str(lore_description)[:1200]
    key=scene_key(category,spec)
    return {"key":key,**data}


def building_catalog():
    """Only module-authored buildings, using the same stable IDs as settlement."""
    config=read("settlement",{})
    if not isinstance(config,dict) or not config.get("enabled"):return {}
    result={}
    for building in config.get("buildings",[]):
        if not isinstance(building,dict) or not building.get("id"):continue
        row=_entry("building",building.get("name",building["id"]),"building",
                   building.get("art_prompt") or building.get("description",""),id=building["id"])
        result[row["key"]]=row
    return result


def module_cover_spec(module_id=None):
    """The canonical cover recipe without enumerating every world asset."""
    from .module_registry import public_module
    module=public_module(module_id or active_module_id())
    default_scene=catalog_value("generic_default")
    return _entry("module-cover",module["name"]+" · cover",default_scene,
        read("generation",{}).get("module_cover_prompt") or f"Iconic world cover for {module['name']}. {module.get('long_description',module.get('description',''))}",id="cover")

def catalog(db,a):
    # Late imports avoid cycles: the arena only reads cached media.
    from .arena import mission_list
    from .bosses import definitions as boss_defs
    from .raids import definitions as raid_defs
    items={}
    def add(d):
        # Match the first mission ID considered by the arena if a custom
        # chapter contains a reused ID.
        items.setdefault(d["key"],d)
    for building in building_catalog().values():add(building)
    scenes=catalog_value("scenes");default_scene=catalog_value("generic_default")
    reward_scene=catalog_value("reward_scene")
    for scene,desc in scenes.items():add(_entry("generic",scene.replace("_"," ").title(),scene,desc,scene=scene))
    for id,row in catalog_value("habitat_art",{}).items():
        label,scene,desc=row;add(_entry("habitat",label,scene,desc,id=id))

    mission_icon_ids={m["id"] for c in read("campaign",[]) for m in c.get("missions",[])} if read("generation",{}).get("mission_icons") else set()
    for ch in mission_list(db,a):
        first=next(iter(ch.get("missions",[])),{})
        add(_entry("chapter",ch.get("name",ch["id"]),first.get("background",default_scene),
                   ch.get("story",ch.get("description","")),id=ch["id"]))
        for mission in ch.get("missions",[]):
            mid=str(mission["id"]);scene=mission.get("background",default_scene)
            add(_entry("campaign",f"{ch.get('name','Campaign')} · {mission.get('name',mid)}",scene,
                       f"{mission.get('story','')} {ch.get('story','')}",mission_id=mid))
            if mid in mission_icon_ids:
                prompt=("One symbolic fictional period mission dossier badge for "+mission.get("name",mid)+". Abstract unlettered paper folder, olive ribbon or brass geometric medallion. No depiction of actual mission route, methods, weapons, logos or uniforms.")
                add(_entry("mission-icon",mission.get("name",mid),"icon",prompt,id=mid))
    for b in boss_defs():
        bid=str(b["id"])
        add(_entry("boss",b["name"],b.get("background",default_scene),b.get("description",""),boss_id=bid))
    for r in raid_defs():
        rid=str(r["id"])
        add(_entry("raid",r["name"]+" · cover",r.get("background",default_scene),r.get("description",""),raid_id=rid,stage_id="cover"))
        for stage in r.get("stages",[]):
            sid=str(stage["id"])
            add(_entry("raid",f"{r['name']} · {stage['name']}",stage.get("background",r.get("background",default_scene)),
                       stage.get("description",""),raid_id=rid,stage_id=sid))
    from .quests import daily_groups,weekly_groups,achievement_defs,login_rewards
    for group,(label,desc) in catalog_value("reward_headers").items():add(_entry("reward",label,reward_scene,desc,group=group,id="cover"))
    for group,groups in (("daily",daily_groups()),("weekly",weekly_groups())):
        for tasks in groups:
            for t in tasks:
                add(_entry("reward",f"{group.title()} · {t['name']}",reward_scene,f"Fictional achievement scene: {t['name']}. Theme: {t['label']}.",group=group,id=t["id"]))
    for t in achievement_defs():
        add(_entry("reward",f"Achievement · {t['name']}",reward_scene,f"Celebratory fictional RPG accomplishment: {t['name']}. {t['category']} theme; {t['label']}.",group="achievements",id=t["id"]))
    for i,r in enumerate(login_rewards(),1):
        add(_entry("reward",f"Login reward · Day {i}",reward_scene,catalog_text("login_description",index=i),group="login",id=str(i)))
    world=read("world_rules",{})
    for route in world.get("expeditions",[]):
        add(_entry("expedition",route["name"],route.get("background",default_scene),route.get("description",""),id=route["id"]))
    for i,band in enumerate(world.get("tower",{}).get("bands",[]),1):
        name,desc,*_,scene=band
        add(_entry("tower",name,scene,desc,id=str(i)))
    for key,(label,desc) in catalog_value("shop_art").items():add(_entry("shop",label,catalog_value("shop_scenes",{}).get(key,reward_scene),desc,id=key))
    from .progression import token_definitions
    token_art=dict(catalog_value("token_art"))
    if read("progression",{}).get("token_definitions"):
        allowed={t["id"] for t in token_definitions()}|{"male","female","class","custom"}
        token_art={k:v for k,v in token_art.items() if k in allowed}
    for t in token_definitions():
        token_art.setdefault(t["id"],[t["name"],t.get("icon_prompt") or t.get("description") or f"Recruitment insignia for {t['name']}"])
    for category,source in (("token",token_art),("currency",catalog_value("currency_art"))):
        for id,(name,desc) in source.items():add(_entry(category,name,"icon",desc,id=id))
    def keyed_rows(rows):
        if isinstance(rows,dict):return rows
        return {r["id"]:r for r in rows if isinstance(r,dict) and r.get("id")} if isinstance(rows,list) else {}
    materials=keyed_rows(read("gear_rules",{}).get("material_definitions",{}))
    material_art=catalog_value("material_art")
    if materials:
        for mid,m in materials.items():
            fallback=material_art.get(mid,[m.get("name",mid),m.get("description","")])
            add(_entry("material",m.get("name",fallback[0]),"icon",m.get("icon_prompt") or fallback[1],lore_description=m.get("description",fallback[1]),id=mid))
    else:
        for mid,(name,desc) in material_art.items():add(_entry("material",name,"icon",desc,lore_description=desc,id=mid))
    from .content import classes,abilities,ranks
    from .combat import BASIC,WAIT
    for id,c in classes().items():
        add(_entry("class",c["name"],"icon",c.get("icon_prompt") or catalog_text("class_description",name=c["name"],description=c.get("description","")),id=id))
    combat_rules=read("combat_rules",{})
    basic={**BASIC,"name":combat_rules.get("basic_name",BASIC["name"])}
    wait={**WAIT,"name":combat_rules.get("wait_name",WAIT["name"])}
    from .asset_prompt_quality import ability_description,status_description
    for id,ab in {**abilities(),"basic":basic,"wait":wait}.items():
        authored=ab.get("icon_prompt") or catalog_text("ability_description",name=ab["name"],category=ab.get("category",""),description=ab.get("description",""))
        add(_entry("ability",ab["name"],"icon",ability_description(ab,authored),id=id))
    for st in read("status_effects"):
        authored=st.get("icon_prompt") or catalog_text("status_description",name=st["name"],kind=st["kind"])
        add(_entry("status",st["name"],"icon",status_description(st,authored),id=st["id"]))
    for rank,r in ranks().items():add(_entry("rarity",r["name"],"icon",catalog_text("rarity_description",name=r["name"],rank=rank),id=str(rank)))
    species=read("species",{}) or {"human":{"name":"Human","species":"human","description":"An adult human character."}}
    for sp in species.values():
        sid=sp.get("species",sp.get("id","human"));name=str(sid).replace("_"," ").title()
        add(_entry("species",name,"icon",catalog_text("species_description",name=name,description=sp.get("description","")),id=sid))
    from .faction_rules import FACTIONS
    for id,f in FACTIONS.items():
        add(_entry("faction",f["name"],"icon",f.get("icon_prompt") or catalog_text("faction_description",theme=f.get("theme",""),description=f.get("description",""),color=f.get("color","gold")),id=id))
    for f in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="faction")):
        add(_entry("faction",f.name,"icon",catalog_text("custom_faction_description",name=f.name,description=f.data.get("description",""),color=f.data.get("color","gold")),id=f.id))
    # Additional categories are declarative, not tied to module IDs. Existing
    # compact catalogs remain stable while graph/catalog-rich worlds opt in.
    extras=set(catalog_value("additional_categories",[]))
    # New declarative structures with their own icon contracts are discovered
    # automatically, including in custom modules.
    raw_talents=read("talents",{})
    if raw_talents.get("format")=="graph" and raw_talents.get("trees"):extras.update(("talent-tree","talent","talent-background"))
    if read("gear_rules",{}).get("categories"):extras.add("category")
    if read("fame",{}).get("enabled"):extras.add("fame")
    if read("groupings",[]):extras.add("group")
    from .prompts import substitute
    def icon_desc(key,name,description):
        template=catalog_value(key,"A single clear icon for $name: $description.")
        return substitute(template,name=name,description=description)
    if "damage" in extras:
        damage_art=catalog_value("damage_art",{})
        for damage in read("damage_types"):
            name=damage.replace("_"," ").title()
            data=damage_art.get(damage,[name,icon_desc("damage_description",name,f"Abstract {name} gameplay indicator.")])
            add(_entry("damage",data[0],"icon",data[1],id=damage))
    if "category" in extras:
        from .gear_rules import category_definitions
        for cid,c in category_definitions().items():
            add(_entry("category",c["name"],"icon",c.get("icon_prompt") or icon_desc("category_description",c["name"],c.get("description","")),id=cid))
    tree_defs=raw_talents.get("trees",[])
    for tree in tree_defs:
        tid=tree["id"]
        if "talent-tree" in extras:
            add(_entry("talent-tree",tree["name"],"icon",tree.get("icon_prompt") or icon_desc("talent_tree_description",tree["name"],tree.get("description","")),id=tid))
        if "talent-background" in extras:
            add(_entry("talent-background",tree["name"],tree.get("background",catalog_value("talent_scene",default_scene)),tree.get("background_prompt") or tree.get("description",""),id=tid))
        if "talent" in extras:
            for node in tree.get("nodes",[]):
                add(_entry("talent",node["name"],"icon",node.get("icon_prompt") or icon_desc("talent_description",node["name"],node.get("description","")),id=node["id"]))
    if "achievement" in extras:
        for ach in achievement_defs():
            name=ach["name"];desc=ach.get("description") or ach.get("label","")
            add(_entry("achievement",name,"icon",ach.get("icon_prompt") or icon_desc("achievement_description",name,desc),id=ach["id"]))
    if "fame" in extras:
        fame=read("fame",{})
        if fame.get("enabled"):
            for tier in fame.get("tiers",[]):
                add(_entry("fame",tier["name"],"icon",tier.get("icon_prompt") or icon_desc("fame_description",tier["name"],tier.get("description","")),id=tier["id"]))
    for category,key in (("scene-mode","mode_art"),("challenge","challenge_art")):
        if category not in extras:continue
        for identifier,(label,scene,desc) in catalog_value(key,{}).items():
            add(_entry(category,label,scene,desc,id=identifier))
    if "group" in extras:
        from .groupings import definitions as group_defs
        group_art=catalog_value("group_art",{})
        for dimension in group_defs()[1:]:
            for member in dimension["members"]:
                name=member["name"]
                add(_entry("group",f"{dimension['name']} · {name}","icon",member.get("icon_prompt") or group_art.get(dimension["id"],{}).get(member["id"]) or icon_desc("group_description",name,member.get("description","")),id=dimension["id"]+":"+member["id"]))
    # New shared crafting and combat art derives from actual declared mechanics.
    # No hardcoded IDs or setting branches.
    gear=read("gear_rules",{})
    for sid,definition in keyed_rows(gear.get("sets",{})).items():
        name=definition.get("name",sid);desc=definition.get("description",definition.get("theme","A collection of complementary equipment."))
        visual=definition.get("icon_prompt") or icon_desc("item_set_description",name,desc)
        add(_entry("item-set",name,"icon",visual,lore_description=desc,id=sid))
    craft=read("crafting",{})
    if craft and craft.get("enabled",True):
        for category,key,template in (
            ("craft-station","stations","craft_station_description"),("craft-category","categories","craft_category_description"),
            ("recipe","recipes","recipe_description"),("socket","socket_types","socket_description"),
            ("component","components","component_description"),("enchantment","enchantments","enchantment_description")):
            for identifier,definition in keyed_rows(craft.get(key,{})).items():
                name=definition.get("name",identifier);desc=definition.get("description","")
                visual=definition.get("icon_prompt") or icon_desc(template,name,desc)
                add(_entry(category,name,"icon",visual,lore_description=desc,id=identifier))
                if category=="craft-station" and definition.get("background_prompt"):
                    add(_entry("craft-station-background",name,definition.get("background",reward_scene),definition["background_prompt"],id=identifier))
    resources=read("combat_resources",{})
    if resources and resources.get("enabled",True):
        for rid,definition in keyed_rows(resources.get("definitions",[])).items():
            name=definition.get("name",rid);desc=definition.get("description","")
            visual=definition.get("icon_prompt") or icon_desc("resource_description",name,desc)
            add(_entry("resource",name,"icon",visual,lore_description=desc,id=rid))
    summons=read("summons",{})
    if summons and summons.get("enabled",True) and summons.get("max_per_team",0)>0:
        for sid,definition in keyed_rows(summons.get("templates",[])).items():
            name=definition.get("name",sid);desc=definition.get("description","")
            visual=" ".join(x for x in (definition.get("portrait_hint",""),desc) if x)
            add(_entry("summon",name,"portrait",visual,lore_description=desc,id=sid))
            for skill in definition.get("skills",[]):
                if not isinstance(skill,dict) or not skill.get("id"):continue
                skill_name=skill.get("name",skill["id"])
                skill_prompt=skill.get("icon_prompt") or catalog_text("ability_description",name=skill_name,category=skill.get("category",""),description=skill.get("description",""))
                add(_entry("ability",skill_name,"icon",skill_prompt,id=skill["id"]))
    from .module_registry import public_module
    module=public_module(a.module_id)
    add(module_cover_spec(a.module_id))
    generation=read("generation",{})
    if generation.get("module_logo_prompt"):
        add(_entry("module-logo",module["name"]+" · emblem","icon",generation["module_logo_prompt"],id="logo"))
    # Authored network contacts and generic fleet classes are shared canonical
    # assets. Individual cover identities and customized owned vehicles are
    # intentionally not multiplied into this catalog.
    net=read("agent_network",{})
    if isinstance(net,dict) and net.get("enabled"):
        for contact in net.get("contacts",[]):
            name=contact["name"];desc=contact.get("description","")
            visual=" ".join(x for x in (contact.get("portrait_prompt",""),desc) if x)
            add(_entry("contact",name,"portrait",visual,id=contact["id"]))
    vc=read("world_rules",{}).get("expedition_vehicles",{})
    if generation.get("catalog_vehicle_types") and vc.get("enabled"):
        for vehicle in vc.get("types",[]):
            add(_entry("vehicle-type",vehicle["name"],default_scene,vehicle.get("portrait_prompt") or vehicle.get("description",""),id=vehicle["id"]))

    if generation.get("catalog_equipment_icons"):
        for id,definition in keyed_rows(read("equipment",[])).items():
            name=definition.get("name",id);desc=definition.get("icon_prompt") or definition.get("visual") or definition.get("description","")
            template=catalog_value("equipment_icon_description","")
            visual=substitute(template,name=name,description=str(desc)) if template else "A single abstract emblem for "+name+". "+str(desc)+" Symbolic natural feature motif, nonliteral, intact, no body part or injury."
            add(_entry("adaptation",name,"icon",visual,id=id))
    for category in ("mutation","colony","pact","relic","seal","implant"):
        for id,definition in catalog_value(category+"_art",{}).items():
            add(_entry(category,definition["name"],"icon",definition["prompt"],id=id))
    # Process and jurisdiction artwork derives from canonical authored IDs,
    # never from combat state, individual characters, durations or outcomes.
    processes=read("combat_rules",{}).get("processes",{})
    if isinstance(processes,dict) and processes.get("enabled",True):
        form_art=catalog_value("form_art",{});jurisdiction_art=catalog_value("jurisdiction_art",{})
        for form in processes.get("applications",[]):
            if isinstance(form,dict) and form.get("id"):
                add(_entry("form",form.get("name",form["id"]),"icon",form.get("icon_prompt") or form_art.get(form["id"],{}).get("prompt") or form.get("description","Original fictional application"),id=form["id"]))
        for jurisdiction in processes.get("jurisdictions",[]):
            if isinstance(jurisdiction,dict) and jurisdiction.get("id"):
                add(_entry("jurisdiction",jurisdiction.get("name",jurisdiction["id"]),"icon",jurisdiction.get("icon_prompt") or jurisdiction_art.get(jurisdiction["id"],{}).get("prompt") or jurisdiction.get("description","Fictional administrative jurisdiction"),id=jurisdiction["id"]))
    debate=read("combat_rules",{}).get("debate",{})
    if isinstance(debate,dict) and debate.get("enabled",True):
        for category,field in (("argument","argument_types"),("fallacy","fallacies"),("topic","topics")):
            artwork=catalog_value(category+"_art",{})
            for row in debate.get(field,[]):
                if isinstance(row,dict) and row.get("id"):
                    add(_entry(category,row.get("name",row["id"]),"icon",row.get("icon_prompt") or artwork.get(row["id"],{}).get("prompt") or row.get("description","Original abstract philosophical symbol"),id=row["id"]))
    for id,row in catalog_value("treatise_art",{}).items():
        add(_entry("treatise",row["name"],"icon",row["prompt"],id=id))
    patrons=read("patrons",{})
    if patrons.get("enabled"):
        for patron in patrons.get("patrons",[]):
            if isinstance(patron,dict) and patron.get("id"):
                name=patron.get("name",patron["id"]);desc=patron.get("description","")
                add(_entry("patron",name,"icon",patron.get("icon_prompt") or icon_desc("patron_description",name,desc),id=patron["id"]))
    return items


def _cache(db,owner):
    rows=db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND))
    result={}
    for e in rows:
        key=e.data.get("key")
        if isinstance(key,str) and (key not in result or (e.data.get("image") and not result[key].data.get("image"))):result[key]=e
    return result


def background_map(db,a,keys=None):
    """Active module art + private owner overrides. Private content never shares."""
    rows=_cache(db,a.id)
    if keys is not None:rows={k:e for k,e in rows.items() if k in keys}
    images={k:v["id"] for k,v in visible_shared(db,a,KIND,"background",keys=keys).items()}
    images.update({k:e.data["image"] for k,e in rows.items() if is_shared_id(e.data.get("image")) and shared_path(a.module_id,e.data["image"])})
    ids={e.data.get("image") for e in rows.values() if e.data.get("image") and not is_shared_id(e.data.get("image"))}
    if ids:
        media=set(db.scalars(select(Media.id).where(Media.owner==a.id,Media.id.in_(ids))))
        images.update({k:e.data["image"] for k,e in rows.items() if e.data.get("image") in media})
    return images


def background_for(db,a,key):
    if not key:return None
    return background_map(db,a).get(key)


def _bundled_asset(key):
    # Shared read-only module assets do not enter any user's media table.
    files=read("generation",{}).get("shared_assets",{})
    value=files.get(key) if isinstance(files,dict) else None
    if not isinstance(value,str) or not value:return None
    from pathlib import PurePosixPath
    relative=PurePosixPath(value)
    if relative.is_absolute() or ".." in relative.parts or "\\" in value:return None
    root=(module_path()/"assets").resolve();file=(root/value).resolve()
    if not file.is_relative_to(root) or not file.is_file() or file.suffix.lower() not in (".png",".jpg",".jpeg",".webp",".svg"):return None
    from urllib.parse import quote
    return f"/api/modules/{active_module_id()}/assets/"+quote(value,safe="/")


def _pending(db,a,items,snapshots,signatures):
    pending=shared_pending(db,KIND,a.module_id,signatures)
    if "building_background" not in snapshots:return pending
    from .art_direction import has_variant_preferences
    desired=snapshots["building_background"]
    if has_variant_preferences(desired):return pending
    for key,row in shared_pending(db,KIND,a.module_id).items():
        if key not in items or items[key].get("category")!="building" or key in pending:continue
        other=row.data.get("generation",{}).get("settings",{})
        if not has_variant_preferences(other) and all(desired.get(k)==other.get(k) for k in ("comfy_mode","_artstyle")):
            pending[key]=row
    return pending


def _status(db,a,items=None,rows=None,keys=None):
    if items is None:items=catalog(db,a)
    if rows is None:rows=_cache(db,a.id)
    images=background_map(db,a,keys=keys)
    result=[]
    counts=dict(total=len(items),ready=0,missing=0,queued=0,running=0,failed=0)
    categories={k:dict(total=0,ready=0,missing=0,queued=0,running=0,failed=0) for k in (*CATEGORIES,*[c for c in ALL_CATEGORIES if c not in CATEGORIES and any(x["category"]==c for x in items.values())])}
    module_id=active_module_id();total_bytes=0;sized={}
    shared=visible_shared(db,a,KIND,"background",keys=keys)
    language=_lore_language(a.settings)
    shared_text={} if current_pack() else shared_lore(module_id,language)
    snapshots=_snapshots(a,items)
    signatures=_signature_map(items,snapshots)
    pending=_pending(db,a,items,snapshots,signatures) if not read("generation",{}).get("disable_shared_generation",False) else {}
    for k,item in items.items():
        row=rows.get(k);g=row.data.get("generation",{}) if row else {}
        status=g.get("status","missing");img=images.get(k);bundled_url=_bundled_asset(k)
        shared_meta=shared.get(k,{}) if is_shared_id(img) else {}
        if is_shared_id(img) and shared_meta.get("id")!=img:
            shared_meta=next((v for v in shared_variants("background",k,module_id) if v.get("id")==img),{})
        manual=bool(row and row.data.get("manual"))
        canonical=canonical_background(item)
        active_pending=pending.get(k) if canonical else None
        if active_pending is not None and not manual:
            g=active_pending.data.get("generation",{});status=g.get("status","queued")
        elif shared_meta and not manual and status not in ("queued","running","failed","paused"):
            g={**g,**shared_meta};status="complete"
        elif shared_meta and not manual and row and row.data.get("shared") and status=="failed" and shared_meta.get("created",0)>g.get("updated",0):
            # Another account may have generated a usable shared result.
            g={**g,**shared_meta};status="complete"
        if status in ("cancelled","complete") and not img:status="missing"
        if status=="cancelled" and img:status="complete"
        if bundled_url and not img and status=="missing":status="complete"
        group=categories[item["category"]];group["total"]+=1
        if img or bundled_url:counts["ready"]+=1;group["ready"]+=1
        if status in ("queued","running","failed"):counts[status]+=1;group[status]+=1
        elif status=="paused":counts.setdefault("paused",0);counts["paused"]+=1;group.setdefault("paused",0);group["paused"]+=1
        elif not img and not bundled_url:counts["missing"]+=1;group["missing"]+=1
        size=0
        if shared_meta:size=int(shared_meta.get("bytes",0))
        elif img:
            if img not in sized:
                size=0
                for thumb in (False,True):
                    path=media_path(a.id,img,thumb)
                    if path is not None:
                        try:size+=path.stat().st_size
                        except OSError:pass
                sized[img]=size;total_bytes+=size
            size=sized[img]
        from .shared_assets import _safe_metadata
        generation_settings=_safe_metadata(g.get("settings",{}))
        prompt=shared_meta.get("prompt") or (row.data.get("prompt") if row else None)
        if prompt and not shared_meta and not manual:prompt=g.get("metadata",{}).get("prompt") or compose_prompt(g.get("settings",a.settings),background_category(item),prompt)["prompt"]
        lore_enabled=item["category"] in LORE_TYPES
        private_text=(row.data.get("lore",{}) or {}).get(language,{}) if row else {}
        lore_record=private_text or shared_text.get(k,{})
        lore_status=g.get("lore_status","missing") if g.get("lore_language")==language else "missing"
        if lore_record and lore_status not in ("queued","running","failed"):lore_status="complete"
        description_ai=str(lore_record.get("description",""))[:1200]
        result.append({k2:v for k2,v in item.items() if k2!="spec"}|{"image":img,"status":status,
                      "lore_enabled":lore_enabled,"lore_status":lore_status,"description_status":lore_status,"description_ai":description_ai,
                      "lore_language":language,"lore_error":str(g.get("lore_error") or "")[:800] if g.get("lore_language")==language else "",
                      "step":g.get("step"),"error":str(g.get("error") or "")[:800],"mode":g.get("mode"),
                      "width":g.get("width"),"height":g.get("height"),"module_id":module_id,"manual":manual,
                      "prompt":prompt or compose_prompt(snapshots[background_category(item)],background_category(item),prompt_for(item))["prompt"],"seed":shared_meta.get("seed",row.data.get("seed") if row else None),
                      "settings":generation_settings,"style_id":shared_meta.get("style_id") or g.get("metadata",{}).get("artstyle"),"seconds":shared_meta.get("seconds",g.get("seconds")),"bytes":size,"bundled_url":bundled_url,
                      "shared":bool(shared_meta or bundled_url),"share_on_generate":canonical})
    max_pending=min(MAX_PENDING,flux.queue_limit(a.settings))
    counts["capacity"]=max(0,max_pending-sum(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in rows.values()))
    from .art_direction import bulk_plan_status
    return {**counts,"bulk_plan":bulk_plan_status(db,a,"background"),"items":result,"categories":categories,"max_pending":max_pending,"module_id":module_id,"bytes":shared_bytes(module_id),"private_bytes":total_bytes}


def prompt_for(item):
    category=item["category"];label=item["label"];description=item["description"]
    if category=="building":
        from .prompts import definitions
        if definitions().get("building_art"):
            return ("WORLDBOUND SETTLEMENT BUILDING. "+render("building_art",label=label,description=description))[:1800]
        return ("WORLDBOUND SETTLEMENT BUILDING. A single recognizable "+label+
                ". "+description+" Center the specified facility in a wide landscape composition. For an exterior, show the complete structure and surrounding ground for scale; for an interior, show the readable room layout. Distinct architecture, no lettering, no interface, no collage.")[:1800]
    if category=="form":
        from .prompts import definitions
        if definitions().get("form_portrait"):return render("form_portrait",label=label,description=description)[:1600]
    if category in ICON_TYPES:
        from .asset_prompt_quality import final_text
        return final_text(render("icon",category=category,label=label,description=description))[:1600]
    if category=="vehicle-type":
        from .prompts import definitions
        if definitions().get("vehicle_type_portrait"):return render("vehicle_type_portrait",label=label,description=description)[:1800]
        return ("WORLDBOUND LOCATION BACKGROUND. One complete centered fictional vehicle "+label+". "+description+" Wide three-quarter environmental view, no lettering.")[:1800]
    if category in PORTRAIT_TYPES:
        from .prompts import definitions
        if category=="contact":
            if definitions().get("contact_portrait"):return render("contact_portrait",label=label,description=description)[:1800]
            return render("enemy_fallback",name=label,archetype=description)[:1800]
        if definitions().get("summon_portrait"):return render("summon_portrait",label=label,description=description)[:1800]
        return render("enemy_fallback",name=label,archetype=description)[:1800]
    from .prompts import catalog_scene
    scene=catalog_scene(item["scene"],str(item["scene"])[:40])
    from .asset_prompt_quality import background_values,final_text
    if category=="reward":return final_text(render("reward_background",label=label,description=description))[:1800]
    scene,description=background_values(scene,description,label)
    # End at a sentence boundary whenever an unusually long custom story
    # would exceed the original prompt budget; don't cut framing in half.
    result=final_text(render("location_background",category=category,label=label,scene=scene,description=description))
    if len(result)>1800:
        last=result.rfind(". ",0,1800)
        return result[:last+1] if last>400 else result[:1800]
    return result


def _lore_language(settings):
    lang=str(settings.get("bio_language","en") or "en")
    return lang if lang in ("en","de","fr","es","it","pt","pl","nl") else "en"


def lore_prompts(item,language):
    from .prompts import definitions
    langs={"en":"English","de":"German","fr":"French","es":"Spanish","it":"Italian","pt":"Portuguese","pl":"Polish","nl":"Dutch"}
    facts={"label":item["label"],"name":item["label"],"category":item["category"],"description":item.get("lore_description") or item.get("description","")}
    p=definitions()
    return (render("asset_lore_system") if p.get("asset_lore_system") else render("item_system"),
            render("asset_lore_user" if p.get("asset_lore_user") else "item_user",language=langs.get(language,"English"),facts=json.dumps(facts,ensure_ascii=False)))


def lore_graph(settings,item,attempt=0,truncated=False):
    language=item.get("generation",{}).get("lore_language") or _lore_language(settings)
    system,user=lore_prompts(item,language)
    from .llm_management import llm_params,profile_name,preferences
    facts={"label":item["label"],"name":item["label"],"category":item["category"],"description":item.get("lore_description") or item.get("description","")}
    templates=preferences(settings)["templates"]
    template_id="faction" if item.get("category")=="faction" and "faction" in templates else "npc" if item.get("category")=="summon" and "npc" in templates else "catalog"
    p=llm_params(settings,system,user,(int(item["seed"])+10001)%2147483648,template_id=template_id,values={"language":language,"facts":json.dumps(facts,ensure_ascii=False)},attempt=attempt,token_cap=None if truncated else 512,truncated=truncated)
    name=profile_name(settings)
    profile,graph,digest=profile_graph(name,settings.get("workflow_overrides",{}).get(name),p)
    if profile["kind"]!="bio":raise WorkflowError("Wrong catalog description workflow")
    return name,profile,graph,digest


def _settings(a,width,icon_size=None,category="battle_background",overrides=None):
    s=normalize_generation_settings(a.settings)
    keys=("comfy_mode","comfy_url","portrait_profile","model","clip_l","t5","vae","steps","guidance","lora","lora_strength","workflow_overrides","bio_profile","llm_model","llm_context_size","llm_gpu_layers","llm_keep_gpu_loaded","temperature","max_tokens","bio_language","art_direction","flux_config","llm","_installation_art_rules")
    out={k:copy.deepcopy(s[k]) for k in keys if k in s}
    out.update(width=icon_size or width,height=icon_size or width*9//16)
    settings=image_settings(out,category,overrides=overrides)
    if "output_format" not in settings.get("_explicit_flux_params",[]):
        kind="portrait" if category=="reusable_opponent" else "icon" if icon_size else "background"
        settings["output_format"]=read("generation",{}).get("image_formats",{}).get(kind,"jpeg")
    return settings

def _snapshots(a,items,width=None,icon_size=None,overrides=None):
    sizes=a.settings.get("asset_queue_sizes",{})
    width=width or sizes.get("width",768);icon_size=icon_size or sizes.get("icon_size",256)
    result={}
    for item in items.values():
        category=background_category(item)
        if category not in result:result[category]=_settings(a,width,icon_size if item["category"] in SQUARE_TYPES else None,category,overrides)
    return result

def _signature_map(items,snapshots):
    signatures={k:signature_for(v) for k,v in snapshots.items()}
    return {k:signatures[background_category(item)] for k,item in items.items()}

def graph_for(s,data):
    category=background_category(data)
    if not s.get("_art_direction_snapshot"):s=image_settings(s,category)
    from .art_direction import for_subject
    from .art_rules import asset_scope
    s=for_subject(s,asset_scope(data))
    # Copy before adding negatives; persisted settings remain the raw snapshot.
    s=dict(s);composition=generation_prompt(s,category,data["prompt"])
    return flux.image_graph(s,composition["prompt"],int(data["seed"]),composed=True)

def _client(s):return flux.image_client(s)


class AssetImage(BaseModel):
    key:str=Field(max_length=220)
    media_id:str=Field(max_length=64)

@router.put("/image")
def assign_image(options:AssetImage,db=Depends(get_db),a:Account=Depends(account),compact:bool=False):
    """Attach an existing owner-uploaded image. Shared media cannot be claimed."""
    with gear_lock:
        item=catalog(db,a).get(options.key);m=db.get(Media,options.media_id)
        if not item or not m or m.owner!=a.id:raise HTTPException(404,"Unknown asset or image")
        row=_cache(db,a.id).get(options.key)
        if row and row.data.get("generation",{}).get("status") in ("queued","running","paused"):
            raise HTTPException(409,"Wait for or cancel queued generation before uploading replacement")
        data={**item,"module_id":active_module_id(),"image":m.id,"manual":True,"variants":remember_variant(row.data) if row else [],"lore":row.data.get("lore",{}) if row else {},
              "generation":{"status":"complete","step":"manual upload","mode":"manual","width":m.width,"height":m.height}}
        if row:row.data=data
        else:db.add(Entry(owner=a.id,kind=KIND,name=options.key,data=data))
        db.commit()
        if compact:return {"key":options.key,"image":m.id,"manual":True,"status":"complete"}
        return _status(db,a)


class QueueOptions(BaseModel):
    continue_all:bool=False
    keys:list[str]|None=Field(default=None,max_length=20000)
    width:int=768
    icon_size:int=256
    retry_failed:bool=False
    regenerate:bool=False
    restart_unfinished:bool=False
    replace_manual:bool=False
    lore_only:bool=False
    include_lore:bool=False
    style_id:str|None=None
    prompt_overrides:dict=Field(default_factory=dict)


@router.get("")
def preview(db=Depends(get_db),a:Account=Depends(account)):
    return _status(db,a)


@router.get("/buildings")
def building_assets(db=Depends(get_db),a:Account=Depends(account)):
    """Compact status for the optional Settlement screen; same queue and upload API."""
    items=building_catalog()
    status=_status(db,a,items=items,keys=set(items))
    return {**status,"assets":{x["key"]:x["image"] for x in status["items"] if x.get("image")}}


@router.get("/map")
def asset_map(db=Depends(get_db),a:Account=Depends(account)):
    """Compact owner-local lookup for application-wide icon rendering."""
    lang=_lore_language(a.settings)
    descriptions={} if current_pack() else {k:v["description"] for k,v in shared_lore(a.module_id,lang).items()}
    for key,row in _cache(db,a.id).items():
        local=(row.data.get("lore",{}) or {}).get(lang,{})
        if isinstance(local.get("description"),str):descriptions[key]=local["description"][:1200]
    return {"assets":background_map(db,a),"shared":{k:_bundled_asset(k) for k in read("generation",{}).get("shared_assets",{}) if _bundled_asset(k)},
            "descriptions":descriptions,"lore_language":lang}


@router.post("/queue")
def queue(options:QueueOptions=QueueOptions(),db=Depends(get_db),a:Account=Depends(account),compact:bool=False):
    try:
        if options.continue_all:
            from .art_direction import start_bulk_plan
            return start_bulk_plan("background",options,db,a,summary=compact)
        return queue_impl(options,db,a,summary=compact)
    except ValueError as exc:raise HTTPException(422,str(exc)[:800])

def queue_impl(options,db,a,*,plan_settings=None,batch_id=None,summary=False):
    if options.width not in (512,768,1024):raise HTTPException(422,"Choose a supported landscape resolution")
    if options.icon_size not in (128,256,384):raise HTTPException(422,"Choose a supported icon resolution")
    if options.regenerate and not options.keys:raise HTTPException(422,"Select specific images to regenerate")
    if options.prompt_overrides.get("manual_prompt") and len(options.keys or [])!=1:raise HTTPException(422,"Manual prompt override requires exactly one asset")
    overrides={**options.prompt_overrides,**({"style_id":options.style_id} if options.style_id else {})}
    with gear_lock:
        db.refresh(a)
        items=catalog(db,a);rows=_cache(db,a.id)
        from types import SimpleNamespace
        if plan_settings is None:a.settings={**a.settings,"asset_queue_sizes":{"width":options.width,"icon_size":options.icon_size}}
        profile=a if plan_settings is None else SimpleNamespace(settings=plan_settings,module_id=a.module_id)
        snapshots=_snapshots(profile,items,options.width,options.icon_size,overrides);signatures=_signature_map(items,snapshots)
        images=background_map(db,a);pending=_pending(db,a,items,snapshots,signatures)
        keys=list(dict.fromkeys(options.keys)) if options.keys is not None else list(items)
        if any(k not in items for k in keys):raise HTTPException(404,"Unknown location background")
        capacity=max(0,min(MAX_PENDING,flux.queue_limit(profile.settings))-sum(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in rows.values()))
        added=0;added_keys=[];blocked_keys=[];language=_lore_language(profile.settings);shared_text=shared_lore(a.module_id,language)
        if options.lore_only and options.keys and any(items[k]["category"] not in LORE_TYPES for k in keys):
            raise HTTPException(422,"Selected assets do not support generated descriptions")
        for key in keys:
            if added>=capacity:break
            item=items[key];e=rows.get(key);old=e.data if e else {};oldgen=old.get("generation",{})
            s=copy.deepcopy(snapshots[background_category(item)])
            from .art_direction import for_subject
            from .art_rules import asset_scope
            s=for_subject(s,asset_scope(item))
            status=oldgen.get("status")
            if status in ("queued","running","paused"):continue
            canonical=canonical_background(item)
            if canonical and key in pending:blocked_keys.append(key);continue
            # AI flavor text is independent from the image. Never replace
            # a manual upload when the user requested lore only.
            local=(old.get("lore",{}) or {}).get(language,{})
            existing_lore=local or (shared_text.get(key,{}) if canonical else {})
            want_lore=(item["category"] in LORE_TYPES and (options.lore_only or options.include_lore or
                        (options.retry_failed and oldgen.get("task") in ("lore","both"))))
            need_lore=want_lore and (not existing_lore or options.regenerate or
                       (options.retry_failed and oldgen.get("lore_status")=="failed"))
            retry_image=options.retry_failed and status=="failed" and oldgen.get("task","image")!="lore" and not oldgen.get("image_done")
            need_image=not options.lore_only and (not old.get("manual") or options.replace_manual) and (
                options.regenerate or retry_image or (key not in images and not _bundled_asset(key)))
            if status=="failed" and not options.retry_failed and not options.regenerate and not options.lore_only:continue
            if not need_lore and not need_image:continue
            # Explicit new art uses a new seed, normal missing work stable;
            # retries preserve the requested visual variation and old image.
            seed=secrets.randbelow(2147483648) if options.regenerate or s.get("seed_mode")=="random" else old.get("seed",int.from_bytes(hashlib.sha256(key.encode()).digest()[:4],"big")%2147483648)
            rejected_seed=profile.settings.get("_preview_rejected_seeds",{}).get("background",{}).get(key)
            if type(rejected_seed) is int and s.get("seed_mode")!="fixed":seed=rejected_seed;s["_random_image_seed"]=rejected_seed
            data={**item,"prompt":prompt_for(item),"seed":seed,"image":images.get(key),"manual":bool(old.get("manual")),
                  "lore":old.get("lore",{}),"variants":remember_variant(old),"module_id":active_module_id(),"shared":canonical,**({"content_pack":copy.deepcopy(current_pack())} if current_pack() else {}),
                  "regenerate_shared":bool(need_image and (options.regenerate or old.get("regenerate_shared")))}
            task="both" if need_image and need_lore else "lore" if need_lore else "image"
            gen={"status":"queued","step":"waiting","task":task,"settings":s,"mode":s.get("comfy_mode","mock"),"width":s["width"],"height":s["height"],
                 "signature":signatures[key],"batch_id":batch_id,"image_done":not need_image,"lore_language":language,"lore_status":"queued" if need_lore else ("complete" if existing_lore else "missing"),
                 "regenerate_lore":bool(need_lore and (options.regenerate or oldgen.get("regenerate_lore")))}
            if (not options.regenerate and not options.restart_unfinished and oldgen.get("settings")==s
                and status=="failed" and "Timed out" in str(oldgen.get("error",""))):
                if need_image and oldgen.get("prompt_id") and old.get("prompt")==data["prompt"]:gen["prompt_id"]=oldgen["prompt_id"]
                if need_lore and oldgen.get("lore_prompt_id") and oldgen.get("lore_language")==language:gen["lore_prompt_id"]=oldgen["lore_prompt_id"]
            data["generation"]=gen
            if e:e.data=data
            else:db.add(Entry(owner=a.id,kind=KIND,name=key,data=data))
            added+=1;added_keys.append(key)
        db.commit()
        result={"added":added,"added_keys":added_keys,"blocked_keys":blocked_keys}
        return result if summary else {**_status(db,a),**result}


@router.post("/cancel")
def cancel(db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        count=0
        for e in _cache(db,a.id).values():
            g=e.data.get("generation",{})
            if g.get("status") in ("queued","paused"):
                e.data={**e.data,"generation":{**g,"status":"cancelled","step":"cancelled",**({"lore_status":"cancelled"} if g.get("task") in ("lore","both") else {})}}
                count+=1
        from .art_direction import cancel_master_namespace
        cancel_master_namespace(db,a,"background")
        db.commit();return {**_status(db,a),"cancelled":count}


def _get(db,id):
    e=db.get(Entry,id)
    return e if e and e.kind==KIND else None


def _write(db,e,patch=None,fields=None):
    d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
    g.update(patch or {});g["updated"]=time.time();d["generation"]=g;d.update(fields or {})
    e.data=d;db.commit()


def _update(id,patch=None,fields=None):
    with gear_lock,Session() as db:
        e=_get(db,id)
        if not e:return False
        _write(db,e,patch,fields);return True


def resume_backgrounds():
    with gear_lock,Session() as db:
        for e in db.scalars(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="running")):
            d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
            if g.get("submitting"):g.update(status="failed",step="failed",error="Generation stopped during submission. Retry explicitly.",submitting=False)
            else:g.update(status="queued",step="resuming",error=None)
            d["generation"]=g;e.data=d
        db.commit()


def claim_background():
    from .art_direction import fill_plan
    fill_plan("background",Session)
    with gear_lock,Session() as db:
        e=db.scalar(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="queued")
                    .order_by(Entry.created,Entry.id).limit(1))
        if not e:return None
        a=db.get(Account,e.owner)
        if not a:return None
        from .module_registry import valid_module
        if not valid_module(a.module_id):
            _write(db,e,{"status":"failed","step":"failed","error":"Required module unavailable or invalid"})
            return None
        with module_scope(a.module_id):
            if e.data.get("shared") and not canonical_background(e.data):
                _write(db,e,{"status":"failed","step":"failed","error":"Shared asset definition no longer canonical"})
                return None
            g=e.data.get("generation",{})
            task=g.get("task","image")
            if e.data.get("shared") and task in ("image","both") and not e.data.get("regenerate_shared"):
                existing=find_variant("background",e.data.get("key"),g.get("signature"),a.module_id,allow_legacy=not g.get("signature"))
                if existing:
                    if task=="image":
                        _write(db,e,{"status":"complete","step":"existing module asset","error":None},{"image":existing["id"],"manual":False})
                        return None
                    _write(db,e,{"task":"lore","image_done":True},{"image":existing["id"],"manual":False})
                    g=e.data.get("generation",{});task="lore"
            if e.data.get("shared") and task in ("lore","both") and not g.get("regenerate_lore"):
                existing_lore=shared_lore(a.module_id,g.get("lore_language","en")).get(e.data.get("key"))
                if existing_lore:
                    if task=="lore":
                        _write(db,e,{"status":"complete","step":"existing module description","error":None,"lore_status":"complete"})
                        return None
                    _write(db,e,{"task":"image","lore_status":"complete"})
                    g=e.data.get("generation",{})
            settings=g.get("settings") or (_settings(a,768,int(g.get("width",256)),background_category(e.data)) if e.data.get("category") in SQUARE_TYPES else _settings(a,int(g.get("width",768)),None,background_category(e.data)))
            # Jobs waiting across an application upgrade use the improved framing;
            # never change an already-submitted prompt or its resumable remote ID.
            fields={"prompt":prompt_for(e.data)} if e.data.get("category") in SQUARE_TYPES and not g.get("prompt_id") else None
            _write(db,e,{"status":"running","step":"starting","error":None,"settings":settings,"mode":settings.get("comfy_mode","mock")},fields)
        return e.id


async def execute_background(id):
    with Session() as db:
        e=_get(db,id)
        if not e:return
        a=db.get(Account,e.owner)
        if not a:return
        module_id=a.module_id;pack=copy.deepcopy(e.data.get("content_pack") or {})
    try:
        from .module_registry import valid_module
        if not valid_module(module_id):raise WorkflowError("Required module unavailable or invalid")
        with module_scope(module_id,pack):
            await _execute_background(id)
    except asyncio.CancelledError:raise
    except Exception as exc:
        _update(id,{"status":"failed","step":"failed","error":str(exc)[:2000],"submitting":False,"lore_status":"failed","lore_error":str(exc)[:800]})


async def _execute_background(id):
    try:
        with gear_lock,Session() as db:
            e=_get(db,id)
            if not e:return
            data=copy.deepcopy(e.data);owner=e.owner
        gen=data["generation"];s=gen["settings"];cl=_client(s);started=time.monotonic()
        task=gen.get("task","image")
        if task in ("image","both") and not gen.get("image_done"):
            name,p,graph,digest=graph_for(s,data)
            metadata=gen.get("metadata") if gen.get("prompt_id") else None
            if metadata is None:metadata=flux.graph_metadata(p,graph,s)
            _update(id,{"step":"validating","profile":name,"hash":digest,"metadata":metadata})
            if gen.get("submitting") and not gen.get("prompt_id"):gen["prompt_id_submitting"]=True
            def persist(patch,step):
                _update(id,{**patch,"step":step,"submitting":patch.get("prompt_id_submitting",False)})
            outputs=await flux.wait_image(cl,graph,s,gen,pid_key="prompt_id",persist=persist,progress=lambda step:_update(id,{"step":step}))
            raw=await flux.download_image(cl,extract_output(outputs,p),s)
            release=await flux.release_after_image(cl,s)
            with gear_lock,Session() as db:
                e=_get(db,id)
                if not e:return
                # Every successful regeneration gets a fresh media ID so existing
                # battle snapshots continue to reference their original backdrop.
                if data.get("shared") and canonical_background(data):
                    mid=store_shared(active_module_id(),"background",data["key"],raw,{"prompt":metadata.get("prompt") or compose_prompt(s,background_category(data),data["prompt"])["prompt"],"seed":metadata["seed"],"style_id":metadata.get("artstyle"),"signature":settings_signature(s),"family":"configured" if gen.get("signature") else "legacy","seconds":round(time.monotonic()-started,3),
                            "settings":{**s,**(metadata.get("parameters") or {})},"mode":s.get("comfy_mode","mock"),"profile":name,"hash":digest,"workflow_sha256":metadata.get("workflow_sha256"),
                            "format":s.get("output_format","jpeg")})
                else:mid=store_image(db,owner,raw,("icon-" if data.get("category") in ICON_TYPES else "location-")+id+".jpg",quality=s.get("jpeg_quality",80),format=s.get("output_format","jpeg"),compression=s.get("image_compression",True))
                _write(db,e,{"status":"running" if task=="both" else "complete","step":"image complete" if task=="both" else "complete","image_done":True,"error":None,"submitting":False,
                             "seconds":round(time.monotonic()-started,3),"metadata":metadata,"model_release":release},{"image":mid,"manual":False})
        if task in ("lore","both"):
            await _execute_lore(id,data,s,cl)
    except asyncio.CancelledError:raise
    except Exception as e:
        patch={"status":"failed","step":"failed","error":str(e)[:2000],"submitting":False}
        if locals().get("task") in ("lore","both"):patch.update(lore_status="failed",lore_error=str(e)[:800])
        _update(id,patch)


async def _execute_lore(id,data,s,cl):
    from .gear_generation import parse_description
    gen=data["generation"];language=gen.get("lore_language") or _lore_language(s)
    _update(id,{"step":"description: starting","lore_status":"running","lore_error":None})
    from .llm_management import retry_count,timeout,description_result,fallback_enabled,likely_truncated,extract_metrics
    from .generation_timing import begin_phase
    begin_phase("text",s)
    attempts=retry_count(s)
    if isinstance(cl,ComfyClient):cl=ComfyClient(cl.url,timeout=timeout(s))
    truncated=False;fallback=False
    for attempt in range(attempts):
        name,p,graph,digest=lore_graph(s,data,attempt,truncated);pid=gen.get("lore_prompt_id") if attempt==0 else None
        if not pid:
            errors=validate_graph(graph,await cl.objects())
            if errors:raise WorkflowError("; ".join(errors)[:2000])
            _update(id,{"step":"description: submitting","submitting":True,"lore_profile":name,"lore_hash":digest})
            pid=await cl.submit(graph)
            _update(id,{"lore_prompt_id":pid,"step":"description: submitted","submitting":False})
        output=await cl.wait(pid,lambda step:_update(id,{"step":"description: "+step}))
        raw=extract_output(output,p)
        try:description=description_result(raw)
        except Exception:
            truncated=likely_truncated(raw,extract_metrics(output,p))
            _update(id,{"lore_prompt_id":None,"step":"description: invalid JSON, retrying"})
            if attempt==attempts-1:
                if not fallback_enabled(s):raise WorkflowError("LLM output did not match catalog description schema")
                from .narrative_text import fallback_description
                description=fallback_description(language,data["label"]);fallback=True
            else:continue
        with gear_lock,Session() as db:
            e=_get(db,id)
            if not e:return
            fields={}
            if data.get("shared") and canonical_background(data):
                store_shared_lore(active_module_id(),data["key"],language,description,"fallback" if fallback else s.get("comfy_mode","mock"))
            else:
                local=dict(e.data.get("lore",{}));local[language]={"description":description,"mode":"fallback" if fallback else s.get("comfy_mode","mock"),"created":time.time()};fields["lore"]=local
            _write(db,e,{"status":"complete","step":"complete","lore_status":"complete","lore_error":None,"submitting":False,"lore_fallback":fallback},fields)
        return


def portable_background(data,media_ids):
    if not isinstance(data,dict):raise ValueError("Invalid location background")
    category=data.get("category");spec=data.get("spec")
    if category not in ALL_CATEGORIES or not isinstance(spec,dict):raise ValueError("Invalid location background category")
    fields={"generic":["scene"],"campaign":["mission_id"],"boss":["boss_id"],"raid":["raid_id","stage_id"],"reward":["group","id"],**{k:["id"] for k in ALL_CATEGORIES if k not in ("generic","campaign","boss","raid","reward")}}[category]
    spec={k:spec.get(k) for k in fields}
    if any(not isinstance(v,str) or not v or len(v)>(180 if category=="group" else 100) for v in spec.values()):raise ValueError("Invalid location background key")
    if category=="generic" and spec["scene"] not in catalog_value("scenes"):raise ValueError("Unknown generic location")
    if category=="reward" and spec["group"] not in catalog_value("reward_headers"):raise ValueError("Unknown reward background group")
    if category=="building" and scene_key(category,spec) not in building_catalog():raise ValueError("Unknown settlement building")
    if category=="contact" and not any(x["id"]==spec["id"] for x in read("agent_network",{}).get("contacts",[])):raise ValueError("Unknown network contact")
    if category=="vehicle-type" and (not read("generation",{}).get("catalog_vehicle_types") or not any(x["id"]==spec["id"] for x in read("world_rules",{}).get("expedition_vehicles",{}).get("types",[]))):raise ValueError("Unknown canonical vehicle type")
    if category in ("form","jurisdiction"):
        definitions=read("combat_rules",{}).get("processes",{}).get("applications" if category=="form" else "jurisdictions",[])
        if not any(x["id"]==spec["id"] for x in definitions):raise ValueError("Unknown canonical administrative asset")
    if category in ("seal","implant") and spec["id"] not in catalog_value(category+"_art",{}):raise ValueError("Unknown canonical icon")
    if category in ("argument","fallacy","topic"):
        field={"argument":"argument_types","fallacy":"fallacies","topic":"topics"}[category]
        if not any(x["id"]==spec["id"] for x in read("combat_rules",{}).get("debate",{}).get(field,[])):raise ValueError("Unknown canonical debate asset")
    if category=="treatise" and spec["id"] not in catalog_value("treatise_art",{}):raise ValueError("Unknown canonical treatise")
    if category=="mission-icon" and not any(m["id"]==spec["id"] for c in read("campaign",[]) for m in c.get("missions",[])):raise ValueError("Unknown canonical mission icon")
    key=scene_key(category,spec)
    if key!=data.get("key"):raise ValueError("Location background key mismatch")
    image=data.get("image")
    if image and (not isinstance(image,str) or image not in media_ids) and not (is_shared_id(image) and shared_path(active_module_id(),image)):image=None
    gen=data.get("generation",{}) if isinstance(data.get("generation"),dict) else {}
    newgen={"status":"complete" if image else "cancelled","step":"imported" if image else "waiting for explicit generation"}
    if gen.get("mode") in ("mock","live","manual"):newgen["mode"]=gen["mode"]
    if category in SQUARE_TYPES and gen.get("width") in (128,256,384):newgen.update(width=gen["width"],height=gen["width"])
    elif category not in SQUARE_TYPES and gen.get("width") in (512,768,1024):newgen.update(width=gen["width"],height=gen["width"]*9//16)
    seed=data.get("seed",0)
    if type(seed) is not int or not 0<=seed<2147483648:seed=0
    local={}
    raw_lore=data.get("lore",{})
    if isinstance(raw_lore,dict):
        for lang,row in raw_lore.items():
            if lang in ("en","de","fr","es","it","pt","pl","nl") and isinstance(row,dict) and isinstance(row.get("description"),str) and 1<=len(row["description"])<=1200:
                local[lang]={"description":row["description"],"mode":str(row.get("mode",""))[:20]}
    return {"key":key,"category":category,"label":str(data.get("label","Location"))[:200],"scene":str(data.get("scene","warehouse"))[:40],"lore":local,"lore_description":str(data.get("lore_description",""))[:1200],
            "description":str(data.get("description",""))[:700],"asset_type":"icon" if category in ICON_TYPES else ("portrait" if category in PORTRAIT_TYPES else "background"),"spec":spec,"seed":seed,"image":image,"manual":bool(data.get("manual") and image),"prompt":str(data.get("prompt",""))[:3000],"module_id":active_module_id(),"shared":bool(is_shared_id(image)),"variants":portable_variant_history(data,media_ids),"generation":newgen}


def remap_background_key(data):
    data["key"]=scene_key(data["category"],data["spec"])
    return data["key"]
