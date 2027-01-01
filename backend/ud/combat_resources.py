"""Bounded declarative resource pools; battle snapshots retain all values for replay."""
import math,re,copy
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def require(ok,msg):
    if not ok:raise ValueError(msg)

def validate_resources(data):
    raw=data.get("combat_resources",{})
    require(isinstance(raw,dict),"Invalid combat resources")
    defs=raw.get("definitions",[]);require(isinstance(defs,list) and len(defs)<=40,"Invalid resource definitions")
    require(raw.get("ap_mode","replace") in ("replace","both"),"Invalid resource AP mode")
    ids=set()
    for r in defs:
        require(isinstance(r,dict) and isinstance(r.get("id"),str) and ID.fullmatch(r["id"]) and r["id"] not in ids and r["id"]!="ap","Invalid resource ID")
        ids.add(r["id"])
        require(isinstance(r.get("name"),str) and r["name"],"Missing resource name")
        require(isinstance(r.get("color"),str) and re.fullmatch(r"#[0-9a-fA-F]{6}",r["color"]),"Invalid resource color")
        require(integer(r.get("max"),1,20) and integer(r.get("start"),0,r["max"]) and integer(r.get("regen",0),0,5) and integer(r.get("action_gain",0),0,5),"Invalid resource limits")
        require(r.get("polarity","positive") in ("positive","negative"),"Invalid resource polarity")
        require(r.get("regen_timing","turn") in ("turn","round"),"Invalid resource regeneration timing")
    habitat_regen=raw.get("habitat_regen",{})
    habitats=data.get("anatomy",{}).get("habitats",{})
    require(isinstance(habitat_regen,dict) and set(habitat_regen)<=set(habitats),"Unknown resource habitat")
    for h,mods in habitat_regen.items():
        require(isinstance(mods,dict) and set(mods)<=ids and all(integer(v,-2,2) for v in mods.values()),"Invalid habitat resource bonus")
    def pool(v):
        require(isinstance(v,list) and len(v)<=20 and len(set(v))==len(v) and set(v)<=ids,"Unknown or repeated resource pool")
    pool(raw.get("default",[]))
    classes={x["id"] for x in data.get("classes",[])}
    require(isinstance(raw.get("classes",{}),dict) and set(raw.get("classes",{}))<=classes,"Unknown resource class")
    for v in raw.get("classes",{}).values():pool(v)
    require(isinstance(raw.get("species",{}),dict) and set(raw.get("species",{}))<=set(data.get("species",{})),"Unknown resource species")
    for v in raw.get("species",{}).values():pool(v)
    from .groupings import known_group_requirements
    known=known_group_requirements(data)
    for dim,groups in raw.get("groups",{}).items():
        require("group:"+dim in known and isinstance(groups,dict) and set(groups)<=known["group:"+dim],"Unknown resource group")
        for v in groups.values():pool(v)
    def condition(value):
        require(isinstance(value,dict) and set(value)<={"resource","min","max"} and value.get("resource") in ids and integer(value.get("min"),0,20) and integer(value.get("max",20),value.get("min",0),20),"Invalid resource condition")
    # Optional virtual threshold conditions, deliberately never stun, silence,
    # tick damage, or recursively create an effect. They disappear the moment
    # their bounded headroom recovers and are not permanent injuries.
    thresholds=raw.get("threshold_statuses",[])
    sts={x["id"]:x for x in data.get("status_effects",[]) if isinstance(x,dict) and isinstance(x.get("id"),str)} if thresholds else {}
    require(isinstance(thresholds,list) and len(thresholds)<=8,"Invalid resource thresholds")
    seen=set()
    for t in thresholds:
        require(isinstance(t,dict) and set(t)=={"resource","max","status"} and t["resource"] in ids and integer(t["max"],0,20) and t["status"] in sts and t["status"] not in seen,"Invalid resource threshold")
        st=sts[t["status"]];cond=st.get("resource_condition",{})
        require(st["kind"]=="negative" and not any(st.get(k) for k in ("stun","silence","dot","hot","counter","immunity","invulnerability","resource_upkeep")) and cond.get("resource")==t["resource"] and cond.get("min",0)==0 and cond.get("max")==t["max"],"Threshold must be a non-ticking conditional debuff")
        seen.add(t["status"])
    for status in data.get("status_effects",[]):
        if "resource_condition" in status:condition(status["resource_condition"])
        if "resource_upkeep" in status:
            u=status["resource_upkeep"]
            require(status.get("kind")=="positive" and isinstance(u,dict) and set(u)<={"resource","amount","timing"} and u.get("resource") in ids and integer(u.get("amount"),1,5) and u.get("timing","turn") in ("turn","round"),"Invalid resource status upkeep")
    conditional_caps={"passive_mod":.15,"passive_type":.15,"round_heal":.10,"counter":.30,"passive_reflect":.15,"team_attack":.08,"kill_ap":2,"survive":.25}
    def conditional_passive(e):
        if "resource_condition" not in e:return
        condition(e["resource_condition"]);op=e.get("op");power=e.get("power",0)
        require(op in conditional_caps and (op!="passive_mod" or e.get("stat")!="hp") and type(power) in (int,float) and math.isfinite(power) and 0<=power<=conditional_caps[op],"Invalid resource-dependent passive")
    def equipment_walk(v):
        if isinstance(v,dict):
            for e in v.get("passive_effects",[]) if isinstance(v.get("passive_effects"),list) else []:
                conditional_passive(e)
            for x in v.values():equipment_walk(x)
        elif isinstance(v,list):
            for x in v:equipment_walk(x)
    equipment_walk(data.get("gear_rules",{}));equipment_walk(data.get("equipment",[]));equipment_walk(data.get("crafting",{}))
    for a in data.get("abilities",[]):
        for field in ("resource_costs","resource_gains"):
            if field not in a:continue
            val=a[field];require(isinstance(val,dict) and set(val)<=ids and all(integer(v,0 if field=="resource_gains" else 1,20) for v in val.values()),"Invalid ability resource "+field)
            if field=="resource_costs":require(bool(val),"Explicit resource costs must not be empty")
        for e in a.get("effects",[]):
            if "resource_condition" in e:
                require(a.get("category")=="passive","Resource condition requires a passive effect");conditional_passive(e)
            if e.get("op") in ("resource","drain_resource","transfer_resource"):
                require(e.get("resource") in ids and integer(e.get("power"),1,10),"Invalid resource effect")
                if e["op"]=="transfer_resource":require(e.get("direction","steal") in ("steal","give"),"Invalid resource transfer direction")
    return raw

