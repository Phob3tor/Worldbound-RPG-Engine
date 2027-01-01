"""Original 1900s Carnival module imagery and complete natural-language art configuration."""
from pathlib import Path
import json, colorsys, math, html
ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/'modules/carnival_of_shadows'
OLD=ROOT/'modules/last_broadcast'
def load(p):return json.loads(p.read_text())
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
# Anatomy statements deliberately describe what is depicted, not the chosen rendering medium.
forms={
 'humans':('An individual adult human artist with the exact visible age, natural facial features, skin, hair, body type and clothing assigned. Human proportions remain natural.','A staged colorized historical portrait with fine material texture and gentle gaslight.'),
 'vampires':('A supernatural vampire retaining the assigned visible adult age, individual facial features, skin, distinctive fangs and other authored characteristics. Actual centuries of existence do not alter visible age.','A richly textured period stage portrait, warm reflected gold and subtle violet shadows.'),
 'specters':('An incorporeal apparition with the exact authored silhouette, translucent layers, ethereal edges and faint visible facial structures if specified. No solid human flesh.','A staged historical optical-effects portrait with delicate luminous transparency.'),
 'living_marionettes':('A sentient handcrafted marionette composed of the assigned wood, fabric, porcelain or other actual materials. Show carved or painted features, articulated puppet joints, obvious seams and strings when specified, and the precise puppet proportions. Never replace this body with a human actor.','Handcrafted period puppet-stage model photography with tactile material and warm spotlights.'),
 'automata':('A sentient mechanical artist built from the assigned brass, steel, wood or porcelain parts with visible articulated mechanical joints and crafted faceplate. Preserve all exact nonbiological structure and components, not normal human flesh.','Detailed historical miniature photography, gentle workshop gaslight and polished metal texture.'),
 'shadowborn':('A living shadow in the assigned silhouette made of dark insubstantial flowing shadow, distinct glowing or void features where specified, and no ordinary human costume substituting for its body.','Surreal stage photography using rim light and expressive shadow shapes.'),
 'mirrorborn':('A being whose whole authored body consists of reflective silver glass, mirror facets, metallic reflective surfaces and translucent shards as specified. Its features are reflective material, not human skin. Preserve the actual glass geometry.','Victorian mirrored-stage photography with layered reflections and delicate warm highlights.'),
 'living_masks':('A sentient mask with its exact assigned carved, painted, textile, porcelain or metallic surface and distinct shape. Preserve its mask-sized, floating or tethered silhouette; no generic human head or body unless explicitly authored.','An original theatrical object study with dramatic but clear material lighting.'),
 'dreamlings':('A nonordinary dream form with its exact authored luminous substance, surreal silhouette, soft discontinuities and specified expressive structures. Do not turn the figure into a generic ordinary human.','Surreal theatrical color and soft atmospheric illumination with gentle optical dreamlike texture.'),
 'revenants':('An original supernatural revenant with exactly the assigned faded, spectral or reanimated physical details and visible stage-age traits. No graphic injury or ordinary human substitution.','Weathered period theatre portrait with quiet lamplight and soft film grain.'),
 'illusionborn':('An original self-aware manifested illusion retaining the exact assigned fragmented or optical body, luminous boundaries, and authored distinct silhouette. It is not a human doing a trick.','Layered historical stage optics and softly superimposed translucent colors.'),
 'candle_spirits':('A living supernatural wax or flame entity with the exact specified sculpted wax, dripping nonhuman shapes, visible flame structures or glowing lantern material. Do not replace its body with ordinary skin.','Warm luminous candlelit theatrical close-up with delicate translucent wax texture.'),
 'porcelain_folk':('A sentient figure with visibly crafted painted porcelain, glazed ceramic, decorative painted surface and authored joints or cracks. Its exact artificial proportions and nonhuman material remain visible.','Soft period studio photography revealing hand-painted ceramic glaze and fine patina.'),
 'cursed_ones':('A supernaturally altered artist with the precise authored relic binding, mask binding, fantastical transformation, body materials and silhouette. Preserve the specified physical curse rather than making an ordinary human.','Elegant dark theatrical historical portrait with carefully illuminated enchanted details.'),
}
troupes={
 'crimson_carnival':'Rich scarlet velvet, weathered gilt proscenium, dramatic but readable stage light and energetic circus spectacle.',
 'velvet_masquerade':'Elegant violet and claret fabric, Venetian-inspired ornamental masks and soft ballroom gaslight.',
 'hollow_marionettes':'Crafted wooden puppet stages, hand-painted lacquer, fine textile and thread detail under warm neutral lanterns.',
 'midnight_menagerie':'Mysterious nocturnal velvet surroundings, quiet uncanny silhouettes, manganese-blue ambient light and warm pale highlights.',
 'order_of_the_painted_smile':'Cheerful hand-painted carnival props, colorful traditional fabrics, expressive theatrical makeup and bright comfortable light.',
 'silver_acrobats':'Airy striped tents, pale silver fabric, open spaces, gently illuminated rope and geometric stage architecture.',
 'candlelight_theatre':'Layered red velvet drapes, antique stage floorboards, candlelit amber highlights and expressive silhouettes.',
 'house_of_mirrors':'Weathered mirrored panels, silver glass facets, intricate reflection geometry and elegant soft light.',
 'clockwork_circus':'Brass, decorative gears, patterned wood, enamel and warm historical workshop illumination.',
 'whispering_oracle':'Silk draperies, patterned textiles, crystal ornaments and restrained deep violet light with warm lantern accents.',
 'black_lantern_company':'Deep indigo and charcoal theatrical shadows, readable silhouettes against warm gaslit brass lamps.',
 'wandering_performers':'Vivid hand-sewn costumes, weathered colorful travelling wagons, natural golden-hour light and a welcoming fairground.',
}
# Scene text is subject/location description rather than a hard-coded medium choice.
scenes={
 'carnival_grounds':('Carnival Grounds','A welcoming travelling carnival with striped burgundy and cream tents, wooden ticket booths, painted wagons, gas lamps and an open circular ring under an evening sky.'),
 'paris':('Paris','A fictional 1900 Parisian fairground beside elegant cream stone facades, ornamental iron balconies, a domed pavilion, warm street lamps and broad cobbled plaza.'),
 'london':('London','A fictional London variety theatre courtyard with red brick terraces, a clock tower silhouette, ornamental gaslights, damp cobblestones and subtle morning mist.'),
 'vienna':('Vienna','A fictional Viennese promenade with elaborate cream-white theatre facades, gilded domes, carriage silhouettes and a bright open decorative plaza.'),
 'prague':('Prague','A fictional Prague old-town square with steep rooflines, Gothic spires, cobblestone paths, painted circus banners without letters and warm twilight lamps.'),
 'venice':('Venice','A fictional Venetian carnival courtyard beside a quiet canal, arched bridges, striped mooring poles, gilded lanterns and ornate masked-theatre windows.'),
 'budapest':('Budapest','A fictional Budapest riverside fair with broad stone terraces, ornamented domed theatre roofs, sweeping bridges and warm lantern reflections.'),
 'barcelona':('Barcelona','A fictional Barcelona outdoor circus square framed by playful curved ornate facades, floral ironwork, warm terracotta surfaces and bright Mediterranean daylight.'),
 'amsterdam':('Amsterdam','A fictional Amsterdam canal market with steep gabled houses, a small arch bridge, colorful travelling theatre wagons and softly reflecting lantern light.'),
 'edinburgh':('Edinburgh','A fictional Scottish theatrical fair below dramatic stone tenements and castle-like towers, with sloped cobbled streets, violet clouds and a cheerful amber-lit tent.'),
 'lantern_village':('Lantern Village','An invented remote village festival with timber cottages, welcoming lantern garlands, wooden market stalls and a small colorful circus tent at the open village green.'),
 'abandoned_theatre':('Abandoned Theatre','An invented long-forgotten variety auditorium with dusty red velvet, weathered carved stage arches, empty seats and a soft shaft of lamplight. No debris blocking the foreground.'),
 'mirror_realm':('Mirror Realm','An impossible invented theatrical world with gracefully curved standing mirror arches, reflective silver glass, fragmented luminous floors and a quiet clear central stage.'),
 'grand_circus_tent':('Grand Circus Tent','A grand circular nineteenth-century striped canvas circus tent with carefully arranged spectator seats, rope rigging and an empty golden-lit ring.'),
 'acrobatics_arena':('Acrobatics Arena','A bright historical circus rehearsal ring with rope ladders, trapeze swings, cushions and open space under tall red and cream canvas roof supports.'),
 'hall_of_mirrors':('Hall of Mirrors','A gilded historical mirror hall with tall oval standing mirrors, antique carved frames, soft gas-lit reflections and a clear theatrical foreground.'),
 'illusionist_stage':('Illusionist Stage','An elegant raised stage with an antique magician trunk, velvet drapes, a faintly luminous mirror, small cards and a golden circle of theatrical light.'),
 'marionette_theatre':('Marionette Theatre','A tiny ornate wooden puppet proscenium with visible strings suspended from the overhead frame, intricately carved scenery, soft cloth curtains and an empty stage.'),
 'clockwork_workshop':('Clockwork Workshop','An antique theatrical clockwork workshop with decorative brass gears, enamel panels, small automaton display stands, workbenches and warm lanterns; no technical plans.'),
 'costume_department':('Costume Department','A colorful nineteenth-century costume atelier with historical frock coats, velvet and silk fabric bolts, stitched garments on dress forms and well-lit sewing tables.'),
 'mask_atelier':('Mask Atelier','An elegant mask workshop with shelves of hand-painted Venetian, porcelain, wooden and brass theatrical masks, velvet textiles and gentle even illumination.'),
 'prop_workshop':('Prop Workshop','A historical stage-prop workshop containing decorative trunks, carved mock theatrical objects, card decks, hoops and a neat open workbench.'),
 'fortune_teller_caravan':('Fortune Teller’s Caravan','A finely painted travelling caravan interior with patterned silk fabric, a round crystal ornament on a velvet-spread table, decorative lanterns and shelves of blank cards.'),
 'shadow_theatre':('Shadow Theatre','A nocturnal theatre with a tall silk shadow-screen, delicate original silhouette puppets, dark blue velvet side curtains and a clear warm-lit stage.'),
 'rehearsal_grounds':('Rehearsal Grounds','A bright outdoor rehearsal meadow beside colorful striped circus tents, wooden benches, ropes, hoops and mild sunlight, with open safe practice space.'),
 'performer_caravans':('Performer Caravans','A line of ornate hand-painted travelling wagons and restful timber carts on a broad rural road, surrounded by trees and gentle evening gas lantern light.'),
 'curiosity_cabinet':('Cabinet of Curiosities','An elegant old cabinet room with glass display cases containing mysterious theatrical masks, clockwork toys and carefully arranged curious objects, no readable labels.'),
 'administration_office':('Administration Office','A practical wood-paneled carnival office with blank ledger books, a rolled unlettered performance poster, vintage desk and a warm brass lamp.'),
 'medical_wagon':('Medical Wagon','A clean fictional period travelling first-aid wagon with orderly linens, a washstand, closed cabinets and bright calm natural light, no graphic medical imagery.'),
}
# Extra background options for artistic and social scenes beyond the combat venues.
scenes.update(
 gaslit_courtyard=('Gaslit Courtyard','A cobbled historical inner courtyard under warm brass gas lamps, wrought iron balconies, a dark burgundy theatre entrance and a clear foreground.'),
 country_road=('Country Road','A rural tree-lined road at dusk with painted carnival wagons, softly rolling hills, decorative lanterns and a pale westward sky.'),
 historic_hotel=('Historic Hotel','A welcoming Belle Époque hotel lobby with carved wooden reception furniture, patterned rugs, upholstered chairs and ornate warm brass lights.'),
 snowy_town=('Snowy Small Town','An original snow-covered historical European small town with frosted tiled roofs, warm illuminated windows and softly falling snow around carnival tents.'))
