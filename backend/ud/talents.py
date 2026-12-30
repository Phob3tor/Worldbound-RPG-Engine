"""Pure, bounded class talent rules. Saved state stores only node IDs and ranks.

Talent points are derived from current level, not stored currency. Existing
characters have zero allocations until spending points. Bonuses are calculated
from local tree data, not from editable biography, gear, or client stats.
"""
import copy
from .content import read

# Fractional percentages of base stats, or additive chance/multiplier points.
SCALING={"hp","attack","defense","initiative"}
STATS={
    "hp":(.02,.24), "attack":(.02,.24), "defense":(.02,.24), "initiative":(.015,.18),
    "accuracy":(.006,.08), "evasion":(.007,.08), "crit":(.008,.10), "crit_damage":(.02,.25),
    "status_accuracy":(.008,.10), "status_resistance":(.008,.10), "resistance":(.006,.08),
    "healing_power":(.025,.25), "shield_power":(.025,.25),
}
STAT_NAMES={"hp":"Health","attack":"Attack","defense":"Defense","initiative":"Initiative","accuracy":"Accuracy",
            "evasion":"Evasion","crit":"Critical chance","crit_damage":"Critical damage","status_accuracy":"Status accuracy",
            "status_resistance":"Status resistance","resistance":"Resistance","healing_power":"Healing power","shield_power":"Shield power"}
MAX_POINTS=20
# rank cap, minimum level/rank, previous node requirement, per-rank strength.
TIERS=((3,1,1,0,1.0),(3,10,1,2,1.0),(2,20,1,2,1.4),(1,35,2,1,2.0))

