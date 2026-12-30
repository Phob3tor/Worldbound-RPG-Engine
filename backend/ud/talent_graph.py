"""Declarative talent graph validation and deterministic allocation; no executable content."""
import math,re,copy
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
STAT_CAPS={"hp":.24,"attack":.24,"defense":.24,"initiative":.18,"accuracy":.08,"evasion":.08,"crit":.10,"crit_damage":.25,"status_accuracy":.10,"status_resistance":.10,"resistance":.08,"healing_power":.25,"shield_power":.25}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def num(x,lo,hi):return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def validate(raw,classes,groups,slots,damage,statuses,abilities=(),group_dimensions=None,gear_categories=(),attributes=(),rank_cap=6,level_cap=150,resources=()):
    known=group_dimensions or {"group:faction":set(groups)}
    def group_condition(x):
        if isinstance(x,list):return all(isinstance(v,str) and v in groups for v in x)
        return isinstance(x,dict) and all("group:"+k in known and isinstance(v,list) and v and all(i in known["group:"+k] for i in v) for k,v in x.items())
    require(isinstance(raw,dict) and raw.get("format")=="graph","Invalid talent graph format")
    points=raw.get("points",{});require(isinstance(points,dict),"Invalid talent points")
    enabled=raw.get("enabled",True);require(type(enabled) is bool,"Invalid talent enabled flag")
    require(integer(points.get("cap"),1 if enabled else 0,200),"Invalid talent point cap")
    sources=points.get("sources");require(isinstance(sources,list) and (1 if enabled else 0)<=len(sources)<=16,"Invalid talent point sources")
    for x in sources:
        require(isinstance(x,dict) and x.get("source") in ("level","rank","achievement"),"Invalid point source")
        limit=level_cap if x["source"]=="level" else rank_cap if x["source"]=="rank" else 1000000
        require(integer(x.get("start"),1,limit) and integer(x.get("end"),x["start"],limit) and integer(x.get("every"),1,limit) and integer(x.get("amount"),1,10) and (x["source"]!="achievement" or x.get("metric") in ("wins","battles","kills")),"Invalid point source")
    require(integer(points.get("refund_cost",0),0,10000) and type(points.get("refund_enabled",True)) is bool,"Invalid refund policy")
    trees=raw.get("trees");require(isinstance(trees,list) and (1 if raw.get("enabled",True) else 0)<=len(trees)<=100,"Invalid talent trees")
    require(type(raw.get("enabled",True)) is bool,"Invalid talent enabled flag")
    treeids=set();nodes={};owner={}
    for t in trees:
        require(isinstance(t,dict) and isinstance(t.get("id"),str) and ID.fullmatch(t["id"]) and t["id"] not in treeids,"Invalid talent tree ID")
        treeids.add(t["id"]);require(isinstance(t.get("name"),str) and t["name"],"Missing talent tree name")
        require(all(integer(x,0,2147483647) for x in t.get("individual_seeds",[])),"Invalid individual talent condition")
        require(set(t.get("classes",[]))<=set(classes) and group_condition(t.get("groups",[])),"Unknown talent tree condition")
        require(integer(t.get("cap",points["cap"]),1,points["cap"]),"Invalid tree point cap")
        require(set(t.get("gear_slots",[]))<=set(slots) and set(t.get("gear_categories",[]))<=set(gear_categories),"Invalid talent tree gear condition")
        require(isinstance(t.get("nodes"),list) and 1<=len(t["nodes"])<=100,"Invalid tree nodes")
        for n in t["nodes"]:
            require(isinstance(n,dict) and isinstance(n.get("id"),str) and ID.fullmatch(n["id"]) and n["id"] not in nodes,"Duplicate/invalid talent node ID")
            nodes[n["id"]]=n;owner[n["id"]]=t["id"]
            pos=n.get("position",{});require(isinstance(pos,dict) and num(pos.get("x"),-10000,10000) and num(pos.get("y"),-10000,10000),"Invalid talent position")
            require(isinstance(n.get("name"),str) and n["name"] and integer(n.get("cap"),1,10) and integer(n.get("cost",1),1,20) and integer(n.get("level",1),1,level_cap) and integer(n.get("rank",1),1,rank_cap),"Invalid talent node")
            require(set(n.get("classes",[]))<=set(classes) and group_condition(n.get("groups",[])) and set(n.get("gear_slots",[]))<=set(slots) and set(n.get("gear_categories",[]))<=set(gear_categories),"Unknown talent condition")
            require(isinstance(n.get("requires",[]),list),"Invalid prerequisites")
            require(n.get("exclusive_group") is None or isinstance(n["exclusive_group"],str) and ID.fullmatch(n["exclusive_group"]),"Invalid exclusive group")
            effects=n.get("effects");require(isinstance(effects,list) and 1<=len(effects)<=8,"Invalid talent effects")
            for e in effects:
                stat=e.get("stat");mode=e.get("mode");amount=e.get("amount")
                allowed=stat in STAT_CAPS or stat in ("opening_shield","round_heal","team_attack","kill_ap") or isinstance(stat,str) and (stat.startswith("attribute:") and stat.split(":",1)[1] in attributes or stat.startswith(("damage_resistance:","damage_bonus:")) and stat.split(":",1)[1] in damage or stat.startswith("status_resistance:") and stat.split(":",1)[1] in statuses or stat.startswith("cooldown:") and stat.split(":",1)[1] in abilities or stat.startswith("ability_level:") and stat.split(":",1)[1] in abilities or stat.startswith("unlock_ability:") and stat.split(":",1)[1] in abilities or stat.startswith(("resource_max:","resource_start:","resource_regen:")) and stat.split(":",1)[1] in resources)
                require(allowed and mode in ("relative","fraction","add") and num(amount,0,1 if isinstance(stat,str) and (stat.startswith(("cooldown:","ability_level:","unlock_ability:","resource_max:","resource_start:","resource_regen:")) or stat=="kill_ap") else .15),"Invalid talent effect")
    require(len(nodes)<=1000,"Too many talent nodes")
    for n in nodes.values():
        for r in n.get("requires",[]):
            require(isinstance(r,dict) and r.get("id") in nodes and integer(r.get("ranks"),1,nodes[r["id"]]["cap"]),"Invalid prerequisite reference")
            require(owner[r["id"]]==owner[n["id"]],"Cross-tree prerequisite not supported")
    topological(list(nodes.values()))
    return raw

