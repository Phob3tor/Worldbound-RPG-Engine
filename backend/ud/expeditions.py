"""Offline server-clock expeditions. Start and claim are atomic with combat rewards."""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from .db import Account, Battle, Character, Entry, get_db, now
from .auth import account
from .gear_rules import gear_lock, MATERIAL_KEYS
from .progression import is_progression, balances, CAP
from .gear import _change_materials
from .roster import own

router = APIRouter(prefix="/api/expeditions")
KIND = "expedition"
MAX_ACTIVE = 3
from .world_rules import RuleList,default_scene
ROUTES=RuleList("expeditions")

def route(id):
    found=next((x for x in ROUTES if x["id"]==id),None)
    if not found: raise HTTPException(404,"Unknown expedition")
    return found
def rows(db,a):
    return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND).order_by(Entry.created.desc())))
def expedition_busy(db,a):
    return {i for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND,Entry.data["status"].as_string()=="active")) for i in e.data["members"]}
def assert_available(db,a,member_ids):
    if expedition_busy(db,a).intersection(member_ids):
        raise HTTPException(409,"A selected recruit is away on an expedition; claim or cancel it first.")
def battle_busy(db,a):
    busy=set()
    for b in db.scalars(select(Battle).where(Battle.owner==a.id,Battle.status=="active")):
        busy.update(u["character"] for u in b.state.get("units",[]) if u.get("character"))
        busy.update(c["id"] for c in b.state.get("original_a",[]) if c.get("id"))
    return busy
def busy_members(db,a):
    from .farming import farm_busy
    return expedition_busy(db,a)|battle_busy(db,a)|farm_busy(db,a)
def reward_for(r,a):
    return {**r["reward"],"tokens":r["reward"]["tokens"] if is_progression(a) else {}}
def view(e,clock):
    d=dict(e.data)
    return {"id":e.id,**d,"ready":d["status"]=="active" and clock>=d["ends"],"remaining":max(0,int(d["ends"]-clock+0.999)) if d["status"]=="active" else 0}
def lock_pair():
    from .arena import lock
    return lock
@router.get("")
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    es=rows(db,a);clock=now()
    active=[view(e,clock) for e in es if e.data["status"]=="active"]
    history=[view(e,clock) for e in es if e.data["status"]!="active"][:30]
    from .arena import scene_media
    routes=[{**r,"reward":reward_for(r,a),"background_media":scene_media(db,a,"expedition:"+r["id"],r.get("background",default_scene()))} for r in ROUTES]
    return {"routes":routes,"active":active,"history":history,"slots":MAX_ACTIVE,"busy":sorted(busy_members(db,a)),"server_time":clock}
@router.get("/busy")
def busy(db=Depends(get_db),a:Account=Depends(account)):
    from .farming import farm_busy
    return {"members":sorted(expedition_busy(db,a)|farm_busy(db,a))}
class Start(BaseModel):
    route:str
    members:list[str]=Field(min_length=1,max_length=3)
