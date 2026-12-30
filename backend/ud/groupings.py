"""Declarative affiliation axes; old faction IDs remain the primary save contract."""
import random,re
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")

def definitions(data=None):
    if data is None:
        from .content import read
        factions=read("factions"); configured=read("groupings",[])
    else:
        factions=data["factions"];configured=data.get("groupings",[])
    primary={"id":"faction","name":factions.get("group_label",factions.get("label","Faction")),"primary":True,"members":list(factions["factions"].values())}
    return [primary,*configured]

def known_group_requirements(data):
    return {"group:"+d["id"]:{m["id"] for m in d["members"]} for d in definitions(data)}

def validate_groupings(data):
    from .module_registry import require,number
    dims=data.get("groupings",[]);require(isinstance(dims,list) and len(dims)<=12,"Invalid grouping dimensions")
    ids={"faction"};classes={c["id"] for c in data["classes"]};pools=data["names"].get("pools",{})
    for d in dims:
        require(isinstance(d,dict) and isinstance(d.get("id"),str) and _ID.fullmatch(d["id"]) and d["id"] not in ids,"Invalid/duplicate grouping dimension")
        ids.add(d["id"]);require(isinstance(d.get("name"),str) and d["name"],"Missing grouping label")
        members=d.get("members");require(isinstance(members,list) and 1<=len(members)<=100,"Invalid grouping members")
        mid=set()
        for m in members:
            require(isinstance(m,dict) and isinstance(m.get("id"),str) and _ID.fullmatch(m["id"]) and m["id"] not in mid,"Invalid/duplicate grouping member")
            mid.add(m["id"]);require(isinstance(m.get("name"),str) and m["name"],"Missing grouping member name")
            number(m.get("weight",1),0,1000,"group weight")
            require(set(m.get("classes",[]))<=classes,"Unknown grouping class")
            if m.get("name_pool"):require(m["name_pool"] in pools,"Unknown grouping name pool")
            for key,rows in m.get("appearance",{}).items():
                require(key in data["appearance"] and isinstance(rows,list) and rows,"Invalid grouping appearance")
                for row in rows:
                    require(isinstance(row.get("value"),str) and row["value"],"Invalid grouping appearance value");number(row.get("weight"),0,1000,"group appearance weight")
                require(sum(x["weight"] for x in rows)>0,"Empty grouping appearance weights")
        for cl in classes:require(any(m.get("weight",1)>0 and (not m.get("classes") or cl in m["classes"]) for m in members),"Grouping excludes class "+cl)

def groups_for(state):
    from .faction_rules import faction_for
    result={"faction":faction_for(state)}
    saved=state.get("groups",{})
    for d in definitions()[1:]:
        candidates=[m for m in d["members"] if not m.get("classes") or state.get("archetype") in m["classes"]]
        possible={m["id"] for m in candidates};v=saved.get(d["id"])
        if v in possible:result[d["id"]]=v
        elif candidates:
            # Deterministic lazy compatibility for old states when adding a dimension.
            r=random.Random(str(state.get("seed",0))+":"+d["id"])
            result[d["id"]]=r.choices([m["id"] for m in candidates],[m.get("weight",1) for m in candidates])[0]
    return result

def group_fields(state):
    groups=groups_for(state);labels={}
    for d in definitions():
        m=next((x for x in d["members"] if x["id"]==groups.get(d["id"])),None)
        if m:labels[d["id"]]=m["name"]
    return {"groups":groups,"group_labels":labels}

def assign_groups(state,overrides):
    from .rpg import weighted
    defs=definitions()
    supplied=overrides.get("groups",{})
    if not isinstance(supplied,dict) or set(supplied)-{d["id"] for d in defs}:raise ValueError("Invalid grouping selection")
    from .content import read
    if not read("species",{}):
        primary=next((x for x in defs[0]["members"] if x["id"]==state.get("faction_id")),None)
        if primary:
            r=random.Random(str(state["seed"])+":appearance:faction")
            for key,items in primary.get("appearance",{}).items():
                if key not in overrides:state[key]=weighted(r,items)
            if primary.get("name_pool"):state["name_pool"]=primary["name_pool"]
    if len(defs)==1 and not supplied:return
    g=groups_for(state)
    if "faction" in supplied and supplied["faction"]!=g["faction"]:raise ValueError("Incompatible primary grouping selection")
    for d in defs[1:]:
        if d["id"] in supplied:
            val=supplied[d["id"]]
            if not any(m["id"]==val and (not m.get("classes") or state["archetype"] in m["classes"]) for m in d["members"]):raise ValueError("Incompatible grouping selection")
            g[d["id"]]=val
        m=next(x for x in d["members"] if x["id"]==g[d["id"]])
        r=random.Random(str(state["seed"])+":appearance:"+d["id"])
        for key,items in m.get("appearance",{}).items():
            if key not in overrides:state[key]=weighted(r,items)
        if m.get("name_pool"):state["name_pool"]=m["name_pool"]
    state["groups"]=g

def matches_group_requirements(state,requirements):
    if not requirements:return True
    groups=groups_for(state)
    return all(groups.get(key) in values for key,values in requirements.items())

def validate_state(state):
    saved=state.get("groups",{})
    if not isinstance(saved,dict):raise ValueError("Invalid character group map")
    defs=definitions()
    if set(saved)-{d["id"] for d in defs}:raise ValueError("Unknown group dimension")
    for d in defs:
        if d["id"] not in saved:continue
        if not any(m["id"]==saved[d["id"]] and (not m.get("classes") or state["archetype"] in m["classes"]) for m in d["members"]):raise ValueError("Unknown/incompatible grouping member")
    if saved.get("faction") and saved["faction"]!=groups_for(state)["faction"]:raise ValueError("Inconsistent primary affiliation")
