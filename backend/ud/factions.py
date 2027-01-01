"""Earned reputation, faction credits, daily/weekly contracts and shops.

The eight built-in factions are separate from editable custom families.
Character affiliation comes from a stable seed; AI lore never sets mechanics.
"""
import copy,secrets
from datetime import datetime,timezone,date,timedelta
from collections import Counter
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Account,Character,get_db,uid,now
from .auth import account
from .gear_rules import gear_lock,roll_gear
from .faction_rules import TIERS,CONTRACTS,reputation_factions,reputation_for,reputation_icon,tier_for,shop_offers

KIND="faction_progress"
REPUTATION_CAP=1_000_000
CREDIT_CAP=1_000_000
COUNTER_CAP=1_000_000_000
router=APIRouter(prefix="/api/factions")

def _blank_contract(key=None):return {"key":key,"progress":0,"claimed":False}

def regional_enabled():
    from .content import read
    return read("regional_campaign",{}).get("enabled") is True
def blank_progress():
    return {"version":1,"factions":{id:{"reputation":0,"credits":0,"credits_earned":0,"wins":0,
                "contracts_claimed":0,"daily":_blank_contract(),"weekly":_blank_contract(),**({"regional_awards":0} if regional_enabled() else {})} for id in reputation_factions()}}

def _count(v,cap):
    if type(v) is not int or not 0<=v<=cap:raise ValueError("Invalid faction balance")
    return v

def validate_progress(data):
    """Canonical profile-only persistent economy; static IDs never remapped."""
    if not isinstance(data,dict) or data.get("version")!=1 or set(data)!={"version","factions"} or not isinstance(data["factions"],dict) or not set(data["factions"])<=set(reputation_factions()):
        raise ValueError("Invalid faction progress")
    result=blank_progress()
    for id,old in data["factions"].items():
        target=result["factions"][id]
        if regional_enabled() and isinstance(old,dict) and 'regional_awards' not in old:old={**old,'regional_awards':0}
        if not isinstance(old,dict) or set(old)!=set(target):raise ValueError("Invalid faction entry")
        if regional_enabled():target['regional_awards']=_count(old['regional_awards'],500)
        for key,cap in (("reputation",REPUTATION_CAP),("credits",CREDIT_CAP),("credits_earned",COUNTER_CAP),("wins",COUNTER_CAP),("contracts_claimed",COUNTER_CAP)):
            target[key]=_count(old[key],cap)
        if target["credits"]>target["credits_earned"]:raise ValueError("Impossible faction credit balance")
        if target["contracts_claimed"]>target["wins"] or target["reputation"]>10*target.get('regional_awards',0)+26*target["wins"]+max(x["reputation"] for x in CONTRACTS.values())*target["contracts_claimed"] or target["credits_earned"]>5*target.get('regional_awards',0)+13*target["wins"]+max(x["credits"] for x in CONTRACTS.values())*target["contracts_claimed"]:raise ValueError("Impossible faction progress")
        for period in CONTRACTS:
            slot=old[period]
            if not isinstance(slot,dict) or set(slot)!={"key","progress","claimed"} or type(slot["claimed"]) is not bool:raise ValueError("Invalid faction contract")
            key=slot["key"];progress=_count(slot["progress"],COUNTER_CAP)
            if key is not None:
                if not isinstance(key,str) or len(key)!=10:raise ValueError("Invalid faction contract period")
                parsed=date.fromisoformat(key)
                if parsed.isoformat()!=key or (period=="weekly" and parsed.weekday()!=0):raise ValueError("Invalid faction contract period")
            elif progress or slot["claimed"]:raise ValueError("Missing faction contract period")
            if progress>target["wins"]:raise ValueError("Impossible faction contract progress")
            if slot["claimed"] and progress<CONTRACTS[period]["target"]:raise ValueError("Uncompleted faction contract")
            target[period]={"key":key,"progress":progress,"claimed":slot["claimed"]}
    return result

def merge_progress(old,new):
    a=validate_progress(old);b=validate_progress(new)
    for id,x in a["factions"].items():
        y=b["factions"][id]
        # Sandbox imports preserve the strongest progress rather than minting
        # additive credits from two archived copies. Progression restore is fresh-only.
        for k in ("reputation","credits","credits_earned","wins","contracts_claimed",*(['regional_awards'] if regional_enabled() else [])):x[k]=max(x[k],y[k])
        for period in CONTRACTS:
            first,second=x[period],y[period]
            if (first["key"] or "")<(second["key"] or ""):x[period]=second
            elif first["key"]==second["key"]:
                first["progress"]=max(first["progress"],second["progress"]);first["claimed"]|=second["claimed"]
    return a

