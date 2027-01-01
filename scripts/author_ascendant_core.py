#!/usr/bin/env python3
"""Original declarative superhero setting for Worldbound v1.6."""
import copy,json,re,colorsys
from pathlib import Path
from itertools import product
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/ascendant'
OLD=ROOT/'modules/tides-of-fortune'
def orig(key):return json.loads((OLD/key).read_text())
def out(key,data):
    p=OUT/key;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def rows(*values):return [{'value':v,'weight':1} for v in values]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}
def tr(en,ger):de[en]=ger;return en
def translabel(id):return id.replace('_',' ').title()
# Profession powers, visible class identity, resources. This is purely fictional
# game combat with no real-world tactical or weapon construction information.
CLASS=[
('titan','Titan','Titan','tank','damage','strength vitality endurance','physical','kinetic','rage stamina','massive heroic musculature or reinforced alien body, bold wide stance, heavy layered protective panels and angular impact motifs','massige Gestalt, kräftiger Stand und kantige Schutzplatten'),
('speedster','Speedster','Speedster','damage','controller','agility dexterity perception','kinetic','temporal','kinetic_charge stamina','streamlined kinetic suit with sweeping motion ridges, light unobstructed joints and original luminous speed-trail motif','stromlinienförmiger kinetischer Anzug mit leuchtenden Bewegungslinien'),
('telepath','Telepath','Telepath','controller','support','willpower intelligence charisma','psychic','arcane','psionic_energy focus','concentric psychic wave patterns around temples, luminous neural accent, expressive face and non-obstructing headpiece','konzentrische Gedankenwellen, leuchtende Akzente und sichtbare Mimik'),
('telekinetic','Telekinetic','Telekinet','controller','damage','willpower intelligence perception','telekinetic','kinetic','psionic_energy focus','small floating objects and radial force arcs around open hands, flexible costume with levitating asymmetric plates','schwebende Objekte und Telekinese-Kraftkreise um die Hände'),
('shapeshifter','Shapeshifter','Gestaltwandler','damage','tank','vitality agility willpower','toxic','physical','stamina elemental_essence','mutable organic suit with visible flowing transformation contours, varying original skin or shell patterns, no copied franchise designs','veränderlicher organischer Anzug mit fließenden Transformationskonturen'),
('pyrokinetic','Pyrokinetic','Pyrokinet','damage','controller','intelligence willpower dexterity','fire','radiation','elemental_essence focus','bright controlled ember aura around body and flame-like gold seams, heat-resistant panels, clear distinctive head silhouette','sichtbare Glutaura, goldene Flammenmuster und hitzebeständige Platten'),
('cryokinetic','Cryokinetic','Kryokinet','controller','damage','willpower intelligence perception','frost','kinetic','elemental_essence focus','translucent pale blue ice crystal flares and frosted armor contours, cold shimmering air around hands','transparente Eiskristalle und bereifte Rüstungskonturen'),
('electromancer','Electromancer','Elektromant','damage','controller','intelligence dexterity perception','electrical','energy','elemental_essence reactor_energy','branching bright electric filaments and conductive panels, unmistakable luminous arc effects around shoulders and hands','verzweigte elektrische Lichtfäden und leitfähige Platten'),
('geokinetic','Geokinetic','Geokinet','tank','controller','strength endurance willpower','physical','gravitational','elemental_essence stamina','levitating rock shards, geometric layered mineral shell or stone-contour armor and tactile rocky silhouette','schwebende Gesteinssplitter und geometrische Mineralpanzerung'),
('energy_projector','Energy Projector','Energieprojektor','damage','support','intelligence dexterity focus','energy','radiation','reactor_energy focus','radiant geometric light channels around arms and torso, focused crystalline emitter crests formed by fictional power','strahlende geometrische Lichtkanäle und kristalline Kraftmuster'),
('gravity_manipulator','Gravity Manipulator','Gravitationsmanipulator','controller','damage','willpower intelligence discipline','gravitational','telekinetic','cosmic_energy focus','distinct warped spacetime rings, floating geometric fragments, lensing outlines and asymmetrical gravity-themed costume','gekrümmte Raumzeitringe und schwebende geometrische Fragmente'),
('shieldbearer','Shieldbearer','Schildträger','tank','support','vitality endurance willpower','energy','kinetic','reactor_energy resolve','broad translucent dynamic force-field geometry, reinforced forearms, modern stylized protective suit','breite transparente Kraftfeldgeometrie und verstärkte Unterarme'),
('regenerator','Regenerator','Regenerator','healer','support','vitality willpower intelligence','energy','physical','elemental_essence stamina','soft luminous healing patterns or regenerative organic tissue glow, compassionate visage, modular supportive costume','sanfte leuchtende Heilungsmuster und unterstützende Kleidung'),
('martial_artist','Martial Artist','Kampfkünstler','damage','tank','dexterity agility strength','physical','kinetic','stamina focus','flexible individualized martial training garment, protected hand wraps, balanced posture, clear expressive head silhouette','bewegliches individuelles Trainingsgewand und geschützte Handbandagen'),
('gadgeteer','Gadgeteer','Tüftler','support','controller','intelligence dexterity perception','energy','ballistic','reactor_energy focus','asymmetric utility harness with fictional non-weapon holographic devices, modular visor frame and differentiated utility pockets','asymmetrische Tragegurte, fiktive Hologrammgeräte und Modultaschen'),
('power_armor_specialist','Power Armor Specialist','Kraftpanzer-Spezialist','tank','damage','strength intelligence endurance','kinetic','energy','reactor_energy stamina','articulated original powered armor panels, bright abstract power core, open facial area or helmet suited to anatomy','gelenkige originale Kraftpanzerung mit leuchtendem abstrakten Kern'),
('illusionist','Illusionist','Illusionist','controller','support','charisma willpower intelligence','psychic','arcane','psionic_energy arcane_power','layered translucent afterimage contours and refractive prism effects, patterned costume with distinctive original silhouette','überlagerte transparente Nachbilder und refraktive Prismeneffekte'),
('time_manipulator','Time Manipulator','Zeitmanipulator','controller','support','intelligence perception willpower','temporal','kinetic','temporal_charge focus','floating abstract clocklike rings without numbers, staggered afterimages and temporal ripple contours, sleek original costume','schwebende abstrakte Zeitringe ohne Ziffern und versetzte Nachbilder'),
('voidwalker','Voidwalker','Leerenwanderer','controller','damage','willpower agility intelligence','void','cosmic','cosmic_energy arcane_power','violet dimensional diffraction, dark angular attire with impossible luminous seams and floating geometric void fragments','violette dimensionale Lichtbrechung und schwebende Leerenfragmente'),
('biomancer','Biomancer','Biomant','healer','controller','intelligence vitality willpower','toxic','radiation','elemental_essence arcane_power','living organic armor patterns and swirling bioluminescent tendrils, visible controlled regenerative glow','lebendige organische Rüstungsmuster und biolumineszente Ranken'),
('summoner','Summoner','Beschwörer','summoner','support','willpower charisma intelligence','arcane','cosmic','arcane_power focus','original luminous portal markings and tiny fictional spirit motifs, distinct layered ritual-inspired apparel','leuchtende Portalmuster und kleine Geistermotive'),
('sonic','Sonic','Schallwirker','damage','controller','perception dexterity endurance','sonic','kinetic','kinetic_charge focus','visible concentric soundwave forms, responsive collar structure and radial ripple patterns around torso','sichtbare konzentrische Schallwellen und radiale Muster um den Rumpf'),
('power_nullifier','Power Nullifier','Kraftneutralisierer','controller','tank','willpower discipline endurance','energy','psionic','focus reactor_energy','matte null-field geometry and muted discontinuities in luminous energy around hands, grounded original armor','matte Nullfeldgeometrie und unterbrochene Energieformen'),
('mimic','Mimic','Mimik','damage','support','agility intelligence perception','energy','kinetic','focus reactor_energy','reflective geometric costume panels echoing temporary abstract power symbols, variable luminous body accents without copied costume motifs','reflektierende geometrische Kostümplatten mit wechselnden Kraftsymbolen')
]
# Normalize preferred attributes and damage/resource IDs to the authored catalog.
CLASS=[(id,en,de_,role,secondary,' '.join('discipline' if k=='focus' else k for k in attrs.split()),typ,'psychic' if typ2=='psionic' else typ2,' '.join('focus' if k=='resolve' else k for k in res.split()),visual,visual_de) for id,en,de_,role,secondary,attrs,typ,typ2,res,visual,visual_de in CLASS]
CIDS=[x[0] for x in CLASS]
dmg='physical kinetic ballistic fire frost electrical sonic toxic radiation psychic telekinetic gravitational energy cosmic arcane void temporal wind'.split()
for a,b in zip(dmg,'Physisch Kinetisch Ballistisch Feuer Frost Elektrisch Schall Gift Strahlung Psychisch Telekinetisch Gravitation Energie Kosmisch Arkan Leere Temporal Wind'.split()):
    tr(a,b);tr(a.title(),b)
