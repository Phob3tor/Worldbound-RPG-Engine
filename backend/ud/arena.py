import copy,secrets,time,threading,random
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select,func
from .db import Battle,Entry,Account,Character,get_db,now,uid
from .auth import account
from .roster import own,display
from .rpg import foundation,finalize,local_bio,add_xp,learn_abilities
from .content import read,ranks,classes
from .world_rules import default_scene,scene_condition
from .combat import make_battle,public_state,action,ai,simulate,active
from .combat_metrics import carry_stages
from . import bosses,raids,tower,bounties,challenges
from .synergies import factions_for
from .relationships import relations_for,record_battle as record_relationship_battle
from .gear_rules import gear_lock,equip_enemy
from .progression import is_progression,REWARDED_MODES,drop_odds,grant
router=APIRouter(prefix="/api")
lock=threading.RLock()
def entry(db,id,owner,kind=None):
    e=db.get(Entry,id)
    if not e or e.owner!=owner or (kind and e.kind!=kind):raise HTTPException(404,"Entry not found")
    return e
def eview(e):return {"id":e.id,"kind":e.kind,"name":e.name,"data":e.data}
class Team(BaseModel):
    name:str=Field(min_length=1,max_length=100);members:list[str]=Field(min_length=1,max_length=5);formation:dict=Field(default_factory=dict);description:str=Field(default="",max_length=2000);strategy:str="balanced";image:str|None=None;favorite:bool=False
def team_data(b,db,a):
    if len(set(b.members))!=len(b.members):raise HTTPException(422,"Duplicate team members")
    rows=[own(db,i,a.id) for i in b.members]
    if any(c.archived or c.enemy for c in rows):raise HTTPException(422,"Active roster members only")
    if any(i not in b.members or p not in ("front","mid","back") for i,p in b.formation.items()):raise HTTPException(422,"Invalid formation")
    if b.image:
        from .db import Media
        m=db.get(Media,b.image)
        if not m or m.owner!=a.id:raise HTTPException(422,"Invalid team image")
    return b.model_dump()
@router.get("/teams")
def teams(db=Depends(get_db),a:Account=Depends(account)):
    rows=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="team")))
    ids={id for e in rows for id in e.data.get("members",[])}
    owned={c.id:c for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids)))} if ids else {}
    from .expeditions import busy_members
    busy=busy_members(db,a) if ids else set();cache={}
    response=[]
    for e in rows:
        d=eview(e);members=[];missing=[]
        for id in e.data.get("members",[]):
            c=owned.get(id)
            if not c or c.deleted:missing.append({"id":id,"reason":"missing"});continue
            if id not in cache:cache[id]=display(c,False)
            members.append(cache[id])
            if c.archived or c.enemy or id in busy:missing.append({"id":id,"name":c.name,"reason":"archived" if c.archived else "enemy" if c.enemy else "busy"})
        d["characters"]=members;d["power"]=sum(x["stats"]["power"] for x in members if not x.get("archived") and not x.get("enemy"));d["unavailable"]=missing
        d["favorite"]=bool(e.data.get("favorite"));response.append(d)
    return sorted(response,key=lambda x:(not x["favorite"],x["name"].casefold(),x["id"]))
@router.post("/teams")
def create_team(b:Team,db=Depends(get_db),a:Account=Depends(account)):
    e=Entry(owner=a.id,kind="team",name=b.name,data=team_data(b,db,a));db.add(e);db.commit();return eview(e)
@router.put("/teams/{id}")
def edit_team(id:str,b:Team,db=Depends(get_db),a:Account=Depends(account)):
    e=entry(db,id,a.id,"team");data=team_data(b,db,a)
    if "favorite" not in b.model_fields_set:data["favorite"]=bool(e.data.get("favorite"))
    e.name=b.name;e.data=data;db.commit();return eview(e)
class TeamFavorite(BaseModel):
    favorite:bool
class TeamDuplicate(BaseModel):
    name:str|None=Field(default=None,max_length=100)
@router.patch("/teams/{id}/favorite")
def favorite_team(id:str,b:TeamFavorite,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        e=entry(db,id,a.id,"team");db.refresh(e);e.data={**e.data,"favorite":b.favorite};db.commit();return eview(e)
@router.post("/teams/{id}/duplicate")
def duplicate_team(id:str,b:TeamDuplicate,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        old=entry(db,id,a.id,"team");names={n.casefold() for n in db.scalars(select(Entry.name).where(Entry.owner==a.id,Entry.kind=="team"))}
        name=(b.name or (old.name[:85]+" (copy)")).strip()
        if not name:raise HTTPException(422,"Team name is required")
        if not b.name:
            index=2;root=name
            while name.casefold() in names:name=root[:94]+f" {index}";index+=1
        elif name.casefold() in names:raise HTTPException(409,"Team name already exists")
        e=Entry(owner=a.id,kind="team",name=name,data={**copy.deepcopy(old.data),"name":name,"favorite":False});db.add(e);db.commit();return eview(e)
@router.delete("/teams/{id}")
def delete_team(id:str,db=Depends(get_db),a:Account=Depends(account)):
    db.delete(entry(db,id,a.id,"team"));db.commit();return {"ok":True}
def enemies(seed,rank=1,level=1,size=3):
    cl=list(classes());r=random.Random(seed)
    res=[]
    for i in range(size):
        b=foundation((seed+7919*i)%2147483648,"custom",{"rank":rank,"archetype":r.choice(cl)})
        b["level"]=min(level,ranks()[rank]["max_level"]);s=finalize(b,local_bio(b));equip_enemy(s)
        res.append({"id":None,"name":(s["identity"]["first_name"]+" "+s["identity"]["last_name"]).strip(),"state":s,"portrait":None})
    return res
def mission_list(db,a):
    chapters=copy.deepcopy(read("campaign"))
    for e in ([] if is_progression(a) else db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="chapter"))):
        chapters.append({"id":e.id,"name":e.name,**e.data})
    return chapters
def progress(db,a):
    e=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind=="progress"))
    return e, e.data.get("completed",[]) if e else []
def scene_media(db,a,key,background):
    if db is None or a is None:return None
    from .mission_backgrounds import background_map
    return scene_lookup(background_map(db,a),key,background)
def scene_lookup(images,key,background):
    return images.get(key) or images.get("generic:"+background)
