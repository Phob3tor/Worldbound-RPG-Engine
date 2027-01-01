#!/usr/bin/env python3
"""Original Weird Western setting. Tactical effects are fictional game rules,
not practical weapon techniques. No real-culture supernatural stereotypes."""
import copy,json,re,os,colorsys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/dead-mans-frontier';OLD=ROOT/'modules/ashes-of-humanity'
def orig(k):return json.loads((OLD/k).read_text())
def out(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(*v):return [{'value':x,'weight':1} for x in v]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}
def tr(e,g):de[e]=g;return e
def translabel(id):return id.replace('_',' ').title()
CLASSES=[
('gunslinger','Gunslinger','Revolverheld','damage','controller','dexterity agility perception','ballistic physical','focus resolve','weathered frontier jacket, wide-brim hat and abstract fictional Western equipment silhouette'),
('marshal','Marshal','Marshal','support','controller','charisma discipline perception','physical ballistic','resolve focus','tarnished original law badge and dark official frontier coat'),
('outlaw','Outlaw','Gesetzloser','damage','controller','dexterity agility willpower','ballistic slashing','focus stamina','worn asymmetric duster, scarf, individual unmarked clothing'),
('bounty_hunter','Bounty Hunter','Kopfgeldjäger','damage','controller','perception dexterity discipline','silver ballistic','focus resolve','worn leather outer coat, closed document satchel and frontier travel hat'),
('sharpshooter','Sharpshooter','Präzisionsschütze','damage','controller','perception dexterity willpower','ballistic piercing','focus resolve','quiet weathered long coat, unobstructed face and abstract fictional accessory silhouette'),
('frontier_doctor','Frontier Doctor','Grenzlandarzt','healer','support','intelligence dexterity willpower','physical holy','resolve spirit','period-inspired practical coat, closed medical satchel and clean cloth'),
('undertaker','Undertaker','Leichenbestatter','tank','support','endurance discipline willpower','spectral blunt','resolve spirit','long solemn black funeral coat and discreet original floral insignia'),
('exorcist','Exorcist','Exorzist','controller','support','willpower intelligence discipline','holy silver','spirit resolve','dark traveling coat with fictional silver art talisman, no real ritual instruction'),
('occultist','Occultist','Okkultist','controller','damage','intelligence willpower perception','curse unholy','spirit focus','layered nineteenth-century-inspired coat with original fictional sigil motif'),
('hexbinder','Hexbinder','Fluchbinder','controller','damage','intelligence willpower dexterity','curse spectral','spirit focus','shadowed antique coat with original invented decorative markings'),
('spirit_medium','Spirit Medium','Geistermedium','summoner','support','willpower charisma perception','spectral holy','spirit resolve','soft antique layered coat, pale fictional spectral echoes and lantern motif'),
('gravekeeper','Gravekeeper','Grabwächter','tank','support','vitality endurance discipline','blunt spectral','stamina resolve','worn thick frontier coat and original iron-gray protective motifs'),
('night_hunter','Night Hunter','Nachtjäger','damage','controller','perception agility dexterity','silver spectral','focus resolve','dark burgundy night-travel duster with original silver decorative trim'),
('tracker','Tracker','Fährtenleser','support','controller','perception agility endurance','physical piercing','focus stamina','dusty travel coat, map case and practical boots if anatomy permits'),
('preacher','Preacher','Prediger','support','healer','charisma willpower discipline','holy physical','resolve spirit','plain somber frontier coat with invented non-denominational decorative symbol'),
('drifter','Drifter','Wanderer','tank','damage','endurance willpower agility','physical ballistic','stamina resolve','worn travel cloak, soft natural cloth and individual weathered clothing'),
('gambler','Gambler','Glücksspieler','controller','support','charisma dexterity intelligence','curse physical','focus spirit','antique patterned waistcoat and fictional card motif, no actual wagering'),
('duelist','Duelist','Duellant','damage','tank','dexterity agility discipline','slashing physical','focus stamina','fitted nineteenth-century-inspired frontier coat with abstract decorative trim'),
('blacksmith','Blacksmith','Schmied','tank','support','strength endurance intelligence','blunt fire','stamina resolve','soot-stained work apron and layered cloth, nontechnical tools absent'),
('alchemist','Alchemist','Alchemist','controller','healer','intelligence dexterity perception','toxic fire','spirit focus','period-inspired closed pouch and fictional glass emblem, no actual mixture or procedure'),
('saboteur','Saboteur','Saboteur','controller','damage','dexterity intelligence agility','physical curse','focus stamina','quiet dusty jacket, abstract personal badge and shadowed hat'),
('railway_guard','Railway Guard','Bahnwächter','tank','support','vitality discipline endurance','blunt ballistic','resolve stamina','original railway company work coat and fictional badge'),
('prospector','Prospector','Goldsucher','support','tank','endurance perception strength','blunt physical','stamina focus','weathered frontier work clothes with closed satchel and lamp motif'),
('revenant_knight','Revenant Knight','Wiedergängerritter','tank','damage','vitality strength willpower','spectral silver','spirit resolve','antique dark frontier protective layers adapted to visibly undead anatomy'),
('soul_collector','Soul Collector','Seelensammler','summoner','controller','willpower intelligence charisma','unholy spectral','spirit focus','original spectral light motes around antique dark clothing, no human likeness if noncorporeal'),
('rift_walker','Rift Walker','Risswanderer','controller','damage','agility willpower perception','rift spectral','spirit focus','subtle surreal distortion along original frontier clothing and selected anatomy')]
CLASS=[(i,n,g,r,r2,at,*tp.split(),rs,desc,desc) for i,n,g,r,r2,at,tp,rs,desc in CLASSES];CIDS=[r[0] for r in CLASS]
DAMAGE=[('physical','Physisch','abstract impact'),('ballistic','Ballistisch','fictional projectile emblem'),('slashing','Schnitt','curved abstract arc'),('piercing','Stich','pointed abstract mark'),('blunt','Stumpf','broad impact motif'),('fire','Feuer','amber glow'),('silver','Silber','silver light'),('holy','Heilig','fictional pale ward symbol'),('unholy','Unheilig','dark violet supernatural ripple'),('spectral','Spektral','ghostlike halo'),('curse','Fluch','invented occult knot'),('rift','Riss','abstract warped contour'),('toxic','Gift','fictional green haze')]
dmg=[r[0] for r in DAMAGE]
for i,g,_ in DAMAGE:tr(i,g);tr(i.title(),g)
# Separate species and allegiance. All species are equally eligible for every
# rarity; their forms are original, non-graphic and visibly distinguishable.
SPEC=[
('humans','Humans','Menschen',.37,'natural adult human anatomy and diverse realistic facial structures, skin pigmentation and features independent of politics or morality',('physical',.035,'curse',-.055),'discipline',[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22],[
('Frontier Native','Grenzlandbewohner','ordinary diverse adult human face and anatomy, natural weathered complexion without supernatural features'),
('Town Resident','Stadtbewohner','natural adult human anatomy and individually distinct clean or weathered face'),
('Railway Traveler','Bahnreisender','ordinary human facial structure, individual natural complexion and alert expression'),
('Canyon Wanderer','Canyonwanderer','human anatomy, sun-weathered natural skin and individually varied features'),
('Farmstead Resident','Farmbewohner','ordinary human adult face and sturdy natural body, any skin pigmentation'),
('New Arrival','Neuankömmling','natural individual human face and body, no required supernatural markings')]),
('revenants','Revenants','Wiedergänger',.11,'clearly undead returned humanoid with pale desaturated skin, recessed tired eye sockets, visibly unnatural cold still facial anatomy, no graphic injury',('spectral',.12,'holy',-.12),'endurance',[0,1,2,3,6,8,9,10,11,12,13,15,16,17,18,20,21,22,23,24,25],[
('Grave Returned','Grabkehrer','pale gray-blue face, deeply shadowed sockets and cold waxy skin'),
('Dust Returned','Staubrückkehrer','ashen dusty complexion with subtle non-graphic fissured texture and dark recessed eyes'),
('Moon Returned','Mondrückkehrer','silver-pale waxy complexion, faint luminous gray eyes and visibly dead-still facial contours'),
('Rail Returned','Bahnrückkehrer','faded unnatural skin with spectral railway-like light patterns as decorative art, no wounds'),
('Cold Witness','Kalter Zeuge','frost-pale stylized still face with dark under-eye shadow and translucent pale lip color'),
('Last Echo','Letztes Echo','grayish pale human-derived face with subtle ethereal outline and unusual luminous iris')]),
('specters','Specters','Geister',.08,'visibly partially transparent incorporeal figure formed from pale translucent mist and spectral light; background perceptible through actual body; not living flesh',('physical',.16,'silver',-.18),'willpower',[7,8,9,10,11,13,14,15,16,19,23,24,25],[
('Mist Apparition','Nebelerscheinung','half-transparent blue-white spectral silhouette with mist curling through body instead of flesh'),
('Lantern Spirit','Laternengeist','translucent pale gold figure with diffuse lanternlike inner light and visibly transparent contours'),
('Rail Echo','Bahnecho','semi-transparent silver-gray ghostly outline with faded layered coat dissolving into pale smoke'),
('Moon Phantom','Mondphantom','ghost silhouette made from bluish luminous mist, pale eyes and translucent torso'),
('Silent Shade','Stiller Schatten','translucent dark violet spectral figure with bright edge light, no ordinary solid skin'),
('Glass Witness','Glaszeuge','almost glasslike translucent spectral figure with fragmented light contours, background visible through body')]),
('vampires','Vampires','Vampire',.09,'visibly nocturnal undead humanoid with unusually pale cool skin, distinct small pointed fangs and unnatural luminous eyes; no blood or wounds',('curse',.12,'silver',-.15),'charisma',[0,1,2,3,4,6,8,9,10,11,12,13,15,16,17,19,20,23,24,25],[
('Pale Courtier','Bleicher Höfling','porcelain-pale face, subtle pointed canine fangs and dark luminous iris'),
('Moon Drinker','Mondtrinker','cool pearl-gray complexion, violet eyes and clear small fangs'),
('Dust Noble','Staubadliger','pallid weathered face with elongated fang tips and shadowed eye sockets'),
('Velvet Night','Samtnacht','cool pale skin, deep red-brown eyes and distinct pointed feline-like canines'),
('Silverless Shade','Silberloser Schatten','gray alabaster complexion with amber unnatural iris and visible fangs'),
('Redglass Kin','Rotglasverwandter','pale blue-gray face, luminous garnet iris and small natural fantasy fangs')]),
('ghouls','Ghouls','Ghule',.07,'visibly transformed undead humanoid anatomy with unusual heavy brow, narrow or elongated jaw, dull green-gray or bone-pale skin and pronounced natural clawlike fingertips; no graphic injury',('toxic',.15,'holy',-.13),'vitality',[2,6,8,9,11,13,15,18,19,20,22,23,24,25],[
('Crooked Ghoul','Gebogener Ghul','asymmetric heavy brow, narrow elongated jaw and green-gray textured skin'),
('Ash Ghoul','Ascheghul','broad mutated undead face with dry ash-gray texture and dark angular eyes'),
('Burrow Shade','Bauschatten','stooped nonhuman-like silhouette, elongated forearms and dull pale skin'),
('Hollow Maw','Hohlrachen','stylized altered narrow jaw, sunken luminous eyes, no visible injury'),
('Grave Crawler','Grabkriecher','long angular limbs and bony brow ridge under dull gray skin'),
('Dust Maw','Staubrachen','broad unusual jaw and mottled ochre-gray undead complexion')]),
('hollowborn','Hollowborn','Hohlgeborene',.06,'unnatural original humanoid with blank luminous or black featureless eyes, elongated proportions and subtly uncanny smooth facial structure',('curse',.12,'holy',-.10),'willpower',[6,7,8,9,10,11,13,14,15,16,19,23,24,25],[
('Empty Gaze','Leerer Blick','featureless black eyes and unnaturally smooth pale facial geometry'),
('Porcelain Hollow','Porzellanhohlform','porcelain-like smooth complexion with thin dark ornamental seams and blank eyes'),
('Tall Hollow','Hoher Hohlgeborener','unusually elongated head and neck, pale featureless eye surfaces'),
('Dusk Hollow','Dämmerhohlform','dusky gray-violet smooth skin and bright empty eyes'),
('Whisper Form','Flüsterform','subtly stretched face, almost absent natural eye detail and thin pale silhouette'),
('Still Mask','Stille Maske','masklike natural fantasy anatomy with smooth brow, blank luminous eyes and very angular jaw')]),
('cursed_ones','Cursed Ones','Verfluchte',.07,'human-derived natural anatomical base visibly marked by original fictional curse patterns; visible unusual skin markings or luminous fissures, never tied to ethnicity or religion',('curse',.14,'silver',-.09),'willpower',[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,25],[
('Marked Wanderer','Gezeichneter Wanderer','original irregular pale geometric curse markings along neck and cheeks, natural human face'),
('Clockbound','Uhrgebundener','invented concentric dark markings across temples and faint luminous eye rings'),
('Black Sundown Marked','Sonnenuntergangsgezeichneter','visible ink-dark branching fictional pattern over natural skin, no real iconography'),
('Moon Scarred','Mondgezeichneter','pale glowing crescent-shaped decorative curse traces across forehead and shoulders, no injury'),
('Mirror Bound','Spiegelgebundener','subtle mirrored light patterns on cheeks and unusual reflective iris'),
('Cinder Marked','Glutgezeichneter','warm glowing fictional angular patterns on natural skin, no flame injury')]),
('nightkin','Nightkin','Nachtverwandte',.06,'dark nocturnal humanoid with visible unusual smoky blue or violet skin tones, oversized luminous or reflective eyes and pointed ear contours; actual skin tone not a moral signal',('unholy',.11,'silver',-.12),'agility',[0,2,3,4,6,8,9,10,11,12,13,15,16,17,19,20,23,24,25],[
('Dusk Kin','Dämmerverwandter','smoky slate-blue skin, elongated ears and reflective silver iris'),
('Moon Kin','Mondverwandter','deep blue-violet skin, large pale luminous eyes and narrow ears'),
('Gloam Kin','Zwielichtverwandter','muted gray purple complexion, bright eye rings and subtle cheek contours'),
('Night Lantern','Nachtlaterne','dark charcoal fantasy skin with faint pale luminous geometric dots, wide eyes'),
('Shadow Kin','Schattenverwandter','inky gray skin, bright reflective eyes and softly pointed ears'),
('Garnet Kin','Granatverwandter','deep violet fantasy complexion with garnet iris and angular brow')]),
('skinshifters','Skinshifters','Gestaltwandler',.04,'original fictional shape-changing beings, selected morphology visibly transformed with nonhuman contour, fur/scales or unusual structure; unrelated to any real-world culture or folklore',('physical',.09,'silver',-.15),'agility',[2,3,6,8,9,10,11,12,13,15,16,17,19,20,22,23,24,25],[
('Wolfish Form','Wolfsartige Form','clearly visible broad wolf-like muzzle, pointed ears and layered dark fur, upright fictional creature anatomy'),
('Avian Form','Vogelartige Form','distinct curved beak and feathered crown, nonhuman eye shape and wing-like shoulder plumage'),
('Resin Form','Harzform','smooth translucent amber resin-like humanoid silhouette with angular unnaturally shaped features'),
('Moth Form','Mottenartige Form','distinct large faceted eyes, soft mothlike neck plumage and broad antenna-like extensions'),
('Scaled Form','Schuppenform','elongated reptilian muzzle, obvious patterned scales, slit eyes and broad nonhuman brow'),
('Branch Form','Astform','visible bark-like structured facial panels and organic branch-shaped head contour, no normal flesh face')]),
('ashwalkers','Ashwalkers','Aschewanderer',.055,'clearly supernatural ashen skin with non-graphic glowing ember-like decorative fissures and soot-like textured surface, no burns or wounds',('fire',.15,'silver',-.10),'endurance',[0,2,6,7,8,9,11,12,13,15,17,18,19,20,21,22,23,24,25],[
('Ember Ash','Glutasche','dark soot-like skin with visible fine warm ember-lined decorative cracks'),
('Silver Ash','Silberasche','pale ash-gray skin with cool white luminous lines around facial contours'),
('Copper Cinder','Kupferglut','gray-copper textured body with orange glowing geometric seams'),
('Black Cinder','Schwarzglut','charcoal texture and subtle fiery orange glints in eye sockets'),
('Pumice Ash','Bimsasche','rough porous-looking pale stone-ash skin and soft amber light in abstract seams'),
('Last Coal','Letzte Kohle','dark gray coal-like textured surface with tiny internal golden glow')]),
('bonebound','Bonebound','Knochengebundene',.045,'visibly skeletal or partially skeletal fantasy figure with exposed stylized ivory bone-like shapes and clearly defined skull geometry, no flesh wounds, no gore',('toxic',.17,'blunt',-.15),'vitality',[6,7,8,9,10,11,13,14,15,17,18,19,21,22,23,24,25],[
('Ivory Frame','Elfenbeinrahmen','clearly skeletal stylized ivory skull and visible bone-like shoulder structures without gore'),
('Blackbone Frame','Schwarzknochenrahmen','dark charcoal bone-like skull plates and clearly skeletal silhouette'),
('Cinderbone Frame','Glutknochenrahmen','pale skeletal structure with warm golden decorative light in bound seams'),
('Pale Frame','Bleichrahmen','smooth pale skeleton-like face and pronounced stylized bony neck structure'),
('Mosaic Bone','Mosaikknochen','layered mismatched ivory and gray bone-like plates, abstract skull'),
('Moonbone','Mondknochen','luminous blue-white stylized skeletal face and visible transparent light around bone-like structures')]),
('riftborn','Riftborn','Rissgeborene',.04,'alien-like supernatural humanoid with visibly foreign original anatomy, unusual faceted eyes, asymmetric contours and subtle refractive distortions; no standard human disguise',('rift',.15,'holy',-.10),'perception',[6,7,8,9,10,11,12,13,15,16,19,20,23,24,25],[
('Prism Rift','Prismenriss','faceted iridescent facial surfaces, asymmetric head contours and refracted light'),
('Mirror Rift','Spiegelriss','shimmering silver nonhuman face with mirrored angular eyes and distorted outline'),
('Deep Rift','Tiefenriss','dark violet nonhuman smooth face, glowing narrow eye geometry and subtle spatial ripples'),
('Glass Rift','Glasriss','translucent blue-gray geometric anatomy with visible faceted structure'),
('Folded Rift','Gefalteter Riss','unusual asymmetrically folded facial geometry and distorted light at shoulders'),
('Liminal Rift','Schwellenriss','foreign elongated head silhouette with multiple abstract luminous ridges and offset eye-like sensory shapes')])]
SIDS=[r[0] for r in SPEC]
# Each affiliation accommodates living and supernatural people as plausible.
GOV=[
('iron_deputies','The Iron Deputies','Die Eisen-Deputies','Federated marshals and settlement guardians maintain a fragile frontier charter, negotiating the place of returned residents.','Verbündete Marshals und Siedlungswachen bewahren eine fragile Grenzlandcharta und verhandeln den Platz Zurückgekehrter.','#b4a57e','tarnished six-point star inside iron ring','defense',[0,1,3,4,5,6,7,10,11,12,13,14,15,17,18,21,22,23],['humans','revenants','vampires','hollowborn','cursed_ones','nightkin','ashwalkers','bonebound']),
('dustborn','The Dustborn','Die Staubgeborenen','Independent travelers and outlaw cooperatives barter routes and resources while disputing inherited authority.','Unabhängige Reisende und Gesetzlosenkooperativen handeln Wege und Vorräte aus und streiten über Autorität.','#b18060','dust-colored crescent over broken road','evasion',[0,2,3,4,6,8,9,10,11,12,13,15,16,17,18,19,20,22,23,24,25],SIDS),
('blackrail_company','Blackrail Company','Blackrail-Gesellschaft','A railway enterprise rebuilding abandoned junctions, divided between cautious workers and directors withholding sundown records.','Bahngesellschaft baut Knotenpunkte wieder auf; vorsichtige Arbeiter und geheimniskrämerische Direktoren sind entzweit.','#8e8f91','black rail wheel and brass ring','accuracy',[0,1,2,3,4,5,6,8,10,11,13,15,16,17,18,19,20,21,22,23,25],['humans','revenants','specters','vampires','hollowborn','cursed_ones','nightkin','ashwalkers','bonebound','riftborn']),
('silver_covenant','The Silver Covenant','Der Silberbund','Professional investigators and hunters document anomalies; their charter forbids judging a being solely by its ancestry.','Professionelle Ermittler dokumentieren Anomalien; ihre Charta verbietet Urteile allein nach Abstammung.','#b7c8ca','silver lantern within angular crossroad motif','status_accuracy',[0,1,3,4,5,6,7,8,9,10,11,12,13,14,15,17,19,21,23,25],SIDS),
('hollow_church','The Hollow Church','Die Hohle Kirche','A fictional independent congregational network shelters displaced travelers and researches ghostly events; teachings are original, not a real-world religion.','Fiktionales unabhängiges Gemeindenetz schützt Vertriebene und erforscht Geisterereignisse; keine reale Religion.','#c5b88a','pale open arch with small lantern','healing',[1,5,6,7,8,9,10,11,12,13,14,15,19,21,23,25],['humans','revenants','specters','hollowborn','cursed_ones','ashwalkers','bonebound','riftborn']),
('crimson_circle','The Crimson Circle','Der Karmesinkreis','Independent scholars of impossible weather and strange relics pursue competing interpretations of the Black Sundown.','Unabhängige Gelehrte unmöglichen Wetters und seltsamer Relikte verfolgen konkurrierende Deutungen des Sonnenuntergangs.','#b56c6a','red concentric invented geometric lines','status_accuracy',[2,3,5,6,7,8,9,10,11,12,13,14,15,16,19,20,22,23,24,25],SIDS),
('undertakers_union',"Undertaker's Union",'Bestatterbund','A local association of record keepers, undertakers and returned citizens safeguards peaceful memorial places.','Vereinigung von Archivaren, Bestattern und Zurückgekehrten schützt friedliche Gedenkorte.','#9f9b9d','closed book and ivory arch motif','resistance',[1,5,6,7,8,9,10,11,13,14,15,18,19,21,22,23,24,25],SIDS),
('wandering_lanterns','The Wandering Lanterns','Die Wanderlaternen','Traveling physicians, archivists and volunteers share safe lodging and keep the roads open to diverse travelers.','Reisende Ärzte, Archivare und Freiwillige teilen sichere Unterkünfte und halten Wege für alle offen.','#d6ad76','warm lantern inside open road loop','healing',[1,3,5,6,7,8,9,10,11,13,14,15,16,18,19,21,22,23,25],SIDS),
('ashen_prospectors','Ashen Prospectors','Die Asche-Goldsucher','Cooperatives in reclaimed mining towns preserve historical records and carefully bargain over resources and old relics.','Kooperativen wiedergewonnener Minenstädte erhalten Archive und verhandeln über Ressourcen und alte Relikte.','#b79067','ochre hill and abstract silver glint','initiative',[0,2,3,4,5,6,8,10,11,13,15,16,17,18,19,20,21,22,23,25],['humans','revenants','vampires','ghouls','hollowborn','cursed_ones','nightkin','skinshifters','ashwalkers','bonebound','riftborn']),
('pale_court','The Pale Court','Der Bleiche Hof','Night-dwelling communities and mortal guests negotiate mutual hospitality, independence and old obligations.','Nachtgemeinschaften und sterbliche Gäste verhandeln Gastfreundschaft, Unabhängigkeit und alte Verpflichtungen.','#a89ab7','pale crescent framed by open ornate arch','crit',[0,2,3,4,6,8,9,10,11,12,13,15,16,17,19,20,23,24,25],SIDS),
('forgotten','The Forgotten','Die Vergessenen','Returned and living displaced people gather as a loose alliance to preserve names and recover abandoned homes.','Zurückgekehrte und lebende Vertriebene bewahren Namen und gewinnen verlassene Heimstätten zurück.','#9aa9bd','misty open circle with small star','status_resistance',[2,5,6,7,8,9,10,11,13,14,15,16,19,22,23,24,25],SIDS),
('unbound','The Unbound','Die Ungebundenen','A loose compact of independent travelers who refuse permanent allegiance but share safe passage and information.','Loser Bund unabhängiger Reisender, die dauerhafte Loyalität ablehnen, aber Passage und Informationen teilen.','#afa9a1','open broken ring and distant star','attack',list(range(26)),SIDS)]
# Curated setting-appropriate local names. No LLM name invention and no
# inherent relationship between ethnicity, species or allegiance.
FIRST_F='Abigail Ada Adeline Agnes Alice Alma Amelia Annabel Arabella Beatrice Bess Blanche Caroline Cecilia Clara Clementine Cora Cordelia Dahlia Delia Dorothy Edith Eleanor Eliza Ellen Eloise Emily Emma Esther Etta Evelyn Florence Frances Freya Genevieve Grace Harriet Hattie Hazel Helena Ida Irene Isabel Josephine Judith Julia Lavinia Lillian Louisa Lucy Lydia Mabel Madeline Margaret Martha Matilda Maude Mercy Miriam Naomi Nell Nora Olive Opal Pearl Penelope Phoebe Rebecca Rose Ruth Sadie Sarah Selma Sophia Stella Susannah Tabitha Teresa Vera Violet Winifred'.split()
FIRST_M='Abel Abraham Adrian Alden Alfred Amos Augustus Arthur Asa Barnaby Benjamin Caleb Calvin Cecil Charles Clarence Cyrus Daniel Darius Edmund Edwin Elias Elijah Ellis Emmett Ernest Ezra Felix Finley Francis Frederick Gabriel Gideon Graham Harvey Henry Horace Hugh Isaac Isaiah Jasper Jesse Jonah Jonas Joseph Julian Laurence Levi Lionel Louis Malcolm Marcus Martin Mathias Miles Nathan Nathaniel Noah Oliver Oscar Otis Owen Percy Phineas Quentin Reuben Robert Roland Samuel Seth Silas Simeon Simon Solomon Theodore Tobias Victor Vincent Walter Wesley William'.split()
FIRST_N='Ash Avery Arden Blair Brook Casey Cedar Charlie Dale Eden Ellis Emerson Fern Finch Flynn Gale Gray Harper Hollis Indigo Ira Jamie Jules Kai Lane Lee Linden Lynn Morgan Nova Oak Quinn Reed Remy Ren River Robin Rowan Sage Sky Sol Storm Taylor Vale Wren'.split()
LAST='Ainsley Alder Ashford Ashwell Atwood Avery Baldwin Barlow Barton Baxter Bell Bennett Birch Bishop Blackwood Blake Bowers Bradford Bradley Bray Brewster Brooks Browne Burke Caldwell Carson Carter Chandler Clayton Clarke Claybourne Cole Collins Cooper Cormack Crane Crawford Crowe Dale Dalton Davenport Dawson Decker Delaney Dobbs Dorsey Drake Dunbar Easton Edgecomb Elwood Farley Finch Fletcher Ford Foster Fox Freeman Frost Gallaway Garrison Givens Golding Graves Gray Greenfield Greer Hadley Hale Hall Harlow Hart Hawthorne Hayes Heath Henson Hester Holloway Holt Howard Ingram Iverson Jarrett Jennings Jones Keane Kellogg Kincaid Knox Langford Lawson Lee Leonard Linton Locke Lowry Maddox Marlowe Marshall Mason McCall Mercer Merritt Mills Monroe Moore Morrow Nash Northwood Norton Oakley Oakes Palmer Parsons Payne Pendleton Pierce Pike Porter Price Quinn Raines Ramsey Reed Reid Rivers Robbins Rowan Russell Sawyer Scott Shaw Sheldon Shepherd Sinclair Sloan Smith Spencer Stone Sutton Talbot Tate Thorne Todd Turner Vail Vance Vaughn Voss Walker Ward Warren Watts Webb West Whitaker Whitlock Wilder Wilkes Williams Winslow Wren Wright York'.split()
ALIASES=[a+' '+b for a in ('Ashen','Pale','Dust','Midnight','Iron','Silver','Hollow','Last','Quiet','Gentle','Mourning','Cinder','Distant','Amber','Moonlit','Wandering','Silent','Ghostlight','Raven','Crimson','Cold','Frost','Lantern','Blackrail','Sable','Ivory','Twilight','Vesper','Shadow','Dusk','Copper','Old','Lonesome','Grey','Garnet') for b in ('Rose','Witness','Wanderer','Keeper','Echo','Comet','Lantern','Rook','Reed','Bell','Cairn','Stranger','Horizon','Glimmer','Coin','Sundown','Willow','Fox','Drifter','Scribe','Lark','Promise','Moth','Song','Dawn','Sage','Morrow','Watch','Mender','Vale') if a!=b]+['The Last Witness','No Tomorrow','The Pale Marshal','The Lantern Keeper','The Quiet Traveler','The Evening Bell','The Broken Compass','The Unforgotten']
pools={gid:{'first':list(dict.fromkeys(FIRST_F+FIRST_M+FIRST_N)),'first_female':FIRST_F,'first_male':FIRST_M,'first_nonbinary':FIRST_N,'last':LAST,'alias':ALIASES,'naming_convention':'Fictional late-frontier-inspired civil name and independent optional epithet.'} for gid,*_ in SPEC}
out('names/names.json',{'pool_policy':'strict','alias_policy':'deterministic','alias_probability':.9,**pools['humans'],'pools':pools})
profiles={};factions={};rules=[];sets={};rep={};members=[];synergies=[]
omit=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear']
colors=['#b8a891','#b1bec8','#84bac9','#b794a4','#9a9d87','#a9a0b2','#c6a68c','#978fae','#ad9879','#c09970','#d1c7b1','#9aaecb']
stats=['accuracy','resistance','evasion','crit','attack','status_resistance','status_accuracy','initiative','evasion','defense','resistance','status_accuracy']
for idx,(id,n,g,w,anatomy,(strong,rv,weak,wv),attr,cl_indexes,variants) in enumerate(SPEC):
 cs=[CIDS[j] for j in cl_indexes]
 nonhuman=id in ('specters','ghouls','skinshifters','bonebound','riftborn')
 p=dict(name=tr(n,g),species=id,name_pool=id,description=anatomy,portrait_hint=anatomy,actual_age_max=180 if id not in ('humans','cursed_ones') else 100,allowed_classes=cs,resistances={strong:rv,weak:wv},status_resistances={},appearance={},subtypes=[],attribute_bonus={} if id=='humans' else {attr:1},growth_bonus={} if id=='humans' else {attr:.018},portrait_pool_subtypes=True,portrait_pool_legacy=False,portrait_pool_forms=False)
 if id=='specters':p.update(nonbiological=True,portrait_pool_genderless=False,status_resistances={'bleeding':.2,'haunted':.08,'silvered':-.12})
 if id=='bonebound':p['status_resistances']={'bleeding':.22,'poisoned':.15}
 if id=='ashwalkers':p['status_resistances']={'burning':.14}
 p['visual']={'anatomy':anatomy,'composition':'centered pulled-back upper torso portrait with complete visibly supernatural body silhouette and face' if nonhuman else 'centered adult head-and-upper-torso portrait with complete face', 'nonhumanoid':nonhuman,'genderless':False,'omit_traits':omit if nonhuman else [],
 'clothing':'individual late nineteenth-century-inspired frontier clothing adapted to actual anatomy, decor motifs fictional and separate from ancestry',
 'environment':'original Hollow Territories frontier settlement, railway, mine approach or open landscape','lighting':'readable muted cinematic Gothic Western light, no gore'}
 for j,(sn,sg,vis) in enumerate(variants):
  sid=id+'_'+slug(sn);f1=vis;f2=vis+'; openly manifest luminous or textured original form' if id!='humans' else vis+'; weathered late-frontier travel presentation'
  tr(sn,sg);tr(vis,sg+': charakteristische sichtbare Anatomie.');tr(f2,sg+': ausgeprägte sichtbare Erscheinung.')
  p['subtypes'].append(dict(id=sid,name=sn,taxon_id=id,taxon_name=n,variant_kind='form',scientific_name='',weight=2,forms=rows(f1,f2),traits=vis,portrait_hint=vis,
    visual={'anatomy':vis},form_visuals={f1:{'anatomy':vis},f2:{'anatomy':vis,'details':'visible stronger artistic lighting and distinctive morphology, no gore'}},appearance={},resistances={} if id=='humans' else {strong:[0,.015,-.015][j%3]},attribute_bonus={} if id=='humans' else {['perception','endurance','agility'][j%3]:1},growth_bonus={}))
 profiles[id]=p
 factions[id]=dict(id=id,name=n,description=anatomy,theme=n+' biological or supernatural lineage',color=colors[idx],bonus_stat=stats[idx],bonus_two=.02,bonus_three=.03,bonus_four=.04,bonus_five=.05,set_id='faction_'+id,set_name=tr(n+' Lineage',g+'-Abstammung'),name_pool=id,icon_prompt='Original centered gothic Western lineage emblem of '+n+', '+anatomy+' neutral gray, no text, no wounds')
 sets['faction_'+id]=dict(name=factions[id]['set_name'],theme=n+' lineage equipment',bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},boss_only=True,faction_only=True,faction_id=id)
 rules.append({'target':'class','when':{'faction':[id]},'allow':cs,'weights':{c:1 for c in cs}})
