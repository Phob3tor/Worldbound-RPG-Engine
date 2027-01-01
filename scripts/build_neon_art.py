"""Original Neon Divide visual system; produces module-scoped artwork and natural prompts."""
from pathlib import Path
import json, random, colorsys, math
R=Path(__file__).resolve().parents[1]
M=R/'modules/neon_divide'
def read(p):return json.loads(p.read_text())
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
forms={
'humans':"An adult human with completely natural human anatomy, assigned features, skin and clothing. No unassigned visible implants; only explicitly installed external modifications appear.",
'lightly_augmented_humans':"A predominantly organic adult with natural human anatomy and only the specifically assigned limited visible augmentations. Avoid random mechanical limbs.",
'cyborgs':"An individual with a mixture of organic anatomy and the specifically authored mechanical components; keep all assigned remaining natural features and limb locations.",
'full_conversion_cyborgs':"An individual whose predominantly artificial body houses a human consciousness; show the specified artificial surfaces and articulated structures, retaining only the authored organic features.",
'androids':"An artificial being with visible crafted, articulated structures and exact authored silhouette. Realistic material texture does not mean biological skin; no generic human substitution.",
'synthetic_organisms':"An artificially created biomechanical organism with the precise authored synthetic tissues, structural forms and visible bioengineered surfaces; not automatically metallic or human.",
'bioengineered_humans':"An adult organic human with the exact authored biological modifications and natural features; do not introduce electronic or metal parts unless actually specified.",
'clones':"An individual adult artificially grown human with their unique biology, face, clothing and visual age, not copies of other people; no unassigned visible cyberware.",
'transferred_minds':"A consciousness in a distinct artificial carrier, preserving the assigned carrier silhouette, materials and articulation rather than assuming ordinary living flesh.",
'digital_entities':"A nonhuman digital consciousness with its actual luminous geometry, translucent forms and recognizable authored silhouette; no generic human, face or limbs unless specified.",
'holographic_beings':"A fictional manifested consciousness made from its exact authored projected light geometry, layered translucence and visual silhouette. No ordinary human replacement.",
'autonomous_machines':"An autonomous intelligent machine of the exact assigned nonhuman construction, geometry, material, articulated components and complete recognisable silhouette. Do not invent a humanoid body where none exists."
}
aff={
'megacorporations':"Pristine glass, cool ivory, polished onyx and turquoise architectural reflections.",
'street_syndicates':"Layered practical recycled textiles, worn urban concrete and warm orange accent lights.",
'ghost_network':"Quiet indigo surroundings, faint violet geometric signal motifs and softly diffuse illumination.",
'chrome_legion':"Brushed chrome, dark blue utilitarian materials and crisp silver-blue edge light.",
'organic_resistance':"Natural fabrics, leaf-green accents and warm daylight with very restrained electronic imagery.",
'synthetic_collective':"Clean matte synthetic surfaces, soft aquamarine illumination and communal art.",
'black_market_federation':"Colorful stalls, repurposed equipment housings and mixed amber and violet accents.",
'neon_nomads':"Weathered travel fabrics, mobile shelters, golden sunset and distant cyan city reflections.",
'biotech_consortium':"Translucent luminous samples in sealed display vessels, soft green and lavender medical architecture.",
'corporate_security':"Structured protective clothing, orderly blue-gray architecture and restrained orange light.",
'underground_clinics':"Warm welcoming low-cost clinic rooms, sea-green walls, closed medical storage and clear illumination.",
'digital_ascendants':"Abstract luminance, iridescent geometric forms, deep violet and luminous cyan without text."
}
scenes={
'neon_hub':('Underground Network','A broad community headquarters in an original megacity. Repurposed concrete rooms open toward neon-lit architecture with warm work lights and a clean, welcoming center.'),
'glass_district':('Glass District','Sunlit towers of reflective turquoise glass, broad pedestrian terraces, open plazas and understated elegant gardens.'),
'chrome_quarter':('Chrome Quarter','A lived-in artisan neighborhood of brushed-metal storefronts, translucent awnings and visible fictional component displays.'),
'neon_market':('Neon Market','An exuberant market of small stalls and layered colorful illuminated geometric signs without words, awnings and repurposed furniture.'),
'lower_city':('Lower City','Busy low-rise homes under elevated urban architecture, laundry balconies, weathered masonry and quiet warm social spaces.'),
'synthetic_gardens':('Synthetic Gardens','A bright artificial ecosystem of sculpted plants, translucent greenhouse roofs, reflecting ponds and a wide open pathway in daylight.'),
'signal_district':('Signal District','Architectural halls of translucent geometric projections, cyan light strips and abstract luminous installations, no legible code or diagrams.'),
'old_metro':('Old Metro','An abandoned fictional underground transit hall with wide tiled platform, clean open center, old railcar silhouette and amber emergency lamps.'),
'industrial_basin':('Industrial Basin','Sweeping factory roofs, huge painted storage cylinders and industrial architecture at dawn, with atmospheric orange and silver light.'),
'biosector':('Biosector','A peaceful speculative science district with enclosed gardens, glass galleries, clean interiors, sealed display samples and spring daylight.'),
'nomad_perimeter':('Nomad Perimeter','A ring of colorful mobile shelters, open desert-edge road, weathered windbreaks, sunset and a distant vast skyline.'),
'entertainment_mile':('Entertainment Mile','Imaginative clubs and tiny theatres, electric violet and magenta façades, soft reflections and broad pedestrian square.'),
'null_zone':('Null Zone','An original fictional malfunctioning virtual landscape of interrupted glowing geometric planes and suspended translucent forms, no actual networking details.'),
'underground_clinic':('Underground Clinic','A welcoming small futuristic community clinic with warm task lighting, closed cabinets and neat examination furnishings.'),
'cyberware_workshop':('Cyberware Workshop','A spacious original fictional component showroom and workshop, matte panels, organized cases and decorative closed modules, no technical plans.'),
'robotics_laboratory':('Robotics Laboratory','A bright fictional research studio with intact artificial sculptures, clean glass partitions and neatly arranged display modules, no assembly diagrams.'),
'signal_control_center':('Signal Control Center','A quiet studio containing abstract unlettered display panels and sculptural holograms, luminous violet and blue details.'),
'cybernetics_research_department':('Cybernetics Research Department','A glazed collaboration studio with fictional sculptural component exhibits, luminous desk lamps and clean daylight.'),
'biotech_laboratory':('Biotech Laboratory','A clean speculative studio with decorative sealed glass vessels, green plant displays and diffused neutral lighting, no practical procedures.'),
'training_facility':('Training Facility','A spacious indoor practice hall with soft padded floor, safety barriers, recessed cyan panels and wide free floor space.'),
'drone_workshop':('Drone Workshop','A neatly arranged exhibition of intact small fictional hovering helpers and gentle rounded support robots, no construction diagrams.'),
'medical_center':('Medical Center','A calm modern treatment lounge with clean furnishings, linen, closed storage and soft warm daylight, no clinical imagery.'),
'information_exchange':('Information Exchange','A shared public information lounge with seating, abstract illuminated panels and vibrant community art.'),
'equipment_storage':('Equipment Storage','A well-organized depot with closed modular cases, metallic shelving and orderly equipment silhouettes.'),
'virtual_simulation_room':('Virtual Simulation Room','A broad fictional immersive hall with translucent floating shapes and soft blue-violet luminous floor grids.'),
'residential_quarters':('Residential Quarters','Comfortable apartments with ordinary household objects, private plants, soft daylight and warm neutral textiles overlooking the city.'),
'operations_center':('Operations Center','A fictional planning room with a large abstract architectural city relief and curved communal tables; no technical plans.'),
'daylight_plaza':('Daylight Plaza','A busy sunlit public square under transparently shaded walkways, public art and friendly seating.'),
'roof_garden':('Roof Garden','A quiet elevated green garden, plants and reflective pools against distant futuristic towers in golden light.'),
'community_cafe':('Community Café','A warm everyday neighborhood café with coffee cups, mismatched furniture, plants and pink sunset behind wide windows.'),
'virtual_crossroads':('Virtual Crossroads','A surreal original virtual plaza made of overlapping geometric light planes and deep indigo space, ethereal but readable.'),
}
# Support may add further scenarios. Prompts are explicit for every catalog location.
base=read(R/'modules/carnival_of_shadows/prompts/prompts.json')
p={
'character_portrait':'An original fictional individual living in a future megacity, $subject, working as $archetype with the actual visible traits $traits. Preserve exact assigned bodily construction, visible age and actual installed exterior modifications. $supernatural. Distinct personal clothes and relatable urban surroundings. No unassigned implants or franchise likenesses.',
'biography_system':'Write the fictional biography of an adult or artificial individual from Neon Divide. Preserve every assigned name, identity, body form, original identity, actual visible implants, age, class, affiliation, occupation, origin and game facts. Include varied humorous, optimistic, practical, kind or skeptical personalities, not just tragedy. Explain attitudes to technology and identity only from supplied facts. Do not invent installed augmentations, change statistics, or describe real technical or medical procedures. Return valid complete JSON with first_name, last_name, alias, description, biography, personality, motivation, quote, specialization_tags.',
'biography_user':'Write an original fictional biography in $language. Exact authoritative facts: $facts. Respect original identity, actual body and visible age; invent no unassigned modifications.',
'local_bio':{'description':'$name is an original $archetype from $origin.','biography':'$name builds a life in the city, shaped by friendships, decisions and changing opportunities. Their personal identity is more than their physical construction.','motivation':'To choose a meaningful future on their own terms.','quote':'Identity is something we live.'},
'avatar_default':'An original adult inhabitant of a future city wearing a distinctive practical outfit in a softly illuminated street café. Unique individual features, gentle cyan reflections and natural material textures, no unassigned modifications, words or existing franchises.',
'profile_portrait':'An original fictional individual, $subject, in an original future megacity. Preserve exact body type, specified exterior augmentation, actual appearance, age and clothing. Never add arbitrary mechanical anatomy or open body cavities.',
'item_portrait':'WORLDBOUND GEAR ITEM. The complete original fictional object is $name. $visual. $category_prompt. Show one complete centered product with a neutral medium-gray background, generous margins and even diffuse lighting; clear silhouette and materials. No words, trademarks, technical blueprints or practical instructions.',
'item_system':'Write original fictional catalog lore about an item in Neon Divide. Preserve fixed name, appearance, materials, game effects and origin. Do not provide practical design or fabrication guidance. Return valid complete JSON with first_name Item, last_name Dossier, alias empty, description in two sentences, personality Inanimate, biography Fictional item database, motivation None, quote empty, specialization_tags [].',
'item_user':'WORLDBOUND_GEAR_DESCRIPTION. Describe this original fictional item in $language using exactly these assigned facts: $facts.',
'relationship_system':'Write an original brief shared history of two fictional Neon Divide individuals. Respect identities, actual recorded shared experiences, motivations and saved association; technology opinions can differ without moral ranking. No real technical instructions. Return complete valid JSON with first_name Story, last_name Dossier, alias empty, description, biography, personality Narrative, motivation None, quote empty, specialization_tags [].',
'relationship_user':'WORLDBOUND_RELATIONSHIP_STORY. Write the shared fictional history in $language using only the supplied facts: $facts.',
'icon':'WORLDBOUND ASSET ICON. Create one complete centered original emblem of the $category called $label. $description. Clean stylized geometric lines, readable distinct shape, cyberpunk colors and neutral medium-gray background. No words, trademark or practical plans.',
'reward_background':'WORLDBOUND LOCATION BACKGROUND. Depict a broad original futuristic city reward scene for $label. $description. Clear foreground and balanced cyan, amber and violet light. No words or external brands.',
'location_background':'WORLDBOUND LOCATION BACKGROUND. Create a broad original futuristic environment called $label. The location looks as follows: $scene. Context: $description. Leave an open foreground for fictional tactical figures, no words, technical diagrams or external brands.',
'enemy_prefix':'WORLDBOUND ENEMY PORTRAIT. $portrait. Preserve exact authored body morphology, material and only assigned exterior modifications, an original fictional inhabitant, no graphic injury, logos or technical blueprints.',
'enemy_fallback':'An original fictional city antagonist named $name, working as $archetype. Distinct authored body and individual visual appearance, no unassigned implants, no external brands.',
'boss_portrait':'One complete original fictional antagonist named $label. $hint. Their role is $archetype. $description. Preserve actual assigned silhouette and physical material in a readable square portrait. No graphic injury, real logos or technical details.',
'boss_hints':{'default':'An original future-city antagonist with distinctive role-specific material, silhouette and clear cinematic light.','the_chrome_architect':'An imposing fictional individual with authored brushed-metal augmentations and remaining specified organic features.','neural_sovereign':'An invented artificial consciousness manifesting in distinctive luminous digital geometry.','helix_prototype':'An original biomechanical organism with distinct adaptive surfaces and organic shapes.','the_silent_core':'A self-aware nonhuman machine with exact authored geometric structure and soft cyan illumination.','the_divided_mind':'An original digital consciousness composed of separated translucent luminous shapes.'},
'building_art':'Depict the original fictional city facility $label. $description. A broad, clear architectural composition with diverse everyday life and original design, no lettering or construction instructions.',
'asset_lore_system':'Write concise fictional lore about an assigned original city asset. Preserve exact game facts, visible materials and subject. No real practical technical descriptions. Return valid complete JSON with first_name Item, last_name Dossier, alias empty, description, biography, personality Inanimate, motivation None, quote empty, specialization_tags [].',
'asset_lore_user':'WORLDBOUND_ARTIFACT_DESCRIPTION. Write the fictional entry in $language from precisely these facts: $facts.',
'summon_portrait':'One original fictional temporary support construct called $label. $description. Complete distinct authored silhouette, centered on neutral medium gray, no text, instructions or plans.',
'portrait_traits':base['portrait_traits'],'fixed_identity_tags':True,'identity_context':'The inhabitant’s fictional $group_label is $group_name. Their assigned origin is $origin. Preserve exact visual identity: $traits.'
}
c={'scenes':{k:v[1] for k,v in scenes.items()}}
def item(n,d):return [n,f'{d}. Show one complete centered object with generous margins and even light on a neutral medium-gray background; no readable words.']
c['token_art']={k:item(n+' Credential',f'An original unlettered fictional {n.lower()} rank futuristic access badge in a distinct color and geometric shape') for k,n in [('standard','Common'),('elite','Elite'),('rare','Rare'),('epic','Epic'),('legendary','Legendary'),('mythic','Mythic')]}
c['currency_art']={k:item(n,d) for k,n,d in [
('farm_marks','Operation Marks','An orange geometric operation voucher'),('training','Training Points','A cyan chevron-shaped training medal'),('promotion','Promotion Points','A silver and violet achievement token'),('xp','Experience','A luminous blue geometric star'),('faction_credits','District Marks','A district alliance emblem'),('network_credits','Network Credits','A brushed metallic credit tile'),('cyberware_materials','Cyberware Materials','A sealed assortment of abstract metallic parts'),('technical_components','Technical Components','A compact sealed futuristic component'),('research_data','Research Data','An unlettered translucent data tile'),('biotech_resources','Biotech Resources','A sealed stylized green sample vessel'),('district_marks','District Marks','A distinctive city district medallion')]}
c['material_art']={k:item(k.replace('_',' ').title(),d) for k,d in {
'metal':'A brushed metallic material sample','cloth':'A folded length of technical textile','fiber':'A spool of synthetic woven filament','polymer':'A smooth matte polymer sample','glass':'A translucent glass panel','alloy':'A polished alloy sample','circuit':'A sealed decorative futuristic component','biofiber':'A fictional flexible synthetic organic sample','technical_components':'A complete sealed futuristic component','cyberware_materials':'A sealed assemblage of abstract stylized parts','research_data':'A luminous unlettered data tile','biotech_resources':'A sealed green display vial','district_marks':'A geometric medallion','synthetic_tissue':'A sealed fictional material sample','ceramic':'A smooth ceramic panel','energy_cell':'A fictional glowing sealed cell'}.items()}
c['reward_headers']={k:[n,f'An original futuristic {d}, with atmospheric light and an open composition, no lettering.'] for k,n,d in [('daily','Daily Network Contracts','community information lounge with luminous desk'),('weekly','Weekly Operations','city overview at dawn'),('achievements','Network Achievements','gallery of abstract angular medallions'),('login','Daily Network Reward','welcome desk with an unlettered credential tile')]}
c.update(reward_scene='neon_hub',generic_default='neon_hub',talent_scene='training_facility',login_description='An original futuristic welcome desk with an abstract unlettered credential and embossed medallion for day $index. Clean atmospheric light and clear foreground.',shop_scenes={'market':'neon_market','shop':'equipment_storage','faction':'glass_district'},shop_art={'market':['Neon Exchange',scenes['neon_market'][1]],'shop':['Equipment Counter',scenes['equipment_storage'][1]],'faction':['District Exchange',scenes['glass_district'][1]]})
modes={'guild-hall':'neon_hub','ludus':'training_facility','campaign':'lower_city','arena':'training_facility','survival':'old_metro','trial':'virtual_simulation_room','championship':'glass_district','training':'training_facility','boss':'industrial_basin','tower':'signal_district'}
c['mode_art']={k:[scenes[v][0],v,scenes[v][1]] for k,v in modes.items()}
c['challenge_art']={k:[scenes[v][0],v,scenes[v][1]] for k,v in [('daily-boss','industrial_basin'),('weekly-limited','null_zone'),('weekly-allegiance','glass_district')]}
c['additional_categories']=['damage','category','talent','talent-tree','talent-background','achievement','fame','scene-mode','challenge','group','resource','summon','item-set','craft-station','craft-category','recipe','socket','component','enchantment']
for k in ('talent','talent_tree','damage','category','achievement','fame','group','craft_station','craft_category','recipe','socket','component','enchantment','resource','item_set','equipment_icon'):
 c[k+'_description']='A single complete centered original futuristic emblem for $name. $description. Distinct geometric silhouette against uniform neutral medium gray, no words or technical plans.'
