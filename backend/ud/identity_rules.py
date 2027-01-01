"""Optional, data-only civilian/hero identities and cosmetic costume definitions.

The original Biography remains the authority for names and the primary alias.
Alignment, origin and organization are independent authored grouping axes, not
new combat flags. Costume identity never feeds statistics or eligibility.
"""
from __future__ import annotations
import copy,hashlib,random,re
from .content import read,classes

VERSION=1
MAX_VARIANTS=64
ALIAS_BLOCKLIST={"superman","batman","wonderwoman","spiderman","ironman","captainamerica","thor","hulk","blackwidow","blackpanther","doctorstrange","greenlantern","flash","aquaman","joker","deadpool","wolverine","magneto","storm","cyclops","daredevil","moonknight","scarletwitch","silver surfer","thanos","loki","invincible","homelander","theflash","thepunisher","captainmarvel","supergirl","catwoman","nightwing","robin","venom","carnage","mysterio","star lord","starlord"}
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,63}$")

def config(data=None):
    cfg=(read("identity_rules",{}) if data is None else data.get("identity_rules",{}))
    return cfg if isinstance(cfg,dict) else {}

def enabled(data=None):return config(data).get("enabled") is True

def _strings(v,name,max_count=500,max_len=160,empty=False):
    if not isinstance(v,list) or not (0 if empty else 1)<=len(v)<=max_count or any(not isinstance(x,str) or not 1<=len(x.strip())<=max_len for x in v):raise ValueError("Invalid identity "+name)
    return v

def _text(v,name,limit=800,empty=False):
    if not isinstance(v,str) or not (0 if empty else 1)<=len(v.strip())<=limit:raise ValueError("Invalid identity "+name)
    return v.strip()

def validate(data):
    if "identity_rules" in data and not isinstance(data["identity_rules"],dict):raise ValueError("Invalid identity configuration")
    cfg=config(data)
    if not cfg:return
    if not isinstance(cfg.get("enabled",False),bool):raise ValueError("Invalid identity enable flag")
    if not enabled(data):return
    if cfg.get("kind","hero") not in ("hero","agent"):raise ValueError("Invalid identity presentation")
    from .groupings import definitions
    groups={d["id"]:{m["id"] for m in d["members"]} for d in definitions(data)}
    for key in ("origin_group","alignment_group","organization_group"):
        if cfg.get(key) not in groups:raise ValueError("Unknown identity grouping: "+key)
    if len({cfg[x] for x in ("origin_group","alignment_group","organization_group")})!=3:raise ValueError("Identity groupings must be independent")
    a=cfg.get("alias",{});c=cfg.get("costume",{});story=cfg.get("narrative",{})
    if not isinstance(a,dict) or not isinstance(c,dict) or not isinstance(story,dict):raise ValueError("Invalid identity rule sections")
    for key in ("prefixes","suffixes"):_strings(a.get(key),key,400,40)
    _strings(a.get("standalone",[]),"standalone aliases",500,80,True)
    for key,known in (("class_keywords",{x["id"] for x in data["classes"]}),("origin_keywords",groups[cfg["origin_group"]]),("alignment_keywords",groups[cfg["alignment_group"]])):
        rows=a.get(key,{})
        if not isinstance(rows,dict) or set(rows)-known:raise ValueError("Unknown alias keyword mapping "+key)
        for vals in rows.values():_strings(vals,key,30,40)
    presets=c.get("presets",[])
    if not isinstance(presets,list) or not 1<=len(presets)<=40:raise ValueError("Invalid costume presets")
    ids=set()
    for p in presets:
        if not isinstance(p,dict) or not isinstance(p.get("id"),str) or not _ID.fullmatch(p["id"]) or p["id"] in ids:raise ValueError("Invalid costume preset ID")
        ids.add(p["id"]);_text(p.get("name"),"costume name",80);_text(p.get("name_de",p["name"]),"costume name",80);_text(p.get("prompt"),"costume prompt",1000)
    if "original" not in ids or "custom" not in ids:raise ValueError("Costume presets require original and custom")
    palettes=c.get("palettes",[])
    if not isinstance(palettes,list) or not 1<=len(palettes)<=100:raise ValueError("Invalid costume palettes")
    for p in palettes:_strings(p,"palette",5,50)
    for key in ("emblems","styles","headwear","outerwear"):_strings(c.get(key),key,100,200)
    for key,known in (("class_hints",{x["id"] for x in data["classes"]}),("origin_hints",groups[cfg["origin_group"]]),("alignment_hints",groups[cfg["alignment_group"]]),("organization_hints",groups[cfg["organization_group"]])):
        rows=c.get(key,{})
        if not isinstance(rows,dict) or set(rows)-known:raise ValueError("Unknown costume hint mapping "+key)
        for v in rows.values():_text(v,key,300)
    for key in ("weaknesses","nemeses","events","alias_reasons"):_strings(story.get(key),key,100,250)
    de=cfg.get("narrative_de",{})
    if not isinstance(de,dict) or len(de)>400 or any(not isinstance(k,str) or not isinstance(v,str) or len(v)>500 for k,v in de.items()):raise ValueError("Invalid identity translations")

