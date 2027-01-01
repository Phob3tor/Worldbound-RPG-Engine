"""Finite battle-local companions. Never become roster members or reward targets."""
import copy,math,re
from .combat_resources import require,integer,ID
def validate_summons(data):
    raw=data.get("summons",{})
    require(isinstance(raw,dict),"Invalid summon rules")
    if not raw:
        require(not any(e.get("op")=="summon" for a in data.get("abilities",[]) for e in a.get("effects",[])),"Summoning requires templates")
        return raw
    require(integer(raw.get("max_per_team"),1,5) and integer(raw.get("max_per_owner"),1,raw["max_per_team"]) and integer(raw.get("max_total_per_team"),raw["max_per_team"],40),"Invalid summon limits")
    if "max_total_per_owner" in raw:require(integer(raw["max_total_per_owner"],raw["max_per_owner"],raw["max_total_per_team"]),"Invalid summon owner lifetime limit")
    require(raw.get("lifetime","turns") in ("turns","rounds"),"Invalid default summon lifetime")
    resource_defs={r["id"]:r for r in data.get("combat_resources",{}).get("definitions",[])};resource_ids=set(resource_defs)
    templates=raw.get("templates")
    require(isinstance(templates,list) and 1<=len(templates)<=100,"Invalid summon templates")
    defs={a["id"]:a for a in data.get("abilities",[])};classes={a["id"] for a in data.get("classes",[])};ids=set()
    for t in templates:
        require(isinstance(t,dict) and isinstance(t.get("id"),str) and ID.fullmatch(t["id"]) and t["id"] not in ids,"Invalid summon ID")
        ids.add(t["id"])
        require(isinstance(t.get("name"),str) and t["name"] and t.get("archetype") in classes,"Invalid summon name/class")
        require(integer(t.get("duration"),1,8) and t.get("owner_death") in ("remove","persist"),"Invalid summon duration/owner behavior")
        require(t.get("lifetime",raw.get("lifetime","turns")) in ("turns","rounds") and t.get("order","initiative") in ("initiative","after_owner") and t.get("target_priority","normal") in ("low","normal","high"),"Invalid summon lifetime/order/priority")
        pools=t.get("resources",[]);require(isinstance(pools,list) and len(pools)<=10 and len(set(pools))==len(pools) and set(pools)<=resource_ids,"Invalid summon resource pools")
        ratios=t.get("stats")
        require(isinstance(ratios,dict) and set(ratios)=={"hp","attack","defense","initiative"} and all(type(v) in (float,int) and math.isfinite(v) and .1<=v<=1.25 for v in ratios.values()),"Invalid summon stat factors")
        require(t.get("basic_action","damage") in ("damage","heal","shield"),"Unknown summon basic action")
        require(t.get("damage_type") in data.get("damage_types",[]) and type(t.get("basic_power",.85)) in (int,float) and (.2<=t.get("basic_power",.85)<=1.2 if t.get("basic_action","damage")=="damage" else .05<=t.get("basic_power",.85)<=.35),"Invalid summon basic action")
        skills=t.get("skills",[])
        require(isinstance(skills,list) and len(skills)<=4,"Invalid summon-only abilities")
        for a in skills:
            require(isinstance(a,dict) and isinstance(a.get("id"),str) and ID.fullmatch(a["id"]) and a["id"] not in defs and isinstance(a.get("name"),str) and a["name"],"Invalid summon-only skill ID")
            require(a.get("id").startswith("summon_skill_") and a.get("category") in ("direct","area","control","buff","debuff","support","dot") and a.get("target") in ("self","enemy","ally","all_allies","all_enemies"),"Invalid summon-only skill target/category")
            require(integer(a.get("ap"),1,5) and integer(a.get("cooldown"),0,6) and type(a.get("accuracy",.95)) in (int,float) and 0<=a.get("accuracy",.95)<=1 and type(a.get("critical",False)) is bool,"Invalid summon-only skill AP cost")
            for k,lo in (("resource_costs",1),("resource_gains",0)):
                values=a.get(k,{})
                require(isinstance(values,dict) and set(values)<=set(pools) and all(integer(v,lo,5) for v in values.values()) and (k!="resource_costs" or k not in a or bool(values)),"Invalid summon-only skill resource cost")
            effects=a.get("effects");require(isinstance(effects,list) and 1<=len(effects)<=4,"Invalid summon-only skill effects")
            for e in effects:
                op=e.get("op");power=e.get("power",0)
                require(op in ("damage","heal","shield","status","cleanse","dispel","resource","drain_resource","transfer_resource") and type(power) in (float,int) and math.isfinite(power),"Invalid summon-only effect")
                if op=="damage":require(.1<=power<=1.4 and e.get("type") in data.get("damage_types",[]),"Invalid summon damage")
                if op in ("heal","shield"):require(.05<=power<=.35,"Invalid summon support effect")
                if op in ("cleanse","dispel"):require(integer(power,1,2),"Invalid summon-only cleanse/dispel")
                if op=="status":require(e.get("status") in {x["id"] for x in data.get("status_effects",[])} and integer(e.get("duration"),1,3) and type(e.get("chance",1)) in (int,float) and 0<=e.get("chance",1)<=1,"Invalid summon-only status")
                if op in ("resource","drain_resource","transfer_resource"):
                    resource=e.get("resource");require(resource in resource_ids and integer(power,1,3),"Invalid temporary-unit support resource")
                    negative=resource_defs[resource].get("polarity")=="negative"
                    if op=="drain_resource":require(negative and a["target"] in ("self","ally","all_allies"),"Temporary-unit drain requires an undesirable ally resource")
                    elif op=="resource":require(a["target"] in (("enemy","all_enemies") if negative else ("self","ally","all_allies")),"Invalid temporary-unit resource recipient")
                    else:require(not negative and a["target"] in ("ally","all_allies") and e.get("direction")=="give" and resource in pools,"Invalid temporary-unit transfer")
                require(set(e)<={"op","power","type","status","duration","chance","resource","direction"},"Unsupported summon-only effect fields")
            defs[a["id"]]=a
        abilities=t.get("abilities",[])
        require(isinstance(abilities,list) and len(abilities)<=6 and set(abilities)<={a["id"] for a in data.get("abilities",[])},"Unknown summon ability")
        for id in abilities:
            a=defs[id];require(a["category"]!="passive" and set(a.get("resource_costs",{}))<=set(pools) and all(e.get("op") not in ("summon","revive") for e in a["effects"]),"Summon cannot use summon/revive or unavailable resource skills")
            if pools or t.get("lifetime",raw.get("lifetime"))=="rounds":require(all(e.get("op") not in ("mimic","shapeshift","extra_action","summon","revive") for e in a["effects"]),"Temporary unit cannot copy, transform, repeat, create or revive")
    for a in defs.values():
        for e in a["effects"]:
            if e.get("op")=="summon":
                require(e.get("summon") in ids and integer(e.get("power"),1,3) and a["target"]=="self","Invalid summon effect")
    return raw

