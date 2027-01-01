"""Optional module-authored species/variant compendium and stable specimen evidence.

Recruited non-enemy individuals count once by an immutable evidence ID, even
after permanent deletion or import of the same original specimen. The live
roster and stored evidence are owner-scoped. No generated or enemy catalogue
entries are counted as discoveries.
"""
from __future__ import annotations
from collections import defaultdict
import copy,re
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy import select,event
from sqlalchemy.orm import Session as OrmSession
from .auth import account
from .content import read,module_scope,abilities,classes,active_module_id
from .db import Account,Character,Entry,get_db,uid
from .gear_rules import gear_lock

router=APIRouter(prefix="/api/compendium",tags=["collection"])
KIND="compendium_discovery"
VERSION=1
MAX_SPECIMENS=100_000
MAX_ABILITIES=1500
_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,99}$")
_ORIGIN=re.compile(r"^specimen:[a-f0-9]{32}$")
METRICS=("compendium_taxa","compendium_variants","compendium_groups")
VARIANT_KINDS=("species","subspecies","breed","form","morphology","variant")

def valid_origin(value):return isinstance(value,str) and bool(_ORIGIN.fullmatch(value))
def _id(value):return isinstance(value,str) and bool(_ID.fullmatch(value))
def config(data=None):
    value=(data or {}).get("compendium",{}) if data is not None else read("compendium",{})
    return value if isinstance(value,dict) and value.get("enabled") is True else None
def enabled():return bool(config())
def _profiles(data=None):return data.get("species",{}) if data is not None else read("species",{})
def _variants(data=None):
    out={}
    for gid,profile in _profiles(data).items():
        for variant in profile.get("subtypes",[]):
            if variant.get("taxon_id") and variant.get("variant_kind") in VARIANT_KINDS:
                out[variant["id"]]={**variant,"group_id":gid,"group_name":profile.get("name",profile.get("species",gid)),"group_species":profile.get("species",gid)}
    return out
def validate(data):
    raw=data.get("compendium")
    if raw is None or isinstance(raw,dict) and raw.get("enabled") is False:return
    def need(ok,msg):
        if not ok:raise ValueError("Compendium: "+msg)
    cfg=config(data)
    need(bool(cfg) and isinstance(cfg.get("name"),str) and 1<=len(cfg["name"])<=100,"invalid name")
    need(set(cfg)<={"enabled","name","description","achievements"},"unknown configuration keys")
    need(isinstance(cfg.get("description",""),str) and len(cfg.get("description",""))<=1500,"invalid description")
    variants=_variants(data);all_variants=[s for p in _profiles(data).values() for s in p.get("subtypes",[])]
    need(1<=len(variants)<=5000 and len(variants)==len(all_variants),"every subtype requires unique compendium metadata")
    taxa={}
    for vid,v in variants.items():
        need(_id(vid) and _id(v.get("taxon_id")) and isinstance(v.get("taxon_name"),str) and 1<=len(v["taxon_name"])<=160,"invalid taxon metadata")
        need(isinstance(v.get("name"),str) and v.get("name") and v.get("variant_kind") in VARIANT_KINDS,"invalid variant metadata")
        need(isinstance(v.get("scientific_name",""),str) and len(v.get("scientific_name",""))<=200,"invalid scientific name")
        key=v["taxon_id"];identity=(v["taxon_name"],v["group_id"])
        need(key not in taxa or taxa[key]==identity,"inconsistent taxon group/name")
        taxa[key]=identity
    milestones=cfg.get("achievements",[])
    need(isinstance(milestones,list) and len(milestones)<=80,"invalid achievement list")
    ids={x.get("id") for x in data.get("world_rules",{}).get("quests",{}).get("achievements",[])}
    maximum=dict(zip(METRICS,(len(taxa),len(variants),len({v["group_id"] for v in variants.values()}))))
    for row in milestones:
        need(isinstance(row,dict) and set(row)<={"id","name","metric","target","label","reward","category"},"invalid achievement fields")
        need(_id(row.get("id")) and row["id"].startswith("compendium_") and row["id"] not in ids,"duplicate or invalid achievement ID")
        ids.add(row["id"])
        need(all(isinstance(row.get(k),str) and 1<=len(row[k])<=180 for k in ("name","label","category")),"invalid achievement labels")
        metric=row.get("metric");target=row.get("target")
        need(metric in METRICS and type(target) is int and 1<=target<=maximum[metric],"achievement target exceeds catalogue")
        reward=row.get("reward");need(isinstance(reward,dict) and set(reward)=={"training","promotion","tokens","materials","gear_specs","farm_marks"},"invalid reward shape")
        need(all(type(reward[k]) is int and 0<=reward[k]<=100000 for k in ("training","promotion")) and type(reward["farm_marks"]) is int and 0<=reward["farm_marks"]<=20,"invalid reward")
        from .progression import LEGACY_TOKEN_IDS
        known_tokens={x["id"] for x in data.get("progression",{}).get("token_definitions",[])} or set(LEGACY_TOKEN_IDS)
        need(isinstance(reward["tokens"],dict) and set(reward["tokens"])<=known_tokens and all(type(n) is int and 0<n<=20 for n in reward["tokens"].values()),"invalid token reward")
        # These milestones use only the ordinary wallet; module-specific goods
        # can still be authored in the existing quest system.
        need(reward["materials"]=={} and reward["gear_specs"]==[],"compendium milestones use wallet rewards only")
    return len(taxa)