def earned(level):
    lvl=max(1,min(150,int(level)))
    return min(MAX_POINTS,1+(min(50,lvl)-1)//5+max(0,lvl-50)//10)

def next_point(level):
    return next((lvl for lvl in range(level+1,151) if earned(lvl)>earned(level)),None)

def _effect(stat,mult):
    mode="relative" if stat in SCALING else "fraction" if stat in ("healing_power","shield_power") else "add"
    return {"stat":stat,"label":STAT_NAMES[stat],"mode":mode,"amount":round(STATS[stat][0]*mult,5)}

def tree(archetype):
    """Expand compact data into a fixed-depth, acyclic, validated tree."""
    raw=read("talents",{})
    rows=raw.get(archetype,[]) if isinstance(raw,dict) else []
    if not isinstance(rows,list):return []
    branches=[];seen=set()
    for b in rows[:3]:
        if not isinstance(b,dict):continue
        id=b.get("id");name=b.get("name");steps=b.get("steps");mastery=b.get("mastery")
        if not isinstance(id,str) or not id.isascii() or not id.replace("_","").isalnum() or len(id)>32 or id in seen:continue
        if not isinstance(name,str) or not name.strip() or len(name)>80:continue
        if not isinstance(steps,list) or len(steps)!=3 or not all(isinstance(s,str) and s in STATS for s in steps):continue
        if not isinstance(mastery,list) or len(mastery)!=2 or not all(isinstance(s,str) and s in STATS for s in mastery) or len(set(mastery))!=2:continue
        seen.add(id);nodes=[]
        for i,(cap,level,rank,prior,mult) in enumerate(TIERS):
            nid=f"{archetype}_{id}_{i+1}"
            stat=steps[i] if i<3 else None
            nodes.append({"id":nid,"tier":i+1,"name":STAT_NAMES[stat] if stat else "Branch mastery","cap":cap,
                          "level":level,"rank":rank,"requires":{"id":nodes[-1]["id"],"ranks":prior,"name":nodes[-1]["name"]} if prior else None,
                          "effects":[_effect(s,mult) for s in ([stat] if stat else mastery)]})
        branches.append({"id":id,"name":name,"nodes":nodes})
    return branches

def allocation(b,level=None,rank=None,branches=None):
    """Only real, currently legal ranks contribute; never trust forged state."""
    raw=b.get("talents",{})
    if not isinstance(raw,dict) or not raw:return {}
    level=b["level"] if level is None else level;rank=b["rank"] if rank is None else rank
    branches=tree(b["archetype"]) if branches is None else branches
    remaining=earned(level);out={}
    # Stable tier-first order: when a sandbox edit lowers the point budget,
    # preserve early valid choices before higher talents.
    for tier in range(4):
        for branch in branches:
            n=branch["nodes"][tier];r=raw.get(n["id"],0);req=n["requires"]
            if not isinstance(r,int) or isinstance(r,bool) or r<=0 or n["level"]>level or n["rank"]>rank:continue
            if req and out.get(req["id"],0)<req["ranks"]:continue
            allowed=min(r,n["cap"],remaining)
            if allowed:out[n["id"]]=allowed;remaining-=allowed
            if remaining<=0:return out
    return out

def validate_state(b):
    if "talents" not in b:return
    raw=b["talents"]
    if not isinstance(raw,dict) or len(raw)>12 or any(not isinstance(k,str) or not isinstance(v,int) or isinstance(v,bool) or v<1 for k,v in raw.items()):
        raise ValueError("Invalid talent allocation")
    if raw!=allocation(b):raise ValueError("Invalid talent requirements or point budget")

def reconcile(b):
    """Keep the legal subset after explicitly changing class/rank/level."""
    if not b.get("talents"):return {}
    old=b["talents"];new=allocation(b)
    b["talents"]=new
    return {k:v-new.get(k,0) for k,v in old.items() if isinstance(v,int) and v>new.get(k,0)} if isinstance(old,dict) else {}

def bonuses(b,level=None,rank=None):
    if not b.get("talents"):return {}
    branches=tree(b["archetype"])
    ranks=allocation(b,level,rank,branches);result={}
    for branch in branches:
        for node in branch["nodes"]:
            for effect in node["effects"]:
                stat=effect["stat"];n=ranks.get(node["id"],0)
                if n:result[stat]=round(min(STATS[stat][1],result.get(stat,0)+n*effect["amount"]),5)
    return result

def apply_base(s,b,level=None,rank=None):
    """Return additional utility power contribution; zero allocation is exact no-op."""
    mods=bonuses(b,level,rank)
    for k,v in mods.items():
        if k in SCALING:s[k]=round(s[k]*(1+v),2)
        else:s[k]=round(s.get(k,0)+v,5)
    # Main combat power formula already accounts for HP/attack/defense/
    # initiative/crit. Utility-only talent choices should still rank sensibly.
    return sum(v*(50 if k=="crit_damage" else 100) for k,v in mods.items() if k not in SCALING|{"crit"})

def _failure(node,ranks,level,rank,remaining):
    if ranks.get(node["id"],0)>=node["cap"]:return "Talent fully mastered"
    if level<node["level"]:return "Character level too low"
    if rank<node["rank"]:return "Character rank too low"
    req=node["requires"]
    if req and ranks.get(req["id"],0)<req["ranks"]:return "Prerequisite talent required"
    if remaining<1:return "No talent points remaining"
    return ""

def spend(b,id):
    validate_state(b)
    branches=tree(b["archetype"])
    node=next((n for branch in branches for n in branch["nodes"] if n["id"]==id),None)
    if not node:raise ValueError("Unknown talent")
    used=allocation(b,branches=branches)
    error=_failure(node,used,b["level"],b["rank"],earned(b["level"])-sum(used.values()))
    if error:raise ValueError(error)
    used[id]=used.get(id,0)+1;b["talents"]=used
    return used[id]

def view(b,stats):
    branches=tree(b["archetype"]);used=allocation(b,branches=branches)
    # Old or corrupt edited saves are never buffed by invalid allocations.
    points=earned(b["level"]);remaining=points-sum(used.values())
    data={"points":points,"spent":sum(used.values()),"remaining":remaining,"next_point_level":next_point(b["level"]),
          "branches":[],"bonuses":bonuses(b),"allocations":used}
    current=stats(b) if branches and remaining else {}
    for branch in branches:
        nodes=[]
        for node in branch["nodes"]:
            reason=_failure(node,used,b["level"],b["rank"],remaining)
            result={**node,"current":used.get(node["id"],0),"can_allocate":not reason,"reason":reason,"preview":{}}
            if not reason:
                new={**b,"talents":{**used,node["id"]:used.get(node["id"],0)+1}}
                after=stats(new)
                for k in {e["stat"] for e in node["effects"]}|{"power"}:
                    before=current.get(k,0);value=after.get(k,0)
                    if before!=value:result["preview"][k]={"before":before,"after":value}
            nodes.append(result)
        data["branches"].append({**branch,"nodes":nodes,"spent":sum(used.get(n["id"],0) for n in nodes)})
    return data

# Legacy compact branches retain their exact point formula and allocation IDs.
from . import talent_graph as graph
_legacy_allocation=allocation
_legacy_validate=validate_state
_legacy_bonuses=bonuses
_legacy_spend=spend
_legacy_view=view
def config():
    raw=read("talents",{})
    return raw if isinstance(raw,dict) and raw.get("format")=="graph" else None
def allocation(b,level=None,rank=None,branches=None):
    c=config()
    return graph.alloc(c,b,level,rank) if c else _legacy_allocation(b,level,rank,branches)
def validate_state(b):
    c=config()
    if not c:return _legacy_validate(b)
    raw=b.get("talents",{})
    if not isinstance(raw,dict) or len(raw)>1000 or any(not isinstance(k,str) or type(v) is not int or v<1 for k,v in raw.items()) or raw!=allocation(b):
        raise ValueError("Invalid talent allocation")
def bonuses(b,level=None,rank=None):
    if not b.get("talents"):return {}
    c=config()
    return graph.effects(c,b,level,rank) if c else _legacy_bonuses(b,level,rank)
def apply_base(s,b,level=None,rank=None):
    mods=bonuses(b,level,rank)
    for k,v in mods.items():
        if k.startswith(("resource_max:","resource_start:","resource_regen:")):
            s[k]=v;continue
        if k not in STATS:continue
        if k in SCALING:s[k]=round(s[k]*(1+v),2)
        else:s[k]=round(s.get(k,0)+v,5)
    return sum(v*(50 if k=="crit_damage" else 100) for k,v in mods.items() if k in STATS and k not in SCALING|{"crit"})
def spend(b,id):
    c=config()
    if not c:
        from .compatibility import allowed,freeze
        branch=next((x for x in tree(b["archetype"]) if any(n["id"]==id for n in x["nodes"])),None)
        if branch and not allowed(b,"talent",[b["archetype"]+"_"+branch["id"],id]):raise ValueError("Talent condition not met")
        freeze(b)
        return _legacy_spend(b,id)
    from .compatibility import freeze
    freeze(b)
    validate_state(b);used=allocation(b)
    for t in graph.trees_for(c,b):
        for n in t["nodes"]:
            if n["id"]!=id:continue
            error=graph.reason(c,b,t,n,used)
            if error:raise ValueError(error)
            used[id]=used.get(id,0)+1;b["talents"]=used;return used[id]
    raise ValueError("Unknown talent")
def refund(b,id):
    c=config()
    if not c:raise ValueError("Use full talent reset")
    validate_state(b);b["talents"]=graph.refund(c,b,id)
    return b["talents"].get(id,0)
def refund_cost():
    c=config()
    if not c:return 0
    if not c["points"].get("refund_enabled",True):raise ValueError("Talent refunds disabled")
    return c["points"].get("refund_cost",0)
def view(b,stats):
    c=config()
    if not c:return _legacy_view(b,stats)
    used=allocation(b);points=graph.points_for(c,b["level"],b["rank"],b);spent=graph.spent(c,used)
    result={"format":"graph","points":points,"spent":spent,"remaining":points-spent,"next_point_level":next((l for l in range(b["level"]+1,1+max(x["max_level"] for x in read("rarity"))) if graph.points_for(c,l,b["rank"],b)>points),None),
           "branches":[],"trees":[],"bonuses":bonuses(b),"allocations":used,"refund_enabled":c["points"].get("refund_enabled",True),"refund_cost":c["points"].get("refund_cost",0),"point_sources":c["points"]["sources"]}
    current=stats(b)
    for t in graph.trees_for(c,b):
        nodes=[];edges=[];names={n["id"]:n["name"] for n in t["nodes"]}
        for n in t["nodes"]:
            reason=graph.reason(c,b,t,n,used);rr=""
            try:graph.refund(c,b,n["id"])
            except ValueError as e:rr=str(e)
            node={**copy.deepcopy(n),"level":n.get("level",1),"rank":n.get("rank",1),"cost":n.get("cost",1),"current":used.get(n["id"],0),"can_allocate":not reason,"reason":reason,"can_refund":not rr,"refund_reason":rr,"preview":{}}
            node["requires"]=[{**r,"name":names[r["id"]]} for r in n.get("requires",[])]
            edges.extend({"from":r["id"],"to":n["id"],"ranks":r["ranks"]} for r in node["requires"])
            if not reason:
                after=stats({**b,"talents":{**used,n["id"]:used.get(n["id"],0)+1}})
                node["preview"]={k:{"before":current.get(k,0),"after":after[k]} for k in {e["stat"] for e in n["effects"]}|{"power"} if k in after and after[k]!=current.get(k,0)}
            nodes.append(node)
        result["trees"].append({**t,"nodes":nodes,"edges":edges,"spent":graph.tree_spent(t,used),"cap":t.get("cap",c["points"]["cap"])})
    return result

def primary_bonuses(b,level=None,rank=None):
    return {k.split(":",1)[1]:v for k,v in bonuses(b,level,rank).items() if k.startswith("attribute:")}
