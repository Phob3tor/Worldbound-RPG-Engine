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
    templates=raw.get("templates")
    require(isinstance(templates,list) and 1<=len(templates)<=100,"Invalid summon templates")
    defs={a["id"]:a for a in data.get("abilities",[])};classes={a["id"] for a in data.get("classes",[])};ids=set()
    for t in templates:
        require(isinstance(t,dict) and isinstance(t.get("id"),str) and ID.fullmatch(t["id"]) and t["id"] not in ids,"Invalid summon ID")
        ids.add(t["id"])
        require(isinstance(t.get("name"),str) and t["name"] and t.get("archetype") in classes,"Invalid summon name/class")
        require(integer(t.get("duration"),1,8) and t.get("owner_death") in ("remove","persist"),"Invalid summon duration/owner behavior")
        ratios=t.get("stats")
        require(isinstance(ratios,dict) and set(ratios)=={"hp","attack","defense","initiative"} and all(type(v) in (float,int) and math.isfinite(v) and .1<=v<=1.25 for v in ratios.values()),"Invalid summon stat factors")
        require(t.get("basic_action","damage") in ("damage","heal","shield"),"Unknown summon basic action")
        require(t.get("damage_type") in data.get("damage_types",[]) and type(t.get("basic_power",.85)) in (int,float) and (.2<=t.get("basic_power",.85)<=1.2 if t.get("basic_action","damage")=="damage" else .05<=t.get("basic_power",.85)<=.35),"Invalid summon basic action")
        skills=t.get("skills",[])
        require(isinstance(skills,list) and len(skills)<=4,"Invalid summon-only abilities")
        for a in skills:
            require(isinstance(a,dict) and isinstance(a.get("id"),str) and ID.fullmatch(a["id"]) and a["id"] not in defs and isinstance(a.get("name"),str) and a["name"],"Invalid summon-only skill ID")
            require(a.get("id").startswith("summon_skill_") and a.get("category") in ("direct","area","control","buff","debuff","support","dot") and a.get("target") in ("self","enemy","ally","all_allies","all_enemies"),"Invalid summon-only skill target/category")
            require(integer(a.get("ap"),1,5) and integer(a.get("cooldown"),0,6) and type(a.get("accuracy",.95)) in (int,float) and 0<=a.get("accuracy",.95)<=1 and type(a.get("critical",False)) is bool and not a.get("resource_costs") and not a.get("resource_gains"),"Invalid summon-only skill cost")
            effects=a.get("effects");require(isinstance(effects,list) and 1<=len(effects)<=4,"Invalid summon-only skill effects")
            for e in effects:
                op=e.get("op");power=e.get("power",0)
                require(op in ("damage","heal","shield","status","cleanse","dispel") and type(power) in (float,int) and math.isfinite(power),"Invalid summon-only effect")
                if op=="damage":require(.1<=power<=1.4 and e.get("type") in data.get("damage_types",[]),"Invalid summon damage")
                if op in ("heal","shield"):require(.05<=power<=.35,"Invalid summon support effect")
                if op in ("cleanse","dispel"):require(integer(power,1,2),"Invalid summon-only cleanse/dispel")
                if op=="status":require(e.get("status") in {x["id"] for x in data.get("status_effects",[])} and integer(e.get("duration"),1,3) and type(e.get("chance",1)) in (int,float) and 0<=e.get("chance",1)<=1,"Invalid summon-only status")
                require(set(e)<={"op","power","type","status","duration","chance"},"Unsupported summon-only effect fields")
            defs[a["id"]]=a
        abilities=t.get("abilities",[])
        require(isinstance(abilities,list) and len(abilities)<=6 and set(abilities)<={a["id"] for a in data.get("abilities",[])},"Unknown summon ability")
        for id in abilities:
            a=defs[id];require(a["category"]!="passive" and not a.get("resource_costs") and all(e.get("op") not in ("summon","revive") for e in a["effects"]),"Summon cannot use summon/revive or unavailable resource skills")
    for a in defs.values():
        for e in a["effects"]:
            if e.get("op")=="summon":
                require(e.get("summon") in ids and integer(e.get("power"),1,3) and a["target"]=="self","Invalid summon effect")
    return raw

def configure(s,raw):
    if not raw:return
    s["summon_rules"]=copy.deepcopy(raw);s["summon_totals"]={"A":0,"B":0}
    from .compatibility import allowed
    for u in s["units"]:
        u["summon_allowed"]=[t["id"] for t in raw["templates"] if allowed(u,"summon",t["id"])]

def template(s,id):
    return next((t for t in s.get("summon_rules",{}).get("templates",[]) if t["id"]==id),None)

def capacity(s,u,id):
    rule=s.get("summon_rules");t=template(s,id)
    if not rule or not t or u.get("summon") or u["hp"]<=0 or id not in u.get("summon_allowed",[]):return 0
    side=u["side"];active=[x for x in s["units"] if x.get("summon") and x["side"]==side and x["hp"]>0]
    return max(0,min(rule["max_per_team"]-len(active),rule["max_per_owner"]-sum(x["owner_unit"]==u["id"] for x in active),rule["max_total_per_team"]-s["summon_totals"][side]))

def summon_units(s,u,id,count,log):
    t=template(s,id);count=min(max(0,int(count)),capacity(s,u,id))
    if not count:return []
    from .combat_metrics import EXTENDED
    created=[]
    for _ in range(count):
        side=u["side"];s["summon_totals"][side]+=1;uid=f"{side}S{s['summon_totals'][side]}"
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
        if s.get("report_version"):
            unit["metrics"]={k:0 for k in EXTENDED};unit["shield_layers"]=[]
        # Appended to snapshot; first action next round. Do not mutate active turn order.
        s["units"].append(unit);created.append(uid)
        log(s,"summon",u["id"],uid,summon_id=id,name=t["name"],duration=t["duration"],theme=t.get("animation",t["damage_type"]))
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
    if u.get("summon") and u["hp"]>0:
        u["duration_remaining"]-=1
        if u["duration_remaining"]<=0:depart(s,u,"expired",log)

def remove_team(s,side,log):
    for u in s["units"]:
        if u["side"]==side and u.get("summon") and u["hp"]>0:depart(s,u,"team_defeated",log)
