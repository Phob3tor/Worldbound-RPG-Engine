"""Opt-in fictional microform visual identities, not biological simulation."""
from __future__ import annotations
import re
from .content import read
MARKER="FICTIONAL MICROFORM STUDY."
TRAITS=("surface_color","surface_texture","optical_pattern","translucency","inner_pattern")
def enabled():
    from .compatibility import _peek
    return _peek("prompts",{}).get("subject_kind")=="fictional_microform"
def context(b):
    from .portrait_visual import _identity,visual_details
    fid,profile,sub,layers=_identity(b)
    if not sub:raise ValueError("A fictional microform needs an authored morphology variant")
    v=visual_details(b)
    habitat=b.get("origin_habitat_id")
    habitats=sub.get("habitat_ids",[])
    if habitat not in habitats:habitat=next(iter(habitats),None)
    scenes=read("prompts",{}).get("catalog",{}).get("scenes",{})
    habitat_text=scenes.get(habitat,str(habitat or "abstract microhabitat").replace("_"," "))
    habitat_text=re.split(r"(?i)\b(?:(?:a )?wide (?:fictional )?(?:scientific-inspired )?(?:microscopic )?(?:landscape(?: art)?|composition|environment|optical field of view)|open space for the interface|no organisms?|unoccupied scene|no characters)\b",habitat_text,maxsplit=1)[0].strip(" .;,")
    from .anatomy import facts as anatomy_facts
    facts_=anatomy_facts(b)
    phase=facts_.get("age_phase_name") or facts_.get("age_phase") or b.get("development_phase") or "developed form"
    phase={"young_adult":"early form","adult":"developed form","mature":"established form"}.get(phase,str(phase).replace("_"," "))
    identity={"subject_kind":"fictional_microform","biological_group":profile.get("name",fid),"faction_id":fid,
              "taxon_id":sub.get("taxon_id"),"taxon_name":sub.get("taxon_name",sub["name"]),"variant":sub["name"],"subtype":sub["id"],
              "form":b.get("form"),"anatomy_id":sub.get("anatomy_id"),"size_id":sub.get("size_id"),"movement_ids":sub.get("movement_ids",[]),
              "habitat_ids":habitats,"habitat_id":habitat,"habitat_description":habitat_text,"development_phase":phase,
              "envelope_type":sub.get("envelope_type"),"energy_economy":sub.get("energy_economy")}
    traits={k:value for k,value in v["traits"].items() if k in TRAITS}
    anatomy=sub.get("visual",{}).get("anatomy") or sub.get("portrait_hint") or sub["name"]
    # Optional layer-specific appearance is descriptive only, no real biology.
    d={}
    for _,layer in layers:
        for field in ("structures","surface","transparency","membrane","interior","motion"):
            if layer.get(field):d[field]=layer[field]
    return identity,v,traits,anatomy,d

def render(b):
    f,v,traits,anatomy,d=context(b)
    parts=[]
    def add(label,value):
        if value:parts.append({"label":label,"text":str(value).strip().rstrip(".")+"."})
    # A fictional nickname is metadata, never a visual noun. “Rose Cluster”
    # describes a cell colony's optical tint; feeding that literal name into
    # the prompt generated flowers. Anatomy already includes the exact group
    # and subtype's authored shape, boundaries and optical colour.
    add("Exact fictional morphology",f"{MARKER} {anatomy}")
    for k,value in d.items():add(k.replace("_"," ").title(),value)
    if traits:
        add("Individual optical features","The individual has "+"; ".join(traits.values()))
    variant=str(f.get("form") or "")
    add("Optical focus","Use gentle transmitted light and soft optical focus while preserving the complete morphology" if "Diffuse" in variant else "Keep the complete microscopic morphology in clear optical focus")
    # Evolution visual cues are authored decorative motifs only, voluntarily rendered.
    from .content import read as content_read
    mutation_cfg=content_read("development",{}).get("evolution",{})
    paths=mutation_cfg.get("paths",[])
    if isinstance(paths,dict):paths=[{"id":k,**x} for k,x in paths.items()]
    active=b.get("evolution",{})
    if isinstance(active,dict):
        nodes=active.get("nodes",[])
        motifs=[]
        for path in paths:
            if path.get("id")!=active.get("path"):continue
            for node in path.get("nodes",[]):
                if node.get("id") in nodes and isinstance(node.get("visual_hint"),str):motifs.append(node["visual_hint"])
        if motifs:add("Optional evolved optical accents","Subtle variation in natural pigment and refractive edge contrast marks the evolved game form, while its precise biological outline and appendage count remain unchanged")
    add("Microscopic environment",f["habitat_description"])
    add("Composition","Frame one complete microscopic subject or coherent colony in a square optical field of view, suspended in liquid with subtle depth and delicate, naturally refracted light. Leave breathing room around intact cell boundaries and diagnostic visible structures")
    add("Morphology priority","This fictional biological-looking subject is depicted as a faceless microscopic life form or the specifically described inert particle, with only its natural cellular or particle anatomy, optical shading and watery surroundings")
    content=" ".join(x["text"] for x in parts)
    if len(content)>16000:raise ValueError("Microform portrait is too long")
    v["subject"]={**f}
    v["traits"]=traits
    return {"content":content,"original_content":content,"subject":f,"visual_definition":v,"subject_parts":parts}

