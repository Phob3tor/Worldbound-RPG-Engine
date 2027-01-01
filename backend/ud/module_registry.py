"""Filesystem-discovered, non-executable and cached module manifests."""
from __future__ import annotations
import copy
import json
import math
import re
from string import Template
from pathlib import Path
from threading import RLock
from .config import MODULES
from . import __version__
from .module_economy import validate_economy
from .world_validation import validate_world

DEFAULT_MODULE = "underworld-dynasty"
ID = re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
VERSION = re.compile(r"^\d+\.\d+\.\d+$")
MAX_FILE = 8 * 1024 * 1024
MAX_MODULE = 64 * 1024 * 1024
REQUIRED = {"classes", "abilities", "status_effects", "rarity", "appearance", "names", "balancing",
            "equipment", "campaign", "bosses", "raids", "synergies", "talents", "damage_types",
            "factions", "gear_rules", "world_rules", "prompts", "generation", "progression", "market"}
SUPPORTED_OPS = {"damage", "status", "heal", "shield", "cleanse", "dispel", "revive", "ap", "drain_ap",
                 "passive_mod", "passive_type", "counter", "survive", "round_heal", "opening_shield",
                 "kill_ap", "team_attack", "passive_reflect", "resource", "drain_resource", "transfer_resource", "summon", "mimic", "extra_action", "shapeshift"}
PASSIVE_OPS = {"passive_mod", "passive_type", "counter", "survive", "round_heal",
               "opening_shield", "kill_ap", "team_attack", "passive_reflect"}
TARGETS = {"self", "ally", "all_allies", "random_allies", "enemy", "all_enemies", "random_enemies"}
CATEGORIES = {"direct", "area", "dot", "control", "buff", "debuff", "support", "passive"}
ATTRS = {"strength", "vitality", "agility", "dexterity", "intelligence", "perception", "charisma", "endurance", "willpower"}
MODS = {"hp","attack","defense","initiative","accuracy","evasion","crit","crit_damage","status_accuracy","status_resistance","resistance","damage_taken","healing","ap"}
_lock = RLock()
_catalog = None

def fail(message):
    raise ValueError(message)

def require(condition, message):
    if not condition: fail(message)

def safe_path(root: Path, value: str, suffixes=None) -> Path:
    require(isinstance(value, str) and 0 < len(value) <= 300 and "\\" not in value, "Invalid module path")
    path = Path(value)
    require(not path.is_absolute() and ".." not in path.parts, "Unsafe module path: " + value)
    result = (root / path).resolve()
    require(result.is_relative_to(root.resolve()) and result.is_file(), "Missing or unsafe module file: " + value)
    require(not suffixes or result.suffix.lower() in suffixes, "Unsupported file: " + value)
    return result

def _pairs(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result, "Duplicate JSON key: " + k)
        result[k] = v
    return result

def load_json(path: Path):
    require(path.stat().st_size <= MAX_FILE, "Oversized JSON: " + path.name)
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs,
                      parse_constant=lambda v: fail("Non-finite JSON value: " + v))

def number(x, low, high, label):
    require(type(x) in (int,float) and math.isfinite(x) and low <= x <= high, "Invalid " + label)

def keyed(rows,label):
    require(isinstance(rows,list) and 0 < len(rows) <= 5000, label + ": nonempty list required")
    result={}
    for row in rows:
        require(isinstance(row,dict) and isinstance(row.get("id"),str) and ID.fullmatch(row["id"]), label + ": invalid ID")
        require(row["id"] not in result, label + ": duplicate ID " + row["id"])
        require(isinstance(row.get("name"),str) and row["name"].strip(), label + ": missing name")
        result[row["id"]]=row
    return result

def compatible(versions):
    # A manifest can support an exact version or any release in a major/minor series.
    require(isinstance(versions,list) and versions and all(isinstance(v,str) for v in versions), "engine_versions must be a nonempty array")
    for v in versions:
        if v == __version__: return True
        # 1.7 adds optional definitions; validate legacy 1.x modules against
        # the same strict loader rather than disabling existing installations.
        if re.fullmatch(r"1\.(?:[0-9]|10|11|12|13|14|15|16|17|18|19|20)\.(?:x|\d+)",v):return True
        if re.fullmatch(r"\d+(?:\.\d+)?\.x",v) and __version__.startswith(v[:-1]): return True
    return False

