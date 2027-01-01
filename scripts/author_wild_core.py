#!/usr/bin/env python3
"""Original Wild Dominion declarative content. Species-inspired abstract RPG, not animal fighting instructions."""
import copy,json,re,runpy,colorsys,os
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/wild-dominion'
OLD=ROOT/'modules/ashes-of-humanity'
def orig(k):return json.loads((OLD/k).read_text())
def out(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(*v):return [{'value':x,'weight':1} for x in v]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}
def tr(e,g):de[e]=g;return e
def translabel(id):return id.replace('_',' ').title()
CLASSES=[
('apex_predator','Apex Predator','Spitzenprädator','damage','controller','strength dexterity perception','bite claw','stamina instinct','alert, naturally poised and focused animal'),
('ambusher','Ambusher','Hinterhaltjäger','damage','controller','agility dexterity perception','claw bite','focus momentum','naturally low, observant poised animal'),
('pack_hunter','Pack Hunter','Rudeljäger','damage','support','charisma endurance perception','bite impact','coordination stamina','naturally attentive animal in coordinated movement'),
('juggernaut','Juggernaut','Koloss','tank','damage','strength vitality endurance','impact physical','stamina resolve','substantial natural stance appropriate to exact species size'),
('venomous','Venomous','Giftwirker','controller','damage','perception intelligence dexterity','venom piercing','reserve focus','natural venom-bearing animal or toxin-bearing amphibian'),
('constrictor','Constrictor','Würgeschlange','controller','damage','strength endurance willpower','constriction bite','stamina focus','naturally coiled serpent, no fabricated anatomy'),
('aerial_hunter','Aerial Hunter','Luftjäger','damage','controller','agility perception dexterity','claw sonic','momentum focus','natural flying bird or winged arthropod in flight-appropriate pose'),
('berserker','Berserker','Kampfrausch','damage','tank','strength vitality willpower','impact bite','adrenaline stamina','energetic animal with alert natural posture'),
('guardian','Guardian','Wächter','tank','support','vitality endurance willpower','physical impact','resolve coordination','watchful animal in stable natural posture'),
('opportunist','Opportunist','Chancenjäger','damage','controller','perception agility dexterity','bite piercing','focus instinct','curious alert animal attentive to its surroundings'),
('endurance_hunter','Endurance Hunter','Ausdauerjäger','damage','tank','endurance strength willpower','bite physical','stamina resolve','naturally fit animal in purposeful motion'),
('territorial_defender','Territorial Defender','Revierverteidiger','tank','controller','vitality strength discipline','impact abrasion','resolve stamina','steadfast natural stance with alert expression'),
('trickster','Trickster','Täuscher','controller','support','agility intelligence perception','physical sonic','momentum instinct','alert naturally poised animal with curious gaze'),
('scavenger','Scavenger','Aas- und Nahrungssucher','support','healer','perception endurance intelligence','bite physical','reserve instinct','natural foraging animal surveying habitat'),
('swarm_fighter','Swarm Fighter','Schwarmkämpfer','damage','support','agility charisma dexterity','piercing bite','coordination momentum','naturally agile coordinated small animal'),
('disruptor','Disruptor','Störer','controller','damage','intelligence dexterity perception','sonic impact','focus reserve','naturally watchful animal with precise sensory attention'),
('scout','Scout','Kundschafter','support','controller','agility perception intelligence','physical sonic','focus momentum','alert posture with uncovered natural sensory organs'),
('burrower','Burrower','Gräber','tank','controller','endurance vitality dexterity','abrasion impact','stamina instinct','natural digging-adapted animal near an unoccupied burrow'),
('alpha','Alpha','Leittier','support','controller','charisma discipline perception','sonic physical','coordination resolve','confident adult animal in natural posture'),
('survivor','Survivor','Überlebenskünstler','tank','healer','endurance vitality willpower','physical abrasion','stamina resolve','healthy resilient animal in a natural habitat')]
CLASS=[(i,n,g,r,r2,at,*tp.split(),rs,desc,desc) for i,n,g,r,r2,at,tp,rs,desc in CLASSES]
CIDS=[r[0] for r in CLASS]
DAMAGE=[('physical','Physisch','natural movement impulse'),('bite','Biss','stylized natural jaw silhouette'),('claw','Kralle','stylized paw trace'),('impact','Aufprall','earth ripple'),('piercing','Stich','abstract pointed natural motif'),('venom','Gift','small botanical drop shape'),('constriction','Umschlingung','curved coil motif'),('abrasion','Reibung','rough stone pattern'),('sonic','Schall','concentric sound waves')]
dmg=[r[0] for r in DAMAGE]
for i,g,_ in DAMAGE:tr(i,g);tr(i.title(),g)
GROUPS=[
('canids','Canids','Hundeartige','#b89b72','canine paw silhouette','accuracy','bite','impact'),
('felids','Felids','Katzenartige','#d29a55','feline paw silhouette','crit','claw','venom'),
('bears','Bears','Bären','#91765f','broad bear paw','defense','impact','piercing'),
('birds_of_prey','Birds of Prey','Greifvögel','#c0a472','eagle feather silhouette','initiative','sonic','impact'),
('other_birds','Other Birds','Sonstige Vögel','#86a69b','bird feather silhouette','evasion','sonic','bite'),
('scaled_predators','Scaled Predators','Echsen und Krokodile','#8da56b','scaled lizard outline','resistance','abrasion','sonic'),
('serpents','Serpents','Schlangen','#a5ac6f','curled snake silhouette','status_accuracy','constriction','impact'),
('herd_animals','Herd Animals','Herdentiere','#baa47d','hoof track','initiative','impact','venom'),
('giants','Giants','Dickhäuter und Großtiere','#a6a69a','elephant silhouette','defense','impact','constriction'),
('primates','Primates','Primaten','#a58471','natural handprint','status_resistance','physical','venom'),
('mustelids','Mustelids','Marderartige','#9a826b','elongated mustelid silhouette','evasion','bite','impact'),
('marsupials','Marsupials','Beuteltiere','#bb9672','marsupial silhouette','initiative','physical','piercing'),
('suids','Suids','Schweineartige','#9e8274','split hoofprint','resistance','impact','venom'),
('arthropods','Arthropods','Gliederfüßer','#a8a06a','segmented arthropod silhouette','status_accuracy','venom','impact'),
('amphibians','Amphibians','Amphibien','#78a87a','frog silhouette','status_resistance','venom','abrasion'),
('small_mammals','Small Mammals','Kleinsäuger','#b29c8d','small mammalian paw','evasion','abrasion','bite')]
# Curated real animal catalog, no invented species. Domestic breeds share
# species-level taxon IDs, subspecies share binomial except domestic horse/pig.
runpy.run_path(str(ROOT/'scripts/author_wild_taxa.py'))
tax_rows=[r.split('|') for r in (ROOT/'scripts/wild_animals.tsv').read_text().splitlines()]
taxa_by_sc={}
for gid,n,g,sc,kind,*_ in tax_rows:
 if kind=='species':taxa_by_sc[' '.join(sc.split()[:2])]=(slug(sc),n,g)
taxa_by_sc.update({'Canis familiaris':('domestic_dog','Domestic Dog','Haushund'),'Felis catus':('domestic_cat','Domestic Cat','Hauskatze'),'Equus ferus':('equus_ferus','Horse','Pferd'),'Gallus gallus':('gallus_gallus','Red Junglefowl','Bankivahuhn')})
# Names independent of species and rank, all fictional single names and unique
# combinations, no personal pets in name list. Avoid surnames altogether.
base='Ash Flint Ember Moss Briar Echo Storm Fern Hazel Birch Cedar Pine Juniper Alder Willow Rowan Flintstone Reef Tide Brook River Ripple Flintleaf Fernshade Indigo Copper Slate Pebble Drift Snow Frost Cloud Meadow Clover Sage Thistle Bracken Ivy Dune Dust Flintsky Fawn Wren Finch Lark Hollow Stone Cypress Vale Ridge Ridgeback Zephyr Spruce Sable Umber Amber Ochre Cobalt Silver Flintwood Acorn Blossom Marigold Rain Dew Mist Moon Sun Dawn Dusk Night Star Birchbark Bark Bloom Fernleaf Marsh Creek Coral Mica Quartz Jasper Garnet Onyx Agate Topaz Cedarleaf Lichen Loam Reed Foxglove Hyacinth Lotus Aspen Maple Hickory Hemlock Yarrow Sorrel Nettles Bramble Emberleaf Root Sprout Petal Fir Flare Luna Comet Nova Halo Aurora Terra Delta Nimbus Sirocco Tundra Canyon Summit Sierra Crag Glen Glade Flintcrest Orchard Brine Coast Spindrift Wave Fable Flintpeak Scoria Granite Basalt Opal Shale Chalk Pumice Coal Emberstone Russet Tawny Honey Cinnamon Pepper Chestnut Nutmeg Saffron Anise Sesame Poppy Oat Rye Barley Sorghum Wheat Sedge Rush Silt Tempest Thunder Lightning Rumble Shimmer Spark Glimmer Whisper Shadow Shade Dapple Patches Speckle Freckle Vesper Morrow Solstice Equinox Horizon Cove Harbor Haven Waypoint Trail Cairn Tern Kestrel Merlin Aster Iris Azalea Lilac Cloverleaf Brackenroot Snowdrop Primrose Bluebell Dahlia Orchid'.split()
first=list(dict.fromkeys(base+[a+b for a in ('Ash','Moss','Storm','Flint','Fern','Ember','Dawn','Rain','Frost','River','Stone','Reed','Pine','Cedar','Briar','Cloud','Dune','Glen','Tide','Snow','Sable','Willow','Sage','Rust','Silver','Oak','Birch','Clover','Dusk','Hazel','Aster','Vale','Amber','Lichen','Slate','Ridge','Echo','Cinder','Meadow','Copper','Mist','Umber','Dew','Drift','Fawn','Moon','Star','Pebble','Quartz','Jasper','Ivy','Spruce') for b in ('fall','wing','leaf','root','step','pelt','crest','gleam','brook','shade','tail','bloom','spark','trail','wind','song','watch','flame','dancer','light','glow','field','frost','whisper','ridge','hollow','vale','stone','stream','whisker','scent','dell','bank','track','meadow','shore') if a.lower()!=b]))
pools={gid:{'first':first,'first_female':first,'first_male':first,'first_nonbinary':first,'last':['Wild'],'alias':['Wild'],'naming_convention':'Single fictional animal name, never a human surname.'} for gid,*_ in GROUPS}
out('names/names.json',{'name_mode':'mononym','pool_policy':'strict','alias_policy':'deterministic','alias_probability':0,**pools['canids'],'pools':pools})
profiles={};factions={};rules=[];sets={};synergies=[]
omit=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear','clothes','armor_style','accessory','ornament','cultural_symbol','facial_expression']
all_natural=['muscles','senses','metabolism','reflexes','resilience']
def allowed_classes(gid,an,size,mv,t):
 t=set(t.split(','));c={'survivor','scout','disruptor','opportunist','guardian','trickster'}
 if 'predator'in t:c.update(['apex_predator','ambusher','endurance_hunter','berserker'])
 if 'ambush'in t:c.add('ambusher')
 if 'pack'in t:c.update(['pack_hunter','alpha'])
 if 'runner'in t or 'run'in mv:c.add('endurance_hunter')
 if 'defender'in t or size in ('large','huge','colossal'):c.update(['juggernaut','territorial_defender','berserker'])
 if 'venomous'in t or 'toxic'in t:c.add('venomous')
 if 'constrictor'in t:c.add('constrictor')
 if 'fly'in mv and ('predator'in t or 'aerial'in t):c.add('aerial_hunter')
 if 'burrow'in mv:c.add('burrower')
 if 'scavenger'in t or 'omnivore'in t or gid in ('bears','canids','suids','small_mammals','mustelids','primates','other_birds'):c.add('scavenger')
 if size=='tiny' or ('pack'in t and size=='small'):c.add('swarm_fighter')
 return [x for x in CIDS if x in c]