# Asset catalog. All items are centered on medium gray and actual subject retained.
p=load(OLD/'prompts/prompts.json');
p.update(character_portrait='An original fictional carnival artist around 1900, $subject, performs as $archetype and has the individual visible features $traits. Preserve the exact material, complete recognizable silhouette and assigned human or supernatural anatomy. $supernatural. Authentic period theatrical costume and surroundings; vary the mood according to the particular character rather than assuming horror. No lettering, trademarks or recognizable existing fictional character.',
 biography_system='Write an original fictional biography for an adult artist of Carnival of Shadows around 1900. Preserve every assigned name, identity, species, physical manifestation, visible age, class, originating troupe, former occupation, stage persona, assigned traits and game facts. Tell a distinctive witty, warm, hopeful, mysterious or dramatic anecdote consistent with these facts. Not every life is tragic and not every clown is sinister. Do not invent real celebrity identities or change assigned mechanics. Return valid complete JSON with first_name, last_name, alias, description, biography, personality, motivation, quote, specialization_tags.',
 biography_user='Write the original fictional carnival history in $language. Assigned fixed facts: $facts. Respect the specified visible age and actual age, stage identity, appearance and troupe.',
 local_bio={'description':'$name is an original $archetype of a wandering carnival, with a history shaped by $origin.','biography':'Every performer brings a different story to the travelling stage. $name began a new chapter among the carnival wagons, forging friendships, discovering forgotten curiosities and learning the art of wonder.','motivation':'To make every performance memorable while uncovering what lies behind the curtain.','quote':'Wait until you see the next act.'},
 avatar_default='A single original fictional adult carnival artist around 1900 wearing a distinctive hand-tailored stage costume beside a softly illuminated burgundy velvet curtain. Center one individual, warm gold accents, an approachable expression and an original emblem-free background.',
 profile_portrait='A single original fictional carnival artist, $subject, in an invented historical theatrical setting around 1900. Preserve the exact authored individual, physical construction, visible age, material and silhouette. No modern objects or lettering.',
 item_portrait='WORLDBOUND GEAR ITEM. The complete original carnival object is $name. $visual. $category_prompt. Show one centered object entirely visible with generous margins against a uniform neutral medium-gray background. Use soft even lighting so the actual material and outline are readable. The object belongs to a fictional travelling theatre around 1900. No words, trademarks or technical diagrams.',
 item_system='Write fictional collector lore about an original carnival stage object around 1900. Preserve exact assigned name, visible materials, appearance, provenance and game values. No instructions for real mechanisms. Return valid complete JSON with first_name Item, last_name Dossier, alias empty, description in two sentences, personality Inanimate, biography Fictional prop catalogue, motivation None, quote empty, specialization_tags [].',
 item_user='WORLDBOUND_GEAR_DESCRIPTION. Describe this original carnival item in $language. Exact assigned appearance and name: $facts.',
 relationship_system='Write an original brief shared history of two fictional carnival artists around 1900. Respect supplied names, troupes, actual stage events, roles, morphology, personality and relationship. Use a touching, humorous or mysterious anecdote grounded in their shared history. Never change identity, game values or relationship. Return valid complete JSON with first_name Story, last_name Dossier, alias empty, description, personality Narrative, biography, motivation None, quote empty, specialization_tags [].',
 relationship_user='WORLDBOUND_RELATIONSHIP_STORY. Write the shared fictional carnival history in $language using exactly these saved facts: $facts.',
 icon='WORLDBOUND ASSET ICON. Design one complete centered original fictional theatrical emblem of the $category called $label. $description. Use readable ornament, distinctive silhouette and ample margins on uniform neutral medium gray. Fine gold, ivory, burgundy, violet or brass accents as appropriate. No words or external brands.',
 reward_background='WORLDBOUND LOCATION BACKGROUND. Depict a broad original fictional circa-1900 circus achievement scene for $label. $description. Arrange stage paraphernalia around an uncluttered empty foreground. Warm gaslight and stage fabric, no readable words.',
 location_background='WORLDBOUND LOCATION BACKGROUND. Create a broad original fictional carnival environment for $label around 1900. The location looks as follows: $scene. Context: $description. Leave an open uncluttered foreground for tactical figures. Respect its exact architectural subject and period furnishings. No modern objects, recognizable franchises or lettering.',
 enemy_prefix='WORLDBOUND ENEMY PORTRAIT. $portrait. This original fictional carnival performer retains the authored physical matter, exact actual silhouette, era and individual form. No graphic injury, real logos or recognizable existing fictional characters.',
 enemy_fallback='One original fictional carnival figure named $name, performing as $archetype around 1900. Preserve exact assigned anatomical construction, recognizable shape and period stage identity. No lettering or modern brands.',
 boss_portrait='Show a single original fictional carnival antagonist named $label. $hint. The role is $archetype. $description. Frame the complete distinctive authored anatomy in a readable square portrait in a period stage environment. Preserve the specific physical material and proportions, not a generic human. No graphic injury or real logos.',
 boss_hints={'default':'An original otherworldly theatrical antagonist with a distinctive authored stage silhouette and warm edge lighting.','mirror_maestro':'An elaborate mirror facet ensemble surrounding the original illusionist, recognizable reflective shapes and an elegant antique stage.','mistress_of_strings':'Decorative strings, small carved puppet forms and a distinct period stage identity.','clockwork_colossus':'A towering articulated brass automaton performer with nonhuman mechanical joints and enamel plates.','laughing_lantern':'An original living shadow supported by a luminous gas-lantern silhouette.','eternal_ringmaster':'An elegant immortal theatrical director on an impossible ornate stage with a curling velvet curtain.'},
 building_art='Depict the original fictional circa-1900 carnival facility named $label. $description. Render the authored type in a broad readable architectural or interior composition with subtle stage texture, no modern furnishings, brands, lettering or technical diagrams.',
 asset_lore_system='Write concise original fictional carnival collector lore in the requested language. Preserve exact assigned visible facts, no changed statistics or instructions. Return valid complete JSON with first_name Item, last_name Dossier, alias empty, description, personality Inanimate, biography Fictional catalogue entry, motivation None, quote empty, specialization_tags [].',
 asset_lore_user='WORLDBOUND_ASSET_DESCRIPTION. Original carnival asset lore in $language. Exact asset facts: $facts.',
 artifact_portrait='WORLDBOUND ARTIFACT PORTRAIT. Show one complete original fictional theatrical collectible named $name. Its category is $category, its true material is $material and its current condition is $condition. The assigned visual description is $visual. Its invented regional provenance is $region. Center only this one recognizable mask, program booklet or curio with generous margins against uniform neutral medium gray and even light. Respect the actual material, condition and silhouette. Do not add a person wearing a mask or readable printed words.',
 artifact_lore_system='Describe an original fictional historical carnival collectible using exactly the assigned visible facts. Do not invent a real provenance, changed name, ownership, restoration outcome or hidden information. Return complete valid JSON with description, first_name Item, last_name Dossier, alias empty, personality Inanimate, biography Fictional cabinet entry, motivation None, quote empty, specialization_tags [].',
 artifact_lore_user='WORLDBOUND_ARTIFACT_DESCRIPTION. Write the fictional cabinet entry in $language. Use exactly these assigned visible facts: $facts.',
 summon_portrait='A single original fictional theatrical mirror, puppet or shadow guest named $label appears in the exact assigned physical shape. $description. The centered square picture preserves the full nonhuman silhouette, period stage environment and recognizable material. No external logos or lettering.',
 identity_context='The artist’s fictional $group_label is $group_name. The assigned origin is $origin. Preserve exact individual traits and authored backstage identity: $traits.')
