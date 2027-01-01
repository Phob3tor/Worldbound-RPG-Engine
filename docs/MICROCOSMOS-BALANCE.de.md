# Microcosmos – reproduzierbarer Balancing-Test

**10.000 tatsächlich ausgeführte, vollständige RPG-Engine-Kämpfe**, zusätzlich 45 tatsächliche Gleichheitsprüfungen der reinen Memoisierung (nicht in der geforderten Zahl).
Seed: 1902027. 4578 unterschiedliche Ausgangsaufstellungen, 4661 konkrete legale Charakterprototypen, 256 Morphologie-/Grundtypvarianten, 16 Spielgruppen, 24 Klassen. Ausführungszeit 308.9 Sekunden mit 5 Worker-Prozessen.

Diese Auswertung untersucht ausschließlich fiktionale, abstrakte Zahlen und Aktionen eines rundenbasierten Sammel-RPG. Sie ist keine Simulation realer Mikroorganismen, Erkrankungen, Verbreitungswege, biologischer Fitness oder medizinischer Eingriffe. Die biologisch inspirierten Gruppennamen sind lediglich die Spielkategorien.
Jede Aufstellung wurde tatsächlich mit der Engine-KI und identischem Seed auf beiden Seiten gespiegelt. Die einzige Beschleunigung besteht aus kurzlebiger Memoisierung reiner KI-Bewertungen und identischer initialer Kampfeinheiten. Vollständige Zustände einschließlich Ressourcen und temporärer Unterstützungseinheiten wurden vorab unbeschleunigt gegen die beschleunigten Ergebnisse verglichen; Zeitstempel allein wurden ausgeklammert. Es wurden weder errechnete Ergebnisse hochgerechnet noch Kämpfe als abgeschlossen gezählt, die den Endzustand nicht erreichten.

| Teamgröße | Kämpfe |
|---|---:|
| 1v1 | 3278 |
| 2v2 | 4810 |
| 3v3 | 1658 |
| 5v5 | 254 |

## Szenarien und Beendigung

| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |
|---|---:|---:|---:|---:|---:|---:|
| evolution | 900 | 272 | 189 | 439 | 54,61 % | 39.069 |
| matched_class | 1400 | 677 | 663 | 60 | 50,50 % | 22.686 |
| matched_group | 1300 | 626 | 583 | 91 | 51,65 % | 22.932 |
| random | 2600 | 1290 | 1236 | 74 | 51,04 % | 22.353 |
| rank | 600 | 57 | 542 | 1 | 9,58 % | 21.17 |
| resource | 900 | 380 | 379 | 141 | 50,06 % | 31.89 |
| skill_probe | 600 | 251 | 253 | 96 | 49,83 % | 33.087 |
| symbiosis_off | 400 | 170 | 190 | 40 | 47,50 % | 26.945 |
| symbiosis_on | 400 | 168 | 197 | 35 | 46,38 % | 26.93 |
| temporary_support | 900 | 503 | 246 | 151 | 64,28 % | 32.241 |
Durchschnitt 26.668 Runden; Median 25.0; 95. Perzentil 45; maximal 45; 1128 Remis an der fest konfigurierten Rundengrenze. 896.192 tatsächliche ausgeführte Fertigkeits-/Basisaktionen. Jeder gezählte Kampf endete vollständig. Remis am Rundenlimit sind endliche Ergebnisse, keine Endlosschleifen.

