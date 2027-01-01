"""Unique loot instances and safe inventory transfers. Legacy items stay usable."""
import copy
import secrets
import random
import hashlib,json
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Account,Character,get_db,uid
from .auth import account
from .compatibility import freeze
from .augmentation_rules import socket_view,enchant_view,salvage_block
from .content import read,module_value
from .equipment_presets import preset_refs
from .gear_rules import (gear_lock,SLOTS,SETS,RARITIES,roll_gear,equipment_snapshot,item_power,validate_gear,
    MAX_UPGRADE,MAX_REROLLS,MATERIAL_CAP,MATERIAL_KEYS,empty_materials,validate_materials,slot_catalog,compatible_gear,requirement_view,
    workshop_fields,salvage_yield,upgrade_cost,reroll_cost,reroll_options,reroll_affix,enhanced_bonuses,
    layout_view,category_catalog,allowed_slots,occupied_slots,resolve_anchor,equipped_anchor,conflicting_anchors,valid_loadout,legacy_snapshot,active_set_bonuses,material_definitions,effective_bonuses)

router=APIRouter(prefix="/api/gear")
BOSS_SETS=module_value("gear_rules","boss_sets")
RAID_SETS=module_value("gear_rules","raid_sets")

def gear_row(db,id,owner):
    row=db.get(Entry,id)
    if not row or row.owner!=owner or row.kind!="gear":raise HTTPException(404,"Gear not found")
    return row

def loot_plan(s,preview=False):
    """Pure reward plan shared by the real grant and the pre-combat preview.

    During a preview the final wave/stage determines the reward, not the
    first fight. No victory is assumed or persisted by this helper.
    """
    mode=s.get("mode")
    if mode not in ("arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge"):return None
    if mode=="raid" and (not isinstance(s.get("raid_total"),int) or s["raid_total"]<1 or (not preview and s.get("raid_stage")!=s["raid_total"])):return None
    floor=s.get("tower_floor")
    if mode=="tower":
        eligible=s.get("tower",{}).get("first_attempt") if preview else s.get("tower_eligible")
        if eligible is not True or type(floor) is not int or not 1<=floor<=40 or floor%5:return None
    bounty_slot=s.get("bounty_slot");bounty_day=s.get("bounty_day")
    if mode=="bounty":
        from .daily import valid_day
        eligible=s.get("bounty",{}).get("first_attempt") if preview else s.get("bounty_eligible")
        if eligible is not True or bounty_slot not in ("street","veteran","legendary") or not valid_day(bounty_day):return None
    challenge=s.get("challenge",{})
    if mode in ("daily_boss","weekly_challenge"):
        eligible=challenge.get("first_attempt") if preview else s.get("challenge_eligible")
        if eligible is not True or challenge.get("set_id") not in SETS:return None
    ep=s.get("enemy_params",{})
    # The canonical enemy roster—not merely an input knob—determines drops.
    enemies=[u for u in s["units"] if u.get("side")=="B"]
    rank=max([int(u.get("rank",1)) for u in enemies],default=int(ep.get("rank",1)))
    level=max([int(u.get("level",1)) for u in enemies],default=int(ep.get("level",1)))
    difficulty=s.get("difficulty","normal")
    wave=int(s.get("wave",1))
    if preview and mode=="survival" and int(s.get("waves",1))>wave:
        from .content import ranks
        wave=int(s["waves"])
        rank=int(ep["rank"])
        level=min(int(ep["level"])+2*(wave-1),ranks()[rank]["max_level"])
    if preview and mode=="raid":
        from .content import ranks
        stage=s["raid"]["route"]["stages"][-1]
        rank=int(stage["rank"]);level=min(int(stage["level"]),ranks()[rank]["max_level"])
        difficulty=stage["difficulty"]
    boss_id=s.get("boss_id");raid_id=s.get("raid_id")
    gear_rules=read("gear_rules")
    if mode=="boss":
        definition=next((x for x in read("bosses",[]) if x.get("id")==boss_id),{})
        boss_set=s.get("boss",{}).get("set_id") or definition.get("set_id") or BOSS_SETS.get(boss_id)
    elif mode=="raid":
        definition=next((x for x in read("raids",[]) if x.get("id")==raid_id),{})
        boss_set=s.get("raid",{}).get("set_id") or definition.get("set_id") or RAID_SETS.get(raid_id)
    elif mode=="tower":boss_set=s.get("tower",{}).get("set_id") or gear_rules["tower_set"]
    elif mode=="bounty":boss_set=s.get("bounty",{}).get("set_id") or gear_rules["bounty_set"]
    else:boss_set=None
    if mode in ("daily_boss","weekly_challenge"):boss_set=challenge["set_id"]
    count=3 if mode=="raid" else 2 if mode in ("boss","daily_boss","weekly_challenge") or (mode=="survival" and wave>=3) or (mode=="tower" and floor>20) or (mode=="bounty" and bounty_slot!="street") else 1
    reward=(s.get("tower",{}).get("reward",{}) if mode=="tower" else s.get("bounty",{}).get("reward",{}) if mode=="bounty" else challenge.get("reward",{}) if mode in ("daily_boss","weekly_challenge") else {})
    if isinstance(reward,dict) and type(reward.get("gear_count")) is int:count=max(0,min(10,reward["gear_count"]))
    from .custom_combat_rules import reward_config,reward_scale,optional_chance
    custom=reward_config(s)
    if custom is not None:count=min(10,reward_scale(s,count,"loot_amount"))
    rolls=[]
    for i in range(count):
        special=boss_set if i==0 else None
        # Milestone set slots rotate, ensuring the first 3 milestones supply a complete set.
        force_slot=SLOTS[(floor//5-1)%len(SLOTS)] if mode=="tower" and i==0 else None
        if mode=="bounty" and i==0:
            from datetime import date
            force_slot=SLOTS[(date.fromisoformat(bounty_day).toordinal()+("street","veteran","legendary").index(bounty_slot))%len(SLOTS)]
        rolls.append({"set_id":special,"slot":force_slot})
    return {"count":count,"rank":rank,"level":level,"difficulty":difficulty,"rolls":rolls,**({"custom_chance":optional_chance(s,"loot_chance",10000),"custom_rarity":custom["loot_rarity_weights"]} if custom is not None else {})}

def grant_loot(db,a,s):
    """Call once from the existing reward settlement transaction. No model calls/commit here."""
    if s.get("status")!="complete" or s.get("winner")!="A" or s.get("mode") not in ("arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge"):return []
    if s.get("loot_awarded") or (s.get("custom_game_rules") and "loot_awarded" in s):return copy.deepcopy(s["loot_awarded"])
    plan=loot_plan(s)
    if not plan:return []
    mode=s["mode"];rank=plan["rank"];level=plan["level"];result=[]
    from .anatomy import config as anatomy_config
    wearers=None
    if anatomy_config():
        wearers=[x["state"] for x in s.get("original_a",[]) if x.get("state")]
        if not wearers:
            for u in s["units"]:
                if u["side"]=="A" and u.get("character"):
                    c=db.get(Character,u["character"])
                    if c and c.owner==a.id:wearers.append(c.state)
    for roll in plan["rolls"]:
        if "custom_chance" in plan and secrets.randbelow(10000)>=plan["custom_chance"]:continue
        seed=secrets.randbelow(2**31)
        forced=None
        if plan.get("custom_rarity"):
            import random
            weights=plan["custom_rarity"]
            forced=int(random.Random(seed^0x120).choices(list(weights),weights=list(weights.values()))[0])
        try:
            if wearers:
                try:item=roll_gear(seed,rank,level,plan["difficulty"],roll["set_id"],force_slot=roll["slot"],wearers=wearers,force_rarity=forced)
                except ValueError:
                    item=roll_gear(seed,rank,level,plan["difficulty"],wearers=wearers,force_rarity=forced)
            else:item=roll_gear(seed,rank,level,plan["difficulty"],roll["set_id"],force_slot=roll["slot"],force_rarity=forced)
        except ValueError:
            if "custom_chance" not in plan:raise
            # A bespoke rarity must not invent a compatible base or block settlement.
            continue
        id=uid()
        item.update({"id":id,"source": {"mode":mode, "mission":s.get("mission"),"boss_id":s.get("boss_id"),"boss_tier":s.get("boss_tier"),"raid_id":s.get("raid_id"),"tower_floor":s.get("tower_floor"),"rank":rank,"level":level}})
        if mode=="bounty":item["source"].update({"bounty_day":s.get("bounty_day"),"bounty_slot":s.get("bounty_slot")})
        if mode in ("daily_boss","weekly_challenge"):item["source"]["challenge_id"]=s.get("challenge_id")
        db.add(Entry(id=id,owner=a.id,kind="gear",name=item["name"],data=item))
        from .frontier_systems import record_relic
        record_relic(a,item)
        result.append(copy.deepcopy(item))
    s["loot_awarded"]=copy.deepcopy(result)
    return result

def release_snapshot(db,owner,character,item):
    """Return replaced or purged equipment. Call while gear_lock held."""
    if not isinstance(item,dict) or not item.get("id"):return
    if item.get("generated") is True:
        row=db.get(Entry,item["id"])
        # A stale/detached snapshot never creates duplicate inventory.
        if row and row.owner==owner and row.kind=="gear":
            db.refresh(row)
            if row.data.get("equipped_to")==character:
                row.data={**row.data,"equipped_to":None,"equipped_slot":None}
        return
    row=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind=="item",Entry.data["item"].as_string()==item["id"]))
    if row:
        row.data={**row.data,"count":row.data["count"]+1}
    else:db.add(Entry(owner=owner,kind="item",name=item.get("name",item["id"]),data={"item":item["id"],"count":1}))

