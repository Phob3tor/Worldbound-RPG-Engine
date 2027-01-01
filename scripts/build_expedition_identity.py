"""Generate self-contained fictional pulp-adventure identity catalogs."""
from pathlib import Path
import copy,json
BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'modules'/'great_expedition'
def dump(name,d):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(s):return [tuple(x.split('|')) for x in s.strip().splitlines()]
origins=rows("""britain|Britain|Großbritannien|Grande-Bretagne|Gran Bretaña|Gran Bretagna
france|France|Frankreich|France|Francia|Francia
germany|Germany|Deutschland|Allemagne|Alemania|Germania
italy|Italy|Italien|Italie|Italia|Italia
iberia|Iberia (Spanish-speaking)|Iberien (spanischsprachig)|Ibérie hispanophone|Iberia hispanohablante|Iberia ispanofona
poland|Poland|Polen|Pologne|Polonia|Polonia
greek_mainland|Greek mainland|Griechisches Festland|Grèce continentale|Grecia continental|Grecia continentale
egypt|Egypt (Arabic-speaking)|Ägypten (arabischsprachig)|Égypte arabophone|Egipto arabófono|Egitto arabofono
maghreb|Maghreb (Arabic-speaking)|Maghreb (arabischsprachig)|Maghreb arabophone|Magreb arabófono|Maghreb arabofono
west_africa|West Africa (Yoruba background)|Westafrika (Yoruba-Hintergrund)|Afrique occidentale (milieu yoruba)|África occidental (origen yoruba)|Africa occidentale (origine yoruba)
ethiopia|Ethiopia (Amharic background)|Äthiopien (amharischer Hintergrund)|Éthiopie (milieu amharique)|Etiopía (origen amhárico)|Etiopia (origine amarica)
swahili_coast|Swahili coast|Swahili-Küste|Côte swahilie|Costa suajili|Costa swahili
levant|Levant (Arabic-speaking)|Levante (arabischsprachig)|Levant arabophone|Levante arabófono|Levante arabofono
anatolia|Anatolia (Turkish-speaking)|Anatolien (türkischsprachig)|Anatolie turcophone|Anatolia turcoparlante|Anatolia turcofona
persia|Persia (Persian-speaking)|Persien (persischsprachig)|Perse persanophone|Persia persófona|Persia persofona
north_india|Northern India (Hindi background)|Nordindien (Hindi-Hintergrund)|Inde du Nord (milieu hindi)|India septentrional (origen hindi)|India settentrionale (origine hindi)
bengal|Bengal|Bengalen|Bengale|Bengala|Bengala
south_india|Southern India (Tamil background)|Südindien (tamilischer Hintergrund)|Inde du Sud (milieu tamoul)|India meridional (origen tamil)|India meridionale (origine tamil)
china|China (Mandarin background)|China (mandarinsprachig)|Chine (milieu mandarin)|China (origen mandarín)|Cina (origine mandarino)
japan|Japan|Japan|Japon|Japón|Giappone
korea|Korea|Korea|Corée|Corea|Corea
vietnam|Vietnam|Vietnam|Viêt Nam|Vietnam|Vietnam
java|Java|Java|Java|Java|Giava
philippines|Philippines (Tagalog background)|Philippinen (Tagalog-Hintergrund)|Philippines (milieu tagalog)|Filipinas (origen tagalo)|Filippine (origine tagalog)
usa|United States (English-speaking)|USA (englischsprachig)|États-Unis anglophones|Estados Unidos anglófonos|Stati Uniti anglofoni
canada|Canada (French-speaking)|Kanada (französischsprachig)|Canada francophone|Canadá francófono|Canada francofono
mexico|Mexico|Mexiko|Mexique|México|Messico
central_america|Central America (Spanish-speaking)|Mittelamerika (spanischsprachig)|Amérique centrale hispanophone|América Central hispanohablante|America centrale ispanofona
andes|Andean region (Spanish-speaking)|Andenregion (spanischsprachig)|Région andine hispanophone|Región andina hispanohablante|Regione andina ispanofona
brazil|Brazil (Portuguese-speaking)|Brasilien (portugiesischsprachig)|Brésil lusophone|Brasil lusófono|Brasile lusofono
southern_cone|Southern Cone (Spanish-speaking)|Südkegel (spanischsprachig)|Cône Sud hispanophone|Cono Sur hispanohablante|Cono Sud ispanofono
australia|Australia (English-speaking)|Australien (englischsprachig)|Australie anglophone|Australia anglófona|Australia anglofona
new_zealand|New Zealand (English-speaking)|Neuseeland (englischsprachig)|Nouvelle-Zélande anglophone|Nueva Zelanda anglófona|Nuova Zelanda anglofona""")
superorigins=rows("""sealed_vault|The Sealed Vault|Das versiegelte Gewölbe|Le caveau scellé|La cámara sellada|La cripta sigillata
forgotten_archive|The Forgotten Archive|Das vergessene Archiv|Les archives oubliées|El archivo olvidado|L’archivio dimenticato
hidden_sanctuary|The Hidden Sanctuary|Das verborgene Heiligtum|Le sanctuaire caché|El santuario oculto|Il santuario nascosto
echoing_ruins|The Echoing Ruins|Die hallenden Ruinen|Les ruines résonnantes|Las ruinas resonantes|Le rovine echeggianti
elemental_threshold|The Elemental Threshold|Die elementare Schwelle|Le seuil élémentaire|El umbral elemental|La soglia elementale
lost_isle|The Lost Isle|Die verlorene Insel|L’île perdue|La isla perdida|L’isola perduta""")
societies=rows("""royal_antiquarian_society|Royal Antiquarian Society|Königliche Altertumsgesellschaft|Société royale des antiquaires|Sociedad Real de Anticuarios|Società reale degli antiquari
geographical_explorers_guild|Geographical Explorers Guild|Gilde der geographischen Entdecker|Guilde des explorateurs géographes|Gremio de Exploradores Geográficos|Gilda degli esploratori geografici
order_of_the_obsidian_sun|Order of the Obsidian Sun|Orden der Obsidiansonne|Ordre du Soleil d’obsidienne|Orden del Sol de Obsidiana|Ordine del Sole di ossidiana
independent_adventurers|Independent Adventurers|Unabhängige Abenteurer|Aventuriers indépendants|Aventureros independientes|Avventurieri indipendenti
keepers_of_antiquity|Keepers of Antiquity|Hüter der Antike|Gardiens de l’Antiquité|Guardianes de la Antigüedad|Custodi dell’antichità
black_compass_syndicate|Black Compass Syndicate|Syndikat des schwarzen Kompasses|Syndicat de la boussole noire|Sindicato de la Brújula Negra|Sindacato della bussola nera
international_scientific_society|International Scientific Society|Internationale Wissenschaftsgesellschaft|Société scientifique internationale|Sociedad Científica Internacional|Società scientifica internazionale
society_of_forgotten_languages|Society of Forgotten Languages|Gesellschaft vergessener Sprachen|Société des langues oubliées|Sociedad de Lenguas Olvidadas|Società delle lingue dimenticate
wild_frontier_company|Wild Frontier Company|Wildnis-Expeditionsgesellschaft|Compagnie des frontières sauvages|Compañía de Fronteras Salvajes|Compagnia delle frontiere selvagge
eternal_guardians|Eternal Guardians|Ewige Wächter|Gardiens éternels|Guardianes eternos|Guardiani eterni
veiled_brotherhood|Veiled Brotherhood|Verhüllte Bruderschaft|Confrérie voilée|Hermandad Velada|Fratellanza velata
awakened_ancients|Awakened Ancients|Erwachte Uralte|Anciens éveillés|Antiguos despertados|Antichi risvegliati""")
professions=rows("""teacher|Teacher|Lehrkraft|Enseignant|Docente|Insegnante
student|Student|Student|Étudiant|Estudiante|Studente
museum_assistant|Museum Assistant|Museumsassistent|Assistant de musée|Asistente de museo|Assistente museale
historian|Historian|Historiker|Historien|Historiador|Storico
field_scholar|Field Scholar|Feldforscher|Chercheur de terrain|Investigador de campo|Ricercatore sul campo
physician|Physician|Arzt|Médecin|Médico|Medico
nurse|Nurse|Pflegekraft|Infirmier|Enfermero|Infermiere
engineer|Engineer|Ingenieur|Ingénieur|Ingeniero|Ingegnere
mechanic|Mechanic|Mechaniker|Mécanicien|Mecánico|Meccanico
sailor|Sailor|Seemann|Marin|Marinero|Marinaio
pilot|Pilot|Pilot|Pilote|Piloto|Pilota
rail_worker|Railway Worker|Eisenbahnarbeiter|Cheminot|Ferroviario|Ferroviere
photographer|Photographer|Fotograf|Photographe|Fotógrafo|Fotografo
printer|Printer|Drucker|Imprimeur|Impresor|Tipografo
cartographer|Cartographer|Kartograf|Cartographe|Cartógrafo|Cartografo
librarian|Librarian|Bibliothekar|Bibliothécaire|Bibliotecario|Bibliotecario
translator|Translator|Übersetzer|Traducteur|Traductor|Traduttore
artist|Artist|Künstler|Artiste|Artista|Artista
meteorological_assistant|Weather Observer|Wetterbeobachter|Observateur météo|Observador meteorológico|Osservatore meteorologico
merchant|Merchant|Händler|Marchand|Comerciante|Mercante
carpenter|Carpenter|Tischler|Menuisier|Carpintero|Falegname
farmer|Farmer|Landwirt|Agriculteur|Agricultor|Agricoltore
porter|Logistics Worker|Logistikarbeiter|Employé logistique|Trabajador logístico|Addetto alla logistica
botanist|Botanist|Botaniker|Botaniste|Botánico|Botanico
author|Author|Schriftsteller|Auteur|Autor|Autore
archival_custodian|Archive Custodian|Archivhüter|Gardien d’archives|Custodio del archivo|Custode d’archivio
relic_sentry|Fictional Relic Sentry|Fiktiver Reliktwächter|Sentinelle de reliques fictive|Centinela ficticio de reliquias|Sentinella fittizia di reliquie
threshold_witness|Threshold Witness|Schwellenzeuge|Témoin du seuil|Testigo del umbral|Testimone della soglia
dreaming_shade|Wandering Echo|Wanderndes Echo|Écho errant|Eco errante|Eco errante
sanctuary_caretaker|Sanctuary Caretaker|Heiligtumshüter|Gardien du sanctuaire|Cuidador del santuario|Custode del santuario""")
education=rows("""apprenticeship|Practical Apprenticeship|Praktische Lehre|Apprentissage pratique|Aprendizaje práctico|Apprendistato pratico
school|Formal Schooling|Schulbildung|Formation scolaire|Educación escolar|Istruzione scolastica
university|University Study|Universitätsstudium|Études universitaires|Estudios universitarios|Studi universitari
self_taught|Independent Study|Selbststudium|Étude autodidacte|Estudio autodidacta|Studio autodidatta
field_training|Field Training|Feldschulung|Formation de terrain|Formación de campo|Formazione sul campo
guild|Workshop or Guild Learning|Werkstatt- oder Gildenlehre|Apprentissage en atelier|Aprendizaje de taller|Apprendistato in bottega
library|Library Study|Bibliotheksstudium|Étude en bibliothèque|Estudio en biblioteca|Studio in biblioteca
oral_tradition|Fictional Oral Tradition|Fiktive mündliche Überlieferung|Tradition orale fictive|Tradición oral ficticia|Tradizione orale fittizia
ancient_archive|Fictional Ancient Archive|Fiktives uraltes Archiv|Archives anciennes fictives|Archivo antiguo ficticio|Archivio antico fittizio
remembered_fragments|Remembered Fragments|Erinnerte Fragmente|Fragments remémorés|Fragmentos recordados|Frammenti ricordati""")
cultures=rows("""workshop_household|Workshop Household|Werkstatthaushalt|Foyer d’artisans|Hogar de artesanos|Famiglia artigiana
academic_household|Scholarly Household|Gelehrtenhaushalt|Foyer savant|Hogar de estudiosos|Famiglia di studiosi
rural_community|Rural Community|Ländliche Gemeinschaft|Communauté rurale|Comunidad rural|Comunità rurale
port_community|Port Community|Hafengemeinschaft|Communauté portuaire|Comunidad portuaria|Comunità portuale
urban_neighborhood|Urban Neighborhood|Stadtviertel|Quartier urbain|Barrio urbano|Quartiere urbano
multilingual_home|Multilingual Household|Mehrsprachiger Haushalt|Foyer multilingue|Hogar multilingüe|Famiglia multilingue
rural_to_city|Rural and Urban Upbringing|Ländliche und städtische Kindheit|Enfance rurale et urbaine|Infancia rural y urbana|Infanzia rurale e urbana
traveling_family|Traveling Family|Reisende Familie|Famille voyageuse|Familia viajera|Famiglia itinerante
local_community|Community Learning|Gemeinschaftliches Lernen|Apprentissage communautaire|Aprendizaje comunitario|Apprendimento comunitario
fictional_sanctuary|Fictional Sanctuary Tradition|Fiktive Heiligtumstradition|Tradition fictive du sanctuaire|Tradición ficticia del santuario|Tradizione fittizia del santuario
fictional_archive|Fictional Archive Tradition|Fiktive Archivtradition|Tradition fictive des archives|Tradición ficticia del archivo|Tradizione fittizia dell’archivio
fictional_lost_city|Fictional Lost-City Heritage|Fiktives Erbe einer verlorenen Stadt|Héritage fictif d’une cité perdue|Herencia ficticia de una ciudad perdida|Retaggio fittizio di una città perduta
unbound_echo|Unbound Fictional Echo|Ungebundenes fiktives Echo|Écho fictif sans attache|Eco ficticio sin vínculo|Eco fittizia senza legame""")
nationalities=rows("""home_affiliation|Home-region affiliation|Zugehörigkeit zur Herkunftsregion|Affiliation à la région d’origine|Afiliación a la región de origen|Affiliazione alla regione d’origine
family_affiliation|Multiple family affiliations|Mehrere familiäre Zugehörigkeiten|Affiliations familiales multiples|Múltiples afiliaciones familiares|Affiliazioni familiari multiple
international_resident|International residence|Internationaler Wohnsitz|Résidence internationale|Residencia internacional|Residenza internazionale
unrecorded|Nationality not recorded|Nationalität nicht vermerkt|Nationalité non consignée|Nacionalidad no registrada|Nazionalità non registrata
not_applicable|No modern nationality|Keine moderne Nationalität|Aucune nationalité moderne|Sin nacionalidad moderna|Nessuna nazionalità moderna""")
species=['humans','mummies','revenants','immortals','stone_guardians','living_statues','spectral_ancients','sandborn','serpent_kin','cursed_ones','elemental_guardians','lost_descendants']
nonhuman=species[1:]
def species_members(data,split,first,last):
 return [{'id':r[0],'name':r[1],'species':first if i<split else last} for i,r in enumerate(data)]
