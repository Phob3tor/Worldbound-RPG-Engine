"""Named per-recruit loadouts. Preview and apply use canonical owned equipment.

Presets are references, never copied items. Applying is all-or-nothing and
requires a preview hash; gear may move between owned recruits only after an
explicit transfer confirmation. References protect unique gear from salvage.
"""
import copy
import hashlib
import json
from collections import Counter
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Account,Character,get_db
from .auth import account
from .compatibility import freeze
from .gear_rules import SLOTS,gear_lock,equipment_snapshot,compatible_gear,requirement_view,allowed_slots,occupied_slots,equipped_anchor,legacy_snapshot,valid_loadout,loadout_occupancy

KIND="equipment_preset"
MAX_PER_RECRUIT=12
router=APIRouter(prefix="/api/equipment-presets")

def validate_preset(data,character_ids,gear_ids):
    if not isinstance(data,dict) or set(data)!={"character_id","slots"} or not isinstance(data["character_id"],str) or data["character_id"] not in character_ids:raise ValueError("Invalid preset recruit")
    slots=data["slots"];known=list(SLOTS)
    if not isinstance(slots,dict) or not set(slots)<=set(known):raise ValueError("Invalid preset slots")
    seen=set();desired={}
    from .inventory import items
    catalog=items()
    for slot,ref in slots.items():
        if ref is None:continue
        if not isinstance(ref,dict) or set(ref)!={"kind","id"} or ref["kind"] not in ("gear","legacy") or not isinstance(ref["id"],str) or not 1<=len(ref["id"])<=100:raise ValueError("Invalid preset item reference")
        if ref["kind"]=="gear":
            if ref["id"] not in gear_ids or ref["id"] in seen:raise ValueError("Missing or repeated preset gear")
            if isinstance(gear_ids,dict) and isinstance(gear_ids[ref["id"]],dict):
                item=gear_ids[ref["id"]]
                if slot not in allowed_slots(item):raise ValueError("Invalid preset gear slot")
                desired[slot]=equipment_snapshot(item,slot)
            seen.add(ref["id"])
        else:
            item=catalog.get(ref["id"])
            if not item or slot not in allowed_slots(item):raise ValueError("Invalid preset legacy slot")
            desired[slot]=legacy_snapshot(item,slot)
    if not valid_loadout(desired):raise ValueError("Conflicting equipment preset slots")
    return {"character_id":data["character_id"],"slots":{k:copy.deepcopy(slots.get(k)) for k in known}}

def rows(db,owner,character=None):
    stmt=select(Entry).where(Entry.owner==owner,Entry.kind==KIND)
    if character:stmt=stmt.where(Entry.data["character_id"].as_string()==character)
    return list(db.scalars(stmt.order_by(Entry.created,Entry.id)))

def preset_refs(db,owner):
    refs={}
    for row in rows(db,owner):
        for ref in row.data.get("slots",{}).values():
            if isinstance(ref,dict) and ref.get("kind")=="gear":refs.setdefault(ref["id"],[]).append({"id":row.id,"name":row.name,"character_id":row.data["character_id"]})
    return refs

def remove_character_presets(db,owner,character):
    """Call within the character purge transaction. No commit."""
    for row in rows(db,owner,character):db.delete(row)

def _row(db,id,owner):
    row=db.get(Entry,id)
    if not row or row.owner!=owner or row.kind!=KIND:raise HTTPException(404,"Equipment preset not found")
    return row

def _character(db,id,owner):
    row=db.get(Character,id)
    if not row or row.owner!=owner:raise HTTPException(404,"Character not found")
    if row.enemy or row.archived or row.deleted:raise HTTPException(409,"Choose an active recruit")
    return row

def _capture(db,a,c):
    out={}
    for slot in SLOTS:
        old=c.state.get("equipment",{}).get(slot)
        if not old:out[slot]=None;continue
        if old.get("generated") is True:
            from .gear import gear_row
            row=gear_row(db,old["id"],a.id)
            if row.data.get("equipped_to")!=c.id or equipped_anchor(row.data)!=slot:raise HTTPException(409,"Equipment link changed; re-equip the item first")
            out[slot]={"kind":"gear","id":row.id}
        else:out[slot]={"kind":"legacy","id":old["id"]}
    return {"character_id":c.id,"slots":out}