@router.get("/battle-environment")
def preview_environment(mode:str="arena",background:str|None=None,mission:str|None=None,scenario:str|None=None,
                        boss_id:str|None=None,boss_tier:str|None=None,raid_id:str|None=None,tower_floor:int|None=None,
                        bounty_id:str|None=None,challenge_id:str|None=None,rivalry_id:str|None=None,members:str=Query("",max_length=500),
                        db=Depends(get_db),a:Account=Depends(account)):
    """Read-only pre-battle preview; fixed encounter scenes ignore client background."""
    from . import environment_hazards as hazards,combat
    if not hazards.configured():return {"enabled":False,"conditions":[]}
    scenes=[]
    if mode=="campaign":
        m=next((m for ch in mission_list(db,a) for m in ch["missions"] if m["id"]==mission),None)
        if not m:raise HTTPException(404,"Mission not found")
        scenes=[(m.get("background",default_scene()),m["name"])]
    elif mode=="boss":
        b,_=bosses.resolve(db,a,boss_id,boss_tier or "street")
        scenes=[(b["background"],b["name"])]
    elif mode=="raid":
        r=raids.resolve(db,a,raid_id);scenes=[(st["background"],st["name"]) for st in r["stages"]]
    elif mode=="tower":
        info=tower.resolve(db,a,tower_floor);scenes=[(info["background"],info["name"])]
    elif mode=="bounty":
        info=bounties.resolve(db,a,bounty_id);scenes=[(info["background"],info["name"])]
    elif mode in ("daily_boss","weekly_challenge"):
        info=challenges.resolve(db,a,mode,challenge_id);scenes=[(info["background"],info["name"])]
    elif mode in ("nemesis","crisis"):
        from . import rivalries
        kind=rivalries.NEMESIS if mode=="nemesis" else rivalries.CRISIS
        e=rivalries.own(db,a,rivalry_id,kind);data=e.data
        if data["status"]!="active":raise HTTPException(409,"Encounter already closed")
        if kind==rivalries.NEMESIS:scenes=[(rivalries.require(kind)["background"],e.name)]
        else:
            st=data["stages"][data["stage_index"]];scenes=[(st["scene"],st["name"])]
    elif mode=="scenario":
        if not scenario:return {"enabled":True,"conditions":[]}
        e=entry(db,scenario,a.id,"scenario");scenes=[(e.data.get("background",background or default_scene()),e.name)]
    else:scenes=[(background or default_scene(),None)]
    ids=[id for id in members.split(",") if id]
    if len(ids)>5 or len(set(ids))!=len(ids):raise HTTPException(422,"Invalid team preview")
    defs=combat.abilities();units=[]
    for i,id in enumerate(ids):
        row=own(db,id,a.id)
        if row.enemy or row.archived:raise HTTPException(422,"Choose active roster members")
        units.append(combat.make_unit(display(row),"A",i,"mid",defs))
    state={"units":units,"statuses":combat.statuses()}
    conditions=[]
    for scene,label in scenes:
        c=hazards.condition(scene)
        if c:
            c["label"]=label
            c["team"]=[{"character":u["character"],"name":u["name"],"protection":hazards.protection(state,u,c)} for u in units] if c.get("status") else []
            conditions.append(c)
    return {"enabled":True,"conditions":conditions}

@router.get("/campaign")
def campaign(db=Depends(get_db),a:Account=Depends(account)):
    from .mission_backgrounds import background_map
    images=background_map(db,a)
    _,completed=progress(db,a);chapters=mission_list(db,a)
    from .campaign_elites import unlocks,elite_mission
    unlocked=unlocks(chapters,completed)
    for ch in chapters:
        ch["background_media"]=scene_lookup(images,"chapter:"+ch["id"],ch.get("background",ch["missions"][0].get("background",default_scene())))
        for m in ch["missions"]:
            m["background_media"]=scene_lookup(images,"campaign:"+m["id"],m.get("background",default_scene()));m["unlocked"]=unlocked[m["id"]]
            if not elite_mission(m["id"]):
                m.pop("encounter",None);m.pop("boss",None)
    return {"chapters":chapters,"completed":completed}
@router.get("/bosses")
def boss_catalog(db=Depends(get_db),a:Account=Depends(account)):
    from .mission_backgrounds import background_map
    images=background_map(db,a);catalog=bosses.available(db,a)
    for b in catalog:b["background_media"]=scene_lookup(images,"boss:"+b["id"],b["background"])
    return {"bosses":catalog}

@router.get("/raids")
def raid_catalog(db=Depends(get_db),a:Account=Depends(account)):
    from .mission_backgrounds import background_map
    images=background_map(db,a);catalog=raids.available(db,a)
    for r in catalog:
        r["background_media"]=scene_lookup(images,"raid:"+r["id"]+":cover",r["background"])
        for st in r["stages"]:st["background_media"]=scene_lookup(images,"raid:"+r["id"]+":"+st["id"],st["background"])
    return {"raids":catalog}

@router.get("/tower")
def tower_catalog(db=Depends(get_db),a:Account=Depends(account)):
    catalog=tower.available(db,a)
    images={}
    for floor in catalog["floors"]:
        bg=floor["background"]
        key="tower:"+str(floor["band"])
        if key not in images:images[key]=scene_media(db,a,key,bg)
        floor["background_media"]=images[key]
    return catalog

def _enemy_portraits(db,a,rows,fixed_key=None):
    if db is not None and a is not None:
        from .enemy_portraits import apply_enemy_portraits
        return apply_enemy_portraits(db,a,rows,fixed_key=fixed_key)
    return rows

from . import custom_combat_rules as custom_rules

_CURRENT=object()
def _raid_battle(raid,left,formations,control,synergy_factions,synergy_rules=None,surviving=None,db=None,a=None,relationship_pairs=None,builtin_factions_enabled=True,custom_snapshot=None):
    stage=raids.stage_of(raid)
    seed=raids.stage_seed(raid["seed"],raid["stage"]-1)
    bs=raids.boss_setup(raid)
    if bs:right=bosses.opponents(*bs,seed)
    else:right=enemies(seed+67,stage["rank"],stage["level"],stage["size"])
    right=_enemy_portraits(db,a,right,"boss:"+stage["boss_id"] if bs else None)
    if relationship_pairs is None:relationship_pairs=relations_for(db,a.id,[x.get("id") for x in left]) if db is not None and a is not None else []
    state=make_battle(left,right,seed,"raid",stage["difficulty"],{"A":formations},control,stage["round_limit"],
        synergy_factions=synergy_factions,synergy_rules=synergy_rules,boss_setup=bs,raid_setup=(raid,surviving),relationship_pairs=relationship_pairs,builtin_factions_enabled=builtin_factions_enabled,scene_condition=scene_condition(stage["background"]),custom_snapshot=custom_snapshot)
    state.update({"reward_value":raid["route"]["reward"],"mission":None,"free_progress":False,
                  "background":stage["background"],"background_media":scene_media(db,a,"raid:"+raid["id"]+":"+stage["id"],stage["background"]),
                  "enemy_params":{"rank":stage["rank"],"level":stage["level"],"size":stage["size"]},
                  "original_a":copy.deepcopy(left),"formations":formations,"prior_records":{}})
    return state

