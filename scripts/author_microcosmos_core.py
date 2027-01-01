#!/usr/bin/env python3
"""Microcosmos: invented non-medical biological-looking art and abstract RPG mechanics.
No actual pathogens, molecular mechanisms, propagation procedures, experiments, or biological parameters.
"""
import copy,json,re,os,colorsys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/microcosmos';OLD=ROOT/'modules/wild-dominion'
def orig(k):return json.loads((OLD/k).read_text())
def out(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(*v):return [{'value':x,'weight':1} for x in v]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}
def tr(e,g):de[e]=g;return e
def translabel(id):return id.replace('_',' ').title()
CLASSES=[
('membrane_guardian','Membrane Guardian','Membranwächter','tank','support','vitality endurance willpower','structural pressure','structural_integrity cellular_energy','rounded fictional boundary with layered translucent edges'),
('cellular_juggernaut','Cellular Juggernaut','Zellkoloss','tank','damage','strength vitality endurance','impact structural','structural_integrity cellular_energy','robust fictional outline with thick abstract layered contours'),
('energy_harvester','Energy Harvester','Energiesammler','support','healer','intelligence perception discipline','radiant signal','cellular_energy nutrients','diffuse luminous internal abstract motifs'),
('phagocyte','Phagocyte','Phagozyt','damage','controller','strength dexterity perception','pressure impact','cellular_energy structural_integrity','soft rounded abstract asymmetric folds and indented edges'),
('replicator','Replicator','Replikator','summoner','support','intelligence discipline willpower','signal impact','cellular_energy nutrients','fictional cluster of independent geometric visual motifs; no real replication'),
('symbiont','Symbiont','Symbiont','support','healer','charisma intelligence willpower','signal radiant','cellular_energy nutrients','abstract paired luminous contours of compatible fictional forms'),
('spore_defender','Spore Defender','Sporenwächter','tank','controller','vitality willpower endurance','structural pressure','structural_integrity nutrients','closed abstract ornamental protective shell'),
('phototroph','Phototroph','Lichtsammler','support','damage','intelligence perception dexterity','radiant signal','cellular_energy nutrients','light-catching abstract layered green and cyan accents'),
('chemotroph','Chemotroph','Alternativsammler','damage','support','intelligence discipline endurance','disruption structural','nutrients cellular_energy','fictional amber and violet surface banding'),
('colony_architect','Colony Architect','Koloniearchitekt','summoner','support','intelligence charisma discipline','structural signal','nutrients structural_integrity','geometric cluster of abstract compatible forms, no actual formation process'),
('cellular_scout','Cellular Scout','Zellkundschafter','support','controller','agility perception dexterity','signal radiant','cellular_energy nutrients','delicate elongated fictional profile with abstract motion streaks'),
('membrane_breaker','Membrane Breaker','Membranbrecher','damage','controller','strength dexterity perception','abrasion pressure','structural_integrity cellular_energy','bold abstract angular silhouette, no actual biological mechanism'),
('signal_disruptor','Signal Disruptor','Signalstörer','controller','damage','intelligence dexterity perception','signal disruption','cellular_energy structural_integrity','soft luminous ripple accents around fictional morphology'),
('adaptive_survivor','Adaptive Survivor','Adaptiver Überlebender','tank','healer','endurance vitality willpower','structural pressure','structural_integrity nutrients','variable rounded abstract contours with muted highlights'),
('osmotic_guardian','Osmotic Guardian','Osmosewächter','tank','support','endurance willpower intelligence','osmotic structural','structural_integrity cellular_energy','alternating translucent fictional boundary rings'),
('nutrient_specialist','Nutrient Specialist','Ressourcenspezialist','support','healer','intelligence endurance discipline','signal structural','nutrients cellular_energy','abstract speckled internal appearance in fictional form'),
('structural_defender','Structural Defender','Strukturwächter','tank','support','vitality strength discipline','structural abrasion','structural_integrity nutrients','distinct faceted fictional protective outline'),
('micro_predator','Micro Predator','Mikroprädator','damage','controller','strength agility dexterity','impact pressure','cellular_energy structural_integrity','strong readable non-anthropomorphic abstract silhouette'),
('cellular_trickster','Cellular Trickster','Zelltäuscher','controller','support','agility intelligence perception','signal disruption','cellular_energy nutrients','subtle abstract surface shimmer and asymmetry'),
('regenerator','Regenerator','Regenerator','healer','support','vitality intelligence willpower','radiant structural','nutrients cellular_energy','diffuse soft internal highlights, visually coherent fictional form'),
('biofilm_guardian','Biofilm Guardian','Verbundwächter','tank','support','vitality charisma endurance','structural signal','structural_integrity nutrients','fictional layered or linked forms arranged as visual motif only'),
('dormant_specialist','Dormant Specialist','Ruhephasenspezialist','controller','tank','willpower endurance discipline','pressure structural','structural_integrity cellular_energy','closed compact fictional silhouette with calm muted boundary'),
('molecular_controller','Molecular Controller','Molekülkontrolleur','controller','damage','intelligence perception discipline','signal osmotic','cellular_energy nutrients','abstract fictional geometric glints, no actual molecular depiction'),
('evolutionary_specialist','Evolutionary Specialist','Entwicklungsspezialist','support','damage','intelligence vitality perception','structural radiant','nutrients structural_integrity','asymmetric translucent fictional outline with colorful abstract details')]
CLASS=[(i,n,g,r,r2,at,*tp.split(),rs,desc,desc) for i,n,g,r,r2,at,tp,rs,desc in CLASSES];CIDS=[r[0] for r in CLASS]
DAMAGE=[('impact','Impuls','abstract ripple'),('pressure','Druck','concentric outline'),('signal','Signal','luminous wavelet'),('abrasion','Reibung','textured geometric mark'),('structural','Struktur','geometric lattice icon'),('osmotic','Osmose','abstract translucent ring'),('thermal','Wärme','amber gradient'),('radiant','Licht','teal luminous disk'),('disruption','Störung','broken abstract line')]
dmg=[r[0] for r in DAMAGE]
for i,g,_ in DAMAGE:tr(i,g);tr(i.title(),g)
GROUPS=[
('bacteria','Bacteria','Bakterien','#70d3bf','rod or oval inspired abstract forms','accuracy','impact','pressure','rod_cell','tiny','drift,glide','freshwater_droplet,soil_network,organic_detritus',[0,1,2,4,5,8,9,10,11,12,13,14,15,16,18,19,20,22,23]),
('archaea','Archaea','Archaeen','#b3bf68','robust abstract rounded and angular forms','resistance','thermal','radiant','rounded_cell','tiny','drift,glide','thermal_microzone,saline_basin,mineral_surface',[0,1,2,5,6,8,10,12,13,14,15,16,19,21,22,23]),
('viruses','Viruses','Virale Spielpartikel','#b38bee','wholly invented inert faceted particle-like game shapes; no real viral model','status_accuracy','signal','structural','faceted_particle','tiny','drift','deep_ocean_microzone,mineral_surface,ice_crystal_pocket',[0,10,12,13,14,16,18,21,22,23]),
('amoeboids','Amoeboids','Amöbenartige','#68c9e6','soft asymmetric transparent abstract folds','evasion','pressure','abrasion','amoeboid_cell','small','drift,flex,glide','freshwater_droplet,soil_network,sediment_layer',[0,2,3,4,5,8,10,11,12,13,14,15,17,18,19,22,23]),
('ciliates','Ciliates','Wimpertierartige','#86d3da','abstract oval forms with fine ornamental cilia-like fringes','initiative','signal','pressure','ciliated_cell','small','drift,ciliary_motion,glide','freshwater_droplet,deep_ocean_microzone,sunlit_pond',[0,2,3,4,5,7,8,10,11,12,13,14,15,17,18,19,22,23]),
('flagellates','Flagellates','Geißeltierartige','#76b9f1','elongated fictional forms with curved filament-like extensions','initiative','radiant','abrasion','flagellated_cell','tiny','drift,flagellar_motion,glide','freshwater_droplet,sunlit_pond,saline_basin',[0,2,3,4,5,7,8,10,12,13,14,15,17,18,19,22,23]),
('microfungi','Microfungi','Mikropilze','#c8ae8a','fictional rounded and filament-inspired organic shapes','healing','structural','radiant','filament_form','small','anchor,drift,flex','soil_network,organic_detritus,sediment_layer',[0,1,2,4,5,6,8,9,13,14,15,16,19,20,21,22,23]),
('microalgae','Microalgae','Mikroalgen','#9ee27d','green and blue luminous abstract oval or disc-like forms','healing','radiant','disruption','rounded_cell','tiny','drift,glide','sunlit_pond,freshwater_droplet,floating_biofilm',[0,2,4,5,7,8,9,10,13,14,15,16,18,19,20,22,23]),
('diatoms','Diatoms','Kieselalgenartige','#d0ca99','fictional mineral-inspired translucent geometric shells','defense','structural','abrasion','silica_form','small','drift,glide,anchor','mineral_surface,sunlit_pond,sediment_layer',[0,1,2,5,7,8,10,13,14,15,16,18,19,21,22,23]),
('cyanobacteria','Cyanobacteria','Cyanobakterien','#53d3d4','turquoise and green abstract bead or filament forms','status_resistance','radiant','pressure','filament_form','tiny','drift,glide,anchor','sunlit_pond,floating_biofilm,freshwater_droplet',[0,2,4,5,7,8,9,10,12,13,14,15,16,19,20,22,23]),
('immune_cells','Immune Cells','Defensive Spielzellen','#e4a8ba','invented soft defensive cell-like game silhouettes, no medical cellular model','defense','pressure','signal','vesicle_form','small','drift,flex,glide','freshwater_droplet,organic_detritus,floating_biofilm',[0,1,2,3,5,8,10,11,12,13,14,15,16,17,18,19,20,22,23]),
('bacteriophages','Bacteriophages','Phagenartige Spielpartikel','#a99de0','original fictional geometric particle sculpture with ornamental filaments, not real phage anatomy','crit','signal','structural','phage_particle','tiny','drift','mineral_surface,deep_ocean_microzone,saline_basin',[0,10,12,13,14,16,18,21,22,23]),
('spore_forms','Spore Forms','Sporenformen','#d6b17b','closed fictional rest-form shells with distinctive facets and ornamentation','status_resistance','structural','osmotic','spore_form','tiny','drift,anchor','soil_network,ice_crystal_pocket,sediment_layer',[0,1,2,5,6,8,9,13,14,15,16,19,20,21,22,23]),
('microfauna','Microfauna','Mikrofauna','#a8cc94','abstract miniature nonhumanoid invertebrate-inspired silhouettes, no actual taxa','attack','impact','signal','microfaunal_body','medium','crawl,flex,glide','moss_habitat,freshwater_droplet,soil_network',[0,1,2,3,5,8,10,11,12,13,14,15,16,17,18,19,22,23]),
('colonial_organisms','Colonial Organisms','Kolonieorganismen','#77ccb8','fictional mosaic of multiple separate abstract units','defense','structural','disruption','colony_form','large','anchor,collective_motion,drift','floating_biofilm,soil_network,organic_detritus',[0,1,2,4,5,7,8,9,10,12,13,14,15,16,19,20,21,22,23]),
('symbiotic_collectives','Symbiotic Collectives','Symbiotische Verbände','#99bbdf','invented visual association of different geometric microform silhouettes','healing','signal','pressure','collective_form','large','collective_motion,drift,glide','floating_biofilm,moss_habitat,mineral_surface',[0,1,2,4,5,7,8,9,10,12,13,14,15,16,19,20,22,23])]
# 16 individually designed fictional forms per group. Pure image/design
# vocabulary: no instructions, sequences, real-world organisms or experimental
# parameters. The shape descriptors are aesthetics, not functional models.
FORMS={
'bacteria':'''Azure Rod|Azurstäbchen|rounded turquoise oblong silhouette with one pale curved stripe
Amber Lozenge|Bernsteinraute|short amber capsule outline enclosing an abstract golden oval
Prism Arc|Prismenbogen|blue glasslike softly bent bar with pearly highlights
Virid Pebble|Viridiankiesel|small green oval with a smooth translucent halo
Rose Spiral|Rosenspirale|loose pink curved ribbon-shaped silhouette with soft edges
Indigo Capsule|Indigokapsel|elongated dark blue capsule with subtle violet rim
Ivory Triplet|Elfenbeindreiklang|three pearl-toned rounded lobes in a single fictional outline
Cinder Disc|Glutscheibe|flattened warm crimson disc with muted radial shading
Mosaic Baton|Mosaikstab|rounded ochre baton with irregular pastel mosaic pattern
Cyan Ripple|Cyanwelle|gentle cyan crescent with broad wave-shaped inner highlight
Moss Oval|Moosoval|green oval with mottled pale decorative surface
Iris Bead|Irisperle|purple rounded bead with a bright opalescent boundary
Silver Sickle|Silbersichel|thin silver curve with broad rounded tips
Topaz Loop|Topasschleife|closed yellow elliptical ribbon with a clear abstract center
Pearl Comma|Perlkomma|short gray-white curved capsule with soft tapered tip
Coral Facet|Korallenfacette|pink-orange oblong with angular decorative border''',
'archaea':'''Basalt Orb|Basaltkugel|charcoal sphere with pale concentric decorative rim
Opal Lens|Opallinse|iridescent lens-shaped silhouette with rounded edge
Copper Knot|Kupferknoten|warm copper three-lobed abstract outline
Jade Bar|Jadestab|deep green squat rectangular form with rounded ends
Amber Halo|Bernsteinhof|amber circular form with thick translucent halo
Violet Pebble|Violettkiesel|dark violet irregular rounded pebble outline
Glacier Seal|Gletschersiegel|blue-white faceted disc with pale central glow
Obsidian Ring|Obsidiankreis|dark glasslike ring with vivid cyan border
Quartz Tile|Quarzplättchen|pale polygonal tile with rounded vertices
Sunstone Arc|Sonnensteinbogen|golden broad arc with softly mottled surface
Slate Ribbon|Schieferband|flat gray-blue curved band with diffuse interior
Iris Cushion|Iriskissen|cushionlike violet oval with iridescent edges
Mica Knot|Glimmerknoten|three gently overlapping mica-colored lobes
Cobalt Dome|Kobaltkuppel|deep blue dome-shaped silhouette with glossy rim
Sandglass Oval|Sandglasoval|warm beige elongated oval with pale stripes
Emerald Plate|Smaragdplatte|flat green polygon with transparent nested decorative border''',
'viruses':'''Prism Token|Prismenmarke|invented inert translucent five-sided jewelry-like particle with violet rim
Echo Dice|Echowürfel|fictional rounded cube sculpture with soft cyan corner glints
Aurora Knot|Auroraknoten|inert abstract asymmetrical geometric charm with pastel halo
Sapphire Shard|Saphirsplitter|nonbiological fictional angular blue ornament with polished facets
Lumen Orb|Lumenkugel|pure abstract luminous sphere with two offset decorative bands
Obsidian Jewel|Obsidianjuwel|dark fictional glass pendant shape with rose edges
Mirror Polyform|Spiegelpolyform|polished fictional multi-faced ornament with irregular mirror gradients
Ivory Lantern|Elfenbeinlaterne|inert ivory polyhedron with a diffuse central light motif
Cobalt Crown|Kobaltkrone|abstract angular blue gemstone-like ornament with open decorative loops
Jade Prism|Jadeprisma|rounded green triangular glass charm
Rose Lantern|Rosenlaterne|inert softly pink layered hexagonal ornament
Cinder Halo|Gluthof|fictional orange faceted disc with a bright perimeter
Silver Pebble|Silberkiesel|smooth silver angular sculpture with rounded corners
Violet Compass|Violettkompass|abstract purple star-like medallion with blunt rounded edges
Amber Polyform|Bernsteinpolyform|asymmetric amber glass sculpture with decorative facets
Tranquil Facet|Ruhefacette|pearly pale angular token with teal light gradient''',
'amoeboids':'''Azure Drift|Azurdrift|soft translucent irregular rounded outline with broad lobes
Moon Ribbon|Mondband|wide silver fluidlike curve with rounded double tip
Cyan Petal|Cyanblüte|asymmetrical transparent three-lobed petal silhouette
Rose Lagoon|Rosenlagune|soft pink freeform oval with a gently scalloped border
Mint Ripple|Minzwelle|green flowing outline with rounded wave edges
Pearl Flow|Perlfluss|pale fluidlike shape with one broad indentation
Amber Veil|Bernsteinschleier|translucent amber asymmetrical folded sheet silhouette
Lilac Tide|Fliederflut|soft purple uneven circular form with smooth rounded arms
Obsidian Drift|Obsidiandrift|smoky transparent gray soft oval with subtle edge folds
Prism Fold|Prismenfalte|iridescent asymmetric folded oval
Dew Crescent|Tausichel|clear crescent with a rounded broad extension
Coral Ripple|Korallenwelle|warm pink fluidlike irregular three-lobed shape
Indigo Bloom|Indigoblüte|cool blue softly radiating scalloped disc
Jade Veil|Jadeschleier|transparent green wavy outline with layered painterly highlights
Topaz Cloud|Topaswolke|golden cloudlike mass with smooth translucent contours
Silver Roam|Silberwanderer|elongated irregular pearly shape with scalloped tip''',
'ciliates':'''Cyan Fringe|Cyanfranse|translucent oval with delicate ornamental short fringes
Aurum Lens|Aurumlinse|golden lens outline with feather-soft perimeter
Iris Slipper|Irisschuh|curved violet oval with evenly distributed painterly fringe
Jade Bell|Jadeglocke|green bell-shaped fictional silhouette with soft fringed edge
Amber Disc|Bernsteinscheibe|flat amber circular outline with pale edge filaments
Prism Feather|Prismenfeder|narrow opalescent leaflike form with fine decorative border
Dew Spoon|Taulöffel|curved clear rounded silhouette with pale ornamental fringe
Coral Comet|Korallenkomet|pink tapered elongated oval with wispy rim
Indigo Sail|Indigosegel|broad blue curved teardrop with fine ornamental edge
Ivory Shield|Elfenbeinschild|pale broad rounded diamond with delicate feathered outline
Moss Leaf|Moosblatt|green elongated leaflike disc with muted transparent border
Silver Crescent|Silbersichel|curved silver translucent crescent with soft fringe
Violet Cushion|Violettkissen|purple rounded square with fine perimeter strands
Sapphire Pebble|Saphirkiesel|blue uneven oval with pale fringe highlights
Rose Spindle|Rosenspindel|pink tapered spindle with wispy ornamental edges
Lumen Shell|Lumenhülle|clear oval shell-shaped silhouette with glowing decorative fringe''',
'flagellates':'''Echo Filament|Echofaden|translucent teardrop silhouette with one artistic curved trailing ribbon
Mint Kite|Minzdrachen|green diamondlike body and gently curled decorative strand
Indigo Ribbon|Indigoband|deep blue oblong with a long soft flowing artistic filament
Prism Comet|Prismenkomet|iridescent oval with two sweeping abstract ribbon trails
Amber Needle|Bernsteinnadel|rounded slender amber silhouette with bent decorative line
Pearl Kite|Perldrachen|pearly pointed oval with one floating curled strand
Rose Loop|Rosenschleife|pink rounded body beside an artistic closed loop
Azure Spindle|Azurspindel|elongated blue oval with winding translucent ribbon
Jade Teardrop|Jadeträne|green teardrop with delicate fluidlike decorative trail
Silver Sail|Silbersegel|pale angular rounded sail form and wispy line
Coral Dart|Korallenpfeil|coral tapered silhouette with gentle trailing curl
Violet Sweep|Violettschwung|purple rounded triangle with broad sweeping abstract filament
Topaz Feather|Topasfeder|yellow narrow oval with soft painterly trailing lines
Opal Thread|Opalfaden|opalescent bead-shaped silhouette and one decorative ribbon
Moss Drift|Moosdrift|muted green capsule and trailing wave-shaped line
Sapphire Arc|Saphirbogen|blue elliptical body with broad transparent curved extension''',
'microfungi':'''Amber Sprig|Bernsteinzweig|fictional rounded cluster with branching ornamental ribbon silhouette
Pearl Rosette|Perlrosette|pale cluster of rounded connected petals
Moss Knuckle|Moosknoten|greenish rounded three-lobed form with soft surface
Lilac Fan|Fliederfächer|violet abstract fanlike lobes in artistic arrangement
Ivory Thread|Elfenbeinfaden|pale winding ribbon sculpture with rounded branch tips
Coral Bloom|Korallenblüte|pink soft radial cluster of rounded abstract lobes
Jade Nest|Jadenest|green circular arrangement of intertwined broad decorative strands
Slate Tendril|Schieferranke|gray curled ornamental tube-like shape
Topaz Tassel|Topasquaste|amber hanging-looking cluster of thin decorative strands
Indigo Knot|Indigoknoten|dark blue braided organic-looking ornament
Rose Cushion|Rosenkissen|soft oval cluster of pink overlapping rounded pads
Cinder Cup|Glutkelch|orange shallow cup-shaped outline with fine decorative texture
Silver Lattice|Silbergitter|pale abstract interlocking strand mesh
Cyan Sprout|Cyansprosse|turquoise tapered oval with branching artistic border
Quartz Petal|Quarzblüte|pearly angular rounded petal cluster
Mica Ribbon|Glimmerband|shimmering pale tan flowing branching band''',
'microalgae':'''Virid Lens|Viridianlinse|bright green rounded disc with translucent layered interior colors
Azure Leaf|Azurblatt|blue-green elliptical leaflike form with luminous rim
Emerald Drop|Smaragdträne|green teardrop with glowing tiny artistic speckles
Lime Halo|Limettenhof|bright lime circle with clear outer ring
Olive Tile|Oliveplatte|flattened green polygon with soft translucent facets
Jade Crescent|Jadesichel|dark green curved disc with luminous pale perimeter
Mint Pearl|Minzperle|pale green bead with gradient glow
Teal Petal|Petrolblüte|turquoise asymmetrical rounded petal shape
Chartreuse Star|Chartreusestern|blunt softly rounded five-lobed green ornament
Cyan Saucer|Cyanuntertasse|flat cyan oval with clear central highlight
Virid Ribbon|Viridianband|gently curved green elongated shape with iridescent edge
Moss Mosaic|Moosmosaik|dark green rounded tile with irregular pastel pattern
Amberleaf|Bernsteinblatt|gold-green leaflike flat form
Silverbloom|Silberblüte|silver-turquoise scalloped round form
Neon Oval|Neonoval|fluorescent green translucent elliptical outline
Prism Lotus|Prismenlotus|green-blue abstract asymmetrical petal cluster''',
'diatoms':'''Silica Sentinel|Siliciumwächter|fictional translucent geometric lens with ornamental concentric grooves
Prism Boat|Prismenboot|long tapered glasslike oval with symmetrical decorative ridge
Quartz Wheel|Quarzrad|transparent circular disk with radial abstract pattern
Ivory Ladder|Elfenbeinleiter|elongated rounded rectangle with parallel decorative lines
Cobalt Tile|Kobaltplatte|blue polygonal plate with rounded facets
Jade Hexagon|Jadesechseck|six-sided translucent green geometric ornament
Amber Crescent|Bernsteinsichel|warm mineral-like curved disk with soft iridescence
Silver Flute|Silberflöte|elongated translucent cylinderlike sculpture with decorative ridges
Rose Trillium|Rosentrillium|three-lobed translucent pink geometric disk
Mica Prism|Glimmerprisma|clear layered angular prism with muted light highlights
Opal Shell|Opalhülle|symmetrical glasslike half-oval with pearly facets
Indigo Rosette|Indigorosette|radially patterned blue geometric disk
Cyan Crest|Cyankamm|flattened angular turquoise shape with ornamental ridge
Topaz Kite|Topasdrachen|golden transparent diamond-shaped outline
Slate Mosaic|Schiefermosaik|gray angular geometric disk with abstract tiled design
Pearl Lens|Perllinse|pale lens shape with evenly spaced decorative dotted pattern''',
'cyanobacteria':'''Turquoise Thread|Türkisfaden|fictional cyan ornamental line of rounded beads
Moss Garland|Moosgirlande|green abstract loop of soft rounded lobes
Azure Chain|Azurkette|blue-green alternating ornamental oval segments
Jade Coil|Jadespirale|gently curved green decorative filament silhouette
Mint Ribbon|Minzband|pale green flat undulating ribbon
Cyan Pearl|Cyanperle|round turquoise bead with soft halo
Virid Mosaic|Viridianmosaik|cluster of rounded green tiles with clear borders
Indigo Coil|Indigospirale|blue-violet curled fictional band
Aqua Sprig|Aquazweig|turquoise branching abstract ornament
Lime Knot|Limettenknoten|three rounded green lobes forming loose knot
Silver Strand|Silberstrang|pale blue elongated motif with subtle segmented decoration
Opaline Thread|Opalfaden|iridescent softly curved oval sequence
Coral Cyan|Korallencyan|red-tinged cyan curved ribbon with mottled colors
Echo Green|Grünecho|layered alternating green oval motifs
Amber Teal|Bernsteinpetrol|warm-cyan rounded elongated decorative cluster
Prism Garland|Prismengirlande|loop of translucent green-blue softly luminous shapes''',
'immune_cells':'''Pearl Guardian|Perlenwächter|fictional ivory rounded asymmetric game form with smooth translucent lobes
Rose Shield|Rosenschild|pink broad irregular rounded outline with pale rim
Azure Keeper|Azurhüter|soft blue scalloped shape with abstract internal shading
Mint Cushion|Minzkissen|green rounded compact form with pale gradient
Violet Halo|Violetthof|purple circular soft shape with thick luminous border
Coral Aegis|Korallenaegis|warm pink flattened irregular ellipse
Cyan Fold|Cyanfalte|turquoise overlapping rounded decorative contours
Silver Anchor|Silberanker|pearly asymmetric rounded outline with broad flat base
Amber Haven|Bernsteinzuflucht|golden cushionlike compact silhouette
Lilac Lens|Fliederlinse|translucent violet lens with muted edge folds
Obsidian Veil|Obsidianschleier|dark smoky irregular oval with bright border
Jade Refuge|Jadezuflucht|green scalloped compact disc
Ivory Drift|Elfenbeindrift|pale flowing rounded abstract shape
Opal Knot|Opalknoten|iridescent three-lobed soft sculpture
Slate Shell|Schieferhülle|gray rounded form with dark broad shaded edge
Topaz Ward|Topaswache|yellow irregular disk with softly folded perimeter''',
'bacteriophages':'''Prism Pendant|Prismenanhänger|invented inert gem-shaped particle sculpture with ornamental curved support filaments
Cobalt Ornament|Kobaltornament|fictional angular blue charm suspended among abstract flowing decorative lines
Echo Lantern|Echolaterne|inert diamondlike glass ornament with three broad curved embellishments
Obsidian Chime|Obsidianwindspiel|dark polygonal sculpture with asymmetrical pendant-like decorative strands
Amber Mobile|Bernsteinmobile|abstract warm gold polyhedral suspended ornament and rounded hanging motif
Rose Prism|Rosenprisma|pink inert faceted geometric sculpture with soft ornamental curves
Jade Dangle|Jadeanhänger|green angular fictional token, two sweeping decorative ribbons
Silver Facet|Silberfacette|polished pale glass-like polygon with tiny artistic corner glints
Ivory Chime|Elfenbeinwindspiel|ivory inert octagonal ornament and diffuse trailing lines
Aurora Pendant|Auroraanhänger|multicolor glasslike angular charm with delicate flowing decorations
Sapphire Mobile|Saphirmobile|deep blue polygonal sculpture with curved ornamental loops
Violet Hinge|Violettgelenk|fictional purple decorative geometry with asymmetrical thick arcs
Cinder Prism|Glutprisma|warm orange faceted ornament with soft translucent decorative tails
Quartz Chime|Quarzwindspiel|clear angular polished sculpture surrounded by wispy abstract ribbons
Lumen Token|Lumenmarke|bright pearl-like faceted medallion and bent decorative border
Mica Pendant|Glimmeranhänger|tan glasslike art object with layered abstract hanging lines''',
'spore_forms':'''Amber Seedform|Bernsteinkern|closed rounded fictional amber shell with smooth border
Basalt Capsule|Basaltkapsel|dark stone-colored oval with decorative pale rings
Jade Pebble|Jadekiesel|compact polished green ovoid with soft facets
Ivory Shell|Elfenbeinhülle|pale rounded form with subtly ribbed decorative surface
Topaz Knot|Topasknoten|golden three-part compact rounded shell
Cinder Dome|Glutkuppel|red-orange rounded dome with muted transparent edge
Slate Eggform|Schiefereiform|gray ovoid decorative shell with subtle blue gradient
Opal Capsule|Opalkapsel|iridescent elongated capsule with glossy rounded ends
Moss Seal|Moossiegel|green flattened ovoid and rough ornamental border
Silver Lens|Silberlinse|compact metallic-gray translucent lens
Rose Cocoon|Rosenkokon|pink rounded oval with broad layered decoration
Cyan Orb|Cyankugel|small teal rounded shell with bright perimeter
Violet Coffer|Violettkassette|compact purple cushion-shaped shell
Pearl Knot|Perlknoten|pearly softly faceted spherical silhouette
Quartz Dormant|Quarzruheform|transparent angular rounded closed ornament
Indigo Pod|Indigokapsel|dark blue compact elongated shell with narrow pale edge''',
'microfauna':'''Moss Wanderer|Mooswanderer|invented plump segmented miniature invertebrate-inspired body, rounded stubby appendage shapes
Pearl Whirler|Perlwirbler|fictional translucent barrel-like miniature with decorative radial fringe
Glass Crawler|Glaskriecher|transparent elongated abstract body with broad segmented rounded lobes
Jade Rover|Jadewanderer|green rounded miniature form with soft paired pad-like motifs
Cobalt Ripple|Kobaltwelle|blue elongated flexible-looking body with flowing folded outline
Amber Waddler|Bernsteinwatscher|stout rounded multi-lobed fictional miniature, warm translucent texture
Ivory Ribbonform|Elfenbeinbandform|pale long ribbon-shaped miniature with rounded contours
Rose Pebblewalker|Rosenkieselwanderer|pink compact segmented game creature with rounded ornamental appendages
Silver Roller|Silberroller|pale elongated barrel-like miniature with delicate fringe
Cyan Treader|Cyantreter|turquoise rounded miniature with abstract paired pads
Opal Curl|Opalrolle|iridescent curved fictional invertebrate-like silhouette
Slate Roamer|Schieferwanderer|gray elongated segmented form with blunt rounded contours
Topaz Snugform|Topasruheform|golden compact fictional miniature with thick rounded bands
Coral Flicker|Korallenflimmerer|warm pink transparent elongated body with soft wave outline
Virid Glider|Viridiangleiter|green flattened transparent wavy miniature
Prism Tumbler|Prismenroller|iridescent compact barrel-like body with gentle decorative fringe''',
'colonial_organisms':'''Obsidian Colony|Obsidiankolonie|fictional mosaic of dark separate rounded geometric units in broad cluster
Azure Array|Azurverbund|abstract blue arrangement of oval tiles in open crescent
Pearl Mosaic|Perlmosaik|many soft pearly beadlike shapes in flat decorative cluster
Cyan Garden|Cyangarten|fictional uneven cluster of green-blue rounded forms with clear gaps
Jade Canopy|Jadekronendach|green layered branching decorative mosaic
Amber Ring|Bernsteinring|warm gold circular arrangement of separated oval ornaments
Rose Cluster|Rosencluster|pink softly scalloped cluster of overlapping art motifs
Mica Grid|Glimmergitter|tan shimmering mosaic of irregular geometric tiles
Silver Patch|Silberfeld|clear gray flat patch of varied rounded abstract shapes
Topaz Reef|Topasriff|amber asymmetric decorative cluster of many smooth lobes
Virid Ribbonbed|Viridianbandfeld|green gently undulating strip of separate shapes
Prism Rosette|Prismenrosette|radial cluster of colored light-catching rounded tiles
Cobalt Arc|Kobaltbogen|blue crescent-like mosaic with clear central opening
Lilac Lattice|Fliedergitter|purple open grid of rounded abstract pieces
Mint Constellation|Minzkonstellation|pale green loosely spaced irregular cluster
Iris Mosaic|Irismosaik|violet iridescent layered patchwork of geometric lobes''',
'symbiotic_collectives':'''Prism Accord|Prismenbund|fictional juxtaposition of opaque green oval and clear violet angular shape
Echo Pair|Echopaar|two distinct rounded abstract forms with complementary blue and amber halos
Jade-Silver Union|Jade-Silber-Verband|fictional neighboring green and silver ornamental shapes in loosely arranged pair
Cyan Harmony|Cyanharmonie|turquoise soft shape beside a pale faceted form with decorative light rim
Rose Mosaic Union|Rosenmosaikbund|pink cluster next to two rounded amber ornaments
Obsidian Lumen|Obsidianlumen|dark geometric ornament next to transparent softly luminous oval
Mint Confluence|Minzverbund|two pale green and blue abstract lobes in adjacent composition
Iris Accord|Irisbund|violet crescent and cyan disc side by side
Amber-Slate Duo|Bernstein-Schiefer-Duo|warm tan rounded ornament beside gray angular tile
Pearl-Jade Array|Perl-Jade-Verbündete|pearly bead cluster and green elongated fictional silhouette
Silver Aurora|Silberaurora|pale translucent curve beside brightly colored geometric oval
Cobalt Bloom|Kobaltblüte|blue ornamental petal cluster with a pale softly rounded partner
Lime Prism|Limettenprisma|green flattened oval beside clear angular form
Coral Shelter|Korallenschutz|coral rounded cluster adjacent to clear faceted dome
Dew Echo|Tauecho|two clear irregular artistic shapes with contrasting diffuse color
Topaz-Iris Union|Topas-Iris-Verband|gold and violet abstract ornamental pair in open arrangement'''}
ANATOMIES={
'rod_cell':'Rod-shaped Form','rounded_cell':'Rounded Form','spiral_cell':'Curved Form','amoeboid_cell':'Flexible Form','ciliated_cell':'Fringed Form','flagellated_cell':'Ribbon Form','filament_form':'Filament Form','silica_form':'Mineral-inspired Form','vesicle_form':'Vesicle-inspired Form','faceted_particle':'Faceted Fictional Particle','phage_particle':'Decorative Fictional Particle','spore_form':'Rest Form','microfaunal_body':'Microfaunal Form','colony_form':'Colony Mosaic','collective_form':'Collective Mosaic'}
ANATOMY_DE=['Stäbchenform','Rundform','Gebogene Form','Flexible Form','Fransenform','Bandform','Fadenform','Mineralform','Bläschenform','Facettiertes Spielpartikel','Dekoratives Spielpartikel','Ruheform','Mikrofaunaform','Koloniemosaik','Verbundmosaik']
SLOTS=['outer_membrane','structural_envelope','internal_structure','mobility_apparatus','sensory_structures','energy_system','storage_structures','surface_receptors','protective_layer','repair_system','colony_interface']
SLOT_DE=['Äußere Membran','Strukturhülle','Innenstruktur','Bewegungsapparat','Sinnesstruktur','Energiesystem','Speicherstruktur','Oberflächenstruktur','Schutzschicht','Erholungssystem','Kolonieschnittstelle']
for k,g in zip(SLOTS,SLOT_DE):tr(translabel(k),g)
MOVES={'drift':'Drift','glide':'Glide','flex':'Flex','ciliary_motion':'Fringe Motion','flagellar_motion':'Ribbon Motion','crawl':'Crawl','anchor':'Anchor','collective_motion':'Collective Motion'}
for k,g in zip(MOVES,['Driften','Gleiten','Verformen','Fransenbewegung','Bandbewegung','Kriechen','Verankern','Verbundbewegung']):tr(MOVES[k],g)
HAB={
'freshwater_droplet':('Freshwater Droplet','Süßwassertropfen','clear_pool ripple_field'),
'deep_ocean_microzone':('Deep Ocean Microzone','Tiefsee-Mikrozone','dark_current open_depth'),
'sunlit_pond':('Sunlit Pond','Lichtdurchfluteter Teich','light_field glimmer_pool'),
'soil_network':('Soil Network','Bodennetz','grain_maze porous_gallery'),
'moss_habitat':('Moss Habitat','Mooshabitat','moss_pocket emerald_mesh'),
'mineral_surface':('Mineral Surface','Mineraloberfläche','prism_ridge crystal_terrace'),
'organic_detritus':('Organic Detritus','Organische Partikel','amber_fragments nutrient_mosaic'),
'floating_biofilm':('Floating Biofilm','Schwebender Verbund','film_margin layered_mesh'),
'ice_crystal_pocket':('Ice Crystal Pocket','Eiskristalltasche','frozen_lattice silver_pocket'),
'thermal_microzone':('Thermal Microzone','Wärme-Mikrozone','warm_glimmer amber_current'),
'saline_basin':('Saline Basin','Salzbecken','salt_mosaic clear_lattice'),
'sediment_layer':('Sediment Layer','Sedimentschicht','quiet_grains buried_channels')}
BASE_MOVES={a:['drift','glide'] for a in ANATOMIES}
BASE_MOVES.update(amoeboid_cell=['drift','flex','glide'],ciliated_cell=['drift','ciliary_motion','glide'],flagellated_cell=['drift','flagellar_motion','glide'],filament_form=['anchor','drift','flex','glide'],silica_form=['drift','glide','anchor'],vesicle_form=['drift','flex','glide'],faceted_particle=['drift'],phage_particle=['drift'],spore_form=['drift','anchor'],microfaunal_body=['crawl','flex','glide'],colony_form=['anchor','collective_motion','drift'],collective_form=['collective_motion','drift','glide'])
BASE_SLOTS={a:list(SLOTS[:10]) for a in ANATOMIES}
for a in ('rod_cell','rounded_cell','spiral_cell','amoeboid_cell','ciliated_cell','flagellated_cell','vesicle_form','microfaunal_body'):BASE_SLOTS[a]=['outer_membrane','internal_structure','mobility_apparatus','sensory_structures','energy_system','storage_structures','surface_receptors','protective_layer','repair_system']
for a in ('faceted_particle','phage_particle'):BASE_SLOTS[a]=['structural_envelope','surface_receptors','protective_layer']
BASE_SLOTS['spore_form']=['structural_envelope','internal_structure','storage_structures','protective_layer','repair_system']
BASE_SLOTS['silica_form']=['structural_envelope','internal_structure','energy_system','storage_structures','surface_receptors','protective_layer','repair_system']
for a in ('filament_form','colony_form','collective_form'):BASE_SLOTS[a]=list(SLOTS)
# Moderate game-only modifiers, no physical size or real environmental values.
types={a:{'name':tr(n,g),'allowed_movements':BASE_MOVES[a],'allowed_slots':BASE_SLOTS[a]} for (a,n),g in zip(ANATOMIES.items(),ANATOMY_DE)}
sizes={}
for id,n,g,mods in [('tiny','Tiny','Winzig',{'initiative':.05,'evasion':.025,'defense':-.025}),('small','Small','Klein',{'initiative':.03,'evasion':.015}),('medium','Medium','Mittel',{}),('large','Large','Groß',{'initiative':-.025,'defense':.035}),('huge','Huge','Riesig',{'initiative':-.04,'defense':.05}),('colossal','Colossal','Kolossal',{'initiative':-.05,'defense':.07})]:
 sizes[id]=dict(name=tr(n,g),modifiers=mods)
