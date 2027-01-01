import copy,secrets,time,json
from functools import wraps
from inspect import signature
from typing import Annotated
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
def _display_for_account(c,db,a):
    d=display(c)
    from .custom_combat_rules import account_progression,scale
    policy=account_progression(a)
    if not policy:return d
    from .settlement import effect,duration_with_discount
    cost=settings()["training_cost"];discount=effect(db,a,"training_cost")
    if discount:cost=duration_with_discount(cost,discount)
    factor=policy["training_cost"];st=c.state
    d["custom_costs"]={"promotion":scale(ranks()[c.rank]["promotion_cost"],factor),
        "training_per_attribute":scale(cost,factor),
        "learn":{id:scale(3+st.get("abilities",{}).get(id,0)*3,factor) for id in abilities()}}
    return d

def display(c,detail=True,related=None):
    s=c.state
    from .individualization import overview as individualization_overview
    d={"individualization":individualization_overview(s),"id":c.id,"name":c.name,"rank":c.rank,"level":c.level,"archetype":c.archetype,"portrait":c.portrait,"favorite":c.favorite,"archived":c.archived,"deleted":c.deleted,"enemy":c.enemy,"created":c.created,"stats":stats(s),"gender":s["gender"],"age":s["age"],"original_rank":s["original_rank"],"origin":s["origin"],"alias":s["identity"].get("alias","")}
    from .age_distribution import config as age_config,metadata as age_metadata
    if age_config():d["age_metadata"]=age_metadata(s)
    from .identity_rules import view as hero_identity_view,enabled as identity_enabled
    if identity_enabled():d["thematic_identity"]=hero_identity_view(s)
    from .mastery import view as mastery_view
    d["mastery"]=mastery_view(s);
    from .scholarly_academy import snapshot as academy_snapshot
    academy=academy_snapshot(c) if related is None else related[0].get(c.id)
    if academy is not None:d["academy_effects"]=academy
    from .discovery_museum import snapshot as artifact_snapshot
    effects=artifact_snapshot(c) if related is None else related[1].get(c.id)
    if effects is not None:d["artifact_effects"]=effects
    from .implants import implant_effects
    cyberware=implant_effects(s)
    if cyberware is not None:d["implant_effects"]=cyberware
    d["locked"]=bool(s.get("locked"));d.update(faction_fields(s))
    from .groupings import group_fields
    from .fame import view as fame_view
    d.update(group_fields(s));from .compatibility import state_class_allowed
    d["legacy_class"]=not state_class_allowed(s);f=fame_view(s)
    if f is not None:d["fame"]=f
    from .patrons import view as patron_view
    affinity=patron_view(s)
    if affinity is not None:d["patron"]=affinity
    from .frontier_systems import binding_view
    themed=binding_view(s)
    if themed is not None:d["frontier"]=themed
    from .narrative_identity import view as narrative_view
    lore=narrative_view(s)
    if lore is not None:d["narrative_identity"]=lore
    from .agent_identity import view as agent_view
    dossier=agent_view(s,detail=detail)
    if dossier is not None:d["agent_dossier"]=dossier
    from .career_identity import view as career_view
    employee=career_view(s,detail=detail,entity_id=c.id)
    if employee is not None:d["employee_dossier"]=employee
    from .intellectual_identity import view as intellectual_view
    intellect=intellectual_view(s,detail=detail)
    if intellect is not None:d["intellectual_dossier"]=intellect
    from .personal_background import view as personal_view
    personal=personal_view(s,detail=detail)
    if personal is not None:d["personal_dossier"]=personal
    from .expedition_identity import view as expedition_view
    expedition=expedition_view(s,detail=detail)
    if expedition is not None:d["expedition_dossier"]=expedition
    from .broadcast_identity import view as broadcast_view
    broadcast=broadcast_view(s,detail=detail)
    if broadcast is not None:d["broadcast_dossier"]=broadcast
    from .carnival_identity import view as carnival_view
    carnival=carnival_view(s,detail=detail)
    if carnival is not None:d["carnival_dossier"]=carnival
    from .neon_identity import view as neon_view
    neon=neon_view(s,detail=detail)
    if neon is not None:d["neon_dossier"]=neon
    d.update({k:s[k] for k in ("species","subtype","subtype_name","form","actual_age") if k in s})
    from .anatomy import facts as anatomy_facts
    d.update(anatomy_facts(s))
    if d.get("origin_habitat_id"):d["origin"]=d["origin_habitat_id"]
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
    from .individualization import catalog as individualization_catalog
    from .identity_rules import catalog as identity_catalog
    from .anatomy import catalog as anatomy_catalog
    from .development import catalog as development_catalog
    from .frontier_systems import catalog as frontier_catalog
    from .narrative_identity import config as narrative_config
    from .compatibility import _peek
    names_cfg=_peek("names",{})
    from .agent_identity import catalog as agent_catalog
    from .career_identity import catalog as career_catalog
    from .intellectual_identity import catalog as intellectual_catalog
    from .personal_background import catalog as personal_catalog
    from .expedition_identity import catalog as expedition_catalog
    return {"expedition_identity":expedition_catalog(),"personal_background":personal_catalog(),"debate_enabled":bool(read("combat_rules",{}).get("debate")),"intellectual_identity":intellectual_catalog(),"negotiation_enabled":bool(read("combat_rules",{}).get("operations",{}).get("negotiation",{}).get("enabled")),"operation_enabled":bool(read("combat_rules",{}).get("operations")),"career_identity":career_catalog(),"agent_identity":agent_catalog(),"narrative_identity_enabled":bool(narrative_config()),"name_pool_modes":{id:p.get("name_mode",names_cfg.get("name_mode","pair")) for id,p in names_cfg.get("pools",{}).items() if p.get("name_mode")},"frontier_systems":frontier_catalog(),"duels":world.get("duels",{}),"time_states":world.get("time_states",{}),"development":development_catalog(),"sexless":bool(names_cfg.get("sexless")),"anatomy":anatomy_catalog(),"name_mode":names_cfg.get("name_mode","pair"),"environment_enabled":bool(read("hazards",{}).get("definitions")),"awakening_enabled":bool(read("awakening",{}).get("enabled",False)),"chronicle_enabled":bool(read("chronicle",{}).get("enabled",False)),"individualization":individualization_catalog(),"identity_rules":identity_catalog(),"patrons":read("patrons",{}),"compatibility_matrix":matrix(),"combat_resources":read("combat_resources",{}),"summons":read("summons",{}),"groupings":group_defs(),"character_rules":read("character_rules",{}),"token_definitions":token_definitions(),"fame":fame_rules(),"equipment_categories":category_catalog(),"ranks":list(ranks().values()),"classes":list(classes().values()),"factions":list(FACTIONS.values()),"abilities":list(abilities().values()),"appearance":read("appearance"),"equipment":read("equipment",[]),"statuses":read("status_effects",[]),"campaign":read("campaign",[]),"attributes":list(ATTRS),"damage_types":list(DAMAGE),"balancing":settings(),"species":read("species",{}),"scenes":scenes,"default_scene":world.get("default_scene",scenes[0]["id"] if scenes else ""),"equipment_slots":slot_catalog()}
