"""Read-only, owner-scoped gameplay previews and actual recruitment history."""
from __future__ import annotations

from fastapi import APIRouter,Depends,Query
from sqlalchemy import case,func,literal,or_,select

from .auth import account
from .content import ranks
from .db import Account,Character,Job,Media,get_db

router=APIRouter(prefix="/api")
RECRUIT_STATUSES=("queued","running","complete","failed","cancelled")
UNKNOWN="unknown"

# History includes queue-hidden jobs. Rank is the original rolled rank, not
# current rank after a recruit is promoted. Tests, regenerations and custom
# enemy portrait recruitment are not player draws.
_HISTORY_BASE=(
    Job.payload["test"].as_boolean().is_not(True),
    Job.payload["enemy"].as_boolean().is_not(True),
    or_(Job.payload["target"].as_string().is_(None),Job.payload["target"].as_string()==""),
    or_(Job.payload["generation"].as_string().is_(None),Job.payload["generation"].as_string()=="full"),
)
_RANK=Job.payload["base"]["rank"].as_integer()
_CLASS=Job.payload["base"]["archetype"].as_string()
_GENDER=Job.payload["base"]["gender"].as_string()
_TOKEN=func.coalesce(Job.payload["recruit_token"].as_string(),Job.payload["paid_token"].as_string(),literal(UNKNOWN))
_MODE=func.coalesce(Job.payload["settings"]["comfy_mode"].as_string(),literal(UNKNOWN))
_PITY=Job.payload["pity_guaranteed"].as_boolean()
_FIRST=func.coalesce(Job.result["identity"]["first_name"].as_string(),Job.payload["base"]["assigned_name"]["first_name"].as_string(),literal(""))
_LAST=func.coalesce(Job.result["identity"]["last_name"].as_string(),Job.payload["base"]["assigned_name"]["last_name"].as_string(),literal(""))
_NAME=func.trim(_FIRST+literal(" ")+_LAST)
_ALIAS=func.coalesce(Job.result["identity"]["alias"].as_string(),literal(""))


def _stats(db,conditions):
    totals={"draws":0,"completed":0,"pity_guaranteed":0,"paid":0,
            "statuses":dict.fromkeys(RECRUIT_STATUSES,0),"rarities":{str(i):0 for i in ranks()},
            "completed_rarities":{str(i):0 for i in ranks()},"unknown_rank":0}
    paid=case((Job.payload["paid_token"].as_string().is_not(None),1),else_=0)
    pity=case((_PITY==True,1),else_=0)
    for rank,status,n,paid_n,pity_n in db.execute(
        select(_RANK,Job.status,func.count(Job.id),func.sum(paid),func.sum(pity)).where(*conditions).group_by(_RANK,Job.status)
    ):
        totals["draws"]+=n;totals["paid"]+=paid_n or 0;totals["pity_guaranteed"]+=pity_n or 0
        totals["statuses"][status]=totals["statuses"].get(status,0)+n
        key=str(rank)
        if key in totals["rarities"]:totals["rarities"][key]+=n
        else:totals["unknown_rank"]+=n
        if status=="complete":
            totals["completed"]+=n
            if key in totals["completed_rarities"]:totals["completed_rarities"][key]+=n
    return totals


def _record(row,chars,media):
    d=row.payload;base=d.get("base") or {};result=row.result or {}
    identity=result.get("identity") or {};assigned=base.get("assigned_name") or {}
    name=" ".join(str(identity.get(k) or assigned.get(k) or "").strip() for k in ("first_name","last_name")).strip()
    cid=result.get("character") or (row.id if row.status=="complete" else None)
    c=chars.get(cid)
    target=base.get("rank")
    return {"id":row.id,"name":name or str(base.get("archetype") or UNKNOWN),"alias":str(identity.get("alias") or ""),
            "rank":target if type(target) is int and target in ranks() else None,
            "archetype":base.get("archetype") or UNKNOWN,"gender":base.get("gender") or UNKNOWN,
            "token":d.get("recruit_token") or d.get("paid_token") or UNKNOWN,
            "paid":bool(d.get("paid_token")),"pity_guaranteed":d.get("pity_guaranteed") is True,
            "mode":d.get("settings",{}).get("comfy_mode") or UNKNOWN,"status":row.status,
            "created":row.created,"updated":row.updated,
            "portrait":result.get("portrait") if result.get("portrait") in media else None,
            "character_id":c.id if c else None,"current_rank":c.rank if c else None,
            "character_state":("trash" if c.deleted else "archived" if c.archived else "active") if c else None,
            "queue_hidden":d.get("queue_hidden") is True,"error":str(row.error)[:500] if row.error else None}


