"""Optional module-authored personal lore.

Declarative lists provide deterministic immutable fragments of fictional lore.
They contain no numerical combat rules, user notes, or LLM-authored state.
"""
from __future__ import annotations
import random
from .compatibility import _peek
from .groupings import group_fields

VERSION=1

def config(data=None):
    raw=data.get("dream_identity",{}) if data is not None else _peek("dream_identity",{})
    return raw if isinstance(raw,dict) and raw.get("enabled") is True else {}

def validate_config(data):
    raw=data.get("dream_identity",{})
    if not raw:return
    from .module_registry import require
    require(isinstance(raw,dict) and set(raw)<={"enabled","origin_dreams","memory_fragments","origin_dimension"} and type(raw.get("enabled")) is bool,"Invalid narrative identity")
    if not raw["enabled"]:return
    if "origin_dimension" in raw:
        dims={g["id"]:g for g in data.get("groupings",[])}
        dim=raw["origin_dimension"]
        require(isinstance(dim,str) and dim in dims,"Unknown narrative origin dimension")
        require(not data.get("anatomy",{}).get("origin_from_habitat"),"Narrative origin and anatomy origin must not conflict")
        require({m["id"] for m in dims[dim]["members"]}<={v["value"] for v in data.get("appearance",{}).get("origin",[])},"Narrative origin is absent from authored appearance origin")
    for k in ("origin_dreams","memory_fragments"):
        v=raw.get(k)
        require(isinstance(v,list) and 1<=len(v)<=1000 and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in v) and len(set(v))==len(v),"Invalid narrative list "+k)

def _variants(state):
    profile=_peek("species",{}).get(state.get("faction_id"),{})
    sub=next((x for x in profile.get("subtypes",[]) if x.get("id")==state.get("subtype")),{})
    return [f["value"] for f in sub.get("forms",[]) if f["value"]!=state.get("form")]

def assign(state):
    """No mutation on legacy modules, existing identities or repeated calls."""
    cfg=config()
    if not cfg or "narrative_identity" in state:return False
    r=random.Random(str(state.get("seed",0))+":narrative-identity:v1")
    variants=_variants(state)
    canonical=canonical_origin(state,cfg)
    if canonical is not None:state["origin"]=canonical
    state["narrative_identity"]={"version":VERSION,
        "origin_dream":r.choice(cfg["origin_dreams"]),
        "memory_fragment":r.choice(cfg["memory_fragments"]),
        "alternative_form":r.choice(variants) if variants and r.random()<.65 else None}
    return True

def canonical_origin(state,cfg=None):
    cfg=config() if cfg is None else cfg
    dim=cfg.get("origin_dimension")
    return state.get("groups",{}).get(dim) if dim else None

def validate_state(state):
    v=state.get("narrative_identity")
    if v is None:return
    cfg=config()
    if not cfg or not isinstance(v,dict) or set(v)!={"version","origin_dream","memory_fragment","alternative_form"} or type(v.get("version")) is not int or v["version"]!=VERSION:
        raise ValueError("Invalid narrative identity")
    for field,key in (("origin_dream","origin_dreams"),("memory_fragment","memory_fragments")):
        if v[field] not in cfg[key]:raise ValueError("Unknown narrative fact: "+field)
    if v["alternative_form"] is not None and v["alternative_form"] not in _variants(state):raise ValueError("Invalid alternate appearance")
    canonical=canonical_origin(state,cfg)
    if canonical is not None and state.get("origin")!=canonical:raise ValueError("Narrative origin differs from authored group")

def view(state):
    if not config():return None
    facts=state.get("narrative_identity",{})
    # The grouping schema supplies traits/labels; the alternate form never changes
    # recruitment identity, eligibility or its primary appearance/portrait.
    g=group_fields(state)
    group_names=g["group_labels"]
    variant=state.get("form")
    encounter=_peek("combat_rules",{}).get("encounter",{})
    clazz=state.get("archetype")
    return {"initialized":bool(facts),"origin_dream":facts.get("origin_dream"),"memory_fragment":facts.get("memory_fragment"),
            "stability":encounter.get("individual_initial_by_class",{}).get(clazz,encounter.get("individual_initial",70)) if encounter else None,
            "stability_preference":encounter.get("stability_affinity",{}).get(clazz,"neutral") if encounter else None,
            "form":variant,"alternative_form":facts.get("alternative_form"),"groups":group_names,
            "dream_name":state.get("identity",{}).get("alias","")}

def local_facts(state):
    v=view(state)
    if not v:return {}
    facts={"origin_dream":v.get("origin_dream") or "a forgotten dream","memory_fragment":v.get("memory_fragment") or "a fading memory",**v["groups"]}
    dim=config().get("origin_dimension")
    if dim and dim in v["groups"]:facts["origin"]=v["groups"][dim]
    return facts

def bio_facts(state):
    v=view(state)
    if not v:return {}
    return {"narrative_identity":{**{k:value for k,value in v.items() if k not in ("stability","stability_preference")},"fiction_rule":"These are fictional, authored and immutable character facts; explain a coherent origin, emotion, symbol and memory. Do not prescribe meanings for real dreams, change rules, add abilities/statistics, or invent new species, origin dimensions or primary/alternate forms."}}
