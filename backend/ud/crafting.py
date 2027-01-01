"""Transactional, owner-local crafting. Paid jobs live in existing indexed
Entry rows, so pending jobs survive restarts without a background timer or a
new database table. Collect/cancel are atomic and idempotent by stored status.
"""
from collections import Counter
import copy
import hashlib
import json
import random
import secrets
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Entry,get_db,now,uid
from .gear_rules import gear_lock,material_definitions,roll_gear,MATERIAL_CAP
from .augmentation_rules import config,wearer_matches
from .progression import is_progression,CAP

router=APIRouter(prefix="/api/crafting")
JOB_KIND="craft_job"
PROFILE_KIND="craft_profile"
MAX_BATCH=20
MAX_QUEUE=8
MAX_HISTORY=200

def _digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def _cost(value,scale=1):
    return {"training":int(value.get("training",0))*scale,"promotion":int(value.get("promotion",0))*scale,
            "materials":{k:int(v)*scale for k,v in value.get("materials",{}).items() if v}}

def cost_add(*parts):
    result={"training":0,"promotion":0,"materials":{}}
    for part in parts:
        result["training"]+=part.get("training",0);result["promotion"]+=part.get("promotion",0)
        for k,v in part.get("materials",{}).items():result["materials"][k]=result["materials"].get(k,0)+v
    return result

def balance(db,a):
    from .gear import materials_balance
    return {"training":a.training,"promotion":a.points,"materials":materials_balance(db,a.id)}

def missing_cost(balance_,cost):
    return {"training":max(0,cost["training"]-balance_["training"]),
            "promotion":max(0,cost["promotion"]-balance_["promotion"]),
            "materials":{k:v-balance_["materials"].get(k,0) for k,v in cost["materials"].items() if v>balance_["materials"].get(k,0)}}

def affordable(balance_,cost):
    missing=missing_cost(balance_,cost)
    return not (missing["training"] or missing["promotion"] or missing["materials"])

def charge(db,a,cost):
    from .gear import _change_materials
    if not affordable(balance(db,a),cost):raise HTTPException(409,"Insufficient crafting resources")
    a.training-=cost["training"];a.points-=cost["promotion"]
    _change_materials(db,a,{k:-v for k,v in cost["materials"].items()})

def refund(db,a,cost):
    from .gear import _change_materials
    a.training=min(CAP,a.training+cost["training"]);a.points=min(CAP,a.points+cost["promotion"])
    _change_materials(db,a,cost["materials"])

def _profile(db,a):
    row=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==PROFILE_KIND))
    return row, list(row.data.get("favorites",[])) if row else []

def validate_profile(data):
    valid=config().get("recipes",{})
    if not isinstance(data,dict) or set(data)!={"favorites"} or not isinstance(data["favorites"],list) or len(data["favorites"])>1000 or any(not isinstance(x,str) or x not in valid for x in data["favorites"]):raise ValueError("Invalid craft favorites")
    return {"favorites":sorted(set(data["favorites"]))}

def _job(db,a,id_):
    row=db.get(Entry,id_)
    if not row or row.owner!=a.id or row.kind!=JOB_KIND:raise HTTPException(404,"Unknown crafting order")
    return row

def _job_view(row):
    d=dict(row.data)
    recipe=config().get("recipes",{}).get(d["recipe_id"])
    if d["status"]=="queued" and d["due_at"]<=now():d["status"]="ready"
    d["recipe_name"]=recipe["name"] if recipe else d.get("recipe_name",d["recipe_id"])
    d["recipe_changed"]=not recipe or _digest(recipe)!=d["recipe_hash"]
    return {"id":row.id,**d}

def _active_jobs(db,a):
    return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==JOB_KIND,Entry.data["status"].as_string()=="queued")))

def _recipe(db,a,id_):
    cfg=config()
    if not cfg:raise HTTPException(404,"Crafting is disabled for this module")
    d=cfg.get("recipes",{}).get(id_)
    if not d:raise HTTPException(404,"Unknown crafting recipe")
    return d