@router.get("/recruitment-history")
def recruitment_history(q:str="",rank:int|None=Query(None,ge=1,le=12),archetype:str="",gender:str="",token:str="",
                        status:str="",mode:str="",pity_only:bool=False,sort:str="recent",
                        page:int=Query(1,ge=1),limit:int=Query(48,ge=1,le=100),db=Depends(get_db),a:Account=Depends(account)):
    base=(Job.owner==a.id,*_HISTORY_BASE)
    conditions=list(base)
    if q.strip():conditions.append(or_(_NAME.icontains(q.strip()[:100],autoescape=True),_ALIAS.icontains(q.strip()[:100],autoescape=True)))
    if rank is not None:conditions.append(_RANK==rank)
    if archetype:conditions.append(_CLASS==archetype[:80])
    if gender:conditions.append(_GENDER==gender[:30])
    if token:conditions.append(_TOKEN==token[:40])
    if status:conditions.append(Job.status==status[:30])
    if mode:conditions.append(_MODE==mode[:30])
    if pity_only:conditions.append(_PITY==True)
    overall=_stats(db,base)
    filtered=_stats(db,conditions) if len(conditions)>len(base) else overall
    order={"recent":(Job.created.desc(),),"oldest":(Job.created.asc(),),
           "rank":(_RANK.desc(),Job.created.desc()),"rank_asc":(_RANK.asc(),Job.created.desc()),
           "name":(_NAME.collate("NOCASE").asc(),Job.created.desc())}.get(sort,(Job.created.desc(),))
    rows=db.scalars(select(Job).where(*conditions).order_by(*order,Job.id).offset((page-1)*limit).limit(limit)).all()
    ids={row.result.get("character") or row.id for row in rows if row.status=="complete"}
    portraits={row.result.get("portrait") for row in rows if row.result.get("portrait")}
    chars={c.id:c for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids)))} if ids else {}
    media=set(db.scalars(select(Media.id).where(Media.owner==a.id,Media.id.in_(portraits)))) if portraits else set()
    facets={k:sorted(v for v in db.scalars(select(expr).where(*base).distinct()) if isinstance(v,str) and v)
            for k,expr in (("classes",_CLASS),("genders",_GENDER),("tokens",_TOKEN),("modes",_MODE))}
    return {"records":[_record(row,chars,media) for row in rows],"total":filtered["draws"],"page":page,"limit":limit,
            "overall":overall,"filtered":filtered,"facets":facets}

from .arena import Start

def loot_preview(db,a,s):
    """Reward probabilities conditional on winning this precise encounter.

    Ordinary token odds and the shared loot planner are authoritative; tower
    and daily bounty payouts are deterministic first-victory rewards instead.
    The preview never calls settle/grant/roll or writes progress.
    """
    import math
    from . import arena,bosses,raids
    from .gear import loot_plan
    from .gear_rules import rarity_odds,regular_set_chance,SETS,max_rank as gear_max_rank
    from .progression import is_progression,drop_odds,REWARDED_MODES
    mode=s["mode"];progression=is_progression(a)
    special_mode=mode in ("tower","bounty","daily_boss","weekly_challenge")
    special_key="challenge" if mode in ("daily_boss","weekly_challenge") else mode
    first_clear=False
    if mode=="campaign" and s.get("mission"):
        first_clear=s["mission"] not in arena.progress(db,a)[1]
    elif mode=="boss":
        first_clear=bosses.key(s["boss_id"],s["boss_tier"]) not in bosses.progress(db,a.id)[1]
    elif mode=="raid":
        first_clear=s["raid_id"] not in raids.progress(db,a.id)[1]
    elif special_mode:
        first_clear=s.get(special_key,{}).get("first_attempt") is True
    plan=loot_plan(s,preview=True)
    rolls=[]
    if plan:
        for index,roll in enumerate(plan["rolls"],1):
            set_id=roll["set_id"]
            rolls.append({"index":index,**roll,"set_name":SETS.get(set_id,{}).get("name"),
                          "set_chance":1.0 if set_id else regular_set_chance(),
                          "rarity":rarity_odds(plan["rank"],plan["difficulty"],bool(set_id))})
    loot={**(plan or {"count":0}),"rolls":rolls,
          "at_least":{str(rank):max(0.0,min(1.0,1-math.prod(1-sum(prob for rarity,prob in roll["rarity"].items() if rarity>=rank)
                                           for roll in rolls))) for rank in range(1,gear_max_rank()+1)}}
    odds=drop_odds(s) if progression and mode in REWARDED_MODES and not special_mode else None
    guaranteed={}
    if progression and first_clear:
        if special_mode:guaranteed=dict(s.get(special_key,{}).get("reward",{}).get("tokens",{}))
        elif mode in ("campaign","boss","raid"):
            from .content import read
            from .progression import TOKENS
            cfg=read("progression");n=cfg.get("first_clear_standard",1)
            if n:guaranteed={cfg.get("starter_token",TOKENS[0]):n}
    from .farm_marks import reward_chance
    preview_s={**s,"tower_eligible":first_clear,"bounty_eligible":first_clear,"challenge_eligible":first_clear}
    mark_chance=reward_chance(preview_s) if progression else 0
    return {"mode":mode,"progression":progression,"conditional_on_victory":True,"farm_marks_chance":mark_chance,
            "first_clear":first_clear,"first_victory_only":special_mode,
            "tokens":{"odds":odds,"guaranteed":guaranteed},"loot":loot}

@router.post("/battles/loot-odds")
def preview_loot(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import build,lock
    from .gear_rules import gear_lock
    with lock,gear_lock:
        db.refresh(a)
        return loot_preview(db,a,build(db,a,b))
