# Arcane Realms: dokumentiertes Start-Balancing

Die Tabellen zeigen **Siege / Niederlagen / Unentschieden** aus tatsächlich abgeschlossenen, automatisch ausgetragenen Gefechten mit der generischen Worldbound-Kampfengine. Keine vorhergesagten oder aus Charakterleveln geschätzten Resultate. Es handelt sich um synthetische Spielcharaktere, nicht um Aussagen über reale Völker oder Kulturen.

Insgesamt **352 automatisierte Gefechte**:
- 164 Ausgangstest (64 Volks-, 80 Klassen-, 20 Progressionskämpfe), durchschnittlich 32.82 Runden.
- 84 gezielte Paarwiederholungen nach der ersten Kalibrierung, durchschnittlich 30.19 Runden.
- 60 gezielte Schlusswiederholungen nach der zweiten Kalibrierung, durchschnittlich 31.77 Runden.
- 4 Zusatzkämpfe: identische Rang-4-Teams mit und ohne legal erworbene Entwicklungsinvestition.
- 40 zusätzliche, unabhängig gewählte Paarungen zu den noch auffälligen Gruppen (24 Klassen- und 16 Volksgefechte), durchschnittlich 27.75 Runden.

Neben den Stichproben wurden alle 350 Fähigkeiten (einschließlich passiven Effekten und Beschwörungen) einzeln in der echten Engine aktiviert/geprüft. Alle abgeschlossenen Kämpfe erfüllten die programmierten Grenzen für LP, Aktionspunkte, zusätzliche Kampfressourcen, Wiederbelebungen und Rundenzahl.

## Volks- und Teamvergleich

Drei Klassen, die beiden Völkern zugänglich sind, mit identischen Grundseeds; die Paarung wird in beiden Spielfeldrichtungen wiederholt. Individuelle Resistenzen, Volksformation, erlaubte Volksfähigkeiten, getragene Affinitäten sind beabsichtigte Unterschiede. Ring-Stichprobe von 32 Paarungen, acht Partien pro Volk im Ausgangstest. Keine repräsentative Ladder-Simulation.

| Volk | Ausgangstest (8) | Wiederholung | Schlusswiederholung |
|---|---:|---:|---:|
| Menschen | 1 / 5 / 2 | 1 / 7 / 0 | 2 / 6 / 0 |
| Hochelfen | 3 / 5 / 0 | 4 / 0 / 0 | 4 / 0 / 0 |
| Dunkelelfen | 5 / 3 / 0 | 3 / 1 / 0 | – |
| Waldelfen | 2 / 6 / 0 | 3 / 5 / 0 | 1 / 1 / 0 |
| Zwerge | 5 / 2 / 1 | 1 / 1 / 0 | – |
| Orks | 5 / 1 / 2 | 4 / 0 / 0 | 4 / 0 / 0 |
| Goblins | 1 / 7 / 0 | 0 / 8 / 0 | 0 / 8 / 0 |
| Trolle | 6 / 2 / 0 | 6 / 2 / 0 | 2 / 0 / 0 |
| Untote | 2 / 3 / 3 | 1 / 3 / 0 | – |
| Drachenvolk | 4 / 3 / 1 | 2 / 0 / 0 | 2 / 0 / 0 |
| Echsenvolk | 4 / 2 / 2 | 0 / 2 / 0 | – |
| Feenwesen | 6 / 2 / 0 | 6 / 2 / 0 | 2 / 2 / 0 |
| Infernalwesen | 4 / 4 / 0 | 2 / 2 / 0 | – |
| Himmelswesen | 5 / 1 / 2 | 2 / 0 / 0 | 1 / 1 / 0 |
| Elementarwesen | 1 / 7 / 0 | 1 / 7 / 0 | 3 / 5 / 0 |
| Konstrukte | 2 / 3 / 3 | 4 / 0 / 0 | 3 / 1 / 0 |

Nur Paarungen mit den gezielt angepassten Völkern wurden in den Wiederholungen ausgetragen. Daher sind nicht alle Spalten für alle Völker acht Partien groß; der Nenner ergibt sich aus der Summe der jeweiligen Zeile. Derselbe Seed und dieselben Rollen werden für diese ausgewählten Paarungen beibehalten.

