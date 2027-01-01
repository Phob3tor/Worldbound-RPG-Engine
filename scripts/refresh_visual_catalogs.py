"""Visual-only Creative Freedom refresh; keeps all module identifiers and combat rules.
Fictional microscopic morphology is descriptive, not experimental or procedural.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def module(mid,key):
    p=ROOT/'modules'/mid
    return p/read(p/'manifest.json')['content'][key]
CONTEXTS={
'underworld-dynasty':"The setting is a contemporary fictional metropolis, with believable modern apartments, neighbourhood streets, offices and workshops. Personal style reflects an individual's occupation and circumstances.",
'modern-horror':"The scene belongs to contemporary Vesperbridge, an original atmospheric city with inhabited neighbourhoods, neglected Gothic buildings and supernatural thresholds. Ordinary surroundings make supernatural anatomy especially legible.",
'arena-of-empires':"The setting is an imagined classical Mediterranean arena world, with locally varied linen, wool, leather, bronze, stone, tile and outdoor courtyards typical of antiquity.",
'arcane-realms':"The scene belongs to Eldervale, an original medieval-inspired high-fantasy realm of ancient woodland, mountain halls, river settlements, guild workshops and magical landscapes.",
'legends-of-olympus':"The setting is the mythic ancient Greek Aegean, with Greek drapery, bronze ornament, painted ceramics, limestone and marble sanctuaries, rocky coasts and olive groves.",
'galactic-dominion':"The scene belongs to an original far-future interstellar civilisation, with inhabited ships, research spaces, alien environments and engineered materials adapted to each body's needs.",
'tides-of-fortune':"The setting is an imagined historical Golden Age of Sailing, with natural fibre canvas, linen, wool, timber, salt-weathered metal and maritime settlements typical of the era.",
'ascendant':"The scene belongs to an original modern superhero world of distinctive fictional neighbourhoods, research campuses and public spaces; costumes show individualized design suited to the character's role.",
'ashes-of-humanity':"The setting is a fictional post-collapse world, where ordinary homes, cultivated refuges, reused fabrics, repaired clothing, workspaces and recovering landscapes coexist with ruin.",
'wild-dominion':"The subject inhabits a naturally suitable wildlife habitat at an appropriate physical scale, where recognizable species anatomy, typical markings and natural posture remain distinct.",
'microcosmos':"The scene is an imaginary microscopic observation in fluid, with cells at an intelligible optical scale, gently refracted light and a subdued field of view.",
'dead-mans-frontier':"The setting is the original Hollow Territories, a fictional late-nineteenth-century supernatural Western with timber towns, ranches, desert rock, prairie and regional period textiles and leatherwork.",
'the-dreaming':"The scene is a fictional dream world where memories and emotion change impossible spaces and scale; surroundings follow dream logic while the exact manifestation remains recognizable.",
'midnight-society':"The setting is an original international thriller in the late 1960s and 1970s, with individual period hairstyles, understated tailoring, analogue office objects and era-appropriate urban or domestic interiors. No modern smartphones, contemporary sportswear, futuristic implants, branded logos, readable text, borders, real actors or iconic spy-franchise likenesses.",
'celestial-bureaucracy':"The scene is an original satirical afterlife administration, with orderly desks, filing halls, brass fixtures, unexpected cosmic architecture and spaces adapted to diverse nonhuman employees. Use invented bureaucracy emblems and blank forms; no recognizable franchise figure, real religious iconographic imitation, text, readable forms or border.",
'the-grand-debate':"The setting is classical Greek antiquity, with varied simple draped clothing, natural adult appearance, wax tablets, painted pottery, shaded colonnades and study courtyards. The scene includes only peaceful scholarly and historically appropriate objects, without modern objects or weapons.",
'embers_of_resistance':"The setting is fictional Europe during 1939–1945, with regional period civilian clothing, modest interiors, stone or brick streets, repair-worn fabric and commonplace objects of that era. The staged scene is original fiction, not an actual historical document; civilian surroundings use invented signs without extremist insignia.",
'great_expedition':"The setting is an original archaeological adventure in the 1920s and 1930s, with natural linen, canvas, worn leather, museum displays, period rail buildings and daylit landscapes. Respect all real cultures; living people are never monster species by ancestry. No recognizable franchise figure, real sacred artifact or culture imitation, readable writing, modern objects, injury or border.",
'last_broadcast':"The setting is an original 1980s television production, with period studio environments, hand-built sets and programme-specific physical media, including animation, puppet theatre and analogue images.",
'carnival_of_shadows':"The setting is an original European carnival around 1900, with gaslit theatre, painted canvas, velvet, wood, porcelain, traditional stage craftsmanship and caravans.",
'neon_divide':"The scene belongs to an original future megacity, with distinct everyday homes, daylit gardens, workshops, markets and signal halls. Removable wardrobe and visible body construction remain distinct."
}
for mid,context in CONTEXTS.items():
    p=module(mid,'generation');g=read(p);g['character_context']=context;write(p,g)
# Existing visual data already has meaningful species/form distinctions. Clarify
# the most important optical evidence and avoid generic trait pools obscuring it.
p=module('modern-horror','species');s=read(p)
def add_omit(v,*keys):v['omit_traits']=list(dict.fromkeys([*v.get('omit_traits',[]),*keys]))
s['vampires']['visual'].update(anatomy="An unmistakable supernatural vampire. Slightly parted lips expose the two elongated pointed upper canine fangs against the dark mouth; the incisors remain distinct. Cool bloodless skin, individual facial planes and otherworldly reflective irises distinguish the vampire.",composition="A square close upper-torso portrait with the mouth, eyes, complete head and shoulders clearly visible, softly lit from the front so both long fang tips read at thumbnail scale.",lighting="Soft cool light clearly illuminates the mouth, ivory fangs and irises, with a subtler nocturnal rim.")
add_omit(s['vampires']['visual'],'facial_expression')
for v in s['vampires']['form_visuals'].values():add_omit(v,'facial_expression')
s['vampires']['form_visuals']['near-human']['details']="A subdued near-human disguise, with individually natural face shape, visibly cool skin and subtly reflective eyes; the small fang tips are only barely visible at parted lips."
s['vampires']['form_visuals']['elegant humanoid']['details']="An elegant humanlike vampire with two visible upper canine fangs and an individually composed expression, with the lips parted enough to see the fang points."
s['undead']['visual']['anatomy']="A visibly reanimated undead body. The flesh is dry, desaturated and waxlike with sunken facial planes, unnatural pale pupils or hollow magically lit sockets. The exact subtype determines the structure of the dead body."
s['undead']['visual']['lighting']="Gentle directional light reveals dry pale surface texture and hollow cheek structure, with soft cool ambient light."
s['werewolves']['form_visuals']['hybrid lupine form']['anatomy']="A powerful hybrid werewolf with genuine long canine muzzle, black wolf nose, fur over the cheeks and neck, pointed wolf ears rising above the skull, clawed hands and golden lupine eyes. The bipedal body retains visible thick wolf fur over the shoulders and upper chest. Show coarse fur spreading from the muzzle and cheeks across the upper chest."
s['werewolves']['form_visuals']['fully transformed wolf-like humanoid']['anatomy']="An upright fully transformed lupine creature with a true wolf skull and long protruding canine muzzle, black wet nose, high upright ears, natural dense wolf fur, muscular digitigrade stance and clawed hands. The neck and shoulders have a thick mane of fur. The distinct true wolf head and upright wolf ears remain unobscured."
for k in ('hybrid lupine form','fully transformed wolf-like humanoid'):
    s['werewolves']['form_visuals'][k]['composition']="A centered three-quarter body view from slightly below eye level showing the whole wolf head, ears, protruding muzzle, visible fur and one clawed hand; enough space for the powerful lupine body contour."
    add_omit(s['werewolves']['form_visuals'][k],'skin','headwear','facial_expression')
s['demons']['visual']['anatomy']="A distinctly otherworldly demon whose visible manifestation determines its facial structure and bodily material. Luminous patterned irises and visible infernal markings distinguish even restrained guises; exposed horns and nonhuman ridges dominate the transformed forms."
s['demons']['form_visuals']['horned humanoid']['anatomy']="Two solid horns project clearly above a nonhuman brow ridge. The eyes are luminous and angular infernal features are framed by textured supernatural skin."
s['angels']['visual']['anatomy']="A visibly celestial being, with luminous supernatural eyes and a radiant halo or fragmented crown of light. Wings, when present in the selected manifestation, extend from both shoulders in a separately legible silhouette."
for k,v in s['angels']['form_visuals'].items():
    if k.startswith('winged'):
        v['composition']="A wide centered waist-up view showing both wing roots, broad feathered arcs, head and halo against an open background. The frame includes the complete outline of the wings."
s['spirits']['visual'].update(anatomy="A genuinely semi-transparent ghost, entirely composed of light and translucent ectoplasmic vapor. Distinct architecture, window frames or paving lines are clearly visible THROUGH the cheeks, torso and dissolving lower body, not merely behind a person. Edges dissolve into pale spectral mist. The dissolving contours are clearly visible, and the softly lit windows are visible through the body.",composition="One centered floating spectral figure viewed from the head down into its tapered, dissolved lower body. A patterned stone wall or window behind it remains visibly continuous through the transparent body.",clothing="Any remembered garments are translucent, discontinuous contours formed from the same ectoplasmic vapor as the body.",lighting="Backlight outlines the spectral vapor, while softly lit architectural features remain readable through the figure itself.")
add_omit(s['spirits']['visual'],'body_build','hair_color','hair_length','hairstyle','facial_expression')
s['spirits']['form_visuals']['dark spectral silhouette']['details']="A darker, nearly faceless vapor silhouette with translucent charcoal edges, empty smoky interior and two faint glowing points; the wall behind shows through it."
s['spirits']['form_visuals']['translucent humanlike form']['details']="A calm recognizable facial outline of pale transparent light, with clearly visible background window lines continuing through the torso."
write(p,s)
# Arcane's 55 subtypes already encode many material/anatomical distinctions. Make
# their composition legible and explicitly remove competing generic features.
p=module('arcane-realms','species');s=read(p)
for fid in ('high_elves','dark_elves','wood_elves'):
    v=s[fid]['visual'];v['composition']="A centered head-and-shoulders portrait showing the complete head and both long tapered elven ears, unobscured by hair, clothing or headwear. Leave enough room around the ear tips."
    add_omit(v,'headwear')
s['dwarves']['visual']['composition']="A centered three-quarter or full-body portrait showing compact adult stature, short strong legs, broad barrel torso and sturdy shoulders, in proportional relation to the surrounding crafted stonework."
for fid in ('orcs','goblins','trolls'):
    v=s[fid]['visual'];add_omit(v,'facial_expression','headwear')
    if fid=='orcs':v['details']="The lips are parted enough to expose prominent lower ivory tusks, heavy jaw and distinctive brow; shoulders fill the portrait without cropping the tusks."
    if fid=='goblins':v['composition']="One centered three-quarter upper-body portrait with the whole large ear silhouette, compact frame and long nimble fingers visible."
    if fid=='trolls':v['composition']="One centered three-quarter figure showing the tall, broad anatomy, long limbs, huge hands and craggy skull; leave enough space for the full outline."
for fid in ('dragonkin','lizardfolk'):
    v=s[fid]['visual'];add_omit(v,'facial_expression','clothes')
    v['composition']="A centered upper-body portrait with the reptilian muzzle seen in three-quarter profile, visible nostrils, slit pupils, anatomical crest, layered scale hide and shoulders; keep the head silhouette intact."
for fid in ('undead','elementals','constructs'):
    v=s[fid]['visual'];add_omit(v,'facial_expression')
    # Replace generic "adult humanoid" details that might imply human anatomy.
    for form in s[fid]['form_visuals'].values():form['details']="The chosen articulated or supernatural body material remains completely visible and distinct from natural human flesh."
s['undead']['visual']['lighting']="Soft frontal light reveals the chosen bone or weathered reanimated flesh structure, with a restrained magical rim."
s['elementals']['visual']['clothing']="Only small compatible floating rune bands and optional clear draped aether surfaces; the body itself is entirely the chosen material."
s['constructs']['visual']['clothing']="The carved, assembled or articulated material itself is the body's visible exterior. Compatible engraved plates or a small draped cloth leave its joints and nonorganic construction entirely visible."
write(p,s)
# Microcosmos: each variant has an individually authored morphology, independent
# of its metaphorical fiction name. These are invented, non-medical appearances;
# no real taxon, biological function, cultivation or molecular detail is specified.
MICRO={
'bacteria':("A microscopic fictional cell with a thin distinct envelope and fine, soft granular cytoplasmic shading.",[
"One straight plump rod with rounded poles and slightly denser interior near one end.",
"A short capsule-shaped rod with tapered ends and subtle longitudinal shading.",
"An elongated curved cell with two broad bends and a smoothly continuous outer boundary.",
"A rounded cell with a slightly flattened side and mottled granular interior.",
"A slender gently spiral cell curling through the shallow optical field.",
"A long narrow rod with two rounded poles and uneven internal opacity.",
"Three adjacent short rod cells separated by fine visible cell boundaries.",
"A broad round cell with a softly uneven perimeter and finely textured center.",
"A stocky rod cell with a faint irregular mottled cytoplasm instead of surface ornament.",
"A sinuous elongated cell with several subtle changes in curvature.",
"An oval cell with a thicker-looking optically refractive outer envelope.",
"A tiny rounded cell with a faintly asymmetric granular interior.",
"A slender crescent-shaped cell with a single curved continuous outline.",
"A tightly curled flexible spiral cell with rounded ends.",
"A comma-shaped cell with a broad curved body and gently tapered pole.",
"A short thick rod cell with subtly irregular natural exterior."]),
'archaea':("One imaginary microscopic archaeal cell with a distinct thin membrane, modest optical granularity and a naturally irregular outline.",[
"A small round cell with a slightly coarse outer texture.",
"A flattened ovoid cell with a pale granular center and transparent boundary.",
"Two partly adjoining rounded cell outlines with a visible boundary between them.",
"A wide oval cell with a flattened elongated center.",
"A rounded cell with an even refractive membrane rim.",
"A mildly uneven compact cell with fine mottling across the interior.",
"A slightly tapered oval with a gently scalloped outline.",
"A nearly circular cell with a subtly denser peripheral region.",
"A softly angular flattened cell with rounded edges and granular interior.",
"A bent oval shape with broad rounded poles.",
"An elongated oval gently folded in the optical field.",
"A softly quadrate cell with a thin transparent margin.",
"Three touching rounded cells with individually distinct membranes.",
"A domed ovoid with a textured cell envelope and transparent center.",
"A slender ellipsoid cell with delicate refractive poles.",
"A flattened oval cell with a visibly uneven soft cell wall."]),
'viruses':("A wholly invented inert, virus-inspired microscopic particle, a rounded geometric protein-like shell visible in an optical illustration; an imaginary nonliving particle rather than a biological cell. Static appearance only.",[
"A small rounded polygonal particle with softly angular outer contour.",
"A compact many-sided particle with a fine diffuse edge.",
"An uneven rounded particle with gently variegated optical shading.",
"A faceted elongated particle with softly rounded corners.",
"A near-spherical particle with a subtly angular surface.",
"A dark softly polyhedral particle with finely granular outer texture.",
"A pale symmetrical angular particle with matte translucent surface.",
"A broad compact particle with rounded polygonal edge.",
"A slightly irregular polyhedral particle with mottled perimeter.",
"A flattened polyhedral particle with a softly refractive edge.",
"A rounded polygonal particle with pale diffuse peripheral shading.",
"A softly faceted particle with a narrow darker outline.",
"A small nearly round particle with uneven fine texture.",
"A slightly asymmetric geometric particle with rounded points.",
"A compact angular particle with faint translucent outer rim.",
"A restrained pale polyhedral particle with delicately granular texture."]),
'amoeboids':("A fictional soft amoeboid cell suspended in water, with a visibly irregular translucent membrane, softly granular cytoplasm and rounded pseudopodia continuous with the body.",[
"An elongated cell extending one broad rounded pseudopodium to one side.",
"A long flexible cell with a gently tapering broad pseudopodium.",
"A compact cell with three uneven rounded pseudopodia.",
"A broad asymmetrical cell with clear peripheral lobes and a granular center.",
"A low spreading cell with several short irregular pseudopodia.",
"An elongated transparent cell whose upper boundary has one broad outward lobe.",
"A flattened membrane spreading out into one thin optically transparent edge.",
"A loosely rounded body with two substantial lobed pseudopodia.",
"An asymmetric dark-toned cell with short bulging edges.",
"An irregular elongated cell with two rounded folds in the outer contour.",
"A crescent-like irregular body with tapering pseudopodial tips.",
"A soft rounded cell with long uneven edges and pale interior granules.",
"A broadly spreading cell with several blunt protrusions continuously connected.",
"An uneven rounded cell with a thin broad translucent peripheral lobe.",
"A compact broad cell with gradually changing rounded membrane contours.",
"A slender irregular cell extending two differently sized broad pseudopodia."]),
'ciliates':("A single fictional ciliate with fine hairlike cilia rooted along its continuous cell boundary, a softly transparent membrane and internal granular structures, seen in optical microscopy.",[
"An oval cell with a dense fine fringe of cilia along the whole perimeter.",
"A flattened elliptical cell with a slightly denser ciliated region at one pole.",
"An asymmetrical elongated oval with subtle taper and closely spaced cilia.",
"A bell-shaped soft cell with narrow base and cilia along its broad edge.",
"A broad round flattened cell surrounded by a thin dense ciliary fringe.",
"An elongated tapered cell with long fine cilia visible at the broader pole.",
"A lopsided oval cell with shallow indentation and fine cilia.",
"A softly tapering body with evenly dispersed short cilia.",
"A long curved oval with cilia following its outer membrane.",
"A wide flattened oval with gently uneven ciliary border.",
"A narrow elongated cell, gently curved, with continuous fine cilia.",
"A crescent-like soft cell with cilia along both curved sides.",
"A plump asymmetric rounded cell under soft optical light.",
"A compact oval cell with closely packed short cilia.",
"A tapered spindle-shaped cell with delicate visible cilia.",
"A translucent oval cell with cilia along its clearly defined membrane."]),
'flagellates':("One fictional flagellated microscopic cell with a softly rounded translucent membrane, granular interior and thin flexible flagella visibly continuous with one body pole.",[
"A teardrop cell with one thin curved flagellum.",
"A pointed oval cell with one gently looping flagellum.",
"An elongated oval cell with a long slender flagellum.",
"An asymmetric oval with two fine flexible flagella.",
"A long slender cell with one curled slender flagellum.",
"A tapered oval cell with one delicate trailing flagellum.",
"A rounded cell with one fine flagellum curling into a loose arc.",
"A narrow spindle-shaped cell with a winding flagellum.",
"A teardrop cell with a faintly visible thin flagellum.",
"A soft asymmetrical oval with a long curved flagellum.",
"A tapered ellipsoid with one fine curved flagellum.",
"A triangular-rounded cell with two thin flagella curving in the fluid.",
"A narrow ovoid cell with a slender flagellum at its tapered end.",
"A rounded oval cell with one delicately curving flagellum.",
"A capsule-like cell with a thin sweeping flagellum.",
"An elliptical translucent cell with one extended curved flagellum."]),
'microfungi':("A fictional microscopic fungal form, with visible continuous soft cell walls and muted granular cell interiors; each filament is organic and microscopic.",[
"A short branching group of narrow translucent fungal filaments.",
"A compact irregular cluster of adjoining oval yeast-like cells.",
"A few rounded branching hyphal segments with fine dividing walls.",
"A radiating group of slender fungal filaments, uneven and naturally arranged.",
"A winding hyphal strand with blunt growing-looking tips.",
"A gently branching network of rounded filamentous cells.",
"An intertwined small patch of narrow translucent hyphae.",
"A tightly curved tube-like hyphal filament with continuous cell wall.",
"A small group of slender branching hyphal strands.",
"A compact clustered network of crossing but visibly separate hyphae.",
"A cluster of slightly overlapping rounded yeast-like cells with separate walls.",
"A broad soft oval yeast-like cell beside one smaller rounded cell.",
"An irregular mesh of delicate translucent hyphal filaments.",
"A tapered thick hyphal strand with a small lateral branch.",
"A loose group of adjoining softly rounded yeast-like cells.",
"A gently flowing branching filament with grainy interior."]),
'microalgae':("A fictional microscopic algal cell with a continuous visible cell wall and soft internal pigment-rich chloroplast-like structures; natural cellular optical texture.",[
"A nearly round flattened green algal cell with layered internal pigment.",
"An elliptical curved cell with a slender tapered end and green-blue pigment.",
"A soft teardrop cell with numerous tiny shaded pigment bodies.",
"A rounded cell with a clear refractive wall and green internal pigment.",
"A softly flattened angular oval cell with olive-toned granules.",
"A gently curved oval cell with dark green uneven pigment.",
"A pale green oval cell with diffuse internal shading.",
"A turquoise oblong asymmetric cell with soft cellular pigment.",
"A shallow irregularly lobed cell with lime green internal bodies.",
"A flat elongated oval cell with cyan-green pigment and clear boundary.",
"A slender curved elongated algal cell with visible green interior.",
"A dark green rounded algal cell with irregular chloroplast-like patches.",
"An elongated gold-green cell with tapered poles.",
"A rounded silver-green cell with gently uneven wall.",
"A translucent fluorescent-green elliptical cell with delicate granular pigment.",
"A compact green-blue irregular group of adjoining oval algal cells."]),
'diatoms':("An invented diatom-like microscopic cell enclosed in a silica-like frustule with delicate natural pore patterns and softly visible granular cellular contents, optically translucent rather than solid glass.",[
"A round centric frustule with fine concentric pore rows.",
"An elongated pennate frustule tapering toward both ends, with bilateral striations.",
"A circular centric frustule with fine radially distributed pores.",
"An oblong frustule with narrow evenly spaced transverse striations.",
"A softly polygonal frustule with evenly spaced delicate pores.",
"A low rounded angular frustule with symmetrical radial perforations.",
"A slightly crescent-shaped pennate frustule with a fine ribbed pattern.",
"An elongated tubular frustule with delicate regular striations.",
"A rounded three-lobed frustule with a gentle radial pore pattern.",
"A narrow angular-oval frustule with closely spaced lines of pores.",
"A symmetrical broad oval frustule with a central clear seam.",
"A centric circular frustule with closely spaced radial striations.",
"A flattened elongated frustule with a slightly raised central ridge.",
"A tapered diamond-oval pennate frustule with bilateral fine markings.",
"A rounded angular frustule with irregular naturally patterned fine pores.",
"A flattened broad oval frustule with evenly distributed dotted pores."]),
'cyanobacteria':("A fictional microscopic cyanobacterial form, showing small connected blue-green cells with distinct soft boundaries and muted pigment granules.",[
"A gently curving filament of small adjoining rounded cells.",
"An uneven loose arc of attached oval blue-green cells.",
"A filament of elongated adjoining oval cells with visible septal boundaries.",
"A loosely coiled filament of small green cells.",
"A flat gently undulating chain of short connected cells.",
"One compact round cell in a faint translucent envelope.",
"An irregular cluster of distinct rounded green cells.",
"A curled blue-green filament of close adjoining segments.",
"A short branching arrangement of soft cylindrical cells.",
"A small three-cell cluster with clearly visible separate boundaries.",
"A long pale blue filament with repeated short cellular segments.",
"An elongated curved sequence of oval cells with distinct membranes.",
"A gently curved blue-green filament with varying muted pigment.",
"A layered group of short green filaments, clearly separated.",
"A rounded elongated green-blue cluster with distinct individual cells.",
"A loose curved chain of translucent adjoining blue-green cells."]),
'immune_cells':("A fictional immune-cell-inspired microscopic form with a flexible translucent membrane, soft cytoplasmic granules and a clearly visible irregular shaded internal nucleus-like body.",[
"An asymmetric rounded cell with one broad lobe and pale granular interior.",
"A wide irregularly rounded cell with a slightly thicker pale rim.",
"A compact cell with a softly scalloped flexible membrane.",
"A flattened rounded cell with fine granular pale internal shading.",
"A plump round cell with a visibly darker internal lobe.",
"A flattened irregular ellipsoid with subtle interior chromatic variation.",
"A soft oval with gently overlapping membrane folds.",
"A broad asymmetrical cell with a flattened lower edge.",
"A compact thick rounded cell with golden diffuse cytoplasm.",
"A translucent oval with a shallow inward fold near one side.",
"A smoky-toned irregular oval cell with fine peripheral granules.",
"A compact irregular cell with mildly scalloped perimeter.",
"A pale elongated cell with a broad outward membrane extension.",
"A softly rounded cell with a three-lobed shaded interior.",
"A gray rounded cell with a finely textured peripheral region.",
"An irregular flattened cell with gentle natural membrane folds."]),
'bacteriophages':("An invented inert bacteriophage-inspired microscopic particle: a softly angular protein-like head, a slender stalk-like outline and a few fine filamentous shapes; fictional optical morphology only, never a functional biological representation.",[
"A compact angular head with a short slender stalk and softly curved filaments.",
"A round-polyhedral head with a long thin stalk-like outline.",
"A narrow angular head and three diffuse fine trailing forms.",
"A darker rounded polygonal head with uneven filamentous contours.",
"An elongated rounded head with slender stalk and soft optical texture.",
"A broad softly angular head with a straight narrow stalk.",
"A green-toned angular head and two delicate trailing outlines.",
"A compact pale many-sided head with faint fine filament shapes.",
"A broad rounded polygonal head over a slender stem-like shape.",
"A small softly polyhedral head with fine diffuse trailing forms.",
"A compact angular head with a longer gently tapering stalk.",
"A rounded asymmetric head with fine curved filament outlines.",
"A softly faceted head with short narrow stem and faint trailing forms.",
"A pale angular head with a thin stalk in a hazy optical field.",
"A light-coloured rounded polygonal head with short filament outlines.",
"A pale tan compact head with thin trailing shapes and granular surface."]),
'spore_forms':("A fictional microscopic spore-like form with a continuous thick outer wall, subtle organic surface texture and softly shaded enclosed interior, shown as a static structure.",[
"A compact rounded ovoid with smooth thick cell wall.",
"A dark elongated oval with faintly layered outer wall.",
"A softly irregular rounded cell with a dense outer envelope.",
"A pale ovoid with fine organic ribbing on the wall.",
"A compact rounded structure with three shallow natural folds.",
"A broad round dome-like ovoid with softened boundary.",
"A gray ovoid with subtle internal opacity.",
"An elongated capsule-like microscopic cell with thick rounded ends.",
"A flattened green-tinged ovoid with subtly coarse outer wall.",
"A compact flattened silvery-gray ovoid with a translucent edge.",
"A pink-tinged oval with several visible soft wall layers.",
"A compact round blue-green form with clearly bounded thick wall.",
"A broad purple oval with gently flattened sides.",
"A pale nearly spherical cell with a subtly uneven exterior.",
"A translucent irregular rounded form with fine enclosed granules.",
"A dark blue elongated ovoid with a thin pale peripheral outline."]),
'microfauna':("An original fictional microscopic invertebrate-like organism shown intact at a tiny natural scale, with a soft cuticle and believable biological appendages.",[
"A plump segmented body with short rounded paired appendages.",
"A soft translucent barrel-shaped body with fine cilia-like fringe at one end.",
"An elongated translucent segmented body with small rounded appendages.",
"A rounded miniature body with two pairs of short soft appendages.",
"An elongated flexible invertebrate-like body with a gently folded outline.",
"A stout segmented miniature organism with soft rounded body sections.",
"A narrow elongate wormlike body with continuous organic outline.",
"A compact segmented organism with short rounded paired appendages.",
"An elongated barrel-shaped body with fine ciliated fringe.",
"A rounded microscopic animal-like body with naturally paired soft appendages.",
"A gently curved, flexible transparent invertebrate-like outline.",
"An elongated softly segmented miniature body with rounded ends.",
"A compact organism with distinct thick bands in the translucent body.",
"A warm-toned transparent elongated flexible outline.",
"A flattened slender transparent body with gentle curvature.",
"A compact soft barrel-like body with a fine fringe at one end."]),
'colonial_organisms':("One fictional microscopic colony of many individual adjoining cells, each with a soft granular cytoplasm and visible continuous boundary; naturally irregular growth-like arrangement in liquid.",[
"A broad compact cluster of dark-toned overlapping rounded cells.",
"An open crescent arrangement of adjoining oval blue cells.",
"A low irregular patch of small pale rounded cells.",
"An uneven green-blue cluster of rounded individual cells separated in places by fluid.",
"A loosely branching arrangement of contiguous small cells.",
"A ring-like colony composed of adjoining oval cells.",
"An irregular cluster of numerous pink-toned round and oval cells with a naturally scalloped edge.",
"A broad group of adjoining irregular elliptical cells, with fine cell boundaries.",
"A gently flattened patch of varied rounded translucent cells.",
"An asymmetric colony of smooth rounded cell lobes.",
"A gently curved elongated colony of contiguous small cells.",
"A radial arrangement of small adjoining rounded cells with visible boundaries.",
"A blue-toned curved group with central clear fluid space.",
"An open loosely branched grouping of rounded purple-tinted cells.",
"A lightly coloured irregular cluster of closely spaced distinct cells.",
"A layered patch of contiguous oval cells with violet optical tones."]),
'symbiotic_collectives':("One fictional microscopic collective of two visibly distinct adjoining cell forms in shared liquid, with individual continuous membranes and granular interiors; static optical morphology only.",[
"An opaque green oval cell beside a smaller translucent violet rounded cell.",
"Two differently sized rounded cells with blue and amber internal tint.",
"A loose pair of green and pale cells with different natural outlines.",
"A blue-green oval cell beside a pale asymmetric rounded cell.",
"A pink-toned compact colony beside two distinct rounded amber cells.",
"A dark oval cell beside a larger translucent rounded cell.",
"Two adjoining pale green and blue cells with differently lobed contours.",
"A gently curved violet cell adjacent to a rounded cyan cell.",
"One warm tan rounded cell beside a softly angular gray cell.",
"A pale cluster of round cells beside an elongated green cell.",
"A translucent curved cell beside a softly coloured rounded oval.",
"A grouping of small blue cells beside one pale rounded partner cell.",
"A green flattened ovoid beside a clear softly rounded cell.",
"A coral rounded cluster adjacent to a translucent broad ovoid.",
"Two transparent irregular cell outlines with contrasting internal shading.",
"A pair of golden and violet rounded cells with distinct soft membranes."])
}
PALETTES={
'azure':'soft azure blue','amber':'warm amber','prism':'softly varied pale blue and violet','virid':'green','rose':'pink','indigo':'muted indigo','ivory':'pale ivory','cinder':'warm reddish orange','mosaic':'muted green-blue','cyan':'blue-green','moss':'muted green','iris':'violet','silver':'silvery gray','topaz':'golden amber','pearl':'pale gray-white','coral':'soft coral pink','basalt':'charcoal gray','opal':'subtle pale blue-violet','copper':'muted copper','jade':'jade green','violet':'muted violet','glacier':'pale cool blue','obsidian':'deep gray','quartz':'clear pale gray','sunstone':'warm orange','slate':'slate gray','mica':'pale tan','cobalt':'deep cobalt blue','sandglass':'warm tan','emerald':'emerald green','echo':'muted blue','aurora':'muted blue-green and violet','sapphire':'soft deep blue','lumen':'pale luminous cyan','mirror':'pale silver-gray','tranquil':'pale cyan','moon':'pale silver-blue','mint':'pale green','lilac':'pale violet','dew':'almost clear blue','aurum':'golden ochre','aqua':'turquoise','silica':'almost clear','silverbloom':'silvery green','neon':'bright green','lime':'lime green','olive':'olive green','chartreuse':'yellow-green','teal':'blue-green','turquoise':'turquoise','amberleaf':'amber-green'}
p=module('microcosmos','species');s=read(p)
q=module('microcosmos','prompts');prompts=read(q)
for fid,(group,variants) in MICRO.items():
    profile=s[fid];assert len(profile['subtypes'])==len(variants)==16
    profile['portrait_hint']=group
    profile['visual'].update(anatomy=group,composition="A square optical microscopy field with the intact subject fully visible, optically legible fine detail and soft depth in the fluid.",clothing="",environment="A quiet imaginary fluid microhabitat, a softly out-of-focus watery field and fine suspended natural particles.",lighting="Transmitted or darkfield-like microscopic illumination reveals authentic-looking cell membranes, contours and fine internal granularity.")
    prompts['group_visuals'][fid]=group
    for i,sub in enumerate(profile['subtypes']):
        color=PALETTES.get(sub['id'].removeprefix(fid+'_').split('_')[0], 'muted translucent natural')
        anatomy=group+" "+variants[i]+" The natural optical tint is "+color+"."
        sub['portrait_hint']=anatomy
        sub['traits']=anatomy+" This is an invented game form and not a real taxon."
        # Keep names, identity keys, natural slots, combat and weights exactly.
        sub['visual'].update(anatomy=anatomy,details=variants[i],clothing="",surface="Natural finely granular optical texture and clear biological contour.",transparency="Soft natural translucent structures with depth and subtle optical refraction.")
        for ix,form in enumerate(sub['form_visuals'].values()):
            form['anatomy']=anatomy
            form['details']=("Clear optical focus reveals the exact morphology and membrane." if ix==0 else "Softer optical focus retains the same complete cellular contour and biological structure.")
        replacements={
            'surface_color':[color+" natural optical tint",color+" with softly graduated tonal contrast",color+" with a delicate refractive edge"],
            'surface_texture':["Fine naturally granular surface texture","Soft irregular optical highlights following the biological surface","Subtle natural variation along the continuous contour"],
            'optical_pattern':["Soft depth in the optical field","Small distributed natural internal granules","Faint organic tonal variation"],
            'translucency':["Translucent where appropriate to the authored morphology"],
            'inner_pattern':["Softly shaded natural interior","Diffuse optical contrast across the natural interior","Subtle interior shading preserving the biological structure"]}
        for k,options in sub.get('appearance',{}).items():
            if k in replacements:
                for j,option in enumerate(options):option['value']=replacements[k][j%len(replacements[k])]
write(p,s)
# Microscopic scene art is varied optically rather than ornamental/geometric.
scene_groups=[
("Clear suspended organic particles and a transparent fluid field with pale blue transmitted light.",["freshwater_droplet","clear_pool","ripple_field"]),
("Dim deep-blue fluid, soft detached distant organic particles and delicate low contrast.",["deep_ocean_microzone","dark_current","open_depth"]),
("A bright green-gold fluid field with softly focused natural suspended particles and shafts of transmitted light.",["sunlit_pond","light_field","glimmer_pool"]),
("Fine irregular ochre particles in clear shallow water with soft shaded depth.",["soil_network","moss_pocket","emerald_mesh"]),
("Subdued mineral substrate with irregular matte particulate texture beside a clear fluid interval.",["mineral_surface","prism_ridge","crystal_terrace"]),
("Tiny irregular natural organic flecks suspended in an amber-tinted watery field.",["organic_detritus","amber_fragments","nutrient_mosaic"]),
("Thin translucent irregular biological film and subtle aqueous depth, with soft cyan side-light.",["floating_biofilm","film_margin","layered_mesh"]),
("Pale blue refracted light through naturally irregular frozen-looking translucent boundaries, dark liquid gaps.",["ice_crystal_pocket","frozen_lattice","silver_pocket"]),
("A softly luminous warm-tinted liquid field with delicate directional color gradients and suspended particles.",["thermal_microzone","warm_glimmer","amber_current"]),
("Pale irregular mineral grains in a clear blue fluid field with soft optical reflections.",["saline_basin","salt_mosaic","clear_lattice"]),
("Quiet layered sediment-like natural grains at a microscopic scale with subdued copper and teal tones.",["sediment_layer","quiet_grains","buried_channels"])]
for line,keys in scene_groups:
    for j,key in enumerate(keys):
        if key in prompts['catalog']['scenes']:
            ending=["The near foreground is in shallow focus.","Soft side light reveals the distinct depth of the fluid.","The open central area is softly illuminated."][j]
            prompts['catalog']['scenes'][key]=line+" "+ending+" A wide microscopic environment with open space for the interface."
# Catch any distinct authored habitat not in a themed group.
for k,v in prompts['catalog']['scenes'].items():
    if "abstract colored shapes" in v:
        prompts['catalog']['scenes'][k]="A quiet imagined microhabitat of fluid, naturally irregular fine particles and soft microscopic light. The shallow depth-of-field gives a gently textured open environment."
write(q,prompts)
# Shared family language for tokens: one silhouette, six visually ranked
# members. Gender/class/custom special token artwork remains unchanged.
TOKEN_FAMILIES={
'underworld-dynasty':"a circular brushed-metal recruitment coin with a simple recessed star-shaped central device",
'modern-horror':"a round antique wax-seal-style medallion with an understated occult star in the center",
'arena-of-empires':"a circular antique recruitment seal with one carved laurel motif",
'arcane-realms':"a circular Aetherglass recruitment seal with a raised fantasy star",
'legends-of-olympus':"an antique round Greek votive medallion with a simple laurel rim",
'galactic-dominion':"a compact rounded rectangular fictional transponder badge with brushed alloy casing",
'tides-of-fortune':"a folded antique maritime letter of passage with one round stamped wax seal",
'ascendant':"a compact rounded fictional awakening signal badge in brushed metal with a bold star",
'ashes-of-humanity':"a rounded rectangular weathered distress transponder emblem set in a reusable metal case",
'wild-dominion':"a circular natural-world medallion with one stylized leaf and intact paw-print emblem",
'microcosmos':"a simple circular empty fictional optical game badge with a translucent rim",
'dead-mans-frontier':"a weathered round brass contract insignia with a single carved Western-style border",
'the-dreaming':"a crescent-shaped glass dream medallion framed by a simple silver rim",
'midnight-society':"a circular blank brushed-metal fictional membership medallion with a restrained period enamel rim",
'celestial-bureaucracy':"one blank parchment employment certificate rolled into a compact bundle with an ornate circular seal",
'the-grand-debate':"one rolled blank papyrus invitation secured by a woven cord and a circular antique seal",
'embers_of_resistance':"one closed period-inspired unlettered contact envelope with a small round civilian seal",
'great_expedition':"a folded blank interwar expedition invitation with one compass-like central seal",
'last_broadcast':"a rectangular blank period casting ticket with a rounded border and a coloured stripe",
'carnival_of_shadows':"a rectangular blank antique circus invitation ticket with an embossed circular emblem",
'neon_divide':"a rounded rectangular unlettered futuristic access badge with a clear central inset and coloured edge"}
MATERIAL_CONTEXT={
'underworld-dynasty':"The object uses ordinary contemporary materials appropriate to a fictional urban setting.",
'modern-horror':"Its modern or occult craftsmanship uses believable leather, metal, wood, glass or worn textile as appropriate.",
'arena-of-empires':"The ordinary material and craftsmanship belong to a fictional classical-antiquity setting: period-appropriate wood, bronze, iron, linen, leather or ceramic.",
'arcane-realms':"Its material and medieval-inspired fantasy craftsmanship belong to Arcane Realms and Eldervale.",
'legends-of-olympus':"Its appropriate ancient Greek materials include bronze, carved stone, leather, linen or terracotta.",
'galactic-dominion':"The original futuristic object belongs to Galactic Dominion, with fictional engineered materials and a readable exterior form.",
'tides-of-fortune':"Its period craftsmanship belongs to historical maritime travel, with appropriate wood, brass, iron, canvas, leather or linen.",
'ascendant':"Its original materials and exterior design belong to the invented contemporary superhero world.",
'ashes-of-humanity':"Its visible material reflects plausible reused post-collapse equipment, repaired fabric or worn ordinary manufactured objects.",
'wild-dominion':"The image represents the natural adaptation symbolically; it depicts a stylized intact track, leaf, feather graphic or other authored natural motif, not detached body parts.",
'microcosmos':"The image is a clearly symbolic fictional game icon, different from an actual organism portrait; its simple abstract form carries no real scientific or medical procedure.",
'dead-mans-frontier':"Its materials belong to the fictional late nineteenth-century Western frontier, with antique craftsmanship and, only where specified, supernatural light.",
'the-dreaming':"Its authored dreamlike material can be solid, translucent or impossible; retain exactly the chosen object shape.",
'midnight-society':"Its visible decorative exterior belongs to the late 1960s or 1970s, using period metal, leather or textile as appropriate, with opaque housing for imagined technical objects.",
'celestial-bureaucracy':"Its original administrative craftsmanship uses blank parchment, brass, ink, ceramic, burgundy cloth or glass as appropriate.",
'the-grand-debate':"Its material and craftsmanship belong to classical Greek antiquity, using wood, bronze, clay, papyrus or ivory as appropriate.",
'embers_of_resistance':"The harmless object belongs to fictional European civilian life in 1939–1945, using ordinary wood, cloth, leather, brass, paper or glass.",
'great_expedition':"Its original interwar expedition craftsmanship uses 1920s–1930s cloth, wood, leather, brass, paper, stone or glass as appropriate.",
'last_broadcast':"The object belongs to an invented analogue television production of the 1980s.",
'carnival_of_shadows':"Its crafted materials, decoration and original shape belong to a fictional travelling theatre around 1900.",
'neon_divide':"The original removable object belongs to the fictional future city and has a clearly readable assembled exterior."}
# Safety language is intentional for visual catalog subjects with potentially
# sensitive contexts. It describes only appearance, never technical content.
SAFETY={
'microcosmos':"This is imaginary optical game imagery only, with no real pathogen, medical claim or technical diagram.",
'wild-dominion':"Depict the adaptation as a symbolic motif; no literal detachable anatomy or equipment on an animal.",
'embers_of_resistance':"If a combat abstraction implies a weapon, depict a closed generic supply container instead. Use civilian, unlettered objects without actual operational routes, methods, tactics, functional mechanisms or real insignia. No extremist insignia; use invented neutral civilian symbols only.",
'great_expedition':"If an abstract combat item suggests a weapon, depict a harmless generic period object instead; use original fictional decorative exterior form without technical diagrams.",
'midnight-society':"Depict only the decorative exterior. No real product brand, functional schematic or practical operational procedure.",
'the-grand-debate':"Depict peaceful scholarly objects. No literal injury, weapons, blood or modern equipment.",
'tides-of-fortune':"Keep ordinary maritime objects historically grounded. Only explicitly specified fictional supernatural materials retain their authored visible effects.",
'neon_divide':"Present the fictional decorative exterior only, with no technical blueprints or practical instructions."
}
SCENE_CONTEXT={
'underworld-dynasty':"This is a fictional contemporary urban neighbourhood; use recognizable urban architecture and the stated time of day.",
'modern-horror':"This is an atmospheric contemporary Vesperbridge environment; reveal the described architecture and natural or supernatural light conditions.",
'arena-of-empires':"Show an imagined classical Mediterranean setting using period stone, timber, tile, textile, masonry and natural outdoor light.",
'arcane-realms':"Show the original Arcane Realms world of Eldervale, preserving the described natural or fantastical architecture and atmospheric light.",
'legends-of-olympus':"Show the mythic ancient Greek Aegean with epoch-appropriate sanctuaries, ruins and natural landscape as specified.",
'galactic-dominion':"Show the specifically described original futuristic location or alien environment, with distinctly readable scale and lighting.",
'tides-of-fortune':"Show the historic maritime world of timber vessels, sea mist, working harbours, coastal geology and natural sunlight; keep ordinary locations grounded in the age of sail; specifically authored spectral locations retain only their defined fictional effects.",
'ascendant':"Show this distinct invented modern superhero location with its specific buildings, natural setting or original fictional cosmic setting.",
'ashes-of-humanity':"Show the specifically described fictional recovery refuge, occupied neighbourhood, facility or abandoned landscape, with its believable material history.",
'wild-dominion':"Show the actual natural geology, vegetation and appropriate outdoor light of this wildlife habitat. The scene is an unoccupied natural landscape.",
'microcosmos':"Show the described imaginary underwater or microscopic fluid environment in a wide optical field of view, with natural particulate texture and refracted light.",
'dead-mans-frontier':"Show the specified late nineteenth-century frontier architecture or landscape, with the exact stated weather, time of day or supernatural condition.",
'the-dreaming':"Show the exact described dream landscape with impossible space and scale where appropriate.",
'midnight-society':"Show the exact original fictional late 1960s–1970s period architecture and environmental features; display only period objects.",
'celestial-bureaucracy':"Show the original fictional afterlife facility, with its specific supernatural architectural identity and warm parchment or luminous spatial materials.",
'the-grand-debate':"Show the specified ancient Greek site, natural landscape and authentic period masonry, timber, terracotta and scholarly objects.",
'embers_of_resistance':"Show fictional 1939–1945 civilian European architecture and surrounding ordinary objects; no depiction of actual mission route, methods, tactics, weapons or uniforms.",
'great_expedition':"Show the specific fictional 1920s–1930s expedition environment and region-appropriate natural setting or invented archaeological site.",
'last_broadcast':"Retain the production's specified 1980s medium, whether a live-action set, painted animation background, practical miniature or broadcast phenomenon.",
'carnival_of_shadows':"Show the specifically described fictional carnival location around 1900, respecting its historic materials and eerie theatrical atmosphere.",
'neon_divide':"Show the exact described original future neighbourhood, park, workshop, interior, street, laboratory or virtual environment, retaining its individual light and day/night conditions."
}
COLOR_RANKS=['weathered bronze and sand','muted polished silver and pale blue','rich deep blue enamel and silver','violet enamel with subtle gold accents','warm golden and amber accents','opalescent ivory and violet with restrained iridescent accents']
def adapt_template(mid,kind,p,c):
    mark='UNDERWORLD' if mid=='underworld-dynasty' else 'WORLDBOUND'
    obj = "single symbolic natural adaptation emblem" if mid in ('microcosmos','wild-dominion') else "single original fictional inventory object"
    # Preserve complete centered product composition and chosen subject.
    p['item_portrait']=(f"{mark} {'ASSET ICON' if mid=='microcosmos' else 'GEAR ITEM'}. Depict a {obj}, $name. $visual. $category_prompt "
        +MATERIAL_CONTEXT[mid]+" The complete silhouette is centered horizontally and vertically at the exact center of a square canvas, uncropped, with balanced opposing margins and empty breathing space. "
        "It occupies about seventy percent of the frame on a uniform medium-gray background. Soft even studio light makes the object, surface and shape easy to read at thumbnail size. The square inventory icon shows only this object, with no people, no lettering and no extra objects. "+SAFETY.get(mid,""))
    p['icon']=(f"{mark} ASSET ICON. Create a single original emblem representing the $category called $label. $description. "
        +MATERIAL_CONTEXT[mid]+" Use a distinctive silhouette and strong simple shapes, with restrained decorative detail. The complete emblem is centered horizontally and vertically at the exact center of the square canvas, uncropped, with balanced opposing margins and empty breathing space. "
        "The emblem stands clearly against neutral medium-gray; keep the bottom or edge free from competing detail. Use no lettering, with the emblem as the only focal point. "+SAFETY.get(mid,""))
    p['location_background']=(f"{mark} LOCATION BACKGROUND. Depict a broad original location for $label. $scene. "
        +SCENE_CONTEXT[mid]+" The scene's fictional story context is $description. Let the individual architecture, landscape, material details and light define it. The wide landscape composition has readable layers and an uncluttered central and lower foreground, without superimposed figures, panels or signs.")
    p['reward_background']=(f"{mark} LOCATION BACKGROUND. Depict a distinct celebratory setting for $label. The fictional occasion is $description. "
        +SCENE_CONTEXT[mid]+" A few relevant symbolic objects or architectural details express this occasion. Keep an unobstructed center and foreground for the reward interface. The location itself conveys the reward's mood, with visual depth and quiet contrast.")
# Apply only to bundled templates; user-level overrides and custom workflow maps
# remain in their own existing layers, unchanged.
for mid in CONTEXTS:
    q=module(mid,'prompts');p=read(q);c=p['catalog']
    adapt_template(mid,None,p,c)
    prog=read(module(mid,'progression'))
    definitions=prog.get('token_definitions') or [{'id':k,'name':k.capitalize()+' token','min_rank':i+1} for i,k in enumerate(('standard','elite','rare','epic','legendary','mythic'))]
    for i,tok in enumerate(definitions):
        key=tok['id'];rank=tok.get('min_rank',i+1)
        if rank<1 or rank>6:continue
        family=TOKEN_FAMILIES[mid]
        name,past=c['token_art'].get(key,[tok['name'],''])
        # Names in the catalog stay stable; actual display uses module token names.
        c['token_art'][key]=[name,
            f"Depict {family}. The same silhouette and core design join every rank in this family. This rank has {rank} small, plainly visible recessed mark{'' if rank==1 else 's'} in its central seal or inset, with {COLOR_RANKS[rank-1]}. "
            "Its surface is deliberately unlettered, with no readable words. "+SAFETY.get(mid,"")]
    module_name=read(ROOT/'modules'/mid/'manifest.json')['name']
    for k in ('item_portrait','icon','location_background','reward_background'):
        if module_name not in p[k]:p[k]+=' The setting is '+module_name+'.'
        if k=='item_portrait' and mid=='the-dreaming':p[k]=p[k].replace('uniform medium-gray background','uniform medium gray background')
    write(q,p)

ARTIFACT_TEMPLATES={'great_expedition': 'WORLDBOUND ARTIFACT PORTRAIT. Depict one original fictional museum collection object named $name. Its category is $category, its authentic fictional material is $material, and its visible condition is $condition. The exact assigned appearance is $visual. Its imagined regional context is $region. Show the complete selected object centered horizontally and vertically on a uniform medium-gray background, with generous balanced margins. Soft museum lighting reveals its real-looking material texture and specified patina or condition. No actual historical artifact, living culture sacred item, real inscription, real excavation site, labels, legible text, instructions, human remains, weapon detail, watermark or background clutter.', 'carnival_of_shadows': 'WORLDBOUND ARTIFACT PORTRAIT. Depict one original fictional theatrical collectible named $name in the specified category $category. Its material is $material and its current condition is $condition. Its exact visible design is $visual, and its invented provenance is $region. Show only the assigned recognizable object, with its complete silhouette centered horizontally and vertically, generous balanced margins and soft even light against uniform neutral medium gray. Reflect only the specified state of preservation and actual material. The collectible is a separate unlettered object, not worn by a person.', 'last_broadcast': 'WORLDBOUND ARTIFACT PORTRAIT. Depict one original fictional archival collectible named $name. Its exact category is $category, its material is $material and its visible condition is $condition. Its assigned visual design is $visual. Its fictional genre is $genre, produced in $production_year, with imagined production context $region. Show only the exact physical collectible completely centered horizontally and vertically, with generous balanced margins, soft even light and uniform neutral medium gray. Retain the assigned 1980s-inspired original graphics and specified state of preservation, without recreating real existing covers, actors, corporate logos, television recordings or legible brands.'}
for mid,template in ARTIFACT_TEMPLATES.items():
    path=module(mid,'prompts');data=read(path);data['artifact_portrait']=template;write(path,data)
