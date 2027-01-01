"""Optional, finite, authored multi-stage journeys. Game choices and symbolic
puzzles are fictional and abstract; no historical claims or real procedures.
The server owns seeds, resources, choices, progression and atomic receipts."""
from __future__ import annotations
import copy,math,random,re,secrets
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field,ConfigDict
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Entry,get_db,now,uid
from .gear_rules import gear_lock
from .content import read
router=APIRouter(prefix="/api/journeys")
KIND="expedition_journey";PRESET="expedition_journey_preset"
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
STATES={"active","complete","failed","cancelled"}
DISCOVERIES={"region_discovered","inscription_deciphered","phenomenon","species_encountered","character_achievement","hazard_overcome"}
VERSION=1
def need(ok,msg):
    if not ok:raise ValueError("Expedition journey: "+msg)
def integer(x,a,b):return type(x) is int and a<=x<=b
def text(x,n=600):return isinstance(x,str) and 0<len(x)<=n and not any(ord(c)<32 and c not in "\n\t" for c in x)
def ident(x):return isinstance(x,str) and bool(ID.fullmatch(x))
def clamp(x,a,b):return max(a,min(b,x))
def cfg(data=None):return read("expedition_journeys",{}) if data is None else data.get("expedition_journeys",{})
def enabled():return cfg().get("enabled") is True
def require_enabled():
    if not enabled():raise HTTPException(404,"Interactive expeditions unavailable in this world")
