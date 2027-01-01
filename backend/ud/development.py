"""Optional, abstract RPG growth and cooperative colony mechanics.

Definitions are declarative, not biological simulation. All bonuses are bounded
and all state changes happen in the same account-scoped mutation transaction.
"""
from __future__ import annotations
import copy, math
from datetime import datetime, timezone
from itertools import combinations
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .content import read
from .db import Account,Character,Entry,get_db
from .auth import account
from .gear_rules import gear_lock
from .progression import is_progression

router=APIRouter(prefix="/api")
KIND="colony"
STATS={"hp","attack","defense","initiative"}
MAX_BONUS=.12
CAP=10000

def cfg(data=None):
    if data is not None:return data.get("development",{})
    from .compatibility import _peek
    return _peek("development",{})
def enabled(kind=None):
    c=cfg()
    return bool(c.get("enabled") and (kind is None or c.get(kind,{}).get("enabled")))
def catalog():
    return copy.deepcopy(cfg()) if enabled() else {"enabled":False}
def _check(ok,msg):
    if not ok:raise ValueError(msg)
def _ints(v,lo,hi):return type(v) is int and lo<=v<=hi
def _bonus(b,max_=MAX_BONUS):
    _check(isinstance(b,dict) and set(b)<=STATS and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=max_ for v in b.values()),"Invalid development bonus")
def validate(data):
    c=cfg(data)
    if not c:return
    from .module_registry import keyed
    _check(type(c.get("enabled")) is bool,"Invalid development flag")
    if not c["enabled"]:return
    groups=set(data.get("factions",{}).get("factions",{}));classes={x["id"] for x in data["classes"]}
    def selector(s):
        _check(isinstance(s,dict),"Invalid development selector")
        for key,pool in (("groups",groups),("classes",classes)):
            if key in s:_check(isinstance(s[key],list) and s[key] and len(set(s[key]))==len(s[key]) and set(s[key])<=pool,"Unknown development "+key)
    for k in ("evolution","symbiosis","colonies"):
        v=c.get(k,{})
        _check(isinstance(v,dict) and type(v.get("enabled",False)) is bool,"Invalid "+k+" flag")
    evo=c.get("evolution",{})
    if evo.get("enabled"):
        paths=keyed(evo.get("paths"),"Evolution paths");seen=set()
        for p in paths.values():
            selector(p);nodes=keyed(p.get("nodes"),"Evolution nodes");prior=set()
            _check(len(nodes)<=24,"Too many evolution nodes")
            for n in nodes.values():
                _check(n["id"] not in seen,"Duplicate evolution node")
                requires=n.get("requires",[])
                _check(isinstance(requires,list) and len(set(requires))==len(requires) and set(requires)<=prior,"Evolution cycle or missing prerequisite")
                _check(_ints(n.get("level"),1,200) and _ints(n.get("rank"),1,12) and _ints(n.get("cost"),1,10000),"Invalid evolution gate")
                _bonus(n.get("bonuses"),.08)
                rm=n.get("resource_modifiers",{})
                _check(isinstance(rm,dict) and set(rm)<={"capacity","regeneration"} and all(type(v) in (float,int) and math.isfinite(v) and 0<=v<=.1 for v in rm.values()),"Invalid evolution secondary resource modifier")
                _check(isinstance(n.get("visual_hint"),str) and 0<len(n["visual_hint"])<=400,"Invalid evolution visual")
                prior.add(n["id"]);seen.add(n["id"])
    sym=c.get("symbiosis",{})
    if sym.get("enabled"):
        rules=keyed(sym.get("rules"),"Symbiosis rules")
        for r in rules.values():
            selector(r.get("left"));selector(r.get("right"));_bonus(r.get("bonuses"),.04)
            th=r.get("thresholds")
            _check(isinstance(th,list) and 1<=len(th)<=5 and all(_ints(t,1,1000) for t in th) and sorted(set(th))==th and r.get("max_level")==len(th),"Invalid symbiosis thresholds")
    co=c.get("colonies",{})
    if co.get("enabled"):
        _check(_ints(co.get("max_colonies"),1,20) and _ints(co.get("max_members"),2,24) and _ints(co.get("max_level"),1,20),"Invalid colony limits")
        for s in keyed(co.get("specializations"),"Colony specializations").values():
            _bonus(s.get("bonus"),.03);_check(_ints(s.get("production"),1,100),"Invalid colony production")
        for r in keyed(co.get("research"),"Colony research").values():
            _bonus(r.get("bonuses"),.02)
            _check(_ints(r.get("cost"),1,CAP) and _ints(r.get("min_level"),1,co["max_level"]),"Invalid colony research")
