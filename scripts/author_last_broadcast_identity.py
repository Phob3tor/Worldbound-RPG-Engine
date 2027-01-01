#!/usr/bin/env python3
"""Authored identities for an original analog-television world."""
from pathlib import Path
import json,re,copy
R=Path(__file__).resolve().parents[1]
OUT=R/'modules/last_broadcast';OLD=R/'modules/great_expedition'
def orig(p):return json.loads((OLD/p).read_text())
def write(p,x):
 f=OUT/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
L={x:{} for x in ('en','de','fr','es','it')}
def tr(en,de=None,fr=None,es=None,it=None):
 for key,value in zip(L,(en,de,fr,es,it)):
  L[key][en]=value or en
 return en
C=[
 ('News Anchor','Nachrichtensprecher','Présentateur du journal','Presentador de noticias','Conduttore del notiziario','support','controller','psychological','focus','charisma discipline perception','A studio desk and careful, authoritative delivery.'),
 ('Field Reporter','Außenreporter','Reporter de terrain','Reportero de campo','Inviato','support','damage','physical','focus','agility perception charisma','A weathered field jacket and a portable analog microphone.'),
 ('Weather Presenter','Wettermoderator','Présentateur météo','Presentador del tiempo','Conduttore meteo','controller','support','electrical','broadcast_energy','intelligence charisma perception','An original hand-drawn weather board and a patterned tie or jacket.'),
 ('Talk Show Host','Talkshow-Moderator','Animateur de talk-show','Conductor de tertulia','Conduttore di talk show','healer','support','psychological','dramatic_momentum','charisma willpower discipline','Warm and attentive conversation beside a fabric studio chair.'),
 ('Investigative Journalist','Investigativjournalist','Journaliste d’enquête','Periodista de investigación','Giornalista investigativo','controller','damage','psychological','focus','perception intelligence discipline','A battered notebook and a practical tape recorder.'),
 ('Cartoon Hero','Zeichentrickheld','Héros animé','Héroe animado','Eroe animato','damage','tank','cartoon','dramatic_momentum','strength agility dexterity','A striking, original silhouette and a bold two-color costume.'),
 ('Cartoon Villain','Zeichentrickschurke','Méchant animé','Villano animado','Cattivo animato','damage','controller','cartoon','broadcast_energy','intelligence charisma willpower','A theatrical silhouette, playful angles and exaggerated expression.'),
 ('Animated Trickster','Animierter Trickser','Farceur animé','Embaucador animado','Burlone animato','controller','damage','cartoon','dramatic_momentum','agility dexterity charisma','Elastic posture and a distinctive visual joke in the silhouette.'),
 ('Cartoon Inventor','Zeichentrickerfinder','Inventeur animé','Inventor animado','Inventore animato','support','summoner','cartoon','broadcast_energy','intelligence dexterity discipline','An improbable but harmless illustrated contraption and inventive personality.'),
 ('Cartoon Sidekick','Zeichentrickbegleiter','Compagnon animé','Compañero animado','Spalla animata','healer','support','cartoon','dramatic_momentum','charisma agility willpower','A memorable compact shape and bright supportive demeanor.'),
 ('Creature Performer','Kreaturendarsteller','Interprète de créature','Intérprete de criatura','Interprete di creatura','tank','damage','physical','dramatic_momentum','vitality endurance strength','An original practical-effects silhouette made with handcrafted materials.'),
 ('Horror Protagonist','Horrorhauptfigur','Protagoniste d’horreur','Protagonista de terror','Protagonista horror','damage','support','physical','focus','perception endurance strength','An expressive actor in worn period costume beneath atmospheric set lighting.'),
 ('Midnight Monster','Mitternachtsmonster','Monstre de minuit','Monstruo de medianoche','Mostro di mezzanotte','tank','damage','spectral','broadcast_energy','strength vitality willpower','Unmistakable fictional monster morphology and textured theatrical surface.'),
 ('Spectral Performer','Spektraldarsteller','Interprète spectral','Intérprete espectral','Interprete spettrale','damage','controller','spectral','broadcast_energy','willpower intelligence agility','A distinctly supernatural silhouette of translucent film imagery.'),
 ('Practical Effects Specialist','Tricktechnik-Spezialist','Spécialiste des effets','Especialista en efectos','Specialista degli effetti','support','healer','kinetic','focus','intelligence dexterity discipline','A harmless workshop prop, hand-painted miniatures and artistry.'),
 ('Commercial Presenter','Werbemoderator','Présentateur publicitaire','Presentador publicitario','Presentatore pubblicitario','support','healer','psychological','focus','charisma dexterity discipline','Cheerful front-facing product-presentation posture with a fictional prop.'),
 ('Product Mascot','Produktmaskottchen','Mascotte publicitaire','Mascota de producto','Mascotte pubblicitaria','tank','support','cartoon','dramatic_momentum','vitality charisma strength','A completely original bright geometric promotional mascot.'),
 ('Infomercial Host','Dauerwerbesendung-Moderator','Animateur de téléachat','Presentador de teletienda','Conduttore di televendita','healer','support','dramatic','focus','charisma intelligence discipline','An expressive presenter demonstrating an invented gadget.'),
 ('Game Show Host','Quizshow-Moderator','Animateur de jeux','Presentador de concursos','Conduttore di quiz','controller','support','dramatic','dramatic_momentum','charisma perception agility','A dramatic stage outfit and original colorful score display.'),
 ('Comedy Performer','Komödiendarsteller','Interprète comique','Intérprete cómico','Interprete comico','support','controller','dramatic','dramatic_momentum','charisma agility dexterity','An expressive comic pose with an original practical costume detail.'),
 ('Action Hero','Actionheld','Héros d’action','Héroe de acción','Eroe d’azione','damage','tank','kinetic','focus','strength agility vitality','An original adventure costume and confident practical stance.'),
 ('Stunt Performer','Stuntdarsteller','Cascadeur','Especialista de acción','Controfigura','damage','tank','kinetic','focus','agility strength endurance','A padded theatrical rehearsal garment, dynamic movement and safe fictional props.'),
 ('Sports Champion','Sportchampion','Champion sportif','Campeón deportivo','Campione sportivo','damage','tank','physical','focus','strength agility endurance','Unbranded historical sporting attire and purposeful athletic pose.'),
 ('Fitness Instructor','Fitnesstrainer','Instructeur de fitness','Instructor de fitness','Istruttore di fitness','healer','support','physical','dramatic_momentum','endurance charisma agility','Colorful original aerobic clothing and enthusiastic posture.'),
 ('Music Performer','Musikdarsteller','Interprète musical','Intérprete musical','Interprete musicale','support','controller','dramatic','dramatic_momentum','charisma dexterity perception','A distinctive invented stage costume and original period musical instrument.'),
 ('Television Scientist','Fernsehwissenschaftler','Scientifique de télévision','Científico televisivo','Scienziato televisivo','support','controller','electrical','broadcast_energy','intelligence perception discipline','Historical fictional laboratory demonstration and a harmless experimental prop.'),
 ('Documentary Presenter','Dokumentarfilm-Moderator','Présentateur documentaire','Presentador documental','Presentatore di documentari','support','damage','psychological','focus','intelligence perception charisma','A practical documentary outfit and period field notebook.'),
 ('Broadcast Technician','Sendetechniker','Technicien de diffusion','Técnico de difusión','Tecnico di trasmissione','healer','support','signal','broadcast_energy','intelligence dexterity discipline','A period control desk with unlabeled dials and an expressive troubleshooting pose.'),
 ('Signal Manipulator','Signalmanipulator','Manipulateur de signal','Manipulador de señales','Manipolatore di segnali','damage','controller','signal','broadcast_energy','intelligence willpower perception','Invented signal-wave motifs, visible analog distortion and original material forms.'),
 ('Static Weaver','Rauschweber','Tisseur de parasites','Tejedor de estática','Tessitore di disturbi','damage','summoner','interference','broadcast_energy','willpower intelligence perception','An original visual silhouette threaded with non-graphic analog static.'),
]
CI=[slug(x[0]) for x in C]
# Forms and independent TV stations. Index lists keep role eligibility inspectable.
human=list(range(0,5))+[11,14,15,17,18,19,20,21,22,23,24,25,26,27,28]
animated=list(range(0,10))+[11,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28]
signal=[10,12,13,16,18,19,24,25,27,28,29]
S=[
 ('live_action_human','Live Action Human','Realfilm-Mensch','Humain en prise de vues réelle','Humano de acción real','Umano dal vero','human','A fictional adult human actor photographed on an analog television set in the 1980s. Natural and individually varied adult human anatomy.','physical',human,[
 ('Studio Veteran','A poised, distinctive studio personality with authentic tailored period attire.'),
 ('Field Correspondent','A practical outdoor figure with a weathered jacket and clear natural facial features.'),
 ('Daytime Regular','A warm expressive presence with soft-focus daytime studio lighting.'),
 ('Prime Time Star','A confident dramatic silhouette with practical film costume.'),
 ('Late Night Guest','An understated character with theatrical side lighting and distinctive period accessories.'),
 ('Stage Professional','A charismatic performer in original period stage clothing.')]),
 ('cel_animated_human','Cel Animated Human','Cel-Animationsmensch','Humain animé sur celluloïd','Humano de animación en cel','Umano animato su cel','cel_human','A traditional hand-painted animation cel showing a clearly hand-drawn adult human character, not a photographic person. Bold drawn outlines, flat painted colors and expressive stylized proportions.','cartoon',animated,[
 ('Action Cel Adventurer','Broad angular contour, graphic two-tone costume and confident Saturday morning action pose.'),
 ('Fantasy Cel Wanderer','Layered hand-painted fantasy attire and flowing inked ornament.'),
 ('Slapstick Character','Elastic drawn proportions, oversized expression and simple comedic color blocks.'),
 ('Science Fiction Cel Pilot','Geometric drawn silhouette and original retro-futuristic animated costume.'),
 ('Educational Cel Presenter','Friendly clean drawn contours with simple instructional motifs.'),
 ('Dark Adventure Cel','Deep flat shadow tones and sharply expressive hand-drawn features.')]),
 ('cartoon_creature','Cartoon Creature','Zeichentrickkreatur','Créature animée','Criatura animada','Creatura animata','stylized_body','A completely original, nonhuman hand-drawn animation cel creature. Its outline, exaggerated nonhuman facial construction and body shapes are visibly painted cartoon artwork, never human realism.','cartoon',[5,6,7,8,9,10,12,16,18,19,20,23,24,25,27,28,29],[
 ('Springhorn','Rounded spring-legged creature with one curled horn and wide inked eyes.'),
 ('Cloudhopper','Fluffy three-lobed sky creature with sweeping tail and no ordinary human body.'),
 ('Ribbonfin','Stylized upright aquatic creature with paperlike fins and a bright drawn tail.'),
 ('Pebblebeak','Compact angular birdlike creature with an expressive polygonal beak.'),
 ('Inkstripe','Long flexible lizardlike body with crisp striped cartoon markings.'),
 ('Moonmoth','Mothlike original animation creature with oversized flat wings and distinct antennae.')]),
 ('animated_robot','Animated Robot','Animierter Roboter','Robot animé','Robot animado','Robot animato','stylized_body','An original hand-painted cel-animation robot constructed from visibly drawn metal panels, ink-outlined joints and geometric articulated parts. No realistic human skin.','electrical',[5,6,7,8,9,16,18,19,20,21,22,24,25,26,27,28,29],[
 ('Dialbot','Round belly with drawn unlabeled analog dials and a small angular head.'),
 ('Clamshell Unit','Broad shell body and flexible corrugated drawn arms.'),
 ('Coilstrider','Thin telescoping cartoon limbs and bright spring joints.'),
 ('Tin Courier','Square riveted torso and colorful hand-painted envelope-shaped panels.'),
 ('Orb Mechanic','Curved floating body with small articulated maintenance arms.'),
 ('Panel Sprite','Compact drawn CRT-like head with invented geometric expression symbols.')]),
 ('stop_motion_entity','Stop-Motion Entity','Stop-Motion-Wesen','Entité en stop-motion','Entidad de stop motion','Entità in stop motion','stylized_body','A handcrafted miniature physically photographed during stop-motion animation. Visible armature-inspired joints, tactile model material and deliberate pose. No ordinary human skin or photoreal actor anatomy.','kinetic',[5,6,7,8,9,10,12,13,14,16,19,20,21,23,24,27,28,29],[
 ('Clay Colossus','Sculpted warm clay body with subtle fingerprints and a compact powerful silhouette.'),
 ('Felt Crawler','Tactile stitched felt and small moving textile segments.'),
 ('Cardboard Wanderer','Layered cardboard planes and visibly folded miniature limbs.'),
 ('Wire Moth','Delicate wire armature and translucent handcrafted miniature wings.'),
 ('Wax Familiar','Matte sculpted wax with carefully patterned nonhuman face.'),
 ('Wooden Oddity','Jointed wooden model, carved asymmetric features and original painted details.')]),
 ('practical_effect_monster','Practical Effect Monster','Trickeffekt-Monster','Monstre à effets pratiques','Monstruo de efectos prácticos','Mostro di effetti pratici','stylized_body','A fictional 1980s practical-effects monster visibly built from sculpted latex prosthetics, foam rubber and artificial eyes. Readable nonhuman anatomy with tactile handcrafted details, atmospheric film grain, no gore.','spectral',[6,7,10,11,12,13,14,16,19,20,21,22,24,28,29],[
 ('Latex Mireling','Textured mossy foam surface, wide artificial eyes and sculpted amphibian features.'),
 ('Velvet Stalker','Layered theatrical faux fur and angular sculpted forehead.'),
 ('Rubber Reefface','Ridged latex-like scales and carefully crafted gill-shaped details.'),
 ('Foam Gargoyle','Stone-painted foam texture, exaggerated snout and theatrical brow.'),
 ('Lantern Maw','Original sculpted creature with warm translucent mouthpiece and dim interior glow.'),
 ('Cable Husk','Distinctive practical puppet-like chassis with braided textured prop cords.')]),
 ('living_puppet','Living Puppet','Lebendige Puppe','Marionnette vivante','Títere viviente','Pupazzo vivente','stylized_body','A living handcrafted theatrical puppet with textile seams, embroidered or molded expressive features and a clearly visible puppet construction. Photographed on a period studio set, not human flesh.','dramatic',[0,1,2,3,5,6,7,8,9,10,13,14,15,16,17,18,19,23,24,25,26,27,28],[
 ('Sock Performer','Soft wool fiber, simple embroidered features and floppy textile silhouette.'),
 ('Felt Herald','Colored felt panels, buttonlike eyes and hand-stitched expressive brows.'),
 ('Wood Marionette','Carved painted wooden face, jointed limbs and delicate rigging.'),
 ('Foam Hand Puppet','Soft molded foam features, sewn costume and rounded mouth design.'),
 ('Paper Rod Puppet','Flat paper layers, visible articulated rod pose and graphic cutout features.'),
 ('Patchwork Guest','Variegated stitched fabric with mismatched geometric patches.')]),
 ('costume_mascot','Costume Mascot','Kostümmaskottchen','Mascotte costumée','Mascota de disfraz','Mascotte in costume','stylized_body','An original living promotional mascot in visibly handmade mascot costume materials, with exaggerated foam and plush features. The mascot face remains distinct from ordinary human anatomy.','dramatic',[2,3,5,6,7,9,10,12,15,16,17,18,19,20,21,22,23,24,26,27,28],[
 ('Cereal Comet','Original star-shaped plush mascot with patterned textile trim and cheerful foam face.'),
 ('Bubble Carton','Boxlike laminated costume with expressive face and oversized soft limbs.'),
 ('Cloth Citrus','Original segmented round textile costume with sunny embroidered expression.'),
 ('Ribbon Raccoon','Invented raccoonlike soft mascot with bold geometric ribbon motif, not a brand character.'),
 ('Tin Teapot','Rounded metallic-painted foam costume with playful handle silhouette.'),
 ('Jingle Kite','Diamond-shaped padded promotional body with bright streamer-like details.')]),
 ('animated_object','Animated Object','Animierter Gegenstand','Objet animé','Objeto animado','Oggetto animato','object','A sentient traditional hand-drawn animated object, with object-shaped body preserved as the central subject. Simple cel-painted shading, clear original drawn contours, no added ordinary human flesh or body.','cartoon',[2,5,6,7,8,9,12,13,15,16,17,18,19,24,25,26,27,28,29],[
 ('Chattering Clock','Animated period clock body and expressive painted dial.'),
 ('Dancing Umbrella','Hand-drawn folding umbrella silhouette and cheerful graphic expression.'),
 ('Talking Toaster','Original rounded retro appliance body with simple expressive slots.'),
 ('Sneezing Lamp','Distinctive animated lamp body with a patterned shade.'),
 ('Roaming Tape Reel','Animated twin spool form with lively drawn ribbon movement.'),
 ('Bouncing Microphone','Unmistakable microphone body with animated gesture marks.')]),
 ('spectral_broadcast','Spectral Broadcast','Spektralsendung','Diffusion spectrale','Transmisión espectral','Trasmissione spettrale','spectral','A ghostly fictional television apparition consisting of translucent analog footage and luminous layered film silhouettes, visibly unlike ordinary physical human flesh. No conventional biological age.','spectral',[0,2,3,4,6,7,9,10,12,13,16,18,19,20,24,25,26,27,28,29],[
 ('Silver Echo','Translucent monochrome layers and pale analog afterimage.'),
 ('Chroma Ghost','Layered cyan and violet signal ghosts with visible transparency.'),
 ('Fade Phantom','Faint luminous soft-edged form, partially dissolved into the surroundings.'),
 ('Projection Wraith','Repeated transparent outlines like a film projection caught in a loop.'),
 ('Duotone Apparition','Two distinct flat spectral colors suspended in a softly glowing silhouette.'),
 ('Archive Shade','Softly faded film-like layers and an incomplete, floating original silhouette.')]),
 ('static_entity','Static Entity','Rauschwesen','Entité statique','Entidad de estática','Entità statica','signal','A completely nonhuman fictional entity made of monochrome television noise, horizontal analog distortion and colored signal artifacts. The shifting interference itself constitutes the body, not a human wearing a glitch filter.','interference',signal,[
 ('Snow Drift','Dense white-noise clusters and amorphous dark silhouette.'),
 ('Chroma Tear','Interleaved cyan and magenta tracking tears forming original body geometry.'),
 ('Rolling Ghost','Vertical rolling bands and layered black-and-white noise.'),
 ('Pulse Fray','Broken concentric interference bands around a dim center.'),
 ('Crackle Swarm','Floating disconnected noise-cloud segments and tiny luminous speckles.'),
 ('Hiss Knot','Twisted horizontal signal strings and flickering-looking static textures in a still image.')]),
 ('signal_fragment','Signal Fragment','Signalfragment','Fragment de signal','Fragmento de señal','Frammento di segnale','signal','A partially materialized fictional broadcast entity assembled from fragmented, distorted analog image patches. Incomplete nonhuman structure, no ordinary human body or skin.','signal',[0,1,2,4,6,7,8,9,12,13,16,18,19,24,25,26,27,28,29],[
 ('Frame Shard','Angular interrupted image rectangles in an incomplete body.'),
 ('Color Residue','Suspended blocks of mismatched chroma and torn analog outlines.'),
 ('Sync Splinter','Separated bands with displaced edges and empty central space.'),
 ('Track Before','Ghosted pre-image strips forming a drifting original shape.'),
 ('Loop Remainder','Repeated half-complete motifs interwoven into a signal-only entity.'),
 ('Phase Scrap','Broken scanlike curves and faded partial forms with no ordinary face.')]),
 ('test_pattern_entity','Test Pattern Entity','Testbildwesen','Entité de mire','Entidad de patrón de prueba','Entità di monoscopio','signal','A fully nonhuman original geometric entity made from abstract analog television calibration patterns, color wedges, radial curves and floating graphic forms, not a human or mascot costume.','signal',[2,5,6,7,8,9,12,13,16,18,19,24,25,27,28,29],[
 ('Wedge Wanderer','Radial abstract wedges and offset circular calibration rings.'),
 ('Grid Hopper','Floating rectangular grid joined by bold colored squares.'),
 ('Stripe Oracle','Unlabeled diagonal bands and centered black-and-white target form.'),
 ('Color Bar Sprite','Invented order of flat color bars bending into an expressive nonhuman body.'),
 ('Circle Caller','Nested circle patterns and bright geometric rotating-like segments in still art.'),
 ('Crosshatch Witness','Fine geometric hatch lines and intersecting abstract blocks.')]),
 ('retro_mechanical_being','Retro Mechanical Being','Retro-Mechanikwesen','Être mécanique rétro','Ser mecánico retro','Essere meccanico retrò','mechanical','An original physically constructed retro television mechanical entity with tangible metal casing, visible lenslike parts and mechanical joints. Historic fictional studio-prop construction, no modern devices and no human skin.','electrical',[0,1,2,3,5,6,7,8,9,10,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29],[
 ('Reel Walker','Analog spool body with riveted mechanical limbs.'),
 ('Valve Cabinet','Warm glowing valve-like fixtures inside a vented metal shell.'),
 ('Knob Runner','Rounded dialhead and thin hinged arms.'),
 ('Channel Droid','Boxy painted metal torso and tiny optical sensor head.'),
 ('Relay Companion','Rows of fictional unlabeled relay-like sockets in a sturdy casing.'),
 ('Lens Warden','Broad mechanical optical head and articulated anodized body.')]),
]
N=[
 ('News Network','Nachrichtennetz','Réseau d’information','Red de noticias','Rete notizie',list(range(0,5))+[14,18,24,26,27],['live_action_human','cel_animated_human','living_puppet','spectral_broadcast','signal_fragment','retro_mechanical_being'],'Precision and clear coordination under pressure.','a three-panel news emblem','accuracy','#64d8ee'),
 ('Midnight Horror','Mitternachtshorror','Horreur de minuit','Horror de medianoche','Horror di mezzanotte',[4,6,7,10,11,12,13,14,19,20,24,26,28,29],['live_action_human','cel_animated_human','cartoon_creature','stop_motion_entity','practical_effect_monster','living_puppet','spectral_broadcast','static_entity','signal_fragment'],'Atmospheric tension, resilience and spectral control.','an abstract crescent with shutter blades','status_resistance','#d894c6'),
 ('Saturday Cartoons','Samstagszeichentrick','Dessins du samedi','Dibujos del sábado','Cartoni del sabato',[0,1,2,3,5,6,7,8,9,10,14,16,18,19,20,21,23,24,25,27,28,29],['cel_animated_human','cartoon_creature','animated_robot','stop_motion_entity','living_puppet','animated_object','test_pattern_entity'],'Elastic cartoon logic, rapid improvisation and inventive support.','an original graphic star and cel sheet','evasion','#f6bc73'),
 ('Commercial Network','Werbenetz','Réseau publicitaire','Red publicitaria','Rete pubblicitaria',[2,3,7,8,9,15,16,17,18,19,23,24,25,27,28],['live_action_human','cel_animated_human','cartoon_creature','animated_robot','living_puppet','costume_mascot','animated_object','retro_mechanical_being'],'Recovery, optimism and resource support.','a fictional starburst and blank carton','healing','#f0a3dc'),
 ('Action Channel','Actionkanal','Chaîne d’action','Canal de acción','Canale d’azione',[1,4,5,6,10,11,12,14,20,21,22,23,24,27,28],['live_action_human','cel_animated_human','cartoon_creature','animated_robot','stop_motion_entity','practical_effect_monster','costume_mascot','retro_mechanical_being'],'Determined and quick offensive play.','speed chevrons around a blank film frame','attack','#ffcc92'),
 ('Music Television','Musikfernsehen','Télévision musicale','Televisión musical','Televisione musicale',[0,1,3,7,9,13,14,16,18,19,21,23,24,27,28,29],['live_action_human','cel_animated_human','cartoon_creature','animated_robot','stop_motion_entity','living_puppet','costume_mascot','animated_object','spectral_broadcast','static_entity','retro_mechanical_being'],'Rhythmic timing, shared initiatives and coordination.','abstract rhythmic bars and a star','initiative','#dcb1ff'),
 ('Sports Network','Sportnetz','Réseau sportif','Red deportiva','Rete sportiva',[0,1,2,3,5,9,16,18,19,20,21,22,23,24,25,26,27],['live_action_human','cel_animated_human','cartoon_creature','animated_robot','costume_mascot','retro_mechanical_being'],'Stamina, endurance and competitive tempo.','an original abstract stopwatch','defense','#93e1a3'),
 ('Science Channel','Wissenschaftskanal','Chaîne scientifique','Canal científico','Canale scientifico',[0,1,2,4,7,8,14,17,18,25,26,27,28,29],['live_action_human','cel_animated_human','animated_robot','stop_motion_entity','living_puppet','animated_object','signal_fragment','test_pattern_entity','retro_mechanical_being'],'Analysis, reconstruction and reliable controlled effects.','an original abstract lens and wave','status_accuracy','#8bc2fc'),
 ('Daytime Drama','Tagesdrama','Drame de journée','Drama diurno','Dramma diurno',[0,1,3,4,9,11,13,15,17,18,19,20,23,24,26,27],['live_action_human','cel_animated_human','living_puppet','costume_mascot','spectral_broadcast','retro_mechanical_being'],'Social support, protection and dramatic timing.','a pair of overlapping original stage curtains','healing','#e8a5a9'),
 ('Western Classics','Western-Klassiker','Westerns classiques','Clásicos del oeste','Classici western',[1,4,5,6,7,10,11,14,18,19,20,21,22,24,26,27],['live_action_human','cel_animated_human','cartoon_creature','stop_motion_entity','practical_effect_monster','living_puppet','costume_mascot','retro_mechanical_being'],'Steady resilience and carefully timed action.','an invented sunset over a wooden frame','crit','#eabd92'),
 ('Static Entities','Statische Entitäten','Entités statiques','Entidades estáticas','Entità statiche',signal+[2,4,7,8,9,26],['spectral_broadcast','static_entity','signal_fragment','test_pattern_entity','animated_object','retro_mechanical_being'],'Interference tolerance and unpredictable-looking, bounded signal techniques.','abstract interrupted television frequency bars','resistance','#b9dfec'),
 ('Lost Programming','Verschollene Sendungen','Programmes perdus','Programación perdida','Programmi perduti',list(range(30)),[s[0] for s in S],'Flexible rediscovery and cooperation between forgotten formats.','an unmarked tape reel and open frame','status_accuracy','#bbb0df'),
]
NIDS=[slug(x[0]) for x in N]
SID=[s[0] for s in S]
SLOTS=['main_hand','off_hand','headwear','costume','footwear','gloves','broadcast_accessory','class_equipment','stage_prop','signal_component','personal_memorabilia','production_equipment']
BODYSLOTS={'human':SLOTS,'cel_human':SLOTS,'stylized_body':['main_hand','off_hand','headwear','costume','broadcast_accessory','class_equipment','stage_prop','signal_component','personal_memorabilia','production_equipment'],'object':['broadcast_accessory','class_equipment','stage_prop','signal_component','personal_memorabilia','production_equipment'],'spectral':['broadcast_accessory','class_equipment','stage_prop','signal_component','personal_memorabilia','production_equipment'],'signal':['broadcast_accessory','class_equipment','stage_prop','signal_component','personal_memorabilia','production_equipment'],'mechanical':['main_hand','off_hand','headwear','costume','broadcast_accessory','class_equipment','stage_prop','signal_component','personal_memorabilia','production_equipment']}
attrs=orig('content/character_rules.json')
write('content/character_rules.json',attrs)
appearance=orig('content/appearance.json')
def weights(values):return [{'value':s,'weight':1} for s in values]
appearance['origin']=weights(NIDS)
appearance['clothes']=weights(['1980s tailored studio suit','patterned period blouse and slacks','vivid unbranded sportswear','historical practical stage clothes','worn field jacket','original graphic retro costume','plain period wool ensemble','period jacket with angular shoulders','original period costume with geometric accents','vintage technical work shirt'])
appearance['hairstyle']=weights(['neatly parted','short side-parted','natural curls','wavy shoulder-length style','short cropped','soft feathered style','loose natural coils','period teased hair','simple bob','swept-back voluminous style','neat updo','bald'])
appearance['accessory']=weights(['none','period analog wristwatch','simple metal eyeglass frames','patterned tie','period studio earpiece','fictional blank enamel pin','original unbranded stage jewelry','simple period scarf'])
appearance['personality']=weights(['measured','curious','dramatic','gentle','reserved','enthusiastic','skeptical','inventive','playful','patient','ambitious','deadpan','diligent','eccentric'])
appearance['motivation']=weights(['Preserve forgotten broadcasts.','Discover the scenes between channels.','Help the cast find an honest voice.','Improve an unfinished fictional performance.','Protect the signal without sacrificing the cast.','Bring new original stories to forgotten audiences.'])
appearance['skin_detail']=weights(['natural individual human features','subtle fine lines','natural skin detail'])
appearance['background']=weights(['fictional analog television studio','painted period set','fictional retro soundstage','neutral original period production backdrop'])
write('content/appearance.json',appearance)
classes=[]
for i,(name,de,fr,es,it,role,secondary,damage,res,pref,desc) in enumerate(C):
 cid=CI[i];tr(name,de,fr,es,it)
 description=desc+' This specialist brings original fictional broadcast techniques to their crew.'
 tr(description,desc)
 classes.append(dict(id=cid,name=name,role=role,secondary_role=secondary,role_label=role.title(),description=description,preferred=pref.split(),tags=[role,damage,'broadcast'],mastery=[name+' Expertise','uses','initiative'],icon='target',portrait_hint=desc+' Retain the distinct authored rendering medium and anatomy.',icon_prompt=f'A single original retro television pictogram representing the {name.lower()} role. It uses bold geometric contours and period control-panel colors, centered on a neutral medium gray field. No writing or existing logos.',gear_recommendation='Original studio gear or period-inspired props suitable for the character form.',resource=res,allowed_factions=[s[0] for s in S if i in s[9]],production_roles=['technical'] if i in (8,14,25,27,28,29) else ['performer']))
