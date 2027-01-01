"""Generate original, declarative Last Broadcast art definitions and SVG fallbacks."""
from pathlib import Path
import json,colorsys,re,html
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules'/'last_broadcast'
def write(path,d):
    p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
SCENES={
'broadcast_station':('Broadcast Station','An original 1980s local broadcasting headquarters with an analog vision mixer, curved wooden consoles and small muted indicator lamps. Rows of static CRT picture monitors display original abstract geometry; empty floor, inviting midnight-blue studio light.','control'),
'channel_one':('Channel One','A bright, realistic local-news television set of 1986, with clean angular blue panels, a desk, a small analog weather map, practical tungsten lights and a low stage edge. Matte optical grain and unbranded period television graphics.','news'),
'cartoon_dimension':('Cartoon Dimension','A vibrant entirely hand-drawn animated fantasy landscape, with bouncing rounded hills, flat colorful tree shapes, bold ink contours and distant stylized towers. Traditional painted animation cels and simple painted shadows. The entire world, including the horizon, is illustrated rather than photographic.','cartoon'),
'commercial_city':('Commercial City','A cheerful impossible shopping street of original 1980s commercials, with huge abstract product-shaped storefronts, colored striped awnings, pastel optimism and slightly over-polished studio lighting. Signs contain colored geometry instead of names or real brands.','commercial'),
'midnight_frequency':('Midnight Frequency','An original late-night practical-effects horror film set with painted stone arches, theatrical moonlight, wooden flats and low artificial fog. Fine analog horror-film grain, eerie violet light, visibly handcrafted set rather than graphic violence.','horror'),
'action_boulevard':('Action Boulevard','An invented 1980s action-series downtown boulevard set, cinematic street lights, painted building facades, wet pavement, unmarked distant vintage cars and deep evening perspective. Warm streetlight and subtly grainy action cinematography.','city'),
'sports_arena':('Sports Arena','A large original 1980s indoor sports broadcasting arena with unmarked scoreboard, color bands in the stands, white gym floor lines and overhead tungsten lamps. Historical broadcast-camera optics, broad unobstructed center.','sports'),
'melodrama_county':('Melodrama County','A lavish but approachable fictional 1980s daytime drama living-room set. Soft peach drapery, wood cabinet, mint upholstery, sheer window curtains and gentle diffusion reminiscent of analog studio video.','drama'),
'science_laboratory':('Science Laboratory','An original television science demonstration set, with oversized harmless geometric educational models, unpowered analog meter props, mint-blue counters and warm desk lamps. Period documentary composition, no readable technical instructions.','lab'),
'sunset_frontier':('Sunset Frontier','An entirely invented western film-set town at orange sunset, with painted wooden boardwalk fronts, distant mesa silhouettes and warm dusty film colors. Wide period-film framing, no weapon designs or real historic locations.','western'),
'music_district':('Music District','A colorful original 1980s music television stage with electric cyan and magenta neon tubes, abstract angled scenery, theatrical light beams and unused stage equipment. Analog music-video optical grain with empty performance floor.','music'),
'lost_channel':('Lost Channel','A fictional forgotten television set, with unused wooden stage flats, piled blank tape cases, a vintage microphone prop and dim gold-green warehouse windows. Quiet nostalgic faded analog photography rather than pure horror.','archive'),
'static_void':('Static Void','An impossible abstract landscape composed entirely of soft monochrome television interference, broken horizontal signal bands and delicate geometric test shapes. Dark artificial horizon, readable negative space, static still image with no violent flashing.','static'),
'news_studio':('News Studio','A period 1980s newsroom with two angled desks, empty presentation chairs and a large original blank weather-chart prop under practical blue-tinted key lights. Warm realistic analog studio footage.','news'),
'cartoon_animation_studio':('Cartoon Animation Studio','A bright original 1980s animation workshop, with slanted light desks, translucent colored cel sheets, paper storyboards of abstract invented landscapes and simple pigment pots. Gentle warm studio light; no copied cartoon art.','cartoon'),
'commercial_studio':('Commercial Studio','An optimistic 1980s television advertising set with pastel seamless paper, unbranded oversized colorful product props and silver lamp stands. Original graphic geometry on the props, no real packaging or brands.','commercial'),
'action_film_set':('Action Film Set','A wide original action television backlot, painted facade flats, open stage floor, stationary unbranded vintage vehicle silhouettes and warm practical studio lights. No detailed weaponry or dangerous stunt instructions.','city'),
'horror_film_studio':('Horror Film Studio','An invented practical-effects television soundstage with rough stone flats, closed prop cabinets, rubber texture samples and dim violet theatrical lights. Atmosphere of a handmade non-graphic horror production.','horror'),
'sports_studio':('Sports Studio','A cheerful fictional period television training and sports studio, with a large clean parquet exercise floor, bright striped walls, analog scoreboard prop and empty benches. Natural broadcast camera optics.','sports'),
'music_studio':('Music Studio','An original 1980s performance studio with glowing neon geometric backdrops, a small closed vintage keyboard case, bright colored spotlights and broad empty stage. Fine analog video texture.','music'),
'editing_room':('Editing Room','A cozy original 1980s analog post-production room with a curved editing desk, rows of unpowered vintage tape decks, blank labeled-free cassettes and a softly lit stack of picture monitors. No operational diagrams.','control'),
'vhs_archive':('VHS Archive','A bright, organized fictional VHS archive with long shelves of colorful blank tape sleeves and glass-front drawers, a bench and warm original fluorescent ceiling fixtures. No actual cover artwork or title reproductions.','archive'),
'costume_department':('Costume Department','An inviting original studio costume workshop with racks of colorful period fabric, a blank dress form, handmade fabric puppet accessories and quiet sewing tables. Warm tungsten lamp light.','drama'),
'practical_effects_workshop':('Practical Effects Workshop','A harmless original workshop of hand-sculpted fantasy monster props, soft clay maquettes, textile samples and closed materials trays. Colorful miniature scenery on clean worktables, no real special-effects processes or instructions.','lab'),
'signal_control_room':('Signal Control Room','An original analog signal-control center with several rounded vintage picture monitors showing gentle monochrome abstract test geometry and small green indicator props. Deep blue consoles and pale stationary highlights.','control'),
'broadcasting_tower':('Broadcasting Tower','A peaceful invented telecommunications hill at evening. A simple distant stylized broadcasting tower silhouette rises above a modest period studio building beneath teal and amber clouds. No technical layout or instructions.','tower'),
'research_department':('Research Department','A welcoming educational television research office, with original handwritten-looking abstract notes, blank index boxes, large vintage science demonstration shapes and muted green walls. No legible technical content.','lab'),
'production_office':('Production Office','An original 1980s television production office with wide walnut desk, warm fluorescent ceiling lights, colored schedule cards without writing, fabric-covered chairs and closed tape cases. Gentle analog studio photography.','drama'),
}
FORMS={
'live_action_human':('Realistically filmed original adult actor with individualized natural anatomy. Keep human age and features natural. An alternate artistic treatment may illustrate the same individual without changing their identity.','Authentic period analog color television photography with soft grain.',False),
'cel_animated_human':('The subject is literally a hand-drawn 1980s cel-animated figure. Preserve the bold expressive drawn outlines, flat painted color shapes, simple hand-painted shadows and stylized proportions. If the requested treatment is photography, photograph the original painted animation artwork; do not turn it into a live-action actor.','Traditionally inked hand-painted 1980s animation cels, with clean angular graphic shapes and original heroic or expressive silhouettes.',True),
'cartoon_creature':('The subject is a hand-drawn fantastical creature, never an ordinary human actor or generic modern CGI animal. Its authored limbs, shape and nonhuman features remain visible as bold drawn shapes and painted cel colors. A photographic treatment depicts this original animation artwork.','Playful traditional cel animation, bold expressive outlines, flat color blocks and simple painted shadows.',True),
'animated_robot':('The subject is a drawn mechanical character with authored geometric panels, joints and shape. Keep the two-dimensional drawn body material and complete nonhuman silhouette; do not replace it with a human or realistic modern robot.','Traditional retro science-fiction animation, original geometric panels inked with crisp cel outlines.',True),
'stop_motion_entity':('The subject is a tangible handcrafted stop-motion miniature. Show tactile sculpted clay, painted model surfaces or the exact authored materials, miniature scale and artificial proportions. Even if rendered as an illustration, depict the original physical model character. No substitution by a generic human.','1980s-style practical stop-motion model cinematography, painted miniature scenery, sculpted materials and controlled soft tungsten light.',True),
'practical_effect_monster':('Show the specified fictional monster as a visibly handcrafted practical film creature, retaining its exact prosthetic, latex, sculptural features or other authored physical materials. No realism that removes the original monster anatomy or transforms it into a normal actor.','Practical-effects analog horror film photography, carefully sculpted artificial creature details, theatrical lighting and subtle vintage film grain.',True),
'living_puppet':('The figure is literally a handmade fabric, wood or felt puppet according to its assigned physical construction. Retain the puppet-scale forms, sewn seams, embroidered features or painted joints; never turn the character into a generic human.','Warm classic 1980s puppet-stage photography, tactile textile surfaces and handcrafted expressive features.',True),
'costume_mascot':('The subject is recognizably the complete historic mascot costume character, not the unseen human performer. Keep the costume-shaped silhouette, oversized nonhuman features and constructed fabric or foam materials. No real commercial trademark.','Colorful optimistic 1980s original television commercial still, soft studio lighting and clearly fabricated mascot construction.',True),
'animated_object':('The subject is a living hand-drawn object of the exact assigned original shape and material, with only its authored expressive structures. Keep the complete object-shaped silhouette; never add a generic human body or reinterpret it as a person holding the object.','Playful classic hand-painted slapstick animation, confident brush outlines and simple painted shading.',True),
'spectral_broadcast':('The figure is an incorporeal fictional television apparition, preserving the assigned translucent body and incomplete optical structures. Do not materialize it as ordinary human flesh or substitute a real actor.','Original analog spectral optical-effects television frame, soft optical superimposition, translucent layers and subtle colored halation.',True),
'static_entity':('The figure is literally formed by unstable analog television interference, not a human costume. Preserve its assigned fragmented silhouette and abstract monochrome signal texture, horizontal distortion and colored artifacts. Render as one static still; no simulation of flickering.','Analog glitch-art still, delicate horizontally disturbed line shapes, original abstract interference textures and subdued CRT-like halation.',True),
'signal_fragment':('The figure is an intentionally incomplete distorted fictional transmission with the exact assigned fragmented or absent features. Keep the discontinuities as part of its silhouette and never reconstruct a generic normal human.','Surreal analog signal interference, restrained displaced color bands and incomplete still-image silhouettes.',True),
'test_pattern_entity':('The figure is composed of assigned geometric television test-image structures, not a biological person. Preserve the exact forms, colored bars and abstract configuration. No real test-card logo or lettering.','Original analog geometric television graphics in distinct precise colored planes and a high-contrast still image.',True),
'retro_mechanical_being':('The figure is a physical fictional analog-era mechanical prop being with the assigned nonhuman construction, silhouette, body materials and articulated forms. Keep its nonbiological appearance and no real technical plans or generic human replacement.','Original practical retro-futuristic television effects, antique metal and painted plastic textures, visible sculpted character silhouette and soft period lighting.',True),
}
NETWORKS={
'news_network':'The original network atmosphere evokes realistic 1980s analog news-studio photography, angled cobalt panels, gentle optical grain and sober studio lighting.',
'midnight_horror':'The original network atmosphere evokes classic practical-effects horror cinematography, with restrained shadow, theatrical violet lighting and fine vintage film grain.',
'saturday_cartoons':'The original network atmosphere evokes bright traditional 1980s hand-drawn Saturday morning cartoon cels, crisp ink and flat painted colors.',
'commercial_network':'The original network atmosphere evokes optimistic colorful 1980s advertising, pastel scenery and cheerful polished studio illumination without identifiable brands.',
'action_channel':'The original network atmosphere evokes grainy 1980s action-series cinematography, urban backlot lights and evocative warm film color.',
'music_television':'The original network atmosphere evokes analog 1980s music-video imagery, cyan and magenta neon stage geometry and restrained lens halation.',
'sports_network':'The original network atmosphere evokes 1980s historical sports broadcast-camera optics, bright gymnasium lighting and clean field markings.',
'science_channel':'The original network atmosphere evokes period educational documentary photography, soft mint-blue science set panels and warm desk light.',
'daytime_drama':'The original network atmosphere evokes gently diffused 1980s daytime television video, peach drapery, polished wood and pastel studio light.',
'western_classics':'The original network atmosphere evokes classic western color-film cinematography, dusty orange sunlight and quiet timber backlot shapes.',
'static_entities':'The original network atmosphere evokes non-flickering analog television glitch art, sparse colored interference bands and original geometric optical textures.',
'lost_programming':'The original network atmosphere evokes rediscovered analog television programming, finely faded colors, aged recorded-video texture and quiet archive lighting.',
}
VARIANTS={
'heroic_adventurer':'Saturday morning action cartoon with angular heroic outlines, solid color blocks and simple painted highlights.',
'fantasy_adventurer':'Vintage fantasy cartoon with hand-inked sweeping silhouettes, painted rock shapes and jewel-toned cel pigments.',
'slapstick':'Slapstick animation with exaggerated readable contours, squash-and-stretch inspired poses and bright flat pigments.',
'retro_science_fiction':'Retro science-fiction animation with bold geometric outlines and cool painted cel shadows.',
'educational':'Educational animation with approachable outlined shapes, warm basic pigments and lightly painted shadows.',
'animated_commercial':'Animated commercial cartoon, playful graphic contours, optimistic pastel colors and simple cel shadows.',
'dark_adventure':'Dark adventure cartoon with deep flat shadow shapes, angular ink contours and restrained purple cel pigments.',
}
VARIANT_IDS={
'cel_animated_human_action_cel_adventurer':'heroic_adventurer','cel_animated_human_fantasy_cel_wanderer':'fantasy_adventurer','cel_animated_human_slapstick_character':'slapstick','cel_animated_human_science_fiction_cel_pilot':'retro_science_fiction','cel_animated_human_educational_cel_presenter':'educational','cel_animated_human_dark_adventure_cel':'dark_adventure',
'cartoon_creature_springhorn':'slapstick','cartoon_creature_cloudhopper':'fantasy_adventurer','cartoon_creature_ribbonfin':'animated_commercial','cartoon_creature_pebblebeak':'educational','cartoon_creature_inkstripe':'dark_adventure','cartoon_creature_moonmoth':'retro_science_fiction',
'animated_robot_dialbot':'retro_science_fiction','animated_robot_clamshell_unit':'educational','animated_robot_coilstrider':'heroic_adventurer','animated_robot_tin_courier':'animated_commercial','animated_robot_orb_mechanic':'slapstick','animated_robot_panel_sprite':'dark_adventure',
'animated_object_chattering_clock':'educational','animated_object_dancing_umbrella':'slapstick','animated_object_talking_toaster':'animated_commercial','animated_object_sneezing_lamp':'fantasy_adventurer','animated_object_roaming_tape_reel':'retro_science_fiction','animated_object_bouncing_microphone':'heroic_adventurer'}
write('content/generation.json',{'defaults':{},'workflow_profiles':{},'prompt_prefix':'','prompt_suffix':'','image_formats':{'portrait':'jpeg','item':'jpeg','icon':'jpeg','background':'jpeg'},'artstyle':'analog-broadcast-80s','reusable_portrait_policy':'identity','catalog_equipment_icons':True,'subject_visual_styles':{'group_dimension':'network','forms':{k:{'required':a,'default_medium':b,'protected':c,**({'variants':{subid:VARIANTS[v] for subid,v in VARIANT_IDS.items() if subid.startswith(k+'_')}} if k in ('cel_animated_human','cartoon_creature','animated_robot','animated_object') else {})} for k,(a,b,c) in FORMS.items()},'networks':{k:{'prompt':v} for k,v in NETWORKS.items()}},'module_cover_prompt':'An entirely original fictional analog television universe of the 1980s, shown as a broad original studio montage. The live-action news set sits beside a brightly hand-painted cartoon forest, a warmly lit puppet stage and an abstract geometric signal horizon. Preserve each visible medium literally; subtle analog color and warm orange, cyan and magenta accents. The image is a single composed panoramic environment with no readable words, existing franchises or real logos.','module_logo_prompt':'One original unlettered fictional television-network emblem: a simple rounded vintage cathode-ray picture silhouette containing three small cyan, amber and magenta abstract geometric bars and a single centered horizon. Clean complete silhouette on neutral medium gray, no text or real network marks.','shared_assets':{}})
orig=json.loads((ROOT/'modules/great_expedition/prompts/prompts.json').read_text())
p={
'character_portrait':'An original fictional television figure, $subject, appears in an invented 1980s programme. The figure plays $archetype and has the individual visible features $traits. Preserve the authored physical construction and complete recognizable silhouette. $supernatural. Keep the depicted production period, avoid real actors, franchise designs, corporate logos, modern screens and lettering.',
'biography_system':'Write an original fictional biography for a Last Broadcast character. Respect every exact supplied name, original invented programme, dates, current and former network, role, species, form, apparent age and assigned fixed game facts. Tell a distinctive humane, funny, nostalgic or uncanny anecdote about fictional television production, never invent a real existing television show or real celebrity as origin. All programme titles and products are original. Do not change assigned identity, depicted age, mechanics or statistics. Return valid complete JSON with first_name, last_name, alias, description, personality, biography, motivation, quote, specialization_tags.',
'biography_user':'The requested narrative language is $language. The entirely fictional Last Broadcast character has these fixed facts: $facts. Preserve the assigned original programme and identity.',
'local_bio':{'description':'$name is an original $archetype whose signal has outlived the fictional $program_title, originally produced for $former_network in $production_year.','biography':'The $genre programme $program_title became a distant memory for $name. After a sudden channel switch, the strange universe beyond the studio walls offered a second opportunity.','motivation':'To keep an original signal alive and discover stories that were never transmitted.','quote':'Please stand by. This story is not over.'},
'avatar_default':'An original fictional adult 1980s television presenter beside an invented abstract analog picture display. The camera frames one centered individual with warm, gentle studio light and fine analog color texture. No real actor, trademark, lettering or modern device.',
'profile_portrait':'A single original fictional Last Broadcast character, $subject, appears in an invented 1980s television setting. Maintain all assigned physical construction, identity and framing. Avoid real celebrities, franchise designs, brands or lettering.',
'item_portrait':'WORLDBOUND GEAR ITEM. The complete original fictional collectible is $name. $visual. $category_prompt. Show one centered object with generous margins against uniform medium gray, soft even lighting and a clear recognizable silhouette. The item belongs to an invented analog television production of the 1980s. No real product brand, existing media logo, detailed weapon mechanisms, readable words or technical diagrams.',
'item_system':'Write original fictional collector lore about an item from an invented 1980s television programme. Preserve all exact names, appearance facts and game values. No real brands, operating instructions, invented statistics or copyrighted show histories. Return complete JSON using first_name Item, last_name Dossier, alias empty, description (2–3 sentences), personality Inanimate, biography Fictional prop catalogue, motivation None, quote empty, specialization_tags [].',
'item_user':'WORLDBOUND_GEAR_DESCRIPTION. Describe this original fictional television collectible in $language. Retain exact assigned appearance and name: $facts.',
'relationship_system':'Write an original brief relationship history for two fictional Last Broadcast figures. Preserve all exact names, former programme, relationship, roles, morphology and supplied shared facts. Describe a distinctive, funny or touching invented production anecdote, with no recognizable existing television characters, celebrities or brands. Do not change mechanics or relationships. Return valid complete JSON with first_name Story, last_name Dossier, alias empty, description, personality Narrative, biography, motivation None, quote empty, specialization_tags [].',
'relationship_user':'WORLDBOUND_RELATIONSHIP_STORY. Write the shared fictional television history in $language using these supplied facts: $facts.',
'icon':'WORLDBOUND ASSET ICON. Design one complete centered original fictional analog television graphic representing the $category called $label. $description. Use crisp retro broadcast geometry, readable cyan, warm orange, ivory and magenta accents, and generous margins against a uniform neutral medium-gray background. No authentic station mark, existing franchise character, corporate brand, modern streaming symbol or words.',
'reward_background':'WORLDBOUND LOCATION BACKGROUND. Depict a broad original fictional television accomplishment scene for $label. $description. Show a quiet 1980s studio setting with uncluttered empty foreground, original colored geometric shapes and warm stationary light. No real brands or readable words.',
'location_background':'WORLDBOUND LOCATION BACKGROUND. Create an original wide environment from a fictional 1980s television production for $label. The location looks as follows: $scene. Context: $description. Preserve the specified rendering medium of the environment, whether hand-painted cel landscape, practical film set, puppet stage or analog photography. Leave open uncluttered foreground space for tactical figures. Exclude recognizable shows, real brands, modern flat screens, phones, apps and lettering.',
'enemy_prefix':'WORLDBOUND ENEMY PORTRAIT. $portrait. This original fictional television figure retains its assigned medium, full visible shape, origin and physical construction. No real-person likeness, existing television character, brand, readable words or graphic injury.',
'enemy_fallback':'A single original fictional television figure called $name, playing $archetype. Show its exact authored physical construction and recognizable shape within an invented 1980s programme, no real actors, franchise designs, logos or words.',
'boss_portrait':'Show one original fictional antagonist named $label from an invented 1980s programme. $hint. The role is $archetype. $description. Frame the complete distinctive authored anatomy in a readable square portrait. Keep the specified physical substance, medium and proportions, not a normal human in place of a nonhuman figure. No graphic injury, real logos or recognizable existing fictional characters.',
'boss_hints':{'default':'An original strange television figure with a distinctive authored silhouette, surrounded by an appropriate fictional set with analog-era details.'},
'building_art':'Depict the original fictional 1980s broadcasting facility named $label. $description. Show its actual authored kind in a readable, broad architectural or interior composition from an invented analogue television production. No modern streaming interfaces, real company brands, readable words or technical plans.',
'asset_lore_system':'Write concise original Last Broadcast collector lore in the requested language. All programmes, brands, studios, characters and productions are fictional. Use exact supplied display facts only; no changed statistics or instructions. Return valid complete JSON with first_name Item, last_name Dossier, alias empty, description, personality Inanimate, biography Fictional catalogue entry, motivation None, quote empty, specialization_tags [].',
'asset_lore_user':'WORLDBOUND_ASSET_DESCRIPTION. Original television asset lore in $language. Exact asset facts: $facts.',
'artifact_portrait':'WORLDBOUND ARTIFACT PORTRAIT. Show one complete original fictional VHS cassette or archival programme cover called $name. Its category is $category, its material is $material and its current condition is $condition. The assigned visual description is $visual. Its fictional genre is $genre and it was produced in $production_year. Its imagined production context is $region. Center a single physical tape case or artifact with obvious 1980s-inspired original geometric artwork against uniform neutral medium gray. Reflect only the specified state of preservation, without recreating real existing covers, actors, corporate logos, television recordings or legible brands.',
'artifact_lore_system':'Describe an original fictional VHS archive collectible using only assigned visible facts. Do not invent a real television recording, actual intellectual property, real brand, changed name, ownership, restoration outcome or hidden information. Return complete valid JSON with description, first_name Item, last_name Dossier, alias empty, personality Inanimate, biography Fictional archive, motivation None, quote empty, specialization_tags [].',
'artifact_lore_user':'WORLDBOUND_ARTIFACT_DESCRIPTION. Write the fictional archive entry in $language. Use exactly these assigned visible facts: $facts.',
'summon_portrait':'A single original fictional television guest named $label appears in the exact assigned medium and physical shape. $description. The centered square composition shows the complete silhouette, original studio lighting and no real franchise character, logo or lettering.',
'portrait_traits':orig['portrait_traits'],'fixed_identity_tags':True,'identity_context':'The fictional $group_label is $group_name. The assigned origin is $origin. Preserve all exact individual traits and authored television history: $traits.'
}
c={'scenes':{k:v[1] for k,v in SCENES.items()},'token_art':{},'currency_art':{},'material_art':{},'reward_headers':{},'reward_scene':'broadcast_station','generic_default':'broadcast_station','login_description':'Show a fictional 1980s studio desk with one colorful blank casting ticket and a small original geometric token for day $index. Keep the image free from real brands and lettering.','talent_scene':'research_department','shop_scenes':{},'shop_art':{},'additional_categories':['damage','category','talent','talent-tree','talent-background','achievement','fame','scene-mode','challenge','group','resource','item-set'],'mode_art':{},'challenge_art':{},'group_art':{},'relic_art':{}}
for i,(k,name,col) in enumerate(zip(['standard','elite','rare','epic','legendary','mythic'],['Common','Uncommon','Rare','Epic','Legendary','Mythic'],['ivory','green','cyan','violet','orange','magenta'])):
    c['token_art'][k]=[name+' Casting Ticket',f'One blank original casting ticket from a fictional 1980s production, with {i+1} geometric pips, a {col} stripe and a clear centered silhouette. No real brand or lettering.']