@router.get("/characters")
def roster(q:str="",rank:int|None=None,original_rank:int|None=None,archetype:str="",gender:str="",origin:str="",favorite:bool=False,archived:bool=False,trash:bool=False,enemy:bool=False,sort:str="recent",page:int=Query(1,ge=1),limit:int=Query(48,ge=1,le=150),db=Depends(get_db),a:Account=Depends(account),exclude:str="",locked:bool=False,faction:str="",species:str="",group_dimension:str="",group_id:str="",groups:str="",trait:str="",potential_min:str="",subtype:str="",taxon:str="",anatomy:str="",size:str="",movement:str="",habitat:str="",variant_kind:str="",binding:str="",standing_axis:str="",standing_min:int=Query(0,ge=0,le=100),form:str="",alternate_form:str="",cover:str="",career_stage:Annotated[int|None,Query(ge=0,le=39)]=None,view:str="card",equipment_state:str="",training_ready:bool=False):
    if view not in ("card","compact"):raise HTTPException(422,"Unknown roster view")
    stmt=select(Character).where(Character.owner==a.id,Character.deleted==trash,Character.enemy==enemy)
    if not trash:stmt=stmt.where(Character.archived==archived)
    if q:
        from .career_identity import config as career_config
        matches=[Character.name.ilike("%"+q[:100]+"%"),Character.state["identity"]["alias"].as_string().ilike("%"+q[:100]+"%")]
        if career_config():matches.append(Character.state["employee_dossier"]["employee_number"].as_string().ilike("%"+q[:100]+"%"))
        stmt=stmt.where(or_(*matches))
    if career_stage is not None:
        from .career_identity import config as career_config
        cfg=career_config()
        if not cfg or career_stage>=len(cfg["career_stages"]):raise HTTPException(422,"Unknown career stage")
        stmt=stmt.where(func.coalesce(Character.state["employee_dossier"]["career_stage"].as_integer(),0)==career_stage)
    if rank:stmt=stmt.where(Character.rank==rank)
    if original_rank:stmt=stmt.where(Character.state["original_rank"].as_integer()==original_rank)
    if archetype:stmt=stmt.where(Character.archetype==archetype)
    if gender:stmt=stmt.where(Character.state["gender"].as_string()==gender)
    if binding or standing_axis:
        from .frontier_systems import enabled as frontier_enabled,_index
        if not frontier_enabled():raise HTTPException(422,"Standing or binding filters unavailable")
        if binding:
            if binding=="none":stmt=stmt.where(Character.state["binding"]["id"].as_string().is_(None))
            elif binding not in _index("bindings"):raise HTTPException(422,"Unknown binding")
            else:stmt=stmt.where(Character.state["binding"]["id"].as_string()==binding)
        if standing_axis:
            if standing_axis not in _index("standing"):raise HTTPException(422,"Unknown standing axis")
            stmt=stmt.where(func.coalesce(Character.state["standing"][standing_axis].as_integer(),0)>=standing_min)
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
    if cover:
        from .agent_identity import config as agent_config
        cfg=agent_config()
        if not cfg or cover not in {x["id"] for x in cfg["covers"]}:raise HTTPException(422,"Unknown cover identity")
        stmt=stmt.where(Character.state["agent_dossier"]["active_cover"].as_string()==cover)
    if form or alternate_form:
        from .narrative_identity import config as narrative_config
        forms={f["value"] for p in read("species",{}).values() for sub in p.get("subtypes",[]) for f in sub.get("forms",[])}
        if form:
            if form not in forms:raise HTTPException(422,"Unknown primary form")
            stmt=stmt.where(Character.state["form"].as_string()==form)
        if alternate_form:
            if not narrative_config() or (alternate_form not in forms and alternate_form!="none"):raise HTTPException(422,"Unknown alternate form")
            col=Character.state["narrative_identity"]["alternative_form"].as_string()
            stmt=stmt.where(col.is_(None) if alternate_form=="none" else col==alternate_form)
    if any((subtype,taxon,anatomy,size,movement,habitat,variant_kind)):
        from .anatomy import config as anatomy_cfg,known_requirements
        cfg=anatomy_cfg();profiles=read("species",{})
        variants=[v for p in profiles.values() for v in p.get("subtypes",[])]
        if subtype and subtype not in {v["id"] for v in variants}:raise HTTPException(422,"Unknown subtype")
        if any((taxon,anatomy,size,movement,habitat,variant_kind)):
            if not cfg:raise HTTPException(422,"Anatomy filters are not enabled")
            known=known_requirements({"anatomy":cfg,"species":profiles})
            for value,key in ((taxon,"taxa"),(anatomy,"anatomies"),(size,"sizes"),(movement,"movements"),(habitat,"habitats")):
                if value and value not in known[key]:raise HTTPException(422,"Unknown anatomy filter "+key)
            if variant_kind and variant_kind not in ("species","subspecies","breed","form"):raise HTTPException(422,"Unknown variant kind")
            ids=[v["id"] for v in variants if (not subtype or subtype==v["id"]) and (not taxon or taxon==v["taxon_id"])
                 and (not anatomy or anatomy==v["anatomy_id"]) and (not size or size==v["size_id"]) and (not movement or movement in v["movement_ids"])
                 and (not habitat or habitat in v["habitat_ids"]) and (not variant_kind or variant_kind==v["variant_kind"])]
            stmt=stmt.where(Character.state["subtype"].as_string().in_(ids))
        elif subtype:stmt=stmt.where(Character.state["subtype"].as_string()==subtype)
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
    if equipment_state:
        if equipment_state not in ("equipped","unequipped"):raise HTTPException(422,"Unknown equipment state")
        from sqlalchemy import exists
        equipment=func.json_each(Character.state,"$.equipment").table_valued("key","value").alias("equipment_items")
        present=exists(select(1).select_from(equipment).where(equipment.c.value.is_not(None)))
        stmt=stmt.where(present if equipment_state=="equipped" else ~present)
    if training_ready:
        from .settlement import effect,duration_with_discount
        from .custom_combat_rules import account_cost
        p=settings();cost=p["training_cost"];discount=effect(db,a,"training_cost")
        if discount:cost=duration_with_discount(cost,discount)
        cost=account_cost(a,"training_cost",cost)
        if a.training<cost:stmt=stmt.where(Character.id=="")
        else:stmt=stmt.where(or_(*(func.coalesce(Character.state["training"][attr].as_integer(),0)<p["max_training_per_attribute"] for attr in ATTRS)))
    offset=(page-1)*limit
    from .individualization import GRADES,average_score,trait_views,definitions as trait_definitions,config as individualization_config
    individual_cfg=individualization_config()
    if trait and (not individual_cfg["traits_enabled"] or trait not in trait_definitions(individual_cfg)):raise HTTPException(422,"Unknown or disabled trait")
    if potential_min and (not individual_cfg["potential_enabled"] or potential_min not in GRADES):raise HTTPException(422,"Unknown or disabled potential grade")
    def accept(c):
        if lazy_filters:
            from .groupings import groups_for
            actual=groups_for(c.state)
            if not all(actual.get(k)==v for k,v in lazy_filters.items()):return False
        if trait and not any(x["id"]==trait and x["active"] for x in trait_views(c.state,individual_cfg)):return False
        if potential_min and int(average_score(c.state,individual_cfg)+.5)<GRADES.index(potential_min):return False
        return True
    filtered=bool(lazy_filters or trait or potential_min)
    if sort in ("power","power_asc","potential","potential_asc"):
        # Derived values remain live and exact. Stream rows and retain just
        # the requested sorted window instead of every full character state.
        import heapq
        sign=-1 if sort in ("power","potential") else 1
        score= (lambda c:average_score(c.state,individual_cfg)) if sort in ("potential","potential_asc") else (lambda c:stats(c.state)["power"])
        total=0
        def matches():
            nonlocal total
            for c in db.scalars(stmt.execution_options(yield_per=150)):
                if accept(c):total+=1;yield c
        rows=heapq.nsmallest(offset+limit,matches(),key=lambda c:(sign*score(c),c.id))[offset:offset+limit]
    else:
        sorts={
            "recent":Character.created.desc(),"oldest":Character.created.asc(),
            "name":Character.name.asc(),"name_desc":Character.name.desc(),
            "rank":Character.rank.desc(),"rank_asc":Character.rank.asc(),
            "level":Character.level.desc(),"level_asc":Character.level.asc(),
        }
        ordered=stmt.order_by(sorts.get(sort,Character.created.desc()),Character.id)
        if filtered:
            total=0;rows=[]
            for c in db.scalars(ordered.execution_options(yield_per=150)):
                if accept(c):
                    if offset<=total<offset+limit:rows.append(c)
                    total+=1
        else:
            total=db.scalar(select(func.count()).select_from(stmt.subquery()))
            if view=="compact":
                from sqlalchemy.orm import load_only
                ordered=ordered.options(load_only(Character.id,Character.name,Character.rank,Character.level,Character.archetype,Character.portrait,Character.favorite,Character.archived,Character.enemy,Character.deleted,Character.created))
            rows=db.scalars(ordered.offset(offset).limit(limit)).all()
    def compact(c):
        return {k:getattr(c,k) for k in ("id","name","rank","level","archetype","portrait","favorite","archived","deleted","enemy","created")}
    if view=="compact":cards=[compact(c) for c in rows]
    else:
        from .scholarly_academy import snapshots as academy_snapshots
        from .discovery_museum import snapshots as artifact_snapshots
        related=(academy_snapshots(db,a,rows),artifact_snapshots(db,a,rows))
        cards=[display(c,False,related) for c in rows]
    return {"total":total,"page":page,"limit":limit,"characters":cards}