write('content/classes.json',classes)
OMIT=[key for key in appearance if key not in ('personality','motivation','moral_alignment','origin','supernatural_traits')] # Preserve narrative fields; omit only generic human visual traits.
# explicit appearance keys omitted, no identity properties rolled by generic human pools override nonhumans.
colors=['#aad8ee','#f7c587','#a8f0be','#becdfa','#dac1a7','#a8bacd','#f2d4a3','#f4b4cd','#b7d8e6','#b7caff','#b8dee8','#e7b5ee','#c4f1c0','#a4cbdf']
profiles={};forms_factions={};rules=[];sets={};at={};damages=['physical','cartoon','spectral','signal','interference','psychological','dramatic','kinetic','electrical']
MOVES={'human':['walk'],'cel_human':['walk'],'stylized_body':['walk'],'object':['drift'],'spectral':['float'],'signal':['phase'],'mechanical':['walk']}
HABITATS=['channel_one','cartoon_dimension','commercial_city','midnight_frequency','action_boulevard','sports_arena','melodrama_county','science_laboratory','sunset_frontier','music_district','lost_channel','static_void']
def habitat_for(s):
 if s[0] in ('cel_animated_human','cartoon_creature','animated_robot','animated_object'):return 'cartoon_dimension'
 if s[0] in ('practical_effect_monster','spectral_broadcast','stop_motion_entity'):return 'midnight_frequency'
 if s[0] in ('static_entity','signal_fragment','test_pattern_entity'):return 'static_void'
 if s[0] in ('living_puppet','costume_mascot'):return 'commercial_city'
 if s[0]=='retro_mechanical_being':return 'science_laboratory'
 return 'channel_one'
