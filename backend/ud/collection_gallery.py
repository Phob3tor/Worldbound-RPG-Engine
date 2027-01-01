"""Owner-local, evidence-based collection and loot chronicle. No rewards or stats."""
from collections import Counter,OrderedDict
from weakref import WeakKeyDictionary
import copy
import math
from sqlalchemy import select,event,or_,func
from sqlalchemy.orm import Session as OrmSession
from fastapi import APIRouter,Depends,Query
from .db import Entry,Character,Battle,Media,Account,get_db,now,uid
from .auth import account
from .content import abilities,read,module_scope
from .gear_rules import BASES,SETS,SLOTS,RARITIES,gear_lock
from .faction_rules import FACTIONS,faction_for

router=APIRouter(prefix="/api/collection",tags=["collection"])
LOOT="collection_loot"
DISCOVERY="collection_discovery"
KINDS=(LOOT,DISCOVERY)
SOURCES=("arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge","daily","weekly","achievement","login","market","faction_shop","expedition","crafting")
def equipment_types(rules=None):
    rules=read("gear_rules") if rules is None else rules
    return {f"{slot}:{base['id']}":{"id":f"{slot}:{base['id']}","name":base["name"],"slot":slot}
            for slot,items in rules["bases"].items() for base in items}

def type_key(item,rules=None,definitions=None):
    rules=read("gear_rules") if rules is None else rules
    definitions=equipment_types(rules) if definitions is None else definitions
    explicit=item.get("base_id") or item.get("type_id")
    if isinstance(explicit,str) and explicit in definitions and definitions[explicit]["slot"]==item.get("slot"):
        return explicit
    # Older rolled items predate stable base IDs; resolve once from their names.
    name=item.get("name","")
    for slot,items in rules["bases"].items():
        if slot!=item.get("slot"):continue
        for base in items:
            if any(name==label or name.endswith(" "+label) for label in [base["name"],*base.get("legacy_names",[])]):
                return f"{slot}:{base['id']}"
    return None

def _id(x):return isinstance(x,str) and 1<=len(x)<=100
def origin_key(item):return item.get("collection_origin") if _id(item.get("collection_origin")) else item.get("id")
def _time(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x) and 0<=x<=now()+86400
def _clean_source(source):
    source=source if isinstance(source,dict) else {}
    keys=("mode","mission","boss_id","boss_tier","raid_id","tower_floor","rank","level","market_day","market_slot","bounty_day","bounty_slot","faction_id","offer","challenge_id","recipe_id")
    return {k:v for k,v in source.items() if k in keys and (v is None or type(v) is int or isinstance(v,str) and len(v)<=100)}

def snapshot(item,origin,acquired,evidence,rules=None,definitions=None):
    if not isinstance(item,dict) or item.get("generated") is not True or not _id(item.get("id")):return None
    rules=read("gear_rules") if rules is None else rules
    if item.get("slot") not in rules["slots"] or type(item.get("rarity")) is not int or not 1<=item["rarity"]<=len(rules["rarities"]):return None
    if not isinstance(item.get("name"),str) or not item["name"] or type(item.get("level")) is not int or not 1<=item["level"]<=1000:return None
    return {"origin":origin,"item_id":item["id"],"name":item["name"][:200],"slot":item["slot"],"type_id":type_key(item,rules,definitions),
            "rarity":item["rarity"],"level":item["level"],"set_id":item.get("set_id") if isinstance(item.get("set_id"),str) and item.get("set_id") in rules["sets"] else None,
            "source":_clean_source(item.get("source")),"image":item.get("image") if _id(item.get("image")) else None,
            "acquired":float(acquired) if _time(acquired) else None,"evidence":evidence}

def blank_discovery():return {"unlocked":[],"observed":[],"factions":[]}
def _keys(x,max_count=5000):
    if not isinstance(x,list) or len(x)>max_count or any(not _id(v) for v in x):raise ValueError("Invalid collection discovery keys")
    return sorted(set(x))
def validate_discovery(d):
    if not isinstance(d,dict):raise ValueError("Invalid collection discovery")
    return {"unlocked":_keys(d.get("unlocked",[])),"observed":_keys(d.get("observed",[])),"factions":[x for x in _keys(d.get("factions",[]),100) if x in FACTIONS]}
def merge_discovery(old,new):
    a=validate_discovery(old);b=validate_discovery(new)
    return {k:sorted(set(a[k])|set(b[k])) for k in a}