class Create(BaseModel):
    seed:int|None=Field(default=None,ge=0,le=2147483647)
    overrides:dict=Field(default_factory=dict)
    identity:dict|None=None
    portrait:str|None=None
    enemy:bool=False
@router.post("/characters")
@_serialize_character_mutation
def create(c:Create,db=Depends(get_db),a:Account=Depends(account)):
    if not c.enemy:require_sandbox(a)
    try:
        b=foundation(c.seed if c.seed is not None else secrets.randbelow(2147483648),"custom",c.overrides)
        from .names import name_mode
        from .career_identity import config as career_config,bind_number
        new_id=uid();bind_number(b,new_id)
        from .intellectual_identity import config as intellectual_config
        from .personal_background import config as personal_config
        from .expedition_identity import config as expedition_config
        from .broadcast_identity import config as broadcast_config
        from .carnival_identity import config as carnival_config
        from .neon_identity import config as neon_config
        if not c.identity and (name_mode(b)=="mononym" or career_config() or intellectual_config() or personal_config() or expedition_config() or broadcast_config() or carnival_config() or neon_config()):
            from .names import choose_name
            from .jobs import reserved_names
            b["assigned_name"]=choose_name(b,reserved_names(db,a.id))
        from .identity_rules import allocate_alias
        allocate_alias(db,a.id,b,requested=(c.identity or {}).get("alias") or None)
        s=finalize(b,c.identity or local_bio(b))
        if c.portrait:
            m=db.get(Media,c.portrait)
            if not m or m.owner!=a.id:raise ValueError("Invalid image")
            from .identity_rules import enabled as identity_enabled
            if identity_enabled():s["private_art_manual"]=True
        row=Character(id=new_id,owner=a.id,name=(s["identity"]["first_name"]+" "+s["identity"]["last_name"]).strip(),rank=s["rank"],archetype=s["archetype"],level=s["level"],state=s,portrait=c.portrait,enemy=c.enemy)
        db.add(row)
        if not c.enemy:
            from .frontier_systems import record_character
            record_character(a,s)
        db.commit();return _display_for_account(row,db,a)
    except Exception as e:raise HTTPException(422,str(e))
