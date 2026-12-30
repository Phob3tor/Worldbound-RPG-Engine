import copy,secrets,time,json
from functools import wraps
from inspect import signature
from .gear_rules import gear_lock
from .faction_rules import FACTIONS,FACTION_IDS,faction_fields
from .progression import is_progression,require_sandbox
from .talents import reconcile as reconcile_talents,spend as spend_talent,view as talent_view
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select,func,or_
from .db import Account,Character,Media,get_db,uid,now
from .auth import account,public
from .content import classes,ranks,abilities,ATTRS,DAMAGE,read,settings,max_rank,max_level
from .rpg import foundation,local_bio,finalize,stats,slots,xp_needed,add_xp,promote,Biography,learn_abilities,compatible_class,ability_compatible,ability_available,freeze_ability_access
from .media import store_image
from .mock import portrait
import io
router=APIRouter(prefix="/api")
def _serialize_character_mutation(fn):
    # All Character.state writers and currency mutations share the gear lock.
    # Otherwise a concurrent training/promotion/identity edit could overwrite an
    # equipment snapshot just saved by the inventory, or lose balance updates.
    sig=signature(fn)
    @wraps(fn)
    def wrapped(*args,**kwargs):
        with gear_lock:
            bound=sig.bind_partial(*args,**kwargs)
            db=bound.arguments.get("db");a=bound.arguments.get("a")
            if db is not None and a is not None:db.refresh(a)
            return fn(*args,**kwargs)
    return wrapped

def own(db,id,owner,include_deleted=False):
    c=db.get(Character,id)
    if not c or c.owner!=owner or (c.deleted and not include_deleted):raise HTTPException(404,"Character not found")
    return c
def display(c,detail=True):
    s=c.state
    d={"id":c.id,"name":c.name,"rank":c.rank,"level":c.level,"archetype":c.archetype,"portrait":c.portrait,"favorite":c.favorite,"archived":c.archived,"deleted":c.deleted,"enemy":c.enemy,"created":c.created,"stats":stats(s),"gender":s["gender"],"age":s["age"],"original_rank":s["original_rank"],"origin":s["origin"],"alias":s["identity"].get("alias","")}
    from .mastery import view as mastery_view
    d["mastery"]=mastery_view(s);d["locked"]=bool(s.get("locked"));d.update(faction_fields(s))
    from .groupings import group_fields
    from .fame import view as fame_view
    d.update(group_fields(s));from .compatibility import state_class_allowed
    d["legacy_class"]=not state_class_allowed(s);f=fame_view(s)
    if f is not None:d["fame"]=f
    from .patrons import view as patron_view
    affinity=patron_view(s)
    if affinity is not None:d["patron"]=affinity
    d.update({k:s[k] for k in ("species","subtype","subtype_name","form","actual_age") if k in s})
    if detail:
        defs=abilities();d["eligible_abilities"]=[id for id,ab in defs.items() if ability_available(s,ab)]
        d["usable_abilities"]=[id for id in s["abilities"] if id in defs and ability_available(s,defs[id],allow_legacy=True)]
        d.update(state=s,max_level=ranks()[c.rank]["max_level"],xp_needed=xp_needed(c.level),next_stats=stats(s,level=min(c.level+1,ranks()[c.rank]["max_level"])),promotion_stats=stats(s,rank=min(max_rank(),c.rank+1)),slots=slots(s))
    return d
@router.get("/content")
def content(a:Account=Depends(account)):
    gear_rules=read("gear_rules",{})
    slots=gear_rules.get("slots",["armor","tool","accessory"])
    labels=gear_rules.get("slot_labels",{})
    world=read("world_rules",{})
    from .prompts import catalog_value
    scenes=[{"id":id,"name":id.replace("_"," ").title(),"description":description} for id,description in catalog_value("scenes").items()]
    from .groupings import definitions as group_defs
    from .progression import token_definitions
    from .gear_rules import slot_catalog,category_catalog
    from .fame import rules as fame_rules
    from .compatibility import matrix
    return {"patrons":read("patrons",{}),"compatibility_matrix":matrix(),"combat_resources":read("combat_resources",{}),"summons":read("summons",{}),"groupings":group_defs(),"character_rules":read("character_rules",{}),"token_definitions":token_definitions(),"fame":fame_rules(),"equipment_categories":category_catalog(),"ranks":list(ranks().values()),"classes":list(classes().values()),"factions":list(FACTIONS.values()),"abilities":list(abilities().values()),"appearance":read("appearance"),"equipment":read("equipment",[]),"statuses":read("status_effects",[]),"campaign":read("campaign",[]),"attributes":list(ATTRS),"damage_types":list(DAMAGE),"balancing":settings(),"species":read("species",{}),"scenes":scenes,"default_scene":world.get("default_scene",scenes[0]["id"] if scenes else ""),"equipment_slots":slot_catalog()}
