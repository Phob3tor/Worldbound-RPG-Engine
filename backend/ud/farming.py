"""Repeat cleared campaign missions using the real combat and reward engine.

Each run is a single transaction: completed Battle row, normal loot/currency/
token/XP settlement, and farm summary. A server restart resumes only unfinished
iterations. There is no client-side reward calculation or model dependency.
"""
from __future__ import annotations

import asyncio
import copy
import hashlib
import json
import logging
import math
from typing import Literal

from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select

from .auth import account
from .content import ranks,pack_context,module_context
from .module_registry import valid_module
from .db import Account,Battle,Entry,Session,get_db,now,uid
from .gear_rules import gear_lock,max_rank as gear_max_rank,MATERIAL_KEYS,MATERIAL_CAP
from .progression import TOKENS,is_progression
from . import farm_marks

router=APIRouter(prefix="/api/farming")
KIND="campaign_farm"
MAX_RUNS=100
ACTIVE=("queued","running")
TERMINAL=("complete","stopped","cancelled","failed")
STOP_REASONS=("count","loss","loot","token","cancelled","restored","error","marks")
logger=logging.getLogger(__name__)


class FarmRequest(BaseModel):
    mission:str=Field(min_length=1,max_length=160)
    members:list[str]=Field(min_length=1,max_length=5)
    formation:dict[str,Literal["front","mid","back"]]=Field(default_factory=dict,max_length=5)
    count:int=Field(default=10,ge=1,le=MAX_RUNS)
    difficulty:Literal["easy","normal","hard","expert"]="normal"
    max_rounds:int=Field(default=45,ge=1,le=100)
    stop_on_loss:bool=True
    # Zero means disabled. Positive values are inclusive module rarity/token tiers.
    stop_on_loot:int=Field(default=0,ge=0,le=40)
    stop_on_token:int=Field(default=0,ge=0,le=40)


def _active_stmt(owner=None):
    stmt=select(Entry).where(Entry.kind==KIND,Entry.data["status"].as_string().in_(ACTIVE))
    if owner is not None:stmt=stmt.where(Entry.owner==owner)
    return stmt


def farm_busy(db,a):
    return {i for e in db.scalars(_active_stmt(a.id)) for i in e.data.get("members",[])}


def assert_available(db,a,member_ids,farm_id=None):
    """Reservations are shared with normal battles and expeditions."""
    ids=set(member_ids or ())
    if not ids:return
    for e in db.scalars(_active_stmt(a.id)):
        if e.id!=farm_id and ids.intersection(e.data.get("members",[])):
            raise HTTPException(409,"A selected recruit is auto-farming; cancel or finish that farm first.")


def _owned(db,a,id):
    row=db.get(Entry,id)
    if not row or row.owner!=a.id or row.kind!=KIND:raise HTTPException(404,"Auto-farm not found")
    return row


def _view(row):
    d={k:v for k,v in row.data.items() if k not in ("mission_digest","pack_digest")}
    return {"id":row.id,"created":row.created,**d}


def _digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()).hexdigest()


def _mission(db,a,id):
    from .arena import mission_list,progress
    _,completed=progress(db,a)
    if id not in completed:raise HTTPException(409,"Clear this campaign mission once before auto-farming")
    mission=next((m for c in mission_list(db,a) for m in c.get("missions",[]) if m["id"]==id),None)
    if not mission:raise HTTPException(404,"Campaign mission not found")
    if mission.get("conditions",{}).get("humanitarian"):raise HTTPException(409,"Humanitarian contributions cannot be repeated for rewards")
    return mission


def _pack(db,a):
    from .packs import active_pack
    return {} if is_progression(a) else active_pack(db,a.id)


def _payload(b):
    from .arena import Start
    # Fixed validated campaign opponents and normal progression. Do not
    # accept arbitrary seeds, custom controls, test overrides or free progress.
    return Start(mode="campaign",mission=b.mission,members=b.members,formation=b.formation,
                 difficulty=b.difficulty,max_rounds=b.max_rounds,control="auto")


