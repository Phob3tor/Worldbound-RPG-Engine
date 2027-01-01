"""Optional module-authored anatomy taxonomy, physical compatibility and combat.

All authoritative facts originate from the installed subtype definition. No
portrait or biography output can change motion, equipment or taxon membership.
Battle modifiers are bounded and snapshot with the ordinary combat state.
"""
from __future__ import annotations
import copy,math,re,random
from .content import read

VERSION=1
FIELDS=("taxon_id","taxon_name","variant_kind","scientific_name","anatomy_id","size_id","movement_ids","habitat_ids","natural_slots")
SELECTORS={"anatomies":"anatomy_id","sizes":"size_id","movements":"movement_ids","habitats":"habitat_ids","taxa":"taxon_id"}
MOD_CAP={"initiative":.16,"defense":.12,"evasion":.06,"accuracy":.04,"status_resistance":.10,"resistance":.05}
MULTIPLICATIVE={"initiative","defense"}
PHASES=("young_adult","adult","mature")
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,99}$")

def config(data=None):
    if data is not None:cfg=data.get("anatomy",{})
    else:
        from .compatibility import _peek
        cfg=_peek("anatomy",{})
    return cfg if isinstance(cfg,dict) and cfg.get("enabled") is True else {}

def catalog():
    """Only module-authored public definitions, not an account record."""
    cfg=config()
    return copy.deepcopy(cfg) if cfg else {"enabled":False}

def variant(faction,subtype,data=None):
    if data is None:
        from .compatibility import _peek
        profiles=_peek("species",{})
    else:profiles=data.get("species",{})
    p=profiles.get(faction,{})
    return next((v for v in p.get("subtypes",[]) if v.get("id")==subtype),None)

def definition_for(state,data=None):
    if not config(data):return None
    f=state.get("faction_id") or state.get("faction")
    return variant(f,state.get("subtype"),data)

def facts(state,data=None):
    """JSON-safe authoritative identity, recomputed rather than trusting state."""
    cfg=config(data)
    if not cfg:return {}
    t=definition_for(state,data)
    if not t:return {}
    out={k:copy.deepcopy(t[k]) for k in FIELDS}
    anatomy=cfg["types"][out["anatomy_id"]];size=cfg["sizes"][out["size_id"]]
    out.update(anatomy_name=anatomy["name"],size_name=size["name"],
               movement_names=[cfg["movements"][k]["name"] for k in out["movement_ids"]],
               habitat_names=[cfg["habitats"][k]["name"] for k in out["habitat_ids"]])
    # Existing engine age/height remain technical internal values. An animal's
    # actual life phase is reproducible and is what UI/LLM receives.
    rng=random.Random(str(state.get("seed",0))+":life-phase:v1")
    phase=rng.choices(PHASES,weights=[.25,.60,.15])[0]
    out["age_phase"]=phase
    if cfg.get("age_phases"):
        out["age_phase_name"]=cfg["age_phases"][phase]
    for key in ("envelope_type","energy_economy"):
        if key in t:out[key]=t[key]
    if cfg.get("origin_from_habitat"):
        out["origin_habitat_id"]=random.Random(str(state.get("seed",0))+":native-habitat:v1").choice(out["habitat_ids"])
    if "lifespan_years" in t:
        lo,hi=t["lifespan_years"];ratio={"young_adult":.18,"adult":.45,"mature":.72}[phase]
        years=max(.1,round(rng.uniform(lo,hi)*ratio,1));out["animal_age_years"]=years
    return out

def assign(state):
    if not config():return state
    f=facts(state)
    if not f:raise ValueError("Missing canonical anatomy variant")
    state.update(f);state["anatomy_version"]=VERSION
    if f.get("origin_habitat_id"):state["origin"]=f["origin_habitat_id"]
    return state

def matches(f,requirements):
    for key,field in SELECTORS.items():
        wanted=requirements.get(key)
        if wanted:
            value=f.get(field)
            if isinstance(value,list):
                if not set(value).intersection(wanted):return False
            elif value not in wanted:return False
    return True

def allowed_class(faction,subtype,cl,data=None):
    cfg=config(data)
    if not cfg or not subtype:return True
    v=variant(faction,subtype,data)
    if not v:return False
    t=cfg["types"][v["anatomy_id"]]
    if v.get("allowed_classes") and cl not in v["allowed_classes"]:return False
    if t.get("allowed_classes") and cl not in t["allowed_classes"]:return False
    return matches(v,cfg.get("class_requirements",{}).get(cl,{}))

