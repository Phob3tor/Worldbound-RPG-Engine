"""Optional compact profile-local base economy; no daily login obligation.

Production is accrued with bounded integer micro-units and a server-clock
checkpoint. Each mutation settles the prior immutable rate snapshot first;
claims transfer whole units to the existing workshop wallet under gear_lock.
"""
from __future__ import annotations
import copy,math,re
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .content import read,ranks,classes,ATTRS
from .db import Account,Character,Entry,get_db,now,uid
from .gear_rules import gear_lock,material_definitions,MATERIAL_CAP

router=APIRouter(prefix="/api/settlement")
KIND="settlement"
SCALE=1_000_000
HOUR_MS=3_600_000
EFFECT_CAPS={"production_bonus":.35,"craft_duration":.25,"expedition_duration":.25,"training_cost":.20}
EFFECT_LABELS={"production_bonus":"Production bonus","craft_duration":"Reduced crafting duration","expedition_duration":"Reduced expedition duration","training_cost":"Reduced attribute training cost"}
_ID=re.compile(r"^[a-z][a-z0-9_]{1,63}$")
MAX_HISTORY=50

def configuration():
    cfg=read("settlement",{})
    return cfg if isinstance(cfg,dict) and cfg.get("enabled") is True else None
def require():
    cfg=configuration()
    if not cfg:raise HTTPException(404,"Settlement is not enabled for this module")
    return cfg
def definitions(cfg):return {b["id"]:b for b in cfg["buildings"]}
def validate(data):
    """Registry-time validation; only authored materials/classes/attributes."""
    cfg=data.get("settlement")
    if cfg is None or isinstance(cfg,dict) and cfg.get("enabled") is False:
        if any(r.get("settlement_requirement") for r in data.get("world_rules",{}).get("expeditions",[])):raise ValueError("Settlement: gated expedition without enabled base")
        return
    def need(ok,msg):
        if not ok:raise ValueError("Settlement: "+msg)
    def integer(v,lo,hi):return type(v) is int and lo<=v<=hi
    def finite(v,lo,hi):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
    def string(v,limit):return isinstance(v,str) and 0<len(v)<=limit
    need(isinstance(cfg,dict) and cfg.get("enabled") is True,"invalid config")
    need(string(cfg.get("name"),100) and string(cfg.get("description"),2000),"name/description")
    cap=cfg.get("offline_cap_hours",24);need(integer(cap,1,72),"offline cap")
    buildings=cfg.get("buildings");need(isinstance(buildings,list) and 1<=len(buildings)<=40,"building list")
    ids=set();materials={x["id"] for x in material_definitions(data.get("gear_rules",{}))}
    attrs=data.get("character_rules",{}).get("attributes",[])
    attrs={x["id"] for x in attrs} if isinstance(attrs,list) and attrs and isinstance(attrs[0],dict) else set(attrs)
    if not attrs:attrs={"vitality","endurance","strength","dexterity","intelligence","perception","agility","willpower"}
    cs={x["id"] for x in data.get("classes",[])}
    for b in buildings:
        need(isinstance(b,dict) and isinstance(b.get("id"),str) and _ID.fullmatch(b["id"]) and b["id"] not in ids,"invalid/duplicate building ID")
        ids.add(b["id"]);need(all(string(b.get(k),2000 if k!="name" else 100) for k in ("name","description","art_prompt")),"building texts")
        need(integer(b.get("max_level"),1,10) and integer(b.get("initial_level"),0,b["max_level"]),"building levels")
        need(integer(b.get("assignment_capacity"),0,3),"assignment capacity")
        need(isinstance(b.get("preferred_classes"),list) and set(b["preferred_classes"])<=cs,"preferred classes")
        need(b.get("attribute") in attrs,"unknown assignment attribute")
        p=b.get("production");need(isinstance(p,dict) and set(p)<=materials and all(finite(v,.01,100) for v in p.values()),"production materials/rate")
        cost=b.get("cost");need(isinstance(cost,dict) and set(cost)<={"materials","training","promotion"},"building cost")
        cm=cost.get("materials",{});need(isinstance(cm,dict) and set(cm)<=materials and all(integer(v,0,10000) for v in cm.values()),"cost materials")
        need(all(integer(cost.get(k,0),0,10000) for k in ("training","promotion")),"cost points")
        need(any(cm.values()) or cost.get("training") or cost.get("promotion"),"free upgrade")
        effects=b.get("effects",{});need(isinstance(effects,dict) and all(k in EFFECT_CAPS and finite(v,0,EFFECT_CAPS[k]) for k,v in effects.items()),"building effect")
        req=b.get("requirements",{});need(isinstance(req,dict),"requirements")
        for k,r in req.items():need(isinstance(k,str) and isinstance(r,dict) and set(r)=={"base","every"} and integer(r["base"],1,10) and integer(r["every"],0,10),"requirement formula")
    defs=definitions(cfg)
    # Reachability check simulates all purchases from initial levels. Detect
    # impossible cyclic chains, including at the later levels.
    for b in buildings:
        for id,r in b["requirements"].items():
            need(id in ids and id!=b["id"],"invalid requirement building")
            need(req_level(r,b["max_level"])<=defs[id]["max_level"],"requirement impossible")
    levels={b["id"]:b["initial_level"] for b in buildings}
    need(all(not b["initial_level"] or all(levels[k]>=req_level(r,b["initial_level"]) for k,r in b["requirements"].items()) for b in buildings),"initial prerequisites not met")
    for _ in range(sum(b["max_level"] for b in buildings)):
        for b in buildings:
            target=levels[b["id"]]+1
            if target<=b["max_level"] and all(levels[k]>=req_level(r,target) for k,r in b["requirements"].items()):levels[b["id"]]=target
    need(all(levels[b["id"]]==b["max_level"] for b in buildings),"cyclic/unreachable upgrades")
    need(any(b["initial_level"] and b["production"] for b in buildings),"no starter production")
    for route in data.get("world_rules",{}).get("expeditions",[]):
        gate=route.get("settlement_requirement")
        if gate is not None:
            need(isinstance(gate,dict) and set(gate)=={"building","level"} and gate.get("building") in ids and integer(gate.get("level"),1,defs[gate["building"]]["max_level"]),"invalid expedition requirement")

