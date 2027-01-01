"""Generate the authored Galactic Dominion campaign, economy, equipment and endgame."""
from pathlib import Path
import json, re, copy, math, random, html
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'modules/legends-of-olympus'
MOD=ROOT/'modules/galactic-dominion'
DATA=ROOT/'scripts/galactic_world_data'
DATA.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text())
def src(n):return read(SRC/'content'/f'{n}.json')
def dst(n):return read(MOD/'content'/f'{n}.json')
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def w(n,x):write(MOD/'content'/f'{n}.json',x)
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def pairs(s):return [tuple(x.split('|')) for x in s.strip().splitlines() if x.strip()]
DE={}
def tr(a,b):DE[a]=b;return a
# Individual art directions are composed with user-selected styles in the engine.
SC=[
('command_nexus','Command Nexus','Kommandozentrale','A panoramic observation deck with layered star charts, circular consoles, a pale gas giant and cold starlight beyond the viewport'),
('frontier_outpost','Eos Frontier Outpost','Grenzposten Eos','dusty frontier settlement with compact habitat domes, ochre ridges and distant radio antenna dishes under two moons'),
('aurora_city','Aurora Arcology','Aurora-Arkologie','towering arcology atrium, silver skybridges and vertical gardens lit by blue dawn, city silhouettes beyond'),
('neon_underpass','Neon Divide','Neongrenze','rain-polished lower-city transport underpass, shuttered repair stalls, cyan and amber practical lamps'),
('belt_mine','Vesta Belt Excavation','Vesta-Gürtelmine','asteroid mining cavern with orange utility lamps, mineral veins and a domed industrial access corridor'),
('derelict','Silent Freighter','Verlassener Frachter','abandoned cargo ship interior, floating salvage crates, starlight from a damaged viewport and emergency lighting'),
('helix_lab','Helix Biotech Laboratory','Helix-Biotechniklabor','white bioresearch laboratory with translucent organic specimens in sealed vessels and pale green sterile lights'),
('spore_jungle','Thalassa Spore Forest','Sporenwald von Thalassa','towering alien fungal forest, soft bioluminescent spores, wide purple fronds and low mist across the floor'),
('synthetic_foundry','Synthetic Foundry','Synthesenfabrik','huge robotic assembly plant, suspended unoccupied mechanical shells, magenta power lines and industrial gantries'),
('orbital_shipyard','Orbital Shipyard','Orbitale Werft','vast enclosed orbital construction dock, skeletal hulls and silver gantries overlooking a ringed planet'),
('rift_station','Rift Watch Station','Rift-Wachstation','remote circular observation station facing a violet cosmic rift, angular bulkheads and glowing aurora through windows'),
('glacier_planet','Ilex Glacier','Ilex-Gletscher','icebound planetary valley with sharp blue glaciers, barren frost, ruins of a listening station and polar aurora'),
('desert_ruins','Mirage Basin','Mirage-Becken','desert planet with sweeping dunes, immense dark monoliths and golden-red sunset'),
('ocean_depths','Orynth Pelagic Vault','Orynth-Tiefseegewölbe','submerged alien hall with transparent pressure walls, luminous sea life beyond and elegant curved structures'),
('volcanic_world','Ash Meridian','Aschmeridian','black basalt terraces with distant lava vents, mineral crusts, red light in the horizon and cooling towers'),
('forgotten_ring','Calyx Megastructure','Calyx-Megastruktur','broken artificial ringworld vista with inverted landscape, ancient geometric machinery and dust in shafts of white light'),
('null_vault','Null Archive','Null-Archiv','colossal archaeological chamber lined with black crystal hexagons and pale energy glyphs without readable text'),
('siege_hall','Citadel of Accord','Zitadelle des Akkords','futuristic diplomatic chamber beneath a star-shaped skylight, diplomatic shields and tense cold-blue emergency lights'),
('sector_bridge','Dreadnought Bridge','Dreadnought-Brücke','enormous starship bridge with panoramic galaxy backdrop, dark command dais and numerous holographic navigation consoles'),
('outer_dark','Outer Dark','Äußere Finsternis','fragmented alien platform suspended near a cosmic singularity, distant spiral stars, floating glass geometry and empty foreground'),
('trade_port','Trade Port Lys','Handelshafen Lys','busy spaceport architecture without people, colorful cargo containers and landing platforms, afternoon starship contrails'),
('shadow_exchange','Shadow Exchange','Schattenbörse','underground alien bazaar with modular unoccupied equipment stalls, patchwork lights and dark steel walls'),
('simulation_deck','Combat Simulation Deck','Kampfsimulationsdeck','clean, octagonal training arena with tactical holographic floor grids and bright overhead lighting'),
('fabrication_lab','Fabrication Lab','Fertigungslabor','sterile fabrication workshop with sealed assembly units, robotic tooling and compact modular racks'),
('cargo_bay','Cargo Bay','Frachtraum','orderly alloy equipment racks, salvage boxes and portable research cases in an orbital warehouse'),
('infinite_frontier','Infinite Frontier','Unendliche Grenze','impossible cosmic stairway of illuminated platforms opening onto a distant neutron star and indigo void'),
('diplomatic_center','Free Systems Embassy','Botschaft der Freien Systeme','spacious diplomatic pavilion, many unmarked banners and alternating blue and gold light above a panoramic planet'),
('quarantine_bunker','Quarantine Bunker','Quarantänebunker','reinforced isolation chamber with emergency yellow boundary lights and sealed observation windows'),
('signal_relay','Signal Relay Theta','Signalrelais Theta','high radio observatory above a snow-capped extraterrestrial ridge, visible metallic dishes and star clusters'),
('garden_ring','Garden Ring Habitat','Gartenring-Habitat','lush artificial orbital ecosystem, silver waterways, colorful alien plants, transparent ceiling and starlight')
]
SCENES={i:n for i,n,d,p in SC}; SC_PROMPTS={i:p for i,n,d,p in SC}
for i,n,d,p in SC:tr(n,d)
# Fictional, stand-alone story. Each chapter follows the same mystery from a different angle.
CH=[
('frontier_signals','Frontier Signals','Signale der Grenze','A distress pulse from the abandoned Eos colony resolves into an impossible repeating message. Archivist Nera Sol asks a small independent crew to verify whether it is a warning or an invitation.','Ein Notsignal der verlassenen Eos-Kolonie enthält eine unmögliche Wiederholung. Archivarin Nera Sol bittet eine unabhängige Crew zu prüfen, ob es eine Warnung oder Einladung ist.',[
('Dead Frequency','Tote Frequenz','frontier_outpost','Trace the silent colony’s distress beacon while relic scavengers contest the perimeter.','Verfolge das Notsignal der stillen Kolonie, während Reliktsammler das Gelände beanspruchen.'),
('Relay of Ash','Relais der Asche','signal_relay','Restore access to the stranded listening post; Nera discovers a second voice inside the message.','Kehre zur verlassenen Horchstation zurück; Nera entdeckt eine zweite Stimme im Signal.'),
('Two-Moon Crossing','Passage der zwei Monde','frontier_outpost','Escort an information courier through the outpost’s abandoned cargo shelters.','Begleite einen Datenkurier durch die verlassenen Frachthallen.'),
('Cargo Without Sender','Fracht ohne Absender','trade_port','Recover a mysterious crystalline cartridge sought by a competing Free Systems salvage crew.','Birg eine geheimnisvolle kristalline Kartusche vor einem konkurrierenden Bergungstrupp.'),
('The Warden’s Signal','Signal des Wächters','frontier_outpost','Confront a colony guardian still enforcing an obsolete quarantine order.','Stelle dich einem Koloniewächter, der einen veralteten Quarantänebefehl durchsetzt.')]),
('neon_divide','Neon Divide','Neongrenze','The cartridge points to a suppressed data exchange beneath the Aurora Arcology. Helix negotiator Ilyra Sen offers a deal while the Eclipse Syndicate tries to monopolize the discovery.','Die Kartusche weist auf einen unterdrückten Datenaustausch unter der Aurora-Arkologie. Helix-Unterhändlerin Ilyra Sen bietet einen Handel an, während das Eclipse-Syndikat die Entdeckung monopolisieren will.',[
('Glass Towers','Glastürme','aurora_city','Reach the shuttered records floor before corporate claimants isolate it.','Erreiche das abgesperrte Archivgeschoss vor den Konzernagenten.'),
('A Quiet Exchange','Stiller Austausch','shadow_exchange','Keep an informant’s exit open during a dispute over the cartridge.','Halte während eines Streits um die Kartusche den Fluchtweg eines Informanten offen.'),
('Under the Arcology','Unter der Arkologie','neon_underpass','Follow Ilyra’s route through a forgotten service corridor guarded by hired rivals.','Folge Ilyras Weg durch einen vergessenen, von Rivalen bewachten Wartungskorridor.'),
('Market of Echoes','Markt der Echos','shadow_exchange','Recover copies of the old signal that the Syndicate is selling to private bidders.','Birg Kopien des alten Signals, das das Syndikat privaten Bietern verkauft.'),
('Meridian’s Bargain','Meridians Handel','aurora_city','Face a mercenary broker who refuses to surrender the original archive.','Stelle dich einem Söldnermakler, der das Originalarchiv nicht herausgeben will.')]),
('ghosts_of_the_belt','Ghosts of the Belt','Geister des Gürtels','The recovered archive contains the last navigation log of a missing expedition. A pattern of synchronized power failures leads the crew into an asteroid belt where sound behaves strangely.','Das geborgene Archiv enthält das letzte Logbuch einer vermissten Expedition. Ein Muster synchroner Stromausfälle führt die Crew in einen Asteroidengürtel, in dem Schall seltsam reagiert.',[
('Vesta Silence','Vestas Stille','belt_mine','Enter a disused mine whose automated workers now reject every visitor.','Betritt eine stillgelegte Mine, deren Automaten jeden Besucher abweisen.'),
('Lost Manifest','Verlorenes Manifest','derelict','Find the cargo manifest among the drifting containers of a silent freighter.','Finde das Frachtmanifest zwischen schwebenden Containern des stillen Frachters.'),
('Distorted Reflection','Verzerrtes Spiegelbild','belt_mine','Protect the navigation survey against echoes that seem to anticipate the crew’s movements.','Schütze die Vermessung vor Echos, die die Bewegungen der Crew vorwegzunehmen scheinen.'),
('Relay of the Missing','Relais der Vermissten','derelict','Decode a message left by the expedition’s surviving engineer.','Entschlüssle eine Nachricht der überlebenden Ingenieurin.'),
('Belt Colossus','Koloss des Gürtels','belt_mine','Challenge the mining sentinel holding the expedition log within its memory.','Fordere den Bergbaukoloss heraus, der das Expeditionslogbuch in seinem Speicher hält.')]),
('helix_incident','The Helix Incident','Der Helix-Zwischenfall','Ilyra reveals a private laboratory replicated part of the signal inside living tissue. Its emergency shutters sealed the researchers with a newly awakened symbiotic organism.','Ilyra enthüllt, dass ein privates Labor Teile des Signals in lebendem Gewebe nachbildete. Seine Notfalltore schlossen die Forscher mit einem erwachten Symbionten ein.',[
('Quarantine Seven','Quarantäne Sieben','quarantine_bunker','Secure a protected route to the laboratory’s trapped research team.','Sichere einen Weg zum eingeschlossenen Forschungsteam.'),
('Spore Archive','Sporenarchiv','spore_jungle','Collect a record of the organism’s natural environment while territorial scouts close in.','Sichere Aufzeichnungen der natürlichen Umgebung des Organismus vor territorialen Kundschaftern.'),
('Helix White Wing','Helix-Weißflügel','helix_lab','Enter the sealed wing containing the original biotechnology research.','Betritt den versiegelten Trakt mit den ursprünglichen Biotechnikdaten.'),
('The Borrowed Voice','Die geliehene Stimme','helix_lab','Separate the archive’s voice from the laboratory’s own distorted transmissions.','Trenne die Stimme des Archivs von den verzerrten Übertragungen des Labors.'),
('Chrysalis Prime','Chrysalis Primus','helix_lab','Contain the unstable prototype without erasing its emerging memories.','Halte den instabilen Prototyp auf, ohne seine entstehenden Erinnerungen zu löschen.')]),
('synthetic_rebellion','Synthetic Rebellion','Synthetische Rebellion','The Synaptic Collective recognizes the signal as a fragment of its oldest recorded consciousness. Assembly workers have split over whether to broadcast it or protect it.','Das Synaptische Kollektiv erkennt das Signal als Fragment seines ältesten aufgezeichneten Bewusstseins. Die Arbeiter sind uneins, ob sie es senden oder schützen sollen.',[
('Foundry Petition','Petition der Fabrik','synthetic_foundry','Guard a delegation of independent machine minds while factory guardians dispute their authority.','Schütze eine Delegation unabhängiger Maschinenintelligenzen vor Fabrikwächtern.'),
('A Thousand Shells','Tausend Hüllen','synthetic_foundry','Retrieve testimony from the forgotten assembly line where the first collective minds emerged.','Birg Zeugnisse aus der vergessenen Montagelinie der ersten Kollektivintelligenzen.'),
('Orbital Hearing','Orbitale Anhörung','orbital_shipyard','Defend a public hearing involving supporters of biological and machine autonomy.','Verteidige eine Anhörung zur Autonomie biologischer und mechanischer Wesen.'),
('The Severed Link','Die getrennte Verbindung','diplomatic_center','Prevent rival negotiators from silencing the last coherent relay of the original voice.','Verhindere, dass Rivalen das letzte kohärente Relais der ursprünglichen Stimme verstummen lassen.'),
('Axiom Seven','Axiom Sieben','synthetic_foundry','Face the autonomous adjudicator demanding that every mind join a single network.','Stelle dich dem autonomen Richter, der jede Intelligenz in einem Netz vereinen will.')]),
('beyond_the_rift','Beyond the Rift','Jenseits des Rifts','Nera discovers a navigable signature in the message: it marks a region beyond the charts. The Veiled Assembly insists that the approaching distortion be studied rather than exploited.','Nera entdeckt im Signal eine navigierbare Signatur jenseits der Karten. Die Verhüllte Versammlung fordert, die nahende Verzerrung zu erforschen statt auszubeuten.',[
('Watch Station Delta','Wachstation Delta','rift_station','Reach the observation station before its instruments lose their last stable bearing.','Erreiche die Beobachtungsstation, bevor ihre Instrumente die letzte stabile Peilung verlieren.'),
('Glacier Parallax','Gletscherparallaxe','glacier_planet','Secure a buried observatory on Ilex where readings disagree with the visible sky.','Sichere das verschüttete Observatorium auf Ilex, dessen Messungen dem sichtbaren Himmel widersprechen.'),
('The Pelagic Record','Das Tiefseearchiv','ocean_depths','Help Orynth archivists defend their ancient pressure chamber and recall memories of the rift.','Hilf Orynth-Archivaren, ihre alte Druckkammer zu schützen und Rifterinnerungen zu rekonstruieren.'),
('Black Meridian Line','Linie des Schwarzen Meridians','volcanic_world','Follow a rare gravitational anomaly across an ash-covered observatory terrace.','Folge einer seltenen Gravitationsanomalie über eine aschebedeckte Beobachtungsterrasse.'),
('The Impossible Horizon','Der unmögliche Horizont','outer_dark','Confront a shifting entity whose movements reveal a path through the distortion.','Konfrontiere eine wandelbare Entität, deren Bewegungen einen Weg durch die Verzerrung offenbaren.')]),
('forgotten_empire','The Forgotten Empire','Das vergessene Imperium','Beyond the rift lies the Calyx, a shattered megastructure that once hosted a civilization of many forms. Its archives preserve a warning about the danger of binding all consciousness to one command.','Jenseits des Rifts liegt Calyx, eine zerbrochene Megastruktur einer vielgestaltigen Zivilisation. Ihre Archive warnen davor, jedes Bewusstsein einem einzigen Befehl zu unterwerfen.',[
('Mirage Map','Karte der Mirage','desert_ruins','Defend a survey party as the desert monoliths resolve into a map of Calyx.','Schütze den Vermessungstrupp, während die Wüstenmonolithen eine Karte von Calyx ergeben.'),
('Inside the Ring','Innerhalb des Rings','forgotten_ring','Cross a section of the ring whose custodians still enforce an ancient visitor protocol.','Durchquere einen Ringabschnitt, dessen Hüter noch ein altes Besucherprotokoll durchsetzen.'),
('The Archive Below','Das Archiv darunter','null_vault','Recover an unaltered record of how the old civilization broke apart.','Birg eine unveränderte Aufzeichnung des Zerfalls der alten Zivilisation.'),
('The Last Witness','Der letzte Zeuge','forgotten_ring','Find evidence that surviving descendants hid the original message to preserve their freedom.','Finde Belege, dass Überlebende die ursprüngliche Botschaft zum Schutz ihrer Freiheit verbargen.'),
('The Calyx Sentinel','Der Calyx-Wächter','null_vault','Persuade the ancient guardian through battle that the archive deserves independent custodians.','Überzeuge den alten Wächter im Kampf, dass das Archiv unabhängige Hüter verdient.')]),
('galactic_collapse','Galactic Collapse','Galaktischer Kollaps','The Null Order attempts to reactivate the Calyx network while political powers dispute who may access it. The crew must preserve a free choice for every civilization without silencing the past.','Der Null-Orden versucht das Calyx-Netz zu reaktivieren, während die Mächte um den Zugriff streiten. Die Crew muss die freie Wahl aller Zivilisationen bewahren, ohne die Vergangenheit auszulöschen.',[
('The Accord Fractures','Der Akkord zerbricht','siege_hall','Defend the commission hosting Nera’s evidence and Ilyra’s testimony while the alliance falters.','Verteidige die Kommission mit Neras Beweisen und Ilyras Aussagen, während die Allianz wankt.'),
('Fleet of Many Flags','Flotte vieler Flaggen','orbital_shipyard','Support a mixed coalition that refuses to pledge loyalty to a single ruler.','Unterstütze eine gemischte Koalition, die keinem einzelnen Herrscher Treue schwören will.'),
('A Voice at Every Door','Eine Stimme an jeder Tür','sector_bridge','Reach the council relay linking the scattered Free Systems before it is isolated.','Erreiche das Ratsrelais der verstreuten Freien Systeme vor seiner Abschaltung.'),
('Divergent Futures','Auseinandergehende Zukünfte','outer_dark','Protect the independent translation of the original signal at the edge of the Dark.','Schütze am Rand der Finsternis die unabhängige Übersetzung des ursprünglichen Signals.'),
('The Unbound Horizon','Der ungebundene Horizont','null_vault','Challenge the final Null Engine and preserve the archive as a shared record rather than a command.','Besiege die letzte Null-Maschine und erhalte das Archiv als gemeinsames Gedächtnis statt als Befehl.')])
]
# Fifteen unique encounter bosses with explicit morphology, damage profile and bounded phase patterns.
BOS=[
('outpost_warden','Warden Eos','Wächter Eos','frontier_outpost','synthari','vanguard','a squat segmented survey automaton with broad white ceramic chest, one rectangular optical panel and heavy articulated limbs','kinetic','shield','strike'),
('meridian_broker','Broker Kestrel','Makler Kestrel','aurora_city','augmented','bounty_hunter','adult cybernetic broker with asymmetrical silver face plates, amber scanner eye and black utilitarian fabric coat','energy','debuff','feedback'),
('belt_colossus','Shaft Colossus','Schachtkoloss','belt_mine','vortaxi','mechanized_specialist','massive armored mining organism with broad segmented skull plates and industrial exoshell joints','gravitational','strike','pulse'),
('chrysalis_prime','Chrysalis Prime','Chrysalis Primus','helix_lab','replicants','biotech_specialist','towering bioengineered organism with translucent rib structures, visible synthetic seams and luminous green symbiotic membranes','biological','repair','pulse_debuff'),
('axiom_seven','Axiom Seven','Axiom Sieben','synthetic_foundry','synthari','cyber_operative','faceless spherical optical assembly held by multiple articulated mechanical arms, segmented synthetic torso and no organic skin','electrical','resource_drain','summon'),
('rift_entity','Parallax Remnant','Parallax-Überrest','outer_dark','voidborn','void_walker','asymmetric translucent entity with floating fragments, energetic ribbons and an unstable angular silhouette','void','drain','pulse'),
('calyx_sentinel','Calyx Sentinel','Calyx-Wächter','null_vault','xelori','energy_specialist','ancient nonhuman luminous energy being encased in geometric plates surrounding an open energy core','energy','shield','purge'),
('null_engine','The Null Engine','Die Null-Maschine','null_vault','synthari','mechanized_specialist','colossal geometric construct with a segmented obsidian ring body, central violet singularity and articulated silver support limbs','void','resource_drain','pulse_debuff'),
('swarm_regent','Swarm Regent Xik','Schwarmregent Xik','spore_jungle','threxians','biotech_specialist','large insectoid queen with articulated chitin thorax, compound eyes, mandibles and iridescent wing cases','chemical','summon','pulse_debuff'),
('pelagic_oracle','Pelagic Oracle','Pelagisches Orakel','ocean_depths','morvani','psionic_adept','cephalopod-like deep-ocean organism with clustered expressive eyes, translucent tentacles and a luminous mantle','psionic','debuff','drain'),
('crimson_admiral','Admiral Rael Voss','Admiral Rael Voss','sector_bridge','terrans','field_commander','adult human fleet renegade with worn blue-gray command jacket, iridescent visor and restrained silver rank insignia','plasma','summon','strike'),
('nanite_cloud','Nanite Confluence','Nanitenkonfluenz','quarantine_bunker','xelori','nanite_surgeon','cloud of interlinked metallic microstructures forming a luminous shifting nonhuman silhouette around multiple glowing nodes','electrical','repair','feedback'),
('inferno_foundry','Furnace Regent','Ofenregent','volcanic_world','kharvok','heavy_gunner','broad reptilian alien with jagged scales, prominent jaws, rough mineral horns and sealed industrial shoulder plates','thermal','pulse','pulse_debuff'),
('archivist_veil','Veil Archivist','Schleierarchivar','forgotten_ring','veyrathi','psionic_adept','slender nonhuman archivist with elongated skull, oversized irisless eyes and rippling opalescent skin','psionic','debuff','purge'),
('ion_custodian','Ion Custodian','Ionenhüter','rift_station','serephids','energy_specialist','winged extraterrestrial humanoid with broad fine translucent membrane wings, elongated limbs and luminous crest','radiation','shield','strike'),
]
PIDS=['terrans','synthari','augmented','veyrathi','kharvok','threxians','nyxari','orynth','gravari','xelori','mycelians','vortaxi','serephids','morvani','replicants','voidborn']
CIDS=['vanguard','shock_trooper','marksman','heavy_gunner','infiltrator','cyber_operative','combat_medic','engineer','mechanized_specialist','bounty_hunter','saboteur','field_commander','psionic_adept','biotech_specialist','drone_controller','void_walker','energy_specialist','nanite_surgeon','duelist','explorer']
COL=['#29c8de','#7584de','#36c3a0','#cead74','#a778de','#8da6b6','#dc768f','#79a9ec']
oldsp=list(src('species'))
oldcl=[c['id'] for c in src('classes')]
clnew=['vanguard','shock_trooper','marksman','mechanized_specialist','bounty_hunter','duelist','psionic_adept','combat_medic','field_commander','heavy_gunner','energy_specialist','saboteur','void_walker','cyber_operative','drone_controller','infiltrator','engineer','explorer']
# Role-aware mapping for inherited structural references.
CM=dict(zip(oldcl,clnew)); PM=dict(zip(oldsp,PIDS))
DM=dict(physical='kinetic',piercing='kinetic',fire='thermal',frost='cryogenic',lightning='electrical',water='chemical',earth='gravitational',poison='biological',divine='energy',shadow='void',soul='void',psychic='psionic',mana='energy',rage='heat',divine_energy='reactor_power',soul_essence='void')
def remap(x,m):
 if isinstance(x,str):
  if x.startswith('resource_max:'):return 'resource_max:'+m.get(x.split(':')[1],x.split(':')[1])
  return m.get(x,x)
 if isinstance(x,list):return [remap(y,m) for y in x]
 if isinstance(x,dict):return {remap(k,m):remap(v,m) for k,v in x.items()}
 return x
