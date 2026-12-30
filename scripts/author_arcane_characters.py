"""Original, data-only content for Arcane Realms. Regenerate with Python; no network."""
from pathlib import Path
import json,copy,re
from arcane_matrix import C,M
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/'modules/arcane-realms'
OUT=MODULE/'content'; OUT.mkdir(parents=True,exist_ok=True)
UD=ROOT/'modules/underworld-dynasty/content'
AE=ROOT/'modules/arena-of-empires/content'
def load(p): return json.loads(p.read_text())
def write(n,d,p=OUT):
 p.mkdir(parents=True,exist_ok=True); (p/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def wp(values):
 return [dict(value=v,weight=w) for v,w in (x if isinstance(x,tuple) else (x,1) for x in values)]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={};td={}
def tr(a,b):de[a]=b;return a
D='physical fire frost lightning earth water air arcane nature holy unholy shadow poison psychic'.split()
for a,b in zip(D,['Physisch','Feuer','Frost','Blitz','Erde','Wasser','Luft','Arkan','Natur','Heilig','Unheilig','Schatten','Gift','Psychisch']):tr(a.capitalize(),b)
write('damage_types',D)
write('balancing',load(AE/'balancing.json'))
write('rarity',load(AE/'rarity.json'))
write('character_rules',{**load(AE/'character_rules.json'),'gender_weights':{'female':49,'male':49,'nonbinary':2}})
write('combat_rules',{**load(AE/'combat_rules.json'),'basic_type':'physical','basic_name':'Strike','disarm_types':['physical']})
# Each class exposes icon, identity and distinct role/secondary specialization.
CL=[
('Warrior','Krieger','tank','damage','stamina','strength vitality endurance','physical guard','Iron Guardian','Eiserner Wächter','Weapon Master','Waffenmeister','shield and timeworn steel blade'),
('Paladin','Paladin','tank','healer','divine_power','vitality willpower charisma','holy guard','Divine Protector','Göttlicher Beschützer','Holy Avenger','Heiliger Rächer','golden sun shield with ivory mantle'),
('Berserker','Berserker','burst_damage','damage','rage','strength endurance vitality','physical fury','Bloodstorm','Blutsturm','Unbroken Fury','Ungebrochene Wut','two rune-carved axes and red cloth'),
('Ranger','Waldläufer','damage','controller','focus','dexterity perception agility','physical nature','Wild Hunt','Wilde Jagd','Pathfinder','Pfadfinder','leaf-carved bow with leather quiver'),
('Assassin','Assassine','burst_damage','debuffer','energy','agility dexterity perception','shadow poison','Shadowblade','Schattenklinge','Venom Master','Giftmeister','paired dark silver daggers'),
('Rogue','Schurke','controller','damage','energy','agility intelligence dexterity','physical shadow','Trickster','Trickkünstler','Duelist','Duellant','concealed tools and crescent dagger'),
('Necromancer','Nekromant','debuffer','summoner','mana','intelligence willpower perception','unholy shadow','Deathcaller','Totenrufer','Curse Weaver','Fluchweber','bone-white staff and spectral candles'),
('Warlock','Hexenmeister','damage','summoner','mana','intelligence willpower charisma','fire unholy','Infernal Adept','Infernaladept','Soulbinder','Seelenbinder','black iron talisman with ember sigils'),
('Mage','Magier','damage','controller','mana','intelligence perception willpower','arcane frosty','Arcane Scholar','Arkaner Gelehrter','Elementalist','Elementalist','violet crystal staff and embroidered robes'),
('Sorcerer','Zauberer','burst_damage','controller','mana','intelligence willpower dexterity','fire lightning','Stormcaller','Sturmrufer','Glacier Heart','Gletscherherz','branching lightning and ice crystal focus'),
('Druid','Druide','healer','summoner','mana','willpower intelligence endurance','nature earth','Nature Guardian','Naturwächter','Wildheart','Wildherz','living wooden staff and fern mantle'),
('Shaman','Schamane','support','damage','spirit','willpower charisma endurance','lightning earth','Spirit Keeper','Geisterhüter','Stormspeaker','Sturmsprecher','carved totem and woven ceramic charms'),
('Priest','Priester','healer','support','mana','willpower intelligence charisma','holy water','Luminary','Lichtbringer','Merciful Hand','Barmherzige Hand','luminous lantern and white-blue vestments'),
('Death Knight','Todesritter','tank','debuffer','runic_power','vitality strength willpower','unholy frost','Grave Warden','Grabwächter','Winterblade','Winterklinge','frosted runic armor and black greatsword'),
('Bard','Barde','support','controller','inspiration','charisma intelligence perception','psychic air','Balladeer','Balladensänger','Battle Cantor','Kampfsänger','carved lute with copper brooch'),
('Monk','Mönch','hybrid','healer','ki','agility willpower endurance','physical air','Still Palm','Ruhige Hand','Wind Fist','Windfaust','wrapped hands and turquoise prayer beads'),
('Runemaster','Runenmeister','tank','support','arcane_charges','intelligence vitality willpower','earth arcane','Stone Scribe','Steinschreiber','Living Sigil','Lebende Rune','etched hammer and floating geometric glyphs'),
('Alchemist','Alchemist','debuffer','healer','focus','intelligence dexterity perception','poison water','Elixir Sage','Elixierweiser','Catalyst','Katalysator','glass vials with verdigris brass case'),
('Summoner','Beschwörer','support','summoner','mana','intelligence willpower charisma','arcane nature','Elemental Conjurer','Elementarbeschwörer','Spirit Master','Geistermeister','ringed planar gateway and floating familiar'),
('Spellblade','Zauberklinge','hybrid','damage','arcane_power','dexterity intelligence strength','arcane physical','Arcane Duelist','Arkaner Duellant','Rune Knight','Runenritter','gleaming blade with arcane inscriptions'),
]
classes=[]; classmap={}
rolede={'tank':'Verteidigung','damage':'Schaden','healer':'Heilung','burst_damage':'Explosiver Schaden','controller':'Kontrolle','debuffer':'Schwächung','support':'Unterstützung','summoner':'Beschwörung','hybrid':'Hybrid'}
for id,(name,de_name,role,secondary,res,attrs,tags,patha,dea,pathb,deb,symbol) in zip(C,CL):
 desc=f'{name}s train in {patha} and {pathb}, combining {role.replace("_"," ")} with {secondary.replace("_"," ")} in the Aetherglass Accord.'
 tr(name,de_name); tr(desc,f'{de_name}: Ausbildung in {dea} und {deb}; verbindet {rolede[role]} mit {rolede[secondary]}.')
 tr(patha,dea);tr(pathb,deb)
 stat,metric={'tank':('defense','taken'),'healer':('hp','healing'),'support':('initiative','uses'),'controller':('initiative','effects'),'debuffer':('attack','effects'),'burst_damage':('attack','crits'),'damage':('attack','damage'),'hybrid':('hp','damage')}[role]
 row=dict(id=id,name=name,role=role,secondary_role=secondary,role_label=role.replace('_',' ').title(),description=desc,preferred=attrs.split(),tags=tags.replace('frosty','frost').split(),mastery=[patha,metric,stat],icon='target',portrait_hint=symbol,icon_prompt=f'{symbol}, centered ornate fantasy enamel medallion with restrained magic, neutral charcoal background, no lettering',gear_recommendation=symbol,resource=res,allowed_factions=[p for p,v in M.items() if id in sum(v,[])])
 classes.append(row);classmap[id]=row
write('classes',classes);write('mastery',{x['id']:x['mastery'] for x in classes})
# distinct statuses with bounded effects. All percentages per turn, no hard immunity.
status=[]
def S(id,name,de_name,kind='negative',mods=None,dot=0,hot=0,stack=1,typ='physical',**flags):
 desc=f'{name}: '+('; '.join(f'{k} {v:+.0%}' for k,v in (mods or {}).items()) or ('ongoing condition' if not (dot or hot) else ''))+(f'; {dot:.1%} HP damage ({typ}) each turn' if dot else '')+(f'; {hot:.1%} HP regeneration each turn' if hot else '')+(f'; max {stack} stacks' if stack>1 else '')
 for k,v in flags.items():desc+=f'; {k.replace("_"," ")}'
 tr(name,de_name);tr(desc,f'{de_name}: '+('; '.join(f'{dict(attack="Angriff",defense="Verteidigung",initiative="Initiative",accuracy="Präzision",evasion="Ausweichen",damage_taken="Erlittener Schaden",crit="Kritische Treffer",status_accuracy="Statustreffer",status_resistance="Statusresistenz",healing_power="Heilung").get(k,k)} {v:+.0%}' for k,v in (mods or {}).items()) or 'Zustand')+(f'; {dot:.1%} LP Schaden pro Zug' if dot else '')+(f'; {hot:.1%} LP Regeneration pro Zug' if hot else '')+(f'; max. {stack} Stapel' if stack>1 else ''))
 status.append(dict(id=id,name=name,kind=kind,mods=mods or {},dot=dot,hot=hot,stack=stack,damage_type=typ,description=desc,icon_prompt=f'{name}, abstract luminous fantasy condition rune with distinct symbolic silhouette, centered on plain slate background, no lettering',**flags))
S('burning','Burning','Brennend',dot=.040,stack=2,typ='fire')
S('frozen','Frozen','Gefroren',mods={'initiative':-.24,'evasion':-.12})
S('shocked','Shocked','Elektrisiert',mods={'accuracy':-.15},dot=.022,typ='lightning')
S('poisoned','Poisoned','Vergiftet',dot=.034,stack=3,typ='poison')
S('bleeding','Bleeding','Blutend',dot=.035,stack=3)
S('cursed','Cursed','Verflucht',mods={'status_resistance':-.12,'attack':-.10})
S('silenced','Silenced','Verstummt',silence=True)
S('rooted','Rooted','Verwurzelt',mods={'initiative':-.20,'evasion':-.15})
S('feared','Feared','Verängstigt',mods={'attack':-.17,'accuracy':-.10})
S('blinded','Blinded','Geblendet',mods={'accuracy':-.25})
S('weakened','Weakened','Geschwächt',mods={'attack':-.20})
S('regenerating','Regenerating','Regenerierend','positive',hot=.045)
S('shielded','Shielded','Geschützt','positive',mods={'damage_taken':-.12})
S('inspired','Inspired','Inspiriert','positive',mods={'attack':.10,'accuracy':.08})
S('empowered','Empowered','Ermächtigt','positive',mods={'attack':.20})
S('enraged','Enraged','Erzürnt','positive',mods={'attack':.23,'defense':-.15})
S('blessed','Blessed','Gesegnet','positive',mods={'status_resistance':.15,'defense':.10})
S('corrupted','Corrupted','Verderbt',mods={'defense':-.13},dot=.023,typ='unholy')
S('mana_drain','Mana Drain','Manaraub',mods={'attack':-.10,'status_accuracy':-.12})
S('spell_vulnerability','Spell Vulnerability','Magieanfälligkeit',mods={'damage_taken':.20})
S('stunned','Stunned','Betäubt',stun=True)
S('exposed','Exposed','Entblößt',mods={'defense':-.22})
S('slowed','Slowed','Verlangsamt',mods={'initiative':-.25})
S('temporary_immunity','Temporary Immunity','Vorübergehender Schutz','positive',immunity=True)
S('counterattack','Counterattack','Gegenangriff','positive',counter=True)
S('guarded','Guarded','Gedeckt','positive',mods={'defense':.20})
S('haste','Haste','Eile','positive',mods={'initiative':.25})
S('focused','Focused','Fokussiert','positive',mods={'accuracy':.18,'crit':.08})
S('marked','Marked','Markiert',mods={'damage_taken':.16})
S('warded','Warded','Abgeschirmt','positive',mods={'status_resistance':.20})
S('fortified','Fortified','Verstärkt','positive',mods={'defense':.25})
S('disarmed','Disarmed','Entwaffnet',disarm=True)
S('spectral_veil','Spectral Veil','Geisterschleier','positive',mods={'evasion':.18})
S('frostbite','Frostbite','Frostbrand',mods={'initiative':-.10},dot=.025,typ='frost')
S('soul_scourge','Soul Scourge','Seelengeißel',dot=.035,typ='shadow')
S('earthbind','Earthbind','Erdgebunden',mods={'defense':-.10,'initiative':-.14})
S('renewed','Renewed','Erneuert','positive',hot=.025,mods={'status_resistance':.08})
S('discordant','Discordant','Missklang',mods={'status_accuracy':-.20,'accuracy':-.08})
S('rune_guard','Rune Guard','Runenschutz','positive',mods={'defense':.12},reflect=.08)
S('thornskin','Thornskin','Dornenhaut','positive',mods={'defense':.08},reflect=.08)
S('dazed','Dazed','Benommen',mods={'crit':-.12,'initiative':-.13})
S('lucid','Lucid','Klarblick','positive',mods={'status_accuracy':.14,'accuracy':.09})

# Explicit behavioral descriptions for control, reflection and resource conditions.
status_texts={'stunned': ('Stunned: next action prevented. Shared control guard protects against repeated stun.', 'Betäubt: nächste Aktion verhindert. Gemeinsamer Kontrollschutz verhindert wiederholte Betäubung.'), 'silenced': ('Silenced: specialized skills temporarily blocked; basic action and wait remain available.', 'Verstummt: Spezialfähigkeiten vorübergehend blockiert; Grundaktion und Warten bleiben verfügbar.'), 'disarmed': ('Disarmed: physical damage abilities temporarily unavailable.', 'Entwaffnet: physische Schadensfähigkeiten vorübergehend nicht verfügbar.'), 'temporary_immunity': ('Temporary Immunity: incoming negative statuses are blocked for the effect duration.', 'Vorübergehender Schutz: eintreffende negative Zustände werden während der Effektdauer blockiert.'), 'counterattack': ('Counterattack: 40% chance to counter an attacker with a basic action.', 'Gegenangriff: 40% Chance auf einen Grundaktions-Gegenstoß gegen einen Angreifer.'), 'rune_guard': ('Rune Guard: defense +12%; 8% damage reflected.', 'Runenschutz: Verteidigung +12%; 8% Schadensreflexion.'), 'thornskin': ('Thornskin: defense +8%; 8% damage reflected.', 'Dornenhaut: Verteidigung +8%; 8% Schadensreflexion.'), 'mana_drain': ('Mana Drain: attack -10%, status accuracy -12%. Resource-draining abilities can also remove Mana directly.', 'Manaraub: Angriff -10%, Statustreffer -12%. Ressourcenentzug kann zusätzlich Mana direkt entfernen.')}
for x in status:
 if x["id"] in status_texts:
  de.pop(x["description"],None);x["description"]=status_texts[x["id"]][0];tr(x["description"],status_texts[x["id"]][1])
write('status_effects',status)
# Affinity, distinct visual direction, modest resistances balanced by weaknesses.
people_rows=[
('Humans','Menschen','Human Vanguard','adaptable cityfolk and valley settlers','silver compass on blue linen','#b4c8dd','initiative','human','sunborne|riverborn|highland','fair,olive,brown,deep brown','brown,black,blond,red,grey','hazel,brown,blue,green,grey',{},{}),
('High Elves','Hochelfen','Highborn Arcana','star-reading scholars and bright glass citadels','ivory star in gold crescent','#e6ce81','accuracy','high_elf','starborn|glasskin|dawnborn','porcelain,champagne,pale gold,olive','silver,gold,white,ash brown','violet,amber,blue,green',{'arcane':.08,'shadow':-.07},{}),
('Dark Elves','Dunkelelfen','Gloamweave','hidden lantern cities and shadowglass artistry','silver crescent on indigo silk','#9a84ce','crit','dark_elf','gloam|cavern|nocturne','ashen violet,slate grey,deep umber,indigo','white,black,silver,dark violet','red,lavender,gold,silver',{'shadow':.08,'holy':-.07},{}),
('Wood Elves','Waldelfen','Verdant Hunt','forest canopy settlements and rootbound traditions','leaf-and-antler motif','#7fac7a','evasion','wood_elf','canopy|riverleaf|briar','warm bronze,olive,tan,umber','copper,chestnut,green-black,blond','green,hazel,amber,brown',{'nature':.08,'fire':-.07},{}),
('Dwarves','Zwerge','Mountain Forge','deep halls and mountain craft guilds','anvil beneath mountain peak','#c2a073','defense','dwarf','granite|copperhall|frosthold','fair,olive,russet,brown','black,brown,red,grey,white','brown,blue,amber,grey',{'earth':.08,'air':-.07},{}),
('Orcs','Orks','Iron Horde','diverse steppe and mesa confederacies','crossed pennants on iron','#95ad69','attack','orc','steppe|mesa|ashland','olive green,jade,grey-green,ochre','black,brown,grey,white','amber,brown,gold,red',{'physical':.06,'psychic':-.06},{}),
('Goblins','Goblins',"Tinker's Ingenuity",'small inventive citizens of canal towns and alchemical workshops','bright brass gear and green gem','#a5d570','status_accuracy','goblin','canal|burrow|forge','moss green,ochre,olive,grey-green','black,red,brown,white','amber,orange,brown,green',{'poison':.08,'physical':-.07},{}),
('Trolls','Trolle','Stoneblood','tall robust folk of ravines and ancient groves','stone spiral and living vine','#839f72','defense','troll','crag|mire|grove','stone grey,moss green,blue-grey,earth brown','black,moss green,grey,brown','amber,green,blue,brown',{'earth':.06,'fire':-.08},{}),
('Undead','Untote','Grave Legacy','self-governing remembered souls and reclaimed bodies','candle inside ivory arch','#a8b2bc','resistance','undead','skeleton|revenant|zombie|lich|cursed_dead','bone white,grey,ashen blue,pallid','none,white,black,grey','blue glow,amber glow,white glow',{'unholy':.12,'holy':-.12,'poison':.08},{'bleeding':.65,'poisoned':.18}),
('Dragonkin','Drachenvolk','Dragonkin Aegis','draconic humanoids of the glass cliffs','dragon scale and flame','#d9915a','resistance','dragonkin','embercrest|stormcrest|frostcrest','copper scales,golden scales,azure scales,crimson scales,obsidian scales','none,dark crest,pale crest','gold slit pupils,emerald slit pupils,silver slit pupils',{'fire':.06,'frost':.04,'psychic':-.08},{}),
('Lizardfolk','Echsenvolk','Marshward','humanoid reptilian peoples of river cities and salt flats','reed and ripple emblem','#6fb4a2','initiative','lizardfolk','delta|saltflat|rainforest','jade scales,sand scales,emerald scales,blue scales','none,fin ridge','gold slit pupils,green slit pupils,amber slit pupils',{'water':.07,'frost':-.07},{}),
('Fae','Feenwesen','Fae Court','adult humanoid wanderers from the living mirror plane','silver moth and blue lantern','#c5a7e7','evasion','fae','moonwing|bloom|mirror','pale lilac,pearl,rose gold,green tinted,brown','silver,lavender,green,rose,brown','opalescent,green,pink,blue,amber',{'psychic':.08,'earth':-.07},{}),
('Infernals','Infernalwesen','Infernal Compact','independent horned folk with ember-plane ancestry and varied loyalties','obsidian horn and ember','#e17d68','attack','infernal','ember|ash|obsidian','deep red,umber,lavender,ashen red,black','black,white,red,brown','amber,red,gold,violet',{'fire':.09,'unholy':.05,'holy':-.12},{}),
('Celestials','Himmelswesen','Celestial Vow','radiant humanoid travelers from the lantern heights','eight-point star over ivory wings','#f0dda3','status_resistance','celestial','dawn|starlight|halo','warm gold,pearl,light bronze,deep brown,ivory','gold,white,silver,black','gold,blue,white,amber',{'holy':.12,'unholy':-.12},{}),
('Elementals','Elementarwesen','Elemental Echo','sentient humanoid bodies woven from elemental aether','six facets around a central gem','#7ccfdf','status_accuracy','elemental','fire|water|earth|air|frost|lightning','luminous elemental body','none,energy crest','luminous eyes',{},{}),
('Constructs','Konstrukte','Construct Core','self-aware crafted bodies animated by rune hearts','geometric rune in metal circle','#a9b5b8','defense','construct','stone_guardian|metal_golem|crystal_construct|enchanted_armor|arcane_automaton','polished stone,bronze,steel,crystal','none,carved crest','rune-lit eyes,amber crystals,blue crystals',{'physical':.08,'lightning':-.08},{'poisoned':.40,'bleeding':.55}),
]
species={};factions={}
# weighted individual details: a deterministic identity, not a shallow palette swap.
appearance=load(AE/'appearance.json')
appearance.update(origin=wp(['Eldervale market city','frontier village','Aetherglass Accord enclave','remote valley settlement']),armor_style=wp(['layered adventurer armor','embroidered travelling cloak','scored leather and polished metal','ceremonial runic fabrics']),clothes=wp(['weathered traveler clothes','woven layered tunic','tailored fantasy coat','formal court robes']),ears=wp(['rounded ears']),horns=wp(['none']),wings=wp(['none']),scales=wp(['none']),body_material=wp(['organic skin']),elemental_aura=wp(['none']),faith=wp(['private convictions','Aetherglass Accord traditions','local shrine traditions','no formal faith']),magic_affinity=wp(['disciplined practice','intuitive talent','mundane craft','patient study']),facial_hair=wp(['clean shaven','short beard','braided beard','light stubble']),motivation=wp(['restore peace to a frontier settlement','discover a forgotten craft','protect a chosen family','learn a mysterious tradition','repay a long-standing favor']),training_background=wp(['guild apprenticeship','village mentor','traveling tutor','local militia','private study']))

# Fantasy-specific details replace inherited arena visual placeholders.
appearance.update({k:wp(v) for k,v in {'headwear': [('none', 7), ('embroidered adventurer hood', 4), ('beaten iron circlet', 3), ('leather headband', 3), ('silver leaf circlet', 2), ('runic battle helm', 2), ('woven travel scarf', 2), ('polished gemstone diadem', 1)], 'accessory': ['weathered leather belt', 'rune-bound satchel', 'carved wooden charm', 'filigree brooch', 'small crystal focus', 'linen traveling pack', 'glass talisman', 'woven cord bracelet', 'none'], 'ornament': ['bronze pendant', 'silver filigree ring', 'polished gemstone beads', 'enameled brooch', 'carved wooden keepsake', 'rune-etched armlet', 'bone-white beads', 'woven ribbon', 'none'], 'cultural_symbol': ['abstract aetherglass glyph', 'leaf embroidery', 'geometric rune trim', 'plain fabric', 'copper sunburst motif', 'woven moon sigil', 'small star charm', 'local guild seal'], 'facial_expression': ['composed expression', 'gentle smile', 'focused expression', 'calm confident gaze', 'thoughtful expression', 'playful grin', 'stoic stern expression', 'curious gaze', 'weathered patience'], 'tattoo': [('none', 7), ('subtle decorative rune', 2), ('small faded floral tattoo', 1), ('geometric arm pattern', 1), ('tiny clan emblem', 1)], 'scar': [('none', 6), ('small healed scar on brow', 1), ('faint healed cheek scar', 1), ('fine healed nose scar', 1), ('old healed chin scar', 1)], 'piercing': [('none', 6), ('small bronze hoop earrings', 2), ('silver ear cuff', 2), ('single gemstone ear stud', 1), ('subtle gold nose ring', 1)]}.items()})
write('appearance',appearance)
special_sub={
 'skeleton':('Animated skeleton','Belebtes Skelett','articulated ivory skeletal structure under intact fantasy gear',{'skin':wp(['ivory bone','weathered bone','rune-etched bones']),'body_material':wp(['animated bone']),'hair_color':wp(['none'])}),
 'revenant':('Revenant','Wiederkehrer','pale preserved humanoid with luminous eyes',{'skin':wp(['ashen skin','pale grey skin']),'body_material':wp(['preserved undead flesh'])}),
 'zombie':('Intelligent revenant','Intelligenter Zombie','weathered intact undead humanoid, no gore',{'skin':wp(['green-grey skin','pale ochre skin']),'body_material':wp(['preserved undead flesh'])}),
 'lich':('Lich-like','Lich-artig','ancient skeletal sorcerous body under ornate woven robes',{'skin':wp(['bone white','obsidian bone']),'body_material':wp(['enchanted bone']),'hair_color':wp(['none'])}),
 'cursed_dead':('Cursed dead','Verfluchter Verstorbener','quiet spectral glow around intact humanoid',{'skin':wp(['lavender-grey skin','pale blue skin'])}),
 'stone_guardian':('Stone Guardian','Steinwächter','carved stone body with glowing joints',{'body_material':wp(['granite','sandstone','marble']),'skin':wp(['carved mineral surface'])}),
 'metal_golem':('Metal Golem','Metallgolem','layered metal limbs and rune joints',{'body_material':wp(['bronze','iron','silvered alloy']),'skin':wp(['hammered metal surface'])}),
 'crystal_construct':('Crystal Construct','Kristallkonstrukt','faceted crystalline humanoid',{'body_material':wp(['amethyst','quartz','sapphire crystal']),'skin':wp(['faceted crystal surface'])}),
 'enchanted_armor':('Enchanted Armor','Verzauberte Rüstung','animated hollow suit of enchanted armor',{'body_material':wp(['animated steel','animated bronze']),'skin':wp(['engraved armor plates'])}),
 'arcane_automaton':('Arcane Automaton','Arkaner Automat','ceramic and brass articulated fantasy automaton',{'body_material':wp(['porcelain and brass','lacquered wood and copper']),'skin':wp(['articulated crafted surface'])}),
}
for typ in ['fire','water','earth','air','frost','lightning']:
 material={'fire':'flowing amber flame','water':'rippling translucent water','earth':'layered terrestrial stone','air':'swirling translucent air','frost':'blue-white ice crystal','lightning':'luminous electric filaments'}[typ]
 special_sub[typ]=(typ.title(),{'fire':'Feuer','water':'Wasser','earth':'Erde','air':'Luft','frost':'Frost','lightning':'Blitz'}[typ],f'adult humanoid silhouette formed from {material}',{'skin':wp([material]),'body_material':wp([material]),'elemental_aura':wp([f'{typ} aether glow']),'hair_color':wp(['none'])})
for pid,row in zip(M,people_rows):
 name,name_de,setname,desc,symbol,color,stat,sp,subs,skins,hair,eyes,res,sres=row
 tr(name,name_de)
 desc=f'{name}: {desc}. A people of Eldervale under the Aetherglass Accord, with individual loyalties and different paths.'
 people_de=['Anpassungsfähige Stadtbewohner und Talsiedler','Sternkundler und helle Gläserne Zitadellen','Verborgene Laternenstädte und Schattenglaskunst','Waldkronensiedlungen und wurzelverbundene Traditionen','Tiefe Hallen und Handwerkergilden der Berge','Vielfältige Bündnisse der Steppe und Hochebenen','Kleine erfinderische Bewohner von Kanalstädten und alchemistischen Werkstätten','Große robuste Bewohner von Schluchten und alten Hainen','Selbstbestimmte erinnernde Seelen in wiederbelebten Körpern','Drachenähnliche Humanoide der Glasklippen','Reptilienartige Humanoide der Flussstädte und Salzebenen','Erwachsene humanoide Wanderer der lebenden Spiegelebene','Unabhängige gehörnte Bewohner infernaler Abstammung mit vielfältigen Bindungen','Strahlende humanoide Reisende der Laternenhöhen','Bewusste humanoide Gestalten aus elementarem Äther','Selbstbewusste gefertigte Körper mit belebten Runenherzen']
 tr(desc,f'{name_de}: {people_de[list(M).index(pid)]}. Ein Volk von Eldervale unter dem Ätherglasbund mit individuellen Loyalitäten und unterschiedlichen Wegen.')
 prof=dict(name=name,species=sp,name_pool=pid,allowed_classes=sum(M[pid],[]),actual_age_max=100 if pid in ('humans','orcs','goblins','lizardfolk') else 600,portrait_hint=row[3],resistances=res,status_resistances=sres,appearance={'skin':wp(skins.split(',')),'hair_color':wp(hair.split(',')),'eye_color':wp(eyes.split(',')),'clothes':wp([f'{row[3].split(" and ")[0]} inspired travel gear','individual artisan robes','practical tailored adventurer outfit']),'armor_style':wp(['scored leather and embroidered fabric','ornate local metalwork','light rune-worked field armor'])},subtypes=[])
 if pid in ('high_elves','dark_elves','wood_elves','fae','goblins','orcs','trolls'):prof['appearance']['ears']=wp([('pointed ears',6),('long tapered ears',4)])
 if pid=='dwarves':prof['appearance'].update(body_build=wp(['compact muscular','compact broad','compact slender','compact athletic']),facial_hair=wp(['clean shaven','braided beard','short beard','long decorated beard']))
 if pid=='goblins':prof['appearance']['body_build']=wp([('small wiry adult',5),('small stocky adult',3),('small athletic adult',2)])
 if pid=='trolls':prof['appearance']['body_build']=wp([('tall muscular adult',4),('tall slender adult',3),('broad robust adult',3)])
 if pid in ('dragonkin','lizardfolk'):
  prof['appearance'].update(scales=wp(skins.split(',')),body_material=wp(['organic scaled hide']),horns=wp(['small crest horns','large swept horns','none']) if pid=='dragonkin' else wp(['none','small bony crests']),wings=wp([('none',7),('folded draconic wings',3)]) if pid=='dragonkin' else wp(['none']),facial_hair=wp(['none']))
 if pid in ('dragonkin','lizardfolk'):
  prof['appearance'].update(face=wp(['reptilian humanoid muzzle','angular draconic facial structure','long reptilian facial planes']),hair_texture=wp(['none','subtle cranial ridges']),hair_length=wp(['none']),hairstyle=wp(['scale crest','fin crest','none']),eye_shape=wp(['reptilian slit eyes','expressive reptilian eyes']))
 if pid=='fae':prof['appearance']['wings']=wp([('none',4),('delicate translucent adult wings',3),('luminous moth wings',3)])
 if pid=='infernals':prof['appearance']['horns']=wp(['curled horns','straight obsidian horns','swept horns','short horns']);prof['appearance']['elemental_aura']=wp(['faint ember glow','none','dim violet glow'])
 if pid=='celestials':prof['appearance']['wings']=wp([('none',4),('folded ivory wings',3),('translucent light wings',3)]);prof['appearance']['elemental_aura']=wp(['soft gold halo','faint starfield','none'])
 if pid in ('elementals','constructs','undead'):
  prof['biological']=False;prof['appearance'].update(facial_hair=wp(['none']),hair_length=wp(['none']),hairstyle=wp(['none']))
 if pid in ('elementals','constructs'):
  prof['appearance'].update(face=wp(['sculpted humanoid face','angular enchanted face','stylized rune-lit face']),tattoo=wp(['none','subtle rune markings']),piercing=wp(['none']),scar=wp(['none','weathered surface marks']))
 for sub in subs.split('|'):
  # elemental IDs are globally unique in this module.
  sn,sd,hint,ov=special_sub.get(sub,(sub.replace('_',' ').title(),sub.replace('_',' ').title(),f'{sub} tradition, {row[3]}',{}))
  sub_de={'sunborne':'Sonnenland','riverborn':'Flussland','highland':'Hochland','starborn':'Sterngeboren','glasskin':'Glashaut','dawnborn':'Dämmerungsgeboren','gloam':'Zwielicht','cavern':'Höhlenland','nocturne':'Nachtland','canopy':'Waldkrone','riverleaf':'Flussblatt','briar':'Dornenland','granite':'Granit','copperhall':'Kupferhalle','frosthold':'Frostfeste','steppe':'Steppe','mesa':'Hochebene','ashland':'Aschenland','canal':'Kanalstadt','burrow':'Erdhöhle','forge':'Schmiedestadt','crag':'Felsklippe','mire':'Moorland','grove':'Hain','embercrest':'Glutkamm','stormcrest':'Sturmkamm','frostcrest':'Frostkamm','delta':'Delta','saltflat':'Salzebene','rainforest':'Regenwald','moonwing':'Mondflügel','bloom':'Blüte','mirror':'Spiegel','ember':'Glut','ash':'Asche','obsidian':'Obsidian','dawn':'Morgendämmerung','starlight':'Sternenlicht','halo':'Heiligenschein'}
  sd=sub_de.get(sub,sd);tr(sn,sd)
  subres={}
  if pid=='elementals':
   opposites={'fire':'water','water':'lightning','earth':'air','air':'earth','frost':'fire','lightning':'earth'}
   subres={sub:.20,opposites[sub]:-.15}
  if pid=='dragonkin':
   typ={'embercrest':'fire','stormcrest':'lightning','frostcrest':'frost'}[sub];subres={typ:.07}
   colors={'embercrest':['copper scales','crimson scales','golden scales'],'stormcrest':['azure scales','obsidian scales','silver scales'],'frostcrest':['ivory scales','pale blue scales','silver scales']}[sub]
   ov={'skin':wp(colors),'scales':wp(colors),'elemental_aura':wp([(f'faint {typ} glow',3),('none',7)])}
   hint=f'adult draconic humanoid with {typ}-aligned crest and articulated scales'
  forms=wp(['adult humanoid'])
  prof['subtypes'].append(dict(id=sub,name=sn,weight=3 if sub==subs.split('|')[0] else 2,forms=forms,traits=hint,portrait_hint=hint,appearance=ov,resistances=subres))
 species[pid]=prof
 vals={'attack':[.018,.027,.036,.045],'hp':[.022,.034,.045,.055],'crit':[.024,.036,.048,.060],'evasion':[.014,.022,.030,.037],'defense':[.024,.036,.048,.060],'accuracy':[.02,.03,.04,.05],'initiative':[.02,.03,.04,.05],'status_accuracy':[.02,.03,.04,.05],'status_resistance':[.025,.038,.05,.06],'resistance':[.013,.020,.027,.034]}[stat]
 # First mirrored audit: the weakest same-school teams receive modest
 # formation-only bonuses. The strongest two receive a small reduction.
 vals={'humans':[.027,.041,.053,.065],'goblins':[.03,.047,.061,.075],
       'elementals':[.03,.047,.061,.075],'wood_elves':[.016,.025,.033,.040],
       'trolls':[.021,.031,.042,.053],'fae':[.012,.019,.026,.032]}.get(pid,vals)
 factions[pid]=dict(id=pid,name=name,description=desc,theme=symbol,color=color,bonus_stat=stat,bonus_two=vals[0],bonus_three=vals[1],bonus_four=vals[2],bonus_five=vals[3],set_id='faction_'+pid,set_name=setname,icon_prompt=f'{symbol}, centered ornate fantasy faction crest, neutral charcoal backdrop, no text')
write('species',species)
oldf=load(OUT/'factions.json') if (OUT/'factions.json').exists() else {}
f={**load(AE/'factions.json'),**oldf,'assignment':'explicit','label':'People','label_plural':'Peoples','group_label':'People','factions':factions,'sets':oldf.get('sets',{}),'gear_tiers':oldf.get('gear_tiers',[]),'tiers':[[0,'Traveler'],[15,'Friend'],[50,'Ally'],[120,'Honored'],[250,'Aetherbound'],[450,'Accord Champion']]}
write('factions',f)
# Distinct phonotactic conventions, given names and clan names / descriptive titles.
# Hand-selected prefixes + endings are original fictional formations.
nameparts=[
('Ael Bri Car Dor El Fin Gal Hal Iri Jen Kael Len Mer Nor Oren Perr Quin Rho Sen Tal Venn Ysol','a ia elle in ora ette ena iss yne','an en ic or us ard ell ian on','Ash Brook Dawn Fern Flint Grey Hill Lake Oak Reed River Stone Vale West','borne ford haven crest wood heart field way bridge fall'),
('Ael Auri Cael Elen Eri Fael Ily Liora Mael Nym Oriel Sael Sere Thae Vael Yrael','a ia iel eth ara isse yne','ion ir el or an aeth il','Star Dawn Glass Aether Sun Moon Silver Lumen Gleam Ethyr','song crest veil ray weft prism light spire'),
('Dra Dha Esh Iri Jhal Kha Leth Mor Nae Nys Orz Rae Syth Tha Vel Vyr Zha','ra ia issa yth ene esh ara','rin ar eth os ek ir yn','Gloam Night Obsidian Umber Dusk Shadow Veil Ash Mist Noct','weave veil glass thorn watch seal dusk bind'),
('Ari Bri Caer Dae Eri Fae Glyn Hale Iri Leth Miri Nela Oa Ren Syle Tiri Vara','a elle ia enna ene yth iss','an el en or ir aen yr','Fern Willow Alder Birch Moss Leaf Rain Briar Oak Elm Reed Petal','song root bough shade bow bloom trail brook'),
('Bram Drun Dval Eir Frid Gar Grun Hal Hild Ivar Keld Kora Mag Norn Orun Ragn Tor Veld','a ild ina ra ette run da','in ar ak or un ald und','Bronze Iron Copper Stone Anvil Flint Granite Ember Forge Silver','beard hammer hand hearth smith pick shield deep'),
('Ag Bar Dra Ghar Gra Gro Har Ka Karg Kor Mog Nar Ogr Rakh Rog Thar Ur Varg Zog','a ara ia ush ra nga zha','ak og uk ar ag on uk','Iron Ash Red Flint Wolf Thunder Stone Ember Black Horn','claw fist stride shield howl tusk forge heart'),
('Bix Blik Brik Dex Fiz Gik Gim Jix Kik Klip Krik Nix Pip Rix Skit Snip Tix Vix Zib','a i ix ette zi li','o ik oz it ag ek','Copper Spark Gear Tin Bottle Pebble Brass Cog Tink Glass','twist knob cap spring wink whistle craft pocket'),
('Bal Brum Dag Dral Grol Grun Kral Lug Mal Mar Mog Oth Rul Thol Tor Trol Ulg Vrum','a ula ira ara na','ok un ul oth og rum','Crag Moss Granite Ravine Mire Stone Root Boulder Fern Clay','stride back heart hand skin brow mantle song'),
('Ari Cael Dar Eira El Inis Jora Kael Leth Mara Nera Oren Rha Ser Thae Vey','a ia eth elle ara iss','an or eth ir en ael','Candle Ash Grave Ivory Bone Echo Dusk Veil Quiet Memory','keeper watch lantern heart oath song remnant key'),
('Azh Bar Draz Esh Ghar Izk Khar Kraz Nahr Ozh Rakh Sarth Thaz Uzh Vark Zhar','a ara ira esh isza','ak ar oth ek az ir','Ember Scale Storm Frost Flame Quartz Copper Jade Ash Thunder','crest breath wing heart horn claw ridge coil'),
('Aks Az Chis Iss Jass Kess Kiz Liss Nesh Rass Sesh Shis Tass Tess Viss Zes','a ia asa issa esh','ak iss ar ez ek osh','Reed Delta Silt Rain Marsh Sand Tide River Salt Jade','fin scale current ridge bank stride pool claw'),
('Auri Bloom Celi Deli Ephy Fira Glim Ilya Jora Luma Meli Mira Niy Oriel Pixie Seli Tali Veya','a ia elle isse yne ael','en ir el in or ael','Moon Petal Mirror Moth Silk Pearl Glitter Rain Dream Dew','dance wing lantern song whisper thread bloom veil'),
('Az Bael Cind Daer Esh Fhar Gha Izz Kaer Mal Nah Ozz Rha Sarr Thaz Vael Zair','a ara ia isse eth','ar az ath ir on ek','Ember Ash Coal Obsidian Cinder Flame Smoke Rune Night Garnet','oath horn veil spark heart mantle crest eye'),
('Ael Auri Ceph Dael Eir Elis Fael Iriel Joha Liora Mera Nael Oriel Seraph Tera Uriel Vala','a ia iel elle ara yne','ion el ir an or ael','Dawn Star Halo Light Cloud Gold Pearl Lumen Sky Aurum','vow ray wing crest lantern watch mirror shield'),
('Aeth Brill Crys Daro Eon Flae Gale Iona Jett Luma Mora Nix Ora Pyr Quar Rho Sile Teth Vort','a ia ene ae ora','on ar ir os ix ul','Fire Frost Stone Rain Gale Cloud Spark Wave Quartz Thunder','flow shard pulse glow core crest tide current'),
('Axiom Brax Cera Cyra Delt Echo Ferr Gema Iona Kora Lux Mera Nexo Orax Penta Quill Rune Sera Tera Vox','a ia ax eta en','on or ix um ar en','Stone Brass Rune Crystal Iron Quartz Gold Silver Glyph Copper','heart frame hinge core seal facet engine keeper'),
]
pools={}
for pid,(prefix,fend,mend,lastpref,lastend) in zip(M,nameparts):
 female=sorted({x+y for x in prefix.split() for y in fend.split()}); male=sorted({x+y for x in prefix.split() for y in mend.split()})
 last=sorted({x+y for x in lastpref.split() for y in lastend.split()})
 pools[pid]={'first':sorted(set(female+male)),'first_female':female,'first_male':male,'first_nonbinary':sorted(set(female+male)), 'last':last,'naming_convention':f'{pid}: original given name and culturally bound clan byname; constructed fantasy phonotactics', 'alias':[lastpref.split()[0]+lastend.split()[0],lastpref.split()[-1]+lastend.split()[-1]]}
write('names',{'pool_policy':'strict','first':pools['humans']['first'],'last':pools['humans']['last'],'alias':pools['humans']['alias'],'pools':pools},MODULE/'names')
# Ability catalog: one line is one intentionally composed move.
# Columns EN | DE | target (e enemy, a ally, E group enemies, A group friends,
# r random enemies, R random allies, s self, p passive) | cost | cooldown | effects.
# DSL: d:type:power[:pierce], b:status:bonus, x:execute, l:lifesteal,
# c:crit_bonus, h:hurt_bonus; z:status:duration:chance[:self],
# heal, shield, cleanse, dispel, revive, resource, drain, transfer,
# summon, pass, type, counter, survive, round, opening, reflect, team.
# Powers are in engine units, all bounded. Single-target status attacks
# deliberately sacrifice some raw damage, area skills trade per-target damage.
CAT={}
CAT['warrior']="""Iron Edge | Eisenkante | e | 1 | 1 | d:physical:1.04:0.14
Shield Bash | Schildstoß | e | 2 | 3 | d:physical:.75 z:stunned:1:.62
Bulwark | Bollwerk | s | 2 | 3 | shield:.17 z:guarded:2:1
Crescent Sweep | Halbmondhieb | r | 2 | 2 | d:physical:.70 z:exposed:2:.45
Battle Stance | Kampfhaltung | s | 1 | 3 | z:empowered:2:1 z:focused:2:1
Iron Intercession | Eiserner Beistand | a | 2 | 3 | shield:.19 z:warded:2:1
Hammerfall | Hammersturz | e | 3 | 3 | d:physical:1.62:0.25
Rallying Banner | Sammelbanner | A | 3 | 4 | z:inspired:2:1 shield:.055
Defiant Blow | Trotzhieb | e | 2 | 2 | d:physical:1.06 h:.40 shield:.06:self
Unyielding Formation | Unbeugsame Formation | A | 3 | 4 | z:guarded:2:1 cleanse:1
Last Bastion | Letztes Bollwerk | s | 3 | 4 | shield:.28 heal:.10
Warfront Reversal | Frontwende | e | 3 | 3 | d:physical:1.27 b:exposed:.35 z:counterattack:2:1:self
Plate Discipline | Plattendisziplin | p | 0 | 0 | pass:defense:.09
Weathered Armor | Bewährte Rüstung | p | 0 | 0 | opening:.13
Unbroken Will | Ungebrochener Wille | p | 0 | 0 | survive:.18
Shield Companion | Schildgefährte | p | 0 | 0 | pass:hp:.065 team:.025"""
CAT['paladin']="""Dawnstrike | Morgenschlag | e | 1 | 1 | d:holy:1.02 z:blessed:1:1:self
Merciful Light | Gnadenlicht | a | 2 | 2 | heal:.21 cleanse:1
Celestial Aegis | Himmlischer Schutzschild | a | 2 | 3 | shield:.20 z:warded:2:1
Judgment Ray | Urteilsstrahl | e | 2 | 3 | d:holy:1.15 z:corrupted:2:.40
Radiant Sweep | Strahlender Schwung | r | 2 | 2 | d:holy:.72 z:blinded:1:.48
Vow of Dawn | Schwur der Dämmerung | A | 3 | 4 | z:blessed:2:1 shield:.055
Sanctuary Bell | Heiligtumsglocke | A | 3 | 4 | heal:.10 cleanse:1
Lightbound Hammer | Lichtgebundener Hammer | e | 3 | 3 | d:holy:1.42 b:corrupted:.30
Sunward Stance | Sonnenwacht | s | 2 | 3 | shield:.22 z:counterattack:2:1
Second Sunrise | Zweiter Sonnenaufgang | a | 3 | 5 | revive:.30 heal:.08
Beacon of Resolve | Leuchtfeuer der Entschlossenheit | A | 3 | 4 | z:inspired:2:1 z:regenerating:2:1
Aether Crusade | Ätherkreuzzug | E | 3 | 4 | d:holy:.68 dispel:1
Vigil of Light | Lichtwache | p | 0 | 0 | pass:status_resistance:.10
Dawn Protection | Morgenschutz | p | 0 | 0 | opening:.12
Blessed Iron | Gesegnetes Eisen | p | 0 | 0 | type:holy:.10 pass:defense:.045
Oathkeeper | Schwurhüter | p | 0 | 0 | round:.018 team:.025"""
CAT['berserker']="""Raging Cleave | Rasender Hieb | e | 1 | 1 | d:physical:1.12
Blood Roar | Blutgebrüll | E | 2 | 3 | z:feared:2:.72
Rend Armor | Rüstungsspalt | e | 2 | 2 | d:physical:.94 z:exposed:2:.80
Crimson Whirl | Karminwirbel | r | 2 | 2 | d:physical:.84
Fury Within | Innere Raserei | s | 1 | 3 | z:enraged:2:1 resource:rage:1
Reckoning Axe | Vergeltungsaxt | e | 3 | 3 | d:physical:1.52 h:.30
Fierce Recovery | Grimmige Erholung | s | 2 | 3 | heal:.17 z:empowered:1:1
Storm of Blades | Klingensturm | E | 3 | 4 | d:physical:.75 z:bleeding:2:.60
Ruthless Pursuit | Unerbittliche Jagd | e | 2 | 2 | d:physical:1.05 x:.35
Feral Counter | Wilder Gegenstoß | s | 2 | 3 | z:counterattack:2:1 shield:.09
Wrath of Ancients | Zorn der Ahnen | e | 3 | 4 | d:physical:1.68:0.18 z:enraged:1:1:self
Crimson Rally | Blutroter Aufruf | A | 3 | 4 | z:empowered:1:1 z:haste:1:1
Rage Tempered | Gezähmter Zorn | p | 0 | 0 | type:physical:.10
Scarred Resolve | Vernarbter Wille | p | 0 | 0 | pass:attack:.075
Last Ember | Letzte Glut | p | 0 | 0 | survive:.15
Raging Rhythm | Rasender Rhythmus | p | 0 | 0 | pass:crit:.055 pass:initiative:.055"""
CAT['ranger']="""Briar Arrow | Dornpfeil | e | 1 | 1 | d:physical:1.06
Hawkeye | Habichtsauge | s | 1 | 3 | z:focused:3:1
Snaring Arrow | Fesselpfeil | e | 2 | 2 | d:physical:.78 z:rooted:2:.78
Thorn Volley | Dornensalve | r | 2 | 2 | d:nature:.73 z:poisoned:2:.55
Hunter Mark | Jägermarke | e | 1 | 2 | z:marked:3:.95 d:physical:.48
Windstep | Windschritt | s | 2 | 3 | z:spectral_veil:2:1 z:haste:2:1
Piercing Flight | Durchdringender Flug | e | 3 | 3 | d:physical:1.55:0.28
Wild Hunt | Wilde Jagd | r | 3 | 3 | d:physical:.90 b:marked:.30
Call of the Wolf | Ruf des Wolfes | s | 3 | 5 | summon:wolf_companion
Barkbound Trap | Rindenfalle | e | 2 | 3 | z:rooted:3:.85 z:weakened:2:.65
Canopy Rain | Kronenregen | E | 3 | 4 | d:physical:.76 z:slowed:2:.55
Wayfinder Signal | Pfadfindersignal | A | 3 | 3 | z:focused:2:1 z:haste:1:1
Trail Sense | Spürsinn | p | 0 | 0 | pass:accuracy:.075
Longbow Rhythm | Langbogentakt | p | 0 | 0 | type:physical:.10
Forest Patience | Waldgeduld | p | 0 | 0 | pass:crit:.055
Silent Glade | Stille Lichtung | p | 0 | 0 | pass:evasion:.06 pass:initiative:.035"""
CAT['assassin']="""Nightshade Strike | Nachtschattenschlag | e | 1 | 1 | d:shadow:1.04 c:.12
Venom Kiss | Giftkuss | e | 2 | 2 | d:poison:.70 z:poisoned:3:.85
Shadowstep | Schattenschritt | s | 1 | 2 | z:spectral_veil:2:1 z:focused:1:1
Quiet Blade | Leise Klinge | e | 2 | 3 | d:physical:.95 z:silenced:1:.72
Twilight Dance | Zwielichttanz | r | 2 | 2 | d:shadow:.78 c:.12
Vanish | Verschwinden | s | 2 | 3 | z:spectral_veil:2:1 cleanse:1
Toxin Requiem | Giftrequiem | e | 3 | 3 | d:poison:1.45 b:poisoned:.40
Sable Threads | Zobelfäden | r | 2 | 3 | z:blinded:1:.80 z:marked:2:.70
Fatal Echo | Tödliches Echo | e | 3 | 3 | d:shadow:1.45 x:.45
Serpent Waltz | Schlangenwalzer | E | 3 | 4 | d:poison:.62 z:poisoned:2:.82
Blindside | Flankenangriff | e | 2 | 2 | d:physical:1.10:0.22 c:.20
Ebon Lullaby | Ebenholzlied | e | 3 | 4 | d:shadow:1.22 z:stunned:1:.64
Veiled Precision | Verhüllte Präzision | p | 0 | 0 | pass:crit:.075
Venom Lore | Giftkunde | p | 0 | 0 | type:poison:.125
Unseen Path | Ungesehener Pfad | p | 0 | 0 | pass:evasion:.075
Twilight Discipline | Zwielichtdisziplin | p | 0 | 0 | type:shadow:.085 pass:initiative:.035"""
CAT['rogue']="""Quick Feint | Schnelle Finte | e | 1 | 1 | d:physical:.91 z:exposed:1:.62
Pocket Sand | Sandwirbel | e | 1 | 2 | z:blinded:2:.83
Staggering Trick | Taumeltrick | e | 2 | 3 | d:physical:.63 z:stunned:1:.74
False Opening | Falsche Lücke | s | 2 | 3 | z:counterattack:2:1 z:spectral_veil:2:1
Silent Escape | Stille Flucht | s | 1 | 3 | cleanse:2 z:haste:1:1
Misdirection | Irreführung | r | 2 | 3 | z:discordant:2:.86
Twin Fangs | Doppelfang | e | 2 | 2 | d:physical:.59 d:shadow:.59
Shadow Snare | Schattenfalle | e | 2 | 3 | d:shadow:.72 z:rooted:2:.84
Scatter Dust | Staubstreu | E | 3 | 4 | z:blinded:1:.75 z:slowed:2:.60
Duelist Reprise | Duellreprise | e | 3 | 3 | d:physical:1.38 b:exposed:.40
Stolen Momentum | Gestohlener Schwung | e | 3 | 3 | d:shadow:.98 transfer:energy:2
Shared Deception | Gemeinsame Täuschung | A | 3 | 4 | z:spectral_veil:1:1 z:focused:1:1
Nimble Fingers | Flinke Finger | p | 0 | 0 | pass:initiative:.09
Feint Expert | Fintenmeister | p | 0 | 0 | counter:.12
Untouchable | Unberührbar | p | 0 | 0 | pass:evasion:.07
Trickster Focus | Trickfokus | p | 0 | 0 | pass:status_accuracy:.065 pass:crit:.035"""
CAT['necromancer']="""Grave Spark | Grabfunke | e | 1 | 1 | d:unholy:1.01
Withering Curse | Welkefluch | e | 1 | 2 | z:cursed:3:.84 d:unholy:.42
Call of the Grave | Ruf des Grabes | s | 3 | 4 | summon:skeletal_guard
Soul Harvest | Seelenernte | e | 2 | 2 | d:shadow:1.10 l:.30
Spectral Shackles | Geisterfesseln | e | 2 | 3 | d:unholy:.70 z:rooted:2:.86
Pale Communion | Fahle Zwiesprache | s | 1 | 3 | resource:mana:3 z:warded:1:1
Ashen Choir | Aschenchor | r | 2 | 3 | d:unholy:.70 z:corrupted:2:.62
Wraith Covenant | Geisterbund | s | 3 | 5 | summon:restless_spirit
Soul Sever | Seelenschnitt | e | 3 | 3 | d:shadow:1.42 b:cursed:.40
Grave Reunion | Grabeswiederkehr | a | 3 | 5 | revive:.27 z:warded:2:1
Mortuary Fog | Grabnebel | E | 3 | 4 | d:unholy:.61 z:cursed:2:.65
Black Reliquary | Schwarzer Reliquienschrein | a | 2 | 3 | shield:.18 z:renewed:2:1
Bone Archive | Knochenarchiv | p | 0 | 0 | type:unholy:.10
Quiet Remembrance | Stilles Gedenken | p | 0 | 0 | pass:status_accuracy:.09
Funeral Lantern | Grabeslaterne | p | 0 | 0 | opening:.11
Nether Heart | Netherherz | p | 0 | 0 | type:shadow:.07 round:.015"""
CAT['warlock']="""Ember Pact | Glutpakt | e | 1 | 1 | d:fire:.98 z:burning:2:.48
Infernal Pact | Infernalpakt | s | 3 | 4 | summon:imp
Soul Bargain | Seelenhandel | e | 2 | 2 | d:unholy:1.06 l:.32
Black Flame | Schwarze Flamme | e | 2 | 3 | d:fire:1.05 z:corrupted:2:.73
Shadow Familiar | Schattenvertrauter | s | 3 | 5 | summon:shadow_familiar
Stygian Ward | Stygischer Schutz | s | 2 | 3 | shield:.19 z:warded:2:1
Searing Chains | Sengende Ketten | r | 2 | 3 | d:fire:.72 z:rooted:2:.68
Crown of Embers | Glutkrone | E | 3 | 4 | d:fire:.67 z:burning:2:.68
Void Offering | Leerenopfer | s | 1 | 3 | resource:mana:3 z:empowered:1:1
Infernal Rend | Höllenschnitt | e | 3 | 3 | d:unholy:1.43 b:corrupted:.35
Soul Exchange | Seelentausch | e | 3 | 3 | d:shadow:.92 transfer:mana:2 z:cursed:1:.5
Obsidian Eclipse | Obsidiansfinsternis | E | 3 | 4 | d:shadow:.58 z:feared:2:.74
Pactkeeper | Pakthüter | p | 0 | 0 | type:fire:.09
Cinderheart | Glutherz | p | 0 | 0 | pass:attack:.065
Soul Reservoir | Seelenspeicher | p | 0 | 0 | pass:hp:.06 round:.018
Forbidden Lexicon | Verbotenes Lexikon | p | 0 | 0 | type:unholy:.085 pass:status_accuracy:.045"""
CAT['mage']="""Arcane Bolt | Arkaner Bolzen | e | 1 | 1 | d:arcane:1.12
Mirror Ward | Spiegelschild | s | 2 | 3 | shield:.18 z:spectral_veil:1:1
Frostbound Prison | Frostgefängnis | e | 2 | 3 | d:frost:.65 z:stunned:1:.68
Aether Needle | Äthernadel | e | 2 | 2 | d:arcane:1.19:0.25
Mana Conduit | Manaleitung | a | 1 | 3 | resource:mana:3 z:lucid:2:1
Fractured Prism | Gebrochenes Prisma | r | 2 | 2 | d:arcane:.77 z:spell_vulnerability:2:.55
Glyph of Null | Rune des Nichts | e | 2 | 3 | dispel:1 drain:mana:2 z:mana_drain:2:.72
Arcane Construct | Arkankonstrukt | s | 3 | 5 | summon:arcane_construct
Astral Refraction | Astralbrechung | A | 3 | 4 | shield:.085 z:warded:2:1
Aether Reservoir | Ätherreservoir | s | 1 | 3 | resource:mana:3 z:focused:1:1
Arcane Cataclysm | Arkaner Kataklysmus | E | 3 | 4 | d:arcane:.81 b:spell_vulnerability:.25
Shattered Continuum | Zerschlagenes Kontinuum | e | 3 | 3 | d:arcane:1.56:0.20 z:slowed:2:.72
Arcane Familiarity | Arkanvertrautheit | p | 0 | 0 | type:arcane:.12
Prism Logic | Prismenlogik | p | 0 | 0 | pass:status_accuracy:.085
Crystal Shield | Kristallschild | p | 0 | 0 | opening:.12
Astral Precision | Astralpräzision | p | 0 | 0 | pass:accuracy:.07 pass:crit:.035"""
CAT['sorcerer']="""Ember Dart | Glutpfeil | e | 1 | 1 | d:fire:.96 z:burning:2:.46
Glacial Needle | Gletschernadel | e | 1 | 1 | d:frost:1.0 z:frostbite:2:.42
Lightning Fork | Blitzgabel | r | 2 | 2 | d:lightning:.80 z:shocked:2:.56
Earthshatter | Erdbruch | e | 2 | 3 | d:earth:1.09 z:exposed:2:.68
Tidal Wall | Gezeitenwand | a | 2 | 3 | shield:.17 cleanse:1
Gale Spiral | Windspirale | r | 2 | 2 | d:air:.78 z:slowed:2:.55
Thunder Dominion | Blitzherrschaft | E | 3 | 4 | d:lightning:.72 z:shocked:2:.72
Cinder Convergence | Glutkonvergenz | e | 3 | 3 | d:fire:1.39 b:burning:.37
Eternal Winter | Ewiger Winter | E | 3 | 4 | d:frost:.60 z:frozen:2:.74
Elemental Convergence | Elementarkonvergenz | e | 3 | 3 | d:earth:.63 d:lightning:.74
Storm Elemental | Sturmelementar | s | 3 | 5 | summon:storm_elemental
Flow of Aether | Ätherfluss | s | 1 | 3 | resource:mana:3 z:haste:1:1
Tempest Affinity | Sturmverbundenheit | p | 0 | 0 | type:lightning:.13
Winterblood | Winterblut | p | 0 | 0 | type:frost:.13
Fireheart | Feuerherz | p | 0 | 0 | type:fire:.13
Elemental Lore | Elementarlehre | p | 0 | 0 | type:earth:.07 type:air:.07 type:water:.07"""
CAT['druid']="""Living Thorn | Lebendiger Dorn | e | 1 | 1 | d:nature:.94 z:rooted:1:.48
Tender Spring | Sanfte Quelle | a | 2 | 2 | heal:.19 z:regenerating:2:1
Briar Circle | Dornenkreis | r | 2 | 3 | d:nature:.65 z:rooted:2:.72
Barkskin | Rindenhaut | a | 2 | 3 | shield:.16 z:thornskin:2:1
Spirit of the Forest | Geist des Waldes | s | 3 | 5 | summon:treant
Emerald Sanctuary | Smaragdheiligtum | A | 3 | 4 | heal:.10 z:regenerating:2:1
Wild Renew | Wilde Erneuerung | a | 2 | 3 | cleanse:2 heal:.14
Stone Root | Steinwurzel | e | 2 | 3 | d:earth:.93 z:earthbind:2:.83
Verdant Burst | Grüner Ausbruch | r | 3 | 3 | d:nature:.85 b:rooted:.30
Moonlit Grove | Mondhain | A | 3 | 4 | shield:.06 z:renewed:2:1
Mending Rain | Heilregen | A | 3 | 4 | heal:.15
Ancient Canopy | Uraltes Kronendach | s | 2 | 3 | resource:mana:2 shield:.12 z:guarded:2:1
Rootbound Heart | Wurzelherz | p | 0 | 0 | pass:hp:.07
Deep Seasons | Tiefe Jahreszeiten | p | 0 | 0 | round:.025
Thorn Lore | Dornenkunde | p | 0 | 0 | type:nature:.10
Leaf Shelter | Blattschutz | p | 0 | 0 | opening:.09 team:.025"""
CAT['shaman']="""Storm Whisper | Sturmflüstern | e | 1 | 1 | d:lightning:.98 z:shocked:2:.48
Ancestral Guidance | Ahnenführung | a | 2 | 3 | heal:.15 z:focused:2:1
Healing Totem | Heiltotem | s | 3 | 5 | summon:healing_totem
Earthspeaker | Erdsprecher | e | 2 | 3 | d:earth:.90 z:earthbind:2:.78
Spirit Bridge | Geisterbrücke | A | 2 | 3 | z:inspired:2:1
Rain Ceremony | Regenzeremonie | A | 3 | 4 | heal:.11 cleanse:1
Ancestral Call | Ahnenruf | s | 3 | 5 | summon:ancestral_spirit
Rolling Tempest | Rollender Sturm | r | 2 | 2 | d:lightning:.79 z:shocked:2:.55
Stone Shelter | Steinschutz | a | 2 | 3 | shield:.18 z:fortified:2:1
Spiritflow | Geisterfluss | s | 1 | 3 | resource:spirit:3 z:lucid:2:1
Skyfire Chorus | Himmelsfeuerchor | E | 3 | 4 | d:lightning:.67 z:blinded:1:.70
Echo of the Ancestors | Echo der Ahnen | A | 3 | 4 | z:warded:2:1 z:haste:2:1
Totem Keeper | Totemhüter | p | 0 | 0 | pass:status_resistance:.09
Stormblood | Sturmblut | p | 0 | 0 | type:lightning:.11
Earth Rhythm | Erdrhythmus | p | 0 | 0 | type:earth:.085 pass:defense:.045
Spirit Song | Geistergesang | p | 0 | 0 | team:.04 round:.012"""
CAT['priest']="""Light Ray | Lichtstrahl | e | 1 | 1 | d:holy:1.03
Healing Grace | Heilende Gnade | a | 2 | 2 | heal:.25
Clear Waters | Klare Wasser | a | 1 | 2 | cleanse:2 heal:.095
Radiant Circle | Strahlenkreis | A | 3 | 4 | heal:.12 cleanse:1
Luminous Ward | Lichtschutz | a | 2 | 3 | shield:.21
Call the Light | Lichtruf | s | 3 | 5 | summon:light_wisp
Word of Courage | Wort des Mutes | A | 2 | 3 | z:inspired:2:1 z:blessed:1:1
Halo of Return | Rückkehrhalo | a | 3 | 5 | revive:.34
Dawn's Refrain | Refrain der Dämmerung | r | 2 | 2 | d:holy:.70 dispel:1
Celestial Waters | Himmelswasser | A | 3 | 4 | heal:.09 z:regenerating:2:1
Blessing of Clarity | Klarheitssegen | a | 2 | 3 | z:temporary_immunity:1:1 heal:.12
Renewal Prayer | Erneuerungsgebet | s | 1 | 3 | resource:mana:3 cleanse:1
Gentle Strength | Sanfte Stärke | p | 0 | 0 | pass:hp:.075
Sunlit Heart | Sonnenherz | p | 0 | 0 | round:.028
Sanctified Study | Geweihte Lehre | p | 0 | 0 | type:holy:.10
Guardian Candle | Schutzkerze | p | 0 | 0 | opening:.12 pass:status_resistance:.045"""
CAT['death_knight']="""Graveblade | Grabklinge | e | 1 | 1 | d:unholy:1.03
Frost Grip | Frostgriff | e | 2 | 3 | d:frost:.75 z:frozen:2:.85
Runic Barrier | Runenbarriere | s | 2 | 3 | shield:.21 z:rune_guard:2:1
Blood Requiem | Blutrequiem | e | 2 | 2 | d:unholy:1.08 l:.38
Black Ice | Schwarzeis | r | 2 | 2 | d:frost:.72 z:frostbite:2:.63
Graveshield | Grabschild | a | 2 | 3 | shield:.18 z:guarded:2:1
Deathcoil | Todesspirale | e | 3 | 3 | d:unholy:1.44 b:cursed:.35
Boneguard Legacy | Knochenschutzvermächtnis | s | 3 | 5 | summon:skeletal_guard
Winter Shroud | Winterschleier | A | 3 | 4 | shield:.06 z:warded:2:1
Dread Banner | Schreckensbanner | E | 3 | 4 | z:feared:2:.76 z:weakened:2:.56
Soulward | Seelenschutz | s | 1 | 3 | resource:runic_power:2 heal:.08
Revenant's Reckoning | Abrechnung des Wiedergängers | e | 3 | 3 | d:frost:1.36 h:.4 shield:.065:self
Rune Plate | Runenplatte | p | 0 | 0 | pass:defense:.085
Frost-forged | Frostgeschmiedet | p | 0 | 0 | type:frost:.105
Undying Oath | Unsterblicher Schwur | p | 0 | 0 | survive:.16
Grave Resolve | Grabesentschlossenheit | p | 0 | 0 | type:unholy:.07 opening:.09"""
CAT['bard']="""Silver Note | Silberton | e | 1 | 1 | d:psychic:1.01
Hymn of Courage | Hymne des Mutes | A | 2 | 3 | z:inspired:2:1
Lullaby of Rain | Regenwiegenlied | r | 2 | 3 | z:slowed:2:.78 z:discordant:2:.65
Dissonant Chord | Dissonanter Akkord | e | 2 | 3 | d:psychic:.84 z:silenced:1:.74
Restoration Verse | Vers der Erholung | a | 2 | 2 | heal:.18 z:renewed:2:1
Wind Aria | Windarie | r | 2 | 2 | d:air:.76 z:exposed:2:.55
March of Stars | Sternenmarsch | A | 3 | 4 | z:haste:2:1 z:focused:1:1
Song of Return | Lied der Rückkehr | a | 3 | 5 | revive:.26
Break the Chorus | Chorbruch | E | 3 | 4 | d:psychic:.61 dispel:1
Ballad of Shelter | Schutzballade | A | 3 | 4 | shield:.075 z:guarded:1:1
Perfect Cadence | Vollendete Kadenz | s | 1 | 3 | resource:inspiration:3 z:lucid:2:1
Final Crescendo | Schlusscrescendo | e | 3 | 3 | d:psychic:1.38 b:discordant:.40
Harmonious Presence | Harmonische Präsenz | p | 0 | 0 | team:.045
Steady Rhythm | Beständiger Rhythmus | p | 0 | 0 | pass:initiative:.09
Silver Tongue | Silberzunge | p | 0 | 0 | pass:status_accuracy:.085
Echoing Refrain | Widerhallender Refrain | p | 0 | 0 | type:psychic:.085 round:.015"""
CAT['monk']="""Open Palm | Offene Hand | e | 1 | 1 | d:physical:1.07
Gale Palm | Windhand | e | 2 | 2 | d:air:.95 z:slowed:2:.72
Still Water | Stilles Wasser | s | 1 | 3 | heal:.13 cleanse:1
Iron Breath | Eiserner Atem | s | 2 | 3 | shield:.18 z:guarded:2:1
Whirlwind Step | Wirbelschritt | r | 2 | 2 | d:air:.77 z:dazed:2:.55
Quiet Mind | Ruhiger Geist | a | 2 | 3 | cleanse:2 z:warded:2:1
Ki Meridian | Ki-Meridian | s | 1 | 3 | resource:ki:3 z:focused:1:1
Flowering Palm | Blütenhand | a | 2 | 2 | heal:.20
Mountain Palm | Berghand | e | 3 | 3 | d:earth:1.42:0.24
Empty Hand Reversal | Leere-Hand-Wende | e | 2 | 3 | d:physical:.93 z:counterattack:2:1:self
Circle of Breath | Atemkreis | A | 3 | 4 | heal:.10 z:haste:1:1
Wind Kata | Windkata | E | 3 | 4 | d:air:.73 z:slowed:2:.60
Patient Heart | Geduldiges Herz | p | 0 | 0 | round:.025
Flowing Footwork | Fließende Schritte | p | 0 | 0 | pass:evasion:.07
Iron Tendons | Eiserne Sehnen | p | 0 | 0 | type:physical:.085 pass:defense:.045
Serene Reflex | Gelassener Reflex | p | 0 | 0 | counter:.14"""
CAT['runemaster']="""Rune Hammer | Runenhammer | e | 1 | 1 | d:earth:1.05
Guardian of Stone | Steinwächter | s | 3 | 5 | summon:stone_elemental
Sigil of Shelter | Schutzsiegel | a | 2 | 3 | shield:.20 z:rune_guard:2:1
Cracked Sigil | Gebrochenes Siegel | e | 2 | 3 | d:arcane:.99 z:spell_vulnerability:2:.82
Bound Geometry | Gebundene Geometrie | r | 2 | 3 | z:rooted:2:.78 d:earth:.57
Runic Reversal | Runenwende | s | 2 | 3 | z:counterattack:2:1 shield:.12
Engraved Resolve | Gravierte Entschlossenheit | A | 3 | 4 | shield:.08 z:fortified:2:1
Living Inscription | Lebende Inschrift | s | 3 | 5 | summon:arcane_construct
Rune Library | Runenbibliothek | s | 1 | 3 | resource:arcane_charges:3 z:lucid:1:1
Fissure Glyph | Spaltrune | e | 3 | 3 | d:earth:1.42:0.25
Circle of Unbinding | Kreis der Entbindung | A | 3 | 4 | cleanse:1 z:warded:2:1
Aether Engraving | Äthergravur | E | 3 | 4 | d:arcane:.66 z:exposed:2:.72
Granite Script | Granitschrift | p | 0 | 0 | pass:defense:.09
Rune Network | Runennetz | p | 0 | 0 | opening:.13
Resonant Glyph | Resonanzglyphe | p | 0 | 0 | type:arcane:.10
Stone Memory | Steingedächtnis | p | 0 | 0 | type:earth:.075 reflect:.06"""
CAT['alchemist']="""Reactive Flask | Reaktivkolben | e | 1 | 1 | d:poison:.98 z:poisoned:2:.50
Mending Elixir | Heilelixier | a | 2 | 2 | heal:.20
Purifying Draught | Reinigungstrank | a | 1 | 2 | cleanse:2
Frost Mixture | Frostmischung | r | 2 | 2 | d:frost:.72 z:frozen:2:.60
Catalytic Mist | Katalysatornebel | r | 2 | 3 | z:exposed:2:.82 z:poisoned:2:.65
Balm of Stone | Steinbalsam | a | 2 | 3 | shield:.17 z:fortified:1:1
Tincture of Clarity | Klarheitstinktur | A | 3 | 4 | z:focused:2:1 cleanse:1
Restorative Vapors | Heildämpfe | A | 3 | 4 | heal:.11 z:renewed:2:1
Cinder Catalyst | Glutkatalysator | e | 3 | 3 | d:fire:1.35 b:poisoned:.40
Compound Frost | Verbundfrost | e | 2 | 3 | d:frost:.86 z:stunned:1:.68
Distilled Focus | Destillierter Fokus | s | 1 | 3 | resource:focus:3 z:lucid:1:1
Prismatic Reagent | Prismenreagenz | E | 3 | 4 | d:poison:.63 z:poisoned:2:.78
Formula Savant | Formelexperte | p | 0 | 0 | pass:status_accuracy:.10
Resilient Constitution | Zähe Konstitution | p | 0 | 0 | pass:hp:.07
Catalyst Lore | Katalysatorkunde | p | 0 | 0 | type:poison:.11
Clear Mind | Klarer Geist | p | 0 | 0 | pass:accuracy:.075 pass:status_resistance:.045"""
CAT['summoner']="""Conjured Bolt | Beschworener Bolzen | e | 1 | 1 | d:arcane:1.04
Call Flame | Flammenruf | s | 3 | 4 | summon:fire_elemental
Call Frost | Frostruf | s | 3 | 4 | summon:frost_elemental
Call Storm | Gewitterruf | s | 3 | 4 | summon:storm_elemental
Call Stone | Steinruf | s | 3 | 4 | summon:stone_elemental
Faerie Covenant | Feenbund | s | 3 | 5 | summon:faerie_ally
Drake Bond | Drachenbund | s | 3 | 5 | summon:drake_whelp
Planar Ward | Planarschutz | a | 2 | 3 | shield:.19 z:warded:1:1
Spirit Mend | Geisterheilung | a | 2 | 2 | heal:.17 z:regenerating:1:1
Gate Resonance | Torresonanz | s | 1 | 3 | resource:mana:3 z:focused:1:1
Shifting Gateway | Wandelndes Tor | r | 2 | 2 | d:arcane:.79 z:slowed:2:.56
Planar Collision | Planarkollision | E | 3 | 4 | d:arcane:.74 z:spell_vulnerability:2:.60
Stable Circle | Stabiler Kreis | p | 0 | 0 | opening:.12
Planar Scholar | Planargelehrter | p | 0 | 0 | pass:status_accuracy:.095
Spirit Lattice | Geistergitter | p | 0 | 0 | team:.045
Aether Anchor | Ätheranker | p | 0 | 0 | type:arcane:.09 pass:hp:.045"""
CAT['spellblade']="""Aether Cut | Ätherschnitt | e | 1 | 1 | d:arcane:1.06
Rune Lunge | Runenausfall | e | 2 | 2 | d:physical:1.16:0.19
Mirror Riposte | Spiegelriposte | s | 2 | 3 | z:counterattack:2:1 z:spectral_veil:2:1
Spellweave | Zaubergewebe | e | 2 | 3 | d:arcane:.93 z:silenced:1:.70
Prism Slash | Prismenhieb | r | 2 | 2 | d:arcane:.78 z:spell_vulnerability:2:.52
Aether Guard | Äthergarde | a | 2 | 3 | shield:.18 z:guarded:2:1
Elemental Edge | Elementarklinge | e | 3 | 3 | d:fire:.68 d:frost:.72
Runic Focus | Runenfokus | s | 1 | 3 | resource:arcane_power:3 z:focused:1:1
Swift Glyph | Schnelle Glyphe | s | 2 | 3 | z:haste:2:1 shield:.09
Starfall Blade | Sternenfallklinge | e | 3 | 3 | d:arcane:1.46 b:spell_vulnerability:.35
Silver Arc | Silberbogen | E | 3 | 4 | d:arcane:.69 dispel:1
Radiant Parry | Strahlenparade | A | 3 | 4 | shield:.065 z:warded:2:1
Dual Discipline | Doppeldisziplin | p | 0 | 0 | type:arcane:.075 type:physical:.075
Rune Reflex | Runenreflex | p | 0 | 0 | counter:.13
Spell Temper | Zauberhärtung | p | 0 | 0 | pass:defense:.065
Aether Footwork | Ätherschritte | p | 0 | 0 | pass:initiative:.07 pass:crit:.035"""
# Volk/Talent gates are explicit. Specializations are unlockable through graph
# capstones; primary skills are chosen from the normal legal level/rank pool.
a=[]; damage_names=dict(zip(D,['physisch','Feuer','Frost','Blitz','Erde','Wasser','Luft','Arkan','Natur','Heilig','Unheilig','Schatten','Gift','Psychisch']))
SDE={x['id']:de[x['name']] for x in status}
SN={x['id']:x['name'] for x in status}
def num(x):return float(x) if '.' in x else int(x)
def parse_effects(encoded):
 effects=[]
 for token in encoded.split():
  op,*p=token.split(':')
  if op=='d':
   e=dict(op='damage',type=p[0],power=num(p[1]))
   if len(p)>2:e['pierce']=num(p[2])
   effects.append(e)
  elif op in ('b','x','l','c','h'):
   e=next(x for x in reversed(effects) if x['op']=='damage')
   if op=='b':e['status_bonus']=dict(status=p[0],power=num(p[1]))
   else:e[{'x':'execute','l':'lifesteal','c':'crit_bonus','h':'hurt_bonus'}[op]]=num(p[0])
  elif op=='z':
   e=dict(op='status',status=p[0],duration=int(p[1]),chance=num(p[2]));effects.append(e)
   if len(p)>3:e['to']=p[3]
  elif op in ('resource','drain','transfer'):
   effects.append(dict(op={'resource':'resource','drain':'drain_resource','transfer':'transfer_resource'}[op],resource=p[0],power=int(p[1])))
  elif op=='summon':effects.append(dict(op='summon',summon=p[0],power=1))
  elif op in ('pass','type'):
   effects.append(dict(op={'pass':'passive_mod','type':'passive_type'}[op],**{'stat' if op=='pass' else 'type':p[0]},power=num(p[1])))
  else:
   e=dict(op={'round':'round_heal','opening':'opening_shield','reflect':'passive_reflect','team':'team_attack'}.get(op,op),power=num(p[0]));effects.append(e)
   if len(p)>1:e['to']=p[1]
 return effects
def describe(e,german=False):
 op=e['op']; p=e.get('power',0)
 if op=='damage':
  typ=damage_names[e['type']] if german else e['type']
  s=f'{typ} ×{p:g}'
  fields={'pierce':('defense bypass','Verteidigungsdurchdringung'),'execute':('bonus below 30% HP','Bonus unter 30% LP'),'lifesteal':('lifesteal','Lebensraub'),'crit_bonus':('crit chance','Kritchance'),'hurt_bonus':('missing HP bonus','Bonus bei LP-Verlust')}
  for k,(en,ger) in fields.items():
   if k in e:s+=f', {e[k]:.0%} {ger if german else en}'
  if 'status_bonus' in e:
   z=e['status_bonus'];s+=f', +{z["power"]:.0%} '+(f'gegen {SDE[z["status"]]}' if german else f'against {SN[z["status"]]}')
  return s
 if op=='status':return f'{(SDE if german else SN)[e["status"]]} ({e["duration"]} '+('Züge' if german else 'turns')+f', {e["chance"]:.0%})'+((' auf sich selbst' if german else ' on self') if e.get('to')=='self' else '')
 if op=='summon':return ('Beschwört ' if german else 'Summons ')+e['summon'].replace('_',' ').title()
 if op in ('resource','drain_resource','transfer_resource'):return f'{p} {e["resource"].replace("_"," ")} '+({'resource':'wiederherstellen','drain_resource':'entziehen','transfer_resource':'transferieren'}[op] if german else {'resource':'restored','drain_resource':'drained','transfer_resource':'transferred'}[op])
 if op in ('cleanse','dispel'):return f'{p:g} '+({'cleanse':'negative Effekte reinigen','dispel':'positive Effekte bannen'}[op] if german else {'cleanse':'negative effects cleansed','dispel':'positive effects dispelled'}[op])
 if op=='passive_mod':return f'+{p:.1%} '+(e['stat'].replace('_',' '))
 if op=='passive_type':return f'+{p:.1%} '+(damage_names[e['type']] if german else e['type'])
 labels={'heal':('HP healed','LP geheilt'),'shield':('HP shield','LP Schild'),'revive':('HP on revival','LP bei Wiederbelebung'),'opening_shield':('opening HP shield','Start-LP-Schild'),'survive':('HP on survival','LP beim Überleben'),'round_heal':('HP recovered per turn','LP-Erholung pro Zug'),'counter':('counter chance','Gegenangriffschance'),'passive_reflect':('damage reflected','Schadensreflexion'),'team_attack':('team attack','Teamangriff')}
 en,ger=labels[op];return f'{p:.1%} {ger if german else en}'+((' auf sich selbst' if german else ' on self') if e.get('to')=='self' else '')
targets={'e':'enemy','a':'ally','E':'all_enemies','A':'all_allies','r':'random_enemies','R':'random_allies','s':'self','p':'self'}
TDE={'e':'Gegner','a':'Verbündeter','E':'Alle Gegner','A':'Alle Verbündeten','r':'Zufällige Gegner','R':'Zufällige Verbündete','s':'Selbst','p':'Passiv'}
# All skills have their own icon concept, effect text and animation channel.
def add_line(line,cls=None,index=0,factions=None,subtypes=None,forced_rank=None,forced_level=None):
 name,den,t,cost,cd,raw=[x.strip() for x in line.split('|')]; id='ar_'+slug(name)
 # Same-name class/path labels are valid, IDs within abilities unique.
 if id in {x['id'] for x in a}:raise ValueError(id)
 effects=parse_effects(raw);ops={e['op'] for e in effects};d=next((x for x in effects if x['op']=='damage'),None)
 category='passive' if t=='p' else 'area' if t in 'Er' and d else 'direct' if d else 'support' if ops&{'heal','revive','cleanse','summon'} else 'control' if t in 'eEr' else 'buff'
 if t=='p':
  rank,level=[(1,1),(2,10),(3,21),(4,32)][min(3,index-12)] if cls else (2,12)
 else:
  rank,level=[(1,1),(1,1),(1,4),(1,6),(1,8),(2,10),(2,12),(2,16),(3,20),(3,24),(4,30),(4,35)][min(11,index)] if cls else (1,1)
 if ops&{'summon'} and cls=='summoner' and index==1:rank,level=1,1
 rank=forced_rank or rank;level=forced_level or level
 cost=int(cost);tag=classmap[cls]['tags'] if cls else []
 theme=(d['type'] if d else 'summon' if 'summon' in ops else 'heal' if 'heal' in ops or 'revive' in ops else 'shield' if 'shield' in ops else 'focus' if t in ('s','p') else 'control')
 desc=f'{name} — '+ '; '.join(describe(e) for e in effects)+'.'
 visual_damage={'physical':'polished steel arc with abstract impact spark','fire':'bright orange-gold swirling flame','frost':'blue crystal snowflake and frozen shards','lightning':'branching violet-white lightning','earth':'floating fractured sandstone and mineral glyph','water':'curling turquoise tide','air':'silver spirals of wind','arcane':'violet geometric aether runes','nature':'emerald vines and leaves','holy':'ivory radiant sunburst','unholy':'black-violet candle flame and skull-shaped rune','shadow':'deep indigo crescent and shadow wisps','poison':'acid-green alchemical droplet and curling mist','psychic':'concentric purple thought waves'}
 visual_status={'stunned':'small orbiting stars','burning':'glowing flame','frozen':'icy lock','shocked':'electric spark','poisoned':'green mist','bleeding':'stylized red droplet','cursed':'shattered dark sigil','silenced':'closed silver mouth symbol','rooted':'twined roots','feared':'dark mask','blinded':'crossed eye symbol','weakened':'cracked blade','regenerating':'green spiral','shielded':'glowing shield','inspired':'raised banner','empowered':'radial light','enraged':'crimson starburst','blessed':'gold halo','corrupted':'crumbling black rune','mana_drain':'drained blue crystal','spell_vulnerability':'cracked arcane prism','exposed':'split shield','slowed':'falling hourglass','temporary_immunity':'white protective circle','counterattack':'crossed curved swords','guarded':'bronze shield','haste':'wind arrow','focused':'silver eye','marked':'target sigil','warded':'prismatic ward','fortified':'layered stone shield','disarmed':'fallen sword','spectral_veil':'translucent crescent','frostbite':'blue crystal vein','soul_scourge':'spectral chain','earthbind':'stone roots','renewed':'green renewal bloom','discordant':'broken musical notes','rune_guard':'runic shield','thornskin':'thorn wreath','dazed':'tilted stars','lucid':'bright multifaceted eye'}
 visuals=[]
 for e in effects:
  op=e['op']
  if op in ('damage','passive_type'):vis=visual_damage[e['type']]
  elif op=='status':vis=visual_status[e['status']]
  elif op=='summon':vis=e['summon'].replace('_',' ')+' emerging from luminous summoning circle'
  elif op in ('resource','drain_resource','transfer_resource'):vis=e['resource'].replace('_',' ')+' energy crystal and flowing runes'
  else:vis={'heal':'gentle green healing light','shield':'golden translucent aegis','cleanse':'fresh water dissolving a dark rune','dispel':'fracturing a hostile spell sigil','revive':'rising luminous silhouette','round_heal':'growing circular flower','opening_shield':'layered shield emblem','counter':'crossing blades','survive':'steadfast flame','passive_reflect':'mirrored armor','team_attack':'crossed pennants','passive_mod':e.get('stat','power').replace('_',' ')+' rune'}.get(op,'mystic glyph')
  if vis not in visuals:visuals.append(vis)
 de_desc=f'{den} — '+ '; '.join(describe(e,True) for e in effects)+'.'
 tr(name,den);tr(desc,de_desc)
 defn=dict(id=id,name=name,description=desc,category=category,target=targets[t],rank=rank,level=level,ap=cost,cooldown=int(cd),max_level=5,accuracy=.96 if d else 1,critical=bool(d),effects=effects,tags=list(dict.fromkeys([theme,*tag])),weight=1,icon=category,animation=theme,icon_prompt=f'{name}, '+', '.join(visuals)+', a single centered high fantasy enamel game icon, bold readable shape, no letters, charcoal-grey background')
 if cls:
  defn['classes']=[cls]
  if t!='p':
   defn['resource_costs']={classmap[cls]['resource']:cost}
   # The most powerful offensive/support techniques additionally use a
   # class-specific secondary pool, while cheap effects remain sustainable.
   second={'warrior':'rage','paladin':'stamina','berserker':'stamina','ranger':'stamina','assassin':'focus','rogue':'focus','necromancer':'spirit','warlock':'arcane_power','mage':'arcane_charges','sorcerer':'arcane_power','druid':'spirit','shaman':'mana','priest':'divine_power','death_knight':'stamina','bard':'mana','monk':'stamina','runemaster':'mana','alchemist':'energy','summoner':'spirit','spellblade':'stamina'}
   if cost==3 and index in (10,11):defn['resource_costs'][second[cls]]=1
 if factions:defn['factions']=factions
 if subtypes:defn['subtypes']=subtypes
 a.append(defn)
 return id
class_ability_ids={}
for cls in C:
 rows=CAT[cls].splitlines()
 assert len(rows)==16,cls
 class_ability_ids[cls]=[add_line(line,cls,i) for i,line in enumerate(rows)]
# Shared actions use AP, ensuring a character with depleted alternate pools still
# has an intentional defensive/support choice. People signatures use AP across
# all compatible classes. No universal holy/unholy class bypass.
shared="""Traveler's Strike | Wanderhieb | e | 1 | 1 | d:physical:1.04
Brace | Standhalten | s | 1 | 2 | shield:.12
Aether Salve | Äthersalbe | a | 2 | 3 | heal:.13 cleanse:1
Fleet Foot | Flinker Schritt | s | 1 | 3 | z:haste:2:1
Disrupting Gesture | Störende Geste | e | 2 | 3 | d:physical:.65 z:weakened:2:.65
Shared Resolve | Gemeinsamer Wille | A | 2 | 4 | z:inspired:1:1
Shield Charm | Schutzamulett | p | 0 | 0 | opening:.075
Travel Seasoning | Reiseerfahrung | p | 0 | 0 | pass:status_resistance:.05"""
for i,line in enumerate(shared.splitlines()):add_line(line,index=i,forced_rank=1 if i<4 else 2,forced_level=1 if i<4 else 12)
sig=[
"Accord Banner | Banner des Bundes | A | 2 | 3 | z:inspired:2:1 shield:.06",
"Star Prism | Sternenprisma | e | 2 | 3 | d:arcane:1.12 z:spell_vulnerability:2:.64",
"Gloam Veil | Dämmerungsschleier | s | 2 | 3 | z:spectral_veil:2:1 z:focused:1:1",
"Living Glade | Lebende Lichtung | A | 2 | 3 | z:regenerating:2:1",
"Forge Oath | Schmiedeschwur | s | 2 | 3 | shield:.18 z:fortified:2:1",
"Iron Warcry | Eiserner Schlachtruf | A | 2 | 4 | z:empowered:1:1 z:focused:1:1",
"Copper Contingency | Kupferne Vorsorge | a | 2 | 3 | shield:.16 heal:.10 cleanse:1",
"Stoneblood Renewal | Steinbluterneuerung | s | 2 | 3 | heal:.18 z:regenerating:2:1",
"Grave Memory | Grabeserinnerung | e | 2 | 3 | d:unholy:1.06 l:.32",
"Dragonfire Breath | Drachenfeueratem | r | 3 | 3 | d:fire:.84 z:burning:2:.62",
"Marsh Current | Marschströmung | e | 2 | 3 | d:water:1.07 z:slowed:2:.75",
"Mirrored Glamour | Spiegelglamour | r | 2 | 3 | z:blinded:1:.82 z:discordant:2:.67",
"Infernal Ember | Infernalglut | e | 2 | 3 | d:fire:1.10 z:burning:2:.72",
"Celestial Benediction | Himmlischer Segen | a | 2 | 3 | heal:.15 z:blessed:2:1",
"Aetherborn Pulse | Ätherimpuls | r | 2 | 3 | d:arcane:.91 z:slowed:2:.68",
"Construct Calibration | Konstrukt-Kalibrierung | s | 2 | 3 | shield:.16 z:guarded:2:1",
]
for pid,line in zip(M,sig):add_line(line,factions=[pid],forced_rank=2,forced_level=10)
for typ,line in zip(['fire','water','earth','air','frost','lightning'],[
"Living Flame | Lebende Flamme | e | 2 | 2 | d:fire:1.08 z:burning:2:.72",
"River's Embrace | Umarmung des Flusses | a | 2 | 2 | heal:.18 cleanse:1",
"Heart of Bedrock | Felsenherz | a | 2 | 3 | shield:.20 z:fortified:1:1",
"Skywhorl | Himmelswirbel | r | 2 | 2 | d:air:.78 z:slowed:2:.66",
"Winter's Core | Winterkern | e | 2 | 3 | d:frost:.94 z:frozen:2:.85",
"Lightning Heart | Blitzherz | r | 2 | 2 | d:lightning:.78 z:shocked:2:.65"]):
 add_line(line,factions=['elementals'],subtypes=[typ],forced_rank=2,forced_level=10)
# First mirrored class audit: summoning remains central but high-frequency
# access of the two strongest schools now costs more and recurs less often.
# Low-performing support/defensive classes receive a modest attack lane.
# No other module is changed. Effect text is recalculated from actual values.
boost={'warrior':1.07,'druid':1.14,'bard':1.16,'death_knight':1.13,'spellblade':1.12}
for ability in a:
 cls=(ability.get('classes') or [''])[0];changed=False
 for e in ability['effects']:
  if cls in boost and e['op']=='damage':
   e['power']=round(e['power']*boost[cls],3);changed=True
  if cls=='druid' and e['op'] in ('heal','shield'):
   e['power']=round(e['power']*1.04,3);changed=True
  if cls=='bard' and e['op']=='team_attack':
   e['power']=round(e['power']*1.15,3);changed=True
  if cls in boost and e['op']=='passive_type':
   e['power']=round(e['power']*1.10,3);changed=True
  if cls in ('necromancer','summoner') and e['op']=='summon':
   ability['resource_costs']['mana']=4;ability['ap']=4
   ability['cooldown']+=1
 if changed:
  de.pop(ability['description'],None)
  ability['description']=ability['name']+' — '+'; '.join(describe(e) for e in ability['effects'])+'.'
  tr(ability['description'],de[ability['name']]+' — '+'; '.join(describe(e,True) for e in ability['effects'])+'.')
# Ensure all 350 unique ability IDs are distinct and never a covert reroll of names.
write('abilities',a)
# Fully declarative compatibility; a class restriction in species and these
# explicit rule weights must agree. Holy abilities are excluded for infernals,
# undead and dark elf traditions; nonholy shared recovery remains legal.
rules=[dict(target='class',when={'faction':[pid]},allow=sum(v,[]),weights={x:4 if x in v[0] else 1 for x in sum(v,[])}) for pid,v in M.items()]
holy=[x['id'] for x in a if any(e.get('type')=='holy' for e in x['effects']) or 'holy' in x['tags']]
unholy=[x['id'] for x in a if any(e.get('type')=='unholy' for e in x['effects'])]
rules.extend([dict(target='ability',when={'faction':['undead','infernals','dark_elves']},deny=holy),dict(target='ability',when={'faction':['celestials']},deny=unholy)])
# Conjuration templates only for appropriate magical schools, including
# specific boss phase actions. Other classes cannot use those templates.
summons_allowed={
 'skeletal_guard':['necromancer','death_knight'],'restless_spirit':['necromancer','summoner'],'imp':['warlock'],'shadow_familiar':['warlock','summoner'],
 'fire_elemental':['summoner','sorcerer'],'frost_elemental':['summoner','sorcerer'],'storm_elemental':['summoner','sorcerer','shaman'],
 'stone_elemental':['summoner','runemaster'],'wolf_companion':['ranger','druid'],'treant':['druid','summoner'],'light_wisp':['priest','paladin','summoner'],
 'ancestral_spirit':['shaman','summoner'],'arcane_construct':['mage','runemaster','summoner'],'faerie_ally':['summoner','druid'],'drake_whelp':['summoner','sorcerer'],'healing_totem':['shaman']}
for cls in C:
 permitted=[s for s,clslist in summons_allowed.items() if cls in clslist]
 denied=[s for s in summons_allowed if s not in permitted]
 if denied:rules.append(dict(target='summon',when={'class':[cls]},deny=denied))
for pids,denied in [(['undead','infernals'],['light_wisp']),(['celestials'],['imp','skeletal_guard','restless_spirit','shadow_familiar'])]:
 rules.append(dict(target='summon',when={'faction':pids},deny=denied))
 bad=[x['id'] for x in a if any(e.get('summon') in denied for e in x['effects'])]
 if bad:rules.append(dict(target='ability',when={'faction':pids},deny=bad))
write('compatibility',{'version':1,'rules':rules})
# Mixed people and class combinations provide teamwork without making a single
# monoculture mandatory; some effects reward conditions produced by partners.
patterns=[
('Iron and Light','Eisen und Licht',[['warrior','death_knight','runemaster'],['priest','paladin','druid']],[],0,[('defense',.035),('status_resistance',.025)]),
('Hunter and Shadow','Jäger und Schatten',[['ranger'],['assassin','rogue']],[],0,[('accuracy',.025),('crit',.025)]),
('Arcane Accord','Arkaner Bund',[['mage','spellblade'],['runemaster','sorcerer']],[],0,[('attack',.035),('status_accuracy',.025)]),
('Living Rhythm','Lebender Rhythmus',[['bard','shaman'],['monk','druid']],[],0,[('initiative',.035),('evasion',.02)]),
('Ember Covenant','Glutbund',[['warlock','sorcerer'],['summoner','necromancer']],[],0,[('attack',.025),('status_accuracy',.035)]),
('Spirit and Stone','Geist und Stein',[['shaman'],['warrior','runemaster']],[],0,[('defense',.04)]),
('Alchemical Precision','Alchemistische Präzision',[['alchemist'],['assassin','rogue','ranger']],[],0,[('accuracy',.035),('crit',.025)]),
('Storm and Tide','Sturm und Gezeiten',[['sorcerer','shaman'],['druid','priest']],[],0,[('status_accuracy',.03)]),
('Fellowship of Four','Bund der Vier',[],[],4,[('initiative',.03),('status_resistance',.025)]),
('United Eldervale','Vereintes Eldervale',[],[],5,[('attack',.025),('defense',.025)]),
('Dawn and Gloam','Dämmerung und Zwielicht',[],[['high_elves','celestials'],['dark_elves','infernals']],0,[('accuracy',.024),('evasion',.025)]),
('Root and Mountain','Wurzel und Berg',[],[['wood_elves','fae'],['dwarves','trolls']],0,[('defense',.035),('status_resistance',.02)]),
('River and Scale','Fluss und Schuppe',[],[['humans','lizardfolk'],['dragonkin','elementals']],0,[('initiative',.025),('resistance',.018)]),
('Craft and Memory','Handwerk und Erinnerung',[],[['constructs','goblins'],['undead','orcs']],0,[('attack',.025),('status_accuracy',.025)]),
]
sy=[]
for name,den,groups,fg,distinct,effs in patterns:
 desc=(f'{name}: '+', '.join(f'{stat} +{p:.1%}' for stat,p in effs));tr(name,den);tr(desc,den+': '+', '.join(f'{stat} +{p:.1%}' for stat,p in effs))
 sy.append(dict(id='ar_'+slug(name),name=name,description=desc,groups=groups,faction_groups=fg,distinct_classes=0,distinct_factions=distinct,faction_min=0,effects=[dict(type='stat',stat=k,power=v) for k,v in effs]))
for name,den,groups,sts,power in [
('Rime Break','Reifbruch',[['sorcerer','death_knight'],['warrior','spellblade']],['frozen','frostbite'],.10),
('Venom Echo','Giftecho',[['alchemist','assassin'],['ranger','rogue']],['poisoned'],.10),
('Unwoven Curse','Entwobener Fluch',[['necromancer','warlock'],['mage','spellblade']],['cursed','spell_vulnerability'],.10),
('Blazing Storm','Flammender Sturm',[['warlock','sorcerer'],['shaman','mage']],['burning','shocked'],.10),
('Rooted Reprise','Wurzelreprise',[['druid','shaman'],['ranger','monk']],['rooted','earthbind'],.10),
('Marked Finale','Markiertes Finale',[['ranger','bard'],['assassin','berserker']],['marked','exposed'],.10)]:
 desc=f'{name}: coordinated attacks against '+', '.join(SN[s] for s in sts)+f' gain {power:.0%} damage.';tr(name,den);tr(desc,f'{den}: koordinierte Angriffe gegen '+', '.join(SDE[s] for s in sts)+f' verursachen {power:.0%} mehr Schaden.')
 sy.append(dict(id='ar_'+slug(name),name=name,description=desc,groups=groups,faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,effects=[dict(type='damage_combo',power=power,statuses=sts,roles=groups,classes=groups[1])]))
write('synergies',sy)
# Class-specific dual-path trees + seven universal trees. Different branches
# grant a specific familiar/skill, resource capacity or contrasting utility.
# Class paths have choice-exclusive capstones, not just renamed attributes.
tree_rows=[]
resource_ids={x['id'] for x in load(OUT/'combat_resources.json')['definitions']}
def effect(stat,amount):
 return dict(stat=stat,label=stat.replace('_',' ').replace(':',': ').title(),mode='relative' if stat in ('hp','attack','defense','initiative') else 'fraction' if stat in ('healing_power','shield_power') else 'add',amount=amount)
def build_tree(id,name,den,classes,paths,stats,unlock=None,resource=None,groups=None):
 trd=td;trd[name]=den
 desc=f'{name}: train two contrasting disciplines with alternative mastery capstones.';trd[desc]=f'{den}: zwei verschiedene Disziplinen mit alternativen Spezialisierungen.'
 def node(key,label,ger,x,y,cap,lvl,rank,req,effs,cost=1,exclusive=None):
  idn=id+'_'+key;trd[label]=ger;description=f'{label}: '+', '.join(f'{e["label"]} +{e["amount"]}' for e in effs);trd[description]=ger+': '+', '.join(f'{e["label"]} +{e["amount"]}' for e in effs)
  return dict(id=idn,name=label,description=description,position={'x':x,'y':y},cap=cap,cost=cost,level=lvl,rank=rank,requires=[dict(id=id+'_'+k,ranks=v) for k,v in req],effects=effs,icon_prompt=f'{label}, centered gold-and-aether fantasy talent medallion representing '+', '.join(e['label'] for e in effs)+', charcoal background, no lettering',**({'exclusive_group':exclusive} if exclusive else {}))
 out=[node('foundation',name+' Foundation',den+'-Grundlagen',320,55,2,1,1,[],[effect(stats[0][0],stats[0][1]/2)])]
 for j,(path,pde) in enumerate(paths):
  k=str(j+1);x=[105,535][j]
  s=stats[1+j*3:4+j*3]
  out.append(node('path'+k,path,pde,x,200,3,8,1,[('foundation',1)],[effect(*s[0])]))
  out.append(node('refine'+k,path+' Refinement',pde+'-Vertiefung',x,365,2,18,2,[('path'+k,2)],[effect(*s[1])]))
  eff=[effect(*s[2])]
  if unlock and unlock[j]:eff.append(effect('unlock_ability:'+unlock[j],1))
  if resource and j==1:eff.append(effect('resource_max:'+resource,1))
  out.append(node('mastery'+k,path+' Mastery',pde+'-Meisterschaft',x,530,1,32,3,[('refine'+k,2)],eff,2,id+'_exclusive'))
 tree_rows.append(dict(id=id,name=name,description=desc,classes=classes,groups=groups or [],cap=12,nodes=out,icon_prompt=f'{name}, centered illuminated two-branch spellbook talent crest',background_prompt=f'{name}, dark arcane library illuminated branching runes, deep ink and teal, unobtrusive fantasy talent background'))
# Each role gets distinct structural benefits; rank-gated class capstones
# unlock actual class powers in battle (including summons) and resource max.
def pick_paths(cls):
 role=classmap[cls]['role'];res=classmap[cls]['resource'];primary=classmap[cls]['tags'][0]
 if role=='tank':return [('defense',.019),('defense',.025),('hp',.033),('opening_shield',.08),('attack',.026),('crit',.024),('damage_bonus:'+primary,.09)]
 if role=='healer':return [('hp',.018),('healing_power',.045),('status_resistance',.027),('round_heal',.035),('shield_power',.045),('initiative',.027),('healing_power',.08)]
 if role=='support':return [('initiative',.019),('team_attack',.017),('status_resistance',.028),('team_attack',.045),('status_accuracy',.028),('accuracy',.023),('shield_power',.075)]
 if role in ('controller','debuffer'):return [('accuracy',.013),('status_accuracy',.028),('initiative',.027),('status_accuracy',.06),('attack',.026),('crit',.024),('damage_bonus:'+primary,.09)]
 if role=='burst_damage':return [('attack',.019),('crit',.025),('crit_damage',.055),('damage_bonus:'+primary,.09),('initiative',.028),('evasion',.027),('attack',.075)]
 return [('attack',.019),('attack',.027),('accuracy',.025),('damage_bonus:'+primary,.09),('defense',.028),('hp',.026),('status_resistance',.07)]
for cls,c in zip(C,CL):
 name,de_name,*_=c
 p1,p1de,p2,p2de=c[8:12]
 # correct tuple indices: patha index 7, pathade 8, pathb9, pathbde10.
 p1,p1de,p2,p2de=c[7:11]
 ids=class_ability_ids[cls]
 summon=next((x['id'] for x in a if x.get('classes')==[cls] and any(e['op']=='summon' for e in x['effects'])),None)
 build_tree('ar_tree_'+cls,name+' Specialization',de_name+'-Spezialisierung',[cls],[(p1,p1de),(p2,p2de)],pick_paths(cls),[summon or ids[10],ids[11]],classmap[cls]['resource'])
for id,name,den,p1,p1d,p2,p2d,stats in [
('martial','Martial Combat','Kampfkunst','Vanguard','Vorhut','Precision','Präzision',[('attack',.017),('defense',.025),('hp',.025),('opening_shield',.06),('crit',.024),('accuracy',.024),('damage_bonus:physical',.08)]),
('arcane','Arcane Knowledge','Arkankunde','Aether Study','Ätherstudium','Counterspell Study','Gegenzauberstudium',[('accuracy',.012),('damage_bonus:arcane',.025),('crit_damage',.05),('damage_bonus:arcane',.08),('status_resistance',.024),('status_accuracy',.025),('damage_resistance:arcane',.08)]),
('elemental','Elemental Mastery','Elementarbeherrschung','Fire and Storm','Feuer und Sturm','Earth and Frost','Erde und Frost',[('status_accuracy',.012),('damage_bonus:fire',.025),('damage_bonus:lightning',.025),('damage_bonus:fire',.08),('damage_resistance:earth',.025),('damage_resistance:frost',.025),('damage_bonus:earth',.08)]),
('survival','Survival','Überleben','Enduring Traveler','Zäher Wanderer','Quick Escape','Schnelle Flucht',[('hp',.017),('hp',.028),('status_resistance',.024),('round_heal',.03),('evasion',.023),('initiative',.025),('status_resistance',.07)]),
('tactics','Battle Tactics','Kampftaktik','Coordinated Defense','Koordinierte Verteidigung','Swift Advance','Schneller Vormarsch',[('initiative',.016),('defense',.025),('opening_shield',.035),('team_attack',.035),('initiative',.025),('accuracy',.025),('team_attack',.035)]),
('craft','Crafting Mastery','Handwerksmeisterschaft','Temperate Metal','Gehärtetes Metall','Runic Finish','Runenveredelung',[('defense',.017),('defense',.025),('shield_power',.045),('opening_shield',.07),('damage_bonus:physical',.026),('damage_bonus:arcane',.026),('damage_resistance:arcane',.08)]),
('wards','Magical Defense','Magischer Schutz','Spell Ward','Zauberschutz','Inner Resolve','Innere Entschlossenheit',[('status_resistance',.012),('shield_power',.045),('damage_resistance:shadow',.025),('damage_resistance:unholy',.08),('status_resistance',.025),('damage_resistance:psychic',.025),('status_resistance',.065)]),
]:
 build_tree('ar_univ_'+id,name,den,[],[(p1,p1d),(p2,p2d)],stats)
write('talents',{'format':'graph','enabled':True,'points':load(AE/'talents.json')['points'],'trees':tree_rows})
for en,ger in {'People':'Volk','Peoples':'Völker','Damage':'Schaden','Tank':'Verteidiger','Healer':'Heilung','Control':'Kontrolle','Controller':'Kontrolle','Burst Damage':'Explosiver Schaden','Debuffer':'Schwächung','Support':'Unterstützung','Hybrid':'Hybrid','Summoner':'Beschwörer','adult humanoid':'erwachsene humanoide Gestalt','Strike':'Schlag','Stamina':'Ausdauer','Divine Power':'Göttliche Kraft','Rage':'Wut','Focus':'Fokus','Energy':'Energie','Mana':'Mana','Spirit':'Geisterkraft','Runic Power':'Runenkraft','Inspiration':'Inspiration','Ki':'Ki','Arcane Charges':'Arkane Ladungen','Arcane Power':'Arkane Kraft'}.items():tr(en,ger)
write('de.characters',de,MODULE/'locales');write('de.talents',td,MODULE/'locales')
# A second mirrored audit confirmed that concurrent companions were still
# disproportionately strong. Each owner may maintain one active companion,
# while a team of several summoners may maintain three. Offensive companion
# ratios are deliberately modest; support companions remain unchanged.
if (OUT/'summons.json').exists():
 summon_cfg=load(OUT/'summons.json')
 summon_cfg['max_per_owner']=1
 tuned_summons={
  'skeletal_guard':(.47,.48,.85),
  'restless_spirit':(.38,.51,.48),
  'fire_elemental':(.44,.55,.55),
  'frost_elemental':(.49,.45,.80),
  'storm_elemental':(.39,.50,.45),
  'stone_elemental':(.60,.42,1.0),
  'faerie_ally':(.34,.44,.45),
  'drake_whelp':(.51,.56,.72),
 }
 for t in summon_cfg['templates']:
  if t['id'] in tuned_summons:
   t['stats'].update(zip(('hp','attack','defense'),tuned_summons[t['id']]))
 write('summons',summon_cfg)
print(len(a),'abilities,',len(status),'statuses,',len(tree_rows),'trees,',len(sy),'synergies,',len(rules),'compatibility rules')
