import random,math,json,copy,re
from pydantic import BaseModel,Field,ConfigDict,field_validator
from .content import ATTRS,DAMAGE,read,ranks,classes,abilities,settings,max_rank
from .names import choose_name,name_text,choose_alias
from .faction_rules import faction_id_for_seed
from .gear_rules import active_set_bonuses
from .talents import apply_base as apply_talents
class Biography(BaseModel):
    model_config=ConfigDict(extra="ignore",str_strip_whitespace=True)
    first_name:str=Field(min_length=1,max_length=80)
    last_name:str=Field(max_length=80)
    @field_validator("last_name")
    @classmethod
    def required_family_name(cls,value):
        from .names import allows_mononym
        if not value and not allows_mononym():
            raise ValueError("Family name required for this module")
        return value
    alias:str=Field(default="",max_length=100)
    description:str=Field(default="",max_length=1000)
    personality:str=Field(min_length=1,max_length=500)
    biography:str=Field(min_length=1,max_length=4000)
    motivation:str=Field(min_length=1,max_length=800)
    quote:str=Field(default="",max_length=500)
    specialization_tags:list[str]=Field(default_factory=list,max_length=15)
def parse_bio(text,assigned=None):
    t=str(text).strip()
    if t.startswith("```"):t=t.split("\n",1)[1].rsplit("```",1)[0].strip()
    # Existing custom nodes still request the same JSON fields; the game's
    # assigned name is authoritative even when the LLM omits or changes it.
    if assigned is None:return Biography.model_validate_json(t).model_dump()
    obj=json.loads(t)
    if not isinstance(obj,dict):raise ValueError("Expected biography JSON object")
    given=obj.get("first_name");family=obj.get("last_name")
    if isinstance(given,str) and isinstance(family,str) and given.strip() and (family.strip() or not assigned.get("last_name")):
        old=f"{given.strip()} {family.strip()}".strip()
        new=name_text(assigned)
        if old!=new:
            for field in ("description","biography","motivation","personality","quote"):
                if isinstance(obj.get(field),str):
                    obj[field]=re.sub(r"(?<!\w)"+re.escape(old)+r"(?!\w)",lambda _:new,obj[field],flags=re.IGNORECASE)
    obj.update(assigned)
    if str(obj.get("alias","")).strip().casefold() in {"none","unknown","null","n/a","no alias","-"}:obj["alias"]=""
    return Biography.model_validate(obj).model_dump()
def weighted(r,items):
    weights=[max(0,float(x["weight"])) for x in items]
    if sum(weights)<=0:raise ValueError("No positive appearance weights")
    return r.choices([x["value"] for x in items],weights)[0]
class _TokenTypes:
    def __iter__(self):
        from .progression import TOKENS
        return iter([*TOKENS,"male","female","class","custom"])
    def __contains__(self,v):return v in tuple(self)
TOKEN_TYPES=_TokenTypes()
def compatible_class(faction,archetype,subtype=None,state=None):
    from .compatibility import candidates
    if state is not None:
        from .compatibility import state_class_allowed
        return state_class_allowed(state,archetype)
    p=read("species",{}).get(faction,{})
    return archetype in candidates(faction,subtype) if subtype or not p.get("subtypes") else any(archetype in candidates(faction,x["id"]) for x in p["subtypes"])

def _legacy_ability_access(b):
    rules=read("combat_rules",{})
    from .compatibility import legacy_ids
    current=legacy_ids(b,"abilities")
    if not rules.get("grandfather_existing_abilities"):return current
    known=b.get("abilities",{})
    # Pre-Worldbound characters are left byte-for-byte unchanged on migration.
    # Only IDs that were already learned are grandfathered, never future learns.
    if not b.get("ability_access_version"):return set(known)|current
    archived=b.get("legacy_ability_access",[])
    return (set(archived).intersection(known) if isinstance(archived,list) else set())|current

def freeze_ability_access(b):
    from .compatibility import freeze
    freeze(b)
    rules=read("combat_rules",{})
    if rules.get("grandfather_existing_abilities") and not b.get("ability_access_version"):
        b["legacy_ability_access"]=sorted(_legacy_ability_access(b))
        b["ability_access_version"]=rules.get("ability_access_version",1)

def ability_compatible(b,ability,always_class=False,allow_legacy=False,resolved_faction=None,compatibility_config=None):
    from .patrons import permits
    from .anatomy import ability_allowed
    if not ability_allowed(b,ability) or not permits(b,ability):return False
    if allow_legacy and ability.get("id") in _legacy_ability_access(b):return True
    from .compatibility import allowed
    if not allowed(b,"ability",ability.get("id"),cfg=compatibility_config,faction=resolved_faction):return False
    if ability.get("classes") and b.get("archetype") not in ability["classes"]:return False
    if ability.get("factions"):
        from .faction_rules import faction_for
        if (resolved_faction if resolved_faction is not None else faction_for(b)) not in ability["factions"]:return False
    for field,state_key in (("species","species"),("subtypes","subtype"),("origins","origin")):
        if ability.get(field) and b.get(state_key) not in ability[field]:return False
    if not ability.get("groups"):return True
    from .groupings import matches_group_requirements
    return matches_group_requirements(b,ability["groups"])

def ability_available(b,ability,allow_legacy=False):
    return ability["rank"]<=b["rank"] and ability["level"]<=b["level"] and ability_compatible(b,ability,allow_legacy=allow_legacy)

