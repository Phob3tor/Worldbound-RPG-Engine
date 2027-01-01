"""Generate the original Wild Dominion wilderness, adaptations, and activity data."""
from pathlib import Path
import copy, json, re, sys, random, math
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/'modules/wild-dominion'; SRC=ROOT/'modules/ashes-of-humanity'; DATA=ROOT/'scripts/wild_world_data'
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
HAB=rows('''savanna|Savanna|Savanne|Golden grasses and scattered acacias; vast sunny plains and distant hills|acacia_grove|Acacia Grove|Akazienhain|A cluster of broad umbrella acacias with mottled shade and amber grass|waterhole|Waterhole|Wasserstelle|A peaceful shallow waterhole surrounded by dry golden grass
tropical_rainforest|Tropical Rainforest|Tropischer Regenwald|Layered green tropical foliage, broad leaves and warm filtered sun|canopy|Forest Canopy|Baumkronendach|High rainforest branches, dense green leaves and shafts of golden sunlight|forest_floor|Forest Floor|Waldboden|Humid forest floor with leaf litter, moss and curled fern fronds
tundra|Tundra|Tundra|Treeless polar tundra, pale lichen-covered rocks and a low silver sky|ice_edge|Ice Edge|Eisgrenze|Broken sea ice along clear cold blue water under arctic light|snowfield|Snowfield|Schneefeld|Open soft snow with low rocky ridges under a winter sky
desert|Desert|Wüste|Broad sandy desert with low dunes and heat-hazed rocky hills|dune_basin|Dune Basin|Dünental|Wind-shaped sand dunes around a sheltered hollow in amber twilight|rocky_wadi|Rocky Wadi|Felsenwadi|Dry stony ravine with narrow bands of shade and sparse shrubs
deciduous_forest|Deciduous Forest|Laubwald|Mature deciduous woodland with broad leaves and mossy tree trunks|woodland_clearing|Woodland Clearing|Waldlichtung|Sunny broad-leaved forest clearing, low grass and mossy roots|oak_glade|Oak Glade|Eichenhain|Old oak trees shelter acorns, ferns and patches of patterned sunlight
coniferous_forest|Coniferous Forest|Nadelwald|Tall dense evergreen forest and a thick carpet of pine needles|pine_ridge|Pine Ridge|Kiefernkamm|Sloping pine forest with granite boulders and distant blue valleys|needle_floor|Needle Floor|Nadelboden|Forest floor covered with golden brown pine needles and moss
mountains|Mountains|Gebirge|Steep natural rocky mountain slopes and a distant hazy horizon|alpine_meadow|Alpine Meadow|Almwiese|Colorful low alpine vegetation below a rugged mountain ridge|rocky_pass|Rocky Pass|Felspass|Narrow natural mountain pass between weathered rock outcrops
marsh|Marsh|Sumpf|Quiet wetland, shallow water, dense reeds and pale green reflections|reedbed|Reedbed|Schilfbett|Tall reeds beside flat still water and dark mud banks|wetland_pool|Wetland Pool|Sumpfteich|Small clear wetland pool encircled by thick green wetland plants
river|River Valley|Flusslandschaft|A natural winding river between grassy banks and woodland|riverbank|Riverbank|Flussufer|Slow clear river beside a moss-covered stony bank|river_island|River Island|Flussinsel|Small lush river island surrounded by shimmering moving water
grassland|Grassland|Grasland|Wide windswept grasses with distant rolling hills|meadow|Meadow|Wiese|Wildflowers and knee-high grasses under early morning sun|grassland_edge|Grassland Edge|Graslandrand|Open mixed grassland meeting a line of low woodland shrubs
coast|Coast|Küste|Natural rocky shoreline with blue-green sea and sea foam|tidal_pool|Tidal Pool|Gezeitentümpel|Clear tranquil tidal pools between dark rounded rocks|coastal_cliff|Coastal Cliff|Küstenklippe|Weathered coastal rock faces above crashing sea and clear air
caves|Caves|Höhlensystem|Natural dark limestone cave opening into a forested ravine|limestone_cave|Limestone Cavern|Kalksteinhöhle|Deep limestone cave, rounded formations, soft light from the distant entrance|burrow_entrance|Burrow Entrance|Baueingang|Small natural earthen burrow opening under roots and low green growth''')
HABITATS={};SCENES={};SC_PROMPTS={};SC_HAB={}
for row in HAB:
 h=row[0];Hs=[]
 for i in range(0,12,4):
  s,n,d,p=row[i:i+4];SCENES[s]=tr(n,d);SC_PROMPTS[s]=p+'. Wide natural landscape photography, unoccupied scene, no animals, humans, buildings or text.';SC_HAB[s]=h;Hs.append(s)
 HABITATS[h]=Hs
