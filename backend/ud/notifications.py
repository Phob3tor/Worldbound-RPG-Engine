"""Quiet, opt-in, owner-local notification inbox. No external delivery."""
from threading import RLock
import copy
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Job,Account,Character,get_db,now
from .auth import account

router=APIRouter(prefix="/api/notifications",tags=["notifications"])
KIND="notification_state"
CATEGORIES=("recruits","expeditions","rewards")
lock=RLock()
MAX_STATE=5000

def blank():return {"enabled":{k:False for k in CATEGORIES},"since":{k:0 for k in CATEGORIES},"read":[],"dismissed":[]}
def validate_state(d):
    if not isinstance(d,dict):raise ValueError("Invalid notification preferences")
    enabled=d.get("enabled",{});since=d.get("since",{})
    if not isinstance(enabled,dict) or not isinstance(since,dict):raise ValueError("Invalid notification settings")
    out=blank()
    for k in CATEGORIES:
        en=enabled.get(k,False);ts=since.get(k,0)
        if type(en) is not bool or type(ts) not in (int,float) or not 0<=ts<=now()+86400:raise ValueError("Invalid notification category")
        out["enabled"][k]=en;out["since"][k]=ts
    for k in ("read","dismissed"):
        ls=d.get(k,[])
        if not isinstance(ls,list) or len(ls)>MAX_STATE or any(not isinstance(v,str) or not 1<=len(v)<=240 for v in ls):raise ValueError("Invalid notification identifiers")
        out[k]=list(dict.fromkeys(ls))
    return out

def _get(db,owner):
    row=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==KIND))
    return row,validate_state(row.data) if row else blank()
def _save(db,owner,row,d):
    if row:row.data=d
    elif d!=blank():db.add(Entry(owner=owner,kind=KIND,name="Notification preferences",data=d))
def import_state(db,owner,d,ids):
    row,local=_get(db,owner)
    d=copy.deepcopy(d)
    for k in ("read","dismissed"):
        out=[]
        for key in d[k]:
            prefix,sep,rest=key.partition(":")
            if prefix in ("recruit","expedition"):
                if rest not in ids:continue
                key=prefix+":"+ids[rest]
            out.append(key)
        d[k]=out
    # Keep local opt-in decisions when combining Sandbox profiles, otherwise restore.
    if row:
        d={**local,**{k:list(dict.fromkeys(local[k]+d[k]))[-MAX_STATE:] for k in ("read","dismissed")}}
    _save(db,owner,row,d)
def candidates(db,a,prefs):
    clock=now();enabled=prefs["enabled"];out=[]
    def add(id,category,title,detail,target,at=None,icon=None,image=None):
        out.append({"id":id,"category":category,"title":title,"detail":detail,"target":target,"created":at,"asset_key":icon,"image":image})
    if enabled["recruits"]:
        jobs=db.scalars(select(Job).where(Job.owner==a.id,Job.status=="complete",Job.updated>=prefs["since"]["recruits"]).order_by(Job.updated.desc()).limit(500))
        for j in jobs:
            p=j.payload or {};r=j.result or {}
            if p.get("test") or p.get("target") or p.get("enemy") or not r.get("character"):continue
            c=db.scalar(select(Character).where(Character.owner==a.id,Character.id==r["character"]))
            if not c or c.enemy:continue
            add("recruit:"+j.id,"recruits","Recruitment complete",c.name,"Roster",j.updated,"class:"+c.archetype,c.portrait)
    if enabled["expeditions"]:
        for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="expedition",Entry.data["status"].as_string()=="active")):
            d=e.data
            if clock>=d["ends"]:add("expedition:"+e.id,"expeditions","Expedition ready to claim",d["name"],"Expeditions",d["ends"])
    if enabled["rewards"]:
        from .quests import view
        q=view(db,a,clock)
        for group in ("daily","weekly"):
            for x in q[group]["tasks"]:
                if x["claimable"]:add(f"reward:{group}:{q[group]['key']}:{x['id']}","rewards","Contract reward available",x["name"],"Contracts",None,f"reward:{group}:{x['id']}")
        for x in q["achievements"]:
            if x["claimable"]:add("reward:achievement:"+x["id"],"rewards","Achievement reward available",x["name"],"Contracts",None,"reward:achievements:"+x["id"])
        l=q["login"]
        if l["claimable"]:add("reward:login:"+l["key"],"rewards","Daily login reward available",str(l["next_step"]),"Contracts",None,"reward:login:"+str(l["next_step"]))
    return sorted(out,key=lambda x:(x["created"] or clock,x["id"]),reverse=True)
def response(db,a,d):
    read=set(d["read"]);dismissed=set(d["dismissed"])
    rows=[{**x,"read":x["id"] in read} for x in candidates(db,a,d) if x["id"] not in dismissed]
    return {"preferences":d["enabled"],"items":rows[:200],"unread":sum(not x["read"] for x in rows),"total":len(rows)}

@router.get("")
def inbox(db=Depends(get_db),a:Account=Depends(account)):
    # Read-only, including first poll on a new profile.
    _,d=_get(db,a.id)
    return response(db,a,d)
class Preferences(BaseModel):
    recruits:bool|None=None
    expeditions:bool|None=None
    rewards:bool|None=None
@router.patch("/preferences")
def preferences(b:Preferences,db=Depends(get_db),a:Account=Depends(account)):
    with lock:
        row,d=_get(db,a.id)
        for k,v in b.model_dump(exclude_none=True).items():
            if v!=d["enabled"][k]:
                d["enabled"][k]=v
                if v:d["since"][k]=now()
        _save(db,a.id,row,d);db.commit()
        return response(db,a,d)
class Action(BaseModel):
    action:str
    ids:list[str]=Field(default_factory=list,max_length=500)
    all:bool=False
@router.post("/action")
def action(b:Action,db=Depends(get_db),a:Account=Depends(account)):
    if b.action not in ("read","dismiss"):raise HTTPException(422,"Unknown notification action")
    with lock:
        row,d=_get(db,a.id);eligible={x["id"] for x in candidates(db,a,d)}
        ids=eligible if b.all else eligible.intersection(b.ids)
        key="read" if b.action=="read" else "dismissed"
        d[key]=list(dict.fromkeys(d[key]+sorted(ids)))[-MAX_STATE:]
        _save(db,a.id,row,d);db.commit();return response(db,a,d)