def _species_foundation(base,overrides,defs):
    """Declarative faction, subtype, form, appearance and resistance profile.
    A separate RNG preserves the original game's seeded demographic behavior."""
    seed=base["seed"];rng=random.Random(seed ^ 0x7E11F)
    from .compatibility import candidates
    faction=overrides.get("faction_id") or faction_id_for_seed(seed)
    explicit_class=bool(overrides.get("archetype"))
    explicit_faction=bool(overrides.get("faction_id"))
    subtype_id=overrides.get("subtype")
    data={"classes":read("classes"),"species":defs,"compatibility":read("compatibility",{}),"groupings":read("groupings",[]),"anatomy":read("anatomy",{})}
    def entries(fid):
        if fid not in defs:return []
        if overrides.get("_gender_token") and set(defs[fid].get("gender_weights",{}))=={"unspecified"}:return []
        out=[]
        for t in defs[fid]["subtypes"]:
            if subtype_id and subtype_id!=t["id"]:continue
            cs=candidates(fid,t["id"],data=data,groups=overrides.get("groups"),only_class=base["archetype"] if explicit_class else None)
            if cs and t["weight"]>0:out.append((t,cs))
        return out
    if faction not in defs:raise ValueError("Invalid faction")
    options=entries(faction)
    if not options and not explicit_faction:
        alternatives=[(f,entries(f)) for f in defs];alternatives=[(f,o) for f,o in alternatives if o]
        if alternatives:faction,options=rng.choice(alternatives)
    if not options:raise ValueError("Class or subtype is not compatible with the selected faction")
    profile=defs[faction]
    subtype,weights=rng.choices(options,weights=[t["weight"] for t,_ in options])[0]
    if not explicit_class:
        if data["compatibility"].get("rules") or base["archetype"] not in weights:
            base["archetype"]=rng.choices(list(weights),weights=list(weights.values()))[0]
    form=overrides.get("form") or weighted(rng,subtype["forms"])
    if form not in {x["value"] for x in subtype["forms"]}:raise ValueError("Form does not belong to selected subtype")
    gender_weights=subtype.get("gender_weights",profile.get("gender_weights"))
    if gender_weights and set(gender_weights)=={"unspecified"}:
        base["gender"]="unspecified"
    elif gender_weights and not overrides.get("gender") and not overrides.get("_gender_token"):
        base["gender"]=rng.choices(list(gender_weights),weights=list(gender_weights.values()))[0]
    base.update(faction_id=faction,species=profile["species"],subtype=subtype["id"],subtype_name=subtype["name"],form=form,
                actual_age=rng.randint(base["age"],max(base["age"],int(profile.get("actual_age_max",100)))) if profile.get("actual_age_max",100)>100 else base["age"],
                supernatural_traits=subtype["traits"],name_pool=subtype.get("name_pool",profile.get("name_pool","human")))
    choices={**profile.get("appearance",{}),**subtype.get("appearance",{}),**profile.get("form_overrides",{}).get(form,{}),**subtype.get("form_overrides",{}).get(form,{})}
    for key,items in choices.items():
        base[key]=weighted(rng,items)
    # Freeform ordinary appearance remains editable; supernatural parts obey
    # their selected faction/form definitions, and may not accidentally appear
    # on unrelated characters.
    restricted={"occult_marks","horns","wings","fangs","spectral_presence"}
    for key in choices.keys()|restricted:
        if key in overrides and overrides[key] not in ("",None):
            value=str(overrides[key])
            if key in restricted:
                allowed={x["value"] for x in choices.get(key,[{"value":"none"}])}
                if value not in allowed:raise ValueError("Trait incompatible with faction/form: "+key)
            base[key]=value[:150]
    base["supernatural_traits"]=subtype["traits"]+" "+str(base.get("supernatural_traits","")) if base.get("supernatural_traits")!=subtype["traits"] else subtype["traits"]
    # New individuals inherit only compatible random traits. Keep appearance
    # fields as strings for existing forms/editors, rather than deleting them.
    visual_layers=[profile.get("visual",{}),subtype.get("visual",{}),profile.get("form_visuals",{}).get(form,{}),subtype.get("form_visuals",{}).get(form,{})]
    if any(visual_layers):
        from .portrait_visual import HUMAN_TRAITS
        omit=set().union(*(v.get("omit_traits",[]) for v in visual_layers))
        resolved={k:val for v in visual_layers for k,val in v.items() if k in ("nonhumanoid","genderless")}
        if resolved.get("nonhumanoid") or _is_nonbiological(profile,subtype):omit.update(HUMAN_TRAITS-set(choices))
        omit.update(profile.get("omit_portrait_traits",[]));omit.update(subtype.get("omit_portrait_traits",[]))
        if base["gender"]=="female" and "facial_hair" not in overrides and "facial_hair" not in choices:base["facial_hair"]="clean shaven"
        appearance_keys=read("appearance")
        for k in omit:
            if k in base and k in appearance_keys:base[k]="none"
    elif base["gender"]=="female" and "facial_hair" not in overrides:base["facial_hair"]="clean shaven"
    # Preserve individualized variation on top of modest faction affinities,
    # and keep all resistances within existing edit/import limits.
    base["status_resistances"]=dict(profile.get("status_resistances",{}))
    offset={**profile.get("resistances",{})}
    for typ,v in subtype.get("resistances",{}).items():offset[typ]=offset.get(typ,0)+v
    return offset

