"""Optional module-authored visual media identities and natural portrait text.

The internal marker travels with a queued authored prompt; it is removed before
calling an image model. It carries no user secrets, only validated content IDs.
The authored form is immutable when selecting a different rendering medium.
"""
from __future__ import annotations
import re
from .content import read

PORTRAIT_CATEGORIES={"character_portrait","reusable_opponent","boss_portrait","nemesis_portrait"}
MARKER=re.compile(r"\bWB_VISUAL_CONTEXT\[([a-z0-9_-]{1,80})\|([a-z0-9_-]{1,80})\|([a-z0-9_-]{1,80})(?:\|(guest|original))?\]\.?\s*",re.I)
IDENT=re.compile(r"[a-z0-9_-]{1,80}")
_CONFLICT=re.compile(r"(?i)\b(?:generic human|ordinary human|realistic human anatomy|human skin|photorealistic skin|realistic skin|skin textures?|skin pores?|beautiful woman|handsome man|normal human|human flesh|real human face|human face|human proportions|modern 3d animation|anthropomorph\w+|anime face)\b")
_MEDIA=re.compile(r"(?i)\b(?:photography|photorealistic|cinematic|digital painting|painting|illustration|watercolor|oil painting|anime|manga|comic|3D render|pixel art|sculpture|film grain|noir)\b")

def rules():
    return read("generation",{}).get("subject_visual_styles",{})

def marker(b,form=None):
    spec=rules()
    if not spec:return ""
    fid=form or b.get("faction_id") or b.get("species")
    if fid not in spec.get("forms",{}):return ""
    groups=b.get("groups") or {}
    network=groups.get(spec.get("group_dimension","network")) or "none"
    subtype=b.get("subtype") or "none"
    ids=[fid,network,subtype]
    ids=[str(x) if IDENT.fullmatch(str(x)) else "none" for x in ids]
    presentation="guest" if str(b.get("form","")).endswith(" — guest illustration") else "original"
    return "WB_VISUAL_CONTEXT["+"|".join([*ids,presentation])+"]."

def unpack(spec,text):
    if not spec:return text,None,None
    m=MARKER.search(text)
    if not m:return text,None,None
    fid,network,subtype,presentation=m.groups()
    form=spec.get("forms",{}).get(fid)
    net=spec.get("networks",{}).get(network)
    if not isinstance(form,dict):return MARKER.sub("",text),None,None
    media=form.get("variants",{}).get(subtype,form.get("default_medium",""))
    result={**form,"default_medium":media}
    if spec.get("renderer")=="neon":
        result.update(protected=True,neon=True)
        if "Only these exact visible installed fictional modifications" in text:
            result["required"]=str(result.get("required","")).replace("completely natural human anatomy", "original natural human anatomy outside the explicitly installed visible components")
    if presentation=="guest":
        result.update(protected=True,default_medium="The current alternate depiction is a traditional hand-painted 1980s guest animation cel of the exact same original figure.",required="This optional guest illustration must depict the exact assigned original figure using hand-inked cel outlines, flat painted colors and its recognizable original silhouette, anatomy and physical-construction cues. This is a translation of the authentic original character, not a substitution of identity or anatomy.")
    return MARKER.sub("",text),result,net

def protected_addition(value,form):
    """Remove only subject-conflicting clauses, retaining the chosen medium.

    Do not silently change the requested workflow, LoRAs or render style.
    A photograph of the original cel or puppet remains a valid photograph.
    """
    if not isinstance(form,dict) or not form.get("protected"):return value
    text=str(value or "")
    if not form.get("structured") or form.get("nonhuman"):
        text=re.sub(r"(?i)head[- ]and[- ]shoulders(?: portrait)?","complete distinctive silhouette",text)
    parts=[]
    for clause in re.split(r"[.;\n]",text):
        clause=clause.strip()
        if not clause:continue
        # Generic automatic portrait style additions cannot alter the body or
        # chronology. Pure raw prompts and LoRA trigger mappings are untouched.
        generic_conflict=(form.get("structured") and (re.search(r"(?i)\b(?:extra limbs?|extra arms?|extra eyes?|additional arms?|another character|different character|replace (?:the )?body|child|teenage|elderly|old man|old woman|young girl|young boy|baby)\b",clause) or (form.get("historical") and re.search(r"(?i)\b(?:smartphone|cell ?phone|laptop|modern tactical gear|modern firearm|digital display|cybernetic implant|neon skyscraper|modern office)\b",clause)) or (form.get("species") in ("human","humans","mortals","terrans") and re.search(r"(?i)\b(?:robotic limbs?|cybernetic implants?|extra horns?|dragon head|wolf head|animal muzzle|pointed elven ears|synthetic body|robot body|angel wings)\b",clause))))
        if ((_CONFLICT.search(clause) and (not form.get("structured") or form.get("nonhuman"))) or generic_conflict) or (form.get("neon") and re.search(r"(?i)\b(?:implant\w*|cyberware|cybernetic|mechanical limb\w*|robotic arm\w*|metal face|circuitry|prosthe\w*|extra limbs?|glowing eyes?|metal skin|bionic|ocular device\w*)\b",clause)):
            medium=list(dict.fromkeys(_MEDIA.findall(clause)))
            if medium:parts.append("The requested presentation medium uses "+", ".join(medium))
        else:parts.append(clause)
    return ". ".join(parts)+("." if parts else "")

