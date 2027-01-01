#!/usr/bin/env python3
"""Deterministic authoring for the original Worldbound Galactic Dominion content.
The output is plain module JSON, never executed by the module loader.
"""
import json,copy,re
from pathlib import Path
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/galactic-dominion'
OLD=ROOT/'modules/legends-of-olympus'
def orig(key):return json.loads((OLD/key).read_text())
def out(key,data):
    p=OUT/key;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def rows(*values):return [{'value':v,'weight':1} for v in values]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}
def tr(en,ger):de[en]=ger;return en
def translabel(id):return id.replace('_',' ').title()
# class id, title, German title, role, secondary, preferred stats, main type, second type,
# primary resource (+ optional thermal headroom), signature profession silhouette, localized occupation
CLASS=[
('vanguard','Vanguard','Vorhut','tank','support','vitality endurance strength','kinetic','energy','stamina','layered cobalt combat armor, broad hexagonal energy barrier and reinforced forearm plates','schwere Schutzrüstung und breiter Energieschild'),
('shock_trooper','Shock Trooper','Stoßtruppsoldat','damage','tank','strength dexterity endurance','plasma','kinetic','ammunition heat','segmented assault suit and compact fictional plasma emitter','segmentierter Sturmanzug und Plasmaemitter'),
('marksman','Marksman','Präzisionsschütze','damage','control','dexterity perception agility','kinetic','energy','ammunition','precision optic and slim reinforced combat coat','Präzisionsoptik und schlanker Kampfanzug'),
('heavy_gunner','Heavy Gunner','Schwerer Schütze','damage','control','strength endurance perception','thermal','plasma','ammunition heat','heavy industrial exosuit, exposed radiator fins and fictional oversized pulse cannon','Industrieexoskelett mit Kühlrippen'),
('infiltrator','Infiltrator','Infiltrator','damage','control','agility dexterity perception','chemical','kinetic','tactical_focus','adaptive graphite cloak with refractive panels and compact scanners','graphitfarbener Tarnanzug und Sensoren'),
('cyber_operative','Cyber Operative','Cyberoperateur','control','support','intelligence perception discipline','electrical','psionic','energy','wearable holographic terminal, modular circuitry and sensor cables','Hologrammterminal und modulare Schaltkreise'),
('combat_medic','Combat Medic','Kampfmediziner','healer','support','intelligence willpower dexterity','biological','energy','nanite_capacity','sterile field medical harness, luminous diagnostic scanner and relief insignia','Medizingeschirr und Diagnostikscanner'),
('engineer','Engineer','Ingenieur','support','tank','intelligence discipline dexterity','energy','electrical','reactor_power','technical utility suit with tool-pods and a floating repair bot','Technikanzug und schwebende Reparaturdrohne'),
('mechanized_specialist','Mechanized Specialist','Mech-Spezialist','tank','damage','strength endurance intelligence','kinetic','thermal','reactor_power heat','massive articulated powered armor with servo pistons and shoulder lights','Servo-Panzerung und Schulterleuchten'),
('bounty_hunter','Bounty Hunter','Kopfgeldjäger','damage','control','perception dexterity agility','kinetic','radiation','tactical_focus','individualized weathered armor, holo-contract transceiver and scanning visor','verwetterte Rüstung und Vertragsempfänger'),
('saboteur','Saboteur','Saboteur','control','damage','intelligence agility perception','chemical','electrical','energy','industrial stealth harness with orange warning LEDs and diagnostic probes','Tarntragegeschirr und Diagnosegeräte'),
('field_commander','Field Commander','Feldkommandant','support','tank','charisma discipline perception','kinetic','energy','tactical_focus','formal command suit, floating tactical star map and rankless holo badge','Kommandoanzug und Sternenkarte'),
('psionic_adept','Psionic Adept','Psioniker','control','damage','willpower intelligence discipline','psionic','gravitational','psionic_charge','levitating luminous psychic focus rings and sensor-threaded ceremonial clothing','schwebende Fokusringe und Sensorengewand'),
('biotech_specialist','Biotech Specialist','Biotech-Spezialist','healer','control','intelligence vitality willpower','biological','chemical','nanite_capacity','organic translucent bioluminescent suit and living medical symbionts','biolumineszenter Schutzanzug und lebende Symbionten'),
('drone_controller','Drone Controller','Drohnenoperator','support','damage','intelligence perception dexterity','electrical','kinetic','reactor_power','holographic drone command console and compact hovering fictional companion drones','Drohnenterminal und kleine Begleitdrohnen'),
('void_walker','Void Walker','Leerenwanderer','control','damage','willpower agility intelligence','void','gravitational','psionic_charge','asymmetric void-resistant mantle with violet edge diffraction and phase rings','phasenstabiler Mantel und violette Ringe'),
('energy_specialist','Energy Specialist','Energiespezialist','damage','support','intelligence dexterity discipline','energy','radiation','energy heat','glowing energy conduits, geometric shield generator and conductive suit','Energieleitungen und geometrischer Schildgenerator'),
('nanite_surgeon','Nanite Surgeon','Nanitenchirurg','healer','support','intelligence dexterity discipline','electrical','biological','nanite_capacity','precise medical manipulator gloves and visible fictional microbot halo','Manipulationshandschuhe und Mikroboroboter-Halo'),
('duelist','Duelist','Duellant','damage','tank','agility strength dexterity','plasma','kinetic','stamina','balanced energy blade hilt, reflective duel armor, elegant asymmetric plates','Energieklinge und asymmetrische Duellrüstung'),
('explorer','Explorer','Entdecker','support','control','perception endurance willpower','cryogenic','radiation','tactical_focus','modular survey suit, portable environmental instruments and specimen container','Erkundungsanzug und Umweltinstrumente')
]
CIDS=[x[0] for x in CLASS]
# id, German name, biology, origins, name convention, anatomy, class indices, resistance pair, stat, variants (name, German, positive anatomy)
SPEC=[
('terrans','Terrans','Terraner',False,'Eos Haven|Sol Gate|Rhea Habitat','Colony given name and family name','ordinary human anatomy with exactly two eyes, two ears and natural human hair; culturally diverse adult humans',
[0,1,2,3,4,5,6,7,8,9,10,11,13,14,16,17,18,19],('kinetic',.08,'radiation',-.05),'discipline',[
('Core Colonist','Kernkolonist','natural human facial proportions, adaptable modern colony clothing'),
('Frontier Colonist','Grenzkolonist','human features, practical reinforced pressure clothing and sun-weathered skin'),
('Habitat Citizen','Habitatbürger','human anatomy, understated station technician garments')]),
('synthari','Synthari','Synthari',True,'Sable Foundry|Synapse Array|Argent Dock','Chassis code and serial designation','fully artificial humanoid android, exposed articulated metal jaw and mechanical neck pistons, visible segmented chassis plates and optical sensors, no organic skin',
[0,3,5,7,8,10,11,14,16,17,19],('biological',.30,'electrical',-.19),'intelligence',[
('Industrial Chassis','Industriechassis','bulkhead-gray robot body with massive servo joints and rectangular industrial optical sensor array'),
('Diplomatic Chassis','Diplomatiechassis','polished ceramic and brass mechanical panels, expressive luminous face display and metal seams'),
('Security Chassis','Sicherheitschassis','thick matte armor plating and single horizontal optical visor, metallic hydraulic joints')]),
('augmented','Augmented','Augmentierte',False,'Neon Divide|Vesper Ward|Helix Arcology','Human given name and augmented colony surname','human anatomy with conspicuous cybernetic face plates, exposed chrome temple implants, one illuminated artificial eye and mechanical jaw or limb segments',
[0,1,2,3,4,5,6,7,8,9,10,11,14,16,17,18,19],('kinetic',.13,'electrical',-.14),'dexterity',[
('Subdermal Network','Subdermales Netzwerk','visible dark circuit patterns embedded beneath human skin and metallic cranial connectors'),
('Neural Retrofit','Neuralumbau','metal temple and neck interfaces, pronounced optical sensor and prosthetic cheek plate'),
('Heavy Augmentation','Schwere Augmentierung','large visibly mechanical shoulder, jaw plating and reinforced synthetic limbs')]),
('veyrathi','Veyrathi','Veyrathi',False,'Vhor Atrium|Pale Reach|Mirrorglass','Liquid vowel-rich lineage names','slim alien humanoid with elongated tapered cranium, enormous dark reflective almond eyes, smooth iridescent blue-lavender skin, narrow chin and finlike cranial ridges',
[2,4,5,6,7,9,11,12,13,14,15,16,17,18,19],('psionic',.20,'kinetic',-.09),'willpower',[
('Prism Line','Prismenlinie','skin refracting violet teal and pearl colors, elongated crown ridges'),
('Pale Line','Blasse Linie','nacre-white alien skin, enormous reflective eyes and pale elongated scalp'),
('Twilight Line','Dämmerlinie','iridescent indigo skin and finely branched light-sensitive ridges')]),
('kharvok','Kharvok','Kharvok',False,'Threnn Basin|Red Mesa|Vulkorr','Guttural clan names','massive broad-shouldered reptilian alien, extended armored crocodilian snout, slit-pupil amber eyes, rough scales, strong jaw with visible conical reptile teeth, reptile anatomy',
[0,1,2,3,4,8,9,10,11,13,16,18,19],('thermal',.21,'cryogenic',-.19),'strength',[
('Basalt Crest','Basaltkamm','black bulbous lava-like scales, high ridged dorsal crest'),
('Sun Scale','Sonnenschuppe','sandstone and rust scales with prominent broad facial plates'),
('Glacier Scale','Gletscherschuppe','blue-gray pebbled scales, low broad crown and pale cheek ridges')]),
('threxians','Threxians','Threxianer',True,'Xik Hive|Chitin Spires|Kri Vault','Clipped insectoid lineage syllables','distinctly nonhuman insectoid alien, hard segmented chitin exoskeleton, multi-faceted compound eyes, visibly articulated antennae, large angular mandibular mouthparts, no human nose or lips',
[0,1,2,3,4,5,7,8,9,10,13,14,18,19],('chemical',.18,'thermal',-.14),'agility',[
('Amber Shell','Bernsteinpanzer','translucent amber chitin facets, narrow antennae and gold compound eyes'),
('Obsidian Shell','Obsidianpanzer','glossy black overlapping hexagonal chitin carapace with angular dark mandibles'),
('Ivory Shell','Elfenbeinpanzer','bone-colored chitin plates, striped antennae and cobalt compound eyes')]),
('nyxari','Nyxari','Nyxari',False,'Nohr Hollow|Umbral City|Ash Lantern','Soft sibilant twilight names','dark alien skin with clear branching bioluminescent patterns, very large light-sensitive luminous eyes, swept pointed ears, elongated narrow face, subtly webbed fingers',
[2,4,5,6,9,10,11,12,13,14,15,16,17,18,19],('void',.19,'radiation',-.10),'perception',[
('Dusk Vein','Dämmerader','indigo obsidian skin intersected by cyan neon veins and pointed ear ridges'),
('Night Bloom','Nachtblüte','charcoal skin with magenta rosette-shaped luminescent freckles and luminous pupil rings'),
('Silver Trace','Silberspur','dark violet skin with silver-blue luminous maplike patterns')]),
('orynth','Orynth','Orynth',False,'Pelagic Orbit|Tide City|Nacre Reef','Open vowels and fluid tidal lineage','tall amphibian alien, broad moist amphibian face, pronounced gill slits along both sides of neck, large black webbed eyes and slick pale blue-green skin, webbed digits and translucent head fins',
[0,2,4,6,7,9,11,12,13,14,15,16,17,19],('cryogenic',.17,'thermal',-.16),'vitality',[
('Pelagic Line','Pelagische Linie','semi-translucent deep ocean skin, long external gill fans and blue glowing eyes'),
('Reef Line','Rifflinie','mottled aquamarine skin, coral-colored fins and ornate neck gills'),
('Coastal Line','Küstenlinie','slick olive-green skin, broader webbed digits and short red gills')]),
('gravari','Gravari','Gravari',False,'Anchorhold|Heavy Crown|Forge Moon','Heavy consonants and compact house names','compact squat alien humanoid adapted to extreme gravity, barrel chest, extremely wide shoulders, powerful short neck, broad bony cheeks and thick leathery brow plates',
[0,1,2,3,6,7,8,9,10,11,14,16,18,19],('gravitational',.23,'psionic',-.10),'endurance',[
('Anchor Line','Ankerlinie','stone-like thick skin, squared brow plate and compact dense musculature'),
('Pressure Clan','Druckclan','deep-set eyes in broad facial plate, dark leathery skin and immense shoulders'),
('Denseworld Kin','Schwerkraftclan','heavy armored dermal ridges and short robust arms')]),
('xelori','Xelori','Xelori',True,'Ion Veil|Radiant Coil|Spectral Ring','Resonant names and frequency registers','nonhuman being formed from visibly luminous flowing energy lattice, floating faceted crystalline core at the center of head and chest, transparent segmented containment field, no material human facial anatomy',
[5,7,11,12,14,15,16,17,19],('energy',.25,'void',-.18),'willpower',[
('Ion Stream','Ionenstrom','blue-white branching electric filaments flowing through suspended crystal lattice'),
('Solar Coil','Sonnenwindung','warm amber filament arcs and golden glowing crystalline core with plasma-like edges'),
('Violet Resonance','Violettresonanz','violet luminous concentric interference patterns and floating faceted core')]),
('mycelians','Mycelians','Mycelianer',True,'Sporehold|Pale Canopy|Mycel Vault','Organic root and spore names','nonhuman intelligent fungal organism, broad mushroom-like fleshy crown, intricate gilled structures, branching fibrous mycelium tendrils, spore-bearing organic texture, no human hair or nose',
[4,6,7,10,11,12,13,14,15,16,17,19],('biological',.22,'thermal',-.18),'vitality',[
('Canopy Colony','Kronenkolonie','large russet fungal cap with pale branching mycelium and hanging gills'),
('Luminous Colony','Leuchtkolonie','pale sculpted fungal plates with turquoise spore lights along tendrils'),
('Coral Colony','Korallenkolonie','branching ochre fungal structures with rounded coral-like stumps and translucent threads')]),
('vortaxi','Vortaxi','Vortaxi',False,'Plateau Kesh|Iron Reef|Vortax Ring','Angular armor-clan names','heavy alien with overlapping segmented natural body armor, plate-armored broad wedge-shaped skull, recessed eyes, articulated neck rings and visible bony shoulder spikes',
[0,1,2,3,7,8,9,10,11,13,14,16,18,19],('kinetic',.24,'electrical',-.10),'endurance',[
('Hammer Plate','Hammerplatte','massive blunt charcoal skull plates and broad shield-like shoulders'),
('Serrated Plate','Sägeplatte','angular brass-colored ridge plates and serrated cheek shields'),
('Pearl Plate','Perlplatte','layered bleached shell plates with smooth blue inner joints')]),
('serephids','Serephids','Serephiden',False,'Gossamer Belt|Serein Peaks|Cloud Harbor','Light melodic flight-lineage names','winged alien humanoid with two broad translucent veined membrane wings, featherless slender limbs, aerodynamic elongated ears, pale opaline skin and large mobile wing joints visible at the shoulders',
[1,2,4,5,6,9,11,12,13,14,15,16,17,18,19],('gravitational',.15,'kinetic',-.11),'agility',[
('Gossamer Wing','Gespinstflügel','glasslike pale lilac wing membranes with thin dark vein pattern'),
('Sail Wing','Segelflügel','large blue iridescent leathery membranes with warm gold wing ribs'),
('Storm Wing','Sturmflügel','smoky dark membrane wings with thin silver lightning-like vein lines')]),
('morvani','Morvani','Morvani',True,'Depth Meridian|Oth Basin|Tessellate Deep','Flowing cephalopod lineage compounds','nonhuman cephalopod alien with a rounded ridged mantle head, several unmistakable mobile facial tentacles, ringed eyes and smooth iridescent wet skin with chromatophore spots, no human mouth or nose',
[4,5,6,7,9,10,11,12,13,14,15,16,17,19],('psionic',.18,'thermal',-.13),'intelligence',[
('Chromatic Mantle','Farbmantel','smooth vividly patterned violet chromatophores and four long facial tendrils'),
('Deep Mantle','Tiefenmantel','dark translucent mantle, cyan ringed eyes, softly glowing facial tentacles'),
('Pearl Mantle','Perlmantel','pale pearlescent mantle, intricate wavy tentacles and rose-gray chromatophores')]),
('replicants','Replicants','Replikanten',False,'Helix Nursery|Renewal Vat|Gene Harbor','Adopted given names and production-line surnames','bioengineered humanoid, visible symmetrical synthetic dermal markings across cheek and neck, luminous fine artificial seams around joints, unusual colored iris bands and precise organic features',
[0,1,2,4,5,6,7,9,10,11,12,13,14,16,17,18,19],('biological',.15,'chemical',-.11),'discipline',[
('First Sequence','Erstsequenz','pale organic skin with fine biotech latticework around eyes and neck'),
('Adaptive Sequence','Adaptivsequenz','organic skin with visible turquoise and amber genetic-pattern markings and multicolored iris'),
('Legacy Sequence','Altsequenz','subtle designed symmetry and dark clearly artificial banding around temple and joints')]),
('voidborn','Voidborn','Leerengeborene',False,'Null Observatory|Eventide Drift|Rift Colony','Astral compounds and void-lineage names','exotic alien humanoid with visibly distorted outline warped by gravitational diffraction, translucent violet fissures in dark skin, floating fragments of crystalline matter around head and bright pupil-less eyes',
[2,4,5,9,10,11,12,13,14,15,16,18,19],('void',.28,'energy',-.12),'willpower',[
('Rift Touched','Rissberührt','vivid purple spatial fissures across body and shimmering discontinuous silhouette'),
('Gravitic Echo','Gravitationsecho','several floating dark crystal plates and warped light around elongated limbs'),
('Null Wanderer','Nullwanderer','deep navy translucent body edges, pale stark eyes and dark refractive halo')])
]
# Native name morphology: each culture has independent, finite offline syllables.
# Distinct medial/final syllables create first and lineage registers without names from external franchises.
NAME_PARTS={
'veyrathi':('Vae Sey Ael Thae Iri Elya Rhi Orea Neya Seli','la na ya ria thi ael lys ne ra ri','lith rith vair thal sen vyr aeth vael raan thel','Vhor Vael Rhe Seli Aeth Iri Oryn Mir Vey Nahl','is ryn vel ath el an or iel ain eth'),
'kharvok':('Khar Vor Thrak Brug Drak Ghor Zhar Ruk Torg Krun','ra za na ka ga sha dra tha va rha','zug vak grok than krog durn thar vok gar zhul','Threnn Varg Korr Zhok Ghar Khar Vorn Rukh Drok Thar','gath thok razh vren korz gorr vekk gorn akh ar'),
'threxians':("Xik Kri Thri Zhek Xal Chri Tsek Vek Skri Krik","'Thi 'Xa 'Kri 'Zen 'Tal 'Xha 'Zin 'Rik 'Chil 'Xyl","'Thal 'Zeth 'Khex 'Zor 'Tzai 'Vik 'Xek 'Tyr 'Xor 'Rhex","Xek Chik Threx Xil Vrix Tzik Kheth Zhel Xyr Trik","'Tal 'Xan 'Zeth 'Kai 'Rin 'Qel 'Rax 'Thri 'Krith 'Zai"),
'nyxari':('Nyx Sel Vel Ly Vey Noe Evi Zae Shy Syl','era iya ira ella yssa ena yne alae esha ane','en ryn lith vash nis vae vel orn ael syr','Nohr Veyl Nyx Ser Vael Voss Lyr Sevr Shade Syl','in or eth yn al ar iel ath av ian'),
'orynth':('Ory Nao Aeo Uli Eri Lue Sio Oru Mae Qae','na lue ya lia rea nne thae ane ree via','lith run ryn vos um yth lor kai rith va','Thala Oryn Naea Tide Nacre Oru Lue Voro Pehl Rhei','or yn eth ae an is il um ash o'),
'gravari':('Gor Korr Bren Durr Gral Dren Torr Berr Vorn Kral','a da dra na ya ia ga eya inna ra','mund ak bor dur gron orr helm vad mir thar','Stone Anchor Weld Kern Forge Kron Vorr Brakk Dren Khar','hold forge mark sink kin helm grav wall well bolt'),
'xelori':('Xel Iona Aen Lux Vio Ori Hel Eon Eyr Cael','ora aria ia elle yne ara iah aya eri eia','or ion ium xel ae lum eon lyr il oth','Lux Ion Nova Quar Prism Pulse Helio Lumen Aster Radi','-04 -07 -13 -18 -21 -34 -55 -71 -83 -99'),
'mycelians':('Oru Tha Myr Ero Ura Luma Brio Vira Fera Soma','una ala ula ora era ila ama ula ia ena','un os orn um il on ost oor ys ir','Thalos Spora Myce Moss Oru Luma Heli Fera Root Droma','spore lum loom bloom gill root cap thall node veil'),
'vortaxi':('Vor Tar Kax Drel Val Tor Tek Arx Zel Keth','ixa ara ia na ra za ena atha ula ela','tux tax vox zar tek rax kor xan tark lok','Kesh Targ Vort Xal Iron Plate Kel Brak Drak Tern','ax ak ium tok tar vex ith arn al hun'),
'serephids':('Sere Aeli Iri Vae Elya Sia Mira Aira Lua Neri','lia ia lina ell ae riel aya nia aria is','elian rion ius lyr aen ail oriel el ion ex','Seir Cloud Sky Aeri Gossa Vae Lume Soli Nira Teya','wing vale song veil stral sail ray wind spun fall'),
'morvani':("Oth Mor Vael Thae Oru Vash Soth Yra Mory Luth","'Ara 'Mae 'Vae 'Tha 'Lia 'Ela 'Rha 'Nae 'Vya 'Oru","'Varesh 'Uln 'Thal 'Ruun 'Vor 'Myr 'Oth 'Nyr 'Lum 'Keth","Varesh Mur Oth Thal Mor Vesh Aby Luma Keth Nyr","yn at or ath un ist um esh in al"),
'voidborn':('Vae Zyr Sha Nyx Oth Nox Ecl Rha Vex Iri','lith yth ira elle aria yss aeth vae yne ixa','or eth ax yr iel om il um yn on','Nox Void Rift Star Null Shade Gravi Echo Flux Umbra','fall crest drift ward veil wraith ray mark shade rift')}
profiles={};factions={};sets={};pools={};rules=[];synergies=[]
old_names=json.loads((ROOT/'modules/underworld-dynasty/names/names.json').read_text())
def human_pool(id,convention):
    female=old_names.get('first_female',old_names['first'])
    male=old_names.get('first_male',old_names['first'])
    surnames=list(dict.fromkeys(old_names['last'][:220]+['Voss','Hale','Morrow','Sato','Reyes','Okafor','Sen','Novik','Kade','Ortega','Zhen','Dutta','Rhea','Aster','Vale','Cross','Chen','Moreau','Nordin','Falk']))
    if id=='replicants':surnames=['Line-'+x for x in ['Nova','Aster','Helix','Vesta','Mira','Cobalt','Sable','Argent','Echo','Ember','Prism','Talon','Grove','Terra','Lumen','Gleam','Orbit','Tethys','Ion','Cinder']]+surnames[:80]
    return dict(first=list(dict.fromkeys(female+male)),first_female=female,first_male=male,first_nonbinary=list(dict.fromkeys(female[:80]+male[:80])),last=surnames,alias=['Wayfarer','Pilot','Beacon','Warden','Nomad'],naming_convention=convention)