## Klassenrollen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| phagocyte | 876 | 515 | 324 | 37 | 60,90 % | 84 / 77,38 % |
| structural_defender | 1952 | 890 | 672 | 390 | 55,58 % | 128 / 75,78 % |
| regenerator | 1396 | 677 | 544 | 175 | 54,76 % | 136 / 58,46 % |
| membrane_guardian | 2206 | 885 | 675 | 646 | 54,76 % | 164 / 73,78 % |
| cellular_juggernaut | 1014 | 501 | 409 | 104 | 54,54 % | 114 / 73,68 % |
| spore_defender | 856 | 387 | 326 | 143 | 53,56 % | 72 / 59,03 % |
| micro_predator | 852 | 424 | 365 | 63 | 53,46 % | 84 / 59,52 % |
| evolutionary_specialist | 2232 | 1064 | 957 | 211 | 52,40 % | 166 / 54,22 % |
| membrane_breaker | 822 | 421 | 382 | 19 | 52,37 % | 74 / 52,70 % |
| osmotic_guardian | 2028 | 898 | 812 | 318 | 52,12 % | 128 / 51,56 % |
| biofilm_guardian | 1484 | 573 | 524 | 387 | 51,65 % | 106 / 68,87 % |
| cellular_trickster | 1270 | 631 | 608 | 31 | 50,91 % | 92 / 50,00 % |
| colony_architect | 1664 | 717 | 688 | 259 | 50,87 % | 104 / 40,87 % |
| adaptive_survivor | 1682 | 655 | 627 | 400 | 50,83 % | 146 / 63,01 % |
| chemotroph | 1756 | 759 | 799 | 198 | 48,86 % | 124 / 34,68 % |
| replicator | 2020 | 870 | 918 | 232 | 48,81 % | 88 / 37,50 % |
| cellular_scout | 2170 | 940 | 1026 | 204 | 48,02 % | 164 / 34,45 % |
| signal_disruptor | 1764 | 751 | 855 | 158 | 47,05 % | 90 / 35,56 % |
| energy_harvester | 2168 | 899 | 1072 | 197 | 46,01 % | 146 / 47,60 % |
| nutrient_specialist | 1980 | 835 | 1020 | 125 | 45,33 % | 122 / 33,20 % |
| molecular_controller | 1846 | 768 | 948 | 130 | 45,12 % | 128 / 30,47 % |
| dormant_specialist | 1248 | 372 | 512 | 364 | 44,39 % | 104 / 18,27 % |
| symbiont | 1892 | 769 | 984 | 139 | 44,32 % | 142 / 32,39 % |
| phototroph | 1106 | 430 | 584 | 92 | 43,04 % | 94 / 36,17 % |

## Fiktionale Spielgruppen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| immune_cells | 2274 | 1099 | 878 | 297 | 54,86 % | 174 / 52,87 % |
| microfauna | 2626 | 1275 | 1061 | 290 | 54,07 % | 168 / 60,71 % |
| archaea | 2126 | 931 | 875 | 320 | 51,32 % | 168 / 52,68 % |
| microfungi | 2514 | 1097 | 1037 | 380 | 51,19 % | 152 / 50,33 % |
| bacteria | 2742 | 1206 | 1162 | 374 | 50,80 % | 176 / 62,50 % |
| amoeboids | 2364 | 1063 | 1052 | 249 | 50,23 % | 170 / 51,76 % |
| ciliates | 2166 | 991 | 992 | 183 | 49,98 % | 148 / 55,41 % |
| colonial_organisms | 2444 | 1037 | 1046 | 361 | 49,82 % | 170 / 48,53 % |
| bacteriophages | 2072 | 861 | 873 | 338 | 49,71 % | 158 / 50,95 % |
| cyanobacteria | 2528 | 1077 | 1100 | 351 | 49,55 % | 166 / 45,48 % |
| microalgae | 2514 | 1010 | 1051 | 453 | 49,18 % | 156 / 44,87 % |
| diatoms | 2798 | 1176 | 1254 | 368 | 48,61 % | 146 / 40,07 % |
| spore_forms | 2348 | 979 | 1062 | 307 | 48,23 % | 168 / 32,44 % |
| flagellates | 2614 | 1090 | 1226 | 298 | 47,40 % | 154 / 48,70 % |
| symbiotic_collectives | 2234 | 938 | 1055 | 241 | 47,38 % | 170 / 49,71 % |
| viruses | 1920 | 801 | 907 | 212 | 47,24 % | 156 / 51,28 % |