@router.get("/characters/{id}")
def detail(id:str,db=Depends(get_db),a:Account=Depends(account)):return _display_for_account(own(db,id,a.id,True),db,a)

class Individualize(BaseModel):
    confirm:bool=False
@router.post("/characters/{id}/individualize")
@_serialize_character_mutation
def individualize(id:str,b:Individualize,db=Depends(get_db),a:Account=Depends(account)):
    from .individualization import assign as assign_individualization
    from .expeditions import busy_members
    row=own(db,id,a.id);db.refresh(row)
    if not b.confirm:raise HTTPException(409,"Confirm one-time individualization; this may change derived combat stats and future growth.")
    if row.enemy:raise HTTPException(409,"Only owned recruits may be individualized")
    if row.id in busy_members(db,a):raise HTTPException(409,"Finish the recruit's active battle, expedition or farming run first")
    state=copy.deepcopy(row.state)
    if not assign_individualization(state):raise HTTPException(409,"Individualization already assigned or disabled in this module")
    state["individualized_at"]=now()
    state.setdefault("history",[]).append({"type":"individualization","at":state["individualized_at"]})
    row.state=state;db.commit();return _display_for_account(row,db,a)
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
        if c.identity is not None:
            from .identity_rules import allocate_alias,enabled as identity_enabled
            revised=Biography.model_validate({**s["identity"],**c.identity}).model_dump()
            from .names import validate_identity_name
            validate_identity_name(s,revised)
            if identity_enabled() and "alias" in c.identity and revised.get("alias")!=s["identity"].get("alias"):
                allocate_alias(db,a.id,s,requested=revised.get("alias",""),exclude_character=row.id)
                from .rpg import restrict_generated_alias
                revised=restrict_generated_alias(s,{**revised,"alias":s["identity"].get("alias","")})
            s["identity"]=revised;row.name=(s["identity"]["first_name"]+" "+s["identity"]["last_name"]).strip()
        if c.appearance is not None:
            allowed={"gender","age","height",*read("appearance").keys()}
            if read("names",{}).get("sexless"):allowed-={"gender","age","height"}
            definitions=read("species",{})
            profile=definitions.get(s.get("faction_id"),{})
            sub=next((x for x in profile.get("subtypes",[]) if x["id"]==s.get("subtype")),{})
            traits={**profile.get("appearance",{}),**sub.get("appearance",{}),**profile.get("form_overrides",{}).get(s.get("form"),{})}
            for k,v in c.appearance.items():
                if k in allowed:
                    if k=="origin":
                        from .anatomy import facts as anatomy_facts
                        from .narrative_identity import canonical_origin as narrative_origin
                        from .intellectual_identity import canonical_origin as intellectual_origin
                        from .personal_background import canonical_origin as personal_origin
                        from .expedition_identity import canonical_origin as expedition_origin
                        canonical_origin=narrative_origin(s) or intellectual_origin(s) or personal_origin(s) or expedition_origin(s) or anatomy_facts(s).get("origin_habitat_id")
                        if canonical_origin:
                            s["origin"]=canonical_origin
                            continue  # ecological provenance is authored, not portrait text
                    if definitions and k=="supernatural_traits":
                        continue  # Species lore is assigned by the module.
                    if definitions and k in {"occult_marks","horns","wings","fangs","spectral_presence"}:
                        if v not in {x["value"] for x in traits.get(k,[{"value":"none"}])}:raise ValueError("Trait incompatible with faction/form: "+k)
                    if k=="gender" and set(profile.get("gender_weights",{}))=={"unspecified"}:
                        s["gender"]="unspecified";continue
                    if k=="age" and not 18<=int(v)<=100:raise ValueError("Adults only")
                    if k=="height" and not 120<=int(v)<=230:raise ValueError("Invalid height")
                    s[k]=int(v) if k in ("age","height") else str(v)[:150]
            if definitions and "age" in c.appearance:
                from .age_distribution import resolve as resolve_age
                demographic=resolve_age(s)
                same_age=profile.get("actual_age_max",100)<=100 or (demographic['configured'] and demographic['mode']=='humanlike' and demographic['actual_max']<=100)
                s["actual_age"]=s["age"] if same_age else max(s["age"],s.get("actual_age",s["age"]))
                from .broadcast_identity import refresh_age
                refresh_age(s)
                from .carnival_identity import refresh_age as refresh_carnival_age
                refresh_carnival_age(s)
                from .neon_identity import refresh_age as refresh_neon_age
                refresh_neon_age(s)
        if c.portrait:
            m=db.get(Media,c.portrait)
            if not m or m.owner!=a.id:raise ValueError("Invalid image")
            from .identity_rules import enabled as identity_enabled
            if identity_enabled():
                from .private_art import _apply
                row.state=s;_apply(row,"private_character",{"id":m.id,"metadata":{},"manual":True,"created":now()});s=copy.deepcopy(row.state)
            else:row.portrait=m.id;s["private_art_manual"]=True;s.pop("private_art_current",None)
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
            from .development import reconcile as reconcile_development
            reconcile_development(s)
            from .frontier_systems import validate_state as validate_frontier_state
            validate_frontier_state(s)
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
        from .implants import ensure_capacity
        ensure_capacity(s)
        row.state=s;db.commit();return _display_for_account(row,db,a)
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
    return _display_for_account(row,db,a)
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
        from .development import remove_member
        remove_member(db,a.id,row.id)
        from .equipment_presets import remove_character_presets
        remove_character_presets(db,a.id,row.id)
        from .implants import detach_character
        detach_character(db,a,row)
        db.delete(row);db.commit();return {"ok":True}