c=p['catalog'];c['scenes']={k:v[1] for k,v in scenes.items()};
ranks=['Common','Uncommon','Rare','Epic','Legendary','Mythic'];c['token_art']={k:[f'{n} Invitation',f'One complete centered antique circus invitation ticket with decorative {n.lower()} rank motif (no written text), warm paper and a small embossed emblem on uniform medium gray.'] for k,n in zip(('standard','elite','rare','epic','legendary','mythic'),ranks)}
c['currency_art']={k:[n,f'One complete original circus collectible representing {n}, {desc}, centered on a uniform neutral medium-gray background, no readable text.'] for k,n,desc in [('farm_marks','Golden Tickets','a small gilded blank theatrical admission ticket'),('training','Training Points','two crossed elegant rehearsal ribbons and a small star'),('promotion','Performance Points','a golden circular medal depicting a stage curtain'),('xp','Experience','a tiny star-shaped theatre award'),('faction_credits','Reputation Marks','a brass theatrical seal'),('carnival_credits','Carnival Credits','an engraved golden carnival token'),('costume_materials','Costume Materials','a folded swatch of velvet and a ribbon'),('arcane_fragments','Arcane Fragments','a faintly luminous crystal fragment'),('clockwork_components','Clockwork Components','a decorative brass toothed medallion')]}
material={'velvet':'A carefully folded burgundy velvet swatch','silk':'A softly folded length of ivory and lilac silk','wood':'A small polished piece of carved wood','porcelain':'A smoothly glazed porcelain fragment with painted decoration','brass':'A brushed brass component','glass':'A decorative transparent mirror-glass panel','wax':'A small sculpted beeswax block','paint':'A closed period pigments tin and painted sample','thread':'A neatly wound spool of silk sewing thread','clockwork_components':'An ornate decorative brass gear assembly','arcane_fragments':'A softly luminous supernatural crystal fragment','costume_materials':'A neatly folded layered selection of period costume fabric','cloth':'A folded length of woven cloth','metal':'A decorative metal component','paper':'A small stack of unprinted antique paper','fiber':'A spool of woven natural thread'}
c['material_art']={k:[k.replace('_',' ').title(),f'{v}, one complete centered collectible with generous margins against uniform neutral medium gray.'] for k,v in material.items()}
c['reward_headers']={k:[n,f'A fictional historic circus {desc}. Show an elegant blank theater ticket, warm gaslights and a clear broad composition, no readable lettering.'] for k,n,desc in [('daily','Daily Performance Contracts','ticket booth with neatly arranged props'),('weekly','Weekly Grand Acts','theatre stage with a group of decorative banners'),('achievements','Hall of Fame','wall of unlettered gilded award medallions'),('login','Daily Carnival Reward','velvet desk with a blank invitation and gold token')]}
c.update(reward_scene='carnival_grounds',generic_default='carnival_grounds',talent_scene='rehearsal_grounds',login_description='A fictional historical circus ticket booth with a complete blank invitation and embossed medallion for day $index. Warm amber light and clean foreground; no readable words.',shop_scenes={'market':'lantern_village','shop':'prop_workshop','faction':'carnival_grounds'},shop_art={'market':['After-Hours Fair','A mysterious outdoor fair counter with decorative antique objects and gaslit velvet canopy.'],'shop':['Prop and Costume Counter','A welcoming display of historical stage costume fabric, theatrical trunks and neatly arranged ornaments.'],'faction':['Troupe Exchange','A carnival trade booth with elegant original banners, display shelves and lanterns.']})
for k in c['mode_art']:
 scene={'guild-hall':'carnival_grounds','ludus':'rehearsal_grounds','campaign':'grand_circus_tent','arena':'acrobatics_arena','survival':'abandoned_theatre','trial':'hall_of_mirrors','championship':'illusionist_stage','training':'rehearsal_grounds','boss':'shadow_theatre','tower':'mirror_realm'}[k];c['mode_art'][k]=[scenes[scene][0],scene,scenes[scene][1]]
