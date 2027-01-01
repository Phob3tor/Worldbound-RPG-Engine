#!/usr/bin/env python3
"""Original post-collapse setting; every combat technique is an abstract game effect."""
import copy,json,re,colorsys
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/ashes-of-humanity'
OLD=ROOT/'modules/ascendant'
def orig(k):return json.loads((OLD/k).read_text())
def out(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(*v):return [{'value':x,'weight':1} for x in v]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={};def_en={}
def tr(e,g):de[e]=g;return e
def translabel(id):return id.replace('_',' ').title()
# ID, name, German, role, secondary role, attributes, types, resources, appearance.
RAW=[
('survivor','Survivor','Überlebender','damage','tank','endurance strength willpower','physical blunt','stamina resolve','layered patched expedition coat, weathered protective vest, practical pack'),
('scavenger','Scavenger','Sammler','support','damage','perception dexterity intelligence','piercing corrosive','supplies focus','salvage satchel, patched goggles and assorted recovered trinkets'),
('marauder','Marauder','Marodeur','damage','tank','strength vitality agility','slashing blunt','adrenaline stamina','rugged scrap armor over stained cloth, imposing uncompromising stance'),
('wasteland_ranger','Wasteland Ranger','Ödlandranger','damage','controller','perception dexterity discipline','ballistic piercing','focus resolve','dust-streaked trail coat, visor and well-worn wilderness pack'),
('scout','Scout','Kundschafter','controller','support','agility perception dexterity','piercing physical','focus stamina','light trail clothing, map case and compact optical aid'),
('gunslinger','Gunslinger','Revolverheld','damage','controller','dexterity agility perception','ballistic physical','focus adrenaline','worn long coat with leather arm guards and confident posture, abstract fictional sidearm silhouette'),
('heavy_gunner','Heavy Gunner','Schwerer Kämpfer','damage','tank','strength endurance discipline','explosive ballistic','charge resolve','reinforced padded coat and broad shoulder plates, stylized bulky fictional ranged equipment'),
('sentinel','Sentinel','Wächter','tank','support','vitality endurance strength','blunt physical','resolve stamina','heavy improvised barrier armor with broad reinforced silhouette'),
('mechanic','Mechanic','Mechaniker','healer','support','intelligence dexterity discipline','electrical blunt','supplies charge','oil-stained utility vest, repaired goggles and tool satchel'),
('engineer','Engineer','Ingenieur','summoner','support','intelligence perception discipline','electrical explosive','charge supplies','workshop apron, patchwork utility harness and compact abstract companion drone'),
('combat_medic','Combat Medic','Feldsanitäter','healer','support','intelligence willpower dexterity','chemical biological','supplies resolve','weathered medical coat with original humanitarian badge, closed medical satchel'),
('chemist','Chemist','Chemiker','controller','healer','intelligence dexterity perception','chemical toxic','supplies focus','patched sealed lab apron and stylized protective goggles, closed fictional sample carrier'),
('mutant_brawler','Mutant Brawler','Mutantenkämpfer','tank','damage','strength vitality endurance','blunt biological','adrenaline adaptation','visibly altered musculature, layered cloth wraps leaving distinctive morphology exposed'),
('biohazard_specialist','Biohazard Specialist','Biogefahrenexperte','controller','support','intelligence endurance willpower','radiation biological','adaptation supplies','worn protective clothing adapted to exact anatomy, conspicuous nonmedical abstract sensor badges'),
('saboteur','Saboteur','Saboteur','controller','damage','dexterity intelligence agility','corrosive electrical','focus charge','discreet dusty urban clothing, compact abstract electronic utility accessories'),
('tech_hunter','Tech Hunter','Technikjäger','damage','controller','perception intelligence discipline','electrical ballistic','charge focus','salvaged technical armor, luminous diagnostic badge and weathered explorer hood'),
('outrider','Outrider','Vorhutreiter','support','damage','agility endurance perception','physical ballistic','stamina command','dusty riding jacket and layered road-weather protection'),
('beast_handler','Beast Handler','Tierführer','summoner','damage','charisma endurance willpower','biological piercing','adaptation command','outdoor survival wraps, original companion-handler badge and weathered pack'),
('survivalist','Survivalist','Überlebenskünstler','tank','healer','endurance willpower vitality','physical toxic','stamina adaptation','layered weatherproof patched clothing, recovered blanket rolls and practical gloves'),
('field_commander','Field Commander','Feldkommandant','support','controller','charisma discipline perception','physical ballistic','command resolve','distinctive reclaimed officer coat, original settlement insignia and composed expression')]
CLASS=[(i,n,g,r,r2,a,*t.split(),z,v,v) for i,n,g,r,r2,a,t,z,v in RAW]
CIDS=[r[0] for r in CLASS]
DAMAGE=[('physical','Physisch','impact burst'),('slashing','Schnitt','curved slash'),('piercing','Stich','pointed impact'),('ballistic','Ballistisch','abstract projectile impact'),('blunt','Stumpf','hammer-shaped impact'),('explosive','Explosion','abstract blast symbol'),('fire','Feuer','flame'),('electrical','Elektrisch','electric arc'),('radiation','Strahlung','radiation pulse'),('chemical','Chemisch','closed flask emblem'),('biological','Biologisch','cellular cluster'),('toxic','Gift','colored droplet'),('corrosive','Korrosiv','weathered metal drop')]
dmg=[r[0] for r in DAMAGE]
for i,g,_ in DAMAGE:tr(i,g);tr(i.title(),g)
# Actual biology is separate from the places and political groups in which people live.
# name, localized name, population weight, concrete body, strength/weakness, attribute, class exclusions, variants.
SPEC=[
('humans','Humans','Menschen',.39,'Natural adult human anatomy and diverse realistic facial structures.',('physical',.03,'radiation',-.10),'discipline',[12],[
('Baseline Survivor','Grundform','ordinary distinct human face and body with natural skin'),('Weathered Wanderer','Verwitterter Wanderer','sun-weathered natural skin and ordinary human facial anatomy'),('Bunker Descendant','Bunkernachkomme','human anatomy, pale or deeply pigmented natural skin, individual features')]),
('radborn','Radborn','Strahlengeborene',.13,'Human-derived radiation-adapted biology with clearly visible freckled mineral-like skin patterns and unusual iris pigmentation.',('radiation',.24,'chemical',-.09),'endurance',[],[
('Ashskin','Aschehaut','distinct gray-ochre mottled skin, finely textured mineral-like patches and copper irises'),('Glowvein','Leuchtader','subtle visible pale green bioluminescent vein patterns beneath mottled human-derived skin'),('Dunescar','Dünennarbe','dry darkened ochre ridge-like skin patches and distinctive reflective amber iris')]),
('mutants','Mutants','Mutanten',.13,'Visibly transformed human-derived intelligent anatomy, preserve specific altered body shape and nonstandard facial structure.',('blunt',.16,'chemical',-.12),'strength',[],[
('Brute Frame','Massiger Körper','large massive altered torso and elongated thick arms, broad nonstandard jaw and heavy bony brow'),('Dermal Strain','Hautmutation','rough leathery granular body skin with raised asymmetric nodules and altered facial ridges'),('Ossified Frame','Knochenpanzer','visible layered bone-like organic armor growing across shoulders and upper face'),('Longlimb','Langglied','visibly elongated thin arms and neck, unusual angular facial proportions'),('Cranial Variant','Schädelvariante','pronounced asymmetric altered cranium and nonstandard jaw and cheek structures')]),
('feral_strains','Feral Strains','Wilde Stämme',.07,'Intelligent animal-like post-collapse biology with distinctly nonhuman muzzle or beak structures, not a human wearing a mask.',('physical',.14,'fire',-.12),'agility',[5,6,8,9,10,11,14,15,19],[
('Muzzle Strain','Schnauzenstamm','nonhuman long blunt animal-like muzzle with sparse coarse fur and broad ears, upright intelligent body'),('Scaled Strain','Schuppenstamm','reptilian face with visible scale plates and pronounced wedge-shaped snout, slit-pupil eyes'),('Chitin Strain','Chitinstamm','visibly jointed organic chitin plates along upper body, angular mandible-like facial structure and black compound-like eyes')]),
('bioengineered','Bioengineered','Bioengineerte',.08,'Lab-derived biological life with visible engineered body patterns and distinctive organic morphology.',('biological',.18,'corrosive',-.10),'vitality',[],[
('Regrowth Line','Regenerationslinie','smooth patterned cellular regrowth patches and asymmetrical artificial-looking biological joints'),('Vatborn Line','Tankgeborene','unusual translucent pale skin, layered organic tissue bands and marked facial geometry'),('Reinforced Line','Verstärkte Linie','tough greenish or charcoal dermal armor plates and broad altered shoulder and facial profiles')]),
('augmented','Augmented','Augmentierte',.08,'Biological survivor with clearly visible installed nonhuman mechanical body parts, maintaining the specified original flesh anatomy around them.',('piercing',.13,'electrical',-.19),'intelligence',[],[
('Arm Assembly','Armmodul','one or two distinctly mechanical articulated arms with exposed plated joints, human-derived face'),('Locomotor Rig','Beinmodul','visible mechanical leg assemblies, reinforced hip joints and ordinary biological face'),('Optic Assembly','Optikmodul','clearly visible artificial optical sensor installed in one eye socket and small adjacent mechanical plates'),('Exposed Interface','Freiliegende Schnittstelle','visible implanted metal connectors, structural seams and artificial head or neck components'),('Salvage Hybrid','Schrotthybrid','asymmetric improvised visibly fabricated face or shoulder and arm components integrated into organic body')]),
('synthetics','Synthetics','Synthetische',.08,'Fully fabricated artificial mechanical humanoid with clearly visible mechanical skin and articulation, no ordinary human flesh.',('toxic',.24,'electrical',-.23),'intelligence',[12,17],[
('Domestic Android','Dienstandroid','fabricated humanoid with artificial face plates, synthetic optical sensors and articulated neck'),('Industrial Construct','Industriekonstrukt','bulky nonhuman industrial mechanical chassis made from welded plating and large joint housings'),('Recovered Automaton','Geborgener Automat','articulated mechanical torso with battered ceramic and metallic protective plates and optical visor'),('Damaged Chassis','Beschädigter Körper','visibly dented repaired metal segments, missing nonessential cosmetic plates exposing abstract internal mechanical structure'),('Composite Frame','Kompositkörper','asymmetric fully artificial humanoid made from clearly mismatched recovered mechanical components')]),
('sporebound','Sporebound','Sporengebundene',.04,'Intelligent biological symbiosis with clearly visible fungal structures forming part of the body itself; do not hide fungal morphology.',('biological',.21,'fire',-.16),'willpower',[],[
('Crest Colony','Kammkolonie','visible fan-shaped fungal growths emerging from skull and shoulders, distinctly altered facial structure'),('Mycelial Skin','Myzelhaut','clearly visible pale webbed mycelium patterns across gray and violet skin with altered facial ridges'),('Chromatic Symbiont','Farbsymbiont','unusual blue-green pigmented skin covered in bright organic fungal islands and fungal crest'),('Integrated Colony','Integrierte Kolonie','visible fungal fruiting body structures and organic mycelial plating across head, arms and torso')])]
SIDS=[r[0] for r in SPEC]
# Affiliation restricts some vocations, never dictates species or morality.
GOV=[
('remnants','The Remnants','Die Überreste','A federation of settlements founded around a shared charter, promising roads, records and accountable councils.','Siedlungsbund mit gemeinsamer Charta: Wege, Archive und rechenschaftspflichtige Räte.','#c5b88a','open book inside rebuilt arch','defense',[0,1,3,4,7,8,9,10,11,13,15,16,17,18,19], 'harvest','iron_bastion'),
('iron_bastion','Iron Bastion','Eisenbastion','Fortified enclaves grown from rescue brigades; order and collective preparedness compete with civil autonomy.','Befestigte Enklaven ehemaliger Rettungsbrigaden; Ordnung und zivile Autonomie stehen in Spannung.','#aab4bb','angular iron tower enclosed by square','defense',[0,2,3,5,6,7,8,9,10,12,13,15,16,18,19],'remnants','ash_raiders'),
('dustwalkers','Dustwalkers','Staubwanderer','Nomadic route guilds maintain maps, weather records and paths between remote enclaves.','Nomadische Weggilden pflegen Karten, Wetteraufzeichnungen und Pfade zwischen Enklaven.','#d6a168','wind spiral over three dunes','initiative',[0,1,2,3,4,5,7,8,10,12,13,14,15,16,17,18,19],'harvest','black_road_syndicate'),
('harvest','The Harvest','Die Ernte','A coalition of growers and traders cultivating reclaimed soils while debating fair allocation of scarce provisions.','Bund von Anbauern und Händlern; faire Verteilung knapper Vorräte bleibt umstritten.','#8cae65','green sprout within broken wheel','healing',[0,1,3,4,7,8,9,10,11,12,13,16,17,18,19],'white_lanterns','ash_raiders'),
('rustborn_collective','Rustborn Collective','Rostgeborenen-Kollektiv','A decentralized workshop cooperative restoring obsolete machinery and exchanging repair knowledge across lineages.','Dezentrale Werkstattkooperative restauriert Maschinen und teilt Reparaturwissen über Abstammungen hinweg.','#ba7957','copper gear enclosing rivet','accuracy',[0,1,3,5,6,7,8,9,10,11,13,14,15,16,18,19],'machine_continuum','vaultkeepers'),
('helix_division','Helix Division','Helix-Division','Surviving research communities seek explanations for altered life; reformers oppose remnants of old secrecy.','Überlebende Forschungsgemeinschaften erforschen verändertes Leben; Reformer bekämpfen alte Geheimhaltung.','#75b7aa','intertwined blue-green cell strands','status_accuracy',[0,1,4,7,8,9,10,11,12,13,14,15,17,18,19],'white_lanterns','forgotten'),
('ash_raiders','Ash Raiders','Ascheplünderer','Loose bands compete for salvage and autonomy, ranging from opportunists to communities refusing outside control.','Lose Banden konkurrieren um Bergungsgut und Autonomie; nicht alle verfolgen dieselben Ziele.','#bd6554','red triangular ash plume','attack',[0,1,2,3,4,5,6,7,8,12,13,14,15,16,17,18,19],'black_road_syndicate','iron_bastion'),
('forgotten','The Forgotten','Die Vergessenen','Mutants and other displaced survivors established an inclusive refuge; their internal policies range from isolation to diplomacy.','Mutanten und andere Vertriebene gründeten eine inklusive Zuflucht zwischen Isolation und Diplomatie.','#ba9e8d','broken circle with shelter arch','status_resistance',[0,1,2,3,4,7,8,10,11,12,13,14,16,17,18,19],'white_lanterns','helix_division'),
('white_lanterns','White Lanterns','Weiße Laternen','Neutral aid networks operate clinics and negotiated shelter routes across conflicting borders.','Neutrale Hilfsnetze betreiben Kliniken und ausgehandelte Zufluchtswege über Grenzen hinweg.','#e0ded1','white lamp in charcoal ring','healing',[0,1,3,4,7,8,9,10,11,12,13,15,16,17,18,19],'harvest','ash_raiders'),
('black_road_syndicate','Black Road Syndicate','Schwarzstraßen-Syndikat','Trade intermediaries traverse forbidden corridors and bargain with rival enclaves; obligations and ambition pull them apart.','Handelsmittler durchqueren gesperrte Korridore; Verpflichtungen und Ehrgeiz spalten sie.','#907e99','black winding road inside copper hexagon','evasion',[0,1,2,3,4,5,6,7,8,9,10,11,13,14,15,16,18,19],'dustwalkers','vaultkeepers'),
('vaultkeepers','Vaultkeepers','Tresorhüter','Archivists preserve old records and fictional devices while disagreeing over how freely knowledge should circulate.','Archivare bewahren alte Aufzeichnungen und fiktive Geräte; über Wissensfreiheit herrscht Streit.','#c6bd79','gold archive vault with open page','resistance',[0,1,3,4,7,8,9,10,11,13,14,15,16,18,19],'remnants','rustborn_collective'),
('machine_continuum','Machine Continuum','Maschinenkontinuum','Autonomous machines and allied organic communities negotiate personhood, shared infrastructure and independent choices.','Autonome Maschinen und organische Verbündete verhandeln Personhood, Infrastruktur und Selbstbestimmung.','#75a9c1','interlocking blue geometric circuit rings','status_resistance',[0,1,3,4,5,6,7,8,9,10,11,13,14,15,16,18,19],'rustborn_collective','helix_division')]
ORIG=[
('settlement','Settlement','Siedlung','Raised in a reclaimed neighborhood or protected settlement.','In einem wiederbelebten Viertel oder einer geschützten Siedlung aufgewachsen.'),
('caravan','Caravan','Karawane','Grew up among itinerant traders and route communities.','Unter wandernden Händlern und Weggemeinschaften aufgewachsen.'),
('ruins','Ruins','Ruinen','Found a home among abandoned city districts and reclaimed structures.','In verlassenen Stadtteilen und wiedergewonnenen Gebäuden beheimatet.'),
('vault','Vault','Bunker','Lived in an underground archive or shelter community.','In einem unterirdischen Archiv oder einer Schutzgemeinschaft gelebt.'),
('workshop','Workshop','Werkstatt','Learned in a restoration cooperative or mechanical enclave.','In einer Restaurierungskooperative oder mechanischen Enklave gelernt.'),
('laboratory','Laboratory','Labor','Came from a surviving or reclaimed research community.','Aus einer erhaltenen oder umgebauten Forschungsgemeinschaft.'),
('frontier','Frontier','Grenzland','Grew up among distant farms, forests and isolated frontier communities.','Unter abgelegenen Höfen, Wäldern und Grenzlandgemeinschaften aufgewachsen.'),
('refugee','Refugee','Flüchtlingsgemeinschaft','Joined displaced families recovering after recurring regional disasters.','Kam zu vertriebenen Familien bei der Erholung nach regionalen Katastrophen.')]
human=json.loads((ROOT/'modules/underworld-dynasty/names/names.json').read_text())
po={k:v for k,v in human.items() if isinstance(v,list)}
po['first_nonbinary']=po['first']
pools={}
for i,id in enumerate(SIDS):
 p=copy.deepcopy(po);p['naming_convention']='Local civil names from surviving human cultural traditions; biological divergence never determines politics.'
 if id=='synthetics':
  serial=[f'{a}-{b:03d}' for a in ('ARC','VEX','NOD','KAI','EKO','VIA','TAL','SEN','MOD','ORA','RIN','LUX') for b in range(7,208,9)]
  p.update(first=serial,first_female=serial,first_male=serial,first_nonbinary=serial,last=['Relay','Mender','Waypoint','Circuit','Archive','Signal','Bridge','Hearth','Ledger','Clearwater','Junction','Anchor','Patch','Harbor','Beacon','Cairn','Foundry','Meridian','Atlas','Weaver'],naming_convention='Locally generated machine serial and independent chosen civil designation.')
 elif id=='sporebound':
  first=['Mora','Luma','Sela','Iria','Sora','Nera','Pella','Tiva','Eira','Vela','Ari','Tarin','Nilo','Miro','Lio','Oren','Kero','Senn','Maren','Isen','Tess','Neri','Venn','Iri','Rho','Sile','Lio','Mire','Ember','Vale','Rowan','Reed','Sage','Moss']
  last=[a+b for a in ['Dew','Root','Bracken','Alder','Ash','Birch','Fern','Cedar','Moss','Pine','Thistle','Willow','Reed','Lichen','River','Loam','Flint','Haze'] for b in ['ward','grove','bank','field','fen','brook','shade','wood','ridge','hollow']]
  p.update(first=first,first_female=first[:10]+first[28:],first_male=first[10:20]+first[28:],first_nonbinary=first[20:],last=last,naming_convention='Community civil names and family or grove names; not automatically political.')
 p['alias']=['Roadwarden','Dustthread','Cinderwatch','Wreckmender','Stillwater','Ashveil','Ironpath','Dawnbridge','Lanternshade','Rustwill','Quiet Beacon','Hollowstep','Mosslight','Stoneweaver','Rooktrail','Cairnwatch','Last Horizon','Wind Ledger']
 pools[id]=p
out('names/names.json',{'pool_policy':'strict',**pools['humans'],'pools':pools,'alias_policy':'deterministic','alias_probability':.65})
appearance=orig('content/appearance.json')
appearance.pop('power_manifestation',None)
appearance.update(origin=rows('Bracken Junction','Cinder Quay','Redglass District','New Harbour','Hollow Metro','Pale Basin','South Foundry','Morrow Flats','Lantern Reach','North Archive'),
 body_build=rows('slender','athletic','broad shoulders','sturdy','stocky','lithe','tall','compact','powerfully built'),
 hair_color=rows('black','dark brown','auburn','blond','silver-gray','chestnut','light brown'),headwear=rows('bareheaded','worn cloth hood with unobstructed face','patched open protective helmet','weathered cap','scuffed goggles on forehead'),
 clothes=rows('layered patched survival coat','reclaimed utility jacket','weathered fabric wraps','repaired expedition clothing','worn workwear','salvaged protective vest','heavy canvas coat'),
 armor_style=rows('scuffed scrap plates','reclaimed woven protective textile','patched composite panels','none'),
 accessory=rows('small salvage pouch','worn personal badge','cloth shoulder bag','repair tags','weathered travel pack','none'),
 ornament=rows('old metal pendant','simple cloth wrist wrap','small reclaimed metal pin','none'),
 cultural_symbol=rows('unmarked personal crest','small improvised geometric emblem','unmarked patched fabric'),
 training_background=rows('settlement apprenticeship','frontier survival','local mechanics cooperative','community rescue team','archive study','traveling mentors'),
 motivation=rows('rebuild a lasting home','recover a lost family record','support displaced survivors','understand altered biology','preserve useful knowledge','maintain an independent refuge','restore a ruined place','repay an old debt'),
 faith=rows('secular outlook','family tradition','community values'),magic_affinity=rows('none'),elemental_aura=rows('none'),
 facial_expression=rows('quiet determination','watchful expression','tired smile','stern gaze','thoughtful expression','hopeful expression'))
profiles={};factions={};rules=[];synergies=[];sets={};rep={};members=[]
omit=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear']
colors=['#c1b29a','#96b77b','#ca8a66','#a9956d','#71b9af','#a6adb2','#859fb0','#a4ac70']
stats=['accuracy','resistance','attack','initiative','healing','defense','status_resistance','status_accuracy']
for idx,(id,n,g,w,anatomy,(strong,rv,weak,wv),attr,blocked,variants) in enumerate(SPEC):
 cs=[c for j,c in enumerate(CIDS) if j not in blocked]
 p=dict(name=tr(n,g),species=id,name_pool=id,description=anatomy,portrait_hint=anatomy,actual_age_max=180 if id=='synthetics' else 130,allowed_classes=cs,
 resistances={strong:rv,weak:wv},status_resistances={},appearance={},subtypes=[],attribute_bonus={} if id=='humans' else {attr:1},growth_bonus={} if id=='humans' else {attr:.02})
 nonhuman=id in ['feral_strains','synthetics','sporebound','mutants']
 if id!='humans':p.update(portrait_pool_subtypes=True,portrait_pool_legacy=False)
 if id=='synthetics':p.update(nonbiological=True,portrait_pool_genderless=True,status_resistances={'poisoned':.25,'bleeding':.20,'infected':.19,'overheated':-.15})
 if id=='radborn':p['status_resistances']={'irradiated':.16}
 if id=='sporebound':p['status_resistances']={'spore_infection':.21,'contaminated':.08}
 if id=='augmented':p['status_resistances']={'overheated':-.13}
 if nonhuman:p['appearance'].update({k:rows('none') for k in omit if k in appearance})
 p['visual']={'anatomy':anatomy,'composition':'centered pulled-back upper-body portrait with unmistakable head, shoulders and appendages fully visible' if id!='augmented' else 'pulled-back three-quarter body portrait showing actual chosen mechanical limbs and face',
 'nonhumanoid':nonhuman,'genderless':id=='synthetics','omit_traits':omit if nonhuman else [],
 'clothing':'individual practical reclaimed clothing adapted to body, do not conceal anatomical or mechanical alterations',
 'environment':'original ruined modern settlement, faded concrete and reclaimed utility structures','lighting':'readable diffused daylight or warm industrial light, rich material detail'}
 for j,(sn,sg,vis) in enumerate(variants):
  f1=vis;f2=vis+'; expedition clothing leaves characteristic morphology visible'
  p['subtypes'].append({'id':id+'_'+slug(sn),'name':tr(sn,sg),'weight':2,'forms':rows(f1,f2),'traits':tr(vis,sg+': charakteristische sichtbare Anatomie.'),'portrait_hint':vis,
  'visual':{'anatomy':vis},'form_visuals':{f1:{'anatomy':vis},f2:{'anatomy':vis,'clothing':'reclaimed expedition gear adapted to exact anatomy'}},'appearance':{},
  'resistances':{} if id=='humans' else {strong:[0,.015,-.015][j%3]},'attribute_bonus':{} if id=='humans' else {['perception','endurance','agility'][j%3]:1},'growth_bonus':{}})
  tr(f2,sg+': sichtbare Anatomie mit Expeditionskleidung')
 profiles[id]=p
 factions[id]=dict(id=id,name=n,description=anatomy,theme=n+' biological ancestry',color=colors[idx],bonus_stat=stats[idx],bonus_two=.02,bonus_three=.03,bonus_four=.04,bonus_five=.05,set_id='faction_'+id,set_name=tr(n+' Lineage',g+'-Abstammung'),name_pool=id,icon_prompt='Original centered biological ancestry emblem representing '+anatomy+' Neutral gray, no text.')
 sets['faction_'+id]=dict(name=factions[id]['set_name'],theme=n+' ancestry equipment',bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},boss_only=True,faction_only=True,faction_id=id)
 rules.append({'target':'class','when':{'faction':[id]},'allow':cs,'weights':{c:1 for c in cs}})