def _matches(s,spec):
    return (not spec.get("groups") or (s.get("faction_id") or s.get("faction")) in spec["groups"]) and (not spec.get("classes") or s.get("archetype") in spec["classes"])
def _paths(s):
    if not enabled("evolution"):return []
    return [p for p in cfg().get("evolution",{}).get("paths",[]) if _matches(s,p)]
def _node_reason(s,p,n,chosen,learned):
    if chosen and chosen!=p["id"]:return "Another evolution path is selected"
    if n["id"] in learned:return "Already unlocked"
    if not set(n.get("requires",[]))<=learned:return "Prerequisite missing"
    if s.get("level",1)<n["level"] or s.get("rank",1)<n["rank"]:return "Level or rank requirement"
    return ""
def validate_state(s):
    e=s.get("evolution")
    if e is None:return
    _check(enabled("evolution") and isinstance(e,dict) and set(e)=={"path","nodes"},"Evolution unavailable")
    path=next((p for p in _paths(s) if p["id"]==e["path"]),None)
    _check(path is not None and isinstance(e["nodes"],list) and 1<=len(e["nodes"])<=24 and all(isinstance(n,str) and 1<=len(n)<=100 for n in e["nodes"]) and len(set(e["nodes"]))==len(e["nodes"]),"Invalid evolution path")
    mapping={n["id"]:n for n in path["nodes"]};learned=set()
    for id_ in e["nodes"]:
        _check(id_ in mapping and not _node_reason(s,path,mapping[id_],e["path"],learned),"Invalid evolution node")
        learned.add(id_)
def unlock_state(s,node_id):
    validate_state(s);e=s.get("evolution",{});learned=set(e.get("nodes",[]))
    for p in _paths(s):
        for n in p["nodes"]:
            if n["id"]!=node_id:continue
            reason=_node_reason(s,p,n,e.get("path"),learned)
            if reason:raise ValueError(reason)
            s["evolution"]={"path":p["id"],"nodes":[*e.get("nodes",[]),node_id]}
            return n["cost"]
    raise ValueError("Unknown or incompatible evolution node")
def reconcile(s):
    if not s.get("evolution"):return
    e=s.pop("evolution")
    for node in e.get("nodes",[]):
        try:unlock_state(s,node)
        except ValueError:pass
def bonuses(s,level=None,rank=None):
    e=s.get("evolution")
    if not e:return {}
    out={};learned=set()
    for p in _paths(s):
        if p["id"]!=e["path"]:continue
        for n in p["nodes"]:
            if n["id"] in e["nodes"] and not _node_reason({**s,"level":level or s["level"],"rank":rank or s["rank"]},p,n,e["path"],learned):
                learned.add(n["id"])
                for k,v in n["bonuses"].items():out[k]=min(MAX_BONUS,out.get(k,0)+v)
    return out
def apply_stats(stats,s,level=None,rank=None):
    if not s.get("evolution"):return
    for k,v in bonuses(s,level,rank).items():
        if k in stats:stats[k]=round(stats[k]*(1+v))
def evolution_view(s,training,free=False):
    e=s.get("evolution",{});learned=set(e.get("nodes",[]))
    paths=[]
    for p in _paths(s):
        nodes=[]
        for n in p["nodes"]:
            reason=_node_reason(s,p,n,e.get("path"),learned)
            cost=0 if free else n["cost"]
            if not reason and training<cost:reason="Not enough training points"
            nodes.append({**n,"cost":cost,"unlocked":n["id"] in learned,"available":not reason,"reason":reason})
        paths.append({**p,"nodes":nodes})
    return {"enabled":enabled("evolution"),"path":e.get("path"),"nodes":e.get("nodes",[]),"paths":paths,"training":training,"bonuses":bonuses(s),"resource_modifiers":resource_modifiers(s)}