class Start(BaseModel):
    members:list[str]=Field(min_length=1,max_length=5)
    opponents:list[str]=Field(default_factory=list,max_length=5)
    formation:dict=Field(default_factory=dict)
    opponents_formation:dict=Field(default_factory=dict)
    mode:str="arena";control:str="A";difficulty:str="normal"
    rank:int=Field(default=1,ge=1,le=12);level:int=Field(default=1,ge=1,le=1000);size:int=Field(default=3,ge=1,le=5)
    seed:int|None=Field(default=None,ge=0,le=2147483647)
    mission:str|None=None;scenario:str|None=None;boss_id:str|None=None;boss_tier:str|None=None;raid_id:str|None=None;tower_floor:int|None=Field(default=None,ge=1,le=40,strict=True);bounty_id:str|None=Field(default=None,max_length=64);challenge_id:str|None=Field(default=None,max_length=80);background:str|None=None;background_media:str|None=None
    max_rounds:int=Field(default=45,ge=1,le=100);waves:int=Field(default=3,ge=1,le=10)
    initial:dict=Field(default_factory=dict);free_progress:bool=False;duel:bool=False
def build(db,a,b,*,farm_id=None,rules_snapshot=_CURRENT):
    if rules_snapshot is _CURRENT:rules_snapshot=custom_rules.snapshot(a)
    if b.rank not in ranks():raise HTTPException(422,"Rank not defined in module")
    if b.mode not in ("arena","roster","sandbox","training","campaign","survival","scenario","boss","raid","tower","bounty","daily_boss","weekly_challenge","duel","negotiation") or b.control not in ("A","B","both","auto") or b.difficulty not in ("easy","normal","hard","expert"):raise HTTPException(422,"Invalid battle mode")
    from . import duels
    requested=bool(b.duel or b.mode=="duel")
    if requested and (not duels.enabled() or len(b.members)!=1 or len(b.opponents)>1):raise HTTPException(422,"Duel requires exactly one participant per side and an enabled module")
    if b.duel and b.mode not in ("arena","roster","sandbox","training","duel","campaign","boss","bounty","weekly_challenge","daily_boss"):raise HTTPException(422,"Duel unsupported for this encounter")
    if b.mode in ("duel","negotiation") and b.free_progress:raise HTTPException(422,"Standalone duel or negotiation is practice only")
    debate_dialogue=b.mode=="negotiation" and bool(read("combat_rules",{}).get("debate"))
    if debate_dialogue and (len(b.members)!=1 or len(b.opponents)>1):raise HTTPException(422,"Philosophical dialogue requires one participant per side")
    if b.mode=="negotiation" and not read("combat_rules",{}).get("operations",{}).get("negotiation",{}).get("enabled"):raise HTTPException(422,"Negotiation unavailable in this module")
    configured=read("world_rules",{}).get("enabled_modes")
    if configured is not None and b.mode not in configured and not (b.mode=="duel" and duels.enabled()) and b.mode!="negotiation":raise HTTPException(422,"Game mode is disabled by module")
    if b.mode=="training":
        if b.free_progress:raise HTTPException(422,"Training never awards progression")
        if b.mission or b.boss_id or b.boss_tier or b.raid_id or b.tower_floor or b.bounty_id or b.challenge_id or b.scenario:
            raise HTTPException(422,"Training uses custom opponents only")
        if len(b.initial)>10 or any(k not in {f"{side}{i}" for side in ("A","B") for i in range(5)} or not isinstance(v,dict) or
            not isinstance(v.get("hp_fraction",1),(int,float)) or not 0.01<=v.get("hp_fraction",1)<=1 or
            type(v.get("ap",3)) is not int or not 0<=v.get("ap",3)<=5 or
            not isinstance(v.get("statuses",[]),list) or len(v.get("statuses",[]))>5 or
            any(not isinstance(x,str) for x in v.get("statuses",[])) for k,v in b.initial.items()):
            raise HTTPException(422,"Invalid training initial overrides")
    if is_progression(a):
        if b.free_progress:raise HTTPException(403,"Practice battles cannot award progression")
        if b.mode in REWARDED_MODES and (b.control not in ("A","auto") or b.opponents or b.opponents_formation or b.initial or b.seed is not None):
            raise HTTPException(403,"Rewarded battles require random/fixed AI opponents and Team A control")
    if len(set(b.members))!=len(b.members) or len(set(b.opponents))!=len(b.opponents):raise HTTPException(422,"Duplicate members")
    from .expeditions import assert_available as expedition_available
    from .farming import assert_available as farm_available
    expedition_available(db,a,b.members+b.opponents)
    farm_available(db,a,b.members+b.opponents,farm_id=farm_id)
    aa=[own(db,id,a.id) for id in b.members]
    if any(x.enemy or x.archived for x in aa):raise HTTPException(422,"Choose active roster members")
    if b.mode in ("daily_boss","weekly_challenge"):
        if b.control not in ("A","auto"):raise HTTPException(422,"Rotating challenges allow Team A or AI control only")
        if b.opponents or b.opponents_formation or b.initial or b.free_progress or b.background_media or b.seed is not None or b.mission or b.scenario or b.boss_id or b.boss_tier or b.raid_id or b.tower_floor or b.bounty_id:
            raise HTTPException(422,"Rotating challenges have fixed opponents and rules")
        info=challenges.resolve(db,a,b.mode,b.challenge_id)
        left=[display(x) for x in aa]
        if requested and not info.get("duel"):raise HTTPException(422,"Challenge is not a duel")
        challenges.check_team(info,left)
        right,bs=challenges.encounters(info)
        fixed_key="boss:"+info["boss_id"] if bs else None
        right=_enemy_portraits(db,a,right,fixed_key)
        try:
            state=make_battle(left,right,challenges.seed(info),b.mode,info["difficulty"],{"A":b.formation},b.control,info["round_limit"],
                              synergy_factions=factions_for(db,a.id),relationship_pairs=relations_for(db,a.id,[x.id for x in aa]),boss_setup=bs,challenge_setup=info,scene_condition=scene_condition(info["background"]),duel=bool(info.get("duel")),time_state=info.get("time_state"),custom_snapshot=rules_snapshot)
        except ValueError as e:raise HTTPException(422,str(e))
        state.update({"reward_value":info["reward"]["promotion"],"mission":None,"free_progress":False,
                      "background":info["background"],"background_media":scene_media(db,a,fixed_key,info["background"]),"wave":1,"waves":1,
                      "enemy_params":{"rank":info["rank"],"level":info["level"],"size":info["size"]},
                      "prior_records":{},"original_a":copy.deepcopy(left),"formations":b.formation})
        return state
    if b.mode=="bounty":
        if b.control not in ("A","auto"):raise HTTPException(422,"Bounty battles allow Team A or AI control only")
        if b.opponents or b.opponents_formation or b.initial or b.free_progress or b.background_media or b.seed is not None or b.mission or b.scenario or b.boss_id or b.boss_tier or b.raid_id or b.tower_floor:
            raise HTTPException(422,"Daily bounties have fixed opponents and rules")
        info=bounties.resolve(db,a,b.bounty_id)
        left=[display(x) for x in aa]
        if requested and not info.get("duel"):raise HTTPException(422,"Bounty is not a duel")
        right=_enemy_portraits(db,a,bounties.opponents(info))
        try:
            state=make_battle(left,right,bounties.seed_for(info["day"],info["slot"]),"bounty",info["difficulty"],{"A":b.formation},b.control,info["round_limit"],
                              synergy_factions=factions_for(db,a.id),relationship_pairs=relations_for(db,a.id,[x.id for x in aa]),bounty_setup=info,scene_condition=scene_condition(info["background"]),duel=bool(info.get("duel")),time_state=info.get("time_state"),custom_snapshot=rules_snapshot)
        except ValueError as e:raise HTTPException(422,str(e))
        state.update({"reward_value":info["reward"]["promotion"],"mission":None,"free_progress":False,
                      "background":info["background"],"background_media":scene_media(db,a,None,info["background"]),"wave":1,"waves":1,
                      "enemy_params":{"rank":info["rank"],"level":info["level"],"size":info["size"]},
                      "prior_records":{},"original_a":copy.deepcopy(left),"formations":b.formation})
        return state
    if b.mode=="tower":
        if b.control not in ("A","auto"):raise HTTPException(422,"Tower battles allow Team A or AI control only")
        if b.opponents or b.opponents_formation or b.initial or b.free_progress or b.background_media or b.seed is not None or b.mission or b.scenario or b.boss_id or b.boss_tier or b.raid_id or b.bounty_id:
            raise HTTPException(422,"Tower floors have fixed opponents and rules")
        info=tower.resolve(db,a,b.tower_floor)
        left=[display(x) for x in aa]
        right=_enemy_portraits(db,a,tower.opponents(info))
        try:
            state=make_battle(left,right,tower.seed_for(info["floor"]),"tower",info["difficulty"],{"A":b.formation},b.control,info["round_limit"],
                              synergy_factions=factions_for(db,a.id),relationship_pairs=relations_for(db,a.id,[x.id for x in aa]),tower_setup=info,scene_condition=scene_condition(info["background"]),custom_snapshot=rules_snapshot)
        except ValueError as e:raise HTTPException(422,str(e))
        state.update({"reward_value":info["reward"]["promotion"],"mission":None,"free_progress":False,
                      "background":info["background"],"background_media":scene_media(db,a,"tower:"+str(info["band"]),info["background"]),"wave":1,"waves":1,
                      "enemy_params":{"rank":info["rank"],"level":info["level"],"size":info["size"]},
                      "prior_records":{},"original_a":copy.deepcopy(left),"formations":b.formation})
        return state
    seed=b.seed if b.seed is not None else secrets.randbelow(2147483648)
    if b.mode=="raid":
        if b.control not in ("A","auto"):raise HTTPException(422,"Raid battles allow Team A or AI control only")
        if b.opponents or b.initial or b.free_progress or b.background_media or b.mission or b.scenario or b.boss_id:
            raise HTTPException(422,"Raid encounters have fixed opponents and rules")
        route=raids.resolve(db,a,b.raid_id)
        raid=raids.selection(route,0,seed)
        try:return _raid_battle(raid,[display(x) for x in aa],b.formation,b.control,factions_for(db,a.id),db=db,a=a,custom_snapshot=rules_snapshot)
        except ValueError as e:raise HTTPException(422,str(e))
    bb=[display(own(db,id,a.id)) for id in b.opponents]
    rank,level,size=b.rank,b.level,b.size;reward=8+rank*3;mission_id=None;background=b.background or default_scene();difficulty=b.difficulty
    boss_definition=None;boss_tier=None;authored_duel=False;forced_time=None;mission_conditions=None
    if b.mode=="boss":
        if b.control not in ("A","auto"):raise HTTPException(422,"Boss battles allow Team A or AI control only")
        if b.opponents or b.initial or b.free_progress:raise HTTPException(422,"Boss encounters have fixed opponents and rules")
        boss_definition,boss_tier=bosses.resolve(db,a,b.boss_id,b.boss_tier or "street")
        rank,level,size=boss_tier["rank"],boss_tier["level"],boss_tier["size"]
        reward=boss_tier["reward"];background=boss_definition["background"]
        difficulty="normal" if boss_tier["id"]=="street" else "hard"
        authored_duel=bool(boss_tier.get("duel",boss_definition.get("duel",False)));forced_time=boss_tier.get("time_state",boss_definition.get("time_state"))
        bb=bosses.opponents(boss_definition,boss_tier,seed)
    if b.mode=="scenario":
        e=entry(db,b.scenario,a.id,"scenario");d=e.data
        rank=int(d.get("rank",rank));level=int(d.get("level",level));size=int(d.get("size",size));background=d.get("background",background)
        bb=[display(own(db,id,a.id)) for id in d.get("opponents",[])]
    elite=None
    if b.mode=="campaign":
        from .campaign_elites import elite_mission,unlocks,opponents as elite_opponents,boss_setup as elite_boss_setup
        chapters=mission_list(db,a)
        flat=[m for ch in chapters for m in ch["missions"]];_,done=progress(db,a)
        m=next((x for x in flat if x["id"]==b.mission),None)
        if not m:raise HTTPException(404,"Mission not found")
        if m.get("conditions",{}).get("humanitarian") and (m["id"] in done or farm_id):raise HTTPException(409,"Humanitarian mission is a one-time completed contribution and cannot be farmed")
        if not unlocks(chapters,done)[m["id"]]:raise HTTPException(409,"Complete previous mission")
        rank,level,size=m["rank"],m["level"],m["size"];reward=m["reward"];mission_id=m["id"];background=m.get("background",background)
        authored_duel=bool(m.get("duel"));forced_time=m.get("time_state")
        if m.get("conditions"):
            if b.opponents or b.opponents_formation or b.initial or b.free_progress or b.control not in ("A","auto"):raise HTTPException(422,"Mission objective has fixed opponents and Team A control")
            from .campaign_conditions import resolve as resolve_conditions
            try:mission_conditions=resolve_conditions(m,[display(x) for x in aa])
            except ValueError as e:raise HTTPException(422,str(e))
            if mission_conditions.get("time_cycle"):forced_time=mission_conditions["time_cycle"][0]
        seed=sum(ord(c)*97 for c in mission_id);bb=[display(own(db,id,a.id)) for id in m.get("opponents",[])]
        elite=elite_mission(mission_id)
        if elite:
            if b.control not in ("A","auto") or b.opponents or b.opponents_formation or b.initial or b.free_progress:raise HTTPException(422,"Elite missions have fixed opponents and rules")
            bb=elite_opponents(elite);difficulty=elite["difficulty"]
    from .environment_hazards import configured as hazards_configured
    if hazards_configured() and background not in read("prompts")["catalog"]["scenes"]:
        raise HTTPException(422,"Unknown environment scene")
    resolved_ids=[x["id"] for x in bb if x.get("id")]
    expedition_available(db,a,resolved_ids)
    farm_available(db,a,resolved_ids,farm_id=farm_id)
    if b.mode=="roster" and not bb:raise HTTPException(422,"Select opponent roster members")
    if b.mode=="roster" and any(x["enemy"] for x in bb):raise HTTPException(422,"Roster battle requires own recruits")
    if set(b.members).intersection(b.opponents):raise HTTPException(422,"A character cannot occupy both teams")
    if requested and b.mode in ("campaign","boss") and not authored_duel:raise HTTPException(422,"Fixed encounter is not a duel")
    duel=bool(authored_duel or requested)
    if duel:
        if len(aa)!=1 or len(bb)>1 or (b.mode in ("campaign","boss") and size!=1):raise HTTPException(422,"Duel requires one participant per side")
        size=1
    if debate_dialogue:size=1
    if not bb:bb=enemies(seed+67,rank,level,size)
    fixed_key="boss:"+boss_definition["id"] if boss_definition else "campaign:"+mission_id if mission_id else None
    bb=_enemy_portraits(db,a,bb,fixed_key)
    if b.background_media:
        from .db import Media
        m=db.get(Media,b.background_media)
        if not m or m.owner!=a.id:raise HTTPException(422,"Invalid background")
    try:s=make_battle([display(x) for x in aa],bb,seed,b.mode,difficulty,{"A":b.formation,"B":b.opponents_formation},b.control,mission_conditions.get("survive_rounds") if mission_conditions and mission_conditions.get("survive_rounds") else elite["round_limit"] if elite else b.max_rounds,b.initial if b.mode in ("sandbox","training") else None,synergy_factions=factions_for(db,a.id),boss_setup=(boss_definition,boss_tier) if boss_definition else elite_boss_setup(elite) if elite else None,relationship_pairs=relations_for(db,a.id,[x.id for x in aa]+[x.get("id") for x in bb]),scene_condition=scene_condition(background,legacy=bool(elite or boss_definition)),duel=duel,time_state=forced_time,mission_conditions=mission_conditions,custom_snapshot=rules_snapshot)
    except ValueError as e:raise HTTPException(422,str(e))
    s.update({"reward_value":reward,"mission":mission_id,"free_progress":b.free_progress,"background":background,"background_media":b.background_media or scene_media(db,a,fixed_key,background),**({"custom_background":True} if b.background_media else {}),"wave":1,"waves":b.waves if b.mode=="survival" else mission_conditions.get("waves",1) if mission_conditions else 1,"enemy_params":{"rank":rank,"level":level,"size":size},"prior_records":{},"original_a":[display(x) for x in aa],"formations":b.formation})
    if elite:s["campaign_elite"]=True
    return s