c['ability_description']='One complete centered original futuristic emblem representing the $category ability $name. $description. Clear fictional graphic symbol, neutral medium gray, no text or instructions.'
c['class_description']='One complete centered orig​​inal future-city professional emblem for $name. $description. Clear geometric silhouette on neutral medium gray, no lettering.'.replace('\u200b','')
c['status_description']='One complete centered original fictional emblem for $name and its $kind effect. Clear graphic shape on neutral medium gray.'
c['faction_description']='A complete centered original affiliation emblem. $theme. $description. Accent color $color, on neutral medium gray with no lettering.'
c['custom_faction_description']='One complete centered invented organization emblem for $name. $description. Use $color accents against neutral medium gray.'
c['chapter_description']='A broad original imagined city environment based on this fictional story: $story.'
c['rarity_description']='One original centered unlettered futuristic credential for $name, rank $rank, distinct geometric color on neutral medium gray.'
c['species_description']='One complete centered original emblem of the assigned body type $name. $description. Preserve recognizable morphology and material on neutral medium gray.'
c['group_art']={'affiliation':{k:f'One complete centered original abstract affiliation emblem with a distinctive recognizable silhouette. {v} Neutral medium gray background, no wording.' for k,v in aff.items()}}
c['damage_art']={k:item(k.title(),f'An abstract fictional circular emblem suggesting {v}') for k,v in {'physical':'impact rings','ballistic':'stylized momentum marks without weapon imagery','electrical':'a cyan energy wave','thermal':'a warm orange gradient','chemical':'a sealed abstract sample','digital':'a violet fragmented polygon','kinetic':'an abstract ripple','biological':'a green organic spiral','energy':'a luminous blue starburst'}.items()}
p['catalog']=c
save(M/'prompts/prompts.json',p)
g={'defaults':{},'workflow_profiles':{},'prompt_prefix':'','prompt_suffix':'','image_formats':{'portrait':'jpeg','item':'jpeg','icon':'jpeg','background':'jpeg'},'artstyle':'cinematic-cyberpunk-photography','reusable_portrait_policy':'identity','catalog_equipment_icons':True,'subject_visual_styles':{'renderer':'neon','group_dimension':'affiliation','forms':{k:{'required':d,'default_medium':'Original cinematic futuristic photography, believable surfaces, soft atmospheric lighting and faithful exact body morphology.','protected':False} for k,d in forms.items()},'networks':{k:{'prompt':v} for k,v in aff.items()}},'module_cover_prompt':'A sweeping original future megacity with reflective glass towers, neon markets, ordinary residential terraces, and an illuminated rooftop garden at dusk. An original organic adult, a distinct chrome artificial being, and a geometric luminescent nonhuman consciousness appear in the foreground with individualized clothing or material cues. Cinematic blue, cyan, magenta and amber light, readable silhouettes, no existing franchises or written text.','module_logo_prompt':'One original centered unlettered emblem with two complementary halves: a glowing cyan geometric circuit-like spiral and violet organic leaf silhouette, edged with amber and charcoal facets. Complete centered graphic on neutral medium gray, no text or trademarks.','shared_assets':{}}
save(M/'content/generation.json',g)
# Palette uses established dark legible tokens, supplemented with scoped cyan/magenta/orange accents.
t=read(R/'modules/galactic-dominion/config/theme.json')['theme']
t.update(background='#0b101b',text='#eaf5fa',accent='#74e9f4',secondary='#f3a5e8',panel='#172439',border='#4b627b',sidebar='#101726',header='#16263d',buttonStart='#86eff6',buttonEnd='#64bed8',buttonText='#081c24',muted='#c0d3de',headingFont='Inter, system-ui, sans-serif',scenes={k:v[0] for k,v in scenes.items()},defaultScene='neon_hub',sceneImages={k:f'/api/modules/neon_divide/assets/{k}.svg' for k in scenes},heroImage='/api/modules/neon_divide/assets/preview.svg')
# Preserve the tested dark theme foreground/background luminance separation.
old=read(R/'modules/carnival_of_shadows/config/theme.json')['theme']; colors={}
for k,v in old['colors'].items():
 if not v.startswith('#') or len(v) not in (7,9):colors[k]=v;continue
 h,l,s=colorsys.rgb_to_hls(*(int(v[i:i+2],16)/255 for i in (1,3,5)))
 if l<.40 and (.68<h or .0<h<.05):h=.62;s=min(.42,max(.18,s));l=min(.37,l)
 elif .05<h<.18 and l>.45:h=.51;s=max(.40,min(.85,s));l=max(.64,l)
 elif l>.50 and .70<h<.97:h=.80;l=max(.65,l)
 rgb=colorsys.hls_to_rgb(h,l,s);colors[k]='#'+''.join(f'{round(x*255):02x}' for x in rgb)+v[7:]
