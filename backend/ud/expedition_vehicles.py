"""Optional module-authored expedition vehicles, crew and separate upgrade economy.

Vehicles never participate in tactical combat. Every deployment is an offline
server-clock expedition using the same character availability locks and rewards.
"""
from __future__ import annotations

import asyncio,copy,math,random,re,secrets
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select,func
from .auth import account
from .content import read,active_module_id,current_pack
from .db import Account,Character,Entry,Job,Media,Session,get_db,now,uid
from .gear_rules import gear_lock
from .progression import CAP,is_progression

router=APIRouter(prefix="/api/expedition-vehicles")
KIND="expedition_vehicle"
STATS=("durability","speed","maneuver","cargo","crew","armament")
BENEFITS=("duration","reward","materials","success","event")
RISKS={"cautious":{"duration":1.1,"success":.08,"reward":.9,"event":.35},
       "balanced":{"duration":1.0,"success":0,"reward":1.0,"event":.55},
       "bold":{"duration":.95,"success":-.1,"reward":1.15,"event":.8}}
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
MAX_PART_LEVEL=5
MAX_CREW=9

def validate(data):
    """Pure module discovery validation. Missing section is opt-out."""
    cfg=data.get("world_rules",{}).get("expedition_vehicles")
    routes=data.get("world_rules",{}).get("expeditions",[])
    def need(ok,msg):
        if not ok:raise ValueError("Expedition vehicles: "+msg)
    if cfg is None or isinstance(cfg,dict) and cfg.get("enabled") is False:
        need(not any(r.get("vehicle") for r in routes),"vehicle routes require enabled vehicle configuration")
        return
    need(isinstance(cfg,dict) and cfg.get("enabled") is True,"invalid optional configuration")
    def num(value,lo,hi,label,integer=False):
        need((type(value) is int if integer else type(value) in (float,int)) and math.isfinite(value) and lo<=value<=hi,label)
    def text(value,label,limit=1000):need(isinstance(value,str) and 0<len(value)<=limit,label)
    def rows(name,lo,hi):
        values=cfg.get(name);need(isinstance(values,list) and lo<=len(values)<=hi,"invalid "+name)
        out={}
        for row in values:
            need(isinstance(row,dict) and isinstance(row.get("id"),str) and _ID.fullmatch(row["id"]) and row["id"] not in out,"invalid/duplicate "+name+" ID")
            text(row.get("name"),name+" name",200);out[row["id"]]=row
        return out
    materials={x["id"] for x in data.get("gear_rules",{}).get("material_definitions",[])} or {"components","alloy","cores"}
    attrs={x["id"] for x in data.get("character_rules",{}).get("attributes",[])}
    if not attrs:
        from .character_rules import LEGACY_ATTRS
        attrs=set(LEGACY_ATTRS)
    classes={c["id"] for c in data.get("classes",[])}
    def cost(c):
        need(isinstance(c,dict) and set(c)<={"promotion","materials"},"invalid cost")
        num(c.get("promotion",0),0,100000,"promotion cost",True)
        m=c.get("materials",{});need(isinstance(m,dict) and set(m)<=materials,"unknown cost material")
        for v in m.values():num(v,0,100000,"material cost",True)
    text(cfg.get("name"),"vehicle plural label",100);text(cfg.get("singular"),"vehicle label",100)
    num(cfg.get("max_level",30),1,100,"maximum vehicle level",True)
    num(cfg.get("max_owned",8),1,20,"maximum vehicles",True)
    labels=cfg.get("stats_labels",{});need(isinstance(labels,dict) and set(labels)<=set(STATS),"invalid stat labels")
    for v in labels.values():text(v,"stat label",100)
    types=rows("types",1,40);slots=rows("slots",1,20);parts=rows("equipment",1,200);roles=rows("roles",1,MAX_CREW);events=rows("events",1,100)
    need(cfg.get("starter_type") in types,"unknown starter type")
    for t in types.values():
        text(t.get("description"),"vehicle type description");text(t.get("portrait_prompt"),"vehicle portrait prompt",2000)
        num(t.get("quality"),1,6,"quality",True);num(t.get("min_level",1),1,cfg.get("max_level",30),"vehicle type minimum level",True);cost(t.get("cost",{}))
        stats=t.get("stats");need(isinstance(stats,dict) and set(stats)==set(STATS),"vehicle type stats")
        for k,v in stats.items():num(v,1 if k=="crew" else 0,MAX_CREW if k=="crew" else 100,k,True)
    need(types[cfg["starter_type"]].get("min_level",1)==1,"starter type must be available at level 1")
    for p in parts.values():
        need(p.get("slot") in slots,"unknown vehicle equipment slot");text(p.get("description"),"vehicle equipment description")
        cost(p.get("cost",{}));num(p.get("min_level",1),1,cfg.get("max_level",30),"equipment minimum level",True)
        bonuses=p.get("bonuses");need(isinstance(bonuses,dict) and bonuses and set(bonuses)<=set(STATS)-{"crew"},"invalid vehicle equipment bonuses")
        for v in bonuses.values():num(v,0,30,"vehicle equipment bonus",True)
    for r in roles.values():
        aa=r.get("attributes");need(isinstance(aa,list) and aa and set(aa)<=attrs,"unknown crew primary attribute")
        cc=r.get("classes",[]);need(isinstance(cc,list) and set(cc)<=classes,"unknown preferred crew class")
        need(r.get("benefit") in BENEFITS,"unknown crew benefit");num(r.get("weight"),.01,.2,"crew role weight")
    for e in events.values():
        text(e.get("description"),"expedition event description");need(e.get("kind") in ("bonus","hazard","neutral"),"unknown event kind")
        for k in ("reward_bonus","material_bonus","success_bonus"):num(e.get(k,0),-.3,.4,"event "+k)
        num(e.get("weight",1),.01,100,"event weight")
    for r in routes:
        v=r.get("vehicle")
        if not v:continue
        need(isinstance(v,dict),"invalid vehicle route")
        rr=v.get("required_roles",[]);need(isinstance(rr,list) and len(rr)==len(set(rr)) and set(rr)<=set(roles),"unknown/duplicate required role")
        num(v.get("min_vehicle_level",1),1,cfg.get("max_level",30),"required vehicle level",True)
        num(v.get("min_quality",1),1,6,"required vehicle quality",True);num(v.get("success_chance",1),.1,1,"success probability")
        for k in ("xp","member_xp"):num(v.get(k,0),0,10000,k,True)
        need(isinstance(v.get("events",[]),list) and set(v.get("events",[]))<=set(events),"unknown route event")
        need(max(r["size"],len(rr))<=max(t["stats"]["crew"] for t in types.values()),"route crew capacity unattainable")
        eligible=[t for t in types.values() if t["quality"]>=v.get("min_quality",1) and t["stats"]["crew"]>=max(r["size"],len(rr))]
        need(bool(eligible),"route has no compatible vehicle type")

