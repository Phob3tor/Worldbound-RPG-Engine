"""Profile-scoped UI preferences, bounded global lookup and dashboard summaries.

No gameplay or generation state is mutated by these endpoints. Search queries
project only the small public fields needed by the result list and never fetch
another profile's character, item, custom chapter or team.
"""
from __future__ import annotations
from typing import Literal
from threading import RLock
import copy
import re
import unicodedata
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict
from sqlalchemy import select,func,or_,case,true
from .auth import account
from .db import Account,Character,Entry,Job,Battle,get_db,now
from .content import read,current_pack
from .gear_rules import gear_lock
from .module_registry import get_module

router=APIRouter(prefix="/api")
KEY="fluid_interface"
NAV_GROUPS=("home","roster","combat","world","progression","workshop")
WIDGETS=("resources","favorites","teams","recent","rewards","daily","expeditions","battles","generation","campaign","statistics")
DEFAULT_WIDGETS=("resources","favorites","teams","recent","rewards","daily","expeditions","battles","generation","campaign")
# Stable navigation IDs are the existing internal English page keys, not
# translated labels. The active module still supplies its own terminology.
PAGE_FEATURES={
 "Headquarters":None,"Settlement":("settlement",),"Internal Work Orders":("department_bureau",),
 "Scholarly Works":("scholarly_academy",),"Compendium of Wisdom":("scholarly_academy",),
 "Regional Events":("frontier_systems",),"Regional Campaign":("regional_campaign",),
 "Recurring Dreams":("scenario_paths",),"Dream Composer":("scenario_paths",),"Dream Journal":("scenario_paths",),
 "Agent Operations":("operations",),"The Network":("agent_network",),"Classified Archive":("agent_network",),
 "Colonies":("colonies",),"Recruit":None,"Roster":None,"Teams":None,"Battle":None,
 "Campaign":("campaign",),"Arena":("arena",),"Dungeons":("dungeons",),"Raids":("raids",),
 "Tower":("tower",),"Expeditions":("expeditions",),"Cyberware":("implants",),
 "Grand Performances":("carnival_performances",),"Global Expeditions":("expedition_journeys",),
 "Museum":("discovery_museum",),"Discovery Journal":("discovery_museum",),
 "Nemeses":("nemesis",),"Crisis Events":("crises",),"Contracts":("contracts","achievements"),
 "Rewards Center":None,"Factions":("reputation",),"Black market":("shops",),
 "Bounties":("bounties",),"Rotating Challenges":("daily_boss","weekly_trial"),"Training arena":None,
 "Inventory":None,"Crafting":("crafting",),"Collection":None,"Bestiary":("compendium",),
 "Training":None,"Mastery":("mastery",),"Statistics":None,"Workshop":None,"Settings":None,
}
DEFAULTS={
 "rosterView":"medium","rosterDetails":True,
 "inventoryView":"detailed","inventoryDensity":"comfortable",
 "navCollapsed":False,"navGroups":[],"page":"Headquarters",
 "animationSpeed":1,"battleEffects":True,"battleLog":True,"battleReport":"detailed",
 "widgets":list(DEFAULT_WIDGETS)
}
class PreferencesPatch(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    rosterView:Literal["small","medium","large","compact","list"]|None=None
    rosterDetails:bool|None=None
    inventoryView:Literal["compact","detailed","list"]|None=None
    inventoryDensity:Literal["comfortable","dense"]|None=None
    navCollapsed:bool|None=None
    navGroups:list[str]|None=None
    page:str|None=None
    animationSpeed:Literal[.5,1,2,3,5]|None=None
    battleEffects:bool|None=None
    battleLog:bool|None=None
    battleReport:Literal["compact","detailed"]|None=None
    widgets:list[str]|None=None
def validate_preferences(raw):
    if not isinstance(raw,dict):raise ValueError("Invalid interface preferences")
    patch=PreferencesPatch.model_validate(raw).model_dump(exclude_none=True)
    for k,allowed in (("navGroups",NAV_GROUPS),("widgets",WIDGETS)):
        if k in patch:
            ids=patch[k]
            if len(ids)>len(allowed) or len(set(ids))!=len(ids) or set(ids)-set(allowed):
                raise ValueError("Invalid ordered interface sections")
    if patch.get("page","Headquarters") not in PAGE_FEATURES:raise ValueError("Unknown navigation page")
    return {**copy.deepcopy(DEFAULTS),**patch}
def prefs(a):
    try:return validate_preferences((a.settings or {}).get(KEY,{}))
    except (ValueError,TypeError):return copy.deepcopy(DEFAULTS)
@router.get("/ui/preferences")
def get_preferences(a:Account=Depends(account)):return prefs(a)
@router.patch("/ui/preferences")
def save_preferences(b:PreferencesPatch,db=Depends(get_db),a:Account=Depends(account)):
    try:
        # Same lock and refresh discipline used by the existing settings route.
        with gear_lock:
            db.refresh(a)
            merged=validate_preferences({**prefs(a),**b.model_dump(exclude_none=True)})
            a.settings={**(a.settings or {}),KEY:merged};db.commit()
        return merged
    except (ValueError,TypeError) as e:raise HTTPException(422,str(e)[:200]) from None

def folded(text):
    return "".join(c for c in unicodedata.normalize("NFKD",str(text).casefold()) if not unicodedata.combining(c))
def _clean(value,n=300):return str(value or "")[:n]
def _hit(category,id,title,detail,page,target=None,**extra):
    return {"category":category,"id":str(id),"title":_clean(title,200),"detail":_clean(detail,450),
            "page":page,"target":str(id if target is None else target),**extra}
def _active(a):
    return (Character.owner==a.id,Character.enemy.is_(False),Character.deleted.is_(False),Character.archived.is_(False))
def _contains(column,q):
    # Bound query length and escape wildcard metacharacters. SQLite's LIKE is
    # ASCII case-insensitive; a few case variants cover accented common names.
    variants=[q] if q.isascii() else list(dict.fromkeys((q,q.lower(),q.upper(),q.title(),q.casefold())))
    return or_(*(column.icontains(v,autoescape=True) for v in variants))
def _character_hit(row):
    return _hit("characters",row.id,row.name,f"{row.archetype} · {row.rank}★ · LV {row.level}","Roster")
def _gear_hit(row):
    return _hit("equipment",row.id,row.name,f"{row.slot or ''} · {row.rarity or 1}★ · LV {row.level or 1}","Inventory")
def _private_results(db,a,q,limit):
    alias=Character.state["identity"]["alias"].as_string()
    condition=or_(_contains(Character.name,q),_contains(alias,q),Character.id==q)
    chars=db.execute(select(Character.id,Character.name,Character.archetype,Character.rank,Character.level).where(*_active(a),condition)
                     .order_by(case((func.lower(Character.name)==q.lower(),0),else_=1),Character.name,Character.id).limit(limit+1)).all()
    slot=Entry.data["slot"].as_string();rarity=Entry.data["rarity"].as_integer();level=Entry.data["level"].as_integer()
    gear=db.execute(select(Entry.id,Entry.name,slot.label("slot"),rarity.label("rarity"),level.label("level"))
                    .where(Entry.owner==a.id,Entry.kind=="gear",Entry.data["archived"].as_boolean().is_not(True),
                           or_(_contains(Entry.name,q),_contains(slot,q),Entry.id==q))
                    .order_by(case((func.lower(Entry.name)==q.lower(),0),else_=1),Entry.name,Entry.id).limit(limit+1)).all()
    custom=db.execute(select(Entry.id,Entry.name).where(Entry.owner==a.id,Entry.kind=="faction",_contains(Entry.name,q))
                      .order_by(Entry.name,Entry.id).limit(limit+1)).all()
    return {"characters":[_character_hit(x) for x in chars],"equipment":[_gear_hit(x) for x in gear],
            "custom_factions":[_hit("custom_factions",r.id,r.name,"Custom family","Factions") for r in custom]}
def _catalog_index(a):
    rec=get_module(a.module_id) or {};locale=rec.get("locales",{}).get((a.settings or {}).get("language","en"),{})
    terminology=(rec.get("terminology",{}) or {}).get((a.settings or {}).get("language","en"),{})
    content=rec.get("data",{});pack=current_pack()
    def get(key,default):
        return pack[key] if key in pack else content.get(key,default)
    def translated(v):
        v=str(v or "");return terminology.get(v,locale.get(v,v))
    def add(out,category,id,name,desc,page,target=None):
        raw=_hit(category,id,translated(name),translated(desc),page,target)
        raw["_hay"]=folded(" ".join((str(id),str(name),str(desc),raw["title"],raw["detail"])))
        raw["_title"]=folded(raw["title"])
        out.setdefault(category,[]).append(raw)
    out={}
    for x in get("abilities",[]):add(out,"abilities",x["id"],x["name"],x.get("description",""),"Collection")
    for x in get("classes",[]):add(out,"classes",x["id"],x["name"],x.get("description",x.get("portrait_hint","")),"Roster")
    factions=get("factions",{})
    rep=factions.get("reputation_factions",{}) or factions.get("factions",{})
    for k,x in rep.items():
        add(out,"factions",k,x.get("name",k),x.get("description",""),"Factions")
    for gid,sp in get("species",{}).items():
        add(out,"species",gid,sp.get("name",sp.get("species",gid)),sp.get("description",sp.get("visual",{}).get("anatomy","")),"Roster",gid)
        # Hundreds of Wild Dominion/Microcosmos subtypes are searchable without
        # loading any actual character portraits or owner-specific roster rows.
        for sub in sp.get("subtypes",[]):
            add(out,"species",sub["id"],sub["name"],sub.get("traits",sub.get("portrait_hint","")),"Roster",gid)
    for ch in get("campaign",[]):
        for mission in ch.get("missions",[]):
            add(out,"missions",mission["id"],mission["name"],mission.get("story",""),"Campaign")
    # Canonical rewards (including optional compendium milestones) are read
    # from their definitions only, not calculated against the entire roster.
    from .quests import achievement_defs
    for x in achievement_defs():add(out,"achievements",x["id"],x["name"],x.get("label",""),"Contracts")
    mechanics=set(rec.get("mechanics",[]))
    for page,need in PAGE_FEATURES.items():
        if need is None or any(k in mechanics for k in need):
            add(out,"areas",page,page,"",""+page)
    return out
# Small bounded cache of module/language indexes. Active custom content packs
# are deliberately not cached across profiles.
_index_lock=RLock();_indices={}
def _static(a):
    if current_pack():return _catalog_index(a)
    rec=get_module(a.module_id);key=(a.module_id,id(rec),(a.settings or {}).get("language","en"))
    with _index_lock:
        if key in _indices:return _indices[key]
    result=_catalog_index(a)
    with _index_lock:
        if len(_indices)>=64:_indices.pop(next(iter(_indices)))
        _indices[key]=result
    return result
@router.get("/search")
def search(q:str=Query("",max_length=100),limit:int=Query(8,ge=1,le=20),db=Depends(get_db),a:Account=Depends(account)):
    q=unicodedata.normalize("NFC",q.strip())
    if len(q)<2:return {"groups":[],"query":q}
    groups=_private_results(db,a,q,limit)
    needle=folded(q)
    for category,rows in _static(a).items():
        matches=[row for row in rows if needle in row["_hay"]]
        matches.sort(key=lambda r:(r["_title"]!=needle,not r["_title"].startswith(needle),r["_title"],r["id"]))
        groups[category]=[{k:v for k,v in x.items() if not k.startswith("_")} for x in matches[:limit+1]]
    # Player-created campaign chapters are stored as scoped JSON arrays.
    # SQLite filters each mission in SQL, avoiding the full chapter payload.
    if a.game_mode=="sandbox":
        j=func.json_each(Entry.data["missions"]).table_valued("key","value").alias("mission_item")
        id_=func.json_extract(j.c.value,"$.id");name=func.json_extract(j.c.value,"$.name");story=func.json_extract(j.c.value,"$.story")
        rows=db.execute(select(id_.label("mid"),name.label("title"),story.label("detail")).select_from(Entry).join(j,true())
                        .where(Entry.owner==a.id,Entry.kind=="chapter",or_(_contains(name,q),_contains(story,q),id_==q))
                        .order_by(name).limit(limit+1)).all()
        groups.setdefault("missions",[]).extend(_hit("missions",x.mid,x.title,x.detail,"Campaign") for x in rows if x.mid)
    return {"query":q,"groups":[{"category":cat,"results":rows[:limit],"more":len(rows)>limit} for cat,rows in groups.items() if rows]}

def _char_summaries(db,a,favorite=False):
    where=list(_active(a))
    if favorite:where.append(Character.favorite.is_(True))
    rows=db.execute(select(Character.id,Character.name,Character.archetype,Character.rank,Character.level,Character.portrait)
                    .where(*where).order_by(Character.rank.desc(),Character.level.desc(),Character.id) .limit(6) if favorite else
                    select(Character.id,Character.name,Character.archetype,Character.rank,Character.level,Character.portrait)
                    .where(*where).order_by(Character.created.desc(),Character.id).limit(6)).all()
    return [dict(x._mapping) for x in rows]
@router.get("/ui/dashboard")
def dashboard(widgets:str=Query(",".join(DEFAULT_WIDGETS),max_length=300),db=Depends(get_db),a:Account=Depends(account)):
    requested=set(widgets.split(",")) if widgets else set()
    if requested-set(WIDGETS):raise HTTPException(422,"Unknown dashboard widget")
    out={}
    if "favorites" in requested:out["favorites"]=_char_summaries(db,a,True)
    if "recent" in requested:out["recent"]=_char_summaries(db,a)
    if "teams" in requested:
        rows=db.execute(select(Entry.id,Entry.name,Entry.data["members"].label("members"),Entry.data["favorite"].as_boolean().label("favorite"))
                        .where(Entry.owner==a.id,Entry.kind=="team")
                        .order_by(Entry.data["favorite"].as_boolean().desc().nullslast(),Entry.created.desc()).limit(6)).all()
        out["teams"]=[{"id":x.id,"name":x.name,"members":len(x.members or []),"favorite":bool(x.favorite)} for x in rows]
    if "resources" in requested:
        from .progression import balances
        from .gear import materials_balance
        from .farm_marks import view
        out["resources"]={"points":a.points,"training":a.training,"tokens":balances(a),"materials":materials_balance(db,a.id),"farm_marks":view(db,a)}
    if "daily" in requested or "rewards" in requested:
        from . import quests
        _,journal=quests._journal(db,a.id);stamp=now()
        daily=quests.period_info("daily",stamp);login=quests.login_view(a,journal,stamp)
        tasks={}
        for period in ("daily","weekly"):
            info=quests.period_info(period,stamp);slot=quests._slot(journal,period,info["key"])
            s=slot or quests.blank_slot()
            tasks[period]=[quests._view_task(a,x,s["progress"].get(x["metric"],0),x["id"] in s["claimed"],slot is None)
                           for x in quests.rotation(period,info["key"])]
        if "daily" in requested:out["daily"]=[{k:x[k] for k in ("id","name","progress","target","claimed","claimable")} for x in tasks["daily"]]
        if "rewards" in requested:
            out["rewards"]={"login":login["claimable"],"daily":sum(x["claimable"] for x in tasks["daily"]),
                            "weekly":sum(x["claimable"] for x in tasks["weekly"])}
    if "expeditions" in requested:
        end=Entry.data["ends"].as_float()
        rows=db.execute(select(Entry.id,Entry.name,end.label("ends"))
                        .where(Entry.owner==a.id,Entry.kind=="expedition",Entry.data["status"].as_string()=="active")
                        .order_by(end,Entry.id).limit(8)).all()
        stamp=now();out["expeditions"]=[{"id":x.id,"name":x.name,"remaining":max(0,int((x.ends or stamp)-stamp)),"ready":(x.ends or stamp)<=stamp} for x in rows]
    if "battles" in requested:
        rows=db.execute(select(Battle.id,Battle.mode,Battle.status,Battle.state["round"].as_integer().label("round"),Battle.state["winner"].as_string().label("winner"))
                        .where(Battle.owner==a.id).order_by(Battle.updated.desc(),Battle.id).limit(6)).all()
        out["battles"]=[dict(x._mapping) for x in rows]
    if "generation" in requested:
        rows=db.execute(select(Job.status,func.count(Job.id)).where(Job.owner==a.id,
                        Job.payload["test"].as_boolean().is_not(True),Job.payload["queue_hidden"].as_boolean().is_not(True))
                        .group_by(Job.status)).all()
        out["generation"]={str(k):n for k,n in rows}
        status=Entry.data["generation"]["status"].as_string()
        for kind,n in db.execute(select(status,func.count(Entry.id)).where(Entry.owner==a.id,
                Entry.kind.in_(("gear","implant","discovery_artifact","enemy_portrait","mission_background")),
                status.in_(("queued","running","complete","failed","cancelled","paused"))).group_by(status)):
            out["generation"][kind]=out["generation"].get(kind,0)+n
    if "campaign" in requested:
        completed=db.scalar(select(Entry.data["completed"]).where(Entry.owner==a.id,Entry.kind=="progress")) or []
        chapters=read("campaign",[]);ids={x["id"] for ch in chapters for x in ch.get("missions",[])}
        out["campaign"]={"completed":len(set(completed)&ids),"total":len(ids)}
    return out