def resource_modifiers(s):
    e=s.get("evolution",{});out={}
    if not e:return out
    learned=set()
    for p in _paths(s):
        if p["id"]!=e["path"]:continue
        for n in p["nodes"]:
            if n["id"] not in e["nodes"] or _node_reason(s,p,n,e["path"],learned):continue
            learned.add(n["id"])
            for k,v in n.get("resource_modifiers",{}).items():out[k]=min(.15,out.get(k,0)+v)
    return out
def symbiosis_rule(u,v):
    if not enabled("symbiosis"):return None
    return next((r for r in cfg()["symbiosis"]["rules"] if (_matches(u,r["left"]) and _matches(v,r["right"])) or (_matches(v,r["left"]) and _matches(u,r["right"]))),None)
def symbiosis_level(rule,together):return sum(together>=t for t in rule["thresholds"]) if rule else 0
def _colonies(db,owner):return list(db.scalars(select(Entry).where(Entry.kind==KIND,Entry.owner==owner).order_by(Entry.id)))
def _co_config():return cfg().get("colonies",{})
def _spec(id_):return next((x for x in _co_config().get("specializations",[]) if x["id"]==id_),None)
def _research(id_):return next((x for x in _co_config().get("research",[]) if x["id"]==id_),None)
def today():return datetime.now(timezone.utc).date().isoformat()
def colony_bonus(d):
    spec=_spec(d["specialization"])
    if not spec:return {}
    out={k:v*d["level"]/_co_config()["max_level"] for k,v in spec["bonus"].items()}
    for id_ in d["research"]:
        r=_research(id_)
        if r:
            for k,v in r["bonuses"].items():out[k]=min(.04,out.get(k,0)+v)
    return out
def validate_colony(d,ids=None):
    _check(enabled("colonies") and isinstance(d,dict),"Colonies unavailable")
    m=d.get("members");c=_co_config()
    _check(isinstance(m,list) and 1<=len(m)<=c["max_members"] and all(isinstance(x,str) and 1<=len(x)<=100 for x in m) and len(set(m))==len(m),"Invalid colony members")
    _check(ids is None or set(m)<=set(ids),"Missing colony member")
    _check(isinstance(d.get("name"),str) and 1<=len(d["name"].strip())<=80 and _spec(d.get("specialization")) is not None,"Invalid colony name or specialization")
    _check(_ints(d.get("level"),1,c["max_level"]) and _ints(d.get("resources"),0,CAP),"Invalid colony level or wallet")
    rs=d.get("research")
    _check(isinstance(rs,list) and all(isinstance(x,str) for x in rs) and len(set(rs))==len(rs) and all(_research(x) and _research(x)["min_level"]<=d["level"] for x in rs),"Invalid colony research")
    st=d.get("stats")
    _check(isinstance(st,dict) and all(_ints(st.get(k),0,1000000) for k in ("collections","battles")),"Invalid colony statistics")
    date=d.get("last_collect","")
    _check(isinstance(date,str) and (not date or len(date)==10 and date<=today()),"Invalid colony collection record")
    if date:
        try:datetime.fromisoformat(date)
        except ValueError:raise ValueError("Invalid colony collection date")
    out={k:copy.deepcopy(d[k]) for k in ("name","members","specialization","level","resources","research","stats")}
    out["last_collect"]=date
    out["last_battle"]=str(d.get("last_battle",""))[:100]
    return out
def colony_pairs(db,owner,ids):
    if not enabled("colonies"):return {}
    result={}
    for row in _colonies(db,owner):
        selected=sorted(set(ids)&set(row.data["members"]))
        if len(selected)>=2:
            for a,b in combinations(selected,2):result[(a,b)]=colony_bonus(row.data)
    return result
