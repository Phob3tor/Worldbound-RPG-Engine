"""Daily rotating rival-team challenges with first-clear-only fictional RPG rewards."""
import copy
import random
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select
from .auth import account
from .db import Entry,Account,get_db,now
from .gear_rules import equip_enemy
from .content import classes,ranks
from .rpg import foundation,finalize,local_bio
from .progression import is_progression,balances,CAP
from .daily import day_key,valid_day,expiry,daily_seed

router=APIRouter(prefix="/api/bounties")
KIND="bounty_progress"
from .world_rules import rule,RuleMap,RuleList
TIERS=RuleMap("bounty","tiers")
ADJECTIVES=RuleList("bounty","adjectives")
NOUNS=RuleList("bounty","nouns")
BACKGROUNDS=RuleList("bounty","backgrounds")
SLOT_IDS=("street","veteran","legendary")
def config():
    return rule("bounty")

def seed_for(day,slot):
    return daily_seed("bounty",day,slot)

def validate_progress(data):
    if not isinstance(data,dict) or set(data)!={"day","completed"} or not valid_day(data["day"]):raise ValueError("Invalid bounty progress")
    completed=data["completed"]
    if not isinstance(completed,list) or len(completed)>len(SLOT_IDS) or any(x not in SLOT_IDS for x in completed) or len(set(completed))!=len(completed):
        raise ValueError("Invalid completed bounties")
    return {"day":data["day"],"completed":[x for x in SLOT_IDS if x in completed]}

def merge_progress(old,new):
    a=validate_progress(old);b=validate_progress(new)
    if a["day"]!=b["day"]:raise ValueError("Bounty date mismatch")
    return {"day":a["day"],"completed":[x for x in SLOT_IDS if x in a["completed"] or x in b["completed"]]}

def progress(db,owner,day):
    rows=list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND,Entry.name==day)))
    merged={"day":day,"completed":[]}
    for r in rows:merged=merge_progress(merged,r.data)
    return rows,merged

def spec(day,slot,progression=True):
    if slot not in TIERS:raise ValueError("Unknown bounty challenge")
    t=TIERS[slot]
    r=random.Random(seed_for(day,slot));rank=r.randint(*t["rank"])
    level=min(r.randint(*t["level"]),ranks()[rank]["max_level"])
    name=r.choice(ADJECTIVES)+" "+r.choice(NOUNS)
    pool=list(classes())
    # One support/defender ensures a varied daily rival team; remaining classes are randomly sampled.
    lead=r.choice([x for x in config()["lead_classes"] if x in pool])
    remaining=[x for x in pool if x!=lead]
    archetypes=[lead,*r.sample(remaining,min(len(remaining),t["size"]-1))]
    archetypes.extend(r.choice(pool) for _ in range(t["size"]-len(archetypes)))
    from .duels import rules as duel_rules
    dr=duel_rules();duel=dr.get("enabled") and slot in dr.get("bounty_slots",[])
    if duel:archetypes=archetypes[:1]
    return {**({"duel":True} if duel else {}),"id":day+":"+slot,"day":day,"slot":slot,"tier":t["label"],"name":name,
            "description":t["description"],"rank":rank,"level":level,"size":1 if duel else t["size"],"difficulty":t["difficulty"],
            "multiplier":t["multiplier"],"round_limit":t["round_limit"],"background":r.choice(BACKGROUNDS),
            "archetypes":archetypes,"set_name":config()["set_name"],"set_id":config()["set_id"],
            "reward":{k:t[k] for k in ("promotion","training","xp","gear_count")}|{"tokens":{t["token"]:1} if progression else {}}}

def opponents(info):
    seed=seed_for(info["day"],info["slot"]);rows=[]
    for i,cl in enumerate(info["archetypes"]):
        b=foundation((seed+7919*i)%2147483648,"custom",{"rank":info["rank"],"archetype":cl})
        b["level"]=info["level"];st=finalize(b,local_bio(b));equip_enemy(st)
        name=(st["identity"]["first_name"]+" "+st["identity"]["last_name"]).strip()
        rows.append({"id":None,"name":name,"state":st,"portrait":None})
    return rows