for k,name,look in [('farm_marks','Studio Marks','small orange studio-light shaped coin'),('training','Training Points','cyan blank rehearsal card'),('promotion','Ratings Points','gold geometric graph disk'),('xp','Experience','bright four-point ivory flare token'),('faction_credits','Broadcast Credits','blank blue paper ticket'),('archive_tokens','Archive Tokens','miniature violet tape-shaped token'),('signal_fragments','Signal Fragments','small multicolored abstract glass fragment'),('production_materials','Production Materials','closed colorful prop-material box'),('studio_marks','Studio Marks','small orange studio-light medallion')]:
    c['currency_art'][k]=[name,f'One complete centered {look} on medium gray. Original fictional period television graphic without text.']
for k,name,look in [('cloth','Cloth','folded colored period studio textile'),('plastic','Plastic','simple colored prop plastic block'),('metal','Metal','plain metal prop blank'),('paper','Paper','blank archival cards'),('glass','Glass','simple tinted glass pane'),('tape','Tape','small unbranded analog recording tape reel'),('circuit','Circuit','closed decorative analog component housing'),('fiber','Fiber','small soft puppet-textile sample')]:
    c['material_art'][k]=[name,f'One complete centered {look} on medium gray. Original fictional television-production material, no real brand or technical diagram.']
