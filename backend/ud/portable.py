"""Portable, versioned and checksummed ZIP data. Never includes password hashes or sessions."""
import copy,io,json,hashlib,zipfile,math,time
from fastapi import APIRouter,Depends,HTTPException,UploadFile,File
from fastapi.responses import Response
from pydantic import BaseModel,Field
from sqlalchemy import select
from .generation_settings import normalize_generation_settings
from .db import Account,Character,Media,Entry,Battle,Job,get_db,uid,now
from .auth import account
from .progression import is_progression,balances,starter_tokens,validate_balances,TOKENS
from .jobs import queue_lock
from .config import MEDIA,WORKFLOWS
from .rpg import Biography,stats
from .talents import validate_state as validate_talents
from .content import ATTRS,DAMAGE,ranks,classes,abilities,read,active_module_id,pack_context,current_pack
from .module_registry import DEFAULT_MODULE,public_module,valid_module
from . import __version__
from .media import store_image,read_media_bytes
from .packs import validate
from .gear_rules import validate_gear,equipment_snapshot,gear_lock,validate_materials,MATERIAL_CAP,MATERIAL_KEYS,equipped_anchor,allowed_slots,valid_loadout,legacy_snapshot
from .enemy_portraits import KIND as ENEMY_CACHE, portable_cache_data, remap_cache_key
from .mission_backgrounds import KIND as BACKGROUND_CACHE, portable_background, remap_background_key
from .farming import KIND as CAMPAIGN_FARM, portable_data as portable_farm_data
from .relationships import validate_relation,pair_key
from .collection_gallery import KINDS as COLLECTION_KINDS, LOOT as COLLECTION_LOOT, validate_loot, validate_discovery, import_record as import_collection, sync_owner as sync_collection
from .notifications import KIND as NOTIFICATION_KIND, validate_state as validate_notifications, import_state as import_notifications
from .expeditions import portable_data as expedition_portable,reward_for as expedition_reward,route as expedition_route
router=APIRouter(prefix="/api/portable")
MAX_ZIP=100*1024*1024;MAX_UNPACKED=256*1024*1024
def sha(data):return hashlib.sha256(data).hexdigest()
def encoded(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def archive(files,kind):
    module=public_module(active_module_id())
    out=io.BytesIO();manifest={"format":"worldbound-rpg-engine","version":1,"kind":kind,"created":now(),"engine_version":__version__,"module_id":active_module_id(),"module_version":module.get("version","1.0.0"),"dependencies":module.get("dependencies",[]),"files":{k:{"sha256":sha(v),"size":len(v)} for k,v in files.items()}}
    if sum(len(v) for v in files.values())>MAX_UNPACKED:raise HTTPException(413,"Export exceeds portable ZIP limit; use full backup")
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json",encoded(manifest))
        for k,v in files.items():z.writestr(k,v)
    if len(out.getvalue())>MAX_ZIP:raise HTTPException(413,"Export exceeds 100 MiB")
    return out.getvalue()
def unpack(raw):
    if len(raw)>MAX_ZIP:raise ValueError("ZIP too large")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        if len(entries)>15000 or sum(x.file_size for x in entries)>MAX_UNPACKED:raise ValueError("ZIP exceeds limits")
        names=[x.filename for x in entries]
        if len(names)!=len(set(names)) or "manifest.json" not in names:raise ValueError("Invalid archive entries")
        for x in entries:
            if x.is_dir() or x.filename.startswith("/") or ".." in x.filename.split("/") or "\\" in x.filename or (x.external_attr>>16)&0o170000==0o120000:raise ValueError("Unsafe ZIP path")
        m=json.loads(z.read("manifest.json"))
        if m.get("format") not in ("underworld-dynasty","worldbound-rpg-engine") or m.get("version")!=1 or m.get("kind") not in ("profile","characters","teams","workflows"):raise ValueError("Unknown format or version")
        if m["format"]=="underworld-dynasty":
            m["module_id"]=DEFAULT_MODULE;m["module_version"]="1.0.0";m["dependencies"]=[]
        elif not all(isinstance(m.get(k),str) and m[k] for k in ("module_id","module_version","engine_version")):
            raise ValueError("Missing module metadata")
        if set(m["files"])!=set(names)-{"manifest.json"}:raise ValueError("Manifest files do not match")
        files={}
        for name,info in m["files"].items():
            b=z.read(name)
            if info.get("sha256")!=sha(b) or info.get("size")!=len(b):raise ValueError(f"Checksum mismatch: {name}")
            files[name]=b
        return m,files
def safe_settings(s):
    s=normalize_generation_settings(s)
    allowed={"language","bio_language","portrait_profile","bio_profile","width","height","steps","guidance","model","clip_l","t5","vae","lora","lora_strength","llm_model","temperature","max_tokens","llm_context_size","llm_gpu_layers","llm_keep_gpu_loaded","sandbox_free","avatar","private_art_history","private_art_current","private_art_manual","pity_enabled","pity_counts"}
    from .pity import validate_counts
    if "pity_counts" in s:s["pity_counts"]=validate_counts(s["pity_counts"])
    if "pity_enabled" in s and type(s["pity_enabled"]) is not bool:raise ValueError("Invalid pity setting")
    clean={k:v for k,v in s.items() if k in allowed}
    from .art_direction import portable_art_settings
    from .flux import validate_config
    from .llm_management import sanitize_preferences
    clean.update(portable_art_settings(s))
    if "flux_config" in s:
        cfg=validate_config(s["flux_config"])
        for lora in cfg.get("loras",[]):lora.pop("preview",None)
        clean["flux_config"]=cfg
    if "llm" in s:clean["llm"]=sanitize_preferences(s["llm"])
    return clean
def char_json(c):
    from .compatibility import freeze
    state=copy.deepcopy(c.state)
    freeze(state)  # attach existing-access evidence only to the exported copy
    return {"id":c.id,"name":c.name,"rank":c.rank,"level":c.level,"archetype":c.archetype,"state":state,"portrait":c.portrait,"favorite":c.favorite,"archived":c.archived,"deleted":c.deleted,"enemy":c.enemy,"created":c.created}
class Export(BaseModel):
    kind:str="profile";ids:list[str]=Field(default_factory=list,max_length=5000)
@router.post("/export")
def export(b:Export,db=Depends(get_db),a:Account=Depends(account)):
    # Freeze recruitment payments/finalization and battle/gear settlement while
    # capturing the wallet, characters and jobs.
    with queue_lock,gear_lock:
        db.refresh(a)
        if b.kind=="profile":
            sync_collection(db,a.id);db.commit()
        return _export(b,db,a)

def _export(b,db,a):
    if b.kind not in ("profile","characters","teams"):raise HTTPException(422,"Unsupported export kind")
    c=list(db.scalars(select(Character).where(Character.owner==a.id)))
    e=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind.notin_(("import_receipt","art_generation_plan")))))
    if b.kind=="characters":
        c=[x for x in c if x.id in b.ids];e=[]
    if b.kind=="teams":
        e=[x for x in e if x.kind=="team" and x.id in b.ids];ids={id for t in e for id in t.data["members"]};c=[x for x in c if x.id in ids]
    if b.kind!="profile" and not c:raise HTTPException(422,"Choose characters/teams")
    if b.kind!="profile":
        # A standalone character/team travels with the unique gear it is wearing.
        equipped={x.get("id") for character in c for x in character.state.get("equipment",{}).values() if isinstance(x,dict) and x.get("generated") is True}
        if equipped:e.extend(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear",Entry.id.in_(equipped))))
        character_ids={x.id for x in c}
        e.extend(x for x in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="relationship")) if set(x.data.get("members",[]))<=character_ids)
    # Include gear illustration media for every included instance.
    mids={x.portrait for x in c if x.portrait}
    if b.kind=="teams":mids|={x.data.get("image") for x in e if x.data.get("image")}
    mids|={x.data.get("image") for x in e if x.kind=="gear" and x.data.get("image")}
    mids|={v.get("id") for x in c for v in x.state.get("private_art_history",[])}
    mids|={v.get("id") for x in e if x.kind=="gear" for v in x.data.get("private_art_history",[])}
    media=list(db.scalars(select(Media).where(Media.owner==a.id)))
    if b.kind!="profile":media=[m for m in media if m.id in mids]
    files={};media_meta=[]
    for m in media:
        item=read_media_bytes(a.id,m.id)
        if item:
            suffix,raw=item
            files["media/"+m.id+suffix]=raw
            media_meta.append({"id":m.id,"filename":m.filename,"format":{".jpg":"jpeg",".webp":"webp",".png":"png"}[suffix]})
    included_media={m["id"] for m in media_meta}
    battle=[];jobs=[]
    if b.kind=="profile":
        battle=[{"id":x.id,"mode":x.mode,"status":x.status,"state":x.state,"created":x.created,"updated":x.updated} for x in db.scalars(select(Battle).where(Battle.owner==a.id))]
        for x in db.scalars(select(Job).where(Job.owner==a.id,Job.status.in_(["complete","failed","cancelled","queued","running"] if is_progression(a) else ["complete","failed","cancelled"]))):
            if x.payload.get("profile_avatar") or x.payload.get("queue_hidden"):continue  # image and avatar setting travel; transient cosmetic queue does not
            p={k:v for k,v in x.payload.items() if k not in ("settings","content_pack")}
            p["settings"]={"comfy_mode":x.payload.get("settings",{}).get("comfy_mode","mock")}
            result=copy.deepcopy(x.result)
            # A running image stage may finish after the media snapshot. Retry
            # that stage explicitly rather than keeping a dangling portrait.
            if result.get("portrait") and result["portrait"] not in included_media:
                result.pop("portrait",None);result.pop("portrait_prompt_id",None)
            jobs.append({"id":x.id,"status":x.status,"step":x.step,"payload":p,"result":result,"error":x.error,"created":x.created,"updated":x.updated})
    def portable_entry(x):
        data=x.data
        if x.kind in ("gear",ENEMY_CACHE,BACKGROUND_CACHE):
            oldgen=data.get("generation",{})
            data={**data,"generation":{k:oldgen[k] for k in ("status","mode","description_generated","portrait_style","width","height") if k in oldgen}}
        if x.kind=="relationship":data=validate_relation(data)
        if x.kind==COLLECTION_LOOT and data.get("image") not in included_media:data={**data,"image":None}
        if x.kind=="farm_marks":
            from .progression import CAP
            # Imported farms are stopped, so release in the snapshot only.
            reserved=sum(int(f.data.get("marks_reserved",0)) for f in e if f.kind==CAMPAIGN_FARM and f.data.get("status") in ("queued","running"))
            data={**data,"balance":min(CAP,int(data["balance"])+reserved)}
        return {"id":x.id,"kind":x.kind,"name":x.name,"data":data,"created":x.created}
    data={"characters":[char_json(x) for x in c],"entries":[portable_entry(x) for x in e],"media":media_meta,"battles":battle,"jobs":jobs}
    if b.kind=="profile":data["profile"]={"display":a.display,"points":a.points,"training":a.training,"settings":safe_settings(a.settings),"game_mode":a.game_mode or "sandbox","recruit_tokens":balances(a)}
    files["data.json"]=encoded(data)
    return Response(archive(files,b.kind),media_type="application/zip",headers={"Content-Disposition":f'attachment; filename="worldbound-{b.kind}.zip"'})
