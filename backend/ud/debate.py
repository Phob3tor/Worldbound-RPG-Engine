"""Finite declarative debate chains. The engine validates authored connections,
not philosophical truth. Audience, evidence, coherence and shared understanding
are independent. No LLM is consulted in a resolution."""
from __future__ import annotations
import copy,re
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
SIDES=("A","B")
FORMATS=("dialogue","public","symposium","logical","duel","assembly","examination")
CONDITIONS={"unsupported","circular","contradiction","generalization","false_choice","misrepresentation","equivocation","irrelevant","popularity","personal","confirmation"}
KINDS={"arguments_completed","evidence_at_least","coherence_at_least","insight_at_least","fallacies_identified","corrections_made","audience_at_least","shared_understanding","position_held"}
STAGES=("thesis","premise","reason","evidence","conclusion")
EFIELDS={"contribute","argument_type","examine","correct","connect","shared","audience","evidence","insight","coherence","target_coherence","flaw"}
def need(ok,msg):
    if not ok:raise ValueError("Debate: "+msg)
def integer(x,a,b):return type(x) is int and a<=x<=b
def text(x,n=600):return isinstance(x,str) and 0<len(x)<=n
def clamp(x,a,b):return max(a,min(b,x))
def other(id):return "B" if id=="A" else "A"
def config(data=None):
    if data is not None:return data.get("combat_rules",{}).get("debate",{})
    from .content import read
    return read("combat_rules",{}).get("debate",{})
def enabled(s):return bool(s.get("debate"))
def current(s):return s["debate"]["config"]
def row(s,id):return s["debate"]["sides"][id]
def definitions(c,key):return {x["id"]:x for x in c.get(key,[])}
def validate_setup(raw,cfg=None):
    cfg=config() if cfg is None else cfg
    need(isinstance(raw,dict) and set(raw)<={"topic","format","cooperative","initial"},"invalid setup")
    need(bool(cfg) or not raw,"debates disabled")
    if not cfg:return {}
    if "topic" in raw:need(raw["topic"] in definitions(cfg,"topics"),"unknown topic")
    need(raw.get("format","public") in FORMATS and type(raw.get("cooperative",False)) is bool,"invalid format")
    ini=raw.get("initial",{});need(isinstance(ini,dict) and set(ini)<={"A","B","shared"},"invalid initial")
    for id in SIDES:
        r=ini.get(id,{});need(isinstance(r,dict) and set(r)<={"audience"} and integer(r.get("audience",0),0,cfg.get("audience_max",20)),"audience outside cap")
    need(integer(ini.get("shared",0),0,cfg.get("shared_max",20)),"shared outside cap")
    return copy.deepcopy(raw)
