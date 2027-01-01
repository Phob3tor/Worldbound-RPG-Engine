"""Calendar-bound fictional RPG events: authoritative restrictions and receipt-once rewards."""
import copy
import random
from datetime import date,timedelta
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select
from .auth import account
from .db import Entry,Account,get_db,now
from .daily import day_key,valid_day,expiry,daily_seed
from . import bosses,bounties
from .rpg import DAMAGE
from .content import classes
from .world_rules import rule
from .faction_rules import FACTIONS,FACTION_IDS,faction_for
from .progression import is_progression,balances,CAP

router=APIRouter(prefix="/api/challenges")
KIND="challenge_progress"
SLOTS={"daily_boss":("boss",),"weekly_challenge":("limited","allegiance")}

def week(day=None):
    day=date.fromisoformat(day or day_key())
    return (day-timedelta(days=day.weekday())).isoformat()

def current(mode):
    return day_key() if mode=="daily_boss" else week()

def receipt_name(mode,period):return mode+":"+period

def validate_progress(data):
    if not isinstance(data,dict) or set(data)!={"period","mode","completed"}:raise ValueError("Invalid challenge progress")
    mode=data["mode"];period=data["period"];completed=data["completed"]
    if not isinstance(mode,str) or mode not in SLOTS or not valid_day(period) or (mode=="weekly_challenge" and week(period)!=period):raise ValueError("Invalid challenge period")
    if not isinstance(completed,list) or any(not isinstance(x,str) or x not in SLOTS[mode] for x in completed) or len(set(completed))!=len(completed):raise ValueError("Invalid completed challenges")
    return {"period":period,"mode":mode,"completed":[x for x in SLOTS[mode] if x in completed]}

def merge_progress(old,new):
    a=validate_progress(old);b=validate_progress(new)
    if (a["mode"],a["period"])!=(b["mode"],b["period"]):raise ValueError("Challenge period mismatch")
    return validate_progress({**a,"completed":list(set(a["completed"]+b["completed"]))})

def progress(db,owner,mode,period):
    rows=list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND,Entry.name==receipt_name(mode,period))))
    data={"mode":mode,"period":period,"completed":[]}
    for row in rows:data=merge_progress(data,row.data)
    return rows,data

def seed(info):return daily_seed(info["mode"],info["period"],info["slot"])