def _aggregate(history):
    result={"wins":0,"losses":0,"draws":0,"rounds":0,"promotion":0,"training":0,"xp":0,
            "loot_count":0,"loot_by_rarity":{str(i):0 for i in range(1,gear_max_rank()+1)},"tokens":dict.fromkeys(TOKENS,0)}
    for run in history:
        result[{"A":"wins","B":"losses","draw":"draws"}[run["winner"]]]+=1
        for key in ("rounds","promotion","training","xp"):result[key]+=run[key]
        for item in run["loot"]:
            result["loot_count"]+=1
            key=str(item["rarity"]);result["loot_by_rarity"][key]=result["loot_by_rarity"].get(key,0)+1
        for key,amount in run["tokens"].items():result["tokens"][key]+=amount
        for key,amount in run.get("materials",{}).items():
            if amount:
                materials=result.setdefault("materials",{})
                materials[key]=materials.get(key,0)+amount
    return result


@router.get("")
def catalog(mission:str|None=None,limit:int=Query(20,ge=1,le=100),db=Depends(get_db),a:Account=Depends(account)):
    from .arena import progress,mission_list
    _,completed=progress(db,a)
    repeatable=mission in completed if mission is not None else False
    if repeatable and any(m["id"]==mission and m.get("conditions",{}).get("humanitarian") for ch in mission_list(db,a) for m in ch.get("missions",[])):repeatable=False
    active=db.scalar(_active_stmt(a.id).order_by(Entry.created.desc()))
    history=db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND,
               Entry.data["status"].as_string().in_(TERMINAL)).order_by(Entry.created.desc(),Entry.id).limit(limit)).all()
    return {"active":_view(active) if active else None,"history":[_view(row) for row in history],
            "cleared":repeatable,"max_runs":MAX_RUNS,
            "progression":is_progression(a),"marks":farm_marks.view(db,a)}