def assign(unit,state,raw):
    if not raw:return unit
    ids=list(raw.get("classes",{}).get(state.get("archetype"),raw.get("default",[])))
    if raw.get("species"):ids+=raw["species"].get(state.get("faction_id"),[])
    if raw.get("groups"):
        from .groupings import groups_for
        groups=groups_for(state)
        for dim,values in raw["groups"].items():
            ids+=values.get(groups.get(dim),[])
    if unit.get("implant_granted_resources"):ids+=unit["implant_granted_resources"]
    from .development import resource_modifiers
    return assign_pools(unit,raw,ids,resource_modifiers(state))

def assign_pools(unit,raw,ids,modifiers=None):
    # Group grants are additive; duplicates do not create duplicate pools.
    defs={r["id"]:r for r in raw.get("definitions",[])}
    pools={};modifiers=modifiers or {}
    capacity=max(0,min(.15,modifiers.get("capacity",0)))
    regeneration=max(0,min(.15,modifiers.get("regeneration",0)))
    for id in dict.fromkeys(ids):
        if id not in defs:continue
        d=defs[id];s=unit["stats"]
        limit=int(max(1,min(20,d["max"]+s.get("resource_max:"+id,0))))
        if capacity:limit=min(20,limit+math.floor(limit*capacity+.5))
        start=int(max(0,min(limit,d["start"]+s.get("resource_start:"+id,0))))
        regen=int(max(0,min(5,d.get("regen",0)+s.get("resource_regen:"+id,0))))
        pools[id]={"id":id,"name":d["name"],"color":d["color"],"current":start,"max":limit,"regen":regen,"action_gain":d.get("action_gain",0)}
        if d.get("polarity")=="negative":pools[id]["polarity"]="negative"
        if d.get("regen_timing")=="round":pools[id]["regen_timing"]="round"
        if regeneration:pools[id].update(evolution_regen_pct=round(regeneration*100),evolution_regen_carry=0)
    if pools:
        unit["resources"]=pools
        if raw.get("threshold_statuses"):
            unit["resource_thresholds"]=[copy.deepcopy(t) for t in raw["threshold_statuses"] if t["resource"] in pools]
        if raw.get("ap_mode")=="both":unit["resource_ap_mode"]="both"
    return unit

