"""Declarative, deterministic art-media policy. Never mutates game anatomy.

Rule IDs and catalogue choices are data only. Existing art-direction settings
without rule_mode continue through their exact legacy resolver.
"""
from __future__ import annotations
import copy
import re
from .content import active_module_id,read

MODES=("module_defaults","global_exceptions","uniform_global","inherit_installation")
FILTERS=("module","faction","species","subtype","form","class","category")
SUBJECT_KEYS=("species","subtype","form","archetype","faction_id","artstyle_override")
_ID=re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}")
MODULE_DEFAULT="module-default"

def scope_row(state,character_id=None):
    if not isinstance(state,dict):return {}
    # Snapshot ID fields only; the rule resolver never receives arbitrary
    # character lore, user notes or private stats.
    row={k:state[k] for k in SUBJECT_KEYS if isinstance(state.get(k),str)}
    if not row.get("species") and row.get("faction_id"):
        row["species"]=read("species",{}).get(row["faction_id"],{}).get("species") or "human"
    groups=state.get("groups",{})
    if isinstance(groups,dict):row["groups"]={k:v for k,v in groups.items() if isinstance(k,str) and isinstance(v,str)}
    if character_id:row["character_id"]=character_id
    return row

def normalize(config,available,categories):
    if "rule_mode" not in config:return {}
    mode=config["rule_mode"]
    if mode not in MODES:raise ValueError("Invalid artstyle rule mode")
    raw=config.get("rules",[])
    if not isinstance(raw,list) or len(raw)>1000:raise ValueError("At most 1000 artstyle rules")
    result=[];ids=set()
    for r in raw:
        if not isinstance(r,dict) or set(r)-{"id","name","enabled","priority","style_id",*FILTERS}:raise ValueError("Invalid artstyle rule fields")
        rid=r.get("id")
        if not isinstance(rid,str) or not _ID.fullmatch(rid) or rid in ids:raise ValueError("Invalid or duplicate artstyle rule ID")
        ids.add(rid)
        sid=r.get("style_id")
        if sid not in available and sid!=MODULE_DEFAULT:raise ValueError("Rule refers to unknown artstyle")
        priority=r.get("priority",0)
        if type(priority) is not int or not -1000<=priority<=1000:raise ValueError("Rule priority must be between -1000 and 1000")
        enabled=r.get("enabled",True)
        if type(enabled) is not bool:raise ValueError("Invalid artstyle rule enabled flag")
        row={"id":rid,"name":str(r.get("name") or rid)[:120],"style_id":sid,"priority":priority,"enabled":enabled}
        for k in FILTERS:
            value=r.get(k)
            if value in ("",None):continue
            if not isinstance(value,str) or len(value)>200 or (k!="form" and not _ID.fullmatch(value)):raise ValueError("Invalid artstyle rule selector: "+k)
            if k=="category" and value not in categories:raise ValueError("Unknown asset category")
            row[k]=value
        if not any(k in row for k in FILTERS):raise ValueError("Choose at least one rule selector")
        result.append(row)
    uniform=config.get("uniform_scope",{})
    if not isinstance(uniform,dict) or set(uniform)-{"modules","categories"}:raise ValueError("Invalid uniform artstyle scope")
    modules=uniform.get("modules",[]);cats=uniform.get("categories",[])
    if not isinstance(modules,list) or len(modules)>100 or any(not isinstance(x,str) or not _ID.fullmatch(x) for x in modules):raise ValueError("Invalid uniform module scope")
    if not isinstance(cats,list) or any(x not in categories for x in cats):raise ValueError("Invalid uniform category scope")
    return {"rule_mode":mode,"rules":result,"uniform_scope":{"modules":list(dict.fromkeys(modules)),"categories":list(dict.fromkeys(cats))}}

def matches(rule,subject,module,category):
    if not rule.get("enabled",True):return False
    if rule.get("module") not in (None,module) or rule.get("category") not in (None,category):return False
    groups=subject.get("groups",{}) if isinstance(subject.get("groups",{}),dict) else {}
    faction=rule.get("faction")
    if faction and faction!=subject.get("faction_id") and faction not in groups.values():return False
    for key in ("species","subtype","form"):
        if rule.get(key) and rule[key]!=subject.get(key):return False
    if rule.get("class") and rule["class"]!=subject.get("archetype"):return False
    return True

def rank(rule):
    """Combined subject filters > form/subtype/species > faction > class >
    module or category; ties prioritize narrower scope, then user priority,
    then the stable authored ID (lexicographically ascending)."""
    fields=[k for k in ("species","subtype","form","faction","class") if rule.get(k)]
    if len(fields)>1:priority=60
    elif rule.get("form") or rule.get("subtype") or rule.get("species"):priority=50
    elif rule.get("faction"):priority=40
    elif rule.get("class"):priority=30
    elif rule.get("module"):priority=20
    else:priority=10
    return (-priority,-len(fields),-sum(bool(rule.get(k)) for k in ("module","category")),-rule.get("priority",0),rule["id"])

