"""Generate Ascendant's original campaign, world modes, equipment and scenes."""
from pathlib import Path
import copy,json,re,random,sys
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'modules/legends-of-olympus';MOD=ROOT/'modules/ascendant';DATA=ROOT/'scripts/ascendant_world_data'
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
SC=rows('''operations_center|Operations Center|Operationszentrale|Modern superhero operations headquarters, panoramic city windows, geometric holographic map surfaces and clean cobalt-blue architectural panels
meridian_rooftops|Meridian Rooftops|Meridian-Dächer|Dramatic night city skyline seen from empty skyscraper rooftop, red aircraft lights, windblown rooftop banners and a golden sunset afterglow
meridian_streets|Meridian Streets|Straßen von Meridian|Wide modern metropolitan boulevard with tall original glass buildings, neon shopfront colors without readable signs, empty sidewalk and clear urban perspective
transit_station|Abandoned Transit Station|Verlassene U-Bahn-Station|Dim empty subway concourse with tiled pillars, abandoned ticket booths, cool fluorescent light and tunnel reflections
industrial_district|Industrial District|Industrieviertel|Industrial waterfront with steel gantries, brick factories, overhead pipes and amber floodlights, no figures
horizon_lab|Horizon Institute Laboratory|Horizon-Instituts-Labor|Bright state-of-the-art research laboratory, sealed specimen containers, circular glass observation room and sterile white lighting with cyan accents
chimera_facility|Chimera Research Facility|Chimera-Forschungseinrichtung|Hidden bioresearch complex with organic specimen chambers, translucent foliage, clean metal floors and eerie green light
containment_center|Psychic Containment Center|Psionisches Eindämmungszentrum|Layered octagonal observation chambers, translucent protective partitions, luminous geometric circuitry and subdued lavender light
omega_blacksite|Omega Blacksite|Omega-Geheimanlage|Enclosed high-security fictional operations installation with geometric steel doors, reinforced glass and minimalist gold lights
corporate_tower|Meridian Corporate Tower|Meridian-Konzernzentrale|Tall modern corporate meeting chamber with panoramic glass, towering sculpture, glossy black marble and cold blue daylight
underground_base|Underground Operations Base|Unterirdische Operationsbasis|Reclaimed underground operations lair, disused rail structures, abstract illuminated panels and quiet red-blue lighting
abandoned_reactor|Abandoned Reactor|Verlassener Reaktor|Empty fictional power research facility with colossal round reactor casing, blue-green luminous rings and dusty service gantries
mirror_dimension|Mirror Dimension|Spiegeldimension|Impossible fractured mirrored cityscape with suspended reflective surfaces, inverted towers, multiple horizons and clear empty combat foreground
fractured_lab|Broken Laboratory|Zerbrochenes Labor|A shattered futuristic experiment chamber where floating glass fragments and unusual overlapping light refractions form an uncanny view
temporal_plaza|Temporal Plaza|Temporalplatz|City plaza with overlapping architectural time layers, older stone facades fading into futuristic glass, luminous temporal arcs and empty foreground
orbital_station|Meridian Orbital Station|Meridian-Orbitalstation|Wide orbital station observation corridor with polished sci-fi bulkheads and blue planet rim beyond panoramic windows
orbital_detention|Orbital Detention Complex|Orbitaler Haftkomplex|Orbital facility with angular containment chambers, austere silver panels and distant isolated planetary moon beyond glass
astral_gate|Astral Gate|Astraltor|Immense circular original cosmic gateway suspended above dark rock, golden and violet star traces and radiant geometric edges
alien_world|Veyra Expanse|Veyra-Weite|Alien planet horizon with crystalline hills, deep turquoise skies, distant immense luminous flora and strange ringlike mountains
cosmic_observatory|Cosmic Observatory|Kosmisches Observatorium|Remote cosmic research terrace above a galaxy panorama, large abstract observation instruments and starfields
crimson_wastes|Crimson Wastes|Purpurwüste|Vivid alien desert with vermilion dunes, black rock ridges, distant red moons and geometric mineral outcrops
void_frontier|Void Frontier|Void-Grenze|Unfamiliar dimensional landscape, black violet fractured platforms, luminous nebulae beyond negative space and dramatic cyan rifts
ruined_city|Ruined Meridian|Zerstörtes Meridian|An evacuated fictional city landscape after a fantastical crisis, weathered broken concrete and tilted empty geometric towers, no victims
arcane_sanctuary|Arcane Sanctuary|Arkanes Heiligtum|Modern occult sanctuary within old stone and glass architecture, luminous original geometric sigils, suspended lanterns and deep purple light
volcanic_zone|Caldera Zone|Calderazone|Volcanic landscape with distant red lava streams, obsidian cliffs, ash clouds reflecting orange light and empty foreground
simulation_grid|Training Simulation|Trainingssimulation|Digital training chamber with clean turquoise grid lines, transparent geometric target holograms, pale blue virtual architecture
megathreat_arena|Megathreat Arena|Megabedrohungsarena|Wide abstract superhero training amphitheater with raised observation terraces, cyan energy barriers and dramatic angled stage lighting
underground_exchange|Underground Exchange|Untergrundbörse|Deep underground fictional exchange gallery with polished stone counters, colorful equipment silhouettes, original abstract signage
rd_lab|R&D Laboratory|Forschungslabor|Modern equipment development lab with sealed prototypes, neatly organized tools, brushed steel desks and geometric light panels
arsenal|Arsenal|Arsenal|Secure fictional equipment repository lined with modular protective suits, empty display racks, storage drawers and soft violet illumination
public_memorial|Public Memorial|Öffentliche Gedenkstätte|Quiet futuristic city memorial plaza with geometric pillars, ornamental trees, morning light and subtle civic mosaics
infinity_protocol|Infinity Protocol|Unendlichkeitsprotokoll|Monumental abstract layered platforms winding upward through a vast blue-purple cosmic horizon, luminous geometric bands and clear empty foreground''')
SCENES={i:n for i,n,d,p in SC};SC_PROMPTS={i:p for i,n,d,p in SC}
for i,n,d,p in SC:tr(n,d)
CH=[
('the_awakening','The Awakening','Das Erwachen','An inexplicable wave lights the skyline of Meridian City. Reporter Mira Vale and researcher Solenne Rook trace the first anomaly to a dormant Horizon Institute observatory; independent responders must choose whether to share their discoveries.','Eine unerklärliche Welle erhellt Meridians Skyline. Reporterin Mira Vale und Forscherin Solenne Rook verfolgen die erste Anomalie zu einem stillgelegten Observatorium des Horizon-Instituts. Unabhängige Helfer müssen entscheiden, ob sie ihre Entdeckungen teilen.',rows('''The First Signal|Das erste Signal|meridian_streets|Investigate the luminous anomaly as frightened groups contest the empty civic plaza.|Untersuche die leuchtende Anomalie, während verunsicherte Gruppen den leeren Stadtplatz beanspruchen.
Rooftop Witness|Zeuge auf dem Dach|meridian_rooftops|Protect Mira's witness interview and recover a recording of the unusual energy wave.|Schütze Miras Zeugeninterview und sichere eine Aufnahme der ungewöhnlichen Energiewelle.
The Echo Platform|Das Echo-Plateau|transit_station|Follow the recording to a disused transit platform with an inexplicable reflection.|Folge der Aufnahme zu einem stillgelegten Bahnsteig mit unerklärlicher Spiegelung.
The Quiet Laboratory|Das stille Labor|horizon_lab|Escort Dr. Rook to the abandoned experiment archive and defend the recovered record.|Begleite Dr. Rook zum verlassenen Versuchsarchiv und verteidige die geborgene Aufzeichnung.
The Glass Regent|Der Glasregent|horizon_lab|Confront a crystal-bodied sentinel who believes all witnesses must surrender their memories.|Stelle dich einem kristallenen Wächter, der alle Erinnerungen der Zeugen einfordern will.''')),
('city_of_vigilantes','City of Vigilantes','Stadt der Vigilanten','Rumors of the wave divide Meridian’s protectors. Independent Nightwatch members oppose a private security network while Elias Venn, a civic mediator, tries to keep the investigation public.','Gerüchte über die Welle spalten Meridians Beschützer. Unabhängige Nightwatch-Angehörige stehen einem privaten Sicherheitsnetz gegenüber, während der Vermittler Elias Venn die Untersuchung öffentlich halten will.',rows('''City at Dusk|Stadt in der Dämmerung|meridian_rooftops|Meet Nightwatch representatives and defend their neutral meeting site.|Triff Vertreter von Nightwatch und verteidige ihren neutralen Treffpunkt.
Below the Skyline|Unter der Skyline|underground_base|Find records of private observers operating from an abandoned underground station.|Finde Aufzeichnungen privater Beobachter in einer verlassenen unterirdischen Station.
The Corporate Mask|Die Konzernmaske|corporate_tower|Recover a registry of unusual signals before rival agents seal the tower.|Birg ein Register ungewöhnlicher Signale vor der Abriegelung des Turms.
The Neutral Ground|Der neutrale Boden|public_memorial|Protect Elias's open forum while rival superhuman alliances dispute the evidence.|Schütze Elias' offenes Forum, während rivalisierende Supermenschen-Allianzen die Beweise anfechten.
Crimson Colossus|Purpurkoloss|industrial_district|Face the powerful renegade who claims the city must submit to a single protector.|Stelle dich dem mächtigen Abtrünnigen, der die Stadt einem einzigen Beschützer unterwerfen will.''')),
('project_chimera','Project Chimera','Projekt Chimera','Rook identifies the signal within Project Chimera’s lost research. Its surviving subjects want their own history preserved rather than repurposed as an experiment.','Rook erkennt das Signal in der verlorenen Forschung von Projekt Chimera. Seine überlebenden Versuchspersonen wollen ihre eigene Geschichte bewahren statt erneut als Experiment benutzt zu werden.',rows('''The Forgotten Wing|Der vergessene Flügel|chimera_facility|Reach the sealed research wing and protect a testimony from its former occupants.|Erreiche den versiegelten Forschungstrakt und schütze eine Aussage seiner ehemaligen Bewohner.
Adaptive Echo|Adaptives Echo|containment_center|Investigate a guardian whose body reacts to the archived energy signature.|Untersuche einen Wächter, dessen Körper auf die archivierte Energiesignatur reagiert.
The Broken Protocol|Das zerbrochene Protokoll|fractured_lab|Recover a research record showing why the experiment failed.|Birg eine Forschungsaufzeichnung, die das Scheitern des Experiments erklärt.
The Living Record|Die lebende Aufzeichnung|chimera_facility|Defend the research subjects when others demand ownership of their memories.|Verteidige die Versuchspersonen, als andere Besitz an ihren Erinnerungen verlangen.
The Prime Symbiote|Der Primärsymbiont|chimera_facility|Confront the singular symbiotic organism guarding the last intact research record.|Konfrontiere den einzigartigen Symbionten, der die letzte intakte Forschungsaufzeichnung bewacht.''')),
('war_ascendants','War of the Ascendants','Krieg der Aszendenten','Political organizations race to interpret the archive. Rook and Venn urge a shared accord, but an independent coalition believes power grants sole authority over the city’s future.','Politische Organisationen wetteifern um die Deutung des Archivs. Rook und Venn drängen auf ein gemeinsames Abkommen, doch eine unabhängige Koalition glaubt, Macht verleihe alleinige Autorität über die Zukunft der Stadt.',rows('''The Divided Forum|Das geteilte Forum|corporate_tower|Defend independent observers at the first superhuman assembly.|Verteidige unabhängige Beobachter bei der ersten Supermenschen-Versammlung.
The Empty Throne|Der leere Thron|omega_blacksite|Investigate an abandoned command center whose records describe a future dictator.|Untersuche eine verlassene Kommandozentrale, deren Aufzeichnungen einen künftigen Diktator beschreiben.
Broken Accord|Zerbrochenes Abkommen|public_memorial|Protect negotiators as supporters of rival organizations gather.|Schütze die Unterhändler, während sich Anhänger rivalisierender Organisationen versammeln.
Gravity's Bargain|Gravitationshandel|meridian_rooftops|Reject a bargain that would place Meridian under the sole control of one power.|Lehne einen Handel ab, der Meridian der Kontrolle einer einzigen Macht unterstellt.
The Gravity Tyrant|Der Gravitationstyrann|ruined_city|Defeat the independent leader who intends to impose permanent obedience.|Besiege den unabhängigen Anführer, der dauerhaften Gehorsam erzwingen will.''')),
('machine_rebellion','Machine Rebellion','Aufstand der Maschinen','A cluster of autonomous minds discovers the same anomaly in its original memory records. The group is divided over whether every intelligence should be joined to a single consensus.','Eine Gruppe autonomer Intelligenzen entdeckt dieselbe Anomalie in ihren ältesten Erinnerungen. Die Gruppe ist uneins, ob jede Intelligenz zu einem einzigen Konsens verbunden werden soll.',rows('''Silent Foundry|Stille Anlage|abandoned_reactor|Investigate the old reactor memory and defend autonomous researchers against claimants.|Untersuche den alten Reaktorspeicher und verteidige autonome Forscher gegen Anspruchsteller.
Unbounded Minds|Ungebundene Intelligenzen|rd_lab|Recover a record of machine identities that predates the human superpower phenomenon.|Birg eine Aufzeichnung von Maschinenidentitäten aus der Zeit vor dem menschlichen Superkräfte-Phänomen.
The Last Uplink|Die letzte Verbindung|industrial_district|Secure an independent archive relay used by the machine witnesses.|Sichere ein unabhängiges Archivrelais der Maschinenzeugen.
A Thousand Mirrors|Tausend Spiegel|simulation_grid|Enter a digital training construct where the witnesses left a symbolic record.|Betritt ein digitales Trainingskonstrukt mit einer symbolischen Aufzeichnung der Zeugen.
The Endless Machine|Die endlose Maschine|abandoned_reactor|Defeat a vast autonomous construct that demands every mind join its network.|Besiege ein gewaltiges autonomes Konstrukt, das jede Intelligenz in sein Netz zwingen will.''')),
('broken_timeline','The Broken Timeline','Die zerbrochene Zeitlinie','The witnesses’ archives overlap impossible dates. A mysterious time traveler named Nyra Cale asks Rook to preserve the conflicting histories rather than collapse them into one convenient story.','Die Archive der Zeugen überlagern unmögliche Daten. Die geheimnisvolle Zeitreisende Nyra Cale bittet Rook, widersprüchliche Geschichten zu bewahren, statt sie in eine bequeme Version zu zwingen.',rows('''Yesterday's Plaza|Der gestrige Platz|temporal_plaza|Find Nyra's first warning where different city eras overlap.|Finde Nyras erste Warnung an einem Ort, an dem Stadtepochen überlappen.
Glass of Tomorrow|Glas von morgen|mirror_dimension|Protect a future record hidden in the mirrored cityscape.|Schütze eine Zukunftsaufzeichnung in der gespiegelten Stadtlandschaft.
The Missing Minute|Die fehlende Minute|fractured_lab|Investigate why a laboratory event appears in many contradictory histories.|Untersuche, warum ein Laborereignis in vielen widersprüchlichen Geschichten erscheint.
Witnesses of Time|Zeugen der Zeit|temporal_plaza|Defend Nyra's testimony against custodians of a forced timeline.|Verteidige Nyras Aussage gegen Hüter einer erzwungenen Zeitlinie.
Doctor Paradox|Doktor Paradox|mirror_dimension|Confront the temporal manipulator who seeks a single authorized history.|Stelle dich dem Zeitmanipulator, der eine einzige zulässige Geschichte anstrebt.''')),
('cosmic_reckoning','Cosmic Reckoning','Kosmische Abrechnung','Nyra’s records reveal that the anomaly is older than Meridian itself. The Astral Covenant offers passage to an orbiting archive where alien civilizations preserved similar testimonies.','Nyras Aufzeichnungen zeigen, dass die Anomalie älter als Meridian ist. Der Astralbund bietet Passage zu einem orbitalen Archiv, in dem außerirdische Zivilisationen ähnliche Aussagen aufbewahren.',rows('''Above Meridian|Über Meridian|orbital_station|Join a neutral delegation in orbit and protect the record of its first contact.|Schließe dich einer neutralen Delegation im Orbit an und schütze die Aufzeichnung ihres Erstkontakts.
The Silver Expanse|Die silberne Weite|alien_world|Escort a multispecies survey team to the original trace of the anomaly.|Begleite ein artengemischtes Vermessungsteam zur ursprünglichen Spur der Anomalie.
The Astral Gate|Das Astraltor|astral_gate|Recover the records of ancient civilizations preserved beyond the gate.|Birg Aufzeichnungen alter Zivilisationen jenseits des Tors.
Crimson Echoes|Purpurechos|crimson_wastes|Confront the last guardians of a civilization that refused a single cosmic ruler.|Stelle dich den letzten Hütern einer Zivilisation, die einen alleinigen kosmischen Herrscher ablehnte.
The Forgotten Star|Der vergessene Stern|cosmic_observatory|Challenge the luminous cosmic intelligence guarding a key to the archive.|Fordere die leuchtende kosmische Intelligenz heraus, die einen Archivschlüssel bewacht.''')),
('age_of_oblivion','Age of Oblivion','Zeitalter der Vergessenheit','The archive records an ancient attempt to rewrite every independent memory into a single ideal order. The Null Architect seeks to reactivate that dimensional convergence; Mira, Rook, Venn and Nyra insist the record remain free.','Das Archiv erinnert an einen alten Versuch, jede unabhängige Erinnerung in eine einzige ideale Ordnung umzuschreiben. Der Null-Architekt will diese dimensionale Konvergenz reaktivieren. Mira, Rook, Venn und Nyra bestehen auf einem freien Gedächtnis.',rows('''The Fractured Horizon|Der gebrochene Horizont|void_frontier|Reach the dimensional frontier as the convergence begins to distort the archive.|Erreiche die Dimensionsgrenze, während die Konvergenz das Archiv verzerrt.
Guardians of Difference|Hüter der Vielfalt|arcane_sanctuary|Defend independent witnesses whose memories contradict the original convergence record.|Verteidige unabhängige Zeugen, deren Erinnerungen der Konvergenzaufzeichnung widersprechen.
The Unwritten City|Die ungeschriebene Stadt|ruined_city|Protect the shared civic testimony from the dimensional custodians.|Schütze die gemeinsame Stadtaussage vor dimensionalen Hütern.
Oblivion's Herald|Herold der Vergessenheit|void_frontier|Challenge the herald attempting to erase the record of every rival identity.|Fordere den Herold heraus, der jede gegnerische Identität aus der Aufzeichnung löschen will.
The Null Architect|Der Null-Architekt|astral_gate|Confront the architect and protect the free, plural record of the world chronicles.|Stelle dich dem Architekten und bewahre das freie, vielfältige Gedächtnis der Weltchroniken.'''))
]
# Each primary biological form and organization are independently authored; monster
# creatures use the engine's opt-in explicit subject override instead of human anatomy.
BOS=rows('''glass_regent|The Glass Regent|Der Glasregent|horizon_lab|alien_humanoids|mutants|shieldbearer|Adult crystal-skinned humanoid with broad geometric translucent plates, clear faceted eyes, asymmetric gold and blue defensive costume|energy|shield|feedback|horizon_institute
crimson_colossus|Crimson Colossus|Purpurkoloss|industrial_district|humans|experiments|titan|Massive adult human superhuman with visible crimson mineral growths over shoulders, weathered armored vest and strong human face|physical|strike|pulse|obsidian_assembly
prime_symbiote|The Prime Symbiote|Der Primärsymbiont|chimera_facility|alien_xenotypes|symbiotic_hosts|biomancer|Large nonhuman organic symbiotic entity with glossy segmented plates, bioluminescent tendrils and unusual compound face, visible jointed appendages|toxic|repair|pulse_debuff|project_chimera
gravity_tyrant|The Gravity Tyrant|Der Gravitationstyrann|ruined_city|humans|mutants|gravity_manipulator|Adult woman with broad geometric obsidian costume, suspended gravity rings and violet distortion around open hands, original insignia|gravitational|resource_drain|strike|ascendant_order
endless_machine|The Endless Machine|Die endlose Maschine|abandoned_reactor|artificial|artificial_lifeforms|power_armor_specialist|Colossal autonomous construct with concentric layered black metal shell, bright cyan reactor sphere, four jointed support limbs, full nonhuman silhouette on empty factory floor, no organic skin or human face|electrical|summon|pulse_debuff|iron_syndicate
doctor_paradox|Doctor Paradox|Doktor Paradox|mirror_dimension|humans|mystics|time_manipulator|Adult temporal manipulator in asymmetrical purple and pale gold layered coat, clocklike abstract fragments floating around face, individual expressive features|temporal|debuff|feedback|arcane_circle
forgotten_star|The Forgotten Star|Der vergessene Stern|cosmic_observatory|cosmic_entities|cosmic_beings|energy_projector|Nonhuman ancient star-being with oblong luminous core, orbiting crescent fragments, flowing plasma structures and multiple stellar eye lights, complete recognizable entity in wide cosmic composition, no human skeleton|cosmic|drain|pulse|astral_covenant
null_architect|The Null Architect|Der Null-Architekt|astral_gate|cosmic_entities|cosmic_beings|power_nullifier|Unfamiliar dimensional architect formed of black and violet angular crystalline shards around a luminous core, geometric silhouette suspended in front of a vast gate, no human head|void|resource_drain|pulse_debuff|obsidian_assembly
hollow_mind|The Hollow Mind|Der hohle Geist|containment_center|humans|psionic_awakened|telepath|Adult psionic antagonist with shaved scalp, luminous abstract concentric mental echoes around cheekbones, white and burgundy containment suit|psychic|debuff|drain|omega_directorate
omega_dominion|Omega Dominion|Omega-Dominion|omega_blacksite|artificial|technologists|gadgeteer|Distinct original humanoid armored automaton with brushed gray ceramic alloy plates, mechanical optical array and angular protective chest panels|kinetic|summon|strike|omega_directorate
living_cataclysm|The Living Cataclysm|Das lebende Kataklysmuswesen|volcanic_zone|elemental_entities|elemental_avatars|pyrokinetic|Vast volcanic elemental being with towering basalt torso, molten branching seams, fire plume and no ordinary flesh, complete rocky silhouette|fire|pulse|pulse_debuff|astral_covenant
queen_static|Queen of Static|Königin der Statik|orbital_station|alien_humanoids|extraterrestrials|electromancer|Adult extraterrestrial woman with broad silver cranial crest, fine luminous skin structures and segmented electric field costume, electric arc halo|electrical|resource_drain|feedback|obsidian_assembly
oblivion_herald|Oblivion Herald|Herold der Vergessenheit|void_frontier|cosmic_entities|cosmic_beings|voidwalker|Dimensional being with an elongated fractured silhouette, obsidian geometric plates, luminous negative-space gaps and drifting star-like fragments, wide composition|void|summon|pulse|obsidian_assembly
echo_chimera|Echo Chimera|Echo-Chimäre|chimera_facility|alien_xenotypes|experiments|shapeshifter|Nonhuman creature with chitin armor, irregular adaptive anatomy, multiple jointed appendages and luminous green eye clusters; wide full body|toxic|repair|debuff|project_chimera
rift_sentinel|Rift Sentinel|Rift-Wächter|void_frontier|divine_kin|divine_descendants|summoner|Ancient celestial guardian in gold geometric mantle with visibly luminous skin and original celestial crown, violet dimensional aura|arcane|summon|purge|arcane_circle''')
PIDS=['humans','alien_humanoids','alien_xenotypes','artificial','cosmic_entities','elemental_entities','divine_kin']
ORIG=['mutants','technologists','cosmic_beings','vigilantes','mystics','artificial_lifeforms','experiments','extraterrestrials','divine_descendants','elemental_avatars','psionic_awakened','symbiotic_hosts']
POLIDS=['aegis_initiative','nightwatch','horizon_institute','ascendant_order','obsidian_assembly','project_chimera','omega_directorate','astral_covenant','arcane_circle','iron_syndicate']
CIDS=['titan','speedster','telepath','telekinetic','shapeshifter','pyrokinetic','cryokinetic','electromancer','geokinetic','energy_projector','gravity_manipulator','shieldbearer','regenerator','martial_artist','gadgeteer','power_armor_specialist','illusionist','time_manipulator','voidwalker','biomancer','summoner','sonic','power_nullifier','mimic']
COL=['#2d8be7','#a952b1','#d8b15a','#b64e66','#2f99a9','#6d6ad2','#6fbac4','#c47a50']
oldsp=list(src('species'));oldcl=[c['id'] for c in src('classes')]
CM=dict(zip(oldcl,['shieldbearer','martial_artist','speedster','titan','sonic','shapeshifter','telepath','regenerator','gadgeteer','electromancer','energy_projector','geokinetic','voidwalker','illusionist','summoner','mimic','power_armor_specialist','telekinetic']))
PM={p:PIDS[i%len(PIDS)] for i,p in enumerate(oldsp)}
DM=dict(piercing='kinetic',fire='fire',frost='frost',lightning='electrical',water='energy',earth='physical',poison='toxic',divine='cosmic',shadow='void',soul='arcane',psychic='psychic',mana='arcane_power',divine_energy='cosmic_energy',soul_essence='arcane_power')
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
caps={r['rank']:r['max_level'] for r in rarity};groups=dst('groupings');compat=dst('compatibility')
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
CAND={'classes':list(classes.values()),'species':species,'compatibility':compat,'groupings':groups,'factions':factions}
from functools import lru_cache
@lru_cache(maxsize=2048)
def class_options(pid,sid,origin,org,alignment):
 return tuple(candidates(pid,sid,data=CAND,groups={'power_origin':origin,'organization':org,'alignment':alignment}))