for k,(id,n,g,desc,descde,color,symbol,stat,cl,sp) in enumerate(GOV):
 tr(n,g);strong,weak=[('physical','curse'),('ballistic','holy'),('blunt','rift'),('silver','unholy'),('holy','curse'),('curse','holy'),('spectral','fire'),('toxic','ballistic'),('blunt','spectral'),('unholy','silver'),('spectral','holy'),('rift','silver')][k]
 desc+=' Abstract game training and allegiance: +4% '+strong+' resistance, -4% '+weak+' resistance.'
 descde+=' Abstrakte Spielausbildung: +4 % '+de[strong]+'-Resistenz, -4 % '+de[weak]+'-Resistenz.'
 tr(desc,descde);cs=[CIDS[j] for j in cl]
 members.append(dict(id=id,name=n,description=desc,color=color,weight=1,classes=cs,species=sp,resistances={strong:.04,weak:-.04},appearance={'cultural_symbol':rows(symbol,'small '+symbol,'individual original badge')},icon_prompt='One original centered tarnished gothic Western badge: '+symbol+', medium neutral gray, no text.'))
 rep[id]=dict(id=id,name=n,description=desc,theme=symbol,color=color,bonus_stat=stat,bonus_two=.022,bonus_three=.022,bonus_four=.022,bonus_five=.022,set_id='power_'+id,set_name=tr(n+' Issue',g+'-Ausrüstung'),relations={GOV[(k+3)%12][0]:tr('Maintains a negotiated cooperative relationship.','Pflegt eine ausgehandelte Kooperation.'),GOV[(k+7)%12][0]:tr('Disagrees over the region’s future and resources.','Streitet über Zukunft und Ressourcen der Region.')},icon_prompt='Original centered frontier allegiance badge: '+symbol+', medium gray')
 synergies.append(dict(id='dm_affiliation_'+id,name=tr(n+' Accord',g+'-Abkommen'),description=tr('Two members of this allegiance coordinate their team.','Zwei Mitglieder derselben Fraktion koordinieren ihr Team.'),groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'affiliation':{'members':{id:2}}},effects=[{'type':'stat','stat':stat,'power':.022}]))