def alien_pool(id,convention,genderless):
    if id=='synthari':
        first=[f'{p}-{n:03}' for p,n in product(['ARX','SBL','NOVA','KST','QRM','VEX','MTR','HZN','LUX','TAL','ORBX','AST'],range(101,121))]
        last=['Industrial','Custodian','Cobalt','Argent','Lattice','Relay','Calibrator','Sable','Verity','Array','Sigma','Tessellate','Oracle','Atlas','Vector','Haven','Horizon','Peregrine','Zenith','Meridian','Spectrum','Opal','Kinetic','Helix']
        return dict(first=first,last=last,alias=['Unit','Beacon','Signal','Relay','Copper'],naming_convention=convention+'; retain code and registry surname separately, never invent a human birth name.')
    stems,fem,mas,sur,ends=(x.split() for x in NAME_PARTS[id])
    def fuse(p,q):
        if q.startswith(('-',"'")):return p+q
        return p+(q[1:] if p[-1].lower()==q[0].lower() and len(q)>1 else q)
    first_f=list(dict.fromkeys(fuse(a,b) for a,b in product(stems,fem)))
    first_m=list(dict.fromkeys(fuse(a,b) for a,b in product(stems,mas)))
    first=list(dict.fromkeys(first_f+first_m))
    last=list(dict.fromkeys(fuse(a,b) for a,b in product(sur,ends)))
    d=dict(first=first,last=last,alias=['Signal','Far Star','Wayfarer','Observer','Luminary'],naming_convention=convention+'. Preserve the exact given name and lineage/register.')
    if not genderless:d.update(first_female=first_f,first_male=first_m,first_nonbinary=first)
    return d

appearance=orig('content/appearance.json')
appearance.update(origin=rows('Eos Haven','Sol Gate','Sable Foundry','Neon Divide','Vhor Atrium','Threnn Basin','Xik Hive','Nohr Hollow','Pelagic Orbit','Anchorhold','Ion Veil','Sporehold','Plateau Kesh','Gossamer Belt','Depth Meridian','Helix Nursery','Null Observatory'),
  clothes=rows('adaptive flight suit','civilian station coat','reinforced utility overalls','environment-resistant explorer suit'),
  armor_style=rows('segmented carbon ceramic armor','asymmetric layered synthetic fabric','modular composite harness'),
  accessory=rows('wrist terminal','holographic locator','compact sensor unit','none'),ornament=rows('small alloy pendant','geometric badge','none'),cultural_symbol=rows('colony crest','star chart','geometric module symbol'),
  personality=rows('analytical','curious','pragmatic','patient','protective','ambitious','unpredictable','loyal','thoughtful','idealistic','diplomatic'),
  headwear=rows('none'),training_background=rows('orbital training academy','frontier survival apprenticeship','technical habitat school','independent professional guild'),
  motivation=rows('investigate the Collapse signals','protect a relocated colony','find a missing expedition','earn autonomy','safeguard an endangered habitat','restore a former alliance'),
  body_material=rows('organic skin'),elemental_aura=rows('none'),faith=rows('secular philosophy','cosmic contemplation','community ethics'),magic_affinity=rows('none'))
