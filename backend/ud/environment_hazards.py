"""Optional module-authored environmental conditions.

The selected scene is authoritative, effects are snapshotted, bounded and
symmetric. Resistance/protection changes exposure duration, not chance.
Only the battle snapshot is modified; no permanent injury or mutation.
"""
import copy,math,re
from .content import read
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")

def validate(data):
    raw=data.get("hazards")
    if raw is None:return {}
    def need(ok,msg):
        if not ok:raise ValueError("Environment hazards: "+msg)
    def number(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
    def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
    need(isinstance(raw,dict),"invalid hazard config")
    defs=raw.get("definitions",{});scenes=raw.get("scenes",{})
    statuses={x["id"]:x for x in data["status_effects"]};types=set(data["damage_types"]);classes={x["id"] for x in data["classes"]}
    species={x.get("species",id) for id,x in data.get("species",{}).items()}
    known_scenes=set(data["prompts"]["catalog"]["scenes"])
    need(isinstance(raw,dict) and set(raw)=={"definitions","scenes"} and isinstance(defs,dict) and 1<=len(defs)<=64,"invalid definitions")
    need(isinstance(scenes,dict) and 1<=len(scenes)<=len(known_scenes) and set(scenes)<=known_scenes and all(isinstance(v,str) and v in defs for v in scenes.values()),"unknown scene or hazard")
    for id,d in defs.items():
        need(isinstance(id,str) and ID.fullmatch(id) and isinstance(d,dict),"invalid ID")
        need(set(d)<={"name","description","countermeasures","status","duration","interval","resistance_type","class_protection","species_protection","resource_penalty","damage_modifiers"},"unknown fields "+id)
        for k in ("name","description","countermeasures"):need(isinstance(d.get(k),str) and 0<len(d[k])<=1000,id+" missing "+k)
        if "status" in d:
            st=statuses.get(d["status"]) if isinstance(d["status"],str) else None
            need(st and st["kind"]=="negative" and not st.get("stun") and not st.get("silence") and not st.get("invulnerability") and not st.get("immunity") and not st.get("dot",0)>.08,id+" hazard status is not a bounded negative effect")
            need(integer(d.get("duration"),1,2) and integer(d.get("interval"),3,8) and d.get("resistance_type") in types,id+" duration, interval or resistance")
        else:need(not any(k in d for k in ("duration","interval","resistance_type","class_protection","species_protection","resource_penalty")),id+" effects require exposure status")
        for key,allowed in (("class_protection",classes),("species_protection",species)):
            v=d.get(key,{})
            need(isinstance(v,dict) and set(v)<=allowed and all(number(x,0,.5) for x in v.values()),id+" invalid protection")
        need(integer(d.get("resource_penalty",0),0,1),id+" invalid resource penalty")
        m=d.get("damage_modifiers",{})
        need(isinstance(m,dict) and set(m)<=types and all(number(x,-.15,.15) for x in m.values()),id+" invalid damage modifiers")
    return {"environment_hazards":len(defs),"environment_scenes":len(scenes)}

def configured():return bool(read("hazards",{}).get("definitions"))

def condition(scene):
    cfg=read("hazards",{});id=cfg.get("scenes",{}).get(scene)
    if not id:return None
    d=cfg.get("definitions",{}).get(id)
    return {**copy.deepcopy(d),"id":id,"scene":scene,"environment_version":1} if d else None

def active(s):
    c=s.get("scene_condition") or {}
    return c if c.get("environment_version")==1 else None

def protection(s,u,c):
    from .combat import val,typed_status_resistance,flag_effects,clamp
    if not c.get("status"):return 1.
    typ=c["resistance_type"]
    value=u.get("resistances",{}).get(typ,0)+val(s,u,"resistance")+typed_status_resistance(s,u,typ)
    value+=u.get("status_resistances",{}).get(c["status"],0)+.5*val(s,u,"status_resistance")
    value+=c.get("class_protection",{}).get(u.get("archetype"),0)+c.get("species_protection",{}).get(u.get("species"),0)
    if flag_effects(s,u,"immunity","temporary_immunity"):value=1.
    return round(clamp(value,0,1),3)

def expose(s,u,log):
    c=active(s)
    if not c or not c.get("status") or u["hp"]<=0:return
    # Round 1 then each authored interval; never more than once per unit per
    # round, even if an extra action or an unexpected repeated turn is granted.
    if (s["round"]-1)%c["interval"] or u.get("environment_exposure_round")==s["round"]:return
    u["environment_exposure_round"]=s["round"]
    p=protection(s,u,c);u["environment_protection"]=p
    duration=0 if p>=.60 else min(c["duration"],1) if p>=.30 else c["duration"]
    if duration<=0:
        log(s,"environment_protected",None,u["id"],hazard=c["id"],protection=p)
        return
    old=next((x for x in u["effects"] if x["id"]==c["status"]),None)
    if old:
        # Never replace an attacker-owned status, nor stack environmental
        # exposure with an existing ability debuff.
        if old.get("source")=="environment":old["turns"]=max(old["turns"],duration)
    else:u["effects"].append({"id":c["status"],"turns":duration,"stacks":1,"source":"environment"})
    log(s,"environment_exposure",None,u["id"],hazard=c["id"],status=c["status"],duration=duration,protection=p)

def expose_all(s,log):
    if active(s):
        for u in s["units"]:expose(s,u,log)

def attach(s,c,log):
    s["scene_condition"]=copy.deepcopy(c)
    log(s,"scene_condition",None,None,name=c["name"],description=c["description"],hazard=c["id"],status=c.get("status"))
    # Initial exposure precedes initiative calculation for both sides.
    expose_all(s,log)
    return s

def resource_penalty(s,u):
    c=active(s)
    if not c or not c.get("resource_penalty"):return 0
    from .combat_resources import active_statuses
    return c["resource_penalty"] if any(x["id"]==c.get("status") and x.get("source")=="environment" for x in active_statuses(s,u)) else 0

def damage_multiplier(s,typ):
    c=active(s)
    return 1+c.get("damage_modifiers",{}).get(typ,0) if c else 1.
