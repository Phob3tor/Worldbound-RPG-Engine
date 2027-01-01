"""Reproducible fictional microform visual definitions; no biology protocols."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/"modules/microcosmos"
def load(path,default=None):return json.loads(path.read_text()) if path.exists() else default
def save(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
def weighted(*values):return [{"value":x,"weight":1} for x in dict.fromkeys(values)]
GROUPS={
"bacteria":("Compact bead, rod or curved filament silhouette as exactly authored; no face","Fine matte optical surface","Satin opacity"),
"archaea":("Distinct compact or irregular geometric envelope as authored","Layered pearly rim","Subtle opalescence"),
"viruses":("Abstract faceted particle or radial shell geometry; no biological mechanism depicted","Faceted gloss","Clear or opaque decorative facets"),
"amoeboids":("Asymmetric soft outlined shape without a central face","Smooth irregular contours","Soft translucency"),
"ciliates":("Elongated or oval silhouette with decorative fringed rim as authored","Fine luminous edge fringes","Translucent inner optical patterns"),
"flagellates":("Filament-like trailing optical accents only as specified by morphology","Smooth luminous surface","Layered translucent accents"),
"microfungi":("Authored clustered bead or filament-like outline","Soft textured decorative envelope","Pearlescent tint"),
"microalgae":("Distinct jewel-like oval, disk or patterned body as authored","Luminous smooth facets","Clear jade-like highlights"),
"diatoms":("Precise patterned geometric shell and repeating decorative lattice","Glassy etched pattern","Silica-inspired translucence"),
"cyanobacteria":("Beaded chain or curved filament silhouette as authored","Smooth separate repeating rounded units","Turquoise optical glow"),
"immune_cells":("One fictional rounded or irregular translucent form with abstract internal pattern","Soft luminous outer rim","Diffuse semitransparency"),
"bacteriophages":("Imaginary geometrical head and thin stylized trailing appendages as authored, no functional mechanism","Facet-like smooth material","Pearlescent reflective tint"),
"spore_forms":("Distinct sealed bead-like or layered shell silhouette as authored","Fine embossed envelope","Opaque or pearlescent accents"),
"microfauna":("Intact naturalistic tiny fictional animal-like silhouette and authored appendages; no human expression","Fine organic textures","Soft translucent edge"),
"colonial_organisms":("One coherent cluster of repeated abstract forms as authored","Layered contiguous surfaces","Subtle translucence across units"),
"symbiotic_collectives":("One distinct coordinated abstract cluster, authored contrasting shapes","Contrasting optical textures","Interwoven luminous accents"),
}
HABITATS={"freshwater_droplet":"Clear suspended droplets and curved refracted light","deep_ocean_microzone":"Deep indigo optical field with faint distant glints","sunlit_pond":"Golden-green luminous suspended reflections","soil_network":"Abstract maze of translucent mineral fragments","moss_habitat":"Soft emerald miniature textures","mineral_surface":"Patterned crystalline facets and subtle reflections","organic_detritus":"Warm amber abstract fragments","floating_biofilm":"Layered shimmering surface patterns","ice_crystal_pocket":"Silver-blue crystalline optical geometry","thermal_microzone":"Amber waves of abstract luminous texture","saline_basin":"Pale mineral mosaic and soft turquoise accents","sediment_layer":"Muted layered grains and quiet shadow"}
TRAITS=["surface_color","surface_texture","optical_pattern","translucency","inner_pattern"]
appearance={k:weighted("none") for k in TRAITS}
appearance.update(personality=weighted("distinct optical pattern","quiet optical form","shimmering form"),origin=weighted(*HABITATS),motivation=weighted("Maintain balance in the imaginary habitat"))
save(MODULE/"content/appearance.json",appearance)
# These are color and surface design pools, not real organism properties.
species=load(MODULE/"content/species.json",{})
for gid,profile in species.items():
    group=GROUPS.get(gid,("Exact authored fictional biological silhouette","Fine optical texture","Decorative translucency"))
    profile.update(portrait_pool_subtypes=True,portrait_pool_forms=True,portrait_pool_legacy=False,gender_weights={"nonbinary":1})
    profile.setdefault("visual",{}).update(nonhumanoid=True,genderless=True,anatomy=group[0])
    for i,sub in enumerate(profile.get("subtypes",[])):
        vis=sub.setdefault("visual",{});vis.update(nonhumanoid=True,genderless=True,surface=group[1],transparency=group[2])
        sub["gender_weights"]={"nonbinary":1}
        authored=vis.get("anatomy",sub.get("portrait_hint",""))
        color_words=re.findall(r"(?i)\b(?:turquoise|pale|amber|gold|golden|blue|violet|green|pink|crimson|silver|white|ivory|indigo|ochre|cyan|charcoal|copper|jade|beige|pearl|gray|grey|orange|lavender|moss|purple|red|iridescent)\b",authored)
        color=", ".join(dict.fromkeys(color_words)) or "authored optical tones"
        light=authored.lower()
        optical="Preserve authored translucence" if any(k in light for k in ("translucent","transparent","glass","clear")) else "Preserve authored opaque or matte optical material" if any(k in light for k in ("opaque","matte","charcoal")) else "Preserve the authored optical material"
        surface="Preserve glossy or pearlescent authored material" if any(k in light for k in ("gloss","pearl","glass","opal")) else "Preserve authored surface texture and contour"
        vis["surface"]=surface;vis["transparency"]=optical
        fields={"surface_color":weighted(color+" with subtle same-hue highlight",color+" with softly graduated tonal contrast",color+" with delicate luminous rim"),"surface_texture":weighted(surface,"Fine irregular optical highlights without changing the original texture"),"optical_pattern":weighted("subtle gradient of light","small distributed gleaming points","faint decorative tonal variation"),"translucency":weighted(optical),"inner_pattern":weighted("Subtle shading of authored abstract interior motif","Diffuse decorative internal glow without extra structures","Subtle interior tonal variation retaining the exact pattern")}
        sub.setdefault("appearance",{}).update(fields)
if species:save(MODULE/"content/species.json",species)
# Base required catalog fields; exact module content metadata merged on rerun.
scenes=dict(HABITATS)
catalog={
"scenes":scenes,"token_art":{id:[name+" Discovery","Single centered fictional sample capsule emblem, "+str(i)+" ring motifs, neutral medium gray"] for i,(id,name) in enumerate(zip(("standard","elite","rare","epic","legendary","mythic"),("Common","Elite","Rare","Epic","Legendary","Mythic")),1)},
"currency_art":{"xp":["Experience","Luminous concentric rings"],"training":["Development","Radiant nested oval glyph"],"promotion":["Ascension","Ascending translucent diamond"],"farm_marks":["Exploration marks","Tiny circular glimmer emblem"],"faction_credits":["Group favor","Interlocking luminous rings"]},
"material_art":{"micro_material":["Micro material","Single abstract shimmering grain emblem"]},
"reward_headers":{k:[k.title(),"Luminous miniature landscape, optical depths"] for k in ("daily","weekly","achievements","login")},
"reward_scene":"freshwater_droplet","generic_default":"freshwater_droplet","talent_scene":"mineral_surface",
"login_description":"Imaginary microscopic vista, day $index, soft ambient light.",
"ability_description":"Single centered abstract optical shape for $name; $description. Fictional game symbol only.",
"class_description":"A single abstract microscopic silhouette emblem for $name. $description.",
"status_description":"Single abstract glowing glyph for $name ($kind).",
"faction_description":"Single abstract microform silhouette; $theme. $description. Palette $color.",
"custom_faction_description":"Single abstract microform emblem for $name. $description. Palette $color.",
"chapter_description":"An imaginary microscopic landscape. $story",
"shop_art":{"market":["Resource exchange","Shimmering translucent abstract fragments"],"faction":["Group exchange","Interlocking luminous shapes"]},
"rarity_description":"A single polished specimen capsule glyph for $name rank $rank.",
"species_description":"Fictional non-anthropomorphic microform silhouette of $name. $description.",
"additional_categories":["damage","category","talent","talent-tree","talent-background","achievement","scene-mode","challenge","resource","summon","item-set"],
"habitat_art":{k:[k.replace("_"," ").title(),k,v+". Broad readable imaginary microscopic landscape."] for k,v in HABITATS.items()},
}
for key in ("damage","category","talent","talent_tree","achievement","fame","resource","item_set","group"):catalog[key+"_description"]="One centered luminous abstract emblem for $name. $description."
meta=load(ROOT/"scripts/micro_world_data/catalog.json",{})
catalog.update(meta)
# Generate shared badges from actual authored identity, not per-account names.
dev=load(MODULE/"content/development.json",{})
paths=dev.get("evolution",{}).get("paths",[])
if isinstance(paths,dict):paths=[{"id":k,**v} for k,v in paths.items()]
mut=[node for path in paths for node in path.get("nodes",[])]
catalog["mutation_art"]={m["id"]:{"name":m.get("name",m["id"]),"prompt":"A centered abstract luminous mutation milestone glyph; "+str(m.get("visual_hint") or m.get("description") or m["id"])[:400]+". Fictional symbolic game art only."} for m in mut if isinstance(m,dict) and m.get("id")}
colony_specs=dev.get("colonies",{}).get("specializations",[])
catalog["colony_art"]={v["id"]:{"name":v.get("name",v["id"]),"prompt":"One centered fictional colony badge, interlocking softly luminous abstract geometric motifs; "+v["id"].replace("_"," ")+", neutral medium gray and wide margins."} for v in colony_specs if isinstance(v,dict) and v.get("id")}
common="Fictional optical game imagery only, no real pathogens, biological procedures or simulated disease."
schema="Return one complete JSON object with first_name, last_name (empty for mononym), alias (empty), description, personality, biography (2-3 short sentences), motivation, quote (empty), specialization_tags (empty array). No markdown."
prompts={
"subject_kind":"fictional_microform","group_visuals":{k:v[0] for k,v in GROUPS.items()},"portrait_traits":TRAITS,
"character_portrait":"FICTIONAL MICROFORM STUDY. $traits. Exact authored shape, centered, faceless, non-anthropomorphic, imaginary optical study.",
"biography_system":"Write short imaginative descriptions of fictional, faceless microforms in a wholly abstract game world. Preserve exact assigned name, morphology, group and decorative optical traits. Describe visual silhouette, shimmer and fictional environmental balance only. Never describe real biological functions, cultivation, pathogens, genetic information, real diseases or procedures. Do not invent anatomy, stats, skills, human personality, occupation, speech or game events. "+schema,
"biography_user":"Language: $language. Describe the imaginary microform in two short, nonprocedural sentences, only decorative appearance and abstract ecosystem balance. Authoritative facts: $facts",
"local_bio":{"description":"A distinct fictional microform.","biography":"A shimmering shape in an imaginary microscopic habitat.","motivation":"Maintain imaginary habitat balance.","quote":""},
"avatar_default":"One fictional translucent oval optical form with luminous rings, no face.",
"profile_portrait":"FICTIONAL MICROFORM STUDY. $subject. Centered intact faceless abstract shape and optical shimmer, non-anthropomorphic.",
"item_portrait":"WORLDBOUND ASSET ICON. A single abstract cellular adaptation glyph for $name. $visual. $category_prompt. Centered whole symbolic optical shape on neutral medium gray. No real detachable anatomy or equipment. "+common,
"item_system":"Describe an imaginary game adaptation symbol as an optical shape only. Never suggest procedures, cultivation, genetic modifications or real functions. Preserve label, no stats. "+schema,
"item_user":"WORLDBOUND_GEAR_DESCRIPTION. FICTIONAL MICROFORM. Fictional abstract adaptation symbol in $language. Facts: $facts",
"relationship_system":"Describe abstract symbolic companionship of imaginary microforms without human behavior, real biology, technical details or procedures; retain the exact names, no invented game outcomes. "+schema,
"relationship_user":"WORLDBOUND_RELATIONSHIP_STORY. FICTIONAL MICROFORM. Fictional optical microform relationship in $language. Context: $facts",
"icon":"WORLDBOUND ASSET ICON. Single centered luminous geometric $category symbol representing $label. $description. Neutral medium gray, whole shape, full margins, no text, no faces or weapons. "+common,
"reward_background":"WORLDBOUND LOCATION BACKGROUND. Wide imaginary microscopic scene for $label. $description. Clear empty foreground, refracted highlights and abstract optical texture. "+common,
"location_background":"WORLDBOUND LOCATION BACKGROUND. Wide imaginary microscopic landscape for $label. Habitat: $scene. Atmosphere: $description. Empty foreground, refracted optical depth and layered abstract textures. "+common,
"enemy_prefix":"$portrait. Preserve exact fictional morphology and visual structures.",
"enemy_fallback":"FICTIONAL MICROFORM STUDY. A single imaginary optical form $name, no role-based change in morphology.",
"boss_portrait":"FICTIONAL MICROFORM STUDY. $label. $hint. Intact fictional shape, precise authored silhouette, abstract optical environment, no humanoid form.",
"boss_hints":{"default":"exact imaginary microform morphology"},
"summon_portrait":"FICTIONAL MICROFORM STUDY. A single imaginary optical fragment $label. $description. Distinct intact non-anthropomorphic shape, not real biology.",
"asset_lore_system":"Describe an abstract game glyph or imaginary habitat only. Preserve label and visual facts. No real pathogens, biology mechanisms, cultivation, medical information, procedures or invented stats. "+schema,
"asset_lore_user":"WORLDBOUND_ASSET_DESCRIPTION. FICTIONAL MICROFORM. Fictional visual catalog entry in $language. Facts: $facts",
"catalog":catalog}
save(MODULE/"prompts/prompts.json",prompts)
gen=load(MODULE/"content/generation.json",{})
gen.update(defaults=gen.get("defaults",{}),workflow_profiles=gen.get("workflow_profiles",{}),prompt_prefix="",prompt_suffix="",subject_kind="fictional_microform",image_formats={"portrait":"jpeg","item":"jpeg","icon":"jpeg","background":"jpeg"},artstyle={"global":"color-microscopy","item":"biological-illustration","equipment":"biological-illustration","generic_icon":"biological-illustration"},module_cover_prompt="Immersive imaginary microscopic vista with translucent forms, optical depth, turquoise and violet glimmers, pure fictional naturalistic game art, no lettering.",module_logo_prompt="One circular luminous emblem with interlocking transparent geometric shapes and nested ring, dark turquoise and violet accents, no lettering.",catalog_equipment_icons=True)
save(MODULE/"content/generation.json",gen)