def ability_allowed(state,ability,data=None):
    cfg=config(data)
    if not cfg:return True
    if not any(ability.get(k) for k in SELECTORS) and not any(t.get("allowed_abilities") or t.get("denied_abilities") for t in cfg["types"].values()):
        withdrawal={m.get("withdraw_status") for m in cfg["movements"].values() if m.get("withdraw_status")}
        if not any(e.get("status") in withdrawal for e in ability.get("effects",[])):return True
    f=definition_for(state,data)
    if not f:return not any(ability.get(k) for k in SELECTORS)
    if not matches(f,ability):return False
    t=cfg["types"][f["anatomy_id"]]
    aid=ability.get("id")
    if t.get("allowed_abilities") and aid not in t["allowed_abilities"]:return False
    if aid in t.get("denied_abilities",[]):return False
    # A withdrawal status can only be used by a creature with the configured
    # movement. An imported loadout cannot circumvent the physical restriction.
    for e in ability.get("effects",[]):
        if e.get("op")!="status":continue
        for mid,m in cfg["movements"].items():
            if m.get("withdraw_status")==e.get("status") and mid not in f["movement_ids"]:return False
    return True

def gear_slot_allowed(state,slots):
    cfg=config()
    if not cfg:return True
    f=definition_for(state)
    return bool(f) and set(slots)<=set(f["natural_slots"]) and set(slots)<=set(cfg["types"][f["anatomy_id"]]["allowed_slots"])

def gear_requirement_matches(state,field,allowed):
    f=definition_for(state)
    if not f:return False
    return bool(matches(f,{field:allowed}))

def known_requirements(data):
    cfg=config(data)
    if not cfg:return {}
    return {"anatomies":set(cfg["types"]),"sizes":set(cfg["sizes"]),"movements":set(cfg["movements"]),
            "habitats":set(cfg["habitats"]),"taxa":{v["taxon_id"] for p in data.get("species",{}).values() for v in p.get("subtypes",[])}}