movements={id:{'name':name,'modifiers':mods} for id,name,mods in [('drift','Drift',{}),('glide','Glide',{'initiative':.015}),('flex','Flex',{'evasion':.008}),('ciliary_motion','Fringe Motion',{'initiative':.022}),('flagellar_motion','Ribbon Motion',{'initiative':.022}),('crawl','Crawl',{'status_resistance':.01}),('anchor','Anchor',{'defense':.015}),('collective_motion','Collective Motion',{'status_resistance':.015})]}
habitats={};hmod=[{}, {'status_resistance':.018},{'initiative':.025},{'defense':.02},{'evasion':.012},{'defense':.025},{'accuracy':.015},{'status_resistance':.02},{'defense':.02},{'initiative':.018},{'status_resistance':.02},{'defense':.02}]
hmov=[('glide',{'initiative':.01}),('drift',{'evasion':.008}),('flagellar_motion',{'initiative':.01}),('anchor',{'defense':.01}),('crawl',{'evasion':.009}),('anchor',{'defense':.012}),('glide',{'accuracy':.01}),('collective_motion',{'status_resistance':.012}),('anchor',{'defense':.01}),('drift',{'initiative':.01}),('flex',{'evasion':.008}),('crawl',{'defense':.01})]
for i,(id,(n,g,scene)) in enumerate(HAB.items()):
 m,bonus=hmov[i];habitats[id]={'name':tr(n,g),'scene_ids':[id,*scene.split()],'matched_modifiers':hmod[i],'movement_bonuses':{m:bonus}}
