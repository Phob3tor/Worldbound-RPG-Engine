"""Opt-in natural-animal subjects. No world IDs or human anatomy defaults.

Authoritative taxon/shape is resolved from the module and saved subtype. The
same facts feed portraits, diagnostics, mock/live biographies and fallback
text; generation never changes the saved taxon or mechanical attributes.
"""
from __future__ import annotations
import re,random,json
from .content import read

def enabled():
    from .compatibility import _peek
    return _peek("prompts",{}).get("subject_kind")=="natural_animal"

def context(b):
    from .portrait_visual import _identity,visual_details
    fid,profile,subtype,_=_identity(b);v=visual_details(b)
    if not subtype:raise ValueError("Natural animal portrait requires a valid authored taxon variant")
    # The authored variant wins over old or user-supplied duplicate display fields.
    taxon=subtype.get("taxon_name") or subtype["name"]
    variant=subtype["name"];kind=subtype.get("variant_kind","species")
    anatomy=subtype.get("anatomy_id") or b.get("anatomy_id") or b.get("anatomy")
    habitats=subtype.get("habitat_ids") or b.get("habitat_ids") or []
    chosen=b.get("origin_habitat_id") or b.get("habitat_id") or b.get("habitat")
    if chosen not in habitats:chosen=random.Random(str(b.get("seed",0))+":habitat:portrait").choice(habitats) if habitats else None
    scenes=read("prompts",{}).get("catalog",{}).get("scenes",{})
    habitat_cfg=read("anatomy",{}).get("habitats",{}).get(chosen,{})
    habitat=habitat_cfg.get("description") or scenes.get(chosen) or (str(chosen).replace("_"," ") if chosen else "the animal's natural habitat")
    # Shared landscape templates specify an unoccupied scene; that instruction
    # must never leak into an animal portrait.
    habitat=re.split(r"(?i)\b(?:wide (?:natural |panoramic )?landscape|unoccupied scene|no animals)\b",str(habitat),maxsplit=1)[0].strip(" .;,") or str(chosen or "natural habitat").replace("_"," ")
    # New module schemas store an animal-specific phase instead of apparent
    # human age. Older test/recovery rows fall back to a mature specimen.
    from .anatomy import facts as anatomy_facts
    facts_=anatomy_facts(b)
    phase=facts_.get("age_phase") or b.get("age_phase") or b.get("life_stage") or b.get("age_group") or "mature adult"
    if isinstance(phase,dict):phase=phase.get("name") or phase.get("id") or "mature adult"
    phase=str(phase).replace("_"," ")
    resolved=v["resolved"];allowed=set(read("prompts").get("portrait_traits",[]))
    traits={k:v for k,v in v["traits"].items() if k in allowed}
    sex_specific=read("prompts",{}).get("sex_anatomy",{}).get(subtype["id"],{})
    if sex_specific:
        resolved["anatomy"]=[sex_specific.get(b.get("gender"),sex_specific.get("unspecified"))]
        resolved["details"]=[]
        # A mixed-sex descriptive pool must not counteract precise dimorphism.
        traits={k:value for k,value in traits.items() if not re.search(r"(?i)\b(?:male|males|female|females|drakes|hens)\b",value)}
        v["traits"]=dict(traits)

    identity={"subject_kind":"natural_animal","animal_group":fid,"taxon_id":subtype.get("taxon_id"),
              "taxon_name":taxon,"scientific_name":subtype.get("scientific_name"),"variant":variant,
              "variant_kind":kind,"anatomy_id":anatomy,"size_id":subtype.get("size_id"),
              "movement_ids":subtype.get("movement_ids",[]),"habitat_ids":habitats,"habitat_id":chosen,
              "habitat_description":habitat,"age_phase":phase,"gender":None if resolved.get("genderless") else b.get("gender"),
              "subtype":b.get("subtype"),"form":b.get("form")}
    return identity,v,traits,subtype

