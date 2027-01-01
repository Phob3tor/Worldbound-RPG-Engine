"""Declarative portrait morphology, provenance and diagnostics.

These rules describe fictional anatomy only. They are applied to the current
character snapshot at render time: an old save is never mutated to repair a
portrait prompt. The same renderer serves recruits and reusable opponents.
"""
import copy
import hashlib
import re
from .content import read, classes, active_module_id

VISUAL_TEXT=("anatomy","details","clothing","accessories","environment","lighting")
VISUAL_SPECIFIC=("composition","age_group","nonhumanoid","genderless","show_gender_presentation")
DEFAULT_TRAITS=("body_build","skin","face","eye_shape","eye_color","hair_color","hair_texture","hairstyle","hair_length","facial_hair","freckles","scar","tattoo","piercing","clothes","accessory")
HUMAN_TRAITS={"skin","face","eye_shape","eye_color","hair_color","hair_texture","hairstyle","hair_length","facial_hair","freckles","piercing","tattoo","body_build"}
EMPTY={"","none","n/a","not applicable"}

def _present(value):
    return isinstance(value,str) and value.strip().lower() not in EMPTY


def _identity(b):
    # Historic modules key species by ancestry/faction. State species is still
    # authoritative if older/custom imports lack a usable faction ID.
    profiles=read("species",{})
    fid=b.get("faction_id")
    profile=profiles.get(fid,{})
    if not profile or (b.get("species") and profile.get("species")!=b.get("species")):
        profile=next((v for v in profiles.values() if v.get("species")==b.get("species") and any(t.get("id")==b.get("subtype") for t in v.get("subtypes",[]))),profile)
        if profile:fid=next((k for k,v in profiles.items() if v is profile),fid)
    subtype=next((x for x in profile.get("subtypes",[]) if x.get("id")==b.get("subtype")),{})
    form=b.get("form")
    layers=[("Species",profile.get("visual",{})),("Subspecies",subtype.get("visual",{})),("Manifestation",profile.get("form_visuals",{}).get(form,{})),("Subspecies manifestation",subtype.get("form_visuals",{}).get(form,{}))]
    layers=[(name,dict(v)) for name,v in layers if isinstance(v,dict) and v]
    from .groupings import selected_members
    # Only new opt-in group layers affect rendering; ordinary political groups
    # in existing worlds retain their original portrait composition.
    layers.extend(("Power/affiliation: "+m["name"],{"details":m["visual"]}) for m in selected_members(b) if m.get("visual"))
    if not profiles and not b.get("species"):
        layers=[("Ordinary human",{"anatomy":"Natural adult human anatomy and individualized human facial features","composition":"Centered head-and-shoulders portrait showing the complete head and shoulders"})]+layers
    return fid,profile,subtype,layers


def _pick_compatible(b,key,pool):
    """Keep matching saved detail; use deterministic visual-only fallback if
    a legacy state contains a now incompatible randomly selected feature."""
    value=b.get(key)
    options=[(v.get("value"),v.get("weight",1)) for v in pool if isinstance(v,dict) and v.get("weight",1)>0 and isinstance(v.get("value"),str)] if isinstance(pool,list) else []
    if not options:return None
    if value in {v for v,_ in options}:return value if _present(value) else None
    # Stable visual-only repair of legacy values; a legitimate absent trait is
    # part of the weighted pool, not silently replaced by horns/hair/wings.
    import random
    digest=hashlib.sha256(f"{b.get('seed',0)}:{key}".encode()).digest()
    rng=random.Random(int.from_bytes(digest[:8],"big"))
    value=rng.choices([v for v,_ in options],[w for _,w in options])[0]
    return value if _present(value) else None