for k,name in [('daily','Daily Production Contracts'),('weekly','Weekly Specials'),('achievements','Television Hall of Fame'),('login','Daily Broadcast Rewards')]:
    c['reward_headers'][k]=[name,'An original 1980s production desk with a blank archival folder, colored cards and warm tungsten lamp.']
for k,name,scene in [('market','After-Hours Props Counter','lost_channel'),('shop','Broadcast Supply Office','production_office'),('faction','Network Exchange','broadcast_station')]:
    c['shop_art'][k]=[name,'A fictional vintage studio counter displaying unused blank archival tags and closed colored prop containers, without real products or labels.'];c['shop_scenes'][k]=scene
for k,name,scene in [('guild-hall','Broadcast Station','broadcast_station'),('ludus','Rehearsal Studio','sports_studio'),('campaign','Broadcast Schedule','channel_one'),('arena','Ratings Battle','sports_arena'),('survival','Commercial Marathon','commercial_city'),('trial','Frequency Challenge','static_void'),('championship','Prime Time Showdown','action_boulevard'),('training','Rehearsal Studio','sports_studio'),('boss','Lost Episodes','lost_channel'),('tower','Frequency Tower','broadcasting_tower')]:
    c['mode_art'][k]=[name,scene,SCENES[scene][1]]
