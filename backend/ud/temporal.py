"""Bounded fictional time and opposing resource pressure, snapshotted per battle."""
import copy,math,random
from .combat_resources import require,integer
from .content import read
MODS={"accuracy","initiative","attack","defense","evasion","status_accuracy","status_resistance","resistance"}
def config():return read("world_rules",{}).get("time_states",{})
def pressure_config():return read("world_rules",{}).get("resource_pressure",{})
def validate(data):
    w=data.get("world_rules",{});raw=w.get("time_states",{});p=w.get("resource_pressure",{})
    resources={r["id"] for r in data.get("combat_resources",{}).get("definitions",[])}
    require(isinstance(raw,dict) and type(raw.get("enabled",False)) is bool,"Invalid temporal rules")
    ids=set()
    def mods(v):require(isinstance(v,dict) and set(v)<=MODS and all(type(x) in (float,int) and math.isfinite(x) and abs(x)<=.12 for x in v.values()),"Invalid temporal modifier")
    def regen(v):require(isinstance(v,dict) and set(v)<=resources and all(integer(x,-2,2) for x in v.values()),"Invalid temporal resource regeneration")
    if raw.get("enabled"):
        states=raw.get("states");require(isinstance(states,list) and 1<=len(states)<=20,"Invalid temporal states")
        for t in states:
            id=t.get("id");require(isinstance(id,str) and id and id not in ids and isinstance(t.get("name"),str),"Invalid temporal state");ids.add(id)
            mods(t.get("mods",{}));regen(t.get("resource_regen",{}))
            for sid,sp in t.get("species",{}).items():
                require(sid in data.get("species",{}),"Unknown temporal species");mods(sp.get("mods",{}));regen(sp.get("resource_regen",{}))
                resist=sp.get("resistances",{});require(isinstance(resist,dict) and set(resist)<=set(data["damage_types"]) and all(type(x) in (float,int) and math.isfinite(x) and abs(x)<=.12 for x in resist.values()),"Invalid temporal resistance")
        scenes=raw.get("scene_states",{});require(isinstance(scenes,dict) and set(scenes)<=set(data.get("prompts",{}).get("catalog",{}).get("scenes",{})),"Unknown temporal scene")
        require(all(isinstance(v,list) and v and set(v)<=ids for v in scenes.values()),"Unknown temporal state in scene")
    for b in data.get("bosses",[]):
        if b.get("time_state"):require(b["time_state"] in ids,"Unknown authored boss time state")
    for ch in data.get("campaign",[]):
        for m in ch.get("missions",[]):
            if m.get("time_state"):require(m["time_state"] in ids,"Unknown authored mission time state")
    for a in data.get("abilities",[]):
        for e in a.get("effects",[]):
            if "time_states" in e:require(a.get("category")=="passive" and e.get("op") not in ("opening_shield",) and not(e.get("op")=="passive_mod" and e.get("stat")=="hp") and isinstance(e["time_states"],list) and bool(e["time_states"]) and set(e["time_states"])<=ids,"Invalid temporal passive")
    if p:
        require(isinstance(p,dict) and p.get("resolve") in resources and p.get("dread") in resources and p["resolve"]!=p["dread"],"Invalid opposing resources")
        for key in ("max_accuracy_penalty","max_initiative_penalty","max_control_vulnerability","max_resolve_resistance"):
            n=p.get(key,0);require(type(n) in (float,int) and math.isfinite(n) and 0<=n<=.15,"Invalid pressure cap")
def setup(s,scene,forced,log,states=None):
    p=pressure_config()
    if p:s["resource_pressure"]=copy.deepcopy(p)
    raw=config()
    if not raw.get("enabled"):return
    defs={x["id"]:x for x in raw["states"]};pool=raw.get("scene_states",{}).get(scene,list(defs))
    id=forced or random.Random(s["seed"]^0x716D).choice(pool)
    require(id in defs,"Unknown time state");t=defs[id];s["time_state"]={"id":id,"name":t["name"]}
    for u in s["units"]:
        sp=t.get("species",{}).get(u.get("species"),{});m=dict(t.get("mods",{}))
        for k,v in sp.get("mods",{}).items():m[k]=max(-.15,min(.15,m.get(k,0)+v))
        from .frontier_systems import combat_modifiers,resource_adjustments
        source=(states or {}).get(u["id"])
        if source:
            for k,v in combat_modifiers(source,id).items():m[k]=max(-.15,min(.15,m.get(k,0)+v))
        hp=m.pop("hp",0)
        if hp:
            u["max_hp"]=max(1,round(u["max_hp"]*(1+hp)));u["hp"]=max(1,round(u["hp"]*(1+hp)));u["stats"]["hp"]=max(1,round(u["stats"]["hp"]*(1+hp)))
        if m:u["time_mods"]=m
        r=dict(t.get("resource_regen",{}))
        for k,v in sp.get("resource_regen",{}).items():r[k]=max(-2,min(2,r.get(k,0)+v))
        if source:
            for k,v in resource_adjustments(source,id).items():r[k]=max(-2,min(2,r.get(k,0)+v))
        if r:u["time_resource_regen"]=r
        for k,v in sp.get("resistances",{}).items():u["resistances"][k]=max(-.5,min(.65,u["resistances"].get(k,0)+v))
        u["time_state_id"]=id
    log(s,"time_state",name=t["name"],time_state=id)
def pressure_mods(s,u):
    p=s.get("resource_pressure")
    if not p:return {}
    pools=u.get("resources",{})
    def frac(id):
        r=pools.get(id,{});return r.get("current",0)/max(1,r.get("max",1))
    resolve=frac(p["resolve"]);dread=frac(p["dread"])
    penalty=max(0,dread-.5*resolve)
    return {"accuracy":-penalty*p.get("max_accuracy_penalty",0),"initiative":-penalty*p.get("max_initiative_penalty",0),"status_resistance":resolve*p.get("max_resolve_resistance",0)-penalty*p.get("max_control_vulnerability",0)}