out('content/anatomy.json',{'enabled':True,'origin_from_habitat':True,'types':types,'sizes':sizes,'movements':movements,'habitats':habitats,'class_requirements':{},'age_phases':{'young_adult':'Early Form','adult':'Stable Form','mature':'Developed Form'}})
for n,g in [('Early Form','Frühe Form'),('Stable Form','Stabile Form'),('Developed Form','Entwickelte Form'),('young_adult','Frühe Form'),('adult','Stabile Form'),('mature','Entwickelte Form')]:tr(n,g)
# Mononyms and multiword specimen designations are creative and non-taxonomic.
prefix='Azure Aurum Echo Opal Obsidian Jade Pearl Prism Coral Slate Cyan Mint Iris Saffron Mica Silver Indigo Amber Lumen Virid Moss Cobalt Ivory Quartz Topaz Rose Lilac Dew Glacier Basalt Teal Onyx Jadeite Lumina Verdant Cerulean Nova Halo Ember Solstice Nimbus Shimmer Gleam Sable Aster Nebula Mirage Vesper Fable Eon'.split()
suffix='Arc Orb Drift Loop Spiral Halo Ribbon Lens Pebble Mosaic Beacon Crest Fold Trace Ripple Knot Bloom Flare Array Thread Glimmer Form Pearl Disc Veil Glyph Lantern Facet Dew Field Echo Crown Tile Glint Wave Union Motif Compass Fan Nest Fringe Shade'.split()
first=list(dict.fromkeys([a+' '+b for a in prefix for b in suffix]+[a+'-'+str(i) for a in prefix[:18] for i in range(1,21)]+['Viridion','Echoform','Lumina','Prismara','Aureline','Mossora','Cyanveil','Opaline','Nucleus Prime']))
pools={gid:{'first':first,'first_female':first,'first_male':first,'first_nonbinary':first,'last':['Form'],'alias':['Form'],'naming_convention':'Fictional specimen designation; never a human identity or scientific strain.'} for gid,*_ in GROUPS}
out('names/names.json',{'name_mode':'mononym','sexless':True,'pool_policy':'strict','alias_policy':'deterministic','alias_probability':0,**pools['bacteria'],'pools':pools})
profiles={};factions={};rules=[];sets={};synergies=[]
omit=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear','clothes','armor_style','accessory','ornament','cultural_symbol','facial_expression']
for idx,(gid,n,g,color,visual,stat,strong,weak,an,size,mov,hab,cl_indexes) in enumerate(GROUPS):
 tr(n,g);p=dict(name=n,species=gid,name_pool=gid,description=tr('Fictional game-form group inspired by abstract visual motifs: '+n+'.','Fiktionale Spielformgruppe mit abstrakten visuellen Motiven: '+g+'.'),portrait_hint=visual,actual_age_max=100,allowed_classes=[CIDS[j] for j in cl_indexes],resistances={strong:.035,weak:-.035},status_resistances={},appearance={},subtypes=[],attribute_bonus={},growth_bonus={},portrait_pool_subtypes=True,portrait_pool_legacy=False,portrait_pool_genderless=True,nonbiological=gid in ('viruses','bacteriophages'),
 visual={'anatomy':visual+'. One wholly invented non-anthropomorphic microform art subject, no real organism or pathogen; exact selected fictional shape is primary.','composition':'square microscopic-inspired artistic closeup showing entire fictional silhouette, enough margin around decorations','nonhumanoid':True,'genderless':True,'omit_traits':omit,'clothing':'unadorned abstract natural-looking fictional shape','environment':'fictional abstract microscopic world, not a medical specimen or actual laboratory image','lighting':'darkfield-inspired artistic glow, not real measurement data'})
 for j,line in enumerate(FORMS[gid].splitlines()):
  en,ger,vis=line.split('|');sid=gid+'_'+slug(en)
  a=an
  if gid=='bacteria':
   if any(x in en for x in ('Spiral','Arc','Sickle','Comma','Loop','Ripple')):a='spiral_cell'
   elif any(x in en for x in ('Pebble','Disc','Oval','Bead')):a='rounded_cell'
  if gid=='microfungi' and any(x in en for x in ('Rosette','Cushion','Cup','Petal')):a='rounded_cell'
  if gid=='microalgae' and any(x in en for x in ('Ribbon','Leaf')):a='spiral_cell'
  if gid=='cyanobacteria' and any(x in en for x in ('Pearl','Knot','Mosaic')):a='rounded_cell'
  # Different silhouettes and scale bands remain game abstractions.
  z=size
  if gid not in ('viruses','bacteriophages'):
   if j in (5,10,14) and size=='tiny':z='small'
   elif j in (7,15) and size=='small':z='medium'
   elif j in (4,11) and size=='medium':z='large'
   elif j in (6,12) and size=='large':z='huge'
  mv=[m for m in mov.split(',') if m in BASE_MOVES[a]] or BASE_MOVES[a][:1]
  hs=hab.split(',');preferred=[hs[j%len(hs)],hs[(j+1)%len(hs)]]
  # Specialize each form within group without blanket access to all classes.
  cs=[CIDS[k] for k in cl_indexes if (j+k)%7!=0 or k in (0,10,13,16,23)]
  # Particle forms never get life-like chemical, colony or reproduction mechanics.
  if gid in ('viruses','bacteriophages'):cs=[c for c in cs if c not in ('replicator','colony_architect','phototroph','chemotroph','phagocyte','regenerator')]
  v=f'{en}, original fictional {n.lower()} game form: {vis}. No real taxon, actual molecular structure, medical or pathogen representation.'
  tr(en,ger);tr(v,ger+': eigens entwickelte fiktionale Gestalt ohne realen Taxonbezug.')
  fs=['Clear artistic silhouette','Diffuse artistic silhouette'];tr(fs[0],'Klare künstlerische Silhouette');tr(fs[1],'Diffuse künstlerische Silhouette')
  env='Decorative protective envelope' if a in ('faceted_particle','phage_particle','spore_form','silica_form') else 'Translucent art boundary'
  econ='Abstract game reserve only'
  tr(env,'Dekorative Schutzhülle' if a in ('faceted_particle','phage_particle','spore_form','silica_form') else 'Transparente Kunstkontur');tr(econ,'Nur abstrakte Spielreserve')
  kind='form' # generic anatomy/compendium supports fictional forms in v1.9
  sub=dict(id=sid,name=en,weight=1,forms=rows(*fs),traits=tr(v,ger+': eigens entwickelte fiktionale Gestalt ohne realen Taxonbezug.'),portrait_hint=v,taxon_id=sid,taxon_name=en,variant_kind=kind,scientific_name='Fictional form (not a taxon)',anatomy_id=a,size_id=z,movement_ids=mv,habitat_ids=preferred,natural_slots=BASE_SLOTS[a],allowed_classes=cs,envelope_type=env,energy_economy=econ,
      visual={'anatomy':v,'details':vis,'clothing':'unadorned fictional art form'},form_visuals={fs[0]:{'anatomy':v,'details':'clear artistic silhouette'},fs[1]:{'anatomy':v,'details':'diffuse artistic highlights retaining exact silhouette'}},appearance={},resistances={},attribute_bonus={},growth_bonus={})
  p['subtypes'].append(sub);rules.append({'target':'class','when':{'subtype':[sid]},'allow':cs})
 profiles[gid]=p;factions[gid]=dict(id=gid,name=n,description=p['description'],theme=n+' abstract fictional game group',color=color,bonus_stat=stat,bonus_two=.02,bonus_three=.03,bonus_four=.04,bonus_five=.05,set_id='faction_'+gid,set_name=tr(n+' Adaptations',g+'-Anpassungen'),name_pool=gid,icon_prompt='Original centered abstract artistic microform shape inspired by '+visual+', medium neutral gray, no text, no actual scientific diagram')
 sets['faction_'+gid]=dict(name=factions[gid]['set_name'],theme=n+' abstract adaptations',bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},boss_only=True,faction_only=True,faction_id=gid)
 if gid in ('viruses','bacteriophages'):
  sets['faction_'+gid]['bonuses']={'2':{'initiative':2},'3':{'defense':2,'accuracy':.01,'crit':.013}}
 elif gid=='spore_forms':
  sets['faction_'+gid]['bonuses']['5']=sets['faction_'+gid]['bonuses'].pop('6')
 rules.append({'target':'class','when':{'faction':[gid]},'allow':p['allowed_classes']})
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s[0]:1 for s in GROUPS},label='Biological Group',label_plural='Biological Groups',group_label='Biological Group',tiers=[[0,'Unexplored'],[15,'Familiar'],[50,'Connected'],[120,'Stable'],[250,'Resonant'],[450,'Established']],shop_supplies={'id':'supplies','name':'Abstract Reserve','tier':1,'cost':4,'kind':'materials','materials':{'energy_reserve':5,'nutrient_points':4,'structural_points':2,'adaptation_points':1}})
classes=[]
for id,n,g,role,other,attrs,typ,typ2,res,vis,_ in CLASS:
 tr(n,g);title=tr(n+' Development',g+'-Entwicklung')
 classes.append(dict(id=id,name=n,role=role,secondary_role=other,role_label={'tank':'Tank','controller':'Control','support':'Support','damage':'Damage','healer':'Healer','summoner':'Summoner'}[role],description=tr(n+' is an abstract fictional microcosmic RPG specialization, not a biological process.',g+' ist eine abstrakte fiktionale Mikro-RPG-Spezialisierung, kein biologisches Verfahren.'),preferred=attrs.split(),tags=[typ,typ2,role,'microform'],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ('support','summoner') else 'damage','defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'],icon='target',portrait_hint=vis,icon_prompt='Single centered abstract artistic microform symbol for '+n+', medium gray; no scientific diagram or human imagery.',gear_recommendation='Compatible abstract adaptation only',resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))