def with_token_odds(state,a):
    if is_progression(a):
        state["token_odds"]=custom_rules.token_odds(state,drop_odds(state))
        if state.get("mode") in ("arena","campaign","survival","boss"):
            from .balance import VERSION
            state["economy_version"]=VERSION
    return state

def battle_view(row,db=None,a=None):
    state=row.state
    if db is not None and a is not None:
        from .enemy_portraits import apply_snapshot_portraits
        state=apply_snapshot_portraits(db,a,copy.deepcopy(state))
        if not state.get("background_media"):
            key=("raid:"+state["raid_id"]+":"+state["raid"]["stage_id"] if state.get("raid") else
                 "boss:"+state["boss_id"] if state.get("boss_id") else
                 "campaign:"+state["mission"] if state.get("mission") else None)
            state["background_media"]=scene_media(db,a,key,state.get("background",default_scene()))
        # Nested encounter layers have an authored current scene; display the
        # shared image without mutating the saved opening region or custom art.
        layer_scene=(state.get("encounter") or {}).get("background")
        if layer_scene and layer_scene!=state.get("background") and not state.get("custom_background"):
            state["background"]=layer_scene
            state["background_media"]=scene_media(db,a,None,layer_scene)
        # Temporal scenes use canonical module variant naming. Keep explicit
        # user-provided backgrounds and fall back to ordinary encounter art.
        if state.get("time_state") and not state.get("custom_background"):
            from .mission_backgrounds import background_map
            phase=state["time_state"]["id"];base=state.get("background",default_scene())
            from .compatibility import _peek
            variants=_peek("prompts",{}).get("catalog",{}).get("scene_variants",{})
            variant="generic:"+next((k for k,v in variants.items() if v.get("scene")==base and v.get("state")==phase),base+"_"+phase)
            media=background_map(db,a,keys=[variant]).get(variant)
            if media:state["background_media"]=media
    s=public_state(state);s.pop("original_a",None);s.pop("prior_records",None);s.pop("scenario_opponents",None);return {"id":row.id,**s}