@router.post("/characters/{id}/promote")
@_serialize_character_mutation
def promotion(id:str,b:Remove,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state)
    if not b.confirm:raise HTTPException(409,"Confirm promotion")
    cost=0 if not is_progression(a) and a.settings.get("sandbox_free") else ranks()[row.rank]["promotion_cost"]
    from .custom_combat_rules import account_cost
    cost=account_cost(a,"training_cost",cost)
    if a.points<cost:raise HTTPException(409,"Not enough promotion points")
    try:promote(s)
    except ValueError as e:raise HTTPException(409,str(e))
    from .chronicle import record as record_chronicle
    record_chronicle(s,"rank_advanced",key=f'rank:{s["rank"]}',details={"rank":s["rank"]})
    a.points-=cost;row.rank=s["rank"];row.state=s;db.commit();return _display_for_account(row,db,a)
class Train(BaseModel):
    attr:str
    amount:int=Field(default=1,ge=1,le=10)
@router.post("/characters/{id}/train")
@_serialize_character_mutation
def train(id:str,b:Train,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state);p=settings()
    if b.attr not in ATTRS:raise HTTPException(422,"Unknown attribute")
    from .settlement import effect,duration_with_discount
    cost=p["training_cost"]*b.amount;discount=effect(db,a,"training_cost")
    if discount:cost=duration_with_discount(cost,discount)
    from .custom_combat_rules import account_cost
    cost=account_cost(a,"training_cost",cost)
    if a.training<cost or s["training"][b.attr]+b.amount>p["max_training_per_attribute"]:raise HTTPException(409,"Not enough training points or attribute cap reached")
    a.training-=cost;s["training"][b.attr]+=b.amount;s["history"].append({"type":"training","attr":b.attr,"amount":b.amount});row.state=s;db.commit();return _display_for_account(row,db,a)