for k,scene in [('daily-boss','shadow_theatre'),('weekly-limited','hall_of_mirrors'),('weekly-allegiance','grand_circus_tent')]:c['challenge_art'][k]=[scenes[scene][0],scene,scenes[scene][1]]
c['group_art']={}
c['relic_art']={}
for k in list(c):
 if k.endswith('_description') and k not in ('login_description',):
  if k=='faction_description':c[k]='One complete centered original theatrical affiliation or existence-form emblem. $theme. $description. Decorative palette: $color. A recognizable unlettered shape on neutral medium gray.'
  elif k=='custom_faction_description':c[k]='One complete centered original theatrical troupe emblem for $name. $description. Use $color accents against neutral medium gray, no lettering.'
  elif k=='status_description':c[k]='One complete centered original theatrical emblem representing $name and its $kind. Show a clear elegant silhouette on neutral medium gray, no words.'
  elif k=='chapter_description':c[k]='A broad original fictional circa-1900 carnival environment inspired by this original story: $story.'
  elif k=='rarity_description':c[k]='One centered original circus invitation medallion for $name, rank $rank. Show an unlettered ornament on uniform medium gray with rank-appropriate color.'
  elif k=='species_description':c[k]='One complete centered abstract emblem of the exact fictional existence form $name. $description. Preserve authored shape and material as a small unlettered silhouette on medium gray.'
  elif k=='equipment_icon_description':c[k]='One complete centered original historical circus object called $name. $description. Show its exact shape and material against uniform neutral medium gray, no lettering or diagrams.'
  else:c[k]='One complete centered original fictional theatrical emblem for $name. $description. Use an identifiable decorative silhouette, elegant period ornament and generous margins against uniform neutral medium gray. No words or diagrams.'
# Exact shared icons: categories authored by cabinet and identity designers.
for row in load(MOD/'content/discovery_museum.json')['categories']:
 key,n,v=row['id'],row['name'],row['visual']
 c['relic_art'][key]={'name':n,'prompt':f'One complete original {n.lower()} collectible from a fictional historical travelling carnival around 1900. Show {v}, centered against uniform neutral medium gray, with even light, clear silhouette, generous margins and no readable letters.'}
