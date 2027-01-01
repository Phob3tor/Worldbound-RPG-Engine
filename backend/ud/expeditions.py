"""Offline server-clock expeditions. Start and claim are atomic with combat rewards."""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
import copy,secrets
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
    old={i for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND,Entry.data["status"].as_string()=="active")) for i in e.data["members"]}
    from .content import read
    if read("expedition_journeys",{}).get("enabled"):
        from .expedition_journeys import busy_members as journey_busy
        old|=set(journey_busy(db,a))
    if read('carnival_performances',{}).get('enabled'):
        from .carnival_performances import busy_members as show_busy
        old|=show_busy(db,a)
    return old
def assert_available(db,a,member_ids):
    from .rivalries import assert_available as rivalries_available
    rivalries_available(db,a,member_ids)
    from .content import read
    if read("settlement",{}).get("enabled"):
        from .settlement import assert_available as settlement_available
        settlement_available(db,a,member_ids)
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
    from .content import read
    members=expedition_busy(db,a)|battle_busy(db,a)|farm_busy(db,a)
    if read("settlement",{}).get("enabled"):
        from .settlement import busy_members as settlement_busy
        from .rivalries import busy_members as rivalries_busy
        members|=settlement_busy(db,a)|rivalries_busy(db,a)
    return members
def reward_for(r,a):
    return {**r["reward"],"tokens":r["reward"]["tokens"] if is_progression(a) else {}}
def view(e,clock):
    d=copy.deepcopy(e.data)
    if d.get("vehicle_snapshot") and d["status"]=="active":
        d["vehicle_snapshot"].pop("seed",None)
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
    from .settlement import requirement_met,configuration as settlement_config,definitions as settlement_definitions,effect,duration_with_discount
    base_cfg=settlement_config();buildings=settlement_definitions(base_cfg) if base_cfg else {}
    discount=effect(db,a,"expedition_duration") if base_cfg else 0
    routes=[]
    for r in ROUTES:
        item={**r,"reward":reward_for(r,a),"background_media":scene_media(db,a,"expedition:"+r["id"],r.get("background",default_scene()))}
        if r.get("settlement_requirement"):
            gate=r["settlement_requirement"];item["settlement_requirement"]={**gate,"name":buildings.get(gate["building"],{}).get("name",gate["building"])}
            item["settlement_unlocked"]=requirement_met(db,a,gate)
        if discount and not item.get("vehicle"):item["effective_seconds"]=duration_with_discount(item["seconds"],discount)
        routes.append(item)
    from .expedition_vehicles import configuration
    return {"routes":routes,"active":active,"history":history,"slots":MAX_ACTIVE,"busy":sorted(busy_members(db,a)),"server_time":clock,"vehicles_enabled":bool(configuration()),**({"settlement_duration_discount":discount} if discount else {})}
@router.get("/busy")
def busy(db=Depends(get_db),a:Account=Depends(account)):
    from .farming import farm_busy
    from .rivalries import busy_members as rivalries_busy
    from .content import read
    members=expedition_busy(db,a)|farm_busy(db,a)|rivalries_busy(db,a)
    if read("settlement",{}).get("enabled"):
        from .settlement import busy_members as settlement_busy
        members|=settlement_busy(db,a)
    return {"members":sorted(members)}
class Start(BaseModel):
    route:str
    members:list[str]=Field(default_factory=list,max_length=9)
    vehicle_id:str|None=None
    risk:Literal["cautious","balanced","bold"]="balanced"

def trait_bonus(roster):
    from .individualization import expedition_bonus
    return expedition_bonus([c.state for c in roster])

def trait_reward(reward,bonus):
    from .individualization import apply_expedition_bonus
    return apply_expedition_bonus(reward,bonus) if bonus else reward