def spec(mode,period,slot,progression=True):
    rng=random.Random(daily_seed(mode,period,slot))
    info={"id":mode+":"+period+":"+slot,"mode":mode,"period":period,"slot":slot,
          "restriction":{},"resistances":{}}
    rules=rule("challenges")
    if mode=="daily_boss":
        config=rules["daily"]
        ordinal=date.fromisoformat(period).toordinal();definitions=bosses.definitions()
        definition=definitions[ordinal%len(definitions)]
        # Fixed developed-roster target: meaningful variation in type resistance, never immunity.
        strong=DAMAGE[ordinal%len(DAMAGE)]
        weak=DAMAGE[(ordinal+1+(ordinal//len(DAMAGE))%(len(DAMAGE)-1))%len(DAMAGE)]
        info.update({k:config[k] for k in ("rank","level","size","difficulty","round_limit")})
        info.update(name=definition["name"],description=definition["description"],
                    boss_id=definition["id"],background=definition["background"],set_id=definition["set_id"],set_name=definition["set_name"],
                    resistances={strong:config["strong_resistance"],weak:config["weak_resistance"]},
                    archetypes=[definition["archetype"]]+[definition["minion_archetype"]]*(config["size"]-1),
                    reward={**config["reward"],"tokens":config["reward"]["tokens"] if progression else {}})
    else:
        config=rules["weekly"];trial=config[slot]
        if slot=="limited":
            base={"name":rules["limited_name"],"description":rules["limited_description"],"restriction":copy.deepcopy(trial["restriction"])}
        else:
            base={"name":rules["allegiance_name"],"description":rules["allegiance_description"],"restriction":{**trial["restriction"],"featured_faction":True}}
        variants=config.get("rotations",{}).get(slot,[])
        # Deterministic weekly rotation independent of opponent RNG; the same
        # slot/date receipt is never reissued for a second restriction.
        nweek=date.fromisoformat(period).toordinal()//7
        if variants:base=copy.deepcopy(variants[nweek%len(variants)])
        restriction=base["restriction"]
        featured=restriction.pop("featured_faction",False)
        if featured:
            faction=FACTION_IDS[nweek%len(FACTION_IDS)]
        else:
            faction=restriction.get("faction_id")
        if faction:
            f=FACTIONS[faction];restriction.update(faction_id=faction,faction_name=f["name"])
            set_id,set_name=f["set_id"],f["set_name"]
        else:
            b=bounties.config();set_id,set_name=b["set_id"],b["set_name"]
        info.update({k:base.get(k,trial[k]) for k in ("rank","level","size","difficulty")})
        info.update(name=base["name"],description=base["description"],restriction=restriction,set_id=set_id,set_name=set_name)
        background=rng.choice(bounties.BACKGROUNDS)
        pool=list(classes());size=info["size"]
        # Class choice is data-driven and still supports small mod catalogs:
        # take distinct classes until depleted, then allow opponents to repeat.
        chosen=rng.sample(pool,min(size,len(pool)))
        chosen.extend(rng.choice(pool) for _ in range(size-len(chosen)))
        info.update(round_limit=config["round_limit"],background=background,archetypes=chosen,
                    reward={**config["reward"],"tokens":config["reward"]["tokens"] if progression else {}})
    from .duels import rules as duel_rules
    dr=duel_rules()
    if dr.get("enabled") and mode=="weekly_challenge" and slot in dr.get("weekly_slots",[]):info.update(duel=True,size=1,archetypes=info["archetypes"][:1])
    return info

def attach(s,info):
    s["challenge"]=copy.deepcopy(info);s["challenge_id"]=info["id"]
    if info["mode"]=="daily_boss":
        boss=next(u for u in s["units"] if u["id"]=="B0")
        boss["resistances"].update(info["resistances"])
    return s

def encounters(info):
    if info["mode"]=="daily_boss":
        definition=next(x for x in bosses.definitions() if x["id"]==info["boss_id"])
        tier={"id":"street","label":"Daily","rank":info["rank"],"level":info["level"],"size":info["size"]}
        return bosses.opponents(definition,tier,seed(info)),(definition,tier)
    return bounties.opponents({**info,"day":info["period"]}),None

def check_team(info,team):
    r=info["restriction"]
    if "max_rank" in r and any(x["state"]["rank"]>r["max_rank"] for x in team):
        raise HTTPException(422,"All recruits must be four stars or lower" if r["max_rank"]==4 else f"All recruits must be {r['max_rank']} stars or lower")
    if "min_faction" in r and sum(faction_for(x["state"])==r["faction_id"] for x in team)<r["min_faction"]:
        raise HTTPException(422,"At least two recruits from the featured faction are required" if r["min_faction"]==2 else f"At least {r['min_faction']} recruits from the featured faction are required")
    if r.get("only_faction") and any(faction_for(x["state"])!=r["faction_id"] for x in team):
        raise HTTPException(422,"Every recruit must belong to the featured grouping")
    if len({faction_for(x["state"]) for x in team})<r.get("min_distinct_factions",0):
        raise HTTPException(422,"The team does not contain enough distinct groupings")
    chosen={x["state"].get("archetype") for x in team}
    if set(r.get("excluded_classes",[]))&chosen:raise HTTPException(422,"This challenge excludes a selected class")
    if set(r.get("required_classes",[]))-chosen:raise HTTPException(422,"This challenge requires additional classes")
    if r.get("excluded_gear_categories"):
        from .gear_rules import layout_view
        excluded=set(r["excluded_gear_categories"])
        for x in team:
            for anchor,item in x["state"].get("equipment",{}).items():
                if isinstance(item,dict) and layout_view(item,anchor)["category"] in excluded:
                    raise HTTPException(422,"This challenge excludes an equipped item category")

def resolve(db,a,mode,id):
    if not isinstance(id,str) or len(id.split(":"))!=3:raise HTTPException(422,"Select a rotating challenge")
    kind,period,slot=id.split(":")
    if kind!=mode or mode not in SLOTS or slot not in SLOTS[mode]:raise HTTPException(422,"Unknown rotating challenge")
    if period!=current(mode):raise HTTPException(409,"This challenge has rotated; refresh challenges")
    info=spec(mode,period,slot,is_progression(a))
    _,p=progress(db,a.id,mode,period);info["first_attempt"]=slot not in p["completed"]
    return info

def complete(db,a,info):
    try:
        mode=info["mode"];period=info["period"];slot=info["slot"]
        validate_progress({"mode":mode,"period":period,"completed":[slot]})
    except (ValueError,TypeError,KeyError):return False
    if period>current(mode):return False
    rows,p=progress(db,a.id,mode,period)
    if slot in p["completed"]:return False
    p=validate_progress({**p,"completed":[*p["completed"],slot]})
    if rows:
        for row in rows:row.data=copy.deepcopy(p)
    else:db.add(Entry(owner=a.id,kind=KIND,name=receipt_name(mode,period),data=p))
    return True

def reward_tokens(a,info):
    if not is_progression(a):return {}
    wanted=info["reward"]["tokens"];wallet=balances(a);result={}
    for k,n in wanted.items():
        grant=min(n,CAP-wallet[k]);wallet[k]+=grant
        if grant:result[k]=grant
    a.recruit_tokens=wallet
    return result

@router.get("")
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    from .arena import scene_media
    data={"server_time":now(),"groups":[]}
    for mode,slots in SLOTS.items():
        period=current(mode);_,p=progress(db,a.id,mode,period)
        reset=expiry(period)+(6*86400 if mode=="weekly_challenge" else 0)
        rows=[]
        for slot in slots:
            info=spec(mode,period,slot,is_progression(a));info["cleared"]=slot in p["completed"]
            info["background_media"]=scene_media(db,a,"boss:"+info["boss_id"] if mode=="daily_boss" else None,info["background"])
            rows.append(info)
        data["groups"].append({"mode":mode,"period":period,"expires":reset,"challenges":rows,"completed":len(p["completed"])})
    return data
