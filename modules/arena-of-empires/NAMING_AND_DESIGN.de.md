# Arena of Empires – Herkunft, Namen und Charaktere

Arena of Empires ist eine eigenständige **fiktive**, antik inspirierte Welt.
Ihre zwölf Nationen sind Zugehörigkeiten zu regionalen Schulen und
Wettkampftraditionen, nicht moderne politische Grenzen oder starre
biologische Abstammungskategorien. Historische Vorbilder stammen aus
verschiedenen Jahrhunderten; das Spiel beansprucht keine exakte
Gleichzeitigkeit aller Orte und Kleidungsformen.

## Historische Inspiration und Quellen

Die folgenden öffentlich zugänglichen Museumsobjekte und wissenschaftlichen
Korpora waren gestalterische und onomastische Referenzpunkte. Ihre
Beschreibungen wurden nicht als Biografien übernommen.

* [Metropolitan Museum of Art – Gladiators: Types and Training](https://www.metmuseum.org/ko/essays/gladiators-types-and-training):
  zur Unterscheidung der belegten Arenatypen; [Gladiatorendarstellung
  als Marmorrelief](https://www.metmuseum.org/art/collection/search/254934),
  [Terrakotta-Lampe mit Murmillo](https://www.metmuseum.org/art/collection/search/241579),
  [Terrakotta-Lampe mit Thraex](https://www.metmuseum.org/art/collection/search/250109)
  und [Secutor-Statuette](https://www.metmuseum.org/art/collection/search/248365)
  liefern konkrete Vorbilder für silhouettenbasierte Klassen-Assets.
  Tactician, Medicus, Pugilist und Skirmisher sind ergänzende RPG-Rollen;
  die Gruppenkämpfe sind ausdrücklich keine historische Arenasimulation.
* [Lexicon of Greek Personal Names, Oxford – Naming practices](https://www.lgpn.ox.ac.uk/naming-practices)
  und [Band IV: Macedonia, Thrace and Northern Black Sea](https://www.lgpn.ox.ac.uk/lgpn-iv):
  persönliche Namen, Patronymika, Orts- und Bürgerbezeichnungen statt
  verpflichtender moderner Nachnamen. [Later developments](https://www.lgpn.ox.ac.uk/node/2178326)
  erläutert auch den Einfluss mehrteiliger römischer Namen.
* [Roman Inscriptions of Britain – Claudia Severa, Personendatensatz](https://www.romaninscriptionsofbritain.org/person/7887),
  [Tab.Vindol. 292](https://www.romaninscriptionsofbritain.org/inscriptions/TabVindol292):
  epigraphische Beispiele für römische Namensbestandteile und kulturellen
  Kontakt in Britannien. Die fiktiven Namen werden neu kombiniert, nicht
  als historische Personenbiografien nachgebaut.
* [British Museum – Forschung zu eisenzeitlichen Torcs](https://www.britishmuseum.org/sites/default/files/2022-11/Scientific_Research_newsletter_Issue_3_2017.pdf):
  Gestaltungsideen zu Halsringen und nordwesteuropäischer Metallkunst.
  [Met – Art of the Roman Provinces](https://www.metmuseum.org/essays/art-of-the-roman-provinces-1-500-a-d)
  dokumentiert daneben gemeinsamen Austausch und lokale Formen.
* [Hesperia, Vorstellung des wissenschaftlichen Datenbanksystems](https://www.ifc-ojs.es/index.php/palaeohispanica/en/article/view/213):
  indigene epigraphische und onomastische Formen der antiken Iberischen
  Halbinsel. Die fiktiven Pools nutzen sprachliche Inspiration, keine
  behauptete vollständige Transkription dieses Korpus.
* [Met – Western North Africa, 1000 B.C.–1 A.D.](https://www.metmuseum.org/toah/ht/04/afw):
  numidische, punische und hellenistische Kontakte, historische Personen-
  und Ortsbezeichnungen. Die Rekonstruktion individueller Namen im Spiel
  geht bewusst über die direkt belegbare Namensliste hinaus.
* [Met – Ancient Faces: Mummy Portraits from Roman Egypt](https://www.metmuseum.org/exhibitions/listings/2000/mummy-portraits),
  [Mumienmaske mit Korkenzieherlocken](https://www.metmuseum.org/art/collection/search/547826),
  [Mumienmaske einer Frau](https://www.metmuseum.org/art/collection/search/547257):
  konkrete Beispiele für vielfältige Haar-, Kleidungs- und Schmuckgestaltung
  des römisch geprägten Ägypten.
* [Met – Sudans Meroitische Epoche](https://82nd-and-fifth.metmuseum.org/toah/ht/05/afs.html),
  [meroitische Arm-/Fußringe](https://www.metmuseum.org/art/collection/search/561742),
  [Kuschitisches Ramskopf-Amulett](https://www.metmuseum.org/art/collection/search/547771),
  [Inschrift des Namens Senkamanisken](https://www.metmuseum.org/art/collection/search/553410):
  Inspiration für Metallwerk, Textilien, Ornament und Namensbestandteile
  aus verschiedenen kuschitischen Epochen. Die Namenserfindungen sind nicht
  mit einer vollständigen Entzifferung meroitischer Personennamen gleichzusetzen.
* [Met – The Parthian Empire](https://www.metmuseum.org/es/essays/the-parthian-empire-247-b-c-224-a-d),
  [Parthischer Goldohrring](https://www.metmuseum.org/art/collection/search/326937),
  [Sarmatischer Tierform-Beschlag](https://www.metmuseum.org/art/collection/search/327425)
  und [Reproduktion eines sarmatischen Halsrings](https://www.metmuseum.org/art/collection/search/321609):
  östlicher Kulturkontakt, gegürtete Textilien, Stein- und Schmuckornament.

Die Gestaltung benutzt keine dieser Quellen zur Bestimmung von Haut- oder
Augenfarben-Häufigkeiten; solche Wahrscheinlichkeiten wären aus diesen
Objekten nicht belastbar zu rekonstruieren.

## Herkunft und strikte Namenskonventionen

Jede Nation besitzt eigene `first_female`, `first_male`, `last_female`,
`last_male`, `first`, `last` und Alias-Listen. Das Modul kennzeichnet
`pool_policy: strict`: bei Nationen darf der Namensgenerator ausschließlich
aus demselben Pool auswählen. Auch bei erschöpften Kombinationen wird
nicht automatisch ein unpassender fremder Pool herangezogen.

- **Römer:** ein männlicher Praenomen wird mit einem kombinierten
  Nomen und Cognomen verbunden; feminine Nomina mit Cognomina ergeben
  beispielsweise Namen im Stil *Valeria Prisca*. Historisch variierten
  die Regeln nach Zeit und Status; diese Konvention vereinfacht sie
  für das Spiel.
- **Griechen:** persönlicher Name mit einem übersetzten Patronymikon
  oder Schulbezug, z. B. *Eirene daughter of Nikias*. Das Feld
  `last_name` speichert hier eine zweite Namenskomponente, nicht
  einen modernen Familiennamen.
- **Germanische Stämme, Gallier, Thraker, Numidier, Ägypter, Nubier,
  Parther, Iberer, Britannier und Sarmaten:** eigene persönliche
  Namensbestandteile, passende übersetzte Abstammungsbezeichnungen
  oder fiktive Arena-Schulbezüge.
- **Bewusste Fiktion:** Die historische Quellenlage ist besonders bei
  weiblichen Namen aus einigen Regionen ungleichmäßig. Deshalb enthält
  das Spiel neben bekannten Namensformen auch nachvollziehbar inspirierte
  Neuschöpfungen und Rekonstruktionen. Die Module behaupten keine
  epigraphische Belegbarkeit jedes individuellen Namens oder jeder
  weiblichen/männlichen Form. Es werden keine modernen, zufällig
  national gemischten Nachnamenslisten verwendet.

Die zwölf Pools enthalten 705 unterschiedliche persönliche Namensformen
in ihrer vereinigten Darstellung, 36.149 kombinatorisch mögliche
geschlechtsspezifische Paare (vor dem globalen Dublettenabgleich) und
eigene Arenabeinamen. Das LLM bekommt vorgegebene Namen und darf diese
nicht ersetzen.

## Vielfalt und gleiche Spielmöglichkeiten

Die Nation steuert die persönlichen Namen, gewichtete Haar-, Augen-
und Hauttöne, Kleidung, Schmuck, Muster, Kopfbedeckungen und Herkunftsorte.
**Alle** Profile erlauben verschiedene Farbtöne, inklusive seltener
Optionen. Die Unterart `cosmopolitan` (10 %) gibt jeder Nation zusätzlich
eine breitere, von lokalen Gewichtungen unabhängige Erscheinungspalette,
um die vielfältige Mobilität antiker Handelsgesellschaften im Spiel
abzubilden. Die Kleidung, Symbolik und Herkunft bleiben dem ausgewählten
Schulkontext zugeordnet.

Die Visualisierungsgewichte sind fiktive Art-Direction-Einstellungen,
keine statistische oder biologische Aussage über frühantike oder heutige
Bevölkerungen. Alle Profile teilen die Spezies Mensch. Die Grundlagen
der Kampfwerte, Resistenzen, Seltenheit und Attributentwicklung sind
gleichermaßen unabhängig vom Geschlecht oder Herkunftsland. Männliche
und weibliche erwachsene Charaktere werden standardmäßig gleichgewichtet.
Alle 14 Klassen stehen jeder Nation und jedem Geschlecht offen.
Nationsboni sind **erlernte Schul- und Teamroutinen**.

244 Fähigkeiten, 40 Zustände, acht Schadenstypen, 14 Klassen mit eigenen
Rollen und Ausrüstungsempfehlungen, 16 Synergien und zwölf
Nations-Signaturfähigkeiten werden als deklarative Moduldateien geladen.
Eine Signaturfähigkeit beschreibt eine Schultradition, keine angeborene
Eigenschaft. Der Spieler kann Teams beliebig mischen und über Ausrüstung,
Talente und Klasse individualisieren.

## Modding

`scripts/author_arena_characters.py` ist ein optionaler reproduzierbarer
Pflegegenerator, der ausschließlich lokale JSON-Daten erzeugt. Die Engine
importiert oder führt das Skript beim Spielen nicht aus. Eigene Module
definieren ihre eigenen `names.json`-Pools und `species.json`-Profile.
Bei Änderung der Namenskonventionen bleiben bestehende Charaktere
unverändert. Neue Namen können mit neuen Pools erweitert werden, ohne
Python-Code zu verändern.