def _criteria(db,a,recipe,character=None):
    """Check optional unlock and chosen artisan on server, not from biography."""
    blockers=[];unlocks=recipe.get("unlocks",{});requires=recipe.get("requirements",{})
    possible=list(db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False,Character.archived==False)))
    if character:
        possible=[x for x in possible if x.id==character]
        if not possible:blockers.append("Choose an owned active recruit")
    # Optional specialist requirements and level/rank thresholds apply to one
    # actual eligible character. Empty restrictions do not require a roster.
    if requires or unlocks.get("min_rank") or unlocks.get("min_level"):
        eligible=any(c.rank>=unlocks.get("min_rank",1) and c.level>=unlocks.get("min_level",1) and wearer_matches(recipe,c.state) for c in possible)
        if not eligible:blockers.append("Required artisan class, race, rank or level not available")
    if unlocks.get("campaign"):
        progress=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind=="progress"))
        completed=set(progress.data.get("completed",[])) if progress else set()
        if not set(unlocks["campaign"])<=completed:blockers.append("Required campaign missions not completed")
    # Sandbox can try resources without a grind; restrictions still apply to
    # specific selected artisans when explicitly requested.
    if not is_progression(a) and not character:blockers=[]
    return blockers

class CraftRequest(BaseModel):
    recipe:str=Field(min_length=1,max_length=100)
    batch:int=Field(default=1,ge=1,le=MAX_BATCH)
    character:str|None=None

class CraftStart(CraftRequest):
    preview_token:str=Field(min_length=64,max_length=64)

def _preview(db,a,b):
    recipe=_recipe(db,a,b.recipe)
    cost=_cost(recipe["cost"],b.batch) if is_progression(a) else _cost({})
    balances=balance(db,a);missing=missing_cost(balances,cost)
    blockers=_criteria(db,a,recipe,b.character)
    if len(_active_jobs(db,a))>=config().get("max_queue",MAX_QUEUE):blockers.append("Crafting queue is full")
    can=not blockers and not missing["training"] and not missing["promotion"] and not missing["materials"]
    from .settlement import effect,duration_with_discount
    settlement_discount=effect(db,a,"craft_duration")
    base_duration=int(recipe.get("duration",0))*b.batch
    duration=duration_with_discount(base_duration,settlement_discount) if settlement_discount else base_duration
    result={**recipe["result"],"amount":recipe["result"].get("amount",1)*b.batch}
    token=_digest({"recipe":recipe,"batch":b.batch,"character":b.character,"balance":balances,"blockers":blockers,"cost":cost,**({"settlement_discount":settlement_discount} if settlement_discount else {})})
    return {"recipe":recipe,"cost":cost,"missing":missing,"blockers":blockers,"can_craft":can,"duration":duration,"result":result,"preview_token":token,**({"settlement_discount":settlement_discount} if settlement_discount else {})}

@router.get("")
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    cfg=config();_,favorites=_profile(db,a)
    if not cfg:return {"enabled":False,"recipes":[],"jobs":[],"stations":[],"categories":[],"favorites":[]}
    rows=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==JOB_KIND).order_by(Entry.created.desc()).limit(MAX_HISTORY)))
    return {"enabled":True,"stations":list(cfg["stations"].values()),"categories":list(cfg["categories"].values()),
            "recipes":[{**x,"favorite":x["id"] in favorites} for x in cfg["recipes"].values()],
            "jobs":[_job_view(x) for x in rows],"balances":balance(db,a),"material_definitions":material_definitions(),
            "components":list(cfg.get("components",{}).values()),"socket_types":list(cfg.get("socket_types",{}).values()),
            "enchantments":list(cfg.get("enchantments",{}).values()),"favorites":favorites,
            "max_batch":MAX_BATCH,"max_queue":cfg.get("max_queue",MAX_QUEUE)}

