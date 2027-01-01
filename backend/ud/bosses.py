"""Fictional, bounded RPG boss phases. No combat module import (hooks avoid cycles)."""
import copy
import math
from sqlalchemy import select
from fastapi import HTTPException
from .db import Entry
from .gear_rules import equip_enemy
from .content import read,ranks,classes
from .rpg import foundation,finalize,local_bio
from .combat_metrics import bump

from .world_rules import RuleMap
TIERS=RuleMap("boss_tiers")
# These three stable keys are part of the engine's boss protocol.
TIER_IDS=("street","elite","legendary")

def definitions():
    return copy.deepcopy(read("bosses"))

def progress(db,owner):
    row=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind=="boss_progress"))
    return row,list(row.data.get("completed",[])) if row else []

def key(boss_id,tier):
    return f"{boss_id}:{tier}"

def available(db,a):
    _,done=progress(db,a.id)
    data=[]
    for i,b in enumerate(definitions()):
        unlocked=i==0 or key(data[-1]["id"],"street") in done
        public={k:b[k] for k in ("id","name","description","background","color","set_id","set_name","phases")}
        public["unlocked"]=unlocked
        public["min_rank"]=b["rank"]
        public["level"]=b["level"]
        public["tiers"]=[]
        for j,(tid,t) in enumerate(TIERS.items()):
            duel=bool(b.get("duel") or tid in b.get("duel_tiers",[]))
            rank=min(max(ranks()),b["rank"]+t["rank_bonus"])
            level=min(ranks()[rank]["max_level"],b["level"]+t["level_bonus"])
            public["tiers"].append({
                "id":tid,"label":t["label"],"rank":rank,"level":level,
                "size":1 if duel else 1+t["minions"],"reward":t["reward"]+(i*8),
                **({"duel":True} if duel else {}),**({"time_state":b["time_state"]} if b.get("time_state") else {}),
                "unlocked":unlocked and (j==0 or key(b["id"],TIER_IDS[j-1]) in done),
                "cleared":key(b["id"],tid) in done,
            })
        data.append(public)
    return data

def resolve(db,a,boss_id,tier):
    if tier not in TIERS:raise HTTPException(422,"Unknown boss tier")
    all_=available(db,a)
    public=next((x for x in all_ if x["id"]==boss_id),None)
    if not public:raise HTTPException(404,"Unknown boss")
    t=next(x for x in public["tiers"] if x["id"]==tier)
    if not t["unlocked"]:raise HTTPException(409,"Complete the preceding boss or tier first")
    return next(x for x in definitions() if x["id"]==boss_id),t

def complete(db,account,boss_id,tier):
    row,done=progress(db,account.id)
    k=key(boss_id,tier)
    if k in done:return False
    new={"completed":[*done,k]}
    if row:row.data=new
    else:db.add(Entry(owner=account.id,kind="boss_progress",name="Boss progress",data=new))
    return True

def opponents(definition,tier,seed):
    """Fixed boss identity plus tier-scaled supporting foes; no LLM/stat influence."""
    rs=[]
    for i in range(tier["size"]):
        archetype=definition["archetype"] if i==0 else definition["minion_archetype"]
        rank=tier["rank"] if i==0 else max(1,tier["rank"]-1)
        level=tier["level"] if i==0 else max(1,tier["level"]-4)
        level=min(level,ranks()[rank]["max_level"])
        prefix="" if i==0 else "minion_"
        traits={k:definition[prefix+k] for k in ("faction_id","gender","subtype","form","groups") if definition.get(prefix+k)}
        base=foundation((int(seed)+7919*(i+1))%2147483648,"custom",{"rank":rank,"archetype":archetype,**traits})
        base["level"]=level
        if not i:base["resistances"].update(definition.get("resistances",{}))
        st=finalize(base,local_bio(base));equip_enemy(st)
        if i==0:
            # Boss life floors are its survival mechanism; avoid generic revive/healing loops.
            st["passives"]=[]
        name=definition["name"] if i==0 else f"{classes()[archetype]['name']} · {i}"
        rs.append({"id":None,"name":name,"state":st,"portrait":None})
    return rs

def _event(s,kind,actor,target=None,**kw):
    event={"round":s["round"],"kind":kind,"actor":actor,"target":target,**kw}
    s["log"].append(event)
    if len(s["log"])>1500:s["log"]=s["log"][-1500:]
    s["last_events"].append(event)