def record_colonies(db,owner,ids,battle_id):
    if not enabled("colonies"):return
    for row in _colonies(db,owner):
        d=copy.deepcopy(row.data)
        if len(set(d["members"])&set(ids))<2 or d.get("last_battle")==battle_id:continue
        d["stats"]["battles"]=min(1000000,d["stats"]["battles"]+1)
        d["resources"]=min(CAP,d["resources"]+2)
        d["last_battle"]=battle_id;row.data=d
def remove_member(db,owner,id_):
    if not enabled("colonies"):return
    for row in _colonies(db,owner):
        if id_ not in row.data["members"]:continue
        d=copy.deepcopy(row.data);d["members"].remove(id_)
        if d["members"]:row.data=d
        else:db.delete(row)
def _char(c):
    return {"id":c.id,"name":c.name,"portrait":c.portrait,"archetype":c.archetype,"level":c.level,"rank":c.rank}
def _colony_view(db,row):
    d=row.data
    from .shared_assets import shared_records
    image=shared_records("background").get("colony:"+d["specialization"],{}).get("id")
    chars=[db.get(Character,k) for k in d["members"]]
    return {**d,"id":row.id,"characters":[_char(c) for c in chars if c and not c.deleted],"bonus":colony_bonus(d),"can_collect":d.get("last_collect")!=today(),"image":image,"upgrade_cost":15+10*d["level"],"can_upgrade":d["level"]<_co_config()["max_level"] and d["resources"]>=15+10*d["level"],"collect_amount":_spec(d["specialization"])["production"]+len(d["members"])+d["level"]*2}
def _require(kind):
    if not enabled(kind):raise HTTPException(404,"Feature unavailable in this module")
def _own_colony(db,a,id_):
    _require("colonies");r=db.get(Entry,id_)
    if not r or r.owner!=a.id or r.kind!=KIND:raise HTTPException(404,"Colony not found")
    return r
def _members(db,a,m,exclude=None):
    if not 2<=len(m)<=_co_config()["max_members"] or len(set(m))!=len(m):raise HTTPException(422,"Choose distinct colony members")
    for id_ in m:
        c=db.get(Character,id_)
        if not c or c.owner!=a.id or c.deleted or c.archived or c.enemy:raise HTTPException(422,"Colony member unavailable")
    if any(set(m)&set(r.data["members"]) for r in _colonies(db,a.id) if r.id!=exclude):raise HTTPException(409,"Member already belongs to a colony")
def _result(db,a):
    c=_co_config()
    return {"enabled":enabled("colonies"),**{k:c[k] for k in ("specializations","max_colonies","max_members","max_level","research") if k in c},"min_members":2,"colonies":[_colony_view(db,r) for r in _colonies(db,a.id)] if enabled("colonies") else []}