def visual_details(b):
    fid,profile,subtype,layers=_identity(b)
    details={k:[] for k in VISUAL_TEXT};specific={};omit=set()
    for label,definition in layers:
        for k in VISUAL_TEXT:
            if _present(definition.get(k)) and definition[k] not in details[k]:details[k].append(definition[k])
        specific.update({k:definition[k] for k in VISUAL_SPECIFIC if k in definition})
        omit.update(definition.get("omit_traits",[]))
    nonbiological=bool(subtype.get("nonbiological",profile.get("nonbiological",False)) or subtype.get("biological",profile.get("biological",True)) is False)
    form=b.get("form")
    appearance={**profile.get("appearance",{}),**subtype.get("appearance",{}),**profile.get("form_overrides",{}).get(form,{}),**subtype.get("form_overrides",{}).get(form,{})}
    from .groupings import selected_members
    for member in selected_members(b):
        if member.get("visual"):appearance.update(member.get("appearance",{}))
    # Nonhuman anatomy does not inherit unrelated human randomizers. Species-
    # authored appearance pools may still explicitly define compatible traits.
    if specific.get("nonhumanoid") or nonbiological:
        omit.update(HUMAN_TRAITS-set(appearance))
    omit.update(profile.get("omit_portrait_traits",[]));omit.update(subtype.get("omit_portrait_traits",[]))
    from .prompts import definitions
    trait_keys=list(dict.fromkeys([*(definitions().get("portrait_traits") or DEFAULT_TRAITS),*appearance]))
    traits={}
    for k in trait_keys:
        if k in omit:continue
        value=_pick_compatible(b,k,appearance[k]) if k in appearance else b.get(k)
        if _present(value):traits[k]=value
    subject={"faction_id":fid,"species":b.get("species") or profile.get("species","human"),"species_name":profile.get("name",b.get("species","Human")),"subtype":b.get("subtype"),"subtype_name":subtype.get("name",b.get("subtype_name")),"form":form,"archetype":b.get("archetype"),"class_name":classes().get(b.get("archetype"),{}).get("name",b.get("archetype")),"gender":b.get("gender"),"age":b.get("age")}
    return {"subject":subject,"layers":[{"label":name,"definition":d} for name,d in layers],"resolved":{**details,**specific,"omit_traits":sorted(omit),"nonbiological":nonbiological},"traits":traits}


# Marker is an internal, bounded descriptor transported with an automatically
# composed portrait. It is stripped before the text encoder; raw manually
# supplied prompts do not acquire this provenance or get rewritten.
STRUCTURED_MARKER=re.compile(r"\bWB_CHARACTER_SUBJECT\[([a-z0-9_-]{1,80})\|(humanlike|nonhuman|material)\|(historical|modern)\]\.?\s*",re.I)
HISTORICAL_WORLDS={"arena-of-empires","legends-of-olympus","tides-of-fortune","dead-mans-frontier","midnight-society","the-grand-debate","embers_of_resistance","great_expedition","carnival_of_shadows","last_broadcast"}

def marker(subject,mode):
    ident=str(subject.get("species") or subject.get("faction_id") or "human").lower()
    if not re.fullmatch(r"[a-z0-9_-]{1,80}",ident):ident="human"
    return f"WB_CHARACTER_SUBJECT[{ident}|{mode}|{'historical' if active_module_id() in HISTORICAL_WORLDS else 'modern'}]."

def unpack_marker(text):
    m=STRUCTURED_MARKER.search(str(text))
    if not m:return text,None
    species,mode,era=m.groups()
    return STRUCTURED_MARKER.sub("",text),{"protected":True,"structured":True,"nonhuman":mode!="humanlike","historical":era=="historical","species":species,"age_model":mode}

# Use visual fields only. Personality, intelligence, affiliation and role do
# not imply anatomy, age, ethnicity, eyewear, injuries or equipment ownership.
_ATTIRE={"clothes","armor_style","headwear","accessory","ornament","cultural_symbol","piercing","earrings","eyewear","eye_patch"}
_FACE={"face","eye_shape","eye_color","hair_color","hair_texture","hairstyle","hair_length","facial_hair","ears","horns","fangs","facial_expression","freckles","eyebrows","scar","tattoo"}
_NARRATIVE={"personality","motivation","moral_alignment","faith","magic_affinity","origin","training_background","supernatural_traits","background"}
_TRAIT_SENTENCES={"skin":"The complexion is", "skin_detail":"The skin has", "face":"The face is", "eye_shape":"The eyes are", "eye_color":"The eye color is", "hair_color":"The hair color is", "hair_texture":"The hair texture is", "hairstyle":"The hairstyle is", "hair_length":"The hair length is", "facial_hair":"Facial hair is", "body_build":"The physique is", "clothes":"The clothing consists of", "armor_style":"The protective attire features", "headwear":"The headwear is", "accessory":"A visible accessory is", "facial_expression":"The expression is", "body_material":"The body material is", "ears":"The ears are", "horns":"The visible horns are", "wings":"The wings are", "fangs":"The visible fangs are"}