def rewrite(v,ids):
    if isinstance(v,str):return ids.get(v,v)
    if isinstance(v,list):return [rewrite(x,ids) for x in v]
    if isinstance(v,dict):return {ids.get(k,k):rewrite(x,ids) for k,x in v.items()}
    return v
def check_state(s):
    required={"rank","level","original_rank","archetype","identity","seed","age","gender","origin","aptitude","growth","resistances","training","equipment","abilities","loadout","passives","history","combat"}
    if not required<=set(s):raise ValueError("Character fields missing")
    Biography.model_validate(s["identity"])
    if s["rank"] not in ranks() or s["original_rank"] not in ranks() or not 1<=s["level"]<=ranks()[s["rank"]]["max_level"] or not 18<=s["age"]<=100:raise ValueError("Invalid character rank/class/age")
    for key,lo,hi in (("aptitude",1,30),("growth",.1,3),("training",0,100)):
        if set(s[key])!=set(ATTRS) or any(not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi for v in s[key].values()):raise ValueError("Invalid attribute values")
    if set(s["resistances"])!=set(DAMAGE) or any(not -.5<=v<=.65 for v in s["resistances"].values()):raise ValueError("Invalid resistances")
    from .rpg import slots as ability_slots
    ac,pc=ability_slots(s)
    if len(s["loadout"])>ac or len(s["passives"])>pc or len(s["abilities"])>5000:raise ValueError("Invalid abilities")
    if not isinstance(s["abilities"],dict) or any(type(v) is not int or not 1<=v<=5 for v in s["abilities"].values()):raise ValueError("Invalid ability level")
    definitions=abilities()
    if s["archetype"] not in classes():raise ValueError("Unknown class; activate the matching content pack")
    if any(id not in definitions for id in s["abilities"]):raise ValueError("Unknown ability ID; activate the matching content pack or module")
    if read("combat_rules",{}).get("enforce_ability_classes"):
        from .rpg import ability_available
        for id,level in s["abilities"].items():
            ability=definitions[id]
            if level>ability.get("max_level",5):raise ValueError("Invalid learned ability level")
        if any(id in definitions and not ability_available(s,definitions[id],allow_legacy=True) for id in s["loadout"]+s["passives"]):raise ValueError("Incompatible equipped ability")
        if any(definitions[id]["category"]=="passive" for id in s["loadout"] if id in definitions) or any(definitions[id]["category"]!="passive" for id in s["passives"] if id in definitions):raise ValueError("Invalid active/passive slot")
    if any(id not in s["abilities"] for id in s["loadout"]+s["passives"]):raise ValueError("Invalid ability loadout")
    factions=read("factions",{}).get("factions",{})
    if read("factions",{}).get("assignment")=="explicit":
        if s.get("faction_id") not in factions and not (read("factions",{}).get("legacy_seed_assignment") and not s.get("compatibility_version")):raise ValueError("Unknown faction")
        spec=read("species",{}).get(s.get("faction_id"),{})
        if spec:
            if s.get("species")!=spec.get("species"):raise ValueError("Invalid species")
            subtype=next((x for x in spec.get("subtypes",[]) if x["id"]==s.get("subtype")),None)
            if not subtype:raise ValueError("Unknown subtype")
            if s.get("form") not in {x["value"] for x in subtype["forms"]}:raise ValueError("Invalid species form")
            age=s.get("actual_age")
            if type(age) is not int or not s["age"]<=age<=max(s["age"],spec.get("actual_age_max",100)) or (spec.get("actual_age_max",100)<=100 and age!=s["age"]):raise ValueError("Invalid actual age")
    from .compatibility import state_class_allowed,preserved_class
    marker=s.get("compatibility_version")
    legacy=s.get("legacy_compatibility",{})
    if marker not in (None,1) or not isinstance(legacy,dict):raise ValueError("Invalid compatibility metadata")
    if legacy and (legacy.get("archetype") not in classes() or any(not isinstance(legacy.get(k),list) or len(legacy[k])>5000 or any(not isinstance(v,str) or len(v)>100 for v in legacy[k]) for k in ("abilities","equipment","talents"))):raise ValueError("Invalid grandfathered compatibility metadata")
    if not state_class_allowed(s) and not preserved_class(s):raise ValueError("Invalid faction/class combination")
    from .groupings import validate_state as validate_group_state
    validate_group_state(s)
    if "fame" in s and (type(s["fame"]) is not int or not 0<=s["fame"]<=read("fame",{}).get("maximum",1000000)):raise ValueError("Invalid fame")
    from .patrons import validate_state as validate_patron
    validate_patron(s)
    validate_talents(s)
    from .mastery import validate_state as validate_mastery
    validate_mastery(s)
    from .tactics import validate_priority
    validate_priority(s.get("ai_priority","balanced"))
    stats(s)
