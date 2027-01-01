"""Declarative affiliation axes; old faction IDs remain the primary save contract."""
import random,re
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")

def definitions(data=None,*,readonly=False):
    if data is None:
        from .content import read
        if readonly:
            from .compatibility import _peek
            factions=_peek("factions",{});configured=_peek("groupings",[])
        else:factions=read("factions"); configured=read("groupings",[])
    else:
        factions=data["factions"];configured=data.get("groupings",[])
    primary={"id":"faction","name":factions.get("group_label",factions.get("label","Faction")),"primary":True,"members":list(factions["factions"].values())}
    return [primary,*configured]

def known_group_requirements(data):
    return {"group:"+d["id"]:{m["id"] for m in d["members"]} for d in definitions(data)}

def member_eligible(member,cl,faction=None,species=None):
    return (not member.get("classes") or cl in member["classes"]) and (not member.get("species") or faction in member["species"] or species in member["species"])

def selected_members(state,*,explicit=True):
    """Optional group mechanics are applied only for saved valid memberships."""
    from .faction_rules import faction_for
    saved=state.get("groups",{}) if explicit else groups_for(state)
    if not saved:return []
    fid=faction_for(state)
    return [m for d in definitions(readonly=True)[1:] for m in d["members"]
            if saved.get(d["id"])==m["id"] and member_eligible(m,state.get("archetype"),fid,state.get("species"))]

def innate_passives(state):
    return list(dict.fromkeys(x for m in selected_members(state) for x in m.get("passives",[])))[:4]

def validate_groupings(data):
    from .module_registry import require,number
    from .character_rules import attribute_ids
    dims=data.get("groupings",[]);require(isinstance(dims,list) and len(dims)<=12,"Invalid grouping dimensions")
    ids={"faction"};classes={c["id"] for c in data["classes"]};pools=data["names"].get("pools",{})
    for d in dims:
        require(isinstance(d,dict) and isinstance(d.get("id"),str) and _ID.fullmatch(d["id"]) and d["id"] not in ids,"Invalid/duplicate grouping dimension")
        distinct=d.get("distinct_from",[])
        require(isinstance(distinct,list) and len(distinct)<=5 and all(isinstance(k,str) and k in ids for k in distinct) and len(set(distinct))==len(distinct),"distinct_from must reference preceding grouping axes")
        ids.add(d["id"]);require(isinstance(d.get("name"),str) and d["name"],"Missing grouping label")
        members=d.get("members");require(isinstance(members,list) and 1<=len(members)<=100,"Invalid grouping members")
        mid=set();profiles=data.get("species",{});species_ids=set(profiles)|{p["species"] for p in profiles.values()};attrs=set(attribute_ids(data));abilities={a["id"]:a for a in data["abilities"]};damage=set(data["damage_types"])
        for m in members:
            require(isinstance(m,dict) and isinstance(m.get("id"),str) and _ID.fullmatch(m["id"]) and m["id"] not in mid,"Invalid/duplicate grouping member")
            mid.add(m["id"]);require(isinstance(m.get("name"),str) and m["name"],"Missing grouping member name")
            number(m.get("weight",1),0,1000,"group weight")
            require(set(m.get("classes",[]))<=classes,"Unknown grouping class")
            if "species" in m:require(isinstance(m["species"],list) and m["species"] and set(m["species"])<=species_ids,"Unknown grouping species")
            if "visual" in m:require(isinstance(m["visual"],str) and 0<len(m["visual"])<=1600,"Invalid grouping visual description")
            for k,known,lo,hi in (("attribute_bonus",attrs,-2,2),("growth_bonus",attrs,-.06,.06),("resistances",damage,-.25,.25)):
                val=m.get(k,{})
                require(isinstance(val,dict) and set(val)<=known,"Unknown grouping modifier: "+k)
                for x in val.values():
                    number(x,lo,hi,"group "+k)
                    if k=="attribute_bonus":require(type(x) is int,"Grouping attribute bonus must be an integer")
            native=m.get("passives",[])
            require(isinstance(native,list) and len(native)<=1 and len(native)==len(set(native)) and all(x in abilities and abilities[x].get("category")=="passive" for x in native),"Invalid grouping innate passive")
            if m.get("name_pool"):require(m["name_pool"] in pools,"Unknown grouping name pool")
            for key,rows in m.get("appearance",{}).items():
                require(key in data["appearance"] and isinstance(rows,list) and rows,"Invalid grouping appearance")
                for row in rows:
                    require(isinstance(row.get("value"),str) and row["value"],"Invalid grouping appearance value");number(row.get("weight"),0,1000,"group appearance weight")
                require(sum(x["weight"] for x in rows)>0,"Empty grouping appearance weights")
        for cl in classes:require(any(m.get("weight",1)>0 and (not m.get("classes") or cl in m["classes"]) for m in members),"Grouping excludes class "+cl)

