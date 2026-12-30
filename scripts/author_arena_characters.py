"""Offline authoring source for Arena of Empires' declarative catalog.

The shipping module loads JSON only. Cultures are historically inspired
fictional affiliations. Appearance weights are illustrative, not estimates of
ancient demographic genetics; there is no biological or gender combat bonus.
"""
import json,re,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"modules/arena-of-empires/content"
UD=ROOT/"modules/underworld-dynasty/content"
OUT.mkdir(parents=True,exist_ok=True)
def write(name,data,path=OUT):
    path.mkdir(parents=True,exist_ok=True)
    (path/(name+".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
def old(name):return json.loads((UD/(name+".json")).read_text())
DAMAGE=["slashing","piercing","blunt","projectile","unarmed","fire","poison","bleeding"]
write("damage_types",DAMAGE)
write("combat_rules",{"basic_type":"blunt","basic_name":"Arena Action","disarm_types":["slashing","piercing","projectile"],"revive_cap":1,
    "enforce_ability_classes":True,"effect_aware_ai":True,
    "attrition":{"start":14,"damage_per_round":.035,"damage_cap":.65,"recovery_per_round":.04,"recovery_cap":.65}})
write("balancing",old("balancing"))
rarity=old("rarity")
for row,color in zip(rarity,["#bdc1bb","#7da77a","#76abd1","#ac87c4","#d9ba75","#d87863"]):row["color"]=color
write("rarity",rarity)

# Stable engine-side class IDs, role tags, attribute affinities and item guidance.
C=[
 ("murmillo","Murmillo","Heavy melee","tank","Heavy front-line arena specialist with strong guard and sustained attacks.",["strength","vitality","endurance"],["slashing","guard","blunt"],["Frontline defender","taken","defense"],"broad crested bronze gladiator helmet and curved rectangular shield","Main hand sword; broad shield; substantial helmet and armor"),
 ("thraex","Thraex","Agile duelist","burst_damage","A nimble duelist using quick scoring attacks, evasive motions and ripostes.",["agility","dexterity","perception"],["slashing","precision","evasion"],["Precision fighter","crits","attack"],"a curved bronze sica silhouette and small square parma","Curved sword; small shield; light armor"),
 ("retiarius","Retiarius","Control and distance","controller","A mobile arena controller who creates space and disrupts opposing actions.",["agility","intelligence","dexterity"],["piercing","control","net"],["Disruptor","effects","initiative"],"crossed trident and stylized woven arena net","Trident and compatible net; light protective gear"),
 ("secutor","Secutor","Defensive melee","tank","A durable close-range contestant who withstands pressure and protects the team.",["vitality","endurance","discipline"],["guard","slashing","blunt"],["Frontline defender","taken","defense"],"smooth rounded bronze helmet with narrow eye openings and shield emblem","One-handed sword; shield; protective close-fitting helmet"),
 ("hoplomachus","Hoplomachus","Spear specialist","damage","A disciplined spear contestant who balances reach, precision and protection.",["strength","dexterity","discipline"],["piercing","precision","guard"],["Damage dealer","damage","attack"],"crossed short spear and round bronze shield","Spear; round shield; medium guard"),
 ("dimachaerus","Dimachaerus","Dual-weapon specialist","burst_damage","A rapid offensive duelist whose coordinated paired actions create pressure.",["agility","dexterity","perception"],["slashing","precision","finisher"],["Finisher","kills","initiative"],"two crossed short bronze swords","Two compatible one-handed arena weapons; medium or light protection"),
 ("provocator","Provocator","Tank and counter","tank","A composed defensive competitor who turns pressure into carefully timed responses.",["vitality","strength","discipline"],["guard","counter","blunt"],["Counter defender","taken","defense"],"rounded breastplate with paired laurel stems","Shield and sword; reinforced chest protection"),
 ("sagittarius","Sagittarius","Archer","damage","A range-focused arena performer who uses precise abstract projectile attacks.",["dexterity","perception","discipline"],["projectile","precision","control"],["Precision fighter","crits","attack"],"a classical recurved bow with laurel emblem","Bow; appropriate arm guard; light armor"),
 ("scissor","Scissor","Heavy offensive","burst_damage","An aggressive heavy-armored contest specialist who breaks through protective stances.",["strength","endurance","vitality"],["slashing","blunt","finisher"],["Damage dealer","damage","attack"],"bronze segmented arm guard with angular arena motif","Heavy arena blade; reinforced arm and body guards"),
 ("bestiarius","Bestiarius","Sustained damage","sustained_damage","An experienced exhibition contestant with endurance, steady attacks and strong resolve.",["strength","endurance","perception"],["piercing","physical","sustain"],["Damage dealer","damage","attack"],"bronze spear emblem with stylized natural animal ornament","Spear or sword; durable arm guard and armor"),
 ("tactician","Tactician","Team support","support","A trained school strategist who coordinates formations, morale and momentum.",["intelligence","charisma","discipline"],["support","focus","control"],["Coordinator","uses","initiative"],"a bronze standard and three ordered laurel leaves","Protective gear; standard-themed support accessories"),
 ("medicus","Medicus","Healing and stabilization","healer","An arena attendant who supports allies with abstract recovery and stabilization.",["intelligence","willpower","discipline"],["heal","support","guard"],["Medicus","healing","hp"],"rolled linen bandage and small bronze physician's case","Light protective clothing; support pouch and practical accessories"),
 ("pugilist","Pugilist","Unarmed endurance","hybrid","An athletic competitor who specializes in unarmed scoring exchanges and resilience.",["strength","agility","vitality"],["unarmed","blunt","sustain"],["Damage dealer","damage","attack"],"paired leather athletic hand wrappings","Wrapped hands; light or flexible protective clothing"),
 ("skirmisher","Skirmisher","Mobile disruption","debuffer","A nimble arena competitor who changes the rhythm of a contest through pressure and movement.",["agility","perception","intelligence"],["projectile","control","slashing"],["Disruptor","effects","initiative"],"small round shield and diagonal flight emblem","Light weapons and guards; flexible footwear"),
]
classes=[dict(id=id,name=name,role_label=label,role=role,description=desc,preferred=pref,tags=tags,mastery=mastery,
              icon="target",icon_prompt=f"{symbol}, centered bronze relief medallion for the {name} RPG class",gear_recommendation=gear)
         for id,name,label,role,desc,pref,tags,mastery,symbol,gear in C]
write("classes",classes)
write("mastery",{r[0]:r[7] for r in C})
CLS=[x["id"] for x in classes]

N=[
 ("romans","Romans","Römer","Schools attached to Italian and imperial municipalities. Their arena banners celebrate rehearsed formations; all contestants may learn every role.","crimson rectangular banner, bronze laurel and eagle motif","#d37a64","defense","Legionary Standard"),
 ("greeks","Greeks","Griechen","Contestants from Aegean and eastern Mediterranean cities. Their schools draw on athletic festivals, public contests and varied city traditions.","indigo and ivory geometric meander, olive wreath","#85aed2","status_accuracy","Hellenic Laurels"),
 ("germanic_tribes","Germanic Tribes","Germanische Stämme","A fictional association of competitors from northern river valleys and frontier markets. Their banners celebrate oak craftsmanship and organized school drills.","oak-leaf relief, warm iron and blue-grey woven banner","#b0bfc4","attack","Northern Oak"),
 ("gauls","Gauls","Gallier","Competitors drawn from western towns and river trade routes, bringing diverse local and adopted arena traditions.","spiral bronze torc, green enamel and ochre cloth","#a5ba74","crit","Gaulish Torc"),
 ("thracians","Thracians","Thraker","Gladiators representing Balkan and coastal schools, whose distinctive metalwork and horse motifs inspire their exhibition banners.","silver horse-head ornament, deep red woven borders","#c58cb4","evasion","Thracian Fury"),
 ("numidians","Numidians","Numidier","Contestants affiliated with North African inland and coastal communities. Their school tradition emphasizes coordinated movement in the arena.","rounded bronze rosette, ochre and indigo textile","#c8a265","initiative","Numidian Vanguard"),
 ("egyptians","Egyptians","Ägypter","Gladiators of the Nile valley and Mediterranean ports, with multiple cultural traditions shared across the arenas.","lotus-shaped bronze emblem, turquoise glazed decoration","#7cbec7","resistance","Nile Guard"),
 ("nubians","Nubians","Nubier","A fictional school network inspired by the diverse Kushite and Nile trade regions, known for fine textiles and ornament in its arena identity.","copper-gold ram motif, colorful geometric glass inlay","#d4a84e","accuracy","Kushite Archer"),
 ("parthians","Parthians","Parther","Contestants from eastern routes and cosmopolitan cities, with belted tunics, decorative jewelry and a long history of cross-cultural contact.","gold rosette with garnet and turquoise inlay, plum cloth","#b699cd","initiative","Parthian Marksman"),
 ("iberians","Iberians","Iberer","Schools inspired by the varied peoples and cities of the Iberian peninsula, with woven textiles and distinct local metal artistry.","bronze sun disk with flowing geometric curves, terracotta-red field","#d58c59","attack","Iberian Duelist"),
 ("britons","Britons","Britannier","A fictional federation of contestants from British Iron Age and Roman-era trade communities whose ornaments celebrate intricate curves and local workmanship.","gold torc and curved enamel pattern, muted sea-green motif","#94b7a4","resistance","Island Veteran"),
 ("sarmatians","Sarmatians","Sarmaten","Arena schools inspired by Eurasian steppe communities and their exchange of craftsmanship across caravan and river routes.","gold animal-form clasp with turquoise stone inlay, warm white field","#c9b594","defense","Sarmatian Iron"),
]
NATIONS=[x[0] for x in N]
# Innate association represents school training, NEVER a biological advantage.
bonus_table={
 "defense":[.024,.036,.048,.060],"status_accuracy":[.022,.032,.042,.052],
 "attack":[.016,.025,.034,.043],"crit":[.014,.021,.028,.035],
 "evasion":[.012,.020,.027,.034],"initiative":[.024,.035,.046,.057],
 "resistance":[.012,.020,.027,.034],"accuracy":[.024,.036,.048,.060],
}
factions={}
for fid,name,de,desc,theme,color,stat,set_name in N:
    a,b,c,d={
        # Learned school bonuses normalized by mirrored real-game audits:
        # flat attack has higher expected utility than equal critical chance.
        "germanic_tribes":[.012,.018,.024,.030],
        "iberians":[.013,.020,.027,.034],
        "gauls":[.028,.042,.055,.064],
        "sarmatians":[.030,.045,.058,.070],
    }.get(fid,bonus_table[stat])
    factions[fid]={"id":fid,"name":name,"description":desc,"theme":theme,"icon_prompt":f"{theme}, single centered antique bronze relief school emblem",
                   "color":color,"bonus_stat":stat,"bonus_two":a,"bonus_three":b,"bonus_four":c,"bonus_five":d,
                   "set_id":"faction_"+fid,"set_name":set_name}
fpath=OUT/"factions.json"
# Gear author owns these four data fields. Preserve their edits on regeneration.
oldf=json.loads(fpath.read_text()) if fpath.exists() else {}
f={**copy.deepcopy(old("factions")),**oldf,"assignment":"explicit","label":"Nation","label_plural":"Nations","factions":factions,
   "sets":oldf.get("sets",{}),"gear_tiers":oldf.get("gear_tiers",[]),"shop_supplies":oldf.get("shop_supplies",{}),
   "tiers":[[0,"Visitor"],[15,"School Contact"],[50,"Recognized"],[120,"Honored Athlete"],[250,"Laurel Bearer"],[450,"National Champion"]]}
write("factions",f)

# Nation-constrained historic-inspired naming. The application stores a given
# name + second field; the latter is a nomen/cognomen, patronymic, geographic
# school association or arena byname, NOT a modern mandatory surname.
def split(s):return [x.strip() for x in s.split("|") if x.strip()]
def uniq(xs):return list(dict.fromkeys(xs))
POOLS={}
def pool(id,female,male,aliases,schools,convention):
    female,male,aliases,schools=map(split,(female,male,aliases,schools))
    first=uniq(female+male)
    # Patronymics are rendered in English translation so the provenance of
    # the second component is visible; no invented modern surnames.
    last_female=["daughter of "+x for x in male]+schools
    last_male=["son of "+x for x in male]+schools
    last=["child of "+x for x in male]+schools
    POOLS[id]={"first":first,"first_female":female,"first_male":male,"last":last,"last_female":last_female,"last_male":last_male,"alias":aliases,"naming_convention":convention}
roman_f=split("Aelia|Aemilia|Annia|Antonia|Atilia|Aurelia|Caecilia|Calpurnia|Cassia|Claudia|Cornelia|Domitia|Fabia|Flavia|Fulvia|Julia|Junia|Livia|Licinia|Lucretia|Marcia|Minucia|Octavia|Plautia|Pompeia|Porcia|Sulpicia|Tullia|Valeria|Vibia")
roman_m=split("Aulus|Appius|Decimus|Gaius|Gnaeus|Lucius|Manius|Marcus|Numerius|Publius|Quintus|Servius|Sextus|Spurius|Tiberius|Titus")
gentes=split("Aelius|Aemilius|Annius|Antonius|Atilius|Aurelius|Caecilius|Calpurnius|Cassius|Claudius|Cornelius|Domitius|Fabius|Flavius|Fulvius|Julius|Junius|Livius|Licinius|Lucretius|Marcius|Minucius|Octavius|Plautius|Pompeius|Porcius|Sulpicius|Tullius|Valerius|Vibius")
cognomina=split("Albinus|Celsus|Crispus|Faustus|Felix|Festus|Florens|Fortunatus|Fronto|Iustus|Longinus|Marcellus|Modestus|Priscus|Rufus|Secundus|Severus|Silvanus|Tertius|Valens|Varus|Verus|Vitalis")
female_cog=split("Alba|Albina|Aeliana|Crispina|Fausta|Felix|Festina|Flora|Fortunata|Iusta|Lepida|Marcellina|Maxima|Modesta|Paula|Pia|Prima|Prisca|Quarta|Rufa|Secunda|Severa|Tertia|Vera|Vitalina")
roman_last_m=[g+" "+c for g in gentes for c in cognomina]
POOLS["romans"]={"first":roman_f+roman_m,"first_female":roman_f,"first_male":roman_m,"last":roman_last_m+female_cog,
               "last_male":roman_last_m,"last_female":female_cog,
               "alias":split("The Laurel|Red Standard|Steady Bronze|The Oak|Sand Lion|Iron Laurel|The Pillar|Triumph|The Centurion|The Patient"),
               "naming_convention":"Men use praenomen + combined nomen/cognomen; women use a feminine nomen + individual cognomen. These are fictional combinations of historically inspired naming elements."}

pool("greeks",
 "Agathe|Alexandra|Ampharete|Antheia|Arete|Aristomache|Artemisia|Aspasia|Chairestrata|Chrysis|Demetria|Demostrate|Dionysia|Eirene|Elpinike|Eucleia|Euphemia|Glyke|Harmonia|Helike|Hegeso|Ianthe|Kallisto|Klearete|Kleio|Kleonike|Kleopatra|Lysimache|Myrto|Nikanore|Phila|Philiste|Rhode|Sostrata|Stratonike|Thaleia|Timarete|Xanthe|Zenodote",
 "Agathokles|Alexandros|Anaxandros|Apollonios|Aristarchos|Aristides|Ariston|Artemidoros|Chairemon|Damon|Demetrios|Demokrates|Dionysios|Euboulos|Eukleides|Euphranor|Herakleides|Herophilos|Hippias|Kallikrates|Kallimachos|Kleon|Kleomenes|Krates|Leontios|Lysandros|Menandros|Nikandros|Nikias|Nikomachos|Pausanias|Philinos|Philokrates|Philon|Sokrates|Sosikrates|Sostratos|Straton|Theodoros|Timoleon|Xenophon|Zenon",
 "Olive Wreath|The Stoa|Bronze Owl|The Discus|Aegean Wind|The Olive|White Marble|The Athlete",
 "of the Olive School|of the Aegean Circuit|of the Terrace School|of the Marble Court|of the Corinthian Games",
 "Personal name with a translated patronymic or arena-school byname; not a modern hereditary surname. Panhellenic conventions inspired by epigraphy.")
pool("germanic_tribes",
 "Thusnelda|Veleda|Ganna|Albruna|Gambara|Bera|Hildara|Segira|Walburga|Gundila|Frida|Eburina|Sinda|Adalfrida|Inga|Berhta|Haduina|Thora|Alda|Sigiara|Ermina|Reinila|Alvara|Widuina|Marhela|Freda|Ragnila|Asila|Harilda",
 "Armin|Segestes|Inguiomer|Marbod|Catualda|Chariomer|Boiocal|Italicus|Vannius|Vangio|Sido|Mallovend|Adgand|Ebur|Sigimar|Hadumar|Berimund|Widar|Arbogast|Hildemar|Waldar|Gundemar|Seginard|Alarik|Theudemer|Heriwald|Balomar|Adalmar",
 "Oak Leaf|River Stone|Iron Braid|Wild Pine|North Wind|The Merchant|Amber Ring|Red Cloak",
 "of the Oak School|of the River School|of the Amber Road|of the Forest Circuit|of the Iron Weavers",
 "Historically inspired early Germanic personal-name elements, including reconstructed compounds; translated lineage and fictional school bynames.")
pool("gauls",
 "Ategnata|Banna|Camma|Chiomara|Eponina|Onomaris|Litugenia|Nemetona|Vella|Ateporia|Aderra|Briana|Belisama|Catuvola|Segomarina|Lugua|Aunia|Anextia|Cintugena|Dunona|Ritona|Virilona|Matugena|Carantia|Bituriga|Brigantia|Divona|Sennuna",
 "Ateporix|Atepomaros|Ambiorix|Arduenna|Cavarinos|Cingetorix|Cintu|Crixos|Dumnorix|Diviciacos|Dumnacos|Eporedorix|Epasnactus|Litugenus|Lucterius|Nantorix|Orgetorix|Segomaros|Segorix|Senomacos|Sucellos|Tasgetios|Teutomatos|Vercassivellaunos|Viridomaros|Virdumaros|Vellocatos|Vercinget|Gobannos|Belenos",
 "Bronze Torc|Green Cloak|The River|Oak Grove|The Spiral|Copper Bell|Storm Banner|Golden Braid",
 "of the Torc School|of the Green Valley|of the Spiral Court|of the Rhône Circuit|of the River Market",
 "Gaulish personal-name elements and fictional compound variants; translated patronymics or school associations rather than modern French surnames.")
pool("thracians",
 "Bitha|Dizala|Rhescupora|Dinamene|Seutha|Bessara|Dulesa|Mucatra|Kotyla|Raska|Dadora|Zipara|Terina|Rhoemela|Sadaia|Mezena|Doria|Bendina|Bithyra|Zarina|Mosta|Dreba|Tarpessa|Dizina|Rhoesa|Sparia|Azaia|Denthia",
 "Bithus|Dinis|Diza|Seuthes|Teres|Cotys|Sadalas|Mostis|Mucatralis|Dadas|Drebis|Dules|Mucaporis|Raskuporis|Rhascus|Zipai|Rhoemetalces|Sparadokos|Bessus|Auluporis|Denthis|Mucatra|Bithyus|Dizaporis|Dizares|Zipaibes|Terus|Kotylas|Tarsa|Rhoebos",
 "Silver Horse|Red Crest|The Ridge|Painted Shield|Copper Crest|The Hewer|Mountain Laurel|Balkan Wind",
 "of the Horse Court|of the Red Crest School|of the Mountain Circuit|of the Strymon Valley|of the Coastal Games",
 "Thracian and neighboring Greek name-elements with consciously fictional reconstructions where ancient records are sparse; translated lineage or arena affiliation.")
pool("numidians",
 "Tazira|Mastara|Mikala|Gulissa|Zilala|Aderba|Timmela|Nahara|Azzira|Masila|Tadira|Amastana|Sufana|Meryat|Tanira|Gadira|Massilia|Amzira|Zinata|Yalira|Saphira|Tirama|Amella|Nadira|Tiziri|Adira|Tazella|Azelta|Tamira|Zelima",
 "Masin|Micipsa|Gulussa|Mastanabal|Hiempsal|Adherbal|Gauda|Juba|Naravas|Zilalsan|Gaia|Massiva|Iddibal|Aderbal|Aderfin|Mazal|Mazices|Azzal|Massin|Imazar|Tamaz|Nahar|Zilam|Tazran|Magar|Zirbal|Amastan|Mastanil|Iddir|Adermas",
 "Amber Road|The Rider|Indigo Veil|Desert Laurel|Golden Olive|Dune Crown|The Caravan|Atlas Wind",
 "of the Roaming School|of the Olive Coast|of the Atlas Circuit|of the Caravan Court|of the Golden Plains",
 "Numidian, Libyco-Berber and Punic-influenced personal names alongside clearly fictional forms; reconstructed women's names are not asserted as individual historical attestations.")
pool("egyptians",
 "Taimhotep|Tasepsa|Tashery|Taesis|Tathotes|Taperet|Tsenamounis|Tsenhor|Tsenosiris|Thermouthis|Isidora|Herais|Berenike|Arsinoe|Kleopatra|Demetria|Thaesis|Tanefer|Tauret|Tamut|Tais|Taphos|Takhenemet|Tanechmet|Tatre|Tahemet|Tasenet|Tashai|Takhonsu|Taneseret|Dionysia|Ammonia",
 "Petosiris|Ptolemaios|Herakleides|Apollonios|Pamenches|Paneb|Pabasa|Hori|Petamun|Petekhonsu|Psenamounis|Pasherienptah|Harpaesis|Harsiese|Psenosiris|Horion|Nespautitawi|Psenptais|Pakhom|Pakhis|Petoubastis|Panehsy|Psenmonthis|Harpokration|Ammonios|Sarapion|Isidoros|Harsomtus|Peteminis|Pates|Paon|Hor",
 "Lotus|Blue Faience|River Reed|Golden Sun|The Papyrus|Silver Scarab|Nile Breeze|The Scribe",
 "of the Lotus School|of the Nile Circuit|of the Alexandria Court|of the Delta School|of the River Quay",
 "Egyptian and Greco-Egyptian personal-name traditions as found in Roman Egypt's mixed society; rendered patronymics and fictional school labels.")
pool("nubians",
 "Amatari|Amanisera|Shanakara|Tameresi|Meroeta|Nawidara|Amanibala|Kasaia|Napatara|Amanireta|Abalea|Pekeresa|Tabiria|Kandara|Batarena|Amanitera|Mekhara|Amanidara|Amanishta|Nawita|Tename|Patarena|Teqorina|Shereba|Amanitara|Taribela|Amarensa|Matarene",
 "Amanik|Arakama|Arnekha|Natakama|Akinid|Tanyida|Amanikhaba|Amaniten|Teriteqa|Arqama|Shorkara|Adikhala|Yesboka|Teqori|Pakeshi|Nespa|Kharama|Napat|Meroeha|Amanikela|Tarikh|Meraqa|Amaniteq|Khabala|Adikama|Aranqa|Mekeda|Tamaraqa",
 "Golden Ram|Blue Glass|River Gold|The Rapids|Copper Sun|The Weaver|Ivory Reed|Kushite Laurel",
 "of the River School|of the Meroe Circuit|of the Ram Court|of the Trade Road|of the Upper Nile",
 "Fictional Kushite-inspired names composed from Meroitic and Egyptian-contact elements; a restricted, carefully labeled reconstruction rather than a claim of complete genuine Meroitic personal-name attestation.")
pool("parthians",
 "Musa|Rhodogune|Roxana|Stateira|Artazostra|Parysatis|Apama|Barsine|Amestris|Drypetis|Arsakia|Mithraya|Atossa|Ariya|Bagadana|Artana|Orodina|Vologa|Partaya|Tiraya|Azara|Parnika|Zarine|Nysaia|Artavara|Roshana|Darya|Arshina|Vardana",
 "Arsakes|Tiridates|Artabanos|Mithradates|Phraates|Vologases|Orodes|Sinatruces|Gotarzes|Pacorus|Vonones|Osroes|Sanatruq|Surena|Abdagases|Gorgos|Artax|Bagadata|Arshak|Artav|Vardanes|Artam|Arsamas|Aspak|Narsai|Mithrakan|Tirdan|Orozan|Parnak|Ardavan",
 "Turquoise|Gold Clasp|Plum Banner|The Caravan|The Archer|Silk Road|Stone Eagle|Eastern Laurel",
 "of the Turquoise School|of the Eastern Court|of the River Circuit|of the Ctesiphon Games|of the Laurel Caravan",
 "Iranian and Hellenistic-contact personal-name elements, including reconstructed names; use translated lineage or arena affiliation, never a modern surname.")
pool("iberians",
 "Belesia|Abaria|Atinea|Ortia|Nalbea|Iluna|Talsia|Biloa|Sakara|Adingina|Nereita|Balkara|Arsia|Urcaila|Aloria|Ederia|Ennegia|Sertina|Belsa|Balcesa|Aunita|Sosuma|Tigira|Bilosina|Laceria|Ortina|Belentia|Umbela|Artaia",
 "Indibilis|Mandonius|Edereta|Enneges|Cerdubelo|Bilos|Bilosbalkar|Beles|Atinbelaur|Urkail|Sakar|Talsko|Neitin|Ortin|Adingibas|Agirnes|Alor|Nalbe|Abar|Iltiro|Balkar|Tautin|Sosin|Belesar|Istolaz|Iltir|Balces|Biloskar|Arsacer|Etenbilos",
 "Sun Disk|The Peninsula|Red Clay|The Vine|Bronze Falcata|Blue Coast|Copper Spiral|Western Laurel",
 "of the Sun Court|of the Coastal School|of the Red Hills|of the Ebro Circuit|of the Iberian Games",
 "Iberian and neighboring ancient onomastic elements, with fictional compounds and uncertain gender forms explicitly reconstructed for this game's balanced roster.")
pool("britons",
 "Boudicca|Cartimandua|Regina|Ria|Catuvira|Beliona|Dumnia|Berina|Velloca|Tascina|Cunia|Segina|Briga|Aelita|Morina|Mapona|Vinda|Sabrina|Cintia|Andaria|Tascara|Dunira|Epuina|Rigana|Camula|Bodua|Viritina|Caranta|Ninia|Atevia",
 "Caratacos|Cunobelinus|Togodumnus|Tasciovanus|Adminius|Tincomarus|Verica|Cogidubnus|Prasutagus|Segovax|Cassivellaunus|Mandubracius|Dumnovellaunus|Vellocatus|Venutius|Cingetorix|Catu|Maponus|Vindex|Cunomaglus|Rianorix|Ategnatos|Dunomarus|Segomaros|Belinos|Viro|Vindos|Vellorix|Catuvella|Brigantos",
 "Island Oak|The Torc|Sea Mist|Enamel Shield|Blue Tide|The Hill|Bronze Raven|The Weaver",
 "of the Island School|of the Sea Court|of the Hill Circuit|of the Torc Guild|of the Western Games",
 "Brittonic and Romano-British contact traditions, with fictional personal-name reconstructions where necessary and translated bynames.")
pool("sarmatians",
 "Amage|Tamera|Amazara|Zareta|Adera|Arpata|Satara|Mithraya|Rhoxana|Tamira|Astarina|Artazara|Ardava|Spadara|Gatala|Zorina|Taira|Farnaya|Arima|Saitara|Raspara|Tirina|Roxara|Spara|Amaqira|Amastra|Aritha|Zorana|Vardira",
 "Spadines|Gatalus|Pharzoios|Inismeos|Zorsines|Itaz|Arifarnes|Tasius|Rasparaganus|Saitapharnes|Farzo|Aspak|Arsaran|Zoram|Sparan|Farnak|Tairak|Ardar|Gotar|Raskara|Taxa|Spadak|Zarin|Artavar|Arax|Raspar|Saitar|Arsamak|Aspafar|Mithrakan",
 "Steppe Laurel|Turquoise Horse|The Rider|Gold Antler|The Plains|White Banner|Iron Ring|The Wanderer",
 "of the Steppe Court|of the Golden Clasp School|of the River Route|of the Azure Circuit|of the Horse Games",
 "Sarmatian and Iranian steppe name elements alongside explicitly creative compounds; women's records are uneven, so the roster uses respectful fictional reconstructions rather than modern national surnames.")
assert set(POOLS)==set(NATIONS)
names={"pool_policy":"strict","pools":POOLS,
       "first":uniq([x for d in POOLS.values() for x in d["first"]]),"first_female":uniq([x for d in POOLS.values() for x in d["first_female"]]),
       "first_male":uniq([x for d in POOLS.values() for x in d["first_male"]]),
       "last":uniq([x for d in POOLS.values() for x in d["last"]]),"alias":uniq([x for d in POOLS.values() for x in d["alias"]])}
write("names",names,OUT.parent/"names")

# Weight lists express ART DIRECTION, not population genetics. Every nation
# permits a broad range of skin tones, hair and eye colors. Culture-specific
# costume, jewelry, ornament and origins carry most visual identity.
def opts(*args):return [{"value":x if isinstance(x,str) else x[0],"weight":1 if isinstance(x,str) else x[1]} for x in args]
SKINS=["very fair skin","light skin","light olive skin","medium olive skin","warm tan skin","medium brown skin","deep brown skin","rich dark brown skin"]
HAIR=["black","dark brown","chestnut brown","light brown","dark blond","red brown","silver grey"]
EYES=["dark brown","brown","hazel","grey","green","blue"]
def weights(options,values):return [{"value":x,"weight":w} for x,w in zip(options,values)]
# Broad overlaps, intentionally nonzero variation in every weighted list.
REG={
 "romans":([4,8,17,25,24,16,5,1],[27,30,19,10,6,3,5],[23,28,21,10,10,8],
 ["Rome","Ostia","Capua","Pompeii","Ravenna","Ariminum","Neapolis","Mediolanum"],
 ["undyed linen tunic with crimson woven trim","short belted wool tunic and folded cloak","sand-colored training tunic with dark red edging"],
 ["short swept curls","tied-back dark curls","low braided bun","neatly parted cropped hair","loose shoulder-length waves"],
 ["bronze fibula","glass-bead necklace","plain bronze ring","small laurel medallion"],
 ["crimson laurel pattern","bronze eagle ornament","geometric red and white edging"],
 ["plain linen training headband","bronze crested arena helmet","no headwear"],"Roman-style bronze and leather arena protection with simple woven trim"),
 "greeks":([3,8,20,26,23,14,5,1],[30,31,16,10,5,3,5],[24,29,20,10,9,8],
 ["Athens","Korinthos","Sparta","Rhodes","Thessalonike","Ephesos","Smyrna","Pergamon","Delos"],
 ["light linen chiton and simple belt","warm ivory short tunic with blue meander trim","wool himation draped over arena clothing"],
 ["tied-back curly hair","short textured curls","low coiled braid","neatly combed waves","shoulder-length gathered waves"],
 ["small olive wreath pin","hammered bronze bracelet","simple glass pendant","engraved bronze clasp"],
 ["olive-leaf border","blue meander trim","ivory geometric embroidery"],
 ["simple cloth fillet","bronze rounded arena headguard","no headwear"],"bronze and linen-inspired athletic guard with Greek-style geometric ornament"),
 "germanic_tribes":([27,29,16,12,8,5,2,1],[14,20,15,20,20,7,4],[12,18,18,18,15,19],
 ["Rhine market town","Elbe valley","Weser crossing","Danube frontier village","North Sea coastal settlement","Thuringian woodland settlement","Upper Rhine hills","Ems valley"],
 ["woven wool tunic with blue-grey trim","simple wool cloak fastened by bronze brooch","undyed trousers and belted wool training garment"],
 ["shoulder-length gathered hair","side-tied practical braid","short natural crop","low woven braid","loosely tied waves"],
 ["bronze spiral brooch","amber bead necklace","plain bronze arm ring","simple iron clasp"],
 ["oak-leaf woven border","amber bead motif","blue-grey woven geometric band"],
 ["wool headband","simple quilted cloth cap","no headwear"],"wool and leather protective garments accented with bronze fittings"),
 "gauls":([15,23,19,18,14,8,2,1],[17,25,20,18,11,5,4],[16,23,24,13,12,12],
 ["Lugdunum","Bibracte","Arelate","Nemausus","Massalia","Avaricum","Rhône valley","Sequana valley","Atlantic market town"],
 ["check-pattern wool tunic with leather belt","dyed woven cloak and practical linen underlayer","rust-red belted garment with bronze clasp"],
 ["short wavy crop","long hair tied at nape","simple woven braid","shoulder-length curls","low braided bun"],
 ["bronze torc","enamel-inlaid brooch","hammered armlet","small spiral pendant"],
 ["spiral enamel ornament","woven checks in ochre and green","flowing bronze knot motif"],
 ["wool cloth band","simple bronze arena helmet","no headwear"],"leather and bronze arena guard with decorative curved metal fittings"),
 "thracians":([8,15,20,24,20,9,3,1],[25,28,20,13,7,3,4],[21,26,22,12,10,9],
 ["Philippopolis","Serdica","Odessos","Mesambria","Balkan mountain village","Strymon valley","Hebros river valley","Black Sea shore"],
 ["woven tunic with red ornamental edging","belted linen and wool garment with patterned cloak","short layered arena clothing with bronze clasp"],
 ["wavy shoulder-length tied hair","short curls","low braided knot","neatly gathered braid","short natural waves"],
 ["bronze horse-shaped pin","engraved silver bracelet","small circular rosette pendant","colored glass beads"],
 ["silver horse motif","deep-red geometric fringe","small bronze rosette"],
 ["woven headband","crested bronze arena guard","no headwear"],"bronze and padded textile arena guard with geometric decoration"),
 "numidians":([1,3,8,19,31,24,11,3],[42,32,12,5,2,1,6],[42,34,13,5,3,3],
 ["Cirta","Hippo Regius","Theveste","Thugga","Bagradas valley","Atlas foothills","Mediterranean port","Inland caravan settlement"],
 ["lightweight linen tunic with indigo woven sash","sand-colored belted training garment and draped wool mantle","ochre wrap over short protective tunic"],
 ["closely cropped curls","short natural textured hair","tied-back curls","neatly gathered braids","coiled low bun"],
 ["bronze rosette clasp","indigo glass beads","small copper bracelet","engraved silver ring"],
 ["indigo and ochre woven stripe","bronze rosette border","geometric lozenge trim"],
 ["linen training headwrap","simple woven headband","no headwear"],"light linen and leather arena protection with indigo or ochre textile accents"),
 "egyptians":([1,4,12,23,30,21,7,2],[43,31,12,5,2,1,6],[40,34,15,5,3,3],
 ["Alexandria","Memphis","Thebes","Fayum oasis","Pelusium","Antinoopolis","Coptos","Nile delta village","Upper Nile trading port"],
 ["white linen tunic with colored vertical bands","short practical linen training tunic and woven sash","layered linen garment with turquoise and ochre accents"],
 ["short dark curls","low tied curls","gathered corkscrew curls","neat braided bun","closely cropped hair"],
 ["faience bead collar","crescent-shaped pendant","small gold-tone bracelet","glass-bead necklace"],
 ["lotus border","turquoise glazed ornament","woven vertical clavi"],
 ["simple linen headband","light cloth headwrap","no headwear"],"padded linen and leather arena guard with Nile-inspired decorative trim"),
 "nubians":([1,1,3,7,16,29,29,14],[54,25,8,3,1,1,8],[54,28,10,4,2,2],
 ["Meroe","Napata","Faras","Nile cataract settlement","Nubian river valley","Kushite trade settlement","Upper Nile market town","Blue Nile route"],
 ["colorful woven textile sash over light linen garment","short linen training tunic with geometric red and ochre trim","layered dyed cloth with protective leather straps"],
 ["short natural tightly curled hair","closely cropped textured hair","gathered small braids","coiled tied-back hair","low braided knot"],
 ["bronze arm ring","ram-shaped bronze pendant","colored faience beads","copper alloy bangle"],
 ["gold-tone ram motif","colored inlay rosette","geometric red and bronze woven band"],
 ["simple cloth headband","light woven headwrap","no headwear"],"woven textile and light leather arena protection with small bronze ornament"),
 "parthians":([3,7,19,27,25,14,4,1],[34,30,18,8,4,1,5],[28,29,21,10,7,5],
 ["Ctesiphon","Seleucia","Nisa","Hatra","Rhagae","Ecbatana","Upper Tigris market","Zagros foothills","Eastern caravan settlement"],
 ["belted long-sleeved tunic with geometric edging","embroidered tunic and loose trousers","short arena tunic with plum woven stripe"],
 ["neatly gathered wavy hair","short thick curls","shoulder-length tied-back waves","coiled braid","short brushed hair"],
 ["gold-tone rosette clasp","garnet-colored bead pendant","turquoise-inlaid bronze fitting","small hoop earrings"],
 ["gold rosette border","turquoise and garnet inlay pattern","embroidered geometric hem"],
 ["woven cloth cap","simple headband","no headwear"],"belted textile and scale-inspired arena guard with eastern geometric ornament"),
 "iberians":([5,12,20,24,21,13,4,1],[29,30,20,10,6,2,3],[24,29,21,10,9,7],
 ["Tarraco","Emporion","Saguntum","Corduba","Carthago Nova","Ebro valley","Guadalquivir market","Iberian mountain settlement","Atlantic coast"],
 ["short woven wool tunic and decorated belt","terracotta-colored linen garment with bronze clasp","layered cream training tunic with patterned mantle"],
 ["short wavy hair","neatly gathered braid","tied-back dark curls","shoulder-length waves","low coiled bun"],
 ["bronze sun disk pendant","small silver fibula","hammered bronze bangle","glass bead strand"],
 ["bronze sun disk","flowing geometric curves","terracotta-red woven trim"],
 ["linen headband","simple cloth cap","no headwear"],"bronze and leather arena guard with curving decorative motifs"),
 "britons":([24,26,18,13,10,6,2,1],[17,21,16,19,15,7,5],[14,20,19,17,14,16],
 ["Londinium","Camulodunum","Verulamium","Silchester","Wessex hill settlement","Thames valley","Western coastal market","Northern river crossing"],
 ["woven wool cloak and belted tunic","checked wool training garment with enamel clasp","short linen undergarment and practical green wool mantle"],
 ["short natural waves","tied shoulder-length hair","braided hair at nape","low braided bun","short cropped curls"],
 ["bronze torc","enamel-paneled brooch","copper arm ring","small amber glass pendant"],
 ["curved enamel ornament","sea-green woven checks","spiral torc relief"],
 ["simple cloth headband","woven wool cap","no headwear"],"padded wool and leather arena guard with enamel-decorated bronze fittings"),
 "sarmatians":([5,10,20,25,23,12,4,1],[30,27,20,12,5,2,4],[24,27,22,12,8,7],
 ["Lower Don settlement","Pontic steppe camp","Caucasus trade post","Black Sea caravan port","Dnieper route","Lower Volga market","Eastern Danube frontier","Azov shore"],
 ["belted wool tunic with patterned hem and loose trousers","short arena garment over fitted woven layers","light coat with bronze animal-shaped clasp"],
 ["tied-back shoulder-length hair","short practical waves","woven braid","low bound knot","short thick curls"],
 ["turquoise-inlaid clasp","gold-tone animal-form pendant","small bronze armlet","colored glass bead necklace"],
 ["coiled animal relief","turquoise and red stone inlay","gold-tone geometric trim"],
 ["woven cloth cap","plain padded headband","no headwear"],"belted textile and layered leather arena guard with small animal-form fittings"),
}
assert set(REG)==set(NATIONS)
app=old("appearance")
# Eliminate modern appearance fields/values from the new setting; legacy key
# shape remains compatible with editing/portable data.
app["origin"]=opts("an arena town")
app["skin"]=opts(*SKINS);app["hair_color"]=opts(*HAIR);app["eye_color"]=opts(*EYES)
app["hair_texture"]=opts("straight","wavy","curly","tightly curled")
app["hair_length"]=opts("shaved","cropped","short","medium","shoulder-length","long")
app["hairstyle"]=opts("short natural hair","tied-back curls","low braid","coiled bun","bald")
app["facial_hair"]=opts(("clean shaven",6),("short natural beard",3),("neatly trimmed full beard",2),("short moustache",1),("small chin beard",1))
app["clothes"]=opts("short linen training tunic","belted wool garment","padded cloth arena clothing")
app["accessory"]=opts("bronze clasp","plain leather belt","small fabric cord","none")
app["piercing"]=opts(("none",4),("small bronze hoop earrings",1))
app["tattoo"]=opts(("none",7),("small faded decorative mark",1))
app["scar"]=opts(("none",4),("small healed scar on brow",1),("faint healed cheek scar",1))
app["personality"]=opts("disciplined","quietly determined","competitive","patient","generous","wry","reflective","pragmatic","resolute","playful","steadfast","curious","reserved","considerate")
app["headwear"]=opts("simple linen headband","bronze arena helmet","no headwear")
app["armor_style"]=opts("padded textile arena guard","bronze and leather arena protection","light practical arena protection")
app["ornament"]=opts("plain bronze pendant","colored glass beads","simple arm bracelet","none")
app["cultural_symbol"]=opts("simple geometric trim","plain cloth","bronze rosette")
app["facial_expression"]=opts("composed expression","gentle smile","focused expression","calm confident gaze","thoughtful expression","competitive grin")
app["training_background"]=opts("voluntary arena athlete","travelling exhibition competitor","former caravan attendant","veteran school trainee","former city athlete","artisan seeking a new livelihood","traditional festival competitor","experienced school mentor","newly recruited adult athlete")
app["motivation"]=opts("earn a respected reputation","support family and chosen companions","prove disciplined teamwork","master a demanding athletic discipline","represent a home community","earn a comfortable independent livelihood","win an honest tournament","mentor younger adult competitors","travel between celebrated arena schools","build a new life through training")
write("appearance",app)

# Optional species layer is used as a reusable profile mechanism. Every
# affiliation is HUMAN; visual forms have no supernatural traits or innate
# resistance offsets. Everyone can choose every class.
species={}
for fid,name,de,*_ in N:
    sk,ha,ey,origins,clothes,hairs,ornaments,symbols,headwear,armor=REG[fid]
    species[fid]={"name":name+" (human)","species":"human","name_pool":fid,
                  "allowed_classes":CLS,"resistances":{},"status_resistances":{},"actual_age_max":100,
                  "appearance":{
                    "skin":weights(SKINS,sk),"hair_color":weights(HAIR,ha),"eye_color":weights(EYES,ey),
                    "origin":opts(*origins),"clothes":opts(*clothes),"hairstyle":opts(*hairs),
                    "facial_hair":opts(("clean shaven",6),("short natural beard",3),("neatly trimmed full beard",2),("short moustache",1),("small chin beard",1)),
                    "ornament":opts(*ornaments),"accessory":opts(*ornaments,"none"),"cultural_symbol":opts(*symbols),
                    "headwear":opts(*headwear),"armor_style":opts(armor),
                  },
                  "subtypes":[
                    {"id":"local_school","name":"Local school athlete","weight":6,"forms":opts("arena athlete"),"traits":"A trained adult competitor familiar with the arena circuit of the home region.","appearance":{},"resistances":{}},
                    {"id":"travelled_school","name":"Travelling school athlete","weight":3,"forms":opts("arena athlete"),"traits":"An adult arena athlete who has travelled and trained with several different schools.","appearance":{"training_background":opts("travelling exhibition competitor","traditional festival competitor","experienced school mentor")},"resistances":{}},
                    {"id":"cosmopolitan","name":"Cosmopolitan athlete","weight":1,"forms":opts("arena athlete"),"traits":"An adult arena athlete from a culturally diverse trade community, with a personal identity shaped by several traditions.","appearance":{"skin":opts(*SKINS),"hair_color":opts(*HAIR),"eye_color":opts(*EYES),"training_background":opts("former caravan attendant","voluntary arena athlete","artisan seeking a new livelihood")},"resistances":{}}
                  ]}
write("species",species)

# Engine-compatible status IDs, configured as abstract arena stamina/guard
# mechanics. No magic, spells, modern technology or graphic violence.
st=old("status_effects")
rename={"regeneration":"Second Wind","shielded":"Raised Guard","temporary_immunity":"Steady Resolve","suppressed":"Pressed Rhythm",
        "healing_reduction":"Recovery Suppressed","inspired":"Inspired Formation","silenced":"Interrupted Rhythm"}
for x in st:
    x["name"]=rename.get(x["id"],x["name"])
    if x["id"] in {"bleeding","burning","poisoned"}:
        x["damage_type"]={"bleeding":"bleeding","burning":"fire","poisoned":"poison"}[x["id"]]
        # Lower sustained losses than the horror module, appropriate to an
        # arena competition with lower HP and greater gear occupancy.
        x["dot"]={"bleeding":.043,"burning":.048,"poisoned":.037}[x["id"]]
    if x["id"]=="regeneration":x["hot"]=.048
def status(id,name,kind,mods=None,**kw):
    d=dict(id=id,name=name,kind=kind,mods=mods or {},dot=0,hot=0,stack=1);d.update(kw);return d
st.extend([
 status("guarded","Guarded","positive",{"damage_taken":-.18}),
 status("fortified","Fortified","positive",{"defense":.22}),
 status("rally","Rally","positive",{"attack":.11,"initiative":.10}),
 status("frenzy","Contest Frenzy","positive",{"attack":.18,"crit":.07,"defense":-.07}),
 status("vulnerable","Vulnerable","negative",{"damage_taken":.18}),
 status("off_balance","Off Balance","negative",{"evasion":-.09,"initiative":-.13}),
 status("steady_breath","Steady Breath","positive",hot=.04),
 status("marked","Marked","negative",{"defense":-.13,"accuracy":-.08}),
 status("winded","Winded","negative",{"initiative":-.12,"ap":-1}),
 status("brace","Brace","positive",{"damage_taken":-.10},reflect=.09),
 status("roused","Roused","positive",{"accuracy":.09,"crit":.07}),
])
for x in st:
    parts=[f"{k.replace('_',' ')} {v:+.0%}" if k!="ap" else f"action points {v:+d}" for k,v in x["mods"].items()]
    if x["dot"]:parts.append(f"{x['dot']:.1%} maximum stamina/HP loss each turn ({x.get('damage_type','pressure')})")
    if x["hot"]:parts.append(f"recovers {x['hot']:.1%} maximum stamina/HP each turn")
    for flag,txt in {"stun":"next turn denied; shared guard prevents consecutive control","silence":"only basic arena action and rest are allowed","disarm":"slashing, piercing and projectile skill actions disabled","immunity":"temporarily resists negative statuses","shield":"abstract guard marker","counter":"chance for a scoring response"}.items():
        if x.get(flag):parts.append(txt)
    if x.get("reflect"):parts.append(f"returns {x['reflect']:.0%} direct pressure as abstract guard response, bounded")
    if x.get("stack",1)>1:parts.append(f"maximum {x['stack']} stacks")
    x["description"]=x["name"]+": "+("; ".join(parts) or "special contest condition")
    x["icon_prompt"]=f"{x['name']} represented by a simple bronze relief symbol on neutral sandstone-grey, distinct clean centered arena condition icon, no lettering or graphic violence"
write("status_effects",st)

# Distinct, authored fictional moves. Abstract RPG effects, no practical
# descriptions of fighting technique, injury targets or weapon construction.
# D=abstract damage, S=condition, H=recovery, B=guard capacity.
def D(power,typ,**kw):return dict(op="damage",power=power,type=typ,**kw)
def S(id,dur,ch=1,**kw):return dict(op="status",status=id,duration=dur,chance=ch,**kw)
def H(power,**kw):return dict(op="heal",power=power,**kw)
def B(power,**kw):return dict(op="shield",power=power,**kw)
def op(kind,power,**kw):return dict(op=kind,power=power,**kw)
def P(stat,power):return op("passive_mod",power,stat=stat)
def T(typ,power):return op("passive_type",power,type=typ)
AB=[];DE={}
st_names={x["id"]:x["name"] for x in st}
st_de={
 "bleeding":"Blutung","burning":"Brennen","poisoned":"Vergiftet","stunned":"Benommen","silenced":"Rhythmus unterbrochen","disarmed":"Entwaffnet",
 "weakened":"Geschwächt","exposed":"Entblößt","exhausted":"Erschöpft","slowed":"Verlangsamt","intimidated":"Eingeschüchtert","suppressed":"Unter Druck",
 "reduced_accuracy":"Verringerte Treffsicherheit","reduced_defense":"Verringerte Verteidigung","healing_reduction":"Verringerte Erholung",
 "regeneration":"Zweiter Atem","increased_attack":"Erhöhter Angriff","increased_defense":"Erhöhte Verteidigung","increased_accuracy":"Erhöhte Präzision",
 "increased_evasion":"Erhöhtes Ausweichen","increased_initiative":"Erhöhte Initiative","critical_bonus":"Erhöhte Krit.-Chance","resistance_bonus":"Erhöhte Resistenz",
 "protected":"Geschützt","focused":"Fokussiert","inspired":"Inspirierte Formation","shielded":"Erhobene Deckung","counterattack":"Konter","temporary_immunity":"Gefasste Entschlossenheit",
 "guarded":"Gedeckt","fortified":"Gefestigt","rally":"Sammeln","frenzy":"Wettkampfrausch","vulnerable":"Verwundbar","off_balance":"Aus dem Gleichgewicht",
 "steady_breath":"Ruhiger Atem","marked":"Markiert","winded":"Außer Atem","brace":"Gestützt","roused":"Angespornt",
}
d_de={"slashing":"Hieb","piercing":"Stich","blunt":"Wucht","projectile":"Fernkampf","unarmed":"Unbewaffnet","fire":"Feuer","poison":"Gift","bleeding":"Blutung"}
stat_de={"hp":"LP","attack":"Angriff","defense":"Verteidigung","initiative":"Initiative","accuracy":"Treffsicherheit","evasion":"Ausweichen",
         "crit":"Kritische Trefferchance","crit_damage":"Kritischer Schaden","status_accuracy":"Statustrefferchance","status_resistance":"Statusresistenz",
         "resistance":"Resistenz","damage_taken":"Erlittener Schaden","healing":"Erholung","ap":"Ausdauer"}
def effect_text(e,de=False):
    kind=e["op"]
    tail=" (selbst)" if de and e.get("to")=="self" else " (self)" if e.get("to")=="self" else ""
    if kind=="damage":
        typ=d_de[e["type"]] if de else e["type"].title()
        base=f"{typ}{'schaden' if de else ' pressure'} ×{e['power']:g}"
        extra=[]
        pairs=[("pierce","Verteidigung ignoriert" if de else "defense bypass"),("crit_bonus","zusätzliche Krit.-Chance" if de else "extra critical chance"),
               ("execute","Bonus unter 30% Ziel-LP" if de else "bonus below 30% target stamina"),("hurt_bonus","Bonus durch fehlende eigene LP" if de else "bonus with own missing stamina")]
        for k,txt in pairs:
            if k in e:extra.append(f"{e[k]:.0%} {txt}")
        if e.get("status_bonus"):
            x=e["status_bonus"];extra.append(f"+{x['power']:.0%} "+("bei " if de else "against ")+(st_de if de else st_names)[x["status"]])
        return base+(" ("+", ".join(extra)+")" if extra else "")+tail
    if kind=="status":
        name=(st_de if de else st_names)[e["status"]]
        return f"{name} "+(f"für {e['duration']} Züge ({e.get('chance',1):.0%} Grundchance)" if de else f"for {e['duration']} turns ({e.get('chance',1):.0%} base chance)")+tail
    if kind in ("heal","shield","revive","survive","round_heal","opening_shield"):
        words={"heal":"Erholt" if de else "Recover","shield":"Deckung von" if de else "Guard",
               "revive":"Zurück in den Wettkampf mit" if de else "Return to contest with","survive":"Übersteht einmaliges Ausscheiden mit" if de else "Avoid one elimination at",
               "round_heal":"Erholt pro Zug" if de else "Recover each turn","opening_shield":"Startdeckung von" if de else "Opening guard of"}
        return f"{words[kind]} {e['power']:.0%} "+("max. LP" if de else "maximum stamina/HP")+tail
    if kind=="passive_mod":return f"{e['power']:+.0%} "+(stat_de[e["stat"]] if de else e["stat"].replace("_"," "))
    if kind=="passive_type":return f"+{e['power']:.0%} "+(d_de[e["type"]]+"schaden" if de else e["type"]+" pressure")
    words={"counter":("Konterchance","response chance"),"passive_reflect":("abstrakter Deckungskonter","guard pressure response"),
           "team_attack":("Teamangriffsbonus","team attack bonus")}
    if kind in words:return f"{e['power']:.0%} {words[kind][0 if de else 1]}"
    words={"cleanse":("Negative Zustände entfernen","remove negative conditions"),"dispel":("Positive Zustände entfernen","remove positive conditions"),
           "ap":("Aktionspunkte gewähren","grant action points"),"drain_ap":("Aktionspunkte entziehen","drain action points"),"kill_ap":("Aktionspunkte nach Ausscheiden eines Gegners","action points on rival elimination")}
    return f"{words.get(kind,(kind,kind))[0 if de else 1]} ×{e['power']:g}"+tail
def add(cls,name,de,category,target,rank,ap,cd,anim,fx,flavor,factions=None):
    aid="ae_"+re.sub("[^a-z0-9]+","_",name.lower()).strip("_")
    assert aid not in {x["id"] for x in AB},aid
    for e in fx:
        # Modest role normalization after mixed-team paired simulations.
        # Support/control still rely on distinct mechanics, while heavy
        # defenders cannot make the rest of the cast redundant.
        if e["op"]=="damage":
            scale={"retiarius":1.12,"tactician":1.105,"bestiarius":1.08,"dimachaerus":1.09}.get(cls,1.)
            e["power"]=round(e["power"]*scale,3)
        if e["op"] in ("shield","opening_shield"):
            e["power"]=round(e["power"]*{"murmillo":.86,"provocator":.80}.get(cls,1.),3)
        if cls=="provocator" and e["op"] in ("counter","passive_reflect"):
            e["power"]=round(e["power"]*.78,3)
        if e["op"]=="status" and e["duration"]==1 and (target=="self" or e.get("to")=="self"):e["duration"]=2
    tags=classes[CLS.index(cls)]["tags"] if cls else ["focus","support"]
    description=flavor+" "+"; ".join(effect_text(e) for e in fx)+"."
    row=dict(id=aid,name=name,description=description,category=category,target=target,rank=rank,level=1,
             ap=ap,cooldown=cd,max_level=5,accuracy=.94,critical=True,effects=fx,tags=tags,classes=[cls] if cls else [],
             factions=factions or NATIONS,weight=1 if cls else .75,icon=category,animation=anim,
             icon_prompt=f"{name}: {flavor} Single centered {anim} bronze-relief arena ability pictogram on a neutral grey sandstone background, no letters or graphic violence")
    AB.append(row);DE[name]=de;DE[description]=de+": "+"; ".join(effect_text(e,True) for e in fx)+"."
def rows(cls,data):
    for row in data:add(cls,*row)
def passive(name,de,rank,anim,fx,flavor):return (name,de,"passive","self",rank,0,0,anim,fx,flavor)

rows("murmillo",[
 ("Shieldbreaker","Schildbrecher","direct","enemy",1,1,1,"blunt",[D(.99,"blunt",pierce=.18)],"An emphatic arena exchange breaks through a rival's guard."),
 ("Bronze Challenge","Bronzeherausforderung","direct","enemy",1,1,1,"slashing",[D(.90,"slashing"),B(.055,to="self")],"A confident challenge builds a little defensive momentum."),
 passive("Heavy Footing","Schwerer Stand",1,"guard",[P("defense",.07)],"A steady posture preserves endurance."),
 ("Iron Wall","Eiserne Mauer","buff","self",2,2,2,"guard",[B(.22),S("fortified",2)],"A firm defensive stance steadies the contestant."),
 ("Raised Crested Guard","Erhobene Helmzier-Deckung","support","ally",2,2,2,"guard",[B(.20),S("guarded",1)],"A disciplined partner helps an ally reset their guard."),
 ("Bronze Reverberation","Bronzehall","area","all_enemies",3,3,3,"blunt",[D(.66,"blunt"),S("off_balance",2,.56)],"A vigorous contest sequence disrupts the opposing team's rhythm."),
 passive("Laurel Under Weight","Lorbeer unter Last",3,"guard",[P("hp",.055),op("opening_shield",.09)],"Repeated practice builds steady defensive reserves."),
 ("Heavy Assault","Schwerer Ansturm","direct","enemy",3,2,2,"slashing",[D(1.28,"slashing",hurt_bonus=.25)],"Stored momentum becomes one decisive scoring action."),
 ("Unyielding Formation","Unnachgiebige Formation","support","all_allies",4,3,3,"formation",[B(.105),S("increased_defense",1)],"A shared formation gives each companion an orderly respite."),
 ("Press the Standard","Standarte unter Druck","direct","enemy",4,3,3,"blunt",[D(1.31,"blunt"),S("winded",2,.68)],"The opponent's rhythm falters during a taxing arena exchange."),
 passive("Bronze Core","Bronzekern",4,"guard",[P("resistance",.045),P("attack",.055)],"Hard-earned practice builds composed pressure."),
 ("Crested Rebuke","Tadel der Helmzier","direct","enemy",5,3,3,"counter",[D(1.43,"slashing",status_bonus={"status":"vulnerable","power":.26}),S("counterattack",1,to="self")],"The contestant capitalizes on a loose rival rhythm."),
 ("Stand with the Banner","Stand unter der Fahne","support","random_allies",5,3,3,"formation",[B(.20),op("cleanse",1)],"Two companions recover a coordinated guard."),
 ("The Great Bronze Wall","Die große Bronzemauer","buff","self",6,4,4,"guard",[B(.29),S("protected",2),H(.10)],"A famous defensive stance gives the athlete room to recover."),
 ("Champion of the Crest","Champion der Helmzier","direct","enemy",6,4,4,"slashing",[D(1.78,"slashing",pierce=.25),S("weakened",2,.68)],"A celebrated heavy contest action earns the crowd's approval."),
 passive("Unbroken Bronze","Ungebrochene Bronze",6,"guard",[op("survive",.14),P("defense",.055)],"The contestant can recover from one near elimination."),
])

rows("thraex",[
 ("Swift Riposte","Schnelle Riposte","direct","enemy",1,1,1,"slashing",[D(1.01,"slashing",crit_bonus=.08)],"A quick scoring exchange wins the initiative."),
 ("Sand Compass","Sandkompass","direct","enemy",1,1,1,"dust",[D(.88,"blunt"),S("increased_evasion",1,to="self")],"A light contest flourish rearranges the pace."),
 passive("Agile Laurel","Wendiger Lorbeer",1,"dust",[P("evasion",.045)],"Practice preserves agile recovery."),
 ("Merciless Duel","Unerbittliches Duell","direct","enemy",2,2,2,"slashing",[D(1.20,"slashing",execute=.30)],"The duelist presses a tiring rival's contest rhythm."),
 ("Crescent of Thrace","Thrakische Sichel","direct","enemy",2,2,2,"slashing",[D(1.12,"slashing",pierce=.19),S("off_balance",1,.58)],"A curved bronze emblem accompanies a precise scoring exchange."),
 ("Two Circles","Zwei Kreise","area","random_enemies",3,3,3,"slashing",[D(.99,"slashing",crit_bonus=.11)],"Two brief exchanges enliven the contest."),
 passive("Measured Agility","Gemessene Wendigkeit",3,"dust",[P("initiative",.065),P("crit",.04)],"A calm, agile performer sees changing rhythms."),
 ("Parma Rhythm","Parma-Rhythmus","buff","self",3,2,3,"guard",[B(.16),S("counterattack",2)],"The small shield becomes a symbol of composure."),
 ("Silver Applause","Silberner Applaus","direct","enemy",4,3,3,"slashing",[D(1.36,"slashing",crit_bonus=.16),S("marked",1,.60)],"A crisp scored action wins the spectators' attention."),
 ("Evasive Cadence","Ausweichrhythmus","debuff","enemy",4,3,3,"dust",[D(1.15,"blunt"),S("reduced_accuracy",2,.71),S("roused",1,to="self")],"A clever exhibition rhythm unsettles the rival."),
 passive("Duelist's Bearing","Haltung des Duellanten",4,"counter",[P("crit_damage",.10),op("counter",.12)],"Repeated duels create a steady response."),
 ("Scarlet Crescent","Scharlachrote Sichel","direct","enemy",5,3,3,"slashing",[D(1.44,"slashing",status_bonus={"status":"off_balance","power":.33})],"An uneven contest rhythm rewards the duelist's precision."),
 ("Twin Ripostes","Doppelte Riposte","direct","enemy",5,3,3,"counter",[D(.79,"slashing",crit_bonus=.10),D(.78,"blunt")],"Two short scoring responses follow the same challenge."),
 ("Final Cadence","Letzter Rhythmus","direct","enemy",6,4,4,"slashing",[D(1.79,"slashing",crit_bonus=.17,execute=.32)],"A practiced final performance holds the crowd's attention."),
 ("The Dancing Crest","Die tanzende Helmzier","area","random_enemies",6,4,4,"dust",[D(1.12,"slashing"),S("off_balance",2,.65),S("increased_evasion",1,to="self")],"A lively sequence crosses between two rivals."),
 passive("Thracian Grace","Thrakische Anmut",6,"counter",[P("evasion",.055),P("crit",.06)],"A school's disciplined movement retains its grace."),
])

rows("retiarius",[
 ("Net Cast","Netzwurf","debuff","enemy",1,1,1,"net",[D(.86,"blunt"),S("slowed",2,.74)],"A stylized net symbol slows the rival's contest rhythm."),
 ("Measured Reach","Gemessene Reichweite","direct","enemy",1,1,1,"piercing",[D(1.03,"piercing")],"A measured scoring action keeps the arena exchange orderly."),
 passive("Open Sand","Offener Sand",1,"dust",[P("initiative",.055),P("status_accuracy",.035)],"The contestant is familiar with large arenas."),
 ("Broken Rhythm","Gebrochener Rhythmus","control","enemy",2,2,3,"net",[D(.97,"blunt"),op("drain_ap",1),S("off_balance",2,.67)],"The rival temporarily loses contest momentum."),
 ("Trident Emblem","Dreizack-Emblem","direct","enemy",2,2,2,"piercing",[D(1.23,"piercing",pierce=.22)],"A bronze trident motif punctuates a scoring action."),
 ("Wide Mesh","Weite Maschen","debuff","all_enemies",3,3,3,"net",[D(.65,"blunt"),S("slowed",2,.72)],"A broad stylized mesh briefly slows the opposing field."),
 passive("Netkeeper","Netzhüter",3,"net",[P("status_accuracy",.065),P("evasion",.035),P("attack",.035)],"The performer has practiced orderly control routines."),
 ("Crossed Currents","Gekreuzte Strömungen","area","random_enemies",3,3,3,"piercing",[D(.99,"piercing"),S("exposed",1,.45)],"Two rivals contend with the changing arena rhythm."),
 ("Arena Controller","Arena-Kontrolleur","control","enemy",4,3,3,"net",[D(1.20,"blunt"),S("stunned",1,.72)],"A contest restriction briefly denies one rival action."),
 ("Tidal Pace","Gezeitenrhythmus","buff","all_allies",4,3,3,"formation",[S("increased_initiative",2),op("ap",1)],"A trained team moves with renewed coordination."),
 passive("Distance Judgment","Distanzgefühl",4,"piercing",[P("accuracy",.055),T("piercing",.08)],"Distance awareness strengthens precision."),
 ("Marked Contestant","Markierter Teilnehmer","direct","enemy",5,3,3,"piercing",[D(1.47,"piercing",status_bonus={"status":"marked","power":.35}),S("off_balance",1,.56)],"A marked arena target creates a clear scoring opportunity."),
 ("Frayed Rhythm","Ausgefranster Rhythmus","control","random_enemies",5,4,4,"net",[D(.98,"blunt"),S("silenced",1,.69),op("drain_ap",1)],"Two rival rhythms become briefly restricted."),
 ("Master of the Mesh","Meister der Maschen","area","all_enemies",6,4,4,"net",[D(.79,"blunt"),S("winded",2,.65),S("exposed",1,.50)],"A famous controller changes the flow of the contest."),
 ("Trident Laurel","Dreizack-Lorbeer","direct","enemy",6,4,4,"piercing",[D(1.76,"piercing",pierce=.28),S("stunned",1,.62)],"A celebrated scoring sequence interrupts a rival's momentum."),
 passive("Sand Current","Sandströmung",6,"dust",[P("initiative",.075),P("status_accuracy",.07)],"The athlete adapts to changing contests with calm speed."),
])

rows("secutor",[
 ("Rounded Crest","Runde Helmzier","direct","enemy",1,1,1,"blunt",[D(.95,"blunt"),B(.05,to="self")],"A disciplined sequence preserves a little guard."),
 ("Chase the Laurel","Jagd nach dem Lorbeer","direct","enemy",1,1,1,"slashing",[D(.93,"slashing"),S("weakened",1,.55)],"The rival's pace falters during a steady contest exchange."),
 passive("Patient Advance","Geduldiger Vormarsch",1,"guard",[P("defense",.075)],"The athlete relies on calm defensive practice."),
 ("Unbroken Guard","Ungebrochene Deckung","buff","self",2,2,2,"guard",[B(.23),S("guarded",2)],"A resilient stance preserves contest stamina."),
 ("Close Ranks","Reihen schließen","support","ally",2,2,2,"formation",[B(.20),S("fortified",1)],"A companion receives a brief protective formation."),
 ("Steady Pursuit","Stetige Verfolgung","area","all_enemies",3,3,3,"dust",[D(.64,"blunt"),S("slowed",2,.61)],"A determined group exchange slows the rival side."),
 passive("Polished Helm","Polierter Helm",3,"guard",[op("opening_shield",.13),P("status_resistance",.04)],"Careful preparation provides an opening reserve."),
 ("Protective Response","Schützende Antwort","direct","enemy",3,2,2,"counter",[D(1.19,"slashing"),S("counterattack",1,to="self")],"A trained response keeps the contest's pressure in check."),
 ("Iron Procession","Eiserne Prozession","support","all_allies",4,3,3,"formation",[B(.11),S("guarded",1)],"A brief formation shelter protects every companion."),
 ("Pressing Contest","Drängender Wettkampf","control","enemy",4,3,3,"blunt",[D(1.26,"blunt"),S("winded",2,.76)],"A prolonged exchange taxes a rival's contest stamina."),
 passive("Sturdy Rhythm","Zäher Rhythmus",4,"guard",[P("hp",.07),P("resistance",.05)],"A practiced rhythm preserves steady endurance."),
 ("Helm's Response","Antwort des Helms","direct","enemy",5,3,3,"counter",[D(1.44,"slashing",hurt_bonus=.35),S("brace",1,to="self")],"Fatigue becomes a reminder to preserve composure."),
 ("Formed Resolve","Gefestigter Wille","support","random_allies",5,3,3,"formation",[B(.19),S("temporary_immunity",1)],"Two companions receive an orderly reset."),
 ("The Steady Standard","Die stetige Standarte","support","all_allies",6,4,4,"formation",[B(.15),S("fortified",2),op("cleanse",1)],"The school steadies itself under a familiar standard."),
 ("Last Stand","Letztes Aufgebot","buff","self",6,4,4,"guard",[H(.22),B(.22),S("counterattack",2)],"A celebrated athlete rallies one last reserve of stamina."),
 passive("Enduring Crest","Ausdauernde Helmzier",6,"guard",[op("survive",.15),P("defense",.065)],"The contestant can avoid one near elimination through composure."),
])

rows("hoplomachus",[
 ("Bronze Point","Bronzespitze","direct","enemy",1,1,1,"piercing",[D(1.01,"piercing",pierce=.10)],"A bronze spear emblem signals a precise scoring action."),
 ("Round Guard","Runde Deckung","direct","enemy",1,1,1,"blunt",[D(.88,"blunt"),B(.055,to="self")],"A measured arena action combines scoring and guard."),
 passive("Spear Discipline","Speerdisziplin",1,"piercing",[P("accuracy",.055)],"Rehearsed contest routines build consistent precision."),
 ("Spear of Victory","Speer des Sieges","direct","enemy",2,2,2,"piercing",[D(1.27,"piercing",pierce=.23)],"A celebrated emblem accompanies a decisive arena score."),
 ("Hellenic Guard","Hellenische Deckung","buff","self",2,2,2,"guard",[B(.18),S("focused",2)],"A calm stance restores confidence."),
 ("Round Shield Circle","Rundschildkreis","area","random_enemies",3,3,3,"blunt",[D(.96,"blunt"),S("off_balance",2,.59)],"Two rivals find their contest rhythm disrupted."),
 passive("Olive Precision","Olivenpräzision",3,"piercing",[T("piercing",.09),P("crit",.04)],"Athletic precision becomes a reliable strength."),
 ("Two Measured Scores","Zwei gemessene Treffer","direct","enemy",3,2,2,"piercing",[D(.69,"piercing"),D(.66,"blunt")],"A practiced sequence combines two distinct scoring actions."),
 ("Bronze and Linen","Bronze und Leinen","support","ally",4,3,3,"guard",[B(.22),S("roused",2)],"A companion's guard and concentration are restored."),
 ("Spearline Pressure","Speerreihen-Druck","area","all_enemies",4,3,3,"formation",[D(.72,"piercing"),S("marked",2,.48)],"A synchronized exhibition challenges the rival side."),
 passive("Disciplined Bearing","Disziplinierte Haltung",4,"guard",[P("defense",.065),P("status_resistance",.045)],"Composure helps withstand rival pressure."),
 ("Victory's Measure","Maß des Sieges","direct","enemy",5,3,3,"piercing",[D(1.46,"piercing",status_bonus={"status":"marked","power":.34})],"A marked contest target rewards precision."),
 ("Laurel Formation","Lorbeerformation","buff","all_allies",5,3,3,"formation",[S("focused",2),S("increased_defense",1)],"The team adopts a well-rehearsed contest formation."),
 ("Golden Point","Goldene Spitze","direct","enemy",6,4,4,"piercing",[D(1.80,"piercing",pierce=.32,crit_bonus=.08)],"A renowned contestant performs a precise scoring action."),
 ("Ring of Bronze","Ring aus Bronze","area","all_enemies",6,4,4,"blunt",[D(.85,"blunt"),S("off_balance",2,.67)],"A broad exhibition pattern unsettles the opposing side."),
 passive("Laurel Mastery","Lorbeermeisterschaft",6,"piercing",[T("piercing",.115),P("accuracy",.065)],"The athlete's precision remains consistent under pressure."),
])

rows("dimachaerus",[
 ("Twin Blade Assault","Doppelklingen-Ansturm","direct","enemy",1,1,1,"slashing",[D(.55,"slashing"),D(.51,"slashing")],"Two abstract scoring actions create a lively contest sequence."),
 ("Dual Laurel","Doppelter Lorbeer","direct","enemy",1,1,1,"slashing",[D(.98,"slashing",crit_bonus=.09)],"The crowd follows a deft paired-weapon performance."),
 passive("Paired Tempo","Paarweises Tempo",1,"slashing",[P("initiative",.06),P("crit",.03)],"Coordinated actions establish a brisk rhythm."),
 ("Twofold Trial","Zweifache Prüfung","direct","enemy",2,2,2,"slashing",[D(.70,"slashing"),D(.65,"slashing")],"A practiced sequence combines two distinct scores."),
 ("Fleeting Laurel","Flüchtiger Lorbeer","direct","enemy",2,2,2,"dust",[D(1.15,"slashing"),S("increased_evasion",1,to="self")],"The athlete briefly changes the contest's pace."),
 ("Crossed Bronze","Gekreuzte Bronze","area","random_enemies",3,3,3,"slashing",[D(1.02,"slashing",crit_bonus=.08)],"Two separate arena exchanges capture the crowd's attention."),
 passive("Tempo Keeper","Tempohüter",3,"dust",[P("initiative",.055),P("crit",.045)],"Rehearsed coordination sharpens the performance."),
 ("Twin Challenge","Doppelte Herausforderung","direct","enemy",3,2,2,"slashing",[D(.66,"slashing"),D(.66,"slashing",pierce=.16)],"The rival keeps pace with a two-part scoring sequence."),
 ("Crossed Rhythm","Gekreuzter Rhythmus","debuff","enemy",4,3,3,"slashing",[D(1.31,"slashing"),S("vulnerable",2,.68)],"A lively sequence unsettles an opponent's guard."),
 ("Blades in Harmony","Klingen im Einklang","buff","self",4,2,3,"morale",[S("increased_attack",2),S("focused",2)],"Paired performance builds confidence."),
 passive("Relentless Strikes","Unerbittlicher Rhythmus",4,"slashing",[P("attack",.075),P("crit_damage",.07)],"Practiced coordination sustains scoring pressure."),
 ("The Paired Flourish","Die doppelte Kür","direct","enemy",5,3,3,"slashing",[D(.81,"slashing",crit_bonus=.1),D(.82,"slashing")],"Two crowd-pleasing actions finish a contest sequence."),
 ("Golden Cross","Goldenes Kreuz","area","all_enemies",5,4,4,"slashing",[D(.76,"slashing"),S("exposed",1,.46)],"A sweeping exhibition pattern affects the rival side."),
 ("Unbroken Pair","Ungebrochenes Paar","direct","enemy",6,4,4,"slashing",[D(.66,"slashing"),D(.63,"slashing",crit_bonus=.12),D(.64,"slashing")],"Three scored actions create a celebrated paired performance."),
 ("Master of Two","Meister der Zwei","direct","enemy",6,4,4,"slashing",[D(1.78,"slashing",execute=.35),S("roused",2,to="self")],"A confident closing sequence rewards the athlete's preparation."),
 passive("Paired Mastery","Doppelte Meisterschaft",6,"slashing",[P("crit",.075),T("slashing",.08)],"The athlete preserves a finely coordinated scoring rhythm."),
])

rows("provocator",[
 ("Guardian Stance","Wächterhaltung","direct","enemy",1,1,1,"guard",[D(.88,"blunt"),B(.07,to="self")],"A firm defensive exchange preserves reserve stamina."),
 ("Challenge Accepted","Herausforderung angenommen","direct","enemy",1,1,1,"counter",[D(.97,"slashing"),S("weakened",1,.48)],"A formal exchange tests the rival's contest rhythm."),
 passive("Breastplate Bearing","Brustpanzerhaltung",1,"guard",[P("defense",.075)],"The athlete is trained to maintain composure."),
 ("Defiant Champion","Trotziger Champion","buff","self",2,2,3,"guard",[B(.22),S("counterattack",2)],"A defiant stance prepares a scoring response."),
 ("Guard Partner","Deckungspartner","support","ally",2,2,2,"guard",[B(.19),S("protected",1)],"A partner gains a brief protected reserve."),
 ("Orderly Rebuke","Geordneter Tadel","area","random_enemies",3,3,3,"counter",[D(.95,"blunt"),S("weakened",2,.62)],"Two rivals are pressed by an orderly exhibition sequence."),
 passive("Formal Challenge","Formale Herausforderung",3,"counter",[op("counter",.13),P("hp",.05)],"A disciplined response follows a formal challenge."),
 ("Reflecting Guard","Spiegelnde Deckung","buff","self",3,2,3,"guard",[B(.19),S("brace",2)],"A steady defense creates a limited abstract scoring response."),
 ("Champion's Reply","Antwort des Champions","direct","enemy",4,3,3,"counter",[D(1.31,"blunt",hurt_bonus=.35),S("off_balance",1,.64)],"A resilient competitor responds under pressure."),
 ("Protect the Standard","Schutz der Standarte","support","all_allies",4,3,4,"formation",[B(.125),S("increased_defense",1)],"A brief formation shelters the fellow contestants."),
 passive("Measured Counter","Gemessener Konter",4,"counter",[op("passive_reflect",.10),P("resistance",.045)],"A well-practiced guard turns some pressure into a response."),
 ("Steel Composure","Stählerne Fassung","buff","self",5,3,3,"guard",[H(.20),B(.19),op("cleanse",1)],"The contestant takes a composed recovery moment."),
 ("Rival's Measure","Maß des Rivalen","direct","enemy",5,3,3,"slashing",[D(1.45,"slashing",status_bonus={"status":"off_balance","power":.30})],"A loose contest rhythm rewards the reply."),
 ("The Victor's Guard","Deckung des Siegers","support","random_allies",6,4,4,"guard",[B(.26),S("counterattack",2)],"Two companions receive a celebrated protective stance."),
 ("Invited Contest","Eingeladener Wettkampf","direct","enemy",6,4,4,"counter",[D(1.70,"blunt",hurt_bonus=.38),S("brace",2,to="self")],"An exhibition response turns fatigue into determination."),
 passive("Veteran Provocator","Veteranischer Provocator",6,"guard",[op("survive",.15),P("defense",.075)],"The competitor can avoid one near elimination through practiced composure."),
])

rows("sagittarius",[
 ("Laurel Shot","Lorbeerpunkt","direct","enemy",1,1,1,"projectile",[D(1.04,"projectile",crit_bonus=.06)],"A scored projectile motif honors athletic precision."),
 ("Distance Mark","Distanzmarke","direct","enemy",1,1,1,"projectile",[D(.91,"projectile"),S("marked",2,.64)],"A marked rival is easier to assess during the contest."),
 passive("Clear Horizon","Klarer Horizont",1,"projectile",[P("accuracy",.06)],"A calm focus favors accurate scoring."),
 ("Measured Volley","Gemessene Folge","direct","enemy",2,2,2,"projectile",[D(.69,"projectile"),D(.64,"projectile")],"A two-part exhibition rewards measured precision."),
 ("Flying Laurel","Fliegender Lorbeer","direct","enemy",2,2,2,"projectile",[D(1.23,"projectile",pierce=.20)],"A bright arena symbol celebrates a scoring exchange."),
 ("Festival Arc","Festbogen","area","random_enemies",3,3,3,"projectile",[D(.98,"projectile",crit_bonus=.12)],"Two decorative scoring arcs animate the contest."),
 passive("Still Attention","Stille Aufmerksamkeit",3,"projectile",[P("crit",.055),P("accuracy",.045)],"The athlete keeps attention despite the crowd."),
 ("Quiver of Resolve","Köcher der Entschlossenheit","buff","self",3,2,3,"morale",[S("focused",2),S("increased_initiative",2)],"A calm preparation restores contest momentum."),
 ("Measured Pressure","Gemessener Druck","debuff","enemy",4,3,3,"projectile",[D(1.29,"projectile"),S("winded",2,.73)],"A precise exchange burdens the rival's contest rhythm."),
 ("Bronze Flight","Bronzeflug","area","all_enemies",4,3,3,"projectile",[D(.74,"projectile")],"A broad symbolic flight challenges the rival field."),
 passive("Tournament Focus","Turnierfokus",4,"projectile",[T("projectile",.105),P("crit_damage",.08)],"Repeated exhibitions build a dependable specialty."),
 ("Marked Laurel","Markierter Lorbeer","direct","enemy",5,3,3,"projectile",[D(1.47,"projectile",status_bonus={"status":"marked","power":.36})],"A previously marked rival is the focus of a scoring action."),
 ("Golden Arc","Goldener Bogen","area","random_enemies",5,3,3,"projectile",[D(1.13,"projectile",crit_bonus=.13)],"Two bright symbolic arcs bring a cheer from the crowd."),
 ("Champion's Flight","Flug des Champions","direct","enemy",6,4,4,"projectile",[D(1.84,"projectile",pierce=.27,crit_bonus=.14)],"A celebrated projectile score earns an ovation."),
 ("The Distant Laurel","Der ferne Lorbeer","area","all_enemies",6,4,4,"projectile",[D(.85,"projectile"),S("marked",2,.56)],"An abstract field-wide exhibition highlights multiple rivals."),
 passive("Laurel of Precision","Lorbeer der Präzision",6,"projectile",[P("crit",.08),P("accuracy",.065)],"A champion's steady attention remains precise."),
])

rows("scissor",[
 ("Arena's Fury","Wut der Arena","direct","enemy",1,1,1,"slashing",[D(1.06,"slashing")],"An emphatic contest score excites the crowd."),
 ("Iron Pressure","Eisendruck","direct","enemy",1,1,1,"blunt",[D(.91,"blunt"),S("exposed",1,.55)],"A heavy exchange briefly opens a rival's guard."),
 passive("Tempered Resolve","Gehärtete Fassung",1,"morale",[P("attack",.06)],"Hard-earned practice strengthens resolve."),
 ("Heavy Flourish","Schwere Kür","direct","enemy",2,2,2,"slashing",[D(1.29,"slashing",hurt_bonus=.25)],"A taxing exhibition turns fatigue into momentum."),
 ("Rending Rhythm","Reißender Rhythmus","debuff","enemy",2,2,2,"slashing",[D(1.13,"slashing"),S("reduced_defense",2,.69)],"An intense scoring sequence disrupts a rival's guard."),
 ("Bronze Storm","Bronzesturm","area","all_enemies",3,3,3,"slashing",[D(.73,"slashing")],"A broad bronze-themed exhibition energizes the stands."),
 passive("Heavy Training","Schweres Training",3,"guard",[P("hp",.065),T("slashing",.055)],"The competitor builds stamina for demanding contests."),
 ("Measured Force","Gemessene Kraft","direct","enemy",3,2,2,"blunt",[D(1.25,"blunt",pierce=.22)],"A heavy arena action rewards measured force."),
 ("Contest Frenzy","Wettkampfrausch","buff","self",4,2,3,"morale",[S("frenzy",2),op("ap",1)],"The roaring audience spurs a burst of contest momentum."),
 ("Break the Rhythm","Rhythmus brechen","control","enemy",4,3,3,"blunt",[D(1.28,"blunt"),S("stunned",1,.62)],"An abstract contest interruption briefly denies a rival action."),
 passive("Burnished Strength","Polierte Stärke",4,"slashing",[P("attack",.065),P("crit_damage",.10)],"Repeated practice strengthens decisive exhibition scores."),
 ("Bronze Dominance","Bronzene Dominanz","direct","enemy",5,3,3,"slashing",[D(1.50,"slashing",status_bonus={"status":"exposed","power":.32})],"An exposed contest rhythm rewards heavy scoring pressure."),
 ("Crowd's Thunder","Donner der Zuschauer","area","all_enemies",5,4,4,"dust",[D(.81,"blunt"),S("intimidated",2,.63)],"A vigorous exhibition earns a roar from the audience."),
 ("Heavy Champion","Schwerer Champion","direct","enemy",6,4,4,"slashing",[D(1.82,"slashing",execute=.31,pierce=.21)],"An emphatic score closes a demanding contest."),
 ("The Bronze Crown","Die Bronzekrone","area","random_enemies",6,4,4,"slashing",[D(1.16,"slashing",crit_bonus=.10),S("weakened",1,.58)],"Two rival exchanges crown a celebrated performance."),
 passive("Iron Laurel","Eiserner Lorbeer",6,"slashing",[P("attack",.075),T("blunt",.075)],"The veteran's heavy scoring rhythm remains steady."),
])

rows("bestiarius",[
 ("Exhibition Veteran","Ausstellungsveteran","direct","enemy",1,1,1,"piercing",[D(1.0,"piercing")],"A seasoned performer earns a measured arena score."),
 ("Steady Trial","Stete Prüfung","direct","enemy",1,1,1,"blunt",[D(.90,"blunt"),S("steady_breath",1,to="self")],"A practiced contest moment preserves stamina."),
 passive("Veteran's Instinct","Instinkt des Veteranen",1,"morale",[P("hp",.055),P("attack",.045)],"Past exhibitions teach the athlete to remain composed."),
 ("Sand Endurance","Sandausdauer","buff","self",2,2,2,"healing",[H(.17),S("steady_breath",2)],"A brief recovery restores the experienced athlete."),
 ("Contest Spear","Wettkampfspeer","direct","enemy",2,2,2,"piercing",[D(1.25,"piercing",pierce=.18)],"An established exhibition routine earns a precise score."),
 ("Arena Circuit","Arena-Rundkurs","area","random_enemies",3,3,3,"piercing",[D(.98,"piercing"),S("winded",1,.53)],"Two rival exchanges test the field's stamina."),
 passive("Seasoned Contestant","Erfahrener Teilnehmer",3,"morale",[op("round_heal",.018),P("resistance",.032),T("piercing",.065)],"Long practice builds dependable recovery."),
 ("Rival's Rhythm","Rhythmus des Rivalen","direct","enemy",3,2,2,"blunt",[D(1.21,"blunt",hurt_bonus=.33)],"The performer remains effective when tired."),
 ("Dust of the Circuit","Staub des Rundkurses","area","all_enemies",4,3,3,"dust",[D(.68,"blunt"),S("exhausted",2,.59)],"The intensity of a long exhibition slows the opposing field."),
 ("Veteran's Reserve","Reserve des Veteranen","buff","self",4,3,3,"healing",[H(.22),B(.13)],"The athlete restores a practiced reserve of stamina."),
 passive("Weathered Laurel","Verwitterter Lorbeer",4,"guard",[P("hp",.08),P("defense",.05)],"Experience improves resilience under pressure."),
 ("The Learned Trial","Die gelernte Prüfung","direct","enemy",5,3,3,"piercing",[D(1.47,"piercing",status_bonus={"status":"winded","power":.29})],"A tired contest rhythm rewards steady experience."),
 ("Roving Exhibition","Wandernde Ausstellung","area","random_enemies",5,3,3,"piercing",[D(1.10,"piercing"),S("slowed",2,.61)],"Two rivals contend with a sustained exhibition pace."),
 ("Master of the Circuit","Meister des Rundkurses","direct","enemy",6,4,4,"piercing",[D(1.75,"piercing",hurt_bonus=.36),S("roused",2,to="self")],"A veteran finishes a demanding performance with renewed confidence."),
 ("The Crowd Returns","Die Zuschauer kehren zurück","buff","self",6,4,4,"morale",[H(.29),S("rally",2),op("cleanse",1)],"A familiar crowd renews the performer's stamina."),
 passive("Long Circuit","Langer Rundkurs",6,"healing",[op("round_heal",.023),P("status_resistance",.075)],"Experience supports limited ongoing recovery."),
])

rows("tactician",[
 ("Tactical Advance","Taktischer Vormarsch","direct","enemy",1,1,1,"formation",[D(.96,"blunt"),S("focused",1,to="self")],"A practiced contest arrangement creates a scoring opportunity."),
 ("Measured Signal","Gemessenes Signal","direct","enemy",1,1,1,"blunt",[D(.89,"blunt"),S("off_balance",1,.62)],"A signal changes the rhythm of an exchange."),
 passive("Ordered Thinking","Geordnetes Denken",1,"formation",[P("initiative",.05),P("attack",.038)],"The school strategist remains calm under pressure."),
 ("Coordinated Pace","Koordiniertes Tempo","buff","all_allies",2,2,3,"formation",[S("increased_initiative",2),op("ap",1),B(.065)],"A shared pace renews the team's momentum."),
 ("Spot the Opening","Öffnung erkennen","debuff","enemy",2,2,2,"formation",[D(1.08,"blunt"),S("exposed",2,.73)],"A trained observation highlights a rival's weakening rhythm."),
 ("Three Banners","Drei Fahnen","support","random_allies",3,3,3,"morale",[S("rally",2),B(.10)],"Two companions receive an encouraging team signal."),
 passive("Shared Drill","Gemeinsame Übung",3,"formation",[op("team_attack",.030),P("status_accuracy",.035)],"The school practices a few common contest routines."),
 ("Athletic Tempo","Athletisches Tempo","area","random_enemies",3,3,3,"dust",[D(.97,"blunt"),S("winded",2,.63)],"The team changes pace around two opponents."),
 ("Reorder the Line","Reihe neu ordnen","support","all_allies",4,3,4,"formation",[op("cleanse",1),S("inspired",1),H(.060)],"The strategist steadies a disrupted team."),
 ("Banners Aligned","Ausgerichtete Fahnen","debuff","all_enemies",4,3,3,"formation",[D(.66,"blunt"),S("marked",2,.62)],"A coordinated exhibition exposes rival rhythm."),
 passive("Read the Arena","Arena lesen",4,"formation",[P("status_accuracy",.07),P("initiative",.045)],"Experience makes arena signals more timely."),
 ("Champion's Momentum","Schwung des Champions","buff","all_allies",5,3,3,"morale",[S("increased_attack",2),S("roused",1)],"Shared confidence renews the team's scoring pressure."),
 ("Counter Arrangement","Gegenanordnung","support","random_allies",5,3,3,"formation",[S("counterattack",2),B(.14),op("cleanse",1)],"Two companions regain a trained response stance."),
 ("The Grand Formation","Die große Formation","support","all_allies",6,4,4,"formation",[S("rally",2),S("fortified",2),B(.075)],"A practiced grand formation coordinates the entire team."),
 ("Final Call","Letzter Aufruf","debuff","all_enemies",6,4,4,"morale",[D(.78,"blunt"),S("intimidated",2,.67),op("drain_ap",1)],"An emphatic call disrupts opposing confidence."),
 passive("Laurel Strategist","Lorbeer-Stratege",6,"formation",[op("team_attack",.028),P("initiative",.07)],"A veteran strategist lends a limited shared scoring bonus."),
])

rows("medicus",[
 ("Physician's Care","Pflege des Medicus","support","ally",1,1,2,"healing",[H(.16)],"The attendant provides an abstract recovery interval."),
 ("Bronze Case","Bronzekästchen","direct","enemy",1,1,1,"blunt",[D(.97,"blunt")],"A trained support athlete participates in the contest."),
 passive("Quiet Care","Ruhige Fürsorge",1,"healing",[P("hp",.055)],"Preparation allows steady support throughout the event."),
 ("Recovery Cloth","Erholungstuch","support","ally",2,2,2,"healing",[H(.21),op("cleanse",1)],"A companion receives a brief, abstract recovery moment."),
 ("Focused Attendant","Fokussierter Betreuer","direct","enemy",2,2,2,"blunt",[D(1.19,"blunt"),S("marked",1,.54)],"The support athlete holds a measured contest rhythm."),
 ("Shared Water Rest","Gemeinsame Trinkpause","support","random_allies",3,3,3,"healing",[H(.14),S("steady_breath",1)],"Two companions regain a little stamina during a stylized pause."),
 passive("Patient Presence","Geduldige Gegenwart",3,"healing",[P("status_resistance",.065),P("hp",.04)],"A steady attendant remains ready amidst a demanding contest."),
 ("Recovery Signal","Erholungssignal","buff","all_allies",3,3,3,"morale",[S("rally",1),S("temporary_immunity",1)],"The support athlete rallies the group for a reset."),
 ("Return to the Line","Zurück in die Reihe","support","ally",4,3,5,"healing",[op("revive",.23),H(.07)],"One downed contestant is cleared to return to the fictional event once."),
 ("Composed Practice","Gefasste Übung","area","random_enemies",4,3,3,"blunt",[D(.96,"blunt"),S("weakened",1,.54)],"The versatile attendant contributes to the exhibition."),
 passive("Measured Rest","Gemessene Rast",4,"healing",[op("round_heal",.019),P("hp",.065)],"A disciplined attendant preserves limited personal recovery."),
 ("Common Recovery","Gemeinsame Erholung","support","all_allies",5,4,4,"healing",[H(.15),B(.05)],"A school-wide recovery pause renews the team."),
 ("Steady Companions","Ruhige Gefährten","support","random_allies",5,3,3,"healing",[op("cleanse",2),H(.18),op("ap",1)],"Two companions regain a practiced reserve."),
 ("The School's Care","Fürsorge der Schule","support","all_allies",6,4,4,"healing",[H(.18),S("steady_breath",1),op("cleanse",1)],"An abstract shared recovery moment steadies the whole school."),
 ("Second Chance in the Arena","Zweite Chance in der Arena","support","ally",6,4,5,"healing",[op("revive",.30),B(.10),S("fortified",1)],"A downed contestant receives a rare once-per-match return clearance."),
 passive("Anchor of the Ludus","Anker des Ludus",6,"healing",[P("hp",.095),P("status_resistance",.065),op("opening_shield",.055)],"The experienced attendant is ready for demanding exhibitions."),
])

rows("pugilist",[
 ("Iron Resolve","Eiserne Entschlossenheit","direct","enemy",1,1,1,"unarmed",[D(1.02,"unarmed")],"A trained athlete earns a measured unarmed contest score."),
 ("Wrapped Hands Contest","Wettkampf der Handbandagen","direct","enemy",1,1,1,"unarmed",[D(.91,"unarmed"),S("off_balance",1,.62)],"The rival temporarily loses the pace of an exhibition exchange."),
 passive("Athlete's Constitution","Konstitution des Athleten",1,"morale",[P("hp",.06)],"Regular practice builds lasting stamina."),
 ("Rhythm of the Hands","Rhythmus der Hände","direct","enemy",2,2,2,"unarmed",[D(.67,"unarmed"),D(.66,"unarmed")],"Two abstract athletic scoring exchanges form a practiced sequence."),
 ("Breathe and Reset","Atmen und neu sammeln","buff","self",2,2,3,"healing",[H(.18),S("steady_breath",1)],"A practiced athlete takes a brief recovery pause."),
 ("Open Arena Exchange","Offener Arena-Austausch","area","random_enemies",3,3,3,"unarmed",[D(.99,"unarmed"),S("winded",1,.61)],"Two rivals find their stamina tested by the exhibition."),
 passive("Steady Athlete","Standhafter Athlet",3,"guard",[P("defense",.06),P("initiative",.04)],"The athlete preserves a balanced posture."),
 ("Laurel of the Gymnasium","Lorbeer des Gymnasiums","direct","enemy",3,2,2,"unarmed",[D(1.26,"unarmed",hurt_bonus=.29)],"A trained performer remains steady despite fatigue."),
 ("Unarmed Tournament","Unbewaffnetes Turnier","control","enemy",4,3,3,"unarmed",[D(1.21,"blunt"),S("stunned",1,.64)],"A stylized scoring exchange interrupts a rival's next turn."),
 ("Athlete's Rally","Sammeln des Athleten","buff","self",4,2,3,"morale",[S("rally",2),B(.12)],"Renewed confidence restores rhythm and guard."),
 passive("Contest Conditioning","Wettkampfkondition",4,"healing",[op("round_heal",.018),T("unarmed",.075)],"The contestant's conditioning preserves a limited recovery."),
 ("Exhausting Strike","Ermüdender Punkt","direct","enemy",5,3,3,"unarmed",[D(1.44,"unarmed",status_bonus={"status":"winded","power":.28}),op("drain_ap",1)],"A tiring exhibition sequence taxes a rival's reserve."),
 ("The Athletic Circuit","Der athletische Rundkurs","area","all_enemies",5,4,4,"dust",[D(.77,"unarmed"),S("off_balance",2,.57)],"A broad stylized exhibition changes the opposing rhythm."),
 ("The Champion's Breath","Atem des Champions","buff","self",6,4,4,"healing",[H(.28),S("frenzy",2),op("cleanse",1)],"An experienced athlete renews the reserve for a final performance."),
 ("Final Gymnasium Laurel","Letzter Gymnasiumslorbeer","direct","enemy",6,4,4,"unarmed",[D(1.77,"unarmed",hurt_bonus=.38),S("roused",2,to="self")],"A renowned competitor earns a closing score through endurance."),
 passive("Enduring Athlete","Ausdauernder Athlet",6,"guard",[op("survive",.13),P("attack",.065)],"The contestant retains one exceptional near-elimination recovery."),
])

rows("skirmisher",[
 ("Sandstorm Feint","Sandsturmfinte","debuff","enemy",1,1,1,"dust",[D(.91,"blunt"),S("off_balance",2,.68)],"A stylized dust effect disrupts the rival's contest rhythm."),
 ("Flight Emblem","Flugemblem","direct","enemy",1,1,1,"projectile",[D(1.01,"projectile")],"A quick exhibition point preserves momentum."),
 passive("Mobile Bearing","Bewegliche Haltung",1,"dust",[P("initiative",.055)],"A flexible competitor adjusts to the arena's rhythm."),
 ("Passing Laurel","Vorüberziehender Lorbeer","direct","enemy",2,2,2,"slashing",[D(1.18,"slashing"),S("increased_evasion",1,to="self")],"A scoring exchange concludes with a change of pace."),
 ("Dust Mark","Staubmarke","debuff","enemy",2,2,2,"dust",[D(1.06,"blunt"),S("marked",2,.73)],"A marked rival has a less steady contest rhythm."),
 ("Two Roads","Zwei Wege","area","random_enemies",3,3,3,"projectile",[D(.99,"projectile"),S("slowed",2,.60)],"Two separate arena exchanges change the field's pace."),
 passive("Quick Recovery","Schnelle Erholung",3,"dust",[P("evasion",.048),P("status_accuracy",.045)],"A mobile competitor remains steady amid changing signals."),
 ("Loose Formation","Lockere Formation","buff","all_allies",3,3,3,"formation",[S("increased_initiative",1),S("focused",1)],"A flexible school arrangement grants brief momentum."),
 ("Arena Disturbance","Arena-Störung","control","enemy",4,3,3,"dust",[D(1.23,"blunt"),S("silenced",1,.79),op("drain_ap",1)],"An abstract interruption restrains a rival's next contest choices."),
 ("Sand Circles","Sandkreise","area","all_enemies",4,3,3,"dust",[D(.68,"blunt"),S("off_balance",2,.68)],"A dust-themed exhibition briefly changes the opposing rhythm."),
 passive("Unpredictable Pace","Unvorhersehbares Tempo",4,"dust",[P("initiative",.055),P("accuracy",.055)],"The athlete practices adapting to unexpected contest changes."),
 ("Broken Guard Rhythm","Gebrochener Deckungsrhythmus","direct","enemy",5,3,3,"slashing",[D(1.43,"slashing",status_bonus={"status":"off_balance","power":.34})],"A disrupted rival rhythm rewards a precise score."),
 ("The Roving Court","Der bewegliche Hof","area","random_enemies",5,3,3,"projectile",[D(1.11,"projectile"),S("marked",2,.60)],"Two rivals contend with a moving exhibition pattern."),
 ("The Moving Laurel","Der bewegliche Lorbeer","direct","enemy",6,4,4,"slashing",[D(1.78,"slashing",crit_bonus=.10),S("increased_evasion",2,to="self")],"A renowned mobile competitor closes a sequence with confidence."),
 ("Sandstorm Circuit","Sandsturm-Rundkurs","area","all_enemies",6,4,4,"dust",[D(.80,"blunt"),S("winded",2,.61),op("dispel",1)],"A broad stylized arena disturbance unsettles opposing momentum."),
 passive("Master of Motion","Meister der Bewegung",6,"dust",[P("initiative",.075),P("status_accuracy",.07)],"A veteran performer adapts to changing exhibition rhythms."),
])

# Shared skill library and cultural school-signature techniques available
# independent of class but never by virtue of ancestry-based combat traits.
rows(None,[
 ("Crowd Favorite","Publikumsliebling","buff","self",2,1,2,"morale",[S("roused",2),op("ap",1)],"Applause renews a contestant's confidence."),
 ("Shared Laurel","Gemeinsamer Lorbeer","support","ally",2,2,2,"healing",[H(.15),S("focused",1)],"A companion receives an encouraging recovery moment."),
 ("Arena Oath","Arena-Gelöbnis","debuff","enemy",3,2,2,"blunt",[D(1.09,"blunt"),S("vulnerable",2,.64)],"A formal challenge tests the rival's guard."),
 ("Bronze Reserve","Bronzereserve","support","ally",4,3,3,"guard",[B(.20),S("brace",1)],"A companion restores a trained defensive reserve."),
 ("Steadfast Veteran","Standhafter Veteran","direct","enemy",5,3,3,"blunt",[D(1.47,"blunt",hurt_bonus=.30)],"The athlete performs steadily under contest pressure."),
 ("Celebrated Fellowship","Gefeierte Gemeinschaft","buff","all_allies",6,3,4,"morale",[S("rally",2),S("focused",1)],"The shared school reputation energizes its companions."),
 passive("School Legacy","Erbe der Schule",2,"morale",[P("status_resistance",.055)],"A shared tradition lends composure."),
 passive("Golden Wreath","Goldener Kranz",6,"guard",[P("defense",.065),op("opening_shield",.07)],"An experienced contestant carries a practiced opening reserve."),
])
SIGNATURES=[
 ("romans","Legionary Formation","Legionsformation","support","all_allies",3,3,3,"formation",[B(.09),S("fortified",1)],"An Italian school rehearses a communal arena arrangement."),
 ("greeks","Hellenic Meander","Hellenischer Mäander","buff","random_allies",3,2,3,"formation",[S("focused",2),S("increased_accuracy",1)],"Two companions adopt a shared athletic festival routine."),
 ("germanic_tribes","Northern Oak Drill","Übung der nördlichen Eiche","direct","enemy",3,2,2,"blunt",[D(1.22,"blunt"),S("rally",1,to="self")],"An oak-banner school celebrates practiced arena strength."),
 ("gauls","Gaulish Torc Challenge","Gallische Torc-Herausforderung","direct","enemy",3,2,2,"slashing",[D(1.19,"slashing",crit_bonus=.14),S("roused",1,to="self")],"A torc-themed school rewards crowd-pleasing precision."),
 ("thracians","Thracian Contest Step","Thrakischer Wettkampfschritt","direct","enemy",3,2,2,"dust",[D(1.14,"slashing"),S("increased_evasion",2,to="self")],"A Thracian school celebrates a flowing exhibition rhythm."),
 ("numidians","Numidian Relay","Numidische Staffel","buff","all_allies",3,3,3,"formation",[S("increased_initiative",2),op("ap",1)],"A North African school rehearses a coordinated relay."),
 ("egyptians","Nile Circle","Nilkreis","support","random_allies",3,3,3,"healing",[H(.145),S("steady_breath",1)],"A Nile school shares a practised recovery ritual without magic."),
 ("nubians","Kushite Laurel","Kuschitischer Lorbeer","direct","enemy",3,2,2,"projectile",[D(1.19,"projectile",crit_bonus=.095),S("marked",1,.62)],"A Nile trade-region school celebrates measured exhibition precision."),
 ("parthians","Caravan Cadence","Karawanenrhythmus","buff","random_allies",3,2,3,"formation",[S("rally",2),op("ap",1)],"An eastern school rehearses a mobile contest routine."),
 ("iberians","Iberian Laurel Duel","Iberisches Lorbeerduell","direct","enemy",3,2,2,"slashing",[D(1.20,"slashing",status_bonus={"status":"off_balance","power":.26})],"A peninsula school celebrates a versatile exhibition score."),
 ("britons","Island Veteran's Guard","Deckung des Inselveteranen","buff","self",3,2,3,"guard",[B(.19),S("counterattack",2),S("steady_breath",1)],"An island school shares a steady protective routine."),
 ("sarmatians","Steppe Iron Guard","Steppeneiserne Deckung","direct","enemy",3,2,2,"blunt",[D(1.16,"blunt",pierce=.20),B(.08,to="self")],"A trade-route school combines steady defense and contest scoring."),
]
for fid,*row in SIGNATURES:add(None,*row,factions=[fid])
assert len(AB)==244,(len(AB),{cl:sum(cl in x["classes"] for x in AB) for cl in CLS})
write("abilities",AB)

# Class-pair and mixed-origin synergy definitions. A modifier is the result
# of a learned shared school routine, NOT a biological assertion.
def synergy(id,name,de,desc,desc_de,groups=None,fg=None,distinct=0,distinct_factions=0,effects=None,faction_min=0):
    DE[name]=de;DE[desc]=desc_de
    return dict(id=id,name=name,description=desc,groups=groups or [],faction_groups=fg or [],distinct_classes=distinct,distinct_factions=distinct_factions,faction_min=faction_min,effects=effects or [])
def stat(s,p,cls=None,factions=None):
    e=dict(type="stat",stat=s,power=p,classes=cls or [])
    if factions:e["factions"]=factions
    return e
def combo(roles,statuses,p):return dict(type="damage_combo",roles=roles,statuses=statuses,power=p)
write("synergies",[
 synergy("ae_steady_front","Steady Front","Standhafte Front","Murmillo/Secutor + Hoplomachus/Scissor: defenders gain 4% defense and attackers 4% attack.","Murmillo/Secutor + Hoplomachus/Scissor: Verteidiger erhalten 4% Verteidigung, Angreifer 4% Angriff.",
         [["murmillo","secutor"],["hoplomachus","scissor"]],effects=[stat("defense",.04,["murmillo","secutor"]),stat("attack",.04,["hoplomachus","scissor"])]),
 synergy("ae_ordered_guard","Ordered Guard","Geordnete Deckung","Provocator/Secutor + Medicus: the team gains 4% defense.","Provocator/Secutor + Medicus: Das Team erhält 4% Verteidigung.",
         [["provocator","secutor"],["medicus"]],effects=[stat("defense",.04)]),
 synergy("ae_controlled_score","Controlled Score","Kontrollierter Punkt","Retiarius/Skirmisher + Sagittarius/Hoplomachus: 11% damage on targets marked or exposed by the partner.","Retiarius/Skirmisher + Sagittarius/Hoplomachus: 11% mehr Schaden gegen vom Partner markierte oder entblößte Gegner.",
         [["retiarius","skirmisher"],["sagittarius","hoplomachus"]],effects=[combo([["retiarius","skirmisher"],["sagittarius","hoplomachus"]],["marked","exposed"],.11)]),
 synergy("ae_paired_duel","Paired Duel","Doppelduell","Thraex + Dimachaerus: those classes gain 4% initiative and 2 percentage points critical chance.","Thraex + Dimachaerus: Diese Klassen erhalten 4% Initiative und 2 Prozentpunkte Krit.-Chance.",
         [["thraex"],["dimachaerus"]],effects=[stat("initiative",.04,["thraex","dimachaerus"]),stat("crit",.02,["thraex","dimachaerus"])]),
 synergy("ae_athletic_endurance","Athletic Endurance","Athletische Ausdauer","Pugilist/Bestiarius + Medicus: these roles gain 6% recovery.","Pugilist/Bestiarius + Medicus: Diese Rollen erhalten 6% Erholung.",
         [["pugilist","bestiarius"],["medicus"]],effects=[stat("healing",.06,["pugilist","bestiarius","medicus"])]),
 synergy("ae_commanders","School Signals","Schulsignale","Tactician + any Retiarius/Skirmisher/Medicus: all gain 3 percentage points status accuracy.","Tactician + Retiarius/Skirmisher/Medicus: Alle erhalten 3 Prozentpunkte Statustrefferchance.",
         [["tactician"],["retiarius","skirmisher","medicus"]],effects=[stat("status_accuracy",.03)]),
 synergy("ae_veteran_coordination","Veteran Coordination","Veteranenkoordination","Bestiarius + Scissor/Provocator: the team gains 3% attack.","Bestiarius + Scissor/Provocator: Das Team erhält 3% Angriff.",
         [["bestiarius"],["scissor","provocator"]],effects=[stat("attack",.03)]),
 synergy("ae_four_roles","Many Disciplines","Viele Disziplinen","At least four distinct classes: all gain 3% initiative.","Mindestens vier unterschiedliche Klassen: Alle erhalten 3% Initiative.",
         distinct=4,effects=[stat("initiative",.03)]),
 synergy("ae_many_nations","A Meeting of Schools","Treffen der Schulen","At least four distinct nations: the team gains 4% defense and 2% initiative.","Mindestens vier unterschiedliche Nationen: Das Team erhält 4% Verteidigung und 2% Initiative.",
         distinct_factions=4,effects=[stat("defense",.04),stat("initiative",.02)]),
 synergy("ae_mediterranean_exchange","Mediterranean Exchange","Mediterraner Austausch","Roman and Greek teammates: shared formation practice grants all 3% defense.","Römische und griechische Teammitglieder: Gemeinsame Formationsübung gewährt allen 3% Verteidigung.",
         fg=[["romans"],["greeks"]],effects=[stat("defense",.03)]),
 synergy("ae_southern_circuit","Southern Circuit","Südlicher Rundkurs","Numidian and Nubian teammates: shared athletic routine grants 3 percentage points accuracy.","Numidische und nubische Teammitglieder: Gemeinsame sportliche Übung gewährt 3 Prozentpunkte Treffsicherheit.",
         fg=[["numidians"],["nubians"]],effects=[stat("accuracy",.03)]),
 synergy("ae_east_west_duel","East-West Duel","Ost-West-Duell","Thracian and Iberian teammates: team gains 3 percentage points critical chance.","Thrakische und iberische Teammitglieder: Das Team erhält 3 Prozentpunkte Krit.-Chance.",
         fg=[["thracians"],["iberians"]],effects=[stat("crit",.03)]),
 synergy("ae_caravan_exchange","Caravan Exchange","Karawanenaustausch","Parthian and Sarmatian teammates: all gain 3% initiative.","Parthische und sarmatische Teammitglieder: Alle erhalten 3% Initiative.",
         fg=[["parthians"],["sarmatians"]],effects=[stat("initiative",.03)]),
 synergy("ae_northern_artisans","Northern Artisans","Nördliche Handwerker","Any two different schools from Gauls/Germanic Tribes/Britons: shared guild practice gives 3% defense.","Zwei verschiedene Schulen aus Galliern/Germanen/Britanniern: Gemeinsame Zunftübung gewährt 3% Verteidigung.",
         fg=[["gauls"],["germanic_tribes","britons"]],effects=[stat("defense",.03)]),
 synergy("ae_river_schools","River Schools","Flussschulen","Egyptian and Nubian teammates: all recover 5% more stamina from healing.","Ägyptische und nubische Teammitglieder: Alle erhalten 5% mehr Erholung bei Heilung.",
         fg=[["egyptians"],["nubians"]],effects=[stat("healing",.05)]),
 synergy("ae_torc_tempo","Torc Tempo","Torc-Tempo","Two Gaulish schoolmates: coordinated quick drills grant them 3.5% initiative.","Zwei gallische Schulkameraden: Koordinierte schnelle Übungen gewähren ihnen 3,5% Initiative.",
         fg=[["gauls"],["gauls"]],effects=[stat("initiative",.035,factions=["gauls"])]),
])

# Character translations source, merged by frontend into the final module.
for row in N:DE[row[1]]=row[2];DE[row[0]]=row[2]
for k,x in d_de.items():DE[k]=x;DE[k.title()]=x
for x in st:
    DE[x["name"]]=st_de[x["id"]]
    parts=[f"{stat_de.get(k,k)} {v:+g}" if k=="ap" else f"{stat_de.get(k,k)} {v:+.0%}" for k,v in x["mods"].items()]
    if x["dot"]:parts.append(f"Je Zug {x['dot']:.1%} maximale LP Verlust ({d_de.get(x.get('damage_type'),'Druck')})")
    if x["hot"]:parts.append(f"Je Zug {x['hot']:.1%} maximale LP Erholung")
    for flag,txt in {"stun":"Nächster Zug fällt aus; Kontrollschutz verhindert Dauerkette.","silence":"Nur Grundaktion und Rast möglich.","disarm":"Hieb-, Stich- und Fernkampffähigkeiten gesperrt.","immunity":"Zeitweilig gegen negative Zustände geschützt.","shield":"Kennzeichnet Deckung.","counter":"Chance auf Konterantwort."}.items():
        if x.get(flag):parts.append(txt)
    if x.get("reflect"):parts.append(f"Begrenzte abstrakte Konterantwort gegen {x['reflect']:.0%} direkten LP-Verlust")
    if x.get("stack",1)>1:parts.append(f"Maximal {x['stack']} Stapel")
    DE[x["description"]]=st_de[x["id"]]+": "+("; ".join(parts) or "Besonderer Wettkampfzustand")
write("de.characters",DE,OUT.parent/"locales")
print(f"Arena: {len(AB)} abilities, {len(classes)} classes, {len(factions)} nations; {len(DE)} translations")