def configure(s,raw):
    if not raw:return
    s["summon_rules"]=copy.deepcopy(raw);s["summon_totals"]={"A":0,"B":0}
    if "max_total_per_owner" in raw:s["summon_owner_totals"]={}
    if any(t.get("resources") for t in raw["templates"]):
        from .content import read
        s["summon_resource_rules"]=copy.deepcopy(read("combat_resources",{}))
    from .compatibility import allowed
    for u in s["units"]:
        u["summon_allowed"]=[t["id"] for t in raw["templates"] if allowed(u,"summon",t["id"])]

def template(s,id):
    return next((t for t in s.get("summon_rules",{}).get("templates",[]) if t["id"]==id),None)

def capacity(s,u,id):
    rule=s.get("summon_rules");t=template(s,id)
    if not rule or not t or u.get("summon") or u["hp"]<=0 or id not in u.get("summon_allowed",[]):return 0
    side=u["side"];active=[x for x in s["units"] if x.get("summon") and x["side"]==side and x["hp"]>0]
    room=rule["max_total_per_team"]-s["summon_totals"][side]
    if "max_total_per_owner" in rule:room=min(room,rule["max_total_per_owner"]-s.get("summon_owner_totals",{}).get(u["id"],0))
    return max(0,min(rule["max_per_team"]-len(active),rule["max_per_owner"]-sum(x["owner_unit"]==u["id"] for x in active),room))