def validate(data):
    cfg=config(data)
    raw=data.get("anatomy")
    if raw is not None and (not isinstance(raw,dict) or type(raw.get("enabled")) is not bool):raise ValueError("Anatomy: invalid enabled configuration")
    if not cfg:
        if any(r.get("anatomy_conditions") for r in data.get("synergies",[])):raise ValueError("Anatomy: synergy requires enabled anatomy")
        return
    def need(ok,msg):
        if not ok:raise ValueError("Anatomy: "+msg)
    def number(v,lo,hi):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
    def string(v,maxlen=200):return isinstance(v,str) and 0<len(v)<=maxlen
    def list_ids(v,known,min_=1):return isinstance(v,list) and min_<=len(v)<=300 and len(set(v))==len(v) and set(v)<=set(known)
    need(type(cfg.get("origin_from_habitat",False)) is bool,"invalid habitat origin flag")
    if "age_phases" in cfg:need(isinstance(cfg["age_phases"],dict) and set(cfg["age_phases"])==set(PHASES) and all(string(v) for v in cfg["age_phases"].values()),"invalid development phase labels")
    origin_values={x["value"] for x in data.get("appearance",{}).get("origin",[])}
    classes={x["id"] for x in data["classes"]};abilities={a["id"] for a in data["abilities"]}
    statuses={x["id"]:x for x in data.get("status_effects",[])}
    damage=set(data["damage_types"]);slots=set(data.get("gear_rules",{}).get("slots",[]))
    scenes=set(data.get("prompts",{}).get("catalog",{}).get("scenes",{}))
    def modifiers(d):
        need(isinstance(d,dict) and all(k in MOD_CAP and number(v,-MOD_CAP[k],MOD_CAP[k]) for k,v in d.items()),"invalid bounded modifiers")
    for section in ("types","sizes","movements","habitats"):
        m=cfg.get(section)
        need(isinstance(m,dict) and 1<=len(m)<=100,"invalid "+section)
        for id,d in m.items():
            need(isinstance(id,str) and _ID.fullmatch(id) and isinstance(d,dict) and string(d.get("name")),"invalid "+section+" ID/name")
            modifiers(d.get("modifiers",{}))
            resist=d.get("damage_resistances",{});need(isinstance(resist,dict) and all(k in damage and number(v,-.1,.1) for k,v in resist.items()),"invalid damage resistance")
    for id,t in cfg["types"].items():
        need(list_ids(t.get("allowed_movements"),cfg["movements"]),"invalid anatomy movement: "+id)
        need(list_ids(t.get("allowed_slots"),slots),"invalid anatomy slots: "+id)
        if t.get("allowed_classes"):need(list_ids(t["allowed_classes"],classes),"unknown anatomy classes "+id)
        for k in ("allowed_abilities","denied_abilities"):
            if t.get(k):need(list_ids(t[k],abilities),"unknown anatomy ability "+id)
        if t.get("status_immunities"):
            need(list_ids(t["status_immunities"],{k for k,s in statuses.items() if s["kind"]=="negative"}) and len(t["status_immunities"])<=3,"invalid anatomy status immunity")
    for id,m in cfg["movements"].items():
        if "ground_mitigation" in m:need(number(m["ground_mitigation"],0,.25),"invalid ground mitigation")
        if "withdraw_status" in m:
            st=statuses.get(m["withdraw_status"]);need(st is not None and st["kind"]=="positive","invalid withdrawal status")
    seen_scenes=set()
    for id,h in cfg["habitats"].items():
        need(list_ids(h.get("scene_ids"),scenes),"invalid habitat scenes "+id)
        need(not seen_scenes.intersection(h["scene_ids"]),"ambiguous habitat scene")
        seen_scenes.update(h["scene_ids"]);modifiers(h.get("matched_modifiers",{}))
        moves=h.get("movement_bonuses",{});need(isinstance(moves,dict) and set(moves)<=set(cfg["movements"]),"unknown habitat movement")
        for d in moves.values():modifiers(d)
    need(bool(data.get("species")),"requires species profiles")
    taxa={};variants=[]
    for f,p in data["species"].items():
        for v in p.get("subtypes",[]):
            need(all(k in v for k in FIELDS),"missing variant taxonomy "+v.get("id","?"))
            need(isinstance(v["taxon_id"],str) and _ID.fullmatch(v["taxon_id"]),"invalid taxon ID")
            need(string(v["taxon_name"]) and string(v["scientific_name"]),"invalid taxon names")
            for k in ("envelope_type","energy_economy"):
                if k in v:need(string(v[k]),"invalid anatomy descriptor "+k)
            need(v["variant_kind"] in ("species","subspecies","breed","form"),"unknown variant kind")
            if v["taxon_id"] in taxa:need(taxa[v["taxon_id"]]==v["taxon_name"],"inconsistent taxon name")
            taxa[v["taxon_id"]]=v["taxon_name"]
            aid=v["anatomy_id"];need(aid in cfg["types"] and v["size_id"] in cfg["sizes"],"unknown body type/size")
            t=cfg["types"][aid];need(list_ids(v["movement_ids"],t["allowed_movements"]),"incompatible variant movement "+v["id"])
            need(list_ids(v["habitat_ids"],cfg["habitats"]),"unknown variant habitat "+v["id"])
            if cfg.get("origin_from_habitat"):need(set(v["habitat_ids"])<=origin_values,"habitats absent from origin appearance pool")
            need(list_ids(v["natural_slots"],t["allowed_slots"]),"impossible natural slot "+v["id"])
            if v.get("allowed_classes"):need(list_ids(v["allowed_classes"],p["allowed_classes"]),"unknown variant class")
            if "lifespan_years" in v:
                years=v["lifespan_years"];need(isinstance(years,list) and len(years)==2 and number(years[0],.1,250) and number(years[1],years[0],250),"invalid lifespan")
            variants.append((f,v))
    known=known_requirements(data)
    for cl,r in cfg.get("class_requirements",{}).items():
        need(cl in classes and isinstance(r,dict) and all(k in known and list_ids(v,known[k]) for k,v in r.items()),"unknown class anatomy restriction")
    for a in data.get("abilities",[]):
        for k in SELECTORS:
            if k in a:need(list_ids(a[k],known[k]),"unknown ability anatomy requirement: "+a["id"])
        for flag in ("grounded","movement_counter"):
            if flag in a:need(type(a[flag]) is bool,"invalid ability movement flag")
    from .individualization import generic_definitions
    raw_traits=data.get("individualization",{})
    trait_ids=(set(generic_definitions())|{r["id"] for r in raw_traits.get("traits",[])})-set(raw_traits.get("exclude_traits",[]))
    dimensions={"anatomy":known["anatomies"],"size":known["sizes"],"movement":known["movements"],"habitat":known["habitats"],"taxon":known["taxa"],"trait":trait_ids}
    for r in data.get("synergies",[]):
        cond=r.get("anatomy_conditions",{})
        need(isinstance(cond,dict) and set(cond)<=set(dimensions),"invalid anatomy synergy dimensions")
        for dim,rule in cond.items():
            need(isinstance(rule,dict) and bool(rule) and set(rule)<={"same","distinct","members"},"invalid anatomy synergy rule")
            for k in ("same","distinct"):need(type(rule.get(k,0)) is int and 0<=rule.get(k,0)<=5,"invalid synergy count")
            members=rule.get("members",{});need(isinstance(members,dict) and all(k in dimensions[dim] and type(v) is int and 1<=v<=5 for k,v in members.items()),"unknown anatomy synergy member")
    for f,v in variants:
        p=data["species"][f]
        need(any(allowed_class(f,v["id"],cl,data) for cl in p["allowed_classes"]),"no valid class for "+v["id"])
    # Generic inventory can be acquired without a selected wearer. Still reject
    # equipment templates that cannot physically fit *any* authored variant.
    gear=data.get("gear_rules",{});categories=gear.get("categories",{})
    def req_match(f,v,requirements):
        if any(not vals for k,vals in requirements.items() if k in set(SELECTORS)|{"factions","species","subtypes","classes"}):return False
        if not matches(v,requirements):return False
        for key,val in (("factions",f),("species",data["species"][f]["species"]),("subtypes",v["id"])):
            if requirements.get(key) and val not in requirements[key]:return False
        if requirements.get("classes") and not any(cl in data["species"][f]["allowed_classes"] and allowed_class(f,v["id"],cl,data) for cl in requirements["classes"]):return False
        return True
    def hard_reqs(defn,conditional=True):
        fields=set(SELECTORS)|{"factions","species","subtypes","classes"}
        out={k:defn[k] for k in fields if defn.get(k)}
        if conditional:
            for k,vals in defn.get("requirements",{}).items():
                if k in fields and vals:out[k]=set(out[k])&set(vals) if k in out else vals
        return out
    def feasible(native,row,generated=True):
        cat=categories.get(row.get("category",native),{})
        anchors=row.get("slots",cat.get("slots",[native]))
        for anchor in anchors:
            occupies=[anchor,*row.get("occupies",cat.get("occupies",{})).get(anchor,[])]
            reqs=[hard_reqs(cat),hard_reqs(row,not generated or row.get("binding_chance",1)>=1)]
            for slot in occupies:
                if gear.get("slot_factions",{}).get(slot):reqs.append({"factions":gear["slot_factions"][slot]})
                reqs.append(gear.get("slot_requirements",{}).get(slot,{}))
            reqs.append(cat.get("slot_requirements",{}).get(anchor,{}))
            if any(set(occupies)<=set(v["natural_slots"]) and all(req_match(f,v,r) for r in reqs) for f,v in variants):return True
        return False
    bases=gear.get("bases",{})
    if isinstance(bases,dict):
        for slot,rows in bases.items():
            for row in rows:need(feasible(slot,row),"unwearable natural adaptation "+row["id"])
    for row in data.get("equipment",[]):
        need(feasible(row["slot"],row,False),"unwearable catalog adaptation "+row["id"])