def configuration():
    cfg=read("world_rules",{}).get("expedition_vehicles",{})
    return cfg if cfg.get("enabled") else None

def required_config():
    cfg=configuration()
    if not cfg:raise HTTPException(404,"Expedition vehicles are not available in this module")
    return cfg

def definitions(cfg,name):return {x["id"]:x for x in cfg[name]}
def fleet(db,a):return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND).order_by(Entry.created,Entry.id)))
def owned(db,a,id):
    required_config();e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=KIND:raise HTTPException(404,"Expedition vehicle not found")
    return e

def active_vehicle_ids(db,a):
    from .expeditions import KIND as EXPEDITION
    active={e.data.get("vehicle_id") for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==EXPEDITION,Entry.data["status"].as_string()=="active")) if e.data.get("vehicle_id")}
    if read("expedition_journeys",{}).get("enabled"):
        from .expedition_journeys import busy_vehicles
        active|=set(busy_vehicles(db,a))
    return active

def available(db,a,e):
    if e.id in active_vehicle_ids(db,a):raise HTTPException(409,"Vehicle is away on an expedition")

def cost_scaled(cost,level=1):
    return {"promotion":int(cost.get("promotion",0)*level),"materials":{k:int(v*level) for k,v in cost.get("materials",{}).items()}}
