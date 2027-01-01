"""Owner-local rotating UTC contracts, claimable achievements and daily login rewards.

Combat progress is recorded only inside authoritative settlement. A preview or
simulation never changes counters. Claims, rewards and their journal are one
transaction under the same lock as the game's other economy paths.
"""
from datetime import datetime,timezone,timedelta,date
import copy
import hashlib
import random
import secrets
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Account,Character,Battle,get_db,uid,now
from .auth import account
from .gear_rules import gear_lock,roll_gear,empty_materials,MATERIAL_KEYS
from .progression import TOKENS,REWARDED_MODES,is_progression,balances,CAP

router=APIRouter(prefix="/api/contracts")
JOURNAL_KIND="quest_journal"
MAX_COUNT=1_000_000_000
METRICS=("wins","arena","campaign","survival","boss","raid","tower","hard","kills","damage","healing","uses","loot")
SANDBOX_VALUES={"standard":4,"elite":8,"rare":14,"epic":22,"legendary":30,"mythic":45}

def reward(training=0,promotion=0,tokens=None,materials=None,gear=None):
    return {"training":training,"promotion":promotion,"tokens":tokens or {},"materials":materials or {},"gear_specs":gear or []}

def task(id,name,metric,target,label,rewards):
    return {"id":id,"name":name,"metric":metric,"target":target,"label":label,
            "reward":{**rewards,"farm_marks":1 if id.startswith("d_") else 2 if id.startswith("w_") else 3}}

from .world_rules import rule, RuleList
D=RuleList("quests","daily_groups")
W=RuleList("quests","weekly_groups")
A=RuleList("quests","achievements")
LOGIN=RuleList("quests","login_rewards")

def daily_groups():return rule("quests","daily_groups")
def weekly_groups():return rule("quests","weekly_groups")
def achievement_defs():
    from .compendium import milestone_definitions
    return [*rule("quests","achievements"),*milestone_definitions()]
def login_rewards():return rule("quests","login_rewards")
def achievement(id,name,metric,target,label,rewards,category):
    return {**task(id,name,metric,target,label,rewards),"category":category}
def achievement_map():return {x["id"]:x for x in achievement_defs()}

def utc_now(ts=None):
    return datetime.fromtimestamp(now() if ts is None else ts,tz=timezone.utc)

def period_info(period,ts=None):
    t=utc_now(ts);day=t.date();start=day if period=="daily" else day-timedelta(days=day.weekday())
    end=start+timedelta(days=1 if period=="daily" else 7)
    return {"period":period,"key":start.isoformat(),"starts_at":datetime.combine(start,datetime.min.time(),timezone.utc).isoformat(),
            "resets_at":datetime.combine(end,datetime.min.time(),timezone.utc).isoformat()}

def rotation(period,key):
    groups=daily_groups() if period=="daily" else weekly_groups()
    rng=random.Random(int.from_bytes(hashlib.sha256((rule("quests","rotation_salt")+":"+period+":"+key).encode()).digest()[:8],"big"))
    return [copy.deepcopy(rng.choice(group)) for group in groups]

def blank_slot(key=None):
    return {"key":key,"progress":{},"claimed":[]}

def blank_journal():
    return {"version":1,"daily":blank_slot(),"weekly":blank_slot(),"achievements_claimed":[],"login":{"count":0,"last_day":None}}

def _date(value):
    if not isinstance(value,str):raise ValueError("Invalid journal date")
    parsed=date.fromisoformat(value)
    if parsed.isoformat()!=value:raise ValueError("Invalid journal date")
    return parsed

def _counter(x):
    return type(x) is int and 0<=x<=MAX_COUNT