groupings=[
 {'id':'expedition_society','name':'Expedition society','members':[{'id':r[0],'name':r[1],**({'species':nonhuman} if r[0] in ('eternal_guardians','awakened_ancients') else {})} for r in societies]},
 {'id':'origin_region','name':'Home origin','members':[{'id':r[0],'name':r[1],'name_pool':r[0],'species':['humans']} for r in origins]+[{'id':r[0],'name':r[1],'species':nonhuman} for r in superorigins]},
 {'id':'nationality','name':'Nationality or affiliation','members':[{'id':r[0],'name':r[1],'species':['humans'] if i<4 else nonhuman,'weight':70 if i==0 else 10} for i,r in enumerate(nationalities)]},
 {'id':'cultural_background','name':'Cultural background','members':species_members(cultures,9,['humans'],nonhuman)},
 {'id':'pre_expedition_profession','name':'Previous profession','members':species_members(professions,25,['humans','immortals','revenants','cursed_ones','lost_descendants'],nonhuman)},
 {'id':'education_background','name':'Education background','members':species_members(education,7,['humans','immortals','revenants','cursed_ones','lost_descendants'],nonhuman)}
]
dump('content/groupings.json',groupings)
# Self-contained generated output. Reuse earlier hand-curated period name
# conventions for shared languages, never retain a runtime module dependency.
old=json.loads((BASE/'modules'/'embers_of_resistance'/'names'/'names.json').read_text())['pools']
def words(s):return list(dict.fromkeys(s.split('|')))
def pool(f,m,last,mode='pair'):
 f=words(f);m=words(m);return {'first':list(dict.fromkeys(f+m)),'first_female':f,'first_male':m,'first_nonbinary':list(dict.fromkeys(f[:10]+m[:10])),'last':words(last),'name_mode':mode}
