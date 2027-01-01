"""Owner-local, bounded enemy art queue. The battle engine never submits GPU jobs."""
import asyncio
import copy
import hashlib
import os
import re
import time
from typing import Literal
from fastapi import APIRouter, Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .comfy import ComfyClient, WorkflowError, extract_output, profile_graph, validate_graph
from .content import classes,read,module_scope,active_module_id,max_rank,max_level,current_pack
from .prompts import render,definitions
from .db import Account, Character, Entry, Job, Media, Session, get_db
from .generation_settings import normalize_generation_settings
from .gear_rules import gear_lock
from .media import store_image
from .generation_settings import image_prompt_text
from .shared_assets import (canonical_enemy,shared_pending,shared_records,shared_variants,find_variant,shared_bytes,store_shared,
                            visible_shared,is_shared_id,shared_path)
from .rpg import foundation, image_prompt, image_prompt_data, legacy_image_prompt

from .art_direction import image_settings,enemy_category,signature_for,settings_signature,remember_variant,generation_prompt,portable_variant_history
from . import flux
router=APIRouter(prefix="/api/enemy-portraits")
KIND="enemy_portrait"
VARIANTS=2
GENDERS=("female","male","nonbinary")
MAX_PENDING=180
CATEGORIES=("pool","campaign","boss","custom")


def stable_seed(text):
    return int.from_bytes(hashlib.sha256(str(text).encode()).digest()[:4],"big")%2147483648


def _school_pool_enabled():
    return read("generation",{}).get("reusable_portrait_policy") in ("school","affiliation")

def _pool_profiles():
    if _school_pool_enabled():return read("factions",{}).get("factions",{})
    # The optional profession-only policy represents ordinary human visual
    # archetypes. Allegiance, cover identity, culture and origin are not extra
    # reusable portrait axes for these worlds.
    if read("generation",{}).get("reusable_portrait_policy")=="profession":return {}
    profiles=read("species",{})
    if profiles:return profiles
    config=read("factions",{})
    if config.get("assignment")=="explicit":
        return {k:v for k,v in config.get("factions",{}).items() if v.get("appearance") or v.get("name_pool")}
    return {}

def _genders():
    weights=read("character_rules",{}).get("gender_weights")
    return tuple(k for k,v in weights.items() if v>0) if weights else GENDERS

def _subtype_pool(profile):
    # Explicit module opt-in; nonbiological elemental/crafted forms also
    # require distinct portraits, not a random one from the same people.
    if profile.get("portrait_pool_subtypes") or profile.get("nonbiological") or profile.get("biological") is False:
        return [s for s in profile.get("subtypes",[]) if s.get("weight",1)>0]
    return []

def _pool_id(archetype,gender,variant,faction_id=None,subtype_id=None,form=None):
    form_segment=(":f-"+hashlib.sha256(form.encode()).hexdigest()[:16]) if form else ""
    return f"pool:{archetype}:{gender}"+(f":{faction_id}" if faction_id else "")+(f":{subtype_id}" if subtype_id else "")+form_segment+f":{variant}"


def _animal_subject_enabled():
    from .animal_subject import enabled
    from .micro_subject import enabled as micro_enabled
    return enabled() or micro_enabled()

def _identity_pool_enabled():
    # Optional for newly authored worlds whose visual morphology does not
    # depend on profession. Existing worlds retain their original canonical keys.
    return read("generation",{}).get("reusable_portrait_policy")=="identity"

def _pool_subject_id(archetype):
    if _animal_subject_enabled():return _natural_pool_id()
    if _identity_pool_enabled():return "identity"
    if _school_pool_enabled():return read("generation",{}).get("reusable_portrait_policy")
    return archetype

def _pool_identity_genders(profile,subtype):
    if _identity_pool_enabled() and profile.get("portrait_pool_genderless"):
        authored=subtype.get("gender_weights") or profile.get("gender_weights") or {}
        positive=tuple(k for k,v in authored.items() if v>0)
        # Later genderless packs may declare an actual unspecified singleton.
        # Earlier identity packs did not, so retain their nonbinary key.
        return positive if len(positive)==1 else ("nonbinary",)
    return _animal_genders(profile,subtype)

def _natural_pool_id():
    from .micro_subject import enabled
    return "microform" if enabled() else "animal"

def _natural_marker():
    from .micro_subject import enabled,MARKER
    return MARKER+" " if enabled() else "NATURAL ANIMAL STUDY. "

def _animal_genders(profile,subtype):
    values=subtype.get("gender_weights") or profile.get("gender_weights")
    return tuple(k for k,v in values.items() if v>0) if values else _genders()

def pool_key(archetype,gender,seed,faction_id=None,subtype_id=None,form=None):
    if _animal_subject_enabled() or _identity_pool_enabled():
        profile=_pool_profiles().get(faction_id,{})
        sub=next((x for x in profile.get("subtypes",[]) if x.get("id")==subtype_id),{})
        genders=_pool_identity_genders(profile,sub)
        gender=gender if gender in genders else genders[stable_seed(seed)%len(genders)]
        forms=[x["value"] for x in sub.get("forms",[]) if x.get("weight",1)>0]
        if forms and form not in forms:form=forms[stable_seed(seed)%len(forms)]
        return _pool_id(_pool_subject_id(archetype),gender,stable_seed(seed)%VARIANTS,faction_id,subtype_id,form)
    genders=_genders()
    if _school_pool_enabled():
        profiles=_pool_profiles()
        fid=faction_id if faction_id in profiles else list(profiles)[stable_seed(seed)%len(profiles)]
        gender=gender if gender in genders else genders[stable_seed(seed)%len(genders)]
        return _pool_id(_pool_subject_id(archetype),gender,stable_seed(seed)%VARIANTS,fid)
    gender=gender if gender in (*GENDERS,*genders) else genders[stable_seed(seed)%len(genders)]
    profile=_pool_profiles().get(faction_id,{})
    if profile.get("portrait_pool_genderless"):gender="nonbinary"
    subtype=subtype_id if subtype_id in {s["id"] for s in _subtype_pool(profile)} else None
    if form and profile.get("portrait_pool_forms"):
        t=next((x for x in profile.get("subtypes",[]) if x.get("id")==subtype_id),{})
        if form in {f["value"] for f in t.get("forms",[]) if f.get("weight",1)>0}:subtype=subtype_id
        else:form=None
    else:form=None
    return _pool_id(archetype,gender,stable_seed(seed)%VARIANTS,faction_id if profile else None,subtype,form)


def _spec(key,kind,label,**data):
    return {"key":key,"kind":kind,"label":str(label)[:200],**data}


def pool_mode(settings):
    return "compact" if settings.get("enemy_pool_mode")=="compact" else "detailed"


