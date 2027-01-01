"""Optional, abstract, server-defined information and objective mechanics.

Only fictional RPG numbers and action IDs are processed. No procedural
real-life intelligence operations, executable data, or model-authored rules.
Everything needed to replay is included in the battle snapshot.
"""
from __future__ import annotations
import copy,math,re,time

ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
OBJECTIVES={"intel_at_least","influence_at_least","exposure_at_most","survive","protect","secure_item","solve_technical","link_information","neutralize_effects","leader_defeated","assessment","convince","reveal_information","precision_control","rating_at_least"}
PROGRESS={"item","technical","links","neutralize","control","reveal"}
REVEALS={"resistances","intent","passives"}
MODS={"defense","accuracy","evasion","status_resistance"}
EFIELDS={"team_intel_delta","team_influence_delta","exposure_delta","team_intel_cost","team_influence_cost","reveal","objective_progress","negotiation_power","retarget","switch_cover"}
SIDES=("A","B")
MISSION_TYPES={"general","social","negotiation","information","reconnaissance","technical","travel","protection","combat"}

def need(ok,msg):
    if not ok:raise ValueError("Operation: "+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def number(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
def string(x,max_len=400):return isinstance(x,str) and 0<len(x)<=max_len
def clamp(n,lo=0,hi=100):return max(lo,min(hi,n))
def other(side):return "B" if side=="A" else "A"

def config(data=None):
    if data is not None:return data.get("combat_rules",{}).get("operations",{})
    from .content import read
    return read("combat_rules",{}).get("operations",{})

def validate_setup(setup,team_size=5,config=None,enemy_size=5,round_limit=None,process_config=None,debate_config=None,team_support_config=None):
    from . import processes as proc,debate,team_support
    cfg=config if config is not None else globals()["config"]()
    need(isinstance(setup,dict) and set(setup)<={"objectives","logic","allow_defeat","negotiation","initial","mission_type"},"unknown encounter setup")
    need(bool(cfg) or not setup,"operations disabled")
    need(setup.get("logic","any") in ("any","all") and type(setup.get("allow_defeat",True)) is bool and type(setup.get("negotiation",False)) is bool,"invalid objective conditions")
    if setup.get("negotiation"):need(cfg.get("negotiation",{}).get("enabled") is True,"negotiation unavailable")
    need(setup.get("mission_type","general") in MISSION_TYPES,"unknown mission type")
    initial_config=setup.get("initial",{})
    need(isinstance(initial_config,dict) and set(initial_config)<=set(SIDES) and all(isinstance(v,dict) for v in initial_config.values()),"invalid initial side pools")
    objs=setup.get("objectives",[])
    need(isinstance(objs,list) and len(objs)<=8 and all(isinstance(x,dict) for x in objs),"invalid objective list")
    seen=set()
    for o in objs:
        need(set(o)<={"id","name","kind","target","rounds","index","limit"},"unknown objective field")
        oid=o.get("id");kind=o.get("kind")
        need(isinstance(oid,str) and ID.fullmatch(oid) and oid not in seen and string(o.get("name"),120) and kind in OBJECTIVES|proc.KINDS|debate.KINDS|team_support.KINDS,"invalid objective");seen.add(oid)
        goal=o.get("target")
        if kind in proc.KINDS:
            pc=process_config if process_config is not None else proc.config()
            need(bool(pc),"process objective requires enabled processes")
            if kind=="workload_at_most":need(integer(goal,0,100) and integer(o.get("rounds"),1,30),"workload objective needs completed rounds")
            elif kind=="karma_balanced":need(integer(goal,0,pc.get("karma_max",10)) and integer(o.get("rounds"),1,30),"karma objective needs completed rounds")
            elif kind=="applications_executed":need(integer(goal,1,pc.get("max_total_per_team",12)) and bool(pc.get("basic_application") or pc.get("negotiation_application")),"applications objective needs reachable basic form")
            elif kind in ("appeals_resolved","audits_completed"):need(integer(goal,1,8),"invalid review objective")
            else:need(integer(goal,1,20),"invalid approval objective")
            if setup.get("negotiation") and kind=="applications_executed":need(bool(pc.get("negotiation_application")),"negotiation application missing")
        elif kind in debate.KINDS:
            dc=debate_config if debate_config is not None else debate.config()
            need(bool(dc) and not setup.get("negotiation"),"debate goal requires enabled tactical debate")
            cap=dc.get("shared_max",20) if kind=="shared_understanding" else dc.get("audience_max",20) if kind=="audience_at_least" else 8 if kind in ("arguments_completed","fallacies_identified","corrections_made") else 30 if kind=="position_held" else 20
            need(integer(goal,1,cap),"invalid debate objective")
            if kind=="position_held" and round_limit is not None:need(goal<=round_limit,"position objective beyond limit")
            if kind=="arguments_completed" and round_limit is not None:need(goal*3<=round_limit*team_size,"not enough turns for arguments")
        elif kind in team_support.KINDS:
            tc=team_support_config if team_support_config is not None else team_support.config()
            need(bool(tc),"team support objective requires enabled rules")
            cap=100 if kind=="morale_at_least" else tc.get("supplies_max",20) if kind=="supplies_at_least" else tc.get("coordination_max",20) if kind=="coordination_at_least" else 8
            need(integer(goal,1,cap),"support objective outside cap")
            if kind not in ("morale_at_least","supplies_at_least","coordination_at_least") and round_limit is not None:need(goal<=round_limit,"milestone objective beyond round limit")
        elif kind=="rating_at_least":need(cfg.get("rating_resource") and not setup.get("negotiation") and integer(goal,1,100),"rating objective requires configured tactical rating")
        elif kind=="exposure_at_most":need(integer(goal,0,100) and integer(o.get("rounds"),1,30),"exposure objective needs completed rounds")
        elif kind in ("survive","protect","assessment"):need(integer(goal,1,30),"invalid round objective")
        else:need(integer(goal,1,20),"invalid objective target")
        if kind in ("intel_at_least","influence_at_least"):need(goal<=cfg.get("team_"+("intel" if kind=="intel_at_least" else "influence")+"_max",20),"pool objective exceeds capacity")
        if kind=="convince" and not setup.get("negotiation"):need(goal<=cfg.get("team_influence_max",20),"influence objective exceeds capacity")
        if "rounds" in o:need(integer(o["rounds"],1,30),"invalid objective rounds")
        if "index" in o:need(integer(o["index"],0,(team_size if kind=="protect" else enemy_size)-1),"invalid objective participant")
        if kind=="protect":need(integer(o.get("index"),0,team_size-1),"protected ally missing")
        if kind=="leader_defeated":need(goal==1,"leader objective target must be one")
        if kind=="reveal_information":need(goal<=3*enemy_size,"reveal target exceeds known opponent fields")
        if "limit" in o:need(integer(o["limit"],0,100),"invalid exposure limit")
        if kind in ("survive","protect","assessment") and "rounds" in o:need(o["rounds"]==goal,"inconsistent round objective")
        if setup.get("negotiation"):need(kind not in ("leader_defeated","neutralize_effects","precision_control","reveal_information"),"negotiation cannot require combat damage, effects or enemy reveals")
        # A mission must not demand a round later than its authored cap.
        max_rounds=round_limit
        if setup.get("negotiation"):
            max_rounds=min(round_limit or 100,cfg["negotiation"].get("round_limit",10))
            need(max_rounds>=2,"negotiated objective requires at least two completed rounds")
            # Negotiation gets only one representative action per side per
            # round. Concessions are once per individual; other progress
            # actions add at most one point. No impossible mandatory goal.
            if kind=="secure_item":need(goal<=min(max_rounds,team_size),"concession objective exceeds available representatives")
            if kind in ("solve_technical","link_information"):need(goal<=max_rounds,"negotiation progress exceeds round limit")
            if kind in team_support.KINDS and kind not in ("morale_at_least","supplies_at_least","coordination_at_least"):need(goal<=max_rounds,"not enough service rounds")
            if kind=="applications_executed":need(goal<max_rounds,"not enough negotiation rounds for submissions")
            if kind in ("appeals_resolved","audits_completed"):need(goal<=max_rounds,"review target exceeds negotiation rounds")
            if kind in ("intel_at_least","influence_at_least"):
                key="intel" if kind=="intel_at_least" else "influence"
                initial_value=initial_config.get("A",{}).get(key,cfg.get("team_"+key+"_start",0))
                need(integer(initial_value,0,cfg.get("team_"+key+"_max",20)),"invalid initial pool")
                need(goal<=min(cfg.get("team_"+key+"_max",20),initial_value+3+2*max_rounds),"negotiation pool objective exceeds possible gains")
        if max_rounds is not None:
            duration=o.get("rounds",goal if kind in ("survive","protect","assessment") else 0)
            need(duration<=max_rounds,"objective beyond round limit")
    need(bool(objs) or setup.get("allow_defeat",True) or setup.get("negotiation"),"mandatory victory has no objectives")
    initial=setup.get("initial",{})
    need(isinstance(initial,dict) and set(initial)<=set(SIDES),"invalid initial side pools")
    for v in initial.values():
        need(isinstance(v,dict) and set(v)<={"intel","influence","exposure"},"invalid initial pool")
        for key in ("intel","influence","exposure"):
            if key in v:need(integer(v[key],0,100 if key=="exposure" else cfg.get("team_"+key+"_max",20)),"initial pool out of bounds")
    return copy.deepcopy(setup)

def validate(data):
    cfg=config(data)
    if not cfg:
        need(not any("operation_effect" in a for a in data.get("abilities",[])),"ability effect requires enabled operations")
        return
    need(isinstance(cfg,dict) and set(cfg)<={"intel_resource","influence_resource","team_intel_max","team_intel_start","team_influence_max","team_influence_start","exposure_start","exposure_thresholds","negotiation","offensive_exposure","rating_resource","opt_in"},"unknown configuration")
    resources={r["id"] for r in data.get("combat_resources",{}).get("definitions",[])}
    need(cfg.get("intel_resource") in resources and cfg.get("influence_resource") in resources and cfg["intel_resource"]!=cfg["influence_resource"],"invalid individual resource IDs")
    need(type(cfg.get("opt_in",False)) is bool,"invalid optional operations activation")
    if "rating_resource" in cfg:need(cfg["rating_resource"] in resources and data.get("combat_rules",{}).get("encounter",{}).get("audience",{}).get("resource")==cfg["rating_resource"],"rating objective needs matching encounter audience")
    for key in ("intel","influence"):
        cap=cfg.get("team_"+key+"_max",20);need(integer(cap,0,20) and integer(cfg.get("team_"+key+"_start",0),0,cap),"invalid pooled limits")
    need(integer(cfg.get("exposure_start",0),0,100) and integer(cfg.get("offensive_exposure",1),0,3),"invalid exposure")
    tiers=cfg.get("exposure_thresholds")
    need(isinstance(tiers,list) and 2<=len(tiers)<=6 and all(isinstance(x,dict) for x in tiers),"invalid exposure tiers")
    at=-1;seen=set()
    for t in tiers:
        tid=t.get("id");need(set(t)<={"id","name","at","description","mods","opponent_intel","reinforcement_shield"} and isinstance(tid,str) and ID.fullmatch(tid) and tid not in seen and string(t.get("name"),100) and string(t.get("description"),600),"invalid exposure tier")
        need(integer(t.get("at"),at+1,100),"unsorted exposure tiers");at=t["at"];seen.add(tid)
        m=t.get("mods",{});need(isinstance(m,dict) and set(m)<=MODS and all(number(v,-.12,0) for v in m.values()),"excessive exposure penalty")
        need(integer(t.get("opponent_intel",0),0,3) and number(t.get("reinforcement_shield",0),0,.12),"invalid exposure consequence")
    need(tiers[0]["at"]==0,"exposure tiers need zero baseline")
    n=cfg.get("negotiation",{})
    need(isinstance(n,dict) and set(n)<={"enabled","round_limit","goal"} and type(n.get("enabled",False)) is bool,"invalid negotiation")
    if n.get("enabled"):need(integer(n.get("round_limit",10),6,12) and integer(n.get("goal",14),8,20),"invalid negotiation cap")
    for a in data.get("abilities",[]):
        if "operation_effect" not in a:continue
        e=a["operation_effect"]
        need(isinstance(e,dict) and bool(e) and set(e)<=EFIELDS and a.get("category")!="passive",a["id"]+" invalid operation effect")
        need(a.get("ap",0)>0 or bool(a.get("resource_costs")) or e.get("team_intel_cost",0)>0 or e.get("team_influence_cost",0)>0,a["id"]+" operation ability needs cost")
        for k in ("team_intel_delta","team_influence_delta"):
            if k in e:need(integer(e[k],-5,5),a["id"]+" invalid pooled delta")
        if "exposure_delta" in e:need(integer(e["exposure_delta"],-15,15),a["id"]+" invalid exposure delta")
        for key in ("intel","influence"):
            k="team_"+key+"_cost"
            if k in e:need(integer(e[k],1,min(8,cfg.get("team_"+key+"_max",20))),a["id"]+" invalid pooled cost")
        if "reveal" in e:
            need(e["reveal"] in REVEALS and (e.get("team_intel_cost",0)>0 or a.get("resource_costs",{}).get(cfg["intel_resource"],0)>0),a["id"]+" reveal requires actual intel")
        if "objective_progress" in e:
            p=e["objective_progress"];need(isinstance(p,dict) and set(p)<={"item","technical","links"} and all(integer(v,1,3) for v in p.values()),a["id"]+" invalid objective progress")
        if "negotiation_power" in e:need(integer(e["negotiation_power"],1,3),a["id"]+" invalid negotiation power")
        for k in ("retarget","switch_cover"):
            if k in e:need(type(e[k]) is bool,a["id"]+" invalid operation flag")
        need(not a.get("copyable"),a["id"]+" operation abilities cannot be copied")
    for ch in data.get("campaign",[]):
        for m in ch.get("missions",[]):
            q=m.get("conditions",{}).get("operations")
            if q is not None:
                need("initial" not in q,"campaign initial overrides disallowed")
                validate_setup(q,m.get("conditions",{}).get("max_team",5),cfg,m.get("size",5),m.get("round_limit",45),data.get("combat_rules",{}).get("processes",{}),data.get("combat_rules",{}).get("debate",{}),data.get("combat_rules",{}).get("team_support",{}))
                need(not(q.get("negotiation") and (m.get("duel") or m.get("conditions",{}).get("waves",1)>1 or m.get("boss"))),"negotiation cannot be combined with legacy tactical duel/boss/waves")

def enabled(s):return bool(s.get("operation"))
def negotiation(s):return bool(s.get("operation",{}).get("negotiation"))
def side(s,id):return s["operation"]["sides"][id]
def _event(s,log,kind,actor=None,target=None,**kw):
    log(s,kind,actor,target,**kw)
def _tier(cfg,n):return max((t for t in cfg["exposure_thresholds"] if t["at"]<=n),key=lambda t:t["at"])
def _progress(s,id,k,v):
    p=side(s,id)["progress"];p[k]=min(100,max(0,p.get(k,0)+v))

def change(s,id,key,delta,log,actor=None):
    r=side(s,id);cap=100 if key=="exposure" else s["operation"]["config"].get("team_"+key+"_max",20)
    old=r[key];r[key]=clamp(old+delta,0,cap)
    if old!=r[key]:_event(s,log,"operation_resource",actor,side=id,pool=key,value=r[key],delta=r[key]-old)
    if key=="exposure":_exposure(s,id,log)
    return r[key]-old

def _exposure(s,id,log):
    cfg=s["operation"]["config"];r=side(s,id);t=_tier(cfg,r["exposure"])
    if r.get("tier")!=t["id"]:
        r["tier"]=t["id"];_event(s,log,"exposure_tier",side=id,name=t["name"],description=t["description"],exposure=r["exposure"])
    # Only first crossing matters: oscillation cannot repeatedly grant intelligence or shields.
    for tier in cfg["exposure_thresholds"]:
        if tier["at"]>r["exposure"] or tier["id"] in r["seen_tiers"]:continue
        r["seen_tiers"].append(tier["id"])
        if tier.get("opponent_intel"):change(s,other(id),"intel",tier["opponent_intel"],log)
        if tier.get("reinforcement_shield") and not negotiation(s):
            for u in s["units"]:
                if u["side"]==other(id) and u["hp"]>0:
                    old=u["shield"];u["shield"]=min(u["max_hp"],old+round(u["max_hp"]*tier["reinforcement_shield"]))
                    if u["shield"]>old:_event(s,log,"shield",None,u["id"],amount=u["shield"]-old)
            _event(s,log,"exposure_response",side=other(id),name=tier["name"])

def cover_init(unit,state,defs,compatible):
    from . import agent_identity
    options=agent_identity.legal_covers(state)
    current=agent_identity.cover_view(state)
    if not options or not current:return
    opts=[]
    for o in options:
        c={k:copy.deepcopy(o[k]) for k in ("id","name","mods","intel_bonus","influence_bonus","exposure_delta","mission_types","portrait") if k in o}
        c["abilities"]=[k for k in o.get("abilities",[]) if k in defs and defs[k].get("category")!="passive" and compatible(state,defs[k],allow_legacy=True)]
        opts.append(c)
    unit["operation_cover_options"]=opts;unit["operation_base_abilities"]=list(unit["abilities"])
    chosen=next((x for x in opts if x["id"]==current["id"]),None)
    if chosen:_set_cover(unit,chosen)
def _set_cover(u,c):
    u["cover_id"]=c["id"];u["cover_name"]=c["name"];u["cover_mods"]=copy.deepcopy(c.get("mods",{}))
    u["abilities"]=list(dict.fromkeys(u.get("operation_base_abilities",[])+c.get("abilities",[])))
    u["cover_portrait"]=c.get("portrait")
def _cover_matches(c,mission):return not c.get("mission_types") or "general" in c.get("mission_types",[]) or mission in c.get("mission_types",[])
def cover_abilities(u):return {k for c in u.get("operation_cover_options",[]) for k in c.get("abilities",[])}
def switch_cover(s,u,log):
    choices=[c for c in u.get("operation_cover_options",[]) if _cover_matches(c,s["operation"]["mission_type"])]
    if not choices or (len(choices)==1 and choices[0]["id"]==u.get("cover_id")):return
    i=next((i for i,c in enumerate(choices) if c["id"]==u.get("cover_id")),-1)
    if u.get("operation_cover_switches",0)>=3:return
    nxt=choices[(i+1)%len(choices)]
    _set_cover(u,nxt);u.pop("cover_mismatch",None);u["operation_cover_switches"]=u.get("operation_cover_switches",0)+1
    _event(s,log,"operation_cover",u["id"],name=nxt["name"])

def setup(s,cfg,raw,log):
    if not cfg:
        if raw:raise ValueError("Operation: this module has no optional operation rules")
        return
    raw=validate_setup(raw or {},len([u for u in s["units"] if u["side"]=="A"]),cfg,len([u for u in s["units"] if u["side"]=="B"]),s["round_limit"],(s.get("processes") or {}).get("config",{}),(s.get("debate") or {}).get("config",{}),(s.get("team_support") or {}).get("config",{}))
    op={"version":1,"config":copy.deepcopy(cfg),"sides":{},"objectives":[{**x,"progress":0,"complete":False} for x in raw.get("objectives",[])],
        "mission_type":raw.get("mission_type","negotiation" if raw.get("negotiation") else "combat"),"logic":raw.get("logic","any"),"allow_defeat":raw.get("allow_defeat",True),"completed_rounds":0,"actions_taken":0,"reason":None,"common_actions":copy.deepcopy(COMMON),"objective_actions":[[k,copy.deepcopy(a)] for k,a in OBJECTIVE_ACTIONS if k!="rating_at_least" or cfg.get("rating_resource")],"negotiation_actions":copy.deepcopy(NEGOTIATION)}
    s["operation"]=op
    if raw.get("negotiation"):
        s["round_limit"]=min(s["round_limit"],cfg["negotiation"].get("round_limit",10))
        op["negotiation"]={"scores":{"A":0,"B":0},"goal":cfg["negotiation"].get("goal",14)}
    for id in SIDES:
        units=[u for u in s["units"] if u["side"]==id]
        covers=[next((c for c in u.get("operation_cover_options",[]) if c["id"]==u.get("cover_id")),{}) for u in units]
        for u,c in zip(units,covers):
            if c and not _cover_matches(c,op["mission_type"]):
                u["cover_mods"]={};u["abilities"]=list(u.get("operation_base_abilities",[]))
                u["cover_mismatch"]=True
        active_covers=[c if _cover_matches(c,op["mission_type"]) else {"exposure_delta":2} for c in covers]
        initial=raw.get("initial",{}).get(id,{})
        intel=initial.get("intel",cfg.get("team_intel_start",0))+min(3,sum(c.get("intel_bonus",0) for c in active_covers))
        influence=initial.get("influence",cfg.get("team_influence_start",0))+min(3,sum(c.get("influence_bonus",0) for c in active_covers))
        exposure=initial.get("exposure",cfg.get("exposure_start",0))+clamp(sum(c.get("exposure_delta",0) for c in active_covers),-8,8)
        row={"intel":clamp(intel,0,cfg.get("team_intel_max",20)),"influence":clamp(influence,0,cfg.get("team_influence_max",20)),
             "exposure":clamp(exposure),"progress":{k:0 for k in PROGRESS},"tier":None,"seen_tiers":[],"revealed":{},"downed":[]}
        op["sides"][id]=row
        for u,c in zip(units,active_covers):u["exposure"]=clamp(cfg.get("exposure_start",0)+c.get("exposure_delta",0))
    for id in SIDES:_exposure(s,id,log)
    update_objectives(s,log,notify=False)

def mods(s,u):
    op=s.get("operation")
    if not op:return {}
    t=_tier(op["config"],max(u.get("exposure",0),side(s,u["side"])["exposure"]))
    result=dict(u.get("cover_mods",{}))
    for k,v in t.get("mods",{}).items():result[k]=result.get(k,0)+v
    return {k:clamp(v,-.16,.12) for k,v in result.items()}
def target_factor(s,u):return .85 if u.get("operation_misdirect_until",0)>=s["round"] else 1.

def legal(s,u,a):
    e=a.get("operation_effect",{})
    if not e:return True
    if not enabled(s):return False
    r=side(s,u["side"])
    if e.get("switch_cover") and (len(u.get("operation_cover_options",[]))<2 or u.get("operation_cover_switches",0)>=3):
        # If the action also has ordinary effects, it is still lawful; no
        # unlimited identity cycling or forced switching outside this battle.
        pass
    return r["intel"]>=e.get("team_intel_cost",0) and r["influence"]>=e.get("team_influence_cost",0)
def spend(s,u,a,log):
    e=a.get("operation_effect",{})
    if not e:return
    for key in ("intel","influence"):
        if e.get("team_"+key+"_cost"):change(s,u["side"],key,-e["team_"+key+"_cost"],log,u["id"])

def reveal(s,u,target,field,log):
    id=u["side"];r=side(s,id)
    if target is None or target.get("side")==id:
        target=next((x for x in s["units"] if x["side"]!=id and x["hp"]>0 and not x.get("summon")),None)
    if not target:return
    facts=r["revealed"].setdefault(target["id"],{})
    if field=="resistances":
        value={"damage":copy.deepcopy(target.get("resistances",{})),"status":copy.deepcopy(target.get("status_resistances",{}))}
    elif field=="passives":
        value=[{k:e[k] for k in ("op","stat","type","power") if k in e} for e in target.get("passive_effects",[])[:20]]
    else:
        boss=s.get("boss",{})
        if boss.get("boss_unit")==target["id"]:
            value={"announced":boss.get("telegraph"),"mechanic":boss.get("mechanic"),"countdown":boss.get("countdown")}
        else:
            # Legal prepared actions are already defined. Never claim the
            # AI's stochastic future selection is a guaranteed prediction.
            value={"prepared":[{"id":k,"name":s["abilities"][k]["name"]} for k in target.get("abilities",[]) if k in s["abilities"] and not target.get("cooldowns",{}).get(k,0)][:8]}
    if field not in facts:_progress(s,id,"reveal",1)
    facts[field]=value
    _event(s,log,"operation_reveal",u["id"],target["id"],field=field,name=field)

def apply(s,u,a,targets,log):
    if not enabled(s) or u["hp"]<=0:return
    e=a.get("operation_effect",{});id=u["side"]
    s["operation"]["actions_taken"]+=1
    for key in ("intel","influence"):
        if e.get("team_"+key+"_delta"):change(s,id,key,e["team_"+key+"_delta"],log,u["id"])
    delta=e.get("exposure_delta",0)
    if any(x.get("op")=="damage" for x in a.get("effects",[])):delta+=s["operation"]["config"].get("offensive_exposure",1)
    if delta:
        u["exposure"]=clamp(u.get("exposure",0)+delta);change(s,id,"exposure",delta,log,u["id"])
    for k,v in e.get("objective_progress",{}).items():_progress(s,id,k,v)
    if e.get("reveal"):reveal(s,u,next((x for x in targets if x["side"]!=id),None),e["reveal"],log)
    if e.get("retarget"):u["operation_misdirect_until"]=s["round"]+1
    if e.get("switch_cover"):switch_cover(s,u,log)

def observe(s,kind,actor,target,kw):
    if not enabled(s) or kind not in ("cleanse","dispel","status","down"):return
    u=next((x for x in s["units"] if x["id"]==actor),None)
    t=next((x for x in s["units"] if x["id"]==target),None)
    if kind in ("cleanse","dispel") and u:_progress(s,u["side"],"neutralize",1)
    if kind=="status" and u and t and u["side"]!=t["side"] and kw.get("status_kind")=="negative":_progress(s,u["side"],"control",1)
    if kind=="down" and t and t["id"] not in side(s,t["side"])["downed"]:side(s,t["side"])["downed"].append(t["id"])

def objective_value(s,o):
    op=s["operation"];r=side(s,"A");p=r["progress"];kind=o["kind"];goal=o["target"];rounds=op["completed_rounds"]
    if kind=="rating_at_least":
        from .encounter_rules import team_rating
        value=team_rating(s,"A")
        return value,value>=goal and rounds>=o.get("rounds",0)
    if kind=="intel_at_least":return r["intel"],r["intel"]>=goal
    if kind=="influence_at_least":return r["influence"],r["influence"]>=goal
    if kind=="convince":
        value=op.get("negotiation",{}).get("scores",{}).get("A",r["influence"])
        return value,value>=goal
    if kind=="exposure_at_most":return r["exposure"],r["exposure"]<=goal and rounds>=o["rounds"]
    if kind=="assessment":return rounds,rounds>=goal and r["exposure"]<=o.get("limit",30)
    if kind=="survive":return rounds,rounds>=goal
    if kind=="protect":
        aid="A"+str(o["index"]);alive=aid not in r["downed"] and any(u["id"]==aid and u["hp"]>0 for u in s["units"])
        return rounds,rounds>=goal and alive
    if kind=="leader_defeated":
        bid="B"+str(o.get("index",0));down=any(u["id"]==bid and u["hp"]<=0 for u in s["units"])
        return int(down),down
    from . import processes as proc
    if kind in proc.KINDS:return proc.objective_value(s,o)
    from . import debate
    if kind in debate.KINDS:return debate.objective_value(s,o)
    from . import team_support
    if kind in team_support.KINDS:return team_support.objective_value(s,o)
    key={"secure_item":"item","solve_technical":"technical","link_information":"links","neutralize_effects":"neutralize","reveal_information":"reveal","precision_control":"control"}[kind]
    value=p.get(key,0);return value,value>=goal

def update_objectives(s,log,notify=True):
    op=s.get("operation")
    if not op or not op["objectives"]:return False
    for o in op["objectives"]:
        progress,complete=objective_value(s,o)
        if complete and not o["complete"] and notify:_event(s,log,"operation_objective",name=o["name"],objective=o["id"],completed=True)
        o["progress"]=progress;o["complete"]=complete
    return (any if op["logic"]=="any" else all)(o["complete"] for o in op["objectives"])

def finish(s,winner,reason,log):
    s["operation"]["reason"]=reason;s.update(winner=winner,status="complete",duration=round(time.time()-s["started_at"],3))
    if s.get("duel"):s["duel"]["phase"]="complete"
    _event(s,log,"operation_finish",name=reason,winner=winner)
    log(s,"finish",winner=winner)
    return True

def check_end(s,alive_a,alive_b,log):
    if not enabled(s) or negotiation(s):return False
    op=s["operation"]
    if not alive_a:return False # normal combat result, never grant objective victory to dead team
    if update_objectives(s,log) and op["actions_taken"]>0:return finish(s,"A","objective_completed",log)
    if not alive_b and not op["allow_defeat"]:return finish(s,"B","objective_unmet",log)
    return False

def complete_round(s,log):
    op=s.get("operation")
    if not op:return False
    op["completed_rounds"]=max(op["completed_rounds"],s["round"])
    if not negotiation(s) and any(u["side"]=="A" and u["hp"]>0 and not u.get("summon") for u in s["units"]) and update_objectives(s,log):
        return finish(s,"A","objective_completed",log)
    return False

def round_limit(s,log):
    op=s.get("operation")
    if op and op["objectives"] and not op["allow_defeat"]:return finish(s,"B","objective_unmet",log)
    return False

def _action(id,name,desc,target="self",ap=2,cooldown=1,**e):
    return {"id":"operation_"+id,"name":name,"description":desc,"category":"buff","target":target,
            "ap":ap,"cooldown":cooldown,"accuracy":1,"critical":False,
            "effects":[{"op":"ap","power":0}],"operation_effect":e}
COMMON=[
    _action("analyze","Analyze","Gain 2 pooled Intel.",team_intel_delta=2),
    _action("influence","Build influence","Gain 2 pooled Influence.",team_influence_delta=2),
    _action("discretion","Lower exposure","Reduce abstract Exposure by 7.",exposure_delta=-7),
    _action("reveal_resistance","Read resistance data","Spend 2 pooled Intel to reveal the selected opponent's authored resistances.","enemy",team_intel_cost=2,reveal="resistances"),
    _action("reveal_intent","Review prepared actions","Spend 2 pooled Intel to reveal actual prepared actions or boss telegraph.","enemy",team_intel_cost=2,reveal="intent"),
    _action("reveal_passives","Read passive data","Spend 2 pooled Intel to reveal the selected opponent's authored passive effects.","enemy",team_intel_cost=2,reveal="passives"),
]
OBJECTIVE_ACTIONS=[
    ("secure_item",_action("secure_item","Secure mission token","Advance the abstract item objective by 1.",objective_progress={"item":1})),
    ("solve_technical",_action("technical","Resolve abstract challenge","Advance the technical objective by 1.",objective_progress={"technical":1})),
    ("link_information",_action("link","Connect information","Advance the information-link objective by 1.",objective_progress={"links":1})),
    ("rating_at_least",{"id":"operation_rating_segment","name":"Perform an original segment","description":"An HP-free staged performance. Varied performances can raise audience ratings.","category":"buff","target":"self","ap":2,"cooldown":2,"accuracy":1.0,"critical":False,"effects":[{"op":"shield","power":.035}]}),
    ("rating_at_least",{"id":"operation_rating_interview","name":"Interview a cast member","description":"A supportive performance that improves ratings through variety.","category":"support","target":"ally","ap":2,"cooldown":2,"accuracy":1.0,"critical":False,"effects":[{"op":"heal","power":.025}]}),
    ("rating_at_least",{"id":"operation_rating_demonstration","name":"Demonstrate a fictional prop","description":"An HP-free technical segment; perform a variety of actions to engage viewers.","category":"buff","target":"self","ap":2,"cooldown":2,"accuracy":1.0,"critical":False,"effects":[{"op":"cleanse","power":1}]}),
]
def action_defs(s,u):
    if not enabled(s) or negotiation(s):return []
    kinds={o["kind"] for o in s["operation"]["objectives"]} if u["side"]=="A" else set()
    # Ordinary fights retain real battle actions. Deliberate social/item
    # objective actions are only offered where the scenario permits them.
    candidates=([] if s.get("debate") else s["operation"]["common_actions"])+[a for k,a in s["operation"]["objective_actions"] if k in kinds]
    return [a for a in candidates if not u.get("summon")]

def ai_score(s,u,a,scale,t=None):
    if not enabled(s) or u.get("summon"):return 0
    e=a.get("operation_effect",{});r=side(s,u["side"]);op=s["operation"]
    objectives=op["objectives"] if u["side"]=="A" else []
    score=0.
    for o in objectives:
        if o["complete"]:continue
        kind=o["kind"];goal=o["target"];progress=o["progress"];gain=0
        if kind=="rating_at_least":
            from .encounter_rules import audience_delta
            gain=max(0,audience_delta(s,u,a))
        elif kind=="intel_at_least":gain=e.get("team_intel_delta",0)-e.get("team_intel_cost",0)
        elif kind in ("influence_at_least","convince"):gain=e.get("team_influence_delta",0)-e.get("team_influence_cost",0)
        elif kind in ("exposure_at_most","assessment"):gain=-e.get("exposure_delta",0)*.20 if r["exposure"]>o.get("limit",goal if kind=="exposure_at_most" else 30) else 0
        elif kind=="reveal_information":
            if e.get("reveal"):
                candidates=[t] if t and t["side"]!=u["side"] else [x for x in s["units"] if x["side"]!=u["side"] and x["hp"]>0]
                gain=1 if any(e["reveal"] not in r["revealed"].get(x["id"],{}) for x in candidates) else 0
            elif r["intel"]<2:gain=max(0,e.get("team_intel_delta",0))*.6
        elif kind in ("secure_item","solve_technical","link_information"):
            gain=e.get("objective_progress",{}).get({"secure_item":"item","solve_technical":"technical","link_information":"links"}[kind],0)
            # In a strict HP-free record-link objective, Present Information costs
            # two Intel. Explicitly value its prerequisite when the shared pool
            # is empty; otherwise a persuasion-maximizing auto representative
            # may indefinitely bypass a manually reachable mandatory goal.
            if kind=="link_information" and negotiation(s) and not op.get("allow_defeat",True) and r["intel"]<2 and e.get("team_intel_delta",0)>0:
                score+=scale*3
        elif kind=="neutralize_effects" and t:
            gain=sum(x["op"] in ("cleanse","dispel") and any(s["statuses"].get(z["id"],{}).get("kind")==("negative" if x["op"]=="cleanse" else "positive") for z in t["effects"]) for x in a["effects"])
        elif kind=="precision_control" and t and t["side"]!=u["side"]:gain=sum(x["op"]=="status" and s["statuses"].get(x.get("status"),{}).get("kind")=="negative" for x in a["effects"])
        elif kind=="leader_defeated" and t and t["id"]=="B"+str(o.get("index",0)):gain=.5 if any(x["op"]=="damage" for x in a["effects"]) else 0
        elif kind=="protect" and t and t["id"]=="A"+str(o["index"]):gain=.6 if any(x["op"] in ("heal","shield") for x in a["effects"]) and t["hp"]<t["max_hp"]*.8 else 0
        if gain>0:
            score+=scale*min(1.6,.55*gain)
            if kind not in ("exposure_at_most","assessment") and progress+gain>=goal:score+=scale*1.6
    return score

# Negotiation is a genuine separate, finite turn protocol; it never
# invokes HP damage/heal, status effects, counterattacks or summons.
def n_action(id,name,desc,points,**effects):
    return {"id":"negotiation_"+id,"name":name,"description":desc,"target":"self","category":"support","ap":0,"cooldown":0,
            "accuracy":1,"critical":False,"effects":[],"negotiation_points":points,"operation_effect":effects}
NEGOTIATION=[
    n_action("argument","Present argument","Advance persuasion by 2.",2),
    n_action("facts","Present information","Spend 2 Intel; advance persuasion by 4.",4,team_intel_cost=2,objective_progress={"links":1}),
    n_action("trust","Build trust","Gain 2 Influence and 1 persuasion.",1,team_influence_delta=2),
    n_action("concession","Offer concession","Advance persuasion by 3; once per representative.",3,objective_progress={"item":1}),
    n_action("recognize","Recognize disagreement","Gain 2 Intel and 1 persuasion.",1,team_intel_delta=2,objective_progress={"technical":1}),
    n_action("mediate","Mediate","Spend 2 Influence; advance persuasion by 4.",4,team_influence_cost=2),
    n_action("resolve","Show determination","Advance persuasion by 2; Exposure +3.",2,exposure_delta=3),
]
def negotiation_order(s):
    first=SIDES[(s["round"]+s["seed"])%2]
    out=[]
    for id in (first,other(first)):
        team=[u for u in s["units"] if u["side"]==id and not u.get("summon")]
        out.append(team[(s["round"]-1)%len(team)]["id"])
    s["order"]=out;s["turn"]=0
def negotiation_available(s,u):
    out=[a for a in s["operation"]["negotiation_actions"] if legal(s,u,a) and not(a["id"]=="negotiation_concession" and u.get("operation_concession"))]
    if s.get("processes"):
        from . import processes as proc
        out+=proc.action_defs(s,u,negotiation=True)
    if s.get("team_support"):
        from . import team_support
        out+=team_support.action_defs(s,u,negotiation=True)
    return out
def negotiation_power(s,u):
    return min(1,max([s["abilities"].get(k,{}).get("operation_effect",{}).get("negotiation_power",0) for k in u.get("abilities",[])]+[0]))
def negotiation_action(s,u,aid,log):
    a=next((a for a in negotiation_available(s,u) if a["id"]==aid),None)
    if not a:raise ValueError("Negotiation action unavailable")
    s["last_events"]=[];spend(s,u,a,log)
    if s.get("processes"):
        from . import processes as proc
        proc.spend(s,u,a,log)
    if s.get("team_support"):
        from . import team_support
        team_support.spend(s,u,a,log)
    if aid=="negotiation_concession":u["operation_concession"]=True
    points=a["negotiation_points"]+negotiation_power(s,u)
    n=s["operation"]["negotiation"];id=u["side"]
    old=n["scores"][id];n["scores"][id]=min(20,old+points)
    u["record"]["uses"][aid]=u["record"]["uses"].get(aid,0)+1
    _event(s,log,"ability",u["id"],ability=aid,name=a["name"],targets=[u["id"]],category="support",theme="focus")
    _event(s,log,"negotiation_action",u["id"],name=a["name"],side=id,amount=n["scores"][id]-old)
    apply(s,u,a,[u],log)
    if s.get("processes"):proc.apply(s,u,a,[u],log)
    if s.get("team_support"):team_support.apply(s,u,a,[u],log)
    s["turn"]+=1
    if s["turn"]<len(s["order"]):return s
    complete_round(s,log)
    op=s["operation"];a_score,b_score=n["scores"]["A"],n["scores"]["B"]
    objective=update_objectives(s,log)
    if objective and s["round"]>=2:finish(s,"A","negotiated_objective",log);return s
    if (max(a_score,b_score)>=n["goal"] and s["round"]>=2) or s["round"]>=s["round_limit"]:
        if op["objectives"] and not op["allow_defeat"]:
            # Allow completing the alternative goal up to the cap, even if a
            # score cap is reached early; no arbitrary default victory.
            if s["round"]>=s["round_limit"]:finish(s,"B","objective_unmet",log);return s
        else:
            winner="A" if a_score>b_score else "B" if b_score>a_score else "draw"
            finish(s,winner,"negotiation_result",log);return s
    s["round"]+=1
    if s.get("processes"):proc.round_start(s,log)
    if s.get("team_support"):team_support.round_start(s,log,negotiation=True)
    negotiation_order(s);return s
def negotiation_ai(s,u,log):
    actions=negotiation_available(s,u)
    scores=[]
    for a in actions:
        e=a["operation_effect"]
        score=a["negotiation_points"]+.35*(e.get("team_intel_delta",0)+e.get("team_influence_delta",0))-.05*e.get("exposure_delta",0)
        score+=ai_score(s,u,a,4)
        if s.get("processes"):
            from .processes import ai_score as process_score
            score+=process_score(s,u,a,4)
        if s.get("team_support"):
            from .team_support import ai_score as support_score
            score+=support_score(s,u,a,4)
        scores.append((score,a["id"]))
    _,aid=max(scores)
    return negotiation_action(s,u,aid,log)

def public(s):
    op=s.get("operation")
    if not op:return None
    d={k:copy.deepcopy(op[k]) for k in ("version","objectives","mission_type","logic","allow_defeat","completed_rounds","reason")}
    cfg=op["config"];d["intel_max"]=cfg.get("team_intel_max",20);d["influence_max"]=cfg.get("team_influence_max",20)
    if negotiation(s):d["negotiation"]=copy.deepcopy(op["negotiation"])
    d["sides"]={}
    for id,r in op["sides"].items():
        t=_tier(cfg,r["exposure"]);n=next((x for x in cfg["exposure_thresholds"] if x["at"]>r["exposure"]),None)
        view={k:copy.deepcopy(r[k]) for k in ("intel","influence","exposure","progress")}
        view["tier"]={k:t[k] for k in ("id","name","at","description")};view["next_tier"]={k:n[k] for k in ("id","name","at","description")} if n else None
        if s.get("control") in (id,"both") or (s.get("control")=="auto" and id=="A"):view["revealed"]=copy.deepcopy(r["revealed"])
        d["sides"][id]=view
    return d

def redact_units(s,views):
    viewer=s.get("control","A")
    for v in views:
        for k in ("operation_cover_options","operation_base_abilities"):
            v.pop(k,None)
        if viewer=="both" or v["side"]==("B" if viewer=="B" else "A"):continue
        # Only the reveal record exposes approved secret fields; internal
        # raw state and equipped/learned abilities are never transmitted.
        for k in ("resistances","status_resistances","passive_effects","abilities","ability_levels","stats","talent_damage","talent_cooldown","cooldowns"):
            v.pop(k,None)
