"""Transactional socket and enchantment mutations for unique item instances."""
import copy
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from .auth import account
from .db import Account,Character,get_db
from .gear_rules import gear_lock,equipped_anchor,equipment_snapshot,effective_bonuses,validate_gear
from .augmentation_rules import (config,socket_layout,socket_types,components,enchantments,component_matches,enchant_matches,
                                 socket_view,enchant_view,wearer_matches)
from .crafting import _cost,cost_add,charge,refund,balance,affordable
from .progression import is_progression

router=APIRouter(prefix="/api/gear")

def _row(db,a,id_):
    from .gear import gear_row
    if not config():raise HTTPException(404,"Equipment augmentation is disabled for this module")
    return gear_row(db,id_,a.id)

def _owner_link(db,a,row):
    item=row.data;id_=item.get("equipped_to")
    if not id_:return None
    c=db.get(Character,id_)
    anchor=equipped_anchor(item)
    if not c or c.owner!=a.id or c.state.get("equipment",{}).get(anchor,{}).get("id")!=row.id:raise HTTPException(409,"Equipment link changed; re-equip the item first")
    return c

def _cost_for(a,cost):
    return cost if is_progression(a) else _cost({})

def _socket_plan(item,index,next_id,a,state=None):
    cfg=config();layout=socket_layout(item,cfg)
    if type(index) is not int or not 0<=index<len(layout):raise ValueError("Invalid socket index")
    key=str(index);old=item.get("sockets",{}).get(key)
    if old==next_id:return copy.deepcopy(item),_cost({}),_cost({})
    rule=cfg["socket_types"][layout[index]]
    cost=_cost({});returned=_cost({})
    if old:
        if not rule.get("removable",True):raise ValueError("This socket component cannot be removed")
        cost=cost_add(cost,_cost(rule.get("remove_cost",{})))
        if rule.get("return_component",False):
            previous=cfg["components"].get(old)
            if previous:returned["materials"][previous["material_id"]]=1
    if next_id is not None:
        if not component_matches(item,index,next_id,cfg):raise ValueError("Incompatible socket component")
        d=cfg["components"][next_id]
        if state is not None and not wearer_matches(d,state):raise ValueError("Socket component has incompatible wearer requirements")
        cost=cost_add(cost,_cost(rule.get("install_cost",{})),_cost({"materials":{d["material_id"]:1}}))
    result=copy.deepcopy(item);s=result.setdefault("sockets",{})
    if next_id is None:s.pop(key,None)
    else:s[key]=next_id
    return result,_cost_for(a,cost),returned if is_progression(a) else _cost({})

def _enchant_plan(item,id_,remove,replace,replace_id,a,state=None):
    cfg=config();defs=cfg["enchantments"];d=defs.get(id_)
    if not d:raise ValueError("Unknown enchantment")
    result=copy.deepcopy(item);levels=result.setdefault("enchantments",{});paid=result.setdefault("enchant_paid",{});cost=_cost({});returned=_cost({})
    def remove_one(old):
        nonlocal cost,returned
        definition=defs.get(old)
        if not definition or not definition.get("removable",True):raise ValueError("This enchantment cannot be removed")
        cost=cost_add(cost,_cost(definition.get("remove_cost",{})))
        # Refund only actual previously charged resources, not values generated
        # by a model or a changed item description.
        previous=paid.pop(old,{})
        fraction=definition.get("remove_refund",0)
        import math
        if fraction:
            returned=cost_add(returned,{"training":math.floor(previous.get("training",0)*fraction),"promotion":math.floor(previous.get("promotion",0)*fraction),
                                        "materials":{k:math.floor(v*fraction) for k,v in previous.get("materials",{}).items()}})
        levels.pop(old,None)
    if remove:
        if id_ not in levels:raise ValueError("Enchantment not installed")
        remove_one(id_)
    else:
        if not enchant_matches(item,id_,cfg):raise ValueError("Incompatible enchantment")
        if state is not None and not wearer_matches(d,state):raise ValueError("Enchantment has incompatible wearer requirements")
        current=levels.get(id_,0)
        if current>=d["max_level"]:raise ValueError("Maximum enchantment level reached")
        if not current and len(levels)>=cfg.get("enchant_limit",1):
            if not replace:raise ValueError("Enchantments are full; confirm replacement")
            target=replace_id or (next(iter(levels)) if len(levels)==1 else None)
            if target not in levels:raise ValueError("Choose the enchantment to replace")
            remove_one(target)
        next_level=current+1
        application=_cost(d["cost"],next_level)
        cost=cost_add(cost,application)
        levels[id_]=next_level
        paid[id_]=cost_add(paid.get(id_,{}),_cost_for(a,application))
    return result,_cost_for(a,cost),returned if is_progression(a) else _cost({})