def topological(nodes):
    pending={n["id"]:n for n in nodes};ordered=[];done=set()
    while pending:
        batch=[n for n in pending.values() if all(r["id"] in done for r in n.get("requires",[]))]
        require(bool(batch),"Talent graph contains cycle or missing prerequisite")
        for n in batch:ordered.append(n);done.add(n["id"]);del pending[n["id"]]
    return ordered

def points_for(config,level,rank,b=None):
    if not config.get("enabled",True):return 0
    total=0
    for s in config["points"]["sources"]:
        v=min(s["end"],level if s["source"]=="level" else rank if s["source"]=="rank" else (b or {}).get("combat",{}).get(s["metric"],0))
        if v>=s["start"]:total+=(1+(v-s["start"])//s["every"])*s["amount"]
    return min(config["points"]["cap"],total)

def group(b):return b.get("faction_id") or b.get("group_id") or b.get("nation_id")
def matches(b,condition):
    if not condition:return True
    if isinstance(condition,dict):
        from .groupings import matches_group_requirements
        return matches_group_requirements(b,condition)
    return group(b) in condition
def tree_eligible(t,b,allow_legacy=False,tree_id=None):
    from .compatibility import allowed,legacy_ids
    if not allowed(b,"talent",[t["id"],tree_id] if tree_id else t["id"]):
        if not allow_legacy or not ({t["id"],*(n["id"] for n in t.get("nodes",[]))}&legacy_ids(b,"talents")):return False
    return (not t.get("classes") or b["archetype"] in t["classes"]) and matches(b,t.get("groups")) and (not t.get("individual_seeds") or b.get("seed") in t["individual_seeds"])
def conditioned(n,b,allow_legacy=False,tree_id=None):
    if not tree_eligible(n,b,allow_legacy,tree_id):return False
    if not n.get("gear_slots") and not n.get("gear_categories"):return True
    from .gear_rules import eligible_equipment
    eq=eligible_equipment(b)
    categories={item.get("category") for item in eq.values()}
    return all(k in eq for k in n.get("gear_slots",[])) and set(n.get("gear_categories",[]))<=categories
def trees_for(config,b):
    return [t for t in config["trees"] if tree_eligible(t,b,allow_legacy=True)] if config.get("enabled",True) else []
def alloc(config,b,level=None,rank=None):
    raw=b.get("talents",{})
    if not isinstance(raw,dict):return {}
    level=b["level"] if level is None else level;rank=b["rank"] if rank is None else rank
    remaining=points_for(config,level,rank,b);out={};chosen={}
    for t in trees_for(config,b):
        tree_remaining=t.get("cap",config["points"]["cap"])
        for n in topological(t["nodes"]):
            id=n["id"];v=raw.get(id,0);ex=n.get("exclusive_group")
            if type(v) is not int or v<1 or not tree_eligible(n,b,allow_legacy=True,tree_id=t["id"]) or n.get("level",1)>level or n.get("rank",1)>rank:continue
            if (ex and ex in chosen and chosen[ex]!=id) or any(out.get(r["id"],0)<r["ranks"] for r in n.get("requires",[])):continue
            # Gear conditions suppress effects while missing, without destroying acquired points.
            cost=n.get("cost",1);count=min(v,n["cap"],remaining//cost,tree_remaining//cost)
            if count:out[id]=count;remaining-=count*cost;tree_remaining-=count*cost
            if count and ex:chosen[ex]=id
    return out

def spent(config,used):return sum(used.get(n["id"],0)*n.get("cost",1) for t in config["trees"] for n in t["nodes"])
def tree_spent(t,used):return sum(used.get(n["id"],0)*n.get("cost",1) for n in t["nodes"])
def reason(config,b,t,n,used):
    if used.get(n["id"],0)>=n["cap"]:return "Talent fully mastered"
    if b["level"]<n.get("level",1):return "Character level too low"
    if b["rank"]<n.get("rank",1):return "Character rank too low"
    if not conditioned(t,b) or not conditioned(n,b,tree_id=t["id"]):return "Talent condition not met"
    if any(used.get(r["id"],0)<r["ranks"] for r in n.get("requires",[])):return "Prerequisite talent required"
    if n.get("exclusive_group") and any(x["id"]!=n["id"] and x.get("exclusive_group")==n["exclusive_group"] and used.get(x["id"]) for t in trees_for(config,b) for x in t["nodes"]):return "Exclusive path already selected"
    if tree_spent(t,used)+n.get("cost",1)>t.get("cap",config["points"]["cap"]):return "Tree point cap reached"
    if spent(config,used)+n.get("cost",1)>points_for(config,b["level"],b["rank"],b):return "No talent points remaining"
    return ""
def refund(config,b,id):
    if not config["points"].get("refund_enabled",True):raise ValueError("Talent refunds disabled")
    used=alloc(config,b)
    if not used.get(id):raise ValueError("Talent not learned")
    candidate=dict(used);candidate[id]-=1
    if not candidate[id]:del candidate[id]
    if alloc(config,{**b,"talents":candidate})!=candidate:raise ValueError("Refund dependent talents first")
    return candidate
def effects(config,b,level=None,rank=None):
    used=alloc(config,b,level,rank);result={}
    for t in trees_for(config,b):
        if not conditioned(t,b,allow_legacy=True):continue
        for n in t["nodes"]:
            if not used.get(n["id"]) or not conditioned(n,b,allow_legacy=True,tree_id=t["id"]):continue
            for e in n["effects"]:
                k=e["stat"];result[k]=min(STAT_CAPS.get(k,1 if k=="kill_ap" else .10 if k in ("round_heal","team_attack") else 3 if k.startswith(("cooldown:","ability_level:","unlock_ability:","resource_max:","resource_start:","resource_regen:")) else .25),result.get(k,0)+used[n["id"]]*e["amount"])
    return {k:round(v,5) for k,v in result.items()}
