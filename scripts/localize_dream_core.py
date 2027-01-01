#!/usr/bin/env python3
"""Authored multilingual core labels; proper names and extensive atmospheric prose fall back to English."""
import json,re
from pathlib import Path
M=Path(__file__).resolve().parents[1]/'modules/the-dreaming'
def get(k):return json.loads((M/k).read_text())
CL=[
('Architecte lucide','Arquitecto lúcido','Architetto lucido'),('Marcheur de rêves','Caminante de sueños','Camminatore dei sogni'),
('Tisseur de cauchemars','Tejedor de pesadillas','Tessitore di incubi'),('Gardien des souvenirs','Guardián de recuerdos','Custode dei ricordi'),
('Ancre de réalité','Ancla de realidad','Ancora della realtà'),('Duelliste miroir','Duelista del espejo','Duellante specchio'),
('Somnambule','Sonámbulo','Sonnambulo'),('Berger des rêves','Pastor de sueños','Pastore dei sogni'),
('Paradoxiste','Paradojista','Paradossista'),('Illusionniste','Ilusionista','Illusionista'),
('Canal émotionnel','Canal emocional','Conduttore emotivo'),('Chasseur d’ombres','Cazador de sombras','Cacciatore d’ombre'),
('Symboliste','Simbolista','Simbolista'),('Alchimiste onirique','Alquimista onírico','Alchimista onirico'),
('Voyageur du temps','Viajero del tiempo','Viaggiatore del tempo'),('Gardien du seuil','Guardián del umbral','Guardiano della soglia'),
('Collecteur d’échos','Recolector de ecos','Collezionista di echi'),('Faux prophète','Falso profeta','Falso profeta'),
('Sculpteur de réalité','Escultor de realidad','Scultore della realtà'),('Gardien des cauchemars','Guardián de pesadillas','Guardiano degli incubi'),
('Guerrier fragmenté','Guerrero fragmentado','Guerriero frammentato'),('Compagnon imaginaire','Compañero imaginario','Compagno immaginario'),
('Guérisseur lucide','Sanador lúcido','Guaritore lucido'),('Observateur silencieux','Observador silencioso','Osservatore silenzioso'),
('Danseur de rêverie','Bailarín de ensueño','Danzatore di fantasticherie'),('Cartographe des rêves','Cartógrafo de sueños','Cartografo dei sogni'),
('Voleur de souvenirs','Ladrón de recuerdos','Ladro di ricordi'),('Éveilleur','Despertador','Risvegliatore'),
('Chevalier somnambule','Caballero sonámbulo','Cavaliere sonnambulo'),('Compositeur de rêves','Compositor de sueños','Compositore di sogni')]
SP=[('Marcheurs de rêves','Caminantes de sueños','Camminatori dei sogni'),('Cauchemars','Pesadillas','Incubi'),('Échos de mémoire','Ecos de memoria','Echi della memoria'),('Êtres imaginaires','Seres imaginarios','Esseri immaginari'),('Peuple des ombres','Pueblo de las sombras','Popolo delle ombre'),('Nés du miroir','Nacidos del espejo','Nati dallo specchio'),('Émotifs','Emocionales','Emotivi'),('Sans-visage','Sin rostro','Senza volto'),('Nés de l’esquisse','Nacidos del boceto','Nati dallo schizzo'),('Âmes de porcelaine','Almas de porcelana','Anime di porcellana'),('Nés des nuages','Nacidos de las nubes','Nati dalle nuvole'),('Fragmentés','Fragmentados','Frammentati'),('Peuple de papier','Pueblo de papel','Popolo di carta'),('Formes astrales','Formas astrales','Forme astrali'),('Symboles vivants','Símbolos vivos','Simboli viventi'),('Chimères oniriques','Quimeras oníricas','Chimere oniriche')]
FA=[('L’Ordre lucide','La Orden Lúcida','L’Ordine Lucido'),('Les Somnambules','Los Sonámbulos','I Sonnambuli'),('Les Gardiens des souvenirs','Los Guardianes de recuerdos','I Custodi dei ricordi'),('Les Architectes','Los Arquitectos','Gli Architetti'),('La Cour des cauchemars','La Corte de Pesadillas','La Corte degli Incubi'),('Le Collectif imaginaire','El Colectivo Imaginario','Il Collettivo Immaginario'),('Les Oubliés','Los Olvidados','I Dimenticati'),('L’Assemblée des miroirs','La Asamblea de Espejos','L’Assemblea degli Specchi'),('L’Immobilité','La Quietud','La Quiete'),('Le Paradoxe','La Paradoja','Il Paradosso'),('Les Porteurs de lanternes','Los Portadores de Faroles','I Portatori di Lanterne'),('Les Non-écrits','Los No Escritos','I Non Scritti')]
EM=[('Joie','Alegría','Gioia'),('Peur','Miedo','Paura'),('Colère','Ira','Rabbia'),('Tristesse','Tristeza','Tristezza'),('Curiosité','Curiosidad','Curiosità'),('Espoir','Esperanza','Speranza'),('Nostalgie','Nostalgia','Nostalgia'),('Sérénité','Serenidad','Serenità'),('Émerveillement','Asombro','Meraviglia'),('Solitude','Soledad','Solitudine'),('Confiance','Confianza','Fiducia'),('Confusion','Confusión','Confusione')]
SY=[('Porte','Puerta','Porta'),('Miroir','Espejo','Specchio'),('Clé','Llave','Chiave'),('Horloge','Reloj','Orologio'),('Lune','Luna','Luna'),('Soleil','Sol','Sole'),('Escalier','Escalera','Scala'),('Océan','Océano','Oceano'),('Plume','Pluma','Piuma'),('Bougie','Vela','Candela'),('Fenêtre','Ventana','Finestra'),('Masque','Máscara','Maschera'),('Livre','Libro','Libro'),('Train','Tren','Treno'),('Pont','Puente','Ponte'),('Lanterne','Farol','Lanterna'),('Forêt','Bosque','Foresta'),('Œil','Ojo','Occhio'),('Maison','Casa','Casa'),('Labyrinthe','Laberinto','Labirinto'),('Couronne','Corona','Corona'),('Sablier','Reloj de arena','Clessidra'),('Oiseau','Pájaro','Uccello'),('Montagne','Montaña','Montagna'),('Papillon','Mariposa','Farfalla'),('Ombre','Sombra','Ombra'),('Boîte à musique','Caja de música','Carillon'),('Fleur','Flor','Fiore'),('Étoile','Estrella','Stella'),('Chaise vide','Silla vacía','Sedia vuota'),('Pluie','Lluvia','Pioggia'),('Tempête','Tormenta','Tempesta'),('Rivière','Río','Fiume'),('Boussole','Brújula','Bussola'),('Cloche','Campana','Campana'),('Fil','Hilo','Filo'),('Photographie','Fotografía','Fotografia'),('Verre brisé','Vidrio roto','Vetro rotto'),('Traces de pas','Huellas','Orme'),('Horizon','Horizonte','Orizzonte')]
RULE=[('Le temps n’a pas de sens','El tiempo no tiene sentido','Il tempo non ha senso'),('La gravité a disparu','No hay gravedad','La gravità è scomparsa'),('Tout résonne','Todo resuena','Tutto riecheggia'),('Le monde observe','El mundo observa','Il mondo osserva'),('Les mots deviennent réalité','Las palabras se vuelven realidad','Le parole diventano realtà'),('Rien ne reste pareil','Nada sigue igual','Nulla resta uguale'),('Visages familiers','Rostros familiares','Volti familiari'),('Le monde silencieux','El mundo silencioso','Il mondo silenzioso'),('Les ombres bougent d’abord','Las sombras se mueven primero','Le ombre si muovono per prime'),('Il n’y a pas de sol','No hay suelo','Non c’è terra'),('Quelque chose cloche','Algo no encaja','Qualcosa non va'),('Ce n’était qu’un rêve','Solo fue un sueño','Era solo un sogno')]
LABELS={'Dominant Emotion':('Émotion dominante','Emoción dominante','Emozione dominante'),'Primary Symbol':('Symbole principal','Símbolo principal','Simbolo primario'),'Secondary Symbol':('Symbole secondaire','Símbolo secundario','Simbolo secondario'),'Origin Region':('Région d’origine','Región de origen','Regione d’origine'),'Familiar Region':('Région familière','Región familiar','Regione familiare'),'Uncomfortable Region':('Région inconfortable','Región incómoda','Regione scomoda'),'Dream Depth':('Profondeur du rêve','Profundidad del sueño','Profondità del sogno'),'Lucidity':('Lucidité','Lucidez','Lucidità'),'Anchor Charge':('Charge d’ancrage','Carga de anclaje','Carica di ancoraggio'),'Focus':('Concentration','Concentración','Concentrazione'),'Reminiscence':('Réminiscence','Reminiscencia','Reminiscenza'),'Dream Circle':('Cercle du rêve','Círculo del sueño','Cerchio del sogno'),'Dream Journal':('Journal de rêves','Diario de sueños','Diario dei sogni')}
groups={x['id']:x for x in get('content/groupings.json')}
for names,translations in [(list(get('content/classes.json')),CL),(list(get('content/species.json').values()),SP),(groups['affiliation']['members'],FA),(groups['emotion']['members'],EM),(groups['primary_symbol']['members'],SY),(get('content/combat_rules.json')['encounter']['rules'],RULE)]:
 assert len(names)==len(translations)
 LABELS.update({n['name']:t for n,t in zip(names,translations)})