def validate(data):
    c=config(data);abilities=data.get("abilities",[]);statuses={x["id"]:x for x in data.get("status_effects",[])}
    if not c:
        need(not any("debate_effect" in a for a in abilities),"effect without config");return
    need(isinstance(c,dict) and set(c)<={"evidence_resource","insight_resource","coherence_resource","audience_max","shared_max","argument_types","fallacies","topics","basic_argument","scene_defaults"},"unknown config")
    resources={r["id"]:r for r in data["combat_resources"]["definitions"]};rids=[c.get(k+"_resource") for k in ("evidence","insight","coherence")]
    need(len(set(rids))==3 and all(k in resources and resources[k].get("polarity","positive")=="positive" for k in rids),"three separate positive resources required")
    # Every class can perform the universal logical actions.
    rr=data["combat_resources"];need(all(set(rids)<=set(rr.get("classes",{}).get(x["id"],rr.get("default",[]))) for x in data["classes"]),"each class needs all three debate pools")
    need(integer(c.get("audience_max",20),4,20) and integer(c.get("shared_max",20),4,20),"team pool limits")
    def catalog(key,limit):
        rows=c.get(key,[]);need(isinstance(rows,list) and 1<=len(rows)<=limit,"invalid "+key)
        ids=set()
        for d in rows:
            need(isinstance(d,dict) and isinstance(d.get("id"),str) and ID.fullmatch(d["id"]) and d["id"] not in ids and text(d.get("name"),120) and text(d.get("description")),"invalid "+key+" record");ids.add(d["id"])
        return rows,ids
    args,aids=catalog("argument_types",24)
    for a in args:
        need(set(a)<={"id","name","description","stages","coherence_required","effect"},"unknown argument field")
        stages=a.get("stages",[]);need(isinstance(stages,list) and 3<=len(stages)<=5 and all(isinstance(z,dict) for z in stages),"invalid stages")
        seq=[z.get("id") for z in stages];need(seq[0]=="thesis" and seq[-1]=="conclusion" and len(set(seq))==len(seq) and all(z in STAGES for z in seq) and sorted(seq,key=STAGES.index)==seq,"argument stages must be ordered and unique")
        for z in stages:need(set(z)<={"id","name","evidence_cost","insight_cost"} and text(z.get("name"),120) and all(integer(z.get(k,0),0,3) for k in ("evidence_cost","insight_cost")),"invalid stage costs")
        need(integer(a.get("coherence_required",0),0,min(20,resources[c["coherence_resource"]]["max"])),"coherence threshold")
        e=a.get("effect",{});need(isinstance(e,dict) and set(e)<={"impact","coherence","insight"} and integer(e.get("impact",0),0,20) and all(integer(e.get(k,0),0,3) for k in ("coherence","insight")),"invalid completion effects")
    need(c.get("basic_argument") in aids,"unknown basic argument")
    fs,fids=catalog("fallacies",24);conditions=set();status_ids=set()
    for f in fs:
        need(set(f)<={"id","name","description","condition","status_id"} and f.get("condition") in CONDITIONS and f["condition"] not in conditions,"invalid or duplicate fallacy condition");conditions.add(f["condition"])
        if f.get("status_id"):
            k=f["status_id"];need(k not in status_ids and k in statuses and statuses[k]["kind"]=="negative" and not any(statuses[k].get(x) for x in ("stun","silence","disarm","dot")),"fallacy status cannot lock turns");status_ids.add(k)
    topics,tids=catalog("topics",64)
    for t in topics:
        need(set(t)<={"id","name","description","argument_types"} and isinstance(t.get("argument_types"),list) and t["argument_types"] and len(t["argument_types"])==len(set(t["argument_types"])) and set(t["argument_types"])<=aids,"invalid topic argument types")
    scenes=set(data.get("prompts",{}).get("catalog",{}).get("scenes",{}))
    defaults=c.get("scene_defaults",{})
    need(isinstance(defaults,dict) and set(defaults)<=scenes,"unknown scene defaults")
    for value in defaults.values():need(isinstance(value,dict) and set(value)<={"topic","format","cooperative"} and not any(k=="topic" and v not in tids for k,v in value.items()),"invalid scene default");validate_setup(value,c)
    for a in abilities:
        need(not any(x.get("status") in status_ids for x in a.get("effects",[])),"fallacy status must come from an actual validated chain")
        if "debate_effect" not in a:continue
        e=a["debate_effect"];need(isinstance(e,dict) and bool(e) and set(e)<=EFIELDS and a.get("category")!="passive","invalid debate effect")
        if e.get("contribute"):need(e["contribute"] in STAGES,"unknown stage")
        if "argument_type" in e:need(e.get("contribute")=="thesis" and e["argument_type"] in aids,"argument type selects thesis only")
        if "flaw" in e:need(e["flaw"] in conditions,"unknown flaw predicate")
        for k in ("examine","correct","connect"):
            if k in e:need(type(e[k]) is bool,"invalid "+k)
        if "shared" in e:need(integer(e["shared"],1,3),"shared cap")
        for k in ("audience","evidence","insight","coherence","target_coherence"):
            if k in e:need(integer(e[k],-3,3),"resource delta outside cap")
    for ch in data.get("campaign",[]):
        for m in ch.get("missions",[]):
            if "debate" in m.get("conditions",{}):validate_setup(m["conditions"]["debate"],c)

def res(s,u,key):return u.get("resources",{}).get(current(s)[key+"_resource"],{})
def value(s,u,key):return res(s,u,key).get("current",0)
def team(s,id,key):
    us=[u for u in s["units"] if u["side"]==id and not u.get("summon") and u["hp"]>0]
    return int(sum(value(s,u,key) for u in us)/max(1,len(us)))
def change(s,u,key,delta,log):
    p=res(s,u,key)
    if not p:return
    before=p["current"];p["current"]=clamp(before+delta,0,p["max"])
    if p["current"]!=before:log(s,"debate_resource",u["id"],resource=key,delta=p["current"]-before)