# The species portrait schema takes precedence over generic human face fields.
omit_alien=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','eyebrows','facial_hair','freckles','piercing','body_build','ears','scales','horns','wings','body_material','elemental_aura','tattoo','headwear']
colors=['#64b5df','#aab8cf','#3aace0','#b9acff','#d79b5a','#eba638','#7c8bff','#44c1c6','#b8a693','#ffd06a','#a4cc88','#e49d76','#8edaf1','#80b9b7','#c18cf1','#9574e6']
for n,(id,name,german,genderless,origins,convention,anatomy,allowed,res,stat,variants) in enumerate(SPEC):
    cs=[CIDS[i] for i in allowed];bonus_stat=['attack','defense','accuracy','status_accuracy','hp','initiative','evasion','healing','defense','resistance','healing','hp','initiative','status_accuracy','status_resistance','crit'][n]
    # Species resistances moderate; none immune. Subtypes shift a secondary resistance/stat by small increments.
    strong,rs,weak,rw=res
    profile=dict(name=tr(name,german),species=id,name_pool=id,allowed_classes=cs,actual_age_max=100 if id in ['terrans','augmented','replicants'] else 260,
        portrait_hint=anatomy,description=anatomy,resistances={strong:rs,weak:rw},status_resistances={},
        attribute_bonus={stat:2},growth_bonus={stat:.035},
        appearance={'origin':rows(*origins.split('|'))},subtypes=[])
    if id in ['synthari','veyrathi','kharvok','threxians','orynth','xelori','mycelians','vortaxi','serephids','morvani','voidborn']:profile.update(portrait_pool_subtypes=True,portrait_pool_legacy=False)
    if id not in ['terrans','augmented','replicants']:
        profile['appearance'].update({k:rows('none') for k in ['hair_color','hair_texture','hair_length','hairstyle','eyebrows','facial_hair','freckles','headwear','tattoo','piercing']})
        profile['appearance'].update(body_material=rows('metal and ceramic chassis' if id=='synthari' else 'luminous energy lattice' if id=='xelori' else 'segmented chitin' if id=='threxians' else 'organic alien anatomy'))
    if genderless:
        profile.update(gender_weights={'female':1,'male':1,'nonbinary':98},portrait_pool_genderless=True,nonbiological=id in ['synthari','xelori'])
    anatomy_composition='head-and-shoulders portrait showing neck and upper torso'
    if id in ['xelori','serephids','gravari','mycelians']:anatomy_composition='pulled-back upper-body study with characteristic full silhouette and margins around head and appendages'
    if id=='morvani':anatomy_composition='chest portrait, fully show all cephalopod facial tentacles'
    if id=='threxians':anatomy_composition='pulled-back head and shoulders showing full antennae, compound eyes, mandibles and armored torso'
    if id=='orynth':anatomy_composition='head and upper torso, show neck gills and webbed fingers'
    if id=='serephids':anatomy_composition='waist-up, both full membranous wings visible, adequate framing and margin'
    profile['visual']={'anatomy':anatomy,'composition':anatomy_composition,'nonhumanoid':id not in ['terrans','augmented','replicants'],'genderless':genderless,
        'omit_traits':omit_alien if id not in ['terrans','augmented','replicants'] else [],
        'clothing':'adaptive science-fiction equipment shaped to the actual body; never obscure eyes, distinctive head anatomy, fins or appendages',
        'lighting':'clean directional cinematic illumination revealing surface structure against background',
        'environment':'fictional deep-space settlement or starship science-fiction setting'}
    for idx,(variant,ger,visual) in enumerate(variants):
        vid=id+'_'+slug(variant)
        form=visual
        # Additional selectable adaptive form is same anatomy in different environment/equipment, never reverting to a human disguise.
        f2=visual+'; field-adapted morphology with exposed distinctive anatomy in mission gear'
        profile['subtypes'].append({'id':vid,'name':tr(variant,ger),'weight':[4,3,2][idx], 'forms':[{'value':form,'weight':3},{'value':f2,'weight':1}],
            'traits':visual, 'portrait_hint':visual,'visual':{'anatomy':visual,'details':'distinct inherited '+variant.lower()+' morphology'},
            'form_visuals':{form:{'anatomy':visual},f2:{'anatomy':visual,'clothing':'mission-ready protective equipment shaped around visible alien anatomy'}},
            'appearance':{},'resistances':{strong:[.0,.015,-.015][idx]},'attribute_bonus':{['perception','endurance','agility'][idx]:1},
            'growth_bonus':{['perception','endurance','agility'][idx]:.012}})
        tr(form,ger+': charakteristische Anatomie in natürlicher Form');tr(f2,ger+': charakteristische Anatomie in Einsatzausrüstung')
    if id=='synthari':profile['status_resistances']={'poisoned':.30,'bleeding':.25,'emp_disruption':-.20,'ionized':-.14}
    elif id=='mycelians':profile['status_resistances']={'poisoned':.15,'burning':-.12}
    elif id=='xelori':profile['status_resistances']={'bleeding':.25,'shield_break':-.13}
    profiles[id]=profile
    factions[id]={'id':id,'name':name,'description':anatomy,'theme':name+' biological or chassis heritage','color':colors[n],
        'bonus_stat':bonus_stat,'bonus_two':.024,'bonus_three':.037,'bonus_four':.051,'bonus_five':.064,
        'set_id':'faction_'+id,'set_name':name+' Lineage','name_pool':id,
        'icon_prompt':'Centered single sci-fi species insignia, recognizable silhouette of '+anatomy+', polished alloy badge, neutral gray, no text'}
    sets['faction_'+id]={'name':name+' Lineage','theme':name+' technology and heritage','bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},'boss_only':True,'faction_only':True,'faction_id':id}
    tr(name+' Lineage',german+'-Abstammung')
    # Prefer thematic classes with full matrix otherwise author selectable choices.
    preferred=cs[:3] if id not in ['synthari','xelori','veyrathi','mycelians'] else [c for c in cs if c in ['engineer','cyber_operative','mechanized_specialist','drone_controller','psionic_adept','energy_specialist','biotech_specialist','void_walker']]
    rules.append({'target':'class','when':{'faction':[id]},'allow':cs,'weights':{c:3 if c in preferred else 1 for c in cs}})
    pools[id]=human_pool(id,convention) if id in ['terrans','augmented','replicants'] else alien_pool(id,convention,genderless)

# Independent factions are selection dimensions, not species. No forced affiliation or naming override.
GOV=[
('terran_union','Terran Union','Terranische Union','Coalition of self-governing former human colonies open to all citizens.','Föderation selbstverwalteter Kolonien, offen für alle Bürger.','attack'),
('astral_directorate','Astral Directorate','Astraldirektorat','Technocratic power administered by autonomous research councils.','Technokratische Großmacht autonomer Forschungsräte.','accuracy'),
('black_meridian','Black Meridian','Schwarzer Meridian','Guild of mercenaries, navigators and independent contract hunters.','Gilde für Söldner, Navigatoren und freie Kopfgeldjäger.','crit'),
('helix_consortium','Helix Consortium','Helix-Konsortium','Consortium of biotech laboratories and habitat researchers.','Verbund biotechnologischer Labore und Habitatforscher.','healing'),
('free_systems_coalition','Free Systems Coalition','Koalition Freier Systeme','Mutual defense and commerce pact among independent worlds.','Verteidigungs- und Handelsbündnis unabhängiger Welten.','defense'),
('iron_covenant','Iron Covenant','Eiserner Bund','Industrial civilization organized around shipyards and resource communes.','Industriezivilisation auf Basis von Werften und Ressourcenkommunen.','defense'),
('synaptic_collective','Synaptic Collective','Synaptisches Kollektiv','Network of artificial minds and allied biological ambassadors.','Netz künstlicher Geister mit biologischen Verbündeten.','status_accuracy'),
('crimson_orbit','Crimson Orbit','Karmesinorbit','Loose league of independent raiders, blockade runners and free traders.','Lose Liga unabhängiger Freibeuter, Blockadebrecher und Händler.','initiative'),
('veiled_assembly','The Veiled Assembly','Die Verhüllte Versammlung','Reclusive diplomatic assembly decoding relics beneath the Pale Reach.','Zurückgezogene Diplomatenversammlung für die Relikte der Blassen Weite.','status_resistance'),
('frontier_alliance','Frontier Alliance','Grenzweltallianz','Association of pioneers, survey crews and frontier habitats.','Verband von Pionieren, Erkundungsteams und Grenzhabitaten.','healing'),
('eclipse_syndicate','Eclipse Syndicate','Eklipse-Syndikat','Secretive interstellar trade network with divided loyalties.','Geheimes Handelsnetz mit geteilten Loyalitäten.','evasion'),
('null_order','The Null Order','Null-Orden','Order of explorers and philosophers investigating the mysterious Null lattice.','Orden von Entdeckern und Philosophen, die das Null-Gitter untersuchen.','resistance')]
grouping=[{'id':'government','name':tr('Galactic Power','Galaktische Macht'),'members':[]}]
for n,(gid,name,ger,desc,descde,stat) in enumerate(GOV):
    tr(name,ger);tr(desc,descde)
    grouping[0]['members'].append({'id':gid,'name':name,'description':desc,'color':colors[n],'weight':1,'icon_prompt':'Distinct center-framed science fiction political crest of '+name+', '+desc+' Isolated metallic holographic badge on neutral gray.'})
    synergies.append({'id':'gd_power_'+gid,'name':tr(name+' Accord',ger+'-Abkommen'),'description':tr('Two or more members of '+name+' coordinate operations.','Mindestens zwei Mitglieder der '+ger+' koordinieren Einsätze.'),'groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'government':{'members':{gid:2}}},'effects':[{'type':'stat','stat':stat,'power':.022}]})
for i,(a,b,stat) in enumerate([('vanguard','combat_medic','defense'),('shock_trooper','field_commander','attack'),('marksman','bounty_hunter','accuracy'),('heavy_gunner','engineer','attack'),('cyber_operative','drone_controller','status_accuracy'),('mechanized_specialist','nanite_surgeon','defense'),('psionic_adept','void_walker','status_accuracy'),('biotech_specialist','explorer','healing'),('infiltrator','saboteur','initiative'),('energy_specialist','duelist','crit')]):
    na=next(c[1] for c in CLASS if c[0]==a);nb=next(c[1] for c in CLASS if c[0]==b)
    synergies.append({'id':f'gd_class_synergy_{i}','name':tr(f'{na} / {nb} Link',f'{de.get(na,na)} / {de.get(nb,nb)}-Verbindung'),'description':tr('Two complementary specialists share a bounded combat bonus.','Zwei einander ergänzende Spezialisten erhalten einen begrenzten Kampfbonus.'),'groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.026}]})

dmg=['kinetic','energy','plasma','thermal','cryogenic','electrical','radiation','chemical','biological','psionic','gravitational','void']
for a,b in zip(dmg,'Kinetisch Energie Plasma Thermisch Kryogen Elektrisch Strahlung Chemisch Biologisch Psionisch Gravitation Leere'.split()):tr(a,b);tr(a.title(),b)
classes=[]
for id,name,ger,role,second,pref,typ,typ2,res,visual,visual_de in CLASS:
    tr(name,ger)
    title=name+' Discipline'
    tr(title,ger+'-Disziplin')
    desc=tr(name+' specializes in '+visual+'.',ger+' spezialisiert sich auf '+visual_de+'.')
    role_label={'tank':'Tank','control':'Control','support':'Support','damage':'Damage','healer':'Healer'}[role]
    classes.append(dict(id=id,name=name,role=role,secondary_role=second,role_label=role_label,description=desc,
        preferred=pref.split(),tags=[typ,typ2,role],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'uses' if role in ['control','support'] else 'damage','defense' if role=='tank' else 'healing_power' if role=='healer' else 'status_accuracy' if role=='control' else 'attack'],
        icon='target',portrait_hint=visual,icon_prompt='A single centered holographic silhouette of '+visual+'; neutral medium gray, no lettering.',
        gear_recommendation=visual,resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))
factions_doc=orig('content/factions.json');factions_doc.update(factions=factions,sets=sets,label='Species',label_plural='Species',group_label='Species',tiers=[[0,'Visitor'],[15,'Associate'],[50,'Ally'],[120,'Envoy'],[250,'Representative'],[450,'Luminary']],shop_supplies={'id':'supplies','name':'Habitat Supply Chest','tier':1,'cost':4,'kind':'materials','materials':{'components':6,'alloy':1,'cores':1}})
out('content/species.json',profiles)
out('content/factions.json',factions_doc)
out('content/classes.json',classes)
out('content/appearance.json',appearance)
out('content/compatibility.json',{'version':1,'rules':rules})
out('content/groupings.json',grouping)
out('content/synergies.json',synergies)
out('names/names.json',{'pool_policy':'strict',**{k:v for k,v in pools['terrans'].items() if k!='naming_convention'},'pools':pools})
out('content/damage_types.json',dmg)
out('content/mastery.json',{c['id']:c['mastery'][0] for c in classes})
# Existing engine supports bounded stat/status effects; keep explicit generic legacy
# identifiers used by combat actions and boss logic, but use setting-specific labels.
# class roles use the engine's controller vocabulary.
for c in classes:
    if c['role']=='control':c['role']='controller';c['mastery'][1]='effects'
    if c['secondary_role']=='control':c['secondary_role']='controller'
    if c['role']=='healer':c['mastery'][2]='hp'
    if c['id']=='drone_controller':c['role']='summoner'
    if c['id']=='heavy_gunner':c['role']='burst_damage';c['mastery'][1]='crits'
    c['role_label']={'controller':'Control','burst_damage':'Burst Damage','summoner':'Summoner'}.get(c['role'],c['role_label'])
for p in profiles.values():
    # The shipped species validation limits innate stat bonuses to core attributes.
    for key in ['attribute_bonus','growth_bonus']:
        if 'discipline' in p[key]:p[key]['willpower']=p[key].pop('discipline')
out('content/species.json',profiles)
out('content/classes.json',classes)
out('content/mastery.json',{c['id']:c['mastery'] for c in classes})

# Canonical damage-specific status mechanics. Shield break is defense and incoming
# damage vulnerability, not a fictional promise to directly remove an absorb pool.
STATUS=[
('burning','Thermal Burn','Thermische Verbrennung','negative','thermal',{},.036,0,2,{}),
('frozen','Frozen','Gefroren','negative','cryogenic',{'initiative':-.24,'evasion':-.10},0,0,1,{}),
('shocked','Shock','Stromschock','negative','electrical',{'accuracy':-.15},.020,0,1,{}),
('poisoned','Toxin Exposure','Toxinbelastung','negative','chemical',{},.029,0,2,{}),
('bleeding','Structural Leak','Strukturleck','negative','kinetic',{},.025,0,2,{}),
('silenced','Systems Muted','Systeme stumm','negative','psionic',{},0,0,1,{'silence':True}),
('rooted','Anchored','Verankert','negative','gravitational',{'initiative':-.20,'evasion':-.14},0,0,1,{}),
('feared','Panic Signal','Panikwelle','negative','psionic',{'attack':-.15,'accuracy':-.10},0,0,1,{}),
('blinded','Sensor Flare','Sensorblendung','negative','energy',{'accuracy':-.23},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','kinetic',{'attack':-.18},0,0,1,{}),
('regenerating','Regenerative Field','Regenerationsfeld','positive','biological',{},0,.036,1,{}),
('shielded','Energy Shield','Energieschild','positive','energy',{'damage_taken':-.12},0,0,1,{}),
('inspired','Coordinated','Koordiniert','positive','kinetic',{'attack':.10,'accuracy':.08},0,0,1,{}),
('empowered','Power Amplification','Leistungsverstärkung','positive','energy',{'attack':.18},0,0,1,{}),
('enraged','Redline Rush','Grenzlast','positive','thermal',{'attack':.22,'defense':-.15},0,0,1,{}),
('blessed','Adaptive Dampening','Adaptive Dämpfung','positive','energy',{'status_resistance':.14,'defense':.10},0,0,1,{}),
('corrupted','Corrupted Circuit','Korrupter Schaltkreis','negative','void',{'defense':-.12},.022,0,1,{}),
('mana_drain','Charge Depletion','Ladungsverlust','negative','energy',{'attack':-.10,'status_accuracy':-.12},0,0,1,{}),
('spell_vulnerability','Field Vulnerability','Feldverwundbarkeit','negative','energy',{'damage_taken':.18},0,0,1,{}),
('stunned','Disoriented','Desorientiert','negative','kinetic',{},0,0,1,{'stun':True}),
('exposed','Armor Gap','Panzerlücke','negative','kinetic',{'defense':-.20},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','cryogenic',{'initiative':-.22},0,0,1,{}),
('temporary_immunity','Signal Isolation','Signalisolierung','positive','electrical',{},0,0,1,{'immunity':True}),
('counterattack','Reactive Defense','Reaktive Verteidigung','positive','kinetic',{},0,0,1,{'counter':True}),
('guarded','Guard Formation','Schutzformation','positive','kinetic',{'defense':.18},0,0,1,{}),
('haste','Reflex Boost','Reflexverstärkung','positive','biological',{'initiative':.22},0,0,1,{}),
('focused','Sensor Focus','Sensorfokus','positive','energy',{'accuracy':.16,'crit':.07},0,0,1,{}),
('marked','Target Painted','Zielmarkierung','negative','kinetic',{'damage_taken':.15},0,0,1,{}),
('warded','Interference Shield','Interferenzschutz','positive','energy',{'status_resistance':.18},0,0,1,{}),
('fortified','Adaptive Armor','Adaptive Panzerung','positive','kinetic',{'defense':.23},0,0,1,{}),
('disarmed','Emitter Disabled','Emitter deaktiviert','negative','electrical',{},0,0,1,{'disarm':True}),
('overheated','Overheated','Überhitzt','negative','thermal',{'attack':-.14,'accuracy':-.08},.017,0,1,{}),
('shield_break','Shield Break','Schildbruch','negative','plasma',{'defense':-.14,'damage_taken':.10},0,0,1,{}),
('emp_disruption','EMP Disruption','EMP-Störung','negative','electrical',{'initiative':-.15,'status_accuracy':-.12},.014,0,1,{}),
('hacked','Hacked','System gehackt','negative','electrical',{'accuracy':-.12},0,0,1,{'disarm':True}),
('radiation_sickness','Radiation Sickness','Strahlenkrankheit','negative','radiation',{'healing':-.13},.028,0,2,{}),
('cryogenic_lock','Cryogenic Lock','Kryosperre','negative','cryogenic',{'initiative':-.28},0,0,1,{'stun':True}),
('ionized','Ionized','Ionisiert','negative','electrical',{'damage_taken':.11,'evasion':-.07},.011,0,1,{}),
('corroded','Corroded','Korrodiert','negative','chemical',{'defense':-.17},.012,0,1,{}),
('nanite_repair','Nanite Repair','Nanitenreparatur','positive','biological',{'healing':.05},0,.035,1,{}),
('target_locked','Target Locked','Ziel erfasst','negative','kinetic',{'evasion':-.13,'damage_taken':.09},0,0,1,{}),
('cloaked','Cloaked','Getarnt','positive','energy',{'evasion':.21},0,0,1,{}),
('psionic_suppression','Psionic Suppression','Psionische Unterdrückung','negative','psionic',{'status_accuracy':-.20,'attack':-.08},0,0,1,{}),
('gravity_distortion','Gravity Distortion','Gravitationsverzerrung','negative','gravitational',{'initiative':-.21,'defense':-.06},0,0,1,{}),
('reactor_instability','Reactor Instability','Reaktorinstabilität','negative','radiation',{'defense':-.09},.024,0,1,{}),
('overcharged','Overcharged','Überladen','positive','energy',{'attack':.13,'status_accuracy':.09},0,0,1,{})
]
STATUS_BY_TYPE={'kinetic':'target_locked','energy':'shield_break','plasma':'overheated','thermal':'burning','cryogenic':'frozen','electrical':'emp_disruption',
'radiation':'radiation_sickness','chemical':'corroded','biological':'poisoned','psionic':'psionic_suppression','gravitational':'gravity_distortion','void':'corrupted'}
status_defs=[];st_names={};st_de={}
stats_de={'hp':'LP','attack':'Angriff','defense':'Verteidigung','initiative':'Initiative','accuracy':'Genauigkeit','evasion':'Ausweichen','crit':'Kritische Treffer','status_accuracy':'Statuseffekt-Genauigkeit','status_resistance':'Statusresistenz','resistance':'Resistenz','damage_taken':'Erlittener Schaden','healing':'Heilung'}
for id,name,ger,kind,typ,mods,dot,hot,stack,flags in STATUS:
    tr(name,ger);st_names[id]=name;st_de[id]=ger
    en=[f'{k.replace("_"," ")} {int(v*100):+d}%' for k,v in mods.items()]
    dg=[f'{stats_de.get(k,k)} {int(v*100):+d} %' for k,v in mods.items()]
    if dot:en.append(f'{dot*100:.1f}% max HP {typ} damage per turn');dg.append(f'{dot*100:.1f} % max. LP {de[typ]}-Schaden pro Zug')
    if hot:en.append(f'{hot*100:.1f}% max HP healed per turn');dg.append(f'{hot*100:.1f} % max. LP Heilung pro Zug')
    if stack>1:en.append(f'up to {stack} stacks');dg.append(f'bis zu {stack} Stapel')
    if flags.get('stun'):
        en.append('next action lost; stun guard prevents lockout');dg.append('nächste Aktion verloren; Kontrollschutz verhindert Dauerschleifen')
    if flags.get('disarm'):
        en.append('blocks attacks using disarm-sensitive damage types, not every action');dg.append('blockiert Angriffe empfindlicher Schadensarten, nicht jede Aktion')
    if flags.get('silence'):
        en.append('special abilities temporarily disabled; basic attack remains');dg.append('Spezialfähigkeiten vorübergehend gesperrt; Basisangriff bleibt')
    if flags.get('immunity'):
        en.append('negative status effects temporarily resisted');dg.append('vorübergehender Schutz vor negativen Statuseffekten')
    if flags.get('counter'):
        en.append('40% chance to counter an attacker once per action');dg.append('40 % Chance auf einen Gegenangriff pro Aktion')
    desc=tr(name+': '+('; '.join(en) or 'Temporary combat state.'),ger+': '+('; '.join(dg) or 'Vorübergehender Kampfzustand.'))
    status_defs.append(dict(id=id,name=name,kind=kind,mods=mods,dot=dot,hot=hot,stack=stack,damage_type=typ,description=desc,
        icon_prompt=name+', high-contrast color-coded single futuristic status glyph depicting '+name.lower()+', exactly centered on neutral medium grey',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('stamina','Stamina','Ausdauer','#92df9a',10,7,2,0,'Physical effort budget replenished at the start of turns.'),
('energy','Energy','Energie','#50e5ff',10,6,2,0,'Portable power reserves fuel energy systems and interference abilities.'),
('ammunition','Ammunition','Munition','#ffc96f',10,7,1,0,'Abstract ammunition reserve; tactical resupply abilities restore it.'),
('heat','Heat headroom','Wärmereserve','#ff8649',8,8,1,0,'Remaining safe thermal headroom. High-output moves consume headroom (raise heat); cooling restores it. Zero headroom blocks heat-intensive attacks.'),
('psionic_charge','Psionic Charge','Psionische Ladung','#ad79ff',10,4,1,1,'Mental focus accumulates gradually and through special actions.'),
('nanite_capacity','Nanite Capacity','Nanitenkapazität','#69f4cb',10,7,2,0,'Finite biomedical nanite capacity for healing and repairing.'),
('tactical_focus','Tactical Focus','Taktischer Fokus','#ffe47d',10,5,1,1,'Battlefield attention builds through turns and successful planning.'),
('reactor_power','Reactor Power','Reaktorleistung','#59b8ff',12,7,2,0,'Power supplied by an individual reactor for shields, drones and armor.')]
resource_defs=[];rs_name={};rs_de={}
for id,name,ger,color,max_,start,regen,gain,desc in RESOURCE:
    tr(name,ger);rs_name[id]=name;rs_de[id]=ger
    local_descriptions={'stamina':'Körperliche Leistungsreserve, regeneriert sich zu Beginn eines Zuges.','energy':'Tragbare Energiereserven speisen Systeme und Störfähigkeiten.','ammunition':'Abstrakte Munitionsreserve; Nachschubfähigkeiten füllen sie auf.','heat':'Verbleibende sichere Wärmekapazität. Leistungsstarke Fähigkeiten verbrauchen Wärmereserve (erhöhen Hitze); Kühlung stellt sie wieder her. Null Wärmereserve blockiert hitzeintensive Angriffe.','psionic_charge':'Mentale Konzentration sammelt sich über Züge und besondere Aktionen.','nanite_capacity':'Begrenzte biomedizinische Naniten für Heilung und Reparatur.','tactical_focus':'Taktische Aufmerksamkeit wächst über Züge und Planung.','reactor_power':'Reaktorleistung versorgt Schilde, Drohnen und Panzerung.'}
    tr(desc,local_descriptions[id]);resource_defs.append(dict(id=id,name=name,color=color,max=max_,start=start,regen=regen,action_gain=gain,description=desc,icon_prompt='A single bold sci-fi resource emblem: '+name+', '+color+' luminous ring, centered neutral gray'))
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:x[8].split() for x in CLASS},'groups':{'faction':{}},'default':[]})
out('content/combat_rules.json',{'basic_type':'kinetic','basic_name':tr('Pulse Strike','Impulsschlag'),'disarm_types':['kinetic','energy','plasma','thermal'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':12,'damage_per_round':.045,'damage_cap':.85,'recovery_per_round':.05,'recovery_cap':.75}})
character=orig('content/character_rules.json')
out('content/character_rules.json',character)
out('content/rarity.json',orig('content/rarity.json'))
out('content/balancing.json',orig('content/balancing.json'))

# Reusable battle-local summon templates. No persistent roster or infinite spawn.
DRONES=[
('assault_drone','Assault Drone','Angriffsdrohne','compact angular hover drone with blue emission ports','drone_controller','kinetic','damage',.68,'enemy',[{'op':'damage','type':'kinetic','power':1.05}], 'damage'),
('repair_drone','Repair Drone','Reparaturdrohne','rounded white repair drone with teal articulated fictional maintenance tools','engineer','energy','heal',.09,'ally',[{'op':'heal','power':.16},{'op':'cleanse','power':1}],'healing'),
('defense_drone','Defense Drone','Verteidigungsdrohne','broad segmented shield drone, luminous hexagonal barrier','engineer','energy','shield',.10,'ally',[{'op':'shield','power':.16},{'op':'status','status':'guarded','duration':2,'chance':1}],'protection'),
('recon_drone','Recon Drone','Aufklärungsdrohne','small triangular scanner drone with scanning violet optical emitter','drone_controller','energy','damage',.51,'enemy',[{'op':'damage','type':'energy','power':.45},{'op':'status','status':'target_locked','duration':2,'chance':.72}],'control'),
('shield_generator','Mobile Shield Generator','Mobiler Schildgenerator','floating cylindrical compact generator with rotating luminous containment rings','mechanized_specialist','energy','shield',.08,'all_allies',[{'op':'shield','power':.09}],'protection'),
('intercept_drone','Intercept Drone','Abfangdrohne','compact swept fin intercept drone with orange trim and optical array','drone_controller','plasma','damage',.72,'enemy',[{'op':'damage','type':'plasma','power':.67},{'op':'status','status':'overheated','duration':2,'chance':.60}],'damage'),
('nanite_swarm','Nanite Swarm','Nanitenschwarm','discrete silver particles forming translucent luminous swarm cloud, no humanoid body','nanite_surgeon','electrical','heal',.07,'all_allies',[{'op':'heal','power':.10},{'op':'status','status':'nanite_repair','duration':2,'chance':1}],'healing'),
('void_probe','Void Probe','Leerensonde','charcoal hovering obsidian sphere wrapped in violet refracting rings','void_walker','void','damage',.60,'enemy',[{'op':'damage','type':'void','power':.68},{'op':'status','status':'gravity_distortion','duration':2,'chance':.62}],'control'),
('bio_symbiont','Bio Symbiont','Biosymbiont','living translucent alien organic creature with green gilled appendages','biotech_specialist','biological','heal',.08,'ally',[{'op':'heal','power':.13},{'op':'status','status':'regenerating','duration':2,'chance':1}],'healing'),
('gravity_node','Gravity Node','Gravitationsknoten','floating ring assembly surrounding a luminous core with distorted star field','energy_specialist','gravitational','damage',.60,'all_enemies',[{'op':'damage','type':'gravitational','power':.43},{'op':'status','status':'slowed','duration':1,'chance':.52}],'control')]
summon_defs=[];summon_names={};summon_de={}
for i,(id,name,ger,visual,cls,typ,action,power,target,effects,priority) in enumerate(DRONES):
    summon_names[id]=tr(name,ger);summon_de[id]=ger
    summon_defs.append(dict(id=id,name=name,description=visual,portrait_hint=visual,animation=typ,archetype=cls,duration=3 if id not in ['recon_drone','void_probe'] else 2,owner_death='remove',
        stats={'hp':.33 if action=='damage' else .39,'attack':.42 if action=='damage' else .30,'defense':.64 if action=='damage' else .72,'initiative':.93 if action=='damage' else .85},
        damage_type=typ,basic_action=action,basic_power=power,abilities=[],ai_priority=priority,
        skills=[{'id':'summon_skill_gd_'+id,'name':tr(name+' Protocol',ger+'-Protokoll'),'description':tr('Temporary companion signature ability.','Signaturfähigkeit eines temporären Begleiters.'),'target':target,'category':'support' if action!='damage' else 'area' if target=='all_enemies' else 'control' if priority=='control' else 'direct','ap':2,'cooldown':2,'accuracy':.93,'critical':False,'animation':typ,'effects':effects}]))
out('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':14,'templates':summon_defs})
# Skill curricula: each line is an explicit design (EN / DE / mechanic / variation).
# Damage powers remain compatible with the original turn-based balance. Separate
# cost pools, targeting, status conditions, cooldown, self utility, effect order,
# resource priority and passive effects distinguish roles. No real-world tactics.
CURRICULA={
'vanguard':"""
Barrier Knuckle|Barrierefaust|guard_hit
Deflector Wall|Deflektorwand|guard_ally
Brace the Line|Linie sichern|teamshield
Bulkhead Discipline|Schottdisziplin|opening
Impulse Ram|Impulsramme|control:stunned
Armor Interlock|Panzerkopplung|fortify
Hold the Breach|Durchbruch halten|counter_buff
Redirection Field|Umlenkfeld|shield_heal
Kinetic Jubilee|Kinetischer Rückstoß|combo:target_locked
Mobile Bastion|Mobiler Schutzwall|teamguard
Armored Reflex|Panzerreflex|pass_counter
Adaptive Defense|Adaptive Verteidigung|resist
Defensive Sweep|Defensiver Schwung|area_debuff:weakened
Field Fortification|Feldbefestigung|shield_summon:shield_generator
Barrier Pulse|Barriereimpuls|power_disrupt:shield_break
Last Line|Letzte Linie|last_stand
Iron Resolve|Eiserne Entschlossenheit|pass_survive
Starlight Bulwark|Sternenlichtbollwerk|sanctuary
""",
'shock_trooper':"""
Plasma Jab|Plasmastoß|dual
Momentum Charge|Schwungladung|hurt
Covering Pulse|Deckungsimpuls|random:weakened
Assault Conditioning|Sturmtraining|pass_type
Scorch Step|Glutschritt|dot:overheated
Cooled Exchange|Kühlwechsel|reload
Barrier Sundering|Barrierenbrecher|control:shield_break
Impact Rush|Aufprallstoß|double
Hot Vector|Heißvektor|area_dot:burning
Breach Charge|Durchbruchsladung|burst
Thermal Discipline|Thermische Disziplin|pass_accuracy
Flank Signal|Flankensignal|mark:marked
Impulse Spiral|Impulsspirale|random:stunned
Overload Drive|Überlastantrieb|heat_burst
Emergency Withdrawal|Notrückzug|self_evasion
Interstellar Shockwave|Interstellare Schockwelle|area_combo:overheated
Tenacious Core|Hartnäckiger Kern|pass_survive
Solar Spear|Sonnenspeer|execute
""",
'marksman':"""
Optic Calibration|Optische Kalibrierung|precision
Trace Shot|Spurschuss|mark:target_locked
Still Sight|Ruhiger Blick|focus
Trajectory Memory|Bahngedächtnis|pass_crit
Twin Pulse|Doppelimpuls|double
Thread the Gap|Lückenfinder|pierce
Lock Chain|Erfassungskette|random:target_locked
Field Restock|Feldnachschub|reload
Spectral Scope|Spektralvisier|purge_focus
Pinning Beam|Fixierstrahl|control:rooted
Horizon Awareness|Horizontbewusstsein|pass_accuracy
Cold Precision|Kalte Präzision|combo:target_locked
Radiant Needle|Strahlende Nadel|secondary
Triangulation|Triangulation|teamfocus
Null Trajectory|Nulltrajektorie|power_disrupt:shield_break
Final Measure|Letzte Messung|execute
Calibrated Kill|Kalibrierter Abschluss|pass_crit_damage
Event Horizon Shot|Ereignishorizontschuss|burst
""",
'heavy_gunner':"""
Radiator Pulse|Kühlerimpuls|area
Condenser Slug|Kondensatorstoß|pierce
Coolant Cycle|Kühlmittelzyklus|reload
Thermal Buffer|Wärmepuffer|opening
Furnace Sweep|Ofenschwung|area_dot:overheated
Pulse Barrage|Impulssalve|random:burning
Plasma Bloom|Plasmablüte|dual_area
Heat Sink|Wärmesenke|cooldown
Suppressing Storm|Störsturm|area_debuff:blinded
Reactor Bellow|Reaktorbrüllen|heat_burst
Convection Reserve|Konvektionsreserve|pass_type
Containment Breach|Eindämmungsbruch|combo:shield_break
Staggering Wave|Taumelwelle|area_control:stunned
Emergency Plating|Notpanzerung|fortify
Cyclone Pulse|Zyklonimpuls|area_combo:burning
Radiator Burst|Kühlerruptur|thermal_rush
Heavy Chassis|Schweres Chassis|pass_survive
Nova Fusillade|Nova-Salve|area_ultimate
""",
'infiltrator':"""
Shadow Trace|Schattenspur|mark:marked
Refractive Cloak|Refraktiver Tarnmantel|self_evasion
Corrosive Thread|Korrosionsfaden|dot:corroded
Invisible Footwork|Unsichtbare Beinarbeit|pass_evasion
Optic Blackout|Optikausfall|control:blinded
Silent Pulse|Stummer Impuls|pierce
Mirror Relay|Spiegelrelais|steal:tactical_focus
Slip the Net|Netz entkommen|purge_focus
False Echo|Falsches Echo|random:slowed
Ambush Vector|Hinterhaltvektor|combo:marked
Ghost Frequency|Geisterfrequenz|pass_crit
Pressure Leak|Druckleck|dual
Counter-Signature|Gegensignatur|dispel
No Trace|Spurlos|heal_cloak
Vapor Needle|Dampfnadel|dot_combo:corroded
Phase Intercept|Phasenabfang|burst
Escape Contingency|Fluchtreserve|pass_survive
Dark Meridian|Dunkler Meridian|execute
""",
'cyber_operative':"""
Signal Flare|Signalblitz|control:emp_disruption
Diagnostic Patch|Diagnosepatch|cleanse
Circuit Prick|Schaltkreisstich|dot:ionized
Protocol Literacy|Protokollkunde|pass_status
Signal Spoof|Signaltäuschung|control:hacked
Power Diversion|Energieumleitung|steal:energy
Data Integrity|Datenintegrität|teamward
Electronic Cascade|Elektrische Kaskade|area_dot:ionized
Neural Handshake|Neuraler Handshake|secondary
Override Pulse|Übersteuerungsimpuls|power_disrupt:hacked
Static Countermeasure|Statische Gegenmaßnahme|pass_resist
Relay Redirect|Relaisumleitung|gift:energy
Subsystem Isolation|Subsystemisolierung|control:silenced
Integrity Check|Integritätsprüfung|teamcleanse
Signal Collapse|Signalkollaps|area_combo:emp_disruption
Cognitive Firewall|Kognitive Firewall|sanctuary
Network Observer|Netzbeobachter|pass_utility
System Override|Systemübernahme|hard_control:hacked
""",
'combat_medic':"""
Triage Scan|Triage-Scan|heal
Protective Dose|Schutzdosis|heal_shield
Bioelectric Probe|Bioelektrische Sonde|dual
Field Hygiene|Feldhygiene|pass_heal
Emergency Treatment|Notfallbehandlung|clean_heal
Pulse Stabilization|Impulsstabilisierung|teamregen
Recovery Injection|Regenerationsinjektion|hot
Medical Reserve|Medizinreserve|reload
Lifesaver Shield|Lebensretterschild|shield_heal
Trauma Response|Traumaversorgung|heal_deep
Steady Hand|Ruhige Hand|pass_resist
Radiant Dressing|Strahlender Verband|teamcleanse
Emergency Resuscitation|Notfallwiederbelebung|revive
Biological Repair|Biologische Reparatur|heal_blessed
Triage Network|Triage-Netz|groupheal
Protective Ward|Schutzfeld|teamshield
Medical Continuity|Medizinische Kontinuität|pass_roundheal
Rapid Recovery|Schnellerholung|sanctuary
""",
'engineer':"""
Conduit Spark|Leitungsfunke|mark:ionized
Shield Panel|Schildplatte|guard_ally
Modular Repair|Modulare Reparatur|heal
Apprentice Calibration|Lehrlingskalibrierung|pass_accuracy
Deploy Repair Drone|Reparaturdrohne aussetzen|summon:repair_drone
Reactor Tap|Reaktorabzweig|reload
Fault Detector|Fehlerdetektor|dispel
Insulation Field|Isolierfeld|teamward
Deploy Defense Drone|Verteidigungsdrohne aussetzen|summon:defense_drone
Conduit Resonance|Leitungsresonanz|dual_area
Workshop Protocol|Werkstattprotokoll|pass_heal
Repair Relay|Reparaturrelais|teamregen
Selective Power Share|Selektive Energieabgabe|gift:reactor_power
Grounding Mesh|Erdungsgitter|teamshield
Circuit Break|Schaltkreisbruch|power_disrupt:emp_disruption
Grid Restoration|Netzwiederherstellung|groupheal
Industrial Redundancy|Industrielle Redundanz|pass_roundheal
Autonomous Sentinel|Autonomer Wächter|shield_summon:defense_drone
""",
'mechanized_specialist':"""
Servo Impact|Servoaufprall|guard_hit
Kinetic Dampener|Kinetischer Dämpfer|guard_ally
Actuator Charge|Aktuatorladung|hurt
Chassis Integrity|Chassisintegrität|opening
Deploy Mobile Generator|Mobilgenerator aussetzen|summon:shield_generator
Servo Cooling|Servokühlung|reload
Heavy Frame|Schwerer Rahmen|fortify
Piston Rebound|Kolbenrückprall|counter_buff
Radiator Break|Kühlerbruch|control:overheated
Powered Armor Shock|Kraftpanzerschock|dual_area
Exosuit Resolve|Exoskelett-Entschlossenheit|pass_resist
Reactor Sustain|Reaktorerhalt|heal_shield
Steel Column|Stahlsäule|teamguard
Shield Transfer|Schildtransfer|teamshield
Hardlight Surge|Hartlichtschub|heat_burst
Emergency Lock|Notsperre|last_stand
Servo Survival|Servoüberleben|pass_survive
Colossus Pattern|Kolossmuster|area_control:stunned
""",
'bounty_hunter':"""
Contract Mark|Vertragsmarkierung|mark:target_locked
Tracer Pulse|Ortungsimpuls|precision
Magnetic Tether|Magnetfessel|control:rooted
Contract Savvy|Vertragskenntnis|pass_crit
Interceptor Arc|Abfangbogen|random:marked
Portable Sensor|Tragbarer Sensor|focus
Radiation Beacon|Strahlungsbake|dot:radiation_sickness
Decoy Return|Täuschkörperrückkehr|self_evasion
Pursuit Vector|Verfolgungsvektor|combo:target_locked
Vault Recovery|Tresorrückholung|steal:tactical_focus
Long Contract|Langzeitvertrag|pass_type
Contract Resolution|Vertragserfüllung|execute
Disavow Shield|Schildverwerfung|power_disrupt:shield_break
Bounty Relay|Kopfgeldrelais|teamfocus
Double Cross|Doppelkreuz|dual
Trail Collapse|Spurenzusammenbruch|area_debuff:marked
No Loose Ends|Keine offenen Enden|pass_crit_damage
Meridian's Price|Meridianpreis|burst
""",
'saboteur':"""
Impact Jam|Aufprallstörung|control:hacked
Corrosive Mote|Korrosionsmotiv|dot:corroded
Escape Route|Fluchtweg|self_evasion
Signal Discipline|Signaldisziplin|pass_status
Shield Interference|Schildinterferenz|power_disrupt:shield_break
Temporary Disconnect|Temporäre Trennung|dispel
Charge Siphon|Ladungsabfluss|drain:reactor_power
Reboot Window|Neustartfenster|cleanse
Circuit Corrosion|Schaltkreiskorrosion|area_dot:corroded
Holographic Lure|Holografischer Köder|random:blinded
Jammer Insulation|Störsenderisolierung|pass_resist
Desynchronization|Desynchronisierung|area_debuff:slowed
Fault Injection|Fehlimpuls|hard_control:emp_disruption
Reactor Friction|Reaktorreibung|secondary_dot:reactor_instability
Coil Fracture|Spulenbruch|combo:ionized
Feedback Storm|Rückkopplungssturm|area_control:stunned
Quiet Circuit|Ruhiger Schaltkreis|pass_utility
Total Desync|Totale Desynchronisierung|area_combo:hacked
""",
'field_commander':"""
Signal Advance|Vorrücksignal|mark:marked
Cover Protocol|Deckungsprotokoll|guard_ally
Coordinate Sensors|Sensoren koordinieren|teamfocus
Command Presence|Kommandopräsenz|pass_team
Strategic Withdrawal|Strategischer Rückzug|teamward
Resource Relay|Ressourcenrelais|gift:tactical_focus
Formation Lock|Formationssperre|teamguard
Cross-Link|Querverbindung|precision
Quick Rally|Schnelle Sammlung|teamcleanse
Reinforce Line|Linie verstärken|teamshield
Shared Initiative|Geteilte Initiative|pass_initiative
Priority Target|Prioritätsziel|combo:marked
Stand Together|Zusammenstehen|teamregen
Emergency Cohesion|Notfallzusammenhalt|groupheal
Rapid Orders|Schnellbefehle|team_ap
Field Momentum|Felddynamik|teamfocus_haste
Command Continuity|Kommandokontinuität|pass_survive
Grand Accord|Großes Abkommen|sanctuary
""",
'psionic_adept':"""
Mental Pulse|Mentale Welle|mark:psionic_suppression
Thought Guard|Gedankenschutz|shield_heal
Mind Needle|Gedankennadel|pierce
Cognitive Poise|Kognitive Gelassenheit|pass_status
Neural Disruption|Neurale Störung|control:silenced
Empathic Relay|Empathisches Relais|gift:psionic_charge
Gravity Thread|Gravitationsfaden|secondary_dot:gravity_distortion
Clarity Veil|Klarheitsschleier|purge_focus
Psionic Shockwave|Psionische Schockwelle|area_dot:psionic_suppression
Mental Counter|Mentale Gegenwehr|counter_buff
Inner Resonance|Innere Resonanz|pass_resist
Synaptic Break|Synapsenbruch|combo:psionic_suppression
Cognitive Convergence|Kognitive Konvergenz|groupheal
Thought Prism|Gedankenprisma|teamward
Memory Echo|Erinnerungsecho|hard_control:feared
Fractured Will|Gebrochener Wille|area_combo:psionic_suppression
Astral Silence|Astrale Stille|pass_utility
Mind Horizon|Gedankenhorizont|area_control:stunned
""",
'biotech_specialist':"""
Living Mantle|Lebender Mantel|hot
Biochemical Spark|Biochemischer Funke|dot:poisoned
Adaptive Membrane|Adaptive Membran|shield_heal
Cellular Memory|Zellgedächtnis|pass_heal
Deploy Symbiont|Symbiont aussetzen|summon:bio_symbiont
Molecular Renewal|Molekulare Erneuerung|clean_heal
Spore Cloud|Sporenwolke|area_dot:poisoned
Metabolic Reserve|Stoffwechselreserve|reload
Tissue Reconstruction|Geweberekonstruktion|heal_deep
Symbiotic Cohesion|Symbiotischer Zusammenhalt|teamregen
Organic Adaptation|Organische Anpassung|pass_resist
Mycel Relay|Myzelrelais|gift:nanite_capacity
Cellular Override|Zellübersteuerung|secondary_dot:corroded
Restorative Matrix|Wiederherstellungsmatrix|teamcleanse
Regrowth Cycle|Nachwuchszyklus|groupheal
Life Rewoven|Neugewobenes Leben|revive
Symbiotic Vigil|Symbiotische Wacht|pass_roundheal
Genesis Field|Genesisfeld|sanctuary
""",
'drone_controller':"""
Linked Signal|Verknüpftes Signal|mark:ionized
Drone Recall|Drohnenrückruf|guard_ally
Optic Ping|Optikimpuls|precision
Fleet Sync|Flottensynchronisierung|pass_team
Deploy Assault Drone|Angriffsdrohne aussetzen|summon:assault_drone
Deploy Recon Drone|Aufklärungsdrohne aussetzen|summon:recon_drone
Wingman Patch|Flügelmann-Patch|heal
Reactor Reload|Reaktoraufladung|reload
Deploy Interceptor|Abfangdrohne aussetzen|summon:intercept_drone
Distributed Sweep|Verteilter Schwung|dual_area
Distributed Processing|Verteilte Verarbeitung|pass_accuracy
Tactical Relink|Taktische Neuverknüpfung|gift:reactor_power
Formation Screen|Formationsschirm|teamguard
Ensemble Signal|Ensemblesignal|teamfocus_haste
Drone Swarm|Drohnenschwarm|shield_summon:assault_drone
Optic Sabotage|Optikstörung|area_debuff:target_locked
Redundant Link|Redundante Verbindung|pass_survive
Coordinated Protocol|Koordiniertes Protokoll|area_combo:ionized
""",
'void_walker':"""
Rift Needle|Rissnadel|dot:corrupted
Light Slip|Lichtflucht|self_evasion
Phase Rift|Phasenriss|pierce
Eventide Attunement|Dämmerungsabstimmung|pass_type
Deploy Void Probe|Leerensonde aussetzen|summon:void_probe
Gravity Well|Gravitationsbrunnen|area_debuff:gravity_distortion
Deep Rift|Tiefer Riss|control:rooted
Quantum Displacement|Quantenverschiebung|heal_cloak
Void Siphon|Leerenentzug|steal:psionic_charge
Distorted Lattice|Verzerrtes Gitter|secondary_dot:gravity_distortion
Null Awareness|Nullbewusstsein|pass_evasion
Dislocated Shadow|Verschobener Schatten|combo:corrupted
Phase Veil|Phasenschleier|teamward
Horizon Collapse|Horizontkollaps|area_combo:gravity_distortion
Absence Vortex|Abwesenheitswirbel|dual_area
Chronal Fold|Chronalfalte|hard_control:stunned
Cold Continuity|Kalte Kontinuität|pass_survive
Void Rift|Leerenriss|area_ultimate
""",
'energy_specialist':"""
Energy Bolt|Energieblitz|precision
Shield Overcharge|Schildüberladung|guard_ally
Flux Dart|Flusspfeil|mark:shield_break
Charge Retention|Ladungserhalt|pass_type
Cooling Prism|Kühlprisma|reload
Energy Siphon|Energieentzug|steal:energy
Conduction Arc|Leitungsbogen|dual
Protective Field|Schutzfeld|teamshield
Deploy Gravity Node|Gravitationsknoten aussetzen|summon:gravity_node
Radiant Cascade|Strahlende Kaskade|secondary_dot:radiation_sickness
Prism Reserve|Prismenreserve|pass_resist
Field Feedback|Feldrückkopplung|power_disrupt:ionized
Photon Ring|Photonenring|area_dot:shield_break
Overcharge Lattice|Überladungsgitter|heat_burst
Resonance Shield|Resonanzschild|teamguard
Radiation Surge|Strahlungsschub|area_combo:radiation_sickness
Field Persistence|Feldpersistenz|pass_survive
Singularity Beam|Singularitätsstrahl|thermal_rush
""",
'nanite_surgeon':"""
Nanite Flush|Nanitenspülung|clean_heal
Micro-Repair|Mikroreparatur|heal
Diagnostic Discharge|Diagnoseentladung|dot:shocked
Microscale Focus|Mikrofokus|pass_heal
Deploy Nanite Swarm|Nanitenschwarm aussetzen|summon:nanite_swarm
Circuit Seal|Schaltkreisversiegelung|heal_shield
Precision Purge|Präzisionsreinigung|cleanse
Renew Microbots|Mikrobots erneuern|reload
Complete Repair|Komplettreparatur|heal_deep
Cellular Alignment|Zellausrichtung|hot
Microbot Continuity|Mikrobot-Kontinuität|pass_roundheal
Nanite Redistribution|Nanitenumverteilung|gift:nanite_capacity
Shell Reconstruction|Hüllenrekonstruktion|fortify
Repair Broadcast|Reparaturübertragung|teamregen
Emergency Restart|Notneustart|revive
Molecular Firewall|Molekulare Firewall|sanctuary
Encoded Redundancy|Kodierte Redundanz|pass_resist
Nanite Restoration|Nanitenwiederherstellung|groupheal
""",
'duelist':"""
Luminous Edge|Leuchtkante|precision
Feint Step|Täuschschritt|self_evasion
Guard Riposte|Wachparade|guard_hit
Blade Discipline|Klingendisziplin|pass_crit
Twin Edge|Doppelkante|double
Prismatic Cut|Prismaschnitt|pierce
Kinetic Flourish|Kinetische Kür|secondary
Duelist's Stance|Duellantenhaltung|counter_buff
Momentum Slice|Schwungschnitt|hurt
Challenge Pulse|Herausforderungsimpuls|mark:target_locked
Agile Core|Beweglicher Kern|pass_evasion
Rushing Arc|Sturmbogen|random:overheated
Counterpoint|Kontrapunkt|combo:target_locked
Recovery Form|Erholungsform|heal_cloak
Luminous Sweep|Leuchtschwung|area
Mirror Strike|Spiegelschlag|power_disrupt:shield_break
Grace Under Fire|Anmut unter Feuer|pass_survive
Duel Resolution|Duellentscheidung|execute
""",
'explorer':"""
Survey Pulse|Erkundungsimpuls|mark:target_locked
Thermal Blanketing|Wärmedecke|guard_ally
Field Dressing|Feldverband|clean_heal
Pathfinder Awareness|Pfadfinderbewusstsein|pass_initiative
Cryogenic Puff|Kryogener Nebelstoß|dot:frozen
Hazard Probe|Gefahrensonde|secondary_dot:radiation_sickness
Locate Shelter|Schutzort finden|teamward
Field Resources|Feldressourcen|reload
Cold Weather Kit|Kälteausrüstung|fortify
Trace Anomaly|Anomaliespur|random:gravity_distortion
Adapted Reflex|Angepasster Reflex|pass_resist
Compass Calibration|Kompasskalibrierung|teamfocus
Expedition First Aid|Expeditionserstehilfe|groupheal
Sensor Deflection|Sensorablenkung|counter_buff
Frozen Passage|Gefrorener Durchgang|area_dot:frozen
Alien Recovery|Außerirdische Bergung|revive
Survival Instinct|Überlebensinstinkt|pass_survive
Far Frontier|Ferne Grenze|area_combo:radiation_sickness
"""}
def eff(op,power,**kw):return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,3),type=typ,**kw)
def st(id,duration=2,chance=.70,**kw):return dict(op='status',status=id,duration=duration,chance=round(chance,2),**kw)
def pmod(stat,power):return eff('passive_mod',power,stat=stat)
def spec_hit(typ,power,status,bonus=.21,**kw):return hit(typ,power,status_bonus={'status':status,'power':bonus},**kw)
ability_defs=[];class_abilities={};signature_map={}
def effect_descriptions(e):
    op=e['op'];v=e.get('power',0)
    if op=='damage':
        a=f'{e["type"].title()} ×{v:.2f}';b=f'{de[e["type"]]} ×{v:.2f}'
        extra=[
         ('pierce','defense bypass','Verteidigungsdurchdringung'),('lifesteal','life steal','Lebensentzug'),('execute','bonus vs <30% HP','Bonus gegen <30 % LP'),('hurt_bonus','bonus scaling with missing HP','Bonus bei LP-Verlust'),('crit_bonus','critical chance bonus','Kritchancebonus')]
        for k,en,ger in extra:
            if k in e:a+=f', {e[k]*100:.0f}% {en}';b+=f', {e[k]*100:.0f} % {ger}'
        if 'status_bonus' in e:
            q=e['status_bonus'];a+=f', +{q["power"]*100:.0f}% vs {st_names[q["status"]]}';b+=f', +{q["power"]*100:.0f} % gegen {st_de[q["status"]]}'
    elif op=='status':
        id=e['status'];a=f'{st_names[id]} ({e["duration"]} turns, {e["chance"]*100:.0f}% base chance)';b=f'{st_de[id]} ({e["duration"]} Züge, {e["chance"]*100:.0f} % Grundchance)'
    elif op=='summon':a=f'Summon {summon_names[e["summon"]]}';b=f'Beschwört: {summon_de[e["summon"]]}'
    elif op in ['passive_mod','passive_type','shield','heal','revive','counter','survive','round_heal','opening_shield','team_attack','passive_reflect']:
        lab={'passive_mod':('Passive '+e.get('stat',''), 'Passiv '+stats_de.get(e.get('stat',''),e.get('stat',''))),'passive_type':('Passive damage '+e.get('type',''),'Passiver Schaden '+de.get(e.get('type',''),'')),
        'shield':('Absorb shield (max HP)','Absorptionsschild (max. LP)'),'heal':('Heal max HP','Heilung max. LP'),'revive':('Revive max HP','Wiederbelebung max. LP'),
        'counter':('Counter chance','Gegenangriffschance'),'survive':('Survive once at max HP fraction','Einmal überleben mit Anteil max. LP'),
        'round_heal':('Round healing max HP','Rundenheilung max. LP'),'opening_shield':('Opening shield max HP','Startschild max. LP'),'team_attack':('Team attack','Team-Angriff'),'passive_reflect':('Reflect damage','Schadensreflexion')}[op]
        a=f'{lab[0]} {v*100:.1f}%';b=f'{lab[1]} {v*100:.1f} %'
    elif op in ['resource','drain_resource','transfer_resource']:
        label={'resource':('Restore','Wiederherstellen'),'drain_resource':('Drain','Entziehen'),'transfer_resource':('Transfer','Übertragen')}[op]
        if e.get('direction')=='give':label=('Give','Abgeben')
        a=f'{label[0]} {v} {rs_name[e["resource"]]}';b=f'{label[1]} {v} {rs_de[e["resource"]]}'
    else:
        label={'dispel':('Remove buffs','Entfernt Boni'),'cleanse':('Remove debuffs','Entfernt negative Effekte'),'ap':('Action points','Aktionspunkte'),'drain_ap':('Action point drain','Aktionspunkteentzug'),'kill_ap':('Action points on defeat','Aktionspunkte bei Sieg')}[op]
        a=f'{label[0]} {v}';b=f'{label[1]} {v}'
    if e.get('to')=='self':a+=' (self)';b+=' (selbst)'
    return a,b

def skill(cl,typ,typ2,res,idx,name,ger,code,class_index):
    main=res[0];arg=code.split(':',1)[1] if ':' in code else None;code=code.split(':',1)[0]
    # Visible class/rank tuning, not arbitrary name reskins.
    factor=1+(.012*((class_index%7)-3))+.004*(idx//4)
    d=lambda v,**kw:hit(typ,v*factor,**kw)
    d2=lambda v,**kw:hit(typ2,v*factor,**kw)
    condition=STATUS_BY_TYPE[typ]
    cat,target,cost,cd='direct','enemy',2,1
    e=[]
    if code=='precision':e=[d(1.09,crit_bonus=.08)]
    elif code=='pierce':e=[d(1.10,pierce=.21)]
    elif code=='mark':cat='debuff';e=[d(.79),st(arg,2,.75)]
    elif code=='dot':cat='dot';e=[d(.71),st(arg or condition,3,.78)]
    elif code=='secondary_dot':cat='dot';e=[d2(.88),st(arg,2,.71)]
    elif code=='control':cat='control';cost=3;cd=2;e=[d(.76),st(arg,1 if arg in ['stunned','cryogenic_lock','silenced'] else 2,.67)]
    elif code=='hard_control':cat='control';cost=4;cd=3;e=[d(.65),st(arg,1,.80),eff('drain_ap',1)]
    elif code=='area':cat,target,cost,cd='area','all_enemies',3,2;e=[d(.71)]
    elif code=='area_dot':cat,target,cost,cd='area','all_enemies',3,2;e=[d(.53),st(arg,2,.64)]
    elif code=='area_control':cat,target,cost,cd='control','all_enemies',4,3;e=[d(.49),st(arg,1,.54)]
    elif code=='area_debuff':cat,target,cost,cd='debuff','all_enemies',3,3;e=[d(.40),st(arg,2,.72)]
    elif code=='random':cat,target,cost,cd='area','random_enemies',2,1;e=[d(.80),st(arg,2 if arg!='stunned' else 1,.56)]
    elif code=='secondary':e=[d2(1.12,pierce=.10)]
    elif code=='double':cost=3;cd=2;e=[d(.60),d(.57,crit_bonus=.07)]
    elif code=='dual':e=[d(.68),d2(.39)]
    elif code=='dual_area':cat,target,cost,cd='area','all_enemies',4,3;e=[d(.49),d2(.27)]
    elif code=='hurt':cost=2;e=[d(1.03,hurt_bonus=.33)]
    elif code=='combo':cost=3;cd=2;e=[spec_hit(typ,1.14*factor,arg,.26,pierce=.12)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('overheated',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('overheated',2,.65)]
    elif code=='power_disrupt':cat,cost,cd='debuff',3,2;e=[d(.88),eff('dispel',1),st(arg,2,.75)]
    elif code=='dispel':cat,cost,cd='control',2,2;e=[eff('dispel',2),st('exposed',2,.68)]
    elif code=='drain':cat,cost,cd='control',2,2;e=[d(.62),eff('drain_resource',2,resource=arg),st('mana_drain',2,.70)]
    elif code=='steal':cat,cost,cd='control',2,2;e=[d(.76),eff('transfer_resource',2,resource=arg,direction='steal')]
    elif code=='gift':cat,target,cost,cd='support','ally',1,2;e=[eff('transfer_resource',2,resource=arg,direction='give'),st('inspired',2,1)]
    elif code=='guard_hit':cost=2;e=[d(.82),eff('shield',.10,to='self')]
    elif code=='guard_ally':cat,target,cost,cd='support','ally',2,1;e=[eff('shield',.19),st('guarded',2,1)]
    elif code=='teamshield':cat,target,cost,cd='support','all_allies',3,2;e=[eff('shield',.105)]
    elif code=='shield_heal':cat,target,cost,cd='support','ally',3,2;e=[eff('shield',.19),eff('heal',.10)]
    elif code=='heal_shield':cat,target,cost,cd='support','ally',2,2;e=[eff('heal',.17),eff('shield',.10)]
    elif code=='fortify':cat,target,cost,cd='buff','self',2,2;e=[st('fortified',3,1),eff('shield',.13)]
    elif code=='counter_buff':cat,target,cost,cd='buff','self',2,2;e=[st('counterattack',2,1),st('shielded',2,1)]
    elif code=='teamguard':cat,target,cost,cd='buff','all_allies',3,3;e=[st('guarded',2,1),eff('shield',.065)]
    elif code=='last_stand':cat,target,cost,cd='support','self',4,3;e=[eff('shield',.28),eff('heal',.17),st('fortified',2,1)]
    elif code=='resist':cat,target,cost,cd='buff','ally',2,2;e=[st('warded',3,1),st('blessed',2,1)]
    elif code=='sanctuary':cat,target,cost,cd='support','all_allies',5,4;e=[eff('shield',.13),eff('heal',.10),st('warded',2,1)]
    elif code=='heal':cat,target,cost,cd='support','ally',2,1;e=[eff('heal',.235)]
    elif code=='heal_deep':cat,target,cost,cd='support','ally',4,3;e=[eff('heal',.34),st('nanite_repair',2,1)]
    elif code=='heal_blessed':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.23),st('blessed',3,1)]
    elif code=='clean_heal':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',1),eff('heal',.18)]
    elif code=='cleanse':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',2),st('warded',2,1)]
    elif code=='teamcleanse':cat,target,cost,cd='support','all_allies',3,3;e=[eff('cleanse',1),eff('heal',.065)]
    elif code=='groupheal':cat,target,cost,cd='support','all_allies',4,3;e=[eff('heal',.155)]
    elif code=='revive':cat,target,cost,cd='support','ally',5,4;e=[eff('revive',.26),eff('heal',.07)]
    elif code=='hot':cat,target,cost,cd='support','ally',2,1;e=[eff('heal',.12),st('nanite_repair',3,1)]
    elif code=='teamregen':cat,target,cost,cd='support','all_allies',3,2;e=[st('regenerating',2,1),eff('heal',.055)]
    elif code=='heal_cloak':cat,target,cost,cd='support','self',2,2;e=[eff('heal',.16),st('cloaked',2,1)]
    elif code=='focus':cat,target,cost,cd='buff','self',1,1;e=[st('focused',3,1),eff('resource',1,resource=main)]
    elif code=='purge_focus':cat,target,cost,cd='support','self',2,2;e=[eff('cleanse',1),st('focused',2,1)]
    elif code=='self_evasion':cat,target,cost,cd='buff','self',1,2;e=[st('cloaked',2,1),st('haste',2,1)]
    elif code=='teamward':cat,target,cost,cd='buff','all_allies',3,3;e=[st('warded',2,1),st('blessed',2,1)]
    elif code=='teamfocus':cat,target,cost,cd='buff','all_allies',3,2;e=[st('focused',2,1),st('inspired',2,1)]
    elif code=='teamfocus_haste':cat,target,cost,cd='buff','all_allies',4,3;e=[st('focused',2,1),st('haste',2,1)]
    elif code=='team_ap':cat,target,cost,cd='support','all_allies',3,3;e=[eff('resource',2,resource=main),eff('ap',1),st('inspired',2,1)]
    elif code=='reload':cat,target,cost,cd='support','self',0,2;e=[eff('resource',4,resource=main),st('focused',1,1)]
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='heat'),eff('cleanse',1)]
    elif code=='summon':cat,target,cost,cd='support','self',4,3;e=[eff('summon',1,summon=arg)]
    elif code=='shield_summon':cat,target,cost,cd='support','self',5,3;e=[eff('summon',1,summon=arg),eff('shield',.12)]
    elif code=='opening':cat,target,cost,cd='passive','self',0,0;e=[eff('opening_shield',.085),pmod('defense',.035)]
    elif code=='pass_type':cat,target,cost,cd='passive','self',0,0;e=[eff('passive_type',.09,type=typ),pmod('attack',.035)]
    elif code=='pass_crit':cat,target,cost,cd='passive','self',0,0;e=[pmod('crit',.055),pmod('accuracy',.035)]
    elif code=='pass_crit_damage':cat,target,cost,cd='passive','self',0,0;e=[pmod('crit_damage',.12),eff('passive_type',.06,type=typ2)]
    elif code=='pass_counter':cat,target,cost,cd='passive','self',0,0;e=[eff('counter',.19),pmod('defense',.055)]
    elif code=='pass_accuracy':cat,target,cost,cd='passive','self',0,0;e=[pmod('accuracy',.045),eff('passive_type',.065,type=typ)]
    elif code=='pass_evasion':cat,target,cost,cd='passive','self',0,0;e=[pmod('evasion',.045),pmod('initiative',.035)]
    elif code=='pass_status':cat,target,cost,cd='passive','self',0,0;e=[pmod('status_accuracy',.065),pmod('initiative',.025)]
    elif code=='pass_resist':cat,target,cost,cd='passive','self',0,0;e=[pmod('status_resistance',.065),pmod('resistance',.035)]
    elif code=='pass_heal':cat,target,cost,cd='passive','self',0,0;e=[eff('round_heal',.012),pmod('status_resistance',.044)]
    elif code=='pass_roundheal':cat,target,cost,cd='passive','self',0,0;e=[eff('round_heal',.025),pmod('defense',.045)]
    elif code=='pass_utility':cat,target,cost,cd='passive','self',0,0;e=[pmod('status_accuracy',.04),pmod('status_resistance',.055)]
    elif code=='pass_team':cat,target,cost,cd='passive','self',0,0;e=[eff('team_attack',.027),pmod('initiative',.025)]
    elif code=='pass_initiative':cat,target,cost,cd='passive','self',0,0;e=[pmod('initiative',.058),pmod('evasion',.025)]
    elif code=='pass_survive':cat,target,cost,cd='passive','self',0,0;e=[eff('survive',.125),pmod('defense',.040)]
    else:raise ValueError(code)
    # A finite thermal headroom bar inversely represents accumulated heat. A move
    # consuming two slots raises thermal load by two and cannot run at zero headroom.
    # A basic action always remains, plus recovery and passive cooling every turn.
    if 'heat' in res and code=='reload':e.insert(1,eff('resource',3,resource='heat'))
    rank,lev=([(1,1)]*4+[(1,7),(1,10),(1,14),(1,18),(2,23),(2,28),(2,30),(3,39),(3,44),(3,47),(4,57),(4,66),(5,82),(6,108)])[idx]
    if cat=='passive':target='self'
    descpairs=[effect_descriptions(x) for x in e]
    desc=tr(name+' — '+'; '.join(x[0] for x in descpairs),ger+' — '+'; '.join(x[1] for x in descpairs))
    # Every name is tied to a class skill ID and localization. Class-specific
    # resources are charged only for compatible classes.
    tr(name,ger)
    result={'id':'gd_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast color-coded science fiction emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
        'classes':[cl]}
    if cat!='passive':
        if cost:
            result['resource_costs']={main:cost}
            if 'heat' in res and target in ['enemy','all_enemies','random_enemies']:
                result['resource_costs']['heat']=3 if code in ['thermal_rush','heat_burst','area_ultimate'] else 2 if cost>=3 else 1
        else:result['ap']=0
    return result

for ci,c in enumerate(CLASS):
    cl,_,_,_,_,_,typ,typ2,resource,*_=c
    course=[line.split('|') for line in CURRICULA[cl].strip().splitlines() if line.strip()]
    assert len(course)==18,(cl,len(course))
    acts=[]
    for idx,(name,ger,code) in enumerate(course):
        a=skill(cl,typ,typ2,resource.split(),idx,name,ger,code,ci)
        ability_defs.append(a);acts.append(a)
    class_abilities[cl]=acts
    signature_map[cl]=acts[14]['id']

# Every species receives a restricted innate trait ability at rank 1, and each
# independent political grouping grants a separate role-neutral later ability.
species_stat=['initiative','defense','accuracy','status_accuracy','attack','evasion','evasion','resistance','defense','status_accuracy','status_resistance','defense','initiative','status_accuracy','status_resistance','crit']
for i,(id,name,german,*_) in enumerate(SPEC):
    label=tr(name+' Inheritance',german+'-Erbe')
    typ=SPEC[i][8][0]
    e=[pmod(species_stat[i],.032),eff('passive_type',.038,type=typ)]
    pairs=[effect_descriptions(v) for v in e]
    ability_defs.append({'id':'gd_lineage_'+id,'name':label,'description':tr(label+' — '+'; '.join(x[0] for x in pairs),german+'-Erbe — '+'; '.join(x[1] for x in pairs)),
        'category':'passive','target':'self','rank':1,'level':1,'ap':0,'cooldown':0,'max_level':5,'accuracy':1,'critical':False,'effects':e,
        'tags':[typ,'lineage'],'weight':.85,'icon':'passive','animation':typ,'icon_prompt':'Centered science fiction lineage symbol: '+profiles[id]['portrait_hint']+', neutral grey.',
        'species':[id]})
for i,(gid,name,ger,desc,descde,stat) in enumerate(GOV):
    label=tr(name+' Protocol',ger+'-Protokoll')
    e=[pmod(stat,.037),eff('opening_shield',.035)] if stat!='healing' else [eff('round_heal',.016),pmod('status_resistance',.032)]
    pairs=[effect_descriptions(v) for v in e]
    ability_defs.append({'id':'gd_power_'+gid,'name':label,'description':tr(label+' — '+'; '.join(x[0] for x in pairs),ger+'-Protokoll — '+'; '.join(x[1] for x in pairs)),
        'category':'passive','target':'self','rank':2,'level':20,'ap':0,'cooldown':0,'max_level':5,'accuracy':1,'critical':False,'effects':e,'tags':['political','support'],'weight':.8,'icon':'passive','animation':'energy','icon_prompt':'A single centered alloy crest representing '+name+' protocol, neutral gray, no text.','groups':{'government':[gid]}})
assert len(ability_defs)==388 and len({a['id'] for a in ability_defs})==388
out('content/abilities.json',ability_defs)
# Extend independent political groups with reputation definitions; existing primary
# species grouping remains the immutable heritage axis. The game's original
# unified reputation engine can select the secondary dimension.
reputation={}
for i,(gid,name,ger,desc,descde,stat) in enumerate(GOV):
    set_id='power_'+gid;set_name=tr(name+' Regalia',ger+'-Insignien')
    reputation[gid]={'id':gid,'name':name,'description':desc,'theme':name+' institutional crest','color':colors[i],
        'bonus_stat':stat,'bonus_two':.022,'bonus_three':.022,'bonus_four':.022,'bonus_five':.022,'set_id':set_id,'set_name':set_name,
        'icon_prompt':'One original galactic political crest of '+name+', '+desc+' Centered isolated on gray.'}
factions_doc.update(reputation_dimension='government',reputation_factions=reputation)
for f in factions_doc['factions'].values():
    if f['bonus_stat']=='hp':f['bonus_stat']='defense'
out('content/factions.json',factions_doc)
# Talent graphs use the same validated tree engine as other modules. Two branches
# with exclusive end nodes prevent buying every specialization.
def talent_effect(stat,amount,mode='relative',label=None):
    if label is None:
        label=translabel(stat)
        if stat in stats_de:tr(label,stats_de[stat])
    return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[]
class_roles={c['id']:c['role'] for c in classes}
for i,(cl,name,ger,_,_,_,typ,typ2,res,*_) in enumerate(CLASS):
    role=class_roles[cl];primary={'tank':'defense','healer':'healing_power','controller':'status_accuracy','support':'shield_power','summoner':'initiative','burst_damage':'attack','damage':'attack'}[role]
    alt={'tank':'shield_power','healer':'hp','controller':'initiative','support':'status_resistance','summoner':'attack','burst_damage':'crit','damage':'crit'}[role]
    tid='gd_tree_'+cl;title=tr(name+' Specialization',ger+'-Spezialisierung')
    effects=[
      [talent_effect(primary,.009)],
      [talent_effect(primary,.019)],
      [talent_effect('damage_resistance:'+typ2,.045,'add',tr(typ2.title()+' resistance',de[typ2]+'-Resistenz'))],
      [talent_effect('opening_shield',.08,'add',tr('Opening Shield','Startschild')) if role=='tank' else talent_effect('round_heal',.023,'add',tr('Round Healing','Rundenheilung')) if role=='healer' else talent_effect('status_resistance',.038,'add',tr('Status Resistance','Statusresistenz')),
       talent_effect('resource_regen:'+res.split()[0],1,'add',tr('Resource Regeneration','Ressourcenregeneration'))],
      [talent_effect(alt,.018,'add' if alt in ['status_resistance','crit','status_accuracy'] else 'relative')],
      [talent_effect('damage_bonus:'+typ,.044,'add',tr(typ.title()+' damage',de[typ]+'-Schaden'))],
      [talent_effect('damage_bonus:'+typ2,.075,'add',tr(typ2.title()+' damage',de[typ2]+'-Schaden')),talent_effect('resource_max:'+res.split()[0],1,'add',tr('Resource Capacity','Ressourcenkapazität'))]]
    specs=[
      ('foundation','Foundation','Grundlage',320,55,2,1,1,1,None,None),
      ('path1','Systems Discipline','Systemdisziplin',105,200,3,1,8,1,'foundation',1),
      ('refine1','Resilience','Widerstandskraft',105,365,2,1,18,2,'path1',2),
      ('mastery1','Support Mastery','Unterstützungsmeisterschaft',105,530,1,2,42,3,'refine1',2),
      ('path2','Field Technique','Feldtechnik',535,200,3,1,8,1,'foundation',1),
      ('refine2','High-Energy Practice','Hochenergiepraxis',535,365,2,1,18,2,'path2',2),
      ('mastery2','Operation Mastery','Einsatzmeisterschaft',535,530,1,2,42,3,'refine2',2)]
    nodes=[]
    for j,(id,n,g,x,y,cap,cost,level,rank,req,rr) in enumerate(specs):
        nm=tr(name+' '+n,ger+' '+g)
        desc=tr(nm+' improves modular '+role.replace('_',' ')+' combat performance.',ger+' '+g+' verbessert die modulare Kampfspezialisierung.')
        node={'id':tid+'_'+id,'name':nm,'description':desc,'position':{'x':x,'y':y},'cap':cap,'cost':cost,'level':level,'rank':rank,
            'requires':[{'id':tid+'_'+req,'ranks':rr}] if req else [],'effects':effects[j],
            'icon_prompt':nm+', one isolated futuristic technological emblem on neutral grey, centered'}
        if id.startswith('mastery'):node['exclusive_group']=tid+'_exclusive'
        nodes.append(node)
    desc=tr(title+': choose endurance or advanced field technique.',ger+'-Spezialisierung: wähle Widerstandskraft oder erweiterte Einsatztechnik.')
    TREES.append(dict(id=tid,name=title,description=desc,classes=[cl],groups=[],cap=12,nodes=nodes,icon_prompt='One centered '+name+' specialist constellation crest on neutral gray',background_prompt='Dark metallic command panel, quiet blue schematic branches and cyan accent, readable low contrast behind talent graph'))
for i,(id,name,ger,*_) in enumerate(SPEC):
    tid='gd_heritage_'+id;title=tr(name+' Heritage',ger+'-Abstammung')
    typ=SPEC[i][8][0];stat=profiles[id]['attribute_bonus'];stat=next(iter(stat))
    effects=[[talent_effect('attribute:'+stat,.013,label=tr(translabel(stat),{'willpower':'Willenskraft','intelligence':'Intelligenz','dexterity':'Geschicklichkeit','strength':'Stärke','agility':'Beweglichkeit','perception':'Wahrnehmung','vitality':'Vitalität','endurance':'Ausdauer'}.get(stat,stat)))],
             [talent_effect('damage_resistance:'+typ,.035,'add',tr(typ.title()+' resistance',de[typ]+'-Resistenz'))],
             [talent_effect('status_resistance',.025,'add',tr('Status Resistance','Statusresistenz'))],
             [talent_effect('damage_bonus:'+typ,.045,'add',tr(typ.title()+' damage',de[typ]+'-Schaden'))],
             [talent_effect('opening_shield',.065,'add',tr('Opening Shield','Startschild')) if i%2 else talent_effect('hp',.032)]]
    rows_=[('origin','Origin','Herkunft',320,55,2,1,1,1,None,0),('adapt','Adaptation','Anpassung',125,220,3,1,8,1,'origin',1),('memory','Lineage Memory','Abstammungsgedächtnis',125,420,1,2,27,2,'adapt',2),
           ('resolve','Resolve','Entschlossenheit',520,220,3,1,8,1,'origin',1),('renew','Renewal','Erneuerung',520,420,1,2,27,2,'resolve',2)]
    nodes=[]
    for j,(n,en,g,x,y,cap,cost,level,rank,req,rr) in enumerate(rows_):
        nm=tr(name+' '+en,ger+' '+g)
        node={'id':tid+'_'+n,'name':nm,'description':tr(nm+' expresses inherited biology or chassis strengths without determining politics.',ger+' '+g+' stärkt Biologie oder Chassis, unabhängig von Politik.'),'position':dict(x=x,y=y),'cap':cap,'cost':cost,'rank':rank,'level':level,
            'requires':[{'id':tid+'_'+req,'ranks':rr}] if req else [],'effects':effects[j],'icon_prompt':'Centered sci-fi hereditary '+name+' glyph on neutral gray'}
        if j in [2,4]:node['exclusive_group']=tid+'_exclusive'
        nodes.append(node)
    TREES.append(dict(id=tid,name=title,description=tr(title+': select a distinct innate adaptation path.',ger+'-Abstammung: wähle einen eigenständigen Anpassungspfad.'),classes=[],groups=[id],cap=9,nodes=nodes,
        icon_prompt='A single centered '+name+' silhouette, '+profiles[id]['portrait_hint']+', neutral grey',background_prompt='Quiet orbital gene or chassis blueprint hologram in deep blue, low contrast behind interactive graph'))
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES})