def _entry_shield(s,boss,u,fraction):
    if not fraction:return
    # Boss signature shields are capped, never permanent invulnerability.
    cap=round(u["max_hp"]*.30)
    before=u["shield"]
    u["shield"]=min(cap,before+round(u["max_hp"]*fraction))
    if u["shield"]>before:
        _event(s,"shield",u["id"],u["id"],amount=u["shield"]-before)

def _set_phase(s,boss,u,index,enter=True):
    p=boss["phases"][index]
    boss.update({"phase":index+1,"phase_name":p["name"],"description":p["description"],
                 "telegraph":p["telegraph"],"mechanic":p["mechanic"],"countdown":2 if enter else 3})
    for stat in ("defense","attack","initiative"):
        u["stats"][stat]=max(1,round(boss["base_stats"][stat]*p.get(stat,1.0)))
    if enter:
        # A phase break clears stun only; existing poison/burn/etc remain relevant.
        u["effects"]=[e for e in u["effects"] if e["id"]!="stunned" and not s["statuses"].get(e["id"],{}).get("stun")]
        u["stun_guard"]=max(1,u.get("stun_guard",0))
        _event(s,"boss_phase",u["id"],u["id"],phase=index+1,name=p["name"],telegraph=p["telegraph"],
               threshold=p["threshold"])
        _entry_shield(s,boss,u,p.get("entry_shield",0))

def attach(s,definition,tier):
    """Called immediately after normal battle construction, before exposing state."""
    u=next(x for x in s["units"] if x["id"]=="B0")
    t=tier.get("tier_rules") or TIERS[tier["id"]]
    opening_shield=(u["shield"]/max(1,u["max_hp"])) if s.get("mode")=="raid" else 0
    u["max_hp"]=max(10,round(u["max_hp"]*definition["hp_factor"]*t["hp"]))
    u["hp"]=u["max_hp"]
    u["stats"]["hp"]=u["max_hp"]
    u["stats"]["attack"]=max(1,round(u["stats"]["attack"]*definition["attack_factor"]*t["attack"]))
    u["shield"]=min(u["max_hp"],round(u["max_hp"]*opening_shield))
    u["passive_effects"]=[]
    u["boss"]=True
    boss={"id":definition["id"],"name":definition["name"],"boss_unit":u["id"],
          "tier":"campaign" if s["mode"]=="campaign" else tier["id"],"tier_label":tier["label"],"turns":0,"color":definition["color"],"defeated":False,
          "phases":definition["phases"],"base_stats":{k:u["stats"][k] for k in ("defense","attack","initiative")},
          "set_id":definition["set_id"],"set_name":definition["set_name"]}
    s["boss"]=boss
    if s["mode"]!="campaign":s["boss_id"]=definition["id"];s["boss_tier"]=tier["id"]
    _set_phase(s,boss,u,0,False)
    _event(s,"boss_phase",u["id"],u["id"],phase=1,name=boss["phase_name"],
           telegraph=boss["telegraph"],threshold=1.0)
    return s

def _boss(s,target):
    b=s.get("boss")
    return b if s.get("mode") in ("boss","raid","campaign","daily_boss","crisis","training") and b and target.get("id")==b.get("boss_unit") else None

def _floor(boss,u):
    phase=boss["phase"]
    if phase>=len(boss["phases"]):return 0
    return max(1,math.ceil(u["max_hp"]*boss["phases"][phase]["threshold"]))

def boss_damage(s,source,target,amount):
    """Cap post-shield HP damage at the next phase threshold. No RNG/reentry."""
    b=_boss(s,target)
    if not b or b["phase"]>=len(b["phases"]):return amount
    floor=_floor(b,target)
    return min(amount,max(0,target["hp"]-floor))

def boss_heal_room(s,target):
    """Healing may never climb into an already defeated phase."""
    b=_boss(s,target)
    ceiling=math.ceil(target["max_hp"]*b["phases"][b["phase"]-1]["threshold"]) if b else target["max_hp"]
    return max(0,ceiling-target["hp"])