def validate_content(data):
    require(REQUIRED <= data.keys(), "Missing definitions: " + ", ".join(sorted(REQUIRED-data.keys())))
    from .character_rules import validate as validate_character_rules,attribute_ids
    from .groupings import validate_groupings,known_group_requirements
    from .fame import validate as validate_fame
    validate_character_rules(data);validate_groupings(data);validate_fame(data)
    from .age_distribution import validate as validate_age
    validate_age(data)
    context=data.get("generation",{}).get("character_context")
    if context is not None:require(isinstance(context,str) and 1<=len(context)<=2000,"Invalid character setting context")
    from .narrative_identity import validate_config as validate_narrative
    validate_narrative(data)
    from .patrons import validate as validate_patrons
    validate_patrons(data)
    valid_attrs=set(attribute_ids(data));rank_cap=len(data["rarity"]);level_cap=max(x["max_level"] for x in data["rarity"])
    group_ids=known_group_requirements(data)
    cl=keyed(data["classes"],"classes"); ab=keyed(data["abilities"],"abilities"); status=keyed(data["status_effects"],"status_effects")
    damage=data["damage_types"]
    require(isinstance(damage,list) and 0<len(damage)<=40 and len(set(damage))==len(damage) and all(isinstance(x,str) and ID.fullmatch(x) for x in damage),"Invalid damage types")
    factions=data["factions"].get("factions",{})
    require(isinstance(factions,dict) and factions,"At least one faction is required")
    for k,v in factions.items():require(ID.fullmatch(k) and v.get("id")==k and isinstance(v.get("name"),str),"Invalid faction: "+k)
    weights=data["factions"].get("weights")
    if weights is not None:
        require(data["factions"].get("assignment")=="explicit" and set(weights)==set(factions),"Weighted groups need explicit assignment and all faction IDs")
        for w in weights.values():number(w,0,1000,"faction weight")
        require(sum(weights.values())>0,"No faction weight")
    for k,x in cl.items():
        require(isinstance(x.get("preferred"),list) and set(x["preferred"])<=valid_attrs,k+": invalid class attributes")
        require(isinstance(x.get("tags"),list),k+": missing tags")
    for k,x in status.items():
        require(x.get("kind") in ("positive","negative"),k+": invalid status kind")
        for field in ("dot","hot"):number(x.get(field,0),0,.25,k+" "+field)
        number(x.get("stack",1),1,5,k+" stack")
        if "damage_type" in x:require(x["damage_type"] in damage,k+": unknown DOT damage type")
        if "reflect" in x:number(x["reflect"],0,.15,k+" reflect")
        typed=x.get("resistance_mods",{})
        require(isinstance(typed,dict) and set(typed)<=set(damage),k+": unknown typed status resistance")
        for typ,value in typed.items():number(value,-.30,.30,k+" typed resistance")
        for stat,value in x.get("mods",{}).items():
            require(stat in MODS,k+": unsupported stat "+stat);number(value,-1,1,k+" modifier")
    for k,x in ab.items():
        require(x.get("category") in CATEGORIES and x.get("target") in TARGETS,k+": unknown category/target")
        for field,lo,hi in (("rank",1,rank_cap),("level",1,level_cap),("ap",0,5),("cooldown",0,10),("accuracy",0,1),("weight",.01,100),("max_level",1,5)):
            number(x.get(field,{"accuracy":.95,"weight":1,"max_level":5}.get(field)),lo,hi,k+" "+field)
        require(set(x.get("classes",[]))<=cl.keys(),k+": unknown class")
        require(set(x.get("factions",[]))<=factions.keys(),k+": unknown faction")
        for dim,ids in x.get("groups",{}).items():require(bool(ids) and set(ids)<=group_ids.get("group:"+dim,set()),k+": invalid group requirement")
        species=data.get("species",{})
        require(set(x.get("species",[]))<={v["species"] for v in species.values()},k+": unknown species")
        require(set(x.get("subtypes",[]))<={y["id"] for v in species.values() for y in v["subtypes"]},k+": unknown subtype")
        require(set(x.get("origins",[]))<={v["value"] for v in data["appearance"].get("origin",[])},k+": unknown origin")
        effects=x.get("effects")
        require(isinstance(effects,list) and 1<=len(effects)<=8,k+": missing/too many effects")
        for e in effects:
            op=e.get("op")
            require(op in SUPPORTED_OPS,k+": unsupported effect "+str(op))
            require((op in PASSIVE_OPS)==(x["category"]=="passive"),k+": invalid active/passive effect")
            if op=="status":
                require(e.get("status") in status,k+": unknown status")
                number(e.get("duration"),1,6,k+" duration");number(e.get("chance",1),0,1,k+" chance")
            else:number(e.get("power",0),0,10 if op in ("resource","drain_resource","transfer_resource") else 5,k+" power")
            if op in ("damage","passive_type"):require(e.get("type") in damage,k+": unknown damage type")
            if op=="passive_mod":require(e.get("stat") in MODS,k+": unknown passive stat")
            if op in ("heal","shield","revive","survive","round_heal","opening_shield"):number(e.get("power",0),0,.75,k+" healing/shield")
            if "lifesteal" in e:number(e["lifesteal"],0,.45,k+" lifesteal")
            if op=="passive_reflect":number(e.get("power",0),0,.15,k+" reflection")
            if "status_bonus" in e:
                require(e["status_bonus"]["status"] in status,k+": unknown status bonus");number(e["status_bonus"]["power"],0,.45,k+" conditional damage")
    profiles=data.get("species",{})
    if profiles:
        require(set(profiles)==set(factions),"Species must cover every faction")
        require(set().union(*(set(x.get("allowed_classes",[])) for x in profiles.values()))==set(cl),"Species must cover every class")
    def weighted_appearance(appearance):
        require(set(appearance)<=set(data["appearance"]),"Unknown appearance override")
        for arr in appearance.values():
            require(isinstance(arr,list) and arr,"Empty appearance list")
            for x in arr:
                require(isinstance(x.get("value"),str) and x["value"],"Invalid appearance value")
                number(x.get("weight"),0,1000,"appearance weight")
            require(sum(x["weight"] for x in arr)>0,"Zero appearance weights")
    def resistances(profile):
        for key,value in profile.get("attribute_bonus",{}).items():
            require(key in ATTRS and type(value) is int and -3<=value<=3,"Invalid species attribute bonus")
        for key,value in profile.get("growth_bonus",{}).items():
            require(key in ATTRS,"Unknown species growth attribute");number(value,-.10,.10,"species growth bonus")
        for key,value in profile.get("resistances",{}).items():
            require(key in damage,"Unknown species resistance");number(value,-.35,.35,"species resistance")
        for key,value in profile.get("status_resistances",{}).items():
            require(key in status,"Unknown species status resistance");number(value,-.35,.65,"species status resistance")
    def visual_rules(profile,forms):
        from .portrait_visual import VISUAL_TEXT,VISUAL_SPECIFIC,DEFAULT_TRAITS,HUMAN_TRAITS
        def visual(block):
            require(isinstance(block,dict),"Invalid visual definition")
            require(set(block)<=set(VISUAL_TEXT)|set(VISUAL_SPECIFIC)|{"omit_traits","structures","surface","transparency","membrane","interior","motion"},"Unknown visual definition field")
            for k,v in block.items():
                if k=="omit_traits":
                    # Generic authors may omit any appearance input, including
                    # legacy fields from imports not in a current pool.
                    require(isinstance(v,list) and len(v)<=100 and all(isinstance(x,str) and ID.fullmatch(x) for x in v),"Invalid omitted portrait traits")
                elif k in ("nonhumanoid","genderless","show_gender_presentation"):require(type(v) is bool,"Invalid visual anatomy flag")
                else:require(isinstance(v,str) and len(v)<=3000,"Invalid or very long visual text")
        if "visual" in profile:visual(profile["visual"])
        variants=profile.get("form_visuals",{})
        require(isinstance(variants,dict) and set(variants)<=forms,"Unknown visual manifestation")
        for v in variants.values():visual(v)
        if "gender_weights" in profile:
            weights=profile["gender_weights"]
            allowed_genders={"male","female","nonbinary"}
            if profile.get("portrait_pool_genderless") and profile.get("visual",{}).get("genderless"):
                allowed_genders.add("unspecified")
            require(isinstance(weights,dict) and weights and set(weights)<=allowed_genders and ("unspecified" not in weights or set(weights)=={"unspecified"}),"Invalid species gender distribution")
            for v in weights.values():number(v,0,1000,"species gender weight")
            require(sum(weights.values())>0,"Species gender distribution requires positive weight")
        for key in ("portrait_pool_forms","portrait_pool_genderless","portrait_pool_legacy"):
            if key in profile:require(type(profile[key]) is bool,"Invalid portrait pool flag: "+key)
        if profile.get("portrait_pool_genderless"):
            require(profile.get("visual",{}).get("genderless") or profile.get("nonbiological") or profile.get("biological") is False,"Genderless portrait pools require genderless/nonbiological visual identity")
    for fid,species in profiles.items():
        require(fid in factions and isinstance(species.get("species"),str),"Unknown species faction: "+fid)
        require(species.get("allowed_classes") and set(species["allowed_classes"])<=cl.keys(),fid+": invalid allowed classes")
        require(species.get("name_pool","human") in {"human",*data["names"].get("pools",{})},"Invalid name pool")
        number(species.get("actual_age_max",100),18,10000,"maximum actual age")
        subtypes=keyed(species["subtypes"],fid+" subtypes")
        forms=set()
        for subtype in subtypes.values():
            number(subtype["weight"],0,1000,"subtype weight")
            require(subtype["forms"],"Invalid subtype forms")
            for f in subtype["forms"]:
                require(isinstance(f.get("value"),str) and f["value"],"Invalid form")
                number(f.get("weight"),0,1000,"form weight");forms.add(f["value"])
            require(sum(f["weight"] for f in subtype["forms"])>0,"Zero form weights")
            available_forms={f["value"] for f in subtype["forms"]}
            visual_rules(subtype,available_forms)
            require(set(subtype.get("form_overrides",{}))<=available_forms,"Unknown subtype form override")
            for o in subtype.get("form_overrides",{}).values():weighted_appearance(o)
            resistances(subtype);weighted_appearance(subtype.get("appearance",{}))
        require(sum(x["weight"] for x in subtypes.values())>0,"Zero subtype weights")
        require(set(species.get("form_overrides",{}))<=forms,"Unknown form override")
        for o in species.get("form_overrides",{}).values():weighted_appearance(o)
        visual_rules(species,forms)
        resistances(species);weighted_appearance(species.get("appearance",{}))
    if data["talents"].get("format")=="graph":
        from .talent_graph import validate
        slot_defs=data.get("gear_rules",{}).get("slots",[])
        slots=list(slot_defs) if isinstance(slot_defs,dict) else [x["id"] if isinstance(x,dict) else x for x in slot_defs]
        from .groupings import known_group_requirements
        validate(data["talents"],cl,factions,slots,damage,status,ab,known_group_requirements(data),data.get("gear_rules",{}).get("categories",{}),valid_attrs,rank_cap,level_cap,resources={x["id"] for x in data.get("combat_resources",{}).get("definitions",[])})
    else:
        require(set(data["talents"])==cl.keys(),"Missing or unknown class talent tree")
        for cls,branches in data["talents"].items():
            for branch in keyed(branches,cls+" talent branches").values():
                require(len(branch["steps"])==3 and len(branch["mastery"])==2 and set(branch["steps"]+branch["mastery"])<=MODS|{"healing_power","shield_power"},cls+": invalid talent stat")
    for id_,synergy in keyed(data["synergies"],"synergies").items():
        number(synergy.get("distinct_factions",0),0,5,id_+" distinct factions")
        from .groupings import valid_pairs
        require(valid_pairs(synergy.get("group_pairs",[]),{k[6:]:v for k,v in group_ids.items()}),id_+": invalid group pair condition")
        for dim,condition in synergy.get("group_conditions",{}).items():
            require("group:"+dim in group_ids and isinstance(condition,dict) and set(condition)<={"same","distinct","members"},id_+": invalid group synergy condition")
            for k in ("same","distinct"):number(condition.get(k,0),0,5,id_+" "+k)
            for member,n in condition.get("members",{}).items():
                require(member in group_ids["group:"+dim],id_+": unknown group member");number(n,1,5,id_+" group count")
        for group in synergy.get("groups",[]):require(group and set(group)<=cl.keys(),id_+": unknown class group")
        for group in synergy.get("faction_groups",[]):require(group and set(group)<=factions.keys(),id_+": unknown faction group")
        for e in synergy["effects"]:
            require(e.get("type") in ("stat","damage_combo"),id_+": unsupported synergy effect")
            number(e["power"],0,.2,id_+" synergy power")
            require(set(e.get("classes",[]))<=cl.keys() and set(e.get("factions",[]))<=factions.keys(),id_+": unknown synergy reference")
            if e["type"]=="damage_combo":
                require(set(e["statuses"])<=status.keys() and all(set(g)<=cl.keys() for g in e["roles"]),id_+": unknown combo reference")
    rules=data.get("combat_rules",{})
    if "basic_type" in rules:require(rules["basic_type"] in damage,"Invalid basic damage type")
    if "disarm_types" in rules:require(set(rules["disarm_types"])<=set(damage),"Invalid disarm type")
    if "ability_access_version" in rules:require(type(rules["ability_access_version"]) is int and rules["ability_access_version"]>=1,"Invalid ability access version")
    if "grandfather_existing_abilities" in rules:require(type(rules["grandfather_existing_abilities"]) is bool,"Invalid grandfather policy")
    if "revive_cap" in rules:require(type(rules["revive_cap"]) is int and 0<=rules["revive_cap"]<=3,"Invalid revive cap")
    if "attrition" in rules:
        for field,lo,hi in (("start",1,40),("damage_per_round",0,.06),("damage_cap",0,1),("recovery_per_round",0,.08),("recovery_cap",0,.8)):
            number(rules["attrition"][field],lo,hi,"attrition "+field)
    ranks=data["rarity"]
    require(isinstance(ranks,list) and 1<=len(ranks)<=12 and {x["rank"] for x in ranks}==set(range(1,len(ranks)+1)),"Ranks must be contiguous, 1–12")
    for x in ranks:
        number(x["weight"],0,10000,"rank weight");number(x["max_level"],1,1000,"level cap");number(x["promotion_cost"],0,100000,"promotion cost")
    require([x["max_level"] for x in sorted(ranks,key=lambda x:x["rank"])]==sorted(x["max_level"] for x in ranks),"Rank level caps must not decrease")
    require(sum(x["weight"] for x in ranks)>0 and next(x for x in ranks if x["rank"]==rank_cap)["weight"]>0,"Invalid rarity weights")
    for k,arr in data["appearance"].items():
        require(isinstance(arr,list) and arr and len(arr)<=1000,k+": invalid appearance list")
        for x in arr:
            require(isinstance(x["value"],str) and x["value"],k+": empty appearance value")
            number(x["weight"],0,1000,k+" weight")
        require(sum(x["weight"] for x in arr)>0,k+": all weights zero")
    def name_list(pool,k):
        arr=pool.get(k)
        require(isinstance(arr,list) and 0<len(arr)<=5000 and all(isinstance(x,str) and 0<len(x.strip())<=100 for x in arr),"Invalid names: "+k)
    names=data["names"]
    for k in ("first","last","alias",*(k for k in ("first_female","first_male","first_nonbinary","last_female","last_male","last_nonbinary","alias") if k in names)):name_list(names,k)
    require(isinstance(names.get("pools",{}),dict),"Invalid name pools")
    for pool_id,pool in names.get("pools",{}).items():
        require(isinstance(pool_id,str) and isinstance(pool,dict),"Invalid name pool")
        require(pool.get("name_mode",names.get("name_mode","pair")) in ("pair","mononym"),"Invalid pool name mode")
        for k in ("first","last",*(k for k in ("first_female","first_male","first_nonbinary","last_female","last_male","last_nonbinary","alias") if k in pool)):name_list(pool,k)
    require(names.get("name_mode","pair") in ("pair","mononym"),"Invalid name mode")
    require(type(names.get("sexless",False)) is bool,"Invalid sexless flag")
    require(names.get("pool_policy","mixed") in ("strict","mixed"),"Invalid name pool policy")
    require(names.get("alias_policy","legacy") in ("legacy","deterministic"),"Invalid alias policy")
    if "alias_probability" in names:number(names["alias_probability"],0,1,"alias probability")
    if names.get("alias_policy")=="deterministic":
        require(all(bool(pool.get("alias")) for pool in names.get("pools",{}).values()),"Deterministic name pools require epithets")
    if names.get("pool_policy")=="strict":
        pools=names.get("pools",{})
        if profiles:
            require(all(p.get("name_pool") in pools for p in profiles.values()),"Strict cultural names require a pool for each species/affiliation")
        else:
            require(all(f.get("name_pool") in pools for f in factions.values()),"Strict cultural names require a pool for each primary affiliation")
        for p in profiles.values():
            for subtype in p.get("subtypes",[]):
                if subtype.get("name_pool"):require(subtype["name_pool"] in pools,"Unknown strict subtype pool")
        for d in data.get("groupings",[]):
            for m in d["members"]:
                if m.get("name_pool"):require(m["name_pool"] in pools,"Unknown strict group pool")
    gear=keyed(data["equipment"],"equipment")
    slots=data["gear_rules"].get("slots",["armor","tool","accessory"])
    for k,x in gear.items():
        require(x.get("slot") in slots,k+": unknown slot");number(x["rank"],1,rank_cap,k+" rank");number(x["cost"],0,1000,k+" cost")
    chapters=keyed(data["campaign"],"campaign")
    mission_ids=set()
    for ch in chapters.values():
        for mid,m in keyed(ch["missions"],"missions in "+ch["id"]).items():
            require(mid not in mission_ids,"Duplicate mission ID: "+mid);mission_ids.add(mid)
            for field,lo,hi in (("rank",1,rank_cap),("level",1,level_cap),("size",1,5),("reward",0,1000)):number(m[field],lo,hi,mid+" "+field)
            for e in m.get("enemies",[]):
                if "archetype" in e:require(e["archetype"] in cl,mid+": unknown enemy class")
    required_prompts={"character_portrait","biography_system","biography_user","local_bio","avatar_default","profile_portrait","item_portrait","item_system","item_user","relationship_system","relationship_user","icon","reward_background","location_background","enemy_prefix","enemy_fallback","boss_portrait","boss_hints","catalog"}
    require(isinstance(data["prompts"],dict) and required_prompts <= data["prompts"].keys(),"Missing required prompt templates")
    for p in required_prompts:
        t=data["prompts"][p]
        require(isinstance(t,dict) if p in ("local_bio","boss_hints","catalog") else isinstance(t,str) and t.strip(),"Invalid prompt: "+p)
    fields={"character_portrait":"gender age traits archetype supernatural subject","biography_user":"language facts","profile_portrait":"subject","item_portrait":"name slot visual rarity set category category_prompt","item_user":"language facts","relationship_user":"language facts","icon":"category label description","reward_background":"label description","location_background":"category label scene description","enemy_prefix":"portrait","enemy_fallback":"name archetype","boss_portrait":"label hint archetype description"}
    for key,allowed in fields.items():
        template=Template(data["prompts"][key])
        require(template.is_valid() and set(template.get_identifiers())<=set(allowed.split()),"Invalid prompt placeholders: "+key)
    for k,fields_ in {"legacy_character_portrait":"gender age traits archetype supernatural subject","legacy_boss_portrait":"label hint archetype description","summon_portrait":"label description","contact_portrait":"label description","vehicle_type_portrait":"label description","form_portrait":"label description","building_art":"label description","asset_lore_system":"","asset_lore_user":"language facts","artifact_portrait":"name category material condition visual region"+(" production_year genre" if data.get("broadcast_production",{}).get("enabled") else ""),"artifact_lore_system":"","artifact_lore_user":"language facts"}.items():
        if k in data["prompts"]:
            t=Template(data["prompts"][k]);require(t.is_valid() and set(t.get_identifiers())<=set(fields_.split()),"Invalid optional prompt: "+k)
    identity=data["prompts"].get("identity_context")
    if identity is not None:
        require(isinstance(identity,str) and bool(identity.strip()),"Invalid identity context")
        template=Template(identity);require(template.is_valid() and set(template.get_identifiers())<=set("group_name group_label origin traits".split()),"Invalid identity context placeholders")
    for trait_key in ("portrait_traits","legacy_portrait_traits"):
        portrait_traits=data["prompts"].get(trait_key)
        if portrait_traits is not None:
            require(isinstance(portrait_traits,list) and 1<=len(portrait_traits)<=100 and all(isinstance(k,str) and ID.fullmatch(k) for k in portrait_traits),"Invalid portrait traits")
    require({"description","biography","motivation","quote"}<=data["prompts"]["local_bio"].keys(),"Missing local biography template")
    local_fields=set("name archetype origin species faction subtype motivation".split())
    if data.get("dream_identity",{}).get("enabled"):
        local_fields.update(("origin_dream","memory_fragment"))
        local_fields.update(d["id"] for d in data.get("groupings",[]))
    if data.get("career_identity",{}).get("enabled"):local_fields.update(("years_service","service_grade","department","union","jurisdiction","preferred_work","clearance","qualification"))
    if data.get("intellectual_identity",{}).get("enabled"):local_fields.update(("school","conviction","second_conviction","professional_background","interest","discussion_method","specialization","academy_affiliation"))
    if data.get("personal_background",{}).get("enabled"):local_fields.update(("prewar_profession","conviction","postwar_hope","strength","vulnerability","network"))
    if data.get("expedition_identity",{}).get("enabled"):local_fields.update(("expedition_motivation","conviction","fear","hope","mystery","profession","education","society","nationality","cultural_background"))
    if data.get("broadcast_identity",{}).get("enabled"):
        from .broadcast_identity import BIO_FIELDS
        local_fields.update(BIO_FIELDS)
    if data.get("carnival_identity",{}).get("enabled"):
        from .carnival_identity import BIO_FIELDS as CARNIVAL_BIO_FIELDS
        local_fields.update(CARNIVAL_BIO_FIELDS)
    if data.get("neon_identity",{}).get("enabled"):
        from .neon_identity import BIO_FIELDS as NEON_BIO_FIELDS
        local_fields.update(NEON_BIO_FIELDS)
    for k,t in data["prompts"]["local_bio"].items():
        template=Template(t);require(template.is_valid() and set(template.get_identifiers())<=local_fields,"Invalid local biography placeholder: "+k)
    catalog=data["prompts"]["catalog"]
    require(all(k in catalog for k in ("scenes","token_art","currency_art","material_art","reward_headers","reward_scene","login_description","ability_description","class_description","status_description","faction_description","custom_faction_description","chapter_description","generic_default","shop_art","rarity_description","species_description")),"Missing asset catalog templates")
    for k in ("scenes","token_art","currency_art","material_art","reward_headers","shop_art"):
        require(isinstance(catalog[k],dict) and catalog[k],"Invalid asset catalog: "+k)
        for value in catalog[k].values():
            require((isinstance(value,str) and bool(value.strip())) if k=="scenes" else (isinstance(value,list) and len(value)==2 and all(isinstance(x,str) and x.strip() for x in value)),"Invalid asset description: "+k)
    for k in ("reward_scene","generic_default"):
        require(catalog[k] in catalog["scenes"],"Unknown default asset scene")
    for k,fields_ in {"login_description":"index","ability_description":"name category description","class_description":"name description","status_description":"name kind","faction_description":"theme description color","custom_faction_description":"name description color","chapter_description":"story","rarity_description":"name rank","species_description":"name description"}.items():
        require(isinstance(catalog[k],str) and catalog[k].strip(),"Invalid asset template: "+k)
        template=Template(catalog[k]);require(template.is_valid() and set(template.get_identifiers())<=set(fields_.split()),"Invalid asset placeholders: "+k)
    shop_scenes=catalog.get("shop_scenes",{})
    require(isinstance(shop_scenes,dict) and set(shop_scenes)<=catalog["shop_art"].keys() and all(isinstance(v,str) and v in catalog["scenes"] for v in shop_scenes.values()),"Invalid shop scene mapping")
    if "talent_scene" in catalog:require(catalog["talent_scene"] in catalog["scenes"],"Unknown talent scene")
    extras=catalog.get("additional_categories",[])
    require(isinstance(extras,list) and len(extras)<=24 and all(k in ("damage","category","talent","talent-tree","talent-background","achievement","fame","scene-mode","challenge","group","craft-station","craft-category","recipe","socket","component","enchantment","resource","summon","item-set") for k in extras),"Invalid extended asset categories")
    for key in ("damage_description","category_description","talent_description","talent_tree_description","achievement_description","fame_description","group_description","craft_station_description","craft_category_description","recipe_description","socket_description","component_description","enchantment_description","resource_description","item_set_description","equipment_icon_description"):
        if key in catalog:
            require(isinstance(catalog[key],str) and bool(catalog[key].strip()),"Invalid extended asset template: "+key)
            template=Template(catalog[key]);require(template.is_valid() and set(template.get_identifiers())<=set(("name","description")),"Invalid extended asset placeholders: "+key)
    for key,n in (("damage_art",2),("mode_art",3),("challenge_art",3),("habitat_art",3)):
        if key not in catalog:continue
        require(isinstance(catalog[key],dict) and len(catalog[key])<=1000,"Invalid extended asset catalog: "+key)
        for k,row in catalog[key].items():
            require(isinstance(k,str) and ID.fullmatch(k) and isinstance(row,list) and len(row)==n and all(isinstance(x,str) and x.strip() for x in row),"Invalid extended asset entry: "+key)
            if n==3:require(row[1] in catalog["scenes"],"Unknown extended scene: "+row[1])
    if "group_art" in catalog:
        group_art=catalog["group_art"]
        groups={d["id"]:{m["id"] for m in d.get("members",[])} for d in data.get("groupings",[])}
        require(isinstance(group_art,dict) and set(group_art)<=set(groups),"Invalid group artwork dimensions")
        for dim,rows in group_art.items():
            require(isinstance(rows,dict) and set(rows)<=groups[dim] and all(isinstance(v,str) and 1<=len(v)<=700 for v in rows.values()),"Invalid group artwork entry")
    if "fixed_identity_tags" in data["prompts"]:require(type(data["prompts"]["fixed_identity_tags"]) is bool,"Invalid fixed identity tag setting")
    if "subject_kind" in data["prompts"]:require(data["prompts"]["subject_kind"] in ("natural_animal","fictional_microform"),"Invalid subject kind")
    if "group_visuals" in data["prompts"]:
        visual_map=data["prompts"]["group_visuals"]
        require(data["prompts"].get("subject_kind")=="fictional_microform" and isinstance(visual_map,dict) and set(visual_map)<=set(data.get("species",{})) and len(visual_map)<=1000 and all(isinstance(t,str) and 1<=len(t)<=1000 for t in visual_map.values()),"Invalid fictional microform visual groups")
    if "scene_variants" in catalog:
        variants=catalog["scene_variants"]
        require(isinstance(variants,dict) and len(variants)<=2000,"Invalid scene variant catalog")
        for key,row in variants.items():
            require(isinstance(key,str) and ID.fullmatch(key) and isinstance(row,dict) and all(isinstance(row.get(f),str) and 1<=len(row[f])<=1800 for f in ("name","scene","state","prompt")),"Invalid scene variant entry")
            require(row["scene"] in catalog["scenes"] and catalog["scenes"].get(key)==row["prompt"],"Scene variant must reference a base scene and exact generated scene prompt")
    for key in ("mutation_art","colony_art","pact_art","relic_art","seal_art","form_art","jurisdiction_art","argument_art","fallacy_art","topic_art","treatise_art","implant_art"):
        if key in catalog:
            require(isinstance(catalog[key],dict) and len(catalog[key])<=1000,"Invalid badge catalog")
            for k,row in catalog[key].items():require(isinstance(k,str) and ID.fullmatch(k) and isinstance(row,dict) and all(isinstance(row.get(f),str) and 1<=len(row[f])<=700 for f in ("name","prompt")),"Invalid badge entry")
    if "sex_anatomy" in data["prompts"]:
        visual_map=data["prompts"]["sex_anatomy"]
        subtype_ids={x["id"] for profile in data.get("species",{}).values() for x in profile.get("subtypes",[])}
        require(data["prompts"].get("subject_kind")=="natural_animal" and isinstance(visual_map,dict) and len(visual_map)<=1000 and set(visual_map)<=subtype_ids,"Invalid animal dimorphism map")
        for value in visual_map.values():
            require(isinstance(value,dict) and set(value)=={"male","female","unspecified"} and all(isinstance(t,str) and t.strip() and len(t)<=1000 for t in value.values()),"Invalid sex-specific animal anatomy")
    if "catalog_equipment_icons" in data["generation"]:require(type(data["generation"]["catalog_equipment_icons"]) is bool,"Invalid catalog equipment icon flag")
    if "module_logo_prompt" in data["generation"]:require(isinstance(data["generation"]["module_logo_prompt"],str) and 1<=len(data["generation"]["module_logo_prompt"])<=3000,"Invalid module logo prompt")
    if "subject_kind" in data["generation"]:require(data["generation"]["subject_kind"] in ("natural_animal","fictional_microform"),"Invalid generation subject kind")
    if "module_logo_prompt" in data["generation"]:require(isinstance(data["generation"]["module_logo_prompt"],str) and 1<=len(data["generation"]["module_logo_prompt"])<=5000,"Invalid module logo prompt")
    if "catalog_equipment_icons" in data["generation"]:require(type(data["generation"]["catalog_equipment_icons"]) is bool,"Invalid catalog-equipment flag")
    # Optional visual-only policy. No changes to legacy artwork keys; newly
    # authored identity pools avoid profession-by-form combinations.
    if "reusable_portrait_policy" in data["generation"]:
        require(data["generation"]["reusable_portrait_policy"] in ("class","identity","profession","school","affiliation"),"Invalid reusable portrait policy")
        if data["generation"]["reusable_portrait_policy"]=="identity":require(bool(data.get("species")),"Identity portrait pool requires species")
        if data["generation"]["reusable_portrait_policy"]in ("school","affiliation"):require(not data.get("species"),"Affiliation portrait pool requires a human-only world")
        if data["generation"]["reusable_portrait_policy"]=="profession":require(not data.get("species"),"Profession portrait pool is intended for ordinary human worlds")
    for visual_key in ("school_visuals","network_visuals"):
        if visual_key in data["generation"]:
            visual=data["generation"][visual_key]
            require(isinstance(visual,dict) and set(visual)<=set(data["factions"]["factions"]) and all(isinstance(v,str) and 1<=len(v)<=700 for v in visual.values()),"Invalid affiliation visual hints")
    if "mission_icons" in data["generation"]:require(type(data["generation"]["mission_icons"]) is bool,"Invalid optional mission icon flag")
    if "catalog_vehicle_types" in data["generation"]:require(type(data["generation"]["catalog_vehicle_types"]) is bool,"Invalid catalog vehicle art flag")
    if "species_rendering" in data["generation"]:
        species_rendering=data["generation"]["species_rendering"]
        species_ids={p.get("species",sid) for sid,p in data.get("species",{}).items()}
        require(isinstance(species_rendering,dict) and set(species_rendering)<=species_ids and all(isinstance(v,str) and 1<=len(v)<=1000 for v in species_rendering.values()),"Invalid species rendering map")
    if "subject_visual_styles" in data["generation"]:
        styles=data["generation"]["subject_visual_styles"]
        require(isinstance(styles,dict) and {"group_dimension","forms","networks"}<=set(styles)<={"group_dimension","forms","networks","renderer"} and styles.get("renderer","broadcast") in ("broadcast","carnival","neon"),"Invalid visual-media rules")
        dims={d["id"]:d for d in data.get("groupings",[])}
        dimension=styles.get("group_dimension")
        require(isinstance(dimension,str) and dimension in dims,"Visual-media affiliation must use a declared group")
        forms=styles.get("forms")
        require(isinstance(forms,dict) and 1<=len(forms)<=100 and set(forms)<=set(data.get("species",{})),"Unknown visual-media form")
        for fid,form in forms.items():
            require(isinstance(form,dict) and set(form)<={"required","default_medium","protected","variants"},"Invalid visual-media form rule")
            require(all(isinstance(form.get(k),str) and 0<len(form[k])<=3000 for k in ("required","default_medium")) and type(form.get("protected")) is bool,"Invalid visual-media form text")
            variants=form.get("variants",{})
            subtype_ids={v["id"] for v in data["species"][fid]["subtypes"]}
            require(isinstance(variants,dict) and set(variants)<=subtype_ids and all(isinstance(t,str) and 0<len(t)<=3000 for t in variants.values()),"Unknown visual-media subtype")
        networks=styles.get("networks")
        require(isinstance(networks,dict) and set(networks)<={m["id"] for m in dims[dimension]["members"]},"Unknown visual-media affiliation")
        require(all(isinstance(v,dict) and set(v)=={"prompt"} and isinstance(v["prompt"],str) and 0<len(v["prompt"])<=3000 for v in networks.values()),"Invalid visual-media affiliation prompt")
    require(isinstance(data["generation"].get("workflow_profiles",{}),dict),"Invalid workflow profile definitions")
    from .anatomy import validate as validate_anatomy
    validate_anatomy(data)
    from .compatibility import validate as validate_compatibility
    validate_compatibility(data)
    from .combat_resources import validate_resources
    from .combat_summons import validate_summons
    validate_resources(data);validate_summons(data)
    validate_economy(data)
    counts={"classes":len(cl),"abilities":len(ab),"factions":len(data["factions"].get("reputation_factions") or factions),"missions":len(mission_ids),
            "species":len(data.get("species",{})),"items":len(gear)}
    counts.update(validate_world(data))
    from . import environment_hazards, settlement
    counts.update(environment_hazards.validate(data))
    settlement.validate(data)
    if data.get("settlement",{}).get("enabled"):counts["buildings"]=len(data["settlement"]["buildings"])
    from .crafting_validation import validate_crafting
    validate_crafting(data)
    from . import individualization, expedition_vehicles
    individualization.validate(data)
    expedition_vehicles.validate(data)
    from . import identity_rules, awakening, combat_extended, rivalries, chronicle
    identity_rules.validate(data)
    from .agent_identity import validate_config as validate_agent_identity
    validate_agent_identity(data)
    from .career_identity import validate_config as validate_career_identity
    validate_career_identity(data)
    from .intellectual_identity import validate_config as validate_intellectual_identity
    validate_intellectual_identity(data)
    from .personal_background import validate_config as validate_personal_background
    validate_personal_background(data)
    from .expedition_identity import validate_config as validate_expedition_identity
    validate_expedition_identity(data)
    from .broadcast_identity import validate_config as validate_broadcast_identity
    validate_broadcast_identity(data)
    from .carnival_identity import validate_config as validate_carnival_identity
    validate_carnival_identity(data)
    from .neon_identity import validate_config as validate_neon_identity
    validate_neon_identity(data)
    awakening.validate(data)
    combat_extended.validate(data)
    from . import encounter_rules
    encounter_rules.validate(data)
    from . import processes,operations,debate,team_support
    team_support.validate(data)
    debate.validate(data)
    processes.validate(data)
    operations.validate(data)
    from . import scenario_paths
    scenario_paths.validate(data)
    from . import operation_paths,agent_network
    agent_network.validate(data)
    operation_paths.validate(data)
    from . import department_bureau
    department_bureau.validate(data)
    from . import scholarly_academy
    scholarly_academy.validate(data)
    from . import regional_campaign
    regional_campaign.validate(data)
    if "discovery_museum" in data:
        from . import discovery_museum
        discovery_museum.validate(data)
    if "expedition_journeys" in data:
        from . import expedition_journeys
        expedition_journeys.validate(data)
    from . import production_rules
    production_rules.validate(data)
    from . import carnival_performances, carnival_curiosities
    carnival_performances.validate(data)
    carnival_curiosities.validate(data)
    from . import implants
    implants.validate(data)
    if data.get("expedition_journeys",{}).get("enabled"):
        counts["journey_regions"]=len(data["expedition_journeys"]["regions"])
        counts["journey_events"]=len(data["expedition_journeys"]["events"])
    rivalries.validate(data)
    chronicle.validate(data)
    from . import compendium
    compendium.validate(data)
    from . import development
    development.validate(data)
    from . import frontier_systems,duels,temporal
    frontier_systems.validate(data)
    duels.validate(data)
    temporal.validate(data)
    if data.get("compendium",{}).get("enabled"):
        variants=[v for x in data.get("species",{}).values() for v in x.get("subtypes",[])]
        counts.update(taxa=len({v["taxon_id"] for v in variants}),species_variants=len(variants))
    return counts

