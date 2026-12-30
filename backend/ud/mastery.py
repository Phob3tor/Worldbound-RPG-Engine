"""Long-term class mastery from real settled fights, not simulations or manual edits."""
from fastapi import APIRouter,Depends,Query
from sqlalchemy import select
from .db import Account,Character,get_db
from .auth import account
from .content import read

router=APIRouter(prefix="/api/mastery")
# Role challenges use actual per-character battle records from the combat engine.
# targets are cumulative wins and qualifying rounds/role actions (one credit per fight).
ROLES={
    "brawler":("Damage dealer","damage","attack"),
    "enforcer":("Damage dealer","damage","attack"),
    "bodyguard":("Frontline defender","taken","defense"),
    "marksman":("Precision fighter","crits","attack"),
    "infiltrator":("Finisher","kills","initiative"),
    "saboteur":("Disruptor","effects","initiative"),
    "hacker":("Disruptor","effects","defense"),
    "technician":("Technical support","uses","defense"),
    "medic":("Medic","healing","hp"),
    "strategist":("Tactician","uses","initiative"),
    "negotiator":("Coordinator","effects","hp"),
    "mastermind":("Commander","uses","attack"),
}
def role_for(cls):
    # Role definitions are data, and the original mapping remains available
    # for legacy test fixtures/migrations without an installed module.
    return read("mastery",ROLES).get(cls,("Specialist","uses","attack"))

LEVELS=((5,3),(20,12),(50,30),(100,60))
MAX=1_000_000

def validate_state(s):
    v=s.get("mastery",{})
    if not isinstance(v,dict) or len(v)>100:raise ValueError("Invalid class mastery")
    for cls,rec in v.items():
        if not isinstance(cls,str) or len(cls)>80 or not isinstance(rec,dict) or set(rec)!={"wins","contributions"} or any(type(n) is not int or not 0<=n<=MAX for n in rec.values()) or rec["contributions"]>rec["wins"]:
            raise ValueError("Invalid class mastery record")

def view(s):
    cls=s["archetype"];role,metric,stat=role_for(cls)
    d=s.get("mastery",{}).get(cls,{})
    wins,actions=int(d.get("wins",0)),int(d.get("contributions",0))
    tier=sum(wins>=w and actions>=a for w,a in LEVELS)
    return {"class":cls,"role":role,"metric":metric,"stat":stat,"wins":wins,"contributions":actions,"tier":tier,
            "bonus_percent":tier*2,"next":({"wins":LEVELS[tier][0],"contributions":LEVELS[tier][1]} if tier<len(LEVELS) else None)}

def record_mastery(st,rec,win):
    if not win:return
    cls=st["archetype"];metric=role_for(cls)[1]
    result=rec.get(metric,0)
    if metric=="uses":result=sum(rec.get("uses",{}).values())
    previous=view(st)
    data={**st.get("mastery",{})}
    data[cls]={"wins":min(MAX,previous["wins"]+1),"contributions":min(MAX,previous["contributions"]+int(result>0))}
    st["mastery"]=data

def apply_mastery(stats,st):
    v=view(st);stat=v["stat"]
    if v["tier"] and stat in stats:stats[stat]=round(stats[stat]*(1+v["bonus_percent"]/100))

@router.get("")
def catalog(q:str="",page:int=Query(1,ge=1),limit:int=Query(50,ge=1,le=150),db=Depends(get_db),a:Account=Depends(account)):
    stmt=select(Character).where(Character.owner==a.id,Character.deleted==False,Character.enemy==False,Character.archived==False)
    if q:stmt=stmt.where(Character.name.ilike("%"+q[:100]+"%"))
    rows=db.scalars(stmt.order_by(Character.created.desc(),Character.id)).all()
    rows=sorted(rows,key=lambda c:(-view(c.state)["tier"],-view(c.state)["wins"],c.name.casefold()))
    return {"total":len(rows),"characters":[{"id":c.id,"name":c.name,"portrait":c.portrait,"mastery":view(c.state)} for c in rows[(page-1)*limit:page*limit]],"thresholds":[{"wins":w,"contributions":n} for w,n in LEVELS]}