if not os.environ.get('MICRO_KEEP_VISUALS'):out('content/species.json',profiles)
out('content/factions.json',fd);out('content/classes.json',classes);out('content/compatibility.json',{'version':1,'rules':rules});out('content/damage_types.json',dmg);out('content/mastery.json',{c['id']:c['mastery'] for c in classes})
print('Microcosmos variants',sum(len(p['subtypes']) for p in profiles.values()),'groups',len(profiles))
# Abstract game status mechanics; no real disease, infection, or environmental
# cultivation conditions. All numeric values below are RPG balance parameters.
STATUS=[
('drained','Drained','Entladen','negative','signal',{'attack':-.09,'initiative':-.07},0,0,1,{}),
('unstable','Unstable','Instabil','negative','structural',{'defense':-.10},.012,0,1,{}),
('disrupted','Disrupted','Gestört','negative','disruption',{'status_accuracy':-.12,'accuracy':-.08},0,0,1,{}),
('pressured','Pressured','Unter Druck','negative','pressure',{'defense':-.10,'initiative':-.08},0,0,1,{}),
('shielded','Shielded','Geschützt','positive','structural',{'damage_taken':-.10},0,0,1,{}),
('adapted','Adapted','Angepasst','positive','osmotic',{'status_resistance':.10},0,0,1,{'resistance_mods':{'osmotic':.08,'thermal':.08}}),
('restoring','Restoring','Erholend','positive','radiant',{},0,.027,1,{}),
('condensed','Condensed','Verdichtet','positive','structural',{'defense':.16},0,0,1,{}),
('charged','Charged','Aufgeladen','positive','radiant',{'attack':.10,'accuracy':.06},0,0,1,{'resource_condition':{'resource':'cellular_energy','min':2}}),
('linked','Linked','Verbunden','positive','signal',{'status_resistance':.10,'defense':.06},0,0,1,{}),
('dormant','Dormant','Ruhend','positive','structural',{'damage_taken':-.13,'attack':-.08,'initiative':-.05},0,0,1,{}),
('signal_mark','Signal Mark','Signalmarke','negative','signal',{'damage_taken':.09},0,0,1,{}),
('fragmented','Fragmented','Fragmentiert','negative','structural',{'defense':-.10},.015,0,1,{}),
('disoriented','Disoriented','Desorientiert','negative','signal',{'accuracy':-.12,'evasion':-.05},0,0,1,{}),
('exposed','Exposed','Ungeschützt','negative','abrasion',{'defense':-.13},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','pressure',{'initiative':-.14},0,0,1,{}),
('regenerating','Regenerating','Regenerierend','positive','radiant',{},0,.025,1,{}),
('fortified','Fortified','Verstärkt','positive','structural',{'defense':.17},0,0,1,{}),
('focused','Focused','Fokussiert','positive','signal',{'accuracy':.12,'crit':.05},0,0,1,{}),
('rooted','Anchored','Verankert','negative','pressure',{'initiative':-.13,'evasion':-.10},0,0,1,{}),
('stunned','Pause','Pause','negative','pressure',{},0,0,1,{'stun':True}),
('guarded','Guarded','Gedeckt','positive','structural',{'defense':.16},0,0,1,{}),
('haste','Quickened','Beschleunigt','positive','signal',{'initiative':.16},0,0,1,{}),
('marked','Marked','Markiert','negative','signal',{'damage_taken':.09},0,0,1,{}),
('cloaked','Concealed','Verborgen','positive','signal',{'evasion':.14},0,0,1,{}),
('warded','Warded','Abgeschirmt','positive','structural',{'status_resistance':.12},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','impact',{'attack':-.12},0,0,1,{}),
('inspired','Coordinated','Koordiniert','positive','signal',{'attack':.07,'accuracy':.05},0,0,1,{}),
('empowered','Empowered','Gestärkt','positive','radiant',{'attack':.12},0,0,1,{}),
('enraged','Overextended','Überfordert','positive','impact',{'attack':.14,'defense':-.08},0,0,1,{}),
('blessed','Stable','Stabil','positive','structural',{'status_resistance':.10,'defense':.07},0,0,1,{}),
('counterattack','Reactive Guard','Reaktive Abwehr','positive','impact',{},0,0,1,{'counter':True}),
('last_stand','Resolve','Entschlossenheit','positive','structural',{'defense':.12,'attack':.08},0,0,1,{}),
('rallying_cry','Shared Signal','Gemeinsames Signal','positive','signal',{'initiative':.08,'status_resistance':.06},0,0,1,{}),
('lucky_momentum','Flow Momentum','Flussschwung','positive','signal',{'crit':.06,'evasion':.05},0,0,1,{}),
('temporary_immunity','Brief Adaptation','Kurze Anpassung','positive','structural',{},0,0,1,{'immunity':True}),
('silenced','Interrupted','Unterbrochen','negative','signal',{},0,0,1,{'silence':True}),
('disarmed','Unsettled','Verunsichert','negative','pressure',{'attack':-.07},0,0,1,{}),
('thermal_drift','Thermal Drift','Wärmedrift','negative','thermal',{'initiative':-.07},.010,0,1,{}),
('osmotic_pressure','Osmotic Pressure','Osmotischer Spieldruck','negative','osmotic',{'defense':-.09},.010,0,1,{}),
('energy_screen','Energy Screen','Energieschirm','positive','structural',{'damage_taken':-.12},0,0,1,{'resource_upkeep':{'resource':'cellular_energy','amount':1,'timing':'turn'}}),
('integrity_screen','Integrity Screen','Integritätsschirm','positive','structural',{'defense':.15},0,0,1,{'resource_upkeep':{'resource':'structural_integrity','amount':1,'timing':'round'}}),
('nutrient_focus','Reserve Focus','Reservefokus','positive','radiant',{'status_accuracy':.10},0,0,1,{'resource_condition':{'resource':'nutrients','min':3}}),
('prism_ready','Prism Ready','Prismenbereitschaft','positive','signal',{'initiative':.10,'evasion':.05},0,0,1,{}),
('linked_guard','Linked Guard','Verbundschutz','positive','signal',{'damage_taken':-.09,'status_resistance':.07},0,0,1,{}),
('envelope_ready','Envelope Ready','Hüllenbereitschaft','positive','structural',{'defense':.13},0,0,1,{}),
('balanced_rest','Balanced Rest','Ausgewogene Ruhe','positive','radiant',{'status_resistance':.08},0,.015,1,{}),
('signal_echo','Signal Echo','Signalecho','negative','signal',{'accuracy':-.10},0,0,1,{})]
STATUS_BY_TYPE=dict(zip(dmg,['weakened','pressured','signal_mark','exposed','fragmented','osmotic_pressure','thermal_drift','drained','disrupted']))
status_defs=[];st_names={};st_de={}
stats_de={'hp':'LP','attack':'Angriff','defense':'Verteidigung','initiative':'Initiative','accuracy':'Genauigkeit','evasion':'Ausweichen','crit':'Kritische Treffer','status_accuracy':'Statuseffekt-Genauigkeit','status_resistance':'Statusresistenz','resistance':'Resistenz','damage_taken':'Erlittener Schaden','healing':'Heilung'}
for id,name,ger,kind,typ,mods,dot,hot,stack,flags in STATUS:
    tr(name,ger);st_names[id]=name;st_de[id]=ger
    en=[f'{k.replace("_"," ")} {int(v*100):+d}%' for k,v in mods.items()];dg=[f'{stats_de.get(k,k)} {int(v*100):+d} %' for k,v in mods.items()]
    if dot:en.append(f'{dot*100:.1f}% max HP {typ} damage per turn');dg.append(f'{dot*100:.1f} % max. LP {de[typ]}-Schaden pro Zug')
    if hot:en.append(f'{hot*100:.1f}% max HP healed per turn');dg.append(f'{hot*100:.1f} % max. LP Heilung pro Zug')
    if stack>1:en.append(f'up to {stack} stacks');dg.append(f'bis zu {stack} Stapel')
    for damage_kind,value in flags.get('resistance_mods',{}).items():
        en.append(f'{damage_kind} resistance {int(value*100):+d}%')
        dg.append(f'{de[damage_kind]}-Resistenz {int(value*100):+d} %')
    if flags.get('stun'):
        en.append('next action lost; stun guard prevents lockout');dg.append('nächste Aktion verloren; Kontrollschutz verhindert Dauerschleifen')
    if flags.get('disarm'):
        en.append('blocks attacks using disarm-sensitive damage types, not every action');dg.append('blockiert Angriffe empfindlicher Schadensarten, nicht jede Aktion')
    if flags.get('silence'):
        en.append('special abilities temporarily disabled; basic attack remains');dg.append('Spezialfähigkeiten vorübergehend gesperrt; Basisangriff bleibt')
    if flags.get('immunity'):
        en.append('negative statuses temporarily resisted');dg.append('vorübergehender Schutz vor negativen Statuseffekten')
    if flags.get('resource_condition'):
        q=flags['resource_condition'];en.append('active while abstract '+q['resource']+' ≥ '+str(q['min']));dg.append('aktiv bei abstrakter Ressource '+q['resource']+' ≥ '+str(q['min']))
    if flags.get('resource_upkeep'):
        q=flags['resource_upkeep'];en.append('bounded game upkeep '+str(q['amount'])+' '+q['resource']+' per '+q['timing']);dg.append('begrenzte Spielkosten '+str(q['amount'])+' '+q['resource']+' pro '+q['timing'])
    if flags.get('counter'):
        en.append('40% chance to counter an attacker once per action');dg.append('40 % Chance auf einen Gegenangriff pro Aktion')
    desc=tr(name+': '+('; '.join(en) or 'Temporary combat state.'),ger+': '+('; '.join(dg) or 'Vorübergehender Kampfzustand.'))
    status_defs.append(dict(id=id,name=name,kind=kind,mods=mods,dot=dot,hot=hot,stack=stack,damage_type=typ,description=desc,
        icon_prompt=name+', one clear high-contrast color-coded abstract microscopic art status emblem, exactly centered on neutral medium gray, no text',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('cellular_energy','Cellular Energy','Zellenergie','#56dacf',10,7,2,0,'Finite abstract RPG action reserve; no real energetic value.','Begrenzte abstrakte RPG-Aktionsreserve ohne realen Energiewert.'),
('nutrients','Nutrients','Nährstoffpunkte','#c3d981',10,7,2,0,'Finite fictional RPG support reserve, not actual biological nutrients.','Begrenzte fiktive RPG-Unterstützungsreserve, keine echten biologischen Nährstoffe.'),
('structural_integrity','Structural Integrity','Strukturintegrität','#a9a2df',10,7,2,0,'Finite RPG shield and adaptation reserve, abstract points only.','Begrenzte RPG-Schutz- und Anpassungsreserve, nur abstrakte Punkte.')]
resource_defs=[];rs_name={};rs_de={}
for id,n,g,col,m,s,r,a,desc,dg in RESOURCE:
 tr(n,g);tr(desc,dg);rs_name[id]=n;rs_de[id]=g
 resource_defs.append(dict(id=id,name=n,color=col,max=m,start=s,regen=r,action_gain=a,regen_timing='round',description=desc,icon_prompt='A single bold original abstract microscopic RPG resource symbol: '+n+', '+col+', centered medium gray, no experimental imagery.'))
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:list(dict.fromkeys(x[8].split()+[r[0] for r in RESOURCE])) for x in CLASS},'groups':{'faction':{}},'default':[r[0] for r in RESOURCE],'ap_mode':'both','habitat_regen':{'sunlit_pond':{'cellular_energy':1},'organic_detritus':{'nutrients':1},'mineral_surface':{'structural_integrity':1},'floating_biofilm':{'structural_integrity':1},'freshwater_droplet':{'cellular_energy':1}}})
character=orig('content/character_rules.json')
character['stats']['hp']['level']=3.1;character['stats']['attack']['max_terms'][0]['coefficient']=1.68
out('content/character_rules.json',character);out('content/rarity.json',orig('content/rarity.json'));out('content/balancing.json',orig('content/balancing.json'))
# Ephemeral abstract support tokens. These are not real daughter cells or
# particles and never depict or model a biological reproduction mechanism.
SUMMONS=[
('glimmer_mote','Glimmer Mote','Glimmermarke','one abstract turquoise light token, decorative rounded nonliving game shape','replicator','signal','damage',.46,'enemy',[{'op':'damage','type':'signal','power':.36},{'op':'status','status':'signal_mark','duration':1,'chance':.64}],'control'),
('reserve_mote','Reserve Mote','Reservemarke','one abstract golden rounded light token, no cellular model','replicator','radiant','heal',.07,'ally',[{'op':'resource','resource':'cellular_energy','power':2},{'op':'heal','power':.055}],'healing'),
('integrity_mote','Integrity Mote','Integritätsmarke','one abstract violet geometric reserve-token icon','replicator','structural','shield',.07,'ally',[{'op':'shield','power':.11},{'op':'resource','resource':'structural_integrity','power':1}],'protection'),
('colony_mosaic','Colony Mosaic','Koloniemosaik','one independent abstract geometric mosaic ornament, not biological formation','colony_architect','structural','shield',.08,'all_allies',[{'op':'shield','power':.065}],'protection'),
('balance_fragment','Balance Fragment','Balancefragment','one abstract cyan-purple decorative shard','colony_architect','signal','heal',.07,'ally',[{'op':'heal','power':.105},{'op':'cleanse','power':1}],'healing'),
('coordination_token','Coordination Token','Koordinationsmarke','one abstract amber and teal geometric token','colony_architect','signal','damage',.42,'enemy',[{'op':'damage','type':'signal','power':.39},{'op':'status','status':'disrupted','duration':1,'chance':.55}],'control'),
('symbiotic_token','Symbiotic Token','Symbiosemarke','one abstract twin-color translucent light token','symbiont','radiant','heal',.075,'ally',[{'op':'resource','resource':'nutrients','power':2},{'op':'heal','power':.06}],'healing'),
('guard_fragment','Guard Fragment','Schutzfragment','one abstract solid silver-blue layered ornament','biofilm_guardian','structural','shield',.085,'ally',[{'op':'shield','power':.12},{'op':'status','status':'guarded','duration':1,'chance':1}],'protection')]
summon_defs=[];summon_names={};summon_de={}
for i,(id,n,g,vis,cl,typ,op,power,target,effects,priority) in enumerate(SUMMONS):
 summon_names[id]=tr(n,g);summon_de[id]=g
 summon_defs.append(dict(id=id,name=n,description=tr(vis,g+' – rein abstrakte temporäre Spielmarke.'),portrait_hint=vis,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=[],
   stats={'hp':.30,'attack':.35 if op=='damage' else .25,'defense':.58,'initiative':.86},
   damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority=priority,
   skills=[{'id':'summon_skill_mc_'+id,'name':tr(n+' Action',g+'-Aktion'),'description':tr('Bounded action of an abstract temporary RPG token.','Begrenzte Aktion einer abstrakten temporären RPG-Marke.'),'target':target,'category':'support' if op!='damage' else 'direct','ap':2,'cooldown':2,'accuracy':.94,'critical':False,'animation':typ,'effects':effects}]))