def setup(s,c,raw,log,scene=None):
    if not c:
        if raw:raise ValueError("Debates unavailable")
        return
    defaults=c.get("scene_defaults",{}).get(scene,{})
    q=validate_setup({**defaults,**(raw or {})},c);topics=definitions(c,"topics")
    t=topics[q.get("topic",next(iter(topics)))];ini=q.get("initial",{})
    mode=s.get("mode")
    fmt=q.get("format","duel" if s.get("duel") else "dialogue" if mode=="negotiation" else "symposium" if mode=="raid" else "examination" if mode in ("boss","tower","daily_boss","weekly_challenge") else "public")
    s["debate"]={"config":copy.deepcopy(c),"topic":copy.deepcopy(t),"format":fmt,"cooperative":q.get("cooperative",fmt=="symposium" and mode!="raid"),"shared":ini.get("shared",0),"contributions":{"A":0,"B":0},"sides":{id:{"chain":None,"completed":0,"identified":0,"corrected":0,"audience":ini.get(id,{}).get("audience",0),"history":[],"shared_round":0,"position_rounds":0} for id in SIDES},"resolution":None}
    mentors=set()
    for u in s["units"]:
        mentor=next((x for x in s["units"] if x["side"]==u["side"] and x["character"]==u.get("debate_mentor") and x["id"]!=u["id"] and u.get("debate_mentor")),None)
        if mentor:
            for student in (u,mentor):
                if student["id"] not in mentors:change(s,student,"insight",1,log);mentors.add(student["id"])
    log(s,"debate_open",name=t["name"],format=fmt)
def chain(s,id):return row(s,id)["chain"]
def definition(s,p):return definitions(current(s),"argument_types")[p["type"]]
def next_stage(s,p):return definition(s,p)["stages"][p["stage"]] if p else None
def topic_types(s):return s["debate"]["topic"]["argument_types"]
def start_type(s,e):return e.get("argument_type") or (current(s)["basic_argument"] if current(s)["basic_argument"] in topic_types(s) else topic_types(s)[0])
def allowed_stage(s,u,e):
    step=e.get("contribute");p=chain(s,u["side"])
    if not step:return True
    if row(s,u["side"])["completed"]>=8:return False
    if not p:
        if step!="thesis" or start_type(s,e) not in topic_types(s):return False
        d=definitions(current(s),"argument_types")[start_type(s,e)]["stages"][0]
        return all(value(s,u,k)>=d.get(k+"_cost",0) for k in ("evidence","insight"))
    if p.get("flaw"):return False
    d=next_stage(s,p)
    if d["id"]!=step:return False
    if step=="conclusion" and team(s,u["side"],"coherence")<definition(s,p).get("coherence_required",0):return False
    return all(value(s,u,k)>=d.get(k+"_cost",0) for k in ("evidence","insight"))
def flaw_condition(s,u,e,p):
    # A predicate checks actual recorded connection context. Explicit flawed
    # shortcut attempts never advance a chain or prove its conclusion.
    if not p:return False
    f=e.get("flaw");step=e.get("contribute");next_=next_stage(s,p)["id"]
    existing={x["stage"] for x in p["parts"]};id=u["side"];typ=p["type"]
    return {
        "unsupported":step=="conclusion" and "evidence" not in existing,
        "circular":step=="reason" and "conclusion" not in existing and next_=="reason", # explicit use of anticipated conclusion as reason
        "contradiction":step=="premise" and "premise" in existing, # second premise conflicts with recorded first
        "generalization":typ=="inductive" and step=="conclusion" and "evidence" not in existing,
        "false_choice":typ in ("deliberation","hypothetical") and step=="conclusion" and "reason" not in existing,
        "misrepresentation":bool(chain(s,other(id))) and step=="premise" and "premise" in existing, # substituting a distinct opponent claim
        "equivocation":step=="thesis" and bool(existing),
        "irrelevant":step=="thesis" and bool(e.get("argument_type")) and e["argument_type"]!=typ,
        "popularity":step=="conclusion" and row(s,id)["audience"]>=3 and "evidence" not in existing,
        "personal":bool(chain(s,other(id))) and step=="reason" and e.get("examine") and not chain(s,other(id)).get("flaw") and "reason" not in existing,
        "confirmation":typ in ("observation","inductive") and step=="evidence" and "evidence" in existing,
    }.get(f,False)