for i,(sid,name,de,fr,es,it,body,visual,element,allowed,subs) in enumerate(S):
 tr(name,de,fr,es,it)
 nonhuman=body not in ('human','cel_human')
 genderless=body in ('object','spectral','signal','mechanical') or sid=='animated_robot'
 p=dict(name=name,species=sid,name_pool=sid,description=visual,portrait_hint=visual,actual_age_max=100,allowed_classes=[CI[k] for k in allowed],resistances={} if sid=='live_action_human' else {element:.045,damages[(damages.index(element)+3)%9]:-.035},status_resistances={},appearance={},subtypes=[],attribute_bonus={},growth_bonus={},portrait_pool_subtypes=True,portrait_pool_legacy=False,portrait_pool_forms=True,nonbiological=nonhuman)
 if genderless:p.update(portrait_pool_genderless=True,gender_weights={'unspecified':1})
 v={'anatomy':visual,'composition':'One centered square portrait showing the complete distinctive nonhuman head or body and material construction, with legible silhouette.' if nonhuman else 'One centered upper-torso portrait clearly showing the distinct authored character.', 'nonhumanoid':nonhuman,'genderless':genderless,'omit_traits':OMIT if nonhuman else [],'clothing':'Only costume elements explicitly integral to the authored nonhuman silhouette.' if nonhuman else 'Original period-appropriate attire, preserving the selected production medium.','lighting':'Period analog-stage lighting appropriate to the exact production technique. No modern screens, trademarks, logos or real television personalities.'}
 p['visual']=v
 for j,(sub,detail) in enumerate(subs):
  tr(sub);vid=sid+'_'+slug(sub);native=sub+' — original broadcast';alternate=sub+' — guest illustration'
  # Native art direction is preserved for the primary form. Alternate portrait
  # depicts a hand-painted animated representation of the same original silhouette.
  alt_desc='A guest appearance as a traditional 1980s hand-drawn cel depiction of the exact same original silhouette and its distinguishing colors, material cues and facial construction. The character is recognizable in the alternative medium; never replace the anatomy with an ordinary human.'
  forms=[dict(value=native,weight=1,combat_form='ordinary_form'),dict(value=alternate,weight=0,combat_form='guest_form')]
  form_visuals={native:{'details':detail},alternate:{'details':alt_desc}}
  tr(native);tr(alternate)
  p['subtypes'].append(dict(id=vid,name=sub,taxon_id=sid,taxon_name=name,variant_kind='form',scientific_name='Fictional broadcast '+sub,weight=1,forms=forms,traits=detail,portrait_hint=detail,visual={'details':detail},form_visuals=form_visuals,appearance={},resistances={},attribute_bonus={},growth_bonus={},anatomy_id=body,size_id='broadcast_scale' if not nonhuman else 'irregular_scale',movement_ids=MOVES[body],habitat_ids=[habitat_for(S[i])],natural_slots=BODYSLOTS[body]))
 profiles[sid]=p;f=dict(id=sid,name=name,description=visual,theme=name,color=colors[i],bonus_stat=['accuracy','evasion','attack','status_accuracy','defense','resistance','healing','hp','initiative','status_resistance','resistance','status_accuracy','evasion','defense'][i],bonus_two=.010,bonus_three=.015,bonus_four=.020,bonus_five=.025,set_id='form_'+sid,set_name=name+' Collection',name_pool=sid,icon_prompt=f'One centered original 1980s television glyph representing the anatomy of {name.lower()}. Use a bold outline and period colors, against neutral gray. No letters or recognizable logos.')
 forms_factions[sid]=f;sets['form_'+sid]=dict(name=f['set_name'],theme=name+' abstract broadcast silhouette',bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},boss_only=True,faction_only=True,faction_id=sid)
 rules.append({'target':'class','when':{'faction':[sid]},'allow':p['allowed_classes']})
for b in BODYSLOTS:
 at[b]=dict(name=tr(b.replace('_',' ').title()),allowed_movements=MOVES[b],allowed_slots=BODYSLOTS[b],allowed_classes=sorted({CI[i] for s in S if s[6]==b for i in s[9]}))
write('content/species.json',profiles)
write('content/anatomy.json',dict(enabled=True,types=at,sizes={'broadcast_scale':{'name':'Broadcast Scale','modifiers':{}},'irregular_scale':{'name':'Irregular Scale','modifiers':{}}},movements={k:{'name':k.title(),'modifiers':{}} for k in ('walk','drift','float','phase')},habitats={k:{'name':k.replace('_',' ').title(),'scene_ids':[k],'modifiers':{},'matched_modifiers':{},'movement_bonuses':{}} for k in HABITATS},origin_from_habitat=False,age_phases={'young_adult':'Young Adult','adult':'Adult','mature':'Mature'},class_requirements={}))
write('content/compatibility.json',{'version':1,'rules':rules})
members=[];rep={}
for i,(name,de,fr,es,it,allowed,species,desc,motif,stat,color) in enumerate(N):
 tr(name,de,fr,es,it);tr(desc);nid=NIDS[i]
 f=dict(id=nid,name=name,description=desc,theme=motif,color=color,bonus_stat=stat,bonus_two=.022,bonus_three=.029,bonus_four=.036,bonus_five=.043,set_id='network_'+nid,set_name=name+' Collection',icon_prompt=f'One centered original analog television network ident featuring {motif}. Render as a vintage studio graphic on neutral medium gray. No text and no recognizable real network ident.',relations={NIDS[(i+1)%12]:'Shares occasional original guest programming.',NIDS[(i+6)%12]:'Competes in fictional audience ratings.'})
 rep[nid]=f
 members.append(dict(id=nid,name=name,classes=[CI[k] for k in allowed],species=species,weight=1 if nid!='lost_programming' else .75,description=desc,icon_prompt=f['icon_prompt']))
 sets['network_'+nid]=dict(name=f['set_name'],theme=motif,bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.009},'6':{'attack':2}},boss_only=True,requirements={'group:network':[nid]})
write('content/groupings.json',[dict(id='network',name=tr('Television network','Fernsehsender','Réseau télévisé','Red televisiva','Rete televisiva'),members=members)])
base=orig('content/factions.json');base.update(factions=forms_factions,sets={k:v for k,v in sets.items() if k.startswith('form_')},assignment='explicit',label='Character Form',label_plural='Character Forms',group_label='Character Form',reputation_dimension='network',reputation_factions=rep,weights={s[0]:4 if s[0]=='live_action_human' else 2 if s[0]=='cel_animated_human' else 1 for s in S},tiers=[[0,'Viewer'],[15,'Guest'],[50,'Regular'],[120,'Contract Star'],[250,'Prime Time Favorite'],[450,'Network Legend']])
# Keep configured economy contract mechanics. World rules supply currencies.
base['shop_supplies'].update(name='Studio Supply Case',materials={'film_stock':4,'tape_reels':3,'cel_sheets':3,'fabric':2})
write('content/factions.json',base)
# Offline names: historical-looking human stage and character names coexist with
# invented role-appropriate nonhuman names. No one depends on the LLM for naming.
humanpool=copy.deepcopy(json.loads((R/'modules/underworld-dynasty/names/names.json').read_text()))
humanpool['first_nonbinary']=['Alex','Avery','Blair','Cameron','Casey','Chris','Dana','Drew','Ellis','Emery','Frankie','Jamie','Jesse','Jordan','Lee','Morgan','Pat','Quinn','Robin','Rory','Sam','Shannon','Sidney','Terry','Toby','Tracy']
humanpool['alias']=['The Steady Hand','Offbeat','Blue Ribbon','Second Take','Silver Frame','First Light','The Quiet Eye','Late Edition','Quick Cue','Daybreak','Good Timing','Golden Hour','Bright Voice','Night Shift','White Noise','Soundcheck']
humanpool['naming_convention']='Ordinary invented adult television character name. Retain the assigned name and optional epithet, never identify a real performer.'
nameparts={
'cartoon_creature':('Flip Spark Scout Zig Nib Puck Noodle Pebble Tumble Bubble Sprocket Zest Wobble Bongo Ripple Squig Rocket Bristle Trill Blink','Tail Dash Skip Wing Whistle Bloom Hop Dot Patch Drift Puff Fable Chime Sprout Flip Quill Doodle Wink Moss Curl'),
'animated_robot':('Rolo Tiko Venn Pico Kipo Echo Axle Rivet Bolt Bevel Piston Dial Servo Tin Relay Cog Comet Spline Luma Arc','Frame Click Panel Gear Coil Spoke Gizmo Spool Motor Circuit Dial Lens Spark Tempo Joint Switch Gauge Tube Chrome Fuse'),
'stop_motion_entity':('Moss Wick Rook Clove Trink Fenn Wisp Kite Odo Lumen Crick Vetch Thimble Wren Flint Nix Vell Reed Glim Chip','Patch Scarf Stitch Joint Thread String Bead Carve Knot Shard Pebble Bark Clay Pin Wool Quilt Varnish Grain Brush Fold'),
'practical_effect_monster':('Gorn Vark Thane Merek Umbra Vell Nyx Skarn Moth Dreg Torg Briar Brann Glint Wold Grun Rune Crag Hush Sable','Mire Hollow Gloom Reef Fog Cradle Lantern Veil Cinder Slate Stone Loom Thorn Cavern Fen Dusk Husk Silt Mist Clay'),
'living_puppet':('Pip Jolly Dot Tansy Mopsy Remy Tilly Ziggy Poppy Dabble Oona Rollo Fizz Wally Kit Pipkin Jinx Bix Dori Benny','Patch Button Ribbon Stitch Whistle Hem Thread Bobbin Seam Tassel Pouch Felt Loom String Wink Snap Ruffle Knot Floss Bow'),
'costume_mascot':('Sunny Pogo Rikki Jingle Whizz Coco Lulu Taffy Tico Pippo Vivi Tango Chipper Nori Giddy Pippi Bingo Dizzy Zippy Rumba','Burst Pep Pop Twist Shine Wink Jolt Glimmer Bubble Stripe Swirl Dash Spark Dazzle Flare Ripple Chime Bop Flash Hop'),
'animated_object':('Tick Chime Toggle Wink Glimmer Flick Flash Spring Knob Clack Whirr Tock Tinkle Zap Piff Snap Dash Bloop Whistle Flip','Crank Shade Handle Dial Tin Lens Spool Switch Drum Gear Cup Spark Tube Brush Bolt Frame Spring Hinge Reel Cap'),
'spectral_broadcast':('Echo Glaze Fade Haze Shiver Sable Lumen Nyx Aure Mist Vell Iris Wisp Silver Dusk Shade Halo Glow Flicker Whisper','Frame Afterimage Reel Trace Residue Shadow Glint Mist Ripple Reflection Shimmer Grain Tone Fader Veil Signal Flicker Glass Light Drift'),
'static_entity':('Hiss Nox Glitch Voss Pulse Sizz Drift Fray Wisp Null Phaze Zett Flux Trix Crux Xeno Bleed Fringe Vex Buzz','Noise Tear Band Trace Sync Crack Fracture Remainder Static Pulse Hash Knot Chroma Jitter Break Fragment Ripple Snow Grain Scan'),
'signal_fragment':('Null Tess Vira Zenn Kitt Faye Lux Echo Veer Tane Brim Hex Phex Zine Blip Rune Axo Kest Lark Nilo','Frame Tear Pixel Residue Stripe Loop Phase Shard Trace Sync Ghost Reel Fold Echo Band Grain Glint Drift Splice Fringe'),
'test_pattern_entity':('Rho Ax Delta Kappa Penta Tetra Coda Ova Vex Quirk Trix Hex Piq Dyna Venn Oxi Prism Rill Loom Axis','Circle Grid Wedge Cross Arc Stripe Ring Segment Line Block Pattern Shape Tone Wave Scale Bar Cell Loop Curve Target'),
'retro_mechanical_being':('Reel Rook Valve Vallo Bolt Cal Pico Miro Rex Remo Axiom Sol Kilo Nix Nova Orbo Rotor Sprok Tru Vector','Relay Casing Valve Frame Dial Panel Lens Coil Tube Motor Bracket Servo Gauge Spool Circuit Arm Crank Mount Hub Drive')}
pools={'live_action_human':copy.deepcopy(humanpool),'cel_animated_human':copy.deepcopy(humanpool)}
pools['cel_animated_human']['naming_convention']='A distinct original animated adult character name. Never substitute an existing television hero.'
for sid,(first,last) in nameparts.items():
 a=first.split();b=last.split()
 # 400+ combinations in each form, plus distinct optional epithets.
 pools[sid]={'first':a,'last':b,'alias':['The '+x for x in ('Uncut Take','Second Signal','Golden Frame','Unseen Guest','Midnight Echo','Blue Flicker','Final Cue','First Edition','Bright Star','Late Arrival','Odd Frame','Silver Pause')],'name_mode':'pair','naming_convention':'Retain the assigned playful original stage name. No real brand, actor, network or film character.'}
names={**humanpool,'pools':pools,'pool_policy':'strict','alias_policy':'deterministic','alias_probability':.20,'name_mode':'pair'}
write('names/names.json',names)