@router.post("/import")
async def import_zip(file:UploadFile=File(...),db=Depends(get_db),a:Account=Depends(account)):
    pack_token=None;activate_pack_id=None
    try:
        raw=await file.read(MAX_ZIP+1);m,files=unpack(raw)
        with gear_lock:
            db.refresh(a)
            if m["module_id"]!=a.module_id:raise ValueError("Archive belongs to a different module: "+m["module_id"])
            if not valid_module(m["module_id"]):raise ValueError("Required module not installed or invalid")
            installed=public_module(a.module_id)
            if m.get("dependencies")!=installed.get("dependencies",[]):raise ValueError("Module dependencies do not match")
            if m["module_version"].split(".")[0]!=installed["version"].split(".")[0]:raise ValueError("Incompatible module version")
            if m["kind"]=="workflows":raise ValueError("Workflow backup is restored manually into the mounted directory")
            fingerprint=sha(raw)
            if db.scalar(select(Entry.id).where(Entry.owner==a.id,Entry.kind=="import_receipt",Entry.name==fingerprint)):raise ValueError("This exact archive was already imported")
            d=json.loads(files["data.json"])
            for k in ("characters","entries","media","battles","jobs"):
                if not isinstance(d.get(k),list) or len(d[k])>10000:raise ValueError("Invalid collection")
            active=[x for x in d["entries"] if x.get("kind")=="content_pack" and x.get("data",{}).get("active")]
            if len(active)>1:raise ValueError("Multiple active content packs")
            if active and not is_progression(a) and m["kind"]=="profile":
                chosen=active[0];validate(chosen["data"]["content"])
                if current_pack()==chosen["data"]["content"]:pass
                elif not current_pack() and not db.scalar(select(Character.id).where(Character.owner==a.id).limit(1)):
                    pack_token=pack_context.set(chosen["data"]["content"]);activate_pack_id=chosen["id"]
                else:raise ValueError("Restore this profile into an empty Sandbox or activate the matching content pack")
            imported_wallet=None
            if is_progression(a):
                # Prevent ordinary character/team imports from bypassing the
                # recruitment economy. A full migration restores, not adds, a wallet.
                if m["kind"]!="profile" or d.get("profile",{}).get("game_mode")!="progression":
                    raise ValueError("Progression profiles accept only full Progression profile backups")
                if balances(a)!=starter_tokens() or a.points or a.training or any(db.scalar(select(model.id).where(model.owner==a.id).limit(1)) for model in (Character,Job,Battle,Entry)):
                    raise ValueError("Restore a Progression backup into a new empty Progression profile")
                imported_wallet=validate_balances(d["profile"].get("recruit_tokens"))
                for job in d["jobs"]:
                    if job["status"]!="complete" and not (job["payload"].get("paid_token") in TOKENS or job["payload"].get("test") or job["payload"].get("target")):
                        raise ValueError("Unpaid recruit in Progression backup")
            ids={}
            for k in ("characters","entries","media","battles","jobs"):
                for x in d[k]:
                    id=x["id"]
                    if not isinstance(id,str) or len(id)>100:raise ValueError("Invalid identifier")
                    # A completed recruitment job may deliberately share a character ID.
                    ids.setdefault(id,uid())
            gear_entries={};enemy_cache_entries={};background_entries={};other_entries={};pairset=set();active_expeditions=0;expedition_members=set();daily_records=set()
            character_ids={x["id"] for x in d["characters"]}
            active_crafts=0
            can_resume_crafts=not any(db.scalar(select(model.id).where(model.owner==a.id).limit(1)) for model in (Character,Job,Battle,Entry))
            media_ids={x["id"] for x in d["media"]}
            battle_ids={x["id"] for x in d["battles"]}
            collection_keys=set()
            for x in d["entries"]:
                if x["kind"] in (*COLLECTION_KINDS,NOTIFICATION_KIND):
                    if x["id"] in other_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate collection or notification record")
                    if x["kind"]==COLLECTION_LOOT:val=validate_loot(x["data"],media_ids)
                    elif x["kind"]==NOTIFICATION_KIND:val=validate_notifications(x["data"])
                    else:val=validate_discovery(x["data"])
                    unique=(x["kind"],val.get("origin",""))
                    if unique in collection_keys:raise ValueError("Duplicate collection or notification key")
                    collection_keys.add(unique);other_entries[x["id"]]=val
                if x["kind"]=="challenge_progress":
                    from .challenges import validate_progress,receipt_name
                    if x["id"] in other_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate challenge record")
                    val=validate_progress(x["data"]);key=("challenge_progress",receipt_name(val["mode"],val["period"]))
                    if key in daily_records:raise ValueError("Duplicate challenge period")
                    daily_records.add(key);other_entries[x["id"]]=val
                if x["kind"] in ("market_stock","bounty_progress","faction_progress","equipment_preset"):
                    if x["id"] in other_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate progression record")
                    if x["kind"]=="market_stock":
                        from .market import validate_stock
                        val=validate_stock(x["data"])
                    elif x["kind"]=="bounty_progress":
                        from .bounties import validate_progress
                        val=validate_progress(x["data"])
                    elif x["kind"]=="faction_progress":
                        from .factions import validate_progress
                        val=validate_progress(x["data"])
                    else:
                        from .equipment_presets import validate_preset
                        val=validate_preset(x["data"],character_ids,{e["id"] for e in d["entries"] if e["kind"]=="gear"})
                    if x["kind"]!="equipment_preset":
                        key=(x["kind"],val.get("day") if x["kind"]!="faction_progress" else "")
                        if key in daily_records:raise ValueError("Duplicate daily or faction record")
                        daily_records.add(key)
                    other_entries[x["id"]]=val
                if x["kind"]=="content_pack":validate(x["data"]["content"])
                if x["kind"]=="gear_materials":x["data"]=validate_materials(x["data"])
                if x["kind"] in ("craft_job","craft_profile"):
                    from .crafting import validate_job,validate_profile
                    if x["id"] in other_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate crafting record")
                    if x["kind"]=="craft_profile":
                        if ("craft_profile","") in daily_records:raise ValueError("Duplicate crafting profile")
                        daily_records.add(("craft_profile",""));val=validate_profile(x["data"])
                    else:
                        val=validate_job(x["data"])
                        if val.get("character") and val["character"] not in character_ids:raise ValueError("Missing artisan")
                        if is_progression(a) and val["sandbox"]:raise ValueError("Unpaid craft in Progression backup")
                        if val["status"]=="queued":
                            active_crafts+=1
                            if active_crafts>read("crafting",{}).get("max_queue",8):raise ValueError("Too many active crafting orders")
                            if not can_resume_crafts:val={**val,"status":"cancelled","closed_at":now()}
                    other_entries[x["id"]]=val
                if x["kind"]==BACKGROUND_CACHE:
                    if x["id"] in background_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate location background identifier")
                    background_entries[x["id"]]=portable_background(x["data"],media_ids)
                if x["kind"] in ("tower_progress","expedition","relationship",CAMPAIGN_FARM,"quest_journal","farm_marks"):
                    if x["id"] in other_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate progress identifier")
                    kind=x["kind"]
                    if kind=="tower_progress":
                        floor=x["data"].get("highest_floor")
                        if type(floor) is not int or not 0<=floor<=40:raise ValueError("Invalid tower progress")
                        val={"highest_floor":floor}
                    elif kind=="expedition":
                        val=expedition_portable(x["data"],character_ids)
                        if val["status"]=="active":
                            active_expeditions+=1
                            selected=set(val["members"])
                            if active_expeditions>3 or expedition_members & selected:raise ValueError("Overlapping active expeditions")
                            expedition_members.update(selected)
                            # Sandbox profiles can merge archives, unlike a fresh
                            # Progression restore; never replay an imported timer there.
                            if not is_progression(a):val={**val,"status":"cancelled","closed":now()}
                        if val["status"] in ("active","cancelled"):val["reward"]=expedition_reward(expedition_route(val["route"]),a)
                    elif kind=="relationship":
                        val=validate_relation(x["data"],character_ids)
                        pair=tuple(val["members"])
                        if pair in pairset:raise ValueError("Duplicate relationship pair")
                        pairset.add(pair)
                    elif kind==CAMPAIGN_FARM:val=portable_farm_data(x["data"],character_ids,battle_ids)
                    elif kind=="farm_marks":
                        from .farm_marks import validate_wallet
                        if ("farm_marks","") in daily_records:raise ValueError("Duplicate auto-farm marks wallet")
                        daily_records.add(("farm_marks",""))
                        val=validate_wallet(x["data"])
                    else:
                        from .quests import validate_journal
                        val=validate_journal(x["data"])
                    other_entries[x["id"]]=val
                if x["kind"]==ENEMY_CACHE:
                    if x["id"] in enemy_cache_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate enemy portrait identifier")
                    enemy_cache_entries[x["id"]]=portable_cache_data(x["data"],character_ids,media_ids)
                if x["kind"]=="gear":
                    if x["id"] in gear_entries or x["id"] in character_ids or x["id"] in media_ids:raise ValueError("Duplicate gear identifier")
                    item=validate_gear(x["data"],x["id"])
                    if item.get("image") and item["image"] not in media_ids:raise ValueError("Gear image missing")
                    # Resume unfinished work on this installation, not an external
                    # or previously used prompt ID. Keep already completed stages.
                    oldgen=item.get("generation",{})
                    if not isinstance(oldgen,dict):oldgen={}
                    description_generated=oldgen.get("description_generated") is True or oldgen.get("status")=="complete"
                    completed=description_generated and bool(item.get("image"))
                    item["generation"]={"status":"complete" if completed else "queued","description_generated":description_generated}
                    if oldgen.get("mode") in ("mock","live"):item["generation"]["mode"]=oldgen["mode"]
                    if oldgen.get("portrait_style") in ("gray-v1","gray-centered-v2"):item["generation"]["portrait_style"]=oldgen["portrait_style"]
                    item["source"]={k:v for k,v in item.get("source",{}).items() if k in ("mode","mission","boss_id","boss_tier","raid_id","tower_floor","rank","level","market_day","market_slot","bounty_day","bounty_slot","faction_id","offer","challenge_id","recipe_id") and isinstance(v,(str,int,type(None)))} if isinstance(item.get("source"),dict) else {}
                    gear_entries[x["id"]]=item
            from .equipment_presets import validate_preset
            for x in d["entries"]:
                if x["kind"]=="equipment_preset":other_entries[x["id"]]=validate_preset(other_entries[x["id"]],character_ids,gear_entries)
            equipped_ids=set()
            for x in d["characters"]:
                # Generated stats are canonical only when linked to exactly one valid
                # included gear row and matching owner/slot. Restore that snapshot.
                eq=x["state"].get("equipment",{})
                for slot,item in eq.items():
                    if isinstance(item,dict) and item.get("generated") is True:
                        iid=item.get("id")
                        gear=gear_entries.get(iid)
                        if iid in equipped_ids or not gear or equipped_anchor(gear)!=slot or slot not in allowed_slots(gear) or gear.get("equipped_to")!=x["id"]:raise ValueError("Invalid equipped gear link")
                        eq[slot]=equipment_snapshot(gear,slot)
                        equipped_ids.add(iid)
                    else:
                        from .inventory import items
                        definition=items().get(item.get("id")) if isinstance(item,dict) else None
                        if not definition or slot not in allowed_slots(definition):raise ValueError("Invalid equipped catalog item")
                        eq[slot]=legacy_snapshot(definition,slot)
                if not valid_loadout(eq):raise ValueError("Overlapping equipment slots")
                if m.get("engine_version","").startswith(("1.2.","1.3.")) and not x["state"].get("compatibility_version"):raise ValueError("Missing new compatibility metadata")
                check_state(x["state"])
            if any(v.get("equipped_to") and k not in equipped_ids for k,v in gear_entries.items()):raise ValueError("Dangling equipment owner")
            db.info["collection_import"]=True
            for x in d["media"]:
                paths=["media/"+x["id"]+ext for ext in (".jpg",".webp",".png") if "media/"+x["id"]+ext in files]
                if len(paths)!=1:raise ValueError("Missing or duplicate media file")
                fmt={".png":"png",".webp":"webp",".jpg":"jpeg"}[paths[0][paths[0].rindex("."):]]
                if m.get("engine_version","").startswith("1.3.") and fmt!="jpeg":
                    ids[x["id"]]=store_image(db,a.id,files[paths[0]],x["filename"],format=fmt)
                else:ids[x["id"]]=store_image(db,a.id,files[paths[0]],x["filename"])
            imported=[]
            for x in d["characters"]:
                st=rewrite(x["state"],ids);mid=ids.get(x.get("portrait"));cid=ids[x["id"]]
                if "talents" in x["state"]:st["talents"]=copy.deepcopy(x["state"]["talents"]) # local talent IDs are never portable entity IDs
                validate_talents(st)
                if "mastery" in x["state"]:st["mastery"]=copy.deepcopy(x["state"]["mastery"])
                if "faction_id" in st and read("factions",{}).get("assignment")!="explicit":
                    from .faction_rules import faction_id_for_seed
                    st["faction_id"]=faction_id_for_seed(st["seed"])
                db.add(Character(id=cid,owner=a.id,name=(st["identity"]["first_name"]+" "+st["identity"]["last_name"])[:200],rank=st["rank"],level=st["level"],archetype=st["archetype"],state=st,portrait=mid,favorite=bool(x.get("favorite")),archived=bool(x.get("archived")),deleted=bool(x.get("deleted")),enemy=bool(x.get("enemy")),created=float(x.get("created",now()))));imported.append(cid)
            for x in d["entries"]:
                kind=x["kind"]
                if kind in (*COLLECTION_KINDS,NOTIFICATION_KIND):
                    if m["kind"]=="profile":
                        if kind==NOTIFICATION_KIND:import_notifications(db,a.id,other_entries[x["id"]],ids)
                        else:import_collection(db,a.id,kind,other_entries[x["id"]],ids)
                    continue
                if kind not in ("team","faction","scenario","chapter","item","progress","content_pack","gear","boss_progress","gear_materials","raid_progress",ENEMY_CACHE,BACKGROUND_CACHE,"tower_progress","expedition","relationship",CAMPAIGN_FARM,"quest_journal","market_stock","bounty_progress","faction_progress","equipment_preset","farm_marks","challenge_progress","craft_job","craft_profile"):continue
                if kind in ("craft_job","craft_profile"):
                    if m["kind"]!="profile":continue
                    val=rewrite(other_entries[x["id"]],ids)
                    if kind=="craft_profile":
                        old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind))
                        if old:old.data={"favorites":sorted(set(old.data.get("favorites",[]))|set(val.get("favorites",[])))};continue
                    db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=str(x["name"])[:200],data=val));continue
                if kind in (ENEMY_CACHE,BACKGROUND_CACHE):
                    cache=(enemy_cache_entries if kind==ENEMY_CACHE else background_entries)[x["id"]]
                    if cache is None:continue
                    val=rewrite(cache,ids);key=remap_cache_key(val) if kind==ENEMY_CACHE else remap_background_key(val)
                    old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind,Entry.name==key))
                    if old:
                        # Keep a local existing portrait; use imported media
                        # only to fill an empty cache entry, never requeue.
                        if val.get("image") and not old.data.get("image"):old.data=val
                        continue
                    db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=key,data=val))
                    continue
                if kind=="challenge_progress":
                    if m["kind"]!="profile":continue
                    from .challenges import merge_progress,receipt_name
                    val=other_entries[x["id"]];key=receipt_name(val["mode"],val["period"])
                    old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind,Entry.name==key))
                    if old:old.data=merge_progress(old.data,val)
                    else:db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=key,data=val))
                    continue
                if kind in ("market_stock","bounty_progress","faction_progress","equipment_preset"):
                    if m["kind"]!="profile":continue
                    canonical=other_entries[x["id"]]
                    if kind=="equipment_preset":
                        val=rewrite(canonical,ids)
                        # Legacy catalogue keys are not profile entity identifiers.
                        for slot,v in canonical["slots"].items():
                            if v and v["kind"]=="legacy":val["slots"][slot]["id"]=v["id"]
                        db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=str(x["name"])[:200],data=val))
                        continue
                    if kind=="market_stock":
                        from .market import merge_stock as merge
                    elif kind=="bounty_progress":
                        from .bounties import merge_progress as merge
                    else:
                        from .factions import merge_progress as merge
                    key=canonical.get("day") if kind!="faction_progress" else "Faction reputation"
                    query=select(Entry).where(Entry.owner==a.id,Entry.kind==kind)
                    if kind!="faction_progress":query=query.where(Entry.name==key)
                    old=db.scalar(query)
                    if old:old.data=merge(old.data,canonical)
                    else:db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=key,data=canonical))
                    continue
                if kind=="farm_marks":
                    if m["kind"]!="profile" or not is_progression(a):continue
                    val=copy.deepcopy(other_entries[x["id"]])
                elif kind=="quest_journal":
                    if m["kind"]!="profile":continue
                    from .quests import merge_journal
                    val=copy.deepcopy(other_entries[x["id"]])
                    old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind))
                    if old:old.data=merge_journal(old.data,val);continue
                elif kind=="tower_progress":
                    val=copy.deepcopy(other_entries[x["id"]])
                    old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind))
                    if old:old.data={"highest_floor":max(int(old.data.get("highest_floor",0)),val["highest_floor"])};continue
                elif kind in ("expedition",CAMPAIGN_FARM):
                    if m["kind"]!="profile":continue
                    val=rewrite(other_entries[x["id"]],ids)
                elif kind=="relationship":
                    canonical=other_entries[x["id"]]
                    val=rewrite(canonical,ids);val["members"]=sorted(val["members"])
                    val["lore"]=canonical["lore"];val["generated_story"]=canonical["generated_story"]
                    db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=pair_key(*val["members"]),data=val))
                    continue
                else:val=rewrite(gear_entries[x["id"]] if kind=="gear" else x["data"],ids)
                if kind=="gear":
                    # Original acquisition lineage remains stable across profile/character migration.
                    original=gear_entries[x["id"]].get("collection_origin")
                    val["collection_origin"]=original if isinstance(original,str) and 1<=len(original)<=100 else x["id"]
                if kind=="content_pack":
                    # Definition IDs are not profile entity IDs.
                    val=copy.deepcopy(x["data"]);val["active"]=x["id"]==activate_pack_id
                if kind in ("progress","boss_progress","raid_progress"):
                    old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind))
                    if old:old.data={"completed":sorted(set(old.data.get("completed",[])+val.get("completed",[])))};continue
                if kind=="gear_materials":
                    old=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind))
                    if old:
                        old.data={k:min(MATERIAL_CAP,int(old.data.get(k,0))+val.get(k,0)) for k in MATERIAL_KEYS}
                        continue
                if kind=="item":
                    for old in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="item")):
                        if old.data.get("item")==val.get("item"):
                            old.data={**old.data,"count":max(0,int(old.data["count"])+int(val["count"]))};break
                    else:db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=str(x["name"])[:200],data=val))
                    continue
                db.add(Entry(id=ids[x["id"]],owner=a.id,kind=kind,name=str(x["name"])[:200],data=val))
            for x in d["battles"]:
                st=rewrite(x["state"],ids);status=x["status"]
                # Historical loot not linked to current inventory keeps its original
                # identity too, so importing successive backups cannot duplicate it.
                for before,after in zip(x["state"].get("loot_awarded",[]),st.get("loot_awarded",[])):
                    if isinstance(before,dict) and isinstance(after,dict):
                        origin=before.get("collection_origin") or before.get("id")
                        if isinstance(origin,str) and 1<=len(origin)<=100:after["collection_origin"]=origin
                if status=="active":status="abandoned";st["status"]="abandoned"
                db.add(Battle(id=ids[x["id"]],owner=a.id,mode=str(x["mode"])[:30],status=status,state=st,created=x.get("created",now()),updated=now()))
            for x in d["jobs"]:
                db.add(Job(id=ids[x["id"]],owner=a.id,status="complete" if x["status"]=="complete" else "cancelled",step="imported",payload=rewrite(x["payload"],ids),result=rewrite(x["result"],ids),error=x.get("error"),created=x.get("created",now()),updated=x.get("updated",now())))
            if m["kind"]=="profile":
                p=d["profile"];a.points+=max(0,min(10000000,int(p["points"])));a.training+=max(0,min(10000000,int(p["training"])))
                a.settings={**a.settings,**safe_settings(rewrite(p.get("settings",{}),ids)),"comfy_mode":"mock"}
                if imported_wallet is not None:
                    a.recruit_tokens=imported_wallet
                    a.settings={**a.settings,"sandbox_free":False}
            db.add(Entry(owner=a.id,kind="import_receipt",name=fingerprint,data={"kind":m["kind"],"count":len(imported)}))
            db.flush()
            db.info.pop("collection_import",None)
            sync_collection(db,a.id);db.commit()
            return {"characters":len(imported),"entries":len(d["entries"]),"new_ids":imported,"kind":m["kind"]}
    except Exception as e:
        db.rollback();raise HTTPException(422,f"Import refused: {str(e)[:800]}")
    finally:
        if pack_token is not None:pack_context.reset(pack_token)
        db.info.pop("collection_import",None)
@router.get("/workflows")
def workflows_zip(a:Account=Depends(account)):
    files={}
    for p in WORKFLOWS.rglob("*"):
        if p.is_file() and p.suffix in (".json",".md") and p.resolve().is_relative_to(WORKFLOWS):files["workflows/"+str(p.relative_to(WORKFLOWS))]=p.read_bytes()
    return Response(archive(files,"workflows"),media_type="application/zip",headers={"Content-Disposition":'attachment; filename="worldbound-workflows.zip"'})
