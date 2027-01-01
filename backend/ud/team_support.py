"""Optional bounded morale and shared team support for fictional RPG encounters.

No geographical, military, medical or operational modelling. All progress
represents abstract game milestones, never people counted as resources.
"""
from __future__ import annotations
import copy,math,re
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
SIDES=("A","B")
PROGRESS=("aid","evacuation","withdrawal","protection","relay")
KINDS={x+"_completed" for x in PROGRESS if x!="aid"}|{"aid_delivered","morale_at_least","supplies_at_least","coordination_at_least"}
EFIELDS={"coordination_cost","supplies_cost","coordination_delta","supplies_delta","morale_delta","target_morale_delta","resolve_delta","progress","morale_min","cooldown_relief","affinity_morale"}
def need(ok,msg):
    if not ok:raise ValueError("Team support: "+msg)
def integer(x,a,b):return type(x) is int and a<=x<=b
def number(x,a,b):return type(x) in (float,int) and math.isfinite(x) and a<=x<=b
def text(x,n=600):return isinstance(x,str) and 0<len(x)<=n
def clamp(x,a,b):return max(a,min(b,x))
def other(id):return "B" if id=="A" else "A"
def config(data=None):
    if data is not None:return data.get("combat_rules",{}).get("team_support",{})
    from .content import read
    return read("combat_rules",{}).get("team_support",{})
def enabled(s):return bool(s.get("team_support"))
def current(s):return s["team_support"]["config"]
def row(s,id):return s["team_support"]["sides"][id]
def validate_setup(raw,cfg=None):
    c=config() if cfg is None else cfg
    need(isinstance(raw,dict) and set(raw)<={"initial"},"invalid initial setup")
    need(c or not raw,"support system unavailable")
    initial=raw.get("initial",{});need(isinstance(initial,dict) and set(initial)<=set(SIDES),"invalid initial teams")
    for v in initial.values():
        need(isinstance(v,dict) and set(v)<={"morale","coordination","supplies"},"invalid initial pools")
        for k,cap in (("morale",100),("coordination",c.get("coordination_max",20)),("supplies",c.get("supplies_max",20))):
            if k in v:need(integer(v[k],0,cap),"initial "+k+" outside cap")
    return copy.deepcopy(raw)
