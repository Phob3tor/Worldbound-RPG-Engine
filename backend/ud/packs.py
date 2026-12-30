"""Non-executable, validated profile content overrides."""
import json,math
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Account,Login,Session,get_db,now
from .auth import account,digest,COOKIE
from .progression import require_sandbox,is_progression
from .content import _disk_read,pack_context,ATTRS,DAMAGE
from .module_registry import DEFAULT_MODULE
router=APIRouter(prefix="/api/packs")
TYPES={"abilities","classes","status_effects","rarity","appearance","equipment","names","balancing","campaign"}
OPS={"damage","status","heal","shield","cleanse","dispel","revive","ap","drain_ap","passive_mod","passive_type","counter","survive","round_heal","opening_shield","kill_ap","team_attack","passive_reflect"}
TARGETS={"self","ally","all_allies","random_allies","enemy","all_enemies","random_enemies"}
MODS={"hp","attack","defense","initiative","accuracy","evasion","crit","crit_damage","status_accuracy","status_resistance","resistance","damage_taken","healing","ap"}
def active_pack(db,owner):
    e=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind=="content_pack",Entry.data["active"].as_boolean()==True))
    return e.data["content"] if e else {}
def request_scope(req):
    t=req.cookies.get(COOKIE)
    if not t:return DEFAULT_MODULE,{}
    with Session() as db:
        login=db.get(Login,digest(t))
        if not login or login.expires<now():return DEFAULT_MODULE,{}
        a=db.get(Account,login.owner)
        if not a:return DEFAULT_MODULE,{}
        return a.module_id,{} if is_progression(a) else active_pack(db,login.owner)
def get_request_pack(req):
    return request_scope(req)[1]
def num(x,lo,hi):
    if not isinstance(x,(int,float)) or not math.isfinite(x) or not lo<=x<=hi:raise ValueError(f"Expected number {lo}–{hi}")
def require(test,description):
    if not test:raise ValueError(description)
def string(x,max_=160):
    require(isinstance(x,str) and 0<len(x)<=max_,"Invalid text")
def keyed(arr):
    require(isinstance(arr,list) and 0<len(arr)<=2000,"Expected list (up to 2000)")
    ids=set()
    for x in arr:
        require(isinstance(x,dict),"Expected definition object");string(x["id"],80);string(x["name"])
        require(x["id"] not in ids,"Duplicate content ID");ids.add(x["id"])
    return ids
def validate(content):
    require(isinstance(content,dict) and set(content)<=TYPES and len(json.dumps(content,allow_nan=False))<=4_000_000,"Unsupported or oversized content pack")
    from .content import active_module_id
    from .module_registry import get_module,validate_content
    rec=get_module(active_module_id())
    require(rec and rec["valid"],"Module is not available")
    # Use the same authoritative validator as installed modules. That keeps
    # summon effects, parallel resources and equipment constraints consistent.
    from copy import deepcopy
    merged=deepcopy(rec["data"]);merged.update(content)
    for k in ("classes","abilities","status_effects"):
        require({x["id"] for x in _disk_read(k)}<={x["id"] for x in merged[k]},"Core IDs cannot be removed")
    require({x["rank"] for x in merged["rarity"]}=={x["rank"] for x in _disk_read("rarity")} and len(merged["rarity"])==len(_disk_read("rarity")),"Pack must preserve module rank IDs")
    require(set(_disk_read("appearance"))<=set(merged["appearance"]),"Missing appearance lists")
    validate_content(merged)
    return True
class Pack(BaseModel):
    name:str=Field(min_length=1,max_length=150);content:dict
@router.get("")
def packs(db=Depends(get_db),a:Account=Depends(account)):
    return [{"id":x.id,"name":x.name,**x.data} for x in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="content_pack"))]
@router.get("/defaults")
def defaults(a:Account=Depends(account)):return {k:_disk_read(k) for k in sorted(TYPES)}
@router.post("/validate")
def validate_pack(p:Pack,a:Account=Depends(account)):
    try:validate(p.content);return {"valid":True}
    except Exception as e:raise HTTPException(422,f"Content invalid: {e}")
@router.post("")
def create(p:Pack,db=Depends(get_db),a:Account=Depends(account)):
    try:validate(p.content)
    except Exception as e:raise HTTPException(422,f"Content invalid: {e}")
    e=Entry(owner=a.id,kind="content_pack",name=p.name,data={"version":1,"active":False,"content":p.content});db.add(e);db.commit();return {"id":e.id}
@router.post("/{id}/activate")
def activate(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_sandbox(a)
    found=False
    for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="content_pack")):
        if e.id==id:
            try:validate(e.data["content"])
            except Exception as ex:raise HTTPException(422,str(ex))
            found=True
        e.data={**e.data,"active":e.id==id}
    if not found and id!="default":raise HTTPException(404,"Pack not found")
    db.commit();return {"ok":True}
@router.delete("/{id}")
def remove(id:str,db=Depends(get_db),a:Account=Depends(account)):
    e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!="content_pack":raise HTTPException(404,"Pack not found")
    if e.data.get("active"):raise HTTPException(409,"Deactivate first")
    db.delete(e);db.commit();return {"ok":True}
