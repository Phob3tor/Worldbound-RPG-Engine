#!/usr/bin/env python3
"""Identity-specific localization overlay, without rewriting simulation data."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'modules/neon_divide/content';L=json.loads((R/'scripts/neon-identity-locales.json').read_text());LANGS=['de','fr','es','it']
def add(en,vals):
 L['en'][en]=en
 for l,v in zip(LANGS,vals):L[l][en]=v
rows='''Marktbewohner|Résident du marché|Residente del mercado|Residente del mercato
Hochhausbewohner|Résident des tours|Residente de torres|Residente delle torri
Transitbewohner|Résident du transit|Residente de tránsito|Residente del transito
Gartenbewohner|Résident du jardin|Residente del jardín|Residente del giardino
Werkstattbewohner|Résident de l’atelier|Residente del taller|Residente dell’officina
Randbezirksbewohner|Résident périphérique|Residente periférico|Residente periferico
Schläfennaht|Joint temporal|Junta temporal|Giunto temporale
Optischer Akzent|Accent optique|Acento óptico|Accento ottico
Handgelenkeinlage|Insert de poignet|Inserto de muñeca|Inserto al polso
Ohrschnittstelle|Interface auriculaire|Interfaz auricular|Interfaccia auricolare
Nackenplatte|Plaque cervicale|Placa cervical|Piastra cervicale
Handakzent|Accent manuel|Acento de mano|Accento della mano
Armmodul|Module de bras|Módulo de brazo|Modulo del braccio
Beinmodul|Module de jambe|Módulo de pierna|Modulo della gamba
Rumpfsegment|Segment du torse|Segmento del torso|Segmento del torso
Optikgruppe|Groupe oculaire|Grupo ocular|Gruppo oculare
Rückenrahmen|Armature dorsale|Armazón dorsal|Telaio dorsale
Schulterrahmen|Armature d’épaule|Marco del hombro|Telaio della spalla
Keramikhülle|Coque en céramique|Carcasa cerámica|Involucro ceramico
Legierungsrahmen|Châssis d’alliage|Chasis de aleación|Telaio in lega
Weichhüllen-Konversion|Conversion souple|Conversión flexible|Conversione flessibile
Industriekonversion|Conversion industrielle|Conversión industrial|Conversione industriale
Menschliches Antlitz|Visage humain|Rostro humano|Viso umano
Gelenkkonversion|Conversion articulée|Conversión articulada|Conversione articolata
Porzellanandroid|Androïde de porcelaine|Androide de porcelana|Androide di porcellana
Legierungsandroid|Androïde d’alliage|Androide de aleación|Androide in lega
Polymerandroid|Androïde polymère|Androide polímero|Androide polimerico
Ausdrucksvoller Android|Androïde expressif|Androide expresivo|Androide espressivo
Kriechandroid|Androïde rampant|Androide reptante|Androide strisciante
Ringandroid|Androïde annulaire|Androide anular|Androide anulare
Faserorganismus|Organisme fibreux|Organismo fibroso|Organismo fibroso
Silikatorganismus|Organisme silicaté|Organismo de silicato|Organismo di silicato
Gelorganismus|Organisme gélatineux|Organismo gelatinoso|Organismo gelatinoso
Korallenorganismus|Organisme corallien|Organismo coralino|Organismo corallino
Myzelorganismus|Organisme mycélien|Organismo micelial|Organismo miceliale
Chitinorganismus|Organisme chitineux|Organismo quitinoso|Organismo chitinoso
Pigmentanpassung|Adaptation pigmentaire|Adaptación pigmentaria|Adattamento pigmentario
Hautanpassung|Adaptation dermique|Adaptación dérmica|Adattamento dermico
Augenanpassung|Adaptation oculaire|Adaptación ocular|Adattamento oculare
Faseranpassung|Adaptation des fibres|Adaptación de fibras|Adattamento delle fibre
Wärmeanpassung|Adaptation thermique|Adaptación térmica|Adattamento termico
Sinnesanpassung|Adaptation sensorielle|Adaptación sensorial|Adattamento sensoriale
Erste Generation|Première génération|Primera generación|Prima generazione
Gemeinschaftsklon|Clone communautaire|Clon comunitario|Clone comunitario
Unabhängiger Klon|Clone indépendant|Clon independiente|Clone indipendente
Laborabsolvent|Diplômé du laboratoire|Graduado de laboratorio|Diplomato di laboratorio
Gartenklon|Clone du jardin|Clon del jardín|Clone del giardino
Nomadenklon|Clone nomade|Clon nómada|Clone nomade
Erinnerungsgefäß|Réceptacle de mémoire|Recipiente de memoria|Ricettacolo di memoria
Glasgefäß|Réceptacle de verre|Recipiente de vidrio|Ricettacolo di vetro
Gelenkgefäß|Réceptacle articulé|Recipiente articulado|Ricettacolo articolato
Kompaktgefäß|Réceptacle compact|Recipiente compacto|Ricettacolo compatto
Schwebendes Gefäß|Réceptacle flottant|Recipiente flotante|Ricettacolo fluttuante
Facettengefäß|Réceptacle facetté|Recipiente facetado|Ricettacolo sfaccettato
Lichtknoten|Nœud lumineux|Nudo luminoso|Nodo luminoso
Pixelschwarm|Essaim de pixels|Enjambre de píxeles|Sciame di pixel
Prismensignal|Signal prismatique|Señal prismática|Segnale prismatico
Wellenentität|Entité ondulatoire|Entidad ondulatoria|Entità ondulatoria
Halogruppe|Groupe de halos|Grupo de halos|Gruppo di aloni
Erinnerungsgitter|Treillis de mémoire|Retícula de memoria|Reticolo di memoria
Projizierte Gestalt|Figure projetée|Figura proyectada|Figura proiettata
Bandprojektion|Projection en rubans|Proyección de cintas|Proiezione a nastri
Kinetisches Prisma|Prisme cinétique|Prisma cinético|Prisma cinetico
Lichtblüte|Floraison lumineuse|Flor de luz|Fioritura luminosa
Echogestalt|Forme d’écho|Forma de eco|Forma d’eco
Kugelprojektion|Projection sphérique|Proyección esférica|Proiezione sferica
Nutzkrabbler|Robot utilitaire rampant|Robot utilitario de orugas|Robot utilitario cingolato
Schwebebegleiter|Compagnon flottant|Compañero flotante|Compagno fluttuante
Gelenkläufer|Marcheur articulé|Caminante articulado|Camminatore articolato
Sensorturm|Tour de capteurs|Torre sensorial|Torre sensoriale
Ringrahmen|Châssis annulaire|Marco anular|Telaio anulare
Serviceplattform|Plateforme de service|Plataforma de servicio|Piattaforma di servizio'''.splitlines()
profiles=json.loads((P/'species.json').read_text());subs=[x for p in profiles.values() for x in p['subtypes']];assert len(rows)==len(subs)
for v,translations in zip(subs,rows):
 a=translations.split('|');add(v['name'],a);add(v['forms'][0]['value'],[n+' — '+tail for n,tail in zip(a,['Ursprungskörper','corps originel','cuerpo original','corpo originario'])])
for en,vals in zip([p['description'] for p in profiles.values()],'''Natürlicher erwachsener Mensch ohne sichtbare Cyberware oder elektronische Merkmale.|Anatomie humaine adulte naturelle, sans cyberimplants visibles ni marques électroniques.|Humano adulto natural sin implantes visibles ni marcas electrónicas.|Anatomia umana adulta naturale senza cyberimpianti o segni elettronici visibili.
Überwiegend organisch mit genau einem kleinen ursprünglichen technologischen Merkmal.|Corps surtout organique avec un seul petit accent technologique d’origine.|Cuerpo principalmente orgánico con un único pequeño detalle tecnológico original.|Corpo prevalentemente organico con un solo piccolo dettaglio tecnologico originale.
Teilorganischer Erwachsener mit ausgewählter mechanischer Struktur, kein vollständiger Roboter.|Adulte partiellement organique avec structure mécanique choisie, pas un robot intégral.|Adulto parcialmente orgánico con estructura mecánica seleccionada, no robot completo.|Adulto parzialmente organico con struttura meccanica scelta, non un robot completo.
Überwiegend künstlicher Körper mit früher menschlichem Bewusstsein; nur definierte menschliche Merkmale.|Corps principalement artificiel abritant une ancienne conscience humaine, aux traits spécifiés.|Cuerpo principalmente artificial que alberga una conciencia antes humana; solo rasgos definidos.|Corpo principalmente artificiale con coscienza già umana; solo tratti definiti.
Vollständig künstliches Individuum mit eigener Konstruktion, nicht organische Haut.|Individu entièrement artificiel à construction distincte, sans tissu organique.|Individuo totalmente artificial con construcción propia, sin tejido orgánico.|Individuo interamente artificiale con costruzione propria, senza tessuto organico.
Künstlich erschaffener Organismus mit erkennbaren lebenden Strukturen und nichtmetallischem Aufbau.|Organisme créé artificiellement avec tissus vivants distincts et structure non métallique.|Organismo creado artificialmente con tejidos vivos y estructura no metálica.|Organismo creato artificialmente con tessuti viventi e struttura non metallica.
Organischer Mensch mit definierten biologischen Anpassungen, keine mechanischen Implantate.|Humain organique aux adaptations biologiques définies, sans implants mécaniques.|Humano orgánico con adaptaciones biológicas definidas, sin implantes mecánicos.|Umano organico con adattamenti biologici definiti, senza impianti meccanici.
Eigenständiger natürlicher organischer Erwachsener mit individuellen Merkmalen, keine Implantate.|Adulte organique indépendant aux traits uniques, sans implants.|Adulto orgánico independiente con rasgos únicos, sin implantes.|Adulto organico indipendente dai tratti unici, senza impianti.
Früher verkörpertes Bewusstsein in einer ausgewählten künstlichen Hülle.|Conscience auparavant incarnée dans une coque artificielle choisie.|Conciencia antes encarnada en una carcasa artificial elegida.|Coscienza precedentemente incarnata in un involucro artificiale scelto.
Fiktives digitales Bewusstsein als nichtmenschliches abstraktes Lichtsignal.|Conscience numérique fictive sous forme de signal lumineux abstrait non humain.|Conciencia digital ficticia como señal luminosa abstracta no humana.|Coscienza digitale immaginaria come segnale luminoso astratto non umano.
Nichtphysische holografische Projektion aus durchscheinenden Lichtflächen.|Projection holographique immatérielle de plans lumineux translucides.|Proyección holográfica inmaterial de planos de luz translúcidos.|Proiezione olografica immateriale di piani luminosi traslucidi.
Eigenständige intelligente nichtmenschliche Maschine mit sichtbarer künstlicher Konstruktion.|Machine intelligente autonome non humaine à construction artificielle visible.|Máquina inteligente autónoma no humana con construcción artificial visible.|Macchina intelligente autonoma non umana con costruzione artificiale visibile.'''.splitlines()):add(en,vals.split('|'))
# Complete faction descriptions.
factions=json.loads((P/'factions.json').read_text())['reputation_factions'];rows='''Forschung, Ressourcen und Unternehmenseinfluss.|Recherche, ressources et influence corporative.|Investigación, recursos e influencia empresarial.|Ricerca, risorse e influenza aziendale.
Flexible Taktiken und improvisierte Zukunftstechnik.|Tactiques flexibles et technologie fictive improvisée.|Tácticas flexibles y tecnología ficticia improvisada.|Tattiche flessibili e tecnologia immaginaria improvvisata.
Fiktive Signalkunst und digitale Widerstandskraft.|Art fictif du signal et résilience numérique.|Arte ficticio de señales y resiliencia digital.|Arte immaginaria dei segnali e resilienza digitale.
Künstliche Körper und mechanische Widerstandskraft.|Corps artificiels et résilience mécanique.|Cuerpos artificiales y resistencia mecánica.|Corpi artificiali e resilienza meccanica.
Organische Unabhängigkeit und biologische Anpassung.|Indépendance organique et adaptation biologique.|Independencia orgánica y adaptación biológica.|Indipendenza organica e adattamento biologico.
Künstliches Leben, Fürsorge und Koordination.|Vie artificielle, entraide et coordination.|Vida artificial, cuidado mutuo y coordinación.|Vita artificiale, cura reciproca e coordinamento.
Ungewöhnliche experimentelle fiktive Entwürfe.|Conceptions fictives expérimentales inhabituelles.|Diseños ficticios experimentales inusuales.|Progetti immaginari sperimentali insoliti.
Mobilität und unabhängige Gemeinschaften.|Mobilité et indépendance communautaire.|Movilidad e independencia comunitaria.|Mobilità e indipendenza comunitaria.
Biologische Versorgung und fiktive Anpassungen.|Soins biologiques et adaptations fictives.|Cuidados biológicos y adaptaciones ficticias.|Cure biologiche e adattamenti immaginari.
Schutz und koordinierte Zusammenarbeit.|Protection et coopération coordonnée.|Protección y cooperación coordinada.|Protezione e cooperazione coordinata.
Medizin und verantwortungsvolle technische Betreuung.|Médecine et soins techniques responsables.|Medicina y atención técnica responsable.|Medicina e assistenza tecnica responsabile.
Digitales Bewusstsein und fiktive Manifestationen.|Conscience numérique et manifestations fictives.|Conciencia digital y manifestaciones ficticias.|Coscienza digitale e manifestazioni immaginarie.'''.splitlines()
for row,vals in zip(factions.values(),rows):add(row['description'],vals.split('|'))
# Translate trait names and numerical effect descriptions in every supported language.
traits=json.loads((P/'individualization.json').read_text())['traits'];rows='''Affinité cybernétique|Afinidad cibernética|Affinità cibernetica
Efficacité neuronale|Eficiencia neuronal|Efficienza neurale
Réflexes naturels|Reflejos naturales|Riflessi naturali
Résilience organique|Resiliencia orgánica|Resilienza organica
Tolérance thermique|Tolerancia térmica|Tolleranza termica
Intuition mécanique|Intuición mecánica|Intuizione meccanica
Précision synthétique|Precisión sintética|Precisione sintetica
Conscience numérique|Conciencia digital|Consapevolezza digitale
Biologie adaptative|Biología adaptativa|Biologia adattiva
Compatibilité élevée|Alta compatibilidad|Alta compatibilità
Compagnon loyal|Compañero leal|Compagno leale
Passion du surcadencement|Entusiasta de sobrecarga|Appassionato di sovraccarico
Esprit indépendant|Pensamiento independiente|Pensiero indipendente
Conception expérimentale|Diseño experimental|Progettazione sperimentale
Sceptique technologique|Escéptico tecnológico|Scettico tecnologico
Usage énergétique efficace|Uso eficiente de energía|Uso efficiente dell’energia
Fragilité systémique|Fragilidad sistémica|Fragilità sistemica
Survivant urbain|Superviviente urbano|Sopravvissuto urbano
Analyste discret|Analista discreto|Analista discreto
Mentor patient|Mentor paciente|Mentore paziente
Mécanicien soigneux|Mecánico cuidadoso|Meccanico attento
Aide infatigable|Ayudante incansable|Aiutante instancabile
Vision optimiste|Visión optimista|Visione ottimista
Mains stables|Manos firmes|Mani ferme
Mémoire vive|Memoria aguda|Memoria acuta
Humour doux|Humor amable|Umorismo gentile
Empathie des circuits|Empatía de circuitos|Empatia dei circuiti
Perspective inhabituelle|Perspectiva inusual|Prospettiva insolita
Bâtisseur de communauté|Constructor de comunidad|Costruttore di comunità
Réponse pragmatique|Respuesta pragmática|Risposta pragmatica
Partenaire fiable|Compañero fiable|Compagno affidabile
Calme sous pression|Calma bajo presión|Calma sotto pressione
Navigateur urbain|Navegante urbano|Navigatore urbano
Jugement mesuré|Juicio mesurado|Giudizio equilibrato
Sens du détail|Atención al detalle|Attenzione ai dettagli
Expérimentateur prudent|Experimentador prudente|Sperimentatore prudente
Inventeur original|Inventor original|Inventore originale
Étudiant persévérant|Estudiante perseverante|Studente perseverante
Compagnon errant|Compañero errante|Compagno errante
Timing précis|Sincronización precisa|Tempismo preciso
Chef discret|Líder discreto|Guida discreta
Châssis résistant|Armazón resistente|Telaio resistente
Soignant attentionné|Cuidador atento|Assistente premuroso
Écoute des signaux|Escucha de señales|Ascolto dei segnali
Curiosité vive|Curiosidad viva|Curiosità vivace
Esprit flexible|Mente flexible|Mente flessibile
Puriste organique|Purista orgánico|Purista organico
Synthétique doux|Sintético amable|Sintetico gentile
Détermination tranquille|Determinación tranquila|Determinazione tranquilla
Attention fluctuante|Atención fluctuante|Attenzione fluttuante
Identité stable|Identidad estable|Identità stabile
Point de vue nouveau|Punto de vista nuevo|Punto di vista nuovo
Inconnu amical|Desconocido amistoso|Sconosciuto amichevole
Longue mémoire|Memoria duradera|Memoria duratura
Artiste improvisateur|Artista improvisador|Artista improvvisatore
Voisin ingénieux|Vecino ingenioso|Vicino ingegnoso
Observateur patient|Observador paciente|Osservatore paziente
Explorateur prudent|Explorador prudente|Esploratore prudente
Négociateur honnête|Negociador honesto|Negoziatore onesto
Technicien méticuleux|Técnico meticuloso|Tecnico meticoloso
Confiance fragile|Confianza frágil|Fiducia fragile
Ambition agitée|Ambición inquieta|Ambizione irrequieta
Timing imparfait|Sincronización imperfecta|Tempismo imperfetto
Châssis lourd|Armazón pesado|Telaio pesante
Fatigue du signal|Fatiga de señal|Affaticamento del segnale
Récupération lente|Recuperación lenta|Recupero lento
Apprenti impatient|Aprendiz impaciente|Apprendista impaziente
Concentration solitaire|Concentración solitaria|Concentrazione solitaria
But commun|Propósito compartido|Scopo condiviso
Gardien communautaire|Guardián comunitario|Guardiano comunitario
Intendant prudent|Administrador prudente|Amministratore prudente
Charge stable|Carga estable|Carica stabile
Organique résolu|Orgánico decidido|Organico risoluto
Présence lumineuse|Presencia luminosa|Presenza luminosa
Réseau résilient|Red resiliente|Rete resiliente
Artiste pratique|Artista práctico|Artista pratico
Initiative discrète|Iniciativa discreta|Iniziativa discreta
Coque adaptable|Carcasa adaptable|Involucro adattabile
Chercheur patient|Investigador paciente|Ricercatore paziente
Esprit ouvert|Mente abierta|Mente aperta
Optimiste prudent|Optimista prudente|Ottimista prudente
Voyageur ingénieux|Viajero ingenioso|Viaggiatore ingegnoso
Rival bienveillant|Rival bondadoso|Rivale benevolo
Ingénieur réfléchi|Ingeniero reflexivo|Ingegnere riflessivo'''.splitlines();assert len(rows)==len(traits)
labels={k:v.split('|') for k,v in {'resource_regen':'Ressourcenregeneration|Régénération|Regeneración|Rigenerazione','accuracy':'Genauigkeit|Précision|Precisión|Precisione','initiative':'Initiative|Initiative|Iniciativa|Iniziativa','resistance':'Resistenz|Résistance|Resistencia|Resistenza','defense':'Verteidigung|Défense|Defensa|Difesa','status_accuracy':'Statusgenauigkeit|Précision des états|Precisión de estados|Precisione stati','crit':'Kritische Trefferchance|Chance critique|Probabilidad crítica|Probabilità critica','status_resistance':'Statusresistenz|Résistance aux états|Resistencia a estados|Resistenza agli stati','hp':'Max. LP|PV max.|Salud máx.|PV max.','xp':'Erfahrung|Expérience|Experiencia|Esperienza','team_synergy':'Teamsynergie|Synergie d’équipe|Sinergia de equipo|Sinergia di squadra','attack':'Angriff|Attaque|Ataque|Attacco','support_healing':'Heilung anderer|Soins aux alliés|Curación de aliados|Cure agli alleati','expedition_reward':'Reiseertrag|Rendement des voyages|Rendimiento de viajes|Rendimento dei viaggi','team_support':'Teamunterstützung|Soutien d’équipe|Apoyo del equipo|Supporto di squadra','evasion':'Ausweichen|Esquive|Evasión|Schivata','low_hp_damage':'Schaden bei niedrigen LP|Dégâts à faibles PV|Daño con poca salud|Danno a PV bassi','low_hp_healing':'Heilung bei niedrigen LP|Soins à faibles PV|Curación con poca salud|Cura a PV bassi','crit_damage':'Kritischer Schaden|Dégâts critiques|Daño crítico|Danno critico','resistance:digital':'Digitalresistenz|Résistance numérique|Resistencia digital|Resistenza digitale','resistance:thermal':'Wärmeresistenz|Résistance thermique|Resistencia térmica|Resistenza termica','resistance:electrical':'Elektrische Resistenz|Résistance électrique|Resistencia eléctrica|Resistenza elettrica','resistance:chemical':'Chemische Resistenz|Résistance chimique|Resistencia química|Resistenza chimica'}.items()}
for t,v in zip(traits,rows):
 names=[t['name_de'],*v.split('|')];add(t['name'],names)
 add(t['description'],[name+': '+', '.join(labels[k][i]+f' {v*100:+.1f}%' for k,v in t['effects'].items())+'.' for i,name in enumerate(names)])
for row in [('Independent civilian','Unabhängige Zivilperson','Civil indépendant','Civil independiente','Civile indipendente'),('Community Supply Case','Gemeinschaftsvorräte','Caisse de fournitures communautaires','Caja de suministros comunitarios','Cassa di materiali comunitari'),('Body form','Körperform','Forme corporelle','Forma corporal','Forma corporea'),('Body forms','Körperformen','Formes corporelles','Formas corporales','Forme corporee'),('Capacity used','Genutzte Kapazität','Capacité utilisée','Capacidad utilizada','Capacità usata'),('Implant-granted abilities','Implantatfähigkeiten','Capacités des implants','Habilidades de implantes','Abilità degli impianti'),('Installed implants','Installierte Implantate','Implants installés','Implantes instalados','Impianti installati')]:add(row[0],row[1:])
(R/'scripts/neon-identity-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print({k:len(v) for k,v in L.items()})
# Localize every deterministic dossier pool as compact parallel phrases.
cfg=json.loads((P/'neon_identity.json').read_text())
tr_groups={
'professions':'''Gemeinschaftsgärtner|Jardinier communautaire|Jardinero comunitario|Giardiniere comunitario
Transitmitarbeiter|Agent de transit|Empleado de tránsito|Addetto al transito
Forschungsbibliothekar|Bibliothécaire de recherche|Bibliotecario de investigación|Bibliotecario di ricerca
Modedesigner|Créateur de vêtements|Diseñador de ropa|Stilista
Werkstattlehrling|Apprenti d’atelier|Aprendiz de taller|Apprendista d’officina
Nachbarschaftshelfer|Bénévole de quartier|Voluntario del barrio|Volontario di quartiere
Klinikassistent|Assistant clinique|Asistente clínico|Assistente clinico
Cafémittarbeiter|Employé de café|Trabajador de café|Addetto al caffè
Unabhängiger Handwerker|Artisan indépendant|Artesano independiente|Artigiano indipendente
Wohnkoordinator|Coordinateur du logement|Coordinador de viviendas|Coordinatore abitativo
Hobbymusiker|Musicien amateur|Músico aficionado|Musicista amatoriale
Öffentlicher Geschichtenerzähler|Conteur public|Narrador público|Narratore pubblico''',
'artificial_professions':'''Unabhängiger Dienstbegleiter|Compagnon de service indépendant|Compañero de servicio independiente|Compagno di servizio indipendente
Gemeinschaftsarchivar|Assistant d’archives communautaires|Asistente de archivo comunitario|Assistente d’archivio comunitario
Synthetischer Werkstattbewohner|Résident synthétique d’atelier|Residente sintético del taller|Residente sintetico d’officina
Lokaler Pädagoge|Éducateur local|Educador local|Educatore locale
Originelles fiktives Kunstwesen|Construct artistique fictif original|Constructo artístico ficticio original|Costrutto artistico immaginario originale
Bahnhofsbetreuer|Gardien de station|Cuidador de estación|Custode della stazione''',
'social_backgrounds':'''Gewöhnliche Bezirksfamilie|Famille ordinaire du quartier|Familia común del distrito|Famiglia ordinaria del distretto
Unabhängige Kooperative|Coopérative indépendante|Cooperativa independiente|Cooperativa indipendente
Öffentliche Bildungsgemeinschaft|Communauté éducative publique|Comunidad educativa pública|Comunità educativa pubblica
Gemeinschaftswohnblock|Logement communautaire|Bloque residencial comunitario|Blocco abitativo comunitario
Kleine Nachbarschaftswerkstatt|Petit atelier de quartier|Pequeño taller del barrio|Piccola officina di quartiere
Privat ausgebildeter Bewohner|Résident instruit en privé|Residente de educación privada|Residente istruito privatamente
Reisende Gemeinschaft|Communauté itinérante|Comunidad itinerante|Comunità itinerante
Unabhängige Bürgervereinigung|Association civique indépendante|Asociación cívica independiente|Associazione civica indipendente''',
 'technology_attitudes':'''Neugierig, aber vorsichtig|Curieux mais prudent|Curioso pero prudente|Curioso ma prudente
Begeistert von neuen Möglichkeiten|Enthousiaste pour les possibilités nouvelles|Entusiasta de nuevas posibilidades|Entusiasta delle nuove possibilità
Bevorzugt organisches Leben|Préfère la vie organique|Prefiere la vida orgánica|Preferisce la vita organica
Skeptisch gegenüber unnötigen Veränderungen|Sceptique face aux modifications inutiles|Escéptico ante cambios innecesarios|Scettico verso modifiche superflue
Zufrieden mit bestehender Form|À l’aise dans sa forme actuelle|Cómodo con su forma actual|A proprio agio nella forma attuale
Besorgt über ungleichen Zugang|Préoccupé par les inégalités d’accès|Preocupado por acceso desigual|Preoccupato per l’accesso diseguale
Pragmatisch und unabhängig|Pragmatique et indépendant|Pragmático e independiente|Pragmatico e indipendente''',
'modification_motives':'''Schätzt körperliche Selbstbestimmung|Valorise l’autonomie corporelle|Valora la autonomía corporal|Apprezza l’autonomia corporea
Bevorzugt vertrautes Aussehen|Préfère l’apparence familière|Prefiere su aspecto familiar|Preferisce l’aspetto familiare
Möchte gleichberechtigten Zugang zur Versorgung|Souhaite un accès égal aux soins|Quiere acceso igualitario a cuidados|Vuole pari accesso alle cure
Sucht eine neue kreative Erfahrung|Cherche une expérience créative nouvelle|Busca una nueva experiencia creativa|Cerca una nuova esperienza creativa
Zufrieden mit dem jetzigen Körper|Satisfait du corps actuel|Satisfecho con su cuerpo actual|Soddisfatto del corpo attuale
Schützt langfristige Unabhängigkeit|Protège l’indépendance à long terme|Protege la independencia a largo plazo|Protegge l’indipendenza a lungo termine
Erwägt nur freiwillige Veränderungen|N’envisage que des changements volontaires|Solo considera cambios voluntarios|Considera solo cambiamenti volontari''',
'convictions':'''Alle verdienen gleiche Würde, unabhängig von ihrer Konstruktion.|Chacun mérite la même dignité quelle que soit sa construction.|Todos merecen igual dignidad sin importar su construcción.|Tutti meritano uguale dignità indipendentemente dalla costruzione.
Identität sollte selbstbestimmt sein.|L’identité doit être autodéfinie.|La identidad debe ser autodeterminada.|L’identità dovrebbe essere autodeterminata.
Jede Gemeinschaft verdient zuverlässige Versorgung.|Toute communauté mérite des soins fiables.|Toda comunidad merece cuidados fiables.|Ogni comunità merita cure affidabili.
Freundschaft zählt mehr als Prestige.|L’amitié compte plus que le prestige.|La amistad importa más que el prestigio.|L’amicizia conta più del prestigio.
Nützliche Technik sollte gewöhnlichen Menschen dienen.|La technologie utile doit servir les gens ordinaires.|La tecnología útil debe servir a la gente común.|La tecnologia utile dovrebbe servire le persone comuni.
Persönliche Entscheidungen sollten freiwillig bleiben.|Les choix personnels doivent rester volontaires.|Las decisiones personales deben ser voluntarias.|Le scelte personali dovrebbero restare volontarie.''',
'ai_attitudes':'''Behandelt künstliche Personen als Nachbarn|Traite les personnes artificielles en voisins|Trata a las personas artificiales como vecinos|Tratta le persone artificiali come vicini
Neugierig auf unvertraute Bewusstseine|Curieux des consciences inconnues|Curioso por mentes desconocidas|Curioso verso menti sconosciute
Schätzt informierte persönliche Zustimmung|Valorise le consentement personnel éclairé|Valora el consentimiento personal informado|Apprezza il consenso personale informato
Lernt lieber vor einer Entscheidung|Préfère apprendre avant de décider|Prefiere aprender antes de decidir|Preferisce imparare prima di decidere
Mag Zusammenarbeit zwischen Körperformen|Aime la coopération entre formes|Disfruta cooperando entre formas|Ama cooperare tra forme
Individuelle Würde hängt nicht vom Material ab|La dignité individuelle ne dépend pas du matériau|La dignidad individual no depende del material|La dignità individuale non dipende dal materiale''',
'goals':'''Einen kleinen lokalen Treffpunkt eröffnen.|Ouvrir un petit lieu de rencontre local.|Abrir un pequeño lugar de encuentro local.|Aprire un piccolo luogo d’incontro locale.
Ein originelles kreatives Projekt abschließen.|Terminer un projet créatif original.|Terminar un proyecto creativo original.|Terminare un progetto creativo originale.
Alte Freunde wiederfinden.|Retrouver de vieux amis.|Reencontrarse con viejos amigos.|Ritrovare vecchi amici.
Bezahlbare Versorgung verfügbar machen.|Rendre les soins accessibles.|Hacer accesibles los cuidados.|Rendere accessibili le cure.
Eine unbekannte Kunst erlernen.|Apprendre un art inconnu.|Aprender un arte desconocido.|Imparare un’arte sconosciuta.
Zum Vergnügen durch die Stadt reisen.|Parcourir la ville pour le plaisir.|Recorrer la ciudad por placer.|Girare la città per piacere.
Eine neue Gemeinschaft fördern.|Aider une nouvelle communauté à grandir.|Ayudar a prosperar una nueva comunidad.|Aiutare una nuova comunità a prosperare.
Ein ruhiges unabhängiges Leben führen.|Mener une vie calme et indépendante.|Llevar una vida tranquila e independiente.|Condurre una vita tranquilla e indipendente.''',
'identity_views':'''Kontinuität der Erinnerungen|Continuité des souvenirs|Continuidad de recuerdos|Continuità dei ricordi
Selbstgewählte Beziehungen|Relations choisies|Relaciones elegidas|Relazioni scelte
Persönliche Überzeugungen und Entscheidungen|Convictions et choix personnels|Convicciones y decisiones personales|Convinzioni e scelte personali
Gemeinsame Erfahrungen|Expériences partagées|Experiencias compartidas|Esperienze condivise
Freiheit, sich zu ändern oder gleich zu bleiben|Liberté de changer ou non|Libertad de cambiar o permanecer igual|Libertà di cambiare o restare uguali
Eine eigenständige individuelle Perspektive|Perspective individuelle distincte|Perspectiva individual propia|Prospettiva individuale distinta''',
'conditions':'''Sorgfältig gewartet|Soigneusement entretenu|Cuidado meticulosamente|Mantenuto con cura
Gewöhnliche Altersmerkmale|Signes d’âge ordinaires|Signos normales de edad|Normali segni dell’età
Kürzlich erneuerte ursprüngliche Hülle|Coque d’origine rénovée récemment|Carcasa original renovada recientemente|Involucro originale rinnovato di recente
Geschätzte ursprüngliche Oberflächen|Surfaces d’origine bien aimées|Superficies originales apreciadas|Superfici originali amate
Sichtbare harmlose Gebrauchsspuren|Usure cosmétique visible et bénigne|Desgaste cosmético visible e inocuo|Usura estetica visibile e innocua''',
'development_stages':'''Etablierter unabhängiger Entwurf|Conception indépendante établie|Diseño independiente establecido|Progetto indipendente consolidato
Reife eigenständige Entwicklung|Développement autonome mûr|Desarrollo autónomo maduro|Sviluppo autonomo maturo
Frühe eigenständige Erkundung|Première exploration indépendante|Exploración independiente temprana|Prima esplorazione indipendente
Bewährte ursprüngliche Form|Forme originelle éprouvée|Forma original bien probada|Forma originale collaudata'''}
for key,value in tr_groups.items():
 rows=value.splitlines();assert len(rows)==len(cfg[key]),key
 for en,v in zip(cfg[key],rows):add(en,v.split('|'))
(R/'scripts/neon-identity-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Final locale coverage', {k:len(v) for k,v in L.items()})