@router.get("/characters")
def roster(q:str="",rank:int|None=None,original_rank:int|None=None,archetype:str="",gender:str="",origin:str="",favorite:bool=False,archived:bool=False,trash:bool=False,enemy:bool=False,sort:str="recent",page:int=Query(1,ge=1),limit:int=Query(48,ge=1,le=150),db=Depends(get_db),a:Account=Depends(account),exclude:str="",locked:bool=False,faction:str="",species:str="",group_dimension:str="",group_id:str="",groups:str=""):
    stmt=select(Character).where(Character.owner==a.id,Character.deleted==trash,Character.enemy==enemy)
    if not trash:stmt=stmt.where(Character.archived==archived)
    if q:stmt=stmt.where(or_(Character.name.ilike("%"+q[:100]+"%"),Character.state["identity"]["alias"].as_string().ilike("%"+q[:100]+"%")))
    if rank:stmt=stmt.where(Character.rank==rank)
    if original_rank:stmt=stmt.where(Character.state["original_rank"].as_integer()==original_rank)
    if archetype:stmt=stmt.where(Character.archetype==archetype)
    if gender:stmt=stmt.where(Character.state["gender"].as_string()==gender)
    if origin:stmt=stmt.where(Character.state["origin"].as_string()==origin)
    if favorite:stmt=stmt.where(Character.favorite==True)
    if locked:stmt=stmt.where(Character.state["locked"].as_boolean().is_(True))
    if species:
        if species not in {x["species"] for x in read("species",{}).values()}:raise HTTPException(422,"Unknown species")
        stmt=stmt.where(Character.state["species"].as_string()==species)
    if faction:
        if faction not in FACTIONS:raise HTTPException(422,"Unknown faction")
        if read("factions").get("assignment")=="explicit":
            if read("factions").get("legacy_seed_assignment"):
                version=Character.state["compatibility_version"].as_integer();seed=func.coalesce(Character.state["seed"].as_integer(),0);count=len(FACTION_IDS)
                stmt=stmt.where(or_((version.is_not(None)) & (Character.state["faction_id"].as_string()==faction),(or_(version.is_(None), Character.state["faction_id"].as_string().is_(None), ~Character.state["faction_id"].as_string().in_(FACTION_IDS))) & ((((seed%count)+count)%count)==FACTION_IDS.index(faction))))
            else:stmt=stmt.where(Character.state["faction_id"].as_string()==faction)
        else:
            seed=func.coalesce(Character.state["seed"].as_integer(),0);count=len(FACTION_IDS)
            stmt=stmt.where(((seed%count)+count)%count==FACTION_IDS.index(faction))
    lazy_filters={}
    if groups or group_dimension or group_id:
        from .groupings import definitions
        try:filters=json.loads(groups) if groups else {}
        except (ValueError,TypeError):raise HTTPException(422,"Invalid group filters")
        if not isinstance(filters,dict) or len(filters)>12:raise HTTPException(422,"Invalid group filters")
        if group_dimension or group_id:filters[group_dimension]=group_id
        for dim,gid in filters.items():
            d=next((x for x in definitions() if x["id"]==dim),None)
            if not d or gid not in {m["id"] for m in d["members"]}:raise HTTPException(422,"Unknown group filter")
            if dim=="faction":
                cfg=read("factions")
                if cfg.get("assignment")=="explicit":
                    col=Character.state["faction_id"].as_string()
                    if cfg.get("legacy_seed_assignment"):
                        version=Character.state["compatibility_version"].as_integer();seed=func.coalesce(Character.state["seed"].as_integer(),0);count=len(FACTION_IDS)
                        stmt=stmt.where(or_((version.is_not(None)) & (col==gid),or_(version.is_(None),col.is_(None),~col.in_(FACTION_IDS)) & ((((seed%count)+count)%count)==FACTION_IDS.index(gid))))
                    else:stmt=stmt.where(col==gid)
                else:
                    seed=func.coalesce(Character.state["seed"].as_integer(),0);count=len(FACTION_IDS)
                    stmt=stmt.where(((seed%count)+count)%count==FACTION_IDS.index(gid))
            else:
                # Older saves may not store this newly added axis yet. Use a
                # computed fallback only for missing values, before pagination.
                value=Character.state["groups"][dim].as_string()
                stmt=stmt.where(or_(value==gid,value.is_(None)));lazy_filters[dim]=gid
    # A team may contain at most five opposing recruits. Filter these before
    # counting and paging, so a page cannot look empty merely due to exclusions.
    excluded=[x for x in exclude.split(",")[:100] if x and len(x)<=64]
    if excluded:stmt=stmt.where(Character.id.not_in(excluded))
    offset=(page-1)*limit
    if lazy_filters:
        from .groupings import groups_for
        def accept(c):
            actual=groups_for(c.state);return all(actual.get(k)==v for k,v in lazy_filters.items())
    else:accept=lambda c:True
    if sort in ("power","power_asc"):
        # Power is derived from the current content pack, stats, equipment,
        # training, rank and level. Sort the *whole filtered roster* using the
        # authoritative calculation, not just the visible page or a stale DB value.
        all_rows=[c for c in db.scalars(stmt).all() if accept(c)]
        sign=-1 if sort=="power" else 1
        ordered=sorted(all_rows,key=lambda c:(sign*stats(c.state)["power"],c.id))
        total=len(ordered)
        rows=ordered[offset:offset+limit]
    else:
        total=db.scalar(select(func.count()).select_from(stmt.subquery()))
        sorts={
            "recent":Character.created.desc(),"oldest":Character.created.asc(),
            "name":Character.name.asc(),"name_desc":Character.name.desc(),
            "rank":Character.rank.desc(),"rank_asc":Character.rank.asc(),
            "level":Character.level.desc(),"level_asc":Character.level.asc(),
        }
        ordered=stmt.order_by(sorts.get(sort,Character.created.desc()),Character.id)
        if lazy_filters:
            matched=[c for c in db.scalars(ordered) if accept(c)];total=len(matched);rows=matched[offset:offset+limit]
        else:rows=db.scalars(ordered.offset(offset).limit(limit)).all()
    return {"total":total,"page":page,"limit":limit,"characters":[display(c,False) for c in rows]}