def charge(db,a,cost):
    from .gear import materials_balance,_change_materials
    db.refresh(a);m=materials_balance(db,a.id)
    if a.points<cost["promotion"] or any(m.get(k,0)<v for k,v in cost["materials"].items()):
        raise HTTPException(409,"Insufficient promotion points or materials")
    a.points-=cost["promotion"]
    _change_materials(db,a,{k:-v for k,v in cost["materials"].items()})

def clean_name(name):
    if not isinstance(name,str) or not name.strip() or len(name.strip())>100 or any(ord(c)<32 for c in name):
        raise ValueError("Invalid vehicle name")
    return name.strip()

def stats(d,cfg):
    t=definitions(cfg,"types")[d["type"]];s={k:t["stats"][k] for k in STATS}
    for k in STATS:
        if k!="crew":s[k]+=round((d["level"]-1)*1.25)
    parts=definitions(cfg,"equipment")
    for slot,pid in d.get("equipment",{}).items():
        p=parts.get(pid)
        if not p or p["slot"]!=slot:continue
        grade=d.get("parts",{}).get(pid,1)
        for k,n in p["bonuses"].items():s[k]+=round(n*(1+.25*(grade-1)))
    return {k:min(MAX_CREW if k=="crew" else 180,v) for k,v in s.items()}

def needed(level):return 80+40*level
def award_xp(d,xp,cfg):
    d=copy.deepcopy(d);d["xp"]+=max(0,int(xp));cap=cfg.get("max_level",30)
    while d["level"]<cap and d["xp"]>=needed(d["level"]):
        d["xp"]-=needed(d["level"]);d["level"]+=1
    if d["level"]==cap:d["xp"]=min(d["xp"],needed(cap))
    return d

def crew_strength(state,role):
    from .rpg import primary
    p=primary(state)
    score=sum(p.get(k,0) for k in role["attributes"])/len(role["attributes"])
    # All classes may contribute; authored specialist classes add proficiency.
    return round(min(1,max(.05,score/100+(.25 if state.get("archetype") in role.get("classes",[]) else 0))),3)

def crew_contributions(db,a,e,cfg):
    roles=definitions(cfg,"roles");members={};strengths={};bonuses={k:0. for k in BENEFITS}
    for role,cid in e.data.get("crew",{}).items():
        c=db.get(Character,cid)
        if role not in roles or not c or c.owner!=a.id or c.deleted or c.archived or c.enemy:continue
        score=crew_strength(c.state,roles[role]);strengths[role]=score
        members[role]={"id":c.id,"name":c.name,"rank":c.rank,"level":c.level,"archetype":c.archetype,"portrait":c.portrait}
        bonuses[roles[role]["benefit"]]+=score*roles[role]["weight"]
    return members,strengths,{k:round(min(.35,v),4) for k,v in bonuses.items()}

def latest_art(db,owner,id):
    return db.scalar(select(Job).where(Job.owner==owner,Job.payload["vehicle_art"].as_boolean().is_(True),Job.payload["vehicle_id"].as_string()==id).order_by(Job.created.desc(),Job.id.desc()).limit(1))

def view(db,a,e,cfg,busy=None):
    d=e.data;t=definitions(cfg,"types")[d["type"]];members,strengths,bonus=crew_contributions(db,a,e,cfg)
    j=latest_art(db,a.id,e.id)
    type_image={}
    if read("generation",{}).get("catalog_vehicle_types"):
        from .mission_backgrounds import background_for
        type_image={"type_image":background_for(db,a,"vehicle-type:"+d["type"])}
    return {"id":e.id,**type_image,**{k:copy.deepcopy(d.get(k)) for k in ("name","type","level","xp","crew","equipment","parts","image","image_needs_refresh")},
            "quality":t["quality"],"type_name":t["name"],"stats":stats(d,cfg),"max_level":cfg.get("max_level",30),"xp_needed":needed(d["level"]),
            "crew_members":members,"role_strength":strengths,"role_bonuses":bonus,"active":e.id in (active_vehicle_ids(db,a) if busy is None else busy),
            "image_job":None if not j else {"id":j.id,"status":j.status,"step":j.step,"error":j.error,"applied":j.result.get("applied")}}