# Each chapter tells a distinct seasonal challenge. Individual contests cease when opponents yield.
CH=[
 ('awakening_wild','The Awakening Wild','Das Erwachen der Wildnis','Spring brings new territories and overlapping trails. Animals discover open routes to food and shelter through harmless contests.','Der Frühling bringt neue Reviere und sich kreuzende Pfade. Tiere entdecken im spielerischen Wettstreit freie Wege zu Nahrung und Schutz.',rows('''First Footprints|Erste Spuren|woodland_clearing|Explore a sheltered clearing where a small group is practising its defenses.|Erkunde eine geschützte Lichtung, auf der eine kleine Gruppe ihre Verteidigung übt.
Under the Old Oak|Unter der alten Eiche|oak_glade|Learn to cooperate when several animals seek the same patch of shade.|Lerne zusammenzuarbeiten, wenn mehrere Tiere denselben Schattenplatz suchen.
Meadow Paths|Wiesenpfade|meadow|Follow overlapping trails through tall grass and test your team’s awareness.|Folge sich kreuzenden Spuren im hohen Gras und prüfe die Aufmerksamkeit deines Teams.
The Burrow Boundary|Die Baugrenze|burrow_entrance|Face cautious residents defending the edge of their shelter without harming them.|Stelle dich vorsichtigen Bewohnern an der Grenze ihres Unterschlupfs, ohne sie zu verletzen.
Flint's Clearing|Flints Lichtung|deciduous_forest|Meet an unusually tenacious beagle in a final friendly territorial contest.|Begegne einem ungewöhnlich hartnäckigen Beagle in einem letzten freundschaftlichen Revierwettstreit.''')),
 ('beneath_canopy','Beneath the Canopy','Unter dem Kronendach','Rain and dense foliage reward watchfulness, stealth and mobility. No single form dominates every forest niche.','Regen und dichtes Laub belohnen Wachsamkeit, Tarnung und Mobilität. Keine Körperform beherrscht jede Waldnische.',rows('''The Leaf Litter|Die Laubstreu|forest_floor|Watch for small agile animals crossing the damp litter.|Achte auf kleine flinke Tiere in der feuchten Laubschicht.
Branches Above|Äste über uns|canopy|Anticipate opponents who approach from higher branches.|Erwarte Gegner, die sich aus höheren Ästen nähern.
The Green Veil|Der grüne Schleier|tropical_rainforest|Use attention and coordination where foliage obscures movement.|Nutze Aufmerksamkeit und Koordination, wo Blätter Bewegungen verbergen.
Mossy River Bend|Moosige Flussbiegung|riverbank|Contest a shaded resting site near the water’s edge.|Bestreite einen Wettstreit um einen schattigen Ruheplatz am Wasser.
Jade in the Leaves|Jade im Laub|tropical_rainforest|Face an experienced jaguar that specializes in brief bursts of pressure.|Begegne einem erfahrenen Jaguar, der kurze intensive Vorstöße beherrscht.''')),
 ('shadows_savannah','Shadows of the Savannah','Schatten der Savanne','As the grass dries, every team must conserve effort while sharing access to shade and water.','Während das Gras trocknet, müssen alle Teams Kraft sparen und Schatten sowie Wasser teilen.',rows('''Morning on the Plain|Morgen in der Ebene|savanna|Test endurance under the broad open sky.|Prüfe deine Ausdauer unter dem weiten Himmel.
Beneath the Acacias|Unter den Akazien|acacia_grove|Approach vigilant groups resting beneath the scattered trees.|Nähere dich wachsamen Gruppen unter den verstreuten Bäumen.
Water without Borders|Wasser ohne Grenzen|waterhole|Balance protection and mobility in a contest over a safe drinking spot.|Halte Schutz und Mobilität im Wettstreit um eine sichere Trinkstelle im Gleichgewicht.
Dust in the Grass|Staub im Gras|grassland|Learn to anticipate sudden movement across the open grass.|Lerne plötzliche Bewegungen im offenen Gras vorauszusehen.
Sable at the Waterhole|Sable an der Wasserstelle|waterhole|Face a remarkable African elephant whose composure rivals its strength.|Begegne einem bemerkenswerten Afrikanischen Elefanten, dessen Ruhe seiner Kraft ebenbürtig ist.''')),
 ('frozen_north','Kingdom of the Frozen North','Königreich des gefrorenen Nordens','A short northern day favors efficient movement and carefully managed reserves.','Ein kurzer Nordtag begünstigt effiziente Bewegung und sorgfältig verwaltete Reserven.',rows('''The Pine Wind|Der Kiefernwind|coniferous_forest|Explore cold evergreen woodland and practise steady teamwork.|Erkunde kalten Nadelwald und übe beständige Zusammenarbeit.
Tracks in the Snow|Spuren im Schnee|snowfield|Recognize the movement of fast opponents in white surroundings.|Erkenne die Bewegung schneller Gegner in weißer Umgebung.
Lichen and Stone|Flechte und Stein|tundra|Manage your reserves on a treeless windswept plain.|Verwalte deine Reserven auf einer baumlosen windigen Ebene.
At the Ice Edge|An der Eisgrenze|ice_edge|Face a cautious gathering beside cold water.|Begegne einer vorsichtigen Gruppe am kalten Wasser.
Northwind's Rest|Northwinds Ruhe|ice_edge|Challenge a mature polar bear whose steady defense rewards patience.|Fordere einen ausgewachsenen Eisbären heraus, dessen beständige Verteidigung Geduld verlangt.''')),
 ('burning_sands','The Burning Sands','Die brennenden Sande','Heat and scarcity challenge resourceful teams. Dawn and dusk offer brief windows for exploration.','Hitze und Knappheit fordern einfallsreiche Teams. Morgengrauen und Dämmerung bieten kurze Zeiten für Erkundung.',rows('''Desert Dawn|Wüstendämmerung|desert|Set out under cool early light and practise efficient movements.|Brich im kühlen Morgenlicht auf und übe effiziente Bewegungen.
Echoes in the Wadi|Echos im Wadi|rocky_wadi|Observe animals sheltering beside the rocky walls.|Beobachte Tiere im Schutz der Felswände.
Dune Crossing|Dünenquerung|dune_basin|Balance agility and endurance across open sand.|Halte Beweglichkeit und Ausdauer auf offenem Sand im Gleichgewicht.
A Place of Shade|Ein Schattenplatz|rocky_wadi|Face small defensive specialists resting in a patch of shade.|Begegne kleinen Verteidigungsspezialisten an einem Schattenplatz.
Copper in the Sand|Copper im Sand|dune_basin|Meet an exceptionally vigilant desert scorpion in an abstract test of timing.|Begegne einem außergewöhnlich wachsamen Wüstenskorpion in einem abstrakten Timingwettstreit.''')),
 ('marshland_sovereigns','Marshland Sovereigns','Herrscher des Sumpfes','Seasonal water levels transform the landscape. Swimming and cautious footing offer different advantages.','Saisonale Wasserstände verändern die Landschaft. Schwimmen und vorsichtiger Tritt bieten unterschiedliche Vorteile.',rows('''The Reed Line|Die Schilfgrenze|reedbed|Follow a narrow path through tall reeds.|Folge einem schmalen Pfad durch hohes Schilf.
Quiet Pool|Stiller Teich|wetland_pool|Observe amphibious residents near their sheltered pool.|Beobachte amphibische Bewohner an ihrem geschützten Teich.
The Slow Current|Die langsame Strömung|river|Test cooperation against animals at ease in moving water.|Prüfe Zusammenarbeit gegen Tiere, die sich in fließendem Wasser wohlfühlen.
Salt and Fresh Water|Salz- und Süßwasser|tidal_pool|Explore a new coastal niche and face evasive residents.|Erkunde eine neue Küstennische und begegne ausweichenden Bewohnern.
Stillwater's Turn|Stillwaters Wendung|marsh|Confront a Nile crocodile whose natural aquatic agility makes it a demanding opponent.|Stelle dich einem Nilkrokodil, dessen natürliche Beweglichkeit im Wasser es zu einem anspruchsvollen Gegner macht.''')),
 ('echoes_mountains','Echoes of the Mountains','Echos der Berge','The narrowing trails reward steady footing and alertness, while cliffs and caves reveal varied forms of movement.','Schmale Pfade belohnen Trittsicherheit und Wachsamkeit; Klippen und Höhlen offenbaren vielfältige Bewegungsformen.',rows('''Pine Ridge Ascent|Aufstieg am Kiefernkamm|pine_ridge|Challenge coordinated forest groups near the rising foothills.|Fordere koordinierte Waldgruppen am Fuß der Berge heraus.
The Alpine Flowers|Die Alpenblumen|alpine_meadow|Meet agile animals adapted to rocky meadows.|Begegne flinken Tieren in felsigen Almwiesen.
Cavern Echo|Höhlenecho|limestone_cave|Practise awareness in dim surroundings where many senses matter.|Übe Wachsamkeit im Halbdunkel, in dem viele Sinne zählen.
Wind over the Cliff|Wind über der Klippe|coastal_cliff|Prepare for aerial opponents near the coastal cliffs.|Bereite dich auf fliegende Gegner an den Küstenklippen vor.
Highwing's Descent|Highwings Abstieg|mountains|Face a golden eagle whose timing tests every ground-based team.|Begegne einem Steinadler, dessen Timing jedes bodengebundene Team fordert.''')),
 ('dominion_wild','Dominion of the Wild','Herrschaft der Wildnis','Seasonal migrations bring many animals together. The final contests reward adaptability rather than any one size or form.','Saisonale Wanderungen bringen viele Tiere zusammen. Die letzten Wettstreite belohnen Anpassungsfähigkeit statt einer einzigen Größe oder Form.',rows('''Open Horizons|Offene Horizonte|grassland_edge|Face a diverse group gathering at the edge of the plain.|Begegne einer vielfältigen Gruppe am Rand der Ebene.
The Island Meeting|Treffen auf der Insel|river_island|Work around varied movements beside the water.|Passe dich an vielfältige Bewegungen am Wasser an.
A Thousand Scents|Tausend Düfte|needle_floor|Combine your senses and defenses in thick woodland.|Verbinde Sinne und Verteidigung im dichten Wald.
The Granite Crossing|Die Granitpassage|rocky_pass|Overcome a final coordinated challenge in the mountain pass.|Bestehe einen letzten koordinierten Wettstreit im Gebirgspass.
The Quiet Apex|Der stille Gipfel|grassland|Meet an experienced group led by a gray wolf in a final test of adaptable teamwork.|Begegne einer erfahrenen Gruppe unter Führung eines Grauwolfs im letzten Test anpassungsfähiger Zusammenarbeit.'''))]
# Bosses are fictional individual animals, not mythical species or supernatural forms.
BOS=rows('''flint|Flint|Flint|deciduous_forest|canids|beagle|territorial_defender|Adult tricolor beagle, black saddle, tan head and white chest, distinctive long floppy ears, alert standing pose on four legs|physical|purge|feedback
jade|Jade|Jade|tropical_rainforest|felids|jaguar|ambusher|Adult jaguar with tawny coat, dark rosettes with central spots, robust feline head and muscular quadrupedal body, low natural poised stance|claw|debuff|strike
sable|Sable|Sable|waterhole|giants|african_bush_elephant|guardian|Adult African elephant with broad ears, long trunk and natural ivory tusks, viewed full body on four pillar-like legs|impact|shield|pulse
northwind|Northwind|Northwind|ice_edge|bears|polar_bear|endurance_hunter|Adult polar bear with cream white dense fur, broad black nose and sturdy natural quadrupedal anatomy beside ice|physical|repair|purge
copper|Copper|Copper|dune_basin|arthropods|deathstalker|venomous|Adult desert scorpion with eight jointed walking legs, paired pincers, segmented abdomen and curved segmented tail, natural proportions and muted sand coloration|venom|pulse_debuff|feedback
stillwater|Stillwater|Stillwater|marsh|scaled_predators|nile_crocodile|apex_predator|Adult Nile crocodile in shallow water, elongated snout, rugged olive-brown scales, broad tail and four short natural reptile limbs|bite|debuff|strike
highwing|Highwing|Highwing|mountains|birds_of_prey|golden_eagle|aerial_hunter|Adult golden eagle, brown plumage with golden nape, broad feathered wings, natural talons and hooked beak, gliding over a mountain slope|piercing|resource_drain|strike
storm|Storm|Storm|grassland|canids|mexican_wolf|pack_hunter|Adult Mexican gray wolf with mottled gray-tan and cream fur, pointed ears and bushy tail, natural stance on four limbs|bite|debuff|pulse
thorn|Thorn|Thorn|oak_glade|small_mammals|european_hedgehog|territorial_defender|Adult European hedgehog with rounded back of short brown and cream quills, pointed muzzle and four small paws, naturally curled posture|abrasion|feedback|shield
bramble|Bramble|Bramble|grassland_edge|suids|wild_boar|berserker|Adult wild boar with dense coarse dark brown bristles, long snout, visible natural tusks and sturdy four-legged stance|impact|pulse|strike
rush|Rush|Rush|riverbank|mustelids|eurasian_otter|scout|Adult river otter with glossy dark brown fur, streamlined body, webbed feet and long tail resting naturally beside water|physical|purge|resource_drain
coilmist|Coilmist|Coilmist|wetland_pool|serpents|green_anaconda|constrictor|Adult green anaconda, long naturally coiled limbless body with dark oval spots on olive-green scales, near wetland vegetation|constriction|debuff|feedback
ember|Ember|Ember|grassland|marsupials|red_kangaroo|disruptor|Adult red kangaroo with reddish tan coat, large hind limbs, smaller forelimbs and thick balancing tail, standing in natural marsupial posture|impact|pulse|shield
granite|Granite|Granite|forest_floor|primates|mountain_gorilla|juggernaut|Adult mountain gorilla, robust natural great ape proportions, black fur and mature silver-gray back, resting in a natural quadrupedal knuckle-walking pose|impact|shield|strike
dew|Dew|Dew|reedbed|amphibians|european_tree_frog|trickster|Adult green tree frog with moist smooth skin, naturally folded limbs, rounded toe pads and prominent eyes on a broad leaf|physical|purge|debuff
cinder|Cinder|Cinder|limestone_cave|arthropods|giant_huntsman_spider|ambusher|Adult giant huntsman spider, naturally flattened brown body, eight long laterally splayed jointed legs, naturally resting on a limestone wall, complete nonhumanoid spider silhouette|claw|debuff|purge''')
# resolve actual species/type from the core author's data, cycling deterministically
# only through species native to the scene and classes compatible with its subtype.
species=dst('species');classes={c['id']:c for c in dst('classes')};factions=dst('factions');compat=dst('compatibility')
rarity=dst('rarity') if (MOD/'content/rarity.json').exists() else src('rarity');caps={x['rank']:x['max_level'] for x in rarity}
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
CAND={'species':species,'classes':list(classes.values()),'factions':factions,'compatibility':compat,'groupings':dst('groupings') if (MOD/'content/groupings.json').exists() else []}
if (MOD/'content/anatomy.json').exists():CAND['anatomy']=dst('anatomy')
def get_form(s):
 f=s.get('forms',[{'value':'Natural'}])[0];return f['value'] if isinstance(f,dict) else f
