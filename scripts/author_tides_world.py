"""Generate original authored Tides of Fortune world content from declarative schemas."""
from pathlib import Path
import json,re,copy,random
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'modules/legends-of-olympus';MOD=ROOT/'modules/tides-of-fortune';DATA=ROOT/'scripts/tides_world_data'
def read(p):return json.loads(p.read_text())
def src(n):return read(SRC/'content'/f'{n}.json')
def dst(n):return read(MOD/'content'/f'{n}.json')
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def w(n,x):write(MOD/'content'/f'{n}.json',x)
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def rows(s):return [tuple(x.split('|')) for x in s.strip().splitlines() if x.strip()]
DE={}
def tr(a,b):DE[a]=b;return a
SC=rows('''captain_quarters|Captain's Quarters|Kapitänskajüte|Warm timber captain's cabin lit by a brass lantern, compass rose upon parchment chart, tall stern windows opening toward the sea
brinewich_harbor|Brinewich Harbor|Hafen von Brinewich|Small sunrise harbor with weathered fishing boats, narrow quays, salt-stained brick houses and white sea birds in the distance
freeport_market|Freeport Marketplace|Freihafen-Marktplatz|Colorful independent island harbor market with striped canvas awnings, timber docks, baskets and tall merchant sailing ships beyond
lantern_tavern|Lantern Tavern|Laternenschenke|Empty dark wood tavern with amber lanterns, polished tables, brass mugs and shuttered harbor windows
crimson_deck|Crimson Deck|Purpurdeck|Broad weathered sailing ship deck at golden dusk, crimson canvas sails, coiled rope and billowing sea foam behind the rail
coral_beach|Coral Beach|Korallenstrand|Bright tropical shore, crystal turquoise shallows, pale sand, small beached boats and coconut palms
emerald_jungle|Emerald Jungle|Smaragddschungel|Lush tropical jungle path, dense climbing vines, palms and shafts of sunlight filtering through rainforest canopy
emerald_temple|Emerald Temple|Smaragdtempel|Ancient fictional island temple, moss-covered carved stones, fern-filled stairs and luminous green tropical canopy
blackwater_prison|Blackwater Prison|Gefängnis Schwarzwasser|Stone prison arcade with barred doors, rusted chains and pale reflected light from flooded lower chambers
ashport_palace|Ashport Palace|Palast von Ashport|Elegant maritime colonial assembly hall with polished dark wood, high shuttered windows, brass lanterns and rich burgundy drapery
iron_fort|Ironhead Fortress|Festung Eisenkopf|Weathered coastal stone fortress, sea-worn ramparts, archways and empty courtyard overlooking breaking waves
forgotten_lighthouse|Forgotten Lighthouse|Vergessener Leuchtturm|Abandoned rugged lighthouse on a rocky coast, rain-streaked lantern windows and restless gray sea
smugglers_cavern|Smuggler's Cavern|Schmugglerhöhle|Hidden tidal cave with timber landing, abandoned crates, hanging lanterns and turquoise reflected water
moonlit_harbor|Moonlit Harbor|Mondscheinhafen|Quiet nighttime harbor with blue moonlight, lantern reflections and dark silhouettes of tall sailing masts
ghost_ship|Hollow Fleet Deck|Deck der Hohlen Flotte|Spectral aged sailing ship deck bearing frayed sail silhouettes, transparent cyan wisps and fog over silver waves
sunken_cathedral|Sunken Cathedral|Versunkene Kathedrale|Submerged ancient stone nave with underwater sunbeams, soft drifting kelp and marine life, mysterious pearlescent atmosphere
drowned_crypt|Drowned Crypt|Gruft der Ertrunkenen|Flooded stone crypt filled with barnacle-covered sarcophagi, green reflections and curling spectral mist
whisper_island|Island of Whispers|Insel des Flüsterns|Mysterious black-sand island, tangled roots and luminous fog between ancient stones
leviathan_reef|Leviathan Reef|Leviathanriff|Sweeping ocean reef with towering coral structures, giant shadows beneath clear blue-green waves and a remote rock arch
kraken_trench|Kraken Trench|Krakengraben|Deep underwater trench, bioluminescent marine life, ancient anchors and a vast shadow fading into indigo depths
storm_sea|Tempest Sea|Sturmmeer|Storm-tossed sea with towering waves under dramatic dark clouds, distant lightning and far-off island silhouettes
fog_channel|Fog Channel|Nebelkanal|Dense mist over a quiet channel, faint silhouettes of sailing masts and steep forest islands
black_horizon|Black Horizon|Schwarzer Horizont|Vast unknown sea beneath indigo dusk, whirl-shaped distant clouds, black rock islands and an eerie luminous horizon
fortune_vault|Vault of Fortune|Gewölbe des Glücks|Huge hidden cavern chamber with weathered golden treasure, broken charts, carved wood chests and shafts of warm sunlight
shipwright_yard|Shipwright's Yard|Schiffswerft|Busy-looking but empty timber shipyard with a sailing hull under construction, neatly stacked beams, rope and brass fittings
cargo_hold|Cargo Hold|Frachtraum|Dark timber ship hold, neatly stacked sealed crates, barrels, canvas rolls and warm lantern light
training_deck|Crew Training Deck|Mannschaftsübungsdeck|Well-lit open deck and dock training yard with empty practice posts, timber rails and daylight
coral_cove|Coral Cove|Korallenbucht|Hidden secluded tropical cove, shallow turquoise water, curved palms and clean sandy landing
colonial_quay|Royal Quay|Königlicher Kai|Orderly harbor stone quay with patterned flags, warehouse arcades, tall white sailing vessels and pale morning light
endless_horizon|The Endless Horizon|Der endlose Horizont|Endless tropical sea horizon, rising watchtower of maritime ruins linked by island silhouettes and magnificent golden light
trade_quay|Silver Trade Quay|Silberhandelskai|Prosperous trading port with timber warehouses, bales of sailcloth, crates and silver-blue sails on merchant ships
wreck_shoals|Wreck Shoals|Wrackriffe|Weathered broken sailing ship hull resting between tidal rocks, torn canvas, seagrass and pale dawn reflected in water''')
SCENES={i:n for i,n,d,p in SC};SC_PROMPTS={i:p for i,n,d,p in SC}
for i,n,d,p in SC:tr(n,d)
CH=[
('sailors_beginning',"A Sailor's Beginning",'Die Anfänge eines Seefahrers',"An aging cartographer named Mara Venn leaves a sealed chart to the independent sailor Leandro Rocha. The crew must earn passage out of Brinewich and discover what the chart truly records.","Die betagte Kartografin Mara Venn hinterlässt dem unabhängigen Seefahrer Leandro Rocha eine versiegelte Karte. Die Crew muss sich ihre Passage aus Brinewich verdienen und die wahre Bedeutung der Karte entdecken.",rows('''The First Articles|Der erste Vertrag|brinewich_harbor|Resolve a dockside dispute and earn the trust of a crew seeking an honest berth.|Löse einen Streit am Kai und gewinne das Vertrauen einer Crew auf der Suche nach einer ehrlichen Fahrt.
Lantern Promise|Das Laternenversprechen|lantern_tavern|Meet Leandro in the lantern tavern and defend the sealed chart from rival claimants.|Triff Leandro in der Laternenschenke und verteidige die versiegelte Karte vor Rivalen.
Beneath the Pier|Unter dem Anleger|coral_cove|Seek the hidden chest that carries Mara's first annotation.|Suche die versteckte Truhe mit Maras erster Anmerkung.
Salt on the Wind|Salz im Wind|coral_beach|Guide the crew across a tropical landing contested by an independent company of treasure seekers.|Führe die Crew über eine tropische Landestelle, die von Schatzsuchern beansprucht wird.
The Keeper of the Light|Der Hüter des Lichts|forgotten_lighthouse|Confront the keeper blocking the final coastal signal and prove the chart is in worthy hands.|Stelle dich dem Hüter des letzten Küstensignals und beweise, dass die Karte in guten Händen ist.''')),
('trouble_freeport','Trouble in Freeport','Ärger im Freihafen',"Freeport's council refuses to recognize the chart unless its old ownership ledger is found. Inez de Bellamar, a sharp-eyed mediator, reveals that a powerful smuggler has hidden it.","Der Rat des Freihafens verweigert die Anerkennung der Karte ohne das alte Eigentumsregister. Die scharfsinnige Vermittlerin Inez de Bellamar enthüllt, dass ein Schmuggler das Register versteckt hat.",rows('''A Harbor Divided|Ein gespaltener Hafen|freeport_market|Protect a public meeting where the harbor's independent crews dispute the old ledger.|Schütze eine öffentliche Versammlung, bei der unabhängige Crews um das Register streiten.
Shadows at the Market|Schatten auf dem Markt|trade_quay|Recover a ledger page from a warehouse claimed by the Silver Trade Company.|Birg eine Registerseite aus einem Lagerhaus der Silberhandelsgesellschaft.
Half a Coin|Eine halbe Münze|moonlit_harbor|Follow Inez's clue to a quiet meeting beneath the moonlit quay.|Folge Inez' Hinweis zu einem Treffen am nächtlichen Kai.
The Flooded Passage|Die geflutete Passage|smugglers_cavern|Reach the hidden cave and defend the recovered ledger fragments.|Erreiche die verborgene Höhle und verteidige die Registerfragmente.
The Smuggler Prince|Der Schmugglerprinz|smugglers_cavern|Challenge a rival who claims sole ownership of the harbor's forgotten routes.|Fordere einen Rivalen heraus, der alleinigen Besitz an den vergessenen Routen beansprucht.''')),
('crimson_waters','The Crimson Waters','Die Purpurgewässer',"The ledger reveals a chain of unclaimed sea markers watched by the Crimson Corsairs. Admiral Ferran Vale insists the routes belong to the strongest crew.","Das Register offenbart eine Kette unbeanspruchter Seemarken, die von den Purpurkorsaren bewacht werden. Admiral Ferran Vale besteht darauf, dass die Routen der stärksten Mannschaft gehören.",rows('''Red Canvas|Rotes Segeltuch|crimson_deck|Face the corsairs guarding the entrance to the strait.|Stelle dich den Korsaren am Eingang der Meerenge.
The Abandoned Hold|Der verlassene Frachtraum|wreck_shoals|Recover an old marker from an abandoned wreck before rival scavengers claim it.|Birg eine alte Seemarke aus einem Wrack vor rivalisierenden Bergungstrupps.
Saltwater Trial|Salzwasserprobe|storm_sea|Outlast the rival crew as the weather closes around a sheltered landing.|Überstehe den Kampf gegen die rivalisierende Crew, während Sturm aufzieht.
The Admiral's Seal|Das Siegel des Admirals|colonial_quay|Confront the corsairs protecting the seal that dates Mara's chart.|Stelle dich den Korsaren, die das Siegel zur Datierung von Maras Karte bewachen.
Crimson Admiral|Purpuradmiral|crimson_deck|Defeat Admiral Ferran Vale in a character-scale encounter and reclaim the contested route.|Besiege Admiral Ferran Vale in einer Begegnung auf Charakterebene und gewinne die umstrittene Route zurück.''')),
('emerald_archipelago','The Emerald Archipelago','Das Smaragdarchipel',"Mara's chart charts a forgotten archipelago; Ayo Kande, an independent navigator, joins the search for the vanished harbor of the first mapmakers.","Maras Karte weist auf ein vergessenes Archipel. Der unabhängige Navigator Ayo Kande begleitet die Suche nach dem verschwundenen Hafen der ersten Kartografen.",rows('''Coral Landing|Korallenlandung|coral_beach|Secure the first landing while competing explorers dispute access to the shore.|Sichere die erste Landung, während konkurrierende Entdecker um den Zugang streiten.
Green Canopy|Grünes Blätterdach|emerald_jungle|Escort Ayo through a secluded jungle path toward an old stone waypoint.|Begleite Ayo durch den Dschungel zu einem alten steinernen Wegweiser.
Island of Whispers|Insel des Flüsterns|whisper_island|Investigate the warning scratched into the waypoint and face its uncanny guardians.|Untersuche die Warnung im Wegweiser und stelle dich seinen unheimlichen Wächtern.
The Cartographer's Stair|Treppe der Kartografen|emerald_temple|Recover an ancient survey record from the vine-covered stairs.|Birg einen alten Vermessungsbericht von den überwucherten Stufen.
The Emerald Guardian|Der Smaragdwächter|emerald_temple|Confront the custodian protecting the lost mapmakers' secret.|Stelle dich dem Hüter des Geheimnisses der verlorenen Kartografen.''')),
('broken_crown','The Broken Crown','Die zerbrochene Krone',"The survey record names the first Freeport charter. Ashport's governor intends to seize the chart; Inez must return home to testify that the old harbor agreement belonged to many powers.","Der Vermessungsbericht nennt die erste Freihafen-Charta. Ashports Gouverneur will die Karte beschlagnahmen. Inez muss zurückkehren und bezeugen, dass das alte Hafenabkommen vielen Mächten gehörte.",rows('''The Sealed Quay|Der versiegelte Kai|colonial_quay|Escort the delegation sent to present the disputed charter.|Begleite die Delegation zur Vorlage der umstrittenen Charta.
Ironhead Watch|Wache am Eisenkopf|iron_fort|Challenge the fort's custodians who refuse to recognize Freeport's passage.|Fordere die Festungshüter heraus, die Freihafens Passage nicht anerkennen.
A Prisoner's Record|Register eines Gefangenen|blackwater_prison|Protect the testimony of a witness held inside the coastal prison.|Schütze die Aussage eines Zeugen im Küstengefängnis.
The Council Chamber|Die Ratskammer|ashport_palace|Defend the council hearing as rival factions contest the charter.|Verteidige die Ratsanhörung, während rivalisierende Fraktionen die Charta anfechten.
The Governor's Claim|Der Anspruch des Gouverneurs|ashport_palace|Confront the Governor of Ashport and prevent the charter from being destroyed.|Stelle dich dem Gouverneur von Ashport und verhindere die Vernichtung der Charta.''')),
('drowned_fleet','The Drowned Fleet','Die ertrunkene Flotte',"The recovered charter mentions a fleet lost in a strange fog. Its spectral custodians remember Mara's predecessor; they believe the chart must be returned to the deep.","Die geborgene Charta erwähnt eine in seltsamem Nebel verlorene Flotte. Ihre spektralen Hüter erinnern sich an Maras Vorgänger und wollen die Karte der Tiefe zurückgeben.",rows('''Cold Lanterns|Kalte Laternen|fog_channel|Follow eerie lights beyond the fog-bound coast and confront the first spectral watch.|Folge unheimlichen Lichtern jenseits der Nebelküste und stelle dich der ersten Geisterwache.
Hollow Sails|Hohle Segel|ghost_ship|Enter the empty deck where spectral sailors repeat an unresolved promise.|Betritt das leere Deck, auf dem Geisterseeleute ein unerfülltes Versprechen wiederholen.
The Sunken Nave|Das versunkene Kirchenschiff|sunken_cathedral|Recover the names of the lost crews from preserved memorial stones.|Birg die Namen der verlorenen Crews von erhaltenen Gedenksteinen.
Debts of the Drowned|Schulden der Ertrunkenen|drowned_crypt|Protect the names as ancient cursed custodians rise from their flooded tombs.|Schütze die Namen, während verfluchte Hüter aus ihren gefluteten Gräbern steigen.
The Hollow Captain|Der hohle Kapitän|ghost_ship|Confront the ghostly captain guarding the last route and recover the lost crew's true promise.|Stelle dich dem Geisterkapitän und birg das wahre Versprechen der verlorenen Crew.''')),
('black_horizon','Beyond the Black Horizon','Jenseits des schwarzen Horizonts',"Ayo's reading shows the ghost fleet sailed beyond the mapped edge of the sea. The crew follows their last route, guided by a compass whose needle points at no known island.","Ayos Lesart zeigt, dass die Geisterflotte jenseits des kartierten Meeresrands segelte. Die Crew folgt ihrer letzten Route mit einem Kompass, dessen Nadel auf keine bekannte Insel weist.",rows('''Beyond the Charts|Jenseits der Karten|black_horizon|Reach a strange island visible only in the compass's reflected light.|Erreiche eine seltsame Insel, die nur im reflektierten Licht des Kompasses sichtbar ist.
Tempest Crossing|Sturmpassage|storm_sea|Protect the expedition during a shoreline confrontation under the darkening sky.|Schütze die Expedition bei einer Begegnung am Ufer unter drohendem Himmel.
The Leviathan Reef|Das Leviathanriff|leviathan_reef|Cross the luminous reef and investigate the enormous shadow beneath the waves.|Durchquere das leuchtende Riff und untersuche den gewaltigen Schatten unter den Wellen.
The Deep Archive|Das Archiv der Tiefe|kraken_trench|Find a submerged chart case among the ancient anchors of a vanished harbor.|Finde ein versunkenes Kartenetui zwischen alten Ankern eines verschwundenen Hafens.
The Leviathan's Passage|Die Passage des Leviathans|leviathan_reef|Challenge the ancient creature guarding the passage beyond the final chart marker.|Fordere das alte Wesen heraus, das die Passage jenseits der letzten Seemarke bewacht.''')),
('fortune_kings','The Fortune of Kings','Das Glück der Könige',"The chart leads not to a royal hoard alone, but to records of a shared maritime agreement. Rival powers converge on the final island. Leandro, Inez and Ayo urge the crew to preserve a free sea rather than crown another solitary ruler.","Die Karte führt nicht nur zu einem königlichen Schatz, sondern zu Aufzeichnungen eines gemeinsamen Seeabkommens. Rivalisierende Mächte treffen auf der letzten Insel zusammen. Leandro, Inez und Ayo wollen ein freies Meer bewahren, statt einen weiteren Alleinherrscher zu krönen.",rows('''The Last Anchorage|Der letzte Ankerplatz|coral_cove|Secure the landing while competing crews debate possession of the old agreement.|Sichere die Landung, während konkurrierende Crews über den Besitz des alten Abkommens streiten.
The Narrow Gate|Das schmale Tor|whisper_island|Reach the hidden passage as the island's spectral sentinels gather.|Erreiche die versteckte Passage, während sich die Geisterwächter der Insel versammeln.
Gold and Memory|Gold und Erinnerung|fortune_vault|Find the records beneath the treasure and protect them from opportunistic claimants.|Finde die Aufzeichnungen unter dem Schatz und schütze sie vor opportunistischen Rivalen.
A Sea Without Chains|Ein Meer ohne Ketten|black_horizon|Defend the agreement's witnesses against powers demanding sole ownership of the routes.|Verteidige die Zeugen des Abkommens vor Mächten, die alle Routen allein besitzen wollen.
The Fortune of Kings|Das Glück der Könige|fortune_vault|Confront the Drowned King and choose a shared living record over a crown that binds every crew.|Stelle dich dem König der Ertrunkenen und bewahre ein gemeinsames lebendiges Gedächtnis statt einer Krone, die jede Crew bindet.'''))
]
BOS=rows('''lightkeeper|The Lantern Keeper|Der Laternenhüter|forgotten_lighthouse|humans|privateer|Weathered adult male watchman in faded blue coat and brass lantern, salt-streaked beard and tired face|blunt|debuff|strike
smuggler_prince|The Smuggler Prince|Der Schmugglerprinz|smugglers_cavern|humans|smuggler|Adult female merchant outlaw in burgundy headscarf, patterned waistcoat and brass jewelry|piercing|resource_drain|feedback
crimson_admiral|Admiral Ferran Vale|Admiral Ferran Vale|crimson_deck|humans|captain|Adult male imposing corsair in crimson embroidered maritime coat, weathered face and broad feathered hat|slashing|summon|strike
emerald_guardian|Emerald Guardian|Der Smaragdwächter|emerald_temple|cursed_mariners|sea_witch|Ancient cursed island sentinel with luminous green branching coral growths across skin and moss-covered ritual cloak|curse|debuff|pulse
governor|Governor of Ashport|Gouverneur von Ashport|ashport_palace|humans|first_mate|Adult female dignitary in dark burgundy silk and high embroidered maritime collar, gold sealing ring and austere expression|ballistic|debuff|purge
hollow_captain|The Hollow Captain|Der hohle Kapitän|ghost_ship|sea_wraiths|ghostblade|Translucent spectral adult captain with glowing empty eyes, dissolving shoulders and ragged ghostly coat, visible mist instead of a solid torso|spectral|summon|drain
leviathan|The Leviathan|Der Leviathan|leviathan_reef|cursed_mariners|boarding_master|An immense nonhumanoid mythical sea serpent with armored scales, vast coiled marine body, fin crest, barnacle plates and glowing eyes; wide full-body ocean composition, no human limbs or face|water|strike|pulse_debuff
drowned_king|The Drowned King|Der König der Ertrunkenen|fortune_vault|drowned|ghostblade|Ancient drowned undead monarch with visible salt-decayed skin, moss and coral fused to skeletal jaw, hollow glimmering eyes and weathered sea crown, unmistakably undead|curse|summon|pulse_debuff
iron_commodore|The Iron Commodore|Der eiserne Kommodore|iron_fort|humans|marine|Adult male officer in navy-blue and antique brass coat with weathered armor plates, stern expression and polished tricorn|blunt|shield|strike
widow_blackwater|The Widow of Blackwater|Die Witwe von Schwarzwasser|blackwater_prison|cursed_mariners|saboteur|Adult female cursed mariner with visible black salt-veins, pale luminous eyes and ragged dark hood|poison|debuff|drain
kraken|The Kraken|Der Kraken|kraken_trench|cursed_mariners|sea_witch|An enormous cephalopod sea monster with eight visible curling tentacles, huge mantle, glowing wide-set eyes and suction-cup texture, underwater panoramic full creature silhouette, no human body|water|summon|pulse
cursed_navigator|The Cursed Navigator|Der verfluchte Navigator|sunken_cathedral|cursed_mariners|navigator|Adult cursed mariner with coral-marked hands, luminous veins and salt-crusted face bent over an aged compass, visible altered anatomy|lightning|resource_drain|feedback
tempest_wraith|The Tempest Wraith|Der Sturmgeist|storm_sea|sea_wraiths|sea_witch|Translucent spectral mariner formed from luminous sea mist, ghostly eyes and lightning-shaped dissolving limbs|lightning|pulse|pulse_debuff
last_corsair|The Last Corsair|Der letzte Korsar|black_horizon|humans|duelist|Adult female veteran corsair with practical wind-worn blue vest, embroidered scarf and weathered face, bright silver jewelry|slashing|debuff|strike
blackwater_warden|Blackwater Warden|Schwarzwasser-Wächter|drowned_crypt|drowned|marine|Reanimated drowned guardian with waterlogged blue-gray decaying flesh, barnacles on exposed cheekbones and seaweed-covered tattered uniform|spectral|shield|purge'''.replace('|duelist|','|swashbuckler|'))
PIDS=['humans','cursed_mariners','drowned','sea_wraiths']
ORIG=['brinewich','bellemar','solamar','costa','veldhaven','dunreach','goldshore','iroko_coast','pearl_keys']
POLIDS=['black_flag_brotherhood','royal_armada','crimson_corsairs','silver_trade_company','freeport_alliance','ashen_buccaneers','emerald_navigators','broken_crown','silent_tide','golden_compass_society','iron_harbor_guild','drowned_covenant']
CIDS=['captain','first_mate','swashbuckler','buccaneer','privateer','musketeer','sharpshooter','gunner','boarding_master','marine','navigator','surgeon','quartermaster','smuggler','treasure_hunter','saboteur','sea_witch','ghostblade']
COL=['#bb9c62','#367f80','#a25154','#517f75','#426087','#75598d','#598ca7','#b28a40']
# Source from previous schemas only; every authored setting term is replaced.
oldsp=list(src('species'));oldcl=[c['id'] for c in src('classes')]
CM=dict(zip(oldcl,['marine','swashbuckler','sharpshooter','boarding_master','treasure_hunter','buccaneer','navigator','surgeon','captain','gunner','musketeer','saboteur','ghostblade','sea_witch','quartermaster','smuggler','first_mate','privateer']))
PM={p:PIDS[i%len(PIDS)] for i,p in enumerate(oldsp)}
DM=dict(physical='blunt',piercing='piercing',fire='fire',frost='water',lightning='lightning',water='water',earth='blunt',poison='poison',divine='spectral',shadow='curse',soul='spectral',psychic='curse',mana='curse_energy',rage='momentum',divine_energy='morale',soul_essence='spectral_essence')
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
   if k in ('classes','factions','groups','required_classes','excluded_classes','origins') and isinstance(v,list):x[k]=list(dict.fromkeys(v))
   else:unique_requirements(v)
 if isinstance(x,list):
  for y in x:unique_requirements(y)