def natural(gid,n,an,t):
 t=set(t.split(','));x=list(all_natural)
 if an=='avian' or gid=='other_birds':x+=['beak','feathers','claws']
 elif gid in ('scaled_predators','serpents'):x+=['teeth','scales'];x+=['claws'] if an!='serpentine' else []
 elif gid=='arthropods':x+=['carapace']
 elif an=='amphibian':x+=['skin']
 elif gid=='giants':x+=['skin','teeth']
 elif gid=='herd_animals':x+=['teeth','fur']
 elif gid in ('suids','primates'):x+=['teeth','fur','skin']
 else:x+=['teeth','claws','fur']
 if gid=='small_mammals' and ('Hedgehog'in n or 'Porcupine'in n or 'Armadillo'in n):x+=['skin'] if 'Armadillo' not in n else ['carapace']
 if gid=='giants' and 'Rhinoceros'in n:x+=['horns']
 if gid=='herd_animals' and any(v in n for v in ['Bison','Buffalo','Ox','Gemsbok','Goat','Sheep','Wildebeest']):x+=['horns']
 if n=='Reindeer':x+=['antlers']
 if 'venomous'in t or 'toxic'in t:x+=['venom']
 return list(dict.fromkeys(x))
for gid,n,g,color,icon,stat,strong,weak in GROUPS:
 tr(n,g)
 p={'name':n,'species':gid,'name_pool':gid,'description':tr('A gameplay grouping of real animals: '+n+'.','Spielerische Gruppierung realer Tiere: '+g+'.'),'portrait_hint':'natural non-anthropomorphic adult '+n.lower()+' anatomy, true to exact selected species or breed','actual_age_max':100,'allowed_classes':[],'resistances':{strong:.04,weak:-.04},'status_resistances':{},'appearance':{},'subtypes':[],'attribute_bonus':{},'growth_bonus':{},'portrait_pool_subtypes':True,'portrait_pool_legacy':False,
 'visual':{'anatomy':'One real naturally proportioned individual animal. Exact taxon-specific anatomy overrides all generic descriptors. Natural animal body, no anthropomorphic shape, clothing, accessories or tools.','composition':'square full natural animal portrait, complete anatomical silhouette visible and appropriate to selected size','nonhumanoid':True,'omit_traits':omit,'clothing':'natural unadorned animal body only','environment':'species-appropriate natural wildlife habitat','lighting':'natural outdoor light, clear recognizable natural anatomy'}}
 for row in tax_rows:
  key,en,ger,sc,kind,an,size,mov,hab,vis,t=row
  if gid!=key:continue
  sid=gid+'_'+slug(en)
  taxon_id,taxon_name,taxonde=taxa_by_sc.get(' '.join(sc.split()[:2]),(slug(' '.join(sc.split()[:2])),en,ger))
  tr(en,ger);tr(taxon_name,taxonde)
  mv=mov.split(',');h=hab.split(',');cs=allowed_classes(gid,an,size,mv,t)
  slots=natural(gid,en,an,t)
  # Collision-free concrete adult forms. No invented skins or supernatural bodies.
  a=f'{en}, {vis}';f1='Alert natural posture';f2='Relaxed natural posture'
  tr(a,ger+' – '+vis);tr(f1,'Wachsame natürliche Haltung');tr(f2,'Entspannte natürliche Haltung')
  sub={'id':sid,'name':en,'weight':1,'forms':rows(f1,f2),'traits':tr(f'{en} ({sc}): {vis}.',f'{ger} ({sc}): charakteristische natürliche Anatomie.'),'portrait_hint':a,'taxon_id':taxon_id,'taxon_name':taxon_name,'variant_kind':kind,'scientific_name':sc,'anatomy_id':an,'size_id':size,'movement_ids':mv,'habitat_ids':h,'natural_slots':slots,'allowed_classes':cs,'ecology_tags':t.split(','),'visual':{'anatomy':a,'details':vis,'clothing':'natural unadorned animal body'},'form_visuals':{f1:{'anatomy':a,'details':'natural alert pose'},f2:{'anatomy':a,'details':'relaxed natural pose'}},'appearance':{},'resistances':{},'attribute_bonus':{},'growth_bonus':{}}
  p['subtypes'].append(sub)
  rules.append({'target':'class','when':{'subtype':[sid]},'allow':cs})
 p['allowed_classes']=[c for c in CIDS if any(c in s['allowed_classes'] for s in p['subtypes'])]
 profiles[gid]=p
 factions[gid]=dict(id=gid,name=n,description=p['description'],theme=n+' natural animal group',color=color,bonus_stat=stat,bonus_two=.02,bonus_three=.03,bonus_four=.04,bonus_five=.05,set_id='faction_'+gid,set_name=tr(n+' Adaptations',g+'-Anpassungen'),name_pool=gid,icon_prompt='Original centered stylized '+icon+' on medium neutral gray, no text or detached body parts')
 sets['faction_'+gid]=dict(name=factions[gid]['set_name'],theme=n+' natural adaptations',bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},boss_only=True,faction_only=True,faction_id=gid)
 rules.append({'target':'class','when':{'faction':[gid]},'allow':p['allowed_classes']})
fd=orig('content/factions.json');fd.pop('reputation_dimension',None);fd.pop('reputation_factions',None);fd.update(factions=factions,sets=sets,weights={s[0]:1 for s in GROUPS},label='Animal Group',label_plural='Animal Groups',group_label='Animal Group',tiers=[[0,'Visitor'],[15,'Familiar'],[50,'Companion'],[120,'Trusted'],[250,'Recognized'],[450,'Veteran']],shop_supplies={'id':'supplies','name':'Natural Reserve','tier':1,'cost':4,'kind':'materials','materials':{'forage':5,'water':4,'rest':2,'adaptation':1}})
classes=[]
for id,n,g,role,other,attrs,typ,typ2,res,vis,_ in CLASS:
 tr(n,g);title=tr(n+' Instinct',g+'-Instinkt')
 classes.append(dict(id=id,name=n,role=role,secondary_role=other,role_label={'tank':'Tank','controller':'Control','support':'Support','damage':'Damage','healer':'Healer','summoner':'Summoner'}[role],description=tr(n+' is an abstract animal RPG specialization. '+vis+'.',g+' ist eine abstrakte tierische RPG-Spezialisierung.'),preferred=attrs.split(),tags=[typ,typ2,role,'animal'],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role=='support' else 'damage','defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'],icon='target',portrait_hint=vis,icon_prompt='A single centered nature glyph representing '+n+', neutral gray. No humanoid silhouette or detached body part.',gear_recommendation='Natural adaptation appropriate to actual species and anatomy',resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))