def _public(db,a,row):
    from .inventory import items
    catalog=items()
    names={};desired={}
    for slot,ref in row.data["slots"].items():
        if not ref:names[slot]=None;continue
        if ref["kind"]=="gear":
            x=db.get(Entry,ref["id"])
            names[slot]=x.name if x and x.owner==a.id and x.kind=="gear" else None
            if names[slot] and slot in allowed_slots(x.data):desired[slot]=equipment_snapshot(x.data,slot)
        else:
            item=catalog.get(ref["id"],{});names[slot]=item.get("name",ref["id"])
            if item and slot in allowed_slots(item):desired[slot]=legacy_snapshot(item,slot)
    return {"id":row.id,"name":row.name,**row.data,"slot_names":names,"occupancy":loadout_occupancy(desired)}

@router.get("")
def list_presets(character:str,db=Depends(get_db),a:Account=Depends(account)):
    _character(db,character,a.id)
    return {"presets":[_public(db,a,r) for r in rows(db,a.id,character)],"max_per_character":MAX_PER_RECRUIT}

class PresetCreate(BaseModel):
    character:str=Field(max_length=100)
    name:str=Field(min_length=1,max_length=80)

@router.post("")
def create(b:PresetCreate,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        c=_character(db,b.character,a.id);db.refresh(c)
        name=b.name.strip()
        if not name:raise HTTPException(422,"Enter a preset name")
        existing=rows(db,a.id,c.id)
        if len(existing)>=MAX_PER_RECRUIT:raise HTTPException(409,"Preset limit reached")
        if any(x.name.casefold()==name.casefold() for x in existing):raise HTTPException(409,"Preset name already in use for this recruit")
        row=Entry(owner=a.id,kind=KIND,name=name,data=_capture(db,a,c));db.add(row);db.commit()
        return _public(db,a,row)

class Confirm(BaseModel):
    confirm:bool=False

@router.post("/{id}/overwrite")
def overwrite(id:str,b:Confirm,db=Depends(get_db),a:Account=Depends(account)):
    if not b.confirm:raise HTTPException(409,"Confirm preset overwrite")
    with gear_lock:
        row=_row(db,id,a.id);db.refresh(row)
        c=_character(db,row.data["character_id"],a.id);db.refresh(c)
        row.data=_capture(db,a,c);db.commit();return _public(db,a,row)

@router.delete("/{id}")
def delete(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=_row(db,id,a.id);db.delete(row);db.commit();return {"ok":True}

def _plan(db,a,preset):
    from .inventory import items,owned
    from .rpg import stats
    c=_character(db,preset.data["character_id"],a.id)
    target=copy.deepcopy(c.state);old=target.get("equipment",{})
    catalog=items();bag=owned(db,a);desired={};slots={};blockers=[];transfers=[];sources={};identity={};rows_by_slot={}
    legacy_available=Counter({k:v.data["count"] for k,v in bag.items()})
    legacy_available.update(x["id"] for x in old.values() if isinstance(x,dict) and not x.get("generated"))
    selected=set()
    for slot in SLOTS:
        ref=preset.data["slots"].get(slot);current=old.get(slot)
        desc={"current":current["name"] if current else None,"desired":None,"transfer_from":None,"status":"keep"}
        def block(reason):
            blockers.append({"slot":slot,"reason":reason});desc["status"]="blocked"
        slots[slot]=desc
        if not ref:
            if current:desc["status"]="unequip"
            continue
        if slot=="mask":
            from .carnival_curiosities import assert_normal_mask_available
            try:assert_normal_mask_available(db,a,c.id,slot)
            except HTTPException as exc:block(exc.detail);continue
        if ref["kind"]=="gear":
            r=db.get(Entry,ref["id"])
            if not r or r.owner!=a.id or r.kind!="gear" or r.id in selected:block("Preset item is missing or repeated");continue
            selected.add(r.id);d=r.data;desc["desired"]=d["name"]
            owner=d.get("equipped_to");anchor=equipped_anchor(d)
            if slot not in allowed_slots(d) or c.rank<d["rank"] or c.level<d["required_level"] or not compatible_gear(d,c.state,slot):
                block("Rank, level, slot or equipment requirement");continue
            snapshot=equipment_snapshot(d,slot);identity[slot]={"id":r.id,"equipped_to":owner,"equipped_slot":anchor,"snapshot":snapshot}
            if owner:
                source=c if owner==c.id else db.get(Character,owner)
                item=source.state.get("equipment",{}).get(anchor) if source and source.owner==a.id else None
                if not item or not item.get("generated") or item.get("id")!=r.id:block("Equipment link changed; re-equip the item first");continue
                if owner!=c.id:
                    desc["transfer_from"]=source.name;transfers.append({"item":r.id,"name":r.name,"character":source.id,"character_name":source.name})
                    sources.setdefault(source.id,(source,copy.deepcopy(source.state)))
            desired[slot]=snapshot;rows_by_slot[slot]=r
        else:
            d=catalog.get(ref["id"]);stack=bag.get(ref["id"])
            desc["desired"]=d["name"] if d else ref["id"]
            identity[slot]={"legacy":d,"count":stack.data["count"] if stack else 0}
            if not d or slot not in allowed_slots(d) or c.rank<d["rank"] or not compatible_gear(d,c.state,slot):
                block("Rank, level, slot or equipment requirement");continue
            if legacy_available[ref["id"]]<1:block("Legacy item not available in inventory");continue
            legacy_available[ref["id"]]-=1;desired[slot]=legacy_snapshot(d,slot)
        if not current or current.get("id")!=ref["id"]:desc["status"]="equip"
    if not valid_loadout(desired):
        blockers.append({"slot":"loadout","reason":"Conflicting occupied slots"})
    occupancy=loadout_occupancy(desired)
    for slot,anchor in occupancy.items():
        if slot!=anchor:slots[slot]["occupied_by"]=anchor;slots[slot]["desired"]=desired[anchor]["name"]
    before=stats(target);trial={**target,"equipment":desired}
    after=stats(trial) if not blockers else None
    token=hashlib.sha256(json.dumps({"preset":preset.data,"target":c.id,"rank":c.rank,"level":c.level,"equipment":old,"stats":before,"items":identity},
                                    ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    result={"id":preset.id,"name":preset.name,"character":c.id,"slots":slots,"occupancy":occupancy,"blockers":blockers,"transfers":transfers,
            "before_power":before["power"],"after_power":after["power"] if after else None,"preview_token":token,"can_apply":not blockers}
    return result,c,target,desired,rows_by_slot,sources

@router.get("/{id}/preview")
def preview(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:return _plan(db,a,_row(db,id,a.id))[0]

class PresetApply(Confirm):
    preview_token:str=Field(min_length=64,max_length=64)
    allow_transfer:bool=False

@router.post("/{id}/apply")
def apply(id:str,b:PresetApply,db=Depends(get_db),a:Account=Depends(account)):
    from .gear import release_snapshot
    from .roster import display
    if not b.confirm:raise HTTPException(409,"Confirm preset application")
    with gear_lock:
        preset=_row(db,id,a.id);db.refresh(preset)
        p,c,target,desired,rows_by_slot,source_states=_plan(db,a,preset)
        if b.preview_token!=p["preview_token"]:raise HTTPException(409,"Preset preview changed; refresh it")
        if p["blockers"]:raise HTTPException(409,"Preset has unavailable equipment; no changes made")
        if p["transfers"] and not b.allow_transfer:raise HTTPException(409,"Confirm equipment transfers")
        # Remove existing anchors exactly once, including a two-handed item.
        # All legacy stacks are refunded before any new quantity is consumed.
        eq=target.setdefault("equipment",{})
        for item in eq.values():release_snapshot(db,a.id,c.id,item)
        db.flush()
        from .inventory import owned
        bag=owned(db,a)
        for slot,item in desired.items():
            if item.get("generated"):
                r=rows_by_slot[slot];source_id=r.data.get("equipped_to")
                if source_id and source_id in source_states:
                    source_states[source_id][1].get("equipment",{}).pop(equipped_anchor(r.data),None)
                r.data={**r.data,"equipped_to":c.id,"equipped_slot":slot}
            else:
                stack=bag[item["id"]]
                stack.data={**stack.data,"count":stack.data["count"]-1}
        for src,state in source_states.values():freeze(state);src.state=state
        freeze(target);target["equipment"]=desired;c.state=target;db.commit()
        return {"character":display(c),"preset":_public(db,a,preset),"transfers":p["transfers"]}