species=dst('species');classes={x['id']:x for x in dst('classes')};factions=dst('factions');names=read(MOD/'names/names.json')['pools']
rarity=dst('rarity') if (MOD/'content/rarity.json').exists() else src('rarity')
caps={r['rank']:r['max_level'] for r in rarity}
power_members={m['id']:m for d in dst('groupings') if d['id']=='power' for m in d['members']}
def power_for(cid,preferred):
 return next(x for x in [preferred,*POLIDS] if not power_members[x].get('classes') or cid in power_members[x]['classes'])
chapter_powers=['black_flag_brotherhood','silent_tide','crimson_corsairs','emerald_navigators','royal_armada','drowned_covenant','drowned_covenant','broken_crown']
boss_powers=['freeport_alliance','silent_tide','crimson_corsairs','emerald_navigators','royal_armada','drowned_covenant','drowned_covenant','drowned_covenant','royal_armada','silent_tide','drowned_covenant','drowned_covenant','drowned_covenant','ashen_buccaneers','drowned_covenant']
def legal(pid,cid):return cid if cid in species[pid]['allowed_classes'] else species[pid]['allowed_classes'][0]
def pick_gender(pid,k):return 'female' if k%2 else 'male'
def enemy_name(pid,gender,i):
 pool=names.get(ORIG[i%len(ORIG)]) or names.get(pid) or next(iter(names.values()))
 f=pool.get('first_'+gender) or pool['first'];l=pool['last']
 return ' '.join(x for x in (f[i%len(f)],l[(i*7+i//max(1,len(f)))%len(l)]) if x)
def phase_text(mech):
 a={'shield':('Reinforces a temporary guard','verstärkt einen temporären Schutz'),
 'strike':('Projects a focused damaging tide','erzeugt eine konzentrierte Schadenswelle'),
 'debuff':('Disrupts enemy performance','stört die gegnerische Leistung'),
 'feedback':('Returns pressure to attackers','wirft Druck auf Angreifer zurück'),
 'pulse':('Releases a damaging area pulse','setzt einen schädigenden Flächenimpuls frei'),
 'repair':('Recovers a limited fraction of vitality','regeneriert einen begrenzten Teil der Vitalität'),
 'pulse_debuff':('Releases a disruptive tide','setzt eine störende Schadenswelle frei'),
 'resource_drain':('Drains a resource from combatants','entzieht Kämpfenden eine Ressource'),
 'summon':('Calls a limited support companion','ruft eine begrenzte Hilfseinheit'),
 'drain':('Transfers a fraction of vitality','überträgt einen Teil der Vitalität'),
 'purge':('Clears negative effects','entfernt negative Effekte')}[mech]
 return tr(a[0]+' every third turn.',a[1]+' in jeder dritten Runde.')
status_map={'blunt':'shaken','slashing':'bleeding','piercing':'marked','ballistic':'intimidated','explosive':'powder_burn','fire':'burning','poison':'poisoned','water':'drenched','lightning':'storm_mark','spectral':'haunted','curse':'salt_curse'}
bosses=[]
for i,(sid,name,de,scene,pid,cid,visual,typ,m2,m3) in enumerate(BOS):
 cid=legal(pid,cid);minpid=PIDS[(i+2)%len(PIDS)];mincl=species[minpid]['allowed_classes'][-1]
 rank=min(6,2+i//3);lev=min(caps[rank],6+i*10);phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,m2,.66),(2,m3,.33)]:
  power={'shield':.065,'repair':.045,'purge':1,'debuff':1,'pulse_debuff':.045,'pulse':.055,'strike':.075,'drain':.04,'feedback':.06,'resource_drain':1,'summon':1}[mech]
  nm=tr(['Opening: ','Rising Tide: ','Last Stand: '][ph]+name,['Auftakt: ','Steigende Flut: ','Letztes Gefecht: '][ph]+de)
  p=dict(name=nm,threshold=threshold,mechanic=mech,power=power,description=phase_text(mech),telegraph=phase_text(mech),defense=[1.05,1.02,.92][ph],attack=[1,1.06,1.12][ph],initiative=[1,1.04,1.08][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','drain','feedback']:p['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:p['status']=status_map[typ]
  if mech=='summon':p['summon']={'crimson_admiral':'deckhand_guard','hollow_captain':'phantom_mate','drowned_king':'spectral_hound','kraken':'reef_spirit'}.get(sid,'gull_scout')
  if mech=='resource_drain':p['resource']='stamina'
  phases.append(p)
 tr(name,de)
 desc=tr(f'{name} guards {SCENES[scene]}. {visual}.',f'{de} bewacht {DE[SCENES[scene]]}. Die charakteristische Erscheinung wird durch das individuelle Porträtmotiv bestimmt.')
 b=dict(id='lost_shore_'+sid,name=name,description=desc,background=scene,color=COL[i%len(COL)],archetype=cid,faction_id=pid,rank=rank,level=lev,hp_factor=round(1.95+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=mincl,minion_faction_id=minpid,portrait_hint=visual,set_id=sid+'_relics',set_name=tr(name+' Relics',de+'-Relikte'),resistances={typ:.16,'blunt' if typ!='blunt' else 'lightning':-.09},phases=phases,gender='female' if sid in ('smuggler_prince','governor','widow_blackwater','last_corsair') else 'male',minion_gender=pick_gender(minpid,i+1))
 b['groups']={'origin':ORIG[i%len(ORIG)],'power':power_for(cid,boss_powers[i])};b['minion_groups']={'origin':ORIG[(i+2)%len(ORIG)],'power':power_for(mincl,boss_powers[i])}
 if sid in ('leviathan','kraken'):b['portrait_subject_override']=True
 bosses.append(b)
w('bosses',bosses)
campaign=[];used=set()
for ci,(chid,title,de,story,destory,missions) in enumerate(CH):
 tr(title,de);tr(story,destory);out=[]
 for mi,(mname,mde,scene,mstory,mdestory) in enumerate(missions):
  tr(mname,mde);tr(mstory,mdestory)
  level=1+ci*14+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(r for r,maxl in caps.items() if maxl>=level));size=min(5,2+ci//2+(mi>=2));enc=[]
  for j in range(size):
   # Ordinary human sailors dominate; supernatural foes become prevalent only in cursed waters.
   pid='humans' if (ci<5 or j%3==0) else PIDS[1+(ci+mi+j)%3]
   allowed=species[pid]['allowed_classes'];cid=allowed[(ci+mi+j*3)%len(allowed)]
   g=pick_gender(pid,ci+mi+j);i=ci*101+mi*19+j*11
   nm=enemy_name(pid,g,i)
   while nm in used:
    i+=1;nm=enemy_name(pid,g,i)
   used.add(nm)
   sub=species[pid]['subtypes'][(ci+mi+j)%len(species[pid]['subtypes'])]
   form=sub['forms'][0]['value'] if isinstance(sub['forms'][0],dict) else sub['forms'][0]
   enc.append(dict(name=nm,faction_id=pid,archetype=cid,appearance=f'{species[pid]["portrait_hint"]}; {sub.get("portrait_hint",sub.get("traits",""))}; {form}; {classes[cid]["portrait_hint"]}',level=max(1,level-j%2),gender=g,subtype=sub['id'],form=form,groups={'origin':ORIG[i%len(ORIG)],'power':power_for(cid,chapter_powers[ci])}))
  row=dict(id=slug(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*12+mi*3,background=scene,difficulty='normal' if ci<4 else 'hard',round_limit=48+ci*3,encounter=enc)
  if mi==4:
   b=bosses[ci];enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],resistances=b['resistances'],groups=b['groups'],**({'portrait_subject_override':True} if b.get('portrait_subject_override') else {}))
   row['boss']=dict(hp_factor=round(1.15+ci*.028,3),attack_factor=round(.91+ci*.01,3),phases=copy.deepcopy(b['phases']))
  out.append(row)
 campaign.append(dict(id=chid,name=title,story=story,color=COL[ci],background=missions[0][2],missions=out))
w('campaign',campaign)
RA=rows('''siege_freeport|Siege of Freeport|Belagerung des Freihafens|1
crimson_tide|Crimson Tide|Purpurflut|2
lost_emeraldbay|Lost Emerald Bay|Verlorene Smaragdbucht|3
governors_last_stand|The Governor's Last Stand|Letztes Gefecht des Gouverneurs|4
ghost_armada|The Ghost Armada|Die Geisterarmada|5
hunt_leviathan|Hunt for the Leviathan|Jagd auf den Leviathan|6
krakens_domain|The Kraken's Domain|Reich des Kraken|10
drowned_kingdom|The Drowned Kingdom|Das ertrunkene Königreich|7''')
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bosses[int(idx)];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Outer Anchorage','Äußerer Ankerplatz'),('Hidden Passage','Versteckte Passage'),('The Guardian','Der Wächter'),('Last Tide','Letzte Flut')][:3+(i%2)]):
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*14+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate the crew before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere die Crew vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'Legendary encounter with {b["name"]} at {SCENES[b["background"]]}.',f'Legendäre Begegnung mit {DE[b["name"]]} in {DE[SCENES[b["background"]]]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Relics',de+'-Relikte'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# Equipment from the validated generic schema; all visible item concepts are original maritime content.
oldg=src('gear_rules');oldboss=src('bosses');oldraid=src('raids')
SM={x['set_id']:y['set_id'] for x,y in zip(oldboss,bosses)}
SM.update({x['set_id']:y['set_id'] for x,y in zip(oldraid,raids)})
SM.update({'ascension_set':'endless_horizon_set','hero_mark':'privateer_warrant_set'})
SM.update({'faction_'+k:'faction_'+v for k,v in PM.items()})
REG=rows('''Black Captain's Regalia|Schwarze Kapitänsregalien
Royal Marine Arsenal|Arsenal der königlichen Marine
Emerald Navigator|Smaragd-Navigator
Ghosts of the Deep|Geister der Tiefe
Crimson Boarding Gear|Purpur-Enterausrüstung
Admiral's Command|Befehl des Admirals
Cursed Buccaneer|Verfluchter Bukanier
Fortune Seeker|Glückssucher
Silent Smuggler|Stiller Schmuggler
Iron Harbor Defender|Verteidiger des Eisenhafens
Tavern Duelist|Schenkenduellant
Silver Merchant|Silberhändler
Horizon Watch|Horizontwache
Drowned Oath|Eid der Ertrunkenen
Storm Rider|Sturmreiter
Broken Crown Scout|Kundschafter der zerbrochenen Krone
Sea Witch's Fortune|Glück der Meerhexe
Coral Guardian|Korallenwächter
Carved Anchor|Geschnitzter Anker
Royal Charter|Königliche Charta''')
GS=[k for k in oldg['sets'] if k not in SM]
for old,(n,d) in zip(GS,REG):SM[old]='tf_'+slug(n)
MERGE={**SM,**DM,**PM,**CM}
CAT={
'sword':('Cutlass','Entersäbel','curved maritime blade with brass hand guard and worn dark grip'),
'greatsword':('Boarding Sabre','Entersäbel','large curved single-edge maritime sabre with broad iron hand guard'),
'dagger':('Dagger','Dolch','small period-inspired ceremonial dagger with leather grip'),
'axe':('Boarding Axe','Enteraxt','compact antique iron boarding axe with carved weathered wood handle'),
'greataxe':('Heavy Boarding Axe','Schwere Enteraxt','large antique boarding axe with broad crescent head and wooden shaft'),
'mace':('Sailor Club','Seemannskeule','carved wooden knobbed ceremonial club wrapped in old rope'),
'warhammer':('Dock Hammer','Kaihammer','heavy antique hand tool with blunt square metal head and wooden grip'),
'spear':('Harpoon','Harpune','long antique maritime harpoon silhouette with wrapped wooden shaft'),
'halberd':('Boarding Pike','Enterpike','period maritime boarding pike with long weathered wooden pole'),
'bow':('Musket','Muskete','stylized gold-era maritime musket with dark wooden stock and engraved brass ornament, fictional game object'),
'crossbow':('Blunderbuss','Donnerbüchse','stylized antique broad-mouthed maritime firearm silhouette with timber stock and brass scrollwork, fictional game object'),
'staff':('Sea Witch Staff','Stab der Meerhexe','twisted driftwood staff decorated with shells and supernatural turquoise light'),
'wand':('Flintlock Pistol','Steinschlosspistole','stylized antique maritime sidearm silhouette with carved dark wood and ornate brass decoration, fictional game object'),
'focus':('Spyglass','Fernrohr','telescoping antique brass spyglass with intricately engraved collar'),
'fist':('Boarding Fistguard','Enterfaustschutz','leather glove with reinforced brass ornament and padded stitching'),
'shield':('Boarding Buckler','Enterbuckler','small circular wood and iron maritime buckler'),
'light_armor':('Leather Vest','Lederweste','period leather sailor vest with stitched margins'),
'medium_armor':('Reinforced Coat','Verstärkter Mantel','weather-tanned maritime officer coat with reinforced shoulders'),
'heavy_armor':('Marine Cuirass','Marine-Kürass','period maritime breastplate over dark cloth, brass and iron panels'),
'robe':('Occult Sailor Garb','Okkultes Seefahrergewand','weathered cloak and vest with bone, bead and shell motifs'),
'helmet':('Officer Tricorn','Offiziersdreispitz','antique officer tricorn hat with weathered gold braid'),
'hood':('Sailor Headwear','Seemannskopfbedeckung','colorful woven period headscarf with simple stitched edging'),
'arm_guards':('Bracers','Armschienen','pair of period leather and brass forearm pieces'),
'gloves':('Gloves','Handschuhe','pair of dark weathered leather sailing gloves'),
'leg_guards':('Trousers','Seefahrerhose','pair of sturdy period fabric and leather trousers'),
'boots':('Sailing Boots','Seefahrerstiefel','pair of tall weathered leather maritime boots'),
'cloak':('Captain Coat','Kapitänsmantel','long maritime coat with embroidered cuffs and brass buttons'),
'ring':('Signet Ring','Siegelring','single antique brass ring with intricate nautical seal'),
'amulet':('Compass Amulet','Kompassamulett','small antique brass compass pendant with glass and chain'),
'totem':('Lucky Charm','Glücksamulett','single knotted sailor charm with shells and wooden beads'),
'grimoire':('Chart Case','Kartenetui','aged leather map case with brass closure and parchment'),
'relic':('Cursed Relic','Verfluchtes Relikt','single old nautical relic with barnacles, tarnished metal and subtle spectral haze'),
'trident':('Trident','Dreizack','antique three-pronged maritime ceremonial trident with patinated bronze')
}
BASE=rows('''Brinewich Cutlass|Brinewich-Entersäbel
Pearl Cutlass|Perlen-Entersäbel
Black Flag Sabre|Schwarzflaggen-Säbel
Crimson Boarding Sabre|Purpur-Entersäbel
Silent Dagger|Stiller Dolch
Coral Dirk|Korallendolch
Iron Harbor Axe|Eisenhafen-Axt
Silver Boarding Axe|Silberne Enteraxt
Ashen Broad Axe|Aschene Breitaxt
Dockhand Club|Kaikeule
Storm Hammer|Sturmhammer
Reef Harpoon|Riffharpune
Armada Boarding Pike|Armada-Enterpike
Royal Musket|Königliche Muskete
Copper Musket|Kupfer-Muskete
Freeport Blunderbuss|Freihafen-Donnerbüchse
Coral Witch Staff|Stab der Korallenhexe
Drowned Driftwood Staff|Ertrunkener Treibholzstab
Silver Flintlock|Silberne Steinschlosspistole
Brass Flintlock|Messing-Steinschlosspistole
Iron Fistguard|Eisenfaustschutz
Oak Buckler|Eichenbuckler
Marine Buckler|Marinebuckler
Emerald Spyglass|Smaragdfernrohr
Golden Spyglass|Goldfernrohr
Pearl Knot Charm|Perlenknotentalisman
Weathered Chart Case|Verwittertes Kartenetui
Hollow Captain's Relic|Relikt des hohlen Kapitäns
Royal Tricorn|Königlicher Dreispitz
Admiral's Tricorn|Dreispitz des Admirals
Coral Crown|Korallenkrone
Crimson Bandana|Purpurnes Kopftuch
Silver Headscarf|Silbernes Kopftuch
Emerald Bandana|Smaragdgrünes Kopftuch
Freeport Leather Vest|Freihafen-Lederweste
Sailcloth Vest|Segeltuchweste
Boarding Reinforced Coat|Verstärkter Entermantel
Harbor Guard Coat|Hafenwachenmantel
Armada Cuirass|Armada-Kürass
Iron Commodore's Plate|Panzer des eisernen Kommodore
Drowned Witch Garb|Gewand der ertrunkenen Hexe
Coral Ritual Vest|Korallenritualweste
Ashen Sailor Garb|Aschenes Seefahrergewand
Copper Bracer|Kupferarmschiene
Royal Bracer|Königliche Armschiene
Sailor Wrist Wrap|Seemannshandgelenkband
Leather Deck Gloves|Leder-Deckhandschuhe
Sailmaker's Gloves|Segelmacherhandschuhe
Marine Guard Gloves|Marinewachenhandschuhe
Boarding Trousers|Enterhose
Sailor Trousers|Seefahrerhose
Reinforced Deck Trousers|Verstärkte Deckhose
Harbor Boots|Hafenstiefel
Navigator's Boots|Navigatorstiefel
Island Boots|Inselstiefel
Freeport Captain Coat|Freihafen-Kapitänsmantel
Silent Tide Mantle|Mantel der Stillen Flut
Emerald Explorer Coat|Smaragd-Entdeckermantel
Spectral Shroud|Spektraltuch
Silver Signet|Silbersiegelring
Crimson Ruby Ring|Purpur-Rubinring
Moon Pearl Ring|Mondperlenring
Emerald Signet|Smaragdsiegelring
Obsidian Ring|Obsidianring
Golden Compass|Goldkompass
Silver Compass Amulet|Silberkompass-Amulett
Mariner's Medallion|Seefahrermedaillon
Fortune's Knot|Glücksknoten
Drowned King's Relic|Relikt des Königs der Ertrunkenen
Coral Trident|Korallendreizack''')
basekeys=['steel_sword','moon_sword','iron_greatsword','runed_greatsword','shadow_dagger','leaf_dagger','iron_axe','silver_axe','double_axe','war_mace','stone_hammer','guard_spear','thorn_halberd','woodland_bow','moon_bow','oak_crossbow','crystal_staff','root_staff','silver_wand','ember_wand','rune_fist','wood_shield','rune_shield','crystal_focus','amber_focus','wild_totem','arcane_grimoire','ancient_relic','steel_helm','rune_helm','dragon_helm','shadow_hood','silk_hood','forest_hood','leather_jerkin','silk_vest','chain_tunic','scale_jerkin','plate_cuirass','mithril_cuirass','arcane_robe','grove_robe','ember_robe','bronze_bracer','rune_bracer','leather_bracer','leather_gloves','woven_gloves','scale_gloves','iron_greaves','silk_leggings','mithril_greaves','travel_boots','rune_boots','forest_boots','wayfarer_cloak','shadow_cloak','woodland_cloak','star_cloak','silver_ring','ruby_ring','moonstone_ring','emerald_ring','obsidian_ring','laurel_pendant','moon_talisman','sun_medallion','grove_totem','crystal_relic','abyss_trident']
base_map=dict(zip(basekeys,BASE));assert len(basekeys)==len(BASE)
MAT=rows('''Salvaged Fittings|Geborgene Beschläge
Silver Ore|Silbererz
Brass Alloy|Messinglegierung
Volcanic Glass|Vulkanglas
Tanned Leather|Gegerbtes Leder
Fine Sailcloth|Feines Segeltuch
Seasoned Timber|Abgelagertes Holz
Ancient Brass Core|Alter Messingkern
Sea Essence|Meeresessenz
Spectral Fragments|Spektralfragmente
Coral Plates|Korallenplatten
Luminous Pearls|Leuchtperlen
Medicinal Herbs|Heilkräuter
Uncut Gems|Ungeschliffene Edelsteine
Ruby Shard|Rubinsplitter
Sapphire Shard|Saphirsplitter
Emerald Shard|Smaragdsplitter
Amber Shard|Bernsteinsplitter
Moon Pearl|Mondperle
Anchor Charm|Ankeramulett
Compass Charm|Kompassamulett
Wind Charm|Windamulett
Mariner's Charm|Seefahreramulett
Tide Charm|Gezeitenamulett
Vital Sea Essence|Vitale Meeresessenz
Ember Coral|Glutkoralle
Frozen Pearl|Gefrorene Perle
Spectral Pearl|Spektralperle
Flame Engraving|Flammengravur
Tide Engraving|Gezeitengravur
Precision Engraving|Präzisionsgravur
Scarlet Engraving|Scharlachgravur
Harbor Engraving|Hafengravur
Anchor Engraving|Ankergravur
Shadow Engraving|Schattengravur
Storm Engraving|Sturmgravur
Spirit Engraving|Geistergravur
Vital Engraving|Vitalgravur''')
g=remap(oldg,MERGE);g['sets']=copy.deepcopy(factions['sets'])
for old,(n,de) in zip(GS,REG):g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='weathered timber, sailcloth, brass and nautical motif of '+n.lower())
reference_boss=[oldg['sets'][x['set_id']] for x in oldboss];reference_raid=[oldg['sets'][x['set_id']] for x in oldraid]
for i,b in enumerate(bosses):g['sets'][b['set_id']]=dict(remap(reference_boss[i%len(reference_boss)],MERGE),name=b['set_name'],theme='aged brass and sea-worn nautical gear decorated with motifs of '+b['name']+', not a character or creature')
for i,r in enumerate(raids):g['sets'][r['set_id']]=dict(remap(reference_raid[i%len(reference_raid)],MERGE),name=r['set_name'],theme='maritime brass insignia of '+r['name'])
for old,n,de in [('ascension_set','Endless Horizon Relics','Relikte des endlosen Horizonts'),('hero_mark','Privateer Warrant Relics','Kaperbrief-Relikte')]:
 g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='antique compass rose in gold brass and dark blue enamel')
POL=rows('''Black Flag Brotherhood|Schwarzflaggen-Bruderschaft
Royal Armada|Königliche Armada
Crimson Corsairs|Purpurkorsaren
Silver Trade Company|Silberhandelsgesellschaft
Freeport Alliance|Freihafen-Allianz
Ashen Buccaneers|Aschene Bukaniere
Emerald Navigators|Smaragd-Navigatoren
Broken Crown|Zerbrochene Krone
Silent Tide|Stille Flut
Golden Compass Society|Gesellschaft des Goldkompasses
Iron Harbor Guild|Eisenhafen-Gilde
The Drowned Covenant|Bund der Ertrunkenen''')
for i,(pid,(nm,de)) in enumerate(zip(POLIDS,POL)):
 g['sets']['power_'+pid]=dict(name=tr(nm+' Regalia',de+'-Regalien'),theme=nm+' embroidered maritime insignia in brass and '+COL[i%8],bonuses={'2':{'initiative':1.5},'4':{'defense':2,'accuracy':.01},'6':{'attack':2,'status_resistance':.01}},boss_only=True,requirements={'group:power':[pid]})
g['slot_labels'].update(head='Headwear',body_armor='Sailor Armor',cloak='Coat',amulet='Compass / Amulet')
for n,d in [('Headwear','Kopfbedeckung'),('Sailor Armor','Seefahrerrüstung'),('Coat','Mantel'),('Compass / Amulet','Kompass / Amulett')]:tr(n,d)
for cid,x in g['categories'].items():
 n,d,vis=CAT[cid];x.update(name=tr(n,d),description=tr(f'{n}: {vis}.',f'{d}: maritimes Ausrüstungsstück mit eigenständiger visueller Gestaltung.'),icon_prompt=f'One centered emblem of {vis}, neutral mid gray, no text',prompt=f'One full {vis}, centered on uniform neutral medium gray, no letters')
for slot,v in g['bases'].items():
 for x in v:
  n,d=base_map[x['id']];x['name']=tr(n,d);x['visual']=f'{n}: {CAT[x["category"]][2]}, antique nautical craftsmanship and patinated materials'
  # Remove inherited fantasy-only restrictions and define explicit maritime restrictions below.
  x.pop('requirements',None)
EXTRA=[
('main_hand','rapier','Freeport Rapier','Freihafen-Rapier','sword','slender antique rapier with ornate brass swept guard',{'classes':['swashbuckler','privateer','first_mate','treasure_hunter']}),
('main_hand','short_sword','Narrow Deck Sword','Kurzes Deckschwert','sword','short antique sword with simple wood and iron hilt',{}),
('off_hand','dueling_pistol','Duelist Flintlock','Duellanten-Steinschlosspistole','wand','ornate fictional gold-era pistol silhouette with pearl decoration',{'classes':['swashbuckler','privateer','musketeer','sharpshooter']}),
('body_armor','armada_uniform','Royal Armada Officer Coat','Offiziersmantel der Königlichen Armada','medium_armor','embroidered navy-blue period officer coat with gold buttons',{'group:power':['royal_armada']}),
('head','silk_bandanna','Silk Sailor Bandanna','Seidenkopftuch','hood','rolled deep red silk pirate scarf with maritime stitching',{}),
('amulet','ghost_anchor','Spectral Anchor Relic','Spektralanker-Relikt','relic','small transparent ghostly anchor relic and dark silver chain',{'factions':['sea_wraiths','drowned','cursed_mariners']}),
('ring_left','mara_compass_ring','Mara Compass Ring','Maras Kompassring','ring','antique gold ring in shape of compass rose',{}),
('off_hand','brass_compass','Brass Navigator Compass','Messing-Navigatorkompass','focus','compact antique brass navigation compass with engraved rose',{'classes':['navigator','captain','quartermaster','treasure_hunter','privateer']}),
('main_hand','double_cutlass','Twin-Tide Cutlass','Doppelflutsäbel','sword','polished curved maritime blade with turquoise enamel guard',{'classes':['swashbuckler','ghostblade','boarding_master']}),
('body_armor','cursed_sailcloth','Cursed Sailcloth','Verfluchtes Segeltuch','robe','ragged sea-green spectral garment, shell-and-rope decorations',{'factions':['cursed_mariners','drowned','sea_wraiths']}),
]
for slot,bid,n,de,cat,vis,req in EXTRA:g['bases'][slot].append(dict(id=bid,name=tr(n,de),category=cat,visual=vis,**({'requirements':req} if req else {})))
front=['captain','first_mate','swashbuckler','buccaneer','privateer','boarding_master','marine','ghostblade','treasure_hunter','saboteur']
ranged=['captain','first_mate','buccaneer','privateer','musketeer','sharpshooter','gunner','marine','smuggler','treasure_hunter','saboteur','swashbuckler']
magic=['sea_witch','ghostblade','navigator','surgeon','quartermaster','treasure_hunter','smuggler','captain']
light=['swashbuckler','smuggler','treasure_hunter','navigator','surgeon','quartermaster','musketeer','sharpshooter','saboteur']
for cid,req in [('sword',front+light),('greatsword',front),('dagger',light+front),('axe',front),('greataxe',front),('mace',front+magic),('warhammer',front),('spear',front),('halberd',front),('bow',ranged),('crossbow',ranged),('staff',magic),('wand',ranged),('focus',magic+front),('fist',front+light),('shield',front+['surgeon','quartermaster']),('medium_armor',front+light+ranged),('heavy_armor',front),('robe',magic),('totem',magic+front),('grimoire',magic),('trident',front+magic)]:
 g['categories'][cid].setdefault('requirements',{})['classes']=list(dict.fromkeys(req))
 if 'slot_requirements' in g['categories'][cid]:g['categories'][cid]['slot_requirements']['off_hand']={'classes':list(dict.fromkeys(req))}
# Dedicated credential category excludes opposing faction-restricted set rolls, avoiding impossible bindings.
g['categories']['credential']=dict(g['categories']['ring'],id='credential',name=tr('Letters and Seals','Briefe und Siegel'),description=tr('Individual maritime affiliation seal.','Individuelles Siegel maritimer Zugehörigkeit.'),icon_prompt='Centered antique brass maritime seal on medium gray',prompt='Single antique maritime seal and cord, centered on neutral gray',sets=[k for k in g['sets'] if not k.startswith('power_')])
for pid,(nm,de) in zip(POLIDS,POL):
 g['bases']['ring_left'].append(dict(id='badge_'+pid,name=tr(nm+' Seal',de+'-Siegel'),category='credential',visual='fictional maritime insignia of '+nm+' on compact brass signet and parchment seal',requirements={'group:power':[pid]}))
# Additional gear category restrictions prevent a power-bound set conflicting with the sole power-bound officer coat.
g['categories']['officer_coat']=dict(g['categories']['medium_armor'],id='officer_coat',name=tr('Officer Coat','Offiziersmantel'),description=tr('Uniform of official maritime powers.','Uniform maritimer Mächte.'),sets=[k for k in g['sets'] if not k.startswith('power_') or k=='power_royal_armada'])
next(x for x in g['bases']['body_armor'] if x['id']=='armada_uniform')['category']='officer_coat'
# Every generated base/set combination must admit a recruit. Restricted
# specialties use a category variant so political sets cannot randomly
# impose an incompatible affinity or class on an already restricted base.
for slot,bid,n,de,cat,vis,req in EXTRA:
 if not req or bid=='armada_uniform':continue
 base=next(x for x in g['bases'][slot] if x['id']==bid)
 special='special_'+bid
 g['categories'][special]=dict(g['categories'][cat],id=special,name=tr(n+' Specialty',de+'-Spezialität'),sets=[k for k in g['sets'] if not k.startswith('power_')])
 base['category']=special
for x,(name,de) in zip(g['material_definitions'],MAT):x.update(name=tr(name,de),description=tr(f'{name}, a specialized resource recovered from voyages, workshops and island expeditions.',f'{de}, eine Ressource für Fertigung aus Seefahrten, Werkstätten und Insel-Expeditionen.'),icon_prompt=f'One centered specimen of {name}, antique nautical material, neutral medium gray, no text')
g['prefix']=[tr(n,d) for n,d in [('Salvaged','Geborgen'),('Weathered','Verwittert'),('Fine','Fein'),('Masterwork','Meisterhaft'),('Renowned','Berühmt'),('Legendary','Legendär')]]
g['boss_sets']={x['id']:x['set_id'] for x in bosses};g['raid_sets']={x['id']:x['set_id'] for x in raids};g['tower_set']='endless_horizon_set';g['bounty_set']='privateer_warrant_set'
unique_requirements(g);w('gear_rules',g)
eq=remap(src('equipment'),MERGE)
for x in eq:
 bid=x['id'].removeprefix('catalog_'+x['slot']+'_')
 if bid in base_map:x['name']=base_map[bid][0]
for i,(slot,bid,n,de,cat,vis,req) in enumerate(EXTRA):
 cat=next(x['category'] for x in g['bases'][slot] if x['id']==bid)
 eq.append(dict(id='catalog_'+slot+'_'+bid,name=n,slot=slot,category=cat,bonuses={'attack':2,'accuracy':.006} if slot=='main_hand' else {'defense':2,'status_resistance':.006},cost=15+2*i,rank=min(5,2+i//3),**({'requirements':req} if req else {})))
w('equipment',eq)
# Reuse crafting and socket machinery, relabeled and with bound effects mapped to maritime resources.
craft=remap(src('crafting'),MERGE)
STA=rows('''Blacksmith's Forge|Schmiede
Sailmaker's Bench|Segelmacherwerkbank
Shipwright's Shop|Schiffsbauerwerkstatt
Apothecary Table|Apothekertisch
Charm Engraver|Amulettgravurwerkstatt
Jeweler's Bench|Juwelierwerkbank''')
for (k,x),(n,de) in zip(craft['stations'].items(),STA):
 x.update(name=tr(n,de),description=tr(f'{n}: a maritime equipment workstation at the harbor.',f'{de}: eine maritime Fertigungsstation am Hafen.'),icon_prompt=f'Centered antique maritime emblem of {n}, neutral gray',background_prompt=f'Wide empty timber harbor workshop with a {n}, amber lantern light')
CG=rows('''Smithing|Schmiedekunst
Sailmaking|Segelmacherei
Leatherworking|Lederverarbeitung
Maritime Woodwork|Maritime Holzarbeit
Apothecary|Apothekerkunst
Jewelry|Juwelierkunst
Engraving|Gravur
Charmcraft|Amulettkunst''')
for (k,x),(n,de) in zip(craft['categories'].items(),CG):x.update(name=tr(n,de),description=tr(f'{n}, a maritime workshop tradition.',f'{de}, eine maritime Werkstatttradition.'),icon_prompt=f'Centered {n} emblem, neutral gray')
materials={x['id']:x['name'] for x in g['material_definitions']}
tiers=[('Apprentice','Lehrling'),('Journeyman','Geselle'),('Adept','Adept'),('Master','Meister')]
recipe_groups=[('Blade Assembly','Klingenmontage'),('Armor Assembly','Rüstungsmontage'),('Occult Garb','Okkultes Gewand'),('Leather Vest','Lederweste'),('Range Gear','Fernausrüstung'),('Jewelry Craft','Schmuckfertigung'),('Chart Gear','Kartenausrüstung')]
for k,x in craft['recipes'].items():
 m=re.fullmatch(r'craft_(\d+)_(\d+)',k)
 if m:
  group,tier=map(int,m.groups());n=f'{tiers[tier][0]} {recipe_groups[group][0]}';de=f'{tiers[tier][1]}: {recipe_groups[group][1]}'
  if group in [5,6]:x['result']['base_ids'].extend([f'{sl}:{bid}' for sl,bid,*_ in EXTRA if sl in (['ring_left','ring_right'] if group==5 else ['amulet','off_hand'])])
 elif x['result'].get('kind')=='material':
  mid=x['result'].get('material_id') or next(iter(x['result'].get('materials',{})),None)
  if not mid:mid=k.removeprefix('craft_').removeprefix('inscribe_')
  n='Craft '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 elif k=='forge_steel_sword':n,de='Forge Brinewich Cutlass','Brinewich-Entersäbel schmieden'
 elif k=='weave_apprentice_cloak':n,de='Weave Freeport Captain Coat','Freihafen-Kapitänsmantel fertigen'
 else:mid=k.removeprefix('craft_').removeprefix('inscribe_');n='Craft '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 x.update(name=tr(n,de),description=tr(f'{n}: harbor craftsmanship using recovered resources.',f'{de}: Hafenkunst mit geborgenen Ressourcen.'),icon_prompt=f'Centered maritime workshop emblem depicting {n}, uniform medium gray')
for k,x in craft['components'].items():
 n=materials[k];x.update(name=n,description=tr(f'{n}: socket component providing bounded equipment adjustments.',f'{DE[n]}: Sockelkomponente für begrenzte Ausrüstungsverbesserungen.'),icon_prompt=f'One centered {n}, antique maritime ornamental motif, neutral gray')
for k,x in craft['socket_types'].items():
 n,de={'gem':('Gem Socket','Edelsteinsockel'),'rune':('Charm Socket','Amulettsockel'),'essence':('Essence Socket','Essenzsockel')}[k];x.update(name=tr(n,de),description=tr(f'A removable socket for compatible {n.lower()} components.',f'Entnehmbarer Sockel für passende {de.lower()}-Komponenten.'),icon_prompt=f'Centered antique emblem of {n}, neutral gray')
ENCH=rows('''Ember Engraving|Glutgravur
Tideward|Gezeitenschutz
Precision Seal|Präzisionssiegel
Scarlet Charm|Scharlachter Amulett
Harbor Protection|Hafenschutz
Anchor Fortification|Ankerverstärkung
Spectral Weave|Spektralgewebe
Storm Resistance|Sturmresistenz
Witch Conduit|Hexenkanal
Vital Sea Blessing|Vitaler Meeresegen''')
for (k,x),(n,de) in zip(craft['enchantments'].items(),ENCH):
 x.update(name=tr(n,de),description=tr(f'{n}: compatible equipment modification with bounded effects.',f'{de}: kompatible Ausrüstungsmodifikation mit begrenzten Effekten.'),icon_prompt=f'One centered engraved maritime icon of {n}, neutral gray')
# Remove collapsed resistance duplicate handling by remapping source to distinct maritime elements if appropriate.
unique_requirements(craft);w('crafting',craft)
world=remap(src('world_rules'),MERGE);world['default_scene']='brinewich_harbor'
for x,(n,de) in zip(world['boss_tiers'].values(),[('Harbor Threat','Hafenbedrohung'),('Sea Threat','Meeresbedrohung'),('Legendary Threat','Legendäre Bedrohung')]):x['label']=tr(n,de)
MODN=rows('''Reinforced Hull Guard|Verstärkter Schutz
Anchor Ward|Ankerschutz
Favoring Current|Günstige Strömung
Rising Tide|Steigende Flut
Crew's Resolve|Entschlossenheit der Crew
Broken Compass|Zerbrochener Kompass
Spare Supplies|Ersatzvorräte
Heavy Swell|Schwerer Seegang
Salt Haze|Salznebel
Exposed Deck|Offenes Deck''')
for x,(n,de) in zip(world['raid_modifiers'].values(),MODN):x['name']=tr(n,de)
world['tower']['set_name']=g['sets'][g['tower_set']]['name']
for i,band in enumerate(world['tower']['bands']):
 sid=['brinewich_harbor','freeport_market','crimson_deck','emerald_temple','iron_fort','ghost_ship','black_horizon','endless_horizon'][i]
 n=SCENES[sid];de=DE[n];band[:2]=[tr(n+' Passage',de+'-Passage'),tr(f'Cross {n} in a series of progressively harder crew encounters.',f'Durchquere {de} in zunehmend schwierigeren Crew-Begegnungen.')];band[-1]=sid
world['tower']['compositions']=[['marine','musketeer','surgeon','captain','quartermaster'],['boarding_master','gunner','saboteur','smuggler'],['sea_witch','ghostblade','swashbuckler','navigator','treasure_hunter'],['sharpshooter','buccaneer','marine','musketeer','surgeon'],['privateer','first_mate','navigator','treasure_hunter']]
world['bounty'].update(set_name=g['sets'][g['bounty_set']]['name'],adjectives=['Black','Crimson','Silver','Ashen','Coral','Emerald','Hollow','Iron'],nouns=['Corsairs','Navigators','Smugglers','Sailors','Marines','Privateers','Wardens','Seekers'],backgrounds=[a[0] for a in SC[:20]],lead_classes=['marine','privateer','captain','sharpshooter','treasure_hunter'])
for x,(n,de,desc,dd) in zip(world['bounty']['tiers'].values(),[
 ('Harbor Warrant','Hafenauftrag','Challenge a local crew contesting passage through the harbor.','Fordere eine örtliche Crew heraus, die die Hafenpassage beansprucht.'),
 ('Privateer Warrant','Kaperauftrag','Challenge a coordinated crew with experienced sailors.','Fordere eine koordinierte Crew mit erfahrenen Seeleuten heraus.'),
 ('Legendary Warrant','Legendärer Auftrag','Overcome a renowned coalition competing for rare maritime relics.','Überwinde eine berühmte Koalition im Wettstreit um maritime Relikte.')]):
 x.update(label=tr(n,de),description=tr(desc,dd))
# Twelve independently playable voyage routes (10 requested kinds plus diplomatic and shipwright tasks).
EX=rows('''treasure_cove|Coral Cove Treasure|Schatz der Korallenbucht|coral_cove|Search old coastal records for a buried chest.|Durchsuche alte Küstenaufzeichnungen nach einer vergrabenen Truhe.|treasure|900|1|1|1|captain|1|1|.98|treasure,materials,merchant
island_exploration|Emerald Isle Exploration|Erkundung der Smaragdinsel|emerald_jungle|Explore an uncharted tropical island and record its pathways.|Erkunde eine unbekannte Tropeninsel und kartiere ihre Pfade.|exploration|2700|1|5|2|captain,navigator|1|1|.95|island,ruins,storm
silver_trade|Silver Trade Journey|Silberhandelsreise|trade_quay|Exchange supplies with independent trading quays.|Tausche Vorräte mit unabhängigen Handelskais.|trade|7200|2|15|2|captain,quartermaster|2|1|.94|merchant,materials,storm
sunken_cargo|Wreck Shoals Salvage|Wrackriff-Bergung|wreck_shoals|Recover lost crates from a tide-washed wreck.|Birg verlorene Kisten von einem gezeitenumspülten Wrack.|salvage|10800|2|20|2|captain,lookout|3|1|.92|materials,storm,treasure
abandoned_ship|Hollow Deck Investigation|Erforschung des hohlen Decks|ghost_ship|Document an abandoned ship whose empty lanterns still glow.|Dokumentiere ein verlassenes Schiff, dessen leere Laternen noch leuchten.|shipwreck|14400|3|25|3|captain,navigator,lookout|4|2|.91|ruins,monster,treasure
unknown_waters|Chart the Fog Channel|Kartierung des Nebelkanals|fog_channel|Chart unknown waters using shared survey records.|Kartiere unbekannte Gewässer mithilfe gemeinsamer Vermessungsberichte.|cartography|21600|3|30|3|captain,navigator|5|2|.90|storm,island,merchant
rescue_mission|Rescue at Blackwater|Rettung in Schwarzwasser|blackwater_prison|Help stranded sailors return safely to independent harbor custody.|Hilf gestrandeten Seeleuten bei der sicheren Rückkehr in einen freien Hafen.|rescue|28800|3|38|3|captain,surgeon|6|2|.90|storm,merchant,island
legendary_relic|Lost Temple Relic|Relikt des verlorenen Tempels|emerald_temple|Survey the old temple and recover a catalogued relic.|Untersuche den alten Tempel und birg ein katalogisiertes Relikt.|relic|43200|4|45|3|captain,navigator,quartermaster|8|3|.88|ruins,treasure,materials
supernatural_creature|Leviathan Survey|Leviathan-Erkundung|leviathan_reef|Study an extraordinary marine creature while sheltering expedition crews.|Erforsche ein außergewöhnliches Meereswesen und schütze die Expedition.|creature|64800|4|50|3|captain,lookout,surgeon|10|3|.87|monster,storm,ruins
long_voyage|Black Horizon Passage|Passage des schwarzen Horizonts|black_horizon|Sail beyond the charts on a prolonged expedition supporting the cartographers.|Fahre jenseits der Karten auf einer langen Expedition zur Unterstützung der Kartografen.|long_range|86400|4|55|3|captain,navigator,quartermaster|12|4|.85|storm,island,monster,treasure
diplomatic_voyage|Freeport Charter Voyage|Freihafen-Charta-Fahrt|freeport_market|Deliver copies of the independent harbor charter and coordinate archival exchange.|Überbringe Kopien der Freihafen-Charta und koordiniere den Archivaustausch.|diplomacy|32400|3|35|2|captain,first_mate|6|2|.95|merchant,island,materials
shipwright_voyage|Shipwright Timber Voyage|Schiffsbauer-Holzfahrt|shipwright_yard|Collect suitable seasoned timber and spare navigation supplies for the yard.|Sammle geeignetes abgelagertes Holz und Navigationsvorräte für die Werft.|supplies|3600|1|8|2|captain,shipwright|1|1|.97|materials,merchant,storm''')
world['expeditions']=[]
for i,(eid,n,de,sid,desc,dd,kind,secs,rank,level,size,required,vlevel,qual,chance,events) in enumerate(EX):
 rank=int(rank);level=int(level);size=int(size)
 reward=dict(promotion=3+i*8,training=5+i*10,materials={'components':3+i*4,'alloy':max(0,i-1),'cores':max(0,i-3)//2,'ancient_timber':2+i,'leather':1+i//2},tokens={'standard':1} if i>=1 else {})
 if i>=5:reward['tokens']['elite']=1
 if i>=9:reward['tokens']['rare']=1
 if rank>=3:reward['materials'].update(mana_crystals=i//2,elemental_essence=i//2)
 # Extra low/mid-tier utility routes must not inherit the late-route reward
 # index: make their economy comparable to routes of similar time/level.
 if eid=='shipwright_voyage':reward=dict(promotion=12,training=15,materials={'components':10,'alloy':1,'ancient_timber':6,'leather':2},tokens={'standard':1})
 if eid=='diplomatic_voyage':reward=dict(promotion=48,training=60,materials={'components':30,'alloy':6,'cores':2,'ancient_timber':7,'leather':5},tokens={'standard':1,'elite':1})
 world['expeditions'].append(dict(id=eid,name=tr(n,de),description=tr(desc,dd),background=sid,kind=kind,seconds=int(secs),rank=rank,level=level,size=size,reward=reward,vehicle=dict(required_roles=required.split(','),min_vehicle_level=int(vlevel),min_quality=int(qual),success_chance=float(chance),xp=85 if eid=='shipwright_voyage' else 180 if eid=='diplomatic_voyage' else 40+i*25,member_xp=55 if eid=='shipwright_voyage' else 130 if eid=='diplomatic_voyage' else 25+i*18,events=events.split(','))))
world['relationships']['training_routes']=['unknown_waters','shipwright_voyage']
world['relationships']['labels']={'Acquaintances':tr('Shipmates','Schiffskameraden'),'Friends':tr('Trusted Crewmates','Vertraute Crewmitglieder'),'Rivals':tr('Friendly Rivals','Freundliche Rivalen'),'Teammates':tr('Articles Companions','Vertragspartner')}
ctx=rows('''Shared Voyage|Gemeinsame Reise
Shared Harbor Charter|Gemeinsame Hafen-Charta
Friends|Freunde
Rivals|Rivalen
Mentor and Trainee|Mentor und Lehrling
Shared Navigation|Gemeinsame Navigation
Shared Island|Gemeinsame Insel
Fellow Explorers|Forschungsgefährten''')
for x,(n,de) in zip(world['relationships']['contexts'],ctx):x['name']=tr(n,de)
world['challenges'].update(limited_name=tr('Restricted Crew Trial','Beschränkte Crew-Prüfung'),limited_description=tr('Win an exhibition with no recruit above four stars.','Gewinne einen Kampf ohne Rekruten über vier Sternen.'),allegiance_name=tr('Mariners’ Covenant','Bund der Seeleute'),allegiance_description=tr('Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der ausgewählten Spezies ein.'))
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['limited'],[
 ('Greenhorn Trial','Anfängerprüfung','Win without recruits above four stars.','Gewinne ohne Rekruten über vier Sternen.'),
 ('Emergency Drill','Notfallübung','Complete a combat simulation without Surgeons.','Bestehe eine Simulation ohne Schiffsärzte.'),
 ('Light Boarding','Leichtes Entern','Win without using heavy armor.','Gewinne ohne schwere Panzerung.'),
 ('Navigator’s Challenge','Navigatorenprüfung','Include one Navigator.','Setze einen Navigator ein.')]):
 x.update(name=tr(n,de),description=tr(desc,dd))
world['challenges']['weekly']['rotations']['limited'][1]['restriction']['excluded_classes']=['surgeon']
world['challenges']['weekly']['rotations']['limited'][3]['restriction']['required_classes']=['navigator']
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['allegiance'],[
 ('Shared Heritage','Gemeinsames Erbe','Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der gewählten Spezies ein.'),
 ('Species Specialist','Speziesspezialist','All recruits belong to the featured species.','Alle Rekruten gehören der gewählten Spezies an.'),
 ('Many Shores','Viele Küsten','Include at least three different species.','Setze mindestens drei verschiedene Spezies ein.')]):x.update(name=tr(n,de),description=tr(desc,dd))
world['scene_conditions']={
 'storm_sea':dict(name=tr('Sea Storm','Seesturm'),description=tr('Both teams begin drenched.','Beide Teams beginnen durchnässt.'),status='drenched',duration=1),
 'ghost_ship':dict(name=tr('Ghostly Fog','Geisternebel'),description=tr('Both teams begin haunted.','Beide Teams beginnen heimgesucht.'),status='haunted',duration=1),
 'kraken_trench':dict(name=tr('Deep Current','Tiefenströmung'),description=tr('Both teams begin slowed.','Beide Teams beginnen verlangsamt.'),status='slowed',duration=1),
 'coral_cove':dict(name=tr('Sheltered Cove','Geschützte Bucht'),description=tr('Both teams gain brief regeneration.','Beide Teams regenerieren kurzzeitig.'),status='regenerating',duration=2)}
world['quests']['rotation_salt']='tides-of-fortune-free-sea'
METRIC={'wins':('Rewarded victories','Belohnte Siege'),'arena':('Pirate Arena victories','Piratenarena-Siege'),'campaign':('Voyage victories','Siege auf Seefahrten'),'kills':('Enemies defeated in rewarded victories','Besiegte Gegner bei belohnten Siegen'),'damage':('Team damage in rewarded victories','Teamschaden bei belohnten Siegen'),'uses':('Ability activations in rewarded victories','Fähigkeitseinsätze bei belohnten Siegen'),'loot':('Combat loot items recovered','Geborgene Beutegegenstände'),'survival':('Survival victories','Überlebenssiege'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Lost Shore victories','Siege an verlorenen Küsten'),'raid':('Legendary Encounter victories','Siege in legendären Begegnungen'),'tower':('Endless Horizon first clears','Erstabschlüsse am endlosen Horizont')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,de=METRIC[q['metric']];q.update(name=tr('Letter of Marque: '+n,'Kaperbrief: '+de),label=tr(n,de))
ACH=rows('''First Crew Member|Erstes Crewmitglied
Growing Crew|Wachsende Crew
Full Manifest|Volles Mannschaftsregister
Crew of Legends|Crew der Legenden
Legendary Sailor|Legendärer Seefahrer
Mythic Mariner|Mythischer Seefahrer
Mixed Disciplines|Gemischte Fachrichtungen
Every Discipline|Alle Fachrichtungen
Sign the Articles|Den Vertrag unterzeichnen
Faces of the Sea|Gesichter des Meeres
First Voyage|Erste Seefahrt
Sea Veteran|Seeveteran
Acclaimed Captain|Angesehener Kapitän
Legends of the Sea|Legenden des Meeres
Arena Champion|Arenachampion
Unbroken Watch|Ungebrochene Wache
Crimson Tide|Purpurflut
Ship's Surgeon|Schiffsarzt
First Harbor Solved|Erster Hafen gelöst
Through Crimson Waters|Durch Purpurgewässer
Beyond the Charts|Jenseits der Karten
Fortune of Kings|Glück der Könige
First Lost Shore|Erste verlorene Küste
Master of Lost Shores|Meister der verlorenen Küsten
First Legendary Encounter|Erste legendäre Begegnung
Legendary Crew|Legendäre Crew
Beyond the Harbor|Jenseits des Hafens
Endless Voyager|Endloser Seefahrer
Final Horizon|Letzter Horizont
First Treasure Voyage|Erste Schatzfahrt
Seasoned Explorer|Erfahrener Entdecker
The Sea's Paths|Pfade des Meeres
First Crew Training|Erstes Crewtraining
Training Expert|Trainingsexperte
Rising Sailor|Aufstrebender Seefahrer
Awakened Potential|Erwachtes Potenzial
Sea Veteran's Honor|Ehre des Seeveteranen
Master of the Crew|Meister der Crew
Hidden Potential|Verborgenes Potenzial
Master of Disciplines|Meister der Disziplinen
Salvage Collector|Bergungssammler
Cargo Curator|Frachtkurator
Shipwright Honor|Schiffsbauer-Ehre
Complete Regalia|Vollständige Regalien''')
for q,(n,de) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,de)
 if q['id']=='campaign_19':q['target']=30
 if q['id']=='campaign_23':q['target']=40
 if q['id']=='boss_12':q['target']=15
 if q['id']=='raid_4':q['target']=8
 if q['id']=='classes_12':q['target']=18
# Optional vehicles: the eight ship types, nine slots and crew roles are data, not a naval battle simulator.
SHIP=rows('''sloop|Sloop|Schaluppe|A small fast vessel for coastal work, with one tall mast and a compact timber hull.|Ein kleines flinkes Schiff für Küstenfahrten mit einem hohen Mast und kompaktem Holzrumpf.|One small period wooden sailing vessel with single tall mast, tan triangular sails and compact dark timber hull; open turquoise water, wide three-quarter view|1|1|0|0|25|74|80|20|3|15
schooner|Schooner|Schoner|A flexible sailing vessel with agile handling and modest cargo capacity.|Ein vielseitiges Schiff mit wendigem Segelverhalten und mittlerem Frachtraum.|One period wooden schooner, two slanted gaff-rigged masts, ivory sails, narrow graceful hull on open sea, wide three-quarter view|2|3|20|12|35|81|86|30|4|25
brigantine|Brigantine|Brigantine|A balanced two-masted vessel built for longer independent voyages.|Ein ausgewogenes zweimastiges Schiff für längere unabhängige Fahrten.|One period maritime brigantine with two tall masts, light tan canvas, dark wooden hull and brass rails, wide three-quarter sea view|2|5|38|20|46|70|73|42|5|38
brig|Brig|Brigg|A robust ship with a reinforced hull and versatile arms rating.|Ein robustes Schiff mit verstärktem Rumpf und vielseitigem Bewaffnungswert.|One broad period brig, two square-rigged masts with ivory canvas, weathered timber and decorative brass accents, complete broadside sea view|3|7|60|26|60|64|62|50|6|54
frigate|Frigate|Fregatte|A fast larger naval vessel combining speed and disciplined crew space.|Ein schnelles größeres Segelschiff mit hohem Tempo und disziplinierter Mannschaftskapazität.|One elegant three-masted age-of-sail frigate with tall tan canvas, blue and brass hull trim, complete ship on silver-blue sea|4|10|92|35|72|78|65|59|7|68
galleon|Galleon|Galeone|A spacious ship with exceptional cargo capacity and a broad heavy hull.|Ein geräumiges Schiff mit außergewöhnlicher Frachtkapazität und breitem schwerem Rumpf.|One large ornate period galleon with high carved stern, three masts, richly weathered timber and patterned canvas, complete ship at tropical dusk|4|13|128|48|80|49|45|90|8|70
ship_of_the_line|Ship of the Line|Linienschiff|A great naval vessel combining durability and a high fictional arms rating.|Ein großes Segelschiff mit hoher Stabilität und hohem fiktivem Bewaffnungswert.|One majestic large three-masted period naval ship, high polished dark timber sides with rows of closed ornamental gunport shutters, huge ivory sails, distant full-ship silhouette|5|17|195|70|94|52|43|79|9|92
ghost_ship|Ghost Ship|Geisterschiff|A rare supernatural vessel whose spectral hull blends with sea mist.|Ein seltenes übernatürliches Schiff, dessen spektraler Rumpf mit Meeresnebel verschmilzt.|One complete ghostly sailing ship, translucent spectral wood hull and ragged luminous cyan sails, drifting above moonlit sea, eerie mist and distant stars, nonhuman apparition, full vessel|6|23|290|98|76|82|77|68|9|84''')
ships=[]
for sid,n,de,desc,dd,visual,quality,lvl,cost,mats,hull,speed,maneuver,cargo,crew,arm in SHIP:
 tr(n,de);tr(desc,dd)
 ships.append(dict(id=sid,name=n,description=desc,portrait_prompt=visual,quality=int(quality),min_level=int(lvl),cost={'promotion':int(cost),'materials':{'components':int(mats),'alloy':int(mats)//3,'ancient_timber':int(mats)//2}},stats=dict(durability=int(hull),speed=int(speed),maneuver=int(maneuver),cargo=int(cargo),crew=int(crew),armament=int(arm))))
SLOTS=rows('''hull|Hull|Rumpf
sails|Sails|Segel
rudder|Rudder|Ruder
armament|Armament|Bewaffnung
navigation|Navigation|Navigation
cargo|Cargo Hold|Frachtraum
figurehead|Figurehead|Gallionsfigur
protection|Protection|Schutzmaßnahmen
relic|Relic|Relikt''')
parts=[]
PART=rows('''oak_hull|Oak Hull Reinforcement|Eichenrumpfverstärkung|hull|1|durability:8|Durable weathered oak finish.|Robuste Eichenholzoberfläche.
iron_hull|Iron Harbor Reinforcement|Eisenhafen-Verstärkung|hull|9|durability:18|Master-crafted heavy maritime reinforcement.|Meisterhaft gefertigte maritime Verstärkung.
linen_sails|Fine Linen Sails|Feine Leinensegel|sails|1|speed:7,maneuver:3|Balanced lightweight sailcloth for coastal work.|Ausgewogenes leichtes Segeltuch für die Küstenfahrt.
storm_sails|Storm Navigator Sails|Sturm-Navigatorensegel|sails|8|speed:14,maneuver:10|Woven in the style of experienced storm voyagers.|Gewebt im Stil erfahrener Sturmsegler.
brass_rudder|Brass Rudder Fittings|Messingruderbeschläge|rudder|2|maneuver:9|A carefully finished maritime rudder fitting.|Sorgfältig gefertigter maritimer Ruderbeschlag.
emerald_rudder|Emerald Tide Rudder|Smaragd-Gezeitenruder|rudder|10|maneuver:17,speed:5|Rare streamlined steering artifact from the Emerald Navigators.|Seltene Steuerkunst der Smaragd-Navigatoren.
harbor_armament|Harbor Defense Rating|Hafenverteidigung|armament|2|armament:8|An abstract improvement to the ship's expedition armament statistic.|Abstrakte Verbesserung des Expeditionswerts Bewaffnung.
royal_armament|Royal Fleet Rating|Königliche Flottenwertung|armament|11|armament:16,durability:4|A fictional higher expedition defense rating for seasoned crews.|Fiktiv höhere Expeditionsverteidigung für erfahrene Crews.
brass_compass|Brass Compass|Messingkompass|navigation|1|maneuver:5,speed:5|Antique compass and practical navigation tools.|Alter Kompass und praktische Navigationswerkzeuge.
emerald_charts|Emerald Survey Charts|Smaragd-Vermessungskarten|navigation|7|maneuver:13,speed:8|Detailed chart copies from independent navigators.|Detaillierte Kartenauszüge unabhängiger Navigatoren.
oak_crates|Oak Cargo Crates|Eichenfrachtkisten|cargo|1|cargo:9|Neat oak crates for storing recovered resources.|Ordentliche Eichenkisten für geborgene Ressourcen.
silver_hold|Silver Trade Hold|Silberhandel-Frachtraum|cargo|9|cargo:20|Spacious organization favored by island trading crews.|Geräumige Lagerorganisation der Inselhändler.
gull_figurehead|Carved Gull Figurehead|Geschnitzte Möwen-Gallionsfigur|figurehead|2|speed:5,durability:4|A carefully carved wooden seabird on the bow.|Sorgfältig geschnitzter hölzerner Seevogel am Bug.
leviathan_figurehead|Leviathan Figurehead|Leviathan-Gallionsfigur|figurehead|12|durability:11,armament:7|Legendary carved sea serpent emblem.|Legendäres geschnitztes Seeschlangenmotiv.
rope_guard|Rope Guard|Seilschutz|protection|2|durability:8|Practical protective fittings used by seasoned sailors.|Praktische Schutzbeschläge erfahrener Seeleute.
storm_ward|Storm Ward|Sturmschutz|protection|11|durability:19,maneuver:4|Fictional maritime protection charm woven into the crew's traditions.|Fiktives maritimes Schutzamulett aus den Traditionen der Crew.
shell_relic|Pearl Shell Relic|Perlenmuschel-Relikt|relic|4|cargo:6,maneuver:6|A luminous shell treasured by explorers.|Eine von Entdeckern geschätzte leuchtende Muschel.
drowned_relic|Drowned Captain's Token|Token des ertrunkenen Kapitäns|relic|18|armament:12,durability:13|A spectral token recovered from the forgotten armada.|Ein spektrales Token aus der vergessenen Armada.''')
for i,(pid,n,de,slot,lvl,bns,desc,dd) in enumerate(PART):
 level=int(lvl);tr(n,de);tr(desc,dd);parts.append(dict(id=pid,name=n,slot=slot,description=desc,min_level=level,cost={'promotion':5+level*3,'materials':{'components':3+level,'alloy':level//2,'ancient_timber':2+level//2}},bonuses={k:int(v) for k,v in (p.split(':') for p in bns.split(','))}))
ROLES=rows('''captain|Captain|Kapitän|charisma,willpower|captain,privateer|success|.12
first_mate|First Mate|Erster Maat|strength,perception|first_mate,boarding_master|reward|.10
navigator|Navigator|Navigator|intelligence,perception|navigator,treasure_hunter|duration|.13
quartermaster|Quartermaster|Quartiermeister|intelligence,charisma|quartermaster,smuggler|materials|.12
surgeon|Surgeon|Schiffsarzt|intelligence,willpower|surgeon|success|.10
gunner|Gunner|Kanonier|dexterity,perception|gunner,musketeer,sharpshooter|event|.08
shipwright|Shipwright|Schiffsbauer|strength,intelligence|quartermaster,marine|materials|.09
lookout|Lookout|Ausguck|perception,agility|navigator,sharpshooter|event|.10
boarding_crew|Boarding Crew|Entermannschaft|strength,vitality|boarding_master,swashbuckler,buccaneer|reward|.09''')
EVENTS=rows('''storm|Sudden Squall|Plötzliche Böe|The ship meets difficult seas and spends extra stores.|Das Schiff trifft auf schwierige See und verbraucht zusätzliche Vorräte.|hazard|-.10|-.12|-.07|5
materials|Salvaged Supplies|Geborgene Vorräte|The crew recovers useful materials in a sheltered cove.|Die Crew birgt nützliche Materialien in einer geschützten Bucht.|bonus|.04|.18|.03|8
merchant|Friendly Merchant|Freundlicher Händler|A merchant captain shares supplies and local knowledge.|Ein Handelskapitän teilt Vorräte und Ortskenntnisse.|bonus|.12|.07|.05|6
island|Uncharted Island|Unkartierte Insel|The crew records an island that was missing from the charts.|Die Crew verzeichnet eine auf den Karten fehlende Insel.|neutral|.05|.06|.02|5
ruins|Mysterious Ruins|Mysteriöse Ruinen|Old inscriptions lead to a small cache of forgotten supplies.|Alte Inschriften führen zu einem kleinen vergessenen Vorrat.|bonus|.18|.10|.03|4
monster|Sea Creature Encounter|Begegnung mit einem Meereswesen|A strange creature disrupts the voyage without a separate battle.|Ein seltsames Wesen stört die Fahrt ohne eigenen Kampf.|hazard|-.06|-.08|-.09|3
treasure|Additional Treasure|Zusätzlicher Schatz|The crew returns with a small additional discovery.|Die Crew kehrt mit einer weiteren kleinen Entdeckung zurück.|bonus|.24|.12|.02|4
quiet|Calm Waters|Ruhige Gewässer|A calm passage provides a safe rest for the crew.|Eine ruhige Passage ermöglicht der Crew sichere Erholung.|neutral|0|0|.04|6''')
world['expedition_vehicles']=dict(enabled=True,name=tr('Ships','Schiffe'),singular=tr('Ship','Schiff'),starter_type='sloop',max_level=30,max_owned=8,stats_labels={k:tr(n,d) for k,n,d in [('durability','Hull Integrity','Rumpfstabilität'),('speed','Speed','Geschwindigkeit'),('maneuver','Maneuverability','Manövrierfähigkeit'),('cargo','Cargo Capacity','Ladekapazität'),('crew','Crew Capacity','Mannschaftskapazität'),('armament','Armament','Bewaffnung')]},types=ships,slots=[{'id':i,'name':tr(n,d)} for i,n,d in SLOTS],equipment=parts,roles=[dict(id=i,name=tr(n,d),attributes=a.split(','),classes=c.split(','),benefit=b,weight=float(wt)) for i,n,d,a,c,b,wt in ROLES],events=[dict(id=i,name=tr(n,d),description=tr(desc,dd),kind=kind,reward_bonus=float(r),material_bonus=float(m),success_bonus=float(s),weight=float(wt)) for i,n,d,desc,dd,kind,r,m,s,wt in EVENTS])
w('world_rules',world)
prog=src('progression')
tok=rows('''Standard Letter of Passage|Standard-Passagebrief
Elite Letter of Passage|Elite-Passagebrief
Rare Letter of Passage|Seltener Passagebrief
Epic Letter of Passage|Epischer Passagebrief
Legendary Letter of Passage|Legendärer Passagebrief
Mythic Letter of Passage|Mythischer Passagebrief''')
for x,(n,de) in zip(prog['token_definitions'],tok):x['name']=tr(n,de)
prog['tier_names']=[tr(a,b) for a,b in [('Greenhorn','Anfänger'),('Deckhand','Decksmann'),('Mariner','Seefahrer'),('Veteran','Veteran'),('Captain','Kapitän'),('Sea Legend','Meereslegende')]]
w('progression',prog)
fame=src('fame');fame['label']=tr('Renown','Ruhm')
for x,(n,de,desc,dd) in zip(fame['tiers'],[
 ('Unknown Sailor','Unbekannter Seefahrer','An independent crew just departing the harbor.','Eine unabhängige Crew verlässt den Hafen.'),
 ('Recognized','Anerkannt','Ports begin to remember the crew.','Häfen erinnern sich an die Crew.'),
 ('Sea Veteran','Seeveteran','Maritime powers acknowledge the crew’s work.','Maritime Mächte würdigen die Arbeit der Crew.'),
 ('Renowned Captain','Berühmter Kapitän','Independent harbors respect the crew.','Unabhängige Häfen respektieren die Crew.'),
 ('Legend of the Sea','Legende des Meeres','The crew’s name is known across the charted sea.','Der Name der Crew ist im kartierten Meer bekannt.')]):x.update(name=tr(n,de),description=tr(desc,dd))
w('fame',fame)
market=src('market');market['supplies'].update(name=tr('Harbor Supply Crate','Hafen-Vorratskiste'),description=tr('Salvaged fittings, brass, leather and medicinal herbs.','Geborgene Beschläge, Messing, Leder und Heilkräuter.'));w('market',market)
catalog=dict(scenes=SC_PROMPTS,token_art={x['id']:[x['name'],f'Single centered antique parchment letter of passage, wax seal with {i+1} recessed star motifs, brass maritime compass ornament, neutral medium gray'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Automated Voyage Marks','A brass voyage credential with looping nautical compass paths'],'training':['Doubloons','One antique gold doubloon with geometric compass engraving'],'promotion':['Captain’s Commendations','Single antique gold ceremonial medal with anchor and laurel motif'],'xp':['Experience','An ascending turquoise carved star on a brass coin'],'faction_credits':['Power Favor','One wax-sealed diplomatic parchment token with nautical crest']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Letters of Marque','sealed parchment assignments and warm cabin lantern'],'weekly':['Weekly Letters of Marque','large nautical chart across a dark wood table'],'achievements':['Legends of the Sea','captain cabin honors wall with antique brass plaques'],'login':['Daily Supplies','neatly aligned sealed crates and canvas sacks upon a timber harbor bench']},reward_scene='captain_quarters',login_description='Daily captain reward $index: one sealed maritime supply crate resting on a timber reception table.',talent_scene='training_deck',shop_scenes={'market':'smugglers_cavern','faction':'freeport_market'},shop_art={'market':["Smuggler's Cove",SC_PROMPTS['smugglers_cavern']],'faction':['Maritime Powers Exchange',SC_PROMPTS['freeport_market']]},generic_default='brinewich_harbor')
mode_layout={'guild-hall':("Captain's Quarters",'captain_quarters'),'ludus':('Sign the Articles','captain_quarters'),'training':('Crew Training','training_deck'),'arena':("Pirate's Arena",'training_deck'),'survival':('Storm Sea Survival','storm_sea'),'trial':('Lost Shores','forgotten_lighthouse'),'championship':('Legendary Encounters','ghost_ship'),'tower':('The Endless Horizon','endless_horizon')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in mode_layout.items()}
catalog['challenge_art']={'daily-boss':['Daily Threat','crimson_deck',SC_PROMPTS['crimson_deck']],'weekly-limited':['Weekly Crew Trial','training_deck',SC_PROMPTS['training_deck']],'weekly-allegiance':['Weekly Cooperation','freeport_market',SC_PROMPTS['freeport_market']]}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='captain_quarters',sceneImages={sid:'/api/modules/tides-of-fortune/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/tides-of-fortune/assets/preview.svg'))
# Distinct vector maritime locations are original local offline fallbacks, not generated raster images.
A=MOD/'assets';A.mkdir(parents=True,exist_ok=True)
def svg(sid,title,idx):
 r=random.Random(7419+idx*177);accent=COL[idx%len(COL)]
 water=''.join(f'<path d="M{x} {y} q36 -9 76 0" stroke="{accent}" stroke-opacity=".23" fill="none" stroke-width="2"/>' for x,y in [(r.randint(0,1160),r.randint(420,650)) for _ in range(52)])
 ship='''<g fill="#4a3329" stroke="#b49b68" stroke-opacity=".52"><path d="M-112 0l38 41h141l41-41Z"/><path d="M-44 0V-153 M27 0V-187" stroke="#705a43" stroke-width="4"/><path d="M-45-148l-52 126h52Z M27-181l-61 155h61Z M31-177l78 154H31Z" fill="#d2c19a"/><path d="M-46-151l37 8-37 12Z" fill="#853f43"/></g>'''
 if sid in ('coral_beach','coral_cove','emerald_jungle','emerald_temple','whisper_island','leviathan_reef'):
  detail=f'<path d="M0 675V490 Q280 352 510 460 T1200 480V675Z" fill="#79724c"/><path d="M0 675V545 Q260 450 520 545T1200 535V675Z" fill="#b9a67c"/>'
  for x in range(120,1150,210):
   h=r.randint(115,210);detail+=f'<path d="M{x} 510 Q{x-30} {460-h/2} {x+5} {510-h}" stroke="#493b27" fill="none" stroke-width="11"/><path d="M{x+5} {510-h}q-90 -82 -107 14q40-20 102 6q95 -92 113 11q-49 -38 -111 3q72 1 80 61q-43-42 -84-59q-24 47 -92 52q37-42 94-59" fill="#315c46"/>'
  if sid in ('emerald_temple','whisper_island'):detail+='<g fill="#605e4e" stroke="#b2a57a"><path d="M450 492h300v-94H450Z M476 398h248V342H476Z M525 342h150V278H525Z"/><path d="M565 492v-180h65v180" fill="#272f28"/></g>'
 elif sid in ('ghost_ship','drowned_crypt','sunken_cathedral','kraken_trench','black_horizon','fog_channel'):
  detail=f'<ellipse cx="600" cy="440" rx="480" ry="155" fill="#50777b" opacity=".16"/><g transform="translate(610 443) scale(2.6)" opacity=".55">{ship}</g><path d="M0 555 Q200 470 420 535T850 535T1200 540V675H0Z" fill="#3c5962" opacity=".28"/>'
 elif sid in ('storm_sea','endless_horizon','crimson_deck','wreck_shoals'):
  detail=f'<g transform="translate(770 415) scale(2.2)">{ship}</g><path d="M0 610 Q100 530 240 602 T480 590T740 600T1000 570T1200 610V675H0Z" fill="#1e465b"/><path d="M0 636 Q150 570 300 635T600 620T900 615T1200 630" stroke="#a9afa0" opacity=".37" stroke-width="5" fill="none"/>'
 elif sid in ('captain_quarters','lantern_tavern','ashport_palace','cargo_hold','fortune_vault','smugglers_cavern','blackwater_prison'):
  detail='<path d="M0 0H1200V505H0Z" fill="#302b28"/><path d="M0 675L275 478H925L1200 675Z" fill="#513b2b"/>'
  for x in [110,330,870,1090]:detail+=f'<rect x="{x-38}" y="0" width="70" height="505" fill="#604832"/><circle cx="{x}" cy="205" r="22" fill="#ffc16c" opacity=".56"/>'
  detail+='<rect x="420" y="115" width="360" height="240" rx="28" fill="#172f40" stroke="#b59862" stroke-width="12"/><path d="M600 115v240M420 235h360" stroke="#b59862" stroke-width="8"/><path d="M220 570H980V630H220Z" fill="#63432b" stroke="#a2824f" stroke-width="3"/>'
  if sid=='fortune_vault':detail+='<g fill="#b8994d" stroke="#e0c378" stroke-width="2"><rect x="460" y="500" width="280" height="95" rx="14"/><path d="M465 520Q600 418 735 520"/></g>'
 else:
  detail='<path d="M0 480L1200 475V675H0Z" fill="#634c34"/>'
  for x in range(-20,1220,145):
   h=r.randint(150,240);detail+=f'<path d="M{x} 490V{h}l65 -50 65 50v{490-h}Z" fill="#635748" stroke="#a08b69"/><rect x="{x+35}" y="{h+55}" width="28" height="48" fill="#152d3a" stroke="#c5a971" stroke-width="3"/>'
  detail+=f'<g transform="translate(790 470) scale(1.3)">{ship}</g>'
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#213142"/><stop offset="1" stop-color="#c5a46f"/></linearGradient><linearGradient id="sea" x2="0" y2="1"><stop stop-color="#31566a"/><stop offset="1" stop-color="#163044"/></linearGradient></defs><rect width="1200" height="675" fill="url(#sky)"/><circle cx="925" cy="152" r="88" fill="#e1c595" opacity=".7"/><path d="M0 385Q220 308 440 382T880 368T1200 390V675H0Z" fill="#253b46"/><rect y="411" width="1200" height="264" fill="url(#sea)"/>{water}{detail}<path d="M30 102V30h72M1098 30h72v72M30 573v72h72M1098 645h72v-72" stroke="#c2a570" stroke-width="2" fill="none" opacity=".7"/><path d="M50 616h1100" stroke="#c2a570" opacity=".3"/></svg>\n'
for i,(sid,n,d,p) in enumerate(SC):(A/(sid+'.svg')).write_text(svg(sid,n,i))
preview=svg('endless_horizon','Tides of Fortune',54).replace('</svg>','<rect x="0" y="440" width="1200" height="235" fill="#081925" opacity=".8"/><text x="600" y="522" text-anchor="middle" fill="#f3d9a8" font-family="Georgia,serif" font-size="63" letter-spacing="5" font-weight="700">TIDES OF FORTUNE</text><text x="600" y="563" text-anchor="middle" fill="#91d8c8" font-family="sans-serif" font-size="20" letter-spacing="5">THE FREE SEA</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="24" fill="#142d3c"/><g fill="none" stroke="#c7a86c" stroke-width="5"><circle cx="128" cy="128" r="91"/><circle cx="128" cy="128" r="77"/><path d="M128 30L148 106L226 128L148 150L128 226L108 150L30 128L108 106Z"/><path d="M128 68v112M104 120h48M77 164q51 52 102 0M77 164v-28M179 164v-28"/></g><circle cx="128" cy="128" r="9" fill="#92d1c2"/></svg>')
for n,d in rows('''All opponents start with 12% additional defense.|Alle Gegner beginnen mit 12 % zusätzlicher Verteidigung.
All opponents start with a barrier worth 10% of maximum health.|Alle Gegner beginnen mit einer Barriere von 10 % der maximalen Lebenspunkte.
Opponent initiative is increased by 15%.|Die Initiative der Gegner ist um 15 % erhöht.
Opponent attack is increased by 10%.|Der Angriff der Gegner ist um 10 % erhöht.
Challengers begin inspired for two turns.|Herausforderer sind zu Beginn für zwei Runden inspiriert.
Challengers lose 1 opening action point.|Herausforderer verlieren zu Beginn 1 Aktionspunkt.
Challengers gain a barrier worth 10% of maximum health.|Herausforderer erhalten eine Barriere von 10 % der maximalen Lebenspunkte.
Challenger initiative is reduced by 10%.|Die Initiative der Herausforderer ist um 10 % reduziert.
Challengers begin poisoned for two turns.|Herausforderer sind zu Beginn zwei Runden lang vergiftet.
Opponents begin exposed for two turns.|Gegner sind zu Beginn zwei Runden lang bloßgestellt.
Recruits currently owned|Aktuell vorhandene Rekruten
Highest current recruit rank|Höchster aktueller Rekrutenrang
Distinct recruit classes currently owned|Unterschiedliche vorhandene Rekrutenklassen
Successful recruit generations|Erfolgreiche Rekrutengenerierungen
Arena victories|Arenasiege
Team healing in rewarded victories|Teamheilung bei belohnten Siegen
Unique campaign missions cleared|Erstmals abgeschlossene Kampagnenmissionen
Boss tiers cleared|Abgeschlossene Boss-Schwierigkeitsstufen
Unique raids cleared|Einmalig abgeschlossene Raids
Highest Tower floor cleared|Höchste abgeschlossene Ebene des endlosen Horizonts
Expeditions completed and claimed|Abgeschlossene und abgeholte Expeditionen
Training attribute allocations|Trainings-Attributzuweisungen
Ranks gained through promotion|Durch Beförderung erreichte Ränge
Highest current recruit level|Höchste aktuelle Rekrutenstufe
Talent points spent on one recruit|Für einen Rekruten ausgegebene Talentpunkte
Highest owned gear enhancement|Höchste vorhandene Ausrüstungsaufwertung
Matching set pieces equipped on one recruit|An einem Rekruten ausgerüstete passende Set-Teile
Automated Voyage Marks|Automatische Fahrtmarken
Doubloons|Dublonen
Captain’s Commendations|Kapitänsauszeichnungen
Power Favor|Machtgunst
Daily Letters of Marque|Tägliche Kaperbriefe
Weekly Letters of Marque|Wöchentliche Kaperbriefe
Daily Supplies|Tägliche Vorräte
Maritime Powers Exchange|Austausch Maritimer Mächte
Storm Sea Survival|Überleben im Sturmmeer
Daily Threat|Tägliche Bedrohung
Weekly Crew Trial|Wöchentliche Crew-Prüfung
Weekly Cooperation|Wöchentliche Zusammenarbeit
treasure|Schatzsuche
exploration|Erkundung
trade|Handel
salvage|Bergung
shipwreck|Wrackforschung
cartography|Kartografie
rescue|Rettungsmission
relic|Reliktsuche
creature|Kreaturenerkundung
long_range|Langstrecke
diplomacy|Diplomatie
supplies|Vorratsfahrt'''):tr(n,d)
write(DATA/'de.json',DE)
print('Tides content:',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m['encounter']) for x in campaign for m in x['missions']),'enemy encounters',len(bosses),'bosses',len(raids),'raids',len(g['sets']),'sets',sum(len(x) for x in g['bases'].values()),'gear bases',len(eq),'catalog gear',len(craft['recipes']),'recipes',len(SC),'scenes',len(ships),'ships',len(parts),'ship parts',len(EX),'voyages')