grouping=[dict(id='affiliation',name=tr('Affiliation','Fraktion'),members=members)]
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s[0]:s[3]*100 for s in SPEC},label='Species',label_plural='Species',group_label='Species',reputation_dimension='affiliation',reputation_factions=rep,tiers=[[0,'Stranger'],[15,'Contact'],[50,'Acquaintance'],[120,'Trusted'],[250,'Recognized'],[450,'Legend']],shop_supplies={'id':'supplies','name':'Frontier Supply Cache','tier':1,'cost':4,'kind':'materials','materials':{'frontier_scrap':5,'provisions':4,'silver_shards':2,'ward_tokens':1}})
classes=[]
for id,n,g,role,other,attrs,typ,typ2,res,vis,_ in CLASS:
 tr(n,g);title=tr(n+' Mastery',g+'-Meisterschaft')
 classes.append(dict(id=id,name=n,role=role,secondary_role=other,role_label={'tank':'Tank','controller':'Control','support':'Support','damage':'Damage','healer':'Healer','summoner':'Summoner'}[role],description=tr(n+' is an abstract fictional frontier RPG specialization. '+vis+'.',g+' ist eine abstrakte fiktionale Grenzland-RPG-Spezialisierung.'),preferred=attrs.split(),tags=[typ,typ2,role,'frontier'],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ('support','summoner') else 'damage','defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'],icon='target',portrait_hint=vis,icon_prompt='A single centered original gothic Western profession badge for '+n+', neutral gray. No technical diagrams or injury.',gear_recommendation='Fictional compatible frontier equipment, no practical weapon advice',resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))