def boss_after_damage(s,target):
    """Run after the actual damage record. Phase transitions happen exactly once."""
    b=_boss(s,target)
    if not b:return
    if target["hp"]<=0:
        b.update({"defeated":True,"telegraph":"","countdown":0})
        return
    if b["phase"]>=len(b["phases"]):return
    if target["hp"]<=_floor(b,target):
        _set_phase(s,b,target,b["phase"])

def _status(s,u,target,status,turns=2):
    if target["hp"]<=0 or status not in s["statuses"]:return
    stun=status=="stunned" or s["statuses"][status].get("stun") is True
    from .combat_resources import active_statuses
    current=active_statuses(s,target)
    guarded=stun and (target.get("stun_guard",0)>0 or any(e["id"]=="stunned" or s["statuses"].get(e["id"],{}).get("stun") for e in current))
    if guarded or any(e["id"]=="temporary_immunity" or s["statuses"].get(e["id"],{}).get("immunity") for e in current):
        _event(s,"immune",u["id"],target["id"],status=status)
        return
    existing=next((x for x in target["effects"] if x["id"]==status),None)
    if existing:existing["turns"]=max(existing["turns"],turns);existing["source"]=u["id"]
    else:target["effects"].append({"id":status,"turns":turns,"stacks":1,"source":u["id"]})
    u["record"]["effects"]+=1
    _event(s,"status",u["id"],target["id"],status=status,duration=turns,status_kind=s["statuses"][status]["kind"])

def boss_turn(s,u,damage,heal):
    """Telegraphed signature pulse after normal start-turn ticks and stun checks.
    It is not a replacement for the boss's normal RPG action; no nested turns.
    """
    b=_boss(s,u)
    if not b or u["hp"]<=0:return
    b["turns"]+=1
    b["countdown"]-=1
    if b["countdown"]>0:return
    b["countdown"]=3
    p=b["phases"][b["phase"]-1]
    op=p["mechanic"];power=p["power"]
    challengers=[v for v in s["units"] if v["side"]=="A" and v["hp"]>0]
    if op in ("shield","repair","summon"):targets=[u]
    elif op=="strike":targets=[max(challengers,key=lambda x:(x["hp"],x["id"]))] if challengers else []
    else:targets=challengers
    _event(s,"boss_mechanic",u["id"],u["id"],targets=[t["id"] for t in targets],
           phase=b["phase"],name=b["phase_name"],telegraph=b["telegraph"],
           theme=p.get("theme",{"shield":"guard","repair":"heal","drain":"technology","feedback":"technology",
                  "strike":"explosive","debuff":"psychological","purge":"psychological",
                  "pulse_debuff":"psychological","pulse":"explosive","summon":"arcane","resource_drain":"arcane"}[op]))
    for t in targets:
        if op=="shield":
            _entry_shield(s,b,u,power)
        elif op=="summon":
            from .combat_summons import summon_units
            summon_units(s,u,p["summon"],int(power),_event)
        elif op=="resource_drain":
            from .combat_resources import change,event
            event(s,u,t,p["resource"],change(t,p["resource"],-int(power)),_event)
        elif op=="repair":
            # Never climb back into an earlier phase. Use ordinary heal log/accounting.
            room=boss_heal_room(s,u)
            if room:heal(s,u,u,min(room,round(u["max_hp"]*power)))
        elif op in ("pulse","feedback","strike","pulse_debuff"):
            typ=p.get("damage_type","technology" if op=="feedback" else "psychological" if op=="pulse_debuff" else "explosive")
            if s.get("custom_game_rules"):
                from .custom_combat_rules import enemy_factor
                scaled_power=power*enemy_factor(s,u,"damage")
            else:scaled_power=power
            damage(s,u,t,max(1,round(t["max_hp"]*scaled_power)),typ)
        if t["hp"]<=0:continue
        if op in ("drain","feedback"):
            before=t["ap"]
            t["ap"]=max(0,t["ap"]-1)
            if t["ap"]!=before:_event(s,"ap",u["id"],t["id"],amount=before-t["ap"],delta=t["ap"]-before)
        elif op in ("debuff","pulse_debuff"):
            _status(s,u,t,p["status"],2)
        elif op=="purge":
            found=next((e for e in t["effects"] if s["statuses"].get(e["id"],{}).get("kind")=="positive"),None)
            if found:
                t["effects"].remove(found)
                bump(u,"dispels")
                _event(s,"dispel",u["id"],t["id"],status=found["id"])