def _pool_group(key):
    """Same visual identity, ignoring duplicate variants and (where a
    people/taxon is defined) combat roles. Never merge anatomy or sex."""
    parts=key.split(":")
    if len(parts)<4 or parts[0]!="pool":return None
    if len(parts)>4:return ("identity",*parts[2:-1])
    return ("class",*parts[1:-1])


def compact_catalog(items):
    # Reuse actual detailed keys: saves, backups and existing files do not
    # require any migration. Named encounters and custom enemies stay unique.
    representatives={}
    for key,spec in sorted(items.items()):
        if spec["kind"]!="pool":continue
        group=_pool_group(key)
        if group not in representatives or spec["variant"]<items[representatives[group]]["variant"]:
            representatives[group]=key
    selected=set(representatives.values())
    return {k:v for k,v in items.items() if v["kind"]!="pool" or k in selected}


def catalog(db,a,mode=None):
    items=_detailed_catalog(db,a)
    return compact_catalog(items) if (mode or pool_mode(getattr(a,"settings",{})))=="compact" else items


def _detailed_catalog(db,a):
    """Finite planned keys, with no inference and no portrait creation."""
    items={}
    # Prefer named identities before the reusable pool, so useful images
    # appear early even when a customized campaign exceeds the batch cap.
    from .arena import mission_list
    from .bosses import definitions
    for ch in mission_list(db,a):
        for m in ch.get("missions",[]):
            if m.get("opponents"):continue  # actual saved characters below
            mid=str(m["id"])
            try:
                rank=int(m["rank"]);level=int(m["level"]);size=min(5,max(1,int(m["size"])))
                if not 1<=rank<=max_rank() or not 1<=level<=max_level():continue
            except (ValueError,TypeError,KeyError):continue
            from .campaign_elites import elite_mission
            elite=elite_mission(mid)
            for i in range(size):
                key=f"campaign:{mid}:{i}"
                items[key]=_spec(key,"campaign",elite["encounter"][i]["name"] if elite else f"{m.get('name',mid)} · {i+1}",mission_id=mid,rank=rank,level=level,size=size,index=i)
    # Named bosses have a single distinctive portrait shared across tiers;
    # randomly generated minions use the normal class/gender pool.
    for b in definitions():
        key=f"boss:{b['id']}:0"
        items[key]=_spec(key,"boss",b["name"],boss_id=b["id"],archetype=b["archetype"],description=str(b.get("description",""))[:300],portrait_hint=str(b.get("portrait_hint",""))[:1200 if b.get("portrait_subject_override") else 300],**{k:b[k] for k in ("gender","faction_id","subtype","form","portrait_subject_override","groups") if k in b})
    chars=db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==True,Character.deleted==False))
    for c in chars:
        key=f"custom:{c.id}"
        items[key]=_spec(key,"custom",c.name,character_id=c.id,existing=c.portrait)
    # Match the generated portrait to the faction/species, not merely class.
    species=_pool_profiles()
    from .compatibility import matrix
    class_matrix=matrix() if species else {}
    if _animal_subject_enabled() or _identity_pool_enabled():
        pool_subject=_pool_subject_id("identity")
        # A combat role does not change natural or authored fictional anatomy.
        # Reusable images are keyed by actual visual identity and sex only.
        for fid,sp in species.items():
            for sub in sp.get("subtypes",[]):
                if sub.get("weight",1)<=0:continue
                sid=sub["id"];legal=class_matrix.get(fid,{}).get("subtypes",{}).get(sid,[])
                if not legal:continue
                for gender in _pool_identity_genders(sp,sub):
                    for form in sub.get("forms",[]):
                        if form.get("weight",1)<=0:continue
                        for variant in range(VARIANTS):
                            f=form["value"];key=_pool_id(pool_subject,gender,variant,fid,sid,f)
                            items[key]=_spec(key,"pool",f"{sub['name']} · {f} · {variant+1}" if pool_subject=="microform" else f"{sub['name']} · {f} · {gender} · {variant+1}",archetype=legal[0],gender=gender,variant=variant,faction_id=fid,subtype=sid,form=f)
        return dict(sorted(items.items(),key=lambda kv:(0 if kv[1]["kind"]=="custom" else 1,)))
    if _school_pool_enabled():
        for fid,school in species.items():
            legal=class_matrix.get(fid,{}).get("classes",[])
            if not legal:continue
            for gender in _genders():
                for variant in range(VARIANTS):
                    key=_pool_id(_pool_subject_id(legal[0]),gender,variant,fid)
                    items[key]=_spec(key,"pool",f"{school['name']} · {gender} · {variant+1}",archetype=legal[0],gender=gender,variant=variant,faction_id=fid)
        return dict(sorted(items.items(),key=lambda kv:(0 if kv[1]["kind"]=="custom" else 1,)))
    for cid,cl in classes().items():
        available=[(fid,sp) for fid,sp in species.items() if cid in class_matrix.get(fid,{}).get("classes",[])]
        for fid,sp in available if species else [(None,{})]:
            # Keep original keys and their art selectable; new visual identities
            # use extra form-qualified keys, never overwrite a legacy image.
            subtype_profiles=_subtype_pool(sp)
            genders=("nonbinary",) if sp.get("portrait_pool_genderless") else _genders()
            def add_pool(sub,form=None):
                sid=sub.get("id")
                if sid and cid not in class_matrix.get(fid,{}).get("subtypes",{}).get(sid,[]):return
                for gender in genders:
                    for variant in range(VARIANTS):
                        key=_pool_id(cid,gender,variant,fid,sid,form)
                        label=f"{cl['name']} · "+(f"{sp.get('name',fid)} · " if fid else "")+(f"{sub.get('name',sid)} · " if sid else "")+(f"{form} · " if form else "")+f"{gender} · {variant+1}"
                        items[key]=_spec(key,"pool",label,archetype=cid,gender=gender,variant=variant,**({"faction_id":fid} if fid else {}),**({"subtype":sid} if sid else {}),**({"form":form} if form else {}))
            for subtype in subtype_profiles or [{}]:add_pool(subtype)
            # Keep generic keys for previously generated (pre-subtype) images.
            if subtype_profiles and sp.get("portrait_pool_legacy",True) and not sp.get("nonbiological") and sp.get("biological",True):add_pool({})
            if sp.get("portrait_pool_forms"):
                for subtype in sp.get("subtypes",[]):
                    if subtype.get("weight",1)<=0:continue
                    for form in subtype.get("forms",[]):
                        if form.get("weight",1)>0:add_pool(subtype,form["value"])
    return dict(sorted(items.items(),key=lambda kv: (0 if kv[1]["kind"]=="custom" else 1,)))


def _cache(db,owner):
    rows=db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND))
    # Prefer a completed usable row if an older archive introduced duplicates.
    result={}
    for e in rows:
        key=e.data.get("key")
        if isinstance(key,str) and (key not in result or (e.data.get("image") and not result[key].data.get("image"))):
            result[key]=e
    return result