def _rng(seed,domain):return random.Random(int.from_bytes(hashlib.sha256(f"worldbound/identity/v1/{seed}/{domain}".encode()).digest()[:8],"big"))

def _alias_key(value):
    from .names import name_key
    return name_key(str(value or ""))

def _normalized_alias(value):return re.sub(r"[^a-z0-9]","",_alias_key(value))

def allowed_alias(value):return isinstance(value,str) and 0<=len(value)<=100 and _normalized_alias(value) not in {_normalized_alias(x) for x in ALIAS_BLOCKLIST}

def _group_ids(state,cfg):
    from .groupings import groups_for
    g=groups_for(state)
    return {key:g.get(cfg.get(key,""),"") for key in ("origin_group","alignment_group","organization_group")}

def choose_alias(state,used=None):
    """Deterministic thematic alias with collision retries across the entire
    finite authored pool. Used is a normalized owner-local reservation set.
    No language model ever chooses or renames this identity.
    """
    cfg=config();a=cfg["alias"];used=used if used is not None else set()
    g=_group_ids(state,cfg);r=_rng(state.get("seed",0),"alias")
    themed=[*a.get("class_keywords",{}).get(state.get("archetype"),[]),*a.get("origin_keywords",{}).get(g["origin_group"],[]),*a.get("alignment_keywords",{}).get(g["alignment_group"],[])]
    themed=list(dict.fromkeys(themed));prefix=list(dict.fromkeys(a["prefixes"]));suffix=list(dict.fromkeys(a["suffixes"]))
    # Most combinations use a class/origin term; the broad fallback guarantees
    # many more unique candidates even in a heavily populated single class.
    def pairs(one,two):
        n=len(one)*len(two)
        if not n:return
        start=r.randrange(n);sep=" " if cfg.get("kind")=="agent" else r.choice((" "," ",""))
        for i in range(n):
            x,y=divmod((start+i)%n,len(two));p,q=one[x],two[y]
            if _alias_key(p)==_alias_key(q):continue
            v=p+sep+q
            if len(v)<=100:yield v
    fallback=a.get("standalone",[])[:];r.shuffle(fallback)
    streams=[pairs(themed,suffix),pairs(prefix,themed),iter(fallback),pairs(prefix,suffix)]
    if r.random()<.30:streams[0],streams[1]=streams[1],streams[0]
    if r.random()<.08:streams[0],streams[2]=streams[2],streams[0]
    for pool in streams:
        for v in pool:
            if allowed_alias(v) and _alias_key(v) and _alias_key(v) not in used:
                used.add(_alias_key(v));return v
    # Retain deterministic variety even for unusually large rosters, without
    # silently duplicating or overwriting another character's alias.
    base=prefix[r.randrange(len(prefix))]+" "+suffix[r.randrange(len(suffix))]
    for i in range(1,100000):
        v=f"{base} {i}"
        if allowed_alias(v) and _alias_key(v) not in used:used.add(_alias_key(v));return v
    raise ValueError("Alias combinations exhausted; expand the module identity pools")