Erste Kalibrierung: moderat stärkere Formationsboni für Menschen, Goblins, Elementarwesen und Waldelfen; etwas schwächere Formationsboni für Trolle und Feenwesen. Keine Änderung der individuellen körperlichen Eigenschaften, des Geschlechtsverhältnisses oder der Resistenzbasis als künstlicher Ausgleich. In der zweiten Kalibrierung wurden die charakteristischen Fähigkeiten der Menschen (Schutzschild beim Banner), Goblins (mehr Schutz/Heilung) und Elementarwesen (verstärkter Ätherimpuls) aufgewertet. Klassen- und Beschwörungsanpassungen beeinflussen dieselben Paarungen zusätzlich.

## Klassenvergleich im gemischten Team

Eine andere Fokusklasse bei zwei unveränderten Begleitrollen, gemeinsame zulässige Volkszugehörigkeit, gleicher Seed. 40 Klassenpaarungen in beiden Richtungen. Damit wird nicht der Zweikampfwert einer Klasse, sondern ein kleiner Stichprobenwert ihres Beitrags zu einer gemischten Gruppe beobachtet.

| Klasse | Ausgangstest (8) | Wiederholung | Schlusswiederholung |
|---|---:|---:|---:|
| Krieger | 1 / 4 / 3 | 3 / 3 / 2 | 0 / 0 / 2 |
| Paladin | 6 / 2 / 0 | 3 / 1 / 0 | 2 / 0 / 0 |
| Berserker | 4 / 2 / 2 | – | – |
| Waldläufer | 3 / 3 / 2 | 1 / 1 / 0 | 1 / 1 / 0 |
| Assassine | 3 / 2 / 3 | – | – |
| Schurke | 2 / 5 / 1 | 0 / 4 / 0 | 0 / 4 / 0 |
| Nekromant | 8 / 0 / 0 | 8 / 0 / 0 | 8 / 0 / 0 |
| Hexenmeister | 6 / 2 / 0 | 3 / 3 / 0 | 1 / 3 / 0 |
| Magier | 2 / 6 / 0 | – | – |
| Zauberer | 3 / 3 / 2 | 1 / 1 / 0 | 0 / 2 / 0 |
| Druide | 0 / 6 / 2 | 2 / 4 / 2 | 3 / 3 / 2 |
| Schamane | 2 / 6 / 0 | 2 / 2 / 0 | 2 / 2 / 0 |
| Priester | 4 / 2 / 2 | 2 / 0 / 2 | 0 / 0 / 2 |
| Todesritter | 0 / 5 / 3 | 2 / 6 / 0 | 2 / 2 / 0 |
| Barde | 0 / 6 / 2 | 1 / 7 / 0 | 1 / 7 / 0 |
| Mönch | 4 / 2 / 2 | 2 / 0 / 0 | 2 / 0 / 0 |
| Runenmeister | 4 / 0 / 4 | – | – |
| Alchemist | 2 / 2 / 4 | 0 / 2 / 2 | 0 / 2 / 2 |
| Beschwörer | 8 / 0 / 0 | 8 / 0 / 0 | 8 / 0 / 0 |
| Zauberklinge | 0 / 4 / 4 | 0 / 4 / 4 | 0 / 4 / 4 |

Die erste Kalibrierung erhöhte den Manaaufwand (3 → 4) und die Abklingzeit (+1) für häufige Beschwörungen von Nekromanten und Beschwörern. Ergänzende offensive Werte für Krieger (+7 %), Druiden (+14 %), Barden (+16 %), Todesritter (+13 %) und Zauberklingen (+12 %), kleine Druidenschutz-/Heilungs- und Bardenunterstützungsboni. Klassenrollen, eigene Fähigkeiten und Reihenfolge der Freischaltungen bleiben erhalten.

Die beiden Beschwörungsschulen gewannen zunächst und nach der ersten Anpassung alle acht Stichprobenkämpfe. Deshalb wurde in der zweiten Kalibrierung das gleichzeitige Limit pro Besitzer von zwei auf **einen** Begleiter reduziert (Teamlimit weiterhin **drei**), und für acht offensive/defensive Beschwörungsvorlagen die HP-/Angriffsrelation moderat reduziert. Damit bleiben Begleiter ein wichtiger Teil des Spiels statt zusätzlicher unbeschränkter Charaktere. Nicht alle Begleiter wurden geschwächt; Heiltotems, Baumgeister und mehrere Spezialbegleiter behielten ihre eigentliche Rolle. Die endgültigen Werte oben gelten für die letzten Stichproben, nicht als universeller Nachweis perfekter Gleichheit.