c['group_art']={'troupe':{k:f'One complete centered fictional carnival troupe emblem with ornamental period shapes. {v} Preserve the original heraldic silhouette on uniform neutral medium gray, no text.' for k,v in troupes.items()}}
c['damage_art']={k:[k.title(),f'One complete centered unlettered emblem of {v}. Render a theatrical fantasy symbol against uniform neutral medium gray, no instructions or text.'] for k,v in {'physical':'an antique padded performance glove','arcane':'a violet magical sigil','illusion':'a mirrored theatrical mask','shadow':'a black velvet crescent with glowing outline','spectral':'a translucent lantern spirit','mechanical':'an ornamental golden gear','psychic':'an eye in a stylized radiating pattern','radiant':'a bright sunburst medallion'}.items()}
save(MOD/'prompts/prompts.json',p)
g=load(OLD/'content/generation.json');g.update(artstyle='victorian-gothic-circus',subject_visual_styles={'renderer':'carnival','group_dimension':'troupe','forms':{k:{'required':a,'default_medium':b,'protected':False} for k,(a,b) in forms.items()},'networks':{k:{'prompt':v} for k,v in troupes.items()}},module_cover_prompt='A broad original fictional European travelling carnival around 1900, with rich burgundy and cream striped tents, a gilt ornamental proscenium, colorful decorated wagons and warm gas-lantern lights. A small carved living marionette, a brass automaton and a reflective mirror being stand among human adult performers with individually chosen period costumes. Vary warm illuminated and mysterious shadowy areas, clear recognizable anatomy, no readable words or external brands.',module_logo_prompt='One complete centered original unlettered theatrical mask emblem for Carnival of Shadows, with a split ivory and brass face, curling crimson curtain ribbons and delicate gilt stars. Clear high-contrast silhouette on neutral medium gray, no readable lettering or external marks.')
save(MOD/'content/generation.json',g)
# Create a cohesive accessible dark palette. Keep functional status colors while changing background/ornamental accents.
t=load(OLD/'config/theme.json')['theme']; t.update(stylePreset='themed',background='#170e1b',text='#fff3dd',accent='#f3cb83',secondary='#d6a5e8',panel='#342030',border='#8c677c',sidebar='#201320',header='#382135',buttonStart='#f3d09a',buttonEnd='#d5a862',buttonText='#29151d',muted='#dec8cf',font='Inter, system-ui, sans-serif',headingFont='Georgia, Cambria, serif',rarityColors=['#e5d9d5','#9ce9ba','#9bd8f8','#daadf8','#ffd28b','#ffa6b9'],scenes={k:v[0] for k,v in scenes.items()},defaultScene='carnival_grounds',sceneImages={k:f'/api/modules/carnival_of_shadows/assets/{k}.svg' for k in scenes},heroImage='/api/modules/carnival_of_shadows/assets/preview.svg');t.pop('optionalCrt',None)
for k,v in list(t['colors'].items()):
 if not v.startswith('#') or len(v) not in (7,9):continue
 rgb=[int(v[i:i+2],16)/255 for i in (1,3,5)];h,s,l=colorsys.rgb_to_hls(*rgb); # actually h,l,s
 h,l,s=colorsys.rgb_to_hls(*rgb)
 if l<.25 and .46<h<.78:
  rr=colorsys.hls_to_rgb(.91 if h<.62 else .80,min(.27,l+.025),min(.32,max(.16,s*.8)))
 elif l>.44 and .44<h<.63 and s>.18:
  rr=colorsys.hls_to_rgb(.105,min(.90,max(.65,l+.05)),min(.78,max(.45,s)))
 else:continue
 t['colors'][k]='#'+''.join(f'{round(x*255):02x}' for x in rr)+v[7:]
