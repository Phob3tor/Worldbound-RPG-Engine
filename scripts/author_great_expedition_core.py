#!/usr/bin/env python3
"""Original interwar fantasy-adventure game content. All sites and supernatural
lineages are fictional; real-world human cultures are never monster species."""
import json,re,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/great_expedition';OLD=ROOT/'modules/the-dreaming'
def orig(k):return json.loads((OLD/k).read_text())
def save(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def title(s):return s.replace('_',' ').title()
loc={k:{} for k in ['en','de','fr','es','it']}
def tr(e,g=None,f=None,s=None,i=None):
 for l,v in zip(loc,[e,g,f,s,i]):loc[l][e]=v or e
 return e
C=[
('Archaeologist','Archäologe','Archéologue','Arqueólogo','Archeologo','support','controller','physical','knowledge','intelligence perception discipline'),
('Historian','Historiker','Historien','Historiador','Storico','support','controller','arcane','knowledge','intelligence charisma discipline'),
('Egyptologist','Ägyptologe','Égyptologue','Egiptólogo','Egittologo','controller','support','sand','knowledge','intelligence perception willpower'),
('Anthropologist','Anthropologe','Anthropologue','Antropólogo','Antropologo','support','healer','physical','knowledge','intelligence charisma perception'),
('Linguist','Linguist','Linguiste','Lingüista','Linguista','controller','support','arcane','knowledge','intelligence perception discipline'),
('Cryptographer','Kryptograf','Cryptographe','Criptógrafo','Crittografo','controller','support','arcane','knowledge','intelligence discipline perception'),
('Naturalist','Naturforscher','Naturaliste','Naturalista','Naturalista','healer','support','poison','knowledge','intelligence perception endurance'),
('Cartographer','Kartograf','Cartographe','Cartógrafo','Cartografo','support','controller','environmental','knowledge','perception intelligence discipline'),
('Geologist','Geologe','Géologue','Geólogo','Geologo','tank','support','environmental','knowledge','intelligence endurance vitality'),
('Relic Researcher','Reliktforscher','Chercheur de reliques','Investigador de reliquias','Ricercatore di reliquie','controller','support','curse','relic_energy','intelligence willpower perception'),
('Explorer','Entdecker','Explorateur','Explorador','Esploratore','damage','support','physical','stamina','agility endurance perception'),
('Expedition Leader','Expeditionsleiter','Chef d’expédition','Jefe de expedición','Capo spedizione','support','tank','physical','courage','charisma willpower discipline'),
('Wilderness Guide','Wildnisführer','Guide de nature','Guía de naturaleza','Guida naturalistica','support','controller','environmental','stamina','endurance perception agility'),
('Mountaineer','Bergsteiger','Alpiniste','Montañista','Alpinista','tank','damage','environmental','stamina','endurance vitality agility'),
('Navigator','Navigator','Navigateur','Navegante','Navigatore','support','controller','environmental','focus','perception intelligence discipline'),
('Pilot','Pilot','Pilote','Piloto','Pilota','support','damage','physical','focus','perception agility discipline'),
('Mechanic','Mechaniker','Mécanicien','Mecánico','Meccanico','healer','tank','physical','focus','dexterity intelligence discipline'),
('Expedition Medic','Expeditionssanitäter','Médecin d’expédition','Médico de expedición','Medico di spedizione','healer','support','physical','focus','intelligence dexterity willpower'),
('Photographer','Fotograf','Photographe','Fotógrafo','Fotografo','controller','support','physical','focus','perception dexterity intelligence'),
('Quartermaster','Quartiermeister','Intendant','Intendente','Intendente','tank','support','physical','stamina','discipline intelligence endurance'),
('Adventurer','Abenteurer','Aventurier','Aventurero','Avventuriero','damage','tank','physical','stamina','strength agility endurance'),
('Marksman','Präzisionsschütze','Tireur de précision','Tirador de precisión','Tiratore scelto','damage','controller','ballistic','focus','perception dexterity discipline'),
('Bodyguard','Leibwächter','Garde du corps','Guardaespaldas','Guardia del corpo','tank','support','physical','stamina','vitality endurance discipline'),
('Treasure Hunter','Schatzjäger','Chasseur de trésors','Buscador de tesoros','Cacciatore di tesori','damage','controller','physical','focus','agility perception dexterity'),
('Duelist','Duellant','Duelliste','Duelista','Duellante','damage','tank','physical','stamina','dexterity agility perception'),
('Occult Scholar','Okkultgelehrter','Érudit de l’occulte','Erudito ocultista','Studioso dell’occulto','controller','summoner','arcane','relic_energy','intelligence willpower discipline'),
('Cursebreaker','Fluchbrecher','Briseur de malédictions','Rompehechizos','Spezza maledizioni','healer','controller','curse','relic_energy','willpower intelligence discipline'),
('Medium','Medium','Médium','Médium','Medium','summoner','healer','spectral','relic_energy','willpower charisma perception'),
('Ancient Guardian','Uralter Wächter','Gardien antique','Guardián antiguo','Guardiano antico','tank','summoner','sand','relic_energy','vitality endurance willpower'),
('Relic Channeler','Reliktkanalisierer','Canalisateur de reliques','Canalizador de reliquias','Canalizzatore di reliquie','summoner','controller','arcane','relic_energy','willpower intelligence perception')]
CIDS=[slug(c[0]) for c in C]
# Original fantasy species don't map to living ethnic/cultural communities.
# Six distinctly named profiles each; morphology description is explicit and
# anatomy-first, not a generic human in a costume.
S=[
('humans','Humans','Menschen','Humains','Humanos','Umani','humanoid','Ordinary adult human anatomy, natural individual facial structure and diverse natural complexion independent of origin or profession','physical','mediterranean',[
('Field Researcher','Feldforscher','Chercheur de terrain','Investigador de campo','Ricercatore sul campo','practical period expedition wear and closed notebook'),
('Traveling Scholar','Reisegelehrter','Érudit voyageur','Erudito viajero','Studioso viaggiatore','period wool traveling clothes and scholarly portfolio'),
('Expedition Volunteer','Expeditionsfreiwilliger','Volontaire d’expédition','Voluntario de expedición','Volontario di spedizione','comfortable interwar travel clothes and plain satchel'),
('Archive Researcher','Archivforscher','Chercheur d’archives','Investigador de archivos','Ricercatore d’archivio','period reading attire, understated glasses optional'),
('Practical Specialist','Praxisspezialist','Spécialiste pratique','Especialista práctico','Specialista pratico','period work jacket and modest leather case'),
('Field Naturalist','Feldnaturforscher','Naturaliste de terrain','Naturalista de campo','Naturalista sul campo','period outdoor clothing and specimen notebook')]),
('mummies','Mummies','Mumien','Momies','Momias','Mummie','humanoid','Clearly desiccated non-graphic ancient magical mummy, visibly dry ancient facial features, weathered funerary wrappings over skeletal contours, subtle supernatural eyes, no ordinary living flesh; fictional funerary aesthetics','sand','egypt',[
('Royal Mummy','Königsmumie','Momie royale','Momia real','Mummia reale','intact layered linen with geometric antique gold collar and tall wrapped silhouette'),
('Temple Mummy','Tempelmumie','Momie du temple','Momia del templo','Mummia del tempio','indigo weathered wrapping and original stone amulet'),
('Desert Mummy','Wüstenmumie','Momie du désert','Momia del desierto','Mummia del deserto','sun-bleached ochre linen and sandy weathering'),
('Ivory-Wrapped Mummy','Elfenbeinfarbene Mumie','Momie aux bandes ivoire','Momia de vendas marfil','Mummia dalle bende avorio','ivory linen and fine dark threads distinctly layered'),
('Ember Mummy','Glutmumie','Momie de braise','Momia de brasas','Mummia di brace','muted rust wrap with subtle orange supernatural seams'),
('Archive Mummy','Archivmumie','Momie des archives','Momia del archivo','Mummia d’archivio','aged pale wrappings with geometric wax seal and a distinct sunken ancient face')]),
('revenants','Revenants','Wiedergänger','Revenants','Renacidos','Redivivi','humanoid','Clearly supernatural returning figure, translucent portions and dim internal light through weathered skinlike surfaces, no gore, an unmistakably nonliving magical apparition with individually sculpted features','spectral','unknown_territories',[
('Forgotten Explorer','Vergessener Entdecker','Explorateur oublié','Explorador olvidado','Esploratore dimenticato','faded interwar expedition outline and pale ghostly hands'),
('Restless Scholar','Rastloser Gelehrter','Érudit inquiet','Erudito inquieto','Studioso inquieto','translucent scholarly silhouette with spectral paper fragments'),
('Ancient Warrior','Uralter Krieger','Guerrier antique','Guerrero antiguo','Guerriero antico','fantasy ancient protective garments with luminous cracks'),
('Lantern Revenant','Laternenwiedergänger','Revenant à la lanterne','Renacido de la linterna','Redivivo della lanterna','amber light inside hollow translucent chest'),
('Frost Revenant','Frostwiedergänger','Revenant de givre','Renacido de escarcha','Redivivo del gelo','pale frost translucent facial texture and white mist'),
('Tidal Revenant','Gezeitenwiedergänger','Revenant des marées','Renacido de las mareas','Redivivo delle maree','blue-green ethereal edges and suspended droplets')]),
('immortals','Immortals','Unsterbliche','Immortels','Inmortales','Immortali','humanoid','Adult humanlike supernatural immortal, realistic features with visible time-like golden or silver fissures around temples and iris, nonhuman luminous veins distinct from living skin, elegant invented period attire','arcane','mediterranean',[
('Timeless Wanderer','Zeitloser Wanderer','Vagabond intemporel','Viajero intemporal','Vagabondo senza tempo','fine concentric golden temple markings'),
('Eternal Scholar','Ewiger Gelehrter','Érudit éternel','Erudito eterno','Studioso eterno','silver geometric temporal markings on silhouette'),
('Undying Guardian','Unsterblicher Wächter','Gardien immortel','Guardián inmortal','Guardiano immortale','warm amber lines of eternal vitality'),
('Horizon Keeper','Horizonthüter','Gardien de l’horizon','Guardián del horizonte','Custode dell’orizzonte','two thin cyan luminous rings around eyes'),
('Dawn Witness','Zeuge der Morgenröte','Témoin de l’aube','Testigo del alba','Testimone dell’alba','pale rose-gold geometric facial lines'),
('Twilight Pilgrim','Dämmerungspilger','Pèlerin du crépuscule','Peregrino del crepúsculo','Pellegrino del crepuscolo','subtle purple luminous time markings')]),
('stone_guardians','Stone Guardians','Steinwächter','Gardiens de pierre','Guardianes de piedra','Guardiani di pietra','construct','Massive fully sculpted living stone entity with carved face and torso, cracked mineral joints, glowing geometric engraved lines, no human skin or costume, entirely lithic body','physical','andes',[
('Sandstone Guardian','Sandsteinwächter','Gardien de grès','Guardián de arenisca','Guardiano di arenaria','yellow ochre layered sandstone blocks and rounded weathered edges'),
('Obsidian Sentinel','Obsidiansentinel','Sentinelle d’obsidienne','Centinela de obsidiana','Sentinella di ossidiana','black glassy volcanic facets and sharp sculpted silhouette'),
('Granite Protector','Granitschützer','Protecteur de granit','Protector de granito','Protettore di granito','gray speckled coarse granite with broad shoulders'),
('Basalt Keeper','Basalthüter','Gardien de basalte','Guardián de basalto','Custode di basalto','dark hexagonal basalt mineral columns'),
('Limestone Watcher','Kalksteinwächter','Veilleur de calcaire','Vigilante de caliza','Guardiano di calcare','pale layered chalky stone and fine erosion grooves'),
('Jasper Guardian','Jaspiswächter','Gardien de jaspe','Guardián de jaspe','Guardiano di diaspro','russet polished jasper seams and variegated mineral facets')]),
('living_statues','Living Statues','Lebende Statuen','Statues vivantes','Estatuas vivientes','Statue viventi','construct','Entirely sculpted animated original fantastical statue, visible hard material with polished patina or carved surface, nonhuman solid eyes and articulated sculpture joints, no biological hair or skin','arcane','mesopotamia',[
('Bronze Effigy','Bronzeeffigie','Effigie de bronze','Efigie de bronce','Effigie di bronzo','dark bronze metal oxidation and green patina'),
('Marble Figure','Marmorfigur','Figure de marbre','Figura de mármol','Figura di marmo','white marble with gray veining and chiseled contours'),
('Golden Idol','Goldidol','Idole dorée','Ídolo dorado','Idolo dorato','aged gold metal sculpted geometric shapes'),
('Copper Figure','Kupferfigur','Figure de cuivre','Figura de cobre','Figura di rame','reddish brushed copper and weathered teal seams'),
('Terracotta Effigy','Terrakottaeffigie','Effigie de terre cuite','Efigie de terracota','Effigie di terracotta','earthen terracotta orange kiln texture and clay joints'),
('Alabaster Figure','Alabasterfigur','Figure d’albâtre','Figura de alabastro','Figura di alabastro','luminous translucent creamy alabaster mineral surface')]),
('spectral_ancients','Spectral Ancients','Spektrale Uralte','Anciens spectraux','Antiguos espectrales','Antichi spettrali','spectral','Entirely translucent floating spectral entity composed of layered light, mist, clearly incomplete nonphysical silhouette, no ordinary flesh or clothing except ethereal outlines','spectral','atlantic_depths',[
('Ancestral Spirit','Ahnengeist','Esprit ancestral','Espíritu ancestral','Spirito ancestrale','soft silver flowing light and original circular motif'),
('Temple Apparition','Tempelerscheinung','Apparition du temple','Aparición del templo','Apparizione del tempio','warm luminous planes echoing imaginary stone arches'),
('Wandering Ghost','Wandelnder Geist','Fantôme errant','Fantasma errante','Fantasma errante','thin translucent trailing wisps of cyan light'),
('Archive Spirit','Archivgeist','Esprit des archives','Espíritu del archivo','Spirito dell’archivio','ethereal geometric paper-like light panels'),
('Bell Echo','Glockenecho','Écho de cloche','Eco de campana','Eco di campana','concentric golden spectral ripples and floating light'),
('Ocean Apparition','Meereserscheinung','Apparition océanique','Aparición oceánica','Apparizione oceanica','blue-green vapor form and suspended droplets')]),
('sandborn','Sandborn','Sandgeborene','Nés du sable','Nacidos de arena','Nati dalla sabbia','spectral','Living elemental mass of visible airborne sand grains and flowing dust contours, nonbiological bodiless sand silhouette, shifting glowing core, no human skin or clothes','sand','central_asian_deserts',[
('Dust Walker','Staubwanderer','Marcheur de poussière','Caminante de polvo','Viandante di polvere','fine gray dust particles with narrow shifting column'),
('Dune Spirit','Dünengeist','Esprit des dunes','Espíritu de las dunas','Spirito delle dune','golden rolling dune crests forming curved body'),
('Sand Wraith','Sandgespenst','Spectre de sable','Espectro de arena','Spettro di sabbia','dark sand vortex and pale eyes made of light'),
('Saffron Drift','Safrandrift','Dérive safran','Deriva azafrán','Deriva zafferano','warm saffron suspended grains and radial flowing contours'),
('Salt Dust','Salzstaub','Poussière de sel','Polvo de sal','Polvere di sale','pale white granular salt crystals'),
('Red Dune Shape','Rote Dünenform','Forme de dune rouge','Forma de duna roja','Forma di duna rossa','rust red ochre flowing granular silhouette')]),
('serpent_kin','Serpent Kin','Schlangenwesen','Peuple serpent','Linaje serpiente','Stirpe serpente','serpentine','Entirely invented supernatural serpent entity with obvious scaled serpentine anatomy and nonhuman head; full elongated coils and original ornamental geometry, not a human person or any real human culture','poison','southeast_asia',[
('Cobra Guardian','Kobrawächter','Gardien cobra','Guardián cobra','Guardiano cobra','broad expanded hood and patterned gold scales'),
('Viper Oracle','Vipernorakel','Oracle vipère','Oráculo víbora','Oracolo vipera','angular viper head and green-gray ridged scale texture'),
('Ancient Serpent','Uralte Schlange','Serpent antique','Serpiente antigua','Serpente antico','elongated dark blue massive coils with luminous seam'),
('Jade Serpent','Jadeschlange','Serpent de jade','Serpiente de jade','Serpente di giada','green mineral-like scales and jewel-bright eyes'),
('Amber Coil','Bernsteinspirale','Spirale d’ambre','Espiral ámbar','Spirale d’ambra','translucent amber scale plates and compact coils'),
('Ivory Oracle','Elfenbeinorakel','Oracle ivoire','Oráculo marfil','Oracolo avorio','pale ivory scales and thin golden decorative geometry')]),
('cursed_ones','Cursed Ones','Verfluchte','Maudits','Malditos','Maledetti','humanoid','Original fantasy humanoid visibly transformed by a fictional relic, geometric luminous markings and mineral or ghostly sections on skin, unmistakable supernatural features; non-graphic','curse','unknown_territories',[
('Relic-Bound','Reliktgebunden','Lié à une relique','Ligado a reliquia','Legato a reliquia','a glowing fictional amber relic fused visually with an ornamental chest surface'),
('Mark of Eternity','Mal der Ewigkeit','Marque d’éternité','Marca de eternidad','Marchio dell’eternità','concentric blue light across temple surfaces'),
('Hollow Vessel','Hohles Gefäß','Vaisseau creux','Recipiente hueco','Vaso vuoto','translucent silhouette with hollow golden core'),
('Mirror-Touched','Spiegelberührt','Touché par le miroir','Tocado por el espejo','Toccato dallo specchio','reflective glasslike cheek and illuminated contours'),
('Ember-Bound','Glutgebunden','Lié à la braise','Ligado a brasas','Legato a braci','burnished mineral patches and dim orange light'),
('Seal-Bearer','Siegelträger','Porteur de sceau','Portador del sello','Portatore del sigillo','original circular luminous seal markings, no real symbols')]),
('elemental_guardians','Elemental Guardians','Elementarwächter','Gardiens élémentaires','Guardianes elementales','Guardiani elementali','elemental','Nonbiological fantastical elemental entity whose complete nonhuman morphology consists of visible weather or animated material, no ordinary skin, hair, human anatomy or clothes','environmental','arctic',[
('Storm Guardian','Sturmwächter','Gardien de tempête','Guardián de tormenta','Guardiano della tempesta','blue lightning-like luminous ribbons in billowing thundercloud silhouette'),
('Frost Guardian','Frostwächter','Gardien de givre','Guardián de escarcha','Guardiano del gelo','large translucent frosted ice crystal plates'),
('Flame Guardian','Flammenwächter','Gardien de flamme','Guardián de llama','Guardiano della fiamma','warm fire-like light and glowing amber vapor'),
('Rain Guardian','Regenwächter','Gardien de pluie','Guardián de lluvia','Guardiano della pioggia','clear suspended water droplets and dark flowing contours'),
('Wind Guardian','Windwächter','Gardien du vent','Guardián del viento','Guardiano del vento','transparent air currents defined by flowing luminous ribbons'),
('Crystal Guardian','Kristallwächter','Gardien de cristal','Guardián de cristal','Guardiano di cristallo','faceted smoky crystal mineral clusters and refracted light')]),
('lost_descendants','Lost Descendants','Verlorene Nachfahren','Descendants perdus','Descendientes perdidos','Discendenti perduti','humanoid','Entirely fictional humanlike magical descendants from invented places, natural individually varied adult humanlike features plus distinctive shimmering mineral motifs and luminous eyes, no resemblance to any named living culture or ethnicity','arcane','unknown_territories',[
('Horizon Descendant','Horizontnachfahre','Descendant de l’horizon','Descendiente del horizonte','Discendente dell’orizzonte','original thin turquoise geometric light along temples'),
('Lantern Descendant','Laternennachfahre','Descendant de la lanterne','Descendiente de la linterna','Discendente della lanterna','warm amber motes and sunlit geometric light'),
('Vault Descendant','Gewölbenachfahre','Descendant de la voûte','Descendiente de la bóveda','Discendente della volta','subtle silver angular mineral inlay-like markings'),
('Tide Descendant','Gezeitennachfahre','Descendant des marées','Descendiente de las mareas','Discendente delle maree','tiny blue-green iridescent light traces'),
('Frost Descendant','Frostnachfahre','Descendant du givre','Descendiente de escarcha','Discendente della brina','pale blue luminescent crystalline pattern'),
('Dawn Descendant','Morgennachfahre','Descendant de l’aube','Descendiente del alba','Discendente dell’alba','rose-gold luminous geometry distinct from human pigmentation')])]
DAMAGE=['physical','ballistic','fire','frost','poison','sand','arcane','curse','spectral','environmental']
DMG=[('Physisch','Physique','Físico','Fisico'),('Ballistisch','Balistique','Balístico','Balistico'),('Feuer','Feu','Fuego','Fuoco'),('Frost','Givre','Escarcha','Gelo'),('Gift','Poison','Veneno','Veleno'),('Sand','Sable','Arena','Sabbia'),('Arkan','Arcanes','Arcano','Arcano'),('Fluch','Malédiction','Maldición','Maledizione'),('Spektral','Spectral','Espectral','Spettrale'),('Umwelt','Environnement','Entorno','Ambiente')]
for k,row in zip(DAMAGE,DMG):tr(k,*row);tr(title(k),*row)
SIDS=[s[0] for s in S]
SLOTS=['main_hand','off_hand','headwear','expedition_clothing','outerwear','boots','gloves','utility_belt','backpack','class_equipment','research_tool','personal_keepsake','protective_equipment','minor_relic']
classmap={
'humanoid':CIDS,
'construct':[c for c in CIDS if c not in ('pilot','mechanic','mountaineer','marksman','expedition_medic')],
'spectral':[c for c in CIDS if c not in ('pilot','mechanic','mountaineer','marksman','duelist','expedition_medic','bodyguard','geologist')],
'serpentine':[c for c in CIDS if c not in ('pilot','mechanic','mountaineer','marksman','duelist','expedition_medic','photographer')],
'elemental':[c for c in CIDS if c not in ('pilot','mechanic','mountaineer','marksman','duelist','expedition_medic','photographer')]}
body_slots={'humanoid':SLOTS,'construct':['main_hand','off_hand','class_equipment','research_tool','personal_keepsake','protective_equipment','minor_relic'],'spectral':['class_equipment','research_tool','personal_keepsake','minor_relic'],'serpentine':['class_equipment','research_tool','personal_keepsake','protective_equipment','minor_relic'],'elemental':['class_equipment','personal_keepsake','minor_relic']}
moves={'humanoid':['walk'],'construct':['walk'],'spectral':['float','phase'],'serpentine':['crawl'],'elemental':['float','drift']}
REGIONS=['egypt','mesopotamia','amazon_basin','andes','himalayas','central_asian_deserts','mediterranean','southeast_asia','arctic','antarctica','atlantic_depths','unknown_territories']
palette=['#c5ad84','#b7a08a','#95a99d','#d5b66b','#b1a09a','#97a8af','#c7b191','#c6a37b','#a1b29d','#b08f91','#8fadb7','#c2ad92']
OMIT=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear','clothes','accessory','armor_style']
profiles={};factions={};sets={};rules=[]
for i,(sid,n,g,f,s,ii,body,visual,element,region,variants) in enumerate(S):
 tr(n,g,f,s,ii)
 allowed=classmap[body];strong=element;weak=DAMAGE[(DAMAGE.index(element)+3)%10]
 genderless=body in ('construct','spectral','elemental','serpentine')
 p=dict(name=n,species=sid,name_pool=sid,description=visual,portrait_hint=visual,actual_age_max=100 if sid=='humans' else 10000,allowed_classes=allowed,resistances={strong:.085,weak:-.06} if sid!='humans' else {},status_resistances={},appearance={},subtypes=[],attribute_bonus={} if sid=='humans' else {['willpower','endurance','perception','intelligence'][i%4]:1},growth_bonus={},portrait_pool_subtypes=True,portrait_pool_legacy=False,portrait_pool_forms=True,nonbiological=sid in ('stone_guardians','living_statues','spectral_ancients','sandborn','elemental_guardians'))
 if genderless:p['portrait_pool_genderless']=True;p['gender_weights']={'unspecified':1}
 p['visual']={'anatomy':visual,'composition':'centered pulled-back square portrait showing the complete nonhuman morphology' if body!='humanoid' else 'centered adult upper torso portrait, unmistakable chosen species','nonhumanoid':body!='humanoid','genderless':genderless,'omit_traits':OMIT if sid not in ('humans','immortals','lost_descendants') else [],'clothing':'no clothing unless physically integral to this selected form' if body!='humanoid' else ('weathered wrapping is anatomy-defining, no modern attire' if sid=='mummies' else 'original period interwar clothing appropriate to morphology'),'lighting':'warm natural light or subdued temple light, readable silhouette'}
 for j,(sn,sg,sf,ss,si,detail) in enumerate(variants):
  tr(sn,sg,sf,ss,si);vid=sid+'_'+slug(sn);v=visual+'; '+detail
  ordinary=sn+' — ordinary manifestation';alt={'stone_guardians':'awakened_guardian','living_statues':'radiant_statue','spectral_ancients':'spectral_form','sandborn':'elemental_form','elemental_guardians':'elemental_form','serpent_kin':'awakened_guardian','revenants':'spectral_form','mummies':'awakened_guardian','cursed_ones':'spectral_form','immortals':'radiant_statue','lost_descendants':'radiant_statue'}.get(sid)
  forms=[{'value':ordinary,'weight':1,'combat_form':'ordinary_form'}];fv={ordinary:{'anatomy':v}}
  if alt:
   second=sn+' — awakened manifestation';forms.append({'value':second,'weight':1,'combat_form':alt});fv[second]={'anatomy':v+'; heightened luminous supernatural markings and material silhouette, clearly unchanged species'}
  p['subtypes'].append(dict(id=vid,name=sn,taxon_id=sid,taxon_name=n,variant_kind='form',scientific_name='Fictional '+sn,weight=1,forms=forms,traits=v,portrait_hint=v,visual={'anatomy':v},form_visuals=fv,appearance={},resistances={strong:[0,.015,-.015][j%3]} if sid!='humans' else {},attribute_bonus={},growth_bonus={},anatomy_id=body,size_id='monumental' if body=='construct' and j%2==0 else 'human_scale' if body=='humanoid' else 'manifestation_scale',movement_ids=moves[body],habitat_ids=[region],natural_slots=body_slots[body]))
 profiles[sid]=p;factions[sid]=dict(id=sid,name=n,description=visual,theme=n,color=palette[i],bonus_stat=['accuracy','status_accuracy','healing','defense','evasion','initiative','status_resistance','attack'][i%8],bonus_two=.016,bonus_three=.025,bonus_four=.033,bonus_five=.042,set_id='lineage_'+sid,set_name=n+' Aspect',name_pool=sid,icon_prompt='A single centered original icon representing '+visual+', medium neutral gray, no text')
 sets['lineage_'+sid]={'name':n+' Aspect','theme':visual[:175],'bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},'boss_only':True,'faction_only':True,'faction_id':sid}
 rules.append({'target':'class','when':{'faction':[sid]},'allow':allowed})
save('content/species.json',profiles)
save('content/compatibility.json',{'version':1,'rules':rules})
atypes={body:{'name':title(body),'allowed_movements':moves[body],'allowed_slots':body_slots[body],'allowed_classes':allowed} for body,allowed in classmap.items()}
habitats={rid:{'name':title(rid),'scene_ids':[rid],'modifiers':{},'matched_modifiers':{'status_resistance':.035},'movement_bonuses':{'float':{'initiative':.025}}} for rid in REGIONS}
save('content/anatomy.json',{'enabled':True,'types':atypes,'sizes':{'manifestation_scale':{'name':'Manifestation Scale','modifiers':{'evasion':.015}},'human_scale':{'name':'Human Scale','modifiers':{}},'monumental':{'name':'Monumental Scale','modifiers':{'defense':.04,'initiative':-.035}}},'movements':{k:{'name':title(k),'modifiers':{'initiative':.015} if k in ('float','phase') else {}} for k in ('walk','float','drift','phase','crawl')},'habitats':habitats,'origin_from_habitat':False,'age_phases':{'young_adult':'Young Adult','adult':'Adult','mature':'Mature'},'class_requirements':{}})
F=[
('Royal Antiquarian Society','Königliche Altertumsgesellschaft','Société royale des antiquaires','Real Sociedad de Anticuarios','Società reale antiquaria','archaeology and diplomatic research','amber horizon compass','status_accuracy'),
('Geographical Explorers Guild','Geografische Entdeckergilde','Guilde des explorateurs géographiques','Gremio de Exploradores Geográficos','Gilda degli esploratori geografici','mapping and discovery','contour map','initiative'),
('Order of the Obsidian Sun','Orden der Obsidiansonne','Ordre du Soleil d’obsidienne','Orden del Sol de Obsidiana','Ordine del Sole di ossidiana','research into invented supernatural phenomena','abstract obsidian sun','status_resistance'),
('Independent Adventurers','Unabhängige Abenteurer','Aventuriers indépendants','Aventureros independientes','Avventurieri indipendenti','travel and flexibility','knotted trail ribbon','evasion'),
('Keepers of Antiquity','Hüter der Antike','Gardiens de l’Antiquité','Guardianes de la Antigüedad','Custodi dell’antichità','conservation and protecting cultural heritage','conservation arch','defense'),
('Black Compass Syndicate','Schwarzes Kompasssyndikat','Syndicat de la Boussole noire','Sindicato de la Brújula Negra','Sindacato della Bussola nera','fictional rivalry and commerce','dark compass','accuracy'),
('International Scientific Society','Internationale Wissenschaftsgesellschaft','Société scientifique internationale','Sociedad Científica Internacional','Società scientifica internazionale','scientific discovery and medicine','abstract microscope outline','healing'),
('Society of Forgotten Languages','Gesellschaft vergessener Sprachen','Société des langues oubliées','Sociedad de Lenguas Olvidadas','Società delle lingue dimenticate','linguistic research of invented scripts','geometric glyphs','status_accuracy'),
('Wild Frontier Company','Wildnisgesellschaft','Compagnie des terres sauvages','Compañía de Frontera Salvaje','Compagnia delle terre selvagge','environmental expertise and exploration','mountain silhouette','resistance'),
('Eternal Guardians','Ewige Wächter','Gardiens éternels','Guardianes Eternos','Guardiani eterni','protecting fictional ancient secrets','stone spiral','defense'),
('Veiled Brotherhood','Verschleierte Bruderschaft','Confrérie voilée','Hermandad Velada','Confraternita velata','debate over hidden fictional knowledge','veiled crescent','status_resistance'),
('Awakened Ancients','Erwachte Uralte','Anciens éveillés','Antiguos Despertados','Antichi risvegliati','renewed fictional ancient knowledge','golden carved disk','healing')]
FIDS=[slug(f[0]) for f in F];rep={};allsets=copy.deepcopy(sets);synergies=[]
for i,(n,g,f,s,ii,special,theme,stat) in enumerate(F):
 id=FIDS[i];tr(n,g,f,s,ii);desc='A fictional expedition society specializing in '+special+'. Membership does not determine moral character.'
 rep[id]=dict(id=id,name=n,description=desc,theme=theme,color=palette[i],bonus_stat=stat,bonus_two=.022,bonus_three=.028,bonus_four=.035,bonus_five=.042,set_id='society_'+id,set_name=n+' Collection',relations={FIDS[(i+3)%12]:'Shares research and documentation.',FIDS[(i+7)%12]:'Disagrees on conservation and discovery priorities.'},icon_prompt='Single centered fictional '+theme+', medium neutral gray, no writing')
 allsets['society_'+id]={'name':n+' Collection','theme':theme,'bonuses':{'2':{'initiative':1.5},'4':{'defense':2.1,'status_accuracy':.006}},'boss_only':True,'groups':{'expedition_society':[id]}}
 synergies.append(dict(id='great_society_'+id,name=n+' Concord',description='Two compatible members of this society receive a bounded team advantage.',groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'expedition_society':{'members':{id:2}}},effects=[{'type':'stat','stat':stat,'power':.022}]))
for a,b,stat in [('archaeologist','historian','status_accuracy'),('egyptologist','linguist','accuracy'),('anthropologist','naturalist','healing'),('cartographer','navigator','initiative'),('geologist','mechanic','defense'),('expedition_leader','quartermaster','defense'),('wilderness_guide','mountaineer','resistance'),('explorer','photographer','initiative'),('occult_scholar','cursebreaker','status_resistance'),('ancient_guardian','relic_channeler','defense'),('medium','relic_researcher','status_accuracy'),('bodyguard','expedition_medic','healing')]:
 synergies.append({'id':'great_pair_'+a+'_'+b,'name':title(a)+' & '+title(b),'description':'Complementary professionals share a small advantage.','groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.022}]})
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s:4 if s=='humans' else 1 for s in SIDS},label='Species',label_plural='Species',group_label='Species',reputation_dimension='expedition_society',reputation_factions=rep,tiers=[[0,'Visitor'],[15,'Member'],[50,'Associate'],[120,'Trusted'],[250,'Recognized'],[450,'Distinguished Explorer']],shop_supplies={'id':'supplies','name':'Research Supply Case','tier':1,'cost':4,'kind':'materials','materials':{'cloth':5,'leather':4,'paper':2,'brass':1}})
save('content/factions.json',fd);save('content/synergies.json',synergies)
resources=[]
for id,n,g,f,s,ii,col,ma,sta,rg in [('stamina','Stamina','Ausdauer','Endurance','Resistencia','Resistenza','#98a87e',10,7,2),('focus','Focus','Fokus','Concentration','Concentración','Concentrazione','#96b6bd',10,7,2),('courage','Courage','Mut','Courage','Valor','Coraggio','#c3ae78',10,6,0),('knowledge','Knowledge','Wissen','Connaissance','Conocimiento','Conoscenza','#cdbb95',10,4,1),('relic_energy','Relic Energy','Reliktenergie','Énergie de relique','Energía de reliquia','Energia della reliquia','#bea3c8',10,5,1)]:
 resources.append({'id':id,'name':tr(n,g,f,s,ii),'color':col,'max':ma,'start':sta,'regen':rg,'action_gain':0,'regen_timing':'round','description':'Bounded individual RPG resource.','icon_prompt':'Single centered original museum symbol for '+n+', aged brass and sandstone, neutral gray, no text'})
save('content/combat_resources.json',{'definitions':resources,'classes':{x:[r['id'] for r in resources] for x in CIDS},'groups':{'faction':{}},'default':[r['id'] for r in resources],'ap_mode':'both'})
classes=[]
for i,(n,g,f,s,ii,role,second,typ,resource,attrs) in enumerate(C):
 cid=CIDS[i];tr(n,g,f,s,ii)
 stat='defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'initiative' if role in ('support','summoner') else 'attack'
 classes.append(dict(id=cid,name=n,role=role,secondary_role=second,role_label=role.title(),description=n+' contributes to exploration, research and fictional challenges through original bounded game abilities.',preferred=attrs.split(),tags=[typ,role,'expedition'],mastery=[n+' Expertise','taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ('support','summoner') else 'damage',stat],icon='target',portrait_hint='Period interwar expedition '+n.lower()+' accessories when anatomically appropriate; preserve actual selected species morphology and provenance',icon_prompt='Single centered fictional badge representing '+n+', aged brass, sandstone and muted turquoise, neutral gray, no text or real historical symbols',gear_recommendation='Compatible period-inspired expedition gear or supernatural research focus, depending on anatomy.',resource=resource,allowed_factions=[sid for sid,sp in profiles.items() if cid in sp['allowed_classes']]))
save('content/classes.json',classes);save('content/mastery.json',{c['id']:c['mastery'] for c in classes});save('content/damage_types.json',DAMAGE)
for x in ('balancing','rarity','character_rules','chronicle'):save('content/'+x+'.json',orig('content/'+x+'.json'))
STATUS=[
('stunned','Stunned','Betäubt','Étourdi','Aturdido','Stordito','negative','physical',{},0,0,{'stun':True}),
('weakened','Weakened','Geschwächt','Affaibli','Debilitado','Indebolito','negative','physical',{'attack':-.12},0,0,{}),
('exposed','Exposed','Ungeschützt','Exposé','Expuesto','Esposto','negative','physical',{'defense':-.12},0,0,{}),
('marked','Marked','Markiert','Marqué','Marcado','Marchiato','negative','arcane',{'damage_taken':.09},0,0,{}),
('slowed','Slowed','Verlangsamt','Ralenti','Ralentizado','Rallentato','negative','frost',{'initiative':-.12},0,0,{}),
('silenced','Interrupted','Unterbrochen','Interrompu','Interrumpido','Interrotto','negative','curse',{},0,0,{'silence':True}),
('blinded','Unclear Sight','Unklarer Blick','Vue trouble','Visión incierta','Vista incerta','negative','sand',{'accuracy':-.10},0,0,{}),
('feared','Dread','Schrecken','Effroi','Pavor','Terrore','negative','curse',{'status_accuracy':-.06,'initiative':-.06},0,0,{}),
('guarded','Guarded','Geschützt','Gardé','Protegido','Protetto','positive','physical',{'defense':.13},0,0,{}),
('inspired','Inspired','Inspiriert','Inspiré','Inspirado','Ispirato','positive','arcane',{'accuracy':.04,'status_resistance':.07},0,0,{}),
('fortified','Fortified','Verstärkt','Renforcé','Reforzado','Rinforzato','positive','physical',{'defense':.14},0,0,{}),
('warded','Warded','Abgeschirmt','Protégé','Resguardado','Schermato','positive','arcane',{'status_resistance':.12},0,0,{}),
('regenerating','Recovery Period','Erholungsphase','Période de rétablissement','Período de recuperación','Periodo di recupero','positive','arcane',{},0,.026,{}),
('haste','Ready','Bereit','Prêt','Listo','Pronto','positive','physical',{'initiative':.12},0,0,{}),
('cloaked','Concealed','Verborgen','Dissimulé','Oculto','Nascosto','positive','spectral',{'evasion':.11},0,0,{}),
('temporary_immunity','Brief Immunity','Kurze Immunität','Immunité brève','Inmunidad breve','Immunità breve','positive','arcane',{},0,0,{'immunity':True}),
('cursed','Cursed','Verflucht','Maudit','Maldito','Maledetto','negative','curse',{'status_resistance':-.12},0,0,{}),
('exhausted','Exhausted','Erschöpft','Épuisé','Agotado','Esausto','negative','environmental',{'initiative':-.08,'evasion':-.04},.008,0,{}),
('dehydrated','Dehydrated','Dehydriert','Déshydraté','Deshidratado','Disidratato','negative','environmental',{'accuracy':-.05,'initiative':-.04},.009,0,{}),
('frozen','Frozen','Gefroren','Gelé','Congelado','Congelato','negative','frost',{'initiative':-.1,'evasion':-.05},.01,0,{}),
('burning','Burning','Brennend','Brûlant','Ardiendo','Bruciante','negative','fire',{},.018,0,{}),
('protected','Protected','Abgesichert','À l’abri','A resguardo','Al riparo','positive','physical',{'damage_taken':-.10},0,0,{}),
('petrified','Petrified','Versteinert','Pétrifié','Petrificado','Pietrificato','negative','arcane',{'initiative':-.08},0,0,{'stun':True}),
('disoriented','Disoriented','Orientierungslos','Désorienté','Desorientado','Disorientato','negative','environmental',{'status_accuracy':-.10},0,0,{}),
('terrified','Terrified','Verängstigt','Terrifié','Aterrorizado','Terrorizzato','negative','curse',{'status_accuracy':-.08,'initiative':-.05},0,0,{}),
('enlightened','Enlightened','Erleuchtet','Éclairé','Iluminado','Illuminato','positive','arcane',{'accuracy':.06,'status_accuracy':.06},0,0,{}),
('relic_bound','Relic-Bound','Reliktgebunden','Lié à une relique','Ligado a reliquia','Legato a reliquia','positive','arcane',{'attack':.10,'status_resistance':-.045},0,0,{}),
('sandblinded','Sandblinded','Sandgeblendet','Aveuglé par le sable','Cegado por arena','Accecato dalla sabbia','negative','sand',{'accuracy':-.13},0,0,{}),
('spirit_marked','Spirit Marked','Geistermarkiert','Marqué par l’esprit','Marcado por espíritu','Marchiato dallo spirito','negative','spectral',{'damage_taken':.07,'status_resistance':-.04},0,0,{}),
('blessed','Blessed','Gesegnet','Béni','Bendecido','Benedetto','positive','arcane',{'status_resistance':.10},0,.012,{}),
('ancient_seal','Ancient Seal','Uraltes Siegel','Sceau antique','Sello antiguo','Sigillo antico','positive','arcane',{'defense':.10,'damage_taken':-.05},0,0,{}),
('focused','Focused','Fokussiert','Concentré','Concentrado','Concentrato','positive','physical',{'accuracy':.09,'crit':.04},0,0,{}),
('recovering','Recovering','Sich erholend','En rétablissement','Recuperándose','In ripresa','positive','physical',{},0,.023,{}),
('determined','Determined','Entschlossen','Déterminé','Decidido','Determinato','positive','physical',{'status_resistance':.10,'initiative':.04},0,0,{}),
('coordinated','Coordinated','Koordiniert','Coordonné','Coordinado','Coordinato','positive','physical',{'initiative':.08,'evasion':.03},0,0,{}),
('counterattack','Reactive Guard','Reaktive Abwehr','Garde réactive','Guardia reactiva','Guardia reattiva','positive','physical',{},0,0,{'counter':True}),
('bleeding','Injured','Verletzt','Blessé','Herido','Ferito','negative','physical',{},.016,0,{}),
('rooted','Delayed','Verzögert','Retardé','Retrasado','Ritardato','negative','sand',{'initiative':-.12},0,0,{}),
('poisoned','Poisoned','Vergiftet','Empoisonné','Envenenado','Avvelenato','negative','poison',{},.017,0,{})]
stdefs=[];stn={}
for id,n,g,f,s,ii,kind,typ,mods,dot,hot,flags in STATUS:
 tr(n,g,f,s,ii);stn[id]=n
 desc=n+': '+('; '.join([f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]+([f'{dot*100:.1f}% health lost per turn'] if dot else [])+([f'{hot*100:.1f}% health recovered per turn'] if hot else [])) or 'A bounded temporary game effect.')
 stdefs.append(dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=desc,icon_prompt='Single centered original museum-style symbol for '+n+', sandstone or bronze, medium gray, no text',**flags))
save('content/status_effects.json',stdefs)
thresholds=[{'id':k,'name':title(k),'at':i*20,'description':'Bounded information state for fictional encounter.','mods':{},'opponent_intel':0} for i,k in enumerate(['unknown','observed','suspected','identified','compromised'])]
RULES=[
('extreme_heat','Extreme Heat',2,45,[],{'round':2,'scene':'egypt'},{'initiative':-.035},{'resource_regen':{'stamina':-1}}),
('freezing_cold','Freezing Cold',2,45,[],{'round':2,'scene':'arctic'},{'initiative':-.06},{}),
('high_altitude','High Altitude',2,50,[],{'round':2,'scene':'himalayas'},{'evasion':-.035},{'resource_regen':{'stamina':-1}}),
('heavy_rain','Heavy Rain',2,45,[],{'round':2,'scene':'amazon_basin'},{'accuracy':-.045},{}),
('sandstorm','Sandstorm',2,50,[],{'round':4,'scene':'central_asian_deserts'},{'accuracy':-.07},{}),
('darkness','Darkness',2,50,[],{'round':3,'scene':'mesopotamia'},{'status_accuracy':-.045},{}),
('spectral_disturbance','Spectral Disturbance',2,55,[],{'round':3,'scene':'atlantic_depths'},{'status_resistance':-.04},{'resource_regen':{'relic_energy':1}}),
('ancient_aura','Ancient Aura',2,60,[],{'phase':2},{'status_accuracy':.06},{'classes':['relic_channeler','occult_scholar','relic_researcher','ancient_guardian','medium']}),
('unstable_terrain','Unstable Terrain',2,55,[],{'round':4,'scene':'andes'},{'defense':-.05},{}),
('tropical_humidity','Tropical Humidity',2,45,[],{'round':2,'scene':'southeast_asia'},{'initiative':-.03},{'resource_regen':{'stamina':-1}})]
rulesdefs=[{'id':id,'name':n,'description':'Temporary, bounded fictional environmental condition.','duration':d,'priority':p,'conflicts':conf,'trigger':trigger,'mods':mods,**extra} for id,n,d,p,conf,trigger,mods,extra in RULES]
combos=[]
for i,(status,typ,extra,n) in enumerate([('marked','physical','exposed','Shared Assessment'),('spirit_marked','arcane','cursed','Arcane Concord'),('sandblinded','sand','slowed','Dune Challenge'),('frozen','fire','weakened','Thermal Echo'),('poisoned','environmental','exhausted','Natural Insight')]):
 combos.append({'id':'great_combo_'+str(i),'name':n,'required_statuses':[status],'damage_types':[typ],'require_partner':True,'bonus_damage':.07,'effects':[{'op':'status','status':extra,'duration':1,'chance':.6}],'consume_statuses':[status],'cooldown':2,'max_per_turn':1})
morale=[]
for id,n,at,ini,res,sup,rg in [('strained','Shaken Courage',0,-.06,-.04,0,-1),('low','Low Courage',25,-.025,-.02,0,0),('steady','Steady Courage',45,0,0,0,0),('hopeful','High Courage',65,.025,.025,.04,0),('strong','Exceptional Courage',85,.05,.05,.07,1)]:
 morale.append({'id':id,'name':n,'description':'Temporary courage state within a fictional encounter, not a judgment of character.','at':at,'initiative':ini,'status_resistance':res,'team_support':sup,'focus_regen_delta':rg})
forms=[{'id':id,'name':title(id),'mods':mods,'abilities':[],'replace_abilities':False} for id,mods in [('ordinary_form',{'defense':.035}),('awakened_guardian',{'defense':.08,'initiative':-.02}),('radiant_statue',{'accuracy':.05,'status_accuracy':.055}),('spectral_form',{'evasion':.09,'defense':-.025}),('elemental_form',{'initiative':.08,'status_resistance':.04})]]
save('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Basic Action','Basisaktion','Action de base','Acción básica','Azione base'),'disarm_types':['physical','ballistic'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2,'forms':forms,'encounter':{'stability_name':'Expedition Readiness','initial_stability':78,'round_delta':0,'individual_initial':70,'individual_round_delta':0,'max_active':2,'max_layers':6,'rules':rulesdefs},'operations':{'intel_resource':'knowledge','influence_resource':'focus','team_intel_max':20,'team_intel_start':0,'team_influence_max':20,'team_influence_start':0,'exposure_start':0,'exposure_thresholds':thresholds,'negotiation':{'enabled':True,'round_limit':12,'goal':14}},'team_support':{'morale_resource':'courage','resolve_resource':'stamina','focus_resource':'focus','coordination_max':20,'coordination_start':2,'supplies_max':20,'supplies_start':8,'psychological_types':['curse'],'morale_tiers':morale,'diversity':[]}})
templates=[]
for tid,n,desc,cl,typ,basic in [('sandstone_sentinel','Sandstone Sentinel','small original animated sandstone block guardian with carved stone contours','ancient_guardian','sand','damage'),('lantern_wisp','Lantern Wisp','small supernatural amber glowing floating light with lantern-shaped silhouette','medium','arcane','heal'),('relic_echo','Relic Echo','original translucent geometric artifact-shaped light with shimmering edge','relic_channeler','arcane','damage'),('spirit_scribe','Spirit Scribe','fragments of luminous imaginary scroll constituting a nonhuman ethereal shape','occult_scholar','spectral','heal')]:
 tr(n,n)
 effects=[{'op':'heal','power':.085}] if basic=='heal' else [{'op':'damage','power':.45,'type':typ}]
 templates.append({'id':tid,'name':n,'description':desc,'portrait_hint':desc,'animation':typ,'archetype':cl,'duration':2,'owner_death':'remove','order':'after_owner','target_priority':'normal','resources':[],'stats':{'hp':.30,'attack':.32,'defense':.56,'initiative':.85},'damage_type':typ,'basic_action':basic,'basic_power':.085 if basic=='heal' else .45,'abilities':[],'ai_priority':'healing' if basic=='heal' else 'control','skills':[{'id':'summon_skill_great_'+tid,'name':n+' Echo','description':'Bounded fictional manifestation.','target':'ally' if basic=='heal' else 'enemy','category':'support' if basic=='heal' else 'direct','ap':2,'cooldown':2,'accuracy':.94,'critical':False,'animation':typ,'effects':effects}]})
save('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':9,'max_total_per_owner':3,'lifetime':'rounds','templates':templates})
# 540 distinct class abilities; multiple objective, environment, support,
# resource and summon systems, not repeated direct damage with cosmetic names.
LEX={
'attack':('Measured Action','Besonnene Aktion','Action mesurée','Acción mesurada','Azione misurata'),
'pressure':('Scholarly Debate','Gelehrtendebatte','Débat savant','Debate erudito','Dibattito erudito'),
'area':('Collective Response','Gemeinsame Reaktion','Réponse collective','Respuesta colectiva','Risposta collettiva'),
'precision':('Focused Response','Fokussierte Reaktion','Réponse ciblée','Respuesta enfocada','Risposta mirata'),
'delay':('Brief Interruption','Kurze Unterbrechung','Brève interruption','Interrupción breve','Breve interruzione'),
'dispel':('Remove Advantage','Vorteil aufheben','Retirer l’avantage','Eliminar ventaja','Rimuovere vantaggio'),
'defend':('Steady Protection','Beständiger Schutz','Protection constante','Protección constante','Protezione costante'),
'protect':('Protect Companion','Gefährten schützen','Protéger un compagnon','Proteger compañero','Proteggere compagno'),
'teamshield':('Seal the Chamber','Kammer versiegeln','Sceller la chambre','Sellar la cámara','Sigillare la camera'),
'counter':('Guardian Response','Wächterreaktion','Réponse du gardien','Respuesta del guardián','Risposta del guardiano'),
'heal':('Field Dressing','Erste Versorgung','Soins de terrain','Cuidado de campo','Cure sul campo'),
'teamheal':('Shared Recovery','Gemeinsame Erholung','Rétablissement collectif','Recuperación colectiva','Recupero collettivo'),
'cleanse':('Curse Reversal','Fluchumkehr','Inversion de malédiction','Reversión de maldición','Inversione della maledizione'),
'stabilize':('Restoring Touch','Wiederherstellende Berührung','Toucher réparateur','Toque restaurador','Tocco ristoratore'),
'supply':('Emergency Rations','Notrationen','Rations d’urgence','Raciones de emergencia','Razioni di emergenza'),
'gift':('Resource Sharing','Ressourcen teilen','Partage de ressources','Compartir recursos','Condivisione risorse'),
'brief':('Hold the Lantern','Laterne halten','Tenir la lanterne','Sostener la linterna','Tenere la lanterna'),
'hope':('Shared Courage','Gemeinsamer Mut','Courage partagé','Valor compartido','Coraggio condiviso'),
'rally':('Expedition Spirit','Expeditionsgeist','Esprit d’expédition','Espíritu de expedición','Spirito di spedizione'),
'evacuate':('Emergency Assistance','Nothilfe','Assistance d’urgence','Asistencia de emergencia','Assistenza d’emergenza'),
'withdraw':('Safe Return','Sichere Rückkehr','Retour sûr','Retorno seguro','Rientro sicuro'),
'intel':('Ancient Insight','Uralte Einsicht','Intuition antique','Intuición antigua','Intuizione antica'),
'links':('Connect the Records','Berichte verbinden','Relier les dossiers','Vincular registros','Collegare documenti'),
'technical':('Reconstruct the Fragment','Fragment rekonstruieren','Reconstituer le fragment','Reconstruir el fragmento','Ricostruire il frammento'),
'dialogue':('Constructive Dialogue','Konstruktiver Dialog','Dialogue constructif','Diálogo constructivo','Dialogo costruttivo'),
'reveal':('Ancient Insight','Uralte Einsicht','Intuition antique','Intuición antigua','Intuizione antica'),
'reserve':('Prepared Reserve','Vorbereitete Reserve','Réserve préparée','Reserva preparada','Riserva preparata'),
'passive':('Ancestral Memory','Ahnenerinnerung','Mémoire ancestrale','Memoria ancestral','Memoria ancestrale'),
'survival':('Unyielding Horizon','Unbeugsamer Horizont','Horizon inflexible','Horizonte inquebrantable','Orizzonte inflessibile'),
'courage':('Shared Courage','Gemeinsamer Mut','Courage partagé','Valor compartido','Coraggio condiviso'),
'burst':('Decisive Effort','Entscheidende Anstrengung','Effort décisif','Esfuerzo decisivo','Sforzo decisivo'),
'ultimate':('Resolute Effort','Entschlossene Anstrengung','Effort résolu','Esfuerzo decidido','Sforzo risoluto'),
'area_ultimate':('United Response','Vereinte Reaktion','Réponse unie','Respuesta unida','Risposta unita'),
'ultimate_heal':('Expedition Recovery','Expeditionserholung','Rétablissement de l’expédition','Recuperación de expedición','Recupero della spedizione'),
'ultimate_ward':('Safe Together','Gemeinsam sicher','Ensemble en sécurité','Juntos a salvo','Insieme al sicuro'),
'ultimate_network':('United Discovery','Vereinte Entdeckung','Découverte unie','Descubrimiento unido','Scoperta unita'),
'transfer':('Aid Exchange','Hilfsaustausch','Échange d’aide','Intercambio de ayuda','Scambio di aiuti'),
'immunity':('Ancient Ward','Uralter Schutz','Protection antique','Protección antigua','Protezione antica'),
'deescalate':('Calm the Situation','Situation beruhigen','Apaiser la situation','Calmar la situación','Calmare la situazione'),
'hold':('Defend the Expedition','Expedition schützen','Défendre l’expédition','Defender la expedición','Difendere la spedizione'),
'sandstorm':('Sandstorm','Sandsturm','Tempête de sable','Tormenta de arena','Tempesta di sabbia'),
'care':('Preventive Care','Vorsorge','Soins préventifs','Atención preventiva','Cura preventiva'),
'summon':('Guardian’s Awakening','Erwachen des Wächters','Éveil du gardien','Despertar del guardián','Risveglio del guardiano'),
'petrify':('Petrifying Gaze','Versteinernder Blick','Regard pétrifiant','Mirada petrificante','Sguardo pietrificante'),
'forbidden':('Forbidden Knowledge','Verbotenes Wissen','Savoir interdit','Conocimiento prohibido','Conoscenza proibita'),
'terrain':('Cartographer’s Advantage','Kartografenvorteil','Atout du cartographe','Ventaja del cartógrafo','Vantaggio del cartografo'),
'form':('Awakened Manifestation','Erwachte Manifestation','Manifestation éveillée','Manifestación despierta','Manifestazione risvegliata'),
'echo':('Ancestral Memory','Ahnenerinnerung','Mémoire ancestrale','Memoria ancestral','Memoria ancestrale')}
OPEN=[
['reveal','links','technical','brief'],['pressure','links','intel','dialogue'],['sandstorm','reveal','links','cleanse'],['dialogue','hope','intel','care'],['links','pressure','intel','deescalate'],['technical','links','reveal','brief'],['care','heal','technical','supply'],['terrain','brief','technical','withdraw'],['defend','terrain','technical','protect'],['reveal','forbidden','technical','cleanse'],
['attack','terrain','hope','protect'],['rally','brief','hold','dialogue'],['terrain','withdraw','supply','protect'],['hold','defend','terrain','counter'],['terrain','brief','technical','links'],['brief','withdraw','gift','technical'],['stabilize','technical','defend','supply'],['heal','stabilize','evacuate','supply'],['intel','reveal','links','brief'],['reserve','teamshield','supply','protect'],['attack','protect','counter','brief'],['precision','intel','attack','protect'],['hold','protect','teamshield','counter'],['attack','reveal','technical','withdraw'],['attack','precision','counter','defend'],['forbidden','summon','pressure','petrify'],['cleanse','heal','immunity','stabilize'],['summon','echo','cleanse','heal'],['summon','hold','form','petrify'],['summon','forbidden','echo','reveal']]
PATHS={
'damage':['attack','area','supply','delay','passive','precision','counter','withdraw','protect','burst','ultimate','area_ultimate'],
'controller':['pressure','reveal','links','delay','passive','dispel','brief','technical','petrify','forbidden','ultimate_network','ultimate_ward'],
'healer':['teamheal','heal','care','gift','passive','cleanse','protect','stabilize','evacuate','teamshield','ultimate_heal','ultimate_ward'],
'tank':['defend','teamshield','protect','counter','passive','cleanse','hold','technical','attack','care','ultimate_ward','ultimate'],
'support':['gift','hope','brief','intel','passive','dialogue','links','technical','terrain','rally','ultimate_heal','ultimate_network'],
'summoner':['summon','echo','gift','forbidden','passive','cleanse','form','petrify','protect','rally','ultimate_network','ultimate_ward']}
CANONICAL={'reveal':(0,0),'heal':(17,0),'rally':(11,0),'cleanse':(26,0),'sandstorm':(2,0),'summon':(28,0),'terrain':(7,0),'echo':(27,1),'petrify':(25,3),'forbidden':(25,0),'stabilize':(16,0),'brief':(0,3),'supply':(19,2),'teamshield':(22,2),'pressure':(1,0)}
skills=[];seen_names=set()
def eff(op,power,**kw): return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,5),type=typ,**kw)
def st(s,d=2,ch=.72,**kw):return {'op':'status','status':s,'duration':d,'chance':ch,**kw}
def add(i,j,code):
 c=classes[i];cid=c['id'];role=c['role'];typ=C[i][7];resource=c['resource'];p=.92+(i*18+j)/4500
 label=LEX[code];class_names=C[i][:5]
 canonical=CANONICAL.get(code)==(i,j)
 n=label[0] if canonical else f'{class_names[0]} · {label[0]}'
 base=n;num=1
 while n in seen_names:num+=1;n=base+' '+['','II','III','IV','V','VI'][num-1]
 seen_names.add(n);nn=[n]+[label[k] if canonical else n.replace(class_names[0],class_names[k],1).replace(label[0],label[k],1) for k in range(1,5)]
 tr(*nn)
 cat,target,ap,cd,cost='direct','enemy',2,1,1
 mod=None;oper=None;enc=None;effects=[]
 h=lambda x,**kw:hit(typ,x*p,**kw)
 neg=['cursed','disoriented','terrified','exposed','exhausted','slowed','sandblinded','spirit_marked'][i%8]
 buff=['determined','protected','blessed','focused','ancient_seal','coordinated','enlightened','recovering','inspired'][i%9]
 sup=lambda x:round(x+(i*18+j)/20000,5)
 if code=='attack':
  effects=[h(1.13),st(neg,1,.48)];mod={'coordination_delta':1}
 elif code=='precision':
  effects=[h(1.22,crit_bonus=.08),st('marked',1,.5)];mod={'coordination_delta':1};resource='focus'
 elif code=='sandstorm':
  cat,target,ap,cd,cost='area','all_enemies',3,2,2;effects=[hit('sand',.62*p),st('sandblinded',2,.76)];enc={'activate':'sandstorm'}
 elif code=='pressure':
  cat='control';effects=[hit('curse',.85*p),st('terrified',2,.58)];mod={'coordination_delta':1};resource='knowledge'
 elif code=='area':
  cat,target,ap,cd,cost='area','all_enemies',3,2,2;effects=[h(.56),st(neg,1,.52)];mod={'coordination_delta':1}
 elif code=='delay':
  cat='control';cd=2;effects=[h(.58),st('slowed',2,.74),eff('drain_ap',1)]
 elif code=='dispel':
  cat='control';cd=2;effects=[h(.63),eff('dispel',1),st(neg,1,.56)]
 elif code=='defend':
  cat,target,ap,cd,cost='buff','self',2,2,1;effects=[eff('shield',sup(.19)),st('ancient_seal',2,1)];mod={'morale_delta':1}
 elif code=='hold':
  cat,target,ap,cd,cost='buff','all_allies',3,3,2;effects=[eff('shield',sup(.075)),st('guarded',2,1)];mod={'coordination_delta':1,'progress':{'protection':1}}
 elif code=='protect':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.18)),st('protected',2,1)];mod={'target_morale_delta':1,'progress':{'protection':2}}
 elif code=='teamshield':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('shield',sup(.09)),st('ancient_seal',2,1)];mod={'coordination_cost':1,'progress':{'protection':2}}
 elif code=='counter':
  cat,target,cd='buff','self',2;effects=[st('ancient_seal',2,1),st('counterattack',2,1),eff('shield',sup(.047))]
 elif code=='heal':
  cat,target,ap,cd,cost='support','ally',2,1,1;effects=[eff('heal',sup(.22)),st('blessed',1,1)];mod={'supplies_cost':1,'progress':{'aid':2},'target_morale_delta':1}
 elif code=='teamheal':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('heal',sup(.095)),st('recovering',2,1)];mod={'supplies_cost':2,'progress':{'aid':3}}
 elif code=='cleanse':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',2),eff('heal',sup(.075)),st('determined',1,1)];mod={'target_morale_delta':1};enc={'clear_statuses':['cursed','spirit_marked']}
 elif code=='stabilize':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('heal',sup(.15)),eff('shield',sup(.065)),st('blessed',2,1)];mod={'supplies_cost':1,'progress':{'aid':2}}
 elif code=='care':
  cat,target,ap,cd,cost='support','all_allies',2,3,2;effects=[eff('shield',sup(.052)),st('recovering',2,1)];mod={'supplies_cost':1,'progress':{'aid':1}}
 elif code=='supply':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='stamina'),eff('resource',1,resource='courage'),eff('shield',sup(.04))];mod={'supplies_delta':2,'coordination_delta':1}
 elif code=='gift':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='focus'),st('inspired',1,1),eff('heal',sup(.045))];mod={'coordination_delta':1}
 elif code=='transfer':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='focus';effects=[eff('transfer_resource',2,resource='knowledge',direction='give'),st('coordinated',2,1),eff('shield',sup(.04))];mod={'supplies_delta':1,'coordination_delta':2}
 elif code=='brief':
  cat,target,ap,cd,cost='buff','all_allies',2,2,1;resource='focus';effects=[st('focused',2,1),st('haste',1,1),eff('shield',sup(.035))];mod={'coordination_delta':2,'progress':{'relay':1}}
 elif code=='hope':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',1),eff('heal',sup(.075)),st('determined',2,1)];mod={'target_morale_delta':2,'coordination_delta':1}
 elif code=='rally':
  cat,target,ap,cd,cost='buff','all_allies',2,3,2;effects=[st('inspired',2,1),eff('resource',1,resource='courage'),eff('shield',sup(.03))];mod={'coordination_delta':2}
 elif code=='evacuate':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.12)),st('cloaked',2,1),eff('heal',sup(.05))];mod={'target_morale_delta':1,'progress':{'evacuation':2}}
 elif code=='withdraw':
  cat,target,ap,cd,cost='support','all_allies',2,3,2;effects=[st('cloaked',2,1),eff('shield',sup(.06)),eff('resource',1,resource='stamina')];mod={'coordination_cost':1,'progress':{'withdrawal':2}}
 elif code=='intel':
  cat,target,ap,cd,cost='support','self',1,2,0;resource='knowledge';effects=[eff('resource',2,resource='knowledge'),st('enlightened',2,1),eff('shield',sup(.025))];mod={'coordination_delta':1,'progress':{'relay':1}};oper={'team_intel_delta':2}
 elif code=='links':
  cat,target,ap,cd,cost='support','self',2,2,1;resource='knowledge';effects=[eff('resource',1,resource='knowledge'),st('enlightened',1,1),eff('shield',sup(.04))];mod={'progress':{'relay':2}};oper={'objective_progress':{'links':1+(i%2)},'team_intel_delta':1}
 elif code=='technical':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='knowledge';effects=[eff('shield',sup(.10)),st('coordinated',2,1)];mod={'supplies_delta':1};oper={'objective_progress':{'technical':1+(i%2)},'team_intel_delta':1}
 elif code=='dialogue':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='focus';effects=[eff('heal',sup(.065)),st('enlightened',2,1),eff('resource',1,resource='knowledge')];mod={'target_morale_delta':1};oper={'team_influence_delta':2,'negotiation_power':2}
 elif code=='reveal':
  cat,target,ap,cd,cost='debuff','enemy',2,2,2;resource='knowledge';effects=[hit('curse',.45*p),st(neg,1,.62),st('focused',1,1,to='self')];mod={'progress':{'relay':1}};oper={'reveal':['resistances','intent','passives'][i%3],'team_intel_delta':1}
 elif code=='reserve':
  cat,target,ap,cd,cost='support','self',1,3,1;effects=[eff('resource',2,resource='stamina'),st('determined',2,1),eff('shield',sup(.07))];mod={'supplies_delta':1}
 elif code=='passive':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('passive_mod',sup(.032),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),eff('passive_type',sup(.055),type=typ)]
 elif code=='survival':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('survive',sup(.13)),eff('passive_mod',sup(.025),stat='defense')]
 elif code=='courage':
  cat,target,ap,cd,cost='support','all_allies',2,3,2;effects=[st('determined',2,1),eff('resource',1,resource='courage'),eff('heal',sup(.04))];mod={'coordination_cost':2,'coordination_delta':1}
 elif code=='burst':
  ap,cd,cost=3,3,3;effects=[h(1.42),st(neg,2,.65)];mod={'coordination_cost':1}
 elif code=='ultimate':
  ap,cd,cost=4,4,4;effects=[h(1.60),st(neg,2,.7)];mod={'coordination_cost':2}
 elif code=='area_ultimate':
  cat,target,ap,cd,cost='area','all_enemies',4,4,4;effects=[h(.81),hit('physical',.22*p),st(neg,2,.58)];mod={'coordination_cost':2}
 elif code=='ultimate_heal':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('heal',sup(.16)),eff('cleanse',1),st('recovering',2,1)];mod={'supplies_cost':2,'progress':{'aid':3}}
 elif code=='ultimate_ward':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.145)),st('ancient_seal',2,1),eff('resource',1,resource='courage')];mod={'coordination_cost':2,'progress':{'protection':3}}
 elif code=='ultimate_network':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.10)),eff('heal',sup(.08)),st('coordinated',2,1),eff('resource',1,resource='courage')];mod={'coordination_cost':2,'progress':{'relay':3},'supplies_delta':1};oper={'team_influence_delta':2,'negotiation_power':3}
 elif code=='immunity':
  cat,target,ap,cd,cost='support','ally',2,3,2;effects=[st('temporary_immunity',1,1),eff('shield',sup(.09))];mod={'target_morale_delta':1}
 elif code=='deescalate':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',1),eff('heal',sup(.13)),st('determined',1,1)];mod={'target_morale_delta':1};oper={'team_influence_delta':1,'negotiation_power':1}
 elif code=='summon':
  cat,target,ap,cd,cost='support','self',3,4,3;resource='relic_energy';tid={'ancient_guardian':'sandstone_sentinel','medium':'lantern_wisp','relic_channeler':'relic_echo','occult_scholar':'spirit_scribe'}[cid]
  effects=[{'op':'summon','summon':tid,'power':1},eff('shield',sup(.035))]
 elif code=='petrify':
  cat,target,ap,cd,cost='control','enemy',3,3,2;effects=[hit('arcane',.64*p),st('petrified',1,.70),st('spirit_marked',1,.5)]
 elif code=='forbidden':
  cat,target,ap,cd,cost='buff','self',2,3,2;effects=[st('relic_bound',2,1),eff('resource',2,resource='knowledge'),st('cursed',1,.65,to='self'),eff('shield',sup(.025))];mod={'morale_delta':-1}
 elif code=='terrain':
  cat,target,ap,cd,cost='support','all_allies',2,3,1;effects=[st('coordinated',1,1),eff('shield',sup(.06)),eff('resource',1,resource='stamina')];enc={'counter':['extreme_heat','high_altitude','sandstorm','darkness','unstable_terrain','heavy_rain'][i%6],'clear_statuses':['exhausted','dehydrated','sandblinded']};mod={'coordination_delta':1}
 elif code=='form':
  cat,target,ap,cd,cost='buff','self',2,3,2;resource='relic_energy';form={'ancient_guardian':'awakened_guardian','medium':'spectral_form','relic_channeler':'radiant_statue'}.get(cid,'elemental_form');effects=[{'op':'shapeshift','form':form,'duration':2,'power':1,'to':'self'},eff('shield',sup(.06))]
 elif code=='echo':
  cat,target,ap,cd,cost='buff','ally',2,2,1;effects=[st('enlightened',2,1),st('relic_bound',1,1),eff('resource',2,resource='relic_energy'),eff('shield',sup(.03))]
 else:raise ValueError(code)
 if j>=16 and mod:mod['morale_min']=35 if i%2 else 40
 rank,lv=([(1,1)]*4+[(1,6),(1,8),(1,11),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)])[j]
 # Original human and supernatural classes can all support the team; forms
 # are temporary fictional manifestations, not origin substitutions.
 desc=n+' — '+ '; '.join(e['op']+' '+str(e.get('power',e.get('status',e.get('form',e.get('template',''))))) for e in effects)
 for dct in (mod,oper,enc):
  if dct:desc+='; '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in dct.items())
 tr(desc)
 a={'id':'great_'+cid+'_'+str(j+1),'name':n,'description':desc,'category':cat,'target':target,'rank':rank,'level':lv,'ap':ap,'cooldown':cd,'max_level':5,'accuracy':.94 if target in ('enemy','all_enemies') else 1.,'critical':target in ('enemy','all_enemies'),'effects':effects,'tags':[typ,cid],'weight':1.4 if j<4 else 1,'icon':cat,'animation':typ if target in ('enemy','all_enemies') else 'healing' if any(e['op']=='heal' for e in effects) else 'barrier','icon_prompt':'Centered invented original sandstone and brass emblem for '+label[0]+'; abstract '+cat+' motif, medium neutral gray, no text or real artifacts','classes':[cid]}
 if cat!='passive' and cost:a['resource_costs']={resource:cost}
 if j>=16:a['ability_type']='ultimate';a['cooldown']=max(cd,4);a['resource_costs']={resource:max(cost,4)}
 elif cat=='passive':a['ability_type']='reaction' if code=='survival' else 'passive'
 elif code=='summon':a['ability_type']='active';a['animation']='summon'
 else:a['ability_type']='active'
 if mod:a['support_effect']=mod
 if oper:a['operation_effect']=oper
 if enc:a['encounter_effect']=enc
 skills.append(a)