# Biological identity is separate from ability origin. Seven biological
# ancestries, each with several visibly different morphological variants.
SPEC=[
('humans','Humans','Menschen',.60,'organic human biological ancestry with natural humanoid anatomy unless the separately selected power manifestation visibly transforms it; diverse adult skin, facial proportions and bodies','centered head-and-shoulders portrait showing complete face and upper torso',('physical',.03,'psychic',-.04),'willpower',[
('Human Baseline','Menschliche Grundform','natural human face and anatomy; distinct individual adult features'),
('Human Variant','Menschliche Variante','human-derived face with individual visible unique bodily traits or selected power markings'),
('Enhanced Human','Verstärkter Mensch','human-derived muscular or agile physique with visible individual anatomical details')]),
('alien_humanoids','Alien Humanoids','Außerirdische Humanoide',.13,'distinct extraterrestrial humanoid with elongated cranial silhouette, large luminous or dark reflective alien eyes and nonhuman facial ridges; preserve original alien anatomy','head-and-upper-torso portrait clearly showing cranial morphology and ears',
('radiation',.17,'toxic',-.08),'perception',[
('Prismatic Nomad','Prismatischer Nomade','slender alien humanoid with elongated cranium, huge prismatic eyes and iridescent pale blue skin, thin sensory fins'),
('Crested Frontier Kin','Kammtragende Grenzweltler','adult alien humanoid with broad visible bony forehead crest and opalescent skin, wide dark eyes'),
('Duskworld Kin','Dämmerweltler','adult alien humanoid with bioluminescent patterned dark violet skin, tall tapered ears and sweeping cheek ridges')]),
('alien_xenotypes','Alien Xenotypes','Außerirdische Xenotypen',.07,'visibly nonhuman biological alien with distinctive original anatomical appendages, no generic human facial structure, retain exact head shape and natural body form','pulled-back upper body portrait including unmistakable mandibles, fins, muzzle or tendrils as specified',
('toxic',.18,'fire',-.12),'endurance',[
('Reptilian Clade','Reptilische Abstammung','powerful reptilian being with crocodilian elongated scaly muzzle, slit-pupil eyes and visible large reptile teeth'),
('Chitin Clade','Chitin-Abstammung','insectoid alien with compound eyes, visible antennae and jointed hard chitin segments, articulated mandibles instead of human lips'),
('Deepwater Clade','Tiefsee-Abstammung','cephalopod-like elongated mantle head and visible facial tentacles, ringed eyes and smooth iridescent mottled skin'),
('Avian Clade','Vogelartige Abstammung','avian alien with curved beak, dense feathered neck, wing-like forearm plumage and expressive nonhuman eyes')]),
('artificial','Artificial Beings','Künstliche Wesen',.09,'fully artificial biological or mechanical being, exact selected mechanical, synthetic, holographic or nanotechnological anatomy visible; not ordinary human skin unless explicitly synthetic human subtype','upper torso portrait clearly displaying artificial material and structural seams without concealing identity',
('toxic',.24,'electrical',-.19),'intelligence',[
('Humanoid Android','Humanoider Android','fully mechanical humanoid with visible articulated metal face plates, synthetic optical sensors and neck servos'),
('Mechanical Automaton','Mechanischer Kampfautomat','powerful visibly nonhuman articulated mechanical chassis, fabricated optical display, massive metal pistons and armor plates'),
('Synthetic Human','Synthetischer Mensch','synthetic engineered humanoid with visible artificial seams around face and neck, luminous optic bands, synthetic skin panels distinctly marked'),
('Holographic Being','Holografisches Wesen','visibly transparent luminous holographic body with scanline fragments, floating projected geometrical shapes and no ordinary flesh'),
('Nanotechnological Lifeform','Nanotechnologische Lebensform','body composed of visible flowing silver microscopic particle patterns and articulated metallic clusters, coherent original nonhuman silhouette')]),
('cosmic_entities','Cosmic Entities','Kosmische Entitäten',.04,'original cosmological lifeform with visible nonhuman celestial material, unusual luminous structure and exact selected star, crystal, energy or dimensional morphology','pulled-back composition, entire visible luminous body silhouette and framing around floating features',
('cosmic',.20,'void',-.14),'willpower',[
('Cosmic Humanoid','Kosmischer Humanoider','humanoid celestial entity with visible starfield across translucent body and luminous facial contours'),
('Pure Energy Being','Reines Energiewesen','visibly non-solid being entirely made of luminous flowing energy lattice; no human ordinary skin or physical face, visible abstract energy core and transparent radiating structure'),
('Crystalline Lifeform','Kristalline Lebensform','body entirely composed of interlocking translucent angular crystal prisms, faceted luminous eyes and a crystalline face rather than flesh'),
('Stellar Manifestation','Sternmanifestation','body of incandescent visible stellar plasma, core star and radiating filaments, glowing material contours not ordinary human skin'),
('Dimensional Apparition','Dimensionale Erscheinung','fragmented refracting body silhouette with floating dark geometric planes and visible impossible spatial gaps and luminous edges')]),
('elemental_entities','Elemental Entities','Elementare Entitäten',.04,'living nonhuman elemental form with the exact selected substance forming the body itself; visible flowing flames, ice, water, lightning, rock or air instead of human skin','pulled-back upper body and head entirely showing distinctive elemental silhouette and constituent material',
('energy',.12,'void',-.10),'vitality',[
('Living Flame','Lebende Flamme','a body formed entirely from luminous orange red flame wisps and ember lattice, no ordinary flesh'),
('Living Frost','Lebender Frost','a crystalline ice body made from visible frost and translucent cold blue ice plates, icy facets instead of ordinary skin'),
('Living Water','Lebendes Wasser','transparent flowing body composed of water, suspended droplets and clear liquid contours; watery facial morphology'),
('Living Lightning','Lebender Blitz','body formed of vividly visible branching electrical plasma and floating arcs, no solid human skin'),
('Living Stone','Lebender Stein','heavy body entirely composed of articulated jagged stone and mineral plates, visible rock fissures and gemstone eyes'),
('Wind Manifestation','Windmanifestation','visible airy translucent body silhouette formed from swirling atmospheric currents, dust-like wisps and cloud-like contours, no material skin')]),
('divine_kin','Divine Kin','Göttliche Abstammung',.03,'original mythic divine-descended humanoid or creature with distinctive celestial lineage marks and luminous eyes, retain selected natural and supernatural anatomy','head-and-upper-body with adequate space for luminous halos, horns or other distinctive appendages',
('arcane',.17,'void',-.09),'charisma',[
('Radiant Kin','Strahlende Abstammung','humanoid divine descendant with luminous sigil-like skin patterns and floating geometric halo, extraordinary eyes'),
('Celestial Winged Kin','Himmlisch geflügelte Abstammung','divine descendant with visible feathered wing roots and luminous wing plumage, radiant eyes, distinctive original face'),
('Crowned Kin','Gekrönte Abstammung','divine descendant with ornate natural crownlike horns, luminous layered eye coloring and unmistakable supernatural markings')])]
sids=[x[0] for x in SPEC]
# Each primary biological ancestry supports any power origin for which its
# morphology is plausible. Origins define compatible classes and not alignment.
# Group appearance variations are explicitly visible English morphology phrases.
ORIGINS=[
('mutants','Mutants','Mutanten','Born with genetically inherited extraordinary powers.','Mit angeborenen genetisch vererbten Kräften geboren.','genetic mutation phenotype, emphasize visible mutation when specified and retain baseline biology', ['humans','alien_humanoids','alien_xenotypes','divine_kin'],[0,1,2,3,4,5,6,7,8,9,10,11,12,13,16,19,21,22,23],'vitality','toxic',.10,'radiation',-.07,[
'Subtle mutation: baseline biological facial anatomy, faint unusual luminous iris rings','Visible genetic changes: pronounced original facial ridges or organic mutation patterns on body','Bioluminescent mutation: bright organic glowing patterns and cells on body','Monstrous mutation: pronounced enlarged nonhuman skeletal ridges and organic armor contours, no generic human disguise','Crystalline mutation: visible mineral crystal growths emerging from shoulders and head, preserve baseline species morphology']),
('technologists','Technologists','Technologen','Power through extraordinary fictional engineering and self-designed technology.','Kräfte aus außergewöhnlicher fiktiver Technik und selbst entworfener Technologie.','visible engineered technology and modular original costume, not inherited biological alteration', ['humans','alien_humanoids','alien_xenotypes','artificial','divine_kin'],[0,1,5,6,7,8,9,10,11,12,13,14,15,16,17,21,22,23],'intelligence','energy',.10,'electrical',-.08,[
'Visible external modular fictional technology harness with geometric interfaces','Original advanced suit with luminous fabricated panels and distinct engineered helmet or visor','Conspicuous cybernetic face or limb seams compatible with actual species','Visible quantum-themed abstract nodes in original costume']),
('cosmic_beings','Cosmic Beings','Kosmische Wesen','Power connected to stars, large cosmic phenomena or extradimensional energy.','Kräfte aus Sternen, kosmischen Phänomenen oder extradimensionaler Energie.','visible cosmological force material or aura, clear distinct actual body morphology', ['humans','alien_humanoids','alien_xenotypes','cosmic_entities','elemental_entities','divine_kin'],[0,1,2,3,5,6,7,8,9,10,11,12,16,17,18,20,21,22,23],'willpower','cosmic',.15,'void',-.10,[
'Cosmic manifestation: visible starfield-like flowing patterns across compatible body','Luminous crystalline power shards and orbiting geometric fragments','Pure energy manifestation partially overlapping the baseline species, bright transparent energy projections','Stellar halo and visibly radiating filament structures','Spatially refracting dimensional outline, floating impossible geometric fragments']),
('vigilantes','Vigilantes','Vigilanten','Extraordinary training, discipline and equipment without innate superpowers.','Außergewöhnliches Training, Disziplin und Ausrüstung ohne angeborene Superkräfte.','no supernatural body transformation from this origin; practical individualized original attire and trained posture', ['humans','alien_humanoids'],[11,13,14,15,21,22],'discipline','physical',.06,'cosmic',-.06,[
'Practical original tactical attire and individual insignia; no innate supernatural effects','Layered street-level vigilante clothing and compact fictional non-weapon utility equipment','Athletic original protective garment, mask or no mask as individually specified']),
('mystics','Mystics','Mystiker','Power learned through rituals, arcane study or unique supernatural relics.','Erlernte Kräfte durch Rituale, Arkanstudium oder einzigartige übernatürliche Relikte.','original visible arcane symbols, luminous floating sigil motifs, occult clothing that respects anatomy', ['humans','alien_humanoids','alien_xenotypes','artificial','cosmic_entities','elemental_entities','divine_kin'],[2,3,4,5,6,7,8,9,10,11,12,16,17,18,19,20,22,23],'willpower','arcane',.13,'sonic',-.07,[
'Original luminous arcane rings around hands and costume, visibly magical force','Glowing antique relic focus and flowing original mystic garment','Spectral luminous chains and original sigil geometry, distinct from existing franchises']),
('artificial_lifeforms','Artificial Lifeforms','Künstliche Lebensformen','Power derived from manufactured or projected synthetic existence.','Kräfte aus künstlich erschaffener oder projizierter Existenz.','explicitly artificial visible manufacturing or projected body structures, display actual subtype material rather than flesh', ['artificial','cosmic_entities'],[0,1,2,3,4,5,6,7,9,10,11,12,13,14,15,16,17,18,21,22,23],'intelligence','toxic',.17,'electrical',-.13,[
'Exposed mechanical seams and distinct optical sensors on the compatible artificial material','Visibly active synthetic interface patterns with luminous structured body geometry','Visible modular fabrication plates or projected artificial lattice appropriate to the actual body','Flowing manufactured nanite-like particle accents on the body']),
('experiments','Experiments','Experimente','Power awakened through a transformative fictional research incident.','Kräfte durch ein veränderndes fiktives Forschungsereignis erwacht.','visible specific marks of transformation or altered physical traits, original science-fiction superhero designs', ['humans','alien_humanoids','alien_xenotypes','artificial'],[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,19,21,22,23],'endurance','radiation',.12,'psychic',-.09,[
'Unusual luminous altered bio-markings and visible changes in skin or shell','Visible engineered enhancement seams or transformed organic patches','Pronounced altered physiology with original force patterns suggesting fictional laboratory incident','Visible unstable geometric energy shimmer from unusual research origin']),
('extraterrestrials','Extraterrestrials','Außerirdische','Powers derived from biology and adaptation of extraterrestrial civilizations.','Kräfte aus Biologie und Anpassung außerirdischer Zivilisationen.','retain fully distinctive non-Earth anatomy, original extraterrestrial coloration and power expression', ['alien_humanoids','alien_xenotypes'],[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,18,19,20,21,22,23],'perception','radiation',.12,'toxic',-.08,[
'Distinct biological power marks and original extraterrestrial ornament','Visible alien adaptive structures around shoulders or head, with baseline species anatomy intact','Original alien sensory field accent and unusual luminous organic patterns']),
('divine_descendants','Divine Descendants','Göttliche Nachkommen','Power inherited through mythic divine lineages and ancient bonds.','Kräfte aus mythisch-göttlichen Linien und alten Bindungen.','radiant celestial markings and mystical aura, distinct divine power without changing assigned biology', ['humans','alien_humanoids','cosmic_entities','elemental_entities','divine_kin'],[0,1,2,3,5,6,7,8,9,10,11,12,13,16,17,18,20,21,22],'charisma','arcane',.12,'void',-.08,[
'Radiant geometric halo and visible luminous ancestral markings','Original mythic protective ornaments and distinct divine energy veins','Ancient celestial wing-like luminous energy plume around compatible body']),
('elemental_avatars','Elemental Avatars','Elementaravatare','Power through embodiment of natural elements.','Kräfte durch Verkörperung natürlicher Elemente.','show selected element as visible constituent or luminous manifestation suited to actual biology', ['humans','alien_humanoids','alien_xenotypes','cosmic_entities','elemental_entities','divine_kin'],[0,1,3,4,5,6,7,8,9,10,11,12,16,19,20,21,22,23],'vitality','energy',.10,'void',-.08,[
'Visible controlled flame or ember manifestation forming glowing armor-like accents or body material','Distinct frosted crystal or ice manifestation attached to actual body','Visible flowing water-like luminous projections and transparent droplets','Branching electrical arc manifestation around the body','Floating stone fragment manifestation and mineral contours','Visible swirling wind-like currents and atmospheric wisps shaping actual silhouette']),
('psionic_awakened','Psionic Awakened','Psionisch Erwachte','Power awakened through extraordinary mental resonance.','Kräfte erwacht durch außergewöhnliche mentale Resonanz.','visible psychic concentric wave patterns and levitating fragments, preserve actual biology', ['humans','alien_humanoids','alien_xenotypes','artificial','cosmic_entities','divine_kin'],[1,2,3,4,9,10,11,12,13,16,17,18,19,20,21,22,23],'willpower','psychic',.14,'sonic',-.10,[
'Clearly visible mental resonance waveforms around temples or compatible sensory organ','Floating geometric fragments responding to psychic resonance, bright purple wave arcs','Translucent psychic afterimage projections and luminous focus geometry']),
('symbiotic_hosts','Symbiotic Hosts','Symbiotische Wirte','Power derived from living in a reciprocal or volatile bond with an original foreign organism.','Kräfte aus wechselseitigem oder volatilem Bund mit einem fremden Organismus.','visibly distinct original organic symbiotic texture or appendages, not an ordinary suit or a copied monster costume', ['humans','alien_humanoids','alien_xenotypes','artificial','cosmic_entities','divine_kin'],[0,1,2,3,4,5,6,7,8,9,11,12,13,16,19,20,21,22,23],'vitality','toxic',.13,'fire',-.11,[
'Partially visible symbiotic interface: organic filaments and distinct living organism textures on body','Full organic armor with layered original biological plates, unusual textures and glowing web-like channels','Visible altered foreign anatomy with distinctive organic appendages while retaining baseline species','Temporary symbiotic projection surrounding the host: visible separate bioluminescent organism contours'])]
# Separate alignment and organization; no mandatory morality restrictions.
GOV=[
('aegis_initiative','Aegis Initiative','Aegis-Initiative','International civic protection network formed after the Meridian sky event, chartered to preserve civilian safety and independent oversight.','Internationales Schutznetz nach dem Meridian-Himmelsereignis mit bürgerlicher Aufsicht.','#59c4ff','a cyan angular shield enclosing an abstract open sun','defense'),
('nightwatch','Nightwatch','Nachtwacht','Independent neighborhood protectors and quiet rescue volunteers sharing evidence without a central commander.','Unabhängige Stadtviertelbeschützer und Rettungshelfer ohne zentrale Führung.','#7886ce','a midnight-blue lantern inside a crescent ring','initiative'),
('horizon_institute','Horizon Institute','Horizont-Institut','A scientific consortium committed to understanding powers and restoring those harmed by unstable phenomena.','Wissenschaftskonsortium zur Forschung an Kräften und Hilfe bei instabilen Phänomenen.','#77ddd1','a turquoise geometric horizon over an orbital triangle','status_accuracy'),
('ascendant_order','Ascendant Order','Ascendant-Orden','Influential political community seeking representation for empowered citizens; divided between diplomacy and autonomy.','Politisch einflussreiche Gemeinschaft mit Spannungen zwischen Diplomatie und Autonomie.','#d7ad64','gold rising geometric three-point crest with an open center','attack'),
('obsidian_assembly','Obsidian Assembly','Obsidian-Versammlung','A network of ambitious superpowered rivals pursuing their own interests through alliances, intrigue and uneasy bargains.','Netz ehrgeiziger Rivalen mit eigenen Interessen, Bündnissen und fragilen Abkommen.','#ad6bd5','violet fractured obsidian hexagon with branching luminous veins','crit'),
('project_chimera','Project Chimera','Projekt Chimäre','A secretive research organization split by its history of unethical experiments and reform-minded scientists seeking accountability.','Geheime Forschungsorganisation zwischen problematischer Vergangenheit und reformwilligen Wissenschaftlern.','#ef7f83','an abstract crimson double helix framed by a silver circle','status_resistance'),
('omega_directorate','Omega Directorate','Omega-Direktorat','A government agency monitoring extraordinary threats and emergency responses, challenged by civil rights and secrecy.','Regierungsbehörde für außergewöhnliche Bedrohungen, im Spannungsfeld von Bürgerrechten und Geheimhaltung.','#9badbf','silver segmented ring around a blue hexagonal eye motif','accuracy'),
('astral_covenant','Astral Covenant','Astralbund','A federation of cosmic travelers and local allies monitoring stellar disruptions and dimensional passages.','Föderation kosmischer Reisender und lokaler Verbündeter zur Beobachtung stellarer Störungen.','#b99cf7','three violet stars orbiting an uneven crystal circle','resistance'),
('arcane_circle','Arcane Circle','Arkaner Zirkel','Independent mystics and historians safeguarding forgotten pacts and recording anomalies without monopolizing magic.','Unabhängige Mystiker und Historiker bewahren vergessene Pakte und kartieren Anomalien.','#c5a5df','an original violet prism framed by concentric magical glyph motifs','status_accuracy'),
('iron_syndicate','Iron Syndicate','Eisensyndikat','Technological underworld trading fictional discoveries and political leverage, with competing agendas for independence.','Technologisches Unterweltnetz mit konkurrierenden Plänen für Unabhängigkeit.','#e08f6a','copper gear-like arc around a red asymmetric triangle','evasion')]
# Existing deterministic origin aliases handled by identity_rules; civil names
# arise locally from ancestry pools, not the LLM or the organization.
human=json.loads((ROOT/'modules/underworld-dynasty/names/names.json').read_text())
epithets=['Pulseweaver','Riftward','Asterline','Vault Echo','Meridian Pulse','Gleam Vector','Silver Current','Quillflare','Prism Warden','Dawncoil','Night Meridian','Echo Meridian','Storm Thread','Frost Circuit','Quiet Aster','Bright Vector']
pools={'humans':{**{k:v for k,v in human.items() if isinstance(v,list)},'first_nonbinary':human['first'],'alias':epithets,'naming_convention':'Locally selected diverse modern civil given name and surname, independent of superpower origin or alignment.'}}
parts={
'alien_humanoids':('Vae Sey Ael Thae Iri Elya Rhi Orea Neya Seli','la na ya ria thi ael lys ne ra ri','lith rith vair thal sen vyr aeth vael raan thel','Vhor Vael Rhe Seli Aeth Iri Oryn Mir Vey Nahl','is ryn vel ath el an or iel ain eth'),
'alien_xenotypes':("Xik Kri Thri Zhek Xal Chri Tsek Vek Skri Krik","'Thi 'Xa 'Kri 'Zen 'Tal 'Xha 'Zin 'Rik 'Chil 'Xyl","'Thal 'Zeth 'Khex 'Zor 'Tzai 'Vik 'Xek 'Tyr 'Xor 'Rhex","Xek Chik Threx Xil Vrix Tzik Kheth Zhel Xyr Trik","'Tal 'Xan 'Zeth 'Kai 'Rin 'Qel 'Rax 'Thri 'Krith 'Zai"),
'cosmic_entities':('Xel Iona Aen Lux Vio Ori Hel Eon Eyr Cael','ora aria ia elle yne ara iah aya eri eia','or ion ium xel ae lum eon lyr il oth','Lux Ion Nova Quar Prism Pulse Helio Lumen Aster Radi','-04 -07 -13 -18 -21 -34 -55 -71 -83 -99'),
'elemental_entities':('Oru Tha Myr Ero Ura Luma Brio Vira Fera Soma','una ala ula ora era ila ama ula ia ena','un os orn um il on ost oor ys ir','Thalos Spora Myce Moss Oru Luma Heli Fera Root Droma','spark lum loom bloom storm root gale thall node veil'),
'divine_kin':('Sere Aeli Iri Vae Elya Sia Mira Aira Lua Neri','lia ia lina ell ae riel aya nia aria is','elian rion ius lyr aen ail oriel el ion ex','Seir Cloud Sky Aeri Gossa Vae Lume Soli Nira Teya','wing vale song veil stral sail ray wind spun fall')}
def fuse(a,b):return a+b if b.startswith(('-',"'")) else a+(b[1:] if a[-1].lower()==b[0].lower() and len(b)>1 else b)
for id,args in parts.items():
    stems,fem,mas,sur,ends=[x.split() for x in args]
    ff=list(dict.fromkeys(fuse(a,b) for a,b in product(stems,fem)));mm=list(dict.fromkeys(fuse(a,b) for a,b in product(stems,mas)));last=list(dict.fromkeys(fuse(a,b) for a,b in product(sur,ends)))
    pools[id]={'first':list(dict.fromkeys(ff+mm)),'first_female':ff,'first_male':mm,'first_nonbinary':list(dict.fromkeys(ff+mm)),'last':last,'alias':epithets,'naming_convention':'Original locally composed ancestry-specific given name and lineage/register. Preserve assigned civil names; distinct hero alias reflects powers.'}
pools['artificial']={'first':[f'{prefix}-{n:03}' for prefix,n in product(['ARX','PRM','LUX','TAL','SBL','HZN','QRM','VEX','MTR','ORBX'],range(101,125))], 'last':['Aster','Meridian','Lattice','Relay','Argent','Cobalt','Array','Spectrum','Opal','Verity','Cipher','Vector','Zenith','Calibrator','Helix','Haven','Horizon','Tessellate','Copper','Ion','Signal','Quill','Fulcrum','Kinetic','Prism','Glass'],'alias':epithets,'naming_convention':'Artificial chassis civil registry or callsign; retain the exact registry code and name surname.'}
po=pools['humans']
out('names/names.json',{'pool_policy':'strict',**{k:v for k,v in po.items() if k!='naming_convention'},'pools':pools,'alias_policy':'deterministic','alias_probability':1})
# Shared appearance fields with individualized superhero variety. Power
# manifestation is a weighted group-derived phrase (see per-origin definitions).
appearance=orig('content/appearance.json')
appearance.update(origin=rows('Meridian City','Halcyon Harbor','Vesper District','Aurora Arcology','Cinderfall','Horizon Heights','Null Valley','Orchid Station','Astral Reach','Cobalt Island'),
 body_build=rows('slender','athletic','broad shoulders','sturdy','stocky','lithe','tall','compact','powerfully built'),
 skin=rows('very fair skin','fair skin','olive skin','warm brown skin','deep brown skin','dark ebony skin','pale freckled skin','copper brown skin'),
 eye_color=rows('blue','gray','green','hazel','brown','dark brown','amber'),eye_shape=rows('rounded eyes','almond eyes','deep-set eyes','wide-set eyes'),
 face=rows('round face','angular jaw','broad face','oval face','high cheekbones','long face','square jaw'),
 hair_color=rows('black','dark brown','auburn','blond','silver-gray','chestnut','light brown','bright teal','violet'),hair_texture=rows('straight','wavy','curly','coily','braided','natural texture'),
 hair_length=rows('cropped','shoulder-length','long','medium','shaved'),hairstyle=rows('loose wind-tossed hair','tied-back hair','short waves','braids','cropped natural hair','tangled curls','shorn head'),
 eyebrows=rows('thick eyebrows','thin eyebrows','arched eyebrows','straight eyebrows'),facial_hair=rows('clean shaven','short beard','long braided beard','moustache','stubble','full beard','none'),
 freckles=rows('light freckles','heavy freckles','none'),scar=rows('none','none','none','fine healed cheek scar','weathered eyebrow scar','small healed chin scar'),
 tattoo=rows('none','none','individual abstract geometric tattoo','small personal sigil tattoo'),piercing=rows('none','small ear ring','silver hoop','none'),
 headwear=rows('no mask or helmet','original simple half face mask','sleek open helmet','original hood with face unobstructed','bareheaded','small decorative headpiece'),
 clothes=rows('individualized tactical layered protective clothing','original asymmetrical superhero costume','modern reinforced textile hero jacket','loose flexible training costume','fitted athletic costume with abstract geometric details','angular layered protective coat','ornamental cosmic or ritual-inspired apparel','utilitarian armored suit'),
 armor_style=rows('reinforced flexible textile panels','geometric lightweight plated protection','modular layered composite panels','none'),
 accessory=rows('personal abstract emblem','small wearable holographic device','geometric pendant','colored belt accent','compact fictional utility equipment','none'),
 ornament=rows('original geometric pin','small silver earrings','abstract symbolic necklace','colored sash motif','none'),
 cultural_symbol=rows('unmarked original geometric emblem','small star-shaped abstract symbol','original abstract insignia','simple unmarked buckle'),
 facial_expression=rows('calm expression','resolved gaze','warm smile','focused gaze','curious expression','defiant gaze','thoughtful expression','grim concentrated expression'),
 training_background=rows('independent academy','civic rescue volunteer','technical research institute','masked mentor','self-directed study','community defense collective','alien lineage tradition','mystical study'),
 motivation=rows('protect vulnerable people','discover the truth about a strange event','build a free future for empowered people','recover a lost memory','find a place in society','make an independent alliance','expose an old injustice','understand an unknown power','resolve a dangerous rivalry'),
 personality=rows('curious','pragmatic','reserved','hopeful','loyal','thoughtful','resourceful','skeptical','patient','protective','witty','fearless','quiet','diplomatic','ambitious','secretive'),
 body_material=rows('organic skin'),earrings=rows('none','single silver hoop','paired silver hoops','none'),eye_patch=rows('none'),elemental_aura=rows('none'),
 faith=rows('secular philosophy','old mythic custom','cosmic contemplation'),magic_affinity=rows('none'),
 power_manifestation=rows('individually visible original power manifestation, matched to actual origin and class'))