def summon_units(s,u,id,count,log):
    t=template(s,id);count=min(max(0,int(count)),capacity(s,u,id))
    if not count:return []
    from .combat_metrics import EXTENDED
    created=[]
    for _ in range(count):
        side=u["side"];s["summon_totals"][side]+=1;uid=f"{side}S{s['summon_totals'][side]}"
        if "max_total_per_owner" in s["summon_rules"]:
            totals=s.setdefault("summon_owner_totals",{});totals[u["id"]]=totals.get(u["id"],0)+1
        stats={k:v for k,v in u["stats"].items() if k not in ("healing_power","shield_power") and not k.startswith("resource_")}
        for k,v in t["stats"].items():stats[k]=max(1,round(stats[k]*v))
        # Their attack, health and defense are defined factors of the owner; they never inherit gear/passives.
        stats["crit"]=min(.15,stats.get("crit",.05));stats["crit_damage"]=min(1.6,stats.get("crit_damage",1.5))
        stats["evasion"]=min(.10,stats.get("evasion",.05));stats["resistance"]=0
        hp=int(stats["hp"])
        unit={"id":uid,"character":None,"name":t["name"],"archetype":t["archetype"],"portrait":None,"portrait_key":"summon:"+id,"asset_key":"summon:"+id,
              "rank":u["rank"],"level":u["level"],"side":side,"formation":"mid","stats":stats,"max_hp":hp,"hp":hp,"ap":3,"shield":0,"effects":[],"cooldowns":{},
              "abilities":list(t.get("abilities",[]))+[a["id"] for a in t.get("skills",[])],"ability_levels":{},"passive_effects":[],"resistances":{},"status_resistances":{},"stun_guard":0,"survived":False,
              "record":{"damage":0,"taken":0,"healing":0,"kills":0,"crits":0,"effects":0,"uses":{}},"ai_priority":t.get("ai_priority","balanced"),
              "summon":True,"summon_id":id,"owner_unit":u["id"],"duration_remaining":t["duration"],"summon_departed":False,"owner_death":t["owner_death"],
              "summon_basic_action":t.get("basic_action","damage"),"summon_basic_type":t["damage_type"],"summon_basic_power":t.get("basic_power",.85),"summon_animation":t.get("animation",t["damage_type"])}
        if t.get("lifetime",s["summon_rules"].get("lifetime"))=="rounds":unit.update(lifetime="rounds",summon_spawn_round=s["round"],summon_last_round=s["round"])
        if t.get("order")=="after_owner":unit["summon_order"]="after_owner"
        if t.get("target_priority","normal")!="normal":unit["summon_target_priority"]=t["target_priority"]
        if t.get("resources"):
            from .combat_resources import assign_pools
            assign_pools(unit,s.get("summon_resource_rules",{}),t["resources"])
        if s.get("report_version"):
            unit["metrics"]={k:0 for k in EXTENDED};unit["shield_layers"]=[]
        # Appended to snapshot; first action next round. Do not mutate active turn order.
        s["units"].append(unit);created.append(uid)
        log(s,"summon",u["id"],uid,summon_id=id,name=t["name"],duration=t["duration"],theme=t.get("animation",t["damage_type"]),**({"lifetime":"rounds"} if unit.get("lifetime")=="rounds" else {}))
    return created

def depart(s,u,reason,log):
    if not u.get("summon") or u.get("summon_departed"):return
    u["summon_departed"]=True;u["hp"]=0;u["shield"]=0;u["effects"]=[];u["duration_remaining"]=0
    u["shield_layers"]=[] if "shield_layers" in u else u.get("shield_layers",[])
    log(s,"summon_depart",u["owner_unit"],u["id"],summon_id=u["summon_id"],reason=reason)

def after_death(s,u,log):
    if u.get("summon"):depart(s,u,"defeated",log)
    else:
        for x in s["units"]:
            if x.get("summon") and x.get("owner_unit")==u["id"] and x.get("owner_death")=="remove" and x["hp"]>0:depart(s,x,"owner_defeated",log)

def finish_turn(s,u,log):
    if u.get("summon") and u["hp"]>0 and u.get("lifetime","turns")!="rounds":
        u["duration_remaining"]-=1
        if u["duration_remaining"]<=0:depart(s,u,"expired",log)

def remove_team(s,side,log):
    for u in s["units"]:
        if u["side"]==side and u.get("summon") and u["hp"]>0:depart(s,u,"team_defeated",log)


def advance_round(s,log):
    """Count complete rounds following creation; first action next round.
    A unit created in round 1 with duration 2 acts in rounds 2 and 3,
    and expires before round 4 order/regeneration. Repeated calls at one
    round checkpoint are idempotent.
    """
    for u in s["units"]:
        if not u.get("summon") or u["hp"]<=0 or u.get("lifetime")!="rounds":continue
        current=s["round"]
        last=u.get("summon_last_round",u.get("summon_spawn_round",current))
        if current<=last:continue
        elapsed=max(0,current-max(last,u.get("summon_spawn_round",current)+1))
        u["summon_last_round"]=current
        if elapsed:
            u["duration_remaining"]-=elapsed
            if u["duration_remaining"]<=0:depart(s,u,"expired",log)

def order_ids(s,ordered):
    """Optional after-owner companion ordering without changing initiative
    for other units. Dead-owner persistent units retain ordinary order."""
    after=[u for u in ordered if u.get("summon_order")=="after_owner"]
    if not after:return [u["id"] for u in ordered]
    live_ids={u["id"] for u in ordered}
    follow={}
    for u in after:
        owner=u.get("owner_unit")
        if owner in live_ids:follow.setdefault(owner,[]).append(u["id"])
    moved={v for ids in follow.values() for v in ids}
    return [v for u in ordered if u["id"] not in moved for v in [u["id"],*follow.get(u["id"],[])]]

def target_factor(u):
    return {"high":1.15,"low":.85}.get(u.get("summon_target_priority"),1.)