def cleaned_traits(traits):
    """Remove redundant/incompatible saved appearance randomizers for rendering.

    A bald character may still carry an old hair color in a save. Independent
    randomizers must never tell the model to draw a second hair style.
    """
    vals={k:str(v) for k,v in traits.items() if isinstance(v,str) and _present(v)}
    style=vals.get('hairstyle','').lower();length=vals.get('hair_length','').lower()
    if 'bald' in style or style in ('shaved','shaven') or (not style and length=='shaved'):
        for k in ('hair_color','hair_texture','hair_length'):vals.pop(k,None)
    elif re.search(r'(?i)\b(?:short|cropped|long|shoulder-length|collar-length|buzz|braid|bun|pinned|shaved)\b',style):
        vals.pop('hair_length',None)
    if vals.get('facial_hair','').lower() in ('clean shaven','clean-shaven','none'):vals.pop('facial_hair',None)
    generic={'body_material':('ordinary human skin','natural'),'surface':('natural',),'texture':('natural',),'silhouette':('ordinary adult silhouette',),'shape':('adult humanoid',),'motion':('standing',),'palette':('muted earth tones',)}
    for key,defaults in generic.items():
        if vals.get(key,'').lower() in defaults:vals.pop(key,None)
    return vals

def trait_sentence(k,value):
    if k=='skin' and value.lower().endswith(' complexion'):return 'The individual has a '+value
    if k=='facial_expression' and value.lower().endswith(' expression'):return 'The face shows a '+value
    return _TRAIT_SENTENCES.get(k,'The visible '+k.replace('_',' ')+' is')+' '+value

def _sentence(value):
    value=str(value or "").strip().rstrip(". ")
    return value+"." if value else ""

def _canonical(value):return re.sub(r"\W+"," ",str(value).casefold()).strip()

