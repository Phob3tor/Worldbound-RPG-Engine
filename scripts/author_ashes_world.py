"""Generate Ashes of Humanity's original grounded post-collapse world and economy."""
from pathlib import Path
import copy,json,re,random,sys,math
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'modules/legends-of-olympus';MOD=ROOT/'modules/ashes-of-humanity';DATA=ROOT/'scripts/ashes_world_data'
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
SC=rows('''sanctuary|The Sanctuary|Die Zuflucht|Small fortified survivor community in reclaimed concrete buildings, handmade greenhouse frames, orderly scrap storage and warm lanterns beneath a clear evening sky
settlement_gate|Sanctuary Gate|Zufluchtstor|Weathered settlement entrance built from repaired steel panels and reclaimed concrete, handmade pennants and pale morning sunlight, empty entrance
dust_road|Dust Road|Staubstraße|Wide ruined highway through dry grass plains and distant ochre ridges, windblown dust, abandoned intact vehicle silhouettes and low gray sky
collapsed_highway|Collapsed Highway|Eingestürzte Autobahn|Broken concrete overpass amid scrubland, bent guard rails, weathered vehicle shells, pale wind-driven dust and rugged foothills
abandoned_metro|Abandoned Metro|Verlassene U-Bahn|Dim deserted underground railway platform, peeling tile, water-stained pillars and a distant daylight shaft, no bodies or people
overgrown_city|Overgrown Meridian|Überwuchertes Meridian|Old high-rise neighborhood reclaimed by greenery, vines over concrete facades, mossy empty streets and soft green daylight
overgrown_hospital|Overgrown Hospital|Überwuchertes Krankenhaus|Abandoned clinical atrium with reclaimed moss, broad pale windows, collapsed shelves and dense quiet fungal growth on walls
toxic_forest|Contaminated Forest|Kontaminierter Wald|Dense wet forest with unusual muted lime foliage, pale spore-like mist and weathered research shutters, dark green light and varied silhouettes
irradiated_quarry|Irradiated Quarry|Verstrahlter Steinbruch|Deserted industrial excavation with rusted machinery, unusual mineral stains, broken fences and layered slate terrain, muted gray-green sky
snowy_ridge|Snowbound Ridge|Verschneiter Bergrücken|Alpine survivor outpost beneath broad snow-covered mountains, warm light in reinforced cabins, frosty pine trees and gray-blue sky
flooded_city|Flooded City|Überflutete Stadt|Partly submerged old urban district with rusted signs without legible text, reflections of empty concrete towers, boats moored near quiet walkways
ruined_port|Abandoned Harbor|Verlassener Hafen|Weathered coastal port with half-sunken container structures, empty cranes, rust-stained piers and gray sea under dramatic cloudy light
launch_complex|Lost Launch Complex|Verlassener Startkomplex|Abandoned fictional aerospace research complex with weathered cylindrical hangars, overturned transport equipment shells and distant structural towers
helix_lab|Helix Research Lab|Helix-Forschungslabor|Abandoned fictional biotechnology research complex with broken observation glass, sealed specimen displays and dim pale teal emergency lights, no people
military_ruins|Forgotten Checkpoint|Vergessener Kontrollposten|Abandoned fictional military-era concrete checkpoint, rusted doors, faded hazard markings without text, cracked empty courtyard and windblown leaves
ghost_town|Ghost Town|Geisterstadt|Wind-worn small-town main street, empty storefronts, faded industrial windows, dust and dry vegetation around weathered brick
abandoned_station|Abandoned Station|Verlassener Bahnhof|Weathered empty railway hall with broken clocks, tall windows, overgrown tracks visible through arches and cold morning light
scrapyard|Scrapyard|Schrottplatz|Industrial salvage yard with sorted rusted sheet metal, worn vehicle shells, scrap piles and diffused orange light
market|Survivor Market|Überlebendenmarkt|Well-organized empty improvised market with reclaimed timber stalls, hanging cloth shades, crates and neutral earth colors
machine_factory|Machine Factory|Maschinenfabrik|Vast autonomous machine fabrication hall with abandoned articulated machine assemblies, weathered metal parts and cool cyan overhead light
forgotten_bunker|Forgotten Bunker|Vergessener Bunker|Underground concrete bunker corridor with heavy geometric doors, faded markings, empty maintenance alcoves and soft amber emergency lighting
ruined_factory|Ruined Factory|Zerstörte Fabrik|Crumbling steel frame of an abandoned manufacturing facility with open roof, rusted gantry beams and grass growing through floor seams
underground_city|Underground City|Unterirdische Stadt|Wide excavated subterranean habitat with reclaimed concrete halls, improvised empty residences, softly glowing work lights and deep cavern shadows
machine_graveyard|Machine Graveyard|Maschinenfriedhof|Quiet landscape filled with derelict autonomous chassis, old industrial frames and metal fragments, cold mist over distant hills
hollow_observatory|Hollow Observatory|Hohles Observatorium|Weathered mountain observatory dome with fractured windows, abandoned observation instruments, gray moonlit cliffs and starlight
contaminated_complex|Contaminated Complex|Kontaminierter Komplex|Evacuated fictional industrial research facility with stained concrete walls, faded abstract hazard symbols and subdued lime emergency lights
lost_data_center|Lost Data Center|Verlorenes Rechenzentrum|Cold abandoned data archive with rows of silent damaged server enclosures, faded blue indicators, dark gray walls and clean empty foreground
iron_bastion|Iron Bastion|Eisenbastion|Fortified settlement of reclaimed steel and stone, broad entry courtyard, orderly sheltered structures and cold clear daylight
spore_grove|Spore Grove|Sporenhain|Altered biological grove with towering pale fungal structures, mycelial patterns, moist soil and bioluminescent green-blue edges, no people
ash_desert|Ash Desert|Aschewüste|Broad ash-gray salt plain beneath shimmering heat haze, distant ruined silhouettes, basalt ridges and muted yellow-orange shadows
frozen_checkpoint|Frozen Checkpoint|Gefrorener Kontrollposten|Snowy abandoned roadside shelter with iced concrete, empty watch structure, bare trees and pale winter sunlight
greenhouse|Greenhouse District|Gewächshausbezirk|Reclaimed settlement greenhouse with tidy planter beds, dew on salvaged glass, vivid leafy greens and warm sunlight
water_station|Water Station|Wasserstation|Improvised survivor water station with sealed blue tanks, reclaimed piping silhouettes, orderly containers and clean light
training_yard|Survival Training Yard|Überlebenstrainingshof|Empty open practice yard surrounded by repaired concrete barriers, equipment racks and a clear sky
last_frontier|The Last Frontier|Die letzte Grenze|Wide landscape seen from a high mesa, diverse ruins and survivor settlements far below, green valleys and desert stretching to a bright horizon
garage|Convoy Garage|Konvoi-Garage|Orderly reclaimed industrial garage with civilian transport frames, spare panels, shelves and warm workshop lights''')
SCENES={i:n for i,n,d,p in SC};SC_PROMPTS={i:p for i,n,d,p in SC}
for i,n,d,p in SC:tr(n,d)
CH=[
('last_shelter','The Last Shelter','Die letzte Zuflucht','Survivors led by archivist Amara Reed discover a water ledger and an intact municipal archive. Organizer Daria Vale asks the new crew to help establish a refuge without granting any one group exclusive control.','Überlebende unter Archivarin Amara Reed entdecken ein Wasserregister und ein intaktes Stadtarchiv. Organisatorin Daria Vale bittet die neue Crew, eine Zuflucht aufzubauen, ohne einer Gruppe alleinige Kontrolle zu gewähren.',rows('''First Refuge|Erste Zuflucht|sanctuary|Protect a shared gathering place while different survivors negotiate access.|Schütze einen gemeinsamen Treffpunkt, während verschiedene Überlebende den Zugang aushandeln.
At the Gate|Am Tor|settlement_gate|Meet the first arrivals and defend their right to be heard.|Triff die ersten Ankommenden und verteidige ihr Recht auf Gehör.
The Old Water Ledger|Das alte Wasserregister|water_station|Recover a ledger of surviving community resources while rival claimants gather.|Birg ein Register erhaltener Gemeinschaftsressourcen, während sich Rivalen versammeln.
Greenhouse Promise|Gewächshausversprechen|greenhouse|Help Daria preserve the first shared resource agreement.|Hilf Daria, das erste gemeinsame Ressourcenabkommen zu bewahren.
The Wasteland Tyrant|Der Ödlandtyrann|settlement_gate|Confront the leader who insists all refuge rights belong to one ruler.|Stelle dich dem Anführer, der alle Zufluchtsrechte einem Herrscher zuschreiben will.''')),
('roads_of_dust','Roads of Dust','Straßen des Staubs','Dustwalker navigator Riven Cale reveals a route linking communities that lost contact during the collapse. Independent groups dispute the right to move supplies along the old road.','Dustwalker-Navigator Riven Cale enthüllt eine Route zwischen Gemeinschaften, die beim Zusammenbruch den Kontakt verloren. Unabhängige Gruppen streiten um das Recht, Vorräte entlang der alten Straße zu bewegen.',rows('''The Dust Road|Die Staubstraße|dust_road|Escort a delegation along the old route and meet independent road custodians.|Begleite eine Delegation entlang der alten Route und triff unabhängige Straßenhüter.
Broken Overpass|Zerbrochene Überführung|collapsed_highway|Recover the records of a former road station amid the ruins.|Birg Aufzeichnungen eines ehemaligen Straßenpostens in den Ruinen.
The Iron Crossing|Die eiserne Passage|iron_bastion|Defend an open discussion with Iron Bastion representatives about neutral passage.|Verteidige ein offenes Gespräch über neutrale Passage mit Vertretern der Eisenbastion.
Market of Many Voices|Markt vieler Stimmen|market|Help Daria negotiate a shared passage agreement among different settlements.|Hilf Daria, ein gemeinsames Passageabkommen verschiedener Siedlungen auszuhandeln.
The Iron Nomad|Der eiserne Nomade|dust_road|Confront the convoy leader who claims the road belongs solely to his faction.|Stelle dich dem Konvoiführer, der die Straße allein seiner Fraktion zuschreibt.''')),
('beneath_ruins','Beneath the Ruins','Unter den Ruinen','Amara’s ledger contains a cryptic reference to an underground public archive. The crew discovers that members of rival communities once shared its resources before the catastrophe.','Amaras Register enthält einen rätselhaften Hinweis auf ein unterirdisches öffentliches Archiv. Die Crew entdeckt, dass Mitglieder rivalisierender Gemeinschaften seine Ressourcen vor der Katastrophe gemeinsam nutzten.',rows('''Lost Platform|Verlorener Bahnsteig|abandoned_metro|Reach a sealed transit platform containing the first archive fragment.|Erreiche einen versiegelten Bahnsteig mit dem ersten Archivfragment.
Green Streets|Grüne Straßen|overgrown_city|Document an old community record inside a decaying city district.|Dokumentiere eine alte Gemeinschaftsaufzeichnung in einem verfallenden Stadtviertel.
The Buried City|Die begrabene Stadt|underground_city|Find the hidden archive where residents maintained an independent refuge.|Finde das verborgene Archiv, in dem Einwohner eine unabhängige Zuflucht unterhielten.
The City Depot|Das Stadtdepot|abandoned_station|Recover a damaged record showing how survivors exchanged supplies across territories.|Birg eine beschädigte Aufzeichnung über den Vorratsaustausch von Überlebenden.
The Forgotten General|Der vergessene General|forgotten_bunker|Challenge a former archive custodian who refuses to relinquish obsolete authority.|Fordere einen ehemaligen Archivhüter heraus, der veraltete Autorität nicht aufgeben will.''')),
('contaminated_lands','The Contaminated Lands','Die kontaminierten Lande','White Lantern medic Lena Okafor and Helix researcher Sera Mor discover that some altered ecosystems have developed viable communities. They ask the crew to preserve evidence rather than regard every mutation as a threat.','White-Lantern-Medizinerin Lena Okafor und Helix-Forscherin Sera Mor entdecken lebensfähige Gemeinschaften in veränderten Ökosystemen. Sie bitten die Crew, Beweise zu bewahren statt jede Mutation als Bedrohung zu betrachten.',rows('''Green Silence|Grüne Stille|toxic_forest|Meet altered forest inhabitants and defend the research team's independent records.|Triff veränderte Waldbewohner und verteidige unabhängige Aufzeichnungen des Forschungsteams.
The Mineral Scar|Die Mineralnarbe|irradiated_quarry|Investigate a distinctive old industrial site while protecting survey witnesses.|Untersuche eine alte Industrieanlage und schütze die Vermessungszeugen.
The Lost Clinic|Die verlorene Klinik|overgrown_hospital|Recover medical archives left by early survivors.|Birg medizinische Archive der frühen Überlebenden.
Mycelial Voices|Myzelstimmen|spore_grove|Document the symbiotic community without letting rival claimants seize its records.|Dokumentiere die symbiotische Gemeinschaft, ohne Rivalen ihre Aufzeichnungen entreißen zu lassen.
The Spore Mother|Die Sporenmutter|spore_grove|Face an immense protective spore organism guarding an old observation archive.|Stelle dich einem gewaltigen schützenden Sporenorganismus am alten Beobachtungsarchiv.''')),
('echoes_old_world','Echoes of the Old World','Echos der alten Welt','A lost records network reveals the remains of a distributed municipal archive. The Vaultkeepers and Rustborn Collective disagree over whether recovered technology should remain guarded or support independent settlements.','Ein verlorenes Datennetz offenbart die Überreste eines verteilten Stadtarchivs. Vaultkeepers und Rustborn-Kollektiv sind uneins, ob geborgene Technik bewacht bleiben oder unabhängige Siedlungen unterstützen soll.',rows('''Factory Memory|Fabrikerinnerung|ruined_factory|Document the abandoned factory archive and secure witnesses to its origins.|Dokumentiere das verlassene Fabrikarchiv und sichere Zeugen seiner Ursprünge.
The Hollow Observatory|Das hohle Observatorium|hollow_observatory|Recover an environmental observation record left before the collapse.|Birg eine Umweltbeobachtung aus der Zeit vor dem Zusammenbruch.
Saltwater Archive|Salzwasserarchiv|ruined_port|Find the shipping records that connected the old cities.|Finde Schiffsaufzeichnungen, die die alten Städte verbanden.
The Last Data Hall|Die letzte Datenhalle|lost_data_center|Protect the surviving archive copies while rival technicians debate their ownership.|Schütze erhaltene Archivkopien, während rivalisierende Techniker über den Besitz streiten.
Rust Colossus|Rostkoloss|scrapyard|Confront the abandoned autonomous machine guarding the last working records transfer.|Stelle dich der verlassenen autonomen Maschine, die den letzten funktionierenden Datentransfer bewacht.''')),
('project_helix','Project Helix','Projekt Helix','Sera discovers that Project Helix was not a single project but a network that created varied forms of life. Survivors of earlier experiments demand access to their own histories.','Sera entdeckt, dass Projekt Helix ein Netzwerk war, das unterschiedliche Lebensformen hervorbrachte. Überlebende früherer Experimente verlangen Zugang zu ihren eigenen Geschichten.',rows('''The Sealed Lab|Das versiegelte Labor|helix_lab|Reach the closed observation wing and record the voices of its former residents.|Erreiche den geschlossenen Beobachtungstrakt und halte die Stimmen seiner ehemaligen Bewohner fest.
The Cold Record|Die kalte Aufzeichnung|frozen_checkpoint|Recover an overlooked transport record connecting Helix facilities.|Birg eine übersehene Transportaufzeichnung zwischen Helix-Anlagen.
Unclaimed Identities|Unbeanspruchte Identitäten|contaminated_complex|Defend a group of bioengineered witnesses demanding individual ownership of their memories.|Verteidige bioengineerte Zeugen, die ihre eigenen Erinnerungen beanspruchen.
The Original Question|Die ursprüngliche Frage|helix_lab|Find the founding archive that explains why the research network was abandoned.|Finde das Gründungsarchiv, das die Aufgabe des Forschungsnetzes erklärt.
Helix Prototype Zero|Helix-Prototyp Null|helix_lab|Confront the unstable guardian preserving the last sealed record of the project.|Stelle dich dem instabilen Wächter der letzten versiegelten Projektaufzeichnung.''')),
('machine_frontier','The Machine Frontier','Die Maschinengrenze','The recovered archive reveals autonomous synthetic communities that inherited fragments of municipal records. The Machine Continuum is divided over whether every intelligence should follow a single command or preserve individual choices.','Das geborgene Archiv enthüllt autonome synthetische Gemeinschaften, die Fragmente städtischer Aufzeichnungen erbten. Das Maschinenkontinuum streitet, ob alle Intelligenzen einem Befehl folgen oder ihre freie Wahl bewahren sollen.',rows('''The Silent Chassis|Das stille Chassis|machine_graveyard|Document the memory fragments left by abandoned machine bodies.|Dokumentiere Erinnerungsfragmente verlassener Maschinenkörper.
Factory of Echoes|Fabrik der Echos|machine_factory|Meet independent artificial minds and defend an open record exchange.|Triff unabhängige künstliche Intelligenzen und verteidige einen offenen Archivaustausch.
The Lost Launch|Der verlorene Start|launch_complex|Recover communication records from an old aerospace research complex.|Birg Kommunikationsaufzeichnungen aus einem alten Raumfahrtforschungskomplex.
The Hollow Synthetic|Der hohle Synthetic|machine_factory|Protect machine witnesses from an autonomous guardian enforcing an obsolete registry.|Schütze Maschinenzeugen vor einem autonomen Wächter eines veralteten Registers.
The Autonomous Guardian|Der autonome Wächter|machine_factory|Confront the vast autonomous guardian demanding every surviving mind enter its command network.|Konfrontiere den gewaltigen autonomen Wächter, der jede überlebende Intelligenz in sein Befehlsnetz zwingen will.''')),
('world_reborn','A World Reborn','Eine neu geborene Welt','Amara, Daria, Riven, Lena and Sera combine the surviving records into a charter for a new world. Rival communities must decide whether they will share their knowledge and preserve independence, or rebuild the old structure of exclusive control.','Amara, Daria, Riven, Lena und Sera vereinen erhaltene Aufzeichnungen zu einer Charta für eine neue Welt. Rivalisierende Gemeinschaften müssen entscheiden, ob sie Wissen teilen und Unabhängigkeit bewahren oder die alte Struktur exklusiver Kontrolle wiederaufbauen.',rows('''The Northern Council|Der nördliche Rat|snowy_ridge|Defend the independent council receiving the first version of the new charter.|Verteidige den unabhängigen Rat, der die erste Fassung der neuen Charta erhält.
A Sea of Stories|Ein Meer aus Geschichten|flooded_city|Protect records collected from settlements cut off by the flood.|Schütze Aufzeichnungen aus durch Überflutung abgeschnittenen Siedlungen.
The Free Archive|Das freie Archiv|underground_city|Help the independent archive custodians prepare a shared record for every community.|Hilf unabhängigen Archivhütern, eine gemeinsame Aufzeichnung für jede Gemeinschaft vorzubereiten.
A Last Ultimatum|Ein letztes Ultimatum|last_frontier|Defend the charter from the final claim that only one ruler can own recovered knowledge.|Verteidige die Charta vor dem letzten Anspruch eines Herrschers auf das geborgene Wissen.
The Last Overseer|Der letzte Aufseher|lost_data_center|Confront the Continuum's last overseer and preserve independent access to the shared archive.|Stelle dich dem letzten Aufseher des Kontinuums und bewahre unabhängigen Zugang zum gemeinsamen Archiv.'''))
]
# Original fictional bosses, bounded phases and clearly different grounded biological/mechanical designs.
BOS=rows('''wasteland_tyrant|The Wasteland Tyrant|Der Ödlandtyrann|settlement_gate|humans|field_commander|Adult weathered survivor leader in distinctive repaired brown field coat, exposed stern human face and reclaimed metal shoulder guards|physical|debuff|strike|ash_raiders
iron_nomad|The Iron Nomad|Der eiserne Nomade|dust_road|augmented|outrider|Adult nomadic driver with visible improvised mechanical arm, weathered olive coat, original painted metal chest guard and distinctive unmasked features|blunt|feedback|strike|dustwalkers
forgotten_general|The Forgotten General|Der vergessene General|forgotten_bunker|radborn|sentinel|Adult altered human with visible pale radiation-adapted skin texture, weathered heavy uniform coat and faded original rank motif|radiation|shield|pulse|iron_bastion
spore_mother|The Spore Mother|Die Sporenmutter|spore_grove|sporebound|biohazard_specialist|A colossal nonhuman symbiotic fungal organism with layered pale mushroom caps, multiple rooted lobes, dense mycelial strands and luminous blue-green organic membranes, complete wide creature framing, no human skeleton|biological|repair|pulse_debuff|forgotten
rust_colossus|Rust Colossus|Rostkoloss|scrapyard|synthetics|engineer|Immense nonhuman autonomous industrial machine assembled from rusted broad metal plates, articulated support limbs and exposed optical sensors, wide full-machine silhouette, no organic skin|electrical|summon|strike|rustborn_collective
helix_zero|Helix Prototype Zero|Helix-Prototyp Null|helix_lab|bioengineered|biohazard_specialist|Adult bioengineered creature with visible irregular bone-like shell, scaled asymmetrical shoulders, elongated limbs and medical identification markings, recognizably nonhuman full upper-body framing|toxic|repair|pulse_debuff|helix_division
autonomous_guardian|Autonomous Guardian|Autonomer Wächter|machine_factory|synthetics|heavy_gunner|A giant original fictional industrial defense automaton with broad articulated metal limbs, rectangular sensor head and weathered gray armor plates, complete nonhuman machine silhouette|ballistic|summon|pulse_debuff|machine_continuum
last_overseer|The Last Overseer|Der letzte Aufseher|lost_data_center|synthetics|tech_hunter|Ancient humanoid synthetic with segmented dark alloy plates, glowing damaged optical eyes, exposed joints and faded abstract registry markings|electrical|resource_drain|feedback|machine_continuum
radiation_beast|The Radiation Beast|Die Strahlungsbestie|irradiated_quarry|feral_strains|mutant_brawler|Huge nonhumanoid biological creature with quadrupedal anatomy, coarse dark hide, visible mineral-like growths and broad altered skull, no human face or human limbs, wide full-creature view|radiation|strike|pulse_debuff|forgotten
hollow_synthetic|The Hollow Synthetic|Der hohle Synthetic|machine_graveyard|synthetics|mechanic|Damaged original humanoid machine with uncovered mechanical facial frame, mismatched repaired components and pale optical lights, no human skin|electrical|repair|purge|machine_continuum
mutant_sovereign|The Mutant Sovereign|Der Mutantensouverän|underground_city|mutants|mutant_brawler|Powerful adult mutant with broad visible protective bone plates, elongated forearms, textured ash-gray skin and pragmatic patched clothing|physical|debuff|strike|forgotten
continuum_core|The Continuum Core|Der Kontinuumkern|lost_data_center|synthetics|engineer|Immense spherical autonomous computer core with articulated mechanical supports, asymmetric optical rings and dense weathered machine plating; complete nonhuman apparatus in old archive hall|electrical|summon|pulse|machine_continuum
toxic_warden|The Toxic Warden|Der Kontaminationswächter|contaminated_complex|bioengineered|chemist|Bioengineered adult altered humanoid with visible turquoise skin irregularities, textured raised bone ridges and worn scientific protective clothing|chemical|resource_drain|pulse_debuff|helix_division
hollow_observer|The Hollow Observer|Der hohle Beobachter|hollow_observatory|augmented|tech_hunter|Adult observer with visible artificial eye and mechanical jaw elements, old gray research coat and salvaged optical accessories|piercing|debuff|feedback|vaultkeepers
frozen_sentinel|The Frozen Sentinel|Der gefrorene Wächter|frozen_checkpoint|radborn|sentinel|Adult weathered radborn survivor with visible adapted blue-gray skin and frost-worn insulated clothing, armored shoulders and dark goggles lifted from the eyes|blunt|shield|purge|iron_bastion
''')
PIDS=['humans','radborn','mutants','feral_strains','bioengineered','augmented','synthetics','sporebound']
ORIG=['settlement','caravan','ruins','vault','workshop','laboratory','frontier','refugee']
POLIDS=['remnants','iron_bastion','dustwalkers','harvest','rustborn_collective','helix_division','ash_raiders','forgotten','white_lanterns','black_road_syndicate','vaultkeepers','machine_continuum']
CIDS=['survivor','scavenger','marauder','wasteland_ranger','scout','gunslinger','heavy_gunner','sentinel','mechanic','engineer','combat_medic','chemist','mutant_brawler','biohazard_specialist','saboteur','tech_hunter','outrider','beast_handler','survivalist','field_commander']
COL=['#bc7650','#827858','#708b6a','#ae9a65','#648b91','#9f654f','#c4a55c','#7a798b']
oldsp=list(src('species'));oldcl=[c['id'] for c in src('classes')]
CM=dict(zip(oldcl,['sentinel','marauder','wasteland_ranger','mutant_brawler','scout','gunslinger','chemist','combat_medic','field_commander','heavy_gunner','engineer','survivalist','biohazard_specialist','saboteur','beast_handler','scavenger','mechanic','outrider']))
PM={p:PIDS[i%len(PIDS)] for i,p in enumerate(oldsp)}
DM=dict(piercing='piercing',fire='fire',frost='chemical',lightning='electrical',water='chemical',earth='blunt',poison='toxic',divine='radiation',shadow='corrosive',soul='biological',psychic='chemical',mana='charge',rage='adrenaline',divine_energy='command',soul_essence='adaptation')
MM={'silver_ore':'metal','alloy':'rare_alloys','obsidian':'scrap','leather':'scrap','enchanted_cloth':'components','ancient_timber':'scrap','cores':'energy_cells','elemental_essence':'fuel','soul_fragments':'research_data','dragon_scales':'biomass','mana_crystals':'electronics','rare_herbs':'medical_supplies','precious_gems':'rare_alloys'}
def remap(x,m):
 if isinstance(x,str):
  if x.startswith('resource_max:'):return 'resource_max:'+m.get(x.split(':')[1],x.split(':')[1])
  return m.get(x,x)
 if isinstance(x,list):return [remap(y,m) for y in x]
 if isinstance(x,dict):
  out={}
  for k,v in x.items():
   kk=remap(k,m);vv=remap(v,m)
   if kk in out and type(out[kk]) in (int,float) and type(vv) in (int,float):out[kk]+=vv
   else:out[kk]=vv
  return out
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
caps={r['rank']:r['max_level'] for r in rarity};groups=dst('groupings');compat=dst('compatibility')
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
CAND={'classes':list(classes.values()),'species':species,'compatibility':compat,'groupings':groups,'factions':factions}
from functools import lru_cache
@lru_cache(maxsize=2048)
def class_options(pid,sid,origin,org):
 return tuple(candidates(pid,sid,data=CAND,groups={'origin':origin,'affiliation':org}))