## Entwicklung, Ausrüstung und Rang

Vier echte Gefechte pro Szenario mit je fünf gemischten Rollen, Stufe 50 (außer Starter), alle legal getragenen Ausrüstungsplätze über den Ausrüstungsalgorithmus erzeugt, zwei Aufwertungen und fünf Trainingspunkte pro Attribut bei entsprechender Investition. Talentpunkte werden mit den realen Voraussetzungen ausgegeben, nicht als vorgetäuschter Statbonus gesetzt. Linkes Team wie in der Beschreibung, Seitenwechsel bei jedem zweiten Gefecht.

| Szenario | Sieg / Niederlage / Unentschieden des linken Teams |
|---|---:|
| Rang 4 gegen Rang 4, ohne Investition | 1 / 2 / 1 |
| Rang 4 gegen 6, ohne Investition | 0 / 3 / 1 |
| Rang 4 mit Ausrüstung und Training gegen 6 | 1 / 1 / 2 |
| Rang 4 mit Ausrüstung, Training und Talenten gegen 6 | 1 / 1 / 2 |
| 5 Starter auf Rang 1/Stufe 1 gegen 2 Starter | 4 / 0 / 0 |
| Identische Rang-4-Teams: mit Ausrüstung, Training und Talenten gegen ohne Investition (finale Konfiguration) | 4 / 0 / 0 |

Die stärkere Ausrüstung und Ausbildung erlaubt einem Team, trotz Rangnachteil mitzuhalten, garantiert aber keinen Sieg gegen einen höheren Rang. Der gespiegelte Gleichrangtest weist eine positive Wirkung nach; bei anderem Build, Ausrüstung, Gegnertyp und Seed können die Ergebnisse anders ausfallen.

## Unabhängige Stichprobe der auffälligen Gruppen

Die letzte gezielte Wiederholung hatte bei zwei Beschwörungsschulen weiterhin acht Siege und bei Goblins weiterhin keine Siege gezeigt. Eine zusätzlich ausgewählte, unabhängige Stichprobe mit anderen Paarungen und Seeds sollte vermeiden, die Ausreißer des kleinen Testrings voreilig als allgemeingültig zu behandeln.

| Fokus | Siege / Niederlagen / Unentschieden |
|---|---:|
| Nekromant gegen Paladin, Hexenmeister, Mönch, Berserker, Waldläufer und Runenmeister | 9 / 3 / 0 |
| Beschwörer gegen dieselben sechs Klassen | 10 / 2 / 0 |
| Goblins gegen acht andere Völker mit jeweils gemeinsam zulässigen Klassen | 6 / 9 / 1 |

Damit sind Goblin-Zusammenstellungen keineswegs grundsätzlich chancenlos. Die Beschwörungsschulen sind auch nach den Begrenzungen in der getesteten Gruppenkonfiguration weiterhin stark, aber die anderen Rollen konnten mehrere Paarungen gewinnen. Diese Restasymmetrie und die geringe Stichprobengröße sind bewusst dokumentiert; ohne deutlich größere Auswertung wird keine perfekte Balance behauptet. Beschwörung bleibt ein zentrales, aber quantitativ begrenztes Klassenmerkmal. Die zusätzlichen unabhängigen Vergleiche reproduziert `tests/balance_arcane_broad.py`.

## Grenzen und Wiederholung

Die Zahlen sind ein kontrollierter, aber kleiner Ausschnitt. Acht Beobachtungen pro Schule oder Klasse, von denen je zwei dieselbe Paarung mit Seitenwechsel bilden, reichen nicht zur robusten Schätzung einer echten Siegwahrscheinlichkeit für beliebige Builds, Level, Ränge, Gegenstände und Bossregeln. In dieser Stichprobe verbliebene schwache/starke Rollen und Völker sind in den vollständigen Tabellen sichtbar. Die beiden Kalibrierungen zielen auf grobe Ausreißer statt auf erzwungene identische Rollen; weitere Anpassungen sollten auf echten Spielerfahrungen und breiteren Stichproben folgen.

Daten: `docs/arcane-balance-results.json`. Skript: `tests/balance_arcane.py` (mit `--retest` und `--final-retest`), Standardring oder `--full` für sämtliche Paarungen. Die aktuellen Moduldateien enthalten die letzte Kalibrierung. Die Ausgangswerte lassen sich aus den protokollierten Läufen lesen, nicht allein durch Starten mit bereits kalibrierten Daten reproduzieren.
