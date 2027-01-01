#!/usr/bin/env python3
"""Author original, declarative Tides of Fortune content for Worldbound v1.5."""
import copy,json,re,colorsys
from pathlib import Path
from itertools import product
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/tides-of-fortune'
OLD=ROOT/'modules/galactic-dominion'
def orig(key):return json.loads((OLD/key).read_text())
def out(key,data):
    p=OUT/key;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def rows(*values):return [{'value':v,'weight':1} for v in values]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}
def tr(en,ger):de[en]=ger;return en
def translabel(id):return id.replace('_',' ').title()
# class id, title, German title, role, secondary role, preferred stats, main type,
# secondary type, resource names, recognizable visual, translated visual
CLASS=[
('captain','Captain','Kapitän','support','tank','charisma willpower perception','slashing','ballistic','morale resolve','distinct weathered captain coat, brass trim, chart compass and one chosen head covering','verwitterter Kapitänsmantel, Messingbesatz und Kartenkompass'),
('first_mate','First Mate','Erster Maat','support','damage','charisma strength perception','slashing','piercing','morale stamina','sturdy sea coat with rope-knotted epaulettes, worn leather harness and canvas chart case','Seefahrermantel mit Seilverzierungen und Kartenhülle'),
('swashbuckler','Swashbuckler','Säbelfechter','damage','tank','agility dexterity perception','slashing','piercing','momentum stamina','light dueling vest, vibrant sash and elegant curved fantasy cutlass','leichte Duellweste, farbige Schärpe und eleganter Entersäbel'),
('buccaneer','Buccaneer','Bukanier','damage','tank','strength dexterity endurance','slashing','ballistic','stamina ammunition','rough linen shirt, sturdy leather protection and colorful sash','grobes Leinenhemd, Lederschutz und farbige Schärpe'),
('privateer','Privateer','Freibeuter','damage','controller','dexterity perception charisma','piercing','ballistic','resolve ammunition','practical tailored sea jacket with unmarked letter of marque and brass scabbard','praktische Seefahrerjacke mit Kaperbrief und Messingscheide'),
('musketeer','Musketeer','Musketier','damage','support','dexterity perception endurance','ballistic','piercing','ammunition black_powder','tailored musketeer coat, hat or scarf, and decorative fictional period musket carried safely','maßgeschneiderter Musketiermantel und dekorative fiktive Muskete'),
('sharpshooter','Sharpshooter','Präzisionsschütze','burst_damage','controller','perception dexterity agility','ballistic','piercing','ammunition momentum','slim weather-resistant vest, leather gloves, weathered telescope and decorative period firearm','wetterfeste Weste, Lederhandschuhe und Fernrohr'),
('gunner','Gunner','Kanonier','burst_damage','controller','strength endurance dexterity','explosive','fire','black_powder ammunition','thick apron, rope sling and brass earpieces, stylized fictional nautical firepower insignia','dicke Schürze, Seiltragegurt und Messingabzeichen'),
('boarding_master','Boarding Master','Entermeister','controller','tank','strength vitality endurance','blunt','slashing','stamina resolve','sturdy leather vest, rolled sleeves and symbolic boarding hook, visible expressive face','robuste Lederweste, hochgekrempelte Ärmel und symbolischer Enterhaken'),
('marine','Marine','Marineinfanterist','tank','damage','vitality endurance discipline','piercing','ballistic','resolve stamina','disciplined period naval uniform with braided cuffs and a practical reinforced jacket','zeitgemäße Marineuniform mit geflochtenen Ärmelbündchen'),
('navigator','Navigator','Navigator','support','controller','intelligence perception discipline','water','lightning','morale momentum','rolled parchment charts, brass astrolabe, fine-weathered field coat, unobstructed face','Seekarten, Messingastrolabium und verwitterter Feldmantel'),
('surgeon','Surgeon','Schiffsarzt','healer','support','intelligence dexterity willpower','piercing','poison','resolve stamina','clean apron and fictional nautical medic pouch, rolled shirt cuffs and healing insignia','saubere Schürze, fiktive Medizintasche und Heilabzeichen'),
('quartermaster','Quartermaster','Quartiermeister','support','healer','intelligence discipline charisma','blunt','slashing','morale resolve','practical captain ledger, rope-cut wrist cuffs, robust canvas utility vest and wax seals','Logbuch, Seilmanschetten, robuste Weste und Wachssiegel'),
('smuggler','Smuggler','Schmuggler','controller','damage','agility dexterity charisma','poison','piercing','momentum resolve','unremarkable merchant wear, woven scarf, discreet satchel and individualized jewelry','Händlerkleidung, gewebter Schal, Tasche und Schmuck'),
('treasure_hunter','Treasure Hunter','Schatzjäger','damage','support','perception agility intelligence','blunt','piercing','momentum stamina','travel-worn coat, weathered compass, brass tokens and small map case','abgetragener Reisemantel, Kompass, Messingmarken und Kartentasche'),
('saboteur','Saboteur','Saboteur','controller','damage','intelligence agility perception','poison','fire','resolve black_powder','dark practical deck clothing, weathered odd-job tool pouch and wide canvas scarf','praktische Deckkleidung, Werkzeugtasche und Segeltuchschal'),
('sea_witch','Sea Witch','Meerhexe','controller','healer','willpower intelligence charisma','curse','water','curse_energy','flowing salt-stained fabric, sea-glass charms, driftwood jewelry and a mysterious light','salzverkrustetes Gewebe, Meerglasamulette und magisches Licht'),
('ghostblade','Ghostblade','Geisterklinge','damage','controller','agility willpower dexterity','spectral','curse','spectral_essence','weathered spectral coat and floating blue-green ghostly cutlass, exact nonhuman form visible','spektraler Mantel und blaugrüne geisterhafte Klinge')]
CIDS=[x[0] for x in CLASS]
# Local origins are fictional maritime cultures. They govern naming and provenance
# only — never aptitude, class access, traits, or personality.
EPITHETS=['Black Sparrow','Silver Blade','Stormcaller','The Fox','Grim Tide','Tidewalker','Sea Glass','Brass Compass','Quiet Wake','Amber Star','Salt Raven','The Lantern','Moonfin','Dawn Reef','Crimson Wake','Gull Song','Old Anchor','Blue Horizon','Copper Reef','The Navigator','Wandering Star','The Watch','Storm Eye','Golden Oar','Harbor Ghost','Sea Lantern','Pearl Diver','Grey Compass','Scarlet Gull','The Mariner','Quiet Current','Rimewake','Tidekeeper','Night Reef','Silver Gull','The Quarterdeck','Wayfarer','Dusk Sail','Windward','Deep Lantern','Glass Tide','The Cartographer','Salt Rose','Kingless','Free Wind','Moss Anchor','Indigo Sail','Sable Star','Song of Foam','Rogue Current','Brightwake','Low Moon','Cinder Sail','Tern Wing','Tidal Echo','The Castaway','Amber Compass','Reefrunner','Storm Anchor','North Star','Ocean Sage','Mist Sail','Coral Fox','Evening Oar','Saffron Tide','Pearl Lantern']
# Names are locally curated and preserve spaces, hyphens and diacritics.
CULTURES=[
('brinewich','Brinewich Isles','Brinewich-Inseln','English-inspired island tradition','Britisch inspirierte Inseltradition',
'Eleanor|Anne|Mary|Elizabeth|Margaret|Alice|Catherine|Agnes|Joan|Grace|Hannah|Susan|Ruth|Esther|Rebecca|Martha|Bridget|Sarah|Judith|Abigail|Jane|Rose|Dorothy|Lucy|Charlotte|Isabel|Frances|Matilda|Cecily|Beatrice|Prudence|Mercy|Constance|Faith|Honor|Patience|Adelaide|Edith|Mabel|Amelia|Clara|Miriam|Hester|Lydia|Eliza|Temperance|Winifred|Evelyn',
'Edmund|Edward|William|Thomas|John|Richard|Robert|Henry|George|Arthur|Samuel|Isaac|Jonathan|James|Nathaniel|Benjamin|Miles|Roger|Hugh|Nicholas|Francis|Peter|Joseph|Abel|Elias|Caleb|Jasper|Simon|Gideon|Bartholomew|Oliver|Adam|Lawrence|Tobias|Anthony|Christopher|Martin|Alexander|Walter|Philip|Jeremy|Matthew|Daniel|Silas|Seth|Ambrose|Augustine|Gabriel',
'Finch|Hayes|Hawthorne|Morrow|Ward|Fox|Blackwood|Rook|Fletcher|Mercer|Pike|Hale|Carter|Cooper|Stone|Hunt|Tanner|Brook|Miller|Wren|Alder|West|North|Bennett|Porter|Clarke|Palmer|Parker|Reed|Webb|Cole|Harper|Locke|Frost|Field|Wood|Lark|Barker|Wells|Hart|Fisher|Knight|Hawkins|Sutton|Mason|Sparrow|Grove|Grey|Marsh|Holloway'),
('bellemar','Bellemar Coast','Bellemar-Küste','French-inspired coastal tradition','Französisch inspirierte Küstentradition',
'Agathe|Agnès|Alice|Anne|Antoinette|Apolline|Ariane|Béatrice|Blanche|Catherine|Céleste|Cécile|Charlotte|Clémence|Colette|Constance|Delphine|Élisabeth|Éloïse|Estelle|Eugénie|Florence|Françoise|Gabrielle|Geneviève|Hélène|Isabelle|Jeanne|Josépha|Juliette|Laure|Louise|Lucie|Madeleine|Marguerite|Marianne|Marie|Marthe|Mathilde|Mélanie|Nathalie|Noémie|Odette|Pauline|Perrine|Rosalie|Sophie|Thérèse',
'Adrien|Alexandre|André|Antoine|Armand|Augustin|Baptiste|Basile|Benoît|Bernard|Charles|Clément|Claude|Denis|Étienne|Émile|Ernest|Eugène|Félix|François|Gabriel|Gaspard|Georges|Gilles|Guillaume|Henri|Jacques|Jean|Jérôme|Joseph|Jules|Laurent|Léon|Louis|Lucien|Marcel|Mathieu|Maurice|Michel|Nicolas|Noël|Olivier|Pascal|Paul|Philippe|Pierre|René|Rémy|Simon|Théodore',
'Moreau|Lefèvre|Dubois|Rousseau|Dumas|Lemoine|Garnier|Leroy|Laurent|Marchand|Benoît|Mercier|Gauthier|Renaud|Perrin|Brun|Picard|Dufour|Legrand|Girard|Moulin|Fournier|Colin|Roche|Caron|Lambert|Boucher|Faure|Bonnet|Gautier|Roux|Petit|Bailly|Bernard|Charpentier|Dupont|Renard|Martin|Leclerc|Chevalier|Marin|Bourgeois|Lebrun|Ménard|Vasseur|Le Roux|Delaunay|Le Goff|Briand|Arnaud'),
('solamar','Solamar Coast','Solamar-Küste','Spanish-inspired coastal tradition','Spanisch inspirierte Küstentradition',
'Ana|Isabel|Inés|María|Elena|Teresa|Lucía|Catalina|Beatriz|Clara|Juana|Leonor|Dolores|Esperanza|Carmen|Francisca|Antonia|Josefa|Rosa|Pilar|Ángela|Margarita|Magdalena|Mercedes|Manuela|Mariana|Gabriela|Victoria|Elisa|Rafaela|Adela|Cristina|Cecilia|Paula|Marta|Sofía|Alba|Áurea|Luisa|Amalia|Benita|Estrella|Gracia|Marisol|Consuelo|Irene|Almudena|Bárbara',
'Mateo|Alonso|Diego|Juan|Pedro|Francisco|Miguel|Antonio|José|Luis|Manuel|Gonzalo|Fernando|Javier|Carlos|Martín|Santiago|Rafael|Gabriel|Pablo|Esteban|Andrés|Tomás|Bernardo|Rodrigo|Álvaro|Jorge|Hugo|Felipe|Marcos|Adrián|Ramón|Joaquín|Vicente|Ignacio|Simón|Sebastián|Cristóbal|Isidro|Salvador|Félix|Lorenzo|Agustín|Domingo|Gaspar|Nicolás|Alberto|Jesús',
'Navarro|García|Medina|Torres|Romero|Castillo|Morales|Ramos|Vega|Soto|Mendoza|Ruiz|Serrano|Luna|Ortega|Reyes|Cruz|Pérez|Sánchez|López|Martín|Díaz|Vargas|Suárez|Herrera|Guzmán|Molina|Flores|Salas|Rojas|Cortés|Delgado|Ibáñez|Benítez|Arias|Ponce|Campos|León|Pardo|Silva|Nieto|Vidal|Calvo|Soler|Fuentes|Varela|Rivas|Cabrera|Durán|de la Vega'),
('costa','Costa das Velas','Costa das Velas','Portuguese-inspired maritime tradition','Portugiesisch inspirierte Seefahrtstradition',
'Ana|Maria|Beatriz|Catarina|Isabel|Leonor|Teresa|Inês|Francisca|Rosa|Amélia|Antónia|Bárbara|Branca|Camila|Carolina|Clara|Constança|Cristina|Diana|Ema|Estela|Eva|Fátima|Filipa|Gabriela|Helena|Joana|Júlia|Lídia|Lúcia|Luísa|Madalena|Margarida|Mariana|Matilde|Paula|Rita|Sofia|Susana|Vitória|Vera|Adélia|Eulália|Aurora|Doroteia|Ermelinda|Engrácia',
'João|José|António|Manuel|Francisco|Pedro|Paulo|Luís|Miguel|Jorge|Bernardo|Afonso|Duarte|Gonçalo|Diogo|Tomás|Martim|Henrique|Vicente|Carlos|Rui|Rafael|Gabriel|Simão|André|Artur|Augusto|Bento|César|Eduardo|Filipe|Frederico|Gaspar|Gil|Guilherme|Hugo|Inácio|Jaime|Joaquim|Leonardo|Lourenço|Nuno|Rodrigo|Salvador|Sebastião|Teodoro|Valentim|Vasco',
'Silva|Santos|Costa|Pereira|Rodrigues|Almeida|Ferreira|Carvalho|Gomes|Martins|Sousa|Oliveira|Rocha|Ribeiro|Barros|Teixeira|Lopes|Nunes|Mendes|Correia|Moreira|Cardoso|Cunha|Monteiro|Figueiredo|Pinto|Gonçalves|Fernandes|Dias|Vaz|Coelho|Freitas|Reis|Machado|Castro|Neves|Miranda|Couto|Moura|Vieira|Azevedo|Borges|Matos|Tavares|Macedo|Faria|Melo|Duarte|Cabral|de Sá'),
('veldhaven','Veldhaven Reaches','Veldhaven-Küste','Dutch-inspired harbor tradition','Niederländisch inspirierte Hafentradition',
'Adriana|Agneta|Anna|Annetje|Catharina|Cecilia|Clara|Cornelia|Dina|Elisabeth|Emilia|Eva|Geertruid|Grietje|Hendrika|Hester|Jacoba|Johanna|Judith|Katarina|Lena|Lijsbeth|Lydia|Maaike|Magdalena|Margaretha|Maria|Marieke|Martha|Neeltje|Petronella|Pieternella|Rachel|Rebecca|Renske|Ruth|Sara|Saskia|Sofia|Susanna|Trijntje|Willemina|Aletta|Wendelina|Elsje|Marit|Berendina|Antje',
'Aart|Abraham|Adriaan|Albert|Andries|Anton|Arend|Barend|Bartel|Bastiaan|Benedictus|Benjamin|Bernard|Carel|Christiaan|Cornelis|Dirk|Elias|Ernst|Floris|Frederik|Gerrit|Gijsbert|Hendrik|Herman|Hugo|Isaac|Jacob|Jan|Jasper|Joost|Joris|Joseph|Karel|Klaas|Laurens|Leendert|Maarten|Matthijs|Michiel|Nicolaas|Pieter|Reinier|Samuel|Simon|Tobias|Willem|Wouter',
'Voss|de Vries|van Dijk|de Jong|Bakker|Visser|Janssen|Smit|Meijer|de Boer|Bos|van den Berg|van Leeuwen|de Groot|van der Meer|Kok|Schouten|Vos|Mulder|Dekker|Hendriks|van der Linden|van Dam|Willems|Kuiper|Bosman|Veenstra|van der Wal|Dijkstra|van Houten|van Loon|Prins|de Graaf|van Beek|Brouwer|van Rijn|Vermeer|van der Velde|de Wit|van Kampen|Schoemaker|Veldman|Houtman|de Zeeuw|van Rossum|Klein|van Dalen|van der Zee|van der Horst|van den Broek'),
('dunreach','Dunreach Highlands','Dunreach-Hochland','Irish and Scottish-inspired seafaring tradition','Irisch und schottisch inspirierte Seefahrtstradition',
'Aileen|Ailis|Alba|Alison|Anne|Aoife|Brigid|Caitlin|Caoimhe|Cara|Catriona|Ciara|Deirdre|Eilidh|Eimear|Elspeth|Emer|Fiona|Flora|Gráinne|Isla|Jean|Katherine|Kenna|Lorna|Mairead|Mairi|Mòrag|Niamh|Nora|Orla|Riona|Róisín|Saoirse|Shona|Siobhán|Sorcha|Úna|Aine|Beathag|Eithne|Fionnuala|Iseabail|Maura|Nessa|Sheila|Una|Una Rose',
'Aidan|Alasdair|Angus|Archibald|Art|Brian|Callum|Cathal|Cian|Ciaran|Colin|Conall|Cormac|Daire|Duncan|Eamon|Eoghan|Fergus|Fionn|Finlay|Fraser|Gavin|Hamish|Ian|Iain|James|Lachlan|Liam|Malcolm|Murdo|Niall|Oisín|Padraig|Ronan|Roderick|Ruairi|Seamus|Sean|Somerled|Tadhg|Tomás|Torquil|Unaid|William|Ewan|Aonghas|Donal|Eoin',
'Campbell|MacDonald|MacLeod|MacKenzie|MacGregor|MacKay|MacRae|MacLean|MacNeil|Fraser|Stewart|Scott|Gordon|Sinclair|Douglas|Murray|Cameron|Robertson|Graham|Ferguson|Sutherland|Innes|Dunbar|Wallace|Kerr|O’Connor|O’Brien|O’Neill|O’Rourke|O’Malley|O’Donnell|O’Reilly|O’Sullivan|O’Shea|O’Byrne|Murphy|Kelly|Ryan|Doyle|Quinn|Maguire|Flynn|Keane|Brennan|Gallagher|Duffy|Kavanagh|Cullen|Fitzgerald|Kennedy'),
('goldshore','Goldshore Coast','Goldshore-Küste','Akan-inspired coastal naming tradition; day names and family lineages','Akan-inspirierte Küstennamen mit Tagesnamen und Familienlinien',
'Akosua|Adwoa|Abena|Akua|Yaa|Afua|Ama|Aba|Araba|Serwaa|Afriyie|Adom|Akos|Adwoa Serwaa|Abena Pokua|Akua Mansa|Yaa Nhyira|Afua Dufie|Ama Serwaa|Abena Nsia|Akosua Nyarko|Adwoa Akyea|Yaa Asantewaa|Akua Abrafi|Afua Badu|Ama Boatemaa|Aba Durowaa|Araba Agyemang|Mansa|Adoma|Akyia|Pokua|Dufie|Nhyira|Nyamekye|Esi|Ekua|Efua|Akyere|Afi|Akosua Kyei|Adwoa Duah|Abena Agyiwaa|Akua Takyi|Yaa Osei|Afua Amankwaa|Ama Ataa|Esi Akyia',
'Kwasi|Kwadwo|Kwabena|Kwaku|Yaw|Kofi|Kwame|Kojo|Kweku|Kwamina|Ekow|Kobina|Kobena|Kodwo|Kweku Adjei|Kwame Nkrumah|Kwasi Bediako|Kwadwo Boakye|Kwabena Ntow|Kwaku Nti|Yaw Kyei|Kofi Amankwaa|Kwame Adom|Kojo Agyeman|Kwasi Ntim|Kwadwo Yeboah|Kwabena Nyamekye|Kwaku Poku|Yaw Takyi|Kofi Anokye|Kwame Ofori|Kojo Duah|Kwamina Baah|Kweku Mensa|Ekow Badu|Kobina Asare|Ntow|Nti|Bediako|Adjei|Adom|Nyamekye|Osei|Agyemang|Poku|Takyi|Kyei|Boakye',
'Asante|Agyemang|Adu|Osei|Mensah|Boateng|Ofori|Appiah|Owusu|Asiedu|Amankwah|Adjei|Acheampong|Boadu|Badu|Baah|Agyapong|Asamoah|Gyamfi|Sarpong|Amponsah|Antwi|Boakye|Duah|Amoako|Dapaah|Nti|Nyarko|Kyei|Yeboah|Darko|Frimpong|Oppong|Opare|Poku|Takyi|Fosu|Aidoo|Annan|Andoh|Essien|Ansa|Biney|Quansah|Arthur|Acquah|Koomson|Aikins|Arhin|Bentsi'),
('iroko_coast','Iroko Coast','Iroko-Küste','Yoruba-inspired coastal naming tradition','Yoruba-inspirierte Küstennamen',
'Adeola|Aderonke|Adebimpe|Adenike|Adepeju|Adeyinka|Afolake|Ajoke|Anuoluwa|Aramide|Ayomide|Ayotunde|Bimbo|Bolatito|Bolanle|Bose|Damilola|Dara|Doyin|Eniola|Folake|Folasade|Funke|Ibukun|Ifeoluwa|Ireti|Iyabo|Kehinde|Kikelomo|Lade|Morenike|Motunrayo|Modupe|Mojirayo|Olamide|Oluwaseun|Omolara|Omolola|Oyindamola|Simisola|Temilade|Temitope|Toyin|Yetunde|Yewande|Yejide|Ronke|Sade',
'Adebayo|Adekunle|Adeleke|Ademola|Adeniyi|Adepoju|Adewale|Adeyemi|Afolabi|Akin|Akintola|Akinwale|Ayodele|Ayomide|Ayooluwa|Babatunde|Bamidele|Bolaji|Damilare|Damilola|Dayo|Femi|Folarin|Folu|Gbenga|Ibukun|Ifadare|Ifeoluwa|Ilesanmi|Kehinde|Kunle|Ladele|Lanre|Lekan|Muyiwa|Obafemi|Oladapo|Olamide|Olanrewaju|Olumide|Oluwafemi|Oluwasegun|Oluwaseun|Oluwatobi|Segun|Taiwo|Temitope|Tunde',
'Adebayo|Adeleke|Adeyemi|Afolayan|Agbaje|Ajao|Akande|Akintola|Akinyemi|Alade|Arowolo|Awolowo|Balogun|Bamgbose|Bolarinwa|Dada|Fagbemi|Fashola|Fatoki|Idowu|Ilesanmi|Jegede|Odeyemi|Oduwole|Ogundele|Ogunleye|Ogunmola|Ogunyemi|Okunlola|Oladipo|Olaoye|Oladejo|Olayinka|Olowu|Omitogun|Onabanjo|Onifade|Onwude|Oshodi|Osinowo|Oso|Oyelowo|Oyewole|Salami|Sangodele|Sowande|Taiwo|Yusuff|Akinola|Adeniran'),
('pearl_keys','Pearl Keys','Perleninseln','Caribbean-inspired creole island tradition, reflecting multiple port communities','Karibisch inspirierte kreolische Inseltradition aus mehreren Hafenkulturen',
'Amina|Althea|Amara|Anaïs|Antoinette|Beatriz|Belinda|Céleste|Chantal|Claudette|Coralie|Delphine|Estelle|Esther|Evelina|Fabiola|Florence|Gabrielle|Gracia|Hélène|Idalia|Imani|Inés|Isabel|Jasmine|Joanna|Joséphine|Léonie|Liana|Lisette|Lucía|Madelina|Magdalena|Mireille|Nadia|Naomi|Nerissa|Odette|Olympia|Paloma|Paulina|Rosalie|Sabine|Sarina|Selina|Solange|Vivienne|Zahara',
'Amadou|André|Antoine|Baptiste|Bastien|Boniface|Célestin|Damián|Diego|Dominique|Élias|Émile|Étienne|Félix|Fortuné|Gabriel|Gaspar|Hector|Henri|Ismael|Joaquín|Jules|Julien|Kofi|Laurent|Léon|Louis|Lucien|Manuel|Marcel|Mateo|Matthieu|Michel|Nicolas|Noël|Octave|Olivier|Pascal|Patrice|Pierre|Rafael|René|Roch|Samuel|Sébastien|Solomon|Tobias|Vincent',
'Jean-Baptiste|Désir|Lafleur|Baptiste|Toussaint|Joseph|Louis|Pierre|Augustin|Laurent|Fortuné|Philippe|Noël|Cadet|Charles|Clair|Delva|Dumas|Duval|Etienne|Félix|Fleurimond|Gaspard|Gérard|Jean|Jules|Lafontant|Lamour|Laroche|Léger|Marcelin|Michel|Montoya|Moreau|Morin|Norville|Ortega|Pérez|Pradel|Ramos|Renaud|Reyes|Rivière|Rosario|Saintil|Santos|Sylvestre|Torres|Vega|Vidal')
]
pools={}
origin_members=[]
for id,name,ger,desc,descde,ff,mm,ll in CULTURES:
    first_f=ff.split('|');first_m=mm.split('|');last=ll.split('|')
    pools[id]={'first':list(dict.fromkeys(first_f+first_m)),'first_female':first_f,'first_male':first_m,'first_nonbinary':list(dict.fromkeys(first_f+first_m)),'last':last,'alias':EPITHETS,'naming_convention':desc+'. Preserve local given name and surname or lineage; do not infer ancestry from political membership.'}
    tr(name,ger);tr(desc,descde)
    origin_members.append({'id':id,'name':name,'description':desc,'weight':1,'name_pool':id,'appearance':{'origin':rows(name)},'icon_prompt':'Centered antique nautical chart emblem representing '+name+', brass and parchment motif, neutral gray, no text'})