def habitats(s):
 for k in ('habitat_ids','habitats','preferred_habitats','natural_habitats'):
  if k in s:return s[k]
 for key in ('biology','animal','animal_profile','anatomy','taxonomy'):
  if isinstance(s.get(key),dict):
   h=habitats(s[key])
   if h:return h
 return []
def slots(s):
 for k in ('natural_slots','slots'):
  if isinstance(s.get(k),list):return s[k]
 for k in ('biology','animal','animal_profile','anatomy','taxonomy'):
  if isinstance(s.get(k),dict):
   h=slots(s[k])
   if h:return h
 return []
def variants():
 return [(f,s) for f,p in species.items() for s in p['subtypes']]
V=variants();assert len(V)>=250,len(V)
def find_variant(f,needle):
 tokens=needle.split('_'); opts=species[f]['subtypes']
 for s in opts:
  if s['id'].endswith('_'+needle) or s['id']==needle:return s
 ranked=sorted(opts,key=lambda s:sum(t in slug(s.get('name',s['id'])) for t in tokens),reverse=True)
 assert sum(t in slug(ranked[0].get('name',ranked[0]['id'])) for t in tokens)>0,(f,needle,[s['id'] for s in opts])
 return ranked[0]
def pick_class(f,s,preferred=None,seed=0):
 c=sorted(candidates(f,s['id'],data=CAND));assert c,(f,s['id'])
 return preferred if preferred in c else c[seed%len(c)]
def pick_variant(scene,seed):
 v=[(f,s) for f,s in V if SC_HAB[scene] in habitats(s)]
 assert v,(scene,'missing native fauna')
 return v[seed%len(v)]
def animal_name(s):return s.get('name',s['id'].split('_',1)[-1].replace('_',' ').title())
def appearance(s):
 return f'Adult {animal_name(s)}, {s.get("portrait_hint",s.get("traits",""))}; naturally proportioned complete animal in a relaxed natural pose; fully non-anthropomorphic wildlife; no clothing, tools or accessories.'
COL=['#738457','#537a51','#b69965','#819dad','#bd9868','#698a76','#8c938f','#7d814f']
MECH={'shield':('Protective posture','Schutzstellung',.065),'repair':('Measured rest','Erholsamer Rückzug',.04),'strike':('Determined advance','Entschlossener Vorstoß',.065),'pulse':('Broad territorial display','Weite Revierdemonstration',.045),'feedback':('Retaliatory posture','Konterstellung',.055),'pulse_debuff':('Disorienting display','Verwirrende Demonstration',.035),'debuff':('Intimidating display','Einschüchternde Demonstration',1),'purge':('Regained composure','Wiedererlangte Ruhe',1),'resource_drain':('Extended pressure','Anhaltender Druck',1)}
bos=[]
for i,(id,n,d,scene,f,needle,preferred,portrait,typ,phase2,phase3) in enumerate(BOS):
 s=find_variant(f,needle);cls=pick_class(f,s,preferred,i)
 # A boss minion is a separate, naturally co-occurring compatible animal.
 mf,ms=pick_variant(scene,84+i*17);mc=pick_class(mf,ms,None,i);rank=min(6,2+i//3);lev=min(caps[rank],5+i*9)
 phases=[]
 for ph,mech,threshold in [(0,'shield',1),(1,phase2,.66),(2,phase3,.33)]:
  mn,md,pow=MECH[mech];nm=tr(mn,md);desc=tr(mn+' every third turn. Anticipate the displayed posture.',md+' in jeder dritten Runde. Achte auf die angekündigte Haltung.')
  p=dict(name=nm,threshold=threshold,mechanic=mech,power=pow,description=desc,telegraph=desc,defense=[1.05,1.02,.92][ph],attack=[1,1.05,1.1][ph],initiative=[1,1.02,1.04][ph],theme=typ)
  if mech in ['strike','pulse','pulse_debuff','feedback']:p['damage_type']=typ
  if mech in ['debuff','pulse_debuff']:p['status']='poisoned' if typ=='venom' else 'exposed'
  if mech=='resource_drain':p['resource']='stamina'
  phases.append(p)
 n=tr(n,d);desc=tr(f'{n}, an experienced {animal_name(s)}, presents a distinct natural challenge at {SCENES[scene]}. The encounter ends when the animals yield.',f'{d} ist ein erfahrenes Tier in {DE[SCENES[scene]]} und bietet eine besondere natürliche Herausforderung. Die Begegnung endet, sobald die Tiere aufgeben.')
 bos.append(dict(id='wild_'+id,name=n,description=desc,background=scene,color=COL[i%8],archetype=cls,faction_id=f,subtype=s['id'],form=get_form(s),rank=rank,level=lev,hp_factor=round(1.7+i*.035,3),attack_factor=round(.92+i*.008,3),minion_archetype=mc,minion_faction_id=mf,minion_subtype=ms['id'],minion_form=get_form(ms),portrait_hint=portrait+'. A complete naturally proportioned animal; no clothing or human-like body.',portrait_subject_override=True,set_id='wild_'+id+'_instinct',set_name=tr(n+' Instinct',d+'-Instinkt'),resistances={typ:.12,'physical' if typ!='physical' else 'impact':-.06},phases=phases,gender='male' if id=='granite' or not i%2 else 'female',minion_gender='male'))
w('bosses',bos)
FIRST=['Echo','Fern','Ash','Pebble','Reed','Pine','Thistle','Frost','Rain','Moss','River','Juniper','Acorn','Birch','Cloud','Willow','Stone','Talon','Lark','Dawn','Breeze','Cinder','Sage','Sparrow','Ivy','Quartz','Mist','Silt','Leaf','Dusk','Hazel','Flare','Aster','Drift','Clover','Brook','Chalk','Slate','Ridge','Mica','Dust','Soot','Cricket','Berry','Rill','Honey','Cedar','Shale','Sedge','Spruce','Rush']
campaign=[];used=set()
for ci,(chid,title,de,story,destory,missions) in enumerate(CH):
 tr(title,de);tr(story,destory);out=[]
 for mi,(mname,mde,scene,mstory,mdestory) in enumerate(missions):
  tr(mname,mde);tr(mstory,mdestory)
  level=1+ci*14+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(r for r,maxl in caps.items() if maxl>=level));size=min(5,2+ci//2+(mi>=2));enc=[]
  for j in range(size):
   i=ci*101+mi*19+j*11;f,s=pick_variant(scene,i);cls=pick_class(f,s,None,i)
   root=FIRST[i%len(FIRST)];suffixes=['trail','crest','shade','whisper','glow','stride','drift','mist','step','bloom','breeze','ridge','song','brook','field','dawn']
   nm=root
   # Atmospheric mononyms only, with distinct meaningful compounds when roots
   # reoccur; reserve every boss name to avoid reusing fictional individuals.
   k=i%len(suffixes)
   while nm in used or nm in {b['name'] for b in bos}:
    suffix=suffixes[k%len(suffixes)];k+=1
    if suffix in root.lower() or root.lower() in suffix:continue
    nm=root+suffix
    if k-i%len(suffixes)>len(suffixes):root=FIRST[(FIRST.index(root)+1)%len(FIRST)]
   used.add(nm)
   enc.append(dict(name=nm,faction_id=f,archetype=cls,appearance=appearance(s),portrait_subject_override=True,level=max(1,level-j%2),gender='female' if i%2 else 'male',subtype=s['id'],form=get_form(s)))
  row=dict(id=slug(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*12+mi*3,background=scene,difficulty='normal' if ci<4 else 'hard',round_limit=48+ci*3,encounter=enc)
  if mi==4:
   b=bos[ci];enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],subtype=b['subtype'],form=b['form'],resistances=b['resistances'],portrait_subject_override=True)
   row['boss']=dict(hp_factor=round(1.12+ci*.023,3),attack_factor=round(.9+ci*.01,3),phases=copy.deepcopy(b['phases']))
  out.append(row)
 campaign.append(dict(id=chid,name=title,story=story,color=COL[ci],background=missions[0][2],missions=out))