def render_visual(b,legacy_prompt):
    """Anatomy first, visually relevant individual attributes, then setting.

    Specialized animal/media/microform renderers remain authoritative. New
    bundled modules opt into the shared natural-sentence path with age and
    setting data; legacy third-party content without that opt-in keeps its
    existing template rather than silently replacing user-authored material.
    """
    from .prompts import definitions
    from .animal_subject import enabled as animal_enabled,render as render_animal
    if animal_enabled():return render_animal(b)
    from .micro_subject import enabled as micro_enabled,render as render_micro
    if micro_enabled():return render_micro(b)
    from .media_subject import rules as media_rules,render as render_media
    v=visual_details(b);identity=v["subject"];d=v["resolved"]
    if media_rules() and identity.get("faction_id") in media_rules().get("forms",{}):return render_media(b,v)
    from .age_distribution import metadata,config as age_config
    age=metadata(b);p=definitions();g=read("generation",{})
    if not g.get("character_context") and not age_config() and not v["layers"]:
        text=legacy_prompt(b,legacy=False)
        return {"content":text,"original_content":legacy_prompt(b),"subject":identity,"visual_definition":v,"subject_parts":[{"label":"Module & subject","text":text}]}
    parts=[];seen=set()
    def add(label,value,*,dedupe=True):
        value=_sentence(value);normalized=_canonical(value)
        if not value or not normalized or (dedupe and (normalized in seen or any(normalized in t for t in seen))):return
        parts.append({"label":label,"text":value});seen.add(normalized)
    def trait(k,value):
        if k not in _NARRATIVE:add("Visible "+k.replace("_"," "),trait_sentence(k,value))
    fid,profile,subtype,_=_identity(b);species=identity["species"] or "person"
    label=species.replace("_"," ").replace("-"," ");nonhuman=bool(d.get("nonhumanoid") or d.get("nonbiological") or d.get("genderless") or age['age_model']!='humanlike')
    # The body form, morphology and framing lead; never allow a generic
    # "person" template to displace species anatomy.
    identity_text=f"One distinct {label} character"
    if profile.get('name') and profile['name']!=label:identity_text+=f" from the {profile['name']}"
    add("Species",identity_text+" is depicted in a single individual portrait")
    if identity.get("subtype_name"):add("Subspecies","The individual belongs to the "+str(identity["subtype_name"])+" lineage")
    for value in d["anatomy"]:add("Species anatomy",value)
    for value in d["details"]:add("Manifestation and anatomy details",value)
    # Preserve authored species and subtype visual hints, where they contain
    # details not already in the resolved anatomy layers.
    for hint in (profile.get("portrait_hint"),subtype.get("portrait_hint")):
        if hint and not any(_canonical(hint) in current for current in seen):add("Distinctive anatomy", "The distinctive visible characteristics are "+hint)
    form=identity.get("form")
    if form:add("Manifestation","The current authored form is "+str(form))
    if age['visible_age'] is not None and not nonhuman:
        gender=b.get('gender')
        if gender in ('male','female','nonbinary'):add("Gender presentation",f"The adult is {gender}")
        add("Visible age",f"The individual appears approximately {age['visible_age']} years old (visible age)")
    else:
        if age.get('age_stage') and not d.get('genderless'):
            add("Development stage",f"The being has the {str(age['age_stage']).replace('_',' ').lower()} development stage appropriate to its own form")
        if d.get('show_gender_presentation') and b.get('gender') in ('male','female','nonbinary'):
            add('Authored visual presentation',f"The manifestation has a {b['gender']} presentation expressed through its own authored shape, never an added ordinary human body")
    # A nonhumanoid's general face/clothes/accessory values are not meaningful
    # unless the profile explicitly authorizes them. Keep specific selected
    # morphology and fitted species garments, not human defaults.
    if nonhuman:
        custom={**profile.get("appearance",{}),**subtype.get("appearance",{}),**profile.get("form_overrides",{}).get(form,{}),**subtype.get("form_overrides",{}).get(form,{})}
        allowed_special={"body_material","surface","texture","silhouette","luminous_pattern","palette","elemental_aura","spectral_presence","shape","motion","fur","scales","power_manifestation"}
        traits={k:val for k,val in v['traits'].items() if k not in HUMAN_TRAITS|_ATTIRE|_FACE or k in custom}
        # Suppress inherited generic human material phrases, even if a legacy
        # schema once forgot to include them in omit_traits.
        traits={k:val for k,val in traits.items() if k not in _NARRATIVE and (k in custom or k not in allowed_special or not re.search(r"(?i)ordinary human skin|adult humanoid|ordinary adult silhouette|natural human skin",val))}
    else:traits={k:val for k,val in v['traits'].items() if k not in _NARRATIVE}
    traits=cleaned_traits(traits)
    v['traits']=traits
    for k,value in traits.items():
        if k not in _ATTIRE:trait(k,value)
    cls=classes().get(identity.get('archetype'),{});class_name=identity.get('class_name') or 'specialist'
    add("Class",f"This original individual's assigned role is {class_name}")
    hint=cls.get('portrait_hint')
    from .identity_rules import active_costume
    costume=active_costume(b)
    if hint and not nonhuman:
        hint=re.sub(r'(?i)\b(?:understated documentary portrait|documentary portrait|cinematic portrait|film still|photographic portrait|graphic novel portrait)\b[, ]*','',hint).strip(' ,;')
        # Selected clothing or costume is authoritative. Role-specific generic
        # outfit templates are supplementary context, not a second outfit.
        if costume or traits.get('clothes') or d['clothing']:
            pieces=re.split(r',|;|\band\b',hint)
            pieces=[x.strip() for x in pieces if x.strip() and not re.search(r'(?i)\b(?:coat|jacket|clothing|outfit|suit|armor|armour|wear|garment|hat|helmet|boots|layers|shirt|robe|uniform|cape|gloves|collar|trousers|dress)\w*\b',x)]
            hint=', '.join(pieces)
        if hint:add("Role-specific visual cues",f"The role is recognizable through {hint}")
    elif hint and nonhuman and re.search(r"(?i)adapted to|appropriate to|actual (?:entity|species|body|form)|motif",hint):
        add("Role-compatible visual cues", "Use only anatomically compatible role motifs, without adding unrelated body parts or human clothing. "+hint)
    if costume:
        add("Costume design",costume["description"])
        add("Costume identity preservation","Only removable costume elements change; retain the exact facial features where present, original individual anatomy, species, visible age and identity")
    else:
        for value in d["clothing"]:add("Clothing and armor",value)
        for k,value in traits.items():
            if k in _ATTIRE:trait(k,value)
        for value in d["accessories"]:add("Accessories",value)
    if not costume:
        gear=read('gear_rules',{}).get('bases',{});base_names={x.get('id'):x.get('name') for rows in gear.values() for x in rows if isinstance(x,dict)} if isinstance(gear,dict) else {}
        visible_slots={'armor','main_hand','off_hand','headwear','head','upper_body','outerwear','costume','coat','protective_equipment','class_equipment','technical_accessory','stage_accessory'}
        equipment=b.get('equipment') or {}
        if isinstance(equipment,dict):
            for slot,item in equipment.items():
                if slot not in visible_slots or not isinstance(item,dict):continue
                name=base_names.get(item.get('base_id'))
                if name:add('Actually equipped item','When visible within the chosen framing, the equipped '+str(name)+' fits the existing '+slot.replace('_',' ')+' position without changing body anatomy')
    # Group names and authored visual motifs carry cultural affiliation without
    # assuming phenotype, morality or costume ownership from an affiliation.
    from .groupings import group_fields,selected_members
    for name in group_fields(b).get('group_labels',{}).values():
        if isinstance(name,str) and name and _canonical(name) not in _canonical(identity_text):add("Affiliation", "The character is associated with "+name)
    from .patrons import patron
    patron_def=patron(b)
    if patron_def:add("Patron iconography","Use subtle iconography of the patron "+patron_def['name']+" where anatomically suitable")
    from .frontier_systems import enabled as frontier_visuals,binding_visual
    if frontier_visuals():
        binding=binding_visual(b)
        if binding:add("Optional supernatural binding",binding)
        if isinstance(b.get('rival_manifestation'),str) and b['rival_manifestation']:add("Optional rival manifestation",b['rival_manifestation'][:800])
    # Existing optional personal/class style hints carry setting and original
    # identity. Never render biological or career data as a body substitution.
    from .career_identity import visual_hint as career_visual
    from .expedition_identity import visual_hint as expedition_visual
    # These two generators explicitly adapt duty and society motifs to the
    # actual material/morphology, including nonhuman employees or explorers.
    for fn in (career_visual,expedition_visual):add("Additional authorized visual identity",fn(b))
    if not nonhuman:
        from .intellectual_identity import visual_hint as intellectual_visual
        from .personal_background import visual_hint as personal_visual
        for fn in (intellectual_visual,personal_visual):add("Additional authorized visual identity",fn(b))
    from .content import active_module_id
    context=g.get('character_context')
    if context:
        from .module_registry import get_module
        world=(get_module(active_module_id()) or {}).get('name') or active_module_id().replace('_',' ').replace('-',' ').title()
        add('Setting world','The fictional world is '+world)
        add("Module context",context)
    else:
        # Legacy third-party modules may depend on their custom setting text.
        from .prompts import substitute
        template=p.get('character_portrait','')
        if template:add("Module context",substitute(template,gender='being' if nonhuman else b.get('gender','person'),age='mature' if age['visible_age'] is None else age['visible_age'],traits='the visible individual features specified above',subject='the specified '+label+' being',archetype=class_name,supernatural=''))
    for value in d["environment"]:add("Environment",value)
    if nonhuman:add("Morphology priority","The frame makes the complete nonhuman morphology of the authored form legible without imposing a generic human silhouette")
    add("Species-appropriate composition",d.get('composition') or ("The square composition shows the complete distinctive body silhouette with enough margin for its natural appendages" if nonhuman else "The square composition shows the individual from the chest upward with face and defining anatomy clearly visible"))
    for value in d['lighting']:add("Lighting",value)
    add("Identity priority","Preserve the exact assigned species, subtype, manifestation, anatomy and individual visible features regardless of rendering medium; never replace the assigned individual with a generic human or unrelated anatomy or equipment")
    content=" ".join(x['text'] for x in parts)+" "+marker(identity,age['age_model'])
    if len(content)>16000:raise ValueError("Portrait identity exceeds the supported prompt length; shorten visual definitions")
    return {"content":content,"original_content":legacy_prompt(b),"subject":{**identity,**age},"visual_definition":v,"subject_parts":parts,"age":age,"template_id":"character_context" if context else "character_portrait","prompt_version":"1.20"}