# Default pool is only used before the origin grouping is applied.
po=copy.deepcopy(pools['brinewich'])
out('names/names.json',{'pool_policy':'strict','alias_policy':'deterministic','alias_probability':.95,**{k:v for k,v in po.items() if k!='naming_convention'},'pools':pools})

# Species anatomy, themed subtypes, bounded resistances, class eligibility.
SPEC=[
('humans','Humans','Menschen',.88,'ordinary adult human anatomy and diverse weather-beaten skin tones; natural human eyes, hair and individual facial features','natural human head-and-shoulders portrait showing complete head and shoulders',
list(range(17)),('slashing',.055,'curse',-.055),'discipline',[
('Island Sailor','Inselsegler','distinct ordinary human seafarer, sun-weathered skin and individualized natural facial features'),
('Harborborn','Hafengeborene','ordinary human harbor resident with practical work clothes and an individualized natural face'),
('Open-Sea Veteran','Hochseeveteran','ordinary adult human with visible weathering from wind and sea, individual scars or wrinkles')]),
('cursed_mariners','Cursed Mariners','Verfluchte Seefahrer',.07,'cursed human-like sailor with visible teal curse veins, luminous sea-glass eyes, barnacle crust on skin and salt-crystal patches visibly grown into the body; not merely wet clothes','mid-chest portrait, show face and unmistakable barnacle growth, curse markings and sea-glass eyes',
[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17],('curse',.19,'fire',-.13),'willpower',[
('Barnaclebound','Seepockengebundene','visible sea encrustation along cheek and shoulders; barnacles and pale salt crust, turquoise eerie eyes'),
('Stormmarked','Sturmgezeichnete','visible forked blue-green glowing vein marks and shimmering storm-touched iris, salt crystal growth'),
('Bitter Oath','Bitterer Eid','engraved luminous sigils visible on mottled skin, sea-glass eyes and fragmented salt crystals')]),
('drowned','Drowned','Ertrunkene',.035,'explicitly undead reanimated drowned sailor with corpse-pale gray-green skin, hollow spectral eye sockets, visibly decayed sea-worn flesh, exposed skeletal contours and seaweed or barnacles fused into body; non-graphic supernatural weathering, not a living wet-clothed human','pulled back shoulders showing the clearly undead facial anatomy, fused sea growth and ragged silhouette',
[0,1,2,3,7,8,9,12,13,14,15,16,17],('poison',.23,'lightning',-.16),'endurance',[
('Brine Husk','Solehülle','sunken spectral eyes, ragged sea-worn gray-green skin and pale exposed bony facial contours, green kelp attached'),
('Coralbound','Korallenverkrustete','a clearly skeletal undead face with coral and barnacle formations fused to the shoulder and skull, luminous hollow eyes'),
('Blackwater Revenant','Schwarzwasser-Wiedergänger','driftwood-like gray corpse surface, empty luminous eye sockets, knotted kelp and spectral brine residue')]),
('sea_wraiths','Sea Wraiths','Seegeister',.015,'visibly incorporeal translucent maritime ghost with partially transparent body, luminous spectral eyes, edges dissolving into bluish sea mist, ghostly coat and floating wisps instead of ordinary skin; not a living human','upper-body portrait with room for translucent silhouette, fading body, sea mist and spectral light',
[0,1,2,4,8,10,12,13,14,15,16,17],('spectral',.25,'lightning',-.15),'agility',[
('Mist Wraith','Nebelgeist','translucent pale blue spectral figure, clearly dissolving contours and cascading sea mist with luminous hollow eyes'),
('Lantern Ghost','Laternengespenst','translucent sea-green glowing body with warm ghostly lantern light and fragmented coat trailing into mist'),
('Tempest Shade','Sturm-Schatten','violet and turquoise transparent silhouette, wavering storm-light edges, face made of visible drifting seawater-like wisps')])]
appearance=orig('content/appearance.json')
appearance.update(origin=rows(*(x[1] for x in CULTURES)),body_build=rows('slender','athletic','broad shoulders','sturdy','stocky','lithe','tall','compact'),
 skin=rows('fair weathered skin','sun-kissed golden skin','warm brown skin','deep brown skin','dark ebony skin','pale freckled skin','olive skin','copper brown skin'),
 eye_color=rows('gray','blue','hazel','brown','green','dark brown'),eye_shape=rows('rounded eyes','almond eyes','deep-set eyes','wide-set eyes'),
 face=rows('round face','angular jaw','broad face','oval face','high cheekbones','long face','square jaw'),
 hair_color=rows('black','dark brown','auburn','blond','silver-gray','chestnut','light brown'),hair_texture=rows('straight','wavy','curly','coily','braided','weather-tousled'),
 hair_length=rows('cropped','shoulder-length','long','medium','shaved'),hairstyle=rows('loose wind-tossed hair','tied-back hair','short waves','braids','cropped natural hair','tangled curls','shorn head'),
 eyebrows=rows('thick eyebrows','thin eyebrows','arched eyebrows','straight eyebrows'),facial_hair=rows('clean shaven','short beard','long braided beard','moustache','stubble','full beard','none'),
 freckles=rows('light freckles','heavy freckles','none'),scar=rows('none','none','none','fine healed cheek scar','weathered eyebrow scar','small healed chin scar'),
 tattoo=rows('none','none','small nautical tattoo on neck','old compass tattoo on wrist','subtle abstract maritime tattoo'),piercing=rows('none','small brass ear ring','gold hoop','none'),
 headwear=rows('no hat','weathered tricorn','bright bandana','striped headscarf','cloth sailor cap','small brimmed hat','bareheaded','small decorative headwrap'),
 clothes=rows('weathered linen shirt','colorful woven vest','mahogany leather coat','naval blue jacket','undyed canvas tunic','cream blouse and sash','deep red sea coat','striped sailor clothing'),
 armor_style=rows('practical reinforced leather vest','canvas layers and brass buckles','padded sea jacket','none'),
 accessory=rows('brass pocket compass','rope bracelet','shell pendant','small pier-glass spyglass','rolled map','none'),
 ornament=rows('carved bone charm','small gold earrings','silver necklace','colorful sash','none'),
 cultural_symbol=rows('subtle compass badge','small sea-glass token','neutral sailor crest','unmarked brass buckle'),
 facial_expression=rows('calm expression','weathered resolve','warm smile','focused gaze','curious expression','defiant gaze','thoughtful expression'),
 training_background=rows('merchant deck apprenticeship','harbor guild','independent sailing crew','isolated island community','naval academy','cartography society','shipwright apprenticeship'),
 motivation=rows('recover a lost chart','seek independence on the sea','restore a former shipmate’s honor','find a safe island haven','discover the truth behind a maritime legend','protect a new crew','repay an old favor','break an ancient curse'),
 personality=rows('curious','pragmatic','reserved','hopeful','loyal','thoughtful','resourceful','skeptical','patient','protective','witty','fearless','quiet','diplomatic'),
 body_material=rows('organic skin'),earrings=rows('none','single brass hoop','paired silver hoops','shell earrings'),eye_patch=rows('none','none','none','worn leather eye patch'),elemental_aura=rows('none'),faith=rows('secular philosophy','old maritime custom','faith in safe passage'),magic_affinity=rows('none'))
