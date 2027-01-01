"""Optional, fictional agent dossiers and bounded cover identities.

Only a module's authored cover definition can grant mechanics. Personal ratings,
cultural origin, name, appearance, loyalty narrative and languages never grant
intrinsic combat strength. Cover selection is explicit, reversible and owner-local.
"""
from __future__ import annotations
import copy,random,re,math
from .compatibility import _peek
from .groupings import group_fields
VERSION=1
RATINGS=("loyalty","discretion","determination","analysis")
STATS={"attack","defense","initiative","status_accuracy","status_resistance","healing","crit","accuracy","evasion","resistance"}
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,63}$")

def config(data=None):
    raw=data.get("agent_identity",{}) if data is not None else _peek("agent_identity",{})
    return raw if isinstance(raw,dict) and raw.get("enabled") is True else {}

def validate_config(data):
    raw=data.get("agent_identity",{})
    if not raw:return
    from .module_registry import require,number
    from .groupings import definitions
    fields={"enabled","culture_dimension","profession_dimension","loyalty_dimension","specialization_dimension","culture_languages","additional_languages","cover_names","covers","starting_cover","clearances","rank_titles"}
    require(isinstance(raw,dict) and set(raw)<=fields and type(raw.get("enabled")) is bool,"Invalid agent identity")
    if not raw["enabled"]:return
    groups={d["id"]:d for d in definitions(data)}
    dimensions=[raw.get(k) for k in ("culture_dimension","profession_dimension","loyalty_dimension","specialization_dimension")]
    require(all(isinstance(x,str) and x in groups for x in dimensions) and len(set(dimensions))==4,"Invalid agent identity dimensions")
    # Explicit safety: culture, loyalty narrative and language cannot grant a
    # class constraint, resistances, combat aptitude/growth or innate passives.
    for dim in (raw["culture_dimension"],raw["loyalty_dimension"]):
        for m in groups[dim]["members"]:
            require(not any(m.get(k) for k in ("classes","species","attribute_bonus","growth_bonus","resistances","passives")),"Narrative demographic/loyalty dimensions cannot grant combat mechanics")
    def strings(values,maximum=100,max_len=100,min_len=1):
        return isinstance(values,list) and min_len<=len(values)<=maximum and all(isinstance(v,str) and 1<=len(v.strip())<=max_len for v in values) and len(set(values))==len(values)
    languages=raw.get("culture_languages")
    require(isinstance(languages,dict) and set(languages)=={m["id"] for m in groups[raw["culture_dimension"]]["members"]},"Invalid culture languages")
    require(all(strings(v,20) for v in languages.values()) and strings(raw.get("additional_languages"),200),"Invalid agent languages")
    require(strings(raw.get("cover_names"),1000,160) and strings(raw.get("rank_titles"),12),"Invalid name or rank list")
    require(len(raw["rank_titles"])>=len(data["rarity"]),"Agent rank titles must cover all ranks")
    classes={c["id"] for c in data["classes"]};abilities={a["id"]:a for a in data["abilities"]}
    presets={r["id"] for r in data.get("identity_rules",{}).get("costume",{}).get("presets",[])}
    cover_fields={"id","name","description","classes","unlock_level","mods","intel_bonus","influence_bonus","exposure_delta","mission_types","equipment_tags","abilities","preset"}
    covers=raw.get("covers")
    require(isinstance(covers,list) and 1<=len(covers)<=40,"Invalid cover count")
    ids=set();used_presets=set()
    for c in covers:
        require(isinstance(c,dict) and set(c)<=cover_fields and isinstance(c.get("id"),str) and _ID.fullmatch(c["id"]) and c["id"] not in ids,"Invalid cover ID")
        ids.add(c["id"]);require(isinstance(c.get("name"),str) and 1<=len(c["name"])<=100 and isinstance(c.get("description"),str) and 1<=len(c["description"])<=500,"Invalid cover text")
        require(isinstance(c.get("classes"),list) and set(c["classes"])<=classes,"Unknown cover class")
        require(type(c.get("unlock_level")) is int and 1<=c["unlock_level"]<=max(x["max_level"] for x in data["rarity"]),"Invalid cover unlock level")
        mods=c.get("mods",{});require(isinstance(mods,dict) and len(mods)<=6 and set(mods)<=STATS,"Invalid cover modifiers")
        for stat,power in mods.items():number(power,-.08,.08,"cover modifier "+stat)
        for k,lo,hi in (("intel_bonus",0,2),("influence_bonus",0,2),("exposure_delta",-8,8)):
            require(type(c.get(k,0)) is int and lo<=c.get(k,0)<=hi,"Invalid "+k)
        require(strings(c.get("mission_types"),12,64) and strings(c.get("equipment_tags",[]),20,64,0),"Invalid cover mission/equipment tags")
        require(set(c.get("equipment_tags",[]))<=set(data.get("gear_rules",{}).get("categories",{})),"Unknown cover equipment category")
        require(isinstance(c.get("abilities",[]),list) and len(c.get("abilities",[]))<=2 and len(set(c.get("abilities",[])))==len(c.get("abilities",[])) and all(a in abilities and abilities[a].get("category")!="passive" for a in c.get("abilities",[])),"Invalid cover action")
        # A preset is cosmetic artwork associated with exactly one cover.
        require(c.get("preset") in presets and c["preset"] not in used_presets,"Invalid or duplicate cover costume preset");used_presets.add(c["preset"])
    starting=next((c for c in covers if c["id"]==raw.get("starting_cover")),None)
    require(starting is not None and not starting["classes"] and starting["unlock_level"]==1,"Starting cover must be universally eligible")
    clearances=raw.get("clearances")
    require(isinstance(clearances,list) and 1<=len(clearances)<=20,"Invalid security clearances")
    prev=0
    for row in clearances:
        require(isinstance(row,dict) and set(row)=={"level","name"} and type(row["level"]) is int and prev<row["level"]<=1000 and isinstance(row["name"],str) and 1<=len(row["name"])<=100,"Invalid clearance threshold")
        prev=row["level"]
    require(clearances[0]["level"]==1,"Clearances must start at level 1")