def validate_loot(d,media_ids):
    if not isinstance(d,dict) or not _id(d.get("origin")) or not _id(d.get("item_id")):raise ValueError("Invalid loot history identity")
    if not isinstance(d.get("name"),str) or not 1<=len(d["name"])<=200 or d.get("slot") not in SLOTS:raise ValueError("Invalid loot history name or slot")
    if type(d.get("rarity")) is not int or not 1<=d["rarity"]<=40 or type(d.get("level")) is not int or not 1<=d["level"]<=1000:raise ValueError("Invalid loot history rank/level")
    if d.get("set_id") is not None and d["set_id"] not in SETS:raise ValueError("Invalid loot history set")
    if d.get("acquired") is not None and not _time(d["acquired"]):raise ValueError("Invalid loot history date")
    if d.get("evidence") not in ("recorded","inventory","battle"):raise ValueError("Invalid loot history evidence")
    if d.get("image") and d["image"] not in media_ids:raise ValueError("Loot history media missing")
    return {"origin":d["origin"],"item_id":d["item_id"],"name":d["name"],"slot":d["slot"],"type_id":type_key(d),"rarity":d["rarity"],"level":d["level"],
            "set_id":d.get("set_id"),"source":_clean_source(d.get("source")),"image":d.get("image"),"acquired":d.get("acquired"),"evidence":d["evidence"]}

def import_record(db,owner,kind,value,ids):
    """Call from profile import with canonical validated data; preserve original lineage."""
    if kind==DISCOVERY:
        old=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==kind))
        if old:old.data=merge_discovery(old.data,value)
        elif any(value.values()):db.add(Entry(owner=owner,kind=kind,name="Collection discoveries",data=value))
        return
    d=copy.deepcopy(value)
    # Don't remap stable catalogue IDs or origin key. Historical non-owned item IDs
    # cannot link to another owner's inventory; current ownership is queried by owner.
    d["item_id"]=ids.get(d["item_id"],d["item_id"])
    d["image"]=ids.get(d["image"]) if d["image"] else None
    old=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==LOOT,Entry.name==d["origin"]))
    if old:
        # Prefer an actual imported owned item when original inventory was missing;
        # never count the same original acquisition twice.
        existing=db.scalar(select(Entry.id).where(Entry.owner==owner,Entry.kind=="gear",Entry.id==old.data["item_id"]))
        if not existing:old.data={**old.data,"item_id":d["item_id"],"image":d["image"] or old.data.get("image")}
    else:db.add(Entry(owner=owner,kind=LOOT,name=d["origin"],data=d))

def _dict(x):return x if isinstance(x,dict) else {}
def _list(x):return x if isinstance(x,list) else []

def _evidence(chars,battles):
    unlocked=set();observed=set();factions=set()
    for c in chars:
        if c.enemy:continue
        st=_dict(c.state)
        unlocked.update(k for k in _dict(st.get("abilities")) if _id(k))
        if type(st.get("seed")) is int:factions.add(faction_for(st))
    for b in battles:
        st=_dict(b.state)
        for u in _list(st.get("units")):
            if not isinstance(u,dict):continue
            if isinstance(u.get("faction_id"),str) and u.get("faction_id") in FACTIONS:factions.add(u["faction_id"])
            observed.update(k for k,n in _dict(_dict(u.get("record")).get("uses")).items() if _id(k) and isinstance(n,(int,float)) and n>0)
            if u.get("side")=="A":
                unlocked.update(k for k in _dict(u.get("ability_levels")) if _id(k))
        observed.update(e["ability"] for e in _list(st.get("log")) if isinstance(e,dict) and e.get("kind")=="ability" and _id(e.get("ability")))
    # Basic/Wait are universal actions, not the 200 collectable abilities.
    unlocked-={"basic","wait"};observed-={"basic","wait"}
    return {"unlocked":sorted(unlocked),"observed":sorted(observed),"factions":sorted(factions)}

def _capture(db,owner,gear,battles,chars,new_gear_ids=()):
    battles=[b for b in battles if b.mode!="training" and _dict(b.state).get("mode")!="training"]
    if not (gear or battles or chars):return
    snapshots=[(x.data,x.created or now(),"recorded" if x.id in new_gear_ids else "inventory") for x in gear]+[(x,b.updated or b.created,"battle") for b in battles for x in _list(_dict(b.state).get("loot_awarded"))]
    item_ids={x["id"] for x,_,_ in snapshots if isinstance(x,dict) and _id(x.get("id"))}
    origins={origin_key(x) for x,_,_ in snapshots if isinstance(x,dict) and _id(origin_key(x))}
    rows=list(db.scalars(select(Entry).where(Entry.owner==owner,or_(Entry.kind==DISCOVERY,(Entry.kind==LOOT)&or_(Entry.data["item_id"].as_string().in_(item_ids),Entry.name.in_(origins))))))
    rows+= [x for x in db.new if isinstance(x,Entry) and x.owner==owner and x.kind in KINDS and x not in rows]
    history={x.data["item_id"]:x for x in rows if x.kind==LOOT}
    by_origin={x.data["origin"]:x for x in rows if x.kind==LOOT}
    rules=read("gear_rules");definitions=equipment_types(rules)
    for item,created,evidence in snapshots:
        data=snapshot(item,origin_key(item) if isinstance(item,dict) else "",created,evidence,rules,definitions)
        if not data:continue
        old=history.get(data["item_id"]) or by_origin.get(data["origin"])
        if old:
            if data["image"] and data["image"]!=old.data.get("image") and evidence!="battle":old.data={**old.data,"image":data["image"]}
            continue
        row=Entry(id=uid(),owner=owner,kind=LOOT,name=data["origin"],data=data)
        db.add(row);history[data["item_id"]]=row;by_origin[data["origin"]]=row
    evidence=_evidence(chars,battles)
    if not any(evidence.values()):return
    old=next((x for x in rows if x.kind==DISCOVERY),None)
    merged=merge_discovery(old.data,evidence) if old else evidence
    if old:
        if old.data!=merged:old.data=merged
    else:db.add(Entry(owner=owner,kind=DISCOVERY,name="Collection discoveries",data=merged))