def _images(db,owner,rows):
    account=db.get(Account,owner)
    images={k:v["id"] for k,v in visible_shared(db,account,KIND,"enemy").items()} if account else {}
    if account:images.update({k:e.data["image"] for k,e in rows.items() if is_shared_id(e.data.get("image")) and shared_path(account.module_id,e.data["image"])})
    ids={e.data.get("image") for e in rows.values() if e.data.get("image") and not is_shared_id(e.data.get("image"))}
    if ids:
        valid=set(db.scalars(select(Media.id).where(Media.owner==owner,Media.id.in_(ids))))
        images.update({k:e.data["image"] for k,e in rows.items() if e.data.get("image") in valid})
    return images


def _pending_character_jobs(db,owner):
    rows=db.scalars(select(Job).where(Job.owner==owner,Job.status.in_(["queued","running"])))
    return {j.payload.get("target") for j in rows if j.payload.get("target") and j.payload.get("generation","full") in ("portrait","full")}


def _status(db,a,items=None,rows=None):
    if items is None:items=catalog(db,a)
    if rows is None:rows=_cache(db,a.id)
    images=_images(db,a.id,rows)
    manual_jobs=_pending_character_jobs(db,a.id)
    cats={k:dict(total=0,ready=0,missing=0,queued=0,running=0,failed=0) for k in CATEGORIES}
    failures=[];details=[]
    snapshots=_snapshots(a,items);signatures=_signature_map(items,snapshots)
    pending=shared_pending(db,KIND,a.module_id,signatures)
    shared=visible_shared(db,a,KIND,"enemy")
    for key,spec in items.items():
        cat=cats[spec["kind"]];cat["total"]+=1
        e=rows.get(key);g=e.data.get("generation",{}) if e else {}
        canonical=canonical_enemy(spec);other=pending.get(key) if canonical else None
        if other is not None:g=other.data.get("generation",{})
        image=spec.get("existing") or images.get(key)
        status=g.get("status","missing")
        if image:
            cat["ready"]+=1
            if status in ("queued","running","failed","paused"):cat[status]=cat.get(status,0)+1
            else:status="complete"
        elif status in ("queued","running","failed","paused"):
            cat[status]=cat.get(status,0)+1
            if status=="failed" and len(failures)<12:
                failures.append({"key":key,"label":spec["label"],"error":str(g.get("error","Generation failed"))[:800]})
        elif spec.get("character_id") in manual_jobs:
            cat["queued"]+=1;status="queued"
        else:cat["missing"]+=1;status="missing"
        meta=shared.get(key,{}) if is_shared_id(image) else {}
        if is_shared_id(image) and meta.get("id")!=image:meta=next((v for v in shared_variants("enemy",key,a.module_id) if v.get("id")==image),{})
        record=e.data if e else {}
        details.append({"key":key,"label":spec["label"],"kind":spec["kind"],"image":image,"status":status,
                        "shared":bool(meta),"share_on_generate":canonical,"manual":bool(record.get("manual") or spec.get("existing")),
                        "module_id":a.module_id,"prompt_version":meta.get("prompt_version") or g.get("metadata",{}).get("prompt_version") or record.get("prompt_version") or ("legacy" if image else None),"seed":meta.get("seed",record.get("seed")),"prompt":meta.get("prompt") or g.get("metadata",{}).get("prompt") or record.get("prompt"),
                        "error":str(g.get("error") or "")[:800],"style_id":meta.get("style_id") or g.get("metadata",{}).get("artstyle"),"seconds":meta.get("seconds",g.get("seconds")),"bytes":meta.get("bytes",0),"mode":meta.get("mode",g.get("mode"))})
    counts={k:sum(c.get(k,0) for c in cats.values()) for k in ("total","ready","missing","queued","running","failed","paused")}
    current_pending=sum(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in rows.values())
    max_pending=min(MAX_PENDING,flux.queue_limit(a.settings))
    counts["capacity"]=max(0,max_pending-current_pending)
    from .art_direction import bulk_plan_status
    return {**counts,"bulk_plan":bulk_plan_status(db,a,"enemy"),"categories":cats,"failures":failures,"variants":1 if pool_mode(a.settings)=="compact" else VARIANTS,"pool_mode":pool_mode(a.settings),"max_pending":max_pending,"items":details,"module_id":a.module_id,"bytes":shared_bytes(a.module_id)}