def validate_journal(data):
    """Portable profile state is bounded and contains only stable IDs/dates."""
    if not isinstance(data,dict) or set(data)!={"version","daily","weekly","achievements_claimed","login"} or data["version"]!=1:raise ValueError("Invalid quest journal")
    for period in ("daily","weekly"):
        s=data[period]
        if not isinstance(s,dict) or set(s)!={"key","progress","claimed"}:raise ValueError("Invalid contract period")
        if s["key"] is None:
            if s["claimed"] or s["progress"]:raise ValueError("Missing contract period")
            allowed=set()
        else:
            d=_date(s["key"])
            if period=="weekly" and d.weekday()!=0:raise ValueError("Invalid weekly period")
            allowed={x["id"] for x in rotation(period,s["key"])}
        if not isinstance(s["progress"],dict) or any(k not in METRICS or not _counter(v) for k,v in s["progress"].items()):raise ValueError("Invalid contract progress")
        if not isinstance(s["claimed"],list) or any(not isinstance(x,str) or x not in allowed for x in s["claimed"]) or len(set(s["claimed"]))!=len(s["claimed"]):raise ValueError("Invalid contract claims")
    ac=data["achievements_claimed"];allowed_achievements=achievement_map()
    if not isinstance(ac,list) or any(not isinstance(x,str) or x not in allowed_achievements for x in ac) or len(set(ac))!=len(ac):raise ValueError("Invalid achievement claims")
    login=data["login"]
    if not isinstance(login,dict) or set(login)!={"count","last_day"} or not _counter(login["count"]):raise ValueError("Invalid login claims")
    if login["last_day"] is None:
        if login["count"]:raise ValueError("Missing login date")
    else:
        _date(login["last_day"])
        if not login["count"]:raise ValueError("Invalid login count")
    return copy.deepcopy(data)

def merge_journal(old,new):
    a=validate_journal(old);b=validate_journal(new)
    for period in ("daily","weekly"):
        x,y=a[period],b[period]
        if (x["key"] or "")<(y["key"] or ""):a[period]=y
        elif x["key"]==y["key"]:
            x["progress"]={k:max(x["progress"].get(k,0),y["progress"].get(k,0)) for k in set(x["progress"])|set(y["progress"])}
            x["claimed"]=sorted(set(x["claimed"])|set(y["claimed"]))
    a["achievements_claimed"]=sorted(set(a["achievements_claimed"])|set(b["achievements_claimed"]))
    a["login"]={"count":max(a["login"]["count"],b["login"]["count"]),"last_day":max(a["login"]["last_day"] or "",b["login"]["last_day"] or "") or None}
    return a

def _journal(db,owner):
    row=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==JOURNAL_KIND))
    return row,copy.deepcopy(row.data) if row else blank_journal()

def _save(db,a,row,journal):
    if row:row.data=journal
    else:db.add(Entry(owner=a.id,kind=JOURNAL_KIND,name="Quest journal",data=journal))

def _slot(journal,period,key,mutate=False):
    old=journal[period]
    if old["key"]==key:return old
    # A clock moving backwards must not create another copy of a past claim.
    if old["key"] and old["key"]>key:return None
    s=blank_slot(key)
    if mutate:journal[period]=s
    return s

def eligible_win(s):
    if s.get("status")!="complete" or s.get("winner")!="A":return False
    mode=s.get("mode")
    if mode=="tower":return s.get("tower_eligible") is True
    if mode=="bounty":return s.get("bounty_eligible") is True
    if mode in ("daily_boss","weekly_challenge"):return s.get("challenge_eligible") is True
    if mode not in REWARDED_MODES:return False
    if mode=="raid" and s.get("raid_stage")!=s.get("raid_total"):return False
    if mode=="survival" and s.get("wave",1)<s.get("waves",1):return False
    return True

def _number(x):
    return max(0,int(x)) if isinstance(x,(int,float)) and not isinstance(x,bool) and 0<=x<=MAX_COUNT else 0

def battle_metrics(s):
    if not eligible_win(s):return {}
    mode=s["mode"]
    rec=list(s.get("prior_records",{}).values())+[u.get("record",{}) for u in s.get("units",[]) if u.get("side")=="A"]
    return {"wins":1,mode:1,"hard":int(s.get("difficulty") in ("hard","expert")),
            **{name:sum(_number(r.get(name,0)) for r in rec) for name in ("kills","damage","healing")},
            "uses":sum(_number(n) for r in rec for n in r.get("uses",{}).values()),
            "loot":len((s.get("rewards") or {}).get("loot",[]))}