class Learn(BaseModel):
    ability:str
@router.post("/characters/{id}/learn")
@_serialize_character_mutation
def learn(id:str,b:Learn,db=Depends(get_db),a:Account=Depends(account)):
    row=own(db,id,a.id);s=copy.deepcopy(row.state);ab=abilities().get(b.ability)
    if not ab or ab["rank"]>row.rank or ab["level"]>row.level or not ability_compatible(s,ab):raise HTTPException(422,"Ability requirements not met")
    freeze_ability_access(s) # capture legacy IDs before recording a new ability
    old=s["abilities"].get(b.ability,0);cost=3+old*3
    from .custom_combat_rules import account_cost
    cost=account_cost(a,"training_cost",cost)
    if old>=ab.get("max_level",5) or old>=min(5,row.rank+1) or a.training<cost:raise HTTPException(409,"Ability cap or insufficient training points")
    a.training-=cost;s["abilities"][b.ability]=old+1
    if old+1>=ab.get("max_level",5):
        from .chronicle import record as record_chronicle
        record_chronicle(s,"ability_mastered",key=b.ability,details={"ability":ab["name"],"ability_id":b.ability})
    row.state=s;db.commit();return _display_for_account(row,db,a)
@router.post("/examples")
@_serialize_character_mutation
def examples(db=Depends(get_db),a:Account=Depends(account)):
    require_sandbox(a)
    if db.scalar(select(func.count(Character.id)).where(Character.owner==a.id,Character.state["example"].as_boolean()==True)):raise HTTPException(409,"Examples already imported")
    ids=[];cl=list(classes())
    from .identity_rules import enabled as identity_enabled,reserved_aliases,allocate_alias
    used_aliases=reserved_aliases(db,a.id) if identity_enabled() else set()
    from .career_identity import bind_number,config as career_config
    from .names import choose_name
    from .jobs import reserved_names
    from .intellectual_identity import config as intellectual_config
    from .personal_background import config as personal_config
    from .expedition_identity import config as expedition_config
    from .broadcast_identity import config as broadcast_config
    from .carnival_identity import config as carnival_config
    from .neon_identity import config as neon_config
    uses_local_names=bool(career_config() or intellectual_config() or personal_config() or expedition_config() or broadcast_config() or carnival_config() or neon_config())
    used_names=reserved_names(db,a.id) if uses_local_names else set()
    for i in range(30):
        new_id=uid()
        b=foundation(24500+i,"custom",{"archetype":cl[i%len(cl)],"rank":1+i%max_rank()});bind_number(b,new_id)
        if uses_local_names:b["assigned_name"]=choose_name(b,used_names)
        allocate_alias(db,a.id,b,used_aliases);s=finalize(b,local_bio(b));s["example"]=True
        image=portrait(b["seed"]);buf=io.BytesIO();image.save(buf,format="PNG");mid=store_image(db,a.id,buf.getvalue(),"example-avatar.png")
        c=Character(id=new_id,owner=a.id,name=(s["identity"]["first_name"]+" "+s["identity"]["last_name"]).strip(),rank=s["rank"],level=s["level"],archetype=s["archetype"],state=s,portrait=mid);db.add(c);ids.append(c.id)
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
    from .awakening import milestone_for
    milestone=milestone_for(b.id)
    if milestone:
        from .chronicle import record as record_chronicle
        record_chronicle(s,"awakening",key=b.id,details=milestone)
    row.state=s;db.commit()
    return {**_display_for_account(row,db,a),"talents":talent_view(row.state,stats)}