def condition_met(u,condition):
    if not condition:return True
    if not isinstance(condition,dict):return False
    pool=u.get("resources",{}).get(condition.get("resource"))
    return bool(pool and condition.get("min",0)<=pool["current"]<=condition.get("max",20))

def active_passives(u):
    rows=u.get("passive_effects",[])
    return [p for p in rows if condition_met(u,p.get("resource_condition")) and (not p.get("time_states") or u.get("time_state_id") in p["time_states"])] if u.get("resource_passive_conditions") or u.get("time_state_id") else rows

def status_active(s,u,e):
    return condition_met(u,s.get("statuses",{}).get(e.get("id"),{}).get("resource_condition"))

def threshold_statuses(u):
    if u.get("hp",0)<=0:return []
    return [{"id":t["status"],"turns":1,"stacks":1,"source":u["id"],"threshold":True} for t in u.get("resource_thresholds",[]) if u["resources"][t["resource"]]["current"]<=t["max"]]

def active_statuses(s,u):
    rows=u.get("effects",[])
    if s.get("resource_status_conditions"):rows=[e for e in rows if status_active(s,u,e)]
    if u.get("resource_thresholds"):
        present={e["id"] for e in rows}
        rows=[*rows,*(e for e in threshold_statuses(u) if e["id"] not in present)]
    if s.get("encounter") and rows:
        from .encounter_rules import blocked_status
        rows=[e for e in rows if not blocked_status(s,u,e["id"])]
    return rows

def costs(a):return a.get("resource_costs")
def ap_cost(u,a):
    return a.get("ap",0) if costs(a) is None or u.get("resource_ap_mode")=="both" else 0
def legal(u,a):
    c=costs(a)
    if ap_cost(u,a)>u["ap"]:return False
    return c is None or all(k in u.get("resources",{}) and u["resources"][k]["current"]>=v for k,v in c.items())

def change(u,id,delta):
    p=u.get("resources",{}).get(id)
    if p is None:return 0
    before=p["current"];p["current"]=int(max(0,min(p["max"],before+delta)))
    return p["current"]-before

def event(s,source,target,id,delta,log):
    if delta:log(s,"resource",source["id"] if source else None,target["id"],resource=id,delta=delta,amount=abs(delta))

def spend(s,u,a,log):
    c=costs(a);u["ap"]-=ap_cost(u,a)
    if c is not None:
        for id,v in c.items():event(s,u,u,id,change(u,id,-v),log)

def configure_environment(s,raw):
    habitat=s.get("habitat",{}).get("id")
    bonus=raw.get("habitat_regen",{}).get(habitat,{})
    if bonus:s["resource_habitat_regen"]=copy.deepcopy(bonus)

def regenerate(s,u,log,timing="turn"):
    from .individualization import regeneration_amount
    from .environment_hazards import resource_penalty
    penalty=resource_penalty(s,u)
    for id,p in u.get("resources",{}).items():
        if p.get("regen_timing","turn")!=timing:continue
        bonus=s.get("resource_habitat_regen",{}).get(id,0) if u.get("habitat_matched") else 0
        bonus+=u.get("time_resource_regen",{}).get(id,0)
        if s.get("team_support"):
            from .team_support import regen as morale_regen
            bonus+=morale_regen(s,u,id)
        if s.get("processes"):
            from .processes import regen_penalty
            bonus-=regen_penalty(s,u,id)
        if s.get("encounter"):
            from .encounter_rules import resource_regen
            bonus+=resource_regen(s,u,id)
        if p.get("polarity")=="negative":
            regen=max(-5,min(5,p["regen"]+bonus));event(s,u,u,id,change(u,id,regen),log);continue
        regen=max(0,regeneration_amount(u,id,max(0,p["regen"]+bonus))-penalty)
        if p.get("evolution_regen_pct"):
            extra,p["evolution_regen_carry"]=divmod(p.get("evolution_regen_carry",0)+int(regen)*p["evolution_regen_pct"],100);regen+=extra
        if timing=="round" or bonus or p.get("evolution_regen_pct"):regen=min(5,regen)
        if s.get("custom_game_rules"):
            from .custom_combat_rules import enemy_factor
            regen=min(15,max(0,round(regen*enemy_factor(s,u,"regen"))))
        event(s,u,u,id,change(u,id,regen),log)

