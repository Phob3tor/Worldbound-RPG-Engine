"""Generate Legends of Olympus from authored mythic content and reusable engine schemas."""
from pathlib import Path
import copy, json, re, itertools
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'modules/arcane-realms'; M=ROOT/'modules/legends-of-olympus'
def rd(n):return json.loads((A/n).read_text())
def write(n,v):
 p=M/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def sl(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def c(n):return rd('content/'+n+'.json')
def w(n,v):write('content/'+n+'.json',v)
def wp(v):return [{'value':x,'weight':1} for x in v.split('|')]
OLDCL=[x['id'] for x in c('classes')]
CL=[
 ('Hoplite','Hopliten','tank','stamina','physical','bronze round aspis and linen cuirass','strength vitality endurance','guard'),
 ('Myrmidon','Myrmidonen','damage','rage','piercing','bronze leaf sword and black-crested helmet','strength dexterity endurance','strike'),
 ('Amazon Champion','Amazonenchampion','damage','focus','piercing','recurved bow, painted shield and leather scale armor','dexterity agility perception','hunt'),
 ('Spartan Vanguard','Spartanische Vorhut','tank','rage','physical','red cloak, bronze helmet and long spear','strength vitality endurance','guard'),
 ('Hunter','Jäger','damage','focus','piercing','cypress bow, quiver and short chiton','dexterity perception agility','hunt'),
 ('Pankratiast','Pankratiast','hybrid','stamina','physical','wrapped hands and athletic linen exomis','agility strength endurance','strike'),
 ('Oracle','Orakel','support','divine_energy','psychic','laurel crown, tripod and linen peplos','willpower intelligence perception','prophecy'),
 ('Priest','Priester','healer','divine_energy','divine','white robes, libation bowl and sacred olive branch','willpower intelligence charisma','healing'),
 ('Divine Champion','Göttlicher Champion','hybrid','divine_energy','divine','sun-disc bronze breastplate and leaf sword','strength vitality willpower','guard'),
 ('Titan Warrior','Titanenkrieger','burst_damage','rage','earth','massive bronze hammer and volcanic stone armor','strength endurance vitality','strike'),
 ('Stormcaller','Sturmrufer','damage','mana','lightning','forked staff, silver-blue cloak and cloud sigils','intelligence willpower perception','storm'),
 ('Pyromancer','Pyromant','damage','mana','fire','flaming bronze rod and terracotta robe','intelligence willpower dexterity','flame'),
 ('Tidecaller','Gezeitenrufer','controller','mana','water','coral trident and wave-engraved shoulder armor','intelligence willpower perception','tide'),
 ('Soulbinder','Seelenbinder','debuffer','soul_essence','soul','obsidian staff, funerary veils and pale lantern','intelligence willpower charisma','shade'),
 ('Beastmaster','Bestienmeister','summoner','focus','earth','woven animal mantle, cypress spear and animal charms','perception charisma endurance','beast'),
 ('Enchantress','Zauberkundige','controller','mana','psychic','crescent scepter and patterned violet chiton','charisma intelligence perception','charm'),
 ('Divine Smith','Göttlicher Schmied','support','stamina','fire','engraved bronze hammer, leather apron and mechanical charms','intelligence strength vitality','forge'),
 ('Trickster','Trickkünstler','controller','focus','shadow','winged sandals, bronze dagger and patterned short cloak','agility dexterity charisma','trick')]
classes=[sl(x[0]) for x in CL]; classdata=dict(zip(classes,CL))
# Map the previous modular schema references to roles, not names.
clmap=dict(zip(OLDCL,['hoplite','divine_champion','titan_warrior','hunter','trickster','trickster','soulbinder','pyromancer','oracle','stormcaller','beastmaster','tidecaller','priest','spartan_vanguard','enchantress','pankratiast','divine_smith','oracle','beastmaster','myrmidon']))
PEO=[
 ('Mortals','Sterbliche','Mortal citizen of a Greek polis, human anatomy, linen and bronze','polis','physical','psychic','hoplite myrmidon spartan_vanguard hunter pankratiast priest oracle trickster amazon_champion divine_smith','olive|bronze|fair|deep brown','Athens|Corinth|Thebes|Argos|Sparta'),
 ('Demigods','Halbgötter','human hero with subtle radiant divine ancestry, individualized face and heroic gear','heroic bloodline','divine','shadow','myrmidon divine_champion hoplite hunter pankratiast stormcaller priest beastmaster trickster amazon_champion','bronze|olive|gold-tinted|brown','Argos|Aegina|Delphi|Mount Othrys'),
 ('Olympian Descendants','Olympische Nachkommen','adult humanoid descendant of gods with subtle golden radiance, halo-like light and classical attire','celestial bloodline','lightning','soul','divine_champion oracle priest stormcaller pyromancer tidecaller enchantress divine_smith hunter','golden|olive|ivory|brown','Olympus|Delphi|Delos|Olympia'),
 ('Titanborn','Titanengeborene','towering giant humanoid with coarse rock-like skin, massive frame, glowing mineral scars','titan ancestry','earth','water','titan_warrior hoplite spartan_vanguard pyromancer divine_smith stormcaller soulbinder pankratiast','basalt grey|ochre stone|bronze mineral|granite','Mount Othrys|Tartarus|Mount Etna'),
 ('Amazons','Amazonen','adult warrior of the Amazonian communities, human physique and patterned scale armor with bronze jewelry','Amazonian warband','piercing','psychic','amazon_champion hunter myrmidon pankratiast hoplite beastmaster priest trickster','bronze|brown|olive|fair','Themiscyra|Thermodon|Black Sea Coast'),
 ('Spartoi','Spartoi','adult earthborn armored warrior, dragon-tooth origin, scaled skin patches and mineral eyes, human frame','dragon-tooth lineage','physical','water','spartan_vanguard hoplite titan_warrior myrmidon divine_smith pankratiast soulbinder','ochre|earth brown|olive with scales','Thebes|Cadmea|Thracian Hills'),
 ('Centaurs','Zentauren','centaur with complete horse body, four equine legs and human torso rising from horse shoulders, no human legs; wider portrait framing','horse-clan','earth','fire','hunter amazon_champion myrmidon beastmaster oracle pankratiast hoplite trickster','olive|brown|bronze','Pelion|Arcadia|Thessaly'),
 ('Cyclopes','Zyklopen','giant humanoid with EXACTLY one central eye in forehead, no paired eyes, broad face and stone-like physique','one-eyed clan','fire','psychic','divine_smith titan_warrior hoplite spartan_vanguard pyromancer pankratiast myrmidon','russet|stone grey|bronze','Mount Etna|Sicily|Lemnos'),
 ('Gorgons','Gorgonen','visible living serpents instead of hair, scaled neck and serpentine pupils, mythic humanoid anatomy','serpent lineage','poison','divine','enchantress soulbinder oracle trickster huntER tidecaller divine_champion','green scales|bronze scales|slate scales','Sarpedon|Libya|Cursed Isle'),
 ('Satyrs','Satyrn','goat horns, pointed ears, goat legs and cloven hooves, expressive humanoid face and coarse fur','woodland kin','psychic','frost','trickster enchantress beastmaster hunter oracle pankratiast priest','tan fur|russet fur|brown fur','Arcadia|Nysa|Mount Pelion'),
 ('Nymphs','Nymphen','adult humanoid nature spirit with vines or flowers woven into hair, watery or barklike subtle skin details','spring spirit','water','fire','priest oracle enchantress tidecaller beastmaster hunter stormcaller','pearl|green tinted|olive|river blue','Castalian Spring|Arcadia|Sacred Grove'),
 ('Sirens','Sirenen','humanoid head and feathered avian body with wings, talons and vibrant plumage; entire wing silhouette visible','winged singers','psychic','lightning','enchantress oracle tidecaller trickster soulbinder hunter priest','bronze skin|ivory skin|olive skin','Anthemoessa|Siren Cliffs|Aegean Isles'),
 ('Harpies','Harpyien','winged avian humanoid with large feathered wings, bird talons and powerful feathered silhouette, no extra arms unless specified','wind kin','piercing','earth','hunter stormcaller trickster beastmaster amazon_champion myrmidon','olive|brown|grey tinted','Strophades|Thrace|Storm Cliffs'),
 ('Tritons','Tritonen','aquatic humanoid torso with fish tail, finned ears, webbed fingers, iridescent scales and no human legs','sea lineage','water','lightning','tidecaller hunter priest divine_champion oracle enchantress hoplite','teal scales|blue scales|silver scales','Aegean Depths|Ocean Court|Coral Palace'),
 ('Underworld Shades','Unterweltschatten','translucent spectral adult silhouette, luminous eyes, shadowy flowing robes and pale ghostly hands','departed soul','soul','divine','soulbinder oracle trickster enchantress priest divine_champion','ghostly pale|translucent blue|ashen glow','Asphodel|Elysium|Styx'),
 ('Divine Automata','Göttliche Automaten','articulated hammered bronze or carved marble mechanical humanoid with glowing axle joints, no organic skin or hair','forge creation','physical','lightning','divine_smith hoplite spartan_vanguard titan_warrior myrmidon divine_champion pankratiast pyromancer','bronze|marble|gold alloy','Lemnos|Olympian Forge|Crete')]
ids=[sl(x[0]) for x in PEO]; pmap=dict(zip(c('species'),ids)); peodata=dict(zip(ids,PEO))
types='physical piercing fire frost lightning water earth poison divine shadow soul psychic'.split()
statnames=['attack','defense','hp','initiative','crit','accuracy','evasion','status_accuracy','status_resistance']
TYP={'holy':'divine','unholy':'soul','arcane':'divine','nature':'earth','air':'piercing'}
def rec(x,m):
 if isinstance(x,str):return m.get(x,x)
 if isinstance(x,list):return [rec(y,m) for y in x]
 if isinstance(x,dict):return {m.get(k,k):rec(v,m) for k,v in x.items()}
 return x
def trans(x, pairs):
 if isinstance(x,str):
  for a,b in pairs:x=x.replace(a,b)
  return x
 if isinstance(x,list):return [trans(y,pairs) for y in x]
 if isinstance(x,dict):return {k:trans(v,pairs) for k,v in x.items()}
 return x
def dedup(x):return list(dict.fromkeys(x))
def mapping(x):return rec(x,{**clmap,**pmap,**TYP,'arcane_power':'divine_energy','divine_power':'divine_energy','arcane_charges':'divine_energy','runic_power':'soul_essence','spirit':'soul_essence','energy':'focus','ki':'stamina','inspiration':'divine_energy'})
DE={}
for i,x in zip(classes,CL):DE[x[0]]=x[1]
for i,x in zip(ids,PEO):DE[x[0]]=x[1]
w('damage_types',types)
for n in ['balancing','rarity','character_rules','combat_rules','generation','progression','market','fame']:
 d=mapping(c(n))
 if n=='combat_rules': d.update(basic_name='Bronze Strike',basic_type='physical',disarm_types=['physical','piercing'])
 if n=='progression':d['tier_names']=['Petitioner','Initiate','Hero','Demigod','Divine','Ascendant']
 if n=='fame':d['label']='Kleos';d['tiers']=[dict(x,name=y,description=z) for x,y,z in zip(d['tiers'],['Unknown','Laureled','Heroic','Renowned','Immortal'],['An untested pilgrim.','A hero garlanded in laurel.','A name sung in the poleis.','A champion honored at the shrines.','A legend remembered by the gods.'])]
 w(n,d)
# Class and people identities plus explicitly weighted compatibility.
species={}; factions=mapping(c('factions')); factions['factions']={};factions['sets']={}
compat=[]
for idx,(pid,p) in enumerate(zip(ids,PEO)):
 name,de,morph,trad,res,weak,allowed,skin,places=p; allowed=allowed.lower().split()
 subname=['Coastal','Highland','Sanctuary'][idx%3]+' '+trad
 bonuses={res:.08,weak:-.07}
 base=dict(name=name,species=pid,name_pool=pid,allowed_classes=allowed,actual_age_max=100 if idx in [0,4] else 500,portrait_hint=morph,resistances=bonuses,status_resistances={'poisoned':.30,'bleeding':.30} if idx in [14,15] else {},appearance={'skin':wp(skin),'origin':wp(places),'clothes':wp('linen chiton|embroidered peplos|bronze scale armor|leather exomis'),'armor_style':wp('engraved bronze armor|linen and leather protection|woven classical ornament')},subtypes=[dict(id=sl(trad),name=trad.title(),weight=3,forms=wp(morph),traits=morph,portrait_hint=morph,appearance={},resistances={}),dict(id=sl(subname),name=subname.title(),weight=2,forms=wp(morph),traits=morph+' from a secluded sanctuary tradition',portrait_hint=morph,appearance={},resistances={})])
 if idx in [8,11,12,13,14,15]:base['appearance'].update(hair_color=wp('none'),hairstyle=wp('none'),hair_length=wp('none'),facial_hair=wp('none'))
 if idx in [14,15]:base['biological']=False;base['appearance']['body_material']=wp(skin)
 if idx==7:base['appearance']['eye_shape']=wp('one central cyclopean eye')
 if idx==8:base['appearance']['hair_texture']=wp('living serpents');base['appearance']['eye_shape']=wp('serpentine pupil')
 if idx in [11,12]:base['appearance']['wings']=wp('wide feathered wings|dark feathered wings|bronze-toned wings')
 species[pid]=base
 sid='faction_'+pid; stat=statnames[idx%len(statnames)]
 factions['factions'][pid]=dict(id=pid,name=name,description=f'{name}: {trad} of the mythic Aegean. {morph}.',theme=f'{trad}, Greek ornamental bronze',color=['#bf9c56','#2e5696','#82549b','#b96748','#5c937f'][idx%5],bonus_stat=stat,bonus_two=.026,bonus_three=.04,bonus_four=.052,bonus_five=.065,set_id=sid,set_name=name+' Oath',icon_prompt=f'Greek vase emblem representing {morph}, centered isolated bronze relief on gray')
 factions['sets'][sid]=dict(name=name+' Oath',theme=trad,bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},boss_only=True,faction_only=True,faction_id=pid)
 compat.append({'target':'class','when':{'faction':[pid]},'allow':allowed,'weights':{cl:4 if j<3 else 1 for j,cl in enumerate(allowed)}})