@router.post("/preview")
def preview(b:CraftRequest,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:return _preview(db,a,b)

@router.post("/start")
def start(b:CraftStart,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        db.refresh(a);p=_preview(db,a,b)
        if p["preview_token"]!=b.preview_token:raise HTTPException(409,"Crafting preview changed; refresh it")
        if not p["can_craft"]:raise HTTPException(409,"Crafting requirements not met")
        charge(db,a,p["cost"])
        t=now();d={"recipe_id":b.recipe,"recipe_name":p["recipe"]["name"],"recipe_hash":_digest(p["recipe"]),
           "batch":b.batch,"character":b.character,"status":"queued","seed":secrets.randbelow(2**31),
           "created_at":t,"due_at":t+p["duration"],**({"settlement_discount":p["settlement_discount"]} if p.get("settlement_discount") else {}),"cost":p["cost"],"sandbox":not is_progression(a),"result":None}
        row=Entry(owner=a.id,kind=JOB_KIND,name=p["recipe"]["name"],data=d);db.add(row);db.commit()
        return _job_view(row)

def _result_add(db,a,recipe,job):
    from .gear import _change_materials
    from .inventory import items,owned
    output=recipe["result"];quantity=output.get("amount",1)*job["batch"];kind=output["kind"]
    result={"gear":[],"materials":{},"catalog":{}}
    if kind=="material":
        id_=output["material_id"]
        actual=_change_materials(db,a,{id_:quantity})
        result["materials"]={id_:actual[id_]}
    elif kind=="catalog":
        id_=output["item_id"];item=items()[id_];row=owned(db,a).get(id_)
        if row:row.data={**row.data,"count":row.data["count"]+quantity}
        else:db.add(Entry(owner=a.id,kind="item",name=item["name"],data={"item":id_,"count":quantity}))
        result["catalog"]={id_:quantity}
    elif kind=="gear":
        rng=random.Random(job["seed"])
        ranks=[int(x) for x in output["rarity_weights"]]
        weights=[output["rarity_weights"][str(x)] for x in ranks]
        from .gear_rules import category_definitions,max_rank
        from .content import read
        rules=read("gear_rules");categories=category_definitions(rules)
        definitions={f"{slot}:{b['id']}":categories.get(b.get("category",slot),{}) for slot,rows in rules["bases"].items() for b in rows}
        candidates=output["base_ids"]
        for n in range(quantity):
            rarity=rng.choices(ranks,weights)[0]
            choices=[x for x in candidates if rarity in definitions[x].get("rarities",range(1,max_rank(rules)+1)) and (not output.get("set_id") or output["set_id"] in definitions[x].get("sets",rules["sets"]))]
            base_id=rng.choice(choices);seed=rng.randrange(2**31)
            item=roll_gear(seed,level=output.get("level",1),force_base=base_id,force_rarity=rarity,boss_set=output.get("set_id"),allow_set=False)
            id_=uid()
            item.update(id=id_,source={"mode":"crafting","recipe_id":recipe["id"]},craft_source={"recipe":recipe["id"],"sandbox":job["sandbox"]})
            db.add(Entry(id=id_,owner=a.id,kind="gear",name=item["name"],data=item));result["gear"].append(id_)
            from .frontier_systems import record_relic
            record_relic(a,item)
    else:raise HTTPException(422,"Unsupported crafting output")
    return result

@router.post("/{id}/collect")
def collect(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=_job(db,a,id);db.refresh(row);db.refresh(a);d=copy.deepcopy(row.data)
        if d["status"]=="complete":return _job_view(row)
        if d["status"]!="queued":raise HTTPException(409,"Crafting order was cancelled")
        if d["due_at"]>now():raise HTTPException(409,"Crafting order is not ready")
        recipe=config().get("recipes",{}).get(d["recipe_id"])
        if not recipe or _digest(recipe)!=d["recipe_hash"]:raise HTTPException(409,"Recipe changed; cancel this order for a refund")
        result=_result_add(db,a,recipe,d)
        row.data={**d,"status":"complete","result":result,"closed_at":now()};db.commit()
        return _job_view(row)

@router.post("/{id}/cancel")
def cancel(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        row=_job(db,a,id);db.refresh(row);db.refresh(a);d=copy.deepcopy(row.data)
        if d["status"]=="cancelled":return _job_view(row)
        if d["status"]!="queued":raise HTTPException(409,"Crafting order was collected")
        recipe=config().get("recipes",{}).get(d["recipe_id"])
        changed=not recipe or _digest(recipe)!=d["recipe_hash"]
        if d["due_at"]<=now() and not changed:raise HTTPException(409,"Crafting order is ready; collect it instead")
        refund(db,a,d["cost"])
        row.data={**d,"status":"cancelled","closed_at":now()};db.commit()
        return _job_view(row)

class Favorite(BaseModel):
    recipe:str
    favorite:bool

@router.post("/favorite")
def favorite(b:Favorite,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        _recipe(db,a,b.recipe);row,ids=_profile(db,a)
        values=set(ids)
        if b.favorite:values.add(b.recipe)
        else:values.discard(b.recipe)
        data={"favorites":sorted(values)}
        if row:row.data=data
        else:db.add(Entry(owner=a.id,kind=PROFILE_KIND,name="Crafting favorites",data=data))
        db.commit()
        return data

def validate_job(data):
    """Portable profile canonical validation for already charged jobs."""
    if not isinstance(data,dict):raise ValueError("Invalid crafting order")
    d=copy.deepcopy(data);cfg=config();recipe=cfg.get("recipes",{}).get(d.get("recipe_id"))
    if not recipe or d.get("recipe_hash")!=_digest(recipe):raise ValueError("Crafting recipe changed or missing")
    if d.get("status") not in ("queued","complete","cancelled") or type(d.get("batch")) is not int or not 1<=d["batch"]<=MAX_BATCH or type(d.get("sandbox")) is not bool:raise ValueError("Invalid crafting status")
    seed=d.get("seed")
    if type(seed) is not int or not 0<=seed<2**31:raise ValueError("Invalid crafting seed")
    if d.get("character") is not None and not isinstance(d["character"],str):raise ValueError("Invalid crafting artisan")
    import math
    for k in ("created_at","due_at"):
        if type(d.get(k)) not in (int,float) or not math.isfinite(d[k]) or d[k]<0:raise ValueError("Invalid crafting time")
    from .settlement import validate_discount,duration_with_discount
    discount=validate_discount("craft_duration",d.get("settlement_discount",0))
    base_duration=recipe.get("duration",0)*d["batch"]
    duration=duration_with_discount(base_duration,discount) if discount else base_duration
    if abs(d["due_at"]-d["created_at"]-duration)>.001:raise ValueError("Invalid crafting duration")
    canonical=_cost(recipe["cost"],d["batch"]) if not d["sandbox"] else _cost({})
    if d.get("cost")!=canonical:raise ValueError("Invalid reserved crafting cost")
    result=d.get("result")
    if d["status"]=="complete":
        if not isinstance(result,dict) or set(result)!={"gear","materials","catalog"}:raise ValueError("Invalid crafting results")
        kind=recipe["result"]["kind"];quantity=recipe["result"].get("amount",1)*d["batch"]
        if not isinstance(result["gear"],list) or len(set(result["gear"]))!=len(result["gear"]) or any(not isinstance(x,str) or len(x)>100 for x in result["gear"]):raise ValueError("Invalid crafted gear result")
        if kind=="gear":
            if len(result["gear"])!=quantity or result["materials"] or result["catalog"]:raise ValueError("Invalid crafted gear quantity")
        else:
            field="materials" if kind=="material" else "catalog";id_=recipe["result"]["material_id" if kind=="material" else "item_id"]
            value=result[field]
            if result["gear"] or result["catalog" if field=="materials" else "materials"] or not isinstance(value,dict) or set(value)!={id_} or type(value[id_]) is not int or not 0<=value[id_]<=quantity:raise ValueError("Invalid crafted output")
    elif result is not None:raise ValueError("Uncollected craft result")
    canonical_fields=("recipe_id","recipe_name","recipe_hash","batch","character","status","seed","created_at","due_at","settlement_discount","cost","sandbox","result","closed_at")
    d={k:d[k] for k in canonical_fields if k in d};d["recipe_name"]=recipe["name"]
    return d

def reward_battle_materials(db,a,row,s,rewards):
    """Actual rewarded victory only; caller settles once and holds economy lock.
    Stable roll derived from unique battle ID, not arbitrary client seed."""
    cfg=config()
    if not cfg or s.get("winner")!="A" or rewards.get("practice") or s.get("mode") not in cfg.get("combat_modes",["arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge"]):return {}
    rank=max([u.get("rank",1) for u in s.get("units",[]) if u.get("side")=="B" and not u.get("summon") and not u.get("summoned")],default=s.get("enemy_params",{}).get("rank",1))
    delta=Counter()
    mode=s.get("mode")
    if rewards.get("first_clear"):
        encounter=s.get("challenge",{}) if mode in ("daily_boss","weekly_challenge") else s.get("tower",{}) if mode=="tower" else s.get("bounty",{}) if mode=="bounty" else {}
        reward=encounter.get("reward",{})
        if isinstance(reward,dict):delta.update(reward.get("materials",{}))
    rows=[x for x in cfg.get("combat_materials",[]) if rank>=x.get("min_rank",1)]
    if rows:
        rule=max(rows,key=lambda x:x["min_rank"])
        rng=random.Random(int.from_bytes(hashlib.sha256(f"craft-materials:{a.id}:{row.id}".encode()).digest()[:8],"big"))
        for _ in range(rule.get("rolls",1)):
            chance=rule.get("chance",1)
            if s.get("custom_game_rules"):
                from .custom_combat_rules import optional_chance
                chance=optional_chance(s,"material_chance",round(chance*10000))/10000
            if rng.random()>=chance:continue
            material=rng.choices(list(rule["weights"]),list(rule["weights"].values()))[0]
            delta[material]+=rng.randint(*rule["amount"])
    if s.get("custom_game_rules"):
        from .custom_combat_rules import reward_scale
        delta=Counter({k:reward_scale(s,v,"material_amount") for k,v in delta.items() if v})
        delta=+delta
    if not delta:return {}
    from .gear import _change_materials
    return {k:v for k,v in _change_materials(db,a,delta).items() if v}