if not os.environ.get('WILD_KEEP_VISUALS'):out('content/species.json',profiles)
out('content/factions.json',fd);out('content/classes.json',classes);out('content/compatibility.json',{'version':1,'rules':rules});out('content/damage_types.json',dmg);out('content/mastery.json',{c['id']:c['mastery'] for c in classes})
print('Wild variants:',sum(len(p['subtypes']) for p in profiles.values()),'taxa:',len({s['taxon_id'] for p in profiles.values() for s in p['subtypes']}),'groups:',len(profiles))
# Status effects remain non-graphic and recovery-oriented; no lasting injury.
STATUS=[
('poisoned','Toxin Exposure','Toxinbelastung','negative','venom',{},.023,0,2,{}),
('venomous','Venom Effect','Giftwirkung','negative','venom',{'initiative':-.07},.017,0,1,{}),
('feared','Fear','Angst','negative','sonic',{'attack':-.13,'accuracy':-.08},0,0,1,{}),
('exhausted','Exhaustion','Erschöpfung','negative','physical',{'initiative':-.14,'attack':-.08},0,0,1,{}),
('disoriented','Disoriented','Desorientiert','negative','physical',{'accuracy':-.15,'evasion':-.05},0,0,1,{}),
('restrained','Restrained','Festgesetzt','negative','constriction',{'initiative':-.18,'evasion':-.10},0,0,1,{}),
('off_balance','Off Balance','Aus dem Gleichgewicht','negative','impact',{'defense':-.10,'initiative':-.13},0,0,1,{}),
('camouflaged','Camouflaged','Getarnt','positive','physical',{'evasion':.14},0,0,1,{}),
('hunt_mark','Hunt Mark','Jagdmarke','negative','physical',{'damage_taken':.09},0,0,1,{}),
('pack_morale','Pack Morale','Rudelmoral','positive','sonic',{'attack':.08,'initiative':.08},0,0,1,{}),
('guarded','Guard Stance','Schutzstellung','positive','physical',{'defense':.17},0,0,1,{}),
('alert','Alert','Wachsam','positive','physical',{'accuracy':.12,'status_resistance':.08},0,0,1,{}),
('adrenaline_surge','Adrenaline Surge','Adrenalinschub','positive','impact',{'attack':.16,'defense':-.08},0,0,1,{}),
('bleeding','Fatigue Mark','Belastungsmarke','negative','physical',{},.018,0,1,{}),
('exposed','Exposed','Ungeschützt','negative','physical',{'defense':-.13},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','physical',{'initiative':-.18},0,0,1,{}),
('regenerating','Restoring','Erholend','positive','physical',{},0,.027,1,{}),
('fortified','Steady Stance','Standfeste Haltung','positive','impact',{'defense':.20},0,0,1,{}),
('focused','Keen Focus','Wachsamer Fokus','positive','physical',{'accuracy':.13,'crit':.05},0,0,1,{}),
('rooted','Hesitating','Zögernd','negative','physical',{'initiative':-.13,'evasion':-.10},0,0,1,{}),
('stunned','Disoriented Pause','Orientierungspause','negative','impact',{},0,0,1,{'stun':True}),
('shielded','Sheltering','Geschützt','positive','physical',{'damage_taken':-.10},0,0,1,{}),
('haste','Quickened','Beschleunigt','positive','physical',{'initiative':.18},0,0,1,{}),
('marked','Attention Mark','Aufmerksamkeitsmarke','negative','physical',{'damage_taken':.10},0,0,1,{}),
('cloaked','Concealed','Verborgen','positive','physical',{'evasion':.15},0,0,1,{}),
('warded','Adapted','Angepasst','positive','physical',{'status_resistance':.13},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','physical',{'attack':-.12},0,0,1,{}),
('inspired','Coordinated','Koordiniert','positive','sonic',{'attack':.08,'accuracy':.06},0,0,1,{}),
('empowered','Energized','Aktiviert','positive','physical',{'attack':.13},0,0,1,{}),
('enraged','Agitated','Aufgeregt','positive','impact',{'attack':.16,'defense':-.10},0,0,1,{}),
('blessed','Composed','Gefasst','positive','physical',{'status_resistance':.10,'defense':.07},0,0,1,{}),
('counterattack','Reactive Guard','Reaktive Abwehr','positive','physical',{},0,0,1,{'counter':True}),
('last_stand','Resolve','Entschlossenheit','positive','physical',{'defense':.12,'attack':.08},0,0,1,{}),
('rallying_cry','Warning Call','Warnruf','positive','sonic',{'initiative':.08,'status_resistance':.06},0,0,1,{}),
('lucky_momentum','Nimble Momentum','Flinker Schwung','positive','physical',{'crit':.07,'evasion':.05},0,0,1,{}),
('burrowed','Burrowed','Eingegraben','positive','physical',{},0,0,1,{}),
('feign_death','Feigning Stillness','Regungslosigkeit','positive','physical',{'evasion':.13,'damage_taken':-.08},0,0,1,{}),
('quill_guard','Quill Guard','Stachelschutz','positive','abrasion',{'defense':.12},0,0,1,{'reflect':.08}),
('water_ready','Water Ready','Wasserbereit','positive','physical',{'initiative':.09,'evasion':.07},0,0,1,{}),
('air_ready','Air Ready','Flugbereit','positive','physical',{'initiative':.12,'evasion':.06},0,0,1,{}),
('thermal_adapted','Climate Adapted','Klimaangepasst','positive','physical',{'status_resistance':.10},0,0,1,{'resistance_mods':{'impact':.05,'venom':.05}}),
('dust_blind','Dust-blinded','Staubblind','negative','physical',{'accuracy':-.1},0,0,1,{}),
('chilled','Chilled','Ausgekühlt','negative','physical',{'initiative':-.10},0,0,1,{}),
('low_visibility','Low Visibility','Geringe Sicht','negative','physical',{'accuracy':-.08},0,0,1,{}),
('wet','Wet','Nass','negative','physical',{'initiative':-.04},0,0,1,{}),
('temporary_immunity','Brief Adaptation','Kurze Anpassung','positive','physical',{},0,0,1,{'immunity':True}),
('disarmed','Unsettled','Verunsichert','negative','physical',{'attack':-.07},0,0,1,{}),
('silenced','Distracted','Abgelenkt','negative','sonic',{},0,0,1,{'silence':True})]
STATUS_BY_TYPE=dict(zip(dmg,['weakened','hunt_mark','exposed','off_balance','marked','poisoned','restrained','exhausted','disoriented']))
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
    if flags.get('counter'):
        en.append('40% chance to counter an attacker once per action');dg.append('40 % Chance auf einen Gegenangriff pro Aktion')
    desc=tr(name+': '+('; '.join(en) or 'Temporary combat state.'),ger+': '+('; '.join(dg) or 'Vorübergehender Kampfzustand.'))
    status_defs.append(dict(id=id,name=name,kind=kind,mods=mods,dot=dot,hot=hot,stack=stack,damage_type=typ,description=desc,
        icon_prompt=name+', one clear high-contrast color-coded natural wildlife status emblem, exactly centered on neutral medium gray, no text',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('stamina','Stamina','Ausdauer','#92ba86',10,7,2,0,'Finite abstract energy for movement; renews every turn.','Begrenzte abstrakte Bewegungsenergie erneuert sich pro Zug.'),
('focus','Focus','Fokus','#b8c5a4',10,7,2,0,'Attention for precision and control.','Aufmerksamkeit für Präzision und Kontrolle.'),
('resolve','Resolve','Entschlossenheit','#bfd2a4',10,7,2,0,'Abstract resilience and composure.','Abstrakte Widerstandskraft und Gelassenheit.'),
('adrenaline','Adrenaline','Adrenalin','#d29769',10,5,1,1,'Abstract momentum generated through actions.','Abstrakter Schwung entsteht durch Aktionen.'),
('instinct','Instinct','Instinkt','#c0ab82',10,7,1,1,'Abstract natural reaction reserve.','Abstrakte natürliche Reaktionsreserve.'),
('momentum','Momentum','Schwung','#93b6a3',10,5,1,1,'Abstract energy gathered through movement.','Abstrakte Energie durch Bewegung.'),
('coordination','Coordination','Koordination','#adba7f',10,5,1,1,'Team rhythm and shared attention.','Teamrhythmus und gemeinsame Aufmerksamkeit.'),
('reserve','Reserve','Reserve','#baaf9b',10,7,1,0,'Finite reserve of recuperative effort.','Begrenzte Erholungsreserve.')]
resource_defs=[];rs_name={};rs_de={}
for id,name,ger,color,max_,start,regen,gain,desc,descde in RESOURCE:
    tr(name,ger);tr(desc,descde);rs_name[id]=name;rs_de[id]=ger
    resource_defs.append(dict(id=id,name=name,color=color,max=max_,start=start,regen=regen,action_gain=gain,description=desc,icon_prompt='A single bold natural wildlife resource emblem: '+name+', '+color+ ' stone and leaf, centered neutral gray'))
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:x[8].split() for x in CLASS},'groups':{'faction':{}},'default':[]})
character=orig('content/character_rules.json')
# Size effects are small, external anatomy modifiers; all species have identical
# rarity tables and baseline progression. More decisive attacks, slightly less
# inflated high-level HP to keep stress tests efficient without making small
# animals strictly worse than large ones.
character['gender_weights']={'female':50,'male':50,'nonbinary':0}
character['stats']['hp']['level']=3.2
character['stats']['attack']['max_terms'][0]['coefficient']=1.66
out('content/character_rules.json',character);out('content/rarity.json',orig('content/rarity.json'));out('content/balancing.json',orig('content/balancing.json'))
out('content/summons.json',{'max_per_team':0,'max_per_owner':0,'max_total_per_team':0,'templates':[],'enabled':False})
summon_names={};summon_de={}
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
    elif op=='summon':a=f'Call {summon_names[e["summon"]]}';b=f'Ruft: {summon_de[e["summon"]]}'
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
    elif code=='lightning_combo':cost=3;cd=2;e=[spec_hit('sonic',.91*factor,arg,.23),st('disoriented',2,.58)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('exhausted',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('exhausted',2,.65)]
    elif code=='power_disrupt':cat,cost,cd='debuff',3,2;e=[d(.88),eff('dispel',1),st(arg,2,.75)]
    elif code=='dispel':cat,cost,cd='control',2,2;e=[eff('dispel',2),st('exposed',2,.68)]
    elif code=='drain':cat,cost,cd='control',2,2;e=[d(.62),eff('drain_resource',2,resource=arg),st('exhausted',2,.70)]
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
    elif code=='field_seal':cat,target,cost,cd='buff','all_allies',3,3;e=[st('thermal_adapted',2,1),eff('shield',.05)]
    elif code=='repair':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.16),st('regenerating',3,1)]
    elif code=='overclock':cat,target,cost,cd='buff','self',2,2;e=[st('adrenaline_surge',2,1),eff('resource',1,resource=main)]
    elif code=='mutate':cat,target,cost,cd='buff','self',3,2;e=[st('empowered',3,1),st('warded',2,1)]
    elif code=='burrow':cat,target,cost,cd='buff','self',2,3;e=[st('burrowed',2,1),st('guarded',2,1)]
    elif code=='stillness':cat,target,cost,cd='buff','self',2,2;e=[st('feign_death',2,1),eff('cleanse',1)]
    elif code=='quills':cat,target,cost,cd='buff','self',2,2;e=[st('quill_guard',2,1),eff('shield',.08)]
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
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='instinct'),eff('cleanse',1)]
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
    result={'id':'wd_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast natural foliage emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
        'classes':[cl]}
    if cat!='passive':
        if cost:
            result['resource_costs']={main:cost}
            if len(res)>1 and (cost>=4 or (res[1] in ['instinct','reserve'] and target in ['enemy','all_enemies','random_enemies'])):
                result['resource_costs'][res[1]]=2 if cost>=4 else 1
        else:result['ap']=0
    if code=='burrow':result['movements']=['burrow']
    result['ability_type']='reaction' if cat=='passive' and any(x['op'] in ('counter','survive','passive_reflect') for x in e) else 'passive' if cat=='passive' else 'ultimate' if idx>=18 else 'active'
    if idx>=18:
        assert cat!='passive';result['cooldown']=max(3,result['cooldown']);result['resource_costs']={main:max(4,cost)}
    elif cat!='passive' and all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in e):result['copyable']=True
    return result