out('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':9,'max_total_per_owner':3,'lifetime':'rounds','templates':summon_defs})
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
    elif op=='summon':a=f'Create token {summon_names[e["summon"]]}';b=f'Ruft: {summon_de[e["summon"]]}'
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
    if e.get('resource_condition'):
        q=e['resource_condition'];a+=' while '+rs_name[q['resource']]+' ≥ '+str(q['min']);b+=' solange '+rs_de[q['resource']]+' ≥ '+str(q['min'])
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
    elif code=='secondary_combo':cost=3;cd=2;e=[spec_hit(typ2,1.11*factor,arg,.28,pierce=.10)]
    elif code=='lightning_combo':cost=3;cd=2;e=[spec_hit('signal',.91*factor,arg,.23),st('disoriented',2,.58)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('drained',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('drained',2,.65)]
    elif code=='power_disrupt':cat,cost,cd='debuff',3,2;e=[d(.88),eff('dispel',1),st(arg,2,.75)]
    elif code=='dispel':cat,cost,cd='control',2,2;e=[eff('dispel',2),st('exposed',2,.68)]
    elif code=='drain':cat,cost,cd='control',2,2;e=[d(.62),eff('drain_resource',2,resource=arg),st('drained',2,.70)]
    elif code=='steal':cat,cost,cd='control',2,2;e=[d(.76),eff('transfer_resource',2,resource=arg,direction='steal')]
    elif code=='gift':cat,target,cost,cd='support','ally',1,2;e=[eff('transfer_resource',2,resource=arg,direction='give'),st('inspired',2,1)]
    elif code=='guard_hit':cost=2;e=[d(.82),eff('shield',.10,to='self')]
    elif code=='guard_ally':cat,target,cost,cd='support','ally',2,1;e=[eff('shield',.15),st('guarded',2,1)]
    elif code=='teamshield':cat,target,cost,cd='support','all_allies',3,2;e=[eff('shield',.105)]
    elif code=='shield_heal':cat,target,cost,cd='support','ally',3,2;e=[eff('shield',.15),eff('heal',.08)]
    elif code=='heal_shield':cat,target,cost,cd='support','ally',2,2;e=[eff('heal',.13),eff('shield',.10)]
    elif code=='fortify':cat,target,cost,cd='buff','self',2,2;e=[st('fortified',3,1),eff('shield',.10)]
    elif code=='counter_buff':cat,target,cost,cd='buff','self',2,2;e=[st('counterattack',2,1),st('shielded',2,1)]
    elif code=='adapt':cat,target,cost,cd='buff','ally',2,2;e=[st('warded',3,1),eff('cleanse',1)]
    elif code=='field_seal':cat,target,cost,cd='buff','all_allies',3,3;e=[st('adapted',2,1),eff('shield',.05)]
    elif code=='repair':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.16),st('regenerating',3,1)]
    elif code=='overclock':cat,target,cost,cd='buff','self',2,2;e=[st('charged',2,1),eff('resource',1,resource=main)]
    elif code=='mutate':cat,target,cost,cd='buff','self',3,2;e=[st('empowered',3,1),st('warded',2,1)]
    elif code=='burrow':cat,target,cost,cd='buff','self',2,3;e=[st('dormant',2,1),st('guarded',2,1)]
    elif code=='stillness':cat,target,cost,cd='buff','self',2,2;e=[st('dormant',2,1),eff('cleanse',1)]
    elif code=='quills':cat,target,cost,cd='buff','self',2,2;e=[st('condensed',2,1),eff('shield',.08)]
    elif code=='energy_screen':cat,target,cost,cd='buff','ally',2,2;e=[st('energy_screen',3,1),eff('shield',.09)]
    elif code=='integrity_screen':cat,target,cost,cd='buff','all_allies',3,3;e=[st('integrity_screen',2,1),eff('shield',.065)]
    elif code=='linked_guard':cat,target,cost,cd='buff','all_allies',3,2;e=[st('linked_guard',2,1),st('linked',2,1)]
    elif code=='channel':cat,target,cost,cd='support','ally',1,2;e=[eff('resource',2,resource=arg),st('charged',2,1)]
    elif code=='pass_conditional':cat,target,cost,cd='passive','self',0,0;e=[eff('passive_mod',.06,stat='defense',resource_condition={'resource':main,'min':4}),pmod('status_resistance',.025)]
    elif code=='pass_reserve':cat,target,cost,cd='passive','self',0,0;e=[eff('round_heal',.013,resource_condition={'resource':main,'min':3}),pmod('initiative',.018)]
    elif code=='teamguard':cat,target,cost,cd='buff','all_allies',3,3;e=[st('guarded',2,1),eff('shield',.065)]
    elif code=='last_stand':cat,target,cost,cd='support','self',4,3;e=[eff('shield',.21),eff('heal',.13),st('last_stand',2,1)]
    elif code=='resist':cat,target,cost,cd='buff','ally',2,2;e=[st('warded',3,1),st('blessed',2,1)]
    elif code=='sanctuary':cat,target,cost,cd='support','all_allies',5,4;e=[eff('shield',.10),eff('heal',.08),st('warded',2,1)]
    elif code=='heal':cat,target,cost,cd='support','ally',2,1;e=[eff('heal',.20)]
    elif code=='heal_deep':cat,target,cost,cd='support','ally',4,3;e=[eff('heal',.27),st('regenerating',2,1)]
    elif code=='heal_blessed':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.23),st('blessed',3,1)]
    elif code=='clean_heal':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',1),eff('heal',.18)]
    elif code=='cleanse':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',2),st('warded',2,1)]
    elif code=='teamcleanse':cat,target,cost,cd='support','all_allies',3,3;e=[eff('cleanse',1),eff('heal',.065)]
    elif code=='groupheal':cat,target,cost,cd='support','all_allies',4,3;e=[eff('heal',.12)]
    elif code=='revive':cat,target,cost,cd='support','ally',5,4;e=[eff('revive',.20),eff('heal',.07)]
    elif code=='hot':cat,target,cost,cd='support','ally',2,1;e=[eff('heal',.12),st('regenerating',3,1)]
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
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='cellular_energy'),eff('cleanse',1)]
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
    # Abilities consume their primary class resource, and some high-cost techniques
    # also consume a bounded secondary supply. Basic actions remain available.
    if len(res)>1 and code=='reload':e.insert(1,eff('resource',3,resource=res[1]))
    rank,lev=([(1,1)]*4+[(1,6),(1,8),(1,12),(1,15),(2,20),(2,23),(2,28),(3,35),(3,42),(3,46),(4,55),(4,62),(4,68),(5,80),(5,90),(6,110)])[idx]
    if cat=='passive':target='self'
    descpairs=[effect_descriptions(x) for x in e]
    desc=tr(name+' — '+'; '.join(x[0] for x in descpairs),ger+' — '+'; '.join(x[1] for x in descpairs))
    # Every name is tied to a class skill ID and localization. Class-specific
    # resources are charged only for compatible classes.
    tr(name,ger)
    result={'id':'mc_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast abstract microscopic art emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
        'classes':[cl]}
    if cat!='passive':
        if cost:
            result['resource_costs']={main:cost}
            if len(res)>1 and cost>=4:
                result['resource_costs'][res[1]]=2 if cost>=4 else 1
        else:result['ap']=1
    result['ability_type']='reaction' if cat=='passive' and any(x['op'] in ('counter','survive','passive_reflect') for x in e) else 'passive' if cat=='passive' else 'ultimate' if idx>=18 else 'active'
    if idx>=18:
        assert cat!='passive';result['cooldown']=max(3,result['cooldown']);result['resource_costs']={main:max(4,cost),res[1]:1}
    elif cat!='passive' and all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in e):result['copyable']=True
    return result