def facts(b,include_traits=True):
    from .names import choose_name
    f,_,traits,anatomy,d=context(b)
    return {**f,**(b.get("assigned_name") or choose_name(b)),"visible_morphology":anatomy,
            "fictional_optical_features":{**d,**traits},"gameplay_only":True}

def local_identity(b,language="en"):
    from .names import choose_name,name_text
    f,_,traits,anatomy,_=context(b)
    pair=b.get("assigned_name") or choose_name(b);name=name_text(pair)
    desc=f"{name}: {f['variant']}. {anatomy.strip().rstrip(chr(46))}."
    messages={
        "de":("Ein fiktionales mikrooptisches Profil.","Dieses Exemplar erscheint als eigenständige Form in einer imaginären Mikrowelt. Schimmer und Kontur verleihen ihm eine charakteristische Präsenz.","Das Gleichgewicht im fiktiven Lebensraum erhalten."),
        "fr":("Profil microscopique fictif.","Cette forme imaginaire possède une silhouette et une lueur distinctes dans son univers miniature.","Préserver l’équilibre du milieu fictif."),
        "es":("Perfil microscópico ficticio.","Esta forma imaginaria tiene un contorno y un brillo particulares en su mundo diminuto.","Mantener el equilibrio del hábitat ficticio."),
        "it":("Profilo microscopico immaginario.","Questa forma immaginaria ha una sagoma e un bagliore distintivi nel suo piccolo mondo.","Preservare l’equilibrio dell’ambiente immaginario."),
        "pt":("Perfil microscópico fictício.","Esta forma imaginária possui um contorno e um brilho distintos em seu mundo diminuto.","Preservar o equilíbrio do habitat fictício."),
        "pl":("Fikcyjny profil mikroskopowy.","Ta wyobrażona forma ma charakterystyczny kontur i blask w miniaturowym świecie.","Zachować równowagę fikcyjnego środowiska."),
        "nl":("Fictief microscopisch profiel.","Deze denkbeeldige vorm heeft een kenmerkende contour en gloed in zijn kleine wereld.","Behoud het evenwicht van de fictieve leefomgeving."),
        "en":("Fictional microscopic profile.","A distinct outline and shimmering optical details distinguish this imaginary specimen within its miniature world.","Maintain balance in the fictional habitat.")
    }
    label,story,motive=messages.get(language,messages["en"])
    if language!="en":desc=f"{name}: {f['variant']}. {label}"
    else:desc+=" "+"; ".join(traits.values())
    return {**pair,"alias":"","description":desc[:1000],"personality":label,"biography":story,"motivation":motive,"quote":"","specialization_tags":[]}

# Only abstract fictional visual/ecosystem observations; reject procedural or
# human claims and restrict names, morphology and stats to fixed local facts.
_FORBIDDEN=re.compile(r"(?i)\b(?:human(?:oid)?|anthropomorphic|face|eyes?|mouth|arms?|weapons?|armor|armour|clothes|clothing|profession|occupation|soldier|warrior|king|queen|laboratory|experiment|protocol|recipe|culture|cultivat\w*|incubat\w*|inoculat\w*|engineer\w*|genes?|genetic\w*|dna|rna|sequence|pathogen\w*|infection|infect\w*|disease|virulence|transmiss\w*|host|dose|temperature|ph|grow\s+at|select\s+for|steps?|minutes?|hours?|degrees?|mensch\w*|waffe\w*|zücht\w*|krankheit\w*|infektion\w*|genet\w*)\b")
def validate_description(prose):
    if _FORBIDDEN.search(prose) or re.search(r"[<>]|https?://",prose):raise ValueError("Microform narrative must be non-procedural, fictional and descriptive")
    return prose

def validate_identity(b,identity,language="en"):
    expected=local_identity(b,language)
    prose=" ".join(str(identity.get(k,"")) for k in ("biography","motivation"))
    from .names import name_text
    clean=prose.replace(name_text(expected),"")
    if _FORBIDDEN.search(clean) or re.search(r"\d|[<>]|https?://",clean):raise ValueError("Microform narrative must be non-procedural, fictional and descriptive")
    # Require exact local identity; another named phenotype is not authoritative.
    allowed=context(b)[0]["variant"].casefold()
    for profile in read("species",{}).values():
        for variant in profile.get("subtypes",[]):
            name=variant["name"]
            if name.casefold()!=allowed and re.search(rf"(?i)\b{re.escape(name)}\b",prose):raise ValueError("Incompatible fictional morphology in narrative")
    return {**identity,**{k:expected[k] for k in ("first_name","last_name","description","personality","quote","specialization_tags","alias")}}