profiles={};factions={};sets={};rules=[];synergies=[]
omit_ghost=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar']
omit_decayed=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','eyebrows','facial_hair','freckles','body_material','piercing','tattoo','eye_patch','scar']
species_colors=['#9d8760','#82c4ad','#a28272','#75b7d4'];species_stats=['accuracy','status_accuracy','resistance','evasion']
species_de_anatomy=[
'Gewöhnliche erwachsene Menschen mit vielfältigen wettergegerbten Hauttönen, natürlichen Augen, Haar und individuellen Gesichtszügen.',
'Verfluchter menschlich wirkender Seefahrer mit leuchtenden Türkisadern und Meerglasaugen, sichtbaren Seepocken und fest in die Haut gewachsenen Salzkristallen.',
'Eindeutig untoter, wiedererweckter Ertrunkener mit graugrüner Leichenhaut, hohlen spektralen Augen, sichtbaren verfallenen Knochenkonturen und mit dem Körper verwachsenem Seetang oder Seepocken.',
'Sichtbar körperloser, halb durchsichtiger Seegeist mit leuchtenden Augen, in Meernebel zerfließenden Körperkonturen und einem geisterhaften Mantel.']
for i,(id,name,ger,weight,anatomy,composition,allowed,res,stat,variants) in enumerate(SPEC):
    cs=[CIDS[k] for k in allowed];strong,rs,weak,rw=res
    p={'name':tr(name,ger),'species':id,'name_pool':'brinewich','allowed_classes':cs,'actual_age_max':100 if id=='humans' else 500,
       'portrait_hint':anatomy,'description':tr(anatomy,species_de_anatomy[i]),'resistances':{strong:rs,weak:rw},'status_resistances':{},
       'appearance':{},'subtypes':[],'attribute_bonus':{'willpower' if stat=='discipline' else stat:1},'growth_bonus':{'willpower' if stat=='discipline' else stat:.02}}
    if id=='humans':
        # No class or cultural ancestry bonus linking real-world cultures. The
        # primary species merely has an ordinary human baseline.
        p['attribute_bonus']={};p['growth_bonus']={}
    if id=='cursed_mariners':
        p['appearance'].update(skin=rows('weathered skin streaked with teal curse veins and salt crust','barnacle-studded cursed skin'),eye_color=rows('luminous sea-green eyes','luminous aquamarine eyes'),eye_patch=rows('none'))
        p['status_resistances']={'cursed':.15,'burning':-.08,'salt_curse':.12}
    if id=='drowned':
        p['appearance'].update({k:rows('none') for k in omit_decayed if k in appearance})
        p['appearance'].update(body_material=rows('undead flesh visibly marked by salt and sea growth'),clothes=rows('sea-worn torn period sailor coat with visible kelp','ragged salt-encrusted navy uniform'),headwear=rows('bare exposed skeletal head','tattered brimmed hat that does not conceal face'))
        p['status_resistances']={'poisoned':.25,'bleeding':.20,'shocked':-.14,'sea_sickness':.30}
    if id=='sea_wraiths':
        p['appearance'].update({k:rows('none') for k in omit_ghost if k in appearance})
        p['appearance'].update(body_material=rows('translucent incorporeal spectral mist'),clothes=rows('translucent ghostly captain coat dissolving into mist','spectral shimmering period shirt and sash'),headwear=rows('translucent ghostly tricorn','no hat'),elemental_aura=rows('blue-green sea mist'))
        p['status_resistances']={'bleeding':.28,'poisoned':.22,'haunted':.15,'shocked':-.12}
        # Human identity markers remain possible historical presentation; the
        # ghostly body is incorporeal and does not inherit human skin/hair.
        p['nonbiological']=True;p['portrait_pool_genderless']=True
    p['visual']={'anatomy':anatomy,'composition':composition,'nonhumanoid':id in ['drowned','sea_wraiths'],'genderless':id=='sea_wraiths',
        'omit_traits':omit_ghost if id=='sea_wraiths' else omit_decayed if id=='drowned' else (['eye_patch'] if id=='cursed_mariners' else []),
        'clothing':'diverse original age-of-sail maritime clothing adapted to selected vocation, status and anatomy; varied linen, leather, wool, brass and period fabrics',
        'environment':'fictional Golden Age maritime island world, sunlit or moody harbor or ship deck; subtle nautical context','lighting':'atmospheric directional golden-hour or storm-lit illumination, legible facial anatomy and material texture'}
    if id!='humans':p.update(portrait_pool_subtypes=True,portrait_pool_legacy=False)
    for k,(sub,en,visual) in enumerate(variants):
        sid=id+'_'+slug(sub);form1=visual;form2=visual+'; field-ready maritime equipment'
        p['subtypes'].append({'id':sid,'name':tr(sub,en),'weight':[4,3,2][k],'forms':[{'value':form1,'weight':3},{'value':form2,'weight':1}],
            'traits':tr(visual,en+': charakteristische Gestalt und sichtbare Merkmale.'),'portrait_hint':visual,
            'visual':{'anatomy':visual,'details':'visible traits of '+sub.lower()},'form_visuals':{form1:{'anatomy':visual},form2:{'anatomy':visual,'clothing':'mission-ready clothing that leaves distinctive anatomy visible'}},
            'appearance':{},'resistances':{} if id=='humans' else {strong:[0,.015,-.015][k]},'attribute_bonus':{} if id=='humans' else {['perception','endurance','agility'][k]:1},
            'growth_bonus':{} if id=='humans' else {['perception','endurance','agility'][k]:.01}})
        tr(form2,en+': charakteristische Gestalt in Einsatzausrüstung')
    profiles[id]=p
    factions[id]={'id':id,'name':name,'description':anatomy,'theme':name+' maritime lineage','color':species_colors[i],'bonus_stat':species_stats[i],'bonus_two':.024,'bonus_three':.037,'bonus_four':.05,'bonus_five':.062,
       'set_id':'faction_'+id,'set_name':name+' Lineage','name_pool':'brinewich','icon_prompt':'One original nautical crest representing '+anatomy+', centered brass and sea-glass relief on medium gray'}
    sets['faction_'+id]={'name':tr(name+' Lineage',ger+'-Abstammung'),'theme':name+' shared seafaring heritage','bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.01},'6':{'crit':.013,'initiative':2}},'boss_only':True,'faction_only':True,'faction_id':id}
    preferred=[cid for cid in cs if cid in (['sea_witch','ghostblade'] if id!='humans' else ['captain','marine','first_mate','navigator'])]
    rules.append({'target':'class','when':{'faction':[id]},'allow':cs,'weights':{c:3 if c in preferred else .3 if id=='humans' and c=='sea_witch' else 1 for c in cs}})
# Political alliances independent of origin/species. Each member has broad
# class options but obvious thematic boundaries and explicit group restrictions.
GOV=[
('black_flag_brotherhood','Black Flag Brotherhood','Schwarzflaggen-Bruderschaft','A loose brotherhood of independent freebooters united by written crew articles and the right to leave a captain.','Lockerer Bund freier Seeleute, vereint durch Mannschaftsartikel und das Recht, einen Kapitän zu verlassen.','attack','#b64b4d','black flag with brass broken chain and a crimson star',
[0,1,2,3,4,6,7,8,10,11,12,13,14,15,16,17]),
('royal_armada','Royal Armada','Königliche Armada','An organized royal navy defending the Crown’s charters and contested colonial harbors; trained discipline but rigid hierarchy.','Organisierte königliche Flotte, die Kronprivilegien und umstrittene Häfen verteidigt; diszipliniert, aber hierarchisch.','defense','#457fae','navy pennant with antique gold crown above waves',
[0,1,4,5,6,7,8,9,10,11,12,14,15]),
('crimson_corsairs','Crimson Corsairs','Karmesin-Korsaren','A daring privateering coalition that favors bold raids and spectacle, driven by contracts and a precarious truce.','Wagemutiger Freibeuterbund, geprägt von Verträgen und einem fragilen Waffenstillstand.','crit','#c74d53','crimson pennant with crossed stylized rapiers and a sunburst',
[0,1,2,3,4,5,6,7,8,9,10,11,12,13,15,17]),
('silver_trade_company','Silver Trade Company','Silber-Handelsgesellschaft','A wealthy chartered merchant network whose agents balance profit, secure passage and political pressure.','Wohlhabendes Handelsnetz mit königlichem Freibrief, dessen Agenten Gewinn und sichere Passage gegen politischen Druck abwägen.','accuracy','#adb6bd','silver scales of commerce inside a brass compass',
[0,1,4,5,6,7,9,10,11,12,13,14,15]),
('freeport_alliance','Freeport Alliance','Freihafen-Allianz','A self-governing federation of independent ports offering refuge to crews of many origins, but struggling to maintain consensus.','Selbstverwaltete Föderation unabhängiger Häfen; Zuflucht für alle Mannschaften, aber mit schwieriger Konsensfindung.','status_resistance','#50a4a4','turquoise harbor arch over three open sails',
list(range(18))),
('ashen_buccaneers','Ashen Buccaneers','Asche-Bukaniere','Veteran mariners displaced by the burning of Ashport’s old dock district, bound by survival and hard-earned trust.','Erfahrene Seeleute, vertrieben durch den Brand des alten Hafenviertels von Ashport, verbunden durch Überleben und Vertrauen.','initiative','#ad8063','weathered orange-gray flag bearing an anchor and a phoenix-like flame',
[0,1,2,3,4,5,6,7,8,9,11,12,13,14,15,16,17]),
('emerald_navigators','Emerald Navigators','Smaragd-Navigatoren','Cartographers, astronomers and explorers sharing charts through a mutual-aid society; impatient with political borders.','Kartografen, Astronomen und Entdecker teilen Karten in einer Hilfsgesellschaft und hinterfragen politische Grenzen.','initiative','#58aa7a','emerald compass rose resting on unlettered parchment',
[0,1,2,4,6,8,10,11,12,13,14,16,17]),
('broken_crown','Broken Crown','Gebrochene Krone','An uneasy alliance of island councils and rebels seeking self-rule, divided on how to build a lasting peace.','Bündnis von Inselräten und Rebellen für Selbstbestimmung, uneins über einen dauerhaften Frieden.','attack','#ad7644','brass broken crown framed by a blue wave',
[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17]),
('silent_tide','Silent Tide','Stille Flut','A discreet network of pilots, smugglers and information brokers; excellent coordination but few public allies.','Diskretes Netz aus Lotsen, Schmugglern und Nachrichtenhändlern mit guter Koordination, aber wenigen offenen Verbündeten.','evasion','#536d85','navy crescent above black wave on a silver-etched medallion',
[0,1,2,4,6,8,10,11,12,13,14,15,16,17]),
('golden_compass_society','Golden Compass Society','Orden des Goldenen Kompasses','An explorer society collecting legends, lost charts and artifacts, bound by the disagreement between scholarship and treasure.','Entdeckergesellschaft für Legenden, Seekarten und Relikte, zwischen Wissenschaft und Schatzsuche gespalten.','crit','#d3ac58','golden compass with a pearl centerpiece and sea-blue ring',
[0,1,2,4,5,6,8,10,11,12,13,14,15,16,17]),
('iron_harbor_guild','Iron Harbor Guild','Eisenhafen-Gilde','A skilled network of shipwrights and maritime guild artisans preserving workshops and shared standards across rival ports.','Netz erfahrener Schiffsbauer und maritimer Handwerker zum Erhalt gemeinsamer Werkstätten in rivalisierenden Häfen.','defense','#9a8b7b','iron anchor with brass guild hammer and oak leaf',
[0,1,3,4,5,7,8,9,10,11,12,14,15]),
('drowned_covenant','The Drowned Covenant','Der Bund der Ertrunkenen','A mysterious fellowship of curse-marked sailors and the awakened seeking a place at sea without surrendering their identities.','Geheimnisvolle Gemeinschaft fluchgezeichneter und wiedererweckter Seeleute, die einen Platz auf See suchen, ohne Identität aufzugeben.','status_accuracy','#62a8a4','sea-glass crest of two luminous ghostly waves and a hollow lantern',
[0,1,2,3,4,7,8,10,11,12,13,14,15,16,17])]
power_members=[];reputation={}
for i,(gid,name,ger,desc,descde,stat,color,symbol,class_indexes) in enumerate(GOV):
    tr(name,ger);tr(desc,descde)
    set_id='power_'+gid;set_name=tr(name+' Issue',ger+'-Ausrüstung')
    theme=symbol+' within an antique brass medallion'
    power_members.append({'id':gid,'name':name,'description':desc,'color':color,'weight':1,'classes':[CIDS[k] for k in class_indexes],
        'appearance':{'cultural_symbol':rows(symbol,'small '+symbol),'ornament':rows('subtle '+symbol,'slim brass coastal pendant','none')},
        'icon_prompt':'One distinctive original maritime faction crest: '+theme+', isolated centered on neutral medium gray, no letters'})
    reputation[gid]={'id':gid,'name':name,'description':desc,'theme':theme,'color':color,'bonus_stat':stat,'bonus_two':.025,'bonus_three':.025,'bonus_four':.025,'bonus_five':.025,'set_id':set_id,'set_name':set_name,
        'icon_prompt':'One distinctive original maritime faction crest: '+theme+', isolated centered on neutral medium gray'}
    synergies.append({'id':'tf_power_'+gid,'name':tr(name+' Crew Bond',ger+'-Mannschaftsverbund'),'description':tr('Two or more members of '+name+' coordinate their crew.','Mindestens zwei Mitglieder der '+ger+' koordinieren ihre Mannschaft.'),'groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'power':{'members':{gid:2}}},'effects':[{'type':'stat','stat':stat,'power':.025}]})
grouping=[{'id':'origin','name':tr('Origin Culture','Herkunftskultur'),'members':origin_members},{'id':'power','name':tr('Maritime Power','Maritime Macht'),'members':power_members}]
for i,(a,b,stat) in enumerate([('captain','first_mate','attack'),('marine','surgeon','defense'),('swashbuckler','smuggler','evasion'),('musketeer','sharpshooter','accuracy'),('gunner','quartermaster','attack'),('boarding_master','buccaneer','defense'),('navigator','treasure_hunter','initiative'),('sea_witch','ghostblade','status_accuracy'),('privateer','saboteur','crit')]):
    na=next(c[1] for c in CLASS if c[0]==a);nb=next(c[1] for c in CLASS if c[0]==b)
    synergies.append({'id':f'tf_class_synergy_{i}','name':tr(f'{na} / {nb} Crew Bond',f'{na} / {nb}-Mannschaftsverbund'),'description':tr('Two complementary specialists share a bounded combat bonus.','Zwei einander ergänzende Spezialisten erhalten einen begrenzten Kampfbonus.'),'groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.026}]})
factions_doc=orig('content/factions.json');factions_doc.update(factions=factions,sets=sets,weights={s[0]:s[3]*100 for s in SPEC},label='Species',label_plural='Species',group_label='Species',reputation_dimension='power',reputation_factions=reputation,tiers=[[0,'Visitor'],[15,'Deckhand'],[50,'Crewmate'],[120,'Trusted Sailor'],[250,'Maritime Envoy'],[450,'Sea Legend']],shop_supplies={'id':'supplies','name':'Harbor Supply Chest','tier':1,'cost':4,'kind':'materials','materials':{'components':6,'alloy':1,'cores':1}})
classes=[]
for id,name,ger,role,second,pref,typ,typ2,res,visual,visual_de in CLASS:
    tr(name,ger)
    title=name+' Discipline'
    tr(title,ger+'-Disziplin')
    desc=tr(name+' specializes in '+visual+'.',ger+' spezialisiert sich auf '+visual_de+'.')
    role_label={'tank':'Tank','controller':'Control','support':'Support','damage':'Damage','healer':'Healer','burst_damage':'Burst Damage'}[role]
    classes.append(dict(id=id,name=name,role=role,secondary_role=second,role_label=role_label,description=desc,
        preferred=pref.split(),tags=[typ,typ2,role],mastery=[title,'taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role=='support' else 'damage','defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'],
        icon='target',portrait_hint=visual,icon_prompt='A single centered antique brass nautical symbol of '+visual+'; neutral medium gray, no lettering.',
        gear_recommendation=visual,resource=res.split()[0],allowed_factions=[k for k,p in profiles.items() if id in p['allowed_classes']]))
dmg=['slashing','piercing','blunt','ballistic','explosive','fire','poison','water','lightning','spectral','curse']
for a,b in zip(dmg,'Hieb Stich Wucht Ballistisch Explosiv Feuer Gift Wasser Blitz Spektral Fluch'.split()):tr(a,b);tr(a.title(),b)
out('content/species.json',profiles)
out('content/factions.json',factions_doc)
out('content/classes.json',classes)
out('content/appearance.json',appearance)
out('content/compatibility.json',{'version':1,'rules':rules})
out('content/groupings.json',grouping)
out('content/synergies.json',synergies)
out('content/damage_types.json',dmg)
out('content/mastery.json',{c['id']:c['mastery'] for c in classes})
# Status effects use the existing bounded turn engine, retaining canonical IDs
# needed by old combat mechanics. New names represent actual distinct effects.
STATUS=[
('burning','Burning','Brennend','negative','fire',{},.036,0,2,{}),
('frozen','Cold Shock','Kälteschock','negative','water',{'initiative':-.23,'evasion':-.10},0,0,1,{}),
('shocked','Lightning Shock','Blitzschock','negative','lightning',{'accuracy':-.15},.020,0,1,{}),
('poisoned','Poisoned','Vergiftet','negative','poison',{},.029,0,2,{}),
('bleeding','Bleeding','Blutend','negative','slashing',{},.026,0,2,{}),
('silenced','Silenced','Verstummt','negative','curse',{},0,0,1,{'silence':True}),
('rooted','Entangled','Verstrickt','negative','water',{'initiative':-.20,'evasion':-.14},0,0,1,{}),
('feared','Terrified','Verängstigt','negative','curse',{'attack':-.15,'accuracy':-.10},0,0,1,{}),
('blinded','Spray Blindness','Gischtblendung','negative','water',{'accuracy':-.23},0,0,1,{}),
('weakened','Weakened','Geschwächt','negative','blunt',{'attack':-.18},0,0,1,{}),
('regenerating','Restoring','Erholend','positive','water',{},0,.036,1,{}),
('shielded','Sheltered','Geschützt','positive','blunt',{'damage_taken':-.12},0,0,1,{}),
('inspired','Inspired','Inspiriert','positive','slashing',{'attack':.10,'accuracy':.08},0,0,1,{}),
('empowered','Emboldened','Ermutigt','positive','slashing',{'attack':.18},0,0,1,{}),
('enraged','Crimson Fury','Karmesin-Zorn','positive','slashing',{'attack':.22,'defense':-.15},0,0,1,{}),
('blessed','Fair Wind','Günstiger Wind','positive','water',{'status_resistance':.14,'defense':.10},0,0,1,{}),
('corrupted','Rotting Oath','Verfallender Eid','negative','curse',{'defense':-.12},.022,0,1,{}),
('mana_drain','Spirit Drain','Geisterentzug','negative','spectral',{'attack':-.10,'status_accuracy':-.12},0,0,1,{}),
('spell_vulnerability','Hex Vulnerability','Fluchanfälligkeit','negative','curse',{'damage_taken':.18},0,0,1,{}),
('stunned','Stunned','Betäubt','negative','blunt',{},0,0,1,{'stun':True}),
('exposed','Exposed','Entblößt','negative','piercing',{'defense':-.20},0,0,1,{}),
('slowed','Slowed','Verlangsamt','negative','water',{'initiative':-.22},0,0,1,{}),
('temporary_immunity','Sea Charm','Seeamulett','positive','curse',{},0,0,1,{'immunity':True}),
('counterattack','Riposte','Riposte','positive','slashing',{},0,0,1,{'counter':True}),
('guarded','Guarded','Gedeckt','positive','blunt',{'defense':.18},0,0,1,{}),
('haste','Quick Steps','Schnelle Schritte','positive','slashing',{'initiative':.22},0,0,1,{}),
('focused','Steady Aim','Ruhiges Zielen','positive','ballistic',{'accuracy':.16,'crit':.07},0,0,1,{}),
('marked','Marked','Markiert','negative','ballistic',{'damage_taken':.15},0,0,1,{}),
('warded','Warded','Abgeschirmt','positive','curse',{'status_resistance':.18},0,0,1,{}),
('fortified','Fortified','Verstärkt','positive','blunt',{'defense':.23},0,0,1,{}),
('disarmed','Disarmed','Entwaffnet','negative','piercing',{},0,0,1,{'disarm':True}),
('drenched','Drenched','Durchnässt','negative','water',{'initiative':-.10,'evasion':-.08},0,0,1,{'resistance_mods':{'fire':.15,'lightning':-.15}}),
('intimidated','Intimidated','Eingeschüchtert','negative','blunt',{'attack':-.16,'status_accuracy':-.10},0,0,1,{}),
('shaken','Shaken','Erschüttert','negative','explosive',{'initiative':-.20,'accuracy':-.09},0,0,1,{}),
('rallying_cry','Rallying Cry','Kampfruf','positive','slashing',{'attack':.12,'initiative':.08},0,0,1,{}),
('haunted','Haunted','Heimgesucht','negative','spectral',{'status_resistance':-.12},.024,0,1,{}),
('sea_sickness','Sea Sickness','Seekrank','negative','water',{'accuracy':-.10,'initiative':-.13,'healing':-.08},0,0,1,{}),
('lucky_momentum','Lucky Momentum','Glücksschwung','positive','piercing',{'crit':.10,'evasion':.05},0,0,1,{}),
('last_stand','Last Stand','Letztes Gefecht','positive','blunt',{'defense':.22,'damage_taken':-.09},0,0,1,{}),
('powder_burn','Powder Burn','Pulverbrand','negative','fire',{'accuracy':-.07},.028,0,2,{}),
('salt_curse','Salt Curse','Salzfluch','negative','curse',{'healing':-.12,'attack':-.07},.017,0,1,{}),
('storm_mark','Storm Mark','Sturmzeichen','negative','lightning',{'status_accuracy':-.10,'evasion':-.08},.014,0,1,{}),
('sea_ward','Sea Ward','Seewacht','positive','water',{'resistance':.10,'status_resistance':.08},0,0,1,{}),
('cloaked','Fog Concealment','Nebeltarnung','positive','water',{'evasion':.20},0,0,1,{}),
('cursed','Cursed','Verflucht','negative','curse',{'status_resistance':-.12,'attack':-.10},0,0,1,{})
]
STATUS_BY_TYPE={'slashing':'bleeding','piercing':'exposed','blunt':'intimidated','ballistic':'marked','explosive':'shaken','fire':'powder_burn','poison':'poisoned','water':'drenched','lightning':'storm_mark','spectral':'haunted','curse':'salt_curse'}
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
        icon_prompt=name+', one clear high-contrast color-coded engraved nautical status emblem, exactly centered on neutral medium gray, no text',**flags))
out('content/status_effects.json',status_defs)

RESOURCE=[
('stamina','Stamina','Ausdauer','#92df9a',10,7,2,0,'Finite effort for physical abilities. Regenerates every turn.','Begrenzte Ausdauer für körperliche Fähigkeiten; regeneriert sich pro Zug.'),
('ammunition','Ammunition','Munition','#c5ad79',10,7,1,0,'Abstract ammunition reserve; restored by abstract resource abilities.','Abstrakte Munitionsreserve; Ressourcenfähigkeiten füllen sie auf.'),
('morale','Morale','Moral','#efcf6a',10,5,1,1,'Crew morale fuels leadership, coordination and supportive abilities.','Mannschaftsmoral speist Führung, Koordination und Unterstützung.'),
('momentum','Momentum','Schwung','#5bd5e4',10,5,1,1,'Duelling and exploration momentum builds through turns and actions.','Duell- und Erkundungsschwung wächst durch Züge und Aktionen.'),
('resolve','Resolve','Entschlossenheit','#bfd2a4',10,7,2,0,'Personal resolve supports resilience and planned actions.','Persönliche Entschlossenheit unterstützt Widerstandskraft und geplante Aktionen.'),
('black_powder','Black Powder','Schwarzpulver','#f29e73',8,6,1,0,'Abstract game resource for fictional powder-themed effects; no practical processes.','Abstrakte Spielressource für fiktive Pulvereffekte; keine praktischen Verfahren.'),
('curse_energy','Curse Energy','Fluchenergie','#bd89e7',10,5,1,1,'Supernatural energy for hexes and maritime curses.','Übernatürliche Energie für Seefahrerflüche.'),
('spectral_essence','Spectral Essence','Spektralessenz','#73decb',10,5,1,1,'Ghostly essence behind spectral abilities and temporary spirits.','Geisterhafte Essenz für spektrale Fähigkeiten und temporäre Geister.')]
resource_defs=[];rs_name={};rs_de={}
for id,name,ger,color,max_,start,regen,gain,desc,descde in RESOURCE:
    tr(name,ger);tr(desc,descde);rs_name[id]=name;rs_de[id]=ger
    resource_defs.append(dict(id=id,name=name,color=color,max=max_,start=start,regen=regen,action_gain=gain,description=desc,icon_prompt='A single bold antique nautical resource emblem: '+name+', '+color+' brass and enamel, centered neutral gray'))
out('content/combat_resources.json',{'definitions':resource_defs,'classes':{x[0]:x[8].split() for x in CLASS},'groups':{'faction':{}},'default':[]})
out('content/combat_rules.json',{'basic_type':'slashing','basic_name':tr('Cutlass Stroke','Säbelhieb'),'disarm_types':['slashing','piercing','blunt','ballistic','explosive'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':12,'damage_per_round':.045,'damage_cap':.85,'recovery_per_round':.05,'recovery_cap':.75}})
character=orig('content/character_rules.json');character['gender_weights']={'female':49,'male':49,'nonbinary':2}
out('content/character_rules.json',character)
out('content/rarity.json',orig('content/rarity.json'))
out('content/balancing.json',orig('content/balancing.json'))

# Summons are temporary support units, never permanent recruits, and no engine
# extensions to marine combat or dangerous physical techniques.
DRONES=[
('gull_scout','Gull Scout','Möwenkundschafter','one silver and white gull in alert flight, ocean mist around wings','navigator','water','damage',.55,'enemy',[{'op':'damage','type':'water','power':.43},{'op':'status','status':'marked','duration':2,'chance':.68}],'control'),
('deckhand_guard','Deckhand Guard','Deckswache','one unnamed adult weathered deckhand with reinforced canvas coat and symbolic shield','marine','blunt','shield',.10,'ally',[{'op':'shield','power':.15},{'op':'status','status':'guarded','duration':2,'chance':1}],'protection'),
('phantom_mate','Phantom Mate','Phantom-Maat','fully translucent ghostly former sailor with luminous eyes and ragged coat dissolving into sea mist','ghostblade','spectral','damage',.68,'enemy',[{'op':'damage','type':'spectral','power':.90},{'op':'status','status':'haunted','duration':2,'chance':.55}],'damage'),
('reef_spirit','Reef Spirit','Riffgeist','otherworldly translucent ocean spirit formed of coral-shaped light and flowing seawater','sea_witch','water','heal',.085,'ally',[{'op':'heal','power':.14},{'op':'status','status':'regenerating','duration':2,'chance':1}],'healing'),
('storm_wisp','Storm Wisp','Sturmlicht','tiny floating spectral lightning wisp amid pale green ocean fog, no humanoid body','sea_witch','lightning','damage',.58,'all_enemies',[{'op':'damage','type':'lightning','power':.43},{'op':'status','status':'storm_mark','duration':2,'chance':.48}],'control'),
('spectral_hound','Spectral Hound','Geisterhund','ghostly translucent sea hound with sea-blue eyes and luminous mist forming its coat, clearly beast anatomy','ghostblade','spectral','damage',.65,'enemy',[{'op':'damage','type':'spectral','power':.68},{'op':'status','status':'feared','duration':2,'chance':.58}],'control'),
('ship_cat','Ship Cat','Schiffskatze','one agile weathered tabby ship cat with bright amber eyes, rope and wooden deck context','treasure_hunter','blunt','damage',.50,'enemy',[{'op':'damage','type':'blunt','power':.50},{'op':'status','status':'shaken','duration':1,'chance':.52}],'control'),
('medic_aide','Medic Aide','Medizinhelfer','individual unnamed adult crew medic aide with clean canvas apron and closed fictional medicine pouch','surgeon','water','heal',.09,'ally',[{'op':'heal','power':.15},{'op':'cleanse','power':1}],'healing'),
('anchor_spirit','Anchor Spirit','Ankergeist','floating translucent antique anchor shaped supernatural guardian, glowing with cyan sea mist','sea_witch','spectral','shield',.08,'all_allies',[{'op':'shield','power':.09}],'protection')]
summon_defs=[];summon_names={};summon_de={}
for i,(id,name,ger,visual,cls,typ,action,power,target,effects,priority) in enumerate(DRONES):
    summon_names[id]=tr(name,ger);summon_de[id]=ger
    summon_defs.append(dict(id=id,name=name,description=tr(visual,ger+' mit eigenem erkennbaren maritimen Design.'),portrait_hint=visual,animation=typ,archetype=cls,duration=2 if id in ['gull_scout','storm_wisp','ship_cat'] else 3,owner_death='remove',
        stats={'hp':.33 if action=='damage' else .39,'attack':.42 if action=='damage' else .30,'defense':.64 if action=='damage' else .72,'initiative':.93 if action=='damage' else .85},
        damage_type=typ,basic_action=action,basic_power=power,abilities=[],ai_priority=priority,
        skills=[{'id':'summon_skill_tf_'+id,'name':tr(name+' Action',ger+'-Aktion'),'description':tr('Temporary companion signature ability.','Signaturfähigkeit eines temporären Begleiters.'),'target':target,'category':'support' if action!='damage' else 'area' if target=='all_enemies' else 'control' if priority=='control' else 'direct','ap':2,'cooldown':2,'accuracy':.93,'critical':False,'animation':typ,'effects':effects}]))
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
    elif op=='summon':a=f'Summon {summon_names[e["summon"]]}';b=f'Beschwört: {summon_de[e["summon"]]}'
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
    elif code=='lightning_combo':cost=3;cd=2;e=[spec_hit('lightning',.91*factor,arg,.23),st('storm_mark',2,.58)]
    elif code=='dot_combo':cat,cost,cd='dot',3,3;e=[spec_hit(typ,.90*factor,arg,.30),st(arg,3,.72)]
    elif code=='area_combo':cat,target,cost,cd='area','all_enemies',4,3;e=[spec_hit(typ,.71*factor,arg,.25),st(arg,2,.58)]
    elif code=='burst':cost=4;cd=3;e=[d(1.65,pierce=.17),st(condition,2,.44)]
    elif code=='execute':cost=4;cd=3;e=[d(1.40,execute=.43,pierce=.12)]
    elif code=='area_ultimate':cat,target,cost,cd='area','all_enemies',5,4;e=[d(.83),d2(.24),st(condition,2,.55)]
    elif code=='thermal_rush':cat,cost,cd='direct',5,3;e=[d(1.62,pierce=.18),d2(.31),st('powder_burn',2,.62,to='self')]
    elif code=='heat_burst':cat,cost,cd='area',4,3;target='random_enemies';e=[d(1.10),st('powder_burn',2,.65)]
    elif code=='power_disrupt':cat,cost,cd='debuff',3,2;e=[d(.88),eff('dispel',1),st(arg,2,.75)]
    elif code=='dispel':cat,cost,cd='control',2,2;e=[eff('dispel',2),st('exposed',2,.68)]
    elif code=='drain':cat,cost,cd='control',2,2;e=[d(.62),eff('drain_resource',2,resource=arg),st('mana_drain',2,.70)]
    elif code=='steal':cat,cost,cd='control',2,2;e=[d(.76),eff('transfer_resource',2,resource=arg,direction='steal')]
    elif code=='gift':cat,target,cost,cd='support','ally',1,2;e=[eff('transfer_resource',2,resource=arg,direction='give'),st('inspired',2,1)]
    elif code=='guard_hit':cost=2;e=[d(.82),eff('shield',.10,to='self')]
    elif code=='guard_ally':cat,target,cost,cd='support','ally',2,1;e=[eff('shield',.19),st('guarded',2,1)]
    elif code=='teamshield':cat,target,cost,cd='support','all_allies',3,2;e=[eff('shield',.105)]
    elif code=='shield_heal':cat,target,cost,cd='support','ally',3,2;e=[eff('shield',.19),eff('heal',.10)]
    elif code=='heal_shield':cat,target,cost,cd='support','ally',2,2;e=[eff('heal',.17),eff('shield',.10)]
    elif code=='fortify':cat,target,cost,cd='buff','self',2,2;e=[st('fortified',3,1),eff('shield',.13)]
    elif code=='counter_buff':cat,target,cost,cd='buff','self',2,2;e=[st('counterattack',2,1),st('shielded',2,1)]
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
    elif code=='cooldown':cat,target,cost,cd='support','self',0,2;e=[eff('resource',5,resource='black_powder'),eff('cleanse',1)]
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
    rank,lev=([(1,1)]*4+[(1,7),(1,10),(1,14),(1,18),(2,23),(2,28),(2,30),(3,39),(3,44),(3,47),(4,57),(4,66),(5,82),(5,92),(6,108),(6,120)])[idx]
    if cat=='passive':target='self'
    descpairs=[effect_descriptions(x) for x in e]
    desc=tr(name+' — '+'; '.join(x[0] for x in descpairs),ger+' — '+'; '.join(x[1] for x in descpairs))
    # Every name is tied to a class skill ID and localization. Class-specific
    # resources are charged only for compatible classes.
    tr(name,ger)
    result={'id':'tf_'+cl+'_'+slug(name), 'name':name,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':1 if cat!='passive' else 0,'cooldown':cd,
        'max_level':5,'accuracy':.94 if cat in ['direct','area','dot','debuff','control'] else 1.,'critical':cat in ['direct','area','dot','debuff','control'],
        'effects':e,'tags':[typ,typ2,cl],'weight':1.4 if idx<4 else 1,'icon':cat,'animation':typ if target in ['enemy','all_enemies','random_enemies'] else 'healing' if any(x['op']=='heal' for x in e) else 'summon' if any(x['op']=='summon' for x in e) else 'barrier',
        'icon_prompt':name+', a single centered high-contrast engraved nautical emblem of '+cat+' using '+typ+' visual motifs; '+('; '.join(x[0] for x in descpairs))+'. Medium neutral gray background, full margins, no text.',
        'classes':[cl]}
    if cat!='passive':
        if cost:
            result['resource_costs']={main:cost}
            if len(res)>1 and (cost>=4 or (res[1] in ['ammunition','black_powder'] and target in ['enemy','all_enemies','random_enemies'])):
                result['resource_costs'][res[1]]=2 if cost>=4 else 1
        else:result['ap']=0
    return result

for ci,c in enumerate(CLASS):
    cl,_,_,_,_,_,typ,typ2,resource,*_=c
    course=[line.split('|') for line in CURRICULA[cl].strip().splitlines() if line.strip()]
    assert len(course)==20,(cl,len(course))
    acts=[]
    for idx,(name,ger,code) in enumerate(course):
        a=skill(cl,typ,typ2,resource.split(),idx,name,ger,code,ci)
        ability_defs.append(a);acts.append(a)
    class_abilities[cl]=acts
    signature_map[cl]=acts[14]['id']

# Four innate lineages and twelve maritime allegiances grant separate restricted
# passive options. Political membership does not determine culture, origin or species.
species_stat=['initiative','status_accuracy','status_resistance','evasion']
for i,(id,name,german,*_) in enumerate(SPEC):
    label=tr(name+' Inheritance',german+'-Erbe')
    typ=SPEC[i][7][0]
    e=[pmod(species_stat[i],.032),eff('passive_type',.038,type=typ)]
    pairs=[effect_descriptions(v) for v in e]
    ability_defs.append({'id':'tf_lineage_'+id,'name':label,'description':tr(label+' — '+'; '.join(x[0] for x in pairs),german+'-Erbe — '+'; '.join(x[1] for x in pairs)),
        'category':'passive','target':'self','rank':1,'level':1,'ap':0,'cooldown':0,'max_level':5,'accuracy':1,'critical':False,'effects':e,
        'tags':[typ,'lineage'],'weight':.85,'icon':'passive','animation':typ,'icon_prompt':'Centered brass maritime lineage symbol: '+profiles[id]['portrait_hint']+', neutral grey.',
        'species':[id]})
for i,(gid,name,ger,desc,descde,stat,color,symbol,class_indexes) in enumerate(GOV):
    label=tr(name+' Articles',ger+'-Artikel')
    e=[pmod(stat,.037),eff('opening_shield',.035),eff('passive_type',.023,type=dmg[i%len(dmg)])]
    pairs=[effect_descriptions(v) for v in e]
    ability_defs.append({'id':'tf_power_'+gid,'name':label,'description':tr(label+' — '+'; '.join(x[0] for x in pairs),ger+'-Artikel — '+'; '.join(x[1] for x in pairs)),
        'category':'passive','target':'self','rank':2,'level':20,'ap':0,'cooldown':0,'max_level':5,'accuracy':1,'critical':False,'effects':e,'tags':['political','support'],'weight':.8,'icon':'passive','animation':'water','icon_prompt':'One original centered brass nautical crest representing '+name+' articles, '+symbol+', neutral gray.','groups':{'power':[gid]}})
assert len(ability_defs)==376 and len({a['id'] for a in ability_defs})==376
# Class-specific secondary outcomes distinguish shared healing/shielding/passive
# templates through genuinely different mechanics rather than arbitrary power.
signature_buffs={
'captain':[st('rallying_cry',2,1),eff('ap',1),st('inspired',2,1),eff('resource',1,resource='morale')],
'first_mate':[st('guarded',2,1),st('haste',2,1),eff('resource',1,resource='stamina'),st('rallying_cry',2,1)],
'swashbuckler':[st('lucky_momentum',2,1),st('counterattack',2,1),eff('resource',1,resource='momentum'),st('haste',2,1)],
'buccaneer':[st('enraged',2,1),eff('resource',1,resource='stamina'),st('last_stand',2,1)],
'privateer':[st('focused',2,1),eff('resource',1,resource='resolve'),st('warded',2,1)],
'musketeer':[st('focused',2,1),eff('resource',1,resource='ammunition'),st('guarded',2,1)],
'sharpshooter':[st('lucky_momentum',2,1),eff('resource',1,resource='ammunition'),st('focused',2,1)],
'gunner':[st('fortified',2,1),eff('resource',1,resource='black_powder'),eff('shield',.04)],
'boarding_master':[st('counterattack',2,1),eff('shield',.035),st('last_stand',2,1)],
'marine':[st('last_stand',2,1),eff('shield',.045),st('fortified',2,1)],
'navigator':[st('blessed',2,1),eff('resource',1,resource='momentum'),st('sea_ward',2,1)],
'surgeon':[eff('cleanse',1),eff('heal',.035),st('warded',2,1),st('regenerating',2,1)],
'quartermaster':[eff('resource',1,resource='resolve'),st('inspired',2,1),eff('ap',1),st('guarded',2,1)],
'smuggler':[st('cloaked',2,1),st('lucky_momentum',2,1),eff('cleanse',1),eff('resource',1,resource='momentum')],
'treasure_hunter':[st('lucky_momentum',2,1),st('focused',2,1),eff('cleanse',1),st('blessed',2,1)],
'saboteur':[eff('cleanse',1),st('cloaked',2,1),eff('resource',1,resource='resolve')],
'sea_witch':[st('sea_ward',2,1),st('temporary_immunity',1,1),eff('resource',1,resource='curse_energy')],
'ghostblade':[st('cloaked',2,1),eff('resource',1,resource='spectral_essence'),st('counterattack',2,1)]}
signature_passive={
'captain':eff('team_attack',.014),'first_mate':pmod('initiative',.035),'swashbuckler':eff('counter',.07),'buccaneer':pmod('attack',.025),
'privateer':pmod('status_resistance',.028),'musketeer':pmod('accuracy',.025),'sharpshooter':pmod('crit',.023),'gunner':eff('opening_shield',.045),
'boarding_master':pmod('defense',.025),'marine':eff('passive_reflect',.035),'navigator':pmod('initiative',.025),'surgeon':eff('round_heal',.011),
'quartermaster':eff('opening_shield',.035),'smuggler':pmod('evasion',.028),'treasure_hunter':eff('kill_ap',1),'saboteur':pmod('status_accuracy',.026),
'sea_witch':pmod('status_accuracy',.030),'ghostblade':eff('passive_type',.035,type='spectral')}
class_secondary={r[0]:r[7] for r in CLASS};class_damage={r[0]:r[6] for r in CLASS}
def sig(a):return json.dumps([a['target'],a['effects']],sort_keys=True)
seen={}
for a in ability_defs:
    s=sig(a)
    if s not in seen:seen[s]=a['id'];continue
    en=a['name'];ger=de[en]
    cl=(a.get('classes') or [None])[0];choices=[]
    if a['category']=='passive':
        if cl:choices=[signature_passive[cl],eff('passive_type',.035,type=class_secondary[cl]),eff('passive_type',.027,type=class_damage[cl])]
        else:choices=[pmod('resistance',.023)]
    elif a['target'] in ['self','ally','all_allies','random_allies']:
        choices=signature_buffs[cl]+[eff('resource',1,resource=next(c[8].split()[0] for c in CLASS if c[0]==cl))]
    else:
        choices=[st(STATUS_BY_TYPE[class_secondary[cl]],2,.48),st('exposed',1,.56),st('shaken',1,.52)]
    existing={e.get('status') for e in a['effects'] if e['op']=='status'}
    for choice in choices:
        if choice in a['effects'] or choice.get('status') in existing and choice['op']=='status':continue
        proposed={**a,'effects':a['effects']+[choice]}
        if sig(proposed) not in seen:a['effects']=proposed['effects'];break
    else:
        if a['category']=='passive':a['effects'].append(eff('passive_type',.03,type=class_damage.get(cl,'water')))
        else:
            pool=next(c[8].split()[0] for c in CLASS if c[0]==cl)
            a['effects'].append(eff('resource',1,resource=pool,**({'to':'self'} if a['target']=='enemy' else {})))
    pairs=[effect_descriptions(e) for e in a['effects']]
    a['description']=tr(en+' — '+'; '.join(x[0] for x in pairs),ger+' — '+'; '.join(x[1] for x in pairs))
    a['icon_prompt']=en+', centered nautical engraved badge, '+('; '.join(x[0] for x in pairs))+', neutral medium gray, no text'
    seen[sig(a)]=a['id']
print('Unique target/effect combinations:',len({sig(a) for a in ability_defs}))
assert len({sig(a) for a in ability_defs})>=350
out('content/abilities.json',ability_defs)
# Four role-specific talent paths per class; each can allocate points into
# multiple intermediate nodes but chooses only one exclusive mastery.
TALENT_PATHS=[
('captain',[('Bold Orders','Kühne Befehle','attack'),('Defensive Organization','Defensive Organisation','defense'),('Crew Morale','Mannschaftsmoral','status_resistance'),('Resource Command','Ressourcenführung','initiative')]),
('first_mate',[('Offensive Support','Offensive Unterstützung','attack'),('Crew Formation','Mannschaftsformation','defense'),('Companion Resolve','Gefährtenentschlossenheit','hp'),('Fast Signals','Schnelle Signale','initiative')]),
('swashbuckler',[('Precision Duel','Präzisionsduell','crit'),('Elusive Footwork','Ausweichende Beinarbeit','evasion'),('Riposte Mastery','Ripostenmeisterschaft','defense'),('Cutlass Mastery','Säbelmeisterschaft','attack')]),
('buccaneer',[('Crimson Fury','Karmesinzorn','attack'),('Resilient Body','Widerstandsfähiger Körper','hp'),('Bold Aim','Kühnes Ziel','accuracy'),('Rapid Deckwork','Schnelle Deckarbeit','initiative')]),
('privateer',[('Contract Precision','Vertragspräzision','accuracy'),('Letter and Law','Brief und Gesetz','status_accuracy'),('Royal Resolve','Kronentschlossenheit','defense'),('Calculated Intercept','Berechnetes Abfangen','crit')]),
('musketeer',[('Steady Aim','Ruhiges Zielen','accuracy'),('Silver Echo','Silberecho','crit_damage'),('Guard Drill','Schutzübung','defense'),('Ammunition Care','Munitionsreserve','initiative')]),
('sharpshooter',[('Critical Sight','Kritischer Blick','crit'),('Patient Watch','Geduldige Wacht','accuracy'),('Measured Force','Gemessene Kraft','attack'),('Escape Path','Fluchtpfad','evasion')]),
('gunner',[('Broadside Rhythm','Breitseitenrhythmus','attack'),('Deck Hardening','Deckhärtung','defense'),('Powder Reserve','Pulverreserve','hp'),('Thunder Sense','Donnergespür','status_accuracy')]),
('boarding_master',[('Anchor Grip','Ankergriff','defense'),('Deckbreaker','Deckbrecher','attack'),('Control of the Rail','Relingkontrolle','status_accuracy'),('Stubborn Guard','Sture Wache','hp')]),
('marine',[('Shield Wall','Schildwall','defense'),('Naval Valor','Marinetapferkeit','hp'),('Fleet Discipline','Flottendisziplin','status_resistance'),('Counter Charge','Gegenstoß','attack')]),
('navigator',[('Weather Reader','Wetterdeuter','initiative'),('Precise Cartography','Präzise Kartografie','accuracy'),('Safe Passage','Sichere Passage','status_resistance'),('Current Mastery','Strömungsmeisterschaft','status_accuracy')]),
('surgeon',[('Triage','Erstversorgung','healing_power'),('Resilience Care','Widerstandspflege','status_resistance'),('Emergency Shielding','Notschutz','shield_power'),('Long Recovery','Lange Erholung','hp')]),
('quartermaster',[('Supply Reserve','Vorratsreserve','initiative'),('Crew Support','Mannschaftsunterstützung','healing_power'),('Cargo Defense','Frachtverteidigung','shield_power'),('Shared Resolve','Geteilte Entschlossenheit','status_resistance')]),
('smuggler',[('Fog Veil','Nebelschleier','evasion'),('Quiet Interference','Leise Störung','status_accuracy'),('Silver Escape','Silberflucht','initiative'),('Bitter Cunning','Bittere List','crit')]),
('treasure_hunter',[('Treasure Sense','Schatzgespür','crit'),('Expedition Resolve','Expeditionsentschlossenheit','hp'),('Compass Precision','Kompasspräzision','accuracy'),('Ruin Explorer','Ruinenerkunder','initiative')]),
('saboteur',[('Misdirection','Ablenkung','status_accuracy'),('Cinder Veil','Glutschleier','evasion'),('Quiet Control','Stille Kontrolle','initiative'),('Disruptive Resolve','Störentschlossenheit','resistance')]),
('sea_witch',[('Tidal Lore','Gezeitenwissen','status_accuracy'),('Protective Charm','Schutzamulett','shield_power'),('Restorative Tide','Heilende Gezeiten','healing_power'),('Deep Curse','Tiefseefluch','attack')]),
('ghostblade',[('Spectral Edge','Geisterschneide','attack'),('Mist Passage','Nebelpassage','evasion'),('Haunting Will','Heimsuchender Wille','status_accuracy'),('Phantom Guard','Phantomwache','status_resistance')])]
def talent_effect(stat,amount,mode=None,label=None):
    if mode is None:mode='relative' if stat in ['hp','attack','defense','initiative','healing_power','shield_power'] else 'add'
    if label is None:
        label=translabel(stat)
        if stat in stats_de:tr(label,stats_de[stat])
    return {'stat':stat,'label':label,'mode':mode,'amount':amount}
TREES=[]
for cl,paths in TALENT_PATHS:
    c=next(r for r in CLASS if r[0]==cl);_,name,ger,role,_,_,typ,typ2,res,*_=c
    tid='tf_tree_'+cl;title=tr(name+' Specialization',ger+'-Spezialisierung')
    foundation={'id':tid+'_basis','name':tr(name+' Foundation',ger+'-Grundlage'),'description':tr('The foundation for all four maritime specialization paths.','Grundlage für alle vier maritimen Spezialisierungen.'),'position':dict(x=475,y=45),'cap':2,'cost':1,'level':1,'rank':1,'requires':[],
        'effects':[talent_effect('initiative',.009)],'icon_prompt':'Centered brass compass foundation icon on neutral gray'}
    nodes=[foundation]
    for i,(label,g,stat) in enumerate(paths):
        tr(label,g);x=110+i*245;nid=tid+'_path'+str(i);nm=tr(name+' '+label,ger+' '+g)
        nodes.append({'id':nid,'name':nm,'description':tr('Develop '+label.lower()+' through controlled bonuses.','Entwickle '+g+' durch begrenzte Boni.'),'position':dict(x=x,y=200),'cap':3,'cost':1,'level':8,'rank':1,
            'requires':[{'id':foundation['id'],'ranks':1}],'effects':[talent_effect(stat,.018 if stat not in ['crit','evasion','accuracy'] else .014)],
            'icon_prompt':nm+', one centered engraved brass and turquoise nautical icon on neutral medium gray'})
        cap_label=tr(nm+' Mastery',ger+' '+g+'-Meisterschaft')
        extras=[];primary_res=res.split()[0];secondary_res=res.split()[-1]
        if i==0:extras=[talent_effect('damage_bonus:'+typ,.075,'add',tr(typ.title()+' damage',de[typ]+'-Schaden'))]
        elif i==1:extras=[talent_effect('opening_shield',.065,'add',tr('Opening Shield','Startschild'))]
        elif i==2:extras=[talent_effect('status_resistance',.038,'add',tr('Status Resistance','Statusresistenz'))]
        else:extras=[talent_effect('resource_regen:'+primary_res,1,'add',tr('Resource Regeneration','Ressourcenregeneration')),talent_effect('resource_max:'+secondary_res,1,'add',tr('Resource Capacity','Ressourcenkapazität'))]
        nodes.append({'id':nid+'_mastery','name':cap_label,'description':tr('Exclusive advanced focus on '+label.lower()+'.','Exklusive fortgeschrittene Spezialisierung auf '+g+'.'),
            'position':dict(x=x,y=405),'cap':1,'cost':2,'level':27,'rank':2,'requires':[{'id':nid,'ranks':2}],'effects':[talent_effect(stat,.026),*extras],'exclusive_group':tid+'_exclusive',
            'icon_prompt':cap_label+', centered nautical engraved talent crest, antique gold and neutral gray'})
    TREES.append(dict(id=tid,name=title,description=tr(title+': choose one of four distinct maritime masteries.',ger+'-Spezialisierung: wähle eine von vier maritimen Meisterschaften.'),classes=[cl],groups=[],cap=14,nodes=nodes,
        icon_prompt=name+' maritime talent crest, centered on neutral grey',background_prompt='Dark wood and parchment sea chart with subdued brass compass lines; low contrast behind interactive tree'))
# Optional lineage trees do not attach gameplay advantages to any cultural origin.
for i,(id,name,ger,*_) in enumerate(SPEC):
    tid='tf_heritage_'+id;title=tr(name+' Heritage',ger+'-Erbe')
    strong=SPEC[i][7][0]
    nodes=[{'id':tid+'_origin','name':tr(name+' Adaptation',ger+'-Anpassung'),'description':tr('Natural or supernatural species adaptation, independent of cultural origin.','Natürliche oder übernatürliche Speziesanpassung, unabhängig von kultureller Herkunft.'),'position':dict(x=320,y=45),'cap':2,'cost':1,'rank':1,'level':1,'requires':[],
        'effects':[talent_effect('damage_resistance:'+strong,.035,'add',tr(strong.title()+' resistance',de[strong]+'-Resistenz'))],
        'icon_prompt':name+' unique maritime heritage crest, neutral gray'}]
    nodes.append({'id':tid+'_ward','name':tr(name+' Resilience',ger+'-Widerstandskraft'),'description':tr('Bounded innate resistance.','Begrenzte angeborene Widerstandskraft.'),'position':dict(x=320,y=220),'cap':3,'cost':1,'rank':1,'level':8,'requires':[{'id':nodes[0]['id'],'ranks':1}],'effects':[talent_effect('status_resistance',.018,'add')],'icon_prompt':'Centered nautical heritage ward symbol on gray'})
    TREES.append(dict(id=tid,name=title,description=tr(title+' conveys species-specific adaptation, not cultural origin.',ger+'-Erbe beschreibt speziesspezifische Anpassung, nicht kulturelle Herkunft.'),classes=[],groups=[id],cap=7,nodes=nodes,icon_prompt=name+' centered maritime ancestry emblem, gray',background_prompt='Faint antique chart border with maritime ancestry iconography, dark blue and brass'))
out('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':TREES})

# Module image/text content, independent of the selected Art Direction preset.
prompts={
'character_portrait':'$supernatural. $subject. $traits. Profession: $archetype. One adult original Tides of Fortune maritime character, Golden Age of Sailing island world. Preserve exact species morphology and individually varied faces, skin, anatomy and culture. Varied nautical outfits and headwear: tricorn, scarf, headwrap, bare head or sailor hat as specified; linen, canvas, leather, wool, brass and colored accessories. Never conceal defining supernatural anatomy. Clear silhouette, no lettering or watermark.',
'identity_context':'Species: $group_name ($group_label); origin: $origin. $traits. Maritime power and culture may influence clothing and insignia independently, never biological anatomy or human attributes. Preserve explicitly specified curses, translucent spectral forms or undead morphology.',
'biography_system':'Write original fictional lore for Tides of Fortune, a dramatic island world of rival maritime powers, independent ports and seafaring legends inspired by the Golden Age of Sailing. Preserve assigned given name, surname and assigned_alias or absent alias exactly, no inventions or renaming. Preserve the supplied cultural origin, species, variant, form, class, exact appearance, crew identity and maritime affiliation independently. An undead drowned sailor or incorporeal sea wraith has its assigned supernatural anatomy and may have a former life or curse history. Tell one distinctive individual formative event, previous crew or profession, reason for life at sea, weakness, personal ambition, rumor or rival and allegiance. A culture, species or faction never determines virtue, personality or class. If supplied traits are described, do not change or assign them. Do not invent gameplay mechanics, stats, skills, practical technical instructions, or copyrighted settings. Return exactly one complete JSON object containing first_name, last_name, alias, description, personality, biography (2-4 sentences), motivation, quote, specialization_tags (array of short strings). No markdown.',
'biography_user':'Tides of Fortune: generate one individual mature fictional character in $language. Preserve exact assigned first_name,last_name and assigned_alias (or empty if none), origin, appearance, species and independent maritime power. Explore former crew or profession, reason for life at sea, personality, motivation, a maritime legend and if applicable the origin of a curse. Do not change assigned traits, mechanics or statistics. Return one complete JSON object only. Individual facts: $facts',
'local_bio':{'description':'A $species $archetype from $origin, one of the $faction.','biography':'$name established a place among the sea lanes of $origin and cultivates the craft of a $archetype. Their $subtype history is a distinctive part of their journey; now they seek a new crew and a safer horizon.','motivation':'$motivation.','quote':'A chart tells you where the shore lies. A crew tells you where you belong.'},
'avatar_default':'An original mature captain in richly textured varied sea coat and individual accessories, within a ship captain cabin of an original island-world maritime setting.',
'profile_portrait':'WORLDBOUND PROFILE AVATAR. Square centered profile-safe image of $subject. Original Tides of Fortune maritime cabin, harbor or sailing deck with warm brass and dark blue highlights, no text.',
'item_portrait':'WORLDBOUND GEAR ITEM. One unique fictional maritime inventory object: $name. $visual. Slot $slot; rarity $rarity. $category_prompt. Entire single object precisely centered horizontally and vertically with 12% empty space from each edge. Longest dimension 70–75%, no cropping. Neutral medium gray #808080 studio background, clear silhouette, legible worn brass, wood, textile, polished metal or supernatural material, no letters, extra props, people, schematic instructions or watermark.',
'item_system':'Write original Tides of Fortune fictional item flavor text. Describe supplied object itself, its appearance, material, provenance or reputation in 2-3 concise sentences. Preserve exact assigned name, category and visual definition. No invented combat stats, effects, real-world technical instructions or new mechanics. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested flavor text, personality Inanimate, biography Fictional item, motivation None, quote empty string, specialization_tags empty array.',
'item_user':'WORLDBOUND_GEAR_DESCRIPTION. In $language write 2-3 sentences of original Tides of Fortune lore in description. Retain exact name, category and visual traits; no invented stats, powers, effects or procedures. Item: $facts',
'relationship_system':'Write a short fictional shared history of two original Tides of Fortune crew members. Respect their assigned names, origins, species, actual anatomy, subtypes, classes, maritime allegiances and relationship type. Species, culture and political affiliations do not determine morality. Do not invent gameplay outcomes, abilities or statistics. Return one complete JSON object with first_name Shared, last_name History, alias empty string, description (2-4 sentences), personality Fictional relationship, biography Fictional shared history, motivation Develop their story, quote empty string, specialization_tags empty array.',
'relationship_user':'WORLDBOUND_RELATIONSHIP_STORY. Original Tides of Fortune maritime shared history in $language. Retain both names, species, origins and relationship exactly. Context: $facts',
'icon':'WORLDBOUND ASSET ICON. A single precise color-coded antique nautical $category emblem representing $label. $description. Clearly recognizable centered silhouette with full margin, medium gray background, no lettering or extra objects.',
'reward_background':'WORLDBOUND LOCATION BACKGROUND. Wide 16:9 island-world scene for $label. $description. Warm brass against deep navy, antique rope and wood textures, quiet empty foreground for interface text. No portraits, people, lettering or watermark.',
'location_background':'WORLDBOUND LOCATION BACKGROUND. Wide panoramic original maritime scene for $label. Location: $scene. Atmosphere: $description. Natural sunlight, sea mist or lantern light and diverse harbor, vessel, coastal or supernatural landscapes; uncluttered central/lower foreground for combat interface, no people, no readable lettering.',
'enemy_prefix':'WORLDBOUND ENEMY PORTRAIT. $portrait. Keep every explicitly stated supernatural feature visible; sea wraiths visibly translucent, drowned clearly undead rather than living wet-clothed humans.',
'enemy_fallback':'WORLDBOUND ENEMY PORTRAIT. Original mature maritime opponent $name, $archetype. Respect supplied category and characteristic anatomy, individual clothing from linen, canvas, leather and brass, varied headwear, balanced square portrait showing actual silhouette, no lettering.',
'boss_portrait':'WORLDBOUND BOSS PORTRAIT. Original maritime guardian $label. $hint. Profession: $archetype. $description. Faithfully show precisely described anatomy; for large marine beasts show the full distinctive tentacles, serpentine silhouette or ancient beast body with appropriate pullback instead of an ordinary humanoid portrait. Ghosts visibly translucent and undead clearly reanimated. Drama, atmospheric nautical setting, no lettering or graphic injury.',
'boss_hints':{'default':'distinct original maritime guardian with exactly the supplied humanoid, beast, cursed or spectral anatomy'},
'summon_portrait':'WORLDBOUND SUMMON PORTRAIT. A single original Tides of Fortune temporary companion $label. $description. Preserve full distinctive shape and material, centered square against an atmospheric maritime backdrop. No unrelated humans, letters or watermark.',
'asset_lore_system':'Write 2-3 sentences of original fictional Tides of Fortune setting lore about supplied material, item, relic, nautical resource or temporary companion. Preserve exact label, actual appearance and established description. No invented gameplay stats, effects, recipes, or real-world technical instructions. Return one complete JSON object: first_name Item, last_name Dossier, alias empty string, description requested text, personality Inanimate, biography Fictional catalog entry, motivation None, quote empty string, specialization_tags empty array.',
'asset_lore_user':'WORLDBOUND_ASSET_DESCRIPTION. Tides of Fortune catalog lore in $language. Keep the assigned label and supplied facts; no numerical effects, recipe procedures or gameplay changes. Catalog entry: $facts',
'portrait_traits':[k for k in appearance if k not in ['origin','personality','training_background','motivation','faith','magic_affinity']]}
cat=orig('prompts/prompts.json')['catalog']
# Own individual categories and merge the world author's exact art metadata.
cat.update(ability_description='Original Tides of Fortune ability $name ($category), $description. Single symbolic fictional combat action, high contrast, not an instruction diagram.',
  class_description='A single readable maritime vocation insignia for $name, $description.',
  status_description='A single legible engraved nautical combat status emblem for $name ($kind), depict its distinct fictional effect.',
  faction_description='One original maritime lineage or power insignia of theme $theme, accent $color. $description.',
  custom_faction_description='Original island-world guild or crew insignia of $name. $description. Accent color $color.',
  chapter_description='$story',rarity_description='Original $name rank $rank metallic nautical credential with star motifs and readable silhouette.',
  species_description='One original maritime species insignia of $name, retain actual morphology: $description.',
  damage_description='Single maritime damage glyph of $name: $description. Color-coded fantastical combat symbol.',
  damage_art={k:[k.title(),'One distinct centered maritime symbol of '+v+', on medium neutral gray'] for k,v in zip(dmg,['curved silver slash','blue spearhead glyph','bronze impact circle','gray stylized pulse','orange starburst','orange-red flame','green venom drop','teal tidal wave','yellow lightning fork','cyan spectral mist','violet salt curse rune'])},
  category_description='One isolated original maritime inventory category icon for $name: $description.',
  talent_description='A distinctive engraved nautical talent glyph for $name: $description.',
  talent_tree_description='A distinctive maritime vocation constellation crest for $name: $description.',
  achievement_description='A single antique nautical honor medallion celebrating $name: $description.',
  fame_description='A single maritime reputation crest for $name: $description.',
  craft_station_description='A single distinct original maritime workshop insignia for $name: $description.',
  craft_category_description='A single high-contrast crafting specialization glyph for $name: $description.',
  recipe_description='An isolated antique parchment credential or crafted-result crest for $name: $description, no schematic instructions.',
  socket_description='One isolated nautical charm or setting emblem for $name: $description.',
  component_description='One isolated original maritime insert, pearl, gem or seal for $name: $description.',
  enchantment_description='A single antique maritime rune representing $name: $description.',
  resource_description='One centered original nautical resource emblem for $name: $description.',
  item_set_description='One cohesive engraved crest representing Tides of Fortune equipment set $name: $description.')
worlddata=ROOT/'scripts/tides_world_data'
def maybe(file):
    p=worlddata/file
    return json.loads(p.read_text()) if p.is_file() else {}
worldcat=maybe('catalog.json');cat.update(worldcat)
for k,label in [('male','Masculine Passage'),('female','Feminine Passage'),('class','Vocation Passage'),('custom','Custom Passage')]:
    cat['token_art'].setdefault(k,[label,'One centered antique parchment nautical letter with compass wax seal, medium gray'])
prompts['catalog']=cat
out('prompts/prompts.json',prompts)
out('content/generation.json',{'defaults':{},'workflow_profiles':{},'prompt_prefix':'','prompt_suffix':'','image_formats':{'portrait':'jpeg','item':'jpeg','icon':'jpeg','background':'jpeg'},'artstyle':'realistic-painting'})
# Maritime theme: deep navy, parchment, warm brass, deep mahogany, turquoise.
theme=orig('config/theme.json')['theme']
def palette_color(s):
    if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{6,8}',s):return s
    r,g,b=(int(s[i:i+2],16)/255 for i in [1,3,5]);h,l,sat=colorsys.rgb_to_hls(r,g,b)
    if l<.25:r,g,b=colorsys.hls_to_rgb(.60 if h<.65 else .07,max(.025,l*.89),min(.68,max(.23,sat*.76)))
    elif .45<h<.62 and sat>.28:r,g,b=colorsys.hls_to_rgb(.108,min(.82,l*.99),min(.75,sat))
    elif sat<.2:r,g,b=colorsys.hls_to_rgb(.09,l,sat)
    else:return s
    return '#'+''.join(f'{int(max(0,min(1,x))*255):02x}' for x in [r,g,b])+s[7:]
theme.update(stylePreset='themed',background='#102130',text='#f2e9d7',accent='#e5c27b',secondary='#65b9b1',panel='#203144',border='#68533d',sidebar='#101e2b',header='#172b38',buttonStart='#c9a16a',buttonEnd='#aa7245',buttonText='#14202b',muted='#c4b8a4',font='Inter, system-ui, sans-serif',headingFont='Georgia, Cambria, serif',
    rarityColors=['#bac7d0','#82cda7','#68c9f5','#be9bfa','#ffd275','#f3a5e8'],colors={k:palette_color(v) for k,v in theme.get('colors',{}).items()},
    vfxPalette={k:[a,b] for k,a,b in [('slashing','slash','#eedfc0'),('piercing','thrust','#dabd8e'),('blunt','sparks','#c7aa7c'),('ballistic','arrow','#f4e3bf'),('explosive','sparks','#f3a663'),('fire','flame','#ff9e59'),
                  ('poison','toxin','#9bd46d'),('water','wave','#79d9ee'),('lightning','electric','#f2e274'),('spectral','wraith','#98ecdf'),('curse','curse','#be8fe6'),
                  ('healing','heal','#80f4bb'),('barrier','guard','#52dcfb'),('summon','portal','#b3dcff'),('burning','flame','#ff9e59'),('drenched','wave','#79d9ee'),('haunted','wraith','#98ecdf'),('lucky_momentum','rays','#f3dd98')]})
theme.update(maybe('theme.json'))
term_pairs=[
('WORLD','TIDES OF FORTUNE','TIDES OF FORTUNE'),('PERSONAL NETWORK // OFFLINE','CREW LOG // OFFLINE','MANNSCHAFTSLOG // OFFLINE'),
('Headquarters',"Captain's Quarters",'Kapitänskajüte'),('YOUR HEADQUARTERS /','YOUR QUARTERS /','DEINE KAJÜTE /'),('Your city. Your people. Your destiny.','An uncharted sea. A crew. A fortune.','Ein unerforschtes Meer. Eine Mannschaft. Ein Vermögen.'),
('Recruit','Sign the Articles','Mannschaftsartikel unterzeichnen'),('Recruitment','Sign the Articles','Mannschaftsartikel unterzeichnen'),('Recruits','Crew','Mannschaft'),('Roster','Crew Manifest','Mannschaftsliste'),('Your recruits','Your crew','Deine Mannschaft'),('Select recruits','Select crew','Mannschaft wählen'),
('Tokens','Letters of Passage','Passagebriefe'),('Campaign','Voyages','Seereisen'),('Training','Crew Training','Mannschaftstraining'),('Training arena','Training Deck','Trainingsdeck'),
('Inventory','Cargo Hold','Frachtraum'),('Quartermaster','Quartermaster','Quartiermeister'),('Loot & gear','Spoils & equipment','Beute und Ausrüstung'),('Black Market',"Smuggler's Cove",'Schmugglerbucht'),('Black market',"Smuggler's Cove",'Schmugglerbucht'),
('Factions','Maritime Powers','Maritime Mächte'),('Faction','Species lineage','Spezieslinie'),('Faction reputation','Maritime Standing','Maritimes Ansehen'),('Faction bonus','Power cohesion','Machtzusammenhalt'),('Faction credits','Power Favor','Machtgunst'),('faction credits','power favor','Machtgunst'),
('Faction shop','Power Exchange','Machtbörse'),('Faction supply cache','Power supply chest','Macht-Vorratskiste'),('Faction contracts','Maritime Power Contracts','Aufträge der maritimen Mächte'),('Daily faction contract','Daily power contract','Täglicher Machtauftrag'),('Weekly faction contract','Weekly power contract','Wöchentlicher Machtauftrag'),
('Compatible factions','Compatible species','Kompatible Spezies'),('Faction requirement not met','Species or affiliation requirement not met','Spezies- oder Zugehörigkeitsanforderung nicht erfüllt'),('Custom families','Custom crews','Eigene Crews'),('Families & syndicates','Crews & fleets','Crews und Flotten'),('Family','Crew','Mannschaft'),('Families','Crews','Mannschaften'),
('Dungeons','Lost Shores','Verlorene Küsten'),('Raids','Legendary Encounters','Legendäre Begegnungen'),('Tower','Endless Horizon','Endloser Horizont'),('Endgame Tower','The Endless Horizon','Der endlose Horizont'),
('Contracts','Letters of Marque','Kaperbriefe'),('Expeditions','Treasure Voyages','Schatzreisen'),('Bounties','Bounty Hunts','Kopfgeldjagden'),('Daily bounty','Daily Bounty Hunt','Tägliche Kopfgeldjagd'),('Rotating Challenges','Sea Challenges','Seeherausforderungen'),
('Daily Boss','Daily Sea Threat','Tägliche Seebedrohung'),('Weekly Challenges','Weekly Voyages','Wöchentliche Reisen'),('Workshop',"Shipwright's Workshop",'Schiffsbauerwerkstatt'),('Equipment workshop',"Shipwright's Workshop",'Schiffsbauerwerkstatt'),
('Promotion points',"Captain’s Commendations",'Kapitänsauszeichnungen'),('PROMOTION POINTS','COMMENDATIONS','AUSZEICHNUNGEN'),('Training points','Doubloons','Dublonen'),('TRAINING POINTS','DOUBLOONS','DUBLONEN'),('PP','CC','KA'),('TP','DB','DB'),
('Faction emblems','Lineage emblems','Abstammungssymbole'),('All factions','All lineages','Alle Abstammungen'),('City factions','Maritime Powers','Maritime Mächte'),('Every recruit has a permanent affiliation. Fight with their members to earn reputation and faction credits. Team bonuses depend on the number of matching teammates.','Every recruit has a distinct maritime power, heritage and origin. Fight with affiliated crew members to build standing and power favor.','Jede Person hat eine unabhängige maritime Macht, Abstammung und Herkunft. Kämpfe mit Mitgliedern einer Macht, um Ansehen und Gunst aufzubauen.'),
('Generated art & icons','Generated maritime art & icons','Generierte maritime Bilder und Symbole'),('Species','Species','Spezies'),('Supernatural traits','Inherited morphology','Vererbte Morphologie'),('Manifestation','Manifestation','Erscheinungsform'),('Species icons','Species icons','Speziessymbole'),
('PERSONNEL DOSSIER','CREW RECORD','MANNSCHAFTSAKTE'),('Your adventurer','Your sailor','Dein Seefahrer'),('Crafting','Shipwright Craft','Schiffsbauhandwerk'),('Material definitions','Material catalog','Materialkatalog'),('Equipment modifications','Maritime equipment modifications','Maritime Ausrüstungsmodifikationen'),
('Promotion Points',"Captain’s Commendations",'Kapitänsauszeichnungen'),('Training Credits','Doubloons','Dublonen'),('Standard Token','Standard Letter of Passage','Standardpassagebrief'),('Elite Token','Elite Letter of Passage','Elitepassagebrief'),('Legendary Token','Legendary Letter of Passage','Legendärer Passagebrief'),('Mythic Token','Mythic Letter of Passage','Mythischer Passagebrief'),('Rare Token','Rare Letter of Passage','Seltener Passagebrief'),('Epic Token','Epic Letter of Passage','Epischer Passagebrief'),
('Arena',"Pirate's Arena",'Piratenarena'),('Collection',"Captain's Log",'Kapitänslogbuch'),('Achievements','Legends of the Sea','Legenden der See')]
terminology={'en':{k:v for k,v,_ in term_pairs},'de':{k:g for k,_,g in term_pairs}}
for _,en,g in term_pairs:tr(en,g)
out('config/theme.json',{'theme':theme,'terminology':terminology})
de.update(maybe('de.json'))
for en,ger in [('Visitor','Besucher'),('Deckhand','Decksmann'),('Crewmate','Mannschaftsmitglied'),('Trusted Sailor','Vertrauter Seefahrer'),('Maritime Envoy','Maritimer Gesandter'),('Sea Legend','Seelegende'),('Harbor Supply Chest','Hafenvorratskiste'),
('Strength','Stärke'),('Vitality','Vitalität'),('Agility','Beweglichkeit'),('Dexterity','Geschicklichkeit'),('Intelligence','Intelligenz'),('Perception','Wahrnehmung'),('Charisma','Charisma'),('Endurance','Ausdauer'),('Willpower','Willenskraft'),('Discipline','Disziplin'),('Common','Gewöhnlich'),('Uncommon','Ungewöhnlich'),('Rare','Selten'),('Epic','Episch'),('Legendary','Legendär'),('Mythic','Mythisch')]:
    tr(en,ger)
# Align political shop display labels with world author's actual gear sets.
gearsets=json.loads((OUT/'content/gear_rules.json').read_text()).get('sets',{})
for g in factions_doc['reputation_factions'].values():
    if g['set_id'] in gearsets:g['set_name']=gearsets[g['set_id']]['name']
out('content/factions.json',factions_doc)
out('locales/de.json',de)
out('locales/en.json',{x:x for x in de})
manifest=orig('manifest.json')
manifest.update(id='tides-of-fortune',name='Tides of Fortune',version='1.0.0',engine_versions=['1.5.x'],
    description='Recruit a diverse maritime crew, sail original island worlds, seek treasure and confront supernatural sea legends.',
    long_description='An original Golden Age-inspired pirate adventure across contested maritime powers, independent port cultures and cursed ocean mysteries, featuring ship-led voyages and crew development.',
    genre='Pirate Adventure / Age of Sail',content={**manifest['content'],'individualization':'content/individualization.json'})
manifest['mechanics']=list(dict.fromkeys([*manifest['mechanics'],'expedition_vehicles','traits','potential']))
out('manifest.json',manifest)
print(f'Tides of Fortune: {len(profiles)} lineages, {len(origin_members)} cultures, {len(power_members)} powers, {len(classes)} classes, {len(ability_defs)} skills, {len(status_defs)} statuses, {len(TREES)} talent trees; world metadata={"merged" if worldcat else "pending"}')
# Complete German display localization of the authored appearance choices while
# keeping original English values in the actual portrait workflow.
appearance_de={
'body_build':'schlank|athletisch|breite Schultern|kräftig|untersetzt|geschmeidig|groß|kompakt',
'skin':'helle wettergegerbte Haut|sonnengebräunte goldene Haut|warme braune Haut|dunkelbraune Haut|dunkle ebenholzfarbene Haut|helle sommersprossige Haut|olivfarbene Haut|kupferbraune Haut',
'face':'rundes Gesicht|kantiger Kiefer|breites Gesicht|ovales Gesicht|hohe Wangenknochen|langes Gesicht|eckiger Kiefer',
'eye_shape':'runde Augen|mandelförmige Augen|tiefliegende Augen|weit auseinanderstehende Augen',
'eye_color':'grau|blau|haselnussbraun|braun|grün|dunkelbraun',
'hair_color':'schwarz|dunkelbraun|rotbraun|blond|silbergrau|kastanienbraun|hellbraun',
'hair_texture':'glatt|wellig|lockig|kraus|geflochten|vom Wind zerzaust',
'hair_length':'kurz geschnitten|schulterlang|lang|mittellang|rasiert',
'hairstyle':'offenes windzerzaustes Haar|zurückgebundenes Haar|kurze Wellen|Zöpfe|kurzes natürliches Haar|zerzauste Locken|kahl geschorener Kopf',
'eyebrows':'dicke Augenbrauen|dünne Augenbrauen|geschwungene Augenbrauen|gerade Augenbrauen',
'facial_hair':'glatt rasiert|kurzer Bart|langer geflochtener Bart|Schnurrbart|Bartstoppeln|Vollbart|keine',
'freckles':'leichte Sommersprossen|starke Sommersprossen|keine',
'scar':'keine|keine|keine|feine verheilte Wangennarbe|verwitterte Augenbrauennarbe|kleine verheilte Kinnnarbe',
'tattoo':'keine|keine|kleines nautisches Tattoo am Hals|altes Kompasstattoo am Handgelenk|dezente abstrakte maritime Tätowierung',
'piercing':'keine|kleiner Messingohrring|goldener Ring|keine',
'clothes':'verwittertes Leinenhemd|farbige Webweste|mahagonifarbener Ledermantel|marineblaue Jacke|ungefärbte Segeltuchtunika|cremefarbene Bluse mit Schärpe|tiefroter Seemantel|gestreifte Seemannskleidung',
'accessory':'Messing-Taschenkompass|Seilarmband|Muschelanhänger|kleines Fernrohr|eingerollte Karte|keine',
'personality':'neugierig|pragmatisch|zurückhaltend|hoffnungsvoll|loyal|nachdenklich|einfallsreich|skeptisch|geduldig|beschützend|geistreich|furchtlos|ruhig|diplomatisch',
'headwear':'kein Hut|verwitterter Dreispitz|leuchtendes Bandana|gestreiftes Kopftuch|Seemannsmütze aus Stoff|kleiner Hut mit Krempe|barhäuptig|kleiner dekorativer Kopfschmuck',
'armor_style':'praktische verstärkte Lederweste|Segeltuchschichten und Messingschnallen|gepolsterte Seejacke|keine',
'ornament':'geschnitztes Knochenamulett|kleine goldene Ohrringe|silberne Halskette|farbige Schärpe|keine',
'cultural_symbol':'dezentes Kompassabzeichen|kleine Meerglasmarke|neutrales Seefahrerwappen|unbeschriftete Messingschnalle',
'facial_expression':'ruhiger Ausdruck|wettergegerbte Entschlossenheit|warmes Lächeln|fokussierter Blick|neugieriger Ausdruck|trotziger Blick|nachdenklicher Ausdruck',
'training_background':'Lehre auf einem Handelsschiff|Hafengilde|unabhängige Segelmannschaft|abgelegene Inselgemeinschaft|Marineakademie|kartografische Gesellschaft|Schiffsbauerlehre',
'motivation':'eine verlorene Karte bergen|Unabhängigkeit auf See suchen|die Ehre eines früheren Kameraden wiederherstellen|einen sicheren Inselhafen finden|die Wahrheit einer Seefahrerlegende entdecken|eine neue Mannschaft beschützen|eine alte Schuld begleichen|einen alten Fluch brechen',
'ears':'runde Ohren','horns':'keine','wings':'keine','scales':'keine','body_material':'organische Haut','elemental_aura':'keine','faith':'weltliche Philosophie|alter Seefahrerbrauch|Glaube an sichere Passage','magic_affinity':'keine','fangs':'keine','fur':'keine','earrings':'keine|einzelner Messingring|silberne Ohrringe|Muschelohrringe','eye_patch':'keine|keine|keine|getragene Lederaugenklappe'}
for key,values in appearance_de.items():
    text=values.split('|')
    assert len(text)==len(appearance[key]),(key,len(text),len(appearance[key]))
    for r,g in zip(appearance[key],text):tr(r['value'],g)
for a,b in [
('metal and ceramic chassis','Metall- und Keramikchassis'),
('weathered skin streaked with teal curse veins and salt crust','wettergegerbte Haut mit türkisfarbenen Fluchadern und Salzkruste'),
('barnacle-studded cursed skin','verfluchte Haut mit Seepocken'),
('luminous sea-green eyes','leuchtende seegrüne Augen'),('luminous aquamarine eyes','leuchtende aquamarinfarbene Augen'),
('undead flesh visibly marked by salt and sea growth','untotes, von Salz und Seewuchs gezeichnetes Fleisch'),
('sea-worn torn period sailor coat with visible kelp','zerrissener verwitterter Seemannsmantel mit sichtbarem Seetang'),
('ragged salt-encrusted navy uniform','zerrissene verkrustete Marineuniform'),
('bare exposed skeletal head','bloßer sichtbarer Skelettkopf'),('tattered brimmed hat that does not conceal face','zerfetzter Hut mit Krempe, der das Gesicht nicht verdeckt'),
('translucent incorporeal spectral mist','durchsichtiger körperloser Geisternebel'),('translucent ghostly captain coat dissolving into mist','durchsichtiger geisterhafter Kapitänsmantel, der sich in Nebel auflöst'),
('spectral shimmering period shirt and sash','spektral schimmerndes Seemannshemd und Schärpe'),('translucent ghostly tricorn','durchsichtiger geisterhafter Dreispitz'),('blue-green sea mist','blaugrüner Meernebel')]:
    tr(a,b)
for a,b,_,_,_,_,_,_,_,_ in SPEC:tr(b+' maritime lineage',de[b]+'-Abstammung')
for i,(a,b,stat) in enumerate([('captain','first_mate','attack'),('marine','surgeon','defense'),('swashbuckler','smuggler','evasion'),('musketeer','sharpshooter','accuracy'),('gunner','quartermaster','attack'),('boarding_master','buccaneer','defense'),('navigator','treasure_hunter','initiative'),('sea_witch','ghostblade','status_accuracy'),('privateer','saboteur','crit')]):
    na=next(c[1] for c in CLASS if c[0]==a);nb=next(c[1] for c in CLASS if c[0]==b)
    tr(f'{na} / {nb} Crew Bond',f'{de[na]} / {de[nb]}-Mannschaftsverbund')
out('locales/de.json',de);out('locales/en.json',{x:x for x in de})