## Seltenheitsränge

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 172 | 90 | 81 | 1 | 52,62 % | 172 / 52,62 % |
| 6 | 11608 | 3997 | 3757 | 3854 | 51,03 % | 256 / 96,88 % |
| 4 | 8056 | 3547 | 3551 | 958 | 49,98 % | 172 / 48,84 % |
| 5 | 432 | 168 | 170 | 94 | 49,77 % | 172 / 49,42 % |
| 3 | 9320 | 4554 | 4652 | 114 | 49,47 % | 256 / 30,86 % |
| 1 | 8696 | 4275 | 4420 | 1 | 49,17 % | 172 / 7,85 % |
Score = (Siege + ½ Remis) / Auftritte. Gemischte Teamstatistiken sind durch Stichproben und Zusammensetzung beeinflusst; die kontrollierten Fokusvergleiche halten Klasse bzw. Grundtyp, Rang, Level und Begleiter so weit wie möglich gleich. Supportrollen werden im 1v1 zwangsläufig anders bewertet als im Team; ein niedriger Score ist zunächst ein Prüfhinweis, kein Nachweis einer nutzlosen Klasse.

## Abstrakte Sekundärressourcen

10.000 Kämpfe mit Ressourcenpools; 38.284 anfängliche Einheiten mit Pools; 1.076.115 tatsächliche Änderungen. 4.242 Transfer-Versuche, davon 3.774 erfolgreiche Transfers in 1.364 Kämpfen. Jeder erfolgreiche Transfer wurde direkt vor/nach der echten Engine-Operation auf Erhaltung der übertragenen Spielpunkte geprüft. Alle erreichten Ressourcenwerte lagen innerhalb ihres autoritativen Maximums.
| Ressourcen-ID | Maximal beobachteter Spielwert | Größte Kapazität | Erzeugt/erhalten | Verbrauch/Abzug | Übertragene Spielpunkte |
|---|---:|---:|---:|---:|---:|
| cellular_energy | 11 | 11 | 437.674 | 337.728 | 1.989 |
| nutrients | 11 | 11 | 272.197 | 161.185 | 2.194 |
| structural_integrity | 11 | 11 | 468.320 | 363.593 | 2.613 |
Höchster einzelner Transfer: 2 Spielpunkte. 51.447 bezahlte Unterhalteffekte, 116 wegen fehlender Ressourcen beendete Statuseffekte. Die Summen zählen reale Spielereignisse, keine biologischen Mengen; interne Transfers werden bei Quelle und Empfänger korrekt als Abzug bzw. Zugang erfasst.
Kontrollierter Ressourcentransfer-Loadoutvergleich: 900 Kämpfe, Transferseite Score 50,06 %. Die Vergleichsgruppe verwendet dieselbe Charaktergrundlage, aber alternative legale Fähigkeiten ohne den getesteten Transfereffekt. Nicht jede ausgerüstete Fähigkeit wird zwangsläufig von der KI gewählt.

## Temporäre Kampfeinheiten

