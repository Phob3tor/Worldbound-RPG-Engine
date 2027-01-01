"""Endgame tower: fixed fictional RPG encounters, sequential first-clear rewards."""
import copy
from fastapi import HTTPException
from sqlalchemy import select
from .db import Entry
from .gear_rules import equip_enemy
from .content import ranks
from .rpg import foundation,finalize,local_bio
from .progression import is_progression,balances,CAP

from .world_rules import rule,RuleList
# Floor count is currently fixed at 40 for compatibility with the game's
# milestone protocol; each module supplies the eight five-floor bands.
TOTAL=40
BANDS=RuleList("tower","bands")
COMPOSITIONS=RuleList("tower","compositions")

def config():
    return rule("tower")

def milestone_tokens():
    return {int(k):v for k,v in config()["milestone_tokens"].items()}

def valid_floor(value):
    return type(value) is int and 1<=value<=TOTAL

def validate_progress(data):
    if not isinstance(data,dict) or set(data)!={"highest_floor"} or type(data["highest_floor"]) is not int or not 0<=data["highest_floor"]<=TOTAL:
        raise ValueError("Invalid tower progress")
    return {"highest_floor":data["highest_floor"]}

def progress(db,owner):
    rows=list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind=="tower_progress")))
    # Imported or pre-release duplicate progress rows cannot double-pay prior floors.
    highest=max([validate_progress(r.data)["highest_floor"] for r in rows],default=0)
    return rows,highest

def floor_spec(floor):
    if not valid_floor(floor):raise ValueError("Unknown tower floor")
    idx=(floor-1)//5
    name,description,rank,initial,step,size,difficulty,background=BANDS[idx]
    level=min(initial+((floor-1)%5)*step,ranks()[rank]["max_level"])
    milestone=floor%5==0
    # Bounded deterministic progression, with per-module coefficients.
    cfg=config();scale=cfg["scaling"]
    multiplier=round(1+max(0,floor-scale["after_floor"])*scale["step"],3)
    promotion=scale["promotion_base"]+scale["promotion_per_floor"]*floor+(scale["milestone_bonus"]+scale["milestone_per_floor"]*floor if milestone else 0)
    rewards={"promotion":promotion,"training":promotion+scale["training_bonus"],"xp":scale["xp_base"]+scale["xp_per_floor"]*floor+(scale["milestone_xp"] if milestone else 0),
             "tokens":{milestone_tokens()[floor]:1} if milestone else {},
             "gear_count":(scale["early_gear_count"] if floor<=scale["gear_after_floor"] else scale["late_gear_count"]) if milestone else 0}
    return {"floor":floor,"total":TOTAL,"name":name,"description":description,"band":idx+1,
            "rank":rank,"level":level,"size":size,"difficulty":difficulty,"background":background,
            "round_limit":scale["round_limit"] if floor<=scale["late_after"] else scale["late_round_limit"],"milestone":milestone,"multiplier":multiplier,
            "set_name":cfg["set_name"] if milestone else None,"set_id":cfg["set_id"] if milestone else None,"reward":rewards}

def available(db,a):
    _,highest=progress(db,a.id)
    data=[]
    for number in range(1,TOTAL+1):
        info=floor_spec(number)
        info["unlocked"]=number<=highest+1
        info["cleared"]=number<=highest
        if not is_progression(a):info["reward"]["tokens"]={}
        data.append(info)
    return {"floors":data,"highest_floor":highest,"total":TOTAL}

def resolve(db,a,floor):
    if not valid_floor(floor):raise HTTPException(422,"Choose a valid tower floor")
    _,highest=progress(db,a.id)
    if floor>highest+1:raise HTTPException(409,"Clear the previous tower floor first")
    info=floor_spec(floor)
    info["first_attempt"]=floor>highest
    if not is_progression(a):info["reward"]["tokens"]={}
    return info

def seed_for(floor):
    return 463109+104729*floor

def opponents(info):
    """Fixed generation seeds and class combinations; independent of user input and rerolls."""
    floor=info["floor"];seed=seed_for(floor)
    pattern=COMPOSITIONS[(floor-1)%len(COMPOSITIONS)]
    rows=[]
    for i in range(info["size"]):
        cl=pattern[i%len(pattern)]
        b=foundation((seed+7919*i)%2147483648,"custom",{"rank":info["rank"],"archetype":cl})
        b["level"]=info["level"];state=finalize(b,local_bio(b));equip_enemy(state)
        name=(state["identity"]["first_name"]+" "+state["identity"]["last_name"]).strip()
        rows.append({"id":None,"name":name,"state":state,"portrait":None})
    return rows

def attach(s,info):
    """Apply tower-only enemy scaling before turn order/first action."""
    s["tower"]=copy.deepcopy(info);s["tower_floor"]=info["floor"]
    if info["multiplier"]>1:
        scale=info["multiplier"]
        for u in s["units"]:
            if u["side"]!="B":continue
            u["max_hp"]=round(u["max_hp"]*scale)
            u["hp"]=u["max_hp"]
            u["shield"]=min(u["max_hp"],round(u["shield"]*scale))
            u["stats"]["hp"]=u["max_hp"]
            for key in ("attack","defense"):
                u["stats"][key]=max(1,round(u["stats"][key]*scale))
            u["stats"]["initiative"]=max(1,round(u["stats"]["initiative"]*(1+(scale-1)*.5)))
    return s

def complete(db,account,floor):
    """Called under the arena settlement lock, before any reward is granted."""
    if not valid_floor(floor):raise ValueError("Unknown tower floor")
    rows,highest=progress(db,account.id)
    if floor!=highest+1:return False
    data={"highest_floor":floor}
    if rows:
        # Keep duplicate historical rows harmless; a max read cannot re-open a completed floor.
        for r in rows:r.data=data.copy()
    else:db.add(Entry(owner=account.id,kind="tower_progress",name="Tower progress",data=data))
    return True

def reward_tokens(a,floor,reward=None):
    """One guaranteed milestone token only in Progression. No random battle roll."""
    wanted=reward.get("tokens",{}) if reward is not None else ({milestone_tokens()[floor]:1} if floor in milestone_tokens() else {})
    if not is_progression(a) or not wanted:return {}
    key=next(iter(wanted))
    current=balances(a)
    before=current[key]
    current[key]=min(CAP,before+1)
    a.recruit_tokens=current
    return {key:1} if current[key]>before else {}