class Create(BaseModel):
    seed:int|None=Field(default=None,ge=0,le=2147483647)
    overrides:dict=Field(default_factory=dict)
    identity:dict|None=None
    portrait:str|None=None
    enemy:bool=False
@router.post("/characters")
def create(c:Create,db=Depends(get_db),a:Account=Depends(account)):
    if not c.enemy:require_sandbox(a)
    try:
        b=foundation(c.seed if c.seed is not None else secrets.randbelow(2147483648),"custom",c.overrides)
        s=finalize(b,c.identity or local_bio(b))
        if c.portrait:
            m=db.get(Media,c.portrait)
            if not m or m.owner!=a.id:raise ValueError("Invalid image")
        row=Character(owner=a.id,name=s["identity"]["first_name"]+" "+s["identity"]["last_name"],rank=s["rank"],archetype=s["archetype"],level=s["level"],state=s,portrait=c.portrait,enemy=c.enemy)
        db.add(row);db.commit();return display(row)
    except Exception as e:raise HTTPException(422,str(e))
@router.get("/characters/{id}")
def detail(id:str,db=Depends(get_db),a:Account=Depends(account)):return display(own(db,id,a.id,True))
class Edit(BaseModel):
    identity:dict|None=None
    appearance:dict|None=None
    portrait:str|None=None
    favorite:bool|None=None
    archived:bool|None=None
    locked:bool|None=None
    faction:str|None=None
    rank:int|None=Field(default=None,ge=1,le=12)
    level:int|None=Field(default=None,ge=1,le=1000)
    archetype:str|None=None
    aptitude:dict|None=None
    resistances:dict|None=None
    loadout:list[str]|None=None
    passives:list[str]|None=None
    ai_priority:str|None=None