# Workflow export: custom nodes may be configured with passwords or service
# credentials. Never include secret-bearing inputs, embedded URL credentials,
# tokens, Authorization headers, or private network settings in diagnostics.
_SECRET=re.compile(r"(?i)(?:api[_ -]?(?:key|token)|access[_ -]?(?:key|token)|refresh[_ -]?token|private[_ -]?key|secret|^key$|password|passwd|authorization|credential|auth[_ -]?token|bearer|(?:^|[_ -])token(?:$|[_ -])|cookie|(?:^|[_ -])url(?:$|[_ -])|endpoint|headers)")
_SECRET_VALUE=re.compile(r"(?i)(?:https?://[^\s/@]+:[^\s/@]+@|https?://[^\s]*[?&](?:key|token|password|signature|secret)=|\bBearer\s+[A-Za-z0-9._~+/-]{8,}|\b(?:sk|ghp|hf|gho)[-_][A-Za-z0-9_-]{16,})")
def redact_workflow(graph):
    """Same API graph with only recognized secret values replaced in-memory."""
    def clean(value):
        if isinstance(value,dict):return {k:"[REDACTED]" if _SECRET.search(k) else clean(v) for k,v in value.items()}
        if isinstance(value,list):return [clean(v) for v in value]
        if isinstance(value,str) and _SECRET_VALUE.search(value):return "[REDACTED]"
        return value
    return clean(graph)