def milestone_definitions():
    cfg=config();return list(cfg.get("achievements",[])) if cfg else []
def blank():return {"version":VERSION,"specimens":{}}
def validate_record(value):
    if not isinstance(value,dict) or set(value)!={"version","specimens"} or value["version"]!=VERSION or not isinstance(value["specimens"],dict) or len(value["specimens"])>MAX_SPECIMENS:raise ValueError("Invalid compendium record")
    out={}
    for origin,item in value["specimens"].items():
        if not valid_origin(origin) or not isinstance(item,dict) or set(item)!={"variant_id","rank","level","abilities"} or not _id(item["variant_id"]):raise ValueError("Invalid compendium specimen")
        if type(item["rank"]) is not int or not 1<=item["rank"]<=40 or type(item["level"]) is not int or not 1<=item["level"]<=1000:raise ValueError("Invalid compendium specimen rank or level")
        skills=item["abilities"]
        if not isinstance(skills,list) or len(skills)>MAX_ABILITIES or any(not _id(x) for x in skills):raise ValueError("Invalid compendium specimen abilities")
        out[origin]={**item,"abilities":sorted(set(skills))}
    return {"version":VERSION,"specimens":out}
def _merge_item(items,origin,item):
    previous=items.get(origin)
    if previous is None:
        if len(items)<MAX_SPECIMENS:items[origin]=copy.deepcopy(item)
    elif previous["variant_id"]==item["variant_id"]:
        items[origin]={"variant_id":previous["variant_id"],"rank":max(previous["rank"],item["rank"]),"level":max(previous["level"],item["level"]),"abilities":sorted(set(previous["abilities"])|set(item["abilities"]))[:MAX_ABILITIES]}
    # Conflicting imported lineages cannot change the originally recorded
    # species; actual current ownership remains separately visible.
def merge(old,new):
    a=copy.deepcopy(old)
    for origin,item in new["specimens"].items():_merge_item(a["specimens"],origin,item)
    return a
def _records(db,owner):
    rows=list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND)))
    rows.extend(x for x in db.new if isinstance(x,Entry) and x.owner==owner and x.kind==KIND and x not in rows)
    return rows
def _saved(db,owner):
    value=blank()
    for row in _records(db,owner):value=merge(value,validate_record(row.data))
    return value
def _save(db,owner,value):
    rows=_records(db,owner)
    if rows:
        first=rows[0];combined=value
        for row in rows:combined=merge(validate_record(row.data),combined)
        if first.data!=combined:first.data=combined
        # Normally there is a single row; merge duplicate durable evidence
        # rather than recording the same lineage twice.
        for extra in rows[1:]:
            if extra in db.new:db.expunge(extra)
            else:db.delete(extra)
    elif value["specimens"]:db.add(Entry(owner=owner,kind=KIND,name="Species discoveries",data=value))