@router.post("/characters/{id}/talents/refund")
@_serialize_character_mutation
def refund_talent(id:str,b:TalentSpend,db=Depends(get_db),a:Account=Depends(account)):
    from .talents import refund,refund_cost
    row=own(db,id,a.id);db.refresh(row);db.refresh(a);s=copy.deepcopy(row.state)
    try:
        cost=refund_cost();rank=refund(s,b.id)
        from .implants import ensure_capacity
        ensure_capacity(s)
        if a.training<cost:raise ValueError("Not enough training points for talent refund")
    except ValueError as e:raise HTTPException(409,str(e))
    a.training-=cost;s["history"].append({"type":"talent_refund","id":b.id,"rank":rank,"at":now()})
    row.state=s;db.commit()
    return {**_display_for_account(row,db,a),"talents":talent_view(row.state,stats)}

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
    from .implants import ensure_capacity
    try:ensure_capacity(s)
    except ValueError as e:raise HTTPException(409,str(e))
    if old:s["history"].append({"type":"talent_reset","previous":old,"at":now()})
    row.state=s;db.commit()
    return {**_display_for_account(row,db,a),"talents":talent_view(row.state,stats)}

class CoverSelection(BaseModel):
    cover_id:str=Field(min_length=1,max_length=64)

@router.post("/characters/{id}/cover/unlock")
@_serialize_character_mutation
def unlock_character_cover(id:str,b:CoverSelection,db=Depends(get_db),a:Account=Depends(account)):
    from .agent_identity import unlock
    from .expeditions import busy_members
    row=own(db,id,a.id)
    if row.enemy or row.archived:raise HTTPException(409,"Choose an active owned recruit")
    if row.id in busy_members(db,a):raise HTTPException(409,"Finish the recruit's active encounter or assignment first")
    st=copy.deepcopy(row.state)
    try:changed=unlock(st,b.cover_id)
    except ValueError as exc:raise HTTPException(422,str(exc))
    if changed:st.setdefault("history",[]).append({"type":"cover_unlocked","cover":b.cover_id,"at":now()})
    row.state=st;db.commit();return _display_for_account(row,db,a)

