"""Account-local RPG relationships, battle-earned affinity, and shared lore.

Only resolved, eligible battles may change affinity. Manual/AI writing never
changes mechanics. Relationship bonuses are frozen in battle snapshots.
"""
import copy
from itertools import combinations
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select,or_
from .auth import account
from .db import Entry,Account,Character,get_db,now
from .gear_rules import gear_lock
from .content import read

KIND="relationship"
TRACKED_MODES={"arena","campaign","survival","boss","raid","operation","work_order","publication","regional_support","expedition_journey","broadcast_production","carnival_performance","carnival_tour"}
CAP=1_000_000
HISTORY_MAX=25
AFFINITY_MINIMUM=15
SHARED_MINIMUM=3
BONUS_CAP=.06
router=APIRouter(prefix="/api/relationships")

def pair_key(a,b):return ":".join(sorted((a,b)))

def relationship_config():
    return read("world_rules",{}).get("relationships",{})

def relationship_label(d):
    typ=relationship_type(d)
    return relationship_config().get("labels",{}).get(typ,typ)

def relationship_contexts():
    return relationship_config().get("contexts",[])

def relationship_context(d):
    return next((x["name"] for x in relationship_contexts() if x["id"]==d.get("context")),"")


def relationship_type(d):
    if d.get("together",0)<SHARED_MINIMUM:return "Acquaintances"
    affinity=d.get("affinity",0)
    if affinity>=AFFINITY_MINIMUM:return "Friends"
    if affinity<=-AFFINITY_MINIMUM:return "Rivals"
    return "Teammates"

def initial_pair(a,b):
    return {"members":sorted((a,b)),"affinity":0,"together":0,"wins":0,"losses":0,"draws":0,
            "history":[],"lore":"","generated_story":"","generation":{"status":"idle"}}

def validate_relation(data,allowed_ids=None):
    """Canonical portable data: validate points, strip execution state and prompt IDs."""
    if not isinstance(data,dict):raise ValueError("Invalid relationship")
    m=data.get("members")
    if not isinstance(m,list) or len(m)!=2 or not all(isinstance(x,str) and 1<=len(x)<=100 for x in m) or m[0]==m[1]:
        raise ValueError("Invalid relationship members")
    if allowed_ids is not None and not set(m)<=set(allowed_ids):raise ValueError("Dangling relationship member")
    out=initial_pair(*m)
    for k in ("together","wins","losses","draws"):
        v=data.get(k,0)
        if type(v) is not int or not 0<=v<=CAP:raise ValueError("Invalid relationship counter")
        out[k]=v
    affinity=data.get("affinity",0)
    if type(affinity) is not int or not -100<=affinity<=100:raise ValueError("Invalid relationship affinity")
    training=data.get("training",0)
    if type(training) is not int or not 0<=training<=CAP:raise ValueError("Invalid shared training counter")
    if training and not relationship_config().get("training_routes"):raise ValueError("Shared training not enabled for this module")
    if out["wins"]+out["losses"]+out["draws"]+training!=out["together"]:raise ValueError("Invalid relationship totals")
    if not max(-100,-out["losses"]*4)<=affinity<=min(100,out["wins"]*5+out["draws"]+training):raise ValueError("Impossible relationship affinity")
    if training:out["training"]=training
    context=data.get("context","")
    if context:
        if not isinstance(context,str) or context not in {x["id"] for x in relationship_contexts()}:raise ValueError("Invalid relationship context")
        out["context"]=context
    out["affinity"]=affinity
    for k in ("lore","generated_story"):
        v=data.get(k,"")
        if not isinstance(v,str) or len(v)>6000:raise ValueError("Invalid relationship lore")
        out[k]=v
    gen=data.get("generation",{})
    out["generation"]={"status":"complete" if out["generated_story"] else "idle"}
    if isinstance(gen,dict) and gen.get("mode") in ("mock","live"):out["generation"]["mode"]=gen["mode"]
    history=data.get("history",[])
    if not isinstance(history,list) or len(history)>HISTORY_MAX or len(history)>out["together"]:raise ValueError("Invalid relationship history")
    for e in history:
        if not isinstance(e,dict):raise ValueError("Invalid relationship event")
        if e.get("mode")=="expedition":
            if e.get("outcome")!="training" or not training:raise ValueError("Invalid training relationship event")
        elif e.get("outcome") not in ("win","loss","draw") or e.get("mode") not in TRACKED_MODES|{"tower","bounty","daily_boss","weekly_challenge"} or (e.get("mode")=="operation" and not read("operations",{}).get("enabled")) or (e.get("mode")=="work_order" and not read("department_bureau",{}).get("enabled")) or (e.get("mode")=="publication" and not read("scholarly_academy",{}).get("enabled")) or (e.get("mode")=="regional_support" and not read("regional_campaign",{}).get("enabled")) or (e.get("mode")=="expedition_journey" and not read("expedition_journeys",{}).get("enabled")):
            raise ValueError("Invalid relationship event")
        if type(e.get("affinity")) is not int or not -100<=e["affinity"]<=100:
            raise ValueError("Invalid relationship event affinity")
        if type(e.get("rounds")) is not int or not 0<=e["rounds"]<=10000:raise ValueError("Invalid relationship rounds")
        if not isinstance(e.get("battle"),str) or not 1<=len(e["battle"])<=100:raise ValueError("Invalid relationship event battle")
        at=e.get("at",0)
        if type(at) not in (int,float) or not 0<=at<=10**12:raise ValueError("Invalid relationship date")
        out["history"].append({"outcome":e["outcome"],"mode":e["mode"],"affinity":e["affinity"],"rounds":e["rounds"],
                               "battle":e["battle"],"at":at,"location":str(e.get("location",""))[:80],
                               "previous_type":str(e.get("previous_type",""))[:40],"type":str(e.get("type",""))[:40]})
    if sum(e["outcome"]=="training" for e in out["history"])>training:raise ValueError("Invalid training relationship history")
    last=data.get("last_battle")
    if isinstance(last,str) and 1<=len(last)<=100:out["last_battle"]=last
    return out