# Twenty distinct class kits: twenty moves each, with two bounded ultimates.
# All name/effect combinations are abstract and non-graphic; defeated animals
# are incapacitated, never represented as killed. The class roles do not
# overwrite animal morphology.
COURSES={
'apex_predator':"""Predatory Focus|Jagdinstinkt|precision;Patient Watch|Geduldige Wacht|focus;Dominant Presence|Dominante Präsenz|mark:feared;Natural Guard|Natürliche Deckung|guard_hit;Keen Senses|Scharfe Sinne|pass_accuracy;Restless Pursuit|Ruhelose Verfolgung|hurt;Measured Pressure|Bemessener Druck|pierce;Pursuit Reserve|Verfolgungsreserve|reload;Hunt Rhythm|Jagdrhythmus|combo:hunt_mark;Silent Focus|Stiller Fokus|purge_focus;Relentless Chase|Unerbittliche Verfolgung|double;Savage Persistence|Zähe Beharrlichkeit|pass_survive;Wild Pressure|Wilder Druck|area_debuff:feared;Alert Prowl|Wachsames Pirschen|self_evasion;Natural Momentum|Natürlicher Schwung|pass_type;Resolute Advance|Entschlossener Vorstoß|secondary_combo:exhausted;Unbroken Focus|Ungebrochener Fokus|pass_crit_damage;Pursuit Echo|Verfolgungsecho|random:hunt_mark;Apex Momentum|Spitzenschwung|burst;Apex Presence|Spitzenpräsenz|area_ultimate""",
'ambusher':"""Silent Approach|Stille Annäherung|mark:hunt_mark;Hidden Stillness|Verborgene Ruhe|stillness;Evasive Leap|Ausweichsprung|self_evasion;Quiet Reserve|Stille Reserve|reload;Watchful Silence|Wachsame Stille|pass_evasion;Soft Footfall|Leiser Schritt|precision;Shade Return|Rückkehr in Schatten|heal_cloak;Surprise Rhythm|Überraschungsrhythmus|dual;Hidden Opportunity|Verborgene Gelegenheit|combo:marked;Forest Patience|Waldgeduld|pass_accuracy;Brief Distraction|Kurze Ablenkung|control:disoriented;Leaf Shadow|Blattschatten|purge_focus;Hidden Signal|Verstecktes Signal|random:off_balance;Unseen Momentum|Unsichtbarer Schwung|pass_initiative;Stillness Shift|Ruhewechsel|guard_hit;Uncertain Direction|Unsichere Richtung|area_debuff:marked;Quiet Resolve|Stiller Wille|pass_resist;Marked Passage|Markierter Pfad|secondary_combo:hunt_mark;Silent Crescendo|Stiller Höhepunkt|execute;Canopy Surprise|Kronendachüberraschung|area_combo:hunt_mark""",
'pack_hunter':"""Pack Assault|Rudelangriff|dual;Shared Watch|Gemeinsame Wacht|teamfocus;Pack Reserve|Rudelreserve|reload;Companion Guard|Gefährtenschutz|guard_ally;Togetherness|Zusammenhalt|pass_team;Shared Momentum|Gemeinsamer Schwung|gift:coordination;Pack Signal|Rudelsignal|mark:hunt_mark;Coordinated Pressure|Koordinierter Druck|combo:hunt_mark;Pack Retreat|Rudelrückzug|teamward;Synchronized Rhythm|Synchroner Rhythmus|teamfocus_haste;Cooperative Response|Kooperative Reaktion|counter_buff;Pack Recovery|Rudelerholung|teamregen;Faithful Alert|Treue Wachsamkeit|pass_resist;Shared Opportunity|Gemeinsame Gelegenheit|area_debuff:marked;Following the Pack|Dem Rudel folgen|random:slowed;Stable Formation|Stabile Formation|teamguard;Pack Tenacity|Rudelzähigkeit|pass_counter;Rallying Advance|Sammelvorstoß|team_ap;Pack Convergence|Rudelzusammenkunft|area_combo:hunt_mark;United Shelter|Gemeinsame Zuflucht|sanctuary""",
'juggernaut':"""Steady Impact|Standfester Impuls|guard_hit;Thick Hide|Dicke Haut|opening;Firm Stance|Feste Haltung|fortify;Measured Momentum|Bemessener Schwung|focus;Strong Constitution|Starke Konstitution|pass_resist;Trampling Charge|Stampfender Anlauf|area;Earth Tremor|Bodenerschütterung|area_control:off_balance;Enduring Reserve|Ausdauerreserve|reload;Weight of Resolve|Gewicht des Willens|hurt;Natural Bulwark|Natürliches Bollwerk|guard_ally;Broad Presence|Breite Präsenz|area_debuff:disoriented;Persistent Guard|Beharrliche Wache|counter_buff;Massive Resolve|Massige Entschlossenheit|pass_survive;Stable Momentum|Stabiler Schwung|pass_roundheal;Steady Shelter|Standfeste Zuflucht|teamshield;Disrupting Footfall|Störender Schritt|control:off_balance;Shared Stability|Gemeinsame Stabilität|teamguard;Pressure Wave|Druckwelle|area_combo:off_balance;Living Fortress|Lebende Festung|last_stand;Rolling Momentum|Rollender Schwung|area_ultimate""",
'venomous':"""Venomous Bite|Giftbiss|dot:poisoned;Toxin Reserve|Giftreserve|reload;Warning Signal|Warnsignal|mark:venomous;Protective Stillness|Schützende Ruhe|stillness;Toxin Adaptation|Giftanpassung|pass_resist;Patient Venom|Geduldige Giftwirkung|dot_combo:poisoned;Natural Toxin|Natürliches Gift|secondary_dot:venomous;Concentrated Focus|Konzentrierter Fokus|focus;Toxic Exposure|Giftbelastung|area_dot:poisoned;Measured Reaction|Bemessene Reaktion|control:slowed;Venom Resilience|Giftwiderstand|adapt;Patient Recovery|Geduldige Erholung|heal_cloak;Unusual Chemistry|Ungewöhnliche Biologie|pass_status;Steady Alert|Stete Wachsamkeit|purge_focus;Toxin Echo|Giftecho|combo:venomous;Chemical Tolerance|Chemische Toleranz|pass_utility;Shared Caution|Gemeinsame Vorsicht|teamward;Venom Pattern|Giftmuster|area_debuff:exhausted;Venomous Coalition|Giftkoalition|area_combo:poisoned;Toxic Cascade|Giftkaskade|burst""",
'constrictor':"""Crushing Grip|Umschlingender Griff|control:restrained;Coiled Patience|Eingerollte Geduld|focus;Still Coil|Ruhige Schlinge|stillness;Coil Reserve|Schlingenreserve|reload;Serpentine Strength|Schlangenkraft|pass_type;Measured Coil|Bemessene Schlinge|guard_hit;Firm Hold|Fester Halt|hard_control:restrained;Curved Momentum|Gekrümmter Schwung|secondary;Slow Rhythm|Langsamer Rhythmus|combo:restrained;Coil Release|Gelöste Schlinge|self_evasion;Quiet Persistence|Stille Beharrlichkeit|pass_survive;Ground Stillness|Bodenruhe|heal_cloak;Serpentine Awareness|Schlangenwahrnehmung|pass_status;Coil Echo|Schlingenecho|random:slowed;Weighted Contact|Gewichteter Kontakt|hurt;Curled Refuge|Eingerollter Schutz|fortify;Loop of Resolve|Schleife des Willens|pass_resist;Stilled Movement|Gebremste Bewegung|power_disrupt:restrained;Complete Coil|Vollständige Schlinge|burst;Unbound Resolve|Ungebundener Wille|last_stand""",
'aerial_hunter':"""Sonic Dive|Schalltauchflug|precision;Sky Watch|Himmelswache|focus;Airborne Echo|Luftecho|mark:hunt_mark;Glide Reserve|Gleitreserve|reload;Sharp Vision|Scharfes Sehen|pass_accuracy;Swift Arc|Schneller Bogen|double;High Alert|Hohe Wachsamkeit|self_evasion;Sky Signal|Himmelssignal|teamfocus;Wingbeat Echo|Flügelschlagecho|secondary_dot:disoriented;Airborne Pressure|Luftdruck|random:off_balance;Wide Circles|Weite Kreise|area;Aerial Superiority|Luftherrschaft|teamfocus_haste;Wind Awareness|Windwahrnehmung|pass_evasion;Return to Perch|Rückkehr zum Ruheplatz|heal_cloak;Marked Descent|Markierter Abstieg|combo:hunt_mark;Thermal Ride|Thermikflug|pass_initiative;Aerial Coordination|Luftkoordination|gift:momentum;Horizon Call|Horizontsruf|area_debuff:marked;Skyward Momentum|Himmelwärts-Schwung|burst;Broad Wingbeat|Breiter Flügelschlag|area_ultimate""",
'berserker':"""Adrenaline Rush|Adrenalinsturm|hurt;Intense Focus|Intensiver Fokus|focus;Wild Momentum|Wilder Schwung|mark:off_balance;Rising Pressure|Steigender Druck|dual;Adrenaline Reserve|Adrenalinreserve|reload;Unbroken Rhythm|Ungebrochener Rhythmus|pass_type;Driven Advance|Getriebener Vorstoß|secondary;Energy Surge|Energieschub|overclock;Surge of Resolve|Willensschub|guard_hit;Restless Energy|Ruhelose Energie|pass_crit_damage;Stubborn Momentum|Störrischer Schwung|counter_buff;Rising Echo|Steigendes Echo|area;Persistent Drive|Beharrlicher Drang|pass_survive;Unyielding Pace|Unnachgiebiges Tempo|combo:exhausted;Brief Recovery|Kurze Erholung|heal_cloak;Territorial Agitation|Reviererregung|control:feared;Vital Resistance|Lebendige Resistenz|pass_resist;Surging Advance|Aufwallender Vorstoß|random:off_balance;Wild Crescendo|Wilder Höhepunkt|burst;Lasting Momentum|Anhaltender Schwung|area_ultimate""",
'guardian':"""Protective Stance|Schutzhaltung|guard_ally;Steady Presence|Standfeste Präsenz|fortify;Defensive Response|Defensiver Impuls|guard_hit;Shared Shelter|Gemeinsamer Schutz|teamguard;Natural Protection|Natürlicher Schutz|opening;Calm Alert|Ruhige Wachsamkeit|focus;Guarded Rest|Geschützte Ruhe|shield_heal;Reactive Guard|Reaktive Abwehr|counter_buff;Guard Reserve|Wachreserve|reload;Protective Habit|Schutzgewohnheit|pass_counter;Common Shield|Gemeinsamer Schild|teamshield;Quiet Reassurance|Stille Beruhigung|teamward;Guardian's Reserve|Wächterreserve|gift:resolve;Together in Cover|Zusammen in Deckung|teamcleanse;Stalwart Presence|Standhafte Präsenz|pass_resist;Safe Return|Sichere Rückkehr|heal_shield;Patient Guardian|Geduldiger Wächter|pass_roundheal;Warning Presence|Warnende Präsenz|area_debuff:feared;Unbroken Guardian|Ungebrochener Wächter|last_stand;Safe Haven|Sicherer Rückzugsort|sanctuary""",
'opportunist':"""Keen Opportunity|Scharfe Gelegenheit|precision;Watch for Weakness|Schwäche erkennen|mark:exposed;Step Aside|Beiseitespringen|self_evasion;Patience Reserve|Geduldsreserve|reload;Natural Cunning|Natürliche List|pass_crit;Return to Cover|Rückkehr zur Deckung|heal_cloak;Careful Probe|Vorsichtige Prüfung|secondary;Follow the Mark|Der Marke folgen|combo:hunt_mark;Change the Rhythm|Rhythmus ändern|control:disoriented;Quick Thought|Schneller Gedanke|pass_initiative;Opportunity Shift|Gelegenheitswechsel|double;Wait for Opening|Auf eine Öffnung warten|purge_focus;Hidden Echo|Verborgenes Echo|random:off_balance;Swift Retort|Schnelle Erwiderung|counter_buff;Uncertain Target|Unsicheres Ziel|mark:slowed;Resourceful Instinct|Einfallsreicher Instinkt|pass_utility;Shifted Momentum|Verlagerter Schwung|secondary_combo:exposed;Patient Advance|Geduldiger Vorstoß|hurt;Decisive Opening|Entscheidende Lücke|execute;Opportunity Cascade|Gelegenheitskaskade|area_combo:marked""",
'endurance_hunter':"""Long Pursuit|Lange Verfolgung|hurt;Restorative Pace|Erholendes Tempo|hot;Steady Breathing|Ruhiger Atem|reload;Resilient Pace|Widerstandsfähiges Tempo|pass_roundheal;Measured Progress|Bemessener Fortschritt|precision;Step by Step|Schritt für Schritt|guard_hit;Unflagging Will|Unermüdlicher Wille|pass_survive;Long Trail|Langer Pfad|combo:exhausted;Watchful Recovery|Wachsame Erholung|heal_shield;Enduring Resolve|Ausdauernder Wille|pass_resist;Tireless Momentum|Unermüdlicher Schwung|dual;Pacing Signal|Temposignal|teamfocus;Uneven Rhythm|Unregelmäßiger Rhythmus|control:exhausted;Steady Retreat|Stetiger Rückzug|self_evasion;Recovery Circle|Erholungskreis|teamregen;Sustained Awareness|Anhaltende Wahrnehmung|pass_accuracy;Patient Pressure|Geduldiger Druck|area_debuff:exhausted;Fresh Reserve|Frische Reserve|purge_focus;Never Falter|Niemals nachlassen|last_stand;Endless Trail|Endloser Pfad|burst""",
'territorial_defender':"""Territorial Roar|Revierruf|control:feared;Boundary Stance|Grenzhaltung|fortify;Watch the Edge|Rand beobachten|mark:marked;Territory Reserve|Revierreserve|reload;Native Resolve|Heimischer Wille|opening;Responsive Boundary|Reaktive Grenze|counter_buff;Contested Ground|Umkämpfter Boden|area_control:off_balance;Steady Patrol|Stetiger Reviergang|pass_counter;Guarded Range|Geschützter Bereich|guard_ally;Boundary Warning|Grenzwarnung|area_debuff:feared;Safe Retreat|Sicherer Rückzug|heal_shield;Territorial Strength|Revierkraft|pass_resist;Hesitant Advance|Zögernder Vorstoß|combo:off_balance;Range Survey|Revierschau|focus;Persistent Presence|Beharrliche Präsenz|pass_survive;Homeward Coordination|Heimwärts-Koordination|teamguard;Common Alert|Gemeinsame Wachsamkeit|teamfocus;Boundary Ripple|Grenzwelle|area_combo:off_balance;Unbroken Boundary|Ungebrochene Grenze|last_stand;Territorial Haven|Revierzuflucht|sanctuary""",
'trickster':"""Feign Death|Totstellen|stillness;False Direction|Falsche Richtung|mark:disoriented;Evasive Rhythm|Ausweichrhythmus|self_evasion;Quiet Reset|Stiller Neustart|purge_focus;Natural Playfulness|Natürliche Verspieltheit|pass_evasion;Distract Attention|Aufmerksamkeit ablenken|control:slowed;Curious Probe|Neugierige Prüfung|secondary;Sudden Movement|Plötzliche Bewegung|double;Change of Pace|Tempowechsel|random:off_balance;Trickster Reserve|Täuscherreserve|reload;Concealed Recovery|Verborgene Erholung|heal_cloak;Playful Instinct|Spielinstinkt|pass_initiative;Wrong Turn|Falsche Abzweigung|area_debuff:disoriented;Shared Diversion|Gemeinsame Ablenkung|teamfocus_haste;Quick Reversal|Schnelle Umkehr|counter_buff;Unsettled Rhythm|Gestörter Rhythmus|combo:disoriented;Surprising Resolve|Überraschender Wille|pass_utility;Attention Shift|Aufmerksamkeitswechsel|power_disrupt:marked;Wild Mirage|Wilde Täuschung|area_combo:disoriented;Elusive Retreat|Flüchtiger Rückzug|sanctuary""",
'scavenger':"""Foraging Instinct|Suchinstinkt|pass_utility;Natural Recovery|Natürliche Erholung|heal;Find Reserve|Reserve finden|reload;Shared Find|Geteilter Fund|gift:reserve;Quiet Shelter|Stiller Schutz|guard_ally;Restorative Moment|Erholungsmoment|hot;Keen Nose|Scharfe Nase|pass_accuracy;Patient Search|Geduldige Suche|mark:marked;Recovered Pace|Wiedergewonnenes Tempo|heal_shield;Resource Sharing|Ressourcenteilung|team_ap;Foraging Focus|Suchfokus|purge_focus;Unseen Find|Ungesehener Fund|self_evasion;Careful Recovery|Vorsichtige Genesung|pass_heal;Group Rest|Gruppenruhe|groupheal;Natural Reserve|Natürliche Reserve|pass_resist;Safe Forage|Sichere Suche|teamcleanse;Resting Circle|Ruhekreis|teamregen;Patient Persistence|Geduldige Beharrlichkeit|heal_deep;Abundant Reserve|Reiche Reserve|sanctuary;Return to Activity|Rückkehr zur Aktivität|revive""",
'swarm_fighter':"""Many Motions|Viele Bewegungen|double;Shared Rhythm|Geteilter Rhythmus|teamfocus;Small Presence|Kleine Präsenz|self_evasion;Collective Reserve|Kollektivreserve|reload;Swarm Instinct|Schwarminstinkt|pass_team;Overlapping Motion|Überlagerte Bewegung|random:disoriented;Layered Momentum|Geschichteter Schwung|dual;Coordinated Mark|Koordinierte Marke|mark:marked;Crowded Echo|Gedrängtes Echo|area;Common Direction|Gemeinsame Richtung|teamfocus_haste;Distributed Awareness|Verteilte Wahrnehmung|pass_status;Ripple Effect|Welleneffekt|area_debuff:off_balance;Swift Cluster|Flinke Gruppe|combo:marked;Brief Recovery|Kurze Erholung|heal_cloak;Flexible Formation|Flexible Formation|teamguard;Quick Swarm|Flinker Schwarm|pass_evasion;Group Signal|Gruppensignal|gift:coordination;Many Paths Strike|Vielpfadimpuls|area_combo:marked;Collective Momentum|Kollektivschwung|area_ultimate;Unbroken Swarm|Ungebrochener Schwarm|sanctuary""",
'disruptor':"""Startle Call|Schreckruf|control:disoriented;Shifting Focus|Wechselnder Fokus|mark:off_balance;Disrupting Reserve|Störreserve|reload;Watchful Alert|Wachsame Aufmerksamkeit|focus;Sensory Acuity|Sinnenschärfe|pass_status;Interrupted Rhythm|Unterbrochener Rhythmus|hard_control:slowed;Unsettled Presence|Verunsichernde Präsenz|area_debuff:feared;Brief Distraction|Kurze Ablenkung|power_disrupt:disoriented;Attention Drain|Aufmerksamkeitsentzug|drain:focus;Nimble Response|Flinke Reaktion|self_evasion;Echoed Interruption|Echo-Unterbrechung|random:marked;Unexpected Cue|Unerwartetes Signal|secondary_combo:off_balance;Sensing Change|Veränderung wahrnehmen|pass_accuracy;Controlled Disturbance|Kontrollierte Störung|area_control:disoriented;Reorient|Neu orientieren|purge_focus;Shared Warning|Gemeinsame Warnung|teamward;Persistent Alert|Anhaltende Wachsamkeit|pass_resist;Broken Rhythm|Gebrochener Rhythmus|combo:disoriented;Resonant Disruption|Resonante Störung|area_combo:off_balance;Disorienting Chorus|Desorientierender Chor|area_ultimate""",
'scout':"""Warning Call|Warnruf|teamfocus_haste;Sensory Mark|Sinnesmarke|mark:marked;Watchful Step|Wachsamer Schritt|self_evasion;Scout Reserve|Kundschafterreserve|reload;Awareness|Aufmerksamkeit|pass_accuracy;Reading the Ground|Boden lesen|focus;Quiet Warning|Stille Warnung|control:slowed;Guide the Group|Gruppe führen|teamguard;Quick Return|Schnelle Rückkehr|heal_cloak;Shared Alert|Gemeinsame Wachsamkeit|teamfocus;Sharp Instinct|Scharfer Instinkt|pass_initiative;Trail Sign|Pfadzeichen|random:hunt_mark;Scan the Surrounding|Umgebung prüfen|area_debuff:marked;Protected Guide|Geschützter Führer|guard_ally;Group Awareness|Gruppenwahrnehmung|gift:focus;Keen Hearing|Scharfes Gehör|pass_utility;Early Signal|Frühes Signal|team_ap;Safe Detour|Sicherer Umweg|purge_focus;Wide Horizon|Weiter Horizont|area_combo:marked;Safe Passage|Sichere Passage|sanctuary""",
'burrower':"""Burrow Retreat|Rückzug in den Bau|burrow;Digging Reserve|Grabreserve|reload;Defensive Curl|Schutzrolle|fortify;Hidden Watch|Verborgene Wacht|focus;Underground Resolve|Unterirdischer Wille|opening;Earth Adaptation|Erdanpassung|adapt;Burrow Rhythm|Baurhythmus|guard_hit;Return from Earth|Rückkehr aus der Erde|heal_cloak;Ground Disturbance|Bodenstörung|control:off_balance;Safe Burrow|Sicherer Bau|guard_ally;Patient Digging|Geduldiges Graben|pass_resist;Hidden Shelter|Verborgener Schutz|heal_shield;Earth Ripple|Erdwelle|area_debuff:slowed;Under Cover|Unter Deckung|stillness;Burrowing Resolve|Grabentschlossenheit|pass_survive;Fresh Air|Frische Luft|purge_focus;Deep Rest|Tiefe Ruhe|pass_roundheal;Defensive Return|Defensive Rückkehr|counter_buff;Earthbound Refuge|Erdgebundener Rückzug|last_stand;Hidden Haven|Verborgene Zuflucht|sanctuary""",
'alpha':"""Rally Call|Sammelruf|teamfocus;Group Reserve|Gruppenreserve|reload;Calm Presence|Ruhige Präsenz|teamward;Signal Guard|Signalwache|guard_ally;Leadership Instinct|Führungsinstinkt|pass_team;Shared Purpose|Gemeinsames Ziel|gift:coordination;Coordinated Tempo|Koordiniertes Tempo|teamfocus_haste;Community Resolve|Gemeinschaftswille|teamguard;Warning Mark|Warnmarke|mark:feared;Calm Recovery|Ruhige Erholung|teamregen;Collected Focus|Gesammelter Fokus|purge_focus;Protective Presence|Schützende Präsenz|pass_resist;Unifying Call|Einender Ruf|team_ap;Group Reset|Gruppenneustart|teamcleanse;Steady Call|Steter Ruf|area_debuff:disoriented;Alpha Awareness|Leittierwahrnehmung|pass_initiative;Quiet Gathering|Stille Versammlung|shield_heal;Gathered Momentum|Gesammelter Schwung|teamshield;United Advance|Gemeinsamer Vorstoß|area_ultimate;Shared Haven|Gemeinsame Zuflucht|sanctuary""",
'survivor':"""Resilient Instinct|Widerstandsinstinkt|fortify;Rest and Recover|Ruhen und Erholen|hot;Survival Reserve|Überlebensreserve|reload;Natural Shelter|Natürlicher Schutz|guard_ally;Iron Constitution|Eiserne Konstitution|pass_resist;Climate Adaptation|Klimaanpassung|adapt;Quiet Persistence|Stille Beharrlichkeit|pass_survive;Steady Recovery|Stetige Erholung|heal_shield;Watchful Refuge|Wachsame Zuflucht|focus;Restorative Habit|Erholungsgewohnheit|pass_roundheal;Defensive Response|Defensive Reaktion|counter_buff;Common Rest|Gemeinsame Ruhe|teamregen;Weathered Resolve|Verwitterter Wille|pass_heal;Cautious Retreat|Vorsichtiger Rückzug|heal_cloak;Environmental Alert|Umweltwahrnehmung|field_seal;Defensive Shelter|Defensiver Schutz|teamguard;Shared Calm|Gemeinsame Ruhe|teamward;Return to Strength|Rückkehr zur Stärke|heal_deep;Lasting Resolve|Dauerhafter Wille|last_stand;Survival Sanctuary|Überlebenszuflucht|sanctuary"""}
# No generic type should imply a missing organ, so most general class attacks
# represent natural motion or physical contact. Taxon abilities below use the
# exact relevant natural organs and restrict eligibility.
general_types={'apex_predator':('physical','piercing'),'ambusher':('physical','impact'),'pack_hunter':('physical','sonic'),'venomous':('venom','physical'),'constrictor':('constriction','physical'),'aerial_hunter':('physical','sonic'),'berserker':('impact','physical'),'opportunist':('physical','impact'),'endurance_hunter':('physical','impact'),'scavenger':('physical','impact'),'swarm_fighter':('physical','impact')}
for ci,c in enumerate(CLASS):
 cl,_,_,_,_,_,typ,typ2,res,*_=c
 typ,typ2=general_types.get(cl,(typ,typ2))
 course=[l.split('|') for l in COURSES[cl].split(';')]
 assert len(course)==20,(cl,len(course))
 acts=[]
 for idx,(name,ger,code) in enumerate(course):
  a=skill(cl,typ,typ2,res.split(),idx,name,ger,code,ci);a['icon_prompt']=name+', one centered abstract natural movement or leaf-and-paw motif, no injury depiction, neutral medium gray, no text'
  if cl=='burrower':a['movements']=['burrow']
  if cl=='aerial_hunter':a['movements']=['fly']
  if cl=='constrictor':a['anatomies']=['serpentine']
  if cl in ('juggernaut','territorial_defender','burrower') and a['target'] in ['all_enemies','random_enemies']:a['grounded']=True
  if cl in ('scout','disruptor') and a['target'] in ['enemy','all_enemies','random_enemies']:a['movement_counter']=True
  if 'execute' in code:
   for e in a['effects']:
    if e['op']=='damage' and 'execute' in e:e['execute']=.27
  ability_defs.append(a);acts.append(a)
 class_abilities[cl]=acts