@router.patch("/characters/{id}")
@_serialize_character_mutation
def edit(id:str,c:Edit,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state)
    if c.archived is True:
        from .expeditions import assert_available
        assert_available(db,a,[id])
        from .farming import assert_available as farm_available
        farm_available(db,a,[id])
    if not row.enemy and any(v is not None for v in (c.rank,c.level,c.archetype,c.aptitude,c.resistances)):require_sandbox(a)
    try:
        if c.identity is not None:s["identity"]=Biography.model_validate({**s["identity"],**c.identity}).model_dump();row.name=s["identity"]["first_name"]+" "+s["identity"]["last_name"]
        if c.appearance is not None:
            allowed={"gender","age","height",*read("appearance").keys()}
            definitions=read("species",{})
            profile=definitions.get(s.get("faction_id"),{})
            sub=next((x for x in profile.get("subtypes",[]) if x["id"]==s.get("subtype")),{})
            traits={**profile.get("appearance",{}),**sub.get("appearance",{}),**profile.get("form_overrides",{}).get(s.get("form"),{})}
            for k,v in c.appearance.items():
                if k in allowed:
                    if definitions and k=="supernatural_traits":
                        continue  # Species lore is assigned by the module.
                    if definitions and k in {"occult_marks","horns","wings","fangs","spectral_presence"}:
                        if v not in {x["value"] for x in traits.get(k,[{"value":"none"}])}:raise ValueError("Trait incompatible with faction/form: "+k)
                    if k=="age" and not 18<=int(v)<=100:raise ValueError("Adults only")
                    if k=="height" and not 120<=int(v)<=230:raise ValueError("Invalid height")
                    s[k]=int(v) if k in ("age","height") else str(v)[:150]
            if definitions and "age" in c.appearance:
                s["actual_age"]=s["age"] if profile.get("actual_age_max",100)<=100 else max(s["age"],s.get("actual_age",s["age"]))
        if c.portrait:
            m=db.get(Media,c.portrait)
            if not m or m.owner!=a.id:raise ValueError("Invalid image")
            row.portrait=m.id;s["private_art_manual"]=True;s.pop("private_art_current",None)
        if c.favorite is not None:row.favorite=c.favorite
        if c.archived is not None:row.archived=c.archived
        if c.locked is not None:s["locked"]=c.locked
        if c.faction is not None:s["faction"]=c.faction[:100]
        if c.ai_priority is not None:
            from .tactics import validate_priority
            s["ai_priority"]=validate_priority(c.ai_priority)
        if c.archetype is not None:
            if c.archetype not in classes():raise ValueError("Unknown class")
            if c.archetype!=s["archetype"] and not compatible_class(s.get("faction_id"),c.archetype,state=s):raise ValueError("Class is not compatible with this character's faction")
            from .compatibility import freeze
            freeze(s)
            if c.archetype!=s["archetype"]:
                # Changing class is a new choice, not a grandfathered old combination.
                # Previously learned skills stay recorded but cannot bypass another
                # class's present restrictions. Existing gear can be removed normally.
                s.pop("legacy_compatibility",None)
                s["legacy_ability_access"]=[]
                s["ability_access_version"]=read("combat_rules",{}).get("ability_access_version",1)
            row.archetype=s["archetype"]=c.archetype
            from .groupings import validate_state as validate_group_state
            validate_group_state(s)
        # Manual editing is explicit sandbox/character editor; history marks overrides.
        if c.rank is not None:
            if c.rank not in ranks():raise ValueError("Invalid rank for module")
            row.rank=s["rank"]=c.rank
        if c.level is not None:row.level=s["level"]=c.level
        if s["level"]>ranks()[s["rank"]]["max_level"]:raise ValueError("Level exceeds rank cap")
        if any(v is not None for v in (c.rank,c.level,c.archetype)):
            refunded=reconcile_talents(s)
            if refunded:s["history"].append({"type":"talents_reconciled","refunded":refunded,"at":now()})
        if c.aptitude is not None:
            if any(k not in ATTRS or not isinstance(v,(int,float)) or not 1<=v<=30 for k,v in c.aptitude.items()):raise ValueError("Aptitude 1–30 only")
            s["aptitude"].update(c.aptitude)
        if c.resistances is not None:
            if any(k not in DAMAGE or not isinstance(v,(int,float)) or not -.5<=v<=.65 for k,v in c.resistances.items()):raise ValueError("Resistance range -0.5 to 0.65")
            s["resistances"].update(c.resistances)
        if any(v is not None for v in (c.rank,c.level,c.aptitude,c.resistances)):s["history"].append({"type":"manual_edit","at":now()})
        learn_abilities(s)
        for key,arr,cap in (("loadout",c.loadout,slots(s)[0]),("passives",c.passives,slots(s)[1])):
            if arr is not None:
                ab=abilities()
                if len(arr)>cap or len(set(arr))!=len(arr) or any(x not in s["abilities"] or x not in ab or not ability_available(s,ab[x],allow_legacy=True) or (ab[x]["category"]=="passive")!=(key=="passives") for x in arr):raise ValueError("Invalid loadout")
                s[key]=arr
            else:s[key]=s[key][:cap]
        row.state=s;db.commit();return display(row)
    except ValueError as e:raise HTTPException(422,str(e))