if not os.environ.get('FRONTIER_KEEP_VISUALS'):out('content/species.json',profiles)
out('content/factions.json',fd);out('content/classes.json',classes);out('content/compatibility.json',{'version':1,'rules':rules});out('content/groupings.json',grouping);out('content/damage_types.json',dmg);out('content/mastery.json',{c['id']:c['mastery'] for c in classes})
print('Frontier:',len(profiles),'species,',sum(len(p['subtypes']) for p in profiles.values()),'variants',len(classes),'classes',len(members),'allegiances')
# The existing specimen compendium records original species and manifestation
# variants; the separate generic lore collection is owned by frontier systems.
ach=[]
for i,(metric,target,n,g,label,dg) in enumerate([
('compendium_taxa',1,'First Unnatural Record','Erster unnatürlicher Eintrag','Species known','Bekannte Spezies'),
('compendium_taxa',3,'Hollow Observer','Hohlgebietsbeobachter','Species known','Bekannte Spezies'),
('compendium_taxa',6,'Night Archivist','Nachtarchivar','Species known','Bekannte Spezies'),
('compendium_taxa',9,'Sundown Chronicler','Sonnenuntergangschronist','Species known','Bekannte Spezies'),
('compendium_taxa',12,'All Lineages','Alle Abstammungen','Species known','Bekannte Spezies'),
('compendium_variants',5,'First Manifestations','Erste Erscheinungen','Forms known','Bekannte Formen'),
('compendium_variants',12,'Unnatural Collector','Sammler des Unnatürlichen','Forms known','Bekannte Formen'),
('compendium_variants',24,'Keeper of Echoes','Hüter der Echos','Forms known','Bekannte Formen'),
('compendium_variants',40,'Lantern Archive','Laternenarchiv','Forms known','Bekannte Formen'),
('compendium_variants',60,'Book of Secrets','Buch der Geheimnisse','Forms known','Bekannte Formen'),
('compendium_variants',72,'Complete Manifestations','Vollständige Erscheinungen','Forms known','Bekannte Formen'),
('compendium_groups',4,'Four Lineages','Vier Abstammungen','Lineages known','Bekannte Abstammungen'),
('compendium_groups',8,'Eight Lineages','Acht Abstammungen','Lineages known','Bekannte Abstammungen'),
('compendium_groups',12,'Frontier Bestiary','Grenzlandkompendium','Lineages known','Bekannte Abstammungen')]):
 ach.append(dict(id='compendium_dm_'+str(i),name=tr(n,g),metric=metric,target=target,label=tr(label,dg),category='Book of the Unnatural',reward={'training':20+10*i,'promotion':10+5*i,'tokens':{'standard':1+(i//6)},'materials':{},'gear_specs':[],'farm_marks':2}))
out('content/compendium.json',dict(enabled=True,name=tr('Book of the Unnatural','Buch des Unnatürlichen'),description=tr('Record original Hollow Territories lineages and their discovered forms.','Erfasse die ursprünglichen Abstammungen und entdeckten Erscheinungen der Hollow Territories.'),achievements=ach))
# All effects are fictional game parameters, including supernatural status
# and dread values. No real-world weapons, procedures or mental-health model.
STATUS=[
('dread_struck','Dread Struck','Vom Schrecken getroffen','negative','curse',{'accuracy':-.09},0,0,1,{}),
('resolve_shaken','Resolve Shaken','Entschlossenheit erschüttert','negative','spectral',{'status_resistance':-.10},0,0,1,{}),
('night_mark','Night Mark','Nachtmarke','negative','unholy',{'damage_taken':.09},0,0,1,{}),
('haunted','Haunted','Heimgesucht','negative','spectral',{'initiative':-.10},.012,0,1,{}),
('cursed','Cursed','Verflucht','negative','curse',{'attack':-.08,'status_resistance':-.10},.012,0,1,{}),
('silvered','Silver Mark','Silbermarke','negative','silver',{'defense':-.09},0,0,1,{'resistance_mods':{'silver':-.10}}),
('borrowed_time','Borrowed Time','Geliehene Zeit','positive','rift',{'status_resistance':.14,'evasion':.05},0,0,1,{}),
('pale_reflection','Pale Reflection','Bleiches Spiegelbild','positive','spectral',{'status_resistance':.08},0,0,1,{'reflect':.07}),
('burning','Burning','Brennend','negative','fire',{},.025,0,1,{}),
('bleeding','Fatigue Mark','Belastungsmarke','negative','slashing',{},.018,0,1,{}),
('poisoned','Toxin Exposure','Toxinbelastung','negative','toxic',{},.022,0,2,{}),
('feared','Fear','Angst','negative','curse',{'attack':-.12,'accuracy':-.08},0,0,1,{}),
('silenced','Interrupted','Unterbrochen','negative','spectral',{},0,0,1,{'silence':True}),
('disarmed','Unsettled','Verunsichert','negative','physical',{'attack':-.08},0,0,1,{'disarm':True}),
('shaken','Shaken','Erschüttert','negative','physical',{'initiative':-.11,'accuracy':-.07},0,0,1,{}),
('corroded','Weathered Guard','Verwitterte Abwehr','negative','physical',{'defense':-.12},0,0,1,{}),
('exhausted','Exhaustion','Erschöpfung','negative','physical',{'initiative':-.14,'attack':-.08},0,0,1,{}),
('exposed','Exposed','Ungeschützt','negative','physical',{'defense':-.14},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','spectral',{'initiative':-.16},0,0,1,{}),
('rooted','Hesitating','Zögernd','negative','curse',{'initiative':-.13,'evasion':-.10},0,0,1,{}),
('stunned','Disoriented Pause','Orientierungspause','negative','blunt',{},0,0,1,{'stun':True}),
('marked','Target Marked','Zielmarke','negative','physical',{'damage_taken':.10},0,0,1,{}),
('blinded','Dust Blindness','Staubblindheit','negative','physical',{'accuracy':-.15},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','physical',{'attack':-.12},0,0,1,{}),
('rift_mark','Rift Mark','Rissmarke','negative','rift',{'evasion':-.07},.012,0,1,{}),
('restoring','Restoring','Erholend','positive','holy',{},0,.027,1,{}),
('regenerating','Regenerating','Regenerierend','positive','holy',{},0,.025,1,{}),
('warded','Warded','Abgeschirmt','positive','holy',{'status_resistance':.12},0,0,1,{}),
('fortified','Fortified','Verstärkt','positive','physical',{'defense':.17},0,0,1,{}),
('focused','Focused','Fokussiert','positive','physical',{'accuracy':.12,'crit':.05},0,0,1,{}),
('guarded','Guarded','Gedeckt','positive','physical',{'defense':.16},0,0,1,{}),
('haste','Quickened','Beschleunigt','positive','rift',{'initiative':.16},0,0,1,{}),
('cloaked','Concealed','Verborgen','positive','spectral',{'evasion':.14},0,0,1,{}),
('blessed','Blessed','Gesegnet','positive','holy',{'status_resistance':.10,'defense':.07},0,0,1,{}),
('shielded','Sheltered','Geschützt','positive','physical',{'damage_taken':-.10},0,0,1,{}),
('inspired','Inspired','Inspiriert','positive','holy',{'attack':.08,'accuracy':.06},0,0,1,{}),
('empowered','Empowered','Gestärkt','positive','physical',{'attack':.12},0,0,1,{}),
('enraged','Defiant','Trotzig','positive','physical',{'attack':.14,'defense':-.08},0,0,1,{}),
('charged','Spirit Charged','Geistgeladen','positive','spectral',{'attack':.10,'accuracy':.06},0,0,1,{'resource_condition':{'resource':'spirit','min':2}}),
('shadowed','Shadowed','Beschattet','positive','rift',{'initiative':.09,'evasion':.07},0,0,1,{}),
('counterattack','Reactive Guard','Reaktive Abwehr','positive','physical',{},0,0,1,{'counter':True}),
('last_stand','Last Stand','Letzte Stellung','positive','physical',{'defense':.12,'attack':.08},0,0,1,{}),
('rallying_cry','Rallying Call','Sammelruf','positive','holy',{'initiative':.08,'status_resistance':.06},0,0,1,{}),
('lucky_momentum','Fortune Momentum','Glücksschwung','positive','curse',{'crit':.06,'evasion':.05},0,0,1,{}),
('temporary_immunity','Brief Ward','Kurzer Schutz','positive','holy',{},0,0,1,{'immunity':True}),
('field_seal','Lantern Ward','Laternenschutz','positive','holy',{'status_resistance':.10},0,0,1,{'resistance_mods':{'curse':.08,'spectral':.08}}),
('moonlit','Moonlit','Mondbeleuchtet','positive','spectral',{'evasion':.08,'status_accuracy':.07},0,0,1,{}),
('hope','Hope','Hoffnung','positive','holy',{'status_resistance':.09},0,.012,1,{}),
('resolve_guard','Resolve Guard','Entschlossenheitsschutz','positive','holy',{'damage_taken':-.10},0,0,1,{'resource_upkeep':{'resource':'resolve','amount':1,'timing':'turn'}}),
('dread_echo','Dread Echo','Schreckensecho','negative','curse',{'accuracy':-.08,'status_accuracy':-.08},0,0,1,{})]
STATUS_BY_TYPE=dict(zip(dmg,['weakened','marked','bleeding','exposed','shaken','burning','silvered','resolve_shaken','night_mark','haunted','cursed','rift_mark','poisoned']))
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
        icon_prompt=name+', one clear high-contrast color-coded gothic Western abstract game status emblem, exactly centered on neutral medium gray, no text',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('resolve','Resolve','Entschlossenheit','#d6bd82',10,7,1,0,'Finite fictional composure counter mitigating Dread.','Begrenzte fiktionale Entschlossenheit dämpft Schrecken.'),
('dread','Dread','Schrecken','#ab83b5',10,0,0,0,'Bounded negative fictional combat counter, not a medical model.','Begrenzter negativer fiktionaler Kampfwert, kein medizinisches Modell.'),
('stamina','Stamina','Ausdauer','#c5c58b',10,7,2,0,'Finite abstract effort counter.','Begrenzte abstrakte Anstrengungsreserve.'),
('focus','Focus','Fokus','#b4cbd0',10,7,2,0,'Finite abstract attention counter.','Begrenzte abstrakte Aufmerksamkeitsreserve.'),
('spirit','Spirit','Geistkraft','#b5a2d4',10,7,2,0,'Finite fictional supernatural RPG reserve.','Begrenzte fiktionale übernatürliche RPG-Reserve.')]
resource_defs=[];rs_name={};rs_de={}
for id,n,g,col,m,s,r,a,desc,dg in RESOURCE:
 tr(n,g);tr(desc,dg);rs_name[id]=n;rs_de[id]=g
 d=dict(id=id,name=n,color=col,max=m,start=s,regen=r,action_gain=a,regen_timing='round',description=desc,icon_prompt='A single bold original gothic Western RPG resource symbol: '+n+', '+col+', centered medium gray, no text.')
 if id=='dread':d['polarity']='negative'
 resource_defs.append(d)
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:list(dict.fromkeys(x[8].split()+[r[0] for r in RESOURCE])) for x in CLASS},'groups':{'faction':{}},'default':[r[0] for r in RESOURCE],'ap_mode':'both'})
character=orig('content/character_rules.json');character['gender_weights']={'female':49,'male':49,'nonbinary':2}
character['stats']['hp']['level']=3.1;character['stats']['attack']['max_terms'][0]['coefficient']=1.68
out('content/character_rules.json',character);out('content/rarity.json',orig('content/rarity.json'));out('content/balancing.json',orig('content/balancing.json'))
# Ephemeral invented supernatural companion tokens. Finite, no recursive
# summoning/revival effects and no actual ritual instructions.
SUMMONS=[
('lantern_echo','Lantern Echo','Laternen-Echo','single original phantom lantern-shaped blue light, clearly fantastical', 'spirit_medium','holy','heal',.07,'ally',[{'op':'heal','power':.105},{'op':'drain_resource','resource':'dread','power':1}],'healing'),
('grave_sentinel','Grave Sentinel','Grabwächter-Echo','single translucent original skeletal guard-like silhouette, no gore','soul_collector','spectral','shield',.08,'ally',[{'op':'shield','power':.11},{'op':'status','status':'guarded','duration':1,'chance':1}],'protection'),
('spirit_companion','Spirit Companion','Geistergefährte','single soft luminous original spectral mote with trailing mist','spirit_medium','spectral','damage',.43,'enemy',[{'op':'damage','type':'spectral','power':.37},{'op':'status','status':'haunted','duration':1,'chance':.6}],'control'),
('railway_echo','Railway Echo','Bahn-Echo','single ghostly original railway lantern and abstract geometric smoke silhouette','spirit_medium','rift','damage',.44,'enemy',[{'op':'damage','type':'rift','power':.35},{'op':'status','status':'rift_mark','duration':1,'chance':.6}],'control'),
('ashen_guardian','Ashen Guardian','Aschewächter-Echo','single spectral gray flame-like original guardian silhouette, no graphic injury','soul_collector','fire','shield',.075,'all_allies',[{'op':'shield','power':.06}],'protection'),
('hollow_echo','Hollow Echo','Hohl-Echo','single eerie translucent abstract silhouette of invented blank pale light','soul_collector','curse','damage',.46,'enemy',[{'op':'damage','type':'curse','power':.36},{'op':'resource','resource':'dread','power':1}],'control')]
summon_defs=[];summon_names={};summon_de={}
for i,(id,n,g,vis,cl,typ,op,power,target,effects,priority) in enumerate(SUMMONS):
 summon_names[id]=tr(n,g);summon_de[id]=g
 summon_defs.append(dict(id=id,name=n,description=tr(vis,g+' – temporäre fiktionale Spielerscheinung.'),portrait_hint=vis,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=[],
   stats={'hp':.30,'attack':.35 if op=='damage' else .25,'defense':.58,'initiative':.86},
   damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority=priority,
   skills=[{'id':'summon_skill_dm_'+id,'name':tr(n+' Action',g+'-Aktion'),'description':tr('Bounded action of an abstract temporary apparition.','Begrenzte Aktion einer abstrakten temporären Erscheinung.'),'target':target,'category':'support' if op!='damage' else 'direct','ap':2,'cooldown':2,'accuracy':.94,'critical':False,'animation':typ,'effects':effects}]))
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
    elif op=='summon':a=f'Call echo {summon_names[e["summon"]]}';b=f'Ruft: {summon_de[e["summon"]]}'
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
    if e.get('time_states'):
        a+=' during '+', '.join(e['time_states']);b+=' bei '+', '.join(e['time_states'])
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
    elif code=='lightning_combo':cost=3;cd=2;e=[spec_hit('spectral',.91*factor,arg,.23),st('shaken',2,.58)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('resolve_shaken',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('resolve_shaken',2,.65)]
    elif code=='power_disrupt':cat,cost,cd='debuff',3,2;e=[d(.88),eff('dispel',1),st(arg,2,.75)]
    elif code=='dispel':cat,cost,cd='control',2,2;e=[eff('dispel',2),st('exposed',2,.68)]
    elif code=='drain':cat,cost,cd='control',2,2;e=[d(.62),eff('drain_resource',2,resource=arg),st('resolve_shaken',2,.70)]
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
    elif code=='integrity_screen':cat,target,cost,cd='buff','all_allies',3,3;e=[st('warded',2,1),eff('shield',.05)]
    elif code=='repair':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.16),st('regenerating',3,1)]
    elif code=='overclock':cat,target,cost,cd='buff','self',2,2;e=[st('charged',2,1),eff('resource',1,resource=main)]
    elif code=='mutate':cat,target,cost,cd='buff','self',3,2;e=[st('empowered',3,1),st('warded',2,1)]
    elif code=='burrow':cat,target,cost,cd='buff','self',2,3;e=[st('cloaked',2,1),st('guarded',2,1)]
    elif code=='stillness':cat,target,cost,cd='buff','self',2,2;e=[st('cloaked',2,1),eff('cleanse',1)]
    elif code=='quills':cat,target,cost,cd='buff','self',2,2;e=[st('fortified',2,1),eff('shield',.08)]
    elif code=='energy_screen':cat,target,cost,cd='buff','ally',2,2;e=[st('resolve_guard',3,1),eff('shield',.09)]
    elif code=='integrity_screen':cat,target,cost,cd='buff','all_allies',3,3;e=[st('field_seal',2,1),eff('shield',.065)]
    elif code=='linked_guard':cat,target,cost,cd='buff','all_allies',3,2;e=[st('warded',2,1),st('inspired',2,1)]
    elif code=='channel':cat,target,cost,cd='support','ally',1,2;e=[eff('resource',2,resource=arg),st('charged',2,1)]
    elif code=='pass_conditional':cat,target,cost,cd='passive','self',0,0;e=[eff('passive_mod',.06,stat='defense',resource_condition={'resource':main,'min':4}),pmod('status_resistance',.025)]
    elif code=='pass_reserve':cat,target,cost,cd='passive','self',0,0;e=[eff('round_heal',.013,resource_condition={'resource':main,'min':3}),pmod('initiative',.018)]
    elif code=='dread_mark':cat,target,cost,cd='debuff','enemy',2,2;e=[d(.70),st('dread_struck',2,.66),eff('resource',2,resource='dread')]
    elif code=='dread_area':cat,target,cost,cd='control','all_enemies',3,3;e=[d(.39),st('haunted',1,.56),eff('resource',1,resource='dread')]
    elif code=='dread_relief':cat,target,cost,cd='support','ally',2,2;e=[eff('drain_resource',2,resource='dread'),eff('resource',1,resource='resolve'),st('hope',2,1)]
    elif code=='team_relief':cat,target,cost,cd='support','all_allies',3,3;e=[eff('drain_resource',1,resource='dread'),st('inspired',2,1)]
    elif code=='dread_steal':cat,target,cost,cd='debuff','enemy',2,2;e=[d(.62),eff('resource',1,resource='dread'),eff('drain_resource',1,resource='resolve')]
    elif code=='night_pass':cat,target,cost,cd='passive','self',0,0;e=[eff('passive_mod',.055,stat='attack',time_states=['midnight','full_moon','blood_moon','black_sundown']),pmod('status_resistance',.02)]
    elif code=='dawn_pass':cat,target,cost,cd='passive','self',0,0;e=[eff('passive_mod',.055,stat='accuracy',time_states=['dawn','daylight','dusk']),pmod('initiative',.02)]
    elif code=='borrowed':cat,target,cost,cd='buff','ally',2,3;e=[st('borrowed_time',2,1),eff('cleanse',1)]
    elif code=='reflection':cat,target,cost,cd='buff','self',2,2;e=[st('pale_reflection',2,1),eff('shield',.065)]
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
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='resolve'),eff('cleanse',1)]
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
    result={'id':'dm_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast original Gothic Western emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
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

# Twenty role-specific moves per class. These are abstract turn-based RPG
# actions: labels and effects contain no practical weapon handling, technique,
# construction, targeting instructions or real-world ritual procedures.
COURSES={
'gunslinger':"""Quick Draw~Schneller Auftakt|self_evasion;Frontier Focus~Grenzlandfokus|precision;Dust Mark~Staubmarke|mark:marked;Quiet Reserve~Stille Reserve|reload;Steady Nerves~Ruhige Nerven|pass_conditional;Dead Man's Hand~Des Toten Hand|combo:marked;Rough Echo~Raues Echo|dual;Measured Pause~Bemessene Pause|purge_focus;Sudden Rhythm~Plötzlicher Rhythmus|double;Lasting Resolve~Dauerhafter Wille|pass_accuracy;Dust Devil~Staubteufel|area_debuff:blinded;Dawn Watch~Dämmerungswacht|dawn_pass;Return to Cover~Rückkehr zur Deckung|heal_cloak;Quick Retort~Schnelle Erwiderung|counter_buff;Marked Echo~Markiertes Echo|secondary_combo:marked;Patient Instinct~Geduldiger Instinkt|pass_crit;Broken Rhythm~Gebrochener Rhythmus|control:shaken;Defiant Advance~Trotziger Vorstoß|hurt;Last Word~Letztes Wort|burst;Sunset Finale~Sonnenuntergangsfinale|area_ultimate""",
'marshal':"""Marshal's Call~Marshalruf|teamfocus;Badge of Resolve~Zeichen des Willens|guard_ally;Dust Order~Staubordnung|mark:marked;Shared Reserve~Gemeinsame Reserve|gift:resolve;Frontier Duty~Grenzlandpflicht|pass_team;Quiet Authority~Stille Autorität|dread_relief;Hold the Town~Stadt halten|teamguard;Marshal's Focus~Marshalfokus|purge_focus;Orderly Retreat~Geordneter Rückzug|shield_heal;Common Courage~Gemeinsamer Mut|team_relief;Badge of Hope~Hoffnungsabzeichen|teamward;Lawful Momentum~Gesetzlicher Schwung|team_ap;Dawn Patrol~Dämmerungswacht|dawn_pass;Steady Watch~Stetige Wacht|pass_resist;Clear Signal~Klares Signal|area_debuff:marked;Rally at Dusk~Sammeln bei Dämmerung|teamfocus_haste;Bounded Resolve~Begrenzte Entschlossenheit|energy_screen;Marshal's Warning~Marshals Warnung|control:shaken;Last Frontier Order~Letzte Grenzlandordnung|area_ultimate;Town Sanctuary~Stadtzuflucht|sanctuary""",
'outlaw':"""Dustborn Impulse~Staubgeborenenimpuls|hurt;Hidden Echo~Verborgenes Echo|mark:marked;Quiet Passage~Stiller Durchgang|self_evasion;Broken Reserve~Gebrochene Reserve|reload;Independent Resolve~Unabhängiger Wille|pass_survive;Rough Momentum~Rauer Schwung|double;Boundary Echo~Grenzecho|secondary;Deceptive Mark~Täuschende Marke|control:shaken;Duststorm Return~Staubsturm-Rückkehr|heal_cloak;Rebel Instinct~Rebelleninstinkt|pass_type;Hidden Opportunity~Verborgene Gelegenheit|combo:marked;Dusk Retreat~Dämmerrückzug|purge_focus;Scattered Echo~Verstreutes Echo|area;Lasting Resistance~Dauerhafter Widerstand|pass_resist;Cursed Fortune~Verfluchtes Glück|random:cursed;Bitter Retort~Bittere Erwiderung|counter_buff;Outlaw Rhythm~Gesetzlosenschwung|pass_evasion;Unexpected Momentum~Unerwarteter Schwung|secondary_combo:exposed;Defiant Horizon~Trotziger Horizont|execute;Dustborn Finale~Staubgeborenenfinale|area_ultimate""",
'bounty_hunter':"""Wanted Mark~Steckbriefmarke|mark:marked;Silver Judgment~Silberurteil|combo:silvered;Long Watch~Lange Wacht|focus;Hunter Reserve~Jägerreserve|reload;Patient Instinct~Geduldiger Instinkt|pass_accuracy;Silver Echo~Silberecho|secondary_dot:silvered;Frontier Ledger~Grenzlandregister|power_disrupt:marked;Quiet Tracking~Stilles Spurenlesen|self_evasion;Hunter's Witness~Jägerzeuge|dread_mark;Unbroken Focus~Ungebrochener Fokus|pass_crit_damage;Pale Warning~Bleiche Warnung|control:haunted;Dawn Trail~Dämmerpfad|dawn_pass;Marked Horizon~Markierter Horizont|secondary_combo:marked;Hidden Pursuit~Verborgene Verfolgung|purge_focus;Patient Resolve~Geduldiger Wille|pass_resist;Rival Recall~Rivalenecho|random:night_mark;Trail Guard~Pfadwache|guard_hit;Clear Ledger~Klares Register|area_debuff:marked;Final Mark~Letzte Marke|execute;Silver Horizon~Silberhorizont|burst""",
'sharpshooter':"""Deadeye Focus~Wachsamer Fokus|precision;Distant Echo~Fernes Echo|mark:marked;Measured Reserve~Bemessene Reserve|reload;Quiet Focus~Stiller Fokus|focus;Horizon Awareness~Horizontwahrnehmung|pass_accuracy;Twin Echo~Doppelecho|double;Long Silence~Langes Schweigen|control:shaken;Marked Horizon~Markierter Horizont|combo:marked;Quiet Reprieve~Stille Erholung|heal_cloak;Horizon Precision~Horizontpräzision|pass_crit;Dustline Echo~Staublinienecho|secondary;Dawn Horizon~Dämmerhorizont|dawn_pass;Windborne Mark~Windmarke|random:blinded;Crossing Signal~Kreuzungssignal|teamfocus;Patient Retort~Geduldige Erwiderung|counter_buff;Long Vigil~Lange Wacht|pass_crit_damage;Silent Shift~Stiller Wechsel|self_evasion;Echoed Mark~Echomarke|secondary_combo:marked;Distant Reckoning~Ferne Abrechnung|burst;Last Horizon~Letzter Horizont|execute""",
'frontier_doctor':"""Frontier Recovery~Grenzlanderholung|heal;Lantern of Hope~Laterne der Hoffnung|teamregen;Clear Recovery~Klärende Erholung|clean_heal;Medical Reserve~Versorgungsreserve|reload;Quiet Compassion~Stilles Mitgefühl|pass_heal;Restore Courage~Mut wiederherstellen|dread_relief;Protective Care~Schützende Pflege|heal_shield;Common Relief~Gemeinsame Erleichterung|team_relief;Careful Rest~Vorsichtige Ruhe|hot;Hopeful Presence~Hoffnungsvolle Präsenz|pass_reserve;Borrowed Rest~Geliehene Ruhe|borrowed;Shared Recovery~Gemeinsame Erholung|groupheal;Stable Care~Stabile Pflege|resist;Quiet Ward~Stiller Schutz|guard_ally;Recovery Circle~Erholungskreis|teamcleanse;Enduring Kindness~Dauerhafte Güte|pass_resist;Restored Resolve~Wiedergewonnener Wille|channel:resolve;Deep Recovery~Tiefe Erholung|heal_deep;Unfinished Business~Unvollendete Angelegenheit|revive;Lantern Haven~Laternenzuflucht|sanctuary""",
'undertaker':"""Solemn Guard~Feierliche Wache|fortify;Grave Warning~Grabwarnung|dread_mark;Steady Reserve~Stetige Reserve|reload;Quiet Dignity~Stille Würde|pass_resist;Coffin Echo~Sargecho|secondary;Safe Rest~Sichere Ruhe|guard_ally;Memorial Ward~Gedenkschutz|resist;Pale Reflection~Bleiches Spiegelbild|reflection;Dust Remembered~Erinnerter Staub|area_debuff:blinded;Enduring Dignity~Dauerhafte Würde|pass_conditional;Unbroken Resolve~Ungebrochener Wille|dread_relief;Quiet Repose~Stille Rast|heal_shield;Memorial Circle~Gedenkkreis|teamward;Grave Dust~Grabstaub|dread_area;Last Witness~Letzter Zeuge|pass_survive;Borrowed Time~Geliehene Zeit|borrowed;Final Testament~Letztes Testament|team_relief;Repose Restored~Wiedergewonnene Ruhe|teamguard;Gravebound Resolve~Grabgebundener Wille|last_stand;Memorial Sanctuary~Gedenkzuflucht|sanctuary""",
'exorcist':"""Silver Ward~Silberschutz|resist;Pale Warning~Bleiche Warnung|dread_relief;Hollow Warning~Hohlwarnung|control:slowed;Spirit Reserve~Geistreserve|reload;Quiet Faith~Stiller Glaube|pass_status;Spectral Mark~Geistermarke|mark:haunted;Silver Echo~Silberecho|secondary_dot:silvered;Ghostlight~Geisterlicht|dispel;Common Courage~Gemeinsamer Mut|team_relief;Ward of Resolve~Willensschutz|energy_screen;Bounded Interference~Begrenzte Störung|power_disrupt:haunted;Clear Lantern~Klare Laterne|teamcleanse;Protective Signal~Schutzsignal|guard_ally;Dawn Prayer~Dämmerwort|dawn_pass;Spirit Tolerance~Geisterwiderstand|pass_resist;Pale Echo~Bleiches Echo|combo:haunted;Lantern Circle~Laternenkreis|integrity_screen;Borrowed Courage~Geliehener Mut|borrowed;Silver Reckoning~Silberabrechnung|burst;Quiet Sanctuary~Stille Zuflucht|sanctuary""",
'occultist':"""Midnight Whisper~Mitternachtsflüstern|dread_steal;Arc of Dusk~Dämmerbogen|dot:cursed;Spirit Reserve~Geistreserve|reload;Forbidden Focus~Verbotener Fokus|focus;Night Knowledge~Nachtwissen|night_pass;Pale Mark~Bleiche Marke|mark:night_mark;Dread Echo~Schreckensecho|dread_mark;Faded Sigil~Verblasstes Zeichen|secondary_dot:haunted;Cursed Echo~Fluchecho|combo:cursed;Quiet Pattern~Stilles Muster|pass_status;Night Ripple~Nachtwelle|area_debuff:night_mark;Reflection of Dust~Staubspiegelung|reflection;Spiritual Reserve~Geistige Reserve|pass_reserve;Veiled Step~Schleierschritt|self_evasion;Hollow Echo~Hohle Erwiderung|power_disrupt:cursed;Bounded Dread~Begrenzter Schrecken|dread_area;Unbound Focus~Ungebundener Fokus|pass_type;Marked Anomaly~Markierte Anomalie|secondary_combo:haunted;Blood Moon~Blutmond|area_ultimate;Black Sundown Echo~Schwarzes Sonnenuntergangsecho|burst""",
'hexbinder':"""Fading Curse~Verblassender Fluch|dot:cursed;Hollow Mark~Hohlmarke|mark:dread_struck;Spirit Reserve~Geistreserve|reload;Quiet Hex~Stiller Fluch|focus;Curse Awareness~Fluchwahrnehmung|pass_status;Bounded Dread~Begrenzter Schrecken|dread_mark;Numbing Echo~Dumpfes Echo|control:slowed;Mark of Silence~Schweigemarke|power_disrupt:cursed;Cursed Fortune Echo~Verfluchtes Glücksecho|random:cursed;Pale Reflection~Bleiches Spiegelbild|reflection;Spirit Drain~Geistentzug|drain:spirit;Delayed Resolve~Verzögerter Wille|dread_steal;Night Affinity~Nachtaffinität|night_pass;Clear Mark~Klare Marke|purge_focus;Curse Tolerance~Fluchwiderstand|pass_resist;Echo Field~Echofeld|area_control:shaken;Hollow Ripple~Hohlwelle|area_dot:haunted;Focused Curse~Fokussierter Fluch|dot_combo:cursed;Bounded Hex Crescendo~Begrenzter Fluchhöhepunkt|area_combo:cursed;Sundown Seal~Sonnenuntergangssiegel|area_ultimate""",
'spirit_medium':"""Lantern Echo~Laternenecho|summon:lantern_echo;Spirit Companion~Geistergefährte|summon:spirit_companion;Railway Echo~Bahnecho|summon:railway_echo;Spirit Reserve~Geistreserve|reload;Spirit Affinity~Geisteraffinität|pass_team;Pale Link~Bleiche Verbindung|linked_guard;Shared Spirit~Geteilte Geistkraft|gift:spirit;Lantern Relief~Laternenerleichterung|dread_relief;Spectral Mark~Geistermarke|mark:haunted;Echo Guard~Echowache|guard_ally;Common Spirit~Gemeinsame Geistkraft|team_ap;Borrowed Time~Geliehene Zeit|borrowed;Pale Reflection~Bleiches Spiegelbild|reflection;Night Awareness~Nachtwahrnehmung|night_pass;Echo Restoration~Echoerholung|heal_shield;Shared Lantern~Gemeinsame Laterne|team_relief;Spirit Composure~Geistergelassenheit|pass_reserve;Lantern Circle~Laternenkreis|teamward;Lantern Assembly~Laternenversammlung|shield_summon:lantern_echo;Rail Phantom~Bahnphantom|shield_summon:railway_echo""",
'gravekeeper':"""Graveward~Grabwache|guard_ally;Stone Resolve~Steinwille|fortify;Protect the Rest~Ruhe schützen|teamguard;Keeper Reserve~Hüterreserve|reload;Bounded Vigil~Begrenzte Wacht|opening;Grave Dust~Grabstaub|area_debuff:blinded;Pale Response~Bleiche Erwiderung|counter_buff;Steady Guard~Stetige Wache|energy_screen;Memorial Ward~Gedenkschutz|resist;Calm Spirit~Ruhiger Geist|dread_relief;Lasting Vigil~Dauerhafte Wacht|pass_counter;Hollow Warning~Hohlwarnung|dread_area;Safe Repose~Sichere Rast|heal_shield;Group Ward~Gruppenschutz|teamward;Gravebound Resolve~Grabgebundener Wille|pass_survive;Borrowed Guard~Geliehene Wache|borrowed;Quiet Lantern~Stille Laterne|team_relief;Enduring Guardian~Dauerhafter Wächter|pass_conditional;Unbroken Graveward~Ungebrochene Grabwache|last_stand;Graveyard Refuge~Friedhofszuflucht|sanctuary""",
'night_hunter':"""Silver Judgment~Silberurteil|mark:silvered;Dusk Focus~Dämmerfokus|precision;Night Reserve~Nachtreserve|reload;Silent Passage~Stiller Durchgang|self_evasion;Moonlit Awareness~Mondwahrnehmung|night_pass;Pale Trail~Bleicher Pfad|secondary_dot:haunted;Night Mark~Nachtmarke|mark:night_mark;Dread Warning~Schreckenswarnung|dread_mark;Silver Echo~Silberecho|combo:silvered;Quiet Watch~Stille Wacht|pass_accuracy;Ghostlight~Geisterlicht|dispel;Dawn Survey~Dämmerschau|dawn_pass;Shadow Retreat~Schattenrückzug|heal_cloak;Marked Hunt~Markierte Jagd|secondary_combo:night_mark;Unbroken Night~Ungebrochene Nacht|pass_resist;Moonlit Response~Mondantwort|counter_buff;Horizon Signal~Horizontsignal|teamfocus;Dusk Echo~Dämmerecho|area_debuff:haunted;Silver Finale~Silberfinale|burst;Night Reckoning~Nachtabrechnung|execute""",
'tracker':"""Hollow Trail~Hohlpfad|mark:marked;Quiet Scout~Stiller Kundschafter|focus;Trail Reserve~Pfadreserve|reload;Swift Passage~Schneller Durchgang|self_evasion;Trail Awareness~Pfadwahrnehmung|pass_accuracy;Warning Signal~Warnsignal|teamfocus_haste;Ghostlight Survey~Geisterlichtschau|dispel;Quiet Retreat~Stiller Rückzug|heal_cloak;Dust Trace~Staubspur|random:blinded;Shared Path~Gemeinsamer Pfad|teamguard;Keen Hearing~Scharfes Gehör|pass_initiative;Dusk Survey~Dämmerschau|dawn_pass;Shared Focus~Gemeinsamer Fokus|gift:focus;Clear Trail~Klarer Pfad|purge_focus;Hollow Warning~Hohlwarnung|control:slowed;Rally Signal~Sammelsignal|teamfocus;Wider Survey~Weitere Schau|area_debuff:marked;Protected Guide~Geschützter Führer|guard_ally;Horizon Echo~Horizontecho|area_combo:marked;Safe Passage~Sicherer Durchgang|sanctuary""",
'preacher':"""Lantern of Hope~Laterne der Hoffnung|teamregen;Protective Faith~Schützender Glaube|teamward;Shared Resolve~Geteilter Wille|gift:resolve;Calm Refuge~Ruhiger Rückzug|dread_relief;Quiet Presence~Stille Präsenz|pass_team;Courage Restored~Mut wiedergewonnen|team_relief;Dawn Call~Dämmerruf|teamfocus;Clear Resolve~Klarer Wille|cleanse;Shelter the Weary~Müde schützen|guard_ally;Lantern Guard~Laternenschutz|energy_screen;Common Renewal~Gemeinsame Erneuerung|groupheal;Protective Blessing~Schützender Segen|resist;Quiet Dignity~Stille Würde|pass_resist;Unbroken Faith~Ungebrochener Glaube|pass_conditional;Borrowed Peace~Geliehener Frieden|borrowed;Common Recovery~Gemeinsame Erholung|teamcleanse;Dawn Hope~Dämmerhoffnung|dawn_pass;Shared Courage~Gemeinsamer Mut|team_ap;Frontier Hope~Grenzlandhoffnung|sanctuary;Lasting Renewal~Dauerhafte Erneuerung|heal_deep""",
'drifter':"""Frontier Survival~Grenzlandüberleben|fortify;Dust Retreat~Staubrückzug|heal_cloak;Road Reserve~Straßenreserve|reload;Quiet Resolve~Stiller Wille|pass_resist;Road Echo~Straßenecho|guard_hit;Last Mile~Letzte Meile|hurt;Borrowed Rest~Geliehene Ruhe|borrowed;Steady Passage~Stetiger Durchgang|self_evasion;Dread Relief~Schreckenserleichterung|dread_relief;Wanderer's Vigil~Wandererwacht|pass_survive;Dust Mark~Staubmarke|mark:marked;Unseen Return~Ungesehene Rückkehr|purge_focus;Dust Devil~Staubteufel|area_debuff:blinded;Roadward~Straßenwache|guard_ally;Dawn Passage~Dämmerpassage|dawn_pass;Quiet Recovery~Stille Erholung|pass_roundheal;Frontier Ward~Grenzlandschutz|resist;Trail Resolve~Pfadwille|channel:resolve;Last Stand~Letzte Stellung|last_stand;Traveler's Haven~Reisendenzuflucht|sanctuary""",
'gambler':"""Cursed Fortune~Verfluchtes Glück|random:cursed;Lucky Moment~Glücksmoment|focus;Quiet Reset~Stiller Neustart|purge_focus;Fortune Reserve~Glücksreserve|reload;Calculated Chance~Bemessener Zufall|pass_crit;Pale Coin~Bleiche Münze|mark:marked;Sudden Echo~Plötzliches Echo|dual;Uncertain Fortune~Ungewisses Glück|random:shaken;Borrowed Time~Geliehene Zeit|borrowed;Fate's Reflection~Schicksalsspiegel|reflection;False Signal~Falsches Signal|control:slowed;Shared Fortune~Geteiltes Glück|team_ap;Night Fortune~Nachtglück|night_pass;Fortune's Reprieve~Glückspause|heal_cloak;Hidden Hand~Verborgene Hand|self_evasion;Calculated Resolve~Berechneter Wille|pass_reserve;Marked Fortune~Markiertes Glück|combo:marked;Fate's Shift~Schicksalswechsel|area_debuff:dread_struck;Last Fortune~Letztes Glück|burst;Fortune's Refuge~Glückszuflucht|sanctuary""",
'duelist':"""Quick Draw~Schneller Auftakt|self_evasion;Single Echo~Einzelecho|precision;Measured Resolve~Bemessener Wille|focus;Duel Reserve~Duellreserve|reload;Quiet Guard~Stiller Schutz|guard_hit;Duelist Instinct~Duellinstinkt|pass_counter;Twin Accord~Doppelabkommen|double;Steady Retort~Stete Erwiderung|counter_buff;Deadeye Focus~Wachsamer Fokus|pass_accuracy;False Step~Falscher Schritt|control:shaken;Mark of Resolve~Willensmarke|mark:marked;Quiet Return~Stille Rückkehr|heal_cloak;Reflective Guard~Spiegelwache|reflection;Dawn Duel~Dämmerduell|dawn_pass;Defiant Rhythm~Trotziger Rhythmus|hurt;Marked Response~Markierte Antwort|combo:marked;Duel Resilience~Duellwiderstand|pass_survive;Measured Echo~Bemessenes Echo|secondary;Final Accord~Letztes Abkommen|execute;Last Stand~Letzte Stellung|last_stand""",
'blacksmith':"""Iron Resolve~Eisenwille|fortify;Reinforced Coat~Verstärkter Mantel|guard_ally;Forge Echo~Schmiedeecho|secondary;Workshop Reserve~Werkstattreserve|reload;Layered Guard~Mehrlagige Wache|opening;Ember Mark~Glutmarke|dot:burning;Iron Reflection~Eisenspiegel|reflection;Field Restoration~Felderholung|repair;Defensive Screen~Abwehrschirm|energy_screen;Shared Shelter~Gemeinsamer Schutz|teamshield;Forge Rhythm~Schmiederhythmus|pass_conditional;Quiet Support~Stille Hilfe|heal_shield;Cinder Ripple~Glutwelle|area_debuff:shaken;Workshop Guard~Werkstattwache|teamguard;Iron Tolerance~Eisenwiderstand|pass_resist;Silver Ward~Silberschutz|resist;Forge Resolve~Schmiedewille|gift:resolve;Unbroken Craft~Ungebrochenes Handwerk|pass_survive;Iron Bastion~Eisenbastion|last_stand;Workshop Refuge~Werkstattzuflucht|sanctuary""",
'alchemist':"""Abstract Tonic~Abstraktes Präparat|clean_heal;Fictional Haze~Fiktionaler Dunst|dot:poisoned;Closed Reserve~Geschlossene Reserve|reload;Steady Focus~Stetiger Fokus|focus;Cautious Research~Vorsichtige Forschung|pass_status;Cinder Echo~Glutecho|secondary_dot:burning;Ward of Balance~Gleichgewichtsschutz|resist;Quiet Restoration~Stille Erholung|heal_shield;Faded Mark~Verblasste Marke|mark:exposed;Spiritual Reserve~Geistige Reserve|pass_reserve;Common Recovery~Gemeinsame Erholung|teamcleanse;Haze Field~Dunstfeld|area_dot:poisoned;Clear Reserve~Klare Reserve|channel:resolve;Shared Ward~Geteilter Schutz|integrity_screen;Toxin Tolerance~Toxinresistenz|pass_resist;Prism Disturbance~Prismenstörung|power_disrupt:cursed;Dread Relief~Schreckenserleichterung|dread_relief;Marked Haze~Markierter Dunst|combo:poisoned;Bounded Haze~Begrenzter Dunst|area_combo:poisoned;Quiet Sanctuary~Stille Zuflucht|sanctuary""",
'saboteur':"""Broken Signal~Gebrochenes Signal|control:shaken;Faded Mark~Verblasste Marke|mark:exposed;Quiet Reserve~Stille Reserve|reload;Hidden Passage~Verborgener Durchgang|self_evasion;Cunning Focus~Listiger Fokus|pass_status;Dust Echo~Staubecho|secondary_dot:cursed;Disrupting Signal~Störsignal|power_disrupt:shaken;Resolve Drain~Willensentzug|drain:resolve;Hidden Return~Verborgene Rückkehr|heal_cloak;Unseen Echo~Ungesehenes Echo|random:blinded;Quiet Reset~Stiller Neustart|purge_focus;Dread Diversion~Schreckensablenkung|dread_mark;Silent Resistance~Stiller Widerstand|pass_evasion;Hidden Tempo~Verborgenes Tempo|pass_initiative;Marked Interruption~Markierte Unterbrechung|hard_control:silenced;Dust Field~Staubfeld|area_debuff:blinded;Echo of Doubt~Zweifelsecho|dread_steal;Disrupted Horizon~Gestörter Horizont|area_control:shaken;Blackrail Ambush~Blackrail-Überraschung|area_combo:marked;Hollow Finale~Hohlfinale|burst""",
'railway_guard':"""Station Guard~Bahnhofswache|guard_ally;Iron Shelter~Eisenschutz|fortify;Rail Reserve~Bahnreserve|reload;Protect the Platform~Bahnsteig schützen|teamguard;Steady Rail~Stete Bahn|opening;Rail Echo~Bahnecho|secondary;Night Platform~Nachtbahnsteig|dread_relief;Shared Signal~Gemeinsames Signal|teamfocus;Boundary Watch~Grenzwache|pass_counter;Trainward~Zugwache|energy_screen;Safe Passage~Sicherer Durchgang|shield_heal;Crossing Warning~Kreuzungswarnung|area_debuff:marked;Blackrail Resolve~Blackrail-Wille|pass_conditional;Quiet Station~Stiller Bahnhof|teamward;Common Courage~Gemeinsamer Mut|team_relief;Rail Reflection~Bahnspiegel|reflection;Last Crossing~Letzte Kreuzung|pass_survive;Steady Signal~Stetes Signal|teamfocus_haste;Station Bastion~Bahnhofsbastion|last_stand;Platform Sanctuary~Bahnsteigzuflucht|sanctuary""",
'prospector':"""Old Coin~Alte Münze|focus;Trail Reserve~Pfadreserve|reload;Ruin Survey~Ruinenschau|mark:marked;Safe Shelter~Sicherer Schutz|guard_ally;Prospector's Fortune~Goldsucherglück|pass_utility;Distant Echo~Fernes Echo|secondary;Hidden Find~Verborgener Fund|self_evasion;Shared Reserve~Geteilte Reserve|gift:stamina;Ashen Ward~Ascheschutz|resist;Recovery Cache~Erholungsvorrat|heal_shield;Old Ledger~Altes Register|team_ap;Dust Trace~Staubspur|random:blinded;Quiet Courage~Stiller Mut|dread_relief;Weathered Resolve~Verwitterter Wille|pass_resist;Mine Echo~Minenecho|area_debuff:haunted;Shared Lantern~Gemeinsame Laterne|teamfocus;Quiet Find~Stiller Fund|purge_focus;Strong Constitution~Starke Konstitution|pass_roundheal;Prospector's Refuge~Goldsucherzuflucht|sanctuary;Hollow Canyon~Hohlcanyon|area_ultimate""",
'revenant_knight':"""Undying Guard~Unvergängliche Wache|fortify;Grave Reflection~Grabspiegel|reflection;Spirit Reserve~Geistreserve|reload;Spectral Impulse~Geisterimpuls|guard_hit;Returned Resolve~Zurückgekehrter Wille|pass_survive;Haunted Mark~Geistermarke|dread_mark;Pale Ward~Bleicher Schutz|guard_ally;Spectral Echo~Spektrale Erwiderung|secondary;Quiet Vigil~Stille Wacht|counter_buff;Returned Endurance~Zurückgekehrte Ausdauer|pass_conditional;Night Guard~Nachtwache|night_pass;Bonebound Ward~Knochenschutz|resist;Shared Shelter~Gemeinsamer Schutz|teamguard;Grave Recovery~Graberholung|heal_shield;Hollow Field~Hohlfeld|dread_area;Unbroken Resolve~Ungebrochener Wille|pass_resist;Borrowed Echo~Geliehenes Echo|borrowed;Pale Pressure~Bleicher Druck|combo:haunted;Unfinished Business~Unvollendete Angelegenheit|last_stand;Returned Bastion~Wiedergekehrte Bastion|area_ultimate""",
'soul_collector':"""Grave Sentinel~Grabwächter-Echo|summon:grave_sentinel;Ashen Guardian~Aschewächter-Echo|summon:ashen_guardian;Hollow Echo~Hohl-Echo|summon:hollow_echo;Spirit Reserve~Geistreserve|reload;Echo Accord~Echobund|pass_team;Dread Mark~Schreckensmarke|dread_mark;Shared Spirit~Geteilte Geistkraft|gift:spirit;Echo Guard~Echowache|guard_ally;Pale Reflection~Bleiches Spiegelbild|reflection;Dread Drain~Schreckensentzug|dread_steal;Hollow Warning~Hohlwarnung|dread_area;Grave Signal~Grabsignal|teamfocus;Pale Echo~Bleiches Echo|secondary_combo:haunted;Night Affinity~Nachtaffinität|night_pass;Quiet Reserve~Stille Reserve|pass_reserve;Shared Guard~Gemeinsamer Schutz|linked_guard;Unbroken Shape~Ungebrochene Gestalt|pass_survive;Spirit Relief~Geistererleichterung|team_relief;Grave Assembly~Grabversammlung|shield_summon:grave_sentinel;Hollow Assembly~Hohlversammlung|shield_summon:hollow_echo""",
'rift_walker':"""Rift Step~Rissschritt|self_evasion;Dimensional Mark~Dimensionsmarke|mark:rift_mark;Spirit Reserve~Geistreserve|reload;Quiet Passage~Stiller Durchgang|focus;Rift Affinity~Rissaffinität|night_pass;Pale Reflection~Bleiches Spiegelbild|reflection;Borrowed Time~Geliehene Zeit|borrowed;Rift Echo~Rissecho|dot:rift_mark;Bounded Dread~Begrenzter Schrecken|dread_mark;Shifting Focus~Wechselnder Fokus|purge_focus;Dimensional Ripple~Dimensionswelle|area_debuff:rift_mark;Quiet Return~Stille Rückkehr|heal_cloak;Rift Awareness~Risswahrnehmung|pass_evasion;Hollow Disruption~Hohlstörung|power_disrupt:rift_mark;Twilight Signal~Zwielichtsignal|teamfocus_haste;Marked Passage~Markierter Durchgang|combo:rift_mark;Spaceward~Raumwache|guard_ally;Rift Resolve~Risswille|pass_conditional;Black Sundown Rift~Schwarzer Sonnenuntergangsriss|area_ultimate;Liminal Return~Schwellenrückkehr|burst"""}
for ci,c in enumerate(CLASS):
 cl,n,g,_,_,_,typ,typ2,res,*_=c
 course=[x.split('|') for x in COURSES[cl].split(';')]
 assert len(course)==20,(cl,len(course));acts=[]
 for idx,(title,code) in enumerate(course):
  name,ger=title.split('~');a=skill(cl,typ,typ2,res.split(),idx,name,ger,code,ci)
  a['icon_prompt']=name+', one centered abstract fictional Gothic Western gameplay emblem, weathered brass and pale ghostlight, medium gray, no text or instructions'
  ability_defs.append(a);acts.append(a)
 class_abilities[cl]=acts
# Species and affiliation restricted passives and accessible general skills.
def ab(id,n,g,e,category='passive',target='self',**req):
 passive=category=='passive';pairs=[effect_descriptions(v) for v in e]
 return dict(id=id,name=tr(n,g),description=tr(n+' — '+'; '.join(x[0] for x in pairs),g+' — '+'; '.join(x[1] for x in pairs)),category=category,ability_type='reaction' if passive and any(x['op'] in ('counter','survive','passive_reflect') for x in e) else 'passive' if passive else 'active',target=target,rank=1,level=1,ap=0 if passive else 2,cooldown=0 if passive else 2,max_level=5,accuracy=1 if passive else .94,critical=not passive,effects=e,tags=['frontier','abstract'],weight=.8,icon=category,animation='spectral',icon_prompt=n+', one centered abstract Gothic Western badge, neutral gray; no technical diagram or visible injury.',**req)
for i,(id,n,g,*_) in enumerate(SPEC):
 typ=SPEC[i][5][0];e=[pmod(stats[i],.026),eff('passive_type',.035,type=typ),pmod('status_resistance' if i%2 else 'resistance',.012)]
 ability_defs.append(ab('dm_lineage_'+id,n+' Inheritance',g+'-Erbe',e,species=[id]))
for i,(id,n,g,desc,dg,co,sy,stat,*_) in enumerate(GOV):
 e=[pmod(stat,.027),eff('opening_shield',.035),eff('passive_type',.023,type=dmg[i])]
 ability_defs.append(ab('dm_affiliation_'+id,n+' Articles',g+'-Artikel',e,groups={'affiliation':[id]}))
for id,n,g,e,cat,target in [
 ('resolve','Unbroken Resolve','Ungebrochener Wille',[eff('drain_resource',2,resource='dread'),eff('resource',1,resource='resolve')],'support','self'),
 ('hope','Lantern Hope','Laternenhoffnung',[st('hope',2,1),eff('drain_resource',1,resource='dread')],'support','ally'),
 ('quiet','Quiet Watch','Stille Wacht',[st('focused',2,1),st('guarded',1,1)],'buff','self'),
 ('brief','Brief Rest','Kurze Rast',[eff('heal',.085),st('regenerating',2,1)],'support','self'),
 ('conditional','Conditional Resolve','Bedingter Wille',[eff('passive_mod',.055,stat='status_resistance',resource_condition={'resource':'resolve','min':4}),pmod('initiative',.016)],'passive','self'),
 ('common','Common Signal','Gemeinsames Signal',[st('rallying_cry',2,1),eff('ap',1)],'buff','all_allies')]:
 ability_defs.append(ab('dm_common_'+id,n,g,e,cat,target))
# Eliminate duplicates by mechanically meaningful secondary effects and
# conditional resource/time fields, not just numerical power variations.
sig_buffs=['focused','charged','shadowed','fortified','warded','guarded','moonlit','shielded','blessed','lucky_momentum','regenerating','counterattack','borrowed_time','field_seal','haste','pale_reflection','rallying_cry','last_stand','inspired','hope','resolve_guard','empowered','cloaked','restoring','enraged','temporary_immunity']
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
   choices=[st(sig_buffs[(ci+j)%26],2,1) for j in range(26)]+[eff('resource',1,resource=res.split()[0]),eff('shield',.035),eff('cleanse',1),eff('drain_resource',1,resource='dread')]
  else:choices=[st(k,1,.48) for k in [STATUS_BY_TYPE[typ2],'exposed','shaken','marked','disoriented' if 'disoriented' in st_names else 'shaken','slowed','resolve_shaken','haunted','cursed','rooted']]+[eff('resource',1,resource='dread')]
  for ch in choices:
   if any(x.get('op')==ch.get('op') and x.get('status')==ch.get('status') and x.get('stat')==ch.get('stat') and x.get('type')==ch.get('type') for x in a['effects']):continue
   p={**a,'effects':a['effects']+[ch]}
   if sig(p) not in seen and shape(p) not in qual:a['effects']=p['effects'];break
  if not all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in a['effects']):a.pop('copyable',None)
  pairs=[effect_descriptions(e) for e in a['effects']];en=a['name'];ger=de[en]
  a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
 assert sig(a) not in seen,a['id'];seen.add(sig(a));qual.add(shape(a))