t['colors']=colors;t['rarityColors']=['#e6f4f8','#9ce9ba','#9bd8f8','#daa5fa','#ffd28b','#ffa6b9']
terms={l:{} for l in ['en','de','fr','es','it']}
rows="""WORLD|NEON DIVIDE|NEON DIVIDE|NEON DIVIDE|NEON DIVIDE|NEON DIVIDE
Headquarters|Underground Network|Untergrundnetzwerk|Réseau clandestin|Red clandestina|Rete clandestina
Recruit|Contact Recruitment|Kontaktrekrutierung|Recrutement de contacts|Reclutamiento de contactos|Reclutamento contatti
Recruitment|Contact Recruitment|Kontaktrekrutierung|Recrutement de contacts|Reclutamiento de contactos|Reclutamento contatti
Roster|Personnel Database|Personaldatenbank|Base du personnel|Base de personal|Database del personale
Campaign|City Chronicles|Stadtchroniken|Chroniques urbaines|Crónicas urbanas|Cronache cittadine
Arena|Underground Arena|Untergrundarena|Arène clandestine|Arena clandestina|Arena clandestina
Dungeons|Restricted Sectors|Gesperrte Sektoren|Secteurs restreints|Sectores restringidos|Settori riservati
Raids|Corporate Operations|Konzernoperationen|Opérations corporatives|Operaciones corporativas|Operazioni aziendali
Tower|Signal Tower|Signalturm|Tour du signal|Torre de señal|Torre del segnale
Endgame Tower|Signal Tower|Signalturm|Tour du signal|Torre de señal|Torre del segnale
Contracts|Network Contracts|Netzwerkverträge|Contrats réseau|Contratos de red|Contratti di rete
Expeditions|District Operations|Bezirksoperationen|Opérations de district|Operaciones de distrito|Operazioni distrettuali
Training|Simulation Center|Simulationszentrum|Centre de simulation|Centro de simulación|Centro di simulazione
Inventory|Equipment Database|Ausrüstungsdatenbank|Base d’équipement|Base de equipo|Database equipaggiamento
Workshop|Equipment Workshop|Ausrüstungswerkstatt|Atelier d’équipement|Taller de equipamiento|Officina equipaggiamento
Settlement|Network Facilities|Netzwerkeinrichtungen|Installations du réseau|Instalaciones de red|Strutture di rete
Cyberware|Cyberware|Cyberware|Cyberware|Ciberimplantes|Cyberware
Regional Campaign|District Reputation|Bezirksruf|Réputation de district|Reputación de distrito|Reputazione distrettuale
Factions|City Affiliations|Stadtfraktionen|Affiliations urbaines|Afiliaciones urbanas|Affiliazioni cittadine
Faction|Body Form|Körperform|Forme corporelle|Forma corporal|Forma corporea
Black market|Neon Exchange|Neonbörse|Marché néon|Mercado neón|Mercato neon
PERSONAL NETWORK // OFFLINE|NEON DIVIDE // LOCAL|NEON DIVIDE // LOKAL|NEON DIVIDE // LOCAL|NEON DIVIDE // LOCAL|NEON DIVIDE // LOCALE
tokens|credentials|Zugangsdaten|titres d’accès|credenciales|credenziali
token|credential|Zugang|titre d’accès|credencial|credenziale
Standard tokens|Common Credentials|Gewöhnliche Zugangsdaten|Titres d’accès communs|Credenciales comunes|Credenziali comuni
Faction Credits|District Marks|Bezirksmarken|Marques de district|Marcas de distrito|Marchi distrettuali
Auto-farm marks|Operation Marks|Operationsmarken|Marques d’opération|Marcas de operación|Marchi operativi
Recurring Dreams|Virtual Arena|Virtuelle Arena|Arène virtuelle|Arena virtual|Arena virtuale
Dream Composer|Simulation Designer|Simulationsdesigner|Créateur de simulation|Diseñador de simulación|Designer simulazione
Dream Journal|Simulation Journal|Simulationsjournal|Journal de simulation|Diario de simulación|Diario simulazione
Cyberware Trials|Cyberware Trials|Cyberware-Prüfungen|Essais cyberware|Pruebas de ciberimplantes|Prove cyberware
Synthetic Challenges|Synthetic Challenges|Synthetische Prüfungen|Défis synthétiques|Desafíos sintéticos|Sfide sintetiche
Implant Research Projects|Implant Research Projects|Implantatforschung|Recherche d’implants|Investigación de implantes|Ricerca impianti
Promotion points|Network Credits|Netzwerk-Credits|Crédits réseau|Créditos de red|Crediti di rete
Promotion Points|Network Credits|Netzwerk-Credits|Crédits réseau|Créditos de red|Crediti di rete
PP|NC|NC|CR|CR|CR
Training points|Training Points|Trainingspunkte|Points d’entraînement|Puntos de entrenamiento|Punti di allenamento"""
for row in rows.splitlines():
 a=row.split('|');assert len(a)==6
 for i,l in enumerate(terms):terms[l][a[0]]=a[i+1]