def _prepare(db,a,spec,mission_cache=None,diagnostic=False):
    """Render exact world portraits; optionally expose diagnostic layers."""
    from .portrait_visual import visual_details
    from .prompts import substitute
    key=spec["key"];kind=spec["kind"];seed=stable_seed(key);info=None;rule_state=spec
    if kind=="custom":
        c=db.get(Character,spec["character_id"])
        if not c or c.owner!=a.id or not c.enemy or c.deleted:raise WorkflowError("Saved enemy is no longer available")
        try:rule_state=c.state;info=image_prompt_data(c.state)
        except (KeyError,TypeError):
            prompt=render("enemy_fallback",name=c.name,archetype=c.archetype)
        seed=int(c.state.get("seed",seed))%2147483648
    elif kind=="campaign":
        from .arena import enemies
        from .campaign_elites import elite_mission,opponents as elite_opponents
        m=spec["mission_id"];elite=elite_mission(m)
        if mission_cache is None:mission_cache={}
        if m not in mission_cache:
            fixed_seed=sum(ord(c)*97 for c in m)
            mission_cache[m]=elite_opponents(elite) if elite else enemies(fixed_seed+67,spec["rank"],spec["level"],spec["size"])
        c=mission_cache[m][spec["index"]];rule_state=c["state"]
        authored=elite["encounter"][spec["index"]] if elite else {}
        if authored.get("portrait_subject_override") is True and not (_animal_subject_enabled() and c["state"].get("subtype")):
            marker=_natural_marker() if _animal_subject_enabled() else ""
            subject=f"{marker}{authored['name']}. {authored['appearance'].rstrip('.')}. No text or lettering."
            info={"content":subject,"original_content":subject,"subject":None,"visual_definition":None,"subject_parts":[{"label":"Authored creature anatomy and composition","text":subject}]}
        else:
            info=image_prompt_data(c["state"])
            if elite:
                label=("Named microform visual details" if _natural_pool_id()=="microform" else "Named animal physical traits") if _animal_subject_enabled() else "Named opponent outfit"
                outfit=((" Individual fictional morphology details: " if _natural_pool_id()=="microform" else " Individual natural physical details: ") if _animal_subject_enabled() else " Distinctive outfit: ")+authored["appearance"]+"."
                info["content"]+=outfit;info["original_content"]+=outfit
                info["subject_parts"].append({"label":label,"text":outfit.strip()})
        seed=int(c["state"]["seed"])%2147483648
    elif kind=="pool":
        b=foundation(seed,"custom",{"rank":1,"archetype":spec["archetype"],"gender":spec["gender"],**{k:spec[k] for k in ("faction_id","subtype","form") if spec.get(k)}})
        rule_state=b;info=image_prompt_data(b)
        if _school_pool_enabled():
            text=("Reusable fictional school member portrait; emphasize school motif and individual appearance rather than class-specific accessories. All classes in this school can reuse this image." if read("generation",{}).get("reusable_portrait_policy")=="school" else "Reusable fictional resistance network member portrait in a neutral training or friendly sparring context; affiliation cue and individualized adult appearance rather than class-specific gear. No historical uniform insignia, weapon or real-person likeness.")
            info["content"]+=" "+text;info["original_content"]+=" "+text
            info["subject_parts"].append({"label":"School portrait reuse","text":text})
    elif _animal_subject_enabled() and spec.get("faction_id") and spec.get("subtype"):
        b=foundation(seed,"custom",{"rank":1,"archetype":spec["archetype"],**{k:spec[k] for k in ("gender","faction_id","subtype","form") if spec.get(k)}})
        rule_state=b;info=image_prompt_data(b)
        hint=str(spec.get("portrait_hint","")).strip()
        if hint:
            text=(" Additional named microform detail: " if _natural_pool_id()=="microform" else " Additional named animal detail: ")+hint.rstrip(".")+"."
            info["content"]+=text;info["original_content"]+=text
            info["subject_parts"].append({"label":"Named microform visual details" if _natural_pool_id()=="microform" else "Named animal physical traits","text":text.strip()})
    elif spec.get("portrait_subject_override") is True:
        # Authored non-playable creatures may use a playable class as a combat
        # stand-in. That is not their anatomy: use only the explicit motif.
        marker=_natural_marker() if _animal_subject_enabled() else ""
        subject=f"{marker}{spec['label']}. {spec['portrait_hint'].rstrip('.')}. No text or lettering."
        info={"content":subject,"original_content":subject,"subject":None,"visual_definition":None,"subject_parts":[{"label":"Authored creature anatomy and composition","text":subject}]}
    else:
        defs=definitions();hints=defs["boss_hints"]
        hint=spec.get("portrait_hint") or hints.get(spec["boss_id"],hints["default"])
        from .faction_rules import FACTIONS
        faction=FACTIONS.get(spec.get("faction_id"),{})
        profile=_pool_profiles().get(spec.get("faction_id"),{})
        if faction:
            actor="Adult-presenting nonbiological being" if profile.get("biological") is False or profile.get("nonbiological") else f"Adult {spec.get('gender','person')}"
            hint+=f". {actor} from {faction.get('name',spec['faction_id'])}. {faction.get('theme','')}"
            subtype=next((x for x in profile.get("subtypes",[]) if x.get("id")==spec.get("subtype")),{})
            if subtype:hint+=". Subtype: "+subtype.get("name",spec["subtype"])+". "+subtype.get("portrait_hint",subtype.get("traits",""))
            if spec.get("form"):hint+=". Form: "+str(spec["form"])
        elif spec.get("gender"):hint+=f". Adult {spec['gender']}"
        if spec.get("groups"):
            from .groupings import definitions as group_defs
            for dim in group_defs():
                member=next((m for m in dim["members"] if m["id"]==spec["groups"].get(dim["id"])),None)
                if member and dim["id"]!="faction":hint+=". "+dim["name"]+": "+member["name"]+". "+str(member.get("theme",member.get("description","")))[:200]
        values={"label":spec["label"],"hint":hint,"archetype":classes().get(spec["archetype"],{}).get("name",spec["archetype"]),"description":spec["description"]}
        original=substitute(defs.get("legacy_boss_portrait",defs["boss_portrait"]),**values)
        prompt=render("boss_portrait",**values)
        v=visual_details({"seed":seed,"species":profile.get("species"),**{k:spec[k] for k in ("faction_id","subtype","form","gender","archetype") if k in spec}})
        if v["layers"]:
            r=v["resolved"]
            fields=[("Species anatomy",r["anatomy"]),("Manifestation",r["details"]),("Clothing and accessories",[*r["clothing"],*r["accessories"]]),("Environment and light",[*r["environment"],*r["lighting"]])]
            parts=[{"label":label,"text":". ".join(text).rstrip(".")+"."} for label,text in fields if text]
            if r.get("composition"):
                parts.insert(0,{"label":"Species-appropriate composition","text":r["composition"].rstrip(".")+"."})
                prompt=re.sub(r"(?i)head[- ]and[- ]shoulders(?: portrait)?","portrait with the specified anatomy fully visible",prompt)
            parts.append({"label":"Named boss identity","text":prompt})
            prompt=" ".join(x["text"] for x in parts)
        else:parts=[{"label":"Named boss identity","text":prompt}]
        info={"content":prompt,"original_content":original,"subject":v["subject"],"visual_definition":v,"subject_parts":parts}
    if info is None:info={"content":prompt,"original_content":prompt,"subject":None,"visual_definition":None,"subject_parts":[]}
    from .media_subject import marker as medium_marker
    if marker:=medium_marker(spec):
        if "WB_VISUAL_CONTEXT[" not in info["content"]:
            info["content"]+=" "+marker;info["original_content"]+=" "+marker
    result=render("enemy_prefix",portrait=info["content"])
    data={"key":key,"kind":kind,"label":spec["label"],"spec":{k:v for k,v in spec.items() if k not in ("existing",)},"prompt":result,"seed":seed}
    from .art_rules import scope_row
    data["rule_subject"]=scope_row(rule_state)
    if diagnostic:data["diagnostic"]={**info,"content":result,"original_content":render("enemy_prefix",portrait=info["original_content"])}
    return data


def _settings(a,category="reusable_opponent",overrides=None):
    s=normalize_generation_settings(a.settings)
    keys=("comfy_mode","comfy_url","portrait_profile","model","clip_l","t5","vae","width","height","steps","guidance","lora","lora_strength","workflow_overrides","art_direction","flux_config","_installation_art_rules")
    return image_settings({k:copy.deepcopy(s[k]) for k in keys if k in s},category,overrides=overrides)

def _snapshots(a,items,overrides=None):
    return {category:_settings(a,category,overrides) for category in {enemy_category(item) for item in items.values()}}

def _signature_map(items,snapshots):
    signatures={k:signature_for(v) for k,v in snapshots.items()}
    return {k:signatures[enemy_category(item)] for k,item in items.items()}

def graph_for(s,data):
    category=enemy_category(data)
    if not s.get("_art_direction_snapshot"):s=image_settings(s,category)
    from .art_direction import for_subject
    s=for_subject(s,data.get("rule_subject"))
    s=dict(s)
    if type(s.get("_portrait_seed_override")) is int:s.update(seed_mode="fixed",seed=s["_portrait_seed_override"])
    composition=generation_prompt(s,category,data["prompt"])
    return flux.image_graph(s,composition["prompt"],int(data["seed"]),composed=True)

