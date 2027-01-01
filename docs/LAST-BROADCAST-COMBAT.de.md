# Last Broadcast – Kampf und Programmdynamik

Last Broadcast ist ein rein fiktives 1980er-Fernsehuniversum. Werbeunterbrechungen
sind Spielphasen ohne Werbung, Video, externe Verbindungen oder Monetarisierung.

## Fähigkeiten und Kampfbalance

30 Klassen haben je 18 eigene Fähigkeiten (540 insgesamt). Es gibt aktive
Angriffe, Kontrolle, Heilung, Schutz, Signalreparatur, Publikumsauftritte,
temporäre Gastfiguren, Reaktionen, Passiva und zwei teure Abschlussfähigkeiten.
Anfangsfähigkeiten stehen bereits auf Rang 1 bereit; die späteren
Spezialisierungen folgen Rang- und Levelgrenzen. Je Klasse ist eine optionale
Fähigkeit an ein kompatibles Netzwerk gebunden; die übrigen 17 sind nicht an
dieses Netzwerk gebunden. Die Klassenidentität und das Aussehen sind
voneinander getrennt.

Die neun Schadensarten sind Physical, Cartoon, Spectral, Signal, Interference,
Psychological, Dramatic, Kinetic und Electrical. 42 Statuseffekte benutzen
die vorhandenen begrenzten Enginesysteme. Ein Standbild (Frozen Frame) ist
beispielsweise ein echter vorübergehender Stun und kein neues unbeschränktes
Zeitmodell. „Muted“ ist der vorhandene Silence-Effekt. Spielregeln verwenden
kanonische Status-IDs; die Oberfläche übersetzt die Fernsehnamen.

### Ressourcen

| Ressource | Funktion |
|---|---|
| Signal Strength | Individuelle Übertragungsqualität. Komplexe Aktionen verbrauchen Signalstärke; schwache Signale reduzieren Präzision und Widerstand. Langsame Rundenerholung. |
| Focus | Präzisionsbudget. Regeneriert pro Runde; erlaubt kontrollierte Auftritte, Analyse und technische Bewältigung. |
| Audience Rating | Individuelle Zuschauerbegeisterung, wächst durch wechselnde passende Auftritte und kann für Abschlussfähigkeiten ausgegeben werden. |
| Dramatic Momentum | Aufgebaut durch normale Aktionen und vor allem von dramatischen Klassen genutzt. |
| Broadcast Energy | Technisches Energiebudget, das pro Runde regeneriert. |
| Interference | Negative Störung; bestimmte Signalwesen setzen Interferenz als begrenzten Vorteil und teilweise als Kosten ein. |

Jede Figur hat Signal Strength, Focus, Audience Rating und Interference;
die berufliche Spezialisierung ergänzt Dramatic Momentum oder Broadcast
Energy. Alle Ressourcen haben obere und untere Grenzen. Normale Aktionen
bleiben auch bei vollständig entladenem Signal legal. Kein Signalverlust
löscht einen Charakter oder verändert dessen dauerhafte Identität.

### Programmphase

Die gesamte genehmigte Regeldefinition ist Teil des Battle-Snapshots.
28 Szenen verfügen über einen festen endlichen Ablauf mit sechs
Programmabschnitten; der Start hängt vom Schauplatz ab. Der Übergang
geschieht an vorhersehbaren Runden (1, 4, 6, 10, 14, 18), nicht durch
Echtzeit. Eine Phase kann durch eine passende Fähigkeit zeitlich begrenzt
beeinflusst werden. Jede aktive Regel dauert höchstens vier Runden, maximal
zwei Regeln sind gleichzeitig aktiv, und einzelne Regelaktivierungen sind
auf drei pro Kampf begrenzt. Es gibt keine rekursive Aufrufschleife.

Zwölf Formate (jeweils eine allgemeine Regel und eine kleine Zusatzregel
für kompatible Klassen): Morning News, Saturday Morning Cartoons,
Commercial Block, Action Movie, Late-Night Horror, Sports Broadcast,
Science Documentary, Daytime Drama, Music Special, Emergency Broadcast,
Technical Interruption und Test Pattern. Die grundlegende Formatregel
wirkt auf beide Seiten. Beispielsweise unterstützt eine Werbephase
Ressourcenerholung und Schutz; Silence-Effekte werden vorübergehend
unterdrückt und die Phase dauert zwei Runden. Science Documentary erhöht
Präzision, Action Movie stärkt Angriffe. Emergency Broadcast stabilisiert
die Übertragung.

Sechs zusätzliche, statische Szeneneinflüsse (z. B. Rauschwelle oder
Kontinuitätssprung) sind nicht mit der dynamischen Programmphase zu
verwechseln. Sie haben in zwölf passenden Szenen einen begrenzten
symmetrischen Einfluss auf beide Seiten.

