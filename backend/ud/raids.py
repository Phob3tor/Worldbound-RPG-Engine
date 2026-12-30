"""Multi-stage fictional raid routes: immutable route snapshot, seeded modifiers and carry-over."""
import copy
import math
import random
from collections import Counter
from sqlalchemy import select
from fastapi import HTTPException
from .db import Entry
from .content import read,ranks
from . import bosses

from .world_rules import rule,RuleMap

MODIFIERS=RuleMap("raid_modifiers")

def modifier_catalog():
    return rule("raid_modifiers")

def definitions():
    return copy.deepcopy(read("raids"))

def progress(db,owner):
    row=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind=="raid_progress"))
    return row,list(row.data.get("completed",[])) if row else []

def public_modifier(id):
    mod=modifier_catalog()[id]
    return {"id":id,"name":mod["name"],"description":mod["description"]}

def public_route(route):
    p={k:copy.deepcopy(v) for k,v in route.items() if k!="stages"}
    p["stages"]=[]
    for stage in route["stages"]:
        d=copy.deepcopy(stage)
        d["modifiers"]=[public_modifier(id) for id in stage["modifiers"]]
        p["stages"].append(d)
    return p

def available(db,a):
    _,done=progress(db,a.id)
    data=[]
    for i,route in enumerate(definitions()):
        d=public_route(route)
        d.update(unlocked=i==0 or data[-1]["id"] in done,cleared=route["id"] in done)
        data.append(d)
    return data

def resolve(db,a,raid_id):
    catalog=available(db,a)
    found=next((x for x in catalog if x["id"]==raid_id),None)
    if not found:raise HTTPException(404,"Unknown raid")
    if not found["unlocked"]:raise HTTPException(409,"Complete the preceding raid first")
    return next(x for x in definitions() if x["id"]==raid_id)

def complete(db,account,raid_id):
    row,done=progress(db,account.id)
    if raid_id in done:return False
    data={"completed":[*done,raid_id]}
    if row:row.data=data
    else:db.add(Entry(owner=account.id,kind="raid_progress",name="Raid progress",data=data))
    return True

def stage_seed(seed,index):
    # Stable across restarts and independent of random event counters.
    return (int(seed)+104729*index)%2147483648

def selection(route,index,seed,stage_results=None,modifier_defs=None,boss_defs=None,boss_tier_defs=None):
    stage=route["stages"][index]
    r=random.Random(stage_seed(seed,index)^0x4D7B3)
    mid=r.choice(stage["modifiers"])
    if modifier_defs is None:
        source=modifier_catalog()
        modifier_defs={id:copy.deepcopy(source[id]) for st in route["stages"] for id in st["modifiers"]}
    if boss_defs is None:
        boss_defs={x["id"]:x for x in bosses.definitions() if any(y.get("boss_id")==x["id"] for y in route["stages"])}
    boss_tier_defs=copy.deepcopy(boss_tier_defs if boss_tier_defs is not None else rule("boss_tiers"))
    mod=modifier_defs[mid]
    return {
        "id":route["id"],"name":route["name"],"stage":index+1,"total":len(route["stages"]),
        "stage_id":stage["id"],"stage_name":stage["name"],"stage_description":stage["description"],
        "modifier":{"id":mid,"name":mod["name"],"description":mod["description"]},"recovery":stage["recovery"],"stage_results":copy.deepcopy(stage_results or []),
        "set_name":route["set_name"],"set_id":route["set_id"],"color":route["color"],"seed":int(seed),
        # Persist an immutable snapshot, not an external content-file reference.
        "route":copy.deepcopy(route),
        "boss_definitions":copy.deepcopy(boss_defs),"modifier_definitions":copy.deepcopy(modifier_defs),"boss_tier_definitions":boss_tier_defs
    }

def next_selection(raid,stage_results):
    return selection(raid["route"],raid["stage"],raid["seed"],stage_results,raid["modifier_definitions"],raid["boss_definitions"],raid.get("boss_tier_definitions"))