# Distinct personal traits, with real bounded game effects. Production bonuses
# use expedition_reward and established team-resource variables.
TP=[
 ('Born Entertainer','Geborener Entertainer','Natural performance instincts delight fictional audiences.',{'expedition_reward':.045,'team_support':.015}),
 ('Prime Time Veteran','Primetime-Profi','A dependable lead who remains composed in demanding productions.',{'status_resistance':.03,'team_support':.02}),
 ('Natural Charisma','Natürliche Ausstrahlung','Coaxes excellent performances from the entire cast.',{'support_healing':.058,'expedition_reward':.023}),
 ('Cartoon Physics','Zeichentrickphysik','Absurd-looking elastic recovery reduces fictional impact.',{'resistance:kinetic':.062,'evasion':.012}),
 ('Method Actor','Method Actor','Carefully developed performances sustain dramatic technique.',{'attack':.025,'expedition_reward':.026}),
 ('Signal Resistant','Signalresistent','Remains readable through fictional disturbance.',{'resistance:interference':.07,'status_resistance':.015}),
 ('Commercial Genius','Werbegenie','Makes efficient use of breaks and short studio tasks.',{'resource_regen':.06,'expedition_reward':.048}),
 ('Dramatic Timing','Dramatisches Timing','Recognizes the moment for a decisive performance.',{'crit':.022,'low_hp_damage':.05}),
 ('Unforgettable Voice','Unvergessliche Stimme','Leaves a memorable impression on imaginary viewers.',{'team_synergy':.035,'expedition_reward':.045}),
 ('Technical Talent','Technisches Talent','Skillfully preserves coherent fictional signals.',{'resistance:signal':.045,'status_accuracy':.03}),
 ('Outdated Format','Veraltetes Format','Slow to adapt but retains a reassuringly familiar presence.',{'initiative':-.034,'status_resistance':.032}),
 ('Easily Distracted','Leicht ablenkbar','The slightest production surprise breaks concentration.',{'accuracy':-.028,'expedition_reward':-.035}),
 ('Cult Favorite','Kultfigur','A small audience provides generous fictional encouragement.',{'low_hp_healing':.08,'expedition_reward':.03}),
 ('Fourth Wall Awareness','Bewusstsein der vierten Wand','Notices oddities without overriding actual combat rules.',{'resistance:psychological':.055,'status_accuracy':.02}),
 ('Overacting','Overacting','Produces memorable dramatic moments at the expense of stamina.',{'crit_damage':.07,'resource_regen':-.09}),
 ('Forgotten Star','Vergessener Star','Draws strength from discarded original productions.',{'xp':.06,'last_ally_damage':.055}),
 ('Perfect Enunciation','Perfekte Aussprache','Communicates with unusual precision even under disruption.',{'accuracy':.032,'support_healing':.023}),
 ('Rolling With the Punchline','Schlagfertige Pointe','Recovers gracefully when an original comic scene goes awry.',{'evasion':.025,'low_hp_healing':.044}),
 ('Studio Discipline','Studiodisziplin','Maintains attentive, consistent rehearsal habits.',{'attribute:discipline':.036,'resource_regen':.03}),
 ('Quiet Rehearsal','Ruhige Probe','Careful independent practice sharpens small details.',{'xp':.052,'attribute:perception':.026}),
 ('Cue Card Memory','Stichwortkarten-Gedächtnis','Remembers prepared cues with excellent timing.',{'status_accuracy':.032,'accuracy':.01}),
 ('Improvisational Flair','Improvisationstalent','Responds creatively to surprising cues.',{'initiative':.031,'expedition_reward':.032}),
 ('Prop Master','Requisitenmeister','Uses familiar props with economical movements.',{'attribute:dexterity':.04,'resource_regen':.044}),
 ('Close-up Confidence','Nahaufnahme-Souveränität','Stays calm when a scene calls for intensity.',{'low_hp_damage':.044,'crit':.022}),
 ('Seasoned Stagehand','Erfahrener Bühnenhelfer','Builds space for colleagues to succeed.',{'team_support':.03,'expedition_reward':.024}),
 ('Natural Interviewer','Geborener Interviewer','Encourages others to share information frankly.',{'attribute:charisma':.035,'status_accuracy':.028}),
 ('Silver Screen Patience','Geduld vor der Kamera','Waits for the appropriate fictional cue.',{'defense':.038,'status_resistance':.025}),
 ('Steady Camera','Ruhige Kamera','Notices subtle details without losing a scene.',{'accuracy':.023,'attribute:perception':.036}),
 ('Analytical Narrator','Analytischer Erzähler','Transforms complicated observations into clear dialogue.',{'attribute:intelligence':.042,'expedition_reward':.021}),
 ('Reliable Ensemble','Verlässliches Ensemblemitglied','Supports a coherent cast rather than monopolizing attention.',{'team_synergy':.04,'team_support':.018}),
 ('Luminous Outline','Leuchtkontur','Keeps a fictional silhouette strong despite broken images.',{'resistance:signal':.054,'hp':.023}),
 ('Clear Voice in Static','Klare Stimme im Rauschen','Fictional interference cannot easily drown out this cast member.',{'status_resistance':.04,'resistance:interference':.037}),
 ('Reel Saver','Bandretter','Conserves energy and salvages useful fictional footage.',{'resource_regen':.058,'expedition_reward':.024}),
 ('Studio First Aid','Studio-Erste-Hilfe','Looks after colleagues with thoughtful basic game support.',{'support_healing':.065,'low_hp_healing':.04}),
 ('Bright Stage Presence','Strahlende Bühnenpräsenz','Expressive movement strengthens a shared performance.',{'initiative':.022,'team_synergy':.034}),
 ('Quick Costume Change','Schneller Kostümwechsel','Adapts at the last minute without breaking the flow.',{'evasion':.028,'resource_regen':.038}),
 ('Athletic Rhythm','Athletischer Rhythmus','Efficient movement maintains tempo over a scene.',{'attribute:endurance':.039,'initiative':.023}),
 ('Friendly Rival','Freundschaftlicher Rivale','Improves alongside familiar colleagues.',{'team_synergy':.035,'xp':.041}),
 ('Attentive Listener','Aufmerksamer Zuhörer','A quiet cast member who helps teammates remain composed.',{'support_healing':.041,'team_support':.021}),
 ('Frame by Frame','Bild für Bild','Careful craftsmanship rewards precise fictional motion.',{'attribute:dexterity':.033,'status_accuracy':.029}),
 ('Practice Makes Perfect','Übung macht den Meister','Persistent rehearsals accumulate reliable experience.',{'xp':.071,'accuracy':.015}),
 ('Independent Producer','Unabhängiger Produzent','Plans projects without relying on an established cast.',{'expedition_reward':.057,'last_ally_damage':.044}),
 ('Local Sensation','Lokale Sensation','Small-scale broadcasts create enthusiastic repeat audiences.',{'expedition_reward':.038,'resource_regen':.044}),
 ('Warm Introduction','Warme Begrüßung','Makes new cast members feel they belong.',{'support_healing':.05,'team_synergy':.029}),
 ('Soft Focus','Weichzeichner','Gentle performance aids restoration and defensive support.',{'support_healing':.04,'defense':.023}),
 ('Resilient Performer','Widerstandsfähiger Darsteller','Recovers composure after a surprise fictional interruption.',{'hp':.034,'status_resistance':.035}),
 ('Familiar Face','Vertrautes Gesicht','Comforting audience recognition enhances cooperation.',{'team_support':.025,'expedition_reward':.035}),
 ('Closing Monologue','Abschlussmonolog','Finds determination at the end of a scene.',{'last_ally_damage':.068,'attribute:willpower':.022}),
 ('Retro Optimist','Retro-Optimist','Positive studio energy supports perseverance.',{'low_hp_healing':.065,'hp':.023}),
 ('Bright Improvisation','Kreative Improvisation','Turns awkward moments into useful original ideas.',{'crit':.019,'status_accuracy':.023}),
 ('Mismatched Script','Unpassendes Skript','Good delivery cannot entirely compensate for confusion.',{'accuracy':-.02,'status_accuracy':-.025}),
 ('Stage Fright','Lampenfieber','Needs time to grow comfortable under attention.',{'initiative':-.029,'expedition_reward':-.035}),
 ('Faded Signal','Verblasstes Signal','Trouble maintaining a coherent fictional broadcast.',{'resistance:signal':-.045,'status_resistance':-.025}),
 ('Low Audience Appeal','Geringe Publikumswirkung','Early performances attract fewer imaginary viewers.',{'expedition_reward':-.055,'team_synergy':-.02}),
 ('Forgetful Dialogue','Vergessene Dialoge','Misses occasional cues in lengthy scenes.',{'attribute:perception':-.033,'accuracy':-.018}),
 ('Noisy Feedback','Lautes Feedback','Fictional audio feedback interrupts concentration.',{'status_accuracy':-.023,'resource_regen':-.035}),
 ('Clumsy Entrance','Ungeschickter Auftritt','An awkward entrance slows the first impression.',{'initiative':-.035,'evasion':-.018}),
 ('Delicate Prop','Zerbrechliche Requisite','Unusually cautious movement reduces durability.',{'defense':-.027,'resistance:kinetic':-.04}),
 ('Scene Stealer','Szenendieb','Memorable dramatic delivery can undermine cooperation.',{'crit_damage':.05,'team_support':-.025}),
 ('Restless Rehearsal','Rastlose Probe','Excels at spontaneous motion but misses details.',{'initiative':.04,'accuracy':-.023}),
 ('Awkward Silence','Peinliche Stille','Can wait out conflict but struggles to support others.',{'defense':.032,'support_healing':-.04}),
 ('One-Take Wonder','Ein-Take-Wunder','Brilliant sudden moments have a cost in sustained stamina.',{'crit':.033,'resource_regen':-.055}),
 ('Unusual Framing','Ungewöhnlicher Bildausschnitt','Striking angles place a strain on straightforward teamwork.',{'evasion':.028,'team_synergy':-.021}),
 ('Late Cue','Verspäteter Einsatz','Defensive composure helps compensate for delayed timing.',{'initiative':-.03,'status_resistance':.04}),
 ('Ambitious Lead','Ehrgeizige Hauptrolle','Determination drives progress, sometimes at the expense of the ensemble.',{'xp':.062,'team_support':-.022}),
 ('Too Many Takes','Zu viele Wiederholungen','Detailed rehearsals improve precision but consume focus.',{'status_accuracy':.034,'resource_regen':-.05}),
 ('Rough Cut','Rohschnitt','Unpolished delivery hits hard but is less reliable.',{'attack':.044,'accuracy':-.025}),
 ('Long Commercial','Lange Werbepause','Slow segments conserve some energy but break momentum.',{'resource_regen':.075,'initiative':-.032}),
 ('Offbeat Rhythm','Ungewöhnlicher Rhythmus','An unexpected sense of timing helps evasion but hinders coordination.',{'evasion':.032,'team_synergy':-.025}),
 ('Unreliable Spotlight','Unzuverlässiges Scheinwerferlicht','Drama grows stronger as visibility becomes difficult.',{'low_hp_damage':.065,'resistance:interference':-.035}),
 ('Overprepared','Übervorbereitet','Careful preparation comes with inflexible movements.',{'attribute:discipline':.042,'initiative':-.028}),
 ('Hidden Talent','Verborgenes Talent','Surprising creative breakthroughs do not always attract audiences.',{'xp':.055,'expedition_reward':-.025}),
 ('Brittle Bravado','Zerbrechliche Prahlerei','Strong confident actions hide poor defensive habits.',{'attack':.037,'defense':-.033}),
 ('Gentle Giant','Sanfter Riese','Physical steadiness complements supportive behavior, not speed.',{'hp':.048,'support_healing':.03,'initiative':-.026}),
 ('Famous But Tired','Berühmt, aber müde','The audience remembers a performer whose stamina is fading.',{'expedition_reward':.052,'resource_regen':-.055}),
 ('Underdog Charm','Außenseitercharme','The imaginary audience roots for an unpolished character.',{'low_hp_damage':.051,'expedition_reward':.028,'accuracy':-.021}),
 ('Static Familiarity','Vertrautheit mit Rauschen','Handles interference better than ordinary direct action.',{'resistance:interference':.07,'attack':-.025}),
 ('Selective Audience','Wählerisches Publikum','Dedicated fans encourage teamwork despite narrow broad appeal.',{'team_synergy':.04,'expedition_reward':-.028}),
 ('Perfectionist Editor','Perfektionist im Schnittraum','Careful technical details cost time.',{'status_accuracy':.031,'expedition_reward':.036,'initiative':-.03}),
 ('Unpredictable Host','Unberechenbarer Moderator','Audience curiosity grows despite uncertain control.',{'expedition_reward':.044,'status_accuracy':-.028}),
 ('Experimental Format','Experimentelles Format','Original presentation favors signal play but weakens physical resilience.',{'resistance:signal':.06,'resistance:physical':-.04}),
 ('Acting Through Trouble','Darstellung trotz Schwierigkeiten','Makes a stronger recovery despite a modest initial disadvantage.',{'low_hp_healing':.08,'status_resistance':-.022}),
 ('Season Finale Nerves','Finale-Nervosität','A dramatic last moment follows an anxious lead-up.',{'last_ally_damage':.071,'accuracy':-.022}),
 ('Vintage Charm','Vintage-Charme','Old-fashioned delivery pleases viewers but slows adaptation.',{'expedition_reward':.036,'initiative':-.02}),
]
traits=[]
for name,de,desc,effects in TP:
 ident='broadcast_trait_'+slug(name)
 kind='mixed' if min(effects.values())<0<max(effects.values()) else 'positive' if max(effects.values())>0 else 'negative'
 tr(name,de);tr(desc,de+' — beeinflusst Auftritte, Teamarbeit und charakterbezogene Spielwerte entsprechend den angezeigten Effekten.')
 row=dict(id=ident,name=name,name_de=de,description=desc,description_de=L['de'][desc],kind=kind,effects=effects,weight=1,excludes=[],groups={},classes=[],species=[],subtypes=[],factions=[])
 if name=='Cartoon Physics':row['species']=['cel_animated_human','cartoon_creature','animated_robot','animated_object']
 if name=='Static Familiarity':row['species']=['static_entity','signal_fragment','test_pattern_entity','spectral_broadcast']
 traits.append(row)