for i,c in enumerate(classes):
 plan=OPEN[i]+['survival' if i==28 else 'passive','reserve']+PATHS[c['role']]
 for j,code in enumerate(plan):add(i,j,code)
sig=lambda a:(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('support_effect',{}),sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True),json.dumps(a.get('encounter_effect',{}),sort_keys=True))
assert len(skills)==540 and len({sig(a) for a in skills})==540 and len({a['name'] for a in skills})==540
save('content/abilities.json',skills)
# Relic Energy is only allocated to specialists who actually use it.
rr=json.loads((OUT/'content/combat_resources.json').read_text());rr['classes']={c['id']:[r['id'] for r in resources if r['id']!='relic_energy' or c['resource']=='relic_energy'] for c in classes};save('content/combat_resources.json',rr)
# Normal gear only. Museum artifacts are separate authored/researched objects.
SLOT_NAMES=[
('main_hand','Main Hand','Haupthand','Main principale','Mano principal','Mano principale'),('off_hand','Off Hand','Nebenhand','Main secondaire','Mano secundaria','Mano secondaria'),('headwear','Headwear','Kopfbedeckung','Couvre-chef','Sombrero','Copricapo'),('expedition_clothing','Expedition Clothing','Expeditionskleidung','Vêtements d’expédition','Ropa de expedición','Abbigliamento da spedizione'),('outerwear','Outerwear','Oberbekleidung','Vêtement extérieur','Ropa exterior','Capospalla'),('boots','Boots','Stiefel','Bottes','Botas','Stivali'),('gloves','Gloves','Handschuhe','Gants','Guantes','Guanti'),('utility_belt','Utility Belt','Gebrauchsgürtel','Ceinture utilitaire','Cinturón utilitario','Cintura multiuso'),('backpack','Backpack','Rucksack','Sac à dos','Mochila','Zaino'),('class_equipment','Class Equipment','Klassenausrüstung','Équipement de classe','Equipo de clase','Equipaggiamento di classe'),('research_tool','Research Tool','Forschungswerkzeug','Outil de recherche','Herramienta de investigación','Strumento di ricerca'),('personal_keepsake','Personal Keepsake','Persönliches Erinnerungsstück','Souvenir personnel','Recuerdo personal','Ricordo personale'),('protective_equipment','Protective Equipment','Schutzausrüstung','Équipement de protection','Equipo de protección','Equipaggiamento protettivo'),('minor_relic','Minor Relic','Kleines Relikt','Relique mineure','Reliquia menor','Reliquia minore')]
MAT=[
('cloth','Cloth','Stoff','Tissu','Tela','Tessuto'),('leather','Leather','Leder','Cuir','Cuero','Cuoio'),('brass','Brass','Messing','Laiton','Latón','Ottone'),('steel','Steel','Stahl','Acier','Acero','Acciaio'),('paper','Paper','Papier','Papier','Papel','Carta'),('glass','Glass','Glas','Verre','Vidrio','Vetro'),('wood','Wood','Holz','Bois','Madera','Legno'),('stone','Stone','Stein','Pierre','Piedra','Pietra'),('ink','Ink','Tinte','Encre','Tinta','Inchiostro'),('restoration_fiber','Restoration Fiber','Restaurierungsfaser','Fibre de restauration','Fibra de restauración','Fibra di restauro'),('mechanical_parts','Mechanical Parts','Mechanische Teile','Pièces mécaniques','Piezas mecánicas','Parti meccaniche'),('relic_shard','Relic Shard','Reliktsplitter','Fragment de relique','Fragmento de reliquia','Frammento di reliquia')]
MIDS=[a[0] for a in MAT]
# Eight original named base objects in every slot; all six rarities and
# generated level/affix profiles remain available to civilian roles.
GEAR_BASES=[
[('Brass Walking Staff','Messingwanderstab','Bâton de marche en laiton','Bastón de latón','Bastone d’ottone'),('Field Lantern','Feldlaterne','Lanterne de terrain','Farol de campo','Lanterna da campo'),('Explorer’s Satchel','Entdeckertasche','Sacoche d’explorateur','Cartera de explorador','Borsa dell’esploratore'),('Stone Focus','Steinfokus','Focalisateur de pierre','Foco pétreo','Focus di pietra'),('Research Portfolio','Forschungsmappe','Portfolio de recherche','Carpeta de investigación','Cartella di ricerca'),('Antique Survey Pole','Alter Vermessungsstab','Perche de relevé ancienne','Vara de medición antigua','Asta da rilevamento antica'),('Restoration Case','Restaurierungskoffer','Mallette de restauration','Maletín de restauración','Valigetta di restauro'),('Relic Channeling Rod','Reliktkanalisierungsstab','Bâton de canalisation','Vara canalizadora','Bastone di canalizzazione')],
[('Pocket Compass','Taschenkompass','Boussole de poche','Brújula de bolsillo','Bussola da tasca'),('Map Case','Kartenetui','Étui de carte','Estuche de mapas','Custodia per mappe'),('Canvas Notebook','Leinennotizbuch','Carnet en toile','Cuaderno de lona','Taccuino di tela'),('Pocket Torch','Taschenlampe','Lampe de poche','Linterna','Torcia'),('Brass Focus Disk','Messingfokusscheibe','Disque de laiton','Disco de latón','Disco di ottone'),('Small Field Glasses','Kleines Fernglas','Petites jumelles','Prismáticos pequeños','Piccolo binocolo'),('Museum Folio','Museumsfolio','Folio de musée','Folio de museo','Folio museale'),('Polished Stone Fragment','Poliertes Steinfragment','Fragment de pierre poli','Fragmento de piedra pulido','Frammento di pietra levigato')],
[('Canvas Expedition Hat','Leinenexpeditionshut','Chapeau d’expédition en toile','Sombrero de expedición de lona','Cappello da spedizione in tela'),('Pith Helmet','Tropenhelm','Casque colonial de liège','Salacot de corcho','Casco di sughero'),('Wool Cap','Wollmütze','Bonnet de laine','Gorro de lana','Berretto di lana'),('Weathered Fedora','Verwitterter Fedora','Fedora patiné','Fedora desgastado','Fedora consumato'),('Cotton Headscarf','Baumwollkopftuch','Foulard de coton','Pañuelo de algodón','Foulard di cotone'),('Winter Hood','Winterkapuze','Capuche d’hiver','Capucha de invierno','Cappuccio invernale'),('Flight Cap','Flugmütze','Cagoule d’aviateur','Gorro de vuelo','Berretto da volo'),('Wide-Brimmed Hat','Breitkrempiger Hut','Chapeau à larges bords','Sombrero de ala ancha','Cappello a tesa larga')],
[('Linen Field Shirt','Leinenfeldhemd','Chemise de terrain en lin','Camisa de campo de lino','Camicia da campo in lino'),('Canvas Trousers','Leinenhose','Pantalon de toile','Pantalón de lona','Pantaloni di tela'),('Wool Travel Suit','Wollreiseanzug','Costume de voyage en laine','Traje de viaje de lana','Completo da viaggio in lana'),('Cotton Blouse','Baumwollbluse','Blouse de coton','Blusa de algodón','Camicetta di cotone'),('Work Overalls','Arbeitsanzug','Salopette de travail','Mono de trabajo','Tuta da lavoro'),('Knitted Pullover','Strickpullover','Pull tricoté','Jersey tejido','Maglione a maglia'),('Field Vest','Feldweste','Gilet de terrain','Chaleco de campo','Gilet da campo'),('Travel Ensemble','Reisegarnitur','Ensemble de voyage','Conjunto de viaje','Completo da viaggio')],
[('Leather Expedition Jacket','Lederexpeditionsjacke','Veste d’expédition en cuir','Chaqueta de expedición de cuero','Giacca da spedizione in cuoio'),('Canvas Raincoat','Leinenregenmantel','Imperméable en toile','Impermeable de lona','Impermeabile in tela'),('Winter Greatcoat','Wintermantel','Grand manteau d’hiver','Abrigo de invierno','Cappotto invernale'),('Wool Cardigan','Wollstrickjacke','Cardigan de laine','Cárdigan de lana','Cardigan di lana'),('Light Travel Coat','Leichter Reisemantel','Manteau de voyage léger','Abrigo ligero de viaje','Cappotto leggero da viaggio'),('Quilted Jacket','Steppjacke','Veste matelassée','Chaqueta acolchada','Giacca trapuntata'),('Weathered Trenchcoat','Verwitterter Trenchcoat','Trench-coat patiné','Gabardina desgastada','Trench consumato'),('Cold-Weather Lining','Kälteschutzfutter','Doublure hivernale','Forro para frío','Fodera per freddo')],
[('Leather Walking Boots','Lederwanderstiefel','Bottes de marche en cuir','Botas de cuero','Stivali da marcia in cuoio'),('Rugged Work Boots','Robuste Arbeitsstiefel','Bottes de travail robustes','Botas de trabajo resistentes','Stivali da lavoro robusti'),('Wool-Lined Boots','Wollgefütterte Stiefel','Bottes doublées de laine','Botas forradas de lana','Stivali foderati di lana'),('Lace-Up Field Shoes','Feldschnürschuhe','Chaussures de terrain lacées','Zapatos de campo con cordones','Scarpe da campo stringate'),('Canvas Walking Shoes','Leinenwanderschuhe','Chaussures de marche en toile','Zapatos de lona','Scarpe da marcia in tela'),('Cold-Region Boots','Kälteregionsstiefel','Bottes pour régions froides','Botas de región fría','Stivali per regioni fredde'),('Mountain Boots','Bergstiefel','Bottes de montagne','Botas de montaña','Stivali da montagna'),('Expedition Trail Boots','Expeditionswanderstiefel','Bottes de piste d’expédition','Botas de sendero','Stivali da spedizione')],
[('Leather Work Gloves','Lederarbeitshandschuhe','Gants de travail en cuir','Guantes de trabajo de cuero','Guanti da lavoro in cuoio'),('Wool Mittens','Wollfäustlinge','Moufles de laine','Manoplas de lana','Moffole di lana'),('Canvas Gloves','Leinenhandschuhe','Gants de toile','Guantes de lona','Guanti di tela'),('Cotton Handling Gloves','Baumwollschutzhandschuhe','Gants de manipulation en coton','Guantes de manejo de algodón','Guanti da manipolazione in cotone'),('Lined Winter Gloves','Gefütterte Winterhandschuhe','Gants d’hiver doublés','Guantes de invierno forrados','Guanti invernali foderati'),('Restoration Gloves','Restaurierungshandschuhe','Gants de restauration','Guantes de restauración','Guanti da restauro'),('Reinforced Gloves','Verstärkte Handschuhe','Gants renforcés','Guantes reforzados','Guanti rinforzati'),('Travel Gloves','Reisehandschuhe','Gants de voyage','Guantes de viaje','Guanti da viaggio')],
[('Canvas Belt','Leinengürtel','Ceinture de toile','Cinturón de lona','Cintura di tela'),('Leather Belt','Ledergürtel','Ceinture de cuir','Cinturón de cuero','Cintura di cuoio'),('Research Belt','Forschergürtel','Ceinture de recherche','Cinturón de investigación','Cintura da ricerca'),('Travel Belt','Reisegürtel','Ceinture de voyage','Cinturón de viaje','Cintura da viaggio'),('Supply Belt','Vorratsgürtel','Ceinture de fournitures','Cinturón de suministros','Cintura per scorte'),('Workshop Belt','Werkstattgürtel','Ceinture d’atelier','Cinturón de taller','Cintura da officina'),('Field Utility Belt','Feldgebrauchsgürtel','Ceinture utilitaire de terrain','Cinturón utilitario de campo','Cintura multiuso da campo'),('Reinforced Expedition Belt','Verstärkter Expeditionsgürtel','Ceinture d’expédition renforcée','Cinturón de expedición reforzado','Cintura da spedizione rinforzata')],
[('Canvas Rucksack','Leinenrucksack','Sac à dos de toile','Mochila de lona','Zaino di tela'),('Leather Knapsack','Lederranzen','Sacoche de cuir','Mochila de cuero','Zaino in cuoio'),('Travel Pack','Reiserucksack','Sac de voyage','Mochila de viaje','Zaino da viaggio'),('Field Supply Pack','Feldvorratsrucksack','Sac de fournitures','Mochila de suministros','Zaino per scorte'),('Research Backpack','Forscherrucksack','Sac de recherche','Mochila de investigación','Zaino da ricerca'),('Wool-Lined Pack','Wollgefütterter Rucksack','Sac doublé de laine','Mochila forrada de lana','Zaino foderato di lana'),('Climbing Pack','Bergrucksack','Sac d’alpinisme','Mochila de montaña','Zaino da montagna'),('Expedition Carryall','Expeditionstragetasche','Sac d’expédition','Bolsa de expedición','Borsa da spedizione')],
[('Archaeologist’s Brush Set','Archäologenpinselset','Set de pinceaux d’archéologue','Juego de pinceles de arqueólogo','Set di pennelli da archeologo'),('Linguist’s Notebook','Linguistennotizbuch','Carnet de linguiste','Cuaderno de lingüista','Taccuino del linguista'),('Period Camera','Zeitgenössische Kamera','Appareil photo d’époque','Cámara de época','Fotocamera d’epoca'),('Medic’s Case','Sanitätskoffer','Mallette médicale','Maletín médico','Valigetta medica'),('Mechanic’s Tool Roll','Mechanikerwerkzeugrolle','Trousse de mécanicien','Estuche de mecánico','Rotolo degli attrezzi'),('Cartographer’s Folio','Kartografenfolio','Folio de cartographe','Folio de cartógrafo','Folio del cartografo'),('Occult Research Case','Okkultforschungsmappe','Mallette de recherche occulte','Maletín de investigación oculta','Valigetta di ricerca occulta'),('Guardian Focus Stone','Wächterfokusstein','Pierre de focalisation du gardien','Piedra de foco guardián','Pietra del focus guardiano')],
[('Brass Magnifier','Messinglupe','Loupe de laiton','Lupa de latón','Lente d’ottone'),('Museum Measuring Rule','Museumsmesslineal','Règle de mesure du musée','Regla de medición del museo','Righello museale'),('Glass Sample Case','Glasprobenetui','Étui d’échantillons en verre','Estuche de muestras de vidrio','Custodia campioni di vetro'),('Archival Folio','Archivfolio','Folio d’archives','Folio de archivo','Folio d’archivio'),('Survey Notebook','Vermessungsnotizbuch','Carnet de relevés','Cuaderno de levantamiento','Taccuino di rilievo'),('Geological Lens','Geologische Lupe','Loupe géologique','Lupa geológica','Lente geologica'),('Inscription Portfolio','Inschriftenmappe','Portfolio d’inscriptions','Carpeta de inscripciones','Cartella di iscrizioni'),('Relic Research Disk','Reliktforschungsscheibe','Disque de recherche de reliques','Disco de investigación de reliquias','Disco di ricerca reliquie')],
[('Family Photograph','Familienfotografie','Photo de famille','Fotografía familiar','Fotografia di famiglia'),('Old Letter','Alter Brief','Vieille lettre','Carta antigua','Vecchia lettera'),('Pocket Watch','Taschenuhr','Montre de poche','Reloj de bolsillo','Orologio da tasca'),('Friendship Locket','Freundschaftsmedaillon','Médaillon d’amitié','Medallón de amistad','Medaglione dell’amicizia'),('Trail Diary','Reisetagebuch','Journal de voyage','Diario de viaje','Diario di viaggio'),('Research Memento','Forschungserinnerung','Souvenir de recherche','Recuerdo de investigación','Ricordo di ricerca'),('Gift Compass','Geschenkkompass','Boussole offerte','Brújula regalada','Bussola donata'),('Fictional Memory Charm','Fiktionaler Erinnerungsanhänger','Charme de mémoire fictif','Amuleto ficticio de memoria','Amuleto immaginario della memoria')],
[('Wool Blanket','Wolldecke','Couverture de laine','Manta de lana','Coperta di lana'),('Protective Canvas Wrap','Leinenschutzumhang','Protection en toile','Envoltura protectora de lona','Protezione in tela'),('Weatherproof Lining','Wetterschutzfutter','Doublure imperméable','Forro impermeable','Fodera impermeabile'),('Padded Shoulder Wrap','Gepolsterter Schulterumhang','Châle matelassé','Chal acolchado','Scialle imbottito'),('Cold-Weather Wrap','Kälteschutzumhang','Protection contre le froid','Protección contra el frío','Protezione dal freddo'),('Stone Protective Plate','Steinschutzplatte','Plaque protectrice de pierre','Placa protectora de piedra','Piastra protettiva di pietra'),('Warding Medallion','Schutzmedaillon','Médaillon protecteur','Medallón protector','Medaglione protettivo'),('Ancient Seal Replica','Replik eines uralten Siegels','Réplique de sceau antique','Réplica de sello antiguo','Replica di sigillo antico')],
[('Amber Focus Charm','Bernsteinfokusanhänger','Charme d’ambre','Amuleto de ámbar','Amuleto d’ambra'),('Brass Horizon Seal','Messinghorizontsiegel','Sceau d’horizon en laiton','Sello de horizonte de latón','Sigillo d’orizzonte in ottone'),('Jade Echo Stone','Jadeechostein','Pierre d’écho en jade','Piedra de eco de jade','Pietra d’eco di giada'),('Obsidian Ring Replica','Obsidiansiegelreplik','Réplique d’anneau d’obsidienne','Réplica de anillo de obsidiana','Replica di anello d’ossidiana'),('Lantern Spirit Focus','Laternengeistfokus','Focus d’esprit-lanterne','Foco de espíritu de linterna','Focus di spirito lanterna'),('Silver Archive Charm','Silberarchivanhänger','Charme d’archive argenté','Amuleto de archivo plateado','Amuleto d’archivio argentato'),('Radiant Warding Token','Strahlende Schutzmarke','Jeton protecteur rayonnant','Ficha protectora radiante','Gettone protettivo radiante'),('Unwritten Horizon Token','Ungeschriebene Horizontmarke','Jeton d’horizon non écrit','Ficha de horizonte no escrito','Gettone di orizzonte non scritto')]]
boss_ids=['boss_'+x for x in ['sandstone_gate','archive_echo','emerald_sentinel','frost_vault','veiled_curator','tidal_effigy','stone_labyrinth','last_observatory','dawn_compass','seventh_horizon','jade_mirror','snowbound_bell','court_of_echoes','submerged_lantern','awakened_archive','final_horizon']]
raid_ids=['raid_'+x.removeprefix('boss_') for x in boss_ids[8:]]
all_sets=allsets
for i,(id,n,*langs) in enumerate(SLOT_NAMES):
 all_sets['great_set_'+id]={'name':n+' Collection','theme':'Coordinated period interwar gear and original fictional relic motifs in brass, leather and stone','bonuses':{'2':{['hp','attack','defense','initiative'][i%4]:2},'4':{'status_accuracy':.006,'status_resistance':.006}},'boss_only':False}