@router.post("/marks/claim")
def claim_marks(db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        farm_marks.credit(db,a);db.commit()
        return farm_marks.view(db,a)


@router.get("/{id}")
def detail(id:str,db=Depends(get_db),a:Account=Depends(account)):
    return _view(_owned(db,a,id))


@router.post("")
def start(b:FarmRequest,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock,build
    from .expeditions import battle_busy
    with lock,gear_lock:
        db.refresh(a)
        if db.scalar(_active_stmt(a.id).limit(1)):raise HTTPException(409,"One active auto-farm is allowed per profile")
        if len(set(b.members))!=len(b.members) or not set(b.formation)<=set(b.members):
            raise HTTPException(422,"Choose distinct recruits and valid team formations")
        if b.stop_on_token and not is_progression(a):raise HTTPException(422,"Token stop is only available in Progression profiles")
        if b.stop_on_loot>gear_max_rank():raise HTTPException(422,"Unknown gear rarity")
        if battle_busy(db,a).intersection(b.members):raise HTTPException(409,"A recruit is already fighting an active battle")
        pack=_pack(db,a)
        token=pack_context.set(pack)
        try:
            mission=_mission(db,a,b.mission)
            # Uses the same ownership, rank, unlock, expedition and reservation
            # validation as an ordinary battle. No Battle or reward writes here.
            state=build(db,a,_payload(b))
            names=[u["name"] for u in state["units"] if u["side"]=="A"]
            clock=now()
            cost=farm_marks.cost_per_run();reserved=farm_marks.reserve(db,a,b.count*cost)
            row=Entry(owner=a.id,kind=KIND,name=mission["name"],data={
                **b.model_dump(),"mission_name":mission["name"],"member_names":names,
                "status":"queued","completed":0,"marks_cost_per_run":cost,"marks_reserved":reserved,"marks_used":0,"marks_refunded":0,"history":[],"rewards":_aggregate([]),
                "updated":clock,"stop_reason":None,"error":None,
                "mission_digest":_digest(mission),"pack_digest":_digest(pack),
                **({"custom_game_rules":state["custom_game_rules"]} if state.get("custom_game_rules") else {}),
            })
            db.add(row);db.commit();return _view(row)
        finally:pack_context.reset(token)


@router.post("/{id}/cancel")
def cancel(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    # A running battle commits normally, then this endpoint obtains the lock
    # and prevents a new iteration. Already awarded loot is never removed.
    with lock,gear_lock:
        row=_owned(db,a,id);db.refresh(row)
        if row.data["status"] in ACTIVE:
            d=dict(row.data);_release_marks(db,a,d)
            row.data={**d,"status":"cancelled","stop_reason":"cancelled","updated":now()}
            db.commit()
        return _view(row)


def _result_record(row,s):
    rewards=s.get("rewards") or {}
    materials={k:int(v) for k,v in rewards.get("materials",{}).items() if k in MATERIAL_KEYS and v>0}
    return {**({"materials":materials} if materials else {}),"battle_id":row.id,"winner":s.get("winner") or "draw","rounds":int(s.get("round",0)),
            **{k:int(rewards.get(k,0)) for k in ("promotion","training","xp")},
            "loot":[{k:item[k] for k in ("id","name","rarity","slot")} for item in rewards.get("loot",[])],
            "tokens":{k:int(v) for k,v in rewards.get("tokens",{}).items() if k in TOKENS and v},
            "completed_at":now()}


def _stop(b,record,completed):
    if completed>=b.count:return "complete","count"
    if b.stop_on_loss and record["winner"]!="A":return "stopped","loss"
    if b.stop_on_loot and any(item["rarity"]>=b.stop_on_loot for item in record["loot"]):return "stopped","loot"
    if b.stop_on_token and any(TOKENS.index(k)+1>=b.stop_on_token and n>0 for k,n in record["tokens"].items()):return "stopped","token"
    return "running",None


def _release_marks(db,a,d):
    n=int(d.get("marks_reserved",0))
    if n:
        farm_marks.refund(db,a,n)
        d["marks_refunded"]=int(d.get("marks_refunded",0))+n
    d["marks_reserved"]=0


def _iteration(db,row,a):
    from .arena import build,with_token_odds,settle,wave
    from .combat import simulate
    d=copy.deepcopy(row.data);b=FarmRequest.model_validate(d)
    if d["completed"]>=b.count:
        _release_marks(db,a,d)
        row.data={**d,"status":"complete","stop_reason":"count","updated":now()};db.commit();return
    # Before v1.7 persisted runs did not reserve a wallet. Fund unfinished
    # iterations from today's available balance; never execute them for free.
    if "marks_reserved" not in d:
        # Pre-v1.7 runs had no reservation; use the current module cost.
        cost=farm_marks.cost_per_run()
        d["marks_cost_per_run"]=cost
        d["marks_reserved"]=farm_marks.reserve(db,a,(b.count-d["completed"])*cost,partial=True)
        d["marks_used"]=0;d["marks_refunded"]=0
    # Saved v1.7 rows were charged one mark per run. Existing reservations
    # retain the cost snapshotted at creation even after a module update.
    cost=d.get("marks_cost_per_run",1);d["marks_cost_per_run"]=cost
    if is_progression(a) and d["marks_reserved"]<cost:
        _release_marks(db,a,d)
        row.data={**d,"status":"stopped","stop_reason":"marks","updated":now()};db.commit();return
    mission=_mission(db,a,b.mission)
    if _digest(mission)!=d["mission_digest"] or _digest(pack_context.get())!=d["pack_digest"]:
        raise HTTPException(409,"Campaign content changed during auto-farming; start a new farm")
    # Keep completed records and award exactly once in the same commit.
    s=with_token_odds(build(db,a,_payload(b),farm_id=row.id,**({"rules_snapshot":d["custom_game_rules"]} if "custom_game_rules" in d else {})),a)
    simulate(s,1000)
    if s.get("mission_conditions"):
        for _ in range(s["waves"]-1):
            next_=wave(s,db,a)
            if next_ is s:break
            s=next_;simulate(s,1000)
    if s.get("status")!="complete":raise RuntimeError("Combat exceeded its bounded turn limit")
    s["revision"]=1;s["farm_id"]=row.id;s["farm_iteration"]=d["completed"]+1
    battle=Battle(id=uid(),owner=a.id,mode="campaign",status="active",state=s)
    # Settle before adding the new Battle so SQLAlchemy cannot autoflush a
    # mutable pre-reward JSON object during the settlement's account refresh.
    # This still uses the real idempotent settlement guard and one transaction.
    settle(db,a,battle,s)
    if battle.status!="complete":raise RuntimeError("Campaign settlement did not complete")
    battle.state=s;battle.updated=now();db.add(battle)
    record=_result_record(battle,s)
    history=[*d["history"],record];completed=d["completed"]+1
    status,reason=_stop(b,record,completed)
    if is_progression(a):
        d["marks_reserved"]-=cost;d["marks_used"]=int(d.get("marks_used",0))+cost
        if status=="running" and d["marks_reserved"]<cost:status,reason="stopped","marks"
    if status!="running":_release_marks(db,a,d)
    row.data={**d,"status":status,"stop_reason":reason,"completed":completed,
              "history":history,"rewards":_aggregate(history),"updated":now()}
    db.commit()


def run_once():
    """Run at most one battle. Both persisted rows are committed together."""
    from .arena import lock
    with lock,gear_lock,Session() as db:
        # Least recently advanced farm first; one long batch does not starve
        # other profiles. A short gap outside the lock lets cancellation in.
        row=db.scalar(_active_stmt().order_by(Entry.data["updated"].as_float(),Entry.created,Entry.id).limit(1))
        if not row:return False
        rowid=row.id
        token=None;module_token=None
        try:
            a=db.get(Account,row.owner)
            if not a:raise HTTPException(404,"Profile unavailable")
            module_token=module_context.set(a.module_id)
            if not valid_module(a.module_id):raise HTTPException(409,"Required module unavailable")
            token=pack_context.set(_pack(db,a))
            _iteration(db,row,a)
        except Exception as exc:
            db.rollback()
            if isinstance(exc,HTTPException):error=str(exc.detail)[:600]
            else:
                logger.exception("Auto-farm iteration failed")
                error="Auto-farm failed; completed battles and rewards are retained"
            row=db.get(Entry,rowid)
            if row and row.data.get("status") in ACTIVE:
                d=dict(row.data);_release_marks(db,db.get(Account,row.owner),d)
                row.data={**d,"status":"failed","stop_reason":"error","error":error,"updated":now()}
                db.commit()
        finally:
            if token is not None:pack_context.reset(token)
            if module_token is not None:module_context.reset(module_token)
        return True


async def worker():
    while True:
        try:worked=await asyncio.to_thread(run_once)
        except Exception:
            logger.exception("Auto-farm worker failed")
            worked=False
        await asyncio.sleep(.30 if worked else .65)


def portable_data(d,character_ids,battle_ids):
    """Keep summary history on profile import, never execute pending imports.

    Terminal participants may have been purged after the farm. Battle and
    surviving character IDs are remapped by the portable importer; historical
    names, counts and battle results remain viewable.
    """
    def text(v,n):
        if not isinstance(v,str) or not 1<=len(v)<=n:raise ValueError("Invalid auto-farm text")
        return v
    def integer(v,lo,hi):
        if type(v) is not int or not lo<=v<=hi:raise ValueError("Invalid auto-farm number")
        return v
    def ts(v):
        if type(v) not in (int,float) or not math.isfinite(v) or v<0:raise ValueError("Invalid auto-farm timestamp")
        return v
    if not isinstance(d,dict):raise ValueError("Invalid auto-farm record")
    b=FarmRequest.model_validate(d)
    if len(set(b.members))!=len(b.members) or not set(b.formation)<=set(b.members):raise ValueError("Invalid auto-farm members")
    status=d.get("status")
    if status not in ACTIVE+TERMINAL:raise ValueError("Invalid auto-farm status")
    names=d.get("member_names")
    if not isinstance(names,list) or len(names)!=len(b.members):raise ValueError("Invalid auto-farm member names")
    history=d.get("history")
    completed=integer(d.get("completed"),0,b.count)
    if not isinstance(history,list) or len(history)!=completed:raise ValueError("Invalid auto-farm history")
    from .custom_combat_rules import validate_snapshot
    snap=validate_snapshot(d.get("custom_game_rules"))
    clean_history=[];seen=set()
    for run in history:
        bid=text(run.get("battle_id"),100)
        if bid not in battle_ids or bid in seen:raise ValueError("Invalid auto-farm battle ID")
        seen.add(bid)
        winner=run.get("winner")
        if winner not in ("A","B","draw"):raise ValueError("Invalid auto-farm outcome")
        loot=run.get("loot")
        if not isinstance(loot,list) or len(loot)>(10 if snap else 1):raise ValueError("Invalid auto-farm loot")
        clean_loot=[]
        for item in loot:
            from .gear_rules import SLOTS
            if item.get("slot") not in SLOTS:raise ValueError("Invalid auto-farm gear slot")
            clean_loot.append({"id":text(item.get("id"),100),"name":text(item.get("name"),200),
                               "rarity":integer(item.get("rarity"),1,40),"slot":item["slot"]})
        tokens=run.get("tokens")
        if not isinstance(tokens,dict) or not set(tokens)<=set(TOKENS):raise ValueError("Invalid auto-farm tokens")
        materials=run.get("materials",{})
        if not isinstance(materials,dict) or not set(materials)<=set(MATERIAL_KEYS):raise ValueError("Invalid auto-farm materials")
        materials={k:integer(v,0,MATERIAL_CAP) for k,v in materials.items()}
        materials={k:v for k,v in materials.items() if v}
        clean_history.append({**({"materials":materials} if materials else {}),"battle_id":bid,"winner":winner,"rounds":integer(run.get("rounds"),1,100),
            **{k:integer(run.get(k),0,1000000000 if snap else 1000000) for k in ("promotion","training","xp")},
            "loot":clean_loot,"tokens":{k:integer(v,0,1000000000 if snap else 2) for k,v in tokens.items()},
            "completed_at":ts(run.get("completed_at"))})
    cost=integer(d.get("marks_cost_per_run",1),1,10)
    reserved=integer(d.get("marks_reserved",0),0,(b.count-completed)*cost)
    used=integer(d.get("marks_used",0),0,completed*cost)
    refunded=integer(d.get("marks_refunded",0),0,(b.count-completed)*cost)
    if reserved+used+refunded>b.count*cost or used%cost or (status not in ACTIVE and reserved):raise ValueError("Invalid auto-farm marks")
    reason=d.get("stop_reason")
    if status in ACTIVE:status="cancelled";reason="restored"
    if reason not in STOP_REASONS:raise ValueError("Invalid auto-farm stop reason")
    return {**b.model_dump(),**({"custom_game_rules":snap} if snap else {}),"mission_name":text(d.get("mission_name"),200),
            "member_names":[text(v,200) for v in names],"status":status,"completed":completed,
            "history":clean_history,"rewards":_aggregate(clean_history),"updated":ts(d.get("updated")),
            "marks_cost_per_run":cost,"marks_reserved":0,"marks_used":used,"marks_refunded":refunded+reserved,
            "stop_reason":reason,"error":str(d.get("error"))[:600] if d.get("error") else None}
