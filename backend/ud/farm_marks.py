"""Profile-specific auto-farm marks. Caller holds the common economy lock.

Daily credit is lazy: the first claim, reservation or earned mark on a UTC day
credits five; no mutation on an ordinary GET. Unspent credits never expire.
All credits and reservations participate in the originating DB transaction.
"""
from datetime import datetime, timezone, timedelta, date
import hashlib
from fastapi import HTTPException
from sqlalchemy import select
from .db import Entry, now
from .progression import CAP,is_progression,drop_odds
from .content import read

KIND="farm_marks"
DAILY=5
# One additional mark per successful roll; basis points by actual challenge tier.
CHANCES=(500,750,1000,1500,2000,2500)
def daily_allowance(a=None):
    if a is not None:
        from .custom_combat_rules import account_progression
        p=account_progression(a)
        if p and p["daily_farm_marks"] is not None:return p["daily_farm_marks"]
    return read("progression")["farm_marks"]["daily"]
def chances():return read("progression")["farm_marks"]["chances"]
def cost_per_run():return read("progression")["farm_marks"].get("cost_per_run",1)

def day_info(ts=None):
    d=datetime.fromtimestamp(now() if ts is None else ts,tz=timezone.utc).date()
    return d.isoformat(),datetime.combine(d+timedelta(days=1),datetime.min.time(),timezone.utc).isoformat()

def validate_wallet(d):
    if not isinstance(d,dict) or set(d)!={"balance","last_day"} or type(d["balance"]) is not int or not 0<=d["balance"]<=CAP:
        raise ValueError("Invalid auto-farm marks wallet")
    day=d["last_day"]
    if day is not None and (not isinstance(day,str) or date.fromisoformat(day).isoformat()!=day):
        raise ValueError("Invalid auto-farm mark credit date")
    return dict(d)

def wallet(db,a):
    e=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND))
    return e,dict(e.data) if e else {"balance":0,"last_day":None}

def _save(db,a,e,d):
    if e:e.data=d
    else:db.add(Entry(owner=a.id,kind=KIND,name="Auto-farm marks",data=d))

def view(db,a,ts=None):
    day,reset=day_info(ts)
    if not is_progression(a):
        return {"unlimited":True,"balance":None,"claimable":False,"daily":0,"cost_per_run":cost_per_run(),"day":day,"resets_at":reset,"chances":list(chances())}
    _,d=wallet(db,a);eligible=d["last_day"] is None or d["last_day"]<day
    return {"unlimited":False,"balance":min(CAP,d["balance"]+(daily_allowance(a) if eligible else 0)),
            "stored_balance":d["balance"],"last_day":d["last_day"],"claimable":eligible,
            "daily":daily_allowance(a),"cost_per_run":cost_per_run(),"day":day,"resets_at":reset,"chances":list(chances())}

def credit(db,a,amount=0,ts=None):
    """Credit current day's allowance and optional earned marks exactly once."""
    if not is_progression(a):return 0
    day,_=day_info(ts);e,d=wallet(db,a)
    if d["last_day"] is None or d["last_day"]<day:
        d["balance"]=min(CAP,d["balance"]+daily_allowance(a));d["last_day"]=day
    actual=min(amount,CAP-d["balance"]);d["balance"]+=actual
    _save(db,a,e,d)
    return actual

def reserve(db,a,count,partial=False):
    if not is_progression(a):return 0
    credit(db,a)
    e,d=wallet(db,a)
    n=min(count,d["balance"]) if partial else count
    if n>d["balance"]:raise HTTPException(409,"Not enough auto-farm marks")
    d["balance"]-=n;_save(db,a,e,d)
    return n

def refund(db,a,n):
    if n and is_progression(a):
        try:credit(db,a,n)
        except KeyError:
            # Missing modules must not trap reserved account-local marks.
            # Daily grant resumes when the original module is reinstalled.
            e,d=wallet(db,a);d["balance"]=min(CAP,d["balance"]+n);_save(db,a,e,d)

def reward_chance(s):
    mode=s.get("mode")
    if mode=="tower":return chances()[min(5,(int(s.get("tower_floor",1))-1)//7)] if s.get("tower_eligible") else 0
    if mode=="bounty":return chances()[{"street":1,"veteran":3,"legendary":5}.get(s.get("bounty_slot"),0)] if s.get("bounty_eligible") else 0
    if mode in ("daily_boss","weekly_challenge"):
        return chances()[4 if mode=="daily_boss" else 3] if s.get("challenge_eligible") else 0
    if mode not in ("arena","campaign","survival","boss","raid"):return 0
    odds=drop_odds(s)
    return chances()[odds["tier"]-1] if odds else 0

def reward_battle(db,a,row,s):
    if not is_progression(a) or s.get("winner")!="A" or s.get("farm_id") or s.get("rewards",{}).get("practice"):return 0
    chance=reward_chance(s)
    if not chance:return 0
    from .custom_combat_rules import optional_chance,reward_scale
    chance=optional_chance(s,"farm_mark_chance",chance)
    # Stable for the persisted authoritative battle; unrelated to the client's
    # chosen equipment, UI speed or combat seed. Settlement guards repeat calls.
    roll=int.from_bytes(hashlib.sha256(f"farm-mark-v1:{a.id}:{row.id}".encode()).digest()[:8],"big")%10000
    return credit(db,a,reward_scale(s,1,"farm_marks") if roll<chance else 0)