def req_level(formula,target):
    return formula["base"]+((target-1)//formula["every"] if formula["every"] else 0)
def capacity(b,level):return min(b["assignment_capacity"],(level+1)//2)
def row_for(db,a):return db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND))
def tick(clock=None):return max(0,int((now() if clock is None else clock)*1000))
def effect_for(cfg,levels,kind):
    return round(min(EFFECT_CAPS.get(kind,0),sum(b.get("effects",{}).get(kind,0)*levels.get(b["id"],0) for b in cfg["buildings"])),6)
def effect(db,a,kind):
    cfg=configuration()
    if not cfg or kind not in EFFECT_CAPS:return 0
    e=row_for(db,a);levels=e.data["levels"] if e else {b["id"]:b["initial_level"] for b in cfg["buildings"]}
    return effect_for(cfg,levels,kind)
def requirement_met(db,a,requirement):
    if not requirement:return True
    cfg=configuration()
    if not cfg:return False
    e=row_for(db,a);levels=e.data["levels"] if e else {b["id"]:b["initial_level"] for b in cfg["buildings"]}
    return levels.get(requirement.get("building"),0)>=requirement.get("level",1)
def duration_with_discount(seconds,discount):
    return max(1,math.ceil(seconds*(1-discount)-1e-8)) if seconds else 0
def validate_discount(kind,value):
    if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=EFFECT_CAPS[kind] or value and not configuration():
        raise ValueError("Invalid settlement modifier")
    return value

def assigned_characters(db,a,ids):
    if not ids:return []
    chars={c.id:c for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids),Character.enemy==False,Character.archived==False,Character.deleted==False))}
    return [chars[id] for id in ids if id in chars]
