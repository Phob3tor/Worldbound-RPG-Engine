from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from .db import Entry,Account,Character,get_db
from .auth import account
from .compatibility import freeze
from .content import read
from .roster import own,display
from .gear import release_snapshot
from .gear_rules import gear_lock,SLOTS,slot_catalog,compatible_gear,requirement_view,layout_view,category_catalog,legacy_snapshot,resolve_anchor,loadout_occupancy,conflicting_anchors,valid_loadout
import copy
router=APIRouter(prefix="/api/inventory")
def items():return {x["id"]:x for x in read("equipment")}
def owned(db,a):return {x.data["item"]:x for x in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="item"))}
@router.get("")
def inv(db=Depends(get_db),a:Account=Depends(account)):
    return {"catalog":[{**x,**layout_view(x),**requirement_view(x)} for x in items().values()],"owned":{k:x.data["count"] for k,x in owned(db,a).items()},"training":a.training,"slots":slot_catalog(),"categories":category_catalog()}
class Purchase(BaseModel):
    item:str
@router.post("/buy")
def buy(b:Purchase,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        db.refresh(a)
        item=items().get(b.item)
        if not item:raise HTTPException(404,"Unknown item")
        if a.training<item["cost"]:raise HTTPException(409,"Insufficient training points")
        a.training-=item["cost"];row=owned(db,a).get(b.item)
        if not row:db.add(Entry(owner=a.id,kind="item",name=item["name"],data={"item":b.item,"count":1}))
        else:row.data={**row.data,"count":row.data["count"]+1}
        db.commit();return inv(db,a)
class Equip(BaseModel):
    character:str
    item:str|None=None
    slot:str|None=None
@router.post("/equip")
def equip(b:Equip,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        c=own(db,b.character,a.id);db.refresh(c)
        s=copy.deepcopy(c.state);freeze(s);eq=s.setdefault("equipment",{});bag=owned(db,a);item=items().get(b.item) if b.item else None
        if b.item and not item:raise HTTPException(404,"Unknown legacy item")
        if item:
            if c.enemy or c.archived or c.deleted:raise HTTPException(409,"Choose an active recruit")
            if c.rank<item["rank"] or b.item not in bag or bag[b.item].data["count"]<1:raise HTTPException(409,"Rank or item requirement")
            try:slot=resolve_anchor(item,s,b.slot)
            except ValueError as exc:raise HTTPException(409,str(exc))
            if slot=="mask":
                from .carnival_curiosities import assert_normal_mask_available
                assert_normal_mask_available(db,a,c.id,slot)
            # Refund every anchor occupying the new item's slots before adding
            # one snapshot, e.g. a two-handed bow replaces both main and off hand.
            for anchor in conflicting_anchors(eq,item,slot):release_snapshot(db,a.id,c.id,eq.pop(anchor))
            db.flush()
            row=owned(db,a)[b.item];row.data={**row.data,"count":row.data["count"]-1}
            eq[slot]=legacy_snapshot(item,slot)
        else:
            if b.slot not in SLOTS:raise HTTPException(422,"Invalid slot")
            anchor=loadout_occupancy(eq).get(b.slot,b.slot)
            release_snapshot(db,a.id,c.id,eq.pop(anchor,None))
        if not valid_loadout(eq):raise HTTPException(409,"Conflicting equipment slots")
        c.state=s;db.commit();return display(c)