def _summary(db,a,row):
    from .gear import gear_view
    item=row.data;owner=_owner_link(db,a,row);state=owner.state if owner else None
    names={owner.id:owner.name} if owner else {};cfg=config();wallet=balance(db,a)
    base=effective_bonuses(item,state);slots=[]
    for slot in socket_view(item):
        i=slot["index"];current=slot.get("component")
        candidates=[]
        for id_,d in cfg.get("components",{}).items():
            if d["type"]!=slot["type"]:continue
            try:
                trial,cost,returned=_socket_plan(item,i,id_,a,state)
                eligible=True;reason=None
            except ValueError as exc:
                trial=item;cost=_cost({});returned=_cost({});eligible=False;reason=str(exc)
            candidates.append({**d,"compatible":eligible,"affordable":eligible and affordable(wallet,cost),"cost":cost,"returned":returned,
                               "preview_bonuses":effective_bonuses(trial,state),"reason":reason,"owned":wallet["materials"].get(d["material_id"],0)})
        remove_plan=None
        if current:
            try:
                trial,cost,returned=_socket_plan(item,i,None,a,state)
                remove_plan={"allowed":True,"affordable":affordable(wallet,cost),"cost":cost,"returned":returned,"preview_bonuses":effective_bonuses(trial,state)}
            except ValueError as exc:remove_plan={"allowed":False,"reason":str(exc)}
        slots.append({**slot,"candidates":candidates,"remove":remove_plan})
    ench=[]
    for id_,definition in cfg.get("enchantments",{}).items():
        level=item.get("enchantments",{}).get(id_,0)
        try:
            trial,cost,returned=_enchant_plan(item,id_,False,False,None,a,state)
            compatible=True;reason=None
        except ValueError as exc:
            trial=item;cost=_cost({});returned=_cost({});compatible=False;reason=str(exc)
        replacement=None
        if not level and len(item.get("enchantments",{}))==cfg.get("enchant_limit",1) and len(item.get("enchantments",{}))==1:
            try:
                trial2,cost2,returned2=_enchant_plan(item,id_,False,True,None,a,state)
                replacement={"cost":cost2,"returned":returned2,"affordable":affordable(wallet,cost2),"preview_bonuses":effective_bonuses(trial2,state)}
            except ValueError:pass
        removal=None
        if level:
            try:
                trial2,cost2,returned2=_enchant_plan(item,id_,True,False,None,a,state)
                removal={"allowed":True,"cost":cost2,"affordable":affordable(wallet,cost2),"returned":returned2,"preview_bonuses":effective_bonuses(trial2,state)}
            except ValueError as exc:removal={"allowed":False,"reason":str(exc)}
        ench.append({**definition,"current_level":level,"compatible":compatible or replacement is not None,
                     "can_apply":compatible,"affordable":compatible and affordable(wallet,cost),"next_cost":cost,"returned":returned,
                     "preview_bonuses":effective_bonuses(trial,state),"reason":reason,"replacement":replacement,"remove":removal})
    return {"item":gear_view(row,names),"sockets":slots,"components":list(cfg.get("components",{}).values()),
            "enchantments":ench,"balance":wallet,"effective_bonuses":base,"revision":item.get("augment_revision",0),
            "enchant_limit":cfg.get("enchant_limit",1),"socket_slots":slots}

@router.get("/{id}/augmentation")
def view(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:return _summary(db,a,_row(db,a,id))

class SocketChange(BaseModel):
    index:int=Field(ge=0,le=7,strict=True)
    component:str|None=None
    confirm:bool=False
    revision:int=Field(ge=0,le=1_000_000_000,strict=True)

class EnchantChange(BaseModel):
    enchantment:str
    remove:bool=False
    replace:bool=False
    replace_id:str|None=None
    confirm:bool=False
    revision:int=Field(ge=0,le=1_000_000_000,strict=True)

def _save(db,a,row,result,cost,returned,owner):
    result["augment_revision"]=row.data.get("augment_revision",0)+1
    try:validate_gear(result,row.id)
    except ValueError as exc:raise HTTPException(422,str(exc))
    charge(db,a,cost);refund(db,a,returned)
    row.data=result
    if owner:
        state=copy.deepcopy(owner.state)
        anchor=equipped_anchor(result);state["equipment"][anchor]=equipment_snapshot(result,anchor);owner.state=state
    db.commit()
    return _summary(db,a,row)

def _change_preview(db,a,row,result,cost,returned,owner):
    state=owner.state if owner else None
    wallet=balance(db,a)
    out={"revision":row.data.get("augment_revision",0),"compatible":True,
         "affordable":affordable(wallet,cost),"can_apply":affordable(wallet,cost),"cost":cost,"returned":returned,
         "before_bonuses":effective_bonuses(row.data,state),"after_bonuses":effective_bonuses(result,state)}
    if owner:
        from .rpg import stats
        before=stats(state)
        trial=copy.deepcopy(state);anchor=equipped_anchor(result);trial["equipment"][anchor]=equipment_snapshot(result,anchor)
        after=stats(trial)
        out["character_after"]=after
        out["stat_delta"]={k:round(after.get(k,0)-before.get(k,0),5) for k in set(before)|set(after) if k!="primary" and isinstance(after.get(k,0),(int,float)) and isinstance(before.get(k,0),(int,float))}
    return out


@router.post("/{id}/socket")
def socket(id:str,b:SocketChange,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=_row(db,a,id);db.refresh(row);db.refresh(a)
        if row.data.get("locked"):raise HTTPException(409,"Item is locked")
        if b.revision!=row.data.get("augment_revision",0):raise HTTPException(409,"Augmentation preview changed")
        owner=_owner_link(db,a,row)
        try:result,cost,returned=_socket_plan(row.data,b.index,b.component,a,owner.state if owner else None)
        except ValueError as exc:raise HTTPException(409,str(exc))
        if not b.confirm:return _change_preview(db,a,row,result,cost,returned,owner)
        if result==row.data:return _summary(db,a,row)
        return _save(db,a,row,result,cost,returned,owner)

@router.post("/{id}/enchant")
def enchant(id:str,b:EnchantChange,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=_row(db,a,id);db.refresh(row);db.refresh(a)
        if row.data.get("locked"):raise HTTPException(409,"Item is locked")
        if b.revision!=row.data.get("augment_revision",0):raise HTTPException(409,"Augmentation preview changed")
        owner=_owner_link(db,a,row)
        try:result,cost,returned=_enchant_plan(row.data,b.enchantment,b.remove,b.replace,b.replace_id,a,owner.state if owner else None)
        except ValueError as exc:raise HTTPException(409,str(exc))
        if not b.confirm:return _change_preview(db,a,row,result,cost,returned,owner)
        return _save(db,a,row,result,cost,returned,owner)