def manifest_record(root):
    rec={"id":root.name,"name":root.name,"version":"?","valid":False,"errors":[],"data":{},"root":root}
    try:
        require(ID.fullmatch(root.name), "Invalid module folder ID")
        man=load_json(safe_path(root,"manifest.json",{".json"}))
        require(isinstance(man,dict),"Manifest object required")
        for key in ("id","name","version","author","description","long_description","genre","license","preview","logo"):
            require(isinstance(man.get(key),str) and man[key].strip(), "Manifest missing " + key)
        require(man["id"]==root.name,"Manifest ID must match its directory")
        require(VERSION.fullmatch(man["version"]),"Invalid module version")
        require(compatible(man.get("engine_versions")),"Incompatible engine version")
        require(not man.get("dependencies"),"External executable dependencies are not supported")
        require(isinstance(man.get("languages"),list) and man["languages"] and man["default_language"] in man["languages"],"Invalid languages")
        require(isinstance(man.get("mechanics"),list),"Missing mechanics list")
        rec.update({k:copy.deepcopy(v) for k,v in man.items() if k not in ("data","root","valid","errors")})
        files=man.get("content")
        require(isinstance(files,dict) and 0<len(files)<=100,"Manifest content map required")
        seen=set();total=0
        for key,value in files.items():
            require(isinstance(key,str) and ID.fullmatch(key),"Invalid content key")
            try:
                path=safe_path(root,value,{".json"});require(path not in seen,"Duplicate content path");seen.add(path)
                total+=path.stat().st_size
                require(total<=MAX_MODULE,"Module JSON exceeds size limit")
                rec["data"][key]=load_json(path)
            except Exception as exc:
                rec["errors"].append(str(exc)[:800])
        # Theme and translation data are inert dictionaries, not executable CSS or JS.
        theme=load_json(safe_path(root,man.get("theme_file","config/theme.json"),{".json"}))
        require(isinstance(theme,dict) and isinstance(theme.get("theme",{}),dict) and isinstance(theme.get("terminology",{}),dict),"Invalid theme")
        rec["theme"]=theme.get("theme",{});rec["terminology"]=theme.get("terminology",{})
        for img in list(rec["theme"].get("sceneImages",{}).values())+([rec["theme"]["heroImage"]] if rec["theme"].get("heroImage") else []):
            prefix=f"/api/modules/{root.name}/assets/"
            require(isinstance(img,str) and img.startswith(prefix),"Theme images must be local module assets")
            safe_path(root/"assets",img[len(prefix):],{".svg",".png",".jpg",".jpeg",".webp"})
        for value in rec["theme"].values():
            if isinstance(value,str):
                require("url(" not in value.lower() and "javascript:" not in value.lower() and "http:" not in value.lower() and "https:" not in value.lower(),"Unsafe theme value")
        rec["locales"]={}
        for lang in man["languages"]:
            require(isinstance(lang,str) and re.fullmatch(r"[a-z]{2}(?:-[A-Z]{2})?",lang),"Invalid locale")
            locale=load_json(safe_path(root,"locales/"+lang+".json",{".json"}));require(isinstance(locale,dict) and all(isinstance(v,str) for v in locale.values()),"Invalid locale entries: "+lang)
            rec["locales"][lang]=locale
        for key in ("preview","logo"):
            path=safe_path(root,man[key],{".svg",".png",".jpg",".jpeg",".webp"})
            require(path.is_relative_to((root/"assets").resolve()),"Brand asset must be under assets/")
            rec[key]=f"/api/modules/{root.name}/assets/{path.relative_to(root/'assets').as_posix()}"
        for name,value in rec["data"].get("generation",{}).get("workflow_profiles",{}).items():
            require(isinstance(name,str),"Invalid workflow profile ID")
            require(isinstance(value,dict) and value.get("kind") in ("portrait","bio") and isinstance(value.get("map"),dict) and isinstance(value.get("output"),dict),"Invalid workflow profile descriptor")
            graph=load_json(safe_path(root,value["file"],{".json"}))
            require(isinstance(graph,dict) and 0<len(graph)<=500 and all(isinstance(n,dict) and isinstance(n.get("class_type"),str) and isinstance(n.get("inputs"),dict) for n in graph.values()),"Invalid workflow API graph")
            for field,location in value["map"].items():
                require(isinstance(location,list) and len(location)==2,"Invalid workflow mapping")
                node,input_=map(str,location);require(node in graph and input_ in graph[node]["inputs"],"Unknown workflow mapping: "+field)
            require(str(value["output"].get("node")) in graph,"Unknown workflow output")
        require(all(v in ("jpeg","png","webp") for v in rec["data"]["generation"].get("image_formats",{}).values()),"Invalid generated image format")
        for key,path in rec["data"].get("generation",{}).get("shared_assets",{}).items():
            safe_path(root/"assets",path,{".svg",".png",".jpg",".jpeg",".webp"})
        rec["counts"]=validate_content(rec["data"])
        rec["counts"]["assets"]=sum(1 for p in (root/"assets").rglob("*") if p.is_file() and p.resolve().is_relative_to((root/"assets").resolve()))
        # Serialize once, return independent mutable data on each access (faster
        # than deepcopy of several thousand nested definition objects).
        rec["encoded"]={k:json.dumps(v,ensure_ascii=False,separators=(",",":")) for k,v in rec["data"].items()}
        rec["valid"]=not rec["errors"]
    except Exception as exc:
        rec["errors"].append(str(exc)[:800])
    return rec