def _find(db,owner,a,b):
    return db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==KIND,Entry.name==pair_key(a,b)))

def _owned_characters(db,owner,ids,active_only=False):
    stmt=select(Character).where(Character.owner==owner,Character.id.in_(ids),Character.enemy==False)
    if active_only:stmt=stmt.where(Character.deleted==False,Character.archived==False)
    return {c.id:c for c in db.scalars(stmt)}

def _char(c):
    return {"id":c.id,"name":c.name,"portrait":c.portrait,"archetype":c.archetype,"rank":c.rank,
            "level":c.level,"archived":c.archived,"deleted":c.deleted}

def _presentation(row,characters):
    d=row.data
    # Never send queued workflow inputs, prompt IDs or private settings.
    gen=d.get("generation",{})
    data={k:d.get(k,default) for k,default in (("members",[]),("affinity",0),("together",0),("wins",0),("losses",0),("draws",0),("history",[]),("lore",""),("generated_story",""))}
    return {"id":row.id,**data,"type":relationship_type(d),"type_label":relationship_label(d),
            "training":d.get("training",0),"context":d.get("context",""),"context_name":relationship_context(d),
            "contexts":relationship_contexts(),"training_enabled":bool(relationship_config().get("training_routes")),
            "bonus":relationship_power(relationship_type(d)),
            "characters":[_char(characters[id]) for id in d["members"] if id in characters],
            "generation":{k:gen[k] for k in ("status","mode","error") if k in gen}}

def relations_for(db,owner,ids):
    """Only mechanics needed for the selected characters; no story text."""
    ids=sorted(set(x for x in ids if isinstance(x,str)))
    if len(ids)<2:return []
    keys=[pair_key(a,b) for a,b in combinations(ids,2)]
    out=[{"members":r.data["members"],"affinity":r.data["affinity"],"together":r.data["together"]} for r in
            db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND,Entry.name.in_(keys)).order_by(Entry.name))]
    from .development import colony_pairs
    for pair,bonus in colony_pairs(db,owner,ids).items():
        match=next((x for x in out if tuple(x["members"])==pair),None)
        if match is None:match={"members":list(pair),"affinity":0,"together":0};out.append(match)
        match["colony_bonus"]=bonus
    return out

def relationship_power(typ):
    defaults={"Friends":{"defense":.03,"initiative":.02},"Rivals":{"attack":.03}}
    bonuses=relationship_config().get("bonuses",defaults)
    return bonuses.get(typ,{})