def _dismantle_reason(item,preset_count=0):
    if item.get("locked"):return "Item is locked"
    if item.get("favorite"):return "Item is a favorite"
    if item.get("equipped_to"):return "Unequip the item first"
    if item.get("generation",{}).get("status")=="running":return "Wait for generation to finish"
    if preset_count:return "Item is referenced by an equipment preset"
    return salvage_block(item)

def gear_view(row,names,refs=None,rules=None):
    d=row.data;rules=read("gear_rules") if rules is None else rules
    count=len((refs or {}).get(row.id,[]))
    from .frontier_systems import curse_view
    curse=curse_view(d)
    return {**d,**({"curse":curse} if curse else {}),**workshop_fields(d),"socket_slots":socket_view(d),"enchantments":enchant_view(d),"effective_bonuses":effective_bonuses(d),"augment_revision":d.get("augment_revision",0),**layout_view(d,rules=rules),**requirement_view(d,rules),"set_name":rules["sets"].get(d.get("set_id"),{}).get("name"),"equipped_name":names.get(d.get("equipped_to")), "created":row.created,"item_power":item_power(d),"salvage":salvage_yield(d),
            "favorite":bool(d.get("favorite")),"locked":bool(d.get("locked")),"preset_count":count,"dismantle_reason":_dismantle_reason(d,count)}

def materials_row(db,owner):
    return db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind=="gear_materials"))

def materials_balance(db,owner):
    row=materials_row(db,owner)
    return validate_materials(row.data) if row else empty_materials()

def balances(db,a):
    return {"training":a.training,"materials":materials_balance(db,a.id)}

def _change_materials(db,a,delta):
    row=materials_row(db,a.id)
    if row:db.refresh(row)
    before=validate_materials(row.data) if row else empty_materials()
    if set(delta)-set(before):raise HTTPException(422,"Unknown workshop material")
    after={k:min(MATERIAL_CAP,before[k]+delta.get(k,0)) for k in MATERIAL_KEYS}
    if any(v<0 for v in after.values()):raise HTTPException(409,"Insufficient workshop materials")
    if row:row.data=after
    else:db.add(Entry(owner=a.id,kind="gear_materials",name="Workshop materials",data=after))
    return {k:after[k]-before[k] for k in MATERIAL_KEYS}

def _affordable(cost,balance):
    return balance["training"]>=cost["training"] and all(balance["materials"].get(k,0)>=v for k,v in cost["materials"].items())

def _charge(db,a,cost):
    if not _affordable(cost,balances(db,a)):raise HTTPException(409,"Insufficient training points or workshop materials")
    a.training-=cost["training"]
    _change_materials(db,a,{k:-v for k,v in cost["materials"].items()})