# Global appearances retain granular details, replace setting; all nonhuman details explicitly preserved.
appearance=c('appearance')
for key,val in {'origin':'Delphi|Athens|Corinth|Asphodel|Delos|Olympus','clothes':'embroidered linen chiton|bronze scale cuirass|woven peplos|short exomis','armor_style':'bronze muscled cuirass|laminated linen armor|decorated leather','headwear':'none|laurel wreath|bronze circlet|Corinthian helmet','accessory':'olive-wood charm|bronze fibula|small clay votive|woven sash','cultural_symbol':'Greek key|laurel|spiral wave|sun disk','training_background':'temple school|polis militia|local mentor|wandering philosopher','faith':'household shrine|Olympian rites|ancestral observance|private convictions','magic_affinity':'ritual practice|divine inheritance|earth affinity|mundane craft','motivation':'honor a neglected shrine|restore an ancient oath|guide lost travelers|free a captive friend|discover a family legacy'}.items():appearance[key]=wp(val)
w('appearance',appearance);w('species',species);w('factions',factions)
classrows=[]
for cid,x in zip(classes,CL):
 name,de,role,res,typ,visual,attrs,tag=x
 mstat={'tank':'defense','healer':'hp','support':'initiative','controller':'initiative','debuffer':'attack','burst_damage':'attack','damage':'attack','hybrid':'hp','summoner':'attack'}[role]
 metric={'tank':'taken','healer':'healing','support':'uses','controller':'effects','debuffer':'effects','burst_damage':'crits','damage':'damage','hybrid':'damage','summoner':'uses'}[role]
 classrows.append(dict(id=cid,name=name,role=role,secondary_role='support' if role!='support' else 'damage',role_label=role.title(),description=f'{name} wield {visual} and master {tag} techniques of the mythic Aegean.',preferred=attrs.split(),tags=[typ,tag],mastery=[name+' Discipline',metric,mstat],icon='target',portrait_hint=visual,icon_prompt=f'{visual}, isolated centered antique Greek bronze medallion on neutral grey, no letters',gear_recommendation=visual,resource=res,allowed_factions=[p for p,v in species.items() if cid in v['allowed_classes']]))
w('classes',classrows);w('mastery',{x['id']:x['mastery'] for x in classrows});w('compatibility',{'version':1,'rules':compat})
# Resource schema.
definitions=[]
for rid,name,color,mx,start,regen,gain in [('rage','Rage','#d44b3b',10,3,1,1),('stamina','Stamina','#6fbd74',10,7,2,0),('mana','Mana','#618fd2',10,6,2,0),('divine_energy','Divine Energy','#e8bd61',9,4,1,1),('soul_essence','Soul Essence','#a587d6',9,4,1,1),('focus','Focus','#65bebe',10,6,2,0)]:
 definitions.append(dict(id=rid,name=name,color=color,max=mx,start=start,regen=regen,action_gain=gain,description=f'{name} powers specialized mythic combat abilities.',icon_prompt=f'Centered Greek gold-and-{color} emblem for {name}, isolated gray'))
w('combat_resources',{'definitions':definitions,'classes':{x['id']:[x['resource']] for x in classrows},'groups':{'faction':{}},'default':[]})
# Distinct status identities, balanced bounded control.
statuses=mapping(c('status_effects'))
rename={'frozen':'Frostbound','shielded':'Divine Protection','feared':'Terrified','enraged':"Titan’s Rage",'lucid':"Oracle’s Insight",'temporary_immunity':'Immortal Grace','soul_scourge':'Soulbound','mana_drain':'Divine Exhaustion'}
for s in statuses:
 if s['id'] in rename:s['name']=rename[s['id']]
 s['description']=s['name']+': '+('; '.join(f'{k} {v:+.0%}' for k,v in s['mods'].items()) or ('temporary battlefield condition' if not(s['dot'] or s['hot']) else ''))+(f'; {s["dot"]:.1%} HP damage per turn' if s['dot'] else '')+(f'; {s["hot"]:.1%} healing per turn' if s['hot'] else '')+('; next action lost; stun guard prevents loops' if s.get('stun') else '')
 s['icon_prompt']=f'{s["name"]}, Greek ornamental medallion showing this mythic condition, centered on neutral gray, no text'
for sid,name,typ,mods,dot,flags in [('petrified','Petrified','earth',{'defense':.08},0,{'stun':True}),('charmed','Charmed','psychic',{'attack':-.15,'accuracy':-.15},0,{}),('drowning','Drowning','water',{'initiative':-.12},.025,{})]:
 statuses.append(dict(id=sid,name=name,kind='negative',mods=mods,dot=dot,hot=0,stack=1,damage_type=typ,description=name+' temporarily impairs combat performance; petrification uses the shared stun guard.',icon_prompt=f'{name}, centered Greek myth condition medallion, neutral gray',**flags))
w('status_effects',statuses)
# Each class has a dedicated mythic technique set, with varied operations and target/cost/cooldown profiles.
skillnames=[
 'Aspis Edge|Phalanx Lock|Bronze Wall|Olive Shield|Watch of the Gate|Spearline|Shoulder to Shoulder|Aegis Drill|Stone Footing|Shield of Athena|Citadel Stand|Redoubt|Hold the Breach|Guard of Marathon|Bronze Bastion|Shieldmate|Last Rampart',
 'Antborn Blade|Achaean Rush|Bronze Flurry|Oath of the Ants|Heel of the Hero|River Charge|Spear of Dawn|Myrmidon March|Broken Crest|Aegina Valor|Daybreak Thrust|Sword of Peleus|Ant Swarm|Black Pennant|Heroic Echo|Tempered Wrath|Unbroken Cohort',
 'Thermodon Arrow|Scythian Draw|Twin Hunt|Warband Cry|Themiscyra Charge|Moonlit Javelin|Sisterhood|Bronze Recurve|Fury of the Amazons|Riding Wind|Golden Quiver|Steppe Volley|Huntress Oath|Queen’s Challenge|Arrowstorm|Shield Dance|Amazon Legacy',
 'Laconian Spear|Crimson Wall|Spartan Discipline|Eurotas Guard|Bronze Helm|Taygetos March|Dorian Formation|Spartan Bulwark|Oath of the Pass|Scarlet Standard|Hoplite Break|Unyielding Shield|Red Cloak|Laconic Resolve|Sparta’s Wrath|Vanguard Pact|Lion of Laconia',
 'Cypress Shot|Track the Hart|Grove Volley|Artemis Mark|Falcon’s Eye|Boar Spear|Woodland Vigil|Surefooted|Moonlit Ambush|Arrow of Delos|Laurel Quiver|Stag’s Leap|Nemean Pursuit|Wildwood Oath|Silver Hunt|Far Horizon|Unerring Bow',
 'Olympic Palm|Wrestler’s Grip|Palaestra Rush|Disciplined Breath|Oil and Sand|Isthmian Sweep|Iron Shoulder|Knee of Arcadia|Laurel Clinch|Champion’s Poise|Hammer Fist|Sparring Circle|Athlete’s Return|Oath of Olympia|Panhellenic Valor|Marble Sinew|Unbroken Victor',
 'Castalian Sign|Tripod Vision|Whisper of Delphi|Pythian Riddle|Threads of Fate|Augury of Birds|Sacred Smoke|Oracle’s Warning|Mirror of Apollo|Prophetic Dream|Lot of Destiny|Kassandra’s Insight|Veil of Omens|Divine Consultation|Fate’s Turning|Watch of Dodona|Voice of Tomorrow',
 'Libation of Light|Sacred Olive|Purification|Votive Prayer|Temple Blessing|Apollo’s Grace|Hearth Renewal|Laurel Benediction|Altar Vigil|Dawn Hymn|Mercy of Delos|Offering of Honey|Return from Styx|Hestia’s Shelter|Immortal Grace|Temple Keeper|Sanctuary Oath',
 'Sun Disc|Hero’s Aegis|Sacred Sweep|Olympian Oath|Blood of Olympus|Radiant Cleave|Temple Companion|Divine Mantle|Champion’s Mercy|Thunder Crown|Godsteel|Glory of Heroes|Second Dawn|Ambrosial Heart|Heaven’s Verdict|Aegis Bearer|Olympian Resolve',
 'Othrys Hammer|Earthborn Crush|Mountain Breaker|Titan’s Rage|Basalt Hide|Shatter the Crag|Stone Sentinel|Volcanic Core|Age of Titans|Atlas Burden|Wrath of the Titans|Tectonic Roar|Earthshaker|Stoneheart|Titanomachy|Ancient Blood|Colossus',
 'Cloud Spear|Ionian Spark|Stormfront|Thunder Mantle|Forked Lightning|Aegean Gale|Cloud Companion|Eye of Storm|Skyfire|Lightning Veil|Olympian Torrent|Cyclonic Judgment|Tempest Recovery|Storm Pact|Thunderbolt of Zeus|Cloudborn|Sky Dominion',
 'Etna Spark|Ember Lash|Brazier Wave|Fire Sanctuary|Volcanic Pulse|Ashen Brand|Flame Horse|Hephaestian Aura|Magma Surge|Ember Recovery|Chariot of Flames|Inferno of Lemnos|Sacred Rekindling|Forge Heart|Solar Cataclysm|Firewalker|Eternal Brazier',
 'Triton’s Reach|Riptide|Coral Surge|Ocean Ward|Drowning Current|Foam Breaker|Sea Companion|Pearl Shield|Poseidon’s Fury|Current Renewal|Aegean Maelstrom|Tidal Undertow|Siren Rescue|Breaker of Chains|Sea of Storms|Abyss Kin|Ocean’s Breath',
 'Styx Needle|Soul Siphon|Asphodel Wave|Charon’s Toll|Tartarus Chains|Shadow of Erebus|Underworld Pact|Funerary Seal|Soulbound Verdict|Persephone’s Return|Elysian Dusk|Chains of the Dead|Recall of Shade|Hades’ Covenant|River of Oblivion|Ashen Memory|Eternal Passage',
 'Nemean Claw|Sacred Scent|Wild Pack|Animal Bond|Boar’s Wrath|Pelt of Arcadia|Call of the Gryphon|Hunter’s Companion|Labyrinth Beast|Wild Kin|Pegasus Flight|Sacred Stampede|Beast’s Mercy|Pack Instinct|Mythic Menagerie|Keeper of Wilds|Nature’s Oath',
 'Siren Song|Bewitching Glance|Chorus of Charms|Moonlit Veil|Gorgon’s Gaze|Petrifying Curse|Call of the Sirens|Circe’s Mirror|Night’s Enigma|Spell of Renewal|Moonlit Masque|Binding Song|Memory Returned|Hecate’s Key|Irresistible Chorus|Mist Weaver|Eternal Enigma',
 'Forge Tap|Bronze Spark|Anvil Wave|Smith’s Guard|Temper the Flame|Molten Edge|Awaken Automaton|Hephaestus’ Forge|Celestial Alloy|Restorative Craft|Bronze Rain|Living Foundry|Repair the Core|Apprentice Oath|Hammer of Lemnos|Master Artisan|Immortal Alloy',
 'Hermes’ Feint|Silver Footstep|Market Trick|Quick Disguise|Mocking Flourish|Hidden Coin|Messenger’s Bird|Shadow Sandal|Labyrinth Riddle|Stolen Moment|Swiftwind|Mirror Trick|Lucky Escape|Traveller’s Pact|Thief of Omens|Winged Step|God of Crossroads']
SUM=[('bronze_guard','Bronze Guard','divine smith','bronze articulated shield automaton','physical','shield'),('gryphon','Gryphon','beastmaster','eagle head and wings, lion body, gold-brown fur','piercing','damage'),('pegasus','Pegasus Foal','beastmaster','winged adult white horse spirit with feathered wings','divine','heal'),('hellhound','Stygian Hound','soulbinder','dark three-headed hound with ghostly eyes','soul','damage'),('shade','Asphodel Shade','soulbinder','translucent pale spectral humanoid','shadow','damage'),('flame_horse','Flame Horse','pyromancer','bronze horse formed from controlled flames','fire','damage'),('storm_eagle','Storm Eagle','stormcaller','great eagle with electric feathers','lightning','damage'),('coral_sprite','Coral Sprite','tidecaller','aquatic finned spirit made of turquoise water','water','heal'),('siren_echo','Siren Echo','enchantress','ethereal feather-winged siren shade','psychic','damage'),('messenger_bird','Messenger Bird','trickster','swift silver-feathered bird wearing a tiny bronze charm','piercing','damage'),('stone_sentinel','Stone Sentinel','titan warrior','towering articulated marble guardian','earth','shield'),('laurel_spirit','Laurel Spirit','oracle','radiant olive-leaf nature spirit','divine','heal'),('hydra_head','Hydra Head','beastmaster','single green-scaled serpentine hydra head with copper horns','poison','damage'),('minotaur_guard','Labyrinth Minotaur','hoplite','bull-headed muscular humanoid in bronze harness','physical','damage')]
summons=[]
for sid,name,cl,desc,typ,act in SUM:
 skillop={'damage':dict(op='damage',type=typ,power=.72),'heal':dict(op='heal',power=.12),'shield':dict(op='shield',power=.16)}[act]
 summons.append(dict(id=sid,name=name,description=desc,portrait_hint=desc,animation=typ,archetype=sl(cl),duration=3,owner_death='remove',stats={'hp':.39,'attack':.44,'defense':.75,'initiative':.9},damage_type=typ,basic_action=act,basic_power=.65 if act=='damage' else .08,abilities=[],ai_priority='damage' if act=='damage' else 'support',skills=[dict(id='summon_skill_ol_'+sid,name=name+' Gift',description='Signature temporary mythic companion ability.',target='enemy' if act=='damage' else 'ally',category='direct' if act=='damage' else 'support',ap=2,cooldown=2,accuracy=.92,critical=act=='damage',animation=typ,effects=[skillop])]))