def resolve_relationships(units,pairs):
    """Actual bonus only when both eligible characters share a team."""
    members={u.get("character"):u for u in units if u.get("character")}
    mods={u["id"]:{} for u in units};active=[];seen=set()
    for pair in sorted(pairs or [],key=lambda r:tuple(sorted(r.get("members",[])))):
        ids=pair.get("members",[])
        if len(ids)!=2 or ids[0]==ids[1] or not all(id in members for id in ids):continue
        key=pair_key(*ids)
        if key in seen:continue
        seen.add(key)
        typ=relationship_type(pair)
        power=relationship_power(typ)
        label=relationship_label(pair)
        from . import development
        level=0
        if development.enabled("symbiosis"):
            rule=development.symbiosis_rule(members[ids[0]],members[ids[1]])
            level=development.symbiosis_level(rule,pair.get("together",0))
            power={k:v*level/rule["max_level"] for k,v in rule["bonuses"].items()} if rule else {}
            if rule and level:typ="Symbiosis";label=rule["name"]
        if development.enabled("colonies") and pair.get("colony_bonus"):
            power={k:power.get(k,0)+pair["colony_bonus"].get(k,0) for k in set(power)|set(pair["colony_bonus"])}
            if not level:typ="Colony";label="Colony"
        actual={}
        for cid in ids:
            uid=members[cid]["id"];actual[uid]={}
            for stat,v in power.items():
                add=round(max(0,min(v,BONUS_CAP-mods[uid].get(stat,0))),6)
                if add:
                    mods[uid][stat]=round(mods[uid].get(stat,0)+add,6);actual[uid][stat]=add
        active.append({"members":[members[id]["id"] for id in ids],"names":[members[id].get("name","") for id in ids],
                       "type":typ,"type_label":label,"affinity":pair["affinity"],"together":pair["together"],"bonus":actual})
    return {"pairs":active,"modifiers":mods}

def attach_relationships(team,units,pairs):
    resolved=resolve_relationships(units,pairs)
    if not resolved["pairs"]:return
    team["relationships"]=resolved
    # Class/faction rules keep their original independent caps; relation
    # bonuses are capped separately at 6% and always applied afterward.
    for uid,values in resolved["modifiers"].items():
        for k,v in values.items():
            team["modifiers"][uid][k]=round(team["modifiers"][uid].get(k,0)+v,6)

def record_battle(db,a,s,battle_id,first_clear=False):
    """One completed rewarded outing, not each wave/stage or simulation.

    Called while arena settlement holds the shared mutation lock. The battle
    row's completed state is the primary idempotency guard.
    """
    mode=s.get("mode")
    if mode=="broadcast_production" and not read("broadcast_identity",{}).get("enabled"):return []
    if mode in ("carnival_performance","carnival_tour") and not read("carnival_identity",{}).get("enabled"):return []
    if mode=="regional_support" and not read("regional_campaign",{}).get("enabled"):return []
    if mode=="expedition_journey" and not read("expedition_journeys",{}).get("enabled"):return []
    if mode=="publication" and not read("scholarly_academy",{}).get("enabled"):return []
    if mode=="work_order" and not read("department_bureau",{}).get("enabled"):return []
    if mode=="operation" and not read("operations",{}).get("enabled"):return []
    if s.get("status")!="complete" or (mode not in TRACKED_MODES and not (mode in ("tower","bounty","daily_boss","weekly_challenge") and first_clear)):return []
    if mode in ("raid","survival") and s.get("winner")=="A" and s.get("wave",1)<s.get("waves",1):return []
    if mode in ("tower","bounty","daily_boss","weekly_challenge") and not first_clear:return []
    ids=[x.get("id") for x in s.get("original_a",[])]
    if not ids:ids=[u.get("character") for u in s.get("units",[]) if u.get("side")=="A"]
    characters=_owned_characters(db,a.id,ids)
    characters={id:c for id,c in characters.items() if not c.deleted}
    outcome="win" if s.get("winner")=="A" else "loss" if s.get("winner")=="B" else "draw"
    changes=[]
    for x,y in combinations(sorted(characters),2):
        row=_find(db,a.id,x,y)
        d=copy.deepcopy(row.data if row else initial_pair(x,y))
        if d.get("last_battle")==battle_id or any(e.get("battle")==battle_id for e in d.get("history",[])):continue
        if d.get("together",0)>=CAP:continue
        before=relationship_type(d);old_affinity=d["affinity"];d["together"]+=1
        d[{"win":"wins","loss":"losses","draw":"draws"}[outcome]]+=1
        from .custom_combat_rules import progression_config
        policy=progression_config(s)
        delta=(policy["relationship_points"] if policy and policy["relationship_points"] is not None else {"win":5,"loss":-4,"draw":1})[outcome]
        d["affinity"]=max(-100,min(100,d["affinity"]+delta));typ=relationship_type(d)
        rounds=s.get("raid",{}).get("total_rounds",s.get("round",0))
        d["history"]=[*d.get("history",[]),{"battle":battle_id,"mode":mode,"outcome":outcome,"affinity":d["affinity"],
                       "rounds":max(0,min(10000,int(rounds))),"at":now(),"location":str(s.get("background",""))[:80],
                       "previous_type":before,"type":typ}][-HISTORY_MAX:]
        d["last_battle"]=battle_id
        if row:row.data=d
        else:db.add(Entry(owner=a.id,kind=KIND,name=pair_key(x,y),data=d))
        changes.append({"members":[x,y],"names":[characters[x].name,characters[y].name],"affinity":d["affinity"],
                        "delta":d["affinity"]-old_affinity,
                        "type":typ,"type_label":relationship_label(d),"previous_type":before,"together":d["together"]})
    from .development import record_colonies
    record_colonies(db,a.id,characters,battle_id)
    return changes

