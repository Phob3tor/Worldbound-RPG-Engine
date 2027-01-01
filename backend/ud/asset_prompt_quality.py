"""Visual-only normalization for the shipped Creative Freedom asset templates.

This code never edits user style overrides, custom workflow graphs, identity
facts, generation metadata, media IDs, stable asset keys or saved images.
"""
from __future__ import annotations
import re
from .content import read,current_pack

def enabled():
    # The twenty-one bundled worlds declare their updated setting context.
    # User content packs retaining their own templates are intentionally left alone.
    return bool(read("generation",{}).get("character_context")) and not current_pack()

_MARKER=re.compile(r"\b(?:WORLD­?BOUND|UNDERWORLD) (?:GEAR ITEM|ASSET ICON|LOCATION BACKGROUND|ARTIFACT PORTRAIT|SETTLEMENT BUILDING|VEHICLE PORTRAIT)\.\s*",re.I)
_SPLIT=re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")
_GENERIC_COMPOSITION=re.compile(r"^(?:center(?:ed| the specified| the complete)|show (?:the |one )?centered|entire (?:single )?object |strict centered|neutral medium.gray |full margins|use soft even lighting|keep the .*? silhouette (?:centered|readable)|wide landscape composition)",re.I)

def clauses(value):
    """Preserve authored subject nouns while removing exact repetitions."""
    text=_MARKER.sub("",str(value or "")).strip()
    if not text:return []
    found=[];seen=set()
    for x in _SPLIT.split(text):
        x=x.strip(" .;")
        if not x:continue
        k=re.sub(r"\s+"," ",x).casefold()
        if k not in seen:seen.add(k);found.append(x)
    return found

def detail(value, *, trim_framing=False):
    result=[]
    for clause in clauses(value):
        if trim_framing and _GENERIC_COMPOSITION.search(clause):continue
        if not clause[0].isupper():
            # A fragment is still correctly embedded in a natural sentence.
            clause="The visual motif features "+clause
        result.append(clause.rstrip(". "))
    return ". ".join(result)

def item_values(payload):
    if not enabled():return dict(payload)
    values=dict(payload)
    visual=detail(values.get("visual",""),trim_framing=True)
    # Catalog-specific shape is authoritative. Broad category exemplars often
    # list mutually exclusive alternatives (a coat OR armor OR a bag), which
    # led to additional objects and contradictory materials.
    original_category=str(values.get("category_prompt","")).strip()
    category=detail(original_category,trim_framing=True)
    if not visual or visual.strip().casefold()==str(values.get("slot","")).replace("_"," ").casefold():
        visual=category or "The object follows the visible design of the specified inventory slot"
        category=""
    # Retain genuine category-specific shape cues (e.g. the antique spear's
    # shaft and head), while skipping repeated boilerplate and general
    # composition prompts that could introduce a second example object.
    if visual:
        values["visual"]=visual
        precise=category and not re.search(r"(?i)\b(?:background|backdrop|other props|no extra objects|single original fictional|symbolic emblem|inventory object)\b",original_category)
        values["category_prompt"]=(category.rstrip(".")+". ") if precise else ""
    return values

# Prompts show only abstract visual gameplay symbols. Actual effects are not
# technical instructions or numeric tooltip text. Use a compact dominant motif
# when the existing authored description is generic; never override a precise
# authored symbol (e.g. a laurel leaf or defined species anatomy).
EFFECT_MOTIFS={
 "heal":"an open curved outline with a small bright centre, suggesting renewal",
 "heal_percent":"an open curved outline with a small bright centre, suggesting renewal",
 "shield":"a solid protective semicircle enclosing one small bright centre",
 "damage":"a single stylized expanding impact star or curved energy stroke",
 "damage_percent":"a single stylized expanding impact star or curved energy stroke",
 "resource":"a compact circular reserve symbol with a luminous crescent",
 "resource_drain":"a diminishing crescent inside a simple open ring",
 "cleanse":"one open bright ring with a fading outer arc",
 "dispel":"one interrupted ring with an open central gap",
 "summon":"one smaller silhouette emerging inside a larger ring",
 "resurrect":"one rising oval above a softly lit baseline",
 "status":"one distinct concentric geometric mark conveying a temporary condition",
 "passive_mod":"one steady nested emblem suggesting a lasting effect",
 "turn_meter":"one curved arrow around a central dot",
 "guard":"one protective curve cradling a small interior point"
}
_STATUS_MOTIFS={
 "bleeding":"one small muted red droplet emblem without a wound",
 "burning":"a single warm flame-shaped emblem",
 "poisoned":"one abstract green droplet in an angular outline",
 "frozen":"a small pale angular frost emblem",
 "stunned":"a bold broken ring with a small star at its gap",
 "silenced":"a muted wave symbol that ends in a straight line",
 "guarded":"a broad rounded protective outline",
 "shielded":"a bright solid arc surrounding a contrasting point",
 "exposed":"an open ring with one clearly visible gap",
 "marked":"one contrasting central diamond within a thin ring",
 "slowed":"a rounded falling arc with short trailing marks",
 "haste":"a compact pair of forward-pointing rounded chevrons",
 "inspired":"a bright rising star above a curved underline",
 "weakened":"a faded downward-facing crescent",
 "regenerating":"a bright open circular renewal emblem",
 "focused":"a small sharply defined centre between two concentric circles",
 "overheated":"a warm amber radiating arc",
 "signal_disrupted":"an interrupted abstract wave with a single gap",
 "off_air":"a dim circle crossed by a short horizontal shape",
 "stage_fright":"a small inward-folding crescent beneath a narrow arch"
}
def ability_description(ability, authored):
    if not enabled():return authored
    effects=ability.get("effects",[])
    chosen=next((str(e.get("op")) for e in effects if e.get("op")!="status" and e.get("op") in EFFECT_MOTIFS),None) or next((str(e.get("op")) for e in effects if e.get("op") in EFFECT_MOTIFS),None)
    motif=EFFECT_MOTIFS.get(chosen)
    text=detail(authored,trim_framing=True)
    if motif:text=(text+". " if text else "")+"If consistent with the named design, integrate the effect motif into this same emblem: "+motif
    return text.rstrip(". ")

def status_description(st,authored):
    if not enabled():return authored
    motif=_STATUS_MOTIFS.get(st.get("id"))
    if not motif:motif="one compact open dark-edged shape indicating a temporary hindrance" if st.get("kind")=="negative" else "one compact bright centered mark indicating a beneficial condition"
    text=detail(authored,trim_framing=True)
    return (text+". " if text else "")+"Make this single emblem convey the condition through "+motif

def background_values(scene,description,label):
    if not enabled():return scene,description
    scene=detail(scene)
    description=detail(description)
    seen={x.casefold() for x in clauses(scene)}
    unique=[x for x in clauses(description) if x.casefold() not in seen]
    return (scene,". ".join(unique) or "a quiet atmospheric view of the specified location")

def final_text(text):
    if not enabled():return text
    value=re.sub(r"\s*\.\s*\.(?:\s*\.)*",".",str(text))
    # A description from a catalog is often already punctuated. Keep all
    # semantic clauses and normalize only duplicated terminal punctuation.
    return re.sub(r"\s{2,}"," ",value).strip()