def _client(s):return flux.image_client(s)


@router.get("")
def preview(db=Depends(get_db),a:Account=Depends(account)):
    return _status(db,a)


class PoolMode(BaseModel):
    mode:Literal["compact","detailed"]


@router.put("/pool-mode")
def set_pool_mode(options:PoolMode,db=Depends(get_db),a:Account=Depends(account)):
    from .jobs import queue_lock
    from .art_direction import _latest_plan
    with queue_lock,gear_lock:
        db.refresh(a)
        if pool_mode(a.settings)!=options.mode:
            plan=_latest_plan(db,a.id,"enemy")
            if (any(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in _cache(db,a.id).values())
                or (plan and plan.data.get("status") in ("dispatching","running","paused"))):
                raise HTTPException(409,"Cancel waiting enemy portraits and let the running image finish before switching pool size.")
            a.settings={**a.settings,"enemy_pool_mode":options.mode}
            db.commit()
        return _status(db,a)


class QueueOptions(BaseModel):
    continue_all:bool=False
    retry_failed:bool=False
    restart_unfinished:bool=False
    keys:list[str]|None=None
    regenerate:bool=False
    replace_manual:bool=False
    style_id:str|None=None
    prompt_overrides:dict=Field(default_factory=dict)
    seed_mode:Literal["original","new"]|None=None


class EnemyImage(BaseModel):
    key:str
    media_id:str

@router.put("/image")
def assign_image(options:EnemyImage,db=Depends(get_db),a:Account=Depends(account)):
    from fastapi import HTTPException
    with gear_lock:
        spec=catalog(db,a).get(options.key);m=db.get(Media,options.media_id)
        if not spec or not m or m.owner!=a.id:raise HTTPException(404,"Unknown enemy portrait or image")
        row=_cache(db,a.id).get(options.key)
        if row and row.data.get("generation",{}).get("status") in ("queued","running","paused"):
            raise HTTPException(409,"Wait for or cancel queued generation before uploading replacement")
        if spec.get("kind")=="custom":
            c=db.get(Character,spec["character_id"])
            if not c or c.owner!=a.id:raise HTTPException(404,"Enemy missing")
            c.portrait=m.id
        data={"key":options.key,"kind":spec["kind"],"label":spec["label"],"spec":{k:v for k,v in spec.items() if k!="existing"},
              "image":m.id,"manual":True,"variants":remember_variant(row.data) if row else [],"module_id":a.module_id,"generation":{"status":"complete","step":"manual upload","mode":"manual"}}
        if row:row.data=data
        else:db.add(Entry(owner=a.id,kind=KIND,name=options.key,data=data))
        db.commit()
        return _status(db,a)

@router.post("/regenerate-plan")
def start_regeneration_plan(options:QueueOptions,db=Depends(get_db),a:Account=Depends(account)):
    """Persistent selected shared-opponent/boss regeneration; the bounded
    ordinary image worker refills this plan until every selected key is handled."""
    from .jobs import queue_lock
    from .art_direction import PLAN_KIND,_latest_plan
    from .db import uid
    with queue_lock,gear_lock:
        db.refresh(a)
        if not options.keys:raise HTTPException(422,"Select portraits to regenerate")
        keys=list(dict.fromkeys(options.keys))
        if len(keys)>20000:raise HTTPException(422,"Too many selected portraits")
        if options.prompt_overrides.get("manual_prompt") and len(keys)!=1:raise HTTPException(422,"Manual prompt override requires exactly one asset")
        previous=_latest_plan(db,a.id,"enemy")
        if previous and previous.data.get("status") in ("dispatching","running","paused"):
            raise HTTPException(409,"Finish or cancel the existing enemy portrait generation plan first")
        specs=catalog(db,a)
        if any(k not in specs for k in keys):raise HTTPException(422,"Unknown enemy portrait selection")
        rows=_cache(db,a.id);images=_images(db,a.id,rows)
        selected=[];sources={};skipped=0
        for key in keys:
            spec=specs[key];row=rows.get(key);manual=bool(spec.get("existing") or (row and row.data.get("manual")))
            if manual and not options.replace_manual:skipped+=1;continue
            selected.append(key);sources[key]=spec.get("existing") or images.get(key)
        from .art_direction import freeze_policy
        pid=uid();data={"status":"dispatching" if selected else "complete","total":len(selected),"remaining":selected,"dispatched":0,"dispatched_targets":[],"skipped":0,"replace_manual":options.replace_manual,"seed_mode":options.seed_mode or "original","style_id":options.style_id,"prompt_overrides":copy.deepcopy(options.prompt_overrides),"expected_sources":sources,"settings":freeze_policy(a.settings),"content_pack":copy.deepcopy(current_pack())}
        db.add(Entry(id=pid,owner=a.id,kind=PLAN_KIND,name="enemy",data=data));db.commit()
        return {"added":len(selected),"remaining":len(selected),"skipped":skipped,"selection_id":pid}

@router.post("/queue")
def queue(options:QueueOptions=QueueOptions(),db=Depends(get_db),a:Account=Depends(account)):
    try:
        if options.continue_all:
            from .art_direction import start_bulk_plan
            return start_bulk_plan("enemy",options,db,a)
        return queue_impl(options,db,a)
    except ValueError as exc:raise HTTPException(422,str(exc)[:800])