profiles={};factions={};sets={};rules=[];synergies=[]
omit_nonhuman=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear']
species_colors=['#a9bacc','#6ad9e3','#e5ad69','#a0bfd4','#a99aff','#81d2b2','#dabd77']
species_stats=['accuracy','status_accuracy','resistance','defense','status_resistance','initiative','crit']
for i,(id,name,ger,weight,anatomy,composition,res,stat,variants) in enumerate(SPEC):
    strong,rs,weak,rw=res
    cs=[c for c in CIDS if any(id in origin[6] and CIDS.index(c) in origin[7] for origin in ORIGINS)]
    p={'name':tr(name,ger),'species':id,'name_pool':id,'allowed_classes':cs,'actual_age_max':100 if id=='humans' else 500,
       'portrait_hint':anatomy,'description':anatomy,'resistances':{strong:rs,weak:rw},'status_resistances':{},
       'appearance':{},'subtypes':[],'attribute_bonus':{stat:1},'growth_bonus':{stat:.018}}
    if id=='humans':p['attribute_bonus']={};p['growth_bonus']={}
    if id in ['alien_xenotypes','artificial','cosmic_entities','elemental_entities']:
        p['appearance'].update({k:rows('none') for k in omit_nonhuman if k in appearance})
        p['appearance'].update(body_material=rows('exact selected distinctive biological or artificial body material'),headwear=rows('no obstructing headwear'))
    if id in ['artificial','cosmic_entities','elemental_entities']:
        p['nonbiological']=True;p['portrait_pool_genderless']=True
    if id in ['alien_xenotypes','artificial','cosmic_entities','elemental_entities','divine_kin']:p.update(portrait_pool_subtypes=True,portrait_pool_legacy=False)
    if id=='artificial':p['status_resistances']={'poisoned':.25,'bleeding':.20,'ionized':-.14,'power_suppression':-.07}
    if id=='cosmic_entities':p['status_resistances']={'bleeding':.25,'radiated':.16,'mind_disrupted':-.07}
    p['visual']={'anatomy':anatomy,'composition':composition,'nonhumanoid':id in ['alien_xenotypes','artificial','cosmic_entities','elemental_entities'],'genderless':id in ['artificial','cosmic_entities','elemental_entities'],
        'omit_traits':omit_nonhuman if id in ['alien_xenotypes','artificial','cosmic_entities','elemental_entities'] else [],
        'clothing':'original varied modern superhero costume adapted to chosen power and anatomy; masks and capes only where individually specified, no intentionally copied franchise costumes or logos',
        'environment':'original alternate modern world, city skyline or context-specific power arena; retain specific anatomy independent of background',
        'lighting':'dramatic directional light with clear readable anatomical silhouette'}
    for k,(sub,en,visual) in enumerate(variants):
        sid=id+'_'+slug(sub);form1=visual;form2=visual+'; field-ready original costume adapted to exact anatomical features'
        p['subtypes'].append({'id':sid,'name':tr(sub,en),'weight':2 if k>2 else 3,'forms':rows(form1,form2),
            'traits':tr(visual,en+': charakteristische Gestalt und sichtbare Merkmale.'),'portrait_hint':visual,
            'visual':{'anatomy':visual,'details':'visible traits of '+sub.lower()},'form_visuals':{form1:{'anatomy':visual},form2:{'anatomy':visual,'clothing':'individualized original field outfit that leaves exact selected anatomy visible'}},
            'appearance':{},'resistances':{} if id=='humans' else {strong:[0,.015,-.015][k%3]},'attribute_bonus':{} if id=='humans' else {['perception','endurance','agility'][k%3]:1},
            'growth_bonus':{} if id=='humans' else {['perception','endurance','agility'][k%3]:.01}})
        tr(form2,en+': charakteristische Gestalt im individuellen Einsatzkostüm')
    profiles[id]=p
    factions[id]={'id':id,'name':name,'description':anatomy,'theme':name+' biological lineage','color':species_colors[i],'bonus_stat':species_stats[i],'bonus_two':.018,'bonus_three':.027,'bonus_four':.037,'bonus_five':.047,
       'set_id':'faction_'+id,'set_name':name+' Lineage','name_pool':id,'icon_prompt':'One original abstract superhero lineage crest representing '+anatomy+', centered metallic enamel medallion on neutral medium gray, no text'}
    sets['faction_'+id]={'name':tr(name+' Lineage',ger+'-Abstammung'),'theme':name+' biology and morphology','bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},'boss_only':True,'faction_only':True,'faction_id':id}
    rules.append({'target':'class','when':{'faction':[id]},'allow':cs,'weights':{c:1 for c in cs}})
origin_members=[]
origin_stats=['status_accuracy','accuracy','attack','initiative','status_resistance','defense','resistance','evasion','healing','attack','status_accuracy','defense']
for i,(id,name,ger,desc,descde,visual,sp,cl_indexes,attr,dt,res,weak,weakness,forms) in enumerate(ORIGINS):
    tr(name,ger);tr(desc,descde)
    # Biological species restriction remains compatible with several distinct
    # origin histories, while classes are limited by actual power expression.
    origin_members.append({'id':id,'name':name,'description':desc,'color':species_colors[i%len(species_colors)],'weight':2 if id in ['mutants','technologists','vigilantes','experiments'] else 1,
        'species':sp,'classes':[CIDS[k] for k in cl_indexes],'visual':visual,'appearance':{'power_manifestation':rows(*(f+'; this power expression surrounds or enhances the exact separately specified unchanging biological form' for f in forms))},
        'attribute_bonus':{attr:1},'growth_bonus':{attr:.018},'resistances':{dt:res,weak:weakness},'passives':['as_origin_'+id],
        'icon_prompt':'One original abstract superhero power-source geometric emblem for '+name+': '+visual+', vivid readable silhouette, centered on neutral medium gray'})
    stat=origin_stats[i]
    synergies.append({'id':'as_origin_synergy_'+id,'name':tr(name+' Resonance',ger+'-Resonanz'),'description':tr('Two or more members of '+name+' coordinate their source of power.','Mindestens zwei Mitglieder der '+ger+' verbinden ihren Kräfteursprung.'),'groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'power_origin':{'members':{id:2}}},'effects':[{'type':'stat','stat':stat,'power':.022}]})
alignment_groups=[]
for id,name,ger,desc,descde,color in [
    ('hero','Hero','Held','Seeks to protect others and acts primarily altruistically.','Schützt andere und handelt überwiegend altruistisch.','#67d4ff'),
    ('antihero','Antihero','Antiheld','May pursue helpful goals but favors uncertain methods or independent judgment.','Verfolgt möglicherweise gute Ziele, aber mit fragwürdigen Methoden oder unabhängigem Urteil.','#af8aca'),
    ('neutral','Neutral','Neutral','Follows individual ambitions and obligations independent of conventional roles.','Verfolgt individuelle Ziele und Verpflichtungen unabhängig von üblichen Rollen.','#b1bec8'),
    ('villain','Villain','Schurke','Frequently places individual ambitions ahead of civic welfare.','Stellt häufig eigene Ambitionen über öffentliches Wohlergehen.','#e17c8c')]:
    alignment_groups.append({'id':id,'name':tr(name,ger),'description':tr(desc,descde),'color':color,'weight':1,'icon_prompt':'Original geometric civic-alignment badge using '+color+' accent, centered neutral gray'})
power_members=[];reputation={}
for i,(gid,name,ger,desc,descde,color,symbol,stat) in enumerate(GOV):
    tr(name,ger);tr(desc,descde);set_id='power_'+gid;set_name=tr(name+' Issue',ger+'-Ausrüstung')
    theme=symbol+' within a distinct original fictional badge'
    power_members.append({'id':gid,'name':name,'description':desc,'color':color,'weight':1,'appearance':{'cultural_symbol':rows(symbol,'small '+symbol,'individual original emblem independent of organization')},
        'icon_prompt':'One distinctive original superhero organization crest: '+theme+', isolated centered on neutral medium gray, no letters'})
    reputation[gid]={'id':gid,'name':name,'description':desc,'theme':theme,'color':color,'bonus_stat':stat,'bonus_two':.023,'bonus_three':.023,'bonus_four':.023,'bonus_five':.023,'set_id':set_id,'set_name':set_name,
        'icon_prompt':'One distinctive original superhero organization crest: '+theme+', isolated centered on neutral medium gray'}
    synergies.append({'id':'as_org_'+gid,'name':tr(name+' Accord',ger+'-Abkommen'),'description':tr('Two or more members of '+name+' coordinate their team.','Mindestens zwei Mitglieder von '+ger+' koordinieren ihr Team.'),'groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'organization':{'members':{gid:2}}},'effects':[{'type':'stat','stat':stat,'power':.023}]})
grouping=[{'id':'power_origin','name':tr('Power Origin','Kräfteursprung'),'members':origin_members},{'id':'alignment','name':tr('Alignment','Gesinnung'),'members':alignment_groups},{'id':'organization','name':tr('Organization','Organisation'),'members':power_members}]
for i,(a,b,stat) in enumerate([('pyrokinetic','sonic','attack'),('telepath','illusionist','status_accuracy'),('shieldbearer','regenerator','defense'),('gadgeteer','power_armor_specialist','accuracy'),('gravity_manipulator','energy_projector','status_accuracy'),('speedster','time_manipulator','initiative'),('geokinetic','titan','defense'),('biomancer','summoner','healing'),('voidwalker','power_nullifier','status_resistance'),('martial_artist','mimic','crit'),('cryokinetic','electromancer','attack'),('telekinetic','shapeshifter','evasion')]):
    na=next(c[1] for c in CLASS if c[0]==a);nb=next(c[1] for c in CLASS if c[0]==b);ga=next(c[2] for c in CLASS if c[0]==a);gb=next(c[2] for c in CLASS if c[0]==b)
    synergies.append({'id':f'as_class_synergy_{i}','name':tr(f'{na} / {nb} Link',f'{ga} / {gb}-Verbindung'),'description':tr('Two complementary specialists share a bounded combat bonus.','Zwei einander ergänzende Spezialisten erhalten einen begrenzten Kampfbonus.'),'groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.026}]})
# Mixed alignment synergy supports varied teams rather than punishing them.
synergies.append({'id':'as_rival_alliance','name':tr('Uneasy Alliance','Unruhige Allianz'),'description':tr('Three different alignments coordinate their contrasting viewpoints.','Drei verschiedene Gesinnungen bringen ihre unterschiedlichen Perspektiven zusammen.'),'groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'alignment':{'distinct':3}},'effects':[{'type':'stat','stat':'initiative','power':.018}]})
factions_doc=orig('content/factions.json');factions_doc.update(factions=factions,sets=sets,weights={s[0]:s[3]*100 for s in SPEC},label='Species',label_plural='Species',group_label='Species',reputation_dimension='organization',reputation_factions=reputation,tiers=[[0,'Outsider'],[15,'Contact'],[50,'Affiliate'],[120,'Operative'],[250,'Representative'],[450,'Luminary']],shop_supplies={'id':'supplies','name':'Organization Supply Cache','tier':1,'cost':4,'kind':'materials','materials':{'components':6,'alloy':1,'cores':1}})
classes=[]
for id,name,ger,role,second,pref,typ,typ2,res,visual,visual_de in CLASS:
    tr(name,ger)
    title=name+' Discipline'
    tr(title,ger+'-Disziplin')
    desc=tr(name+' specializes in '+visual+'.',ger+' spezialisiert sich auf '+visual_de+'.')
    role_label={'tank':'Tank','controller':'Control','support':'Support','damage':'Damage','healer':'Healer','burst_damage':'Burst Damage','summoner':'Summoner'}[role]
    classes.append(dict(id=id,name=name,role=role,secondary_role=second,role_label=role_label,description=desc,
        preferred=pref.split(),tags=[typ,typ2,role,'superpower' if id not in ['martial_artist','gadgeteer','power_armor_specialist'] else 'technique'],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ['support','summoner'] else 'damage','defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'],
        icon='target',portrait_hint=visual,icon_prompt='A single centered modern original superhero symbol representing '+visual+'; neutral medium gray, no lettering.',
        gear_recommendation=visual,resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))
out('content/species.json',profiles)
out('content/factions.json',factions_doc)
out('content/classes.json',classes)
out('content/appearance.json',appearance)
out('content/compatibility.json',{'version':1,'rules':rules})
out('content/groupings.json',grouping)
out('content/synergies.json',synergies)
out('content/damage_types.json',dmg)
out('content/mastery.json',{c['id']:c['mastery'] for c in classes})
STATUS=[
('burning','Burning','Brennend','negative','fire',{},.036,0,2,{}),
('frozen','Frozen','Gefroren','negative','frost',{'initiative':-.25,'evasion':-.10},0,0,1,{'stun':True}),
('shocked','Shock','Stromschock','negative','electrical',{'accuracy':-.15},.020,0,1,{}),
('poisoned','Toxic Exposure','Toxinbelastung','negative','toxic',{},.029,0,2,{}),
('bleeding','Physical Trauma','Physische Belastung','negative','physical',{},.025,0,2,{}),
('silenced','Silenced','Verstummt','negative','psychic',{},0,0,1,{'silence':True}),
('rooted','Anchored','Verankert','negative','gravitational',{'initiative':-.20,'evasion':-.14},0,0,1,{}),
('feared','Terrified','Verängstigt','negative','psychic',{'attack':-.15,'accuracy':-.10},0,0,1,{}),
('blinded','Flare Blindness','Blendung','negative','energy',{'accuracy':-.23},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','physical',{'attack':-.18},0,0,1,{}),
('regenerating','Regenerating','Regenerierend','positive','energy',{},0,.036,1,{}),
('shielded','Shielded','Geschützt','positive','energy',{'damage_taken':-.12},0,0,1,{}),
('inspired','Inspired','Inspiriert','positive','physical',{'attack':.10,'accuracy':.08},0,0,1,{}),
('empowered','Empowered','Gestärkt','positive','energy',{'attack':.18},0,0,1,{}),
('enraged','Rage Surge','Wutschub','positive','kinetic',{'attack':.22,'defense':-.15},0,0,1,{}),
('blessed','Astral Protection','Astraler Schutz','positive','arcane',{'status_resistance':.14,'defense':.10},0,0,1,{}),
('corrupted','Corrupted','Korrumpiert','negative','void',{'defense':-.12},.022,0,1,{}),
('mana_drain','Charge Depletion','Ladungsverlust','negative','energy',{'attack':-.10,'status_accuracy':-.12},0,0,1,{}),
('spell_vulnerability','Power Vulnerability','Kraftverwundbarkeit','negative','arcane',{'damage_taken':.18},0,0,1,{}),
('stunned','Disoriented','Desorientiert','negative','physical',{},0,0,1,{'stun':True}),
('exposed','Armor Gap','Panzerlücke','negative','physical',{'defense':-.20},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','frost',{'initiative':-.22},0,0,1,{}),
('temporary_immunity','Dampening Ward','Dämpfungsschutz','positive','energy',{},0,0,1,{'immunity':True}),
('counterattack','Reactive Guard','Reaktive Wache','positive','kinetic',{},0,0,1,{'counter':True}),
('guarded','Guarded','Gedeckt','positive','physical',{'defense':.18},0,0,1,{}),
('haste','Reflex Boost','Reflexschub','positive','temporal',{'initiative':.22},0,0,1,{}),
('focused','Perfect Focus','Perfekter Fokus','positive','psychic',{'accuracy':.16,'crit':.07},0,0,1,{}),
('marked','Target Marked','Ziel markiert','negative','energy',{'damage_taken':.15},0,0,1,{}),
('warded','Warded','Abgeschirmt','positive','arcane',{'status_resistance':.18},0,0,1,{}),
('fortified','Fortified','Verstärkt','positive','physical',{'defense':.23},0,0,1,{}),
('disarmed','Disarmed','Entwaffnet','negative','physical',{},0,0,1,{'disarm':True}),
('cursed','Hexed','Verhext','negative','arcane',{'status_resistance':-.12,'attack':-.09},0,0,1,{}),
('power_suppression','Power Suppression','Kraftunterdrückung','negative','energy',{'status_accuracy':-.08},0,0,1,{'suppress_tags':['superpower']}),
('accelerated','Accelerated','Beschleunigt','positive','temporal',{'initiative':.24,'evasion':.05},0,0,1,{}),
('temporal_lock','Temporal Lock','Zeitsperre','negative','temporal',{'initiative':-.20},0,0,1,{'stun':True}),
('mind_disrupted','Mind Disrupted','Gedanken gestört','negative','psychic',{'status_accuracy':-.19,'attack':-.08},0,0,1,{'suppress_tags':['psychic']}),
('gravitational_crush','Gravitational Crush','Gravitationsdruck','negative','gravitational',{'defense':-.11},.025,0,1,{}),
('ionized','Ionized','Ionisiert','negative','electrical',{'evasion':-.06},.013,0,1,{'resistance_mods':{'electrical':-.16,'energy':-.07}}),
('supercharged','Supercharged','Überladen','positive','energy',{'attack':.14,'status_accuracy':.08},0,0,1,{}),
('phase_shifted','Phase Shifted','Phasenverschoben','positive','void',{'evasion':.18,'resistance':.10},0,0,1,{}),
('energy_drain','Energy Drain','Energieentzug','negative','energy',{'attack':-.11,'status_accuracy':-.10},0,0,1,{}),
('reality_distortion','Reality Distortion','Realitätsverzerrung','negative','void',{'initiative':-.13,'defense':-.09,'accuracy':-.05},0,0,1,{}),
('power_overload','Power Overload','Kraftüberlastung','positive','energy',{'attack':.21,'defense':-.14,'status_resistance':-.07},0,0,1,{}),
('adaptive_armor','Adaptive Armor','Adaptive Panzerung','positive','kinetic',{'defense':.20,'resistance':.08},0,0,1,{}),
('mimicked','Mimicked','Imitiert','positive','energy',{},0,0,1,{}),
('drenched','Drenched','Durchnässt','negative','frost',{'initiative':-.10,'evasion':-.08},0,0,1,{'resistance_mods':{'fire':.15,'electrical':-.15}}),
('gravitational_lock','Gravitational Lock','Gravitationssperre','negative','gravitational',{'initiative':-.23,'evasion':-.11},0,0,1,{}),
('psychic_disruption','Psychic Disruption','Psionische Störung','negative','psychic',{'status_resistance':-.12,'accuracy':-.11},0,0,1,{}),
('corroded','Corroded','Korrodiert','negative','toxic',{'defense':-.16},.012,0,1,{'resistance_mods':{'physical':-.10}}),
('shield_break','Shield Break','Schildbruch','negative','energy',{'defense':-.11,'damage_taken':.10},0,0,1,{}),
('shaken','Shaken','Erschüttert','negative','kinetic',{'initiative':-.17,'accuracy':-.08},0,0,1,{}),
('winded','Winded','Außer Atem','negative','wind',{'initiative':-.14,'attack':-.07},0,0,1,{}),
('radiated','Radiated','Verstrahlt','negative','radiation',{'healing':-.13},.028,0,2,{}),
('sonic_disruption','Sonic Disruption','Schallstörung','negative','sonic',{'accuracy':-.12,'status_accuracy':-.08},0,0,1,{}),
('arcane_bond','Arcane Bond','Arkaner Bund','positive','arcane',{'status_resistance':.11,'status_accuracy':.09},0,0,1,{}),
('cosmic_veil','Cosmic Veil','Kosmischer Schleier','positive','cosmic',{'damage_taken':-.10,'evasion':.10},0,0,1,{}),
('thermal_ward','Thermal Ward','Wärmeschutz','positive','fire',{'defense':.08},0,0,1,{'resistance_mods':{'fire':.20,'radiation':.09}}),
('frost_ward','Frost Ward','Frostschutz','positive','frost',{'defense':.08},0,0,1,{'resistance_mods':{'frost':.20,'kinetic':.08}}),
('cloaked','Concealed','Verborgen','positive','psychic',{'evasion':.20},0,0,1,{})
]
STATUS_BY_TYPE={'physical':'exposed','kinetic':'marked','ballistic':'marked','fire':'burning','frost':'frozen','electrical':'ionized','sonic':'sonic_disruption','toxic':'corroded','radiation':'radiated','psychic':'psychic_disruption','telekinetic':'rooted','gravitational':'gravitational_crush','energy':'shield_break','cosmic':'energy_drain','arcane':'cursed','void':'reality_distortion','temporal':'temporal_lock','wind':'winded'}
status_defs=[];st_names={};st_de={}
stats_de={'hp':'LP','attack':'Angriff','defense':'Verteidigung','initiative':'Initiative','accuracy':'Genauigkeit','evasion':'Ausweichen','crit':'Kritische Treffer','status_accuracy':'Statuseffekt-Genauigkeit','status_resistance':'Statusresistenz','resistance':'Resistenz','damage_taken':'Erlittener Schaden','healing':'Heilung'}
for id,name,ger,kind,typ,mods,dot,hot,stack,flags in STATUS:
    tr(name,ger);st_names[id]=name;st_de[id]=ger
    en=[f'{k.replace("_"," ")} {int(v*100):+d}%' for k,v in mods.items()];dg=[f'{stats_de.get(k,k)} {int(v*100):+d} %' for k,v in mods.items()]
    if dot:en.append(f'{dot*100:.1f}% max HP {typ} damage per turn');dg.append(f'{dot*100:.1f} % max. LP {de[typ]}-Schaden pro Zug')
    if hot:en.append(f'{hot*100:.1f}% max HP healed per turn');dg.append(f'{hot*100:.1f} % max. LP Heilung pro Zug')
    if stack>1:en.append(f'up to {stack} stacks');dg.append(f'bis zu {stack} Stapel')
    for dtype,value in flags.get('resistance_mods',{}).items():
        en.append(f'{dtype} resistance {int(value*100):+d}%');dg.append(f'{de[dtype]}-Resistenz {int(value*100):+d} %')
    if flags.get('stun'):
        en.append('next action lost; stun guard prevents lockout');dg.append('nächste Aktion verloren; Kontrollschutz verhindert Dauerschleifen')
    if flags.get('disarm'):
        en.append('blocks attacks using disarm-sensitive damage types, not every action');dg.append('blockiert Angriffe empfindlicher Schadensarten, nicht jede Aktion')
    if flags.get('silence'):
        en.append('special abilities temporarily disabled; basic attack remains');dg.append('Spezialfähigkeiten vorübergehend gesperrt; Basisangriff bleibt')
    if flags.get('suppress_tags'):
        en.append('temporarily suppresses '+', '.join(flags['suppress_tags'])+' abilities; basic action remains');dg.append('unterdrückt zeitweise entsprechende Fähigkeiten; Basisaktion bleibt')
    if flags.get('immunity'):
        en.append('negative statuses temporarily resisted');dg.append('vorübergehender Schutz vor negativen Statuseffekten')
    if flags.get('counter'):
        en.append('40% chance to counter an attacker once per action');dg.append('40 % Chance auf einen Gegenangriff pro Aktion')
    desc=tr(name+': '+('; '.join(en) or 'Temporary combat state.'),ger+': '+('; '.join(dg) or 'Vorübergehender Kampfzustand.'))
    status_defs.append(dict(id=id,name=name,kind=kind,mods=mods,dot=dot,hot=hot,stack=stack,damage_type=typ,description=desc,
        icon_prompt=name+', one clear high-contrast color-coded original superhero status emblem, exactly centered on neutral medium gray, no text',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('stamina','Stamina','Ausdauer','#92df9a',10,7,2,0,'Finite effort for physical abilities. Regenerates every turn.','Begrenzte Ausdauer für körperliche Fähigkeiten; regeneriert sich pro Zug.'),
('focus','Focus','Fokus','#b9ceea',10,6,2,0,'Concentration for precise abilities and tactical powers.','Konzentration für präzise Fähigkeiten und taktische Kräfte.'),
('rage','Rage','Wut','#f09073',10,5,1,1,'Determination gathered through actions, fuels powerful physical moves.','Entschlossenheit wächst durch Aktionen und ermöglicht körperliche Kräfte.'),
('kinetic_charge','Kinetic Charge','Kinetische Ladung','#5bd5e4',10,5,1,1,'Stored fictional motion energy for speed and sonic powers.','Gespeicherte fiktive Bewegungsenergie für Tempo- und Schallkräfte.'),
('cosmic_energy','Cosmic Energy','Kosmische Energie','#c3a3f9',12,6,1,1,'Bounded reserve of fictional celestial energy.','Begrenzte Reserve fiktiver kosmischer Energie.'),
('psionic_energy','Psionic Energy','Psionische Energie','#bd89e7',10,5,1,1,'Mental resonance powers psionic control and telekinetic manifestations.','Mentale Resonanz für psionische Kontrolle und Telekinese.'),
('arcane_power','Arcane Power','Arkane Kraft','#dca4ff',10,5,1,1,'Mystical energy fuels rituals, wards and temporary summoned entities.','Mystische Energie für Rituale, Schutz und temporäre Beschwörungen.'),
('reactor_energy','Reactor Energy','Reaktorenergie','#73decb',12,7,2,0,'Abstract reserve of fictional technological power.','Abstrakte Reserve fiktiver technischer Leistung.'),
('temporal_charge','Temporal Charge','Temporale Ladung','#e6ce86',9,4,1,1,'Limited temporal charge powers bounded time-altering effects.','Begrenzte Zeitleistung für begrenzte zeitverändernde Fähigkeiten.'),
('elemental_essence','Elemental Essence','Elementaressenz','#f0b37c',11,6,2,0,'Fictional elemental strength powers natural energy manifestations.','Fiktive Elementarkraft für natürliche Energiemanifestationen.')]
resource_defs=[];rs_name={};rs_de={}
for id,name,ger,color,max_,start,regen,gain,desc,descde in RESOURCE:
    tr(name,ger);tr(desc,descde);rs_name[id]=name;rs_de[id]=ger
    resource_defs.append(dict(id=id,name=name,color=color,max=max_,start=start,regen=regen,action_gain=gain,description=desc,icon_prompt='A single bold original superhero resource emblem: '+name+', '+color+' metallic enamel, centered neutral gray'))
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:x[8].split() for x in CLASS},'groups':{'faction':{}},'default':[]})
character=orig('content/character_rules.json');character['gender_weights']={'female':49,'male':49,'nonbinary':2}
out('content/character_rules.json',character)
out('content/rarity.json',orig('content/rarity.json'))
out('content/balancing.json',orig('content/balancing.json'))

DRONES=[
('aegis_drone','Aegis Drone','Aegis-Drohne','compact original hovering defensive drone with cyan hexagonal shields, no lettering','gadgeteer','energy','shield',.10,'ally',[{'op':'shield','power':.16},{'op':'status','status':'guarded','duration':2,'chance':1}],'protection'),
('repair_nanites','Repair Nanites','Reparaturnaniten','visible cloud of shining fictional microscopic particles forming fluid metallic geometric patterns','regenerator','energy','heal',.09,'ally',[{'op':'heal','power':.16},{'op':'cleanse','power':1}],'healing'),
('astral_echo','Astral Echo','Astralecho','translucent floating star-shaped celestial being with bright abstract luminous face','summoner','cosmic','damage',.68,'enemy',[{'op':'damage','type':'cosmic','power':.94},{'op':'status','status':'energy_drain','duration':2,'chance':.55}],'damage'),
('stone_guardian','Stone Guardian','Steinwächter','small original living stone construct with geometric rock plates and luminous gem core','geokinetic','physical','shield',.09,'ally',[{'op':'shield','power':.16},{'op':'status','status':'guarded','duration':2,'chance':1}],'protection'),
('frost_sprite','Frost Sprite','Frostgeist','small translucent hovering crystalline creature with distinct sparkling icy structure and original face','cryokinetic','frost','damage',.58,'all_enemies',[{'op':'damage','type':'frost','power':.43},{'op':'status','status':'slowed','duration':2,'chance':.58}],'control'),
('solar_wisp','Solar Wisp','Sonnenlicht','small bright luminous original flame-creature of solar filaments and incandescent energy without ordinary human body','pyrokinetic','fire','damage',.65,'enemy',[{'op':'damage','type':'fire','power':.68},{'op':'status','status':'burning','duration':2,'chance':.58}],'damage'),
('storm_elemental','Storm Elemental','Sturmelementar','nonhuman hovering creature formed of electric arcs and cloud-like rings, clear luminous silhouette','electromancer','electrical','damage',.62,'enemy',[{'op':'damage','type':'electrical','power':.61},{'op':'status','status':'ionized','duration':2,'chance':.66}],'control'),
('shadow_echo','Shadow Echo','Schattenecho','translucent violet nonhuman illusion construct, refracting light and abstract floating fragments','illusionist','psychic','damage',.57,'enemy',[{'op':'damage','type':'psychic','power':.53},{'op':'status','status':'psychic_disruption','duration':2,'chance':.60}],'control'),
('biotic_companion','Biotic Companion','Biotischer Begleiter','living original bioluminescent organic companion with plant-like tendrils, clear distinct nonhuman anatomy','biomancer','toxic','heal',.08,'ally',[{'op':'heal','power':.14},{'op':'status','status':'regenerating','duration':2,'chance':1}],'healing'),
('psychic_construct','Psychic Construct','Psionisches Konstrukt','floating luminous concept made of concentric psionic geometry and solid-light facets','telepath','psychic','shield',.08,'all_allies',[{'op':'shield','power':.09},{'op':'status','status':'warded','duration':2,'chance':1}],'protection'),
('guardian_familiar','Guardian Familiar','Wächtergeist','original small animal-shaped mystical protector with translucent arcane light and visible expressive eyes','summoner','arcane','heal',.085,'ally',[{'op':'heal','power':.15},{'op':'status','status':'regenerating','duration':2,'chance':1}],'healing'),
('void_sentinel','Void Sentinel','Leerenwächter','otherworldly floating guardian made of violet light and black crystalline geometric fragments','voidwalker','void','damage',.61,'all_enemies',[{'op':'damage','type':'void','power':.42},{'op':'status','status':'slowed','duration':1,'chance':.53}],'control')]
summon_defs=[];summon_names={};summon_de={}
for i,(id,name,ger,visual,cls,typ,action,power,target,effects,priority) in enumerate(DRONES):
    summon_names[id]=tr(name,ger);summon_de[id]=ger
    summon_defs.append(dict(id=id,name=name,description=tr(visual,ger+' mit eigenem erkennbaren fantastischen Design.'),portrait_hint=visual,animation=typ,archetype=cls,duration=2 if id in ['frost_sprite','shadow_echo','void_sentinel'] else 3,owner_death='remove',
        stats={'hp':.33 if action=='damage' else .39,'attack':.42 if action=='damage' else .30,'defense':.64 if action=='damage' else .72,'initiative':.93 if action=='damage' else .85},
        damage_type=typ,basic_action=action,basic_power=power,abilities=[],ai_priority=priority,
        skills=[{'id':'summon_skill_as_'+id,'name':tr(name+' Action',ger+'-Aktion'),'description':tr('Temporary companion signature ability.','Signaturfähigkeit eines temporären Begleiters.'),'target':target,'category':'support' if action!='damage' else 'area' if target=='all_enemies' else 'control' if priority=='control' else 'direct','ap':2,'cooldown':2,'accuracy':.93,'critical':False,'animation':typ,'effects':effects}]))
out('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':14,'templates':summon_defs})
# 24 explicit superhero skill kits, 22 skills each. Distinct fictional
# game mechanics, targets, power types, resources and role-specific effects.
CURRICULA={
'titan':"""
Seismic Punch|Seismischer Hieb|guard_hit
Titan's Momentum|Titans Schwung|hurt
Thunder Stance|Donnerhaltung|fortify
Unbreakable Stance|Unzerbrechliche Haltung|opening
Meteor Impact|Meteoreinschlag|control:stunned
Kinetic Release|Kinetische Entladung|secondary
Stonewall|Steinwall|guard_ally
Rage Reserve|Wutreserve|reload
Relentless Assault|Unerbittlicher Ansturm|double
Crushing Orbit|Zermalmende Umlaufbahn|area_debuff:exposed
Immense Will|Ungeheurer Wille|pass_counter
Titan's Rally|Titans Kampfruf|teamguard
Body of Granite|Granitkörper|resist
Impact Rebound|Aufprallrückstoß|counter_buff
Seismic Wall|Seismische Mauer|teamshield
Iron Resolve|Eiserner Wille|pass_resist
Last Colossus|Letzter Koloss|pass_survive
Kinetic Quake|Kinetisches Beben|area_combo:gravitational_lock
Crater's Edge|Kraterrand|combo:exposed
Break the Limit|Grenze brechen|last_stand
Continental Pulse|Kontinentalimpuls|area_ultimate
Titan Ascendant|Titanenaufstieg|burst
""",
'speedster':"""
Velocity Rush|Geschwindigkeitsrausch|precision
Afterimage Strike|Nachbildhieb|double
Flashstep|Blitzschritt|self_evasion
Accelerated Reflexes|Beschleunigte Reflexe|pass_evasion
Momentum Cascade|Schwungkaskade|combo:temporal_lock
Temporal Sprint|Temporaler Sprint|extra
Kinetic Echo|Kinetisches Echo|secondary
Recharge Momentum|Schwung aufladen|reload
Rapid Evade|Schnelles Ausweichen|heal_cloak
Velocity Circuit|Geschwindigkeitskreis|random:marked
Lightning Reflex|Blitzreflex|pass_initiative
Time-Lapse Feint|Zeitrafferfinte|purge_focus
Slipstream|Windschatten|wind_hit
Parallel Dash|Parallelsprint|control:slowed
Evasive Phantom|Ausweichphantom|counter_buff
Kinetic Runner|Kinetischer Läufer|pass_type
Uncatchable|Uneinholbar|pass_survive
Temporal Collision|Temporalkollision|secondary_combo:temporal_lock
Velocity Master|Temposouverän|teamfocus_haste
Rapid Reprise|Schnelle Wiederholung|extra
Infinite Horizon|Unendlicher Horizont|area_ultimate
Lightspeed Finale|Lichttempo-Finale|burst
""",
'telepath':"""
Thought Echo|Gedankenecho|mark:psychic_disruption
Mental Fortress|Mentale Festung|shield_heal
Neural Overload|Neurale Überlastung|control:mind_disrupted
Psionic Poise|Psionische Ruhe|pass_status
Psychic Disruption|Psionische Störung|dot:psychic_disruption
Mind Fracture|Gedankenbruch|hard_control:stunned
Psychic Construct|Psionisches Konstrukt|summon:psychic_construct
Mental Recharge|Mentale Aufladung|reload
Psionic Resonance|Psionische Resonanz|area_dot:mind_disrupted
Empathic Relay|Empathisches Relais|gift:psionic_energy
Quiet Mind|Ruhiger Geist|pass_resist
Cognitive Guardian|Kognitiver Wächter|teamward
Psychic Destroyer|Psychischer Zerstörer|combo:psychic_disruption
Neural Support|Neurale Unterstützung|groupheal
Memory Shield|Erinnerungsschild|shield_summon:psychic_construct
Mental Counter|Mentale Gegenwehr|pass_counter
Mind Guardian|Gedankenwächter|pass_utility
Mental Collapse|Mentaler Kollaps|hard_control:mind_disrupted
Mind Controller|Gedankenkontrolleur|area_debuff:psychic_disruption
Psionic Siphon|Psionischer Entzug|steal:psionic_energy
Thought Horizon|Gedankenhorizont|area_ultimate
Neural Dominion|Neurales Dominium|sanctuary
""",
'telekinetic':"""
Force Needle|Kraftnadel|precision
Telekinetic Grip|Telekinetischer Griff|control:rooted
Levitation Ward|Levitationenschutz|guard_ally
Mindful Force|Achtsame Kraft|pass_status
Crushing Vector|Zermalmender Vektor|secondary
Thrown Echo|Geworfenes Echo|random:marked
Motion Grip|Bewegungsgriff|steal:psionic_energy
Mental Reserve|Mentale Reserve|reload
Force Wave|Kraftwelle|area
Arc of Motion|Bewegungsbogen|dual
Silent Momentum|Stiller Schwung|pass_accuracy
Levitating Barrier|Schwebende Barriere|teamshield
Kinetic Compression|Kinetische Kompression|combo:gravitational_lock
Inertial Cage|Trägheitskäfig|area_debuff:rooted
Telekinetic Aegis|Telekinetischer Aegis|fortify
Mental Inertia|Mentale Trägheit|pass_resist
Anchor of Thought|Anker des Gedankens|pass_survive
Mind-Crush|Gedankendruck|hard_control:stunned
Force Prism|Kraftprisma|power_disrupt:shield_break
Deflect Momentum|Schwung ablenken|counter_buff
Telekinetic Singularity|Telekinetische Singularität|area_ultimate
Absolute Vector|Absoluter Vektor|burst
""",
'shapeshifter':"""
Adaptive Strike|Adaptiver Hieb|dual
Fluid Skin|Flüssige Haut|heal_cloak
Morph Step|Morphschritt|self_evasion
Variable Anatomy|Variable Anatomie|pass_evasion
Guardian Form|Wächterform|shape:as_shape_guard
Hunter Form|Jägerform|shape:as_shape_hunter
Morphing Talon|Morphklaue|mark:exposed
Adaptive Reserve|Adaptive Reserve|reload
Mender Form|Heilerform|shape:as_shape_mender
Armor Morph|Panzermorph|fortify
Rapid Metamorphosis|Rasche Metamorphose|pass_resist
Regrowth Pulse|Nachwuchsimpuls|heal
Prime Form|Urgestalt|shape:as_shape_striker
Reactive Shell|Reaktive Hülle|counter_buff
Predatory Flow|Raubtierfluss|combo:corroded
Distributed Cells|Verteilte Zellen|pass_roundheal
Survive the Change|Wandel überleben|pass_survive
Adaptive Sweep|Adaptiver Schwung|area_combo:corroded
Morphing Shield|Morphschild|teamshield
Fluid Ambush|Flüssiger Zugriff|pierce
Complete Metamorphosis|Vollständige Metamorphose|area_ultimate
Adaptive Ascension|Adaptiver Aufstieg|last_stand
""",
'pyrokinetic':"""
Ember Bolt|Glutblitz|precision
Inferno Burst|Infernoausbruch|area
Smoldering Trail|Schwelende Spur|dot:burning
Thermal Memory|Thermisches Gedächtnis|pass_type
Flare Shield|Flammenschild|thermal_ward
Plasma Generation|Plasmaerzeugung|secondary
Solar Wisp|Sonnenlicht|summon:solar_wisp
Ember Recall|Glutrückruf|reload
Cinder Cloud|Glutwolke|area_dot:burning
Living Inferno|Lebendes Inferno|combo:burning
Thermal Immunity|Thermische Resistenz|thermal_ward
Thermal Surge|Thermischer Schub|hurt
Molten Fracture|Geschmolzener Bruch|power_disrupt:shield_break
Firestorm|Feuersturm|area_combo:burning
Ember Sanctuary|Glutheiligtum|shield_summon:solar_wisp
Flame Guardian|Flammenwächter|pass_survive
Solar Memory|Sonnengedächtnis|pass_accuracy
Plasma Halo|Plasmahalo|dual_area
Crimson Corona|Karmesinrote Korona|control:weakened
Warmth of the Sun|Wärme der Sonne|teamward
Solar Flare|Sonnenflare|area_ultimate
Phoenix Horizon|Phönixhorizont|burst
""",
'cryokinetic':"""
Arctic Needle|Arktische Nadel|precision
Frost Ripple|Frostwelle|mark:slowed
Crystal Ward|Kristallschutz|frost_ward
Glacial Discipline|Gletscherdisziplin|pass_resist
Arctic Prison|Arktisches Gefängnis|control:frozen
Frozen Field|Gefrorenes Feld|area_dot:slowed
Frost Sprite|Frostgeist|summon:frost_sprite
Glacial Recharge|Gletscheraufladung|reload
Ice Barrier|Eisbarriere|guard_ally
Shatter Pulse|Splitterimpuls|secondary_combo:frozen
Crystal Memory|Kristallgedächtnis|pass_type
Crystal Eruption|Kristalleruption|area
Winter's Grip|Wintergriff|hard_control:frozen
Frozen Sanctuary|Frostheiligtum|teamward
Fractal Guard|Fraktalwache|shield_summon:frost_sprite
Glacial Persistence|Gletscherbeständigkeit|pass_counter
Cold Continuity|Kalte Kontinuität|pass_survive
Ice Lattice|Eisgitter|area_debuff:drenched
Crystal Storm|Kristallsturm|dual_area
Thawing Mercy|Tauende Gnade|groupheal
Absolute Winter|Absoluter Winter|area_ultimate
Polar Ascension|Polaraufstieg|burst
""",
'electromancer':"""
Chain Discharge|Kettenentladung|random:ionized
Static Line|Statische Linie|mark:ionized
Conductor Shield|Leiterschild|guard_ally
Lightning Memory|Blitzgedächtnis|pass_type
Living Storm|Lebender Sturm|area_dot:ionized
Electromagnetic Surge|Elektromagnetischer Schub|control:power_suppression
Storm Elemental|Sturmelementar|summon:storm_elemental
Charge Recovery|Ladungserholung|reload
Conductive Surge|Leitfähigkeitsschub|combo:drenched
Power Relay|Kraftrelais|gift:reactor_energy
Static Reserve|Statische Reserve|pass_status
Ion Storm|Ionensturm|area_combo:ionized
Voltage Prism|Spannungsprisma|dual
Energy Drain|Energieentzug|steal:reactor_energy
Storm Bastion|Sturmbollwerk|shield_summon:storm_elemental
Electrostatic Guard|Elektrostatische Wache|pass_resist
Thunder Survival|Donnerüberleben|pass_survive
Break the Shield|Schild durchbrechen|power_disrupt:shield_break
Conduction Veil|Leitungsschleier|teamshield
Overcurrent|Überstrom|hard_control:stunned
Storm Ascension|Sturmaufstieg|area_ultimate
Electric Horizon|Elektrohorizont|burst
""",
'geokinetic':"""
Stone Impact|Steinaufprall|guard_hit
Earthward|Erdschutz|guard_ally
Mineral Shell|Mineralhülle|fortify
Rock Memory|Felsgedächtnis|opening
Seismic Uplift|Seismischer Auftrieb|area_debuff:shaken
Crystal Eruption|Kristalleruption|area
Stone Guardian|Steinwächter|summon:stone_guardian
Earthen Reserve|Erdreserve|reload
Stone Chain|Steinkette|control:rooted
Crystalline Shatter|Kristallbruch|combo:frozen
Mantle of Stone|Steinmantel|pass_counter
Magma Surge|Magmaschub|fire_hit
Geological Ward|Geologischer Schutz|teamguard
Gravitic Rockfall|Gravitativer Steinschlag|secondary
Guardian's Cradle|Wächterwiege|shield_summon:stone_guardian
Earth's Resolve|Erdentschlossenheit|pass_resist
Living Bedrock|Lebender Grundfels|pass_survive
Seismic Compression|Seismische Kompression|combo:gravitational_lock
Tectonic Barrier|Tektonische Barriere|teamshield
Mineral Recovery|Mineralerneuerung|heal_shield
Continental Rupture|Kontinentalbruch|area_ultimate
Stone Colossus|Steinkoloss|last_stand
""",
'energy_projector':"""
Stellar Pulse|Stellarer Impuls|precision
Hardlight Dart|Hartlichtpfeil|mark:shield_break
Astral Barrier|Astrale Barriere|guard_ally
Prism Memory|Prismengedächtnis|pass_type
Radiant Cascade|Strahlende Kaskade|secondary_dot:radiated
Energy Siphon|Energieentzug|steal:reactor_energy
Prismatic Sweep|Prismatischer Schwung|area
Reactor Recall|Reaktorrückruf|reload
Quantum Shield|Quantenschild|teamshield
Light Overload|Lichtüberlastung|combo:ionized
Radiant Resolve|Strahlenentschlossenheit|pass_accuracy
Spectrum Strike|Spektrumsstoß|dual
Shield Breaker|Schildbrecher|power_disrupt:shield_break
Photon Ring|Photonenring|area_dot:shield_break
Light Sanctuary|Lichtheiligtum|teamguard
Energy Density|Energiedichte|pass_resist
Eventide Reserve|Dämmerreserve|pass_survive
Unshielded Impact|Ungeschützter Aufprall|area_combo:shield_break
Irradiant Nova|Strahlende Nova|secondary
Spectrum Ward|Spektrumschutz|teamward
Stellar Ascendant|Sternenaufstieg|area_ultimate
Radiant Horizon|Strahlenhorizont|burst
""",
'gravity_manipulator':"""
Gravitic Needle|Gravitationsnadel|precision
Gravity Well|Gravitationsbrunnen|control:gravitational_lock
Orbit Ward|Orbitschutz|guard_ally
Gravity Memory|Gravitationsgedächtnis|pass_status
Compression Impact|Kompressionsaufprall|secondary_combo:gravitational_lock
Falling Orbit|Fallende Umlaufbahn|dot:gravitational_crush
Lensing Field|Linsenfeld|area_debuff:gravitational_lock
Gravity Reserve|Gravitationsreserve|reload
Mass Anchor|Massenanker|hard_control:rooted
Falling Vector|Fallender Vektor|dual
Weighted Mind|Gewichteter Geist|pass_resist
Crushing Orbit|Zermalmender Orbit|area_combo:gravitational_lock
Event Horizon|Ereignishorizont|pierce
Gravitational Barrier|Gravitationsbarriere|teamshield
Orbital Shift|Orbitalverschiebung|heal_cloak
Gravitic Focus|Gravitationsfokus|pass_accuracy
Beyond Gravity|Jenseits der Gravitation|pass_survive
Gravitational Collapse|Gravitationskollaps|area_control:stunned
Mass Displacement|Massenverschiebung|secondary
Anchor Reality|Realität verankern|teamward
Singularity Ascension|Singularitätsaufstieg|area_ultimate
Gravity Tyrant|Gravitationstyrann|burst
""",
'shieldbearer':"""
Quantum Bulwark|Quantenbollwerk|guard_hit
Deflector Ring|Deflektorring|guard_ally
Team Dome|Teamkuppel|teamshield
Opening Aegis|Eröffnungs-Aegis|opening
Protective Field|Schutzfeld|teamguard
Energy Brace|Energieabstützung|fortify
Adaptive Armor Matrix|Adaptive Panzerungsmatrix|resist
Shield Recharge|Schildaufladung|reload
Barrier Renewal|Barriereerneuerung|shield_heal
Deflection Counter|Deflektionskonter|counter_buff
Unyielding Guard|Unnachgiebige Wache|pass_counter
Aegis Drone|Aegis-Drohne|summon:aegis_drone
Quantum Redirection|Quantenumlenkung|control:shield_break
Guardian Link|Wächterverbindung|shield_summon:aegis_drone
Protect the Fallen|Gefallene schützen|revive
Shield Master|Schildmeister|pass_resist
Barrier Continuity|Barrierenkontinuität|pass_survive
Unbroken Bastion|Ungebrochene Bastion|last_stand
Dampening Dome|Dämpfungskuppel|teamcleanse
Hope's Bulwark|Hoffnungsbollwerk|sanctuary
Infinity Barrier|Unendlichkeitsbarriere|sanctuary
Aegis Ascension|Aegisaufstieg|ultimate_shield
""",
'regenerator':"""
Regenerative Touch|Regenerative Berührung|heal
Cell Renewal|Zellenerneuerung|hot
Caretaker Shield|Fürsorgeschild|heal_shield
Renewal Memory|Erneuerungsgedächtnis|pass_heal
Restorative Pulse|Wiederherstellungsimpuls|clean_heal
Team Recovery|Teamerholung|teamregen
Repair Nanites|Reparaturnaniten|summon:repair_nanites
Recovery Reserve|Erholungsreserve|reload
Rapid Healing|Schnelle Heilung|heal_deep
Guarded Life|Geschütztes Leben|teamward
Survivor's Mercy|Überlebensgnade|pass_resist
Regenerative Relay|Regenerationsrelais|gift:elemental_essence
Clean Sweep|Reinigungsschwall|teamcleanse
Return to Duty|Zurück zum Dienst|revive
Nanite Sanctuary|Nanitenheiligtum|shield_summon:repair_nanites
Life Continuity|Lebenskontinuität|pass_roundheal
Unbroken Life|Ungebrochenes Leben|pass_survive
Restoration Field|Wiederherstellungsfeld|groupheal
Healing Wall|Heilungsmauer|teamshield
Inner Renewal|Innere Erneuerung|heal_blessed
Living Sanctuary|Lebendes Heiligtum|sanctuary
Regenerative Ascension|Regenerativer Aufstieg|ultimate_heal
""",
'martial_artist':"""
Focused Strike|Fokussierter Schlag|precision
Balanced Stance|Ausgewogene Haltung|guard_hit
Flowing Step|Fließender Schritt|self_evasion
Training Memory|Trainingsgedächtnis|pass_crit
Twin Motion|Doppelbewegung|double
Discipline Break|Disziplinbruch|control:stunned
Quiet Parry|Ruhige Parade|counter_buff
Calm Breath|Ruhiger Atem|reload
Defensive Pattern|Verteidigungsmuster|fortify
Kinetic Flow|Kinetischer Fluss|secondary
Steady Motion|Stetige Bewegung|pass_evasion
Measured Force|Gemessene Kraft|pierce
Counterbalance|Gegengewicht|hurt
Harmony Form|Harmonieform|guard_ally
Focused Momentum|Fokussierter Schwung|combo:marked
Disciplined Counter|Disziplinierter Konter|pass_counter
Enduring Spirit|Ausdauernder Geist|pass_survive
Measured Sweep|Gemessener Schwung|area
Body and Mind|Körper und Geist|purge_focus
Last Discipline|Letzte Disziplin|last_stand
Perfect Motion|Perfekte Bewegung|burst
Ultimate Harmony|Ultimative Harmonie|execute
""",
'gadgeteer':"""
Interface Spark|Schnittstellenfunke|mark:ionized
Quantum Scan|Quantenscan|focus
Utility Shield|Nützlichkeitsschild|guard_ally
Workshop Focus|Werkstattfokus|pass_accuracy
Drone Deployment|Drohnenbereitstellung|summon:aegis_drone
Diagnostic Pulse|Diagnoseimpuls|cleanse
Power Sharing|Kraftteilen|gift:reactor_energy
Power Reserve|Kraftreserve|reload
Adaptive Defense Matrix|Adaptive Verteidigungsmatrix|teamshield
Nanite Swarm|Nanitenschwarm|summon:repair_nanites
Workshop Redundancy|Werkstattredundanz|pass_resist
Field Repair|Feldreparatur|heal
System Disruption|Systemstörung|power_disrupt:shield_break
Data Relay|Datenrelais|teamfocus_haste
Emergency Systems|Notsysteme|shield_summon:aegis_drone
Inventive Mind|Erfinderischer Geist|pass_utility
Failsafe|Ausfallsicherung|pass_survive
Reactor Surge|Reaktorschub|dual_area
Ion Circuit|Ionenkreislauf|combo:ionized
Modular Ward|Modularer Schutz|teamward
Innovation Protocol|Innovationsprotokoll|ultimate_shield
Quantum Workshop|Quantenwerkstatt|sanctuary
""",
'power_armor_specialist':"""
Servo Impact|Servoaufprall|guard_hit
Armor Charge|Panzerladung|hurt
Shield Array|Schildanordnung|guard_ally
Chassis Integrity|Chassisintegrität|opening
Reactor Pulse|Reaktorimpuls|secondary
Adaptive Plating|Adaptive Platten|fortify
Aegis Escort|Aegis-Eskorte|summon:aegis_drone
Core Recharge|Kernaufladung|reload
Kinetic Rebound|Kinetischer Rückstoß|counter_buff
Exosuit Screen|Exoskelettschirm|teamguard
Reinforced Frame|Verstärkter Rahmen|pass_resist
Power Burst|Kraftschub|dual
Reactive Barrier|Reaktive Barriere|shield_heal
Guardian Reactor|Wächterreaktor|shield_summon:aegis_drone
Modular Fortress|Modulare Festung|teamshield
Heavy Chassis|Schweres Chassis|pass_counter
Emergency Chassis|Notchassis|pass_survive
Armor Overdrive|Panzerüberlastung|area_combo:shield_break
Kinetic Framework|Kinetischer Rahmen|power_disrupt:exposed
Core Stability|Kernstabilität|last_stand
Colossus Protocol|Kolossprotokoll|area_ultimate
Iron Ascension|Eisenaufstieg|ultimate_shield
""",
'illusionist':"""
Mirage Strike|Miragehieb|mark:psychic_disruption
Thought Veil|Gedankenschleier|self_evasion
Illusory Decoy|Illusionsköder|control:blinded
Prism Memory|Prismenerinnerung|pass_evasion
Shadow Echo|Schattenecho|summon:shadow_echo
False Horizon|Falscher Horizont|random:mind_disrupted
Mirror Ward|Spiegelschutz|shield_heal
Prism Reserve|Prismenreserve|reload
Memory Distortion|Erinnerungsverzerrung|dot:reality_distortion
Mental Mirage|Gedankenmirage|combo:psychic_disruption
Veiled Mind|Verhüllter Geist|pass_status
Refracted Reality|Gebrochene Realität|secondary
Spectrum Curtain|Spektrumvorhang|area_debuff:blinded
False Reserve|Falsche Reserve|steal:psionic_energy
Shadow Guardian|Schattenwächter|shield_summon:shadow_echo
Hidden Presence|Verborgene Gegenwart|pass_resist
Illusory Survival|Illusionsüberleben|pass_survive
Mental Collapse|Mentalkollaps|hard_control:mind_disrupted
Illusory Escape|Illusionsflucht|heal_cloak
Mirror Choir|Spiegelchor|teamward
Prism Cataclysm|Prismenkatalysmus|area_ultimate
Grand Illusion|Große Illusion|burst
""",
'time_manipulator':"""
Temporal Needle|Temporale Nadel|mark:slowed
Chronal Ward|Chronalschutz|guard_ally
Temporal Lock|Zeitsperre|control:temporal_lock
Time Memory|Zeitgedächtnis|pass_initiative
Second Span|Zweite Zeitspanne|extra
Chronal Echo|Chronales Echo|secondary
Chronal Repair|Chronalreparatur|heal
Time Reserve|Zeitreserve|reload
Moment Fracture|Momentbruch|area_debuff:slowed
Time Dilation|Zeitdehnung|teamfocus_haste
Chronal Resilience|Chronale Widerstandskraft|pass_resist
Clockwork Shift|Uhrwerkverschiebung|combo:temporal_lock
Chronal Delay|Chronale Verzögerung|hard_control:temporal_lock
Time Siphon|Zeitentzug|steal:temporal_charge
Temporal Ward|Temporaler Schutz|teamward
Chronal Focus|Chronaler Fokus|pass_status
Last Second|Letzte Sekunde|pass_survive
Temporal Reprise|Temporale Wiederholung|extra
Temporal Collision|Temporale Kollision|secondary_combo:temporal_lock
Second Chance|Zweite Chance|revive
Timeline Collapse|Zeitlinienkollaps|area_ultimate
Eternal Now|Ewiges Jetzt|burst
""",
'voidwalker':"""
Void Needle|Leerennadel|dot:reality_distortion
Phase Shift|Phasenverschiebung|self_evasion
Dimensional Cut|Dimensionshieb|pierce
Void Attunement|Leerenabstimmung|pass_type
Void Sentinel|Leerenwächter|summon:void_sentinel
Spatial Grip|Raumgriff|control:gravitational_lock
Stellar Rift|Sternenriss|secondary
Void Recall|Leerenrückruf|reload
Phase Recovery|Phasenerholung|heal_cloak
Energy Siphon|Energiesiphon|steal:cosmic_energy
Eventide Awareness|Dämmerungsbewusstsein|pass_evasion
Reality Fracture|Realitätsbruch|combo:reality_distortion
Dimensional Rupture|Dimensionsriss|dual_area
Dimensional Ward|Dimensionsschutz|teamward
Sentinel Rift|Wächterriss|shield_summon:void_sentinel
Null Continuity|Nullkontinuität|pass_resist
Void Persistence|Leerenbeständigkeit|pass_survive
Oblivion Wave|Vergessenswelle|area_combo:reality_distortion
Cosmic Veil|Kosmischer Schleier|cosmic_veil
Fractured Horizon|Gebrochener Horizont|hard_control:stunned
Event Horizon Collapse|Ereignishorizontkollaps|area_ultimate
Void Ascension|Leerenaufstieg|burst
""",
'biomancer':"""
Biotic Touch|Biotische Berührung|heal
Living Membrane|Lebende Membran|shield_heal
Toxic Thread|Giftfaden|dot:corroded
Biological Memory|Biologisches Gedächtnis|pass_heal
Biotic Companion|Biotischer Begleiter|summon:biotic_companion
Cellular Repair|Zellreparatur|clean_heal
Biological Cascade|Biologische Kaskade|area_dot:poisoned
Metabolic Reserve|Stoffwechselreserve|reload
Restorative Growth|Wiederherstellendes Wachstum|heal_deep
Organic Shelter|Organischer Schutz|teamregen
Organic Adaptation|Organische Anpassung|pass_resist
Spore Relay|Sporenrelais|gift:elemental_essence
Living Matrix|Lebende Matrix|teamcleanse
Tissue Resonance|Geweberesonanz|groupheal
Organism's Ward|Organismenwacht|shield_summon:biotic_companion
Symbiotic Vigil|Symbiotische Wacht|pass_roundheal
Adaptive Growth|Adaptives Wachstum|pass_survive
Life Rewoven|Neugewobenes Leben|revive
Radiant Cells|Strahlende Zellen|secondary_dot:radiated
Cellular Collapse|Zellkollaps|combo:corroded
Living Genesis|Lebende Genesis|ultimate_heal
Biotic Ascension|Biotischer Aufstieg|sanctuary
""",
'summoner':"""
Mystic Spark|Mystischer Funke|mark:cursed
Mystic Ward|Mystischer Schutz|guard_ally
Astral Echo|Astralecho|summon:astral_echo
Ritual Memory|Ritualgedächtnis|pass_team
Guardian Familiar|Wächtergeist|summon:guardian_familiar
Soul Resonance|Seelenresonanz|heal
Arcane Binding|Arkane Bindung|control:rooted
Ritual Reserve|Ritualreserve|reload
Spectral Chains|Spektrale Ketten|area_debuff:cursed
Arcane Covenant|Arkaner Bund|teamward
Bonded Spirits|Gebundene Geister|pass_status
Astral Ward|Astraler Schutz|teamshield
Soul Relay|Seelenrelais|gift:arcane_power
Ritual of Restoration|Ritual der Wiederherstellung|groupheal
Spectral Guardian|Spektralwächter|shield_summon:guardian_familiar
Mystic Continuity|Mystische Kontinuität|pass_resist
Astral Persistence|Astrale Beständigkeit|pass_survive
Astral Enclave|Astrale Enklave|shield_summon:astral_echo
Cosmic Seal|Kosmisches Siegel|secondary_combo:energy_drain
Ritual Calling|Ritueller Ruf|summon:void_sentinel
Circle Ascendant|Zirkelaufstieg|sanctuary
Stellar Summons|Sternenruf|area_ultimate
""",
'sonic':"""
Sonic Needle|Schallnadel|precision
Wave Impact|Wellenaufprall|mark:sonic_disruption
Resonant Guard|Resonanzwache|guard_hit
Sound Memory|Schallgedächtnis|pass_type
Air Pressure|Luftdruck|wind_hit
Resonance Pulse|Resonanzimpuls|area
Harmonic Break|Harmonischer Bruch|control:blinded
Sound Reserve|Schallreserve|reload
Wave Cascade|Wellenkaskade|area_dot:sonic_disruption
Rhythm Echo|Rhythmusecho|dual
Frequency Focus|Frequenzfokus|pass_accuracy
Firestorm Resonance|Feuersturmresonanz|wind_combo:burning
Sonic Shatter|Schallzerbrechen|secondary_combo:frozen
Silence Field|Stillefeld|power_disrupt:mind_disrupted
Harmonic Shield|Harmonischer Schild|teamshield
Sound Resistance|Schallresistenz|pass_resist
Unbroken Resonance|Ungebrochene Resonanz|pass_survive
Concussion Wave|Erschütterungswelle|area_control:stunned
Storm Front|Sturmfront|area_debuff:winded
Tuning Link|Stimmungsverbindung|teamfocus
Resonance Cataclysm|Resonanzkatalysmus|area_ultimate
Sonic Horizon|Schallhorizont|burst
""",
'power_nullifier':"""
Null Pulse|Nullimpuls|mark:power_suppression
Dampening Shield|Dämpfungsschild|guard_ally
Power Suppression|Kraftunterdrückung|control:power_suppression
Null Discipline|Nulldisziplin|pass_status
Selective Disruption|Selektive Störung|control:mind_disrupted
Counterfield|Gegenfeld|power_disrupt:shield_break
Energy Drain|Energieentzug|drain:reactor_energy
Focus Reserve|Fokusreserve|reload
Dampening Wave|Dämpfungswelle|area_debuff:power_suppression
Null Resistance|Nullresistenz|teamward
Suppression Poise|Unterdrückungsruhe|pass_resist
Null Relay|Nullrelais|gift:focus
Shield Collapse|Schildkollaps|combo:shield_break
Quiet Field|Ruhiges Feld|resist
Dampening Matrix|Dämpfungsmatrix|teamshield
Prepared Counter|Vorbereiteter Konter|pass_counter
Power Persistence|Kraftbeständigkeit|pass_survive
Null Anchor|Nullanker|hard_control:power_suppression
Suppressive Echo|Unterdrückungsecho|area_combo:power_suppression
Power Reprieve|Kraftpause|teamcleanse
Null Horizon|Nullhorizont|area_ultimate
Powerless Domain|Kraftlose Domäne|ultimate_suppress
""",
'mimic':"""
Mirror Pulse|Spiegelimpuls|mark:marked
Borrowed Guard|Geliehene Wache|guard_ally
Power Echo|Kraftecho|mimic_enemy
Reflection Memory|Spiegelgedächtnis|pass_accuracy
Friendly Echo|Freundliches Echo|mimic_ally
Reflected Charge|Gespiegelte Ladung|secondary
Echo Stance|Echohaltung|self_evasion
Adaptation Reserve|Anpassungsreserve|reload
Mimic Pulse|Mimikimpuls|dual
Reflected Mind|Gespiegelter Geist|control:psychic_disruption
Pattern Recognition|Mustererkennung|pass_utility
Borrowed Spark|Geliehener Funke|combo:ionized
Mirror Relay|Spiegelrelais|gift:focus
Adaptive Guard|Adaptive Wache|teamward
Imitative Repair|Imitative Reparatur|heal_shield
Mirrored Counter|Gespiegelter Konter|pass_counter
Replicate Survival|Überleben imitieren|pass_survive
Echo Cascade|Echokaskade|mimic_enemy
Mirror Sanctuary|Spiegelheiligtum|teamshield
Adaptive Synchrony|Adaptive Synchronität|teamfocus_haste
Infinite Reflection|Unendliche Spiegelung|area_ultimate
Perfect Replica|Perfekte Replik|burst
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
    elif op=='extra_action':a='One bounded additional action, no extra regeneration';b='Eine begrenzte Zusatzaktion ohne weitere Regeneration'
    elif op=='mimic':a=f'Copy one explicitly copyable ability for {e["duration"]} turns';b=f'Kopiert eine ausdrücklich kopierbare Fähigkeit für {e["duration"]} Züge'
    elif op=='shapeshift':a=f'Temporary form {e["form"]} for {e["duration"]} turns';b=f'Vorübergehende Gestalt {e["form"]} für {e["duration"]} Züge'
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
    elif code=='secondary_combo':cost=3;cd=2;e=[spec_hit(typ2,1.11*factor,arg,.28,pierce=.10)]
    elif code=='wind_hit':cost=2;e=[hit('wind',.77*factor),st('winded',2,.61)]
    elif code=='fire_hit':cost=3;e=[hit('fire',.81*factor),st('burning',2,.64)]
    elif code=='wind_combo':cost=3;cd=2;e=[spec_hit('wind',.94*factor,arg,.24),st('winded',2,.58)]
    elif code=='extra':cat,target,cost,cd='buff','self',4,4;e=[st('accelerated',2,1),eff('extra_action',1,to='self')]
    elif code=='mimic_enemy':cat,target,cost,cd='control','enemy',4,3;e=[eff('mimic',1,duration=2)]
    elif code=='mimic_ally':cat,target,cost,cd='support','ally',3,3;e=[eff('mimic',1,duration=2)]
    elif code=='shape':cat,target,cost,cd='buff','self',4,3;e=[eff('shapeshift',1,to='self',form=arg,duration=3)]
    elif code=='thermal_ward':cat,target,cost,cd='buff','self',2,2;e=[st('thermal_ward',3,1),eff('shield',.12)]
    elif code=='frost_ward':cat,target,cost,cd='buff','self',2,2;e=[st('frost_ward',3,1),eff('shield',.12)]
    elif code=='cosmic_veil':cat,target,cost,cd='buff','self',2,2;e=[st('cosmic_veil',3,1),st('phase_shifted',2,1)]
    elif code=='ultimate_heal':cat,target,cost,cd='support','all_allies',6,4;e=[eff('heal',.20),st('regenerating',2,1),eff('cleanse',1)]
    elif code=='ultimate_shield':cat,target,cost,cd='support','all_allies',6,4;e=[eff('shield',.18),st('adaptive_armor',2,1),st('warded',2,1)]
    elif code=='ultimate_suppress':cat,target,cost,cd='control','all_enemies',6,5;e=[d(.50),st('power_suppression',2,.68),eff('drain_ap',1)]

    elif code=='lightning_combo':cost=3;cd=2;e=[spec_hit('lightning',.91*factor,arg,.23),st('storm_mark',2,.58)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('burning',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('burning',2,.65)]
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
    elif code=='last_stand':cat,target,cost,cd='support','self',4,3;e=[eff('shield',.28),eff('heal',.17),st('adaptive_armor',2,1)]
    elif code=='resist':cat,target,cost,cd='buff','ally',2,2;e=[st('warded',3,1),st('blessed',2,1)]
    elif code=='sanctuary':cat,target,cost,cd='support','all_allies',5,4;e=[eff('shield',.13),eff('heal',.10),st('warded',2,1)]
    elif code=='heal':cat,target,cost,cd='support','ally',2,1;e=[eff('heal',.235)]
    elif code=='heal_deep':cat,target,cost,cd='support','ally',4,3;e=[eff('heal',.34),st('regenerating',2,1)]
    elif code=='heal_blessed':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.23),st('blessed',3,1)]
    elif code=='clean_heal':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',1),eff('heal',.18)]
    elif code=='cleanse':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',2),st('warded',2,1)]
    elif code=='teamcleanse':cat,target,cost,cd='support','all_allies',3,3;e=[eff('cleanse',1),eff('heal',.065)]
    elif code=='groupheal':cat,target,cost,cd='support','all_allies',4,3;e=[eff('heal',.155)]
    elif code=='revive':cat,target,cost,cd='support','ally',5,4;e=[eff('revive',.26),eff('heal',.07)]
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
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='black_powder'),eff('cleanse',1)]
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
    # Powerful and ultimate techniques consume bounded resource pools. Basic actions remain available.
    if len(res)>1 and code=='reload':e.insert(1,eff('resource',3,resource=res[1]))
    rank,lev=([(1,1)]*4+[(1,7),(1,10),(1,14),(1,18),(2,23),(2,28),(2,30),(3,39),(3,44),(3,47),(4,57),(4,66),(5,82),(5,92),(5,95),(6,105),(6,110),(6,120)])[idx]
    if cat=='passive':target='self'
    ultimate=idx>=20 and cat!='passive'
    if ultimate:cost=max(6,cost);cd=max(4,cd)

    descpairs=[effect_descriptions(x) for x in e]
    desc=tr(name+' — '+'; '.join(x[0] for x in descpairs),ger+' — '+'; '.join(x[1] for x in descpairs))
    # Every name is tied to a class skill ID and localization. Class-specific
    # resources are charged only for compatible classes.
    tr(name,ger)
    result={'id':'as_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast engraved nautical emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
        'classes':[cl]}
    # Copyable means explicit opt-in, simple active effects only. A copy,
    # ultimate, additional action, morph, reaction or summon can never be copied.
    result['tags'] += ['superpower' if cl not in ['martial_artist','gadgeteer','power_armor_specialist'] else 'technique']
    if ultimate:result['ability_type']='ultimate'
    elif cat=='passive' and any(v['op'] in ['counter','survive','passive_reflect'] for v in e):result['ability_type']='reaction'
    if cat!='passive' and not ultimate and idx<=13 and all(v['op'] in ['damage','status','heal','shield','cleanse','dispel'] and not v.get('to') for v in e):result['copyable']=True
    if cat!='passive':
        if cost:
            result['resource_costs']={main:cost}
            if len(res)>1 and cost>=4:
                result['resource_costs'][res[1]]=2 if cost>=4 else 1
        else:result['ap']=0
    return result

for ci,c in enumerate(CLASS):
    cl,_,_,_,_,_,typ,typ2,resource,*_=c
    course=[line.split('|') for line in CURRICULA[cl].strip().splitlines() if line.strip()]
    assert len(course)==22,(cl,len(course))
    acts=[]
    for idx,(name,ger,code) in enumerate(course):
        a=skill(cl,typ,typ2,resource.split(),idx,name,ger,code,ci)
        ability_defs.append(a);acts.append(a)
    class_abilities[cl]=acts
    signature_map[cl]=acts[14]['id']

# Power origin native abilities are independent of biology and political order.
# Root grouping hooks attach the compatible native passives on recruitment.
origin_stats=['status_accuracy','accuracy','attack','initiative','status_resistance','defense','resistance','evasion','status_resistance','attack','status_accuracy','defense']
for i,(id,name,german,*_) in enumerate(ORIGINS):
    label=tr(name+' Inheritance',german+'-Erbe')
    typ=ORIGINS[i][9]
    e=[pmod(origin_stats[i],.032),eff('passive_type',.038,type=typ),pmod('initiative' if i%2 else 'status_resistance',.016)]
    pairs=[effect_descriptions(v) for v in e]
    ability_defs.append({'id':'as_origin_'+id,'name':label,'description':tr(label+' — '+'; '.join(x[0] for x in pairs),german+'-Erbe — '+'; '.join(x[1] for x in pairs)),
        'category':'passive','target':'self','rank':1,'level':1,'ap':0,'cooldown':0,'max_level':5,'accuracy':1,'critical':False,'effects':e,
        'tags':[typ,'origin'],'weight':.85,'icon':'passive','animation':typ,'icon_prompt':'Centered original geometric superpower-source symbol for '+name+', neutral grey.',
        'groups':{'power_origin':[id]}})
for i,(gid,name,ger,desc,descde,color,symbol,stat) in enumerate(GOV):
    label=tr(name+' Protocol',ger+'-Protokoll')
    e=[pmod(stat,.037),eff('opening_shield',.035),eff('passive_type',.023,type=dmg[i%len(dmg)])]
    pairs=[effect_descriptions(v) for v in e]
    ability_defs.append({'id':'as_org_'+gid,'name':label,'description':tr(label+' — '+'; '.join(x[0] for x in pairs),ger+'-Protokoll — '+'; '.join(x[1] for x in pairs)),
        'category':'passive','target':'self','rank':2,'level':20,'ap':0,'cooldown':0,'max_level':5,'accuracy':1,'critical':False,'effects':e,'tags':['organization','support'],'weight':.8,'icon':'passive','animation':'energy','icon_prompt':'One original centered geometric crest representing '+name+' protocol, '+symbol+', neutral gray.','groups':{'organization':[gid]}})
assert len(ability_defs)==550 and len({a['id'] for a in ability_defs})==550
# Shared mechanics get class-thematic supplementary effects when duplicated,
# not arbitrary damage-number perturbation. Disable copyable if the additional
# mechanic would violate the strictly simple copyable whitelist.
signature_buffs={
 'titan':[st('adaptive_armor',2,1),eff('shield',.04),st('guarded',2,1)],
 'speedster':[st('accelerated',2,1),eff('resource',1,resource='kinetic_charge'),st('haste',2,1)],
 'telepath':[st('arcane_bond',2,1),st('warded',2,1),eff('resource',1,resource='psionic_energy')],
 'telekinetic':[eff('shield',.04),st('focused',2,1),eff('resource',1,resource='psionic_energy')],
 'shapeshifter':[st('adaptive_armor',2,1),eff('heal',.035),st('phase_shifted',2,1)],
 'pyrokinetic':[st('thermal_ward',2,1),st('supercharged',2,1),eff('resource',1,resource='elemental_essence')],
 'cryokinetic':[st('frost_ward',2,1),st('guarded',2,1),eff('shield',.035)],
 'electromancer':[st('supercharged',2,1),eff('resource',1,resource='elemental_essence'),st('focused',2,1)],
 'geokinetic':[st('fortified',2,1),eff('shield',.045),st('adaptive_armor',2,1)],
 'energy_projector':[st('supercharged',2,1),st('shielded',2,1),eff('resource',1,resource='reactor_energy')],
 'gravity_manipulator':[st('cosmic_veil',2,1),st('warded',2,1),eff('resource',1,resource='cosmic_energy')],
 'shieldbearer':[eff('shield',.05),st('adaptive_armor',2,1),st('guarded',2,1)],
 'regenerator':[eff('cleanse',1),eff('heal',.04),st('regenerating',2,1)],
 'martial_artist':[st('counterattack',2,1),st('focused',2,1),eff('resource',1,resource='stamina')],
 'gadgeteer':[eff('resource',1,resource='reactor_energy'),st('temporary_immunity',1,1),eff('shield',.035)],
 'power_armor_specialist':[st('adaptive_armor',2,1),eff('shield',.035),eff('resource',1,resource='reactor_energy')],
 'illusionist':[st('cloaked',2,1),st('phase_shifted',2,1),eff('cleanse',1)],
 'time_manipulator':[st('accelerated',2,1),eff('resource',1,resource='temporal_charge'),st('haste',2,1)],
 'voidwalker':[st('phase_shifted',2,1),st('cosmic_veil',2,1),eff('resource',1,resource='cosmic_energy')],
 'biomancer':[st('regenerating',2,1),eff('heal',.04),st('blessed',2,1)],
 'summoner':[st('arcane_bond',2,1),eff('resource',1,resource='arcane_power'),st('warded',2,1)],
 'sonic':[st('haste',2,1),eff('resource',1,resource='kinetic_charge'),st('focused',2,1)],
 'power_nullifier':[st('temporary_immunity',1,1),st('warded',2,1),eff('cleanse',1)],
 'mimic':[st('focused',2,1),eff('resource',1,resource='focus'),st('phase_shifted',2,1)]
}
signature_passive={
 'titan':pmod('defense',.025),'speedster':pmod('initiative',.035),'telepath':pmod('status_accuracy',.030),'telekinetic':pmod('status_accuracy',.023),
 'shapeshifter':eff('round_heal',.013),'pyrokinetic':eff('passive_type',.035,type='fire'),'cryokinetic':eff('passive_type',.035,type='frost'),
 'electromancer':eff('passive_type',.035,type='electrical'),'geokinetic':eff('opening_shield',.04),'energy_projector':eff('passive_type',.035,type='energy'),
 'gravity_manipulator':eff('passive_type',.035,type='gravitational'),'shieldbearer':eff('passive_reflect',.035),'regenerator':eff('round_heal',.014),
 'martial_artist':eff('counter',.07),'gadgeteer':eff('opening_shield',.035),'power_armor_specialist':eff('passive_reflect',.04),
 'illusionist':pmod('evasion',.028),'time_manipulator':pmod('initiative',.028),'voidwalker':eff('passive_type',.035,type='void'),
 'biomancer':eff('round_heal',.011),'summoner':eff('team_attack',.014),'sonic':eff('passive_type',.035,type='sonic'),
 'power_nullifier':pmod('status_resistance',.028),'mimic':pmod('accuracy',.025)}
class_secondary={r[0]:r[7] for r in CLASS};class_damage={r[0]:r[6] for r in CLASS}
def sig(a):return json.dumps([a['target'],a['effects']],sort_keys=True)
seen={}
for a in ability_defs:
    s=sig(a)
    if s not in seen:seen[s]=a['id'];continue
    en=a['name'];ger=de[en]
    cl=(a.get('classes') or [None])[0];choices=[]
    if a['category']=='passive':
        if cl:choices=[signature_passive[cl],eff('passive_type',.035,type=class_secondary[cl]),eff('passive_type',.027,type=class_damage[cl])]
        else:choices=[pmod('resistance',.023)]
    elif a['target'] in ['self','ally','all_allies','random_allies']:
        choices=signature_buffs[cl]+[eff('resource',1,resource=next(c[8].split()[0] for c in CLASS if c[0]==cl))]
    else:choices=[st(STATUS_BY_TYPE[class_secondary[cl]],2,.48),st('exposed',1,.56),st('shaken',1,.52)]
    existing={e.get('status') for e in a['effects'] if e['op']=='status'}
    for choice in choices:
        if choice in a['effects'] or choice.get('status') in existing and choice['op']=='status':continue
        proposed={**a,'effects':a['effects']+[choice]}
        if sig(proposed) not in seen:a['effects']=proposed['effects'];break
    else:
        if a['category']=='passive':a['effects'].append(eff('passive_type',.03,type=class_damage.get(cl,'energy')))
        else:
            pool=next(c[8].split()[0] for c in CLASS if c[0]==cl)
            a['effects'].append(eff('resource',1,resource=pool,**({'to':'self'} if a['target']=='enemy' else {})))
    pairs=[effect_descriptions(e) for e in a['effects']]
    a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
    a['icon_prompt']=en+', centered original superhero badge, '+('; '.join(x[0] for x in pairs))+', neutral medium gray, no text'
    if a.get('copyable') and not all(v['op'] in ['damage','status','heal','shield','cleanse','dispel'] and not v.get('to') for v in a['effects']):a.pop('copyable',None)
    seen[sig(a)]=a['id']
print('Unique target/effect combinations:',len({sig(a) for a in ability_defs}))
assert len({sig(a) for a in ability_defs})>=500
out('content/abilities.json',ability_defs)
# Configurable reaction chains: one landed damage event triggers at most two
# reactions per natural turn, consumes explicit status, does not recursively
# trigger combos. Each effect is limited and concrete.
COMBOS=[
('conductive_surge','Conductive Surge','Leitungsschub',['drenched'],['electrical'],.18,[{'op':'status','status':'ionized','duration':1,'chance':.65}],True),
('shatter','Shatter','Zersplittern',['frozen'],['physical','kinetic'],.20,[{'op':'damage','type':'frost','power':.16}],True),
('firestorm','Firestorm','Feuersturm',['burning'],['wind'],.18,[{'op':'damage','type':'fire','power':.20}],True),
('tactical_execution','Tactical Execution','Taktische Vollendung',['marked'],['ballistic','physical','kinetic'],.17,[{'op':'status','status':'exposed','duration':1,'chance':.55}],True),
('energy_overload','Energy Overload','Energieüberladung',['ionized'],['energy'],.17,[{'op':'damage','type':'electrical','power':.17}],True),
('compression_impact','Compression Impact','Kompressionsaufprall',['gravitational_lock'],['kinetic','physical'],.18,[{'op':'status','status':'gravitational_crush','duration':2,'chance':.55}],True),
('mental_collapse','Mental Collapse','Mentaler Kollaps',['psychic_disruption'],['psychic','arcane'],.16,[{'op':'status','status':'mind_disrupted','duration':1,'chance':.60}],True),
('armor_fracture','Armor Fracture','Panzerbruch',['corroded'],['physical'],.17,[{'op':'status','status':'exposed','duration':2,'chance':.55}],True),
('unshielded_impact','Unshielded Impact','Ungeschützter Aufprall',['shield_break'],['energy'],.19,[{'op':'damage','type':'energy','power':.16}],True),
('temporal_collision','Temporal Collision','Temporale Kollision',['temporal_lock'],['kinetic','temporal'],.16,[{'op':'drain_ap','power':1}],True)]
status_combos=[]
for id,name,ger,req,types,bonus,effects,consume in COMBOS:
    tr(name,ger)
    status_combos.append({'id':id,'name':name,'required_statuses':req,'damage_types':types,'require_partner':True,'bonus_damage':bonus,'effects':effects,
        'consume_statuses':req if consume else [],'cooldown':2,'max_per_turn':1})
forms=[
{'id':'as_shape_guard','name':tr('Guardian Form','Wächterform'),'mods':{'defense':.20,'attack':-.08},'abilities':['as_shapeshifter_armor_morph','as_shapeshifter_reactive_shell'],'replace_abilities':False},
{'id':'as_shape_hunter','name':tr('Hunter Form','Jägerform'),'mods':{'initiative':.17,'evasion':.10,'defense':-.08},'abilities':['as_shapeshifter_morphing_talon','as_shapeshifter_fluid_ambush'],'replace_abilities':False},
{'id':'as_shape_mender','name':tr('Mender Form','Heilerform'),'mods':{'defense':.10,'attack':-.10,'healing':.12},'abilities':['as_shapeshifter_regrowth_pulse','as_shapeshifter_adaptive_strike'],'replace_abilities':False},
{'id':'as_shape_striker','name':tr('Prime Form','Urgestalt'),'mods':{'attack':.20,'initiative':.09,'defense':-.10},'abilities':['as_shapeshifter_adaptive_strike','as_shapeshifter_fluid_ambush'],'replace_abilities':False}]
out('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Standard Strike','Standardhieb'),'disarm_types':['ballistic','physical'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':12,'damage_per_round':.045,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},
    'max_combo_chain':2,'status_combos':status_combos,'forms':forms})
# Origin-specific and individual superpower traits. All mechanics stay within
# the global individualization hard caps, no origin predetermines morality.
TRAITS=[
('natural_hero','Natural Hero','Geborener Held','Positive instinct for helping teammates, independent of formal alignment.','Positiver Instinkt für Teamunterstützung, unabhängig von Gesinnung.','positive',{}, {'team_support':.025,'status_resistance':.018}),
('unstable_powers','Unstable Powers','Instabile Kräfte','Great bursts of force come with difficulty maintaining focus.','Starke Kraftentfaltung erschwert Konzentration.','mixed',{'power_origin':['mutants','experiments','cosmic_beings']},{'attack':.045,'status_resistance':-.025}),
('legendary_willpower','Legendary Willpower','Legendäre Willenskraft','Tenacious composure under pressure.','Standhafte Fassung unter Druck.','positive',{}, {'status_resistance':.028,'attribute:willpower':.025}),
('cosmic_affinity','Cosmic Affinity','Kosmische Affinität','Steady resonance with cosmic forces.','Stetige Resonanz mit kosmischen Kräften.','positive',{'power_origin':['cosmic_beings']},{'resistance:cosmic':.10,'status_accuracy':.012}),
('technological_genius','Technological Genius','Technologisches Genie','Naturally intuitive fictional systems expertise.','Intuitive Beherrschung fiktiver Systeme.','positive',{'power_origin':['technologists']},{'attribute:intelligence':.04,'resource_regen':.07}),
('tactical_prodigy','Tactical Prodigy','Taktisches Wunderkind','Rapid situational judgment through training.','Schnelles Lageverständnis durch Training.','positive',{'power_origin':['vigilantes']},{'accuracy':.023,'initiative':.035}),
('mutation_instability','Mutation Instability','Mutationsinstabilität','Fluctuating mutations make the body difficult to stabilize.','Schwankende Mutationen erschweren körperliche Stabilität.','negative',{'power_origin':['mutants']},{'hp':-.045,'status_resistance':-.022}),
('superior_reflexes','Superior Reflexes','Überlegene Reflexe','Unusually responsive motion and intuition.','Ungewöhnlich schnelle Reaktion und Intuition.','positive',{}, {'initiative':.045,'evasion':.015}),
('psychic_resistance','Psychic Resistance','Psychische Resistenz','Resilient mental boundaries.','Widerstandsfähige mentale Grenzen.','positive',{'power_origin':['psionic_awakened']},{'resistance:psychic':.10,'status_resistance':.018}),
('energy_sensitive','Energy Sensitive','Energieempfindlich','Powerful resonance accompanied by increased energy susceptibility.','Starke Resonanz mit erhöhter Energieanfälligkeit.','mixed',{'power_origin':['elemental_avatars','cosmic_beings']},{'status_accuracy':.025,'resistance:energy':-.08}),
('relentless_protector','Relentless Protector','Unerbittlicher Beschützer','Protective determination in tense team situations.','Beschützende Entschlossenheit in angespannten Teamsituationen.','positive',{}, {'defense':.04,'team_support':.02}),
('experimental_body','Experimental Body','Experimenteller Körper','Fictional experimentation gives durable tissue but unstable energy reactions.','Fiktive Experimente schaffen robustes Gewebe, aber instabile Energiereaktionen.','mixed',{'power_origin':['experiments']},{'hp':.05,'resistance:radiation':.05,'resistance:energy':-.07}),
('power_addiction','Power Addiction','Kraftsucht','Craving power causes wasteful recovery patterns.','Drang nach Macht verschlechtert die Erholung.','negative',{}, {'resource_regen':-.12,'status_resistance':-.018}),
('secretive','Secretive','Verschwiegen','Guarded habits conceal intentions but complicate teamwork.','Vorsichtige Gewohnheiten verbergen Absichten, erschweren aber Zusammenarbeit.','mixed',{}, {'evasion':.022,'team_synergy':-.035}),
('arcane_attunement','Arcane Attunement','Arkane Abstimmung','Mystic practice strengthens resilience to ritual effects.','Mystische Übung stärkt Widerstand gegen Rituale.','positive',{'power_origin':['mystics']},{'resistance:arcane':.095,'attribute:willpower':.025}),
('synthetic_processing','Synthetic Processing','Synthetische Verarbeitung','Artificial mental organization aids consistency.','Künstliche mentale Organisation verbessert Zuverlässigkeit.','positive',{'power_origin':['artificial_lifeforms']},{'resource_regen':.09,'accuracy':.018}),
('extraterrestrial_adaptation','Extraterrestrial Adaptation','Außerirdische Anpassung','An unusual physiological adaptation to cosmic radiation.','Ungewöhnliche physiologische Anpassung an kosmische Strahlung.','positive',{'power_origin':['extraterrestrials']},{'resistance:radiation':.095,'attribute:endurance':.022}),
('divine_resonance','Divine Resonance','Göttliche Resonanz','Inherited celestial resonance encourages composure.','Ererbte himmlische Resonanz stärkt Fassung.','positive',{'power_origin':['divine_descendants']},{'resistance:arcane':.085,'status_resistance':.018}),
('elemental_harmony','Elemental Harmony','Elementare Harmonie','Balanced awareness of natural energies.','Ausgewogenes Gespür für natürliche Energien.','positive',{'power_origin':['elemental_avatars']},{'resource_regen':.07,'resistance:energy':.075}),
('symbiotic_balance','Symbiotic Balance','Symbiotisches Gleichgewicht','A stable fictional symbiotic bond supports resilience.','Ein stabiler fiktiver symbiotischer Bund stärkt Widerstandskraft.','positive',{'power_origin':['symbiotic_hosts']},{'hp':.04,'low_hp_healing':.07}),
('psychic_overload','Psychic Overload','Psychische Überlastung','Excessive mental resonance impairs composure.','Übermäßige mentale Resonanz beeinträchtigt Fassung.','negative',{'power_origin':['psionic_awakened']},{'status_resistance':-.025,'resistance:sonic':-.065})]
traits=[]
for id,name,ger,desc,descde,kind,groups,effects in TRAITS:
    tr(name,ger);tr(desc,descde)
    traits.append({'id':'as_'+id,'name':name,'name_de':ger,'description':desc,'description_de':descde,'kind':kind,'weight':1,'classes':[],'species':[],'subtypes':[],'factions':[],'excludes':[], 'groups':groups,'effects':effects})
out('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})

# Existing talent graph, four distinct selectable specializations per class.
# Awakening agent appends its own exclusive progression graphs after this base.
TALENT_PATHS=[
('titan',[('Impact Mastery','Aufprallmeisterschaft','attack'),('Unbreakable Frame','Unzerbrechlicher Körper','defense'),('Gigantic Endurance','Gigantische Ausdauer','hp'),('Titan Resolve','Titanenentschlossenheit','status_resistance')]),
('speedster',[('Velocity Precision','Tempogenauigkeit','crit'),('Flashstep Evasion','Blitzschrittausweichen','evasion'),('Kinetic Mastery','Kinetische Meisterschaft','attack'),('Rapid Decision','Schnellentscheidung','initiative')]),
('telepath',[('Neural Precision','Neurale Präzision','status_accuracy'),('Mental Fortress','Mentale Festung','status_resistance'),('Psychic Force','Psionische Kraft','attack'),('Empathic Support','Empathische Unterstützung','healing_power')]),
('telekinetic',[('Vector Force','Vektorkraft','attack'),('Floating Defense','Schwebender Schutz','shield_power'),('Anchoring Control','Verankernde Kontrolle','status_accuracy'),('Precision Motion','Präzise Bewegung','accuracy')]),
('shapeshifter',[('Morphing Strength','Morphstärke','attack'),('Adaptable Frame','Anpassungsfähiger Körper','hp'),('Fluid Evasion','Flüssiges Ausweichen','evasion'),('Mutable Guard','Veränderlicher Schutz','defense')]),
('pyrokinetic',[('Radiant Heat','Strahlende Hitze','attack'),('Thermal Accuracy','Thermische Präzision','accuracy'),('Flame Control','Flammenkontrolle','status_accuracy'),('Ember Endurance','Glutausdauer','resistance')]),
('cryokinetic',[('Crystal Force','Kristallkraft','attack'),('Glacial Guard','Gletscherschutz','defense'),('Arctic Control','Arktische Kontrolle','status_accuracy'),('Frozen Focus','Frostfokus','accuracy')]),
('electromancer',[('Conduction','Leitfähigkeit','attack'),('Ionic Control','Ionenkontrolle','status_accuracy'),('Charged Reflex','Geladener Reflex','initiative'),('Static Resist','Statische Resistenz','resistance')]),
('geokinetic',[('Tectonic Force','Tektonische Kraft','attack'),('Living Armor','Lebende Panzerung','defense'),('Mineral Endurance','Mineralausdauer','hp'),('Earthen Control','Erdkontrolle','status_accuracy')]),
('energy_projector',[('Stellar Force','Sternenkraft','attack'),('Prismatic Focus','Prismafokus','accuracy'),('Radiant Critical','Strahlenkritik','crit'),('Protective Projection','Schutzprojektion','shield_power')]),
('gravity_manipulator',[('Orbital Compression','Orbitalkompression','attack'),('Gravitic Control','Gravitationskontrolle','status_accuracy'),('Lensing Reflex','Linsenreflex','evasion'),('Stable Mass','Stabile Masse','defense')]),
('shieldbearer',[('Forcefield Mastery','Kraftfeldmeisterschaft','shield_power'),('Defensive Geometry','Defensive Geometrie','defense'),('Guardian Vitality','Wächtervitalität','hp'),('Barrier Attunement','Barrierenabstimmung','status_resistance')]),
('regenerator',[('Restorative Power','Wiederherstellungskraft','healing_power'),('Recovery Vitality','Erholungsvitalität','hp'),('Support Precision','Unterstützungspräzision','status_resistance'),('Living Shelter','Lebender Schutz','shield_power')]),
('martial_artist',[('Critical Technique','Kritische Technik','crit'),('Defensive Technique','Defensive Technik','defense'),('Measured Force','Gemessene Kraft','attack'),('Rapid Footwork','Schnelle Beinarbeit','evasion')]),
('gadgeteer',[('Modular Systems','Modulare Systeme','accuracy'),('Support Matrix','Unterstützungsmatrix','healing_power'),('Defensive Interface','Defensives Interface','shield_power'),('Control Algorithms','Kontrollalgorithmen','status_accuracy')]),
('power_armor_specialist',[('Servo Force','Servokraft','attack'),('Reinforced Chassis','Verstärktes Chassis','defense'),('Core Protection','Kernschutz','shield_power'),('Reactor Stamina','Reaktorausdauer','hp')]),
('illusionist',[('Prismatic Mirage','Prismatisches Trugbild','status_accuracy'),('Mirror Evasion','Spiegelausweichen','evasion'),('Mental Veil','Mentaler Schleier','resistance'),('Illusion Force','Illusionskraft','attack')]),
('time_manipulator',[('Chronal Speed','Chronales Tempo','initiative'),('Temporal Control','Temporale Kontrolle','status_accuracy'),('Time Shield','Zeitschild','shield_power'),('Precise Timelines','Präzise Zeitlinien','accuracy')]),
('voidwalker',[('Void Force','Leerenkraft','attack'),('Phase Escape','Phasenflucht','evasion'),('Reality Control','Realitätskontrolle','status_accuracy'),('Eventide Veil','Dämmerungsschleier','resistance')]),
('biomancer',[('Living Recovery','Lebende Erholung','healing_power'),('Organic Resilience','Organische Widerstandskraft','hp'),('Bio Control','Biokontrolle','status_accuracy'),('Symbiotic Field','Symbiontenfeld','shield_power')]),
('summoner',[('Familiar Force','Vertrautenkraft','attack'),('Astral Support','Astrale Unterstützung','healing_power'),('Spirit Protection','Geisterschutz','shield_power'),('Ritual Control','Ritualkontrolle','status_accuracy')]),
('sonic',[('Resonant Force','Resonanzkraft','attack'),('Harmonic Precision','Harmonische Präzision','accuracy'),('Wave Control','Wellenkontrolle','status_accuracy'),('Rapid Frequency','Schnelle Frequenz','initiative')]),
('power_nullifier',[('Selective Suppression','Selektive Unterdrückung','status_accuracy'),('Dampening Resistance','Dämpfungsresistenz','status_resistance'),('Null Defense','Nullverteidigung','defense'),('Energy Control','Energiekontrolle','accuracy')]),
('mimic',[('Adaptive Precision','Adaptive Präzision','accuracy'),('Mirrored Evasion','Gespiegeltes Ausweichen','evasion'),('Echo Force','Echokraft','attack'),('Reflective Guard','Reflektierende Wache','defense')])]
def talent_effect(stat,amount,mode=None,label=None):
    if mode is None:mode='relative' if stat in ['hp','attack','defense','initiative','healing_power','shield_power'] else 'add'
    if label is None:
        label=translabel(stat)
        if stat in stats_de:tr(label,stats_de[stat])
    return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[]
for cl,paths in TALENT_PATHS:
    c=next(r for r in CLASS if r[0]==cl);_,name,ger,role,_,_,typ,typ2,res,*_=c
    tid='as_tree_'+cl;title=tr(name+' Specialization',ger+'-Spezialisierung')
    foundation={'id':tid+'_basis','name':tr(name+' Foundation',ger+'-Grundlage'),'description':tr('The foundation for all four independent specialization paths.','Grundlage für alle vier unabhängigen Spezialisierungen.'),'position':dict(x=475,y=45),'cap':2,'cost':1,'level':1,'rank':1,'requires':[],
        'effects':[talent_effect('initiative',.009)],'icon_prompt':'Centered original superpower foundation icon on neutral gray'}
    nodes=[foundation]
    for i,(label,g,stat) in enumerate(paths):
        tr(label,g);x=110+i*245;nid=tid+'_path'+str(i);nm=tr(name+' '+label,ger+' '+g)
        nodes.append({'id':nid,'name':nm,'description':tr('Develop '+label.lower()+' through controlled bonuses.','Entwickle '+g+' durch begrenzte Boni.'),'position':dict(x=x,y=200),'cap':3,'cost':1,'level':8,'rank':1,
            'requires':[{'id':foundation['id'],'ranks':1}],'effects':[talent_effect(stat,.018 if stat not in ['crit','evasion','accuracy'] else .014)],
            'icon_prompt':nm+', one centered abstract superhero specialization icon on neutral medium gray'})
        cap_label=tr(nm+' Mastery',ger+' '+g+'-Meisterschaft')
        extras=[];primary_res=res.split()[0];secondary_res=res.split()[-1]
        if i==0:extras=[talent_effect('damage_bonus:'+typ,.075,'add',tr(typ.title()+' damage',de[typ]+'-Schaden'))]
        elif i==1:extras=[talent_effect('opening_shield',.065,'add',tr('Opening Shield','Startschild'))]
        elif i==2:extras=[talent_effect('status_resistance',.038,'add',tr('Status Resistance','Statusresistenz'))]
        else:extras=[talent_effect('resource_regen:'+primary_res,1,'add',tr('Resource Regeneration','Ressourcenregeneration')),talent_effect('resource_max:'+secondary_res,1,'add',tr('Resource Capacity','Ressourcenkapazität'))]
        nodes.append({'id':nid+'_mastery','name':cap_label,'description':tr('Exclusive advanced focus on '+label.lower()+'.','Exklusive fortgeschrittene Spezialisierung auf '+g+'.'),
            'position':dict(x=x,y=405),'cap':1,'cost':2,'level':27,'rank':2,'requires':[{'id':nid,'ranks':2}],'effects':[talent_effect(stat,.026),*extras],'exclusive_group':tid+'_exclusive',
            'icon_prompt':cap_label+', centered original superhero talent crest, metallic enamel and neutral gray'})
    TREES.append(dict(id=tid,name=title,description=tr(title+': choose one of four distinct masteries.',ger+'-Spezialisierung: wähle eine von vier Meisterschaften.'),classes=[cl],groups=[],cap=14,nodes=nodes,
        icon_prompt=name+' superhero talent crest, centered on neutral grey',background_prompt='Dark geometric comic interface with subtle halftone and dramatic diagonal lines, low contrast behind interactive tree'))
for i,(id,name,ger,*_) in enumerate(ORIGINS):
    tid='as_origin_'+id;title=tr(name+' Origin Potential',ger+'-Ursprungspotenzial')
    strong=ORIGINS[i][9]
    nodes=[{'id':tid+'_basis','name':tr(name+' Origin Adaptation',ger+'-Ursprungsanpassung'),'description':tr('Develop a bounded source-specific resistance, independent of biological ancestry.','Entwickle eine begrenzte quellenspezifische Resistenz, unabhängig von biologischer Abstammung.'),'position':dict(x=320,y=45),'cap':2,'cost':1,'rank':1,'level':1,'requires':[],
        'effects':[talent_effect('damage_resistance:'+strong,.035,'add',tr(strong.title()+' resistance',de[strong]+'-Resistenz'))],
        'icon_prompt':name+' unique power origin crest, neutral gray'}]
    nodes.append({'id':tid+'_ward','name':tr(name+' Origin Resilience',ger+'-Ursprungswiderstandskraft'),'description':tr('Bounded inherent power resilience.','Begrenzte Widerstandskraft der eigenen Kräfte.'),'position':dict(x=320,y=220),'cap':3,'cost':1,'rank':1,'level':8,'requires':[{'id':nodes[0]['id'],'ranks':1}],'effects':[talent_effect('status_resistance',.018,'add')],'icon_prompt':'Centered superhero power-origin ward symbol on gray'})
    TREES.append(dict(id=tid,name=title,description=tr(title+' conveys power-specific adaptation, not species or alignment.',ger+'-Ursprungspotenzial beschreibt Kräfteentwicklung, nicht Spezies oder Gesinnung.'),classes=[],groups={'power_origin':[id]},cap=7,nodes=nodes,icon_prompt=name+' centered original power-source emblem, gray',background_prompt='Faint dark comic halftone texture and original power source iconography, low contrast'))
existing_talents=OUT/'content/talents.json'
prior_awakenings=[t for t in json.loads(existing_talents.read_text()).get('trees',[]) if t['id'].startswith('aw_')] if existing_talents.exists() else []
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES+prior_awakenings})
# Explicit original character and environment prompts; rendering media remains
# independently editable. Western Comic is the selected built-in default.
prompts={
'character_portrait':'$supernatural. $subject. $traits. Profession: $archetype. One adult original Ascendant superhero, antihero, neutral or villain of an original alternate modern world. Preserve exact biological species, power manifestation and individual identity. Original costume silhouette, varied modern protective materials and individualized geometric emblem; do not imitate any existing superhero costume, logo, franchise likeness or recognizable design. Distinct visible aura, energy, organic, mechanical or mental effects as supplied. No forced capes or masks; preserve anatomical details. Dramatic readable silhouette, no lettering or watermark.',
'identity_context':'Biological species: $group_name ($group_label); origin location: $origin. $traits. Separately chosen power origin, alignment and organization describe powers and relationships, never replace assigned biological identity. Explicit original nonhuman morphology remains visible, including pure energy, elemental, crystal, alien, holographic, mechanical or symbiotic features.',
'biography_system':'Write original fictional lore for Ascendant – Age of Superhumans, an independent alternate modern world of powered individuals, civic protectors, scientists, explorers, artificial minds, autonomous communities and rival organizations. Preserve assigned civilian first_name, last_name and assigned_alias exactly. Preserve the supplied biological species, origin of power, specific anatomy/form, class, alignment, organization, costume identity, personal traits and mechanical facts. Do not equate origin or species with morality. Artificial, cosmic and elemental entities do not require a normal human childhood. Describe a distinctive formative event, prior occupation or commissioning history, origin of powers, relationship with the public and affiliation, weakness, moral conflict, personal motivation, reason for alias, and goals in concise original lore. Do not assign new traits, statistics, skills, powers or items beyond supplied facts. Do not borrow recognizable names, characters, logos, stories or costumes from existing franchises. Return exactly one complete JSON object containing first_name, last_name, alias, description, personality, biography (2-4 sentences), motivation, quote, specialization_tags (array of short strings). No markdown or real-world technical harm instructions.',
'biography_user':'Ascendant: write one unique mature fictional powered character in $language. Preserve exact assigned civilian name and alias, biological species, power origin, visible morphology, class, independent alignment, organizational affiliation and supplied traits. Give distinctive original power history, public relationship, personal weakness, moral conflict and ambition. Do not invent gameplay values, powers, abilities or traits; no existing franchise names. Return complete JSON only. Individual facts: $facts',
'local_bio':{'description':'A $species $archetype from $origin, one of the $faction.','biography':'$name established a place in the changing communities of $origin and cultivates the discipline of the $archetype. Their $subtype identity shaped an individual perspective; now they must decide what responsibility means in a world transformed by extraordinary powers.','motivation':'$motivation.','quote':'A power does not tell you who to become. That choice remains yours.'},
'avatar_default':'An original mature Ascendant world operations coordinator in individualized midnight blue utility attire with simple abstract emblem, Meridian City command center.',
'profile_portrait':'WORLDBOUND PROFILE AVATAR. Square centered profile-safe image of $subject. Original Ascendant modern operations center with skyline and discreet geometric lighting, no text or existing franchise designs.',
'item_portrait':'WORLDBOUND GEAR ITEM. One unique fictional superhero inventory object: $name. $visual. Slot $slot; rarity $rarity. $category_prompt. Entire single object precisely centered horizontally and vertically with 12% empty space from each edge. Longest dimension 70–75%, no cropping. Neutral medium gray #808080 studio background, bold legible material contrast, original futuristic, organic, arcane, cosmic or engineered design, no lettering, extra props, people, schematic instructions, existing franchise logos or watermark.',
'item_system':'Write original Ascendant fictional item flavor text. Describe supplied object itself, its appearance, material, provenance or reputation in 2-3 concise sentences. Preserve exact assigned name, category and visual definition. No invented combat stats, effects, real-world technical instructions or new mechanics. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested flavor text, personality Inanimate, biography Fictional item, motivation None, quote empty string, specialization_tags empty array.',
'item_user':'WORLDBOUND_GEAR_DESCRIPTION. In $language write 2-3 sentences of original Ascendant lore in description. Retain exact name, category and visual traits; no invented stats, powers, effects or procedures. Item: $facts',
'relationship_system':'Write a short fictional shared history of two original Ascendant powered individuals. Respect their assigned civilian names and aliases, biological species, power origins, actual anatomy, subtypes, classes, alignment, home location, independent organizations and relationship type. Species, origin, affiliation and alignment do not predetermine outcomes. Do not invent gameplay events, abilities or statistics. Return one complete JSON object with first_name Shared, last_name History, alias empty string, description (2-4 sentences), personality Fictional relationship, biography Fictional shared history, motivation Develop their story, quote empty string, specialization_tags empty array.',
'relationship_user':'WORLDBOUND_RELATIONSHIP_STORY. Original Ascendant shared history in $language. Retain both names, species, origins and relationship exactly. Context: $facts',
'icon':'WORLDBOUND ASSET ICON. A single bold geometric original superhero $category emblem representing $label. $description. Clearly recognizable centered silhouette with full margin, medium gray background, no lettering, no other props or recognizable existing franchise logo.',
'reward_background':'WORLDBOUND LOCATION BACKGROUND. Wide 16:9 modern superhero world environment for $label. $description. Dark navy, electric blue and gold accents, quiet open foreground for interface text. No portraits, people, lettering or watermark.',
'location_background':'WORLDBOUND LOCATION BACKGROUND. Wide panoramic original superhuman world scene for $label. Location: $scene. Atmosphere: $description. Distinct city, research, cosmic, alternate dimension or natural environment with dramatic directional light; uncluttered central/lower foreground for combat interface, no people, no readable lettering.',
'enemy_prefix':'WORLDBOUND ENEMY PORTRAIT. $portrait. Keep every explicitly stated alien, energy, superpower, mechanical, elemental or organic feature visible. Original costume motifs only.',
'enemy_fallback':'WORLDBOUND ENEMY PORTRAIT. Original mature superhuman opponent $name, $archetype. Respect supplied category and characteristic anatomy, individual original costume or ordinary clothing, balanced square portrait showing actual silhouette, no existing franchise characters or lettering.',
'boss_portrait':'WORLDBOUND BOSS PORTRAIT. Original powerful superhuman adversary $label. $hint. Profession: $archetype. $description. Faithfully show precisely described anatomy; for large mechanical or cosmic entities show the full distinctive articulated or luminous silhouette and nonhuman structures, use appropriate pulled back framing. Dramatic original fictional environment, no existing franchise designs, no lettering or graphic injury.',
'boss_hints':{'default':'distinct original superhuman adversary with exactly supplied humanoid, nonhuman, artificial, elemental, cosmic or dimensional anatomy'},
'summon_portrait':'WORLDBOUND SUMMON PORTRAIT. A single original Ascendant fictional temporary companion $label. $description. Preserve full distinctive shape and material, centered square against atmospheric original power backdrop. No unrelated humans, letters or existing franchise likeness.',
'asset_lore_system':'Write 2-3 sentences of original fictional Ascendant setting lore about supplied material, item, cosmic relic, technology or temporary companion. Preserve exact label, actual appearance and established description. No invented gameplay stats, effects, recipes, or real-world technical instructions. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested text, personality Inanimate, biography Fictional catalog entry, motivation None, quote empty string, specialization_tags empty array.',
'asset_lore_user':'WORLDBOUND_ASSET_DESCRIPTION. Ascendant catalog lore in $language. Keep the assigned label and supplied facts; no numerical effects, recipe procedures or gameplay changes. Catalog entry: $facts',
'portrait_traits':[k for k in appearance if k not in ['origin','personality','training_background','motivation','faith','magic_affinity']]}
cat=orig('prompts/prompts.json')['catalog']
cat.update(ability_description='Original Ascendant superpower ability $name ($category), $description. Single symbolic fictional combat action, high contrast, not an instruction diagram.',
  class_description='A single readable original superpower vocation insignia for $name, $description.',
  status_description='A single legible color-coded combat status emblem for $name ($kind), depict its distinct fictional effect.',
  faction_description='One original biological lineage or heroic organization insignia of theme $theme, accent $color. $description.',
  custom_faction_description='Original superhuman faction insignia of $name. $description. Accent color $color.',
  chapter_description='$story',rarity_description='Original $name rank $rank metallic Awakening Signal with luminous star motifs and readable geometric silhouette.',
  species_description='One original biological species insignia of $name, retain actual morphology: $description.',
  damage_description='Single original superpower damage glyph of $name: $description. Color-coded fantastical combat symbol.',
  damage_art={k:[k.title(),'One distinct centered original superpower symbol of '+v+', on medium neutral gray'] for k,v in zip(dmg,['physical impact burst','kinetic motion arc','abstract ballistic pulse','orange flame','blue ice crystal','yellow electric arc','concentric sonic wave','green toxic drop','radiation starburst','violet mental waves','floating geometric objects','folded gravitational rings','blue energy pulse','cosmic starfield spark','arcane sigil','dark dimensional rift','temporal ripple','swirling wind currents'])},
  category_description='One isolated original superhero inventory category icon for $name: $description.',
  talent_description='A distinctive original geometric superpower talent glyph for $name: $description.',
  talent_tree_description='A distinctive original modern superhero vocation constellation crest for $name: $description.',
  achievement_description='A single original superhero honor medallion celebrating $name: $description.',
  fame_description='A single original organization reputation crest for $name: $description.',
  craft_station_description='A single distinct original research station insignia for $name: $description.',
  craft_category_description='A single high-contrast crafting specialization glyph for $name: $description.',
  recipe_description='An isolated original fictional specification token or crafted-result crest for $name: $description, no schematic instructions.',
  socket_description='One isolated futuristic connector or arcane setting emblem for $name: $description.',
  component_description='One isolated original futuristic insert or cosmic crystal icon for $name: $description.',
  enchantment_description='A single original upgrade glyph representing $name: $description.',
  resource_description='One centered original superhero resource emblem for $name: $description.',
  item_set_description='One cohesive original geometric crest representing Ascendant equipment set $name: $description.')
worlddata=ROOT/'scripts/ascendant_world_data'
def maybe(file):
    p=worlddata/file
    return json.loads(p.read_text()) if p.is_file() else {}
worldcat=maybe('catalog.json');cat.update(worldcat)
for k,label in [('male','Masculine Signal'),('female','Feminine Signal'),('class','Class Signal'),('custom','Custom Signal')]:
    cat['token_art'].setdefault(k,[label,'One centered original geometric Awakening Signal insignia with luminous star motif, medium gray'])
prompts['catalog']=cat
out('prompts/prompts.json',prompts)
worldtheme=maybe('theme.json')
shared_assets={}
for sc in worldtheme.get('scenes',{}):
    if (OUT/'assets'/f'{sc}.svg').exists():shared_assets['generic:'+sc]=f'{sc}.svg'
for gid,*_ in GOV:
    if (OUT/'assets'/f'organization_{gid}.svg').exists():shared_assets['group:organization:'+gid]=f'organization_{gid}.svg'
out('content/generation.json',{'defaults':{},'workflow_profiles':{},'prompt_prefix':'','prompt_suffix':'','image_formats':{'portrait':'jpeg','item':'jpeg','icon':'jpeg','background':'jpeg'},'artstyle':'western-comic','shared_assets':shared_assets})
# Distinct dark navy comic look with energetic electric-blue, purple and gold
# accents. Retain responsive modern components and readable contrast.
theme=orig('config/theme.json')['theme']
def palette_color(s):
    if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{6,8}',s):return s
    r,g,b=(int(s[i:i+2],16)/255 for i in [1,3,5]);h,l,sat=colorsys.rgb_to_hls(r,g,b)
    if l<.25:r,g,b=colorsys.hls_to_rgb(.65 if h<.65 else .73,max(.018,l*.78),min(.68,max(.23,sat*.76)))
    elif .04<h<.18 and sat>.28:r,g,b=colorsys.hls_to_rgb(.58,min(.86,l*1.03),min(.85,max(.4,sat)))
    elif sat<.2:r,g,b=colorsys.hls_to_rgb(.62,l,sat)
    else:return s
    return '#'+''.join(f'{int(max(0,min(1,x))*255):02x}' for x in [r,g,b])+s[7:]
theme.update(stylePreset='themed',background='#080c22',text='#f3f5ff',accent='#65c5ff',secondary='#bf83ff',panel='#151e3b',border='#47538a',sidebar='#090d25',header='#12183c',buttonStart='#69c7ff',buttonEnd='#6970dd',buttonText='#081322',muted='#c0c6e2',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',
    rarityColors=['#bac7d0','#82cda7','#68c9f5','#be9bfa','#ffd275','#f3a5e8'],colors={k:palette_color(v) for k,v in theme.get('colors',{}).items()},
    vfxPalette={k:[a,b] for k,a,b in [('physical','slash','#eedfc0'),('kinetic','sparks','#c7ddff'),('ballistic','arrow','#f4e3bf'),('fire','flame','#ff9e59'),('frost','ice','#8ee9ff'),('electrical','electric','#f2e274'),('sonic','wave','#8e7bf7'),('toxic','toxin','#9bd46d'),('radiation','rays','#b2f981'),('psychic','mind','#e4afff'),('telekinetic','vortex','#d3c5ff'),('gravitational','vortex','#9db8d9'),('energy','rays','#5deaff'),('cosmic','arcane','#c4a4ff'),('arcane','arcane','#aa98ff'),('void','shadow','#9a69cf'),('temporal','arcane','#ffe689'),('wind','vortex','#c2e9f4'),('healing','heal','#80f4bb'),('barrier','guard','#52dcfb'),('summon','portal','#b3dcff'),('burning','flame','#ff9e59'),('cloaked','shadow','#99acd8')]})
theme.update(worldtheme)
term_pairs=[
('WORLD','ASCENDANT','ASCENDANT'),('PERSONAL NETWORK // OFFLINE','HERO NETWORK // OFFLINE','HELDENNETZ // OFFLINE'),
('Headquarters','Operations Center','Einsatzzentrale'),('YOUR HEADQUARTERS /','YOUR OPERATIONS CENTER /','DEINE EINSATZZENTRALE /'),('Your city. Your people. Your destiny.','An awakened world. Your powers. Your choice.','Eine erwachte Welt. Deine Kräfte. Deine Entscheidung.'),
('Recruit','Acquire Hero','Held anwerben'),('Recruitment','Hero Acquisition','Heldengewinnung'),('Recruits','Superhumans','Supermenschen'),('Roster','Superhuman Registry','Supermenschenregister'),('Your recruits','Your superhumans','Deine Supermenschen'),('Select recruits','Select superhumans','Supermenschen wählen'),
('Tokens','Awakening Signals','Erweckungssignale'),('Campaign','World Chronicles','Weltchroniken'),('Training','Power Training','Kräftetraining'),('Training arena','Power Simulation','Kräftesimulation'),
('Inventory','Arsenal','Arsenal'),('Quartermaster','Arsenal Curator','Arsenalverwalter'),('Loot & gear','Salvage & Equipment','Bergungsgut und Ausrüstung'),('Black Market','Underground Exchange','Untergrundbörse'),('Black market','Underground Exchange','Untergrundbörse'),
('Factions','Organizations','Organisationen'),('Faction','Species lineage','Spezieslinie'),('Faction reputation','Organization Standing','Organisationsansehen'),('Faction bonus','Organization cohesion','Organisationszusammenhalt'),('Faction credits','Organization Credits','Organisations-Credits'),('faction credits','organization credits','Organisations-Credits'),
('Faction shop','Organization Exchange','Organisationsbörse'),('Faction supply cache','Organization supply cache','Organisationsvorräte'),('Faction contracts','Organization Assignments','Organisationsaufträge'),('Daily faction contract','Daily organization assignment','Täglicher Organisationsauftrag'),('Weekly faction contract','Weekly organization assignment','Wöchentlicher Organisationsauftrag'),
('Compatible factions','Compatible species','Kompatible Spezies'),('Faction requirement not met','Species or origin requirement not met','Spezies- oder Ursprungsanforderung nicht erfüllt'),('Custom families','Custom teams','Eigene Teams'),('Families & syndicates','Teams & networks','Teams und Netzwerke'),('Family','Team','Team'),('Families','Teams','Teams'),
('Dungeons','Threat Zones','Bedrohungszonen'),('Raids','Megathreats','Megabedrohungen'),('Tower','Infinity Protocol','Unendlichkeitsprotokoll'),('Endgame Tower','Infinity Protocol','Unendlichkeitsprotokoll'),
('Contracts','Assignments','Aufträge'),('Expeditions','Field Operations','Feldeinsätze'),('Bounties','Nemesis Hunts','Erzfeindjagden'),('Daily bounty','Daily Nemesis Hunt','Tägliche Erzfeindjagd'),('Rotating Challenges','World Challenges','Weltherausforderungen'),
('Daily Boss','Daily Megathreat','Tägliche Megabedrohung'),('Weekly Challenges','Weekly Challenges','Wöchentliche Herausforderungen'),('Workshop','R&D Laboratory','F&E-Labor'),('Equipment workshop','R&D Laboratory','F&E-Labor'),
('Promotion points','Ascension Points','Aufstiegspunkte'),('PROMOTION POINTS','ASCENSION POINTS','AUFSTIEGSPUNKTE'),('Training points','Training Points','Trainingspunkte'),('TRAINING POINTS','TRAINING POINTS','TRAININGSPUNKTE'),('PP','AP','AP'),('TP','TP','TP'),
('Faction emblems','Lineage emblems','Abstammungssymbole'),('All factions','All lineages','Alle Abstammungen'),('City factions','Organizations','Organisationen'),('Every recruit has a permanent affiliation. Fight with their members to earn reputation and faction credits. Team bonuses depend on the number of matching teammates.','Every recruit has an independent organization, power origin, alignment and biological identity. Fight with affiliated personnel to build organization standing.','Jede Person hat unabhängige Organisation, Kräfteursprung, Gesinnung und biologische Identität. Kämpfe mit Mitgliedern einer Organisation, um Ansehen aufzubauen.'),
('Generated art & icons','Generated superhero art & icons','Generierte Superheldenbilder und Symbole'),('Species','Species','Spezies'),('Supernatural traits','Inherited morphology','Vererbte Morphologie'),('Manifestation','Manifestation','Erscheinungsform'),('Species icons','Species icons','Speziessymbole'),
('PERSONNEL DOSSIER','SUPERHUMAN DOSSIER','SUPERMENSCHENAKTE'),('Your adventurer','Your superhuman','Dein Supermensch'),('Crafting','Research & Development','Forschung und Entwicklung'),('Material definitions','Material catalog','Materialkatalog'),('Equipment modifications','Power and equipment modifications','Kräfte- und Ausrüstungsmodifikationen'),
('Promotion Points','Ascension Points','Aufstiegspunkte'),('Training Credits','Training Points','Trainingspunkte'),('Standard Token','Standard Awakening Signal','Standard-Erweckungssignal'),('Elite Token','Elite Awakening Signal','Elite-Erweckungssignal'),('Legendary Token','Legendary Awakening Signal','Legendäres Erweckungssignal'),('Mythic Token','Mythic Awakening Signal','Mythisches Erweckungssignal'),('Rare Token','Rare Awakening Signal','Seltenes Erweckungssignal'),('Epic Token','Epic Awakening Signal','Episches Erweckungssignal'),
('Arena','Power Arena','Kräftearena'),('Collection','Superhuman Archives','Supermenschenarchiv'),('Achievements','Legendary Feats','Legendäre Taten'),('Character Promotion','Power Ascension','Kräfteaufstieg'),('Promote','Ascend','Aufsteigen'),
('Power Origin','Power Origin','Kräfteursprung'),('Alignment','Alignment','Gesinnung'),('Organization','Organization','Organisation'),('Crisis Events','City Crises','Stadtkrisen')]
terminology={'en':{k:v for k,v,_ in term_pairs},'de':{k:g for k,_,g in term_pairs}}
for _,en,g in term_pairs:tr(en,g)
out('config/theme.json',{'theme':theme,'terminology':terminology})
de.update(maybe('de.json'))
for en,ger in [('Outsider','Außenseiter'),('Contact','Kontakt'),('Affiliate','Partner'),('Operative','Einsatzkraft'),('Representative','Repräsentant'),('Luminary','Koryphäe'),('Organization Supply Cache','Organisationsvorräte'),
('Strength','Stärke'),('Vitality','Vitalität'),('Agility','Beweglichkeit'),('Dexterity','Geschicklichkeit'),('Intelligence','Intelligenz'),('Perception','Wahrnehmung'),('Charisma','Charisma'),('Endurance','Ausdauer'),('Willpower','Willenskraft'),('Discipline','Disziplin'),('Common','Gewöhnlich'),('Uncommon','Ungewöhnlich'),('Rare','Selten'),('Epic','Episch'),('Legendary','Legendär'),('Mythic','Mythisch')]:
    tr(en,ger)
# Explicit narrative relations between organizations are information, not moral
# constraints or a second faction system.
relations={
'aegis_initiative':{'nightwatch':'Cooperates on independent civilian rescue.','omega_directorate':'Tense oversight negotiations about transparency.','obsidian_assembly':'Opposes destabilizing concentration of power.'},
'nightwatch':{'aegis_initiative':'Shares emergency coordination while retaining independence.','iron_syndicate':'Exchanges information reluctantly.','omega_directorate':'Disagrees on surveillance and individual freedom.'},
'horizon_institute':{'project_chimera':'Demands accountability for hidden research.','astral_covenant':'Shares data on stellar anomalies.','aegis_initiative':'Collaborates on rescue research.'},
'ascendant_order':{'omega_directorate':'Debates legal representation and control.','obsidian_assembly':'Internal divisions over ambitions and civic responsibility.','aegis_initiative':'Sometimes coordinates public diplomacy.'},
'obsidian_assembly':{'ascendant_order':'Rivals for political influence.','iron_syndicate':'Trades discoveries through fragile agreements.','nightwatch':'Quietly contests urban influence.'},
'project_chimera':{'horizon_institute':'Conflicted relationship rooted in reform and past secrecy.','omega_directorate':'Disagrees about state research supervision.','iron_syndicate':'Competing interest in fictional research artifacts.'},
'omega_directorate':{'aegis_initiative':'Negotiates emergency response jurisdiction.','nightwatch':'Limited cooperation despite disagreement.','ascendant_order':'Political rivals over autonomy.'},
'astral_covenant':{'horizon_institute':'Shares cosmic observations.','arcane_circle':'Joint study of dimensional phenomena.','obsidian_assembly':'Concerned about cosmic artifacts being monopolized.'},
'arcane_circle':{'astral_covenant':'Cooperates on dimensional gateways.','horizon_institute':'Advises researchers on arcane anomalies.','project_chimera':'Cautions against the misuse of relics.'},
'iron_syndicate':{'obsidian_assembly':'Transactional alliance with divergent goals.','nightwatch':'Unreliable information-sharing.','horizon_institute':'Competes over unusual discoveries.'}}
gearsets=json.loads((OUT/'content/gear_rules.json').read_text()).get('sets',{})
for gid,g in factions_doc['reputation_factions'].items():
    if g['set_id'] in gearsets:g['set_name']=gearsets[g['set_id']]['name']
    g['relations']=relations[gid]
out('content/factions.json',factions_doc)
out('locales/de.json',de)
out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json')
manifest.update(id='ascendant',name='Ascendant – Age of Superhumans',version='1.0.0',engine_versions=['1.6.x'],
    description='Discover original superhero identities, awaken new powers, form independent organizations and protect or challenge a changing modern world.',
    long_description='An original modern superhero universe with seven biological ancestries, twelve independent power origins, four alignments, ten organizations, personal costumes and layered progression.',
    genre='Superhero / Modern Comic',content={**manifest['content'],'identity_rules':'content/identity_rules.json','awakening':'content/awakening.json','chronicle':'content/chronicle.json'})
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x not in ['groupings']]+['groupings','identity','awakening','chronicle','nemesis','crises','traits','potential','expedition_vehicles']))
# These are authored by the separate Awakening/Chronicle workstream; do not
# overwrite completed configurations on a core regeneration.
for key in ['awakening','chronicle']:
    if not (OUT/'content'/f'{key}.json').exists():out(f'content/{key}.json',{'enabled':False})
out('manifest.json',manifest)
print(f'Ascendant: {len(profiles)} lineages, {len(origin_members)} power origins, {len(alignment_groups)} alignments, {len(power_members)} organizations, {len(classes)} classes, {len(ability_defs)} skills, {len(status_defs)} statuses, {len(TREES)} base talent trees; world metadata={"merged" if worldcat else "pending"}')
# Reproduce the final bilingual catalog on a clean authoring run as well.
import runpy
runpy.run_path(str(ROOT/'scripts/localize_ascendant_core.py'))