for k,(id,n,g,desc,descde,color,symbol,stat,cl,friendly,rival) in enumerate(GOV):
 # Training and infrastructure create small, paired resistance differences;
 # biological effects remain independent and far larger than political modifiers.
 strong,weak=[('physical','radiation'),('ballistic','corrosive'),('toxic','electrical'),('biological','fire'),('electrical','biological'),('chemical','blunt'),('slashing','chemical'),('radiation','fire'),('toxic','explosive'),('piercing','radiation'),('radiation','corrosive'),('biological','electrical')][k]
 desc+=' Training and communal resources: +4% '+strong+' resistance, -4% '+weak+' resistance.'
 descde+=' Ausbildung und Gemeinschaftsmittel: +4 % '+de[strong]+'-Resistenz, -4 % '+de[weak]+'-Resistenz.'
 tr(n,g);tr(desc,descde);cs=[CIDS[j] for j in cl]
 members.append(dict(id=id,name=n,description=desc,color=color,weight=1,classes=cs,resistances={strong:.04,weak:-.04},appearance={'cultural_symbol':rows(symbol,'small '+symbol,'individual original badge')},icon_prompt='One original centered rusted enamel faction emblem: '+symbol+', medium neutral gray, no lettering.'))
 rep[id]=dict(id=id,name=n,description=desc,theme=symbol,color=color,bonus_stat=stat,bonus_two=.022,bonus_three=.022,bonus_four=.022,bonus_five=.022,set_id='power_'+id,set_name=tr(n+' Equipment',g+'-Ausrüstung'),relations={friendly:tr('Maintains a negotiated cooperative relationship.','Pflegt eine ausgehandelte Kooperation.'),rival:tr('Contests access to regional resources and political influence.','Ringt um regionale Ressourcen und politischen Einfluss.')},icon_prompt='Original centered faction emblem: '+symbol+', medium gray')
 synergies.append(dict(id='ah_affiliation_'+id,name=tr(n+' Accord',g+'-Abkommen'),description=tr('Two matching members coordinate their complementary experience.','Zwei Mitglieder derselben Fraktion bündeln ihre Erfahrungen.'),groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'affiliation':{'members':{id:2}}},effects=[{'type':'stat','stat':stat,'power':.022}]))
origins=[dict(id=id,name=tr(n,g),description=tr(ds,dg),weight=1,color=colors[k],icon_prompt='One centered original worn cartographic mark for '+n+', medium gray') for k,(id,n,g,ds,dg) in enumerate(ORIG)]
grouping=[dict(id='origin',name=tr('Origin','Herkunft'),members=origins),dict(id='affiliation',name=tr('Affiliation','Fraktion'),members=members)]
for i,(a,b,stat) in enumerate([(0,18,'defense'),(1,8,'accuracy'),(2,12,'attack'),(3,4,'crit'),(5,16,'initiative'),(6,7,'defense'),(9,15,'status_accuracy'),(10,11,'healing'),(13,17,'status_resistance'),(14,19,'evasion')]):
 en=CLASS[a][1]+' / '+CLASS[b][1]+' Link';ger=CLASS[a][2]+' / '+CLASS[b][2]+'-Verbindung'
 synergies.append(dict(id=f'ah_pair_{i}',name=tr(en,ger),description=tr('Complementary specialists share a bounded combat bonus.','Ergänzende Spezialisten teilen sich einen begrenzten Kampfbonus.'),groups=[[CIDS[a]],[CIDS[b]]],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[{'type':'stat','stat':stat,'power':.027}]))
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s[0]:s[3]*100 for s in SPEC},label='Species',label_plural='Species',group_label='Species',reputation_dimension='affiliation',reputation_factions=rep,tiers=[[0,'Outsider'],[15,'Contact'],[50,'Affiliate'],[120,'Trusted'],[250,'Representative'],[450,'Pillar']],shop_supplies={'id':'supplies','name':'Faction Supply Cache','tier':1,'cost':4,'kind':'materials','materials':{'components':6,'alloy':1,'cores':1}})
classes=[]
for id,n,g,role,other,attrs,typ,typ2,res,vis,_ in CLASS:
 tr(n,g);title=tr(n+' Discipline',g+'-Disziplin')
 classes.append(dict(id=id,name=n,role=role,secondary_role=other,role_label={'tank':'Tank','controller':'Control','support':'Support','damage':'Damage','healer':'Healer','summoner':'Summoner'}[role],description=tr(n+' specializes in survival: '+vis+'.',g+' spezialisiert sich auf Überleben und Gemeinschaftsschutz.'),preferred=attrs.split(),tags=[typ,typ2,role,'wasteland'],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ['support','summoner'] else 'damage','defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'],icon='target',portrait_hint=vis,icon_prompt='A single centered original wasteland profession symbol, '+vis+'. Neutral gray, no lettering.',gear_recommendation=vis,resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))