def _scaled_workshop_cost(a,cost):
    if a is None or cost is None:return cost
    from .custom_combat_rules import account_progression,scale
    policy=account_progression(a)
    if not policy:return cost
    return {"training":scale(cost["training"],policy["gear_cost"]),"materials":{k:scale(v,policy["gear_cost"]) for k,v in cost["materials"].items()}}

def _preview(item,balance,preset_count=0,a=None):
    w=workshop_fields(item);u=w["upgrade_level"];r=w["reroll_count"]
    up=upgrade_cost(item,u+1) if u<MAX_UPGRADE else None
    rr=reroll_cost(item,r+1) if r<MAX_REROLLS else None
    up=_scaled_workshop_cost(a,up);rr=_scaled_workshop_cost(a,rr)
    choices=[]
    if rr:
        try:
            for stat in w["base_bonuses"]:
                choices.append({"affix":stat,"current":item["bonuses"][stat],"possible":reroll_options(item,stat)})
        except ValueError:
            choices=[]
    return {"revision":w["workshop_revision"],"augment_revision":item.get("augment_revision",0),"balance":balance,
            "upgrade":{"level":u,"max":MAX_UPGRADE,"cost":up,"affordable":bool(up and _affordable(up,balance)),
                       "next_bonuses":enhanced_bonuses(w["base_bonuses"],u+1) if up else None},
            "reroll":{"count":r,"max":MAX_REROLLS,"cost":rr,"affordable":bool(rr and choices and not item.get("locked") and _affordable(rr,balance)),"options":choices,"blocked":"Item is locked" if item.get("locked") else None},
            "dismantle":{**salvage_yield(item),"allowed":not _dismantle_reason(item,preset_count),"blocked":_dismantle_reason(item,preset_count)}}

@router.get("")
def list_gear(query:str="",slot:str="",rarity:int|None=None,equipped:str="",sort:str="recent",page:int=Query(1,ge=1),limit:int=Query(48,ge=1,le=150),db=Depends(get_db),a:Account=Depends(account),favorite:str="",locked:str="",set_id:str="",generation:str="",min_upgrade:int|None=None,category:str="",cursed:str="",compatible_character:str="",select_all:bool=False):
    from sqlalchemy import func
    import heapq
    base=select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")
    data=Entry.data
    pending=db.scalar(select(func.count()).select_from(base.where(data["generation"]["status"].as_string().in_(("queued","running"))).subquery()))
    stmt=base
    if rarity:stmt=stmt.where(data["rarity"].as_integer()==rarity)
    if equipped:
        occupied=func.coalesce(data["equipped_to"].as_string(),"")!=""
        stmt=stmt.where(occupied if equipped=="yes" else ~occupied)
    for value,field in ((favorite,"favorite"),(locked,"locked")):
        if value:stmt=stmt.where(func.coalesce(data[field].as_boolean(),False)==(value=="yes"))
    if set_id:stmt=stmt.where(data["set_id"].as_string().is_(None) if set_id=="none" else data["set_id"].as_string()==set_id)
    if generation:stmt=stmt.where(data["generation"]["status"].as_string()==generation)
    if min_upgrade is not None:stmt=stmt.where(func.coalesce(data["upgrade_level"].as_integer(),0)>=min_upgrade)
    target=None
    rules=read("gear_rules");sets=rules["sets"]
    if compatible_character:
        from .roster import own
        target=own(db,compatible_character,a.id)
        if target.enemy or target.archived:raise HTTPException(409,"Choose an active recruit")
        stmt=stmt.where(data["rank"].as_integer()<=target.rank,func.coalesce(data["required_level"].as_integer(),1)<=target.level)
    q=query.casefold()[:100]
    # Unicode casefold and computed layout/curse/compatibility remain authoritative
    # Python checks. Push all straightforward predicates to SQLite first.
    names=dict(db.execute(select(Character.id,Character.name).where(Character.owner==a.id)).all()) if q else {}
    from .frontier_systems import curse_for
    def match(r):
        d=r.data
        return (not cursed or bool(curse_for(d))==(cursed=="yes")) and (not slot or slot in allowed_slots(d,rules)) and (not category or layout_view(d,rules=rules)["category"]==category) and (not q or q in " ".join((d.get("name",""),sets.get(d.get("set_id"),{}).get("name",""),names.get(d.get("equipped_to"),""))).casefold()) and (target is None or compatible_gear(d,target.state,slot=slot or None,rules=rules))
    fallback=bool(q or slot or category or cursed or target is not None)
    order={"rarity":(data["rarity"].as_integer().desc(),data["level"].as_integer().desc()),"level":(data["level"].as_integer().desc(),data["rarity"].as_integer().desc())}
    py_sort=sort in ("power","power_asc","enhancement","name")
    skip=(page-1)*limit;end=skip+limit
    selection_ids=[]
    if not fallback and not py_sort:
        total=db.scalar(select(func.count()).select_from(stmt.subquery()))
        ordered=stmt.order_by(*order.get(sort,(Entry.created.desc(),)),Entry.id)
        rows=db.scalars(ordered.offset(skip).limit(limit)).all()
        if select_all:selection_ids=list(db.scalars(ordered.with_only_columns(Entry.id).limit(150)))
    elif not py_sort:
        # Keep only the requested page while counting computed filters.
        rows=[];total=0
        for r in db.scalars(stmt.order_by(*order.get(sort,(Entry.created.desc(),)),Entry.id).execution_options(yield_per=250)):
            if not match(r):continue
            if skip<=total<end:rows.append(r)
            if select_all and total<150:selection_ids.append(r.id)
            total+=1
    else:
        key={"power":lambda r:(-item_power(r.data),r.id),"power_asc":lambda r:(item_power(r.data),r.id),"enhancement":lambda r:(-r.data.get("upgrade_level",0),-item_power(r.data),r.id),"name":lambda r:(r.name.casefold(),r.id)}[sort]
        total=0
        def matches():
            nonlocal total
            for r in db.scalars(stmt.execution_options(yield_per=250)):
                if match(r):
                    total+=1;yield r
        ordered=heapq.nsmallest(max(end,150 if select_all else 0),matches(),key=key)
        rows=ordered[skip:end]
        if select_all:selection_ids=[r.id for r in ordered[:150]]
    if not q:
        equipped_ids={r.data.get("equipped_to") for r in rows if r.data.get("equipped_to")}
        if equipped_ids:names=dict(db.execute(select(Character.id,Character.name).where(Character.owner==a.id,Character.id.in_(equipped_ids))).all())
    refs=preset_refs(db,a.id)
    return {"items":[gear_view(r,names,refs,rules) for r in rows],"total":total,"page":page,"limit":limit,"pending":pending,
            "sets":[{"id":k,**v} for k,v in sets.items()],"rarities":list(rules["rarities"]),"slots":slot_catalog(rules),"categories":category_catalog(rules),
            "balance":balances(db,a),"material_definitions":material_definitions(rules),"workshop":{"max_upgrade":MAX_UPGRADE,"max_rerolls":MAX_REROLLS},
            **({"selection_ids":selection_ids,"selection_truncated":total>150} if select_all else {})}

