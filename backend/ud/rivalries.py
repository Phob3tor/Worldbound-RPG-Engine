"""Optional persistent rivals and replayable, multi-stage authored crisis runs.

Only the existing battle engine decides outcomes. No model output influences
enemy mechanics, rewards, stage completion or adaptation.
"""
from __future__ import annotations

import asyncio, copy, math, random, re, secrets
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select,func
from .auth import account
from .content import read,ranks,classes,DAMAGE,active_module_id,current_pack
from .db import Account,Character,Battle,Entry,Job,Media,Session,get_db,uid,now
from .gear_rules import gear_lock,equip_enemy
from .progression import CAP,is_progression,balances,LEGACY_TOKEN_IDS

router=APIRouter(prefix="/api")
NEMESIS="nemesis"
CRISIS="crisis_run"
LEDGER="crisis_progress"
KINDS={NEMESIS,CRISIS,LEDGER}
MAX_HISTORY=100
ADAPT_STEP=.045
ADAPT_CAP=.18
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
DIFFICULTIES=("easy","normal","hard","expert")

def validate(data):
    """Pure module discovery validation; both systems separately opt-in."""
    rules=data.get("world_rules",{});ns=rules.get("nemesis");cr=rules.get("crises")
    caps={r["rank"]:r["max_level"] for r in data["rarity"]}
    classes_={c["id"] for c in data.get("classes",[])}
    bosses={x["id"] for x in data.get("bosses",[])}
    scenes=set(data.get("prompts",{}).get("catalog",{}).get("scenes",{}))
    materials={x["id"] for x in data.get("gear_rules",{}).get("material_definitions",[])} or {"components","alloy","cores"}
    tokens={x["id"] for x in data.get("progression",{}).get("token_definitions",[])} or set(LEGACY_TOKEN_IDS)
    def need(ok,msg):
        if not ok:raise ValueError("Rivalries: "+msg)
    def integer(v,lo,hi,label):need(type(v) is int and lo<=v<=hi,label)
    def text(v,label,limit=2000):need(isinstance(v,str) and 0<len(v)<=limit,label)
    def identifiers(rows,label):
        need(isinstance(rows,list) and rows,label)
        seen=set()
        for row in rows:
            need(isinstance(row,dict) and isinstance(row.get("id"),str) and _ID.fullmatch(row["id"]) and row["id"] not in seen,label+" invalid/duplicate ID")
            seen.add(row["id"]);text(row.get("name"),label+" name",200)
        return seen
    def reward(r):
        need(isinstance(r,dict) and set(r)<={"promotion","training","xp","materials","tokens"},"invalid reward")
        for k in ("promotion","training","xp"):integer(r.get(k,0),0,10000,"reward "+k)
        for k,ids,limit in (("materials",materials,10000),("tokens",tokens,20)):
            vals=r.get(k,{});need(isinstance(vals,dict) and set(vals)<=ids,"unknown reward "+k)
            for x in vals.values():integer(x,0,limit,"reward "+k)
    def active(x):return x is not None and not (isinstance(x,dict) and x.get("enabled") is False)
    if active(ns):
        need(isinstance(ns,dict) and ns.get("enabled") is True,"invalid nemesis config")
        integer(ns.get("max_rivals",8),1,24,"nemesis limit");integer(ns.get("max_stage",5),1,12,"nemesis stages")
        integer(ns.get("rank",1),1,max(caps),"nemesis initial rank");need(ns.get("rank",1) in caps,"unknown nemesis rank")
        integer(ns.get("level",1),1,caps[ns.get("rank",1)],"nemesis initial level")
        integer(ns.get("stage_levels",3),1,20,"level growth");integer(ns.get("ally_count",1),0,4,"ally count")
        need(ns.get("background") in scenes,"unknown nemesis scene")
        for key in ("evolve_factions","evolve_covers"):
            need(type(ns.get(key,False)) is bool,"invalid optional rival evolution")
        if ns.get("evolve_factions"):
            need(not data.get("species") and data.get("factions",{}).get("assignment")=="explicit","rival faction evolution requires independent explicit affiliations")
        if ns.get("evolve_covers"):
            need(data.get("agent_identity",{}).get("enabled") is True,"rival cover evolution requires authored cover identities")
        for k in ("alias_prefixes","alias_suffixes"):
            vals=ns.get(k,[]);need(isinstance(vals,list) and len(vals)<=100,k)
            for v in vals:text(v,k,40)
        for k in ("portrait_hint","story_hint"):
            if ns.get(k):text(ns[k],k)
        reward(ns.get("reward",{}))
    if active(cr):
        need(isinstance(cr,dict) and cr.get("enabled") is True,"invalid crisis config")
        integer(cr.get("max_active",3),1,5,"crisis active limit");integer(cr.get("max_stages",5),2,8,"crisis stage limit")
        templates=cr.get("templates");identifiers(templates,"crisis templates");need(len(templates)<=100,"too many crisis templates")
        for t in templates:
            text(t.get("description"),"crisis description");reward(t.get("reward",{}))
            stages=t.get("stages");identifiers(stages,"crisis stages");need(2<=len(stages)<=cr.get("max_stages",5),"crisis stage count")
            for s in stages:
                text(s.get("description"),"stage description");scene=s.get("scenes")
                need(isinstance(scene,list) and scene and set(scene)<=scenes,"unknown stage scene")
                rank=s.get("rank");need(rank in caps and type(rank) is int,"unknown stage rank")
                integer(s.get("level"),1,caps[rank],"stage level");integer(s.get("size"),1,5,"stage size")
                integer(s.get("round_limit",40),1,100,"stage round limit")
                need(s.get("difficulty","normal") in DIFFICULTIES,"stage difficulty")
                ec=s.get("enemy_classes",[]);need(isinstance(ec,list) and set(ec)<=classes_,"unknown enemy class")
                b=s.get("boss_ids",[]);need(isinstance(b,list) and set(b)<=bosses,"unknown crisis boss")
                if b:need(s.get("boss_tier","street") in rules["boss_tiers"],"unknown crisis boss tier")

def config(kind):
    key="nemesis" if kind==NEMESIS else "crises"
    cfg=read("world_rules",{}).get(key,{})
    return cfg if isinstance(cfg,dict) and cfg.get("enabled") else None
def require(kind):
    cfg=config(kind)
    if not cfg:raise HTTPException(404,"This activity is not enabled in the current module")
    return cfg