def validate(data):
    c=config(data);abilities=data.get("abilities",[])
    if not c:
        need(not any("support_effect" in a for a in abilities),"effect without configuration");return
    keys={"morale_resource","resolve_resource","focus_resource","coordination_max","coordination_start","supplies_max","supplies_start","psychological_types","morale_tiers","diversity"}
    need(isinstance(c,dict) and set(c)<=keys,"unknown support metadata")
    rr=data.get("combat_resources",{});defs={r["id"]:r for r in rr.get("definitions",[])}
    pools=[c.get(k+"_resource") for k in ("morale","resolve","focus")]
    need(len(set(pools))==3 and all(k in defs and defs[k].get("polarity","positive")=="positive" for k in pools),"three distinct positive resource pools required")
    need(all(set(pools)<=set(rr.get("classes",{}).get(cl["id"],rr.get("default",[]))) for cl in data.get("classes",[])),"every class needs morale/resolve/focus")
    for k in ("coordination","supplies"):
        need(integer(c.get(k+"_max",20),4,20) and integer(c.get(k+"_start",0),0,c.get(k+"_max",20)),"invalid shared "+k)
    ts=c.get("psychological_types",[]);need(isinstance(ts,list) and ts and len(set(ts))==len(ts) and set(ts)<=set(data.get("damage_types",[])),"unknown psychological damage type")
    tiers=c.get("morale_tiers",[]);need(isinstance(tiers,list) and 2<=len(tiers)<=6,"invalid morale tiers");at=-1;ids=set()
    for t in tiers:
        need(isinstance(t,dict) and set(t)<={"id","name","description","at","initiative","status_resistance","team_support","focus_regen_delta"} and isinstance(t.get("id"),str) and ID.fullmatch(t["id"]) and t["id"] not in ids and text(t.get("name"),120) and text(t.get("description")) and integer(t.get("at"),at+1,100),"invalid morale tier")
        need(number(t.get("initiative",0),-.10,.10) and number(t.get("status_resistance",0),-.08,.08) and number(t.get("team_support",0),0,.10) and integer(t.get("focus_regen_delta",0),-1,1),"morale modifier too large");at=t["at"];ids.add(t["id"])
    need(tiers[0]["at"]==0,"morale zero must have tier")
    div=c.get("diversity",[]);need(isinstance(div,list) and len(div)<=4,"invalid diversity rules");n=1
    for v in div:
        need(isinstance(v,dict) and set(v)<={"networks","coordination_start","initiative","status_resistance","team_support"} and integer(v.get("networks"),n+1,5) and integer(v.get("coordination_start",0),0,3) and number(v.get("initiative",0),0,.05) and number(v.get("status_resistance",0),0,.06) and number(v.get("team_support",0),0,.08),"invalid diversity benefit");n=v["networks"]
    for a in abilities:
        e=a.get("support_effect")
        if e is None:continue
        need(isinstance(e,dict) and e and set(e)<=EFIELDS and a.get("category")!="passive",a["id"]+" invalid support effect")
        need(a.get("ap",0)>0 or bool(a.get("resource_costs")) or e.get("coordination_cost",0)>0 or e.get("supplies_cost",0)>0,a["id"]+" support action needs cost")
        need(not a.get("copyable"),a["id"]+" shared effect cannot be copied")
        for k in ("coordination_cost","supplies_cost"):
            if k in e:need(integer(e[k],1,6),"invalid shared price")
        for k in ("coordination_delta","supplies_delta","morale_delta","target_morale_delta","resolve_delta"):
            if k in e:need(integer(e[k],-3,3),"invalid delta")
        if "cooldown_relief" in e:need(e["cooldown_relief"]==1 and e.get("coordination_cost",0)>=1 and a.get("target") in ("ally","all_allies"),"cooldown relief needs shared coordination and ally target")
        if "affinity_morale" in e:need(e["affinity_morale"]==1 and a.get("target") in ("ally","all_allies"),"affinity morale needs ally target")
        if "morale_min" in e:need(integer(e["morale_min"],0,75),"morale threshold exceeds safe bound")
        if "progress" in e:
            p=e["progress"];need(isinstance(p,dict) and set(p)<=set(PROGRESS) and all(integer(v,1,3) for v in p.values()),"invalid service milestone")
    for ch in data.get("campaign",[]):
        for m in ch.get("missions",[]):
            cond=m.get("conditions",{})
            if "team_support" in cond:validate_setup(cond["team_support"],c)
def pool(s,u,key):return u.get("resources",{}).get(current(s)[key+"_resource"],{})
def value(s,u,key):return pool(s,u,key).get("current",0)
def morale(s,u):
    p=pool(s,u,"morale");return round(100*p.get("current",0)/max(1,p.get("max",1)))
def units(s,id):return [u for u in s["units"] if u["side"]==id and not u.get("summon") and u["hp"]>0]
def team_morale(s,id):
    us=units(s,id);return round(sum(morale(s,u) for u in us)/max(1,len(us)))
def change(s,u,key,n,log,source=None):
    from .combat_resources import change as resource_change,event
    k=current(s)[key+"_resource"];delta=resource_change(u,k,n)
    event(s,source or u,u,k,delta,log);return delta
def shared(s,id,key,n,log,actor=None):
    r=row(s,id);before=r[key];r[key]=clamp(before+n,0,current(s).get(key+"_max",20))
    if r[key]!=before:log(s,"team_support_pool",actor,resource=key,delta=r[key]-before,side=id)
    return r[key]-before
def tier(s,u):return max((x for x in current(s)["morale_tiers"] if x["at"]<=morale(s,u)),key=lambda x:x["at"])
def affiliated(s,u,t):
    a,b=u.get("character"),t.get("character")
    return bool(a and b and a!=b and any(set(p.get("members",[]))=={a,b} and p.get("affinity",0)>=25 for p in s.get("relationship_pairs",[])))