@router.get("")
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    cfg=configuration()
    if not cfg:return {"enabled":False,"vehicles":[]}
    from .gear import materials_balance
    from .expeditions import busy_members
    busy=active_vehicle_ids(db,a);es=fleet(db,a)
    return {"enabled":True,"config":cfg,"vehicles":[view(db,a,e,cfg,busy) for e in es],"busy_members":sorted(busy_members(db,a)),
            "balance":{"promotion":a.points,"materials":materials_balance(db,a.id)}}

class Create(BaseModel):
    name:str=Field(min_length=1,max_length=100)
@router.post("")
def create(b:Create,db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import lock_pair
    cfg=required_config()
    with lock_pair(),gear_lock:
        es=fleet(db,a)
        if len(es)>=cfg.get("max_owned",8):raise HTTPException(409,"Vehicle limit reached")
        try:name=clean_name(b.name)
        except ValueError as ex:raise HTTPException(422,str(ex))
        t=definitions(cfg,"types")[cfg["starter_type"]]
        if es:charge(db,a,cost_scaled(t.get("cost",{})))
        data={"name":name,"type":t["id"],"level":1,"xp":0,"crew":{},"equipment":{},"parts":{},"image":None}
        row=Entry(id=uid(),owner=a.id,kind=KIND,name=name,data=data);db.add(row);db.commit();return view(db,a,row,cfg)

class Rename(BaseModel):
    name:str=Field(min_length=1,max_length=100)
@router.patch("/{id}")
def rename(id:str,b:Rename,db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import lock_pair
    cfg=required_config()
    with lock_pair(),gear_lock:
        e=owned(db,a,id);available(db,a,e)
        try:name=clean_name(b.name)
        except ValueError as ex:raise HTTPException(422,str(ex))
        e.name=name;e.data={**e.data,"name":name};db.commit();return view(db,a,e,cfg)

class Refit(BaseModel):
    type:str
@router.post("/{id}/refit")
def refit(id:str,b:Refit,db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import lock_pair
    cfg=required_config()
    with lock_pair(),gear_lock:
        e=owned(db,a,id);available(db,a,e);t=definitions(cfg,"types").get(b.type)
        if not t:raise HTTPException(404,"Unknown vehicle type")
        if e.data["type"]==b.type:raise HTTPException(409,"Already this vehicle type")
        if e.data["level"]<t.get("min_level",1):raise HTTPException(409,"Vehicle level too low")
        if len(e.data.get("crew",{}))>t["stats"]["crew"]:raise HTTPException(409,"Remove crew members before choosing this vehicle type")
        charge(db,a,cost_scaled(t.get("cost",{})))
        e.data={**e.data,"type":b.type,"image_needs_refresh":bool(e.data.get("image"))};db.commit()
        return view(db,a,e,cfg)

class Crew(BaseModel):
    role:str
    character:str|None=None
@router.patch("/{id}/crew")
def assign(id:str,b:Crew,db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import lock_pair,busy_members
    cfg=required_config()
    with lock_pair(),gear_lock:
        e=owned(db,a,id);available(db,a,e);roles=definitions(cfg,"roles")
        if b.role not in roles:raise HTTPException(404,"Unknown crew role")
        crew=dict(e.data.get("crew",{}))
        if not b.character:crew.pop(b.role,None)
        else:
            c=db.get(Character,b.character)
            if not c or c.owner!=a.id or c.deleted or c.archived or c.enemy:raise HTTPException(404,"Eligible recruit not found")
            if c.id in busy_members(db,a):raise HTTPException(409,"Recruit is already on an active assignment")
            if any(r.id!=e.id and c.id in r.data.get("crew",{}).values() for r in fleet(db,a)):raise HTTPException(409,"Recruit is assigned to another vehicle")
            # Move an existing role on this same vehicle, never duplicate.
            crew={k:v for k,v in crew.items() if v!=c.id};crew[b.role]=c.id
            if len(crew)>stats(e.data,cfg)["crew"]:raise HTTPException(409,"Vehicle crew capacity reached")
        e.data={**e.data,"crew":crew};db.commit();return view(db,a,e,cfg)

class Part(BaseModel):
    slot:str
    part:str|None=None
@router.post("/{id}/equipment")
def equip(id:str,b:Part,db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import lock_pair
    cfg=required_config()
    with lock_pair(),gear_lock:
        e=owned(db,a,id);available(db,a,e)
        if b.slot not in definitions(cfg,"slots"):raise HTTPException(404,"Unknown vehicle equipment slot")
        d=copy.deepcopy(e.data);parts=d["parts"];selected=d["equipment"]
        if not b.part:selected.pop(b.slot,None)
        else:
            p=definitions(cfg,"equipment").get(b.part)
            if not p or p["slot"]!=b.slot:raise HTTPException(422,"Equipment does not fit this vehicle slot")
            if d["level"]<p.get("min_level",1):raise HTTPException(409,"Vehicle level too low")
            if b.part not in parts:charge(db,a,cost_scaled(p.get("cost",{})));parts[b.part]=1
            selected[b.slot]=b.part
        e.data=d;db.commit();return view(db,a,e,cfg)

@router.post("/{id}/equipment/{part}/upgrade")
def upgrade_part(id:str,part:str,db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import lock_pair
    cfg=required_config()
    with lock_pair(),gear_lock:
        e=owned(db,a,id);available(db,a,e);d=copy.deepcopy(e.data);p=definitions(cfg,"equipment").get(part)
        grade=d["parts"].get(part)
        if not p or grade is None:raise HTTPException(404,"Vehicle equipment not owned")
        if grade>=MAX_PART_LEVEL:raise HTTPException(409,"Equipment already at maximum grade")
        charge(db,a,cost_scaled(p.get("cost",{}),grade+1));d["parts"][part]=grade+1
        e.data=d;db.commit();return view(db,a,e,cfg)

def route_snapshot(db,a,e,r,risk,seed):
    """Validate all assigned recruits and calculate a bounded server-side
    deployment snapshot; all assignments participate, even optional roles."""
    cfg=required_config();v=r["vehicle"];available(db,a,e)
    d=e.data;t=definitions(cfg,"types")[d["type"]]
    if d["level"]<v.get("min_vehicle_level",1) or t["quality"]<v.get("min_quality",1):
        raise HTTPException(422,"Vehicle does not meet the route requirements")
    crew,strengths,role_bonus=crew_contributions(db,a,e,cfg);members=[c["id"] for c in crew.values()]
    if len(crew)!=len(d.get("crew",{})):raise HTTPException(422,"Replace unavailable crew members")
    if len(members)<r["size"] or len(members)>stats(d,cfg)["crew"] or not set(v.get("required_roles",[]))<=set(crew):
        raise HTTPException(422,"Assign the required crew roles")
    if len(set(members))!=len(members):raise HTTPException(422,"Crew assignments must be unique")
    for c in crew.values():
        if c["rank"]<r["rank"] or c["level"]<r["level"]:raise HTTPException(422,"Crew member does not meet this route’s requirements")
    s=stats(d,cfg);choice=RISKS[risk]
    duration=round(max(.55,min(1.2,(1-min(.40,s["speed"]/400+role_bonus["duration"]))*choice["duration"])),4)
    reward=round(max(.7,min(1.6,(1+s["cargo"]/500+role_bonus["reward"])*choice["reward"])),4)
    materials=round(max(.7,min(1.6,1+s["cargo"]/600+role_bonus["materials"])),4)
    success=round(max(.1,min(1.,v.get("success_chance",1)+s["durability"]/1200+s["maneuver"]/1800+s["armament"]/1700+role_bonus["success"]+choice["success"])),4)
    snapshot={"type":t["id"],"name":d["name"],"level":d["level"],"quality":t["quality"],"roles":{k:c["id"] for k,c in crew.items()},
              "risk":risk,"seed":seed,"duration_factor":duration,"reward_factor":reward,"material_factor":materials,"success_chance":success,
              "event_protection":role_bonus["event"],"strengths":strengths}
    return snapshot,members

def duration_for(r,snap):return max(60,round(r["seconds"]*snap["duration_factor"]))
def round_amount(x):return max(0,int(math.floor(float(x)+.5)))

def adjusted_reward(base,snap,event=None,success=True):
    event=event or {};factor=snap["reward_factor"]*(1+event.get("reward_bonus",0))
    mat=snap["material_factor"]*(1+event.get("material_bonus",0))
    if not success:factor*=.25;mat*=.25
    return {**base,"promotion":round_amount(base["promotion"]*min(2.2,max(0,factor))),
            "training":round_amount(base["training"]*min(2.2,max(0,factor))),
            "materials":{k:round_amount(v*min(2.2,max(0,mat))) for k,v in base["materials"].items()},
            "tokens":copy.deepcopy(base["tokens"]) if success else {}}

def outcome(r,snap,cfg):
    rng=random.Random(snap["seed"]);v=r["vehicle"];chance=RISKS[snap["risk"]]["event"]
    events=[definitions(cfg,"events")[id] for id in v.get("events",[])];event=None
    if events and rng.random()<chance:
        event=rng.choices(events,weights=[max(.01,x.get("weight",1)*(1-snap["event_protection"]*2 if x["kind"]=="hazard" else 1+snap["event_protection"])) for x in events],k=1)[0]
    success=rng.random()<max(.1,min(1,snap["success_chance"]+(event or {}).get("success_bonus",0)))
    return {"success":success,"event":copy.deepcopy(event) if event else None,
            "vehicle_xp":round_amount(v.get("xp",0)*(1 if success else .35)),
            "member_xp":round_amount(v.get("member_xp",0)*(1 if success else .35))}

@router.get("/{id}/preview")
def preview(id:str,route_id:str,risk:Literal["cautious","balanced","bold"]="balanced",db=Depends(get_db),a:Account=Depends(account)):
    from .expeditions import route,busy_members,reward_for,trait_bonus,trait_reward
    e=owned(db,a,id);r=route(route_id)
    if not r.get("vehicle"):raise HTTPException(422,"This route does not use a vehicle")
    snapshot,members=route_snapshot(db,a,e,r,risk,0)
    if busy_members(db,a).intersection(members):raise HTTPException(409,"Crew member already on an active assignment")
    reward=adjusted_reward(reward_for(r,a),snapshot)
    reward=trait_reward(reward,trait_bonus([db.get(Character,cid) for cid in members]))
    snapshot.pop("seed",None)
    return {"duration_seconds":duration_for(r,snapshot),"reward":reward,"snapshot":snapshot,"event_chance":RISKS[risk]["event"] if r["vehicle"].get("events") else 0}

class ArtRequest(BaseModel):
    prompt:str=Field(default="",max_length=1500)
    seed:int|None=Field(default=None,ge=0,le=2147483647)
@router.post("/{id}/portrait")
def queue_art(id:str,b:ArtRequest=ArtRequest(),db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    from .flux import queue_limit
    from .art_direction import image_settings
    from .generation_settings import normalize_generation_settings
    cfg=required_config()
    with queue_lock,gear_lock:
        e=owned(db,a,id);j=latest_art(db,a.id,e.id)
        if j and j.status in ("queued","running"):raise HTTPException(409,"Vehicle image generation already pending")
        if j and j.status=="failed" and "Timed out" in (j.error or "") and j.result.get("portrait_prompt_id") and j.payload.get("source_image")==e.data.get("image") and j.payload.get("vehicle_type")==e.data["type"]:
            j.status="queued";j.step="retrying";j.error=None;j.updated=now();db.commit();return view(db,a,e,cfg)
        pending=db.scalar(select(func.count(Job.id)).where(Job.owner==a.id,Job.status.in_(("queued","running"))))
        if pending>=queue_limit(a.settings):raise HTTPException(409,"Generation queue is full")
        t=definitions(cfg,"types")[e.data["type"]]
        s=normalize_generation_settings(a.settings)
        # Vehicle-specific landscape defaults; configured category overrides
        # can intentionally request a different resolution/art workflow.
        s=image_settings({**s,"width":512,"height":288},"vehicle_portrait")
        seed=b.seed if b.seed is not None else secrets.randbelow(2147483648)
        if b.seed is not None:s={**s,"seed_mode":"fixed","seed":seed}
        else:s={**s,"_random_image_seed":seed}
        prompt=f"Expedition vehicle portrait: {t['name']}. {t['portrait_prompt']} One complete vehicle, centered clear silhouette, three-quarter wide view. {b.prompt.strip()}"
        db.add(Job(id=uid(),owner=a.id,payload={"vehicle_art":True,"vehicle_id":e.id,"vehicle_type":e.data["type"],"source_image":e.data.get("image"),
                    "prompt":prompt,"settings":s,"base":{"seed":seed},"test":True,"queue_hidden":True,"generation":"portrait","module_id":active_module_id(),"content_pack":copy.deepcopy(current_pack())},result={}))
        db.commit();return view(db,a,e,cfg)

class UploadArt(BaseModel):
    media_id:str
@router.put("/{id}/portrait")
def upload_art(id:str,b:UploadArt,db=Depends(get_db),a:Account=Depends(account)):
    cfg=required_config()
    with gear_lock:
        e=owned(db,a,id);m=db.get(Media,b.media_id)
        if not m or m.owner!=a.id:raise HTTPException(404,"Image not found")
        e.data={**e.data,"image":m.id,"image_needs_refresh":False};db.commit();return view(db,a,e,cfg)

@router.post("/{id}/portrait/cancel")
def cancel_art(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    cfg=required_config()
    with queue_lock,gear_lock:
        e=owned(db,a,id);j=latest_art(db,a.id,e.id)
        if not j or j.status!="queued":raise HTTPException(409,"Only queued vehicle images can be cancelled")
        j.status=j.step="cancelled";j.updated=now();db.commit();return view(db,a,e,cfg)

async def execute_vehicle_art(id,owner,payload,result):
    from .jobs import update,queue_lock
    from .art_direction import compose_prompt
    from .flux import image_graph,image_client,wait_image,download_image,release_after_image,graph_metadata
    from .comfy import extract_output,WorkflowError
    from .media import store_image
    s=payload["settings"]
    try:
        composed=compose_prompt(s,"vehicle_portrait",payload["prompt"])
        s={**s,"negative_prompt":" ".join(dict.fromkeys(x for x in (s.get("negative_prompt"),composed.get("negative_prompt")) if x))}
        _,p,g,_=image_graph(s,composed["prompt"],payload["base"]["seed"],composed=True)
        cl=image_client(s);result["metadata"]=graph_metadata(p,g,s)
        if not result.get("portrait"):
            out=await wait_image(cl,g,s,result,persist=lambda patch,step:update(id,step="vehicle portrait: "+step,result=result),
                                 progress=lambda step:update(id,step="vehicle portrait: "+step))
            raw=await download_image(cl,extract_output(out,p),s)
            with Session() as db:
                job=db.get(Job,id)
                if not job or job.status=="cancelled":return
                result["portrait"]=store_image(db,owner,raw,"expedition-vehicle",quality=s.get("jpeg_quality",80),format=s.get("output_format","jpeg"),compression=s.get("image_compression",True))
                job.result=copy.deepcopy(result);db.commit()
            await release_after_image(cl,s)
        with queue_lock,gear_lock,Session() as db:
            j=db.get(Job,id);e=db.get(Entry,payload["vehicle_id"])
            if not j or j.status=="cancelled":return
            # A user upload or hull refit while this image rendered wins.
            result["applied"]=bool(e and e.owner==owner and e.kind==KIND and e.data.get("image")==payload.get("source_image") and e.data.get("type")==payload.get("vehicle_type"))
            if result["applied"]:e.data={**e.data,"image":result["portrait"],"image_needs_refresh":False}
            j.result=copy.deepcopy(result);j.status=j.step="complete";j.updated=now();j.error=None;db.commit()
    except asyncio.CancelledError:raise
    except Exception as exc:update(id,status="failed",step="failed",result=result,error=str(exc)[:2000])

def portable_vehicle(d,character_ids,media_ids):
    """Validate only module-defined hulls, roles/slots/parts and owned image IDs."""
    cfg=configuration()
    if not cfg:raise ValueError("Unexpected expedition vehicle")
    name=clean_name(d.get("name"));types=definitions(cfg,"types");roles=definitions(cfg,"roles");parts=definitions(cfg,"equipment")
    tid=d.get("type")
    if tid not in types:raise ValueError("Unknown expedition vehicle type")
    level=d.get("level");xp=d.get("xp")
    if type(level) is not int or not types[tid].get("min_level",1)<=level<=cfg.get("max_level",30) or type(xp) is not int or not 0<=xp<=needed(level):raise ValueError("Invalid vehicle level or XP")
    crew=d.get("crew",{})
    if not isinstance(crew,dict) or not set(crew)<=set(roles) or len(crew)>types[tid]["stats"]["crew"] or len(set(crew.values()))!=len(crew) or any(not isinstance(v,str) or len(v)>100 for v in crew.values()):
        raise ValueError("Invalid vehicle crew")
    crew={k:v for k,v in crew.items() if v in character_ids}
    inventory=d.get("parts",{})
    if not isinstance(inventory,dict) or not set(inventory)<=set(parts) or any(type(v) is not int or not 1<=v<=MAX_PART_LEVEL or level<parts[k].get("min_level",1) for k,v in inventory.items()):raise ValueError("Invalid vehicle equipment inventory")
    equipped=d.get("equipment",{})
    if not isinstance(equipped,dict) or any(not isinstance(pid,str) or pid not in inventory or parts[pid]["slot"]!=slot for slot,pid in equipped.items()):raise ValueError("Invalid vehicle equipment slot")
    image=d.get("image")
    if image is not None and (not isinstance(image,str) or image not in media_ids):raise ValueError("Missing vehicle portrait")
    return {"name":name,"type":tid,"level":level,"xp":xp,"crew":crew,"parts":inventory,"equipment":equipped,"image":image,"image_needs_refresh":bool(d.get("image_needs_refresh"))}

def portable_snapshot(s,r,members):
    cfg=configuration()
    if not cfg or not isinstance(s,dict):raise ValueError("Vehicle snapshot unsupported")
    tid=s.get("type");t=definitions(cfg,"types").get(tid)
    level=s.get("level");q=s.get("quality")
    if not t or type(level) is not int or not t.get("min_level",1)<=level<=cfg.get("max_level",30) or level<r["vehicle"].get("min_vehicle_level",1) or q!=t["quality"] or q<r["vehicle"].get("min_quality",1):
        raise ValueError("Invalid expedition vehicle requirements")
    rr=s.get("roles")
    if not isinstance(rr,dict) or set(rr)==set() or not set(rr)<=set(definitions(cfg,"roles")) or len(rr)!=len(members) or set(rr.values())!=set(members) or not set(r["vehicle"].get("required_roles",[]))<=set(rr) or len(rr)>t["stats"]["crew"]:
        raise ValueError("Invalid expedition vehicle roles")
    risk=s.get("risk");seed=s.get("seed")
    if risk not in RISKS or type(seed) is not int or not 0<=seed<=2147483647:raise ValueError("Invalid expedition vehicle roll")
    clean={"type":tid,"name":clean_name(s.get("name")),"level":level,"quality":q,"roles":rr,"seed":seed,"risk":risk}
    for key,lo,hi in (("duration_factor",.55,1.2),("reward_factor",.7,1.6),("material_factor",.7,1.6),("success_chance",.1,1),("event_protection",0,.35)):
        v=s.get(key)
        if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Invalid vehicle expedition bonus")
        clean[key]=v
    strength=s.get("strengths",{})
    if not isinstance(strength,dict) or not set(strength)<=set(rr) or any(type(v) not in (float,int) or not math.isfinite(v) or not 0<=v<=1 for v in strength.values()):raise ValueError("Invalid crew proficiency")
    clean["strengths"]=strength
    return clean