# German localized display descriptions. English remains authoritative for prompts.
BIO_DE=[
'Gewöhnliche menschliche Anatomie mit zwei Augen und Ohren und natürlichem Haar; kulturell vielfältige Erwachsene.',
'Vollständig künstlicher humanoider Android mit sichtbarem Metallkiefer, mechanischen Halskolben, segmentierten Chassisplatten und optischen Sensoren, ohne organische Haut.',
'Menschliche Anatomie mit sichtbaren kybernetischen Gesichtsplatten, Chromimplantaten an der Schläfe, einem leuchtenden künstlichen Auge und mechanischen Segmenten.',
'Schlanker humanoider Außerirdischer mit länglichem Schädel, riesigen reflektierenden Mandelaugen, irisierender Haut und flossenartigen Schädelkämmen.',
'Massiger reptilischer Außerirdischer mit kräftigen Schultern, langem gepanzertem Krokodilsmaul, Schlitzpupillen, rauen Schuppen und kräftigem Kiefer.',
'Insektoider Außerirdischer mit segmentiertem Chitinpanzer, Facettenaugen, beweglichen Antennen und kantigen Mandibeln; keine menschliche Nase oder Lippen.',
'Dunkle außerirdische Haut mit verzweigten biolumineszenten Mustern, großen leuchtenden Augen, spitzen Ohren und länglichem Gesicht.',
'Großer amphibischer Außerirdischer mit feuchtem Gesicht, Kiemenschlitzen, Flossen und Schwimmhäuten sowie blass blaugrüner Haut.',
'Kompakter robuster Humanoider, an extreme Schwerkraft angepasst; breiter Brustkorb, kräftige Schultern, kurzer Hals und knöcherne Wangen.',
'Nichtmenschliches Wesen aus fließendem Energiegitter, schwebendem kristallinem Kern und transparent segmentiertem Kraftfeld, ohne materielles Menschengesicht.',
'Intelligenter Pilzorganismus mit pilzartiger Krone, Lamellen, verzweigtem Myzel und sporentragender Textur; ohne menschliches Haar oder Nase.',
'Schwerer Außerirdischer mit überlappender segmentierter Körperpanzerung, keilförmigen Schädelplatten, eingesenkten Augen und knöchernen Stacheln.',
'Geflügelter humanoider Außerirdischer mit zwei breiten geaderten Membranflügeln, schlanken Gliedmaßen und länglichen Ohren; Flügelgelenke sichtbar.',
'Kopffüßerartiger Außerirdischer mit rundem geripptem Mantelkopf, beweglichen Gesichtstentakeln, Ringaugen und irisierender feuchter Haut.',
'Biologisch erschaffener Humanoider mit symmetrischen synthetischen Hautmustern, sichtbaren Nähten, ungewöhnlichen Irismustern und präzisen organischen Zügen.',
'Exotischer Humanoider mit gravitativ verzerrtem Umriss, violetten transparenten Hautrissen, schwebenden Kristallfragmenten und hellen pupillenlosen Augen.'
]
for i,(id,name,ger,*_) in enumerate(SPEC):
    tr(profiles[id]['portrait_hint'],BIO_DE[i]);tr(name+' biological or chassis heritage',ger+' – biologisches oder mechanisches Erbe')
    for s in profiles[id]['subtypes']:
        tr(s['traits'],de[s['name']]+': charakteristische Anatomie der Abstammung.')
