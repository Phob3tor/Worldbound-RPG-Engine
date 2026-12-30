"""Owner-scoped user-created factions, scenarios and campaign chapters."""
import copy
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Entry,Account,Media,get_db,uid
from .auth import account
from .content import ranks
from .content import max_level
from .progression import require_sandbox
from .world_rules import default_scene
from .arena import entry,eview
from .roster import own
router=APIRouter(prefix="/api/entries")
KINDS={"faction","scenario","chapter"}
class Data(BaseModel):
    name:str=Field(min_length=1,max_length=150)
    data:dict=Field(default_factory=dict)
def clean(kind,d,db,a):
    if kind=="chapter":require_sandbox(a)
    x=copy.deepcopy(d)
    if kind not in KINDS:raise HTTPException(422,"Unsupported entry type")
    if len(str(x))>100000:raise HTTPException(422,"Entry too large")
    def media(v):
        if v:
            m=db.get(Media,v)
            if not m or m.owner!=a.id:raise HTTPException(422,"Invalid image")
        return v
    def text(k,max_=2000):return str(x.get(k,""))[:max_]
    if kind=="faction":
        members=x.get("members",[])
        if len(members)>5000:raise HTTPException(422,"Too many members")
        for id in members:own(db,id,a.id)
        leader=x.get("leader","")
        if leader and leader not in members:raise HTTPException(422,"Leader must be a member")
        return {"description":text("description"),"background":text("background"),"color":text("color",30),"reputation":max(0,min(100,int(x.get("reputation",0)))),"logo":media(x.get("logo")),"banner":media(x.get("banner")),"members":members,"leader":leader,"hierarchy":{k:str(v)[:40] for k,v in x.get("hierarchy",{}).items() if k in members},"teams":[entry(db,i,a.id,"team").id for i in x.get("teams",[])]}
    def mission(m):
        try:
            rank=int(m.get("rank",1));level=int(m.get("level",1));size=int(m.get("size",3));reward=int(m.get("reward",10))
            if not rank in ranks() or not 1<=level<=max_level() or not 1<=size<=5 or not 0<=reward<=1000:raise ValueError()
            opponents=m.get("opponents",[])
            if len(opponents)>5 or len(set(opponents))!=len(opponents):raise ValueError()
            for id in opponents:own(db,id,a.id)
            return {"id":str(m.get("id") or uid())[:100],"name":str(m.get("name","Mission"))[:150],"story":str(m.get("story",""))[:3000],"rank":rank,"level":level,"size":size,"reward":reward,"background":str(m.get("background",default_scene()))[:40],"opponents":opponents}
        except (ValueError,TypeError):raise HTTPException(422,"Invalid mission parameters")
    if kind=="scenario":return mission(x)
    ms=x.get("missions",[])
    if not isinstance(ms,list) or not 1<=len(ms)<=50:raise HTTPException(422,"Chapter requires 1–50 missions")
    out=[mission(m) for m in ms]
    if len({m["id"] for m in out})!=len(out):raise HTTPException(422,"Duplicate mission IDs")
    return {"story":text("story",4000),"color":text("color",30),"missions":out}
@router.get("/{kind}")
def list_entries(kind:str,db=Depends(get_db),a:Account=Depends(account)):
    if kind not in KINDS:raise HTTPException(404,"Unknown entry type")
    return [eview(e) for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind))]
@router.post("/{kind}")
def create(kind:str,b:Data,db=Depends(get_db),a:Account=Depends(account)):
    e=Entry(owner=a.id,kind=kind,name=b.name,data=clean(kind,b.data,db,a));db.add(e);db.commit();return eview(e)
@router.put("/{kind}/{id}")
def edit(kind:str,id:str,b:Data,db=Depends(get_db),a:Account=Depends(account)):
    e=entry(db,id,a.id,kind);e.name=b.name;e.data=clean(kind,b.data,db,a);db.commit();return eview(e)
@router.delete("/{kind}/{id}")
def delete(kind:str,id:str,db=Depends(get_db),a:Account=Depends(account)):
    if kind not in KINDS:raise HTTPException(422,"Invalid entry type")
    db.delete(entry(db,id,a.id,kind));db.commit();return {"ok":True}