class Remove(BaseModel):
    confirm:bool=False
    sale:bool=False
@router.post("/characters/{id}/remove")
@_serialize_character_mutation
def remove(id:str,b:Remove,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id)
    from .expeditions import assert_available
    assert_available(db,a,[id])
    from .farming import assert_available as farm_available
    farm_available(db,a,[id])
    if not b.confirm or row.favorite or row.state.get("locked"):raise HTTPException(409,"Confirm removal; unlock and unfavorite first")
    row.deleted=True;s=copy.deepcopy(row.state)
    # Sale credited once, permanently; restore repays points if possible.
    if b.sale and not (is_progression(a) and row.enemy):
        if is_progression(a) and db.scalar(select(func.count(Character.id)).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False,Character.id!=row.id))==0:
            if not any((a.recruit_tokens or {}).values()):raise HTTPException(409,"Keep at least one recruit or a recruitment token")
        credit=3*row.rank;a.points+=credit;s["sale_credit"]=credit;row.state=s
    db.commit();return {"ok":True,"points":a.points}
@router.post("/characters/{id}/restore")
@_serialize_character_mutation
def restore(id:str,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id,True)
    if row.deleted:
        s=copy.deepcopy(row.state);cost=s.pop("sale_credit",0)
        if a.points<cost:raise HTTPException(409,"Not enough points to reverse sale")
        a.points-=cost;row.deleted=False;row.state=s;db.commit()
    return display(row)
@router.post("/characters/{id}/purge")
def purge(id:str,b:Remove,db=Depends(get_db),a:Account=Depends(account)):
    from .gear import release_snapshot
    with gear_lock:
        row=own(db,id,a.id,True);db.refresh(row)
        if not b.confirm or not row.deleted or row.state.get("locked") or row.favorite:raise HTTPException(409,"Only confirmed trash entries can be permanently deleted")
        if is_progression(a) and not row.enemy and not any((a.recruit_tokens or {}).values()) and db.scalar(select(func.count(Character.id)).where(Character.owner==a.id,Character.enemy==False,Character.id!=row.id))==0:
            raise HTTPException(409,"Keep a recoverable recruit or recruitment token")
        for item in row.state.get("equipment",{}).values():release_snapshot(db,a.id,row.id,item)
        from .relationships import remove_character_relations
        remove_character_relations(db,a.id,row.id)
        from .equipment_presets import remove_character_presets
        remove_character_presets(db,a.id,row.id)
        db.delete(row);db.commit();return {"ok":True}
@router.post("/characters/{id}/promote")
@_serialize_character_mutation
def promotion(id:str,b:Remove,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state)
    if not b.confirm:raise HTTPException(409,"Confirm promotion")
    cost=0 if not is_progression(a) and a.settings.get("sandbox_free") else ranks()[row.rank]["promotion_cost"]
    if a.points<cost:raise HTTPException(409,"Not enough promotion points")
    try:promote(s)
    except ValueError as e:raise HTTPException(409,str(e))
    a.points-=cost;row.rank=s["rank"];row.state=s;db.commit();return display(row)
class Train(BaseModel):
    attr:str
    amount:int=Field(default=1,ge=1,le=10)
@router.post("/characters/{id}/train")
@_serialize_character_mutation
def train(id:str,b:Train,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state);p=settings()
    if b.attr not in ATTRS:raise HTTPException(422,"Unknown attribute")
    cost=p["training_cost"]*b.amount
    if a.training<cost or s["training"][b.attr]+b.amount>p["max_training_per_attribute"]:raise HTTPException(409,"Not enough training points or attribute cap reached")
    a.training-=cost;s["training"][b.attr]+=b.amount;s["history"].append({"type":"training","attr":b.attr,"amount":b.amount});row.state=s;db.commit();return display(row)