w('campaign',campaign)
RA=rows('''cavern_circle|Cavern Circle|Höhlenkreis|15
canopy_challenge|Canopy Challenge|Kronendachprüfung|1
watering_place|The Watering Place|Die Trinkstelle|2
winter_encounter|Winter Encounter|Winterbegegnung|3
dune_watch|Dune Watch|Dünenwache|4
river_challenge|River Challenge|Flussprüfung|11
cliff_circle|Cliff Circle|Klippenkreis|6
open_land_trial|Open Land Trial|Prüfung der offenen Lande|7''')
raids=[]
for i,(rid,name,de,idx) in enumerate(RA):
 b=bos[int(idx)];tr(name,de);stages=[]
 for j,(stname,stde) in enumerate([('Approach','Annäherung'),('Territory Contest','Revierwettstreit'),('Final Encounter','Letzte Begegnung'),('Experienced Opponents','Erfahrene Gegner')][:3+(i%2)]):
  nm=tr(name+': '+stname,de+': '+stde);level=min(140,5+i*14+j*3);rank=max(min(6,2+i//2),next(r for r,maxl in caps.items() if maxl>=level))
  st=dict(id=f'{rid}_stage_{j+1}',name=nm,description=tr(f'{stname} within {SCENES[b["background"]]}; coordinate your animals before advancing.',f'{stde} in {DE[SCENES[b["background"]]]}; koordiniere deine Tiere vor dem Vorrücken.'),background=b['background'],rank=rank,level=level,size=min(5,2+i//3+(j==1)),difficulty='normal' if i<2 else 'hard',round_limit=50+i*2,recovery=0 if j==0 else .15,modifiers=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','supply']][j])
  if j==2:st.update(boss_id=b['id'],boss_tier='street')
  if j==3:st.update(boss_id=b['id'],boss_tier='elite')
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=tr(f'A cooperative series of wilderness contests culminating in an encounter with {b["name"]}.',f'Eine kooperative Reihe von Wildniswettstreiten mit einer abschließenden Begegnung mit {b["name"]}.'),background=b['background'],color=b['color'],set_name=tr(name+' Instinct',de+'-Instinkt'),set_id=rid+'_set',reward=140+30*i,stages=stages))
w('raids',raids)
# Natural adaptations are abstract capacities expressed by symbolic badges.
# No equipment depicts a removed body part, garment or object carried by an animal.
SL=rows('''teeth|Dentition|Gebiss|a stylized curved bite-mark motif|Firm Bite:Kräftiger Biss;Secure Grip:Sicherer Griff;Efficient Bite:Effizienter Biss;Tough Dentition:Robustes Gebiss;Measured Pressure:Dosierter Druck|attack,status_accuracy
claws|Claws|Krallen|three abstract curved scratch lines in a circular motif|Powerful Claws:Kräftige Krallen;Steady Grip:Stabiler Halt;Quiet Footing:Leiser Tritt;Climbing Hold:Kletterhalt;Precise Contact:Präziser Kontakt|attack,accuracy
beak|Beak|Schnabel|a geometric triangular beak silhouette motif|Precision Peck:Präzises Picken;Strong Beak:Kräftiger Schnabel;Steady Bite:Sicherer Schnabelgriff;Efficient Feed:Effiziente Nahrungsaufnahme;Quick Reach:Schnelle Reichweite|attack,initiative
fur|Fur|Fell|a repeating wavy fur texture inside a circle|Dense Fur:Dichtes Fell;Water-Shedding Coat:Wasserabweisendes Fell;Thermal Insulation:Wärmeisolierung;Soft Footfall:Sanfter Tritt;Seasonal Undercoat:Saisonale Unterwolle|hp,defense
skin|Skin|Haut|a geometric layered natural skin texture|Tough Skin:Robuste Haut;Flexible Hide:Flexible Haut;Moisture Retention:Feuchtigkeitsspeicherung;Resilient Hide:Widerstandsfähige Haut;Sun Tolerance:Sonnentoleranz|hp,defense
scales|Scales|Schuppen|repeating geometric overlapping scale motif|Reinforced Scales:Robuste Schuppen;Flexible Scales:Flexible Schuppen;Dryland Sheen:Trockenlandglanz;Smooth Glide:Gleichmäßiges Gleiten;Protective Pattern:Schutzmuster|defense,hp
feathers|Feathers|Federn|simple abstract paired feather silhouette motif|Efficient Plumage:Effizientes Gefieder;Aligned Flight Feathers:Geordnete Schwungfedern;Insulating Down:Isolierende Daunen;Silent Plumage:Lautloses Gefieder;Weatherproof Plume:Wetterfestes Gefieder|initiative,evasion
carapace|Carapace|Panzer|a symmetric geometric shell pattern inside a circle|Resilient Shell:Widerstandsfähiger Panzer;Flexible Carapace:Flexibler Panzer;Protective Segments:Schützende Segmente;Shock Absorption:Stoßdämpfung;Dense Exoskeleton:Dichtes Exoskelett|defense,status_resistance
horns|Horns|Hörner|two abstract curved horn glyphs forming a symmetric emblem|Firm Guard:Fester Schutz;Steady Balance:Sicheres Gleichgewicht;Braced Contact:Abgestützter Kontakt;Measured Advance:Dosierter Vorstoß;Broad Display:Breite Demonstration|attack,defense
antlers|Antlers|Geweih|a symmetrical branching natural antler symbol|Balanced Antlers:Ausgewogenes Geweih;Territorial Display:Revierdemonstration;Steady Stance:Stabile Haltung;Patient Guard:Geduldiger Schutz;Controlled Contact:Kontrollierter Kontakt|defense,initiative
venom|Venom System|Giftapparat|abstract green droplet and three concentric rings|Controlled Delivery:Kontrollierte Abgabe;Efficient Secretion:Effiziente Sekretion;Natural Potency:Natürliche Wirksamkeit;Measured Reserve:Dosierte Reserve;Precise Delivery:Präzise Abgabe|status_accuracy,attack
muscles|Musculature|Muskulatur|a stylized overlapping wave with natural stride markers|Exceptional Endurance:Außergewöhnliche Ausdauer;Explosive Stride:Kraftvoller Antritt;Stable Posture:Stabile Körperhaltung;Sustained Motion:Ausdauernde Bewegung;Balanced Strength:Ausgewogene Kraft|attack,hp
senses|Senses|Sinnesorgane|a concentric awareness ripple surrounded by small dots|Keen Hearing:Feines Gehör;Acute Vision:Scharfer Blick;Scent Awareness:Geruchswahrnehmung;Vibration Sense:Vibrationssinn;Contrast Awareness:Kontrastwahrnehmung|accuracy,status_accuracy
metabolism|Metabolism|Stoffwechsel|an abstract seed and flowing circular arrows|Efficient Metabolism:Effizienter Stoffwechsel;Steady Reserve:Stetige Reserve;Rapid Recovery:Schnelle Erholung;Balanced Energy:Ausgewogene Energie;Patient Digestion:Geduldige Verdauung|hp,status_resistance
reflexes|Reflexes|Reflexe|a branching abstract motion symbol|Primal Reflexes:Urreflexe;Evasive Timing:Ausweichtiming;Quick Response:Schnelle Reaktion;Anticipation:Vorausahnung;Balanced Reaction:Ausgewogene Reaktion|initiative,evasion
resilience|Resilience|Widerstandskraft|an abstract leaf enclosed in nested protective rings|Iron Constitution:Eiserne Konstitution;Determined Recovery:Entschlossene Erholung;Quiet Composure:Ruhige Fassung;Disease Tolerance:Krankheitstoleranz;Adaptive Constitution:Anpassungsfähige Konstitution|hp,status_resistance''')
slotids=[r[0] for r in SL]
# All 16 slots must have real eligible animal variants. Species-specific restriction
# repeats anatomy legality declaratively for catalog, generated rolls and crafting.
smap={sid:[(f,s) for f,s in V if sid in slots(s)] for sid in slotids}
assert all(smap.values()),{k:len(v) for k,v in smap.items()}
g=src('gear_rules');g.update(slots=slotids,slot_labels={},sets={},bases={},affixes={},slot_metadata={},categories={},slot_requirements={},slot_exclusions={})
g.pop('slot_factions',None)
g['prefix']=[tr(n,d) for n,d in [('Natural','Natürlich'),('Refined','Verfeinert'),('Exceptional','Außergewöhnlich'),('Remarkable','Bemerkenswert'),('Legendary','Legendär'),('Mythic','Mythisch')]]
# Keep combat affix strength bounded; 16 possible slots and common universal
# slots must not overwhelm small creatures whose biology exposes fewer slots.
g['bounds']={k:[round(.58*z,4) for z in v] for k,v in g['bounds'].items()}
g['stat_caps']={k:round(.62*v,4) for k,v in g['stat_caps'].items()}
g['regular_set_chance']=.7
g['enemy_equipment']={'min_rank':3,'min_level':24,'base_items':1,'max_items':4,'levels_per_item':35}
# Existing core faction set definitions are authoritative for exact equality.
g['sets'].update(copy.deepcopy(factions['sets']))
REG=rows('''track_reading|Track Reading|Spurenlesen|initiative,accuracy
steady_guard|Steady Guard|Beständiger Schutz|defense,hp
wild_endurance|Wild Endurance|Wilde Ausdauer|hp,status_resistance
silent_step|Silent Step|Leiser Schritt|evasion,initiative
keen_awareness|Keen Awareness|Geschärfte Wachsamkeit|accuracy,status_accuracy
measured_pressure|Measured Pressure|Dosierter Druck|attack,accuracy
team_cohesion|Team Cohesion|Teamzusammenhalt|defense,initiative
adaptable|Adaptable Instinct|Anpassungsinstinkt|status_resistance,evasion
balanced_motion|Balanced Motion|Ausgewogene Bewegung|initiative,attack
vigilance|Vigilance|Wachsamkeit|accuracy,evasion
patient_recovery|Patient Recovery|Geduldige Erholung|hp,defense
territorial_focus|Territorial Focus|Revierfokus|status_accuracy,attack
coastal_balance|Coastal Balance|Küstengleichgewicht|initiative,status_resistance
forest_camouflage|Forest Camouflage|Waldtarnung|evasion,defense
open_land_stride|Open Land Stride|Offenlandschritt|initiative,hp
winter_reserve|Winter Reserve|Winterreserve|hp,status_resistance''')
def value(stat,factor=1):
 return round((4 if stat=='hp' else 1.5 if stat in ('attack','defense','initiative') else .008)*factor,4)
def pattern(name,stat1,stat2,exclusive=False):
 return dict(name=name,theme='Abstract natural geometric leaf, paw and awareness motifs symbolizing '+name.lower(),bonuses={'2':{stat1:value(stat1)},'3':{stat2:value(stat2,1.1)},'4':{stat1:value(stat1,1.3),stat2:value(stat2,.8)}},boss_only=exclusive)
for sid,n,d,st in REG:
 a,b=st.split(',');g['sets'][sid]=pattern(tr(n,d),a,b)
for i,b in enumerate(bos):
 a,c=[('attack','accuracy'),('defense','hp'),('initiative','evasion'),('status_accuracy','status_resistance')][i%4];g['sets'][b['set_id']]=pattern(b['set_name'],a,c,True)
for i,r in enumerate(raids):
 a,c=[('hp','defense'),('initiative','accuracy'),('status_resistance','evasion')][i%3];g['sets'][r['set_id']]=pattern(r['set_name'],a,c,True)
g['sets']['apex_trials_set']=pattern(tr('Apex Adaptation','Gipfelanpassung'),'hp','initiative',True)
g['sets']['range_watcher_set']=pattern(tr('Range Watcher','Revierwache'),'defense','accuracy',True)
g['boss_sets']={x['id']:x['set_id'] for x in bos};g['raid_sets']={x['id']:x['set_id'] for x in raids};g['tower_set']='apex_trials_set';g['bounty_set']='range_watcher_set'
eq=[]
for ix,(sid,n,d,symbol,names,stats) in enumerate(SL):
 n=tr(n,d);a,b=stats.split(',');g['slot_labels'][sid]=n;g['slot_metadata'][sid]={'type':sid,'optional':True}
 eligible=[s['id'] for f,s in smap[sid]]
 allowedf={f for f,s in smap[sid]}
 g['slot_requirements'][sid]={'subtypes':eligible} if len(eligible)<=100 else {'factions':sorted(allowedf)}
 sets=[k for k,v in g['sets'].items() if not v.get('faction_id') or v['faction_id'] in allowedf]
 prompt=f'Single centered stylized abstract symbolic emblem, {symbol}, elegant natural-history icon, solid neutral medium gray background, no letters, detached body parts, injury, blood, or wearable object.'
 g['categories'][sid]={'id':sid,'name':n,'description':tr(f'{n}: abstract improvement of an animal’s own natural characteristics, not an item worn or attached.',f'{d}: abstrakte Verbesserung eigener natürlicher Eigenschaften, kein getragener oder angebrachter Gegenstand.'),'slots':[sid],'icon':'package','icon_prompt':prompt,'prompt':prompt,'sets':sets}
 g['affixes'][sid]=[[a,b],[a,b,'hp','defense','initiative','status_resistance']]
 # unique stats (avoid repeated affix tokens)
 g['affixes'][sid]=[list(dict.fromkeys(x)) for x in g['affixes'][sid]]
 g['bases'][sid]=[]
 for j,pair in enumerate(names.split(';')):
  name,de=pair.split(':');name=tr(name,de);bid=slug(name)
  row={'id':bid,'name':name,'category':sid,'visual':f'Symbolic natural adaptation emblem: {symbol}, distinctive {name.lower()} abstract motif with sage green accents; no detached body part, no wearable equipment.'}
  g['bases'][sid].append(row)
  eq.append(dict(id='catalog_'+sid+'_'+bid,name=name,slot=sid,category=sid,bonuses={a:value(a,1.1),b:value(b,.8)},cost=12+j*5,rank=j+1,requirements=g['slot_requirements'][sid]))
# Exact resources: these are abstract natural opportunities and reserves, not
# components obtained from bodies. Stable engine workshop role maps are explicit.
MAT=rows('''forage|Forage|Futter|a cluster of seeds and leaves
water|Water|Wasser|a single clear water droplet
rest|Rest|Ruhe|a simple curled leaf motif
trace|Trail Traces|Spurzeichen|a sequence of stylized paw marks
scent|Scent Cues|Duftspuren|curving airflow lines
memory|Spatial Memory|Raumgedächtnis|overlapping contour rings
shelter|Shelter|Unterschlupf|a simple rounded cave entrance symbol
focus|Attention|Aufmerksamkeit|a concentric awareness mark
reserve|Energy Reserves|Energiereserven|a seed inside nested rings
resilience|Resilience Practice|Widerstandsübung|a leaf enclosed by circular rings
coordination|Coordination Practice|Koordinationsübung|three linked abstract paws
adaptation|Adaptation Insight|Anpassungserfahrung|a branching organic growth glyph''')
g['material_definitions']=[dict(id=k,name=tr(n,d),description=tr(f'{n}: an abstract resource earned during discovery, exploration and friendly contests.',f'{d}: eine abstrakte Ressource aus Entdeckung, Erkundung und freundschaftlichen Wettstreiten.'),icon_prompt=f'One centered symbolic icon of {p}; natural sage and ochre palette, solid medium gray, no text.') for k,n,d,p in MAT]
g['workshop_materials']={'components':'forage','alloy':'reserve','cores':'adaptation'}
g['workshop_extra']={'salvage':{'rest':1},'upgrade':{'focus':1},'reroll':{'memory':1}}
w('gear_rules',g);w('equipment',eq)
# Adaptation practice is the crafting analogue; socket/augment labels and art
# describe abstract conditioning, never physical implantation.
def table_entry(id,n,d,p,desc=None,dd=None,**extra):
 return dict(id=id,name=tr(n,d),description=tr(desc or f'{n}: abstract natural conditioning practice.',dd or f'{d}: abstrakte Übung natürlicher Kondition.'),icon_prompt=f'Single centered natural-history emblem of {p}, medium gray background, no text or physical object',**extra)
ST=rows('''motion|Movement Practice|Bewegungsübung|a branching trail across leaves|woodland_clearing
awareness|Awareness Practice|Wahrnehmungsübung|nested concentric observation circles|oak_glade
conditioning|Conditioning|Konditionstraining|curved rising natural contour lines|meadow
recovery|Recovery Practice|Erholungsübung|a resting leaf beside a droplet|riverbank''')
craft={'enabled':True,'max_queue':8,'stations':{},'categories':{},'recipes':{},'socket_types':{},'components':{},'enchantments':{},'socket_rules':[],'enchant_limit':1,'bonus_caps':{'hp':30,'attack':4,'defense':5,'initiative':3,'accuracy':.025,'evasion':.025,'crit':.025,'status_accuracy':.03,'status_resistance':.03},'salvage':{'sockets':'return','enchantments':'destroy','training_multiplier':1,'material_multiplier':1,'upgrade_bonus':.025},'combat_materials':[]}
for k,n,d,p,scene in ST:craft['stations'][k]=table_entry(k,n,d,p,background_prompt=SC_PROMPTS[scene])
for slot,n,de,symbol,*_ in SL:
 craft['categories'][slot]=table_entry(slot,n+' Practice',de+'übung',symbol)
 station='motion' if slot in ('claws','beak','muscles','reflexes','feathers','antlers','horns') else 'awareness' if slot in ('senses','venom') else 'recovery' if slot in ('metabolism','resilience') else 'conditioning'
 opts=[f'{slot}:{b["id"]}' for b in g['bases'][slot]]
 for tier,(tn,td) in enumerate([('Introductory','Grundlegende'),('Focused','Gezielte'),('Advanced','Fortgeschrittene')]):
  key=f'practice_{slot}_{tier}';rar={'1':8,'2':2} if tier==0 else {'3':6,'4':4} if tier==1 else {'4':3,'5':6,'6':1}
  cost={'forage':4+tier*4,'focus':1+tier*2}
  if tier:cost['reserve']=tier*2
  craft['recipes'][key]=table_entry(key,f'{tn} {n} Practice',f'{td} {de}übung',symbol,station=station,category=slot,cost={'training':8+tier*9,'promotion':tier*3,'materials':cost},duration=tier*15,unlocks={'min_level':[1,15,45][tier]},result={'kind':'gear','base_ids':opts,'rarity_weights':rar,'level':[4,25,60][tier],'amount':1})
# Three socket categories describe interchangeable practice emphases.
for k,n,d,s in [('focus','Focus Emphasis','Fokusschwerpunkt','an observation ring'),('balance','Balance Emphasis','Gleichgewichtsschwerpunkt','a balanced leaf pattern'),('reserve','Reserve Emphasis','Reserveschwerpunkt','nested seed rings')]:
 craft['socket_types'][k]=table_entry(k,n,d,s,removable=True,return_component=True,install_cost={'training':1,'promotion':0,'materials':{}},remove_cost={'training':2,'promotion':0,'materials':{}})
for i,(k,n,d,p,typ,stat) in enumerate(rows('''trace|Tracking Focus|Spurenlesefokus|stylized trail markers|focus|accuracy
scent|Scent Awareness|Duftwahrnehmung|curved scent lines|focus|status_accuracy
memory|Spatial Recall|Raumerinnerung|overlapping contour lines|focus|initiative
shelter|Shelter Familiarity|Unterschlupfkenntnis|sheltered cave outline|balance|defense
rest|Measured Recovery|Geregelte Erholung|a curved resting leaf|balance|hp
coordination|Coordinated Motion|Koordinierte Bewegung|three linked paw symbols|balance|evasion
reserve|Steady Reserve|Stetige Reserve|nested seed rings|reserve|hp
resilience|Patient Endurance|Geduldige Ausdauer|protective leaf rings|reserve|status_resistance
adaptation|Adaptation Insight|Anpassungserfahrung|branching natural growth|reserve|defense''')):
 craft['components'][k]=table_entry(k,n,d,p,type=typ,material_id=k,rarity=2+i//3,bonuses={stat:value(stat,1.1)})
craft['socket_rules']=[{'min_rarity':2,'types':['focus']},{'min_rarity':4,'types':['focus','balance']},{'min_rarity':6,'types':['focus','balance','reserve']}]
for i,(k,n,d,p,stat) in enumerate(rows('''quiet_motion|Quiet Motion|Leise Bewegung|a winding trail|evasion
steady_breath|Steady Breath|Ruhiger Atem|a pair of rounded waves|status_resistance
sustained_effort|Sustained Effort|Anhaltende Anstrengung|ascending trail rings|hp
sensitive_focus|Sensitive Focus|Feine Aufmerksamkeit|a concentric eye-like ring|accuracy
firm_stance|Firm Stance|Sicherer Stand|three balanced dots|defense
timed_advance|Timed Advance|Dosierter Vorstoß|a sweeping natural stride glyph|initiative''')):
 craft['enchantments'][k]=table_entry(k,n,d,p,rarity=3,max_level=2,bonuses={stat:value(stat,.9)},cost={'training':8,'promotion':0,'materials':{'focus':2,'adaptation':1}},remove_cost={'training':2,'promotion':0,'materials':{}},removable=True,remove_refund=0)
for i,(r,rolls) in enumerate([(1,2),(3,3),(5,4)]):
 craft['combat_materials'].append({'min_rank':r,'rolls':rolls,'chance':.92,'amount':[1,2+i],'weights':{k:4 if j<4 else 2 if j<8 else 1 for j,(k,*_) in enumerate(MAT)}})
w('crafting',craft)
# The existing encounter and reward mechanisms are kept. Humanoid world data,
# vehicles, city mechanics and technology are deliberately NOT imported.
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
world['default_scene']='woodland_clearing';world['legacy_campaign_anchor']=campaign[0]['missions'][0]['id'];world['legacy_campaign_expansion']=campaign[-1]['missions'][0]['id'];world['scene_conditions']={}
for x,(n,d) in zip(world['boss_tiers'].values(),[('Local Encounter','Lokale Begegnung'),('Experienced Encounter','Erfahrene Begegnung'),('Apex Encounter','Gipfelbegegnung')]):x['label']=tr(n,d)
RAIDMOD=rows('''Steady Posture|Sichere Haltung
Protective Stance|Schutzstellung
Alert Response|Wachsame Reaktion
Territory Pressure|Revierdruck
Coordinated Instinct|Koordinierter Instinkt
Tiring Terrain|Ermüdendes Gelände
Defensive Position|Verteidigungsstellung
Uneven Terrain|Unebenes Gelände
Natural Irritant|Natürlicher Reizstoff
Exposed Position|Offene Position''')
for x,(n,d) in zip(world['raid_modifiers'].values(),RAIDMOD):
 x['name']=tr(n,d)
 if x.get('status')=='inspired':x['status']='focused'
for x,d in zip(world['raid_modifiers'].values(),['Alle Gegner starten mit 12 % zusätzlicher Verteidigung.','Alle Gegner starten mit einem Schutz von 10 % ihrer maximalen Lebenspunkte.','Gegnerische Initiative ist um 15 % erhöht.','Gegnerischer Angriff ist um 10 % erhöht.','Herausforderer beginnen zwei Runden lang konzentriert.','Herausforderer verlieren zu Beginn einen Aktionspunkt.','Herausforderer erhalten einen Schutz von 10 % ihrer maximalen Lebenspunkte.','Initiative der Herausforderer ist um 10 % reduziert.','Herausforderer beginnen zwei Runden lang vergiftet.','Gegner beginnen zwei Runden lang ungeschützt.']):
 if x.get('status')=='focused':x['description']='Challengers begin focused for two turns.'
 tr(x['description'],d)
tower=world['tower'];tower.update(set_id='apex_trials_set',set_name=g['sets']['apex_trials_set']['name'])
for i,b in enumerate(tower['bands']):
 scene=CH[i][5][0][2];n=SCENES[scene];d=DE[n];b[0]=tr(n+' Trial',d+'prüfung');b[1]=tr(f'Cross {n} in a series of progressively harder animal contests.',f'Durchquere {d} in einer Reihe zunehmend schwieriger Tierwettstreite.');b[-1]=scene
tower['compositions']=[['guardian','pack_hunter','scout','alpha','endurance_hunter'],['ambusher','aerial_hunter','opportunist','trickster','disruptor'],['juggernaut','territorial_defender','berserker','survivor','scavenger'],['venomous','constrictor','swarm_fighter','burrower','disruptor'],['apex_predator','alpha','scout','survivor','endurance_hunter']]
bounty=world['bounty'];bounty.update(set_id='range_watcher_set',set_name=g['sets']['range_watcher_set']['name'],backgrounds=list(SCENES),lead_classes=['guardian','territorial_defender','pack_hunter','scout','apex_predator'],adjectives=[tr(n,d) for n,d in [('Dawn','Morgen'),('Stone','Stein'),('Silent','Still'),('Reed','Schilf'),('Frost','Frost'),('Leaf','Laub'),('Cloud','Wolken'),('River','Fluss')]],nouns=[tr(n,d) for n,d in [('Watch','Wache'),('Pack','Rudel'),('Traces','Spuren'),('Range','Revier'),('Circle','Kreis'),('Gathering','Versammlung'),('Tracks','Fährten'),('Path','Pfad')]])
for x,(n,d,desc,dd) in zip(bounty['tiers'].values(),rows('''Local Territory|Lokales Revier|Test a local gathering in a nonlethal territorial encounter.|Prüfe eine örtliche Gruppe in einer nicht-tödlichen Revierbegegnung.
Experienced Range|Erfahrenes Revier|Meet a coordinated group with experienced animals.|Triff eine koordinierte Gruppe erfahrener Tiere.
Legendary Range|Legendäres Revier|Overcome a diverse gathering of exceptionally adapted animals.|Bestehe eine vielfältige Gruppe außergewöhnlich angepasster Tiere.''')):x.update(label=tr(n,d),description=tr(desc,dd))
# One expedition per habitat. Exploration participants use their natural movement;
# no vehicles, costumes, human navigation tools or technological reward lore.
EX=rows('''woodland_trails|Woodland Trails|Waldpfade|woodland_clearing|Follow quiet tracks and discover sheltered resting places.|Folge stillen Spuren und entdecke geschützte Ruheplätze.|600|1|1|1|forage,trace,rest
savanna_route|Savanna Route|Savannenpfad|savanna|Explore open plains between scattered shade and water.|Erkunde offene Ebenen zwischen Schatten und Wasser.|1200|1|5|2|water,shelter,reserve
grassland_migration|Grassland Migration|Graslandwanderung|grassland|Follow seasonal animal trails across the meadow and plain.|Folge saisonalen Tierfährten über Wiesen und Ebenen.|1800|1|8|2|trace,coordination,forage
rainforest_path|Rainforest Paths|Regenwaldpfade|tropical_rainforest|Explore lush vegetation and become familiar with its many cues.|Erkunde üppige Pflanzen und mache dich mit ihren vielfältigen Signalen vertraut.|2400|2|12|2|scent,memory,focus
marsh_exploration|Marsh Exploration|Sumpferkundung|marsh|Follow safe routes along the edges of deep pools and reeds.|Folge sicheren Wegen am Rand tiefer Teiche und Schilf.|3600|2|18|2|water,memory,rest
river_exploration|River Exploration|Flusserkundung|riverbank|Observe currents, safe banks and available resting areas.|Beobachte Strömungen, sichere Ufer und Ruheplätze.|4800|2|22|3|water,trace,shelter
pine_exploration|Pine Exploration|Kiefernwalderkundung|coniferous_forest|Explore shaded paths among tall evergreens.|Erkunde schattige Pfade zwischen hohen Nadelbäumen.|5400|3|28|3|scent,forage,resilience
desert_exploration|Desert Exploration|Wüstenerkundung|rocky_wadi|Trace a sheltered route through dunes and rocky hollows.|Erkunde einen geschützten Weg durch Dünen und Felsspalten.|7200|3|35|3|reserve,water,adaptation
coastal_exploration|Coastal Exploration|Küstenerkundung|coast|Explore the edge of sea and land in the cooler hours.|Erkunde die Grenze von Meer und Land in kühleren Stunden.|9000|4|45|3|memory,adaptation,focus
cave_exploration|Cave Exploration|Höhlenerkundung|caves|Observe natural shelters and quiet cavern entrances.|Beobachte natürliche Unterschlüpfe und stille Höhleneingänge.|10800|4|55|3|shelter,focus,resilience
tundra_exploration|Tundra Exploration|Tundraerkundung|tundra|Explore low vegetation and sheltered hollows on a northern plain.|Erkunde niedrige Pflanzen und geschützte Vertiefungen einer nördlichen Ebene.|14400|5|70|3|reserve,rest,adaptation
mountain_exploration|Mountain Exploration|Gebirgserkundung|mountains|Discover stable resting places and alternative natural trails near high ridges.|Entdecke sichere Ruheplätze und alternative Naturpfade nahe hoher Bergrücken.|21600|6|90|3|coordination,resilience,adaptation''')
world['expeditions']=[]
for i,(eid,n,d,scene,desc,dd,secs,rank,level,size,mat) in enumerate(EX):
 rank,level,size=int(rank),int(level),int(size)
 world['expeditions'].append(dict(id=eid,name=tr(n,d),description=tr(desc,dd),background=scene,kind=eid,seconds=int(secs),rank=rank,level=min(level,caps[rank]),size=size,reward={'promotion':3+i*2,'training':5+i*4,'materials':{m:2+i//2 for m in mat.split(',')},'tokens':{} if i<4 else {'standard' if i<8 else 'elite' if i<10 else 'rare':1}}))
rel=world['relationships'];rel['labels']={k:tr(n,d) for k,n,d in [('Acquaintances','Familiar Animals','Vertraute Tiere'),('Friends','Trusted Companions','Verlässliche Gefährten'),('Rivals','Territory Rivals','Revierrivalen'),('Teammates','Exploration Partners','Erkundungspartner')]}
for x,(n,d) in zip(rel['contexts'],rows('''Shared Exploration|Gemeinsame Erkundung
Shared Territory|Gemeinsames Revier
Trusted Companions|Verlässliche Gefährten
Friendly Rivals|Freundschaftliche Rivalen
Shared Learning|Gemeinsames Lernen
Shared Signals|Gemeinsame Signale
Shared Habitat|Gemeinsamer Lebensraum
Exploration Partners|Erkundungspartner''')):x['name']=tr(n,d)
rel['training_routes']=['woodland_trails','grassland_migration']
ch=world['challenges'];ch.update(limited_name=tr('Adaptability Trial','Anpassungsprüfung'),limited_description=tr('Win a contest without animals above four stars.','Gewinne einen Wettstreit ohne Tiere über vier Sternen.'),allegiance_name=tr('Animal Group Trial','Tiergruppenprüfung'),allegiance_description=tr('Include at least two individuals from the featured animal group.','Setze mindestens zwei Tiere aus der ausgewählten Tiergruppe ein.'))
for x,(n,d,desc,dd) in zip(ch['weekly']['rotations']['limited'],rows('''Young Instincts|Junge Instinkte|Win with animals no higher than four stars.|Gewinne mit Tieren von höchstens vier Sternen.
Steady Ground|Sicherer Boden|Win without the Aerial Hunter class.|Gewinne ohne die Klasse Luftjäger.
Bare Instinct|Reiner Instinkt|Win without resilience adaptations.|Gewinne ohne Widerstandsanpassungen.
The Watchful|Die Wachsamen|Include at least one Scout.|Setze mindestens einen Späher ein.''')):x.update(name=tr(n,d),description=tr(desc,dd))
ch['weekly']['rotations']['limited'][1]['restriction']={'excluded_classes':['aerial_hunter']};ch['weekly']['rotations']['limited'][2]['restriction']={'excluded_gear_categories':['resilience']};ch['weekly']['rotations']['limited'][3]['restriction']={'required_classes':['scout']}
for x,(n,d,desc,dd) in zip(ch['weekly']['rotations']['allegiance'],rows('''Shared Roots|Gemeinsame Wurzeln|Include two animals of the featured group.|Setze zwei Tiere der ausgewählten Gruppe ein.
Kindred Instinct|Verwandter Instinkt|All participants belong to the featured animal group.|Alle Teilnehmer gehören der ausgewählten Tiergruppe an.
Many Forms|Viele Formen|Include at least three different animal groups.|Setze mindestens drei unterschiedliche Tiergruppen ein.''')):x.update(name=tr(n,d),description=tr(desc,dd))
# Rewrite every quest label rather than carrying forward the old setting’s prose.
world['quests']['rotation_salt']='wild-dominion-discovery'
METRIC={'wins':('Rewarded contests won','Belohnte Wettstreite gewonnen'),'arena':('Wildlife Arena victories','Tierarena-Siege'),'campaign':('Wilderness Campaign victories','Siege in der Wildniskampagne'),'kills':('Opponents that yielded','Gegner, die aufgegeben haben'),'damage':('Abstract contest damage','Abstrakter Wettstreitschaden'),'uses':('Instinct activations','Instinkteinsätze'),'loot':('Adaptations earned','Verdiente Anpassungen'),'survival':('Endurance contest victories','Siege im Ausdauerwettstreit'),'hard':('Hard or Expert victories','Schwere oder Expertensiege'),'boss':('Apex encounter victories','Siege in Gipfelbegegnungen'),'raid':('Cooperative challenge victories','Siege in kooperativen Prüfungen'),'tower':('Apex Trials first clears','Erstabschlüsse der Gipfelprüfungen')}
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:
  n,d=METRIC[q['metric']];q.update(name=tr('Wildlife Goal: '+n,'Wildnisziel: '+d),label=tr(n,d))
ACH=rows('''First Discovery|Erste Entdeckung
Growing Collection|Wachsende Sammlung
Many Faces|Viele Gesichter
Wildlife Sanctuary|Tierzuflucht
Legendary Instinct|Legendärer Instinkt
Mythic Animal|Mythisches Tier
Mixed Specializations|Gemischte Spezialisierungen
Every Specialization|Alle Spezialisierungen
Animal Discovery|Tierentdeckung
Faces of the Wild|Gesichter der Wildnis
First Contest|Erster Wettstreit
Experienced Animals|Erfahrene Tiere
Acclaimed Group|Angesehene Gruppe
Legends of the Wild|Legenden der Wildnis
Arena Champion|Arenachampion
Unbroken Instinct|Ungebrochener Instinkt
Adaptable Group|Anpassungsfähige Gruppe
Keeper of Life|Bewahrer des Lebens
First Clearing Explored|Erste Lichtung erkundet
Wilderness Wanderer|Wildniswanderer
Across the Habitats|Durch die Lebensräume
Dominion of the Wild|Herrschaft der Wildnis
First Apex Encounter|Erste Gipfelbegegnung
Apex Expert|Gipfelexperte
First Cooperation Challenge|Erste Kooperationsprüfung
Cooperative Experts|Kooperationsexperten
Beyond the Clearing|Jenseits der Lichtung
Mountain Wanderer|Gebirgswanderer
Apex Mastery|Gipfelmeisterschaft
First Exploration|Erste Erkundung
Seasoned Explorer|Erfahrener Erkunder
Paths of the Wild|Pfade der Wildnis
First Instinct Lesson|Erste Instinktübung
Instinct Expert|Instinktexperte
Rising Instinct|Aufstrebender Instinkt
Awakened Potential|Erwachtes Potenzial
Wilderness Veteran|Wildnisveteran
Master of the Wild|Meister der Wildnis
Hidden Potential|Verborgenes Potenzial
Master of Instincts|Meister der Instinkte
Adaptation Collector|Anpassungssammler
Reserve Keeper|Vorratsbewahrer
Conditioning Honor|Konditionsehre
Complete Adaptations|Vollständige Anpassungen''')
extra_metrics={'roster':('Individuals currently discovered','Derzeit entdeckte Individuen'),'max_rank':('Highest current animal rank','Höchster aktueller Tierrang'),'classes':('Distinct classes discovered','Entdeckte unterschiedliche Klassen'),'generated':('Successful animal discoveries','Erfolgreiche Tierentdeckungen'),'campaign_clear':('Unique campaign clearances','Unterschiedliche Kampagnenabschlüsse'),'boss_clear':('Unique boss clearances','Unterschiedliche Bossabschlüsse'),'raid_clear':('Unique cooperative challenge clearances','Unterschiedliche kooperative Prüfungsabschlüsse'),'tower_floor':('Highest Apex Trials floor','Höchste Gipfelprüfungsstufe'),'expedition_claims':('Explorations completed','Abgeschlossene Erkundungen'),'training_total':('Instinct practice completed','Abgeschlossene Instinktübungen'),'promotions':('Rank advancements','Rangaufstiege'),'max_level':('Highest animal level','Höchstes Tierlevel'),'talent_max':('Instinct talent progress','Instinkttalentfortschritt'),'gear_upgrade':('Highest adaptation improvement','Höchste Anpassungsverbesserung'),'set_pieces':('Adaptation set pieces','Anpassungssatzteile'),'healing':('Team recovery during rewarded contests','Teamerholung in belohnten Wettstreiten')}
for q,(n,d) in zip(world['quests']['achievements'],ACH):
 q['name']=tr(n,d);en,de=(METRIC|extra_metrics).get(q['metric'],(q['label'],q['label']));q['label']=tr(en,de)
 if q['id']=='classes_12':q['target']=20
 if q['id']=='boss_12':q['target']=16
 # A set of four is attainable by every natural anatomy.
 if q['metric']=='set_pieces':q['target']=min(4,q['target'])
 for k,d in [('Collection','Sammlung'),('Combat','Wettstreit'),('Campaign','Kampagne'),('Progression','Entwicklung'),('Equipment','Anpassungen'),('Exploration','Erkundung')]:tr(k,d)
# No inherited motor vehicles or humanoid crises. Keep all generic battle modes.
w('world_rules',world)
prog=src('progression')
for x,(n,d) in zip(prog['token_definitions'],rows('''Standard Discovery|Standardentdeckung
Uncommon Discovery|Ungewöhnliche Entdeckung
Rare Discovery|Seltene Entdeckung
Epic Discovery|Epische Entdeckung
Legendary Discovery|Legendäre Entdeckung
Mythic Discovery|Mythische Entdeckung''')):x['name']=tr(n,d)
prog['tier_names']=[tr(n,d) for n,d in [('First Tracks','Erste Spuren'),('Explorer','Erkunder'),('Wildlife Observer','Tierbeobachter'),('Seasoned Explorer','Erfahrener Erkunder'),('Naturalist','Naturkundiger'),('Wildlife Legend','Wildnislegende')]];w('progression',prog)
fame=src('fame');fame['label']=tr('Natural Renown','Natürlicher Ruf')
for x,(n,d,desc,dd) in zip(fame['tiers'],rows('''Unknown Animal|Unbekanntes Tier|An individual newly discovered in the wilderness.|Ein neu entdecktes Individuum in der Wildnis.
Familiar|Vertraut|Nearby animals recognize familiar signals.|Nahe Tiere erkennen vertraute Signale.
Experienced|Erfahren|An individual with extensive experience of contests.|Ein Individuum mit umfangreicher Wettstreiterfahrung.
Respected|Respektiert|Other animals respond to its distinctive presence.|Andere Tiere reagieren auf seine unverwechselbare Präsenz.
Wildlife Legend|Wildnislegende|An abstract distinction for exceptional experience.|Eine abstrakte Auszeichnung für außergewöhnliche Erfahrung.''')):x.update(name=tr(n,d),description=tr(desc,dd))
w('fame',fame)
market=src('market');market['supplies'].update(name=tr('Natural Reserve','Natürliche Reserven'),description=tr('Abstract forage, freshwater, rest and exploration opportunities.','Abstraktes Futter, Wasser, Ruhe und Erkundungsmöglichkeiten.'),materials={'forage':8,'water':4,'rest':3,'trace':3,'scent':2,'reserve':1});w('market',market)
catalog=dict(scenes=SC_PROMPTS,token_art={x['id']:[x['name'],f'Single centered overlapping organic leaf and pawprint emblem with {i+1} small golden dots, natural moss green, plain medium gray, no text'] for i,x in enumerate(prog['token_definitions'])},currency_art={'farm_marks':['Exploration Marks','Centered stylized paw trail inside organic rings, neutral gray'],'training':['Instinct Points','A single stylized leaf with concentric awareness markings'],'promotion':['Growth Points','One ascending branching natural sprout emblem'],'xp':['Experience','An ascending muted gold sun symbol over a leaf'],'faction_credits':['Group Familiarity','One set of linked and overlapping organic paw motifs']},material_art={x['id']:[x['name'],x['icon_prompt']] for x in g['material_definitions']},reward_headers={'daily':['Daily Wildlife Goals','A peaceful green woodland clearing with a fresh morning glow'],'weekly':['Weekly Wildlife Goals','A vast rolling landscape of forest and grassland beneath pale golden light'],'achievements':['Wildlife Milestones','An expansive natural alpine vista with a rising sun'],'login':['Daily Discovery','Fresh leaves, clear morning dew and gentle sunlight on woodland ground']},reward_scene='woodland_clearing',login_description='Daily Discovery reward $index: an abstract centered leaf and sunlight motif on the green woodland floor.',talent_scene='oak_glade',shop_scenes={'market':'meadow','faction':'grassland_edge'},shop_art={'market':['Natural Reserves',SC_PROMPTS['meadow']],'faction':['Animal Group Familiarity',SC_PROMPTS['grassland_edge']]},generic_default='woodland_clearing')
ML={'guild-hall':('Sanctuary','woodland_clearing'),'ludus':('Discover','meadow'),'training':('Instinct Training','oak_glade'),'arena':('Wildlife Arena','grassland'),'survival':('Endurance Challenge','pine_ridge'),'trial':('Natural Encounters','caves'),'championship':('Cooperative Challenges','river_island'),'tower':('Apex Trials','mountains')}
catalog['mode_art']={k:[n,s,SC_PROMPTS[s]] for k,(n,s) in ML.items()}
catalog['challenge_art']={'daily-boss':['Daily Apex Encounter','waterhole',SC_PROMPTS['waterhole']],'weekly-limited':['Weekly Adaptability Trial','grassland_edge',SC_PROMPTS['grassland_edge']],'weekly-allegiance':['Weekly Animal Group Trial','forest_floor',SC_PROMPTS['forest_floor']]}
write(DATA/'catalog.json',catalog)
write(DATA/'theme.json',dict(scenes=SCENES,defaultScene='woodland_clearing',sceneImages={sid:'/api/modules/wild-dominion/assets/'+sid+'.svg' for sid in SCENES},heroImage='/api/modules/wild-dominion/assets/preview.svg'))
# Stylized original vector landscapes as offline placeholders. Real photographs
# are generated by the user's ComfyUI; these are not claimed to be FLUX images.
A=MOD/'assets';A.mkdir(parents=True,exist_ok=True)
PALETTE={'savanna':('#e9c987','#d4ad62','#a18b55','#626839'),'tropical_rainforest':('#93ad89','#456d49','#2e4e3b','#1d3b2b'),'tundra':('#c4d2d7','#9eaeb7','#778993','#536571'),'desert':('#f0d7a2','#cc9f62','#a97945','#755d43'),'deciduous_forest':('#b7c8a4','#77945e','#4c7049','#314e37'),'coniferous_forest':('#a3b8a9','#587961','#345947','#213d36'),'mountains':('#c4cbd0','#9caaa8','#687b76','#455e55'),'marsh':('#b9cbc0','#71967c','#527f73','#3b6253'),'river':('#b6d2cf','#80a08e','#5b877e','#457166'),'grassland':('#d0d6aa','#a3ac70','#728150','#51603c'),'coast':('#b2cfd2','#87acb1','#678c94','#526c6e'),'caves':('#aaa79c','#7b796f','#575a50','#323c36')}
def svg(sid):
 h=SC_HAB[sid];sky,mid,far,dark=PALETTE[h];rr=random.Random(sid);p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="580" viewBox="0 0 1000 580" role="img"><title>{escape(SCENES[sid])}</title><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{mid}"/></linearGradient></defs><rect width="1000" height="580" fill="url(#sky)"/>']
 p.append(f'<circle cx="{rr.randint(190,810)}" cy="{rr.randint(80,160)}" r="52" fill="#fff5c3" opacity=".58"/>')
 def hills(y,fill):
  pts=' '.join(f'{x},{y+rr.randint(-105,52)}' for x in range(-50,1101,60))
  return f'<polygon points="{pts} 1100,580 -50,580" fill="{fill}"/>'
 p += [hills(310,mid),hills(370,far),hills(452,dark)]
 if h in ('river','marsh','coast','tundra') or sid in ('waterhole','wetland_pool'):
  p.append(f'<path d="M0 470 Q280 386 580 440 T1000 410 V580 H0Z" fill="{sky}" opacity=".72"/><path d="M20 525 Q390 460 980 504" fill="none" stroke="#edf6e9" stroke-width="4" opacity=".35"/>')
 if h in ('deciduous_forest','coniferous_forest','tropical_rainforest','savanna','marsh','river'):
  for i in range(13):
   x=rr.randint(15,985);y=rr.randint(350,550);sz=rr.randint(60,140)
   p.append(f'<path d="M{x} {y}v-{sz}" stroke="{dark}" stroke-width="{sz//12}" stroke-linecap="round"/>')
   if h=='coniferous_forest':p.append(f'<path d="M{x} {y-sz-45}l-{sz*.3} {sz*.75}h{sz*.6}z" fill="{dark}"/>')
   else:
    for dx,dy in [(-sz*.22,0),(sz*.18,-15),(0,-sz*.24)]:p.append(f'<ellipse cx="{x+dx}" cy="{y-sz+dy}" rx="{sz*.36}" ry="{sz*.23}" fill="{dark}" opacity=".92"/>')
 elif h=='caves':
  p.append(f'<path d="M0 0 H1000 V580 L870 485 Q850 170 500 138 Q170 173 155 500 L0 580Z" fill="{dark}"/>')
 elif h in ('mountains','desert','tundra','coast'):
  for i in range(8):
   x=rr.randint(0,1000);y=rr.randint(470,575);r=rr.randint(12,65)
   p.append(f'<path d="M{x-r} {y}l{r*.6} {-r*.6} {r*.8} {-r*.13} {r*.6} {r*.73}z" fill="{mid}" opacity=".6"/>')
 for i in range(28):
  x=rr.randint(10,990);y=rr.randint(510,575);p.append(f'<path d="M{x} {y}q-5 -14 -12 -19 M{x} {y}q2 -23 12 -26" fill="none" stroke="{mid}" stroke-width="2" opacity=".62"/>')
 p.append('</svg>');return ''.join(p)
for sid in SCENES:(A/(sid+'.svg')).write_text(svg(sid))
preview=svg('woodland_clearing').replace('</svg>','<rect x="30" y="406" rx="18" width="940" height="144" fill="#182c23" opacity=".85"/><text x="500" y="473" text-anchor="middle" fill="#f3e5b3" font-family="sans-serif" font-size="54" font-weight="700">WILD DOMINION</text><text x="500" y="511" text-anchor="middle" fill="#ccdaaf" font-family="sans-serif" font-size="21" letter-spacing="5">CALL OF THE WILD</text></svg>')
(A/'preview.svg').write_text(preview)
(A/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><rect width="160" height="160" rx="32" fill="#233e31"/><circle cx="80" cy="80" r="63" stroke="#c7b474" stroke-width="3" fill="none"/><path d="M55 108C39 88 71 65 80 61C98 69 121 89 105 109Q93 119 80 111Q65 120 55 108Z" fill="#c7b474"/><g fill="#c7b474"><ellipse cx="46" cy="61" rx="13" ry="19" transform="rotate(-25 46 61)"/><ellipse cx="72" cy="44" rx="12" ry="17"/><ellipse cx="98" cy="46" rx="12" ry="17"/><ellipse cx="122" cy="65" rx="12" ry="18" transform="rotate(25 122 65)"/></g></svg>')
write(DATA/'de.json',DE)
print('WILD:',len(V),'variants',len(SCENES),'scenes',len(campaign),'chapters',sum(len(x['missions']) for x in campaign),'missions',sum(len(m['encounter']) for c in campaign for m in c['missions']),'encounters',len(bos),'bosses',len(raids),'raids',len(g['sets']),'sets',len(eq),'bases and catalog entries',len(craft['recipes']),'practice recipes',len(world['expeditions']),'routes')
