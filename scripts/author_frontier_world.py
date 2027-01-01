"""Generate original Dead Man's Frontier world content.

All contests, equipment and supernatural effects are fictional game records.
No weapon construction, operational techniques or real-world targeting data.
"""
from pathlib import Path
import copy,json,re,sys,random,math
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/'modules/dead-mans-frontier'; SRC=ROOT/'modules/ashes-of-humanity'; DATA=ROOT/'scripts/frontier_world_data'
def read(p):return json.loads(p.read_text())
def src(n):return read(SRC/'content'/f'{n}.json')
def dst(n):return read(MOD/'content'/f'{n}.json')
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def w(n,x):write(MOD/'content'/f'{n}.json',x)
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def rows(s):return [tuple(x.split('|')) for x in s.strip().splitlines() if x.strip()]
DE={}
def tr(a,b):DE[a]=b;return a
SC=rows('''mercys_end|Mercy's End|Mercys End|A small weathered fictional frontier settlement with clapboard storefronts, dusty open road and a distant rust-red ridge
mercy_saloon|Mercy's Saloon|Mercys Saloon|Empty late nineteenth-century frontier saloon, dark wooden interior, dusty bottles and amber lantern glow
mercys_outskirts|Mercy's Outskirts|Mercys Randgebiet|Sparse abandoned prairie dwellings and dry grasses on a low slope beyond a fictional frontier town
blackwater_crossing|Blackwater Crossing|Blackwater Crossing|Weathered wooden buildings along a dark winding river, an old footbridge and distant cottonwood silhouettes
river_ferry|River Ferry|Flussfähre|Small weathered empty timber ferry beside a quiet dark river, old landing posts under a low amber sky
blackwater_depot|Blackwater Depot|Blackwater-Depot|Weathered timber station house with boarded windows, empty platform and ghostly vapor drifting across a quiet rail line
hollow_creek|Hollow Creek|Hollow Creek|Abandoned fictional mining settlement among dry foothills, weathered wooden structures and shallow stony creek
whispering_mine|The Whispering Mine|Die flüsternde Mine|Old timber-framed mine entrance, pale eerie mist drifting from darkness, sparse faded lanterns under an ochre rocky ridge
mine_depths|Mine Depths|Minentiefe|Empty dark underground fictional mine gallery with weathered rock walls, timber silhouettes and dim supernatural blue light
widows_rest|Widow's Rest|Widows Rest|Small weathered settlement at the edge of a dry orchard, crooked wooden porches and pale drifting dust
widows_manor|Widow's Manor|Das Witwenanwesen|Silent isolated late nineteenth-century manor, weathered wood, tall porch columns, old curtains and distant spectral blue glow
bone_orchard|The Bone Orchard|Der Knochenhain|Silent old orchard of twisted leafless trees, pale branches resembling abstract ivory shapes, low drifting mist
ashfall_junction|Ashfall Junction|Ashfall Junction|A faded railway junction with a deserted platform, dark timber buildings and ash-like atmospheric dust
ashfall_prison|Ashfall Prison|Ashfall-Gefängnis|Abandoned fictional frontier stone detention building and empty courtyard, dark iron bars, no inhabitants
coal_yard|Coal Yard|Kohlelager|Empty old railway yard with dim locomotive silhouettes, coal-black ground and distant amber lantern
saint_vespers_reach|Saint Vesper's Reach|Saint Vespers Reach|Small isolated settlement with an austere late nineteenth-century chapel, weathered roofs, dusty street and distant cliffs
saint_vespers_crypt|Saint Vesper's Crypt|Krypta von Saint Vesper|Fictional gothic stone crypt chamber, old carved arches, empty stone alcoves, faint spectral blue candle-like glow
hollow_churchyard|Hollow Churchyard|Kirchhof von Hollow|Deserted stone churchyard beside a weathered timber chapel, empty crooked headstones and white mist
deadlight_canyon|Deadlight Canyon|Deadlight Canyon|Immense red-brown canyon walls and winding empty trail, dusty gray sky and a soft eerie green light in the far distance
desert_ridge|Desert Ridge|Wüstenkamm|Empty ochre rocky ridge under subdued light, dry scrub and clouds of pale dust
canyon_pass|Canyon Pass|Canyonpass|Narrow empty winding path between weathered sandstone cliffs, deep shadows and blowing dust
crows_hollow|Crow's Hollow|Crows Hollow|Remote dark frontier hamlet with aged wooden buildings, twisted black trees and white haze
forgotten_cemetery|The Forgotten Cemetery|Der vergessene Friedhof|Old fictional frontier cemetery of leaning stone markers, dry grasses and moonlit fog, no people or bodies
hollow_caverns|The Hollow Caverns|Die Hollow-Höhlen|Natural dark cavern entrance with layered stone and pale supernatural light reflecting from the empty floor
ironveil_station|Ironveil Station|Ironveil-Station|Weathered frontier rail station with a long empty platform, iron rails disappearing into distant dust and haze
abandoned_station|The Abandoned Station|Der verlassene Bahnhof|Silent boarded rail station, old wood platform and warped rails disappearing into supernatural blue mist
midnight_train|Midnight Train|Mitternachtszug|Fictional ghostly late nineteenth-century locomotive standing on empty track, transparent pale blue light along its silhouette
last_frontier|The Last Frontier|Die letzte Grenze|An isolated tiny frontier settlement framed by dark distant mountains and a strange fading crimson sky
black_sundown_gate|Black Sundown Gate|Tor des Black Sundown|An original supernatural hourglass-shaped luminous anomaly over barren frontier land, dark violet sky, pale amber rim at the horizon
horizon_road|Horizon Road|Horizontstraße|Lonely winding dusty road through an empty open plain toward a strangely dark horizon
pale_court_manor|Pale Court Manor|Anwesen des Pale Court|Eerie gothic frontier mansion, shaded verandas, tall dark windows and a moonlit garden of leafless trees
blood_moon_ridge|Blood Moon Ridge|Blutmondkamm|Harsh barren sandstone ridge under an immense subdued red moon, violet reflections and thin mist
moonlit_ravine|Moonlit Ravine|Mondschlucht|Dark craggy ravine with cool blue moonlight, dry grasses, slowly drifting pale fog
haunted_farm|Haunted Farm|Verlassene Farm|Empty fictional frontier farmhouse, old windmill silhouette, weathered fence and wide quiet dry field
lantern_camp|Lantern Camp|Laternenlager|Empty temporary frontier camp with weathered tents, a softly glowing lantern and low hills
frontier_market|Frontier Market|Grenzmarkt|Small empty timber market street, canvas awnings, old crates and muted amber light
hideout|The Hideout|Das Versteck|Remote weathered frontier cabin beneath a rocky slope and twisted bare trees, warm light behind a window
dusty_trail|Dusty Trail|Staubiger Pfad|Empty dusty trail through scrublands and low ochre hills with a narrow distant horizon
duel_square|Showdown Square|Duellplatz|Empty open square in an original late nineteenth-century frontier town, weathered wooden facades and orange dust in the air
rift_crossing|Rift Crossing|Rift-Kreuzung|Empty barren frontier crossroads distorted by an original translucent violet supernatural anomaly, no characters''')
SCENES={k:tr(n,d) for k,n,d,p in SC};SC_PROMPTS={k:p+'. Wide cinematic gothic Weird Western environmental illustration, unoccupied scene, desaturated sepia, atmospheric dust, no text, no real-world heraldry.' for k,n,d,p in SC}
# Ten distinct regions, a continuous original mystery about an inexplicable
# archival network, rather than stereotyping real cultures.
REGIONS=rows('''mercy|Mercy's End|Mercys End|mercys_end|iron_deputies|Mercy is a small settlement that still maintains an open refuge and a public register after the Black Sundown.|Mercy ist eine kleine Siedlung, die nach dem Black Sundown weiterhin eine offene Zuflucht und ein öffentliches Register unterhält.
blackwater|Blackwater Crossing|Blackwater Crossing|blackwater_crossing|dustborn|An isolated crossing where independent ferrymen and travelers protect a disputed route along the river.|Ein abgelegener Übergang, an dem unabhängige Fährleute und Reisende einen umstrittenen Flussweg schützen.
hollow_creek|Hollow Creek|Hollow Creek|hollow_creek|ashen_prospectors|An abandoned mining settlement whose recovered records contain the first traces of the Black Sundown.|Eine verlassene Bergbausiedlung, deren geborgene Aufzeichnungen erste Spuren des Black Sundown enthalten.
widows_rest|Widow's Rest|Widows Rest|widows_rest|pale_court|A quiet orchard settlement where long-held traditions of remembrance conceal a disputed inheritance.|Eine ruhige Obsthaingemeinde, in der alte Erinnerungstraditionen ein umstrittenes Erbe verbergen.
ashfall|Ashfall Junction|Ashfall Junction|ashfall_junction|blackrail_company|A deserted rail junction whose records reveal unexplained inconsistencies in the schedules.|Ein verlassener Bahnknoten, dessen Aufzeichnungen unerklärliche Unstimmigkeiten in den Fahrplänen zeigen.
vesper|Saint Vesper's Reach|Saint Vespers Reach|saint_vespers_reach|hollow_church|An isolated chapel settlement preserving a record of people who survived the strange night.|Eine abgelegene Kapellensiedlung bewahrt ein Register der Menschen, die die seltsame Nacht überstanden.
deadlight|Deadlight Canyon|Deadlight Canyon|deadlight_canyon|silver_covenant|An isolated canyon region where conflicting accounts of shifting shadows lead investigators along the empty paths.|Eine abgelegene Schluchtenregion, in der widersprüchliche Berichte wandernder Schatten die Ermittler auf leere Pfade führen.
crow|Crow's Hollow|Crows Hollow|crows_hollow|undertakers_union|A hamlet where careful witnesses preserve the names of the missing without assigning blame to their families.|Ein Weiler, in dem sorgfältige Zeugen die Namen Vermisster bewahren, ohne ihren Familien die Schuld zu geben.
ironveil|Ironveil Station|Ironveil-Station|ironveil_station|wandering_lanterns|A quiet station where travelers exchange independent copies of logs from the ghost railway.|Ein stiller Bahnhof, an dem Reisende unabhängige Kopien der Register der Geisterbahn austauschen.
frontier|The Last Frontier|Die letzte Grenze|last_frontier|unbound|A refuge near the unnatural horizon where survivors gather to reconcile contradictory records.|Eine Zuflucht am unnatürlichen Horizont, an der Überlebende widersprüchliche Aufzeichnungen zusammenführen.''')
CH=[
 ('welcome_mercy',"Welcome to Mercy's End",'Willkommen in Mercys End','Archivist Ada Morrow asks the travelers to trace several missing records after the Black Sundown. Sheriff Rowan Vale protects the public register, but not every witness agrees about what happened.','Archivarin Ada Morrow bittet die Reisenden, mehrere nach dem Black Sundown fehlende Aufzeichnungen aufzuspüren. Sheriff Rowan Vale schützt das öffentliche Register, doch nicht alle Zeugen sind sich einig.',rows('''A Place at the Table|Ein Platz am Tisch|mercy_saloon|Meet the residents and preserve a peaceful gathering at the saloon.
Die Bewohner treffen und eine friedliche Versammlung im Saloon bewahren.
The Empty Porch|Die leere Veranda|mercys_outskirts|Follow a missing ledger entry to the quiet outskirts.
Einem fehlenden Registereintrag ins ruhige Randgebiet folgen.
The Courtyard Contest|Der Hofwettstreit|duel_square|Accept a formal one-on-one challenge to demonstrate trustworthiness.
Eine formelle Einzelherausforderung annehmen, um Vertrauen zu zeigen.
The Market Witness|Der Marktzeuge|frontier_market|Protect a witness who remembers a different sunset.
Einen Zeugen schützen, der sich an einen anderen Sonnenuntergang erinnert.
The Pale Marshal|Der bleiche Marshal|mercys_end|Confront a returned officer whose remembered orders conflict with the new register.
Einem zurückgekehrten Amtsträger begegnen, dessen erinnerte Befehle dem neuen Register widersprechen.'''.replace('\nDie','|Die').replace('\nEinem','|Einem').replace('\nEine','|Eine').replace('\nEinen','|Einen'))),
 ('whispers_crossing','Whispers at the Crossing','Flüstern am Übergang','Ferryman Ivo Bell has found a journal whose dates move backward. The travelers ask independent witnesses to help assemble its reliable fragments.','Fährmann Ivo Bell hat ein Tagebuch gefunden, dessen Daten rückwärts laufen. Die Reisenden bitten unabhängige Zeugen, seine verlässlichen Fragmente zusammenzuführen.',rows('''The River Ledger|Das Flussregister|blackwater_crossing|Examine the ferry journal and face competing claimants.|Das Fährtagebuch untersuchen und konkurrierenden Anspruchstellern begegnen.
A Crossing Disputed|Ein umstrittener Übergang|river_ferry|Challenge the ferryman’s rival in a formal duel.|Den Rivalen des Fährmanns in einem formellen Duell herausfordern.
The Closed Depot|Das geschlossene Depot|blackwater_depot|Find a matching station record behind the silent platform.|Ein passendes Bahnhofsregister hinter dem stillen Bahnsteig finden.
The Returning Traveler|Der zurückkehrende Reisende|blackwater_crossing|Help a traveler explain why their journey no longer fits the calendar.|Einem Reisenden helfen zu erklären, warum seine Fahrt nicht mehr in den Kalender passt.
The Ferryman of Echoes|Der Fährmann der Echos|river_ferry|Face an apparition preserving an older version of the crossing.|Einer Erscheinung begegnen, die eine ältere Version des Übergangs bewahrt.''')),
 ('forgotten_mine','The Forgotten Mine','Die vergessene Mine','Prospector Mina Bell discovers a sealed mine archive containing diagrams of an inexplicable region-wide event. Rival claimants must be persuaded that the journals belong to no one alone.','Prospektorin Mina Bell entdeckt ein verschlossenes Minenarchiv mit Aufzeichnungen eines unerklärlichen regionalen Ereignisses. Rivalisierende Anspruchsteller müssen überzeugt werden, dass die Tagebücher niemandem allein gehören.',rows('''A Light in Hollow Creek|Ein Licht in Hollow Creek|hollow_creek|Gather independent accounts of the mine opening again.|Unabhängige Berichte über die Wiederöffnung der Mine sammeln.
The Whispering Entrance|Der flüsternde Eingang|whispering_mine|Reach the mysterious mine entrance and defend the gathered notes.|Den geheimnisvollen Mineneingang erreichen und gesammelte Notizen schützen.
Depth of Silence|Tiefe der Stille|mine_depths|Endure a succession of strange encounters while seeking the missing archive.|Eine Folge seltsamer Begegnungen bestehen, während das fehlende Archiv gesucht wird.
The Prospector's Wager|Die Wette des Prospektors|hollow_creek|Face a solitary prospector in an abstract formal contest.|Einem einzelnen Prospektor im abstrakten formellen Wettstreit begegnen.
The Choir Beneath|Der Chor darunter|mine_depths|Confront a spectral chorus that remembers the first impossible sunset.|Einen geisterhaften Chor konfrontieren, der sich an den ersten unmöglichen Sonnenuntergang erinnert.''')),
 ('midnight_passenger','The Midnight Passenger','Der Mitternachtspassagier','The mine records mention a midnight passenger who never appears in daytime station ledgers. Station keeper Inez Mercer shares the only surviving copy of a peculiar route map.','Die Minenaufzeichnungen erwähnen einen Mitternachtspassagier, der nie in Tagesregistern auftaucht. Stationshüterin Inez Mercer teilt die einzige erhaltene Kopie einer seltsamen Streckenkarte.',rows('''The Waiting Platform|Der wartende Bahnsteig|ironveil_station|Observe the silent platform and document the contradictory schedules.|Den stillen Bahnsteig beobachten und widersprüchliche Fahrpläne dokumentieren.
No Train Recorded|Kein Zug verzeichnet|abandoned_station|Find the old register in a deserted station.|Das alte Register in einem verlassenen Bahnhof finden.
Lantern Signals|Laternensignale|lantern_camp|Keep a traveling witness safe during a strange encounter.|Einen reisenden Zeugen während einer seltsamen Begegnung schützen.
The Carriage Challenge|Die Waggonprüfung|midnight_train|Meet a solitary apparition in a formal duel on the phantom route.|Einer einzelnen Erscheinung im formellen Duell auf der Phantomstrecke begegnen.
The Hollow Conductor|Der hohle Schaffner|midnight_train|Confront the keeper of a train that remembers two different destinations.|Den Hüter eines Zuges konfrontieren, der sich an zwei unterschiedliche Ziele erinnert.''')),
 ('deadlight_wolves','Wolves of Deadlight Canyon','Wölfe von Deadlight Canyon','Reports of impossible shadows lead to a canyon. The Silver Covenant and independent shapeshifters offer conflicting but equally valuable evidence.','Berichte über unmögliche Schatten führen in eine Schlucht. Der Silver Covenant und unabhängige Gestaltwandler liefern widersprüchliche, aber gleichermaßen wertvolle Hinweise.',rows('''The Ridge Trail|Der Kammpfad|desert_ridge|Follow the independent observers to the canyon rim.|Unabhängigen Beobachtern zum Schluchtenrand folgen.
Many Shadows|Viele Schatten|deadlight_canyon|Face a coordinated group of unusual frontier forms.|Einer koordinierten Gruppe ungewöhnlicher Grenzformen begegnen.
The Narrow Pass|Der enge Pass|canyon_pass|Endure a succession of changing encounters in the canyon.|Eine Folge wechselnder Begegnungen in der Schlucht bestehen.
The Moonlit Witness|Der Mondscheinzeuge|moonlit_ravine|Defend the testimony of a witness wrongly blamed for the anomalies.|Die Aussage eines Zeugen verteidigen, dem die Anomalien fälschlich angelastet werden.
The Ashen Giant|Der Aschenriese|deadlight_canyon|Confront a vast ash-marked apparition drawn from the conflicting memories of the canyon.|Einer gewaltigen aschegezeichneten Erscheinung aus den widersprüchlichen Erinnerungen der Schlucht begegnen.''')),
 ('hollow_church','The Hollow Church','Die Hollow-Kirche','The Chapel of Vesper preserves a record of the first night and the names of people who helped each other. A dispute over access to the register exposes its missing pages.','Die Kapelle von Vesper bewahrt ein Register der ersten Nacht und der Menschen, die einander halfen. Ein Streit über den Zugriff enthüllt fehlende Seiten.',rows('''The Open Chapel|Die offene Kapelle|saint_vespers_reach|Meet the independent chapel custodians.|Unabhängige Kapellenhüter treffen.
The Churchyard Names|Die Namen des Kirchhofs|hollow_churchyard|Recover a missing page of the register.|Eine fehlende Registerseite bergen.
The Crypt Record|Das Kryptaregister|saint_vespers_crypt|Find the record of a witness whose memory predates the event.|Die Aufzeichnung eines Zeugen finden, dessen Erinnerung dem Ereignis vorausgeht.
A Promise Remembered|Ein erinnertes Versprechen|saint_vespers_reach|Accept a formal challenge from a skeptical caretaker.|Eine formelle Herausforderung eines skeptischen Hüters annehmen.
The Lantern Keeper|Der Laternenhüter|saint_vespers_crypt|Face the spirit preserving the hidden page, and uncover an invitation to reconcile the records.|Dem Geist begegnen, der die verborgene Seite bewahrt, und eine Einladung zur Zusammenführung der Register entdecken.''')),
 ('ashes_blackrail','Ashes of the Blackrail','Asche der Blackrail','The station map links Ashfall Junction to the hidden archive. Former company employees and independent travelers dispute who may access the remaining records.','Die Streckenkarte verbindet Ashfall Junction mit dem verborgenen Archiv. Ehemalige Firmenangestellte und unabhängige Reisende streiten über den Zugriff auf die übrigen Aufzeichnungen.',rows('''Coal Yard Memory|Erinnerung im Kohlelager|coal_yard|Examine the old rail yard record and protect its independent witnesses.|Das alte Register des Bahnhofsareals untersuchen und seine unabhängigen Zeugen schützen.
The Closed Prison|Das geschlossene Gefängnis|ashfall_prison|Find a record voluntarily preserved by former residents of the old building.|Eine freiwillig von ehemaligen Bewohnern bewahrte Aufzeichnung finden.
The Return Route|Die Rückfahrstrecke|ashfall_junction|Endure a sequence of fictional encounters along the disputed route.|Eine Folge fiktiver Begegnungen auf der umstrittenen Strecke bestehen.
The Last Ticket|Die letzte Fahrkarte|abandoned_station|Challenge a solitary keeper of an old ticket register.|Einen einzelnen Hüter eines alten Fahrkartenregisters herausfordern.
The Ironveil Warden|Der Ironveil-Wächter|ashfall_junction|Confront a returned official who insists the original schedules must never be amended.|Einem zurückgekehrten Amtsträger begegnen, der jede Änderung der ursprünglichen Fahrpläne ablehnt.''')),
 ('pale_court','The Pale Court','Der Pale Court','The Pale Court invites independent witnesses to an abandoned manor. Their accounts differ, but the original date of the Sundown starts to emerge.','Der Pale Court lädt unabhängige Zeugen in ein verlassenes Anwesen ein. Ihre Berichte unterscheiden sich, doch das ursprüngliche Datum des Sundown zeichnet sich ab.',rows('''The Orchard Road|Der Hainweg|bone_orchard|Approach the quiet orchard and protect the freedom of its witnesses.|Sich dem stillen Hain nähern und die Freiheit seiner Zeugen schützen.
The Empty Manor|Das leere Anwesen|widows_manor|Search the old rooms for a second copy of Vesper’s register.|In den alten Räumen nach einer zweiten Kopie von Vespers Register suchen.
The Court's Question|Die Frage des Hofes|pale_court_manor|Accept a formal challenge from a solitary court attendant.|Eine formelle Herausforderung eines einzelnen Hofmitglieds annehmen.
The Window of Shadows|Das Schattenfenster|widows_rest|Face a coordinated gathering protecting contradictory old memories.|Einer koordinierten Gruppe begegnen, die widersprüchliche alte Erinnerungen schützt.
The Widow Without a Name|Die Witwe ohne Namen|pale_court_manor|Confront the mysterious keeper of the manor and recover her conflicting account of the Sundown.|Der geheimnisvollen Hüterin des Anwesens begegnen und ihren widersprüchlichen Bericht über den Sundown erhalten.''')),
 ('blood_moon','Beneath the Blood Moon','Unter dem Blutmond','At Crow’s Hollow the travelers gather copies of every recovered account. An unnatural moon casts the same question over each region: who may control the remembered past?','In Crows Hollow versammeln die Reisenden Kopien aller gefundenen Berichte. Ein unnatürlicher Mond wirft über jeder Region dieselbe Frage auf: Wer darf die erinnerte Vergangenheit kontrollieren?',rows('''The Remembered Names|Die erinnerten Namen|crows_hollow|Protect the independent record of missing residents.|Das unabhängige Register vermisster Bewohner schützen.
The Cemetery Stand|Der Friedhofswettstreit|forgotten_cemetery|Face an apparition that guards the names of the forgotten.|Einer Erscheinung begegnen, die die Namen der Vergessenen bewacht.
The Hollow Depths|Die Hollow-Tiefen|hollow_caverns|Endure changing supernatural encounters near a strange rift.|Wechselnde übernatürliche Begegnungen nahe einem seltsamen Riss bestehen.
A Hollow Reflection|Eine hohle Spiegelung|blood_moon_ridge|Challenge a solitary supernatural rival under the unusual moon.|Einen einzelnen übernatürlichen Rivalen unter dem ungewöhnlichen Mond herausfordern.
The Blood Moon Witness|Der Blutmondzeuge|blood_moon_ridge|Confront the ancient witness whose account reveals that the Black Sundown was an impossible convergence of memories.|Dem alten Zeugen begegnen, dessen Bericht den Black Sundown als unmögliche Überlagerung von Erinnerungen offenbart.''')),
 ('sun_never_rises','When the Sun Never Rises','Wenn die Sonne niemals aufgeht','Ada, Rowan, Mina, Inez and the independent witnesses assemble the final register. The travelers seek to keep every account available rather than force one version of history upon the territories.','Ada, Rowan, Mina, Inez und die unabhängigen Zeugen vereinen das letzte Register. Die Reisenden wollen jeden Bericht zugänglich halten, statt den Territorien eine einzige Geschichtsversion aufzuzwingen.',rows('''Horizon of Echoes|Horizont der Echos|horizon_road|Protect the gathered copies on the empty road toward the last settlement.|Die gesammelten Kopien auf dem leeren Weg zur letzten Siedlung schützen.
The Last Refuge|Die letzte Zuflucht|last_frontier|Meet the survivors preparing to share their testimony.|Die Überlebenden treffen, die ihre Berichte teilen wollen.
Rift of Remembering|Riss des Erinnerns|rift_crossing|Endure an abstract sequence of changing supernatural encounters.|Eine abstrakte Folge wechselnder übernatürlicher Begegnungen bestehen.
The Impossible Horizon|Der unmögliche Horizont|black_sundown_gate|Face a final coordinated challenge beneath the strange horizon.|Eine letzte koordinierte Prüfung unter dem seltsamen Horizont bestehen.
The Passenger at the End of Time|Der Passagier am Ende der Zeit|black_sundown_gate|Confront the final keeper of the impossible register and preserve the independent accounts of the Hollow Territories.|Dem letzten Hüter des unmöglichen Registers begegnen und die unabhängigen Berichte der Hollow Territories bewahren.'''))]
# Named original fictional boss identities. Authored exact appearance comes from
# selected subtype and form rather than generic human class text.
BOS=rows('''pale_marshal|The Pale Marshal|Der bleiche Marshal|mercys_end|revenants|marshal|iron_deputies|spectral|debuff|strike|Distinctive tarnished original marshal badge, weathered dark frontier coat and visibly undead pallor
ferryman_echoes|The Ferryman of Echoes|Der Fährmann der Echos|river_ferry|specters|spirit_medium|forgotten|spectral|repair|resource_drain|Translucent ghostly ferry keeper with pale luminous edges dissolving into blue mist and period-inspired coat
choir_beneath|The Choir Beneath|Der Chor darunter|mine_depths|specters|soul_collector|forgotten|spectral|summon|pulse_debuff|Several overlapping spectral silhouettes merge into one tall translucent apparition, full wide silhouette, luminous hollow eyes
hollow_conductor|The Hollow Conductor|Der hohle Schaffner|midnight_train|hollowborn|railway_guard|blackrail_company|curse|resource_drain|summon|Tall pale uncanny attendant, vacant luminous eyes and weathered supernatural railway uniform
ashen_giant|The Ashen Giant|Der Aschenriese|deadlight_canyon|ashwalkers|revenant_knight|ashen_prospectors|fire|shield|pulse|An immense fictional ash-marked humanoid apparition, gray cracked soot-like surface and glowing subtle rift lines, wide whole-creature framing
lantern_keeper|The Lantern Keeper|Der Laternenhüter|saint_vespers_crypt|humans|exorcist|hollow_church|holy|purge|repair|Adult frontier custodian with weathered dark coat, a luminous fictional ornamental lantern and solemn natural human features
ironveil_warden|The Ironveil Warden|Der Ironveil-Wächter|ashfall_junction|bonebound|revenant_knight|blackrail_company|physical|shield|feedback|Clearly skeletal fictional frontier warden with visible ivory-like bone structure, dark spectral coat and faded original station emblem
nameless_widow|The Widow Without a Name|Die Witwe ohne Namen|pale_court_manor|vampires|hexbinder|pale_court|curse|debuff|resource_drain|Adult pale supernatural aristocratic figure with visible elegant fangs and uncanny eyes, weathered black nineteenth-century formal dress
blood_moon_witness|The Blood Moon Witness|Der Blutmondzeuge|blood_moon_ridge|nightkin|night_hunter|unbound|unholy|pulse_debuff|purge|A visibly unnatural nocturnal figure with luminous eyes and dark weathered nineteenth-century cloak, under an eerie red moon
passenger_end|The Passenger at the End of Time|Der Passagier am Ende der Zeit|black_sundown_gate|riftborn|rift_walker|unbound|rift|summon|pulse_debuff|Uncanny supernatural translucent distorted humanoid figure in period-inspired travel coat, softly glowing rift contours, original full silhouette
whispering_watcher|The Whispering Watcher|Der flüsternde Wächter|whispering_mine|cursed_ones|prospector|ashen_prospectors|curse|debuff|purge|Adult frontier worker with visible fictional luminous curse markings, weathered cloth coat and old miner hat
vesper_echo|The Vesper Echo|Vespers Echo|saint_vespers_crypt|specters|exorcist|hollow_church|holy|summon|feedback|Translucent ghostly custodian, spectral robe-like frontier clothing and pale luminous eyes
station_shadow|The Station Shadow|Der Stationsschatten|abandoned_station|hollowborn|saboteur|blackrail_company|spectral|resource_drain|strike|Clearly uncanny pale hollow-eyed figure, faded railway coat dissolving into shadow
orchard_keeper|The Orchard Keeper|Der Hainwächter|bone_orchard|ghouls|gravekeeper|undertakers_union|physical|repair|shield|Visibly undead fictional pale angular figure with altered humanoid proportions, weathered frontier clothes, no graphic injuries
cavern_walker|The Cavern Walker|Der Höhlenwanderer|hollow_caverns|skinshifters|rift_walker|unbound|rift|feedback|strike|Fictional shifting humanoid silhouette with uncanny alternate nonhuman features, dark worn frontier clothing, supernatural color distortions
ashfall_jailer|The Ashfall Jailer|Der Ashfall-Aufseher|ashfall_prison|bonebound|gravekeeper|iron_deputies|physical|shield|pulse|Distinctly skeletal fictional warden with visible bone-like face and weathered dark period coat, no graphic injury
cemetery_singer|The Cemetery Singer|Der Friedhofssänger|forgotten_cemetery|revenants|undertaker|undertakers_union|spectral|summon|repair|Pale visibly returned humanoid with sunken luminous eyes, simple dark frontier coat and eerie blue mist
rift_keeper|The Rift Keeper|Der Risshüter|rift_crossing|riftborn|occultist|crimson_circle|rift|resource_drain|pulse|Fictional distorted humanoid with glowing translucent lines and unnatural facial geometry, worn muted frontier cloak
dust_duelist|The Dust Duelist|Der Staubduellant|duel_square|humans|duelist|dustborn|physical|purge|feedback|Adult fictional frontier duelist in ochre coat and dark hat, natural human face and calm stance
silver_judge|The Silver Judge|Der Silberrichter|moonlit_ravine|cursed_ones|night_hunter|silver_covenant|silver|debuff|strike|Adult fictional hunter with visible supernatural silver-colored curse markings and dusty gray nineteenth-century clothing''')
# Core definitions are generated separately.
species=dst('species');classes={c['id']:c for c in dst('classes')};factions=dst('factions');compat=dst('compatibility');groups=dst('groupings')
rarity=dst('rarity') if (MOD/'content/rarity.json').exists() else src('rarity');caps={x['rank']:x['max_level'] for x in rarity}
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
CAND={'species':species,'classes':list(classes.values()),'factions':factions,'compatibility':compat,'groupings':groups}
PIDS=list(species);CIDS=list(classes)
POLS=[m['id'] for x in groups if x['id']=='affiliation' for m in x['members']]
MEMBERS={m['id']:m for x in groups if x['id']=='affiliation' for m in x['members']}
from functools import lru_cache
@lru_cache(maxsize=16384)
def opts(f,sub,p):return tuple(sorted(candidates(f,sub,data=CAND,groups={'affiliation':p})))
def identity(f,preferred_cl,preferred_p,seed):
 variants=species[f]['subtypes'];pool=list(dict.fromkeys([preferred_p,*POLS]));rot=seed%len(variants);ordered=variants[rot:]+variants[:rot]
 for p in pool:
  for s in ordered:
   cs=opts(f,s['id'],p)
   if preferred_cl in cs:return s,preferred_cl,p
  for s in ordered:
   cs=opts(f,s['id'],p)
   if cs:return s,cs[seed%len(cs)],p
 raise ValueError(f'No eligible {f}/{preferred_p}/{preferred_cl}')