### Publikum

Acht Zuschauerprofile besitzen jeweils unterschiedliche bevorzugte
Aktionsarten und Klassen. Eine passende Aktion gibt 1–2 individuelle
Rating-Punkte; die A/B-Anzeigen zeigen den Durchschnitt der ursprünglichen
Teammitglieder als Prozent. Beschwörungen, zusätzliche Aktionen, Warten und
einfache Standardangriffe erhalten keine Punkte. Dieselbe Fähigkeit innerhalb
der letzten zwei Runden kostet einen Punkt statt weiterer Begeisterung.
Pro Figur und Runde wird höchstens eine Aktion gewertet. Downed Figuren
zählen für den Teamdurchschnitt als null; Beschwörungen werden ignoriert.
Ein voll aufgefüllter Pool bleibt vollständig begrenzt.

Alternative Missionsziele können die Zuschauerbegeisterung als eigenständige
Bedingung verwenden. Drei gewaltfreie optionale Studioaktionen
(Originalsegment, Interview, Requisitenvorführung) stehen dabei auch auf
niedrigem Rang bereit. Sie kosten AP und unterliegen denselben
Wiederholungsgrenzen. Unter Umständen genügt die vollständige Erfüllung
des Missionsziels, während alle Beteiligten noch HP besitzen. Das
Verhandlungs-/Bewertungssystem ist davon getrennt und verwendet bei
explizit gewaltfreien Szenarien keine Kampfschadensmechanik.

## Optional wiederverwendbare Engine-Konfiguration

Andere Module müssen keinerlei neue Konfiguration übernehmen. Innerhalb
von content/combat_rules.json sind die folgenden optionalen Felder
hinzugekommen:

- encounter.default_scene – vorhandene Szene als Standard, wenn keine
  Szene vorgegeben wurde.
- encounter.replace_active_on_layer – bei monotone Programmwechseln
  bisherige Regeln beenden.
- encounter.signal_resource – definierte positive Signalressource für
  begrenzte Präzisions-/Resistenzmodifikatoren.
- encounter.group_stability_affinity – Gruppen (network in Last Broadcast)
  können eine stabile/instabile Affinität definieren.
- encounter.audience – vorhandene Ressource, eine begrenzte Liste
  Zuschauerprofile, deren erlaubte Effektarten/Klassen, ein Standardprofil
  und Zuordnung von vorhandenen Regeln zu Profilen.
- operations.opt_in – aktiviert Operationszustand nur bei ausdrücklich
  gewählten Missionen; gewöhnliche Kämpfe behalten alle regulären
  Fähigkeiten, aber keine allgemeinen Operationsaktionen.
- operations.rating_resource – muss genau der konfigurierten
  Audience-Ressource entsprechen; dann ist die Zielart rating_at_least
  (1–100 Prozent) verfügbar, optional mit Mindestzahl abgeschlossener
  Runden. Kein Verhandlungsmodus für dieses technische taktische Ziel.

Beispiel für ein alternatives Ziel in einer Missionsdefinition:

    {"conditions":{"operations":{"logic":"all","allow_defeat":false,
    "mission_type":"social","objectives":[
     {"id":"collect_audience","name":"Audience Rating","kind":"rating_at_least",
      "target":40,"rounds":2}
    ]}}}

Temporäre Darstellungsformen verwenden die vorhandene Battle-Form-Engine.
Die Figur erhält begrenzte Statuseigenschaften und bei einem bereits
generierten passenden Bild optional eine andere Darstellung. Modelle,
Identität und Basisspielwerte der Figur werden nicht überschrieben.
Ein fehlendes alternatives Portrait behält das vorhandene Bild.
Gastfiguren haben eine Dauer von zwei Runden; höchstens drei sind
gleichzeitig pro Team erlaubt, höchstens eine pro Besitzer und insgesamt
acht pro Team bzw. zwei pro Besitzer. Kopierte Fähigkeiten können
keine weiteren Kopier-, Beschwörungs- oder Wiederholungsaktionen erzeugen;
eine Zusatzaktion pro natürlichem Zug wird bereits durch die Engine begrenzt.

## Prüfungen

- tests/test_last_broadcast_combat.py enthält tatsächliche Spielzustands-
  und Validierungsprüfungen, keine statistische Ersatzsimulation.
- tests/balance_last_broadcast.py simuliert reguläre Kämpfe gespiegelt
  über 6 Ränge, 30 Klassen, kompatible Existenzformen und Programmszenen.
- tests/probe_last_broadcast_abilities.py prüft jede definierte Fähigkeit
  in einem tatsächlichen Battle-Zustand, ohne echte Profilbelohnungen.
- Echtes FLUX oder LLM wird von der Kampfsimulation nicht aufgerufen.