def record_battle(db,a,row,s,ts=None):
    """Called once after actual final reward settlement, before commit."""
    if s.get("contracts_recorded"):return
    values=battle_metrics(s)
    if not values:return
    entry,journal=_journal(db,a.id)
    ts=now() if ts is None else ts
    for period in ("daily","weekly"):
        key=period_info(period,ts)["key"]
        slot=_slot(journal,period,key,True)
        if slot is not None:
            for k,v in values.items():
                if k in METRICS and v:slot["progress"][k]=min(MAX_COUNT,slot["progress"].get(k,0)+v)
    s["contracts_recorded"]=True
    _save(db,a,entry,journal)

def achievement_metrics(db,a):
    metrics=dict.fromkeys(METRICS,0)
    # Historic completions still count for one-time achievement rewards.
    # Current UTC contracts only count newly settled journal events.
    for s in db.scalars(select(Battle.state).where(Battle.owner==a.id,Battle.status=="complete",Battle.mode.in_((*REWARDED_MODES,"tower","bounty","daily_boss","weekly_challenge")))):
        for k,v in battle_metrics(s).items():
            if k in metrics:metrics[k]=min(MAX_COUNT,metrics[k]+v)
    chars=list(db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False)))
    metrics.update(roster=len(chars),max_rank=max([c.rank for c in chars],default=0),max_level=max([c.level for c in chars],default=0),
                   classes=len({c.archetype for c in chars}),
                   training_total=sum(sum(_number(v) for v in c.state.get("training",{}).values()) for c in chars),
                   promotions=sum(max(0,c.rank-c.state.get("original_rank",c.rank)) for c in chars),
                   talent_max=max([sum(_number(v) for v in c.state.get("talents",{}).values()) for c in chars],default=0))
    metrics["set_pieces"]=0
    for c in chars:
        counts={}
        for item in c.state.get("equipment",{}).values():
            if isinstance(item,dict) and item.get("generated") and item.get("set_id") and c.rank>=item.get("rank",1) and c.level>=item.get("required_level",1):
                key=item["set_id"];counts[key]=counts.get(key,0)+1
        metrics["set_pieces"]=max(metrics["set_pieces"],max(counts.values(),default=0))
    metrics.update(campaign_clear=0,boss_clear=0,raid_clear=0,tower_floor=0,gear_upgrade=0,expedition_claims=0)
    for row in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind.in_(("progress","boss_progress","raid_progress","tower_progress","gear","expedition")))):
        if row.kind=="gear":metrics["gear_upgrade"]=max(metrics["gear_upgrade"],_number(row.data.get("upgrade_level",0)))
        elif row.kind=="tower_progress":metrics["tower_floor"]=max(metrics["tower_floor"],_number(row.data.get("highest_floor",0)))
        elif row.kind=="expedition":metrics["expedition_claims"]+=int(row.data.get("status")=="claimed")
        else:
            key={"progress":"campaign_clear","boss_progress":"boss_clear","raid_progress":"raid_clear"}[row.kind]
            metrics[key]=max(metrics[key],len(set(row.data.get("completed",[]))))
    from .db import Job
    metrics["generated"]=sum(not j.get("test") and not j.get("target") and not j.get("enemy") for j in db.scalars(select(Job.payload).where(Job.owner==a.id,Job.status=="complete")))
    from .compendium import achievement_metrics as compendium_metrics
    metrics.update(compendium_metrics(db,a,chars))
    return metrics

def effective_reward(a,plan):
    r=copy.deepcopy(plan)
    r["farm_marks"]=r.get("farm_marks",0) if is_progression(a) else 0
    if not is_progression(a) and r["tokens"]:
        r["training"]+=sum(SANDBOX_VALUES[k]*n for k,n in r["tokens"].items())
        r["tokens"]={}
    return r

