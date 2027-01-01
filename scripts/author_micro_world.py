"""Generate Microcosmos: an original, wholly abstract fictional cellular RPG.

No medical/ecological simulation, real culture parameters, experimental
protocols or real pathogens are encoded by these game records.
"""
from pathlib import Path
import copy,json,re,sys,random,math
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/'modules/microcosmos'; SRC=ROOT/'modules/wild-dominion'; DATA=ROOT/'scripts/micro_world_data'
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
HAB=rows('''freshwater_droplet|Freshwater Droplet|Süßwassertropfen|Dark indigo watery field with sweeping translucent turquoise curves and scattered soft circular lights|clear_pool|Clear Pool|Klares Becken|Clear deep blue abstract liquid plane with rounded refraction rings|ripple_field|Ripple Field|Wellenfeld|Broad shimmering abstract field of concentric turquoise wave patterns and delicate color gradients
deep_ocean_microzone|Deep Ocean Microzone|Tiefsee-Mikrozone|Dark navy microscopic-inspired abstract space with sparse violet-blue specks and a dim layered translucent field|dark_current|Dark Current|Dunkle Strömung|Long winding blue ribbons against a deep ink colored background|open_depth|Open Depth|Offene Tiefe|Open deep indigo gradient with softly lit suspended circular motifs
sunlit_pond|Sunlit Pond|Sonnenteich|Bright soft golden and chartreuse light filtered through abstract turquoise water ribbons|light_field|Light Field|Lichtfeld|Layered green and gold concentric light motifs in clear dark blue microscopic space|glimmer_pool|Glimmer Pool|Schimmerbecken|Soft mint and gold translucent disks hovering against a luminous blue-green background
soil_network|Soil Network|Bodennetz|Interlocked abstract ochre and teal granular structures with branching sinuous paths|grain_maze|Grain Maze|Kornlabyrinth|Large rounded dark mineral-like grains arranged around winding glowing spaces|porous_gallery|Porous Gallery|Porengalerie|Abstract porous graphite and bronze surfaces with teal-lit open spaces
moss_habitat|Moss Habitat|Mooslebensraum|Deep emerald layered meshwork made of curved translucent green shapes with subtle golden sparkles|moss_pocket|Moss Pocket|Moostasche|Small glowing jade pocket surrounded by curved organic lattice|emerald_mesh|Emerald Mesh|Smaragdnetz|Delicate branching translucent emerald mesh and blue-green gradients
mineral_surface|Mineral Surface|Mineraloberfläche|Wide luminous slate surface with repeated faceted geometric motifs in blue and lavender|prism_ridge|Prism Ridge|Prismenkamm|Layered translucent abstract faceted ridges illuminated by cyan and violet|crystal_terrace|Crystal Terrace|Kristallterrasse|Smooth terraces of pale geometric facets floating over a deep blue field
organic_detritus|Organic Detritus|Organische Reste|A loose abstract mosaic of amber and green organic flecks scattered across deep teal|amber_fragments|Amber Fragments|Bernsteinfragmente|Abstract soft-edged amber fragments framed by dark translucent blue curves|nutrient_mosaic|Resource Mosaic|Ressourcenmosaik|An arrangement of luminous abstract green-gold discs across quiet blue space
floating_biofilm|Floating Biofilm|Schwebender Biofilm|Layered overlapping translucent turquoise and violet ribbons with fine dotted highlights|film_margin|Film Margin|Filmrand|Wide blue-green translucent layered boundary, delicate scalloped contours|layered_mesh|Layered Mesh|Schichtennetz|Overlapping curved geometric nets illuminated by cyan and purple rim light
ice_crystal_pocket|Ice Crystal Pocket|Eiskristalltasche|Silvery blue crystalline geometric facets around dark indigo pockets|frozen_lattice|Frozen Lattice|Gefrorenes Gitter|Sharp abstract geometric silver-blue lattice with luminous open spaces|silver_pocket|Silver Pocket|Silbertasche|Clear dark blue space framed by gently glowing pale angular facets
thermal_microzone|Thermal Microzone|Thermische Mikrozone|Abstract auburn and violet color-gradient waves meeting a cool dark teal field|warm_glimmer|Warm Glimmer|Warmer Schimmer|Soft orange and violet concentric glow motifs inside a dark field|amber_current|Amber Current|Bernsteinströmung|Smooth undulating amber ribbons dissolving into deep purple shadows
saline_basin|Saline Basin|Salzbecken|Abstract blue turquoise field with pale scattered angular facets and faint violet glow|salt_mosaic|Salt Mosaic|Salzmosaik|Repeating white-blue and green geometric shapes in a dark blue abstract setting|clear_lattice|Clear Lattice|Klares Gitter|Regular open translucent geometric lattice over quiet midnight blue
sediment_layer|Sediment Layer|Sedimentschicht|Broad stacked abstract layers of gray, teal and muted copper grains and quiet shadow|quiet_grains|Quiet Grains|Ruhige Körner|Rounded dark muted granular silhouettes with low cyan highlights|buried_channels|Buried Channels|Verborgene Kanäle|Long curved open spaces between dark layered granular patterns''')
HABITATS={};SCENES={};SC_PROMPTS={};SC_HAB={}
for row in HAB:
 h=row[0];Hs=[]
 for i in range(0,12,4):
  s,n,d,p=row[i:i+4];SCENES[s]=tr(n,d);SC_PROMPTS[s]=p+'. Wide fictional scientific-inspired microscopic landscape art, abstract colored shapes, no organism portraits, no face, no human, no technical diagram or labels.';SC_HAB[s]=h;Hs.append(s)
 HABITATS[h]=Hs