save(M/'config/theme.json',{'theme':t,'terminology':terms})
save(R/'scripts/neon-art-locales.json',terms)
# Independent geometric SVG fallback environments, not renderings of actual technology.
def rect(x,y,w,h,fill,stroke='none',rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def line(x,y,x2,y2,c,w=2):return f'<path d="M{x} {y}L{x2} {y2}" stroke="{c}" stroke-width="{w}" fill="none"/>'
def poly(pts,c,st='none'):return f'<polygon points="{pts}" fill="{c}" stroke="{st}" stroke-width="2"/>'
def ellipse(x,y,rx,ry,c,st='none'):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{st}" stroke-width="2"/>'
def export(name,body,sky='#132439',ground='#142232'):
 (M/'assets'/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{ground}"/></linearGradient><radialGradient id="glow"><stop stop-color="#6ce8ed" stop-opacity=".24"/><stop offset="1" stop-color="#6ce8ed" stop-opacity="0"/></radialGradient></defs><rect width="960" height="540" fill="url(#sky)"/>{body}</svg>\n')
def tower(r,x,y,w,h,col,lum):
 z=rect(x,y,w,h,col,'#47677f',3)+poly(f'{x},{y} {x+w*.15},{y-22} {x+w*.85},{y-22} {x+w},{y}',col,'#58758b')
 for yy in range(y+16,int(y+h-12),28):
  for xx in range(x+10,int(x+w-10),22):
   if r.random()<.58:z+=rect(xx,yy,12,5,lum,rx=1)
 return z
def scene_art(k,i):
 r=random.Random(119000+i); warm=i%4==0; day=k in {'glass_district','synthetic_gardens','biosector','daylight_plaza','roof_garden','residential_quarters'}
 sky='#577b98' if day else ('#3b2d46' if warm else '#111c37')
 ground='#638c9c' if day else '#151e38'; lum=['#72d9e7','#f4acdd','#eab16e','#94cdb9'][i%4]
 city=''.join(tower(r,x,180+r.randrange(-105,88),r.randrange(50,100),350,'#2c4156' if day else '#192844',lum) for x in range(-40,970,90))
 city+=poly('0,375 960,375 960,540 0,540','#27364d' if day else '#101c2f')
 for x in range(-100,1100,150):city+=line(480,373,x,540,'#517184',1)
 for y in range(400,540,36):city+=line(0,y,960,y,'#46546a',1)
 if k in {'synthetic_gardens','roof_garden','biosector','daylight_plaza'}:
  for x in [125,275,690,830]:
   city+=ellipse(x,380,67,31,'#445f60','#91c7ad')+ellipse(x,345,44,58,'#477f6d','#95c7a6')+rect(x-5,378,10,47,'#60483e')
 elif k in {'neon_market','entertainment_mile','chrome_quarter','lower_city','nomad_perimeter'}:
  for x in [86,292,680]:
   city+=rect(x,260,150,155,'#263944','#6798a8',5)+rect(x+13,280,124,27,lum,rx=5)+rect(x+15,333,118,66,'#40516a','#7795ad')
 elif k in {'signal_district','null_zone','virtual_crossroads','virtual_simulation_room'}:
  for j in range(8):
   xx=80+j*112;yy=150+r.randrange(-75,100)
   city+=poly(f'{xx},{yy} {xx+52},{yy-44} {xx+104},{yy} {xx+52},{yy+44}','#31516b',lum)+line(xx+52,yy-44,xx+52,yy+44,lum)
 else:
  city+=rect(108,150,744,240,'#22384e','#475c7c',12)
  for j in range(3):
   city+=rect(149+j*230,185,196,124,'#334d63',lum,7)+rect(162+j*230,205,170,7,lum,rx=2)
  city+=rect(300,331,360,68,'#30445b','#62849a',8)+rect(313,342,334,7,lum,rx=3)
 city+=ellipse(482,320,340,185,'url(#glow)')
 export(k,city,sky,ground)
 return city
for i,k in enumerate(scenes):scene_art(k,i)
# Deliberate cover composition with layered metropolitan silhouettes and original emblems.
cover=scene_art('neon_hub',0)
cover+=poly('480,120 620,240 480,360 340,240','#24364c','#71e6ef')+ellipse(480,240,92,92,'#182a3f','#f4a8eb')+poly('480,165 545,240 480,315 415,240','#266681','#a5f4ed')+line(480,165,480,315,'#e6b7ef',5)
export('preview',cover,'#1c3554','#18293f')
export('logo',ellipse(480,270,178,150,'#222e42','#71e6ef')+poly('480,140 632,270 480,400 328,270','#283d56','#f3ace8')+ellipse(480,270,96,96,'#142d40','#69d9e5')+poly('480,204 550,270 480,336 410,270','#40a8b7','#c8fcf0')+line(480,204,480,336,'#eab3f3',8),'#1c2432','#263748')
