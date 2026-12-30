"""Declarative, capped RPG-only team modifiers and conditional ability combos.

Activation is fixed when a battle/wave starts; a saved battle keeps its snapshot.
A faction counts only through the owner's actual faction member entries, never
LLM-generated biography text or a faction name typed into a character.
"""
import math
from collections import defaultdict
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .content import read
from .db import Account,Character,Entry,get_db
from .auth import account
from .relationships import relations_for,attach_relationships
from .faction_rules import faction_fields,attach_allegiances
from .groupings import group_fields

router=APIRouter(prefix="/api/synergies")
STAT_CAPS={"attack":.12,"defense":.12,"initiative":.12,"status_accuracy":.06,"status_resistance":.08,"healing":.12,"crit":.05,"accuracy":.06,"evasion":.04,"resistance":.04}
COMBO_CAP=.20

def definitions():
    """Only these bounded effect types are recognised; there is no code execution."""
    raw=read("synergies",[])
    if not isinstance(raw,list):return []
    result=[];seen=set()
    for r in raw[:500]:
        if not isinstance(r,dict):continue
        id=r.get("id")
        if not isinstance(id,str) or not id or len(id)>80 or id in seen:continue
        name=r.get("name");description=r.get("description")
        if not isinstance(name,str) or not isinstance(description,str):continue
        groups=r.get("groups",[])
        if not isinstance(groups,list) or len(groups)>5 or any(not isinstance(g,list) or not g or len(g)>100 or not all(isinstance(x,str) for x in g) for g in groups):continue
        faction_groups=r.get("faction_groups",[])
        if not isinstance(faction_groups,list) or len(faction_groups)>5 or any(not isinstance(g,list) or not g or len(g)>100 or not all(isinstance(x,str) for x in g) for g in faction_groups):continue
        distinct=r.get("distinct_classes",0);faction=r.get("faction_min",0);df=r.get("distinct_factions",0)
        if type(df) is not int or not 0<=df<=5:continue
        if not isinstance(distinct,int) or not 0<=distinct<=5 or not isinstance(faction,int) or not 0<=faction<=5:continue
        dimensions=r.get("group_conditions",{})
        if not isinstance(dimensions,dict):continue
        if not groups and not faction_groups and not distinct and not df and not dimensions and faction<2:continue
        if faction==1:continue
        effects=r.get("effects",[])
        if not isinstance(effects,list) or len(effects)>6:continue
        clean=[]
        for e in effects:
            if not isinstance(e,dict):continue
            power=e.get("power")
            if not isinstance(power,(float,int)) or isinstance(power,bool) or not math.isfinite(power) or power<=0:continue
            if e.get("type")=="stat" and e.get("stat") in STAT_CAPS:
                cl=e.get("classes",[])
                if not isinstance(cl,list) or len(cl)>100 or not all(isinstance(x,str) for x in cl):continue
                factions=e.get("factions",[])
                if not isinstance(factions,list) or len(factions)>100 or not all(isinstance(x,str) for x in factions):continue
                entry={"type":"stat","stat":e["stat"],"power":min(power,STAT_CAPS[e["stat"]]),"classes":cl}
                if factions:entry["factions"]=factions
                clean.append(entry)
            elif e.get("type")=="damage_combo":
                roles=e.get("roles",[]);statuses=e.get("statuses",[])
                if not isinstance(roles,list) or len(roles)!=2 or any(not isinstance(g,list) or not g or len(g)>100 or not all(isinstance(x,str) for x in g) for g in roles):continue
                if not isinstance(statuses,list) or not statuses or len(statuses)>20 or not all(isinstance(x,str) for x in statuses):continue
                clean.append({"type":"damage_combo","power":min(power,COMBO_CAP),"roles":roles,"statuses":statuses})
        if not clean:continue
        seen.add(id);entry={"id":id,"name":name[:100],"description":description[:500],"groups":groups,"distinct_classes":distinct,"faction_min":faction,"effects":clean}
        if faction_groups:entry["faction_groups"]=faction_groups
        if df:entry["distinct_factions"]=df
        if dimensions:entry["group_conditions"]=dimensions
        result.append(entry)
    return result

def factions_for(db,owner,ids=None):
    """Single indexed owner-scoped query, deduplicated membership per faction."""
    memberships=defaultdict(list)
    ids=None if ids is None else set(ids)
    for row in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind=="faction").order_by(Entry.id)):
        members=row.data.get("members",[])
        if not isinstance(members,list):continue
        for cid in set(x for x in members if isinstance(x,str) and (ids is None or x in ids)):
            memberships[cid].append({"id":row.id,"name":row.name})
    return dict(memberships)

def _groups_match(groups,members,used=frozenset(),field="archetype"):
    # Distinct people must fill each role group, even if custom groups overlap.
    if not groups:return True
    return any(_groups_match(groups[1:],members,used|{u["id"]},field) for u in members if u["id"] not in used and u.get(field) in groups[0])

def _dimension_match(conditions,scope):
    for dim,rule in conditions.items():
        counts=defaultdict(int)
        for u in scope:
            k=u.get("groups",{}).get(dim)
            if k:counts[k]+=1
        if len(counts)<rule.get("distinct",0) or max(counts.values(),default=0)<rule.get("same",0):return False
        if any(counts[k]<n for k,n in rule.get("members",{}).items()):return False
    return True

