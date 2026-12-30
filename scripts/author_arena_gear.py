"""Author declarative Arena equipment. Reruns preserve unrelated nation data."""
from pathlib import Path
import copy,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/arena-of-empires/content'
OUT.mkdir(exist_ok=True,parents=True)
UD=ROOT/'modules/underworld-dynasty/content'
def load(root,name):return json.loads((root/(name+'.json')).read_text())
def dump(name,d):(OUT/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

slots=['main_hand','off_hand','helmet','body_armor','arm_guards','leg_guards','footwear','belt','ring','amulet']
labels=dict(zip(slots,['Main Hand','Off Hand','Helmet','Body Armor','Arm Guards','Leg Guards','Footwear','Belt','Ring','Amulet']))
all_cls=['murmillo','thraex','retiarius','secutor','hoplomachus','dimachaerus','provocator','sagittarius','scissor','bestiarius','tactician','medicus','pugilist','skirmisher']
dual=['dimachaerus','thraex','skirmisher'];one=['main_hand','off_hand']
categories={}
def cat(id,name,desc,prompt,anchors,**extra):
 categories[id]={"id":id,"name":name,"description":desc,"icon":"target" if anchors==one or "main_hand" in anchors else "shield" if "off_hand" in anchors or "armor" in id else "package",
                 "icon_prompt":f"a centered bronze engraved emblem representing {name.lower()}, antique relief, neutral gray background",
                 "prompt":prompt,"slots":anchors,**extra}
def martial(id,name,desc,prompt,**extra):
 extra.setdefault("slot_requirements",{"off_hand":{"classes":dual}})
 cat(id,name,desc,prompt,one,**extra)
martial('sword','Sword','Single-edged or double-edged short and long blades inspired by ancient arenas.','An antique-inspired bronze or iron short sword, full blade and decorated hilt visible.')
martial('curved_blade','Curved Blade','Curved swords inspired by Thracian and Iberian ceremonial arms.','A historically inspired curved iron blade with period wooden grip and artistic bronze trim.')
martial('dagger','Dagger','Compact single-handed sidearms and paired blades.','A single antique bronze or iron dagger object, full silhouette and decorated handle.')
cat('spear','Spear','Long and short polearm shapes for measured arena spacing.','A historically inspired ancient spear, full shaft and metal head visible.',['main_hand'],occupies={'main_hand':['off_hand']},requirements={'classes':['hoplomachus','bestiarius','skirmisher','provocator','tactician']})
cat('trident','Trident','A distinctive arena polearm compatible with a net in the other hand.','A full ancient three-pronged arena trident, wooden shaft, bronze details.',['main_hand'],requirements={'classes':['retiarius','bestiarius','skirmisher']})
martial('axe','Axe','Ancient single-handed axes in bronze and iron.','An ancient iron axe object with wooden haft and stylized decorative metalwork.')
martial('mace','Mace','Blunt ceremonial and arena weapons.','A historically inspired compact bronze mace with wooden grip and patterned head.')
cat('bow','Bow','Two-handed ranged armament for arena archers.','A single full ancient recurve bow of laminated wood and horn, no arrows or accessories.',['main_hand'],occupies={'main_hand':['off_hand']},requirements={'classes':['sagittarius','skirmisher']})
cat('javelin','Javelin','A light, single-handed throwing-spear shape.','Full single ancient light javelin object, wood shaft and bronze head.',['main_hand'],requirements={'classes':['hoplomachus','retiarius','skirmisher','bestiarius','sagittarius']})
cat('net','Arena Net','Weighted sporting nets for the classic trident-and-net arena silhouette.','A neatly arranged ancient knotted textile arena net, bronze weight decorations.',['off_hand'],requirements={'classes':['retiarius','skirmisher','bestiarius']})
cat('fist','Hand Guard','Wrapped or padded hand protection suitable for pugilists and dual wielders.','A single ancient wrapped leather fighting hand guard with stitched fabric and bronze ornaments.',one,slot_requirements={'off_hand':{'classes':['pugilist','dimachaerus','skirmisher']}})
cat('shield','Shield','Single-handed defensive arena shields in many regional silhouettes.','A complete historically inspired ancient shield of wood and bronze with painted emblem.',['off_hand'],requirements={'classes':['murmillo','thraex','secutor','hoplomachus','provocator','scissor','bestiarius','tactician','skirmisher','medicus']})
cat('helmet','Helmet','Distinctive classical-era helmets and protective headpieces.','A centered ancient helmet object, visibly classical construction and bronze ornament.',['helmet'])
cat('heavy_armor','Heavy Armor','Historical bronze, padded and scale-inspired torso protection.','A full ancient bronze cuirass or scale shirt displayed as an isolated object.',['body_armor'],requirements={'classes':['murmillo','secutor','provocator','scissor','hoplomachus','bestiarius']})
cat('light_armor','Light Armor','Textile and leather protection for agile and supporting gladiators.','An isolated ancient linen or leather protective tunic with period stitching.',['body_armor'])
cat('arm_guards','Arm Guards','Ancient wrapped sleeves, leather arm protection and bronze plates.','A complete ancient padded or bronze arm guard object with ornamental edging.',['arm_guards'])
cat('leg_guards','Leg Guards','Bronze or textile protection for thighs and shins.','A complete ancient greave or padded leg guard, neutral exhibit view.',['leg_guards'])
cat('footwear','Footwear','Historically inspired sandals and strapped leather arena footwear.','Single matching pair of ancient strapped leather sandals with bronze details.',['footwear'])
cat('belt','Belt','Decorated arena belts, girdles and protective waistbands.','An antique leather belt or girdle arranged neatly with engraved bronze buckle.',['belt'])
cat('ring','Ring','Signet rings and carved stone ornaments.','A single ancient bronze, silver or gold ring with carved stone or relief.',['ring'])
cat('amulet','Amulet','Jewelry, small honors and ceremonial pendants without supernatural powers.','An isolated ancient necklace, medallion or pendant with historically inspired engraving.',['amulet'])
cat('medical_kit','Physician Supplies','Ancient-style cloth bands and compact physician cases for support roles.','An isolated closed antique leather physician satchel with linen wrapping detail.',['off_hand'],requirements={'classes':['medicus','tactician']})

categories["shield"]["passive_effects"]=[{"op":"passive_mod","stat":"defense","power":.02}]
categories["medical_kit"]["passive_effects"]=[{"op":"passive_mod","stat":"healing","power":.025}]
bases={slot:[] for slot in slots}
def base(slot,id,name,category,visual,**extra):
 bases[slot].append({"id":id,"name":name,"visual":visual,"category":category,**extra})
main=[
('gladius','Gladius','sword','short iron sword object with turned wooden pommel and bronze hilt trim'),
('spatha','Spatha','sword','long ancient iron sword with carved ivory-toned handle'),
('sica','Sica','curved_blade','distinct curved iron blade with dark wooden grip and bronze detailing'),
('falcata','Falcata','curved_blade','Iberian-inspired curved iron sword with ornamented hilt silhouette'),
('pugio','Pugio','dagger','compact Roman-inspired double-edged dagger with decorated grip'),
('long_spear','Long Spear','spear','long wooden shaft and narrow bronze leaf-shaped head'),
('short_spear','Short Spear','spear','compact ancient ash spear with bronze leaf-shaped head'),
('trident','Trident','trident','three-pronged classical arena polearm with wooden shaft'),
('tribal_axe','Tribal Axe','axe','ancient forged iron axe with engraved bronze decoration'),
('bronze_mace','Bronze Mace','mace','rounded ancient bronze mace with patterned head and dark wood haft'),
('recurve_bow','Recurve Bow','bow','curved laminated wood and horn bow with period decorative wraps'),
('long_bow','Long Bow','bow','straight silhouette ancient wooden bow with dark simple string'),
('javelin','Javelin','javelin','light ash-wood javelin with antique bronze tip'),
('wrapped_fist','Wrapped Hand Guard','fist','single wrapped linen and leather hand guard with bronze stitching'),
]
for id,n,c,v in main:base('main_hand',id,n,c,v,**({"occupies":{"main_hand":[]},"affix_scale":1} if id=="short_spear" else {}))
off=[
('gladius','Gladius','sword','short iron sword with carved period hilt'),
('sica','Sica','curved_blade','curved bronze-edged blade object with engraved grip'),
('pugio','Pugio','dagger','compact antique double-edged dagger with bronze ornament'),
('tribal_axe','Tribal Axe','axe','compact antique iron axe with dark wood grip'),
('bronze_mace','Bronze Mace','mace','compact bronze ceremonial mace'),
('weighted_net','Weighted Arena Net','net','carefully arranged woven linen arena net with small antique bronze ornaments'),
('wrapped_fist','Wrapped Hand Guard','fist','single ancient linen hand guard with leather trim'),
('scutum','Scutum','shield','large curved rectangular wooden shield with painted bronze emblem'),
('parma','Parma','shield','small round wooden parma shield with bronze boss'),
('round_shield','Round Shield','shield','round antique wood and hide shield with brass rim'),
('duel_shield','Duel Shield','shield','compact oval antique arena shield with patterned leather'),
('arena_shield','Arena Shield','shield','ornamental antique shield with laurel painting and bronze trim'),
('physician_case','Physician Case','medical_kit','closed compact leather and linen physician satchel'),
]
for row in off:base('off_hand',*row)
for slot,category,rows in [
 ('helmet','helmet',[('murmillo_helm','Murmillo Helm','bronze crested arena helmet with wide brim'),('thraex_helm','Thraex Helm','classical bronze helmet with high crest and articulated silhouette'),('secutor_helm','Secutor Helm','smooth bronze arena helmet with rounded silhouette'),('attic_helm','Attic Helm','classical open-face bronze helmet with elegant crest'),('leather_cap','Leather Cap','padded antique leather protective cap'),('northern_helm','Northern Helm','conical iron and bronze period helmet with simple decoration')]),
 ('body_armor','heavy_armor',[('bronze_cuirass','Bronze Cuirass','historically inspired fitted antique bronze cuirass'),('scale_armor','Scale Armor','flexible scale-inspired bronze torso garment'),('iron_vest','Iron Vest','layered period iron plate-reinforced vest')]),
 ('body_armor','light_armor',[('linen_corselet','Linen Corselet','layered reinforced linen corselet with stitched edging'),('leather_guard','Leather Guard','stitched protective brown leather torso garment'),('arena_tunic','Arena Tunic','folded antiquity-inspired wool and linen arena tunic')]),
 ('arm_guards','arm_guards',[('bronze_manica','Bronze Manica','segmented classical bronze arm guard'),('linen_wrap','Linen Wrap','ancient wrapped padded linen forearm protection'),('leather_vambrace','Leather Vambrace','stitched antique leather forearm guard'),('scaled_bracer','Scaled Bracer','period bronze scales over a textile arm guard')]),
 ('leg_guards','leg_guards',[('bronze_greave','Bronze Greave','embossed ancient bronze shin guard'),('silver_greave','Silvered Greave','engraved silver-toned antique leg protection'),('padded_greave','Padded Greave','folded wrapped wool and leather shin guard'),('thracian_guard','Thracian Leg Guard','antique patterned bronze leg guard with textile straps')]),
 ('footwear','footwear',[('arena_sandal','Arena Sandal','pair of ancient strapped arena sandals'),('caligae','Caligae','pair of classical leather sandals with sturdy soles'),('desert_sandal','Desert Sandal','pair of light woven desert-inspired leather sandals'),('wrapped_boot','Wrapped Boot','pair of short antique wrapped leather shoes')]),
 ('belt','belt',[('bronze_belt','Bronze Belt','wide antique leather belt with engraved bronze buckle'),('woven_girdle','Woven Girdle','patterned antique woven waist girdle with simple buckle'),('champion_belt','Champion Belt','ornate classical arena honor belt with laurel motifs'),('scale_belt','Scale Belt','antique leather belt decorated with small overlapping bronze scales')]),
 ('ring','ring',[('seal_ring','Seal Ring','antique bronze signet ring with a carved seal stone'),('gold_ring','Gold Ring','small ancient gold band decorated with a simple geometric pattern'),('carnelian_ring','Carnelian Ring','ancient ring with polished orange carnelian stone'),('silver_ring','Silver Ring','antique engraved silver ring with period ornament')]),
 ('amulet','amulet',[('laurel_medallion','Laurel Medallion','bronze medal with embossed laurel wreath'),('torc','Torc','antique bronze neck torc with ornamental ends'),('beaded_necklace','Beaded Necklace','ancient faience bead necklace and bronze clasp'),('arena_badge','Arena Badge','small antique honor pendant with arena emblem'),('stone_pendant','Stone Pendant','carved ancient pendant with period textile cord')])
]:
 for id,n,v in rows:base(slot,id,n,category,v)

# More concrete fixed shop entries give players a predictable path into equipment.
static=[
 ('bronze_gladius','Bronze Gladius','main_hand','sword',{'attack':3,'accuracy':.015},9,1,{}),
 ('iron_spatha','Iron Spatha','main_hand','sword',{'attack':4,'crit':.012},14,2,{}),
 ('thracian_sica','Thracian Sica','main_hand','curved_blade',{'attack':3,'evasion':.015},14,2,{}),
 ('iberian_falcata','Iberian Falcata','main_hand','curved_blade',{'attack':5,'crit':.012},19,3,{}),
 ('paired_dagger','Paired Dagger','main_hand','dagger',{'attack':2,'initiative':2},9,1,{}),
 ('arena_spear','Arena Spear','main_hand','spear',{'attack':5,'accuracy':.015},17,2,{}),
 ('short_wood_spear','Short Wood Spear','main_hand','spear',{'attack':3,'accuracy':.012},10,1,{"occupies":{"main_hand":[]}}),
 ('retiarius_trident','Retiarius Trident','main_hand','trident',{'attack':4,'status_accuracy':.015},11,1,{}),
 ('iron_axe','Iron Axe','main_hand','axe',{'attack':4,'crit':.008},13,2,{}),
 ('arena_mace','Arena Mace','main_hand','mace',{'attack':4,'status_accuracy':.008},13,2,{}),
 ('practice_bow','Practice Bow','main_hand','bow',{'attack':4,'accuracy':.02},12,1,{}),
 ('horn_bow','Horn Bow','main_hand','bow',{'attack':6,'accuracy':.03},25,3,{}),
 ('light_javelin','Light Javelin','main_hand','javelin',{'attack':3,'initiative':2},10,1,{}),
 ('linen_hand_guard','Linen Hand Guard','main_hand','fist',{'attack':2,'defense':2},6,1,{}),
 ('retiarius_net','Retiarius Net','off_hand','net',{'status_accuracy':.02,'initiative':1},8,1,{}),
 ('arena_scutum','Arena Scutum','off_hand','shield',{'defense':4,'hp':12},13,2,{}),
 ('arena_parma','Arena Parma','off_hand','shield',{'defense':3,'evasion':.008},8,1,{}),
 ('round_guard','Round Guard','off_hand','shield',{'hp':15,'defense':2},10,1,{}),
 ('decorated_shield','Decorated Shield','off_hand','shield',{'defense':5,'resistance':.01},22,3,{}),
 ('physician_satchel','Physician Satchel','off_hand','medical_kit',{'hp':15,'status_accuracy':.016},12,1,{}),
]
for slot,rows in bases.items():
 if slot in one:continue
 for i,row in enumerate(rows):
  rank=1+i%3;cost=6+i%3*4;catid=row["category"]
  if slot in ('helmet','body_armor','arm_guards','leg_guards'):bonus={'hp':10+rank*3,'defense':1+rank}
  elif slot in ('footwear','belt'):bonus={'initiative':1+rank//2,'evasion':.005+rank*.003}
  else:bonus={'accuracy':.006+rank*.004,'crit':.004+rank*.003}
  static.append(('armory_'+row['id'],row['name'],slot,catid,bonus,cost,rank,{}))
items=[dict(id=id,name=n,slot=slot,category=c,bonuses=b,cost=cost,rank=r,**extra) for id,n,slot,c,b,cost,r,extra in static]
dump("equipment",items)

# Ten slots divide the old three-slot flat stat budget across the new layout.
g=load(UD,'gear_rules')
g.update(slots=slots,slot_labels=labels,slot_metadata={k:{"type":"hand" if k in one else k,"optional":True} for k in slots},
         categories=categories,bases=bases,slot_requirements={},slot_exclusions={})
g["material_definitions"]=[{"id":"components","name":"Smithing Fragments","icon_prompt":"a few ancient bronze smithing fragments"},
                           {"id":"alloy","name":"Bronze Ingots","icon_prompt":"an antique cast bronze ingot"},
                           {"id":"cores","name":"Fine Fittings","icon_prompt":"a compact finely engraved bronze fitting"}]
g["enemy_equipment"]={"min_rank":3,"min_level":22,"base_items":1,"max_items":4,"levels_per_item":35}
g["prefix"]=['Weathered','Forged','Veteran’s','Laurelled','Tribune’s','Imperial']
g["bounds"]={"hp":[9,15],"attack":[1,2],"defense":[1.2,2.7],"initiative":[1,1.5],
 "accuracy":[.004,.008],"evasion":[.003,.006],"crit":[.004,.008],"status_accuracy":[.005,.009],"status_resistance":[.005,.009],"resistance":[.003,.006]}
g["stat_caps"]={"hp":95,"attack":12,"defense":15,"initiative":9,
 "accuracy":.028,"evasion":.023,"crit":.029,"status_accuracy":.032,"status_resistance":.032,"resistance":.023}
g["affixes"]={}
armor=[['hp','defense'],['hp','defense','evasion','status_resistance','resistance']]
hands=[['attack','initiative','status_accuracy'],['attack','hp','initiative','accuracy','status_accuracy','crit']]
utility=[['accuracy','crit','evasion','initiative'],['crit','accuracy','initiative','status_resistance','evasion','status_accuracy','hp']]
for slot in slots:g["affixes"][slot]=hands if slot in one else armor if slot in ('helmet','body_armor','arm_guards','leg_guards') else utility
for category in categories.values():
 if category["id"] in ('shield','heavy_armor','light_armor','helmet','arm_guards','leg_guards'):category["affixes"]=armor
 elif category["id"]=="medical_kit":category["affixes"]=[['hp','status_accuracy'],['hp','status_accuracy','initiative','status_resistance','defense']]
 # one two-handed weapon has a small affix budget bonus to compete with occupied off-hand
 if category.get("occupies",{}).get("main_hand"):category["affix_scale"]=1.55
g["sets"]={}
def add(id,n,theme,b2,b4,b6,**flags):
 g["sets"][id]={"name":n,"theme":theme,"bonuses":{"2":b2,"4":b4,"6":b6},**flags}
profiles=[
 ({'attack':2},{'crit':.015,'attack':2},{'accuracy':.02,'initiative':2}),
 ({'defense':3},{'hp':25,'resistance':.01},{'defense':3,'status_resistance':.02}),
 ({'initiative':2},{'evasion':.015,'accuracy':.01},{'crit':.015,'initiative':2}),
 ({'status_accuracy':.015},{'status_resistance':.02,'hp':18},{'hp':18,'status_accuracy':.015}),
 ({'hp':20},{'attack':2,'defense':2},{'hp':25,'resistance':.012}),
 ({'accuracy':.012},{'crit':.018,'initiative':1},{'attack':2,'accuracy':.02}),
]
regular=[
 ('champion_rome','Champion of Rome','antique bronze and red textile with classical laurel decoration'),
 ('spartan_discipline','Spartan Discipline','weathered brass and wine-red cloth with simple Greek-derived patterns'),
 ('gallic_wrath','Gallic Wrath','hammered bronze and dark green enamel with antique spiral motifs'),
 ('sandborn_guardian','Sandborn Guardian','light ochre linen and warm bronze desert-inspired motifs'),
 ('imperial_veteran','Imperial Veteran','aged iron, red fabric and imperial gold-toned borders'),
 ('arena_survivor','Arena Survivor','weathered leather, sand-toned textile and simple repaired bronze details'),
 ('crown_of_victory','Crown of Victory','polished gilt bronze and laurel wreath patterns'),
 ('copper_harbor','Copper Harbor','sea-blue pigment and copper decorative lines'),
 ('olive_oath','Olive Oath','olive green textiles and subtle bronze leaf motifs'),
 ('marble_guard','Marble Guard','marble-white enamel and silver-toned bronze ornaments'),
 ('crimson_standard','Crimson Standard','wine red linen and bronze geometric decoration'),
 ('dawn_laurels','Dawn Laurels','warm gold-toned metal and dawn-yellow woven details')]
for i,(id,n,theme) in enumerate(regular):add(id,n,theme,*profiles[i%len(profiles)])
g["sets"]["champion_rome"]["passive_effects"]={"6":[{"op":"opening_shield","power":.04}]}
faction_names=[
 ('romans','Legionary Standard','red linen, polished bronze and laurel standards'),
 ('greeks','Hellenic Laurels','olive branches, bronze and Greek meander ornament'),
 ('germanic_tribes','Northern Oak','dark amber, wood-grain detail and bronze geometric ornament'),
 ('gauls','Gaulish Torc','golden bronze torc-like ornament and green textile'),
 ('thracians','Thracian Fury','dark red fabric, bronze geometric borders and curved stylized motifs'),
 ('numidians','Numidian Vanguard','ochre woven textile and light bronze decoration'),
 ('egyptians','Nile Guard','blue faience details, linen and gold-toned bronze'),
 ('nubians','Kushite Archer','dark blue and bronze, carved ancient geometric forms'),
 ('parthians','Parthian Marksman','patterned woven cloth, bronze and dark red decorative strips'),
 ('iberians','Iberian Duelist','engraved iron and copper geometric motifs'),
 ('britons','Island Veteran','dark green enamel, hammered bronze and curved ancient ornament'),
 ('sarmatians','Sarmatian Iron','overlapping period scale motifs and dark bronze trim')]
for i,(id,n,theme) in enumerate(faction_names):add('faction_'+id,n,theme,*profiles[(i+2)%len(profiles)],boss_only=True,faction_only=True,faction_id=id)
trials=[
 ('local_ring','Local Ring'),('provincial_accord','Provincial Accord'),('ludus_master','Ludus Master'),('harbor_trophy','Harbor Trophy'),
 ('eastern_laurel','Eastern Laurel'),('senate_favor','Senate Favor'),('tournament_crown','Tournament Crown'),
 ('empire_standard','Empire Standard'),('immortal_laurel','Immortal Laurel')]
for i,(id,n) in enumerate(trials):add(id,n,f"antique bronze trophy motifs for {n.lower()}, wine-red and sandstone trim",*profiles[(i+1)%len(profiles)],boss_only=True)
cups=[('circuit_cup','Circuit Cup'),('coastal_cup','Coastal Cup'),('mountain_cup','Mountain Cup'),('eastern_cup','Eastern Cup'),('imperial_cup','Imperial Cup'),('grand_cup','Grand Cup')]
for i,(id,n) in enumerate(cups):add(id,n,f"classical championship medal relief for {n.lower()}, gold-toned bronze and marble-white ornament",*profiles[(i+3)%len(profiles)],boss_only=True,raid_only=True)
add('ascension_laurel','Ascension Laurel','tiered antique laurel and marble stair relief in polished bronze',*profiles[1],boss_only=True,tower_only=True)
add('rival_standard','Rival Standard','red and ochre arena school banner motifs in engraved bronze',*profiles[0],boss_only=True,bounty_only=True)
g.update(boss_sets=dict(zip(['trial_patrons_seal','trial_circuit_standard','trial_ludus_laurel','trial_southern_laurel','trial_eastern_diadem','trial_senate_trial','trial_tournament_final','trial_standard_of_empire','trial_immortal_laurel'],[id for id,_ in trials])),raid_sets=dict(zip(['circuit_championship','coastal_championship','mountain_championship','eastern_championship','imperial_championship','grand_championship'],[id for id,_ in cups])),tower_set='ascension_laurel',bounty_set='rival_standard')
dump('gear_rules',g)
f=load(OUT,'factions');f["group_label"]="Nation";f["sets"]={k:v for k,v in g['sets'].items() if v.get('faction_only')}
# Metadata such as credits and faction names is authored independently.
for k,v in f['factions'].items():
 set_=g['sets']['faction_'+k]
 v.update(set_id='faction_'+k,set_name=set_['name'])
f["gear_tiers"]=[[1,7,1,5],[2,16,2,20],[3,28,3,40],[4,45,4,70],[5,65,5,100]]
f["shop_supplies"]={"id":"supplies","name":"Armory Supply Chest","tier":1,"cost":4,"kind":"materials","materials":{"components":5,"alloy":1,"cores":0}}
dump('factions',f)
market=load(UD,'market')
market["stock"]={"gear_novice":2,**market["stock"]}
market["gear_bounds"]={"gear_novice":[[1,1],[1,8],"easy"],**market["gear_bounds"]}
market["supplies"].update(name="Smith's Supply Chest",description="Bronze fragments, ingots and fittings for the Ludus armory.")
dump("market",market)

print("Arena equipment:",len(slots),"slots,",len(categories),"categories,",sum(map(len,bases.values())),"base types,",len(items),"fixed items,",len(g['sets']),"sets")