def clone(k,extra=''):
 p=copy.deepcopy(old[k]);p['name_mode']='pair'
 if extra:p['last']=list(dict.fromkeys(p['last']+words(extra)))
 return p
pools={
 'britain':clone('uk'),'france':clone('france'),'germany':clone('germany'),'italy':clone('italy'),'iberia':clone('spain'),'poland':clone('poland'),'greek_mainland':clone('greece'),
 'usa':clone('usa'),'canada':clone('canada_french'),'mexico':clone('spain','Aguilar|Alvarado|Aranda|Barrera|Cárdenas|Carrillo|Chávez|Cruz|Fuentes|Galindo|Gutiérrez|Hernández|Juárez|Lara|Lozano|Mendoza|Miranda|Montoya|Ochoa|Pacheco|Reyes|Robles|Salazar|Soto|Treviño|Valdez|Zamora'),
 'central_america':clone('spain','Arévalo|Ayala|Barrios|Calderón|Castellanos|Chacón|Escobar|Figueroa|Fuentes|Lemus|Melgar|Méndez|Molina|Monterroso|Morales|Palacios|Pineda|Quintanilla|Rivera|Rosales|Sandoval|Zelaya'),
 'andes':clone('spain','Aguilar|Alarcón|Cabrera|Cárdenas|Castro|Cordero|Delgado|Espinoza|Fuentes|Guzmán|Herrera|Lazo|Loayza|Mamani|Mendoza|Miranda|Paredes|Quispe|Rojas|Salas|Soto|Vargas|Vilca'),
 'brazil':clone('portugal','Azevedo|Barreto|Campos|Coelho|Farias|Goulart|Leite|Lemos|Macedo|Matos|Moreira|Nogueira|Paiva|Prado|Queiroz|Siqueira|Tavares|Viana'),
 'southern_cone':clone('spain','Aguirre|Almada|Arce|Benítez|Cabrera|Cardozo|Ferreyra|Giménez|Ibarra|Ledesma|Méndez|Molina|Ocampo|Pereyra|Quiroga|Roldán|Sosa|Vera|Villalba'),
 'australia':clone('uk','Abbott|Baxter|Bennett|Chambers|Crawford|Duncan|Fitzgerald|Macdonald|McKenzie|Patterson|Sinclair|Thompson'),
 'new_zealand':clone('uk','Allan|Archibald|Baxter|Bowen|Crawford|Duncan|Fraser|Macdonald|McKenzie|McLean|McLeod|Sinclair')
}
af='Aisha|Amal|Amina|Asma|Aziza|Bahiga|Dalia|Fatima|Fawzia|Habiba|Hafsa|Halima|Hanan|Huda|Iman|Jamila|Khadija|Latifa|Layla|Mariam|Mona|Nadia|Nafisa|Nawal|Nour|Rabab|Rania|Rashida|Salma|Samia|Sanaa|Soraya|Zahra|Zainab'
am='Abbas|Abdel Aziz|Abdel Rahman|Abdel Salam|Abdullah|Ahmed|Ali|Amin|Anwar|Farid|Fouad|Hassan|Hussein|Ibrahim|Ismail|Jamal|Kamal|Khalil|Mahmoud|Mansour|Mohamed|Mostafa|Munir|Nabil|Omar|Osman|Rashid|Saleh|Sami|Samir|Taha|Tawfiq|Youssef|Yunus|Zakaria'
pools['egypt']=pool(af,am,'Abbas|Abdel Aziz|Abdel Rahman|Abdel Salam|Abdullah|Adly|Ahmed|Ali|Amin|Anwar|Aziz|Darwish|El Sayed|El Sherif|Farag|Fathy|Fouad|Gaber|Hafez|Hakim|Hamdy|Hassan|Hussein|Ibrahim|Ismail|Kamel|Khalil|Mahmoud|Mansour|Naguib|Nasr|Osman|Rashad|Said|Saleh|Salem|Taha|Youssef|Zaki')
pools['maghreb']=pool(af+'|Aicha|Aïcha|Fadila|Fatma|Malika|Saadia|Warda',am+'|Abdelkader|Amar|Hamid|Larbi|Mokhtar|Mouloud|Rachid','Aït Ali|Aït Ahmed|Aït Said|Alaoui|Amrani|Ben Ali|Ben Amar|Ben Hamou|Ben Salem|Ben Youssef|Benali|Benaissa|Benkirane|Bennis|Bouaziz|Boudiaf|Boumediene|Chakir|Cherif|El Amrani|El Fassi|Hamdi|Hassan|Idrissi|Kabbaj|Kaddouri|Karimi|Khelifi|Lahlou|Mansouri|Rahmani|Saadi|Tazi|Ziani')
pools['levant']=pool(af+'|Adiba|Afifa|Hind|Leila|Lina|Najla|Rima|Siham',am+'|Adib|Fares|Habib|Halim|Marwan|Nadim|Rami|Salim','Abboud|Abdallah|Abi Khalil|Ajam|Alami|Aoun|Ayyoub|Badran|Barakat|Dabbagh|Darwish|Haddad|Hakim|Halabi|Hamdan|Harb|Hitti|Hourani|Issa|Khoury|Khalil|Mansour|Masri|Matar|Nassar|Nasser|Rahme|Saad|Saliba|Salman|Sarkis|Shammas|Yacoub')
pools['west_africa']=pool('Abẹ́bí|Adégbóyèga|Adéjoké|Adéọlá|Adéyẹmí|Ayọ̀délé|Bísí|Bọ́lá|Bùnmi|Dúpẹ́|Fọlá|Fúnmi|Kẹ́hìndé|Mọ́rẹ́niké|Mọ́rénkẹ́|Olábísí|Oládùnní|Olúbùnmi|Olúfẹ́mi|Olúfẹ́niké|Olúṣọlá|Opeyemi|Tàíwò|Títí|Tọ́pẹ́|Yétúndé','Adé|Adébáyọ̀|Adébóyè|Adédọ̀tun|Adégòkè|Adékúnlé|Adéọlá|Adésínà|Adéṣọlá|Adéyẹmí|Ayọ̀délé|Babatúndé|Fẹ́mi|Kẹ́hìndé|Kúnlé|Oládélé|Olálékan|Olánrewájú|Olúbáyọ̀|Olúfẹ́mi|Olúṣẹ́gun|Olúṣọlá|Ọláyínká|Tàíwò|Tọ́pẹ́','Adébáyọ̀|Adébóyè|Adébùsuyì|Adéfẹ́mi|Adégbìtẹ́|Adégòkè|Adéjùmọ̀|Adékúnlé|Adélàjà|Adélékè|Adémọ́lá|Adéniyì|Adéọlá|Adésínà|Adéwálé|Adéyẹmí|Afọláyan|Agbájé|Akinadé|Akínbọ̀dé|Akíndélé|Akínyẹmí|Awólọ́wọ̀|Bámidélé|Fálétí|Fásán|Fáṣọlá|Gbádàmọ́ṣí|Ládípò|Ọládélé|Ọlátúnjí|Ọlúkọ́yà|Ọlúṣọlá|Ọṣinbájọ́|Ṣàngótọ́lá')
# Ethiopian personal name + parent's personal name, not hereditary surname.
pools['ethiopia']=pool('Abebech|Almaz|Amarech|Assegedech|Aster|Azeb|Balemwork|Belaynesh|Birtukan|Desta|Emebet|Enatnesh|Fikirte|Genet|Hiwot|Kebedech|Kidist|Mekdes|Mulu|Mulunesh|Nardos|Roman|Selam|Tadalech|Tigist|Tsehay|Worknesh|Yewubdar','Abate|Abebe|Abel|Alemayehu|Amare|Asfaw|Assefa|Ayalew|Bekele|Belay|Dawit|Desta|Fikre|Girma|Haile|Kassa|Kebede|Kefyalew|Lemma|Mekonnen|Mengistu|Mulugeta|Negash|Tadesse|Tafesse|Tefera|Tekle|Tesfaye|Tsegaye|Worku|Yosef','Abate|Abebe|Alemayehu|Amare|Asfaw|Assefa|Ayalew|Bekele|Belay|Desta|Fikre|Girma|Haile|Kassa|Kebede|Lemma|Mekonnen|Mulugeta|Negash|Tadesse|Tafesse|Tefera|Tekle|Tesfaye|Tsegaye|Worku|Yosef')
pools['swahili_coast']=pool('Amina|Asha|Atiya|Aziza|Bahati|Fatuma|Habiba|Halima|Hawa|Jamila|Khadija|Latifa|Mariam|Mwanaisha|Mwanajuma|Mwanahamisi|Nasra|Neema|Rehema|Saada|Salama|Saumu|Siti|Subira|Zainabu|Zarina|Zuhura','Abdalla|Abdul|Abubakar|Ahmed|Ali|Bakari|Hamisi|Hassan|Hussein|Ibrahim|Iddi|Issa|Jabir|Juma|Kassim|Khamis|Mbarak|Musa|Mwinyi|Omari|Rashid|Salim|Suleiman|Said|Yahya|Yusuf','Abdalla|Abubakar|Ahmed|Ali|Bakari|Hamisi|Hassan|Hussein|Ibrahim|Iddi|Issa|Juma|Kassim|Khamis|Mbarak|Musa|Mwinyi|Omari|Rashid|Salim|Said|Suleiman|Yahya|Yusuf')
pools['anatolia']=pool('Adalet|Afet|Aişe|Ayşe|Emine|Fatma|Feride|Feriha|Fitnat|Gülsüm|Halide|Hatice|Hayriye|Hikmet|Hülya|İclal|Leman|Makbule|Melek|Meryem|Münevver|Naciye|Nadire|Nermin|Nezihe|Nimet|Pakize|Rukiye|Sabiha|Safiye|Saniye|Şükriye|Zehra|Zeynep','Ahmet|Ali|Arif|Aziz|Bekir|Cemal|Cevat|Ekrem|Emin|Enver|Faruk|Halil|Hamdi|Hasan|Hikmet|Hüseyin|İbrahim|İhsan|İsmail|Kemal|Kâzım|Mahmut|Mehmet|Muhtar|Murat|Mustafa|Nihat|Osman|Rıza|Sami|Selim|Süleyman|Şevket|Tevfik|Yusuf','Acar|Akın|Aksoy|Arslan|Aslan|Aydın|Çakır|Çelik|Demir|Demirci|Doğan|Eren|Ertan|Güler|Güneş|Kara|Karaca|Kaya|Koç|Korkmaz|Kurt|Özdemir|Öztürk|Polat|Sarı|Şahin|Taş|Tekin|Uçar|Yalçın|Yıldırım|Yılmaz')
pools['persia']=pool('Afagh|Akram|Aminah|Anis|Azar|Badr|Batul|Effat|Farideh|Farkhondeh|Fatemeh|Forough|Gohar|Hajar|Hamideh|Iran|Khadijeh|Kobra|Leila|Mahin|Mahrokh|Maryam|Masoumeh|Monir|Narges|Parvin|Robabeh|Sakineh|Shirin|Tahereh|Zahra|Zinat','Abbas|Abdollah|Ahmad|Ali|Amin|Amir|Asadollah|Aziz|Esmaeil|Faramarz|Farhad|Fereydoun|Gholam|Habib|Hassan|Hossein|Iraj|Jafar|Javad|Karim|Mahmoud|Majid|Mansour|Masoud|Mehdi|Mohammad|Mostafa|Nader|Reza|Saeed|Sadegh|Taghi|Yousef','Abbasi|Ahmadi|Akbari|Alavi|Amini|Ansari|Asadi|Azizi|Bahrami|Ebrahimi|Farahani|Ghasemi|Hosseini|Jafari|Karimi|Kazemi|Mahdavi|Mansouri|Mazandarani|Mirzaei|Moradi|Mousavi|Naderi|Naseri|Rahimi|Rashidi|Rezaei|Sadeghi|Shirazi|Taheri|Yazdani|Yousefi')
pools['north_india']=pool('Anandi|Anasuya|Asha|Bimla|Champa|Damayanti|Durga|Ganga|Gayatri|Gita|Indira|Kamala|Kanta|Kaushalya|Kumud|Lakshmi|Lalita|Laxmi|Leela|Madhuri|Malati|Meera|Nirmala|Padma|Parvati|Radha|Rama|Rukmini|Saraswati|Saroj|Shanti|Sita|Savitri|Usha|Vidya','Amar|Anand|Arjun|Baldev|Bhagwan|Chandra|Dev|Dharam|Dinesh|Gopal|Govind|Hari|Harish|Jagdish|Kailash|Keshav|Krishna|Lal|Madan|Mohan|Narayan|Om|Prakash|Prem|Raghunath|Rajendra|Ram|Ramesh|Sohan|Surendra|Vijay|Vinod|Vishnu','Agarwal|Awasthi|Bajpai|Bansal|Bhargava|Bhatnagar|Chauhan|Chaturvedi|Dayal|Desai|Dwivedi|Gupta|Jain|Joshi|Kapoor|Khanna|Kulshreshtha|Malhotra|Mathur|Mehta|Mishra|Mittal|Pandey|Pathak|Rai|Rastogi|Saxena|Sharma|Shukla|Sinha|Srivastava|Tripathi|Tiwari|Verma')
pools['bengal']=pool('Amala|Anima|Annapurna|Aparna|Ashalata|Bela|Bina|Binodini|Chandrabati|Charulata|Damayanti|Dipali|Gouri|Hemlata|Indubala|Kamala|Kanaklata|Labanya|Leela|Malati|Maya|Mrinalini|Nirmala|Protibha|Radharani|Renuka|Sarala|Sabitri|Sushila|Uma','Abani|Amal|Amar|Ananta|Ashok|Bimal|Binay|Chandan|Debendra|Dhirendra|Gopal|Harendra|Hemanta|Hiralal|Jatindra|Kalyan|Kamal|Kishore|Manik|Moti|Naren|Nirmal|Prabhat|Pradip|Pranab|Ratan|Samaresh|Satish|Subodh|Suresh','Adhikari|Bagchi|Banerjee|Basu|Bhattacharya|Biswas|Bose|Chakraborty|Chatterjee|Chaudhuri|Das|Dasgupta|Datta|Dey|Dutta|Ganguly|Ghosh|Guha|Kar|Majumdar|Mitra|Mukherjee|Pal|Ray|Saha|Sanyal|Sarkar|Sen|Sengupta')
# Tamil personal name + parent/family-style initial/name; no caste inference.
pools['south_india']=pool('Abirami|Anandhi|Angammal|Bhavani|Chellammal|Deivanai|Dhanalakshmi|Janaki|Kamala|Kannamma|Karpagam|Lakshmi|Lalitha|Mangalam|Meenakshi|Muthulakshmi|Padmavathi|Rajammal|Rajalakshmi|Rukmini|Saraswathi|Seethalakshmi|Soundarya|Subbulakshmi|Thangam|Valli|Vasantha|Vijayalakshmi','Annamalai|Arumugam|Balasubramanian|Chidambaram|Doraisamy|Ganapathy|Gopal|Govindasamy|Krishnan|Kumarasamy|Manickam|Murugan|Muthusamy|Narayanan|Palani|Paramasivam|Perumal|Rajagopal|Raman|Ramasamy|Sankaran|Sivakumar|Subramanian|Sundaram|Thangavel|Venkataraman','Annamalai|Arumugam|Balasubramanian|Chidambaram|Doraisamy|Ganapathy|Gopal|Govindasamy|Krishnan|Kumarasamy|Manickam|Murugan|Muthusamy|Narayanan|Palani|Raman|Ramasamy|Sankaran|Subramanian|Sundaram|Thangavel|Venkataraman')
pools['china']=pool('Aihua|Chunhua|Chunlan|Fang|Fengying|Guihua|Guiying|Hongmei|Huilan|Huizhen|Jing|Jinghua|Lanfang|Lanxiang|Lihua|Lijuan|Liying|Mei|Meihua|Meilan|Peilan|Qing|Qiuying|Shuying|Shuzhen|Xiulan|Xiuying|Xiujuan|Yulan|Yuxiang|Zhen|Zhenhua','Baoguo|Baoqing|Changqing|Cheng|Chengde|Chenglin|Chunsheng|Dehua|Desheng|Fucheng|Fugui|Guangming|Guoqiang|Hong|Jianhua|Jinbao|Jing|Jingsheng|Kang|Ming|Mingde|Minghua|Qing|Qinghua|Ren|Sheng|Shiming|Shuyuan|Tiancheng|Wen|Wenhui|Wenqing|Xiang|Yong|Yongsheng|Zhong|Zhonghua','Bai|Cai|Chen|Cheng|Deng|Ding|Fang|Feng|Fu|Gao|Gu|Guo|Han|He|Hong|Hu|Huang|Jiang|Jin|Li|Liang|Lin|Liu|Luo|Ma|Meng|Pan|Qian|Qiu|Shen|Shi|Song|Sun|Tang|Wang|Wei|Wu|Xie|Xu|Yang|Yao|Ye|Yu|Zhang|Zhao|Zheng|Zhou|Zhu')
pools['japan']=pool('Chiyo|Chiyoko|Fumi|Fumiko|Hana|Hanako|Haru|Haruko|Hideko|Hisako|Hisa|Kame|Kiku|Kikuko|Kimi|Kiyoko|Kiyo|Masa|Masako|Mitsu|Mitsuko|Miyo|Miyoko|Sachi|Sachiko|Setsu|Setsuko|Shizu|Shizuko|Taka|Takako|Tami|Tamiko|Toshiko|Ume|Yoshi|Yoshiko','Akira|Hajime|Hideo|Hiroshi|Ichiro|Isamu|Jiro|Kazuo|Kiyoshi|Makoto|Masao|Masaru|Minoru|Noboru|Osamu|Saburo|Seiichi|Shigeru|Shinichi|Shoichi|Shoji|Susumu|Tadashi|Takeshi|Taro|Teruo|Tetsuo|Toshio|Yasuo|Yoshio|Yutaka','Abe|Akiyama|Endo|Fujii|Fujita|Goto|Hasegawa|Hayashi|Honda|Inoue|Ishii|Ishikawa|Ito|Kato|Kimura|Kobayashi|Kondo|Matsuda|Matsumoto|Mori|Murakami|Nakamura|Nakayama|Ogawa|Okada|Ono|Saito|Sasaki|Sato|Shimizu|Suzuki|Takahashi|Takeda|Tanaka|Ueda|Watanabe|Yamada|Yamaguchi|Yamamoto|Yoshida')
pools['korea']=pool('Bok-sun|Chun-ja|Chun-sun|Eun-suk|Geum-sun|Hui-sun|Hye-suk|Jeong-suk|Jeong-sun|Mi-suk|Myeong-suk|Ok-bun|Ok-ja|Ok-sun|Sang-sun|Sun-bok|Sun-deok|Sun-ja|Sun-yeong|Yeong-ja|Yeong-suk|Yeong-sun|Yun-suk|Yun-yeong','Beom-su|Bong-su|Byeong-ho|Chang-ho|Chang-su|Cheol-su|Dae-sik|Dong-su|Gyeong-ho|Han-seok|Hyeon-su|Il-su|Jae-ho|Jeong-ho|Jin-su|Jong-su|Myeong-ho|Sang-ho|Seong-su|Seong-tae|Sun-cheol|Yeong-ho|Yeong-su|Yong-ho|Yong-su|Yun-seok','An|Bae|Baek|Bang|Cha|Chae|Cho|Choi|Hong|Hwang|Jeon|Jeong|Jo|Ju|Kang|Kim|Ko|Kwon|Lee|Lim|Moon|Nam|Oh|Park|Ryu|Seo|Shin|Sim|Song|Yoon|Yu')
pools['vietnam']=pool('Anh|An|Bích|Cúc|Diệp|Dung|Giang|Hạnh|Hiền|Hoa|Hồng|Huệ|Hương|Lan|Liên|Linh|Mai|Ngọc|Nhung|Oanh|Phượng|Quỳnh|Sen|Thảo|Thu|Thủy|Trang|Tuyết|Vân|Xuân','An|Anh|Bảo|Bình|Cường|Đạt|Đức|Dũng|Giang|Hải|Hiếu|Hoàng|Hùng|Huy|Khánh|Kiên|Lâm|Long|Minh|Nam|Nghĩa|Phúc|Quang|Sơn|Tâm|Thành|Thiện|Trung|Tuấn|Vinh','Bùi|Cao|Đặng|Đinh|Đỗ|Đoàn|Dương|Hồ|Hoàng|Huỳnh|Lê|Lý|Ngô|Nguyễn|Phạm|Phan|Trần|Trịnh|Trương|Võ|Vũ')
# Java's naming systems include mononyms; full authored compounds avoid
# imposing hereditary surnames where not customary.
jf=words('Aminah|Asih|Endang|Kartini|Lastri|Murni|Ningsih|Rahayu|Rukmini|Sari|Siti|Sri|Sumarni|Sundari|Surti|Sulastri|Tari|Tini|Wati|Wulan|Wuryani|Yatini')
jm=words('Agus|Bambang|Budi|Darma|Darto|Djarot|Hardjo|Harto|Joko|Karto|Kasman|Mulyono|Pardi|Pramono|Rahardjo|Sarjo|Sastro|Slamet|Soedarsono|Soekarno|Sudarma|Suharto|Sukardi|Surono|Wibowo')
# Avoid names identical to prominent historical people.
jf=[x for x in jf if x!='Kartini'];jm=[x for x in jm if x not in ('Soekarno','Suharto')]
suffixf=words('Ayu|Dewi|Hartini|Lestari|Murni|Ningsih|Rahayu|Sari|Sulastri|Utami|Wati|Wulandari')
suffixm=words('Darma|Hadi|Hardjo|Harto|Pranoto|Raharjo|Santoso|Sastro|Wibowo|Widodo|Wiryo|Yuwono')
f=[x for x in jf]+[x+' '+y for x in jf for y in suffixf if x!=y]
m=[x for x in jm]+[x+' '+y for x in jm for y in suffixm if x!=y]
pools['java']={'first':list(dict.fromkeys(f+m)),'first_female':f,'first_male':m,'first_nonbinary':f[:20]+m[:20],'last':['Unused'],'name_mode':'mononym'}
pools['philippines']=pool('Adela|Amalia|Ana|Anita|Aurora|Belen|Carmen|Cecilia|Clarita|Concepcion|Consuelo|Dolores|Elenita|Elisa|Encarnacion|Esperanza|Felisa|Gloria|Guadalupe|Josefa|Juanita|Ligaya|Lourdes|Lucia|Luisa|Magdalena|Maria|Marta|Mercedes|Paz|Remedios|Rosa|Soledad|Teresa','Agustin|Alberto|Andres|Antonio|Arturo|Benigno|Carlos|Cesar|Daniel|Dominador|Eduardo|Emilio|Enrique|Ernesto|Esteban|Felipe|Fernando|Francisco|Gabriel|Gregorio|Jose|Juan|Julio|Leonardo|Luis|Manuel|Mariano|Miguel|Pablo|Pedro|Ramon|Ricardo|Salvador|Teodoro|Vicente','Abad|Aguilar|Alcantara|Aquino|Bautista|Calderon|Castillo|Castro|Cruz|David|Dela Cruz|Del Rosario|Diaz|Domingo|Fernandez|Flores|Garcia|Gonzales|Gutierrez|Hernandez|Lacson|Lopez|Mabini|Manalo|Marquez|Mendoza|Navarro|Pascual|Perez|Ramos|Reyes|Rivera|Salazar|Santos|Soriano|Torres|Villanueva')
# Fictional supernatural names use invented roots and explicitly fantastical
# epithets; none corresponds to a real ancient people or living culture.
roots=words('Avel|Belor|Cairn|Drel|Eshral|Faelor|Gethen|Havrel|Ilyr|Jovar|Kaelor|Lethen|Mirel|Nerath|Oryth|Phaelor|Qirath|Riven|Saelor|Teral|Ulven|Vareth|Weyr|Xerel|Yval|Zareth|Aven|Dovar|Elvar|Feryn|Heren|Isvar|Jethal|Keral|Lurath|Marnel|Nivor|Orbel|Rethal|Savel|Tivren|Vorel|Wenath|Yareth|Zirven')
epithets={
'mummies':'Wrapped Sentinel|Preserved Wanderer|Quiet Custodian|Lantern Bearer|Keeper of the Veil|Ancient Witness|Linen-bound Scholar|Vault Keeper',
'revenants':'Returning Echo|Quiet Wanderer|Restless Witness|Remembered Scholar|Faded Companion|Last Witness|Unfinished Voice|Evening Figure',
'immortals':'Timeless Wanderer|Patient Witness|Distant Scholar|Silent Companion|Ever-Walking Light|Keeper of Ages|Unhurried Guide|Ancient Listener',
'stone_guardians':'Stone Watcher|Sandstone Keeper|Granite Witness|Obsidian Protector|Basalt Listener|Marble Sentinel|Silent Monolith|Carved Guardian',
'living_statues':'Bronze Effigy|Marble Figure|Copper Figure|Golden Sentinel|Silver Form|Weathered Idol|Animated Column|Glazed Figure',
'spectral_ancients':'Lingering Echo|Silver Apparition|Drifting Shadow|Quiet Presence|Luminous Witness|Mist Companion|Pale Observer|Translucent Guide',
'sandborn':'Dune Walker|Dust Witness|Sand Figure|Wind Companion|Grain Weaver|Dust Form|Sand Listener|Shifting Presence',
'serpent_kin':'Coiled Witness|Scale Keeper|Serpentine Guide|Ivory Coil|Bronze Scale|Quiet Oracle|Coiled Reader|Luminous Serpent',
'cursed_ones':'Relic-bound Wanderer|Unfinished Mark|Quiet Vessel|Ancient Burden|Silent Companion|Veiled Figure|Reluctant Witness|Faded Presence',
'elemental_guardians':'Storm Form|Frost Witness|Flame Figure|Mist Sentinel|Stone Spark|Rain Keeper|Wind Guardian|Glowing Observer',
'lost_descendants':'Archive Wanderer|Island Scholar|Memory Keeper|Hidden Witness|Quiet Reader|Sanctuary Guide|Enclave Traveler|Ancient Listener'}
for sid,titles in epithets.items():
 values=[r+' · '+t for r in roots for t in words(titles)]
 pools[sid]={'first':values,'last':['Unused'],'name_mode':'mononym'}