def reserved_aliases(db,owner,exclude_job=None,exclude_character=None):
    from sqlalchemy import select
    from .db import Character,Job
    used={_alias_key(c.state.get("identity",{}).get("alias")) for c in db.scalars(select(Character).where(Character.owner==owner)) if c.id!=exclude_character and c.state.get("identity",{}).get("alias")}
    for j in db.scalars(select(Job).where(Job.owner==owner,Job.status!="complete")):
        p=j.payload
        if j.id==exclude_job or p.get("test") or p.get("target") or p.get("queue_hidden"):continue
        alias=p.get("base",{}).get("assigned_alias")
        if alias:used.add(_alias_key(alias))
    return used

def allocate_alias(db,owner,state,used=None,requested=None,exclude_job=None,exclude_character=None):
    if not enabled():return None
    if used is None:used=reserved_aliases(db,owner,exclude_job,exclude_character)
    if requested is not None:
        requested=" ".join(str(requested).split())
        if not allowed_alias(requested):raise ValueError("Invalid or reserved superhero alias")
        if requested and _alias_key(requested) in used:raise ValueError("Alias already belongs to another character")
        if requested:used.add(_alias_key(requested))
        v=requested
    else:v=choose_alias(state,used)
    state["assigned_alias"]=v
    return v

def unique_import_alias(db,owner,state,used=None):
    """Preserve the imported alias where possible; resolve collisions within
    a destination profile using its authored deterministic pool only."""
    if not enabled() or not state.get("identity"):return
    if used is None:used=reserved_aliases(db,owner)
    alias=state["identity"].get("alias","")
    if alias and allowed_alias(alias) and _alias_key(alias) not in used:
        allocate_alias(db,owner,state,used,alias);return
    if not alias:
        state["assigned_alias"]="";return
    new=allocate_alias(db,owner,state,used)
    from .rpg import restrict_generated_alias
    state["identity"]=restrict_generated_alias(state,state["identity"])
    return new

def _preset(cfg,id):
    return next((p for p in cfg.get("costume",{}).get("presets",[]) if p["id"]==id),None)

def costume_definition(state,preset="original",custom_prompt="",name=None):
    cfg=config();c=cfg.get("costume",{});p=_preset(cfg,preset)
    if not p:raise ValueError("Unknown costume preset")
    custom_prompt=_text(custom_prompt,"costume additions",1600,True)
    if preset=="custom" and not custom_prompt:raise ValueError("Describe your custom costume")
    r=_rng(state.get("seed",0),"costume-design:"+preset)
    base=state.get("base_costume",{})
    palette=base.get("palette") or r.choice(c["palettes"]);emblem=base.get("emblem") or r.choice(c["emblems"])
    groups=_group_ids(state,cfg)
    class_hint=c.get("class_hints",{}).get(state.get("archetype"),"")
    origin_hint=c.get("origin_hints",{}).get(groups["origin_group"],"")
    alignment_hint=c.get("alignment_hints",{}).get(groups["alignment_group"],"")
    organization_hint=c.get("organization_hints",{}).get(groups["organization_group"],"")
    preferred=r.choice(c["styles"]);mask=r.choice(c["headwear"]);outer=r.choice(c["outerwear"])
    if preset=="civilian":mask="unobstructed face, no heroic mask";outer="practical everyday layers";preferred="ordinary modern clothing adapted to the character's anatomy"
    if preset=="custom":preferred="custom outfit as described, without imposing a generic human shape";mask="headwear only if explicitly appropriate";outer="silhouette follows the requested design"
    if cfg.get("kind")=="agent" and preset=="custom":
        preferred="custom period-appropriate civilian clothing";mask="natural adult face visible";outer="1960s or 1970s silhouette"
    personality=state.get("personality","")
    desc=[p["prompt"],f"Signature palette: {', '.join(palette)}",f"Original geometric insignia: {emblem}; never reproduce a known franchise emblem",preferred,mask,outer,class_hint,origin_hint,alignment_hint,organization_hint]
    if personality:desc.append("Outfit reflects personality: "+str(personality)[:140])
    if custom_prompt:desc.append("Requested cosmetic design: "+custom_prompt)
    # Do not impose outfit on nonhuman anatomy; do not imply mechanical change.
    if cfg.get("kind")=="agent":
        desc.append("Keep the same recognizable adult's facial features, natural skin tone, body proportions and hairstyle unless a cosmetic outfit detail is requested; period civilian clothing only, no powers, nonhuman anatomy, real organization insignia or actual credentials")
    else:
        desc.append("Tailor removable clothing and armor to this exact individual's body shape and power origin; leave intrinsic skin, scales, fur, wings, energy structures and anatomy intact")
    return {"preset":preset,"name":_text(name if name is not None else p["name"],"costume name",80),"description":". ".join(x.rstrip(". ") for x in desc if x)+".","custom_prompt":custom_prompt,"palette":list(palette),"emblem":emblem,"favorite":False}