def available(db,a,day=None):
    day=day or day_key()
    _,state=progress(db,a.id,day)
    data=[]
    for slot in SLOT_IDS:
        info=spec(day,slot,is_progression(a))
        info["cleared"]=slot in state["completed"]
        data.append(info)
    return {"day":day,"expires":expiry(day),"server_time":now(),"bounties":data,"completed":len(state["completed"])}

@router.get("")
def get_bounties(db=Depends(get_db),a:Account=Depends(account)):
    from .arena import scene_media
    data=available(db,a)
    from .frontier_systems import enabled as frontier_enabled
    for x in data["bounties"]:
        x["background_media"]=scene_media(db,a,None,x["background"])
        if frontier_enabled():
            from .enemy_portraits import apply_enemy_portraits
            from .groupings import group_fields
            from .content import abilities,read
            defs=abilities();species=read("species",{});wanted=[]
            for row in apply_enemy_portraits(db,a,opponents(x)):
                st=row["state"];labels=group_fields(st)["group_labels"]
                wanted.append({"name":row["name"],"alias":st["identity"].get("alias",""),"portrait":row.get("portrait"),
                    "archetype":classes()[st["archetype"]]["name"],"faction":labels.get("affiliation",labels.get("faction","")),
                    "species":species.get(st.get("faction_id"),{}).get("name",st.get("species","")),
                    "abilities":[defs[i]["name"] for i in st.get("loadout",[]) if i in defs],
                    "weaknesses":[{"type":k,"value":v} for k,v in sorted(st.get("resistances",{}).items(),key=lambda kv:kv[1]) if v<0][:3]})
            x["wanted"]={"poster_media":scene_media(db,a,None,"wanted_poster"),"opponents":wanted}

    return data

def resolve(db,a,bounty_id):
    day=day_key()
    if not isinstance(bounty_id,str) or ":" not in bounty_id:raise HTTPException(422,"Choose a daily bounty")
    requested,slot=bounty_id.split(":",1)
    if requested!=day:raise HTTPException(409,"This bounty has expired; refresh the daily challenges.")
    if slot not in TIERS:raise HTTPException(404,"Unknown bounty challenge")
    _,state=progress(db,a.id,day)
    info=spec(day,slot,is_progression(a))
    info["first_attempt"]=slot not in state["completed"]
    return info

def attach(s,info):
    s["bounty"]=copy.deepcopy(info);s["bounty_id"]=info["id"];s["bounty_day"]=info["day"];s["bounty_slot"]=info["slot"]
    scale=info["multiplier"]
    for u in s["units"]:
        if u["side"]!="B":continue
        u["max_hp"]=round(u["max_hp"]*scale);u["hp"]=u["max_hp"];u["stats"]["hp"]=u["max_hp"]
        u["shield"]=min(u["max_hp"],round(u["shield"]*scale))
        for stat in ("attack","defense"):u["stats"][stat]=max(1,round(u["stats"][stat]*scale))
        u["stats"]["initiative"]=max(1,round(u["stats"]["initiative"]*(1+(scale-1)*.5)))
    return s

def complete(db,a,day,slot):
    """Retained daily receipts let a legitimately started old-day fight finish once."""
    if not valid_day(day) or day>day_key() or slot not in TIERS:return False
    rows,state=progress(db,a.id,day)
    if slot in state["completed"]:return False
    state["completed"]=[x for x in SLOT_IDS if x==slot or x in state["completed"]]
    if rows:
        for row in rows:row.data=copy.deepcopy(state)
    else:db.add(Entry(owner=a.id,kind=KIND,name=day,data=state))
    return True

def reward_tokens(a,slot,reward=None):
    wanted=reward.get("tokens",{}) if reward is not None else ({TIERS[slot]["token"]:1} if slot in TIERS else {})
    if not is_progression(a) or not wanted:return {}
    key=next(iter(wanted));b=balances(a);before=b[key]
    b[key]=min(CAP,before+1);a.recruit_tokens=b
    return {key:1} if b[key]>before else {}