out('content/species.json',profiles);out('content/factions.json',fd);out('content/classes.json',classes);out('content/appearance.json',appearance);out('content/compatibility.json',{'version':1,'rules':rules});out('content/groupings.json',grouping);out('content/synergies.json',synergies);out('content/damage_types.json',dmg);out('content/mastery.json',{c['id']:c['mastery'] for c in classes})
# Existing bounded status engine, with typed vulnerabilities and clear names.
STATUS=[
('burning','Burning','Brennend','negative','fire',{},.036,0,2,{}),
('shocked','Shock','Stromschock','negative','electrical',{'accuracy':-.15},.020,0,1,{}),
('poisoned','Poisoned','Vergiftet','negative','toxic',{},.029,0,2,{}),
('bleeding','Bleeding','Blutend','negative','slashing',{},.025,0,2,{}),
('silenced','Jammed','Gestört','negative','electrical',{},0,0,1,{'silence':True}),
('rooted','Entangled','Verfangen','negative','physical',{'initiative':-.20,'evasion':-.14},0,0,1,{}),
('feared','Panicked','Verängstigt','negative','physical',{'attack':-.15,'accuracy':-.10},0,0,1,{}),
('blinded','Blinded','Geblendet','negative','physical',{'accuracy':-.23},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','blunt',{'attack':-.18},0,0,1,{}),
('regenerating','Regenerating','Regenerierend','positive','biological',{},0,.032,1,{}),
('shielded','Sheltered','Geschützt','positive','blunt',{'damage_taken':-.12},0,0,1,{}),
('inspired','Inspired','Inspiriert','positive','physical',{'attack':.10,'accuracy':.08},0,0,1,{}),
('empowered','Empowered','Gestärkt','positive','physical',{'attack':.18},0,0,1,{}),
('enraged','Enraged','Rasend','positive','blunt',{'attack':.22,'defense':-.15},0,0,1,{}),
('blessed','Protected','Abgesichert','positive','physical',{'status_resistance':.14,'defense':.10},0,0,1,{}),
('stunned','Disoriented','Desorientiert','negative','blunt',{},0,0,1,{'stun':True}),
('exposed','Armor Gap','Panzerlücke','negative','piercing',{'defense':-.20},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','physical',{'initiative':-.22},0,0,1,{}),
('temporary_immunity','Temporary Protection','Temporärer Schutz','positive','chemical',{},0,0,1,{'immunity':True}),
('counterattack','Reactive Guard','Reaktive Wache','positive','blunt',{},0,0,1,{'counter':True}),
('guarded','Guarded','Gedeckt','positive','blunt',{'defense':.18},0,0,1,{}),
('haste','Quickened','Beschleunigt','positive','physical',{'initiative':.22},0,0,1,{}),
('focused','Focused','Fokussiert','positive','physical',{'accuracy':.16,'crit':.07},0,0,1,{}),
('marked','Target Marked','Ziel markiert','negative','ballistic',{'damage_taken':.15},0,0,1,{}),
('warded','Sealed','Abgedichtet','positive','chemical',{'status_resistance':.18},0,0,1,{}),
('fortified','Fortified','Befestigt','positive','blunt',{'defense':.23},0,0,1,{}),
('disarmed','Disarmed','Entwaffnet','negative','physical',{},0,0,1,{'disarm':True}),
('irradiated','Irradiated','Verstrahlt','negative','radiation',{'defense':-.08},.018,0,1,{'resistance_mods':{'radiation':-.10}}),
('infected','Infected','Infiziert','negative','biological',{'attack':-.09},.024,0,1,{}),
('exhausted','Exhausted','Erschöpft','negative','physical',{'initiative':-.12,'attack':-.08},0,0,1,{}),
('corroded','Corroded','Korrodiert','negative','corrosive',{'defense':-.17},.015,0,1,{'resistance_mods':{'corrosive':-.10,'piercing':-.06}}),
('suppressed','Suppressed','Unterdrückt','negative','ballistic',{'attack':-.15,'accuracy':-.08},0,0,1,{}),
('dehydrated','Dehydrated','Dehydriert','negative','fire',{'initiative':-.08,'healing':-.10},0,0,1,{}),
('contaminated','Contaminated','Kontaminiert','negative','chemical',{'status_resistance':-.12},.010,0,1,{'resistance_mods':{'chemical':-.08,'toxic':-.10}}),
('overheated','Overheated','Überhitzt','negative','fire',{'attack':-.10,'status_accuracy':-.09},0,0,1,{'resistance_mods':{'electrical':-.10}}),
('repaired','Repaired','Repariert','positive','physical',{'defense':.06},0,.035,1,{}),
('adapted','Adapted','Angepasst','positive','biological',{'status_resistance':.09},0,0,1,{'resistance_mods':{'radiation':.10,'chemical':.10,'toxic':.10}}),
('spore_infection','Spore Infection','Sporeninfektion','negative','biological',{'accuracy':-.10},.023,0,1,{'resistance_mods':{'biological':-.08}}),
('dust_blind','Dust Blindness','Staubblindheit','negative','physical',{'accuracy':-.10},0,0,1,{}),
('chilled','Chilled','Unterkühlt','negative','physical',{'initiative':-.10},0,0,1,{}),
('low_visibility','Low Visibility','Geringe Sicht','negative','physical',{'accuracy':-.08},0,0,1,{}),
('wet','Wet','Nass','negative','physical',{},0,0,1,{'resistance_mods':{'electrical':-.12,'fire':.12}}),
('thermal_stress','Thermal Stress','Temperaturstress','negative','fire',{'initiative':-.08,'defense':-.06},0,0,1,{}),
('cloaked','Concealed','Verborgen','positive','physical',{'evasion':.18},0,0,1,{}),
('last_stand','Last Stand','Letzte Stellung','positive','physical',{'defense':.16,'attack':.12},0,0,1,{}),
('rallying_cry','Rallying Cry','Sammelruf','positive','physical',{'initiative':.10,'status_resistance':.08},0,0,1,{}),
('lucky_momentum','Salvage Instinct','Bergungsinstinkt','positive','physical',{'crit':.09,'evasion':.06},0,0,1,{}),
('field_seal','Field Seal','Feldabdichtung','positive','chemical',{'status_resistance':.10},0,0,1,{'resistance_mods':{'toxic':.10,'biological':.08}}),
('fractured','Fractured','Zerrüttet','negative','blunt',{'defense':-.11,'initiative':-.08},0,0,1,{}),
('jammed','Systems Jammed','Systeme gestört','negative','electrical',{'accuracy':-.11,'status_accuracy':-.12},0,0,1,{}),
('mutated','Adaptive Mutation','Adaptive Mutation','positive','biological',{'attack':.10,'defense':.08},0,0,1,{}),
('overclocked','Overclocked','Übertaktet','positive','electrical',{'initiative':.14,'attack':.11,'defense':-.08},0,0,1,{})]
STATUS_BY_TYPE=dict(zip(dmg,['weakened','bleeding','exposed','suppressed','fractured','shaken','burning','shocked','irradiated','contaminated','infected','poisoned','corroded']))
STATUS.append(('shaken','Shaken','Erschüttert','negative','explosive',{'accuracy':-.11,'initiative':-.08},0,0,1,{}))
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
        icon_prompt=name+', one clear high-contrast color-coded weathered industrial status emblem, exactly centered on neutral medium gray, no text',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('stamina','Stamina','Ausdauer','#92df9a',10,7,2,0,'Finite effort for physical abilities. Regenerates every turn.','Begrenzte Ausdauer regeneriert sich pro Zug.'),
('focus','Focus','Fokus','#b7ccda',10,7,2,0,'Attention for precision and control abilities.','Aufmerksamkeit für Präzision und Kontrolle.'),
('resolve','Resolve','Entschlossenheit','#bfd2a4',10,7,2,0,'Personal resolve supports resilience and planned actions.','Entschlossenheit unterstützt Widerstandskraft.'),
('adrenaline','Adrenaline','Adrenalin','#da7967',10,5,1,1,'Abstract momentum generated through actions.','Abstrakter Schwung entsteht durch Aktionen.'),
('charge','Charge','Ladung','#e9c16c',10,7,1,0,'Abstract technical energy for fictional equipment effects.','Abstrakte technische Energie für fiktive Ausrüstungseffekte.'),
('supplies','Supplies','Vorräte','#bcac87',10,7,1,0,'Combat support reserve, distinct from base inventory.','Unterstützungsreserve, getrennt vom Basisinventar.'),
('adaptation','Adaptation','Anpassung','#85b6a0',10,5,1,1,'Biological and behavioral adaptation, renewed through activity.','Biologische und Verhaltensanpassung durch Aktivität.'),
('command','Command','Führung','#bd9ed3',10,5,1,1,'Team coordination reserve builds through turns and actions.','Koordinationsreserve entsteht durch Züge und Aktionen.')]
resource_defs=[];rs_name={};rs_de={}
for id,name,ger,color,max_,start,regen,gain,desc,descde in RESOURCE:
    tr(name,ger);tr(desc,descde);rs_name[id]=name;rs_de[id]=ger
    resource_defs.append(dict(id=id,name=name,color=color,max=max_,start=start,regen=regen,action_gain=gain,description=desc,icon_prompt='A single bold worn industrial resource emblem: '+name+', '+color+ ' rusted steel and enamel, centered neutral gray'))
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:x[8].split() for x in CLASS},'groups':{'faction':{}},'default':[]})
character=orig('content/character_rules.json');character['gender_weights']={'female':49,'male':49,'nonbinary':2}
out('content/character_rules.json',character);out('content/rarity.json',orig('content/rarity.json'));out('content/balancing.json',orig('content/balancing.json'))
DRONES=[
('scout_drone','Scout Drone','Kundschafterdrohne','one small battered fictional hovering optical drone with a visible circular sensor','engineer','electrical','damage',.55,'enemy',[{'op':'damage','type':'electrical','power':.43},{'op':'status','status':'marked','duration':2,'chance':.68}],'control'),
('salvage_drone','Salvage Drone','Bergungsdrohne','compact wheeled salvage unit with mismatched plating and a grasping arm','scavenger','corrosive','damage',.52,'enemy',[{'op':'damage','type':'corrosive','power':.42},{'op':'status','status':'corroded','duration':2,'chance':.6}],'control'),
('guardian_construct','Guardian Construct','Wächterkonstrukt','broad upright fictional mechanical construct with barrier-like chest plates','engineer','blunt','shield',.10,'ally',[{'op':'shield','power':.15},{'op':'status','status':'guarded','duration':2,'chance':1}],'protection'),
('repair_unit','Repair Unit','Reparatureinheit','compact autonomous workshop helper with stylized tool-free diagnostic panels and visible mechanical limbs','mechanic','electrical','heal',.085,'ally',[{'op':'heal','power':.14},{'op':'status','status':'repaired','duration':2,'chance':1}],'healing'),
('trail_companion','Trail Companion','Pfadgefährte','one adult intelligent canine-like original wasteland animal with dusty coat and distinct long muzzle','beast_handler','piercing','damage',.62,'enemy',[{'op':'damage','type':'piercing','power':.67},{'op':'status','status':'exposed','duration':2,'chance':.53}],'damage'),
('feral_companion','Feral Companion','Wilder Gefährte','one original large mutated nonhuman creature with broad scaly snout and sturdy animal body','beast_handler','biological','damage',.60,'enemy',[{'op':'damage','type':'biological','power':.64},{'op':'status','status':'rooted','duration':2,'chance':.62}],'control'),
('spore_symbiote','Spore Symbiote','Sporensymbiont','one uncanny but nonmagical autonomous fungal animal-shaped organism with visible layered caps and mycelium','biohazard_specialist','biological','damage',.48,'all_enemies',[{'op':'damage','type':'biological','power':.38},{'op':'status','status':'spore_infection','duration':2,'chance':.50}],'control'),
('field_support','Field Support','Feldunterstützung','one unnamed adult settlement aid volunteer in reclaimed canvas coat with closed medical satchel','combat_medic','chemical','heal',.09,'ally',[{'op':'heal','power':.14},{'op':'cleanse','power':1}],'healing')]
summon_defs=[];summon_names={};summon_de={}
for i,(id,name,ger,visual,cls,typ,action,power,target,effects,priority) in enumerate(DRONES):
    summon_names[id]=tr(name,ger);summon_de[id]=ger
    summon_defs.append(dict(id=id,name=name,description=tr(visual,ger+' mit eigenem erkennbaren Ödlanddesign.'),portrait_hint=visual,animation=typ,archetype=cls,duration=2 if id in ['scout_drone','salvage_drone','spore_symbiote'] else 3,owner_death='remove',
        stats={'hp':.33 if action=='damage' else .39,'attack':.42 if action=='damage' else .30,'defense':.64 if action=='damage' else .72,'initiative':.93 if action=='damage' else .85},
        damage_type=typ,basic_action=action,basic_power=power,abilities=[],ai_priority=priority,
        skills=[{'id':'summon_skill_ah_'+id,'name':tr(name+' Action',ger+'-Aktion'),'description':tr('Temporary companion signature ability.','Signaturfähigkeit eines temporären Begleiters.'),'target':target,'category':'support' if action!='damage' else 'area' if target=='all_enemies' else 'control' if priority=='control' else 'direct','ap':2,'cooldown':2,'accuracy':.93,'critical':False,'animation':typ,'effects':effects}]))