for en,ger in [('Species','Spezies'),('Origin','Herkunft'),('Sovereign','Souverän'),('Common','Gewöhnlich'),('Uncommon','Ungewöhnlich'),('Rare','Selten'),('Epic','Episch'),('Legendary','Legendär'),('Mythic','Mythisch'),('Visitor','Besucher'),('Associate','Verbündeter'),('Ally','Bündnispartner'),('Envoy','Gesandter'),('Representative','Repräsentant'),('Luminary','Koryphäe'),('Habitat Supply Chest','Habitat-Vorratskiste'),('Strength','Stärke'),('Vitality','Vitalität'),('Agility','Beweglichkeit'),('Dexterity','Geschicklichkeit'),('Intelligence','Intelligenz'),('Perception','Wahrnehmung'),('Charisma','Charisma'),('Endurance','Ausdauer'),('Willpower','Willenskraft'),('Discipline','Disziplin')]:
    tr(en,ger)
for id,name,ger,visual,cls,*_ in DRONES:tr(visual,ger+' mit eigenem erkennbaren futuristischen Design.')

# All prompt categories retain independent style control and schema placeholders.
prompts={
'character_portrait':'$supernatural. $subject. $traits. Profession: $archetype. Adult original Galactic Dominion science-fiction character; preserve specified alien anatomy and distinctive individual features, not a generic human. Wear profession-compatible garments adapted to the body and never obscure defining anatomy. Clear silhouette, no lettering or watermark.',
'identity_context':'Species: $group_name ($group_label); origin: $origin. $traits. Retain the exact selected species morphology and its inherited features; independently assigned galactic power may influence clothing or symbols but never change anatomy.',
'biography_system':'Write original fictional lore for Galactic Dominion, a far-future galaxy of independent habitats, autonomous minds and twelve political powers. Preserve the exact supplied given name and lineage/register name, species, variant, form, class, appearance, home habitat, political affiliation and personality. A synthetic android may be commissioned, assembled or awaken; a fungal colony develops a distributed mind; an energy-being emerges through a resonance field. Do not invent a human childhood, biological sex traits, human anatomy or ordinary family where not applicable. Address a formative event, weakness, motivation and personal ambition, and a nuanced connection to the independent political affiliation. Never invent mechanics, statistics, skills, items or numbers not supplied. Return exactly one complete JSON object containing first_name, last_name, alias, description, personality, biography (2-4 sentences), motivation, quote, specialization_tags (array of short strings). No markdown, real-world technical procedures, or existing copyrighted universes.',
'biography_user':'Galactic Dominion: write one unique mature fictional character in $language. Preserve the exact supplied species, artificial or biological lifecycle, form, independent political affiliation and name from local lists. Explain their origin, former occupation or commissioning history, personality, personal weakness, ambition and allegiance. Retain supplied anatomy. Do not invent combat mechanics or numbers. Return one complete JSON object only. Individual facts: $facts',
'local_bio':{'description':'A $species $archetype active near $origin, one of the $faction.','biography':'$name established a place in the orbital communities of $origin and cultivates the discipline of the $archetype. Their $subtype heritage brought a distinctive perspective to the fractured galaxy; they now carry private doubts and hopes into the next expedition.','motivation':'$motivation.','quote':'The stars are not a destination; they are a thousand chances to choose who we become.'},
'avatar_default':'An original mature interstellar command specialist in a dark blue modular space suit within a command nexus.',
'profile_portrait':'WORLDBOUND PROFILE AVATAR. Square centered profile-safe portrait of $subject. Original Galactic Dominion command environment with unobtrusive panel lights and starfield, no text.',
'item_portrait':'WORLDBOUND GEAR ITEM. One unique fictional futuristic inventory object: $name. $visual. Slot $slot; rarity $rarity. $category_prompt. Entire single object precisely centered horizontally and vertically with 12% empty space from each edge. Longest dimension 70–75%, no cropping. Neutral medium gray #808080 studio background, clear silhouette, legible alloy ceramic or glowing synthetic materials, no letters, extra props, people, schematic instructions or watermark.',
'item_system':'Write fictional item inventory flavor text for the original Galactic Dominion science-fiction universe. Describe the supplied item itself, its material, design, appearance, provenance or reputation in 2-3 concise sentences. Keep name, category and visual description fixed. No invented combat stats, effects, real-world technical instructions or new mechanics. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested flavor text, personality Inanimate, biography Fictional item, motivation None, quote empty string, specialization_tags empty array.',
'item_user':'WORLDBOUND_GEAR_DESCRIPTION. In $language write 2-3 sentences of Galactic Dominion lore in description. Retain the exact item name, category and visual features; no invented stats, abilities or procedures. Item: $facts',
'relationship_system':'Write a short fictional shared history of two original Galactic Dominion adventurers. Respect their assigned names, species, actual anatomy, subtypes, classes, home stations, political affiliations and relationship type. Species or political affiliation does not determine morality. Do not invent gameplay outcomes, abilities or statistics. Return one complete JSON object with first_name Shared, last_name History, alias empty string, description (2-4 sentences), personality Fictional relationship, biography Fictional shared history, motivation Develop their story, quote empty string, specialization_tags empty array.',
'relationship_user':'WORLDBOUND_RELATIONSHIP_STORY. Galactic Dominion fictional shared history in $language. Retain both names, species, origin and relationship exactly. Context: $facts',
'icon':'WORLDBOUND ASSET ICON. A single precise color-coded futuristic $category emblem representing $label. $description. Clearly recognizable centered silhouette with full margin, medium gray background, no lettering or extra objects.',
'reward_background':'WORLDBOUND LOCATION BACKGROUND. Wide 16:9 orbital station or colony scene for $label. $description. Cold blue, steel and subtle teal accents, quiet empty foreground for interface text. No portraits, people, lettering or watermark.',
'location_background':'WORLDBOUND LOCATION BACKGROUND. Wide panoramic science-fiction scene for $label. Location: $scene. Atmosphere: $description. Physically plausible lighting and varied futuristic architecture or alien natural landscape; uncluttered central/lower foreground for combat interface, no people, no readable lettering.',
'enemy_prefix':'WORLDBOUND ENEMY PORTRAIT. $portrait. Keep every stated alien or synthetic anatomical feature visible. Do not replace alien morphology with a human face.',
'enemy_fallback':'WORLDBOUND ENEMY PORTRAIT. Original mature alien or human opponent $name, $archetype. Respect supplied category and characteristic anatomy, original Galactic Dominion habitat equipment, balanced square portrait with visible silhouette, no lettering.',
'boss_portrait':'WORLDBOUND BOSS PORTRAIT. Fictional galactic guardian $label. $hint. Profession: $archetype. $description. Show distinctive complete alien or mechanical silhouette and actual body morphology, zoom out for unusual appendages, cores, antennae, gills, wings, tentacles or limbs. Original dramatic science-fiction environment, no lettering or graphic injury.',
'boss_hints':{'default':'distinct original gigantic guardian with exactly the supplied artificial, alien or cosmic anatomy'},
'summon_portrait':'WORLDBOUND SUMMON PORTRAIT. A single original Galactic Dominion support creature or drone $label. $description. Preserve full distinctive shape and material, centered square against an atmospheric technological backdrop. No unrelated humans, letters or watermark.',
'asset_lore_system':'Write 2-3 sentences of original fictional Galactic Dominion lore about a supplied catalog material, item, implant, resource, technology or drone. Preserve exact label, actual appearance and established description. No invented gameplay stats, effects, recipes, or real-world technical instructions. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested text, personality Inanimate, biography Fictional catalog entry, motivation None, quote empty string, specialization_tags empty array.',
'asset_lore_user':'WORLDBOUND_ASSET_DESCRIPTION. Galactic Dominion catalog lore in $language. Keep the assigned label and supplied facts; no numerical effects, recipe procedures or gameplay changes. Catalog entry: $facts',
'portrait_traits':list(appearance.keys()),
}
# Exclude personality, setting labels and meta details from the literal appearance list.
prompts['portrait_traits']=[k for k in prompts['portrait_traits'] if k not in ['origin','personality','training_background','motivation','faith','magic_affinity']]
cat=orig('prompts/prompts.json')['catalog']
# Required defaults and explicitly authored sci-fi categories; the independent
# world authoring pass supplies complete scene and equipment material catalogs.
cat.update(scenes={'command_nexus':'panoramic orbital command deck and star map'},reward_scene='command_nexus',generic_default='command_nexus',talent_scene='command_nexus',
  token_art={k:[label+' Transponder','One centered metallic sci-fi recruitment transponder with '+visual+', medium grey'] for k,label,visual in [('standard','Standard','cyan single signal ring'),('elite','Elite','green twin rings'),('rare','Rare','blue triple rings'),('epic','Epic','violet four-point signal'),('legendary','Legendary','gold reactor crest'),('mythic','Mythic','iridescent six-point beacon'),('male','Male','masculine silhouette'),('female','Female','feminine silhouette'),('class','Class','branching vocation symbol'),('custom','Custom','configurable geometric crest')]},
  currency_art={'farm_marks':['Operation Marks','single silver looped navigation emblem'],'training':['Training Credits','single cyan alloy data-credit'],'promotion':['Clearance Points','single gold authorization chip'],'xp':['Experience','single luminous ascending holographic chevron'],'faction_credits':['Power Credits','single violet alliance token with star crest']},
  material_art={'components':['Components','single modular alloy components'],'alloy':['Alloy','one reinforced silver ingot'],'cores':['Energy Cores','one luminous reactor crystal']},
  reward_headers={'daily':['Daily Operations','mission dispatch console with unmarked holographic star maps'],'weekly':['Weekly Operations','large navigational situation display and sealed information storage'],'achievements':['Achievements','a ceremonial gallery of geometric alloy trophies'],'login':['Daily Supplies','a row of sealed compact orbital supply crates']},
  login_description='Daily orbital supply allocation $index, one sealed metallic cargo container with color-coded luminous interface.',
  ability_description='Original Galactic Dominion ability $name ($category), $description. Single symbolic fictional combat action, high contrast, not an instruction diagram.',
  class_description='Futuristic vocation insignia for $name, $description; a single distinctive readable symbol.',
  status_description='A single readable futuristic combat-status emblem for $name ($kind), depict its distinct fictional effect.',
  faction_description='Original star civilization insignia of theme $theme, accent $color. $description.',
  custom_faction_description='Original Galactic Dominion group insignia of $name. $description. Accent color $color.',
  chapter_description='$story',shop_art={'market':['Shadow Exchange','empty patchwork modular starport marketplace with shelves'],'faction':['Galactic Powers Exchange','quiet diplomatic pavilion with centered geometric insignia']},shop_scenes={'market':'command_nexus','faction':'command_nexus'},
  rarity_description='Original $name rank $rank metallic recruitment insignia with glowing signal loops and readable silhouette.',
  species_description='One original alien species insignia of $name, retain the actual morphology: $description.',
  damage_description='Single futuristic damage glyph of $name: $description. Color-coded fantastical combat symbol.',
  damage_art={k:[k.title(),'One distinct centered futuristic symbol of '+v+', on medium neutral gray'] for k,v in zip(dmg,['kinetic impact rings','blue energy pulse','violet plasma arc','orange thermal flare','blue ice crystal','yellow electric arc','green radiation waves','amber molecular etching','green cellular lattice','violet psychic waves','gray folded gravity rings','black indigo space distortion'])},
  category_description='One isolated original science-fiction inventory category icon for $name: $description.',
  talent_description='A distinctive holographic talent glyph for $name: $description.',
  talent_tree_description='A distinctive metallic vocation constellation symbol for $name: $description.',
  achievement_description='A single futuristic honor medallion celebrating $name: $description.',
  fame_description='A single star-sector reputation crest for $name: $description.',
  mode_art={'arena':['Combat Arena','command_nexus','Empty holographic practice deck']},
  challenge_art={'daily-boss':['Daily Threat','command_nexus','Quiet command display'],'weekly-limited':['Weekly Challenge','command_nexus','Operations hall'],'weekly-allegiance':['Weekly Power Challenge','command_nexus','Galactic accord council']},
  craft_station_description='A single distinct original science-fiction fabrication station emblem for $name: $description.',
  craft_category_description='A single high-contrast crafting specialization glyph for $name: $description.',
  recipe_description='An isolated futuristic production specification chip or crafted-result crest for $name: $description, no schematic instructions.',
  socket_description='One isolated futuristic connector or mounting-base symbol for $name: $description.',
  component_description='One isolated original futuristic insert or luminous circuit module for $name: $description.',
  enchantment_description='A single upgrade field modulation glyph representing $name: $description.',
  resource_description='One centered futuristic resource emblem for $name: $description.',
  item_set_description='One cohesive geometric crest representing the Galactic Dominion equipment set $name: $description.')