def get_battle(db,id,a):
    row=db.get(Battle,id)
    if not row or row.owner!=a.id:raise HTTPException(404,"Battle not found")
    return row
def _prior_records(s):
    previous=copy.deepcopy(s["prior_records"])
    for u in s["units"]:
        if u["side"]=="A" and u["character"]:
            rec=previous.setdefault(u["character"],{"damage":0,"taken":0,"healing":0,"kills":0,"crits":0,"effects":0,"uses":{}})
            for k,v in u["record"].items():
                if k=="uses":
                    for id,n in v.items():rec["uses"][id]=rec["uses"].get(id,0)+n
                else:rec[k]+=v
    return previous

def wave(s,db=None,a=None):
    if s.get("scenario_path"):
        from .scenario_paths import advance
        return advance(db,a,s)
    if (s["mode"] not in ("survival","raid") and not (s["mode"]=="campaign" and s.get("mission_conditions"))) or s["status"]!="complete" or s["winner"]!="A" or s["wave"]>=s["waves"]:return s
    previous=_prior_records(s)
    surviving={u["character"]:u for u in s["units"] if u["side"]=="A" and u["hp"]>0}
    left=[x for x in s["original_a"] if x["id"] in surviving]
    if s["mode"]=="raid":
        rows=[*s["raid"]["stage_results"],raids.stage_result(s)]
        raid=raids.next_selection(s["raid"],rows)
        next_=_raid_battle(raid,left,s["formations"],s["control"],s.get("synergy_factions",{}),
                           s.get("synergy_rules"),surviving,db,a,relationship_pairs=s.get("relationship_pairs",[]),builtin_factions_enabled=s.get("builtin_factions_version")==1,custom_snapshot=s.get("custom_game_rules"))
        next_["original_a"]=s["original_a"];next_["prior_records"]=previous
        carry_stages(s,next_)
        if s.get("tactics_version")!=1:next_.pop("tactics_version",None)
        if "token_odds" in s:next_["token_odds"]=s["token_odds"]
        return next_
    ep=s["enemy_params"];right=enemies(s["seed"]+1009*s["wave"],ep["rank"],ep["level"]+2*s["wave"],ep["size"])
    right=_enemy_portraits(db,a,right)
    mission=s.get("mission_conditions");phase=None
    environment=copy.deepcopy(s.get("scene_condition")) if (s.get("scene_condition") or {}).get("environment_version")==1 else copy.deepcopy(s.get("habitat_condition"))
    # In environmental worlds restore survivors before the first exposure/DOT
    # tick, rather than overwriting the damage afterward. Old worlds retain
    # their existing wave initialization semantics.
    if mission:
        environment=scene_condition(s["background"]) or {"scene":s["background"]}
        if mission.get("time_cycle"):phase=mission["time_cycle"][s["wave"]]
    initial={f"A{i}":{"hp_fraction":min(1,(surviving[c["id"]]["hp"]+round(surviving[c["id"]]["max_hp"]*.12))/max(1,surviving[c["id"]]["max_hp"]))} for i,c in enumerate(left)} if environment else None
    next_=make_battle(left,right,s["seed"]+s["wave"],s["mode"],s["difficulty"],{"A":s["formations"]},s["control"],s["round_limit"],initial=initial,synergy_factions=s.get("synergy_factions",{}),synergy_enabled="synergies" in s,synergy_rules=s.get("synergy_rules"),relationship_pairs=s.get("relationship_pairs",[]),builtin_factions_enabled=s.get("builtin_factions_version")==1,scene_condition=environment,time_state=phase,mission_conditions=mission,custom_snapshot=s.get("custom_game_rules"))
    if not environment:
        for u in next_["units"]:
            if u["side"]=="A":u["hp"]=min(u["max_hp"],max(1,surviving[u["character"]]["hp"]+round(u["max_hp"]*.12)))
    for k in ("reward_value","mission","background","background_media","free_progress","waves","enemy_params","original_a","formations"):next_[k]=s[k]
    if s.get("custom_background"):next_["custom_background"]=True
    if "token_odds" in s:next_["token_odds"]=s["token_odds"]
    if "economy_version" in s:next_["economy_version"]=s["economy_version"]
    if s.get("tactics_version")!=1:next_.pop("tactics_version",None)
    next_["wave"]=s["wave"]+1;next_["prior_records"]=previous;next_["log"]=[{"kind":"wave","round":1,"wave":next_["wave"]},*next_["log"]]
    carry_stages(s,next_)
    return next_