def legal(s,u,a):
    e=a.get("debate_effect",{})
    if not e:return True
    if not enabled(s) or u.get("summon"):return False
    p=chain(s,u["side"])
    if e.get("flaw") and p and p.get("flaw"):return False
    if e.get("contribute") and not allowed_stage(s,u,e) and not (p and not p.get("flaw") and flaw_condition(s,u,e,p)):return False
    return True
def shared(s,u,n,log):
    q=s["debate"];r=row(s,u["side"])
    if r["shared_round"]==s["round"]:return
    r["shared_round"]=s["round"];actual=min(n,current(s).get("shared_max",20)-q["shared"])
    if actual<=0 and q["contributions"][u["side"]]:return
    q["shared"]+=actual;q["contributions"][u["side"]]=min(current(s).get("shared_max",20),q["contributions"][u["side"]]+max(1,actual));log(s,"debate_shared",u["id"],amount=actual)
def apply(s,u,a,targets,log):
    if not enabled(s) or u["hp"]<=0 or u.get("summon"):return
    e=a.get("debate_effect",{});id=u["side"];r=row(s,id);p=r["chain"];enemy=row(s,other(id));q=s["debate"]
    for k in ("evidence","insight","coherence"):
        if e.get(k):change(s,u,k,e[k],log)
    if e.get("target_coherence"):
        for t in targets:change(s,t,"coherence",e["target_coherence"],log)
    if e.get("audience"):
        before=r["audience"];r["audience"]=clamp(before+e["audience"],0,current(s).get("audience_max",20))
        if before!=r["audience"]:log(s,"debate_audience",u["id"],delta=r["audience"]-before)
    if e.get("correct") and p and p.get("flaw"):
        f=p.pop("flaw");p.pop("identified",None);r["corrected"]=min(8,r["corrected"]+1);change(s,u,"insight",1,log);change(s,u,"coherence",1,log)
        for t in s["units"]:
            if t["side"]==id:t["effects"]=[z for z in t["effects"] if z["id"]!=f.get("status_id")]
        log(s,"debate_corrected",u["id"],name=f["name"]);shared(s,u,2,log)
    if e.get("examine"):
        ep=enemy["chain"]
        if ep and ep.get("flaw") and not ep.get("identified"):
            ep["identified"]=True;r["identified"]=min(8,r["identified"]+1);change(s,u,"insight",1,log);f=ep["flaw"]
            target=next((x for x in s["units"] if x["id"]==ep["parts"][-1]["actor"] and x["hp"]>0),None)
            if target:
                change(s,target,"coherence",-1,log)
                st=f.get("status_id")
                if st and not any(x["id"]==st for x in target["effects"]):target["effects"].append({"id":st,"turns":2,"stacks":1,"source":u["id"]});log(s,"status",u["id"],target["id"],status=st,duration=2,status_kind="negative")
            log(s,"debate_identified",u["id"],name=f["name"]);shared(s,u,1,log)
        elif ep and ep.get("reviewed_stage")!=ep["stage"]:
            ep["reviewed_stage"]=ep["stage"];change(s,u,"insight",1,log);log(s,"debate_review",u["id"],name=definition(s,ep)["name"])
    if e.get("connect") and r["completed"] and enemy["completed"]:shared(s,u,3,log)
    if e.get("shared"):shared(s,u,e["shared"],log)
    if not e.get("contribute"):return
    if p and not p.get("flaw") and flaw_condition(s,u,e,p):
        f=next((x for x in current(s)["fallacies"] if x["condition"]==e["flaw"]),None)
        if f:p["flaw"]=copy.deepcopy(f);p["identified"]=False;log(s,"debate_flaw",u["id"],name=f["name"]);return
    if not allowed_stage(s,u,e):return
    if not p:
        p={"type":start_type(s,e),"stage":0,"parts":[],"started_round":s["round"],"reviewed_stage":-1};r["chain"]=p
    d=next_stage(s,p)
    for k in ("evidence","insight"):
        if d.get(k+"_cost"):change(s,u,k,-d[k+"_cost"],log)
    p["parts"].append({"stage":d["id"],"actor":u["id"],"round":s["round"]});p["stage"]+=1
    log(s,"debate_contribution",u["id"],name=d["name"],argument=p["type"])
    if p["stage"]==len(definition(s,p)["stages"]):
        arg=definition(s,p);r["completed"]+=1;r["history"].append(copy.deepcopy(p));r["chain"]=None
        for k in ("coherence","insight"):
            if arg.get("effect",{}).get(k):change(s,u,k,arg["effect"][k],log)
        impact=arg.get("effect",{}).get("impact",0)
        if impact and not q["cooperative"]:
            from .combat import damage_raw,basic_type
            t=next((x for x in targets if x["side"]!=id and x["hp"]>0),None) or next((x for x in s["units"] if x["side"]!=id and x["hp"]>0 and not x.get("summon")),None)
            if t:damage_raw(s,u,t,t["max_hp"]*impact/100,basic_type(s))
        if q["cooperative"]:shared(s,u,2,log)
        log(s,"debate_completed",u["id"],name=arg["name"])