# Shared general instincts + group-restricted innate potential and specific
# taxon actions. Abilities use exact anatomy and actual selected taxon IDs.
def ab(id,n,g,e,category='passive',target='self',**req):
 passive=category=='passive';pairs=[effect_descriptions(v) for v in e]
 return dict(id=id,name=tr(n,g),description=tr(n+' — '+'; '.join(x[0] for x in pairs),g+' — '+'; '.join(x[1] for x in pairs)),category=category,ability_type='reaction' if passive and any(x['op'] in ('counter','survive','passive_reflect') for x in e) else 'passive' if passive else 'active',target=target,rank=1,level=1,ap=0 if passive else 2,cooldown=0 if passive else 2,max_level=5,accuracy=1 if passive else .94,critical=not passive,effects=e,tags=['animal','instinct'],weight=.8,icon=category,animation='physical',icon_prompt=n+', one centered symbolic natural wildlife motif, no gore, neutral gray, no text',**req)
for i,(gid,n,g,co,icon,stat,strong,weak) in enumerate(GROUPS):
 e=[pmod(stat,.026),eff('passive_type',.035,type=strong),pmod('status_resistance' if i%2 else 'resistance',.012)]
 ability_defs.append(ab('wd_group_'+gid,n+' Natural Instinct',g+'-Naturinstinkt',e,species=[gid]))
