"""Generate fictional Hellenic names and independent intellectual backgrounds."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]/'modules'/'the-grand-debate'
def dump(name,d):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(s):return [tuple(x.split('|')) for x in s.strip().splitlines()]
origins=rows("""athens|Athens|Athen|Athènes|Atenas|Atene
sparta|Sparta|Sparta|Sparte|Esparta|Sparta
corinth|Corinth|Korinth|Corinthe|Corinto|Corinto
thebes|Thebes|Theben|Thèbes|Tebas|Tebe
miletus|Miletus|Milet|Milet|Mileto|Mileto
ephesus|Ephesus|Ephesos|Éphèse|Éfeso|Efeso
samos|Samos|Samos|Samos|Samos|Samo
rhodes|Rhodes|Rhodos|Rhodes|Rodas|Rodi
thessaly|Thessaly|Thessalien|Thessalie|Tesalia|Tessaglia
macedon|Macedon|Makedonien|Macédoine|Macedonia|Macedonia
crete|Crete|Kreta|Crète|Creta|Creta
cyrene|Cyrene|Kyrene|Cyrène|Cirene|Cirene
syracuse|Syracuse|Syrakus|Syracuse|Siracusa|Siracusa
magna_graecia|Magna Graecia|Großgriechenland|Grande-Grèce|Magna Grecia|Magna Grecia""")
professions=rows("""teacher|Teacher|Lehrkraft|Enseignant|Docente|Insegnante
traveler|Traveler|Reisender|Voyageur|Viajero|Viaggiatore
mathematician|Mathematician|Mathematiker|Mathématicien|Matemático|Matematico
artisan|Artisan|Handwerker|Artisan|Artesano|Artigiano
poet|Poet|Dichter|Poète|Poeta|Poeta
physician|Physician|Arzt|Médecin|Médico|Medico
merchant|Merchant|Kaufmann|Marchand|Comerciante|Mercante
historian|Historian|Historiker|Historien|Historiador|Storico
astronomer|Astronomer|Astronom|Astronome|Astrónomo|Astronomo
geometer|Geometer|Geometriker|Géomètre|Geómetra|Geometra
legal_scholar|Legal Scholar|Gesetzeskundiger|Juriste|Jurista|Giurista
artist|Artist|Künstler|Artiste|Artista|Artista
musician|Musician|Musiker|Musicien|Músico|Musicista
natural_observer|Natural Observer|Naturbeobachter|Observateur de la nature|Observador natural|Osservatore della natura
free_thinker|Free Thinker|Freier Denker|Libre penseur|Librepensador|Libero pensatore
former_soldier|Former Soldier|Ehemaliger Soldat|Ancien soldat|Exsoldado|Ex soldato
playwright|Playwright|Bühnenautor|Dramaturge|Dramaturgo|Drammaturgo
librarian|Librarian|Bibliothekar|Bibliothécaire|Bibliotecario|Bibliotecario""")
interests=rows("""good_life|The Good Life|Das gute Leben|La vie bonne|La buena vida|La vita buona
justice|Justice|Gerechtigkeit|Justice|Justicia|Giustizia
truth|Truth|Wahrheit|Vérité|Verdad|Verità
friendship|Friendship|Freundschaft|Amitié|Amistad|Amicizia
natural_world|Natural World|Die Natur|Le monde naturel|El mundo natural|Il mondo naturale
mathematical_order|Mathematical Order|Mathematische Ordnung|Ordre mathématique|Orden matemático|Ordine matematico
language|Language|Sprache|Langage|Lenguaje|Linguaggio
knowledge|Knowledge|Wissen|Savoir|Conocimiento|Conoscenza
beauty|Beauty|Schönheit|Beauté|Belleza|Bellezza
freedom|Freedom|Freiheit|Liberté|Libertad|Libertà
change|Change|Veränderung|Changement|Cambio|Cambiamento
identity|Identity|Identität|Identité|Identidad|Identità
emotion|Emotion|Gefühl|Émotion|Emoción|Emozione
community|Community|Gemeinschaft|Communauté|Comunidad|Comunità
certainty|Certainty|Gewissheit|Certitude|Certeza|Certezza
perception|Perception|Wahrnehmung|Perception|Percepción|Percezione""")
methods=rows("""careful_questions|Careful questioning|Bedachte Fragen|Questions réfléchies|Preguntas meditadas|Domande ponderate
counterexample|Counterexamples|Gegenbeispiele|Contre-exemples|Contraejemplos|Controesempi
formal_argument|Formal argument|Formales Argument|Argument formel|Argumento formal|Argomento formale
public_oratory|Public oratory|Öffentliche Rede|Éloquence publique|Oratoria pública|Oratoria pubblica
joint_inquiry|Joint inquiry|Gemeinsame Untersuchung|Enquête conjointe|Indagación conjunta|Indagine comune
analogy|Analogy|Analogie|Analogie|Analogía|Analogia
observation|Close observation|Genaue Beobachtung|Observation attentive|Observación atenta|Osservazione attenta
thought_experiment|Thought experiment|Gedankenexperiment|Expérience de pensée|Experimento mental|Esperimento mentale
clarifying_terms|Clarifying terms|Begriffe klären|Clarification des termes|Aclarar términos|Chiarire i termini
dialectical_exchange|Dialectical exchange|Dialektischer Austausch|Échange dialectique|Intercambio dialéctico|Scambio dialettico
narrative|Illustrative narrative|Anschauliche Erzählung|Récit illustratif|Relato ilustrativo|Racconto illustrativo
suspension|Suspension of judgment|Urteilsenthaltung|Suspension du jugement|Suspensión del juicio|Sospensione del giudizio""")
specialties=rows("""ethical_reasoning|Ethical reasoning|Ethisches Denken|Raisonnement éthique|Razonamiento ético|Ragionamento etico
formal_logic|Formal logic|Formale Logik|Logique formelle|Lógica formal|Logica formale
nature_study|Study of nature|Naturkunde|Étude de la nature|Estudio de la naturaleza|Studio della natura
number_theory|Number patterns|Zahlenmuster|Motifs numériques|Patrones numéricos|Schema numerico
geometry|Geometry|Geometrie|Géométrie|Geometría|Geometria
public_affairs|Public affairs|Öffentliche Angelegenheiten|Affaires publiques|Asuntos públicos|Affari pubblici
rhetorical_form|Rhetorical form|Rhetorische Form|Forme rhétorique|Forma retórica|Forma retorica
knowledge_study|Study of knowledge|Erkenntnislehre|Étude de la connaissance|Estudio del conocimiento|Studio della conoscenza
literary_study|Literary inquiry|Literarische Forschung|Étude littéraire|Investigación literaria|Ricerca letteraria
history|Historical inquiry|Historische Forschung|Étude historique|Investigación histórica|Ricerca storica
astronomy|Observation of the sky|Himmelsbeobachtung|Observation du ciel|Observación del cielo|Osservazione del cielo
mediation|Mediation|Vermittlung|Médiation|Mediación|Mediazione
teaching|Teaching methods|Lehrmethoden|Méthodes d’enseignement|Métodos de enseñanza|Metodi didattici
metaphysical_inquiry|Metaphysical inquiry|Metaphysische Forschung|Recherche métaphysique|Investigación metafísica|Ricerca metafisica""")
academies=rows("""olive_circle|Olive Terrace Circle|Zirkel der Oliventerrasse|Cercle de la terrasse des oliviers|Círculo de la terraza de olivos|Circolo della terrazza d’ulivi
marble_school|Marble Courtyard School|Schule des Marmorhofs|École de la cour de marbre|Escuela del patio de mármol|Scuola del cortile di marmo
coastal_circle|Coastal Inquiry Circle|Küstenzirkel|Cercle de recherche côtier|Círculo costero de investigación|Circolo costiero di ricerca
geometry_hall|Hall of Proportions|Halle der Proportionen|Salle des proportions|Salón de las proporciones|Sala delle proporzioni
scroll_house|House of Scrolls|Haus der Schriftrollen|Maison des rouleaux|Casa de los rollos|Casa dei rotoli
stoa_circle|Open Stoa Circle|Offener Stoazirkel|Cercle ouvert de la stoa|Círculo abierto de la estoa|Circolo aperto della stoà
hearth_school|School of the Shared Hearth|Schule des gemeinsamen Herds|École du foyer commun|Escuela del hogar compartido|Scuola del focolare comune
independent|Independent Scholar|Unabhängiger Gelehrter|Érudit indépendant|Erudito independiente|Studioso indipendente""")
dims=[('origin_region','Origin region',origins),('professional_background','Professional background',professions),('interest','Philosophical interest',interests),('discussion_method','Preferred discussion method',methods),('specialization','Intellectual specialization',specialties),('academy_affiliation','Prior academy affiliation',academies)]
dump('content/groupings.json',[{'id':i,'name':label,'members':[{'id':a[0],'name':a[1],**({'name_pool':a[0]} if i=='origin_region' else {})} for a in data]} for i,label,data in dims])
# Inspired personal names rather than modern family surnames. Locality and
# household patronymics distinguish same-named individuals, all fictional.
female="""Thaleia Kallista Lysandra Melantha Arete Phile Metrodora Damaris Elpinike Timarete Klearete Theano Nikarete Myrto Rhodanthe Agathe Aglaia Athenais Berenike Chryseis Dione Dorothea Eirene Eudokia Eudora Eukleia Euphemia Eurydike Galene Glyke Hanna Harmonia Hedeia Hegeso Helenike Hermione Ianthe Ione Isidora Kallianeira Kalliope Kallirhoe Kleio Kleopatra Kleonike Korinna Kybele Lamia Leaina Leontion Ligeia Lysimache Melite Myrrhine Nanno Neaira Neike Nikaia Olympia Phaenna Philainis Philarete Philista Philomela Phoibe Phryne Pythias Sapphira Selene Semele Simaitha Sostrate Sophronia Stratonike Timandra Theodora Theodote Theoxena Tryphosa Xanthe Xenodike Zenais Agathonike Ampharete Antheia Archelois Ariste Damokleia Demo Demetria Dikaia Echetis Eukrateia Eumelia Euphrosyne Hagesandra Hagnodike Herakleia Hipparchia Kalliastra Kleodora Kleophane Lakedaimonia Laodike Leontine Lysithea Mnesarete Niko Phaidra Phanostrate Polykleia Praxilla Satyra Thespia Timokleia Xenarete Zenodote""".split()
male="""Diodoros Menandros Philon Nikandros Alexandros Alkaios Ammonios Anaxandros Antandros Antidoros Antikles Antileon Antimachos Antipatros Apollonios Archelaos Archestratos Aristeides Aristion Ariston Aristomenes Aristoxenos Athenaios Attalos Bion Bryson Charikles Charinos Chaireas Damasios Damokles Damon Demades Demetrios Dikaios Diodotos Diokles Dion Dionysios Dorion Dorotheos Dositheos Drakon Eirenaios Eukleides Eukrates Eumachos Eumelos Eumenes Euphorion Eurybates Eurykleides Eurymachos Euthydemos Gorgion Hegesias Hegesippos Hektor Heliodoros Herakleides Hermippos Hermodoros Heron Hierax Hipponikos Hieron Ion Isidoros Kallias Kallikles Kallinos Kallistratos Kephisodoros Kleandros Klearchos Kleoboulos Kleomenes Kleon Kleonymos Kleostratos Krateros Kritias Ktesias Kyros Lamprokles Leon Leontios Leukon Lykandros Lykon Lysias Lysikles Lysimachos Melesandros Melissos Menekles Menestheus Metrodoros Mnesikles Nikanor Nikias Nikokles Nikomachos Nikostratos Oinopion Onesimos Orpheus Panaetios Parmenion Pason Pausanias Peisandros Periandros Phanias Pheidon Philagros Philaretos Philinos Philippos Philiskos Philokles Philostratos Phrasikles Polydoros Polykles Polymachos Pothos Praxinos Pyrros Satyros Silanos Simon Simmias Skopas Solon Sopatros Sophilos Sosibios Sostratos Stephanos Stilpon Stratokles Straton Thales Theodoros Theodotos Theogenes Theokles Theophilos Theron Timaios Timandros Timarchos Timon Timotheos Tisias Tryphon Xenagoras Xenarchos Xenion Xenokles Xenodoros Zeno Zenodoros""".split()
# Neutral names use single poetic Greek-inspired names, not a medical category.
neutral="""Aster Demos Eirenion Galen Helion Iasion Kallion Kleonion Melion Phaon Rhodion Thalion Xanthion Zenion Arion Charion Dorion Eukleion Harmion Ikarion Lykion Nereon Nikion Phoibion Sotion Theion Anemon Artemion Daphnion Glykon Leukion Myrion Phileon Selenion Timion""".split()
# Avoid major historical philosophers appearing as exact full names.
excluded={'Thales','Solon','Zeno','Stilpon','Panaetios','Simmias','Bion','Eukleides','Aristoxenos','Hegesias','Metrodoros','Hipparchia','Theano'}
female=[x for x in female if x not in excluded]
male=[x for x in male if x not in excluded]
neutral=[x for x in neutral if x not in excluded]
aliases="""The Unwavering|The Questioner|The Voice of Reason|The Reluctant Teacher|The Observer|The Gentle Skeptic|The Wandering Mind|The Relentless Cynic|The Patient Listener|The Careful Reader|The Lantern of Inquiry|The Quiet Geometer|The Persistent Student|The Thoughtful Traveler|The Measured Voice|The Friend of Questions|The Open Mind|The Keeper of Scrolls|The Night Observer|The Bridge of Arguments|The Inquisitive Poet|The Doubtful Scholar|The Steady Hand|The Weaver of Reasons|The Humble Critic|The Reluctant Orator|The Seeker of Clarity|The Garden Listener|The Curious Stranger|The Collector of Paradoxes|The Patient Mentor|The Student of Change|The Unfinished Argument|The Attentive Witness|The Listener at Dawn|The Unhurried Analyst|The Guardian of Definitions|The Uncertain Witness|The Keeper of Patterns|The Partner in Inquiry""".split('|')
# Region-specific locality and culturally plausible patronymic strings.
households="Agathon Alkandros Antiphon Archebios Aristaios Charidemos Damon Demeas Dionysodoros Doriskos Euboulos Eudamos Eukleides Eumelos Euthymos Hegemon Hermogenes Hilos Iason Kallias Kleandros Kleomenes Kraton Kteson Leonidas Leontes Lykos Lysandros Melanion Mnesias Nikandros Niketes Pankrates Philon Philokles Pheidias Polydoros Sagaris Semon Sokration Sophron Stratos Theogenes Theokritos Timagenes Timonides Xenias Zenon".split()
names={'first':list(dict.fromkeys(female+male+neutral)),'first_female':female,'first_male':male,'first_nonbinary':neutral,'last':['of Athens'],'alias':aliases,'pool_policy':'strict','alias_policy':'deterministic','alias_probability':.60,'pools':{}}
for i,reg in enumerate(origins):
 city=reg[1]
 # The pool contains the recognizable locality alone, nearby household
 # descriptors, and a neutral patronymic. No modern invented family name.
 local=households[i:]+households[:i]
 suffix=['of '+city]+['of '+city+', child of '+h for h in local[:28]]
 if reg[0]=='hellenic':raise AssertionError
 names['pools'][reg[0]]={'first':list(dict.fromkeys(female+male+neutral)),'first_female':female,'first_male':male,'first_nonbinary':neutral,'last':suffix,'alias':aliases}
names['pools']['hellenic']={**names['pools']['athens']}
dump('names/names.json',names)
convictions=rows("""A claim should remain open to revision.|Eine Behauptung sollte überprüfbar bleiben.|Une affirmation doit rester révisable.|Una afirmación debe poder revisarse.|Una tesi deve restare rivedibile.
Understanding grows through patient questions.|Verständnis wächst durch geduldige Fragen.|La compréhension grandit par des questions patientes.|La comprensión crece con preguntas pacientes.|La comprensione cresce con domande pazienti.
Cooperation can reveal what one mind overlooks.|Zusammenarbeit kann zeigen, was ein Einzelner übersieht.|La coopération peut révéler ce qu’un seul esprit néglige.|La cooperación revela lo que una persona pasa por alto.|La cooperazione rivela ciò che una mente trascura.
A persuasive argument is not necessarily a sound one.|Ein überzeugendes Argument ist nicht unbedingt stichhaltig.|Un argument persuasif n’est pas forcément solide.|Un argumento persuasivo no es necesariamente sólido.|Un argomento persuasivo non è necessariamente fondato.
Experience deserves careful interpretation.|Erfahrung verdient sorgfältige Deutung.|L’expérience mérite une interprétation attentive.|La experiencia merece una interpretación cuidadosa.|L’esperienza merita un’interpretazione attenta.
A disagreement need not destroy a friendship.|Uneinigkeit muss eine Freundschaft nicht zerstören.|Un désaccord ne doit pas détruire une amitié.|Un desacuerdo no tiene por qué destruir una amistad.|Un disaccordo non deve distruggere un’amicizia.
Clear definitions can prevent needless disputes.|Klare Begriffe können unnötige Streitigkeiten verhindern.|Des définitions claires évitent des disputes inutiles.|Las definiciones claras evitan disputas innecesarias.|Definizioni chiare evitano controversie inutili.
A good life is worth examining repeatedly.|Ein gutes Leben lohnt wiederholte Betrachtung.|Une vie bonne mérite d’être examinée à nouveau.|Una buena vida merece ser examinada repetidamente.|Una vita buona merita di essere esaminata più volte.
The unknown is an invitation rather than a failure.|Das Unbekannte ist eine Einladung, kein Versagen.|L’inconnu est une invitation plutôt qu’un échec.|Lo desconocido es una invitación, no un fracaso.|L’ignoto è un invito, non un fallimento.
A useful model can still have limits.|Auch ein nützliches Modell kann Grenzen haben.|Un modèle utile peut avoir des limites.|Un modelo útil puede tener límites.|Un modello utile può avere limiti.
An apparent contradiction deserves scrutiny.|Ein scheinbarer Widerspruch verdient Prüfung.|Une contradiction apparente mérite examen.|Una contradicción aparente merece examen.|Una contraddizione apparente merita esame.
Evidence should be considered in context.|Belege sollten im Zusammenhang betrachtet werden.|Les preuves doivent être considérées en contexte.|Las evidencias deben considerarse en contexto.|Le prove vanno considerate nel contesto.
The strongest objection deserves the fairest hearing.|Der stärkste Einwand verdient die fairste Prüfung.|L’objection la plus forte mérite l’examen le plus équitable.|La objeción más fuerte merece el examen más justo.|L’obiezione più forte merita l’esame più equo.
Practical wisdom needs more than memorized rules.|Praktische Weisheit braucht mehr als gelernte Regeln.|La sagesse pratique exige plus que des règles mémorisées.|La sabiduría práctica requiere más que reglas memorizadas.|La saggezza pratica richiede più di regole memorizzate.
Patterns invite explanation, not blind faith.|Muster laden zur Erklärung ein, nicht zum blinden Glauben.|Les motifs invitent à expliquer, non à croire aveuglément.|Los patrones invitan a explicar, no a creer a ciegas.|Gli schemi invitano a spiegare, non a credere ciecamente.
Listening can be as demanding as speaking.|Zuhören kann so anspruchsvoll sein wie Reden.|Écouter peut être aussi exigeant que parler.|Escuchar puede ser tan exigente como hablar.|Ascoltare può essere impegnativo quanto parlare.
A question may be more useful than a swift answer.|Eine Frage kann nützlicher als eine schnelle Antwort sein.|Une question peut être plus utile qu’une réponse rapide.|Una pregunta puede ser más útil que una respuesta rápida.|Una domanda può essere più utile di una risposta rapida.
Our concepts may outgrow their first definitions.|Unsere Begriffe können über ihre ersten Definitionen hinauswachsen.|Nos concepts peuvent dépasser leurs premières définitions.|Nuestros conceptos pueden superar sus primeras definiciones.|I nostri concetti possono superare le prime definizioni.
Reasoning should not become a contest of personal worth.|Denken sollte kein Wettstreit um persönlichen Wert sein.|Le raisonnement ne doit pas devenir un concours de valeur personnelle.|El razonamiento no debe convertirse en una competición de valor personal.|Il ragionamento non deve diventare una gara di valore personale.
Uncertainty can be expressed without abandoning inquiry.|Unsicherheit lässt sich äußern, ohne die Untersuchung aufzugeben.|L’incertitude peut s’exprimer sans abandonner la recherche.|La incertidumbre puede expresarse sin abandonar la investigación.|L’incertezza può esprimersi senza abbandonare la ricerca.""")
dump('content/intellectual_identity.json',{'enabled':True,'origin_dimension':'origin_region','occupation_dimension':'professional_background','interest_dimension':'interest','method_dimension':'discussion_method','specialization_dimension':'specialization','academy_dimension':'academy_affiliation','convictions':[x[0] for x in convictions]})
# Localization overlay; source data is English, all labels and conviction text
# are included in supported locales while personal names remain proper names.
labels=rows("""Origin region|Herkunftsregion|Région d’origine|Región de origen|Regione di origine
Professional background|Beruflicher Hintergrund|Parcours professionnel|Trayectoria profesional|Esperienza professionale
Philosophical interest|Philosophisches Interesse|Intérêt philosophique|Interés filosófico|Interesse filosofico
Preferred discussion method|Bevorzugte Diskussionsmethode|Méthode de discussion préférée|Método de discusión preferido|Metodo di discussione preferito
Intellectual specialization|Intellektuelle Spezialisierung|Spécialisation intellectuelle|Especialización intelectual|Specializzazione intellettuale
Prior academy affiliation|Frühere Akademiezugehörigkeit|Affiliation académique antérieure|Afiliación académica previa|Affiliazione accademica precedente
Intellectual profile|Intellektuelles Profil|Profil intellectuel|Perfil intelectual|Profilo intellettuale
Personal convictions|Persönliche Überzeugungen|Convictions personnelles|Convicciones personales|Convinzioni personali
Character's fictional convictions, not established historical doctrine.|Fiktive Überzeugungen der Figur, keine gesicherte historische Lehre.|Convictions fictives du personnage, non doctrine historique établie.|Convicciones ficticias del personaje, no doctrina histórica establecida.|Convinzioni fittizie del personaggio, non dottrina storica accertata.
Academy relationships|Akademische Beziehungen|Relations académiques|Relaciones académicas|Relazioni accademiche
Mentors|Mentoren|Mentors|Mentores|Mentori
Students|Schüler|Élèves|Estudiantes|Allievi
Published treatises|Veröffentlichte Abhandlungen|Traités publiés|Tratados publicados|Trattati pubblicati
No publications yet.|Noch keine Veröffentlichungen.|Aucune publication pour l’instant.|Aún no hay publicaciones.|Nessuna pubblicazione al momento.
No mentors yet.|Noch keine Mentoren.|Aucun mentor pour l’instant.|Aún no hay mentores.|Nessun mentore al momento.
No students yet.|Noch keine Schüler.|Aucun élève pour l’instant.|Aún no hay estudiantes.|Nessun allievo al momento.
Fictional RPG attributes do not measure actual intelligence or philosophical merit.|Fiktive RPG-Attribute messen weder tatsächliche Intelligenz noch philosophisches Verdienst.|Les attributs fictifs du RPG ne mesurent ni l’intelligence réelle ni la valeur philosophique.|Los atributos ficticios del RPG no miden inteligencia real ni mérito filosófico.|Gli attributi fittizi del GDR non misurano intelligenza reale né merito filosofico.
Current academy assignment|Aktuelle Akademieaufgabe|Affectation actuelle à l’académie|Asignación actual en la academia|Incarico attuale nell’accademia
Not assigned|Nicht zugeteilt|Non affecté|Sin asignación|Non assegnato""")
langs=('en','de','fr','es','it')
out={l:{} for l in langs}
for row in labels+convictions:
 for j,l in enumerate(langs):out[l][row[0]]=row[j]
for _,_,data in dims:
 for row in data:
  for j,l in enumerate(langs):out[l][row[1]]=row[j+1]
dump('.identity-locales.json',out)