def render(b):
    identity,v,traits,subtype=context(b);r=v["resolved"];parts=[]
    def add(label,value):
        if value:parts.append({"label":label,"text":str(value).strip().rstrip(".")+"."})
    sex=identity.get("gender")
    sex_label=sex+" " if sex in ("male","female") else ""
    taxon=identity["taxon_name"];variant=identity["variant"]
    species=variant if identity["variant_kind"]=="species" else f"{taxon}, {identity['variant_kind']} {variant}"
    scientific=f" ({identity['scientific_name']})" if identity.get("scientific_name") else ""
    add("Exact animal identity",f"NATURAL ANIMAL STUDY. One naturally proportioned {sex_label}{identity['age_phase']} {species}{scientific}")
    anatomy=[]
    primary=(r["anatomy"][0] if read("prompts",{}).get("sex_anatomy",{}).get(subtype["id"]) else subtype.get("visual",{}).get("anatomy",""))
    for value in (primary,*r["anatomy"],*r["details"]):
        value=str(value).strip(". ")
        if value and not any(value.casefold() in x.casefold() for x in anatomy):anatomy.append(value)
    add("Natural species anatomy",". ".join(anatomy))
    add("Body plan",str(identity.get("anatomy_id") or "animal").replace("_"," ")+" natural body plan")
    add("Individual natural markings","; ".join(k.replace("_"," ")+": "+val for k,val in traits.items()))
    if identity.get("form"):add("Natural posture variant",str(identity["form"]))
    add("Proportions","Natural species-specific scale and body proportions; "+str(identity.get("size_id","")).replace("_"," ")+" animal")
    add("Species-appropriate composition",r.get("composition") or "Square centered wildlife image, complete distinct animal silhouette, natural locomotor posture and unobstructed anatomical features")
    add("Natural habitat",identity["habitat_description"])
    add("Lighting",". ".join(r["lighting"]) or "Natural environmental lighting, recognizable coat, feather, scale or skin detail")
    add("Natural identity priority","Exactly one intact, non-anthropomorphic natural animal, anatomically faithful head, body, limbs and proportions as specified; naturally unadorned wildlife body and observational posture, intact animal only, no text or injury")
    content=" ".join(x["text"] for x in parts)
    if len(content)>16000:raise ValueError("Animal portrait identity exceeds supported prompt size")
    return {"content":content,"original_content":content,"subject":{**v["subject"],**identity},
            "visual_definition":v,"subject_parts":parts}

def facts(b,include_traits=True):
    identity,v,traits,_=context(b)
    result={**identity,"visible_anatomy":v["resolved"]["anatomy"]+v["resolved"]["details"],
            "appearance":traits,"personality":b.get("personality","observant"),
            "subject_kind":"natural_animal","role_is_gameplay_only":True}
    if b.get("assigned_name"):result.update(b["assigned_name"])
    elif isinstance(b.get("identity"),dict):
        result.update({k:b["identity"].get(k,"") for k in ("first_name","last_name")})
    else:
        from .names import choose_name
        result.update(choose_name(b))
    from .individualization import biography_traits
    if include_traits:
        traits_=biography_traits(b)
        if traits_:result["fixed_traits"]=traits_
    # No numeric combat data, human jobs/affiliations, apparent years,
    # clothing, weapon tags or humanoid appearance fields.
    return result

def local_identity(b,language="en"):
    from .names import choose_name,name_text
    f=facts(b,include_traits=False);pair=b.get("assigned_name") or choose_name(b);name=name_text(pair)
    animal=f["variant"];behavior=str(f.get("personality","observant")).capitalize()
    if language!="en":
        from .content import active_module_id
        from .module_registry import get_module
        locale=(get_module(active_module_id()) or {}).get("locales",{}).get(language,{})
        animal=locale.get(animal,animal)
        behavior=locale.get(behavior,locale.get(behavior.lower(),behavior))
    _,visual,traits,sub=context(b)
    anatomy=str(visual["resolved"]["anatomy"][0] if read("prompts",{}).get("sex_anatomy",{}).get(sub["id"]) else sub.get("visual",{}).get("anatomy") or sub.get("portrait_hint") or animal).strip(". ")
    detail="; ".join(v for k,v in traits.items() if k in ("coat_color","plumage","scale_color","skin_color","eye_color"))[:350]
    phase=f["age_phase"]
    phases={"de":{"young adult":"junges erwachsenes Tier","adult":"erwachsenes Tier","mature":"reifes Tier"},
            "fr":{"young adult":"jeune adulte","adult":"adulte","mature":"mature"},
            "es":{"young adult":"adulto joven","adult":"adulto","mature":"maduro"},
            "it":{"young adult":"giovane adulto","adult":"adulto","mature":"maturo"},
            "pt":{"young adult":"adulto jovem","adult":"adulto","mature":"maduro"},
            "pl":{"young adult":"młody dorosły","adult":"dorosły","mature":"dojrzały"},
            "nl":{"young adult":"jongvolwassen","adult":"volwassen","mature":"volgroeid"}}
    phase=phases.get(language,{}).get(phase,phase)
    texts={
        "de":(f"{name}: {animal}, Lebensphase {phase}.","erkundet vertraute Pfade mit Aufmerksamkeit für Gerüche und Geräusche. Begegnungen mit anderen Tieren und ruhige Rastplätze prägen das individuelle Verhalten.","Nahrung, Ruhe und sichere Wege im eigenen Lebensraum finden."),
        "fr":(f"{name} : {animal}, phase de vie {phase}.","explore les sentiers familiers en restant attentif aux odeurs et aux sons. Les rencontres avec d’autres animaux et les lieux de repos façonnent ses habitudes.","Trouver de la nourriture, du repos et des passages sûrs."),
        "es":(f"{name}: {animal}, fase vital {phase}.","explora senderos conocidos y presta atención a sonidos y olores. Los encuentros con otros animales y lugares tranquilos de descanso forman sus hábitos.","Encontrar alimento, descanso y caminos seguros."),
        "it":(f"{name}: {animal}, fase vitale {phase}.","esplora sentieri familiari prestando attenzione a suoni e odori. Gli incontri con altri animali e i luoghi di riposo modellano le sue abitudini.","Trovare nutrimento, riposo e percorsi sicuri."),
        "pt":(f"{name}: {animal}, fase de vida {phase}.","explora caminhos familiares com atenção aos sons e cheiros. Encontros com outros animais e locais tranquilos de descanso moldam os seus hábitos.","Encontrar alimento, repouso e caminhos seguros."),
        "pl":(f"{name}: {animal}, etap życia {phase}.","bada znajome ścieżki, zwracając uwagę na dźwięki i zapachy. Spotkania z innymi zwierzętami i spokojne miejsca odpoczynku kształtują jego zwyczaje.","Znajdować pożywienie, odpoczynek i bezpieczne drogi."),
        "nl":(f"{name}: {animal}, levensfase {phase}.","verkent vertrouwde paden en let op geuren en geluiden. Ontmoetingen met andere dieren en rustige rustplaatsen vormen zijn gewoonten.","Voeding, rust en veilige routes vinden."),
        "en":(f"{name} is a {phase} {animal}.","explores familiar paths with an alert awareness of scents, sounds and changing surroundings. Encounters with other animals shape individual habits, while quiet resting places offer respite.","Explore safely, find nourishment and rest within the natural habitat.")
    }
    desc,story,motive=texts.get(language,texts["en"])
    # English descriptions include detailed authored morphology; localized
    # fallback descriptions retain the scientific identity without mixing
    # unverified machine translations into anatomical claims.
    scientific=f.get("scientific_name") or ""
    desc=(desc+" "+anatomy+". "+detail if language=="en" else desc+(f" ({scientific})" if scientific else "")).strip()[:1000]
    return {**pair,"alias":"","description":desc,"personality":behavior,"biography":name+" "+story,"motivation":motive,"quote":"","specialization_tags":[]}