slots=get('content/gear_rules.json')['slot_labels']
slotlabels=[('Concentration onirique','Foco onírico','Focus onirico'),('Ancre de mémoire','Ancla de recuerdos','Ancora della memoria'),LABELS['Primary Symbol'],LABELS['Secondary Symbol'],('Artefact lucide','Artefacto lúcido','Artefatto lucido'),('Fragment émotionnel','Fragmento emocional','Frammento emotivo'),('Noyau de manifestation','Núcleo de manifestación','Nucleo della manifestazione'),('Reflet','Reflejo','Riflesso'),('Réceptacle de rêve','Vasija onírica','Vaso onirico'),('Objet familier','Objeto familiar','Oggetto familiare')]
LABELS.update(dict(zip(slots.values(),slotlabels)))
for lang,i in [('fr',0),('es',1),('it',2)]:
 p=M/'locales'/f'{lang}.json';d=json.loads(p.read_text());actual={k:v[i] for k,v in LABELS.items()};d.update(actual)
 # Localize generated fallback names made of canonical labels and simple suffixes.
 for row in get('content/abilities.json'):
  n=row['name']
  for suffix,ts in [(' Affinity',(' Affinité',' Afinidad',' Affinità')),(' Resonance',(' Résonance',' Resonancia',' Risonanza'))]:
   if n.endswith(suffix) and n[:-len(suffix)] in actual:d[n]=actual[n[:-len(suffix)]]+ts[i]
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('Localized Dreaming labels',len(LABELS))
# Subtype labels are curated, complete and aligned with the authored variant list.
# DE / FR / ES / IT, one line per seven variants.
VAR=[
("Laternenwanderer|Regenreisender|Türpilger|Luzider Wanderer|Ferner Fahrgast|Morgenzeuge|Kartenloser Besucher",
"Marcheur à la lanterne|Voyageur de pluie|Pèlerin des portes|Vagabond lucide|Passager lointain|Témoin du matin|Visiteur sans carte",
"Caminante del farol|Viajero de lluvia|Peregrino de puertas|Errante lúcido|Pasajero lejano|Testigo de la mañana|Visitante sin mapa",
"Viandante della lanterna|Viaggiatore della pioggia|Pellegrino delle porte|Errante lucido|Passeggero lontano|Testimone del mattino|Visitatore senza mappa"),
("Samtfalte|Deckenkriecher|Zitterrachen|Eckgestalt|Verworrene Silhouette|Stiller Koloss|Treppenbestie",
"Pli de velours|Rampeur du plafond|Gueule tremblante|Forme du coin|Silhouette emmêlée|Colosse silencieux|Bête des escaliers",
"Pliegue de terciopelo|Trepa techos|Fauces temblorosas|Forma del rincón|Silueta enredada|Coloso silencioso|Bestia de escalera",
"Piega di velluto|Strisciante del soffitto|Fauci tremanti|Forma dell’angolo|Sagoma intrecciata|Colosso silenzioso|Bestia delle scale"),
("Sepia-Echo|Regnerischer Abend|Dunstiger Sommer|Unfertiges Porträt|Ferner Bahnhof|Vergessener Garten|Echo des leeren Stuhls",
"Écho sépia|Soir pluvieux|Été brumeux|Portrait inachevé|Gare lointaine|Jardin oublié|Écho de la chaise vide",
"Eco sepia|Tarde lluviosa|Verano brumoso|Retrato inacabado|Estación lejana|Jardín olvidado|Eco de la silla vacía",
"Eco seppia|Sera di pioggia|Estate nebbiosa|Ritratto incompiuto|Stazione lontana|Giardino dimenticato|Eco della sedia vuota"),
("Flickenfreund|Gemalter Gefährte|Jahrmarktwesen|Bandgefährte|Seidenwanderer|Knopfgefährte|Imaginärer Seemann",
"Ami en patchwork|Compagnon peint|Créature de carnaval|Familier de ruban|Vagabond de soie|Compagnon à boutons|Marin imaginaire",
"Amigo de retazos|Compañero pintado|Criatura de carnaval|Familiar de cinta|Errante de seda|Compañero de botones|Marinero imaginario",
"Amico patchwork|Compagno dipinto|Creatura del carnevale|Famiglio di nastro|Viandante di seta|Compagno di bottoni|Marinaio immaginario"),
("Langer Schatten|Laternenschatten|Eckschatten|Mondschatten|Papierschatten|Dämmerform|Horizontschatten",
"Ombre longue|Ombre de lanterne|Ombre du coin|Ombre au clair de lune|Ombre de papier|Forme du crépuscule|Ombre de l’horizon",
"Sombra larga|Sombra del farol|Sombra del rincón|Sombra lunar|Sombra de papel|Forma del ocaso|Sombra del horizonte",
"Ombra lunga|Ombra della lanterna|Ombra dell’angolo|Ombra lunare|Ombra di carta|Forma del crepuscolo|Ombra dell’orizzonte"),
("Prismenreflexion|Quecksilberform|Mosaikspiegel|Silberfacette|Zwillingsreflexion|Obsidianspiegel|Kaleidoskopseele",
"Reflet prismatique|Forme de mercure|Miroir mosaïque|Facette d’argent|Reflet jumeau|Miroir d’obsidienne|Âme kaléidoscope",
"Reflejo prismático|Forma de mercurio|Espejo mosaico|Faceta de plata|Reflejo gemelo|Espejo de obsidiana|Alma caleidoscopio",
"Riflesso prismatico|Forma di mercurio|Specchio a mosaico|Faccetta d’argento|Riflesso gemello|Specchio di ossidiana|Anima caleidoscopio"),
("Goldene Freude|Blaue Melancholie|Neugierige Spirale|Hoffnungsglut|Stilles Staunen|Violette Spannung|Nostalgischer Schein",
"Joie dorée|Mélancolie bleue|Spirale curieuse|Braise d’espoir|Émerveillement calme|Tension violette|Lueur nostalgique",
"Alegría dorada|Melancolía azul|Espiral curiosa|Ascua de esperanza|Asombro sereno|Tensión violeta|Brillo nostálgico",
"Gioia dorata|Malinconia blu|Spirale curiosa|Brace di speranza|Meraviglia quieta|Tensione viola|Bagliore nostalgico"),
("Leerer Zeuge|Glatter Fahrgast|Stiller Gastgeber|Maskenlose Figur|Bleicher Zuhörer|Ferner Fremder|Regloser Besucher",
"Témoin vierge|Passager lisse|Hôte silencieux|Figure sans masque|Auditeur pâle|Étranger lointain|Visiteur immobile",
"Testigo vacío|Pasajero liso|Anfitrión silencioso|Figura sin máscara|Oyente pálido|Extraño lejano|Visitante inmóvil",
"Testimone vuoto|Passeggero liscio|Ospite silenzioso|Figura senza maschera|Ascoltatore pallido|Straniero lontano|Visitatore immobile"),
("Graphitgestalt|Tintenfigur|Kreidekontur|Kohlezeichnung|Blauer Bleistift|Unfertige Linie|Papierkritzelei",
"Forme de graphite|Figure d’encre|Contour de craie|Esquisse au fusain|Crayon bleu|Ligne inachevée|Gribouillis de papier",
"Forma de grafito|Figura de tinta|Contorno de tiza|Boceto al carbón|Lápiz azul|Línea inacabada|Garabato de papel",
"Forma di grafite|Figura d’inchiostro|Contorno di gesso|Schizzo a carboncino|Matita blu|Linea incompiuta|Scarabocchio di carta"),
("Glasurwanderer|Rissporzellan|Blaue Keramik|Rosenporzellan|Elfenbeinmarionette|Mondgefäß|Bemalte Puppe",
"Vagabond vernissé|Porcelaine craquelée|Céramique bleue|Porcelaine rose|Marionnette d’ivoire|Vase lunaire|Poupée peinte",
"Errante esmaltado|Porcelana agrietada|Cerámica azul|Porcelana rosa|Marioneta de marfil|Vasija lunar|Muñeca pintada",
"Viandante smaltato|Porcellana screpolata|Ceramica blu|Porcellana rosa|Marionetta d’avorio|Vaso lunare|Bambola dipinta"),
("Nimbusform|Silbernebel|Regenwolke|Sonnenkumulus|Abenddunst|Sturmspirale|Dampfband",
"Forme de nimbus|Brume d’argent|Nuage de pluie|Cumulus ensoleillé|Brume du soir|Spirale d’orage|Ruban de vapeur",
"Forma de nimbo|Niebla plateada|Nube de lluvia|Cúmulo soleado|Bruma vespertina|Espiral de tormenta|Cinta de vapor",
"Forma di nembo|Nebbia d’argento|Nuvola di pioggia|Cumulo soleggiato|Foschia serale|Spirale di tempesta|Nastro di vapore"),
("Kreisende Splitter|Bruchspirale|Zerbrochener Horizont|Verbundene Distanz|Geteilte Silhouette|Zeitfragmente|Treibendes Mosaik",
"Éclats en orbite|Spirale fracturée|Horizon brisé|Distance réunie|Silhouette fendue|Fragments temporels|Mosaïque flottante",
"Fragmentos orbitales|Espiral fracturada|Horizonte roto|Distancia unida|Silueta dividida|Fragmentos temporales|Mosaico a la deriva",
"Schegge in orbita|Spirale fratturata|Orizzonte infranto|Distanza congiunta|Sagoma divisa|Frammenti del tempo|Mosaico alla deriva"),
("Origamiwanderer|Gefalteter Vogel|Papierlaterne|Kartonfigur|Gefalztes Band|Buchblatt|Papiersegel",
"Marcheur origami|Oiseau plié|Lanterne en papier|Figure en carton|Ruban froissé|Page de livre|Voile de papier",
"Caminante de origami|Pájaro plegado|Farol de papel|Figura de cartón|Cinta plegada|Hoja de libro|Vela de papel",
"Viandante origami|Uccello piegato|Lanterna di carta|Figura di cartone|Nastro ripiegato|Pagina di libro|Vela di carta"),
("Sternenlicht|Nebelknoten|Kometengestalt|Mondbahn|Sonnenfaden|Himmelsschleier|Ferne Galaxie",
"Lumière stellaire|Nœud nébuleux|Figure cométaire|Orbite lunaire|Fil solaire|Voile céleste|Galaxie lointaine",
"Luz estelar|Nudo de nebulosa|Figura cometaria|Órbita lunar|Hilo solar|Velo celeste|Galaxia lejana",
"Luce stellare|Nodo nebuloso|Figura cometaria|Orbita lunare|Filo solare|Velo celeste|Galassia lontana"),
("Lebendiger Schlüssel|Schwebende Tür|Lebende Spirale|Kreisende Sanduhr|Wacher Kompass|Wandernde Glocke|Drehende Treppe",
"Clé vivante|Porte flottante|Spirale consciente|Sablier orbital|Boussole éveillée|Cloche errante|Escalier tournant",
"Llave viviente|Puerta flotante|Espiral consciente|Reloj orbital|Brújula despierta|Campana errante|Escalera giratoria",
"Chiave vivente|Porta fluttuante|Spirale senziente|Clessidra orbitale|Bussola sveglia|Campana errante|Scala rotante"),
("Federnspirale|Walmotte|Blütenhirsch|Laternenschlange|Spiegeleule|Wolkenrochen|Glasfuchs",
"Spirale à plumes|Baleine-papillon|Cerf de pétales|Serpent-lanterne|Hibou-miroir|Raie-nuage|Renard de verre",
"Espiral emplumada|Ballena-polilla|Ciervo de pétalos|Serpiente farol|Búho espejo|Raya de nube|Zorro de vidrio",
"Spirale piumata|Balena falena|Cervo di petali|Serpente lanterna|Gufo specchio|Razza nuvola|Volpe di vetro")]
ST=[
("Pause désorientée","Pausa desorientada","Pausa disorientata"),("Affaibli","Debilitado","Indebolito"),("Exposé","Expuesto","Esposto"),("Marqué","Marcado","Marchiato"),("Ralenti","Ralentizado","Rallentato"),("Monde silencieux","Mundo silencioso","Mondo silenzioso"),("Vision trouble","Visión confusa","Vista confusa"),("Effroi abstrait","Temor abstracto","Timore astratto"),("Gardé","Protegido","Protetto"),("Inspiré","Inspirado","Ispirato"),("Fortifié","Fortificado","Fortificato"),("Protégé","Resguardado","Schermato"),("Régénération","Regeneración","Rigenerazione"),("Accéléré","Acelerado","Accelerato"),("Dissimulé","Oculto","Nascosto"),("Brève clarté","Breve claridad","Breve chiarezza"),("Conscience lucide","Conciencia lúcida","Consapevolezza lucida"),("Réalité ancrée","Realidad anclada","Realtà ancorata"),("Illusion","Ilusión","Illusione"),("Marque du cauchemar","Marca de pesadilla","Marchio dell’incubo"),("Rêverie","Ensueño","Fantasticheria"),("Reflet","Reflejo","Riflesso"),("Fragmenté","Fragmentado","Frammentato"),("Trace de mémoire","Rastro de memoria","Traccia di memoria"),("Ancré au sol","Anclado al suelo","Ancorato a terra"),("Résonance","Eco","Risonanza"),("Concentré","Concentrado","Concentrato"),("Reflet réactif","Reflejo reactivo","Riflesso reattivo"),("Plein d’espoir","Esperanzado","Speranzoso"),("Déstabilisé","Inquieto","Turbato"),("Appui perdu","Apoyo perdido","Appoggio perso"),("Ébranlé","Conmovido","Scosso"),("Lumière stellaire brûlante","Luz estelar ardiente","Luce stellare ardente"),("Trace fanée","Rastro que se desvanece","Traccia sbiadita"),("Mémoire troublée","Memoria turbia","Memoria offuscata"),("Abrité","Cobijado","Riparato"),("Renforcé","Fortalecido","Potenziato"),("Rétablissement","Recuperación","Recupero"),("Réconforté","Consolado","Confortato"),("Réserve lucide","Reserva lúcida","Riserva lucida"),("Ombragé","Sombreado","Ombreggiato")]
LAYERS=[('Traumoberfläche','Rêve de surface','Sueño superficial','Sogno superficiale'),('Tiefer Traum','Rêve profond','Sueño profundo','Sogno profondo'),('Fragmentierter Traum','Rêve fracturé','Sueño fracturado','Sogno fratturato'),('Albtraumebene','Couche cauchemardesque','Capa de pesadilla','Strato dell’incubo'),('Luzide Ebene','Couche lucide','Capa lúcida','Strato lucido'),('Schwelle','Le seuil','El umbral','La soglia')]
FORMS={'ordinary':('Gewöhnliche Gestalt','Manifestation ordinaire','Manifestación ordinaria','Manifestazione ordinaria'),'lucid':('Luzide Gestalt','Manifestation lucide','Manifestación lúcida','Manifestazione lucida'),'nightmare':('Albtraumgestalt','Manifestation cauchemardesque','Manifestación de pesadilla','Manifestazione dell’incubo'),'reflection':('Spiegelgestalt','Manifestation réfléchissante','Manifestación reflectante','Manifestazione riflettente'),'fragmented':('Fragmentierte Gestalt','Manifestation fragmentée','Manifestación fragmentada','Manifestazione frammentata'),'imaginary':('Imaginäre Gestalt','Manifestation imaginaire','Manifestación imaginaria','Manifestazione immaginaria'),'astral':('Astralgestalt','Manifestation astrale','Manifestación astral','Manifestazione astrale')}
for lang,i in [('de',0),('fr',1),('es',2),('it',3)]:
 p=M/'locales'/f'{lang}.json';d=json.loads(p.read_text())
 for collection,labels in zip(get('content/species.json').values(),VAR):
  names=labels[i].split('|');assert len(names)==len(collection['subtypes'])
  for v,n in zip(collection['subtypes'],names):
   d[v['name']]=n
   for form in v['forms']:
    kind=form['combat_form'].replace('_form','');d[form['value']]=n+' — '+FORMS[kind][i]
 for row in get('content/combat_rules.json')['forms']:d[row['name']]=FORMS[row['id'].replace('_form','')][i]
 for row,labels in zip(groups['dream_depth']['members'],LAYERS):d[row['name']]=labels[i]
 if lang!='de':
  for row,labels in zip(get('content/status_effects.json'),ST):d[row['name']]=labels[i-1]
 d['Reality Stability']=('Realitätsstabilität','Stabilité de la réalité','Estabilidad de la realidad','Stabilità della realtà')[i]
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('Localized 112 subtypes, 224 form labels, 41 statuses and 6 layers.')