for id in boss_ids+raid_ids+['chambers_of_eternity','research_trials']:
 all_sets[id+'_set']={'name':title(id.replace('boss_','').replace('raid_',''))+' Collection','theme':'Original horizon and museum motif in muted brass and sandstone','bonuses':{'2':{'defense':1.5},'3':{'accuracy':.007},'4':{'attack':2.1,'status_resistance':.007}},'boss_only':True}
gear=orig('content/gear_rules.json')
gear.update(slots=SLOTS,slot_labels={row[0]:tr(*row[1:]) for row in SLOT_NAMES},sets=all_sets,bases={},affixes={},prefix=['Common','Uncommon','Refined','Distinguished','Legendary','Mythic'],boss_sets={id:id+'_set' for id in boss_ids},raid_sets={id:id+'_set' for id in raid_ids},tower_set='chambers_of_eternity_set',bounty_set='research_trials_set',material_definitions=[],slot_metadata={},categories={},slot_requirements={},slot_exclusions={},workshop_materials={'components':'mechanical_parts','alloy':'steel','cores':'relic_shard'},workshop_extra={'salvage':{'cloth':1},'upgrade':{'glass':1},'reroll':{'brass':1}})
for id,n,*langs in MAT:gear['material_definitions'].append(dict(id=id,name=tr(n,*langs),description=n+': abstract period-inspired crafting material.',icon_prompt=f'Single centered depiction of {n.lower()}; medium gray background, full margins, no actual writing or diagram'))
equipment=[]
for i,(id,n,*langs) in enumerate(SLOT_NAMES):
 stat=['attack','defense','hp','defense','hp','initiative','accuracy','defense','resistance','status_accuracy','status_accuracy','status_resistance','resistance','initiative'][i]
 gear['slot_metadata'][id]={'type':id,'optional':True}
 gear['categories'][id]={'id':id,'name':n,'description':'Original fictional period-inspired game gear for '+n.lower()+'.','slots':[id],'icon':'package','icon_prompt':'One centered '+n.lower()+' object with period 1930s or fictional supernatural design, medium gray, no text','prompt':'One isolated original period-inspired '+n.lower()+' object, medium-gray background, clear silhouette, no real museum object or readable text','sets':list(all_sets)}
 gear['affixes'][id]=[[stat],list(dict.fromkeys([stat,'attack','accuracy','hp','defense','initiative','status_resistance','crit','evasion']))]
 bl=[]
 for j,row_names in enumerate(GEAR_BASES[i]):
  b=tr(*row_names);bid=slug(b);vis=f'One original fictional interwar adventure object, {b.lower()} isolated on medium neutral gray, warm authentic period or fantasy materials; no recognizable real museum artifact or readable writing'
  row=dict(id=bid,name=b,category=id,visual=vis)
  if id in ('personal_keepsake','minor_relic'):
   row['passive_effects']=[{'op':'passive_mod','power':.018+j*.001,'stat':['status_resistance','initiative','defense','healing'][j%4],'resource_condition':{'resource':'courage' if id=='personal_keepsake' else 'focus','min':0}}]
  elif i in (0,9,10,12) and j in (4,5):row['passive_effects']=[{'op':'passive_mod','power':.021,'stat':'healing' if i in (0,9) else 'status_accuracy' if i==10 else 'defense'}]
  # Binding by actual professional or supernatural lineage, always compatible
  # with the intended slot and body plan.
  if id=='class_equipment' and j==6:row.update(requirements={'classes':['occult_scholar','cursebreaker','medium','relic_channeler']},binding_chance=.35)
  if id=='minor_relic' and j==7:row.update(requirements={'group:expedition_society':['eternal_guardians','order_of_the_obsidian_sun','awakened_ancients']},binding_chance=.35)
  bl.append(row)
  catalog=dict(id='catalog_'+id+'_'+bid,name=b,slot=id,category=id,bonuses={stat:2.1 if stat in ('hp','attack','defense','initiative') else .007},cost=16+j*4,rank=min(6,1+j))
  if 'passive_effects' in row:catalog['passive_effects']=row['passive_effects']
  equipment.append(catalog)
 gear['bases'][id]=bl