# Text terminology is independently translated into all supported languages.
rows='''WORLD|CARNIVAL OF SHADOWS|CARNIVAL OF SHADOWS|CARNIVAL OF SHADOWS|CARNIVAL OF SHADOWS|CARNIVAL OF SHADOWS
Headquarters|Carnival Grounds|Zirkusgelände|Domaine du cirque|Recinto del circo|Area del circo
Recruit|Performer Recruitment|Artisten anwerben|Recrutement d’artistes|Reclutamiento de artistas|Reclutamento artisti
Recruitment|Performer Recruitment|Artisten anwerben|Recrutement d’artistes|Reclutamiento de artistas|Reclutamento artisti
Roster|Troupe Archive|Ensemblearchiv|Archives de la troupe|Archivo de la compañía|Archivio della compagnia
Factions|Circus Troupes|Zirkusgesellschaften|Compagnies de cirque|Compañías circenses|Compagnie circensi
Faction|Existence Form|Existenzform|Forme d’existence|Forma de existencia|Forma di esistenza
Campaign|Carnival Chronicles|Zirkuschroniken|Chroniques du cirque|Crónicas del circo|Cronache del circo
Arena|Grand Arena|Große Arena|Grande arène|Gran arena|Grande arena
Inventory|Costumes and Props|Kostüme und Requisiten|Costumes et accessoires|Vestuario y utilería|Costumi e oggetti di scena
Workshop|Prop Workshop|Requisitenwerkstatt|Atelier d’accessoires|Taller de utilería|Laboratorio di oggetti di scena
Training|Rehearsals|Proben|Répétitions|Ensayos|Prove
Dungeons|Forbidden Attractions|Verbotene Attraktionen|Attractions interdites|Atracciones prohibidas|Attrazioni proibite
Raids|Legendary Performances|Legendäre Vorstellungen|Spectacles légendaires|Actuaciones legendarias|Spettacoli leggendari
Tower|Tower of Mirrors|Spiegelturm|Tour des miroirs|Torre de espejos|Torre degli specchi
Endgame Tower|Tower of Mirrors|Spiegelturm|Tour des miroirs|Torre de espejos|Torre degli specchi
Expeditions|Carnival Tours|Zirkusreisen|Tournées du cirque|Giras del circo|Tournée del circo
Global Expeditions|Grand Tours|Große Tourneen|Grandes tournées|Grandes giras|Grandi tournée
Grand Performances|Grand Performances|Große Vorstellungen|Grands spectacles|Grandes actuaciones|Grandi spettacoli
Contracts|Performance Contracts|Auftrittsverträge|Contrats de spectacle|Contratos de actuación|Contratti di spettacolo
Achievements|Hall of Fame|Ruhmeshalle|Temple de la renommée|Salón de la fama|Sala della fama
Collection|Carnival Collection|Zirkussammlung|Collection du cirque|Colección del circo|Collezione del circo
Settlement|Carnival Facilities|Zirkuseinrichtungen|Installations du cirque|Instalaciones del circo|Strutture del circo
Museum|Cabinet of Curiosities|Kuriositätenkabinett|Cabinet de curiosités|Gabinete de curiosidades|Gabinetto delle curiosità
Discovery Journal|Performance Chronicle|Auftrittschronik|Chronique des spectacles|Crónica de actuaciones|Cronaca degli spettacoli
Recurring Dreams|Special Attractions|Spezialattraktionen|Attractions spéciales|Atracciones especiales|Attrazioni speciali
Dream Composer|Attraction Composer|Attraktionsplaner|Créateur d’attractions|Compositor de atracciones|Compositore di attrazioni
Dream Journal|Attraction Journal|Attraktionstagebuch|Journal des attractions|Diario de atracciones|Diario delle attrazioni
Regional Campaign|Tour Progress|Tourneefortschritt|Progression de tournée|Progreso de gira|Progresso della tournée
Liberation|Local acclaim|Lokaler Beifall|Acclamation locale|Aclamación local|Consenso locale
Humanitarian Support|Troupe Support|Ensembleunterstützung|Soutien de la troupe|Apoyo de la compañía|Sostegno della compagnia
Community Support|Audience Support|Publikumsunterstützung|Soutien du public|Apoyo del público|Sostegno del pubblico
Network|Troupe|Ensemble|Troupe|Compañía|Compagnia
Active dream rules|Active stage rules|Aktive Bühnenregeln|Règles de scène actives|Reglas escénicas activas|Regole di scena attive
Enter dream|Enter attraction|Attraktion betreten|Entrer dans l’attraction|Entrar en la atracción|Entra nell’attrazione
Complete recurring dreams together to discover shared memories.|Complete special attractions together to discover shared stage memories.|Schließt gemeinsam Attraktionen ab, um Bühnenerinnerungen zu entdecken.|Terminez des attractions ensemble pour découvrir des souvenirs de scène.|Completa atracciones juntos para descubrir recuerdos escénicos.|Completa le attrazioni insieme per scoprire ricordi di scena.
What remains when the dream ends?|What remains when the curtain falls?|Was bleibt, wenn der Vorhang fällt?|Que reste-t-il quand le rideau tombe ?|¿Qué queda cuando cae el telón?|Cosa rimane quando cala il sipario?
Shared Dream Memories|Shared Stage Memories|Gemeinsame Bühnenerinnerungen|Souvenirs de scène partagés|Recuerdos escénicos compartidos|Ricordi di scena condivisi
Shared dreams|Shared performances|Gemeinsame Vorstellungen|Spectacles partagés|Actuaciones compartidas|Spettacoli condivisi
Memento recovered|Curio recovered|Kuriosität geborgen|Curiosité retrouvée|Curiosidad recuperada|Curiosità ritrovata
Resistance Presence|Troupe Presence|Ensemblepräsenz|Présence de troupe|Presencia de compañía|Presenza della compagnia
Civilian Support|Audience Support|Publikumsunterstützung|Soutien du public|Apoyo del público|Sostegno del pubblico
Supply Stability|Supply Stability|Versorgungsstabilität|Stabilité des provisions|Estabilidad de suministros|Stabilità delle scorte
Network Strength|Troupe Strength|Ensemblestärke|Force de la troupe|Fuerza de la compañía|Forza della compagnia
Occupation Pressure|Local pressure|Lokaler Druck|Pression locale|Presión local|Pressione locale
Liberation Progress|Tour Progress|Tourneefortschritt|Progression de tournée|Progreso de gira|Progresso della tournée
Prerequisite communities|Prerequisite cities|Vorausgesetzte Städte|Villes prérequises|Ciudades requeridas|Città richieste
Preceding community milestone required|Previous tour milestone required|Vorheriger Tourneemeilenstein erforderlich|Jalon de tournée précédent requis|Hito de gira anterior requerido|Traguardo precedente richiesto
Community milestones|Tour milestones|Tourneemeilensteine|Jalons de tournée|Hitos de gira|Traguardi della tournée
Humanitarian · one-time|Special act · one-time|Spezialakt · einmalig|Numéro spécial · unique|Acto especial · único|Numero speciale · unico
Resistance Headquarters|Carnival Grounds|Zirkusgelände|Domaine du cirque|Recinto del circo|Area del circo
Fictional map of European-inspired regions|Fictional European tour map|Fiktive Europatournee-Karte|Carte fictive de tournée européenne|Mapa ficticio de gira europea|Mappa fittizia della tournée europea
Connections represent fictional community progress prerequisites.|Connections represent fictional tour progress prerequisites.|Verbindungen zeigen Voraussetzungen für Tourneen.|Les liens indiquent les prérequis de tournée fictive.|Las conexiones indican requisitos de la gira ficticia.|I collegamenti indicano i requisiti della tournée fittizia.
Regional recruitment permit|Tour invitation|Tourneeeinladung|Invitation de tournée|Invitación de gira|Invito alla tournée
tokens|invitations|Einladungen|invitations|invitaciones|inviti
token|invitation|Einladung|invitation|invitación|invito
Standard tokens|Common invitations|Gewöhnliche Einladungen|Invitations communes|Invitaciones comunes|Inviti comuni
PP|PP|PP|PS|PA|PS
Promotion points|Performance points|Vorstellungspunkte|Points de spectacle|Puntos de actuación|Punti spettacolo
Promotion Points|Performance Points|Vorstellungspunkte|Points de spectacle|Puntos de actuación|Punti spettacolo
Training points|Training points|Trainingspunkte|Points d’entraînement|Puntos de entrenamiento|Punti allenamento
Faction credits|Reputation marks|Rufmarken|Marques de réputation|Marcas de reputación|Marchi reputazione
Faction Credits|Reputation Marks|Rufmarken|Marques de réputation|Marcas de reputación|Marchi reputazione
Auto-farm marks|Golden tickets|Goldene Tickets|Billets dorés|Entradas doradas|Biglietti dorati
Auto-farming marks|Golden tickets|Goldene Tickets|Billets dorés|Entradas doradas|Biglietti dorati
PERSONAL NETWORK // OFFLINE|BEHIND THE CURTAIN // 1900|HINTER DEM VORHANG // 1900|DERRIÈRE LE RIDEAU // 1900|TRAS EL TELÓN // 1900|DIETRO IL SIPARIO // 1900
Black market|Twilight Fair|Dämmerjahrmarkt|Foire crépusculaire|Feria del crepúsculo|Fiera del crepuscolo
Shape a new dream|Design a new attraction|Gestalte eine neue Attraktion|Créez une attraction|Diseña una nueva atracción|Crea una nuova attrazione
A familiar place, changed|A familiar stage, changed|Eine vertraute Bühne, verändert|Une scène familière, changée|Un escenario familiar, cambiado|Un palco familiare, cambiato
Shared memories|Shared stage memories|Gemeinsame Bühnenerinnerungen|Souvenirs de scène partagés|Recuerdos escénicos compartidos|Ricordi di scena condivisi
Recovered artifacts|Recovered curiosities|Geborgene Kuriositäten|Curiosités retrouvées|Curiosidades recuperadas|Curiosità ritrovate'''
terms={l:{} for l in ['en','de','fr','es','it']}
for row in rows.splitlines():
 x=row.split('|');assert len(x)==6,x
 for i,l in enumerate(terms):terms[l][x[0]]=x[i+1]