def round_end(s):
    if not enabled(s):return
    for id in SIDES:
        if any(u["side"]==id and u["hp"]>0 and not u.get("summon") for u in s["units"]):row(s,id)["position_rounds"]=s["round"]
def objective_value(s,o):
    if not enabled(s):return 0,False
    q=s["debate"];r=row(s,"A");k=o["kind"];goal=o["target"]
    v={"arguments_completed":r["completed"],"evidence_at_least":team(s,"A","evidence"),"coherence_at_least":team(s,"A","coherence"),"insight_at_least":team(s,"A","insight"),"fallacies_identified":r["identified"],"corrections_made":r["corrected"],"audience_at_least":r["audience"],"shared_understanding":q["shared"],"position_held":r["position_rounds"]}[k]
    ok=v>=goal and r["position_rounds"]>=o.get("rounds",0)
    if k=="shared_understanding":ok=ok and all(q["contributions"].values())
    return v,ok
def check_end(s,log):
    q=s["debate"]
    if q["cooperative"] and q["shared"]>=current(s).get("shared_max",20) and all(q["contributions"].values()) and not s.get("operation",{}).get("objectives"):
        from .operations import finish
        if s.get("operation"):return finish(s,"A","shared_understanding",log)
        import time
        q["resolution"]="shared_understanding";s.update(winner="A",status="complete",duration=round(time.time()-s["started_at"],3));log(s,"finish",winner="A");return True
    return False
def resolve(s,log):
    q=s["debate"]
    if s["status"]=="complete":
        shared_goal=q.get("resolution")=="shared_understanding" or s.get("operation",{}).get("reason")=="shared_understanding" or any(o["kind"]=="shared_understanding" and o["complete"] for o in s.get("operation",{}).get("objectives",[]))
        q["resolution"]="shared_understanding" if shared_goal and all(q["contributions"].values()) and s["winner"]=="A" else "concession" if s["winner"]!="draw" else "unresolved"
def action(id,name,desc,**e):
    return {"id":id,"name":name,"description":desc,"category":"support","target":"self","ap":1,"cooldown":0,"accuracy":1.0,"critical":False,"effects":[],"debate_effect":e,"animation":"debate"}