prompts['catalog']=cat
out('prompts/prompts.json',prompts)
out('content/generation.json',{'defaults':{},'workflow_profiles':{},'prompt_prefix':'','prompt_suffix':'','image_formats':{'portrait':'jpeg','item':'jpeg','icon':'jpeg','background':'jpeg'},'artstyle':'realistic-painting'})
# Keep all engine-owned UI semantics and theme asset paths while applying a clear
# dark steel/blue UI palette, avoiding the warm bronze palette of Olympus.
import colorsys
theme=orig('config/theme.json')['theme']
def palette_color(s):
    if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{6,8}',s):return s
    r,g,b=(int(s[i:i+2],16)/255 for i in [1,3,5])
    h,l,sat=colorsys.rgb_to_hls(r,g,b)
    # Keep bright semantic reds/greens and status hues distinguishable, redirect
    # muted plum, bronze, and warm metallic colors to colder module tones.
    if l<.25:
        hue=.59 if h<.65 else .67
        r,g,b=colorsys.hls_to_rgb(hue,max(.025,l*.85),min(.68,max(.23,sat*.76)))
    elif .04<h<.18:
        r,g,b=colorsys.hls_to_rgb(.52,min(.88,l*1.04),min(.85,max(.4,sat)))
    elif sat<.2:
        r,g,b=colorsys.hls_to_rgb(.58,l,sat)
    else:
        return s
    return '#'+''.join(f'{int(max(0,min(1,x))*255):02x}' for x in [r,g,b])+s[7:]