@router.get("/development")
def get_config(a:Account=Depends(account)):return catalog()
@router.get("/characters/{id}/evolution")
def get_evolution(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own
    c=own(db,id,a.id);return evolution_view(c.state,a.training,not is_progression(a) and a.settings.get("sandbox_free"))
class Unlock(BaseModel):
    node_id:str=Field(max_length=100)
@router.post("/characters/{id}/evolution")
def post_evolution(id:str,b:Unlock,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own
    with gear_lock:
        _require("evolution");db.refresh(a);c=own(db,id,a.id)
        if c.archived or c.enemy:raise HTTPException(409,"Character unavailable")
        s=copy.deepcopy(c.state)
        try:cost=unlock_state(s,b.node_id)
        except ValueError as e:raise HTTPException(409,str(e))
        free=not is_progression(a) and a.settings.get("sandbox_free")
        if free:cost=0
        if a.training<cost:raise HTTPException(409,"Not enough training points")
        a.training-=cost;c.state=s;db.commit()
        return evolution_view(s,a.training,free)
@router.get("/symbiosis")
def get_symbiosis(db=Depends(get_db),a:Account=Depends(account)):
    out=[]
    if enabled("symbiosis"):
        for rel in db.scalars(select(Entry).where(Entry.kind=="relationship",Entry.owner==a.id)):
            ids=rel.data["members"];u,v=(db.get(Character,x) for x in ids)
            if not u or not v or u.deleted or v.deleted or u.enemy or v.enemy:continue
            rule=symbiosis_rule(u.state,v.state);together=rel.data["together"];level=symbiosis_level(rule,together)
            if rule:out.append({"members":ids,"characters":[_char(u),_char(v)],"together":together,"level":level,"rule":rule,"next_level":rule["thresholds"][level] if level<len(rule["thresholds"]) else None,"eligible":True,"bonus":{k:v*level/rule["max_level"] for k,v in rule["bonuses"].items()} })
    return {"enabled":enabled("symbiosis"),"pairs":out}
@router.get("/colonies")
def get_colonies(db=Depends(get_db),a:Account=Depends(account)):return _result(db,a)
class ColonyCreate(BaseModel):
    name:str=Field(min_length=1,max_length=80)
    members:list[str]=Field(min_length=2,max_length=24)
    specialization:str=Field(max_length=100)
class ColonyPatch(BaseModel):
    name:str|None=Field(default=None,min_length=1,max_length=80)
    members:list[str]|None=Field(default=None,min_length=2,max_length=24)
    specialization:str|None=Field(default=None,max_length=100)
class Research(BaseModel):
    research_id:str=Field(max_length=100)
@router.post("/colonies")
def create_colony(b:ColonyCreate,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        _require("colonies");db.refresh(a)
        if len(_colonies(db,a.id))>=_co_config()["max_colonies"]:raise HTTPException(409,"Colony limit")
        _members(db,a,b.members)
        d={**b.model_dump(),"name":b.name.strip(),"level":1,"resources":0,"research":[],"stats":{"collections":0,"battles":0},"last_collect":""}
        try:d=validate_colony(d)
        except ValueError as e:raise HTTPException(422,str(e))
        db.add(Entry(owner=a.id,kind=KIND,name=d["name"],data=d));db.commit();return _result(db,a)
@router.patch("/colonies/{id}")
def edit_colony(id:str,b:ColonyPatch,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        r=_own_colony(db,a,id);d={**r.data,**b.model_dump(exclude_none=True)}
        if b.members is not None:_members(db,a,b.members,r.id)
        d["name"]=d["name"].strip()
        try:d=validate_colony(d)
        except ValueError as e:raise HTTPException(422,str(e))
        r.name=d["name"];r.data=d;db.commit();return _result(db,a)
@router.post("/colonies/{id}/collect")
def collect_colony(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        r=_own_colony(db,a,id);d=copy.deepcopy(r.data)
        if d["last_collect"]==today():raise HTTPException(409,"Already collected today")
        d["resources"]=min(CAP,d["resources"]+_spec(d["specialization"])["production"]+len(d["members"])+d["level"]*2)
        d["last_collect"]=today();d["stats"]["collections"]=min(1000000,d["stats"]["collections"]+1);r.data=d;db.commit();return _result(db,a)
@router.post("/colonies/{id}/upgrade")
def level_colony(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        r=_own_colony(db,a,id);d=copy.deepcopy(r.data);cost=15+10*d["level"]
        if d["level"]>=_co_config()["max_level"] or d["resources"]<cost:raise HTTPException(409,"Level limit or insufficient colony credits")
        d["resources"]-=cost;d["level"]+=1;r.data=d;db.commit();return _result(db,a)
@router.post("/colonies/{id}/research")
def research_colony(id:str,b:Research,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        r=_own_colony(db,a,id);d=copy.deepcopy(r.data);research=_research(b.research_id)
        if not research or b.research_id in d["research"] or d["level"]<research["min_level"] or d["resources"]<research["cost"]:raise HTTPException(409,"Research requirements not met")
        d["resources"]-=research["cost"];d["research"].append(b.research_id);r.data=d;db.commit();return _result(db,a)
@router.delete("/colonies/{id}")
def delete_colony(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        r=_own_colony(db,a,id);db.delete(r);db.commit();return _result(db,a)