def settle(db,a,row,s):
    if s["status"]!="complete" or row.status=="complete":return
    if s.get("scenario_path"):
        from .scenario_paths import settle as settle_path
        settle_path(db,a,row,s);return
    if s.get("operation_path"):
        from .operation_paths import settle as settle_operation
        settle_operation(db,a,row,s);return
    rewards={"promotion":0,"training":0,"xp":0}
    # Explicitly bypass every progression, contract, relationship and
    # faction hook. Training results are only battle history snapshots.
    if s.get("mode") in ("training","duel","negotiation"):
        s["rewards"]={**rewards,"tokens":{},"loot":[],"practice":True};row.status="complete"
        return
    if s.get("mode")=="campaign" and s.get("mission_conditions",{}).get("humanitarian"):
        _,done=progress(db,a)
        if s.get("mission") in done or s.get("winner")!="A":
            s["humanitarian_repeat"]=s.get("mission") in done
            s["rewards"]={**rewards,"tokens":{},"loot":[],"practice":True};row.status="complete";return
    if s.get("mode") in ("nemesis","crisis"):
        from .rivalries import settle_encounter
        settle_encounter(db,a,row,s);return
    if s.get("mode")=="campaign" and s.get("mission_conditions") and s["winner"]=="A" and s["wave"]<s["waves"]:return
    if s.get("mode")=="raid":
        # Internal stage victories never settle, even if a caller bypasses wave().
        if s["winner"]=="A" and s["raid_stage"]<s["raid_total"]:return
        raids.finish_summary(s)
    tower_first=False
    if s.get("mode")=="tower":
        # Acquire progress exactly once before any currency, gear or token grant.
        tower_first=s["winner"]=="A" and tower.complete(db,a,s["tower_floor"])
        s["tower_eligible"]=bool(tower_first)
        rewards.update({"first_clear":bool(tower_first),"practice":not s.get("tower",{}).get("first_attempt",False) or (s["winner"]=="A" and not tower_first),"tokens":{},"loot":[]})
    bounty_first=False
    if s.get("mode")=="bounty":
        bounty_first=s["winner"]=="A" and bounties.complete(db,a,s["bounty_day"],s["bounty_slot"])
        s["bounty_eligible"]=bool(bounty_first)
        rewards.update({"first_clear":bool(bounty_first),"practice":not s.get("bounty",{}).get("first_attempt",False) or (s["winner"]=="A" and not bounty_first),"tokens":{},"loot":[]})
    challenge_first=False
    if s.get("mode") in ("daily_boss","weekly_challenge"):
        challenge_first=s["winner"]=="A" and challenges.complete(db,a,s["challenge"])
        s["challenge_eligible"]=bool(challenge_first)
        rewards.update({"first_clear":bool(challenge_first),"practice":not s.get("challenge",{}).get("first_attempt",False) or (s["winner"]=="A" and not challenge_first),"tokens":{},"loot":[]})
    regular=s["mode"] in ("arena","campaign","survival","boss","raid") or s.get("free_progress") or tower_first or bounty_first or challenge_first
    if regular:
        win=s["winner"]=="A";factor=1 if win else .3
        rewards={"promotion":round(s["reward_value"]*factor*s["wave"]),"training":round((s["reward_value"]+4)*factor*s["wave"]),"xp":round((65+8*s["round"])*factor*s["wave"])}
        if is_progression(a) and s.get("economy_version")==1 and s["mode"] in ("arena","campaign","survival","boss"):
            from .balance import encounter_rewards
            rewards=encounter_rewards(s)
        if s["mode"]=="raid":
            # Route rewards are fixed, not multiplied by individual stages. No payout on failure.
            rewards={"promotion":s["reward_value"] if win else 0,
                     "training":s["reward_value"]+20 if win else 0,
                     "xp":65*s["raid_total"]+8*s["raid"]["total_rounds"] if win else 0}
            rewards["raid_stages"]=s["raid"]["cleared_stages"]
        if tower_first:
            reward=s["tower"]["reward"] if s.get("tower",{}).get("reward") else tower.floor_spec(s["tower_floor"])["reward"]
            rewards={k:reward[k] for k in ("promotion","training","xp")}
            rewards.update({"first_clear":True,"practice":False,"tokens":{},"loot":[]})
        if bounty_first:
            reward=s["bounty"]["reward"] if s.get("bounty",{}).get("reward") else bounties.TIERS[s["bounty_slot"]]
            rewards={k:reward[k] for k in ("promotion","training","xp")}
            rewards.update({"first_clear":True,"practice":False,"tokens":{},"loot":[]})
        if challenge_first:
            reward=s["challenge"]["reward"]
            rewards={k:reward[k] for k in ("promotion","training","xp")}
            rewards.update({"first_clear":True,"practice":False,"tokens":{},"loot":[]})
        rewards=custom_rules.scale_reward_amounts(s,rewards)
        db.refresh(a)
        if custom_rules.reward_config(s) is not None:
            for k,field in (("promotion","points"),("training","training")):
                before=getattr(a,field);earned=min(rewards[k],max(0,10_000_000-before));setattr(a,field,before+earned);rewards[k]=earned
        else:a.points+=rewards["promotion"];a.training+=rewards["training"]
        allrec=copy.deepcopy(s.get("prior_records",{}))
        for u in s["units"]:
            if u["side"]!="A" or not u["character"]:continue
            rec=allrec.setdefault(u["character"],{"damage":0,"taken":0,"healing":0,"kills":0,"crits":0,"effects":0,"uses":{}})
            for k,v in u["record"].items():
                if k=="uses":
                    for id,n in v.items():rec["uses"][id]=rec["uses"].get(id,0)+n
                else:rec[k]+=v
        from . import chronicle
        chronicling=chronicle.enabled()
        chapter_event=chronicle.chapter_completion(db,a,s) if chronicling else None
        for cid,rec in allrec.items():
            c=db.get(Character,cid)
            if not c or c.owner!=a.id or c.deleted:continue
            st=copy.deepcopy(c.state);record=st["combat"]
            if chronicling:
                from .mastery import view as mastery_view
                previous_mastery=mastery_view(st)["tier"]
            record["battles"]+=1;record["wins"]+=int(win)
            for k,v in rec.items():
                if k=="uses":
                    for i,n in v.items():record["uses"][i]=record["uses"].get(i,0)+n
                else:record[k]=record.get(k,0)+v
            if s["mode"] in ("arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge"):
                from .mastery import record_mastery
                record_mastery(st,rec,win)
            from .fame import award as award_fame
            gained=award_fame(st,rec,s,win)
            if gained:rewards.setdefault("fame",{})[cid]=gained
            from .patrons import award as award_favor
            favor=award_favor(st,s,win)
            before_xp=st.get("favor",0)
            gained_xp=add_xp(st,rewards["xp"]);c.level=st["level"]
            if chronicling:chronicle.record_settled_battle(st,s,row.id,win,chapter_event,previous_mastery)
            c.state=st
            from .implants import wear as implant_wear
            implant_wear(db,a,c,row.id)
            if gained_xp!=rewards["xp"]:rewards.setdefault("xp_by_character",{})[cid]=gained_xp
            favor+=max(0,st.get("favor",0)-before_xp)
            if favor:rewards.setdefault("favor",{})[cid]=favor
        if win and s.get("mission"):
            e,done=progress(db,a)
            if s["mission"] not in done:
                if is_progression(a):rewards["first_clear"]=True
                done=[*done,s["mission"]]
                if e:e.data={"completed":done}
                else:db.add(Entry(owner=a.id,kind="progress",name="Campaign progress",data={"completed":done}))
        if win and s["mode"]=="boss":
            rewards["first_clear"]=bosses.complete(db,a,s["boss_id"],s["boss_tier"])
        if win and s["mode"]=="raid":
            rewards["first_clear"]=raids.complete(db,a,s["raid_id"])
        if win and s["mode"] in ("arena","campaign","survival","boss","raid"):
            from .gear import grant_loot
            rewards["loot"]=grant_loot(db,a,s)
            if is_progression(a):
                rewards["tokens"]=(custom_rules.grant_tokens(a,s,s.get("token_odds") or drop_odds(s),bool(rewards.get("first_clear"))) if custom_rules.reward_config(s) is not None else grant(a,s.get("token_odds") or drop_odds(s),bool(rewards.get("first_clear"))))
            # Optional implant inventory is separate from removable gear. Award
            # only after the actual successful final settlement, never a practice
            # encounter or an intermediate raid stage. The helper is inert for
            # modules that do not opt in and uses only canonical enemy rank.
            if s["mode"] in ("campaign","boss","raid"):
                from .implants import award as award_implant
                quality=max((int(u.get("rank",1)) for u in s["units"] if u.get("side")=="B"),default=1)
                source={"mode":s["mode"],"battle":row.id}
                if s.get("mission"):source["mission"]=s["mission"]
                if s.get("boss_id"):source["boss"]=s["boss_id"]
                if s.get("raid_id"):source["raid"]=s["raid_id"]
                # Campaign encounters deliberately reuse their authored combat
                # seed. Mix in the server-issued battle ID so each new win has
                # its own drop roll instead of a permanently lucky/unlucky
                # mission, while retrying the same settlement stays stable.
                import hashlib
                implant_seed=int.from_bytes(hashlib.blake2b(f'{s["seed"]}:{row.id}'.encode(),digest_size=8).digest(),"big")%(2**53)
                implant=award_implant(db,a,implant_seed,quality,source,custom_rules.optional_chance(s,"special_chance",4000 if s["mode"] in ("raid","boss") else 2500)/10000) if custom_rules.reward_config(s) is not None else award_implant(db,a,implant_seed,quality,source)
                if implant:rewards["implant"]=implant
    if tower_first:
        if s["tower_floor"]%5==0:
            from .gear import grant_loot
            rewards["loot"]=grant_loot(db,a,s)
            rewards["tokens"]=(custom_rules.grant_tokens(a,s,fixed=s.get("tower",{}).get("reward",{}).get("tokens",{})) if custom_rules.reward_config(s) is not None else tower.reward_tokens(a,s["tower_floor"],s.get("tower",{}).get("reward")))
        from .relationships import record_battle as record_relationships
        rewards["relationships"]=record_relationships(db,a,s,row.id,first_clear=True)
    if bounty_first:
        from .gear import grant_loot
        rewards["loot"]=grant_loot(db,a,s)
        rewards["tokens"]=(custom_rules.grant_tokens(a,s,fixed=s.get("bounty",{}).get("reward",{}).get("tokens",{})) if custom_rules.reward_config(s) is not None else bounties.reward_tokens(a,s["bounty_slot"],s.get("bounty",{}).get("reward")))
        relation_changes=record_relationship_battle(db,a,s,row.id,first_clear=True)
        if relation_changes:rewards["relationships"]=relation_changes
    if challenge_first:
        from .gear import grant_loot
        rewards["loot"]=grant_loot(db,a,s)
        rewards["tokens"]=(custom_rules.grant_tokens(a,s,fixed=s["challenge"]["reward"].get("tokens",{})) if custom_rules.reward_config(s) is not None else challenges.reward_tokens(a,s["challenge"]))
        relation_changes=record_relationship_battle(db,a,s,row.id,first_clear=True)
        if relation_changes:rewards["relationships"]=relation_changes
    if s.get("mode") in ("arena","campaign","survival","boss","raid"):
        relation_changes=record_relationship_battle(db,a,s,row.id)
        if relation_changes:rewards["relationships"]=relation_changes
    from .crafting import reward_battle_materials
    materials=reward_battle_materials(db,a,row,s,rewards)
    if materials:rewards["materials"]=materials
    s["rewards"]=rewards;row.status="complete"
    from .factions import record_battle as record_faction_battle
    faction_changes=record_faction_battle(db,a,s)
    if faction_changes:rewards["factions"]=faction_changes
    from .regional_campaign import on_campaign_result
    regional=on_campaign_result(db,a,s,row.id)
    if regional:rewards["regional_campaign"]=regional
    from .quests import record_battle as record_quest_battle
    record_quest_battle(db,a,row,s)
    if regular:
        from .frontier_systems import record_battle as record_frontier_battle
        record_frontier_battle(db,a,s,row.id)
    from .farm_marks import reward_battle as reward_farm_marks
    n=reward_farm_marks(db,a,row,s)
    if n:rewards["farm_marks"]=n