def foundation(seed,token=None,overrides=None,*,rolled_rank=None,rarity_policy=None):
    r=random.Random(seed);rar=ranks();cl=classes();overrides=dict(overrides or {})
    # Omitted token plus an authored rank is the historical internal fixture/
    # custom helper. An explicitly named genuine token must never be able to
    # override its own rarity, even when called directly outside HTTP.
    if token is None:token="custom" if overrides.get("rank") not in (None,"") else "standard"
    if isinstance(overrides.get("groups"),dict) and overrides["groups"].get("faction"):
        overrides["faction_id"]=overrides["groups"]["faction"]
    if token not in TOKEN_TYPES:raise ValueError("Unknown token")
    from .progression import TOKENS
    ranked_token=token in TOKENS
    if ranked_token:
        if overrides.get("rank") not in (None,""):raise ValueError("Rank token rarity cannot be overridden; use a Custom Sandbox recruit")
        from .recruitment import policy,seeded_rank
        policies=policy() if rarity_policy is None else rarity_policy
        rule=policies[token]
        # Retain exactly one legacy draw from the demographic RNG. Actual
        # token rarity uses a dedicated integer-ticket stream.
        r.random()
        rank=seeded_rank(seed,token,policies) if rolled_rank is None else rolled_rank
        if not rule.allowed(rank):raise ValueError("Token recruitment rank is outside the configured probability range")
    else:
        if rolled_rank is not None:raise ValueError("A ranked token is required")
        # Custom / gender / class Sandbox tools and authored enemy generation
        # retain their original unconditioned rarity weights.
        pool=list(rar.values())
        rank=r.choices([x["rank"] for x in pool],[max(0,x["weight"]) for x in pool])[0]
    # Random demographics only; explicit token and custom overrides retain priority.
    from .character_rules import DEFAULT_GENDER
    genders=read("character_rules",{}).get("gender_weights",DEFAULT_GENDER)
    sex=r.choices(list(genders),weights=list(genders.values()))[0]
    sex={"male":"male","female":"female"}.get(token,sex)
    archetype=r.choice(list(cl))
    base={"seed":seed,"rank":rank,"original_rank":rank,"gender":sex,"age":r.randint(21,67),"height":r.randint(150,202),"archetype":archetype,"level":1,"xp":0}
    for key,items in read("appearance").items():base[key]=weighted(r,items)
    # Overrides are controlled and never alter class selection based on demographic traits.
    allowed={"gender","age","height","archetype","rank",*read("appearance").keys()}
    for key,val in overrides.items():
        if key in allowed and val is not None and val!="":base[key]=val
    if base["archetype"] not in cl or int(base["rank"]) not in rar:raise ValueError("Invalid rank or class")
    base["rank"]=int(base["rank"]);base["original_rank"]=base["rank"];base["age"]=int(base["age"]);base["height"]=int(base["height"])
    if not 18<=base["age"]<=100 or not 120<=base["height"]<=230:raise ValueError("Adult age 18–100 and height 120–230 cm required")
    species=read("species",{});offset=_species_foundation(base,{**overrides,"_gender_token":token in ("male","female")},species) if species else {}
    if not species:
        from .compatibility import candidates
        cfg=read("factions",{});fid=overrides.get("faction_id") or faction_id_for_seed(seed)
        if fid not in cfg.get("factions",{}):raise ValueError("Invalid faction")
        if overrides.get("faction_id") and cfg.get("assignment")!="explicit" and fid!=faction_id_for_seed(seed):raise ValueError("Faction follows the seed")
        crdata={"classes":list(cl.values()),"species":{},"compatibility":read("compatibility",{}),"groupings":read("groupings",[])}
        rr=random.Random(seed ^ 0x7E11F)
        weights=candidates(fid,data=crdata,groups=overrides.get("groups"))
        if overrides.get("archetype") and base["archetype"] not in weights:
            if overrides.get("faction_id") or cfg.get("assignment")!="explicit":raise ValueError("Class is not compatible with selected faction")
            possible=[f for f in cfg["factions"] if base["archetype"] in candidates(f,data=crdata,groups=overrides.get("groups"))]
            if not possible:raise ValueError("No compatible faction for class")
            fid=rr.choice(possible);weights=candidates(fid,data=crdata,groups=overrides.get("groups"))
        if not weights:raise ValueError("No compatible class")
        if not overrides.get("archetype") and (crdata["compatibility"].get("rules") or base["archetype"] not in weights):base["archetype"]=rr.choices(list(weights),weights=list(weights.values()))[0]
        if cfg.get("assignment")=="explicit":base["faction_id"]=fid
    if base.get("hairstyle")=="bald":base["hair_length"]="shaved"
    if not species and base["gender"]=="female" and "facial_hair" not in overrides:base["facial_hair"]="clean shaven"
    base.setdefault("faction_id",faction_id_for_seed(seed))
    from .groupings import assign_groups
    from .compatibility import state_class_allowed,VERSION,group_choice
    base["compatibility_version"]=VERSION
    group_overrides=group_choice(base,overrides)
    if group_overrides:overrides={**overrides,"groups":{**overrides.get("groups",{}),**group_overrides}}
    assign_groups(base,overrides)
    from .age_distribution import assign as assign_age
    age_assigned=assign_age(base,overrides)
    # Authored dossier routines preserve the age chosen after class/species.
    dossier_overrides={**overrides,"age":base["age"]} if age_assigned else overrides
    from .broadcast_identity import assign as assign_broadcast_identity
    assign_broadcast_identity(base,dossier_overrides)
    from .carnival_identity import assign as assign_carnival_identity
    assign_carnival_identity(base,dossier_overrides)
    from .neon_identity import assign as assign_neon_identity
    assign_neon_identity(base,dossier_overrides)
    from .compatibility import _peek as peek_definition
    if peek_definition("names",{}).get("sexless"):base["gender"]="unspecified"
    from .anatomy import assign as assign_anatomy
    assign_anatomy(base)
    if not state_class_allowed(base):raise ValueError("Invalid class and grouping combination")
    base["compatibility_version"]=VERSION
    rr=random.Random(seed ^ 0xD73D);pref=cl[base["archetype"]]["preferred"]
    base["aptitude"]={a:rr.randint(1,8)+(4 if a in pref else 0) for a in ATTRS}
    base["growth"]={a:round(rr.uniform(.65,1.35)+(0.18 if a in pref else 0),3) for a in ATTRS}
    if species:
        ancestry=species.get(base.get("faction_id"),{})
        subtype=next((x for x in ancestry.get("subtypes",[]) if x.get("id")==base.get("subtype")),{})
        for a in ATTRS:
            apt=sum(x.get("attribute_bonus",{}).get(a,0) for x in (ancestry,subtype))
            growth=sum(x.get("growth_bonus",{}).get(a,0) for x in (ancestry,subtype))
            base["aptitude"][a]=max(1,base["aptitude"][a]+max(-4,min(4,apt)))
            base["growth"][a]=round(base["growth"][a]+max(-.15,min(.15,growth)),3)
    # Power origins/affiliation modifiers are snapshotted for new individuals,
    # never retroactively applied to legacy saves. Total optional modifiers are capped.
    from .groupings import selected_members
    grouped=selected_members(base)
    for a in ATTRS:
        apt=max(-2,min(2,sum(x.get("attribute_bonus",{}).get(a,0) for x in grouped)))
        growth=max(-.06,min(.06,sum(x.get("growth_bonus",{}).get(a,0) for x in grouped)))
        if apt:base["aptitude"][a]=max(1,min(30,base["aptitude"][a]+apt))
        if growth:base["growth"][a]=round(max(.1,min(3,base["growth"][a]+growth)),3)
    for d in DAMAGE:
        extra=max(-.25,min(.25,sum(x.get("resistances",{}).get(d,0) for x in grouped)))
        if extra:offset[d]=offset.get(d,0)+extra
    base["resistances"]={d:round(max(-.5,min(.65,rr.uniform(-.17,.23)+offset.get(d,0))),3) for d in DAMAGE}
    base["training"]={a:0 for a in ATTRS};base["equipment"]={};base["abilities"]={};base["loadout"]=[];base["passives"]=[]
    base["history"]=[];base["combat"]={"battles":0,"wins":0,"damage":0,"healing":0,"kills":0,"crits":0,"uses":{}}
    from .patrons import assign as assign_patron
    assign_patron(base,overrides)
    base["locked"]=False;base["faction"]="";base.setdefault("faction_id",faction_id_for_seed(seed))
    from .individualization import assign as assign_individualization
    assign_individualization(base)
    from .identity_rules import assign as assign_identity
    assign_identity(base)
    from .narrative_identity import assign as assign_narrative
    assign_narrative(base)
    from .agent_identity import assign as assign_agent
    assign_agent(base)
    from .career_identity import assign as assign_career
    assign_career(base)
    from .intellectual_identity import assign as assign_intellectual
    assign_intellectual(base)
    from .personal_background import assign as assign_background
    assign_background(base)
    from .expedition_identity import assign as assign_expedition
    assign_expedition(base)
    if ranked_token and (base["rank"]!=rank or base["original_rank"]!=rank):
        raise ValueError("A character foundation modifier attempted to alter the resolved token rarity")
    return base