out('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':14,'templates':summon_defs})
# Explicit class curricula, 20 individually named and localized techniques per
# class. The third column is a mechanic recipe, not a reskinned attack.
CURRICULA={
'captain':"""
Captain's Command|Kapitänsbefehl|teamfocus
Commanding Cut|Befehlshieb|mark:marked
Quarterdeck Guard|Quarterdeckwache|guard_ally
Articles of Courage|Mutartikel|pass_team
Call to Arms|Ruf zu den Waffen|teamfocus_haste
Black Flag Rally|Schwarzflaggen-Kampfruf|teamguard
Steady the Deck|Deck sichern|teamward
Moral Reserve|Moralreserve|reload
Crew Recovery|Mannschaftserholung|groupheal
Mutiny's End|Ende der Meuterei|control:intimidated
Unbroken Command|Ungebrochene Führung|pass_initiative
Signal the Watch|Wachsignal|gift:morale
Last Orders|Letzter Befehl|team_ap
Captain's Shelter|Kapitänsschutz|teamshield
Horizon Accord|Horizontabkommen|sanctuary
Leadership Resolve|Führungsentschlossenheit|pass_resist
Last Man Standing|Der letzte Überlebende|pass_survive
Admiral's Charge|Admiralsstoß|burst
Deckhand Watch|Deckswache|summon:deckhand_guard
Fortune's Command|Fortunas Befehl|teamfocus
""",
'first_mate':"""
Deck Strike|Deckhieb|guard_hit
Mate's Challenge|Maat-Herausforderung|mark:intimidated
Mate's Rally|Maat-Kampfruf|teamfocus
Steady Companion|Standhafter Begleiter|pass_team
Sworn Watch|Geschworene Wache|guard_ally
Crew Rhythm|Mannschaftsrhythmus|teamfocus_haste
Firm Promise|Festes Versprechen|hurt
Follow the Captain|Dem Kapitän folgen|gift:morale
Raise the Standard|Standarte erheben|teamguard
Tactical Reprieve|Taktische Verschnaufpause|clean_heal
First Mate's Discipline|Maat-Disziplin|pass_accuracy
Ready the Crew|Mannschaft vorbereiten|reload
Cross-Deck Signal|Deck-Quersignal|random:marked
Bracing Step|Abstützschritt|fortify
Second Voice|Zweite Stimme|team_ap
Crew Shield|Mannschaftsschild|teamshield
Mate's Resilience|Maat-Widerstandskraft|pass_survive
The Captain's Right Hand|Rechte Hand des Kapitäns|combo:marked
Hold the Articles|Mannschaftsartikel wahren|teamward
Bond of the Deck|Bund des Decks|sanctuary
""",
'swashbuckler':"""
Cutlass Fury|Säbelzorn|precision
Duelist's Gambit|Duellantengambit|self_evasion
Quick Parry|Schnelle Parade|guard_hit
Bright Steel|Glänzender Stahl|pass_crit
Twin Cut|Doppelhieb|double
Flourish|Fechterkür|pierce
Lucky Escape|Glückliche Flucht|heal_cloak
Sash Step|Schärpenschritt|focus
Counterstroke|Gegenhieb|counter_buff
Duelist's Challenge|Duellantenforderung|mark:marked
Agile Footwork|Flinke Beinarbeit|pass_evasion
Cutlass Turn|Säbelwende|random:bleeding
Dance on Deck|Tanz an Deck|area
Moonlit Riposte|Mondlicht-Riposte|combo:marked
Foam Blade|Schaumklinge|dual
Final Feint|Letzte Finte|pass_crit_damage
Promise of Steel|Stahlversprechen|pass_survive
Silver Dance|Silbertanz|execute
Steady Breathing|Ruhiger Atem|reload
The Last Duel|Das letzte Duell|burst
""",
'buccaneer':"""
Crimson Tide|Karmesinrote Flut|dual
Rough Cutlass|Grober Säbel|hurt
Ragged Sweep|Zerfetzter Schwung|area
Sea-Hardened|Seegehärtet|pass_type
Buccaneer Roar|Bukanierbrüllen|control:intimidated
Worn Buckle|Abgenutzte Schnalle|fortify
Cut and Turn|Hieb und Kehre|double
Sea Reprieve|Seepause|reload
Red Sash|Rote Schärpe|random:bleeding
Wild Horizon|Wilder Horizont|burst
Bold Recovery|Kühne Erholung|pass_accuracy
Shipboard Momentum|Schiffsschwung|combo:bleeding
Bitter Swell|Bittere Dünung|dot:bleeding
Crew Breaker|Mannschaftsbrecher|power_disrupt:exposed
Red Dawn|Rote Morgenröte|area_combo:bleeding
Buccaneer's Cunning|Bukanierlist|pass_counter
Old Salt|Alter Seebär|pass_survive
Red Flag Promise|Rotflaggenversprechen|execute
Gull's Pursuit|Möwenverfolgung|mark:marked
Fortune's Fury|Fortunas Zorn|area_ultimate
""",
'privateer':"""
Letter of Marque|Kaperbrief|mark:marked
Captain's Seal|Kapitänssiegel|focus
Swift Intercept|Schnelles Abfangen|pierce
Contract Discipline|Vertragsdisziplin|pass_accuracy
Privateer's Cut|Freibeuterhieb|dual
Charter Shield|Freibriefschild|shield_heal
Written Warning|Schriftliche Warnung|control:intimidated
Supply Ledger|Vorratsbuch|reload
Call the Witness|Zeugenruf|random:marked
Royal Bargain|Kronhandel|gift:resolve
Charter Endurance|Freibriefausdauer|pass_resist
Paid Passage|Bezahlte Passage|combo:marked
Deckside Judgment|Deckgericht|power_disrupt:disarmed
Legal Claim|Rechtsanspruch|teamward
Letter's End|Ende des Briefes|execute
Privateer's Trust|Freibeuter-Vertrauen|pass_crit
Sealed Escape|Versiegelte Flucht|self_evasion
The Marque's Price|Preis des Kaperbriefs|burst
Contested Charter|Umstrittener Freibrief|area_debuff:shaken
Crown's Gambit|Kronengambit|area_combo:marked
""",
'musketeer':"""
Dead Man's Shot|Schuss des Toten|precision
Musketeer Mark|Musketiermarkierung|mark:marked
Careful Breath|Bedachter Atem|focus
Steady Musket|Ruhige Muskete|pass_accuracy
Powder Flare|Pulverleuchten|secondary_dot:powder_burn
Maritime Drill|Maritime Übung|guard_ally
Portside Echo|Backbord-Echo|random:shaken
Shipboard Restock|Decknachschub|reload
Watchman's Signal|Wachsignal|control:disarmed
Line of Sight|Sichtlinie|pierce
Watchful Eyes|Wachsame Augen|pass_crit
Brass Echo|Messingecho|dual
Volley Motif|Salvenmotiv|area
Gilded Sight|Vergoldetes Visier|combo:marked
Powder Smoke|Pulverrauch|area_debuff:blinded
Patient Aim|Geduldiges Zielen|pass_crit_damage
Harbor Resolve|Hafenentschlossenheit|pass_resist
The Silver Shot|Der Silberschuss|execute
Smoky Reprieve|Rauchige Pause|reload
Watchman's Finale|Finale des Wachmanns|burst
""",
'sharpshooter':"""
Telescope Glint|Fernrohrreflex|precision
Harbor Target|Hafenziel|mark:marked
Patient Focus|Geduldiger Fokus|focus
Eagle's Watch|Adlerwacht|pass_crit
Finch's Glance|Finkenblick|pierce
Silver Horizon|Silberhorizont|double
Skyline Mark|Horizontmarke|random:marked
Ammo Share|Munitionsfreigabe|gift:ammunition
Hidden Reflection|Verborgener Reflex|self_evasion
Sea Mist Sight|Meernebelsicht|purge_focus
Watchtower Reflex|Wachturmreflex|pass_accuracy
One True Mark|Ein wahres Zeichen|combo:marked
Pearl Needle|Perlennadel|secondary
Storm's Eye|Sturmauge|control:shaken
Precision Accord|Präzisionsabkommen|teamfocus
The Long Watch|Lange Wacht|pass_crit_damage
Stillness|Stille|pass_initiative
Last Glimpse|Letzter Blick|execute
Beacon Refill|Leuchtfeuernachschub|reload
Far Horizon|Ferner Horizont|burst
""",
'gunner':"""
Broadside Barrage|Breitseitensalve|area
Powder Keg|Pulverfass|dot:powder_burn
Cannon's Echo|Kanonenecho|random:shaken
Steady Deck|Standhaftes Deck|opening
Rolling Thunder|Rollender Donner|area_control:stunned
Powder Cloud|Pulverwolke|area_debuff:blinded
Smoldering Crest|Schwelender Kamm|dual_area
Quarterdeck Cache|Deckvorrat|reload
Firebrand Swell|Glutbranddünung|area_dot:burning
Iron Deck|Eisendeck|fortify
Powder Veteran|Pulverveteran|pass_type
Shake the Mast|Mast erschüttern|control:shaken
Trembling Tide|Zitternde Flut|area_combo:shaken
Wide Horizon|Weiter Horizont|secondary
Gun Deck Recall|Geschützdeck-Rückruf|guard_ally
Heavy Resolve|Schwere Entschlossenheit|pass_resist
Gunner's Courage|Kanoniermut|pass_survive
Stormbreaker|Sturmbrecher|area_ultimate
Black Smoke|Schwarzer Rauch|area_dot:powder_burn
Thunder's Wake|Donnerspur|burst
""",
'boarding_master':"""
Boarding Assault|Enterangriff|guard_hit
Deckhook|Deckhaken|control:rooted
Anchor Step|Ankerschritt|fortify
Hard Deck|Hartes Deck|opening
Rope Feint|Seilfinte|mark:exposed
Crimson Boarding|Karmesin-Enterung|random:intimidated
Secure the Rail|Reling sichern|guard_ally
Stand Firm|Standhalten|reload
Boarding Sweep|Enterschwung|area
Hold the Plank|Planke halten|counter_buff
Anchor Grip|Ankergriff|pass_counter
Breaking Wave|Brechende Welle|hard_control:stunned
Deckhand Formation|Decksmannformation|teamguard
Stout Defense|Standhafte Verteidigung|shield_heal
Railguard|Relingwache|shield_summon:deckhand_guard
Boarding Veteran|Enterveteran|pass_resist
Last Rail|Letzte Reling|pass_survive
Deckside Verdict|Deckurteil|combo:exposed
Crushing Swell|Zermalmende Dünung|area_control:stunned
Iron Plank|Eisenplanke|last_stand
""",
'marine':"""
Marine's Cover|Marinedeckung|guard_hit
Naval Guard|Marineschutz|guard_ally
Anchored Line|Verankerte Linie|teamshield
Sea Duty|Seedienst|opening
Marine Discipline|Marinedisziplin|fortify
Ordered Advance|Geordneter Vorstoß|mark:marked
Rally the Line|Linie sammeln|teamguard
Supply Call|Nachschubruf|reload
Captain's Watch|Kapitänswache|counter_buff
Valor of the Line|Tapferkeit der Linie|shield_heal
Iron Collar|Eisenkragen|pass_resist
Guard the Deck|Deck schützen|summon:deckhand_guard
Closing Ranks|Reihen schließen|teamward
Naval Response|Marineantwort|dual
Hold the Harbor|Hafen halten|shield_summon:deckhand_guard
Line Veteran|Linienveteran|pass_counter
Marine's Oath|Marineeid|pass_survive
Last Stand of Ashport|Letztes Gefecht von Ashport|last_stand
Safe Passage|Sichere Passage|sanctuary
The Royal Line|Die königliche Linie|area_debuff:intimidated
""",
'navigator':"""
Silver Compass|Silberkompass|teamfocus
Fair Wind|Günstiger Wind|guard_ally
Wave Survey|Wellenvermessung|mark:drenched
Cartographer's Eye|Kartografenblick|pass_initiative
Gull Scout|Möwenkundschafter|summon:gull_scout
Tidal Turning|Gezeitenwende|control:slowed
Tide Chart|Gezeitenkarte|teamfocus_haste
Chart Reserve|Kartenreserve|reload
Storm Reading|Sturmdeutung|secondary_dot:storm_mark
Wayfinding|Wegfindung|gift:morale
Star Compass|Sternenkompass|pass_accuracy
Safe Harbor|Sicherer Hafen|teamward
Read the Tide|Gezeiten lesen|combo:drenched
Stormbreaker Map|Sturmbrecherkarte|area_debuff:drenched
Gull Escort|Möweneskorte|shield_summon:gull_scout
Navigator's Bearing|Navigatorpeilung|pass_resist
Beyond the Chart|Jenseits der Karte|pass_survive
Storm Beacon|Sturmbake|area_combo:storm_mark
Charted Refuge|Kartierter Zufluchtsort|groupheal
Compass Rose|Kompassrose|team_ap
""",
'surgeon':"""
Surgeon's Remedy|Schiffsarztheilmittel|heal
Protective Dressing|Schutzverband|heal_shield
Personal Care|Persönliche Pflege|clean_heal
Steady Hand|Ruhige Hand|pass_heal
Deckside First Aid|Erste Hilfe an Deck|teamregen
Restorative Tonic|Erholendes Tonikum|hot
Medical Aide|Medizinhelfer|summon:medic_aide
Medicine Chest|Medizinkiste|reload
Surgeon's Reprieve|Schiffsarztpause|heal_deep
Clean Water|Sauberes Wasser|cleanse
Healer's Resolve|Heilerentschlossenheit|pass_resist
Rescue Order|Rettungsbefehl|groupheal
Emergency Rescue|Notfallrettung|revive
Warm Shelter|Warmer Unterschlupf|heal_blessed
Crew Remedy|Mannschaftsheilmittel|teamcleanse
Medical Continuity|Medizinische Kontinuität|pass_roundheal
Patient Watch|Patientenwache|pass_survive
Medic Escort|Medizineskorte|shield_summon:medic_aide
Restore the Shipmates|Schiffskameraden aufrichten|sanctuary
Merciful Horizon|Barmherziger Horizont|groupheal
""",
'quartermaster':"""
Shared Provisions|Geteilte Vorräte|gift:morale
Supply Shield|Vorratsschild|guard_ally
Ration Rally|Rationskampfruf|teamfocus
Quartermaster's Ledger|Quartiermeisterbuch|pass_team
Hold the Cargo|Fracht halten|teamguard
Repair Stores|Reparaturvorräte|heal
Ledger Check|Buchprüfung|cleanse
Supply Reserve|Vorratsreserve|reload
Fair Shares|Faire Anteile|team_ap
Quartermaster's Cut|Quartiermeisterhieb|mark:marked
Resourceful Crew|Einfallsreiche Mannschaft|pass_utility
Supply Watch|Vorratswache|summon:deckhand_guard
Preparedness|Vorbereitung|teamward
Port Provisions|Hafenvorräte|teamregen
Cargo Protection|Frachtschutz|teamshield
Deep Reserve|Tiefenreserve|pass_roundheal
Quartermaster's Trust|Quartiermeistervertrauen|pass_resist
The Good Ledger|Das gute Hauptbuch|groupheal
Anchored Stores|Verankerte Vorräte|fortify
All Hands Provision|Vorrat für alle|sanctuary
""",
'smuggler':"""
Silent Tide|Stille Flut|self_evasion
Hidden Mark|Geheimes Zeichen|mark:marked
Smuggler's Scratch|Schmugglerritzer|dot:poisoned
Quiet Step|Leiser Schritt|pass_evasion
Fog Step|Nebelschritt|heal_cloak
False Compass|Falscher Kompass|control:blinded
Shadow's Share|Schattenanteil|steal:momentum
Harbor Reprieve|Hafenpause|reload
Lost Shipment|Verlorene Fracht|random:shaken
Secret Route|Geheimer Weg|purge_focus
Dockside Cunning|Hafenlist|pass_status
Silver Shortcut|Silberabkürzung|pierce
Unmarked Letter|Unmarkierter Brief|dispel
Quiet Escape|Stille Flucht|self_evasion
Bitter Bargain|Bitterer Handel|combo:poisoned
Trusted Routes|Vertraute Wege|pass_utility
Disappearing Act|Verschwindetrick|pass_survive
The Phantom Bargain|Der Phantomhandel|burst
Wandering Fog|Wandernder Nebel|area_debuff:blinded
No Trace|Spurlos|execute
""",
'treasure_hunter':"""
Treasure Hunter's Instinct|Schatzjägerinstinkt|focus
Compass Strike|Kompasshieb|precision
Lost Trail|Verlorene Spur|mark:marked
Explorer's Eye|Entdeckerauge|pass_accuracy
Ship Cat|Schiffskatze|summon:ship_cat
Hidden Cache|Geheimversteck|reload
Ruin Keeper|Ruinenwächter|guard_ally
Pearl Discovery|Perlenfund|teamfocus
Trap of Fortune|Fortunas Falle|control:rooted
Treasure's Edge|Schatzkante|secondary
Pathfinder's Luck|Pfadfinderglück|pass_crit
Doubloon Echo|Dublonenecho|dual
Map of the Lost|Karte der Verlorenen|teamward
Treasure Rescue|Schatzrettung|clean_heal
Cat's Vigil|Katzenwache|shield_summon:ship_cat
Old Compass|Alter Kompass|pass_initiative
Lucky Survivor|Glücklicher Überlebender|pass_survive
The Final Marker|Das letzte Zeichen|combo:marked
Sunken Hoard|Versunkener Hort|area_combo:rooted
Fortune's Favor|Fortunas Gunst|burst
""",
'saboteur':"""
Sour Mist|Saurer Nebel|dot:poisoned
False Signal|Falsches Signal|control:shaken
Quiet Retreat|Stiller Rückzug|self_evasion
Misleading Signs|Irreführende Zeichen|pass_status
Cinder Cloud|Glutwolke|secondary_dot:powder_burn
Broken Oath|Gebrochener Eid|power_disrupt:exposed
Misdirection|Ablenkung|dispel
Supply Shuffle|Vorratstausch|steal:resolve
Hidden Reserve|Verborgene Reserve|reload
Sinking Hope|Sinkende Hoffnung|area_debuff:intimidated
Shadowed Resolve|Beschattete Entschlossenheit|pass_resist
Ragged Curtain|Zerrissener Vorhang|area_dot:poisoned
Frayed Focus|Ausgefranster Fokus|control:blinded
Bitter End|Bitteres Ende|combo:poisoned
Smoke and Mirrors|Rauch und Spiegel|random:shaken
Quiet Circuit|Leiser Kreislauf|pass_utility
Exit Strategy|Fluchtstrategie|pass_survive
Lost Signal|Verlorenes Signal|hard_control:stunned
Crumbling Promise|Zerfallendes Versprechen|area_combo:shaken
False Horizon|Falscher Horizont|area_control:stunned
""",
'sea_witch':"""
Curse of the Deep|Fluch der Tiefe|dot:salt_curse
Tidal Surge|Gezeitenschwall|secondary_dot:drenched
Seaglass Ward|Meerglaswacht|guard_ally
Ocean's Whisper|Flüstern des Ozeans|pass_status
Call the Reef|Ruf des Riffs|summon:reef_spirit
Siren's Grief|Sirenentrauer|control:cursed
Spirit Tide|Geisterflut|area_dot:haunted
Tidal Focus|Gezeitenfokus|reload
Storm Wisp|Sturmlicht|summon:storm_wisp
Davy's Debt|Davys Schuld|steal:curse_energy
Sea Witch's Lore|Meerhexenwissen|pass_resist
Salt Binding|Salzbindung|hard_control:rooted
Storm's Debt|Sturmschuld|lightning_combo:drenched
Witch's Sanctuary|Hexenheiligtum|teamward
Anchor Invocation|Ankeranrufung|shield_summon:anchor_spirit
Soul of the Sea|Seele des Meeres|pass_utility
Flooded Oath|Überfluteter Eid|pass_survive
Deepwater Curse|Tiefwasserfluch|area_combo:salt_curse
Healing Tide|Heilende Flut|groupheal
Ocean's Judgment|Urteil des Ozeans|area_ultimate
""",
'ghostblade':"""
Spectral Boarding|Spektrales Entern|pierce
Ghostly Retribution|Geisterhafte Vergeltung|dot:haunted
Nebulous Guard|Nebelwache|guard_hit
Ghostblade Discipline|Geisterklingendisziplin|pass_type
Phantom Mate|Phantom-Maat|summon:phantom_mate
Broken Reflection|Gebrochener Spiegel|control:feared
Echo Step|Echoschritt|self_evasion
Spectral Reserve|Spektralreserve|reload
Hound of the Deep|Hund der Tiefe|summon:spectral_hound
Haunted Sweep|Heimgesuchter Schwung|area_dot:haunted
Silent Blade|Stille Klinge|pass_evasion
Drowned's Revenge|Rache der Ertrunkenen|combo:haunted
Mist Riposte|Nebel-Riposte|counter_buff
Borrowed Essence|Geliehene Essenz|steal:spectral_essence
Whispering Current|Flüsternde Strömung|secondary_combo:salt_curse
Phantom Legacy|Phantomerbe|pass_counter
Vanishing Soul|Schwindende Seele|pass_survive
Ghost Armada|Geisterarmada|area_combo:haunted
Debt of the Drowned|Schuld der Ertrunkenen|power_disrupt:cursed
Final Horizon's Ghost|Geist des letzten Horizonts|execute
"""}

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
    elif code=='lightning_combo':cost=3;cd=2;e=[spec_hit('electrical',.91*factor,arg,.23),st('shocked',2,.58)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('overheated',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('overheated',2,.65)]
    elif code=='power_disrupt':cat,cost,cd='debuff',3,2;e=[d(.88),eff('dispel',1),st(arg,2,.75)]
    elif code=='dispel':cat,cost,cd='control',2,2;e=[eff('dispel',2),st('exposed',2,.68)]
    elif code=='drain':cat,cost,cd='control',2,2;e=[d(.62),eff('drain_resource',2,resource=arg),st('exhausted',2,.70)]
    elif code=='steal':cat,cost,cd='control',2,2;e=[d(.76),eff('transfer_resource',2,resource=arg,direction='steal')]
    elif code=='gift':cat,target,cost,cd='support','ally',1,2;e=[eff('transfer_resource',2,resource=arg,direction='give'),st('inspired',2,1)]
    elif code=='guard_hit':cost=2;e=[d(.82),eff('shield',.10,to='self')]
    elif code=='guard_ally':cat,target,cost,cd='support','ally',2,1;e=[eff('shield',.19),st('guarded',2,1)]
    elif code=='teamshield':cat,target,cost,cd='support','all_allies',3,2;e=[eff('shield',.105)]
    elif code=='shield_heal':cat,target,cost,cd='support','ally',3,2;e=[eff('shield',.19),eff('heal',.10)]
    elif code=='heal_shield':cat,target,cost,cd='support','ally',2,2;e=[eff('heal',.17),eff('shield',.10)]
    elif code=='fortify':cat,target,cost,cd='buff','self',2,2;e=[st('fortified',3,1),eff('shield',.13)]
    elif code=='counter_buff':cat,target,cost,cd='buff','self',2,2;e=[st('counterattack',2,1),st('shielded',2,1)]
    elif code=='adapt':cat,target,cost,cd='buff','ally',2,2;e=[st('adapted',3,1),eff('cleanse',1)]
    elif code=='field_seal':cat,target,cost,cd='buff','all_allies',3,3;e=[st('field_seal',2,1),eff('shield',.05)]
    elif code=='repair':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.16),st('repaired',3,1)]
    elif code=='overclock':cat,target,cost,cd='buff','self',2,2;e=[st('overclocked',2,1),eff('resource',1,resource=main)]
    elif code=='mutate':cat,target,cost,cd='buff','self',3,2;e=[st('mutated',3,1),st('adapted',2,1)]
    elif code=='teamguard':cat,target,cost,cd='buff','all_allies',3,3;e=[st('guarded',2,1),eff('shield',.065)]
    elif code=='last_stand':cat,target,cost,cd='support','self',4,3;e=[eff('shield',.28),eff('heal',.17),st('last_stand',2,1)]
    elif code=='resist':cat,target,cost,cd='buff','ally',2,2;e=[st('warded',3,1),st('blessed',2,1)]
    elif code=='sanctuary':cat,target,cost,cd='support','all_allies',5,4;e=[eff('shield',.13),eff('heal',.10),st('warded',2,1)]
    elif code=='heal':cat,target,cost,cd='support','ally',2,1;e=[eff('heal',.235)]
    elif code=='heal_deep':cat,target,cost,cd='support','ally',4,3;e=[eff('heal',.34),st('regenerating',2,1)]
    elif code=='heal_blessed':cat,target,cost,cd='support','ally',3,2;e=[eff('heal',.23),st('blessed',3,1)]
    elif code=='clean_heal':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',1),eff('heal',.18)]
    elif code=='cleanse':cat,target,cost,cd='support','ally',2,2;e=[eff('cleanse',2),st('warded',2,1)]
    elif code=='teamcleanse':cat,target,cost,cd='support','all_allies',3,3;e=[eff('cleanse',1),eff('heal',.065)]
    elif code=='groupheal':cat,target,cost,cd='support','all_allies',4,3;e=[eff('heal',.155)]
    elif code=='revive':cat,target,cost,cd='support','ally',5,4;e=[eff('revive',.26),eff('heal',.07)]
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
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='charge'),eff('cleanse',1)]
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
    rank,lev=([(1,1)]*4+[(1,7),(1,10),(1,14),(1,18),(2,23),(2,28),(2,30),(3,39),(3,44),(3,47),(4,57),(4,66),(5,82),(6,110)])[idx]
    if cat=='passive':target='self'
    descpairs=[effect_descriptions(x) for x in e]
    desc=tr(name+' — '+'; '.join(x[0] for x in descpairs),ger+' — '+'; '.join(x[1] for x in descpairs))
    # Every name is tied to a class skill ID and localization. Class-specific
    # resources are charged only for compatible classes.
    tr(name,ger)
    result={'id':'ah_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast weathered industrial emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
        'classes':[cl]}
    if cat!='passive':
        if cost:
            result['resource_costs']={main:cost}
            if len(res)>1 and (cost>=4 or (res[1] in ['charge','supplies'] and target in ['enemy','all_enemies','random_enemies'])):
                result['resource_costs'][res[1]]=2 if cost>=4 else 1
        else:result['ap']=0
    result['ability_type']='reaction' if cat=='passive' and any(x['op'] in ('counter','survive','passive_reflect') for x in e) else 'passive' if cat=='passive' else 'ultimate' if idx>=16 else 'active'
    if idx>=16:
        assert cat!='passive';result['cooldown']=max(3,result['cooldown']);result['resource_costs']={main:max(4,cost)}
    elif cat!='passive' and all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in e):result['copyable']=True
    return result