def efficiency(c,b,level):
    from .rpg import primary
    from .individualization import aggregate_effects,effective_potential,GRADES
    s=c.state;a=b["attribute"];p=primary(s);traits=aggregate_effects(s);potential=effective_potential(s).get(a,"C")
    max_level=max(v["max_level"] for v in ranks().values())
    parts={"base":.25,"class":.24 if c.archetype in b["preferred_classes"] else .04,
           "level":.18*min(1,c.level/max_level),"attribute":.16*min(1,max(0,p.get(a,0))/250),
           "trait":max(-.08,min(.08,.4*traits.get("expedition_reward",0)+.3*traits.get("attribute:"+a,0)+.2*traits.get("xp",0))),
           "potential":.10*GRADES.index(potential)/max(1,len(GRADES)-1),"building":.07*level/b["max_level"]}
    return round(max(.25,min(1,sum(parts.values()))),4),{k:round(v,4) for k,v in parts.items()}

def recompute_rates(db,a,d,cfg):
    rates={};bonus=effect_for(cfg,d["levels"],"production_bonus")
    for b in cfg["buildings"]:
        id=b["id"];level=d["levels"][id]
        if level<=0:rates[id]={};continue
        chars=assigned_characters(db,a,d["assignments"][id])
        # Snapshot one worker per ID; deleted/archived/cross-owner never count.
        d["assignments"][id]=[c.id for c in chars][:capacity(b,level)]
        scores=sum(efficiency(c,b,level)[0] for c in chars)
        multiplier=(1+min(.65,.30*scores))*(1+bonus)
        rates[id]={k:round(v*level*multiplier*SCALE) for k,v in b["production"].items()}
    d["rates"]=rates

def initial(db,a,cfg,clock):
    d={"version":1,"origin":uid(),"levels":{b["id"]:b["initial_level"] for b in cfg["buildings"]},
       "assignments":{b["id"]:[] for b in cfg["buildings"]},"pending":{b["id"]:{} for b in cfg["buildings"]},
       "rates":{},"last_tick":min(tick(clock),tick(a.created or clock)),"last_claim":None,"history":[]}
    recompute_rates(db,a,d,cfg);return d

def maximum_rate(b,material,level=None):
    return math.ceil(b["production"].get(material,0)*(b["max_level"] if level is None else level)*1.65*(1+EFFECT_CAPS["production_bonus"])*SCALE)