def _group_context(b):
    from .groupings import group_fields,definitions
    fields=group_fields(b);dims=definitions()
    return {**fields,"group_name":fields["group_labels"].get("faction",""),"group_label":dims[0]["name"],
            "group_dimensions":{d["id"]:d["name"] for d in dims}}

def _portrait_profile(b):
    from .faction_rules import faction_for
    profile=read("species",{}).get(b.get("faction_id") or faction_for(b),{})
    subtype=next((x for x in profile.get("subtypes",[]) if x.get("id")==b.get("subtype")),{})
    return profile,subtype

def _is_nonbiological(profile,subtype=None):
    subtype=subtype or {}
    return bool(subtype.get("nonbiological",profile.get("nonbiological",False)) or subtype.get("biological",profile.get("biological",True)) is False)

def _omit_human_traits(profile,subtype=None):
    subtype=subtype or {}
    if not _is_nonbiological(profile,subtype):return set()
    default=("skin","hair_color","hair_texture","hairstyle","hair_length","facial_hair","freckles","piercing")
    return set(subtype.get("omit_portrait_traits",profile.get("omit_portrait_traits",default)))

def _fiction_facts(b,include_traits=True):
    from .micro_subject import enabled as micro_enabled,facts as micro_facts
    if micro_enabled():return micro_facts(b,include_traits)
    from .animal_subject import enabled as animal_enabled,facts as animal_facts
    if animal_enabled():return animal_facts(b,include_traits)
    # All authored appearance, affiliation and individual facts, never numerical RPG stats.
    keys=("gender","age","height","origin","archetype","personality","species","faction_id","subtype","subtype_name","form",
          "supernatural_traits","moral_alignment","motivation","actual_age","occult_marks","horns","wings","fangs","spectral_presence",
          "headwear","armor_style","ornament","cultural_symbol","facial_expression","training_background","name_pool",
          "faith","magic_affinity","scales","ears","body_material","elemental_aura","background")
    keys+=tuple(read("appearance").keys())
    clean={k:b[k] for k in keys if k in b}
    from .prompts import definitions as prompt_definitions
    if prompt_definitions().get("identity_context") and clean.get("species")=="human" and "supernatural_traits" in clean:
        clean["background_traits"]=clean.pop("supernatural_traits")
    profile,subtype=_portrait_profile(b)
    if _is_nonbiological(profile,subtype):
        for key in _omit_human_traits(profile,subtype):clean.pop(key,None)
        clean["nonbiological"]=True;clean["identity_presentation"]=clean.pop("gender",None)
        clean["apparent_age"]=clean.pop("age",None)
    from .portrait_visual import visual_details
    visual=visual_details(b)
    if visual["layers"]:
        r=visual["resolved"]
        for k in r["omit_traits"]:clean.pop(k,None)
        for k,value in visual["traits"].items():
            if k in clean:clean[k]=value
        if r.get("genderless") and not _is_nonbiological(profile,subtype):
            clean["identity_presentation"]=clean.pop("gender",None);clean["sex_anatomy"]="species-specific; no human sex anatomy"
        clean["visible_anatomy"]=r["anatomy"]+r["details"]
    clean.update(_group_context(b));clean["class_name"]=classes().get(b.get("archetype"),{}).get("name",b.get("archetype",""))
    from .patrons import patron
    patron_def=patron(b)
    if patron_def:clean["patron"]={"name":patron_def["name"],"description":patron_def["description"]}
    from .frontier_systems import enabled as frontier_facts,binding_def
    if frontier_facts():
        pact=binding_def(b)
        if pact:clean["supernatural_binding"]={k:pact[k] for k in ("name","description","visual") if k in pact}
        if isinstance(b.get("rival_manifestation"),str):clean["rival_manifestation"]=b["rival_manifestation"][:800]
    if b.get("assigned_name"):clean.update(b["assigned_name"])
    assigned_alias=choose_alias(b)
    if assigned_alias is not None:clean["assigned_alias"]=assigned_alias
    from .individualization import biography_traits
    immutable_traits=biography_traits(b) if include_traits else []
    if immutable_traits:
        clean["character_traits"]=immutable_traits
        clean["character_traits_rule"]="These are immutable authored characteristics. You may describe them naturally in the biography, but never invent, assign, remove or change any personality traits or game effects."
    from .compatibility import _peek
    names=_peek("names",{})
    if names.get("pool_policy")=="strict":
        pool=names.get("pools",{}).get(b.get("name_pool"))
        if not pool:raise ValueError("Missing strict cultural name pool")
        clean["naming_convention"]=pool.get("naming_convention","Retain the assigned composed name.")
        clean["allowed_aliases"]=([assigned_alias] if assigned_alias else []) if assigned_alias is not None else pool.get("alias",[])[:32]
    from .identity_rules import bio_facts
    clean.update(bio_facts(b))
    from .narrative_identity import bio_facts as narrative_facts,local_facts as narrative_labels,canonical_origin
    clean.update(narrative_facts(b))
    if canonical_origin(b):clean["origin"]=narrative_labels(b).get("origin",clean.get("origin"))
    from .agent_identity import bio_facts as agent_bio
    clean.update(agent_bio(b))
    from .career_identity import bio_facts as career_bio
    clean.update(career_bio(b))
    from .intellectual_identity import bio_facts as intellectual_bio
    intel=intellectual_bio(b)
    if intel:clean.update(intel);clean["origin"]=intel["intellectual_dossier"]["origin"]
    from .personal_background import bio_facts as personal_bio
    personal=personal_bio(b)
    if personal:clean.update(personal);clean["origin"]=personal["personal_dossier"]["origin"]
    from .expedition_identity import bio_facts as expedition_bio
    expedition=expedition_bio(b)
    if expedition:clean.update(expedition);clean["origin"]=expedition["expedition_dossier"]["origin"]
    from .broadcast_identity import bio_facts as broadcast_bio
    broadcast=broadcast_bio(b)
    if broadcast:
        clean.update(broadcast)
        clean.pop("actual_age",None) # Legacy numeric field is not time in the signal.
        if broadcast["broadcast_dossier"].get("visible_age") is None:
            for k in ("age","apparent_age","height"):clean.pop(k,None)
    from .carnival_identity import bio_facts as carnival_bio
    carnival=carnival_bio(b)
    if carnival:
        clean.update(carnival)
        clean.pop("actual_age",None) # Authoritative chronology belongs to the stage dossier.
        if carnival["carnival_dossier"].get("visible_age") is None:
            for k in ("age","apparent_age","height"):clean.pop(k,None)
    from .neon_identity import bio_facts as neon_bio
    neon=neon_bio(b)
    if neon:
        clean.update(neon)
        clean["origin"]=neon["neon_dossier"]["home_district"]
        if neon["neon_dossier"].get("installed_visible_modifications"):
            clean["visible_anatomy"]=[v.replace("absolutely no visible cybernetic parts or electronic markings","preserve original natural features outside the explicitly installed visible components").replace("no mechanical implants","no additional mechanical implants beyond those installed").replace("no visible implants","no additional visible implants beyond those installed") for v in clean.get("visible_anatomy",[])] + neon["neon_dossier"]["installed_visible_modifications"]
        clean.pop("actual_age",None)
        if neon["neon_dossier"].get("visible_age") is None:
            for k in ("age","apparent_age","height"):clean.pop(k,None)
    return clean