def import_record(db,owner,value,ids=None):
    if not enabled():raise ValueError("Compendium is disabled in this module")
    _save(db,owner,validate_record(value))
def _specimen(c,catalog,stamp=False):
    if c.enemy or not isinstance(c.state,dict):return None
    state=c.state;vid=state.get("subtype")
    if vid not in catalog:return None
    origin=state.get("compendium_origin")
    if not valid_origin(origin):
        origin="specimen:"+((c.id or uid()).lower())
        if not valid_origin(origin):origin="specimen:"+uid()
        if stamp:c.state={**state,"compendium_origin":origin}
    if not valid_origin(origin):return None
    rank=c.rank or state.get("rank",0);level=c.level or state.get("level",0)
    if type(rank) is not int or not 1<=rank<=40 or type(level) is not int or not 1<=level<=1000:return None
    learned=state.get("abilities",{});passive=state.get("passives",[])
    skills=set(learned) if isinstance(learned,dict) else set()
    if isinstance(passive,list):skills.update(x for x in passive if isinstance(x,str))
    skills={x for x in skills if _id(x) and x not in ("basic","wait")}
    return origin,{"variant_id":vid,"rank":rank,"level":level,"abilities":sorted(skills)[:MAX_ABILITIES]}
def capture(db,owner,chars,stamp=True):
    if not enabled():return
    catalog=_variants();new=blank()
    for c in chars:
        v=_specimen(c,catalog,stamp)
        if v:_merge_item(new["specimens"],v[0],v[1])
    if new["specimens"]:_save(db,owner,new)
@event.listens_for(OrmSession,"before_flush")
def capture_changes(db,flush_context,instances):
    changes={x for x in set(db.new)|set(db.dirty)|set(db.deleted) if isinstance(x,Character) and x.owner}
    if not changes or db.info.get("compendium_capture"):return
    with db.no_autoflush:
        db.info["compendium_capture"]=True
        try:
            for owner in {x.owner for x in changes}:
                a=db.get(Account,owner)
                if not a:continue
                with module_scope(a.module_id):
                    if enabled():capture(db,owner,[x for x in changes if x.owner==owner])
        finally:db.info.pop("compendium_capture",None)

def _current(db,owner):return list(db.scalars(select(Character).where(Character.owner==owner,Character.enemy==False)))
def evidence(db,owner,chars=None):
    catalog=_variants();saved=_saved(db,owner)
    for c in (_current(db,owner) if chars is None else chars):
        record=_specimen(c,catalog)
        if record:_merge_item(saved["specimens"],record[0],record[1])
    return saved
def achievement_metrics(db,a,chars=None):
    if not enabled():return {}
    catalog=_variants();records=evidence(db,a.id,chars)["specimens"]
    vids={r["variant_id"] for r in records.values() if r["variant_id"] in catalog}
    return dict(zip(METRICS,(len({catalog[k]["taxon_id"] for k in vids}),len(vids),len({catalog[k]["group_id"] for k in vids}))))
def _groups(catalog):return {v["group_id"]:v["group_name"] for v in catalog.values()}
def _labels(table,ids):
    return [{"id":k,"name":table.get(k,{}).get("name",k.replace("_"," ").title())} for k in ids]
def _label_maps():
    raw=read("anatomy",{})
    return {k:raw.get(k,{}) for k in ("types","sizes","movements","habitats")}
def _summary(records,live):
    rank=max([r["rank"] for r in records],default=0);level=max([r["level"] for r in records],default=0)
    best=next((x for x in sorted(live,key=lambda c:(c.rank,c.level,c.created or 0),reverse=True) if x.portrait),None)
    return {"discovered":bool(records),"recruited":len(records),"owned":len(live),"highest_rank":rank,"highest_level":level,
            "known_ability_ids":sorted({v for r in records for v in r["abilities"]}),"portrait":best.portrait if best else None}