In 952 Kämpfen entstanden temporäre RPG-Unterstützungseinheiten; 2.435 tatsächliche Erzeugungsversuche, 0 ohne neue Einheit. 0 Versuche durch bereits temporäre Einheiten. Alle erzeugten Einheiten hatten keine persistente Roster-ID.
Konfigurierte Obergrenzen: {'max_per_team': 3, 'max_per_owner': 1, 'max_total_per_team': 9, 'max_total_per_owner': 3}. Höchste beobachtete Anzahl gleichzeitig aktiv je Team: 2; je Erzeuger: 1; kumulativ je Team: 6; je Erzeuger: 3; maximale verbleibende Lebensdauer: 2 Spielschritte gemäß Template. Diese Grenzen wurden während tatsächlicher Erzeugung, Entfernung und an jedem Kampfende geprüft.
| Temporäres RPG-Template | Erzeugte Einheiten |
|---|---:|
| balance_fragment | 147 |
| colony_mosaic | 240 |
| coordination_token | 691 |
| glimmer_mote | 811 |
| guard_fragment | 213 |
| integrity_mote | 10 |
| reserve_mote | 119 |
| symbiotic_token | 204 |
| Endgrund | Einheiten |
|---|---:|
| defeated | 519 |
| expired | 1854 |
| owner_defeated | 5 |
Kontrollierter Vergleich desselben Charakters mit temporärer Hilfsfähigkeit gegen legales alternatives Loadout: 900 Kämpfe, Score der Seite mit Hilfsfähigkeit 64,28 %. Endlichkeit und Beschränkung sind Eigenschaften der abstrakten Spielmechanik.

## Optionale Entwicklungspfade

Jedes kontrollierte Paar nutzte dieselbe Grundidentität, dieselbe Stufe und dieselbe investierte Spielpunktmenge, aber alternative tatsächlich gültige Pfade im bestehenden Entwicklungssystem. Jeder Knoten wurde über die echte Freischaltfunktion mit Voraussetzungen aktiviert, keine frei erfundenen Statistiken.
| Entwicklungspfad | Auftritte | Siege | Niederlagen | Remis | Score | Gleiches Punktebudget |
|---|---:|---:|---:|---:|---:|---|
| Offensive · Adaptive Force | 374 | 118 | 88 | 168 | 54,01 % | 60 |
| Environment · Prismatic Shell | 160 | 40 | 32 | 88 | 52,50 % | 60 |
| Defensive · Resilient Envelope | 370 | 96 | 83 | 191 | 51,76 % | 60 |
| Resource · Radiant Reserve | 86 | 18 | 15 | 53 | 51,74 % | 60 |
| Support · Renewal | 376 | 103 | 97 | 176 | 50,80 % | 60 |
| Colony · Collective Form | 64 | 12 | 19 | 33 | 44,53 % | 60 |
| Mobility · Swift Motion | 370 | 74 | 127 | 169 | 42,84 % | 60 |

## Symbiose und Teambeziehungen als Spielboni

Dieselben kompatiblen Teams und Seeds mit einer gültig entwickelten Beziehung bzw. ohne diese Beziehung: 400 Kämpfe mit, 400 ohne; Score der Beziehungsseite 46,38 % vs. 47,50 %, Differenz -1.12 Prozentpunkte. Andere Teamsynergien blieben in beiden Armen aktiv. Der Vergleich misst den kompletten regulären Spielbonus aus Beziehung/Symbiose, nicht isoliert einen biologischen Effekt.
Tatsächlich aufgelöste Beziehungstypen: Symbiosis: 400.
Maximale beobachtete einzelne Beziehungsmodifikatoren: attack: +0.030, defense: +0.030, hp: +0.030, initiative: +0.040.
Maximale kombinierte Teamsynergie-Modifikatoren: accuracy: +0.030, attack: +0.043, crit: +0.030, defense: +0.071, evasion: +0.030, healing: +0.043, hp: +0.030, initiative: +0.097, resistance: +0.030, status_accuracy: +0.043, status_resistance: +0.048.
Tatsächlich ausgelöste allgemeine RPG-Statuskombinationen: 3.652.

## Fähigkeitsbibliothek und Nutzungsabdeckung

406 aktive und 98 passive Fähigkeiten. 406 aktive Skills erschienen in legalen Start-Loadouts, 404 tatsächlich gewählt. Basisschlag: 487.972 Aktionen; Warten: 0.
Nie ausgewählt trotz mindestens 20 Loadout-Auftritten: 0. Seltener exponiert und nicht verwendet: 2. Nicht in dieser Stichprobe erschienen: 0.
Ein nie gewählter Skill ist ein Hinweis auf die untersuchte KI-/Kampfsituation, nicht automatisch für menschliche Spieler nutzlos. Passive Fähigkeiten werden nicht als KI-Auswahl gewertet.
Für alle gezielten aktiven Fähigkeitsproben konnte eine legale Figur gefunden werden.