@event.listens_for(OrmSession,"before_flush")
def capture_changes(db,flush_context,instances):
    if db.info.get("collection_import") or db.info.get("collection_sync"):return
    # Hooks cover all transaction producers, including a salvage before the gallery
    # is ever opened. No new gameplay state or side-effecting external work.
    changes=set(db.new)|set(db.dirty)|set(db.deleted)
    owners={x.owner for x in changes if isinstance(x,(Character,Battle)) or isinstance(x,Entry) and x.kind=="gear"}
    with db.no_autoflush:
        for owner in owners:
            if not owner:continue
            gear=[x for x in changes if isinstance(x,Entry) and x.kind=="gear" and x.owner==owner]
            battles=[x for x in changes if isinstance(x,Battle) and x.owner==owner]
            chars=[x for x in changes if isinstance(x,Character) and x.owner==owner]
            acct=db.get(Account,owner)
            if not acct:continue
            # This hook may be triggered by an instance-level restore containing
            # several worlds in one transaction. Never classify another owner's
            # item using the current HTTP user's module definitions.
            with module_scope(acct.module_id):
                try:_capture(db,owner,gear,battles,chars,{x.id for x in gear if x in db.new})
                except KeyError:
                    # Missing module content must not destroy account data; the
                    # gallery will idempotently backfill when reinstalled.
                    from .module_registry import get_module
                    if get_module(acct.module_id):raise

def sync_owner(db,owner):
    """Idempotent upgrade backfill from only actual saved inventory and history."""
    db.info["collection_sync"]=True
    try:
        _capture(db,owner,list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind=="gear"))),list(db.scalars(select(Battle).where(Battle.owner==owner))),list(db.scalars(select(Character).where(Character.owner==owner))))
        db.flush()
    finally:db.info.pop("collection_sync",None)

# Only remembers completion of the idempotent legacy backfill. All responses
# still query current owner data, and before_flush captures every gameplay
# transaction. A new process/new DB or portable import runs the full backfill.
_backfilled=WeakKeyDictionary()
def ensure_synced(db,owner):
    engine=db.get_bind()
    owners=_backfilled.setdefault(engine,OrderedDict())
    if owner in owners:
        owners.move_to_end(owner);return
    sync_owner(db,owner);db.commit()
    owners[owner]=True
    if len(owners)>1024:owners.popitem(last=False)

def _owned(db,owner):
    return {e.id:e.data for e in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind=="gear"))}
def _history(db,owner):
    return [dict(e.data) for e in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==LOOT))]