save('content/gear_rules.json',gear);save('content/equipment.json',equipment)
def art(n):return 'Single centered invented 1930s adventure brass-and-sandstone emblem of '+n+', medium gray, no text, actual historical artifact or technical diagram'
craft=orig('content/crafting.json');craft.update(stations={},categories={},recipes={},components={},enchantments={},combat_materials=[])
for id,n,g,f,s,ii in [('workshop','Workshop','Werkstatt','Atelier','Taller','Officina'),('restoration_laboratory','Restoration Laboratory','Restaurierungslabor','Laboratoire de restauration','Laboratorio de restauración','Laboratorio di restauro'),('research_archive','Research Archive','Forschungsarchiv','Archives de recherche','Archivo de investigación','Archivio della ricerca')]:
 craft['stations'][id]={'id':id,'name':tr(n,g,f,s,ii),'description':'A fictional game location for managing expedition equipment.','icon_prompt':art(n),'background_prompt':'Wide period 1930s workshop interior with closed cases and softly lit shelves, no actual technical detail or readable text.'}
for i,(id,n,*langs) in enumerate(SLOT_NAMES):
 craft['categories'][id]={'id':id,'name':n+' Exchange','description':'Acquire new compatible game items using abstract materials.','icon_prompt':art(n)}
 for j in range(3):
  rid='great_recipe_'+id+'_'+str(j);name=['Standard','Refined','Distinguished'][j]+' '+n+' Exchange'
  craft['recipes'][rid]={'id':rid,'name':name,'description':'Acquire one fictional item using compatible game materials.','icon_prompt':art(name),'station':['workshop','restoration_laboratory','research_archive'][i%3],'category':id,'cost':{'training':8+j*9,'promotion':j*5,'materials':{MIDS[(i+j)%12]:3+j,MIDS[(i+j+2)%12]:2}},'duration':j*20,'unlocks':{'min_level':1+j*20},'result':{'kind':'gear','base_ids':[id+':'+x['id'] for x in gear['bases'][id][:6]],'rarity_weights':{str(j+1):4,str(j+2):2},'level':1+j*18,'amount':1}}
