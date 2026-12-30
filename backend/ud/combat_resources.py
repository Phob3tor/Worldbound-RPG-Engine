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
    ids=set()
    for r in defs:
        require(isinstance(r,dict) and isinstance(r.get("id"),str) and ID.fullmatch(r["id"]) and r["id"] not in ids and r["id"]!="ap","Invalid resource ID")
        ids.add(r["id"])
        require(isinstance(r.get("name"),str) and r["name"],"Missing resource name")
        require(isinstance(r.get("color"),str) and re.fullmatch(r"#[0-9a-fA-F]{6}",r["color"]),"Invalid resource color")
        require(integer(r.get("max"),1,20) and integer(r.get("start"),0,r["max"]) and integer(r.get("regen",0),0,5) and integer(r.get("action_gain",0),0,5),"Invalid resource limits")
    def pool(v):
        require(isinstance(v,list) and len(v)<=20 and len(set(v))==len(v) and set(v)<=ids,"Unknown or repeated resource pool")
    pool(raw.get("default",[]))
    classes={x["id"] for x in data.get("classes",[])}
    require(isinstance(raw.get("classes",{}),dict) and set(raw.get("classes",{}))<=classes,"Unknown resource class")
    for v in raw.get("classes",{}).values():pool(v)
    from .groupings import known_group_requirements
    known=known_group_requirements(data)
    for dim,groups in raw.get("groups",{}).items():
        require("group:"+dim in known and isinstance(groups,dict) and set(groups)<=known["group:"+dim],"Unknown resource group")
        for v in groups.values():pool(v)
    for a in data.get("abilities",[]):
        for field in ("resource_costs","resource_gains"):
            if field not in a:continue
            val=a[field];require(isinstance(val,dict) and set(val)<=ids and all(integer(v,0 if field=="resource_gains" else 1,20) for v in val.values()),"Invalid ability resource "+field)
            if field=="resource_costs":require(bool(val),"Explicit resource costs must not be empty")
        for e in a.get("effects",[]):
            if e.get("op") in ("resource","drain_resource","transfer_resource"):
                require(e.get("resource") in ids and integer(e.get("power"),1,10),"Invalid resource effect")
                if e["op"]=="transfer_resource":require(e.get("direction","steal") in ("steal","give"),"Invalid resource transfer direction")
    return raw

def assign(unit,state,raw):
    if not raw:return unit
    ids=list(raw.get("classes",{}).get(state.get("archetype"),raw.get("default",[])))
    if raw.get("groups"):
        from .groupings import groups_for
        groups=groups_for(state)
        for dim,values in raw["groups"].items():
            ids+=values.get(groups.get(dim),[])
    # Group grants are additive; duplicates don't create duplicate pools.
    defs={r["id"]:r for r in raw.get("definitions",[])}
    pools={}
    for id in dict.fromkeys(ids):
        if id not in defs:continue
        d=defs[id];s=unit["stats"]
        limit=int(max(1,min(20,d["max"]+s.get("resource_max:"+id,0))))
        start=int(max(0,min(limit,d["start"]+s.get("resource_start:"+id,0))))
        regen=int(max(0,min(5,d.get("regen",0)+s.get("resource_regen:"+id,0))))
        pools[id]={"id":id,"name":d["name"],"color":d["color"],"current":start,"max":limit,"regen":regen,"action_gain":d.get("action_gain",0)}
    if pools:unit["resources"]=pools
    return unit

def costs(a):return a.get("resource_costs")
def legal(u,a):
    c=costs(a)
    if c is None:return a.get("ap",0)<=u["ap"]
    return all(k in u.get("resources",{}) and u["resources"][k]["current"]>=v for k,v in c.items())

def change(u,id,delta):
    p=u.get("resources",{}).get(id)
    if p is None:return 0
    before=p["current"];p["current"]=int(max(0,min(p["max"],before+delta)))
    return p["current"]-before

def event(s,source,target,id,delta,log):
    if delta:log(s,"resource",source["id"] if source else None,target["id"],resource=id,delta=delta,amount=abs(delta))

def spend(s,u,a,log):
    c=costs(a)
    if c is None:u["ap"]-=a.get("ap",0)
    else:
        for id,v in c.items():event(s,u,u,id,change(u,id,-v),log)

def regenerate(s,u,log):
    for id,p in u.get("resources",{}).items():
        event(s,u,u,id,change(u,id,p["regen"]),log)

def gain_action(s,u,a,log):
    if u["hp"]<=0:return
    for id,p in u.get("resources",{}).items():
        event(s,u,u,id,change(u,id,p.get("action_gain",0)+a.get("resource_gains",{}).get(id,0)),log)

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
            return n*4*(1 if u["side"]==to["side"] else -1)
        n=min(n,own["max"]-own["current"])
    allied=to["side"]==u["side"]
    return n*5*(1 if ((e["op"]=="resource")==allied) else -1)

def action_cost_score(u,a):
    c=costs(a)
    return sum(v*(1.4+(1-u["resources"][k]["current"]/u["resources"][k]["max"])) for k,v in c.items()) if c is not None else a.get("ap",0)*2