def subs(match):
 return [s['id'] for p in profiles.values() for s in p['subtypes'] if match(s)]
specific=[
('death_roll','Death Roll','Drehimpuls',[hit('impact',.75),st('off_balance',1,.65)],'control','enemy',subs(lambda s:'crocodil' in s['scientific_name'].lower() or s['scientific_name'].startswith(('Alligator','Caiman','Gavialis')) or s['scientific_name'].startswith('Crocodylus'))),
('iron_quills','Iron Quills','Stachelreflex',[eff('passive_reflect',.07),pmod('defense',.03)],'passive','self',subs(lambda s:any(x in s['name'] for x in ('Hedgehog','Porcupine')))),
('quill_stance','Quill Stance','Stachelschutzstellung',[st('quill_guard',2,1),eff('shield',.08)],'buff','self',subs(lambda s:any(x in s['name'] for x in ('Hedgehog','Porcupine')))),
('trunk_balance','Trunk Balance','Rüsselbalance',[st('guarded',2,1),st('focused',2,1)],'buff','self',subs(lambda s:'Elephant' in s['name'])),
('horned_presence','Horned Presence','Hornpräsenz',[hit('impact',.68),st('disoriented',1,.60)],'control','enemy',subs(lambda s:'horns'in s['natural_slots'])),
('antlered_guard','Antlered Guard','Geweihschutz',[eff('shield',.11),st('guarded',2,1)],'buff','self',subs(lambda s:'antlers'in s['natural_slots'])),
('natural_beak','Natural Beak','Natürlicher Schnabel',[hit('piercing',.86),st('marked',1,.52)],'direct','enemy',subs(lambda s:'beak'in s['natural_slots'])),
('alert_whiskers','Alert Whiskers','Wachsame Tasthaare',[pmod('accuracy',.034),pmod('evasion',.022)],'passive','self',subs(lambda s:s['id'].startswith(('felids_','mustelids_')))),
('aquatic_grace','Aquatic Grace','Wassergrazie',[st('water_ready',2,1),eff('cleanse',1)],'buff','self',subs(lambda s:'swim'in s['movement_ids'])),
('dense_fur','Dense Fur','Dichtes Fell',[pmod('status_resistance',.038),pmod('defense',.022)],'passive','self',subs(lambda s:'fur'in s['natural_slots'] and 'tundra'in s['habitat_ids'])),
('forest_climber','Forest Climber','Waldkletterer',[st('camouflaged',2,1),st('haste',2,1)],'buff','self',subs(lambda s:'climb'in s['movement_ids'])),
('shell_stance','Carapace Stance','Panzerhaltung',[st('fortified',2,1),eff('shield',.07)],'buff','self',subs(lambda s:'carapace'in s['natural_slots'])),
('scent_trail','Scent Trail','Duftspur',[st('hunt_mark',2,.82),st('marked',1,.55)],'debuff','enemy',subs(lambda s:s['id'].startswith(('canids_','mustelids_','suids_')))),
('coil_rest','Coiled Rest','Eingerollte Ruhe',[eff('heal',.14),st('guarded',2,1)],'support','self',subs(lambda s:s['anatomy_id']=='serpentine')),
('wing_ready','Wing Ready','Flügelbereit',[st('air_ready',2,1),st('alert',2,1)],'buff','self',subs(lambda s:'fly'in s['movement_ids'])),
('natural_toxin','Natural Toxin','Natürliche Giftwirkung',[st('poisoned',2,.66),st('venomous',1,.54)],'dot','enemy',subs(lambda s:'venom'in s['natural_slots'])),
('burrow_sense','Burrow Sense','Bausinn',[st('burrowed',2,1),eff('cleanse',1)],'buff','self',subs(lambda s:'burrow'in s['movement_ids'])),
('marsupial_balance','Marsupial Balance','Beuteltierbalance',[st('haste',2,1),st('guarded',2,1)],'buff','self',subs(lambda s:s['id'].startswith('marsupials_') and s['anatomy_id']=='bipedal_animal')),
('primate_attention','Primate Attention','Primatenaufmerksamkeit',[st('alert',2,1),st('inspired',2,1)],'buff','all_allies',subs(lambda s:s['id'].startswith('primates_'))),
('armadillo_curl','Armadillo Curl','Gürteltier-Rollschutz',[eff('shield',.14),st('shielded',2,1)],'buff','self',subs(lambda s:'Armadillo'in s['name']))]
# Restriction list size can exceed a single explicit list cap; use movement
# fields whenever the condition is directly anatomical rather than enumerating.
for id,n,g,e,cat,target,ids in specific:
 req={'subtypes':ids}
 if id=='aquatic_grace':req={'movements':['swim']}
 if id=='forest_climber':req={'movements':['climb']}
 if id=='wing_ready':req={'movements':['fly']}
 if id=='burrow_sense':req={'movements':['burrow']}
 assert ids
 ability_defs.append(ab('wd_taxon_'+id,n,g,e,cat,target,**req))
for id,n,g,e,cat,target in [
 ('rest','Rest','Ruhe',[eff('heal',.10),st('regenerating',2,1)],'support','self'),
 ('lookout','Lookout','Ausblick',[st('alert',2,1),st('focused',1,1)],'buff','self'),
 ('retreat','Retreat','Rückzug',[st('cloaked',1,1),eff('cleanse',1)],'buff','self'),
 ('natural_reflex','Natural Reflex','Natürlicher Reflex',[pmod('initiative',.026),pmod('evasion',.021)],'passive','self'),
 ('restorative_moment','Restorative Moment','Erholungsmoment',[eff('heal',.075),eff('cleanse',1)],'support','ally'),
 ('common_warning','Common Warning','Gemeinsame Warnung',[st('rallying_cry',2,1),eff('ap',1)],'buff','all_allies')]:
 ability_defs.append(ab('wd_common_'+id,n,g,e,cat,target))
# Eliminate exact duplicate effect signatures and mechanically identical
# profiles by adding theme-fitting secondary effects rather than only changing
# numerical damage. Count qualitative diversity independently of numeric tuning.
sig_buffs=['focused','camouflaged','pack_morale','fortified','warded','guarded','air_ready','adrenaline_surge','shielded','lucky_momentum','regenerating','counterattack','feign_death','thermal_adapted','haste','alert','rallying_cry','last_stand','inspired','blessed']
def sig(a):return json.dumps([a['target'],a['effects']],sort_keys=True)
def shape(a):
 def norm(e):
  return {k:v for k,v in e.items() if not isinstance(v,(int,float)) and k not in ('status_bonus',) } | ({'status_bonus':e['status_bonus']['status']} if 'status_bonus' in e else {})
 return json.dumps([a['target'],[norm(e) for e in a['effects']]],sort_keys=True)