def upkeep(s,u,log,timing="turn"):
    """Every status pays at most once per scheduled checkpoint, not per stack.
    An unaffordable upkeep expires the authored buff without partial payment."""
    if u.get("hp",0)<=0:return
    checkpoint=[s.get("round",1),s.get("turn",0) if timing=="turn" else -1]
    if u.get("resource_upkeep_checkpoint",{}).get(timing)==checkpoint:return
    # Store checkpoints only for units that actually have scheduled upkeep.
    if not any(s.get("statuses",{}).get(e["id"],{}).get("resource_upkeep",{}).get("timing","turn")==timing and s.get("statuses",{}).get(e["id"],{}).get("resource_upkeep") for e in u.get("effects",[])):return
    u.setdefault("resource_upkeep_checkpoint",{})[timing]=checkpoint
    keep=[]
    for e in u.get("effects",[]):
        rule=s.get("statuses",{}).get(e["id"],{}).get("resource_upkeep")
        if not rule or rule.get("timing","turn")!=timing:keep.append(e);continue
        id=rule["resource"];amount=rule["amount"];pool=u.get("resources",{}).get(id)
        if not pool or pool["current"]<amount:
            log(s,"resource_status_expired",u["id"],u["id"],status=e["id"],resource=id,reason="unpaid_upkeep");continue
        event(s,u,u,id,change(u,id,-amount),log);log(s,"resource_upkeep",u["id"],u["id"],status=e["id"],resource=id,amount=amount);keep.append(e)
    u["effects"]=keep

def round_start(s,log):
    # Starts at round 2. First-round values are the authored start values.
    round_=s.get("round",1)
    if round_<=1 or round_<=s.get("resource_round_processed",1):return
    s["resource_round_processed"]=round_
    for u in s["units"]:
        if u.get("hp",0)<=0:continue
        if any(p.get("regen_timing")=="round" for p in u.get("resources",{}).values()):regenerate(s,u,log,"round")
        upkeep(s,u,log,"round")

def gain_action(s,u,a,log,automatic=True):
    if u["hp"]<=0:return
    for id,p in u.get("resources",{}).items():
        event(s,u,u,id,change(u,id,(p.get("action_gain",0) if automatic else 0)+a.get("resource_gains",{}).get(id,0)),log)

def apply(s,u,to,e,log):
    if to["hp"]<=0:return
    id=e["resource"];power=e["power"];op=e["op"]
    if op=="resource":event(s,u,to,id,change(to,id,power),log)
    elif op=="drain_resource":event(s,u,to,id,change(to,id,-power),log)
    elif op=="transfer_resource" and to is not u and u["hp"]>0:
        source,sink=(u,to) if e.get("direction")=="give" else (to,u)
        pool=sink.get("resources",{}).get(id)
        if not pool:return
        amount=min(power,pool["max"]-pool["current"],source.get("resources",{}).get(id,{}).get("current",0))
        if amount<=0:return
        delta=change(source,id,-amount);event(s,u,source,id,delta,log);event(s,u,sink,id,change(sink,id,-delta),log)

def effect_score(u,to,e):
    p=to.get("resources",{}).get(e.get("resource"))
    if not p:return 0
    n=min(e["power"],p["max"]-p["current"] if e["op"]=="resource" else p["current"])
    if e["op"]=="transfer_resource":
        own=u.get("resources",{}).get(e["resource"])
        if not own or u is to:return 0
        if e.get("direction")=="give":
            n=min(e["power"],own["current"],p["max"]-p["current"])
            return n*4*(1 if u["side"]==to["side"] else -1)*( -1 if p.get("polarity")=="negative" else 1)
        n=min(n,own["max"]-own["current"])
    allied=to["side"]==u["side"]
    return n*5*(1 if ((e["op"]=="resource")==allied) else -1)*(-1 if p.get("polarity")=="negative" else 1)

def action_cost_score(u,a):
    c=costs(a)
    return ap_cost(u,a)*2+(sum(v*(1.4+(1-u["resources"][k]["current"]/u["resources"][k]["max"])) for k,v in c.items()) if c is not None else 0)