theme.update(stylePreset='themed',background='#07101c',text='#eaf4fb',accent='#74e5f7',secondary='#696ae2',panel='#111e32',border='#324b69',sidebar='#080e1c',header='#0e1b31',
    buttonStart='#70d9ea',buttonEnd='#449acb',buttonText='#071521',muted='#a8bfd3',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',
    rarityColors=['#bac7d0','#82cda7','#68c9f5','#be9bfa','#ffd275','#f3a5e8'],scenes={'command_nexus':'Command Nexus'},defaultScene='command_nexus',
    sceneImages={'command_nexus':'/api/modules/galactic-dominion/assets/command_nexus.svg'},heroImage='/api/modules/galactic-dominion/assets/preview.svg',
    colors={k:palette_color(v) for k,v in theme.get('colors',{}).items()},
    vfxPalette={k:[a,b] for k,a,b in [('kinetic','sparks','#c7ddff'),('energy','rays','#5deaff'),('plasma','arcane','#cf79ff'),('thermal','flame','#ff9e59'),
                  ('cryogenic','ice','#8ee9ff'),('electrical','electric','#f2e274'),('radiation','rays','#94ec7c'),('chemical','toxin','#ffbf67'),
                  ('biological','heal','#80f4bb'),('psionic','mind','#e4afff'),('gravitational','vortex','#9db8d9'),('void','shadow','#9a69cf'),
                  ('healing','heal','#80f4bb'),('barrier','guard','#52dcfb'),('summon','portal','#b3dcff'),('burning','flame','#ff9e59'),
                  ('overheated','flame','#ff7959'),('frozen','ice','#83d9ff'),('cloaked','shadow','#99acd8'),('ionized','electric','#f2e274')]})