def _get(db,owner):
    row=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==KIND))
    if not row:return None,blank_progress()
    data=copy.deepcopy(row.data)
    # Additive faction definitions preserve older earned records; unknown IDs
    # are retained privately rather than silently erased on a read.
    for id,entry in blank_progress()["factions"].items():
        data["factions"].setdefault(id,entry)
        if regional_enabled():data['factions'][id].setdefault('regional_awards',0)
    return row,data

def _save(db,owner,row,progress):
    if row:row.data=progress
    else:db.add(Entry(owner=owner,kind=KIND,name="Faction reputation",data=progress))

def period_key(period,ts=None):
    today=datetime.fromtimestamp(now() if ts is None else ts,timezone.utc).date()
    if period=="weekly":today-=timedelta(days=today.weekday())
    return today.isoformat()

def _slot(f,period,key,mutate=False):
    old=f[period]
    if old["key"]==key:return old
    if old["key"] and old["key"]>key:return None # cannot replay old claims after clock rollback
    slot=_blank_contract(key)
    if mutate:f[period]=slot
    return slot

def _grant(f,rep,credits):
    before=f["reputation"];cb=f["credits"]
    f["reputation"]=min(REPUTATION_CAP,before+rep)
    f["credits"]=min(CREDIT_CAP,cb+credits)
    f["credits_earned"]=min(COUNTER_CAP,f["credits_earned"]+f["credits"]-cb)
    return f["reputation"]-before,f["credits"]-cb

def grant_regional_award(db,a,id,reputation):
    if not regional_enabled() or id not in reputation_factions() or type(reputation) is not int or not 0<=reputation<=10:return []
    row,data=_get(db,a.id);f=data["factions"][id]
    if f.get("regional_awards",0)>=500:return []
    f["regional_awards"]=f.get("regional_awards",0)+1
    rep,credits=_grant(f,reputation,reputation//2)
    _save(db,a.id,row,data);return {"reputation":rep,"credits":credits}

def eligible(s):
    if s.get("status")!="complete" or s.get("winner")!="A":return False
    mode=s.get("mode")
    if mode=="tower":return s.get("tower_eligible") is True
    if mode=="bounty":return s.get("bounty_eligible") is True
    if mode in ("daily_boss","weekly_challenge"):return s.get("challenge_eligible") is True
    if mode not in ("arena","campaign","survival","boss","raid"):return False
    if mode=="raid" and (type(s.get("raid_total")) is not int or s["raid_total"]<1 or s.get("raid_stage")!=s["raid_total"]):return False
    if mode=="survival" and s.get("wave",1)<s.get("waves",1):return False
    return True

def record_battle(db,a,s,ts=None):
    """Call only from final authoritative settlement, under economy lock."""
    if not eligible(s) or s.get("faction_reputation_recorded"):return []
    orig=s.get("original_a",[])
    ids={c.get("id") for c in orig if c.get("id")}
    if not ids:ids={u.get("character") for u in s.get("units",[]) if u.get("side")=="A" and u.get("character")}
    owned={c.id:c for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids),Character.enemy==False,Character.deleted==False))}
    if not owned:return []
    snapshots={c.get("id"):c.get("state",{}) for c in orig if c.get("id")}
    counts=Counter(reputation_for(snapshots.get(id) or c.state) for id,c in owned.items())
    # Rewards scale with actual enemy rank, not arbitrary supplied difficulty.
    enemy_rank=max((int(u.get("rank",1)) for u in s.get("units",[]) if u.get("side")=="B"),default=1)
    from .content import ranks
    enemy_rank=max(1,min(max(ranks()),enemy_rank))
    extra={"arena":0,"campaign":1,"survival":2,"boss":5,"raid":8,"tower":3,"bounty":4}.get(s["mode"],0)
    row,data=_get(db,a.id);changes=[]
    ts=now() if ts is None else ts
    for id,n in sorted((i,n) for i,n in counts.items() if i in reputation_factions()):
        f=data["factions"][id];before=tier_for(f["reputation"])["index"]
        rp=5+extra+2*min(4,n-1)+enemy_rank-1
        from .custom_combat_rules import reward_scale
        earned_rep,earned_credits=_grant(f,reward_scale(s,rp,"reputation"),reward_scale(s,(rp+1)//2,"faction_credits"))
        f["wins"]=min(COUNTER_CAP,f["wins"]+1)
        for period in CONTRACTS:
            slot=_slot(f,period,period_key(period,ts),True)
            if slot is not None:slot["progress"]=min(COUNTER_CAP,slot["progress"]+1)
        changes.append({"id":id,"name":reputation_factions()[id]["name"],"icon_key":reputation_icon(id),"reputation":earned_rep,"credits":earned_credits,
                        "total_reputation":f["reputation"],"total_credits":f["credits"],"tier":tier_for(f["reputation"]),
                        "tier_up":tier_for(f["reputation"])["index"]>before})
    _save(db,a.id,row,data);s["faction_reputation_recorded"]=True
    return changes

def _contract_view(f,period,ts=None):
    key=period_key(period,ts);slot=_slot(f,period,key)
    rule=CONTRACTS[period];progress=slot["progress"] if slot else 0
    return {"period":period,"key":key,**rule,"progress":progress,"claimed":bool(slot and slot["claimed"]),
            "claimable":bool(slot and not slot["claimed"] and progress>=rule["target"]),"clock_blocked":slot is None}

def _public(data,id,chars=0):
    f=data["factions"][id];tier=tier_for(f["reputation"])
    return {**reputation_factions()[id],"icon_key":reputation_icon(id),"members":chars,"reputation":f["reputation"],"credits":f["credits"],"credits_earned":f["credits_earned"],
            "wins":f["wins"],"contracts_claimed":f["contracts_claimed"],**({"regional_awards":f.get("regional_awards",0)} if regional_enabled() else {}),"tier":tier,
            "contracts":[_contract_view(f,p) for p in CONTRACTS],
            "offers":[{**offer,"unlocked":tier["index"]>=offer["tier"],"affordable":tier["index"]>=offer["tier"] and f["credits"]>=offer["cost"]} for offer in shop_offers(id)]}

@router.get("")
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    _,data=_get(db,a.id)
    counts=Counter(reputation_for(c.state) for c in db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False,Character.archived==False)))
    from .content import read
    return {"dimension":read("factions").get("reputation_dimension","faction"),"factions":[_public(data,id,counts[id]) for id in reputation_factions()],
            "tiers":[{"index":i,"threshold":threshold,"name":name} for i,(threshold,name) in enumerate(TIERS)]}