def setup(s,c,raw,log):
    if not c:
        if raw:raise ValueError("Team support unavailable")
        return
    q=validate_setup(raw or {},c);ini=q.get("initial",{});s["team_support"]={"config":copy.deepcopy(c),"sides":{},"round":0}
    for id in SIDES:
        us=units(s,id);factions={u.get("faction_id") for u in us if u.get("faction_id")};div=[v for v in c.get("diversity",[]) if len(factions)>=v["networks"]]
        d={k:round(sum(x.get(k,0) for x in div),5) for k in ("coordination_start","initiative","status_resistance","team_support")}
        d["coordination_start"]=min(3,int(d["coordination_start"]));d["initiative"]=min(.05,d["initiative"]);d["status_resistance"]=min(.06,d["status_resistance"]);d["team_support"]=min(.08,d["team_support"])
        i=ini.get(id,{})
        r={"coordination":clamp(i.get("coordination",c.get("coordination_start",0))+d["coordination_start"],0,c.get("coordination_max",20)),"supplies":i.get("supplies",c.get("supplies_start",0)),"progress":{k:0 for k in PROGRESS},"diversity":len(factions),"diversity_mods":d,"diversity_thresholds":[v["networks"] for v in div],"last_progress":{},"supply_replenishments":0,"coordinated_actions":0}
        s["team_support"]["sides"][id]=r
        for u in us:
            if "morale" in i:
                p=pool(s,u,"morale");p["current"]=round(p["max"]*i["morale"]/100)
            elif any(affiliated(s,u,t) for t in us):change(s,u,"morale",1,log)
        if div:log(s,"team_support_diversity",side=id,networks=len(factions))
def mods(s,u):
    if not enabled(s):return {}
    t=tier(s,u);d=row(s,u["side"])["diversity_mods"]
    return {"initiative":clamp(t.get("initiative",0)+d["initiative"],-.10,.15),"status_resistance":clamp(t.get("status_resistance",0)+d["status_resistance"],-.08,.14),"healing":min(.16,t.get("team_support",0)+d["team_support"])}
def regen(s,u,key):
    if not enabled(s) or key!=current(s)["focus_resource"]:return 0
    return tier(s,u).get("focus_regen_delta",0)
def psychological(s,typ):return enabled(s) and typ in current(s)["psychological_types"]
def impact(s,source,target,amount,log):
    # Abstract strength ratio capped to three resource units; no HP, wounds,
    # shields, lifesteal, physical reflection or counterattack effects.
    if target["hp"]<=0:return 0
    n=clamp(round(10*amount/max(1,target["max_hp"])),1,3)
    r=-change(s,target,"resolve",-n,log,source)
    m=-change(s,target,"morale",-(1 if r>=n else min(3,n+1)),log,source)
    log(s,"psychological_impact",source["id"] if source else None,target["id"],resolve=r,morale=m)
    return 0
def observe(s,kind,actor,target,kw,log):
    if kind not in ("damage","heal","down"):return
    a=next((u for u in s["units"] if u["id"]==actor),None);b=next((u for u in s["units"] if u["id"]==target),None)
    def once(u,k):
        if not u or u.get("summon") or u["hp"]<=0:return False
        marks=u.setdefault("support_marks",{})
        if marks.get(k)==s["round"]:return False
        marks[k]=s["round"];return True
    if kind=="damage" and b and kw.get("amount",0)>0:
        if kw["amount"]>=b["max_hp"]*.18 and once(b,"pressure"):change(s,b,"morale",-1,log,a)
        if a and a["side"]!=b["side"] and once(a,"success"):change(s,a,"morale",1,log)
    if kind=="heal" and b and kw.get("amount",0)>0 and a and a["side"]==b["side"] and a["id"]!=b["id"]:
        if once(b,"support"):change(s,b,"morale",1,log,a)
        if once(a,"coordination"):shared(s,a["side"],"coordination",1,log,a["id"])
    if kind=="down" and b and not b.get("summon"):
        for u in units(s,b["side"]):
            if once(u,"setback"):change(s,u,"morale",-1,log,b)
def round_start(s,log,negotiation=False):
    if not enabled(s) or s["team_support"]["round"]>=s["round"]:return
    s["team_support"]["round"]=s["round"]
    # Recovery floor prevents a self-sustaining downward spiral. No passive
    # supplies refill and no unlimited coordination accumulation.
    for id in SIDES:
        for u in units(s,id):
            if morale(s,u)<25:change(s,u,"morale",1,log)
        if negotiation:
            # Standard negotiation has no combat-resource regeneration.
            for u in units(s,id):
                if morale(s,u)<50:change(s,u,"morale",1,log)