class Learn(BaseModel):
    ability:str
@router.post("/characters/{id}/learn")
@_serialize_character_mutation
def learn(id:str,b:Learn,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state);ab=abilities().get(b.ability)
    if not ab or ab["rank"]>row.rank or ab["level"]>row.level or not ability_compatible(s,ab):raise HTTPException(422,"Ability requirements not met")
    freeze_ability_access(s) # capture legacy IDs before recording a new ability
    old=s["abilities"].get(b.ability,0);cost=3+old*3
    if old>=ab.get("max_level",5) or old>=min(5,row.rank+1) or a.training<cost:raise HTTPException(409,"Ability cap or insufficient training points")
    a.training-=cost;s["abilities"][b.ability]=old+1;row.state=s;db.commit();return display(row)
@router.post("/examples")
def examples(db=Depends(get_db),a:Account=Depends(account)):
    require_sandbox(a)
    if db.scalar(select(func.count(Character.id)).where(Character.owner==a.id,Character.state["example"].as_boolean()==True)):raise HTTPException(409,"Examples already imported")
    ids=[];cl=list(classes())
    for i in range(30):
        b=foundation(24500+i,"custom",{"archetype":cl[i%len(cl)],"rank":1+i%max_rank()});s=finalize(b,local_bio(b));s["example"]=True
        image=portrait(b["seed"]);buf=io.BytesIO();image.save(buf,format="PNG");mid=store_image(db,a.id,buf.getvalue(),"example-avatar.png")
        c=Character(id=uid(),owner=a.id,name=s["identity"]["first_name"]+" "+s["identity"]["last_name"],rank=s["rank"],level=s["level"],archetype=s["archetype"],state=s,portrait=mid);db.add(c);ids.append(c.id)
    db.commit();return {"ids":ids}


@router.get("/characters/{id}/talents")
def get_talents(id:str,db=Depends(get_db),a:Account=Depends(account)):
    return talent_view(own(db,id,a.id,True).state,stats)

class TalentSpend(BaseModel):
    id:str=Field(min_length=1,max_length=100)

@router.post("/characters/{id}/talents/allocate")
@_serialize_character_mutation
def allocate_talent(id:str,b:TalentSpend,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);db.refresh(row)
    s=copy.deepcopy(row.state)
    try:rank=spend_talent(s,b.id)
    except ValueError as e:raise HTTPException(409,str(e))
    s["history"].append({"type":"talent","id":b.id,"rank":rank,"at":now()})
    row.state=s;db.commit()
    return {**display(row),"talents":talent_view(row.state,stats)}

@router.post("/characters/{id}/talents/refund")
@_serialize_character_mutation
def refund_talent(id:str,b:TalentSpend,db=Depends(get_db),a:Account=Depends(account)):
    from .talents import refund,refund_cost
    row=own(db,id,a.id);db.refresh(row);db.refresh(a);s=copy.deepcopy(row.state)
    try:
        cost=refund_cost();rank=refund(s,b.id)
        if a.training<cost:raise ValueError("Not enough training points for talent refund")
    except ValueError as e:raise HTTPException(409,str(e))
    a.training-=cost;s["history"].append({"type":"talent_refund","id":b.id,"rank":rank,"at":now()})
    row.state=s;db.commit()
    return {**display(row),"talents":talent_view(row.state,stats)}

@router.post("/characters/{id}/talents/reset")
@_serialize_character_mutation
def reset_talents(id:str,b:Remove,db=Depends(get_db),a:Account=Depends(account)):
    if not b.confirm:raise HTTPException(409,"Confirm talent reset")
    row=own(db,id,a.id);db.refresh(row);s=copy.deepcopy(row.state)
    from .talents import refund_cost
    try:cost=refund_cost() if s.get("talents") else 0
    except ValueError as e:raise HTTPException(409,str(e))
    db.refresh(a)
    if a.training<cost:raise HTTPException(409,"Not enough training points for talent refund")
    a.training-=cost
    old=s.pop("talents",{})
    if old:s["history"].append({"type":"talent_reset","previous":old,"at":now()})
    row.state=s;db.commit()
    return {**display(row),"talents":talent_view(row.state,stats)}