for k,name,scene in [('daily-boss','Daily Special','midnight_frequency'),('weekly-limited','Weekly Frequency Challenge','static_void'),('weekly-allegiance','Network Showcase','broadcast_station')]:
    c['challenge_art'][k]=[name,scene,SCENES[scene][1]]
for key in ('ability_description','class_description','talent_description','talent_tree_description','damage_description','category_description','achievement_description','fame_description','group_description','craft_station_description','craft_category_description','recipe_description','socket_description','component_description','enchantment_description','resource_description','item_set_description'):
    c[key]='One complete centered original fictional 1980s analog television emblem for $name. $description. Use distinct abstract broadcast graphics, crisp shapes and neutral medium gray, with color accents fitting the described item and no text, brands or diagrams.'
c.update(status_description='A centered original television-condition emblem representing $name and its $kind. Render a clear simple period analog graphic on medium gray; no words or real marks.',faction_description='One original fictional television affiliation or visual-form emblem. $theme. $description. Palette: $color. The clean unlettered graphic has a recognizable centered silhouette on neutral medium gray.',custom_faction_description='One original fictional television affiliation emblem for $name. $description. Use $color accents, no real network logo or lettering.',chapter_description='Wide original fictional analog television world image inspired by this original story: $story.',rarity_description='One centered original 1980s broadcast emblem for $name, rank $rank. Show an unlettered abstract medallion with rank-appropriate color and geometric accents.',species_description='One complete centered abstract emblem of the exact original fictional existence type $name. $description. Preserve the authored shape and construction as a compact unlettered silhouette.')
archive_file=OUT/'content'/'discovery_museum.json'
if archive_file.is_file():
    for row in json.loads(archive_file.read_text())['categories']:
        name=row['name'];c['relic_art'][row['id']]={'name':name,'prompt':f"One complete centered original fictional analog television archive-category emblem. The category is {name}: {row['visual']}. Show a single unbranded original cassette cover or archival graphic with clear color accents and neutral medium gray, no text or real cover imagery."}