## Reproduzierbarkeit und Grenzen

`PYTHONPATH=backend python tests/balance_microcosmos.py --workers 5`
Content SHA-256: `aba1ad653cc2212849e9a6f62817945ea9c499644f99b5c8771702217e9456ba`.
Mechanikdatensatz SHA-256: `97f6ffdd7266e13af620c3e76e0cdb49b2d4852d7714116b9e945a2ef195823d`.
Engine-Mechanikquellen SHA-256: `6165192b1ea854864aa77e383688dffe17d3db298a823b072813290cb4232527`.
Quellen nach dem Lauf SHA-256: `bedd3922904e73d670cf93a53d2c242ab0e1a6ae61cb7094e960d9abb5550d24`; der Hauptlauf verwendete den eingefrorenen Ausgangsstand. Etwaige Änderungen werden im Releasebericht separat untersucht.
Vollständige maschinenlesbare Messdaten: `docs/microcosmos-balance.json`. Lokale FLUX-/LLM-Inferenz und medizinische oder naturwissenschaftliche Prozesse sind ausdrücklich nicht Bestandteil dieser abstrakten Spielprüfung.

## Befunde und nächste Balancing-Schritte

Die Ergebnisse beziehen sich ausschließlich auf das RPG und seine KI. Keiner dieser Werte ist eine Aussage über echte Organismen oder reale Vorgänge.

