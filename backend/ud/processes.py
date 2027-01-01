"""Optional finite delayed-action workflow and signed fictional resources.

Module definitions are snapshotted. Each process can advance only monotonically
through its ordered stages, or reach a terminal state. Delays, corrections,
signatures and submissions have explicit budgets. No executable rule content.
"""
from __future__ import annotations
import copy,math,re

ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
SIDES=("A","B")
KINDS={"applications_executed","workload_at_most","approvals_at_least","appeals_resolved","audits_completed","karma_balanced"}
EFIELDS={"submit","expedite","delay","sign","appeal","audit","workload_delta","target_workload_delta","karma_delta","target_karma_delta","karma_transfer","jurisdiction","approval_delta","karma_balance"}
TARGETS={"self","ally","enemy","all_allies","all_enemies"}
ACTIVE={"processing","pending_signature"}
TERMINAL={"executed","rejected","cancelled"}

def need(ok,msg):
    if not ok:raise ValueError("Processes: "+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def number(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
def text(x,n=400):return isinstance(x,str) and 0<len(x)<=n
def ids(x,known,limit=40):return isinstance(x,list) and len(x)<=limit and all(isinstance(y,str) and y in known for y in x) and len(set(x))==len(x)
def clamp(n,lo=0,hi=100):return max(lo,min(hi,n))
def other(id):return "B" if id=="A" else "A"
def config(data=None):
    if data is not None:return data.get("combat_rules",{}).get("processes",{})
    from .content import read
    return read("combat_rules",{}).get("processes",{})
def enabled(s):return bool(s.get("processes"))
def row(s,id):return s["processes"]["sides"][id]
def current(s):return s["processes"]["config"]
def definitions(s):return s["processes"]["definitions"]

def validate_setup(raw,cfg=None):
    cfg=config() if cfg is None else cfg
    need(isinstance(raw,dict) and set(raw)<={"initial"},"invalid initial setup")
    need(bool(cfg) or not raw,"processes unavailable")
    initial=raw.get("initial",{})
    need(isinstance(initial,dict) and set(initial)<=set(SIDES),"invalid initial team")
    for v in initial.values():
        need(isinstance(v,dict) and set(v)<={"workload","karma","approval"},"invalid initial resource")
        for key,(lo,hi) in {"workload":(0,100),"karma":(-cfg.get("karma_max",10),cfg.get("karma_max",10)),"approval":(0,20)}.items():
            if key in v:need(integer(v[key],lo,hi),"initial "+key+" outside bounds")
    return copy.deepcopy(raw)

def validate(data):
    c=config(data);abilities=data.get("abilities",[])
    summon_skills=[a for t in data.get("summons",{}).get("templates",[]) for a in t.get("skills",[])]
    if not c:
        need(not any("process_effect" in a for a in abilities+summon_skills),"process effects require configuration")
        return
    need(isinstance(c,dict) and set(c)<={"approval_resource","workload_resource","karma_resource","initial_workload","round_workload_delta","team_workload_enabled","max_active_per_team","max_active_per_owner","max_total_per_team","karma_max","initial_karma","karma_affinity","jurisdictions","class_jurisdictions","red_tape_statuses","workload_thresholds","applications","negotiation_application","basic_application"},"unknown process config")
    resources={r["id"]:r for r in data.get("combat_resources",{}).get("definitions",[])}
    rid=[c.get(k) for k in ("approval_resource","workload_resource","karma_resource")]
    need(all(x in resources for x in rid) and len(set(rid))==3,"unknown/duplicate resource pool")
    need(resources[c["workload_resource"]].get("polarity")=="negative","workload resource must have negative polarity")
    need(integer(c.get("karma_max",10),1,10) and resources[c["karma_resource"]]["max"]==2*c.get("karma_max",10),"karma resource uses signed midpoint")
    need(integer(c.get("initial_workload",0),0,100) and integer(c.get("round_workload_delta",0),-8,8) and type(c.get("team_workload_enabled",True)) is bool,"invalid workload setup")
    need(integer(c.get("initial_karma",0),-c.get("karma_max",10),c.get("karma_max",10)),"invalid initial karma")
    need(integer(c.get("max_active_per_team",3),1,3) and integer(c.get("max_active_per_owner",1),1,2) and integer(c.get("max_total_per_team",12),c.get("max_active_per_team",3),12),"invalid process caps")
    classes={a["id"] for a in data.get("classes",[])};statuses={a["id"] for a in data.get("status_effects",[])}
    affin=c.get("karma_affinity",{})
    need(isinstance(affin,dict) and set(affin)<=classes and all(v in ("positive","negative","balanced") for v in affin.values()),"invalid karma affinity")
    jurisdictions=c.get("jurisdictions",[]);need(isinstance(jurisdictions,list) and 1<=len(jurisdictions)<=30 and all(isinstance(x,dict) for x in jurisdictions),"invalid jurisdictions")
    jid=set()
    for j in jurisdictions:
        k=j.get("id");need(isinstance(k,str) and ID.fullmatch(k) and k not in jid and set(j)<={"id","name","description"} and text(j.get("name"),100) and text(j.get("description"),600),"invalid jurisdiction")
        jid.add(k)
    clj=c.get("class_jurisdictions",{})
    need(isinstance(clj,dict) and set(clj)<=classes and all(ids(v,jid,4) and v for v in clj.values()),"invalid class jurisdiction")
    need(ids(c.get("red_tape_statuses",[]),statuses,8),"unknown red tape status")
    for st in data.get("status_effects",[]):
        if "prevents_revive" in st:need(type(st["prevents_revive"]) is bool and st["kind"]=="negative","invalid revive block")
    thresholds=c.get("workload_thresholds",[]);need(isinstance(thresholds,list) and 2<=len(thresholds)<=6 and all(isinstance(x,dict) for x in thresholds),"invalid workload tiers")
    at=-1;tid=set()
    for t in thresholds:
        k=t.get("id");need(isinstance(k,str) and ID.fullmatch(k) and k not in tid and set(t)<={"id","name","at","description","initiative","ap_penalty","regen_penalty","delay_penalty"} and text(t.get("name"),100) and text(t.get("description"),600),"invalid workload tier")
        need(integer(t.get("at"),at+1,100) and number(t.get("initiative",0),-.15,0) and all(integer(t.get(f,0),0,1) for f in ("ap_penalty","regen_penalty","delay_penalty")),"excessive workload penalty")
        tid.add(k);at=t["at"]
    need(thresholds[0]["at"]==0,"workload needs zero baseline")
    types=set(data.get("damage_types",[]));apps=c.get("applications",[])
    need(isinstance(apps,list) and 1<=len(apps)<=40 and all(isinstance(a,dict) for a in apps),"invalid process catalogue")
    appids=set()
    for a in apps:
        k=a.get("id")
        need(isinstance(k,str) and ID.fullmatch(k) and k not in appids and set(a)<={"id","name","description","jurisdiction","stages","approval_cost","signatures","max_delay","priority","owner_down","target","effects"} and text(a.get("name"),100) and text(a.get("description"),800),"invalid application")
        appids.add(k)
        need(a.get("jurisdiction") in jid and a.get("target") in TARGETS and a.get("owner_down","cancel") in ("cancel","continue"),k+" invalid target or author")
        need(integer(a.get("approval_cost",0),0,5) and integer(a.get("signatures",0),0,2) and integer(a.get("max_delay",1),0,3) and integer(a.get("priority",0),0,10),k+" invalid cost/delay/signature")
        stages=a.get("stages",[])
        need(isinstance(stages,list) and 1<=len(stages)<=5 and all(isinstance(t,dict) and set(t)=={"id","name","rounds"} and isinstance(t["id"],str) and ID.fullmatch(t["id"]) and text(t["name"],100) and integer(t["rounds"],1,3) for t in stages),k+" invalid stages")
        need(len({t["id"] for t in stages})==len(stages) and sum(t["rounds"] for t in stages)<=8,k+" duplicate or excessive stages")
        effects=a.get("effects",[]);need(isinstance(effects,list) and 1<=len(effects)<=4 and all(isinstance(e,dict) for e in effects),k+" invalid effects")
        for e in effects:
            kind=e.get("op")
            if kind=="damage":need(set(e)<={"op","power","type"} and e.get("type") in types and number(e.get("power"),.01,.85 if a["target"]=="all_enemies" else 1.8),k+" invalid delayed damage")
            elif kind in ("heal","shield","revive"):
                need(set(e)<={"op","power"} and number(e.get("power"),.01,.25 if kind=="revive" else .45),k+" invalid delayed recovery")
                if kind=="revive":need(a["target"] in ("ally","all_allies"),k+" invalid revive target")
            elif kind=="status":need(set(e)<={"op","status","duration","chance"} and e.get("status") in statuses and integer(e.get("duration"),1,3) and number(e.get("chance",1),0,1),k+" invalid delayed status")
            elif kind=="resource":need(set(e)<={"op","resource","power"} and e.get("resource") in resources and integer(e.get("power"),-3,3),k+" invalid delayed resource")
            elif kind in ("cleanse","dispel"):need(set(e)<={"op","power"} and integer(e.get("power"),1,2),k+" invalid delayed cleanse")
            elif kind=="workload":need(set(e)<={"op","power"} and integer(e.get("power"),-20,20),k+" invalid delayed workload")
            elif kind=="karma":need(set(e)<={"op","power"} and integer(e.get("power"),-3,3),k+" invalid delayed karma")
            else:need(False,k+" unknown delayed effect")
        need(sum(e.get("power",0) for e in effects if e["op"] in ("heal","shield","revive"))<=.60,k+" combined recovery cap")
        need(sum(e.get("power",0) for e in effects if e["op"]=="damage")<=(.85 if a["target"]=="all_enemies" else 1.8),k+" combined damage cap")
    defs={a["id"]:a for a in apps}
    for key in ("negotiation_application","basic_application"):
        if key in c:
            need(c[key] in defs and defs[c[key]]["target"]=="self",key+" must be a self-target process")
            if key=="negotiation_application":
                need(all(e["op"] in ("resource","workload","karma") for e in defs[c[key]]["effects"]),key+" must be non-HP process")
    for a in abilities+summon_skills:
        if "process_effect" not in a:continue
        e=a["process_effect"];k=a["id"]
        need(isinstance(e,dict) and bool(e) and set(e)<=EFIELDS and a.get("category")!="passive",k+" invalid process ability")
        need(a.get("ap",0)>0 or bool(a.get("resource_costs")) or a in summon_skills,k+" process ability requires action cost")
        need(not a.get("copyable"),k+" process effects cannot be copied")
        if "submit" in e:
            need(e["submit"] in defs and a["target"]==defs[e["submit"]]["target"],k+" application target mismatch")
            need(defs[e["submit"]].get("approval_cost",0)+a.get("resource_costs",{}).get(c["approval_resource"],0)<=resources[c["approval_resource"]]["max"],k+" application approval cost exceeds pool")
        if a in summon_skills:need(set(e)<={"expedite","sign","workload_delta","target_workload_delta","jurisdiction","approval_delta"},k+" committee cannot file/recurse or attack applications")
        for f in ("expedite","delay","sign"):
            if f in e:need(integer(e[f],1,2),k+" invalid process speed")
        for f in ("workload_delta","target_workload_delta"):
            if f in e:need(integer(e[f],-20,20),k+" invalid workload change")
        for f in ("karma_delta","target_karma_delta","approval_delta"):
            if f in e:need(integer(e[f],-3,3),k+" invalid resource delta")
        if "karma_transfer" in e:need(integer(e["karma_transfer"],1,3) and a["target"] in ("ally","all_allies"),k+" invalid karma transfer")
        for f in ("appeal","audit","karma_balance"):
            if f in e:need(type(e[f]) is bool,k+" invalid process flag")
        if "jurisdiction" in e:need(e["jurisdiction"] in jid,k+" unknown jurisdiction")
    for ch in data.get("campaign",[]):
        for m in ch.get("missions",[]):
            if "processes" in m.get("conditions",{}):validate_setup(m["conditions"]["processes"],c)

def workload(s,u):
    p=u.get("resources",{}).get(current(s)["workload_resource"])
    return round(100*p["current"]/max(1,p["max"])) if p else u.get("process_workload",0)
def karma(s,u):
    p=u.get("resources",{}).get(current(s)["karma_resource"])
    return p["current"]-p["max"]//2 if p else u.get("process_karma",0)
def approval(s,u):
    p=u.get("resources",{}).get(current(s)["approval_resource"],{})
    return p.get("current",0)
def team_workload(s,id):
    if current(s).get("team_workload_enabled",True):return row(s,id)["workload"]
    xs=[workload(s,u) for u in s["units"] if u["side"]==id and not u.get("summon") and u["hp"]>0]
    return round(sum(xs)/max(1,len(xs)))
def team_karma(s,id):
    xs=[karma(s,u) for u in s["units"] if u["side"]==id and not u.get("summon") and u["hp"]>0]
    return round(sum(xs)/max(1,len(xs)),2)
def team_approval(s,id):
    return min(20,sum(approval(s,u) for u in s["units"] if u["side"]==id and not u.get("summon") and u["hp"]>0))
def tier(s,n):
    return max((t for t in current(s)["workload_thresholds"] if t["at"]<=n),key=lambda t:t["at"])
def effective_tier(s,u):return tier(s,max(workload(s,u),team_workload(s,u["side"])))
def _event(s,log,kind,actor=None,target=None,**kw):
    log(s,kind,actor,target,**kw)
    h=s["processes"]["history"];h.append({"round":s["round"],"kind":kind,"actor":actor,"target":target,**kw})
    if len(h)>100:del h[:-100]
def _resource(s,u,rid,delta,log):
    from .combat_resources import change,event
    n=change(u,rid,delta);event(s,u,u,rid,n,log);return n
def change_workload(s,u,delta,log,team=True):
    cfg=current(s);old=workload(s,u);pool=u.get("resources",{}).get(cfg["workload_resource"])
    if pool:
        # Quantize percentage changes to the existing negative resource pool.
        requested=round(delta*pool["max"]/100)
        if not requested and delta:requested=1 if delta>0 else -1
        _resource(s,u,cfg["workload_resource"],requested,log)
    else:u["process_workload"]=clamp(old+delta)
    if team and cfg.get("team_workload_enabled",True):
        r=row(s,u["side"]);before=r["workload"];r["workload"]=clamp(before+delta)
        if tier(s,before)["id"]!=tier(s,r["workload"])["id"]:
            t=tier(s,r["workload"]);_event(s,log,"workload_tier",u["id"],name=t["name"],side=u["side"],workload=r["workload"])
    return workload(s,u)-old
def change_karma(s,u,delta,log):
    cfg=current(s);old=karma(s,u);p=u.get("resources",{}).get(cfg["karma_resource"])
    if p:_resource(s,u,cfg["karma_resource"],delta,log)
    else:u["process_karma"]=clamp(old+delta,-cfg.get("karma_max",10),cfg.get("karma_max",10))
    return karma(s,u)-old
def transfer_karma(s,u,t,amount,log):
    if u is t or u["side"]!=t["side"] or t["hp"]<=0:return
    value=karma(s,u);n=min(abs(value),amount)
    if not n:return
    delta=n if value>0 else -n
    actual=change_karma(s,t,delta,log)
    if actual:change_karma(s,u,-actual,log)
def setup(s,cfg,raw,log):
    if not cfg:
        need(not raw,"process setup unavailable")
        return
    raw=validate_setup(raw or {},cfg);initial=raw.get("initial",{})
    s["processes"]={"version":1,"config":copy.deepcopy(cfg),"definitions":{a["id"]:copy.deepcopy(a) for a in cfg["applications"]},
                    "queue":[],"next_id":1,"last_round":1,"history":[],"sides":{}}
    for id in SIDES:
        init=initial.get(id,{})
        n=init.get("workload",cfg.get("initial_workload",0));k=init.get("karma",cfg.get("initial_karma",0))
        s["processes"]["sides"][id]={"workload":n,"submitted":0,"executed":0,"rejected":0,"cancelled":0,"appeals":0,"audits":0}
        for u in s["units"]:
            if u["side"]!=id:continue
            u["jurisdictions"]=list(cfg.get("class_jurisdictions",{}).get(u["archetype"],[]))
            p=u.get("resources",{}).get(cfg["workload_resource"])
            if p:
                baseline=round(n*p["max"]/100)
                p["current"]=baseline if "workload" in init else max(p["current"],baseline)
            else:u["process_workload"]=n
            p=u.get("resources",{}).get(cfg["karma_resource"])
            if p:p["current"]=clamp(p["max"]//2+k if "karma" in init else p["current"]+k,0,p["max"])
            else:u["process_karma"]=k
            if "approval" in init:
                p=u.get("resources",{}).get(cfg["approval_resource"])
                if p:p["current"]=min(p["max"],init["approval"])
    # Stable action definitions are snapshotted to support in-progress saves.
    s["processes"]["generic_actions"]=copy.deepcopy(GENERIC)
    _event(s,log,"process_setup",name="Application processing enabled")

def mods(s,u):
    if not enabled(s):return {}
    cfg=current(s);r={"initiative":effective_tier(s,u).get("initiative",0)}
    k=karma(s,u)/max(1,cfg.get("karma_max",10));a=cfg.get("karma_affinity",{}).get(u["archetype"])
    if a=="positive":r["healing"]=.08*k
    if a=="negative":r["attack"]=-.08*k
    if a=="balanced":r["status_resistance"]=.06*(1-min(1,abs(k)))
    return r
def regen_penalty(s,u,id):return effective_tier(s,u).get("regen_penalty",0) if enabled(s) and id==current(s)["approval_resource"] else 0
def red_tape(s,u):
    from .combat_resources import active_statuses
    return any(x["id"] in current(s).get("red_tape_statuses",[]) for x in active_statuses(s,u))
def adjust_ability(s,u,a):
    e=a.get("process_effect",{})
    # Core AP-free action and every workload countermeasure remain legal.
    relieving=e.get("workload_delta",0)<0 or e.get("target_workload_delta",0)<0
    special=bool(e.get("submit") or a.get("resource_costs",{}).get(current(s)["approval_resource"],0))
    if not special or relieving or a["id"] in ("basic","wait"):return a
    penalty=max(effective_tier(s,u).get("ap_penalty",0),int(red_tape(s,u)))
    return {**a,"ap":min(5,a.get("ap",0)+penalty),"process_ap_penalty":penalty} if penalty else a

def pending(s,id=None):
    return [p for p in s["processes"]["queue"] if p["state"] in ACTIVE and (id is None or p["side"]==id)]
def select(s,id,target=None,condition=lambda p:True):
    choices=[p for p in pending(s,id) if condition(p)]
    if target:
        own=[p for p in choices if p["owner"]==target["id"]]
        if own:choices=own
    return min(choices,key=lambda p:(-definitions(s)[p["type"]].get("priority",0),p["deadline"],p["id"])) if choices else None
def proc_cost(s,u,a):
    pid=a.get("process_effect",{}).get("submit")
    if not pid:return 0
    return definitions(s)[pid].get("approval_cost",0)+int(red_tape(s,u))
def legal(s,u,a):
    e=a.get("process_effect",{})
    if not e:return True
    if not enabled(s):return False
    pid=e.get("submit")
    if pid:
        cfg=current(s)
        if u.get("summon") or pid not in definitions(s):return False
        active=pending(s,u["side"])
        if len(active)>=cfg.get("max_active_per_team",3) or sum(p["owner"]==u["id"] for p in active)>=cfg.get("max_active_per_owner",1) or row(s,u["side"])["submitted"]>=cfg.get("max_total_per_team",12):return False
        need_approval=proc_cost(s,u,a)+a.get("resource_costs",{}).get(cfg["approval_resource"],0)
        if approval(s,u)<need_approval:return False
    return True
def spend(s,u,a,log):
    if a.get("process_effect",{}).get("submit"):
        n=proc_cost(s,u,a)
        if n:_resource(s,u,current(s)["approval_resource"],-n,log)
def target_dead(s,a):
    pid=a.get("process_effect",{}).get("submit")
    return bool(enabled(s) and pid in definitions(s) and any(e["op"]=="revive" for e in definitions(s)[pid]["effects"]))

def submit(s,u,a,targets,log):
    cfg=current(s);kind=a["process_effect"]["submit"];d=definitions(s)[kind];q=s["processes"]
    # Tick budget: no later than eight base rounds, three imposed delay
    # rounds and two final-signature grace rounds.
    delay=min(d.get("max_delay",1),effective_tier(s,u).get("delay_penalty",0)+int(red_tape(s,u)))
    total=sum(x["rounds"] for x in d["stages"])
    p={"id":"p"+str(q["next_id"]),"type":kind,"name":d["name"],"side":u["side"],"owner":u["id"],"targets":[x["id"] for x in targets],
       "state":"processing","stage":0,"stage_name":d["stages"][0]["name"],"remaining":d["stages"][0]["rounds"]+delay,
       "deadline":s["round"]+total+d.get("max_delay",1)+2,"submitted_round":s["round"],
       "delay":delay,"expedited":0,"signatures":0,"appealed":False,"final_round":None}
    q["next_id"]+=1;q["queue"].append(p);row(s,u["side"])["submitted"]+=1
    _event(s,log,"process_submitted",u["id"],name=d["name"],application=p["id"],stage=p["stage_name"],deadline=p["deadline"])
    return p

def terminal(s,p,state,log=None,reason=None):
    if p["state"] not in ACTIVE:return
    p["state"]=state;p["remaining"]=0;p["final_round"]=s["round"];p["reason"]=reason
    row(s,p["side"])[state]+=1
    if log:_event(s,log,"process_"+state,p["owner"],name=p["name"],application=p["id"],reason=reason)
def finish(s):
    # All unfinished forms have a terminal state in the final snapshot.
    for p in pending(s):terminal(s,p,"cancelled",reason="encounter_ended")
def jurisdiction(s,u,e,p):
    d=definitions(s)[p["type"]];known=set(u.get("jurisdictions",[]))
    return d["jurisdiction"] in known or (e.get("jurisdiction")==d["jurisdiction"] and e.get("jurisdiction") in known)

def can_expedite(s,p):
    return p["state"]=="processing" and p["expedited"]<2 and (p["remaining"]>1 or p["stage"]+1<len(definitions(s)[p["type"]]["stages"]))

def expedite(s,u,p,e,log):
    if not p or not can_expedite(s,p):return False
    budget=min(2-p["expedited"],e.get("expedite",1)+int(jurisdiction(s,u,e,p)))
    d=definitions(s)[p["type"]];n=0
    # Expedite may finish an intermediate (even one-round) stage early.
    # Final execution always waits for the next natural round checkpoint,
    # never occurs recursively inside the accelerating action.
    while budget>0 and can_expedite(s,p):
        if p["remaining"]>1:
            step=min(budget,p["remaining"]-1);p["remaining"]-=step
        else:
            step=1;p["stage"]+=1;t=d["stages"][p["stage"]];p.update(stage_name=t["name"],remaining=t["rounds"])
            _event(s,log,"process_stage",u["id"],p["owner"],application=p["id"],name=p["name"],stage=t["name"],reason="expedited")
        n+=step;budget-=step;p["expedited"]+=step
    if n:_event(s,log,"process_expedited",u["id"],p["owner"],application=p["id"],name=p["name"],amount=n)
    return bool(n)
def delay(s,u,p,amount,log):
    if not p or p["state"]!="processing":return False
    d=definitions(s)[p["type"]];n=min(amount,d.get("max_delay",1)-p["delay"],max(0,p["deadline"]-s["round"]-p["remaining"]-1))
    if n<=0:return False
    p["remaining"]+=n;p["delay"]+=n
    _event(s,log,"process_delayed",u["id"],p["owner"],application=p["id"],name=p["name"],amount=n);return True
def sign(s,u,p,amount,log):
    if not p:return False
    need_=definitions(s)[p["type"]].get("signatures",0)
    n=min(amount,max(0,need_-p["signatures"]))
    if not n:return False
    p["signatures"]+=n;_event(s,log,"process_signature",u["id"],p["owner"],application=p["id"],name=p["name"],amount=n);return True

def appeal(s,u,target,e,log):
    side=u["side"];p=select(s,other(side),target,lambda p:not p["appealed"])
    # A specific application can be appealed only once. If no eligible
    # application exists, a single local negative status can be reviewed
    # once per actor per encounter, never an infinite appeal loop.
    if p:
        p["appealed"]=True;delay(s,u,p,1,log);row(s,side)["appeals"]+=1
        _event(s,log,"process_appeal",u["id"],p["owner"],application=p["id"],name=p["name"])
        if jurisdiction(s,u,e,p):change_workload(s,u,-5,log)
    elif not u.get("process_local_appeal"):
        ally=target if target and target["side"]==side else u
        neg=next((x for x in ally["effects"] if s["statuses"].get(x["id"],{}).get("kind")=="negative"),None)
        if neg:
            ally["effects"].remove(neg);u["process_local_appeal"]=True;row(s,side)["appeals"]+=1
            _event(s,log,"process_appeal",u["id"],ally["id"],name=neg["id"])
            _resource(s,u,current(s)["approval_resource"],1,log)

def audit(s,u,target,log):
    if not target or target["side"]==u["side"]:target=next((x for x in s["units"] if x["side"]!=u["side"] and x["hp"]>0 and not x.get("summon")),None)
    if not target or target["hp"]<=0 or target.get("process_audited_round",0)>=s["round"]:return
    target["process_audited_round"]=s["round"]+1
    pos=next((x for x in target["effects"] if s["statuses"].get(x["id"],{}).get("kind")=="positive"),None)
    if pos:target["effects"].remove(pos);_event(s,log,"dispel",u["id"],target["id"],status=pos["id"])
    _resource(s,target,current(s)["approval_resource"],-min(2,approval(s,target)),log)
    p=select(s,target["side"],target,lambda x:not x.get("audited"))
    if p:p["audited"]=True;delay(s,u,p,1,log)
    row(s,u["side"])["audits"]=min(100,row(s,u["side"])["audits"]+1)
    _event(s,log,"process_audit",u["id"],target["id"],name="Audit reviewed",application=p["id"] if p else None)

def apply(s,u,a,targets,log):
    if not enabled(s) or u["hp"]<=0:return
    e=a.get("process_effect")
    if not e:return
    id=u["side"];target=targets[0] if targets else u
    if e.get("workload_delta"):change_workload(s,u,e["workload_delta"],log)
    if e.get("target_workload_delta"):
        seen=set()
        for t in targets:
            if t["hp"]>0:change_workload(s,t,e["target_workload_delta"],log,team=t["side"] not in seen);seen.add(t["side"])
    if e.get("karma_delta"):change_karma(s,u,e["karma_delta"],log)
    for t in targets:
        if t["hp"]<=0:continue
        if e.get("target_karma_delta"):change_karma(s,t,e["target_karma_delta"],log)
    if e.get("karma_transfer"):transfer_karma(s,u,target,e["karma_transfer"],log)
    if e.get("karma_balance"):
        value=karma(s,u);change_karma(s,u,-int(clamp(value,-2,2)),log)
    if e.get("approval_delta"):_resource(s,u,current(s)["approval_resource"],e["approval_delta"],log)
    if e.get("submit"):submit(s,u,a,targets,log)
    if e.get("expedite"):expedite(s,u,select(s,id,target,lambda p:can_expedite(s,p)),e,log)
    if e.get("sign"):sign(s,u,select(s,id,target,lambda p:p["signatures"]<definitions(s)[p["type"]].get("signatures",0)),e["sign"],log)
    if e.get("delay"):delay(s,u,select(s,other(id),target,lambda p:p["delay"]<definitions(s)[p["type"]].get("max_delay",1)),e["delay"],log)
    if e.get("appeal"):appeal(s,u,target,e,log)
    if e.get("audit"):audit(s,u,target,log)

def execute(s,p,log):
    from . import combat
    d=definitions(s)[p["type"]];u=combat.get(s,p["owner"])
    if not u:return terminal(s,p,"cancelled",log,"owner_unavailable")
    ts=[combat.get(s,id) for id in p["targets"]]
    revive=any(e["op"]=="revive" for e in d["effects"])
    ts=[x for x in ts if x and (x["hp"]>0 or revive and combat.can_revive(s,x))]
    if not ts:return terminal(s,p,"cancelled",log,"no_eligible_target")
    # Terminal before effects: no secondary processing can reenter this
    # application, even if a damage hook advances a boss phase.
    terminal(s,p,"executed",log)
    from . import operations
    for e in d["effects"]:
        seen=set()
        for t in ts:
            k=e["op"]
            if operations.negotiation(s) and k not in ("resource","workload","karma"):continue
            if k=="revive" and t["hp"]<=0 and combat.can_revive(s,t):
                if s.get("combat_rules",{}).get("revive_cap") is not None:t["revive_count"]=t.get("revive_count",0)+1
                t["hp"]=max(1,round(t["max_hp"]*e["power"]));t["effects"]=[];combat.metrics.bump(u,"revives");combat.metrics.bump(u,"revive_hp",t["hp"])
                _event(s,log,"revive",u["id"],t["id"],amount=t["hp"])
            if t["hp"]<=0:continue
            if k=="damage":combat.damage_raw(s,u,t,combat.estimate(s,u,t,e,1,include_extended=False),e["type"])
            elif k=="heal":combat.heal_raw(s,u,t,t["max_hp"]*e["power"])
            elif k=="shield":
                old=t["shield"];t["shield"]=min(t["max_hp"],old+round(t["max_hp"]*e["power"]))
                if t["shield"]>old:combat.metrics.sync_shield(t,u);_event(s,log,"shield",u["id"],t["id"],amount=t["shield"]-old)
            elif k=="status":combat.apply_status(s,u,t,e)
            elif k=="resource":_resource(s,t,e["resource"],e["power"],log)
            elif k in ("cleanse","dispel"):
                kind="negative" if k=="cleanse" else "positive";removed=0
                for status in list(t["effects"]):
                    if removed>=e["power"]:break
                    if s["statuses"].get(status["id"],{}).get("kind")==kind:
                        t["effects"].remove(status);removed+=1;_event(s,log,k,u["id"],t["id"],status=status["id"])
            elif k=="workload":change_workload(s,t,e["power"],log,team=t["side"] not in seen);seen.add(t["side"])
            elif k=="karma":change_karma(s,t,e["power"],log)

def round_start(s,log):
    if not enabled(s):return
    q=s["processes"]
    if s["round"]<=q["last_round"]:return
    q["last_round"]=s["round"]
    cfg=current(s);delta=cfg.get("round_workload_delta",0)
    if delta:
        seen=set()
        for u in s["units"]:
            if u["hp"]>0 and not u.get("summon"):change_workload(s,u,delta,log,team=u["side"] not in seen);seen.add(u["side"])
    # Each active application receives precisely one tick per natural round.
    # No operation re-enters this checkpoint; completion is terminal.
    for p in sorted(pending(s),key=lambda x:(-definitions(s)[x["type"]].get("priority",0),x["deadline"],x["id"])):
        d=definitions(s)[p["type"]];u=next((x for x in s["units"] if x["id"]==p["owner"]),None)
        if not u or (u["hp"]<=0 and d.get("owner_down","cancel")=="cancel"):
            terminal(s,p,"cancelled",log,"owner_incapacitated");continue
        if p["state"]=="processing":
            p["remaining"]=max(0,p["remaining"]-1)
            if p["remaining"]==0 and p["stage"]+1<len(d["stages"]):
                p["stage"]+=1;t=d["stages"][p["stage"]];p.update(stage_name=t["name"],remaining=t["rounds"])
                _event(s,log,"process_stage",p["owner"],application=p["id"],name=p["name"],stage=t["name"])
            elif p["remaining"]==0:
                if p["signatures"]>=d.get("signatures",0):execute(s,p,log);continue
                p["state"]="pending_signature";p["stage_name"]="Pending Signature"
                _event(s,log,"process_pending_signature",p["owner"],application=p["id"],name=p["name"])
        elif p["state"]=="pending_signature" and p["signatures"]>=d.get("signatures",0):
            execute(s,p,log);continue
        if p["state"] in ACTIVE and s["round"]>=p["deadline"]:terminal(s,p,"rejected",log,"application_deadline")

def _action(id,name,description,target="self",ap=1,cooldown=0,**e):
    return {"id":"process_"+id,"name":name,"description":description,"category":"buff","target":target,
            "ap":ap,"cooldown":cooldown,"accuracy":1,"critical":False,
            "effects":[{"op":"ap","power":0}],"process_effect":e}
GENERIC=[
    _action("file","File basic application","Submit the predefined basic form.",ap=2),
    _action("reduce_workload","Process paperwork","Reduce the abstract workload by 12%.",workload_delta=-12),
    _action("approval","Request a routine approval","Gain one Approval.",approval_delta=1),
    _action("expedite","Expedite application","Reduce a pending application by one round.",expedite=1),
    _action("sign","Sign application","Supply a missing signature.",sign=1),
    _action("appeal","Review appeal","Review one eligible opposing application or a negative status.","enemy",2,1,appeal=True),
    _action("audit","Perform audit","Review one eligible opposing benefit.","enemy",2,1,audit=True),
    _action("balance_karma","Balance karma","Move signed Karma toward zero.",karma_balance=True),
]
def action_defs(s,u,negotiation=False):
    if not enabled(s) or u.get("summon"):return []
    cfg=current(s);id=u["side"];out=[]
    for base in s["processes"]["generic_actions"]:
        k=base["id"];a=copy.deepcopy(base)
        if k=="process_file":
            app=cfg.get("negotiation_application") if negotiation else cfg.get("basic_application",cfg.get("negotiation_application"))
            if not app:continue
            a["process_effect"]={"submit":app}
        elif k=="process_reduce_workload" and max(workload(s,u),team_workload(s,id))<=0:continue
        elif k=="process_approval":
            p=u.get("resources",{}).get(cfg["approval_resource"])
            if not p or p["current"]>=p["max"]:continue
        elif k=="process_expedite" and not select(s,id,condition=lambda p:can_expedite(s,p)):continue
        elif k=="process_sign" and not select(s,id,condition=lambda p:p["signatures"]<definitions(s)[p["type"]].get("signatures",0)):continue
        elif k=="process_appeal" and not(select(s,other(id),condition=lambda p:not p["appealed"]) or (not u.get("process_local_appeal") and any(s["statuses"].get(e["id"],{}).get("kind")=="negative" for e in u["effects"]))):continue
        elif k=="process_balance_karma" and not karma(s,u):continue
        if negotiation:
            # One existing negotiation turn, not an extra action; no HP
            # effects or actual combat targets. Select opposing process or
            # representative deterministically when needed.
            a.update(id="negotiation_"+k,ap=0,cooldown=0,target="self",effects=[],negotiation_points=1,operation_effect={})
        if legal(s,u,a):out.append(a)
    return out

def ai_score(s,u,a,scale,target=None):
    if not enabled(s):return 0
    e=a.get("process_effect",{});id=u["side"];own=row(s,id);p=select(s,id)
    if not e and not s.get("operation",{}).get("objectives"):return 0
    score=0.
    # Situational utility outside fixed paperwork objectives. Never worth
    # endlessly filing a negligible process instead of resolving a fight.
    workload_=max(workload(s,u),team_workload(s,id))
    if e.get("workload_delta",0)<0 and workload_>=70:score+=scale*.50
    if e.get("submit") and not a["id"].startswith("process_file") and not a["id"].startswith("negotiation_"):
        d=definitions(s)[e["submit"]]
        score+=scale*.22 if any(x["op"] in ("damage","heal","shield","revive") for x in d["effects"]) else scale*.10
    if p and (e.get("sign") and p["signatures"]<definitions(s)[p["type"]].get("signatures",0) or e.get("expedite") and can_expedite(s,p)):
        score+=scale*.20
    if id!="A":return score
    for o in s.get("operation",{}).get("objectives",[]):
        if o.get("complete"):continue
        k=o["kind"];gain=0
        if k=="applications_executed":
            # Never keep submitting after enough pending forms exist.
            if e.get("submit") and own["executed"]+len(pending(s,id))<o["target"]:gain=2
            elif e.get("sign") and select(s,id,condition=lambda p:p["signatures"]<definitions(s)[p["type"]].get("signatures",0)):gain=1.5
            elif e.get("expedite") and select(s,id,condition=lambda p:can_expedite(s,p)):gain=1
            elif e.get("approval_delta",0)>0 and approval(s,u)<3:gain=1
        elif k=="workload_at_most" and team_workload(s,id)>o["target"]:gain=max(0,-e.get("workload_delta",0)/8)
        elif k=="approvals_at_least":
            gain=max(0,e.get("approval_delta",0)+sum(x.get("power",0) for x in a.get("effects",[]) if x.get("op")=="resource" and x.get("resource")==current(s)["approval_resource"]))
        elif k=="appeals_resolved" and e.get("appeal"):gain=2 if select(s,other(id),condition=lambda p:not p["appealed"]) else 0
        elif k=="audits_completed" and e.get("audit") and (target is None or target.get("process_audited_round",0)<s["round"]):gain=2
        elif k=="karma_balanced" and abs(team_karma(s,id))>o["target"]:
            gain=1.5 if e.get("karma_balance") else max(0,-e.get("karma_delta",0)*(1 if team_karma(s,id)>0 else -1))*.5
        if gain>0:score+=scale*min(2.2,.65*gain)
    return score

def objective_value(s,o):
    if not enabled(s):return 0,False
    p=row(s,"A");k=o["kind"];goal=o["target"];rounds=s.get("operation",{}).get("completed_rounds",0)
    if k=="applications_executed":value=p["executed"]
    elif k=="appeals_resolved":value=p["appeals"]
    elif k=="audits_completed":value=p["audits"]
    elif k=="approvals_at_least":value=team_approval(s,"A")
    elif k=="workload_at_most":
        value=team_workload(s,"A");return value,value<=goal and rounds>=o["rounds"]
    elif k=="karma_balanced":
        value=abs(team_karma(s,"A"));return value,value<=goal and rounds>=o["rounds"]
    else:return 0,False
    return value,value>=goal

def public(s):
    if not enabled(s):return None
    q=s["processes"];cfg=current(s)
    v={k:copy.deepcopy(q[k]) for k in ("version","queue","history")}
    v["max_active_per_team"]=cfg.get("max_active_per_team",3);v["max_total_per_team"]=cfg.get("max_total_per_team",12);v["karma_max"]=cfg.get("karma_max",10)
    v["catalog"]=[{k:copy.deepcopy(d[k]) for k in ("id","name","description","jurisdiction","stages","approval_cost","signatures","max_delay","effects") if k in d} for d in q["definitions"].values()]
    v["workload_resource"]=cfg["workload_resource"];v["karma_resource"]=cfg["karma_resource"];v["approval_resource"]=cfg["approval_resource"]
    v["sides"]={}
    for id in SIDES:
        r=copy.deepcopy(row(s,id));r["workload"]=team_workload(s,id);r["karma"]=team_karma(s,id);r["approval"]=team_approval(s,id)
        t=tier(s,r["workload"]);n=next((x for x in cfg["workload_thresholds"] if x["at"]>r["workload"]),None)
        r["tier"]=t;r["next_tier"]=n;r["active"]=len(pending(s,id));v["sides"][id]=r
    for p in v["queue"]:
        d=definitions(s)[p["type"]];p.update(jurisdiction=d["jurisdiction"],stage_count=len(d["stages"]),required_signatures=d.get("signatures",0),max_delay=d.get("max_delay",1))
    return v
def public_unit(s,u,view):
    view["workload"]=workload(s,u);view["karma"]=karma(s,u);view["approval"]=approval(s,u)

def on_down(s,u):
    if not enabled(s):return
    from .combat_resources import active_statuses
    if any(s["statuses"].get(e["id"],{}).get("prevents_revive") for e in active_statuses(s,u)):
        # Dead units do not take turns; never let a duration-based effect
        # become permanent on them. Finite next-round prohibition only.
        u["process_revive_block_until"]=s["round"]+1