c['equipment_icon_description']='Show one original fictional period television prop or signal accessory called $name. $description. Center the complete recognizable prop silhouette against uniform neutral medium gray, no logo, text, weapon details or technical diagram.'
p['catalog']=c
write('prompts/prompts.json',p)

# Preserve the original lightness of all engine tokens. Status and rarity
# colors retain their semantic hue; low-light neutral surfaces become navy.
base=json.loads((ROOT/'modules/underworld-dynasty/config/theme.json').read_text())['theme']['colors']
def palette(s):
    if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{3,4}|#[0-9a-fA-F]{6,8}',s):return s
    if len(s) in (4,5):s='#'+''.join(x*2 for x in s[1:])
    rgb=tuple(int(s[i:i+2],16)/255 for i in [1,3,5]);h,l,sat=colorsys.rgb_to_hls(*rgb)
    if l<=.03 or l>=.97:return s
    if sat<.28 or (.68<=h<=.88 and sat<.35):
        if l<.27:rgb=colorsys.hls_to_rgb(.61,l,.31)
        elif l<.47:rgb=colorsys.hls_to_rgb(.58,l,.22)
        else:rgb=colorsys.hls_to_rgb(.58,max(.73,l),.14)
        return '#'+''.join(f'{round(x*255):02x}' for x in rgb)+s[7:]
    return s