# Twenty role-specific curricula. Each entry is individually authored and localized;
# mechanics use only abstract game effects, not practical fighting procedures.
COURSES={
'survivor':"""
Wasteland Ambush|Ödlandüberraschung|mark:marked
Improvised Defense|Improvisierte Abwehr|guard_hit
Emergency Reserve|Notreserve|reload
Patchwork Care|Flickwerkpflege|heal_cloak
Desert Resolve|Wüstenentschlossenheit|pass_resist
Recover Ground|Boden zurückgewinnen|secondary
Hard Lesson|Harte Lektion|hurt
Exposure Guard|Belastungsschutz|adapt
Broken Barrier|Gebrochene Barriere|power_disrupt:exposed
Shelter Search|Schutzsuche|self_evasion
Quick Aid|Schnelle Hilfe|clean_heal
Scrap Armor|Schrottpanzer|fortify
Desperate Stand|Verzweifelte Stellung|counter_buff
Wear the Years|Jahre überdauern|pass_survive
Scarred Resolve|Vernarbter Wille|pass_roundheal
Rally the Lost|Verlorene versammeln|teamfocus
Last Survivor|Letzter Überlebender|last_stand
Broken World|Zerbrochene Welt|area_ultimate""",
'scavenger':"""
Salvage Instinct|Bergungsinstinkt|pass_crit
Ruin Search|Ruinensuche|mark:exposed
Recovered Provision|Geborgener Vorrat|gift:supplies
Duststep|Staubschritt|self_evasion
Scavenger's Fortune|Sammlerglück|pass_evasion
Corroded Relic|Korrodierte Reliquie|secondary_dot:corroded
Old Supply Cache|Alter Vorrat|reload
Loose Debris|Loses Geröll|random:slowed
Hidden Niche|Verborgene Nische|purge_focus
Salvage Drone|Bergungsdrohne|summon:salvage_drone
Exchange of Finds|Fundtausch|team_ap
Ruin Recovery|Ruinenerholung|heal_shield
Recovered Shield|Geborgener Schild|guard_ally
Survey Remnants|Überreste erkunden|area_debuff:marked
Tireless Finder|Unermüdlicher Finder|pass_utility
Hidden Store|Verstecktes Lager|teamguard
Wreck Reclamation|Wrackbergung|shield_summon:salvage_drone
Fortune's Reprieve|Glückliche Atempause|sanctuary""",
'marauder':"""
Ashland Clash|Aschelandstoß|precision
Rustblood Rush|Rostblutsturm|dot:bleeding
Fury Reserve|Zornreserve|focus
Ragged Guard|Lumpenwache|guard_hit
Fierce Temper|Wilder Zorn|pass_type
Broken Edge|Gebrochene Schneide|pierce
Grim Endurance|Grimme Ausdauer|pass_survive
Scarred Retort|Vernarbte Erwiderung|counter_buff
Ravager's Challenge|Plündererherausforderung|control:feared
Ruin Sweep|Ruinenschwung|area_dot:bleeding
Ashstorm Step|Aschesturmschritt|random:shaken
Unyielding Frenzy|Unbeugsame Raserei|hurt
Unbroken Charge|Ungebrochener Anlauf|combo:bleeding
Reclaimed Resolve|Wiedergewonnener Wille|pass_counter
Roaring Pressure|Brüllender Druck|area_control:weakened
Raid Momentum|Plündererschwung|teamfocus_haste
Wasteland Execution|Ödlandvollstreckung|execute
Ash King's Fury|Zorn des Aschekönigs|area_ultimate""",
'wasteland_ranger':"""
Distant Watch|Ferne Wacht|precision
Horizon Mark|Horizontmarke|mark:marked
Quiet Trail|Stiller Pfad|self_evasion
Survey Route|Route erkunden|focus
Frontier Patience|Grenzlandgeduld|pass_accuracy
Dustline Impact|Staublinienstoß|secondary
Long Horizon|Langer Horizont|combo:marked
Ranger's Refuge|Rangerzuflucht|guard_ally
Trailbreak|Pfadbruch|control:rooted
Windswept Vigil|Windgepeitschte Wacht|pass_resist
Dune Echo|Dünenecho|random:blinded
Road Survey|Straßenerkundung|area_debuff:exposed
Unerring Watch|Unfehlbare Wacht|pass_crit_damage
Return to Cover|Rückkehr zur Deckung|heal_cloak
High Ground|Hochland|teamfocus
Pathfinder's Signal|Pfadfindersignal|teamguard
End of the Trail|Ende des Pfades|execute
Horizon Break|Horizontbruch|area_ultimate""",
'scout':"""
First Across|Zuerst hinüber|mark:marked
Quiet Move|Leise Bewegung|self_evasion
Map the Ruins|Ruinen kartieren|focus
Road Warning|Wegwarnung|guard_ally
Eagle Eye|Adlerauge|pass_accuracy
Fleeting Signal|Flüchtiges Signal|control:slowed
Shadow of Dust|Staubschatten|purge_focus
Broken Route|Gebrochene Route|secondary_dot:exhausted
High Alert|Höchste Wachsamkeit|teamfocus_haste
Evasion Drill|Ausweichübung|pass_evasion
Hidden Fissure|Verborgene Spalte|mark:exposed
Duststorm Retreat|Staubsturm-Rückzug|heal_cloak
Quiet Detour|Stiller Umweg|random:blinded
Clear the Way|Weg freigeben|area_debuff:marked
Speed Record|Temporekord|pass_initiative
Field Coordination|Feldkoordination|team_ap
Unseen Traverse|Ungesehene Überquerung|secondary_combo:marked
Safe Passage|Sichere Passage|sanctuary""",
'gunslinger':"""
Quick Response|Schnelle Reaktion|precision
Reflex Guard|Reflexwache|guard_hit
Dustline Mark|Staublinienmarke|mark:marked
Measured Breath|Kontrollierter Atem|focus
Steady Hand|Ruhige Hand|pass_crit
Twin Echo|Doppelecho|double
Broken Rhythm|Gebrochener Rhythmus|control:suppressed
Last Reserve|Letzte Reserve|reload
Quiet Reckoning|Stille Abrechnung|combo:marked
Old Road Instinct|Alter Straßeninstinkt|pass_initiative
Sparks of Resolve|Funken der Entschlossenheit|dual
Return from Dust|Rückkehr aus Staub|self_evasion
Horizon Retort|Horizonterwiderung|counter_buff
Precision Resolve|Präzisionswille|pass_crit_damage
Confounding Echo|Verwirrendes Echo|random:shaken
Duststorm Chorus|Staubsturmchor|area
Last Echo|Letztes Echo|execute
Road Duel Finale|Straßenduellsfinale|burst""",
'heavy_gunner':"""
Suppressive Fire|Unterdrückungseffekt|mark:suppressed
Thunder Pulse|Donnerimpuls|area
Charge Reserve|Ladungsreserve|reload
Scrap Bulwark|Schrottbollwerk|guard_hit
Reinforced Frame|Verstärkter Rahmen|opening
Impact Pressure|Aufpralldruck|secondary
Echoed Shock|Echoerschütterung|area_control:shaken
Reclaimed Momentum|Wiedergewonnener Schwung|focus
Iron Resolve|Eisenwille|pass_resist
Broad Shock|Breite Erschütterung|area_debuff:exposed
Lasting Pressure|Anhaltender Druck|area_dot:suppressed
Overload Cycle|Überlastungszyklus|overclock
Steel Retort|Stahlerwiderung|counter_buff
Relentless Presence|Unerbittliche Präsenz|pass_type
Sealed Perimeter|Abgedichteter Umkreis|field_seal
Crushing Echo|Zermalmendes Echo|area_combo:fractured
Wasteland Thunder|Ödlanddonner|area_ultimate
Looming Impact|Drohender Aufprall|thermal_rush""",
'sentinel':"""
Reinforced Barricade|Verstärkte Barrikade|guard_ally
Iron Hide|Eisenhaut|fortify
Scrap Retort|Schrotterwiderung|guard_hit
Hold the Refuge|Zuflucht halten|teamguard
Rusted Resolve|Rostiger Wille|opening
Heavy Resolve|Schwerer Wille|pass_counter
Anchor of Hope|Hoffnungsanker|shield_heal
Harsh Warning|Harte Warnung|control:weakened
Stand Together|Zusammenstehen|teamshield
Reclaimed Wall|Wiedergewonnene Mauer|counter_buff
Bitter Endurance|Bittere Ausdauer|pass_survive
Seal the Shelter|Zuflucht abdichten|field_seal
Shield of Ash|Ascheschild|resist
Bastion Watch|Bastionswache|pass_resist
Tremor Guard|Erschütterungswache|area_control:slowed
No One Left|Niemand bleibt zurück|teamcleanse
Unyielding Refuge|Unbeugsame Zuflucht|last_stand
Citadel of Scrap|Schrottzitadelle|sanctuary""",
'mechanic':"""
Field Repair|Feldreparatur|repair
Recovered Charge|Geborgene Ladung|reload
Shopfloor Jolt|Werkstattimpuls|mark:jammed
Reinforced Panel|Verstärkte Platte|guard_ally
Workshop Instinct|Werkstattinstinkt|pass_utility
Salvage Circuit|Bergungskreislauf|overclock
Corroded Fitting|Korrodierte Verbindung|secondary_dot:corroded
Patch the Frame|Rahmen flicken|heal_shield
Repair Unit|Reparatureinheit|summon:repair_unit
Restored Integrity|Wiederhergestellte Integrität|cleanse
Quiet Maintenance|Stille Wartung|pass_heal
Reserve Share|Reserveteilung|gift:charge
Workshop Barrier|Werkstattbarriere|teamshield
Rapid Diagnostic|Schnelldiagnose|power_disrupt:overheated
Reclaimed Workshop|Wiedergewonnene Werkstatt|pass_resist
Fleet Service|Flottenservice|teamregen
Emergency Restoration|Notfallwiederherstellung|heal_deep
Continuity Protocol|Kontinuitätsprotokoll|shield_summon:repair_unit""",
'engineer':"""
Drone Companion|Drohnenbegleiter|summon:scout_drone
Circuit Pulse|Kreislaufimpuls|mark:shocked
Component Reserve|Komponentenreserve|reload
Auxiliary Shield|Hilfsschild|guard_ally
System Intuition|Systemintuition|pass_status
Overclock Loop|Übertaktungsschleife|overclock
Guardian Construct|Wächterkonstrukt|summon:guardian_construct
Feedback Pulse|Rückkopplungsimpuls|secondary_dot:shaken
Team Diagnostic|Teamdiagnose|teamfocus
Repaired Circuit|Reparierter Kreislauf|repair
Technical Resilience|Technische Widerstandskraft|pass_resist
Signal Dispersal|Signalstreuung|area_control:jammed
Scrap Field|Schrottfeld|area_dot:shocked
Protective Calibration|Schutzkalibrierung|field_seal
Redundant Systems|Redundante Systeme|opening
Fleet Synchronization|Flottensynchronisierung|team_ap
Autonomous Relay|Autonomes Relais|shield_summon:guardian_construct
Continuum Surge|Kontinuumsimpuls|area_ultimate""",
'combat_medic':"""
Emergency Treatment|Notversorgung|heal
Clean Recovery|Saubere Erholung|clean_heal
Field Aid|Feldhilfe|hot
Medical Reserve|Medizinreserve|reload
Compassionate Resolve|Mitfühlender Wille|pass_heal
Protective Care|Schützende Pflege|heal_shield
Recovery Volunteer|Genesungshelfer|summon:field_support
Stabilize|Stabilisieren|cleanse
Field Shelter|Feldzuflucht|guard_ally
Biological Insight|Biologisches Verständnis|mark:infected
Resilient Hands|Widerstandsfähige Hände|pass_resist
Group Triage|Gruppenversorgung|groupheal
Safe Rest|Sichere Ruhe|teamcleanse
Protective Network|Schutznetz|field_seal
Restorative Practice|Genesungspraxis|pass_roundheal
Hope Returns|Hoffnung kehrt zurück|heal_deep
Return to Duty|Rückkehr zum Dienst|revive
Lantern Haven|Laternenzuflucht|sanctuary""",
'chemist':"""
Toxic Exposure|Toxinbelastung|dot:poisoned
Reactive Sample|Reaktive Probe|secondary_dot:contaminated
Sealed Suit|Abgedichteter Anzug|resist
Measured Reserve|Abgemessene Reserve|reload
Patient Research|Geduldige Forschung|pass_status
Unstable Residue|Instabiler Rückstand|mark:corroded
Containment|Eindämmung|field_seal
Cleanse Residue|Rückstände reinigen|clean_heal
Sample Disturbance|Probenstörung|control:contaminated
Lab Adaptation|Laboranpassung|adapt
Corrosive Echo|Korrosives Echo|combo:corroded
Protective Knowledge|Schutzwissen|pass_resist
Abstract Caution|Abstrakte Vorsicht|teamward
Biological Pressure|Biologischer Druck|area_dot:poisoned
Lab Focus|Laborfokus|purge_focus
Closed Environment|Geschlossene Umgebung|area_debuff:contaminated
Residue Cascade|Rückstandskaskade|area_combo:poisoned
Sealed Haven|Abgedichtete Zuflucht|sanctuary""",
'mutant_brawler':"""
Mutant Frenzy|Mutantenraserei|hurt
Massive Frame|Massiger Körper|guard_hit
Organic Armor|Organische Panzerung|fortify
Adaptive Mutation|Adaptive Mutation|mutate
Dense Skeleton|Dichtes Skelett|opening
Bonebound Pressure|Knochengebundener Druck|pierce
Heavy Mutation|Schwere Mutation|control:fractured
Cellular Recovery|Zellregeneration|pass_roundheal
Feral Roar|Wilder Ruf|area_debuff:feared
Altered Counter|Mutierte Erwiderung|counter_buff
Fractured Ground|Zerrütteter Boden|area_control:slowed
Living Resolve|Lebenswille|pass_counter
Adapt to Pressure|Druckanpassung|adapt
Mutated Endurance|Mutierte Ausdauer|pass_survive
Rage Echo|Zornesecho|dual
Overgrown Assault|Überwucherter Angriff|combo:fractured
Evolution's Stand|Stellung der Evolution|last_stand
Colossus Surge|Kolossanstieg|area_ultimate""",
'biohazard_specialist':"""
Radiation Burst|Strahlungsimpuls|dot:irradiated
Biofilm Trace|Biofilmspur|secondary_dot:spore_infection
Protective Filter|Schutzfilter|adapt
Sealed Field|Abgedichtetes Feld|field_seal
Exposure Readiness|Belastungsbereitschaft|pass_resist
Spore Cloud|Sporenwolke|area_dot:spore_infection
Contamination Mark|Kontaminationsmarke|mark:contaminated
Living Symbiote|Lebender Symbiont|summon:spore_symbiote
Controlled Recovery|Kontrollierte Erholung|clean_heal
Hazard Analysis|Gefahrenanalyse|pass_status
Radiation Echo|Strahlungsecho|combo:irradiated
Sealed Shelter|Abgedichtete Zuflucht|teamward
Resistance Reserve|Resistenzreserve|reload
Adaptive Cycle|Anpassungszyklus|mutate
Hazard Containment|Gefahreneindämmung|area_control:infected
Barrier Renewal|Barriereerneuerung|teamcleanse
Biological Cascade|Biologische Kaskade|area_combo:spore_infection
Refuge in Exposure|Zuflucht in Belastung|sanctuary""",
'saboteur':"""
Rust Signal|Rostsignal|mark:corroded
Interference|Störung|secondary_dot:jammed
Quiet Passage|Stiller Durchgang|self_evasion
Disruption Reserve|Störreserve|focus
Silent Intuition|Stille Intuition|pass_status
Broken Link|Gebrochene Verbindung|power_disrupt:suppressed
System Drain|Systementzug|drain:charge
Dispersal|Zerstreuung|area_debuff:jammed
Hidden Circuit|Verborgener Kreislauf|steal:charge
Quiet Focus|Stiller Fokus|purge_focus
Quiet Resistance|Stiller Widerstand|pass_evasion
Rusted Pattern|Rostiges Muster|dot_combo:corroded
Feedback Echo|Rückkopplungsecho|area_control:shocked
Disrupting Pulse|Störimpuls|hard_control:silenced
Undetected|Unentdeckt|heal_cloak
Corrosion Surge|Korrosionsschub|combo:corroded
Collapse Signal|Kollapssignal|burst
Network Blackout|Netzausfall|area_combo:jammed""",
'tech_hunter':"""
Recovered Signal|Geborgenes Signal|mark:marked
Arc Trace|Lichtbogenspur|dot:shocked
Power Relic|Kraftrelikt|reload
Diagnostic Guard|Diagnosewache|guard_hit
Archive Instinct|Archivinstinkt|pass_accuracy
Relic Echo|Reliktecho|secondary
Systems Drain|Systementzug|drain:charge
Rusted Diagnostic|Rostige Diagnose|power_disrupt:jammed
Renewed Circuit|Erneuerter Kreislauf|overclock
Unseen Archive|Ungesehenes Archiv|self_evasion
Technological Resilience|Technische Widerstandskraft|pass_resist
Arc Resonance|Lichtbogenresonanz|combo:shocked
Recovered Precision|Geborgene Präzision|pass_crit_damage
Flickering Signal|Flackerndes Signal|random:overheated
Relic Barrier|Reliktbarriere|guard_ally
Hunter's Relay|Jägerrelais|teamfocus
Forgotten Reactor|Vergessener Reaktor|thermal_rush
Archive Tempest|Archivsturm|area_ultimate""",
'outrider':"""
Road Rally|Straßenrallye|teamfocus
Momentum Strike|Schwungstoß|precision
Trail Guard|Pfadwache|guard_ally
Route Reserve|Routenreserve|reload
Boundless Road|Grenzenlose Straße|pass_initiative
Weather Watch|Wetterwache|mark:dust_blind
Riding Rhythm|Reitrhythmus|self_evasion
Reclaimed Route|Wiedergewonnene Route|secondary
Supply Escort|Vorratseskorte|gift:command
Roadside Care|Straßenrandpflege|heal_shield
Dustpath Resolve|Staubpfadwille|pass_resist
Street Echo|Straßenecho|random:slowed
Forward Signal|Vorwärtssignal|teamfocus_haste
Safe Convoy|Sicherer Konvoi|teamguard
Outrider's Instinct|Vorhutinstinkt|pass_evasion
Route Coordination|Routenkoordination|team_ap
Unbroken Journey|Ungebrochene Reise|secondary_combo:marked
Road to Shelter|Straße zur Zuflucht|sanctuary""",
'beast_handler':"""
Trail Companion|Pfadgefährte|summon:trail_companion
Wild Signal|Wildes Signal|mark:rooted
Companion Reserve|Gefährtenreserve|reload
Calm the Pack|Rudel beruhigen|guard_ally
Animal Rapport|Tierverständnis|pass_team
Feral Companion|Wilder Gefährte|summon:feral_companion
Shared Recovery|Gemeinsame Genesung|hot
Wild Pressure|Wilder Druck|secondary_dot:bleeding
Pack Warning|Rudelwarnung|area_debuff:feared
Mutual Protection|Gegenseitiger Schutz|resist
Wilderness Instinct|Wildnisinstinkt|pass_evasion
Adapted Bond|Angepasste Bindung|adapt
Pack Echo|Rudelecho|combo:rooted
Trail Signal|Pfadsignal|teamfocus_haste
Companion Tenacity|Gefährtenzähigkeit|pass_counter
Safe Den|Sicherer Bau|teamregen
Pack Guardian|Rudelwächter|shield_summon:feral_companion
Wild Horizon|Wilder Horizont|area_ultimate""",
'survivalist':"""
Shelter Instinct|Zufluchtsinstinkt|fortify
Water Reserve|Wasserreserve|reload
Enduring Step|Ausdauernder Schritt|guard_hit
Recovery Cycle|Erholungszyklus|hot
Unyielding Body|Unbeugsamer Körper|pass_roundheal
Harsh Adaptation|Harte Anpassung|adapt
Last Reserve|Letzte Vorräte|heal_shield
Weathered Armor|Verwitterte Panzerung|opening
Hard Terrain|Hartes Gelände|control:exhausted
Hidden Spring|Verborgene Quelle|clean_heal
Resist the Dust|Dem Staub widerstehen|pass_resist
Survival Wisdom|Überlebenswissen|teamward
Quiet Rest|Stille Ruhe|heal_cloak
Sealed Refuge|Abgedichtete Zuflucht|field_seal
Patient Endurance|Geduldige Ausdauer|pass_survive
Community Recovery|Gemeinschaftserholung|teamregen
Defy the Wastes|Dem Ödland trotzen|last_stand
Lasting Haven|Dauerhafte Zuflucht|sanctuary""",
'field_commander':"""
Survivor's Rally|Sammelruf der Überlebenden|teamfocus
Watch Coordination|Wachtkoordination|mark:marked
Reserve Orders|Reservebefehle|reload
Protect the Line|Linie schützen|teamguard
Command Presence|Führungspräsenz|pass_team
Morale Reserve|Moralreserve|gift:command
Forward Command|Vorwärtsführung|teamfocus_haste
Defensive Accord|Defensives Abkommen|teamshield
Reinforced Cohesion|Verstärkter Zusammenhalt|pass_resist
Order and Resolve|Ordnung und Wille|team_ap
Recovery Signal|Erholungssignal|teamcleanse
Disrupt Momentum|Schwung stören|area_debuff:suppressed
Fearless Counsel|Furchtloser Rat|teamward
Leadership Practice|Führungspraxis|pass_initiative
Hold the Community|Gemeinschaft halten|guard_ally
Rallying Hope|Sammelnde Hoffnung|teamregen
Unbroken Front|Ungebrochene Front|area_ultimate
Tomorrow's Shelter|Zuflucht von morgen|sanctuary"""}
# No generic templates are merely duplicated across classes: a class signature
# adds a genuinely different secondary effect where the core recipes coincide.
class_abilities={};signature_map={}
for ci,c in enumerate(CLASS):
 cl,_,_,_,_,_,typ,typ2,res,*_=c
 course=[l.split('|') for l in COURSES[cl].strip().splitlines()]
 assert len(course)==18,(cl,len(course))
 acts=[]
 for idx,(name,ger,code) in enumerate(course):
  a=skill(cl,typ,typ2,res.split(),idx,name,ger,code,ci);ability_defs.append(a);acts.append(a)
 class_abilities[cl]=acts;signature_map[cl]=acts[14]['id']