def validate_state(state):
    if not config():return
    f=facts(state)
    if not f:raise ValueError("Unknown character anatomy")
    if state.get("anatomy_version") is None:
        # Compatible migration of a module that later opts into anatomy.
        assign(state)
    elif state.get("anatomy_version")!=VERSION or any(state.get(k)!=f[k] for k in ("taxon_id","variant_kind","anatomy_id","size_id","movement_ids","habitat_ids","natural_slots")):
        raise ValueError("Character anatomy facts do not match authored variant")
    else:state.update(f)  # refresh presentation labels from the trusted module
    if f.get("origin_habitat_id"):state["origin"]=f["origin_habitat_id"]
    if not allowed_class(state["faction_id"],state["subtype"],state["archetype"]):raise ValueError("Anatomically incompatible class")
    from .content import abilities
    defs=abilities()
    if any(id in defs and not ability_allowed(state,defs[id]) for id in state.get("abilities",{})):raise ValueError("Anatomically incompatible learned ability")
    from .gear_rules import compatible_gear
    if any(not compatible_gear(item,state,slot) for slot,item in state.get("equipment",{}).items()):raise ValueError("Anatomically incompatible natural adaptation")

def _merge_mods(*parts):
    out={}
    for d in parts:
        for k,v in d.items():out[k]=out.get(k,0)+v
    return {k:round(max(-MOD_CAP[k],min(MOD_CAP[k],v)),6) for k,v in out.items()}

