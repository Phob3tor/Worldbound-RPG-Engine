"""Append class-specific Awakening choices to the existing Ascendant talent graph.

All choices spend normal talent points. Existing compatible class abilities are
granted by standard unlock_ability nodes; no duplicate moves or new state.
"""
from pathlib import Path
import json
from ud.awakening import validate
ROOT=Path(__file__).resolve().parents[1]/'modules'/'ascendant'/'content'
def read(name):return json.loads((ROOT/(name+'.json')).read_text())
def save(name,obj):(ROOT/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
STAGES=[
 dict(id='latent',name='Latent Potential',name_de='Latentes Potenzial',description='Your powers already work; no path investment is required.',description_de='Deine Kräfte funktionieren bereits; keine Pfadinvestition erforderlich.',rank=1,level=1),
 dict(id='awakening',name='Awakening',name_de='Erwachen',description='Discover one compatible development path and its first additional power.',description_de='Entdecke einen kompatiblen Entwicklungspfad und seine erste Zusatzkraft.',rank=2,level=30),
 dict(id='mastery',name='Mastery',name_de='Meisterschaft',description='Refine the chosen power, using existing talent points.',description_de='Verfeinere die gewählte Kraft mit vorhandenen Talentpunkten.',rank=3,level=40),
 dict(id='ascension',name='Ascension',name_de='Aufstieg',description='Develop a specialized strength without losing all vulnerabilities.',description_de='Entwickle eine besondere Stärke, ohne alle Verwundbarkeiten zu verlieren.',rank=4,level=65),
 dict(id='transcendence',name='Transcendence',name_de='Transzendenz',description='An optional final expression of the chosen specialization.',description_de='Eine optionale Vollendung der gewählten Spezialisierung.',rank=6,level=110)
]
# Class | path ID | English/German path | thematic focus (both languages)
# | two bounded stat directions | final bonus | skill motifs | mechanical role
TABLE="""
titan|adamant|Adamant Guardian|Adamantwächter|Withstands direct physical pressure and supports the front line.|Widersteht physischem Druck und stützt die Front.|defense|hp|damage_resistance:physical|guard shield unbreakable protect|guard
titan|meteor|Meteor Vanguard|Meteor-Vorhut|Channels raw strength into decisive kinetic impacts.|Bündelt rohe Stärke in entschlossenen kinetischen Impakten.|attack|crit_damage|damage_bonus:kinetic|meteor seismic momentum relentless impact|damage
speedster|velocity|Velocity Master|Geschwindigkeitsmeister|Controls tempo through rapid movement and action timing.|Kontrolliert das Tempo durch schnelle Bewegung und Aktionsrhythmus.|initiative|attribute:agility|damage_bonus:kinetic|velocity accelerated rush sprint|damage
speedster|kinetic|Kinetic Striker|Kinetischer Angreifer|Transforms motion into concentrated single-target force.|Verwandelt Bewegung in konzentrierte Einzelzielkraft.|attack|crit_damage|damage_bonus:kinetic|kinetic momentum strike cascade|damage
speedster|temporal|Temporal Runner|Temporaler Läufer|Uses timing and turn-order disruptions rather than brute force.|Setzt auf Zeit- und Initiativestörungen statt rohe Gewalt.|status_accuracy|initiative|damage_bonus:temporal|temporal sprint time flashstep|control
speedster|phantom|Evasive Phantom|Ausweichphantom|Survives by evasive movement and precise counterplay.|Überlebt durch ausweichende Bewegung und präzises Gegenspiel.|evasion|accuracy|damage_resistance:kinetic|afterimage evasive reflex flashstep|guard
telepath|controller|Mind Controller|Gedankenkontrolleur|Focuses on disruption and precise mental effects.|Konzentriert sich auf Störung und präzise mentale Effekte.|status_accuracy|initiative|damage_bonus:psychic|mind control neural disruption resonance|control
telepath|destroyer|Psychic Destroyer|Psychischer Zerstörer|Turns thought into concentrated psychic force.|Verwandelt Gedanken in konzentrierte psychische Kraft.|attack|crit_damage|damage_bonus:psychic|psychic mind fracture neural overload|damage
telepath|guardian|Mental Guardian|Mentaler Wächter|Reinforces mental defenses and protects threatened allies.|Stärkt mentale Verteidigung und schützt bedrohte Gefährten.|status_resistance|defense|damage_resistance:psychic|fortress mental shield ward|guard
telepath|neural|Neural Support|Neuronale Unterstützung|Coordinates and reinforces allied concentration.|Koordiniert und stärkt die Konzentration Verbündeter.|status_accuracy|healing_power|team_attack|neural thought echo support resonance|support
telekinetic|grasp|Vector Grasp|Vektorgriff|Refines precise telekinetic control over moving targets.|Verfeinert präzise telekinetische Kontrolle beweglicher Ziele.|status_accuracy|accuracy|damage_bonus:telekinetic|vector restraint force grasp|control
telekinetic|bastion|Floating Bastion|Schwebendes Bollwerk|Coheres protective force around allies.|Bündelt schützende Kraft um Verbündete.|shield_power|defense|damage_resistance:kinetic|barrier shield kinetic ward|guard
shapeshifter|adaptive|Adaptive Flesh|Adaptives Gewebe|Adapts physical reserves to changing combat strain.|Passt körperliche Reserven an wechselnden Kampfdruck an.|hp|defense|damage_resistance:toxic|adaptive armor regeneration shell|guard
shapeshifter|predator|Predator Form|Raubtierform|Shapes rapid physical actions into focused offense.|Formt schnelle körperliche Aktionen zu konzentriertem Angriff.|initiative|attack|damage_bonus:physical|predator claw strike morph|damage
pyrokinetic|plasma|Plasma Architect|Plasmaarchitekt|Shapes directed plasma and pursues the Solar Flare expression.|Formt gerichtetes Plasma und verfolgt die Sonnenfackel-Ausprägung.|attack|status_accuracy|damage_bonus:fire|plasma generation solar flare inferno burst|damage
pyrokinetic|inferno|Living Inferno|Lebendes Inferno|Develops controlled flame with bounded heat resilience.|Entwickelt kontrollierte Flammen mit begrenzter Hitzebeständigkeit.|defense|status_resistance|damage_resistance:fire|thermal immunity living inferno magma flare|guard
cryokinetic|prison|Arctic Prison|Arktisches Gefängnis|Shapes frost through precise delays and battlefield control.|Formt Frost durch präzise Verzögerungen und Kontrolle.|status_accuracy|initiative|damage_bonus:frost|prison ice crystal frost lock|control
cryokinetic|glacier|Glacial Bastion|Gletscherbollwerk|Turns cold into durable barriers and frost resilience.|Verwandelt Kälte in robuste Barrieren und Frostresistenz.|defense|shield_power|damage_resistance:frost|glacial shield barrier ice frost|guard
electromancer|discharge|Chain Discharge|Kettenentladung|Directs electrical arcs into branching offensive expressions.|Lenkt elektrische Bögen in verzweigte offensive Ausprägungen.|attack|crit|damage_bonus:electrical|chain discharge surge storm arc|damage
electromancer|conductor|Storm Conductor|Sturmleiter|Channels unstable energy toward precise disruption.|Lenkt instabile Energie auf präzise Störung.|status_accuracy|initiative|damage_resistance:electrical|conductor static disruption current|control
geokinetic|boulder|Bedrock Guardian|Grundfelswächter|Anchors a defensive mineral shell.|Verankert einen defensiven Mineralpanzer.|hp|defense|damage_resistance:physical|stone armor bedrock barrier shield|guard
geokinetic|eruption|Seismic Architect|Seismischer Architekt|Directs controlled ground resonance into offense.|Lenkt kontrollierte Bodenresonanz in Angriffe.|attack|status_accuracy|damage_bonus:physical|seismic eruption crystal quake|damage
energy_projector|beam|Radiant Vector|Strahlender Vektor|Concentrates energy for precise offensive output.|Bündelt Energie für präzise offensive Wirkung.|accuracy|attack|damage_bonus:energy|ray pulse beam energy surge|damage
energy_projector|aegis|Prismatic Aegis|Prismatischer Aegis|Shapes emitted energy into protective patterns.|Formt ausgestrahlte Energie zu schützenden Mustern.|shield_power|status_resistance|damage_resistance:energy|aegis barrier prism shield ward|support
gravity_manipulator|gravity_well|Gravity Well|Gravitationstrichter|Refines initiative manipulation and gravitational control.|Verfeinert Initiativemanipulation und Gravitationskontrolle.|status_accuracy|initiative|damage_bonus:gravitational|gravity collapse well event horizon|control
gravity_manipulator|singularity|Singularity Vector|Singularitätsvektor|Focuses gravitational force into distinct offensive output.|Bündelt Gravitationskraft in klaren offensiven Ertrag.|attack|crit_damage|damage_bonus:gravitational|singularity collapse stellar event|damage
shieldbearer|citadel|Citadel Protector|Zitadellenbeschützer|Prioritizes enduring defensive barriers over personal attack.|Priorisiert dauerhafte defensive Barrieren statt Eigenangriff.|shield_power|defense|opening_shield|shield barrier protective citadel|guard
shieldbearer|rally|Rallying Shield|Versammlungsschild|Combines protection with cooperative team rhythm.|Verbindet Schutz mit dem Rhythmus eines kooperativen Teams.|hp|status_resistance|team_attack|rally guard ally shield protection|support
regenerator|vital|Vital Bloom|Vitalblüte|Specializes in restoring the vitality of allied characters.|Spezialisiert sich auf die Wiederherstellung der Vitalität Verbündeter.|healing_power|status_accuracy|round_heal|restore regeneration heal vital|heal
regenerator|survivor|Renewal Body|Körper der Erneuerung|Develops personal endurance and supportive recovery.|Entwickelt Eigenausdauer und unterstützende Erholung.|hp|defense|round_heal|renew recovery regeneration enduring|heal
martial_artist|precision|Precision Adept|Präzisionsadept|Studies exact timing and controlled physical force.|Studiert exaktes Timing und kontrollierte Körperkraft.|accuracy|crit_damage|damage_bonus:physical|precision strike focus momentum|damage
martial_artist|deflection|Deflection Adept|Ablenkungsadept|Refines defensive movement and controlled reactions.|Verfeinert defensive Bewegung und kontrollierte Reaktionen.|evasion|defense|damage_resistance:physical|guard dodge deflect evasive stance|guard
gadgeteer|analyst|Field Analyst|Feldanalyst|Uses original utility inventions to disrupt coordination.|Nutzt originale Hilfserfindungen zur Störung von Koordination.|status_accuracy|initiative|damage_bonus:energy|scanner drone analysis disruption|control
gadgeteer|technician|Support Architect|Unterstützungsarchitekt|Refines protective and recovery devices for the team.|Verfeinert Schutz- und Erholungsgeräte für das Team.|shield_power|healing_power|team_attack|repair nanite adaptive drone support|support
power_armor_specialist|fortress|Armored Fortress|Gepanzerte Festung|Develops armor integrity and resistance to kinetic pressure.|Entwickelt Panzerintegrität und Resistenz gegen kinetischen Druck.|defense|hp|damage_resistance:kinetic|armor matrix shield adaptive|guard
power_armor_specialist|reactor|Reactor Surge|Reaktorschub|Channels fictional armor energy into focused offensive power.|Bündelt fiktive Panzerenergie in konzentrierte offensive Kraft.|attack|crit_damage|damage_bonus:energy|reactor surge quantum burst|damage
illusionist|mirage|Prismatic Mirage|Prismatische Fata Morgana|Specializes in disorientation and precise illusions.|Spezialisiert sich auf Desorientierung und präzise Illusionen.|status_accuracy|evasion|damage_bonus:psychic|mirage illusion prism mental deception|control
illusionist|veil|Veil Keeper|Schleierhüter|Supports allies through defensive and distracting illusionary forms.|Unterstützt Gefährten durch defensive und ablenkende Illusionsformen.|shield_power|status_resistance|team_attack|veil ward afterimage shield support|support
time_manipulator|tempo|Tempo Weaver|Tempoweber|Refines timing effects without guaranteed denial of enemy turns.|Verfeinert Zeiteffekte ohne garantierte gegnerische Zugverhinderung.|initiative|status_accuracy|damage_bonus:temporal|temporal time echo acceleration tempo|control
time_manipulator|anchor|Temporal Anchor|Temporaler Anker|Uses controlled temporal patterns for stability and friendly support.|Nutzt kontrollierte Zeitmuster für Stabilität und verbündete Unterstützung.|status_resistance|shield_power|damage_resistance:temporal|anchor stasis temporal guard ward|support
voidwalker|rift|Rift Architect|Riftarchitekt|Projects disciplined void energy into offensive spatial distortions.|Projiziert disziplinierte Leerenenergie in offensive Raumverzerrungen.|attack|status_accuracy|damage_bonus:void|rift void dimensional rupture horizon|damage
voidwalker|threshold|Threshold Guardian|Schwellenwächter|Specializes in protective boundary geometry.|Spezialisiert sich auf defensive Grenzgeometrie.|defense|status_resistance|damage_resistance:void|threshold ward dimensional barrier void|guard
biomancer|bloom|Bioluminous Bloom|Biolumineszente Blüte|Focuses on supportive regeneration and recovery.|Konzentriert sich auf regenerative Unterstützung und Erholung.|healing_power|hp|round_heal|bloom regeneration healing restore|heal
biomancer|spore|Adaptive Spore|Adaptive Spore|Uses biological resonance for precise disruption.|Nutzt biologische Resonanz für präzise Störung.|status_accuracy|initiative|damage_bonus:toxic|spore adaptive bio toxicity resonance|control
summoner|keeper|Companion Keeper|Gefährtenhüter|Prioritizes reliable protective expression and allied support.|Priorisiert verlässliche Schutzausprägung und verbündete Unterstützung.|status_resistance|shield_power|team_attack|summon guardian companion ward spirit|support
summoner|conjurer|Astral Conjurer|Astraler Beschwörer|Shapes arcane forces toward offensive summoned expressions.|Formt arkane Kräfte zu offensiven Beschwörungsausprägungen.|attack|status_accuracy|damage_bonus:arcane|summon astral portal conjure spirit|damage
sonic|resonance|Resonance Master|Resonanzmeister|Directs sound resonance toward controlled disturbances.|Lenkt Schallresonanz auf kontrollierte Störungen.|status_accuracy|initiative|damage_bonus:sonic|resonance wave dissonance pulse|control
sonic|amplitude|Amplitude Striker|Amplitudenangreifer|Concentrates sonic expression into decisive damage.|Bündelt Schallausprägung in entscheidenden Schaden.|attack|crit_damage|damage_bonus:sonic|amplitude resonance shock sonic burst|damage
power_nullifier|null|Null Field|Nullfeld|Applies precise bounded suppression, never permanent helplessness.|Wendet präzise begrenzte Unterdrückung an, nie dauerhafte Hilflosigkeit.|status_accuracy|initiative|damage_bonus:energy|null suppress silence disruption|control
power_nullifier|grounded|Grounded Sentinel|Geerdeter Wächter|Improves defensive resistance and stabilizing null fields.|Verbessert defensive Resistenz und stabilisierende Nullfelder.|defense|status_resistance|damage_resistance:energy|guard field null protect barrier|guard
mimic|echo|Adaptive Echo|Adaptives Echo|Refines the precision of temporary copied power expressions.|Verfeinert die Präzision temporär kopierter Kraftausprägungen.|accuracy|attack|damage_bonus:energy|mimic echo copy adaptation mirror|damage
mimic|reflection|Protective Reflection|Schützende Reflexion|Uses adaptive power expressions to protect and coordinate allies.|Nutzt adaptive Kraftausprägungen zum Schutz und zur Koordination Verbündeter.|shield_power|status_resistance|team_attack|reflection mimic mirror support ward|support
"""
PATHS={}
for line in TABLE.strip().splitlines():
 cid,*row=line.split('|');PATHS.setdefault(cid,[]).append(row)
LABEL={'hp':'Health','attack':'Attack','defense':'Defense','initiative':'Initiative','accuracy':'Accuracy','evasion':'Evasion','crit':'Critical chance','crit_damage':'Critical damage','status_accuracy':'Status accuracy','status_resistance':'Status resistance','resistance':'Resistance','healing_power':'Healing power','shield_power':'Shield power','opening_shield':'Opening shield','round_heal':'Round healing','team_attack':'Team attack'}
def effect(k,v,label=None):
 return {'stat':k,'mode':'add' if k.startswith(('unlock_ability:','ability_level:')) else 'relative' if k in ('hp','attack','defense','initiative','healing_power','shield_power') or k.startswith(('attribute:','damage_bonus:')) else 'fraction','amount':v,'label':label or LABEL.get(k,k.replace(':',' ').replace('_',' ').title())}
def power_stat(k):return .025 if k in ('hp','attack','defense','initiative','healing_power','shield_power') or k.startswith('attribute:') else .015

def choose(rows,stage,keywords,role,avoid=(),late=False):
 pool=[a for a in rows if a['id'] not in avoid and a['rank']<=stage['rank'] and a['level']<=stage['level'] and a['category']!='passive']
 if not pool:raise RuntimeError('No compatible path power at '+stage['id'])
 words=keywords.lower().split()
 def score(a):
  name=a['name'].lower();ops={x['op'] for x in a['effects']};tags=set(a.get('tags',[]))
  affinity=sum(word in name for word in words)*5
  if role=='damage':fit=bool('damage' in ops or 'damage' in tags)*4
  elif role=='heal':fit=bool('heal' in ops or 'heal' in tags)*4
  elif role=='guard':fit=bool('shield' in ops or 'guard' in tags or 'defense' in tags)*4
  elif role=='control':fit=bool('status' in ops or 'control' in tags)*4
  else:fit=bool(ops.intersection({'heal','shield','status','resource','transfer_resource','cleanse','revive','summon'}))*4
  return (affinity+fit+(a['rank']*(3 if late else 1)),a['rank'],a['level'],a['id'])
 return max(pool,key=score)

def main():
 talents=read('talents');abilities=read('abilities');classes={c['id']:c for c in read('classes')}
 assert set(PATHS)==set(classes),set(PATHS)^set(classes)
 talents['trees']=[t for t in talents['trees'] if not t['id'].startswith('aw_')]
 paths=[];used_nodes=set()
 for cid,specs in PATHS.items():
  tree_id='aw_'+cid;tree_nodes=[];cls=classes[cid];available=[a for a in abilities if cid in a.get('classes',[])]
  assert available,cid
  for path_i,(pid,name,de,description,desc_de,stat1,stat2,typed,keywords,role) in enumerate(specs):
   path_id=f'{cid}_{pid}';root_ability=choose(available,STAGES[1],keywords,role)
   capstone_ability=choose(available,STAGES[4],keywords,role,avoid=[root_ability['id']],late=True)
   explicit={('pyrokinetic','plasma'):('Plasma Generation','Solar Flare'),('pyrokinetic','inferno'):('Thermal Immunity','Living Inferno'),
    ('speedster','velocity'):('Velocity Rush','Velocity Master'),('speedster','kinetic'):('Kinetic Echo','Momentum Cascade'),
    ('speedster','temporal'):('Temporal Sprint','Temporal Collision'),('speedster','phantom'):('Rapid Evade','Evasive Phantom'),
    ('telepath','controller'):('Neural Overload','Mind Controller'),('telepath','destroyer'):('Psychic Disruption','Psychic Destroyer'),
    ('telepath','guardian'):('Mental Fortress','Memory Shield'),('telepath','neural'):('Empathic Relay','Neural Support')}
   if (cid,pid) in explicit:
    names=explicit[cid,pid];root_ability=next(a for a in available if a['name']==names[0]);capstone_ability=next(a for a in available if a['name']==names[1])
   nodes=[
    ('awakening',f'{name}: Awakening',f'{de}: Erwachen',f'Unlock compatible power {root_ability["name"]} for battle and specialize modestly.',f'Schaltet die kompatible Kraft {root_ability["name"]} für den Kampf frei und spezialisiert moderat.',[effect(stat1,power_stat(stat1)),effect('unlock_ability:'+root_ability['id'],1,root_ability['name'])]),
    ('mastery',f'{name}: Mastery',f'{de}: Meisterschaft',f'Improve the awakened technique {root_ability["name"]}.',f'Verbessert die erwachte Technik {root_ability["name"]}.',[effect(stat2,power_stat(stat2)),effect('ability_level:'+root_ability['id'],1,root_ability['name'])]),
    ('ascension',f'{name}: Ascension',f'{de}: Aufstieg','Develop a bounded secondary specialization.','Entwickelt eine begrenzte zweite Spezialisierung.',[effect(typed,.025 if typed in ('opening_shield','round_heal','team_attack') else .035),effect(stat1,power_stat(stat1))]),
    ('transcendence',f'{name}: Transcendence',f'{de}: Transzendenz',f'Unlock a second compatible class power, {capstone_ability["name"]}.',f'Schaltet eine zweite kompatible Klassenkraft frei: {capstone_ability["name"]}.',[effect(stat2,power_stat(stat2)),effect('unlock_ability:'+capstone_ability['id'],1,capstone_ability['name'])])]
   if (cid,pid)==('pyrokinetic','inferno'):
    stage_id,node_name,node_de,node_desc,node_desc_de,effects=nodes[2]
    nodes[2]=(stage_id,node_name,node_de,'Develop bounded heat resistance and unlock Living Inferno for battle.','Entwickelt begrenzte Hitzebeständigkeit und schaltet Lebendes Inferno für den Kampf frei.',[effect(typed,.035),effect('unlock_ability:'+capstone_ability['id'],1,capstone_ability['name'])])
    stage_id,node_name,node_de,node_desc,node_desc_de,effects=nodes[3]
    nodes[3]=(stage_id,node_name,node_de,'Refine Living Inferno and maintain strong thermal resolve.','Verfeinert Lebendes Inferno und bewahrt starke thermische Entschlossenheit.',[effect(stat2,power_stat(stat2)),effect('ability_level:'+capstone_ability['id'],1,capstone_ability['name'])])
   milestones={};prior=None
   for n_i,(stage_id,node_name,node_de,node_desc,node_desc_de,effects) in enumerate(nodes):
    stage=STAGES[n_i+1];nid=f'aw_{cid}_{pid}_{stage_id}';assert len(nid)<=80 and nid not in used_nodes;used_nodes.add(nid)
    node=dict(id=nid,name=node_name,name_de=node_de,description=node_desc,description_de=node_desc_de,cap=1,cost=1,tier=n_i+1,rank=stage['rank'],level=stage['level'],classes=[cid],requires=[{'id':prior,'ranks':1}] if prior else [],effects=effects,position={'x':90+path_i*236,'y':60+n_i*170})
    if not prior:node['exclusive_group']='awakening_choice_'+cid
    tree_nodes.append(node);milestones[stage_id]=nid;prior=nid
   paths.append(dict(id=path_id,class_id=cid,tree_id=tree_id,name=name,name_de=de,description=description,description_de=desc_de,milestones=milestones))
  talents['trees'].append(dict(id=tree_id,name=cls['name']+' Power Awakening',name_de=cls.get('name_de',cls['name'])+' – Erwachen',classes=[cid],cap=4,nodes=tree_nodes))
 raw={'enabled':True,'stages':STAGES,'paths':paths}
 data={p.stem:json.loads(p.read_text()) for p in ROOT.glob('*.json')};data['talents']=talents;data['awakening']=raw
 validate(data)
 assert len(talents['trees'])<=100 and sum(len(t['nodes']) for t in talents['trees'])<=1000
 save('talents',talents);save('awakening',raw)
 print('Awakening paths',len(paths),'nodes',len(used_nodes),'total trees',len(talents['trees']),'total nodes',sum(len(t['nodes']) for t in talents['trees']))

if __name__=='__main__':main()