for idx,(id,n,g,*_) in enumerate(SPEC):
 label=tr(n+' Inheritance',g+'-Erbe');typ=SPEC[idx][5][0]
 e=[pmod(stats[idx],.032),eff('passive_type',.038,type=typ)]
 pairs=[effect_descriptions(v) for v in e]
 ability_defs.append(dict(id='ah_lineage_'+id,name=label,description=tr(label+' — '+'; '.join(x[0] for x in pairs),g+'-Erbe — '+'; '.join(x[1] for x in pairs)),category='passive',ability_type='passive',target='self',rank=1,level=1,ap=0,cooldown=0,max_level=5,accuracy=1,critical=False,effects=e,tags=[typ,'lineage'],weight=.85,icon='passive',animation=typ,icon_prompt='Centered worn lineal symbol, '+profiles[id]['portrait_hint']+', neutral gray.',species=[id]))
for i,(id,n,g,desc,dg,co,sy,stat,*_) in enumerate(GOV):
 label=tr(n+' Accord',g+'-Abkommen');e=[pmod(stat,.037),eff('opening_shield',.035),eff('passive_type',.023,type=dmg[i])]
 pairs=[effect_descriptions(v) for v in e]
 ability_defs.append(dict(id='ah_power_'+id,name=label,description=tr(label+' — '+'; '.join(x[0] for x in pairs),g+'-Abkommen — '+'; '.join(x[1] for x in pairs)),category='passive',ability_type='passive',target='self',rank=2,level=20,ap=0,cooldown=0,max_level=5,accuracy=1,critical=False,effects=e,tags=['political','support'],weight=.8,icon='passive',animation='physical',icon_prompt='One original centered worn faction crest: '+sy+', medium gray',groups={'affiliation':[id]}))
sig_buffs=['last_stand','lucky_momentum','enraged','focused','haste','counterattack','fortified','guarded','repaired','overclocked','regenerating','field_seal','mutated','adapted','cloaked','warded','rallying_cry','empowered','blessed','inspired']
def sig(a):return json.dumps([a['target'],a['effects']],sort_keys=True)
seen={}
for a in ability_defs:
 s=sig(a)
 if s in seen:
  cl=(a.get('classes') or [None])[0];ci=CIDS.index(cl) if cl else 0
  typ,typ2,res=CLASS[ci][6:9]
  if a['category']=='passive':choices=[eff('passive_type',.035,type=typ2),pmod(stats[ci%len(stats)],.023),eff('passive_type',.025,type=typ),eff('opening_shield',.034),pmod('initiative',.023)]
  elif a['target'] in ['self','ally','all_allies','random_allies']:choices=[st(sig_buffs[ci],2,1),eff('resource',1,resource=res.split()[0]),st(sig_buffs[(ci+3)%20],2,1),eff('shield',.035),eff('cleanse',1)]
  else:choices=[st(STATUS_BY_TYPE[typ2],2,.48),st('exposed',1,.56),st('shaken',1,.52),eff('resource',1,resource=res.split()[0],to='self')]
  for ch in choices:
   if ch in a['effects'] or ch.get('status') and any(v.get('status')==ch['status'] for v in a['effects']):continue
   p={**a,'effects':a['effects']+[ch]}
   if sig(p) not in seen:a['effects']=p['effects'];break
  else:raise ValueError(('duplicate',a['id']))
  if not all(x['op'] in ('damage','status','heal','shield','cleanse','dispel') for x in a['effects']):a.pop('copyable',None)
  pairs=[effect_descriptions(e) for e in a['effects']];en=a['name'];ger=de[en]
  a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
  a['icon_prompt']=en+', centered worn industrial badge, '+('; '.join(x[0] for x in pairs))+', neutral medium gray, no text'
 seen[sig(a)]=a['id']
assert len(ability_defs)==380==len({sig(a) for a in ability_defs})==len({a['id'] for a in ability_defs})
out('content/abilities.json',ability_defs)
# Combined effects: all reactions have an explicit partner readied status and
# per-turn usage cap; no recursive follow-ups.
combos=[]
for i,(name,ger,status,typ,bonus,extra) in enumerate([
('Conductive Ruins','Leitende Ruinen','wet','electrical',.15,'shocked'),
('Cracked Protection','Gebrochener Schutz','corroded','piercing',.18,'exposed'),
('Vulnerable Structure','Verletzliche Struktur','fractured','blunt',.15,'weakened'),
('Spore Reaction','Sporenreaktion','spore_infection','chemical',.14,'contaminated'),
('Biological Strain','Biologische Belastung','infected','toxic',.14,'poisoned'),
('Thermal Feedback','Thermische Rückkopplung','overheated','electrical',.14,'jammed'),
('Marked Pressure','Markierter Druck','marked','ballistic',.16,'suppressed'),
('Radiant Stress','Strahlenbelastung','irradiated','biological',.14,'exhausted')]):
 combos.append(dict(id='ah_combo_'+str(i),name=tr(name,ger),required_statuses=[status],damage_types=[typ],require_partner=True,bonus_damage=bonus,effects=[{'op':'status','status':extra,'duration':1,'chance':.72}],consume_statuses=[status],cooldown=2,max_per_turn=1))
