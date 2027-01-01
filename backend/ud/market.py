"""Rotating in-game market. Offers are UTC-day seeded, prices and stock authoritative."""
import copy
import random
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .db import Entry,Account,get_db,uid,now
from .progression import is_progression,balances as token_balances,CAP
from .gear_rules import gear_lock,roll_gear,MATERIAL_CAP
from .gear import materials_balance,_change_materials
from .daily import day_key,valid_day,expiry,daily_seed
from .content import read,module_value

router=APIRouter(prefix="/api/market")
KIND="market_stock"
STOCK=module_value("market","stock")
TOKEN_PRICES=module_value("market","token_prices")

def seed_for(day,slot):
    return daily_seed("market",day,slot)

def validate_stock(data):
    if not isinstance(data,dict) or set(data)!={"day","purchases"} or not valid_day(data["day"]):raise ValueError("Invalid market stock")
    p=data["purchases"]
    if not isinstance(p,dict) or any(k not in STOCK or type(v) is not int or not 0<=v<=STOCK[k] for k,v in p.items()):
        raise ValueError("Invalid market purchases")
    return {"day":data["day"],"purchases":{k:v for k,v in p.items() if v}}

def merge_stock(old,new):
    a=validate_stock(old);b=validate_stock(new)
    if a["day"]!=b["day"]:raise ValueError("Market stock date mismatch")
    return {"day":a["day"],"purchases":{k:max(a["purchases"].get(k,0),b["purchases"].get(k,0)) for k in set(a["purchases"])|set(b["purchases"])}}

def stock_state(db,owner,day):
    rows=list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND,Entry.name==day)))
    merged={"day":day,"purchases":{}}
    for r in rows:merged=merge_stock(merged,r.data)
    return rows,merged

def _gear_offer(day,slot,rank_bounds,level_bounds,difficulty):
    r=random.Random(seed_for(day,slot))
    rank=r.randint(*rank_bounds);level=r.randint(*level_bounds)
    item=roll_gear(seed_for(day,slot+":item"),rank,level,difficulty)
    # All actual gear stats/rarity are fixed in the offer, not rolled again on purchase.
    price={"promotion":8*item["rarity"]+item["level"]//5,
           "training":10+8*item["rarity"]+item["level"]//3}
    return {"kind":"gear","name":item["name"],"description":"Rotating equipment offer.","item":item,"cost":price}

def _token_offer(token,amount):
    return {"kind":"token","name":token,"description":"Recruitment tokens purchased with earned resources.",
            "token":token,"amount":amount,"cost":TOKEN_PRICES[token].copy()}

def offers(day,progression):
    if not valid_day(day):raise ValueError("Invalid daily market date")
    config=read("market")
    raw={key:_gear_offer(day,key,*bounds) for key,bounds in config["gear_bounds"].items()}
    raw["supplies"]=copy.deepcopy(config["supplies"])
    if progression:
        for key,bundle in config["token_bundles"].items():
            candidates=bundle["tokens"]
            token=candidates[0] if len(candidates)==1 else random.Random(seed_for(day,key)).choices(candidates,bundle["weights"])[0]
            raw[key]=_token_offer(token,bundle["amount"])
    return [{"id":day+":"+slot,"slot":slot,"stock":STOCK[slot],**data} for slot,data in raw.items()]

def discounted_offer(a,o):
    from .frontier_systems import market_discount
    discount=market_discount(a)
    return {**o,"cost":{k:v-max(0,int(v*discount)) for k,v in o["cost"].items()}} if discount else o

def catalog(db,a,day=None):
    day=day or day_key()
    _,state=stock_state(db,a.id,day)
    wallet={"promotion":a.points,"training":a.training,"tokens":token_balances(a),"materials":materials_balance(db,a.id)}
    data=[]
    for o in offers(day,is_progression(a)):
        o=discounted_offer(a,o)
        remaining=STOCK[o["slot"]]-state["purchases"].get(o["slot"],0)
        affordable=all(wallet.get(k,0)>=v for k,v in o["cost"].items())
        if o["kind"]=="token":
            affordable=affordable and wallet["tokens"][o["token"]]+o["amount"]<=CAP
        elif o["kind"]=="materials":
            affordable=affordable and all(wallet["materials"][k]+v<=MATERIAL_CAP for k,v in o["materials"].items())
        data.append({**o,"remaining":remaining,"affordable":affordable and remaining>0})
    return {"day":day,"expires":expiry(day),"server_time":now(),"balances":wallet,"offers":data}

@router.get("")
def get_market(db=Depends(get_db),a:Account=Depends(account)):
    return catalog(db,a)

class Purchase(BaseModel):
    offer_id:str=Field(min_length=12,max_length=64)

@router.post("/buy")
def buy(b:Purchase,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        db.refresh(a)
        day=day_key()
        offer=next((x for x in offers(day,is_progression(a)) if x["id"]==b.offer_id),None)
        if not offer:raise HTTPException(409,"This market offer has expired or is unavailable; refresh.")
        rows,state=stock_state(db,a.id,day)
        slot=offer["slot"]
        if state["purchases"].get(slot,0)>=STOCK[slot]:raise HTTPException(409,"This market offer is sold out.")
        cost=discounted_offer(a,offer)["cost"]
        if a.points<cost["promotion"] or a.training<cost["training"]:
            raise HTTPException(409,"Not enough earned promotion or training points.")
        reward={}
        if offer["kind"]=="token":
            bal=token_balances(a);key=offer["token"];amount=offer["amount"]
            if not is_progression(a):raise HTTPException(409,"Recruitment tokens are not used in Sandbox.")
            if bal[key]+amount>CAP:raise HTTPException(409,"Recruitment token capacity reached.")
            bal[key]+=amount;a.recruit_tokens=bal;reward={"tokens":{key:amount}}
        elif offer["kind"]=="materials":
            existing=materials_balance(db,a.id)
            if any(existing[k]+v>MATERIAL_CAP for k,v in offer["materials"].items()):raise HTTPException(409,"Workshop material capacity reached.")
            reward={"materials":_change_materials(db,a,offer["materials"])}
        else:
            item=copy.deepcopy(offer["item"]);item_id=uid()
            item.update({"id":item_id,"source":{"mode":"market","market_day":day,"market_slot":slot,
                                                "rank":item["rank"],"level":item["level"]}})
            db.add(Entry(id=item_id,owner=a.id,kind="gear",name=item["name"],data=item))
            from .frontier_systems import record_relic
            record_relic(a,item)
            reward={"gear":item}
        a.points-=cost["promotion"];a.training-=cost["training"]
        state["purchases"][slot]=state["purchases"].get(slot,0)+1
        if rows:
            for row in rows:row.data=copy.deepcopy(state)
        else:db.add(Entry(owner=a.id,kind=KIND,name=day,data=state))
        db.commit()
        return {"purchased":offer["id"],"cost":cost,"reward":reward,"market":catalog(db,a,day)}