def queue_impl(options,db,a,*,plan_settings=None,batch_id=None,summary=False):
    # Same lock as character/gear mutations and portable import. No model call.
    from .jobs import queue_lock
    if options.prompt_overrides.get("manual_prompt") and len(options.keys or [])!=1:raise HTTPException(422,"Manual prompt override requires exactly one asset")
    overrides={**options.prompt_overrides,**({"style_id":options.style_id} if options.style_id else {})}
    with queue_lock,gear_lock:
        db.refresh(a)
        items=catalog(db,a,mode=pool_mode(plan_settings) if plan_settings is not None else None);rows=_cache(db,a.id);images=_images(db,a.id,rows);manual=_pending_character_jobs(db,a.id)
        from types import SimpleNamespace
        profile=a if plan_settings is None else SimpleNamespace(settings=plan_settings,module_id=a.module_id)
        snapshots=_snapshots(profile,items,overrides);signatures=_signature_map(items,snapshots);pending=shared_pending(db,KIND,a.module_id,signatures)
        capacity=max(0,min(MAX_PENDING,flux.queue_limit(profile.settings))-sum(e.data.get("generation",{}).get("status") in ("queued","running","paused") for e in rows.values()))
        queued=0;added_keys=[];blocked_keys=[];mission_cache={}
        keys=list(dict.fromkeys(options.keys)) if options.keys is not None else list(items)
        if len(keys)>20000 or any(k not in items for k in keys):raise HTTPException(422,"Unknown enemy portrait selection")
        if options.regenerate and not options.keys:raise HTTPException(422,"Select portraits to regenerate")
        for key in keys:
            spec=items[key]
            if queued>=capacity:break
            if (spec.get("existing") and not (options.regenerate and options.replace_manual)) or (key in images and not options.regenerate and not options.retry_failed) or spec.get("character_id") in manual:continue
            e=rows.get(key);oldgen=e.data.get("generation",{}) if e else {}
            canonical=canonical_enemy(spec)
            if canonical and key in pending:blocked_keys.append(key);continue
            if e and e.data.get("manual") and not options.replace_manual:continue
            if oldgen.get("status") in ("queued","running","paused"):continue
            if oldgen.get("status")=="failed" and not options.retry_failed and not options.regenerate:continue
            if key in images and not options.regenerate and oldgen.get("status")!="failed":continue
            try:data=_prepare(db,a,spec,mission_cache)
            except Exception:
                # A changed/deleted custom mission won't block the rest.
                continue
            settings=copy.deepcopy(snapshots[enemy_category(spec)])
            from .art_direction import for_subject
            settings=for_subject(settings,data.get("rule_subject"))
            rejected_seed=profile.settings.get("_preview_rejected_seeds",{}).get("enemy",{}).get(key)
            if type(rejected_seed) is int and settings.get("seed_mode")!="fixed":
                data["seed"]=rejected_seed;settings["_portrait_seed_override"]=rejected_seed
            elif options.seed_mode:
                # Explicit original/new choice takes precedence over global seed settings.
                import secrets
                current_image=spec.get("existing") or images.get(key)
                prior=(e.data if e else {}).get("generation",{}).get("metadata",{}).get("seed")
                if spec.get("kind")=="custom":
                    from .private_art import current_portrait_seed
                    c=db.get(Character,spec["character_id"])
                    if c:prior=current_portrait_seed(db,a,c)
                if is_shared_id(current_image):
                    prior=next((v.get("seed") for v in shared_variants("enemy",key,a.module_id) if v.get("id")==current_image),prior)
                if prior is None and e:prior=e.data.get("seed")
                if type(prior) is not int or prior<0:prior=data["seed"]
                seed=prior if options.seed_mode=="original" else secrets.randbelow(2147483648)
                if options.seed_mode=="new" and seed==prior:seed=(seed+1)%2147483648
                data["seed"]=seed;settings["_portrait_seed_override"]=seed
            elif options.regenerate or settings.get("seed_mode")=="random":
                import secrets
                data["seed"]=secrets.randbelow(2147483648)
            gen={"status":"queued","step":"waiting","settings":settings,"mode":settings.get("comfy_mode","mock"),"signature":signatures[key],"batch_id":batch_id}
            if (not options.restart_unfinished and oldgen.get("settings")==settings and oldgen.get("prompt_id")
                and oldgen.get("status")=="failed" and "Timed out" in str(oldgen.get("error",""))
                and e.data.get("prompt")==data["prompt"]):
                gen["prompt_id"]=oldgen["prompt_id"]
            old_image=spec.get("existing") or images.get(key)
            old_data=e.data if e else {"image":old_image,"manual":bool(spec.get("existing"))}
            data.update(image=old_image,generation=gen,shared=canonical,module_id=a.module_id,**({"content_pack":copy.deepcopy(current_pack())} if current_pack() else {}),regenerate_shared=bool(options.regenerate or (e and e.data.get("regenerate_shared"))),
                        replace_manual=bool(options.replace_manual),manual=bool(old_data.get("manual")),variants=remember_variant(old_data))
            if e:e.data=data
            else:
                e=Entry(owner=a.id,kind=KIND,name=key,data=data);db.add(e)
            queued+=1;added_keys.append(key)
        db.commit()
        result={"added":queued,"added_keys":added_keys,"blocked_keys":blocked_keys}
        return result if summary else {**_status(db,a),**result}


@router.post("/cancel")
def cancel(db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        count=0
        for e in _cache(db,a.id).values():
            g=e.data.get("generation",{})
            if g.get("status") in ("queued","paused"):
                e.data={**e.data,"generation":{**g,"status":"cancelled","step":"cancelled"}}
                count+=1
        from .art_direction import cancel_master_namespace
        cancel_master_namespace(db,a,"enemy")
        db.commit()
        return {**_status(db,a),"cancelled":count}


def _get(db,id):
    e=db.get(Entry,id)
    return e if e and e.kind==KIND else None


def _write(db,e,patch=None,fields=None):
    d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
    g.update(patch or {});g["updated"]=time.time()
    d["generation"]=g;d.update(fields or {})
    e.data=d;db.commit()


def _update(id,patch=None,fields=None):
    with gear_lock,Session() as db:
        e=_get(db,id)
        if not e:return False
        _write(db,e,patch,fields);return True


def resume_enemy_portraits():
    with gear_lock,Session() as db:
        for e in db.scalars(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="running")):
            d=copy.deepcopy(e.data);g=dict(d.get("generation") or {})
            if g.get("submitting"):
                g.update(status="failed",step="failed",error="Generation stopped during submission. Retry explicitly.",submitting=False)
            else:g.update(status="queued",step="resuming",error=None)
            d["generation"]=g;e.data=d
        db.commit()


def claim_enemy_portrait():
    from .art_direction import fill_plan
    fill_plan("enemy",Session)
    with gear_lock,Session() as db:
        e=db.scalar(select(Entry).where(Entry.kind==KIND,Entry.data["generation"]["status"].as_string()=="queued")
                    .order_by(Entry.created,Entry.id).limit(1))
        if not e:return None
        a=db.get(Account,e.owner)
        if not a:return None
        from .module_registry import valid_module
        if not valid_module(a.module_id):
            _write(db,e,{"status":"failed","step":"failed","error":"Required module unavailable or invalid"});return None
        with module_scope(a.module_id):
            if e.data.get("shared") and not canonical_enemy(e.data.get("spec",{})):
                _write(db,e,{"status":"failed","step":"failed","error":"Shared enemy definition no longer canonical"});return None
            if e.data.get("shared") and not e.data.get("regenerate_shared"):
                existing=find_variant("enemy",e.data.get("key"),e.data.get("generation",{}).get("signature"),a.module_id,allow_legacy=not e.data.get("generation",{}).get("signature"))
                if existing:
                    _write(db,e,{"status":"complete","step":"existing module portrait","error":None},{"image":existing["id"],"manual":False});return None
            settings=e.data.get("generation",{}).get("settings") or _settings(a,enemy_category(e.data))
            _write(db,e,{"status":"running","step":"starting","error":None,"settings":settings,"mode":settings.get("comfy_mode","mock")})
        return e.id