def get_form(s,i=0):
 f=s['forms'][i%len(s['forms'])];return f['value'] if isinstance(f,dict) else f
def portrait(f,s,form,cid,p,extra=''):
 return f'{species[f]["portrait_hint"]}; {s.get("portrait_hint",s.get("traits",""))}; {form}; {classes[cid]["portrait_hint"]}; {MEMBERS[p].get("theme",MEMBERS[p].get("name",p))}; {extra}; original fictional late nineteenth-century frontier attire where appropriate, cinematic gothic Western, no graphic wounds.'
COL=['#927451','#9a8265','#76695d','#5f7c8a','#a76544','#7c8a86','#9e7858','#7d637c','#8c484b','#746969']
MECH={'shield':('Warded stance','Schutzhaltung',.065),'repair':('Measured renewal','Dosierte Erneuerung',.035),'strike':('Focused pressure','Konzentrierter Druck',.065),'pulse':('Spectral disturbance','Geisterhafte Störung',.045),'feedback':('Return impulse','Rückimpuls',.055),'pulse_debuff':('Disruptive apparition','Störende Erscheinung',.035),'debuff':('Unsettling presence','Beunruhigende Präsenz',1),'purge':('Dispel protections','Schutzwirkung bannen',1),'resource_drain':('Resolve pressure','Entschlossenheitsdruck',1),'summon':('Temporary apparition','Temporäre Erscheinung',1)}
bos=[]
for i,(id,n,d,scene,f,cl,pol,typ,phase2,phase3,visual) in enumerate(BOS):
 s,cid,p=identity(f,cl,pol,i);form=get_form(s,i)
 mf=PIDS[(i+2)%len(PIDS)];ms,mc,mp=identity(mf,CIDS[(i*3+5)%len(CIDS)],pol,i+3);rank=min(6,2+i//3);lev=min(caps[rank],6+i*7)
 phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,phase2,.66),(2,phase3,.33)]:
  mn,md,pow=MECH[mech];nm=tr(mn,md);desc=tr(mn+' every third turn. Respond to the telegraphed game effect.',md+' in jeder dritten Runde. Reagiere auf den angekündigten Spieleffekt.')
  row=dict(name=nm,threshold=threshold,mechanic=mech,power=pow,description=desc,telegraph=desc,defense=[1.05,1.02,.92][ph],attack=[1,1.05,1.1][ph],initiative=[1,1.02,1.04][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','feedback']:row['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:row['status']='haunted' if typ in ('spectral','curse','rift','unholy') else 'exposed'
  if mech=='resource_drain':row['resource']='resolve'
  if mech=='summon':row['summon']={'choir_beneath':'hollow_echo','hollow_conductor':'railway_echo','passenger_end':'spirit_companion','vesper_echo':'lantern_echo','cemetery_singer':'grave_sentinel'}[id]
  phases.append(row)
 n=tr(n,d);desc=tr(f'{n} keeps a disputed fragment of the Hollow Territories’ original record at {SCENES[scene]}. Each phase offers a distinct fictional challenge.',f'{d} bewahrt einen umstrittenen Teil des ursprünglichen Registers der Hollow Territories in {DE[SCENES[scene]]}. Jede Phase bietet eine eigene fiktive Herausforderung.')
 row=dict(id='frontier_'+id,name=n,description=desc,background=scene,color=COL[i%10],archetype=cid,faction_id=f,subtype=s['id'],form=form,groups={'affiliation':p},rank=rank,level=lev,hp_factor=round(1.7+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=mc,minion_faction_id=mf,minion_subtype=ms['id'],minion_form=get_form(ms,i),minion_groups={'affiliation':mp},portrait_hint=portrait(f,s,form,cid,p,visual),set_id='frontier_'+id+'_relics',set_name=tr(n+' Relics',d+'-Relikte'),resistances={typ:.12,'physical' if typ!='physical' else 'spectral':-.06},phases=phases,gender='female' if id=='nameless_widow' or i%2 else 'male',minion_gender='female' if i%2 else 'male')
 if id in ('choir_beneath','ashen_giant','passenger_end'):row['portrait_subject_override']=True
 if id=='dust_duelist':row['duel']=True
 bos.append(row)
w('bosses',bos)
FIRST=['Mara','Inez','Ada','Clara','Lydia','Edith','Nora','Della','Rose','Mina','Lenora','Amelia','Beatrice','Flora','Harriet','Eloise','Ruth','Agnes','Celia','Iris','Rowan','Elias','Ivo','Jonah','Silas','Gideon','Emmett','Caleb','Micah','Arthur','Jasper','Milo','Nolan','Isaac','Edgar','August','Walter','Hugo','Tobias','Lyle','Ellis','Merritt','Orin','Wade','Niles','Judah','Rufus','Alden','Floyd','Cyrus']
LAST=['Morrow','Vale','Bell','Harrow','Pike','Marsh','Reed','Whitcomb','Hawthorne','Mills','Fletcher','Sable','Caldwell','Thorne','Rook','Sutton','Hollis','Mercer','Ashford','Sloan','Bracken','Keene','Sparrow','Stanton','Farley','Madden','Wells','Kerr','Frost','Avery','Quill','Hayes','Holt','Dale','Pryce','Lambert','Walden','Voss','Grey','Gale','Finch','Croft','Hale','Alder','Larkin','Vance','Byrne','Huxley','Dunbar','Reeve','Winter']
CHPOL=['iron_deputies','dustborn','ashen_prospectors','blackrail_company','silver_covenant','hollow_church','blackrail_company','pale_court','forgotten','unbound']
DUEL={(0,2),(1,1),(2,3),(3,3),(5,3),(6,3),(7,2),(8,3)}
campaign=[];used={b['name'] for b in bos}
for ci,(chid,title,de,story,destory,missions) in enumerate(CH):
 tr(title,de);tr(story,destory);out=[]
 assert len(missions)==5,(chid,missions)
 for mi,(mname,mde,scene,mstory,mdestory) in enumerate(missions):
  tr(mname,mde);tr(mstory,mdestory)
  level=1+ci*12+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(r for r,maxl in caps.items() if maxl>=level));size=1 if (ci,mi) in DUEL else min(5,2+ci//2+(mi>=2));enc=[]
  for j in range(size):
   i=ci*101+mi*19+j*11;f=PIDS[(ci*2+mi+j*3)%len(PIDS)] if ci>0 or j else 'humans'
   s,cid,p=identity(f,'duelist' if size==1 else CIDS[(ci*5+mi*3+j)%len(CIDS)],CHPOL[ci],i)
   gender='female' if i%2 else 'male';form=get_form(s,i)
   k=i
   while True:
    first=FIRST[k%20] if gender=='female' else FIRST[20+k%30];nm=f'{first} {LAST[(k//len(FIRST)+j*7)%len(LAST)]}'
    if nm not in used:break
    k+=1
   used.add(nm)
   enc.append(dict(name=nm,faction_id=f,archetype=cid,appearance=portrait(f,s,form,cid,p,'Distinctive worn frontier silhouette'),level=max(1,level-j%2),gender=gender,subtype=s['id'],form=form,groups={'affiliation':p}))
  row=dict(id=slug(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*10+mi*3,background=scene,difficulty='normal' if ci<5 else 'hard',round_limit=48+ci*3,encounter=enc)
  if (ci,mi) in DUEL:row['duel']=True
  conditions={
   (0,3):{'min_team':2,'protect_index':0},
   (2,2):{'waves':3,'min_team':2,'time_cycle':['dusk','midnight','new_moon']},
   (3,2):{'min_team':2,'protect_index':0},
   (4,2):{'waves':2,'min_team':2,'time_cycle':['dawn','dusk']},
   (4,3):{'min_team':3,'protect_index':0},
   (5,2):{'survive_rounds':5,'min_team':2},
   (6,2):{'waves':2,'min_team':2,'time_cycle':['dawn','midnight']},
   (7,3):{'min_team':3,'required_classes':['spirit_medium']},
   (8,2):{'waves':3,'min_team':2,'time_cycle':['dusk','midnight','new_moon']},
   (9,3):{'survive_rounds':6,'min_team':2},
  }.get((ci,mi))
  if conditions:
   row['conditions']=conditions
   # Generic engine waves create fresh compatible opponents per wave; do not
   # mark them as fixed elite encounters with a single immutable roster.
   if conditions.get('waves'):
    row.pop('encounter');row['reward']=max(5,row['reward']//conditions['waves'])
   if conditions.get('required_classes'):
    row['story']=tr(mstory+' Include a Spirit Medium in the selected party.',mdestory+' Setze einen Spirit Medium in der ausgewählten Gruppe ein.')
   if 'protect_index' in conditions:
    row['story']=tr(mstory+' Keep the first selected ally active through the encounter.',mdestory+' Halte den zuerst gewählten Verbündeten während der Begegnung kampffähig.')
   if 'survive_rounds' in conditions:
    row['story']=tr(mstory+f' Withstand {conditions["survive_rounds"]} rounds.',mdestory+f' Bestehe {conditions["survive_rounds"]} Runden.')
  if mi==4:
   b=bos[ci];enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],subtype=b['subtype'],form=b['form'],groups=b['groups'],resistances=b['resistances'],**({'portrait_subject_override':True} if b.get('portrait_subject_override') else {}))
   row['boss']=dict(hp_factor=round(1.15+ci*.023,3),attack_factor=round(.9+ci*.01,3),phases=copy.deepcopy(b['phases']))
  out.append(row)
 campaign.append(dict(id=chid,name=title,story=story,color=COL[ci],background=missions[0][2],missions=out))
w('campaign',campaign)
RA=rows('''pale_marshal_trial|The Pale Marshal's Trial|Prüfung des bleichen Marshals|0
choir_beneath_trial|The Choir Beneath|Der Chor darunter|2
midnight_train_trial|The Hollow Conductor|Der hohle Schaffner|3
ashen_giant_trial|The Ashen Giant|Der Aschenriese|4
vesper_crypt_trial|Saint Vesper's Crypt|Krypta von Saint Vesper|11
ashfall_prison_trial|Ashfall Prison|Ashfall-Gefängnis|15
nameless_widow_trial|The Widow Without a Name|Die Witwe ohne Namen|7
bone_orchard_trial|The Bone Orchard|Der Knochenhain|13
moonlit_trial|The Blood Moon Witness|Der Blutmondzeuge|8
passenger_trial|The Passenger at the End of Time|Der Passagier am Ende der Zeit|9''')
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bos[int(idx)];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Approach','Annäherung'),('Disturbed Territory','Gestörtes Revier'),('Final Encounter','Letzte Begegnung'),('Last Echo','Letztes Echo')][:3+(i%2)]):
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*12+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate the party before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere die Gruppe vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'A cooperative supernatural trial culminating in an encounter with {b["name"]}.',f'Eine kooperative übernatürliche Prüfung mit einer abschließenden Begegnung mit {b["name"]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Relics',de+'-Relikte'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# The existing gear generator supplies rarity, bounded stats, set bonuses, and
# crafting. The following descriptions specify fictional visual identity only,
# never firearm design/construction, operation, ammunition or performance.
SL=rows('''main_hand|Main Hand|Hauptwaffe|simple stylized period-inspired fictional handheld object silhouette|Frontier Revolver:Grenzrevolver;Railway Sidearm:Bahn-Seitenwaffe;County Rifle:County-Gewehr;Warden Blade:Wächterklinge;Dustcoat Pistol:Staubmantelpistole;Silver Covenant Emblem:Silberbundemblem;Ridge Carbine:Kammkarabiner;Old Trail Blade:Alte Pfadklinge|attack,accuracy
off_hand|Off Hand|Nebenwaffe|single stylized fictional small frontier accessory silhouette|Field Satchel:Feldtasche;Travel Lantern:Reiselaterne;Old Badge:Altes Abzeichen;Roadside Charm:Straßenamulett;Weathered Buckle:Verwitterte Schnalle;Doctor's Case:Arztkoffer;Railway Lamp:Bahnlampe;Covenant Medal:Bundmedaille|attack,status_accuracy
head|Headwear|Kopfbedeckung|one isolated fictional period-inspired headwear emblem|Frontier Hat:Grenzhut;Weathered Derby:Verwitterter Bowler;Railway Cap:Bahnkappe;Prospector Hat:Prospektorhut;Vesper Hood:Vesperkapuze;Wide Brim:Breite Krempe;Dusk Veil:Dämmerungsschleier;Silvercloth Hat:Silbertuchhut|hp,defense
body_armor|Frontier Clothing|Kleidung|one isolated fictional period-inspired garment|Canvas Vest:Leinenweste;Railway Waistcoat:Bahnweste;Wool Jacket:Wolljacke;Deputy Vest:Deputyweste;Roadside Tunic:Pfadtunika;Quiet Linen:Stilles Leinen;Traveler Shirt:Reisehemd;Covenant Garment:Bundeskleidung|hp,defense
arm_guards|Belt & Sashes|Gürtel und Schärpen|one isolated period-inspired decorative belt or sash|Roadside Belt:Pfadgürtel;Deputy Sash:Deputyschärpe;Railway Belt:Bahngürtel;Faded Velvet Sash:Verblasste Samtschärpe;Prospector Belt:Prospektorgürtel;Travel Bind:Reiseband;Old Brass Belt:Alter Messinggürtel;Vesper Sash:Vesperschärpe|defense,hp
gloves|Gloves|Handschuhe|one stylized pair of fictional worn frontier gloves|Leather Gloves:Lederhandschuhe;Railway Gloves:Bahnhandschuhe;Dustcloth Gloves:Staubtuchhandschuhe;Quiet Palms:Stille Handflächen;Travel Mitts:Reisefäustlinge;Warden Gloves:Wächterhandschuhe;Silvercloth Gloves:Silbertuchhandschuhe;Vesper Gloves:Vesperhandschuhe|accuracy,evasion
leg_guards|Class Accessory|Klassenzubehör|one stylized fictional period-inspired accessory|Marshal Credential:Marshal-Kennung;Doctor's Emblem:Arztemblem;Occult Token:Okkulte Marke;Prospector Keepsake:Prospektorandenken;Railway Insignia:Bahnabzeichen;Tracker Knot:Späherknoten;Gambler's Token:Spielermarke;Undertaker Seal:Bestattersiegel|defense,initiative
footwear|Boots|Stiefel|one isolated pair of original fictional period-inspired boots|Dusty Boots:Staubige Stiefel;Railway Boots:Bahnstiefel;Traveler Boots:Reisestiefel;Warden Boots:Wächterstiefel;Canyon Boots:Canyonstiefel;Quiet Boots:Stille Stiefel;Ashcloth Boots:Aschetuchstiefel;Mercy Boots:Mercy-Stiefel|initiative,evasion
cloak|Coat|Mantel|one isolated fictional nineteenth-century frontier coat|Weathered Duster:Verwitterter Staubmantel;Blackrail Coat:Blackrail-Mantel;Widow's Mantle:Witwenmantel;Covenant Cloak:Bundesumhang;Pale Vesper Coat:Bleicher Vespermantel;Mercy Coat:Mercy-Mantel;Moonlit Coat:Mondscheinmantel;Prospector Coat:Prospektormantel|hp,defense
ring_left|Relic|Relikt|single small fictional ornamental relic with abstract glow|Faded Relic:Verblasstes Relikt;Moonstone: Mondstein;Old Copper Seal:Altes Kupfersiegel;Quiet Ring:Stiller Ring;Pale Ornament:Bleicher Schmuck;Station Keepsake:Bahnhofsandenken;Echo Token:Echomarke;Gothic Seal:Gotisches Siegel|status_accuracy,status_resistance
ring_right|Talisman|Talisman|single small fictional ornamental talisman with abstract glow|Frontier Talisman:Grenztalisman;Vesper Talisman:Vespertalisman;Silent Watch:Stille Uhr;Lantern Charm:Laternenanhänger;Canyon Token:Canyonmarke;Pale Seal:Bleiches Siegel;Widow's Keepsake:Witwenandenken;Echo Pendant:Echomedaillon|status_resistance,initiative
amulet|Amulet|Amulett|single small fictional ornate pendant with abstract glow|Silver Medallion:Silbermedaillon;Vesper Pendant:Vespermemoillon;Morrow Amulet:Morrow-Amulett;Crows Hollow Charm:Crows-Hollow-Anhänger;Quiet Cross:Stilles Kreuz;Rift Pendant:Riftmedaillon;Midnight Seal:Mitternachtssiegel;Travel Amulet:Reiseamulett|hp,resistance''')
slotids=[r[0] for r in SL];corp=[p for p in PIDS if p!='specters'];mundane_feet=[p for p in corp if p!='bonebound']
HEAD_OK=[s['id'] for f,x in species.items() for s in x['subtypes'] if f!='specters' and s['id'] not in ('skinshifters_avian_form','skinshifters_moth_form','skinshifters_branch_form','riftborn_liminal_rift')]
HEAD_ALT=[s['id'] for f,x in species.items() for s in x['subtypes'] if s['id'] not in HEAD_OK]
# All combat stats are inherited as bounded numbers only; native slot layout
# and eligibility are replaced and validated against species AND affiliations.
g=src('gear_rules');g.update(slots=slotids,slot_labels={},sets={},bases={},affixes={},slot_metadata={},categories={},slot_requirements={},slot_exclusions={})
g.pop('slot_factions',None)
g['prefix']=[tr(n,d) for n,d in [('Weathered','Verwittert'),('Refined','Verfeinert'),('Remarkable','Bemerkenswert'),('Uncanny','Unheimlich'),('Legendary','Legendär'),('Mythic','Mythisch')]]
g['regular_set_chance']=.72
g['enemy_equipment']={'min_rank':3,'min_level':24,'base_items':1,'max_items':4,'levels_per_item':35}
g['sets'].update(copy.deepcopy(factions['sets']))
REG=rows('''trail_watcher|Trail Watcher|Pfadwache|initiative,accuracy
mercy_guard|Mercy Guard|Mercy-Wache|defense,hp
frontier_survival|Frontier Survival|Grenzüberleben|hp,status_resistance
silent_step|Silent Step|Leiser Schritt|evasion,initiative
clear_sight|Clear Sight|Klarer Blick|accuracy,status_accuracy
steady_pressure|Steady Pressure|Steter Druck|attack,accuracy
lantern_circle|Lantern Circle|Laternenkreis|defense,initiative
quiet_resolve|Quiet Resolve|Stille Entschlossenheit|status_resistance,evasion
balanced_motion|Balanced Motion|Ausgewogene Bewegung|initiative,attack
watchfulness|Watchfulness|Wachsamkeit|accuracy,evasion
traveler_rest|Traveler Rest|Reisendenruhe|hp,defense
hollow_focus|Hollow Focus|Hollow-Fokus|status_accuracy,attack
riverward|Riverward|Flusswacht|initiative,status_resistance
shadow_ward|Shadow Ward|Schattenwache|evasion,defense
dust_road|Dust Road|Staubstraße|initiative,hp
moonlit_reserve|Moonlit Reserve|Mondscheinreserve|hp,status_resistance
blackrail_patrol|Blackrail Patrol|Blackrail-Patrouille|initiative,defense
chapel_light|Chapel Light|Kapellenlicht|hp,status_resistance''')
def value(stat,factor=1):
 return round((4 if stat=='hp' else 1.5 if stat in ('attack','defense','initiative') else .008)*factor,4)
def pattern(name,stat1,stat2,exclusive=False,**extra):
 return dict(name=name,theme='Weathered Gothic-Western original ornament motifs symbolizing '+name.lower(),bonuses={'2':{stat1:value(stat1)},'3':{stat2:value(stat2,1.1)},'4':{stat1:value(stat1,1.3),stat2:value(stat2,.8)}},boss_only=exclusive,**extra)
for sid,n,d,st in REG:
 a,b=st.split(',');g['sets'][sid]=pattern(tr(n,d),a,b)
for i,b in enumerate(bos):
 a,c=[('attack','accuracy'),('defense','hp'),('initiative','evasion'),('status_accuracy','status_resistance')][i%4];g['sets'][b['set_id']]=pattern(b['set_name'],a,c,True)
for i,r in enumerate(raids):
 a,c=[('hp','defense'),('initiative','accuracy'),('status_resistance','evasion')][i%3];g['sets'][r['set_id']]=pattern(r['set_name'],a,c,True)
for i,(p,m) in enumerate(MEMBERS.items()):
 n=m['name'];rn=factions['reputation_factions'][p]['set_name']
 a,b=[('attack','accuracy'),('defense','hp'),('initiative','evasion'),('status_accuracy','status_resistance')][i%4]
 g['sets']['power_'+p]=pattern(rn,a,b,True,requirements={'group:affiliation':[p]})
g['sets']['endless_night_set']=pattern(tr('Endless Night Relics','Relikte der endlosen Nacht'),'hp','initiative',True)
g['sets']['bounty_board_set']=pattern(tr('Bounty Board Relics','Relikte des Kopfgeldbretts'),'defense','accuracy',True)
g['boss_sets']={x['id']:x['set_id'] for x in bos};g['raid_sets']={x['id']:x['set_id'] for x in raids};g['tower_set']='endless_night_set';g['bounty_set']='bounty_board_set'
# Precompute legal variant/class/affiliation triples, then restrict each
# category's set possibilities to actual compatible identities.
VIABLE=[]
for f,p in species.items():
 for sub in p['subtypes']:
  for pol in POLS:
   for c in opts(f,sub['id'],pol):VIABLE.append((f,sub['id'],pol,c))
def fits(v,req):
 f,s,p,c=v
 return all(vv in req.get(k,[vv]) for k,vv in [('factions',f),('subtypes',s),('group:affiliation',p),('classes',c)])
def allowed_sets(req):
 eligible=[v for v in VIABLE if fits(v,req)];assert eligible,req
 out=[]
 for k,s in g['sets'].items():
  req2=dict(s.get('requirements',{}))
  if s.get('faction_id'):req2['factions']=[s['faction_id']]
  if any(fits(v,req2) for v in eligible):out.append(k)
 return out
eq=[]
def add_category(slot,cat,n,de,symbol,req=None,rarities=None):
 req=req or {};name=tr(n,de);prompt=f'Single centered fictional Gothic-Western item emblem, {symbol}. Weathered brass, muted sepia, full object margins, neutral medium gray background, no text, technical diagram or real-world firearm specification.'
 g['categories'][cat]={'id':cat,'name':name,'description':tr(f'{name}: fictional RPG equipment for compatible frontier individuals.',f'{de}: fiktive RPG-Ausrüstung für geeignete Grenzlandindividuen.'),'slots':[slot],'icon':'package','icon_prompt':prompt,'prompt':prompt,'sets':allowed_sets(req),**({'requirements':req} if req else {}),**({'rarities':rarities} if rarities else {})}
def add_base(slot,cat,bid,name,de,symbol,rank=1,req=None):
 name=tr(name,de.strip());spec=g['categories'][cat];a,b=g['affixes'][slot][0]
 g['bases'][slot].append(dict(id=bid,name=name,category=cat,visual=f'{symbol}. Original fictional Gothic-Western decorative game illustration, muted brass and gray, no text.'))
 eq.append(dict(id='catalog_'+slot+'_'+bid,name=name,slot=slot,category=cat,bonuses={a:value(a,1.1),b:value(b,.8)},cost=12+rank*5,rank=rank,**({'requirements':req} if req else {})))
for ix,(sid,n,d,symbol,names,stats) in enumerate(SL):
 n=tr(n,d);a,b=stats.split(',');g['slot_labels'][sid]=n;g['slot_metadata'][sid]={'type':sid,'optional':True}
 req={'factions':corp} if sid in ('main_hand','off_hand','body_armor','arm_guards','gloves','cloak') else {'subtypes':HEAD_OK} if sid=='head' else {'factions':mundane_feet} if sid=='footwear' else {}
 g['affixes'][sid]=[list(dict.fromkeys(x)) for x in [[a,b],[a,b,'hp','defense','initiative','status_resistance','crit','accuracy']]]
 g['bases'][sid]=[]
 add_category(sid,sid,n,d,symbol,req)
 for j,pair in enumerate(names.split(';')):
  name,de=pair.split(':');add_base(sid,sid,slug(name),name,de,symbol+' for '+name,min(6,j+1),req)
# Spectral and unusual morphology alternatives; ghosts may equip manifestation
# ornaments, never ordinary clothing/physical objects on those restricted slots.
ALT=rows('''main_hand|Spectral Focus|Geisterfokus|spectral_focus|Echo Focus:Echofokus;Pale Light:Bleiches Licht;Hollow Sigil:Hollow-Siegel
off_hand|Spectral Accessory|Geisterzubehör|spectral_accessory|Mist Emblem:Nebelembleme;Ghostlight Token:Geisterlichtmarke;Echo Charm:Echoanhänger
head|Manifest Crown|Manifestationskrone|manifest_head|Moon Halo:Mondhalo;Spectral Crest:Geisterkamm;Rift Crown:Riftkrone
body_armor|Manifest Veil|Manifestationsschleier|manifest_body|Pale Shroud:Bleiches Leichentuch;Echo Veil:Echoschleier;Mist Field:Nebelfeld
arm_guards|Manifest Band|Manifestationsband|manifest_band|Luminous Band:Leuchtband;Echo Ribbon:Echoband;Pale Sash:Bleiche Schärpe
gloves|Manifest Hands|Manifestationshände|manifest_hands|Pale Gesture:Bleiche Geste;Echo Touch:Echoberührung;Spectral Mark:Geisterzeichen
footwear|Manifest Trail|Manifestationsspur|manifest_trail|Quiet Trail:Stille Spur;Ghostlight Path:Geisterlichtpfad;Ivory Trail:Elfenbeinspur
cloak|Manifest Mantle|Manifestationsmantel|manifest_cloak|Mist Mantle:Nebelumhang;Echo Mantle:Echoumhang;Moonlit Veil:Mondschleier''')
for slot,n,de,cat,names in ALT:
 req={'subtypes':HEAD_ALT} if slot=='head' else {'factions':['specters','bonebound']} if slot=='footwear' else {'factions':['specters']}
 symbol='one decorative translucent abstract supernatural glyph or spectral light silhouette, not a physical garment'
 add_category(slot,cat,n,de,symbol,req)
 for j,p in enumerate(names.split(';')):
  name,dd=p.split(':');add_base(slot,cat,slug(name),name,dd,symbol,min(6,2+j),req)
# Explicitly class-restricted accessories. Dedicated categories maintain
# reputation-set compatibility in the existing exhaustive validator.
SPEC=rows('''marshal_badge|Marshal Badge|Marshal-Abzeichen|marshal,railway_guard,bounty_hunter|iron_deputies
healer_seal|Frontier Healer Seal|Grenzheilersiegel|frontier_doctor,alchemist,preacher|wandering_lanterns
hunter_charm|Covenant Hunter Charm|Bundesjägeranhänger|night_hunter,tracker,exorcist|silver_covenant
grave_ward|Grave Ward|Grabwacht|undertaker,gravekeeper,revenant_knight|undertakers_union
pact_mark|Circle Mark|Kreiszeichen|occultist,hexbinder,spirit_medium|crimson_circle
rail_credential|Rail Credential|Bahnkennung|railway_guard,marshal,saboteur|blackrail_company''')
for id,n,d,cl,pol in SPEC:
 req={'classes':cl.split(','),'group:affiliation':[pol]}
 cat='special_'+id;symbol='one centered original abstract fictional faction credential ornament of '+n
 add_category('leg_guards',cat,n,d,symbol,req)
 add_base('leg_guards',cat,id,n,d,symbol,3,req)
CURSE=rows('''mourning_lantern|The Mourning Lantern|Die Trauerlaterne|off_hand|An old fictional lantern with pale blue glow, ornate weathered brass cage
coffin_nail_pendant|Coffin Nail Pendant|Sargnagelanhänger|amulet|A fictional dark silver pendant with one simple elongated ornamental shape
borrowed_hour|The Borrowed Hour|Die geliehene Stunde|ring_right|A fictional pocket-watch-like talisman with luminous abstract hourglass emblem
widows_ring|Widow's Ring|Witwenring|ring_left|A fictional dark silver ring with an abstract violet gemstone
midnight_pocket_watch|Midnight Pocket Watch|Mitternachtstaschenuhr|ring_right|A fictional closed antique pocket-watch motif with crescent ornament
hollow_coin|The Hollow Coin|Die hohle Münze|ring_left|A fictional hollow-centered decorative ancient coin with worn brass rim
ashen_spurs|Ashen Spurs|Aschesporen|footwear|A fictional pair of ornamental spurs with subtle ember-like highlights''')
for id,n,d,slot,vis in CURSE:
 req={'factions':mundane_feet} if slot=='footwear' else {'factions':corp} if slot=='off_hand' else {}
 cat='cursed_'+id
 add_category(slot,cat,'Cursed Relic: '+n,'Verfluchtes Relikt: '+d,vis,req,[3,4,5,6])
 add_base(slot,cat,id,n,d,vis,3,req)
 eq[-1]['id']=id  # exact cursed catalog identity, matching generated base
MAT=rows('''frontier_scrap|Frontier Salvage|Grenzbergung|a small pile of weathered abstract scrap shapes
trade_goods|Trade Goods|Handelswaren|a closed fictional wooden parcel
provisions|Provisions|Vorräte|one closed cloth travel bundle
medicine|Medical Supplies|Medizinische Vorräte|one closed fictional frontier travel case
iron_marks|Iron Marks|Eisenmarken|two ornamental dark metal tokens
silver_shards|Silver Shards|Silberstücke|three abstract decorative silver shapes
cloth|Cloth|Stoff|a neatly folded textile
leather|Leather|Leder|one folded worn brown textile-like leather square
old_coins|Old Coins|Alte Münzen|three worn fictional copper coins with no real insignia
relic_dust|Relic Dust|Reliktstaub|a small abstract iridescent dust emblem
ghostlight|Ghostlight|Geisterlicht|a single pale blue glowing abstract orb
ward_tokens|Ward Tokens|Schutzmarken|two abstract ornamental protection symbols''')
g['material_definitions']=[dict(id=k,name=tr(n,d),description=tr(f'{n}: fictional frontier gameplay resource earned through exploration and encounters.',f'{d}: fiktive Grenzlandspielressource aus Erkundung und Begegnungen.'),icon_prompt=f'One centered original Gothic-Western symbol of {p}; weathered sepia and brass, uniform neutral medium gray, no label.') for k,n,d,p in MAT]
g['workshop_materials']={'components':'frontier_scrap','alloy':'silver_shards','cores':'relic_dust'}
g['workshop_extra']={'salvage':{'trade_goods':1},'upgrade':{'iron_marks':1},'reroll':{'old_coins':1}}
w('gear_rules',g);w('equipment',eq)
# Native crafting renamed to abstract fictional item exchanges, no instructions
# for manufacture or improvement of real objects.
def table_entry(id,n,d,p,desc=None,dd=None,**extra):
 return dict(id=id,name=tr(n,d),description=tr(desc or f'{n}: abstract fictional RPG equipment exchange.',dd or f'{d}: abstrakter fiktiver RPG-Ausrüstungstausch.'),icon_prompt=f'Single centered fictional Gothic-Western emblem of {p}, neutral gray background, no text or technical details',**extra)
ST=rows('''exchange|Frontier Exchange|Grenzhandel|a small closed wooden chest|frontier_market
clothwork|Outfitter|Ausstatter|a folded period-inspired coat|hideout
relics|Relic Cabinet|Reliktschrank|a glowing abstract ornamental seal|saint_vespers_crypt
supplies|Travel Supplies|Reisevorräte|a closed travel bundle|lantern_camp''')
craft={'enabled':True,'max_queue':8,'stations':{},'categories':{},'recipes':{},'socket_types':{},'components':{},'enchantments':{},'socket_rules':[],'enchant_limit':1,'bonus_caps':{'hp':30,'attack':4,'defense':5,'initiative':3,'accuracy':.025,'evasion':.025,'crit':.025,'status_accuracy':.03,'status_resistance':.03},'salvage':{'sockets':'return','enchantments':'destroy','training_multiplier':1,'material_multiplier':1,'upgrade_bonus':.025},'combat_materials':[]}
for k,n,d,p,scene in ST:craft['stations'][k]=table_entry(k,n,d,p,background_prompt=SC_PROMPTS[scene])
for slot,n,de,symbol,*_ in SL:
 craft['categories'][slot]=table_entry(slot,n+' Exchange',de+'tausch',symbol)
 station='clothwork' if slot in ('head','body_armor','gloves','footwear','cloak','arm_guards') else 'relics' if slot in ('ring_left','ring_right','amulet') else 'exchange'
 opts=[f'{slot}:{b["id"]}' for b in g['bases'][slot] if not b['category'].startswith('cursed_')]
 for tier,(tn,td) in enumerate([('Introductory','Grundlegender'),('Focused','Gezielter'),('Advanced','Fortgeschrittener')]):
  key=f'exchange_{slot}_{tier}';rar={'1':8,'2':2} if tier==0 else {'3':6,'4':4} if tier==1 else {'4':3,'5':6,'6':1}
  cost={'trade_goods':4+tier*4,'iron_marks':1+tier*2}
  if tier:cost['silver_shards']=tier*2
  craft['recipes'][key]=table_entry(key,f'{tn} {n} Exchange',f'{td} {de}tausch',symbol,station=station,category=slot,cost={'training':8+tier*9,'promotion':tier*3,'materials':cost},duration=tier*15,unlocks={'min_level':[1,15,45][tier]},result={'kind':'gear','base_ids':opts,'rarity_weights':rar,'level':[4,25,60][tier],'amount':1})
# Cursed relics are always rarity 3+, disclosed before equipping by the generic
# cursed-gear rules. Exchanges produce the abstract item record, no procedure.
for i,(id,n,d,slot,vis) in enumerate(CURSE):
 key='relic_exchange_'+id;craft['recipes'][key]=table_entry(key,n+' Exchange',d+'tausch',vis,station='relics',category=slot,cost={'training':30,'promotion':10,'materials':{'relic_dust':3,'old_coins':2,'ghostlight':1}},duration=30,unlocks={'min_level':30},result={'kind':'gear','base_ids':[f'{slot}:{id}'],'rarity_weights':{'3':5,'4':4,'5':1},'level':40,'amount':1})
for k,n,d,s in [('focus','Focus Emblem','Fokusemblem','an abstract compass-like ornamental ring'),('balance','Ward Emblem','Schutzemblem','balanced angular ornament'),('reserve','Reserve Emblem','Reserveemblem','nested decorative medallions')]:
 craft['socket_types'][k]=table_entry(k,n,d,s,removable=True,return_component=True,install_cost={'training':1,'promotion':0,'materials':{}},remove_cost={'training':2,'promotion':0,'materials':{}})
for i,(k,n,d,p,typ,stat) in enumerate(rows('''iron_marks|Iron Emblem|Eisenemblem|stylized iron token|focus|accuracy
old_coins|Old Coin Focus|Altmünzenfokus|decorative old coin|focus|status_accuracy
ghostlight|Ghostlight Charm|Geisterlichtanhänger|small glowing fictional orb|focus|initiative
silver_shards|Silver Ward|Silberwacht|abstract silver ornament|balance|defense
medicine|Travel Reserve|Reisereserve|a closed travel case|balance|hp
cloth|Travel Emblem|Reiseemblem|a folded cloth badge|balance|evasion
provisions|Quiet Reserve|Stille Reserve|closed small bundle|reserve|hp
ward_tokens|Ward Token|Schutzmarke|protective circular motif|reserve|status_resistance
relic_dust|Relic Sigil|Reliktsiegel|abstract luminous symbol|reserve|defense''')):
 craft['components'][k]=table_entry(k,n,d,p,type=typ,material_id=k,rarity=2+i//3,bonuses={stat:value(stat,1.1)})
craft['socket_rules']=[{'min_rarity':2,'types':['focus']},{'min_rarity':4,'types':['focus','balance']},{'min_rarity':6,'types':['focus','balance','reserve']}]
for i,(k,n,d,p,stat) in enumerate(rows('''quiet_trail|Quiet Trail|Stiller Pfad|a winding abstract trail|evasion
steady_resolve|Steady Resolve|Stete Entschlossenheit|a pair of rounded waves|status_resistance
travel_reserve|Travel Reserve|Reisereserve|ornamental reserve ring|hp
focused_sight|Focused Sight|Konzentrierter Blick|a decorative concentric ring|accuracy
firm_ward|Firm Ward|Fester Schutz|nested protective emblem|defense
timed_response|Timed Response|Dosierte Reaktion|a sweeping decorative glyph|initiative''')):
 craft['enchantments'][k]=table_entry(k,n,d,p,rarity=3,max_level=2,bonuses={stat:value(stat,.9)},cost={'training':8,'promotion':0,'materials':{'iron_marks':2,'relic_dust':1}},remove_cost={'training':2,'promotion':0,'materials':{}},removable=True,remove_refund=0)
for i,(r,rolls) in enumerate([(1,2),(3,3),(5,4)]):
 craft['combat_materials'].append({'min_rank':r,'rolls':rolls,'chance':.92,'amount':[1,2+i],'weights':{k:4 if j<4 else 2 if j<8 else 1 for j,(k,*_) in enumerate(MAT)}})
w('crafting',craft)
# Reuse tested native mode structure and numeric reward settings only.
MM=dict(zip(['scrap','metal','components','electronics','fuel','water','food','medical_supplies','research_data','biomass','rare_alloys','energy_cells'],[k for k,*_ in MAT]))
def remap_rewards(x):
 if isinstance(x,list):return [remap_rewards(v) for v in x]
 if isinstance(x,dict):
  out={}
  for k,v in x.items():
   key=MM.get(k,k);val=remap_rewards(v)
   if key in out and type(out[key])==type(val)==int:out[key]+=val
   else:out[key]=val
  return out
 return x
world=remap_rewards(src('world_rules'));world.pop('expedition_vehicles',None);world.pop('nemesis',None);world.pop('crises',None)
world['default_scene']='duel_square';world['legacy_campaign_anchor']=campaign[0]['missions'][0]['id'];world['legacy_campaign_expansion']=campaign[-1]['missions'][0]['id'];world['scene_conditions']={}
world['duels']={'enabled':True,'bounty_slots':['street'],'weekly_slots':['limited']}
world['resource_pressure']={'resolve':'resolve','dread':'dread','max_accuracy_penalty':.12,'max_initiative_penalty':.12,'max_control_vulnerability':.10,'max_resolve_resistance':.10}
# Time phases are strictly fictional and deterministic within game, never
# governed by wall-clock time, with mutually balanced modest bonuses.
TIME=rows('''dawn|Dawn|Morgengrauen|Pale amber first light, cool violet shadows and faint mist
daylight|Daylight|Tageslicht|Muted ochre daylight and weathered shadows
dusk|Dusk|Dämmerung|Low orange sun, diffuse dust and long subdued shadows
midnight|Midnight|Mitternacht|Deep navy sky, pale blue ghostlight and soft fog
new_moon|New Moon|Neumond|A dark moonless sky and sparse dim lantern reflections
full_moon|Full Moon|Vollmond|Clear silver moonlight and cool gray shadows
blood_moon|Blood Moon|Blutmond|Dark muted red moon glow and strange violet shadows
black_sundown|Black Sundown|Schwarzer Sonnenuntergang|An impossible deep red-black horizon with a pale luminous rim and spectral blue mist''')
states=[]
for id,n,d,p in TIME:
 st=dict(id=id,name=tr(n,d))
 if id=='dawn':st.update(mods={'accuracy':.015},resource_regen={'resolve':1})
 elif id=='daylight':st.update(mods={'accuracy':.02},species={'nightkin':{'mods':{'initiative':-.025}},'vampires':{'mods':{'initiative':-.025}}})
 elif id=='dusk':st.update(mods={'initiative':.015},species={'humans':{'mods':{'accuracy':.02}}})
 elif id=='midnight':st.update(mods={'accuracy':-.015},species={'specters':{'mods':{'defense':.03}},'nightkin':{'mods':{'initiative':.025}}})
 elif id=='new_moon':st.update(mods={'accuracy':-.02},species={'riftborn':{'mods':{'evasion':.02}}})
 elif id=='full_moon':st.update(mods={'initiative':.01},species={'skinshifters':{'mods':{'status_resistance':.03}},'vampires':{'mods':{'initiative':.02}}})
 elif id=='blood_moon':st.update(mods={'status_resistance':-.015},species={'nightkin':{'mods':{'status_resistance':.025}},'revenants':{'mods':{'defense':.02}}},resource_regen={'dread':1})
 elif id=='black_sundown':st.update(mods={'initiative':-.02},species={'riftborn':{'mods':{'defense':.03}},'specters':{'mods':{'status_resistance':.025}}},resource_regen={'dread':1,'resolve':-1})
 states.append(st)
pools={}
for scene in SCENES:
 if scene=='black_sundown_gate':pool=['black_sundown']
 elif scene=='blood_moon_ridge':pool=['blood_moon','full_moon']
 elif scene in ('midnight_train','abandoned_station','forgotten_cemetery','saint_vespers_crypt','pale_court_manor','widows_manor','hollow_caverns','mine_depths'):pool=['dusk','midnight','new_moon','full_moon']
 else:pool=['dawn','daylight','dusk','midnight','new_moon','full_moon']
 pools[scene]=pool
world['time_states']={'enabled':True,'states':states,'scene_states':pools}
for ci,c in enumerate(campaign):
 for mi,m in enumerate(c['missions']):
  if m['background']=='black_sundown_gate':m['time_state']='black_sundown'
  elif m['background']=='blood_moon_ridge':m['time_state']='blood_moon'
  elif m['background'] in ('midnight_train','abandoned_station','mine_depths','saint_vespers_crypt','pale_court_manor','forgotten_cemetery'):m['time_state']='midnight'
  elif m.get('duel'):m['time_state']='dusk'
  else:m['time_state']=pools[m['background']][(ci+mi)%len(pools[m['background']])]
for b in bos:
 b['time_state']='black_sundown' if b['background']=='black_sundown_gate' else 'blood_moon' if b['background']=='blood_moon_ridge' else 'midnight' if 'midnight' in pools[b['background']] and b['background'] in ('midnight_train','forgotten_cemetery','pale_court_manor','mine_depths','saint_vespers_crypt','hollow_caverns','abandoned_station') else 'dusk'
w('campaign',campaign);w('bosses',bos)
for x,(n,d) in zip(world['boss_tiers'].values(),[('Local Encounter','Lokale Begegnung'),('Veteran Encounter','Veteranenbegegnung'),('Frontier Legend','Grenzlegende')]):x['label']=tr(n,d)
RAIDMOD=rows('''Warded Protection|Geisterschutz
Defensive Posture|Verteidigungshaltung
Alert Response|Wachsame Reaktion
Supernatural Pressure|Übernatürlicher Druck
Shared Resolve|Geteilte Entschlossenheit
Unsettled Terrain|Unruhiges Gelände
Lantern Protection|Laternenschutz
Difficult Terrain|Schwieriges Gelände
Haunting Presence|Heimsuchende Präsenz
Exposed Defenses|Offene Verteidigung''')
for x,(n,d) in zip(world['raid_modifiers'].values(),RAIDMOD):x['name']=tr(n,d)
world['raid_modifiers']['toxic_haze']['status']='haunted';world['raid_modifiers']['toxic_haze']['description']='Challengers begin haunted for two turns.'
for x,d in zip(world['raid_modifiers'].values(),['Alle Gegner starten mit 12 % zusätzlicher Verteidigung.','Alle Gegner starten mit einem Schutz von 10 % ihrer maximalen Lebenspunkte.','Gegnerische Initiative ist um 15 % erhöht.','Gegnerischer Angriff ist um 10 % erhöht.','Herausforderer beginnen zwei Runden lang inspiriert.','Herausforderer verlieren zu Beginn einen Aktionspunkt.','Herausforderer erhalten einen Schutz von 10 % ihrer maximalen Lebenspunkte.','Initiative der Herausforderer ist um 10 % reduziert.','Herausforderer beginnen zwei Runden lang heimgesucht.','Gegner beginnen zwei Runden lang ungeschützt.']):tr(x['description'],d)
tower=world['tower'];tower.update(set_id='endless_night_set',set_name=g['sets']['endless_night_set']['name'])
for i,b in enumerate(tower['bands']):
 scene=CH[i+2][5][0][2];n=SCENES[scene];d=DE[n];b[0]=tr(n+' Trial',d+'prüfung');b[1]=tr(f'Cross {n} in a series of progressively harder fictional frontier encounters.',f'Durchquere {d} in einer Reihe zunehmend schwieriger fiktiver Grenzlandbegegnungen.');b[-1]=scene
tower['compositions']=[['marshal','gunslinger','frontier_doctor','preacher','railway_guard'],['occultist','hexbinder','spirit_medium','exorcist','night_hunter'],['revenant_knight','gravekeeper','undertaker','blacksmith','prospector'],['duelist','sharpshooter','bounty_hunter','tracker','outlaw'],['gambler','drifter','alchemist','saboteur','rift_walker','soul_collector']]
bounty=world['bounty'];bounty.update(set_id='bounty_board_set',set_name=g['sets']['bounty_board_set']['name'],backgrounds=list(SCENES),lead_classes=['marshal','duelist','bounty_hunter','drifter','tracker'],adjectives=[tr(n,d) for n,d in [('Dust','Staub'),('Iron','Eisen'),('Hollow','Hollow'),('Ash','Asche'),('Pale','Bleich'),('Silent','Still'),('Midnight','Mitternacht'),('Silver','Silber')]],nouns=[tr(n,d) for n,d in [('Wanderer','Wanderer'),('Warden','Wächter'),('Rover','Streuner'),('Traveler','Reisender'),('Watcher','Beobachter'),('Keeper','Hüter'),('Rival','Rivale'),('Echo','Echo')]])
for x,(n,d,desc,dd) in zip(bounty['tiers'].values(),rows('''Local Notice|Lokaler Steckbrief|Face a solitary fictional rival in an abstract frontier duel.|Einem einzelnen fiktiven Rivalen im abstrakten Grenzduell begegnen.
Frontier Notice|Grenzsteckbrief|Meet a coordinated group of experienced frontier opponents.|Einer koordinierten Gruppe erfahrener Grenzlandgegner begegnen.
Legendary Notice|Legendärer Steckbrief|Overcome a renowned coalition competing over the historical record.|Einen bekannten Verband überwinden, der um das historische Register streitet.''')):x.update(label=tr(n,d),description=tr(desc,dd))
# Set a genuine 1v1 street challenge under the optional duel configuration.
bounty['tiers']['street']['size']=1
EX=rows('''mercy_patrol|Mercy Patrol|Mercy-Erkundung|mercys_outskirts|Survey the quiet outskirts and gather independent testimony.|Die ruhigen Randgebiete erkunden und unabhängige Berichte sammeln.|600|1|1|1|provisions,trade_goods,frontier_scrap|foot
lost_traveler|Lost Traveler|Verschollener Reisender|dusty_trail|Search the quiet frontier trail for a missing fictional traveler.|Den stillen Grenzpfad nach einem vermissten fiktiven Reisenden absuchen.|1200|1|5|2|provisions,medicine,iron_marks|horse
ferry_inquiry|Ferry Inquiry|Fährermittlung|blackwater_crossing|Collect independent copies of the ferry register.|Unabhängige Kopien des Fährregisters sammeln.|1800|1|8|2|trade_goods,old_coins,provisions|horse
lantern_route|Lantern Route|Laternenroute|lantern_camp|Visit scattered independent camps and exchange records.|Verstreute unabhängige Lager besuchen und Aufzeichnungen tauschen.|2400|2|12|2|medicine,cloth,trade_goods|coach
mine_exploration|Mine Exploration|Minenerkundung|whispering_mine|Investigate the abandoned fictional mining region and document its strange echoes.|Die verlassene fiktive Bergbauregion untersuchen und ihre seltsamen Echos dokumentieren.|3600|2|18|2|frontier_scrap,iron_marks,relic_dust|horse
orchard_search|Orchard Search|Hainsuche|bone_orchard|Survey the quiet orchard and collect historical fictional relics.|Den stillen Hain erkunden und fiktive historische Relikte sammeln.|4800|2|22|3|old_coins,relic_dust,cloth|coach
railway_inquiry|Railway Inquiry|Bahnhofsermittlung|ironveil_station|Compare old station registers and interview independent witnesses.|Alte Bahnhofsregister vergleichen und unabhängige Zeugen befragen.|5400|3|28|3|trade_goods,iron_marks,ghostlight|wagon
canyon_exploration|Canyon Exploration|Canyonerkundung|deadlight_canyon|Follow original fictional routes between quiet canyon overlooks.|Fiktiven Routen zwischen stillen Schluchtenaussichten folgen.|7200|3|35|3|leather,provisions,silver_shards|wagon
vesper_archive|Vesper Archive|Vesper-Archiv|saint_vespers_reach|Gather independent copies of the chapel’s surviving register.|Unabhängige Kopien des erhaltenen Kapellenregisters sammeln.|9000|4|45|3|ward_tokens,ghostlight,relic_dust|foot
midnight_route|Midnight Route|Mitternachtsroute|midnight_train|Observe the uncanny rail route and compare conflicting old accounts.|Die unheimliche Bahnstrecke beobachten und widersprüchliche alte Berichte vergleichen.|10800|4|55|3|relic_dust,ghostlight,old_coins|train
moonlit_exploration|Moonlit Exploration|Mondscheinerkundung|moonlit_ravine|Explore the ravine and document supernatural anomalies in the fictional setting.|Die Schlucht erkunden und übernatürliche Anomalien der fiktiven Welt dokumentieren.|14400|5|70|3|ward_tokens,silver_shards,ghostlight|wagon
last_horizon|Last Horizon|Letzter Horizont|last_frontier|Bring surviving records to the last independent refuge.|Erhaltene Aufzeichnungen zur letzten unabhängigen Zuflucht bringen.|21600|6|90|3|ward_tokens,relic_dust,ghostlight|train''')
world['expeditions']=[]
for i,(eid,n,d,scene,desc,dd,secs,rank,level,size,mat,travel) in enumerate(EX):
 rank,level,size=int(rank),int(level),int(size)
 row=dict(id=eid,name=tr(n,d),description=tr(desc,dd),background=scene,kind=eid,seconds=int(secs),rank=rank,level=min(level,caps[rank]),size=size,reward={'promotion':3+i*2,'training':5+i*4,'materials':{m:2+i//2 for m in mat.split(',')},'tokens':{} if i<4 else {'standard' if i<8 else 'elite' if i<10 else 'rare':1}})
 if travel!='foot':
  row['vehicle']={'required_roles':['guide','quartermaster'] if travel=='horse' else ['guide','quartermaster','lookout'],'min_vehicle_level':1 if i<5 else 3 if i<9 else 7,'min_quality':1 if travel=='horse' else 2 if travel=='coach' else 3 if travel=='wagon' else 4,'success_chance':.97-i*.009,'xp':40+i*18,'member_xp':25+i*12,'events':['found_record','quiet_road','strange_echo','unexpected_delay']}
 world['expeditions'].append(row)
# Optional vehicles reuse generic expedition/crew rules only, no simulator or
# vehicle technical specifications. Horses and coaches are fictional visuals.
V=rows('''trail_horse|Trail Horse|Pfadpferd|A sturdy fictional frontier riding horse in a calm natural pose, weathered decorative travel tack|1|1|0|45|70|68|24|2|22
travel_coach|Travel Coach|Reisekutsche|A fictional period-inspired horse-drawn wooden travel coach, weathered fabric and brass ornaments|2|1|25|54|55|47|56|3|28
supply_wagon|Supply Wagon|Versorgungswagen|A fictional frontier wooden supply wagon with closed parcels and canvas cover|3|3|60|68|43|37|82|4|40
rail_carriage|Rail Carriage|Bahnwagen|A fictional weathered nineteenth-century passenger railway carriage in a cinematic frontier scene|4|7|125|75|71|42|78|5|50
lantern_carriage|Lantern Carriage|Laternenwagen|A fictional dark Gothic-Western railway carriage, soft pale blue supernatural lantern glow|5|12|220|84|75|52|83|6|58
horizon_carriage|Horizon Carriage|Horizontwagen|A fictional ornate ghostly frontier railway carriage with weathered dark wood and subtle translucent edges|6|18|380|92|82|62|88|7|64''')
vehicles=[]
for id,n,d,vis,q,l,c,du,sp,ma,car,crew,arm in V:
 q,l,c=int(q),int(l),int(c)
 vehicles.append(dict(id=id,name=tr(n,d),description=tr(f'{n}: an abstract frontier expedition transport option.',f'{d}: eine abstrakte Grenzland-Expeditionstransportoption.'),quality=q,min_level=l,cost={'promotion':c,'materials':{} if c==0 else {'trade_goods':q*2,'iron_marks':q,'cloth':q}},stats=dict(durability=int(du),speed=int(sp),maneuver=int(ma),cargo=int(car),crew=int(crew),armament=int(arm)),portrait_prompt=vis+'. Full side view, fictional Gothic-Western illustration, no technical diagram or labels.'))
SLOTS=rows('''shelter|Shelter|Schutz
comfort|Comfort|Komfort
supplies|Supplies|Vorräte
signal|Signals|Signale
storage|Storage|Stauraum
travel_ward|Travel Ward|Reiseschutz''')
PART=rows('''weathered_cover|Weathered Cover|Verwitterte Abdeckung|shelter|1|durability:5
quiet_cushions|Quiet Cushions|Stille Polster|comfort|1|maneuver:4
travel_bundle|Travel Bundle|Reisebündel|supplies|1|cargo:5
signal_lantern|Signal Lantern|Signallaterne|signal|2|speed:4
parcel_rack|Parcel Rack|Paketablage|storage|2|cargo:7
pale_ward|Pale Ward|Bleiche Wacht|travel_ward|2|armament:5
shelter_canvas|Shelter Canvas|Schutzplane|shelter|3|durability:8
padded_rest|Padded Rest|Gepolsterte Ruhe|comfort|3|maneuver:7
shared_reserve|Shared Reserve|Geteilte Reserve|supplies|4|cargo:8
ghostlight_signal|Ghostlight Signal|Geisterlichtsignal|signal|4|speed:7
sealed_chest|Sealed Chest|Versiegelte Truhe|storage|4|cargo:9
silver_ward|Silver Ward|Silberwacht|travel_ward|5|armament:8''')
parts=[]
for i,(id,n,d,slot,level,bonus) in enumerate(PART):
 stat,amt=bonus.split(':');parts.append(dict(id=id,name=tr(n,d),slot=slot,description=tr(f'{n}: abstract expedition stat bonus, not a practical modification.',f'{d}: abstrakter Expeditionswertbonus, keine praktische Veränderung.'),min_level=int(level),cost={'promotion':8+i*3,'materials':{'trade_goods':2+i//3,'cloth':1}},bonuses={stat:int(amt)}))
ROLES=rows('''guide|Guide|Wegführer|perception,intelligence|tracker,drifter,prospector|duration|.09
quartermaster|Quartermaster|Quartiermeister|intelligence,perception|frontier_doctor,blacksmith,alchemist|reward|.08
lookout|Lookout|Ausschau|perception,agility|night_hunter,sharpshooter,bounty_hunter|success|.08
keeper|Record Keeper|Registerhüter|intelligence,willpower|undertaker,occultist,spirit_medium|materials|.08
guardian|Guardian|Wächter|strength,vitality|marshal,railway_guard,gravekeeper|success|.10
observer|Observer|Beobachter|perception,intelligence|preacher,exorcist,rift_walker|event|.06''')
# Only actual attribute IDs should be emitted (legacy vitality/intelligence etc).
ATTR={x['id'] for x in dst('character_rules')['attributes']}
roles=[]
for id,n,d,ats,cls,benefit,weight in ROLES:
 at=[a for a in ats.split(',') if a in ATTR] or [next(iter(ATTR))]
 roles.append(dict(id=id,name=tr(n,d),attributes=at,classes=cls.split(','),benefit=benefit,weight=float(weight)))
EVENT=rows('''found_record|Found Record|Gefundenes Register|A fictional traveler shares a lost register copy.|Ein fiktiver Reisender teilt eine verlorene Registerkopie.|bonus|.14|.12|.03|8
quiet_road|Quiet Road|Stiller Weg|A peaceful stretch allows the party to conserve reserves.|Ein ruhiger Abschnitt erlaubt der Gruppe, Reserven zu sparen.|bonus|.05|.07|.06|8
strange_echo|Strange Echo|Seltsames Echo|A harmless apparition reveals a different account of the road.|Eine harmlose Erscheinung enthüllt einen anderen Bericht über den Weg.|neutral|.03|.04|0|6
unexpected_delay|Unexpected Delay|Unerwartete Verzögerung|The travelers pause to compare contradictory route records.|Reisende halten an, um widersprüchliche Streckenregister zu vergleichen.|hazard|-.08|-.04|-.06|5''')
events=[dict(id=id,name=tr(n,d),description=tr(desc,dd),kind=kind,reward_bonus=float(r),material_bonus=float(m),success_bonus=float(s),weight=float(wt)) for id,n,d,desc,dd,kind,r,m,s,wt in EVENT]
world['expedition_vehicles']=dict(enabled=True,name=tr('Trail Transports','Reisetransporte'),singular=tr('Transport','Transport'),starter_type='trail_horse',max_level=30,max_owned=8,stats_labels={k:tr(n,d) for k,n,d in [('durability','Travel Stability','Reisestabilität'),('speed','Travel Pace','Reisetempo'),('maneuver','Mobility','Mobilität'),('cargo','Storage','Stauraum'),('crew','Party Capacity','Gruppenkapazität'),('armament','Protection Rating','Schutzwertung')]},types=vehicles,slots=[{'id':i,'name':tr(n,d)} for i,n,d in SLOTS],equipment=parts,roles=roles,events=events)
rel=world['relationships'];rel['labels']={k:tr(n,d) for k,n,d in [('Acquaintances','Frontier Acquaintances','Grenzbekannte'),('Friends','Trusted Companions','Verlässliche Gefährten'),('Rivals','Frontier Rivals','Grenzrivalen'),('Teammates','Trail Partners','Pfadgefährten')]}
for x,(n,d) in zip(rel['contexts'],rows('''Shared Expedition|Gemeinsame Expedition
Historical Accord|Historisches Abkommen
Trusted Companions|Verlässliche Gefährten
Frontier Rivals|Grenzrivalen
Mentor and Trainee|Mentor und Lehrling
Shared Records|Gemeinsame Aufzeichnungen
Shared Refuge|Gemeinsame Zuflucht
Trail Partners|Pfadgefährten''')):x['name']=tr(n,d)
rel['training_routes']=['vesper_archive','ferry_inquiry']
ch=world['challenges'];ch.update(limited_name=tr('Showdown Trial','Duellprüfung'),limited_description=tr('Win a formal duel under the featured restrictions.','Gewinne ein formelles Duell unter den ausgewählten Beschränkungen.'),allegiance_name=tr('Frontier Allegiance Trial','Grenzbündnisprüfung'),allegiance_description=tr('Include at least two individuals from the featured species.','Setze mindestens zwei Individuen der ausgewählten Spezies ein.'))
ch['weekly']['limited']['size']=1
for x,(n,d,desc,dd) in zip(ch['weekly']['rotations']['limited'],rows('''Quiet Showdown|Stiller Showdown|Win a duel with a character no higher than four stars.|Gewinne ein Duell mit einem Charakter von höchstens vier Sternen.
Resolute Showdown|Entschlossener Showdown|Win a duel without the Rift Walker class.|Gewinne ein Duell ohne die Klasse Rift Walker.
Plain Showdown|Schlichter Showdown|Win a duel without the Cursed Relic: The Hollow Coin category.|Gewinne ein Duell ohne die Kategorie Verfluchtes Relikt: Die hohle Münze.
The Duelist's Trial|Prüfung des Duellanten|Win a duel using one Duelist.|Gewinne ein Duell mit einem Duellanten.''')):x.update(name=tr(n,d),description=tr(desc,dd))
ch['weekly']['rotations']['limited'][1]['restriction']={'excluded_classes':['rift_walker']};ch['weekly']['rotations']['limited'][2]['restriction']={'excluded_gear_categories':['cursed_hollow_coin']};ch['weekly']['rotations']['limited'][3]['restriction']={'required_classes':['duelist']}
for x,(n,d,desc,dd) in zip(ch['weekly']['rotations']['allegiance'],rows('''Shared Origins|Gemeinsame Herkunft|Include two recruits of the featured species.|Setze zwei Rekruten der ausgewählten Spezies ein.
Kindred Forms|Verwandte Formen|All participants belong to the featured species.|Alle Teilnehmer gehören der ausgewählten Spezies an.
United Territories|Vereinte Territorien|Include at least three different species.|Setze mindestens drei unterschiedliche Spezies ein.''')):x.update(name=tr(n,d),description=tr(desc,dd))
# Persistent rivalries preserve the same seeded individual and bounded stages.
world['nemesis']=dict(enabled=True,max_rivals=8,max_stage=5,background='duel_square',rank=1,level=1,stage_levels=3,ally_count=1,alias_prefixes=['Pale','Silent','Dust','Ash','Iron','Hollow','Moonlit','Silver','Midnight','Widowed','Quiet','Lost'],alias_suffixes=['Watcher','Drifter','Warden','Witness','Traveler','Keeper','Rival','Echo','Rover','Guide'],reward={'promotion':15,'training':20,'xp':70,'materials':{'trade_goods':4,'old_coins':2,'ward_tokens':1},'tokens':{}},portrait_hint='Original fictional Gothic-Western frontier rival, precise preassigned supernatural or human morphology and period attire, visibly the same individual, weathered sepia lighting, no graphic injuries.',story_hint='An independent fictional rival seeking an alternate account of the Black Sundown. Their name and original identity remain intact as new abstract supernatural marks appear.')
# Ten regional crises reuse seeded existing encounter and first-clear reward
# mechanics; every region receives a distinct locally anchored event chain.
crises=[]
for i,(rid,n,de,scene,pol,desc,dd) in enumerate(REGIONS):
 b=bos[i];scenes=[scene,b['background']]
 stages=[]
 for j,(sn,sd) in enumerate([('First Report','Erster Bericht'),('Missing Record','Fehlendes Register'),('Final Witness','Letzter Zeuge')]):
  s=dict(id=f'{rid}_stage_{j+1}',name=tr(n+': '+sn,de+': '+sd),description=tr(f'{sn}: investigate conflicting accounts in {n}.',f'{sd}: widersprüchliche Aussagen in {de} untersuchen.'),scenes=scenes,rank=min(6,1+i//2),level=min(caps[min(6,1+i//2)],3+i*9+j*3),size=min(5,2+i//3),difficulty='normal' if i<4 else 'hard',round_limit=48+i)
  if j==2:s.update(boss_ids=[b['id']],boss_tier='street',rank=b['rank'],level=b['level'],size=2)
  stages.append(s)
 crises.append(dict(id='crisis_'+rid,name=tr(n+' Disturbance','Störung in '+de),description=tr(desc,dd),stages=stages,reward={'promotion':25+i*7,'training':35+i*8,'xp':120+i*30,'materials':{'trade_goods':3+i,'ward_tokens':1+i//3,'relic_dust':1+i//3},'tokens':{'standard' if i<5 else 'elite':1}}))
world['crises']={'enabled':True,'max_active':3,'max_stages':5,'templates':crises}
# Rewrite visible task labels to remove the source game's vocabulary.
world['quests']['rotation_salt']='dead-mans-frontier'
METRIC={'wins':('Rewarded encounters won','Belohnte Begegnungen gewonnen'),'arena':('Showdown victories','Showdown-Siege'),'campaign':('Hollow Territories victories','Siege in den Hollow Territories'),'kills':('Opponents defeated','Besiegte Gegner'),'damage':('Abstract contest damage','Abstrakter Wettstreitschaden'),'uses':('Ability activations','Fähigkeitseinsätze'),'loot':('Equipment recovered','Geborgene Ausrüstung'),'survival':('Survival victories','Überlebenssiege'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Haunted Location victories','Siege an Spukschauplätzen'),'raid':('Calamity victories','Siege in Katastrophenprüfungen'),'tower':('Endless Night first clears','Erstabschlüsse der endlosen Nacht')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,d=METRIC[q['metric']];q.update(name=tr('Frontier Notice: '+n,'Grenzsteckbrief: '+d),label=tr(n,d))
ACH=rows('''First Arrival|Erste Ankunft
Growing Ledger|Wachsendes Register
Many Faces|Viele Gesichter
Frontier Hideout|Grenzversteck
Legendary Companion|Legendärer Gefährte
Mythic Companion|Mythischer Gefährte
Mixed Callings|Gemischte Berufungen
Every Calling|Alle Berufungen
Frontier Recruitment|Grenzrekrutierung
Faces of the Frontier|Gesichter der Grenze
First Encounter|Erste Begegnung
Experienced Party|Erfahrene Gruppe
Renowned Company|Angesehene Gesellschaft
Frontier Legends|Grenzlegenden
Showdown Champion|Showdown-Champion
Unbroken Watch|Ungebrochene Wache
Frontier Company|Grenzgesellschaft
Keeper of Life|Lebenshüter
First Record|Erstes Register
Hollow Wanderer|Hollow-Wanderer
Across the Territories|Durch die Territorien
When the Sun Never Rises|Wenn die Sonne niemals aufgeht
First Haunted Location|Erster Spukschauplatz
Haunted Location Expert|Spukschauplatzexperte
First Calamity|Erste Katastrophenprüfung
Calamity Keeper|Katastrophenhüter
Beyond the Hideout|Jenseits des Verstecks
Horizon Traveler|Horizontreisender
The Endless Night|Die endlose Nacht
First Trail Expedition|Erste Pfadexpedition
Seasoned Explorer|Erfahrener Erkunder
Trails of the Frontier|Pfade der Grenze
First Frontier Lesson|Erste Grenzlandübung
Frontier Training Expert|Grenztrainingsexperte
Rising Potential|Aufstrebendes Potenzial
Awakened Potential|Erwachtes Potenzial
Frontier Veteran|Grenzlandveteran
Master of the Frontier|Meister der Grenze
Hidden Potential|Verborgenes Potenzial
Infamous Deeds|Berüchtigte Taten
Relic Collector|Reliktsammler
Reserve Keeper|Vorratsbewahrer
Exchange Honor|Handelsehre
Complete Loadout|Vollständige Ausrüstung''')
extra_metrics={'roster':('Individuals currently recruited','Derzeit rekrutierte Individuen'),'max_rank':('Highest current recruit rank','Höchster aktueller Rekrutenrang'),'classes':('Distinct classes recruited','Rekrutierte unterschiedliche Klassen'),'generated':('Successful recruitment','Erfolgreiche Rekrutierungen'),'campaign_clear':('Unique campaign clearances','Unterschiedliche Kampagnenabschlüsse'),'boss_clear':('Unique boss clearances','Unterschiedliche Bossabschlüsse'),'raid_clear':('Unique calamity clearances','Unterschiedliche Katastrophenabschlüsse'),'tower_floor':('Highest Endless Night floor','Höchste Stufe der endlosen Nacht'),'expedition_claims':('Expeditions completed','Abgeschlossene Expeditionen'),'training_total':('Frontier training completed','Abgeschlossenes Grenztraining'),'promotions':('Rank advancements','Rangaufstiege'),'max_level':('Highest recruit level','Höchstes Rekrutenlevel'),'talent_max':('Talent progress','Talentfortschritt'),'gear_upgrade':('Highest equipment improvement','Höchste Ausrüstungsverbesserung'),'set_pieces':('Equipment set pieces','Ausrüstungssatzteile'),'healing':('Team recovery during rewarded contests','Teamerholung in belohnten Wettstreiten')}
for q,(n,d) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,d);en,de=(METRIC|extra_metrics).get(q['metric'],(q['label'],q['label']));q['label']=tr(en,de)
 if q['id']=='classes_12':q['target']=26
 if q['id']=='boss_12':q['target']=20
 if q['id']=='raid_4':q['target']=10
 if q['id']=='campaign_19':q['target']=40
 if q['id']=='campaign_23':q['target']=50
 for k,d in [('Collection','Sammlung'),('Combat','Wettstreit'),('Campaign','Kampagne'),('Progression','Entwicklung'),('Equipment','Ausrüstung'),('Exploration','Erkundung')]:tr(k,d)
w('world_rules',world)
prog=src('progression')
for x,(n,d) in zip(prog['token_definitions'],rows('''Standard Contract|Standardvertrag
Uncommon Contract|Ungewöhnlicher Vertrag
Rare Contract|Seltener Vertrag
Epic Contract|Epischer Vertrag
Legendary Contract|Legendärer Vertrag
Mythic Contract|Mythischer Vertrag''')):x['name']=tr(n,d)
prog['tier_names']=[tr(n,d) for n,d in [('New Arrival','Neuankömmling'),('Traveler','Reisender'),('Frontier Companion','Grenzgefährte'),('Seasoned Wanderer','Erfahrener Wanderer'),('Frontier Veteran','Grenzveteran'),('Frontier Legend','Grenzlegende')]];w('progression',prog)
fame=src('fame');fame['label']=tr('Frontier Renown','Grenzruf')
for x,(n,d,desc,dd) in zip(fame['tiers'],rows('''Unknown Traveler|Unbekannter Reisender|An independent individual just arriving in the territories.|Ein unabhängiges Individuum, das gerade in den Territorien ankommt.
Recognized|Anerkannt|Nearby residents begin to remember the traveler.|Nahe Bewohner erinnern sich an den Reisenden.
Frontier Veteran|Grenzveteran|Residents recall successful journeys and encounters.|Bewohner erinnern sich an erfolgreiche Reisen und Begegnungen.
Renowned Companion|Angesehener Gefährte|Independent settlements recognize the companion’s journeys.|Unabhängige Siedlungen erkennen die Reisen des Gefährten an.
Frontier Legend|Grenzlegende|An abstract distinction for exceptional in-game experience.|Eine abstrakte Auszeichnung für außergewöhnliche Spielerfahrung.''')):x.update(name=tr(n,d),description=tr(desc,dd))
w('fame',fame)
market=src('market');market['supplies'].update(name=tr('Frontier Reserve','Grenzvorräte'),description=tr('A bundle of fictional frontier gameplay resources.','Ein Bündel fiktiver Grenzlandspielressourcen.'),materials={'trade_goods':8,'provisions':4,'medicine':3,'iron_marks':3,'cloth':2,'silver_shards':1});w('market',market)
catalog=dict(scenes=SC_PROMPTS,token_art={x['id']:[x['name'],f'Single centered weathered fictional brass contract insignia with {i+1} recessed star motifs, muted sepia and plain neutral medium gray, no text'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Trail Marks','Centered original weathered trail credential with circular motifs'],'training':['Training Points','A single decorative old frontier token'],'promotion':['Growth Points','One ascending decorative brass chevron emblem'],'xp':['Experience','An ascending muted gold emblem'],'faction_credits':['Faction Favor','One faded original frontier group credential']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Bounty Board','An empty weathered frontier notice board, amber lantern light, no written text'],'weekly':['Weekly Bounty Board','A faded blank regional map on a wooden table, no written words'],'achievements':['Frontier Legends','An old frontier honors wall with weathered brass plaques, no words'],'login':['Daily Supplies','Closed parcels on a weathered wooden table']},reward_scene='hideout',login_description='Daily Frontier reward $index: one sealed fictional travel supply bundle on a weathered wooden table.',talent_scene='duel_square',shop_scenes={'market':'frontier_market','faction':'mercys_end'},shop_art={'market':['Frontier Exchange',SC_PROMPTS['frontier_market']],'faction':['Frontier Allegiances',SC_PROMPTS['mercys_end']]},generic_default='duel_square')
ML={'guild-hall':('Hideout','hideout'),'ludus':('Recruitment Office','mercys_end'),'training':('Frontier Training','duel_square'),'arena':('The Showdown','duel_square'),'survival':('Frontier Survival','dusty_trail'),'trial':('Haunted Locations','whispering_mine'),'championship':('Frontier Calamities','midnight_train'),'tower':('The Endless Night','black_sundown_gate'),'duel':('Showdown Duel','duel_square')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in ML.items()}
catalog['challenge_art']={'daily-boss':['Daily Haunted Location','forgotten_cemetery',SC_PROMPTS['forgotten_cemetery']],'weekly-limited':['Weekly Showdown','duel_square',SC_PROMPTS['duel_square']],'weekly-allegiance':['Weekly Allegiance Trial','mercys_end',SC_PROMPTS['mercys_end']]}
# Every scene supports an independently generated artistic state variant.
# The scene IDs stay stable and text overlays remain genuine UI text.
catalog['scene_variants']={}
for scene in SCENES:
 for id,n,d,p in TIME:
  key=scene+'_'+id
  catalog['scene_variants'][key]={'name':tr(SCENES[scene]+' — '+n,DE[SCENES[scene]]+' — '+d),'scene':scene,'state':id,'prompt':SC_PROMPTS[scene]+' '+p+'. Keep the same location identity, different fictional time-state lighting only.'}
catalog['bounty_art']={'name':'Frontier Bounty Notice','prompt':'Blank weathered parchment wanted-notice frame on aged wooden board, muted Gothic-Western sepia, clear centered empty portrait region and broad blank paper margins for genuine UI text, absolutely no generated lettering or person.'}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='hideout',sceneImages={sid:'/api/modules/dead-mans-frontier/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/dead-mans-frontier/assets/preview.svg'))
# Original local vector fallback: stylized cinematic frontier silhouettes.
A=MOD/'assets';A.mkdir(parents=True,exist_ok=True)
def svg(sid):
 rr=random.Random(sid);pal=('#d6b38b','#a08060','#6b5143','#342d2a')
 if any(k in sid for k in ('midnight','moon','pale','rift','crypt','cavern','cemetery','bone','churchyard')):pal=('#98a3b2','#626b7e','#45485b','#202532')
 if sid=='black_sundown_gate' or 'blood_moon' in sid:pal=('#ba695d','#774d51','#483a49','#25212d')
 sky,mid,far,dark=pal
 p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="580" viewBox="0 0 1000 580" role="img"><title>{escape(SCENES[sid])}</title><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{mid}"/></linearGradient></defs><rect width="1000" height="580" fill="url(#sky)"/>']
 p.append(f'<circle cx="{rr.randint(190,810)}" cy="{rr.randint(80,160)}" r="52" fill="#e1cfad" opacity=".58"/>')
 def hills(y,fill):
  pts=' '.join(f'{x},{y+rr.randint(-100,48)}' for x in range(-50,1101,60))
  return f'<polygon points="{pts} 1100,580 -50,580" fill="{fill}"/>'
 p += [hills(340,mid),hills(390,far),hills(478,dark)]
 if any(k in sid for k in ('mine','cavern','crypt','prison')):
  p.append(f'<path d="M0 0 H1000 V580 L850 500 Q840 160 500 145 Q150 175 155 510 L0 580Z" fill="{dark}"/><path d="M230 510 V285 L770 285 V510 M200 285 H800" fill="none" stroke="{far}" stroke-width="22"/>')
 elif any(k in sid for k in ('canyon','ridge','ravine','trail','rift','horizon','gate','outskirts')):
  for i in range(10):
   x=rr.randint(0,1000);y=rr.randint(475,580);r=rr.randint(15,55);p.append(f'<path d="M{x-r} {y}l{r*.6} {-r*.6} {r*.8} {-r*.13} {r*.6} {r*.73}z" fill="{mid}" opacity=".6"/>')
  if sid in ('rift_crossing','black_sundown_gate'):p.append('<ellipse cx="530" cy="320" rx="70" ry="172" fill="#8f9db3" opacity=".3" stroke="#dac8c0" stroke-width="8"/>')
 elif any(k in sid for k in ('station','train','depot','junction','coal_yard')):
  p.append(f'<path d="M50 580 L480 395 M950 580 L520 395" stroke="{mid}" stroke-width="8"/><path d="M80 560 H920 M190 514 H810 M305 468 H695" stroke="{far}" stroke-width="9"/>')
  p.append(f'<rect x="80" y="280" width="310" height="165" fill="{dark}"/><path d="M52 281L235 205L420 281Z" fill="{far}"/><rect x="125" y="315" width="45" height="56" fill="#d7ad68" opacity=".7"/>')
 elif any(k in sid for k in ('cemetery','bone_orchard','churchyard','farm')):
  for i in range(13):
   x=rr.randint(15,985);y=rr.randint(390,550);sz=rr.randint(45,105)
   p.append(f'<path d="M{x} {y}v-{sz}l-{sz*.24} -{sz*.22} M{x} {y-sz*.7}l{sz*.3} -{sz*.37}" stroke="{dark}" stroke-width="{max(3,sz//13)}" fill="none"/>')
 else:
  for i,x in enumerate(range(45,930,144)):
   y=rr.randint(275,365);width=rr.randint(100,160);h=rr.randint(100,175)
   p.append(f'<rect x="{x}" y="{y}" width="{width}" height="{h}" fill="{dark}"/><path d="M{x-10} {y}L{x+width/2} {y-55}L{x+width+10} {y}Z" fill="{far}"/>')
   for j in (20,65):p.append(f'<rect x="{x+j}" y="{y+25}" width="26" height="42" fill="#d7ad68" opacity="{rr.uniform(.16,.65):.2f}"/>')
 for i in range(18):
  y=rr.randint(395,555);x=rr.randint(0,750);p.append(f'<path d="M{x} {y}q90 -8 200 3" fill="none" stroke="{mid}" stroke-width="5" opacity=".25"/>')
 p.append('</svg>');return ''.join(p)
for sid in SCENES:(A/(sid+'.svg')).write_text(svg(sid))
preview=svg('mercys_end').replace('</svg>','<rect x="30" y="406" rx="18" width="940" height="144" fill="#252127" opacity=".9"/><text x="500" y="473" text-anchor="middle" fill="#e2c89b" font-family="serif" font-size="54" font-weight="700">DEAD MAN’S FRONTIER</text><text x="500" y="511" text-anchor="middle" fill="#c19d87" font-family="sans-serif" font-size="21" letter-spacing="5">BEYOND THE LAST HORIZON</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><rect width="160" height="160" rx="32" fill="#30272a"/><circle cx="80" cy="80" r="63" stroke="#c9a46e" stroke-width="3" fill="none"/><circle cx="80" cy="65" r="36" fill="#93665c"/><path d="M20 112Q50 84 80 96T140 112V135H20Z" fill="#c3a778"/><path d="M72 25h16v56H72z" fill="#362e32"/><path d="M49 48h62v13H49z" fill="#362e32"/><path d="M42 110H118" stroke="#90a5bb" stroke-width="3"/></svg>')
# Scene, catalog and world visible text have dedicated DE entries; all actual
# visual prompts remain English as expected by ComfyUI.
for n,d in rows('''Trail Marks|Pfadmarken
Training Points|Trainingspunkte
Growth Points|Wachstumspunkte
Experience|Erfahrung
Faction Favor|Fraktionsgunst
Daily Bounty Board|Tägliche Kopfgeldtafel
Weekly Bounty Board|Wöchentliche Kopfgeldtafel
Daily Supplies|Tägliche Vorräte
Frontier Exchange|Grenzhandel
Frontier Allegiances|Grenzbündnisse
Hideout|Versteck
Recruitment Office|Rekrutierungsbüro
Frontier Training|Grenztraining
The Showdown|Der Showdown
Frontier Survival|Grenzüberleben
Haunted Locations|Spukschauplätze
Frontier Calamities|Grenzkatastrophen
Showdown Duel|Showdown-Duell
Daily Haunted Location|Täglicher Spukschauplatz
Weekly Showdown|Wöchentlicher Showdown
Weekly Allegiance Trial|Wöchentliche Bündnisprüfung
Frontier Bounty Notice|Grenzsteckbrief'''):tr(n,d)
write(DATA/'de.json',DE)
print('FRONTIER:',len(species),'species',sum(len(p['subtypes']) for p in species.values()),'variants',len(SCENES),'scenes',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m.get('encounter',[])) for c in campaign for m in c['missions']),'encounters',len(bos),'bosses',len(raids),'raids',len(g['sets']),'sets',len(eq),'bases and catalog entries',len(craft['recipes']),'recipes',len(world['expeditions']),'routes')