class ClaimContract(BaseModel):
    period:str=Field(max_length=8)
    key:str=Field(min_length=10,max_length=10)

@router.post("/{id}/contracts/claim")
def claim_contract(id:str,b:ClaimContract,db=Depends(get_db),a:Account=Depends(account)):
    if id not in reputation_factions():raise HTTPException(404,"Unknown faction")
    if b.period not in CONTRACTS:raise HTTPException(422,"Unknown faction contract period")
    with gear_lock:
        db.refresh(a)
        key=period_key(b.period)
        if b.key!=key:raise HTTPException(409,"Faction contract period reset; refresh")
        row,data=_get(db,a.id);f=data["factions"][id]
        slot=_slot(f,b.period,key,True)
        rule=CONTRACTS[b.period]
        if slot is None:raise HTTPException(409,"Faction contract clock moved backwards")
        if slot["claimed"]:raise HTTPException(409,"Faction contract already claimed")
        if slot["progress"]<rule["target"]:raise HTTPException(409,"Faction contract is not complete")
        rep,credits=_grant(f,rule["reputation"],rule["credits"])
        slot["claimed"]=True;f["contracts_claimed"]=min(COUNTER_CAP,f["contracts_claimed"]+1)
        _save(db,a.id,row,data);db.commit()
        return {"claimed":b.period,"reputation":rep,"credits":credits,"faction":_public(data,id)}

class BuyOffer(BaseModel):
    offer:str=Field(min_length=1,max_length=50)
    expected_credits:int|None=Field(default=None,ge=0,le=CREDIT_CAP)

@router.post("/{id}/buy")
def buy(id:str,b:BuyOffer,db=Depends(get_db),a:Account=Depends(account)):
    if id not in reputation_factions():raise HTTPException(404,"Unknown faction")
    offer=next((x for x in shop_offers(id) if x["id"]==b.offer),None)
    if not offer:raise HTTPException(404,"Unknown faction shop offer")
    with gear_lock:
        db.refresh(a);row,data=_get(db,a.id);f=data["factions"][id]
        if b.expected_credits is not None and f["credits"]!=b.expected_credits:raise HTTPException(409,"Faction balance changed; refresh")
        if tier_for(f["reputation"])["index"]<offer["tier"]:raise HTTPException(409,"Faction reputation tier required")
        if f["credits"]<offer["cost"]:raise HTTPException(409,"Insufficient faction credits")
        f["credits"]-=offer["cost"];result={"spent":offer["cost"]}
        if offer["kind"]=="gear":
            item=roll_gear(secrets.randbelow(2**31),offer["rank"],offer["level"],"normal",offer["set_id"],force_slot=offer["slot"])
            item_id=uid();item.update(id=item_id,source={"mode":"faction_shop","faction_id":id,"offer":offer["id"],"rank":offer["rank"],"level":offer["level"]})
            db.add(Entry(id=item_id,owner=a.id,kind="gear",name=item["name"],data=item));result["item"]=item
        else:
            from .gear import _change_materials
            result["materials"]=_change_materials(db,a,offer["materials"])
        _save(db,a.id,row,data);db.commit()
        return {**result,"faction":_public(data,id)}