pools['humans']=copy.deepcopy(pools['britain'])
aliases=words('Lantern|Atlas|Compass|Sparrow|Quill|Finch|Willow|Harbor|Cedar|Wren|Maple|Birch|Lark|Hazel|Olive|River|Elm|Fern|Starling|Juniper|Ivy|Dawn|Field|Reed|Linden|Pine|Ash|Meadow|Clover|Flint|Bramble|Candle|Poppy|Wheat|Dove|Stone|Holly|Marten|Sage|Grove|Raven')
for p in pools.values():p['alias']=aliases
dump('names/names.json',{**pools['britain'],'name_mode':'pair','pool_policy':'strict','alias_policy':'deterministic','alias_probability':.35,'alias':aliases,'pools':pools})
# Independently sampled visible human traits; origin and nationality never
# determine body, face, skin, hair, eye color or clothing. Species profiles
# override or omit human-only anatomy.
appearance=copy.deepcopy(json.loads((BASE/'modules'/'embers_of_resistance'/'content'/'appearance.json').read_text()))
def weights(values):return [{'value':x,'weight':1} for x in words(values)]
appearance['origin']=[{'value':r[0],'weight':1} for r in origins+superorigins]
appearance['clothes']=weights('1920s–1930s practical canvas expedition jacket|period linen travel shirt|weathered wool coat|tailored period waistcoat|practical field blouse and trousers|period academic jacket|rolled-sleeve cotton shirt|1920s–1930s travel dress|period work overalls|lightweight field coat|tweed jacket|plain knitted cardigan|linen vest')
appearance['headwear']=weights('none|period felt hat|plain cloth cap|wide-brim sun hat|soft newsboy cap|simple headscarf|wool cap|period cloth headband')
appearance['accessory']=weights('none|notebook|folded fictional map|small pencil case|dusty field bag|leather satchel|period spectacles|pocket watch|small lantern|plain scarf')
appearance['hairstyle']=weights('neatly parted|short side-parted|natural curls|wavy bob|short cropped|finger waves|loose natural coils|tied back|braided|bun|bald|short practical cut')
appearance['personality']=weights('curious and patient|careful and reserved|open-minded|thoughtful|observant|committed|methodical|friendly|practical|modest|enthusiastic|quietly determined')
appearance['motivation']=weights('Learn through respectful exploration|Share knowledge with communities|Protect fictional objects and stories|Learn how to support fellow explorers|Document puzzling phenomena as imagined fiction')
extras={
 'occult_marks':'none|subtle invented decorative markings','horns':'none|stone-like horn shapes','wings':'none|translucent wing shapes','fangs':'none|visible serpentine fangs','spectral_presence':'none|faint translucent shimmer','supernatural_traits':'none|fictional supernatural manifestation','ears':'human ears|pointed fictional ears','fur':'none|soft fictional fur','body_material':'ordinary human skin|sandstone|bronze|marble|granite|obsidian|spectral mist|sand grains|scales|elemental energy|weathered cloth','scales':'none|fine overlapping scales','elemental_aura':'none|subtle light|soft mist','armor_style':'none|period protective fieldwear|fictional stone adornment','skin_detail':'natural human features|weathered carved texture|light texture','cultural_symbol':'none|fictional abstract emblem','ornament':'none|simple abstract adornment','eye_patch':'none|plain eye patch','surface':'natural|stone texture|metal texture|cloth wrappings|spectral light|sand grains','texture':'natural|smooth|weathered|rough|translucent','silhouette':'ordinary adult silhouette|fictional guardian silhouette|floating apparition','luminous_pattern':'none|subtle glimmer','palette':'muted earth tones|soft neutral colors|cool atmospheric shades','shape':'adult humanoid|fictional object-form','motion':'standing|hovering|gently drifting','material':'natural|stone|metal|mist|sand',
 'background':'plain period academic room|fictional expedition library|neutral painted studio|fictional ruins at a distance','scar':'none|faint healed scar','tattoo':'none|fictional abstract marks','piercing':'none|small earrings'}
