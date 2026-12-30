"""Deterministic authoring of Arcane equipment and all four optional crafting catalogs."""
from pathlib import Path
import copy,json
ROOT=Path(__file__).resolve().parents[1]
MODULES=ROOT/'modules'
UD=MODULES/'underworld-dynasty/content'
AR=MODULES/'arcane-realms/content'
AR.mkdir(exist_ok=True,parents=True)
def load(root,n):return json.loads((root/(n+'.json')).read_text())
def dump(root,n,data):(root/(n+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

slots=['main_hand','off_hand','head','body_armor','arm_guards','gloves','leg_guards','footwear','cloak','ring_left','ring_right','amulet']
labels=dict(zip(slots,['Main Hand','Off Hand','Head','Body Armor','Arm Guards','Gloves','Leg Guards','Footwear','Cloak','Left Ring','Right Ring','Amulet']))
classes=['warrior','paladin','berserker','ranger','assassin','rogue','necromancer','warlock','mage','sorcerer','druid','shaman','priest','death_knight','bard','monk','runemaster','alchemist','summoner','spellblade']
martial=['warrior','paladin','berserker','ranger','assassin','rogue','death_knight','bard','monk','runemaster','spellblade','shaman']
casters=['necromancer','warlock','mage','sorcerer','druid','shaman','priest','runemaster','alchemist','summoner','spellblade','bard']
heavy=['warrior','paladin','death_knight','runemaster','berserker','spellblade']
dual=['assassin','rogue','ranger','berserker','spellblade','bard','monk']
hand=['main_hand','off_hand'];rings=['ring_left','ring_right']
categories={}
def cat(id_,name,anchors,description,**kwargs):
    if 'requirements' in kwargs: kwargs['requirements']={k:list(dict.fromkeys(v)) for k,v in kwargs['requirements'].items()}
    categories[id_]={'id':id_,'name':name,'description':description,'icon':'package','icon_prompt':f'Centered fantasy emblem for {name.lower()}, clear silhouette, antique silver and violet accent, neutral gray background','prompt':f'Full isolated high-fantasy {name.lower()}, ornate but readable material details, neutral gray backdrop, no extra objects','slots':anchors,**kwargs}
def one(id_,name,description,cl=martial):
    cat(id_,name,hand,description,requirements={'classes':cl},slot_requirements={'off_hand':{'classes':dual}})
def two(id_,name,description,cl=martial):
    cat(id_,name,['main_hand'],description,requirements={'classes':cl},occupies={'main_hand':['off_hand']},affix_scale=1.6)
one('sword','Sword','One-handed blades suitable for melee and hybrid fighters.')
two('greatsword','Greatsword','Two-handed fantasy blades for heavy and arcane melee.',heavy)
one('dagger','Dagger','Light short blades for agile or magical specialists.',dual+['warlock','necromancer','alchemist'])
one('axe','Axe','One-handed axes for rugged martial builds.')
two('greataxe','Greataxe','Large two-handed axes for heavy melee.',heavy)
one('mace','Mace','Single-handed blunt weapons for guardians or ritual warriors.',martial+['priest'])
two('warhammer','Warhammer','Two-handed hammers for heavy fighters and runemasters.',heavy)
two('spear','Spear','Long polearms for disciplined melee.',martial)
two('halberd','Halberd','Long two-handed fantasy polearms.',heavy+['ranger'])
two('bow','Bow','Flexible ranged armaments for ranged specialists.',['ranger','assassin','rogue','bard'])
two('crossbow','Crossbow','Fantasy ranged mechanical armament.',['ranger','rogue','alchemist','warrior'])
two('staff','Mage Staff','Two-handed arcane and natural foci.',casters)
cat('wand','Wand',hand,'Single-handed arcane implement.',requirements={'classes':casters},slot_requirements={'off_hand':{'classes':['mage','sorcerer','spellblade','warlock']}})
cat('focus','Arcane Focus',['off_hand'],'A compact floating focus or crystal for casters.',requirements={'classes':casters})
cat('fist','Fighting Gloves',hand,'Padded or enchanted martial hand protection.',requirements={'classes':['monk','berserker','warrior','rogue']})
cat('shield','Shield',['off_hand'],'Physical or runic defensive shields.',requirements={'classes':heavy+['shaman','priest','warrior','ranger']})
cat('light_armor','Light Armor',['body_armor'],'Leather and woven defensive armor.')
cat('medium_armor','Medium Armor',['body_armor'],'Layered mail, leather and scale-inspired fantasy protection.',requirements={'classes':martial+['druid','shaman','alchemist']})
cat('heavy_armor','Heavy Armor',['body_armor'],'Plate and reinforced scale armor.',requirements={'classes':heavy})
cat('robe','Robe',['body_armor'],'Woven robes with arcane or nature-themed fabric.',requirements={'classes':casters+['monk']})
cat('helmet','Helmet',['head'],'Armored head protection.')
cat('hood','Hood',['head'],'Fabric and leather hoods.')
cat('arm_guards','Bracers',['arm_guards'],'Protective arm bracers.')
cat('gloves','Gloves',['gloves'],'Protective or ritual gloves.')
cat('leg_guards','Leg Guards',['leg_guards'],'Armored and woven leg protection.')
cat('boots','Boots',['footwear'],'Boots and sturdy fantasy footwear.')
cat('cloak','Cloak',['cloak'],'Cloth, fur and embroidered travel cloaks.')
cat('ring','Ring',rings,'Rings with inset gemstones or carved sigils.')
cat('amulet','Amulet',['amulet'],'Pendant jewelry and talismans.')
cat('totem','Totem',['off_hand','amulet'],'Nature-inspired ritual tokens, idols and amulets.',requirements={'classes':['druid','shaman','priest','runemaster','summoner','bard']})
cat('grimoire','Grimoire',['off_hand'],'Arcane tomes and ancient spellbooks.',requirements={'classes':casters})
cat('relic','Relic',['off_hand','amulet'],'Ancient magical or devotional relics.',requirements={'classes':casters+['paladin','death_knight','warrior']})
bases={k:[] for k in slots}
def base(slot,id_,name,c,visual,**kwargs):
    bases[slot].append({'id':id_,'name':name,'category':c,'visual':visual,**kwargs})
main=[
('steel_sword','Steel Sword','sword','polished steel blade with a bronze woodland-patterned hilt'),
('moon_sword','Moon Sword','sword','slender silver-toned blade and violet gem hilt'),
('iron_greatsword','Iron Greatsword','greatsword','broad fantasy iron blade with black leather and bronze details'),
('runed_greatsword','Runed Greatsword','greatsword','wide glowing engraved steel blade with restrained blue runes'),
('shadow_dagger','Shadow Dagger','dagger','compact dark-bladed dagger with amethyst pommel'),
('leaf_dagger','Leaf Dagger','dagger','slender leaf-shaped blade and emerald detail'),
('iron_axe','Iron Axe','axe','single compact forged axe with wooden grip'),
('silver_axe','Silver Axe','axe','etched silver-toned axe head and leather grip'),
('double_axe','Double Axe','greataxe','broad symmetrical fantasy axe and bronze ornament'),
('war_mace','War Mace','mace','compact round-headed fantasy mace with gilt trim'),
('stone_hammer','Stone Hammer','warhammer','large stylized stone and iron hammer with blue engravings'),
('guard_spear','Guard Spear','spear','fantasy polearm with silver leaf-shaped tip'),
('thorn_halberd','Thorn Halberd','halberd','elongated ornate fantasy halberd with green gemstone'),
('woodland_bow','Woodland Bow','bow','carved wooden curved fantasy bow with leaf decorations'),
('moon_bow','Moon Bow','bow','slender silver-inlaid fantasy wooden bow'),
('oak_crossbow','Oak Crossbow','crossbow','single decorative fictional medieval-inspired crossbow object'),
('crystal_staff','Crystal Staff','staff','long wooden staff crowned with a blue crystalline cluster'),
('root_staff','Root Staff','staff','carved root-like staff with natural green gemstone'),
('silver_wand','Silver Wand','wand','short polished silver wand with crystal point'),
('ember_wand','Ember Wand','wand','dark lacquer wand with warm orange gemstone'),
('rune_fist','Rune Fist','fist','single fantasy handguard with subtle engraved markings'),
]
for row in main:base('main_hand',*row)
off=[
('steel_sword','Steel Sword','sword','single polished fantasy sword with bronze hilt'),
('shadow_dagger','Shadow Dagger','dagger','compact dark-bladed dagger with amethyst pommel'),
('leaf_dagger','Leaf Dagger','dagger','slender leaf-inspired short blade'),
('iron_axe','Iron Axe','axe','compact single decorated fantasy axe'),
('war_mace','War Mace','mace','single round-head fantasy mace with dark grip'),
('silver_wand','Silver Wand','wand','compact fantasy wand with pale gemstone'),
('rune_fist','Rune Fist','fist','single leather and silver handguard'),
('wood_shield','Wood Shield','shield','round oak fantasy shield with bronze rim'),
('rune_shield','Rune Shield','shield','ornate steel shield with subdued pale runes'),
('crystal_focus','Crystal Focus','focus','compact floating violet crystal in ornate frame'),
('amber_focus','Amber Focus','focus','amber crystal framed in bronze'),
('wild_totem','Wild Totem','totem','carved wooden animal-inspired ritual token'),
('arcane_grimoire','Arcane Grimoire','grimoire','closed blue leather fantasy tome with silver sigil'),
('ancient_relic','Ancient Relic','relic','compact ornate jade-and-bronze magical relic'),
]
for row in off:base('off_hand',*row)
for slot,c,rows in [
 ('head','helmet',[('steel_helm','Steel Helm','polished fantasy steel helmet'),('rune_helm','Rune Helm','engraved iron helmet with subdued crystal crest'),('dragon_helm','Dragon Helm','fantasy horn-shaped helmet with narrow gold trim')]),
 ('head','hood',[('shadow_hood','Shadow Hood','folded dark violet fabric hood'),('silk_hood','Silk Hood','folded ivory embroidered hood'),('forest_hood','Forest Hood','green leather and linen hood with leaf embroidery')]),
 ('body_armor','light_armor',[('leather_jerkin','Leather Jerkin','stitched dark fantasy leather torso jerkin'),('silk_vest','Silk Vest','woven emerald textile vest with bronze details')]),
 ('body_armor','medium_armor',[('chain_tunic','Chain Tunic','decorative fantasy chain-reinforced tunic'),('scale_jerkin','Scale Jerkin','fantasy scale-inlaid leather torso garment')]),
 ('body_armor','heavy_armor',[('plate_cuirass','Plate Cuirass','complete fantasy steel cuirass with ornate edging'),('mithril_cuirass','Mithril Cuirass','silver-blue plate cuirass with ornate trim')]),
 ('body_armor','robe',[('arcane_robe','Arcane Robe','folded violet robe with pale embroidered runes'),('grove_robe','Grove Robe','green nature-inspired folded robe'),('ember_robe','Ember Robe','dark orange embroidered robe')]),
 ('arm_guards','arm_guards',[('bronze_bracer','Bronze Bracer','single etched bronze forearm guard'),('rune_bracer','Rune Bracer','ornate silver-blue bracer'),('leather_bracer','Leather Bracer','stitched leather fantasy bracer')]),
 ('gloves','gloves',[('leather_gloves','Leather Gloves','pair of fitted leather fantasy gloves'),('woven_gloves','Woven Gloves','pair of ornate woven gloves'),('scale_gloves','Scale Gloves','pair of scaled fantasy gloves')]),
 ('leg_guards','leg_guards',[('iron_greaves','Iron Greaves','pair of engraved fantasy greaves'),('silk_leggings','Silk Leggings','folded woven fantasy protective leggings'),('mithril_greaves','Mithril Greaves','pair of silver-toned armored greaves')]),
 ('footwear','boots',[('travel_boots','Travel Boots','pair of sturdy dark brown leather fantasy boots'),('rune_boots','Rune Boots','pair of ornate fantasy boots with delicate engravings'),('forest_boots','Forest Boots','pair of green and brown fantasy boots')]),
 ('cloak','cloak',[('wayfarer_cloak','Wayfarer Cloak','folded slate blue travel cloak'),('shadow_cloak','Shadow Cloak','folded dark violet cloak with silver edging'),('woodland_cloak','Woodland Cloak','folded green leaf-embroidered cloak'),('star_cloak','Star Cloak','folded deep-blue cloak with gold star-shaped embroidery')]),
 ('ring_left','ring',[('silver_ring','Silver Ring','engraved silver gemstone ring'),('ruby_ring','Ruby Ring','small gold ring with red gemstone'),('moonstone_ring','Moonstone Ring','silver ring with luminous pale stone')]),
 ('ring_right','ring',[('silver_ring','Silver Ring','engraved silver gemstone ring'),('emerald_ring','Emerald Ring','gold ring with emerald gemstone'),('obsidian_ring','Obsidian Ring','dark polished gemstone ring')]),
 ('amulet','amulet',[('laurel_pendant','Laurel Pendant','ornate fantasy silver pendant'),('moon_talisman','Moon Talisman','silver crescent pendant with moonstone'),('sun_medallion','Sun Medallion','gold medallion and subtle sun emblem')]),
 ('amulet','totem',[('grove_totem','Grove Totem','small carved green wooden ritual charm')]),
 ('amulet','relic',[('crystal_relic','Crystal Relic','ornate crystal devotional pendant')])
]:
    for id_,n,v in rows:base(slot,id_,n,c,v)
# Static catalog entries deliberately remain stack items; crafted/dropped gear is unique.
fixed=[]
for slot,rows in bases.items():
    for i,x in enumerate(rows):
        if slot=='off_hand' and x['id'] in {b['id'] for b in bases['main_hand']}:continue
        if slot=='ring_right' and x['id']=='silver_ring':continue
        rank=1+(i%3)
        if slot in hand:b={'attack':1+rank,'accuracy':.006*rank}
        elif slot in ('head','body_armor','arm_guards','leg_guards'):b={'defense':1+rank,'hp':5+rank*3}
        else:b={'initiative':1,'crit':.004*rank}
        fixed.append({'id':'catalog_'+slot+'_'+x['id'],'name':x['name'],'slot':slot,'category':x['category'],'bonuses':b,'cost':5+rank*5,'rank':rank})
dump(AR,'equipment',fixed)

g=load(UD,'gear_rules')
g.update(slots=slots,slot_labels=labels,slot_metadata={k:{'type':'hand' if k in hand else 'ring' if k in rings else k,'optional':True} for k in slots},
         categories=categories,bases=bases,slot_requirements={},slot_exclusions={})
g['prefix']=['Weathered','Forged','Runed','Exalted','Mythwoven','Eternal']
g['bounds']={'hp':[7,12],'attack':[.8,1.8],'defense':[1,2.1],'initiative':[.8,1.4],'accuracy':[.003,.006],'evasion':[.003,.005],'crit':[.003,.006],'status_accuracy':[.004,.008],'status_resistance':[.004,.008],'resistance':[.003,.006]}
g['stat_caps']={'hp':80,'attack':10,'defense':13,'initiative':8,'accuracy':.024,'evasion':.02,'crit':.025,'status_accuracy':.03,'status_resistance':.03,'resistance':.02}
armor=[['hp','defense'],['hp','defense','evasion','status_resistance','resistance']]
hands=[['attack','initiative','status_accuracy'],['attack','hp','initiative','accuracy','status_accuracy','crit']]
utility=[['accuracy','crit','evasion','initiative'],['crit','accuracy','initiative','status_resistance','evasion','status_accuracy','hp']]
g['affixes']={slot:hands if slot in hand else armor if slot in ('head','body_armor','arm_guards','leg_guards') else utility for slot in slots}
for id_,d in categories.items():
    if id_ in ('shield','light_armor','medium_armor','heavy_armor','helmet','arm_guards','leg_guards'):d['affixes']=armor
    if id_ in ('staff','wand','focus','robe','grimoire','totem','relic'):d['affixes']=[['status_accuracy','hp','initiative'],['status_accuracy','hp','initiative','accuracy','status_resistance','attack']]
g['enemy_equipment']={'min_rank':3,'min_level':24,'base_items':1,'max_items':4,'levels_per_item':35}
g['sets']={}
profiles=[
 ({'attack':2},{'crit':.012,'attack':2},{'accuracy':.018,'initiative':2}),
 ({'defense':3},{'hp':22,'resistance':.008},{'defense':3,'status_resistance':.018}),
 ({'initiative':2},{'evasion':.013,'accuracy':.010},{'crit':.013,'initiative':2}),
 ({'status_accuracy':.012},{'status_resistance':.015,'hp':16},{'hp':16,'status_accuracy':.012}),
 ({'hp':18},{'attack':2,'defense':2},{'hp':22,'resistance':.010}),
 ({'accuracy':.011},{'crit':.015,'initiative':1},{'attack':2,'accuracy':.017})
]
def add(id_,n,theme,i,**flags):
    b2,b4,b6=profiles[i%len(profiles)]
    g['sets'][id_]={'name':n,'theme':theme,'bonuses':{'2':b2,'4':b4,'6':b6},**flags}
regular=[
('ashen_knight','Ashen Knight','blackened silver and ember motifs'),('frostweaver','Frostweaver','pale blue crystal and white embroidery'),
('emerald_sentinel','Emerald Sentinel','green enamel and engraved woodland motifs'),('shadow_covenant','Shadow Covenant','dark violet and obsidian sigils'),
('celestial_guardian','Celestial Guardian','golden halos and ivory enamel'),('infernal_dominion','Infernal Dominion','dark copper and restrained ember-red crystal'),
('dragonforged','Dragonforged','fantasy scale motifs and bronze trim'),('eternal_grave','Eternal Grave','ashen ceramic and tarnished silver'),
('runebound_protector','Runebound Protector','glowing blue runes and steel trim'),('arcane_scholar','Arcane Scholar','violet enamel and engraved tome motifs'),
('wildheart','Wildheart','carved wood and leaf patterns'),('stormcaller','Stormcaller','blue and silver lightning-inspired engraving'),
('soulbinder','Soulbinder','deep indigo glass and pale luminous linework'),('crimson_blade','Crimson Blade','garnet gems and dark leather'),
('moonlit_assassin','Moonlit Assassin','dark silver crescent motifs and navy textile'),('iron_mountain','Iron Mountain','brushed steel and granite-like decorative elements'),
('spiritwalker','Spiritwalker','translucent pale blue glass and white motifs'),('elemental_convergence','Elemental Convergence','four colored crystal accents and silver trim'),
('alchemist_legacy',"Alchemist's Legacy",'antique bronze, emerald glass and botanical symbols'),('crown_eternity','Crown of Eternity','antique gold, amethyst and celestial motifs')]
for i,(id_,n,t) in enumerate(regular):add(id_,n,t,i)
f=load(AR,'factions')
for i,(id_,row) in enumerate(f['factions'].items()):
    add(row['set_id'],row['set_name'],row['theme'],i+2,boss_only=True,faction_only=True,faction_id=id_)
dungeons=[
('dungeon_vanguard_oath','vanguard_ward','Vanguard Ward'),('dungeon_elderwood_heart','elderwood_oath','Elderwood Oath'),('dungeon_ironheart_seal','ironheart_forge','Ironheart Forge'),('dungeon_dusk_covenant','dusk_covenant','Dusk Covenant'),('dungeon_ember_wanderer','ember_wanderer','Ember Wanderer'),('dungeon_gravebound_veil','gravebound_veil','Gravebound Veil'),('dungeon_fae_mirror','fae_mirror','Fae Mirror'),('dungeon_primal_crown','primal_crown','Primal Crown'),('dungeon_infernal_accord','infernal_accord','Infernal Accord'),('dungeon_celestial_resolve','celestial_resolve','Celestial Resolve'),('dungeon_crystal_architect','crystal_architect','Crystal Architect'),('dungeon_accord_rewritten','shattered_eternity','Shattered Eternity')]
raids=[('dragonfall','dragonfall_reliquary','Dragonfall Reliquary'),('lichs_testament','lichs_testament',"Lich's Testament"),('tempest_sovereign','tempest_sovereign','Tempest Sovereign'),('obsidian_constellation','obsidian_constellation','Obsidian Constellation'),('silver_eclipse','silver_eclipse','Silver Eclipse'),('titans_legacy','titans_legacy',"Titan's Legacy"),('veil_rewritten','veil_rewritten','Veil Rewritten')]
for i,(_,id_,name) in enumerate(dungeons):add(id_,name,f'antique silver, violet and green relief motifs inspired by {name.lower()}',i,boss_only=True)
for i,(_,id_,name) in enumerate(raids):add(id_,name,f'ornate fantasy relic details of {name.lower()}, antique gold and dark crystal',i+2,boss_only=True,raid_only=True)
add('eternity_spire','Eternity Spire','silver-gold spire relief and violet crystalline light',1,boss_only=True,tower_only=True)
add('wayfarer_mark','Wayfarer Mark','bronze medallion relief and green enamel',2,boss_only=True,bounty_only=True)
g.update(boss_sets={id_:sid for id_,sid,_ in dungeons},raid_sets={id_:sid for id_,sid,_ in raids},tower_set='eternity_spire',bounty_set='wayfarer_mark')
f['sets']={k:v for k,v in g['sets'].items() if v.get('faction_only')}
f['shop_supplies']={'id':'supplies','name':'Guild Supply Chest','tier':1,'cost':4,'kind':'materials','materials':{'components':6,'alloy':1,'cores':1,'rare_herbs':2}}
f['gear_tiers']=[[1,7,1,5],[2,16,2,20],[3,28,3,40],[4,45,4,70],[5,65,5,100]]
dump(AR,'factions',f)
# Core legacy IDs are maintained, extras use their own stable resource keys.
arcane_mats=[
('components','Iron Ore','rough iron ore fragments'),('silver_ore','Silver Ore','pale silver ore pieces'),('alloy','Mithril','silvery blue fantasy metal ingot'),
('obsidian','Obsidian','glossy black obsidian shard'),('leather','Leather','rolled stitched leather bundle'),
('enchanted_cloth','Enchanted Cloth','folded violet woven cloth'),('ancient_timber','Ancient Timber','short carved fantasy wood block'),
('cores','Arcane Dust','small vial of violet shimmering dust'),('elemental_essence','Elemental Essence','small sealed vial of multicolored luminous essence'),
('soul_fragments','Soul Fragments','pale spectral crystal shards'),('dragon_scales','Dragon Scales','a handful of red fantasy scales'),
('mana_crystals','Mana Crystals','blue magical crystal cluster'),('rare_herbs','Rare Herbs','small bundle of colorful fantasy herbs'),('precious_gems','Precious Gems','small cluster of polished gemstones')]
def mat(id_,n,visual):
    return {'id':id_,'name':n,'description':f'{n} is a modular crafting resource earned through play.','icon_prompt':f'One centered {visual}, isolated neutral gray background, clear silhouette'}
g['material_definitions']=[mat(*x) for x in arcane_mats]

def station(id_,n,d):
    return {'id':id_,'name':n,'description':d,'icon_prompt':f'Centered fantasy emblem of {n.lower()} station, readable silhouette',
            'background_prompt':f'Atmospheric fantasy guild {n.lower()} workshop, warm lantern lighting, no characters'}
def category(id_,n,d):return {'id':id_,'name':n,'description':d,'icon_prompt':f'Centered icon for {n.lower()}, fantasy material emblem'}
def recipe(id_,n,station_,category_,cost,result,duration=0,unlocks=None,requirements=None):
    out={'id':id_,'name':n,'description':f'{n}: a controlled recipe with stable material requirements and server-authoritative results.',
         'station':station_,'category':category_,'cost':cost,'result':result,'duration':duration,
         'icon_prompt':f'Centered fantasy crafting emblem showing {n.lower()}, neutral gray background'}
    if unlocks:out['unlocks']=unlocks
    if requirements:out['requirements']=requirements
    return out
def cost(training=0,promotion=0,**mats):return {'training':training,'promotion':promotion,'materials':mats}
def gear_result(base_ids,rarities,level,amount=1,set_id=None):
    r={'kind':'gear','base_ids':base_ids,'rarity_weights':{str(k):v for k,v in rarities.items()},'level':level,'amount':amount}
    if set_id:r['set_id']=set_id
    return r
def material_result(id_,amount=1):return {'kind':'material','material_id':id_,'amount':amount}
def ids_for(g,cats):return [f'{slot}:{b["id"]}' for slot,items in g['bases'].items() for b in items if b.get('category',slot) in cats]
def comp(id_,n,type_,rarity,bonuses=None,**extra):
    return {'id':id_,'name':n,'description':f'{n} grants a bounded item bonus while installed in a compatible socket.','type':type_,'material_id':id_,'rarity':rarity,
            'bonuses':bonuses or {},'icon_prompt':f'Centered individual {n.lower()} fantasy gem, rune or component, neutral gray background',**extra}
def socktype(id_,n,return_=True,**extra):
    return {'id':id_,'name':n,'description':f'A modular slot for compatible {n.lower()} components.','icon_prompt':f'Centered emblem representing {n.lower()}',
            'removable':True,'return_component':return_,'install_cost':cost(1),'remove_cost':cost(2),**extra}
def enchant(id_,n,rarity,bonuses=None,**extra):
    return {'id':id_,'name':n,'description':f'{n} enhances compatible equipment with a bounded additional effect.','rarity':rarity,
            'bonuses':bonuses or {},'max_level':2,'removable':True,'remove_cost':cost(2),'icon_prompt':f'Centered individual emblem for {n.lower()}, neutral gray backdrop',**extra}
arc={
 'enabled':True,'max_queue':8,'stations':{},'categories':{},'recipes':{},'socket_types':{},'components':{},'enchantments':{},
 'socket_rules':[{'min_rarity':2,'types':['gem']},{'min_rarity':4,'types':['gem','rune']},{'min_rarity':6,'types':['gem','rune','essence']},{'min_rarity':3,'categories':['ring','amulet'],'types':['gem']},{'min_rarity':5,'categories':['ring','amulet'],'types':['gem','gem']}],
 'enchant_limit':1,'bonus_caps':{'hp':50,'attack':6,'defense':7,'initiative':4,'crit':.04,'accuracy':.04,'status_accuracy':.04,'status_resistance':.04,'resource_max:mana':2},
 'salvage':{'sockets':'return','enchantments':'destroy','training_multiplier':1,'material_multiplier':1,'upgrade_bonus':.025,
            'category_materials':{'robe':{'enchanted_cloth':1},'light_armor':{'leather':1},'staff':{'ancient_timber':1},'ring':{'precious_gems':1},'focus':{'mana_crystals':1},'heavy_armor':{'silver_ore':1}}},
 'combat_materials':[
 {'min_rank':1,'rolls':2,'chance':.92,'amount':[1,2],'weights':{'components':5,'leather':4,'rare_herbs':4,'ancient_timber':3,'silver_ore':2,'enchanted_cloth':2,'precious_gems':1}},
 {'min_rank':3,'rolls':3,'chance':.94,'amount':[1,3],'weights':{'components':3,'silver_ore':4,'alloy':1,'obsidian':2,'leather':2,'enchanted_cloth':3,'ancient_timber':2,'cores':2,'elemental_essence':2,'mana_crystals':2,'rare_herbs':3,'precious_gems':2}},
 {'min_rank':5,'rolls':4,'chance':1,'amount':[1,4],'weights':{'alloy':4,'cores':4,'obsidian':3,'elemental_essence':4,'soul_fragments':3,'dragon_scales':2,'mana_crystals':4,'precious_gems':3,'enchanted_cloth':2,'silver_ore':2,'rare_herbs':2}}]
}
for id_,n,d in [('blacksmith','Blacksmith','A glowing forge and classical anvil for blades and plate.'),('weaver','Weaver','A loom and leatherwork table in a guild workshop.'),('woodshop','Woodworker','Carved timber, bow forms and staff-making workspace.'),('alchemist','Alchemist','Colorful vials and herb bundles in a quiet workshop.'),('enchanter','Enchanter','Crystal-inlaid slate and rune-engraving workstation.'),('jeweler','Jeweler','A fine artisan desk with gems and ornate jewelry.')]:arc['stations'][id_]=station(id_,n,d)
for id_,n,d in [('blacksmithing','Blacksmithing','Forging fantasy metal arms and armor.'),('tailoring','Tailoring','Woven robes and reinforced textile armor.'),('leatherworking','Leatherworking','Protective leather and travel equipment.'),('woodworking','Woodworking','Crafting bows, staffs and natural foci.'),('alchemy','Alchemy','Herbal and elemental crafting components.'),('jewelcrafting','Jewelcrafting','Gemstone jewelry and socket gems.'),('enchanting','Enchanting','Arcane inscription catalysts and crafted enhancements.'),('runecrafting','Runecrafting','Engraved runes and magical ward components.')]:arc['categories'][id_]=category(id_,n,d)
for id_,n in [('gem','Gem Socket'),('rune','Rune Socket'),('essence','Essence Socket')]:arc['socket_types'][id_]=socktype(id_,n)
comps=[
comp('ruby_shard','Ruby Shard','gem',2,{'attack':1.5}),
comp('sapphire_shard','Sapphire Shard','gem',2,{'accuracy':.008}),
comp('emerald_shard','Emerald Shard','gem',2,{'hp':10}),
comp('garnet_shard','Garnet Shard','gem',3,{'crit':.009}),
comp('moonstone_gem','Moonstone Gem','gem',3,{'evasion':.009}),
comp('ward_rune','Ward Rune','rune',3,{'defense':1.5}),
comp('focus_rune','Focus Rune','rune',3,{'status_accuracy':.010}),
comp('swift_rune','Swift Rune','rune',4,{'initiative':1.5}),
comp('resolute_rune','Resolute Rune','rune',4,{'status_resistance':.012}),
comp('mana_rune','Mana Rune','rune',4,{'resource_max:mana':1},requirements={'classes':['necromancer','warlock','mage','sorcerer','druid','priest','summoner']}),
comp('vital_essence','Vital Essence','essence',5,{'hp':14},passive_effects=[{'op':'round_heal','power':.004}]),
comp('ember_essence','Ember Essence','essence',5,{},resistances={'fire':.03}),
comp('frost_essence','Frost Essence','essence',5,{},resistances={'frost':.03}),
comp('arcane_essence','Arcane Essence','essence',6,{},resistances={'arcane':.025},passive_effects=[{'op':'passive_type','type':'arcane','power':.012}])]
for d in comps:
    arc['components'][d['id']]=d;g['material_definitions'].append(mat(d['id'],d['name'],d['name'].lower()))
catalysts=[
('flame_inscription','Flame Inscription'),('frost_inscription','Frost Inscription'),('precision_inscription','Precision Inscription'),('blood_inscription','Blood Inscription'),
('divine_inscription','Divine Inscription'),('ward_inscription','Ward Inscription'),('shadow_inscription','Shadow Inscription'),('elemental_inscription','Elemental Inscription'),
('mana_inscription','Mana Inscription'),('vital_inscription','Vital Inscription')]
for id_,name in catalysts:g['material_definitions'].append(mat(id_,name,'a small engraved rune plaque'))
enchants=[
enchant('flaming_weapon','Flaming Weapon',3,{'attack':1},categories=['sword','greatsword','axe','greataxe','staff','wand'],cost=cost(8,flame_inscription=1,cores=1),passive_effects=[{'op':'passive_type','type':'fire','power':.015}]),
enchant('frostbound','Frostbound',3,{},cost=cost(8,frost_inscription=1,cores=1),resistances={'frost':.025}),
enchant('arcane_precision','Arcane Precision',2,{'accuracy':.006},cost=cost(6,precision_inscription=1,silver_ore=1)),
enchant('vampiric_edge','Vampiric Edge',4,{},categories=['sword','greatsword','dagger','axe','greataxe'],cost=cost(12,blood_inscription=1,soul_fragments=1),passive_effects=[{'op':'round_heal','power':.004}]),
enchant('divine_protection','Divine Protection',4,{'defense':1},cost=cost(10,divine_inscription=1,elemental_essence=1),passive_effects=[{'op':'opening_shield','power':.015}]),
enchant('runic_fortification','Runic Fortification',3,{'hp':8,'defense':1},cost=cost(8,ward_inscription=1,alloy=1)),
enchant('shadow_infusion','Shadow Infusion',3,{'evasion':.006},cost=cost(8,shadow_inscription=1,obsidian=1),passive_effects=[{'op':'passive_type','type':'shadow','power':.012}]),
enchant('elemental_resistance','Elemental Resistance',4,{},cost=cost(12,elemental_inscription=1,elemental_essence=1),resistances={'fire':.015,'frost':.015,'lightning':.015}),
enchant('mana_conduit','Mana Conduit',5,{'resource_max:mana':1},categories=['staff','wand','focus','grimoire','robe'],cost=cost(15,mana_inscription=1,mana_crystals=1),requirements={'classes':['mage','sorcerer','warlock','necromancer','druid','priest','summoner']}),
enchant('blessing_vitality','Blessing of Vitality',2,{'hp':10},cost=cost(6,vital_inscription=1,rare_herbs=1)),
]
for d in enchants:arc['enchantments'][d['id']]=d
def addrecipe(r):arc['recipes'][r['id']]=r
# Eight thematic specialties, controlled rarity bands and material variety.
groups=[
('blacksmith','blacksmithing',['sword','greatsword','axe','greataxe','mace','warhammer'],['components','silver_ore','alloy','obsidian']),
('blacksmith','blacksmithing',['helmet','heavy_armor','medium_armor','shield','arm_guards','leg_guards'],['components','leather','alloy','dragon_scales']),
('weaver','tailoring',['robe','cloak','hood','gloves'],['enchanted_cloth','rare_herbs','cores','mana_crystals']),
('weaver','leatherworking',['light_armor','boots','arm_guards','gloves'],['leather','components','silver_ore','dragon_scales']),
('woodshop','woodworking',['bow','crossbow','staff','wand','spear','halberd'],['ancient_timber','leather','silver_ore','alloy']),
('jeweler','jewelcrafting',['ring','amulet','focus','relic'],['precious_gems','silver_ore','cores','mana_crystals']),
('enchanter','runecrafting',['grimoire','totem','focus','relic'],['ancient_timber','cores','mana_crystals','elemental_essence']),
]
for gi,(station_,cat_,cs,mats) in enumerate(groups):
    options=ids_for(g,set(cs))
    for tier,(name,rarities,level) in enumerate([('Apprentice',{1:8,2:2},4),('Journeyman',{2:5,3:5},16),('Adept',{3:4,4:5,5:1},35),('Master',{4:4,5:5,6:1},65)]):
        ingredients={mats[0]:4+tier*2,mats[min(tier,3)]:2+tier}
        ingredients[mats[0]]=max(ingredients[mats[0]],4+tier*2)
        addrecipe(recipe(f'craft_{gi}_{tier}',f'{name} {cat_.title()} – {cs[0].replace("_"," ").title()}',station_,cat_,cost(8+tier*5,**ingredients),
                         gear_result(options,rarities,level),duration=tier*12,unlocks={'min_level':1 if tier==0 else [1,8,18,35][tier]}))
# Explicit fixed-base gear recipe and fixed catalog stack output.
addrecipe(recipe('forge_steel_sword','Forge Steel Sword','blacksmith','blacksmithing',cost(10,components=7,leather=2),gear_result(['main_hand:steel_sword'],{1:1},5)))
addrecipe(recipe('weave_apprentice_cloak','Weave Apprentice Cloak','weaver','tailoring',cost(6,enchanted_cloth=5),{'kind':'catalog','item_id':'catalog_cloak_wayfarer_cloak','amount':1}))
for i,d in enumerate(comps):
    st='jeweler' if d['type']=='gem' else 'enchanter' if d['type']=='rune' else 'alchemist'
    cat_='jewelcrafting' if d['type']=='gem' else 'runecrafting' if d['type']=='rune' else 'alchemy'
    mats={'precious_gems':2,'silver_ore':1} if d['type']=='gem' else {'cores':2,'alloy':1} if d['type']=='rune' else {'elemental_essence':2,'rare_herbs':2}
    addrecipe(recipe('craft_'+d['id'],'Craft '+d['name'],st,cat_,cost(6+i//4*3,**mats),material_result(d['id']),duration=i//5*8))
for i,(id_,name) in enumerate(catalysts):
    mats={'cores':2,'mana_crystals':1}
    if i%2:mats['elemental_essence']=1
    addrecipe(recipe('inscribe_'+id_,name,'enchanter','enchanting',cost(6,**mats),material_result(id_),duration=4+i))
dump(AR,'gear_rules',g);dump(AR,'crafting',arc)
market=load(UD,'market');market['supplies'].update(name='Guild Materials Chest',description='Iron ore, mithril, arcane dust and expedition materials.',materials={'components':8,'alloy':2,'cores':2,'rare_herbs':3,'silver_ore':2,'ancient_timber':2})
market['stock']['supplies']=3
dump(AR,'market',market)

# Legacy worlds keep all old equipment, currency IDs, names and rarity curves.
legacy_specs={
 'underworld-dynasty':{
  'stations':[('workbench','Workshop'),('armory','Armory'),('bench','Equipment Bench')],
  'categories':[('assembly','Assembly'),('reinforcement','Reinforcement'),('calibration','Calibration')],
  'types':[('mount','Technical Mount'),('inlay','Reinforcement Slot')],
  'components':[('calibration_chip','Calibration Chip','mount',{'accuracy':.006}),('focus_module','Focus Module','mount',{'initiative':1}),('lining_patch','Lining Patch','inlay',{'hp':7}),('grip_insert','Grip Insert','inlay',{'defense':1})],
  'enchants':[('precision_tuning','Precision Tuning',{'accuracy':.005}),('reinforced_lining','Reinforced Lining',{'hp':7}),('field_calibration','Field Calibration',{'initiative':1}),('durable_finish','Durable Finish',{'defense':1})]
 },
 'modern-horror':{
  'stations':[('occult_workshop','Occult Workshop'),('relic_workshop','Relic Workshop'),('alchemy_lab','Alchemy Lab')],
  'categories':[('reliccraft','Relic Craft'),('warding','Warding'),('elixirs','Occult Alchemy')],
  'types':[('ward','Ward Socket'),('relic','Relic Socket')],
  'components':[('ward_stone','Ward Stone','ward',{'defense':1}),('moonstone_fragment','Moonstone Fragment','ward',{'evasion':.006}),('blood_shard','Blood Shard','relic',{'hp':8}),('spirit_rune','Spirit Rune','relic',{'status_accuracy':.006})],
  'enchants':[('moon_blessing','Moon Blessing',{'evasion':.005}),('blood_seal','Blood Seal',{'hp':8}),('hollow_mark','Hollow Mark',{'status_accuracy':.006}),('sanctuary_ward','Sanctuary Ward',{'defense':1})]
 },
 'arena-of-empires':{
  'stations':[('forge','Forge'),('armory','Armory'),('artisan','Artisan')],
  'categories':[('smithing','Smithing'),('leatherworking','Leatherworking'),('ornaments','Ornaments')],
  'types':[('inlay','Bronze Inlay Slot'),('binding','Binding Slot')],
  'components':[('bronze_inlay','Bronze Inlay','inlay',{'accuracy':.005}),('laurel_clasp','Laurel Clasp','inlay',{'crit':.004}),('leather_binding','Leather Binding','binding',{'hp':6}),('iron_rivet','Iron Rivet','binding',{'defense':1})],
  'enchants':[('bronze_temper','Bronze Temper',{'attack':1}),('balanced_work','Balanced Workmanship',{'accuracy':.004}),('fine_stitching','Fine Stitching',{'hp':6}),('polished_finish','Polished Finish',{'status_resistance':.004})]
 }
}
for module,spec in legacy_specs.items():
    root=MODULES/module/'content';old=load(root,'gear_rules')
    cfg={'enabled':True,'max_queue':6,'stations':{},'categories':{},'recipes':{},'socket_types':{},'components':{},'enchantments':{},'enchant_limit':1,
         'socket_rules':[{'min_rarity':3,'types':[spec['types'][0][0]]},{'min_rarity':5,'types':[spec['types'][0][0],spec['types'][1][0]]}],
         'salvage':{'sockets':'return','enchantments':'destroy'},'bonus_caps':{'hp':24,'attack':3,'defense':4,'initiative':3,'accuracy':.024,'evasion':.024,'crit':.024,'status_accuracy':.024,'status_resistance':.024},
         'combat_materials':[{'min_rank':1,'rolls':1,'chance':.4,'amount':[1,2],'weights':{'components':9,'alloy':1}},
                             {'min_rank':4,'rolls':1,'chance':.55,'amount':[1,2],'weights':{'components':6,'alloy':3,'cores':1}}]}
    def named(id_,n,desc):
        return {'id':id_,'name':n,'description':desc,'icon_prompt':f'Single centered {n.lower()} emblem on neutral gray background'}
    for id_,n in spec['stations']:
        cfg['stations'][id_]={**named(id_,n,f'{n} prepares modular equipment.'),'background_prompt':f'An atmospheric {n.lower()} from this world, no characters'}
    for id_,n in spec['categories']:cfg['categories'][id_]=named(id_,n,f'{n} recipes for this setting.')
    for id_,n in spec['types']:cfg['socket_types'][id_]={**named(id_,n,f'Compatible {n.lower()}. '),'removable':True,'return_component':True,'install_cost':cost(1),'remove_cost':cost(1)}
    old.setdefault('material_definitions',[mat('components','Components','fictional equipment components'),mat('alloy','Alloy','fictional crafted alloy'),mat('cores','Cores','fictional equipment core')])
    existing_ids={x['id'] for x in old['material_definitions']}
    for i,(id_,n,type_,b) in enumerate(spec['components']):
        if id_ not in existing_ids:old['material_definitions'].append(mat(id_,n,n.lower()))
        cfg['components'][id_]=comp(id_,n,type_,3,b)
        r=recipe('craft_'+id_,'Craft '+n,spec['stations'][i%3][0],spec['categories'][i%3][0],cost(5,components=4,alloy=1),material_result(id_),duration=5)
        r['icon_prompt']=f'Centered single crafting emblem for {n.lower()} from this world, no magical elements' if module!='modern-horror' else f'Centered occult component emblem for {n.lower()}'
        cfg['recipes'][r['id']]=r
    for i,(id_,n,b) in enumerate(spec['enchants']):
        d=enchant(id_,n,3,b,cost=cost(7,components=4,alloy=1))
        d['icon_prompt']=f'Centered in-world equipment improvement emblem for {n.lower()}'
        cfg['enchantments'][id_]=d
    # Slot-specific beginner/advanced gear recipes preserve each module's old item content.
    for i,(slot,rows) in enumerate(old['bases'].items()):
        base_ids=[f'{slot}:{x["id"]}' for x in rows]
        label=old['slot_labels'][slot]
        for tier,(name,ranks,lev) in enumerate([('Basic',{1:7,2:3},5),('Refined',{3:5,4:4,5:1},25)]):
            r=recipe(f'craft_{slot}_{tier}',f'{name} {label}',spec['stations'][i%3][0],spec['categories'][i%3][0],cost(8+tier*6,components=6+tier*3,alloy=tier*2),gear_result(base_ids,ranks,lev),duration=tier*15,unlocks={'min_level':1 if tier==0 else 10})
            r['icon_prompt']=f'Centered in-world equipment emblem for {r["name"]}, clear silhouette'
            cfg['recipes'][r['id']]=r
    dump(root,'gear_rules',old);dump(root,'crafting',cfg)
    print(module,len(cfg['recipes']),'recipes',len(cfg['components']),'components',len(cfg['enchants'] if 'enchants' in cfg else cfg['enchantments']),'enchantments')
print('Arcane:',len(slots),'slots',len(categories),'categories',sum(map(len,bases.values())),'bases',len(fixed),'catalog',len(g['sets']),'sets',len(arc['recipes']),'recipes',len(arc['components']),'components',len(arc['enchantments']),'enchantments',len(g['material_definitions']),'materials')
