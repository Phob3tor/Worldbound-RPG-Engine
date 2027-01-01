"""Reproducible animal visuals. Run after core and world authoring.

The core owns taxon/mechanical definitions. This script augments visual-only
appearance pools; preserves all gameplay fields and shared asset metadata.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/"modules/wild-dominion"
META=ROOT/"scripts/wild_world_data/catalog.json"
def load(path,default=None):return json.loads(path.read_text()) if path.exists() else default
def save(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
def weighted(*values):return [{"value":x,"weight":1} for x in dict.fromkeys(values) if x]
HABITATS={"savanna":"Open golden savanna with acacias and soft distance","tropical_rainforest":"Layered tropical forest with humid leafy understory","tundra":"Open tundra with low vegetation and soft northern light","desert":"Dry natural desert with sand, rock and sparse shrubs","deciduous_forest":"Temperate broadleaf woodland with leaf litter and filtered light","coniferous_forest":"Quiet evergreen forest with pine needles and moss","mountains":"Rocky mountain habitat with Alpine slopes","marsh":"Natural reedbeds and still shallow wetlands","river":"Fresh natural stream or river with vegetated banks","grassland":"Expansive meadow and native grasses","coast":"Natural shore with tidal pools, gravel or sand","caves":"Natural dim cave entrance with stone and sheltered ground"}
TRAITS=["coat_color","coat_pattern","plumage","scale_color","skin_color","surface_detail","eye_color","body_condition","natural_pose","individual_mark"]
global_appearance={k:weighted("none") for k in TRAITS}
global_appearance.update(personality=weighted("curious","cautious","alert","playful","social","solitary","persistent","calm","observant","energetic","territorial","adaptable"),
                         origin=weighted(*HABITATS),motivation=weighted("Explore familiar surroundings","Find secure resting places","Seek nourishment","Remain alert to changing surroundings"))
save(MODULE/"content/appearance.json",global_appearance)

def pose(anatomy,habs,movements):
    if anatomy=="avian":
        return weighted("natural perched stance, folded wings and visible feet","natural alert standing pose, folded wings","natural resting posture, complete avian silhouette") if "fly" in movements else weighted("natural standing bird posture, wings folded","natural walking bird gait","natural resting bird posture")
    if anatomy=="serpentine":return weighted("loosely coiled natural posture, continuous body visible","natural extended body along the ground, distinct head visible","natural relaxed S-shaped body posture")
    if anatomy in ("insectoid","arachnid","multi_legged"):return weighted("natural stance supported by its actual appendages","natural slow locomotion, intact limbs visible","natural resting posture, whole small animal in frame")
    if anatomy=="amphibian":return weighted("natural relaxed resting posture, actual limbs visible","natural alert ground-level position near its habitat","natural low posture, body supported without anthropomorphic gesture")
    if anatomy=="semi_aquatic_quadruped":return weighted("natural posture on a bank, complete animal visible","natural relaxed posture near the waterline","natural movement through shallow water, species-appropriate body")
    if anatomy=="bipedal_animal":return weighted("natural species-appropriate stance with body balanced normally","natural resting pose supported by its actual anatomy","natural relaxed movement with intact silhouette")
    return weighted("natural alert stance on four limbs","natural walking gait, body and paws or hooves visible","natural resting posture on the ground")

# Breed palettes are biologically plausible and correspond to the written
# subtype morphology. Other species retain the authored colors explicitly;
# variation changes only marking boundaries, surface texture and individual
# body/eye appearance, not an invented coat or species.
BREED={
"Beagle":("black saddle, tan head and ears, white chest and socks","black saddle with broader white neck blaze, tan face, white chest","tricolor black tan and white with a narrower black saddle and white tail tip"),
"Jack Russell Terrier":("white coat with natural tan head patches","white coat with black and tan ear and eye patches","mostly white coat with compact tan flank markings"),
"Labrador Retriever":("solid black short dense coat","solid yellow short dense coat","solid chocolate brown short dense coat"),
"Golden Retriever":("light cream-gold coat","rich honey-gold coat","deep golden coat"),
"Border Collie":("classic black and white coat","black and white coat with narrow blaze","black white and tan tricolor coat"),
"German Shepherd":("black saddle and tan legs","dark sable gray-tan coat","black saddle and golden tan face"),
"Siberian Husky":("gray and white double coat","black and white double coat","light silvery gray and white double coat"),
"Dalmatian":("white coat with irregular black spots","white coat with smaller scattered black spots","white coat with broad clusters of natural black spots"),
"Dachshund":("black and tan coat","rich red coat","dark chocolate and tan coat"),
"Domestic Cat":("brown mackerel tabby coat","solid black coat","gray tabby coat","natural orange tabby coat"),
"Maine Coon":("brown tabby longhair coat","silver tabby longhair coat","black and white longhair coat"),
"British Shorthair":("blue-gray dense coat","cream dense short coat","blue-gray coat with subtle tonal highlights"),
"Persian":("white long dense coat","cream long dense coat","silver-gray long dense coat"),
}
# Natural sexual dimorphism is resolved before FLUX. The unknown-sex
# representation omits the sex-specific structure rather than inventing one.
SEX={
"Lion":("Tawny male lion, powerful four paws, natural full mane around head and neck","Tawny female lioness, powerful four paws, smooth short head and neck fur","Tawny lion with powerful four paws and natural feline proportions"),
"Mallard":("Male mallard drake, green head, yellow bill, gray body, natural duck wings and webbed feet","Female mallard hen, mottled brown feathers, orange-brown bill, natural duck wings and webbed feet","Naturally proportioned mallard duck, webbed feet and folded wings"),
"Impala":("Slender reddish male impala, white belly, dark rump markings and curved lyre horns","Slender reddish female impala, white belly, dark rump markings and smooth hornless forehead","Slender reddish impala with white belly and dark rump markings"),
"Greater Kudu":("Tall gray-brown male greater kudu, thin white flank stripes and long spiral horns","Tall gray-brown female greater kudu, thin white flank stripes and smooth forehead","Tall gray-brown greater kudu with thin white flank stripes"),
"Saiga":("Male saiga with unusual large downward-curved flexible nose, tan coat and translucent horns","Female saiga with unusual large downward-curved flexible nose, tan coat and smooth hornless forehead","Saiga with flexible downward-curved nose and tan coat"),
"Red Deer":("Male red deer, reddish-brown coat, elongated limbs and branching antlers","Female red deer hind, reddish-brown coat, elongated limbs and gentle smooth forehead","Red deer with reddish-brown coat and elongated limbs"),
"Moose":("Bull moose, tall dark long-legged deer, long overhanging muzzle and broad palmate antlers","Cow moose, tall dark long-legged deer, long overhanging muzzle and smooth forehead","Moose, tall dark long-legged deer and long overhanging muzzle"),
"Roe Deer":("Male roe deer buck, reddish-brown coat, white rump and short antlers","Female roe deer doe, reddish-brown coat, white rump and smooth forehead","Small reddish-brown roe deer with white rump"),
"Javan Rhinoceros":("Large gray male Javan rhinoceros, skin folds and single short horn","Large gray female Javan rhinoceros with skin folds and small or inconspicuous nasal horn","Large gray Javan rhinoceros with distinctive skin folds and heavy natural quadruped body"),
"Mountain Gorilla":("Male mountain gorilla, dense dark fur, broad shoulders and natural prominent sagittal crest","Female mountain gorilla, dense dark fur, sturdy natural quadruped primate proportions","Mountain gorilla with dense dark fur, broad natural shoulders and knuckle-walking body"),
"Bornean Orangutan":("Male Bornean orangutan, shaggy reddish-orange fur, long arms and natural cheek pads","Female Bornean orangutan, shaggy reddish-orange fur, long arms and slender unflanged face","Bornean orangutan with shaggy reddish-orange fur and long arms"),
"Sumatran Orangutan":("Male Sumatran orangutan, long reddish fur, long arms and natural cheek pads and beard","Female Sumatran orangutan, long reddish fur, long arms and narrow unflanged face","Sumatran orangutan with long reddish fur and long arms"),
"Hamadryas Baboon":("Male hamadryas baboon, elongated muzzle and silvery shoulder mantle over gray fur","Female hamadryas baboon, elongated muzzle and brown-gray short natural fur","Hamadryas baboon with elongated muzzle and gray-brown fur"),
"Gelada":("Male gelada, shaggy brown primate with exposed red hourglass chest patch and natural long shoulder mane","Female gelada, brown primate with exposed red hourglass chest patch and shorter natural coat","Gelada with brown fur and exposed red hourglass chest patch"),
"Black Howler Monkey":("Black-furred male black howler monkey, rounded muzzle and long prehensile tail","Tawny-furred female black howler monkey, rounded muzzle and long prehensile tail","Black howler monkey with rounded muzzle and long prehensile tail"),
"Visayan Warty Pig":("Male Visayan warty pig, compact dark body, facial warts and natural long coarse crest","Female Visayan warty pig, compact dark body and coarse natural coat","Compact dark Visayan warty pig with natural facial structures"),
"North Sulawesi Babirusa":("Male North Sulawesi babirusa, sparse gray skin, long upward-curved upper tusks and slender legs","Female North Sulawesi babirusa, sparse gray skin and slender legs, reduced natural tusks","North Sulawesi babirusa with sparse gray skin and slender legs"),
"European Stag Beetle":("Male European stag beetle, glossy dark beetle exoskeleton with prominent antler-like mandibles","Female European stag beetle, glossy dark exoskeleton with smaller natural mandibles","European stag beetle with glossy dark exoskeleton and six intact legs"),
"Hercules Beetle":("Male Hercules beetle, robust olive-black exoskeleton with naturally curved long horn structures","Female Hercules beetle, robust olive-black rounded exoskeleton with natural smooth head","Hercules beetle with robust olive-black exoskeleton and six intact legs"),
"Great Crested Newt":("Male great crested newt, dark warty back, orange patterned belly and seasonal natural jagged dorsal crest","Female great crested newt, dark warty back, orange patterned belly and smooth dorsal silhouette","Great crested newt with dark warty back and orange patterned belly"),
}
def enrich():
    path=MODULE/"content/species.json"
    if not path.exists():return False
    data=load(path)
    rows={r[1]:r for line in (ROOT/"scripts/wild_animals.tsv").read_text().splitlines() if line.strip() for r in [line.split("|")]}
    sex_visuals={}
    for gid,profile in data.items():
        profile["portrait_pool_subtypes"]=True;profile["portrait_pool_legacy"]=False;profile["portrait_pool_forms"]=True
        profile.setdefault("visual",{}).update(nonhumanoid=True,anatomy="One intact naturally proportioned individual animal; unadorned natural body with exact species-specific physical structures.")
        profile["visual"]["omit_traits"]=[x for x in profile["visual"].get("omit_traits",[]) if x not in TRAITS]
        for sub in profile.get("subtypes",[]):
            row=rows.get(sub["name"])
            if not row:raise ValueError("Missing visual taxonomy: "+sub["name"])
            group,name,de,scientific,kind,anatomy,size,movement,habitat,phrase,tags=row
            if name in SEX:sex_visuals[sub["id"]]=dict(zip(("male","female","unspecified"),SEX[name]))
            vis=sub.setdefault("visual",{})
            vis.update(nonhumanoid=True,composition="Square centered natural animal image, complete species-specific anatomy and silhouette legible, habitat context and no cropped distinctive features")
            vis.setdefault("anatomy",phrase)
            # Authored form anatomy is maintained. Restrict additional pools
            # to actual skin/fur/feather/scale features; no hairdressers or clothes.
            fields={}
            first=phrase.split(",")[0].strip()
            if anatomy=="avian":fields["plumage"]=weighted(first,"species-typical plumage with fine individual feather edge variation")
            elif anatomy in ("serpentine",) or group=="scaled_predators":fields["scale_color"]=weighted(first,"species-typical scale colors with natural tonal variation")
            elif anatomy=="amphibian":fields["skin_color"]=weighted(first,"species-typical skin coloration with subtle individual tonal variation")
            elif anatomy in ("insectoid","arachnid","multi_legged") or any(w in phrase.lower() for w in ("bony bands","quills","spines","thick hide","wrinkled skin","bare skin")):
                fields["surface_detail"]=weighted(first,"natural species-typical surface structure and small individual texture differences")
            else:
                fields["coat_color"]=weighted(*BREED.get(name,(first,"species-typical natural coat colors as specified in the anatomy")))
                fields["coat_pattern"]=weighted("naturally distributed species-typical markings","subtle individual variation within the normal markings and coloration","individual coat tones within the specified natural appearance")
            fields["eye_color"]=weighted("natural species-typical eye coloration","subtle natural variation in species-typical eye coloration")
            if name in ("Beagle","Jack Russell Terrier","Labrador Retriever","Golden Retriever","German Shepherd"):fields["eye_color"]=weighted("dark brown eyes","warm medium brown eyes")
            fields["body_condition"]=weighted("healthy natural proportions, typical body condition","slightly leaner but healthy natural build within species norms","slightly fuller healthy natural build within species norms")
            fields["natural_pose"]=pose(anatomy,habitat.split(","),movement.split(","))
            fields["individual_mark"]=weighted("subtle asymmetry in natural markings or texture","recognizable individual natural facial expression","fine differences in natural surface detail")
            sub.setdefault("appearance",{}).update(fields)
            for form in sub.get("forms",[]):
                f=form["value"];alert="alert" in f.casefold();relaxed="relax" in f.casefold()
                options=fields["natural_pose"]
                if alert:options=[x for x in options if not any(w in x["value"] for w in ("resting","relaxed"))]
                if relaxed:options=[x for x in options if any(w in x["value"] for w in ("resting","relaxed"))]
                if not options:options=weighted("natural alert species-specific posture" if alert else "natural relaxed species-specific posture")
                sub.setdefault("form_overrides",{}).setdefault(f,{})["natural_pose"]=options
    save(path,data)
    pp=MODULE/"prompts/prompts.json";current=load(pp,{});current["sex_anatomy"]=sex_visuals;save(pp,current)
    return True

scenes=load(META,{}).get("scenes",{})
if not scenes:scenes={k:v for k,v in HABITATS.items()}
catalog={
"scenes":scenes,"token_art":{id:[name+" Discovery","Single centered stylized amber or stone animal-track emblem, "+str(i)+" ring motifs, neutral medium gray"] for i,(id,name) in enumerate(zip(("standard","elite","rare","epic","legendary","mythic"),("Common","Elite","Rare","Epic","Legendary","Mythic")),1)},
"currency_art":{"xp":["Experience","Abstract golden leaf and concentric growth rings"],"training":["Instinct","Centered stylized paw imprint and growth rings"],"promotion":["Development","Single amber ascending leaf emblem"],"farm_marks":["Exploration marks","Single smooth stone track emblem"],"faction_credits":["Group favor","Two interlocking abstract animal tracks"]},
"material_art":{"natural_material":["Natural material","A single stylized leaf and stone natural-resource emblem"]},
"reward_headers":{"daily":["Daily trails","Calm morning meadow with dew"],"weekly":["Weekly trails","Wide forest path with soft golden light"],"achievements":["Wild achievements","Luminous open woodland vista"],"login":["Daily discovery","Quiet sunrise over natural grassland"]},
"reward_scene":"grassland","generic_default":"deciduous_forest","talent_scene":"woodland_clearing" if "woodland_clearing" in scenes else "deciduous_forest",
"login_description":"A tranquil natural scene, day $index, soft ambient light.",
"ability_description":"Single symbolic animal movement, track, claw-shaped graphic or feather motif for $name; $description. Abstract clean emblem, no literal detached body part.",
"class_description":"A single natural animal-track or stylized silhouette emblem for $name. $description. Abstract and readable.",
"status_description":"A clear abstract nature motif for $name ($kind), no literal injury.",
"faction_description":"A single stylized animal-group silhouette emblem; $theme. $description. Palette $color.",
"custom_faction_description":"A single neutral nature emblem for $name. $description. Palette $color.",
"chapter_description":"A peaceful natural habitat landscape. $story",
"shop_art":{"market":["Resource exchange","A natural woodland clearing with scattered stones, no human buildings or artifacts"],"faction":["Group exchange","Quiet open grassland and wooded edges in soft light"]},
"rarity_description":"A single polished amber or stone nature emblem for $name rank $rank.",
"species_description":"Natural intact animal silhouette or track emblem for $name. $description. No humanoid forms.",
"additional_categories":["damage","category","talent","talent-tree","talent-background","achievement","scene-mode","challenge"],
"damage_description":"A single symbolic nature motif for $name. $description",
"category_description":"A single symbolic natural adaptation emblem for $name. $description",
"talent_description":"A single stylized paw, feather, scale or other natural feature emblem for $name. $description",
"talent_tree_description":"A single nature-inspired branching instinct emblem for $name. $description",
"achievement_description":"A single abstract natural milestone emblem for $name. $description",
"fame_description":"A single neutral nature emblem for $name. $description",
"resource_description":"A single nature emblem for $name. $description",
"item_set_description":"A single symbolic natural adaptation group emblem for $name. $description",
"habitat_art":{k:[k.replace("_"," ").title(),k,v+". Broad readable natural habitat landscape; no human structures, lettering or disturbing content."] for k,v in HABITATS.items()},
}
# World metadata owns exact scene, token, resource and mode labels; the
# authored prompt templates remain explicitly natural-animal only.
world_meta=load(META,{})
for k,v in world_meta.items():
    if k!="habitat_art":catalog[k]=v
prompts={
"subject_kind":"natural_animal",
"character_portrait":"NATURAL ANIMAL STUDY. $traits. One intact animal exactly as specified, natural anatomy and posture, natural habitat, square composition.",
"portrait_traits":TRAITS,
"biography_system":"Write short naturalistic fictional animal observations, never a human-like character. Preserve the authoritative assigned name, exact animal species, scientific name if supplied, subspecies/breed, anatomical features, age phase, habitat and fixed personality. Describe only plausible animal behavior, natural abilities, survival habits, encounters with other animals and distinctive experiences in a habitat. Do not invent a species, anatomy, coat pattern, powers, new abilities, stats, size, class, rank or game events. Refer to other companions generically, not as specific other species. Never include human professions, education, political groups, speech, clothing, weapons, magical traits, graphic injury, real people or pets. Return one complete JSON object with first_name, last_name (empty for mononym), alias (empty), description, personality, biography (2-4 sentences), motivation, quote (empty), specialization_tags (empty array). No markdown.",
"biography_user":"Language: $language. Write only a brief original natural animal observation. Exact authoritative animal data follows. Never introduce human-like culture or another species identity. Character: $facts",
"local_bio":{"description":"A distinct natural animal.","biography":"This animal navigates familiar paths, explores scents and sounds and responds to other animals in its habitat.","motivation":"Find nourishment, shelter and quiet resting places.","quote":""},
"avatar_default":"One natural red fox with orange and white fur, black legs and bushy tail, calmly observing a woodland clearing.",
"profile_portrait":"NATURAL ANIMAL STUDY. $subject. One intact naturally proportioned animal, natural posture and habitat, centered square image, fine organic detail, no anthropomorphic reinterpretation.",
"item_portrait":"WORLDBOUND GEAR ITEM. One abstract natural adaptation symbol for $name. $visual. Represent the trait through a stylized intact paw print, feather graphic, scale pattern, leaf or track motif as appropriate. $category_prompt. Single clear centered symbolic icon on neutral medium gray, whole shape with wide margins, no literal detachable anatomy, no blood, injury, equipment, clothing, weapons, text or props.",
"item_system":"Describe the supplied abstract fictional natural adaptation, not a removable object, altered body part, procedure or technical equipment. Preserve exact label and visual facts. Explain plausible natural characteristics without inventing combat stats or effects. No injury, magic, weapon or human clothing. Return one JSON object: first_name Item, last_name Dossier, alias empty, description (2-3 sentences), personality Inanimate, biography Fictional catalog entry, motivation None, quote empty, specialization_tags empty array.",
"item_user":"WORLDBOUND_GEAR_DESCRIPTION. NATURAL ADAPTATION. In $language describe the abstract natural adaptation as a symbolic trait, not an object, surgical change or new power. Facts: $facts",
"relationship_system":"Describe a short naturalistic fictional shared history of two original animals, preserving exact names, taxon, habitat and relationship. Describe observation, shared paths, warning calls, mutual space or avoidance; no human dialogue, romance, occupations, factions, clothing, weapons, magic, graphic injury or invented game outcomes. Return a JSON object with first_name Shared, last_name History, alias empty, description (2-4 sentences), personality Fictional relationship, biography Fictional shared history, motivation None, quote empty, specialization_tags empty array.",
"relationship_user":"WORLDBOUND_RELATIONSHIP_STORY. Naturalistic animal observations in $language. Retain the supplied facts and relationship exactly. Context: $facts",
"icon":"WORLDBOUND ASSET ICON. A single bold original natural-world $category emblem representing $label. $description. Stylized symbolic pawprint, feather, claw-shaped pattern, scale motif, leaf or stone as appropriate; clear centered silhouette, full margins, medium gray, no literal detached anatomy, injury, weapon, lettering or other prop.",
"reward_background":"WORLDBOUND LOCATION BACKGROUND. Wide natural wilderness scene for $label. $description. Peaceful untouched habitat with open foreground for interface, no human structure, lettering, injury or character figures.",
"location_background":"WORLDBOUND LOCATION BACKGROUND. Wide natural wilderness landscape for $label. Habitat: $scene. Atmosphere: $description. Quiet open foreground, natural geology and vegetation, faithful environment; no human structures, characters, lettering or graphic content.",
"enemy_prefix":"$portrait. Natural wildlife observation; preserve every exact animal identity, body structure and physical marking.",
"enemy_fallback":"NATURAL ANIMAL STUDY. A single naturally structured animal with exact supplied identity $name, no role-based change to anatomy. Natural habitat and non-anthropomorphic posture; no costume, props, injury or lettering.",
"boss_portrait":"NATURAL ANIMAL STUDY. $label. $hint. Whole naturally proportioned animal, clear exact species markings, intact body silhouette, natural environment and posture, no graphic violence or lettering.",
"boss_hints":{"default":"exact specified natural animal, not a person or invented creature"},
"summon_portrait":"NATURAL ANIMAL STUDY. One naturally proportioned animal $label. $description. Exact intact anatomy and natural posture, complete readable silhouette, natural environment, no humanoid form or injury.",
"asset_lore_system":"Describe the supplied natural-world symbol, habitat, abstract adaptation, natural resource or animal companion accurately and concisely. Preserve exact label and description; no invented stats, abilities, species, technology, equipment, procedures or graphic content. Return one JSON object: first_name Item, last_name Dossier, alias empty, description (2-3 sentences), personality Inanimate, biography Fictional catalog entry, motivation None, quote empty, specialization_tags empty array.",
"asset_lore_user":"WORLDBOUND_ASSET_DESCRIPTION. NATURAL WORLD. Natural-world catalog observation in $language. Retain supplied facts: $facts",
"catalog":catalog}
save(MODULE/"prompts/prompts.json",prompts)
generation=load(MODULE/"content/generation.json",{}) or {}
generation.update(defaults={},workflow_profiles={},prompt_prefix="",prompt_suffix="",image_formats={"portrait":"jpeg","item":"jpeg","icon":"jpeg","background":"jpeg"},
    artstyle={"global":"wildlife-photography","item":"naturalistic-illustration","equipment":"naturalistic-illustration","material":"naturalistic-illustration","ability_icon":"naturalistic-illustration","class_icon":"naturalistic-illustration","faction_icon":"naturalistic-illustration","status_icon":"naturalistic-illustration","token":"naturalistic-illustration","currency":"naturalistic-illustration","generic_icon":"naturalistic-illustration"},
    module_cover_prompt="A panoramic natural wildlife landscape across forest and open grassland, a few intact species in separate natural silhouettes at a respectful distance, tranquil atmospheric light, no lettering or graphic interaction.",
    module_logo_prompt="One refined circular nature emblem combining a stylized paw print, leaf and mountain silhouette, dark moss green and muted gold, full margin, no lettering, no literal animal parts.",
    catalog_equipment_icons=True)
save(MODULE/"content/generation.json",generation)
if __name__=="__main__":print("Wild visual prompts and defaults authored; subtype appearance enriched:",enrich())