def _filter_choices(catalog,labels):
    return {"groups":[{"id":k,"name":v} for k,v in sorted(_groups(catalog).items())],
            "taxa":[{"id":k,"name":v} for k,v in sorted({v["taxon_id"]:v["taxon_name"] for v in catalog.values()}.items(),key=lambda x:x[1])],
            "anatomy":_labels(labels["types"],sorted({v["anatomy_id"] for v in catalog.values() if v.get("anatomy_id")})),
            "size":_labels(labels["sizes"],sorted({v["size_id"] for v in catalog.values() if v.get("size_id")})),
            "movement":_labels(labels["movements"],sorted({k for v in catalog.values() for k in v.get("movement_ids",[])})),
            "habitat":_labels(labels["habitats"],sorted({k for v in catalog.values() for k in v.get("habitat_ids",[])})),
            "variant_kind":[{"id":k,"name":k.title()} for k in VARIANT_KINDS if any(v["variant_kind"]==k for v in catalog.values())]}
@router.get("")
def overview(q:str="",group:str="",taxon:str="",variant_kind:str="",anatomy:str="",size:str="",movement:str="",habitat:str="",status:str="all",page:int=Query(1,ge=1),limit:int=Query(24,ge=1,le=60),db=Depends(get_db),a:Account=Depends(account)):
    cfg=config()
    if not cfg:return {"enabled":False,"items":[]}
    if status not in ("all","discovered","undiscovered","owned"):raise HTTPException(422,"Unknown discovery state")
    catalog=_variants();labels=_label_maps();filters=_filter_choices(catalog,labels)
    for field,want in (("groups",group),("taxa",taxon),("variant_kind",variant_kind),("anatomy",anatomy),("size",size),("movement",movement),("habitat",habitat)):
        if want and want not in {x["id"] for x in filters[field]}:raise HTTPException(422,"Unknown compendium filter")
    chars=_current(db,a.id);live=defaultdict(list);records=defaultdict(list);taxa=defaultdict(list)
    for c in chars:
        if not c.deleted and c.state.get("subtype") in catalog:live[c.state["subtype"]].append(c)
    for r in evidence(db,a.id,chars)["specimens"].values():
        if r["variant_id"] in catalog:records[r["variant_id"]].append(r)
    for vid,v in catalog.items():taxa[v["taxon_id"]].append(vid)
    discovered={vid for vid,v in records.items() if v}
    groups=_groups(catalog)
    from .module_registry import get_module
    local=(get_module(active_module_id()) or {}).get("locales",{}).get(a.settings.get("language","en"),{})
    def matches_query(v):
        if not q:return True
        parts=[str(v.get(k,"")) for k in ("name","taxon_name","scientific_name","group_name")]
        return q[:150].casefold() in " ".join(parts+[local.get(k,k) for k in parts]).casefold()
    def matched(v):
        vid=v["id"];seen=vid in discovered
        if status=="discovered" and not seen or status=="undiscovered" and seen or status=="owned" and not live.get(vid):return False
        return (not group or v["group_id"]==group) and (not taxon or v["taxon_id"]==taxon) and (not variant_kind or v["variant_kind"]==variant_kind) and (not anatomy or v.get("anatomy_id")==anatomy) and (not size or v.get("size_id")==size) and (not movement or movement in v.get("movement_ids",[])) and (not habitat or habitat in v.get("habitat_ids",[])) and matches_query(v)
    chosen=[(k,[vid for vid in vs if matched(catalog[vid])]) for k,vs in taxa.items()]
    chosen=sorted((x for x in chosen if x[1]),key=lambda x:catalog[x[1][0]]["taxon_name"].casefold())
    skill_catalog=abilities();class_catalog=classes()
    dev=read("development",{})
    evolution=dev.get("evolution",{}) if dev.get("evolution",{}).get("enabled") else {}
    symbiosis=dev.get("symbiosis",{}) if dev.get("symbiosis",{}).get("enabled") else {}
    group_classes=defaultdict(set)
    if symbiosis:
        for variant in catalog.values():group_classes[variant["group_id"]].update(variant.get("allowed_classes") or class_catalog)
    def criteria(selector,gid,legal):
        return (not selector.get("groups") or gid in selector["groups"]) and (not selector.get("classes") or bool(set(legal)&set(selector["classes"])))
    def development_options(v,legal):
        gid=v["group_id"]
        out={}
        if evolution:out["evolution_paths"]=[{"id":p["id"],"name":p["name"],"description":p.get("description","")} for p in evolution.get("paths",[]) if criteria(p,gid,legal)]
        if symbiosis:
            partners={}
            for r in symbiosis.get("rules",[]):
                for left,right in ((r.get("left",{}),r.get("right",{})),(r.get("right",{}),r.get("left",{}))):
                    if criteria(left,gid,legal):
                        for other,other_classes in group_classes.items():
                            if criteria(right,other,other_classes):partners[other]={"id":other,"name":groups[other]}
            out["symbiosis_partners"]=list(partners.values())
        return out
    from .compatibility import candidates
    def named_skills(ids):return [{"id":k,"name":skill_catalog[k]["name"],"category":skill_catalog[k].get("category")} for k in ids if k in skill_catalog]
    def variant_row(vid):
        v=catalog[vid];s=_summary(records[vid],live[vid]);legal=candidates(v["group_id"],vid)
        if v.get("allowed_classes") is not None:legal={k:w for k,w in legal.items() if k in v["allowed_classes"]}
        return {"id":vid,"name":v["name"],"variant_kind":v["variant_kind"],"scientific_name":v.get("scientific_name",""),
                "anatomy":_labels(labels["types"],[v["anatomy_id"]]) if v.get("anatomy_id") else [],
                "size":_labels(labels["sizes"],[v["size_id"]]) if v.get("size_id") else [],
                "movements":_labels(labels["movements"],v.get("movement_ids",[])),"habitats":_labels(labels["habitats"],v.get("habitat_ids",[])),
                "classes":_labels(class_catalog,legal),**{k:v[k] for k in ("envelope_type","energy_economy") if k in v},**development_options(v,legal),"natural_slots":v.get("natural_slots",[]),**s,"known_abilities":named_skills(s["known_ability_ids"])}
    result=[]
    for tid,vs in chosen[(page-1)*limit:page*limit]:
        all_ids=taxa[tid];v=catalog[all_ids[0]]
        summary=_summary([r for vid in all_ids for r in records[vid]],[c for vid in all_ids for c in live[vid]])
        result.append({"id":tid,"name":v["taxon_name"],"group_id":v["group_id"],"group_name":v["group_name"],"total_variants":len(all_ids),
                       "discovered_variants":sum(vid in discovered for vid in all_ids),**summary,"known_abilities":named_skills(summary["known_ability_ids"]),
                       "variants":[variant_row(vid) for vid in sorted(vs,key=lambda k:catalog[k]["name"].casefold())]})
    taxa_seen={catalog[k]["taxon_id"] for k in discovered};groups_seen={catalog[k]["group_id"] for k in discovered}
    from .quests import _journal,_view_task
    _,journal=_journal(db,a.id);metric=dict(zip(METRICS,(len(taxa_seen),len(discovered),len(groups_seen))))
    return {"enabled":True,"sexless":bool(read("names",{}).get("sexless",False)),"name":cfg["name"],"description":cfg.get("description",""),"items":result,"page":page,"limit":limit,"total":len(chosen),
            "filters":filters,"completion":{"taxa":{"discovered":len(taxa_seen),"total":len(taxa)},"variants":{"discovered":len(discovered),"total":len(catalog)},"groups":{"discovered":len(groups_seen),"total":len(groups)}},
            "group_progress":[{"id":k,"name":n,"total":sum(v["group_id"]==k for v in catalog.values()),"discovered":sum(catalog[vid]["group_id"]==k for vid in discovered)} for k,n in groups.items()],
            "milestones":[_view_task(a,x,metric.get(x["metric"],0),x["id"] in journal["achievements_claimed"]) for x in milestone_definitions()]}