@router.post("")
def start(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    from . import expedition_vehicles as vehicles
    with lock_pair(),gear_lock:
        r=route(b.route)
        from .settlement import requirement_met,effect,duration_with_discount
        if not requirement_met(db,a,r.get("settlement_requirement")):raise HTTPException(409,"Required settlement building level not reached")
        if len([e for e in rows(db,a) if e.data["status"]=="active"])>=MAX_ACTIVE:raise HTTPException(409,"All expedition slots are occupied")
        snapshot=None;vehicle=None
        if r.get("vehicle"):
            if not b.vehicle_id:raise HTTPException(422,"Choose an expedition vehicle")
            vehicle=vehicles.owned(db,a,b.vehicle_id)
            snapshot,members=vehicles.route_snapshot(db,a,vehicle,r,b.risk,secrets.randbelow(2147483648))
            if b.members and set(b.members)!=set(members):raise HTTPException(409,"Crew assignments changed; reload")
        else:
            if b.vehicle_id:raise HTTPException(422,"This route does not use a vehicle")
            members=b.members
            if len(set(members))!=r["size"] or len(members)!=r["size"]:raise HTTPException(422,f"Choose {r['size']} different recruits")
        assert_available(db,a,members)
        if battle_busy(db,a).intersection(members):raise HTTPException(409,"A recruit is already fighting an active battle")
        from .farming import assert_available as farm_available
        farm_available(db,a,members)
        roster=[own(db,i,a.id) for i in members]
        for c in roster:
            if c.enemy or c.archived or c.rank<r["rank"] or c.level<r["level"]:raise HTTPException(422,"Recruit does not meet this route's requirements")
        clock=now();base_duration=vehicles.duration_for(r,snapshot) if snapshot else r["seconds"]
        discount=effect(db,a,"expedition_duration");duration=duration_with_discount(base_duration,discount) if discount else base_duration
        reward=reward_for(r,a);bonus=trait_bonus(roster)
        if snapshot:reward=vehicles.adjusted_reward(reward,snapshot)
        reward=trait_reward(reward,bonus)
        data={"route":r["id"],"name":r["name"],"members":members,"member_names":[c.name for c in roster],"status":"active","started":clock,"ends":clock+duration,"reward":reward}
        if discount:data["settlement_discount"]=discount
        if bonus:data["trait_reward_bonus"]=bonus
        if snapshot:data.update(vehicle_id=vehicle.id,vehicle_snapshot=snapshot)
        e=Entry(owner=a.id,kind=KIND,name=r["name"],data=data)
        db.add(e);db.commit();return view(e,clock)
def owned_row(db,a,id):
    e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=KIND:raise HTTPException(404,"Expedition not found")
    return e
@router.post("/{id}/claim")
def claim(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from . import expedition_vehicles as vehicles
    with lock_pair(),gear_lock:
        e=owned_row(db,a,id);db.refresh(e);db.refresh(a);d=e.data;clock=now()
        if d["status"]!="active" or clock<d["ends"]:raise HTTPException(409,"Expedition not ready or already closed")
        definition=route(d["route"]);r=reward_for(definition,a);outcome=None;vehicle=None
        snap=d.get("vehicle_snapshot")
        if snap:
            cfg=vehicles.required_config();vehicle=vehicles.owned(db,a,d["vehicle_id"])
            outcome=vehicles.outcome(definition,snap,cfg)
            r=vehicles.adjusted_reward(r,snap,outcome["event"],outcome["success"])
            before=vehicle.data["level"];vehicle.data=vehicles.award_xp(vehicle.data,outcome["vehicle_xp"],cfg)
            outcome["vehicle_level_before"],outcome["vehicle_level_after"]=before,vehicle.data["level"]
        r=trait_reward(r,d.get("trait_reward_bonus",0))
        a.points+=r["promotion"];a.training+=r["training"]
        actual=_change_materials(db,a,r["materials"]);b=balances(a);tokens={}
        for k,v in r["tokens"].items():
            tokens[k]=min(v,CAP-b[k]);b[k]+=tokens[k]
        if is_progression(a):a.recruit_tokens=b
        e.data={**d,"status":"claimed","closed":clock,"reward":{**r,"materials":actual,"tokens":tokens}}
        if outcome:e.data={**e.data,"vehicle_outcome":outcome}
        from .patrons import expedition as expedition_favor
        from .rpg import add_xp
        favor={};crew_xp={}
        for cid in d["members"]:
            member=db.get(Character,cid)
            if member and member.owner==a.id and not member.deleted:
                st=copy.deepcopy(member.state);points=expedition_favor(st)
                if points:favor[cid]=points
                if outcome and outcome["member_xp"]:
                    gained=add_xp(st,outcome["member_xp"]);member.level=st["level"];crew_xp[cid]=gained
                if points or outcome:member.state=st
        if outcome:e.data={**e.data,"vehicle_outcome":{**outcome,"crew_xp":crew_xp}}
        from .relationships import record_training_journey
        bonds=record_training_journey(db,a,e)
        from .frontier_systems import visit_region
        visit_region(a,definition.get("background",default_scene()))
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

def portable_reward_for(d,a):
    """Apply account mode to the validated timer snapshot on import."""
    from . import expedition_vehicles as vehicles
    r=route(d["route"]);reward=reward_for(r,a)
    if d.get("vehicle_snapshot"):reward=vehicles.adjusted_reward(reward,d["vehicle_snapshot"])
    return trait_reward(reward,d.get("trait_reward_bonus",0))

def portable_data(d,character_ids):
    """Validate timers, vehicle deployment snapshots and canonical reward bounds."""
    import math
    from . import expedition_vehicles as vehicles
    r=route(d.get("route"));members=d.get("members");snap=d.get("vehicle_snapshot")
    if not isinstance(members,list) or any(not isinstance(i,str) or len(i)>100 for i in members) or len(set(members))!=len(members):
        raise ValueError("Invalid expedition members")
    status=d.get("status")
    if status not in ("active","claimed","cancelled"):raise ValueError("Invalid expedition status")
    if status=="active" and not set(members)<=character_ids:raise ValueError("Active expedition member missing")
    if r.get("vehicle"):
        if not isinstance(d.get("vehicle_id"),str) or not 1<=len(d["vehicle_id"])<=100 or not r["size"]<=len(members)<=vehicles.MAX_CREW:
            raise ValueError("Invalid vehicle expedition members")
        snap=vehicles.portable_snapshot(snap,r,members)
        duration=vehicles.duration_for(r,snap)
    else:
        if snap is not None or d.get("vehicle_id") is not None or len(members)!=r["size"]:raise ValueError("Invalid expedition members")
        duration=r["seconds"]
    from .settlement import validate_discount,duration_with_discount
    discount=validate_discount("expedition_duration",d.get("settlement_discount",0))
    if discount:duration=duration_with_discount(duration,discount)
    start,end=d.get("started"),d.get("ends")
    if not all(type(v) in (float,int) and math.isfinite(v) and v>=0 for v in (start,end)) or abs(end-start-duration)>.01:raise ValueError("Invalid expedition timer")
    if status=="active" and start>now()+300:raise ValueError("Expedition starts in the future")
    bonus=d.get("trait_reward_bonus",0)
    if type(bonus) not in (int,float) or not math.isfinite(bonus) or not -.15<=bonus<=.15:raise ValueError("Invalid trait expedition bonus")
    reward=copy.deepcopy(r["reward"]);outcome=None
    if snap:
        if status=="claimed":
            outcome=vehicles.outcome(r,snap,vehicles.configuration())
            reward=vehicles.adjusted_reward(reward,snap,outcome["event"],outcome["success"])
        else:reward=vehicles.adjusted_reward(reward,snap)
    reward=trait_reward(reward,bonus)
    clean={"route":r["id"],"name":r["name"],"members":members,"member_names":[str(v)[:200] for v in d.get("member_names",[])][:len(members)],"status":status,"started":start,"ends":end,"reward":reward}
    if discount:clean["settlement_discount"]=discount
    if bonus:clean["trait_reward_bonus"]=bonus
    if snap:clean.update(vehicle_id=d["vehicle_id"],vehicle_snapshot=snap)
    if status!="active":clean["closed"]=max(start,min(now(),float(d.get("closed",end))))
    if status=="claimed":
        actual=d.get("reward",{})
        def bounded(value,cap):
            if type(value) is not int or not 0<=value<=cap:raise ValueError("Invalid expedition reward")
            return value
        limit=reward
        clean["reward"]={"promotion":bounded(actual.get("promotion"),limit["promotion"]),"training":bounded(actual.get("training"),limit["training"]),
                         "materials":{k:bounded(actual.get("materials",{}).get(k,0),cap) for k,cap in limit["materials"].items()},
                         "tokens":{k:bounded(actual.get("tokens",{}).get(k,0),cap) for k,cap in limit["tokens"].items() if k in actual.get("tokens",{})}}
        if outcome:
            old=d.get("vehicle_outcome",{})
            before=old.get("vehicle_level_before",snap["level"]);after=old.get("vehicle_level_after",before)
            cap=vehicles.configuration().get("max_level",30)
            if type(before) is not int or type(after) is not int or not 1<=before<=after<=cap:raise ValueError("Invalid vehicle expedition XP result")
            crew_xp=old.get("crew_xp",{})
            if not isinstance(crew_xp,dict) or not set(crew_xp)<=set(members):raise ValueError("Invalid expedition crew XP")
            cap=vehicles.round_amount(outcome["member_xp"]*1.15)
            clean["vehicle_outcome"]={**outcome,"vehicle_level_before":before,"vehicle_level_after":after,
                                      "crew_xp":{cid:bounded(n,cap) for cid,n in crew_xp.items()}}
    return clean