out('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Standard Strike','Standardhieb'),'disarm_types':['ballistic','physical','slashing','piercing','blunt','explosive'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':12,'damage_per_round':.045,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2})
# Trait mutations are generated only on recruitment or voluntary progression,
# never inflicted permanently by ordinary hazards or combat.
MUTATIONS=[
('reinforced_skeleton','Reinforced Skeleton','Verstärktes Skelett','positive',{'defense':.035,'resistance:blunt':.065},['mutants','radborn','bioengineered']),
('accelerated_regeneration','Accelerated Regeneration','Beschleunigte Regeneration','positive',{'hp':.03,'healing_received':.045},['radborn','mutants','feral_strains','bioengineered','sporebound']),
('enhanced_vision','Enhanced Vision','Verbesserte Sicht','positive',{'accuracy':.025,'attribute:perception':.03},['humans','radborn','mutants','feral_strains','bioengineered','augmented','sporebound']),
('bioluminescent_skin','Bioluminescent Skin','Biolumineszente Haut','mixed',{'status_accuracy':.025,'evasion':-.018},['radborn','mutants','bioengineered','sporebound']),
('adaptive_skin','Adaptive Skin','Adaptive Haut','positive',{'resistance:chemical':.065,'resistance:corrosive':.045},['radborn','mutants','bioengineered','feral_strains','sporebound']),
('radiation_resistance','Radiation Resistance','Strahlenresistenz','positive',{'resistance:radiation':.10},['radborn','mutants','bioengineered','sporebound']),
('enhanced_metabolism','Enhanced Metabolism','Verbesserter Stoffwechsel','mixed',{'resource_regen':.06,'resistance:toxic':-.035},['radborn','mutants','feral_strains','bioengineered']),
('hyperreflexes','Hyperreflexes','Hyperreflexe','positive',{'initiative':.04,'evasion':.02},['humans','radborn','mutants','feral_strains','bioengineered','augmented','sporebound']),
('organic_armor','Organic Armor','Organische Panzerung','positive',{'defense':.04,'resistance:piercing':.07},['radborn','mutants','feral_strains','bioengineered','sporebound']),
('toxin_resistance','Toxin Resistance','Toxinresistenz','positive',{'resistance:toxic':.10,'status_resistance':.018},['radborn','mutants','feral_strains','bioengineered','sporebound']),
('photosensitivity','Photosensitivity','Lichtempfindlichkeit','negative',{'accuracy':-.025,'initiative':-.025},['radborn','mutants','feral_strains','bioengineered','sporebound']),
('unstable_cellular_structure','Unstable Cellular Structure','Instabile Zellstruktur','negative',{'hp':-.04,'resistance:chemical':-.06},['radborn','mutants','bioengineered','sporebound']),
('increased_metabolic_demand','Increased Metabolic Demand','Erhöhter Stoffwechselbedarf','mixed',{'attack':.03,'resource_regen':-.06},['radborn','mutants','feral_strains','bioengineered','sporebound']),
('fragile_tissue','Fragile Tissue','Fragiles Gewebe','negative',{'defense':-.035,'resistance:slashing':-.055},['radborn','mutants','feral_strains','bioengineered','sporebound']),
('heat_dispersion','Heat Dispersion','Wärmeableitung','positive',{'resistance:fire':.075,'resistance:electrical':.04},['augmented','synthetics']),
('irregular_interfaces','Irregular Interfaces','Unregelmäßige Schnittstellen','mixed',{'resistance:toxic':.06,'resistance:electrical':-.04},['augmented','synthetics']),
('route_memory','Route Memory','Wegerinnerung','positive',{'expedition_reward':.045,'attribute:perception':.02},[]),
('community_resolve','Community Resolve','Gemeinschaftswille','positive',{'team_support':.025,'status_resistance':.018},[])]
traits=[]
for id,n,g,kind,e,species in MUTATIONS:
 ds=tr(n+' — inherent individual adaptation identified on recruitment; active effects are shown in the dossier. No routine combat imposes permanent mutation.',g+' – individuelle, bei der Rekrutierung erkannte Anpassung. Aktive Effekte stehen in der Akte; gewöhnliche Kämpfe erzwingen keine dauerhafte Mutation.')
 # Existing individualization validator supports only bounded registered effects.
 if 'healing_received' in e:e={**e};e.pop('healing_received');e['resource_regen']=.045
 traits.append(dict(id='ah_'+id,name=tr(n,g),name_de=g,description=ds,description_de=de[ds],kind=kind,weight=1,classes=[],species=species,subtypes=[],factions=[],excludes=[],groups={},effects=e))
out('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
def talent_effect(stat,amount,mode=None,label=None):
 if mode is None:mode='relative' if stat in ['hp','attack','defense','initiative','healing_power','shield_power'] else 'add'
 if label is None:label=tr(translabel(stat),stats_de.get(stat,translabel(stat)))
 return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[];paths=[]
STAGES=copy.deepcopy(orig('content/awakening.json')['stages'])
for stg,n,g,ds,dg in zip(STAGES,['Latent Potential','Adaptation','Refinement','Resilience','Veteran Mastery'],['Latentes Potenzial','Anpassung','Verfeinerung','Widerstandskraft','Veteranenmeisterschaft'],['Individual potential at recruitment.','Voluntarily choose an adaptation using normal talent points.','Refine a chosen skill.','Develop a bounded resistance.','Master the chosen discipline.'],['Individuelles Potenzial bei Rekrutierung.','Wähle freiwillig eine Anpassung mit normalen Talentpunkten.','Verfeinere eine gewählte Fähigkeit.','Entwickle eine begrenzte Resistenz.','Meistere die gewählte Disziplin.']):
 stg.update(name=n,name_de=g,description=ds,description_de=dg)
PATH_NAMES=[
 [('Lasting Shelter','Dauerhafte Zuflucht','defense'),('Reclaimed Resolve','Wiedergewonnener Wille','attack')],
 [('Salvage Sense','Bergungsgespür','accuracy'),('Supply Steward','Vorratsverwalter','shield_power')],
 [('Ash Frenzy','Ascheraserei','attack'),('Scarred Survivor','Vernarbter Überlebender','hp')],
 [('Horizon Watch','Horizontwache','crit'),('Trail Warden','Pfadwächter','initiative')],
 [('Quiet Pathfinder','Stiller Pfadfinder','initiative'),('Watchful Guide','Wachsamer Führer','status_accuracy')],
 [('Rapid Echo','Schnelles Echo','crit'),('Steady Focus','Steter Fokus','accuracy')],
 [('Impact Discipline','Aufpralldisziplin','attack'),('Scrap Fortress','Schrottfestung','defense')],
 [('Steel Refuge','Stahlzuflucht','defense'),('Protective Resolve','Schutzwille','shield_power')],
 [('Restore Integrity','Integrität wiederherstellen','healing_power'),('Resilient Systems','Widerstandsfähige Systeme','status_resistance')],
 [('Companion Network','Begleiternetz','status_accuracy'),('Construct Guard','Konstruktwache','shield_power')],
 [('Lantern Care','Laternenpflege','healing_power'),('Field Resilience','Feldwiderstandskraft','status_resistance')],
 [('Containment Research','Eindämmungsforschung','status_accuracy'),('Sealed Support','Abgedichtete Unterstützung','healing_power')],
 [('Reinforced Skeleton','Verstärktes Skelett','defense'),('Organic Frenzy','Organische Raserei','attack')],
 [('Adaptive Skin','Adaptive Haut','status_resistance'),('Spore Resilience','Sporenwiderstandskraft','status_accuracy')],
 [('Silent Network','Stilles Netzwerk','evasion'),('Feedback Control','Rückkopplungskontrolle','status_accuracy')],
 [('Relic Focus','Reliktfokus','crit'),('Technical Ward','Technikschutz','status_resistance')],
 [('Long Road','Langer Weg','initiative'),('Convoy Guard','Konvoiwache','shield_power')],
 [('Companion Bond','Gefährtenbindung','status_resistance'),('Wild Adaptation','Wilde Anpassung','attack')],
 [('Accelerated Recovery','Beschleunigte Erholung','healing_power'),('Weathered Shelter','Verwitterte Zuflucht','defense')],
 [('Community Leadership','Gemeinschaftsführung','initiative'),('Unbroken Cohesion','Ungebrochener Zusammenhalt','shield_power')]]
for ci,c in enumerate(CLASS):
 id,n,g,role,other,attrs,typ,typ2,res,*_=c
 tid='ah_tree_'+id;title=tr(n+' Specialization',g+'-Spezialisierung')
 root=dict(id=tid+'_basis',name=tr(n+' Foundation',g+'-Grundlage'),description=tr('A foundation for four survival disciplines.','Grundlage für vier Überlebensdisziplinen.'),position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt='Centered worn compass foundation icon, medium gray')
 nodes=[root]
 for j,(label,ger,stat) in enumerate(PATH_NAMES[ci]+[('Environmental Resolve','Umweltwiderstand','status_resistance'),('Reserve Discipline','Reservedisziplin','initiative')]):
  x=110+j*245;pid=tid+'_p'+str(j);nm=tr(n+' '+label,g+' '+ger)
  nodes.append(dict(id=pid,name=nm,description=tr('Develop '+label.lower()+' through bounded bonuses.','Entwickle '+ger+' durch begrenzte Boni.'),position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root['id'],'ranks':1}],effects=[talent_effect(stat,.018)],icon_prompt=nm+', centered reclaimed enamel talent glyph on gray'))
  extras=([talent_effect('damage_bonus:'+typ,.065)] if j==0 else [talent_effect('opening_shield',.055)] if j==1 else [talent_effect('damage_resistance:'+typ2,.045)] if j==2 else [talent_effect('resource_regen:'+res.split()[0],1),talent_effect('resource_max:'+res.split()[1],1)])
  nodes.append(dict(id=pid+'_mastery',name=tr(nm+' Mastery',g+' '+ger+'-Meisterschaft'),description=tr('An exclusive trained specialization.','Eine exklusive trainierte Spezialisierung.'),position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.025),*extras],exclusive_group=tid+'_exclusive',icon_prompt='Original centered weathered mastery emblem on gray'))
 TREES.append(dict(id=tid,name=title,description=tr(title+': choose one of four masteries.',g+'-Spezialisierung: wähle eine von vier Meisterschaften.'),classes=[id],groups=[],cap=14,nodes=nodes,icon_prompt=title+', centered reclaimed steel crest',background_prompt='Dark weathered concrete planning wall with faded route grid and subtle brass corner marks'))
 # Awakening reuses existing class graph and points. No permanent debuff or
 # separate mutation currency, early and late compatible skills are actual.
 aid='aw_'+id;aw_nodes=[]
 for j,(label,ger,stat) in enumerate(PATH_NAMES[ci]):
  pid=f'{id}_adaptation_{j}';root_ability=next(a for a in class_abilities[id][8+j:]+class_abilities[id][:8+j] if a['category']!='passive' and a['rank']<=2 and a['level']<=30)
  capstone=class_abilities[id][16+j]
  milestones={};prev=None
  for k,stage in enumerate(STAGES[1:]):
   sn=stage['id'];nid='aw_'+pid+'_'+sn;nm=tr(label+': '+stage['name'],ger+': '+stage['name_de'])
   if k==0:es=[talent_effect(stat,.025),talent_effect('unlock_ability:'+root_ability['id'],1,'add',root_ability['name'])];desc='Voluntary adaptation unlocks '+root_ability['name']+'.';dg='Freiwillige Anpassung schaltet '+de[root_ability['name']]+ ' frei.'
   elif k==1:es=[talent_effect('hp',.025),talent_effect('ability_level:'+root_ability['id'],1,'add',root_ability['name'])];desc='Refines the selected skill.';dg='Verfeinert die gewählte Fähigkeit.'
   elif k==2:es=[talent_effect('damage_resistance:'+typ2,.035,'fraction'),talent_effect(stat,.025)];desc='Develop a bounded resistance without losing vulnerabilities.';dg='Entwickle begrenzte Resistenz, ohne Schwächen zu verlieren.'
   else:es=[talent_effect('hp',.025),talent_effect('unlock_ability:'+capstone['id'],1,'add',capstone['name'])];desc='Unlock compatible capstone '+capstone['name']+'.';dg='Schaltet kompatible Abschlussfähigkeit '+de[capstone['name']]+' frei.'
   node=dict(id=nid,name=nm,name_de=de[nm],description=tr(desc,dg),description_de=dg,cap=1,cost=1,tier=k+1,rank=stage['rank'],level=stage['level'],classes=[id],requires=[{'id':prev,'ranks':1}] if prev else [],effects=es,position={'x':90+j*236,'y':60+k*170})
   if not prev:node['exclusive_group']='awakening_choice_'+id
   aw_nodes.append(node);milestones[sn]=nid;prev=nid
  paths.append(dict(id=pid,class_id=id,tree_id=aid,name=tr(label,ger),name_de=ger,description=tr('Develop '+label.lower()+' through voluntary skill and resilience milestones.','Entwickle '+ger+' über freiwillige Fähigkeits- und Widerstandsschritte.'),description_de=de['Develop '+label.lower()+' through voluntary skill and resilience milestones.'],milestones=milestones))
 TREES.append(dict(id=aid,name=tr(n+' Adaptation',g+'-Anpassung'),name_de=g+'-Anpassung',classes=[id],cap=4,nodes=aw_nodes))
for i,(id,n,g,*_) in enumerate(SPEC):
 tid='ah_heritage_'+id;strong=SPEC[i][5][0];title=tr(n+' Heritage',g+'-Erbe')
 root=dict(id=tid+'_origin',name=tr(n+' Adaptation',g+'-Anpassung'),description=tr('Inherent lineage adaptation independent of affiliation.','Angeborene Anpassung unabhängig von der Fraktion.'),position={'x':320,'y':45},cap=2,cost=1,rank=1,level=1,requires=[],effects=[talent_effect('damage_resistance:'+strong,.035)],icon_prompt='Centered lineage emblem representing '+n)
 node=dict(id=tid+'_resilience',name=tr(n+' Resilience',g+'-Widerstandskraft'),description=tr('Bounded innate resistance.','Begrenzte angeborene Widerstandskraft.'),position={'x':320,'y':220},cap=3,cost=1,rank=1,level=8,requires=[{'id':root['id'],'ranks':1}],effects=[talent_effect('status_resistance',.018)])
 TREES.append(dict(id=tid,name=title,description=tr(title+' conveys lineage-specific development.',g+'-Erbe beschreibt abstammungsspezifische Entwicklung.'),classes=[],groups=[id],cap=7,nodes=[root,node],icon_prompt=n+' centered original lineage emblem',background_prompt='Faint worn chalk grid showing abstract lineage icon, dark olive gray'))
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES})
out('content/awakening.json',{'enabled':True,'stages':STAGES,'paths':paths})
chron=orig('content/chronicle.json');chron['events']=[e for e in chron['events'] if e!='costume_unlocked'];out('content/chronicle.json',chron)
# Explicit archetypes, species morphology, and world facts; separate style profile
# allows any editable local Flux style without changing content.
prompts={
'character_portrait':'$supernatural. $subject. $traits. Profession: $archetype. A single adult in the original post-collapse world Ashes of Humanity. Faithfully show exact selected biological or mechanical anatomy, visible mutations or fungal structures and individual morphology. Distinct weathered practical reclaimed clothing; mechanical bodies remain mechanical, nonhuman faces naturally nonhuman. Grounded post-collapse atmosphere, readable silhouette and unobstructed face; no existing franchise likeness, no lettering or graphic injury.',
'identity_context':'Biological species: $group_name ($group_label); origin location: $origin. $traits. Origin history and political affiliation do not replace ancestry or determine personality. Each unusual biological morphology, synthetic or fungal body must be explicitly visible.',
'biography_system':'Write original fictional lore for Ashes of Humanity, an independent post-collapse world of communities rebuilding roads, settlements, knowledge and livelihoods. Preserve assigned first_name, last_name and assigned_alias exactly. Preserve the supplied species, origin, subtype, anatomy, class, affiliation, personal traits and mechanical facts. Never equate species or faction with morality. Artificial beings need not have an organic childhood. Describe a distinctive formative event, prior occupation or commissioning history, relationships, weakness, personal motivation and future goals in concise original lore. Do not assign new statistics, skills, powers or items beyond supplied facts. No magic, existing franchise characters or real-world technical harm instructions. Return exactly one complete JSON object containing first_name, last_name, alias, description, personality, biography (2-4 sentences), motivation, quote, specialization_tags (array of short strings). No markdown.',
'biography_user':'Ashes of Humanity: write one unique mature fictional survivor in $language. Preserve exact assigned name, alias, species, visible morphology, class, origin, affiliation and supplied traits. Give distinctive original life history and practical motivation. Detailed character facts: $facts',
'local_bio':{'description':'A $species $archetype from $origin, one of the $faction.','biography':'$name established a place in the changing communities of $origin and cultivates the discipline of the $archetype. Their $subtype identity shaped an individual perspective; now they must decide what responsibility means in a world recovering from collapse.','motivation':'$motivation.','quote':'Nothing rebuilds itself. We make the next day together.'},
'avatar_default':'An original mature wasteland settlement coordinator in practical patched utility clothing in a reclaimed operations room.',
'profile_portrait':'WORLDBOUND PROFILE AVATAR. Square centered profile-safe image of $subject. Original reclaimed settlement with faded concrete, earthy light, no lettering.',
'item_portrait':'WORLDBOUND GEAR ITEM. One unique fictional post-collapse inventory object: $name. $visual. Slot $slot; rarity $rarity. $category_prompt. Entire single object precisely centered horizontally and vertically with 12% empty space from each edge. Longest dimension 70–75%, no cropping. Neutral medium gray #808080 studio background, no lettering, diagrams or other objects.',
'item_system':'Write original Ashes of Humanity fictional item flavor text. Describe supplied object itself, its appearance, material, provenance or reputation in 2-3 concise sentences. Preserve exact assigned name, category and visual definition. No invented combat stats, effects, real-world technical instructions or new mechanics. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested flavor text, personality Inanimate, biography Fictional item, motivation None, quote empty string, specialization_tags empty array.',
'item_user':'WORLDBOUND_GEAR_DESCRIPTION. In $language write 2-3 sentences of original Ashes of Humanity lore in description. Retain exact name, category and visual traits; no invented stats, powers, effects or procedures. Item: $facts',
'relationship_system':'Write a short fictional shared history of two original Ashes of Humanity survivors. Respect their assigned civil names and aliases, biological species, actual anatomy, subtypes, classes, origin, independent political affiliation and relationship type. Species and affiliation do not determine morality or outcomes. Do not invent gameplay events, abilities or statistics. Return one complete JSON object with first_name Shared, last_name History, alias empty string, description (2-4 sentences), personality Fictional relationship, biography Fictional shared history, motivation Develop their story, quote empty string, specialization_tags empty array.',
'relationship_user':'WORLDBOUND_RELATIONSHIP_STORY. Original Ashes of Humanity shared history in $language. Retain both names, species, origins and relationship exactly. Context: $facts',
'icon':'WORLDBOUND ASSET ICON. A single bold original worn enamel wasteland $category emblem representing $label. $description. Clearly recognizable centered silhouette with full margin, medium gray background, no lettering, no other props.',
'reward_background':'WORLDBOUND LOCATION BACKGROUND. Wide 16:9 post-collapse reclaimed environment for $label. $description. Weathered concrete, worn ochre and charcoal tones, quiet open foreground for interface text. No portraits, people, lettering or watermark.',
'location_background':'WORLDBOUND LOCATION BACKGROUND. Wide panoramic original post-collapse scene for $label. Location: $scene. Atmosphere: $description. Distinct abandoned district, industry, overgrown ruins, research complex or settlement; uncluttered central/lower foreground for combat interface, no people, no readable lettering.',
'enemy_prefix':'WORLDBOUND ENEMY PORTRAIT. $portrait. Keep every explicitly stated mutant, animal-like, mechanical, fungal or organic feature visible. Original practical clothing adapted to chosen anatomy.',
'enemy_fallback':'WORLDBOUND ENEMY PORTRAIT. Original mature post-collapse opponent $name, $archetype. Respect supplied category and characteristic anatomy, individual weathered clothing adapted to actual body, balanced square portrait showing actual silhouette, no lettering.',
'boss_portrait':'WORLDBOUND BOSS PORTRAIT. Original formidable post-collapse adversary $label. $hint. Profession: $archetype. $description. Faithfully show precisely described anatomy; for large mechanical or biological creatures show the full distinctive articulated or organic silhouette, use appropriate pulled back framing. Dramatic original fictional environment, no lettering or graphic injury.',
'boss_hints':{'default':'distinct original post-collapse adversary with exactly supplied humanoid, nonhuman, mechanical, fungal or mutated anatomy'},
'summon_portrait':'WORLDBOUND SUMMON PORTRAIT. A single original Ashes of Humanity fictional temporary companion $label. $description. Preserve full distinctive shape and material, centered square against atmospheric original wasteland backdrop. No unrelated humans or lettering.',
'asset_lore_system':'Write 2-3 sentences of original fictional Ashes of Humanity setting lore about supplied material, item, technology or temporary companion. Preserve exact label, actual appearance and established description. No invented gameplay stats, effects, recipes, or real-world technical instructions. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested text, personality Inanimate, biography Fictional catalog entry, motivation None, quote empty string, specialization_tags empty array.',
'asset_lore_user':'WORLDBOUND_ASSET_DESCRIPTION. Ashes of Humanity catalog lore in $language. Keep the assigned label and supplied facts; no numerical effects, recipe procedures or gameplay changes. Catalog entry: $facts',
'building_art':'A wide illustration of a single $label in the rebuilt wasteland. $description. Center the specified facility and make its layout readable; no lettering, no interface, no collage.',
'portrait_traits':[k for k in appearance if k not in ['origin','personality','training_background','motivation','faith','magic_affinity','elemental_aura','horns','wings']]}
cat=copy.deepcopy(orig('prompts/prompts.json')['catalog'])
# Replace inherited module-specific illustration descriptors rather than
# retaining superhero motifs. World agent supplies all specific locations.
for k,v in list(cat.items()):
 if isinstance(v,str):cat[k]=v.replace('Ascendant','Ashes of Humanity').replace('superhero','wasteland').replace('superpower','survival').replace('cosmic crystal','salvaged component').replace('arcane setting','reclaimed fitting').replace('futuristic','reclaimed industrial').replace('Awakening Signal','Survivor Mark').replace('modern','post-collapse').replace('luminous','weathered')
 elif k in ['scenes','shop_scenes','reward_headers','mode_art','challenge_art','material_art','shop_art']:cat[k]={}