def identity(pid,sub,preferred_cl,preferred_origin,preferred_org,seed):
 sid=sub['id'] if sub else None
 origins=list(dict.fromkeys([preferred_origin,*ORIG]));orgs=list(dict.fromkeys([preferred_org,*POLIDS]))
 for org in orgs:
  for origin in origins:
   c=class_options(pid,sid,origin,org)
   if preferred_cl in c:return preferred_cl,dict(origin=origin,affiliation=org)
  for origin in origins:
   c=class_options(pid,sid,origin,org)
   if c:return c[seed%len(c)],dict(origin=origin,affiliation=org)
 raise ValueError(f'No compatible authored identity: {pid}/{sid}/{preferred_cl}/{preferred_origin}/{preferred_org}')
def pick_gender(pid,k):return 'nonbinary' if species[pid].get('visual',{}).get('genderless') else ('female' if k%2 else 'male')
def enemy_name(pid,gender,i,origin):
 pool=names.get(species[pid].get('name_pool')) or names.get(origin) or names.get(pid) or next(iter(names.values()))
 f=pool.get('first_'+gender) or pool['first'];l=pool['last']
 return ' '.join(x for x in (f[i%len(f)],l[(i*7+i//max(1,len(f)))%len(l)]) if x)
def phase_text(mech):
 a={'shield':('Reinforces temporary protection','verstärkt einen temporären Schutz'),
 'strike':('Projects a focused damaging pulse','erzeugt einen konzentrierten Schadensimpuls'),
 'debuff':('Disrupts enemy performance','stört die gegnerische Leistung'),
 'feedback':('Returns pressure to attackers','wirft Druck auf Angreifer zurück'),
 'pulse':('Releases a damaging area effect','setzt einen schädigenden Flächeneffekt frei'),
 'repair':('Recovers a limited fraction of integrity','regeneriert einen begrenzten Teil der Integrität'),
 'pulse_debuff':('Releases a disruptive area effect','setzt einen störenden Flächeneffekt frei'),
 'resource_drain':('Drains a resource from combatants','entzieht Kämpfenden eine Ressource'),
 'summon':('Calls a limited support companion','ruft eine begrenzte Hilfseinheit'),
 'drain':('Transfers a fraction of vitality','überträgt einen Teil der Vitalität'),
 'purge':('Clears negative effects','entfernt negative Effekte')}[mech]
 return tr(a[0]+' every third turn.',a[1]+' in jeder dritten Runde.')
status_map={'physical':'exposed','slashing':'bleeding','piercing':'marked','ballistic':'suppressed','blunt':'weakened','explosive':'exhausted','fire':'burning','electrical':'overheated','radiation':'irradiated','chemical':'corroded','biological':'infected','toxic':'poisoned','corrosive':'corroded'}
status_ids={x['id'] for x in dst('status_effects')}
fallback={'electrical':'shocked','radiation':'weakened','biological':'poisoned','ballistic':'weakened'}
for t,v in status_map.items():
 if v not in status_ids:status_map[t]=fallback.get(t,'weakened')
bosses=[]
for i,(sid,name,de,scene,pid,cid,visual,typ,m2,m3,org) in enumerate(BOS):
 cid,group=identity(pid,None,cid,ORIG[i%len(ORIG)],org,i)
 minpid=PIDS[(i+2)%len(PIDS)];minclass,mgroup=identity(minpid,None,CIDS[(i*3+5)%len(CIDS)],ORIG[(i+3)%len(ORIG)],org,i)
 rank=min(6,2+i//3);lev=min(caps[rank],6+i*10);phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,m2,.66),(2,m3,.33)]:
  power={'shield':.065,'repair':.045,'purge':1,'debuff':1,'pulse_debuff':.045,'pulse':.055,'strike':.075,'drain':.04,'feedback':.06,'resource_drain':1,'summon':1}[mech]
  nm=tr(['Opening: ','Escalation: ','Final Stand: '][ph]+name,['Auftakt: ','Eskalation: ','Letztes Gefecht: '][ph]+de)
  p=dict(name=nm,threshold=threshold,mechanic=mech,power=power,description=phase_text(mech),telegraph=phase_text(mech),defense=[1.05,1.02,.92][ph],attack=[1,1.06,1.12][ph],initiative=[1,1.04,1.08][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','drain','feedback']:p['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:p['status']=status_map[typ]
  if mech=='summon':p['summon']={'rust_colossus':'salvage_drone','autonomous_guardian':'guardian_construct','continuum_core':'repair_unit'}.get(sid,'scout_drone')
  if mech=='resource_drain':p['resource']='stamina'
  phases.append(p)
 tr(name,de)
 desc=tr(f'{name} guards {SCENES[scene]}. {visual}.',f'{de} bewacht {DE[SCENES[scene]]}. Das Porträt zeigt die individuelle biologische oder mechanische Gestalt dieser außergewöhnlichen Bedrohung.')
 b=dict(id='restricted_zone_'+sid,name=name,description=desc,background=scene,color=COL[i%len(COL)],archetype=cid,faction_id=pid,rank=rank,level=lev,hp_factor=round(1.95+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=minclass,minion_faction_id=minpid,portrait_hint=visual,set_id=sid+'_relics',set_name=tr(name+' Equipment',de+'-Ausrüstung'),resistances={typ:.16,'physical' if typ!='physical' else 'electrical':-.09},phases=phases,gender=pick_gender(pid,i),minion_gender=pick_gender(minpid,i+1),groups=group,minion_groups=mgroup)
 if sid in ('rust_colossus','spore_mother','autonomous_guardian','radiation_beast','continuum_core'):b['portrait_subject_override']=True
 bosses.append(b)
w('bosses',bosses)
chapter_orgs=['ash_raiders','iron_bastion','vaultkeepers','forgotten','rustborn_collective','helix_division','machine_continuum','black_road_syndicate']
campaign=[];used=set()
for ci,(chid,title,de,story,destory,missions) in enumerate(CH):
 tr(title,de);tr(story,destory);out=[]
 for mi,(mname,mde,scene,mstory,mdestory) in enumerate(missions):
  tr(mname,mde);tr(mstory,mdestory)
  level=1+ci*14+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(r for r,maxl in caps.items() if maxl>=level));size=min(5,2+ci//2+(mi>=2));enc=[]
  for j in range(size):
   pid='humans' if (ci<2 and j%2==0) else PIDS[(ci*2+mi+j*3)%len(PIDS)]
   sub=species[pid]['subtypes'][(ci+mi+j)%len(species[pid]['subtypes'])]
   i=ci*101+mi*19+j*11;gender=pick_gender(pid,i)
   cid,grp=identity(pid,sub,CIDS[(ci*5+mi*3+j)%len(CIDS)],ORIG[(ci+mi+j*3)%len(ORIG)],chapter_orgs[ci],i)
   nm=enemy_name(pid,gender,i,grp['origin'])
   while nm in used:
    i+=1;nm=enemy_name(pid,gender,i,grp['origin'])
   used.add(nm)
   form=sub['forms'][0]['value'] if isinstance(sub['forms'][0],dict) else sub['forms'][0]
   enc.append(dict(name=nm,faction_id=pid,archetype=cid,appearance=f'{species[pid]["portrait_hint"]}; {sub.get("portrait_hint",sub.get("traits",""))}; {form}; {classes[cid]["portrait_hint"]}',level=max(1,level-j%2),gender=gender,subtype=sub['id'],form=form,groups=grp))
  row=dict(id=slug(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*12+mi*3,background=scene,difficulty='normal' if ci<4 else 'hard',round_limit=48+ci*3,encounter=enc)
  if mi==4:
   b=bosses[ci];enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],resistances=b['resistances'],groups=b['groups'],**({'portrait_subject_override':True} if b.get('portrait_subject_override') else {}))
   row['boss']=dict(hp_factor=round(1.15+ci*.028,3),attack_factor=round(.91+ci*.01,3),phases=copy.deepcopy(b['phases']))
  out.append(row)
 campaign.append(dict(id=chid,name=title,story=story,color=COL[ci],background=missions[0][2],missions=out))
w('campaign',campaign)
RA=rows('''siege_iron_bastion|Siege of Iron Bastion|Belagerung der Eisenbastion|2
spore_infestation|The Spore Infestation|Die Sporenplage|3
rust_colossus_rise|Rise of the Rust Colossus|Aufstieg des Rostkolosses|4
helix_complex|Assault on the Helix Complex|Konflikt im Helix-Komplex|5
autonomous_war|The Autonomous War|Der autonome Konflikt|6
last_machine|The Last Machine|Die letzte Maschine|7
radiation_frontier|Radiation Frontier|Strahlungsgrenze|8
continuum_convergence|Continuum Convergence|Konvergenz des Kontinuums|11''')
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bosses[int(idx)];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Perimeter Watch','Außenwache'),('The Escalation','Die Eskalation'),('Extinction Threat','Auslöschungsbedrohung'),('Final Record','Letzte Aufzeichnung')][:3+(i%2)]):
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*14+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate the survivors before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere die Überlebenden vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'Extinction threat encounter with {b["name"]} at {SCENES[b["background"]]}.',f'Einsatz gegen die Auslöschungsbedrohung {DE[b["name"]]} in {DE[SCENES[b["background"]]]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Equipment',de+'-Ausrüstung'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# Equipment uses existing native slot/category random roll/upgrade schemas. The
# 12 named base economy materials are preserved as stable IDs for the settlement.
oldg=src('gear_rules');oldboss=src('bosses');oldraid=src('raids')
SM={x['set_id']:y['set_id'] for x,y in zip(oldboss,bosses)};SM.update({x['set_id']:y['set_id'] for x,y in zip(oldraid,raids)})
SM.update({'ascension_set':'last_frontier_set','hero_mark':'wasteland_warrant_set'});SM.update({'faction_'+k:'faction_'+v for k,v in PM.items()})
REG=rows('''Dustwalker Survival Gear|Dustwalker-Überlebensausrüstung
Iron Bastion Armor|Eisenbastionsrüstung
Rustborn Mechanic|Rustborn-Mechaniker
Radborn Adaptation|Radborn-Anpassung
Lost Technology|Verlorene Technologie
Ash Raider Arsenal|Ash-Raider-Arsenal
Helix Research Equipment|Helix-Forschungsausrüstung
Synthetic Vanguard|Synthetische Vorhut
White Lantern Medical Gear|Medizinausrüstung der White Lanterns
Sporebound Symbiosis|Sporengebundene Symbiose
Vaultkeeper Relics|Vaultkeeper-Relikte
Wasteland Commander|Ödlandkommandant
Frontier Surveyor|Grenzvermesser
Scrap Sentinel|Schrottwächter
Convoy Defender|Konvoiverteidiger
Cold Survival|Kälteüberleben
Coastal Recovery|Küstenbergung
Research Guardian|Forschungswächter
Adaptive Harness|Adaptives Gurtzeug
Sanctuary Legacy|Vermächtnis der Zuflucht''')
GS=[k for k in oldg['sets'] if k not in SM]
for old,(n,d) in zip(GS,REG):SM[old]='ash_'+slug(n)
MERGE={**SM,**DM,**PM,**CM,**MM}
CAT={
'sword':('Scrap Blade','Schrottklinge','simple fictional scrap-metal tool-shaped blade, wrapped grip and surface wear'),
'greatsword':('Heavy Scrap Blade','Schwere Schrottklinge','oversize fictional salvaged metal blade with wide weathered surface, original game object'),
'dagger':('Utility Blade','Gebrauchsklinge','small weathered utility blade with repaired grip'),
'axe':('Salvage Axe','Bergungsaxt','compact worn salvage tool with weathered metal head and handle'),
'greataxe':('Heavy Salvage Tool','Schweres Bergungswerkzeug','large industrial salvage tool with broad dull metal head'),
'mace':('Reclaimed Baton','Geborgener Stab','short fictional rugged blunt industrial tool with wrapped handle'),
'warhammer':('Heavy Workshop Tool','Schweres Werkstattwerkzeug','large dull repaired industrial hammer silhouette'),
'spear':('Reclaimed Pole Tool','Geborgenes Stangenwerkzeug','long original fictional salvage pole tool with worn metal head'),
'halberd':('Industrial Pole Tool','Industrie-Stangenwerkzeug','long original salvage instrument with distinctive repaired metal silhouette'),
'bow':('Ranger Carbine','Ranger-Karabiner','fictional stylized post-apocalyptic ranged equipment silhouette, distressed dark housing, nontechnical visual'),
'crossbow':('Heavy Projector','Schwerer Projektor','original fictional bulky ranged device with worn metal panels and abstract colored status lights'),
'staff':('Environmental Probe','Umweltsonde','long sealed environmental sampling instrument with worn metallic housing and colored optical panel'),
'wand':('Sidearm Device','Seitenarmgerät','stylized original fictional compact sidearm silhouette with rugged housing, nontechnical visual'),
'focus':('Sensor Array','Sensorarray','portable optical survey sensor with patched metal casing and clean visible lens'),
'fist':('Reinforced Gloves','Verstärkte Handschuhe','pair of heavy padded gloves with repaired protective metal patches'),
'shield':('Defensive Panel','Schutzplatte','single improvised rectangular defensive plate with reinforced weathered edge'),
'light_armor':('Leather Armor','Lederrüstung','patched practical leather vest with varied stitched panels'),
'medium_armor':('Salvaged Armor','Geborgene Panzerung','modular weathered metal plates over sturdy fabric'),
'heavy_armor':('Reinforced Exosuit','Verstärktes Exoskelett','heavy reinforced protective exosuit frame with segmented weathered steel panels'),
'robe':('Protective Suit','Schutzanzug','weathered enclosed environmental protective garment, visible practical material texture'),
'helmet':('Protective Helmet','Schutzhelm','weathered head protection with worn face visor and salvaged alloy shell'),
'hood':('Respirator Hood','Atemschutzhaube','practical protective hood with original respirator silhouette and faded stitched cloth'),
'arm_guards':('Arm Modules','Armmodule','paired repaired forearm protective plates with worn joints'),
'gloves':('Work Gloves','Arbeitshandschuhe','pair of weathered technical work gloves with worn padded surfaces'),
'leg_guards':('Leg Modules','Beinmodule','paired segmented reclaimed knee and shin reinforcement pieces'),
'boots':('Survival Boots','Überlebensstiefel','pair of reinforced weathered boots with scuffed soles'),
'cloak':('Survivor Mantle','Überlebendenmantel','folded patched cloth coat with subdued olive and sand panels'),
'ring':('Implant Module','Implantatmodul','small mechanical or cybernetic implant with weathered circuitry'),
'amulet':('Power Cell Interface','Energiezellenschnittstelle','wearable technical interface with recessed bright power cell'),
'totem':('Support Drone','Hilfsdrohne','single complete compact original civilian support drone with repaired casing'),
'grimoire':('Archive Tablet','Archivtabel','portable damaged archive tablet with faded screen and patched metal case'),
'relic':('Old-World Artifact','Altweltartefakt','rare intact geometric research device with clean high-tech casing contrasted with weathered parts'),
'trident':('Radiation Monitor','Strahlungsmonitor','compact fictional environmental detector with original optical readout and repaired protective shell')
}
BASE=rows('''Sanctuary Scrap Blade|Zuflucht-Schrottklinge
Roadside Utility Blade|Straßenrand-Gebrauchsklinge
Bastion Heavy Blade|Bastions-Schwerklinge
Rustborn Heavy Blade|Rustborn-Schwerklinge
Silent Utility Blade|Stille Gebrauchsklinge
Harvester Blade|Ernteklinge
Iron Salvage Axe|Eiserne Bergungsaxt
Field Salvage Axe|Feldbergungsaxt
Reclaimed Broad Tool|Geborgenes Breitwerkzeug
Scrap Baton|Schrottstab
Workshop Heavy Tool|Schweres Werkstattwerkzeug
Trail Pole Tool|Pfad-Stangenwerkzeug
Ranger Survey Pole|Ranger-Vermessungsstab
Dustwalker Carbine|Dustwalker-Karabiner
Bastion Ranger Device|Bastion-Rangergerät
Reclaimed Heavy Projector|Geborgener Schwerprojektor
Helix Probe|Helix-Sonde
Archive Survey Rod|Archiv-Vermessungsstab
Salvaged Sidearm Device|Geborgenes Seitenarmgerät
Vault Sidearm Device|Vault-Seitenarmgerät
Iron Reinforced Fist|Eisen-Verstärkungsfaust
Timber Defensive Panel|Holzschutzplatte
Bastion Defensive Panel|Bastionsschutzplatte
Spectrum Sensor|Spektrumsensor
Thermal Scanner|Thermalscanner
Recon Support Drone|Aufklärungsdrohne
Old-World Archive Tablet|Altwelt-Archivtabel
Intact Archive Fragment|Intaktes Archivfragment
Roadside Helmet|Straßenrandhelm
Bastion Repair Helmet|Bastion-Reparaturhelm
Mutant Face Guard|Mutantengesichtsschutz
Dust Hood|Staubkapuze
Weathered Respirator Hood|Verwitterte Atemschutzhaube
Ranger Hood|Ranger-Kapuze
Reclaimed Leather Vest|Geborgene Lederweste
Harvest Work Vest|Harvest-Arbeitsweste
Frontier Metal Plates|Grenzmetallplatten
Rustborn Salvage Plates|Rustborn-Bergungsplatten
Bastion Exoskeleton|Bastion-Exoskelett
Vault Heavy Frame|Vault-Schwerrahmen
Helix Protective Suit|Helix-Schutzanzug
White Lantern Garment|White-Lantern-Gewand
Reactor Protection Suit|Reaktorschutzanzug
Forearm Interface|Unterarmschnittstelle
Defensive Bracer|Schutzarmschiene
Servo Arm Liner|Servoarmfutter
Tactile Work Gloves|Taktile Arbeitshandschuhe
Medical Gloves|Medizinhandschuhe
Reinforced Grip Gloves|Verstärkte Griffhandschuhe
Reclaimed Shin Plates|Geborgene Schienbeinplatten
Tissue Support Wrap|Gewebestützwand
Iron Leg Frame|Eisenbeinrahmen
Wasteland Boots|Ödlandstiefel
Field Survey Boots|Feldvermessungsstiefel
Insulated Boots|Isolierte Stiefel
Dustwalker Mantle|Dustwalker-Mantel
Black Road Coat|Black-Road-Mantel
Survey Mantle|Vermessungsmantel
Sporebound Mantle|Sporengebundener Mantel
Optical Sensor Implant|Optisches Sensorimplantat
Reflex Booster|Reflexverstärker
Adaptive Sensor|Adaptiver Sensor
Subdermal Plate|Subdermalplatte
Memory Expansion Tile|Speichererweiterungsmodul
Reactor Interface|Reaktorschnittstelle
Biofeedback Bridge|Biofeedbackbrücke
Energy Cell Core|Energiezellkern
Drone Link Medallion|Drohnenverbindungsmodul
Vaultkeeper Core Relic|Vaultkeeper-Kernrelikt
Radiation Monitor|Strahlungsmonitor''')
basekeys=['steel_sword','moon_sword','iron_greatsword','runed_greatsword','shadow_dagger','leaf_dagger','iron_axe','silver_axe','double_axe','war_mace','stone_hammer','guard_spear','thorn_halberd','woodland_bow','moon_bow','oak_crossbow','crystal_staff','root_staff','silver_wand','ember_wand','rune_fist','wood_shield','rune_shield','crystal_focus','amber_focus','wild_totem','arcane_grimoire','ancient_relic','steel_helm','rune_helm','dragon_helm','shadow_hood','silk_hood','forest_hood','leather_jerkin','silk_vest','chain_tunic','scale_jerkin','plate_cuirass','mithril_cuirass','arcane_robe','grove_robe','ember_robe','bronze_bracer','rune_bracer','leather_bracer','leather_gloves','woven_gloves','scale_gloves','iron_greaves','silk_leggings','mithril_greaves','travel_boots','rune_boots','forest_boots','wayfarer_cloak','shadow_cloak','woodland_cloak','star_cloak','silver_ring','ruby_ring','moonstone_ring','emerald_ring','obsidian_ring','laurel_pendant','moon_talisman','sun_medallion','grove_totem','crystal_relic','abyss_trident']
base_map=dict(zip(basekeys,BASE));assert len(basekeys)==len(BASE)
MAT=rows('''scrap|Scrap|Schrott
metal|Metal|Metall
components|Components|Komponenten
electronics|Electronics|Elektronik
fuel|Fuel|Treibstoff
water|Water|Wasser
food|Food|Nahrung
medical_supplies|Medical Supplies|Medizinische Vorräte
research_data|Research Data|Forschungsdaten
biomass|Biomass|Biomasse
rare_alloys|Rare Alloys|Seltene Legierungen
energy_cells|Energy Cells|Energiezellen
ruby_shard|Crimson Optical Chip|Roter Optikchip
sapphire_shard|Azure Targeting Chip|Blauer Zielchip
emerald_shard|Verdant Tissue Node|Grüner Gewebeknoten
garnet_shard|Precision Sensor Chip|Präzisionssensorchip
moonstone_gem|Adaptive Sensor Chip|Adaptiver Sensorchip
ward_rune|Guard Circuit|Schutzschaltkreis
focus_rune|Survey Circuit|Vermessungsschaltkreis
swift_rune|Servo Circuit|Servoschaltkreis
resolute_rune|Resilience Circuit|Resilienzschaltkreis
mana_rune|Energy Circuit|Energieschaltkreis
vital_essence|Medical Nano Core|Medizinischer Nanokern
ember_essence|Thermal Module|Wärmemodul
frost_essence|Insulation Module|Isolationsmodul
arcane_essence|Radiation Conductor|Strahlungsleiter
flame_inscription|Thermal Blueprint|Wärmebauplan
frost_inscription|Insulation Blueprint|Isolationsbauplan
precision_inscription|Calibration Blueprint|Kalibrierungsbauplan
blood_inscription|Bioactive Blueprint|Biotechnikbauplan
divine_inscription|Barrier Blueprint|Barrierenbauplan
ward_inscription|Armor Blueprint|Panzerungsbauplan
shadow_inscription|Adaptive Blueprint|Adaptiver Bauplan
elemental_inscription|Environmental Blueprint|Umweltbauplan
mana_inscription|Energy Blueprint|Energiebauplan
vital_inscription|Vitality Blueprint|Vitalitätsbauplan''')
g=remap(oldg,MERGE);g['sets']=copy.deepcopy(factions['sets'])
for old,(n,de) in zip(GS,REG):g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='grounded survival design with repaired metal, weathered fabric and original motif of '+n.lower())
reference_boss=[oldg['sets'][x['set_id']] for x in oldboss];reference_raid=[oldg['sets'][x['set_id']] for x in oldraid]
for i,b in enumerate(bosses):g['sets'][b['set_id']]=dict(remap(reference_boss[i%len(reference_boss)],MERGE),name=b['set_name'],theme='aged industrial survival equipment with motifs of '+b['name']+', depict the object not the creature')
for i,r in enumerate(raids):g['sets'][r['set_id']]=dict(remap(reference_raid[i%len(reference_raid)],MERGE),name=r['set_name'],theme='weathered original emblem of '+r['name'])
for old,n,de in [('ascension_set','Last Frontier Equipment','Ausrüstung der letzten Grenze'),('hero_mark','Wasteland Warrant Gear','Ödlandauftragsausrüstung')]:g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='weathered dark steel with original amber road crest')
POL=rows('''The Remnants|Die Überreste
Iron Bastion|Eisenbastion
Dustwalkers|Staubwanderer
The Harvest|Die Ernte
Rustborn Collective|Rustborn-Kollektiv
Helix Division|Helix-Division
Ash Raiders|Ascheplünderer
The Forgotten|Die Vergessenen
White Lanterns|Weiße Laternen
Black Road Syndicate|Schwarze-Straße-Syndikat
Vaultkeepers|Archivwächter
Machine Continuum|Maschinenkontinuum''')
for i,(pid,(nm,de)) in enumerate(zip(POLIDS,POL)):
 g['sets']['power_'+pid]=dict(name=tr(nm+' Equipment',de+'-Ausrüstung'),theme=nm+' original reclaimed-community emblem on weathered metal and '+COL[i%8],bonuses={'2':{'initiative':1.5},'4':{'defense':2,'accuracy':.01},'6':{'attack':2,'status_resistance':.01}},boss_only=True,requirements={'group:affiliation':[pid]})
g['slot_labels'].update(head='Mask / Helmet',body_armor='Protective Suit',cloak='Survivor Coat',ring_left='Implant',ring_right='Protection Module',amulet='Core / Relic')
for n,d in [('Mask / Helmet','Maske / Helm'),('Protective Suit','Schutzanzug'),('Survivor Coat','Überlebendenmantel'),('Implant','Implantat'),('Protection Module','Schutzmodul'),('Core / Relic','Kern / Relikt')]:tr(n,d)
for cid,x in g['categories'].items():
 n,d,vis=CAT[cid];x.update(name=tr(n,d),description=tr(f'{n}: {vis}.',f'{d}: eigenständige Ödlandausrüstung mit charakteristischem Design.'),icon_prompt=f'One centered emblem of {vis}, neutral mid gray, no text',prompt=f'One fully visible {vis}, centered on uniform neutral medium gray, no letters')
for slot,v in g['bases'].items():
 for x in v:
  n,d=base_map[x['id']];x['name']=tr(n,d);x['visual']=f'{n}: {CAT[x["category"]][2]}, grounded post-collapse craftsmanship and varied wear';x.pop('requirements',None)
EXTRA=[
('main_hand','environment_focus','High-Tech Environmental Monitor','Altwelt-Umweltmonitor','staff','small intact high-tech environmental monitor with clean original optical panel',{'classes':['chemist','biohazard_specialist','tech_hunter','engineer']}),
('ring_left','neural_sync','Repaired Neural Interface','Reparierte Neuralschnittstelle','ring','tiny salvaged neural interface with blue fibers and exposed joints',{'classes':['engineer','mechanic','tech_hunter','combat_medic']}),
('ring_right','impact_brace','Industrial Impact Brace','Industrie-Impulsstütze','ring','mechanical articulated joint interface with worn metal surface',{'classes':['mutant_brawler','marauder','sentinel']}),
('ring_right','biotic_catalyst','Biotic Protective Module','Biotisches Schutzmodul','ring','compact bio-organic interface with preserved flexible tissue in sealed case',{'classes':['biohazard_specialist','combat_medic','chemist']}),
('amulet','medical_reservoir','Medical Support Reservoir','Medizinischer Hilfsbehälter','amulet','sealed translucent fictional medical resource container with neutral label-free panel',{'classes':['combat_medic','chemist','biohazard_specialist']}),
('amulet','radiation_loop','Radiation Protection Loop','Strahlenschutzschleife','amulet','small wearable environmental monitoring device with original metal case',{}),
('off_hand','salvage_panel','Salvaged Protective Panel','Geborgene Schutzplatte','shield','small forearm protective panel assembled from weathered metal',{}),
('body_armor','bastion_uniform','Iron Bastion Protective Coat','Eisenbastion-Schutzmantel','medium_armor','repaired olive and rust-orange protective faction coat with original emblem',{'group:affiliation':['iron_bastion']}),
('main_hand','vault_relic','Vaultkeeper Archive Relic','Vaultkeeper-Archivrelikt','staff','intact ancient environmental sensor artifact with clean geometric casing',{'classes':['tech_hunter','engineer','scavenger','survivalist']}),
('body_armor','spore_shell','Sporebound Shell','Sporengebundene Hülle','robe','dark organically textured adaptive protective shell with fungal patterns',{'factions':['sporebound']}),
('footwear','allterrain_treads','All-Terrain Treads','Geländestiefel','boots','sturdy repaired boots with scuffed soles and muted olive patches',{'classes':['scout','outrider','wasteland_ranger','survivalist']}),
('head','synthetic_visor','Synthetic Sensor Visor','Synthetisches Sensorvisier','hood','compact optical visor with segmented mechanical lens and weathered joints',{'factions':['synthetics']}),
]
for slot,bid,n,de,cat,vis,req in EXTRA:g['bases'][slot].append(dict(id=bid,name=tr(n,de),category=cat,visual=vis,**({'requirements':req} if req else {})))
front=['marauder','mutant_brawler','sentinel','survivor','survivalist','gunslinger','heavy_gunner','field_commander','scavenger','wasteland_ranger','outrider']
tech=['engineer','mechanic','tech_hunter','chemist','biohazard_specialist','combat_medic','scavenger','survivalist','scout','saboteur','field_commander','survivor']
light=['scout','wasteland_ranger','survivor','scavenger','gunslinger','saboteur','outrider','beast_handler','survivalist','combat_medic']
for cid,req in [('sword',front+light),('greatsword',front),('dagger',light+front),('axe',front+tech),('greataxe',front),('mace',front+tech),('warhammer',front),('spear',front+light),('halberd',front+light),('bow',front+light),('crossbow',front+tech),('staff',tech+light),('wand',front+light),('focus',tech+light),('fist',front+light),('shield',front+tech),('medium_armor',front+light+tech),('heavy_armor',front+tech),('robe',tech+light),('totem',tech+light),('grimoire',tech+light),('trident',front+tech+light)]:
 g['categories'][cid].setdefault('requirements',{})['classes']=list(dict.fromkeys(req))
 if 'slot_requirements' in g['categories'][cid]:g['categories'][cid]['slot_requirements']['off_hand']={'classes':list(dict.fromkeys(req))}
g['categories']['credential']=dict(g['categories']['ring'],id='credential',name=tr('Faction Credentials','Fraktionskennungen'),description=tr('Individual community identity credential.','Individuelle Gemeinschaftskennung.'),icon_prompt='Centered weathered original emblem credential on neutral medium gray',prompt='Single original geometric faction credential, centered on neutral gray',sets=[k for k in g['sets'] if not k.startswith('power_')])
for pid,(nm,de) in zip(POLIDS,POL):g['bases']['ring_left'].append(dict(id='badge_'+pid,name=tr(nm+' Credential',de+'-Kennung'),category='credential',visual='fictional original insignia of '+nm+' on compact worn credential chip',requirements={'group:affiliation':[pid]}))
for slot,bid,n,de,cat,vis,req in EXTRA:
 if not req:continue
 base=next(x for x in g['bases'][slot] if x['id']==bid)
 special='special_'+bid
 g['categories'][special]=dict(g['categories'][cat],id=special,name=tr(n+' Specialty',de+'-Spezialität'),sets=[k for k in g['sets'] if not k.startswith('power_') or k=='power_iron_bastion' and bid=='bastion_uniform'])
 base['category']=special
# All political gear set/category combinations must admit a recruit.
organization_members={m['id']:m for d in groups if d['id']=='affiliation' for m in d['members']}
for cat in g['categories'].values():
 if 'sets' in cat:continue
 allowed=set(cat.get('requirements',{}).get('classes',CIDS))
 cat['sets']=[k for k in g['sets'] if not k.startswith('power_') or allowed&set(organization_members[k.removeprefix('power_')].get('classes',CIDS))]
g['material_definitions']=[dict(id=mid,name=tr(name,de),description=tr(f'{name}, a specialized resource recovered from missions, salvage and community production.',f'{de}, eine Ressource aus Missionen, Bergung und Gemeinschaftsproduktion.'),icon_prompt=f'One centered specimen of {name}, rugged post-apocalyptic material icon, neutral medium gray, no text') for mid,name,de in MAT]
g['workshop_materials']={'components':'scrap','alloy':'rare_alloys','cores':'energy_cells'}
g['workshop_extra']={'salvage':{'metal':1,'components':1},'upgrade':{'electronics':1},'reroll':{'components':1}}
# Combat salvage provides all twelve foundational resources at bounded odds.
g['prefix']=[tr(n,d) for n,d in [('Scrap','Schrott'),('Repaired','Repariert'),('Refurbished','Aufbereitet'),('Reinforced','Verstärkt'),('Prototype','Prototyp'),('Old-World','Altwelt')]]
g['boss_sets']={x['id']:x['set_id'] for x in bosses};g['raid_sets']={x['id']:x['set_id'] for x in raids};g['tower_set']='last_frontier_set';g['bounty_set']='wasteland_warrant_set';unique_requirements(g);w('gear_rules',g)
eq=remap(src('equipment'),MERGE)
for x in eq:
 bid=x['id'].removeprefix('catalog_'+x['slot']+'_')
 if bid in base_map:x['name']=base_map[bid][0]
for i,(slot,bid,n,de,cat,vis,req) in enumerate(EXTRA):
 cat=next(x['category'] for x in g['bases'][slot] if x['id']==bid)
 eq.append(dict(id='catalog_'+slot+'_'+bid,name=n,slot=slot,category=cat,bonuses={'attack':2,'accuracy':.006} if slot=='main_hand' else {'defense':2,'status_resistance':.006},cost=15+2*i,rank=min(5,2+i//3),**({'requirements':req} if req else {})))
w('equipment',eq)
craft=remap(src('crafting'),MERGE)
STA=rows('''Salvage Fabricator|Bergungsfertiger
Protective Fabric Bench|Schutzgewebe-Werkbank
Scrap Workshop|Schrottwerkstatt
Field Medical Lab|Feldmedizinlabor
Electronics Bench|Elektronikwerkbank
Sensor Calibration Bench|Sensorkalibrierwerkbank''')
for (k,x),(n,de) in zip(craft['stations'].items(),STA):
 x.update(name=tr(n,de),description=tr(f'{n}: modular equipment workstation in the Salvage Workshop.',f'{de}: modulare Fertigungsstation in der Bergungswerkstatt.'),icon_prompt=f'Centered clean rugged workshop icon of {n}, neutral gray',background_prompt=f'Wide empty reclaimed industrial workshop containing a {n}, warm practical lighting')
CG=rows('''Metal Fabrication|Metallfertigung
Protective Fabrication|Schutzgewebefertigung
Leather Repair|Lederreparatur
Device Fabrication|Gerätefertigung
Biotechnology|Biotechnologie
Sensor Calibration|Sensorkalibrierung
Equipment Modification|Ausrüstungsmodifikation
Electronics Recovery|Elektronikbergung''')
for (k,x),(n,de) in zip(craft['categories'].items(),CG):x.update(name=tr(n,de),description=tr(f'{n}, a specialized salvage discipline.',f'{de}, ein Fachgebiet der Bergungswerkstatt.'),icon_prompt=f'Centered {n} workstation emblem, neutral gray')
materials={x['id']:x['name'] for x in g['material_definitions']};tiers=[('Basic','Basis'),('Repaired','Repariert'),('Advanced','Fortgeschritten'),('Prototype','Prototyp')]
recipe_groups=[('Equipment Assembly','Ausrüstungsmontage'),('Armor Assembly','Panzerungsmontage'),('Protective Suit','Schutzanzug'),('Leather Vest','Lederweste'),('Survey Device','Vermessungsgerät'),('Implant Fabrication','Implantatfertigung'),('Interface Module','Schnittstellenmodul')]
for k,x in craft['recipes'].items():
 m=re.fullmatch(r'craft_(\d+)_(\d+)',k)
 if m:
  group,tier=map(int,m.groups());n=f'{tiers[tier][0]} {recipe_groups[group][0]}';de=f'{tiers[tier][1]}: {recipe_groups[group][1]}'
  if group in [5,6]:x['result']['base_ids'].extend([f'{sl}:{bid}' for sl,bid,*_ in EXTRA if sl in (['ring_left','ring_right'] if group==5 else ['amulet','off_hand'])])
 elif x['result'].get('kind')=='material':
  mid=x['result'].get('material_id') or next(iter(x['result'].get('materials',{})),None)
  if not mid:mid=k.removeprefix('craft_').removeprefix('inscribe_')
  n='Fabricate '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 elif k=='forge_steel_sword':n,de='Assemble Sanctuary Scrap Blade','Zuflucht-Schrottklinge fertigen'
 elif k=='weave_apprentice_cloak':n,de='Repair Dustwalker Mantle','Dustwalker-Mantel reparieren'
 else:mid=k.removeprefix('craft_').removeprefix('inscribe_');n='Fabricate '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 x.update(name=tr(n,de),description=tr(f'{n}: workshop equipment fabrication using recovered resources.',f'{de}: Ausrüstungsfertigung mit geborgenen Ressourcen.'),icon_prompt=f'Centered original rugged workshop emblem depicting {n}, uniform medium gray')
for k,x in craft['components'].items():
 n=materials[k];x.update(name=n,description=tr(f'{n}: socket module providing bounded equipment adjustments.',f'{DE[n]}: Sockelmodul für begrenzte Ausrüstungsverbesserungen.'),icon_prompt=f'One centered {n}, modular recovered component, neutral gray')
for k,x in craft['socket_types'].items():
 n,de={'gem':('Optic Socket','Optiksockel'),'rune':('Circuit Socket','Schaltkreissockel'),'essence':('Module Socket','Modulsockel')}[k];x.update(name=tr(n,de),description=tr(f'A removable socket for compatible {n.lower()} components.',f'Entnehmbarer Sockel für passende {de.lower()}-Komponenten.'),icon_prompt=f'Centered rugged workshop schematic of {n}, neutral gray')
ENCH=rows('''Thermal Coating|Wärmebeschichtung
Chemical Insulation|Chemische Isolierung
Optic Calibration|Optikkalibrierung
Bioactive Module|Bioaktives Modul
Protection Tuning|Schutzabstimmung
Reinforced Frame|Verstärkter Rahmen
Adaptive Weave|Adaptivgewebe
Environmental Insulation|Umgebungsisolierung
Energy Conduit|Energiekanal
Medical Support Module|Medizinisches Hilfsmodul''')
for (k,x),(n,de) in zip(craft['enchantments'].items(),ENCH):
 x.update(name=tr(n,de),description=tr(f'{n}: compatible equipment modification with bounded effects.',f'{de}: kompatible Ausrüstungsmodifikation mit begrenzten Effekten.'),icon_prompt=f'One centered original rugged icon of {n}, neutral gray')
# Ensure all 12 resources earnable without requiring settlement investment.
for idx,rec in enumerate(craft['combat_materials']):
 for k,v in {'water':2,'food':2,'fuel':1,'scrap':4,'metal':3,'components':2,'medical_supplies':1}.items():rec['weights'].setdefault(k,v)
 if idx>=1:
  for k,v in {'electronics':2,'research_data':2,'biomass':1,'rare_alloys':1,'energy_cells':1}.items():rec['weights'].setdefault(k,v)
unique_requirements(craft);w('crafting',craft)
world=remap(src('world_rules'),MERGE);world['default_scene']='settlement_gate'
for x,(n,de) in zip(world['boss_tiers'].values(),[('Local Threat','Lokale Bedrohung'),('Elite Threat','Elitebedrohung'),('Extinction Threat','Auslöschungsbedrohung')]):x['label']=tr(n,de)
MODN=rows('''Reinforced Scrap Armor|Verstärkte Schrottausrüstung
Improvised Guard|Improvisierter Schutz
Alert Response|Wachsame Reaktion
Resource Pressure|Ressourcendruck
Survivor Coordination|Überlebendenkoordination
Resource Interference|Ressourcenstörung
Emergency Barrier|Notfallbarriere
Difficult Terrain|Schwieriges Gelände
Toxic Haze|Giftnebel
Exposed Defenses|Offener Schutz''')
for x,(n,de) in zip(world['raid_modifiers'].values(),MODN):x['name']=tr(n,de)
world['tower']['set_name']=g['sets'][g['tower_set']]['name']
for i,band in enumerate(world['tower']['bands']):
 sid=['settlement_gate','dust_road','abandoned_metro','spore_grove','ruined_factory','helix_lab','machine_factory','last_frontier'][i]
 n=SCENES[sid];de=DE[n];band[:2]=[tr(n+' Trial',de+'-Prüfung'),tr(f'Cross {n} in a series of progressively harder survivor encounters.',f'Durchquere {de} in zunehmend schwierigeren Überlebenden-Begegnungen.')];band[-1]=sid
world['tower']['compositions']=[['sentinel','gunslinger','combat_medic','field_commander','engineer'],['mechanic','beast_handler','saboteur','chemist'],['mutant_brawler','biohazard_specialist','marauder','tech_hunter','survivalist'],['heavy_gunner','wasteland_ranger','sentinel','scout','combat_medic'],['survivor','scavenger','outrider','wasteland_ranger']]
world['bounty'].update(set_name=g['sets'][g['bounty_set']]['name'],adjectives=['Dust','Iron','Rust','Black','Frontier','Silent','Hollow','Ash'],nouns=['Scouts','Survivors','Wardens','Envoys','Surveyors','Couriers','Guardians','Seekers'],backgrounds=[a[0] for a in SC[:20]],lead_classes=['sentinel','marauder','wasteland_ranger','tech_hunter','field_commander'])
for x,(n,de,desc,dd) in zip(world['bounty']['tiers'].values(),[
 ('Survival Warrant','Überlebensauftrag','Challenge a local group disputing access to a recovered record.','Fordere eine lokale Gruppe heraus, die den Archivzugang beansprucht.'),
 ('Frontier Warrant','Grenzauftrag','Challenge a coordinated crew with experienced survivors.','Fordere eine koordinierte Crew mit erfahrenen Überlebenden heraus.'),
 ('Legendary Warrant','Legendärer Auftrag','Overcome a renowned coalition competing for rare archived records.','Überwinde eine berühmte Koalition im Wettstreit um seltene Archivaufzeichnungen.')]):x.update(label=tr(n,de),description=tr(desc,dd))
# Twelve different convoy route types, resource-specific rewards, one starter
# vehicle route and later settlement communications requirements.
EX=rows('''ruin_exploration|Ruin Exploration|Ruinenerkundung|overgrown_city|Survey abandoned structures and return civic archive fragments.|Vermesse verlassene Strukturen und bringe Stadtarchivfragmente zurück.|900|1|1|1|driver|1|1|.98|abandoned_camp,technology,survivors|scrap,metal,components
supply_run|Supply Run|Vorratsfahrt|market|Help independent settlements exchange essential supplies.|Hilf unabhängigen Siedlungen beim Austausch lebenswichtiger Vorräte.|2700|1|5|2|driver,quartermaster|1|1|.96|survivors,abandoned_camp,dust_storm|food,water,fuel
salvage_operation|Salvage Operation|Bergungsoperation|scrapyard|Recover usable materials from sorted industrial salvage.|Birg brauchbare Materialien aus sortiertem Industrieschrott.|7200|2|15|2|driver,mechanic|2|1|.94|technology,vehicle_damage,abandoned_camp|scrap,metal,components,electronics
medical_recovery|Medical Recovery|Medizinische Bergung|overgrown_hospital|Recover preserved medical records and sealed supplies.|Birg erhaltene medizinische Aufzeichnungen und versiegelte Vorräte.|10800|2|20|2|driver,medic|3|1|.93|survivors,abandoned_camp,biological|medical_supplies,water,food
research_expedition|Research Expedition|Forschungsexpedition|helix_lab|Catalog samples and intact records with independent researchers.|Katalogisiere Proben und intakte Aufzeichnungen mit unabhängigen Forschern.|14400|3|25|3|driver,researcher|4|2|.91|technology,biological,underground_ruins|research_data,biomass,electronics
underground_exploration|Underground Exploration|Untergrunderkundung|underground_city|Document old tunnels and recover archived supplies.|Dokumentiere alte Tunnel und birg archivierte Vorräte.|21600|3|30|3|driver,scout|5|2|.90|underground_ruins,abandoned_camp,vehicle_damage|scrap,components,rare_alloys
abandoned_city_survey|Abandoned City Survey|Stadtruinenvermessung|overgrown_city|Record surviving community infrastructure and material inventories.|Erfasse erhaltene Gemeinschaftsinfrastruktur und Materialbestände.|28800|3|38|3|driver,scout,researcher|6|2|.90|survivors,technology,biological|research_data,components,electronics
convoy_escort|Convoy Escort|Konvoibegleitung|dust_road|Support a peaceful supply convoy linking independent settlements.|Unterstütze einen friedlichen Versorgungskonvoi unabhängiger Siedlungen.|43200|4|45|3|driver,quartermaster,commander|8|3|.89|survivors,dust_storm,vehicle_damage|fuel,food,water,metal
technology_recovery|Technology Recovery|Technologiebergung|lost_data_center|Recover independent technical archives from a preserved old-world depot.|Birg unabhängige technische Archive aus einem alten Weltdepot.|64800|4|50|3|driver,mechanic,researcher|10|3|.88|technology,underground_ruins,vehicle_damage|research_data,rare_alloys,electronics,energy_cells
rescue_mission|Rescue Mission|Rettungsmission|flooded_city|Assist isolated survivors in returning to a safe community.|Hilf isolierten Überlebenden bei der Rückkehr in eine sichere Gemeinschaft.|32400|3|35|3|driver,medic,scout|6|2|.92|survivors,vehicle_damage,abandoned_camp|food,water,medical_supplies
settlement_contact|Settlement Contact|Siedlungskontakt|snowy_ridge|Exchange records with a remote settlement beyond the ridge.|Tausche Aufzeichnungen mit einer entlegenen Siedlung jenseits des Bergrückens aus.|3600|1|8|2|driver,commander|1|1|.97|survivors,abandoned_camp,dust_storm|food,water,components
contaminated_zone_survey|Contaminated Zone Survey|Kontaminationszonenvermessung|contaminated_complex|Study an altered environment from a safe research protocol and recover sealed samples.|Untersuche eine veränderte Umwelt im Rahmen eines sicheren fiktiven Forschungseinsatzes und birg versiegelte Proben.|86400|4|55|3|driver,researcher,medic|12|4|.86|biological,technology,dust_storm,vehicle_damage|biomass,research_data,rare_alloys,medical_supplies''')
world['expeditions']=[]
for i,(eid,n,de,sid,desc,dd,secs,rank,level,size,required,vlevel,qual,chance,events,mats) in enumerate(EX):
 rank=int(rank);level=int(level);size=int(size);seconds=int(secs)
 # Scale rewards from actual difficulty instead of index to prevent short
 # introductory routes from inheriting late expedition rewards.
 reward=dict(promotion=max(3,round(seconds/3600*3+level/3)),training=max(5,round(seconds/3600*4+level/2)),materials={k:max(2,round(seconds/3600*2+level/3)) for k in mats.split(',')},tokens={'standard':1} if rank>=2 else {})
 if rank>=3:reward['tokens']['elite']=1
 if rank>=4 and seconds>=64800:reward['tokens']['rare']=1
 r=dict(id=eid,name=tr(n,de),description=tr(desc,dd),background=sid,kind=eid,seconds=seconds,rank=rank,level=level,size=size,reward=reward,vehicle=dict(required_roles=required.split(','),min_vehicle_level=int(vlevel),min_quality=int(qual),success_chance=float(chance),xp=round(30+level*4),member_xp=round(20+level*3),events=events.split(',')))
 if eid=='ruin_exploration':r.pop('vehicle')
 if eid in ('technology_recovery','contaminated_zone_survey'):r['settlement_requirement']={'building':'communications_tower','level':2 if eid=='technology_recovery' else 3}
 world['expeditions'].append(r)
# Vehicle properties and upgrades are abstract expedition stats, not vehicle combat.
V=rows('''wasteland_buggy|Wasteland Buggy|Ödlandbuggy|A small repaired open transport suited to local salvage runs.|Ein kleiner reparierter offener Transport für lokale Bergungsfahrten.|Single complete fictional civilian wasteland buggy with patched panels, rugged tires, open cabin and dusty road, grounded side view|1|1|0|0|30|70|78|22|3|15
motorbike|Motorbike|Motorrad|A compact fast transport for a single scout and partner.|Ein kompakter schneller Transport für zwei Kundschafter.|Single complete rugged fictional motorbike with worn paint, salvaged luggage and muted color, no rider|2|2|15|10|25|86|89|14|2|10
reinforced_pickup|Reinforced Pickup|Verstärkter Pickup|A versatile repaired transport with useful cargo capacity.|Ein vielseitiger reparierter Transport mit gutem Laderaum.|Single complete refurbished pickup with practical protective panels, weathered gray steel body and empty cargo bed|2|3|25|16|45|66|70|45|4|22
armored_transport|Armored Transport|Gepanzerter Transport|A heavy protected personnel transport for risky expeditions.|Ein schwerer geschützter Personentransporter für riskante Expeditionen.|Single complete fictional civilian armored carrier with repaired protective panels and enclosed passenger cabin, no weapon focus|3|5|55|25|70|51|54|45|5|38
scavenger_truck|Scavenger Truck|Bergungslastwagen|A spacious salvage vehicle with a large recovered-material hold.|Ein geräumiges Bergungsfahrzeug mit großem Materialladeraum.|Single complete weathered salvage truck with modular cargo bed and tidy repaired storage bins|3|7|67|31|65|57|51|75|5|30
mobile_workshop|Mobile Workshop|Mobile Werkstatt|A workshop vehicle with extra cargo organization for mechanical tasks.|Ein Werkstattfahrzeug mit zusätzlicher Frachtorganisation für mechanische Aufgaben.|Single complete boxy fictional mobile workshop on wheels, weathered panels and small closed equipment hatches|3|8|90|45|72|47|47|82|6|34
research_vehicle|Research Vehicle|Forschungsfahrzeug|An enclosed survey carrier for demanding environmental expeditions.|Ein geschlossener Vermessungstransporter für anspruchsvolle Umweltexpeditionen.|Single complete civilian research vehicle with reinforced weathered housing, observation windows and sealed modular sensor panels|4|10|115|52|79|62|64|70|6|40
heavy_convoy_truck|Heavy Convoy Truck|Schwerer Konvoi-Lkw|A large transport with exceptional cargo capacity and protected crew space.|Ein großer Transport mit außergewöhnlicher Frachtkapazität und geschütztem Teamraum.|Single complete heavy civilian convoy truck with battered steel exterior, protected cabin and spacious sealed cargo hold|5|13|165|75|91|45|43|96|7|52
all_terrain_scout|All-Terrain Scout|Geländekundschafter|A rugged agile vehicle for rough geographic environments.|Ein robustes wendiges Fahrzeug für schwieriges Gelände.|Single complete original all-terrain civilian survey rover with sturdy broad tires, repaired body and practical windows|4|12|145|60|70|79|85|50|5|36
command_vehicle|Mobile Command Vehicle|Mobiles Kommandofahrzeug|A mature convoy carrier coordinating larger independent missions.|Ein ausgereifter Konvoitransporter zur Koordination größerer unabhängiger Missionen.|Single complete large civilian mobile command vehicle with original reclaimed modular enclosure, subtle amber status lights and broad panoramic windows|6|18|220|95|94|58|57|88|9|62''')
vehicles=[]
for tid,n,de,desc,dd,visual,quality,lvl,cost,mats,hull,speed,maneuver,cargo,crew,arm in V:
 tr(n,de);tr(desc,dd);level=int(lvl);cost=int(cost);mats=int(mats)
 vehicles.append(dict(id=tid,name=n,description=desc,portrait_prompt=visual,quality=int(quality),min_level=level,cost={'promotion':cost,'materials':{'scrap':mats,'metal':mats//2,'components':mats//3,'fuel':mats//4,'electronics':mats//8}},stats=dict(durability=int(hull),speed=int(speed),maneuver=int(maneuver),cargo=int(cargo),crew=int(crew),armament=int(arm))))
SLOTS=rows('''frame|Protective Frame|Schutzrahmen
drive|Drive Unit|Antriebseinheit
tires|Terrain Support|Geländeausrüstung
sensors|Sensor Array|Sensorarray
cargo|Cargo Module|Frachtmodul
tools|Workshop Tools|Werkstattausrüstung
protection|Protective Measures|Schutzmaßnahmen
fuel_system|Fuel Storage|Treibstofflager''')
parts=[]
PART=rows('''scrap_frame|Scrap Frame|Schrottrahmen|frame|1|durability:8|Repaired protective frame.|Reparierter Schutzrahmen.
alloy_frame|Alloy Frame|Legierungsrahmen|frame|7|durability:18|Reinforced recovered metal frame.|Verstärkter geborgener Metallrahmen.
repaired_drive|Repaired Drive Unit|Reparierter Antrieb|drive|1|speed:7,maneuver:3|Practical recovered transport component.|Praktische geborgene Transportkomponente.
efficient_drive|Efficient Drive Unit|Effizienter Antrieb|drive|8|speed:14,maneuver:10|Advanced abstract transport upgrade.|Fortgeschrittene abstrakte Transportverbesserung.
terrain_tires|Terrain Tires|Geländereifen|tires|2|maneuver:9|Repaired rugged terrain support.|Reparierte robuste Geländeausrüstung.
terrain_module|Terrain Module|Geländemodul|tires|10|maneuver:17,speed:5|Rare upgraded terrain-support unit.|Seltenes verstärktes Geländemodul.
survey_array|Survey Array|Vermessungsarray|sensors|2|maneuver:5,speed:5|Repaired independent survey sensor suite.|Reparierter unabhängiger Vermessungssensor.
research_array|Research Array|Forschungsarray|sensors|9|maneuver:13,speed:8|Advanced preserved research module.|Fortgeschrittenes erhaltenes Forschungsmodul.
storage_crate|Storage Crates|Lagerkisten|cargo|1|cargo:9|Modular storage containers.|Modulare Lagerkisten.
protected_hold|Protected Hold|Geschützter Frachtraum|cargo|9|cargo:20|Spacious enclosed resource storage.|Geräumige geschlossene Ressourcenlagerung.
repair_case|Repair Case|Reparaturkoffer|tools|2|durability:8|A bounded workshop support upgrade.|Begrenzte Werkstattverbesserung.
advanced_workbench|Advanced Workbench|Fortgeschrittene Werkbank|tools|10|durability:14,cargo:4|Mobile recovery workshop support.|Mobile Bergungswerkstatt-Unterstützung.
weather_guard|Weather Guard|Wetterschutz|protection|2|durability:8,armament:4|Practical protective fittings.|Praktische Schutzbeschläge.
environmental_guard|Environmental Guard|Umweltschutzmodul|protection|11|durability:19,armament:6|Fictional protective environment rating.|Fiktive Umweltschutzwertung.
fuel_canisters|Fuel Storage Module|Treibstofflagermodul|fuel_system|1|speed:5,cargo:4|Abstract extended carrying capacity for supplies.|Abstrakt erweiterte Vorratskapazität.
reserve_cells|Reserve Energy Cells|Reserveenergiezellen|fuel_system|10|speed:13,cargo:7|Rare recovered vehicle energy support module.|Seltenes geborgenes Energiehilfsmodul.''')
for i,(pid,n,de,slot,lvl,bns,desc,dd) in enumerate(PART):
 level=int(lvl);tr(n,de);tr(desc,dd);parts.append(dict(id=pid,name=n,slot=slot,description=desc,min_level=level,cost={'promotion':5+level*3,'materials':{'scrap':3+level,'metal':2+level//2,'components':level,'fuel':level//3}},bonuses={k:int(v) for k,v in (p.split(':') for p in bns.split(','))}))
ROLES=rows('''driver|Driver|Fahrer|agility,perception|outrider,scout,wasteland_ranger|duration|.12
commander|Convoy Commander|Konvoileitung|charisma,willpower|field_commander,sentinel|success|.12
quartermaster|Quartermaster|Quartiermeister|intelligence,charisma|scavenger,survivor|materials|.12
mechanic|Mechanic|Mechaniker|strength,intelligence|mechanic,engineer|event|.11
medic|Medic|Mediziner|intelligence,willpower|combat_medic,chemist|success|.10
scout|Scout|Kundschafter|perception,agility|scout,wasteland_ranger,survivalist|event|.10
researcher|Researcher|Forscher|intelligence,perception|biohazard_specialist,chemist,tech_hunter|reward|.10
guard|Protection Crew|Schutzteam|strength,vitality|sentinel,marauder,mutant_brawler|success|.09
salvager|Salvager|Bergungsspezialist|dexterity,perception|scavenger,engineer,tech_hunter|materials|.10''')
EVENTS=rows('''abandoned_camp|Abandoned Camp|Verlassenes Lager|The convoy finds intact supplies in an abandoned camp.|Der Konvoi findet intakte Vorräte in einem verlassenen Lager.|bonus|.14|.15|.02|6
technology|Recovered Technology|Geborgene Technologie|A preserved old device provides a useful additional discovery.|Ein erhaltenes Altgerät liefert eine nützliche zusätzliche Entdeckung.|bonus|.16|.17|.03|5
survivors|Friendly Survivors|Freundliche Überlebende|A neutral independent group shares records and supplies.|Eine neutrale unabhängige Gruppe teilt Aufzeichnungen und Vorräte.|bonus|.12|.08|.08|7
vehicle_damage|Vehicle Trouble|Fahrzeugproblem|A mechanical problem reduces the convoy's available supplies.|Ein mechanisches Problem reduziert verfügbare Vorräte des Konvois.|hazard|-.10|-.10|-.07|4
underground_ruins|Underground Ruins|Unterirdische Ruinen|The convoy discovers previously unrecorded underground structures.|Der Konvoi entdeckt bislang nicht erfasste unterirdische Strukturen.|bonus|.18|.12|.02|4
biological|Unusual Lifeforms|Ungewöhnliche Lebensformen|A novel altered ecosystem offers additional research observations.|Ein neuartiges verändertes Ökosystem liefert zusätzliche Forschungsbeobachtungen.|neutral|.06|.11|-.02|5
dust_storm|Sudden Dust Storm|Plötzlicher Staubsturm|A sudden weather event limits the convoy's progress.|Ein plötzliches Wetterereignis begrenzt den Fortschritt des Konvois.|hazard|-.10|-.08|-.09|5''')
world['expedition_vehicles']=dict(enabled=True,name=tr('Convoy Vehicles','Konvoifahrzeuge'),singular=tr('Vehicle','Fahrzeug'),starter_type='wasteland_buggy',max_level=30,max_owned=10,stats_labels={k:tr(n,d) for k,n,d in [('durability','Frame Integrity','Rahmenstabilität'),('speed','Speed','Geschwindigkeit'),('maneuver','Mobility','Mobilität'),('cargo','Cargo Capacity','Ladekapazität'),('crew','Crew Capacity','Teamkapazität'),('armament','Protection Rating','Schutzwertung')]},types=vehicles,slots=[{'id':i,'name':tr(n,d)} for i,n,d in SLOTS],equipment=parts,roles=[dict(id=i,name=tr(n,d),attributes=a.split(','),classes=c.split(','),benefit=b,weight=float(wt)) for i,n,d,a,c,b,wt in ROLES],events=[dict(id=i,name=tr(n,d),description=tr(desc,dd),kind=kind,reward_bonus=float(r),material_bonus=float(m),success_bonus=float(s),weight=float(wt)) for i,n,d,desc,dd,kind,r,m,s,wt in EVENTS])
world['relationships']['training_routes']=['research_expedition','settlement_contact']
world['relationships']['labels']={'Acquaintances':tr('Settlement Acquaintances','Siedlungsbekannte'),'Friends':tr('Trusted Survivors','Vertraute Überlebende'),'Rivals':tr('Community Rivals','Gemeinschaftsrivalen'),'Teammates':tr('Expedition Team','Expeditionsteam')}
ctx=rows('''Shared Expedition|Gemeinsame Expedition
Shared Settlement Accord|Gemeinsames Siedlungsabkommen
Friends|Freunde
Rivals|Rivalen
Mentor and Trainee|Mentor und Lehrling
Shared Research|Gemeinsame Forschung
Shared Settlement|Gemeinsame Siedlung
Fellow Explorers|Forschungsgefährten''')
for x,(n,de) in zip(world['relationships']['contexts'],ctx):x['name']=tr(n,de)
world['challenges'].update(limited_name=tr('Restricted Survival Trial','Beschränkte Überlebensprüfung'),limited_description=tr('Win an exhibition with no recruit above four stars.','Gewinne einen Kampf ohne Rekruten über vier Sternen.'),allegiance_name=tr('United Survivors','Vereinte Überlebende'),allegiance_description=tr('Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der ausgewählten Spezies ein.'))
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['limited'],[
 ('Greenhorn Trial','Anfängerprüfung','Win without recruits above four stars.','Gewinne ohne Rekruten über vier Sternen.'),
 ('Emergency Drill','Notfallübung','Complete a combat simulation without Combat Medics.','Bestehe eine Simulation ohne Kampfsanitäter.'),
 ('Light Force','Leichtstreitkraft','Win without using heavy armor.','Gewinne ohne schwere Panzerung.'),
 ('Technical Support','Technische Unterstützung','Include one Mechanic.','Setze einen Mechaniker ein.')]):x.update(name=tr(n,de),description=tr(desc,dd))
world['challenges']['weekly']['rotations']['limited'][1]['restriction']['excluded_classes']=['combat_medic']
world['challenges']['weekly']['rotations']['limited'][3]['restriction']['required_classes']=['mechanic']
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['allegiance'],[
 ('Shared Heritage','Gemeinsames Erbe','Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der gewählten Spezies ein.'),
 ('Species Specialist','Speziesspezialist','All recruits belong to the featured species.','Alle Rekruten gehören der gewählten Spezies an.'),
 ('United Communities','Vereinte Gemeinschaften','Include at least three different species.','Setze mindestens drei verschiedene Spezies ein.')]):x.update(name=tr(n,de),description=tr(desc,dd))
# Scene conditions are exclusively supplied through the v1.7 hazard config
# for Ashes, avoiding duplicate legacy opening status applications.
world['scene_conditions']={}
world['quests']['rotation_salt']='ashes-of-humanity-survival'
METRIC={'wins':('Rewarded victories','Belohnte Siege'),'arena':('Survival Arena victories','Überlebensarena-Siege'),'campaign':('Wasteland Chronicles victories','Siege in den Ödlandchroniken'),'kills':('Enemies defeated in rewarded victories','Besiegte Gegner bei belohnten Siegen'),'damage':('Team damage in rewarded victories','Teamschaden bei belohnten Siegen'),'uses':('Ability activations in rewarded victories','Fähigkeitseinsätze bei belohnten Siegen'),'loot':('Combat loot items recovered','Geborgene Beutegegenstände'),'survival':('Survival victories','Überlebenssiege'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Restricted Zone victories','Siege in Sperrzonen'),'raid':('Extinction Threat victories','Siege gegen Auslöschungsbedrohungen'),'tower':('Last Frontier first clears','Erstabschlüsse der letzten Grenze')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,de=METRIC[q['metric']];q.update(name=tr('Survival Order: '+n,'Überlebensauftrag: '+de),label=tr(n,de))
ACH=rows('''First Survivor|Erster Überlebender
Growing Refuge|Wachsende Zuflucht
Full Registry|Volles Register
Sanctuary Defenders|Zufluchtverteidiger
Legendary Survivors|Legendäre Überlebende
Mythic Survivor|Mythischer Überlebender
Mixed Disciplines|Gemischte Fachrichtungen
Every Discipline|Alle Fachrichtungen
Survivor Recruitment|Überlebendenrekrutierung
Faces of the Wasteland|Gesichter des Ödlands
First Response|Erster Einsatz
Battle Veteran|Kampfveteran
Acclaimed Community|Angesehene Gemeinschaft
Legends of Survival|Überlebenslegenden
Arena Champion|Arenachampion
Unbroken Watch|Ungebrochene Wache
Frontier Force|Grenzkraft
Keeper of Life|Lebenshüter
First Shelter Solved|Erste Zuflucht gelöst
Dust Road Investigation|Staubstraßenermittlung
Across the Frontier|Über die Grenze
A World Reborn|Eine neu geborene Welt
First Restricted Zone|Erste Sperrzone
Restricted Zone Specialist|Sperrzonen-Spezialist
First Extinction Threat|Erste Auslöschungsbedrohung
Extinction Threat Master|Meister der Auslöschungsbedrohungen
Beyond the Shelter|Jenseits der Zuflucht
Frontier Traveler|Grenzreisender
The Final Frontier|Die letzte Grenze
First Salvage Run|Erste Bergungsfahrt
Seasoned Explorer|Erfahrener Forscher
The World's Paths|Pfade der Welt
First Survival Training|Erstes Überlebenstraining
Training Expert|Trainingsexperte
Rising Survivor|Aufstrebender Überlebender
Awakened Potential|Erwachtes Potenzial
Wasteland Veteran|Ödlandveteran
Master of the Sanctuary|Meister der Zuflucht
Hidden Potential|Verborgenes Potenzial
Master of Disciplines|Meister der Disziplinen
Salvage Collector|Bergungssammler
Stockpile Curator|Vorratskurator
Workshop Honor|Werkstattehre
Complete Loadout|Vollständige Ausrüstung''')
for q,(n,de) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,de)
 if q['id']=='campaign_19':q['target']=30
 if q['id']=='campaign_23':q['target']=40
 if q['id']=='boss_12':q['target']=15
 if q['id']=='raid_4':q['target']=8
 if q['id']=='classes_12':q['target']=20
# Optional v1.6 Nemesis and dynamic crisis reuse; no additional minigame.
world['nemesis']=dict(enabled=True,max_rivals=8,max_stage=5,background='dust_road',rank=1,level=1,stage_levels=3,ally_count=1,alias_prefixes=['Rust','Dust','Ash','Iron','Hollow','Black','Reed','Stone','Frost','Scar','Scrap','Riven'],alias_suffixes=['Walker','Warden','Nomad','Echo','Ranger','Trail','Forge','Scout','Shade','Road','Sentinel','Keeper'],reward={'promotion':15,'training':20,'xp':70,'materials':{'scrap':4,'metal':1,'food':1},'tokens':{}},portrait_hint='One original adult grounded wasteland rival with independently assigned anatomy, practical repaired clothing and faction insignia, cinematic realistic post-collapse illustration, visible face where appropriate, no magic',story_hint='An independent wasteland rival disputing recovered knowledge or access to a shared resource, motivated by a personal conviction or competing loyalty rather than species prejudice.')
CR=rows('''refuge_dispute|Refuge Dispute|Zufluchtsstreit|Independent groups dispute access to the first settlement's shared records and resources.|Unabhängige Gruppen streiten über den Zugang zu den gemeinsamen Aufzeichnungen und Ressourcen der ersten Siedlung.|sanctuary,settlement_gate,market|sentinel,survivor,field_commander|wasteland_tyrant
convoy_interruption|Convoy Interruption|Konvoiunterbrechung|A peaceful convoy is delayed while rival road custodians contest its charter.|Ein friedlicher Konvoi wird aufgehalten, während rivalisierende Straßenhüter seine Charta anfechten.|dust_road,collapsed_highway,iron_bastion|outrider,scout,wasteland_ranger|iron_nomad
bunker_dispute|Bunker Dispute|Bunkerstreit|Abandoned archive custodians prevent independent witnesses from retrieving their records.|Verlassene Archivhüter verwehren unabhängigen Zeugen den Zugang zu ihren Aufzeichnungen.|forgotten_bunker,abandoned_metro,underground_city|sentinel,tech_hunter,survivor|forgotten_general
spore_infestation|Spore Infestation|Sporenbefall|A changing biological grove encroaches on a shared resource survey area.|Ein sich wandelnder biologischer Hain breitet sich in einem gemeinsamen Untersuchungsgebiet aus.|spore_grove,toxic_forest,overgrown_hospital|biohazard_specialist,chemist,beast_handler|spore_mother
rust_colossus_alert|Rust Colossus Alert|Rostkolossalalarm|An autonomous industrial construct disrupts independent salvage work.|Ein autonomes Industriekonstrukt stört unabhängige Bergungsarbeiten.|scrapyard,ruined_factory,machine_graveyard|mechanic,engineer,tech_hunter|rust_colossus
helix_emergency|Helix Emergency|Helix-Notfall|An evolving sealed research archive destabilizes a long abandoned facility.|Ein sich entwickelndes versiegeltes Forschungsarchiv destabilisiert eine verlassene Anlage.|helix_lab,contaminated_complex,toxic_forest|biohazard_specialist,chemist,combat_medic|helix_zero
machine_dispute|Machine Dispute|Maschinenstreit|An autonomous guardian refuses to release independent synthetic identities from its old registry.|Ein autonomer Wächter gibt unabhängige synthetische Identitäten aus seinem alten Register nicht frei.|machine_factory,machine_graveyard,lost_data_center|engineer,tech_hunter,sentinel|autonomous_guardian
radiation_survey|Radiation Survey Emergency|Strahlungsvermessungsnotfall|A large altered creature guards an area newly surveyed by independent researchers.|Ein großes verändertes Wesen bewacht ein neu vermessenes Gebiet unabhängiger Forscher.|irradiated_quarry,contaminated_complex,ash_desert|mutant_brawler,biohazard_specialist,scout|radiation_beast
archive_conflict|Archive Conflict|Archivkonflikt|A damaged autonomous registry refuses independent access to the surviving records.|Ein beschädigtes autonomes Register verweigert unabhängigen Zugang zu erhaltenen Aufzeichnungen.|lost_data_center,machine_factory,forgotten_bunker|mechanic,engineer,tech_hunter|hollow_synthetic
settlement_dispute|Settlement Dispute|Siedlungsstreit|A group disputes ownership of an old community archive and shared resource agreement.|Eine Gruppe bestreitet den Besitz an einem alten Gemeinschaftsarchiv und Ressourcenabkommen.|sanctuary,market,underground_city|marauder,field_commander,survivalist|last_overseer''')
crises=[];BMAP={b['id'].removeprefix('restricted_zone_'):b for b in bosses}
for i,(cid,n,de,desc,dd,scs,cls,bid) in enumerate(CR):
 tr(n,de);tr(desc,dd);b=BMAP[bid];rank=b['rank'];level=b['level'];stages=[];scenes=scs.split(',')
 for j,(sn,sd) in enumerate([('Investigation','Untersuchung'),('Initial Encounter','Erste Begegnung'),('Escalation','Eskalation'),('Final Confrontation','Letzte Konfrontation')]):
  sts=tr(n+': '+sn,de+': '+sd);stage_rank=max(1,rank-(1 if j<2 else 0))
  stage=dict(id=f'{cid}_stage_{j+1}',name=sts,description=tr(f'{sn}: {desc}',f'{sd}: {dd}'),scenes=[scenes[(i+j)%len(scenes)],scenes[(i+j+1)%len(scenes)]],rank=stage_rank,level=max(1,min(caps[stage_rank],100,level-(3-j)*3)),size=min(5,2+j//2),difficulty='normal' if i<5 else 'hard',round_limit=42+j*2)
  if j==3:stage.update(boss_ids=[b['id']],boss_tier='street',rank=b['rank'],level=b['level'],size=1+world['boss_tiers']['street']['minions'],scenes=[b['background']])
  else:stage['enemy_classes']=cls.split(',')
  stages.append(stage)
 crises.append(dict(id=cid,name=n,description=desc,stages=stages,reward={'promotion':18+level//5,'training':25+level//4,'xp':100+level*2,'materials':{'scrap':5+level//12,'metal':1+level//25,'energy_cells':level//45,'food':2+level//15},'tokens':{'standard':1} if rank<3 else {'elite':1}}))
crises.sort(key=lambda x:(x['stages'][-1]['rank'],x['stages'][-1]['level'],x['id']))
world['crises']=dict(enabled=True,max_active=3,max_stages=5,templates=crises)
w('world_rules',world)
prog=src('progression')
tok=rows('''Standard Distress Signal|Standard-Notsignal
Elite Distress Signal|Elite-Notsignal
Rare Distress Signal|Seltenes Notsignal
Epic Distress Signal|Episches Notsignal
Legendary Distress Signal|Legendäres Notsignal
Mythic Distress Signal|Mythisches Notsignal''')
for x,(n,de) in zip(prog['token_definitions'],tok):x['name']=tr(n,de)
prog['tier_names']=[tr(a,b) for a,b in [('Newcomer','Neuankömmling'),('Survivor','Überlebender'),('Specialist','Spezialist'),('Veteran','Veteran'),('Commander','Kommandant'),('Wasteland Legend','Ödlandlegende')]]
w('progression',prog)
fame=src('fame');fame['label']=tr('Renown','Ruhm')
for x,(n,de,desc,dd) in zip(fame['tiers'],[
 ('Unknown Survivor','Unbekannter Überlebender','An independent individual just joining the refuge.','Ein unabhängiges Individuum tritt der Zuflucht bei.'),
 ('Recognized','Anerkannt','Nearby settlements begin to remember the survivor.','Nahe Siedlungen erinnern sich an den Überlebenden.'),
 ('Wasteland Veteran','Ödlandveteran','Communities acknowledge the survivor’s work.','Gemeinschaften würdigen die Arbeit des Überlebenden.'),
 ('Settlement Envoy','Siedlungsgesandter','Independent settlements respect the survivor.','Unabhängige Siedlungen respektieren den Überlebenden.'),
 ('Legacy of Survival','Vermächtnis des Überlebens','The survivor’s name is known across the wasteland.','Der Überlebende ist im gesamten Ödland bekannt.')]):x.update(name=tr(n,de),description=tr(desc,dd))
w('fame',fame)
market=remap(src('market'),MERGE);market['supplies'].update(name=tr('Survivor Supply Crate','Überlebensvorratskiste'),description=tr('Salvaged components, medical supplies, food and energy cells.','Geborgene Komponenten, medizinische Vorräte, Nahrung und Energiezellen.'),materials={'scrap':8,'components':4,'medical_supplies':3,'food':3,'water':3,'fuel':2});w('market',market)
catalog=dict(scenes=SC_PROMPTS,token_art={x['id']:[x['name'],f'Single centered original distress transponder with {i+1} recessed signal-star motifs, weathered metal casing and neutral medium gray'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Automated Survival Marks','A compact weathered assignment credential with circular signal path'],'training':['Training Credits','One worn reclaimed data credit with geometric optic chip'],'promotion':['Survival Commendations','Single worn alloy emblem with ascending angular chevrons'],'xp':['Experience','An ascending muted yellow geometric star in a metal ring'],'faction_credits':['Faction Favor','One faded independent community credential with linked circular motifs']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Survival Orders','weathered notice board with abstract markings and lantern light'],'weekly':['Weekly Survival Orders','large faded regional map across a reclaimed planning table'],'achievements':['Legacy of Survival','settlement honors wall with weathered metallic plaques'],'login':['Daily Supplies','neatly aligned sealed salvage crates on a garage workbench']},reward_scene='sanctuary',login_description='Daily Sanctuary reward $index: one sealed reclaimed supply crate on a settlement reception table.',talent_scene='training_yard',shop_scenes={'market':'market','faction':'sanctuary'},shop_art={'market':['Underground Exchange',SC_PROMPTS['market']],'faction':['Wasteland Powers Exchange',SC_PROMPTS['sanctuary']]},generic_default='settlement_gate')
mode_layout={'guild-hall':('The Sanctuary','sanctuary'),'ludus':('Survivor Recruitment','sanctuary'),'training':('Survival Training','training_yard'),'arena':('Survival Arena','training_yard'),'survival':('Wasteland Survival','ash_desert'),'trial':('Restricted Zones','forgotten_bunker'),'championship':('Extinction Threats','machine_factory'),'tower':('The Last Frontier','last_frontier')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in mode_layout.items()}
catalog['challenge_art']={'daily-boss':['Daily Threat','ruined_factory',SC_PROMPTS['ruined_factory']],'weekly-limited':['Weekly Survival Trial','training_yard',SC_PROMPTS['training_yard']],'weekly-allegiance':['Weekly Cooperation','sanctuary',SC_PROMPTS['sanctuary']]}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='sanctuary',sceneImages={sid:'/api/modules/ashes-of-humanity/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/ashes-of-humanity/assets/preview.svg'))
# Local original vector fallback art. The silhouettes distinguish vegetation,
# snow, flooded settlements, underground rooms and ruined industrial spaces.
A=MOD/'assets';A.mkdir(parents=True,exist_ok=True)
def svg(sid,title,idx):
 r=random.Random(7419+idx*177);accent=COL[idx%len(COL)]
 if sid in ('snowy_ridge','frozen_checkpoint'):
  sky='#7a8a99';bottom='#344b60';terrain='#b1c2cd';ground='#7c97a9'
 elif sid in ('overgrown_city','overgrown_hospital','toxic_forest','spore_grove','greenhouse'):
  sky='#a6ab78';bottom='#304f45';terrain='#385547';ground='#627857'
 elif sid in ('flooded_city','ruined_port'):
  sky='#84999a';bottom='#344b55';terrain='#577177';ground='#3a6970'
 elif sid in ('dust_road','collapsed_highway','ash_desert','ghost_town','last_frontier'):
  sky='#c1ab82';bottom='#655045';terrain='#8c7561';ground='#a58c6c'
 else:
  sky='#738083';bottom='#3f3c3a';terrain='#635e53';ground='#554e48'
 if sid in ('abandoned_metro','forgotten_bunker','underground_city','lost_data_center','helix_lab','overgrown_hospital','contaminated_complex','garage','machine_factory','abandoned_station'):
  detail=f'<path d="M0 675L420 320h360l420 355Z" fill="#22292b" stroke="{accent}" stroke-opacity=".4"/>'
  for x in range(60,1190,175):
   detail+=f'<rect x="{x}" y="0" width="72" height="550" fill="{terrain}" stroke="#252b2b" stroke-width="4"/><rect x="{x+16}" y="{r.randint(160,280)}" width="40" height="10" fill="{accent}" opacity=".72"/>'
  detail+=f'<rect x="474" y="168" width="252" height="195" rx="8" fill="#2a343a" stroke="{accent}" stroke-width="4"/><path d="M600 168v195" stroke="{accent}" stroke-opacity=".65"/>'
 elif sid in ('toxic_forest','spore_grove','greenhouse'):
  detail=f'<path d="M0 675V490Q230 400 510 480T1200 480V675Z" fill="{ground}"/>'
  for x in range(60,1200,130):
   h=r.randint(115,230);detail+=f'<path d="M{x} 560Q{x-40} 460 {x+8} {560-h}" stroke="{terrain}" fill="none" stroke-width="13"/><ellipse cx="{x+8}" cy="{560-h}" rx="{r.randint(35,72)}" ry="{r.randint(23,66)}" fill="{accent}" opacity=".62"/>'
  if sid=='greenhouse':detail+='<path d="M220 570V335L420 190H780L980 335V570Z" fill="#b5c3a3" opacity=".3" stroke="#dedccc" stroke-width="9"/><path d="M420 190v380M600 190v380M780 190v380M220 335h760" stroke="#d7daca" stroke-width="4"/>'
 elif sid in ('ash_desert','dust_road','snowy_ridge','frozen_checkpoint','irradiated_quarry','last_frontier'):
  detail=f'<path d="M0 675V450L140 255l140 160L420 120l140 310 150-245 165 235 100-160L1200 445V675Z" fill="{terrain}" stroke="{accent}" stroke-opacity=".3"/><path d="M0 675V530Q240 410 540 536T1200 495V675Z" fill="{ground}"/><path d="M440 675L565 465h70l180 210Z" fill="#3c4444" stroke="{accent}" stroke-opacity=".5"/>'
 else:
  detail=''.join(f'<path d="M{x} 675 V{r.randint(150,380)} h{r.randrange(72,134)} v675" fill="{terrain}" stroke="#333f3d" stroke-opacity=".6"/><rect x="{x+15}" y="{r.randint(420,500)}" width="46" height="4" fill="{accent}" opacity=".65"/>' for x in range(-40,1200,145))
  detail+=f'<path d="M0 675L500 445H700L1200 675Z" fill="{ground}" stroke="{accent}" stroke-opacity=".3"/><path d="M120 675L540 450 M1080 675L660 450" stroke="#a9a092" opacity=".35" stroke-width="2"/>'
  if sid in ('flooded_city','ruined_port'):detail+='<path d="M0 480Q300 454 600 490T1200 475V675H0Z" fill="#477a83" opacity=".72"/><path d="M20 530q130-8 230 0M440 560q180 12 300 0M810 610q130-8 330 0" fill="none" stroke="#b3d2c1" opacity=".5" stroke-width="3"/>'
  if sid in ('sanctuary','settlement_gate','iron_bastion','market'):detail+='<g fill="#806b50" stroke="#332d29" stroke-width="4"><rect x="385" y="307" width="430" height="214" rx="4"/><rect x="525" y="350" width="150" height="170" fill="#534638"/><path d="M390 309l213-92 207 92Z"/></g>'
 grit=''.join(f'<circle cx="{r.randint(5,1195)}" cy="{r.randint(5,670)}" r="{r.choice([.6,.9,1.3,1.9])}" fill="{accent}" opacity="{r.uniform(.08,.27):.2f}"/>' for _ in range(120))
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{bottom}"/></linearGradient><radialGradient id="sun"><stop stop-color="#dfc58b"/><stop offset="1" stop-color="{sky}"/></radialGradient></defs><rect width="1200" height="675" fill="url(#sky)"/><circle cx="930" cy="180" r="118" fill="url(#sun)" opacity=".65"/>{grit}{detail}<path d="M28 105V28h78M1094 28h78v78M28 570v78h78M1094 648h78v-78" stroke="{accent}" stroke-width="2" fill="none" opacity=".7"/></svg>\n'
for i,(sid,n,d,p) in enumerate(SC):(A/(sid+'.svg')).write_text(svg(sid,n,i))
preview=svg('last_frontier','Ashes of Humanity',52).replace('</svg>','<rect x="0" y="440" width="1200" height="235" fill="#222827" opacity=".82"/><text x="600" y="518" text-anchor="middle" fill="#e1cfad" font-family="sans-serif" font-size="56" letter-spacing="7" font-weight="700">ASHES OF HUMANITY</text><text x="600" y="570" text-anchor="middle" fill="#d2a872" font-family="sans-serif" font-size="22" letter-spacing="6">THE WORLD REBORN</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="24" fill="#3a3932"/><g fill="none" stroke="#c89a64" stroke-width="5"><circle cx="128" cy="128" r="91"/><path d="M52 155l76-95 76 95M75 143v58h106v-58M107 202v-57h42v57"/><path d="M48 211h160M128 35v25M34 128h27M195 128h27"/></g><path d="M128 35l-10 20h20Z" fill="#92ab89"/></svg>')
CRESTS={
'remnants':'<path d="M48 155l80-88 80 88M74 139v59h108v-59M110 198v-47h36v47"/>',
'iron_bastion':'<path d="M65 72l63-24 63 24v72q-12 45-63 70q-51-25-63-70Z"/><path d="M91 125h74M128 91v72"/>',
'dustwalkers':'<path d="M42 145q75-30 170 0M56 178q75-30 144 0M128 56l-28 67h56Z"/>',
'harvest':'<path d="M128 205V64M128 106Q70 42 57 74q8 60 71 64M128 162q66-65 71-32q0 54-71 64M128 111q49-57 63-31q0 39-63 56"/>',
'rustborn_collective':'<path d="M93 50h70v25l25 13 22-12 25 43-22 13v27l22 12-25 43-22-12-25 13v24H93v-24l-25-13-22 12-25-43 22-12v-27l-22-13 25-43 22 12 25-13Z" transform="translate(22 17) scale(.83)"/><circle cx="128" cy="128" r="34"/>',
'helix_division':'<path d="M74 44q116 39 108 84q-8 43-108 84M182 44q-116 39-108 84q8 43 108 84M99 62h58M82 97h92M82 159h92M99 194h58"/>',
'ash_raiders':'<path d="M128 43l73 129H55ZM80 177h96M99 179v30M157 179v30"/><circle cx="128" cy="116" r="16"/>',
'forgotten':'<path d="M56 83l128 118M136 55l-44 66 40 14-13 67M199 66l-38 46"/>',
'white_lanterns':'<path d="M98 73h60l27 46-13 70H84l-13-70ZM110 73V43h36v30M128 105v54M101 132h54"/>',
'black_road_syndicate':'<path d="M60 198L105 59h46l45 139M128 68v24M128 108v24M128 149v28"/>',
'vaultkeepers':'<rect x="61" y="63" width="134" height="133" rx="13"/><circle cx="128" cy="130" r="39"/><path d="M128 91v78M89 130h78"/>',
'machine_continuum':'<circle cx="128" cy="128" r="76"/><circle cx="128" cy="128" r="42"/><path d="M52 128h152M128 52v152M74 74l108 108M182 74L74 182"/>'
}
for i,(oid,(nm,de)) in enumerate(zip(POLIDS,POL)):
 accent=COL[i%8]
 (A/('faction_'+oid+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="24" fill="#353933"/><circle cx="128" cy="128" r="101" fill="none" stroke="{accent}" stroke-width="7"/><g stroke="{accent}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none">{CRESTS[oid]}</g></svg>')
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
Highest Tower floor cleared|Höchste abgeschlossene Ebene der letzten Grenze
Expeditions completed and claimed|Abgeschlossene und abgeholte Expeditionen
Training attribute allocations|Trainings-Attributzuweisungen
Ranks gained through promotion|Durch Beförderung erreichte Ränge
Highest current recruit level|Höchste aktuelle Rekrutenstufe
Talent points spent on one recruit|Für einen Rekruten ausgegebene Talentpunkte
Highest owned gear enhancement|Höchste vorhandene Ausrüstungsaufwertung
Matching set pieces equipped on one recruit|An einem Rekruten ausgerüstete passende Set-Teile
Automated Survival Marks|Automatische Überlebensmarken
Training Credits|Trainingsguthaben
Survival Commendations|Überlebensauszeichnungen
Faction Favor|Fraktionsgunst
Daily Survival Orders|Tägliche Überlebensaufträge
Weekly Survival Orders|Wöchentliche Überlebensaufträge
Daily Supplies|Tägliche Vorräte
Wasteland Powers Exchange|Austausch der Ödlandmächte
Wasteland Survival|Überleben im Ödland
Daily Threat|Tägliche Bedrohung
Weekly Survival Trial|Wöchentliche Überlebensprüfung
Weekly Cooperation|Wöchentliche Zusammenarbeit'''):tr(n,d)
write(DATA/'de.json',DE)
print('Ashes:',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m['encounter']) for x in campaign for m in x['missions']),'encounters',len(bosses),'bosses',len(raids),'raids',len(g['sets']),'gear sets',sum(len(x) for x in g['bases'].values()),'gear bases',len(eq),'catalog gear',len(craft['recipes']),'recipes',len(SC),'scenes',len(crises),'crises',len(EX),'expeditions',len(vehicles),'vehicles')