def keyed(c,key):return {x["id"]:x for x in c.get(key,[])}
def validate(data):
    c=cfg(data)
    if not c:return
    need(isinstance(c,dict) and set(c)<={"enabled","resources","stages","regions","events","base_capacity","per_member_capacity","max_team","max_active","max_presets","max_history","vehicle_environment"} and type(c.get("enabled")) is bool,"unknown configuration")
    if not c["enabled"]:return
    def catalog(key,lo,hi):
        a=c.get(key,[]);need(isinstance(a,list) and lo<=len(a)<=hi,"invalid "+key)
        ids=set()
        for x in a:need(isinstance(x,dict) and ident(x.get("id")) and x["id"] not in ids and text(x.get("name"),120),"invalid/repeated "+key+" ID");ids.add(x["id"])
        return a,ids
    rr,rids=catalog("resources",2,12);st,sids=catalog("stages",2,12);regs,regids=catalog("regions",1,60);events,eids=catalog("events",len(st),600)
    need(integer(c.get("base_capacity",26),4,60) and integer(c.get("per_member_capacity",2),0,5) and integer(c.get("max_team",5),1,5) and integer(c.get("max_active",3),1,3) and integer(c.get("max_presets",12),1,20) and integer(c.get("max_history",500),20,500),"limits outside safe bounds")
    for x in rr:need(set(x)=={"id","name","max"} and integer(x["max"],1,20),"resource maximum")
    for x in st:need(set(x)=={"id","name"},"unknown stage field")
    scene_ids=set(data.get("prompts",{}).get("catalog",{}).get("scenes",{}))
    class_ids={x["id"] for x in data.get("classes",[])}
    traits={x["id"] for x in data.get("individualization",{}).get("traits",[])}
    # Module-authored trait references are explicit; no guessed real-world traits.
    rmax={x["id"]:x["max"] for x in rr}
    def bounds(p,lo=0,limit=20):
        return isinstance(p,dict) and set(p)<=rids and all(integer(v,lo,min(limit,rmax[k])) for k,v in p.items())
    for r in regs:
        need(set(r)<={"id","name","description","scene","x","y","environment","conditions","unlock","target","reward","adaptation_traits","recommended","adaptation_species"} and text(r.get("description")) and r.get("scene") in scene_ids and text(r.get("environment"),60),"invalid region")
        need(integer(r.get("x"),0,100) and integer(r.get("y"),0,100),"map point is abstract percent")
        need(isinstance(r.get("conditions"),list) and len(r["conditions"])<=5 and all(text(x,100) for x in r["conditions"]),"region conditions")
        need(isinstance(r.get("unlock"),list) and len(set(r["unlock"]))==len(r["unlock"]) and set(r["unlock"])<=regids-{r["id"]},"invalid region prerequisite")
        need(integer(r.get("target"),1,len(st)*4),"region progress goal impossible")
        need(isinstance(r.get("reward"),dict) and set(r["reward"])=={"promotion","training","xp"} and all(integer(v,0,500) for v in r["reward"].values()),"reward cap")
        need(bounds(r.get("recommended",{})),"recommended preparation")
        need(isinstance(r.get("adaptation_traits",[]),list) and set(r.get("adaptation_traits",[]))<=traits,"unknown adaptation trait")
        species=set(data.get("species",{}))
        need(isinstance(r.get("adaptation_species",[]),list) and set(r.get("adaptation_species",[]))<=species,"unknown adaptation species")
    # Reachability: all prerequisites must resolve to an open root.
    reached=set()
    for _ in regs:reached|={r["id"] for r in regs if set(r["unlock"])<=reached}
    need(reached==regids,"region unlock cycle")
    for e in events:
        need(set(e)<={"id","name","description","stage","regions","weight","choices","puzzle"} and text(e.get("description")) and e.get("stage") in sids and isinstance(e.get("regions"),list) and set(e["regions"])<=regids and integer(e.get("weight"),1,20),"invalid event")
        ch=e.get("choices",[]);need(isinstance(ch,list) and 2<=len(ch)<=6,"invalid choice count");seen=set();safe=0
        for a in ch:
            need(isinstance(a,dict) and set(a)<={"id","name","description","cost","chance","requires_classes","classes","traits","safe","success","failure","answer"} and ident(a.get("id")) and a["id"] not in seen and text(a.get("name"),120) and text(a.get("description")) and bounds(a.get("cost",{}),0,5) and integer(a.get("chance"),5,100),"invalid event choice");seen.add(a["id"])
            for k,ids in (("requires_classes",class_ids),("classes",class_ids),("traits",traits)):
                need(isinstance(a.get(k,[]),list) and set(a.get(k,[]))<=ids,"unknown choice "+k)
            for k in ("safe","answer"):
                if k in a:need(type(a[k]) is bool,"invalid flag")
            if a.get("safe"):
                safe+=1;need(not any(a.get("cost",{}).values()) and not a.get("requires_classes") and a["chance"]==100 and "answer" not in a,"safe option must always be possible")
            for outcome in ("success","failure"):
                o=a.get(outcome)
                need(isinstance(o,dict) and set(o)<={"progress","insight","fatigue","discovery","resources"} and integer(o.get("progress",0),0,4) and integer(o.get("insight",0),0,3) and integer(o.get("fatigue",0),-2,3) and bounds(o.get("resources",{}),0,3),"invalid authored outcome")
                if o.get("discovery"):
                    v=o["discovery"];need(isinstance(v,dict) and set(v)=={"kind","label"} and v["kind"] in DISCOVERIES and text(v["label"],120),"invalid discovery record")
        need(safe==1,"one guaranteed no-cost safe choice required")
        p=e.get("puzzle")
        if p:
            need(isinstance(p,dict) and set(p)=={"question","hint","classes"} and text(p["question"]) and text(p["hint"]) and isinstance(p["classes"],list) and set(p["classes"])<=class_ids,"invalid symbolic puzzle")
            need(sum(a.get("answer") is True for a in ch)==1 and sum("answer" in a for a in ch)>=2,"symbolic puzzle needs exactly one answer")
        else:need(not any("answer" in a for a in ch),"answer only for puzzle")
    for rid in regids:
        for sid in sids:need(any(e["stage"]==sid and (not e["regions"] or rid in e["regions"]) for e in events),"missing reachable stage")
    ve=c.get("vehicle_environment",{})
    types={x["id"] for x in data.get("world_rules",{}).get("expedition_vehicles",{}).get("types",[])}
    need(isinstance(ve,dict) and set(ve)<=types and all(isinstance(v,list) and all(text(x,60) for x in v) for v in ve.values()),"unknown vehicle compatibility")

def rows(db,a,kind=KIND):return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind).order_by(Entry.created.desc(),Entry.id)))
def active_rows(db,a):return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND,Entry.data["status"].as_string()=="active")))
def busy_members(db,a):return {id for e in active_rows(db,a) for id in e.data.get("members",[])}
def busy_vehicles(db,a):return {e.data["vehicle"]["id"] for e in active_rows(db,a) if e.data.get("vehicle")}
def owned(db,a,id,kind=KIND):
    e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=kind:raise HTTPException(404,"Expedition journey not found")
    return e