colors={k:palette(v) for k,v in base.items()}
colors.update({'cfff':'#ffffff','cb6acb8':'#dce7f3','cb5a9b5':'#c3d5e5','c9e8c99':'#b8cbdc','cb5abb7':'#cedcee','c938997':'#bccce0','cc5b7c8':'#d3deef','cbbaac1':'#c1d3e6','ce6d9e8':'#eaf3fb','cd8c6dd':'#ffd18d','cc2b5c8':'#d5e2ef','cd0c0d3':'#d3dfed','cb8a9c5':'#c5d5e6','c231d29':'#17263b','c312839':'#24394d','c292333':'#22364b','c554655':'#5d7087','c534355':'#60758d','c9375ac':'#69dfef','c24212a':'#273b50','cd8d0c5':'#eff8ff','ce8e4de':'#eff8ff','cc7bab0':'#d7e3f0','c100f14':'#101d2d','c47404c':'#5e7893','c51434e':'#7998b7','c78604b':'#9abacf'})
theme={'stylePreset':'themed','optionalCrt':True,'background':'#101a2b','text':'#f0f5ff','accent':'#77e4f2','secondary':'#df80c7','panel':'#24334a','border':'#62768f','sidebar':'#111d30','header':'#192940','buttonStart':'#8de6ed','buttonEnd':'#63c3d5','buttonText':'#0e2032','muted':'#becce0','font':'Inter, system-ui, sans-serif','headingFont':'Georgia, Cambria, serif','layout':{'sidebarWidth':228,'compactSidebarWidth':69,'navRowHeight':36,'navGap':2},'rarityColors':['#c8d6e5','#8de5b1','#80ddff','#efb3ff','#ffd18a','#ff9cd7'],'scenes':{k:v[0] for k,v in SCENES.items()},'defaultScene':'broadcast_station','sceneImages':{k:f'/api/modules/last_broadcast/assets/{k}.svg' for k in SCENES},'heroImage':'/api/modules/last_broadcast/assets/preview.svg','colors':colors,'vfxPalette':{'cartoon':['sparks','#ffc685'],'spectral':['wraith','#d3c4ff'],'signal':['rays','#7beaff'],'interference':['electric','#e5a5ed'],'psychological':['wraith','#ad98fc'],'dramatic':['rays','#ffd394'],'kinetic':['sparks','#b7d9f9'],'electrical':['electric','#95effa'],'physical':['slash','#ffe1b5']}}
terms={
'en':{'WORLD':'LAST BROADCAST','Headquarters':'Broadcast Station','Recruit':'Casting Call','Recruitment':'Casting Call','Roster':'Cast Archive','Factions':'Television Networks','Faction':'Existence Form','Campaign':'Broadcast Schedule','Arena':'Ratings Battle','Inventory':'Props Department','Workshop':'Production Workshop','Training':'Rehearsal Studio','Dungeons':'Lost Episodes','Raids':'Special Broadcasts','Tower':'Frequency Tower','Endgame Tower':'Frequency Tower','Expeditions':'Archive Recovery','Contracts':'Production Contracts','Achievements':'Television Hall of Fame','Collection':'VHS Collection','Settlement':'Studio Facilities','Global Expeditions':'Television Productions','Museum':'VHS Archive','Discovery Journal':'Production Journal'},
'de':{'WORLD':'LAST BROADCAST','Headquarters':'Sendezentrale','Recruit':'Casting-Aufruf','Recruitment':'Casting-Aufruf','Roster':'Besetzungsarchiv','Factions':'Fernsehsender','Faction':'Existenzform','Campaign':'Sendeplan','Arena':'Quotenkampf','Inventory':'Requisitenabteilung','Workshop':'Produktionswerkstatt','Training':'Probenstudio','Dungeons':'Verlorene Episoden','Raids':'Sondersendungen','Tower':'Frequenzturm','Endgame Tower':'Frequenzturm','Expeditions':'Archivrecherche','Contracts':'Produktionsaufträge','Achievements':'Fernseh-Ehrenhalle','Collection':'VHS-Sammlung','Settlement':'Studios','Global Expeditions':'Fernsehproduktionen','Museum':'VHS-Archiv','Discovery Journal':'Produktionsjournal'},
'fr':{'Headquarters':'Station de diffusion','Recruit':'Casting','Recruitment':'Casting','Roster':'Archives des acteurs','Factions':'Chaînes de télévision','Faction':'Forme d’existence','Campaign':'Programme de diffusion','Arena':'Bataille d’audience','Inventory':'Accessoires','Training':'Studio de répétition','Dungeons':'Épisodes perdus','Raids':'Émissions spéciales','Tower':'Tour de fréquence','Endgame Tower':'Tour de fréquence','Expeditions':'Recherche d’archives','Contracts':'Contrats de production','Achievements':'Panthéon télévisuel','Collection':'Collection VHS','Settlement':'Studios','Global Expeditions':'Productions télévisées','Museum':'Archives VHS','Discovery Journal':'Journal des productions'},
'es':{'Headquarters':'Estación de emisión','Recruit':'Casting','Recruitment':'Casting','Roster':'Archivo del reparto','Factions':'Cadenas de televisión','Faction':'Forma de existencia','Campaign':'Parrilla de emisión','Arena':'Batalla de audiencia','Inventory':'Utilería','Training':'Estudio de ensayos','Dungeons':'Episodios perdidos','Raids':'Emisiones especiales','Tower':'Torre de frecuencia','Endgame Tower':'Torre de frecuencia','Expeditions':'Recuperación de archivos','Contracts':'Contratos de producción','Achievements':'Salón de la fama televisiva','Collection':'Colección VHS','Settlement':'Estudios','Global Expeditions':'Producciones televisivas','Museum':'Archivo VHS','Discovery Journal':'Diario de producción'},
'it':{'Headquarters':'Stazione televisiva','Recruit':'Casting','Recruitment':'Casting','Roster':'Archivio del cast','Factions':'Reti televisive','Faction':'Forma di esistenza','Campaign':'Palinsesto','Arena':'Battaglia degli ascolti','Inventory':'Reparto oggetti di scena','Training':'Studio prove','Dungeons':'Episodi perduti','Raids':'Trasmissioni speciali','Tower':'Torre di frequenza','Endgame Tower':'Torre di frequenza','Expeditions':'Recupero archivio','Contracts':'Contratti di produzione','Achievements':'Hall of fame televisiva','Collection':'Collezione VHS','Settlement':'Studi','Global Expeditions':'Produzioni televisive','Museum':'Archivio VHS','Discovery Journal':'Diario delle produzioni'},
}
for source,translations in json.loads((ROOT/'scripts/broadcast-art-terminology.json').read_text()).items():
    for lang,new in zip(('en','de','fr','es','it'),translations):terms[lang][source]=new