save(MOD/'config/theme.json',{'theme':t,'terminology':terms})
# Handcrafted vector fallback scenery. Distinct architecture/props, intentionally no rendered text.
def line(x1,y1,x2,y2,c='#d9b36b',w=3):return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" fill="none"/>'
def rect(x,y,w,h,fill,stroke='#caa16c',rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def ellipse(x,y,rx,ry,fill,stroke='#dabb7c'):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def polygon(points,fill,stroke='#c7a466'):return f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def tent(x,y,w,h,cl='#902d4c'):
 return polygon(f'{x},{y+h} {x+w/2},{y} {x+w},{y+h}',cl)+polygon(f'{x+w*.21},{y+h} {x+w/2},{y} {x+w*.40},{y+h}','#e6c594')+polygon(f'{x+w*.62},{y+h} {x+w/2},{y} {x+w*.79},{y+h}','#e6c594')+rect(x+w*.08,y+h,w*.84,h*.45,cl)+rect(x+w*.43,y+h,w*.14,h*.45,'#291724')+line(x+w/2,y,x+w/2,y-32)+polygon(f'{x+w/2},{y-32} {x+w/2+44},{y-20} {x+w/2},{y-8}','#e2af62')
def lantern(x,y):return line(x,y,x,y+92,'#af8554',4)+ellipse(x,y-5,16,24,'#f3c86d','#6d463b')+ellipse(x,y-5,6,14,'#fff0bb','#fee2b0')
def house(x,y,w,h,roof='steep',col='#574452'):
 z=rect(x,y,w,h,col)
 z+=polygon(f'{x-8},{y} {x+w/2},{y-h*.43} {x+w+8},{y}', '#44283b') if roof=='steep' else ellipse(x+w/2,y,w*.55,h*.29,'#673248')
 for i in range(3):
  for j in range(2):z+=rect(x+12+i*(w-24)/3,y+15+j*(h-15)/2,max(9,w/6),max(15,h*.24),'#edc987','#b59262',3)
 return z
def mirror(x,y,w,h):return ellipse(x,y,w,h,'url(#glass)','#d5aa66')+ellipse(x,y,w*.84,h*.90,'url(#glass)','#f0d7b1')+line(x-w*.45,y+h*.35,x+w*.42,y-h*.35,'#f0e2d4',2)
def gear(x,y,r):
 z=''.join(rect(x+math.cos(a)*r-5,y+math.sin(a)*r-5,10,10,'#c7a266','#8f6849',1) for a in [i*math.pi/6 for i in range(12)])
 return z+ellipse(x,y,r,r,'#9b7955','#dabb7f')+ellipse(x,y,r*.54,r*.54,'#2c1b29')+ellipse(x,y,r*.15,r*.15,'#edc77c')
def mask(x,y,w,h,fill='#e8d2b2'):
 return f'<path d="M{x-w} {y-h*.45} Q{x} {y-h} {x+w} {y-h*.45} Q{x+w*.7} {y+h*.8} {x} {y+h} Q{x-w*.7} {y+h*.8} {x-w} {y-h*.45}Z" fill="{fill}" stroke="#d7b276" stroke-width="3"/>'+ellipse(x-w*.36,y,w*.22,h*.14,'#352135','#7d5164')+ellipse(x+w*.36,y,w*.22,h*.14,'#352135','#7d5164')+f'<path d="M{x-w*.35} {y+h*.43} Q{x} {y+h*.63} {x+w*.35} {y+h*.43}" stroke="#874458" fill="none" stroke-width="3"/>'
def wagon(x,y):return rect(x,y,145,86,'#78354e','#d1ab71',10)+rect(x+12,y+13,42,38,'#f3c783','#d1ab71',4)+rect(x+94,y+13,36,60,'#4c263d','#c19b6b',4)+ellipse(x+27,y+91,20,20,'#251824')+ellipse(x+110,y+91,20,20,'#251824')
def curtain():return '<path d="M0 0H110Q135 68 62 175L0 210ZM640 0H530Q505 68 578 175L640 210Z" fill="#781f43" stroke="#b77870" stroke-width="3"/><path d="M0 0Q180 80 320 24Q460 80 640 0" fill="none" stroke="#c2955c" stroke-width="11"/>'
def scene_svg(k):
 city=k in list(scenes)[1:13]; bright=k in ('barcelona','paris','vienna','rehearsal_grounds','carnival_grounds','lantern_village');bg='#3f2541' if not bright else '#615165';ground='#271927'; z=f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{bg}"/><stop offset="1" stop-color="#1c1524"/></linearGradient><linearGradient id="glass" x2="1" y2="1"><stop stop-color="#625173"/><stop offset=".48" stop-color="#cbbdc9"/><stop offset=".59" stop-color="#6c637f"/><stop offset="1" stop-color="#35233e"/></linearGradient></defs><rect width="640" height="360" fill="url(#sky)"/><path d="M0 256Q320 230 640 256V360H0Z" fill="{ground}"/>'
 if city and k not in ('abandoned_theatre','mirror_realm'):
  # Distinct skyline shapes, palette and motifs for every city.
  n=list(scenes).index(k); heights=[78+((n*19+i*37)%86) for i in range(5)]
  for i,h in enumerate(heights):z+=house(i*122+8,240-h,110,h,'dome' if k in ('vienna','budapest','paris') and i%2==0 else 'steep', ['#5b3b50','#634956','#54465f'][i%3])
  if k in ('venice','amsterdam','budapest'):
   z+='<path d="M0 260Q320 290 640 258V360H0Z" fill="#3b425b"/><path d="M0 273Q320 310 640 274" fill="none" stroke="#c5a771" stroke-opacity=".55" stroke-width="3"/>'
   z+='<path d="M205 275Q320 190 435 275" fill="none" stroke="#c9ab7a" stroke-width="12"/>'
  if k in ('london','prague','edinburgh'):
   z+=rect(286,62,47,145,'#392b3e')+polygon('280,62 309,24 339,62','#78415a')+ellipse(310,88,14,14,'#e6c28a')
  z+=tent(432,208,120,47)+lantern(70,167)+lantern(580,166)
 elif k in ('carnival_grounds','grand_circus_tent','rehearsal_grounds'):
  z+=tent(70,65,215,132)+tent(320,48,250,146)+lantern(39,180)+lantern(605,180)+ellipse(320,302,210,41,'#8a4c55','#e3b777')+ellipse(320,302,182,32,'#392332','#d5ab73')
 elif k in ('hall_of_mirrors','mirror_realm','illusionist_stage'):
  z+=curtain()+mirror(159,180,51,111)+mirror(320,142,76,122)+mirror(483,182,52,105)+ellipse(320,290,182,30,'#684157')+lantern(55,200)+lantern(588,200)
  if k=='illusionist_stage':z+=rect(275,245,90,35,'#602a43','#ebc37a',5)
 elif k in ('clockwork_workshop','prop_workshop'):
  z+=curtain()+rect(98,243,445,48,'#553c36')+gear(174,158,45)+gear(264,116,32)+gear(410,147,55)+gear(480,210,27)+lantern(80,182)+lantern(566,182)
 elif k in ('costume_department','mask_atelier','curiosity_cabinet'):
  z+=curtain()+rect(113,81,414,184,'#4e2e43','#d4b37b',6)+line(113,174,527,174)
  for i in range(4):
   x=165+i*101
   if k=='costume_department':z+=polygon(f'{x-25},117 {x+25},117 {x+40},154 {x+18},166 {x+15},251 {x-15},251 {x-18},166 {x-40},154','#a05267')
   elif k=='mask_atelier':z+=mask(x,127,30,31,['#ead4ad','#a94b68','#a57b55','#a0a9c5'][i])+mask(x,217,27,28,['#b89c7a','#b997cb','#d6c6b3','#883e55'][i])
   else:z+=mask(x,128,26,28)+gear(x,216,25)
 elif k in ('performer_caravans','fortune_teller_caravan','medical_wagon'):
  z+=wagon(95,165)+wagon(260,146)+wagon(425,175)+lantern(74,180)+lantern(598,180)
  if k=='fortune_teller_caravan':z+=ellipse(335,121,26,30,'#aaa0ca','#eddcb5')
 elif k=='gaslit_courtyard':
  z+=house(18,92,157,150,'steep')+house(465,92,157,150,'steep')+rect(200,88,240,155,'#563346')+rect(267,128,106,114,'#311927','#d6b17c',7)+lantern(194,126)+lantern(446,126)
  z+=''.join(line(0,y,640,y,'#7b5863',1) for y in range(264,360,22))
 elif k=='country_road':
  z+='<path d="M0 200Q110 120 230 195T470 173T640 176V260H0Z" fill="#435044"/><path d="M245 360L400 190L495 190L570 360Z" fill="#72615a"/>'
  z+=wagon(95,160)+wagon(310,179)+lantern(76,184)
 elif k=='historic_hotel':
  z+=curtain()+rect(122,76,396,170,'#59374c')+mirror(320,135,58,66)+rect(198,223,248,53,'#75445c','#d7bb88',7)
  z+=rect(108,210,75,47,'#923d59','#d7bb88',9)+rect(457,210,75,47,'#923d59','#d7bb88',9)+lantern(93,143)+lantern(548,143)
 elif k=='snowy_town':
  z+='<path d="M0 251Q190 222 380 251T640 245V360H0Z" fill="#b5acbe"/>'
  for i in range(4):
   x=23+i*151;z+=house(x,120,128,127,'steep','#55495d')+polygon(f'{x-8},120 {x+64},65 {x+136},120','#e5dbe2')
  z+=tent(241,186,158,78)+lantern(48,180)+lantern(588,180)
  z+=''.join(ellipse((i*97)%640,(i*43)%250,1.3,1.3,'#fff5ee','#fff5ee') for i in range(42))
 elif k=='acrobatics_arena':
  z+=curtain()+line(120,54,520,54,'#dabb7c',6)+line(185,54,196,180)+line(265,54,254,180)+line(196,180,254,180,'#d9b36b',7)+line(390,54,392,201)+line(462,54,460,201)+line(392,201,460,201,'#d9b36b',7)+ellipse(320,283,198,45,'#6d4155','#e3c18d')
 elif k in ('marionette_theatre','shadow_theatre','abandoned_theatre'):
  z+=curtain()+rect(143,80,354,192,'#3e2e44','#dabc79',8)+rect(162,100,316,153,'#6c4a61','#bd935f',3)
  for i in range(3):
   x=222+i*98;z+=line(x,86,x,126,'#c8af81',1)+ellipse(x,145,15,20,'#c8a47f' if k=='marionette_theatre' else '#251a30')+line(x,165,x,206,'#d8b67f' if k=='marionette_theatre' else '#23192c',10)+line(x-25,188,x+25,188,'#b58c69' if k=='marionette_theatre' else '#23192c',8)+line(x,206,x-13,232,'#af8865',7)+line(x,206,x+13,232,'#af8865',7)
 else:
  z+=curtain()+rect(145,110,350,164,'#553a4b','#c4a06b',6)+rect(190,224,255,42,'#4b3438')+rect(245,198,140,26,'#d9bf9f')+lantern(415,149)
 return z+'<rect x="4" y="4" width="632" height="352" rx="8" fill="none" stroke="#caa96b" stroke-width="3" opacity=".8"/></svg>'
for k in scenes:(MOD/'assets'/f'{k}.svg').write_text(scene_svg(k))
preview=scene_svg('carnival_grounds').replace('</svg>',curtain()+mask(320,112,54,51,'#f2dfb6')+'</svg>');(MOD/'assets/preview.svg').write_text(preview)
logo='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect x="4" y="4" width="248" height="248" rx="26" fill="#2a1325" stroke="#d6ab66" stroke-width="5"/>'+mask(128,115,78,82,'#e8c89b')+polygon('128,16 137,35 158,38 143,52 147,74 128,63 109,74 113,52 98,38 119,35','#e0ad68')+'<path d="M31 204Q78 238 128 217Q178 238 225 204" fill="none" stroke="#bc745e" stroke-width="12"/></svg>'
(MOD/'assets/logo.svg').write_text(logo)
print('Created',len(scenes),'original scene SVGs plus preview and logo; 14 anatomical forms and',len(troupes),'troupe palettes')