def _custom(db,e):
    if e.data.get("kind")!="custom":return None
    c=db.get(Character,e.data.get("spec",{}).get("character_id"))
    if not c or c.owner!=e.owner or not c.enemy or c.deleted:
        raise WorkflowError("Saved enemy is no longer available")
    db.refresh(c)
    return c


async def execute_enemy_portrait(id):
    with Session() as db:
        e=_get(db,id)
        if not e:return
        a=db.get(Account,e.owner)
        if not a:return
        module_id=a.module_id;pack=copy.deepcopy(e.data.get("content_pack") or {})
    try:
        from .module_registry import valid_module
        if not valid_module(module_id):raise WorkflowError("Required module is unavailable or invalid")
        with module_scope(module_id,pack):
            await _execute_enemy_portrait(id)
    except asyncio.CancelledError:raise
    except Exception as exc:
        _update(id,{"status":"failed","step":"failed","error":str(exc)[:2000],"submitting":False})


async def _execute_enemy_portrait(id):
    try:
        with gear_lock,Session() as db:
            e=_get(db,id)
            if not e:return
            c=_custom(db,e)
            if c is not None and c.portrait and not (e.data.get("replace_manual") and c.portrait==e.data.get("image")):
                _write(db,e,{"status":"complete","step":"existing portrait","error":None},{"image":c.portrait})
                return
            data=copy.deepcopy(e.data);owner=e.owner
        gen=data["generation"];settings=gen["settings"];cl=_client(settings);started=time.monotonic()
        name,p,graph,digest=graph_for(settings,data)
        metadata=gen.get("metadata") if gen.get("prompt_id") else None
        if metadata is None:metadata=flux.graph_metadata(p,graph,settings)
        _update(id,{"step":"validating","profile":name,"hash":digest,"metadata":metadata})
        if gen.get("submitting") and not gen.get("prompt_id"):gen["prompt_id_submitting"]=True
        def persist(patch,step):
            _update(id,{**patch,"step":step,"submitting":patch.get("prompt_id_submitting",False)})
        outputs=await flux.wait_image(cl,graph,settings,gen,pid_key="prompt_id",persist=persist,progress=lambda step:_update(id,{"step":step}))
        raw=await flux.download_image(cl,extract_output(outputs,p),settings)
        release=await flux.release_after_image(cl,settings)
        with gear_lock,Session() as db:
            e=_get(db,id)
            if not e:return
            c=_custom(db,e)
            # If the user added a portrait while the GPU ran, do not overwrite it.
            mid=c.portrait if c is not None and c.portrait and not (data.get("replace_manual") and c.portrait==data.get("image")) else None
            if not mid and data.get("shared") and canonical_enemy(data.get("spec",{})):
                mid=store_shared(active_module_id(),"enemy",data["key"],raw,{"prompt":metadata["prompt"],"seed":metadata["seed"],"style_id":metadata.get("artstyle"),"signature":settings_signature(settings),"family":"configured" if gen.get("signature") else "legacy","seconds":round(time.monotonic()-started,3),"format":settings.get("output_format","jpeg"),
                        "settings":{**settings,**(metadata.get("parameters") or {})},"mode":settings.get("comfy_mode","mock"),"profile":name,"hash":digest,"workflow_sha256":metadata.get("workflow_sha256")})
            if not mid:mid=store_image(db,owner,raw,"enemy-"+id+".jpg",quality=settings.get("jpeg_quality",80),format=settings.get("output_format","jpeg"),compression=settings.get("image_compression",True))
            if c is not None and (not c.portrait or (data.get("replace_manual") and c.portrait==data.get("image"))):c.portrait=mid
            _write(db,e,{"status":"complete","step":"complete","error":None,"submitting":False,"seconds":round(time.monotonic()-started,3),"metadata":metadata,"model_release":release},{"image":mid,"manual":False})
    except asyncio.CancelledError:raise
    except Exception as e:
        _update(id,{"status":"failed","step":"failed","error":str(e)[:2000],"submitting":False})


def _compact_lookup(cache):
    # One deterministic usable portrait per visual group; exact existing
    # images still take priority. Built once per battle, not per opponent.
    lookup={}
    for key in sorted(cache):
        group=_pool_group(key)
        if group is not None and cache[key]:lookup.setdefault(group,cache[key])
    return lookup


def _fill(cache,cid,gender,seed,fixed=None,faction_id=None,subtype_id=None,form=None,compact=None):
    if fixed and fixed in cache:return fixed,cache[fixed]
    key=pool_key(cid,gender,seed,faction_id,subtype_id,form)
    if key in cache:return key,cache[key]
    # Some variants may have completed before another. Deterministic
    # same-class/gender fallback while the queue runs.
    sibling=key.rsplit(":",1)[0]+":"+str(1-int(key.rsplit(":",1)[1]))
    if sibling in cache:return key,cache[sibling]
    # Compact variants (including those generated globally) are usable
    # in either profile mode. Do not mix different physical identities.
    fallback=(compact if compact is not None else _compact_lookup(cache)).get(_pool_group(key))
    if fallback:return key,fallback
    if _animal_subject_enabled() or _identity_pool_enabled() or _school_pool_enabled():return key,None # never substitute another visual form
    legacy=pool_key(cid,gender,seed,faction_id,subtype_id)
    sibling=legacy.rsplit(":",1)[0]+":"+str(1-int(legacy.rsplit(":",1)[1]))
    # Keep old save artwork visible until the owner explicitly generates the new form.
    generic=pool_key(cid,gender,seed,faction_id)
    generic_sibling=generic.rsplit(":",1)[0]+":"+str(1-int(generic.rsplit(":",1)[1]))
    return key,cache.get(legacy) or cache.get(sibling) or cache.get(generic) or cache.get(generic_sibling)


def apply_enemy_portraits(db,account,enemies,*,fixed_key=None):
    cache=_images(db,account.id,_cache(db,account.id))
    compact=_compact_lookup(cache)
    for i,c in enumerate(enemies):
        # Saved enemy characters always use their own portrait.
        if c.get("id"):
            key=f"custom:{c['id']}";c["portrait_key"]=key
            if not c.get("portrait"):c["portrait"]=cache.get(key)
            continue
        st=c["state"];fixed=f"{fixed_key}:{i}" if fixed_key else None
        key,mid=_fill(cache,st["archetype"],st.get("gender"),st.get("seed",i),fixed,st.get("faction_id"),st.get("subtype"),st.get("form"),compact)
        # Preserve the fixed key even when the reusable pool is incomplete.
        c["portrait_key"]=fixed or key
        if not c.get("portrait"):c["portrait"]=mid
    return enemies