@router.get("")
def gallery(db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        ensure_synced(db,a.id)
        record=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==DISCOVERY))
        discovered=record.data if record else blank_discovery()
        fa=Counter();ab=Counter();faction_cfg=read("factions")
        state=Character.state
        # The gallery needs only discovered ability IDs and faction assignment,
        # not biographies, equipment or full combat state for every character.
        chars=db.execute(select(state["faction_id"].as_string(),state["seed"].as_integer(),state["compatibility_version"].as_integer(),state["side"].as_string(),state["abilities"]).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False).execution_options(yield_per=250))
        for faction,seed,version,side,learned in chars:
            fa[faction_for({"faction_id":faction,"seed":seed,"compatibility_version":version,"side":side},faction_cfg)]+=1
            ab.update((learned or {}).keys())
        rules=read("gear_rules");definitions=equipment_types(rules)
        acquired={"type_id":{},"set_id":{}};current={"type_id":{},"set_id":{}}
        observed_slots=set();by_slot=Counter();history_count=0
        data=Entry.data
        def add(bucket,key,cat,image):
            row=bucket[key].setdefault(cat,[0,None]);row[0]+=1
            if row[1] is None and image:row[1]=image
        history=db.execute(select(data["type_id"].as_string(),data["set_id"].as_string(),data["slot"].as_string(),data["image"].as_string()).where(Entry.owner==a.id,Entry.kind==LOOT).execution_options(yield_per=250))
        for kind,set_id,slot,image in history:
            history_count+=1;add(acquired,"type_id",kind,image);add(acquired,"set_id",set_id,image);observed_slots.add((set_id,slot))
        own=db.execute(select(data["base_id"].as_string(),data["type_id"].as_string(),data["name"].as_string(),data["slot"].as_string(),data["set_id"].as_string(),data["image"].as_string()).where(Entry.owner==a.id,Entry.kind=="gear").execution_options(yield_per=250))
        for base,kind,name,slot,set_id,image in own:
            logical=type_key({"base_id":base,"type_id":kind,"name":name or "","slot":slot},rules,definitions)
            add(current,"type_id",logical,image);add(current,"set_id",set_id,image);by_slot[set_id,slot]+=1
        def aggregate(key,cat):
            seen,old_image=acquired[key].get(cat,(0,None));active,image=current[key].get(cat,(0,None))
            return {"owned":active,"discovered":bool(seen or active),"acquisitions":seen,"image":image or old_image}
        types=[{**v,**aggregate("type_id",k)} for k,v in definitions.items()]
        sets=[{"id":k,**v,**aggregate("set_id",k),"slots":[{"id":slot,"owned":by_slot[k,slot],"discovered":(k,slot) in observed_slots} for slot in rules["slots"]]} for k,v in rules["sets"].items()]
        factions=[{**v,"owned":fa[k],"discovered":k in discovered["factions"] or bool(fa[k])} for k,v in FACTIONS.items()]
        ability_rows=[{"id":k,"name":v["name"],"category":v["category"],"description":v.get("description",""),"owned":ab[k],"unlocked":k in discovered["unlocked"] or bool(ab[k]),"observed":k in discovered["observed"],"discovered":k in discovered["unlocked"] or k in discovered["observed"] or bool(ab[k])} for k,v in abilities().items()]
        out={"types":types,"sets":sets,"factions":factions,"abilities":ability_rows}
        return {**out,"completion":{k:{"discovered":sum(x["discovered"] for x in rows),"owned":sum(bool(x["owned"]) for x in rows),"total":len(rows)} for k,rows in out.items()},"history_count":history_count}

@router.get("/loot")
def loot(rarity:int|None=Query(None,ge=1,le=40),source:str="",set_id:str="",slot:str="",query:str="",page:int=Query(1,ge=1),limit:int=Query(30,ge=1,le=100),db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        ensure_synced(db,a.id)
        # Exact owner-local SQL predicates, total and window before materializing
        # records. Unicode search keeps Python casefold for legacy semantics.
        data=Entry.data
        base=select(Entry).where(Entry.owner==a.id,Entry.kind==LOOT)
        source_expr=func.coalesce(data["source"]["mode"].as_string(),"unknown")
        source_expr=func.coalesce(func.nullif(source_expr,""),"unknown")
        sources=sorted(db.scalars(base.with_only_columns(source_expr).distinct()))
        stmt=base
        if rarity:stmt=stmt.where(data["rarity"].as_integer()==rarity)
        if source:stmt=stmt.where(source_expr==source)
        if set_id:stmt=stmt.where(func.coalesce(func.nullif(data["set_id"].as_string(),""),"none")==set_id)
        if slot:stmt=stmt.where(data["slot"].as_string()==slot)
        ordered=stmt.order_by(func.coalesce(data["acquired"].as_float(),0).desc(),data["origin"].as_string().desc())
        skip=(page-1)*limit;end=skip+limit
        if query:
            q=query.casefold();rows=[];total=0
            for row in db.scalars(ordered.execution_options(yield_per=250)):
                if q not in row.data["name"].casefold():continue
                if skip<=total<end:rows.append(row)
                total+=1
        else:
            total=db.scalar(select(func.count()).select_from(stmt.subquery()))
            rows=db.scalars(ordered.offset(skip).limit(limit)).all()
        # Ownership is evaluated live, including an imported lineage, with
        # just the identifiers of current equipment (not the full inventory).
        own_rows=db.execute(select(Entry.id,Entry.data["collection_origin"].as_string()).where(Entry.owner==a.id,Entry.kind=="gear"))
        owned=set();owned_origins=set()
        for id,origin in own_rows:
            owned.add(id);owned_origins.add(origin if _id(origin) else id)
        found=[{**r.data,"owned":r.data["item_id"] in owned or r.data["origin"] in owned_origins} for r in rows]
        return {"items":found,"total":total,"sources":sources,"sets":[{"id":k,"name":v["name"]} for k,v in SETS.items()]}