def choose(config,available,subject,category,module=None,job_style=None,default=None):
    module=module or active_module_id();subject=subject or {}
    mode=config.get("rule_mode")
    if not mode:return None
    if job_style:
        if job_style not in available and job_style!=MODULE_DEFAULT:raise ValueError("Unknown artstyle")
        return {"style_id":default if job_style==MODULE_DEFAULT else job_style,"source":"job","explicit":job_style!=MODULE_DEFAULT}
    if mode=="uniform_global":
        scope=config.get("uniform_scope",{})
        covered=(not scope.get("modules") or module in scope["modules"]) and (not scope.get("categories") or category in scope["categories"])
        if covered:
            style=config.get("global_style")
            return {"style_id":style or default,"source":"uniform_global" if style else "module_default","explicit":bool(style)}
        return {"style_id":default,"source":"module_default","explicit":False}
    # Explicit character exception is allowed in both module-default and
    # exceptions modes, but not a uniform-global covered category.
    individual=subject.get("artstyle_override")
    if individual in available or individual==MODULE_DEFAULT:
        return {"style_id":default if individual==MODULE_DEFAULT else individual,"source":"character","explicit":individual!=MODULE_DEFAULT}
    if mode=="global_exceptions":
        matching=sorted((r for r in config.get("rules",[]) if matches(r,subject,module,category) and (r["style_id"] in available or r["style_id"]==MODULE_DEFAULT)),key=rank)
        if matching:
            rule=matching[0];sid=rule["style_id"]
            return {"style_id":default if sid==MODULE_DEFAULT else sid,"source":"rule","rule":copy.deepcopy(rule),"explicit":sid!=MODULE_DEFAULT}
        # Existing category overrides remain valid as named exceptions;
        # new structured rules take precedence.
        for sid,origin in ((config.get("module_category_styles",{}).get(module,{}).get(category),"legacy_module_category"),(config.get("category_styles",{}).get(category),"legacy_category"),(config.get("module_styles",{}).get(module),"legacy_module"),(config.get("global_style"),"global")):
            if sid in available:return {"style_id":sid,"source":origin,"explicit":True}
    return {"style_id":default,"source":"module_default","explicit":False}

def installation_policy():
    from . import global_art
    with global_art.LOCK:
        c=global_art._state()["settings"]
        policy=copy.deepcopy(c.get("art_direction") or {})
        policy["module_styles"]={**copy.deepcopy(c.get("styles",{})),**policy.get("module_styles",{})}
        return policy

def catalogue(mid):
    from .module_registry import get_module
    from .art_direction import CATEGORIES
    r=get_module(mid)
    if not r or not r.get("valid"):raise ValueError("Unknown module")
    d=r["data"];forms=[];subtypes=[];species_map={}
    for fid,p in d.get("species",{}).items():
        sid=p.get("species",fid)
        rec=species_map.setdefault(sid,{"id":sid,"name":sid.replace("_"," ").replace("-"," ").title(),"faction_ids":[]})
        rec["faction_ids"].append(fid)
        for sub in p.get("subtypes",[]):
            subtypes.append({"id":sub["id"],"name":sub["name"],"species":sid,"faction_id":fid})
            forms.extend({"id":f["value"],"name":f["value"],"species":sid,"subtype":sub["id"],"faction_id":fid} for f in sub.get("forms",[]))
    species=list(species_map.values()) or [{"id":"human","name":"Human","faction_ids":[]}]
    for rec in species:
        if len(rec["faction_ids"])==1:
            fid=rec["faction_ids"][0];rec["faction_id"]=fid;rec["name"]=d.get("species",{}).get(fid,{}).get("name",rec["name"])
    factions=[{"id":k,"name":v.get("name",k),"dimension":"faction"} for k,v in d.get("factions",{}).get("factions",{}).items()]
    for dim in d.get("groupings",[]):
        if dim["id"]=="faction":continue
        factions.extend({"id":v["id"],"name":v["name"],"dimension":dim["id"]} for v in dim["members"])
    return {"module_id":mid,"species":species,"subtypes":subtypes,"forms":forms,"factions":factions,"classes":[{"id":v["id"],"name":v["name"]} for v in d.get("classes",[])],"categories":list(CATEGORIES),"default_style":d.get("generation",{}).get("artstyle")}

def asset_scope(item):
    """Match authored class/species/faction icon selectors when available."""
    category=item.get("category");spec=item.get("spec",{})
    ident=spec.get("id") or item.get("id")
    if not isinstance(ident,str):return {}
    if category=="class":return {"archetype":ident}
    if category=="species":
        profile=read("species",{}).get(ident,{})
        return {"species":profile.get("species",ident)}
    if category in ("faction","group"):
        return {"faction_id":ident.split(":")[-1]}
    return {}
