"""Reproducible genre-specific Frontier art and narrative templates."""
from pathlib import Path
import copy,json
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/"modules/dead-mans-frontier";BASE=ROOT/"modules/modern-horror"
def load(path,default=None):return json.loads(path.read_text()) if path.exists() else default
def save(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
def w(*values):return [{"value":x,"weight":1} for x in dict.fromkeys(values)]
appearance=load(BASE/"content/appearance.json")
# Ordinary adult pigments, hairstyles and traits are chosen independently of
# moral alignment, ancestry, profession, origin or organization.
appearance.update(origin=w("Mercy's End","Blackwater Crossing","Hollow Creek","Widow's Rest","Ashfall Junction","Saint Vesper's Reach","Deadlight Canyon","Crow's Hollow","Ironveil Station","Last Frontier","Pale Court Manor","Hollow Territories"),
 skin=w("very light warm complexion","light cool complexion","light olive complexion","medium golden-brown complexion","medium warm complexion","deep warm-brown complexion","deep cool-brown complexion","dark rich complexion"),
 clothes=w("weathered charcoal duster over plain cotton shirt","well-kept brown wool waistcoat and linen shirt","faded indigo work shirt and suspenders","long dusty frontier coat with plain neckcloth","dark high-collared traveling coat","cream blouse beneath weathered wool jacket","linen overshirt and muted canvas waistcoat"),
 accessory=w("none","simple watch chain","worn leather satchel","small silver brooch","plain wool neck scarf","tarnished fictional badge","weathered leather belt pouch"),
 headwear=w("none","weathered broad-brimmed felt hat","dark rounded frontier hat","plain flat cap","dusty high-crowned felt hat"),
 hairstyle=w("short neatly combed hair","wavy shoulder-length hair","braided hair","loosely tied hair","short textured hair","close-cropped hair","neatly pinned hair"),
 hair_color=w("black","dark brown","chestnut brown","auburn","warm blond","silver-gray","white"),
 facial_hair=w("none","none","short neat moustache","short full beard","well-kept sideburns","light stubble"),
 skin_detail=w("subtle natural texture","weathered texture","soft natural freckles","small healed scar"),
 cultural_symbol=w("none","plain original badge"),
 occult_marks=w("none"),horns=w("none"),wings=w("none"),fangs=w("none"),spectral_presence=w("none"),
 supernatural_traits=w("none"),
 motivation=w("Find a quiet home","Protect their community","Pay an old debt","Discover forgotten stories","See the frontier beyond the next ridge","Help travelers reach safety","Earn an honest living","Keep an important promise"),
 personality=w("warm and practical","quietly curious","resolute","wry and independent","patient and thoughtful","outgoing","cautious","optimistic","reflective","determined"))
# Keep only period-appropriate compatible properties; core group fields remain.
for key in ("armor_style","ornament","eye_patch","earrings","eyebrows","fur","body_material","ears","scales","scar"):appearance.setdefault(key,w("none"))
appearance["armor_style"]=w("none","none","weathered reinforced hide and canvas vest","decorative period coat")
appearance["ornament"]=w("none","small tarnished silver medallion","plain engraved brooch")
appearance["eye_patch"]=w("none","none","plain worn eye patch")
appearance["earrings"]=w("none","small simple metal loop")
appearance["scar"]=w("none","none","faint healed cheek scar","small healed brow scar")
for key in ("tattoo","piercing"):appearance[key]=w("none")
save(MODULE/"content/appearance.json",appearance)
# Exact subtype and form anatomy authored by core wins. Appearance overrides
# adapt ordinary details to each body plan without racial/cultural inference.
species=load(MODULE/"content/species.json",{})
for gid,profile in species.items():
    vis=profile.setdefault("visual",{})
    if gid=="humans":
        vis.update(anatomy="Naturally proportioned diverse adult human; visible natural complexion and individual facial anatomy, no required supernatural trait",nonhumanoid=False)
    if gid=="specters":
        vis.update(show_gender_presentation=True,genderless=False,clothing="Spectral late-nineteenth-century frontier garments made of translucent pale mist and reflected light, never solid opaque flesh",composition="Square pulled-back portrait with recognizable head and upper body, translucence and airy silhouette visible")
        profile.setdefault("appearance",{}).update(clothes=w("translucent suggestion of a long frontier coat dissolving into mist","translucent high-collared cloak, diffuse edges","faint ethereal silhouette of period workwear"),accessory=w("none","ghostly watch chain suggested by light"),cultural_symbol=w("none","faint spectral badge motif"))
        vis["omit_traits"]=list(dict.fromkeys([*vis.get("omit_traits",[]),"skin_detail","armor_style","ornament"]))
    elif gid=="bonebound":
        vis.update(composition="Square pulled-back portrait, complete skeletal head and visible upper-body skeletal structure; no flesh substitution, non-graphic")
        vis["omit_traits"]=list(dict.fromkeys([*vis.get("omit_traits",[]),"skin","skin_detail","face","hair_color","hair_texture","hairstyle","facial_hair","eye_shape","freckles","scar","piercing","tattoo"]))
        profile.setdefault("appearance",{}).update(clothes=w("weathered frontier coat over clearly visible skeletal contours","worn high-collared duster with skeletal neck and skull exposed","old canvas vest over visible skeletal structure"),eye_color=w("faint blue spectral light","faint amber spectral light","subtle pale violet light"))
    elif gid in ("ghouls","skinshifters","riftborn"):
        vis["composition"]="Square pulled-back portrait framing the distinctive head, shoulders, upper limbs and exact species-dependent anatomy; no generic human substitution"
    elif gid=="ashwalkers":
        vis["composition"]="Square upper-body portrait with unmistakable soot-like ash surface and subtle luminous cracks, entire distinctive head visible"
        vis["omit_traits"]=list(dict.fromkeys([*vis.get("omit_traits",[]),"skin_detail","scar"]))
    if gid in ("revenants","vampires","hollowborn","ashwalkers","cursed_ones","nightkin"):
        # Exact descriptor is authoritative; individual tones and marks stay
        # within the authored supernatural appearance, never override it with
        # an unrelated flesh color.
        vis["omit_traits"]=list(dict.fromkeys([*vis.get("omit_traits",[]),"skin","skin_detail","eye_color"]))
        profile.setdefault("appearance",{}).update(occult_marks=w("none","subtle non-graphic spectral mark","tiny faint ornamental supernatural glimmer"))
    if gid not in ("specters","bonebound") and not vis.get("nonhumanoid"):
        profile.setdefault("appearance",{}).update(headwear=appearance["headwear"],clothes=appearance["clothes"])
    if gid!="humans":
        profile["portrait_pool_subtypes"]=True;profile["portrait_pool_forms"]=False;profile["portrait_pool_legacy"]=False
    for sub in profile.get("subtypes",[]):
        sv=sub.setdefault("visual",{})
        sv.setdefault("composition",vis.get("composition","Square centered whole distinctive portrait"))
        # Retain exact form-specific anatomical directions; only embellish
        # compatible appearance and framing without changing base subtype.
        if gid in ("specters","bonebound","ashwalkers","ghouls","skinshifters","riftborn"):
            sv["omit_traits"]=list(dict.fromkeys([*sv.get("omit_traits",[]),"skin_detail","tattoo","piercing"]))
        if gid=="specters":sv["show_gender_presentation"]=True
        if gid=="bonebound":sv["omit_traits"]=list(dict.fromkeys([*sv.get("omit_traits",[]),"face","skin","eye_shape","freckles","scar","hair_color","hair_texture","hairstyle","facial_hair"]))
if species:save(MODULE/"content/species.json",species)
prompts=load(BASE/"prompts/prompts.json");catalog=copy.deepcopy(prompts["catalog"])
scene_fallback={"mercys_end":"Weathered late-nineteenth-century frontier settlement, dusty road, faded timber storefronts and distant mountains"}
catalog.update(scenes=scene_fallback,generic_default="mercys_end",reward_scene="mercys_end",talent_scene="mercys_end")
catalog.update(load(ROOT/"scripts/frontier_world_data/catalog.json",{}))
# Distinct variant scene IDs stay usable via ordinary game background options.
# They are independent generated assets and never replace the base scene.
for key,row in catalog.get("scene_variants",{}).items():
    if isinstance(row,dict):catalog["scenes"][key]=row["prompt"]
    elif isinstance(row,list) and len(row)==3:catalog["scenes"][key]=row[2]
catalog["scenes"]["wanted_poster"]=catalog.get("bounty_art",{}).get("prompt","Weathered empty sepia paper background pinned against dark wooden boards, worn edges, lantern glow, no lettering, no portrait, unobstructed center.")
catalog["scenes"]["bounty_noticeboard"]="Empty nineteenth-century fictional frontier noticeboard, parchment layers without lettering, subdued candlelight, readable center."
for key in ("ability_description","class_description","species_description","faction_description","custom_faction_description","rarity_description","status_description","chapter_description","login_description"):
    catalog[key]={"ability_description":"Centered symbolic Gothic Western ability emblem for $name; $description. Non-graphic game icon.",
    "class_description":"Centered original frontier profession emblem for $name; $description.",
    "species_description":"Centered silhouette reflecting actual fictional species $name. $description. Non-graphic.",
    "faction_description":"Centered tarnished fictional Western allegiance badge; $theme. $description. Palette $color.",
    "custom_faction_description":"Centered original frontier emblem for $name. $description. Palette $color.",
    "rarity_description":"Centered engraved fictional frontier medallion for $name rank $rank.",
    "status_description":"A clear abstract supernatural Western glyph for $name ($kind), non-graphic.",
    "chapter_description":"Wide atmospheric fictional Gothic Western landscape. $story",
    "login_description":"Quiet frontier settlement vista, day $index, atmospheric lantern light."}[key]
catalog["additional_categories"]=list(dict.fromkeys([*catalog.get("additional_categories",[]),"group","resource","summon","item-set","scene-mode","challenge"]))
for key in ("group","resource","item_set","damage","category","talent","talent_tree","achievement","fame"):
    catalog[key+"_description"]="One centered original Gothic Western symbolic emblem for $name. $description."
fs=load(MODULE/"content/frontier_systems.json",{})
PACT_SYMBOLS={"pale_watcher":"a pale halo surrounding one small reflected star","hollow_moon":"an empty silver crescent around a dark circular field","forgotten_choir":"six small luminous arches arranged as an original ornamental pattern","ashen_judge":"a stylized balanced antique scale motif with ember-colored rim","midnight_passenger":"a small spectral lantern inside an abstract railway arch","long_silence":"an unbroken dark ring surrounding a single muted point of light"}
catalog["pact_art"]={b["id"]:{"name":b["name"],"prompt":"One centered fictional tarnished-silver supernatural pact emblem; "+PACT_SYMBOLS.get(b["id"],b["name"])+". Not a face or character; no writing, no procedure."} for b in fs.get("bindings",[])}
gear=load(MODULE/"content/equipment.json",[])
if isinstance(gear,dict):gear=[{"id":k,**v} for k,v in gear.items()]
gear={r["id"]:r for r in gear if isinstance(r,dict) and r.get("id")}
gear_categories=load(MODULE/"content/gear_rules.json",{}).get("categories",{})
catalog["relic_art"]={id:{"name":row["name"],"prompt":str(gear_categories.get(gear.get(id,{}).get("category"),{}).get("icon_prompt") or ("Single complete centered original cursed frontier collectible, "+row["name"]+". Aged bronze or silver with subtle fictional spectral shimmer, neutral medium gray, no text, non-graphic."))} for id,row in fs.get("curses",{}).items()}
# All prose is original fictional lore, no procedures or numerical mechanics.
shape="Return only complete JSON with first_name, last_name, alias, description, personality, biography (2-4 sentences), motivation, quote, specialization_tags (empty array). Preserve assigned names exactly; do not generate or alter names, mechanics, stats, class, species, affiliation, appearance, morality or powers."
prompts.update(character_portrait="Square centered single adult portrait of $subject. $traits. Character class: $archetype. $supernatural. Original fictional Hollow Territories late-nineteenth-century Weird Western setting. Distinct period clothing adapted to the specified body; preserve unmistakable exact species anatomy, form, class and allegiance. Atmospheric dusty or misty scene, muted colors, non-graphic, no lettering or borders.",
 biography_system="You write original fictional character lore set in the Hollow Territories, an invented Gothic Western. Diverse adult ordinary and supernatural inhabitants share towns, railroads and roads. Retain all supplied facts and individual identity. Write original human or supernatural stories with varied everyday careers, hopes, bonds and tensions; some characters have mundane lives and do not need tragedy, curses or extraordinary trauma. Do not equate pigmentation, origin or species with morality or culture. No real-world instructions, weapon details, occult procedures or graphic content. "+shape,
 biography_user="Narrative language: $language. Write a unique fictional adult Dead Man's Frontier identity. Preserve exact assigned first_name and last_name, appearance, species and form, class, affiliation, age and any chosen supernatural bond. Not every life is tragic and no invented curse is required. Character: $facts",
 local_bio={"description":"Fictional $species $archetype from $origin, one of the $faction.","biography":"$name has traveled the roads of the Hollow Territories, finding unexpected connections along the way. A $subtype of the $faction, they follow a personal purpose as a $archetype.","motivation":"$motivation","quote":"There is always another road beyond the ridge."},
 avatar_default="An original fictional adult frontier traveler in a weathered coat and broad-brimmed hat, subtle lantern glow against a distant railway depot.",
 profile_portrait="Square profile portrait of $subject. Centered complete head and shoulders or supernatural silhouette as appropriate, original fictional Gothic Western, muted atmospheric lamplight, clear margins, no text or borders.",
 item_portrait="WORLDBOUND GEAR ITEM. One original fictional frontier collectible $name. $visual. $category_prompt. Single centered complete object on uniform medium gray, balanced margins, 70 percent silhouette scale, subtle antique material or supernatural shimmer. Non-graphic, no figures, props, floor line, lettering or border.",
 item_system="Write original fictional flavor text for an invented Gothic Western collectible, preserving name and exact supplied facts. Describe the object's appearance, history or reputation; never provide real-world procedures, construction advice or technical instructions. Do not invent numerical stats or alter game effects. Return complete JSON using first_name Item, last_name Dossier, alias empty, description (2-3 sentences), personality Inanimate, biography Fictional catalog entry, motivation None, quote empty, specialization_tags [].",
 item_user="WORLDBOUND_GEAR_DESCRIPTION. Dead Man's Frontier fictional collectible in $language. Preserve label and visual facts. Item: $facts",
 relationship_system="Write an original, atmospheric fictional shared story of adults in the Hollow Territories, retaining assigned names, relationship, roles and facts. No invented outcomes, numerical stats or real-world instructions. Return JSON first_name Shared, last_name History, alias empty, description (2-4 sentences), personality Fictional relationship, biography Fictional shared history, motivation Develop their story, quote empty, specialization_tags [].",
 relationship_user="WORLDBOUND_RELATIONSHIP_STORY. Original Gothic Western tale in $language. Context: $facts",
 icon="WORLDBOUND ASSET ICON. One complete centered fictional Gothic Western $category emblem representing $label. $description. Tarnished metal, subtle supernatural glint, readable silhouette, balanced broad margins, medium gray, no people, lettering, floor line or border.",
 reward_background="WORLDBOUND LOCATION BACKGROUND. Wide atmospheric fictional frontier reward scene for $label. $description. Empty center and foreground for interface, subdued sepia and lantern highlights, no lettering, people or logos.",
 location_background="WORLDBOUND LOCATION BACKGROUND. Wide atmospheric original Gothic Western location for $label. Place: $scene. Mood: $description. Distinct period-inspired architecture and empty unobstructed game foreground, exact time-of-day or weather as specified. No people, portraits, lettering or graphic content.",
 enemy_prefix="WORLDBOUND ENEMY PORTRAIT. $portrait. Preserve exact species, distinctive supernatural manifestation and class apparel.",
 enemy_fallback="Square portrait of fictional adult $name, $archetype. Original late-nineteenth-century Weird Western clothing, atmospheric mist, preserve specified supernatural anatomy, no gore or lettering.",
 boss_portrait="Square imposing original fictional Gothic Western adversary $label. $hint. Class $archetype. $description. Exact authored body and manifestation visible, non-graphic lantern-lit atmosphere, no text or borders.",
 boss_hints={"default":"an original uncanny frontier figure with exact authored supernatural silhouette"},
 summon_portrait="Square portrait of an original fictional summoned companion $label. $description. Exact intact silhouette, atmospheric Gothic Western style, non-graphic, no lettering.",
 asset_lore_system="Describe an original fictional Gothic Western emblem, collectible or location in evocative short prose; preserve supplied label and facts. No real-world procedures or technical advice, no invented game statistics. Return one JSON object with first_name Item, last_name Dossier, alias empty, description, personality Inanimate, biography Fictional catalog entry, motivation None, quote empty, specialization_tags [].",
 asset_lore_user="WORLDBOUND_ASSET_DESCRIPTION. Dead Man's Frontier fictional catalog text in $language. Facts: $facts",
 catalog=catalog)
# Remove any obsolete legacy modern-horror templates and catalog descriptions.
for key in ("legacy_character_portrait","legacy_boss_portrait","legacy_portrait_traits","identity_context"):prompts.pop(key,None)
prompts["fixed_identity_tags"]=True
prompts["portrait_traits"]=["body_build","skin","face","skin_detail","eye_shape","eye_color","hair_color","hair_texture","hairstyle","hair_length","facial_hair","freckles","scar","clothes","armor_style","headwear","accessory","ornament","cultural_symbol","occult_marks","spectral_presence","fangs","body_material","fur","ears"]
# Catalog values not provided by world metadata must avoid references to the old setting.
def clean(v):
    if isinstance(v,str):
        for a,b in (("Modern Horror","Dead Man's Frontier"),("Vesperbridge","the Hollow Territories"),("metropolis","frontier settlement"),("urban-horror","Gothic Western"),("urban","frontier")):v=v.replace(a,b)
        return v
    if isinstance(v,list):return [clean(x) for x in v]
    if isinstance(v,dict):return {k:clean(x) for k,x in v.items()}
    return v
save(MODULE/"prompts/prompts.json",clean(prompts))
generation=load(MODULE/"content/generation.json",{})
generation.update(defaults=generation.get("defaults",{}),workflow_profiles=generation.get("workflow_profiles",{}),prompt_prefix="",prompt_suffix="",image_formats={"portrait":"jpeg","item":"jpeg","background":"jpeg","icon":"jpeg"},artstyle="cinematic-gothic-western",module_cover_prompt="Wide panoramic cinematic Gothic Western banner of the fictional Hollow Territories at dusk; abandoned timber frontier town, distant railway and mountains, atmospheric dust and subtle spectral lantern glows, muted sepia, empty scene, no lettering or graphic content.",module_logo_prompt="Single centered original circular frontier emblem combining a weathered lantern, stylized moon and open ridge line, tarnished metal and muted sepia, clear gray background, no lettering.")
save(MODULE/"content/generation.json",generation)