assert len(ability_defs)==550 and len(qual)>=500,(len(ability_defs),len(qual))
out('content/abilities.json',ability_defs)
print('Unique ability signatures',len(seen),'qualitative structures',len(qual))
combos=[]
for i,(name,ger,status,typ,bonus,extra) in enumerate([
('Blackrail Ambush','Blackrail-Überraschung','marked','ballistic',.12,'shaken'),
('Silver Judgment','Silberurteil','silvered','silver',.12,'exposed'),
('Lantern Harmony','Laternenharmonie','haunted','holy',.10,'resolve_shaken'),
('Midnight Echo','Mitternachtsecho','night_mark','spectral',.11,'dread_echo'),
('Curse Resonance','Fluchresonanz','cursed','curse',.12,'slowed'),
('Rift Harmony','Rissharmonie','rift_mark','rift',.11,'haunted'),
('Dread Echo','Schreckensecho','dread_struck','unholy',.10,'resolve_shaken'),
('Dust Accord','Staubbund','shaken','physical',.11,'marked')]):
 combos.append(dict(id='dm_combo_'+str(i),name=tr(name,ger),required_statuses=[status],damage_types=[typ],require_partner=True,bonus_damage=bonus,effects=[{'op':'status','status':extra,'duration':1,'chance':.64}],consume_statuses=[status],cooldown=2,max_per_turn=1))