assert len(traits)>=80
write('content/individualization.json',dict(traits_enabled=True,potential_enabled=True,include_biography=True,traits=traits))
write('content/chronicle.json',dict(enabled=True,llm_enabled=True,events=['recruited','first_victory','rank_advanced','nemesis_defeated','chapter_completed','personal_challenge','ability_mastered','class_mastery','broadcast_production','broadcast_shared_airing','broadcast_archive_recovery']))
# Module-specific optional program dossier.
GENRES=[
 ('News report','Nachrichtenbericht','Journal télévisé','Noticiero','Notiziario',
  ['The Evening File','Studio Cobalt','Morning Desk','World in the Frame','The Daily Lens','The Local Wire','Crossroads News','First Morning'],
  ['Special Report','After the Headlines','At First Light','City Dispatch','Second Edition','Open File','Extra Edition','Tonight']),
 ('Midnight horror','Mitternachtshorror','Horreur nocturne','Horror nocturno','Horror notturno',
  ['The Hollow Frequency','Tales from Black Glass','Mist in the Studio','The Lantern Corridor','Shadows Behind the Frame','The Wax Door','Velvet Moon','The Silent Guest'],
  ['After Midnight','The Unseen Chapter','Late Edition','The Forgotten Reel','Night Shift','Behind the Curtain','The Final Cue','The Lost Signal']),
 ('Saturday animation','Samstagsanimation','Animation du samedi','Animación del sábado','Animazione del sabato',
  ['The Copper Cloud Brigade','Adventures of the Ink Lantern','Paper Planet Patrol','Squiggle Street','The Orchard of Turning Stars','Bright Harbor Heroes','The Curious Clock Crew','Moonmoth Junction'],
  ['Takes a Detour','And the Hidden Frame','Across the Color Sea','In a Thousand Colors','And the Lost Balloon','Beyond the Painted Hills','The Great Studio Race','And the Paper Moon']),
 ('Television commercial','Fernsehwerbung','Publicité télévisée','Publicidad televisiva','Pubblicità televisiva',
  ['The Bright Carton','The Jolly Lantern','The Folding Kite','The Little Tin Shop','The Velvet Teacup','The Bubble Clock','The Ribbon Pantry','Studio Sunshine'],
  ['Presents an Odd Surprise','The Original Demonstration','On a Bright Morning','A Good Day for Color','With Extra Cheer','And the Happy Household','Special Demonstration','The Helpful Hour']),
 ('Action serial','Actionserie','Série d’action','Serie de acción','Serie d’azione',
  ['Cobalt Crossing','The Paper Skyline','Cross-town Dispatch','The Last Stage Door','The Lantern Runners','Red Mesa Relay','The Velvet Horizon','Copper Mile'],
  ['And the Missing Frame','Beyond the Set','Into the Signal','Under Studio Lights','The Unexpected Guest','After the Last Cue','New Directions','Special Assignment']),
 ('Music special','Musikspecial','Spéciale musicale','Especial musical','Speciale musicale',
  ['Neon Across the Dial','The Indigo Stage','Velvet Hour','Turntable Parade','The Electric Curtain','Sound in Color','The Midnight Chorus','The Fading Spotlight'],
  ['Studio Sessions','Late Special','On the Analog Stage','A Night in Color','Live in the Fictional Studio','The Guest Set','Tonight','The Lost Encore']),
 ('Sports broadcast','Sportübertragung','Émission sportive','Emisión deportiva','Trasmissione sportiva',
  ['The Copper Track','Stadium at Dawn','The Signal League','The Studio Invitational','Sunday on the Dials','The Ribbon Circuit','The Harbor Cup','The Painted Track'],
  ['Match of the Week','The Challenge Hour','Special Meet','The Great Relay','The Practice Session','Final Round','Training Day','The Exhibition']),
 ('Science documentary','Wissenschaftsdoku','Documentaire scientifique','Documental científico','Documentario scientifico',
  ['The Curious Lens','A Room of Questions','The Analog Observatory','The Clockwork Studio','Beyond the Picture','The Lantern Laboratory','The Quiet Experiment','Discovery on the Dial'],
  ['An Imagined Experiment','Field Notes','The Question Hour','Through a Different Lens','Special Demonstration','In the Studio','The Unfinished Question','Season of Discovery']),
 ('Daytime drama','Tagesdrama','Drame de journée','Drama diurno','Dramma diurno',
  ['The House Across the Frame','Elmglass Lane','The Violet Drawing Room','The Lantern Inn','The Glass Stair','The Cottonwood Hotel','The Empty Chair','The Indigo Garden'],
  ['A New Arrival','And Another Secret','Before the Curtain','Under Soft Lights','An Unexpected Visit','The Afternoon Chapter','Behind the Door','After the Rehearsal']),
 ('Western serial','Westernserie','Série western','Serie del oeste','Serie western',
  ['The Dusty Signal','Red Kettle County','The Lantern Ranch','Juniper Mesa','The Copper Saddle','The Velvet Prairie','Rain on Amber Ridge','The Last Painted Frontier'],
  ['Return to the Set','At Sundown','The Unexpected Rider','Beyond the Backlot','A Quiet Journey','The Evening Chapter','Across the Dust','A New Trail']),
 ('Experimental signal','Experimentelles Signal','Signal expérimental','Señal experimental','Segnale sperimentale',
  ['The Unnumbered Channel','The Pattern Between','Chromatic Echoes','The Half Frame','A Circle of Static','A Window in the Noise','The Clock Without Hands','The Missing Pattern'],
  ['An Interval','Before Synchronization','In Another Format','A Fragment Recovered','Between Frames','The Second Echo','After the Test Signal','The Unfinished Loop']),
 ('Lost programme','Verschollene Sendung','Programme perdu','Programa perdido','Programma perduto',
  ['The Unlabeled Tape','The Guest Without Credits','A Box of Frames','Memory Without a Scene','Studio at the Edge','The Forgotten Intro','The Empty Schedule','After the End Titles'],
  ['Recovered Edition','The Lost Chapter','An Unknown Take','Without an Ending','The Deleted Scene','The Missing Guest','The Forgotten Cue','The Undated Special'])
]
programs={}
for network,row in zip(NIDS,GENRES):
 genre,de,fr,es,it,prefix,suffix=row
 tr(genre,de,fr,es,it)
 programs[network]=dict(genre=genre,prefixes=prefix,suffixes=suffix)
memories=['A forgotten stage door appeared between two impossible scenes.','A friend waved during a broadcast that nobody recalls.','A cue card bore familiar handwriting from an unrecorded episode.','An imaginary guest returned long after their last appearance.','The same painted cloud appeared on two unrelated fictional sets.','A studio clock stopped precisely when an old theme ended.','One episode has credits but no visible cast.','A quiet rehearsal continued after the studio lights went out.','A tiny original prop survived when every surrounding frame faded.','A recording contains a still image of an empty chair that feels familiar.','A lost title card appeared behind an ordinary scene.','An unexplained pause preceded the character’s first remembered scene.']
motivations=['Protect the fictional cast and their fragile memories.','Find an audience that appreciates new original stories.','Preserve lost programs without trapping the people who came from them.','Discover the origin of a forgotten fictional prop.','Finish an imagined performance on their own terms.','Help colleagues understand why their stories matter.','Learn to improvise beyond the old script.','Find a safe place between changing channels.','Create an honest performance in a different genre.','Restore the signal and leave room for unexpected stories.']
relation=['Treasures the original series but wants to move forward.','Grateful for an old role, yet reluctant to repeat it forever.','Treats the show as a cherished but fictional home.','Feels conflicted about the final scene that was never aired.','Enjoys revisiting the set without accepting its old limits.','Wonders why a familiar guest simply vanished from the credits.','Would like the original program to be remembered accurately.','Finds comfort in ordinary rehearsals rather than legendary scenes.']
awareness=['Knows the world is a fictional television signal and accepts it.','Suspects the old scenes were written, but has no proof.','Understands the distinction between performance and personal identity.','Treats the surrounding signal as a familiar but mysterious home.','Remembers scripted dialogue but chooses freely now.','Finds questions about the audience intriguing rather than frightening.']
for en,arrde in [
(memories,['Eine vergessene Studiotür tauchte zwischen unmöglichen Szenen auf.','Ein Freund winkte während einer Sendung, an die sich niemand erinnert.','Eine Stichwortkarte trug bekannte Handschrift aus einer nicht aufgezeichneten Folge.','Ein erfundener Gast kehrte lange nach seinem letzten Auftritt zurück.','Dieselbe gemalte Wolke erschien auf zwei verschiedenen Kulissen.','Eine Studiouhr blieb stehen, als eine alte Melodie endete.','Eine Folge besitzt Abspann, aber keine sichtbare Besetzung.','Eine stille Probe ging weiter, nachdem das Studiolicht erlosch.','Eine kleine Requisite blieb erhalten, als alle umliegenden Bilder verblassten.','Eine Aufzeichnung enthält ein vertrautes Standbild eines leeren Stuhls.','Eine verlorene Titelkarte erschien hinter einer gewöhnlichen Szene.','Eine unerklärliche Pause ging der ersten erinnerten Szene voraus.']),
(motivations,['Die erfundene Besetzung und ihre fragilen Erinnerungen schützen.','Ein Publikum für neue eigene Geschichten finden.','Verlorene Programme erhalten, ohne deren Figuren zu fesseln.','Den Ursprung einer vergessenen fiktiven Requisite entdecken.','Einen erfundenen Auftritt selbstbestimmt abschließen.','Kollegen vermitteln, warum ihre Geschichten zählen.','Abseits des alten Skripts improvisieren lernen.','Einen sicheren Ort zwischen wechselnden Kanälen finden.','Einen ehrlichen Auftritt in einem anderen Genre schaffen.','Das Signal wiederherstellen und Raum für unerwartete Geschichten lassen.']),
(relation,['Schätzt die ursprüngliche Serie, möchte aber weiterkommen.','Dankbar für die alte Rolle, will sie jedoch nicht ewig wiederholen.','Betrachtet die Sendung als geliebtes, aber fiktives Zuhause.','Hat gemischte Gefühle wegen einer nie ausgestrahlten Schlussszene.','Besucht gern das Set, ohne dessen alte Grenzen zu akzeptieren.','Fragt sich, warum ein vertrauter Gast aus dem Abspann verschwand.','Wünscht, dass man sich korrekt an das ursprüngliche Programm erinnert.','Findet Trost in gewöhnlichen Proben statt legendären Szenen.']),
(awareness,['Weiß, dass die Welt ein fiktives Fernsehsignal ist, und akzeptiert es.','Vermutet, dass alte Szenen geschrieben wurden, hat aber keine Beweise.','Versteht die Unterscheidung zwischen Auftritt und eigener Identität.','Betrachtet das Signal als vertrautes, geheimnisvolles Zuhause.','Erinnert sich an vorgegebene Dialoge, entscheidet jetzt aber selbst.','Findet Fragen über das Publikum spannend statt beängstigend.'])]:
 for en_,de_ in zip(en,arrde):tr(en_,de_)
stages=['Early visual design','Established screen appearance','Seasoned production design','Well-preserved visual form','Restored frame appearance']
familiarity=['Unknown guest','Local favorite','Recurring cast member','Recognizable screen presence','Cult favorite']
for x,y in zip(stages,['Früher Entwurf','Etablierte Bildschirmgestalt','Erfahrenes Produktionsdesign','Gut erhaltene Darstellungsform','Restaurierte Bildgestalt']):tr(x,y)
for x,y in zip(familiarity,['Unbekannter Gast','Lokaler Publikumsliebling','Wiederkehrende Besetzung','Bekannte Bildschirmpräsenz','Kultfigur']):tr(x,y)
write('content/broadcast_identity.json',dict(enabled=True,year_start=1980,year_end=1989,network_dimension='network',programs=programs,memories=memories,motivations=motivations,relationships=relation,awareness=awareness,visual_stages=stages,familiarity=familiarity,human_forms=['live_action_human','cel_animated_human'],older_classes=['news_anchor','television_scientist','documentary_presenter','investigative_journalist','broadcast_technician','talk_show_host'],younger_classes=['fitness_instructor','action_hero','sports_champion','stunt_performer']))
write('content/dream_identity.json',dict(enabled=True,origin_dimension='network',origin_dreams=['An original fictional television production.','A previously unrecorded imagined episode.','A different part of the invented studio universe.'],memory_fragments=memories))
# UI labels for all locale dictionaries.
for row in [
 ('Broadcast identity','Fernsehidentität','Identité télévisuelle','Identidad televisiva','Identità televisiva'),
 ('Original programme','Ursprüngliche Sendung','Programme d’origine','Programa original','Programma originale'),
 ('Programme genre','Fernsehgenre','Genre','Género','Genere'),
 ('Original role','Ursprüngliche Rolle','Rôle original','Papel original','Ruolo originale'),
 ('Production year','Produktionsjahr','Année de production','Año de producción','Anno di produzione'),
 ('Broadcast period','Ausstrahlungszeitraum','Période de diffusion','Período de emisión','Periodo di trasmissione'),
 ('Former television network','Früherer Fernsehsender','Ancien réseau télévisé','Antigua cadena televisiva','Ex rete televisiva'),
 ('Depicted age','Dargestelltes Alter','Âge représenté','Edad representada','Età rappresentata'),
 ('Visible age','Sichtbares Alter','Âge apparent','Edad visible','Età apparente'),
 ('Years in the signal','Existenzjahre im Signal','Années dans le signal','Años en la señal','Anni nel segnale'),
 ('Visual development stage','Visuelle Entwicklungsstufe','Stade visuel','Etapa visual','Stadio visivo'),
 ('Audience recognition','Bekanntheitsgrad','Reconnaissance du public','Reconocimiento del público','Riconoscimento del pubblico'),
 ('Broadcast memory','Fernseherinnerung','Souvenir d’émission','Recuerdo televisivo','Ricordo televisivo'),
 ('Relationship to original programme','Verhältnis zur ursprünglichen Sendung','Rapport au programme original','Relación con el programa original','Rapporto con il programma originale'),
 ('Awareness of fictional existence','Bewusstsein über die fiktive Existenz','Conscience de l’existence fictive','Conciencia de la existencia ficticia','Consapevolezza dell’esistenza fittizia'),
 ('Personal broadcast motivation','Persönliche Fernsehmotivation','Motivation personnelle','Motivación personal','Motivazione personale'),
 ('Not biological','Nicht biologisch','Non biologique','No biológico','Non biologico'),
 ('Alternative guest illustration','Alternative Gastillustration','Illustration invitée alternative','Ilustración invitada alternativa','Illustrazione ospite alternativa'),
 ('Original broadcast appearance','Ursprüngliche Bildschirmgestalt','Apparence de diffusion originale','Aspecto original de emisión','Aspetto originale della trasmissione'),
 ('Character Form','Charakterform','Forme du personnage','Forma del personaje','Forma del personaggio'),
 ('Character Forms','Charakterformen','Formes des personnages','Formas de personajes','Forme dei personaggi'),
 ('Broadcast production completed','Fernsehproduktion abgeschlossen','Production télévisée terminée','Producción televisiva completada','Produzione televisiva completata'),
 ('Shared broadcast appearance','Gemeinsamer Fernsehauftritt','Apparition télévisée commune','Aparición televisiva compartida','Apparizione televisiva condivisa'),
 ('Recovered programme','Wiederhergestellte Sendung','Programme récupéré','Programa recuperado','Programma recuperato'),
]:tr(*row)
# More concrete German subtype descriptors; proper invented names remain stable
# as collectible labels across locales. Content remains untranslated only where
# a proper invented title, not a game label.
SUB_DE=[
 ['Studioprofi','Außenkorrespondent','Tagesprogramm-Stammgast','Primetime-Star','Late-Night-Gast','Bühnenprofi'],
 ['Cel-Actionabenteurer','Cel-Fantasywanderer','Slapstick-Figur','Cel-Science-Fiction-Pilot','Cel-Bildungsmoderator','Dunkles Cel-Abenteuer'],
 ['Sprung-Horn','Wolkenhüpfer','Bandflosse','Kieselschnabel','Tintenstreifen','Mondmotte'],
 ['Drehknopfbot','Klappschalen-Einheit','Federläufer','Blechkurier','Kugelmechaniker','Panelgeist'],
 ['Lehmkoloss','Filzkrabbler','Pappwanderer','Drahtmotte','Wachsvertrauter','Holzsonderling'],
 ['Latex-Sumpfling','Samtpirscher','Gummi-Riffgesicht','Schaumstoff-Gargoyle','Laternenmaul','Kabelhülle'],
 ['Socken-Darsteller','Filzherold','Holzmarionette','Schaumstoff-Handpuppe','Papier-Stabpuppe','Flickwerk-Gast'],
 ['Müslikomet','Blasen-Karton','Stoff-Zitrus','Band-Waschbär','Blech-Teekanne','Jingle-Drachen'],
 ['Plauderuhr','Tanzschirm','Sprechtoaster','Nieslampe','Wandernde Bandspule','Hüpfmikrofon'],
 ['Silberecho','Chroma-Geist','Verblassendes Phantom','Projektionsgespenst','Zweiton-Erscheinung','Archivschatten'],
 ['Schneedrift','Chromariss','Rollender Geist','Pulsfransen','Knisterschwarm','Zischknoten'],
 ['Bildsplitter','Farbrückstand','Synchron-Splitter','Vorspur','Schleifenrest','Phasen-Schrott'],
 ['Keilwanderer','Rasterhüpfer','Streifenorakel','Farbbaldengeist','Kreisrufer','Schraffurzeuge'],
 ['Spulenläufer','Röhrenschrank','Knopfläufer','Kanaldroide','Relaisbegleiter','Linsenwächter']]