def _supernatural_prompt(b):
    # Historic template key remains for backward compatibility. Group context can
    # describe cultures, species or independent dimensions; a human world is not supernatural.
    from .prompts import definitions,substitute
    group=_group_context(b)
    custom=definitions().get("identity_context")
    labels={"supernatural_traits":"background"} if custom and b.get("species")=="human" else {}
    traits="; ".join(labels.get(k,k.replace("_"," "))+": "+str(b[k]) for k in
                    ("species","subtype","form","supernatural_traits","occult_marks","horns","wings","fangs","spectral_presence")
                    if b.get(k) not in (None,"","none"))
    other="; ".join(group["group_dimensions"].get(k,k)+": "+v for k,v in group["group_labels"].items() if k!="faction")
    profile,subtype=_portrait_profile(b);clazz=classes().get(b.get("archetype"),{})
    hints=[x.get("portrait_hint","") for x in (profile,subtype,clazz) if x.get("portrait_hint")]
    if other:traits="; ".join(x for x in (traits,other) if x)
    from .patrons import patron
    patron_def=patron(b)
    if patron_def:hints.append("Subtle iconography of the patron "+patron_def["name"])
    from .career_identity import visual_hint
    career_hint=visual_hint(b)
    if career_hint:hints.append(career_hint)
    from .intellectual_identity import visual_hint as intellectual_hint
    hint=intellectual_hint(b)
    if hint:hints.append(hint)
    from .personal_background import visual_hint as personal_visual
    personal_hint=personal_visual(b)
    if personal_hint:hints.append(personal_hint)
    from .expedition_identity import visual_hint as expedition_visual
    expedition_hint=expedition_visual(b)
    if expedition_hint:hints.append(expedition_hint)
    if hints:traits="; ".join([traits,*hints])
    if custom:return substitute(custom,group_name=group["group_name"],group_label=group["group_label"],origin=b.get("origin",""),traits=traits)
    if not b.get("species") and not other and read("factions",{}).get("assignment")!="explicit":return ""
    return f"{group['group_label']}: {group['group_name']}."+(" Identity: "+traits+"." if traits else "")