def lock():
    from .arena import lock as l
    return l
def regions_completed(db,a):return {e.data["region"] for e in rows(db,a) if e.data.get("status")=="complete"}
def region_progress(db,a): 
    out={}
    for e in rows(db,a):
        d=e.data;r=out.setdefault(d.get("region"),{"completed":0,"attempts":0,"best_progress":0,"discoveries":0})
        if d["status"] in ("complete","failed"):r["attempts"]+=1;r["best_progress"]=max(r["best_progress"],d.get("progress",0))
        if d["status"]=="complete":r["completed"]+=1;r["discoveries"]+=len(d.get("discoveries",[]))
    return out

def capacity(c,team,vehicle=None):return min(80,c.get("base_capacity",26)+c.get("per_member_capacity",2)*len(team)+(vehicle or {}).get("capacity",0))
def recommendation(c,region,team,vehicle=None):
    cap=capacity(c,team,vehicle);p={k:clamp(region.get("recommended",{}).get(k,0),0,r["max"]) for k,r in keyed(c,"resources").items()}
    while sum(p.values())>cap:
        k=max(p,key=lambda k:(p[k],k));p[k]-=1
    return p
def supplies(c,values,cap):
    need(isinstance(values,dict) and set(values)<=set(keyed(c,"resources")),"unknown supply type")
    out={k:values.get(k,0) for k in keyed(c,"resources")}
    need(all(integer(v,0,keyed(c,"resources")[k]["max"]) for k,v in out.items()) and sum(out.values())<=cap,"preparation capacity exceeded")
    return out
def profile_snapshot(c):
    st=c.state if hasattr(c,"state") else c["state"];id=c.id if hasattr(c,"id") else c["id"];name=c.name if hasattr(c,"name") else c["name"]
    return {"id":id,"name":name,"class":st["archetype"],"level":int(st["level"]),"rank":int(st["rank"]),"traits":list(st.get("traits",[]))[:12],"species":st.get("faction_id",""),"gear":min(3,len(st.get("equipment",{})))}