w('summons',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':14,'templates':summons})
def D(typ,power,**kw):return dict(op='damage',type=typ,power=power,**kw)
def S(s,d=2,ch=.8):return dict(op='status',status=s,duration=d,chance=ch)
def E(op,power,**kw):return dict(op=op,power=power,**kw)
abilities=[]
def add(cid,name,target,cat,rank,level,ap,cd,effects,res=None,**extra):
 typ=classdata[cid][4]
 labels=[]
 for e in effects:
  op=e['op']; labels.append((f'{e["type"]} ×{e["power"]:.2f}'+(f' (drains {e["lifesteal"]:.0%})' if e.get('lifesteal') else '')+(f' +{e["status_bonus"]["power"]:.0%} against {e["status_bonus"]["status"]}' if 'status_bonus' in e else '')) if op=='damage' else f'{e["status"]} ({e["duration"]} turns, {e["chance"]:.0%})' if op=='status' else f'summon {e["summon"].replace("_"," ")}' if op=='summon' else f'{op.replace("_"," ")} {e.get("stat",e.get("resource",e.get("type","")))} {e["power"]:g}')
 a=dict(id='ol_'+sl(name),name=name,description=name+' — '+'; '.join(labels),category=cat,target=target,rank=rank,level=level,ap=ap,cooldown=cd,max_level=5,accuracy=.94 if target in ['enemy','all_enemies','random_enemies'] else 1,critical=any(e['op']=='damage' for e in effects),effects=effects,tags=[typ,classdata[cid][-1]],weight=1,icon=cat,animation=typ if any(e['op']=='damage' for e in effects) else 'heal' if any(e['op']=='heal' for e in effects) else 'shield' if any(e['op']=='shield' for e in effects) else 'summon' if any(e['op']=='summon' for e in effects) else 'focus',icon_prompt=f'{name}, relief of {classdata[cid][5]}, mythic luminous {typ} motif, one centered emblem on medium gray, no text',classes=[cid],**extra)
 if res:a['resource_costs']={res:max(1,ap)}
 abilities.append(a);return a
summap={sl(x[2]):x[0] for x in reversed(SUM)}
neg={'physical':'exposed','piercing':'bleeding','earth':'earthbind','fire':'burning','lightning':'shocked','water':'drowning','divine':'marked','soul':'soulbound','shadow':'blinded','psychic':'charmed'}
neg['soul']='soul_scourge'
for i,(cid,ns) in enumerate(zip(classes,skillnames)):
 name,de,role,res,typ,visual,attrs,tag=classdata[cid]; ns=ns.split('|'); bad=neg[typ]; support=role in ['healer','support']; tank=role=='tank'; control=role in ['controller','debuffer']; healer=role=='healer'
 patterns=[
 ('enemy','direct',1,1,1,1,[D(typ,1.08+i%4*.025)]),
 ('enemy','control' if control else 'direct',1,1,2,3,[D(typ,.80),S('petrified' if cid=='enchantress' else bad,1 if cid=='enchantress' else 2,.6)]),
 ('all_allies','support',1,4,2,3,[E('heal',.12),S('regenerating',2,1)]) if healer else ('all_enemies','area',1,4,2,3,[D(typ,.60),S(bad,2,.48)]),
 ('all_allies','buff',1,6,2,3,[E('shield',.12),S('guarded',2,1)]) if tank or support else ('self','buff',1,6,1,3,[S('focused' if i%2 else 'enraged',2,1),E('resource',1,resource=res)]),
 ('enemy','debuff',1,8,2,3,[D(typ,.74),S('weakened' if tank else bad,2,.85),E('drain_ap',1)]),
 ('ally','support',2,10,2,3,[E('heal',.19),E('cleanse',1)]) if support else ('enemy','direct',2,10,2,2,[D(typ,1.10,status_bonus={'status':bad,'power':.23},pierce=.10)]),
 ('self','support',2,12,3,5,[E('summon',1,summon=summap[cid])]) if cid in summap else ('ally','support',2,12,2,3,[E('shield',.17),E('cleanse',1)]),
 ('self','passive',2,15,0,0,[E('passive_mod',.07,stat='defense' if tank else 'healing' if healer else 'attack'),E('opening_shield',.08)]),
 ('all_enemies','dot',3,20,3,4,[D(typ,.66),S(bad,3,.75)]),
 ('ally','support',3,22,3,4,[E('heal',.23),S('blessed',2,1)]) if support else ('enemy','direct',3,22,2,3,[D(typ,1.08,lifesteal=.19),S(bad,2,.45)]),
 ('all_enemies','area',3,26,3,4,[D(typ,.75,pierce=.12),D('physical' if typ!='physical' else 'piercing',.18)]),
 ('enemy','control',3,29,3,4,[E('dispel',1),E('drain_resource',2,resource=res),S('silenced',1,.67)]) if control else ('all_allies','buff',3,29,3,4,[S('inspired',2,1),S('focused',2,1)]),
 ('ally','support',4,32,3,5,[E('revive',.24),E('heal',.08)]) if support or cid in ['divine_champion','soulbinder','tidecaller'] else ('self','buff',4,32,2,4,[E('shield',.2),E('heal',.12),E('cleanse',1)]),
 ('self','passive',4,38,0,0,[E('round_heal',.012),E('team_attack',.025)]) if healer or support else ('self','passive',4,38,0,0,[E('passive_type',.09,type=typ),E('counter',.10 if tank else .07)]),
 ('all_enemies','area',5,45,4,5,[D(typ,.92,status_bonus={'status':bad,'power':.20}),S(bad,2,.72)]) if not support else ('all_allies','support',5,45,4,5,[E('heal',.21),E('cleanse',1),E('shield',.1)]),
 ('self','passive',5,55,0,0,[E('survive',.12),E('passive_mod',.055,stat='defense' if tank else 'initiative')]),
 ('self','passive',6,65,0,0,[E('passive_reflect',.05),E('passive_mod',.07,stat='hp')]) if tank else ('self','passive',6,65,0,0,[E('passive_type',.09,type=typ),E('passive_mod',.05,stat='status_accuracy' if control else 'healing' if healer else 'attack')])]
 for idx,(nm,pat) in enumerate(zip(ns,patterns)):
  a=add(cid,nm,*pat,res=None if pat[1]=='passive' else res)
  # Some techniques depend on ancestry as well as class. Never restrict entry-level repertoire.
  if idx==14 and i%3==0:
   a['factions']=[p for p,v in species.items() if cid in v['allowed_classes']][:2]
# Explicit distinct deity rewards; favor remains separate from combat resources.
patronrows=[
 ('Zeus','lightning','attack',.04,'crit',.018,'stormcaller','Thunder Sovereign', 'A thunder-bearing sky god who tests justice and hospitality.'),
 ('Hera','divine','defense',.035,'status_resistance',.025,'priest','Queen’s Sanctuary','The guardian of sovereignty, marriage and solemn oaths.'),
 ('Poseidon','water','attack',.035,'status_accuracy',.022,'tidecaller','Ocean Sovereign','The earth-shaking lord of tides and the sea.'),
 ('Hades','soul','attack',.035,'crit',.018,'soulbinder','Stygian Covenant','The ruler of the dead and riches below the earth.'),
 ('Athena','divine','defense',.04,'accuracy',.02,'hoplite','Strategic Aegis','The protector of wisdom, craft and disciplined strategy.'),
 ('Ares','physical','attack',.04,'crit',.02,'titan_warrior','War God’s Fury','The restless patron of conflict, courage and battle fury.'),
 ('Apollo','divine','hp',.035,'accuracy',.022,'priest','Lyre of Healing','The radiant patron of prophecy, music and healing.'),
 ('Artemis','piercing','initiative',.035,'evasion',.018,'hunter','Silver Bow Covenant','The protector of wild places, archery and independence.'),
 ('Aphrodite','psychic','hp',.03,'status_accuracy',.025,'enchantress','Rose of Cythera','The patron of attraction, affection and relational harmony.'),
 ('Hermes','piercing','initiative',.04,'evasion',.018,'trickster','Fleet Herald','The messenger of gods and protector of roads and commerce.'),
 ('Hephaestus','fire','defense',.04,'status_resistance',.02,'divine_smith','Olympian Forging','The divine smith whose skill shapes metal and living creations.'),
 ('Dionysus','psychic','initiative',.035,'status_accuracy',.022,'enchantress','Festival of Riddles','The god of theater, celebration and unpredictable transformation.'),
 ('Demeter','earth','hp',.04,'status_resistance',.018,'beastmaster','Golden Harvest','The nurturing keeper of grain, seasons and fertile earth.'),
 ('Hestia','divine','defense',.03,'status_resistance',.025,'priest','Hearth’s Embrace','The steady keeper of domestic fires and sanctuary.'),
 ('Hecate','shadow','attack',.03,'status_accuracy',.025,'soulbinder','Crossroads of Night','The guardian of crossroads, magic and mysteries.'),
 ('Persephone','soul','hp',.035,'status_resistance',.022,'soulbinder','Spring from Styx','The queen whose return brings life to the world above.')]
patrons=[]
for idx,(name,typ,stat,bonus,stat2,bonus2,cid,abil,desc) in enumerate(patronrows):
 pid=sl(name); res=classdata[cid][3]
 effects=[E('heal',.17),S('regenerating',2,1)] if pid in ['apollo','demeter','persephone','hestia'] else [E('shield',.18),S('blessed',2,1)] if pid in ['hera','athena','hephaestus'] else [D(typ,1.15,lifesteal=.18)] if pid=='hades' else [D(typ,.95),S('charmed' if typ=='psychic' else 'shocked' if typ=='lightning' else 'marked',2,.7)]
 ally=effects[0]['op']!='damage'
 a=add(cid,abil,'ally' if ally else 'enemy','support' if ally else 'direct',3,20,3,4,effects,res,patrons=[pid],min_favor=150)
 patrons.append(dict(id=pid,name=name,description=desc,bonuses={stat:bonus,stat2:bonus2},icon_prompt=f'Classical sculptural portrait medallion of {name} and sacred attribute, antique gold on grey, centered',ability_id=a['id'],ability_threshold=150,synergy={'stat':stat,'power':.025,'min_members':2}))
w('patrons',{'enabled':True,'label':'Patron','progress_label':'Divine Favor','max_favor':1000,'points':{'win':6,'campaign':8,'boss':12,'raid':18,'challenge':12},'tiers':[{'threshold':a,'multiplier':b,'name':n} for a,b,n in [(0,.25,'Initiate'),(50,.5,'Devotee'),(150,.75,'Laureled'),(350,1,'Favored'),(700,1.25,'Blessed')]],'patrons':patrons})
w('abilities',abilities)
# Ancient Greek names with culturally bound bynames, never free-form LLM names.
female='Agathe Aglaia Aigle Aithra Akeso Alkestis Alkione Alkippe Alkmaia Ampharete Andromeda Antheia Antigona Arete Argope Ariadne Artemisia Aspasia Astyoche Atalante Berenike Bionda Charikleia Chryse Chrysanthe Damarete Damaris Damarista Delia Dione Doris Eirene Elate Elektra Elpis Erato Eudora Eudoxia Eukleia Eumelia Euphemia Eurydike Galene Glauke Hagne Hekabe Helle Hermione Hestiaia Hipparete Ianthe Iaso Ione Ismene Kallianeira Kalliope Kalliste Kalyptra Klearete Kleio Kleone Kleopatra Korinna Kyrene Laodike Leaina Letoia Lysandra Lysimache Lysippe Maia Melanippe Melissa Myrine Myrtale Nikaia Nikarete Niko Nymphodora Oinone Olympia Oreithyia Phaidra Phanessa Philomela Phoibe Polydora Rhodanthe Rhodope Sappho Semele Sophia Thaleia Theano Thekla Timarete Timandra Xanthe Zenodora'.split()
male='Agathon Agelaios Agis Aineias Aischines Akestor Alexandros Alexion Alkaios Alkandros Alkimos Amarantos Anaxagoras Aniketos Antenor Antiochos Apollonios Aratos Archippos Aristeides Aristion Aristokles Ariston Aristoteles Astakos Bion Brasidas Chairon Chariton Chares Chrysippos Damianos Damokles Dareios Deinias Demetrios Dikaios Diodoros Diogenes Diokles Dion Dionysios Doros Drakon Echelos Epikrates Erasmos Euboulos Eudoros Euandros Eukles Eumelos Euphorion Euthymos Gorgias Hegesias Hermon Heron Hieron Hipparchos Hippias Iason Idomeneus Ion Isagoras Isandros Kallias Kallikles Kallisthenes Kimon Kleandros Kleitos Kleon Kleonymos Krateros Kritias Ktesias Kyros Leandros Leontios Leukon Lykon Lysandros Lysias Machaon Menandros Menekles Miltiades Mneson Myron Nearchos Neokles Nikandros Nikias Nikostratos Olympos Onesimos Orestion Pammenes Phaidros Phaon Philandros Philon Phokion Phormion Pleistos Polydeukes Ptolemaios Rhodon Simmias Sokrates Solon Sostratos Stephanos Straton Telemachos Theagenes Themistion Theokritos Theron Timaios Timon Xenon Xenokrates Xenophon Zenon'.split()
by='Aigaios Argaios Attikos Boiotios Chalkidios Chios Delios Delphios Dorikos Eleusinios Epeirotes Eretrios Euboios Hellespontios Iasonides Ikarianos Ionikos Kadmeios Karystios Kephallen Kithaironios Knossios Korinthios Kydonios Kyklades Kyrenaios Lakedaimonios Lakon Lemnios Lokrios Makedonios Megareus Milesios Mykenaios Naxios Olympios Olynthios Orchomenios Parians Phokikos Pylaios Pylios Rhodios Salaminios Samiotes Sikyonios Skyrios Spartiates Syrakousios Tegeates Thessalos Thraikos Troizinios Zakynthios'.split()
roots=[('Aegis','Agla','Doro'),('Aster','Themo','Kallo'),('Aether','Ourano','Nephelo'),('Othry','Litho','Atlas'),('Thermo','Myr','Lyko'),('Drako','Gaio','Kadm'),('Hipp','Kenta','Peli'),('Mono','Bronte','Argyro'),('Ophi','Serp','Sthen'),('Pano','Silen','Nysa'),('Daphne','Nai','Anth'),('Seira','Melos','Ligy'),('Aello','Ptero','Podar'),('Thalasso','Nereo','Kyma'),('Aspho','Styg','Ereb'),('Chalko','Techn','Tal')]
pools={}
for ix,pid in enumerate(ids):
 rr=roots[ix]; ef=[a+b for a in rr for b in ['a','eia','ine','ara','ione','issa','elia','essa','anthe','arete']]; em=[a+b for a in rr for b in ['os','on','ios','andros','akos','ides','eon','archos','ykos','menos']]
 f=dedup(female[(ix*6)%60:][:35]+ef) if ix<6 else ef+female[ix:ix+15]
 m=dedup(male[(ix*7)%80:][:35]+em) if ix<6 else em+male[ix:ix+15]
 if ix in [0,4]:f=dedup(female+ef);m=dedup(male+em)
 last=dedup([a+'ides' for a in rr]+[a+'genos' for a in rr]+[a+'phoros' for a in rr]+by[ix:ix+24]+[a+' of '+b for a in ['House','Kin'] for b in peodata[pid][-1].split('|')])
 pools[pid]={'first':dedup(f+m),'first_female':f,'first_male':m,'first_nonbinary':dedup(f[:15]+m[:15]),'last':last,'alias':['The Laurel','The Wanderer','The Votary'],'naming_convention':f'{peodata[pid][0]} use ancient Greek-inspired given names and ancestry/place bynames, never modern surnames.'}
write('names/names.json',{'pool_policy':'strict','first':female+male,'last':by,'alias':['The Laurel','The Wanderer','The Votary'],'pools':pools})
# Campaign landscape and handcrafted narrative routes.
SC=[
 ('sanctuary','Pilgrim Sanctuary','white marble stoa, bronze votive offerings and shaded olive courtyard'),
 ('delphi','Oracle of Delphi','mountain sanctuary with Doric columns above a wooded ravine'),
 ('athens','Athens Acropolis','hilltop marble temples and sunlit terracotta roofs beneath a blue sky'),
 ('crete','Labyrinth of Crete','deep stone labyrinth, bull reliefs and alternating torchlit passages'),
 ('aegean','Aegean Isles','bright sea between rocky mythic islands and distant triremes'),
 ('siren_cliffs','Siren Cliffs','steep white cliffs above foaming blue breakers and distant wrecks'),
 ('pelion','Sacred Grove of Pelion','ancient olive and cypress grove with nymph springs'),
 ('ocean_court','Ocean Court','underwater coral palace with shafts of sunlight and marble arches'),
 ('styx','Banks of the Styx','dark slow river and stone steps descending into the underworld'),
 ('asphodel','Fields of Asphodel','pale flowering meadows under violet dusk among ancient stones'),
 ('tartarus','Tartarus','volcanic abyss, deep chasms and immense bronze prison gates'),
 ('othrys','Mount Othrys','mountain fortress and storms over giant stone monuments'),
 ('etna','Forge of Mount Etna','glowing volcanic forge with giant bronze mechanisms'),
 ('olympus','Olympian Court','monumental marble palace above gold-lit cloudbanks'),
 ('delos','Island of Delos','sunlit marble sanctuary, lions of stone and bright sea beyond'),
 ('sparta','Spartan Training Grounds','wide open exercise yard surrounded by red-cloaked bronze statues'),
 ('thebes','Ruins of Cadmea','weathered palace foundations and carved dragon-tooth gate'),
 ('gorgon_isle','Gorgon Isle','ancient stone statuary and serpentine reliefs beside windswept shores'),
 ('strophades','Strophades','storm-beaten islands, steep crags and scattered shrine ruins'),
 ('elysium','Elysian Garden','luminous evergreen gardens beside quiet marble fountains'),
 ('olympian_forge','Olympian Forge','divine forge above cloudbank with bronze anvils and glowing wheels'),
 ('market','Agora','open marble marketplace with colorful awnings and amphorae'),
 ('titan_gate','Titan Gate','colossal broken gate beneath a towering basalt mountain'),
 ('zeus_vault','Vault of Thunder','celestial vault with storm-light reflected from gold marble'),
 ('acropolis_tower','Ascension of Olympus','terraced celestial stair winding toward a distant palace'),
 ('corinth','Corinth Harbor','bronze-toned harbor, carved ships and a pale marble temple')]
sceneids=[x[0] for x in SC]; scenenames=dict((x[0],x[1]) for x in SC); scenemap=dict(zip(rd('config/theme.json')['theme']['scenes'],sceneids))
# Explicit saga, combat mission arcs; random opponents retain original local identities.
chapters=[
 ('oracle_delphi','The Oracle of Delphi','A broken tripod has scattered divine messages into mortal hands. A pilgrim band must establish its own truth rather than submit to the first oracle it hears.','delphi',[
 ('Votive Dispute','Two rival petitioners claim the same bronze offering; settle their champions before the oracle opens.'),
 ('Castalian Spring','Guard the spring while messengers locate a missing prophetic fragment.'),
 ('Pythian Riddle','The sanctuary tests whether the band can distinguish courage from pride.'),
 ('Broken Tripod','Defend the sacred court from agents stealing prophetic bronze.'),
 ('Voice Beneath the Mountain','A monstrous guardian blocks the forgotten passage beneath Delphi.')]),
 ('labyrinth_crete','The Labyrinth of Crete','The old labyrinth has awoken, its paths rearranged by a bronze seal once entrusted to the divine smith.','crete',[
 ('Knossos Gate','Win entry past the keeper of the royal bronze key.'),
 ('Thread of Theseus','Recover a trail marker before the corridors shift again.'),
 ('Bull Relief','Face guardians of the carved bull shrine.'),
 ('Hall of Echoes','Dispel the spectral echoes gathered around the sealed door.'),
 ('Heart of the Labyrinth','The Minotaur challenges the band at the final turning.')]),
 ('forgotten_islands','Islands of the Forgotten','A missing divine envoy has left fragments of an oath on islands no chart remembers.','aegean',[
 ('Shores of Delos','Land on the sacred island and confront the oath-breakers.'),
 ('Garden of Stone','Seek the missing fragment among statues left by a Gorgon.'),
 ('Feathered Watch','Negotiate passage with guardians of the high cliffs.'),
 ('Sirens’ Beacon','Break the enchantment surrounding a deserted lighthouse.'),
 ('Talos Awakens','The brazen guardian of the island mistakes pilgrims for invaders.')]),
 ('seven_seas','Wrath of the Seven Seas','The shattered seal has reached the Ocean Court; rival currents now threaten the islands and drowned sanctuaries.','ocean_court',[
 ('Triton Envoys','Earn the trust of emissaries from the sea.'),
 ('Coral Passage','Protect a reef shrine from corrupted spirits.'),
 ('The Narrow Strait','Survive the watchers of a dangerous crossing.'),
 ('Foaming Abyss','Deliver an offering below the whirlpool.'),
 ('The Many-Throated Storm','The Hydra guards a final fragment hidden by the currents.')]),
 ('underworld','Descent into the Underworld','The band follows the lost divine seal down the Styx. An oath can be fulfilled only if the memories of the dead remain their own.','styx',[
 ('Charon’s Fare','Secure a respectful passage to the far bank.'),
 ('Asphodel Vigil','Defend shades from a shadow that steals their names.'),
 ('Garden of Persephone','Recover a blessing from the garden of returning life.'),
 ('Iron Gates','Challenge the jailers of a forgotten prison.'),
 ('Hound at the Threshold','Cerberus bars the return to daylight.')]),
 ('awakening_titans','The Awakening of the Titans','Ancient wards weaken at Mount Othrys. The seal is not a weapon but a covenant the Titans demand be restored.','othrys',[
 ('Sundered Mountain','Climb the unstable pass guarded by descendants of the Titans.'),
 ('Cinder Workshop','Recover a cracked bronze hinge from the divine forge.'),
 ('Prison of Winds','Protect the wardens as the mountain storms gather.'),
 ('Colossus Steps','Defeat the guardians of the gigantic prison gate.'),
 ('Cronus’ Shadow','Face the first remnant of an ancient Titan’s power.')]),
 ('war_olympus','War for Olympus','A cosmic storm rises over Olympus as divine factions disagree over the meaning of the renewed covenant. The band must defend the freedom of mortal and immortal alike.','olympus',[
 ('Court Divided','Meet the champions of rival celestial houses.'),
 ('Hearth of Hestia','Protect the neutral sanctuary where envoys may gather.'),
 ('Thunder Vault','Reclaim the storm seal from renegade guardians.'),
 ('Broken Heaven','Stand on the stair while Typhon gathers the last tempest.'),
 ('The Covenant Renewed','Defeat Typhon and return the celestial covenant to its rightful custodians.')])]
BOS=[
 ('python','Python','delphi','soulbinder','underworld_shades','serpentine dragon spirit with coiled scaled body and glowing eyes','poison'),
 ('minotaur','Minotaur','crete','titan_warrior','titanborn','bull-headed giant with powerful human torso, horns and bronze harness','physical'),
 ('medusa','Medusa','gorgon_isle','enchantress','gorgons','Gorgon with live serpent hair and stone-statue silhouette','psychic'),
 ('talos','Talos','crete','divine_smith','divine_automata','colossal bronze automaton with blazing joints','fire'),
 ('scylla','Scylla','ocean_court','tidecaller','tritons','marine chimera with six serpentine necks, claws and coral scales','water'),
 ('hydra','Lernaean Hydra','ocean_court','beastmaster','centaurs','many-headed green scaled hydra, no human body','poison'),
 ('cerberus','Cerberus','styx','soulbinder','underworld_shades','three-headed colossal dark hound at the bronze gate','soul'),
 ('chimera','Chimera','etna','pyromancer','cyclopes','lion body, goat head and serpent tail, fiery mane','fire'),
 ('polyphemus','Polyphemus','aegean','titan_warrior','cyclopes','massive giant with exactly one central eye and boulder mace','earth'),
 ('charybdis','Charybdis','siren_cliffs','tidecaller','tritons','whirlpool sea monster with concentric jaws and immense aquatic form','water'),
 ('cronus','Cronus','tartarus','titan_warrior','titanborn','ancient colossal Titan with dark bronze crown and timeworn stone armor','earth'),
 ('typhon','Typhon','olympus','stormcaller','titanborn','monumental storm giant with serpent lower limbs and hurricane wings','lightning')]
oldboss=c('bosses');oldraid=c('raids');bossmap={b['id']:'dungeon_'+x[0] for b,x in zip(oldboss,BOS)}
setmap={b['set_id']:x[0]+'_relics' for b,x in zip(oldboss,BOS)}
oldset=c('gear_rules')['sets'];raidnames=['The Gorgon’s Garden','Wrath of the Labyrinth','Seas of Chaos','The Forge Colossus','Underworld Gates','Titanomachy','Ascension of Olympus']
raidids=['gorgon_garden','labyrinth_wrath','seas_chaos','forge_colossus','underworld_gates','titanomachy','olympian_ascension']
raidmap={r['id']:name for r,name in zip(oldraid,raidids)}
setmap.update({r['set_id']:name+'_set' for r,name in zip(oldraid,raidids)})
setmap.update({'eternity_spire':'ascension_set','wayfarer_mark':'hero_mark'})
for old,new in pmap.items():setmap['faction_'+old]='faction_'+new
bosses=[]
for i,(old,b) in enumerate(zip(oldboss,BOS)):
 sid,name,scene,cl,pid,visual,typ=b
 # Ensure boss faction matches role; Hydra body is authored independently of group template.
 if cl not in species[pid]['allowed_classes']:pid=next(p for p,v in species.items() if cl in v['allowed_classes'])
 minpid=ids[(i+3)%16];mincl=species[minpid]['allowed_classes'][0]
 phases=[dict(name='Awakening '+name,threshold=1.,mechanic='shield',power=.065,description=f'{name} gains a 6.5% barrier every third turn.',telegraph='A barrier gathers every third turn.',defense=1.04,attack=1.,initiative=1.,theme=typ)]
 phase2=['debuff','strike','debuff','repair','drain','summon','summon','pulse_debuff','strike','resource_drain','summon','pulse_debuff'][i]
 phase3=['pulse','strike','feedback','purge','pulse','summon','pulse_debuff','pulse','strike','drain','pulse_debuff','pulse'][i]
 for j,(mechanic,threshold) in enumerate([(phase2,.66),(phase3,.33)]):
  power={'shield':.07,'repair':.07,'purge':1,'debuff':1,'pulse_debuff':.045,'pulse':.055,'strike':.075,'drain':.045,'feedback':.06,'resource_drain':1,'summon':1}[mechanic]
  ph=dict(name=('Fury of ' if j==0 else 'Last Trial of ')+name,threshold=threshold,mechanic=mechanic,power=power,description=f'{name} invokes {mechanic.replace("_"," ")} every third turn.',telegraph=f'Prepare for {mechanic.replace("_"," ")} every third turn.',defense=1.06 if j==0 else .91,attack=1.06 if j==0 else 1.14,initiative=1.04 if j==0 else 1.08,theme=typ,damage_type=typ)
  if mechanic in ['debuff','pulse_debuff']:ph['status']='petrified' if sid=='medusa' else 'drowning' if typ=='water' else 'weakened'
  if mechanic=='summon':ph['summon']='hydra_head' if sid=='hydra' else 'hellhound' if sid=='cerberus' else 'stone_sentinel'
  if mechanic=='resource_drain':ph['resource']='mana'
  phases.append(ph)
 bosses.append(dict(id='dungeon_'+sid,name=name,description=f'{name}, legendary guardian of {scenenames[scene]}. {visual}.',background=scene,color=['#bf9c56','#325c91','#815298','#b96b4a'][i%4],archetype=cl,faction_id=pid,rank=max(2,min(6,2+i//2)),level=min(140,5+i*11),hp_factor=2.05+i*.025,attack_factor=.91+i*.01,minion_archetype=mincl,minion_faction_id=minpid,portrait_hint=visual,set_id=sid+'_relics',set_name=name+' Relics',resistances={typ:.16,'divine' if typ!='divine' else 'shadow':-.09},phases=phases,gender='female' if sid in ['medusa','scylla','charybdis'] else 'male',minion_gender='male'))
w('bosses',bosses)
bossBy={x['id'].removeprefix('dungeon_'):x for x in bosses}; endings=['python','minotaur','talos','hydra','cerberus','cronus','typhon']
campaign=[]
used=set()
for ci,(chid,name,story,scene,missions) in enumerate(chapters):
 rows=[]
 for mi,(mname,mstory) in enumerate(missions):
  level=1+ci*16+mi*3;rank=max(min(6,1+ci//2+(mi==4)),next(x['rank'] for x in c('rarity') if x['max_level']>=level));size=min(5,2+ci//2+(mi>=2))
  setting=scene
  if ci==2:setting=['delos','gorgon_isle','strophades','siren_cliffs','crete'][mi]
  if ci==4:setting=['styx','asphodel','elysium','tartarus','styx'][mi]
  enc=[]
  for j in range(size):
   pid=ids[(ci*5+mi*3+j*7)%16]; cl=species[pid]['allowed_classes'][(mi+j)%len(species[pid]['allowed_classes'])]
   gender='female' if (j+mi)%2 else 'male';pool=pools[pid]; f=pool['first_'+gender][(ci*5+mi+j*5)%len(pool['first_'+gender])];last=pool['last'][(ci*3+mi+j)%len(pool['last'])]; fullname=f+' '+last
   if fullname in used:fullname=f+' '+pool['last'][(ci*3+mi+j+9)%len(pool['last'])]
   used.add(fullname)
   enc.append(dict(name=fullname,faction_id=pid,archetype=cl,appearance=f'adult {gender}, {species[pid]["portrait_hint"]}; {classdata[cl][5]}',level=max(1,level-j%2),gender=gender))
  row=dict(id=sl(mname),name=mname,story=mstory,rank=rank,level=level,size=size,reward=8+ci*12+mi*3,background=setting,difficulty='normal' if ci<4 else 'hard',round_limit=48+ci*3,encounter=enc)
  if mi==4:
   b=bossBy[endings[ci]]; enc[0]=dict(name=b['name'],faction_id=b['faction_id'],archetype=b['archetype'],appearance=b['portrait_hint'],level=level,gender=b['gender'],resistances=b['resistances']);row['boss']=dict(hp_factor=1.18+ci*.035,attack_factor=.91+ci*.01,phases=b['phases'])
  rows.append(row)
 campaign.append(dict(id=chid,name=name,story=story,color=['#b99964','#396395','#9a5c42'][ci%3],background=scene,missions=rows))
w('campaign',campaign)
raids=[]
for i,(old,rid,name) in enumerate(zip(oldraid,raidids,raidnames)):
 b=bosses[[2,1,9,3,6,10,11][i]];scene=b['background']; stages=[]
 for j,s in enumerate(old['stages']):
  st=mapping(s); st.update(id=rid+'_stage_'+str(j+1),name=['Sanctuary Approach','Trial of the Wardens','Guardian Chamber','Covenant Trial'][j%4],description=f'{name}: traverse {scenenames[scene]} and confront its mythic wardens.',background=scene)
  if 'boss_id' in st:st['boss_id']=b['id']
  stages.append(st)
 raids.append(dict(id=rid,name=name,description=f'A coordinated trial within {scenenames[scene]} culminating in the legendary {b["name"]}.',background=scene,color=b['color'],set_name=name+' Relics',set_id=rid+'_set',reward=old['reward'],stages=stages))
w('raids',raids)
# Reuse non-setting-specific rules, but replace every key and content reference to the authored world.
pairs=[('Arcane Realms','Legends of Olympus'),('Aetherglass Accord','Olympian Covenant'),('Aetherglass','Olympian'),('Eldervale','the mythic Aegean'),('Wayfarer','Pilgrim'),('wayfarer','pilgrim'),('Guild','Sanctuary'),('guild','sanctuary'),('aether','divine'),('Aether','Divine'),('runic','engraved'),('Runic','Engraved'),('fantasy','mythic Greek'),('Fantasy','Mythic Greek'),('arcane','sacred'),('Arcane','Sacred'),('crystal','marble'),('Crystal','Marble'),('violet and dark green','bronze and terracotta'),('dragon','serpent'),('Dragon','Serpent')]
world=rec(mapping(c('world_rules')),{**scenemap,**setmap,**bossmap,**raidmap})
world=trans(world,pairs)
world['default_scene']='delphi'
world['tower']['set_name']='Ascension of Olympus';world['tower']['set_id']='ascension_set'
for i,band in enumerate(world['tower']['bands']):
 s=SC[[0,2,6,16,8,10,12,24][i]];band[:2]=[s[1]+' Trial',f'Ascend through the {s[1]} and contend with its champions.'];band[-1]=s[0]
world['tower']['compositions']=[dedup(x) for x in world['tower']['compositions']]
world['bounty'].update(set_name='Hero’s Mark',set_id='hero_mark',adjectives=['Bronze','Laurel','Crimson','Sea-born','Stygian','Golden','Olympian','Spear-bearing'],nouns=['Pilgrims','Champions','Oathkeepers','Hoplites','Envoys','Guardians','Heralds','Seekers'],backgrounds=sceneids[:16],lead_classes=['hoplite','oracle','myrmidon','hunter','divine_champion'])
expids=['olive_harvest','bronze_caravan','agora_trade','sea_relics','delphi_archives','olympus_envoys','lemnos_exchange']
for x,n,sid in zip(world['expeditions'],expids,['pelion','othrys','market','ocean_court','delphi','olympus','etna']):
 x.update(id=n,name=n.replace('_',' ').title(),description=f'Assist the pilgrims’ covenant at {scenenames[sid]}.',background=sid)
world['relationships']['training_routes']=['delphi_archives','lemnos_exchange']
world['challenges'].update(limited_name='Laurel Trial',limited_description='Win an exhibition with no hero above four stars.',allegiance_name='Ancestral Covenant',allegiance_description='Include at least two champions of the featured people.')
world['scene_conditions']={'etna':dict(name='Volcanic Heat',description='Both teams begin weakened by the forge heat.',status='weakened',duration=1),'ocean_court':dict(name='Sea Pressure',description='The deep currents slow both teams.',status='slowed',duration=1),'pelion':dict(name='Sacred Grove',description='The grove grants brief regeneration.',status='regenerating',duration=2),'olympus':dict(name='Divine Light',description='Olympian radiance blesses both teams.',status='blessed',duration=1)}
world['quests']['rotation_salt']='olympus-covenant'
for group in [*world['quests']['daily_groups'],*world['quests']['weekly_groups']]:
 for q in group:q['name']='Olympian '+q['label']
w('world_rules',world)
# Material/crafting and equipment schema: symbolic ids are intentionally stable so engine rewards remain generic.
gear=rec(mapping(c('gear_rules')),{**setmap,**bossmap,**raidmap})
gear['sets']={};gear['sets'].update(factions['sets'])
regularsets=['Bronze Phalanx','Frost of Othrys','Olive Protector','Stygian Covenant','Aegis of Olympus','Flame of Etna','Dragon-Tooth Oath','Asphodel Sentinel','Temple Guardian','Delphic Wisdom','Artemis Hunt','Storm of Zeus','Soul of Styx','Crimson Myrmidon','Winged Herald','Atlas’ Burden','Spirit of Pelion','Ocean Covenant','Smith of Lemnos','Golden Laurels']
for (sid,s),name in zip(list(oldset.items())[:20],regularsets):gear['sets'][sid]=dict(s,name=name,theme='engraved bronze, marble and '+name.lower())
for b in bosses:
 src=oldset[next(k for k,v in setmap.items() if v==b['set_id'])];gear['sets'][b['set_id']]=dict(src,name=b['set_name'],theme=b['portrait_hint'])
for r in raids:
 src=oldset[next(k for k,v in setmap.items() if v==r['set_id'])];gear['sets'][r['set_id']]=dict(src,name=r['set_name'],theme='Olympian bronze relief of '+r['name'])
for sid,n in [('ascension_set','Ascension of Olympus'),('hero_mark','Hero’s Mark')]:gear['sets'][sid]=dict(oldset[next(k for k,v in setmap.items() if v==sid)],name=n,theme='gold laurel on white marble')
names={
 'steel_sword':'Bronze Xiphos','moon_sword':'Selene Xiphos','iron_greatsword':'Titan’s Blade','runed_greatsword':'Thunderforged Blade','shadow_dagger':'Stygian Ritual Dagger','leaf_dagger':'Olive Leaf Dagger','iron_axe':'Achaean Axe','silver_axe':'Argive Axe','double_axe':'Minoan Labrys','war_mace':'Knotted Bronze Mace','stone_hammer':'Cyclopean Hammer','guard_spear':'Dory Spear','thorn_halberd':'Thunderforged Spear','woodland_bow':'Cypress Bow','moon_bow':'Bow of Artemis','oak_crossbow':'Gastraphetes','crystal_staff':'Delphic Scepter','root_staff':'Olive Staff','silver_wand':'Silver Oracle Rod','ember_wand':'Hephaestian Rod','rune_fist':'Pankration Wraps','wood_shield':'Argive Aspis','rune_shield':'Aegis of Athena','crystal_focus':'Marble Votive','amber_focus':'Amber Libation Bowl','wild_totem':'Sacred Laurel','arcane_grimoire':'Oracle Tablet','ancient_relic':'Golden Fleece','steel_helm':'Corinthian Helm','rune_helm':'Helm of the Underworld','dragon_helm':'Spartoi Crown','shadow_hood':'Stygian Veil','silk_hood':'Linen Mantle','forest_hood':'Laurel Crown','leather_jerkin':'Leather Exomis','silk_vest':'Woven Chiton','chain_tunic':'Linothorax','scale_jerkin':'Bronze Scale Corselet','plate_cuirass':'Bronze Muscled Cuirass','mithril_cuirass':'Olympian Cuirass','arcane_robe':'Oracle Peplos','grove_robe':'Nymph’s Robe','ember_robe':'Forge Tunic','bronze_bracer':'Bronze Vambrace','rune_bracer':'Athena’s Bracers','leather_bracer':'Leather Arm Guard','leather_gloves':'Wrestler Wraps','woven_gloves':'Oracle’s Gloves','scale_gloves':'Triton Gauntlets','iron_greaves':'Bronze Greaves','silk_leggings':'Linen Leggings','mithril_greaves':'Olympian Greaves','travel_boots':'Travel Sandals','rune_boots':'Sandals of Hermes','forest_boots':'Hunt Sandals','wayfarer_cloak':'Pilgrim’s Chlamys','shadow_cloak':'Shade Cloak','woodland_cloak':'Amazon Mantle','star_cloak':'Wings of Icarus','silver_ring':'Silver Signet','ruby_ring':'Ares Signet','moonstone_ring':'Selene Ring','emerald_ring':'Demeter Signet','obsidian_ring':'Hades Signet','laurel_pendant':'Laurel Pendant','moon_talisman':'Hecate Talisman','sun_medallion':'Apollo Medallion','grove_totem':'Sacred Olive Branch','crystal_relic':'Titan’s Heart'}
material_names=['Bronze Ore','Silver Ore','Divine Alloy','Volcanic Obsidian','Tanned Hide','Sacred Linen','Cypress Wood','Automaton Core','Olympian Essence','Stygian Essence','Hydra Scales','Divine Crystals','Asphodel Herbs','Precious Gems','Ruby Shard','Sapphire Shard','Emerald Shard','Garnet Shard','Moonstone','Aegis Seal','Oracle Seal','Hermes Seal','Spartan Seal','Divine Seal','Ambrosial Essence','Etna Ember','Othrys Frost','Olympian Essence Shard','Hephaestian Inscription','Boreas Inscription','Artemis Inscription','Ares Inscription','Apollo Inscription','Athena Inscription','Hades Inscription','Poseidon Inscription','Hecate Inscription','Persephone Inscription']
for v,name in zip(gear['material_definitions'],material_names):
 v.update(name=name,description=f'{name}, a crafting resource gathered in the mythic Aegean.',icon_prompt=f'One visible centered specimen of {name}, antique Greek material icon, neutral grey')
for slot,rows in gear['bases'].items():
 for x in rows:
  x['name']=names[x['id']]
  x['visual']=f'individual {x["name"]}, classical Greek workmanship, authentic bronze, carved marble, leather or patterned linen as appropriate, restrained divine motif'
  if x['id']=='rune_shield':x['requirements']={'classes':['hoplite','spartan_vanguard','divine_champion']}
  if x['id']=='dragon_helm':x['requirements']={'factions':['spartoi','titanborn']}
# Add unique true trident category and gear.
gear['categories']['trident']=dict(gear['categories']['spear'],id='trident',name='Trident',description='Three-pronged ceremonial sea weapon.',requirements={'classes':['tidecaller','hoplite','divine_champion','myrmidon']},slots=['main_hand'],icon_prompt='Centered bronze trident, neutral gray',prompt='Single antique bronze trident with maritime engravings, full silhouette on neutral gray')
gear['bases']['main_hand'].append(dict(id='abyss_trident',name='Trident of the Abyss',category='trident',visual='bronze and coral three-pronged spear with stylized wave engravings',requirements={'factions':['tritons','demigods','olympian_descendants','mortals']}))
for cid,x in gear['categories'].items():
 x['description']=f'{x["name"]}, equipment of the mythical Aegean appropriate to the wearer’s vocation.'
 x['icon_prompt']=f'One centered {x["name"]} in antique Greek bronze enamel relief, neutral grey, no words'
 x['prompt']=f'Ancient Greek-inspired mythic {x["name"]}, bronze, linen or carved stone as appropriate, fully visible centered object on neutral gray'
 if cid=='boots':x['name']='Sandals'
 def unique_reqs(obj):
  if isinstance(obj,dict):
   for k,v in obj.items():
    if k in ['classes','factions'] and isinstance(v,list):obj[k]=dedup(v)
    else:unique_reqs(v)
  elif isinstance(obj,list):
   for v in obj:unique_reqs(v)
 unique_reqs(x)
gear['prefix']=['Weathered','Bronze','Laureled','Heroic','Divine','Olympian']
gear['boss_sets']={x['id']:x['set_id'] for x in bosses};gear['raid_sets']={x['id']:x['set_id'] for x in raids}
gear['tower_set']='ascension_set';gear['bounty_set']='hero_mark'
w('gear_rules',gear)
eq=c('equipment')
for x in eq:
 bid=x['id'].removeprefix('catalog_'+x['slot']+'_');x['name']=names.get(bid,x['name'])
eq.append(dict(id='catalog_main_hand_abyss_trident',name='Trident of the Abyss',slot='main_hand',category='trident',bonuses={'attack':3,'accuracy':.007},cost=23,rank=3))
w('equipment',eq)
craft=rec(mapping(c('crafting')),setmap)
for sid,x in craft['stations'].items():
 x.update(description=f'{x["name"]} workshop within an ancient Greek agora or temple court.',icon_prompt=f'Centered Greek bronze relief of {x["name"]} workshop on grey',background_prompt=f'Ancient Greek {x["name"]} workshop with carved marble and bronze tools; no figures')
for k,x in craft['categories'].items():x['description']=f'{x["name"]} tradition of the mythical Aegean.'
for x in craft['recipes'].values():
 x['name']=x['name'].replace('Apprentice','Initiate').replace('Journeyman','Artisan').replace('Master','Divine')
 x['description']=x['name']+': covenant-sanctioned crafting recipe.'
 if x['result'].get('kind')=='gear' and 'main_hand:guard_spear' in x['result'].get('base_ids',[]):x['result']['base_ids'].append('main_hand:abyss_trident')
for k,x in craft['components'].items():x['name']=next((v['name'] for v in gear['material_definitions'] if v['id']==k),x['name']);x['description']=f'{x["name"]}: sacred seal granting bounded equipment bonuses.';x['icon_prompt']=f'Centered single {x["name"]}, antique Greek seal, medium grey background'
for k,x in craft['enchantments'].items():
 x['name']={'flaming_weapon':'Etna Flame','frostbound':'Boreas Frost','precision':'Artemis Sight'}.get(k,x['name'])
 x['description']=x['name']+' invocation of an Olympian affinity.';x['icon_prompt']=f'Centered bronze Greek relief for {x["name"]}, neutral grey'
unique_reqs(craft)
w('crafting',craft)
# Talent graph: two paths per class; ancestry paths and fixed bounded caps.
tal=c('talents'); template=tal['trees'][0]; trees=[]
def tree(id,name,cids,groups,stat,typ,ability=None):
 t=copy.deepcopy(template); oldid=t['id'];t.update(id=id,name=name,description=f'{name}: choose martial or sacred mastery.',classes=cids,groups=groups)
 for j,node in enumerate(t['nodes']):
  node['id']=node['id'].replace(oldid,id);node['name']=[name+' Foundation',name+' Resolve',name+' Insight',name+' Mastery',name+' Gift',name+' Laurels',name+' Ascension',name+' Oath'][j%8]
  node['description']=f'{node["name"]}: progressive bounded combat bonuses.'
  node['icon_prompt']=f'{node["name"]}, bronze laurel medallion centered neutral grey'
  for req in node['requires']:req['id']=req['id'].replace(oldid,id)
  for e in node['effects']:
   if e['stat'].startswith('unlock_ability:'):
    if ability:e.update(stat='unlock_ability:'+ability,mode='add',label='Ability')
    else:e.update(stat='accuracy',mode='add',amount=.008,label='Accuracy')
   elif e['stat'].startswith('damage_bonus:'):e['stat']='damage_bonus:'+typ;e['label']=typ.title()+' damage'
   elif e['stat'].startswith('damage_resistance:'):e['stat']='damage_resistance:'+typ;e['label']=typ.title()+' resistance'
   elif e['stat'].startswith('resource_max:'):
    if cids:e['stat']='resource_max:'+classdata[cids[0]][3];e['label']='Resource capacity'
    else:e.update(stat='status_resistance',amount=.01,mode='add',label='Status resistance')
   elif e['mode']=='relative' and e['stat'] in ['attack','defense','hp','initiative']:e['stat']=stat;e['label']=stat.title()
 return t
for cid in classes:
 name=classdata[cid][0];a=next(x for x in abilities if x['classes']==[cid] and x['rank']==4 and x['category']!='passive')
 trees.append(tree('ol_tree_'+cid,name+' Discipline',[cid],[], 'defense' if classdata[cid][2]=='tank' else 'hp' if classdata[cid][2]=='healer' else 'attack',classdata[cid][4],a['id']))
# graph groups schema uses group dimensions; follow existing validator.
for idx,pid in enumerate(ids):
 t=tree('ol_ancestry_'+pid,peodata[pid][0]+' Heritage',[],[],['defense','hp','initiative','attack'][idx%4],peodata[pid][4])
 t['groups']=[{'dimension':'faction','values':[pid]}]
 trees.append(t)
tal['trees']=trees;w('talents',tal)
syn=[]
for i in range(12):
 left=classes[i];right=classes[(i+7)%18]
 syn.append(dict(id='ol_synergy_'+str(i),name=['Shield and Oracle','Sacred Warband','Divine Volley','Bronze Accord','Hunt of Artemis','Palaestra Bond','Prophetic Vigil','Sanctuary Oath','Olympian Might','Othrys Storm','Thunder and Tide','Forge and Flame'][i],description=f'{classdata[left][0]} and {classdata[right][0]} coordinate defenses and precision.',groups=[[left],[right]],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[{'type':'stat','stat':'attack' if i%2 else 'defense','power':.031},{'type':'stat','stat':'accuracy','power':.016}]))
for i in range(8):
 x,y=ids[i],ids[15-i]
 syn.append(dict(id='ol_kinship_'+str(i),name=peodata[x][0]+' and '+peodata[y][0]+' Covenant',description='Allied peoples combine their distinctive strengths.',groups=[],faction_groups=[[x],[y]],distinct_classes=0,distinct_factions=2,faction_min=0,effects=[{'type':'stat','stat':'initiative','power':.027}]))
syn.append(dict(id='ol_combination_tide',name='Thunder on the Sea',description='Stormcallers strike Drowning opponents for 10% more damage.',groups=[['stormcaller'],['tidecaller']],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[{'type':'damage_combo','power':.1,'statuses':['drowning','shocked'],'roles':[['tidecaller'],['stormcaller']],'classes':['stormcaller']}]))
w('synergies',syn)
# Finalize generic affinity rules. Patron rites are independent of class.
for p in patrons:
 if p['synergy']['stat']=='hp':p['synergy']['stat']='defense'
 a=next(x for x in abilities if x['id']==p['ability_id'])
 a['classes']=classes;a.pop('resource_costs',None)
w('abilities',abilities)
cfg=json.loads((M/'content/patrons.json').read_text());cfg['patrons']=patrons;cfg['points'].update(expedition=5,level_milestone=4);w('patrons',cfg)
for t in tal['trees']:
 if t['id'].startswith('ol_ancestry_'):t['groups']=[t['id'].removeprefix('ol_ancestry_')]
 for n in t['nodes']:
  if n.get('exclusive_group'):n['exclusive_group']=n['exclusive_group'].replace(template['id'],t['id'])
w('talents',tal)
g=json.loads((M/'content/generation.json').read_text());g['artstyle']='sword-and-sandal';w('generation',g)
# Art and prompt direction. Module content remains independent of selected style.
prompt=rd('prompts/prompts.json'); prompt=trans(rec(prompt,scenemap),pairs)
prompt['character_portrait']='Square centered portrait of $subject. $traits. Mythic Greek Aegean, Legends of Olympus. Vocation: $archetype. $supernatural. Preserve exact nonhuman anatomy: show the single eye of a Cyclops, snakes of a Gorgon, horse body of a Centaur, feathered wings of a Harpy or Siren, fish tail of a Triton, or bronze articulated material of an Automaton where specified. For winged, equine or aquatic beings zoom out enough to show distinctive silhouette, never crop to generic human face. Classical bronze armor, linen and patterned Greek textiles, no modern objects, lettering or watermarks. All characters adults.'
prompt['biography_system']='Write original fictional lore for Legends of Olympus, a mythical Greek Aegean shaped by the Olympian Covenant. Preserve every supplied identity, class, ancestry, name, individual traits, divine patron and relationship. Describe one formative event, personality, weakness, motivation and goal; address the individual relationship with supplied patron in the biography. Never invent mechanics, statistics, skills or equipment that were not supplied. Return exactly one complete JSON object with first_name, last_name, alias, description, personality, biography (2-4 sentences), motivation, quote, specialization_tags (array of short strings). No markdown. No real-world harm procedures.'
prompt['biography_user']='Legends of Olympus: generate one original adult mythic Greek character. In $language, retain exact assigned name, identity and patron. Explain their origin, a personal weakness, ambition and relationship to patron in biography. Respect the supplied species and visual traits. Invent no mechanics. Return complete JSON only. Individual facts: $facts'
prompt['local_bio']={'description':'$species $archetype from $origin, one of the $faction.','biography':'$name grew among the myths of $origin and learned the discipline of the $archetype. Their $subtype heritage brings a unique understanding of the ancient covenant; they now carry their own doubts and aspirations into the world.','motivation':'$motivation','quote':'Even the gods must honor their promises.'}
prompt['identity_context']='Ancestry: $group_name ($group_label); origin: $origin. $traits. Preserve the explicitly supplied anatomy, limbs, eye count, hair or scales, feathers or bronze morphology. Vocation and culture are mythic Greek, not modern.'
prompt['portrait_traits']=dedup(prompt['portrait_traits']+['origin','cultural_symbol'])
prompt['avatar_default']='An adult custodian of a mythic Greek sanctuary, white linen chiton, engraved bronze laurel brooch and a warm marble shrine background.'
prompt['profile_portrait']='WORLDBOUND PROFILE AVATAR. Centered circular-safe square portrait of $subject, Legends of Olympus. Greek mythological clothing, bronze and marble ornaments, classical shrine atmosphere. No text.'
prompt['item_portrait']='WORLDBOUND GEAR ITEM. One unique Greek mythic RPG item: $name. $visual. Slot $slot; rarity $rarity. $category_prompt. Entire object centered horizontally and vertically with 12% empty space from each edge, no cropping, longest dimension 70–75%. Studio uniform neutral medium grey #808080, clear silhouette, ancient bronze, leather, linen or carved stone details as appropriate. No figures, letters, modern objects or watermark.'
prompt['icon']='WORLDBOUND ASSET ICON. Greek mythic $category: $label. $description. Ancient bronze relief with readable ornamental silhouette of one symbol centered at exact middle of square, full margins. Neutral gray background, no letters, extra figures, watermarks or cropped borders.'
prompt['reward_background']='WORLDBOUND LOCATION BACKGROUND. Wide 16:9 mythic Greek sanctuary scene, $label. $description. Bronze votives, columns, olive branches, marble, deep blue and terracotta, empty foreground for text. No portraits, figures, lettering or modern objects.'
prompt['location_background']='WORLDBOUND LOCATION BACKGROUND. Wide cinematic panoramic ancient Greek mythological scene for $label. Location: $scene. Atmosphere: $description. Architectural relief, marble, bronze, cypress and natural vistas as appropriate, uncluttered central/lower foreground for combat interface. No persons or modern objects or lettering.'
prompt['enemy_fallback']='WORLDBOUND ENEMY PORTRAIT. Fictional adult enemy $name, $archetype. Mythical ancient Greek anatomy and attire, full recognizable silhouette for nonhuman beings. Centered square, bronze and marble setting, no lettering.'
prompt['boss_portrait']='WORLDBOUND BOSS PORTRAIT. Mythical guardian $label, $hint. Class $archetype. $description. Faithfully show specified legendary creature morphology, not generic human face. Zoom out if needed to fit multiple heads, wings, tails or giant bodies. Greek mythology, monumental dramatic silhouette, original visual design, no lettering or graphic injury.'
prompt['boss_hints']={'default':'monumental mythical Greek creature or champion with exact supplied anatomy'}
prompt['summon_portrait']='WORLDBOUND SUMMON PORTRAIT. One fictional mythic Greek companion $label. $description. Preserve full creature silhouette, number of heads and wings, visible appropriate anatomy. Square balanced composition with bronze and marble surroundings, no lettering.'
prompt['catalog']['scenes']={sid:desc for sid,n,desc in SC}
prompt['catalog']['reward_scene']='sanctuary';prompt['catalog']['talent_scene']='delphi';prompt['catalog']['shop_scenes']={'market':'market','faction':'sanctuary'}
prompt['catalog']['shop_art']={'market':['Agora','Ancient Greek agora merchant stall and amphorae'],'faction':['Ancestry Exchange','Pilgrim sanctuary with bronze votive display']}
prompt['catalog']['damage_art']={k:[k.title(),f'Centered Greek heraldic symbol of {k} on gray'] for k in types}
prompt['catalog']['faction_description']='Ancestry of a mythic Greek people and its covenant, shown through an ancient bronze emblem.'
prompt['catalog']['class_description']='Vocation of mythic Greek hero, classical bronze and linen motifs.'
prompt['catalog']['mode_art']={k:[v[0],scenemap.get(v[1],v[1]),f'Ancient Greek scene for {v[0]}'] for k,v in rd('prompts/prompts.json')['catalog']['mode_art'].items()}
write('prompts/prompts.json',prompt)
theme=rd('config/theme.json');th=theme['theme']
th.update(background='#151a2a',text='#f4eddd',accent='#e5c27b',secondary='#8f5365',panel='#222d43',border='#88724b',sidebar='#101c32',header='#17243a',buttonStart='#dfc18b',buttonEnd='#b58247',buttonText='#172035',muted='#c3bbac',headingFont='Georgia, Cambria, serif',scenes=scenenames,defaultScene='sanctuary',sceneImages={sid:'/api/modules/legends-of-olympus/assets/'+sid+'.svg' for sid in sceneids},heroImage='/api/modules/legends-of-olympus/assets/preview.svg')
# Theme token colors remain cohesive with ivory marble, gold and bronze.
terms=theme['terminology']
terms['en']=trans(terms['en'],pairs)
terms['en'].update({'WORLD':'LEGENDS OF OLYMPUS','Headquarters':'Pilgrim Sanctuary','YOUR HEADQUARTERS /':'YOUR SANCTUARY /','Recruit':'Call of the Gods','Recruitment':'Divine Calling','Roster':'Champions','Recruits':'Champions','Faction':'Ancestry','Factions':'Ancestries','Black market':'Agora','Black Market':'Agora','Training arena':'Palaestra','Inventory':'Treasury','Promotion Points':'Divine Laurels','Training Credits':'Drachmas','Standard Token':'Bronze Votive','Elite Token':'Silver Votive','Legendary Token':'Golden Votive','Mythic Token':'Olympian Votive','Your city. Your people. Your destiny.':'Gather champions of the Aegean and renew the Olympian Covenant.'})
terms['de'].update({'WORLD':'LEGENDS OF OLYMPUS','Headquarters':'Heiligtum','Recruit':'Ruf der Götter','Recruitment':'Göttliche Berufung','Roster':'Champions','Recruits':'Champions','Faction':'Abstammung','Factions':'Abstammungen','Black market':'Agora','Black Market':'Agora','Inventory':'Schatzkammer','Training arena':'Palästra','Promotion Points':'Göttlicher Lorbeer','Training Credits':'Drachmen','Standard Token':'Bronzene Votivgabe','Mythic Token':'Olympische Votivgabe'})
write('config/theme.json',theme)
# Offline scene SVGs: distinct silhouette families; generated assets may replace them.
import html,math
asset=M/'assets';asset.mkdir(exist_ok=True)
def scene_svg(i,name,desc):
 hue=['#344b77','#785948','#325b75','#574052','#33584d','#4d3e61'][i%6]; sky=['#e5c38e','#b5c6e1','#dba580','#b1a6c2'][i%4]; hills=''
 for j in range(5):hills+=f'<path d="M{j*190-90} 235 L{j*190+35} {105+i*3%65} L{j*190+210} 235Z" fill="{hue}" opacity="{.5+j*.07}"/>'
 columns=''.join(f'<path d="M{x} 112h32v118h-32z M{x-5} 106h42v8h-42z M{x-5} 230h42v8h-42z" fill="#e1cfaa"/><path d="M{x+7} 117v108 M{x+17} 117v108 M{x+25} 117v108" stroke="#ad946e" stroke-width="2"/>' for x in [220,284,348,412,476,540])
 if i in [3,8,10,16,17]: landmark='<path d="M220 238V86H585V238H520V148H465V238H400V132H345V238H280V148H220" fill="#8d775c" stroke="#d6b985" stroke-width="5"/><path d="M230 238V105H570V238" stroke="#594d44" stroke-width="9" fill="none"/>'
 elif i in [4,5,7,18,25]:landmark='<path d="M0 220Q100 206 200 220T400 220T600 220T800 220V360H0Z" fill="#3e7190"/><path d="M0 246Q100 230 200 246T400 246T600 246T800 246M0 274Q100 258 200 274T400 274T600 274T800 274" fill="none" stroke="#c8d6d3" opacity=".6" stroke-width="3"/><path d="M324 216h140l-28 15h-86z M394 124v90 M399 132l56 70h-56z" fill="#c6a575" stroke="#714b38" stroke-width="3"/>'
 elif i in [6,9,19]:landmark=''.join(f'<path d="M{x} 246v-90" stroke="#6b4c37" stroke-width="12"/><ellipse cx="{x}" cy="{148+(j%2)*18}" rx="46" ry="62" fill="#55704e"/><ellipse cx="{x+25}" cy="{155+j%3*13}" rx="35" ry="40" fill="#73866a"/>' for j,x in enumerate([130,230,340,500,630]))
 elif i in [12,20]:landmark='<path d="M235 238V143L400 75 565 143V238Z" fill="#a16b4b"/><path d="M320 238V170Q400 106 480 170V238Z" fill="#3a2a2a"/><circle cx="400" cy="210" r="32" fill="#e4a344"/><path d="M395 210q-30-28 0-62q40 35 4 62" fill="#f3b859"/>'
 else:landmark=f'<path d="M196 102L396 36 596 102Z" fill="#f0dcc1" stroke="#af9270" stroke-width="5"/>{columns}<path d="M190 238h410v12H190z M175 250h440v10H175z" fill="#c8aa7c"/>'
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 800 450"><title>{html.escape(name)}</title><desc>{html.escape(desc)}</desc><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="#ead8b3"/></linearGradient><linearGradient id="ground" x2="0" y2="1"><stop stop-color="{hue}"/><stop offset="1" stop-color="#141d31"/></linearGradient></defs><rect width="800" height="300" fill="url(#sky)"/><circle cx="{110+i*37%600}" cy="68" r="41" fill="#fff1ce" opacity=".7"/>{hills}{landmark}<path d="M0 278Q250 250 400 278T800 278V450H0Z" fill="url(#ground)"/><path d="M12 12H788V438H12Z" stroke="#e1bc79" stroke-width="2" fill="none"/><path d="M22 22H778V428H22Z" stroke="#a98955" stroke-width="1" fill="none"/></svg>'
for i,(sid,name,desc) in enumerate(SC):(asset/(sid+'.svg')).write_text(scene_svg(i,name,desc))
(asset/'preview.svg').write_text(scene_svg(13,'Legends of Olympus','The Olympian Court beneath the ancient golden covenant.'))
(asset/'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><title>Legends of Olympus</title><rect x="4" y="4" width="248" height="248" rx="45" fill="#14233c" stroke="#caa36c" stroke-width="6"/><path d="M46 86L128 38 210 86Z M55 94H201V106H55Z M66 111H86V190H66Z M118 111H138V190H118Z M170 111H190V190H170Z M50 195H206V207H50Z" fill="#e9c78d"/><path d="M137 60L113 113H139L111 163 156 104H130Z" fill="#f4e1b4" stroke="#ad8851" stroke-width="3"/><circle cx="128" cy="128" r="111" fill="none" stroke="#caa36c" stroke-width="2"/></svg>')
DE.update(dict(zip(scenenames.values(),['Pilgerheiligtum','Orakel von Delphi','Akropolis von Athen','Labyrinth von Kreta','Ägäische Inseln','Sirenenklippen','Heiliger Hain des Pelion','Meerespalast','Ufer des Styx','Asphodeloswiesen','Tartaros','Berg Othrys','Schmiede am Ätna','Hof des Olymp','Insel Delos','Spartanischer Trainingsplatz','Ruinen der Kadmeia','Gorgoneninsel','Strophaden','Elysischer Garten','Olympische Schmiede','Agora','Titanentor','Donnergewölbe','Aufstieg zum Olymp','Hafen von Korinth'])))
DE.update(dict(zip([x[1] for x in chapters],['Das Orakel von Delphi','Das Labyrinth von Kreta','Inseln der Vergessenen','Zorn der sieben Meere','Abstieg in die Unterwelt','Das Erwachen der Titanen','Krieg um den Olymp'])))
DE.update({'Divine Favor':'Göttliche Gunst','Patron':'Schutzpatron','Initiate':'Eingeweihter','Devotee':'Verehrer','Laureled':'Bekränzter','Favored':'Begünstigter','Blessed':'Gesegnet','Divine Energy':'Göttliche Energie','Soul Essence':'Seelenessenz','Rage':'Wut','Stamina':'Ausdauer','Mana':'Mana','Focus':'Fokus','Petrified':'Versteinert','Charmed':'Bezaubert','Drowning':'Ertrinkend','Divine Protection':'Göttlicher Schutz','Immortal Grace':'Unsterbliche Gnade'})
write('locales/de.json',DE);write('locales/en.json',{})
manifest=rd('manifest.json');manifest.update(id='legends-of-olympus',name='Legends of Olympus',version='1.0.0',engine_versions=['1.3.x'],description='Recruit mythic champions of sixteen ancestries, honor the gods and renew the Olympian Covenant.',long_description='An original mythological Greek adventure: divine patrons, bronze heroes, underworld mysteries, creatures of the Aegean and the conflict of Titans and Olympians.',genre='Greek Mythology / Sword and Sandal')
manifest['content']['patrons']='content/patrons.json';manifest['mechanics'].append('patrons')
write('manifest.json',manifest)
(M/'LORE.md').write_text('# Legends of Olympus\n\nThe Olympian Covenant once bound mortal and immortal peoples. A shattered seal now threatens their freedom. Champions of sixteen ancestries unite beneath the protection of gods whose loyalties are separate from class or origin. From Delphi through Crete and the Underworld to the Court of Olympus, every hero must balance pride, honor and mercy.\n\nThis is an original mythology-inspired game setting, not a reconstruction of historical Greek religion. Names and creatures are creative reinterpretations of classical myths. No copyrighted screen adaptations or portraits are used.\n\nDefault generation style: Classic Sword and Sandal Cinema. Modular prompts preserve the Greek subject when players choose a different artstyle.\n')
# Deeper per-class mechanical identities: each discipline uses a distinct combination
# of controlled effects, pressure, costs, and slightly different calibrated magnitudes.
signature={
'hoplite':('guarded','exposed','physical','defense'),
'myrmidon':('enraged','bleeding','piercing','attack'),
'amazon_champion':('haste','marked','piercing','evasion'),
'spartan_vanguard':('fortified','weakened','physical','defense'),
'hunter':('focused','marked','poison','crit'),
'pankratiast':('counterattack','dazed','physical','initiative'),
'oracle':('lucid','discordant','psychic','status_accuracy'),
'priest':('blessed','cursed','divine','healing'),
'divine_champion':('warded','marked','divine','hp'),
'titan_warrior':('enraged','earthbind','earth','attack'),
'stormcaller':('haste','shocked','lightning','initiative'),
'pyromancer':('empowered','burning','fire','attack'),
'tidecaller':('regenerating','drowning','water','status_accuracy'),
'soulbinder':('spectral_veil','soul_scourge','soul','attack'),
'beastmaster':('inspired','rooted','earth','crit'),
'enchantress':('lucid','charmed','psychic','status_accuracy'),
'divine_smith':('rune_guard','exposed','fire','defense'),
'trickster':('spectral_veil','blinded','shadow','evasion')}
for i,cid in enumerate(classes):
 pos,neg2,typ,stat=signature[cid]
 group=[a for a in abilities if a['classes']==[cid] and not a.get('patrons')]
 for j,a in enumerate(group):
  es=a['effects']; target=a['target']; enemy=target in ('enemy','all_enemies','random_enemies')
  if j==0 and cid in ('myrmidon','hunter','trickster'):es[0]['pierce']=.07+.02*(i%3)
  if j==1:
   if cid=='enchantress':es[1]=S('petrified',1,.6)
   elif cid=='pankratiast':es[1]=S('stunned',1,.48)
   else:es[1]=S(neg2,2,.56+i%4*.035)
  if j==3:
   if target=='self':es[0]=S(pos,2,1)
   else:es[-1]=S(pos,2,1)
  if j==4:
   if cid in ('oracle','enchantress','soulbinder','trickster'):
    es[-1]=E('transfer_resource',1,resource=classdata[cid][3])
   elif cid in ('hoplite','spartan_vanguard','pankratiast'):
    es[1]=S('disarmed',1,.62)
   else:es[1]=S(neg2,2,.72)
  if j==5 and enemy:
   es[0]['status_bonus']['status']=neg2
   if cid in ('hunter','amazon_champion'):es[0]['pierce']=.19
  if j==6 and target=='ally' and cid in ('hoplite','spartan_vanguard','divine_champion'):
   es[1]=S(pos,2,1)
  if j==7:
   es[0]['stat']=stat
  if j==8:es[1]=S(neg2,3,.68+i%4*.03)
  if j==9 and enemy:
   if cid in ('soulbinder','trickster'):es[0]['lifesteal']=.24
   else:es[1]=S(neg2,2,.44+i%3*.03)
  if j==10 and enemy:
   es[1]['type']=('piercing' if typ=='physical' else 'physical') if i%2 else ('divine' if typ!='divine' else 'fire')
  if j==11 and not enemy:es[0]=S(pos,2,1)
  if j==12 and target=='self':es[-1]=S(pos,2,1)
  if j==13 and a['category']=='passive':
   if cid in ('myrmidon','amazon_champion','hunter','pankratiast','trickster'):
    es[-1]=E('kill_ap',1)
   elif cid in ('soulbinder','stormcaller','pyromancer','tidecaller','enchantress'):
    es[-1]=E('passive_mod',.06,stat=stat)
  if j==14 and enemy:es[-1]=S(neg2,2,.67+i%4*.025)
  if j==15:es[1]['stat']='initiative' if stat=='healing' else stat
  # Different technique timings/magnitudes are visible and bounded, not only a name substitution.
  for k,e in enumerate(es):
   if e['op'] in ('damage','heal','shield','passive_mod','round_heal','passive_type','opening_shield','survive','team_attack','passive_reflect','counter'):
    e['power']=round(e['power']*(.91+i*.009),4)
  def effect_text(e):
   op=e['op']
   if op=='damage':return f"{e['type']} ×{e['power']:.3f}"+(f"; {e['lifesteal']:.0%} lifesteal" if e.get('lifesteal') else '')+(f"; +{e['status_bonus']['power']:.0%} vs {e['status_bonus']['status']}" if e.get('status_bonus') else '')+(f"; {e['pierce']:.0%} defense bypass" if e.get('pierce') else '')
   if op=='status':return f"{e['status'].replace('_',' ').title()} ({e['duration']} turns, {e['chance']:.0%})"
   if op=='summon':return 'Summon '+e['summon'].replace('_',' ').title()
   return f"{op.replace('_',' ')} {e.get('stat',e.get('resource',e.get('type','')))} {e['power']:g}"
  a['description']=a['name']+' — '+'; '.join(map(effect_text,es))
w('abilities',abilities)
# Extend byname pools with locality-specific patronymics instead of modern surnames.
for pid,pool in pools.items():
 rr=roots[ids.index(pid)]; baseF=pool['first_female'];baseM=pool['first_male']
 pool['first_female']=dedup(baseF+[r+s for r in rr for s in ['arete','ippe','dora','mache','nike','phile','kleia','teia','mene','thea','lianeira','mede','lyte','phassa','dike']])
 pool['first_male']=dedup(baseM+[r+s for r in rr for s in ['andres','dikos','kleos','krates','medes','philos','theos','timos','machos','nikos','pides','kles','geneios','doros','sthenes']])
 pool['first_nonbinary']=dedup(pool['first_female'][:30]+pool['first_male'][:30]);pool['first']=dedup(pool['first_female']+pool['first_male'])
 pool['last']=dedup(pool['last']+[r+s for r in rr for s in ['ades','aios','eides','etes','ianos','ides','genes','genos','dorides','phorides','theides','nomos','marides','kleides','machides','nikides','sthenides','chthonios']])
write('names/names.json',{'pool_policy':'strict','first':female+male,'last':by,'alias':['The Laurel','The Wanderer','The Votary'],'pools':pools})
# Ancestral aptitudes and personal affinities: optional engine rules for new recruits.
apt=[
 ('dexterity','willpower'),('strength','charisma'),('willpower','vitality'),('strength','agility'),
 ('dexterity','endurance'),('vitality','charisma'),('perception','dexterity'),('strength','perception'),
 ('intelligence','strength'),('charisma','vitality'),('willpower','strength'),('charisma','endurance'),
 ('agility','vitality'),('endurance','agility'),('willpower','strength'),('vitality','charisma')]
for i,(pid,(fav,weak)) in enumerate(zip(ids,apt)):
 species[pid]['attribute_bonus']={fav:2,weak:-1}
 species[pid]['growth_bonus']={fav:.045,weak:-.025}
 # Individual subtype traits distinguish elite families without reducing gender parity.
 for j,sub in enumerate(species[pid]['subtypes']):
  sub['attribute_bonus']={('perception' if j==0 else 'endurance'):1}
  sub['growth_bonus']={('perception' if j==0 else 'endurance'):.015}
w('species',species)
ancestry_names=['Polis Ingenuity','Heroic Heritage','Olympian Spark','Titan’s Stature','Warband Kinship','Dragon-Tooth Valor','Pelion Stride','Eye of the Cyclops','Serpent Heritage','Arcadian Revel','Sacred Spring','Song of the Shore','Windborne Vigil','Ocean Blood','Memory of Asphodel','Bronze Heart']
for i,(pid,nm) in enumerate(zip(ids,ancestry_names)):
 cid=species[pid]['allowed_classes'][0]
 typ=peodata[pid][4]; stat=['initiative','attack','status_resistance','hp','accuracy','defense','evasion','attack','status_accuracy','initiative','healing','status_accuracy','evasion','defense','resistance','defense'][i]
 a=add(cid,nm,'self','passive',1,4,0,0,[E('passive_mod',.025+i*.001,stat=stat),E('passive_type',.035,type=typ)],factions=[pid])
 a['classes']=species[pid]['allowed_classes'];a['icon_prompt']=f'Ancestral emblem for {nm}, {species[pid]["portrait_hint"]}, small readable centered bronze relief on gray'
w('abilities',abilities)
# Token names are actual gameplay catalog values, not just decoration.
p=json.loads((M/'content/progression.json').read_text())
p['token_definitions']=[{'id':k,'name':n,'min_rank':i+1} for i,(k,n) in enumerate(zip(['standard','elite','rare','epic','legendary','mythic'],['Bronze Votive','Silver Votive','Ivory Votive','Laurel Votive','Golden Votive','Olympian Votive']))]
w('progression',p)
# Improve setting terms and German coverage while retaining engine defaults.
terms['en'].update({'PERSONAL NETWORK // OFFLINE':'OLYMPIAN CHRONICLE // OFFLINE','Your recruits':'Your champions','Select recruits':'Select champions','Tower':'Ascension of Olympus','Endgame Tower':'Ascension of Olympus','Promotion points':'Divine Laurels','PROMOTION POINTS':'DIVINE LAURELS','Training points':'Drachmas','TRAINING POINTS':'DRACHMAS','PP':'DL','TP':'DR','Rotating Challenges':'Olympian Trials','Generated art & icons':'Olympian illustrations & icons','Your adventurer':'Your champion','PERSONNEL DOSSIER':'HERO CHRONICLE','Rare Token':'Ivory Votive','Epic Token':'Laurel Votive'})
terms['de'].update({'PERSONAL NETWORK // OFFLINE':'OLYMPISCHE CHRONIK // OFFLINE','YOUR HEADQUARTERS /':'DEIN HEILIGTUM /','Your city. Your people. Your destiny.':'Versammle die Champions der Ägäis und erneuere den olympischen Bund.','Your recruits':'Deine Champions','Select recruits':'Champions auswählen','Quartermaster':'Heiligtumsverwalter','Custom families':'Heiligtumszirkel','Family':'Heiligtumszirkel','Families':'Heiligtumszirkel','Families & syndicates':'Heiligtumszirkel','Tower':'Aufstieg zum Olymp','Endgame Tower':'Aufstieg zum Olymp','Rotating Challenges':'Olympische Prüfungen','Workshop':'Heiligtumswerkstatt','Promotion points':'Göttlicher Lorbeer','PROMOTION POINTS':'GÖTTLICHER LORBEER','Training points':'Drachmen','TRAINING POINTS':'DRACHMEN','PP':'GL','TP':'DR','PERSONNEL DOSSIER':'HELDENCHRONIK','Elite Token':'Silberne Votivgabe','Rare Token':'Elfenbein-Votivgabe','Epic Token':'Lorbeer-Votivgabe','Legendary Token':'Goldene Votivgabe','Every recruit has a permanent affiliation. Fight with their members to earn reputation and faction credits. Team bonuses depend on the number of matching teammates.':'Jeder Champion gehört einer Abstammung an. Gemeinsame Kämpfe verdienen Ansehen und Gunst; gleiche Abstammungen schalten Teamsynergien frei.'})
write('config/theme.json',theme)
DE.update({'Bronze Votive':'Bronzene Votivgabe','Silver Votive':'Silberne Votivgabe','Ivory Votive':'Elfenbein-Votivgabe','Laurel Votive':'Lorbeer-Votivgabe','Golden Votive':'Goldene Votivgabe','Olympian Votive':'Olympische Votivgabe','Physical':'Physisch','Piercing':'Durchdringend','Fire':'Feuer','Frost':'Frost','Lightning':'Blitz','Water':'Wasser','Earth':'Erde','Poison':'Gift','Divine':'Göttlich','Shadow':'Schatten','Soul':'Seele','Psychic':'Psychisch','Python':'Python','Minotaur':'Minotaurus','Lernaean Hydra':'Lernäische Hydra','Cerberus':'Kerberos','Chimera':'Chimäre','Polyphemus':'Polyphem','Charybdis':'Charybdis','Cronus':'Kronos','Typhon':'Typhon','Hades':'Hades','Hephaestus':'Hephaistos','Athena':'Athene','Dionysus':'Dionysos','Hecate':'Hekate'})
# Translate ability mechanical descriptions from structured data; titles remain authored English where no reliable German title is provided.
op_de={'damage':'Schaden','status':'Zustand','heal':'Heilung','shield':'Schild','cleanse':'Reinigung','dispel':'Bannung','revive':'Wiederbelebung','ap':'Aktionspunkte','drain_ap':'Aktionspunktentzug','passive_mod':'Passiver Bonus','passive_type':'Schadensbonus','counter':'Gegenangriff','survive':'Überleben','round_heal':'Rundenheilung','opening_shield':'Startschild','kill_ap':'Aktionspunkte bei Sieg','team_attack':'Gruppenangriff','passive_reflect':'Reflexion','resource':'Ressource','drain_resource':'Ressourcenentzug','transfer_resource':'Ressourcentransfer','summon':'Beschwörung'}
for a in abilities:
 parts=[]
 for e in a['effects']:
  op=e['op']
  if op=='status':
   st=next(s['name'] for s in statuses if s['id']==e['status']);parts.append(f'{DE.get(st,st)} ({e["duration"]} Züge, {e["chance"]:.0%})')
  elif op=='summon':parts.append('Beschwörung: '+e['summon'].replace('_',' ').title())
  elif op=='damage':parts.append(DE.get(e['type'].title(),e['type'].title())+f' ×{e["power"]:.3f}'+(f', {e["lifesteal"]:.0%} Lebensentzug' if e.get('lifesteal') else '')+(f', {e["pierce"]:.0%} Verteidigungsdurchdringung' if e.get('pierce') else '')+(f', +{e["status_bonus"]["power"]:.0%} gegen {e["status_bonus"]["status"]}' if e.get('status_bonus') else ''))
  else:parts.append(op_de[op]+' '+e.get('stat',e.get('resource',e.get('type',''))).replace('_',' ')+f' {e["power"]:g}')
 DE[a['description']]=a['name']+' — '+'; '.join(parts)
write('locales/de.json',DE)
# Final icon catalog matches the actual token/wallet labels.
for i,token in enumerate(p['token_definitions']):
 tid=token['id'];label=token['name'];prompt['catalog']['token_art'][tid]=[label,f'A single centered {label.lower()}, antique Greek votive medallion with {i+1} stamped star motifs and laurel rim, neutral grey']
for k,v in prompt['catalog']['currency_art'].items():
 if k=='promotion':v[:]=['Divine Laurels','One golden laurel wreath with bronze votive ribbon']
 elif k=='training':v[:]=['Drachmas','One antique Athenian silver drachma with owl relief']
prompt['catalog']['mode_art']['guild-hall']=['Pilgrim Sanctuary','sanctuary','Ancient Greek marble pilgrim sanctuary']
prompt['catalog']['mode_art']['ludus']=['Pilgrim Sanctuary','sanctuary','Ancient Greek marble pilgrim sanctuary']
write('prompts/prompts.json',prompt)
# Semantically align iconic named abilities with their mythic actions.
def revise(name,target,category,effects,desc,animation):
 a=next(x for x in abilities if x['name']==name)
 a.update(target=target,category=category,effects=effects,description=name+' — '+desc,animation=animation,icon=category,critical=any(e['op']=='damage' for e in effects),accuracy=.94 if target in ('enemy','all_enemies','random_enemies') else 1)
 return a
a=revise('Shield of Athena','ally','support',[E('shield',.22),S('guarded',2,1)],'22% HP shield; Guarded for 2 turns.','shield');a['cooldown']=4
a=revise('Spear of Dawn','enemy','direct',[D('piercing',1.25,pierce=.16),S('marked',2,.57)],'Piercing ×1.25, 16% defense bypass; Marked for 2 turns (57%).','piercing');a['cooldown']=3
a=revise('Gorgon’s Gaze','enemy','control',[S('petrified',1,.67),S('weakened',2,.6)],'Petrified for one action (67%); Weakened 2 turns (60%). Shared stun guard prevents lockout.','psychic');a['cooldown']=4
a=revise('Petrifying Curse','enemy','control',[D('psychic',.78),S('petrified',1,.52)],'Psychic ×0.78; Petrified for one action (52%). Shared stun guard prevents lockout.','psychic');a['cooldown']=4
w('abilities',abilities)
DE.update({'Shield of Athena — 22% HP shield; Guarded for 2 turns.':'Schild der Athene — 22 % LP Schild; 2 Züge gedeckt.','Spear of Dawn — Piercing ×1.25, 16% defense bypass; Marked for 2 turns (57%).':'Speer der Morgendämmerung — Durchdringend ×1,25; 16 % Verteidigungsdurchdringung; Markiert 2 Züge (57 %).','Gorgon’s Gaze — Petrified for one action (67%); Weakened 2 turns (60%). Shared stun guard prevents lockout.':'Blick der Gorgone — eine Aktion versteinert (67 %), 2 Züge geschwächt (60 %); gemeinsamer Kontrollschutz verhindert Dauerschleifen.','Petrifying Curse — Psychic ×0.78; Petrified for one action (52%). Shared stun guard prevents lockout.':'Versteinernder Fluch — Psychisch ×0,78; eine Aktion versteinert (52 %); gemeinsamer Kontrollschutz verhindert Dauerschleifen.'})
write('locales/de.json',DE)