def assign(state):
    if not enabled():return False
    if "identity_profile" not in state:
        cfg=config();r=_rng(state.get("seed",0),"narrative-profile");n=cfg["narrative"]
        status=r.choices(["public","secret","allies"],weights=[3,5,2])[0]
        state["identity_profile"]={"version":VERSION,"visibility":status,"weaknesses":[r.choice(n["weaknesses"])],"nemeses":[r.choice(n["nemeses"])],"events":[r.choice(n["events"])],"alias_reason":r.choice(n["alias_reasons"])}
    if "assigned_alias" not in state:state["assigned_alias"]=choose_alias(state)
    if "base_costume" not in state:state["base_costume"]=costume_definition(state)
    return True

def active_costume(state):
    if not enabled():return None
    override=state.get("_costume_override")
    if isinstance(override,dict):return override
    current=state.get("private_art_current",{}).get("costume")
    if isinstance(current,dict):return current
    return state.get("base_costume") or costume_definition(state)

def with_costume(state,definition):
    b=copy.deepcopy(state);b["_costume_override"]=copy.deepcopy(definition);return b

def variant_descriptor(state,row=None):
    row=row or {};value=row.get("costume")
    if isinstance(value,dict):return copy.deepcopy(value)
    # The current/legacy image has no separate outfit record. This lookup is
    # read-only until the user expressly edits or selects a variant.
    return copy.deepcopy(state.get("base_costume") or costume_definition(state)) if enabled() else None

def catalog():
    cfg=config()
    if not enabled():return {"enabled":False}
    return {"enabled":True,"presets":copy.deepcopy(cfg["costume"]["presets"]),"max_variants":MAX_VARIANTS,"kind":cfg.get("kind","hero"),"origin_group":cfg["origin_group"],"alignment_group":cfg["alignment_group"],"organization_group":cfg["organization_group"]}