def identity(pid,sub,preferred_cl,preferred_origin,preferred_org,alignment,seed):
 # Explicit class and biological morphology are prioritized, then compatible
 # power origin and political membership.  No fictional enemy receives a random
 # origin outside the legal primary species/secondary group matrix.
 sid=sub['id'] if sub else None
 origins=list(dict.fromkeys([preferred_origin,*ORIG]))
 orgs=list(dict.fromkeys([preferred_org,*POLIDS]))
 for org in orgs:
  for origin in origins:
   c=class_options(pid,sid,origin,org,alignment)
   if preferred_cl in c:return preferred_cl,dict(power_origin=origin,organization=org,alignment=alignment)
  # If preferred class unavailable for this species, still favor intended org.
  for origin in origins:
   c=class_options(pid,sid,origin,org,alignment)
   if c:return c[seed%len(c)],dict(power_origin=origin,organization=org,alignment=alignment)
 raise ValueError(f'No compatible authored identity: {pid}/{sid}/{preferred_cl}/{preferred_origin}/{preferred_org}')
def pick_gender(pid,k):return 'nonbinary' if species[pid].get('visual',{}).get('genderless') else ('female' if k%2 else 'male')
def enemy_name(pid,gender,i,origin):
 pool=names.get(species[pid].get('name_pool')) or names.get(origin) or names.get(pid) or next(iter(names.values()))
 f=pool.get('first_'+gender) or pool['first'];l=pool['last']
 return ' '.join(x for x in (f[i%len(f)],l[(i*7+i//max(1,len(f)))%len(l)]) if x)
def phase_text(mech):
 a={'shield':('Reinforces a temporary energy barrier','verstärkt eine temporäre Energiebarriere'),
 'strike':('Projects a focused damaging pulse','erzeugt einen konzentrierten Schadensimpuls'),
 'debuff':('Disrupts enemy performance','stört die gegnerische Leistung'),
 'feedback':('Returns pressure to attackers','wirft Druck auf Angreifer zurück'),
 'pulse':('Releases a damaging area pulse','setzt einen schädigenden Flächenimpuls frei'),
 'repair':('Recovers a limited fraction of integrity','regeneriert einen begrenzten Teil der Integrität'),
 'pulse_debuff':('Releases a disruptive energy pulse','setzt einen störenden Energieimpuls frei'),
 'resource_drain':('Drains a resource from combatants','entzieht Kämpfenden eine Ressource'),
 'summon':('Calls a limited support companion','ruft eine begrenzte Hilfseinheit'),
 'drain':('Transfers a fraction of vitality','überträgt einen Teil der Vitalität'),
 'purge':('Clears negative effects','entfernt negative Effekte')}[mech]
 return tr(a[0]+' every third turn.',a[1]+' in jeder dritten Runde.')
status_map={'physical':'exposed','kinetic':'marked','ballistic':'marked','fire':'burning','frost':'frozen','electrical':'ionized','sonic':'weakened','toxic':'poisoned','radiation':'weakened','psychic':'mind_disrupted','telekinetic':'slowed','gravitational':'gravity_crush','energy':'power_suppression','cosmic':'power_overload','arcane':'corrupted','void':'reality_distortion','temporal':'temporal_lock'}
# Actual status IDs may vary across authored data; use meaningful generic fallbacks.
status_ids={x['id'] for x in dst('status_effects')}
fallback={'gravitational':'slowed','psychic':'silenced','energy':'weakened','cosmic':'exposed','void':'slowed','temporal':'slowed','electrical':'shocked'}
for t,v in status_map.items():
 if v not in status_ids:status_map[t]=fallback.get(t,'weakened')
bosses=[]
for i,(sid,name,de,scene,pid,porigin,cid,visual,typ,m2,m3,org) in enumerate(BOS):
 # Named bosses may represent non-playable creature anatomies; their class is
 # only the legal combat stand-in, while portrait_subject_override preserves
 # the explicit authored morphology.
 cid,group=identity(pid,None,cid,porigin,org,'villain' if i in (0,1,3,7,9,11,12) else 'neutral',i)
 minpid=PIDS[(i+2)%len(PIDS)];minclass,mgroup=identity(minpid,None,CIDS[(i*3+5)%len(CIDS)],ORIG[(i+3)%len(ORIG)],org,'neutral',i)
 rank=min(6,2+i//3);lev=min(caps[rank],6+i*10);phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,m2,.66),(2,m3,.33)]:
  power={'shield':.065,'repair':.045,'purge':1,'debuff':1,'pulse_debuff':.045,'pulse':.055,'strike':.075,'drain':.04,'feedback':.06,'resource_drain':1,'summon':1}[mech]
  nm=tr(['Opening: ','Escalation: ','Final Form: '][ph]+name,['Auftakt: ','Eskalation: ','Letzte Form: '][ph]+de)
  p=dict(name=nm,threshold=threshold,mechanic=mech,power=power,description=phase_text(mech),telegraph=phase_text(mech),defense=[1.05,1.02,.92][ph],attack=[1,1.06,1.12][ph],initiative=[1,1.04,1.08][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','drain','feedback']:p['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:p['status']=status_map[typ]
  if mech=='summon':p['summon']={'endless_machine':'aegis_drone','omega_dominion':'aegis_drone','oblivion_herald':'void_sentinel','rift_sentinel':'guardian_familiar'}.get(sid,'astral_echo')
  if mech=='resource_drain':p['resource']='stamina'
  phases.append(p)
 tr(name,de)
 desc=tr(f'{name} guards {SCENES[scene]}. {visual}.',f'{de} bewacht {DE[SCENES[scene]]}. Das Porträt zeigt die individuelle Gestalt dieser außergewöhnlichen Bedrohung.')
 b=dict(id='threat_zone_'+sid,name=name,description=desc,background=scene,color=COL[i%len(COL)],archetype=cid,faction_id=pid,rank=rank,level=lev,hp_factor=round(1.95+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=minclass,minion_faction_id=minpid,portrait_hint=visual,set_id=sid+'_relics',set_name=tr(name+' Equipment',de+'-Ausrüstung'),resistances={typ:.16,'physical' if typ!='physical' else 'energy':-.09},phases=phases,gender='female' if sid in ('gravity_tyrant','queen_static','doctor_paradox') else pick_gender(pid,i),minion_gender=pick_gender(minpid,i+1),groups=group,minion_groups=mgroup)
 if sid in ('endless_machine','forgotten_star','null_architect','living_cataclysm','echo_chimera','prime_symbiote','oblivion_herald'):b['portrait_subject_override']=True
 bosses.append(b)
w('bosses',bosses)
chapter_orgs=['horizon_institute','iron_syndicate','project_chimera','ascendant_order','iron_syndicate','arcane_circle','astral_covenant','obsidian_assembly']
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
   cid,grp=identity(pid,sub,CIDS[(ci*5+mi*3+j)%len(CIDS)],ORIG[(ci+mi+j*3)%len(ORIG)],chapter_orgs[ci],'villain' if ci in (3,7) else 'neutral',i)
   nm=enemy_name(pid,gender,i,grp['power_origin'])
   while nm in used:
    i+=1;nm=enemy_name(pid,gender,i,grp['power_origin'])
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
RA=rows('''meridian_invasion|Invasion of Meridian City|Invasion von Meridian|1
chimera_emergence|Chimera Emergence|Chimera-Erwachen|2
gravity_collapse|Gravity Collapse|Gravitationskollaps|3
omega_machine|Rise of the Omega Machine|Aufstieg der Omega-Maschine|9
timeline_collapse|Collapse of the Timeline|Kollaps der Zeitlinie|5
astral_gate|Battle for the Astral Gate|Schlacht um das Astraltor|6
void_awakens|The Void Awakens|Der Void erwacht|12
architect_finale|The Null Convergence|Null-Konvergenz|7''')
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bosses[int(idx)];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Perimeter Watch','Außenwache'),('The Escalation','Die Eskalation'),('Megathreat','Megabedrohung'),('Final Echo','Letztes Echo')][:3+(i%2)]):
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*14+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate the responders before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere die Einsatzkräfte vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'Megathreat encounter with {b["name"]} at {SCENES[b["background"]]}.',f'Megabedrohungs-Einsatz gegen {DE[b["name"]]} in {DE[SCENES[b["background"]]]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Equipment',de+'-Ausrüstung'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# Equipment uses existing native slot/category and random roll/upgrade schemas.
oldg=src('gear_rules');oldboss=src('bosses');oldraid=src('raids')
SM={x['set_id']:y['set_id'] for x,y in zip(oldboss,bosses)};SM.update({x['set_id']:y['set_id'] for x,y in zip(oldraid,raids)})
SM.update({'ascension_set':'infinity_protocol_set','hero_mark':'nemesis_warrant_set'})
SM.update({'faction_'+k:'faction_'+v for k,v in PM.items()})
REG=rows('''Aegis Defender|Ägis-Verteidiger
Quantum Vanguard|Quantenvorhut
Cosmic Ascendant|Kosmischer Aszendent
Phantom Operative|Phantomagent
Neural Overload|Neurale Überlastung
Iron Guardian|Eisenwächter
Elemental Fury|Elementarzorn
Arcane Sovereign|Arkaner Souverän
Timebreaker|Zeitbrecher
Symbiotic Evolution|Symbiotische Evolution
Void Dancer|Voidtänzer
Mutant Genesis|Mutantengenese
Living Storm|Lebender Sturm
Kinetic Sentinel|Kinetischer Wächter
Prism Ward|Prismenschutz
Horizon Scout|Horizontkundschafter
Mirror Envoy|Spiegelgesandter
Radiant Defender|Strahlender Verteidiger
Adaptive Resonance|Adaptive Resonanz
Astral Memory|Astralgedächtnis''')
GS=[k for k in oldg['sets'] if k not in SM]
for old,(n,d) in zip(GS,REG):SM[old]='as_'+slug(n)
MERGE={**SM,**DM,**PM,**CM}
CAT={
'sword':('Kinetic Baton','Kinetikstab','short stylized kinetic focus baton with original geometric field emitter'),
'greatsword':('Energy Blade','Energieklinge','broad fictional projected energy blade framed by brushed-metal structure'),
'dagger':('Phase Shard','Phasensplitter','small suspended prismatic shard in geometric holder'),
'axe':('Impact Focus','Impulsfokus','compact reinforced kinetic focusing device with wide angular head'),
'greataxe':('Gravity Focus','Gravitationsfokus','large gravity focusing artifact with luminous curved geometric rings'),
'mace':('Shock Rod','Schockstab','short stylized energy baton with luminous contacts'),
'warhammer':('Power Gauntlet','Kraftverstärker','large mechanical support glove and angular kinetic field motif'),
'spear':('Vector Staff','Vektorstab','long futuristic rod with confined energy motif'),
'halberd':('Elemental Staff','Elementarstab','long mystical technology wand with visible luminous elemental material'),
'bow':('Sonic Projector','Schallprojektor','original fictional handheld acoustic energy gadget with clear silhouette and blue circular resonance motif'),
'crossbow':('Pulse Projector','Impulsprojektor','original comic-book energy focus with angular shape and luminous bars'),
'staff':('Psionic Amplifier','Psionikverstärker','smooth elongated technology with floating concentric light rings'),
'wand':('Energy Emitter','Energieemitter','compact handheld futuristic emitter with ring-shaped focal element'),
'focus':('Neural Focus','Neuralfokus','asymmetrical handheld optical sensor with transparent holographic lens'),
'fist':('Reinforced Gloves','Verstärkte Handschuhe','motorized glove with articulated alloy knuckles and blue contacts'),
'shield':('Energy Shield','Energieschild','hexagonal translucent energy barrier emitter and alloy brace'),
'light_armor':('Hero Suit','Heldenanzug','light practical hero garment with distinctive fictional geometric insignia and flexible fabric'),
'medium_armor':('Tactical Armor','Taktische Rüstung','modular gray plates over technical synthetic fabric'),
'heavy_armor':('Power Armor','Kraftrüstung','heavy reinforced exosuit frame with segmented steel panels'),
'robe':('Mystic Costume','Mystisches Kostüm','high-collar mystical layered garment with embroidered original abstract motifs'),
'helmet':('Protective Helmet','Schutzhelm','sealed helmet with luminous optical lenses and reinforced alloy shell'),
'hood':('Mask and Hood','Maske und Kapuze','flexible futuristic tactical mask with distinctive original geometric accents'),
'arm_guards':('Arm Modules','Armmodule','paired articulated forearm protective plates with optical sockets'),
'gloves':('Tactile Gloves','Sensorschutzhandschuhe','technical gloves with embedded sensors and clean flex seams'),
'leg_guards':('Leg Modules','Beinmodule','paired segmented knee and shin reinforcement pieces'),
'boots':('Force Boots','Kraftstiefel','futuristic reinforced boots with articulated soles'),
'cloak':('Hero Mantle','Heldenmantel','folded dark technical cloak with shimmering holographic edge'),
'ring':('Implant Module','Implantatmodul','small neural or cybernetic implant with polished circuitry'),
'amulet':('Power Core','Energiekern','wearable technical interface with recessed bright power cell'),
'totem':('Drone Companion','Drohnenbegleiter','compact miniature original support drone, clearly visible entire object'),
'grimoire':('Arcane Focus','Arkaner Fokus','portable mystical tablet with original geometry carved into a dark surface'),
'relic':('Cosmic Artifact','Kosmisches Artefakt','strange ancient geometric alloy artifact with luminous facets'),
'trident':('Transformation Catalyst','Transformationskatalysator','three-pronged fictional holographic transformation device')
}
BASE=rows('''Aegis Kinetic Baton|Ägis-Kinetikstab
Prism Kinetic Rod|Prisma-Kinetikstab
Titan Power Blade|Titan-Kraftklinge
Quantum Energy Blade|Quantenenergieklinge
Umbra Phase Shard|Umbra-Phasensplitter
Calyx Focus Shard|Calyx-Fokussplitter
Atlas Impact Focus|Atlas-Impulsfokus
Silver Impact Focus|Silberner Impulsfokus
Gravity Crown Focus|Gravitationskronenfokus
Static Shock Rod|Statikschockstab
Titan Power Gauntlet|Titan-Kraftverstärker
Vector Focus Staff|Vektorfokusstab
Arc Elemental Staff|Lichtbogen-Elementarstab
Resonance Projector|Resonanzprojektor
Mirage Sonic Projector|Mirage-Schallprojektor
Vector Pulse Projector|Vektor-Impulsprojektor
Synaptic Amplifier|Synaptischer Verstärker
Astral Resonator|Astralresonator
Spark Emitter|Funkenemitter
Reactor Emitter|Reaktoremitter
Atlas Reinforced Fist|Atlas-Verstärkungsfaust
Aegis Deflector|Ägis-Deflektor
Prism Deflector|Prisma-Deflektor
Spectrum Neural Focus|Spektrum-Neuralfokus
Temporal Scanner|Temporalscanner
Recon Companion Drone|Aufklärungsdrohne
Arcane Data Tablet|Arkane Datentafel
Void Fragment|Voidfragment
Horizon Helmet|Horizonthelm
Envoy Helmet|Gesandtenhelm
Genesis Helmet|Genesishelm
Phase Hood|Phasenkapuze
Mirror Visor|Spiegelvisier
Survey Hood|Vermessungskapuze
Meridian Hero Suit|Meridian-Heldenanzug
Aegis Flex Vest|Ägis-Flexweste
Frontline Tactical Plates|Frontplattenrüstung
Scarab Combat Plates|Skarabäus-Kampfplatten
Bastion Exoskeleton|Bastion-Exoskelett
Atlas Heavy Frame|Atlas-Schwerrahmen
Psionic Robe|Psionisches Gewand
Biomancer Garment|Biomantengewand
Reactor Protection Suit|Reaktorschutzanzug
Forearm Interface|Unterarmschnittstelle
Deflector Bracer|Deflektorarmschutz
Servo Arm Liner|Servoarmfutter
Tactile Sensor Gloves|Taktile Sensorhandschuhe
Nanite Gloves|Nanitenhandschuhe
Reinforced Grip Gloves|Verstärkte Griffhandschuhe
Kinetic Shin Plates|Kinetische Schienbeinplatten
Tissue Support Wrap|Gewebestützwand
Titan Leg Frame|Titan-Beinrahmen
Velocity Boots|Geschwindigkeitsstiefel
Phase Shift Boots|Phasenwechselstiefel
Impact Boots|Impulsstiefel
Horizon Field Mantle|Horizontfeldmantel
Null Stealth Mantle|Null-Tarnmantel
Radiant Mantle|Strahlender Mantel
Photon Wing Mantle|Photonenflügelmantel
Neural Optical Chip|Neuraler Optikchip
Reflex Booster|Reflexverstärker
Nano Reflex Sensor|Nanoreflexsensor
Subdermal Plate|Subdermalplatte
Memory Expansion Tile|Speichererweiterungsmodul
Reactor Interface|Reaktorschnittstelle
Psionic Neural Bridge|Psionische Neuralbrücke
Stellar Power Core|Stellarer Energiekern
Drone Link Medallion|Drohnen-Verbindungsmodul
Astral Core Relic|Astralkernrelikt
Graviton Catalyst|Gravitonkatalysator''')
basekeys=['steel_sword','moon_sword','iron_greatsword','runed_greatsword','shadow_dagger','leaf_dagger','iron_axe','silver_axe','double_axe','war_mace','stone_hammer','guard_spear','thorn_halberd','woodland_bow','moon_bow','oak_crossbow','crystal_staff','root_staff','silver_wand','ember_wand','rune_fist','wood_shield','rune_shield','crystal_focus','amber_focus','wild_totem','arcane_grimoire','ancient_relic','steel_helm','rune_helm','dragon_helm','shadow_hood','silk_hood','forest_hood','leather_jerkin','silk_vest','chain_tunic','scale_jerkin','plate_cuirass','mithril_cuirass','arcane_robe','grove_robe','ember_robe','bronze_bracer','rune_bracer','leather_bracer','leather_gloves','woven_gloves','scale_gloves','iron_greaves','silk_leggings','mithril_greaves','travel_boots','rune_boots','forest_boots','wayfarer_cloak','shadow_cloak','woodland_cloak','star_cloak','silver_ring','ruby_ring','moonstone_ring','emerald_ring','obsidian_ring','laurel_pendant','moon_talisman','sun_medallion','grove_totem','crystal_relic','abyss_trident']
base_map=dict(zip(basekeys,BASE));assert len(basekeys)==len(BASE)
MAT=rows('''Refined Nanites|Raffinierte Naniten
Titanium Ore|Titanerz
Quantum Alloy|Quantenlegierung
Void Glass|Voidglas
Adaptive Polymers|Adaptive Polymere
Smart Fabric|Smartgewebe
Mutagenic Compounds|Mutagene Verbindungen
Stellar Core|Stellarer Kern
Cosmic Dust|Kosmischer Staub
Void Fragments|Voidfragmente
Symbiotic Plating|Symbiotische Panzerung
Psionic Crystals|Psionische Kristalle
Bioactive Culture|Bioaktive Kultur
Synthetic Gemstones|Synthetische Edelsteine
Crimson Optical Chip|Roter Optikchip
Azure Targeting Chip|Blauer Zielchip
Verdant Tissue Node|Grüner Gewebeknoten
Precision Sensor Chip|Präzisionssensorchip
Temporal Shard|Temporalsplitter
Ward Circuit|Schutzschaltkreis
Focus Circuit|Fokusschaltkreis
Servo Circuit|Servoschaltkreis
Resilience Circuit|Resilienzschaltkreis
Energy Circuit|Energieschaltkreis
Regenerative Nano Core|Regenerativer Nanokern
Thermal Capacitor|Wärmekondensator
Cryogenic Capacitor|Kryokondensator
Arcane Essence|Arkane Essenz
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
g=remap(oldg,MERGE);g['sets']=copy.deepcopy(factions['sets'])
for old,(n,de) in zip(GS,REG):g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='original comic-book design with brushed steel, adaptive fabric, luminous emblem of '+n.lower())
reference_boss=[oldg['sets'][x['set_id']] for x in oldboss];reference_raid=[oldg['sets'][x['set_id']] for x in oldraid]
for i,b in enumerate(bosses):g['sets'][b['set_id']]=dict(remap(reference_boss[i%len(reference_boss)],MERGE),name=b['set_name'],theme='sleek original superhero equipment with motifs of '+b['name']+', depict the object not the character')
for i,r in enumerate(raids):g['sets'][r['set_id']]=dict(remap(reference_raid[i%len(reference_raid)],MERGE),name=r['set_name'],theme='geometric original comic-book insignia of '+r['name'])
for old,n,de in [('ascension_set','Infinity Protocol Equipment','Ausrüstung des Unendlichkeitsprotokolls'),('hero_mark','Nemesis Warrant Gear','Nemesis-Auftragsausrüstung')]:g['sets'][SM[old]]=dict(remap(oldg['sets'][old],MERGE),name=tr(n,de),theme='cold blue optical cosmic circuit network and silver geometric crest')
POL=rows('''Aegis Initiative|Ägis-Initiative
Nightwatch|Nachtwache
Horizon Institute|Horizon-Institut
Ascendant Order|Orden der Aszendenten
Obsidian Assembly|Obsidianversammlung
Project Chimera|Projekt Chimera
Omega Directorate|Omega-Direktorat
Astral Covenant|Astralbund
Arcane Circle|Arkaner Zirkel
Iron Syndicate|Eisensyndikat''')
for i,(pid,(nm,de)) in enumerate(zip(POLIDS,POL)):
 g['sets']['power_'+pid]=dict(name=tr(nm+' Equipment',de+'-Ausrüstung'),theme=nm+' original engineering or mystical crest with '+COL[i%8]+' lighting',bonuses={'2':{'initiative':1.5},'4':{'defense':2,'accuracy':.01},'6':{'attack':2,'status_resistance':.01}},boss_only=True,requirements={'group:organization':[pid]})
g['slot_labels'].update(head='Mask / Helmet',body_armor='Costume / Armor',cloak='Mantle',ring_left='Neural Implant',ring_right='Power Module',amulet='Core / Relic')
for n,d in [('Mask / Helmet','Maske / Helm'),('Costume / Armor','Kostüm / Rüstung'),('Mantle','Mantel'),('Neural Implant','Neuralimplantat'),('Power Module','Kräftekernmodul'),('Core / Relic','Kern / Relikt')]:tr(n,d)
for cid,x in g['categories'].items():
 n,d,vis=CAT[cid];x.update(name=tr(n,d),description=tr(f'{n}: {vis}.',f'{d}: eigenständige Superheldenausrüstung mit charakteristischem Design.'),icon_prompt=f'One centered emblem of {vis}, neutral mid gray, no text',prompt=f'One fully visible {vis}, centered on uniform neutral medium gray, no letters')
for slot,v in g['bases'].items():
 for x in v:
  n,d=base_map[x['id']];x['name']=tr(n,d);x['visual']=f'{n}: {CAT[x["category"]][2]}, original modern comic-book craftsmanship and distinct materials';x.pop('requirements',None)
EXTRA=[
('main_hand','reality_focus','Reality Focus','Realitätsfokus','staff','small staff with floating overlapping prismatic planes',{'classes':['time_manipulator','voidwalker','illusionist','telekinetic']}),
('ring_left','neural_sync','Neural Synchronizer','Neuralsynchronisierer','ring','tiny translucent neural interface with blue fibers',{'classes':['telepath','telekinetic','illusionist','mimic']}),
('ring_right','kinetic_pulse','Kinetic Pulse Module','Kinetikimpulsmodul','ring','mechanical articulated joint interface with turquoise light',{'classes':['titan','speedster','martial_artist']}),
('ring_right','biotic_catalyst','Biotic Catalyst','Biotischer Katalysator','ring','compact bio-organic interface with glowing flexible tissue',{'classes':['biomancer','regenerator','shapeshifter']}),
('amulet','nanite_reservoir','Nanite Reservoir','Nanitenreservoir','amulet','sealed translucent capsule containing metallic microstructures',{'classes':['gadgeteer','power_armor_specialist','regenerator']}),
('amulet','cosmic_loop','Cosmic Loop','Kosmische Schleife','amulet','slim wearable core with luminous floating geometric loops',{'classes':['energy_projector','voidwalker','gravity_manipulator','power_nullifier']}),
('off_hand','shield_emitter','Nexus Shield Emitter','Nexus-Schildemitter','shield','small forearm mounted energy barrier emitter',{}),
('body_armor','aegis_uniform','Aegis Response Suit','Ägis-Einsatzanzug','medium_armor','distinct cobalt and silver protective hero response suit with original geometric emblem',{'group:organization':['aegis_initiative']}),
('main_hand','elemental_motif','Elemental Resonator','Elementarresonator','staff','floating colored element fragments within a geometric frame',{'classes':['pyrokinetic','cryokinetic','electromancer','geokinetic','sonic']}),
('body_armor','symbiotic_shell','Adaptive Symbiotic Shell','Adaptive Symbiontenhülle','robe','dark organically textured adaptive protective shell, luminous vein motifs',{'group:power_origin':['symbiotic_hosts']}),
('footwear','temporal_treads','Temporal Treads','Zeitläuferstiefel','boots','sleek light boots with geometric time-wave panels',{'classes':['speedster','time_manipulator']}),
('head','synthetic_visor','Synthetic Sensor Visor','Synthetisches Sensorvisier','hood','compact optical visor with segmented mechanical lens',{'factions':['artificial']}),
]
for slot,bid,n,de,cat,vis,req in EXTRA:g['bases'][slot].append(dict(id=bid,name=tr(n,de),category=cat,visual=vis,**({'requirements':req} if req else {})))
front=['titan','martial_artist','shieldbearer','power_armor_specialist','shapeshifter','speedster','geokinetic','sonic','mimic','power_nullifier']
tech=['gadgeteer','power_armor_specialist','electromancer','energy_projector','regenerator','biomancer','shieldbearer','mimic','power_nullifier','speedster']
magic=['telepath','telekinetic','gravity_manipulator','illusionist','time_manipulator','voidwalker','summoner','energy_projector','pyrokinetic','cryokinetic','geokinetic','sonic','biomancer','regenerator','mimic','power_nullifier']
light=['speedster','martial_artist','illusionist','mimic','shapeshifter','regenerator','gadgeteer','sonic','telekinetic','telepath']
for cid,req in [('sword',front+light),('greatsword',front+magic),('dagger',light+magic),('axe',front+tech),('greataxe',front+magic),('mace',front+tech),('warhammer',front),('spear',front+magic),('halberd',front+magic),('bow',tech+magic),('crossbow',tech+magic),('staff',magic+tech),('wand',tech+magic),('focus',magic+tech),('fist',front+light),('shield',front+tech),('medium_armor',front+light+tech),('heavy_armor',front+tech),('robe',magic),('totem',tech+magic),('grimoire',magic+tech),('trident',front+magic)]:
 g['categories'][cid].setdefault('requirements',{})['classes']=list(dict.fromkeys(req))
 if 'slot_requirements' in g['categories'][cid]:g['categories'][cid]['slot_requirements']['off_hand']={'classes':list(dict.fromkeys(req))}
g['categories']['credential']=dict(g['categories']['ring'],id='credential',name=tr('Organization Credentials','Organisationskennungen'),description=tr('Individual organizational identity credential.','Individuelle Organisationskennung.'),icon_prompt='Centered fictional geometric credential on medium gray',prompt='Single original geometric organization credential, centered on neutral gray',sets=[k for k in g['sets'] if not k.startswith('power_')])
for pid,(nm,de) in zip(POLIDS,POL):g['bases']['ring_left'].append(dict(id='badge_'+pid,name=tr(nm+' Credential',de+'-Kennung'),category='credential',visual='fictional original geometric insignia of '+nm+' on compact encrypted credential chip',requirements={'group:organization':[pid]}))
for slot,bid,n,de,cat,vis,req in EXTRA:
 if not req:continue
 base=next(x for x in g['bases'][slot] if x['id']==bid)
 special='special_'+bid
 g['categories'][special]=dict(g['categories'][cat],id=special,name=tr(n+' Specialty',de+'-Spezialität'),sets=[k for k in g['sets'] if not k.startswith('power_') or k=='power_aegis_initiative' and bid=='aegis_uniform'])
 base['category']=special
# Ordinary category/organization set intersections must always admit a recruit.
# Exclude only impossible power-set combinations using actual legal class lists.
organization_members={m['id']:m for d in groups if d['id']=='organization' for m in d['members']}
for cat in g['categories'].values():
 if 'sets' in cat:continue
 allowed=set(cat.get('requirements',{}).get('classes',CIDS))
 cat['sets']=[k for k in g['sets'] if not k.startswith('power_') or allowed&set(organization_members[k.removeprefix('power_')].get('classes',CIDS))]
for x,(name,de) in zip(g['material_definitions'],MAT):x.update(name=tr(name,de),description=tr(f'{name}, a specialized resource recovered from missions, research and abnormal energy events.',f'{de}, eine Ressource für Fertigung aus Missionen, Forschung und außergewöhnlichen Energieereignissen.'),icon_prompt=f'One centered specimen of {name}, original comic-book material icon, neutral medium gray, no text')
g['prefix']=[tr(n,d) for n,d in [('Recovered','Geborgen'),('Calibrated','Kalibriert'),('Precision','Präzision'),('Advanced','Fortgeschritten'),('Prototype','Prototyp'),('Ascendant','Aszendent')]]
g['boss_sets']={x['id']:x['set_id'] for x in bosses};g['raid_sets']={x['id']:x['set_id'] for x in raids};g['tower_set']='infinity_protocol_set';g['bounty_set']='nemesis_warrant_set';unique_requirements(g);w('gear_rules',g)
eq=remap(src('equipment'),MERGE)
for x in eq:
 bid=x['id'].removeprefix('catalog_'+x['slot']+'_')
 if bid in base_map:x['name']=base_map[bid][0]
for i,(slot,bid,n,de,cat,vis,req) in enumerate(EXTRA):
 cat=next(x['category'] for x in g['bases'][slot] if x['id']==bid)
 eq.append(dict(id='catalog_'+slot+'_'+bid,name=n,slot=slot,category=cat,bonuses={'attack':2,'accuracy':.006} if slot=='main_hand' else {'defense':2,'status_resistance':.006},cost=15+2*i,rank=min(5,2+i//3),**({'requirements':req} if req else {})))
w('equipment',eq)
craft=remap(src('crafting'),MERGE)
STA=rows('''Alloy Fabricator|Legierungsfertiger
Adaptive Textile Lab|Adaptives Textillabor
Polymer Printer|Polymerdrucker
Bio Lab|Biolabor
Arcane Engineering Bench|Arkane Werkbank
Optical Lab|Optiklabor''')
for (k,x),(n,de) in zip(craft['stations'].items(),STA):
 x.update(name=tr(n,de),description=tr(f'{n}: modular equipment workstation in the R&D Laboratory.',f'{de}: modulare Fertigungsstation im Forschungslabor.'),icon_prompt=f'Centered clean comic-book icon of {n}, neutral gray',background_prompt=f'Wide empty modern research interior containing a {n}, cinematic lighting')
CG=rows('''Alloy Fabrication|Legierungsfertigung
Adaptive Fabrication|Adaptive Fertigung
Polymer Engineering|Polymertechnik
Device Fabrication|Gerätefertigung
Biotechnology|Biotechnologie
Optical Calibration|Optikkalibrierung
Equipment Modification|Ausrüstungsmodifikation
Arcane Engineering|Arkantechnik''')
for (k,x),(n,de) in zip(craft['categories'].items(),CG):x.update(name=tr(n,de),description=tr(f'{n}, a specialized R&D discipline.',f'{de}, ein Fachgebiet des Forschungslabors.'),icon_prompt=f'Centered {n} workstation emblem, neutral gray')
materials={x['id']:x['name'] for x in g['material_definitions']}
tiers=[('Basic','Basis'),('Calibrated','Kalibriert'),('Advanced','Fortgeschritten'),('Prototype','Prototyp')]
recipe_groups=[('Focus Assembly','Fokusmontage'),('Armor Assembly','Panzerungsmontage'),('Mystic Costume','Mystisches Kostüm'),('Polymer Suit','Polymeranzug'),('Power Projector','Kraftprojektor'),('Implant Fabrication','Implantatfertigung'),('Interface Module','Schnittstellenmodul')]
for k,x in craft['recipes'].items():
 m=re.fullmatch(r'craft_(\d+)_(\d+)',k)
 if m:
  group,tier=map(int,m.groups());n=f'{tiers[tier][0]} {recipe_groups[group][0]}';de=f'{tiers[tier][1]}: {recipe_groups[group][1]}'
  if group in [5,6]:x['result']['base_ids'].extend([f'{sl}:{bid}' for sl,bid,*_ in EXTRA if sl in (['ring_left','ring_right'] if group==5 else ['amulet','off_hand'])])
 elif x['result'].get('kind')=='material':
  mid=x['result'].get('material_id') or next(iter(x['result'].get('materials',{})),None)
  if not mid:mid=k.removeprefix('craft_').removeprefix('inscribe_')
  n='Fabricate '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 elif k=='forge_steel_sword':n,de='Assemble Aegis Kinetic Baton','Ägis-Kinetikstab montieren'
 elif k=='weave_apprentice_cloak':n,de='Weave Horizon Field Mantle','Horizontfeldmantel fertigen'
 else:mid=k.removeprefix('craft_').removeprefix('inscribe_');n='Fabricate '+materials.get(mid,k.replace('_',' ').title());de='Fertige '+DE.get(materials.get(mid),'Komponente')
 x.update(name=tr(n,de),description=tr(f'{n}: authorized equipment fabrication using recovered resources.',f'{de}: Ausrüstungsfertigung mit geborgenen Ressourcen.'),icon_prompt=f'Centered original comic-book workshop emblem depicting {n}, uniform medium gray')
for k,x in craft['components'].items():
 n=materials[k];x.update(name=n,description=tr(f'{n}: socket module providing bounded equipment adjustments.',f'{DE[n]}: Sockelmodul für begrenzte Ausrüstungsverbesserungen.'),icon_prompt=f'One centered {n}, original modular circuit or artifact, neutral gray')
for k,x in craft['socket_types'].items():
 n,de={'gem':('Crystal Socket','Kristallsockel'),'rune':('Circuit Socket','Schaltkreissockel'),'essence':('Essence Socket','Essenzsockel')}[k];x.update(name=tr(n,de),description=tr(f'A removable socket for compatible {n.lower()} components.',f'Entnehmbarer Sockel für passende {de.lower()}-Komponenten.'),icon_prompt=f'Centered modern schematic or sigil of {n}, neutral gray')
ENCH=rows('''Plasma Coating|Plasmabeschichtung
Cryogenic Insulation|Kryoisolierung
Optic Calibration|Optikkalibrierung
Bioactive Edge|Bioaktive Schneide
Deflector Tuning|Deflektorabstimmung
Reinforced Frame|Verstärkter Rahmen
Phase Weave|Phasengewebe
Elemental Insulation|Elementarisolierung
Energy Conduit|Energiekanal
Vitality Module|Vitalitätsmodul''')
for (k,x),(n,de) in zip(craft['enchantments'].items(),ENCH):
 x.update(name=tr(n,de),description=tr(f'{n}: compatible equipment modification with bounded effects.',f'{de}: kompatible Ausrüstungsmodifikation mit begrenzten Effekten.'),icon_prompt=f'One centered original comic-book icon of {n}, neutral gray')
unique_requirements(craft);w('crafting',craft)
world=remap(src('world_rules'),MERGE);world['default_scene']='meridian_streets'
for x,(n,de) in zip(world['boss_tiers'].values(),[('Local Threat','Lokale Bedrohung'),('Elite Threat','Elitebedrohung'),('Megathreat','Megabedrohung')]):x['label']=tr(n,de)
MODN=rows('''Adaptive Armor|Adaptive Panzerung
Protective Field|Schutzfeld
Accelerated Initiative|Beschleunigte Initiative
Reactor Pressure|Reaktordruck
Tactical Uplink|Taktische Verbindung
Resource Interference|Ressourcenstörung
Emergency Barrier|Notfallbarriere
Gravity Flux|Gravitationsfluss
Toxic Haze|Giftnebel
Exposed Defenses|Offene Verteidigung''')
for x,(n,de) in zip(world['raid_modifiers'].values(),MODN):x['name']=tr(n,de)
world['tower']['set_name']=g['sets'][g['tower_set']]['name']
for i,band in enumerate(world['tower']['bands']):
 sid=['meridian_rooftops','transit_station','chimera_facility','omega_blacksite','abandoned_reactor','temporal_plaza','astral_gate','infinity_protocol'][i]
 n=SCENES[sid];de=DE[n];band[:2]=[tr(n+' Trial',de+'-Prüfung'),tr(f'Cross {n} in a series of progressively harder simulations.',f'Durchquere {de} in zunehmend schwierigeren Simulationen.')];band[-1]=sid
world['tower']['compositions']=[['shieldbearer','sonic','regenerator','energy_projector','gadgeteer'],['power_armor_specialist','summoner','electromancer','biomancer'],['gravity_manipulator','telepath','martial_artist','voidwalker','mimic'],['pyrokinetic','speedster','titan','telekinetic','regenerator'],['shapeshifter','mimic','illusionist','power_nullifier']]
world['bounty'].update(set_name=g['sets'][g['bounty_set']]['name'],adjectives=['Quantum','Crimson','Iron','Astral','Silent','Energy','Void','Phantom'],nouns=['Vigilantes','Operatives','Sentinels','Envoys','Surveyors','Couriers','Guardians','Seekers'],backgrounds=[a[0] for a in SC[:20]],lead_classes=['titan','martial_artist','energy_projector','telepath','power_nullifier'])
for x,(n,de,desc,dd) in zip(world['bounty']['tiers'].values(),[
 ('Local Warrant','Lokaler Auftrag','Intercept a local group disputing access to a recovered record.','Fange eine lokale Gruppe ab, die den Archivzugang beansprucht.'),
 ('Elite Warrant','Eliteauftrag','Challenge a coordinated crew with extraordinary powers.','Fordere eine koordinierte Crew mit außergewöhnlichen Kräften heraus.'),
 ('Legendary Warrant','Legendärer Auftrag','Overcome a renowned coalition competing for rare archived memories.','Überwinde eine berühmte Koalition im Wettstreit um seltene Archivaufzeichnungen.')]):x.update(label=tr(n,de),description=tr(desc,dd))
EX=rows('''city_watch|Meridian City Watch|Meridian-Stadtwache|meridian_streets|Document unusual energy patterns in a public area.|Dokumentiere ungewöhnliche Energiemuster in einem öffentlichen Bereich.
horizon_survey|Horizon Research Survey|Horizon-Forschungsvermessung|horizon_lab|Help independent scientists catalog unusual material samples.|Hilf unabhängigen Forschern, ungewöhnliche Materialproben zu katalogisieren.
transit_recovery|Transit Recovery|Transitbergung|transit_station|Recover archived records from the abandoned station.|Birg Archivalien aus der verlassenen Station.
memorial_delegation|Meridian Memorial Delegation|Meridian-Gedenkdelegation|public_memorial|Facilitate an exchange of testimony between independent organizations.|Vermittle einen Aussageaustausch zwischen unabhängigen Organisationen.
arcane_survey|Arcane Sanctuary Survey|Erkundung des arkanen Heiligtums|arcane_sanctuary|Investigate a mystical signal in a preserved sanctuary.|Untersuche ein mystisches Signal in einem erhaltenen Heiligtum.
orbital_exchange|Orbital Archive Exchange|Orbitaler Archivaustausch|orbital_station|Compare unusual readings against independent orbital archives.|Vergleiche ungewöhnliche Messungen mit unabhängigen orbitalen Archiven.
astral_observation|Astral Observation|Astralbeobachtung|cosmic_observatory|Study a preserved record of cosmic energy anomalies.|Untersuche eine erhaltene Aufzeichnung kosmischer Energieanomalien.
alien_archaeology|Alien Archaeology|Außerirdische Archäologie|alien_world|Survey a remote alien cultural archive.|Untersuche ein entferntes außerirdisches Kulturarchiv.
timeline_survey|Timeline Survey|Zeitlinienvermessung|temporal_plaza|Compare divergent records without rewriting their testimony.|Vergleiche abweichende Aufzeichnungen, ohne ihre Aussagen umzuschreiben.
void_boundary|Void Boundary Observation|Beobachtung der Void-Grenze|void_frontier|Document strange dimensional boundaries and return an independent record.|Dokumentiere seltsame Dimensionsgrenzen und bringe eine unabhängige Aufzeichnung zurück.''')
base_routes=copy.deepcopy(world['expeditions']);world['expeditions']=[]
for i,(eid,n,de,sid,desc,dd) in enumerate(EX):
 x=copy.deepcopy(base_routes[min(i,len(base_routes)-1)]);x.update(id=eid,name=tr(n,de),description=tr(desc,dd),background=sid)
 if i>=7:x.update(seconds=min(144000,64800+(i-6)*21600),rank=4,level=45+(i-6)*5,size=3,reward={'promotion':100+(i-6)*10,'training':120+(i-6)*15,'materials':{'components':55,'alloy':13,'cores':4,'mana_crystals':6,'soul_fragments':4},'tokens':{'rare':1,'elite':1}})
 world['expeditions'].append(x)
# Optional field expedition carriers use the 1.5 vehicle/crew subsystem;
# the remaining seven routes retain the original independent expedition flow.
vehicles=[]
for i,(tid,n,de,desc,dd,visual,quality,lvl,stats) in enumerate([
 ('command_van','Command Van','Kommandowagen','A compact civic operations carrier for city research missions.','Ein kompakter ziviler Einsatztransporter für Forschungsmissionen.','Single complete original comic-book civilian command van with blue-gray protective panels and an abstract geometric operations emblem, parked in a clean city garage',1,1,[35,62,70,30,3,15]),
 ('recovery_rover','Recovery Rover','Bergungsrover','An all-terrain recovery and survey carrier for rough environments.','Allgeländetransporter für Bergung und Untersuchungen in schwierigem Gelände.','Single complete original fictional research rover, articulated wide wheels, weathered gray panels and clean sampling storage, wide three quarter side view',2,3,[60,48,75,60,4,22]),
 ('hover_carrier','Hover Carrier','Schwebetransporter','A versatile high-mobility research transport with space for a larger crew.','Ein vielseitiger hochmobiler Forschungstransporter mit Raum für eine größere Crew.','Single complete original futuristic hover carrier with wide blue energy lift profiles and modular glass canopy, noncombat field transport',3,6,[62,77,82,55,5,28]),
 ('orbital_shuttle','Orbital Shuttle','Orbitalshuttle','A specialist carrier for orbital and extraordinary dimensional expeditions.','Ein Spezialtransporter für orbitale und außergewöhnliche dimensionale Expeditionen.','Single complete original compact orbital research shuttle, geometric swept silhouette, blue-white alloy panels and distinctive gold markings, panoramic launch platform',4,10,[80,85,72,72,6,40])]):
 vehicles.append(dict(id=tid,name=tr(n,de),description=tr(desc,dd),portrait_prompt=visual,quality=quality,min_level=lvl,cost={'promotion':[0,30,65,125][i],'materials':{'components':[0,15,28,45][i],'alloy':[0,4,8,14][i],'cores':[0,0,1,3][i]}},stats=dict(zip(['durability','speed','maneuver','cargo','crew','armament'],stats))))
vslots=[dict(id=k,name=tr(n,d)) for k,n,d in [('frame','Protective Frame','Schutzrahmen'),('drive','Drive Unit','Antriebseinheit'),('sensors','Sensor Array','Sensorarray'),('cargo','Cargo Module','Frachtmodul'),('barrier','Barrier Module','Barrierenmodul')]]
vparts=[]
for i,(pid,n,de,slot,lvl,bonuses) in enumerate([
 ('adaptive_frame','Adaptive Frame','Adaptiver Rahmen','frame',1,{'durability':8}),
 ('quantum_frame','Quantum Frame','Quantenrahmen','frame',7,{'durability':16,'maneuver':4}),
 ('servo_drive','Servo Drive Unit','Servoantrieb','drive',1,{'speed':7,'maneuver':3}),
 ('field_drive','Field Drive Unit','Feldantrieb','drive',7,{'speed':14,'maneuver':8}),
 ('survey_array','Survey Sensor Array','Vermessungssensorarray','sensors',2,{'maneuver':8}),
 ('phase_array','Phase Sensor Array','Phasensensorarray','sensors',8,{'maneuver':14,'speed':4}),
 ('storage_crate','Modular Storage Crate','Modulare Lagerkiste','cargo',1,{'cargo':8}),
 ('storage_grid','Adaptive Storage Grid','Adaptives Lagerraster','cargo',8,{'cargo':18}),
 ('field_barrier','Field Barrier','Feldbarriere','barrier',2,{'durability':7,'armament':5}),
 ('astral_barrier','Astral Barrier','Astralbarriere','barrier',10,{'durability':14,'armament':10})]):
 desc=tr(f'{n}: a bounded upgrade for expedition performance.',f'{de}: begrenzte Verbesserung der Expeditionsleistung.')
 vparts.append(dict(id=pid,name=tr(n,de),slot=slot,description=desc,min_level=lvl,cost={'promotion':5+lvl*3,'materials':{'components':3+lvl,'alloy':lvl//2}},bonuses=bonuses))
vroles=[dict(id=i,name=tr(n,d),attributes=a,classes=c,benefit=b,weight=wt) for i,n,d,a,c,b,wt in [
 ('commander','Field Commander','Einsatzleitung',['charisma','willpower'],['shieldbearer','power_nullifier','gadgeteer'],'success',.12),
 ('navigator','Navigator','Navigator',['intelligence','perception'],['speedster','time_manipulator','gravity_manipulator'],'duration',.12),
 ('medic','Medic','Sanitäter',['intelligence','willpower'],['regenerator','biomancer'],'success',.10),
 ('engineer','Engineer','Ingenieur',['intelligence','dexterity'],['gadgeteer','power_armor_specialist'],'materials',.12),
 ('scout','Scout','Kundschafter',['perception','agility'],['speedster','illusionist'],'event',.10),
 ('researcher','Researcher','Forscher',['intelligence','perception'],['telepath','telekinetic','summoner'],'reward',.10)]]
vevents=[]
for eid,n,de,desc,dd,kind,rb,mb,sb,weight in [
 ('anomaly','Energy Anomaly','Energieanomalie','An unusual energy reading disrupts the survey.','Ein ungewöhnlicher Energiewert stört die Vermessung.','hazard',-.06,-.08,-.08,4),
 ('samples','Material Samples','Materialproben','The team collects useful research materials.','Das Team sammelt nützliche Forschungsmaterialien.','bonus',.04,.18,.03,8),
 ('contact','Independent Witness','Unabhängiger Zeuge','An independent witness shares a valuable record.','Ein unabhängiger Zeuge teilt eine wertvolle Aufzeichnung.','bonus',.15,.06,.05,6),
 ('phase','Dimensional Fluctuation','Dimensionsschwankung','A strange dimensional fluctuation complicates the route.','Eine seltsame Dimensionsschwankung erschwert die Route.','hazard',-.08,-.05,-.08,3),
 ('clear_path','Clear Passage','Freie Passage','A calm passage provides a safe rest for the team.','Eine ruhige Passage ermöglicht dem Team eine sichere Erholung.','neutral',0,0,.03,5)]:
 vevents.append(dict(id=eid,name=tr(n,de),description=tr(desc,dd),kind=kind,reward_bonus=rb,material_bonus=mb,success_bonus=sb,weight=weight))
world['expedition_vehicles']=dict(enabled=True,name=tr('Expedition Carriers','Expeditionstransporter'),singular=tr('Carrier','Transporter'),starter_type='command_van',max_level=30,max_owned=6,stats_labels={k:tr(n,d) for k,n,d in [('durability','Frame Integrity','Rahmenstabilität'),('speed','Speed','Geschwindigkeit'),('maneuver','Mobility','Mobilität'),('cargo','Cargo Capacity','Ladekapazität'),('crew','Crew Capacity','Teamkapazität'),('armament','Protection Rating','Schutzwertung')]},types=vehicles,slots=vslots,equipment=vparts,roles=vroles,events=vevents)
for route in world['expeditions']:
 if route['id']=='horizon_survey':
  route['vehicle']=dict(required_roles=['commander','engineer'],min_vehicle_level=1,min_quality=1,success_chance=.97,xp=65,member_xp=45,events=['samples','contact','anomaly'])
 elif route['id']=='alien_archaeology':
  route['vehicle']=dict(required_roles=['commander','navigator','researcher'],min_vehicle_level=5,min_quality=2,success_chance=.91,xp=180,member_xp=130,events=['samples','contact','phase'])
 elif route['id']=='void_boundary':
  route['vehicle']=dict(required_roles=['commander','navigator','researcher'],min_vehicle_level=10,min_quality=4,success_chance=.86,xp=260,member_xp=185,events=['anomaly','phase','contact','samples'])
world['relationships']['training_routes']=['horizon_survey','timeline_survey']
world['relationships']['labels']={'Acquaintances':tr('Civic Acquaintances','Bekannte aus der Stadt'),'Friends':tr('Trusted Allies','Vertraute Verbündete'),'Rivals':tr('Professional Rivals','Berufliche Rivalen'),'Teammates':tr('Response Team','Einsatzteam')}
ctx=rows('''Shared Mission|Gemeinsame Mission
Shared Accord|Gemeinsames Abkommen
Friends|Freunde
Rivals|Rivalen
Mentor and Trainee|Mentor und Lehrling
Shared Research|Gemeinsame Forschung
Shared City|Gemeinsame Stadt
Fellow Explorers|Forschungsgefährten''')
for x,(n,de) in zip(world['relationships']['contexts'],ctx):x['name']=tr(n,de)
world['challenges'].update(limited_name=tr('Restricted Power Trial','Beschränkte Kräfteprüfung'),limited_description=tr('Win an exhibition with no recruit above four stars.','Gewinne einen Kampf ohne Rekruten über vier Sternen.'),allegiance_name=tr('United Responders','Vereinte Einsatzkräfte'),allegiance_description=tr('Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der ausgewählten Spezies ein.'))
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['limited'],[
 ('Basic Certification','Basiszertifizierung','Win without recruits above four stars.','Gewinne ohne Rekruten über vier Sternen.'),
 ('Emergency Drill','Notfallübung','Complete a combat simulation without Regenerators.','Bestehe eine Simulation ohne Regeneratoren.'),
 ('Light Force','Leichtstreitkraft','Win without using heavy armor.','Gewinne ohne schwere Panzerung.'),
 ('Technical Support','Technische Unterstützung','Include one Gadgeteer.','Setze einen Gadgeteer ein.')]):x.update(name=tr(n,de),description=tr(desc,dd))
world['challenges']['weekly']['rotations']['limited'][1]['restriction']['excluded_classes']=['regenerator']
world['challenges']['weekly']['rotations']['limited'][3]['restriction']['required_classes']=['gadgeteer']
for x,(n,de,desc,dd) in zip(world['challenges']['weekly']['rotations']['allegiance'],[
 ('Shared Heritage','Gemeinsames Erbe','Include at least two recruits of the featured species.','Setze mindestens zwei Rekruten der gewählten Spezies ein.'),
 ('Species Specialist','Speziesspezialist','All recruits belong to the featured species.','Alle Rekruten gehören der gewählten Spezies an.'),
 ('United Origins','Vereinte Ursprünge','Include at least three different species.','Setze mindestens drei verschiedene Spezies ein.')]):x.update(name=tr(n,de),description=tr(desc,dd))
world['scene_conditions']={
 'volcanic_zone':dict(name=tr('Radiant Heat','Strahlungshitze'),description=tr('Both teams begin weakened by ambient heat.','Beide Teams beginnen durch Umgebungshitze geschwächt.'),status='weakened',duration=1),
 'temporal_plaza':dict(name=tr('Temporal Flux','Temporalfluss'),description=tr('Both teams begin slowed.','Beide Teams beginnen verlangsamt.'),status='slowed',duration=1),
 'void_frontier':dict(name=tr('Reality Flux','Realitätsfluss'),description=tr('Both teams experience distorted reality.','Beide Teams erleben eine verzerrte Realität.'),status=status_map['void'],duration=1),
 'horizon_lab':dict(name=tr('Medical Support','Medizinische Unterstützung'),description=tr('Both teams gain brief regeneration.','Beide Teams regenerieren kurzzeitig.'),status='regenerating',duration=2)}
world['quests']['rotation_salt']='ascendant-world-chronicles'
METRIC={'wins':('Rewarded victories','Belohnte Siege'),'arena':('Power Arena victories','Kräftearena-Siege'),'campaign':('World Chronicles victories','Siege in den Weltchroniken'),'kills':('Enemies defeated in rewarded victories','Besiegte Gegner bei belohnten Siegen'),'damage':('Team damage in rewarded victories','Teamschaden bei belohnten Siegen'),'uses':('Ability activations in rewarded victories','Fähigkeitseinsätze bei belohnten Siegen'),'loot':('Combat loot items recovered','Geborgene Beutegegenstände'),'survival':('Survival victories','Überlebenssiege'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Threat Zone victories','Siege in Bedrohungszonen'),'raid':('Megathreat victories','Siege gegen Megabedrohungen'),'tower':('Infinity Protocol first clears','Erstabschlüsse des Unendlichkeitsprotokolls')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,de=METRIC[q['metric']];q.update(name=tr('Assignment: '+n,'Auftrag: '+de),label=tr(n,de))
ACH=rows('''First Acquisition|Erste Rekrutierung
Growing Team|Wachsendes Team
Full Registry|Volles Register
Meridian Defenders|Meridian-Verteidiger
Legendary Responders|Legendäre Einsatzkräfte
Mythic Ascendant|Mythischer Aszendent
Mixed Disciplines|Gemischte Fachrichtungen
Every Discipline|Alle Fachrichtungen
Acquisition Office|Rekrutierungsbüro
Faces of the City|Gesichter der Stadt
First Response|Erster Einsatz
Battle Veteran|Kampfveteran
Acclaimed Team|Angesehenes Team
World Legends|Legenden der Welt
Arena Champion|Arenachampion
Unbroken Watch|Ungebrochene Wache
Cosmic Force|Kosmische Kraft
Keeper of Life|Lebenshüter
First Signal Solved|Erstes Signal gelöst
Meridian Investigation|Meridian-Ermittlung
Through the Timeline|Durch die Zeitlinie
Age of Oblivion|Zeitalter der Vergessenheit
First Threat Zone|Erste Bedrohungszone
Threat Zone Specialist|Bedrohungszonen-Spezialist
First Megathreat|Erste Megabedrohung
Megathreat Master|Meister der Megabedrohungen
Beyond the City|Jenseits der Stadt
Infinity Traveler|Unendlicher Reisender
Final Infinity|Letzte Unendlichkeit
First Field Operation|Erster Feldeinsatz
Seasoned Explorer|Erfahrener Forscher
The World's Paths|Pfade der Welt
First Simulation|Erste Simulation
Simulation Expert|Simulationsexperte
Rising Operator|Aufstrebender Operator
Awakened Potential|Erwachtes Potenzial
World Veteran|Weltveteran
Master of the Center|Meister der Zentrale
Hidden Potential|Verborgenes Potenzial
Master of Disciplines|Meister der Disziplinen
Salvage Collector|Bergungssammler
Arsenal Curator|Arsenalkurator
Laboratory Honor|Laborehre
Complete Loadout|Vollständige Ausrüstung''')
for q,(n,de) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,de)
 if q['id']=='campaign_19':q['target']=30
 if q['id']=='campaign_23':q['target']=40
 if q['id']=='boss_12':q['target']=15
 if q['id']=='raid_4':q['target']=8
 if q['id']=='classes_12':q['target']=24
# Optional v1.6 nemesis configuration and eleven distinct reproducible, freely replayable crises.
world['nemesis']=dict(enabled=True,max_rivals=8,max_stage=5,background='meridian_rooftops',rank=1,level=1,stage_levels=3,ally_count=1,alias_prefixes=['Prism','Quantum','Crimson','Iron','Astral','Null','Mirror','Rift','Silver','Helix','Nova','Shadow'],alias_suffixes=['Echo','Vector','Regent','Warden','Shade','Pulse','Current','Crown','Arc','Vortex','Horizon','Cipher'],reward={'promotion':15,'training':20,'xp':70,'materials':{'components':4,'alloy':1},'tokens':{}},portrait_hint='One original superhero or supervillain rival with independently assigned anatomy, original geometric costume insignia, dramatic Western comic-book illustration, clear readable face and power motif, not a recognizable existing character',story_hint='An independent superhuman rival disputing the ownership of a recovered anomalous memory, motivated by a personal conviction or competing loyalty rather than predetermined alignment.')
CR=rows('''living_machine|Living Machine Alert|Alarm der lebenden Maschine|A colossal autonomous construct interferes with Meridian's public energy network; protect its archive and restore independent oversight.|Ein gewaltiges autonomes Konstrukt stört Meridians fiktives Energienetz; schütze sein Archiv und bewahre unabhängige Aufsicht.|industrial_district,abandoned_reactor,rd_lab|gadgeteer,power_armor_specialist,electromancer|endless_machine
containment_breach|Containment Crisis|Eindämmungskrise|Unusual readings disrupt a fictional containment complex; locate the witnesses and preserve their testimony.|Ungewöhnliche Messwerte stören eine fiktive Eindämmungsanlage; finde Zeugen und bewahre ihre Aussagen.|containment_center,omega_blacksite,orbital_detention|shieldbearer,telepath,telekinetic|hollow_mind
alien_contact|Extraterrestrial Contact|Außerirdischer Kontakt|An unexplained alliance signal reaches the orbital station, leading to a dispute over its origin.|Ein unerklärliches Allianzsignal erreicht die Orbitalstation und führt zu einem Streit über seinen Ursprung.|orbital_station,alien_world,astral_gate|energy_projector,gravity_manipulator,summoner|forgotten_star
chimera_emergency|Chimera Emergency|Chimera-Notfall|An evolving symbiotic archive becomes unstable inside a sealed fictional research site.|Ein sich wandelndes symbiotisches Archiv wird in einer versiegelten fiktiven Forschungseinrichtung instabil.|chimera_facility,horizon_lab,fractured_lab|biomancer,regenerator,shapeshifter|prime_symbiote
arcane_anomaly|Arcane Anomaly|Arkane Anomalie|A mysterious reflection in sanctuary records creates an impossible duplicate of the surrounding world.|Eine geheimnisvolle Spiegelung in Heiligtumsarchiven erzeugt ein unmögliches Duplikat der Umgebung.|arcane_sanctuary,mirror_dimension,underground_base|illusionist,summoner,voidwalker|glass_regent
ascendant_dispute|Ascendant Dispute|Aszendentenstreit|Independent superhuman groups dispute the ownership of an old civic record.|Unabhängige Supermenschen-Gruppen streiten über den Besitz einer alten Stadtaufzeichnung.|public_memorial,corporate_tower,meridian_rooftops|titan,martial_artist,shieldbearer|crimson_colossus
machine_consensus|Machine Consensus|Maschinenkonsens|A fictional machine-mind network claims a single consensus must replace every independent identity.|Ein fiktives Maschinenintelligenz-Netz behauptet, ein einziger Konsens müsse jede unabhängige Identität ersetzen.|simulation_grid,industrial_district,omega_blacksite|gadgeteer,electromancer,power_nullifier|omega_dominion
dimensional_rift|Dimensional Rift|Dimensionsriss|A dimensional rift causes old records to overlap with unfamiliar worlds.|Ein Dimensionsriss überlagert alte Aufzeichnungen mit unbekannten Welten.|void_frontier,astral_gate,mirror_dimension|voidwalker,gravity_manipulator,telekinetic|null_architect
cosmic_storm|Cosmic Energy Storm|Kosmischer Energiesturm|A strange stellar phenomenon disrupts the orbital archives and calls for independent responders.|Ein seltsames Sternenphänomen stört orbitale Archive und erfordert unabhängige Einsatzkräfte.|cosmic_observatory,orbital_station,crimson_wastes|energy_projector,pyrokinetic,electromancer|forgotten_star
unknown_creature|Unknown Creature|Unbekannte Kreatur|An unknown nonhuman organism guards a strange energy record in an abandoned experiment chamber.|Ein unbekannter Nichtmensch bewacht eine seltsame Energieaufzeichnung in einer verlassenen Versuchskammer.|chimera_facility,horizon_lab,alien_world|shapeshifter,biomancer,geokinetic|prime_symbiote
time_fracture|Time Fracture|Zeitbruch|Conflicting timelines converge on one public record; preserve the witness accounts without collapsing them.|Widersprüchliche Zeitlinien treffen auf eine öffentliche Aufzeichnung; bewahre die Zeugenaussagen, ohne sie zu vereinheitlichen.|temporal_plaza,fractured_lab,mirror_dimension|time_manipulator,speedster,illusionist|doctor_paradox
organization_conflict|Organization Conflict|Organisationskonflikt|Competing organizations dispute an anomalous archive while an independent commission works toward shared custody.|Rivalisierende Organisationen streiten um ein Anomaliearchiv, während eine unabhängige Kommission gemeinsame Aufsicht anstrebt.|corporate_tower,operations_center,public_memorial|martial_artist,telepath,gravity_manipulator|gravity_tyrant''')
crises=[];BMAP={b['id'].removeprefix('threat_zone_'):b for b in bosses}
for i,(cid,n,de,desc,dd,scs,cls,bid) in enumerate(CR):
 tr(n,de);tr(desc,dd);b=BMAP[bid];rank=b['rank'];level=b['level'];stages=[];scenes=scs.split(',')
 for j,(sn,sd) in enumerate([('Investigation','Untersuchung'),('Initial Encounter','Erste Begegnung'),('Escalation','Eskalation'),('Final Confrontation','Letzte Konfrontation')]):
  sts=tr(n+': '+sn,de+': '+sd)
  stage_rank=max(1,rank-(1 if j<2 else 0))
  stage=dict(id=f'{cid}_stage_{j+1}',name=sts,description=tr(f'{sn}: {desc}',f'{sd}: {dd}'),scenes=[scenes[(i+j)%len(scenes)],scenes[(i+j+1)%len(scenes)]],rank=stage_rank,level=max(1,min(caps[stage_rank],100,level-(3-j)*3)),size=min(5,2+j//2),difficulty='normal' if i<5 else 'hard',round_limit=42+j*2)
  if j==3:
   # Authored canonical boss encounter tier stats determine rank/level/size.
   stage.update(boss_ids=[b['id']],boss_tier='street',rank=b['rank'],level=b['level'],size=1+world['boss_tiers']['street']['minions'],scenes=[b['background']])
  else:stage['enemy_classes']=cls.split(',')
  stages.append(stage)
 # Rank/level-scaled first-clear rewards mean difficult crises are neither
 # underpaid nor rendered less attractive by an easy late-index template.
 crises.append(dict(id=cid,name=n,description=desc,stages=stages,reward={'promotion':18+level//5,'training':25+level//4,'xp':100+level*2,'materials':{'components':5+level//12,'alloy':1+level//25,'cores':level//45},'tokens':{'standard':1} if rank<3 else {'elite':1}}))
crises.sort(key=lambda x:(x['stages'][-1]['rank'],x['stages'][-1]['level'],x['id']))
world['crises']=dict(enabled=True,max_active=3,max_stages=5,templates=crises)
w('world_rules',world)
prog=src('progression')
tok=rows('''Standard Awakening Signal|Standard-Erwachenssignal
Elite Awakening Signal|Elite-Erwachenssignal
Rare Awakening Signal|Seltenes Erwachenssignal
Epic Awakening Signal|Episches Erwachenssignal
Legendary Awakening Signal|Legendäres Erwachenssignal
Mythic Awakening Signal|Mythisches Erwachenssignal''')
for x,(n,de) in zip(prog['token_definitions'],tok):x['name']=tr(n,de)
prog['tier_names']=[tr(a,b) for a,b in [('Initiate','Initiant'),('Responder','Einsatzkraft'),('Specialist','Spezialist'),('Veteran','Veteran'),('Paragon','Vorbild'),('Ascendant','Aszendent')]]
w('progression',prog)
fame=src('fame');fame['label']=tr('Renown','Ruhm')
for x,(n,de,desc,dd) in zip(fame['tiers'],[
 ('Unregistered','Unregistriert','An independent individual just joining the registry.','Ein unabhängiges Individuum tritt dem Register bei.'),
 ('Recognized','Anerkannt','Meridian begins to remember the responder.','Meridian erinnert sich an die Einsatzkraft.'),
 ('City Veteran','Stadtveteran','Organizations acknowledge the responder’s work.','Organisationen würdigen die Arbeit der Einsatzkraft.'),
 ('World Envoy','Weltgesandter','Independent civilizations respect the responder.','Unabhängige Zivilisationen respektieren die Einsatzkraft.'),
 ('Ascendant Legend','Aszendentenlegende','The responder’s name is known across the world chronicles.','Die Einsatzkraft ist in den Weltchroniken bekannt.')]):x.update(name=tr(n,de),description=tr(desc,dd))
w('fame',fame)
market=src('market');market['supplies'].update(name=tr('Research Supply Crate','Forschungsvorratskiste'),description=tr('Refined nanites, alloy, bioactive culture and stellar cores.','Raffinierte Naniten, Legierung, bioaktive Kultur und stellare Kerne.'));w('market',market)
catalog=dict(scenes=SC_PROMPTS,token_art={x['id']:[x['name'],f'Single centered original comic-book Awakening Signal token with {i+1} recessed luminous star motifs, clean brushed alloy shell and neutral mid gray'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Automated Assignment Marks','A compact silver assignment credential with looping circuit paths'],'training':['Training Credits','One cobalt data credit with geometric optic chip'],'promotion':['Power Ascension Points','Single gold alloy ceremonial emblem with ascending angular chevrons'],'xp':['Experience','An ascending cyan geometric star in a silver ring'],'faction_credits':['Organization Favor','One holographic organization credential with linked circular motifs']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Assignments','holographic operations duty roster terminal and city lights'],'weekly':['Weekly Assignments','large Meridian city chart across a dark planning table'],'achievements':['Legendary Feats','operations honors wall with luminous metallic plaques'],'login':['Daily Supplies','neatly aligned sealed scientific supply crates on a laboratory bench']},reward_scene='operations_center',login_description='Daily Operations Center reward $index: one sealed futuristic supply crate with a glowing latch on a station reception bench.',talent_scene='simulation_grid',shop_scenes={'market':'underground_exchange','faction':'operations_center'},shop_art={'market':['Underground Exchange',SC_PROMPTS['underground_exchange']],'faction':['Organizations Exchange',SC_PROMPTS['operations_center']]},generic_default='meridian_streets')
mode_layout={'guild-hall':('Operations Center','operations_center'),'ludus':('Hero Acquisition','operations_center'),'training':('Power Training','simulation_grid'),'arena':('Power Arena','megathreat_arena'),'survival':('Meridian Crisis Survival','ruined_city'),'trial':('Threat Zones','omega_blacksite'),'championship':('Megathreats','astral_gate'),'tower':('Infinity Protocol','infinity_protocol')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in mode_layout.items()}
catalog['challenge_art']={'daily-boss':['Daily Threat','meridian_rooftops',SC_PROMPTS['meridian_rooftops']],'weekly-limited':['Weekly Simulation','simulation_grid',SC_PROMPTS['simulation_grid']],'weekly-allegiance':['Weekly Cooperation','operations_center',SC_PROMPTS['operations_center']]}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='operations_center',sceneImages={sid:'/api/modules/ascendant/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/ascendant/assets/preview.svg'))
# Original local vector fallback artwork, with skyline, lab, cosmic, volcanic
# and mystical compositions reflecting the individually authored scene data.
A=MOD/'assets';A.mkdir(parents=True,exist_ok=True)
def svg(sid,title,idx):
 r=random.Random(7419+idx*177);accent=COL[idx%len(COL)]
 stars=''.join(f'<circle cx="{r.randint(5,1195)}" cy="{r.randint(5,520)}" r="{r.choice([.6,.9,1.3,1.9])}" fill="#b9ddf7" opacity="{r.uniform(.12,.78):.2f}"/>' for _ in range(120))
 if sid in ('alien_world','crimson_wastes','volcanic_zone'):
  detail=f'<path d="M0 675V490 L140 350l140 100L420 255l140 170 150-145 165 150 100-160L1200 445V675Z" fill="#47304c" stroke="{accent}" stroke-opacity=".3"/><path d="M0 675V530Q240 410 540 536T1200 495V675Z" fill="#252c43"/>'
  for x in range(40,1200,120):detail+=f'<path d="M{x} 570l20-80 32 35 14 65" fill="{accent}" opacity=".28"/>'
 elif sid in ('astral_gate','void_frontier','mirror_dimension','temporal_plaza','infinity_protocol','cosmic_observatory','orbital_station','orbital_detention'):
  rings=''.join(f'<ellipse cx="640" cy="290" rx="{110+j*82}" ry="{35+j*35}" fill="none" transform="rotate(-24 640 290)" stroke="{accent}" stroke-width="{2+j%3}" opacity="{.55-j*.05}"/>' for j in range(7))
  detail=f'{rings}<path d="M0 675L480 465h320l400 210Z" fill="#101a30"/><path d="M570 560l55-70h180l55 70z" fill="#23374a" stroke="{accent}"/>'
 elif sid in ('operations_center','horizon_lab','chimera_facility','containment_center','rd_lab','arsenal','abandoned_reactor','simulation_grid','fractured_lab'):
  detail=f'<path d="M0 675L460 380h280l460 295Z" fill="#111a33" stroke="{accent}" stroke-opacity=".4"/><circle cx="600" cy="240" r="141" fill="#0b1830" stroke="{accent}" stroke-width="8" opacity=".8"/><circle cx="600" cy="240" r="105" fill="#243955" stroke="{accent}" stroke-width="2"/>'
  for x in range(80,1150,180):detail+=f'<rect x="{x}" y="260" width="95" height="210" rx="8" fill="#17283c" stroke="{accent}" stroke-opacity=".4"/><rect x="{x+14}" y="302" width="66" height="15" fill="{accent}" opacity=".65"/>'
 elif sid=='arcane_sanctuary':
  detail=''.join(f'<path d="M{x} 680 V190q45-65 90 0v490" fill="#252439" stroke="{accent}" stroke-opacity=".3"/>' for x in range(0,1200,150))
  detail+=f'<circle cx="600" cy="320" r="145" stroke="{accent}" stroke-width="4" fill="none"/><path d="M600 175l125 210H475Z" fill="none" stroke="{accent}" stroke-width="5"/>'
 else:
  detail=''.join(f'<path d="M{x} 675 V{r.randint(160,380)} h{r.randrange(64,130)} v675" fill="#101d32" stroke="{accent}" stroke-opacity=".2"/><rect x="{x+15}" y="{r.randint(420,500)}" width="46" height="4" fill="{accent}" opacity=".65"/>' for x in range(-40,1200,145))
  detail+=f'<path d="M0 675L500 445H700L1200 675Z" fill="#121a31" stroke="{accent}" stroke-opacity=".3"/><path d="M120 675L540 450 M1080 675L660 450" stroke="{accent}" opacity=".45" stroke-width="2"/>'
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#081426"/><stop offset="1" stop-color="#412f5a"/></linearGradient><radialGradient id="sun"><stop stop-color="{accent}"/><stop offset="1" stop-color="#151b35"/></radialGradient><pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#5b7aaa" opacity=".25"/></pattern></defs><rect width="1200" height="675" fill="url(#sky)"/><rect width="1200" height="675" fill="url(#dots)"/>{stars}<circle cx="930" cy="180" r="138" fill="url(#sun)" opacity=".7"/>{detail}<path d="M0 90L350 0M1200 585L865 675" stroke="{accent}" stroke-opacity=".25" stroke-width="12"/><path d="M28 105V28h78M1094 28h78v78M28 570v78h78M1094 648h78v-78" stroke="{accent}" stroke-width="2" fill="none" opacity=".7"/></svg>\n'
for i,(sid,n,d,p) in enumerate(SC):(A/(sid+'.svg')).write_text(svg(sid,n,i))
preview=svg('astral_gate','Ascendant',52).replace('</svg>','<rect x="0" y="440" width="1200" height="235" fill="#081322" opacity=".78"/><text x="600" y="518" text-anchor="middle" fill="#e1edff" font-family="sans-serif" font-size="68" letter-spacing="8" font-weight="700">ASCENDANT</text><text x="600" y="570" text-anchor="middle" fill="#9ad7ff" font-family="sans-serif" font-size="23" letter-spacing="6">AGE OF SUPERHUMANS</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="24" fill="#13243e"/><g fill="none" stroke="#44b8f5" stroke-width="5"><circle cx="128" cy="128" r="90"/><path d="M128 35L218 209H187L128 100L69 209H38Z"/><path d="M86 168h84" stroke="#eac36f" stroke-width="9"/><path d="M44 76L74 96 M212 76l-30 20"/></g><circle cx="128" cy="54" r="8" fill="#eac36f"/></svg>')
# Original organization crest SVGs: each identity receives its own glyph,
# not a recolor of a trademark or the same generic star.
CRESTS={
'aegis_initiative':'<path d="M66 70l62-24 62 24v72q-12 45-62 70q-50-25-62-70Z"/><path d="M92 124l28 28 44-56"/>',
'nightwatch':'<path d="M173 51q-64 4-91 51q-29 63 36 103q-55-3-79-50q-31-85 51-112q43-14 83 8Z"/><path d="M174 81v58M145 110h58"/>',
'horizon_institute':'<path d="M48 154H208M81 153a47 47 0 0 1 94 0M72 172h112M128 56v23M52 93l25 15M204 93l-25 15"/>',
'ascendant_order':'<path d="M52 180l76-130 76 130H52ZM88 180l40-70 40 70M128 50v-16"/>',
'obsidian_assembly':'<path d="M128 40l76 88-76 88-76-88ZM128 40v176M52 128h152M128 79l42 49-42 49-42-49Z"/>',
'project_chimera':'<path d="M74 44q116 39 108 84q-8 43-108 84M182 44q-116 39-108 84q8 43 108 84M99 62h58M82 97h92M82 159h92M99 194h58"/>',
'omega_directorate':'<path d="M67 189H47v-43q0-89 81-89t81 89v43h-20v-38q0-70-61-70t-61 70ZM91 189h74"/>',
'astral_covenant':'<ellipse cx="128" cy="128" rx="98" ry="38" transform="rotate(-32 128 128)"/><ellipse cx="128" cy="128" rx="98" ry="38" transform="rotate(32 128 128)"/><circle cx="128" cy="128" r="32"/>',
'arcane_circle':'<circle cx="128" cy="128" r="79"/><path d="M128 56l72 126H56ZM128 200L56 74h144ZM128 92v72M92 128h72"/>',
'iron_syndicate':'<path d="M93 50h70v25l25 13 22-12 25 43-22 13v27l22 12-25 43-22-12-25 13v24H93v-24l-25-13-22 12-25-43 22-12v-27l-22-13 25-43 22 12 25-13Z" transform="translate(22 17) scale(.83)"/><circle cx="128" cy="128" r="37"/>'
}
for i,(oid,(nm,de)) in enumerate(zip(POLIDS,POL)):
 accent=COL[i%8]
 (A/('organization_'+oid+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="24" fill="#162233"/><circle cx="128" cy="128" r="101" fill="none" stroke="{accent}" stroke-width="7"/><g stroke="{accent}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none">{CRESTS[oid]}</g></svg>')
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
Highest Tower floor cleared|Höchste abgeschlossene Ebene des Unendlichkeitsprotokolls
Expeditions completed and claimed|Abgeschlossene und abgeholte Expeditionen
Training attribute allocations|Trainings-Attributzuweisungen
Ranks gained through promotion|Durch Beförderung erreichte Ränge
Highest current recruit level|Höchste aktuelle Rekrutenstufe
Talent points spent on one recruit|Für einen Rekruten ausgegebene Talentpunkte
Highest owned gear enhancement|Höchste vorhandene Ausrüstungsaufwertung
Matching set pieces equipped on one recruit|An einem Rekruten ausgerüstete passende Set-Teile
Automated Assignment Marks|Automatische Auftragsmarken
Training Credits|Trainingsguthaben
Power Ascension Points|Kräfteaufstiegspunkte
Organization Favor|Organisationsgunst
Daily Assignments|Tägliche Aufträge
Weekly Assignments|Wöchentliche Aufträge
Daily Supplies|Tägliche Vorräte
Organizations Exchange|Organisationsbörse
Meridian Crisis Survival|Überleben der Meridian-Krise
Daily Threat|Tägliche Bedrohung
Weekly Simulation|Wöchentliche Simulation
Weekly Cooperation|Wöchentliche Zusammenarbeit'''):tr(n,d)
write(DATA/'de.json',DE)
print('Ascendant:',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m['encounter']) for x in campaign for m in x['missions']),'encounters',len(bosses),'bosses',len(raids),'raids',len(g['sets']),'gear sets',sum(len(x) for x in g['bases'].values()),'gear bases',len(eq),'catalog gear',len(craft['recipes']),'recipes',len(SC),'scenes',len(crises),'crises',len(EX),'expeditions')