# 24 carefully differentiated curricula of twenty abstract RPG moves each.
# Names are artistic, all effects remain damage/status/resource/game tokens.
# No modeled pathogen replication, transfer, biological optimization or real
# biological processes. Final two skills are costly bounded ultimates.
COURSES={
'membrane_guardian':"""Membrane Reinforcement|guard_ally;Prism Defense|fortify;Boundary Impulse|guard_hit;Energy Screen|energy_screen;Layered Resolve|opening;Integrity Reserve|reload;Structural Shelter|shield_heal;Protective Pulse|counter_buff;Shared Membrane|teamguard;Stable Frame|pass_conditional;Halo Screen|teamshield;Surface Composure|resist;Quiet Boundary|purge_focus;Defensive Restoration|repair;Stable Resolve|pass_resist;Linked Protection|linked_guard;Boundary Focus|pass_reserve;Integrity Screen|integrity_screen;Defensive Encapsulation|last_stand;Prismatic Haven|sanctuary""",
'cellular_juggernaut':"""Massive Impulse|guard_hit;Condensed Outline|fortify;Structural Pressure|area;Integrity Surge|focus;Dense Resolve|opening;Wide Pulse|area_control:pressured;Layered Reserve|reload;Heavy Momentum|hurt;Measured Impact|pierce;Steady Structure|pass_counter;Fragmented Echo|combo:fragmented;Sturdy Recovery|heal_shield;Integrity Screen|integrity_screen;Resilient Boundary|pass_survive;Protective Resonance|teamguard;Pressure Mark|mark:pressured;Unbroken Shape|pass_resist;Broad Structure|area_debuff:pressured;Cellular Bastion|last_stand;Titanic Ripple|area_ultimate""",
'energy_harvester':"""Nutrient Absorption|reload;Energy Transfer|gift:cellular_energy;Glowing Reserve|focus;Prismatic Recovery|heal;Sustainable Focus|pass_reserve;Shared Energy|channel:cellular_energy;Glow Ripple|mark:signal_mark;Linked Reservoir|team_ap;Radiant Guard|energy_screen;Reserve Awareness|pass_utility;Steady Glow|hot;Harmonic Screen|teamshield;Reservoir Echo|secondary;Stable Energy|pass_conditional;Common Recovery|teamregen;Bright Defense|guard_ally;Restorative Reserve|pass_heal;Resource Pulse|teamfocus;Radiant Recovery|heal_deep;Luminous Haven|sanctuary""",
'phagocyte':"""Pressure Contact|precision;Rounded Momentum|guard_hit;Disrupting Pulse|control:disrupted;Quiet Reserve|reload;Surface Awareness|pass_accuracy;Focused Echo|mark:signal_mark;Abstract Grasp|hard_control:pressured;Pressure Release|secondary;Coherent Defense|fortify;Rebounding Contact|counter_buff;Fragment Echo|combo:fragmented;Wide Ripple|area;Bounded Recovery|heal_cloak;Patient Resolve|pass_survive;Signal Break|power_disrupt:exposed;Reactive Outline|pass_counter;Shared Attention|teamfocus;Dispersal Mark|area_debuff:marked;Pressure Crescendo|burst;Encircling Ripple|area_ultimate""",
'replicator':"""Cellular Division|summon:glimmer_mote;Reserve Token|summon:reserve_mote;Integrity Token|summon:integrity_mote;Momentary Reserve|reload;Token Coordination|pass_team;Shared Signal|teamfocus;Token Guard|guard_ally;Glimmer Echo|mark:marked;Temporary Screen|energy_screen;Limited Reserve|pass_reserve;Integrity Gift|gift:structural_integrity;Token Rhythm|team_ap;Abstract Mote Pulse|secondary;Token Shield|shield_heal;Composed Focus|pass_conditional;Light Relay|channel:cellular_energy;Token Rest|clean_heal;Finite Companion|linked_guard;Glimmer Assembly|shield_summon:glimmer_mote;Bounded Reserve Assembly|shield_summon:reserve_mote""",
'symbiont':"""Symbiotic Link|linked_guard;Shared Reserve|gift:nutrients;Connected Recovery|hot;Paired Mote|summon:symbiotic_token;Shared Rhythm|pass_team;Luminous Link|channel:cellular_energy;Coordinated Screen|energy_screen;Quiet Relink|cleanse;Partner Guard|guard_ally;Shared Focus|teamfocus;Resource Echo|team_ap;Mutual Recovery|groupheal;Link Stability|pass_resist;Protective Connection|heal_shield;Coherent Signal|mark:signal_mark;Common Ward|teamward;Link Reserve|pass_conditional;Pair Momentum|teamfocus_haste;Symbiotic Shelter|sanctuary;Linked Mote|shield_summon:symbiotic_token""",
'spore_defender':"""Resting Shell|stillness;Protective Envelope|fortify;Quiet Reserve|reload;Condensed Outline|quills;Shell Awareness|opening;Rest Guard|guard_ally;Dormant State|burrow;Steady Recovery|heal_shield;Shell Reflex|counter_buff;Dormant Focus|pass_conditional;Layered Screen|integrity_screen;Inactive Composure|pass_resist;Return to Activity|purge_focus;Pressure Shield|teamshield;Stable Envelope|resist;Compact Resolve|pass_survive;Restorative Rest|pass_roundheal;Group Shelter|teamguard;Dormant Sanctuary|last_stand;Protected Haven|sanctuary""",
'phototroph':"""Photosynthetic Recovery|hot;Radiant Reserve|reload;Luminous Focus|focus;Prism Contact|precision;Light Reserve|pass_reserve;Shared Glow|channel:cellular_energy;Radiant Mark|mark:signal_mark;Environment Screen|energy_screen;Glowing Rhythm|team_ap;Bright Recovery|heal;Lightward|resist;Radiant Focus|pass_utility;Common Glow|teamregen;Bright Response|secondary_combo:marked;Quiet Prismatic Rest|purge_focus;Reserve Composure|pass_conditional;Light Echo|area_debuff:drained;Prism Relay|teamfocus_haste;Radiant Cascade|area_ultimate;Luminous Recovery|sanctuary""",
'chemotroph':"""Alternative Reserve|reload;Amber Impulse|secondary;Violet Pressure|mark:pressured;Abstract Exchange|gift:nutrients;Reserve Tolerance|pass_resist;Signal Contrast|dual;Resource Return|channel:nutrients;Drained Echo|control:drained;Steady Focus|purge_focus;Alternative Momentum|pass_type;Prism Disturbance|area_debuff:disrupted;Balanced Restoration|clean_heal;Resource Cycle|overclock;Measured Echo|combo:unstable;Conditional Reserve|pass_reserve;Shared Stability|linked_guard;Reserve Screen|energy_screen;Amber Relay|team_ap;Violet Crescendo|burst;Balanced Cascade|area_ultimate""",
'colony_architect':"""Colony Expansion|summon:colony_mosaic;Balance Fragment|summon:balance_fragment;Coordination Token|summon:coordination_token;Mosaic Reserve|reload;Collective Rhythm|pass_team;Layered Mosaic|teamshield;Shared Outline|guard_ally;Abstract Array|mark:marked;Common Integrity|gift:structural_integrity;Mosaic Support|teamfocus;Collective Return|teamcleanse;Prism Coordination|team_ap;Structured Echo|secondary;Array Screen|integrity_screen;Common Resolve|pass_conditional;Mosaic Defense|linked_guard;Layered Reserve|pass_reserve;Collective Pulse|area_debuff:disoriented;Mosaic Assembly|shield_summon:colony_mosaic;Balance Assembly|shield_summon:balance_fragment""",
'cellular_scout':"""Flagellar Burst|self_evasion;Signal Survey|mark:signal_mark;Prism Focus|focus;Quick Reserve|reload;Motion Awareness|pass_initiative;Shared Alert|teamfocus_haste;Cyan Trace|precision;Quiet Return|heal_cloak;Moving Signal|control:slowed;Focused Trace|purge_focus;Swift Ripple|random:marked;Shared Path|teamguard;Scout Reserve|gift:cellular_energy;Wide Survey|area_debuff:marked;Mobility Focus|pass_evasion;Quiet Coordination|team_ap;Protective Guide|guard_ally;Signal Awareness|pass_status;Swift Crescendo|area_combo:marked;Clear Passage|sanctuary""",
'membrane_breaker':"""Surface Pressure|pierce;Boundary Mark|mark:exposed;Measured Impulse|secondary;Pressure Reserve|reload;Structural Focus|pass_accuracy;Fragment Pulse|dot:fragmented;Rim Disturbance|control:pressured;Fragment Echo|combo:fragmented;Wide Impulse|area;Quiet Focus|purge_focus;Dispersed Boundary|area_debuff:exposed;Surface Response|dual;Rebounding Shape|guard_hit;Prismatic Crit|pass_crit_damage;Pressure Release|power_disrupt:exposed;Focus Reserve|pass_type;Marked Disturbance|secondary_combo:marked;Fragmented Field|area_dot:fragmented;Boundary Crescendo|burst;Structural Cascade|area_combo:fragmented""",
'signal_disruptor':"""Signal Interference|control:disrupted;Echo Mark|mark:signal_mark;Quiet Signal|purge_focus;Interference Reserve|reload;Signal Acuity|pass_status;Resource Drain|drain:cellular_energy;Echo Disturbance|random:disoriented;Broken Signal|power_disrupt:disrupted;Resonant Echo|secondary_combo:marked;Brief Pause|hard_control:silenced;Signal Field|area_debuff:disoriented;Stable Focus|pass_reserve;Resource Exchange|steal:nutrients;Disturbance Field|area_control:disrupted;Faint Trace|self_evasion;Quiet Guard|guard_ally;Signal Tolerance|pass_resist;Complex Ripple|combo:signal_mark;Signal Cascade|area_combo:signal_mark;Echo Crescendo|area_ultimate""",
'adaptive_survivor':"""Adaptive Response|adapt;Recovery Cycle|hot;Quiet Shelter|fortify;Adaptive Reserve|reload;Stable Adaptation|pass_resist;Boundary Shift|guard_hit;Restoration|repair;Resource Focus|purge_focus;Quiet Screen|energy_screen;Adaptive Focus|pass_conditional;Linked Shelter|linked_guard;Flexible Guard|guard_ally;Measured Response|secondary;Shared Adaptation|teamward;Resilient Shape|pass_survive;Common Recovery|teamregen;Resting Focus|pass_roundheal;Prism Encapsulation|integrity_screen;Lasting Adaptation|last_stand;Adaptive Haven|sanctuary""",
'osmotic_guardian':"""Osmotic Shock|control:slowed;Boundary Screen|energy_screen;Balanced Guard|guard_ally;Integrity Reserve|reload;Osmotic Tolerance|pass_resist;Pressure Outline|dot:osmotic_pressure;Purifying Signal|cleanse;Stable Boundary|fortify;Balanced Shield|shield_heal;Osmotic Focus|pass_conditional;Shared Screen|integrity_screen;Measured Response|secondary_combo:pressured;Common Ward|teamward;Pressure Release|self_evasion;Boundary Restoration|repair;Resilient Balance|pass_survive;Signal Exchange|gift:structural_integrity;Group Defense|teamguard;Osmotic Refuge|last_stand;Balanced Haven|sanctuary""",
'nutrient_specialist':"""Reserve Recovery|reload;Nutrient Transfer|gift:nutrients;Energy Relay|channel:cellular_energy;Resource Focus|focus;Efficient Reserve|pass_reserve;Integrity Relay|channel:structural_integrity;Shared Resources|team_ap;Restorative Reserve|hot;Nutrient Guard|guard_ally;Conditional Focus|pass_conditional;Resource Echo|secondary;Clear Recovery|clean_heal;Shared Screen|energy_screen;Reserve Ward|teamward;Resource Awareness|pass_utility;Group Recovery|teamregen;Balanced Sharing|gift:cellular_energy;Quiet Recovery|heal_shield;Reserve Sanctuary|sanctuary;Deep Replenishment|heal_deep""",
'structural_defender':"""Silica Shield|guard_ally;Structural Repair|repair;Geometric Guard|fortify;Integrity Reserve|reload;Layered Shell|opening;Prismatic Screen|integrity_screen;Steady Boundary|guard_hit;Stable Reflect|counter_buff;Integrity Focus|pass_conditional;Shell Defense|teamshield;Structure Restoration|heal_shield;Shared Structure|teamguard;Facet Tolerance|pass_resist;Pressure Mark|mark:pressured;Structural Echo|secondary;Common Ward|teamward;Dense Resolve|pass_survive;Protective Link|linked_guard;Silica Bastion|last_stand;Prismatic Shelter|sanctuary""",
'micro_predator':"""Prismatic Impulse|precision;Pressure Mark|mark:pressured;Focus Reserve|reload;Rebound Pulse|guard_hit;Abstract Drive|pass_type;Ripple Pursuit|double;Measured Pressure|pierce;Signal Echo|combo:signal_mark;Layered Pulse|dual;Quick Shift|self_evasion;Pressure Field|area;Rebound Focus|counter_buff;Quiet Resolve|pass_survive;Prism Ripple|random:pressured;Directed Disturbance|power_disrupt:exposed;Focused Contact|pass_crit;Resilient Impulse|hurt;Marked Pressure|secondary_combo:pressured;Microcosmic Crescendo|burst;Pressure Cascade|area_ultimate""",
'cellular_trickster':"""Microscopic Camouflage|self_evasion;False Signal|mark:disoriented;Quiet Shift|stillness;Prism Reserve|reload;Flexible Attention|pass_evasion;Signal Diversion|control:slowed;Quick Ripple|dual;Concealed Recovery|heal_cloak;Shifted Echo|random:marked;Adaptive Focus|purge_focus;Shared Diversion|teamfocus_haste;Echo Delay|power_disrupt:disrupted;Uncertain Mark|area_debuff:disoriented;Quiet Awareness|pass_initiative;Prism Return|guard_hit;Shifted Contact|combo:disoriented;Flexible Reserve|pass_utility;Common Guard|linked_guard;Abstract Mirage|area_combo:disoriented;Quiet Refuge|sanctuary""",
'regenerator':"""Structural Recovery|heal;Renewing Reserve|reload;Cellular Reorganization|clean_heal;Restoring Pulse|hot;Regenerative Reserve|pass_heal;Protective Return|heal_shield;Environmental Response|adapt;Resource Relay|channel:nutrients;Shared Recovery|groupheal;Stable Reserve|pass_reserve;Common Restoration|teamregen;Restoration Screen|energy_screen;Quiet Renewal|repair;Protective Link|linked_guard;Restorative Rhythm|pass_roundheal;Common Clearing|teamcleanse;Renewed Outline|resist;Deep Restoration|heal_deep;Return to Function|revive;Regenerative Haven|sanctuary""",
'biofilm_guardian':"""Biofilm Formation|teamguard;Layered Screen|integrity_screen;Shared Shelter|teamshield;Guard Fragment|summon:guard_fragment;Collective Defense|opening;Integrity Transfer|gift:structural_integrity;Linked Guard|linked_guard;Common Reserve|reload;Stable Link|pass_conditional;Mosaic Focus|teamfocus;Protective Return|heal_shield;Boundary Reflection|counter_buff;Shared Ward|teamward;Reserve Stability|pass_resist;Common Recovery|teamcleanse;Protected Momentum|guard_hit;Collective Recovery|teamregen;Stable Resolve|pass_survive;Guard Assembly|shield_summon:guard_fragment;Biofilm Sanctuary|sanctuary""",
'dormant_specialist':"""Quiet State|stillness;Closed Outline|fortify;Dormant Reserve|reload;Defensive Pause|burrow;Steady Dormancy|pass_conditional;Delayed Ripple|control:slowed;Rested Focus|purge_focus;Quiet Shield|heal_shield;Protected Rest|resist;Dormant Signal|mark:drained;Persistent Shape|pass_survive;Restoration Cycle|hot;Delay Field|area_debuff:slowed;Shielded Pause|energy_screen;Conserved Reserve|pass_reserve;Restoring Echo|secondary_combo:drained;Silent Response|counter_buff;Shared Rest|teamward;Dormant Resolve|last_stand;Quiet Sanctuary|sanctuary""",
'molecular_controller':"""Abstract Signal|mark:signal_mark;Wave Interference|control:disrupted;Signal Reserve|reload;Focused Pattern|focus;Abstract Acuity|pass_status;Pressure Ripple|secondary_dot:osmotic_pressure;Signal Drain|drain:cellular_energy;Coherent Pattern|combo:signal_mark;Diverging Waves|area_debuff:exposed;Pattern Exchange|steal:structural_integrity;Clear Signal|purge_focus;Prismatic Interference|power_disrupt:disrupted;Delay Pattern|hard_control:slowed;Stable Pattern|pass_utility;Complex Ripple|random:disoriented;Shared Pattern|teamfocus;Signal Tolerance|pass_resist;Pattern Field|area_control:disrupted;Abstract Resonance|area_combo:signal_mark;Prism Pattern Cascade|area_ultimate""",
'evolutionary_specialist':"""Evolution Focus|focus;Adaptive Outline|adapt;Development Reserve|reload;Resource Return|channel:structural_integrity;Development Potential|pass_reserve;Flexible Impulse|dual;Shared Adaptation|teamward;Stable Boundary|fortify;Resource Exchange|gift:nutrients;Evolutionary Guard|guard_ally;Adaptive Echo|secondary_combo:marked;Shared Development|teamfocus_haste;Reserve Composure|pass_conditional;Gentle Recovery|heal_shield;Reflective Change|counter_buff;Prism Adaptation|pass_utility;Survival Screen|integrity_screen;Group Adaptation|linked_guard;Evolutionary Crescendo|area_ultimate;Equilibrium Haven|sanctuary"""}
# Each named skill has its own effect description with translated actual
# mechanics; the German title is intentionally descriptive, not a medical term.
RECIPE_DE={'precision':'Präzisionsimpuls','guard_ally':'Gefährtenschutz','fortify':'Standfestigkeit','guard_hit':'Schutzimpuls','energy_screen':'Energieschirm','opening':'Startschutz','reload':'Reserveerneuerung','shield_heal':'Schutzerholung','counter_buff':'Reaktive Abwehr','teamguard':'Gruppenschutz','pass_conditional':'Bedingte Abwehr','teamshield':'Gruppenschild','resist':'Widerstand','purge_focus':'Fokusklärung','repair':'Strukturerholung','pass_resist':'Widerstandsinstinkt','linked_guard':'Verbundschutz','pass_reserve':'Bedingte Reserve','integrity_screen':'Integritätsschirm','last_stand':'Letzte Stellung','sanctuary':'Schutzzone','area':'Flächenimpuls','area_control':'Flächenkontrolle','focus':'Fokus','hurt':'Entschlossener Impuls','pierce':'Durchdringungsimpuls','pass_counter':'Reaktionsinstinkt','combo':'Kombinationsimpuls','heal_shield':'Erholungsschutz','pass_survive':'Beständigkeit','mark':'Markierung','area_debuff':'Flächendebuff','gift':'Reservetransfer','heal':'Erholung','channel':'Ressourcenrelay','team_ap':'Teamreserve','pass_utility':'Aufmerksamkeit','hot':'Erholungsimpuls','teamregen':'Gruppenerholung','secondary':'Sekundärimpuls','pass_heal':'Erholungsinstinkt','teamfocus':'Teamfokus','heal_deep':'Tiefe Erholung','control':'Kontrolle','pass_accuracy':'Präzisionsinstinkt','hard_control':'Starke Kontrolle','power_disrupt':'Signalstörung','burst':'Intensiver Impuls','area_ultimate':'Großer Flächenimpuls','summon':'Temporäre Spielmarke','pass_team':'Koordinationsinstinkt','shield_summon':'Geschützte Spielmarke','clean_heal':'Klärende Erholung','cleanse':'Klärung','groupheal':'Gruppenerholung','stillness':'Ruhige Phase','quills':'Hüllenschutz','burrow':'Geschlossene Ruhe','pass_roundheal':'Beständige Erholung','self_evasion':'Ausweichen','secondary_combo':'Sekundärkombination','teamfocus_haste':'Koordinierter Schwung','dual':'Doppelimpuls','overclock':'Ladungsphase','pass_type':'Impulsinstinkt','pass_initiative':'Reaktionsbereitschaft','random':'Variabler Impuls','pass_evasion':'Ausweichinstinkt','pass_status':'Statusinstinkt','dot':'Anhaltender Impuls','pass_crit_damage':'Präzisionspotenzial','area_dot':'Anhaltende Fläche','area_combo':'Flächenkombination','drain':'Ressourcenentzug','steal':'Reservenumleitung','pass_crit':'Kritischer Fokus','double':'Mehrfachimpuls','revive':'Rückkehr zur Aktivität','adapt':'Anpassung','secondary_dot':'Anhaltender Sekundärimpuls','field_seal':'Schutzkreis','execute':'Abschlussimpuls','dot_combo':'Anhaltende Kombination'}
EXACT_DE={'Membrane Reinforcement':'Membranverstärkung','Energy Transfer':'Energietransfer','Cellular Division':'Temporäre Spielmarke','Osmotic Shock':'Osmotischer Spielimpuls','Photosynthetic Recovery':'Lichterholung','Defensive Encapsulation':'Defensive Verkapselung','Biofilm Formation':'Verbundschutzbildung','Flagellar Burst':'Bandbewegungsimpuls','Symbiotic Link':'Symbiotische Verbindung','Dormant State':'Ruhezustand','Nutrient Absorption':'Ressourcenaufnahme','Silica Shield':'Silicium-Schild','Cellular Reorganization':'Zellreorganisation','Colony Expansion':'Koloniemarke','Adaptive Response':'Adaptive Reaktion','Signal Interference':'Signalstörung','Microscopic Camouflage':'Mikroskopische Tarnung','Structural Repair':'Strukturerholung'}
for ci,c in enumerate(CLASS):
 cl,n,g,_,_,_,typ,typ2,res,*_=c
 course=[x.split('|') for x in COURSES[cl].split(';')]
 assert len(course)==20,(cl,len(course))
 acts=[]
 for idx,(name,code) in enumerate(course):
  base=code.split(':')[0];arg=code.split(':')[-1] if ':' in code else None
  ger=EXACT_DE.get(name,RECIPE_DE.get(base,'Spezialisierte Fähigkeit')+' · '+g)
  if arg in summon_de:ger=RECIPE_DE.get(base,'Spezialisierte Fähigkeit')+' · '+summon_de[arg]
  if arg in rs_de:ger=RECIPE_DE.get(base,'Spezialisierte Fähigkeit')+' · '+rs_de[arg]
  if arg in st_de:ger=RECIPE_DE.get(base,'Spezialisierte Fähigkeit')+' · '+st_de[arg]
  # Descriptive distinct localized suffix for otherwise identical role wording.
  if ger in [de.get(a['name']) for a in acts]:ger+=' '+str(idx+1)
  a=skill(cl,typ,typ2,res.split(),idx,name,ger,code,ci)
  a['icon_prompt']=name+', one centered abstract fictional microcosmic light glyph for a game effect; non-medical and non-technical, neutral gray, no text or biological diagram.'
  if name=='Photosynthetic Recovery':a['habitats']=['sunlit_pond','freshwater_droplet','floating_biofilm']
  # Restrict the optional habitat-conditioned healing to forms that actually
  # support it; all phototrophs retain other usable non-conditional skills.
  if name=='Ribbon Burst':a['name']=tr('Flagellar Burst','Bandbewegungsimpuls')
  ability_defs.append(a);acts.append(a)
 class_abilities[cl]=acts