def view(state):
    if not enabled():return {"enabled":False}
    cfg=config();identity=state.get("identity",{});profile=state.get("identity_profile",{})
    from .groupings import group_fields
    fields=group_fields(state);labels=fields["group_labels"];g=fields["groups"];de=cfg.get("narrative_de",{})
    return {"enabled":True,"initialized":bool(profile),"civilian_name":" ".join(str(identity.get(k,"")) for k in ("first_name","last_name")).strip(),"alias":identity.get("alias",state.get("assigned_alias","")),"species":state.get("species","human"),"origin":labels.get(cfg["origin_group"],""),"origin_id":g.get(cfg["origin_group"]),"alignment":labels.get(cfg["alignment_group"],""),"alignment_id":g.get(cfg["alignment_group"]),"organization":labels.get(cfg["organization_group"],""),"organization_id":g.get(cfg["organization_group"]),"visibility":profile.get("visibility",""),"weaknesses":profile.get("weaknesses",[]),"nemeses":profile.get("nemeses",[]),"events":profile.get("events",[]),"alias_reason":profile.get("alias_reason",""),"weaknesses_de":[de.get(x,x) for x in profile.get("weaknesses",[])],"nemeses_de":[de.get(x,x) for x in profile.get("nemeses",[])],"events_de":[de.get(x,x) for x in profile.get("events",[])],"alias_reason_de":de.get(profile.get("alias_reason",""),profile.get("alias_reason","")),"motivation":identity.get("motivation",""),"costume":active_costume(state)}

def bio_facts(state):
    if not enabled():return {}
    v=view(state);p={k:v[k] for k in ("alias","origin","alignment","organization","visibility","weaknesses","nemeses","events","alias_reason","motivation") if v.get(k)}
    if config().get("kind")=="agent":
        p["loyalty_profile"]=p.pop("alignment",None)
        p["identity_rule"]="Name, codename, cultural background, prior profession, fictional organization and loyalty narrative are independent assigned game facts. Write only personal and fictional atmospheric lore, not real operational or impersonation instructions. Narrative weaknesses never change mechanics or remove a recruit."
    else:
        p["identity_rule"]="Civilian name, alias, species, origin, moral alignment and organization are independent immutable game-assigned facts. Elaborate the person's prior life, public reputation, moral conflict, alias reason, weaknesses and goals in prose only. Do not assign new powers, traits, abilities or game statistics. Narrative weaknesses are not game penalties."
    return {"thematic_identity":p}

def validate_costume(value):
    if not isinstance(value,dict):raise ValueError("Invalid costume definition")
    allowed={"preset","name","description","custom_prompt","palette","emblem","favorite"}
    if set(value)-allowed:raise ValueError("Invalid costume fields")
    if not _preset(config(),value.get("preset")):raise ValueError("Unknown costume preset")
    _text(value.get("name"),"costume name",80);_text(value.get("description"),"costume description",6000);_text(value.get("custom_prompt",""),"costume custom prompt",1600,True)
    _strings(value.get("palette"),"costume palette",5,50);_text(value.get("emblem"),"costume emblem",200)
    if type(value.get("favorite",False)) is not bool:raise ValueError("Invalid costume favorite")

def validate_profile(profile):
    if not isinstance(profile,dict) or set(profile)-{"version","visibility","weaknesses","nemeses","events","alias_reason"} or profile.get("version")!=VERSION:raise ValueError("Invalid personal identity profile")
    if profile.get("visibility") not in ("public","secret","allies"):raise ValueError("Invalid civilian identity visibility")
    for key in ("weaknesses","nemeses","events"):_strings(profile.get(key,[]),key,10,250,True)
    _text(profile.get("alias_reason",""),"alias reason",500,True)

def validate_state(state):
    # Legacy and opted-out modules retain existing state without migration.
    if not enabled():return
    if "identity_profile" in state:validate_profile(state["identity_profile"])
    if "base_costume" in state:validate_costume(state["base_costume"])
    if "assigned_alias" in state and not allowed_alias(state["assigned_alias"]):raise ValueError("Invalid assigned alias")
    if "_costume_override" in state:raise ValueError("Transient costume snapshot cannot be imported as character state")
    history=state.get("private_art_history",[]);current=state.get("private_art_current",{})
    if not isinstance(history,list) or len(history)>MAX_VARIANTS+500 or not isinstance(current,dict):raise ValueError("Invalid private portrait variants")
    for v in [*history,current]:
        if not isinstance(v,dict):raise ValueError("Invalid private portrait variant")
        if "costume" in v:validate_costume(v["costume"])