def legal(s,u,a):
    e=a.get("support_effect",{})
    if not e:return True
    if not enabled(s) or u.get("summon"):return False
    r=row(s,u["side"])
    return morale(s,u)>=e.get("morale_min",0) and all(r[k]>=e.get(k+"_cost",0) for k in ("coordination","supplies"))
def spend(s,u,a,log):
    e=a.get("support_effect",{})
    for k in ("coordination","supplies"):
        if e.get(k+"_cost"):shared(s,u["side"],k,-e[k+"_cost"],log,u["id"])
def apply(s,u,a,targets,log):
    if not enabled(s) or u["hp"]<=0 or u.get("summon"):return
    e=a.get("support_effect",{});id=u["side"];r=row(s,id)
    if e.get("coordination_cost"):r["coordinated_actions"]=min(100,r["coordinated_actions"]+1)
    if e.get("coordination_delta"):shared(s,id,"coordination",e["coordination_delta"],log,u["id"])
    if e.get("supplies_delta",0)<0:shared(s,id,"supplies",e["supplies_delta"],log,u["id"])
    if e.get("supplies_delta",0)>0 and r["supply_replenishments"]<4:
        # Up to four replenishing actions per side, regardless of skill count.
        if shared(s,id,"supplies",e["supplies_delta"],log,u["id"])>0:r["supply_replenishments"]+=1
    for k in ("morale","resolve"):
        if e.get(k+"_delta"):change(s,u,k,e[k+"_delta"],log)
    if e.get("target_morale_delta"):
        seen=set()
        for t in targets:
            if t["id"] not in seen and t["hp"]>0:change(s,t,"morale",e["target_morale_delta"],log,u);seen.add(t["id"])
    if e.get("cooldown_relief") or e.get("affinity_morale"):
        for t in {z["id"]:z for z in targets}.values():
            if t["side"]!=id or t["id"]==u["id"] or t["hp"]<=0:continue
            if e.get("affinity_morale") and affiliated(s,u,t):change(s,t,"morale",1,log,u)
            if e.get("cooldown_relief") and t.get("support_cooldown_round")!=s["round"]:
                choices=[k for k,v in t["cooldowns"].items() if v>1 and k!=a["id"]]
                if choices:
                    k=max(choices,key=lambda k:(t["cooldowns"][k],k));t["cooldowns"][k]-=1;t["support_cooldown_round"]=s["round"];log(s,"team_support_cooldown",u["id"],t["id"],ability=k,amount=1)
    for k,v in e.get("progress",{}).items():
        # One credited milestone action per side per kind per round, no
        # multi-hit duplication; bounded abstract service progress, not persons.
        if r["last_progress"].get(k)!=s["round"]:
            r["last_progress"][k]=s["round"];r["progress"][k]=min(8,r["progress"][k]+v);log(s,"team_support_milestone",u["id"],side=id,milestone=k,progress=r["progress"][k])
def objective_value(s,o):
    if not enabled(s):return 0,False
    k=o["kind"];r=row(s,"A");n=o["target"]
    v=team_morale(s,"A") if k=="morale_at_least" else r["supplies"] if k=="supplies_at_least" else r["coordination"] if k=="coordination_at_least" else r["progress"]["aid" if k=="aid_delivered" else k.removesuffix("_completed")]
    return v,v>=n and s.get("operation",{}).get("completed_rounds",0)>=o.get("rounds",0)
def action(id,name,desc,negotiation=False,**e):
    return {"id":("negotiation_" if negotiation else "")+"team_support_"+id,"name":name,"description":desc,"category":"support","target":"self","ap":0 if negotiation else 1,"cooldown":0,"accuracy":1.0,"critical":False,"effects":[],"support_effect":e,**({"negotiation_points":1,"operation_effect":{}} if negotiation else {})}