def vehicle_snapshot(db,a,id,region,c):
    if not id:return None
    from . import expedition_vehicles as v
    e=v.owned(db,a,id);v.available(db,a,e);config=v.required_config();s=v.stats(e.data,config)
    envs=c.get("vehicle_environment",{}).get(e.data["type"],[])
    compatible=region["environment"] in envs or not envs
    return {"id":e.id,"name":e.data["name"],"type":e.data["type"],"capacity":min(10,s["cargo"]//12) if compatible else min(3,s["cargo"]//25),"efficiency":min(2,s["maneuver"]//35) if compatible else 0,"reliability":min(100,s["durability"]),"compatible":compatible}
def chosen_event(c,region,stage,seed):
    candidates=[e for e in c["events"] if e["stage"]==stage and (not e["regions"] or region["id"] in e["regions"])]
    return copy.deepcopy(random.Random((seed<<9)^sum(ord(x) for x in stage)).choices(candidates,[e["weight"] for e in candidates],k=1)[0])
def initial(c,region,party,prep,seed,vehicle=None,production=None):
    out={"version":VERSION,"region":region["id"],"name":region["name"],"region_snapshot":copy.deepcopy(region),"members":[x["id"] for x in party],"party":copy.deepcopy(party),"vehicle":copy.deepcopy(vehicle),"seed":seed,"status":"active","stage":0,"stages":copy.deepcopy(c["stages"]),"itinerary":[chosen_event(c,region,x["id"],seed) for x in c["stages"]],"resource_max":{k:x["max"] for k,x in keyed(c,"resources").items()},"initial_supplies":copy.deepcopy(prep),"supplies":copy.deepcopy(prep),"capacity":capacity(c,party,vehicle),"progress":0,"insight":0,"fatigue":0,"discoveries":[],"history":[],"reward":None,"revision":0,"started":0,"closed":None}
    from . import production_rules as prod
    if prod.cfg():out["production"]=prod.initial(prod.cfg(),region["id"],party,seed,production)
    return out
def event(s):return s["itinerary"][s["stage"]] if s["stage"]<len(s["itinerary"]) else None
def legal(s,a):
    return all(s["supplies"].get(k,0)>=v for k,v in a.get("cost",{}).items()) and (not a.get("requires_classes") or bool(set(a["requires_classes"])&{p["class"] for p in s["party"]}))
def bonus(s,a):
    if a.get("safe") or "answer" in a:return 0
    party=s["party"];class_hit=any(p["class"] in a.get("classes",[]) for p in party);tr=set(a.get("traits",[]))
    trait_bonus=min(12,6*sum(bool(tr&set(p["traits"])) for p in party))
    rank=min(6,round(sum(p["rank"] for p in party)/len(party)))
    power=min(6,round(sum(p["level"] for p in party)/len(party)/20))
    gear=min(3,sum(p["gear"] for p in party))
    adaptation=int(any(set(s["region_snapshot"].get("adaptation_traits",[]))&set(p["traits"]) or p["species"] in s["region_snapshot"].get("adaptation_species",[]) for p in party))*4
    env=s["region_snapshot"]["environment"];protection=3 if env in ("desert","cold","mountain","forest","submerged") and s["supplies"].get("protection",0)>=2 else 0
    v=s.get("vehicle") or {}
    vehicle=min(5,v.get("reliability",0)//20) if v.get("compatible") else 0
    return min(28,12*class_hit+trait_bonus+rank+power+gear+adaptation+protection+vehicle)-min(12,s["fatigue"]*2)
def chance(s,a):
    if a.get("safe") or "answer" in a:return 100
    return clamp(a["chance"]+bonus(s,a),5,98)
def available(s):return [a for a in event(s)["choices"] if legal(s,a)] if s["status"]=="active" and event(s) else []
def resolve(s,choice_id):
    """Pure state transition; no database, no network, no LLM, deterministic."""
    need(s["status"]=="active" and event(s),"journey already terminal")
    e=event(s);a=next((x for x in available(s) if x["id"]==choice_id),None);need(a,"choice unavailable")
    costs={}
    for k,v in a.get("cost",{}).items():
        # Vehicle efficiency is a finite one-unit discount on travel/return
        # only; declared full cost must be affordable (never unlock hidden choices).
        d=1 if (s.get("vehicle") or {}).get("efficiency",0)>0 and e["stage"] in ("travel","return") and v>0 and not costs else 0
        costs[k]=v-d;s["supplies"][k]-=costs[k]
    p=chance(s,a);roll=random.Random((s["seed"]<<11)^s["stage"]^0xE16).randrange(1,101)
    good=bool(a.get("answer")) if "answer" in a else roll<=p
    o=a["success"] if good else a["failure"]
    s["progress"]=clamp(s["progress"]+o.get("progress",0),0,len(s["stages"])*4)
    s["insight"]=clamp(s["insight"]+o.get("insight",0),0,len(s["stages"])*3)
    s["fatigue"]=clamp(s["fatigue"]+o.get("fatigue",0),0,12)
    gains={}
    for k,v in o.get("resources",{}).items():
        n=min(v,s["resource_max"][k]-s["supplies"][k],max(0,s["capacity"]-sum(s["supplies"].values())))
        s["supplies"][k]+=n;gains[k]=n
    discovery=o.get("discovery")
    if discovery and good:s["discoveries"].append({**copy.deepcopy(discovery),"stage":s["stage"],"event":e["id"]})
    s["history"].append({"stage":s["stage"],"event":e["id"],"event_name":e["name"],"choice":a["id"],"choice_name":a["name"],"success":good,"chance":p,"cost":costs,"gains":gains,"progress":s["progress"],"insight":s["insight"],"fatigue":s["fatigue"],"discovery":copy.deepcopy(discovery) if good else None})
    s["stage"]+=1;s["revision"]+=1
    if s["stage"]>=len(s["stages"]):
        s["status"]="complete" if s["progress"]>=s["region_snapshot"]["target"] else "failed"
        if s.get("production"):
            from .production_rules import ratings
            s["production_ratings"]=ratings(s)
    return s
def auto_step(s):
    choices=available(s);need(choices,"validated event has no available choice")
    def score(a):
        if "answer" in a:return 4.0 if a["answer"] else -2
        p=chance(s,a)/100;g=a["success"];b=a["failure"]
        return p*(g.get("progress",0)+.18*g.get("insight",0)-.12*g.get("fatigue",0))+(1-p)*(b.get("progress",0)+.18*b.get("insight",0)-.12*b.get("fatigue",0))-.17*sum(a.get("cost",{}).values())
    a=max(choices,key=lambda a:(score(a),a["id"]));return resolve(s,a["id"])

def view(e):
    s=e.data;v={k:copy.deepcopy(x) for k,x in s.items() if k not in ("seed","itinerary")}
    if s["status"]=="active":
        ev=event(s);p=ev.get("puzzle")
        v["event"]={k:copy.deepcopy(x) for k,x in ev.items() if k not in ("choices","puzzle","regions","weight")}
        if p:v["event"]["puzzle"]={"question":p["question"],"hint":p["hint"] if any(x["class"] in p["classes"] for x in s["party"]) else None}
        v["event"]["choices"]=[{**{k:copy.deepcopy(x) for k,x in a.items() if k not in ("success","failure","answer","traits","classes","requires_classes","chance")},"available":legal(s,a),"chance":None if "answer" in a else chance(s,a),"requires_classes":a.get("requires_classes",[])} for a in ev["choices"]]
    else:v["event"]=None
    if s.get("production"):
        from .production_rules import ratings
        v["ratings"]=copy.deepcopy(s.get("production_ratings")) or ratings(s)
    return {"id":e.id,**v}
def roster_for(db,a,members,c):
    from .roster import own
    from .expeditions import busy_members as all_busy
    need(isinstance(members,list) and 1<=len(members)<=c.get("max_team",5) and len(members)==len(set(members)),"choose distinct recruits")
    if all_busy(db,a).intersection(members):raise HTTPException(409,"A selected recruit is already assigned")
    roster=[own(db,id,a.id) for id in members]
    if any(x.enemy or x.archived for x in roster):raise HTTPException(422,"Choose available owned recruits")
    return [profile_snapshot(x) for x in roster]
def finish(db,a,e,s):
    if s["reward"] is not None or s["status"] not in ("complete","failed","cancelled"):return
    s["closed"]=now()
    if s["status"]!="complete":s["reward"]={"promotion":0,"training":0,"xp":0,"artifact":None};return
    db.refresh(a)
    from .discovery_museum import discover_artifact,record_event
    from .expedition_identity import record_journey,record_discovery
    from .rpg import add_xp
    first=s["region"] not in regions_completed(db,a)
    # Repeat expeditions are useful but lesser receipts; no runaway reward multiplier.
    r={k:min(500,round(v*(1 if first else .6))) for k,v in s["region_snapshot"]["reward"].items()}
    a.points+=r["promotion"];a.training+=r["training"]
    for id in s["members"]:
        ch=db.get(Character,id)
        if ch and ch.owner==a.id and not ch.deleted:
            st=copy.deepcopy(ch.state);add_xp(st,r["xp"]);ch.state=st;ch.level=st["level"]
    quality=clamp(1+s["insight"]//5+int(s["progress"]>=s["region_snapshot"]["target"]+5),1,6)
    artifact=discover_artifact(db,a,e.id,s["region"],s["members"],s["seed"],quality,"digital_record")
    r["artifact"]=artifact;r["first_clear"]=first;s["reward"]=r
    if first:
        record_event(db,a,origin=e.id+":region",kind="region_discovered",region=s["region"],participants=s["members"],label=s["name"])
        record_discovery(db,a,e.id+":region",s["members"],"region_discovered",s["name"],s["region"])
    record_event(db,a,origin=e.id+":completed",kind="expedition_completed",region=s["region"],participants=s["members"],label=s["name"])
    for i,x in enumerate(s["discoveries"]):record_event(db,a,origin=e.id+":"+str(i),kind=x["kind"],region=s["region"],participants=s["members"],label=x["label"])
    if s.get("production"):
        from .production_rules import on_complete
        on_complete(db,a,e,s)
    if read('carnival_identity',{}).get('enabled'):
        from .carnival_identity import record_tour
        record_tour(db,a,e.id,s['members'],s['name'],min(100,round(100*s['progress']/(len(s['stages'])*4))),s['region'])
    record_journey(db,a,e.id,s["members"],s["region"],True,([artifact["name"]] if not artifact.get("id") else [])+[d["label"] for d in s["discoveries"] if d["kind"] not in ("hazard_overcome","inscription_deciphered")],[d["label"] for d in s["discoveries"] if d["kind"]=="hazard_overcome"],[d["label"] for d in s["discoveries"] if d["kind"]=="inscription_deciphered"])
class Start(BaseModel):
    model_config=ConfigDict(extra="forbid")
    region:str=Field(max_length=100);members:list[str]=Field(min_length=1,max_length=5);supplies:dict[str,int]|None=None;vehicle_id:str|None=None;auto:bool=False;production:dict|None=None
class Choice(BaseModel):
    model_config=ConfigDict(extra="forbid")
    choice:str=Field(max_length=100);revision:int=Field(ge=0,le=12)
class Preset(BaseModel):
    model_config=ConfigDict(extra="forbid")
    name:str=Field(min_length=1,max_length=100);region:str=Field(max_length=100);members:list[str]=Field(min_length=1,max_length=5);supplies:dict[str,int];vehicle_id:str|None=None;production:dict|None=None
@router.get("")
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();c=cfg();cleared=regions_completed(db,a);p=region_progress(db,a)
    from . import production_rules as prod
    production={**prod.cfg(),"studio_levels":prod.studio_levels(db,a)} if prod.cfg() else None
    return {**({"production":production} if production else {}),"resources":c["resources"],"stages":c["stages"],"regions":[{**r,"unlocked":set(r["unlock"])<=cleared or bool(production and prod.archive_unlocked(db,a,r["id"])),"auto_unlocked":r["id"] in cleared,"progress":p.get(r["id"],{"completed":0,"attempts":0,"best_progress":0,"discoveries":0})} for r in c["regions"]],"active":[view(e) for e in rows(db,a) if e.data["status"]=="active"],"history":[view(e) for e in rows(db,a) if e.data["status"]!="active"][:c.get("max_history",500)],"presets":[{"id":e.id,**e.data} for e in rows(db,a,PRESET)],"max_active":c.get("max_active",3),"max_team":c.get("max_team",5),"base_capacity":c.get("base_capacity",26),"per_member_capacity":c.get("per_member_capacity",2),"history_limit":c.get("max_history",500),"history_count":len(rows(db,a))}
@router.post("/prepare")
def prepare(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();c=cfg();r=keyed(c,"regions").get(b.region)
    if not r:raise HTTPException(404,"Unknown expedition region")
    try:
        party=roster_for(db,a,b.members,c);v=vehicle_snapshot(db,a,b.vehicle_id,r,c);cap=capacity(c,party,v)
        from . import production_rules as prod
        if prod.cfg():prod.prepare(db,a,r["id"],party,b.production)
        elif b.production is not None:raise ValueError("Production system unavailable")
        return {"capacity":cap,"recommended":recommendation(c,r,party,v),"vehicle":v,"party":party}
    except ValueError as ex:raise HTTPException(422,str(ex))
@router.post("")
def start(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();c=cfg();r=keyed(c,"regions").get(b.region)
    if not r:raise HTTPException(404,"Unknown expedition region")
    with lock(),gear_lock:
        try:
            cleared=regions_completed(db,a)
            from . import production_rules as prod
            if not (set(r["unlock"])<=cleared or prod.archive_unlocked(db,a,r["id"])):raise HTTPException(409,"Complete prerequisite expeditions first")
            if b.auto and r["id"] not in cleared:raise HTTPException(409,"Complete this region interactively before automation")
            if len(active_rows(db,a))>=c.get("max_active",3):raise HTTPException(409,"Expedition journey slots occupied")
            if len(rows(db,a))>=c.get("max_history",500):raise HTTPException(409,"Expedition archive full; preserve first clears and prune older reports before starting")
            party=roster_for(db,a,b.members,c);v=vehicle_snapshot(db,a,b.vehicle_id,r,c);prep=supplies(c,b.supplies if b.supplies is not None else recommendation(c,r,party,v),capacity(c,party,v))
            from . import production_rules as prod
            if not prod.cfg() and b.production is not None:raise ValueError("Production system unavailable")
            plan=prod.prepare(db,a,r["id"],party,b.production) if prod.cfg() else None
            s=initial(c,r,party,prep,secrets.randbelow(2**31),v,plan);s["started"]=now();e=Entry(id=uid(),owner=a.id,kind=KIND,name=r["name"],data=s);db.add(e);db.flush()
            if b.auto:
                for _ in s["stages"]:
                    if s["status"]!="active":break
                    auto_step(s)
                finish(db,a,e,s)
            e.data=copy.deepcopy(s);db.commit();return view(e)
        except ValueError as ex:db.rollback();raise HTTPException(422,str(ex))
@router.get("/{id}")
def detail(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();return view(owned(db,a,id))
@router.post("/{id}/choose")
def choose(id:str,b:Choice,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with lock(),gear_lock:
        e=owned(db,a,id);db.refresh(e);s=copy.deepcopy(e.data)
        if s["status"]!="active":return view(e) # terminal receipt, no repeat award
        if b.revision!=s["revision"]:raise HTTPException(409,"Expedition journey changed; reload")
        try:resolve(s,b.choice);finish(db,a,e,s);e.data=s;db.commit();return view(e)
        except ValueError as ex:db.rollback();raise HTTPException(422,str(ex))
@router.post("/{id}/cancel")
def cancel(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with lock(),gear_lock:
        e=owned(db,a,id);db.refresh(e)
        if e.data["status"]!="active":return view(e)
        s=copy.deepcopy(e.data);s["status"]="cancelled";s["revision"]+=1;finish(db,a,e,s);e.data=s;db.commit();return view(e)
@router.post("/presets/save")
def preset(b:Preset,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();c=cfg();r=keyed(c,"regions").get(b.region)
    if not r:raise HTTPException(404,"Unknown expedition region")
    with lock(),gear_lock:
        try:
            if len(rows(db,a,PRESET))>=c.get("max_presets",12):raise HTTPException(409,"Preset limit reached")
            from .roster import own
            need(len(set(b.members))==len(b.members),"duplicate preset member")
            party=[profile_snapshot(own(db,id,a.id)) for id in b.members];v=vehicle_snapshot(db,a,b.vehicle_id,r,c)
            from . import production_rules as prod
            s=b.model_dump();s.pop("production",None)
            if prod.cfg():s["production"]=prod.choices(prod.cfg(),r["id"],party,b.production)
            elif b.production is not None:raise ValueError("Production system unavailable")
            s["supplies"]=supplies(c,b.supplies,capacity(c,party,v));e=Entry(owner=a.id,kind=PRESET,name=b.name,data=s);db.add(e);db.commit();return {"id":e.id,**e.data}
        except ValueError as ex:db.rollback();raise HTTPException(422,str(ex))
@router.delete("/presets/{id}")
def delete_preset(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with lock(),gear_lock:
        e=owned(db,a,id,PRESET);db.delete(e);db.commit();return {"deleted":id}

@router.post("/history/prune")
def prune_history(db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with lock(),gear_lock:
        terminal=[e for e in rows(db,a) if e.data["status"]!="active"]
        first={}
        for e in reversed(terminal):
            if e.data["status"]=="complete":first.setdefault(e.data["region"],e.id)
        keep={e.id for e in terminal[:100]}|set(first.values());removed=0
        for e in terminal:
            if e.id not in keep:db.delete(e);removed+=1
        db.commit();return {"removed":removed,"retained":len(terminal)-removed}

def portable_data(kind,d,character_ids,entry_ids=None,config_override=None):
    """Strict bounded snapshot. Reconstruct actual itinerary/choices from
    canonical configuration and persisted seed; do not restore arbitrary
    reward eligibility or unvalidated outcome definitions."""
    c=cfg() if config_override is None else config_override;need(c.get("enabled") and isinstance(d,dict),"journeys unavailable")
    region=keyed(c,"regions").get(d.get("region"));need(region,"unknown region")
    members=d.get("members");need(isinstance(members,list) and 1<=len(members)<=c.get("max_team",5) and len(members)==len(set(members)) and all(text(x,100) for x in members),"invalid members")
    if kind==PRESET:
        from . import production_rules as prod
        keys={"name","region","members","supplies","vehicle_id"}|({"production"} if prod.cfg() else set())
        if prod.cfg():prod.choices(prod.cfg(),region["id"],members,d.get("production"))
        need(set(members)<=character_ids and set(d)<=keys and text(d.get("name"),100),"invalid preset")
        v=d.get("vehicle_id");need(v is None or text(v,100) and (entry_ids is None or v in entry_ids),"invalid preset vehicle")
        supplies(c,d.get("supplies"),min(80,c["base_capacity"]+c["per_member_capacity"]*len(members)+(10 if v else 0)));return copy.deepcopy(d)
    need(kind==KIND and d.get("version")==VERSION and d.get("status") in STATES and integer(d.get("seed"),0,2**31-1),"invalid journey snapshot")
    status=d["status"];need(status!="active" or set(members)<=character_ids,"active member missing")
    party=d.get("party");need(isinstance(party,list) and len(party)==len(members) and [p.get("id") for p in party]==members,"invalid frozen party")
    class_ids={x["id"] for x in read("classes",[])}
    from .individualization import definitions
    trait_ids=set(definitions(include_excluded=True))
    for p in party:
        need(isinstance(p,dict) and set(p)=={"id","name","class","level","rank","traits","species","gear"} and text(p["name"],200) and p["class"] in class_ids and integer(p["level"],1,1000) and integer(p["rank"],1,12) and isinstance(p["traits"],list) and len(p["traits"])<=12 and set(p["traits"])<=trait_ids and isinstance(p["species"],str) and len(p["species"])<=100 and integer(p["gear"],0,3),"invalid party snapshot")
    vehicle=d.get("vehicle")
    if vehicle is not None:
        need(isinstance(vehicle,dict) and set(vehicle)=={"id","name","type","capacity","efficiency","reliability","compatible"} and text(vehicle["id"],100) and text(vehicle["name"],100) and text(vehicle["type"],100) and integer(vehicle["capacity"],0,10) and integer(vehicle["efficiency"],0,2) and integer(vehicle["reliability"],0,100) and type(vehicle["compatible"]) is bool and (status!="active" or entry_ids is None or vehicle["id"] in entry_ids),"invalid vehicle snapshot")
    from . import production_rules as prod
    plan=prod.replay_selection(prod.cfg(),region["id"],party,d["seed"],d.get("production")) if prod.cfg() else None
    need(prod.cfg() or "production" not in d,"production system unavailable")
    prep=supplies(c,d.get("initial_supplies"),capacity(c,party,vehicle));s=initial(c,region,party,prep,d["seed"],vehicle,{k:plan[k] for k in ("studio","slot","technical","studio_level")} if plan else None)
    history=d.get("history");need(isinstance(history,list) and len(history)<=len(s["stages"]),"invalid history length")
    for h in history:
        need(isinstance(h,dict) and h.get("event")==event(s)["id"],"event history mismatch");resolve(s,h.get("choice"))
    need(s["status"]==status or status=="cancelled" and s["status"]=="active","invalid terminal record")
    if status=="cancelled":s["status"]="cancelled";s["revision"]+=1
    if "production_ratings" in s:
        need(s["production_ratings"]==d.get("production_ratings"),"changed production ratings")
    for k in ("supplies","progress","insight","fatigue","stage","revision","discoveries","history"):need(s[k]==d.get(k),"journey history replay mismatch: "+k)
    for k in ("started","closed"):
        v=d.get(k);need(v is None and k=="closed" or type(v) in (float,int) and math.isfinite(v) and 0<=v<=4102444800,"invalid timestamp");s[k]=v
    reward=d.get("reward")
    if status=="active":need(reward is None and s["closed"] is None,"active journey paid")
    else:
        need(isinstance(reward,dict) and set(reward)<={"promotion","training","xp","artifact","first_clear"} and all(integer(reward.get(k),0,500) for k in ("promotion","training","xp")) and s["closed"] is not None,"invalid terminal receipt")
        artifact=reward.get("artifact")
        if status=="complete":need(isinstance(artifact,dict) and set(artifact)=={"id","category","name"} and text(artifact.get("name"),200) and ((artifact.get("id") is None and artifact.get("category") is None) or text(artifact.get("id"),100) and text(artifact.get("category"),100)),"invalid discovery receipt")
        else:need(not artifact and not any(reward[k] for k in ("promotion","training","xp")),"failed journey must not pay")
        s["reward"]=copy.deepcopy(reward)
    return s