def workflow_diagnostics(profile,graph):
    redacted=redact_workflow(graph)
    inputs=[]
    for parameter,loc in profile.get("map",{}).items():
        if not isinstance(loc,list) or len(loc)!=2:continue
        node,key=map(str,loc)
        if key in redacted.get(node,{}).get("inputs",{}):
            inputs.append({"parameter":parameter,"node":node,"input":key,"class_type":redacted[node]["class_type"],"value":redacted[node]["inputs"][key]})
    return {"workflow":redacted,"workflow_inputs":inputs,"workflow_redacted":redacted!=graph}


def diagnostic_warnings(settings,info):
    snap=settings.get("_art_direction_snapshot",{})
    overrides=snap.get("overrides",{})
    if overrides.get("manual_prompt") and info.get("visual_definition"):
        from .animal_subject import enabled as animal_enabled
        from .micro_subject import enabled as micro_enabled
        if animal_enabled() or micro_enabled():return ["Manual visual guidance has been appended without replacing the exact nonhuman subject. Review the final workflow and any selected LoRA before generating."]
        if info.get("prompt_version")=="1.20":return ["Manual visual guidance has been appended to the authored identity; incompatible anatomical changes are omitted. Raw prompt mode remains available for explicitly unstructured art."]
        return ["Explicit manual prompt bypasses automatic species anatomy. Review the final workflow text before generating."]
    v=info.get("visual_definition") or {};r=v.get("resolved",{})
    if not (r.get("nonhumanoid") or r.get("nonbiological") or r.get("genderless")):return []
    style=snap.get("style") or {};fields=("prompt","prefix","suffix","composition")
    text=" ".join(str(style.get(k,"")) for k in fields)
    if re.search(r"(?i)\b(?:human face|human skin|human anatomy|handsome man|beautiful woman|ordinary person|normal human)\b",text):
        return ["The selected custom artstyle contains human-specific wording that may conflict with the species anatomy. Species priority is retained in the prompt; inspect or revise the style if needed."]
    return []