- **Kampflänge:** Alle 10.000 Kämpfe beendeten sich; 1.128 (11,28 %) endeten regelkonform als Remis an der Grenze von 45 Runden. Die Engine setzt ab Runde 10 symmetrischen Druck ein (Schadensfaktor bis 1,85; Erholungsfaktor bis 0,20). Der auffälligste Anteil entfällt auf den hochstufigen, gleich budgetierten Entwicklungspfadvergleich (439/900 = 48,78 % aller Vergleiche dieser Art); in den 2.600 bewusst gemischten zufälligen Kämpfen sind es 74 (2,85 %). Auftrittsbezogen endeten 33,20 % der Rang-6-Charakterbeteiligungen remis, gegenüber 11,89 % auf Rang 4 und 1,22 % auf Rang 3. Diese Auftrittszahlen sind keine unabhängigen Kämpfe. Deshalb sollte eine spätere kleine, modulbezogene Anpassung zunächst nur sehr lange Kampfverläufe adressieren (beispielsweise stärkeren Spiel-Rundendruck ab Runde 30), statt die normale Kampfphase pauschal zu beschleunigen.
- **Rollen:** Im kontrollierten Klassenvergleich zeigen die defensiven RPG-Rollen `phagocyte` (77,38 %, n=84), `structural_defender` (75,78 %, n=128), `membrane_guardian` (73,78 %, n=164) und `cellular_juggernaut` (73,68 %, n=114) eine deutliche Spielstärke. Am unteren Ende liegen `dormant_specialist` (18,27 %, n=104), `molecular_controller` (30,47 %, n=128), `symbiont` (32,39 %, n=142) und `nutrient_specialist` (33,20 %, n=122). Die Kontrollauswertung enthält Einzel- sowie Teamkämpfe. Vor einer Änderung an den RPG-Attributen sollte ein eigener rollenbasierter Teamtest prüfen, ob KI-Supportbewertung oder die reine Einzelkampfleistung den Abstand erklärt.
- **Fiktionale Gruppen:** Die gemischten Gesamtwerte liegen zwischen 47,24 und 54,86 %. Kontrollierte Werte sind breiter gestreut (32,44–62,50 %), weil nur kompatible Rollen und nicht alle Gruppen dieselben Rollenkombinationen besitzen. Aus diesem Versuch folgt keine Empfehlung, eine ganze fiktionale Gruppe zu stärken oder abzuwerten.
- **Rang:** Der kontrollierte Rangvergleich bestätigt deutliche Vorteile hochrangiger Spielfiguren (Rang 6: 96,88 % Score, gegenüber Rang 1: 7,85 %, über unterschiedliche kontrollierte Paarungen); der getrennte deterministische Test bestätigt, dass die Grundidentität nicht den gezogenen Rang bestimmt. Die höheren Ränge bleiben damit als seltene Spielbelohnungen relevant.
- **Ressourcen:** 50,06 % Score gegenüber dem alternativen Loadout bei identischer Figur; kein Anzeichen eines dominanten oder unbeschränkten Spielpunkt-Kreislaufs. Alle 3.774 erfolgreichen Transfers konservierten die tatsächlichen Spielpunkte. Die sehr häufigen regulären Änderungen und Unterhaltsaktionen sollen zunächst unverändert bleiben.
- **Temporäre Hilfseinheiten:** Das geprüfte Loadout gewann mit 64,28 % deutlich häufiger als das alternative bestehende Loadout. Die Obergrenzen hielten (null rekursive Erzeugungen; höchstens zwei gleichzeitig pro Team, eine pro Erzeuger); die Spielbalance empfiehlt sich für einen späteren gezielten Vergleich einzelner Rollen und Support-Aktionskosten, nicht für eine Erhöhung dieser Obergrenzen.
- **Optionale Entwicklungsentscheidungen:** Zwischen den getesteten Pfaden fällt `Mobility · Swift Motion` mit 42,84 % gegenüber `Offensive · Adaptive Force` (54,01 %) auf. Ein gezielter Spieltest des Mobilitätspfads in 3v3/5v5 wäre aussagekräftiger als eine pauschale Attributerhöhung. Das gemeinsame Budget wurde über die echte Freischaltlogik eingehalten. `Colony · Collective Form` mit 44,53 % ist bei nur 64 Auftritten ein schwächerer Hinweis.
- **Beziehungs- und Synergiebonus:** Die 400 gepaarten an/aus Kontrollkämpfe zeigen keinen nachweisbaren Sieg-Vorteil (+Bonusseite bei aktivierter Beziehung 46,38 %, ohne Beziehung 47,50 %). Dies bedeutet nicht, dass die Boni fehlen: die tatsächliche Modifikatorauflösung sowie das Start-HP wurden separat verifiziert. KI-Zielreihenfolge und Aktionsentscheidungen sind nichtlinear. Den RPG-Bonus zunächst nicht erhöhen, um ein einzelnes Stichprobenergebnis auszugleichen.
- **KI-Fähigkeiten:** 404 von 406 aktiven Fähigkeiten wurden tatsächlich gewählt, alle 406 legal bereitgestellt. Nur `Return to Function` (6 Loadout-Auftritte) und `Integrity Reserve` (2) blieben ungenutzt; ihre spezifischen Auslösebedingungen sollten separat getestet werden. Kein Skill mit mindestens 20 Expositionen blieb ungenutzt.

### Technische Validierung

Zusätzlich bestanden sieben gezielte Tests in `tests/test_microcosmos_balance.py` im finalen korrigierten Stand. Sie prüfen 256 tatsächlich erzeugte Varianten und 24 Klassen, unabhängige Rangziehung und Promotion, legale Freischaltung von Entwicklungspfaden mit Attributgrenzen, konservierte Spielpunktübertragung und idempotente Rundenregeneration, tatsächliche Hilfseinheiten-Grenzen/Lebensdauer/keine Rekursion, kompatible Beziehungen und tatsächliche Start-HP-Auswirkung sowie Ausrüstungs-/Ressourcenregeln. Vor dem gezählten Hauptlauf wurden ein fehlender Ressourcenpool bei Klassen und die tatsächliche Anwendung des optionalen HP-Beziehungsbonus korrigiert; frühere Probeläufe zählen nicht zu den 10.000 Kämpfen.