def rows(db,a,kind):
    return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind).order_by(Entry.created.desc(),Entry.id.desc())))
def own(db,a,id,kind):
    require(kind);e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=kind:raise HTTPException(404,"Encounter not found")
    return e
def active_battle(db,a,e):
    b=db.get(Battle,e.data.get("current_battle")) if e.data.get("current_battle") else None
    return b if b and b.owner==a.id and b.status=="active" and b.state.get("rivalry_id")==e.id else None

def busy_members(db,a):
    busy=set()
    for row in db.scalars(select(Battle).where(Battle.owner==a.id,Battle.status=="active",Battle.mode.in_(("nemesis","crisis")))):
        busy.update(u["character"] for u in row.state.get("units",[]) if u.get("character"))
    return busy
def assert_available(db,a,members):
    if members and busy_members(db,a).intersection(members):
        raise HTTPException(409,"A selected recruit is already fighting a nemesis or crisis")

def ledger(db,a):
    e=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==LEDGER))
    return e,set(e.data.get("completed",[])) if e else set()
def complete_template(db,a,tid):
    e,done=ledger(db,a)
    if tid in done:return False
    done.add(tid)
    if e:e.data={"completed":sorted(done)}
    else:db.add(Entry(owner=a.id,kind=LEDGER,name="Crisis first clears",data={"completed":sorted(done)}))
    return True

def log_entry(d,**fields):
    d["history"]=[*d.get("history",[]),{"at":now(),**fields}][-MAX_HISTORY:]
def bounded_reward(cfg,scale=1):
    r=cfg.get("reward",{})
    return {**{k:round(r.get(k,0)*scale) for k in ("promotion","training","xp")},
            "materials":{k:round(v*scale) for k,v in r.get("materials",{}).items()},
            "tokens":dict(r.get("tokens",{}))}
def base_rival(seed,cfg):
    from .rpg import foundation,finalize,local_bio
    # Some restrictive modules may need a different seeded compatible roll.
    # Preserve the selected successful seed as part of the durable identity.
    b=foundation(seed,"custom",{"rank":cfg.get("rank",1)});b["level"]=cfg.get("level",1)
    ident=local_bio(b);rng=random.Random(seed^0xDD120)
    pp=cfg.get("alias_prefixes",[]);ss=cfg.get("alias_suffixes",[])
    if pp or ss:ident["alias"]=" ".join(x for x in (rng.choice(pp) if pp else "",rng.choice(ss) if ss else "") if x)[:100]
    return finalize(b,ident)
def rival_name(b):return ((b["identity"]["first_name"]+" "+b["identity"]["last_name"]).strip()).strip()
def evolve_rival_identity(state,stage,cfg):
    """Deterministic, optional evolution of a temporary rival copy only.

    The saved base identity, cultural group and name are never mutated. An
    eligible alternate affiliation is selected from the current rules and the
    usual learn/equip pipeline handles the changed mechanical requirements.
    """
    if stage<2:return
    if cfg.get("evolve_factions"):
        from .faction_rules import faction_for
        from .compatibility import candidates
        original=faction_for(state);cl=state["archetype"]
        supplied={k:v for k,v in state.get("groups",{}).items() if k!="faction"}
        options=[f for f in read("factions")["factions"] if f!=original and cl in candidates(f,groups=supplied,only_class=cl)]
        if options:
            random.Random(state["seed"]^0xA17D).shuffle(options)
            chosen=options[(stage-2)%len(options)]
            state["faction_id"]=chosen
            if "faction" in state.get("groups",{}):state["groups"]["faction"]=chosen
    if cfg.get("evolve_covers"):
        from .agent_identity import config as identity_config,assign,unlock,select_cover,cover_view
        assign(state)
        rules=identity_config()
        choices=[c for c in rules.get("covers",[]) if c["id"]!=rules.get("starting_cover") and state["level"]>=c["unlock_level"] and (not c["classes"] or state["archetype"] in c["classes"])]
        if choices:
            random.Random(state["seed"]^0xC047).shuffle(choices)
            chosen=choices[(stage-2)%len(choices)]
            unlock(state,chosen["id"]);select_cover(state,chosen["id"])
        cover=cover_view(state)
        if cover:state["rival_manifestation_label"]=cover["name"]