def request_content(db,a,subject=None,character_id=None,enemy_key=None,prompt="",seed=1,legacy=False):
    from .rpg import foundation, image_prompt_data, legacy_image_prompt
    from .db import Character
    from . import enemy_portraits as ep
    if sum(bool(x) for x in (subject is not None,character_id,enemy_key))>1:raise ValueError("Choose one portrait source")
    if character_id or enemy_key:
        if active_module_id()!=a.module_id:raise ValueError("Saved portraits belong to the account module")
    if character_id:
        row=db.get(Character,character_id)
        if not row or row.owner!=a.id or row.deleted:raise ValueError("Character not found")
        info=image_prompt_data(row.state)
        current=row.state.get("private_art_current",{})
        previous=current.get("metadata",{}) if current.get("id")==row.portrait else row.state.get("generation",{}).get("portrait",{})
        if isinstance(previous,dict) and isinstance(previous.get("prompt"),str):
            info["previous_prompt"]=previous["prompt"]
            info["previous_prompt_version"]=previous.get("prompt_version") or "legacy"
    elif enemy_key:
        spec=ep.catalog(db,a).get(enemy_key)
        if not spec:raise ValueError("Enemy portrait not found")
        data=ep._prepare(db,a,spec,diagnostic=True)
        info=data.get("diagnostic",{"content":data["prompt"],"original_content":data["prompt"],"subject":None,"visual_definition":None,"subject_parts":[]})
        old=next((x for x in ep._status(db,a,items={enemy_key:spec})["items"] if x.get("key")==enemy_key),{})
        if isinstance(old.get("prompt"),str):
            info["previous_prompt"]=old["prompt"]
            info["previous_prompt_version"]=old.get("prompt_version") or "legacy"
    elif subject is not None:
        if not isinstance(subject,dict) or len(subject)>30:raise ValueError("Invalid portrait subject")
        allowed={"faction_id","subtype","form","archetype","gender","age","height","groups",*read("appearance",{}).keys()}
        unknown=set(subject)-allowed-{"species","class"}
        if unknown:raise ValueError("Unknown portrait subject field: "+next(iter(unknown)))
        options={k:v for k,v in subject.items() if k in allowed and v not in (None,"")}
        if "class" in subject and "archetype" not in options:options["archetype"]=subject["class"]
        if subject.get("species") and not options.get("faction_id"):
            matches=[k for k,v in read("species",{}).items() if v.get("species")==subject["species"] or k==subject["species"]]
            if not matches:raise ValueError("Unknown species")
            options["faction_id"]=matches[0]
        if any(isinstance(v,str) and len(v)>300 for v in options.values()):raise ValueError("Portrait subject value too long")
        b=foundation(int(seed)%2147483648,"custom",options)
        info=image_prompt_data(b)
    else:
        if not isinstance(prompt,str) or not prompt.strip():raise ValueError("Enter a prompt or select a portrait subject")
        return {"content":prompt,"original_content":prompt,"subject":None,"visual_definition":None,"subject_parts":[{"label":"Module & subject","text":prompt}]}
    from .art_rules import scope_row
    if character_id:info["rule_subject"]=scope_row(row.state,character_id)
    elif enemy_key:info["rule_subject"]=data.get("rule_subject",{})
    elif subject is not None:info["rule_subject"]=scope_row(b)
    if legacy:info={**info,"content":info["original_content"],"subject_parts":[{"label":"Legacy portrait prompt","text":info["original_content"]}]}
    return info