seen=set();qual=set()
for a in ability_defs:
 s=sig(a);q=shape(a)
 if s in seen or q in qual:
  cl=(a.get('classes') or [None])[0];ci=CIDS.index(cl) if cl else 0
  typ,typ2,res=CLASS[ci][6:9]
  typ,typ2=general_types.get(cl,(typ,typ2))
  if a['category']=='passive':
   choices=[eff('passive_type',.025,type=d) for d in [typ2,typ,'physical','impact','sonic','abrasion','piercing']]+[pmod(stat,.019) for stat in ['evasion','accuracy','status_accuracy','status_resistance','resistance','initiative','defense','attack','crit']]+[eff('opening_shield',.026)]
  elif a['target'] in ['self','ally','all_allies','random_allies']:
   choices=[st(sig_buffs[(ci+j)%20],2,1) for j in range(20) if sig_buffs[(ci+j)%20] not in ('air_ready',) or cl=='aerial_hunter']+[eff('resource',1,resource=res.split()[0]),eff('shield',.035),eff('cleanse',1)]
  else:
   choices=[st(k,1,.48) for k in [STATUS_BY_TYPE[typ2],'exposed','off_balance','marked','disoriented','slowed','exhausted','hunt_mark','feared','rooted']]+[eff('resource',1,resource=res.split()[0],to='self')]
  for ch in choices:
   if any(x.get('op')==ch.get('op') and x.get('status')==ch.get('status') and x.get('stat')==ch.get('stat') and x.get('type')==ch.get('type') for x in a['effects']):continue
   p={**a,'effects':a['effects']+[ch]}
   if sig(p) not in seen and shape(p) not in qual:a['effects']=p['effects'];break
  if not all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in a['effects']):a.pop('copyable',None)
  pairs=[effect_descriptions(e) for e in a['effects']];en=a['name'];ger=de[en]
  a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
 assert sig(a) not in seen,a['id']
 seen.add(sig(a));qual.add(shape(a))
assert len(ability_defs)>=400 and len(qual)>=400,(len(ability_defs),len(qual))
out('content/abilities.json',ability_defs)
print('Unique ability signatures',len(seen),'qualitative structures',len(qual))
# Short, symmetrical partner-triggered combination reactions with finite caps.
combos=[]
for i,(name,ger,status,typ,bonus,extra) in enumerate([
('Silent Hunters','Stille Jäger','hunt_mark','physical',.13,'exposed'),
('Pack Rhythm','Rudelrhythmus','marked','sonic',.12,'disoriented'),
('Unsteady Ground','Unsicherer Boden','off_balance','impact',.13,'slowed'),
('Venomous Coalition','Giftkoalition','poisoned','venom',.11,'exhausted'),
('Coordinated Pursuit','Koordinierte Verfolgung','exhausted','physical',.12,'marked'),
('Coiling Response','Schlangenreaktion','restrained','constriction',.10,'slowed'),
('Marked Opportunity','Markierte Gelegenheit','exposed','piercing',.12,'hunt_mark')]):
 combos.append(dict(id='wd_combo_'+str(i),name=tr(name,ger),required_statuses=[status],damage_types=[typ],require_partner=True,bonus_damage=bonus,effects=[{'op':'status','status':extra,'duration':1,'chance':.65}],consume_statuses=[status],cooldown=2,max_per_turn=1))
out('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Natural Action','Natürliche Aktion'),'disarm_types':[],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2})
# Trait identity is independent of breed; no breed-level personality stereotypes.
TRAITS=[
('curious','Curious','Neugierig','positive',{'attribute:perception':.025,'expedition_reward':.03}),
('cautious','Cautious','Vorsichtig','mixed',{'evasion':.025,'initiative':-.015}),
('territorial','Territorial','Territorial','mixed',{'defense':.038,'team_support':-.012}),
('playful','Playful','Verspielt','positive',{'initiative':.025,'team_support':.015}),
('fearless','Fearless','Furchtlos','positive',{'status_resistance':.035}),
('watchful','Watchful','Wachsam','positive',{'accuracy':.02,'status_accuracy':.025}),
('loyal','Loyal','Loyal','positive',{'team_support':.03,'defense':.02}),
('social','Social','Gesellig','positive',{'team_support':.032,'xp':.025}),
('solitary','Solitary','Einzelgängerisch','mixed',{'attack':.03,'team_support':-.02}),
('persistent','Persistent','Hartnäckig','positive',{'hp':.03,'status_resistance':.018}),
('impatient','Impatient','Ungeduldig','mixed',{'initiative':.04,'accuracy':-.02}),
('adaptable','Adaptable','Anpassungsfähig','positive',{'status_resistance':.026,'resistance:impact':.035}),
('energetic','Energetic','Energetisch','mixed',{'initiative':.04,'resource_regen':-.03}),
('calm','Calm','Gelassen','positive',{'status_resistance':.03,'resource_regen':.025}),
('wary','Wary','Misstrauisch','mixed',{'evasion':.02,'team_support':-.016}),
('dominant','Assertive','Dominant','mixed',{'attack':.035,'status_resistance':-.015}),
('opportunistic','Opportunistic','Opportunistisch','positive',{'crit':.027,'expedition_reward':.02}),
('distractible','Distractible','Leicht ablenkbar','negative',{'accuracy':-.025,'status_accuracy':-.02}),
('restless','Restless','Ruhelos','negative',{'resource_regen':-.045,'defense':-.018}),
('reserved','Reserved','Zurückhaltend','mixed',{'status_resistance':.02,'initiative':-.018})]
traits=[]
for id,n,g,kind,e in TRAITS:
 ds=tr(n+' individual behavioral tendency, assigned independently of species, breed and rarity.','Individuelle Verhaltenstendenz '+g+' – unabhängig von Art, Rasse und Seltenheit.')
 traits.append(dict(id='wd_'+id,name=tr(n,g),name_de=g,description=ds,description_de=de[ds],kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=e))
# Exclude an existing generic Fearless ID only if registry includes the same
# label; our explicitly named trait retains opt-in generic per-module mechanics.
out('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
def talent_effect(stat,amount,mode=None,label=None):
 if mode is None:mode='relative' if stat in ['hp','attack','defense','initiative','healing_power','shield_power'] else 'add'
 if label is None:label=tr(translabel(stat),stats_de.get(stat,translabel(stat)))
 return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[]
PATHS=[
('Predatory Focus','Räuberfokus','attack'),('Silent Movement','Stille Bewegung','evasion'),('Pack Instinct','Rudelinstinkt','initiative'),('Natural Defense','Natürliche Abwehr','defense'),('Venom Adaptation','Giftanpassung','status_accuracy'),('Coiled Resolve','Schlingenwille','defense'),('Aerial Awareness','Luftwahrnehmung','initiative'),('Adrenaline Instinct','Adrenalininstinkt','attack'),('Protective Instinct','Schutzinstinkt','shield_power'),('Opportunistic Focus','Gelegenheitsfokus','crit'),('Endurance Instinct','Ausdauerinstinkt','hp'),('Territorial Instinct','Revierinstinkt','defense'),('Adaptive Evasion','Adaptives Ausweichen','evasion'),('Foraging Instinct','Nahrungssuchinstinkt','healing_power'),('Swarm Instinct','Schwarminstinkt','initiative'),('Disruptive Awareness','Störwahrnehmung','status_accuracy'),('Environmental Awareness','Umweltwahrnehmung','accuracy'),('Burrowing Instinct','Grabinstinkt','defense'),('Leadership Instinct','Führungsinstinkt','initiative'),('Survival Instinct','Überlebensinstinkt','hp')]
for ci,c in enumerate(CLASS):
 id,n,g,role,other,attrs,typ,typ2,res,*_=c
 typ,typ2=general_types.get(id,(typ,typ2));tid='wd_tree_'+id;title=tr(n+' Instincts',g+'-Instinkte')
 root=dict(id=tid+'_basis',name=tr(n+' Foundation',g+'-Grundlage'),description=tr('Natural foundation for four independent instinct choices.','Natürliche Grundlage für vier unabhängige Instinktentscheidungen.'),position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt='Centered leaf and stone nature symbol, gray')
 nodes=[root]
 for j,(label,ger,stat) in enumerate([PATHS[ci],('Natural Defense','Natürliche Abwehr','defense'),('Environmental Adaptation','Umweltanpassung','status_resistance'),('Adaptive Evolution','Adaptive Entwicklung','initiative')]):
  x=110+j*245;pid=tid+'_p'+str(j);nm=tr(n+' '+label,g+' '+ger)
  nodes.append(dict(id=pid,name=nm,description=tr('Develop '+label.lower()+' through bounded natural bonuses.','Entwickle '+ger+' durch begrenzte natürliche Boni.'),position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root['id'],'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=nm+', one centered abstract nature glyph on gray'))
  extras=([talent_effect('damage_bonus:'+typ,.055)] if j==0 else [talent_effect('opening_shield',.045)] if j==1 else [talent_effect('damage_resistance:'+typ2,.04)] if j==2 else [talent_effect('resource_regen:'+res.split()[0],1),talent_effect('resource_max:'+res.split()[1],1)])
  nodes.append(dict(id=pid+'_mastery',name=tr(nm+' Mastery',g+' '+ger+'-Meisterschaft'),description=tr('An exclusive instinct specialization.','Eine exklusive Instinktspezialisierung.'),position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),*extras],exclusive_group=tid+'_exclusive',icon_prompt='Centered original leaf-and-stone nature glyph'))
 TREES.append(dict(id=tid,name=title,description=tr(title+': choose one of four masteries.',g+'-Instinkte: wähle eine von vier Meisterschaften.'),classes=[id],groups=[],cap=14,nodes=nodes,icon_prompt=title+', centered natural woodland crest',background_prompt='Dark mottled forest floor, faint abstract leaf tracery and soft mossy green, no animals or text'))
for i,(id,n,g,co,icon,stat,strong,weak) in enumerate(GROUPS):
 tid='wd_heritage_'+id;title=tr(n+' Natural Adaptation',g+'-Naturentwicklung')
 root=dict(id=tid+'_origin',name=tr(n+' Natural Instinct',g+'-Naturinstinkt'),description=tr('Bounded group-appropriate natural development.','Begrenzte gruppengerechte natürliche Entwicklung.'),position={'x':320,'y':45},cap=2,cost=1,rank=1,level=1,requires=[],effects=[talent_effect('damage_resistance:'+strong,.028)],icon_prompt=icon)
 nodes=[root]
 for j,(label,ger,effs) in enumerate([('Resilience','Widerstand',[talent_effect('status_resistance',.017)]),('Focus','Fokus',[talent_effect('accuracy',.014)])]):
  nodes.append(dict(id=tid+'_'+slug(label),name=tr(n+' '+label,g+' '+ger),description=tr('A bounded natural improvement.','Eine begrenzte natürliche Verbesserung.'),position={'x':200+j*240,'y':230},cap=3,cost=1,rank=1,level=8,requires=[{'id':root['id'],'ranks':1}],effects=effs))
 TREES.append(dict(id=tid,name=title,description=tr(title+' conveys natural group development.',g+' beschreibt natürliche Gruppenentwicklung.'),classes=[],groups=[id],cap=7,nodes=nodes,icon_prompt=icon,background_prompt='Faint natural habitat ground texture, dark forest green, no text'))
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES})
# Distinct synergies across complementary specialization, habitat, movement,
# size, behavior and diverse group configurations. Bounded bonuses.
def synergy(id,n,g,desc,dg,stat,power,groups=None,**kw):
 return dict(id=id,name=tr(n,g),description=tr(desc,dg),groups=groups or [],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[{'type':'stat','stat':stat,'power':power}],**kw)