def apply_snapshot_portraits(db,account,state):
    """Hydrate a missing portrait in old or in-progress snapshots only."""
    summons=[u for u in state.get("units",[]) if u.get("summon") and not u.get("portrait")]
    if summons:
        from .mission_backgrounds import background_map
        shared=background_map(db,account)
        for u in summons:u["portrait"]=shared.get(u.get("asset_key") or "summon:"+str(u.get("summon_id","")))
    if not any(u.get("side")=="B" and not u.get("portrait") and not u.get("summon") for u in state.get("units",[])):return state
    cache=_images(db,account.id,_cache(db,account.id))
    compact=_compact_lookup(cache)
    for i,u in enumerate([u for u in state.get("units",[]) if u.get("side")=="B" and not u.get("summon")]):
        if u.get("portrait"):continue
        if u.get("character"):
            c=db.get(Character,u["character"])
            if c and c.owner==account.id:u["portrait"]=c.portrait or cache.get(f"custom:{c.id}")
            continue
        fixed=u.get("portrait_key")
        if not fixed:
            if state.get("mission"):fixed=f"campaign:{state['mission']}:{i}"
            elif state.get("boss_id"):fixed=f"boss:{state['boss_id']}:{i}"
        seed=u.get("appearance_seed") if u.get("appearance_seed") is not None else f"{state.get('seed')}:{u.get('name')}:{i}"
        _,mid=_fill(cache,u["archetype"],u.get("gender"),seed,fixed,u.get("faction_id"),u.get("subtype"),u.get("form"),compact)
        u["portrait"]=mid
    return state


def portable_cache_data(data,character_ids,media_ids):
    """Validate/sanitize imported cache records. Incomplete work requires a
    fresh explicit Settings click; never resume a prompt from another host.
    """
    if not isinstance(data,dict):raise ValueError("Invalid enemy portrait cache record")
    kind=data.get("kind")
    if kind not in CATEGORIES:raise ValueError("Invalid enemy portrait kind")
    raw=data.get("spec")
    if not isinstance(raw,dict):raise ValueError("Invalid enemy portrait spec")
    label=str(data.get("label","Enemy"))[:200]
    spec={}
    def string(key,maxlen=100):
        v=raw.get(key)
        if not isinstance(v,str) or not v or len(v)>maxlen:raise ValueError("Invalid enemy portrait key")
        return v
    def number(key,lo,hi):
        v=raw.get(key)
        if type(v) is not int or not lo<=v<=hi:raise ValueError("Invalid enemy portrait index")
        return v
    if kind=="custom":
        cid=string("character_id")
        if cid not in character_ids:return None # purged saved enemy
        spec["character_id"]=cid;key=f"custom:{cid}"
    elif kind=="campaign":
        mid=string("mission_id")
        spec={"mission_id":mid,"index":number("index",0,4),"rank":number("rank",1,max_rank()),"level":number("level",1,max_level()),"size":number("size",1,5)}
        if spec["index"]>=spec["size"]:raise ValueError("Invalid enemy portrait mission index")
        key=f"campaign:{mid}:{spec['index']}"
    elif kind=="boss":
        bid=string("boss_id")
        spec={"boss_id":bid,"archetype":string("archetype",80),"description":str(raw.get("description",""))[:300]}
        key=f"boss:{bid}:0"
    else:
        cid=string("archetype",80);gender=string("gender",16);variant=number("variant",0,VARIANTS-1)
        if gender not in (*GENDERS,*_genders()) and not (_identity_pool_enabled() and gender=="unspecified"):raise ValueError("Invalid enemy portrait gender")
        spec={"archetype":cid,"gender":gender,"variant":variant}
        faction_id=raw.get("faction_id")
        if faction_id is not None:
            if faction_id not in _pool_profiles():raise ValueError("Invalid enemy portrait faction")
            spec["faction_id"]=faction_id
        subtype_id=raw.get("subtype")
        if subtype_id is not None:
            if not isinstance(subtype_id,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,79}",subtype_id):raise ValueError("Invalid enemy portrait subtype")
            if not faction_id:raise ValueError("Subtype requires a people")
            spec["subtype"]=subtype_id
        form=raw.get("form")
        if form is not None:
            profile=_pool_profiles().get(faction_id,{})
            sub=next((x for x in profile.get("subtypes",[]) if x.get("id")==subtype_id),{})
            if not isinstance(form,str) or form not in {f["value"] for f in sub.get("forms",[])}:raise ValueError("Invalid portrait manifestation")
            spec["form"]=form
        if _animal_subject_enabled() or _identity_pool_enabled():
            profile=_pool_profiles().get(faction_id,{})
            sub=next((x for x in profile.get("subtypes",[]) if x.get("id")==subtype_id),{})
            if not sub or form not in {x["value"] for x in sub.get("forms",[])} or gender not in _pool_identity_genders(profile,sub):raise ValueError("Invalid reusable portrait identity")
            from .compatibility import candidates
            if cid not in candidates(faction_id,subtype_id):raise ValueError("Invalid reusable portrait representative class")
        if _school_pool_enabled():
            from .compatibility import candidates
            if not faction_id or subtype_id or form or gender not in _genders() or cid not in candidates(faction_id):raise ValueError("Invalid school portrait identity")
        key=_pool_id(_pool_subject_id(cid),gender,variant,faction_id,subtype_id,form)
    if data.get("key")!=key:raise ValueError("Enemy portrait key/spec mismatch")
    image=data.get("image")
    if image and (not isinstance(image,str) or image not in media_ids) and not (is_shared_id(image) and shared_path(active_module_id(),image)):
        image=None # an old cache may point to a deleted image; keep other data
    gen=data.get("generation",{})
    if not isinstance(gen,dict):gen={}
    generation={"status":"complete" if image else "cancelled","step":"imported" if image else "waiting for explicit generation"}
    if gen.get("mode") in ("mock","live"):generation["mode"]=gen["mode"]
    seed=data.get("seed",stable_seed(key));seed=seed if type(seed) is int and 0<=seed<=2**53-1 else stable_seed(key)
    return {"key":key,"kind":kind,"label":label,"spec":_spec(key,kind,label,**spec),"seed":seed,"image":image,"manual":bool(data.get("manual") and image),"shared":bool(is_shared_id(image)),"module_id":active_module_id(),"variants":portable_variant_history(data,media_ids),"generation":generation}


def remap_cache_key(data):
    spec=data["spec"];kind=data["kind"]
    if kind=="custom":key=f"custom:{spec['character_id']}"
    elif kind=="campaign":key=f"campaign:{spec['mission_id']}:{spec['index']}"
    elif kind=="boss":key=f"boss:{spec['boss_id']}:0"
    else:key=_pool_id(_pool_subject_id(spec["archetype"]),spec["gender"],spec["variant"],spec.get("faction_id"),spec.get("subtype"),spec.get("form"))
    data["key"]=spec["key"]=key
    return key