for k,s in extras.items():appearance[k]=weights(s)
# Never randomly assign nonhuman traits to ordinary humans. They are reserved
# base keys with neutral defaults; authored species profiles override them.
for k in extras:
 if k not in ('background','scar','tattoo','piercing','eye_patch','ornament','skin_detail'):appearance[k]=[{'value':appearance[k][0]['value'],'weight':1}]
dump('content/appearance.json',appearance)
motives=rows("""Understand unfamiliar stories through respectful listening.|Unbekannte Geschichten durch respektvolles Zuhören verstehen.|Comprendre des récits inconnus par une écoute respectueuse.|Comprender relatos desconocidos mediante una escucha respetuosa.|Comprendere storie sconosciute con un ascolto rispettoso.
Document fictional mysteries without claiming ownership.|Fiktive Geheimnisse dokumentieren, ohne Besitz zu beanspruchen.|Documenter des mystères fictifs sans revendiquer leur propriété.|Documentar misterios ficticios sin reclamar su propiedad.|Documentare misteri fittizi senza rivendicarne la proprietà.
Share observations with fellow researchers.|Beobachtungen mit Forschenden teilen.|Partager ses observations avec d’autres chercheurs.|Compartir observaciones con otros investigadores.|Condividere osservazioni con altri ricercatori.
Find a place among people who value curiosity.|Einen Platz unter Menschen finden, die Neugier schätzen.|Trouver sa place parmi ceux qui apprécient la curiosité.|Encontrar un lugar entre quienes valoran la curiosidad.|Trovare posto tra chi apprezza la curiosità.
Understand a fictional phenomenon encountered long ago.|Ein vor langer Zeit erlebtes fiktives Phänomen verstehen.|Comprendre un phénomène fictif rencontré autrefois.|Comprender un fenómeno ficticio conocido hace tiempo.|Comprendere un fenomeno fittizio incontrato tempo fa.
Support the safety and comfort of expedition colleagues.|Sicherheit und Wohlbefinden der Expeditionskollegen unterstützen.|Soutenir la sécurité et le confort des collègues d’expédition.|Apoyar la seguridad y bienestar de los compañeros de expedición.|Sostenere sicurezza e benessere dei compagni di spedizione.
Preserve imagined records for later generations.|Erfundene Aufzeichnungen für spätere Generationen bewahren.|Préserver des archives imaginaires pour les générations futures.|Conservar registros imaginarios para generaciones futuras.|Conservare archivi immaginari per le generazioni future.
Explore new questions rather than collect acclaim.|Neue Fragen erforschen, statt Ruhm zu sammeln.|Explorer de nouvelles questions plutôt que chercher la gloire.|Explorar nuevas preguntas en vez de buscar fama.|Esplorare nuove domande invece di cercare fama.""")
convictions=rows("""Discovery entails responsibility and humility.|Entdeckung verlangt Verantwortung und Bescheidenheit.|La découverte implique responsabilité et humilité.|El descubrimiento exige responsabilidad y humildad.|La scoperta richiede responsabilità e umiltà.
Knowledge should be shared with those who preserve it.|Wissen sollte mit jenen geteilt werden, die es bewahren.|Le savoir doit être partagé avec ceux qui le préservent.|El conocimiento debe compartirse con quienes lo conservan.|La conoscenza va condivisa con chi la custodisce.
A mystery is not permission to disregard others.|Ein Geheimnis rechtfertigt keine Missachtung anderer.|Un mystère ne justifie pas le mépris des autres.|Un misterio no permite ignorar a los demás.|Un mistero non giustifica il disprezzo altrui.
Curiosity matters more than prestige.|Neugier ist wichtiger als Ansehen.|La curiosité importe plus que le prestige.|La curiosidad importa más que el prestigio.|La curiosità conta più del prestigio.
Ordinary kindness sustains long journeys.|Alltägliche Güte trägt lange Reisen.|La bonté ordinaire soutient les longs voyages.|La bondad cotidiana sostiene los viajes largos.|La gentilezza quotidiana sostiene i viaggi lunghi.
Uncertainty is worth acknowledging.|Unsicherheit verdient Anerkennung.|L’incertitude mérite d’être reconnue.|Vale la pena reconocer la incertidumbre.|L’incertezza merita di essere riconosciuta.
A colleague’s safety matters more than any object.|Die Sicherheit eines Kollegen zählt mehr als jeder Gegenstand.|La sécurité d’un collègue compte plus que tout objet.|La seguridad de un compañero vale más que cualquier objeto.|La sicurezza di un collega conta più di ogni oggetto.
Every community has a voice in its own stories.|Jede Gemeinschaft hat eine Stimme in ihren eigenen Geschichten.|Chaque communauté a voix au chapitre dans ses propres récits.|Cada comunidad tiene voz en sus propias historias.|Ogni comunità ha voce nelle proprie storie.""")
fears=rows("""Disappointing trusted companions|Vertraute Gefährten enttäuschen|Décevoir ses compagnons de confiance|Decepcionar a compañeros de confianza|Deludere i compagni fidati
Forgetting an important question|Eine wichtige Frage vergessen|Oublier une question importante|Olvidar una pregunta importante|Dimenticare una domanda importante
Being misunderstood|Missverstanden werden|Être mal compris|Ser malinterpretado|Essere frainteso
Losing a treasured memory|Eine wertvolle Erinnerung verlieren|Perdre un souvenir précieux|Perder un recuerdo preciado|Perdere un ricordo prezioso
Letting ambition overshadow judgment|Ehrgeiz über das Urteilsvermögen stellen|Laisser l’ambition dominer le jugement|Dejar que la ambición eclipse el juicio|Lasciare che l’ambizione oscuri il giudizio
Facing a mystery alone|Einem Geheimnis allein begegnen|Affronter un mystère seul|Enfrentar un misterio en soledad|Affrontare un mistero da soli
Failing to appreciate a warning|Eine Warnung nicht ernst nehmen|Ne pas apprécier un avertissement|No apreciar una advertencia|Non apprezzare un avvertimento
Being remembered inaccurately|Falsch in Erinnerung bleiben|Être mal remémoré|Ser recordado de forma inexacta|Essere ricordati inesattamente""")
hopes=rows("""Write a careful imagined travel journal.|Ein sorgfältiges fiktives Reisetagebuch verfassen.|Écrire un journal de voyage imaginaire soigné.|Escribir un diario de viaje imaginario cuidadoso.|Scrivere un diario di viaggio immaginario accurato.
Teach a new generation of curious companions.|Eine neue Generation neugieriger Gefährten unterrichten.|Enseigner à une nouvelle génération de compagnons curieux.|Enseñar a una nueva generación de compañeros curiosos.|Insegnare a una nuova generazione di compagni curiosi.
Build a welcoming shared library.|Eine einladende gemeinsame Bibliothek aufbauen.|Créer une bibliothèque commune accueillante.|Crear una biblioteca compartida acogedora.|Creare una biblioteca comune accogliente.
Reconnect with a distant friend.|Einen fernen Freund wiedersehen.|Retrouver un ami lointain.|Reencontrarse con un amigo lejano.|Ritrovare un amico lontano.
Understand a longstanding fictional puzzle.|Ein seit langem bestehendes fiktives Rätsel verstehen.|Comprendre une énigme fictive ancienne.|Comprender un enigma ficticio antiguo.|Comprendere un antico enigma fittizio.
Find time for music, rest and companionship.|Zeit für Musik, Ruhe und Gemeinschaft finden.|Trouver du temps pour la musique, le repos et la compagnie.|Encontrar tiempo para la música, el descanso y la compañía.|Trovare tempo per musica, riposo e compagnia.
Help create a thoughtful exhibit.|Bei einer durchdachten Ausstellung mitwirken.|Aider à créer une exposition réfléchie.|Ayudar a crear una exposición reflexiva.|Aiutare a creare una mostra ponderata.
Share stories without forgetting their context.|Geschichten teilen, ohne ihren Kontext zu vergessen.|Partager des récits sans oublier leur contexte.|Compartir historias sin olvidar su contexto.|Condividere storie senza dimenticarne il contesto.""")
mysteries=rows("""An invented map fragment with no known destination|Ein erfundenes Kartenfragment ohne bekanntes Ziel|Un fragment de carte inventé sans destination connue|Un fragmento de mapa inventado sin destino conocido|Un frammento di mappa inventato senza destinazione nota
A remembered melody from an imaginary sanctuary|Eine erinnerte Melodie aus einem imaginären Heiligtum|Une mélodie remémorée d’un sanctuaire imaginaire|Una melodía recordada de un santuario imaginario|Una melodia ricordata da un santuario immaginario
A fictional symbol appearing in two unrelated sketches|Ein fiktives Symbol in zwei unabhängigen Skizzen|Un symbole fictif dans deux croquis indépendants|Un símbolo ficticio en dos bocetos independientes|Un simbolo fittizio in due schizzi indipendenti
An old fictional note with an unfinished question|Eine alte fiktive Notiz mit einer unvollendeten Frage|Une ancienne note fictive à la question inachevée|Una vieja nota ficticia con una pregunta inconclusa|Una vecchia nota fittizia con una domanda incompiuta
A recurring imagined dream of a distant island|Ein wiederkehrender imaginärer Traum von einer fernen Insel|Un rêve imaginaire récurrent d’une île lointaine|Un sueño imaginario recurrente de una isla lejana|Un sogno immaginario ricorrente di un’isola lontana
A mysterious but fictional lantern inscription|Eine geheimnisvolle, aber fiktive Laterneninschrift|Une inscription de lanterne mystérieuse mais fictive|Una inscripción de farol misteriosa pero ficticia|Un’iscrizione di lanterna misteriosa ma fittizia
A forgotten fictional name from an invented civilization|Ein vergessener fiktiver Name einer erfundenen Zivilisation|Un nom fictif oublié d’une civilisation inventée|Un nombre ficticio olvidado de una civilización inventada|Un nome fittizio dimenticato di una civiltà inventata
No personal mystery recorded|Kein persönliches Geheimnis verzeichnet|Aucun mystère personnel consigné|Ningún misterio personal registrado|Nessun mistero personale registrato""")
dump('content/expedition_identity.json',{'enabled':True,'origin_dimension':'origin_region','society_dimension':'expedition_society','nationality_dimension':'nationality','culture_dimension':'cultural_background','profession_dimension':'pre_expedition_profession','education_dimension':'education_background','motivations':[x[0] for x in motives],'convictions':[x[0] for x in convictions],'fears':[x[0] for x in fears],'hopes':[x[0] for x in hopes],'mysteries':[x[0] for x in mysteries],'story_enabled':True,'story_label':'Personal travel report','story_context':'Original fictional alternate 1920–1939 pulp adventure. Every supernatural species, lost civilization, relic, site and mystery is invented. Living human cultures are never supernatural or inferior. Respect local communities, conservation, consent and cultural heritage. Never give instructions to locate, excavate, loot, remove, authenticate or restore real artifacts or enter protected sites. Never invent real historical discoveries, artifacts or claims. Fictional experiences are not historical testimony.'})
labels=rows("""Home origin|Herkunft|Origine|Origen|Provenienza
Expedition society|Expeditionsgesellschaft|Société d’expédition|Sociedad expedicionaria|Società di spedizione
Nationality or affiliation|Nationalität oder Zugehörigkeit|Nationalité ou affiliation|Nacionalidad o afiliación|Nazionalità o affiliazione
Cultural background|Kultureller Hintergrund|Contexte culturel|Trasfondo cultural|Contesto culturale
Previous profession|Früherer Beruf|Profession antérieure|Profesión anterior|Professione precedente
Education background|Bildungshintergrund|Parcours éducatif|Formación|Percorso formativo
Explorer dossier|Entdeckerakte|Dossier d’explorateur|Expediente de explorador|Dossier dell’esploratore
Expedition motivation|Expeditionsmotivation|Motivation d’expédition|Motivación expedicionaria|Motivazione della spedizione
Personal conviction|Persönliche Überzeugung|Conviction personnelle|Convicción personal|Convinzione personale
Personal fear|Persönliche Angst|Crainte personnelle|Temor personal|Timore personale
Personal hope|Persönliche Hoffnung|Espoir personnel|Esperanza personal|Speranza personale
Possible fictional mystery|Mögliches fiktives Geheimnis|Mystère fictif possible|Posible misterio ficticio|Possibile mistero fittizio
Original fictional character and mysteries, not historical testimony.|Fiktive Figur und Geheimnisse, keine historischen Zeugnisse.|Personnage et mystères fictifs, non témoignage historique.|Personaje y misterios ficticios, no testimonio histórico.|Personaggio e misteri fittizi, non testimonianza storica.
Personal travel report|Persönlicher Reisebericht|Récit de voyage personnel|Relato de viaje personal|Relazione di viaggio personale
Generate travel report|Reisebericht generieren|Générer le récit de voyage|Generar relato de viaje|Genera relazione di viaggio
Fictional interpretation of recorded facts; not historical testimony.|Fiktive Interpretation aufgezeichneter Fakten; keine historische Zeugenaussage.|Interprétation fictive de faits enregistrés ; pas un témoignage historique.|Interpretación ficticia de hechos registrados; no testimonio histórico.|Interpretazione fittizia di fatti registrati; non testimonianza storica.
Recorded facts|Dokumentierte Fakten|Faits enregistrés|Hechos registrados|Fatti registrati
Expedition completed|Expedition abgeschlossen|Expédition achevée|Expedición completada|Spedizione completata
Expedition discovery|Expeditionsentdeckung|Découverte d’expédition|Descubrimiento de expedición|Scoperta di spedizione
Environmental challenge overcome|Umweltgefahr überwunden|Défi environnemental surmonté|Desafío ambiental superado|Sfida ambientale superata
Research milestone|Forschungsmeilenstein|Étape de recherche|Hito de investigación|Traguardo di ricerca
Restoration milestone|Restaurierungsmeilenstein|Étape de restauration|Hito de restauración|Traguardo di restauro
Discovered region|Entdeckte Region|Région découverte|Región descubierta|Regione scoperta
expedition_journey|Expeditionsreise|Voyage d’expédition|Viaje expedicionario|Viaggio di spedizione""")
langs=('en','de','fr','es','it');locales={l:{} for l in langs}
for row in labels+motives+convictions+fears+hopes+mysteries:
 for i,l in enumerate(langs):locales[l][row[0]]=row[i]
for row in origins+superorigins+societies+nationalities+cultures+professions+education:
 for i,l in enumerate(langs):locales[l][row[1]]=row[i+1]
dump('.identity-locales.json',locales)