pair_data=[('pack_hunter','alpha','Pack Instinct','Rudelinstinkt','attack'),('ambusher','scout','Silent Hunters','Stille Jäger','accuracy'),('guardian','juggernaut','Living Fortress','Lebende Festung','defense'),('venomous','disruptor','Venomous Coalition','Giftkoalition','status_accuracy'),('scavenger','survivor','Recovery Circle','Erholungskreis','healing'),('endurance_hunter','opportunist','Relentless Watch','Unerbittliche Wacht','initiative'),('territorial_defender','burrower','Shared Shelter','Gemeinsamer Schutz','status_resistance'),('trickster','swarm_fighter','Flexible Rhythm','Flexibler Rhythmus','evasion'),('aerial_hunter','scout','Sky Survey','Himmelsschau','accuracy'),('apex_predator','berserker','Wild Momentum','Wilder Schwung','crit')]
for i,(x,y,n,g,stat) in enumerate(pair_data):synergies.append(synergy('wd_pair_'+str(i),n,g,'Two complementary specializations share a bounded advantage.','Zwei ergänzende Spezialisierungen teilen einen begrenzten Vorteil.',stat,.023,[[x],[y]]))
for id,n,g,cond,stat in [
 ('aerial','Aerial Superiority','Luftherrschaft',{'movement':{'members':{'fly':2}}},'initiative'),
 ('habitat','Shared Habitat','Gemeinsamer Lebensraum',{'habitat':{'same':2}},'status_resistance'),
 ('size','Unexpected Scale','Unerwartete Größe',{'size':{'distinct':3}},'defense'),
 ('swim','River Allies','Flussgefährten',{'movement':{'members':{'swim':2}}},'evasion'),
 ('burrow','Burrow Watch','Bauwache',{'movement':{'members':{'burrow':2}}},'resistance'),
 ('mixed_move','Many Paths','Viele Pfade',{'movement':{'distinct':3}},'initiative'),
 ('curious','Curious Companions','Neugierige Gefährten',{'trait':{'members':{'wd_curious':2}}},'accuracy'),
 ('social','Social Companions','Gesellige Gefährten',{'trait':{'members':{'wd_social':2}}},'healing')]:
 synergies.append(synergy('wd_'+id,n,g,'Animals with complementary natural features coordinate.','Tiere mit passenden natürlichen Merkmalen koordinieren sich.',stat,.018,anatomy_conditions=cond))
s=synergy('wd_diverse','Unexpected Alliance','Unerwartetes Bündnis','Three animal groups cooperate.','Drei Tiergruppen kooperieren.','initiative',.018);s['distinct_factions']=3;synergies.append(s)
out('content/synergies.json',synergies)
# Existing visual author's authoritative appearance/prompts/generation are
# preserved. World metadata supplies scene artwork and shared assets.
wm=ROOT/'scripts/wild_world_data'
def maybe(f):return json.loads((wm/f).read_text()) if (wm/f).is_file() else {}
worldtheme=maybe('theme.json');theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#111c15',text='#eae7d8',accent='#bcaf70',secondary='#8eae76',panel='#24382a',border='#536a4c',sidebar='#14251a',header='#213425',buttonStart='#c8b87a',buttonEnd='#82966e',buttonText='#17241a',muted='#c1cbb1',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',rarityColors=['#bac3b6','#8cc58e','#73b6ce','#bb8dcc','#e8bf72','#e69583'],vfxPalette={k:[motion,color] for k,motion,color in [('physical','sparks','#d9d4b7'),('bite','slash','#ddb889'),('claw','slash','#cfcab2'),('impact','wave','#cabb89'),('piercing','arrow','#d9be85'),('venom','toxin','#9aac72'),('constriction','vortex','#92a97e'),('abrasion','sparks','#acac8c'),('sonic','wave','#c4cba3'),('healing','heal','#91c785'),('barrier','guard','#9db69a')]})
theme.update(worldtheme)
terms=[('WORLD','WILD DOMINION','WILD DOMINION'),('PERSONAL NETWORK // OFFLINE','WILDLIFE NETWORK // OFFLINE','WILDTIERNETZ // OFFLINE'),('Headquarters','Sanctuary','Schutzgebiet'),('YOUR HEADQUARTERS /','YOUR SANCTUARY /','DEIN SCHUTZGEBIET /'),('Your city. Your people. Your destiny.','A world of wild diversity.','Eine Welt wilder Vielfalt.'),('Recruit','Discover','Entdecken'),('Recruitment','Discovery','Entdeckung'),('Recruits','Animals','Tiere'),('Roster','Wildlife Collection','Wildtiersammlung'),('Your recruits','Your animals','Deine Tiere'),('Select recruits','Select animals','Tiere wählen'),('Campaign','Wilderness Campaign','Wildnis-Kampagne'),('Factions','Animal Groups','Tiergruppen'),('Faction','Animal Group','Tiergruppe'),('Faction reputation','Group Familiarity','Gruppenvertrautheit'),('Faction bonus','Group Cohesion','Gruppenzusammenhalt'),('Faction shop','Group Rewards','Gruppenbelohnungen'),('Faction credits','Group Marks','Gruppenmarken'),('Faction contracts','Group Challenges','Gruppenherausforderungen'),('Faction emblems','Animal Group Emblems','Tiergruppensymbole'),('All factions','All animal groups','Alle Tiergruppen'),('Compatible factions','Compatible animal groups','Kompatible Tiergruppen'),('Inventory','Natural Adaptations','Natürliche Anpassungen'),('Equipment','Natural Adaptations','Natürliche Anpassungen'),('Training','Instinct Training','Instinkttraining'),('Training arena','Instinct Practice','Instinktübung'),('Expeditions','Exploration','Erkundung'),('Tower','Apex Trials','Spitzenprüfungen'),('Endgame Tower','Apex Trials','Spitzenprüfungen'),('Workshop','Adaptation Center','Anpassungszentrum'),('Crafting','Natural Conditioning','Natürliche Konditionierung'),('Mastery','Primal Mastery','Urinstinktmeisterschaft'),('Talent trees','Instinct Trees','Instinktbäume'),('Talents','Instincts','Instinkte'),('PERSONNEL DOSSIER','ANIMAL PROFILE','TIERPROFIL'),('Collection','Collection Gallery','Sammlungsgalerie'),('Supernatural traits','Natural Morphology','Natürliche Morphologie'),('Manifestation','Natural Pose','Natürliche Haltung'),('Black Market','Natural Reserves','Natürliche Reserven'),('Quartermaster','Reserve Cache','Reservelager'),('Dungeons','Wild Retreats','Wildnisrückzugsorte'),('Raids','Apex Encounters','Spitzenbegegnungen'),('Contracts','Wildlife Challenges','Wildtierherausforderungen'),('Achievements','Discoveries','Entdeckungen'),('Tokens','Discovery Marks','Entdeckungsmarken'),('Species','Animal Group','Tiergruppe'),('Subspecies','Species / Variant','Art / Variante'),('Defeated','Incapacitated','Kampfunfähig')]
terminology={'en':{k:v for k,v,_ in terms},'de':{k:g for k,_,g in terms}}
for _,en,g in terms:tr(en,g)
out('config/theme.json',{'theme':theme,'terminology':terminology})
generation=OUT/'content/generation.json'
if generation.exists():
 gen=json.loads(generation.read_text());shared=gen.setdefault('shared_assets',{})
 for sc in worldtheme.get('scenes',{}):
  if (OUT/'assets'/f'{sc}.svg').exists():shared['generic:'+sc]=f'{sc}.svg'
 for gid,*_ in GROUPS:
  for fn in (f'faction_{gid}.svg',f'group_{gid}.svg',f'animal_{gid}.svg'):
   if (OUT/'assets'/fn).exists():shared['faction:'+gid]=fn;break
 out('content/generation.json',gen)
de.update(maybe('de.json'))
for en,g in [('Bestiary','Bestiarium'),('First Tracks','Erste Spuren'),('Field Naturalist','Feldnaturforscher'),('Wildlife Expert','Wildtierexperte'),('Living Compendium','Lebendiges Kompendium'),('Variation Observer','Variantenbeobachter'),('Variant Archivist','Variantenarchivar'),('Wild Collector','Wildtiersammler'),('Many Paths','Viele Pfade'),('Across the Wild','Quer durch die Wildnis'),('Every Animal Group','Alle Tiergruppen'),('Natural Reserve','Natürliche Reserve'),('Visitor','Besucher'),('Familiar','Vertraut'),('Companion','Gefährte'),('Trusted','Vertraut'),('Recognized','Anerkannt'),('Veteran','Veteran')]:tr(en,g)
out('locales/de.json',de);out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json');manifest.update(id='wild-dominion',name='Wild Dominion',version='1.0.0',engine_versions=['1.8.x'],description='Discover diverse real-world wildlife, develop natural instincts, and explore abstract turn-based RPG encounters.',long_description='311 real species, subspecies and breeds across 16 gameplay animal groups; anatomically compatible natural adaptations, independent rarity and 442 abstract skills.',genre='Nature / Animal RPG')
for k in ('awakening','chronicle','hazards','settlement','groupings','identity_rules','summons'):manifest['content'].pop(k,None)
manifest['content'].update(anatomy='content/anatomy.json',compendium='content/compendium.json')
manifest['mechanics']=[x for x in manifest['mechanics'] if x not in ('identity','settlement','hazards','groupings','awakening','chronicle','nemesis','crises','expedition_vehicles','summoning')]+['anatomy','compendium']
out('manifest.json',manifest)
print(f'Wild Dominion: {len(profiles)} groups, {sum(len(p["subtypes"]) for p in profiles.values())} variants, {len(classes)} classes, {len(ability_defs)} skills, {len(status_defs)} statuses, {len(TREES)} instinct trees, {len(de)} German entries')