def resolve(units,memberships=None,rules=None):
    """Pure preview/battle resolution: ids are unit IDs or preview character IDs."""
    memberships=memberships or {};rules=definitions() if rules is None else rules
    classes={u["archetype"] for u in units}
    group=defaultdict(list);names={}
    for u in units:
        seen=set()
        for f in memberships.get(u.get("character"),[]):
            if f["id"] in seen:continue
            seen.add(f["id"]);group[f["id"]].append(u);names[f["id"]]=f["name"]
    # Deterministic tie break by ID; overlapping factions do not stack.
    best=min(group,key=lambda k:(-len(group[k]),k)) if group else None
    active=[];inactive=[];mods={u["id"]:{} for u in units}
    for r in rules:
        scope=units if not r["faction_min"] else group.get(best,[])
        ok=(len({u["archetype"] for u in scope})>=r["distinct_classes"] and len(scope)>=r["faction_min"]
            and len({u.get("faction_id") for u in scope if u.get("faction_id")})>=r.get("distinct_factions",0) and _groups_match(r["groups"],scope) and _groups_match(r.get("faction_groups",[]),scope,field="faction_id") and _dimension_match(r.get("group_conditions",{}),scope))
        view={k:r[k] for k in ("id","name","description")}
        if not ok:
            inactive.append(view);continue
        effects=[]
        for e in r["effects"]:
            item={**e}
            affected=[u["id"] for u in scope if (not e.get("classes") or u["archetype"] in e["classes"]) and (not e.get("factions") or u.get("faction_id") in e["factions"])]
            if e["type"]=="stat":
                actual={}
                for id in affected:
                    prev=mods[id].get(e["stat"],0)
                    add=max(0,min(e["power"],STAT_CAPS[e["stat"]]-prev))
                    if add:mods[id][e["stat"]]=round(prev+add,6);actual[id]=round(add,6)
                item["actual"]=actual
            else:
                item["member_ids"]=affected
            effects.append(item)
        active.append({**view,"member_ids":[u["id"] for u in scope],"faction":names.get(best) if r["faction_min"] else None,"effects":effects})
    return {"active":active,"inactive":inactive,"modifiers":mods,"distinct_classes":len(classes)}

def configure_battle(s,memberships=None,rules=None,relationship_pairs=None,builtin_factions_enabled=True):
    memberships=memberships or {}
    # Snapshot only members participating in this battle, not entire owner roster.
    s["synergy_factions"]={u["character"]:memberships[u["character"]] for u in s["units"] if u.get("character") in memberships}
    rules=definitions() if rules is None else rules
    s["synergy_rules"]=rules
    members={u.get("character") for u in s["units"] if u.get("character")}
    s["relationship_pairs"]=[p for p in (relationship_pairs or []) if set(p["members"])<=members]
    if builtin_factions_enabled:s["builtin_factions_version"]=1
    s["synergies"]={}
    for side in ("A","B"):
        units=[u for u in s["units"] if u["side"]==side]
        team=resolve(units,s["synergy_factions"],rules)
        attach_relationships(team,units,s["relationship_pairs"])
        if builtin_factions_enabled:attach_allegiances(team,units)
        from .patrons import attach_synergies
        attach_synergies(team,units)
        s["synergies"][side]=team
        for u in units:u["synergy_mods"]=team["modifiers"][u["id"]]

def damage_combo(s,u,t,e):
    if e.get("op")!="damage" or u["side"]==t["side"]:return (1,[])
    team=s.get("synergies",{}).get(u["side"],{})
    if not team:return (1,[])
    units={p["id"]:p for p in s["units"]}
    triggered=[];total=0
    for synergy in team.get("active",[]):
        for effect in synergy.get("effects",[]):
            if effect["type"]!="damage_combo" or u["id"] not in effect["member_ids"]:continue
            for status in t["effects"]:
                if status["id"] not in effect["statuses"]:continue
                partner=units.get(status.get("source"))
                if not partner or partner["id"]==u["id"] or partner["side"]!=u["side"] or partner["id"] not in effect["member_ids"]:continue
                role_a,role_b=effect["roles"]
                if not ((u["archetype"] in role_a and partner["archetype"] in role_b) or (u["archetype"] in role_b and partner["archetype"] in role_a)):continue
                power=min(effect["power"],COMBO_CAP-total)
                if power>0:
                    total+=power;triggered.append({"synergy":synergy["id"],"name":synergy["name"],"bonus":round(power,6),"partner":partner["id"],"status":status["id"]})
                break # one proc per configured combo, not per marker or stack
    return (1+total,triggered)

class Preview(BaseModel):
    ids:list[str]=Field(default_factory=list,max_length=5)

@router.post("/preview")
def preview(b:Preview,db=Depends(get_db),a:Account=Depends(account)):
    if len(set(b.ids))!=len(b.ids):raise HTTPException(422,"Duplicate members")
    rows={c.id:c for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(b.ids),Character.deleted==False,Character.archived==False))} if b.ids else {}
    if set(rows)!=set(b.ids):raise HTTPException(404,"Character unavailable")
    members=[{"id":cid,"character":cid,"archetype":rows[cid].archetype,"name":rows[cid].name,**faction_fields(rows[cid].state),**group_fields(rows[cid].state),"patron_id":rows[cid].state.get("patron_id")} for cid in b.ids]
    result=resolve(members,factions_for(db,a.id,b.ids) if members else {})
    attach_relationships(result,members,relations_for(db,a.id,b.ids))
    attach_allegiances(result,members)
    from .patrons import attach_synergies
    attach_synergies(result,members)
    return {**result,"members":members}