def grant_reward(db,a,plan,kind,id):
    from .gear import _change_materials
    reward=effective_reward(a,plan)
    def credit(field,amount):
        actual=max(0,min(amount,CAP-getattr(a,field)))
        setattr(a,field,getattr(a,field)+actual)
        return actual
    got={"tokens":{},"materials":{},"gear":[],"training":credit("training",reward["training"]),"promotion":credit("points",reward["promotion"])}
    if reward["tokens"]:
        wallet=balances(a)
        for token,n in reward["tokens"].items():
            actual=min(n,CAP-wallet[token]);wallet[token]+=actual
            if actual:got["tokens"][token]=actual
        a.recruit_tokens=wallet
    if reward["materials"]:
        got["materials"]={k:v for k,v in _change_materials(db,a,reward["materials"]).items() if v}
    for spec in reward["gear_specs"]:
        item=roll_gear(secrets.randbelow(2**31),spec["rank"],spec["level"])
        item.update(id=uid(),source={"mode":kind,"mission":id,"rank":spec["rank"],"level":spec["level"]})
        db.add(Entry(id=item["id"],owner=a.id,kind="gear",name=item["name"],data=item))
        got["gear"].append(copy.deepcopy(item))
    from .farm_marks import credit as credit_farm_marks
    got["farm_marks"]=credit_farm_marks(db,a,reward["farm_marks"]) if reward["farm_marks"] else 0
    return got

def _view_task(a,x,progress,claimed,blocked=False):
    value=x["target"] if claimed else min(x["target"],max(0,progress))
    return {**x,"reward":effective_reward(a,x["reward"]),"progress":value,"claimed":claimed,"claimable":not blocked and not claimed and value>=x["target"]}

def view(db,a,ts=None):
    _,journal=_journal(db,a.id)
    ts=now() if ts is None else ts
    result={}
    for period in ("daily","weekly"):
        info=period_info(period,ts);key=info["key"]
        slot=_slot(journal,period,key)
        result[period]={**info,"clock_blocked":slot is None,"tasks":[_view_task(a,x,(slot or blank_slot())["progress"].get(x["metric"],0),x["id"] in (slot or blank_slot())["claimed"],slot is None) for x in rotation(period,key)]}
    metrics=achievement_metrics(db,a)
    result["achievements"]=[_view_task(a,x,metrics.get(x["metric"],0),x["id"] in journal["achievements_claimed"]) for x in achievement_defs()]
    result["login"]=login_view(a,journal,ts)
    from .farm_marks import view as farm_mark_view
    result["marks"]=farm_mark_view(db,a,ts)
    result["game_mode"]=getattr(a,"game_mode","sandbox")
    return result

def login_view(a,journal,ts=None):
    day=period_info("daily",ts);login=journal["login"];index=login["count"]%len(LOGIN)
    return {**day,"count":login["count"],"last_day":login["last_day"],"next_step":index+1,
            "claimable":not login["last_day"] or login["last_day"]<day["key"],"clock_blocked":bool(login["last_day"] and login["last_day"]>day["key"]),
            "cycle":[{"step":i+1,"reward":effective_reward(a,r)} for i,r in enumerate(LOGIN)]}

@router.get("/login")
def get_login(db=Depends(get_db),a:Account=Depends(account)):
    _,journal=_journal(db,a.id)
    return login_view(a,journal)

@router.get("")
def get_contracts(db=Depends(get_db),a:Account=Depends(account)):
    return view(db,a)

class ContractClaim(BaseModel):
    period:str=Field(max_length=8)
    period_key:str=Field(max_length=10)
    id:str=Field(max_length=60)

@router.post("/claim")
def claim_contract(b:ContractClaim,db=Depends(get_db),a:Account=Depends(account)):
    if b.period not in ("daily","weekly"):raise HTTPException(422,"Unknown contract period")
    with gear_lock:
        db.refresh(a)
        key=period_info(b.period)["key"]
        if b.period_key!=key:raise HTTPException(409,"Contract period reset; refresh")
        row,journal=_journal(db,a.id)
        slot=_slot(journal,b.period,key,True)
        if slot is None:raise HTTPException(409,"Contract clock moved backwards")
        x=next((x for x in rotation(b.period,key) if x["id"]==b.id),None)
        if not x:raise HTTPException(404,"Unknown contract for this period")
        if b.id in slot["claimed"]:raise HTTPException(409,"Contract reward already claimed")
        if slot["progress"].get(x["metric"],0)<x["target"]:raise HTTPException(409,"Contract is not complete")
        got=grant_reward(db,a,x["reward"],"contract",b.id)
        slot["claimed"].append(b.id);_save(db,a,row,journal);db.commit()
        return {"claimed":b.id,"reward":got}