# Species-group bonuses and universally available fictional abstract actions.
def ab(id,n,g,e,category='passive',target='self',**req):
 passive=category=='passive';pairs=[effect_descriptions(v) for v in e]
 return dict(id=id,name=tr(n,g),description=tr(n+' — '+'; '.join(x[0] for x in pairs),g+' — '+'; '.join(x[1] for x in pairs)),category=category,ability_type='passive' if passive else 'active',target=target,rank=1,level=1,ap=0 if passive else 2,cooldown=0 if passive else 2,max_level=5,accuracy=1 if passive else .94,critical=not passive,effects=e,tags=['microform','abstract'],weight=.8,icon=category,animation='structural',icon_prompt=n+', one centered abstract microcosmic game symbol, neutral gray; no scientific diagram, human or pathogen likeness.',**req)
for i,(gid,n,g,co,vis,stat,strong,weak,*_) in enumerate(GROUPS):
 e=[pmod(stat,.026),eff('passive_type',.035,type=strong),pmod('status_resistance' if i%2 else 'resistance',.012)]
 ability_defs.append(ab('mc_group_'+gid,n+' Form Potential',g+'-Formpotenzial',e,species=[gid]))
for id,n,g,e,cat,target in [
 ('rest','Rest','Ruhe',[eff('heal',.085),st('regenerating',2,1)],'support','self'),
 ('focus','Focus','Fokus',[st('focused',2,1),st('charged',1,1)],'buff','self'),
 ('screen','Reserve Screen','Reserveschirm',[eff('shield',.10),st('energy_screen',2,1)],'buff','self'),
 ('integrity','Integrity Reserve','Integritätsreserve',[eff('resource',2,resource='structural_integrity'),eff('heal',.05)],'support','self'),
 ('relay','Shared Reserve','Gemeinsame Reserve',[eff('transfer_resource',2,resource='cellular_energy',direction='give'),st('linked',1,1)],'support','ally'),
 ('balance','Balanced Form','Ausgewogene Form',[pmod('initiative',.026),pmod('status_resistance',.021)],'passive','self'),
 ('conditional','Conditional Focus','Bedingter Fokus',[eff('passive_mod',.055,stat='accuracy',resource_condition={'resource':'cellular_energy','min':4}),pmod('initiative',.016)],'passive','self'),
 ('signal','Shared Signal','Gemeinsames Signal',[st('rallying_cry',2,1),eff('ap',1)],'buff','all_allies')]:
 ability_defs.append(ab('mc_common_'+id,n,g,e,cat,target))
# Remove identical mechanical signatures by adding a class-thematic secondary
# effect, not merely a different numeric power. Preserve conditional bounds.
sig_buffs=['focused','charged','linked','fortified','warded','guarded','prism_ready','shielded','condensed','lucky_momentum','regenerating','counterattack','dormant','adapted','haste','envelope_ready','rallying_cry','last_stand','inspired','blessed','balanced_rest','nutrient_focus','linked_guard','restoring']
def sig(a):return json.dumps([a['target'],a['effects']],sort_keys=True)
def shape(a):
 def norm(e):return {k:v for k,v in e.items() if not isinstance(v,(int,float)) and k not in ('status_bonus',) } | ({'status_bonus':e['status_bonus']['status']} if 'status_bonus' in e else {})
 return json.dumps([a['target'],[norm(e) for e in a['effects']]],sort_keys=True)
seen=set();qual=set()
for a in ability_defs:
 s=sig(a);q=shape(a)
 if s in seen or q in qual:
  cl=(a.get('classes') or [None])[0];ci=CIDS.index(cl) if cl else 0;typ,typ2,res=CLASS[ci][6:9]
  if a['category']=='passive':
   choices=[eff('passive_type',.025,type=d) for d in [typ2,typ,*dmg]]+[pmod(stat,.019) for stat in ['evasion','accuracy','status_accuracy','status_resistance','resistance','initiative','defense','attack','crit']]+[eff('opening_shield',.026),eff('passive_mod',.025,stat='accuracy',resource_condition={'resource':res.split()[0],'min':3})]
  elif a['target'] in ['self','ally','all_allies','random_allies']:
   choices=[st(sig_buffs[(ci+j)%24],2,1) for j in range(24)]+[eff('resource',1,resource=res.split()[0]),eff('shield',.035),eff('cleanse',1)]
  else:choices=[st(k,1,.48) for k in [STATUS_BY_TYPE[typ2],'exposed','pressured','marked','disoriented','slowed','drained','signal_mark','disrupted','rooted']]+[eff('resource',1,resource=res.split()[0],to='self')]
  for ch in choices:
   if any(x.get('op')==ch.get('op') and x.get('status')==ch.get('status') and x.get('stat')==ch.get('stat') and x.get('type')==ch.get('type') for x in a['effects']):continue
   p={**a,'effects':a['effects']+[ch]}
   if sig(p) not in seen and shape(p) not in qual:a['effects']=p['effects'];break
  if not all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in a['effects']):a.pop('copyable',None)
  pairs=[effect_descriptions(e) for e in a['effects']];en=a['name'];ger=de[en]
  a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
 assert sig(a) not in seen,a['id']
 seen.add(sig(a));qual.add(shape(a))
assert len(ability_defs)==504 and len(qual)>=450,(len(ability_defs),len(qual))
out('content/abilities.json',ability_defs)
print('Unique ability signatures',len(seen),'qualitative structures',len(qual))
combos=[]
for i,(name,ger,status,typ,bonus,extra) in enumerate([
('Signal Harmony','Signalharmonie','signal_mark','signal',.12,'disoriented'),
('Pressure Echo','Druckecho','pressured','impact',.11,'slowed'),
('Facet Resonance','Facettenresonanz','fragmented','structural',.13,'exposed'),
('Reserve Pulse','Reserveimpuls','drained','radiant',.1,'marked'),
('Disruption Echo','Störungsecho','disrupted','disruption',.12,'slowed'),
('Prism Pressure','Prismendruck','osmotic_pressure','pressure',.11,'pressured'),
('Marked Harmony','Markierte Harmonie','marked','signal',.10,'signal_echo')]):
 combos.append(dict(id='mc_combo_'+str(i),name=tr(name,ger),required_statuses=[status],damage_types=[typ],require_partner=True,bonus_damage=bonus,effects=[{'op':'status','status':extra,'duration':1,'chance':.64}],consume_statuses=[status],cooldown=2,max_per_turn=1))
out('content/combat_rules.json',{'basic_type':'impact','basic_name':tr('Basic Impulse','Basisimpuls'),'disarm_types':[],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2})
# Individual fictional mutations are game traits only; each modifies abstract
# counters or RPG statistics. No actual genetic sequences or procedures.
TRAITS=[
('enhanced_mobility','Enhanced Mobility','Verbesserte Mobilität','positive',{'initiative':.035,'evasion':.012}),
('reinforced_membrane','Reinforced Membrane','Verstärkte Membran','positive',{'defense':.034,'resistance:pressure':.04}),
('energy_efficiency','Improved Energy Efficiency','Verbesserte Energieeffizienz','positive',{'resource_regen':.06}),
('structural_flexibility','Structural Flexibility','Strukturelle Flexibilität','positive',{'evasion':.024,'status_resistance':.018}),
('rapid_recovery','Rapid Recovery','Schnelle Erholung','positive',{'hp':.03,'team_support':.015}),
('environmental_adaptation','Environmental Adaptation','Umweltanpassung','positive',{'resistance:thermal':.045,'resistance:osmotic':.045}),
('extended_sensory_range','Extended Sensory Range','Erweiterte Wahrnehmung','positive',{'accuracy':.02,'status_accuracy':.025}),
('resource_capacity','Increased Resource Capacity','Erhöhte Ressourcenreserve','positive',{'resource_regen':.04,'xp':.025}),
('defensive_encapsulation','Defensive Encapsulation','Defensive Verkapselung','positive',{'defense':.035,'status_resistance':.016}),
('symbiotic_affinity','Symbiotic Affinity','Symbiotische Affinität','positive',{'team_support':.032,'xp':.018}),
('dynamic_outline','Dynamic Outline','Dynamische Kontur','mixed',{'initiative':.038,'defense':-.018}),
('unstable_surface','Unstable Surface','Instabile Oberfläche','mixed',{'status_accuracy':.027,'resistance:abrasion':-.04}),
('reserve_fluctuation','Reserve Fluctuation','Reserveschwankung','mixed',{'attack':.03,'resource_regen':-.04}),
('reflective_surface','Reflective Surface','Reflektierende Oberfläche','positive',{'resistance:radiant':.06,'evasion':.014}),
('quiet_profile','Quiet Profile','Ruhiges Profil','mixed',{'status_resistance':.025,'initiative':-.015}),
('fragile_outline','Fragile Outline','Fragile Kontur','negative',{'defense':-.025,'resistance:impact':-.035}),
('distracted_signal','Distracted Signal','Abgelenktes Signal','negative',{'accuracy':-.022,'status_accuracy':-.018}),
('irregular_reserve','Irregular Reserve','Unregelmäßige Reserve','negative',{'resource_regen':-.045,'defense':-.012}),
('linked_profile','Linked Profile','Verbundprofil','positive',{'team_support':.025,'expedition_reward':.025}),
('prismatic_focus','Prismatic Focus','Prismenfokus','positive',{'attribute:perception':.022,'crit':.018})]
traits=[]
for id,n,g,kind,e in TRAITS:
 ds=tr(n+' — fictional individual RPG mutation/trait, assigned independently of biological group and rarity; no real biological procedure.',g+' – fiktionales individuelles RPG-Merkmal unabhängig von Gruppe und Seltenheit; kein biologisches Verfahren.')
 traits.append(dict(id='mc_'+id,name=tr(n,g),name_de=g,description=ds,description_de=de[ds],kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=e))
