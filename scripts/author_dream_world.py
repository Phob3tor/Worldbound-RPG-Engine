"""Author the Dreaming's deterministic story/encounter catalogs (no inference)."""
from pathlib import Path
import copy,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'modules/the-dreaming'; C=P/'content'
FR=ROOT/'modules/dead-mans-frontier/content'
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
def read(n):return json.loads((C/(n+'.json')).read_text())
def wr(n,d):(C/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def base(n):return json.loads((FR/(n+'.json')).read_text())
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
langs=['en','de','fr','es','it']
loc={l:{} for l in langs}
def tr(row):
 for l,x in zip(langs,row):loc[l][row[0]]=x
 return row[0]
# Each place introduces a different contradiction and associated bounded rule.
REGIONS=[
('lucid_gardens','The Lucid Gardens','Gärten der Luzidität','Les Jardins lucides','Los Jardines lúcidos','I Giardini lucidi','Paths grow into branches; the Order teaches that choosing a path need not erase the others.','world_is_watching','#8bb7a7'),
('endless_hallway','The Endless Hallway','Der endlose Korridor','Le Couloir sans fin','El Pasillo infinito','Il Corridoio infinito','Doors slide between identical walls; a handwritten number is more reliable than distance.','nothing_stays_same','#8b81ba'),
('forgotten_city','The Forgotten City','Die vergessene Stadt','La Cité oubliée','La Ciudad olvidada','La Città dimenticata','An empty tram once carried the names now falling from rain-soaked signs.','familiar_faces','#899cb8'),
('inverted_sea','The Inverted Sea','Das umgekehrte Meer','La Mer inversée','El Mar invertido','Il Mare rovesciato','An ocean hangs over the sky and its tides pull reflections, not boats.','gravity_is_gone','#668eae'),
('clockless_district','The Clockless District','Das Viertel ohne Uhren','Le Quartier sans horloges','El Barrio sin relojes','Il Quartiere senza orologi','Yesterday and tomorrow share one railway platform, but arrivals must still take turns.','time_has_no_meaning','#a38dbe'),
('childhood_echo','The Childhood Echo','Das Echo der Kindheit','L’Écho de l’enfance','El Eco de la infancia','L’Eco dell’infanzia','Warm invented memories shelter companions whose original dreamers have disappeared.','familiar_faces','#dab4a4'),
('midnight_carnival','The Midnight Carnival','Der Mitternachtsjahrmarkt','La Fête foraine de minuit','La Feria de medianoche','Il Luna park di mezzanotte','The sign says the carnival closed yesterday, yet bells call to an audience that has not arrived.','everything_echoes','#ca8bb0'),
('silent_school','The Silent School','Die stille Schule','L’École silencieuse','La Escuela silenciosa','La Scuola silenziosa','Every classroom remembers a different lesson; the chalk cannot make a sound.','silent_world','#8a9cab'),
('floating_isles','The Floating Isles','Die schwebenden Inseln','Les Îles flottantes','Las Islas flotantes','Le Isole fluttuanti','Fragments of gardens and houses drift over a silver expanse; there is no fixed floor.','there_is_no_ground','#86b2c5'),
('mirror_kingdom','The Mirror Kingdom','Das Spiegelkönigreich','Le Royaume des miroirs','El Reino de los espejos','Il Regno degli specchi','Reflections keep their own accounts and refuse to be treated as copies.','everything_echoes','#8eb0bf'),
('pale_forest','The Pale Forest','Der blasse Wald','La Forêt pâle','El Bosque pálido','La Foresta pallida','Pale trees preserve names in their shade, illuminating absence without assigning blame.','shadows_move_first','#93a7a5'),
('impossible_library','The Impossible Library','Die unmögliche Bibliothek','La Bibliothèque impossible','La Biblioteca imposible','La Biblioteca impossibile','Every volume opens onto a different reality; a full stop is a gate, not a conclusion.','words_become_reality','#c2ad93'),
('house_without_end','The House Without End','Das Haus ohne Ende','La Maison sans fin','La Casa sin fin','La Casa senza fine','A familiar entrance leads to a different kitchen each morning; every room is larger inside.','nothing_stays_same','#ac8ca8'),
('fractured_horizon','The Fractured Horizon','Der zerbrochene Horizont','L’Horizon fracturé','El Horizonte fracturado','L’Orizzonte fratturato','Several skies disagree over where the paths meet; tender warnings precede each shift.','something_feels_wrong','#b296ca'),
('nightmare_depths','The Nightmare Depths','Die Tiefen des Albtraums','Les Profondeurs cauchemardesques','Las Profundidades de pesadilla','Le Profondità dell’incubo','Fears take theatrical shapes and negotiate territory; not every frightening creature is an enemy.','shadows_move_first','#8875a4'),
('threshold','The Threshold','Die Schwelle','Le Seuil','El Umbral','La Soglia','At the edge of waking, one last door leads to more than a single possible morning.','it_was_only_a_dream','#d3c3a5'),
('endless_staircase','The Endless Staircase','Die endlose Treppe','L’Escalier sans fin','La Escalera infinita','La Scala infinita','Each landing carries a different floor number, and the next step always feels familiar.','time_has_no_meaning','#8d99b9'),
('empty_hotel','The Empty Hotel','Das leere Hotel','L’Hôtel vide','El Hotel vacío','L’Hotel vuoto','An empty reception desk protects letters to guests who never stayed.','silent_world','#bc9a9e'),
('destinationless_train','The Train Without a Destination','Der Zug ohne Ziel','Le Train sans destination','El Tren sin destino','Il Treno senza destinazione','A quiet train is moving through its own window, and the conductor has a circular timetable.','gravity_is_gone','#82a8bb'),
('mirror_rooms','The Rooms Behind the Mirror','Die Räume hinter dem Spiegel','Les Pièces derrière le miroir','Las Habitaciones tras el espejo','Le Stanze dietro lo specchio','Mirrored doors lead to a room in which each reflection chose a different life.','everything_echoes','#9cacc6'),
('forgotten_names_forest','The Forest of Forgotten Names','Der Wald vergessener Namen','La Forêt des noms oubliés','El Bosque de nombres olvidados','La Foresta dei nomi dimenticati','A forest of loose letters and soft voices will return a lost name without asking where it came from.','shadows_move_first','#90aaad'),
('silent_playground','The Silent Playground','Der stille Spielplatz','L’Aire de jeux silencieuse','El Parque de juegos silencioso','Il Parco giochi silenzioso','Swings move without wind under a sunset that has stayed for years.','familiar_faces','#dfb5ba'),
('unwritten_books','The Library of Unwritten Books','Die Bibliothek ungeschriebener Bücher','La Bibliothèque des livres non écrits','La Biblioteca de libros no escritos','La Biblioteca dei libri non scritti','Blank pages preserve stories whose authors chose not to name them yet.','words_become_reality','#baa58d'),
('false_awakening_house','The House of False Awakenings','Das Haus falschen Erwachens','La Maison des faux réveils','La Casa de los falsos despertares','La Casa dei falsi risvegli','A sequence of familiar bedrooms disguises the last threshold. Each return is visibly announced and bounded.','it_was_only_a_dream','#8d81b0'),
]
REG={r[0]:dict(id=r[0],name=tr(r[1:6]),description=r[6],rule=r[7],color=r[8]) for r in REGIONS}
# Each mission: title, native German title, regional scene, plot beat, optional encounter condition.
CHAPTERS=[
('something_feels_different','Something Feels Different','Etwas fühlt sich anders an','Quelque chose a changé','Algo se siente diferente','Qualcosa è diverso','A dreamwalker discovers a familiar garden behaving strangely, and follows a request to preserve its impossible paths.',[
('Morning Without a Sun','Morgen ohne Sonne','lucid_gardens','A path blooms backwards. Lantern Bearer Aster asks for help understanding the first contradiction.'),
('The Wrong Door','Die falsche Tür','endless_hallway','A familiar green gate leads to a hallway, rather than back home. Convince its careful wardens that you belong.'),
('An Empty Desk','Ein leerer Schreibtisch','silent_school','A message from the Memory Keepers waits on a desk no one recognises. Protect its carrier.','protect'),
('The Second Morning','Der zweite Morgen','childhood_echo','A kind imaginary companion remembers your arrival twice. Listen to the incompatible accounts.'),
('The Garden at Night','Der Garten bei Nacht','lucid_gardens','The Order asks the Garden Keeper to demonstrate its defenses before entrusting you with a broken compass.')]),
('house_without_end','The House Without End','Das Haus ohne Ende','La Maison sans fin','La Casa sin fin','La Casa senza fine','The compass points indoors: a changing home protects the first of several reality anchors.',[
('The Welcome Mat','Die Fußmatte','house_without_end','An unsigned invitation appears under a welcome mat. The inhabitants object to its claim of ownership.'),
('A Room Behind the Roof','Ein Raum hinter dem Dach','house_without_end','An impossible upper floor contains a missing wall. Steady the first ally while the room rotates.','protect'),
('The Stair That Descends Up','Die Treppe, die aufwärts hinabführt','endless_staircase','A looping stair challenges you to reach a landing without mistaking repetition for progress.'),
('Tea for Nobody','Tee für Niemanden','empty_hotel','A hotel guest who never checked in asks you to earn the support of a solitary host.','duel'),
('The Locked Pantry','Die verschlossene Speisekammer','house_without_end','A pantry contains the first reality anchor. The caretaker will share it if the team respects the room’s defenses.')]),
('strangers_we_remember','Strangers We Remember','Fremde, an die wir uns erinnern','Des inconnus dont on se souvient','Extraños que recordamos','Sconosciuti che ricordiamo','The Memory Keepers and the Forgotten Ones disagree about whether recovered memories should be returned.',[
('The Unsent Letter','Der ungesandte Brief','childhood_echo','A letter is addressed to someone who has never existed. Learn why it matters to an imaginary companion.'),
('The Name on the Swing','Der Name auf der Schaukel','silent_playground','A playground remembers a visitor differently from a nearby apparition. No account is automatically the original.'),
('A Lesson Left Behind','Eine zurückgelassene Lektion','silent_school','A stubborn echo guards a blackboard of clues; keep its messenger present until the lesson ends.','protect'),
('The Trees Remember','Die Bäume erinnern sich','pale_forest','The trees hold several contradictory names. Challenge a guardian to learn how it preserves them.'),
('The Name We Keep','Der Name, den wir behalten','forgotten_names_forest','Recover the second anchor without erasing any of the competing records.')]),
('beyond_inverted_sea','Beyond the Inverted Sea','Jenseits des umgekehrten Meeres','Au-delà de la mer inversée','Más allá del mar invertido','Oltre il mare rovesciato','An architect believes the two anchors can repair the hanging sea. An independent crew doubts the cost.',[
('The Tide Above','Die Flut über uns','inverted_sea','An upturned tidal chart points to an impossible shoreline. Cross it with the harbor wardens.'),
('An Island Untethered','Eine losgelöste Insel','floating_isles','A floating garden carries refugees whose home has slipped out of view. Help defend the crossing.','protect'),
('The Window in the Water','Das Fenster im Wasser','inverted_sea','A reflection of the missing island appears in the sea. Its custodian will not surrender the crossing without a contest.'),
('The Circular Ticket','Die kreisförmige Fahrkarte','destinationless_train','A conductor asks you to board a train whose departure is also its arrival. Survive its changing pace.','survive'),
('The Ocean That Hears','Der Ozean, der hört','inverted_sea','The third anchor hums from the inverted seabed. The Sleeper’s emissary offers a negotiated contest.')]),
('city_forgot_name','The City That Forgot Its Name','Die Stadt, die ihren Namen vergaß','La Ville qui oublia son nom','La Ciudad que olvidó su nombre','La Città che dimenticò il nome','The city’s residents disagree over whether remembering its name would preserve or constrain them.',[
('The Tram With No Number','Die Straßenbahn ohne Nummer','forgotten_city','The tram keeps running after the route has fallen from its sign. Collect a missing record from its guard.'),
('A Monument to Tomorrow','Ein Denkmal für morgen','forgotten_city','The Forgotten Ones and Architects propose different names for an incomplete monument. Hear both by facing their delegates.'),
('A Minute of Rain','Eine Minute Regen','clockless_district','A broken clock holds the same minute of rain. Carry the witness through a short bounded encounter.','survive'),
('Yesterday Is Closed','Gestern ist geschlossen','clockless_district','The station opens yesterday and closes tomorrow; a patient Time Drifter safeguards the alternate timetable.'),
('An Unnamed Square','Ein namenloser Platz','forgotten_city','The city’s fourth anchor has no name. Its guardian permits a trial rather than a permanent renaming.')]),
('thousand_doors','A Thousand Doors','Tausend Türen','Mille portes','Mil puertas','Mille porte','The anchors reveal that the instability follows a pattern of narrative choices rather than a single villain.',[
('Door Number None','Tür Nummer Keine','endless_hallway','The hallway displays a new number that was never written. Seek its owner.'),
('A Key That Opens Itself','Ein Schlüssel, der sich selbst öffnet','impossible_library','A key appears in an unfinished story. Its librarian offers a trial of symbolic links.'),
('Blank Spine','Leerer Buchrücken','unwritten_books','The missing title belongs to a dream still being imagined. Avoid erasing its unchosen possibilities.'),
('The Door Was an Echo','Die Tür war ein Echo','house_without_end','The previous doorway repeats, but now the clues disagree. Keep the first ally active as the walls change.','protect'),
('The Fifth Anchor','Der fünfte Anker','impossible_library','A nameless Architect shares the fifth anchor after determining that the dreamwalker recognises stories without authors.')]),
('carnival_at_midnight','The Carnival at Midnight','Der Jahrmarkt um Mitternacht','La Fête foraine à minuit','La Feria a medianoche','Il Luna park a mezzanotte','The Nightmare Court stages an open gathering, hoping to keep the approaching collapse from being blamed on frightening creatures.',[
('The Last Admission','Der letzte Eintritt','midnight_carnival','A ticket booth dispenses invitations to both feared and cherished beings. Prove you can accept a fair contest.'),
('The Quiet Carousel','Das stille Karussell','midnight_carnival','The carousel is turning but its music has stopped. Recover the missing refrain from a shadow troupe.'),
('A Mask for a Friend','Eine Maske für einen Freund','midnight_carnival','A companion fears being recognised as an illusion. Keep their messenger active throughout the trial.','protect'),
('Shadows in the Big Top','Schatten im Zirkuszelt','nightmare_depths','The Court’s challenging performance is frightening by design; meet its lead performer fairly.','duel'),
('The Bell After Midnight','Die Glocke nach Mitternacht','midnight_carnival','A bell opens a passage to an alternate carnival. The Court will guard this sixth anchor on its own terms.')]),
('mirror_of_yesterday','In the Mirror of Yesterday','Im Spiegel von gestern','Dans le miroir d’hier','En el espejo de ayer','Nello specchio di ieri','The Mirror Assembly claims the anchors have only repaired one possible reality, leaving many reflections unstable.',[
('The Other Window','Das andere Fenster','mirror_kingdom','A mirror shows an island where the sea never inverted. Its resident challenges your account of the previous chapters.'),
('A Room with Two Histories','Ein Raum mit zwei Geschichten','mirror_rooms','Two reflections share a hallway yet disagree about which door arrived first.'),
('No Original','Kein Original','mirror_kingdom','A reflection wants to keep its own identity without borrowing the dreamwalker’s. Defend the dialogue from interference.','protect'),
('The Forgotten Reflection','Die vergessene Spiegelung','mirror_rooms','An isolated reflection tests whether you can return its memories without replacing them.'),
('A Mirror Unbroken','Ein unzerbrochener Spiegel','mirror_kingdom','The seventh anchor becomes stable when several versions of the same memory are allowed to coexist.')]),
('dream_within_dream','Dream Within a Dream','Traum im Traum','Un rêve dans un rêve','Un sueño dentro de un sueño','Un sogno in un sogno','Reality begins to break into visible layers. No layer can be held forever by force alone.',[
('The Seam in the Sky','Die Naht im Himmel','fractured_horizon','A seam splits the sky into three possible mornings. The party must weather the first visible shift.','survive'),
('The Bedroom Twice','Das Schlafzimmer zweimal','false_awakening_house','A false awakening brings the team into a second room. An announced final return remains part of the encounter.'),
('The Kindly Nightmare','Der freundliche Albtraum','nightmare_depths','A guardian whose appearance frightens others refuses to abandon the shared sanctuary. Meet them in a formal contest.','duel'),
('A City in the Ceiling','Eine Stadt an der Decke','fractured_horizon','A city of divergent memories begins to drift away; protect the courier holding the eighth anchor.','protect'),
('The First False Ending','Das erste falsche Ende','false_awakening_house','One more awakening tests whether the party can carry a stable memory across the last visible layer.')]),
('world_beyond_waking','The World Beyond Waking','Die Welt jenseits des Erwachens','Le Monde au-delà du réveil','El Mundo más allá del despertar','Il Mondo oltre il risveglio','The anchors have made the instability legible, not obedient. Several communities negotiate a way to share the Threshold.',[
('The Quiet Invitation','Die stille Einladung','threshold','Approach the final gathering. The Stillness requests refuge without turning stability into a universal law.'),
('The Unwritten Petition','Die ungeschriebene Bitte','impossible_library','The Unwritten reject a single permanent ending; earn their acceptance of a provisional record.'),
('The Nightmare’s Promise','Das Versprechen des Albtraums','nightmare_depths','The Court promises to guard unsettling dreams as well as pleasant ones. Hold the crossing for their delegates.','survive'),
('A World That Can Change','Eine Welt, die sich verändern kann','fractured_horizon','The Architects surrender their claim of sole authorship. Guard the final anchor through one last meaningful shift.','protect'),
('One More Morning','Noch ein Morgen','threshold','The last threshold permits many possible mornings. Complete the bounded trial, then leave the path open to all dreamers.')]),
]
# Localised mission titles; extended narrative has readable English fallback.
MISSION_TITLES=[
("Matin sans soleil","Mañana sin sol","Mattina senza sole"),
("La mauvaise porte","La puerta equivocada","La porta sbagliata"),
("Un bureau vide","Un escritorio vacío","Una scrivania vuota"),
("Le deuxième matin","La segunda mañana","Il secondo mattino"),
("Le jardin de nuit","El jardín de noche","Il giardino di notte"),
("Le paillasson","El felpudo","Lo zerbino"),
("Une pièce derrière le toit","Una habitación detrás del techo","Una stanza dietro il tetto"),
("L’escalier qui descend en montant","La escalera que baja al subir","La scala che scende salendo"),
("Du thé pour personne","Té para nadie","Tè per nessuno"),
("Le garde-manger verrouillé","La despensa cerrada","La dispensa chiusa"),
("La lettre jamais envoyée","La carta sin enviar","La lettera mai spedita"),
("Le nom sur la balançoire","El nombre en el columpio","Il nome sull’altalena"),
("La leçon oubliée","La lección olvidada","La lezione dimenticata"),
("Les arbres se souviennent","Los árboles recuerdan","Gli alberi ricordano"),
("Le nom que nous gardons","El nombre que conservamos","Il nome che custodiamo"),
("La marée au-dessus","La marea de arriba","La marea sopra di noi"),
("Une île détachée","Una isla desprendida","Un’isola alla deriva"),
("La fenêtre dans l’eau","La ventana en el agua","La finestra nell’acqua"),
("Le billet circulaire","El billete circular","Il biglietto circolare"),
("L’océan qui écoute","El océano que escucha","L’oceano che ascolta"),
("Le tramway sans numéro","El tranvía sin número","Il tram senza numero"),
("Un monument à demain","Un monumento al mañana","Un monumento al domani"),
("Une minute de pluie","Un minuto de lluvia","Un minuto di pioggia"),
("Hier est fermé","Ayer está cerrado","Ieri è chiuso"),
("Une place sans nom","Una plaza sin nombre","Una piazza senza nome"),
("Porte numéro aucune","Puerta número ninguna","Porta numero nessuna"),
("Une clé qui s’ouvre elle-même","Una llave que se abre a sí misma","Una chiave che apre se stessa"),
("Dos vierge","Lomo en blanco","Dorso in bianco"),
("La porte était un écho","La puerta era un eco","La porta era un’eco"),
("La cinquième ancre","La quinta ancla","La quinta ancora"),
("La dernière entrée","La última entrada","L’ultimo ingresso"),
("Le carrousel silencieux","El carrusel silencioso","La giostra silenziosa"),
("Un masque pour un ami","Una máscara para un amigo","Una maschera per un amico"),
("Des ombres sous le chapiteau","Sombras en la carpa","Ombre sotto il tendone"),
("La cloche après minuit","La campana tras medianoche","La campana dopo mezzanotte"),
("L’autre fenêtre","La otra ventana","L’altra finestra"),
("Une pièce, deux histoires","Una habitación, dos historias","Una stanza, due storie"),
("Pas d’original","Sin original","Nessun originale"),
("Le reflet oublié","El reflejo olvidado","Il riflesso dimenticato"),
("Un miroir intact","Un espejo intacto","Uno specchio intatto"),
("La couture dans le ciel","La costura del cielo","La cucitura del cielo"),
("Deux fois la chambre","El dormitorio dos veces","Due volte la camera"),
("Le cauchemar bienveillant","La pesadilla bondadosa","L’incubo gentile"),
("Une ville au plafond","Una ciudad en el techo","Una città sul soffitto"),
("La première fausse fin","El primer final falso","Il primo falso finale"),
("L’invitation silencieuse","La invitación silenciosa","L’invito silenzioso"),
("La pétition non écrite","La petición no escrita","La petizione non scritta"),
("La promesse du cauchemar","La promesa de la pesadilla","La promessa dell’incubo"),
("Un monde qui peut changer","Un mundo que puede cambiar","Un mondo che può cambiare"),
("Encore un matin","Una mañana más","Ancora un mattino"),
]
DUNGEONS=[
('endless_staircase','The Landing Keeper','dreamwalkers','time_drifter','architects','A patient guide repeats a landing until the team has mastered the timing.',('drain','shield','strike')),
('empty_hotel','The Receptionist of Elsewhere','faceless','silent_observer','forgotten_ones','A faceless receptionist protects unopened letters, silences interruptions and purges the farewell illusion.',('debuff','purge','repair')),
('destinationless_train','The Conductor of Yesterday','memory_echoes','somnambulist','somnambulists','A spectral conductor tests whether a team can stay steady when the timetable leaps.',('resource_drain','pulse','strike')),
('mirror_rooms','The Other Guest','mirrorborn','mirror_duelist','mirror_assembly','A reflection demands an independent name, answering aggression with a defensive mirror.',('shield','feedback','purge')),
('forgotten_names_forest','The Letter-Fold Warden','paperfolk','memory_keeper','memory_keepers','A folding paper sentinel shelters forgotten names and challenges the ward’s strength.',('repair','pulse_debuff','strike')),
('silent_playground','The Keeper of Empty Swings','imaginary_beings','imaginary_companion','imaginary_collective','A kindly invented adult guardian checks whether companions care for each other in a silent playground.',('shield','repair','debuff')),
('unwritten_books','Index Without an Author','living_symbols','symbolist','unwritten','A geometric catalogue arranges unrealised stories and resists attempts to declare one the only possible ending.',('resource_drain','purge','pulse')),
('false_awakening_house','The Keeper of the Second Bedroom','porcelain_souls','threshold_guardian','stillness','A porcelain custodian demonstrates that a quiet bedroom can open onto another dream.',('shield','resource_drain','pulse_debuff')),
]
RAID_BOSSES=[
('faceless_king','The Faceless King','mirror_kingdom','faceless','threshold_guardian','stillness','The king wants recognition without having to display an ordinary face. Defenses, silence and a final purge test the party’s focus.',('shield','debuff','purge','strike')),
('last_nightmare','The Last Nightmare','nightmare_depths','nightmares','nightmare_weaver','nightmare_court','An ancient fear refuses to be abandoned at the edge of waking. Its pressure gradually yields to a precise counterattack.',('pulse_debuff','strike','resource_drain','pulse')),
('nameless_architect','The Architect Without a Name','floating_isles','fractured','lucid_architect','architects','A fragmented designer wields shifting geometric barriers but has no single claim to the dream.',('shield','resource_drain','repair','pulse')),
('forgotten_reflection','The Forgotten Reflection','mirror_rooms','mirrorborn','mirror_duelist','mirror_assembly','The reflection refuses to mirror another being’s identity. It punishes impatience, sheds effects, and changes shape.',('feedback','purge','shield','strike')),
('sleeper_beneath_sea','The Sleeper Beneath the Sea','inverted_sea','cloudborn','dream_shepherd','somnambulists','A cloud-entity below an inverted sea has learned to ride the silence of the tides.',('pulse','repair','drain','pulse_debuff')),
('infinite_childlike_shadow','The Infinite Childlike Shadow','childhood_echo','shadowfolk','shadow_hunter','imaginary_collective','An abstract, ageless shadow repeats a gentle invented story; its protective gloom evolves when challenged.',('debuff','shield','feedback','resource_drain')),
('dream_that_dreams','The Dream That Dreams Itself','fractured_horizon','astral_forms','reality_sculptor','paradox','A shifting astral landscape has taken on its own awareness as a geometric entity. Its phases test alternate approaches.',('resource_drain','pulse_debuff','repair','strike')),
('unfinished_ending','The Unfinished Ending','threshold','living_symbols','awakener','unwritten','A living punctuation mark refuses a final sentence. The collective chooses transition rather than conquest.',('purge','feedback','drain','pulse_debuff')),
]
# Prefer a thematic class and faction, but always use a legal authored pairing.
PREF=[
('dreamwalkers','dreamwalker'),('memory_echoes','memory_keeper'),('imaginary_beings','imaginary_companion'),
('shadowfolk','shadow_hunter'),('mirrorborn','mirror_duelist'),('emotionals','emotional_conduit'),
('faceless','silent_observer'),('sketchborn','illusionist'),('porcelain_souls','reality_anchor'),
('cloudborn','dream_shepherd'),('fractured','fragmented_warrior'),('paperfolk','symbolist'),
('astral_forms','lucid_healer'),('living_symbols','symbolist'),('dream_chimeras','nightmare_guardian'),('nightmares','nightmare_weaver')]
NAMES=[
['The Keeper of Petals','Aster Reverie','The Uncounted Gardener','Oriel Dusk'],
['The Third Doorkeeper','The Number Without a Room','Nobody at the Far End','Ariadne Hollow'],
['The Last Passenger','The Tram’s Empty Seat','Mina Nevermorning','The Clerk of Yesterday'],
['The Ribbon of Tide','The Water Above Us','Neris Glass','The Quiet Sail'],
['The Hour After Noon','The Watch Without Hands','Vale Pendulum','The Clock’s Listener'],
['The Friend in the Photograph','The Last Summer','Ellis Refrain','A Song Remembered'],
['The Bell at Closure','The Mask That Waits','Sable Reverie','The Unseen Ticket Seller'],
['The Last Lesson','The Chalk Listener','The Corridor Monitor','The Unanswered Roll'],
['The Gardener Above','A Piece of the Island','Aster Skyline','The Umbrella Without Rain'],
['The Second Reflection','Mnemosyne Glass','The Mirror of Yesterday','The Glass Witness'],
['The Pale Lantern','The Root of a Name','Evelyn Nevermore','A Quiet Branch'],
['The Book Without a Spine','The Index of Elsewhere','Echo-17','The Reader Who Waits'],
['The Woman Behind the Door','The Last Place at the Table','The Unfinished Wallpaper','The Window in the Roof'],
['The Seam Keeper','One More Morning','A Broken Horizon','The Quiet Fragment'],
['The Kind Stranger','The Empty Theatre','The Long Shadow','The Keeper of Small Fears'],
['The Silent Pianist','The Gate of Returning','Aster Hollow','The Witness of Dawn'],
]
AFF=['lucid_order','somnambulists','memory_keepers','architects','nightmare_court','imaginary_collective','forgotten_ones','mirror_assembly','stillness','paradox','lantern_bearers','unwritten']
def load_pack():
 data={}
 for n in ('classes','species','factions','groupings','compatibility','anatomy','rarity','status_effects','combat_resources','gear_rules'):
  if (C/(n+'.json')).exists():data[n]=read(n)
 return data
def make_identity(data,species,preferred,aff,index=0):
 profiles=data['species']; p=profiles[species]
 ts=p['subtypes']; groups={'affiliation':aff}
 ordered=ts[index%len(ts):]+ts[:index%len(ts)]
 for preferred_only in [True,False]:
  for t in ordered:
   allowed=candidates(species,t['id'],data=data,groups=groups)
   if not allowed or preferred_only and preferred not in allowed:continue
   cl=preferred if preferred in allowed else sorted(allowed)[index%len(allowed)]
   forms=t['forms'];v=forms[(index//len(ts))%len(forms)]['value']
   return dict(faction_id=species,archetype=cl,subtype=t['id'],form=v,groups=groups,gender=['female','male','nonbinary','female','male'][index%5])
 raise ValueError(f'No eligible class: {species} {preferred} {aff}')
def hint(data,idn,n,description):
 p=data['species'][idn['faction_id']];t=next(t for t in p['subtypes'] if t['id']==idn['subtype'])
 parts=[p.get('portrait_hint',''),t.get('portrait_hint',''),idn['form'],description,n]
 return '; '.join(x for x in parts if x)+'. Cinematic surrealism, original fictional dream entity, sharply distinct preassigned anatomy, no graphic violence.'+(' No ordinary human face or costume unless explicitly part of the preassigned form.' if t.get('anatomy_id')!='humanoid' else '')
def boss_phases(ops,theme,ix):
 names={'shield':('Rearranged walls','Barrier builds worth a bounded fraction of maximum HP. Use sustained damage.'),'repair':('Remembered coherence','A bounded fraction of HP returns. Prepare focused damage.'),'strike':('The impossible step','A focused dream strike reaches one vulnerable target. Guard that character.'),'pulse':('The ringing horizon','A bounded area pulse reaches all challengers. Keep the party ready.'),'feedback':('An answering reflection','Feedback strikes the source of the challenge. Reinforce the most exposed ally.'),'pulse_debuff':('A changing contradiction','A pulse introduces a brief negative status. Prepare recovery and cleansing.'),'resource_drain':('Clarity takes its leave','A small amount of Lucidity is drained. Save enough for the next turn.'),'debuff':('A veil descends','A brief status interrupts challengers. Prepare dispel or resistance.'),'purge':('The reflection chooses','The boss clears negative effects. Do not rely on one persistent status.'),'drain':('A minute misplaced','A few action points are taken. Reserve cheaper actions.')}
 rows=[]
 for j,op in enumerate(ops):
  name,desc=names[op]
  p=dict(name=name,description=desc,telegraph=desc,threshold=[1,.72,.44,.22][j] if len(ops)==4 else [1,.62,.28][j],mechanic=op,
    power=2 if op=='resource_drain' else 1 if op in ('drain','purge','debuff') else .09 if op=='shield' else .05 if op=='repair' else .07,defense=round(1.09-.055*j,2),attack=round(.98+.045*j,2),initiative=round(1+.02*j,2),theme=theme)
  if op in ('strike','pulse','feedback','pulse_debuff'):p['damage_type']=theme
  if op in ('debuff','pulse_debuff'):p['status']=['illusion','weakened','slowed','nightmare_mark','fragmented','blinded','feared','exposed'][ix%8]
  if op=='resource_drain':p['resource']='lucidity'
  if op=='shield':p['entry_shield']=.06
  rows.append(p)
 return rows
def bosses(data):
 out=[]
 for j, (scene,title,sp,cl,aff,description,ops) in enumerate(DUNGEONS):
  out.append(create_boss(data,'dungeon_'+scene,title,scene,sp,cl,aff,description,ops,j,False))
 for j,(id,title,scene,sp,cl,aff,description,ops) in enumerate(RAID_BOSSES):
  out.append(create_boss(data,'boss_'+id,title,scene,sp,cl,aff,description,ops,8+j,True))
 return out
def create_boss(data,id,title,scene,sp,cl,aff,description,ops,j,raid):
 ident=make_identity(data,sp,cl,aff,j)
 s2,c2=PREF[(j+3)%16]; mini=make_identity(data,s2,c2,AFF[(j+7)%12],j+2)
 rank=min(6,2+j//3); cap=data['rarity'][rank-1]['max_level']
 level=min(cap,6+j*5)
 theme=['dream','memory','paradox','reflection','symbolic','emotion','astral','shadow','physical','nightmare','dream','reflection','astral','shadow','paradox','symbolic'][j]
 return dict(id=id,name=title,description=description,background=scene,color=REG[scene]['color'],**ident,
   **{'minion_'+k:v for k,v in mini.items()},rank=rank,level=level,hp_factor=round((1.45 if not raid else 1.77)+(j%4)*.06,2),attack_factor=round(.9+(j%4)*.025,2),
   portrait_hint=hint(data,ident,title,description),set_id=id+'_set',set_name=title.removeprefix('The ')+' Relics',resistances={theme:.13,'physical' if theme!='physical' else 'dream':-.08},phases=boss_phases(ops,theme,j))
def campaign(data,boss_defs):
 out=[];seq=0
 for ci,(id,en,de,fr,es,it,story,missions) in enumerate(CHAPTERS):
  ch=dict(id=id,name=tr((en,de,fr,es,it)),story=story,background=missions[0][2],color=REG[missions[0][2]]['color'],missions=[])
  for mi,m in enumerate(missions):
   title,de_title,scene,story,*kind=m; tr((title,de_title,*MISSION_TITLES[seq]));kind=kind[0] if kind else None; ri=list(REG).index(scene); rank=min(6,1+seq//8)
   cap=data['rarity'][rank-1]['max_level'];level=min(cap,1+seq*2);sz=1 if kind=='duel' else min(5,2+seq//14)
   entry=dict(id=slug(title),name=title,story=story,rank=rank,level=level,size=sz,reward=8+seq*3,background=scene,difficulty='normal' if seq<27 else 'hard' if seq<45 else 'expert',round_limit=48 if seq<24 else 60,encounter=[])
   if kind=='duel':entry['duel']=True
   if kind=='protect':entry['conditions']={'min_team':2,'protect_index':0}
   if kind=='survive':entry['conditions']={'min_team':2,'survive_rounds':4}
   for k in range(sz):
    sp,cl=PREF[(ri+k*3+seq)%16];ident=make_identity(data,sp,cl,AFF[(ri+k+ci)%12],seq+k)
    name=NAMES[ri%16][(mi+k)%4]+(' · '+str(ci+1) if seq>=16 else '')
    if k==0 and mi==4:
     b=boss_defs[[0,7,4,12,1,6,9,11,7,15][ci]];ident={key:b[key] for key in ('faction_id','archetype','subtype','form','groups','gender')}
     entry['boss']={key:copy.deepcopy(b[key]) for key in ('id','name','color','hp_factor','attack_factor','phases','set_id','set_name')}
     name=['The Garden Keeper','The Pantry Custodian','The Letter-Fold Warden','The Sleeper’s Listener','The Cartographer of Unnamed Squares','The Nameless Archivist','The Midnight Bellkeeper','The Forgotten Reflection','The Second Bedroom Keeper','The Unfinished Ending'][ci]
     entry['boss']['name']=name
     resist=b['resistances']
    else:resist={}
    char=dict(name=name,appearance=hint(data,ident,name,REG[scene]['description']),level=max(1,level-k//2),**ident,resistances=resist)
    entry['encounter'].append(char)
   ch['missions'].append(entry);seq+=1
  out.append(ch)
 return out
def raids(boss_defs):
 out=[]
 for j,(id,title,scene,sp,cl,aff,description,ops) in enumerate(RAID_BOSSES):
  b=next(b for b in boss_defs if b['id']=='boss_'+id);bid=b['id']; rid='raid_'+id
  neighbor=['mirror_kingdom','nightmare_depths','floating_isles','mirror_rooms','inverted_sea','silent_playground','fractured_horizon','false_awakening_house'][j]
  route=['endless_hallway','pale_forest','clockless_district','forgotten_city','destinationless_train','childhood_echo','impossible_library','threshold'][j]
  rank=b['rank'];lvl=b['level']; diff='hard' if j>3 else 'normal'
  mods=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','charged'],['fast_enemy','supply'],['fortified','drained'],['slow_field','reinforced'],['charged','exposed_enemy']]
  stages=[]
  for k,(tail,desc,bg) in enumerate([('Approach','Trace the signs to the collective dream.',route),('Deep Layer','Help the team navigate a new layer.',neighbor),('Final Encounter',description,scene)]):
   st=dict(id=rid+'_stage_'+str(k+1),name=title+': '+tail,description=desc,background=bg,rank=rank,level=max(1,lvl-(2-k)*3),size=min(5,2+j//3),difficulty=diff,round_limit=62,recovery=0 if k==0 else .15,modifiers=mods[(j+k)%8])
   if k==2:st.update(boss_id=bid,boss_tier='street')
   stages.append(st)
  out.append(dict(id=rid,name=title,description=description,background=scene,color=REG[scene]['color'],set_name=title.removeprefix('The ')+' Collective Memories',set_id=rid+'_set',reward=125+20*j,stages=stages))
 return out
def world_rules(data):
 # Keep proven stable reward caps; replace every regional narrative/reference.
 old=base('world_rules')
 tiers=copy.deepcopy(old['boss_tiers'])
 for row,name in zip(tiers.values(),['Remembered Encounter','Lucid Encounter','Deep Dream Encounter']):row['label']=name
 mods={
 'reinforced':dict(name='Stable Reflection',description='Opponents begin with 12% additional defense.',stat='defense',side='B',factor=1.12),
 'fortified':dict(name='Perceived Barrier',description='Opponents start with a 10% HP barrier.',shield=.10,side='B'),
 'fast_enemy':dict(name='A Borrowed Minute',description='Opponents gain 15% initiative.',stat='initiative',side='B',factor=1.15),
 'pressure':dict(name='Nightmare Pressure',description='Opponents gain 10% attack.',stat='attack',side='B',factor=1.1),
 'charged':dict(name='Familiar Memory',description='Challengers begin inspired for two turns.',status='inspired',side='A'),
 'drained':dict(name='Misplaced Clarity',description='Challengers lose 1 opening action point.',ap=-1,side='A'),
 'supply':dict(name='Lantern Resonance',description='Challengers start with a 10% HP barrier.',shield=.10,side='A'),
 'slow_field':dict(name='Unfamiliar Gravity',description='Challengers lose 10% initiative.',stat='initiative',side='A',factor=.90),
 'exposed_enemy':dict(name='Recognised Illusion',description='Opponents begin exposed for two turns.',status='exposed',side='B'),
 }
 tower=copy.deepcopy(old['tower']);tower.update(set_id='endless_descent_set',set_name='The Endless Descent Memories')
 tower['bands']=[['Surface Reverie','The first five landings shift between a garden and its imagined path.',2,6,4,3,'normal','lucid_gardens'],
 ['Stairs in Reverse','The next five floors have a missing direction.',3,24,5,4,'normal','endless_staircase'],
 ['Sea Above','Cross suspended paths while the waves rise.',4,45,6,4,'hard','inverted_sea'],
 ['City of Echoes','Unstable streets repeat old encounters.',5,70,6,5,'hard','forgotten_city'],
 ['The Mirror Layer','Face alternatives without confusing them for identical beings.',6,96,7,5,'hard','mirror_kingdom'],
 ['The Nightmare Layer','Cooperate under unsettling fictional conditions.',6,126,6,5,'expert','nightmare_depths'],
 ['The Fractured Layer','Preserve coherence across visibly shifting dream horizons.',6,150,0,5,'expert','fractured_horizon'],
 ['The Last Threshold','Complete the final bounded descent.',6,150,0,5,'expert','threshold']]
 tower['compositions']=[['lucid_architect','dreamwalker','reality_anchor','lucid_healer','dream_composer'],
 ['nightmare_weaver','shadow_hunter','nightmare_guardian','false_prophet','memory_thief'],
 ['mirror_duelist','paradoxist','time_drifter','reality_sculptor','fragmented_warrior'],
 ['dream_shepherd','imaginary_companion','emotional_conduit','memory_keeper','echo_collector'],
 ['symbolist','oneiric_alchemist','reverie_dancer','threshold_guardian','dream_cartographer','awakener']]
 bounty=copy.deepcopy(old['bounty']);bounty.update(set_id='dream_bounty_set',set_name='Lost Dream Keepsakes',adjectives=['Silent','Unwritten','Pale','Familiar','Forgotten','Inverted','Liminal','Luminous','Patient','Distant','Nameless','Lovelorn'],nouns=['Guest','Echo','Passenger','Mirror','Keeper','Symbol','Wanderer','Guide','Visitor','Listener','Witness','Shape'],backgrounds=list(REG)[:16],lead_classes=['dreamwalker','shadow_hunter','mirror_duelist','nightmare_guardian','awakener','somnambulist'])
 for v,n in zip(bounty['tiers'].values(),['Familiar Visitor','Recurring Stranger','Unwritten Legend']):
  v.update(label=n,description='Answer the call of an independently imagined dream visitor and gain keepsakes from the contest.')
 mats=[t['id'] for t in data.get('gear_rules',{}).get('material_definitions',[])] or ['memory_dust','lucid_shards','symbolic_thread','dream_glass','reverie_petals','night_ink','dream_silk','echo_stone','silver_moonlight','impossible_keys','remembered_light','threshold_fragments']
 def materials(ix,n=2):return {mats[ix%len(mats)]:n,mats[(ix+1)%len(mats)]:n}
 expeditions=[]
 routes=[
 ('garden_path','A Path of Petals','lucid_gardens','Follow a newly blooming path to collect harmless dream materials.'),
 ('school_register','The Empty Register','silent_school','Read the fictional names in a classroom register before the writing disappears.'),
 ('echo_post','A Letter Across Memory','childhood_echo','Deliver an invented letter to its imaginary recipient.'),
 ('librarian_errand','Index of Elsewhere','impossible_library','Gather blank pages for the archivist.'),
 ('tide_mapping','Cartography Above Water','inverted_sea','Map a route through the ocean hung overhead.'),
 ('mirror_kin','Across the Glass','mirror_kingdom','Hear an alternate account from reflected citizens.'),
 ('carnival_bell','The Bell Route','midnight_carnival','Follow the festival bells and return a forgotten invitation.'),
 ('train_ticket','A Ticket for Yesterday','destinationless_train','Ride an impossible train for a bounded journey.'),
 ('forest_whispers','A Name in the Forest','pale_forest','Recover the lost name from an abstract lantern tree.'),
 ('island_harbor','The Drifting Harbour','floating_isles','Help the floating hamlet reattach its paths.'),
 ('fractured_search','Gathering the Horizon','fractured_horizon','Catalogue a seam between two fictional realities.'),
 ('threshold_wait','Awaiting Another Morning','threshold','Watch the shared border while the dream circles negotiate.')]
 for i,(id,name,bg,desc) in enumerate(routes):
  rank=min(6,1+i//2);level=min(data['rarity'][rank-1]['max_level'],1+i*7)
  expeditions.append(dict(id=id,name=name,description=desc,background=bg,kind=id,seconds=[600,900,1200,1800,2400,3600,5400,7200,10800,14400,21600,43200][i],rank=rank,level=level,size=min(3,1+i//4),reward={'promotion':3+i*2,'training':5+i*4,'materials':materials(i,2+i//3),'tokens':{'standard':1} if i>=6 and i%2==0 else {}}))
 def reward(p,t,ix,token=None,marks=0): return {'promotion':p,'training':t,'materials':materials(ix,1+ix%3),'tokens':{token:1} if token else {},'gear_specs':[],'farm_marks':marks}
 daily=[
 [('wins','Dream encounters won',2),('arena','Lucid Arena victories',2),('campaign','Waking World victories',1)],
 [('kills','Dream opponents defeated',4),('damage','Abstract dream damage',700),('healing','Dream stability recovery',250)],
 [('uses','Dream abilities activated',7),('loot','Keepsakes discovered',2),('hard','Challenging dream encounters',1)],
 ]
 weekly=[
 [('wins','Shared dreams completed',12),('campaign','Campaign memories recovered',5),('boss','Unique nightmares challenged',2)],
 [('arena','Lucid Arena victories',8),('raid','Collective Nightmares completed',1),('survival','Recurring challenges won',3)],
 [('tower','Endless Descent victories',3),('kills','Opponents in dream trials defeated',35),('uses','Dream abilities activated',45)],
 ]
 def qs(groups,prefix):
  return [[dict(id=f'{prefix}_{i}_{j}',name=('Dream Notice: ' if prefix=='daily' else 'Weekly Reverie: ')+label,metric=metric,target=target,label=label,reward=reward((3 if prefix=='daily' else 25)+j*2,(8 if prefix=='daily' else 35)+i*4,i+j,'standard' if j==0 else None,1 if prefix=='daily' else 3)) for j,(metric,label,target) in enumerate(row)] for i,row in enumerate(groups)]
 achievements=[]
 for i,(metric,label,target) in enumerate([
 ('roster','An Imagined Friend',1),('roster','A Growing Sanctuary',10),('classes','Different Ways of Dreaming',12),('generated','A Face Remembered',10),('campaign_clear','The Threshold’s Story',50),
 ('wins','A Hundred Shared Dreams',100),('boss_clear','Keepers of the Lost Dreams',8),('raid_clear','Collective Nightmares',8),('tower_floor','A Descent Without End',40),
 ('expedition_claims','Routes Beyond Waking',20),('max_level','Dream Master',75),('max_rank','Mythical Presence',6),('promotions','Evolving Dreams',15),('talent_max','Lucid Expertise',3),('gear_upgrade','Memory Restorer',10),('set_pieces','Coherent Memories',3)]):
  achievements.append(dict(id=f'dream_achievement_{i}',name=label,metric=metric,target=target,label=metric.replace('_',' ').capitalize(),category=['Collection','Progression','Endgame'][min(2,i//5)],reward=reward(10+5*i,10+4*i,i,'elite' if i>5 else 'standard',2+i//4)))
 quests=dict(daily_groups=qs(daily,'daily'),weekly_groups=qs(weekly,'weekly'),achievements=achievements,login_rewards=[reward(i*2,8+i*2,i,'elite' if i==6 else 'standard' if i%2==0 else None,2) for i in range(7)],rotation_salt='the-dreaming-beyond-waking')
 challenges=copy.deepcopy(old['challenges'])
 challenges.update(limited_name='Ordinary Dream Trial',limited_description='Complete a bounded trial with the featured limitations.',allegiance_name='Shared Origin Trial',allegiance_description='Include at least two individuals from the featured existence form.')
 challenges['daily']['reward']['materials']=materials(2,3)
 challenges['weekly']['reward']['materials']=materials(4,4)
 challenges['weekly']['limited']['size']=3
 challenges['weekly']['rotations']={
  'limited':[dict(name='Quiet Reverie',description='Win with characters of no more than four stars.',restriction={'max_rank':4}),
             dict(name='Ordinary Logic',description='Win without Lucid Architects.',restriction={'excluded_classes':['lucid_architect']}),
             dict(name='Mixed Dream',description='Use three different existence forms.',restriction={'min_distinct_factions':3})],
  'allegiance':[dict(name='Shared Origin',description='Include at least two members of the featured form.',restriction={'min_faction':2,'featured_faction':True}),
                dict(name='Bounded Clarity',description='Include the featured form and use rank five or less.',restriction={'min_faction':2,'featured_faction':True,'max_rank':5}),
                dict(name='All the Different Stories',description='Use at least three different forms.',restriction={'min_distinct_factions':3})]}
 relationships={'labels':{'Acquaintances':'Familiar Strangers','Friends':'Dream Companions','Rivals':'Recurring Rivals','Teammates':'Shared Dreamers'},
    'contexts':[{'id':i,'name':n} for i,n in [('travel','Shared Dream Memory'),('old_treaty','Shared Threshold Accord'),('friends','Dream Companions'),('rivals','Recurring Dream Rivalry'),('mentor','Lucid Mentor'),('shared_lore','Shared Memory Archive'),('homeland','Remembered Sanctuary'),('expedition','Dream Journey'),('symbol_resonance','Symbol Resonance'),('shared_nightmare','Shared Nightmare Experience'),('emotion_compatibility','Emotional Compatibility')]],
    'bonuses':{'Friends':{'defense':.025,'status_resistance':.03},'Rivals':{'attack':.03},'Teammates':{'initiative':.02}},'training_routes':['echo_post','librarian_errand']}
 # Crisis paths are persistent alternative encounters with bounded progression.
 crises={'enabled':True,'max_active':3,'max_stages':4,'templates':[]}
 for i,s in enumerate(list(REG)[:16]):
  r=REG[s];rank=min(5,1+i//4)
  crises['templates'].append(dict(id='crisis_'+s,name=r['name']+': A Contradiction',description=r['description'],stages=[
   dict(id=s+'_witness',name='A Familiar Witness',description='Hear an incompatible account of this place.',scenes=[s],rank=rank,level=min(data['rarity'][rank-1]['max_level'],2+i*3),size=2,difficulty='normal',round_limit=48),
   dict(id=s+'_return',name='An Unfamiliar Return',description='Help preserve the path without forcing a single account.',scenes=[s,list(REG)[(i+1)%16]],rank=rank,level=min(data['rarity'][rank-1]['max_level'],5+i*3),size=3,difficulty='normal',round_limit=48)],reward={'promotion':15+i,'training':20+i*3,'xp':120+i*12,'materials':materials(i,3),'tokens':{'standard':1}}))
 nemesis={'enabled':True,'max_rivals':8,'max_stage':5,'background':'endless_hallway','rank':1,'level':1,'stage_levels':3,'ally_count':1,'alias_prefixes':bounty['adjectives'],'alias_suffixes':bounty['nouns'],'reward':{'promotion':15,'training':20,'xp':70,'materials':materials(0,3),'tokens':{}},'portrait_hint':'Explicit original dream identity; retain morphology and separate symbolic features, cinematic surrealism.','story_hint':'A familiar rival returns to a different dream, retaining their original name and distinct identity.'}
 time_states={
  'enabled':True,
  'states':[
   {'id':'surface_dream','name':'Surface Dream','mods':{'accuracy':.015},'resource_regen':{'stability':1}},
   {'id':'deep_dream','name':'Deep Dream','mods':{'status_accuracy':.025},'resource_regen':{'lucidity':1}},
   {'id':'fractured_dream','name':'Fractured Dream','mods':{'initiative':-.015},'species':{'fractured':{'mods':{'initiative':.04}}}},
   {'id':'nightmare_layer','name':'Nightmare Layer','mods':{'status_resistance':-.025},'species':{'nightmares':{'mods':{'status_resistance':.05}}}},
   {'id':'lucid_layer','name':'Lucid Layer','mods':{'accuracy':.025},'resource_regen':{'lucidity':1}},
   {'id':'threshold','name':'Threshold','mods':{'initiative':.015},'resource_regen':{'reminiscence':1}} ],
  'scene_states':{id:([ 'surface_dream','lucid_layer'] if i<6 else ['deep_dream','lucid_layer'] if i<13 else ['fractured_dream','nightmare_layer'] if i<15 else ['threshold','deep_dream']) for i,id in enumerate(REG)}}
 return dict(default_scene='lucid_gardens',legacy_campaign_anchor=None,legacy_campaign_expansion=None,boss_tiers=tiers,raid_modifiers=mods,tower=tower,bounty=bounty,expeditions=expeditions,challenges=challenges,quests=quests,
  enabled_modes=['arena','roster','sandbox','training','campaign','survival','scenario','boss','raid','tower','bounty','daily_boss','weekly_challenge'],scene_conditions={},relationships=relationships,time_states=time_states,duels={'enabled':True,'bounty_slots':[],'weekly_slots':[]},nemesis=nemesis,crises=crises)
def encounter_layers():
 # Distinct bounded layer changes; no random mechanic definitions.
 result={}
 labels=['Surface Dream','Deep Dream','Fractured Dream','Nightmare Layer','Lucid Layer','Threshold']
 for i,(id,r) in enumerate(REG.items()):
  initial={'name':labels[2] if i==13 else labels[3] if i==14 else labels[5] if i==15 else labels[0],'description':'Opening perception: '+r['description'],'background':id,'stability':82 if i<6 else 68 if i<13 else 56,'rules':[r['rule']]}
  alt=list(REG)[(i+1)%16]
  deeper={'name':labels[1+i%4],'description':'The landscape is shifting; a new bounded rule will replace or coexist with the current one.','background':alt,'trigger_round':4+(i%3),'stability':61-(i%4)*4,'rules':[REG[alt]['rule']],'resource_delta':{'lucidity':1}}
  result[id]=[initial,deeper]
  # Authored encounter layers respond to the existing boss HP-phase checkpoint.
  if 16<=i<23:
   third=list(REG)[(i+3)%16]
   result[id].append({'name':labels[4] if i%2==0 else labels[2],'description':'A visible change of form and rules accompanies the boss entering its later phase.','background':third,'boss_phase':2,'stability':50,'rules':[REG[third]['rule']],'enemy_form':['lucid_form','fragmented_form','reflection_form','imaginary_form','astral_form','nightmare_form','ordinary_form'][i-16],'enemy_form_duration':2})
 # A false awakening is the immediate next layer so even a fast clear triggers
 # the promised return. It is not a repeated round check or a second reward.
 for id,next_bg,rule,form in [
  ('false_awakening_house','threshold','it_was_only_a_dream','ordinary_form'),
  ('threshold','house_without_end','something_feels_wrong','astral_form'),
  ('fractured_horizon','mirror_kingdom','gravity_is_gone','fragmented_form'),
  ('mirror_rooms','fractured_horizon','everything_echoes','reflection_form')]:
  result[id]=[result[id][0],{'name':'False Awakening — one final layer','description':'The apparent conclusion is unstable. One final, bounded return remains before rewards are settled.','background':next_bg,'false_awakening':True,'hp_fraction':.35,'stability':48,'rules':[rule],'resource_delta':{'lucidity':1},'clear_statuses':['illusion'],'enemy_form':form,'enemy_form_duration':2}]
 for rows in result.values():
  seen=set()
  for n,row in enumerate(rows):
   label=slug(row['name']);label='false_awakening' if row.get('false_awakening') else label
   if label in seen:label=label+'_'+str(n+1)
   seen.add(label);row['id']=label
 return result
def paths():
 definitions=[
 ('silent_school_return','The School We Return To','silent_school',['silent_school','endless_hallway','silent_playground','childhood_echo'],1,4,2,3,80,None),
 ('stairs_return','The Stairwell Again','endless_staircase',['endless_staircase','house_without_end','endless_hallway'],2,11,3,3,74,'dungeon_endless_staircase'),
 ('train_again','The Return Ticket','destinationless_train',['destinationless_train','clockless_district','forgotten_city'],2,15,3,3,70,'dungeon_destinationless_train'),
 ('city_return','The Place Without Its Name','forgotten_city',['forgotten_city','pale_forest','forgotten_names_forest'],3,24,3,4,72,'dungeon_forgotten_names_forest'),
 ('mirror_return','Somewhere Behind the Glass','mirror_kingdom',['mirror_kingdom','mirror_rooms','fractured_horizon'],4,38,4,4,62,'boss_forgotten_reflection'),
 ('carnival_return','The Carnival Always Opens','midnight_carnival',['midnight_carnival','nightmare_depths','silent_school'],3,26,3,3,64,None),
 ('sea_return','Tides of the Second Sky','inverted_sea',['inverted_sea','floating_isles','destinationless_train'],4,42,4,4,58,'boss_sleeper_beneath_sea'),
 ('books_return','The Unwritten Pages','unwritten_books',['unwritten_books','impossible_library','mirror_kingdom'],4,35,3,3,65,'dungeon_unwritten_books'),
 ('threshold_return','One More Awakening','false_awakening_house',['false_awakening_house','house_without_end','fractured_horizon','threshold'],5,60,5,5,52,'boss_unfinished_ending'),
 ]
 return {'enabled':True,'regions':[{k:r[k] for k in ('id','name','description')} for r in list(REG.values())[:16]],'paths':[dict(id=id,name=name,description='A recurring path through '+REG[home]['name']+'; keep the central landmark while other bounded encounter details change.',home=home,scenes=scenes,rank=rank,level=level,size=size,phases=count,stability=stability,**({'boss':boss} if boss else {})) for id,name,home,scenes,rank,level,size,count,stability,boss in definitions]}
def main():
 data=load_pack()
 bs=bosses(data);wr('bosses',bs)
 wr('campaign',campaign(data,bs))
 wr('raids',raids(bs));wr('world_rules',world_rules(data))
 wr('fame',dict(enabled=True,label='Lucid Renown',maximum=10000,tiers=[dict(id=id,name=name,threshold=t,description=desc) for id,name,t,desc in [
 ('stranger','Familiar Stranger',0,'An independent dreamwalker finding the first paths.'),
 ('remembered','Remembered Visitor',100,'Several places remember your arrival.'),
 ('journeyer','Dream Journeyer',500,'The dream circles recognise your routes.'),
 ('keeper','Keeper of Reveries',1500,'Your shared memories are part of the Sanctuary’s records.'),
 ('lucid','Lucid Witness',4000,'Your choices helped maintain several compatible realities.'),
 ('threshold','Threshold Companion',10000,'A trusted visitor who leaves room for other dreams.')]],points={'win':6,'participation':1,'difficulty_cap':5,'performance_cap':4,'damage_divisor':500,'healing_divisor':350,'kill_cap':2}))
 wr('encounter_layers',encounter_layers());wr('scenario_paths',paths())
 (P/'.world-locales.json').write_text(json.dumps(loc,ensure_ascii=False,indent=2)+'\n')
 print('Authored',len(CHAPTERS),'chapters,',sum(len(c[-1]) for c in CHAPTERS),'missions,',len(bs),'bosses,',len(RAID_BOSSES),'raids,',len(REG),'scene layer sets')
if __name__=='__main__':main()