@router.post("/achievements/{id}/claim")
def claim_achievement(id:str,db=Depends(get_db),a:Account=Depends(account)):
    x=achievement_map().get(id)
    if not x:raise HTTPException(404,"Unknown achievement")
    with gear_lock:
        db.refresh(a);row,journal=_journal(db,a.id)
        if id in journal["achievements_claimed"]:raise HTTPException(409,"Achievement reward already claimed")
        if achievement_metrics(db,a).get(x["metric"],0)<x["target"]:raise HTTPException(409,"Achievement is not complete")
        got=grant_reward(db,a,x["reward"],"achievement",id)
        journal["achievements_claimed"].append(id);_save(db,a,row,journal);db.commit()
        return {"claimed":id,"reward":got}

class LoginClaim(BaseModel):
    day:str=Field(max_length=10)

@router.post("/login/claim")
def claim_login(b:LoginClaim,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        db.refresh(a)
        day=period_info("daily")["key"]
        if b.day!=day:raise HTTPException(409,"Login reward reset; refresh")
        row,journal=_journal(db,a.id);login=journal["login"]
        if login["last_day"] and login["last_day"]>=day:raise HTTPException(409,"Daily login reward already claimed")
        index=login["count"]%len(LOGIN)
        got=grant_reward(db,a,LOGIN[index],"login",f"step_{index+1}")
        login["count"]=min(MAX_COUNT,login["count"]+1);login["last_day"]=day
        _save(db,a,row,journal);db.commit()
        return {"claimed":day,"step":index+1,"reward":got}

class ClaimAll(BaseModel):
    # Optional period keys from the visible screen prevent claiming a new day's
    # rewards if its displayed preview expired while the user was reading it.
    daily_key:str|None=Field(default=None,max_length=10)
    weekly_key:str|None=Field(default=None,max_length=10)

@router.post("/claim-all")
def claim_all(b:ClaimAll|None=None,db=Depends(get_db),a:Account=Depends(account)):
    """Claim the entire currently ready set once, in one economy transaction."""
    with gear_lock:
        db.refresh(a)
        ts=now();keys={p:period_info(p,ts)["key"] for p in ("daily","weekly")}
        if b and ((b.daily_key is not None and b.daily_key!=keys["daily"]) or (b.weekly_key is not None and b.weekly_key!=keys["weekly"])):
            raise HTTPException(409,"Contract period reset; refresh")
        row,journal=_journal(db,a.id)
        # Snapshot eligibility before adding any reward gear/currency, so claims
        # can never recursively unlock further achievements within this action.
        metrics=achievement_metrics(db,a)
        picks=[]
        login=journal["login"]
        if not login["last_day"] or login["last_day"]<keys["daily"]:
            index=login["count"]%len(LOGIN)
            picks.append(("login",f"step_{index+1}",LOGIN[index],None))
        for period,key in keys.items():
            slot=_slot(journal,period,key,True)
            if slot is None:continue
            for x in rotation(period,key):
                if x["id"] not in slot["claimed"] and slot["progress"].get(x["metric"],0)>=x["target"]:
                    picks.append((period,x["id"],x["reward"],slot))
        for x in achievement_defs():
            if x["id"] not in journal["achievements_claimed"] and metrics.get(x["metric"],0)>=x["target"]:
                picks.append(("achievement",x["id"],x["reward"],None))
        total={"tokens":{},"materials":{},"gear":[],"training":0,"promotion":0,"farm_marks":0}
        claims=[]
        for kind,id,plan,slot in picks:
            paid=grant_reward(db,a,plan,"contract" if kind in keys else kind,id)
            claims.append({"kind":kind,"id":id})
            for k in ("training","promotion","farm_marks"):total[k]+=paid[k]
            for k in ("tokens","materials"):
                for name,n in paid[k].items():total[k][name]=total[k].get(name,0)+n
            total["gear"].extend(paid["gear"])
            if kind=="login":
                login["count"]=min(MAX_COUNT,login["count"]+1);login["last_day"]=keys["daily"]
            elif kind in keys:slot["claimed"].append(id)
            else:journal["achievements_claimed"].append(id)
        if claims:
            _save(db,a,row,journal);db.commit()
        return {"claimed":claims,"count":len(claims),"reward":total}