# Reject obvious contradictions conservatively, without claiming that lexical
# validation understands arbitrary prose in every supported language.
_FORBIDDEN=re.compile(r"(?i)\b(?:humanoid|anthropomorphic|armor|armour|sword|rifle|pistol|firearm|gun|shoes|boots|jacket|clothing|costume|uniform|helmet|wields?|warrior|soldier|knight|wizard|politician|engineer|occupation|career|profession|university|academy|factory worker|magic|spellcasting|robot|cyborg|bloodied|dismembered|severed|rüstung|schwert|gewehr|kleidung|beruf|soldat|ritter|zauber|waffe|helm|menschengestalt|blutig)\b")
def validate_identity(b,identity,language="en"):
    if not enabled():return identity
    f,_,_,subtype=context(b)
    # The short factual description is entirely authoritative. The LLM only
    # contributes behavior and broad fictional memories; names, personality,
    # speech and gameplay-specialization tags cannot be invented.
    prose=" ".join(str(identity.get(k,"")) for k in ("biography","motivation"))
    if _FORBIDDEN.search(prose):raise ValueError("Narrative contains non-animal or inappropriate human concepts")
    anatomy=str(f.get("anatomy_id") or "")
    impossible=[]
    if anatomy!="avian":impossible+=["beak","feathers"]
    if anatomy not in ("avian","insectoid"):impossible+=["wings"]
    if anatomy in ("avian","serpentine","amphibian","insectoid","arachnid","multi_legged"):impossible+=["fur"]
    if anatomy=="serpentine":impossible+=["legs","paws","hooves","arms"]
    for word in impossible:
        if re.search(rf"(?i)\b(?:its|their|his|her|has|had)\s+(?:[a-z-]+\s+){{0,2}}{word}\b",prose):
            raise ValueError("Narrative claims an incompatible anatomical feature")

    allowed={str(x).lower() for x in (f["variant"],f["taxon_name"],f.get("scientific_name")) if x}
    # Exact multi-word taxon/breed labels prevent obvious species substitutions.
    # Single words only reject clear self-identification ('is a tiger', etc.).
    for profile in read("species",{}).values():
        for variant in profile.get("subtypes",[]):
            for name in (variant.get("name"),variant.get("taxon_name"),variant.get("scientific_name")):
                if not isinstance(name,str) or name.lower() in allowed or len(name)<3:continue
                token=re.escape(name)
                pattern=rf"(?i)\b{token}\b" if " " in name else rf"(?i)\b(?:is|was|as|became|ist|war)\s+(?:(?:a|an|the|ein|eine)\s+)?{token}\b"
                if re.search(pattern,prose):raise ValueError("Narrative refers to an incompatible animal identity")
    expected=local_identity(b,language)
    return {**identity,"description":expected["description"],"personality":expected["personality"],"quote":"","specialization_tags":[],"alias":""}