write('config/theme.json',{'theme':theme,'terminology':terms})

# Code-native original vector fallback art. Each scene uses its own authored
# motifs/geometry, with a polished static color gradient and open foreground.
COLORS={'control':('#12263d','#5facc1','#80e4e6'),'news':('#193d67','#6facbf','#efb567'),'cartoon':('#5756a0','#89dbd0','#ffdc78'),'commercial':('#a3569b','#ffc793','#f5eff4'),'horror':('#181936','#65507d','#d5a5dc'),'city':('#253657','#a6686c','#ffbe82'),'sports':('#34536f','#78bdaf','#ffcc8f'),'drama':('#735f8b','#e2a29a','#f7dec5'),'lab':('#234c57','#7cb7aa','#e3edaf'),'western':('#aa5e64','#f4ac68','#f6d395'),'music':('#2e235a','#a456b7','#73edf0'),'archive':('#3b4e56','#8e8f72','#e4c283'),'static':('#171c34','#58677e','#e7e8f3'),'tower':('#344f80','#a4a7b3','#ffc27e')}
def rect(x,y,w,h,fill,rx=0,stroke='',opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" opacity="{opacity}"'+(f' stroke="{stroke}" stroke-width="3"' if stroke else '')+'/>'
def circle(x,y,r,fill,opacity=1):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{opacity}"/>'
def path(d,fill,stroke='',sw=3):return f'<path d="{d}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else '')+'/>'
def motif(kind,a,b,c,index):
    # Pure vector scenic assets without logos, text, animation or photo copies.
    floor=path('M0 380L960 380V540H0Z','#101a30')
    if kind=='cartoon':
        out=circle(760,95,58,c,.9)+path('M0 300Q122 145 277 305T560 290T960 240V540H0Z','#54a99b','#234663',5)+path('M0 375Q160 265 345 370T680 350T960 360V540H0Z','#2e817b','#193e57',5)
        for x,y in [(100,240),(760,250),(860,180)]:out+=path(f'M{x} 430L{x+22} {y}L{x+44} 430Z','#58416c','#273e61',5)+circle(x+20,y+18,57,'#c7e4a4')
        return out+path('M300 540Q500 420 660 540Z','#a0ccc4')
    if kind in ('city','commercial','western'):
        out=circle(750,95,59,c,.8)
        out+=path('M0 305L95 210L230 310L365 180L500 306L660 210L960 300L960 420L0 420Z',a)
        for i,x in enumerate(range(12,910,115)):
            y=185+(i*29+index*17)%90;fill=['#162b41','#24364c','#4f4662','#785669'][i%4] if kind!='western' else ['#58413c','#784f41','#a4634a'][i%3]
            out+=rect(x,y,103,380-y,fill,3)
            for j in range(2):out+=rect(x+15+j*40,y+21,27,42,c,2,opacity=.55)
            if kind=='commercial':out+=rect(x+5,y+70,93,15,c,2)+rect(x+12,y+88,80,62,b,5)
        return out+floor+path('M390 540L470 380H500L610 540Z',b)
    if kind=='sports':
        out=rect(70,170,820,215,a,38,c)+rect(115,210,730,155,'#395e69',34)
        for n in range(6):out+=rect(120+n*120,100,92,55,b,9,opacity=.8)
        return out+path('M0 540L150 380H810L960 540Z','#84b9a2')+path('M480 390V540M155 460H805','none','#f8eab9',4)+circle(480,460,56,'none')+rect(395,132,170,45,'#172a43',7,c)
    if kind=='horror':
        out=circle(735,102,65,c,.72)
        for x in (100,360,635):
            out+=path(f'M{x} 410V220Q{x+100} 55 {x+200} 220V410H{x+150}V240Q{x+100} 140 {x+50} 240V410Z','#282742',b,4)
        return out+floor+path('M0 393Q290 366 550 415T960 398V474Q630 438 0 461Z',b)
    if kind=='music':
        out=path('M0 40L330 330L0 360ZM960 40L630 330L960 360Z',b)+path('M160 0L350 390M800 0L610 390M480 0V390','none',c,10)
        for i in range(5):out+=circle(220+i*125,170+(i%2)*45,24,['#de82cc','#77e4ee','#ffce92'][i%3],.8)
        return out+floor+rect(285,342,390,36,'#2d385c',9,c)
    if kind=='static':
        out=''
        for i,y in enumerate(range(80,370,23)):
            w=100+(i*37+index*23)%300;x=(i*173+index*29)%(960-w)
            out+=rect(x,y,w,13,[c,'#98c4da','#ce88c8','#f1c48c'][i%4],2,opacity=.5)
        return out+path('M0 391L280 299L480 364L696 292L960 395V540H0Z','#263a50')+path('M240 540L480 367L720 540Z',a)
    if kind=='tower':
        out=circle(760,100,65,c,.8)+path('M0 330Q250 200 480 340T960 270V540H0Z','#344b65')
        out+=path('M380 395L480 58L580 395M430 240H530M410 310H550M390 380H570M440 190L540 310M520 190L420 310M480 58V25','none',c,6)
        return out+rect(150,310,220,100,a,5)+floor
    if kind=='lab':
        out=rect(55,105,850,265,'#27424b',12,c)
        for i,x in enumerate((95,355,620)):
            out+=rect(x,145,205,185,b,12)
            out+=circle(x+100,205,38,c,.85)+path(f'M{x+50} 305L{x+100} 215L{x+150} 305Z','#405d79')
        return out+floor+rect(240,360,480,65,a,4,c)
    if kind=='archive':
        out=''
        for i,x in enumerate((75,330,585)):
            out+=rect(x,100,210,300,'#263947',5,c)
            for row in range(4):
                y=121+row*68;out+=rect(x+10,y+48,190,6,c,2)
                for col in range(8):out+=rect(x+14+col*23,y+8,18,40,[b,c,'#6e9caa','#b47ca7'][(row+col+index)%4],2,opacity=.8)
        return out+floor
    if kind=='drama':
        out=rect(80,78,300,230,a,8,c)+rect(99,95,262,192,b,8)
        out+=path('M80 75Q210 250 95 315M380 75Q250 250 365 315','none','#5a526d',20)
        out+=rect(520,175,320,160,'#314056',25)+rect(480,280,400,105,'#52657c',25,c)+circle(565,263,38,b)+circle(780,263,38,b)
        return out+floor+rect(340,385,230,30,c,10)
    # Broadcast studio/control room. Distinct layouts for different variants.
    out=''
    for i,x in enumerate((85,350,615)):
        y=105+(i+index)%2*30
        out+=rect(x,y,240,145,'#101d31',15,b)+rect(x+12,y+12,216,121,'#2b4d69',10)
        for j in range(3):out+=rect(x+34+j*60,y+33,38,53,[c,'#db88cf','#ffcb88'][(j+index)%3],5,opacity=.8)
    return out+floor+path('M180 411L260 285H700L780 411Z','#334d67',b,4)+rect(275,323,410,40,a,7)+rect(200,406,560,26,'#1c2a43',3,c)
def asset(scene,title,kind,index):
    a,b,c=COLORS[kind];body=motif(kind,a,b,c,index)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540" role="img"><title>{html.escape(title)}</title><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><radialGradient id="edge"><stop offset=".45" stop-color="#101525" stop-opacity="0"/><stop offset="1" stop-color="#111627" stop-opacity=".35"/></radialGradient></defs><rect width="960" height="540" fill="url(#sky)"/>{body}<rect width="960" height="540" fill="url(#edge)"/></svg>\n'
for i,(scene,(title,_,kind)) in enumerate(SCENES.items()):
    (OUT/'assets'/f'{scene}.svg').write_text(asset(scene,title,kind,i))
# An original recognizable rounded television emblem with three colored symbols.
def logo():
    return '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256" role="img"><title>Last Broadcast emblem</title><rect x="14" y="14" width="228" height="228" rx="35" fill="#172337" stroke="#77e4f2" stroke-width="5"/><path d="M92 54L120 85L158 48" fill="none" stroke="#e8c48a" stroke-width="10" stroke-linecap="round"/><rect x="44" y="86" width="168" height="126" rx="23" fill="#101a2b" stroke="#e0e9fa" stroke-width="6"/><path d="M61 114H111V185H61Z" fill="#77e4f2"/><path d="M108 114H160V185H108Z" fill="#eda1d7"/><path d="M157 114H195V185H157Z" fill="#ffca82"/><path d="M61 165Q128 142 195 165" fill="none" stroke="#19253c" stroke-width="7"/></svg>\n'
(OUT/'assets/logo.svg').write_text(logo())
preview='<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540" role="img"><title>Last Broadcast original world preview</title><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#172039"/><stop offset="1" stop-color="#526888"/></linearGradient></defs><rect width="960" height="540" fill="url(#sky)"/><circle cx="480" cy="210" r="200" fill="#8bbecb" opacity=".12"/><path d="M0 450L250 300L480 440L720 300L960 450V540H0Z" fill="#10182d"/>'
for i,(x,col) in enumerate(((45,'#77e4f2'),(340,'#eda1d7'),(635,'#ffca82'))):
    preview+=rect(x,120,280,225,'#172337',30,col)+rect(x+18,139,244,187,'#263a52',23)
    if i==0:preview+=path(f'M{x+29} 300Q{x+77} 180 {x+120} 270T{x+255} 245V316H{x+29}Z','#50ac9c')+circle(x+205,183,25,'#ffc98d')+circle(x+78,231,23,'#d7e7af')
    elif i==1:preview+=circle(x+145,217,58,'#ecc89b')+circle(x+121,200,9,'#35405b')+circle(x+168,200,9,'#35405b')+path(f'M{x+108} 246Q{x+144} 271 {x+178} 246','none','#814d67',7)
    else:
        for j in range(5):preview+=rect(x+32+j*43,167,34,136,['#77e4f2','#eda1d7','#ffca82','#a5d6a5','#cad4e5'][j],5)
    preview+=path(f'M{x+105} 120L{x+140} 85L{x+180} 120','none',col,5)
preview+=path('M100 490H860','none','#77e4f2',5)+circle(480,490,15,'#ffca82')+'</svg>\n'
(OUT/'assets/preview.svg').write_text(preview)
print('Authored',len(SCENES),'backgrounds and 2 original emblem/cover SVG files')