def _rng(state,domain):return random.Random(str(state.get("seed",0))+":agent-dossier:v1:"+domain)
def _eligible(state,cover):
    return int(state.get("level",1))>=cover["unlock_level"] and (not cover["classes"] or state.get("archetype") in cover["classes"])

def assign(state):
    cfg=config()
    if not cfg or "agent_dossier" in state:return False
    group=group_fields(state)["groups"];r=_rng(state,"language")
    native=cfg["culture_languages"].get(group.get(cfg["culture_dimension"]),[])
    if not native:native=cfg["additional_languages"]
    languages=[r.choice(native)]
    pool=[x for x in cfg["additional_languages"] if x not in languages]
    languages+=r.sample(pool,min(len(pool),r.choice([0,1,1,2])))
    # Same seed gives exactly the same noncombat personal ratings regardless of
    # origin, gender, appearance, affiliation, or narrative loyalty category.
    ratings={key:_rng(state,"rating:"+key).randint(35,90) for key in RATINGS}
    starting=cfg["starting_cover"]
    eligible=[c["id"] for c in cfg["covers"] if c["id"]!=starting and c["unlock_level"]==1 and _eligible(state,c)]
    initial=[starting]+([_rng(state,"starting-cover").choice(eligible)] if eligible else [])
    name_rng=_rng(state,"cover-name")
    state["agent_dossier"]={"version":VERSION,"ratings":ratings,"languages":languages,"cover_name":name_rng.choice(cfg["cover_names"]) if name_rng.random()<.75 else None,"cover_ids":initial,"active_cover":starting}
    return True

def _portrait(state,preset):
    # Existing gallery remains sole owner of media. Prefer active matching
    # picture; otherwise latest matching costume. No new generation on reads.
    current=state.get("private_art_current",{})
    if current.get("costume",{}).get("preset")==preset:return current.get("id")
    choices=[v for v in state.get("private_art_history",[]) if v.get("costume",{}).get("preset")==preset and isinstance(v.get("id"),str)]
    return max(choices,key=lambda v:v.get("created",0))["id"] if choices else None

def _trusted(state,c):
    from .rpg import ability_available
    known={a["id"]:a for a in _peek("abilities",[]) if a["id"] in c.get("abilities",[])}
    permitted=[k for k in c.get("abilities",[]) if k in known and ability_available(state,known[k])]
    return {**copy.deepcopy(c),"abilities":permitted,"portrait":_portrait(state,c["preset"])}

def legal_covers(state):
    cfg=config()
    if not cfg:return []
    dossier=state.get("agent_dossier",{})
    unlocked=set(dossier.get("cover_ids",[])) if dossier else {cfg["starting_cover"]}
    return [_trusted(state,c) for c in cfg["covers"] if c["id"] in unlocked and _eligible(state,c)]

def cover_view(state):
    cfg=config()
    if not cfg:return None
    d=state.get("agent_dossier",{});wanted=d.get("active_cover",cfg["starting_cover"])
    legal=legal_covers(state)
    return next((c for c in legal if c["id"]==wanted),next((c for c in legal if c["id"]==cfg["starting_cover"]),None))