def legacy_image_prompt(b,legacy=True):
    from .micro_subject import enabled as micro_enabled,render as render_micro
    if micro_enabled():return render_micro(b)['content']
    from .animal_subject import enabled as animal_enabled,render as render_animal
    if animal_enabled():return render_animal(b)["content"]
    from .prompts import substitute,definitions
    p=definitions();profile,subtype=_portrait_profile(b)
    portrait_traits=(p.get("legacy_portrait_traits") if legacy else None) or p.get("portrait_traits") or ("body_build","skin","face","eye_shape","eye_color","hair_color","hair_texture","hairstyle","facial_hair","freckles","scar","tattoo","piercing","clothes","accessory")
    omit=_omit_human_traits(profile,subtype)
    traits=", ".join(str(b[k]) for k in portrait_traits if k not in omit and b.get(k) not in (None,"none",""))
    gender=b.get("gender","person");age=b.get("age",30)
    subject=("a fictional adult-presenting nonbiological humanoid, without human age or sex anatomy" if _is_nonbiological(profile,subtype)
             else f"a fictional adult {gender} with apparent age {age}")
    template=p.get("legacy_character_portrait",p["character_portrait"]) if legacy else p["character_portrait"]
    return substitute(template,gender=gender,age=age,traits=traits,subject=subject,
                  archetype=classes().get(b.get("archetype"),{}).get("name",b.get("archetype","specialist")),supernatural=_supernatural_prompt(b))

def image_prompt_data(b):
    from .portrait_visual import render_visual
    info=render_visual(b,legacy_image_prompt)
    from .age_distribution import metadata
    age=metadata(b)
    info.setdefault("age",age)
    for key in ("visible_age","actual_age","age_model","age_stage"):info.setdefault(key,age[key])
    if isinstance(info.get("subject"),dict):info["subject"]={**info["subject"],**age}
    info.setdefault("template_id","character_portrait")
    info.setdefault("prompt_version","1.20")
    return info

def image_prompt(b):
    return image_prompt_data(b)["content"]

def narrative_biography_facts(b,include_traits=True):
    from .narrative_text import bio_context
    return bio_context(b,_fiction_facts(b,include_traits=include_traits))

def biography_prompt(b,language="en",include_traits=True):
    from .prompts import render
    from .narrative_text import language_token
    return render("biography_user",language=language_token(language),facts=json.dumps(narrative_biography_facts(b,include_traits=include_traits),ensure_ascii=False,separators=(',',':')))

def biography_system_prompt():
    from .prompts import render
    return render("biography_system")