@router.get("/media")
def gear_media(ids:str="",db=Depends(get_db),a:Account=Depends(account)):
    """Project only image references for visible equipped item thumbnails."""
    requested=list(dict.fromkeys(x for x in ids.split(",") if x))
    if len(requested)>100 or any(len(x)>64 for x in requested):raise HTTPException(422,"At most 100 equipment identifiers")
    if not requested:return {"images":{}}
    rows=db.execute(select(Entry.id,Entry.data["image"].as_string()).where(Entry.owner==a.id,Entry.kind=="gear",Entry.id.in_(requested)))
    return {"images":{key:value for key,value in rows}}

@router.get("/{id}")
def get_gear(id:str,db=Depends(get_db),a:Account=Depends(account)):
    row=gear_row(db,id,a.id)
    c=db.get(Character,row.data.get("equipped_to")) if row.data.get("equipped_to") else None
    return gear_view(row,{c.id:c.name} if c and c.owner==a.id else {},preset_refs(db,a.id))

class GearEquip(BaseModel):
    character:str
    item:str
    slot:str|None=None

@router.post("/equip")
def equip(b:GearEquip,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own,display
    with gear_lock:
        row=gear_row(db,b.item,a.id);db.refresh(row)
        data=row.data
        target=own(db,b.character,a.id);db.refresh(target)
        if target.enemy or target.archived or target.deleted:raise HTTPException(409,"Choose an active recruit")
        if target.rank<data["rank"] or target.level<data["required_level"]:raise HTTPException(409,"Rank or level requirement")
        try:slot=resolve_anchor(data,target.state,b.slot)
        except ValueError as exc:raise HTTPException(409,str(exc))
        if slot=="mask":
            from .carnival_curiosities import assert_normal_mask_available
            assert_normal_mask_available(db,a,target.id,slot)
        st=copy.deepcopy(target.state);freeze(st);eq=st.setdefault("equipment",{})
        source_id=data.get("equipped_to");source_anchor=equipped_anchor(data)
        if source_id==target.id and source_anchor==slot and eq.get(slot,{}).get("id")==row.id:
            return display(target)
        if source_id:
            source=db.get(Character,source_id)
            if not source or source.owner!=a.id:raise HTTPException(409,"Equipment link changed")
            db.refresh(source)
            src=st if source_id==target.id else copy.deepcopy(source.state);freeze(src)
            linked=src.get("equipment",{}).get(source_anchor)
            if not linked or not linked.get("generated") or linked["id"]!=row.id:raise HTTPException(409,"Equipment link changed")
            src["equipment"].pop(source_anchor)
            if source_id!=target.id:source.state=src
        for anchor in conflicting_anchors(eq,data,slot):
            release_snapshot(db,a.id,target.id,eq.pop(anchor))
        eq[slot]=equipment_snapshot(data,slot)
        if not valid_loadout(eq):raise HTTPException(409,"Conflicting equipment slots")
        target.state=st
        row.data={**row.data,"equipped_to":target.id,"equipped_slot":slot}
        db.commit()
        return display(target)

@router.post("/unequip")
def unequip(b:GearEquip,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own,display
    with gear_lock:
        row=gear_row(db,b.item,a.id);db.refresh(row)
        if row.data.get("equipped_to")!=b.character:raise HTTPException(409,"Item not equipped by this recruit")
        target=own(db,b.character,a.id,True);db.refresh(target)
        st=copy.deepcopy(target.state);freeze(st)
        slot=equipped_anchor(row.data);old=st.get("equipment",{}).get(slot)
        if old and old.get("generated") and old.get("id")==row.id:st["equipment"].pop(slot)
        target.state=st;row.data={**row.data,"equipped_to":None,"equipped_slot":None}
        db.commit()
        return display(target)

class WorkshopAction(BaseModel):
    revision:int=Field(ge=0,le=MAX_UPGRADE+MAX_REROLLS,strict=True)

class RerollAction(WorkshopAction):
    affix:str
    confirm:bool=False

def _workshop_row(db,a,id,revision):
    row=gear_row(db,id,a.id);db.refresh(row);db.refresh(a)
    w=workshop_fields(row.data)
    if revision!=w["workshop_revision"]:raise HTTPException(409,"Workshop preview changed; refresh it")
    return row,w

def _apply_workshop(db,a,row,w,cost):
    item={**row.data,**w}
    item["bonuses"]=enhanced_bonuses(w["base_bonuses"],w["upgrade_level"])
    try:validate_gear(item,row.id)
    except ValueError as e:raise HTTPException(422,str(e))
    _charge(db,a,_scaled_workshop_cost(a,cost))
    # Update the actual equipped recruit in the same transaction. The old
    # combat snapshot remains intentionally fixed until the next fight.
    equipped=item.get("equipped_to")
    if equipped:
        c=db.get(Character,equipped)
        if c and c.owner==a.id:
            db.refresh(c);state=copy.deepcopy(c.state)
            anchor=equipped_anchor(item);old=state.get("equipment",{}).get(anchor)
            if old and old.get("generated") and old.get("id")==row.id:
                state["equipment"][anchor]=equipment_snapshot(item,anchor);c.state=state
            else:item["equipped_to"]=None;item["equipped_slot"]=None
        else:item["equipped_to"]=None;item["equipped_slot"]=None
    row.data=item;db.commit()
    c=db.get(Character,item["equipped_to"]) if item.get("equipped_to") else None
    refs=preset_refs(db,a.id)
    return {"item":gear_view(row,{c.id:c.name} if c else {},refs),"preview":_preview(row.data,balances(db,a),len(refs.get(row.id,[])),a)}

@router.get("/{id}/workshop")
def workshop(id:str,db=Depends(get_db),a:Account=Depends(account)):
    row=gear_row(db,id,a.id)
    c=db.get(Character,row.data["equipped_to"]) if row.data.get("equipped_to") else None
    refs=preset_refs(db,a.id)
    return {"item":gear_view(row,{c.id:c.name} if c and c.owner==a.id else {},refs),"preview":_preview(row.data,balances(db,a),len(refs.get(row.id,[])),a)}

@router.post("/{id}/upgrade")
def upgrade(id:str,b:WorkshopAction,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row,w=_workshop_row(db,a,id,b.revision)
        if w["upgrade_level"]>=MAX_UPGRADE:raise HTTPException(409,"Maximum enhancement level reached")
        w["upgrade_level"]+=1;w["workshop_revision"]+=1
        return _apply_workshop(db,a,row,w,upgrade_cost(row.data,w["upgrade_level"]))

@router.post("/{id}/reroll")
def reroll(id:str,b:RerollAction,db=Depends(get_db),a:Account=Depends(account)):
    if not b.confirm:raise HTTPException(409,"Confirm affix reroll")
    with gear_lock:
        row,w=_workshop_row(db,a,id,b.revision)
        if row.data.get("locked"):raise HTTPException(409,"Item is locked")
        if w["reroll_count"]>=MAX_REROLLS:raise HTTPException(409,"Maximum affix rerolls reached")
        try:base,stat=reroll_affix(row.data,b.affix,random.Random(secrets.randbelow(2**32)))
        except ValueError as e:raise HTTPException(422,str(e))
        w["base_bonuses"]=base;w["reroll_count"]+=1;w["workshop_revision"]+=1
        result=_apply_workshop(db,a,row,w,reroll_cost(row.data,w["reroll_count"]))
        result["affix_result"]={"previous":b.affix,"stat":stat,"value":result["item"]["bonuses"][stat]}
        return result

class GearDelete(BaseModel):
    confirm:bool=False
    revision:int|None=Field(default=None,ge=0,le=MAX_UPGRADE+MAX_REROLLS,strict=True)
    augment_revision:int|None=Field(default=None,ge=0,le=1_000_000_000,strict=True)

@router.post("/{id}/dismantle")
def dismantle(id:str,b:GearDelete,db=Depends(get_db),a:Account=Depends(account)):
    # Optional inventory housekeeping, never dismantle gear in use or active generation.
    if not b.confirm:raise HTTPException(409,"Confirm dismantling")
    with gear_lock:
        row=gear_row(db,id,a.id);db.refresh(row);db.refresh(a)
        reason=_dismantle_reason(row.data,len(preset_refs(db,a.id).get(row.id,[])))
        if reason:raise HTTPException(409,reason)
        if b.revision is not None and b.revision!=workshop_fields(row.data)["workshop_revision"]:raise HTTPException(409,"Workshop preview changed; refresh it")
        if b.augment_revision is not None and b.augment_revision!=row.data.get("augment_revision",0):raise HTTPException(409,"Augmentation preview changed")
        reward=salvage_yield(row.data)
        a.training+=reward["training"];a.points+=reward.get("promotion",0)
        materials=_change_materials(db,a,reward["materials"])
        db.delete(row);db.commit()
        return {"ok":True,"training":a.training,"earned":reward["training"],"promotion":reward.get("promotion",0),"materials":materials,"balance":balances(db,a)}


class GearFlags(BaseModel):
    favorite:bool|None=None
    locked:bool|None=None

@router.post("/{id}/flags")
def flags(id:str,b:GearFlags,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=gear_row(db,id,a.id);db.refresh(row)
        row.data={**row.data,**b.model_dump(exclude_none=True)}
        db.commit()
        c=db.get(Character,row.data["equipped_to"]) if row.data.get("equipped_to") else None
        return gear_view(row,{c.id:c.name} if c and c.owner==a.id else {},preset_refs(db,a.id))

class GearBatch(BaseModel):
    ids:list[str]=Field(min_length=1,max_length=150)
    action:Literal["favorite","unfavorite","lock","unlock","dismantle"]
    confirm:bool=False
    preview_token:str|None=None

def _selected_rows(db,a,ids):
    if len(set(ids))!=len(ids) or any(not isinstance(i,str) or not 1<=len(i)<=100 for i in ids):
        raise HTTPException(422,"Invalid or duplicate gear selection")
    rows={r.id:r for r in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear",Entry.id.in_(ids)).execution_options(populate_existing=True))}
    if len(rows)!=len(ids):raise HTTPException(404,"Gear not found")
    return [rows[id_] for id_ in ids]

def _batch_preview(db,a,items):
    refs=preset_refs(db,a.id);eligible=[];eligible_items=[];blocked=[];total={"training":0,"materials":empty_materials()}
    signature=[]
    for row in items:
        d=row.data;count=len(refs.get(row.id,[]));reason=_dismantle_reason(d,count)
        signature.append({"id":row.id,"name":row.name,"rarity":d.get("rarity"),"level":d.get("level"),"slot":d.get("slot"),"revision":workshop_fields(d)["workshop_revision"],"augment_revision":d.get("augment_revision",0),"reason":reason,"presets":count})
        if reason:blocked.append({"id":row.id,"name":row.name,"reason":reason})
        else:
            eligible.append(row.id);eligible_items.append({"id":row.id,"name":row.name,"rarity":d.get("rarity"),"level":d.get("level"),"slot":d.get("slot")});got=salvage_yield(d)
            total["training"]+=got["training"]
            if got.get("promotion"):total["promotion"]=total.get("promotion",0)+got["promotion"]
            signature[-1]["reward"]=got
            for k,v in got["materials"].items():total["materials"][k]+=v
    token=hashlib.sha256(json.dumps(signature,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return {"eligible":eligible,"eligible_items":eligible_items,"blocked":blocked,"reward":total,"preview_token":token}

@router.post("/batch-preview")
def batch_preview(b:GearBatch,db=Depends(get_db),a:Account=Depends(account)):
    if b.action!="dismantle":raise HTTPException(422,"Preview is available for dismantling")
    with gear_lock:return _batch_preview(db,a,_selected_rows(db,a,b.ids))

@router.post("/batch")
def batch(b:GearBatch,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        db.refresh(a);items=_selected_rows(db,a,b.ids)
        if b.action!="dismantle":
            key,value={"favorite":("favorite",True),"unfavorite":("favorite",False),"lock":("locked",True),"unlock":("locked",False)}[b.action]
            for row in items:row.data={**row.data,key:value}
            db.commit();return {"ok":True,"count":len(items),"ids":b.ids}
        p=_batch_preview(db,a,items)
        if not b.confirm or b.preview_token!=p["preview_token"]:raise HTTPException(409,"Confirm current batch dismantle preview")
        if p["blocked"]:raise HTTPException(409,"Selection contains protected or unavailable gear; nothing dismantled")
        a.training+=p["reward"]["training"];a.points+=p["reward"].get("promotion",0)
        actual=_change_materials(db,a,p["reward"]["materials"])
        for row in items:db.delete(row)
        db.commit()
        return {"ok":True,"count":len(items),"ids":b.ids,"reward":{"training":p["reward"]["training"],"materials":actual,**({"promotion":p["reward"]["promotion"]} if p["reward"].get("promotion") else {})},"balance":balances(db,a)}

class GearCompare(BaseModel):
    ids:list[str]=Field(min_length=1,max_length=5)
    character:str|None=None
    slot:str|None=None

@router.post("/compare")
def compare(b:GearCompare,db=Depends(get_db),a:Account=Depends(account)):
    from .rpg import stats
    from .roster import own
    with gear_lock:
        if not b.character and len(b.ids)<2:raise HTTPException(422,"Select two items or choose a recruit")
        items=_selected_rows(db,a,b.ids);refs=preset_refs(db,a.id)
        c=own(db,b.character,a.id) if b.character else None
        if c and (c.enemy or c.archived or c.deleted):raise HTTPException(409,"Choose an active recruit")
        base=stats(c.state) if c else None
        names={r.id:r.name for r in db.scalars(select(Character).where(Character.owner==a.id))}
        out=[]
        for row in items:
            d=row.data;v=gear_view(row,names,refs)
            result={"item":v,"can_equip":None,"reason":None,"replaces":None,"after":None,"delta":None}
            if c:
                result["can_equip"]=c.rank>=d["rank"] and c.level>=d["required_level"]
                if not result["can_equip"]:result["reason"]="Rank or level requirement"
                else:
                    try:
                        anchor=resolve_anchor(d,c.state,b.slot)
                        if anchor=="mask":
                            from .carnival_curiosities import assert_normal_mask_available
                            assert_normal_mask_available(db,a,c.id,anchor)
                    except (ValueError,HTTPException) as exc:result["can_equip"]=False;result["reason"]=exc.detail if isinstance(exc,HTTPException) else str(exc)
                if result["can_equip"]:
                    st=copy.deepcopy(c.state);eq=st.setdefault("equipment",{})
                    if d.get("equipped_to")==c.id:
                        result["already_equipped"]=equipped_anchor(d)==anchor and eq.get(anchor,{}).get("id")==row.id
                        eq.pop(equipped_anchor(d),None)
                    replaced=[eq.pop(k) for k in conflicting_anchors(eq,d,anchor)]
                    result["replaces"]=replaced[0]["name"] if replaced else None
                    result["replaces_all"]=[x["name"] for x in replaced];result["slot"]=anchor
                    result["replaced_items"]=[{**{k:x.get(k) for k in ("id","name","slot","rarity","level","set_id")},"effective_bonuses":effective_bonuses(x,state=c.state)} for x in replaced]
                    eq[anchor]=equipment_snapshot(d,anchor)
                    after=stats(st)
                    before_num=_numeric_stats(base);after_num=_numeric_stats(after)
                    values=sorted(set(before_num)|set(after_num))
                    result["after"]={k:after_num.get(k,0) for k in values}
                    result["delta"]={k:round(after_num.get(k,0)-before_num.get(k,0),5) for k in values}
                    result["sets_before"]=_set_details(c.state)
                    result["sets_after"]=_set_details(st)
            out.append(result)
        return {"items":out,"character":{"id":c.id,"name":c.name,"stats":_numeric_stats(base)} if c else None}

STRATEGIES=("power","damage","defense","hp","initiative","crit","healing","status_accuracy","status_resistance","balanced","class","custom")

class AutoEquip(BaseModel):
    character:str
    strategy:Literal["power","damage","defense","hp","initiative","crit","healing","status_accuracy","status_resistance","balanced","class","custom"]="power"
    protect_favorites:bool=True
    weights:dict[str,float]=Field(default_factory=dict,max_length=100)
    keep_slots:list[str]=Field(default_factory=list,max_length=100)
    confirm:bool=False
    preview_token:str|None=None

def _numeric_stats(s):
    out={k:v for k,v in s.items() if type(v) in (float,int)}
    out.update({"primary:"+k:v for k,v in s.get("primary",{}).items() if type(v) in (float,int)})
    return out

def _strategy_weights(b,before,rules):
    from .content import classes
    from math import isfinite
    stats=_numeric_stats(before)
    # Allowed dynamic fields include resource buffs that start at zero and the
    # module's own numeric attributes. No arbitrary client key is evaluated.
    stats.update({k:0 for k in rules.get("stat_caps",{}) if k.startswith(("resource_max:","resource_start:","resource_regen:")) and k not in stats})
    catalog=sorted(stats)
    def valid(weights):return {k:v for k,v in weights.items() if k in stats and v>0}
    profiles={
        "power":{"hp":.125,"attack":2,"defense":1.5,"initiative":1,"crit":100},
        "damage":{"attack":1,"crit":.35,"crit_damage":.18,"accuracy":.15},
        "defense":{"defense":1,"resistance":.3,"evasion":.2},
        "hp":{"hp":1},"initiative":{"initiative":1},
        "crit":{"crit":1,"crit_damage":.45},
        "healing":{"healing_power":1,"status_accuracy":.12,"initiative":.16},
        "status_accuracy":{"status_accuracy":1},"status_resistance":{"status_resistance":1},
        "balanced":{k:1 for k in stats if k!="power" and not k.startswith("primary:")},
    }
    if b.strategy=="custom":
        if not b.weights or any(k not in stats or not isfinite(v) or not 0<=v<=100 for k,v in b.weights.items()) or not any(v>0 for v in b.weights.values()):
            raise HTTPException(422,"Choose valid module attributes and positive weights (0–100)")
        weights={k:v for k,v in b.weights.items() if v}
    elif b.strategy=="class":
        c=classes().get(before.get("archetype"),{}) # caller attaches authoritative class ID below
        role=c.get("role");tags=set(c.get("tags",[]))
        if role=="healer" or tags&{"heal","healing","medic"}:weights=profiles["healing"]
        elif role=="tank" or tags&{"tank","guard"}:weights={**profiles["defense"],"hp":.7}
        elif role=="controller" or tags&{"control","controller","psychological"}:weights={**profiles["status_accuracy"],"initiative":.4}
        elif role=="support" or tags&{"support","buff"}:weights={"status_accuracy":.7,"initiative":.6,"healing_power":.5,"hp":.2}
        else:weights=profiles["damage"]
        weights={**weights,**{"primary:"+k:.2 for k in c.get("preferred",[]) if "primary:"+k in stats}}
    else:weights=profiles[b.strategy]
    weights=valid(weights)
    if b.strategy=="healing" and "healing_power" not in stats:
        # Legacy worlds have no healing-power stat; do not pretend equipment
        # can increase it. Prioritize turn speed and survivability instead.
        weights=valid({"initiative":1,"hp":.3,"defense":.2})
    if not weights:weights=valid(profiles["balanced"])
    denom={k:max(abs(stats[k]),.1 if k in ("accuracy","evasion","crit","status_accuracy","status_resistance","resistance","healing_power","shield_power") else 1) for k in weights}
    norm={k:v/denom[k] for k,v in weights.items()}
    if b.strategy=="power":
        norm=valid(profiles["power"]);score=lambda s:s.get("power",0)
    else:
        exact_norm=dict(norm)
        score=lambda s:sum(_numeric_stats(s).get(k,0)*v for k,v in exact_norm.items())
        if "power" in norm:
            power_weight=norm.pop("power")
            for k,v in valid(profiles["power"]).items():norm[k]=norm.get(k,0)+power_weight*v
    return catalog,weights,norm,score

def _set_details(state):
    from .gear_rules import eligible_equipment,equipment_passives
    eq=eligible_equipment(state)
    return {"bonuses":active_set_bonuses(eq),"passives":equipment_passives(state)}

def _change_rows(old,new,rules):
    def item(x):
        if not x:return None
        return {k:x.get(k) for k in ("id","name","rarity","level","generated","set_id","bonuses")}
    return [{"slot":slot,"current":old.get(slot,{}).get("name"),"desired":new.get(slot,{}).get("name"),
             "current_item":item(old.get(slot)),"desired_item":item(new.get(slot))}
             for slot in rules["slots"] if old.get(slot,{}).get("id")!=new.get(slot,{}).get("id")]

def _auto_plan(db,a,c,b=None):
    """Bounded, deterministic gear search with exact-stat finalists.
    Protected anchors and their occupied slots stay fixed throughout the search.
    Nothing in the preview writes any game data.
    """
    from collections import Counter
    from .inventory import items,owned
    from .rpg import stats
    from .gear_rules import loadout_occupancy
    rules=read("gear_rules");old=copy.deepcopy(c.state.get("equipment",{}));defs=items();bag=owned(db,a)
    b=b or AutoEquip(character=c.id)
    if len(set(b.keep_slots))!=len(b.keep_slots) or any(k not in rules["slots"] for k in b.keep_slots):
        raise HTTPException(422,"Invalid or duplicate retained slots")
    available={};counts=Counter();rows_by_id={};protected={};reserved=set()
    all_gear=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")))
    by_id={row.id:row for row in all_gear}
    for slot,item in old.items():
        row=by_id.get(item.get("id")) if item.get("generated") else None
        d=row.data if row else item
        try:space=set(occupied_slots(item,slot,rules))
        except ValueError as exc:raise HTTPException(409,"Existing equipment needs manual review before auto-equip") from exc
        reason=("Locked equipment" if d.get("locked") else "Favorite equipment" if b.protect_favorites and d.get("favorite") else
                "Retained by player" if space.intersection(b.keep_slots) else
                "Current equipment link unavailable" if item.get("generated") and (row is None or d.get("equipped_to")!=c.id or equipped_anchor(d)!=slot) else
                "Existing legacy compatibility" if not compatible_gear(item,c.state,slot,rules) or c.rank<item.get("rank",1) or c.level<item.get("required_level",1) else None)
        if reason:protected[slot]=reason;reserved.update(space)
    reserved.update(b.keep_slots)
    # A protected item cannot be moved or borrowed. Inventory locks also
    # reserve the item even when it isn't equipped. Other recruits never lose gear.
    for row in all_gear:
        d=row.data
        if d.get("equipped_to") not in (None,c.id):continue
        if d.get("equipped_to")==c.id and (old.get(equipped_anchor(d),{}).get("id")!=row.id or equipped_anchor(d) in protected):continue
        if d.get("locked") or b.protect_favorites and d.get("favorite"):continue
        if c.rank<d["rank"] or c.level<d["required_level"]:continue
        key=("gear",row.id);available[key]=d;counts[key]=1;rows_by_id[row.id]=row
    for id_,row in bag.items():
        key=("legacy",id_);counts[key]=row.data["count"]
    for slot,item in old.items():
        if isinstance(item,dict) and not item.get("generated") and slot not in protected:counts["legacy",item["id"]]+=1
    for key,n in list(counts.items()):
        if key[0]=="legacy" and n>0 and key[1] in defs and defs[key[1]]["rank"]<=c.rank and defs[key[1]].get("required_level",1)<=c.level:available[key]=defs[key[1]]
    before=stats(c.state);catalog,weights,norm,exact=_strategy_weights(b,{**before,"archetype":c.archetype},rules)
    def estimate(d):
        bonuses=effective_bonuses(d,state=c.state)
        return sum(bonuses.get(k,0)*v for k,v in norm.items())
    candidates={k:[] for k in rules["slots"]}
    mask_occupied=False
    if "mask" in candidates:
        from .carnival_curiosities import bound_mask
        mask_occupied=bool(bound_mask(db,a.id,c.id))
    for key,d in available.items():
        value=estimate(d)
        for slot in allowed_slots(d,rules):
            if mask_occupied and slot=="mask":continue
            space=frozenset(occupied_slots(d,slot,rules))
            if not space&reserved and compatible_gear(d,c.state,slot,rules):
                candidates[slot].append((key,d,space,value))
    for slot,options in candidates.items():
        options.sort(key=lambda x:(-x[3],x[0]))
        top=options[:12];seen={x[1].get("set_id") for x in top}
        for option in options[12:]:
            sid=option[1].get("set_id")
            if sid and sid not in seen and len(top)<22:top.append(option);seen.add(sid)
        candidates[slot]=top
    set_powers={sid:[(int(n),sum(bonus.get(k,0)*v for k,v in norm.items())) for n,bonus in row["bonuses"].items()] for sid,row in rules["sets"].items()}
    kept={slot:old[slot] for slot in protected}
    initial_sets=Counter(x.get("set_id") for x in kept.values() if x.get("generated"))
    def score(loadout):
        set_counts=initial_sets+Counter(x[1].get("set_id") for x in loadout.values() if x[1].get("generated"))
        return sum(x[3] for x in loadout.values())+sum(power for sid,n in set_counts.items() for threshold,power in set_powers.get(sid,()) if n>=threshold)
    beam=[({},Counter(),frozenset(reserved),0.0)]
    for slot in rules["slots"]:
        nxt=[]
        for chosen,used,space,prior in beam:
            nxt.append((chosen,used,space,prior))
            if slot in space:continue
            for option in candidates[slot]:
                key,d,occupied,power=option
                if used[key]>=counts[key] or space&occupied:continue
                load={**chosen,slot:option};counter=used.copy();counter[key]+=1
                nxt.append((load,counter,space|occupied,score(load)))
        nxt.sort(key=lambda x:(-x[3],tuple((k,v[0]) for k,v in x[0].items())))
        beam=nxt[:32]
    best_score=exact(before);best=old;best_refs={}
    for slot,item in old.items():best_refs[slot]=("gear" if item.get("generated") else "legacy",item["id"])
    for chosen,_,_,_ in beam:
        desired={**kept,**{slot:(equipment_snapshot(d,slot) if key[0]=="gear" else legacy_snapshot(d,slot))
                 for slot,(key,d,_,_) in chosen.items()}}
        if not valid_loadout(desired,rules):continue
        after=stats({**c.state,"equipment":desired});value=exact(after)
        if value>best_score+1e-10:
            best_score=value;best=desired;best_refs={**{slot:("gear" if item.get("generated") else "legacy",item["id"]) for slot,item in kept.items()},**{slot:x[0] for slot,x in chosen.items()}}
    after=stats({**c.state,"equipment":best})
    before_num=_numeric_stats(before);after_num=_numeric_stats(after)
    deltas={k:round(after_num.get(k,0)-before_num.get(k,0),5) for k in sorted(set(before_num)|set(after_num))}
    changes=_change_rows(old,best,rules)
    current_sets=_set_details(c.state);desired_sets=_set_details({**c.state,"equipment":best})
    # Token binds all authoritative costs and item/link/protection facts at
    # preview time; a new request always recomputes under the shared lock.
    selected_ids={x[1] for x in best_refs.values()}|{v.get("id") for v in old.values()}
    signature={row.id:{k:row.data.get(k) for k in ("locked","favorite","equipped_to","equipped_slot","workshop_revision","augment_revision")} for row in all_gear if row.id in selected_ids}
    identity={"character":c.id,"rank":c.rank,"level":c.level,"old":old,"best":best,"counts":{slot:counts[key] for slot,key in best_refs.items()},
              "options":b.model_dump(exclude={"preview_token","confirm"}),"before":before_num,"after":after_num,"protection":protected,"links":signature,
              "sets_before":current_sets,"sets_after":desired_sets}
    token=hashlib.sha256(json.dumps(identity,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    response={"character":c.id,"before_power":before["power"],"after_power":after["power"],"before_score":round(exact(before),6),"after_score":round(best_score,6),
              "strategy":b.strategy,"stat_catalog":catalog,"effective_weights":weights,"before_stats":before_num,"after_stats":after_num,"delta":deltas,
              "changes":changes,"protected":protected,"sets_before":current_sets,"sets_after":desired_sets,
              "occupancy":loadout_occupancy(best),"preview_token":token,"can_apply":bool(changes)}
    return response,best,best_refs,rows_by_id

@router.post("/auto-equip")
def auto_equip(b:AutoEquip,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own,display
    from .inventory import owned
    with gear_lock:
        c=own(db,b.character,a.id);db.refresh(c)
        if c.enemy or c.archived or c.deleted:raise HTTPException(409,"Choose an active recruit")
        response,desired,refs,rows_by_id=_auto_plan(db,a,c,b)
        if not b.confirm:return response
        if b.preview_token!=response["preview_token"]:raise HTTPException(409,"Auto-equip preview changed; refresh it")
        if not response["can_apply"]:return {**response,"character_data":display(c)}
        old=c.state.get("equipment",{})
        unchanged={k for k,v in old.items() if desired.get(k,{}).get("id")==v.get("id")}
        try:
            # Release only changed anchors. In particular protected items
            # never undergo a transient unequip, not even inside the transaction.
            for slot,item in old.items():
                if slot not in unchanged:release_snapshot(db,a.id,c.id,item)
            db.flush()
            bag=owned(db,a)
            for slot,key in refs.items():
                if slot in unchanged:continue
                kind,id_=key
                if kind=="gear":
                    row=rows_by_id.get(id_)
                    if not row or row.data.get("equipped_to") not in (None,c.id) or row.data.get("locked") or b.protect_favorites and row.data.get("favorite"):
                        raise HTTPException(409,"Equipment changed; refresh preview")
                    row.data={**row.data,"equipped_to":c.id,"equipped_slot":slot}
                else:
                    row=bag.get(id_)
                    if not row or row.data["count"]<1:raise HTTPException(409,"Inventory changed; refresh preview")
                    row.data={**row.data,"count":row.data["count"]-1}
            state=copy.deepcopy(c.state);freeze(state);state["equipment"]=desired;c.state=state;db.commit()
        except BaseException:
            db.rollback();raise
        return {**response,"character_data":display(c)}