@router.post("/battles/token-odds")
def preview_tokens(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    # Same authoritative encounter validation and formula as actual start.
    # No battle row, progress, token roll or currency mutation.
    if not is_progression(a) or b.mode not in REWARDED_MODES:return {"odds":None}
    s=build(db,a,b);return {"odds":custom_rules.token_odds(s,drop_odds(s))}

@router.post("/battles")
def start(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    with lock,gear_lock:
        s=with_token_odds(build(db,a,b),a);row=Battle(owner=a.id,mode=b.mode,state=s);db.add(row);db.commit();return battle_view(row,db,a)
@router.get("/battles")
def battles(limit:int=Query(50,ge=1,le=200),db=Depends(get_db),a:Account=Depends(account)):
    return [{"id":x.id,"mode":x.mode,"status":x.status,"winner":x.state["winner"],"round":x.state["round"],"created":x.created,"rewards":x.state.get("rewards"),"boss_id":x.state.get("boss_id"),"boss_tier":x.state.get("boss_tier"),"raid_id":x.state.get("raid_id"),"raid_stage":x.state.get("raid_stage"),"raid_total":x.state.get("raid_total"),"tower_floor":x.state.get("tower_floor"),"bounty_id":x.state.get("bounty_id"),"challenge_id":x.state.get("challenge_id"),"names":[u["name"] for u in x.state["units"]]} for x in db.scalars(select(Battle).where(Battle.owner==a.id).order_by(Battle.created.desc()).limit(limit))]
@router.get("/battles/{id}")
def battle(id:str,db=Depends(get_db),a:Account=Depends(account)):return battle_view(get_battle(db,id,a),db,a)
class Move(BaseModel):
    ability:str|None=None;target:str|None=None;steps:int=Field(default=1,ge=1,le=1000);auto:bool=False;revision:int|None=None
@router.post("/battles/{id}/move")
def move(id:str,b:Move,db=Depends(get_db),a:Account=Depends(account)):
    with lock,gear_lock:
        row=get_battle(db,id,a);db.refresh(row)
        s=copy.deepcopy(row.state)
        if row.status=="complete":return battle_view(row,db,a)
        if row.status!="active":raise HTTPException(409,"Battle is closed")
        revision=s.get("revision",0)
        if b.revision is not None and b.revision!=revision:raise HTTPException(409,"Battle updated; reload")
        try:
            if b.ability:
                if s.get("operation") and (not active(s) or s.get("control")=="auto" or (s.get("control") in ("A","B") and active(s)["side"]!=s["control"])):
                    raise HTTPException(422,"Only the selected team can use manual operation actions")
                if (s.get("campaign_elite") or s.get("mission_conditions") or s.get("scenario_path") or s.get("operation_path") or s.get("mode") in ("boss","raid","tower","bounty","daily_boss","weekly_challenge","nemesis","crisis") or (is_progression(a) and s.get("mode") in REWARDED_MODES)) and (s["control"]!="A" or not active(s) or active(s)["side"]!="A"):
                    raise HTTPException(422,"Only Team A can use manual abilities in rewarded battles")
                action(s,b.ability,b.target)
            elif b.auto:simulate(s,b.steps)
            else:ai(s)
        except ValueError as e:raise HTTPException(422,str(e))
        s=wave(s,db,a);s["revision"]=revision+1
        from .enemy_portraits import apply_snapshot_portraits
        s=apply_snapshot_portraits(db,a,s)
        settle(db,a,row,s);row.state=s;row.updated=now();db.commit();return battle_view(row,db,a)
@router.post("/battles/{id}/abandon")
def abandon(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with lock:
        row=get_battle(db,id,a)
        if row.status=="active":
            row.status="abandoned";s=copy.deepcopy(row.state);s["status"]="abandoned"
            if s.get("processes"):
                from .processes import finish as cancel_processes
                cancel_processes(s)
            row.state=s;db.commit()
        return battle_view(row,db,a)
class Sim(Start):
    count:int=Field(default=10,ge=1,le=1000)
@router.post("/simulate")
def simulations(b:Sim,db=Depends(get_db),a:Account=Depends(account)):
    # Real engine; no rewards or changes to characters.
    if b.mode=="raid" and b.count>100:raise HTTPException(422,"Raid simulation limit is 100")
    base=build(db,a,b);wins={"A":0,"B":0,"draw":0};rounds=0;damage={"A":0,"B":0};heal={"A":0,"B":0};tm=time.monotonic()
    for i in range(b.count):
        s=copy.deepcopy(base);s["seed"]=base["seed"]+i;simulate(s)
        if b.mode=="raid":
            # Simulate the full route, not just its first battle. No database or reward writes.
            for _ in range(s["raid_total"]-1):
                next_=wave(s)
                if next_ is s:break
                s=next_;simulate(s)
            raids.finish_summary(s)
            wins[s["winner"] or "draw"]+=1;rounds+=s["raid"].get("total_rounds",s["round"])
            for stage in s["raid"]["stage_results"]:
                for side in ("A","B"):
                    damage[side]+=stage["damage"][side];heal[side]+=stage["healing"][side]
        elif s.get("mission_conditions") and s["waves"]>1:
            for i_stage in range(s["waves"]):
                rounds+=s["round"]
                for u in s["units"]:damage[u["side"]]+=u["record"]["damage"];heal[u["side"]]+=u["record"]["healing"]
                if i_stage+1>=s["waves"]:break
                next_=wave(s)
                if next_ is s:break
                s=next_;simulate(s)
            wins[s["winner"] or "draw"]+=1
        else:
            wins[s["winner"] or "draw"]+=1;rounds+=s["round"]
            for u in s["units"]:damage[u["side"]]+=u["record"]["damage"];heal[u["side"]]+=u["record"]["healing"]
    return {"count":b.count,"wins":wins,"mean_rounds":round(rounds/b.count,2),"damage":damage,"healing":heal,"seconds":round(time.monotonic()-tm,3),"rewards":False}