def stat_modifiers(state):
    cfg=config();f=facts(state)
    if not cfg or not f:return {}
    return _merge_mods(cfg["types"][f["anatomy_id"]].get("modifiers",{}),cfg["sizes"][f["size_id"]].get("modifiers",{}),
                       *(cfg["movements"][k].get("modifiers",{}) for k in f["movement_ids"]))

def adjust_stats(stats,state):
    for k,v in stat_modifiers(state).items():
        if k not in stats:continue
        stats[k]=round(max(1,stats[k]*(1+v)),3) if k in MULTIPLICATIVE else round(max(0,min(.95,stats[k]+v)),3)
    return stats

def unit_facts(state):
    cfg=config();f=facts(state)
    if not cfg or not f:return {}
    t=cfg["types"][f["anatomy_id"]];size=cfg["sizes"][f["size_id"]];movements=[cfg["movements"][k] for k in f["movement_ids"]]
    resist={}
    for d in (t,size,*movements):
        for k,v in d.get("damage_resistances",{}).items():resist[k]=round(max(-.12,min(.12,resist.get(k,0)+v)),4)
    from .individualization import trait_views
    return {**f,"trait_ids":[v["id"] for v in trait_views(state) if v.get("active")],"anatomy_version":VERSION,"anatomy_damage_resistances":resist,"anatomy_status_immunities":t.get("status_immunities",[]),
            "ground_mitigation":max([m.get("ground_mitigation",0) for m in movements],default=0),
            "withdraw_statuses":[m["withdraw_status"] for m in movements if m.get("withdraw_status")]}

def habitat_condition(scene):
    cfg=config()
    if not cfg:return None
    match=next(((id,h) for id,h in cfg["habitats"].items() if scene in h["scene_ids"]),None)
    if not match:return None
    id,h=match
    return {"habitat_id":id,"habitat_name":h["name"],"habitat_matched_modifiers":copy.deepcopy(h.get("matched_modifiers",{})),
            "habitat_movement_bonuses":copy.deepcopy(h.get("movement_bonuses",{})),"scene":scene}

def attach_habitat(s,condition):
    if not condition or not condition.get("habitat_id"):return
    id=condition["habitat_id"]
    matched=condition.get("habitat_matched_modifiers",{});moves=condition.get("habitat_movement_bonuses",{})
    s["habitat"]={"id":id,"name":condition.get("habitat_name",id)}
    s["habitat_condition"]={k:copy.deepcopy(v) for k,v in condition.items() if k.startswith("habitat_") or k=="scene"}
    for u in s["units"]:
        if not u.get("anatomy_version"):continue
        # A movement advantage is situational independent of a native habitat.
        mods=_merge_mods(matched if id in u.get("habitat_ids",[]) else {},*(moves.get(k,{}) for k in u.get("movement_ids",[])))
        # A separate, tighter environmental cap prevents size+habitat extremes.
        mods={k:max(-MOD_CAP[k]/2,min(MOD_CAP[k]/2,v)) for k,v in mods.items()}
        u["habitat_mods"]=mods;u["habitat_matched"]=id in u.get("habitat_ids",[])
    s["log"].append({"kind":"habitat","round":1,"name":s["habitat"]["name"],"description":"Moderate habitat and movement bonuses","targets":[u["id"] for u in s["units"] if u.get("habitat_mods")]})

def withdrawn(u,s=None):
    statuses=set(u.get("withdraw_statuses",[]))
    if not statuses:return False
    from .combat_resources import active_statuses
    return any(e["id"] in statuses for e in (active_statuses(s,u) if s is not None else u.get("effects",[])))
def target_filter(pool,a,enemy=True,s=None):
    if not enemy or a.get("movement_counter") or a.get("target") in ("all_enemies","random_enemies"):return pool
    visible=[u for u in pool if not withdrawn(u,s)]
    return visible or pool
def ground_factor(u,a):
    return 1-max(0,min(.25,u.get("ground_mitigation",0))) if a and a.get("grounded") else 1