CH=[
 ('drop_of_life','A Drop of Life','Ein Tropfen Leben','A tiny fictional realm offers open spaces and scattered abstract resource points. The first contests introduce timing and conservation.','Ein winziges fiktives Reich bietet offene Räume und verteilte abstrakte Ressourcenpunkte. Die ersten Wettstreite führen Timing und Sparsamkeit ein.',rows('''First Glimmer|Erstes Schimmern|freshwater_droplet|Discover a calm field of abstract resource motifs and test elementary coordination.|Entdecke ein ruhiges Feld abstrakter Ressourcenmotive und übe elementare Koordination.
The Ripple Edge|Der Wellenrand|ripple_field|Explore shifting patterns and practise quick responses in a fictional contest.|Erkunde wechselnde Muster und trainiere schnelle Reaktionen im fiktiven Wettstreit.
Clear Spaces|Klare Räume|clear_pool|Balance reserve points and defensive actions in an open space.|Halte Reservepunkte und Verteidigungsaktionen in einem offenen Raum im Gleichgewicht.
Light Motifs|Lichtmotive|light_field|Meet differently shaped fictional units in a softly luminous zone.|Begegne verschieden geformten fiktiven Einheiten in einer sanft leuchtenden Zone.
Azure Circle|Azurkreis|freshwater_droplet|Face an experienced fictional ciliate-form unit whose quick movement challenges the collection.|Begegne einer erfahrenen fiktiven Wimperform, deren schnelle Bewegung die Sammlung fordert.''')),
 ('beneath_surface','Beneath the Surface','Unter der Oberfläche','Dark abstract fields and granular nooks create new pathways and demand alternative strategies.','Dunkle abstrakte Felder und körnige Nischen schaffen neue Wege und verlangen alternative Strategien.',rows('''The Open Depth|Die offene Tiefe|open_depth|Explore a dim fictional zone and manage limited action points.|Erkunde eine dunkle fiktive Zone und verwalte begrenzte Aktionspunkte.
Winding Current|Windende Strömung|dark_current|Test mobility and defensive timing among abstract ribbons.|Prüfe Mobilität und Verteidigungstiming zwischen abstrakten Bändern.
Granular Passage|Körnige Passage|grain_maze|Navigate symbolic grains and challenge a compact opposing group.|Durchquere symbolische Körner und fordere eine kompakte Gegengruppe heraus.
Porous Gallery|Porengalerie|porous_gallery|Support vulnerable fictional units while navigating a maze of open spaces.|Unterstütze verletzliche fiktive Einheiten in einem Labyrinth offener Räume.
Umbra Layer|Umbras Schicht|deep_ocean_microzone|Meet a durable fictional archaeal form in an abstract test of resilience.|Begegne einer widerstandsfähigen fiktiven Archaeenform in einer abstrakten Widerstandsprüfung.''')),
 ('hidden_colony','The Hidden Colony','Die verborgene Kolonie','Layered spaces invite groups that share abstract resources and coordinated protective actions.','Geschichtete Räume begünstigen Gruppen, die abstrakte Ressourcen und koordinierte Schutzaktionen teilen.',rows('''The Film Margin|Der Filmrand|film_margin|Observe an overlapping abstract collective and prepare a balanced response.|Beobachte einen überlappenden abstrakten Verband und bereite eine ausgewogene Antwort vor.
Amber Mosaic|Bernsteinmosaik|amber_fragments|Explore contrasting structures and conserve game resources.|Erkunde kontrastierende Strukturen und spare Spielressourcen.
The Green Mesh|Das grüne Netz|emerald_mesh|Test cooperation in a lush, symbolic mesh environment.|Prüfe Zusammenarbeit in einer üppigen symbolischen Netzumgebung.
Interlocking Patterns|Verzahnte Muster|layered_mesh|Respond to a coordinated opposing collection in a bounded contest.|Reagiere auf eine koordinierte gegnerische Sammlung in einem begrenzten Wettstreit.
Helix Chorus|Helixchor|floating_biofilm|Face an experienced fictional colony of linked shapes that alternates protective and disruptive phases.|Begegne einer erfahrenen fiktiven Kolonie verbundener Formen mit wechselnden Schutz- und Störphasen.''')),
 ('realm_silica','Realm of Silica','Reich des Siliziums','Faceted abstract structures emphasize timing, defense and allocation of finite reserve points.','Facettierte abstrakte Strukturen betonen Timing, Verteidigung und Verteilung begrenzter Reservepunkte.',rows('''The Mineral Field|Das Mineralfeld|mineral_surface|Explore a geometric surface and confront sturdy fictional opponents.|Erkunde eine geometrische Oberfläche und begegne stabilen fiktiven Gegnern.
Prism Crossing|Prismenquerung|prism_ridge|Overcome varied defensive patterns without relying on a single action type.|Überwinde unterschiedliche Verteidigungsmuster ohne Abhängigkeit von einem Aktionstyp.
Crystalline Terraces|Kristallterrassen|crystal_terrace|Manage resources through an abstract series of faceted spaces.|Verwalte Ressourcen in einer abstrakten Reihe facettierter Räume.
The Quiet Facet|Die stille Facette|clear_lattice|Test controlled pressure in a shimmering geometric field.|Prüfe kontrollierten Druck in einem schimmernden geometrischen Feld.
Silica Sentinel|Siliziumwächter|mineral_surface|Face a highly developed fictional diatom shape with alternating protective phases.|Begegne einer stark entwickelten fiktiven Kieselalgenform mit wechselnden Schutzphasen.''')),
 ('frozen_frontier','The Frozen Frontier','Die gefrorene Grenze','Silver and blue angular fields reward adaptable teams and measured recovery. All environmental effects are fictional game modifiers.','Silberne und blaue kantige Felder belohnen anpassungsfähige Teams und dosierte Erholung. Alle Umwelteffekte sind fiktive Spielmodifikatoren.',rows('''Silver Motifs|Silbermotive|silver_pocket|Explore a pale abstract pocket and practise efficient action timing.|Erkunde eine blasse abstrakte Tasche und übe effizientes Aktionstiming.
The Frozen Lattice|Das gefrorene Gitter|frozen_lattice|Navigate a geometrical challenge where defensive responses matter.|Durchquere eine geometrische Prüfung, in der Verteidigungsreaktionen zählen.
Amber Contrast|Bernsteinkontrast|warm_glimmer|Experience a contrasting fictional environment with different game bonuses.|Erlebe eine kontrastierende fiktive Umgebung mit anderen Spielboni.
The Quiet Crystal|Der stille Kristall|ice_crystal_pocket|Conserve abstract reserves in a contest over a sheltered symbolic space.|Spare abstrakte Reserven im Wettstreit um einen geschützten symbolischen Raum.
Prism Reserve|Prismenreserve|ice_crystal_pocket|Challenge an experienced fictional dormant-form unit with timed recovery phases.|Fordere eine erfahrene fiktive Ruheform mit zeitlich begrenzten Erholungsphasen heraus.''')),
 ('networks_symbiosis','Networks of Symbiosis','Netze der Symbiose','Distinct fictional forms explore complementary play styles. Balanced coordination and sharing of abstract points reward cooperation.','Unterschiedliche fiktive Formen erproben ergänzende Spielstile. Ausgewogene Koordination und gemeinsames Nutzen abstrakter Punkte belohnen Zusammenarbeit.',rows('''The Sunlit Pattern|Das lichtdurchflutete Muster|sunlit_pond|Explore a luminous field and meet fictional units with complementary roles.|Erkunde ein leuchtendes Feld und triff fiktive Einheiten mit ergänzenden Rollen.
The Moss Pocket|Die Moostasche|moss_pocket|Combine defense and mobility in a compact fictional environment.|Verbinde Verteidigung und Mobilität in einer kompakten fiktiven Umgebung.
Common Reserve|Gemeinsame Reserve|nutrient_mosaic|Coordinate game-resource transfers while approaching a resource motif.|Koordiniere Spielressourcentransfers bei Annäherung an ein Ressourcenmotiv.
Layered Signals|Geschichtete Signale|floating_biofilm|Challenge linked opponents using controlled timing and support.|Fordere verbundene Gegner mit kontrolliertem Timing und Unterstützung heraus.
Lumina Network|Luminanetz|glimmer_pool|Face an unusual fictional linked collective with defensive and resource-pressure phases.|Begegne einem ungewöhnlichen fiktiven Verbund mit Verteidigungs- und Ressourcendruckphasen.''')),
 ('endless_sediment','The Endless Sediment','Das endlose Sediment','Layered abstract grains and narrow motifs invite careful exploration and tactical patience.','Geschichtete abstrakte Körner und enge Motive laden zu vorsichtiger Erkundung und taktischer Geduld ein.',rows('''The Quiet Grains|Die ruhigen Körner|quiet_grains|Practise awareness among muted, overlapping granular motifs.|Übe Wachsamkeit zwischen gedämpften überlappenden Kornmotiven.
Hidden Routes|Verborgene Routen|buried_channels|Discover winding routes in a layered fictional expanse.|Entdecke gewundene Routen in einer geschichteten fiktiven Weite.
Saline Mosaic|Salzmosaik|salt_mosaic|Face a different pattern of abstract environmental pressure.|Begegne einem anderen Muster abstrakten Umgebungsdrucks.
The Amber Current|Die Bernsteinströmung|amber_current|Match varied support roles in a shifting colored field.|Stimme vielfältige Unterstützungsrollen in einem wechselnden Farbfeld ab.
Obsidian Matrix|Obsidianmatrix|sediment_layer|Confront a stable fictional microfungal-shaped unit that tests timed offensive and defensive responses.|Begegne einer stabilen fiktiven Mikropilzform, die zeitlich abgestimmte Angriffs- und Verteidigungsreaktionen fordert.''')),
 ('equilibrium','Equilibrium','Gleichgewicht','The closing encounters reward a balanced collection rather than one dominant form. The simulated zones remain open for further exploration.','Die abschließenden Begegnungen belohnen eine ausgewogene Sammlung statt einer dominierenden Form. Die simulierten Zonen bleiben zur weiteren Erkundung offen.',rows('''The Braided Paths|Die verflochtenen Pfade|soil_network|Bring complementary roles into a contest within abstract branching paths.|Bringe ergänzende Rollen in einen Wettstreit zwischen abstrakten verzweigten Pfaden.
Many Shapes|Viele Formen|moss_habitat|Meet a wide variety of fictional morphology types in a compact zone.|Triff vielfältige fiktive Morphologietypen in einer kompakten Zone.
The Resource Circle|Der Ressourcenkreis|organic_detritus|Coordinate recovery, support and controlled pressure around abstract resources.|Koordiniere Erholung, Unterstützung und kontrollierten Druck um abstrakte Ressourcen.
Balanced Currents|Ausgewogene Strömungen|saline_basin|Test adaptability in the final shifting abstract field.|Prüfe Anpassungsfähigkeit im letzten wechselnden abstrakten Feld.
Nucleus Prime|Nucleus Prime|freshwater_droplet|Conclude with an exceptional fictional ameboid shape whose final phases reward flexible strategy.|Schließe mit einer außergewöhnlichen fiktiven Amöbenform ab, deren letzte Phasen flexible Strategie belohnen.'''))]
# Each listed group is represented exactly once. Bosses are original fictional
# specimens picked from authored variant definitions, not real strains.
BOS=rows('''azure_circle|Azure Circle|Azurkreis|freshwater_droplet|ciliates|cellular_scout|signal|resource_drain|strike
umbra_layer|Umbra Layer|Umbras Schicht|mineral_surface|archaea|adaptive_survivor|pressure|shield|purge
helix_chorus|Helix Chorus|Helixchor|floating_biofilm|colonial_organisms|colony_architect|structural|summon|pulse_debuff
silica_sentinel|Silica Sentinel|Siliziumwächter|mineral_surface|diatoms|structural_defender|abrasion|feedback|shield
prism_reserve|Prism Reserve|Prismenreserve|ice_crystal_pocket|spore_forms|dormant_specialist|impact|repair|purge
lumina_network|Lumina Network|Luminanetz|floating_biofilm|symbiotic_collectives|symbiont|radiant|resource_drain|summon
obsidian_matrix|Obsidian Matrix|Obsidianmatrix|sediment_layer|microfungi|structural_defender|impact|purge|strike
nucleus_prime|Nucleus Prime|Nucleus Prime|freshwater_droplet|amoeboids|phagocyte|pressure|debuff|pulse
viridion|Viridion|Viridion|sunlit_pond|microalgae|phototroph|radiant|repair|pulse
aurum_lattice|Aurum Lattice|Aurumgitter|soil_network|bacteria|membrane_guardian|structural|shield|feedback
echoform|Echoform|Echoform|dark_current|viruses|signal_disruptor|signal|debuff|resource_drain
prism_tail|Prism Tail|Prismenschweif|mineral_surface|bacteriophages|cellular_trickster|disruption|purge|strike
amber_spiral|Amber Spiral|Bernsteinspirale|saline_basin|flagellates|cellular_scout|pressure|resource_drain|pulse
jade_mesh|Jade Mesh|Jadenetz|moss_habitat|microfauna|cellular_juggernaut|structural|repair|debuff
chloro_ring|Chloro Ring|Chlororing|sunlit_pond|cyanobacteria|energy_harvester|radiant|resource_drain|feedback
opal_guard|Opal Guard|Opalwache|clear_pool|immune_cells|osmotic_guardian|osmotic|shield|strike''')
species=dst('species');classes={c['id']:c for c in dst('classes')};factions=dst('factions');compat=dst('compatibility')
rarity=dst('rarity') if (MOD/'content/rarity.json').exists() else src('rarity');caps={x['rank']:x['max_level'] for x in rarity}
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
CAND={'species':species,'classes':list(classes.values()),'factions':factions,'compatibility':compat,'groupings':dst('groupings') if (MOD/'content/groupings.json').exists() else []}
if (MOD/'content/anatomy.json').exists():CAND['anatomy']=dst('anatomy')
def get_form(s):
 f=s.get('forms',[{'value':'Natural'}])[0];return f['value'] if isinstance(f,dict) else f