def discover(force=False):
    global _catalog
    with _lock:
        if _catalog is not None and not force:return _catalog
        catalog={}
        if MODULES.is_dir():
            for child in sorted(MODULES.iterdir()):
                if child.name.startswith(".") or not child.is_dir():continue
                if child.is_symlink() or not child.resolve().is_relative_to(MODULES.resolve()):continue
                catalog[child.name]=manifest_record(child.resolve())
        _catalog=catalog
        return _catalog

def get_module(id):
    return discover().get(id)

def public_module(id):
    rec=get_module(id)
    if not rec:
        return {"id":id,"name":id,"valid":False,"errors":["Required module is not installed"]}
    keys=("id","name","version","engine_versions","author","description","long_description","genre","preview","logo","languages","default_language","theme","mechanics","counts","valid","errors","terminology","locales","license","dependencies")
    return {k:copy.deepcopy(rec[k]) for k in keys if k in rec}

def valid_module(id):
    return bool((get_module(id) or {}).get("valid"))

def content_for(id,name):
    rec=get_module(id)
    if rec and name in rec["data"]:
        if name in rec.get("encoded",{}):return json.loads(rec["encoded"][name])
        return copy.deepcopy(rec["data"][name])
    raise KeyError(f"Module {id} has no {name} definition")