out('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
def talent_effect(stat,amount,mode=None,label=None):
 if mode is None:mode='relative' if stat in ['hp','attack','defense','initiative','healing_power','shield_power'] else 'add'
 if label is None:label=tr(translabel(stat),stats_de.get(stat,translabel(stat)))
 return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[]
PATHS=[('Boundary Defense','Membranabwehr','defense'),('Structural Stability','Strukturstabilität','hp'),('Reserve Efficiency','Reserveeffizienz','initiative'),('Pressure Focus','Druckfokus','attack'),('Temporary Token Focus','Temporäre Marken','status_accuracy'),('Symbiotic Development','Symbiotische Entwicklung','healing_power'),('Defensive Rest','Defensive Ruhe','defense'),('Radiant Harmony','Lichtharmonie','healing_power'),('Alternative Reserve','Alternativreserve','status_accuracy'),('Colony Development','Kolonieentwicklung','shield_power'),('Mobility','Mobilität','initiative'),('Boundary Pressure','Konturdruck','attack'),('Signal Control','Signalkontrolle','status_accuracy'),('Adaptive Survival','Adaptives Überleben','hp'),('Osmotic Stability','Osmotische Stabilität','defense'),('Reserve Coordination','Reservekoordination','healing_power'),('Structural Evolution','Strukturentwicklung','shield_power'),('Impulse Focus','Impulsfokus','attack'),('Flexible Signal','Flexibles Signal','evasion'),('Regeneration','Regeneration','healing_power'),('Linked Defense','Verbundschutz','shield_power'),('Quiet Stability','Ruhige Stabilität','status_resistance'),('Pattern Control','Musterkontrolle','status_accuracy'),('Adaptive Evolution','Adaptive Entwicklung','initiative')]
for ci,c in enumerate(CLASS):
 id,n,g,role,other,attrs,typ,typ2,res,*_=c;tid='mc_tree_'+id;title=tr(n+' Development',g+'-Entwicklung')
 root=dict(id=tid+'_basis',name=tr(n+' Foundation',g+'-Grundlage'),description=tr('Abstract foundation for four independent game developments.','Abstrakte Grundlage für vier unabhängige Spielentwicklungen.'),position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt='Centered abstract luminous fictional microform glyph, gray')
 nodes=[root]
 for j,(label,ger,stat) in enumerate([PATHS[ci],('Cellular Defense','Zellabwehr','defense'),('Environmental Specialization','Umweltspezialisierung','status_resistance'),('Resource Efficiency','Ressourceneffizienz','initiative')]):
  x=110+j*245;pid=tid+'_p'+str(j);nm=tr(n+' '+label,g+' '+ger)
  nodes.append(dict(id=pid,name=nm,description=tr('Develop '+label.lower()+' through bounded RPG bonuses only.','Entwickle '+ger+' nur über begrenzte RPG-Boni.'),position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root['id'],'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=nm+', centered abstract illuminated game glyph on gray'))
  extras=([talent_effect('damage_bonus:'+typ,.055)] if j==0 else [talent_effect('opening_shield',.045)] if j==1 else [talent_effect('damage_resistance:'+typ2,.04)] if j==2 else [talent_effect('resource_regen:'+res.split()[0],1),talent_effect('resource_max:'+res.split()[1],1)])
  nodes.append(dict(id=pid+'_mastery',name=tr(nm+' Mastery',g+' '+ger+'-Meisterschaft'),description=tr('An exclusive abstract game development.','Eine exklusive abstrakte Spielentwicklung.'),position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),*extras],exclusive_group=tid+'_exclusive',icon_prompt='Centered original luminous geometric game glyph'))
 TREES.append(dict(id=tid,name=title,description=tr(title+': choose one of four masteries.',g+'-Entwicklung: wähle eine von vier Meisterschaften.'),classes=[id],groups=[],cap=14,nodes=nodes,icon_prompt=title+', centered abstract game emblem',background_prompt='Dark petrol microscopic-art field, subtle turquoise luminous lines and no labels'))
for i,(id,n,g,co,vis,stat,strong,weak,*_) in enumerate(GROUPS):
 tid='mc_heritage_'+id;title=tr(n+' Form Development',g+'-Formentwicklung')
 root=dict(id=tid+'_origin',name=tr(n+' Stability',g+'-Stabilität'),description=tr('Bounded group-appropriate game development.','Begrenzte gruppengerechte Spielentwicklung.'),position={'x':320,'y':45},cap=2,cost=1,rank=1,level=1,requires=[],effects=[talent_effect('damage_resistance:'+strong,.028)],icon_prompt='Centered fictional form emblem')
 nodes=[root]
 for j,(label,ger,effs) in enumerate([('Resilience','Widerstand',[talent_effect('status_resistance',.017)]),('Focus','Fokus',[talent_effect('accuracy',.014)])]):
  nodes.append(dict(id=tid+'_'+slug(label),name=tr(n+' '+label,g+' '+ger),description=tr('A bounded abstract improvement.','Eine begrenzte abstrakte Verbesserung.'),position={'x':200+j*240,'y':230},cap=3,cost=1,rank=1,level=8,requires=[{'id':root['id'],'ranks':1}],effects=effs))
 TREES.append(dict(id=tid,name=title,description=tr(title+' conveys abstract group development.',g+' beschreibt abstrakte Gruppenentwicklung.'),classes=[],groups=[id],cap=7,nodes=nodes,icon_prompt='Original microform-inspired abstract shape',background_prompt='Faint dark microscopic-style ornamental texture, petrol tones, no text'))
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES})
def synergy(id,n,g,desc,dg,stat,power,groups=None,**kw):
 return dict(id=id,name=tr(n,g),description=tr(desc,dg),groups=groups or [],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[{'type':'stat','stat':stat,'power':power}],**kw)
pair_data=[('membrane_guardian','energy_harvester','Shared Energy','Geteilte Energie','defense'),('symbiont','phototroph','Radiant Link','Lichtverbund','healing'),('replicator','colony_architect','Temporary Token Accord','Spielmarkenbund','status_accuracy'),('spore_defender','dormant_specialist','Quiet Stability','Ruhige Stabilität','resistance'),('chemotroph','nutrient_specialist','Reserve Harmony','Reserveharmonie','initiative'),('cellular_scout','cellular_trickster','Swift Signal','Flinkes Signal','evasion'),('membrane_breaker','signal_disruptor','Coordinated Pressure','Koordinierter Druck','accuracy'),('osmotic_guardian','structural_defender','Layered Shelter','Mehrlagiger Schutz','defense'),('micro_predator','phagocyte','Impulse Pair','Impulspaar','attack'),('regenerator','adaptive_survivor','Recovery Pair','Erholungspaar','healing'),('biofilm_guardian','cellular_juggernaut','Mosaic Defense','Mosaikabwehr','status_resistance'),('molecular_controller','evolutionary_specialist','Pattern Accord','Musterbund','status_accuracy')]
for i,(x,y,n,g,stat) in enumerate(pair_data):synergies.append(synergy('mc_pair_'+str(i),n,g,'Two complementary abstract specializations share a bounded advantage.','Zwei ergänzende abstrakte Spezialisierungen teilen einen begrenzten Vorteil.',stat,.023,[[x],[y]]))
for id,n,g,cond,stat in [
 ('habitat','Shared Habitat','Gemeinsamer Lebensraum',{'habitat':{'same':2}},'status_resistance'),
 ('size','Complementary Forms','Ergänzende Formen',{'size':{'distinct':3}},'defense'),
 ('glide','Gliding Accord','Gleitbund',{'movement':{'members':{'glide':2}}},'initiative'),
 ('collective','Collective Accord','Verbundbund',{'movement':{'members':{'collective_motion':2}}},'resistance'),
 ('mixed_move','Many Motions','Viele Bewegungen',{'movement':{'distinct':3}},'initiative'),
 ('linked','Linked Companions','Verbundgefährten',{'trait':{'members':{'mc_linked_profile':2}}},'accuracy')]:
 synergies.append(synergy('mc_'+id,n,g,'Different fictional game forms coordinate.','Fiktionale Spielformen koordinieren sich.',stat,.018,anatomy_conditions=cond))
s=synergy('mc_diverse','Diverse Equilibrium','Vielfältiges Gleichgewicht','Three biological game groups cooperate.','Drei biologische Spielgruppen kooperieren.','initiative',.018);s['distinct_factions']=3;synergies.append(s)
out('content/synergies.json',synergies)
wm=ROOT/'scripts/micro_world_data'
def maybe(f):return json.loads((wm/f).read_text()) if (wm/f).is_file() else {}
worldtheme=maybe('theme.json');theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#07101c',text='#e4f4f3',accent='#65e3cf',secondary='#ad91e0',panel='#102b37',border='#315d65',sidebar='#0b1c29',header='#0e2732',buttonStart='#69e2d0',buttonEnd='#598bca',buttonText='#081c26',muted='#a9cbce',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',rarityColors=['#bacbd1','#80dbad','#68bde7','#ba95e7','#f1cb75','#e89ce7'],
vfxPalette={k:[motion,color] for k,motion,color in [('impact','wave','#b9eff0'),('pressure','vortex','#98d2e0'),('signal','rays','#bca4f2'),('abrasion','sparks','#c0d2df'),('structural','guard','#9ac6d5'),('osmotic','wave','#8ed8cc'),('thermal','flame','#e5b16b'),('radiant','rays','#b5e683'),('disruption','electric','#bd9be0'),('healing','heal','#8ae1af'),('barrier','guard','#69d9d3'),('summon','portal','#b99cf7')]})
theme.update(worldtheme)
terms=[('WORLD','MICROCOSMOS','MICROCOSMOS'),('PERSONAL NETWORK // OFFLINE','MICROFORM NETWORK // OFFLINE','MIKROFORMNETZ // OFFLINE'),('Headquarters','Microhabitat','Mikrohabitat'),('YOUR HEADQUARTERS /','YOUR MICROHABITAT /','DEIN MIKROHABITAT /'),('Your city. Your people. Your destiny.','An invisible world. Infinite variety.','Eine unsichtbare Welt. Unendliche Vielfalt.'),('Recruit','Discovery','Entdeckung'),('Recruitment','Specimen Discovery','Formenentdeckung'),('Recruits','Specimens','Formen'),('Roster','Specimen Collection','Formensammlung'),('Your recruits','Your specimens','Deine Formen'),('Select recruits','Select specimens','Formen wählen'),('Campaign','Microcosmic Exploration','Mikrokosmische Erkundung'),('Factions','Biological Groups','Biologische Gruppen'),('Faction','Biological Group','Biologische Gruppe'),('Faction reputation','Group Familiarity','Gruppenvertrautheit'),('Faction bonus','Group Cohesion','Gruppenzusammenhalt'),('Faction shop','Group Rewards','Gruppenbelohnungen'),('Faction credits','Group Marks','Gruppenmarken'),('Faction contracts','Group Challenges','Gruppenherausforderungen'),('Faction emblems','Biological Group Emblems','Gruppensymbole'),('All factions','All biological groups','Alle biologischen Gruppen'),('Compatible factions','Compatible biological groups','Kompatible biologische Gruppen'),('Inventory','Cellular Adaptations','Zelluläre Anpassungen'),('Equipment','Cellular Adaptations','Zelluläre Anpassungen'),('Training','Evolution Training','Entwicklungstraining'),('Training arena','Development Practice','Entwicklungsübung'),('Expeditions','Habitat Exploration','Habitaterkundung'),('Tower','Evolutionary Ascent','Evolutionärer Aufstieg'),('Endgame Tower','Evolutionary Ascent','Evolutionärer Aufstieg'),('Workshop','Adaptation Chamber','Anpassungskammer'),('Crafting','Abstract Adaptation','Abstrakte Anpassung'),('Mastery','Cellular Mastery','Zellmeisterschaft'),('Talent trees','Development Trees','Entwicklungsbäume'),('Talents','Development','Entwicklung'),('PERSONNEL DOSSIER','FICTIONAL FORM PROFILE','FIKTIONALES FORMPROFIL'),('Collection','Collection Gallery','Sammlungsgalerie'),('Supernatural traits','Visual Morphology','Visuelle Morphologie'),('Manifestation','Presentation','Darstellung'),('Black Market','Resource Exchange','Ressourcenbörse'),('Quartermaster','Reserve Cache','Reservelager'),('Dungeons','Microhabitats','Mikrohabitate'),('Raids','Equilibrium Encounters','Gleichgewichtsbegegnungen'),('Contracts','Microcosmic Challenges','Mikrokosmische Herausforderungen'),('Achievements','Milestones','Meilensteine'),('Tokens','Discovery Marks','Entdeckungsmarken'),('Species','Biological Group','Biologische Gruppe'),('Subspecies','Fictional Form','Fiktionale Form'),('Defeated','Inactive','Inaktiv'),('Gender','Designation','Bezeichnung'),('Age','Development Phase','Entwicklungsphase')]
terminology={'en':{k:v for k,v,_ in terms},'de':{k:g for k,_,g in terms}}
for _,en,g in terms:tr(en,g)
out('config/theme.json',{'theme':theme,'terminology':terminology})
generation=OUT/'content/generation.json'
if generation.exists():
 gen=json.loads(generation.read_text());shared=gen.setdefault('shared_assets',{})
 for sc in worldtheme.get('scenes',{}):
  if (OUT/'assets'/f'{sc}.svg').exists():shared['generic:'+sc]=f'{sc}.svg'
 for gid,*_ in GROUPS:
  for fn in (f'faction_{gid}.svg',f'group_{gid}.svg',f'biological_{gid}.svg'):
   if (OUT/'assets'/fn).exists():shared['faction:'+gid]=fn;break
 out('content/generation.json',gen)
de.update(maybe('de.json'))
for en,g in [('Microscopic Compendium','Mikroskopisches Kompendium'),('Form','Form'),('Fictional form (not a taxon)','Fiktionale Form (kein Taxon)'),('Unexplored','Unerkundet'),('Familiar','Vertraut'),('Connected','Verbunden'),('Stable','Stabil'),('Resonant','Resonant'),('Established','Etabliert')]:tr(en,g)
out('locales/de.json',de);out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json');manifest.update(id='microcosmos',name='Microcosmos',version='1.0.0',engine_versions=['1.9.x'],description='Explore a wholly fictional, microscopic-inspired RPG world of abstract resources, morphology and equilibrium.',long_description='256 invented game forms across 16 biological-inspired groups, 24 classes, 504 abstract game skills, modular resource counters, temporary game tokens, evolution, colonies and symbiosis. No real pathogens or medical simulation.',genre='Microscopic-inspired / Fictional Evolutionary RPG')
manifest['content'].update(development='content/development.json',summons='content/summons.json')
manifest['mechanics']=list(dict.fromkeys(manifest['mechanics']+['evolution','symbiosis','colonies','battle_resources','summoning']))
out('manifest.json',manifest)
print(f'Microcosmos: {len(profiles)} groups, {sum(len(p["subtypes"]) for p in profiles.values())} variants, {len(classes)} classes, {len(ability_defs)} skills, {len(status_defs)} statuses, {len(TREES)} talent trees, {len(de)} German entries')
# Reproduce the five-language display dictionaries without altering mechanics.
import runpy
runpy.run_path(str(ROOT/'scripts/localize_microcosmos.py'))