for s,des in zip(S,SUB_DE):
 for (en,detail),de in zip(s[10],des):
  tr(en,de);tr(en+' — original broadcast',de+' — Originalsendung');tr(en+' — guest illustration',de+' — Gastillustration')
  L['de'][detail]=de+' mit klar erkennbarer, individuell gestalteter Anatomie und sendungstypischen Farben und Oberflächen.'
 # The engine uses full visual strings in dossiers; keep German fully readable.
 L['de'][s[7]]=s[2]+': klar erkennbare, original erfundene Darstellungsform mit authentischen analogen Merkmalen der 1980er-Jahre.'
for i,(name,de,fr,es,it,role,secondary,damage,res,pref,desc) in enumerate(C):
 L['de'][desc]=de+' mit eigenem zeittypischem Auftritt und Requisiten.'
 L['de'][classes[i]['description']]=de+' mit eigenen fiktiven Sendetechniken für das Team.'
 tr(name+' Expertise',de+'-Expertise',fr+' – expertise',es+' – experiencia',it+' – competenza')
for i,row in enumerate(N):
 L['de'][row[7]]=row[1]+': individuelle, wirksame Spezialisierung und Zusammenarbeit.'
 tr(row[0]+' Collection',row[1]+'-Kollektion',row[2]+' – collection',row[3]+' – colección',row[4]+' – collezione')