Die nach Beginn des eingefrorenen Hauptlaufs vorgenommene rein technische Änderung in `rpg.foundation` ersetzt für dieselbe Namenskonfiguration eine kopierende Abfrage durch den bereits vorhandenen Nur-Lesezugriff. Zufallsauswahl, Regelwerte und Spielberechnung bleiben identisch; der neue Quellenfingerabdruck ist oben angegeben. Es wurde keine nachträgliche Balancing-Änderung aus diesen Zahlen vorgenommen.

### Separater Kontrolltest: defensive Spiegelteams

120 weitere vollständig ausgeführte Kämpfe (Seed 1902108), **nicht** in den 10.000 enthalten. Beide Seiten hatten je Vergleich dieselbe Klassenliste und dasselbe Level/Rang-Niveau, aber jeweils konkrete unterschiedliche legale Figuren. Je Zelle fünf gespiegelte Aufstellungen (10 Kämpfe). Defensive Teams enthielten ausschließlich Tank-/Heilrollen; gemischte Teams enthielten Schadensrolle, bei mehr als einer Figur auch Tank-/Heilrolle, und bei mindestens drei Figuren eine weitere Support-/Kontrollrolle. Bei 1v1 ist die gemischte Stichprobe deshalb ein Vergleich reiner Schadensrollen. Die Stichprobe ist absichtlich extrem zusammengesetzt, nicht repräsentativ für alle Teams.

| Teamgröße | Rang / Level | Defensiv: Limitremis / 10 | ∅ Runden | Gemischt: Limitremis / 10 | ∅ Runden |
|---|---|---:|---:|---:|---:|
| 1v1 | 4 / 43 | 0 | 35,8 | 0 | 18,8 |
| 1v1 | 6 / 80 | 2 | 39,4 | 0 | 23,4 |
| 3v3 | 4 / 43 | 10 | 45,0 | 0 | 28,0 |
| 3v3 | 6 / 80 | 10 | 45,0 | 2 | 36,8 |
| 5v5 | 4 / 43 | 8 | 44,8 | 0 | 31,0 |
| 5v5 | 6 / 80 | 10 | 45,0 | 2 | 42,6 |

**40/60 (66,67 %) defensive gegenüber 4/60 (6,67 %) gemischten Spiegelkämpfen endeten an der festen Grenze.** Bei defensiven 3v3/5v5 sind es 38/40 (95 %). An sämtlichen 44 tatsächlichen Limitremis stand der symmetrische Druck bereits auf dem konfigurierten Maximum (Faktor 1,85 Schaden und 0,20 Erholung). Somit ist die verbleibende Leistungslücke nicht bloß ein verspäteter Beginn der Druckmechanik; bei defensiven Spiegelteams wäre eine eng begrenzte späte Skalierung des RPG-Schadens bzw. Begrenzung wiederholter Schutz-/Erholungsaktionen ein konkreter Kandidat für einen späteren erneuten Balancing-Lauf. Die aktuellen Kampfregeln blieben unverändert. Kein unendlicher Kampf und keine Verletzung der Ressourcengrenzen oder Hilfseinheiten-Limits wurde festgestellt.

Reproduktion: `PYTHONPATH=backend python tests/balance_microcosmos_defense_control.py`. Vollständige Zusatzmessdaten: `docs/microcosmos-defense-control.json`. Der Mechanik- und Inhaltsfingerabdruck stimmt exakt mit dem Hauptlauf überein; der Enginequellfingerabdruck entspricht dem dokumentierten rein technischen Endstand. Hinzu kommen sechs weitere vollständige Cache-Gleichheitskämpfe, ebenfalls nicht zur geforderten Zahl gezählt.