out('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Basic Action','Basisaktion'),'disarm_types':['ballistic','slashing','piercing','blunt'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2})
# Trait personality is independent of ethnicity, appearance, species and faction.
# Dread/Resolve are fictional game counters, never mental-health evaluation.
TRAITS=[
('fearless','Fearless','Furchtlos','positive',{'status_resistance':.035,'defense':.016}),
('superstitious','Superstitious','Abergläubisch','mixed',{'status_accuracy':.025,'status_resistance':-.015}),
('stoic','Stoic','Stoisch','positive',{'status_resistance':.03,'defense':.018}),
('mysterious','Mysterious','Geheimnisvoll','mixed',{'evasion':.025,'team_support':-.012}),
('resentful','Resentful','Nachtragend','mixed',{'attack':.03,'status_resistance':-.014}),
('honor_bound','Honor Bound','Ehre verpflichtet','positive',{'team_support':.025,'status_resistance':.018}),
('reclusive','Reclusive','Einsiedlerisch','mixed',{'evasion':.021,'team_support':-.016}),
('helpful','Helpful','Hilfsbereit','positive',{'team_support':.032,'xp':.018}),
('wary','Wary','Misstrauisch','mixed',{'accuracy':.02,'team_support':-.014}),
('reckless','Reckless','Tollkühn','mixed',{'attack':.035,'defense':-.021}),
('calculating','Calculating','Berechnend','positive',{'accuracy':.022,'status_accuracy':.017}),
('occult_curiosity','Occult Curiosity','Okkult interessiert','positive',{'status_accuracy':.025,'expedition_reward':.022}),
('fatalism','Fatalism','Schicksalsergeben','mixed',{'status_resistance':.028,'initiative':-.015}),
('unyielding','Unyielding','Unbeugsam','positive',{'defense':.032,'status_resistance':.02}),
('thoughtful','Thoughtful','Nachdenklich','positive',{'attribute:perception':.022,'accuracy':.017}),
('loyal','Loyal','Loyal','positive',{'team_support':.03,'defense':.015}),
('restless','Restless','Rastlos','mixed',{'initiative':.035,'accuracy':-.015}),
('seasoned','Seasoned','Abgeklärt','positive',{'status_resistance':.027,'expedition_reward':.025}),
('pessimistic','Pessimistic','Fatalistisch','negative',{'initiative':-.022,'status_resistance':-.015}),
('unlucky','Unlucky','Vom Pech verfolgt','negative',{'crit':-.022,'evasion':-.013}),
('lantern_hearted','Lantern-hearted','Laternenherz','positive',{'team_support':.025,'status_resistance':.018}),
('dawn_walker','Dawn Walker','Dämmerwanderer','positive',{'resistance:spectral':.045,'initiative':.017}),
('night_walker','Night Walker','Nachtwanderer','mixed',{'resistance:curse':.045,'resistance:holy':-.03}),
('steady_hand','Steady Hand','Ruhige Hand','positive',{'accuracy':.025,'crit':.013})]
traits=[]
for id,n,g,kind,e in TRAITS:
 ds=tr(n+' — an individual fictional frontier temperament, independent of lineage, appearance and allegiance.',g+' – individuelles fiktionales Grenzlandtemperament unabhängig von Abstammung, Aussehen und Fraktion.')
 traits.append(dict(id='dm_'+id,name=tr(n,g),name_de=g,description=ds,description_de=de[ds],kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=e))