@router.post("/characters/{id}/cover/select")
@_serialize_character_mutation
def select_character_cover(id:str,b:CoverSelection,db=Depends(get_db),a:Account=Depends(account)):
    from .agent_identity import select_cover
    from .expeditions import busy_members
    row=own(db,id,a.id)
    if row.enemy or row.archived:raise HTTPException(409,"Choose an active owned recruit")
    if row.id in busy_members(db,a):raise HTTPException(409,"Finish the recruit's active encounter or assignment first")
    st=copy.deepcopy(row.state)
    try:changed=select_cover(st,b.cover_id)
    except ValueError as exc:raise HTTPException(422,str(exc))
    if changed:st.setdefault("history",[]).append({"type":"cover_selected","cover":b.cover_id,"at":now()})
    row.state=st;db.commit();return _display_for_account(row,db,a)

@router.post("/characters/{id}/career/promote")
@_serialize_character_mutation
def promote_character_career(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .career_identity import promote as promote_career,bind_number
    from .expeditions import busy_members
    row=own(db,id,a.id)
    if row.enemy or row.archived:raise HTTPException(409,"Choose an active owned employee")
    if row.id in busy_members(db,a):raise HTTPException(409,"Finish the employee's active encounter or assignment first")
    st=copy.deepcopy(row.state)
    try:
        bind_number(st,row.id);grade=promote_career(st)
    except ValueError as exc:raise HTTPException(422,str(exc))
    st.setdefault("history",[]).append({"type":"career_promoted","stage":grade,"at":now()})
    row.state=st;db.commit();return _display_for_account(row,db,a)