def action_defs(s,u):
    if not enabled(s) or u.get("summon"):return []
    id=u["side"];r=row(s,id);p=r["chain"];out=[]
    if not p and r["completed"]<8:
        out+=[action("debate_begin_"+typ,"State thesis: "+definitions(current(s),"argument_types")[typ]["name"],"Begin an authored argument chain.",contribute="thesis",argument_type=typ) for typ in topic_types(s)]
    elif p and not p.get("flaw"):
        n=next_stage(s,p)
        out.append(action("debate_"+n["id"],"Contribute "+n["name"],"Supply the next validated stage; required evidence or insight is spent.",contribute=n["id"]))
        # An explicitly unsupported conclusion is offered for exercises and
        # counterargument-driven objectives; it never completes a chain.
        shortcuts={
            "unsupported":("Conclude without evidence","The evidence stage is missing.",{"contribute":"conclusion"}),
            "circular":("Use anticipated conclusion as reason","This explicit link uses the unestablished conclusion as its own justification.",{"contribute":"reason"}),
            "contradiction":("Add conflicting premise","This explicit choice declares an opposite premise without retracting the first.",{"contribute":"premise"}),
            "generalization":("Generalize before checking evidence","The inductive structure has not supplied observations.",{"contribute":"conclusion"}),
            "false_choice":("Assume only two alternatives","This explicit conclusion omits the required comparative reason.",{"contribute":"conclusion"}),
            "misrepresentation":("Replace opponent's recorded premise","This explicit connection substitutes a different claim for the other side's premise.",{"contribute":"premise"}),
            "equivocation":("Redefine established thesis mid-chain","This explicit choice changes the term established by the original thesis.",{"contribute":"thesis"}),
            "irrelevant":("Switch to unrelated thesis","The recorded chain type differs from this explicitly substituted thesis.",{"contribute":"thesis","argument_type":next((k for k in topic_types(s) if k!=p["type"]),p["type"])}),
            "popularity":("Use applause as evidence","Audience approval is explicitly substituted for the missing evidence.",{"contribute":"conclusion"}),
            "personal":("Question the speaker instead of the reason","The opposing claim has not been shown invalid and this choice targets the speaker.",{"contribute":"reason","examine":True}),
            "confirmation":("Repeat evidence without checking alternatives","This choice repeats an existing observation while omitting challenge.",{"contribute":"evidence"})
        }
        for f in current(s)["fallacies"]:
            name,desc,meta=shortcuts[f["condition"]];meta={**meta,"flaw":f["condition"]}
            if flaw_condition(s,u,meta,p):out.append(action("debate_flaw_"+f["condition"],name,desc,**meta))
    elif p:out.append(action("debate_correct","Acknowledge correction","Correct a documented missing or inconsistent connection.",correct=True))
    out += [action("debate_review","Examine argument","Review a new connection or identify a recorded flaw.",examine=True),action("debate_observe","Gather evidence","Collect evidence without increasing audience influence.",evidence=2),action("debate_reflect","Reflect","Generate insight and coherence without changing the audience.",insight=2,coherence=2),action("debate_address","Address audience","Present a position to the audience, without proving it valid.",audience=2),action("debate_agree","Seek common ground","Contribute to shared understanding once per side each round.",shared=2),action("debate_connect","Connect arguments","Synthesize completed arguments from both sides.",connect=True)]
    return [a for a in out if legal(s,u,a)]
def ai_score(s,u,a,scale,t=None):
    if not enabled(s) or u.get("summon"):return 0
    q=s["debate"];e=a.get("debate_effect",{});id=u["side"];r=row(s,id);p=r["chain"];ep=chain(s,other(id))
    goals={o["kind"] for o in s.get("operation",{}).get("objectives",[]) if not o["complete"]}
    mine=goals if id=="A" else set()
    coop=q["cooperative"] or "shared_understanding" in goals
    score=0.
    if e.get("contribute"):
        if p and flaw_condition(s,u,e,p):
            if ("corrections_made" in mine or (id=="B" and "fallacies_identified" in goals)) and not p.get("flaw"):score+=scale*4
            else:score-=scale*4
        elif allowed_stage(s,u,e):score+=scale*(3.5 if "arguments_completed" in mine else 1.05)
    if e.get("correct") and p and p.get("flaw"):score+=scale*(4 if "corrections_made" in mine else 2)
    if e.get("examine") and ep and ep.get("flaw") and not ep.get("identified"):score+=scale*(5 if "fallacies_identified" in mine else 1.6)
    if e.get("shared") or e.get("connect") and r["completed"] and row(s,other(id))["completed"]:
        if coop and r["shared_round"]!=s["round"]:score+=scale*4
    if coop and any(x.get("op")=="damage" for x in a["effects"]):score-=scale*4
    for k in ("evidence","insight","coherence"):
        n=e.get(k,0);pool=res(s,u,k)
        if n>0 and pool.get("current",0)<pool.get("max",0):
            if k+"_at_least" in mine:score+=scale*2.7
            elif p and next_stage(s,p).get(k+"_cost",0)>pool.get("current",0):score+=scale*2
            elif k=="coherence" and p and team(s,id,k)<definition(s,p).get("coherence_required",0):score+=scale*2
    if e.get("audience",0)>0 and r["audience"]<current(s).get("audience_max",20) and "audience_at_least" in mine:score+=scale*3
    return score
def public(s):
    q=s["debate"];c=current(s)
    return {**{k:copy.deepcopy(v) for k,v in q.items() if k!="config"},"argument_types":copy.deepcopy(c["argument_types"]),"fallacies":copy.deepcopy(c["fallacies"]),"audience_max":c.get("audience_max",20),"shared_max":c.get("shared_max",20),"pools":{k:c[k+"_resource"] for k in ("coherence","evidence","insight")},"team_pools":{id:{k:team(s,id,k) for k in ("evidence","insight","coherence")} for id in SIDES}}