cat['token_art']={k:[label.replace('Awakening Signal','Survivor Mark').replace('Signal','Mark'),'Single centered weathered steel and brass survivor mark bearing '+str(i+1)+' notches, neutral gray, no text'] for i,(k,(label,_)) in enumerate(orig('prompts/prompts.json')['catalog']['token_art'].items())}
cat['damage_art']={k:[k.title(),'One centered original rusted enamel glyph of '+vis+', medium neutral gray'] for k,_,vis in DAMAGE}
cat['currency_art']={k:[label,'One centered original reclaimed settlement currency or progression emblem: '+label+', worn metallic enamel, neutral medium gray, no lettering.'] for k,(label,_) in orig('prompts/prompts.json')['catalog']['currency_art'].items()}
worlddata=ROOT/'scripts/ashes_world_data'
def maybe(file):
 p=worlddata/file;return json.loads(p.read_text()) if p.is_file() else {}
worldcat=maybe('catalog.json');cat.update(worldcat);cat['faction_description']='One original biological lineage or independent settlement faction insignia of theme $theme, accent $color. $description.';prompts['catalog']=cat
out('prompts/prompts.json',prompts)
worldtheme=maybe('theme.json');shared={}
for sc in worldtheme.get('scenes',{}):
 if (OUT/'assets'/f'{sc}.svg').exists():shared['generic:'+sc]=f'{sc}.svg'
for gid,*_ in GOV:
 for fn in (f'affiliation_{gid}.svg',f'faction_{gid}.svg',f'organization_{gid}.svg'):
  if (OUT/'assets'/fn).exists():shared['group:affiliation:'+gid]=fn;break
out('content/generation.json',{'defaults':{},'workflow_profiles':{},'prompt_prefix':'','prompt_suffix':'','image_formats':{'portrait':'jpeg','item':'jpeg','icon':'jpeg','background':'jpeg'},'artstyle':'realistic-painting','shared_assets':shared})
theme=copy.deepcopy(orig('config/theme.json')['theme'])
def palette(s):
 if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{6,8}',s):return s
 r,g,b=(int(s[i:i+2],16)/255 for i in [1,3,5]);h,l,sat=colorsys.rgb_to_hls(r,g,b)
 if l<.25:r,g,b=colorsys.hls_to_rgb(.14,max(.03,l*.85),min(.45,max(.15,sat*.6)))
 elif .45<h<.78 and sat>.28:r,g,b=colorsys.hls_to_rgb(.10,min(.86,l),min(.55,max(.3,sat)))
 else:return s
 return '#'+''.join(f'{int(max(0,min(1,x))*255):02x}' for x in [r,g,b])+s[7:]
def token_color(k):
 s=k[1:]
 if len(s) in (3,4):s=''.join(x*2 for x in s)
 return palette('#'+s)
theme.update(stylePreset='themed',background='#161816',text='#eee8d8',accent='#d9ad66',secondary='#9eb68c',panel='#252923',border='#6c7054',sidebar='#191c18',header='#24281f',buttonStart='#dbb775',buttonEnd='#969a62',buttonText='#181c15',muted='#c2b9a4',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',colors={k:token_color(k) for k in theme.get('colors',{})},
rarityColors=['#bac3b6','#8cc58e','#73b6ce','#bb8dcc','#e8bf72','#e69583'],vfxPalette={k:[motion,color] for k,motion,color in [('physical','slash','#ded6b9'),('slashing','slash','#e6c6a9'),('piercing','arrow','#e7c888'),('ballistic','arrow','#f3d9ae'),('blunt','sparks','#cfc4af'),('explosive','flame','#e5a060'),('fire','flame','#ee9253'),('electrical','electric','#f2d875'),('radiation','rays','#b9ce7a'),('chemical','toxin','#accfbc'),('biological','toxin','#9cbc7b'),('toxic','toxin','#a4cd77'),('corrosive','sparks','#c9a477'),('healing','heal','#8dcc9a'),('barrier','guard','#9db8a2'),('summon','portal','#c6bd8b')]})
theme.update(worldtheme)
terms=[
('WORLD','ASHES OF HUMANITY','ASHES OF HUMANITY'),('PERSONAL NETWORK // OFFLINE','SETTLEMENT NETWORK // OFFLINE','SIEDLUNGSNETZ // OFFLINE'),('Headquarters','Refuge Command','Zufluchtszentrale'),('YOUR HEADQUARTERS /','YOUR REFUGE /','DEINE ZUFLUCHT /'),('Your city. Your people. Your destiny.','A ruined world. A new beginning.','Eine zerstörte Welt. Ein neuer Anfang.'),('Recruit','Recruit Survivor','Überlebenden anwerben'),('Recruitment','Survivor Recruitment','Überlebendenrekrutierung'),('Recruits','Survivors','Überlebende'),('Roster','Survivor Registry','Überlebendenregister'),('Your recruits','Your survivors','Deine Überlebenden'),('Select recruits','Select survivors','Überlebende wählen'),('Tokens','Survivor Marks','Überlebendenmarken'),('Campaign','Wasteland Chronicles','Ödlandchroniken'),('Training','Field Training','Feldtraining'),('Training arena','Training Ground','Übungsplatz'),
('Factions','Factions','Fraktionen'),('Faction','Species lineage','Spezieslinie'),('Faction reputation','Faction Standing','Fraktionsansehen'),('Faction bonus','Faction cohesion','Fraktionszusammenhalt'),('Faction credits','Faction Credits','Fraktionsmarken'),('Faction shop','Faction Exchange','Fraktionshandel'),('Faction contracts','Faction Contracts','Fraktionsaufträge'),('Compatible factions','Compatible lineages','Kompatible Abstammungen'),('Faction requirement not met','Lineage or affiliation requirement not met','Abstammungs- oder Fraktionsanforderung nicht erfüllt'),('Faction emblems','Lineage emblems','Abstammungssymbole'),('All factions','All lineages','Alle Abstammungen'),('City factions','Wasteland Factions','Ödlandfraktionen'),
('Black Market','Black Road Exchange','Schwarzstraßenhandel'),('Quartermaster','Supply Steward','Vorratsverwalter'),('Dungeons','Hazard Zones','Gefahrenzonen'),('Raids','Wasteland Operations','Ödlandeinsätze'),('Tower','Endless Frontier','Endlose Grenze'),('Endgame Tower','Endless Frontier','Endlose Grenze'),('Contracts','Assignments','Aufträge'),('Expeditions','Supply Routes','Versorgungsrouten'),('Workshop','Workshop','Werkstatt'),('Crafting','Salvage & Crafting','Bergung und Handwerk'),('Achievements','Milestones','Meilensteine'),('Collection','Survivor Archive','Überlebendenarchiv'),('PERSONNEL DOSSIER','SURVIVOR DOSSIER','ÜBERLEBENDENAKTE'),('Supernatural traits','Inherited morphology','Vererbte Morphologie'),('Manifestation','Body Form','Körperform'),('Power Awakening','Adaptation','Anpassung'),('Awakening','Adaptation','Anpassung'),('Traits','Traits & Mutations','Eigenschaften und Mutationen'),('Potential','Potential','Potenzial'),('Crisis Events','Wasteland Crises','Ödlandkrisen'),('Settlement','Refuge','Zuflucht'),('Origin','Origin','Herkunft'),('Affiliation','Affiliation','Fraktion')]
terminology={'en':{k:v for k,v,_ in terms},'de':{k:g for k,_,g in terms}}
for _,en,g in terms:tr(en,g)
out('config/theme.json',{'theme':theme,'terminology':terminology})
de.update(maybe('de.json'))
for en,g in [('Outsider','Außenseiter'),('Contact','Kontakt'),('Affiliate','Partner'),('Trusted','Vertraut'),('Representative','Repräsentant'),('Pillar','Stütze'),('Faction Supply Cache','Fraktionsvorräte'),('Standard Survivor Mark','Standard-Überlebendenmarke')]:tr(en,g)
# Align actual settlement economy and political equipment display.
fd['shop_supplies']['materials']={'scrap':6,'rare_alloys':1,'energy_cells':1}
p=OUT/'content/gear_rules.json'
if p.exists():
 gearsets=json.loads(p.read_text()).get('sets',{})
 for id,r in fd['reputation_factions'].items():
  if r['set_id'] in gearsets:r['set_name']=gearsets[r['set_id']]['name']
out('content/factions.json',fd)
# Localize hazard definitions and settlement names/descriptions in their own
# authored data, preserving all English prompt strings.
hazard_de=ROOT/'scripts/ashes_hazard_data/de.json'
if hazard_de.exists():de.update(json.loads(hazard_de.read_text()))
settlement=json.loads((OUT/'content/settlement.json').read_text())
tr(settlement['name'],'Zuflucht der Überlebenden')
tr(settlement['description'],'Eine kompakte Siedlung. Baue Einrichtungen aus, weise Reservekräfte zu und sammle Vorräte ein. Keine laufenden Kosten, täglichen Pflichten, Hunger- oder Durststrafen und keine Offline-Verluste.')
building_names=['Kommandozentrale','Werkstatt','Krankenstation','Schrottplatz','Wasserstation','Gewächshaus','Kraftwerk','Forschungslabor','Kaserne','Garage','Kommunikationsturm','Lagerhalle','Schutzanlage','Handelsposten']
building_desc=[
'Koordiniert die Erweiterung der Zuflucht. Ausbauten erschließen neue Gebäudestufen und begrenzte Produktionsboni.',
'Restauriert nützliche Maschinen und beschleunigt vorhandene Handwerksaufträge.',
'Lagert Sanitätsvorräte für Expeditionen, Ausbauten und Rezepte. Keine Pflichtversorgung.',
'Produziert stündlich Schrott, Metall und Komponenten; eine wichtige frühe Vorratsquelle.',
'Sammelt abstrakte Wasservorräte für Handel und Ausbauten; keine Verbrauchs- oder Durststrafen.',
'Erzeugt Nahrung und Biomasse für Handwerk und Handel ohne Hunger- oder Durstverwaltung.',
'Produziert Energiezellen und Elektronik für Ausbauten und Forschung.',
'Produziert Forschungsdaten und seltene Legierungen und verkürzt Handwerksaufträge.',
'Gewährt einen begrenzten Rabatt auf bestehende Attribut-Trainingskosten ohne Pflichtunterhalt.',
'Wartet Expeditionsausrüstung, produziert Treibstoff und Komponenten und verkürzt Expeditionen.',
'Findet optionale Technikbergungs- und Gefahrenzonenrouten. Ausbauten verkürzen Expeditionen.',
'Organisiert Vorräte und verbessert die stündliche Ressourcenproduktion aller Einrichtungen.',
'Verbessert sichere Lagerung und Ressourcenproduktion abstrakt. Keine Angriffe, Zerstörung oder Offline-Verluste.',
'Liefert Elektronik, Treibstoff und seltene Legierungen durch lokalen Handel.']
for item,g,dg in zip(settlement['buildings'],building_names,building_desc):
 tr(item['name'],g);tr(item['description'],dg)
oldde=orig('locales/de.json')
for k,vs in appearance.items():
 for v in vs:
  en=v['value']
  if en not in de and en in oldde:de[en]=oldde[en]
for i,descde in enumerate(['Natürliche menschliche Anatomie und vielfältige Gesichtszüge.','An Strahlung angepasste menschliche Abstammung mit mineralartigen Hautmustern und ungewöhnlichen Irisfarben.','Sichtbar veränderte intelligente menschenähnliche Anatomie mit ungewöhnlichem Körperbau und Gesicht.','Intelligente tierähnliche Biologie mit eindeutig nichtmenschlicher Schnauzen- oder Schnabelstruktur.','Im Labor entstandene biologische Wesen mit sichtbaren gestalteten Körpermustern.','Biologische Überlebende mit deutlich sichtbaren mechanischen Körperteilen.','Vollständig künstlicher mechanischer Körper mit sichtbaren mechanischen Oberflächen und Gelenken.','Intelligente Symbiose mit sichtbaren Pilzstrukturen als Teil des Körpers.']):tr(SPEC[i][4],descde)
# Complete visible German appearance chooser labels without altering English prompts.
appearance_de={
'clothes':['geflickter mehrlagiger Überlebensmantel','wiedergewonnene Arbeitsjacke','verwitterte Stoffwickel','reparierte Expeditionskleidung','abgetragene Arbeitskleidung','geborgene Schutzweste','schwerer Segeltuchmantel'],
'accessory':['kleine Bergungstasche','abgenutztes persönliches Abzeichen','Stoffschultertasche','Reparaturmarken','verwitterter Reiserucksack','keines'],
'headwear':['unbedeckter Kopf','abgenutzte Stoffkapuze mit freiem Gesicht','geflickter offener Schutzhelm','verwitterte Kappe','zerkratzte Schutzbrille auf der Stirn'],
'armor_style':['zerkratzte Schrottplatten','wiedergewonnenes Schutzgewebe','geflickte Verbundplatten','keine'],
'ornament':['alter Metallanhänger','einfaches Stoffarmband','kleine geborgene Metallnadel','keines'],
'cultural_symbol':['unbeschriftetes persönliches Wappen','kleines improvisiertes geometrisches Emblem','unmarkierter geflickter Stoff'],
'facial_expression':['stille Entschlossenheit','wachsamer Ausdruck','müdes Lächeln','strenger Blick','nachdenklicher Ausdruck','hoffnungsvoller Ausdruck'],
'training_background':['Siedlungsausbildung','Überleben im Grenzland','örtliche Mechanikerkooperative','Rettungsteam der Gemeinschaft','Archivstudium','wandernde Mentoren'],
'motivation':['ein dauerhaftes Zuhause wiederaufbauen','verlorene Familienaufzeichnungen wiederfinden','vertriebene Überlebende unterstützen','veränderte Biologie verstehen','nützliches Wissen bewahren','eine unabhängige Zuflucht erhalten','einen zerstörten Ort wiederherstellen','eine alte Schuld begleichen'],
'faith':['säkulare Weltanschauung','Familientradition','Gemeinschaftswerte']}
for key,labels in appearance_de.items():
 for v,g in zip(appearance[key],labels):tr(v['value'],g)
for v in appearance['origin']:tr(v['value'],v['value'])
for i,(id,n,g,ds,dg,color,symbol,*_) in enumerate(GOV):
 symde=['offenes Buch in einem wiedererrichteten Bogen','kantiger Eisenturm im Quadrat','Windspirale über drei Dünen','grüner Spross in zerbrochenem Rad','Kupferzahnrad mit Niet','verschlungene blaugrüne Zellstränge','rote dreieckige Aschewolke','gebrochener Kreis mit Schutzbogen','weiße Lampe im dunklen Ring','schwarze gewundene Straße im Kupfersechseck','goldener Archivtresor mit offener Seite','verzahnte blaue geometrische Schaltungsringe'][i]
 tr(symbol,symde);tr('small '+symbol,'kleines Symbol: '+symde)
tr('individual original badge','individuelles eigenes Abzeichen')
out('locales/de.json',de);out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json');manifest.update(id='ashes-of-humanity',name='Ashes of Humanity',version='1.0.0',engine_versions=['1.7.x'],description='Rebuild a refuge in an original post-collapse world of survivors, mutations, salvage and rival communities.',long_description='Eight biological lineages, twelve independent factions, twenty careers, original wasteland encounters, environmental hazards and a customizable refuge.',genre='Post-apocalyptic Survival')
manifest['content'].pop('identity_rules',None);manifest['content'].update(hazards='content/hazards.json',settlement='content/settlement.json')
manifest['mechanics']=[x for x in manifest['mechanics'] if x!='identity']+['settlement','hazards']
out('manifest.json',manifest)
print(f'Ashes: {len(profiles)} lineages, {sum(len(p["subtypes"]) for p in profiles.values())} variants, {len(members)} factions, {len(classes)} classes, {len(ability_defs)} unique skills, {len(status_defs)} statuses, {len(TREES)} trees, {len(paths)} adaptation paths, {len(de)} German entries, world metadata={"merged" if worldcat else "pending"}')