term_pairs=[
('WORLD','GALACTIC DOMINION','GALACTIC DOMINION'),('PERSONAL NETWORK // OFFLINE','SECTOR NETWORK // OFFLINE','SEKTORNETZ // OFFLINE'),
('Headquarters','Command Nexus','Kommandozentrale'),('YOUR HEADQUARTERS /','YOUR COMMAND NEXUS /','DEINE KOMMANDOZENTRALE /'),
('Your city. Your people. Your destiny.','A thousand stars. An uncharted future.','Tausend Sterne. Eine unerforschte Zukunft.'),
('Recruit','Acquire Personnel','Personal anwerben'),('Recruitment','Personnel Acquisition','Personalgewinnung'),('Recruits','Personnel','Personal'),('Roster','Personnel Database','Personaldatenbank'),('Your recruits','Your personnel','Dein Personal'),('Select recruits','Select personnel','Personal auswählen'),
('Tokens','Recruitment Transponders','Rekrutierungstransponder'),('Campaign','Galactic Operations','Galaktische Einsätze'),('Training','Combat Simulation','Kampfsimulation'),('Training arena','Simulation Deck','Simulationsdeck'),
('Inventory','Cargo Bay','Frachtraum'),('Quartermaster','Cargo Officer','Frachtoffizier'),('Loot & gear','Salvage & gear','Bergungsgut und Ausrüstung'),('Black Market','Shadow Exchange','Schattenbörse'),('Black market','Shadow Exchange','Schattenbörse'),
('Factions','Galactic Powers','Galaktische Mächte'),('Faction','Species lineage','Spezieslinie'),('Faction reputation','Power standing','Ansehen der Macht'),('Faction bonus','Power cohesion','Machtzusammenhalt'),('Faction credits','Power Credits','Macht-Credits'),('faction credits','power credits','Macht-Credits'),
('Faction shop','Powers Exchange','Machtbörse'),('Faction supply cache','Alliance supply cache','Allianzvorräte'),('Faction contracts','Power Operations','Machtoperationen'),('Daily faction contract','Daily power operation','Tägliche Machtoperation'),('Weekly faction contract','Weekly power operation','Wöchentliche Machtoperation'),
('Compatible factions','Compatible species','Kompatible Spezies'),('Faction requirement not met','Species or affiliation requirement not met','Spezies- oder Zugehörigkeitsanforderung nicht erfüllt'),
('Custom families','Custom crews','Eigene Crews'),('Families & syndicates','Crews & syndicates','Crews und Syndikate'),('Family','Crew','Crew'),('Families','Crews','Crews'),
('Dungeons','Black Sites','Schwarze Standorte'),('Raids','Sector Threats','Sektorbedrohungen'),('Tower','Infinite Frontier','Unendliche Grenze'),('Endgame Tower','The Infinite Frontier','Die unendliche Grenze'),
('Contracts','Operations','Operationen'),('Expeditions','Deep Space Missions','Tiefraummissionen'),('Bounties','Bounty Hunts','Kopfgeldjagden'),('Daily bounty','Daily contract hunt','Tägliche Vertragsjagd'),('Rotating Challenges','Sector Challenges','Sektorherausforderungen'),
('Daily Boss','Daily Sector Threat','Tägliche Sektorbedrohung'),('Weekly Challenges','Weekly Operations','Wöchentliche Operationen'),('Workshop','Fabrication Lab','Fertigungslabor'),('Equipment workshop','Fabrication Lab','Fertigungslabor'),
('Promotion points','Clearance Points','Freigabepunkte'),('PROMOTION POINTS','CLEARANCE POINTS','FREIGABEPUNKTE'),('Training points','Training Credits','Trainings-Credits'),('TRAINING POINTS','TRAINING CREDITS','TRAININGS-CREDITS'),('PP','CP','FP'),('TP','TC','TC'),
('Faction emblems','Lineage emblems','Abstammungssymbole'),('All factions','All lineages','Alle Abstammungen'),('City factions','Galactic powers','Galaktische Mächte'),
('Every recruit has a permanent affiliation. Fight with their members to earn reputation and faction credits. Team bonuses depend on the number of matching teammates.','Every recruit has an independent permanent galactic affiliation and a species lineage. Fight with affiliated personnel to build standing and power credits.','Jede Person hat eine unabhängige dauerhafte galaktische Zugehörigkeit und Abstammung. Kämpfe mit Mitgliedern einer Macht, um Ansehen und Macht-Credits aufzubauen.'),
('Generated art & icons','Generated galactic art & icons','Generierte galaktische Bilder und Symbole'),('Species','Species','Spezies'),('Supernatural traits','Inherited morphology','Vererbte Morphologie'),('Manifestation','Morphological form','Morphologische Form'),('Species icons','Species icons','Speziessymbole'),
('PERSONNEL DOSSIER','PERSONNEL RECORD','PERSONALAKTE'),('Your adventurer','Your operative','Deine Einsatzkraft'),('Crafting','Fabrication','Fertigung'),('Material definitions','Resource catalog','Ressourcenkatalog'),('Equipment modifications','Cybernetic and equipment modifications','Kybernetische und Ausrüstungsmodifikationen'),
('Promotion Points','Clearance Points','Freigabepunkte'),('Training Credits','Training Credits','Trainings-Credits'),('Standard Token','Standard Transponder','Standardtransponder'),('Elite Token','Elite Transponder','Elitetransponder'),
('Legendary Token','Legendary Transponder','Legendärer Transponder'),('Mythic Token','Mythic Transponder','Mythischer Transponder'),('Rare Token','Rare Transponder','Seltener Transponder'),('Epic Token','Epic Transponder','Epischer Transponder'),
('Arena','Combat Arena','Kampfarena'),('Collection','Galactic Archive','Galaktisches Archiv'),('Achievements','Achievements','Errungenschaften')]
terminology={'en':{k:v for k,v,_ in term_pairs},'de':{k:g for k,_,g in term_pairs}}
for _,en,g in term_pairs:tr(en,g)
# Merge independently authored scenery/economy catalogs and German content strings.
worlddata=ROOT/'scripts/galactic_world_data'
def maybe(file):
    p=worlddata/file
    return json.loads(p.read_text()) if p.is_file() else {}
worldcat=maybe('catalog.json')
if worldcat:cat.update(worldcat)
worldtheme=maybe('theme.json')
if worldtheme:theme.update(worldtheme)
worldde=maybe('de.json')
if worldde:de.update(worldde)
prompts['catalog']=cat
out('prompts/prompts.json',prompts)
out('config/theme.json',{'theme':theme,'terminology':terminology})
# Every author-facing German key resolves directly instead of inheriting Olympus
# strings. Source prompt text itself is kept English intentionally.
out('locales/de.json',de)
out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json')
manifest.update(id='galactic-dominion',name='Galactic Dominion',version='1.0.0',engine_versions=['1.4.x'],
    description='Recruit sixteen distinct alien and artificial lineages and explore a galaxy of independent powers, forgotten civilizations and living technologies.',
    long_description='An original far-future space-opera setting, with independent political loyalties, molecular, psionic and technological combat, and the mystery of a fractured interstellar archive.',
    genre='Science Fiction / Space Opera',content={**manifest['content'],'groupings':'content/groupings.json'})
manifest['content'].pop('patrons',None)
manifest['mechanics']=[x for x in manifest['mechanics'] if x!='patrons']
manifest['mechanics']+=['groupings']
out('manifest.json',manifest)
print(f'Galactic Dominion: {len(profiles)} lineages, {sum(len(s["subtypes"]) for s in profiles.values())} variants, {len(classes)} classes, {len(ability_defs)} skills, {len(status_defs)} statuses, {len(TREES)} talent trees; world metadata={"merged" if worldcat else "pending"}')
# Shared operations such as healing and shielding remain comprehensible, but every
# repeated baseline gets a class-specific consequential secondary effect, not a
# random power delta. A heat-driven gunner cools, a medic clears a debuff, a
# field commander coordinates, a psionic specialist wards, etc. Bound secondary
# effects so the spec's expanded skill choice does not inflate encounter power.
from collections import defaultdict
signature_buffs={
'vanguard': [st('guarded',2,1),eff('shield',.035),st('shielded',2,1)],
'shock_trooper':[st('haste',2,1),st('enraged',2,1),eff('resource',1,resource='heat')],
'marksman':[st('focused',2,1),st('haste',2,1),eff('resource',1,resource='ammunition')],
'heavy_gunner':[eff('resource',1,resource='heat'),eff('shield',.04),st('fortified',2,1)],
'infiltrator':[st('cloaked',2,1),eff('cleanse',1),st('focused',2,1)],
'cyber_operative':[st('temporary_immunity',1,1),eff('cleanse',1),eff('resource',1,resource='energy')],
'combat_medic':[eff('cleanse',1),eff('heal',.035),st('warded',2,1)],
'engineer':[eff('resource',1,resource='reactor_power'),eff('shield',.04),st('overcharged',2,1)],
'mechanized_specialist':[st('fortified',2,1),eff('resource',1,resource='heat'),eff('shield',.045)],
'bounty_hunter':[st('focused',2,1),eff('resource',1,resource='tactical_focus'),st('overcharged',2,1)],
'saboteur':[eff('cleanse',1),st('cloaked',2,1),eff('resource',1,resource='energy')],
'field_commander':[st('inspired',2,1),eff('ap',1),st('haste',2,1)],
'psionic_adept':[st('warded',2,1),eff('resource',1,resource='psionic_charge'),st('temporary_immunity',1,1)],
'biotech_specialist':[st('regenerating',2,1),eff('heal',.04),st('blessed',2,1)],
'drone_controller':[st('overcharged',2,1),eff('resource',1,resource='reactor_power'),st('focused',2,1)],
'void_walker':[st('cloaked',2,1),st('temporary_immunity',1,1),eff('resource',1,resource='psionic_charge')],
'energy_specialist':[st('overcharged',2,1),st('shielded',2,1),eff('resource',1,resource='energy')],
'nanite_surgeon':[st('nanite_repair',2,1),eff('resource',1,resource='nanite_capacity'),eff('cleanse',1)],
'duelist':[st('counterattack',2,1),st('haste',2,1),eff('resource',1,resource='stamina')],
'explorer':[st('blessed',2,1),st('focused',2,1),eff('cleanse',1)]}
signature_passive={
'vanguard':pmod('defense',.025),'shock_trooper':pmod('attack',.025),'marksman':pmod('accuracy',.025),'heavy_gunner':eff('opening_shield',.045),
'infiltrator':pmod('evasion',.028),'cyber_operative':pmod('status_accuracy',.030),'combat_medic':eff('round_heal',.008),
'engineer':eff('opening_shield',.035),'mechanized_specialist':eff('passive_reflect',.035),'bounty_hunter':eff('kill_ap',1),
'saboteur':pmod('status_accuracy',.026),'field_commander':eff('team_attack',.014),'psionic_adept':pmod('status_resistance',.028),
'biotech_specialist':eff('round_heal',.011),'drone_controller':pmod('initiative',.035),'void_walker':pmod('resistance',.03),
'energy_specialist':eff('passive_type',.035,type='energy'),'nanite_surgeon':eff('round_heal',.014),'duelist':eff('counter',.07),'explorer':pmod('hp',.025)}
class_secondary={r[0]:r[7] for r in CLASS}
class_damage={r[0]:r[6] for r in CLASS}
# Preserve clean, direct starters as authored; specialize duplicates with small
# actual mechanical utility. Existing target-only effect classes remain legal.
def sig(a):return json.dumps([a['target'],a['effects']],sort_keys=True)
seen={}
for a in ability_defs:
    s=sig(a)
    if s not in seen:seen[s]=a['id'];continue
    en=a['name'];ger=de[en]
    cl=(a.get('classes') or [None])[0]
    choices=[]
    if a['category']=='passive':
        if cl:choices=[signature_passive[cl],eff('passive_type',.035,type=class_secondary[cl]),eff('passive_type',.027,type=class_damage[cl])]
        elif 'species' in a:
            # Species metadata supplies distinct sensitivity/resistance behavior.
            id=a['species'][0];typ=SPEC[[x[0] for x in SPEC].index(id)][8][2]
            choices=[eff('passive_type',.025,type=typ),pmod('initiative',.021)]
        else:
            gid=a['groups']['government'][0];i=[x[0] for x in GOV].index(gid);choices=[eff('passive_type',.025,type=dmg[i])]
    elif a['target'] in ['self','ally','all_allies','random_allies']:
        choices=signature_buffs[cl]+[eff('resource',1,resource=next(c[8].split()[0] for c in CLASS if c[0]==cl))]
    else:
        if cl=='bounty_hunter':choices=[st('marked',2,.52),st('slowed',1,.65),eff('drain_ap',1)]
        else:choices=[st(STATUS_BY_TYPE[class_secondary[cl]],2,.48),st('exposed',1,.56)]
    # Append a real extra effect if it isn't already present. Preserve the rank
    # and underlying cost. Avoid repetitive identical treatment of one status.
    existing={e.get('status') for e in a['effects'] if e['op']=='status'}
    for choice in choices:
        if choice in a['effects'] or choice.get('status') in existing and choice['op']=='status':continue
        proposed={**a,'effects':a['effects']+[choice]}
        if sig(proposed) not in seen:
            # Reduce support amount slightly for compounds with an additional
            # healing or shield effect; modest auxiliary effects otherwise.
            a['effects']=proposed['effects'];break
    else:
        # Distinct bounded reserve allocation for rare exact duplicates.
        if a['category']=='passive':
            a['effects'].append(eff('passive_type',.03,type=class_damage.get(cl,'void')))
        else:
            pool=next(c[8].split()[0] for c in CLASS if c[0]==cl)
            a['effects'].append(eff('resource',1,resource=pool,**({'to':'self'} if a['target']=='enemy' else {})))
    pairs=[effect_descriptions(e) for e in a['effects']]
    a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
    a['icon_prompt']=en+', centered science fiction icon, '+('; '.join(x[0] for x in pairs))+', neutral medium gray, no text'
    seen[sig(a)]=a['id']
print('Unique target/effect combinations:',len({sig(a) for a in ability_defs}))
assert len({sig(a) for a in ability_defs})>=350
out('content/abilities.json',ability_defs)
# Align displayed political equipment with the authored gear-set names.
gearp=OUT/'content/gear_rules.json'
if gearp.exists():
    gearsets=json.loads(gearp.read_text()).get('sets',{})
    for g in factions_doc['reputation_factions'].values():
        if g['set_id'] in gearsets:g['set_name']=gearsets[g['set_id']]['name']
out('content/factions.json',factions_doc)
out('locales/de.json',de)
out('locales/en.json',{x:x for x in de})