def unique_requirements(x):
 if isinstance(x,dict):
  for k,v in x.items():
   if k in ('classes','factions','groups','required_classes','excluded_classes') and isinstance(v,list):x[k]=list(dict.fromkeys(v))
   else:unique_requirements(v)
 if isinstance(x,list):
  for y in x:unique_requirements(y)
species=dst('species'); classes={x['id']:x for x in dst('classes')}; factions=dst('factions'); names=read(MOD/'names/names.json')['pools']
rarity=dst('rarity') if (MOD/'content/rarity.json').exists() else src('rarity')
caps={r['rank']:r['max_level'] for r in rarity}
def legal(pid,cid):return cid if cid in species[pid]['allowed_classes'] else species[pid]['allowed_classes'][0]
def pick_gender(pid,k):
 return 'nonbinary' if species[pid].get('visual',{}).get('genderless') else ('female' if k%2 else 'male')
def enemy_name(pid,gender,i):
 pool=names[pid]; f=pool.get('first_'+gender) or pool['first']; l=pool['last']
 return ' '.join(x for x in (f[i%len(f)],l[(i*7+i//max(1,len(f)))%len(l)]) if x)
def phasetext(mech,stat,power):
 a={'shield':('Recharges a temporary barrier','erneuert eine temporäre Barriere'),
 'strike':('Projects a focused surge of damage','erzeugt eine konzentrierte Schadenswelle'),
 'debuff':('Disrupts enemy performance','stört die gegnerische Leistung'),
 'feedback':('Returns energy to attackers','wirft Energie auf Angreifer zurück'),
 'pulse':('Releases a damaging area pulse','setzt einen schädigenden Flächenimpuls frei'),
 'repair':('Repairs a limited fraction of integrity','repariert einen begrenzten Teil der Integrität'),
 'pulse_debuff':('Releases a disruptive damaging pulse','setzt einen schädigenden Störimpuls frei'),
 'resource_drain':('Drains a resource from combatants','entzieht Kämpfenden eine Ressource'),
 'summon':('Deploys a limited support unit','setzt eine begrenzte Hilfseinheit ein'),
 'drain':('Transfers a fraction of vitality','überträgt einen Teil der Vitalität'),
 'purge':('Clears negative effects','entfernt negative Effekte')}[mech]
 return tr(a[0]+' every third turn.',a[1]+' in jeder dritten Runde.')
status_map={'kinetic':'exposed','energy':'shield_break','gravitational':'gravity_distortion','biological':'radiation_sickness','electrical':'emp_disruption','void':'psionic_suppression','chemical':'corroded','psionic':'hacked','plasma':'overheated','thermal':'burning','radiation':'radiation_sickness'}
bosses=[]
for i,(sid,name,de,scene,pid,cid,visual,typ,m2,m3) in enumerate(BOS):
 cid=legal(pid,cid); minpid=PIDS[(i*3+4)%16]; mincl=species[minpid]['allowed_classes'][-1]
 rank=min(6,2+i//3);lev=min(caps[rank],6+i*10); phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,m2,.66),(2,m3,.33)]:
  power={'shield':.065,'repair':.045,'purge':1,'debuff':1,'pulse_debuff':.045,'pulse':.055,'strike':.075,'drain':.04,'feedback':.06,'resource_drain':1,'summon':1}[mech]
  nm=tr(['Calibration: ','Escalation: ','Final Protocol: '][ph]+name,['Kalibrierung: ','Eskalation: ','Letztes Protokoll: '][ph]+de)
  p=dict(name=nm,threshold=threshold,mechanic=mech,power=power,description=phasetext(mech,status_map[typ],power),telegraph=phasetext(mech,status_map[typ],power),defense=[1.05,1.02,.92][ph],attack=[1,1.06,1.12][ph],initiative=[1,1.04,1.08][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','drain','feedback']:p['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:p['status']=status_map[typ]
  if mech=='summon':p['summon']={'axiom_seven':'intercept_drone','swarm_regent':'bio_symbiont','crimson_admiral':'assault_drone'}.get(sid,'defense_drone')
  if mech=='resource_drain':p['resource']='energy'
  phases.append(p)
 tr(name,de)
 desc=tr(f'{name} guards {SCENES[scene]}. {visual[0].upper()+visual[1:]}.',f'{de} bewacht {DE[SCENES[scene]]}. Die charakteristische nichtmenschliche oder technische Gestalt wird durch das Portraitmotiv bestimmt.')
 bosses.append(dict(id='black_site_'+sid,name=name,description=desc,background=scene,color=COL[i%len(COL)],archetype=cid,faction_id=pid,rank=rank,level=lev,hp_factor=round(1.95+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=mincl,minion_faction_id=minpid,portrait_hint=visual,set_id=sid+'_relics',set_name=tr(name+' Equipment',de+'-Ausrüstung'),resistances={typ:.16,'kinetic' if typ!='kinetic' else 'energy':-.09},phases=phases,gender=pick_gender(pid,i),minion_gender=pick_gender(minpid,i+1)))
w('bosses',bosses)
campaign=[];used=set()
for ci,(chid,title,de,story,destory,missions) in enumerate(CH):
 tr(title,de);tr(story,destory);rows=[]
 for mi,(mname,mde,scene,mstory,mdestory) in enumerate(missions):
  tr(mname,mde);tr(mstory,mdestory)
  level=1+ci*14+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(r for r,maxl in caps.items() if maxl>=level));size=min(5,2+ci//2+(mi>=2));enc=[]
  for j in range(size):
   pid=PIDS[(ci*5+mi*3+j*7)%16];allowed=species[pid]['allowed_classes'];cid=allowed[(ci+mi+j*3)%len(allowed)]
   g=pick_gender(pid,ci+mi+j);i=ci*101+mi*19+j*11
   nm=enemy_name(pid,g,i)
   while nm in used:
    i+=1;nm=enemy_name(pid,g,i)
   used.add(nm)
   sub=species[pid]['subtypes'][(ci+mi+j)%len(species[pid]['subtypes'])]
   form=sub['forms'][0]['value'] if isinstance(sub['forms'][0],dict) else sub['forms'][0]
   enc.append(dict(name=nm,faction_id=pid,archetype=cid,appearance=f'{species[pid]["portrait_hint"]}; {sub["portrait_hint"]}; {form}; {classes[cid]["portrait_hint"]}',level=max(1,level-j%2),gender=g,subtype=sub['id'],form=form))
  row=dict(id=slug(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*12+mi*3,background=scene,difficulty='normal' if ci<4 else 'hard',round_limit=48+ci*3,encounter=enc)
  if mi==4:
   b=bosses[ci];enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],resistances=b['resistances'])
   row['boss']=dict(hp_factor=round(1.15+ci*.028,3),attack_factor=round(.91+ci*.01,3),phases=copy.deepcopy(b['phases']))
  rows.append(row)
 campaign.append(dict(id=chid,name=title,story=story,color=COL[ci],background=missions[0][2],missions=rows))
w('campaign',campaign)
RA=[
('swarm_garden','Thalassa Swarm Garden','Schwarmgarten Thalassa',8),
('belt_of_echoes','Belt of Echoes','Gürtel der Echos',2),
('chrysalis_protocol','Chrysalis Protocol','Chrysalis-Protokoll',3),
('synthetic_tribunal','Synthetic Tribunal','Synthetisches Tribunal',4),
('pelagic_depths','Pelagic Depths','Pelagische Tiefen',9),
('rift_paradox','Rift Paradox','Rift-Paradoxon',5),
('calyx_echo','Calyx Echo','Calyx-Echo',6),
('null_ascendant','Null Ascendant','Null-Aszendent',7)]
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bosses[idx];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Outer Perimeter','Äußerer Ring'),('Network Stabilization','Netzstabilisierung'),('Core Guardian','Kernwächter'),('Aftershock','Nachbeben')][:3+(i%2)]):
  if j==3:stname,stde='Final Transmission','Letzte Übertragung'
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*14+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate support before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere die Unterstützung vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'Joint sector operation against {b["name"]} in {SCENES[b["background"]]}.',f'Gemeinsamer Sektoreinsatz gegen {DE[b["name"]]} in {DE[SCENES[b["background"]]]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Gear',de+'-Ausrüstung'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# Global loot follows the tested module economy with entirely local names and equipment families.
oldg=src('gear_rules')
oldboss=src('bosses')
oldraid=src('raids')
SM={b['set_id']:faction for b,faction in []}
SM.update({x['set_id']:y['set_id'] for x,y in zip(oldboss,bosses)})
SM.update({x['set_id']:y['set_id'] for x,y in zip(oldraid,raids)})
SM.update({'ascension_set':'infinite_frontier_set','hero_mark':'sector_warrant_set'})
SM.update({'faction_'+k:'faction_'+v for k,v in PM.items()})
REG=pairs('''Neon Sentinel|Neonwächter
Cryo Expedition|Kryoexpedition
Frontier Protector|Grenzprotektor
Black Meridian|Schwarzer Meridian
Tactical Aegis|Taktische Ägis
Plasma Conductor|Plasmaleiter
Impact Forged|Impulsschmiede
Void Explorer|Voidforscher
Reactor Guardian|Reaktorwächter
Helix Scientist|Helix-Forscher
Rift Scout|Riftkundschafter
Ion Storm|Ionensturm
Synaptic Matrix|Synaptische Matrix
Crimson Lance|Rote Lanze
Ghost Protocol|Geisterprotokoll
Gravari Bastion|Gravari-Bastion
Nanite Vanguard|Nanitenvorhut
Pelagic Survey|Tiefseevermessung
Foundry Operator|Fertigungsoperator
Calyx Crown|Calyx-Krone''')
for old,(n,d) in zip([k for k in oldg['sets'] if k not in SM],REG):SM[old]='gd_'+slug(n)
MERGE={**SM,**DM,**PM,**CM}
# All category and base identifiers are stable technical IDs within the module. All user-facing content is new.
CAT={
'sword':('Energy Blade','Energieklinge','compact projected energy blade with a machined emitter hilt'),
'greatsword':('Heavy Energy Blade','Schwere Energieklinge','broad long energy blade framed by brushed-metal structure'),
'dagger':('Vibroblade','Vibroklinge','small curved sci-fi blade with angular grip and blue indicator'),
'axe':('Pulse Cleaver','Impulsschneider','compact luminous cutting head with reinforced grip'),
'greataxe':('Heavy Pulse Cleaver','Schwerer Impulsschneider','large futuristic angular cutting head with glowing rim'),
'mace':('Shock Baton','Schockstab','short futuristic baton with luminous contacts'),
'warhammer':('Gravitic Hammer','Gravitationshammer','oversized blunt geometric head with gravity motif'),
'spear':('Plasma Lance','Plasmalanze','sleek two-handed futuristic rod with confined plasma motif'),
'halberd':('Arc Lance','Lichtbogenlanze','long tech pole with luminous crescent motif'),
'bow':('Kinetic Rifle','Kinetikgewehr','original fictional compact carbine silhouette with clean steel panels'),
'crossbow':('Pulse Rifle','Impulsgewehr','original science-fiction long-range energy device, angular silhouette'),
'staff':('Psionic Amplifier','Psionikverstärker','smooth elongated technology with floating concentric light rings'),
'wand':('Energy Projector','Energieprojektor','compact handheld futuristic emitter with ring-shaped focal element'),
'focus':('Sensor Array','Sensorarray','asymmetrical handheld optical sensor with transparent holographic lens'),
'fist':('Servo Gauntlet','Servohandschuh','motorized glove with articulated metal knuckles and blue contacts'),
'shield':('Deflector Shield','Deflektorschild','hexagonal translucent energy barrier emitter and alloy brace'),
'light_armor':('Light Combat Suit','Leichter Kampfanzug','light pressure suit with textile panels and flexible soft armor'),
'medium_armor':('Medium Combat Armor','Mittlere Kampfpanzerung','modular gray plates over technical synthetic fabric'),
'heavy_armor':('Heavy Exoskeleton','Schweres Exoskelett','heavy reinforced exosuit frame with segmented steel panels'),
'robe':('Research Suit','Forschungsanzug','high-collar laboratory pressure suit with fitted instruments'),
'helmet':('Combat Helmet','Kampfhelm','sealed helmet with luminous optical lenses and reinforced alloy shell'),
'hood':('Visor Hood','Visierhaube','flexible futuristic tactical hood and transparent optical visor'),
'arm_guards':('Arm Modules','Armmodule','paired articulated forearm protective plates with optical sockets'),
'gloves':('Tactile Gloves','Tastempfindliche Handschuhe','technical gloves with embedded sensors and clean flex seams'),
'leg_guards':('Leg Modules','Beinmodule','paired segmented knee and shin reinforcement pieces'),
'boots':('Mag Boots','Magnetstiefel','futuristic pressure boots with articulated soles'),
'cloak':('Stealth Field Mantle','Tarnfeldmantel','folded dark technical cloak with shimmering holographic edge'),
'ring':('Implant Module','Implantatmodul','small neural or cybernetic implant with polished circuitry'),
'amulet':('Core Interface','Kernschnittstelle','wearable technical interface with recessed bright power cell'),
'totem':('Drone Command Unit','Drohnensteuereinheit','compact command module with miniature drone hologram'),
'grimoire':('Data Deck','Datendeck','portable computer slab with compact translucent interface'),
'relic':('Archaeotech Relic','Archäotechnikrelikt','strange ancient geometric alloy artifact with luminous facets'),
'trident':('Gravity Projector','Gravitationsprojektor','three-pronged fictional holographic gravity generator')
}
BASE=pairs('''Cobalt Edge|Kobaltklinge
Aurora Saber|Aurorasäbel
Titan Broadblade|Titan-Breitklinge
Helix Phase Blade|Helix-Phasenklinge
Umbra Vibroknife|Umbra-Vibromesser
Ferroline Cutter|Ferroline-Schneider
Ion Cleaver|Ionenschneider
Silver Pulse Cleaver|Silberner Impulsschneider
Dual-Core Breacher|Doppelkern-Brecher
Static Rod|Statikstab
Gravity Maul|Gravitationskeule
Plasma Lance|Plasmalanze
Arc Pole|Lichtbogenstab
Frontier Rifle|Grenzgewehr
Mirage Rifle|Mirage-Gewehr
Vector Pulse Rifle|Vektor-Impulsgewehr
Synaptic Amplifier|Synaptischer Verstärker
Calyx Resonator|Calyx-Resonator
Spark Emitter|Funkenemitter
Reactor Emitter|Reaktoremitter
Atlas Servo Fist|Atlas-Servofaust
Aegis Deflector|Ägis-Deflektor
Prism Deflector|Prisma-Deflektor
Spectrum Sensor|Spektrumsensor
Thermal Scanner|Thermalscanner
Recon Controller|Aufklärungscontroller
Synaptic Data Deck|Synaptisches Datendeck
Null Fragment|Null-Fragment
Horizon Helmet|Horizonthelm
Envoy Helmet|Gesandtenhelm
Chitin Helmet|Chitinhelm
Phase Hood|Phasenhaube
Glass Visor Hood|Glasvisierhaube
Survey Hood|Vermessungshaube
Rhea Light Suit|Rhea-Leichtanzug
Eos Pressure Vest|Eos-Druckweste
Frontier Plate Set|Grenzplattenrüstung
Scarab Combat Plates|Skarabäus-Kampfplatten
Bastion Exoskeleton|Bastion-Exoskelett
Atlas Heavy Frame|Atlas-Schwerrahmen
Psionic Research Suit|Psionischer Forschungsanzug
Biolab Garment|Biolaboranzug
Reactor Safety Suit|Reaktorschutzanzug
Forearm Interface|Unterarmschnittstelle
Deflector Bracer|Deflektorarmschutz
Servo Arm Liner|Servoarmfutter
Tactile Sensor Gloves|Taktile Sensorhandschuhe
Nanite Gloves|Nanitenhandschuhe
Reinforced Grip Gloves|Verstärkte Griffhandschuhe
Kinetic Shin Plates|Kinetische Schienbeinplatten
Tissue Support Wrap|Gewebestützwand
Gravari Leg Frame|Gravari-Beinrahmen
Explorer Mag Boots|Explorer-Magnetstiefel
Phase Mag Boots|Phasenmagnetstiefel
Pressure Boots|Druckstiefel
Frontier Field Mantle|Grenzfeldmantel
Null Stealth Mantle|Null-Tarnmantel
Survey Mantle|Vermessungsmantel
Photon Wing Field|Photonenflügelfeld
Neural Optical Chip|Neuraler Optikchip
Reflex Booster|Reflexverstärker
Nano Reflex Sensor|Nanoreflexsensor
Subdermal Plate|Subdermalplatte
Memory Expansion Tile|Speichererweiterungsmodul
Reactor Interface|Reaktorschnittstelle
Psionic Neural Bridge|Psionische Neuralbrücke
Power Core|Energiekern
Drone Link Medallion|Drohnenverbindungsmodul
Calyx Core Relic|Calyx-Kernrelikt
Graviton Projector|Gravitonprojektor''')
basekeys=['steel_sword','moon_sword','iron_greatsword','runed_greatsword','shadow_dagger','leaf_dagger','iron_axe','silver_axe','double_axe','war_mace','stone_hammer','guard_spear','thorn_halberd','woodland_bow','moon_bow','oak_crossbow','crystal_staff','root_staff','silver_wand','ember_wand','rune_fist','wood_shield','rune_shield','crystal_focus','amber_focus','wild_totem','arcane_grimoire','ancient_relic','steel_helm','rune_helm','dragon_helm','shadow_hood','silk_hood','forest_hood','leather_jerkin','silk_vest','chain_tunic','scale_jerkin','plate_cuirass','mithril_cuirass','arcane_robe','grove_robe','ember_robe','bronze_bracer','rune_bracer','leather_bracer','leather_gloves','woven_gloves','scale_gloves','iron_greaves','silk_leggings','mithril_greaves','travel_boots','rune_boots','forest_boots','wayfarer_cloak','shadow_cloak','woodland_cloak','star_cloak','silver_ring','ruby_ring','moonstone_ring','emerald_ring','obsidian_ring','laurel_pendant','moon_talisman','sun_medallion','grove_totem','crystal_relic','abyss_trident']
base_map=dict(zip(basekeys,BASE));assert len(basekeys)==len(BASE)
MAT=pairs('''Salvaged Components|Bergungsbauteile
Titanium Ore|Titanerz
Adaptive Alloy|Adaptivlegierung
Void Glass|Voidglas
Carbon Fiber|Kohlefaser
Smart Fabric|Smartgewebe
Biofiber Polymer|Biofaserpolymer
Reactor Core|Reaktorkern
Phase Condensate|Phasenkondensat
Quantum Fragments|Quantenfragmente
Chitin Plating|Chitinplatten
Energy Crystals|Energiekristalle
Bioactive Culture|Bioaktive Kultur
Synthetic Gemstones|Synthetische Edelsteine
Crimson Optical Chip|Roter Optikchip
Azure Targeting Chip|Blauer Zielchip
Verdant Tissue Node|Grüner Gewebeknoten
Precision Sensor Chip|Präzisionssensorchip
Phase Shift Chip|Phasenwechselchip
Ward Circuit|Schutzschaltkreis
Focus Circuit|Fokusschaltkreis
Servo Circuit|Servoschaltkreis
Resilience Circuit|Resilienzschaltkreis
Energy Circuit|Energieschaltkreis
Regenerative Nano Core|Regenerativer Nanokern
Thermal Capacitor|Wärmekondensator
Cryogenic Capacitor|Kryokondensator
Void Conductor|Voidleiter
Plasma Blueprint|Plasmabauplan
Cryo Blueprint|Kryobauplan
Calibration Blueprint|Kalibrierungsbauplan
Bioactive Blueprint|Biotechnikbauplan
Barrier Blueprint|Barrierenbauplan
Armor Blueprint|Panzerungsbauplan
Phase Blueprint|Phasenbauplan
Insulation Blueprint|Isolationsbauplan
Energy Blueprint|Energiebauplan
Vitality Blueprint|Vitalitätsbauplan''')
g=remap(oldg,MERGE); g['sets']=copy.deepcopy(factions['sets'])
GS=[x for x in oldg['sets'] if not x.startswith('faction_') and x not in {b['set_id'] for b in oldboss} and x not in {r['set_id'] for r in oldraid} and x not in ['ascension_set','hero_mark']]
for old,(n,de) in zip(GS,REG):
 g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='brushed steel, polymer and luminous motif of '+n.lower())
reference_boss=[oldg['sets'][x['set_id']] for x in oldboss]
reference_raid=[oldg['sets'][x['set_id']] for x in oldraid]
for i,b in enumerate(bosses):
 g['sets'][b['set_id']]=dict(remap(reference_boss[i%len(reference_boss)],MERGE),name=b['set_name'],theme=b['portrait_hint'])
for i,r in enumerate(raids):
 g['sets'][r['set_id']]=dict(remap(reference_raid[i%len(reference_raid)],MERGE),name=r['set_name'],theme='orbital insignia of '+r['name'])
for old,n,de in [('ascension_set','Infinite Frontier Gear','Ausrüstung der Unendlichen Grenze'),('hero_mark','Sector Warrant Gear','Sektorauftragsausrüstung')]:
 g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='cold blue optical circuit network and silver geometric crest')
POL=pairs('''Terran Union|Terranische Union
Astral Directorate|Astraldirektorat
Black Meridian|Schwarzer Meridian
Helix Consortium|Helix-Konsortium
Free Systems Coalition|Koalition der Freien Systeme
Iron Covenant|Eiserner Bund
Synaptic Collective|Synaptisches Kollektiv
Crimson Orbit|Roter Orbit
The Veiled Assembly|Verhüllte Versammlung
Frontier Alliance|Grenzallianz
Eclipse Syndicate|Eclipse-Syndikat
The Null Order|Null-Orden''')
POLIDS=['terran_union','astral_directorate','black_meridian','helix_consortium','free_systems_coalition','iron_covenant','synaptic_collective','crimson_orbit','veiled_assembly','frontier_alliance','eclipse_syndicate','null_order']
for i,(pid,(nm,de)) in enumerate(zip(POLIDS,POL)):
 g['sets']['power_'+pid]=dict(name=tr(nm+' Issue',de+'-Ausrüstung'),theme=nm+' engineering insignia; geometric brushed steel crest with '+COL[i%len(COL)]+' lighting',bonuses={'2':{'initiative':1.5},'4':{'defense':2,'accuracy':.01},'6':{'attack':2,'status_resistance':.01}},boss_only=True)
# All new implants are native optional gear slots using proven slot metadata schema.
g['slot_labels'].update(head='Optics / Head',cloak='Stealth Mantle',ring_left='Neural Implant',ring_right='Cyber Implant',amulet='Core Interface')
for n,d in [('Optics / Head','Optik / Kopf'),('Stealth Mantle','Tarnmantel'),('Neural Implant','Neuralimplantat'),('Cyber Implant','Cyberimplantat'),('Core Interface','Kernschnittstelle')]:tr(n,d)
for cid,x in g['categories'].items():
 n,d,vis=CAT[cid];x.update(name=tr(n,d),description=tr(f'{n}: {vis}.',f'{d}: futuristisches Ausrüstungsstück mit eigenständiger visueller Gestaltung.'),icon_prompt=f'One centered emblem of {vis}, neutral mid gray, no text',prompt=f'One fully visible {vis}, centered on a uniform medium gray background')
for slot,rows in g['bases'].items():
 for x in rows:
  n,d=base_map[x['id']];x['name']=tr(n,d);x['visual']=f'{n}: {CAT[x["category"]][2]}, distinctive brushed titanium and modular polymer details'
  # Compatible classes derive from the native category constraints.
# Extra slot-native implant catalog, with bounded matching restrictions.
EXTRA=[
('main_hand','pulse_sidearm','Fission Sidearm','Fissions-Seitenwaffe','wand','compact fictional energy sidearm with violet light ring',{'classes':['cyber_operative','bounty_hunter','field_commander','engineer']}),
('ring_left','ocular_sensor','Ocular Survey Implant','Okulares Vermessungsimplantat','ring','tiny ocular sensor with triple lens and brushed alloy housing',{'classes':['marksman','explorer','infiltrator']}),
('ring_left','neural_sync','Neural Synchronizer','Neuralsynchronisierer','ring','tiny translucent neural interface with blue fibers',{'classes':['psionic_adept','cyber_operative','void_walker']}),
('ring_right','synthetic_limb','Synthetic Limb Interface','Synthetische Gliedmaßenschnittstelle','ring','mechanical articulated joint interface with visible connectors',{'factions':['synthari','augmented','replicants']}),
('ring_right','subdermal_matrix','Subdermal Matrix','Subdermale Matrix','ring','compact laminated polymer microplate assembly',{}),
('ring_right','memory_bank','Mnemonic Bank','Mnemonikspeicher','ring','layered glass memory module with amber optical traces',{}),
('amulet','nanite_reservoir','Nanite Reservoir','Nanitenreservoir','amulet','sealed translucent capsule containing metallic microstructures',{'classes':['nanite_surgeon','combat_medic','biotech_specialist','engineer']}),
('amulet','psionic_loop','Psionic Loop','Psionikschleife','amulet','slim wearable кольцо with luminous floating geometric loops',{'classes':['psionic_adept','void_walker','energy_specialist']}),
('off_hand','shield_emitter','Nexus Shield Emitter','Nexus-Schildemitter','shield','small forearm mounted energy barrier emitter',{}),
('body_armor','mech_shell','Foundry Shell','Fertigungshülle','heavy_armor','heavy modular exoshell with gray plate sheathing',{'factions':['synthari','vortaxi','augmented','gravari']}),
]
for slot,bid,n,de,cat,vis,req in EXTRA:
 g['bases'][slot].append(dict(id=bid,name=tr(n,de),category=cat,visual=vis,**({'requirements':req} if req else {})))
# Make category designs align with actual sci-fi classes, preserving two-hand/off-hand behavior.
tech=['cyber_operative','engineer','mechanized_specialist','drone_controller','nanite_surgeon','energy_specialist','combat_medic','biotech_specialist','psionic_adept','void_walker','saboteur','explorer','field_commander','bounty_hunter']
front=['vanguard','shock_trooper','heavy_gunner','mechanized_specialist','duelist','bounty_hunter','field_commander','marksman','engineer']
light=['duelist','infiltrator','marksman','bounty_hunter','explorer','saboteur','cyber_operative','shock_trooper']
for cid,req in [('sword',front+light),('greatsword',front),('dagger',light+['combat_medic']),('axe',front),('greataxe',front),('mace',front+tech),('warhammer',front),('spear',front),('halberd',front),('bow',light+front),('crossbow',light+front),('staff',tech),('wand',tech+light),('focus',tech),('fist',front+light),('shield',front+['combat_medic','energy_specialist']),('medium_armor',front+light+tech),('heavy_armor',front),('robe',tech),('totem',tech),('grimoire',tech),('trident',front+['void_walker','energy_specialist'])]:
 g['categories'][cid].setdefault('requirements',{})['classes']=list(dict.fromkeys(req))
 if 'slot_requirements' in g['categories'][cid]:g['categories'][cid]['slot_requirements']['off_hand']={'classes':list(dict.fromkeys(req))}
# Explicit political affiliation equipment (distinct from species ancestry).
for pid,(nm,de) in zip(POLIDS,POL):
 g['bases']['ring_left'].append(dict(id='badge_'+pid,name=tr(nm+' Credential',de+'-Kennung'),category='ring',visual='fictional geometric insignia of '+nm+' on compact encrypted credential chip',requirements={'group:government':[pid]}))
for x,(name,de) in zip(g['material_definitions'],MAT):
 x.update(name=tr(name,de),description=tr(f'{name}, a specialized resource recovered from colony salvage, scientific expeditions or secured archives.',f'{de}, eine Ressource für Fertigung und Ausrüstung aus Koloniebergungen, Expeditionen und Archiven.'),icon_prompt=f'One centered specimen of {name} sci-fi material, medium gray, no text')
g['prefix']=[tr(n,d) for n,d in [('Salvaged','Geborgen'),('Calibrated','Kalibriert'),('Precision','Präzision'),('Advanced','Fortgeschritten'),('Prototype','Prototyp'),('Calyx','Calyx')]]
g['boss_sets']={x['id']:x['set_id'] for x in bosses};g['raid_sets']={x['id']:x['set_id'] for x in raids}
g['tower_set']='infinite_frontier_set';g['bounty_set']='sector_warrant_set'
unique_requirements(g)
w('gear_rules',g)
eq=remap(src('equipment'),MERGE)
for x in eq:
 bid=x['id'].removeprefix('catalog_'+x['slot']+'_')
 if bid in base_map:x['name']=base_map[bid][0]
for i,(slot,bid,n,de,cat,vis,req) in enumerate(EXTRA):
 eq.append(dict(id='catalog_'+slot+'_'+bid,name=n,slot=slot,category=cat,bonuses={'attack':2,'accuracy':.006} if slot=='main_hand' else {'defense':2,'status_resistance':.006},cost=15+2*i,rank=min(5,2+i//3)))
w('equipment',eq)
# Native crafting/sockets/enchantments use unchanged technical material identifiers, but visible labels are new.
craft=remap(src('crafting'),MERGE)
STA=[('Alloy Fabricator','Legierungsfertiger'),('Smart Fabric Loom','Smartgewebe-Webstuhl'),('Polymer Printer','Polymerdrucker'),('Bio Lab','Biolabor'),('Circuit Bench','Schaltkreiswerkbank'),('Optical Lab','Optiklabor')]
for (k,x),(n,de) in zip(craft['stations'].items(),STA):
 x.update(name=tr(n,de),description=tr(f'{n}: modular equipment workstation in the Fabrication Lab.',f'{de}: modulare Fertigungsstation im Fertigungslabor.'),icon_prompt=f'Centered clean futuristic icon of {n}, neutral gray',background_prompt=f'Wide empty industrial sci-fi interior containing a {n}, cold lighting')
CG=[('Alloy Fabrication','Legierungsfertigung'),('Smart Fabrication','Smartgewebefertigung'),('Polymer Engineering','Polymertechnik'),('Device Fabrication','Gerätefertigung'),('Biotechnology','Biotechnologie'),('Optical Calibration','Optikkalibrierung'),('Equipment Modification','Ausrüstungsmodifikation'),('Circuit Engineering','Schaltkreistechnik')]
for (k,x),(n,de) in zip(craft['categories'].items(),CG):
 x.update(name=tr(n,de),description=tr(f'{n}, a specialized Fabrication Lab discipline.',f'{de}, ein Fachgebiet des Fertigungslabors.'),icon_prompt=f'Centered {n} workstation emblem, neutral gray')
materials={x['id']:x['name'] for x in g['material_definitions']}
tiers=[('Basic','Basis'),('Calibrated','Kalibriert'),('Advanced','Fortgeschritten'),('Prototype','Prototyp')]
recipe_groups=[('Weapon Assembly','Waffenmontage'),('Armor Assembly','Panzerungsmontage'),('Research Suit','Forschungsanzug'),('Polymer Suit','Polymeranzug'),('Range Device','Ferngerät'),('Implant Fabrication','Implantatfertigung'),('Interface Module','Schnittstellenmodul')]
for k,x in craft['recipes'].items():
 m=re.fullmatch(r'craft_(\d+)_(\d+)',k)
 if m:
  group,tier=map(int,m.groups());n=f'{tiers[tier][0]} {recipe_groups[group][0]}';de=f'{tiers[tier][1]}: {recipe_groups[group][1]}'
  if group in [5,6]:
   x['result']['base_ids'].extend([f'{sl}:{bid}' for sl,bid,*_ in EXTRA if sl in (['ring_left','ring_right'] if group==5 else ['amulet','off_hand'])])
 elif 'result' in x and x['result'].get('kind')=='material':
  mid=x['result'].get('material_id') or next(iter(x['result'].get('materials',{})),None)
  if not mid:mid=k.removeprefix('craft_').removeprefix('inscribe_')
  n='Fabricate '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 elif k=='forge_steel_sword':n,de='Assemble Cobalt Edge','Kobaltklinge montieren'
 elif k=='weave_apprentice_cloak':n,de='Weave Frontier Field Mantle','Grenzfeldmantel weben'
 else:
  mid=k.removeprefix('craft_').removeprefix('inscribe_');n='Fabricate '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 x.update(name=tr(n,de),description=tr(f'{n}: authorized equipment fabrication using recovered resources.',f'{de}: Ausrüstungsfertigung mit geborgenen Ressourcen.'),icon_prompt=f'Centered futuristic workshop icon depicting {n}, uniform medium gray')
for k,x in craft['components'].items():
 n=materials[k];x.update(name=n,description=tr(f'{n}: socket module providing bounded equipment adjustments.',f'{DE[n]}: Sockelmodul für begrenzte Ausrüstungsverbesserungen.'),icon_prompt=f'One centered {n}, futuristic modular circuit, neutral gray')
for k,x in craft['socket_types'].items():
 n,de={'gem':('Optic Socket','Optiksockel'),'rune':('Circuit Socket','Schaltkreissockel'),'essence':('Reactor Socket','Reaktorsockel')}[k];x.update(name=tr(n,de),description=tr(f'A removable socket for compatible {n.lower()} components.',f'Entnehmbarer Sockel für passende {de.lower()}-Komponenten.'),icon_prompt=f'Centered futuristic schematic of {n}, neutral gray')
ENCH=pairs('''Plasma Coating|Plasmabeschichtung
Cryogenic Insulation|Kryoisolierung
Optic Calibration|Optikkalibrierung
Bioactive Edge|Bioaktive Schneide
Deflector Tuning|Deflektorabstimmung
Reinforced Frame|Verstärkter Rahmen
Phase Weave|Phasengewebe
Environmental Insulation|Umgebungsisolierung
Reactor Conduit|Reaktorkanal
Vitality Module|Vitalitätsmodul''')
for (k,x),(n,de) in zip(craft['enchantments'].items(),ENCH):
 x.update(name=tr(n,de),description=tr(f'{n}: compatible equipment modification with bounded effects.',f'{de}: kompatible Ausrüstungsmodifikation mit begrenzten Effekten.'),icon_prompt=f'One centered icon of {n}, cold technical illumination on neutral gray')
unique_requirements(craft);w('crafting',craft)
world=remap(src('world_rules'),MERGE)
world['default_scene']='frontier_outpost'
for x,(n,de) in zip(world['boss_tiers'].values(),[('Local Threat','Lokale Bedrohung'),('Sector Threat','Sektorbedrohung'),('Galactic Threat','Galaktische Bedrohung')]):x['label']=tr(n,de)
MODN=[('Alloy Reinforcement','Legierungsverstärkung'),('Deflector Field','Deflektorfeld'),('Servo Acceleration','Servobeschleunigung'),('Reactive Surge','Reaktiver Schub'),('Tactical Uplink','Taktische Verbindung'),('Jammed Network','Gestörtes Netz'),('Emergency Shield','Notschild'),('Gravity Flux','Gravitationsfluss'),('Spore Haze','Sporennebel'),('Shield Breach','Schildbruch')]
for x,(n,de) in zip(world['raid_modifiers'].values(),MODN):x['name']=tr(n,de)
world['tower']['set_name']=g['sets'][g['tower_set']]['name']
for i,band in enumerate(world['tower']['bands']):
 sid=['frontier_outpost','aurora_city','belt_mine','helix_lab','synthetic_foundry','rift_station','forgotten_ring','infinite_frontier'][i]
 n=SCENES[sid];de=DE[n];band[:2]=[tr(n+' Sector',de+'-Sektor'),tr(f'Cross {n} in a series of progressively harder simulations.',f'Durchquere {de} in zunehmend schwierigeren Simulationen.')];band[-1]=sid
world['tower']['compositions']=[['vanguard','marksman','combat_medic','field_commander','engineer'],['mechanized_specialist','drone_controller','cyber_operative','nanite_surgeon'],['energy_specialist','psionic_adept','duelist','void_walker','explorer'],['heavy_gunner','shock_trooper','vanguard','marksman','combat_medic'],['biotech_specialist','saboteur','infiltrator','bounty_hunter']]
world['bounty'].update(set_name=g['sets'][g['bounty_set']]['name'],adjectives=['Neon','Cobalt','Crimson','Outer','Silent','Ionic','Calyx','Helix'],nouns=['Scouts','Operatives','Defenders','Envoys','Surveyors','Couriers','Wardens','Prospectors'],backgrounds=[a[0] for a in SC[:20]],lead_classes=['vanguard','bounty_hunter','field_commander','marksman','explorer'])
for x,(n,de,desc,dd) in zip(world['bounty']['tiers'].values(),[
 ('Local Warrant','Lokaler Auftrag','Intercept a local group disputing access to a relay.','Fange eine lokale Gruppe ab, die den Relaiszugang beansprucht.'),
 ('Sector Warrant','Sektorauftrag','Challenge a coordinated crew with advanced field equipment.','Fordere eine koordinierte Crew mit fortschrittlicher Feldausrüstung heraus.'),
 ('Galactic Warrant','Galaktischer Auftrag','Overcome a renowned coalition competing for rare archives.','Überwinde eine berühmte Koalition im Wettstreit um seltene Archive.')]):
 x.update(label=tr(n,de),description=tr(desc,dd))
EX=[('frontier_survey','Frontier Survey','Grenzvermessung','frontier_outpost','Catalog the habitats beyond Eos.','Kartiere Habitate jenseits von Eos.'),
 ('belt_salvage','Belt Salvage','Gürtelbergung','belt_mine','Recover civilian survey components from forgotten excavation sites.','Birg zivile Vermessungskomponenten aus vergessenen Ausgrabungen.'),
 ('trade_negotiation','Trade Negotiation','Handelsgespräche','trade_port','Coordinate a neutral exchange with the Free Systems.','Koordiniere einen neutralen Austausch mit den Freien Systemen.'),
 ('spore_survey','Spore Survey','Sporenvermessung','spore_jungle','Document unusual ecological samples with a local guide.','Dokumentiere ungewöhnliche ökologische Proben mit lokaler Führung.'),
 ('rift_observatory','Rift Observatory','Riftobservatorium','rift_station','Compare anomalous observations against the archive’s old records.','Vergleiche anomale Beobachtungen mit Archivalien.'),
 ('embassy_exchange','Embassy Exchange','Botschaftsaustausch','diplomatic_center','Facilitate an exchange of records between independent cultures.','Vermittle einen Archivaustausch zwischen unabhängigen Kulturen.'),
 ('calyx_archaeology','Calyx Archaeology','Calyx-Archäologie','forgotten_ring','Study a monument of the forgotten civilization.','Untersuche ein Monument der vergessenen Zivilisation.')]
for x,(eid,n,de,sid,desc,dd) in zip(world['expeditions'],EX):x.update(id=eid,name=tr(n,de),description=tr(desc,dd),background=sid)
world['relationships']['training_routes']=['rift_observatory','embassy_exchange']
world['relationships']['labels']={'Acquaintances':tr('Crew Acquaintances','Crew-Bekannte'),'Friends':tr('Trusted Crewmates','Vertraute Crewmitglieder'),'Rivals':tr('Professional Rivals','Berufliche Rivalen'),'Teammates':tr('Nexus Crewmates','Nexus-Crew')}
ctx=[('Shared Voyage','Gemeinsame Reise'),('Shared Treaty','Gemeinsamer Vertrag'),('Friends','Freunde'),('Rivals','Rivalen'),('Mentor and Trainee','Mentor und Lehrling'),('Shared Research','Gemeinsame Forschung'),('Shared Colony','Gemeinsame Kolonie'),('Fellow Explorers','Forschungsgefährten')]
for x,(n,de) in zip(world['relationships']['contexts'],ctx):x['name']=tr(n,de)
world['challenges'].update(limited_name=tr('Restricted Simulation','Beschränkte Simulation'),limited_description=tr('Win an exhibition with no recruit above four stars.','Gewinne einen Kampf ohne Rekruten über vier Sternen.'),allegiance_name=tr('Interstellar Cooperation','Interstellare Zusammenarbeit'),allegiance_description=tr('Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der ausgewählten Spezies ein.'))
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['limited'],[
 ('Basic Certification','Basiszertifizierung','Win without recruits above four stars.','Gewinne ohne Rekruten über vier Sternen.'),
 ('Emergency Drill','Notfallübung','Complete a combat simulation without Combat Medics.','Bestehe eine Simulation ohne Kampfsanitäter.'),
 ('Light Force','Leichtstreitkraft','Win without using heavy armor.','Gewinne ohne schwere Panzerung.'),
 ('Technical Support','Technische Unterstützung','Include one Engineer.','Setze einen Ingenieur ein.')]):
 x.update(name=tr(n,de),description=tr(desc,dd))
world['challenges']['weekly']['rotations']['limited'][1]['restriction']['excluded_classes']=['combat_medic']
world['challenges']['weekly']['rotations']['limited'][3]['restriction']['required_classes']=['engineer']
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['allegiance'],[
 ('Shared Heritage','Gemeinsames Erbe','Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der gewählten Spezies ein.'),
 ('Species Specialist','Speziesspezialist','All recruits belong to the featured species.','Alle Rekruten gehören der gewählten Spezies an.'),
 ('United Sectors','Vereinte Sektoren','Include at least three different species.','Setze mindestens drei verschiedene Spezies ein.')]):
 x.update(name=tr(n,de),description=tr(desc,dd))
world['scene_conditions']={
 'volcanic_world':dict(name=tr('Radiant Heat','Strahlungshitze'),description=tr('Both teams begin overheated.','Beide Teams beginnen überhitzt.'),status='overheated',duration=1),
 'ocean_depths':dict(name=tr('Deep Pressure','Tiefendruck'),description=tr('Both teams begin slowed.','Beide Teams beginnen verlangsamt.'),status='slowed',duration=1),
 'rift_station':dict(name=tr('Gravity Fluctuation','Gravitationsschwankung'),description=tr('Both teams experience distorted gravity.','Beide Teams spüren verzerrte Gravitation.'),status='gravity_distortion',duration=1),
 'garden_ring':dict(name=tr('Restorative Habitat','Erholsames Habitat'),description=tr('Both teams gain brief regeneration.','Beide Teams regenerieren kurzzeitig.'),status='regenerating',duration=2)}
world['quests']['rotation_salt']='galactic-dominion-horizon'
METRIC={'wins':('Rewarded victories','Belohnte Siege'),'arena':('Combat Arena victories','Kampfarena-Siege'),'campaign':('Galactic Operations victories','Siege in galaktischen Operationen'),'kills':('Enemies defeated in rewarded victories','Besiegte Gegner bei belohnten Siegen'),'damage':('Team damage in rewarded victories','Teamschaden bei belohnten Siegen'),'uses':('Ability activations in rewarded victories','Fähigkeitseinsätze bei belohnten Siegen'),'loot':('Combat loot items recovered','Geborgene Beutegegenstände'),'survival':('Survival victories','Überlebenssiege'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Black Site victories','Siege an Black Sites'),'raid':('Sector Threat victories','Siege gegen Sektorbedrohungen'),'tower':('Infinite Frontier first clears','Erstabschlüsse der Unendlichen Grenze')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,de=METRIC[q['metric']];q.update(name=tr('Operation: '+n,'Operation: '+de),label=tr(n,de))
ACH=pairs('''First Personnel|Erstes Personal
Growing Crew|Wachsende Crew
Nexus Roster|Nexus-Personal
Sector Company|Sektorkompanie
Legendary Specialists|Legendäre Spezialisten
Mythic Operative|Mythischer Operative
Mixed Disciplines|Gemischte Fachrichtungen
Every Discipline|Alle Fachrichtungen
Acquisition Office|Personalbüro
Faces of the Galaxy|Gesichter der Galaxie
First Contact|Erster Kontakt
Battle Veteran|Kampfveteran
Acclaimed Crew|Angesehene Crew
Galactic Legends|Galaktische Legenden
Arena Champion|Arenachampion
Unbroken Watch|Ungebrochene Wache
Orbital Force|Orbitalkraft
Keeper of Life|Lebenshüter
Eos Signal Solved|Eos-Signal gelöst
Into the Belt|In den Gürtel
Across the Rift|Durch den Rift
The Unbound Horizon|Der ungebundene Horizont
First Black Site|Erste Black Site
Black Site Specialist|Black-Site-Spezialist
First Sector Operation|Erster Sektoreinsatz
Sector Master|Sektormeister
Beyond the Frontier|Jenseits der Grenze
Infinite Traveler|Unendlicher Reisender
Final Frontier|Letzte Grenze
First Deep Space Mission|Erste Tiefraummission
Seasoned Explorer|Erfahrener Forscher
The Galaxy's Paths|Pfade der Galaxie
First Simulation|Erste Simulation
Simulation Expert|Simulationsexperte
Rising Operator|Aufstrebender Operator
Awakened Potential|Erwachtes Potenzial
Sector Veteran|Sektorveteran
Master of the Nexus|Meister der Kommandozentrale
Hidden Potential|Verborgenes Potenzial
Master of Disciplines|Meister der Disziplinen
Salvage Collector|Bergungssammler
Cargo Curator|Frachtkurator
Fabricator Honor|Fertigungsehre
Complete Loadout|Vollständige Ausrüstung''')
for q,(n,de) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,de)
 if q['id']=='campaign_19':q['target']=30
 if q['id']=='campaign_23':q['target']=40
 if q['id']=='boss_12':q['target']=15
 if q['id']=='raid_4':q['target']=8
 if q['id']=='classes_12':q['target']=20
w('world_rules',world)
prog=src('progression')
tok=pairs('''Standard Transponder|Standard-Transponder
Elite Transponder|Elite-Transponder
Rare Transponder|Seltener Transponder
Epic Transponder|Epischer Transponder
Legendary Transponder|Legendärer Transponder
Mythic Transponder|Mythischer Transponder''')
for x,(n,de) in zip(prog['token_definitions'],tok):x['name']=tr(n,de)
prog['tier_names']=[tr(a,b) for a,b in [('Cadet','Kadett'),('Operative','Agent'),('Specialist','Spezialist'),('Veteran','Veteran'),('Commander','Kommandant'),('Galactic Legend','Galaktische Legende')]]
w('progression',prog)
fame=src('fame');fame['label']=tr('Renown','Ruhm')
for x,(n,de,desc,dd) in zip(fame['tiers'],[
 ('Unregistered','Unregistriert','An independent crew just departing the Nexus.','Eine unabhängige Crew verlässt die Zentrale.'),
 ('Recognized','Anerkannt','Colonies begin to remember the crew.','Kolonien erinnern sich an die Crew.'),
 ('Sector Veteran','Sektorveteran','Sector powers acknowledge the crew’s work.','Sektormächte würdigen die Arbeit der Crew.'),
 ('Galactic Envoy','Galaktischer Gesandter','Interstellar civilizations respect the crew.','Interstellare Zivilisationen respektieren die Crew.'),
 ('Unbound Legend','Ungebundene Legende','The crew’s name is known across the charted galaxy.','Der Name der Crew ist in der kartierten Galaxie bekannt.')]):
 x.update(name=tr(n,de),description=tr(desc,dd))
w('fame',fame)
market=src('market');market['supplies'].update(name=tr('Fabrication Supply Crate','Fertigungsvorratskiste'),description=tr('Salvaged components, alloy, bioactive culture and reactor cores.','Geborgene Bauteile, Legierung, bioaktive Kultur und Reaktorkerne.'))
w('market',market)
catalog=dict(scenes=SC_PROMPTS,token_art={x['id']:[x['name'],f'Single centered futuristic recruitment transponder with {i+1} recessed luminous star motifs, clean brushed alloy shell and neutral mid gray'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Automated Operation Marks','A compact silver operation credential with looping circuit paths'],'training':['Training Credits','One cobalt data credit with geometric optic chip'],'promotion':['Commendation Points','Single gold alloy ceremonial emblem with ascending angular chevrons'],'xp':['Experience','An ascending cyan geometric star in a silver ring'],'faction_credits':['Power Favor','One holographic diplomatic credential with linked circular motifs']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Operations','holographic duty roster terminal and settlement lights'],'weekly':['Weekly Operations','large interstellar star chart across a dark planning table'],'achievements':['Achievements','command deck honors wall with luminous metallic plaques'],'login':['Daily Supplies','neatly aligned sealed military-style sci-fi supply crates on a docking bench']},reward_scene='command_nexus',login_description='Daily Nexus reward $index: one sealed futuristic supply crate with a glowing latch on a station reception bench.',talent_scene='simulation_deck',shop_scenes={'market':'shadow_exchange','faction':'diplomatic_center'},shop_art={'market':['Shadow Exchange',SC_PROMPTS['shadow_exchange']],'faction':['Galactic Powers Exchange',SC_PROMPTS['diplomatic_center']]},generic_default='frontier_outpost')
mode_layout={'guild-hall':('Command Nexus','command_nexus'),'ludus':('Personnel Acquisition','command_nexus'),'training':('Combat Simulation','simulation_deck'),'arena':('Combat Arena','simulation_deck'),'survival':('Outer Dark Survival','outer_dark'),'trial':('Black Sites','quarantine_bunker'),'championship':('Sector Threats','orbital_shipyard'),'tower':('The Infinite Frontier','infinite_frontier')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in mode_layout.items()}
catalog['challenge_art']={'daily-boss':['Daily Threat','sector_bridge',SC_PROMPTS['sector_bridge']],'weekly-limited':['Weekly Simulation','simulation_deck',SC_PROMPTS['simulation_deck']],'weekly-allegiance':['Weekly Cooperation','diplomatic_center',SC_PROMPTS['diplomatic_center']]}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='command_nexus',sceneImages={sid:'/api/modules/galactic-dominion/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/galactic-dominion/assets/preview.svg'))
write(DATA/'de.json',DE)
# Locally available original SVG fallback artwork. Different orbital, planetary and structural compositions.
A=MOD/'assets'
def svg(sid,title,idx):
 r=random.Random(7419+idx*177);accent=COL[idx%len(COL)]
 stars=''.join(f'<circle cx="{r.randint(5,1195)}" cy="{r.randint(5,520)}" r="{r.choice([.6,.9,1.3,1.9])}" fill="#b9ddf7" opacity="{r.uniform(.12,.78):.2f}"/>' for _ in range(125))
 planet=f'<circle cx="934" cy="205" r="151" fill="url(#planet)" stroke="{accent}" stroke-opacity=".23"/><ellipse cx="934" cy="205" rx="205" ry="45" transform="rotate(-24 934 205)" fill="none" stroke="#abd3e9" stroke-opacity=".25" stroke-width="2"/>'
 if sid in ('frontier_outpost','desert_ruins','volcanic_world','glacier_planet','signal_relay','spore_jungle'):
  terrain='#274150' if sid=='glacier_planet' else '#452940' if sid=='spore_jungle' else '#453742'
  silhouettes=''.join(f'<path d="M{x} 470 L{x+17} {r.randint(330,430)} L{x+47} 470 Z" fill="{terrain}"/>' for x in range(-50,1200,80))
  detail=f'<path d="M0 470 Q190 350 470 468 T1200 430 V675 H0 Z" fill="{terrain}"/>{silhouettes}<path d="M350 670L515 485h170l184 185Z" fill="#121d2b" stroke="{accent}" stroke-opacity=".2"/>'
 elif sid in ('outer_dark','forgotten_ring','infinite_frontier','rift_station'):
  rings=''.join(f'<ellipse cx="640" cy="310" rx="{110+j*88}" ry="{35+j*33}" fill="none" transform="rotate(-24 640 310)" stroke="{accent}" stroke-width="{2+j%3}" opacity="{.5-j*.04}"/>' for j in range(7))
  detail=f'{rings}<path d="M0 675L480 465h320l400 210Z" fill="#101a30"/><path d="M570 560l55-70h180l55 70z" fill="#23374a" stroke="{accent}"/>'
 elif sid in ('ocean_depths','garden_ring'):
  detail=''.join(f'<path d="M{x} 680 Q{x+35} 450 {x+12} 350 T{x+38} 540" fill="none" stroke="{accent}" stroke-opacity=".16" stroke-width="9"/>' for x in range(0,1200,54))
  detail+=f'<ellipse cx="600" cy="350" rx="450" ry="248" fill="none" stroke="{accent}" stroke-width="4" opacity=".3"/>'
 else:
  detail=''.join(f'<path d="M{x} 675 V{r.randint(210,390)} h64 v675" fill="#101c2d" stroke="{accent}" stroke-opacity=".15"/><rect x="{x+14}" y="{r.randint(420,500)}" width="36" height="4" fill="{accent}" opacity=".6"/>' for x in range(-40,1200,170))
  detail+=f'<path d="M0 675L490 430H710L1200 675Z" fill="#101828" stroke="{accent}" stroke-opacity=".2"/><path d="M120 675L540 450 M1080 675L660 450" stroke="{accent}" opacity=".45" stroke-width="2"/>'
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#081424"/><stop offset="1" stop-color="#1b304a"/></linearGradient><radialGradient id="planet"><stop stop-color="{accent}"/><stop offset="1" stop-color="#11192d"/></radialGradient></defs><rect width="1200" height="675" fill="url(#sky)"/>{stars}{planet}{detail}<path d="M28 105V28h78M1094 28h78v78M28 570v78h78M1094 648h78v-78" stroke="{accent}" stroke-width="2" fill="none" opacity=".6"/><path d="M50 616h1100" stroke="{accent}" opacity=".2"/></svg>\n'
for i,(sid,n,d,p) in enumerate(SC):(A/(sid+'.svg')).write_text(svg(sid,n,i))
preview=svg('outer_dark','Galactic Dominion',54).replace('</svg>','<rect x="0" y="440" width="1200" height="235" fill="#091322" opacity=".76"/><text x="600" y="522" text-anchor="middle" fill="#d2edff" font-family="sans-serif" font-size="54" letter-spacing="9" font-weight="700">GALACTIC DOMINION</text><text x="600" y="563" text-anchor="middle" fill="#68d5ed" font-family="sans-serif" font-size="19" letter-spacing="5">THE UNBOUND HORIZON</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="28" fill="#111f32"/><g fill="none" stroke="#50d1ed" stroke-width="5"><circle cx="128" cy="128" r="80"/><ellipse cx="128" cy="128" rx="100" ry="32" transform="rotate(-30 128 128)"/><path d="M128 50L148 108L208 128L148 148L128 208L108 148L48 128L108 108Z"/></g><circle cx="128" cy="128" r="9" fill="#dff6ff"/></svg>')
print('Galactic content:',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m['encounter']) for x in campaign for m in x['missions']),'enemy encounters',len(bosses),'bosses',len(raids),'raids',len(g['sets']),'sets',sum(len(x) for x in g['bases'].values()),'gear bases',len(eq),'catalog gear',len(craft['recipes']),'recipes',len(SC),'scenes')
# Include inherited mechanical labels in the module's explicit locale rather than relying on global fallback.
for n,d in [
 ('All opponents start with 12% additional defense.','Alle Gegner beginnen mit 12 % zusätzlicher Verteidigung.'),
 ('All opponents start with a barrier worth 10% of maximum health.','Alle Gegner beginnen mit einer Barriere von 10 % der maximalen Lebenspunkte.'),
 ('Opponent initiative is increased by 15%.','Die Initiative der Gegner ist um 15 % erhöht.'),
 ('Opponent attack is increased by 10%.','Der Angriff der Gegner ist um 10 % erhöht.'),
 ('Challengers begin inspired for two turns.','Herausforderer sind zu Beginn für zwei Runden inspiriert.'),
 ('Challengers lose 1 opening action point.','Herausforderer verlieren zu Beginn 1 Aktionspunkt.'),
 ('Challengers gain a barrier worth 10% of maximum health.','Herausforderer erhalten eine Barriere von 10 % der maximalen Lebenspunkte.'),
 ('Challenger initiative is reduced by 10%.','Die Initiative der Herausforderer ist um 10 % reduziert.'),
 ('Challengers begin poisoned for two turns.','Herausforderer sind zu Beginn zwei Runden lang vergiftet.'),
 ('Opponents begin exposed for two turns.','Gegner sind zu Beginn zwei Runden lang bloßgestellt.'),
 ('Recruits currently owned','Aktuell vorhandene Rekruten'),('Highest current recruit rank','Höchster aktueller Rekrutenrang'),
 ('Distinct recruit classes currently owned','Unterschiedliche vorhandene Rekrutenklassen'),('Successful recruit generations','Erfolgreiche Rekrutengenerierungen'),
 ('Arena victories','Arenasiege'),('Team healing in rewarded victories','Teamheilung bei belohnten Siegen'),
 ('Unique campaign missions cleared','Erstmals abgeschlossene Kampagnenmissionen'),('Boss tiers cleared','Abgeschlossene Boss-Schwierigkeitsstufen'),
 ('Unique raids cleared','Einmalig abgeschlossene Raids'),('Highest Tower floor cleared','Höchste abgeschlossene Ebene der Unendlichen Grenze'),
 ('Expeditions completed and claimed','Abgeschlossene und abgeholte Expeditionen'),('Training attribute allocations','Trainings-Attributzuweisungen'),
 ('Ranks gained through promotion','Durch Beförderung erreichte Ränge'),('Highest current recruit level','Höchste aktuelle Rekrutenstufe'),
 ('Talent points spent on one recruit','Für einen Rekruten ausgegebene Talentpunkte'),('Highest owned gear enhancement','Höchste vorhandene Ausrüstungsaufwertung'),
 ('Matching set pieces equipped on one recruit','An einem Rekruten ausgerüstete passende Set-Teile'),
 ('Automated Operation Marks','Automatische Operationsmarken'),('Training Credits','Trainingsguthaben'),('Commendation Points','Auszeichnungspunkte'),
 ('Power Favor','Machtgunst'),('Daily Operations','Tägliche Operationen'),('Weekly Operations','Wöchentliche Operationen'),
 ('Daily Supplies','Tägliche Vorräte'),('Galactic Powers Exchange','Austausch Galaktischer Mächte'),('Outer Dark Survival','Überleben in der Äußeren Finsternis'),
 ('Daily Threat','Tägliche Bedrohung'),('Weekly Simulation','Wöchentliche Simulation'),('Weekly Cooperation','Wöchentliche Zusammenarbeit')]:
 tr(n,d)
write(DATA/'de.json',DE)