def local_bio(base,language="en"):
    from .micro_subject import enabled as micro_enabled,local_identity as micro_identity
    if micro_enabled():return Biography.model_validate(micro_identity(base,language)).model_dump()
    from .animal_subject import enabled as animal_enabled,local_identity
    if animal_enabled():return Biography.model_validate(local_identity(base,language)).model_dump()
    from .prompts import definitions,substitute
    from .compatibility import _peek
    r=random.Random(base["seed"]^0x925A);n=_peek("names",{});pair=base.get("assigned_name") or choose_name(base);f,l=pair["first_name"],pair["last_name"]
    # Local enemy simulations need only the stable primary affiliation, not the
    # full display grouping catalog or any LLM generation context.
    from .faction_rules import faction_for
    faction_config=read("factions")
    fid=faction_for(base,faction_config)
    group_name=faction_config["factions"].get(fid,{}).get("name","the city")
    facts={**base,"name":name_text(pair),"species":base.get("species","human"),"faction":group_name,"subtype":base.get("subtype","wanderer"),"motivation":base.get("motivation","Protect the people they trust.")}
    from .narrative_identity import local_facts
    facts.update(local_facts(base))
    from .career_identity import view as career_view
    career=career_view(base,False)
    if career:facts.update({k:v for k,v in career.items() if k not in ("employee_number","initialized","career_stage") and v is not None})
    from .intellectual_identity import local_facts as intellectual_facts
    facts.update(intellectual_facts(base))
    from .personal_background import local_facts as personal_facts
    facts.update(personal_facts(base))
    from .expedition_identity import local_facts as expedition_facts
    facts.update(expedition_facts(base))
    from .broadcast_identity import local_facts as broadcast_facts
    broadcast=broadcast_facts(base)
    if broadcast:
        facts.update(broadcast)
        facts["archetype"]=classes()[base["archetype"]]["name"]
    from .carnival_identity import local_facts as carnival_facts
    carnival=carnival_facts(base)
    if carnival:
        facts.update(carnival)
        facts["archetype"]=classes()[base["archetype"]]["name"]
    from .neon_identity import local_facts as neon_facts
    neon=neon_facts(base)
    if neon:
        facts.update(neon)
        facts["archetype"]=classes()[base["archetype"]]["name"]
    d={k:substitute(v,**facts) for k,v in definitions()["local_bio"].items()}
    aliases=n.get("alias",[])
    if n.get("pool_policy")=="strict":
        pool=n.get("pools",{}).get(base.get("name_pool"))
        if not pool:raise ValueError("Missing strict cultural name pool")
        aliases=pool.get("alias",[])
    assigned_alias=choose_alias(base)
    alias=assigned_alias if assigned_alias is not None else (r.choice(aliases) if aliases else "")
    return Biography(first_name=f,last_name=l,alias=alias,description=d["description"],personality=str(base["personality"]).capitalize(),
                     biography=d["biography"],motivation=d["motivation"],quote=d["quote"],specialization_tags=classes()[base["archetype"]]["tags"]).model_dump()

def restrict_generated_alias(base,identity):
    """Never allow a strict-cultural pool's LLM alias to leak unrelated names."""
    assigned_alias=choose_alias(base)
    if assigned_alias is not None:
        identity={**identity};old=identity.get("alias","")
        if isinstance(old,str) and old.strip() and old!=assigned_alias:
            for field in ("description","biography","motivation","personality","quote"):
                if isinstance(identity.get(field),str):
                    identity[field]=re.sub(r"(?<!\w)"+re.escape(old)+r"(?!\w)",lambda _:assigned_alias or ("the character" if read("identity_rules",{}).get("enabled") else "the sailor"),identity[field],flags=re.IGNORECASE)
        identity["alias"]=assigned_alias
        return identity
    from .compatibility import _peek
    names=_peek("names",{})
    if names.get("pool_policy")=="strict":
        pool=names.get("pools",{}).get(base.get("name_pool")) or {}
        if identity.get("alias") not in pool.get("alias",[]):identity={**identity,"alias":""}
    return identity

def primary(b,level=None,rank=None):
    level=level or b["level"];rank=rank or b["rank"];p=settings()
    from .talents import primary_bonuses
    bonuses=primary_bonuses(b,level,rank)
    from .individualization import aggregate_effects,growth_multipliers
    individual=aggregate_effects(b);pot=growth_multipliers(b)
    from .career_identity import primary_bonuses as career_bonuses
    career=career_bonuses(b)
    return {a:round((p["attribute_base"]+b["aptitude"][a]+rank*p["rank_bonus"]+(level-1)*p["growth_scale"]*b["growth"][a]*pot.get(a,1)+b.get("training",{}).get(a,0))*(1+bonuses.get(a,0))*(1+individual.get("attribute:"+a,0))*(1+career.get(a,0)),2) for a in ATTRS}