def groups_for(state,*,defs=None):
    from .faction_rules import faction_for
    result={"faction":faction_for(state)}
    saved=state.get("groups",{})
    for d in (definitions(readonly=True) if defs is None else defs)[1:]:
        excluded={result.get(k) for k in d.get("distinct_from",[])}
        candidates=[m for m in d["members"] if m["id"] not in excluded and member_eligible(m,state.get("archetype"),result["faction"],state.get("species"))]
        possible={m["id"] for m in candidates};v=saved.get(d["id"])
        if v in possible:result[d["id"]]=v
        elif (weighted_candidates:=[m for m in candidates if m.get("weight",1)>0]):
            # Deterministic lazy compatibility for old states when adding a dimension.
            r=random.Random(str(state.get("seed",0))+":"+d["id"])
            result[d["id"]]=r.choices([m["id"] for m in weighted_candidates],[m.get("weight",1) for m in weighted_candidates])[0]
    return result

def group_fields(state):
    defs=definitions(readonly=True);groups=groups_for(state,defs=defs);labels={}
    for d in defs:
        m=next((x for x in d["members"] if x["id"]==groups.get(d["id"])),None)
        if m:labels[d["id"]]=m["name"]
    return {"groups":groups,"group_labels":labels}

def assign_groups(state,overrides):
    from .rpg import weighted
    defs=definitions(readonly=True)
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
    # Honor explicit choices before random fallback so a dependent axis can
    # exclude a preceding member deterministically.
    trial={**state,"groups":{**state.get("groups",{}),**supplied}}
    g=groups_for(trial,defs=defs)
    if "faction" in supplied and supplied["faction"]!=g["faction"]:raise ValueError("Incompatible primary grouping selection")
    for d in defs[1:]:
        if d["id"] in supplied:
            val=supplied[d["id"]]
            if val!=g.get(d["id"]) or not any(m["id"]==val and member_eligible(m,state.get("archetype"),g["faction"],state.get("species")) for m in d["members"]):raise ValueError("Incompatible grouping selection")
            g[d["id"]]=val
        if d["id"] not in g:raise ValueError("No compatible grouping member")
        m=next(x for x in d["members"] if x["id"]==g[d["id"]])
        r=random.Random(str(state["seed"])+":appearance:"+d["id"])
        for key,items in m.get("appearance",{}).items():
            if m.get("visual"):
                supplied_value=overrides.get(key)
                if supplied_value in (None,""):
                    state[key]=weighted(r,items)
                elif supplied_value not in {x["value"] for x in items if x.get("weight",1)>0}:
                    raise ValueError("Appearance is not compatible with selected grouping: "+key)
                else:
                    state[key]=supplied_value
            elif key not in overrides:state[key]=weighted(r,items)
        if m.get("name_pool"):state["name_pool"]=m["name_pool"]
    state["groups"]=g

def matches_group_requirements(state,requirements):
    if not requirements:return True
    groups=groups_for(state)
    return all(groups.get(key) in values for key,values in requirements.items())

def validate_state(state):
    saved=state.get("groups",{})
    if not isinstance(saved,dict):raise ValueError("Invalid character group map")
    defs=definitions(readonly=True)
    if set(saved)-{d["id"] for d in defs}:raise ValueError("Unknown group dimension")
    for d in defs:
        if d["id"] not in saved:continue
        if any(saved.get(k)==saved[d["id"]] for k in d.get("distinct_from",[])) or not any(m["id"]==saved[d["id"]] and member_eligible(m,state.get("archetype"),groups_for(state,defs=defs)["faction"],state.get("species")) for m in d["members"]):raise ValueError("Unknown/incompatible grouping member")
    if saved.get("faction") and saved["faction"]!=groups_for(state)["faction"]:raise ValueError("Inconsistent primary affiliation")

def valid_pairs(pairs,known):
    """Each bounded requirement must identify two distinct authored members."""
    if not isinstance(pairs,list) or len(pairs)>5:return False
    for p in pairs:
        if not isinstance(p,dict) or set(p)!={"dimensions","members"}:return False
        ds=p["dimensions"];members=p["members"]
        if not isinstance(ds,list) or not 1<=len(ds)<=4 or not all(isinstance(d,str) and d in known for d in ds) or len(ds)!=len(set(ds)):return False
        if not isinstance(members,list) or len(members)!=2 or not all(isinstance(m,str) and any(m in known[d] for d in ds) for m in members):return False
        if members[0]==members[1]:return False
    return True