def rival_state(d,cfg):
    from .rpg import learn_abilities
    b=copy.deepcopy(d["base"]);stage=d["stage"]
    b["rank"]=min(max(ranks()),b["rank"]+(stage-1)//2)
    b["level"]=min(ranks()[b["rank"]]["max_level"],b["level"]+cfg.get("stage_levels",3)*(stage-1))
    for k,n in d.get("adaptations",{}).items():
        if k in b["resistances"]:
            start=b["resistances"][k]
            b["resistances"][k]=round(min(.65,max(start,min(.55,start+n))),3)
    from .frontier_systems import cfg as frontier_cfg
    for t in sorted(frontier_cfg().get("rival_transitions",[]),key=lambda x:x["stage"]):
        if stage>=t["stage"]:b["rival_manifestation"]=t["visual"];b["rival_manifestation_label"]=t["label"]
    evolve_rival_identity(b,stage,cfg)
    learn_abilities(b);b["equipment"]={};equip_enemy(b,b["seed"]+stage*8191)
    return b
def public_rival(db,a,e,cfg):
    from .rpg import stats
    from .groupings import group_fields
    from .faction_rules import faction_fields
    from .identity_rules import view as identity_view
    d=e.data;b=rival_state(d,cfg);ident=b["identity"];a_ = active_battle(db,a,e)
    job=latest_art(db,a.id,e.id)
    from .arena import _enemy_portraits
    portrait=d.get("image") or _enemy_portraits(db,a,[{"id":None,"name":rival_name(b),"state":b,"portrait":None}])[0].get("portrait")
    return {"id":e.id,"name":rival_name(b),"alias":ident.get("alias",""),"identity":ident,"story":d.get("story",""),
            "image":portrait,"private_image":d.get("image"),"stage":d["stage"],"max_stage":cfg.get("max_stage",5),"wins":d["wins"],"losses":d["losses"],"draws":d["draws"],"status":d["status"],
            "rank":b["rank"],"level":b["level"],"archetype":b["archetype"],"species":b.get("species"),"subtype":b.get("subtype"),"form":b.get("form"),
            "origin":b.get("origin"),**faction_fields(b),**group_fields(b),"thematic_identity":identity_view(b),"stats":stats(b),"resistances":b["resistances"],"adaptations":d.get("adaptations",{}),
            "abilities":b["loadout"],"passives":b["passives"],"manifestation":b.get("rival_manifestation_label"),"duel":bool(cfg.get("duel")),"equipment":b.get("equipment",{}),"history":d.get("history",[]),
            "battle_id":a_.id if a_ else None,"job":job_view(job),"reward":bounded_reward(cfg,1+.2*(d["stage"]-1))}
def templates(cfg):return {t["id"]:t for t in cfg["templates"]}
def stage_snapshots(t,seed):
    rng=random.Random(seed^0x8155);out=[]
    for s in t["stages"]:
        d={k:copy.deepcopy(s[k]) for k in ("id","name","description","rank","size")}
        d["level"]=max(1,min(ranks()[s["rank"]]["max_level"],s["level"]+rng.randint(-2,2)))
        d["difficulty"]=s.get("difficulty","normal");d["round_limit"]=s.get("round_limit",40);d["scene"]=rng.choice(s["scenes"])
        d["seed"]=rng.randrange(2147483648)
        d["enemy_classes"]=[rng.choice(s["enemy_classes"]) for _ in range(s["size"])] if s.get("enemy_classes") else []
        if s.get("boss_ids"):d["boss_id"]=rng.choice(s["boss_ids"]);d["boss_tier"]=s.get("boss_tier","street")
        out.append(d)
    return out
def public_crisis(db,a,e,cfg):
    from .arena import scene_media
    d=e.data;t=templates(cfg).get(d["template"]);a_=active_battle(db,a,e)
    stages=[]
    for s in d["stages"]:
        stages.append({**{k:v for k,v in s.items() if k!="seed"},"image":d.get("stage_images",{}).get(s["id"]) or scene_media(db,a,"generic:"+s["scene"],s["scene"]),"boss_image":d.get("boss_images",{}).get(s["id"])})
    _,cleared=ledger(db,a)
    return {"id":e.id,"template":d["template"],"name":t["name"] if t else e.name,"description":t["description"] if t else "",
            "story":d.get("story",""),"status":d["status"],"stages":stages,"stage_index":d["stage_index"],"history":d.get("history",[]),
            "first_clear_available":d["template"] not in cleared,"reward":bounded_reward(t or {}),"battle_id":a_.id if a_ else None,"job":job_view(latest_art(db,a.id,e.id))}

@router.get("/nemeses")
def nemeses(db=Depends(get_db),a:Account=Depends(account)):
    cfg=config(NEMESIS)
    if not cfg:return {"enabled":False,"rivals":[]}
    rs=rows(db,a,NEMESIS)
    from .expeditions import busy_members
    return {"enabled":True,"rivals":[public_rival(db,a,e,cfg) for e in rs],"max_rivals":cfg.get("max_rivals",8),"busy":sorted(busy_members(db,a))}
@router.post("/nemeses")
def discover(db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    cfg=require(NEMESIS)
    with lock,gear_lock:
        existing=rows(db,a,NEMESIS)
        if len(existing)>=cfg.get("max_rivals",8):raise HTTPException(409,"Rival gallery is full")
        names={rival_name(e.data["base"]).casefold() for e in existing}
        for _ in range(72):
            seed=secrets.randbelow(2147483648)
            try:b=base_rival(seed,cfg)
            except ValueError:continue
            if rival_name(b).casefold() not in names:break
        else:raise HTTPException(409,"Could not create a unique compatible rival")
        data={"seed":seed,"origin":uid(),"base":b,"stage":1,"wins":0,"losses":0,"draws":0,"status":"active","adaptations":{},"history":[],"current_battle":None,"image":None,"story":""}
        log_entry(data,event="discovered",stage=1)
        e=Entry(id=uid(),owner=a.id,kind=NEMESIS,name=rival_name(b),data=data);db.add(e);db.commit();return public_rival(db,a,e,cfg)

@router.get("/crises")
def crises(db=Depends(get_db),a:Account=Depends(account)):
    cfg=config(CRISIS)
    if not cfg:return {"enabled":False,"runs":[],"templates":[]}
    _,cleared=ledger(db,a)
    from .expeditions import busy_members
    return {"enabled":True,"templates":[{"id":t["id"],"name":t["name"],"description":t["description"],"stages":len(t["stages"]),"reward":t["reward"],"cleared":t["id"] in cleared} for t in cfg["templates"]],
            "runs":[public_crisis(db,a,e,cfg) for e in rows(db,a,CRISIS)[:100]],"max_active":cfg.get("max_active",3),"busy":sorted(busy_members(db,a))}
class CreateCrisis(BaseModel):
    template:str|None=None
@router.post("/crises")
def new_crisis(b:CreateCrisis=CreateCrisis(),db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    cfg=require(CRISIS)
    with lock,gear_lock:
        existing=rows(db,a,CRISIS);active=sum(e.data["status"]=="active" for e in existing)
        if active>=cfg.get("max_active",3):raise HTTPException(409,"Finish or cancel an active crisis first")
        seed=secrets.randbelow(2147483648);pool=templates(cfg)
        tid=b.template or random.Random(seed).choice(list(pool));t=pool.get(tid)
        if not t:raise HTTPException(404,"Unknown crisis template")
        # Preserve the ledger indefinitely and retain the most recent 100 runs.
        for old in existing[99:]:
            if old.data["status"]!="active":db.delete(old)
        d={"seed":seed,"origin":uid(),"template":tid,"stages":stage_snapshots(t,seed),"stage_index":0,"status":"active","history":[],"story":"","stage_images":{},"boss_images":{},"current_battle":None}
        log_entry(d,event="discovered",stage=1)
        e=Entry(id=uid(),owner=a.id,kind=CRISIS,name=t["name"],data=d);db.add(e);db.commit()
        return public_crisis(db,a,e,cfg)
@router.post("/crises/{id}/cancel")
def cancel_crisis(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    cfg=require(CRISIS)
    with lock,gear_lock:
        e=own(db,a,id,CRISIS)
        if e.data["status"]!="active":raise HTTPException(409,"Crisis already closed")
        if active_battle(db,a,e):raise HTTPException(409,"Abandon the active battle first")
        d=copy.deepcopy(e.data);d.update(status="cancelled",current_battle=None);log_entry(d,event="cancelled",stage=d["stage_index"]+1);e.data=d;db.commit()
        return public_crisis(db,a,e,cfg)

class Challenge(BaseModel):
    members:list[str]=Field(min_length=1,max_length=5)
    formation:dict=Field(default_factory=dict)
    control:Literal["A","auto"]="A"

def team(db,a,b):
    from .roster import own as own_character,display
    from .expeditions import assert_available as expedition_available,battle_busy
    from .farming import assert_available as farm_available
    if len(set(b.members))!=len(b.members):raise HTTPException(422,"Duplicate recruits")
    expedition_available(db,a,b.members);farm_available(db,a,b.members)
    if battle_busy(db,a).intersection(b.members):raise HTTPException(409,"A selected recruit is already fighting")
    aa=[own_character(db,id,a.id) for id in b.members]
    if any(c.enemy or c.archived for c in aa):raise HTTPException(422,"Choose active roster members")
    if set(b.formation)-set(b.members) or any(v not in ("front","mid","back") for v in b.formation.values()):raise HTTPException(422,"Invalid formation")
    return [display(c) for c in aa]

def random_opponent(seed,rank,level,archetype=None):
    from .rpg import foundation,finalize,local_bio
    for attempt in range(20):
        try:
            b=foundation((seed+attempt*941)%2147483648,"custom",{"rank":rank,**({"archetype":archetype} if archetype and attempt<16 else {})})
            b["level"]=min(level,ranks()[rank]["max_level"]);s=finalize(b,local_bio(b));equip_enemy(s)
            return {"id":None,"name":rival_name(s),"state":s,"portrait":None}
        except ValueError:continue
    raise HTTPException(422,"No compatible generated opponent")

def encounter(db,a,e,kind,b):
    from .arena import battle_view,scene_media,_enemy_portraits
    from .combat import make_battle
    from .synergies import factions_for
    from .relationships import relations_for
    from .world_rules import scene_condition
    from . import bosses
    cfg=require(kind)
    if e.data["status"]!="active":raise HTTPException(409,"Encounter already closed")
    if active_battle(db,a,e):raise HTTPException(409,"Resume or abandon the active encounter")
    d=copy.deepcopy(e.data);left=team(db,a,b);bs=None;fixed=None;duel=False
    if kind==NEMESIS:
        st=rival_state(d,cfg);stage=d["stage"];seed=(d["seed"]+stage*7919)%2147483648
        right=[{"id":None,"name":(st["identity"].get("alias") or rival_name(st)),"state":st,"portrait":d.get("image")}]
        duel=bool(cfg.get("duel"))
        if duel and len(left)!=1:raise HTTPException(422,"This rival challenges a single combatant")
        allies=0 if duel else min(4,cfg.get("ally_count",1),max(0,stage-1))
        for i in range(allies):
            right.append(random_opponent((seed+1079*(i+1))%2147483648,max(1,st["rank"]-1),max(1,st["level"]-2)))
        background=cfg["background"];difficulty="easy" if stage==1 else "normal" if stage<4 else "hard";round_limit=45
        rank,level,size=st["rank"],st["level"],len(right);image=scene_media(db,a,None,background)
        stage_label=f"Rival stage {stage}"
    else:
        stage=d["stage_index"]+1;s=d["stages"][stage-1];seed=s["seed"];background=s["scene"];difficulty=s["difficulty"];round_limit=s["round_limit"]
        rank,level,size=s["rank"],s["level"],s["size"]
        if s.get("boss_id"):
            boss=next((x for x in bosses.definitions() if x["id"]==s["boss_id"]),None)
            if not boss:raise HTTPException(409,"Crisis boss is no longer available")
            t=bosses.TIERS[s["boss_tier"]];tier={"id":s["boss_tier"],"label":t["label"],"tier_rules":dict(t),"rank":rank,"level":level,"size":size}
            bs=(boss,tier);right=bosses.opponents(boss,tier,seed);fixed="boss:"+boss["id"]
            right[0]["portrait"]=d.get("boss_images",{}).get(s["id"])
        else:right=[random_opponent((seed+7919*i)%2147483648,rank,level,s["enemy_classes"][i] if s["enemy_classes"] else None) for i in range(size)]
        image=d.get("stage_images",{}).get(s["id"]) or scene_media(db,a,"generic:"+background,background);stage_label=s["name"]
    right=_enemy_portraits(db,a,right,fixed)
    from .custom_combat_rules import snapshot
    try:
        state=make_battle(left,right,seed,"nemesis" if kind==NEMESIS else "crisis",difficulty,{"A":b.formation},b.control,round_limit,
                          synergy_factions=factions_for(db,a.id),relationship_pairs=relations_for(db,a.id,b.members),boss_setup=bs,scene_condition=scene_condition(background),duel=duel,custom_snapshot=snapshot(a))
    except ValueError as exc:raise HTTPException(422,str(exc))
    state.update({"rivalry_id":e.id,"rivalry_origin":d["origin"],"rivalry_stage":stage,"rivalry_name":e.name,"rivalry_stage_name":stage_label,
                  "reward_value":0,"mission":None,"free_progress":False,"background":background,"background_media":image,"wave":1,"waves":1,
                  "enemy_params":{"rank":rank,"level":level,"size":size},"prior_records":{},"original_a":copy.deepcopy(left),"formations":b.formation})
    row=Battle(id=uid(),owner=a.id,mode=state["mode"],state=state);db.add(row)
    d["current_battle"]=row.id
    if not any(h.get("event")=="first_encounter" for h in d.get("history",[])):
        log_entry(d,event="first_encounter",stage=stage,battle=row.id)
    e.data=d;db.commit();return battle_view(row,db,a)
@router.post("/nemeses/{id}/challenge")
def fight_nemesis(id:str,b:Challenge,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    with lock,gear_lock:return encounter(db,a,own(db,a,id,NEMESIS),NEMESIS,b)
@router.post("/crises/{id}/challenge")
def fight_crisis(id:str,b:Challenge,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import lock
    with lock,gear_lock:return encounter(db,a,own(db,a,id,CRISIS),CRISIS,b)

def damage_profile(s):
    """Actual retained damage events against the rival, excluding friendly
    damage, shield-only hits and unrelated minions. Never infer from lore."""
    by={};players={u["id"] for u in s["units"] if u["side"]=="A"}
    for e in s.get("log",[]):
        k=e.get("damage_type");amount=e.get("amount",0)
        if e.get("kind")=="damage" and e.get("target")=="B0" and e.get("actor") in players and k in DAMAGE and type(amount) in (int,float) and amount>0:
            by[k]=by.get(k,0)+int(amount)
    return by

def settle_encounter(db,a,row,s):
    """Called under the arena and gear locks exactly once at battle terminal."""
    kind=NEMESIS if s.get("mode")=="nemesis" else CRISIS
    e=db.get(Entry,s.get("rivalry_id"));empty={"promotion":0,"training":0,"xp":0,"materials":{},"tokens":{},"loot":[],"practice":True}
    s["rewards"]=empty;row.status="complete"
    if not e or e.owner!=a.id or e.kind!=kind or e.data.get("current_battle")!=row.id or e.data.get("status")!="active":return
    cfg=require(kind);d=copy.deepcopy(e.data);stage=s["rivalry_stage"];win=s["winner"]=="A";reward=None
    if kind==NEMESIS:
        if stage!=d["stage"]:return
        d["wins"]+=int(win);d["losses"]+=int(s["winner"]=="B");d["draws"]+=int(s["winner"]=="draw")
        profile=damage_profile(s);adaptation=None;new_abilities=[];identity_changes={}
        allies=sum(u["side"]=="B" and u["id"]!="B0" and not u.get("summon") and u["hp"]<=0 for u in s["units"])
        if win:
            reward=bounded_reward(cfg,1+.2*(stage-1));prior=rival_state(d,cfg);before=set(prior["abilities"])
            if stage>=cfg.get("max_stage",5):d["status"]="defeated"
            else:
                if profile:
                    typ=max(profile,key=profile.get)
                    if profile[typ]>=.4*sum(profile.values()):
                        old=d["adaptations"].get(typ,0);base=d["base"]["resistances"].get(typ,0)
                        cap=min(ADAPT_CAP,max(0,.55-base));new=round(min(cap,old+ADAPT_STEP),3)
                        if new>old:d["adaptations"][typ]=new;adaptation={"type":typ,"increase":round(new-old,3),"total":new}
                d["stage"]+=1;advanced=rival_state(d,cfg);new_abilities=sorted(set(advanced["abilities"])-before)
                if cfg.get("evolve_factions") and prior.get("faction_id")!=advanced.get("faction_id"):
                    identity_changes["rival_faction_change"]={"from":prior.get("faction_id"),"to":advanced.get("faction_id")}
                if cfg.get("evolve_covers"):
                    old=prior.get("agent_dossier",{}).get("active_cover");new=advanced.get("agent_dossier",{}).get("active_cover")
                    if old!=new:identity_changes["rival_cover_change"]={"from":old,"to":new}
        log_entry(d,event="victory" if win else "defeat" if s["winner"]=="B" else "draw",stage=stage,battle=row.id,rounds=s["round"],
                  damage_types=profile,allies_defeated=allies,adaptation=adaptation,new_abilities=new_abilities,final=d["status"]=="defeated",**identity_changes)
    else:
        if stage!=d["stage_index"]+1:return
        t=templates(cfg).get(d["template"])
        if not t:return
        log_entry(d,event="stage_cleared" if win else "stage_failed",stage=stage,battle=row.id,rounds=s["round"],winner=s["winner"])
        if win:
            d["stage_index"]+=1
            if d["stage_index"]==len(d["stages"]):
                d["status"]="complete";first=complete_template(db,a,d["template"])
                if first:reward=bounded_reward(t)
                log_entry(d,event="crisis_completed",stage=stage,battle=row.id,first_clear=first)
    d["current_battle"]=None;e.data=d
    if reward:
        from .gear import _change_materials
        from .rpg import add_xp
        db.refresh(a)
        from .custom_combat_rules import scale_reward_amounts,reward_scale,grant_tokens,reward_config
        reward=scale_reward_amounts(s,reward)
        actual={**reward,"practice":False,"first_clear":True,"loot":[],"tokens":{}}
        for k,field in (("promotion","points"),("training","training")):
            before=getattr(a,field);after=min(10_000_000,before+reward[k]);setattr(a,field,after);actual[k]=after-before
        actual["materials"]=_change_materials(db,a,{k:reward_scale(s,v,"material_amount") for k,v in reward["materials"].items()});wallet=balances(a)
        if reward_config(s) is not None:
            actual["tokens"]=grant_tokens(a,s,fixed=reward["tokens"])
        elif is_progression(a):
            for k,n in reward["tokens"].items():
                actual["tokens"][k]=min(n,CAP-wallet[k]);wallet[k]+=actual["tokens"][k]
            a.recruit_tokens=wallet
        for u in s["units"]:
            cid=u.get("character")
            if u["side"]!="A" or not cid:continue
            c=db.get(Character,cid)
            if not c or c.owner!=a.id or c.deleted:continue
            from .mastery import view as mastery_view,record_mastery
            from .chronicle import record,record_settled_battle
            st=copy.deepcopy(c.state);previous_mastery=mastery_view(st)["tier"];gained=add_xp(st,reward["xp"]);c.level=st["level"]
            if gained!=reward["xp"]:actual.setdefault("xp_by_character",{})[cid]=gained
            rec=st["combat"];rec["battles"]+=1;rec["wins"]+=1
            for key,n in u["record"].items():
                if key=="uses":
                    for id,v in n.items():rec["uses"][id]=rec["uses"].get(id,0)+v
                else:rec[key]=rec.get(key,0)+n
            record_mastery(st,u["record"],True)
            record_settled_battle(st,s,row.id,True,previous_mastery=previous_mastery)
            record(st,"nemesis_defeated" if kind==NEMESIS else "crisis_resolved",key=f"{d['origin']}:{stage}",details={"nemesis":e.name} if kind==NEMESIS else {"crisis":e.name})
            c.state=st
        s["rewards"]=actual
    from .frontier_systems import record_battle as record_frontier
    record_frontier(db,a,s,row.id)
    s["rivalry_result"]={"status":d["status"],"stage":d["stage"] if kind==NEMESIS else d["stage_index"],"event":d["history"][-1]}

def latest_art(db,owner,id):
    return db.scalar(select(Job).where(Job.owner==owner,Job.payload["rivalry_art"].as_boolean().is_(True),Job.payload["entity_id"].as_string()==id).order_by(Job.created.desc(),Job.id.desc()).limit(1))

def job_view(j):
    return None if not j else {"id":j.id,"status":j.status,"step":j.step,"error":j.error,"phase":j.payload.get("phase"),"applied":j.result.get("applied")}

class ArtRequest(BaseModel):
    phase:Literal["image","text"]="image"
    prompt:str=Field(default="",max_length=1500)
    stage:str|None=None
    target:Literal["scene","boss"]="scene"

class UploadRequest(BaseModel):
    media_id:str
    stage:str|None=None
    target:Literal["scene","boss"]="scene"

def art_stage(d,kind,stage):
    if kind==NEMESIS:return None
    id=stage or d["stages"][min(d["stage_index"],len(d["stages"])-1)]["id"]
    result=next((x for x in d["stages"] if x["id"]==id),None)
    if not result:raise HTTPException(422,"Unknown crisis stage")
    return result

def current_art(d,kind,phase,stage,target="scene"):
    if phase=="text":return d.get("story","")
    return d.get("image") if kind==NEMESIS else d.get("boss_images" if target=="boss" else "stage_images",{}).get(stage)

def set_art(d,kind,phase,stage,value,target="scene"):
    if phase=="text":d["story"]=value
    elif kind==NEMESIS:d["image"]=value
    else:d.setdefault("boss_images" if target=="boss" else "stage_images",{})[stage]=value

def enqueue_art(db,a,id,kind,b):
    from .jobs import queue_lock
    from .flux import queue_limit
    from .art_direction import image_settings
    from .generation_settings import normalize_generation_settings
    from .rpg import image_prompt
    cfg=require(kind)
    with queue_lock,gear_lock:
        e=own(db,a,id,kind);d=e.data;stage=art_stage(d,kind,b.stage);sid=stage["id"] if stage else None
        j=latest_art(db,a.id,id)
        if j and j.status in ("queued","running","paused"):raise HTTPException(409,"An encounter generation is already pending")
        pending=db.scalar(select(func.count()).select_from(Job).where(Job.owner==a.id,Job.status.in_(("queued","running","paused")))) or 0
        if pending>=queue_limit(a.settings):raise HTTPException(409,"Generation queue is full")
        s=normalize_generation_settings(a.settings);category="nemesis_portrait" if kind==NEMESIS else "crisis_background"
        seed=secrets.randbelow(2147483648)
        if b.target=="boss" and (kind!=CRISIS or not stage or not stage.get("boss_id")):raise HTTPException(422,"Selected stage has no boss")
        rule_subject=None
        if kind==NEMESIS:
            rule_subject=rival_state(d,cfg)
            subject=image_prompt(rule_subject)+". "+cfg.get("portrait_hint","")+" Original fictional rival, centered portrait, not based on a real person or existing franchise."
            facts={"name":e.name,"alias":d["base"]["identity"].get("alias"),"stage":d["stage"],"context":cfg.get("story_hint",""),"history":d.get("history",[])[-10:]}
        else:
            t=templates(cfg)[d["template"]];subject=f"Scene illustration for {t['name']}, {stage['name']}, {stage['description']}, location: {stage['scene']}. Wide clear environment without text."
            facts={"name":t["name"],"description":t["description"],"stages":[x["name"] for x in d["stages"]],"history":d.get("history",[])[-10:]}
            if b.target=="boss":
                from .bosses import definitions
                boss=next(x for x in definitions() if x["id"]==stage["boss_id"]);category="boss_portrait"
                subject=f"Original fictional boss portrait: {boss['name']}. {boss.get('description','')} Clear centered composition; no text."
        if b.phase=="image":
            if kind==CRISIS and b.target!="boss":s={**s,"width":512,"height":288}
            s=image_settings(s,category,overrides={"batch_size":1},subject=rule_subject)
        payload={"rivalry_art":True,"activity_kind":kind,"entity_id":id,"stage":sid,"target_art":b.target,"source":current_art(d,kind,b.phase,sid,b.target),"phase":b.phase,
                 "settings":s,"_category":category,"prompt":subject+" "+b.prompt,"facts":facts,"extra":b.prompt,"base":{"seed":seed},
                 "test":True,"queue_hidden":True,"generation":"portrait" if b.phase=="image" else "bio","module_id":active_module_id(),"content_pack":copy.deepcopy(current_pack())}
        db.add(Job(id=uid(),owner=a.id,payload=payload,result={}));db.commit()
        return public_rival(db,a,e,cfg) if kind==NEMESIS else public_crisis(db,a,e,cfg)

def upload_art(db,a,id,kind,b):
    cfg=require(kind)
    with gear_lock:
        e=own(db,a,id,kind);m=db.get(Media,b.media_id)
        if not m or m.owner!=a.id:raise HTTPException(404,"Image not found")
        d=copy.deepcopy(e.data);stage=art_stage(d,kind,b.stage)
        if b.target=="boss" and (kind!=CRISIS or not stage or not stage.get("boss_id")):raise HTTPException(422,"Selected stage has no boss")
        set_art(d,kind,"image",stage["id"] if stage else None,m.id,b.target);e.data=d;db.commit()
        return public_rival(db,a,e,cfg) if kind==NEMESIS else public_crisis(db,a,e,cfg)

@router.post("/nemeses/{id}/art")
def nemesis_art(id:str,b:ArtRequest,db=Depends(get_db),a:Account=Depends(account)):return enqueue_art(db,a,id,NEMESIS,b)
@router.post("/crises/{id}/art")
def crisis_art(id:str,b:ArtRequest,db=Depends(get_db),a:Account=Depends(account)):return enqueue_art(db,a,id,CRISIS,b)
@router.put("/nemeses/{id}/art")
def nemesis_upload(id:str,b:UploadRequest,db=Depends(get_db),a:Account=Depends(account)):return upload_art(db,a,id,NEMESIS,b)
@router.put("/crises/{id}/art")
def crisis_upload(id:str,b:UploadRequest,db=Depends(get_db),a:Account=Depends(account)):return upload_art(db,a,id,CRISIS,b)

async def execute_art(id,owner,payload,result):
    import json
    from .jobs import update,queue_lock
    from .art_direction import compose_prompt
    from .flux import image_graph,image_client,wait_image,download_image,release_after_image
    from .comfy import extract_output,profile_graph,validate_graph,WorkflowError
    from .media import store_image
    from . import llm_management as llm
    from .generation_timing import begin_phase
    s=payload["settings"];kind=payload["activity_kind"];phase=payload["phase"];category=payload["_category"]
    try:
        if phase=="image":
            composed=compose_prompt(s,category,payload["prompt"]);s={**s,"negative_prompt":" ".join(dict.fromkeys(x for x in (s.get("negative_prompt"),composed.get("negative_prompt")) if x))}
            _,p,g,_=image_graph(s,composed["prompt"],payload["base"]["seed"],composed=True)
            cl=image_client(s)
            if not result.get("portrait"):
                out=await wait_image(cl,g,s,result,persist=lambda patch,step:update(id,step=step,result=result),progress=lambda step:update(id,step=step))
                raw=await download_image(cl,extract_output(out,p),s)
                with Session() as db:
                    job=db.get(Job,id)
                    if not job or job.status=="cancelled":return
                    result["portrait"]=store_image(db,owner,raw,category,quality=s.get("jpeg_quality",80),format=s.get("output_format","jpeg"),compression=s.get("image_compression",True))
                    job.result=copy.deepcopy(result);db.commit()
                await release_after_image(cl,s)
            value=result["portrait"]
        else:
            begin_phase("text",s)
            cl=llm.llm_client(s)
            if not result.get("description"):
                for attempt in range(llm.retry_count(s)):
                    from .narrative_text import lang_label,json_facts
                    from .prompts import render
                    facts={**payload["facts"],"narrative_context":payload["extra"]}
                    language=lang_label(s.get("bio_language","en"))
                    params=llm.llm_params(s,render("asset_lore_system"),
                         "WORLDBOUND_ASSET_DESCRIPTION. Short original encounter lore. Write in "+language+". Facts: "+json_facts(facts),payload["base"]["seed"],attempt=attempt,truncated=result.get("lore_truncated",False),token_cap=512)
                    name=llm.profile_name(s);p,g,_=profile_graph(name,s.get("workflow_overrides",{}).get(name),params)
                    pid=result.get("text_prompt_id")
                    if not pid:
                        if result.get("text_submitting"):raise WorkflowError("Interrupted submission; retry manually")
                        errors=validate_graph(g,await cl.objects())
                        if errors:raise WorkflowError("; ".join(errors)[:2000])
                        result["text_submitting"]=True;update(id,step="lore: submitting",result=result)
                        pid=await cl.submit(g);result.update(text_prompt_id=pid,text_submitting=False);update(id,step="lore: submitted",result=result)
                    out=await cl.wait(pid,lambda step:update(id,step="lore: "+step))
                    try:result["description"]=llm.description_result(extract_output(out,p));break
                    except ValueError:
                        result["lore_truncated"]=llm.likely_truncated(extract_output(out,p),llm.extract_metrics(out,p))
                        result.pop("text_prompt_id",None);update(id,result=result,step="Invalid lore, retrying")
                if not result.get("description"):
                    if not llm.fallback_enabled(s):raise WorkflowError("Model did not return valid lore")
                    from .narrative_text import fallback_description
                    result["description"]=fallback_description(s.get("bio_language","en"),payload["facts"].get("name") or payload["facts"].get("label") or "Encounter");result["lore_fallback"]=True
            value=result["description"]
        with queue_lock,gear_lock,Session() as db:
            j=db.get(Job,id);e=db.get(Entry,payload["entity_id"])
            if not j or j.status=="cancelled":return
            result["applied"]=bool(e and e.owner==owner and e.kind==kind and current_art(e.data,kind,phase,payload.get("stage"),payload.get("target_art","scene"))==payload.get("source"))
            if result["applied"]:
                d=copy.deepcopy(e.data);set_art(d,kind,phase,payload.get("stage"),value,payload.get("target_art","scene"));e.data=d
            j.result=copy.deepcopy(result);j.status=j.step="complete";j.updated=now();j.error=None;db.commit()
    except asyncio.CancelledError:raise
    except Exception as exc:update(id,status="failed",step="failed",result=result,error=str(exc)[:2000])

def portable_records(entries,character_ids,media_ids,battle_ids,*,fresh=False):
    """Reconstruct mechanics from authored data, never import an active battle lock."""
    records={};origins=set();counts={NEMESIS:0,CRISIS:0,LEDGER:0};completed=set();ledger_id=None
    def need(ok,msg):
        if not ok:raise ValueError("Invalid rivalry archive: "+msg)
    def integer(v,lo,hi):return type(v) is int and lo<=v<=hi
    def media(v):
        need(v is None or isinstance(v,str) and v in media_ids,"missing image");return v
    for x in entries:
        kind=x.get("kind")
        if kind not in KINDS:continue
        cfg=config(kind);need(cfg is not None,"feature unavailable");d=x.get("data")
        id=x.get("id");need(isinstance(id,str) and id not in records and id not in character_ids and id not in media_ids,"duplicate ID")
        need(isinstance(d,dict),"missing state");counts[kind]+=1
        if kind==LEDGER:
            need(counts[kind]==1,"duplicate ledger");vals=d.get("completed")
            need(isinstance(vals,list) and all(isinstance(v,str) and v in templates(cfg) for v in vals) and len(vals)==len(set(vals)),"invalid ledger")
            completed.update(vals);ledger_id=id;records[id]={"completed":[]};continue
        seed=d.get("seed");origin=d.get("origin");need(integer(seed,0,2147483647),"seed");need(isinstance(origin,str) and 1<=len(origin)<=100 and origin not in origins,"origin");origins.add(origin)
        battle=d.get("current_battle");need(battle is None or isinstance(battle,str) and battle in battle_ids,"unknown active battle")
        story=d.get("story","");need(isinstance(story,str) and len(story)<=1200,"story")
        history=d.get("history",[]);need(isinstance(history,list) and len(history)<=MAX_HISTORY,"history")
        clean_history=[]
        allowed={"discovered","first_encounter","victory","defeat","draw","stage_cleared","stage_failed","crisis_completed","cancelled"}
        for h in history:
            need(isinstance(h,dict) and h.get("event") in allowed and integer(h.get("stage"),1,12),"history event")
            at=h.get("at");need(type(at) in (float,int) and math.isfinite(at) and 0<=at<=1e12,"history timestamp")
            clean={k:v for k,v in h.items() if k in ("event","stage","at")}
            if isinstance(h.get("battle"),str) and h["battle"] in battle_ids:clean["battle"]=h["battle"]
            for k in ("rounds","allies_defeated"):
                if integer(h.get(k),0,100):clean[k]=h[k]
            if h.get("winner") in ("A","B","draw"):clean["winner"]=h["winner"]
            for k in ("first_clear","final"):
                if type(h.get(k)) is bool:clean[k]=h[k]
            if isinstance(h.get("new_abilities"),list):
                from .content import abilities
                clean["new_abilities"]=[v for v in h["new_abilities"][:100] if isinstance(v,str) and v in abilities()]
            if isinstance(h.get("damage_types"),dict):clean["damage_types"]={k:v for k,v in h["damage_types"].items() if k in DAMAGE and integer(v,0,1000000000)}
            if isinstance(h.get("adaptation"),dict):
                a=h["adaptation"]
                if a.get("type") in DAMAGE and all(type(a.get(k)) in (int,float) and math.isfinite(a[k]) and 0<=a[k]<=ADAPT_CAP for k in ("increase","total")):clean["adaptation"]=a
            if kind==NEMESIS:
                available_ids={}
                if cfg.get("evolve_factions"):available_ids["rival_faction_change"]=set(read("factions")["factions"])
                if cfg.get("evolve_covers"):available_ids["rival_cover_change"]={v["id"] for v in read("agent_identity",{}).get("covers",[])}
                for field,known in available_ids.items():
                    val=h.get(field)
                    if isinstance(val,dict) and set(val)=={"from","to"} and all(isinstance(v,str) and v in known for v in val.values()) and val["from"]!=val["to"]:clean[field]=copy.deepcopy(val)
            clean_history.append(clean)
        val={"seed":seed,"origin":origin,"story":story,"history":clean_history,"current_battle":None}
        if kind==NEMESIS:
            maxstage=cfg.get("max_stage",5);wins=d.get("wins");stage=d.get("stage")
            need(integer(wins,0,maxstage) and stage==min(maxstage,wins+1),"stage progression")
            need(d.get("status")==("defeated" if wins==maxstage else "active"),"status")
            base=base_rival(seed,cfg);adapt=d.get("adaptations",{});need(isinstance(adapt,dict) and all(k in DAMAGE and type(v) in (int,float) and math.isfinite(v) and 0<=v<=min(ADAPT_CAP,max(0,.55-base["resistances"].get(k,0)))+1e-8 for k,v in adapt.items()),"adaptations")
            need(sum(adapt.values())<=min(wins,maxstage-1)*ADAPT_STEP+1e-8,"adaptation budget")
            need(all(integer(d.get(k),0,1000000) for k in ("losses","draws")),"encounter counters")
            val.update(base=base,stage=stage,wins=wins,losses=d["losses"],draws=d["draws"],status=d["status"],adaptations=adapt,image=media(d.get("image")))
        else:
            t=templates(cfg).get(d.get("template"));need(t is not None,"unknown crisis template")
            stages=stage_snapshots(t,seed);index=d.get("stage_index");status=d.get("status")
            need(integer(index,0,len(stages)) and status in ("complete","active","cancelled") and (status=="complete")==(index==len(stages)),"crisis progression")
            images=d.get("stage_images",{});need(isinstance(images,dict) and set(images)<={s["id"] for s in stages},"unknown stage image")
            boss_images=d.get("boss_images",{});need(isinstance(boss_images,dict) and set(boss_images)<={s["id"] for s in stages if s.get("boss_id")},"unknown stage boss image")
            if status=="complete":completed.add(t["id"])
            val.update(template=t["id"],stages=stages,stage_index=index,status="cancelled" if status=="active" and not fresh else status,stage_images={k:media(v) for k,v in images.items() if v is not None},boss_images={k:media(v) for k,v in boss_images.items() if v is not None})
        records[id]=val
    if counts[NEMESIS]:need(counts[NEMESIS]<=config(NEMESIS).get("max_rivals",8),"rival limit")
    need(counts[CRISIS]<=1000,"crisis history limit")
    if counts[CRISIS]:need(sum(v.get("status")=="active" for v in records.values() if "template" in v)<=config(CRISIS).get("max_active",3),"active crisis limit")
    if completed:need(ledger_id is not None,"missing first-clear ledger")
    if ledger_id:records[ledger_id]["completed"]=sorted(completed)
    return records

def restore_record(db,a,id,kind,name,canonical,ids):
    """Sandbox merges cannot regress reward progress or duplicate origin records."""
    cfg=config(kind);d=copy.deepcopy(canonical)
    if kind==LEDGER:
        e,done=ledger(db,a);done.update(d["completed"])
        if e:e.data={"completed":sorted(done)}
        else:db.add(Entry(id=ids.get(id,id),owner=a.id,kind=kind,name="Crisis first clears",data={"completed":sorted(done)}))
        return
    for h in d["history"]:
        if h.get("battle"):h["battle"]=ids.get(h["battle"])
    if kind==NEMESIS:
        d["image"]=ids.get(d.get("image"));name=rival_name(d["base"])
    else:
        d["stage_images"]={k:ids[v] for k,v in d["stage_images"].items() if v in ids};d["boss_images"]={k:ids[v] for k,v in d.get("boss_images",{}).items() if v in ids};name=templates(cfg)[d["template"]]["name"]
    existing=rows(db,a,kind);old=next((x for x in existing if x.data.get("origin")==d["origin"]),None)
    if old:
        prev=copy.deepcopy(old.data)
        if active_battle(db,a,old):return
        key="wins" if kind==NEMESIS else "stage_index"
        preferred=d if d[key]>prev[key] else prev
        if kind==NEMESIS:
            preferred["image"]=preferred.get("image") or prev.get("image") or d.get("image")
            for k in ("losses","draws"):preferred[k]=max(prev[k],d[k])
        else:
            preferred["stage_images"]={**d["stage_images"],**prev["stage_images"]};preferred["boss_images"]={**d.get("boss_images",{}),**prev.get("boss_images",{})}
        old.data=preferred;return
    if kind==NEMESIS and len(existing)>=cfg.get("max_rivals",8):raise ValueError("Rival gallery capacity exceeded")
    if kind==CRISIS and len(existing)>=1000:raise ValueError("Crisis history capacity exceeded")
    db.add(Entry(id=ids.get(id,id),owner=a.id,kind=kind,name=name,data=d))