out('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
def talent_effect(stat,amount,mode=None,label=None):
 if mode is None:mode='relative' if stat in ['hp','attack','defense','initiative','healing_power','shield_power'] else 'add'
 if label is None:label=tr(translabel(stat),stats_de.get(stat,translabel(stat)))
 return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[]
PATHS=[('Quick Draw','Schneller Auftakt','initiative'),('Frontier Authority','Grenzlandautorität','status_accuracy'),('Dustborn Resolve','Staubgeborenenwille','attack'),('Marked Purpose','Markiertes Ziel','crit'),('Deadeye Focus','Wachsamer Fokus','accuracy'),('Frontier Recovery','Grenzlanderholung','healing_power'),('Unshakable Resolve','Unerschütterlicher Wille','status_resistance'),('Protective Ward','Schutzwache','status_accuracy'),('Forbidden Knowledge','Verbotenes Wissen','status_accuracy'),('Cursed Fortune','Verfluchtes Glück','attack'),('Spirit Affinity','Geisteraffinität','healing_power'),('Graveward','Grabwache','defense'),('Supernatural Hunting','Übernatürliche Jagd','accuracy'),('Trail Awareness','Pfadwahrnehmung','initiative'),('Protective Faith','Schützender Glaube','shield_power'),('Frontier Survival','Grenzlandüberleben','hp'),('Fortune Mastery','Glücksmeisterschaft','crit'),('Duel Resolve','Duellwille','evasion'),('Iron Resolve','Eisenwille','defense'),('Abstract Research','Abstrakte Forschung','status_accuracy'),('Shadow Walking','Schattenwanderung','evasion'),('Station Guardian','Bahnhofsverteidigung','shield_power'),('Salvage Instinct','Bergungsinstinkt','initiative'),('Undying Guard','Unvergängliche Wache','hp'),('Echo Affinity','Echoaffinität','status_accuracy'),('Rift Affinity','Rissaffinität','initiative')]
for ci,c in enumerate(CLASS):
 id,n,g,role,other,attrs,typ,typ2,res,*_=c;tid='dm_tree_'+id;title=tr(n+' Specialization',g+'-Spezialisierung')
 root=dict(id=tid+'_basis',name=tr(n+' Foundation',g+'-Grundlage'),description=tr('Foundation for four independent frontier specialties.','Grundlage für vier unabhängige Grenzlandspezialisierungen.'),position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt='Centered worn frontier compass on neutral gray')
 nodes=[root]
 for j,(label,ger,stat) in enumerate([PATHS[ci],('Protective Resolve','Schutzwille','defense'),('Pact Resilience','Paktwiderstand','status_resistance'),('Reserve Discipline','Reservedisziplin','initiative')]):
  x=110+j*245;pid=tid+'_p'+str(j);nm=tr(n+' '+label,g+' '+ger)
  nodes.append(dict(id=pid,name=nm,description=tr('Develop '+label.lower()+' through bounded RPG bonuses only.','Entwickle '+ger+' nur über begrenzte RPG-Boni.'),position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root['id'],'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=nm+', centered tarnished western enamel talent glyph'))
  extras=([talent_effect('damage_bonus:'+typ,.055)] if j==0 else [talent_effect('opening_shield',.045)] if j==1 else [talent_effect('damage_resistance:'+typ2,.04)] if j==2 else [talent_effect('resource_regen:'+res.split()[0],1),talent_effect('resource_max:'+res.split()[1],1)])
  nodes.append(dict(id=pid+'_mastery',name=tr(nm+' Mastery',g+' '+ger+'-Meisterschaft'),description=tr('An exclusive advanced game specialization.','Eine exklusive fortgeschrittene Spielspezialisierung.'),position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),*extras],exclusive_group=tid+'_exclusive',icon_prompt='Centered original tarnished brass gothic Western emblem'))
 TREES.append(dict(id=tid,name=title,description=tr(title+': choose one of four masteries.',g+'-Spezialisierung: wähle eine von vier Meisterschaften.'),classes=[id],groups=[],cap=14,nodes=nodes,icon_prompt=title+', centered frontier insignia',background_prompt='Dark muted sepia weathered frontier parchment with faded ornamental brass border, no text'))
for i,(id,n,g,*_) in enumerate(SPEC):
 tid='dm_heritage_'+id;strong=SPEC[i][5][0];title=tr(n+' Lineage Development',g+'-Abstammungsentwicklung')
 root=dict(id=tid+'_origin',name=tr(n+' Resilience',g+'-Widerstand'),description=tr('Bounded lineage-appropriate development independent of allegiance.','Begrenzte Abstammungsentwicklung unabhängig von Fraktion.'),position={'x':320,'y':45},cap=2,cost=1,rank=1,level=1,requires=[],effects=[talent_effect('damage_resistance:'+strong,.028)],icon_prompt='Centered fictional lineage insignia')
 nodes=[root]
 for j,(label,ger,effs) in enumerate([('Resolve','Entschlossenheit',[talent_effect('status_resistance',.017)]),('Focus','Fokus',[talent_effect('accuracy',.014)])]):
  nodes.append(dict(id=tid+'_'+slug(label),name=tr(n+' '+label,g+' '+ger),description=tr('A bounded abstract improvement.','Eine begrenzte abstrakte Verbesserung.'),position={'x':200+j*240,'y':230},cap=3,cost=1,rank=1,level=8,requires=[{'id':root['id'],'ranks':1}],effects=effs))
 TREES.append(dict(id=tid,name=title,description=tr(title+' conveys individual lineage adaptation.',g+' beschreibt individuelle Abstammungsentwicklung.'),classes=[],groups=[id],cap=7,nodes=nodes,icon_prompt='Original gothic Western lineage insignia',background_prompt='Subtle dark sepia ornamental texture, cool ghostlight rim, no text'))
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES})
for i,(x,y,n,g,stat) in enumerate([('gunslinger','duelist','Showdown Accord','Duellbund','crit'),('marshal','railway_guard','Frontier Charter','Grenzlandcharta','defense'),('outlaw','gambler','Cursed Fortune','Verfluchtes Glück','evasion'),('bounty_hunter','tracker','Marked Trail','Markierter Pfad','accuracy'),('sharpshooter','night_hunter','Distant Watch','Ferne Wacht','accuracy'),('frontier_doctor','preacher','Lantern Circle','Laternenkreis','healing'),('undertaker','gravekeeper','Memorial Guard','Gedenkwache','status_resistance'),('exorcist','spirit_medium','Spectral Concord','Geisterbund','status_accuracy'),('occultist','hexbinder','Night Accord','Nachtabkommen','status_accuracy'),('drifter','prospector','Independent Trail','Unabhängiger Pfad','initiative'),('blacksmith','alchemist','Frontier Restoration','Grenzlandrestauration','defense'),('saboteur','rift_walker','Hollow Echo','Hohle Erwiderung','evasion'),('revenant_knight','soul_collector','Grave Accord','Grabbund','attack')]):
 synergies.append(dict(id='dm_pair_'+str(i),name=tr(n,g),description=tr('Two complementary specialists share a bounded combat advantage.','Zwei einander ergänzende Spezialisten teilen einen begrenzten Kampfbonus.'),groups=[[x],[y]],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[{'type':'stat','stat':stat,'power':.023}]))