def advance(d,cfg,clock):
    """Pure bounded micro-unit checkpoint; backwards clocks never create time."""
    t=tick(clock);elapsed=min(cfg.get("offline_cap_hours",24)*HOUR_MS,max(0,t-d["last_tick"]))
    defs=definitions(cfg)
    for id,rates in d["rates"].items():
        p=d["pending"][id]
        for k,rate in rates.items():
            cap=maximum_rate(defs[id],k,d["levels"][id])*cfg.get("offline_cap_hours",24)
            p[k]=min(cap,p.get(k,0)+rate*elapsed//HOUR_MS)
    d["last_tick"]=max(d["last_tick"],t)
    return d

def state(db,a,cfg,clock):
    e=row_for(db,a);d=copy.deepcopy(e.data) if e else initial(db,a,cfg,clock)
    return e,advance(d,cfg,clock)

def busy_members(db,a):
    if not configuration():return set()
    e=row_for(db,a)
    if not e:return set()
    return {i for ids in e.data["assignments"].values() for i in ids}
def assert_available(db,a,ids):
    if ids and busy_members(db,a).intersection(ids):raise HTTPException(409,"A selected recruit is assigned to settlement work; release them first.")
def activity_busy(db,a):
    from .expeditions import expedition_busy,battle_busy
    from .farming import farm_busy
    from .rivalries import busy_members as rivalries_busy
    return expedition_busy(db,a)|battle_busy(db,a)|farm_busy(db,a)|rivalries_busy(db,a)
def cost_for(b,target):
    base=b["cost"];scale=target*target
    return {"materials":{k:v*scale for k,v in base.get("materials",{}).items() if v},
            "training":base.get("training",0)*scale,"promotion":base.get("promotion",0)*scale}
def missing_cost(balance_,a,cost):
    return [f"{k}: {v-balance_.get(k,0)}" for k,v in cost["materials"].items() if v>balance_.get(k,0)]+([f"TP: {cost['training']-a.training}"] if cost["training"]>a.training else [])+([f"PP: {cost['promotion']-a.points}"] if cost["promotion"]>a.points else [])
def requirements_for(b,target,levels):
    return [{"id":k,"level":req_level(v,target),"met":levels.get(k,0)>=req_level(v,target)} for k,v in b["requirements"].items()]
def whole(p):return {k:n//SCALE for k,n in p.items() if n>=SCALE}
def aggregate(d,key,divisor):
    out={}
    for p in d[key].values():
        for k,n in p.items():out[k]=out.get(k,0)+(n//divisor if key=="pending" else n/divisor)
    return {k:round(n,4) if key=="rates" else n for k,n in out.items() if n>0}
def public_view(db,a,cfg,d,clock,last_action=None):
    from .gear import materials_balance
    from .mission_backgrounds import background_map
    balance_=materials_balance(db,a.id);images=background_map(db,a,keys={"building:"+b["id"] for b in cfg["buildings"]})
    defs=definitions(cfg);out=[]
    for b in cfg["buildings"]:
        id=b["id"];level=d["levels"][id];req=requirements_for(b,min(level+1,b["max_level"]),d["levels"]);cost=cost_for(b,min(level+1,b["max_level"]));missing=missing_cost(balance_,a,cost)
        assigned=[]
        for c in assigned_characters(db,a,d["assignments"][id]):
            eff,parts=efficiency(c,b,level);assigned.append({"id":c.id,"name":c.name,"rank":c.rank,"level":c.level,"archetype":c.archetype,"portrait":c.portrait,"efficiency":eff,"efficiency_breakdown":parts})
        out.append({"id":id,"name":b["name"],"description":b["description"],"level":level,"max_level":b["max_level"],"requirements":req,
                   "cost":cost,"upgrade_available":level<b["max_level"] and all(x["met"] for x in req) and not missing,
                   "missing":missing,"assignment_capacity":capacity(b,level),"max_assignment_capacity":b["assignment_capacity"],
                   "assigned":assigned,"preferred_classes":b["preferred_classes"],"attribute":b["attribute"],
                   "production":{k:round(n/SCALE,4) for k,n in d["rates"][id].items()},"pending":whole(d["pending"][id]),
                   "bonuses":[{"kind":k,"value":round(v*level,4),"next_value":round(v*min(level+1,b["max_level"]),4),"label":EFFECT_LABELS[k]} for k,v in b["effects"].items()],
                   "asset_key":"building:"+id,"image":images.get("building:"+id)})
    return {"enabled":True,"name":cfg["name"],"description":cfg["description"],"clock":clock,"offline_cap_hours":cfg.get("offline_cap_hours",24),
            "materials":balance_,"material_names":{x["id"]:x["name"] for x in material_definitions()},"resource_ids":sorted({k for b in cfg["buildings"] for k in set(b["production"])|set(b["cost"].get("materials",{}))}),"training":a.training,"promotion":a.points,
            "buildings":out,"busy":sorted(activity_busy(db,a)),"assigned_ids":sorted({id for ids in d["assignments"].values() for id in ids}),
            "pending":aggregate(d,"pending",SCALE),"rates":aggregate(d,"rates",SCALE),"last_claim":d["last_claim"],"history":d["history"],"last_action":last_action,
            "effects":{k:effect_for(cfg,d["levels"],k) for k in EFFECT_CAPS}}

def persist(db,a,e,d,action):
    if action:d["history"]=[*d["history"],action][-MAX_HISTORY:]
    if e:e.data=d
    else:db.add(Entry(owner=a.id,kind=KIND,name="Settlement",data=d))
    db.commit()

@router.get("")
def overview(db=Depends(get_db),a:Account=Depends(account)):
    cfg=configuration()
    if not cfg:return {"enabled":False,"buildings":[]}
    with gear_lock:
        clock=now();_,d=state(db,a,cfg,clock)
        return public_view(db,a,cfg,d,clock)

class Upgrade(BaseModel):
    building:str
class Assign(BaseModel):
    building:str
    members:list[str]=Field(default_factory=list,max_length=3)
class Claim(BaseModel):
    building:str|None=None

def find(cfg,id):
    b=definitions(cfg).get(id)
    if not b:raise HTTPException(404,"Unknown settlement building")
    return b
@router.post("/upgrade")
def upgrade(b:Upgrade,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    from .gear import materials_balance,_change_materials
    cfg=require();defn=find(cfg,b.building)
    with lock,gear_lock:
        db.refresh(a);clock=now();e,d=state(db,a,cfg,clock);target=d["levels"][b.building]+1
        if target>defn["max_level"]:raise HTTPException(409,"Building already at maximum level")
        if not all(x["met"] for x in requirements_for(defn,target,d["levels"])):raise HTTPException(409,"Building prerequisites not met")
        cost=cost_for(defn,target)
        if missing_cost(materials_balance(db,a.id),a,cost):raise HTTPException(409,"Insufficient settlement upgrade resources")
        _change_materials(db,a,{k:-v for k,v in cost["materials"].items()});a.training-=cost["training"];a.points-=cost["promotion"]
        d["levels"][b.building]=target;recompute_rates(db,a,d,cfg)
        action={"kind":"upgrade","building":b.building,"level":target,"cost":cost,"at":clock}
        persist(db,a,e,d,action);return public_view(db,a,cfg,d,clock,action)
@router.post("/assign")
def assign(b:Assign,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    cfg=require();defn=find(cfg,b.building)
    with lock,gear_lock:
        db.refresh(a);clock=now();e,d=state(db,a,cfg,clock);level=d["levels"][b.building]
        if len(set(b.members))!=len(b.members) or len(b.members)>capacity(defn,level):raise HTTPException(422,"Assignment capacity exceeded or duplicate recruit")
        if any(id in activity_busy(db,a) for id in b.members):raise HTTPException(409,"A recruit is already fighting or away on an expedition")
        other={id for k,ids in d["assignments"].items() if k!=b.building for id in ids}
        if other.intersection(b.members):raise HTTPException(409,"A recruit is already assigned to another building")
        if len(assigned_characters(db,a,b.members))!=len(b.members):raise HTTPException(422,"Choose owned active recruits")
        d["assignments"][b.building]=b.members;recompute_rates(db,a,d,cfg)
        action={"kind":"assign","building":b.building,"count":len(b.members),"at":clock}
        persist(db,a,e,d,action);return public_view(db,a,cfg,d,clock,action)
@router.post("/claim")
def claim(b:Claim=Claim(),db=Depends(get_db),a:Account=Depends(account)):
    from .gear import materials_balance,_change_materials
    cfg=require()
    if b.building:find(cfg,b.building)
    with gear_lock:
        db.refresh(a);clock=now();e,d=state(db,a,cfg,clock)
        # Keep unaccepted whole units in pending storage if the existing
        # material wallet is full; only consume exactly the credited amount.
        balance_=materials_balance(db,a.id);claimed={}
        for id in ([b.building] if b.building else d["pending"]):
            pending=d["pending"][id]
            for k,n in list(pending.items()):
                amount=min(n//SCALE,max(0,MATERIAL_CAP-balance_.get(k,0)-claimed.get(k,0)))
                if amount:
                    claimed[k]=claimed.get(k,0)+amount;pending[k]-=amount*SCALE
        if claimed:_change_materials(db,a,claimed);d["last_claim"]=clock
        recompute_rates(db,a,d,cfg)
        action={"kind":"claim","building":b.building,"claimed":claimed,"at":clock}
        persist(db,a,e,d,action if claimed else None);return public_view(db,a,cfg,d,clock,action)

def portable_state(d,character_ids,fresh=False):
    """Validate compact state; reset accrued clock on restore, never backfill
    an archived interval twice. Imported pending stock is bounded and may
    travel only into a fresh profile or into an account without a base."""
    cfg=configuration()
    if not cfg or not isinstance(d,dict) or d.get("version")!=1:raise ValueError("Invalid or disabled settlement state")
    defs=definitions(cfg);keys=set(defs)
    origin=d.get("origin");levels=d.get("levels");assign=d.get("assignments");pending=d.get("pending");rates=d.get("rates")
    if not isinstance(origin,str) or not 1<=len(origin)<=100:raise ValueError("Invalid settlement origin")
    if not all(isinstance(v,dict) and set(v)==keys for v in (levels,assign,pending,rates)):raise ValueError("Invalid settlement building map")
    seen=set()
    for id,b in defs.items():
        level=levels[id]
        if type(level) is not int or not b["initial_level"]<=level<=b["max_level"]:raise ValueError("Invalid settlement level")
        if level>b["initial_level"] and not all(x["met"] for x in requirements_for(b,level,levels)):raise ValueError("Invalid settlement prerequisite")
        ids=assign[id]
        if not isinstance(ids,list) or len(ids)>capacity(b,level) or any(not isinstance(i,str) or i not in character_ids or i in seen for i in ids) or len(set(ids))!=len(ids):raise ValueError("Invalid settlement worker")
        seen.update(ids)
        for q,israte in ((pending[id],False),(rates[id],True)):
            if not isinstance(q,dict) or not set(q)<=set(b["production"]):raise ValueError("Invalid settlement material")
            for k,n in q.items():
                cap=maximum_rate(b,k,level)*(1 if israte else cfg.get("offline_cap_hours",24))
                if type(n) is not int or not 0<=n<=cap:raise ValueError("Invalid settlement stock or rate")
                if not level and n:raise ValueError("Unbuilt settlement production")
    lt=d.get("last_tick")
    if type(lt) is not int or not 0<=lt<=tick()+300_000:raise ValueError("Invalid settlement checkpoint")
    lc=d.get("last_claim")
    if lc is not None and (type(lc) not in (int,float) or not math.isfinite(lc) or not 0<=lc<=now()+300):raise ValueError("Invalid settlement claim clock")
    history=d.get("history",[])
    if not isinstance(history,list) or len(history)>MAX_HISTORY:raise ValueError("Invalid settlement history")
    # History is display-only, canonical minimal summary; do not carry arbitrary nested data.
    safe_history=[]
    for h in history:
        if not isinstance(h,dict) or h.get("kind") not in ("upgrade","claim","assign") or type(h.get("at")) not in (float,int) or not math.isfinite(h["at"]):raise ValueError("Invalid settlement event")
        if h.get("building") is not None and h["building"] not in keys:raise ValueError("Invalid settlement event building")
        safe={k:h[k] for k in ("kind","at","building") if k in h}
        if h["kind"]=="upgrade" and h.get("building") in defs and type(h.get("level")) is int and 1<=h["level"]<=defs[h["building"]]["max_level"]:safe["level"]=h["level"]
        if h["kind"]=="assign" and type(h.get("count")) is int and 0<=h["count"]<=3:safe["count"]=h["count"]
        if h["kind"]=="claim":
            claimed=h.get("claimed",{})
            if not isinstance(claimed,dict) or any(k not in {m["id"] for m in material_definitions()} or type(v) is not int or not 0<=v<=MATERIAL_CAP for k,v in claimed.items()):raise ValueError("Invalid settlement claim history")
            safe["claimed"]=claimed
        safe_history.append(safe)
    return {"version":1,"origin":origin,"levels":copy.deepcopy(levels),"assignments":copy.deepcopy(assign),"pending":copy.deepcopy(pending),"rates":copy.deepcopy(rates),"last_tick":lt,"last_claim":lc,"history":safe_history}

def restore_record(db,a,id,canonical,ids,fresh=False):
    if row_for(db,a):raise ValueError("Import settlement into a profile without an existing base")
    cfg=require();d=copy.deepcopy(canonical)
    d["assignments"]={k:[ids[v] for v in members if v in ids] for k,members in d["assignments"].items()}
    # A portable copy receives only persisted stock, never elapsed time since
    # the archive's checkpoint. New profile accrues from restoration onward.
    d["last_tick"]=tick();db.flush();recompute_rates(db,a,d,cfg)
    db.add(Entry(id=ids.get(id,id),owner=a.id,kind=KIND,name="Settlement",data=d))

def export_state(d):
    """Snapshot pending supply at archive creation; no account mutations."""
    cfg=configuration()
    return advance(copy.deepcopy(d),cfg,now()) if cfg else copy.deepcopy(d)