for s in S:tr(s[1]+' Collection',s[2]+'-Kollektion',s[3]+' – collection',s[4]+' – colección',s[5]+' – collezione')
(R/'scripts/broadcast-identity-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
# Compact but actual multilingual game descriptions. Each class and form has a
# specific description, no English placeholders disguised as translations.
CL_DESC={
'de':['Moderiert Nachrichten mit ruhiger, präziser Stimme und koordiniert das Team.','Berichtet von fiktiven Schauplätzen mit tragbarem Mikrofon und Feldjacke.','Erklärt wechselnde Wetterlagen auf einer analogen Karte.','Leitet aufmerksame Gespräche und unterstützt andere Darsteller.','Sammelt Indizien mit Notizbuch und Tonbandgerät.','Zeichentrickheld mit kantiger Silhouette und unverwechselbarem Kostüm.','Theatralischer Zeichentrickgegner, der mit überzeichneten Winkeln arbeitet.','Täuscht spielerisch durch elastische Bewegungen und visuelle Pointen.','Tüftelt an originellen gezeichneten Geräten.','Fröhliche kompakte Begleitfigur, die den Hauptdarsteller unterstützt.','Stellt eine erfundene Kreatur in handgefertigtem Trickeffektmaterial dar.','Ausdrucksstarke Figur auf stimmungsvoller Horrorkulisse.','Monster mit deutlich nichtmenschlicher, handgeformter Anatomie.','Spektralerscheinung mit durchscheinender Filmsilhouette.','Gestaltet Miniaturen und harmlose Studiorequisiten.','Präsentiert erfundene Produkte mit freundlicher Überzeugungskraft.','Lebendiges, original gestaltetes Maskottchen aus Schaumstoff und Plüsch.','Führt originelle Geräte in einer fiktiven Dauerwerbesendung vor.','Moderiert eine Quizshow vor einer erfundenen Punktanzeige.','Entwickelt eigene komische Gesten und Pointen.','Verkörpert eine entschlossene Abenteurerfigur mit praktischer Kleidung.','Erzeugt dynamische Szenen mit harmlosen Requisiten und gepolstertem Kostüm.','Sportdarsteller mit zeittypischem, markenfreiem Sportdress.','Leitet energiegeladene Aerobic-Auftritte in bunter Kleidung.','Bühnenfigur mit eigenem Kostüm und Musikinstrument.','Erklärt erfundene Experimente in einer historischen Studiokulisse.','Führt aufmerksam durch imaginäre reportageartige Szenen.','Betreut analoge Regler und das fiktive Sendesignal.','Verkörpert sichtbare Signalveränderungen und abstrakte Wellen.','Verwandelt analoges Rauschen in geordnete, original erfundene Formen.'],
'fr':['Présente les nouvelles d’une voix posée et coordonne l’équipe.','Réalise des reportages fictifs avec un microphone portable et une veste de terrain.','Présente la météo sur un tableau analogique illustré.','Anime des conversations attentives et aide ses partenaires.','Réunit des indices dans un carnet et sur un magnétophone.','Héros animé au costume original et à la silhouette dessinée.','Méchant animé aux angles expressifs et à la présence théâtrale.','Improvise grâce à des mouvements élastiques et des gags visuels.','Construit des gadgets imagés et originaux.','Compagnon compact et joyeux qui soutient les autres figures.','Incarne une créature fictive aux matières artisanales.','Figure expressive dans un décor d’horreur de studio.','Monstre original à l’anatomie non humaine sculptée.','Apparition translucide composée d’images filmiques.','Réalise des miniatures et des accessoires de studio.','Présente des produits fictifs avec enthousiasme.','Mascotte vivante originale en mousse et tissu.','Démontre des gadgets inventés dans une émission de téléachat.','Anime un jeu devant un tableau de scores original.','Crée des gestes et des gags scéniques originaux.','Incarne un aventurier déterminé en tenue pratique.','Joue des scènes dynamiques avec costume rembourré et accessoires inoffensifs.','Athlète fictif en tenue sportive historique sans marque.','Anime des séances d’aérobic en tenue colorée.','Interprète en costume original avec un instrument d’époque.','Explique des expériences imaginaires dans un studio historique.','Guide les spectateurs dans des reportages imaginaires.','Gère les commandes analogiques et le signal fictif.','Incarne des ondes et transformations du signal.','Tisse les parasites analogiques en formes originales.'],
'es':['Presenta las noticias con voz serena y coordina al equipo.','Realiza reportajes ficticios con micrófono portátil y ropa de campo.','Explica el tiempo ante un panel analógico ilustrado.','Conduce conversaciones atentas y apoya al reparto.','Recopila pistas en un cuaderno y una grabadora.','Héroe dibujado con silueta y vestuario originales.','Villano animado de formas angulares y expresión teatral.','Improvisa con movimientos elásticos y gags visuales.','Inventa artilugios ilustrados y originales.','Compañero animado compacto y alegre que apoya al reparto.','Interpreta una criatura ficticia con materiales artesanales.','Personaje expresivo en un decorado clásico de terror.','Monstruo original de anatomía no humana esculpida.','Aparición translúcida formada por imágenes de película.','Crea miniaturas y atrezo de estudio inocuo.','Presenta productos ficticios con entusiasmo.','Mascota original viviente de espuma y tela.','Demuestra aparatos inventados en una teletienda ficticia.','Conduce un concurso con un marcador original.','Crea gestos cómicos y gags escénicos originales.','Interpreta a un aventurero decidido con ropa práctica.','Protagoniza escenas dinámicas con vestuario acolchado y atrezo inocuo.','Atleta ficticio con ropa deportiva histórica sin marca.','Dirige sesiones de aeróbic con ropa colorida.','Actúa con vestuario original e instrumento de época.','Explica experimentos imaginarios en un estudio histórico.','Guía al público por reportajes imaginarios.','Controla mandos analógicos y el ficticio sistema de señal.','Representa ondas y transformaciones de la señal.','Teje estática analógica en formas originales.'],
'it':['Presenta il notiziario con voce calma e coordina la squadra.','Realizza servizi immaginari con microfono portatile e giacca da esterno.','Spiega il meteo davanti a una mappa analogica illustrata.','Conduce conversazioni attente e sostiene il cast.','Raccoglie indizi con taccuino e registratore.','Eroe animato dal costume originale e dal profilo marcato.','Cattivo animato dalla presenza teatrale e dai lineamenti angolari.','Improvvisa con movimenti elastici e gag visive.','Inventa congegni disegnati e originali.','Spalla animata compatta e allegra che aiuta gli altri.','Interpreta una creatura immaginaria con materiali artigianali.','Personaggio espressivo su un set horror di studio.','Mostro originale dall’anatomia non umana scolpita.','Apparizione traslucida composta da immagini filmiche.','Crea miniature e oggetti di scena innocui.','Presenta prodotti immaginari con entusiasmo.','Mascotte vivente originale in tessuto e gommapiuma.','Dimostra congegni inventati in una televendita immaginaria.','Conduce un quiz davanti a un tabellone originale.','Crea gesti comici e gag di scena originali.','Interpreta un avventuriero risoluto con abiti pratici.','Recita scene dinamiche con costume imbottito e oggetti innocui.','Atleta immaginario con abbigliamento sportivo storico senza marchi.','Conduce lezioni di aerobica con vestiti colorati.','Si esibisce con costume originale e strumento d’epoca.','Spiega esperimenti immaginari in uno studio storico.','Guida il pubblico attraverso reportage immaginari.','Gestisce manopole analogiche e il segnale immaginario.','Incarna onde e trasformazioni del segnale.','Intreccia disturbi analogici in forme originali.']}
for lang,rows in CL_DESC.items():
 for i,desc in enumerate(rows):
  L[lang][C[i][-1]]=desc;L[lang][classes[i]['description']]=desc
FORM_DESC={
'de':['Erwachsene fiktive Realfilmfigur, fotografiert in einer analogen Studiokulisse der 1980er-Jahre.','Handgezeichnete erwachsene Cel-Animationsfigur mit flächigen Farben und markanten Konturen.','Eigenständige nichtmenschliche Zeichentrickkreatur mit überzeichneten Konturen.','Handgemalter animierter Roboter aus gezeichneten Metallteilen und Gelenken, ohne menschliche Haut.','Handgefertigtes Stop-Motion-Modell mit sichtbaren taktilen Materialien und Gelenken.','Fiktives praktisches Latex- und Schaumstoffmonster mit geformter Anatomie.','Lebendige Theaterpuppe mit sichtbaren Nähten, gestickten oder geformten Merkmalen.','Lebendiges Werbemaskottchen aus klar erkennbaren handgefertigten Kostümmaterialien.','Beseelter gezeichneter Gegenstand, dessen Gegenstandsform erhalten bleibt.','Geisterhafte Erscheinung aus transparenten analogen Filmbildern.','Nichtmenschliches Wesen aus Schwarzweißrauschen und analoger Interferenz.','Fragmentarische Sendegestalt aus verzerrten analogen Bildstücken.','Nichtmenschliches geometrisches Wesen aus abstrakten Testbildmustern.','Historisch anmutendes mechanisches Fernsehwesen aus Gehäusen, Linsen und Gelenken.'],
'fr':['Personnage adulte fictif en prise de vues réelle dans un studio analogique des années 1980.','Adulte dessiné sur celluloïd avec aplats de couleur et contours marqués.','Créature animée non humaine originale aux contours exagérés.','Robot animé peint, formé de panneaux et articulations dessinés, sans peau humaine.','Maquette artisanale en stop-motion aux articulations et matières visibles.','Monstre fictif à effets pratiques en latex et mousse, avec anatomie sculptée.','Marionnette vivante avec coutures et traits brodés ou moulés.','Mascotte publicitaire vivante constituée de matériaux de costume artisanaux.','Objet animé dont la silhouette d’objet reste intacte.','Apparition fantomatique composée d’images analogiques transparentes.','Être non humain composé de neige et parasites analogiques.','Entité incomplète composée de fragments d’images analogiques.','Être géométrique non humain formé de motifs de mire abstraits.','Être mécanique d’époque fabriqué avec boîtier, lentilles et articulations.'],
'es':['Personaje adulto ficticio de imagen real en un estudio analógico de los años 1980.','Adulto dibujado en cels con colores planos y trazos definidos.','Criatura animada no humana original de contornos exagerados.','Robot animado pintado con paneles y articulaciones dibujados, sin piel humana.','Maqueta artesanal en stop motion con materiales y articulaciones visibles.','Monstruo ficticio de látex y espuma con anatomía esculpida.','Títere vivo con costuras y rasgos bordados o moldeados.','Mascota publicitaria viva de materiales de disfraz artesanales.','Objeto animado cuya silueta de objeto permanece intacta.','Aparición fantasmal de imágenes analógicas transparentes.','Entidad no humana fabricada de ruido e interferencia analógica.','Entidad incompleta compuesta de fragmentos de imágenes analógicas.','Ser geométrico no humano de patrones de prueba abstractos.','Ser mecánico de época con carcasa, lentes y articulaciones.'],
'it':['Personaggio adulto immaginario filmato in uno studio analogico degli anni Ottanta.','Adulto disegnato su cel con colori piatti e contorni marcati.','Creatura animata non umana originale dai contorni esagerati.','Robot animato dipinto con pannelli e giunti disegnati, senza pelle umana.','Modellino artigianale in stop motion con materiali e giunti visibili.','Mostro immaginario in lattice e schiuma con anatomia scolpita.','Pupazzo vivente con cuciture e tratti ricamati o modellati.','Mascotte pubblicitaria vivente in materiali da costume artigianali.','Oggetto animato che mantiene la propria sagoma.','Apparizione spettrale composta da immagini analogiche trasparenti.','Entità non umana composta da disturbo e rumore analogico.','Entità incompleta composta da frammenti di immagini analogiche.','Essere geometrico non umano di motivi di monoscopio astratti.','Essere meccanico d’epoca con involucro, lenti e giunti.']}
SUB_I18N={
'fr':[
'Vétéran du studio|Correspondant de terrain|Habitué du programme de jour|Vedette de soirée|Invité de nuit|Professionnel de scène',
'Aventurier animé|Nomade animé fantastique|Personnage burlesque|Pilote animé de science-fiction|Présentateur éducatif animé|Aventure animée sombre',
'Corne à ressort|Sauteur nuageux|Nageoire ruban|Bec de galet|Rayure d’encre|Papillon lunaire',
'Robot à cadrans|Unité coquille|Marcheur à ressorts|Messager de fer-blanc|Mécanicien sphérique|Esprit de panneau',
'Colosse d’argile|Rampant de feutre|Promeneur de carton|Papillon de fil|Familier de cire|Curiosité de bois',
'Être des marais en latex|Rôdeur de velours|Visage de récif en caoutchouc|Gargouille de mousse|Gueule lanterne|Enveloppe de câbles',
'Interprète chaussette|Héraut de feutre|Marionnette de bois|Poupée à main en mousse|Poupée de papier à tige|Invité en patchwork',
'Comète de céréales|Carton à bulles|Agrume en tissu|Raton à ruban|Théière de fer-blanc|Cerf-volant musical',
'Horloge bavarde|Parapluie dansant|Grille-pain parlant|Lampe qui éternue|Bobine vagabonde|Micro bondissant',
'Écho d’argent|Fantôme chromatique|Fantôme effacé|Spectre projeté|Apparition bichrome|Ombre d’archive',
'Amas de neige|Déchirure chromatique|Fantôme déroulant|Frange pulsée|Essaim de crépitements|Nœud de souffle',
'Éclat d’image|Résidu de couleur|Éclat de synchro|Prépiste|Reste de boucle|Débris de phase',
'Nomade en secteur|Sauteur de grille|Oracle rayé|Esprit de barres colorées|Appeleur de cercles|Témoin hachuré',
'Marcheur à bobines|Armoire à tubes|Coureur à boutons|Droïde de chaîne|Compagnon relais|Gardien optique'],
'es':[
'Veterano de estudio|Corresponsal de campo|Habitual diurno|Estrella de máxima audiencia|Invitado nocturno|Profesional de escenario',
'Aventurero animado|Viajero de fantasía animado|Personaje cómico|Piloto animado de ciencia ficción|Presentador educativo animado|Aventura animada oscura',
'Cuerno de resorte|Saltanubes|Aleta de cinta|Pico de guijarro|Raya de tinta|Polilla lunar',
'Robot de diales|Unidad concha|Andador de muelles|Mensajero de hojalata|Mecánico esférico|Duende de panel',
'Coloso de arcilla|Rastrero de fieltro|Viajero de cartón|Polilla de alambre|Familiar de cera|Rareza de madera',
'Criatura de pantano de látex|Acechador de terciopelo|Rostro de arrecife de goma|Gárgola de espuma|Boca linterna|Coraza de cables',
'Actor calcetín|Heraldo de fieltro|Marioneta de madera|Títere de espuma|Títere de papel con varilla|Invitado de retales',
'Cometa de cereal|Cartón de burbujas|Cítrico de tela|Mapache de cintas|Tetera de hojalata|Cometa musical',
'Reloj parlanchín|Paraguas bailarín|Tostadora parlante|Lámpara que estornuda|Carrete errante|Micrófono saltarín',
'Eco de plata|Fantasma cromático|Fantasma desvanecido|Espectro de proyección|Aparición bicolor|Sombra de archivo',
'Ventisca de nieve|Desgarro cromático|Fantasma rodante|Franja de pulso|Enjambre de chasquidos|Nudo de siseo',
'Esquirla de fotograma|Residuo de color|Astilla de sincronía|Pista anterior|Resto de bucle|Retal de fase',
'Viajero de cuñas|Saltador de cuadrícula|Oráculo de rayas|Duende de barras de color|Invocador de círculos|Testigo rayado',
'Caminante de carretes|Armario de válvulas|Corredor de mandos|Droide de canal|Compañero relé|Guardián de lentes'],
'it':[
'Veterano di studio|Inviato sul campo|Ospite diurno ricorrente|Star di prima serata|Ospite notturno|Professionista di scena',
'Avventuriero animato|Viandante fantasy animato|Personaggio comico|Pilota animato di fantascienza|Presentatore educativo animato|Avventura animata oscura',
'Corno a molla|Saltanuvole|Pinna a nastro|Becco di ciottolo|Striscia d’inchiostro|Falena lunare',
'Robot a manopole|Unità conchiglia|Camminatore a molla|Corriere di latta|Meccanico sferico|Spiritello di pannello',
'Colosso d’argilla|Strisciante di feltro|Viandante di cartone|Falena di filo|Famiglio di cera|Stranezza di legno',
'Creatura palustre in lattice|Predatore di velluto|Volto di barriera in gomma|Gargolla di schiuma|Bocca lanterna|Involucro di cavi',
'Interprete calzino|Araldo di feltro|Marionetta di legno|Pupazzo di gommapiuma|Pupazzo di carta a stecca|Ospite a toppe',
'Cometa di cereali|Cartone a bolle|Agrume di stoffa|Procione a nastro|Teiera di latta|Aquilone musicale',
'Orologio chiacchierone|Ombrello danzante|Tostapane parlante|Lampada che starnutisce|Bobina errante|Microfono saltellante',
'Eco d’argento|Fantasma cromatico|Fantasma sbiadito|Spettro proiettato|Apparizione bicolore|Ombra d’archivio',
'Cumulo di neve|Strappo cromatico|Fantasma rotolante|Frangia pulsante|Sciame crepitante|Nodo di sibilo',
'Scheggia di fotogramma|Residuo cromatico|Scheggia di sincronismo|Pretraccia|Resto di ciclo|Ritaglio di fase',
'Viandante a spicchi|Saltatore di griglia|Oracolo a strisce|Spiritello a barre colorate|Evocatore di cerchi|Testimone tratteggiato',
'Camminatore a bobine|Armadio a valvole|Corridore a manopole|Droide di canale|Compagno relè|Guardiano ottico']}
for lang,rows in FORM_DESC.items():
 for i,desc in enumerate(rows):
  L[lang][S[i][7]]=desc
  if lang=='de':continue
  translated=SUB_I18N[lang][i].split('|')
  for (en,detail),native in zip(S[i][10],translated):
   L[lang][en]=native
   L[lang][en+' — original broadcast']=native+' — '+{'fr':'diffusion originale','es':'emisión original','it':'trasmissione originale'}[lang]
   L[lang][en+' — guest illustration']=native+' — '+{'fr':'illustration invitée','es':'ilustración invitada','it':'illustrazione ospite'}[lang]
   L[lang][detail]=native+'. '+desc
NETWORK_DESC={
'de':['Präzise Koordination und klare Nachrichten unter Druck.','Stimmungsvolle Spannung, Widerstandsfähigkeit und spektrale Kontrolle.','Elastische Zeichentricklogik, Improvisation und einfallsreiche Unterstützung.','Erholung, Optimismus und Ressourcenunterstützung in fiktiven Werbeszenen.','Entschlossenes, schnelles offensives Spiel.','Rhythmisches Timing und gemeinsame Initiativen.','Ausdauer, Belastbarkeit und sportliches Tempo.','Analyse, Rekonstruktion und kontrollierte Effekte.','Soziale Unterstützung, Schutz und dramatisches Timing.','Standhaftigkeit und sorgfältig getimte Action.','Widerstand gegen Störungen und begrenzte Signaltechniken.','Flexible Wiederentdeckung und Zusammenarbeit vergessener Formate.'],
'fr':['Coordination précise et clarté sous pression.','Tension atmosphérique, résilience et contrôle spectral.','Logique animée élastique, improvisation et soutien inventif.','Récupération, optimisme et soutien des ressources.','Jeu offensif rapide et déterminé.','Rythme, initiatives partagées et coordination.','Endurance, résistance et rythme compétitif.','Analyse, reconstruction et effets contrôlés fiables.','Soutien social, protection et rythme dramatique.','Résilience stable et actions bien synchronisées.','Tolérance aux parasites et techniques de signal bornées.','Redécouverte et coopération entre formats oubliés.'],
'es':['Coordinación precisa e información clara bajo presión.','Tensión atmosférica, resistencia y control espectral.','Lógica animada elástica, improvisación y apoyo creativo.','Recuperación, optimismo y apoyo de recursos.','Juego ofensivo rápido y decidido.','Ritmo, iniciativa compartida y coordinación.','Resistencia, constancia y ritmo competitivo.','Análisis, reconstrucción y efectos controlados fiables.','Apoyo social, protección y sincronía dramática.','Resistencia estable y acciones bien sincronizadas.','Tolerancia a las interferencias y técnicas de señal limitadas.','Redescubrimiento flexible y cooperación entre formatos olvidados.'],
'it':['Coordinamento preciso e chiarezza sotto pressione.','Tensione atmosferica, resilienza e controllo spettrale.','Logica animata elastica, improvvisazione e sostegno inventivo.','Recupero, ottimismo e sostegno delle risorse.','Gioco offensivo rapido e determinato.','Ritmo, iniziative condivise e coordinamento.','Resistenza, costanza e ritmo competitivo.','Analisi, ricostruzione ed effetti controllati affidabili.','Sostegno sociale, protezione e tempi drammatici.','Resilienza costante e azioni ben sincronizzate.','Tolleranza ai disturbi e tecniche di segnale limitate.','Riscoperta flessibile e cooperazione tra formati dimenticati.']}
for lang,rows in NETWORK_DESC.items():
 for n,d in zip(N,rows):L[lang][n[7]]=d
TRAIT_NAMES={
'fr':'Artiste né|Vétéran de grande écoute|Charisme naturel|Physique animée|Méthode d’acteur|Résistance au signal|Génie publicitaire|Timing dramatique|Voix inoubliable|Talent technique|Format dépassé|Facilement distrait|Favori culte|Conscience du quatrième mur|Surjeu|Vedette oubliée|Élocution parfaite|Rebond comique|Discipline de studio|Répétition calme|Mémoire des fiches|Talent d’improvisation|Maître des accessoires|Confiance en gros plan|Technicien de scène chevronné|Intervieweur né|Patience de l’écran|Caméra stable|Narrateur analytique|Partenaire fiable|Contour lumineux|Voix claire dans le bruit|Sauveur de bobines|Secours de studio|Présence scénique brillante|Changement rapide de costume|Rythme athlétique|Rival amical|Auditeur attentif|Image par image|La pratique rend parfait|Producteur indépendant|Sensation locale|Accueil chaleureux|Flou artistique|Interprète résilient|Visage familier|Monologue final|Optimiste rétro|Improvisation brillante|Scénario inadapté|Trac|Signal délavé|Faible attrait public|Dialogue oublié|Retour bruyant|Entrée maladroite|Accessoire délicat|Voleur de scène|Répétition agitée|Silence gênant|Prodige d’une prise|Cadrage inhabituel|Signal tardif|Premier rôle ambitieux|Trop de prises|Montage brut|Longue publicité|Rythme décalé|Projecteur incertain|Trop préparé|Talent caché|Bravade fragile|Géant doux|Célèbre mais fatigué|Charme de l’outsider|Familiarité du bruit|Public sélectif|Monteur perfectionniste|Animateur imprévisible|Format expérimental|Jouer malgré les difficultés|Nervosité du dernier épisode|Charme vintage',
'es':'Artista nato|Veterano de máxima audiencia|Carisma natural|Física animada|Actor de método|Resistencia a la señal|Genio publicitario|Momento dramático|Voz inolvidable|Talento técnico|Formato anticuado|Fácilmente distraído|Favorito de culto|Conciencia de la cuarta pared|Sobreactuación|Estrella olvidada|Dicción perfecta|Rebote cómico|Disciplina de estudio|Ensayo tranquilo|Memoria de tarjetas|Talento improvisador|Maestro de atrezo|Confianza en primer plano|Técnico de escena veterano|Entrevistador nato|Paciencia de pantalla|Cámara estable|Narrador analítico|Elenco fiable|Contorno luminoso|Voz clara entre ruido|Salvador de carretes|Primeros auxilios de estudio|Presencia brillante|Cambio rápido de vestuario|Ritmo atlético|Rival amistoso|Oyente atento|Fotograma a fotograma|La práctica hace al maestro|Productor independiente|Sensación local|Bienvenida cálida|Enfoque suave|Intérprete resistente|Rostro familiar|Monólogo final|Optimista retro|Improvisación brillante|Guion inadecuado|Pánico escénico|Señal desvanecida|Escaso atractivo de público|Diálogo olvidadizo|Retroalimentación ruidosa|Entrada torpe|Atrezo delicado|Ladrón de escena|Ensayo inquieto|Silencio incómodo|Prodigio de una toma|Encuadre inusual|Entrada tardía|Protagonista ambicioso|Demasiadas tomas|Montaje preliminar|Largo anuncio|Ritmo peculiar|Foco poco fiable|Demasiado preparado|Talento oculto|Bravuconería frágil|Gigante amable|Famoso pero cansado|Encanto del desfavorecido|Familiaridad con estática|Público selectivo|Editor perfeccionista|Presentador impredecible|Formato experimental|Actuar pese a problemas|Nervios de final de temporada|Encanto vintage',
'it':'Intrattenitore nato|Veterano del prime time|Carisma naturale|Fisica animata|Attore di metodo|Resistenza al segnale|Genio pubblicitario|Tempo drammatico|Voce indimenticabile|Talento tecnico|Formato antiquato|Facilmente distratto|Favorito di culto|Consapevolezza della quarta parete|Eccesso di recitazione|Star dimenticata|Dizione perfetta|Ripresa comica|Disciplina di studio|Prova tranquilla|Memoria dei cartelli|Talento d’improvvisazione|Maestro degli oggetti di scena|Sicurezza in primo piano|Tecnico di scena esperto|Intervistatore nato|Pazienza da schermo|Telecamera stabile|Narratore analitico|Compagno affidabile|Contorno luminoso|Voce chiara nel rumore|Salvatore di bobine|Primo soccorso di studio|Presenza scenica brillante|Cambio rapido di costume|Ritmo atletico|Rivale amichevole|Ascoltatore attento|Fotogramma per fotogramma|La pratica rende perfetti|Produttore indipendente|Sensazione locale|Accoglienza calorosa|Messa a fuoco morbida|Interprete resiliente|Volto familiare|Monologo finale|Ottimista rétro|Improvvisazione brillante|Copione inadatto|Paura del palco|Segnale sbiadito|Scarso richiamo del pubblico|Dialogo dimenticato|Feedback rumoroso|Ingresso maldestro|Oggetto delicato|Ruba scena|Prova irrequieta|Silenzio imbarazzante|Meraviglia da un ciak|Inquadratura insolita|Segnale tardivo|Protagonista ambizioso|Troppi ciak|Montaggio grezzo|Lungo spot|Ritmo insolito|Riflettore inaffidabile|Troppo preparato|Talento nascosto|Spavalderia fragile|Gigante gentile|Famoso ma stanco|Fascino dello sfavorito|Familiarità con il rumore|Pubblico selettivo|Montatore perfezionista|Conduttore imprevedibile|Formato sperimentale|Recita nelle difficoltà|Nervi del finale|Fascino vintage'}
effect_labels={
 'de':{'expedition_reward':'Produktionsertrag','team_support':'Teamunterstützung','status_resistance':'Statusresistenz','support_healing':'Heilung anderer','evasion':'Ausweichen','attack':'Angriff','resource_regen':'Ressourcenregeneration','crit':'Kritische Trefferchance','low_hp_damage':'Schaden bei niedrigen LP','team_synergy':'Teamsynergie','status_accuracy':'Statusgenauigkeit','initiative':'Initiative','accuracy':'Genauigkeit','low_hp_healing':'Heilung bei niedrigen LP','crit_damage':'Kritischer Schaden','xp':'Erfahrung','last_ally_damage':'Schaden als letzter Verbündeter','defense':'Verteidigung','hp':'Maximale LP'},
 'fr':{'expedition_reward':'Rendement de production','team_support':'Soutien d’équipe','status_resistance':'Résistance aux statuts','support_healing':'Soins aux alliés','evasion':'Esquive','attack':'Attaque','resource_regen':'Régénération des ressources','crit':'Chance critique','low_hp_damage':'Dégâts à faibles PV','team_synergy':'Synergie d’équipe','status_accuracy':'Précision des statuts','initiative':'Initiative','accuracy':'Précision','low_hp_healing':'Soins à faibles PV','crit_damage':'Dégâts critiques','xp':'Expérience','last_ally_damage':'Dégâts du dernier allié','defense':'Défense','hp':'PV maximaux'},
 'es':{'expedition_reward':'Rendimiento de producción','team_support':'Apoyo del equipo','status_resistance':'Resistencia a estados','support_healing':'Curación de aliados','evasion':'Evasión','attack':'Ataque','resource_regen':'Regeneración de recursos','crit':'Probabilidad de crítico','low_hp_damage':'Daño con poca salud','team_synergy':'Sinergia de equipo','status_accuracy':'Precisión de estados','initiative':'Iniciativa','accuracy':'Precisión','low_hp_healing':'Curación con poca salud','crit_damage':'Daño crítico','xp':'Experiencia','last_ally_damage':'Daño del último aliado','defense':'Defensa','hp':'Salud máxima'},
 'it':{'expedition_reward':'Rendimento di produzione','team_support':'Supporto di squadra','status_resistance':'Resistenza agli stati','support_healing':'Cure agli alleati','evasion':'Schivata','attack':'Attacco','resource_regen':'Rigenerazione risorse','crit':'Probabilità critica','low_hp_damage':'Danno a salute bassa','team_synergy':'Sinergia di squadra','status_accuracy':'Precisione stati','initiative':'Iniziativa','accuracy':'Precisione','low_hp_healing':'Cura a salute bassa','crit_damage':'Danno critico','xp':'Esperienza','last_ally_damage':'Danno dell’ultimo alleato','defense':'Difesa','hp':'PV massimi'}}
for lang,vals in TRAIT_NAMES.items():
 translated=vals.split('|')
 assert len(translated)==len(TP),(lang,len(translated),len(TP))
 for (en,de,desc,eff),native in zip(TP,translated):
  L[lang][en]=native
for lang,labels in effect_labels.items():
 prefix={'de':'Spieleffekte','fr':'Effets de jeu','es':'Efectos de juego','it':'Effetti di gioco'}[lang]
 attrs_i={'de':'Attribut','fr':'Attribut','es':'Atributo','it':'Attributo'}[lang]
 res_i={'de':'Resistenz','fr':'Résistance','es':'Resistencia','it':'Resistenza'}[lang]
 specific={'de':{'discipline':'Disziplin','perception':'Wahrnehmung','dexterity':'Geschicklichkeit','charisma':'Charisma','intelligence':'Intelligenz','endurance':'Ausdauer','willpower':'Willenskraft','kinetic':'Kinetisch','physical':'Physisch','signal':'Signal','interference':'Interferenz','psychological':'Psychologisch'},
 'fr':{'discipline':'Discipline','perception':'Perception','dexterity':'Dextérité','charisma':'Charisme','intelligence':'Intelligence','endurance':'Endurance','willpower':'Volonté','kinetic':'Cinétique','physical':'Physique','signal':'Signal','interference':'Parasites','psychological':'Psychologique'},
 'es':{'discipline':'Disciplina','perception':'Percepción','dexterity':'Destreza','charisma':'Carisma','intelligence':'Inteligencia','endurance':'Resistencia','willpower':'Voluntad','kinetic':'Cinético','physical':'Físico','signal':'Señal','interference':'Interferencia','psychological':'Psicológico'},
 'it':{'discipline':'Disciplina','perception':'Percezione','dexterity':'Destrezza','charisma':'Carisma','intelligence':'Intelligenza','endurance':'Resistenza','willpower':'Volontà','kinetic':'Cinetico','physical':'Fisico','signal':'Segnale','interference':'Interferenza','psychological':'Psicologico'}}[lang]
 for i,(en,de,desc,eff) in enumerate(TP):
  vals=[]
  for k,v in eff.items():
   if k.startswith('attribute:'):lab=attrs_i+' '+specific[k[10:]]
   elif k.startswith('resistance:'):lab=res_i+' '+specific[k[11:]]
   else:lab=labels[k]
   vals.append(f'{lab} {v*100:+.1f}%')
  L[lang][desc]=L[lang][en]+'. '+prefix+': '+', '.join(vals)+'.'
  if lang=='de':traits[i]['description_de']=L[lang][desc]
write('content/individualization.json',dict(traits_enabled=True,potential_enabled=True,include_biography=True,traits=traits))
# Keep only useful locale entries; existing engine strings must keep their
# existing translations when an authored phrase lacks a locale translation.
for lang,rows in L.items():
 if lang!='en':
  for k in list(rows):
   if rows[k]==k:rows.pop(k)
(R/'scripts/broadcast-identity-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
LORE_TRANSLATIONS={
 'fr':[
  ['Une porte de studio oubliée est apparue entre deux scènes impossibles.','Un ami a fait signe pendant une émission dont personne ne se souvient.','Une fiche portait une écriture familière d’un épisode non enregistré.','Un invité imaginaire est revenu longtemps après sa dernière apparition.','Le même nuage peint est apparu dans deux décors fictifs différents.','Une horloge de studio s’est arrêtée quand un ancien générique a pris fin.','Un épisode possède un générique de fin, mais aucune distribution visible.','Une répétition calme s’est poursuivie après l’extinction des lumières.','Un petit accessoire original a survécu à la disparition des images autour de lui.','Un enregistrement montre une image fixe d’une chaise vide qui semble familière.','Un carton-titre perdu est apparu derrière une scène ordinaire.','Une pause inexpliquée a précédé la première scène dont le personnage se souvient.'],
  ['Protéger la distribution fictive et ses souvenirs fragiles.','Trouver un public pour de nouvelles histoires originales.','Préserver les émissions perdues sans emprisonner leurs personnages.','Découvrir l’origine d’un accessoire fictif oublié.','Achever une représentation imaginaire selon ses propres choix.','Aider ses partenaires à comprendre pourquoi leurs histoires comptent.','Apprendre à improviser en dehors de l’ancien scénario.','Trouver un lieu sûr entre les chaînes changeantes.','Créer une représentation sincère dans un autre genre.','Restaurer le signal tout en laissant place aux histoires inattendues.'],
  ['Chérit la série originale mais souhaite avancer.','Reconnaissant pour son ancien rôle, mais ne veut pas le répéter éternellement.','Considère l’émission comme un foyer fictif précieux.','Éprouve des sentiments partagés au sujet de la scène finale jamais diffusée.','Aime revenir sur le plateau sans accepter les anciennes limites.','Se demande pourquoi un invité familier a disparu du générique.','Souhaite que le programme original soit remembered avec justesse.','Trouve du réconfort dans les répétitions ordinaires plutôt que dans les scènes légendaires.'],
  ['Sait que le monde est un signal télévisuel fictif et l’accepte.','Soupçonne que les anciennes scènes étaient écrites, sans preuve.','Comprend la différence entre représentation et identité personnelle.','Considère le signal comme un foyer familier mais mystérieux.','Se souvient des dialogues écrits mais choisit désormais librement.','Trouve les questions sur le public intrigantes plutôt qu’effrayantes.'],
  ['Première conception visuelle','Apparence établie à l’écran','Conception de production mûre','Forme visuelle bien préservée','Apparence restaurée'],
  ['Invité inconnu','Favori local','Membre récurrent','Présence reconnue à l’écran','Favori culte']],
 'es':[
  ['Una puerta olvidada apareció entre dos escenas imposibles.','Un amigo saludó durante una emisión que nadie recuerda.','Una tarjeta de apuntes tenía letra familiar de un episodio no grabado.','Un invitado imaginario regresó mucho después de su aparición final.','La misma nube pintada apareció en dos decorados ficticios distintos.','Un reloj de estudio se detuvo justo cuando acabó una vieja sintonía.','Un episodio tiene créditos pero ningún reparto visible.','Un ensayo tranquilo continuó después de apagarse las luces del estudio.','Un pequeño accesorio original sobrevivió cuando desaparecieron los fotogramas de alrededor.','Una grabación muestra una imagen fija de una silla vacía que parece familiar.','Una cartela perdida apareció detrás de una escena ordinaria.','Una pausa inexplicable precedió a la primera escena recordada.'],
  ['Proteger al reparto ficticio y sus recuerdos frágiles.','Encontrar un público para nuevas historias originales.','Preservar programas perdidos sin atrapar a sus personajes.','Descubrir el origen de un accesorio ficticio olvidado.','Concluir una actuación imaginaria en sus propios términos.','Ayudar a sus compañeros a comprender por qué importan sus historias.','Aprender a improvisar fuera del guion antiguo.','Encontrar un lugar seguro entre canales cambiantes.','Crear una actuación sincera en otro género.','Restaurar la señal y dejar espacio a historias inesperadas.'],
  ['Aprecia la serie original, pero desea avanzar.','Agradece el papel anterior pero no quiere repetirlo eternamente.','Considera el programa un hogar ficticio querido.','Tiene dudas sobre la escena final jamás emitida.','Disfruta al volver al plató sin aceptar sus antiguos límites.','Se pregunta por qué un invitado familiar desapareció de los créditos.','Desea que se recuerde correctamente el programa original.','Encuentra consuelo en ensayos normales, no en escenas legendarias.'],
  ['Sabe que el mundo es una señal televisiva ficticia y lo acepta.','Sospecha que las escenas antiguas estaban escritas, pero no tiene pruebas.','Distingue entre actuación e identidad personal.','Considera la señal un hogar familiar pero misterioso.','Recuerda los diálogos escritos, pero ahora elige libremente.','Le intrigan las preguntas sobre el público en lugar de asustarle.'],
  ['Diseño visual inicial','Aspecto de pantalla establecido','Diseño de producción maduro','Forma visual bien conservada','Aspecto restaurado'],
  ['Invitado desconocido','Favorito local','Miembro recurrente','Presencia reconocible en pantalla','Favorito de culto']],
 'it':[
  ['Una porta di studio dimenticata è apparsa fra due scene impossibili.','Un amico ha salutato durante una trasmissione che nessuno ricorda.','Un cartello riportava una scrittura familiare di un episodio mai registrato.','Un ospite immaginario è tornato molto dopo la sua ultima apparizione.','La stessa nuvola dipinta è apparsa in due set immaginari diversi.','Un orologio di studio si è fermato quando è terminata una vecchia sigla.','Un episodio ha titoli di coda senza un cast visibile.','Una prova tranquilla è continuata dopo lo spegnimento delle luci.','Un piccolo oggetto di scena originale è sopravvissuto ai fotogrammi svaniti.','Una registrazione mostra un fermo immagine di una sedia vuota dall’aspetto familiare.','Una cartolina-titolo perduta è apparsa dietro una scena ordinaria.','Una pausa inspiegabile ha preceduto la prima scena ricordata.'],
  ['Proteggere il cast immaginario e i ricordi fragili.','Trovare un pubblico che apprezzi nuove storie originali.','Preservare programmi perduti senza imprigionare i loro personaggi.','Scoprire l’origine di un oggetto di scena immaginario dimenticato.','Concludere una rappresentazione immaginaria secondo le proprie scelte.','Aiutare i colleghi a capire perché le loro storie contano.','Imparare a improvvisare al di là del vecchio copione.','Trovare un posto sicuro fra canali in cambiamento.','Creare una rappresentazione sincera in un altro genere.','Ripristinare il segnale lasciando spazio a storie impreviste.'],
  ['Ama la serie originale ma desidera andare avanti.','Grato per il vecchio ruolo ma non vuole ripeterlo per sempre.','Considera il programma una cara casa immaginaria.','Prova sentimenti contrastanti per l’ultima scena mai trasmessa.','Torna volentieri sul set senza accettarne i vecchi limiti.','Si chiede perché un ospite familiare sia sparito dai titoli di coda.','Vorrebbe che il programma originale fosse ricordato con precisione.','Trova conforto nelle prove normali anziché nelle scene leggendarie.'],
  ['Sa che il mondo è un segnale televisivo immaginario e lo accetta.','Sospetta che le scene antiche fossero scritte ma non ne ha prova.','Comprende la distinzione tra interpretazione e identità personale.','Considera il segnale una casa familiare ma misteriosa.','Ricorda i dialoghi scritti ma ora sceglie liberamente.','Trova intriganti anziché spaventose le domande sul pubblico.'],
  ['Primo progetto visivo','Aspetto consolidato sullo schermo','Progetto di produzione maturo','Forma visiva ben conservata','Aspetto del fotogramma restaurato'],
  ['Ospite sconosciuto','Favorito locale','Membro ricorrente del cast','Presenza riconoscibile','Favorito di culto']]
}
for lang,rows in LORE_TRANSLATIONS.items():
 for source,target in zip((memories,motivations,relation,awareness,stages,familiarity),rows):
  assert len(source)==len(target)
  for a,b in zip(source,target):L[lang][a]=b
# Spell out numerical ages for program files; titles proper and remain original.
L['fr']['Would like the original program to be remembered accurately.']='Souhaite que l’on se souvienne exactement du programme original.'
# Add display-ready terminology for reputation tier labels.
for row in [
 ('Viewer','Zuschauer','Spectateur','Espectador','Spettatore'),
 ('Guest','Gast','Invité','Invitado','Ospite'),
 ('Regular','Stammgast','Habitué','Habitual','Ospite fisso'),
 ('Contract Star','Vertragsstar','Vedette sous contrat','Estrella contratada','Star sotto contratto'),
 ('Prime Time Favorite','Primetime-Liebling','Favori de grande écoute','Favorito de máxima audiencia','Favorito di prima serata'),
 ('Network Legend','Senderlegende','Légende du réseau','Leyenda de la cadena','Leggenda della rete'),
 ('Studio Supply Case','Studio-Vorratskoffer','Mallette de fournitures de studio','Maletín de material de estudio','Valigetta di materiali di studio'),
]:
 tr(*row)
for lang,rows in L.items():
 if lang!='en':
  for k in list(rows):
   if rows[k]==k:rows.pop(k)
(R/'scripts/broadcast-identity-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