def habitats(s):return s['habitat_ids']
def slots(s):return s['natural_slots']
V=[(f,s) for f,p in species.items() for s in p['subtypes']];assert len(V)>=240,len(V)
def pick_class(f,s,preferred=None,seed=0):
 c=sorted(candidates(f,s['id'],data=CAND));assert c,(f,s['id']);return preferred if preferred in c else c[seed%len(c)]
def pick_variant(scene,seed,faction=None,preferred=None):
 v=[(f,s) for f,s in V if SC_HAB[scene] in habitats(s) and (not faction or f==faction)]
 if not v and faction:v=[(f,s) for f,s in V if f==faction]
 assert v,(scene,'missing compatible form')
 if preferred:
  opts=[(f,s) for f,s in v if preferred in candidates(f,s['id'],data=CAND)]
  if opts:v=opts
 return v[seed%len(v)]
def appearance(s):
 return f'Original fictional microscopic game specimen, {s["name"]}. {s.get("portrait_hint",s.get("traits",""))}. Entire abstract non-anthropomorphic organic form, suspended against a dark colored microscopic-inspired gradient, no face, eyes, clothing, tools, labels or real pathogen resemblance.'
COL=['#23b9b3','#8271c7','#60c09d','#91b9e0','#b6cadd','#389cae','#bb9370','#58d0c0']
MECH={'shield':('Protective field','Schutzfeld',.06),'repair':('Measured renewal','Dosierte Erneuerung',.035),'strike':('Focused pressure','Konzentrierter Druck',.06),'pulse':('Distributed pressure','Verteilter Druck',.04),'feedback':('Return impulse','Rückimpuls',.05),'pulse_debuff':('Disruptive field','Störfeld',.035),'debuff':('Disruptive signal','Störsignal',1),'purge':('Regained stability','Wiedererlangte Stabilität',1),'resource_drain':('Resource pressure','Ressourcendruck',1),'summon':('Temporary game token','Temporäre Spielmarke',1)}
bos=[]
for i,(id,n,d,scene,f,preferred,typ,phase2,phase3) in enumerate(BOS):
 f,s=pick_variant(scene,17+i*7,f,preferred);cls=pick_class(f,s,preferred,i)
 if SC_HAB[scene] not in habitats(s):scene=habitats(s)[0]
 mf,ms=pick_variant(scene,83+i*17);mc=pick_class(mf,ms,None,i);rank=min(6,2+i//3);lev=min(caps[rank],5+i*8)
 phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,phase2,.66),(2,phase3,.33)]:
  mn,md,pow=MECH[mech];nm=tr(mn,md);desc=tr(mn+' every third turn. Respond to the telegraphed game effect.',md+' in jeder dritten Runde. Reagiere auf den angekündigten Spieleffekt.')
  p=dict(name=nm,threshold=threshold,mechanic=mech,power=pow,description=desc,telegraph=desc,defense=[1.05,1.02,.92][ph],attack=[1,1.05,1.1][ph],initiative=[1,1.02,1.04][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','feedback']:p['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:p['status']='disrupted' if typ in ('signal','disruption') else 'exposed'
  if mech=='resource_drain':p['resource']='cellular_energy'
  if mech=='summon':p['summon']='colony_mosaic' if id=='helix_chorus' else 'symbiotic_token'
  phases.append(p)
 n=tr(n,d);desc=tr(f'{n}, an unusual fictional {s["name"]} specimen, presents a distinctive abstract contest in {SCENES[scene]}.',f'{d} ist ein außergewöhnliches fiktives Exemplar und bietet eine besondere abstrakte Prüfung in {DE[SCENES[scene]]}.')
 bos.append(dict(id='micro_'+id,name=n,description=desc,background=scene,color=COL[i%8],archetype=cls,faction_id=f,subtype=s['id'],form=get_form(s),rank=rank,level=lev,hp_factor=round(1.7+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=mc,minion_faction_id=mf,minion_subtype=ms['id'],minion_form=get_form(ms),portrait_hint=appearance(s),portrait_subject_override=True,set_id='micro_'+id+'_pattern',set_name=tr(n+' Pattern',d+'-Muster'),resistances={typ:.12,'impact' if typ!='impact' else 'signal':-.06},phases=phases,gender='nonbinary',minion_gender='nonbinary'))
w('bosses',bos)
FIRST=['Echo','Prism','Lumen','Nebula','Aurum','Azure','Jade','Opal','Onyx','Viridian','Silver','Gold','Indigo','Iris','Coral','Cobalt','Slate','Glint','Halo','Pearl','Sable','Emerald','Amethyst','Flare','Aster','Drift','Amber','Quartz','Mist','Silt','Trace','Dusk','Chroma','Flint','Glow','Violet','Topaz','Mica','Rift','Nova']
SECOND=['Form','Spiral','Mesh','Core','Pattern','Circle','Wave','Grid','Pulse','Lattice','Ribbon','Sheen','Mosaic','Facet','Layer','Arc','Signal','Flux','Node','Ring']
campaign=[];used={b['name'] for b in bos}
for ci,(chid,title,de,story,destory,missions) in enumerate(CH):
 tr(title,de);tr(story,destory);out=[]
 for mi,(mname,mde,scene,mstory,mdestory) in enumerate(missions):
  tr(mname,mde);tr(mstory,mdestory)
  if mi==4:scene=bos[ci]['background']
  level=1+ci*14+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(r for r,maxl in caps.items() if maxl>=level));size=min(5,2+ci//2+(mi>=2));enc=[]
  for j in range(size):
   i=ci*101+mi*19+j*11;f,s=pick_variant(scene,i);cls=pick_class(f,s,None,i)
   k=i
   while True:
    nm=f'{FIRST[k%len(FIRST)]} {SECOND[(k//len(FIRST)+j)%len(SECOND)]}'
    if nm not in used:break
    k+=1
   used.add(nm)
   enc.append(dict(name=nm,faction_id=f,archetype=cls,appearance=appearance(s),portrait_subject_override=True,level=max(1,level-j%2),gender='nonbinary',subtype=s['id'],form=get_form(s)))
  row=dict(id=slug(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*12+mi*3,background=scene,difficulty='normal' if ci<4 else 'hard',round_limit=48+ci*3,encounter=enc)
  if mi==4:
   b=bos[ci];enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],subtype=b['subtype'],form=b['form'],resistances=b['resistances'],portrait_subject_override=True)
   row['background']=b['background'];row['boss']=dict(hp_factor=round(1.12+ci*.023,3),attack_factor=round(.9+ci*.01,3),phases=copy.deepcopy(b['phases']))
  out.append(row)
 campaign.append(dict(id=chid,name=title,story=story,color=COL[ci],background=missions[0][2],missions=out))
w('campaign',campaign)
RA=rows('''rippling_circle|Rippling Circle|Wellenkreis|0
dim_zone|Dim Zone|Dunkle Zone|1
chorus_network|Chorus Network|Chornetz|2
crystal_challenge|Crystal Challenge|Kristallprüfung|3
silver_challenge|Silver Challenge|Silberprüfung|4
linked_patterns|Linked Patterns|Verbundene Muster|5
buried_mesh|Buried Mesh|Verborgenes Netz|6
equilibrium_trial|Equilibrium Trial|Gleichgewichtsprüfung|7''')
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bos[int(idx)];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Approach','Annäherung'),('Pattern Contest','Musterwettstreit'),('Final Encounter','Letzte Begegnung'),('Developed Forms','Entwickelte Formen')][:3+(i%2)]):
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*14+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate your fictional specimens before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere deine fiktiven Einheiten vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'A cooperative series of abstract encounters culminating in a contest with {b["name"]}.',f'Eine kooperative Reihe abstrakter Begegnungen mit einem abschließenden Wettstreit gegen {b["name"]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Pattern',de+'-Muster'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# All cellular adaptations are abstract RPG specializations with decorative
# non-operational glyphs. They are not actual altered biological structures.
SL=rows('''outer_membrane|Outer Membrane|Außenmembran|a curved translucent ring motif|Prismatic Membrane:Prismenmembran;Flexible Outer Layer:Flexible Außenschicht;Balanced Edge:Ausgewogener Rand;Luminous Boundary:Leuchtende Grenze;Steady Envelope:Stete Hülle;Resilient Boundary:Widerstandsfähige Grenze|defense,hp
structural_envelope|Structural Envelope|Strukturhülle|a repeating angular translucent hexagon motif|Reinforced Structural Matrix:Verstärkte Strukturmatrix;Crystal Envelope:Kristallhülle;Prism Matrix:Prismenmatrix;Echo Shell:Echomantel;Flexible Matrix:Flexible Matrix;Protective Silica Layer:Schützende Siliziumschicht|defense,status_resistance
internal_structure|Internal Structure|Innere Struktur|nested rounded geometric disks and curves|Harmonic Core:Harmonischer Kern;Balanced Matrix:Ausgewogene Matrix;Opal Pattern:Opalmuster;Coherent Interior:Kohärentes Inneres;Stable Center:Stabiles Zentrum;Resilient Interior:Widerstandsfähiges Inneres|hp,defense
mobility_apparatus|Mobility Apparatus|Bewegungsapparat|curved open motion streaks in a circular motif|Extended Mobility Structure:Erweiterte Bewegungsstruktur;Agile Pattern:Bewegliches Muster;Ripple Motion:Wellenbewegung;Balanced Drift:Ausgewogenes Treiben;Quick Response:Schnelle Reaktion;Precision Motion:Präzise Bewegung|initiative,evasion
sensory_structures|Sensory Structures|Sinnesstrukturen|concentric geometric awareness circles|Expanded Awareness:Erweiterte Wahrnehmung;Focal Pattern:Fokusmuster;Signal Awareness:Signalwahrnehmung;Harmonic Attention:Harmonische Aufmerksamkeit;Measured Response:Dosierte Reaktion;Extended Focus:Erweiterter Fokus|accuracy,status_accuracy
energy_system|Energy System|Energiesystem|a bright concentric turquoise disk and small glowing arcs|Enhanced Energy Core:Erweiterter Energiekern;Luminous Reserve:Leuchtende Reserve;Balanced Flow:Ausgewogener Fluss;Steady Pulse:Steter Puls;Harmonic Reserve:Harmonische Reserve;Prismatic Pulse:Prismenpuls|initiative,hp
storage_structures|Storage Structures|Speicherstrukturen|three nested rounded glowing shapes|Efficient Resource Storage:Effizienter Ressourcenspeicher;Quiet Reserve:Ruhige Reserve;Balanced Capacity:Ausgewogene Kapazität;Coherent Reserve:Kohärente Reserve;Prism Hold:Prismenreserve;Stable Reserve:Stabile Reserve|hp,status_resistance
surface_receptors|Surface Receptors|Oberflächenrezeptoren|abstract dots distributed on a circular pattern|Adaptive Surface:Adaptive Oberfläche;Signal Pattern:Signalmuster;Responsive Ring:Reaktionsring;Focal Boundary:Fokusgrenze;Balanced Contact:Ausgewogener Kontakt;Extended Awareness Ring:Erweiterter Wahrnehmungsring|accuracy,status_accuracy
protective_layer|Protective Layer|Schutzschicht|overlapping dark blue translucent rings|Luminescent Envelope:Lumineszierende Hülle;Layered Guard:Schichtschutz;Prism Guard:Prismenschutz;Stable Field:Stabiles Feld;Harmonic Shield:Harmonischer Schild;Dense Pattern:Dichtes Muster|defense,hp
repair_system|Repair System|Erholungssystem|interconnected abstract curved arrows around a glow motif|Measured Renewal:Dosierte Erneuerung;Harmonic Stability:Harmonische Stabilität;Steady Recovery:Stete Erholung;Balanced Renewal:Ausgewogene Erneuerung;Coherent Return:Kohärente Rückkehr;Prismatic Recovery:Prismenerholung|hp,status_resistance
colony_interface|Colony Interface|Kolonieschnittstelle|three connected abstract circles with glowing margins|Symbiotic Interface:Symbiotische Schnittstelle;Cohesive Link:Kohäsive Verbindung;Shared Pattern:Geteiltes Muster;Linked Reserve:Verbundene Reserve;Coordinated Field:Koordiniertes Feld;Harmonic Junction:Harmonische Verbindung|defense,initiative''')
slotids=[r[0] for r in SL]
smap={sid:[(f,s) for f,s in V if sid in slots(s)] for sid in slotids}
assert all(smap.values()),{k:len(v) for k,v in smap.items()}
# Only neutral numeric engine settings are inherited from a previous module.
g=read(ROOT/'modules/ashes-of-humanity/content/gear_rules.json');g.update(slots=slotids,slot_labels={},sets={},bases={},affixes={},slot_metadata={},categories={},slot_requirements={},slot_exclusions={})
g.pop('slot_factions',None)
g['prefix']=[tr(n,d) for n,d in [('Basic','Einfach'),('Refined','Verfeinert'),('Exceptional','Außergewöhnlich'),('Prismatic','Prismatisch'),('Legendary','Legendär'),('Mythic','Mythisch')]]
g['bounds']={k:[round(.75*z,4) for z in v] for k,v in g['bounds'].items()}
g['stat_caps']={k:round(.78*v,4) for k,v in g['stat_caps'].items()}
g['regular_set_chance']=.7
g['enemy_equipment']={'min_rank':3,'min_level':24,'base_items':1,'max_items':4,'levels_per_item':35}
g['sets'].update(copy.deepcopy(factions['sets']))
REG=rows('''coherent_pattern|Coherent Pattern|Kohärentes Muster|initiative,accuracy
stable_field|Stable Field|Stabiles Feld|defense,hp
balanced_reserve|Balanced Reserve|Ausgewogene Reserve|hp,status_resistance
quiet_motion|Quiet Motion|Ruhige Bewegung|evasion,initiative
focused_signal|Focused Signal|Konzentriertes Signal|accuracy,status_accuracy
measured_pressure|Measured Pressure|Dosierter Druck|attack,accuracy
cohesive_field|Cohesive Field|Kohäsives Feld|defense,initiative
adaptive_pattern|Adaptive Pattern|Adaptives Muster|status_resistance,evasion
prismatic_motion|Prismatic Motion|Prismatische Bewegung|initiative,attack
signal_awareness|Signal Awareness|Signalwahrnehmung|accuracy,evasion
renewal_pattern|Renewal Pattern|Erneuerungsmuster|hp,defense
resonant_focus|Resonant Focus|Resonanter Fokus|status_accuracy,attack
luminous_balance|Luminous Balance|Leuchtendes Gleichgewicht|initiative,status_resistance
darkfield_pattern|Darkfield Pattern|Dunkelfeldmuster|evasion,defense
open_zone_rhythm|Open Zone Rhythm|Offenzonenrhythmus|initiative,hp
equilibrium_reserve|Equilibrium Reserve|Gleichgewichtsreserve|hp,status_resistance''')
def value(stat,factor=1):
 return round((4 if stat=='hp' else 1.5 if stat in ('attack','defense','initiative') else .008)*factor,4)
def pattern(name,stat1,stat2,exclusive=False):
 return dict(name=name,theme='Abstract luminous circular and flowing geometric microscopy-inspired glyphs symbolizing '+name.lower(),bonuses={'2':{stat1:value(stat1)},'3':{stat2:value(stat2,1.1)},'4':{stat1:value(stat1,1.3),stat2:value(stat2,.8)}},boss_only=exclusive)
for sid,n,d,st in REG:
 a,b=st.split(',');g['sets'][sid]=pattern(tr(n,d),a,b)
for i,b in enumerate(bos):
 a,c=[('attack','accuracy'),('defense','hp'),('initiative','evasion'),('status_accuracy','status_resistance')][i%4];g['sets'][b['set_id']]=pattern(b['set_name'],a,c,True)
for i,r in enumerate(raids):
 a,c=[('hp','defense'),('initiative','accuracy'),('status_resistance','evasion')][i%3];g['sets'][r['set_id']]=pattern(r['set_name'],a,c,True)
g['sets']['evolutionary_ascent_set']=pattern(tr('Evolutionary Ascent','Evolutionärer Aufstieg'),'hp','initiative',True)
g['sets']['microzone_pattern_set']=pattern(tr('Microzone Pattern','Mikrozonenmuster'),'defense','accuracy',True)
g['boss_sets']={x['id']:x['set_id'] for x in bos};g['raid_sets']={x['id']:x['set_id'] for x in raids};g['tower_set']='evolutionary_ascent_set';g['bounty_set']='microzone_pattern_set'
eq=[]
for ix,(sid,n,d,symbol,names,stats) in enumerate(SL):
 n=tr(n,d);a,b=stats.split(',');g['slot_labels'][sid]=n;g['slot_metadata'][sid]={'type':sid,'optional':True}
 eligible=[s['id'] for f,s in smap[sid]]
 allowedf={f for f,s in smap[sid]}
 g['slot_requirements'][sid]={'subtypes':eligible} if len(eligible)<=100 else {'factions':sorted(allowedf)}
 sets=[k for k,v in g['sets'].items() if not v.get('faction_id') or v['faction_id'] in allowedf]
 prompt=f'Single centered stylized abstract symbolic emblem, {symbol}, elegant fictional colored microscopy-inspired game badge, uniform dark blue-gray background, no letters, face, diagram, physical object or real biological structure.'
 g['categories'][sid]={'id':sid,'name':n,'description':tr(f'{n}: abstract fictional RPG specialization; a symbolic capacity, not a physical modification.',f'{d}: abstrakte fiktive RPG-Spezialisierung; eine symbolische Kapazität, keine physische Veränderung.'),'slots':[sid],'icon':'package','icon_prompt':prompt,'prompt':prompt,'sets':sets}
 g['affixes'][sid]=[list(dict.fromkeys(x)) for x in [[a,b],[a,b,'hp','defense','initiative','status_resistance']]]
 g['bases'][sid]=[]
 for j,pair in enumerate(names.split(';')):
  name,de=pair.split(':');name=tr(name,de);bid=slug(name)
  row={'id':bid,'name':name,'category':sid,'visual':f'Symbolic adaptation emblem: {symbol}, distinctive {name.lower()} abstract motif with cyan and violet accents; not a physical structure or procedure, no detached body part.'}
  g['bases'][sid].append(row)
  eq.append(dict(id='catalog_'+sid+'_'+bid,name=name,slot=sid,category=sid,bonuses={a:value(a,1.1),b:value(b,.8)},cost=12+j*5,rank=j+1,requirements=g['slot_requirements'][sid]))
MAT=rows('''energy_reserve|Energy Reserve|Energiereserve|a glowing turquoise disk
nutrient_points|Nutrient Points|Nährpunkte|three golden points inside a dark circle
structural_points|Structural Points|Strukturpunkte|an abstract angular geometric lattice
signal_points|Signal Points|Signalpunkte|a curved violet wave motif
stability_points|Stability Points|Stabilitätspunkte|two concentric stable rings
adaptation_points|Adaptation Points|Anpassungspunkte|a branching abstract glow symbol
coordination_points|Coordination Points|Koordinationspunkte|three interconnected light rings
repair_points|Repair Points|Erholungspunkte|a rounded returning arc
focus_points|Focus Points|Fokuspunkte|nested glowing circles
exploration_points|Exploration Points|Erkundungspunkte|a winding abstract turquoise trail
cohesion_points|Cohesion Points|Kohäsionspunkte|three joined softly lit shapes
equilibrium_points|Equilibrium Points|Gleichgewichtspunkte|two balanced opposing arcs''')
g['material_definitions']=[dict(id=k,name=tr(n,d),description=tr(f'{n}: purely abstract RPG points earned during fictional exploration and contests; not a biological substance.',f'{d}: rein abstrakte RPG-Punkte aus fiktiven Erkundungen und Wettstreiten; keine biologische Substanz.'),icon_prompt=f'One centered abstract symbolic icon of {p}; microscopy-inspired cyan-violet palette, uniform dark blue-gray, no label.') for k,n,d,p in MAT]
g['workshop_materials']={'components':'nutrient_points','alloy':'structural_points','cores':'adaptation_points'}
g['workshop_extra']={'salvage':{'stability_points':1},'upgrade':{'focus_points':1},'reroll':{'signal_points':1}}
w('gear_rules',g);w('equipment',eq)
# Adaptation chamber recipes are game point exchanges for random gear records,
# never experimental protocols, recipes for real substances or bio-engineering.
def table_entry(id,n,d,p,desc=None,dd=None,**extra):
 return dict(id=id,name=tr(n,d),description=tr(desc or f'{n}: abstract RPG specialization point exchange.',dd or f'{d}: abstrakter RPG-Spezialisierungspunkttausch.'),icon_prompt=f'Single centered fictional microscopy-inspired emblem of {p}, dark blue-gray background, no text, diagram or physical object',**extra)
ST=rows('''motion|Mobility Focus|Mobilitätsfokus|a branching cyan light trail|ripple_field
awareness|Signal Focus|Signalfokus|nested concentric observation circles|light_field
structure|Structural Focus|Strukturfokus|curved rising geometric contour lines|prism_ridge
renewal|Renewal Focus|Erneuerungsfokus|a curved returning light arc|clear_pool''')
craft={'enabled':True,'max_queue':8,'stations':{},'categories':{},'recipes':{},'socket_types':{},'components':{},'enchantments':{},'socket_rules':[],'enchant_limit':1,'bonus_caps':{'hp':30,'attack':4,'defense':5,'initiative':3,'accuracy':.025,'evasion':.025,'crit':.025,'status_accuracy':.03,'status_resistance':.03},'salvage':{'sockets':'return','enchantments':'destroy','training_multiplier':1,'material_multiplier':1,'upgrade_bonus':.025},'combat_materials':[]}
for k,n,d,p,scene in ST:craft['stations'][k]=table_entry(k,n,d,p,background_prompt=SC_PROMPTS[scene])
for slot,n,de,symbol,*_ in SL:
 craft['categories'][slot]=table_entry(slot,n+' Focus',de+'fokus',symbol)
 station='motion' if slot=='mobility_apparatus' else 'awareness' if slot in ('sensory_structures','surface_receptors') else 'renewal' if slot in ('energy_system','repair_system','storage_structures') else 'structure'
 opts=[f'{slot}:{b["id"]}' for b in g['bases'][slot]]
 for tier,(tn,td) in enumerate([('Introductory','Grundlegender'),('Focused','Gezielter'),('Advanced','Fortgeschrittener')]):
  key=f'focus_{slot}_{tier}';rar={'1':8,'2':2} if tier==0 else {'3':6,'4':4} if tier==1 else {'4':3,'5':6,'6':1}
  cost={'nutrient_points':4+tier*4,'focus_points':1+tier*2}
  if tier:cost['structural_points']=tier*2
  craft['recipes'][key]=table_entry(key,f'{tn} {n} Focus',f'{td} {de}fokus',symbol,station=station,category=slot,cost={'training':8+tier*9,'promotion':tier*3,'materials':cost},duration=tier*15,unlocks={'min_level':[1,15,45][tier]},result={'kind':'gear','base_ids':opts,'rarity_weights':rar,'level':[4,25,60][tier],'amount':1})
for k,n,d,s in [('focus','Signal Emphasis','Signalschwerpunkt','an observation ring'),('balance','Stability Emphasis','Stabilitätsschwerpunkt','balanced angular arcs'),('reserve','Reserve Emphasis','Reserveschwerpunkt','nested glowing disks')]:
 craft['socket_types'][k]=table_entry(k,n,d,s,removable=True,return_component=True,install_cost={'training':1,'promotion':0,'materials':{}},remove_cost={'training':2,'promotion':0,'materials':{}})
for i,(k,n,d,p,typ,stat) in enumerate(rows('''signal_points|Signal Focus|Signalfokus|stylized wave marks|focus|accuracy
focus_points|Focused Awareness|Konzentrierte Wahrnehmung|concentric glow rings|focus|status_accuracy
exploration_points|Pattern Recall|Mustererinnerung|overlapping contour lines|focus|initiative
structural_points|Structural Emphasis|Strukturschwerpunkt|nested angular outlines|balance|defense
repair_points|Measured Renewal|Dosierte Erneuerung|a curved returning arc|balance|hp
coordination_points|Coordinated Motion|Koordinierte Bewegung|three linked shapes|balance|evasion
energy_reserve|Steady Reserve|Stetige Reserve|nested luminous disks|reserve|hp
stability_points|Stable Pattern|Stabiles Muster|protective circular rings|reserve|status_resistance
adaptation_points|Adaptation Focus|Anpassungsfokus|branching light paths|reserve|defense''')):
 craft['components'][k]=table_entry(k,n,d,p,type=typ,material_id=k,rarity=2+i//3,bonuses={stat:value(stat,1.1)})
craft['socket_rules']=[{'min_rarity':2,'types':['focus']},{'min_rarity':4,'types':['focus','balance']},{'min_rarity':6,'types':['focus','balance','reserve']}]
for i,(k,n,d,p,stat) in enumerate(rows('''quiet_motion|Quiet Motion|Ruhige Bewegung|a winding light trail|evasion
steady_pattern|Steady Pattern|Stetes Muster|a pair of rounded waves|status_resistance
sustained_reserve|Sustained Reserve|Anhaltende Reserve|ascending luminous rings|hp
focused_pattern|Focused Pattern|Konzentriertes Muster|a concentric abstract light ring|accuracy
firm_structure|Firm Structure|Feste Struktur|three balanced dots|defense
timed_response|Timed Response|Dosierte Reaktion|a sweeping light glyph|initiative''')):
 craft['enchantments'][k]=table_entry(k,n,d,p,rarity=3,max_level=2,bonuses={stat:value(stat,.9)},cost={'training':8,'promotion':0,'materials':{'focus_points':2,'adaptation_points':1}},remove_cost={'training':2,'promotion':0,'materials':{}},removable=True,remove_refund=0)
for i,(r,rolls) in enumerate([(1,2),(3,3),(5,4)]):
 craft['combat_materials'].append({'min_rank':r,'rolls':rolls,'chance':.92,'amount':[1,2+i],'weights':{k:4 if j<4 else 2 if j<8 else 1 for j,(k,*_) in enumerate(MAT)}})
w('crafting',craft)
# Reuse native mode structures, numerics and reward mechanics only.
MM=dict(zip(['forage','water','rest','trace','scent','memory','shelter','focus','reserve','resilience','coordination','adaptation'],[k for k,*_ in MAT]))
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
world['default_scene']='freshwater_droplet';world['legacy_campaign_anchor']=campaign[0]['missions'][0]['id'];world['legacy_campaign_expansion']=campaign[-1]['missions'][0]['id'];world['scene_conditions']={}
for x,(n,d) in zip(world['boss_tiers'].values(),[('Local Encounter','Lokale Begegnung'),('Developed Encounter','Entwickelte Begegnung'),('Apex Specimen','Gipfelexemplar')]):x['label']=tr(n,d)
RAIDMOD=rows('''Stable Matrix|Stabile Matrix
Protective Pattern|Schutzmuster
Rapid Response|Schnelle Reaktion
Resource Pressure|Ressourcendruck
Coordinated Signal|Koordiniertes Signal
Disruptive Environment|Störende Umgebung
Reserve Shield|Reserveschild
Resistant Field|Widerständiges Feld
Signal Interference|Signalinterferenz
Exposed Pattern|Offenes Muster''')
for x,(n,d) in zip(world['raid_modifiers'].values(),RAIDMOD):x['name']=tr(n,d)
world['raid_modifiers']['toxic_haze']['status']='disrupted';world['raid_modifiers']['toxic_haze']['description']='Challengers begin disrupted for two turns.'
for x,d in zip(world['raid_modifiers'].values(),['Alle Gegner starten mit 12 % zusätzlicher Verteidigung.','Alle Gegner starten mit einem Schutz von 10 % ihrer maximalen Lebenspunkte.','Gegnerische Initiative ist um 15 % erhöht.','Gegnerischer Angriff ist um 10 % erhöht.','Herausforderer beginnen zwei Runden lang konzentriert.','Herausforderer verlieren zu Beginn einen Aktionspunkt.','Herausforderer erhalten einen Schutz von 10 % ihrer maximalen Lebenspunkte.','Initiative der Herausforderer ist um 10 % reduziert.','Herausforderer beginnen zwei Runden lang gestört.','Gegner beginnen zwei Runden lang ungeschützt.']):tr(x['description'],d)
tower=world['tower'];tower.update(set_id='evolutionary_ascent_set',set_name=g['sets']['evolutionary_ascent_set']['name'])
for i,b in enumerate(tower['bands']):
 scene=CH[i][5][0][2];n=SCENES[scene];d=DE[n];b[0]=tr(n+' Ascent',d+'aufstieg');b[1]=tr(f'Cross {n} in a series of progressively harder fictional specimen contests.',f'Durchquere {d} in einer Reihe zunehmend schwieriger fiktiver Exemplarwettstreite.');b[-1]=scene
tower['compositions']=[['membrane_guardian','energy_harvester','cellular_scout','symbiont','regenerator'],['phagocyte','membrane_breaker','cellular_trickster','signal_disruptor','molecular_controller'],['cellular_juggernaut','structural_defender','adaptive_survivor','osmotic_guardian','spore_defender'],['replicator','colony_architect','biofilm_guardian','dormant_specialist','evolutionary_specialist'],['micro_predator','phototroph','chemotroph','nutrient_specialist','cellular_scout']]
bounty=world['bounty'];bounty.update(set_id='microzone_pattern_set',set_name=g['sets']['microzone_pattern_set']['name'],backgrounds=list(SCENES),lead_classes=['membrane_guardian','structural_defender','symbiont','cellular_scout','signal_disruptor'],adjectives=[tr(n,d) for n,d in [('Prismatic','Prismatisch'),('Azure','Azur'),('Silver','Silbern'),('Amber','Bernstein'),('Luminous','Leuchtend'),('Quiet','Ruhig'),('Coherent','Kohärent'),('Linked','Verbunden')]],nouns=[tr(n,d) for n,d in [('Circle','Kreis'),('Field','Feld'),('Spiral','Spirale'),('Pattern','Muster'),('Layer','Schicht'),('Mesh','Netz'),('Current','Strömung'),('Lattice','Gitter')]])
for x,(n,d,desc,dd) in zip(bounty['tiers'].values(),rows('''Local Microzone|Lokale Mikrozone|Test a local collection in an abstract fictional resource contest.|Prüfe eine örtliche Sammlung in einem abstrakten fiktiven Ressourcenwettstreit.
Developed Microzone|Entwickelte Mikrozone|Meet a coordinated collection of developed fictional forms.|Triff eine koordinierte Sammlung entwickelter fiktiver Formen.
Legendary Microzone|Legendäre Mikrozone|Overcome a diverse coalition of exceptionally adapted RPG specimens.|Bestehe einen vielfältigen Verband außergewöhnlich angepasster RPG-Exemplare.''')):x.update(label=tr(n,d),description=tr(desc,dd))
# One exploration per habitat, describing only abstract fictional activities.
EX=rows('''droplet_exploration|Droplet Exploration|Tropfenerkundung|freshwater_droplet|Explore an open blue-green field of scattered abstract resource points.|Erkunde ein offenes blaugrünes Feld verteilter abstrakter Ressourcenpunkte.|600|1|1|1|nutrient_points,exploration_points,stability_points
deep_zone_exploration|Deep Zone Exploration|Tiefenzonenerkundung|deep_ocean_microzone|Explore dim indigo patterns and collect abstract discovery points.|Erkunde dunkle Indigomuster und sammle abstrakte Entdeckungspunkte.|1200|1|5|2|signal_points,focus_points,exploration_points
sunlit_exploration|Sunlit Exploration|Lichtzonenerkundung|sunlit_pond|Explore a luminous field of stylized glowing motifs.|Erkunde ein leuchtendes Feld stilisierter Lichtmotive.|1800|1|8|2|energy_reserve,focus_points,nutrient_points
soil_exploration|Soil Network Exploration|Bodennetzerkundung|soil_network|Navigate winding paths between abstract granular structures.|Durchquere gewundene Pfade zwischen abstrakten Kornstrukturen.|2400|2|12|2|structural_points,exploration_points,stability_points
moss_exploration|Moss Habitat Exploration|Mooslebensraumerkundung|moss_habitat|Discover layered green patterns in a tranquil fictional space.|Entdecke geschichtete grüne Muster in einem ruhigen fiktiven Raum.|3600|2|18|2|repair_points,stability_points,exploration_points
mineral_exploration|Mineral Surface Exploration|Mineraloberflächenerkundung|mineral_surface|Survey geometric facets and collect abstract structural points.|Erkunde geometrische Facetten und sammle abstrakte Strukturpunkte.|4800|2|22|3|structural_points,stability_points,adaptation_points
detritus_exploration|Organic Mosaic Exploration|Organisches Mosaik erkunden|organic_detritus|Explore scattered colored motifs in a symbolic resource zone.|Erkunde verstreute Farbmotive in einer symbolischen Ressourcenzone.|5400|3|28|3|nutrient_points,energy_reserve,repair_points
film_exploration|Floating Film Exploration|Schwebende Filmerkundung|floating_biofilm|Observe abstract overlapping networks and collect coordination points.|Beobachte abstrakte überlappende Netze und sammle Koordinationspunkte.|7200|3|35|3|coordination_points,cohesion_points,signal_points
ice_exploration|Ice Pocket Exploration|Eistaschenerkundung|ice_crystal_pocket|Explore a pale angular field and practise abstract stability.|Erkunde ein blasses kantiges Feld und übe abstrakte Stabilität.|9000|4|45|3|stability_points,adaptation_points,equilibrium_points
thermal_exploration|Thermal Zone Exploration|Thermische Zonenerkundung|thermal_microzone|Observe a contrasting gradient of violet and amber game art.|Beobachte einen kontrastierenden Farbverlauf violetter und bernsteinfarbener Spielkunst.|10800|4|55|3|energy_reserve,adaptation_points,repair_points
saline_exploration|Saline Mosaic Exploration|Salzmosaik-Erkundung|saline_basin|Navigate a quiet geometric field in a fictional microzone.|Durchquere ein ruhiges geometrisches Feld einer fiktiven Mikrozone.|14400|5|70|3|focus_points,equilibrium_points,stability_points
sediment_exploration|Sediment Layer Exploration|Sedimentschichterkundung|sediment_layer|Explore open channels between stacked symbolic structures.|Erkunde offene Kanäle zwischen geschichteten symbolischen Strukturen.|21600|6|90|3|cohesion_points,equilibrium_points,adaptation_points''')
world['expeditions']=[]
for i,(eid,n,d,scene,desc,dd,secs,rank,level,size,mat) in enumerate(EX):
 rank,level,size=int(rank),int(level),int(size)
 world['expeditions'].append(dict(id=eid,name=tr(n,d),description=tr(desc,dd),background=scene,kind=eid,seconds=int(secs),rank=rank,level=min(level,caps[rank]),size=size,reward={'promotion':3+i*2,'training':5+i*4,'materials':{m:2+i//2 for m in mat.split(',')},'tokens':{} if i<4 else {'standard' if i<8 else 'elite' if i<10 else 'rare':1}}))
rel=world['relationships'];rel['labels']={k:tr(n,d) for k,n,d in [('Acquaintances','Familiar Forms','Vertraute Formen'),('Friends','Complementary Forms','Ergänzende Formen'),('Rivals','Competing Forms','Konkurrierende Formen'),('Teammates','Exploration Partners','Erkundungspartner')]}
for x,(n,d) in zip(rel['contexts'],rows('''Shared Exploration|Gemeinsame Erkundung
Shared Microzone|Gemeinsame Mikrozone
Complementary Forms|Ergänzende Formen
Competing Forms|Konkurrierende Formen
Shared Development|Gemeinsame Entwicklung
Shared Signals|Gemeinsame Signale
Shared Habitat|Gemeinsamer Lebensraum
Exploration Partners|Erkundungspartner''')):x['name']=tr(n,d)
rel['training_routes']=['droplet_exploration','soil_exploration']
ch=world['challenges'];ch.update(limited_name=tr('Adaptability Trial','Anpassungsprüfung'),limited_description=tr('Win a contest without specimens above four stars.','Gewinne einen Wettstreit ohne Exemplare über vier Sternen.'),allegiance_name=tr('Biological Group Trial','Biogruppenprüfung'),allegiance_description=tr('Include at least two individuals from the featured game group.','Setze mindestens zwei Einheiten aus der ausgewählten Spielgruppe ein.'))
for x,(n,d,desc,dd) in zip(ch['weekly']['rotations']['limited'],rows('''Early Development|Frühe Entwicklung|Win with specimens no higher than four stars.|Gewinne mit Exemplaren von höchstens vier Sternen.
Steady Pattern|Stetes Muster|Win without the Replicator class.|Gewinne ohne die Replikatorklasse.
Pure Focus|Reiner Fokus|Win without protective layer adaptations.|Gewinne ohne Schutzschichtanpassungen.
The Coordinated|Die Koordinierten|Include at least one Cellular Scout.|Setze mindestens einen Zellspäher ein.''')):x.update(name=tr(n,d),description=tr(desc,dd))
ch['weekly']['rotations']['limited'][1]['restriction']={'excluded_classes':['replicator']};ch['weekly']['rotations']['limited'][2]['restriction']={'excluded_gear_categories':['protective_layer']};ch['weekly']['rotations']['limited'][3]['restriction']={'required_classes':['cellular_scout']}
for x,(n,d,desc,dd) in zip(ch['weekly']['rotations']['allegiance'],rows('''Shared Patterns|Gemeinsame Muster|Include two specimens of the featured game group.|Setze zwei Exemplare der ausgewählten Spielgruppe ein.
Kindred Forms|Verwandte Formen|All participants belong to the featured biological game group.|Alle Teilnehmer gehören der ausgewählten biologischen Spielgruppe an.
Many Forms|Viele Formen|Include at least three different biological game groups.|Setze mindestens drei unterschiedliche biologische Spielgruppen ein.''')):x.update(name=tr(n,d),description=tr(desc,dd))
world['quests']['rotation_salt']='microcosmos-discovery'
METRIC={'wins':('Rewarded contests won','Belohnte Wettstreite gewonnen'),'arena':('Microzone Arena victories','Mikrozonenarena-Siege'),'campaign':('Microcosmic Exploration victories','Siege in der Mikrokosmos-Erkundung'),'kills':('Opposing units that yielded','Gegnerische Einheiten, die aufgegeben haben'),'damage':('Abstract contest damage','Abstrakter Wettstreitschaden'),'uses':('Game ability activations','Spiel-Fähigkeitseinsätze'),'loot':('Adaptations earned','Verdiente Anpassungen'),'survival':('Endurance contest victories','Siege im Ausdauerwettstreit'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Apex encounter victories','Siege in Gipfelbegegnungen'),'raid':('Cooperative challenge victories','Siege in kooperativen Prüfungen'),'tower':('Evolutionary Ascent first clears','Erstabschlüsse des evolutionären Aufstiegs')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,d=METRIC[q['metric']];q.update(name=tr('Microcosmic Goal: '+n,'Mikrokosmosziel: '+d),label=tr(n,d))
ACH=rows('''First Specimen|Erstes Exemplar
Growing Collection|Wachsende Sammlung
Many Patterns|Viele Muster
Microcosmic Sanctuary|Mikrokosmoszuflucht
Legendary Form|Legendäre Form
Mythic Form|Mythische Form
Mixed Specializations|Gemischte Spezialisierungen
Every Specialization|Alle Spezialisierungen
Specimen Discovery|Exemplarentdeckung
Forms of the Microcosmos|Formen des Mikrokosmos
First Contest|Erster Wettstreit
Developed Forms|Entwickelte Formen
Acclaimed Group|Angesehene Gruppe
Legends of Microcosmos|Legenden des Mikrokosmos
Arena Achievement|Arenaerfolg
Unbroken Pattern|Ungebrochenes Muster
Adaptable Group|Anpassungsfähige Gruppe
Shared Stability|Gemeinsame Stabilität
First Droplet Explored|Erster Tropfen erkundet
Microcosmic Wanderer|Mikrokosmoswanderer
Across the Microzones|Durch die Mikrozonen
Equilibrium|Gleichgewicht
First Apex Encounter|Erste Gipfelbegegnung
Apex Expert|Gipfelexperte
First Cooperation Challenge|Erste Kooperationsprüfung
Cooperative Experts|Kooperationsexperten
Beyond the Droplet|Jenseits des Tropfens
Ascent Explorer|Aufstiegserkunder
Evolutionary Ascent|Evolutionärer Aufstieg
First Exploration|Erste Erkundung
Seasoned Explorer|Erfahrener Erkunder
Paths of Microcosmos|Pfade des Mikrokosmos
First Development|Erste Entwicklung
Development Expert|Entwicklungsexperte
Rising Potential|Aufstrebendes Potenzial
Awakened Potential|Erwachtes Potenzial
Microcosmic Veteran|Mikrokosmosveteran
Master of Equilibrium|Meister des Gleichgewichts
Hidden Potential|Verborgenes Potenzial
Master of Evolution|Meister der Evolution
Adaptation Collector|Anpassungssammler
Reserve Keeper|Vorratsbewahrer
Development Honor|Entwicklungsehre
Complete Adaptations|Vollständige Anpassungen''')
extra_metrics={'roster':('Individuals currently discovered','Derzeit entdeckte Individuen'),'max_rank':('Highest current specimen rank','Höchster aktueller Exemplarrang'),'classes':('Distinct classes discovered','Entdeckte unterschiedliche Klassen'),'generated':('Successful specimen discoveries','Erfolgreiche Exemplarentdeckungen'),'campaign_clear':('Unique campaign clearances','Unterschiedliche Kampagnenabschlüsse'),'boss_clear':('Unique boss clearances','Unterschiedliche Bossabschlüsse'),'raid_clear':('Unique cooperative challenge clearances','Unterschiedliche kooperative Prüfungsabschlüsse'),'tower_floor':('Highest Evolutionary Ascent floor','Höchste evolutionäre Aufstiegsstufe'),'expedition_claims':('Explorations completed','Abgeschlossene Erkundungen'),'training_total':('Evolutionary development completed','Abgeschlossene evolutionäre Entwicklung'),'promotions':('Rank advancements','Rangaufstiege'),'max_level':('Highest specimen level','Höchstes Exemplarlevel'),'talent_max':('Evolutionary talent progress','Evolutionärer Talentfortschritt'),'gear_upgrade':('Highest adaptation improvement','Höchste Anpassungsverbesserung'),'set_pieces':('Adaptation set pieces','Anpassungssatzteile'),'healing':('Team recovery during rewarded contests','Teamerholung in belohnten Wettstreiten')}
for q,(n,d) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,d);en,de=(METRIC|extra_metrics).get(q['metric'],(q['label'],q['label']));q['label']=tr(en,de)
 if q['id']=='classes_12':q['target']=24
 if q['id']=='boss_12':q['target']=16
 if q['metric']=='set_pieces':q['target']=min(4,q['target'])
 for k,d in [('Collection','Sammlung'),('Combat','Wettstreit'),('Campaign','Kampagne'),('Progression','Entwicklung'),('Equipment','Anpassungen'),('Exploration','Erkundung')]:tr(k,d)
w('world_rules',world)
prog=src('progression')
for x,(n,d) in zip(prog['token_definitions'],rows('''Standard Sample|Standardprobe
Uncommon Sample|Ungewöhnliche Probe
Rare Sample|Seltene Probe
Epic Sample|Epische Probe
Legendary Sample|Legendäre Probe
Mythic Sample|Mythische Probe''')):x['name']=tr(n,d)
prog['tier_names']=[tr(n,d) for n,d in [('First Samples','Erste Proben'),('Explorer','Erkunder'),('Microcosmic Observer','Mikrokosmosbeobachter'),('Seasoned Explorer','Erfahrener Erkunder'),('Pattern Collector','Mustersammler'),('Equilibrium Legend','Gleichgewichtslegende')]];w('progression',prog)
fame=src('fame');fame['label']=tr('Development Renown','Entwicklungsruf')
for x,(n,d,desc,dd) in zip(fame['tiers'],rows('''Unknown Specimen|Unbekanntes Exemplar|A newly discovered fictional game individual.|Ein neu entdecktes fiktives Spielindividuum.
Familiar Pattern|Vertrautes Muster|A specimen with recorded contest experience.|Ein Exemplar mit aufgezeichneter Wettstreiterfahrung.
Developed Form|Entwickelte Form|A specimen with extensive abstract game development.|Ein Exemplar mit umfangreicher abstrakter Spielentwicklung.
Refined Pattern|Verfeinertes Muster|A distinction for exceptional simulated progress.|Eine Auszeichnung für außergewöhnlichen simulierten Fortschritt.
Equilibrium Legend|Gleichgewichtslegende|An abstract distinction for exceptional game experience.|Eine abstrakte Auszeichnung für außergewöhnliche Spielerfahrung.''')):x.update(name=tr(n,d),description=tr(desc,dd))
w('fame',fame)
market=src('market');market['supplies'].update(name=tr('Abstract Reserve','Abstrakte Reserve'),description=tr('A bundle of fictional game resource points; not real substances.','Ein Bündel fiktiver Spielressourcenpunkte; keine realen Substanzen.'),materials={'nutrient_points':8,'energy_reserve':4,'stability_points':3,'signal_points':3,'focus_points':2,'structural_points':1});w('market',market)
catalog=dict(scenes=SC_PROMPTS,habitat_art={h:[SCENES[h],h,SC_PROMPTS[h]] for h in HABITATS},token_art={x['id']:[x['name'],f'Single centered stylized transparent circular specimen badge with {i+1} small luminous dots, abstract colored microscopy-inspired game emblem, dark blue-gray, no contents or labels'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Exploration Marks','Centered abstract trail of luminous dots in a dark ring'],'training':['Evolution Points','A single branching violet light symbol'],'promotion':['Growth Points','One ascending branching cyan geometric emblem'],'xp':['Experience','An ascending muted gold light ring'],'faction_credits':['Group Familiarity','One set of linked and overlapping translucent circles']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Microcosmic Goals','A peaceful turquoise microscopic-inspired abstract field with a soft glowing center'],'weekly':['Weekly Microcosmic Goals','A broad layered luminous abstract landscape of indigo, violet and dark teal'],'achievements':['Microcosmic Milestones','An expansive abstract geometric crystalline vista with cyan highlights'],'login':['Daily Discovery','Fresh translucent colored geometric discs on deep blue']},reward_scene='freshwater_droplet',login_description='Daily Discovery reward $index: one abstract circular translucent specimen emblem with a soft cyan glow.',talent_scene='light_field',shop_scenes={'market':'nutrient_mosaic','faction':'layered_mesh'},shop_art={'market':['Abstract Reserves',SC_PROMPTS['nutrient_mosaic']],'faction':['Biological Group Familiarity',SC_PROMPTS['layered_mesh']]},generic_default='freshwater_droplet')
ML={'guild-hall':('Microhabitat','freshwater_droplet'),'ludus':('Discovery','clear_pool'),'training':('Evolution','light_field'),'arena':('Microzone Arena','ripple_field'),'survival':('Endurance Challenge','dark_current'),'trial':('Fictional Specimen Encounters','grain_maze'),'championship':('Cooperative Challenges','layered_mesh'),'tower':('Evolutionary Ascent','mineral_surface')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in ML.items()}
catalog['challenge_art']={'daily-boss':['Daily Apex Encounter','prism_ridge',SC_PROMPTS['prism_ridge']],'weekly-limited':['Weekly Adaptability Trial','ripple_field',SC_PROMPTS['ripple_field']],'weekly-allegiance':['Weekly Biological Group Trial','layered_mesh',SC_PROMPTS['layered_mesh']]}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='freshwater_droplet',sceneImages={sid:'/api/modules/microcosmos/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/microcosmos/assets/preview.svg'))
# Original local vector fallback: atmospheric abstract microscopic shapes,
# deliberately not accurate micrographs or scientific diagrams.
A=MOD/'assets';A.mkdir(parents=True,exist_ok=True)
PALETTE={'freshwater_droplet':('#09142c','#12405a','#37c6c4','#5075b6'),'deep_ocean_microzone':('#101128','#171b4a','#7970c2','#3b6ea9'),'sunlit_pond':('#112e38','#2a6050','#82d78e','#e4c769'),'soil_network':('#18232c','#423d3d','#ab9269','#51c0b9'),'moss_habitat':('#0c2426','#1c5647','#54ca91','#a1b77a'),'mineral_surface':('#131e34','#293c59','#94bfde','#9489c6'),'organic_detritus':('#1b2b30','#554c36','#caa769','#62b9a2'),'floating_biofilm':('#111c38','#2c5360','#53c8c0','#a487cf'),'ice_crystal_pocket':('#101f3c','#426b96','#b5deef','#7ba6db'),'thermal_microzone':('#25172e','#633e50','#d29b70','#9973ca'),'saline_basin':('#14233e','#46677e','#b2d8e6','#64c7b5'),'sediment_layer':('#182832','#35444c','#9e856f','#56adac')}
def svg(sid):
 h=SC_HAB[sid];bg,mid,bright,accent=PALETTE[h];rr=random.Random(sid)
 p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="580" viewBox="0 0 1000 580" role="img"><title>{escape(SCENES[sid])}</title><defs><radialGradient id="bg"><stop stop-color="{mid}"/><stop offset="1" stop-color="{bg}"/></radialGradient><radialGradient id="glow"><stop stop-color="{bright}" stop-opacity=".5"/><stop offset="1" stop-color="{bright}" stop-opacity="0"/></radialGradient></defs><rect width="1000" height="580" fill="url(#bg)"/>']
 # Layered luminous surfaces with distinct geometric and curving motif families.
 for i in range(10):
  x=rr.randint(-80,1080);y=rr.randint(-60,640);r=rr.randint(60,200);p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#glow)" opacity=".42"/>')
 if h in ('mineral_surface','ice_crystal_pocket','saline_basin'):
  for i in range(20):
   x=rr.randint(0,1000);y=rr.randint(0,580);r=rr.randint(14,86);corners=rr.randint(4,7)
   pts=' '.join(f'{x+r*math.cos(z*math.tau/corners):.1f},{y+r*math.sin(z*math.tau/corners):.1f}' for z in range(corners))
   p.append(f'<polygon points="{pts}" fill="{mid}" fill-opacity=".4" stroke="{bright}" stroke-opacity=".44" stroke-width="2"/>')
 elif h in ('soil_network','organic_detritus','sediment_layer'):
  for i in range(26):
   x=rr.randint(0,1000);y=rr.randint(0,580);w=rr.randint(25,107);z=rr.randint(15,62)
   p.append(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{z}" fill="{mid}" stroke="{accent}" stroke-opacity=".42" opacity=".8"/>')
 elif h in ('floating_biofilm','moss_habitat'):
  for i in range(12):
   y=rr.randint(-50,630);c=rr.randint(80,240);p.append(f'<path d="M-50 {y}Q220 {y+c} 470 {y-20}T1050 {y+rr.randint(-90,90)}" fill="none" stroke="{bright}" opacity=".17" stroke-width="{rr.randint(7,32)}"/>')
   p.append(f'<path d="M-50 {y}Q220 {y+c} 470 {y-20}T1050 {y+rr.randint(-90,90)}" fill="none" stroke="{accent}" opacity=".43" stroke-width="2"/>')
 else:
  for i in range(17):
   x=rr.randint(-40,1040);y=rr.randint(-40,620);r=rr.randint(12,82);p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{bright}" stroke-width="{rr.randint(1,4)}" opacity=".37"/>')
 for i in range(100):
  x=rr.randint(0,1000);y=rr.randint(0,580);r=rr.choice([1,1.5,2,3]);p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{accent}" opacity="{rr.uniform(.12,.75):.2f}"/>')
 p.append('</svg>');return ''.join(p)
for sid in SCENES:(A/(sid+'.svg')).write_text(svg(sid))
preview=svg('freshwater_droplet').replace('</svg>','<rect x="30" y="406" rx="18" width="940" height="144" fill="#09142c" opacity=".9"/><text x="500" y="473" text-anchor="middle" fill="#a0efe9" font-family="sans-serif" font-size="54" font-weight="700">MICROCOSMOS</text><text x="500" y="511" text-anchor="middle" fill="#b3a5db" font-family="sans-serif" font-size="21" letter-spacing="5">INVISIBLE FRONTIERS</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><rect width="160" height="160" rx="32" fill="#101b33"/><circle cx="80" cy="80" r="63" stroke="#70d7d2" stroke-width="3" fill="none"/><circle cx="80" cy="80" r="39" fill="#2c6e78" stroke="#a2e8e2" stroke-width="4"/><circle cx="80" cy="80" r="19" fill="#79ccc2" opacity=".62"/><g fill="#a595de"><circle cx="44" cy="45" r="8"/><circle cx="122" cy="48" r="7"/><circle cx="37" cy="114" r="7"/><circle cx="118" cy="117" r="9"/></g><path d="M80 17V37M80 123v20M17 80h20M123 80h20" stroke="#70d7d2" stroke-width="3"/></svg>')
# Translate visible catalog headings too; prompt content remains English for FLUX.
for n,d in rows('''Exploration Marks|Erkundungsmarken
Evolution Points|Evolutionspunkte
Growth Points|Wachstumspunkte
Experience|Erfahrung
Group Familiarity|Gruppenvertrautheit
Daily Microcosmic Goals|Tägliche Mikrokosmosziele
Weekly Microcosmic Goals|Wöchentliche Mikrokosmosziele
Microcosmic Milestones|Mikrokosmosmeilensteine
Daily Discovery|Tägliche Entdeckung
Abstract Reserves|Abstrakte Reserven
Biological Group Familiarity|Vertrautheit biologischer Gruppen
Microhabitat|Mikrohabitat
Discovery|Entdeckung
Evolution|Evolution
Microzone Arena|Mikrozonenarena
Endurance Challenge|Ausdauerprüfung
Fictional Specimen Encounters|Fiktive Exemplarwettstreite
Cooperative Challenges|Kooperative Prüfungen
Evolutionary Ascent|Evolutionärer Aufstieg
Daily Apex Encounter|Tägliche Gipfelbegegnung
Weekly Adaptability Trial|Wöchentliche Anpassungsprüfung
Weekly Biological Group Trial|Wöchentliche Biogruppenprüfung'''):tr(n,d)
write(DATA/'de.json',DE)
print('MICRO:',len(V),'variants',len(SCENES),'scenes',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m['encounter']) for c in campaign for m in c['missions']),'encounters',len(bos),'bosses',len(raids),'raids',len(g['sets']),'sets',len(eq),'bases and catalog entries',len(craft['recipes']),'focus recipes',len(world['expeditions']),'routes')