def render(b,details):
    """Natural sentences with the subject's authored layers, never a keyword list."""
    from .portrait_visual import cleaned_traits,trait_sentence
    d=details["resolved"];subject=details["subject"];traits=cleaned_traits(details["traits"])
    if rules().get("renderer")=="carnival":return render_carnival(b,details)
    if rules().get("renderer")=="neon":return render_neon(b,details)
    fid=subject["faction_id"]
    form=rules().get("forms",{}).get(fid,{})
    parts=[]
    def add(label,value):
        if value:parts.append({"label":label,"text":str(value).strip().rstrip(".")+"."})
    species_name=str(subject["species_name"]).lower()
    article="an" if species_name[:1] in "aeiou" else "a"
    add("Existence form",f"This original fictional television figure is {article} {species_name} from an invented 1980s programme")
    if subject.get("subtype_name"):
        add("Distinct visual type",f"The individual belongs to the {subject['subtype_name']} visual type")
    if subject.get("form"):add("Current representation",f"The current authored presentation is {subject['form']}")
    add("Anatomy", ". ".join(str(x).rstrip(". ") for x in d["anatomy"]))
    add("Anatomical details", ". ".join(str(x).rstrip(". ") for x in d["details"]))
    add("Composition",d.get("composition") or "The square portrait shows the complete recognizable silhouette with broad margins")
    bio=b.get("broadcast_identity") or {}
    visible=bio.get("visible_age",b.get("age",30))
    if fid=="live_action_human" and type(visible) is int:
        add("Apparent age",f"The fictional adult {b.get('gender','performer')} appears approximately {visible} years old")
    elif fid=="cel_animated_human" and type(visible) is int:
        add("Apparent illustrated age",f"The drawn character depicts an adult approximately {visible} years old, expressed only through stylized linework and shapes")
    else:
        add("Development stage",f"The figure has a {bio.get('visual_stage') or 'mature fictional design'} rather than a biological human age")
    from .identity_rules import active_costume
    costume=active_costume(b)
    for key,value in traits.items():
        if costume and key in ("clothes","armor_style","headwear","accessory","ornament","cultural_symbol"):continue
        # All values are independently curated; natural sentence prefixes keep
        # multiword characteristics intelligible without freeform model identity.
        add("Individual "+key.replace("_"," "),trait_sentence(key,value))
    add("Programme role",f"The figure plays the role of {subject.get('class_name') or 'performer'}")
    from .groupings import selected_members
    for member in selected_members(b):
        if member.get("id")==((b.get("groups") or {}).get(rules().get("group_dimension","network"))):
            add("Network affiliation",f"The figure currently appears on the original fictional {member['name']} network")
    if costume:
        add("Optional costume",costume["description"])
        add("Costume scope","Only removable props or costume elements change; the original visual anatomy and identity remain intact")
    for key in ("clothing","accessories","environment","lighting"):
        if costume and key in ("clothing","accessories"):continue
        add(key.capitalize(), ". ".join(str(x).rstrip(". ") for x in d[key]))
    add("Original setting","The surroundings recall fictional analog television production of the 1980s. Keep the scene free of recognizable real actors, franchise designs, corporate logos, modern screens and lettering")
    add("Visual provenance",marker(b,fid).rstrip("."))
    return {"content":" ".join(x["text"] for x in parts),"original_content":" ".join(x["text"] for x in parts),"subject":subject,"visual_definition":details,"subject_parts":parts}

