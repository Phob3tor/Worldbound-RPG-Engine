"""Authored multilingual programme, archive and UI labels. Proper fictional
programme titles and seed-selected English title words remain names."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules'/'last_broadcast'/'content'
L=ROOT/'scripts'/'broadcast-production-locales.json'
d=json.loads(L.read_text()); langs=('de','fr','es','it')
def put(key,values):
    for k,v in zip(langs,values):
        if v:d[k][key]=v
def tx(key,de,fr,es,it):put(key,(de,fr,es,it))
def tab(rows):
    for r in rows:tx(*r)
def load(name):return json.loads((OUT/(name+'.json')).read_text())
j=load('expedition_journeys'); p=load('broadcast_production');m=load('discovery_museum')
regions=[
# region, genre, description, setpiece, prop, for four locale groups
('channel_one',[
('Kanal Eins','Nachrichtensendung','Eine Nachrichtensendung stößt auf unmögliche Meldungen, deren Aufnahmen niemand kennt.','einem Nachrichtentisch mit analogen Wetterkarten','eine verlegte Reporterbandspule'),
('Canal Un','Journal télévisé','Un bulletin public découvre des reportages impossibles dont personne ne se souvient du tournage.','un journal avec cartes météorologiques analogiques','une bobine de reportage égarée'),
('Canal Uno','Noticiario','Un informativo descubre noticias imposibles que nadie recuerda haber grabado.','un plató de noticias con mapas meteorológicos analógicos','una bobina de reportaje extraviada'),
('Canale Uno','Telegiornale','Un notiziario scopre servizi impossibili che nessuno ricorda di aver girato.','uno studio con mappe meteorologiche analogiche','una bobina di reportage smarrita')]),
('cartoon_dimension',[
('Zeichentrickdimension','Samstagsabenteuer','Eine handgemalte Welt, in der Gags, erfundene Kulissen und unmögliche Requisiten lebendig werden.','einem hellen handgemalten Zeichentricktal','eine bemalte Animationsfolie ohne Hintergrund'),
('Dimension animée','Aventure du samedi','Un univers peint à la main où les gags, décors et accessoires impossibles prennent vie.','une vallée de dessin animé peinte à la main','une cellulo d’animation privée de décor'),
('Dimensión animada','Aventura del sábado','Un universo pintado a mano donde cobran vida los gags y atrezzos imposibles.','un valle animado pintado a mano','un acetato de animación sin fondo'),
('Dimensione animata','Avventura del sabato','Un universo dipinto a mano dove gag, scenari e oggetti impossibili prendono vita.','una valle animata dipinta a mano','un rodovetro di animazione senza sfondo')]),
('commercial_city',[
('Werbestadt','Werbeprogramm','Ein absurdes Werbeparadies voller erfundener Maskottchen und unmöglicher Haushaltsprodukte.','einer leuchtenden Studioküche','ein Maskottchenkostüm ohne Etikett'),
('Cité commerciale','Vitrine publicitaire','Un paradis publicitaire absurde de mascottes imaginaires et de produits ménagers impossibles.','une cuisine de studio lumineuse','un costume de mascotte sans étiquette'),
('Ciudad comercial','Escaparate publicitario','Un paraíso publicitario absurdo de mascotas inventadas y productos domésticos imposibles.','una cocina de estudio luminosa','un disfraz de mascota sin etiqueta'),
('Città commerciale','Vetrina pubblicitaria','Un paradiso pubblicitario assurdo di mascotte inventate e prodotti domestici impossibili.','una cucina di studio luminosa','un costume da mascotte senza etichetta')]),
('midnight_frequency',[
('Mitternachtsfrequenz','Mitternachtsfilm','Eine atmosphärische Monsterkulisse, in der die Monster besser vorbereitet sind als die menschliche Besetzung.','einer gemalten gotischen Schlosskulisse','eine handgefertigte ausdrucksvolle Monstermaske'),
('Fréquence de minuit','Film de minuit','Des effets pratiques inquiétants où les monstres sont mieux préparés que les acteurs humains.','un château gothique peint','un masque de monstre expressif fait main'),
('Frecuencia de medianoche','Película de medianoche','Una muestra de efectos prácticos en la que los monstruos están mejor preparados que el reparto humano.','un castillo gótico pintado','una máscara de monstruo expresiva hecha a mano'),
('Frequenza di mezzanotte','Film di mezzanotte','Una rassegna di effetti pratici in cui i mostri sono più preparati degli attori umani.','un castello gotico dipinto','una maschera mostruosa espressiva fatta a mano')]),
('action_boulevard',[
('Actionboulevard','Actionpremiere','Eine Neonstadtkulisse mit ambitionierten Actionszenen und erfinderischen Stuntfiguren.','einer stilisierten Neongasse im Studio','eine zusammenklappbare Theaterrequisite'),
('Boulevard de l’action','Première d’action','Un plateau urbain au néon, aux scènes ambitieuses et cascadeurs imaginatifs.','une ruelle stylisée éclairée au néon','un accessoire théâtral pliable'),
('Bulevar de acción','Estreno de acción','Un plató urbano de neón con escenas ambiciosas y especialistas imaginativos.','un callejón estilizado de neón','un atrezo teatral plegable'),
('Viale dell’azione','Prima d’azione','Un set urbano al neon con scene ambiziose e acrobati inventivi.','un vicolo stilizzato al neon','un oggetto teatrale pieghevole')]),
('sports_arena',[
('Sportarena','Sportsendung','Ein Stadion, in dem das Publikum unerwartete Meisterleistungen beklatscht.','einer analogen Hallensportarena','eine übergroße Probenanzeigetafel'),
('Arène sportive','Spéciale sportive','Un stade où la foule applaudit des exploits que personne n’attendait.','une arène sportive couverte analogique','un tableau de score de répétition géant'),
('Arena deportiva','Especial deportivo','Un estadio donde el público aplaude hazañas que nadie esperaba.','una arena cubierta analógica','un marcador gigante de ensayo'),
('Arena sportiva','Speciale sportivo','Uno stadio dove il pubblico applaude imprese che nessuno si aspettava.','un’arena analogica coperta','un tabellone di prova gigante')]),
('melodrama_county',[
('Melodrama-Bezirk','Tagesdrama','Eine Seifenoper-Nachbarschaft, in der jede verschwundene Teetasse zum dramatischen Geheimnis wird.','einem Wohnzimmer in Pastellfarben','ein sentimentales Familienfoto aus einem erfundenen Drehbuch'),
('Comté du mélodrame','Feuilleton de jour','Un quartier de feuilleton où chaque tasse disparue devient un secret bouleversant.','un salon de banlieue aux tons pastel','une photo de famille tirée d’un scénario fictif'),
('Condado del melodrama','Drama diurno','Un vecindario de telenovela donde cada taza perdida se convierte en un secreto devastador.','un salón suburbano en colores pastel','una fotografía familiar de un guion ficticio'),
('Contea del melodramma','Dramma diurno','Un quartiere da soap opera in cui ogni tazza scomparsa diventa un segreto sconvolgente.','un salotto suburbano dai toni pastello','una fotografia di famiglia da un copione inventato')]),
('science_laboratory',[
('Wissenschaftslabor','Forscherstunde','Eine verspielte Dokumentarwerkstatt mit sicheren erfundenen Vorführungen und erstaunlichen Entdeckungen.','einer Retro-Dokumentarkulisse im Labor','ein Modell eines erfundenen Satelliten'),
('Laboratoire scientifique','Heure de la curiosité','Un atelier documentaire ludique avec des expériences imaginaires et des découvertes étonnantes.','un décor de laboratoire documentaire rétro','une maquette de satellite imaginaire'),
('Laboratorio científico','Hora de la curiosidad','Un taller documental lúdico con demostraciones imaginarias y descubrimientos sorprendentes.','un plató retro de laboratorio documental','un modelo de satélite imaginario'),
('Laboratorio scientifico','Ora della curiosità','Un laboratorio documentaristico giocoso con dimostrazioni immaginarie e scoperte notevoli.','un set documentaristico retro di laboratorio','un modello di satellite immaginario')]),
('sunset_frontier',[
('Sonnenuntergangsgrenze','Western-Theater','Eine gemalte Westernstadt mit dramatischen Auftritten, abgetragenen Kostümen und ungewöhnlichen Freundschaften.','einer warm bemalten Westernstraße','ein verwittertes Fahndungsplakat für eine erfundene Rolle'),
('Frontière du couchant','Théâtre de l’Ouest','Une ville de western peinte, aux entrées dramatiques, costumes usés et amitiés improbables.','une rue de western aux couleurs chaudes','une affiche de recherche peinte pour un rôle inventé'),
('Frontera del ocaso','Teatro del oeste','Un pueblo del oeste pintado con entradas dramáticas y amistades improbables.','una calle del oeste de tonos cálidos','un cartel de búsqueda pintado para un papel inventado'),
('Frontiera del tramonto','Teatro del West','Una città western dipinta con entrate drammatiche, costumi usurati e amicizie improbabili.','una strada western dai toni caldi','un manifesto di ricerca dipinto per un ruolo inventato')]),
('music_district',[
('Musikviertel','Neon-Musikshow','Eine leuchtende Musikvideobühne mit erfundenen Künstlern und imaginären Auftritten.','einer analogen Neonbühne','eine leere Kassettenhülle mit Neongeometrie'),
('Quartier musical','Vitrine néon','Une scène de clip lumineuse composée d’artistes fictifs et de performances imaginaires.','une scène de spectacle analogique au néon','une pochette de cassette sans titre aux motifs néon'),
('Distrito musical','Escaparate neón','Un escenario luminoso de videoclips con artistas ficticios y actuaciones imaginarias.','un escenario de neón analógico','una carátula de casete sin título con geometría neón'),
('Distretto musicale','Vetrina al neon','Un palco luminoso per videoclip di artisti immaginari e spettacoli inventati.','un palco analogico al neon','una custodia di cassetta senza titolo con geometrie al neon')]),
('lost_channel',[
('Verlorener Kanal','Archiv-Wiederaufführung','Vergessene Kulissen und unvollständige Episoden werden zu Stars eines surrealen Archivspecials.','einer verlorenen Miniaturkulisse aus widersprüchlichen Formaten','eine anonyme Pilotkassette ohne Abspann'),
('Canal perdu','Retour des archives','Des décors oubliés et épisodes incomplets deviennent les vedettes d’une spéciale d’archives surréaliste.','un décor miniature perdu aux formats incompatibles','une cassette pilote anonyme sans générique'),
('Canal perdido','Renacimiento del archivo','Decorados olvidados y episodios incompletos protagonizan un especial de archivo surrealista.','un plató miniatura perdido de formatos incompatibles','una cinta piloto anónima sin créditos'),
('Canale perduto','Rinascita dell’archivio','Set dimenticati ed episodi incompleti diventano protagonisti di uno speciale surreale d’archivio.','un set in miniatura perduto di formati incompatibili','una cassetta pilota anonima senza titoli')]),
('static_void',[
('Rauschleere','Testsignal','Eine instabile Leere aus abstrakten Farbbalken und lebendigen Signalfragmenten als erfundenes Special.','einer geometrischen Testbildlandschaft','eine durchscheinende unmögliche Testbildplatte'),
('Vide statique','Signal de test','Un vide instable de barres colorées et fragments de transmission vivants, dans une spéciale imaginaire.','un paysage géométrique de mire','un panneau de mire translucide impossible'),
('Vacío estático','Señal de prueba','Un vacío inestable de barras de color y fragmentos vivos de transmisión, en un especial imaginario.','un paisaje geométrico de carta de ajuste','un panel de carta de ajuste translúcido e imposible'),
('Vuoto statico','Segnale di prova','Un vuoto instabile di barre colorate e frammenti di trasmissione viventi in uno speciale immaginario.','un paesaggio geometrico a monoscopio','un pannello impossibile e traslucido a monoscopio')])
]
beats=[
# title, scene description, action label, action prose
[
('Formatbesprechung','Wähle ein klares Konzept für die nächste Sendung.','Das ungewöhnliche Format vorschlagen','Nutze Produktionsmittel, um dem Team die experimentelle Idee zu erläutern.'),
('Réunion de format','Choisissez un concept clair pour la prochaine émission.','Proposer un format inhabituel','Utilisez les ressources de production pour expliquer l’idée expérimentale à l’équipe.'),
('Reunión de formato','Elige una premisa clara para el próximo programa.','Proponer un formato insólito','Usa recursos de producción para explicar la idea experimental al equipo.'),
('Riunione sul formato','Scegli una premessa chiara per il prossimo programma.','Proporre un formato insolito','Utilizza le risorse produttive per spiegare l’idea sperimentale alla squadra.')],
[
('Casting-Rückrufe','Die Darsteller bieten völlig unterschiedliche Interpretationen derselben Rolle an.','Ein Ensemble-Vorsprechen versuchen','Nutze Produktionsmittel, um ein unverwechselbares Ensemble aufzubauen.'),
('Rappels du casting','Les interprètes proposent des lectures radicalement différentes du même rôle.','Organiser une audition collective','Utilisez les ressources pour former une troupe originale et solidaire.'),
('Segunda audición','Los intérpretes ofrecen versiones radicalmente distintas del mismo papel.','Probar una audición conjunta','Usa recursos de producción para formar un reparto original y cooperativo.'),
('Richiami del casting','Gli interpreti offrono letture radicalmente diverse dello stesso ruolo.','Provare un’audizione di gruppo','Utilizza le risorse per creare un gruppo originale e collaborativo.')],
[
('Crewbesprechung','Der Kontrollraum verlangt vor der Produktion eine technische Probe.','Das Produktionssignal testen','Nutze Produktionsmittel für eine kontrollierte Signalprobe.'),
('Briefing technique','La régie demande un essai technique avant la production.','Tester le signal de production','Utilisez les ressources pour vérifier le signal fictif lors d’un essai contrôlé.'),
('Reunión técnica','La sala de control solicita un ensayo técnico antes de la producción.','Probar la señal de producción','Usa recursos para verificar la señal ficticia en un ensayo controlado.'),
('Briefing tecnico','La regia richiede una prova tecnica prima della produzione.','Provare il segnale di produzione','Usa le risorse per verificare il segnale immaginario durante una prova controllata.')],
[
('Kulissenaufbau','Das Studio benötigt das Aussehen und Gefühl des gewählten Programms.','Eine ausdrucksstarke Kulisse bauen','Nutze Requisiten für ein stimmiges zeitgenössisches Set.'),
('Construction du décor','Le studio doit refléter l’atmosphère du programme choisi.','Construire un décor expressif','Utilisez les accessoires pour créer un décor d’époque cohérent.'),
('Construcción del decorado','El estudio debe reflejar el ambiente del programa elegido.','Construir un decorado expresivo','Usa el atrezo para un decorado de época coherente.'),
('Costruzione del set','Lo studio deve riflettere l’atmosfera del programma scelto.','Costruire un set espressivo','Usa gli oggetti di scena per un set d’epoca coerente.')],
[
('Generalprobe','Mehrere Hinweise fehlen auf dem ursprünglichen Probenblatt.','Den Übergang proben','Nutze Produktionsmittel für eine koordinierte Ablaufprobe.'),
('Répétition générale','Plusieurs indications manquent sur la feuille de répétition originale.','Répéter la transition','Organisez une répétition coordonnée des enchaînements.'),
('Ensayo general','Faltan varias indicaciones en la hoja de ensayo original.','Ensayar la transición','Organiza un ensayo coordinado de los tiempos.'),
('Prova generale','Mancano diverse indicazioni sul foglio di prova originale.','Provare il passaggio','Organizza una prova coordinata dei tempi.')],
[
('Aufzeichnung','Eine überraschend bewegende Aufführung steht vor der Aufzeichnung.','Die unverwechselbare Szene aufnehmen','Nutze Produktionsmittel, um einen originellen Auftritt zu bewahren.'),
('Séance d’enregistrement','Une performance étonnamment émouvante va être enregistrée.','Capturer la scène distinctive','Utilisez les ressources pour conserver une performance originale mémorable.'),
('Sesión de grabación','Una actuación sorprendentemente emotiva está a punto de grabarse.','Capturar la escena distintiva','Usa los recursos para conservar una actuación original memorable.'),
('Sessione di registrazione','Una performance sorprendentemente commovente sta per essere registrata.','Registrare la scena caratteristica','Usa le risorse per conservare una performance originale memorabile.')],
[
('Ungeplantes Ereignis','Eine unerklärliche Unterbrechung droht zum Höhepunkt der Sendung zu werden.','Die Unterbrechung zum Höhepunkt machen','Nutze Produktionsmittel, um aus der Unterbrechung eine Szene zu machen.'),
('Incident imprévu','Une interruption inexplicable menace de devenir le meilleur moment de l’émission.','Transformer l’incident en attraction','Transformez l’interruption en scène préparée à l’aide des ressources disponibles.'),
('Incidente imprevisto','Una interrupción inexplicable amenaza con convertirse en el mejor momento del programa.','Convertir el incidente en atractivo','Transforma la interrupción en una escena de guion con los recursos disponibles.'),
('Incidente imprevisto','Un’interruzione inspiegabile rischia di diventare il momento migliore del programma.','Trasformare l’incidente in attrazione','Trasforma l’interruzione in una scena di copione usando le risorse disponibili.')],
[
('Sendezeit','Das Programm ist bereit für seine Ausstrahlung im fiktiven Fernsehuniversum.','Eine gelungene Sendung ausstrahlen','Nutze Produktionsmittel für einen gelungenen Abschluss des Programms.'),
('Créneau de diffusion','Le programme est prêt à être diffusé dans l’univers télévisé imaginaire.','Diffuser une émission soignée','Utilisez les ressources pour conclure le programme de façon satisfaisante.'),
('Horario de emisión','El programa está listo para emitirse en el universo televisivo ficticio.','Emitir un programa pulido','Usa recursos para concluir el programa de forma satisfactoria.'),
('Finestra di trasmissione','Il programma è pronto per essere trasmesso nell’universo televisivo immaginario.','Trasmettere un programma curato','Usa le risorse per concludere il programma in modo soddisfacente.')],
[
('Rezensionsrunde','Das Publikum bespricht die eigene Sendung und ihre seltsamsten Momente.','Die Archivfassung bewerten','Dokumentiere die Produktion und ordne ihre einzigartige Aufnahme dem Archiv zu.'),
('Table ronde critique','Le public discute de l’émission originale et de ses moments les plus étranges.','Évaluer le montage d’archives','Documentez la production et cataloguez les images uniques.'),
('Panel de crítica','El público comenta el programa original y sus momentos más extraños.','Evaluar el montaje de archivo','Documenta la producción y cataloga las imágenes únicas.'),
('Tavola rotonda critica','Il pubblico discute il programma originale e i suoi momenti più strani.','Valutare il montaggio d’archivio','Documenta la produzione e cataloga le riprese uniche.')]
]
contexts=[
 ['Im Mittelpunkt des Konzepts steht {prop}.','Der erste Auftritt spielt in {set}.','Das fiktive Signal muss das charakteristische Aussehen von {set} bewahren.','Die künstlerische Leitung wählt {prop} als Mittelpunkt.','Die Besetzung probt mit {prop}.','Die geplante Kameraeinstellung zeigt {set}.','Unerwartet erscheint {prop} in der falschen Einstellung.','Das charakteristische Sendebild zeigt {set}.','Die Runde diskutiert die ungewöhnliche Bedeutung von {prop}.'],
 ['Le concept met au centre {prop}.','La scène d’ouverture se déroule dans {set}.','Le signal imaginaire doit préserver l’aspect caractéristique de {set}.','La direction artistique choisit comme élément central {prop}.','La troupe répète avec {prop}.','Un cadrage étudié révèle {set}.','De façon imprévue, le mauvais plan contient {prop}.','L’image distinctive du programme montre {set}.','Le jury débat du rôle inhabituel de {prop}.'],
 ['El concepto gira en torno a {prop}.','La actuación inicial tiene lugar en {set}.','La señal imaginaria debe preservar el aspecto característico de {set}.','La dirección artística elige como elemento central {prop}.','El reparto ensaya con {prop}.','Un encuadre estudiado muestra {set}.','De forma inesperada, aparece en la toma equivocada {prop}.','La imagen distintiva del programa muestra {set}.','El panel debate la importancia insólita de {prop}.'],
 ['Il concetto ruota attorno a {prop}.','La performance iniziale si svolge in {set}.','Il segnale immaginario deve preservare l’aspetto caratteristico di {set}.','La direzione artistica sceglie come elemento centrale {prop}.','Il cast prova con {prop}.','Un’inquadratura studiata rivela {set}.','Inaspettatamente, l’inquadratura sbagliata contiene {prop}.','L’immagine distintiva del programma mostra {set}.','La giuria discute il ruolo insolito di {prop}.']
]
lookup=dict(regions)
for idx,r in enumerate(j['regions']):
    loc=lookup[r['id']];g=p['genres'][idx]
    put(r['name'],[x[0] for x in loc]);put(g['name'],[x[1] for x in loc]);put(r['description'],[x[2] for x in loc])
    for si,e in enumerate(x for x in j['events'] if x['regions']==[r['id']]):
        outname=[];desc=[];act=[];prose=[];disc=[]
        for i,k in enumerate(langs):
            rn,gn,rd,sets,prop=loc[i];t,b,a,v=beats[si][i]
            outname.append(rn+' — '+t);desc.append(b+' '+contexts[i][si].format(set=sets,prop=prop));act.append(a);prose.append(v)
            disc.append(outname[-1]+[' dokumentiert',' enregistré',' registrado',' registrato'][i])
        put(e['name'],outname);put(e['description'],desc);put(e['choices'][0]['name'],act);put(e['choices'][0]['description'],prose);put(e['choices'][0]['success']['discovery']['label'],disc)
# All shared visible production labels.
tab([
('Film stock','Filmmaterial','Pellicule','Material de película','Pellicola'),
('Tape reels','Bandspulen','Bobines de bande','Bobinas de cinta','Bobine di nastro'),
('Stage props','Requisiten','Accessoires de scène','Atrezo','Oggetti di scena'),
('Studio energy','Studioenergie','Énergie du studio','Energía del estudio','Energia dello studio'),
('Signal reserve','Signalreserve','Réserve de signal','Reserva de señal','Riserva di segnale'),
('Editing time','Schnittzeit','Temps de montage','Tiempo de edición','Tempo di montaggio'),
('Genre development','Genreentwicklung','Développement du genre','Desarrollo del género','Sviluppo del genere'),
('Casting','Besetzung','Distribution','Reparto','Casting'),
('Technical assignments','Technische Zuweisung','Affectations techniques','Asignación técnica','Assegnazione tecnica'),
('Studio setup','Studioaufbau','Installation du studio','Preparación del estudio','Allestimento dello studio'),
('Preparation','Vorbereitung','Préparation','Preparación','Preparazione'),
('Recording','Aufzeichnung','Enregistrement','Grabación','Registrazione'),
('Unexpected events','Unerwartete Ereignisse','Événements imprévus','Sucesos imprevistos','Eventi inattesi'),
('Airing','Ausstrahlung','Diffusion','Emisión','Trasmissione'),
('Evaluation','Auswertung','Évaluation','Evaluación','Valutazione'),
('Action Fans','Actionfans','Amateurs d’action','Aficionados a la acción','Appassionati d’azione'),
('Horror Enthusiasts','Horrorbegeisterte','Amateurs d’horreur','Aficionados al terror','Appassionati di horror'),
('Cartoon Fans','Cartoonfans','Amateurs de dessins animés','Fans de animación','Appassionati di cartoni'),
('Documentary Viewers','Dokumentarzuschauer','Amateurs de documentaires','Espectadores de documentales','Spettatori di documentari'),
('Sports Audience','Sportpublikum','Public sportif','Público deportivo','Pubblico sportivo'),
('Comedy Audience','Comedy-Publikum','Public de comédie','Público de comedia','Pubblico di commedia'),
('Late-Night Viewers','Nachtprogramm-Publikum','Téléspectateurs de nuit','Espectadores nocturnos','Spettatori notturni'),
('Commercial Enthusiasts','Werbefans','Amateurs de publicité','Aficionados a la publicidad','Appassionati di pubblicità'),
('Morning Broadcast','Morgensendung','Diffusion matinale','Emisión matinal','Trasmissione mattutina'),
('Daytime Programming','Tagesprogramm','Programmation de jour','Programación diurna','Programmazione diurna'),
('Afternoon Cartoons','Nachmittags-Cartoons','Dessins animés de l’après-midi','Dibujos de la tarde','Cartoni del pomeriggio'),
('Evening News','Abendnachrichten','Journal du soir','Noticias de la tarde','Telegiornale serale'),
('Prime Time','Hauptsendezeit','Grande écoute','Horario estelar','Prima serata'),
('Late-Night Programming','Spätprogramm','Programmation tardive','Programación nocturna','Programmazione notturna'),
('Midnight Horror','Mitternachtshorror','Horreur de minuit','Terror de medianoche','Horror di mezzanotte'),
('Overnight Test Signal','Nächtliches Testsignal','Mire nocturne','Señal de prueba nocturna','Segnale di prova notturno'),
('Original fictional television','Erfundene Originalsendung','Télévision originale fictive','Televisión original ficticia','Televisione originale immaginaria'),
('Analogue signal','Analoges Signal','Signal analogique','Señal analógica','Segnale analogico'),
('Specialist contribution','Fachbeitrag','Contribution spécialisée','Aporte especializado','Contributo specialistico'),
('Invite a genre or technical specialist to improve the segment.','Lade einen Genre- oder Technikexperten ein, diesen Abschnitt zu verbessern.','Invitez un spécialiste du genre ou de la technique à améliorer le segment.','Invita a un especialista del género o de la técnica para mejorar el segmento.','Invita uno specialista del genere o della tecnica a migliorare il segmento.'),
('Improvise a modest scene','Eine bescheidene Szene improvisieren','Improviser une scène modeste','Improvisar una escena modesta','Improvvisare una scena modesta'),
('Accept modest immediate progress while preserving supplies.','Akzeptiere geringere Fortschritte und schone Vorräte.','Acceptez un progrès modeste en préservant les réserves.','Acepta un avance modesto conservando los suministros.','Accetta progressi modesti conservando le risorse.'),
('Keep the programme simple','Das Programm einfach halten','Simplifier le programme','Mantener el programa sencillo','Mantenere semplice il programma'),
('Use a reliable basic scene without extra resources.','Nutze eine zuverlässige einfache Szene ohne zusätzliche Mittel.','Utilisez une scène simple et fiable sans ressources supplémentaires.','Usa una escena sencilla y fiable sin recursos adicionales.','Usa una scena semplice e affidabile senza risorse aggiuntive.'),
('Episode Library','Episodenbibliothek','Bibliothèque d’épisodes','Biblioteca de episodios','Biblioteca di episodi'),
('Production Archive','Produktionsarchiv','Archives de production','Archivo de producción','Archivio di produzione'),
('Commercial Records','Werbearchiv','Archives publicitaires','Archivo publicitario','Archivio pubblicitario'),
('Documentary Records','Dokumentararchiv','Archives documentaires','Archivo documental','Archivio documentaristico'),
('Lost Signals','Verlorene Signale','Signaux perdus','Señales perdidas','Segnali perduti'),
('VHS Cassette','VHS-Kassette','Cassette VHS','Casete VHS','Videocassetta VHS'),
('Lost Episode','Verlorene Episode','Épisode perdu','Episodio perdido','Episodio perduto'),
('Pilot Episode','Pilotfolge','Épisode pilote','Episodio piloto','Episodio pilota'),
('Archive Footage','Archivaufnahme','Images d’archives','Metraje de archivo','Filmato d’archivio'),
('Commercial','Werbespot','Spot publicitaire','Anuncio','Spot pubblicitario'),
('Television Documentary','Fernsehdokumentation','Documentaire télévisé','Documental televisivo','Documentario televisivo'),
('Broadcast Recording','Sendemitschnitt','Enregistrement d’émission','Grabación de emisión','Registrazione televisiva'),
('Test Pattern','Testbild','Mire','Carta de ajuste','Monoscopio'),
('Interview','Interview','Entretien','Entrevista','Intervista'),
('Special Production','Sonderproduktion','Production spéciale','Producción especial','Produzione speciale'),
('Unplayable','Nicht abspielbar','Illisible','Irreproducible','Illeggibile'),
('Heavily Degraded','Stark beschädigt','Très dégradé','Muy degradado','Molto degradato'),
('Damaged','Beschädigt','Endommagé','Dañado','Danneggiato'),
('Watchable','Abspielbar','Visionnable','Visualizable','Visionabile'),
('Well Preserved','Gut erhalten','Bien conservé','Bien conservado','Ben conservato'),
('Pristine','Makellos','Impeccable','Impecable','Impeccabile'),
('Original recording','Originalaufnahme','Enregistrement original','Grabación original','Registrazione originale'),
('Lost programme clue','Hinweis auf eine verschollene Sendung','Indice d’émission perdue','Pista de programa perdido','Indizio di programma perduto'),
('Signal echo','Signalecho','Écho de signal','Eco de señal','Eco di segnale'),
('Studio memento','Studio-Andenken','Souvenir du studio','Recuerdo del estudio','Ricordo dello studio'),
('Continuity record','Kontinuitätsaufnahme','Archive de continuité','Registro de continuidad','Registrazione di continuità'),
('analog tape','Analogband','bande analogique','cinta analógica','nastro analogico'),
('magnetic cassette','Magnetkassette','cassette magnétique','casete magnético','cassetta magnetica'),
('archival recording','Archivaufnahme','enregistrement d’archives','grabación de archivo','registrazione d’archivio'),
('Television Productions','Fernsehproduktionen','Productions télévisées','Producciones televisivas','Produzioni televisive'),
('VHS Archive','VHS-Archiv','Archives VHS','Archivo VHS','Archivio VHS'),
('Production Journal','Produktionschronik','Journal des productions','Diario de producción','Diario di produzione'),
('Programme plan','Programmplan','Grille de programmes','Parrilla de programación','Palinsesto'),
('Studio','Studio','Studio','Estudio','Studio'),
('Programme slot','Sendeplatz','Créneau de diffusion','Franja de emisión','Fascia di trasmissione'),
('Technical crew','Technische Mitarbeiter','Équipe technique','Equipo técnico','Squadra tecnica'),
('Performers','Darsteller','Interprètes','Intérpretes','Interpreti'),
('Start production','Produktion starten','Lancer la production','Iniciar producción','Avviare la produzione'),
('Resume production','Produktion fortsetzen','Reprendre la production','Reanudar producción','Riprendere la produzione'),
('Production completed','Produktion abgeschlossen','Production terminée','Producción completada','Produzione completata'),
('Audience Appeal','Publikumswirkung','Attrait du public','Atractivo para el público','Richiamo sul pubblico'),
('Technical Quality','Technische Qualität','Qualité technique','Calidad técnica','Qualità tecnica'),
('Genre Authenticity','Genreauthentizität','Fidélité au genre','Autenticidad del género','Autenticità del genere'),
('Entertainment Value','Unterhaltungswert','Valeur divertissante','Valor de entretenimiento','Valore di intrattenimento'),
('Originality','Originalität','Originalité','Originalidad','Originalità'),
('Signal Stability','Signalstabilität','Stabilité du signal','Estabilidad de señal','Stabilità del segnale'),
('Fictional broadcast slots never depend on the real clock.','Fiktive Sendeplätze hängen nie von der realen Uhrzeit ab.','Les créneaux fictifs ne dépendent jamais de l’heure réelle.','Las franjas ficticias nunca dependen del reloj real.','Le fasce immaginarie non dipendono mai dall’orario reale.'),
('Save production preset','Produktionsvorlage speichern','Enregistrer le préréglage','Guardar preajuste de producción','Salvare la preimpostazione'),
('No production scheduled','Keine Produktion geplant','Aucune production programmée','Ninguna producción programada','Nessuna produzione programmata'),
('Build studio first','Zuerst das Studio bauen','Construisez d’abord le studio','Construye primero el estudio','Costruisci prima lo studio'),
('Archive recording','Archivaufnahme','Enregistrement d’archives','Grabación de archivo','Registrazione d’archivio'),
('Unidentified recording','Nicht identifizierte Aufnahme','Enregistrement non identifié','Grabación sin identificar','Registrazione non identificata'),
('Production year','Produktionsjahr','Année de production','Año de producción','Anno di produzione'),
('Recovered programme','Wiedergefundenes Programm','Émission retrouvée','Programa recuperado','Programma recuperato'),
('Music or video is never produced.','Es wird niemals tatsächlich Musik oder Video produziert.','Aucune musique ni vidéo réelle n’est produite.','Nunca se produce música ni vídeo real.','Non vengono mai prodotti musica o video reali.'),
('Complete productions to recover original fictional recordings.','Schließe Produktionen ab, um originale fiktive Aufnahmen zu finden.','Terminez des productions pour retrouver des enregistrements fictifs originaux.','Completa producciones para recuperar grabaciones ficticias originales.','Completa le produzioni per recuperare registrazioni immaginarie originali.'),
('Choose one or more cast members; mark technical crew separately.','Wähle einen oder mehrere Darsteller; kennzeichne technische Mitarbeiter separat.','Choisissez un ou plusieurs interprètes et indiquez séparément les techniciens.','Elige uno o más intérpretes y marca por separado al equipo técnico.','Scegli uno o più interpreti e contrassegna a parte i tecnici.'),
('Programme rating','Programmwertung','Évaluation de l’émission','Valoración del programa','Valutazione del programma'),
('Return to programme plan','Zurück zum Programmplan','Retour à la grille','Volver a la parrilla','Torna al palinsesto'),
('Production materials','Produktionsmittel','Moyens de production','Recursos de producción','Materiali di produzione'),
('Production objectives','Produktionsziele','Objectifs de production','Objetivos de producción','Obiettivi di produzione'),
('Audience profile','Publikumsprofil','Profil du public','Perfil de audiencia','Profilo del pubblico'),
('Live production','Laufende Produktion','Production en cours','Producción en curso','Produzione in corso'),
('Production history','Produktionsgeschichte','Historique de production','Historial de producción','Cronologia di produzione'),
('Production archive','Produktionsarchiv','Archives de production','Archivo de producción','Archivio di produzione'),
('Activate programme preset','Programmvorlage aktivieren','Activer un préréglage','Activar preajuste','Attivare preimpostazione'),
('Complete prerequisite productions first','Schließe zuerst vorausgesetzte Produktionen ab','Terminez d’abord les productions requises','Completa primero las producciones requeridas','Completa prima le produzioni richieste'),
('No progression rewards. The archive is preserved.','Keine Fortschrittsbelohnung. Das Archiv bleibt erhalten.','Aucune récompense de progression. Les archives sont préservées.','Sin recompensas de progreso. Se conserva el archivo.','Nessun premio di progresso. L’archivio è preservato.'),
('An unexpected cult classic.','Ein unerwarteter Kultklassiker.','Un classique culte inattendu.','Un clásico de culto inesperado.','Un classico di culto inatteso.'),
('Viewers request another episode.','Die Zuschauer wünschen eine weitere Folge.','Les spectateurs réclament un autre épisode.','Los espectadores piden otro episodio.','Gli spettatori chiedono un altro episodio.'),
('A charming production, with a few technical difficulties.','Eine charmante Produktion mit einigen technischen Schwierigkeiten.','Une production charmante malgré quelques difficultés techniques.','Una producción encantadora con algunas dificultades técnicas.','Una produzione affascinante con qualche difficoltà tecnica.'),
('The test signal was more entertaining.','Das Testsignal war unterhaltsamer.','La mire était plus divertissante.','La carta de ajuste era más entretenida.','Il monoscopio era più divertente.'),
('All recorded programmes and covers are fictional. No actual films, music, television episodes or advertisements are stored.','Alle gespeicherten Programme und Cover sind fiktiv. Es werden keine echten Filme, Musikstücke, Fernsehsendungen oder Werbespots gespeichert.','Toutes les émissions enregistrées et leurs pochettes sont fictives. Aucun film, musique, épisode ou publicité réel n’est stocké.','Todos los programas grabados y sus carátulas son ficticios. No se almacenan películas, música, episodios ni anuncios reales.','Tutti i programmi registrati e le copertine sono immaginari. Non si conservano film, musica, episodi o pubblicità reali.'),
('Archive collections','Archivsammlungen','Collections d’archives','Colecciones de archivo','Raccolte d’archivio'),
('Archive recordings','Archivaufnahmen','Enregistrements d’archives','Grabaciones de archivo','Registrazioni d’archivio'),
('Recovery date','Funddatum','Date de récupération','Fecha de recuperación','Data di recupero'),
('An original recording whose programme facts become accessible through restoration and research.','Eine Originalaufnahme, deren Programmdetails durch Restaurierung und Forschung erschlossen werden.','Un enregistrement original dont les détails deviennent accessibles par la restauration et la recherche.','Una grabación original cuyos detalles se descubren mediante restauración e investigación.','Una registrazione originale i cui dettagli emergono con il restauro e la ricerca.'),
('Test pattern reconstruction','Testbildrekonstruktion','Reconstruction de la mire','Reconstrucción de la carta de ajuste','Ricostruzione del monoscopio'),
('Match the three original test-pattern symbols to the fictional signal clues.','Ordne die drei originellen Testbildsymbole den erfundenen Signalhinweisen zu.','Associez les trois symboles de mire aux indices du signal fictif.','Relaciona los tres símbolos de prueba con las pistas de la señal ficticia.','Abbina i tre simboli del monoscopio agli indizi del segnale immaginario.'),
('Check test pattern','Testbild prüfen','Vérifier la mire','Comprobar carta de ajuste','Verificare il monoscopio'),
('Test pattern reconstructed','Testbild rekonstruiert','Mire reconstruite','Carta de ajuste reconstruida','Monoscopio ricostruito'),
('Fully research and restore recordings to unlock additional programme formats.','Erforsche und restauriere Aufnahmen vollständig, um weitere Programmformate freizuschalten.','Étudiez et restaurez les enregistrements pour débloquer d’autres formats.','Investiga y restaura por completo las grabaciones para desbloquear otros formatos.','Studia e restaura completamente le registrazioni per sbloccare altri formati.'),
('An original fictional recording was recovered.','Eine originelle fiktive Aufnahme wurde geborgen.','Un enregistrement fictif original a été récupéré.','Se recuperó una grabación ficticia original.','È stata recuperata una registrazione immaginaria originale.'),
('Recording research completed.','Aufnahmeforschung abgeschlossen.','Étude de l’enregistrement terminée.','Investigación de la grabación completada.','Ricerca sulla registrazione completata.'),
('Recording restoration completed.','Restaurierung der Aufnahme abgeschlossen.','Restauration de l’enregistrement terminée.','Restauración de la grabación completada.','Restauro della registrazione completato.'),
('Build this television studio before beginning this production','Baue dieses Fernsehstudio, bevor du diese Produktion beginnst','Construisez ce studio avant de lancer cette production','Construye este estudio antes de iniciar la producción','Costruisci questo studio prima di iniziare la produzione'),
('Production system unavailable','Produktionssystem nicht verfügbar','Système de production indisponible','Sistema de producción no disponible','Sistema di produzione non disponibile'),
('assign a distinct technical crew and leave at least one performer','Weise unterschiedliche Techniker zu und lasse mindestens einen Darsteller übrig','Affectez des techniciens distincts et gardez au moins un interprète','Asigna técnicos distintos y conserva al menos un intérprete','Assegna tecnici distinti e mantieni almeno un interprete'),
('Archive capacity reached; discovery documented in history','Archivkapazität erreicht; Fund in Chronik dokumentiert','Capacité des archives atteinte ; découverte consignée','Capacidad del archivo agotada; hallazgo documentado','Capacità d’archivio raggiunta; scoperta documentata'),
])
tx('Source programme','Ursprüngliche Sendung','Émission source','Programa de origen','Programma di origine')
tx('Alternatively, fully research and restore a recording from','Alternativ erforsche und restauriere eine Aufnahme vollständig aus','Ou bien étudiez et restaurez entièrement un enregistrement de','O investiga y restaura por completo una grabación de','In alternativa studia e restaura completamente una registrazione di')
tab([
('Cancel this production without rewards?','Diese Produktion ohne Belohnung abbrechen?','Annuler cette production sans récompense ?','¿Cancelar esta producción sin recompensas?','Annullare questa produzione senza premi?'),
('Production progress','Produktionsfortschritt','Avancement de la production','Progreso de producción','Avanzamento della produzione'),
('Production insight','Produktionserkenntnisse','Idées de production','Perspectiva de producción','Elementi di produzione'),
('Crew fatigue','Ermüdung der Besetzung','Fatigue de l’équipe','Fatiga del equipo','Fatica dell’equipaggio'),
('Cancel production','Produktion abbrechen','Annuler la production','Cancelar producción','Annullare la produzione'),
('Recommend production materials','Produktionsmittel empfehlen','Recommander les moyens de production','Recomendar recursos de producción','Consigliare i materiali di produzione'),
('Run automated production','Produktion automatisieren','Automatiser la production','Automatizar producción','Automatizzare la produzione'),
('Programme preset name','Name der Programmvorlage','Nom du préréglage d’émission','Nombre del preajuste de programa','Nome della preimpostazione'),
('Remove older production reports? First completions and the latest 100 remain.','Ältere Produktionsberichte entfernen? Ersterfolge und die neuesten 100 bleiben erhalten.','Supprimer les anciens rapports ? Les premières réussites et les 100 derniers restent.','¿Eliminar informes antiguos? Se conservan las primeras producciones y las 100 más recientes.','Eliminare i rapporti precedenti? Restano i primi completamenti e gli ultimi 100.'),
('Prune older production reports','Ältere Produktionsberichte entfernen','Supprimer les anciens rapports','Eliminar informes antiguos','Eliminare i rapporti precedenti')
])
# The generic choice text from authoring is translated with full per-stage detail.
L.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print({k:len(v) for k,v in d.items()})