def stage_of(raid):
    return raid["route"]["stages"][raid["stage"]-1]

def boss_setup(raid):
    stage=stage_of(raid)
    boss_id=stage.get("boss_id")
    if not boss_id:return None
    d=copy.deepcopy(raid["boss_definitions"][boss_id])
    tier_rules=raid.get("boss_tier_definitions",rule("boss_tiers"))[stage["boss_tier"]]
    tier={"id":stage["boss_tier"],"label":tier_rules["label"],"tier_rules":tier_rules,
          "rank":stage["rank"],"level":min(stage["level"],ranks()[stage["rank"]]["max_level"]),"size":stage["size"]}
    return d,tier

def attach_stage(s,raid,surviving=None):
    """Call before initiative order/start_turn: preserve survivors and apply this stage's one seeded modifier."""
    s["raid"]=copy.deepcopy(raid)
    s["raid_id"]=raid["id"]
    s["raid_stage"]=raid["stage"]
    s["raid_total"]=raid["total"]
    s["wave"]=raid["stage"]
    s["waves"]=raid["total"]
    mod=raid["modifier_definitions"][raid["modifier"]["id"]]
    for u in s["units"]:
        if u["side"]=="A" and surviving is not None:
            old=surviving.get(u["character"])
            if old:
                ratio=old["hp"]/max(1,old["max_hp"])
                u["hp"]=min(u["max_hp"],max(1,round(u["max_hp"]*(ratio+raid["recovery"]))))
        if u["side"]!=mod["side"]:continue
        if mod.get("stat"):
            stat=mod["stat"]
            u["stats"][stat]=max(1,round(u["stats"][stat]*mod["factor"]))
        if mod.get("ap"):
            u["ap"]=max(0,min(5,u["ap"]+mod["ap"]))
        if mod.get("shield"):
            u["shield"]=min(u["max_hp"],u["shield"]+round(u["max_hp"]*mod["shield"]))
        if mod.get("status") in s["statuses"]:
            status=mod["status"]
            src=u["id"] if s["statuses"][status].get("kind")=="positive" else next((x["id"] for x in s["units"] if x["side"]!=u["side"]),u["id"])
            u["effects"].append({"id":status,"turns":2,"stacks":1,"source":src})
    event={"round":1,"kind":"raid_stage","actor":None,"target":None,"stage":raid["stage"],
           "name":raid["stage_name"],"modifier":raid["modifier"]["name"]}
    s["log"].append(event);s["last_events"].append(event)
    return s

def stage_result(s):
    """Capture immutable stage summary and per-side aggregate stats."""
    uses=Counter()
    for u in s["units"]:uses.update(u["record"]["uses"])
    damage_types=Counter()
    for event in s["log"]:
        if event["kind"]=="damage":damage_types[event.get("damage_type","other")]+=event.get("amount",0)
    return {"stage":s["raid_stage"],"name":s["raid"]["stage_name"],"rounds":s["round"],
            "winner":s["winner"],"surviving":len([u for u in s["units"] if u["side"]=="A" and u["hp"]>0 and not u.get("summon")]),
            "modifier":s["raid"]["modifier"],"damage":{side:sum(u["record"]["damage"] for u in s["units"] if u["side"]==side) for side in ("A","B")},
            "healing":{side:sum(u["record"]["healing"] for u in s["units"] if u["side"]==side) for side in ("A","B")},
            "uses":dict(uses),"damage_types":dict(damage_types)}

def finish_summary(s):
    if s.get("mode")!="raid" or s.get("status")!="complete":return
    rows=s["raid"]["stage_results"]
    if not rows or rows[-1]["stage"]!=s["raid_stage"]:
        rows.append(stage_result(s))
    s["raid"]["cleared_stages"]=sum(1 for x in rows if x["winner"]=="A")
    s["raid"]["total_rounds"]=sum(x["rounds"] for x in rows)