@router.post("")
def start(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    with lock_pair(),gear_lock:
        r=route(b.route)
        if len(set(b.members))!=r["size"] or len(b.members)!=r["size"]:raise HTTPException(422,f"Choose {r['size']} different recruits")
        if len([e for e in rows(db,a) if e.data["status"]=="active"])>=MAX_ACTIVE:raise HTTPException(409,"All expedition slots are occupied")
        assert_available(db,a,b.members)
        if battle_busy(db,a).intersection(b.members):raise HTTPException(409,"A recruit is already fighting an active battle")
        from .farming import assert_available as farm_available
        farm_available(db,a,b.members)
        roster=[own(db,i,a.id) for i in b.members]
        for c in roster:
            if c.enemy or c.archived or c.rank<r["rank"] or c.level<r["level"]:raise HTTPException(422,"Recruit does not meet this route's requirements")
        clock=now()
        e=Entry(owner=a.id,kind=KIND,name=r["name"],data={"route":r["id"],"name":r["name"],"members":b.members,"member_names":[c.name for c in roster],"status":"active","started":clock,"ends":clock+r["seconds"],"reward":reward_for(r,a)})
        db.add(e);db.commit();return view(e,clock)
def owned_row(db,a,id):
    e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=KIND:raise HTTPException(404,"Expedition not found")
    return e
@router.post("/{id}/claim")
def claim(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with lock_pair(),gear_lock:
        e=owned_row(db,a,id);db.refresh(e);db.refresh(a);d=e.data;clock=now()
        if d["status"]!="active" or clock<d["ends"]:raise HTTPException(409,"Expedition not ready or already closed")
        r=reward_for(route(d["route"]),a)
        a.points+=r["promotion"];a.training+=r["training"]
        actual=_change_materials(db,a,r["materials"]);b=balances(a);tokens={}
        for k,v in r["tokens"].items():
            tokens[k]=min(v,CAP-b[k]);b[k]+=tokens[k]
        if is_progression(a):a.recruit_tokens=b
        e.data={**d,"status":"claimed","closed":clock,"reward":{**r,"materials":actual,"tokens":tokens}}
        from .patrons import expedition as expedition_favor
        from copy import deepcopy
        favor={}
        for cid in d["members"]:
            member=db.get(Character,cid)
            if member and member.owner==a.id and not member.deleted:
                st=deepcopy(member.state);points=expedition_favor(st)
                if points:member.state=st;favor[cid]=points
        from .relationships import record_training_journey
        bonds=record_training_journey(db,a,e)
        db.commit();result=view(e,clock)
        if bonds:result["relationships"]=bonds
        if favor:result["favor"]=favor
        return result
@router.post("/{id}/cancel")
def cancel(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with lock_pair(),gear_lock:
        e=owned_row(db,a,id);db.refresh(e);clock=now()
        if e.data["status"]!="active":raise HTTPException(409,"Expedition is already closed")
        e.data={**e.data,"status":"cancelled","closed":clock};db.commit();return view(e,clock)

def portable_data(d,character_ids):
    """Validate timers and canonical reward routes; IDs are rewritten by importer."""
    import math
    r=route(d.get("route"))
    members=d.get("members")
    if not isinstance(members,list) or len(members)!=r["size"] or any(not isinstance(i,str) or len(i)>100 for i in members) or len(set(members))!=r["size"]:raise ValueError("Invalid expedition members")
    status=d.get("status")
    if status not in ("active","claimed","cancelled"):raise ValueError("Invalid expedition status")
    if status=="active" and not set(members)<=character_ids:raise ValueError("Active expedition member missing")
    start,end=d.get("started"),d.get("ends")
    if not all(type(v) in (float,int) and math.isfinite(v) and v>=0 for v in (start,end)) or abs(end-start-r["seconds"])>.01:raise ValueError("Invalid expedition timer")
    if status=="active" and start>now()+300:raise ValueError("Expedition starts in the future")
    clean={"route":r["id"],"name":r["name"],"members":members,"member_names":[str(v)[:200] for v in d.get("member_names",[])][:3],"status":status,"started":start,"ends":end,"reward":r["reward"]}
    if status!="active":clean["closed"]=max(start,min(now(),float(d.get("closed",end))))
    if status=="claimed":
        actual=d.get("reward",{})
        def bounded(value,cap):
            if type(value) is not int or not 0<=value<=cap:raise ValueError("Invalid expedition reward")
            return value
        limit=r["reward"]
        clean["reward"]={"promotion":bounded(actual.get("promotion"),limit["promotion"]),"training":bounded(actual.get("training"),limit["training"]),
                         "materials":{k:bounded(actual.get("materials",{}).get(k,0),cap) for k,cap in limit["materials"].items()},
                         "tokens":{k:bounded(actual.get("tokens",{}).get(k,0),cap) for k,cap in limit["tokens"].items() if k in actual.get("tokens",{})}}
    return clean