synergies.append(dict(id='dm_unlikely_alliance',name=tr('Uneasy Alliance','Unruhige Allianz'),description=tr('Three different lineages coordinate despite their differences.','Drei verschiedene Abstammungen finden trotz ihrer Unterschiede zusammen.'),groups=[],faction_groups=[],distinct_classes=0,distinct_factions=3,faction_min=0,effects=[{'type':'stat','stat':'initiative','power':.018}]))
out('content/synergies.json',synergies)
chron=orig('content/chronicle.json');out('content/chronicle.json',chron)
# Distinct Gothic Western palette, world scene catalog/visual agent-owned art.
wm=ROOT/'scripts/frontier_world_data'
def maybe(f):return json.loads((wm/f).read_text()) if (wm/f).is_file() else {}
worldtheme=maybe('theme.json');theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#16110f',text='#eee5d3',accent='#c8a667',secondary='#93b9c9',panel='#30231d',border='#6e4c40',sidebar='#1b1512',header='#2b1d19',buttonStart='#c7a86f',buttonEnd='#98704d',buttonText='#211611',muted='#c4b5a4',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',rarityColors=['#bac0bb','#8fb99a','#78b0ca','#b99bca','#d9b670','#ce777a'],
vfxPalette={k:[motion,color] for k,motion,color in [('physical','slash','#e0cba6'),('ballistic','arrow','#e2c482'),('slashing','slash','#d8b8a2'),('piercing','arrow','#d9ba84'),('blunt','sparks','#cfc4b0'),('fire','flame','#df9a62'),('silver','rays','#b4d4d8'),('holy','rays','#efe0b0'),('unholy','shadow','#b282cb'),('spectral','vortex','#92c5d6'),('curse','arcane','#b292bc'),('rift','vortex','#a6a4d5'),('toxic','toxin','#9eb88c'),('healing','heal','#a1c99b'),('barrier','guard','#9db8c3'),('summon','portal','#b8c5d8')]})
theme.update(worldtheme)
terms=[('WORLD',"DEAD MAN'S FRONTIER","DEAD MAN'S FRONTIER"),('PERSONAL NETWORK // OFFLINE','FRONTIER NETWORK // OFFLINE','GRENZLANDNETZ // OFFLINE'),('Headquarters','Hideout','Versteck'),('YOUR HEADQUARTERS /','YOUR HIDEOUT /','DEIN VERSTECK /'),('Your city. Your people. Your destiny.','Beyond the last horizon.','Jenseits des letzten Horizonts.'),('Recruit','Recruitment Office','Anwerbebüro'),('Recruitment','Recruitment Office','Anwerbebüro'),('Recruits','Frontier Residents','Grenzlandbewohner'),('Roster','The Ledger','Das Register'),('Your recruits','Your frontier residents','Deine Grenzlandbewohner'),('Select recruits','Select residents','Bewohner wählen'),('Campaign','The Hollow Territories','Die Hollow Territories'),('Arena','The Showdown','Die Konfrontation'),('Factions','Frontier Allegiances','Grenzlandfraktionen'),('Faction','Species Lineage','Spezieslinie'),('Faction reputation','Allegiance Standing','Fraktionsansehen'),('Faction bonus','Allegiance Cohesion','Fraktionszusammenhalt'),('Faction shop','Allegiance Exchange','Fraktionshandel'),('Faction credits','Allegiance Marks','Fraktionsmarken'),('Faction contracts','Allegiance Contracts','Fraktionsaufträge'),('Faction emblems','Lineage Emblems','Abstammungssymbole'),('All factions','All lineages','Alle Abstammungen'),('Compatible factions','Compatible lineages','Kompatible Abstammungen'),('Inventory','Frontier Inventory','Grenzlandinventar'),('Equipment','Frontier Equipment','Grenzlandausrüstung'),('Training','Frontier Training','Grenzlandtraining'),('Training arena','Frontier Practice','Grenzlandübung'),('Expeditions','Trail Expeditions','Pfadexpeditionen'),('Tower','The Endless Night','Die endlose Nacht'),('Endgame Tower','The Endless Night','Die endlose Nacht'),('Workshop','Gunsmith & Relics','Waffenschmied & Relikte'),('Crafting','Relic Workshop','Reliktwerkstatt'),('Mastery','Infamous Deeds','Berüchtigte Taten'),('Talent trees','Frontier Specializations','Grenzlandspezialisierungen'),('Talents','Specializations','Spezialisierungen'),('PERSONNEL DOSSIER','FRONTIER DOSSIER','GRENZLANDAKTE'),('Collection','Collection Gallery','Sammlungsgalerie'),('Bestiary','Book of the Unnatural','Buch des Unnatürlichen'),('Supernatural traits','Inherited Morphology','Vererbte Morphologie'),('Manifestation','Manifestation','Erscheinungsform'),('Black Market','Dustborn Exchange','Staubgeborenenbörse'),('Quartermaster','Supply Steward','Vorratsverwalter'),('Dungeons','Haunted Locations','Heimgesuchte Orte'),('Raids','Frontier Calamities','Grenzlandkatastrophen'),('Contracts','Bounty Board','Kopfgeldtafel'),('Achievements','Frontier Legends','Grenzlandlegenden'),('Tokens','Recruitment Marks','Anwerbemarken'),('Species','Species','Spezies'),('Subspecies','Manifestation Variant','Erscheinungsvariante'),('Affiliation','Affiliation','Fraktion')]
terminology={'en':{k:v for k,v,_ in terms},'de':{k:g for k,_,g in terms}}
for _,en,g in terms:tr(en,g)
out('config/theme.json',{'theme':theme,'terminology':terminology})
generation=OUT/'content/generation.json'
if generation.exists():
 gen=json.loads(generation.read_text());shared=gen.setdefault('shared_assets',{})
 for sc in worldtheme.get('scenes',{}):
  if (OUT/'assets'/f'{sc}.svg').exists():shared['generic:'+sc]=f'{sc}.svg'
 for id,*_ in GOV:
  for fn in (f'affiliation_{id}.svg',f'faction_{id}.svg'):
   if (OUT/'assets'/fn).exists():shared['group:affiliation:'+id]=fn;break
 out('content/generation.json',gen)
de.update(maybe('de.json'))
for en,g in [('Stranger','Fremder'),('Contact','Kontakt'),('Acquaintance','Bekannter'),('Trusted','Vertraut'),('Recognized','Anerkannt'),('Legend','Legende'),('Frontier Supply Cache','Grenzlandvorräte'),('Book of the Unnatural','Buch des Unnatürlichen')]:tr(en,g)
out('locales/de.json',de);out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json');manifest.update(id='dead-mans-frontier',name="Dead Man's Frontier",version='1.0.0',engine_versions=['1.10.x'],description='Explore the original Hollow Territories in a fictional supernatural Gothic Western RPG.',long_description='12 independent species and allegiances, 72 visually distinct forms, 26 professions, 550 abstract game skills, tactical duels, pacts, cursed relics and temporal states.',genre='Weird Western / Supernatural Horror')
for k in ('awakening','hazards','settlement','identity_rules'):manifest['content'].pop(k,None)
manifest['content'].update(frontier_systems='content/frontier_systems.json',compendium='content/compendium.json',chronicle='content/chronicle.json')
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x not in ('identity','settlement','hazards','awakening')]+['duels','time_states','frontier_systems','pacts','compendium','chronicle','battle_resources','summoning']))
out('manifest.json',manifest)
print(f"Frontier finalized: {len(profiles)} species, {sum(len(p['subtypes']) for p in profiles.values())} variants, {len(classes)} classes, {len(ability_defs)} skills, {len(status_defs)} statuses, {len(TREES)} talent trees, {len(de)} German entries")

# Reproduce five-language display dictionaries after core generation.
import runpy
runpy.run_path(str(ROOT/'scripts/localize_frontier.py'))