for i,(id,n,*langs) in enumerate(MAT):
 if i<9:
  stat=['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]
  craft['components'][id]={'id':id,'name':n,'description':'A small optional abstract game enhancement.','icon_prompt':art(n),'type':['focus','balance','reserve'][i%3],'material_id':id,'rarity':2+i%4,'bonuses':{stat:.006 if i%6<4 else 1.5}}
for id,n,stat,value in [('knowledge_reserve','Knowledge Reserve','resource_regen:knowledge',1),('focus_reserve','Focus Reserve','resource_start:focus',1),('stamina_reserve','Stamina Reserve','resource_start:stamina',1),('steady_readiness','Steady Readiness','evasion',.007),('shared_expertise','Shared Expertise','status_accuracy',.007),('personal_support','Personal Support','accuracy',.007)]:
 craft['enchantments'][id]={'id':id,'name':n,'description':'A bounded abstract game enhancement.','icon_prompt':art(n),'rarity':3,'max_level':1 if stat.startswith('resource_') else 2,'bonuses':{stat:value},'cost':{'training':8,'promotion':0,'materials':{'mechanical_parts':2,'cloth':1}},'remove_cost':{'training':2,'promotion':0,'materials':{}},'removable':True,'remove_refund':0}
for tid,defn in craft['socket_types'].items():defn.update(name=title(tid)+' Adjustment',description='A bounded fictional augmentation receptacle.',icon_prompt=art(tid+' adjustment'))
for i in [1,3,5]:craft['combat_materials'].append({'min_rank':i,'rolls':2+i//2,'chance':.92,'amount':[1,i//2+2],'weights':{id:4 if j<4 else 2 if j<8 else 1 for j,id in enumerate(MIDS)}})
save('content/crafting.json',craft)
market=orig('content/market.json');market['supplies'].update(name='Expedition Reserve',description='Original fictional period-inspired equipment materials.',materials={'cloth':5,'mechanical_parts':4,'steel':3,'restoration_fiber':2,'paper':2});save('content/market.json',market)
progression=orig('content/progression.json');progression['tier_names']=['New Member','Expedition Associate','Experienced Explorer','Senior Explorer','Discovery Specialist','Distinguished Explorer']
for entry,n,g,f,s,ii in zip(progression['token_definitions'],['Common Invitation','Uncommon Invitation','Rare Invitation','Epic Invitation','Legendary Invitation','Mythic Invitation'],['Gewöhnliche Einladung','Ungewöhnliche Einladung','Seltene Einladung','Epische Einladung','Legendäre Einladung','Mythische Einladung'],['Invitation commune','Invitation inhabituelle','Invitation rare','Invitation épique','Invitation légendaire','Invitation mythique'],['Invitación común','Invitación poco común','Invitación rara','Invitación épica','Invitación legendaria','Invitación mítica'],['Invito comune','Invito non comune','Invito raro','Invito epico','Invito leggendario','Invito mitico']):entry['name']=tr(n,g,f,s,ii)
save('content/progression.json',progression)

# 30 career trees with class-specific priorities, and 12 universal disciplines.
def talent_effect(stat,amount):
 return {'stat':stat,'label':title(stat),'mode':'relative' if stat in ('hp','attack','defense','initiative','healing_power','shield_power') else 'add','amount':amount}
trees=[]
for i,(cid,c) in enumerate(zip(CIDS,classes)):
 tid='great_tree_'+cid;n=c['name']+' Specialization';root=tid+'_root'
 nodes=[dict(id=root,name=c['name']+' Foundation',description='Unlock four bounded professional paths.',position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt=art(n))]
 role=c['role']
 paths={'healer':[('Expedition Medicine','healing_power'),('Preventive Care','status_resistance'),('Field Support','shield_power'),('Supply Stewardship','resource_max:'+c['resource'])], 'damage':[('Measured Effort','attack'),('Protective Support','defense'),('Steady Focus','accuracy'),('Endurance','resource_max:'+c['resource'])], 'controller':[('Ancient Research','status_accuracy'),('Artifact Analysis','accuracy'),('Curse Study','status_resistance'),('Patient Observation','resource_max:'+c['resource'])], 'tank':[('Emergency Protection','shield_power'),('Steady Resolve','defense'),('Mutual Support','status_resistance'),('Endurance','resource_max:'+c['resource'])], 'support':[('Research Collaboration','healing_power'),('Expedition Coordination','initiative'),('Shared Courage','status_resistance'),('Reserve Management','resource_max:'+c['resource'])], 'summoner':[('Relic Channeling','status_accuracy'),('Spectral Expertise','defense'),('Guardian Bond','status_resistance'),('Relic Reserves','resource_max:'+c['resource'])]}[role]
 for j,(path,stat) in enumerate(paths):
  pid=tid+'_path'+str(j);x=110+j*245;initial='initiative' if j==3 else stat
  nodes.append(dict(id=pid,name=path,description='A bounded professional specialization.',position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root,'ranks':1}],effects=[talent_effect(initial,.015)],icon_prompt=art(path)))
  extra=talent_effect(stat,1) if j==3 else talent_effect('damage_resistance:'+C[i][7],.025) if j==2 else talent_effect('opening_shield',.035) if j==1 else talent_effect('support_healing' if False else 'healing_power',.035) if role in ('healer','support') else talent_effect('damage_bonus:'+C[i][7],.035)
  nodes.append(dict(id=pid+'_mastery',name=path+' Mastery',description='Choose one advanced specialization.',position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(initial,.023),extra],exclusive_group=tid+'_exclusive',icon_prompt=art(path)))
 trees.append(dict(id=tid,name=n,description='Choose one of four advanced paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=art(n),background_prompt='Muted archive paper, subtle decorative brass edges and abstract lines, no readable text'))
for n,stat,resource in [('Protection','defense','stamina'),('Courage Support','status_resistance','courage'),('Scholarly Research','status_accuracy','knowledge'),('Artifact Dialogue','status_resistance','courage'),('Team Coordination','initiative','focus'),('Workshop Expertise','defense','stamina'),('Clear Observation','accuracy','focus'),('Mutual Aid','shield_power','courage'),('Endurance','hp','stamina'),('Relief and Recovery','healing_power','courage'),('Expedition Management','initiative','focus'),('Calm Under Pressure','evasion','courage')]:
 tid='great_special_'+slug(n);root=tid+'_root'
 nodes=[dict(id=root,name=n+' Foundation',description='A small optional profession specialization.',position={'x':320,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect(stat,.009)],icon_prompt=art(n)),
 dict(id=tid+'_reserve',name=n+' Reserve',description='Advanced bounded pool development.',position={'x':320,'y':240},cap=1,cost=2,level=20,rank=2,requires=[{'id':root,'ranks':2}],effects=[talent_effect('resource_max:'+resource,1)],icon_prompt=art(n))]
 trees.append(dict(id=tid,name=n,description='A universal professional discipline.',classes=[],groups=[],cap=3,nodes=nodes,icon_prompt=art(n),background_prompt='Subtle charcoal vintage paper and brass line texture, no readable text'))
save('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':trees})
# 84 independently authored strengths, limitations and mixed tendencies.
# Neutral tendencies are mechanically mixed (positive+negative), as supported
# by the existing engine. None are assigned by nationality or gender.
TRAITS=[
('Born Explorer','Geborener Entdecker','Explorateur-né','Explorador nato','Esploratore nato','positive','expedition_reward',.045,'initiative',.018),
('Ancient Knowledge','Uraltes Wissen','Connaissance antique','Conocimiento antiguo','Conoscenza antica','positive','status_accuracy',.027,'xp',.03),
('Desert Hardened','Wüstenerprobt','Endurci au désert','Curtido en el desierto','Temprato nel deserto','positive','resistance:sand',.04,'resource_regen',.05),
('Mountain Born','Bergerprobt','Né des montagnes','Nacido en montañas','Nato in montagna','positive','resistance:environmental',.035,'expedition_reward',.026),
('Curse Resistant','Fluchresistent','Résistant aux malédictions','Resistente a maldiciones','Resistente alle maledizioni','positive','resistance:curse',.05,'status_resistance',.02),
('Curious Mind','Neugieriger Geist','Esprit curieux','Mente curiosa','Mente curiosa','positive','xp',.045,'status_accuracy',.02),
('Quick Thinker','Schnelldenker','Esprit vif','Pensamiento rápido','Pensiero rapido','positive','initiative',.035,'accuracy',.012),
('Natural Linguist','Sprachtalent','Linguiste naturel','Lingüista natural','Linguista naturale','positive','status_accuracy',.027,'attribute:intelligence',.015),
('Relic Sensitive','Reliktsensitiv','Sensible aux reliques','Sensible a reliquias','Sensibile alle reliquie','positive','status_accuracy',.028,'resistance:arcane',.025),
('Protective Instinct','Schutzinstinkt','Instinct protecteur','Instinto protector','Istinto protettivo','positive','defense',.03,'team_support',.018),
('Superstitious','Abergläubisch','Superstitieux','Supersticioso','Superstizioso','mixed','resistance:curse',.045,'status_resistance',-.018),
('Fearless','Furchtlos','Intrépide','Intrépido','Impavido','positive','status_resistance',.03,'attribute:willpower',.015),
('Reckless Explorer','Leichtsinniger Entdecker','Explorateur téméraire','Explorador temerario','Esploratore spericolato','mixed','attack',.035,'defense',-.025),
('Claustrophobic','Platzängstlich','Claustrophobe','Claustrofóbico','Claustrofobico','negative','status_resistance',-.022,'initiative',-.012),
('Meticulous Researcher','Akribischer Forscher','Chercheur méticuleux','Investigador meticuloso','Ricercatore meticoloso','positive','xp',.042,'status_accuracy',.025),
('Unlucky Collector','Pechsammler','Collectionneur malchanceux','Coleccionista desafortunado','Collezionista sfortunato','mixed','xp',.022,'status_resistance',-.018),
('Reliable','Verlässlich','Fiable','Fiable','Affidabile','positive','team_synergy',.026,'xp',.025),
('Precise','Sorgfältig','Précis','Preciso','Preciso','positive','accuracy',.025,'attribute:dexterity',.018),
('Empathetic','Einfühlsam','Empathique','Empático','Empatico','positive','support_healing',.042,'status_resistance',.012),
('Tireless','Unermüdlich','Infatigable','Incansable','Instancabile','positive','hp',.033,'resource_regen',.055),
('Methodical','Methodisch','Méthodique','Metódico','Metodico','positive','status_accuracy',.022,'xp',.026),
('Observant','Aufmerksam','Observateur','Observador','Osservatore','positive','accuracy',.022,'status_accuracy',.018),
('Adaptable','Anpassungsfähig','Adaptable','Adaptable','Adattabile','positive','evasion',.018,'initiative',.023),
('Generous','Großzügig','Généreux','Generoso','Generoso','positive','support_healing',.035,'team_support',.022),
('Encouraging','Ermutigend','Encourageant','Alentador','Incoraggiante','positive','team_support',.027,'status_resistance',.019),
('Disciplined','Diszipliniert','Discipliné','Disciplinado','Disciplinato','positive','attribute:discipline',.025,'status_accuracy',.014),
('Optimistic','Optimistisch','Optimiste','Optimista','Ottimista','positive','status_resistance',.023,'team_synergy',.018),
('Practical','Praktisch','Pragmatique','Práctico','Pratico','positive','expedition_reward',.033,'resource_regen',.06),
('Resilient','Widerstandsfähig','Résilient','Resiliente','Resiliente','positive','hp',.03,'resistance',.015),
('Dependable Organizer','Verlässlicher Organisator','Organisateur fiable','Organizador fiable','Organizzatore affidabile','positive','team_synergy',.023,'initiative',.021),
('Considerate','Rücksichtsvoll','Prévenant','Considerado','Premuroso','positive','support_healing',.033,'team_support',.016),
('Curious','Neugierig','Curieux','Curioso','Curioso','positive','xp',.04,'attribute:intelligence',.02),
('Humble','Bescheiden','Humble','Humilde','Umile','positive','team_synergy',.022,'status_resistance',.016),
('Ingenuous','Unbefangen','Ingénu','Ingenuo','Ingenuo','mixed','team_support',.018,'status_accuracy',-.012),
('Independent','Unabhängig','Indépendant','Independiente','Indipendente','mixed','initiative',.028,'team_synergy',-.015),
('Reserved','Zurückhaltend','Réservé','Reservado','Riservato','mixed','status_resistance',.022,'team_support',-.012),
('Talkative','Gesprächig','Bavard','Hablador','Loquace','mixed','team_support',.022,'status_accuracy',-.013),
('Perfectionist','Perfektionistisch','Perfectionniste','Perfeccionista','Perfezionista','mixed','accuracy',.028,'initiative',-.016),
('Skeptical','Skeptisch','Sceptique','Escéptico','Scettico','mixed','status_accuracy',.027,'team_support',-.013),
('Restless','Rastlos','Agité','Inquieto','Irrequieto','mixed','initiative',.029,'status_resistance',-.015),
('Sentimental','Sentimental','Sentimental','Sentimental','Sentimentale','mixed','team_synergy',.025,'status_resistance',-.017),
('Formal','Förmlich','Formel','Formal','Formale','mixed','status_accuracy',.023,'team_support',-.013),
('Spontaneous','Spontan','Spontané','Espontáneo','Spontaneo','mixed','initiative',.026,'accuracy',-.014),
('Protective to a Fault','Überfürsorglich','Trop protecteur','Sobreprotector','Iperprotettivo','mixed','support_healing',.04,'attack',-.018),
('Solitary','Einzelgänger','Solitaire','Solitario','Solitario','mixed','evasion',.023,'team_synergy',-.021),
('Overcautious','Übervorsichtig','Trop prudent','Excesivamente cauto','Troppo cauto','mixed','defense',.03,'initiative',-.022),
('Determined','Entschlossen','Déterminé','Decidido','Determinato','positive','attribute:willpower',.03,'status_resistance',.02),
('Analytical','Analytisch','Analytique','Analítico','Analitico','positive','status_accuracy',.028,'attribute:intelligence',.015),
('Steady Routine','Beständige Routine','Routine stable','Rutina estable','Routine stabile','mixed','resource_regen',.07,'evasion',-.011),
('Strained','Belastet','Sous tension','Tenso','Sotto tensione','negative','status_resistance',-.022,'initiative',-.01),
('Absent-minded','Zerstreut','Distrait','Distraído','Distratto','negative','accuracy',-.023,'status_accuracy',-.011),
('Easily Tired','Schnell ermüdet','Vite fatigué','Fatiga fácil','Facilmente stanco','negative','hp',-.027,'resource_regen',-.045),
('Hesitant','Zögerlich','Hésitant','Vacilante','Esitante','negative','initiative',-.024,'accuracy',-.012),
('Forgetful','Vergesslich','Oublieux','Olvidadizo','Dimentico','negative','status_accuracy',-.02,'expedition_reward',-.018),
('Impatient','Ungeduldig','Impatient','Impaciente','Impaziente','mixed','initiative',.024,'status_resistance',-.016),
('Uncertain','Unsicher','Incertain','Incierto','Incerto','negative','status_accuracy',-.024,'team_support',-.011),
('Burned Out','Ausgelaugt','Épuisé','Agotado','Esausto','negative','resource_regen',-.05,'initiative',-.018),
('Withdrawn','In sich gekehrt','Renfermé','Retraído','Chiuso','negative','team_support',-.017,'team_synergy',-.017),
('Rigid','Unflexibel','Rigide','Rígido','Rigido','mixed','defense',.022,'evasion',-.017),
('Anxious','Besorgt','Anxieux','Ansioso','Ansioso','negative','status_resistance',-.02,'accuracy',-.012),
('Disorganized','Unorganisiert','Désorganisé','Desorganizado','Disorganizzato','negative','expedition_reward',-.025,'status_accuracy',-.016),
('Sensitive','Sensibel','Sensible','Sensible','Sensibile','mixed','support_healing',.026,'status_resistance',-.013),
('Self-Doubting','Selbstzweifelnd','Doute de soi','Duda de sí','Dubbioso di sé','negative','initiative',-.019,'team_synergy',-.016),
('Distracted','Abgelenkt','Distrait temporaire','Distraído temporal','Distratto temporaneo','negative','accuracy',-.02,'initiative',-.01),
('Slow to Trust','Vertraut langsam','Confiance lente','Confía despacio','Fiducia lenta','negative','team_synergy',-.023,'team_support',-.009),
('Stoic','Stoisch','Stoïque','Estoico','Stoico','mixed','status_resistance',.027,'support_healing',-.015),
('Friendly','Freundlich','Amical','Amistoso','Amichevole','positive','team_synergy',.023,'support_healing',.022),
('Medical Experience','Medizinische Erfahrung','Expérience médicale','Experiencia médica','Esperienza medica','positive','support_healing',.051,'attribute:intelligence',.013),
('Classroom Experience','Unterrichtserfahrung','Expérience pédagogique','Experiencia docente','Esperienza didattica','positive','team_support',.023,'xp',.027),
('Workshop Experience','Werkstatterfahrung','Expérience d’atelier','Experiencia de taller','Esperienza in officina','positive','resource_regen',.075,'attribute:dexterity',.016),
('Careful Archivist','Sorgfältiger Archivar','Archiviste attentif','Archivero cuidadoso','Archivista attento','positive','status_accuracy',.024,'xp',.026),
('Farm Routine','Landwirtschaftsroutine','Routine agricole','Rutina agrícola','Routine agricola','positive','hp',.027,'expedition_reward',.025),
('Railway Routine','Bahnroutine','Routine ferroviaire','Rutina ferroviaria','Routine ferroviaria','positive','initiative',.018,'expedition_reward',.035),
('Trade Experience','Handelserfahrung','Expérience commerciale','Experiencia comercial','Esperienza commerciale','positive','expedition_reward',.04,'team_support',.015),
('Written Expression','Schriftlicher Ausdruck','Expression écrite','Expresión escrita','Espressione scritta','positive','status_accuracy',.02,'team_synergy',.022),
('Scientific Curiosity','Wissenschaftliche Neugier','Curiosité scientifique','Curiosidad científica','Curiosità scientifica','positive','xp',.045,'status_accuracy',.02),
('Legal Reasoning','Juristisches Denken','Raisonnement juridique','Razonamiento jurídico','Ragionamento giuridico','positive','status_accuracy',.025,'team_synergy',.018),
('Manual Precision','Handwerkliche Präzision','Précision manuelle','Precisión manual','Precisione manuale','positive','accuracy',.025,'attribute:dexterity',.022),
('Music and Memory','Musik und Erinnerung','Musique et mémoire','Música y memoria','Musica e memoria','positive','team_support',.02,'status_resistance',.024),
('Patient Reader','Geduldiger Leser','Lecteur patient','Lector paciente','Lettore paziente','positive','xp',.037,'status_resistance',.015),
('Documentary Eye','Dokumentarischer Blick','Regard documentaire','Mirada documental','Sguardo documentario','positive','accuracy',.023,'status_accuracy',.02),
('Community Roots','Gemeinschaftswurzeln','Racines communautaires','Raíces comunitarias','Radici comunitarie','positive','team_synergy',.026,'expedition_reward',.02),
('Long Shift Experience','Schichterfahrung','Expérience de poste','Experiencia de turno','Esperienza di turno','positive','hp',.028,'resource_regen',.03),
('Careful Correspondence','Sorgfältige Korrespondenz','Correspondance soignée','Correspondencia cuidadosa','Corrispondenza accurata','positive','status_accuracy',.024,'team_support',.018)]
GATES={'Medical Experience':['physician','nurse'],'Classroom Experience':['teacher'],'Workshop Experience':['mechanic','engineer'],'Careful Archivist':['librarian','archival_custodian','museum_assistant'],'Farm Routine':['farmer','botanist'],'Railway Routine':['rail_worker'],'Trade Experience':['merchant'],'Written Expression':['author','printer','translator'],'Scientific Curiosity':['field_scholar','student','meteorological_assistant'],'Legal Reasoning':['historian','archival_custodian'],'Manual Precision':['carpenter','mechanic'],'Music and Memory':['artist'],'Patient Reader':['student','librarian'],'Documentary Eye':['photographer'],'Community Roots':['farmer','merchant','sanctuary_caretaker'],'Long Shift Experience':['porter','rail_worker','nurse'],'Careful Correspondence':['author','printer','translator'],'Natural Linguist':['translator','field_scholar','librarian']}
EXCLUDES={'Reckless Explorer':['Overcautious'],'Fearless':['Anxious'],'Born Explorer':['Disorganized'],'Protective Instinct':['Solitary'],'Curious Mind':['Absent-minded'],'Desert Hardened':['Easily Tired']}
traits=[]
for n,g,f,s,ii,kind,a,x,b,y in TRAITS:
 tr(n,g,f,s,ii);desc=n+' — a personal tendency, never an innate cultural characteristic.'
 tr(desc,g+' — persönliche Eigenschaft, unabhängig von Herkunft.',f+' — tendance personnelle, indépendante de l’origine.',s+' — tendencia personal, independiente del origen.',ii+' — tendenza personale, indipendente dall’origine.')
 traits.append(dict(id='great_trait_'+slug(n),name=n,name_de=g,description=desc,description_de=loc['de'][desc],kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=['great_trait_'+slug(v) for v in EXCLUDES.get(n,[])],groups={'pre_expedition_profession':GATES[n]} if n in GATES else {},effects={a:x,b:y}))
assert len(traits)>=80
save('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
# Profile chronicle optionally includes actual expedition and museum milestones.
ch=orig('content/chronicle.json');ch['events']+=['expedition_completed','expedition_discovery','expedition_hazard','research_milestone','restoration_milestone','region_discovered'];save('content/chronicle.json',ch)
# Separate locale fragment keeps other authors' translations intact.
for lang,d in loc.items():
 p=OUT/'locales'/f'{lang}.json';existing=json.loads(p.read_text()) if p.exists() else {}
 existing.update(d)
 for overlay in (OUT/'.world-locales.json',OUT/'.identity-locales.json'):
  if overlay.exists():existing.update(json.loads(overlay.read_text()).get(lang,{}))
 mv=ROOT/'scripts/great_expedition_museum_locales.tsv'
 if mv.exists():
  idx={'en':0,'de':1,'es':2,'fr':3,'it':4}[lang]
  for line in mv.read_text().splitlines():
   cols=line.split('\t')
   if len(cols)==5:existing[cols[0]]=cols[idx]
 save('locales/'+lang+'.json',existing)
print('Great Expedition core',len(classes),'classes',len(skills),'abilities',len(equipment),'gear',len(traits),'traits',sum(len(p['subtypes']) for p in profiles.values()),'subtypes')
if __name__=='__main__':
 import runpy
 runpy.run_path(str(ROOT/'scripts/localize_great_expedition_core.py'))