def record_training_journey(db,a,row):
    """Reward legitimate shared training journeys once, not arbitrary practice.
    Called inside the same lock/transaction as the timed expedition receipt.
    Training yields only +1 affinity, no extra resources, and uses the existing
    +/-100 and capped team bonus rules.
    """
    d=row.data
    if row.kind!="expedition" or row.owner!=a.id or d.get("status")!="claimed" or d.get("route") not in relationship_config().get("training_routes",[]):return []
    event_id="journey:"+row.id
    chars=_owned_characters(db,a.id,d.get("members",[]))
    chars={id:c for id,c in chars.items() if not c.deleted}
    changes=[]
    for x,y in combinations(sorted(chars),2):
        relation=_find(db,a.id,x,y)
        pair=copy.deepcopy(relation.data if relation else initial_pair(x,y))
        if pair.get("last_battle")==event_id or any(e.get("battle")==event_id for e in pair.get("history",[])) or pair.get("together",0)>=CAP:continue
        before=relationship_type(pair);pair["together"]+=1;pair["training"]=pair.get("training",0)+1
        old=pair["affinity"];pair["affinity"]=min(100,old+1);typ=relationship_type(pair)
        pair["history"]=[*pair.get("history",[]),{"battle":event_id,"mode":"expedition","outcome":"training","affinity":pair["affinity"],
                          "rounds":0,"at":now(),"location":str(d.get("name",""))[:80],
                          "previous_type":before,"type":typ}][-HISTORY_MAX:]
        pair["last_battle"]=event_id
        if relation:relation.data=pair
        else:db.add(Entry(owner=a.id,kind=KIND,name=pair_key(x,y),data=pair))
        changes.append({"members":[x,y],"names":[chars[x].name,chars[y].name],"affinity":pair["affinity"],"delta":pair["affinity"]-old,
                        "type":typ,"type_label":relationship_label(pair),"previous_type":before,"together":pair["together"]})
    return changes

def remove_character_relations(db,owner,cid):
    for row in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND,
              or_(Entry.data["members"][0].as_string()==cid,Entry.data["members"][1].as_string()==cid))):db.delete(row)

@router.get("")
def list_relations(character:str=Query(min_length=1,max_length=100),db=Depends(get_db),a:Account=Depends(account)):
    chars=_owned_characters(db,a.id,[character])
    if character not in chars:raise HTTPException(404,"Character not found")
    rows=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND,
        or_(Entry.data["members"][0].as_string()==character,Entry.data["members"][1].as_string()==character))))
    ids={id for row in rows for id in row.data["members"]}
    all_chars=_owned_characters(db,a.id,ids)
    return sorted([_presentation(r,all_chars) for r in rows if all(id in all_chars for id in r.data["members"])],
                  key=lambda r:(-r["together"],-abs(r["affinity"]),r["id"]))

class CreateRelationship(BaseModel):
    members:list[str]=Field(min_length=2,max_length=2)

@router.post("")
def create_relation(b:CreateRelationship,db=Depends(get_db),a:Account=Depends(account)):
    if b.members[0]==b.members[1]:raise HTTPException(422,"Choose two different characters")
    with gear_lock:
        chars=_owned_characters(db,a.id,b.members,True)
        if len(chars)!=2:raise HTTPException(404,"Active roster characters only")
        row=_find(db,a.id,*b.members)
        if not row:
            row=Entry(owner=a.id,kind=KIND,name=pair_key(*b.members),data=initial_pair(*b.members));db.add(row);db.commit()
        return _presentation(row,chars)

class LoreEdit(BaseModel):
    lore:str=Field(max_length=6000)
    context:str|None=Field(default=None,max_length=80)

@router.patch("/{id}")
def edit_lore(id:str,b:LoreEdit,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=db.get(Entry,id)
        if not row or row.owner!=a.id or row.kind!=KIND:raise HTTPException(404,"Relationship not found")
        db.refresh(row)
        data={**row.data,"lore":b.lore.strip()}
        if b.context is not None:
            if b.context and b.context not in {x["id"] for x in relationship_contexts()}:raise HTTPException(422,"Unknown relationship context")
            if b.context:data["context"]=b.context
            else:data.pop("context",None)
        row.data=data;db.commit()
        return _presentation(row,_owned_characters(db,a.id,row.data["members"]))

@router.post("/{id}/generate")
def generate_story(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .relationship_lore import request_story
    return request_story(db,a,id)