def stats(b,level=None,rank=None):
    p=primary(b,level,rank);rank=rank or b["rank"];level=level or b["level"]
    legacy_p={k:p.get(k,0) for k in ("vitality","endurance","strength","dexterity","intelligence","perception","agility","willpower")}
    actual=p;p=legacy_p
    s={"hp":round(90+10*p["vitality"]+4*p["endurance"]+4*level),"attack":round(9+1.5*max(p["strength"],p["dexterity"],p["intelligence"])+.45*p["perception"]),"defense":round(6+1.2*p["vitality"]+.55*p["endurance"]),"initiative":round(12+p["agility"]+.45*p["perception"]),"accuracy":round(min(.98,.77+.002*p["dexterity"]+.001*p["perception"]),3),"evasion":round(min(.30,.025+.0016*p["agility"]),3),"crit":round(min(.55,.05+.002*p["perception"]),3),"crit_damage":round(1.45+min(.50,p["dexterity"]*.004),3),"status_accuracy":round(min(.95,.65+p["intelligence"]*.003),3),"status_resistance":round(min(.65,.04+p["willpower"]*.004),3),"resistance":round(min(.4,p["endurance"]*.0015),3)}
    from .character_rules import derive
    p=actual
    derived=derive(p,level,rank,read("character_rules",{}))
    if derived is not None:s=derived
    # Talents modify the recruit base; gear then contributes its flat/set bonuses.
    utility_power=apply_talents(s,b,level,rank)
    from .mastery import apply_mastery
    apply_mastery(s,b)
    from .gear_rules import eligible_equipment,effective_bonuses
    eligible=eligible_equipment({**b,"rank":rank,"level":level})
    for item in eligible.values():
        for k,v in effective_bonuses(item,state=b).items():
            if k in s or k.startswith(("resource_max:","resource_start:","resource_regen:")):s[k]=s.get(k,0)+v
    for bonus in active_set_bonuses(eligible):
        for k,v in bonus["bonuses"].items():
            if k in s:s[k]+=v
    from .patrons import apply as apply_patron
    apply_patron(s,b)
    from .individualization import apply_stats as apply_traits
    apply_traits(s,b)
    from .anatomy import adjust_stats as anatomy_stats
    anatomy_stats(s,b)
    from .development import apply_stats as apply_development
    apply_development(s,b,level,rank)
    from .frontier_systems import apply_stats as apply_binding
    apply_binding(s,b,level,rank)
    s["power"]=round(s["hp"]/8+s["attack"]*2+s["defense"]*1.5+s["initiative"]+100*s["crit"]+utility_power)
    s["primary"]=p;return s
def slots(b):
    rank=b["rank"];level=b["level"]
    cfg=read("character_rules",{})
    legacy=(min(4,1+(rank>=2)+(rank>=4 or level>=35)+(rank>=6 or level>=75)),min(3,1+(rank>=4)+(rank>=6)))
    return tuple(max((r["slots"] for r in cfg.get(key,[]) if rank>=r.get("rank",1) and level>=r.get("level",1)),default=1) if key in cfg else legacy[i] for i,key in enumerate(("active_slots","passive_slots")))
def learn_abilities(b):
    freeze_ability_access(b)
    all_=abilities();r=random.Random(b["seed"]^0xB931);tags=set(classes().get(b["archetype"],{}).get("tags",[])+b.get("identity",{}).get("specialization_tags",[]));act,pa=slots(b)
    learned=dict(b.get("abilities",{}));active=list(b.get("loadout",[]));passives=list(b.get("passives",[]))
    from .faction_rules import faction_for
    resolved_faction=faction_for(b)
    from .compatibility import config as compatibility_config
    compat=compatibility_config()
    compat={**compat,"rules":[r for r in compat.get("rules",[]) if r["target"]=="ability"]}
    compatible=[x for x in all_.values() if x.get("rank",1)<=b["rank"] and x.get("level",1)<=b["level"] and ability_compatible(b,x,True,resolved_faction=resolved_faction,compatibility_config=compat)]
    for arr,count,passive in ((active,act,False),(passives,pa,True)):
        if read("combat_rules",{}).get("enforce_ability_classes",False) or any(x.get("classes") or x.get("factions") or x.get("species") or x.get("subtypes") or x.get("origins") for x in all_.values()):
            arr[:]=[id for id in arr if id in all_ and ability_available(b,all_[id],allow_legacy=True)]
        while len(arr)<count:
            pool=[x for x in compatible if (x["category"]=="passive")==passive and x["id"] not in arr]
            if not pool:break
            x=r.choices(pool,weights=[max(.01,x.get("weight",1))*(1+3*len(tags.intersection(x.get("tags",[])))) for x in pool])[0]
            arr.append(x["id"]);learned[x["id"]]=learned.get(x["id"],1)
    b["abilities"]=learned;b["loadout"]=active;b["passives"]=passives
    from .patrons import unlock
    unlock(b)
def finalize(base,identity):
    b=copy.deepcopy(base);b["identity"]=Biography.model_validate(identity).model_dump()
    from .names import validate_identity_name
    validate_identity_name(b,b["identity"])
    from .identity_rules import enabled as identity_enabled
    if identity_enabled():b["identity"]=restrict_generated_alias(b,b["identity"])
    learn_abilities(b);return b
def xp_needed(level):p=settings();return int(p["xp_base"]+level*p["xp_per_level"])
def add_xp(b,xp):
    from .individualization import xp_amount
    gained=xp_amount(b,xp);b["xp"]+=gained;old=b["level"];cap=ranks()[b["rank"]]["max_level"]
    while b["level"]<cap and b["xp"]>=xp_needed(b["level"]):
        b["xp"]-=xp_needed(b["level"]);b["level"]+=1
    if b["level"]==cap:b["xp"]=min(b["xp"],xp_needed(cap))
    if old!=b["level"]:
        b["history"].append({"type":"level","from":old,"to":b["level"]})
        from .patrons import milestone
        milestone(b,old);learn_abilities(b)
    return gained
def promote(b):
    if b["rank"]>=max_rank() or b["level"]<ranks()[b["rank"]]["max_level"]:raise ValueError("Max level required; final rank reached")
    old=b["rank"];b["rank"]+=1;b["history"].append({"type":"promotion","from":old,"to":b["rank"],"level":b["level"]});learn_abilities(b)