def action_defs(s,u,negotiation=False):
    if not enabled(s) or u.get("summon"):return []
    id=u["side"];r=row(s,id);c=current(s);goals={o["kind"] for o in s.get("operation",{}).get("objectives",[]) if not o["complete"]} if id=="A" else set()
    a=[]
    if r["coordination"]<c.get("coordination_max",20):a.append(action("coordinate","Coordinate support","Add two Coordination to the team's shared pool.",negotiation,coordination_delta=2))
    if r["supplies"]<c.get("supplies_max",20) and r["supply_replenishments"]<4:a.append(action("replenish","Replenish shared supplies","Recover two abstract Supplies; four replenishing actions per team.",negotiation,supplies_delta=2))
    if morale(s,u)<100:a.append(action("encourage","Words of hope","Restore two Morale to the representative.",negotiation,morale_delta=2))
    if team_morale(s,id)<100 and r["coordination"]>=1:
        # Same action in negotiation and normal combat; team-wide morale
        # through actual unit deltas is handled explicitly as a bounded effect.
        a.append(action("rally","Shared courage","Spend one Coordination to restore Morale to the representative.",negotiation,coordination_cost=1,morale_delta=3))
    defs={"aid":("Ensure humanitarian support",{"supplies_cost":1}),"evacuation":("Complete safety arrangements",{"coordination_cost":1}),"withdrawal":("Agree to disengagement",{"coordination_cost":1}),"protection":("Provide protective support",{"supplies_cost":1}),"relay":("Reconcile essential information",{"coordination_cost":1})}
    for k,(name,cost) in defs.items():
        goal="aid_delivered" if k=="aid" else k+"_completed"
        if goal in goals and r["last_progress"].get(k)!=s["round"]:a.append(action(k,name,"Advance one abstract service milestone.",negotiation,progress={k:1},**cost))
    return [x for x in a if legal(s,u,x)]
def ai_score(s,u,a,scale,t=None):
    if not enabled(s) or u.get("summon"):return 0.
    e=a.get("support_effect",{});r=row(s,u["side"]);goals={o["kind"] for o in s.get("operation",{}).get("objectives",[]) if not o["complete"]} if u["side"]=="A" else set();score=0.
    for k in PROGRESS:
        g="aid_delivered" if k=="aid" else k+"_completed"
        if g in goals and r["last_progress"].get(k)!=s["round"]:
            if e.get("progress",{}).get(k):score+=scale*4
            if (k in ("aid","protection") and r["supplies"]<1 and e.get("supplies_delta",0)>0) or (k not in ("aid","protection") and r["coordination"]<1 and e.get("coordination_delta",0)>0):score+=scale*2.7
    if "supplies_at_least" in goals and e.get("supplies_delta",0)>0 and r["supply_replenishments"]<4:score+=scale*3
    if "coordination_at_least" in goals and e.get("coordination_delta",0)>0:score+=scale*3
    if "morale_at_least" in goals:
        if morale(s,u)<100 and e.get("morale_delta",0)>0:score+=scale*3
        if e.get("target_morale_delta",0)>0:score+=scale*2
    if e.get("morale_delta",0)>0 and morale(s,u)<35:score+=scale*.4
    if e.get("target_morale_delta",0)>0 and t and morale(s,t)<35:score+=scale*.25
    if e.get("cooldown_relief") and t and t["side"]==u["side"] and t.get("support_cooldown_round")!=s["round"] and any(v>1 for v in t["cooldowns"].values()):score+=scale*.30
    if e.get("coordination_delta",0)>0 and r["coordination"]<3:score+=scale*.15
    if e.get("supplies_delta",0)>0 and r["supplies"]<2 and r["supply_replenishments"]<4:score+=scale*.2
    if a.get("effects") and any(x.get("op")=="damage" and psychological(s,x.get("type")) for x in a["effects"]):score-=scale*.5
    return score
def public(s):
    q=s["team_support"];c=current(s)
    return {"sides":{id:{**copy.deepcopy(row(s,id)),"morale":team_morale(s,id)} for id in SIDES},"coordination_max":c.get("coordination_max",20),"supplies_max":c.get("supplies_max",20),"morale_resource":c["morale_resource"],"morale_tiers":copy.deepcopy(c["morale_tiers"])}
def public_unit(s,u,view):
    view["morale_percent"]=morale(s,u);view["morale_tier"]=copy.deepcopy(tier(s,u))