def render_carnival(b,details):
    """The circus subject uses actual troupe and handcrafted morphology."""
    from .portrait_visual import cleaned_traits,trait_sentence
    d=details["resolved"];subject=details["subject"];traits=cleaned_traits(details["traits"])
    fid=subject["faction_id"];bio=b.get("carnival_identity") or {}
    parts=[]
    def add(label,value):
        if value:parts.append({"label":label,"text":str(value).strip().rstrip(".")+"."})
    species_name=str(subject["species_name"]).lower()
    article="an" if species_name[:1] in "aeiou" else "a"
    add("Existence form",f"This original fictional circus performer is {article} {species_name} in an imagined late Victorian travelling carnival")
    if subject.get("subtype_name"):add("Distinct visual type",f"The individual belongs to the {subject['subtype_name']} visual type")
    if subject.get("form"):add("Current representation",f"The current authored presentation is {subject['form']}")
    add("Anatomy",". ".join(str(x).rstrip(". ") for x in d["anatomy"]))
    add("Anatomical details",". ".join(str(x).rstrip(". ") for x in d["details"]))
    add("Composition",d.get("composition") or "The square portrait shows the complete recognizable authored body and necessary details")
    age=bio.get("visible_age")
    if type(age) is int:add("Apparent age",f"The original individual appears approximately {age} years old, only as appropriate for the exact body construction")
    elif bio.get("material_condition"):add("Material condition",f"The visible material condition is {bio['material_condition']}, rather than a biological human age")
    from .identity_rules import active_costume
    costume=active_costume(b)
    for key,value in traits.items():
        if costume and key in ("clothes","armor_style","headwear","accessory","ornament","cultural_symbol"):continue
        add("Individual "+key.replace("_"," "),trait_sentence(key,value))
    add("Performance role",f"The figure plays the role of {subject.get('class_name') or 'performer'}")
    from .groupings import selected_members
    for member in selected_members(b):
        if member.get("id")==((b.get("groups") or {}).get(rules().get("group_dimension","troupe"))):
            add("Troupe affiliation",f"The individual performs with the original fictional troupe {member['name']}")
    if costume:
        add("Optional costume",costume["description"])
        add("Costume scope","Only removable props or costume elements change; the original visual anatomy and identity remain intact")
    for key in ("clothing","accessories","environment","lighting"):
        if costume and key in ("clothing","accessories"):continue
        add(key.capitalize(), ". ".join(str(x).rstrip(". ") for x in d[key]))
    add("Original setting","This entirely fictional late Victorian carnival evokes an original travelling show, velvet drapery, brass fittings and gentle theatrical lighting. Keep the scene free of recognizable real actors, franchise designs, corporate logos, modern objects and lettering")
    add("Visual provenance",marker(b,fid).rstrip("."))
    return {"content":" ".join(x["text"] for x in parts),"original_content":" ".join(x["text"] for x in parts),"subject":subject,"visual_definition":details,"subject_parts":parts}


def render_neon(b,details):
    """Original form plus verified installed visible components, never invented anatomy."""
    from .implants import current_body_form,visible_fragments
    from .portrait_visual import cleaned_traits,trait_sentence
    d=details['resolved'];subject=details['subject'];traits=cleaned_traits(details['traits']);fid=subject['faction_id'];bio=b.get('neon_identity') or {};parts=[]
    def add(label,value):
        if value:parts.append({'label':label,'text':str(value).strip().rstrip('.')+'.'})
    fragments=visible_fragments(b);current=current_body_form(b) or fid
    add('Original anatomy',f"An original fictional future-city individual of the {subject['species_name']} body form")
    add('Original subtype',subject.get('subtype_name'))
    anatomy='. '.join(str(x).rstrip('. ') for x in d['anatomy'])
    if fragments:
        anatomy=anatomy.replace('absolutely no visible cybernetic parts or electronic markings','preserve all original natural features outside the explicitly installed visible components').replace('no mechanical implants','no additional mechanical implants beyond the explicitly installed components').replace('no visible implants','no additional visible implants beyond the specified ones')
    add('Anatomy',anatomy)
    add('Distinct construction','. '.join(str(x).rstrip('. ') for x in d['details']))
    add('Composition',d.get('composition') or 'Centered complete silhouette appropriate to actual body anatomy')
    age=bio.get('visible_age') if bio else (b.get('age') if not d.get('nonhumanoid') and not d.get('nonbiological') else None)
    if type(age) is int:add('Apparent age',f'The original face or appearance is approximately {age} years old; do not use actual chronology for appearance')
    elif bio.get('physical_condition'):add('Material condition',bio['physical_condition'])
    for key,value in traits.items():add('Individual '+key.replace('_',' '),trait_sentence(key,value))
    if fragments:
        add('Actual installed modification list','Only these exact visible installed fictional modifications may be shown, in addition to the selected original subtype')
        for f in fragments:add('Installed visible modification',f)
        add('Preservation','Keep recognizable original individual features and appropriate proportions; show only the specified installed components, not unrelated decorative cyberware')
    else:
        add('No additional visible modifications','There are no additional visible installed modifications. Keep only the original authored body anatomy; do not invent hardware, extra sockets, cybernetic lines, metal patches or additional body parts')
    add('Character role',f"The figure is an original {subject.get('class_name') or 'resident'}; this role does not imply implants or a different body")
    from .groupings import selected_members
    for member in selected_members(b):
        if member.get('id')==((b.get('groups') or {}).get('affiliation')):add('Affiliation',f"The character is associated with the original fictional {member['name']}; affiliation does not alter bodily construction")
    for key in ('clothing','accessories','environment','lighting'):add(key.capitalize(),'. '.join(str(x).rstrip('. ') for x in d[key]))
    add('Original setting','Fictional future megacity, readable neon reflections, ordinary everyday character portrait, no famous characters, brands, logos or readable text')
    add('Visual provenance',marker(b,fid).rstrip('.'))
    subject=dict(subject,current_body_form=current,original_body_form=fid,installed_visible_modifications=fragments)
    content=' '.join(x['text'] for x in parts)
    return {'content':content,'original_content':content,'subject':subject,'visual_definition':details,'subject_parts':parts}