def unlock(state,cover_id):
    cfg=config()
    if not cfg:raise ValueError("Cover identities disabled")
    assign(state);d=state["agent_dossier"]
    cover=next((c for c in cfg["covers"] if c["id"]==cover_id),None)
    if not cover or not _eligible(state,cover):raise ValueError("Cover requires a compatible class and level")
    if cover_id not in d["cover_ids"]:d["cover_ids"].append(cover_id);return True
    return False

def select_cover(state,cover_id):
    cfg=config()
    if not cfg:raise ValueError("Cover identities disabled")
    assign(state)
    if cover_id not in {c["id"] for c in legal_covers(state)}:raise ValueError("Cover must be unlocked and compatible")
    changed=state["agent_dossier"]["active_cover"]!=cover_id
    state["agent_dossier"]["active_cover"]=cover_id
    return changed

def validate_state(state):
    cfg=config();d=state.get("agent_dossier")
    if d is None:return
    if not cfg or not isinstance(d,dict) or set(d)!={"version","ratings","languages","cover_name","cover_ids","active_cover"} or type(d.get("version")) is not int or d["version"]!=VERSION:raise ValueError("Invalid agent dossier")
    scores=d["ratings"]
    expected={key:_rng(state,"rating:"+key).randint(35,90) for key in RATINGS}
    if not isinstance(scores,dict) or scores!=expected or any(type(v) is not int for v in scores.values()):raise ValueError("Invalid authored agent ratings")
    language_pool=set(cfg["additional_languages"])|{x for v in cfg["culture_languages"].values() for x in v}
    if not isinstance(d["languages"],list) or not 1<=len(d["languages"])<=3 or not all(isinstance(x,str) and x in language_pool for x in d["languages"]) or len(set(d["languages"]))!=len(d["languages"]):raise ValueError("Invalid agent languages")
    if d["cover_name"] is not None and d["cover_name"] not in cfg["cover_names"]:raise ValueError("Invalid fictional cover name")
    ids={c["id"] for c in cfg["covers"]};unlocked=d["cover_ids"]
    if not isinstance(unlocked,list) or not 1<=len(unlocked)<=len(ids) or not all(isinstance(x,str) and x in ids for x in unlocked) or len(set(unlocked))!=len(unlocked) or cfg["starting_cover"] not in unlocked or d["active_cover"] not in unlocked:raise ValueError("Invalid unlocked cover identity")
    # A sandbox manual level/class reduction can make a learned cover temporarily
    # unavailable. It is not deleted; legal_covers filters current eligibility.

def view(state,detail=True):
    cfg=config()
    if not cfg:return None
    d=state.get("agent_dossier",{});g=group_fields(state);labels=g["group_labels"]
    identity=state.get("identity",{});level=int(state.get("level",1));rank=int(state.get("rank",1))
    clearance=next((x["name"] for x in reversed(cfg["clearances"]) if level>=x["level"]),cfg["clearances"][0]["name"])
    active=cover_view(state)
    result={"initialized":bool(d),"codename":identity.get("alias",state.get("assigned_alias","")),"cover_name":d.get("cover_name"),"rank":cfg["rank_titles"][min(rank,len(cfg["rank_titles"]))-1],"clearance":clearance,
            "professional_background":labels.get(cfg["profession_dimension"]),"loyalty_profile":labels.get(cfg["loyalty_dimension"]),"cultural_origin":labels.get(cfg["culture_dimension"]),"specialization":labels.get(cfg["specialization_dimension"]),
            "active_cover":active["id"] if active else None,"active_cover_name":active["name"] if active else None}
    if detail:
        unlocked=set(d.get("cover_ids",[cfg["starting_cover"]]))
        result.update(ratings=copy.deepcopy(d.get("ratings",{})),languages=list(d.get("languages",[])),covers=[{**_trusted(state,c),"unlocked":c["id"] in unlocked,"eligible":_eligible(state,c)} for c in cfg["covers"]])
    return result

def bio_facts(state):
    v=view(state,False)
    if not v:return {}
    d=state.get("agent_dossier",{})
    return {"agent_dossier":{**{k:x for k,x in v.items() if k not in ("active_cover","active_cover_name","initialized")},
           "languages":d.get("languages",[]),"fiction_rule":"Fictional 1960s–1970s RPG identity. Discuss only personal history, relationships, motivations and atmosphere; never provide real operational methods, technical instructions, actual secrets, or ways to impersonate real persons. Names, organization, background and loyalty are assigned fictional facts, not demographic judgments. Narrative text cannot change combat statistics, skills, cover or clearance."}}

def catalog():
    cfg=config()
    if not cfg:return {"enabled":False}
    return {"enabled":True,"covers":copy.deepcopy(cfg["covers"]),"rank_titles":list(cfg["rank_titles"]),"clearances":copy.deepcopy(cfg["clearances"])}
