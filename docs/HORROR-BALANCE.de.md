# Modern Horror: Balance-Audit zur Version 1.0.0

## Reproduktion und Methodik

```bash
PYTHONPATH=backend python tests/balance_horror.py --samples 2 --matched 4 --output horror-audit.json
```

Der Abschlusslauf enthält **648 echte, automatisiert ausgetragene Gefechte**
(keine vereinfachte Monte-Carlo-Schadensformel). In unterschiedlichen Paarungen
wurden feste, reproduzierbare Seeds genutzt und die Seiten A/B getauscht,
um Initiative-/ID-Gleichstände zu neutralisieren:

* 112 Fraktionsbegegnungen (alle 28 Fraktionspaare, zwei unabhängige Roster-Seeds,
  jeweils mit Seitenwechsel). Je Team drei Charaktere gleicher Klasse/Rolle
  wie im gegnerischen Team, Rang 4, Level 40. Individuelle Grundwerte und
  Loadouts können zwischen den Teams variieren.
* 264 Klassengefechte (alle 66 Klassenpaare, zwei Seeds, jeweils mit Seitenwechsel).
  **Kein Mono-Klassen-Team**: nur eine Fokusklasse unterscheidet sich, die
  zwei übrigen Rollen stimmen überein. Beide Teams erhalten möglichst die
  gleiche mit den Klassen kompatible Fraktion. Eine Kombination ohne gemeinsame
  Fraktion (z. B. Exorzist/Blutmagier) verwendet zwei legale verschiedene Ursprünge;
  dort ist die Fraktion ein zusätzlicher Einfluss.
* 48 zusätzliche Gefechte für gleichrangige gemischte Teams, Rang- und
  Investitionsunterschiede sowie die frühe Spielphase. Ausgerüstete Teams
  erhalten tatsächlich gewürfelte, kompatible Gegenstände (bis zu zwei
  Verbesserungen) und fünf Trainingspunkte je Attribut.
* 224 kontrollierte Fraktionsgefechte mit **identischen, seed-basierten
  Grundattributen und Wachstumswerten** auf beiden Seiten, gleicher Klasse,
  gleichem Rang/Level, vier Seeds je Fraktionspaar und Seitenwechsel.
  Das isoliert die Fraktionsaffinitäten besser von zufälliger Roster-Stärke.
  Die erlaubten Fähigkeiten, Statusaffinitäten und Fraktionsboni bleiben
  modulspezifisch.

Beide Mannschaften nutzen die Hard-KI. Jeder Simulationslauf prüft
Kampfabschluss innerhalb des Rundenlimits, gültige LP-/AP-Grenzen und das
Wiederbelebungslimit. Unentschieden werden gesondert gezählt.

## Ergebnisse des Abschlusslaufs

### Fraktionen

| Fraktion | Verschiedene Grundwerte: S / N / U (je 28) | Identische Grundwerte: S / N / U (je 56) |
| --- | ---: | ---: |
| Jäger | 13 / 15 / 0 | 32 / 19 / 5 |
| Vampire | 16 / 12 / 0 | 22 / 22 / 12 |
| Untote | 9 / 17 / 2 | 19 / 29 / 8 |
| Werwölfe | 16 / 12 / 0 | 22 / 18 / 16 |
| Dämonen | 13 / 15 / 0 | 27 / 25 / 4 |
| Engel | 14 / 12 / 2 | 21 / 30 / 5 |
| Killer | 13 / 15 / 0 | 25 / 25 / 6 |
| Geister | 16 / 12 / 0 | 24 / 24 / 8 |

Die breit gestreute Rang-4-Stichprobe zeigt keine Fraktion, die unabhängig von
Zusammenstellung und Gegner durchgehend gewinnt; in der kontrollierten
Stichprobe bleiben Jäger etwas stärker und Untote/Engel etwas schwächer.
Damit sind Unterschiede und Gegenmaßnahmen weiterhin relevant. Die frühen
Tuning-Läufe zeigten zunächst deutlich zu starke Werwolfrudel; die Abschwächung
von redundantem Angriffbonus und Resistenz, gemeinsam mit einem leichteren
Silber-/Psychisch-Kontern, hat das Problem entschärft. Vampire und Engel
erhalten mittlerweile einen breiter wirksamen angeborenen Team-Bonus
(Initiative beziehungsweise Verteidigung), zusätzlich zu ihrem thematischen
Heilungs-Chor.

### Beitrag der Klassen im gemischten Team

| Fokusklasse | Siege / Niederlagen / Unentschieden (je 44) |
| --- | ---: |
| Vollstrecker | 19 / 18 / 7 |
| Beschützer | 22 / 21 / 1 |
| Okkultist | 15 / 28 / 1 |
| Exorzist | 17 / 21 / 6 |
| Seelenschnitter | 18 / 24 / 2 |
| Blutmagier | 25 / 12 / 7 |
| Fluchweber | 16 / 24 / 4 |
| Siegelwächter | 20 / 17 / 7 |
| Wiedergänger | 19 / 23 / 2 |
| Nachtpirscher | 24 / 19 / 1 |
| Seelenkanalisierer | 26 / 14 / 4 |
| Unheilsbote | 19 / 19 / 6 |

Warden/Siegelwächter war in einer frühen Stichprobe zu dominant (32/44 Siege);
die Stärke seiner Schilde wurde reduziert. Der Okkultist war in einer
gemischten Stichprobe zuvor zu schwach (6/44 Siege); konkrete Änderungen
an Kontrollangriffen, Trefferchancen, AP-Unterstützung und passiver Kraft
heben ihn auf einen sinnvolleren Stand. Blutmagier und Seelenkanalisierer
bleiben gute Unterstützung/Sustain-Optionen, ohne sichere Siege zu garantieren.
Nicht jede Klasse ist in jedem Team gleich effizient; beispielsweise
profitieren kontrollierende Klassen stärker von passenden Schadensausteilern.

### Rang, Ausrüstung und Start

| Szenario | Links / rechts / unentschieden | Ø Runden |
| --- | ---: | ---: |
| Rang 4 LV50 gegen Rang 4 LV50 (gemischt) | 3 / 8 / 1 | 28.83 |
| Rang 4 LV50 ohne Investition gegen Rang 6 LV50 | 1 / 11 / 0 | 15.50 |
| Rang 4 LV50 trainiert/ausgerüstet gegen Rang 6 LV50 offensiv/uninvestiert | 7 / 4 / 1 | 24.92 |
| Fünf 1★ LV1 Starter gegen zwei einfache 1★ LV1 Gegner | 12 / 0 / 0 | 5.00 |

Sieben von zwölf investierten Teams mit Rang 4 gewannen gegen offensiv
zusammengestellte Rang-6-Teams desselben Levels, während uninvestierte
Rang-4-Teams überwiegend verloren. Rang bleibt damit stark; Ausrüstung,
Training und Zusammensetzung können den Unterschied überwinden. Die
frühe Fünfergruppe konnte die kleinen ersten Gegnergruppen zuverlässig schlagen.

### Kampfzeit und Sicherungen

| Stichprobe | Gefechte | Unentschieden | Ø Runden |
| --- | ---: | ---: | ---: |
| Fraktionen | 112 | 2 | 22.44 |
| Klassen | 264 | 24 | 27.37 |
| Identische Grundwerte | 224 | 32 | 27.04 |

In einem ersten kleineren Testlauf ohne Schleierbruch waren 45 von 94
Fraktions-/Klassengefechten unentschieden. Die symmetrische, modulabhängige
Drucksteigerung ab Runde 14 (Direktschaden steigt; Heilung und Schilde werden
schwächer) verhindert Ausdauer-Stalls besser. Die Stichprobenumfänge und
einige Inhalte unterscheiden sich; dies ist keine formal gepaarte
A/B-Wirkungsanalyse des einzelnen Schleierbruch-Parameters.

Zusätzlich wurden alle 200 Fähigkeiten einzeln in der echten Kampflogik
ausgeführt. Spezies-Kompatibilität, individuelle Schwächen/starke DOT-
Resistenz, Lebensentzug anhand tatsächlich erlittener LP-Verluste,
nichtrekursive Reflexion, geteilte Stun-/Besessenheits-Sperre,
Schleiertritt/Unverwundbarkeit, einmalige Wiederbelebung, XP- und Ranggrenzen,
Serverfilter/Editor und gültige Itempfade sind durch Regressionstests abgedeckt.
Alle 10.000 möglichen Token-Roll-Werte wurden jeweils im niedrigsten und
höchsten Belohnungstier durch den echten Reward-Grant ausgeführt und mit den
deklarativen Chancen verglichen.

Underworld-Regressionsstichprobe vor der separat gewünschten abschließenden
Verschärfung der UD-Klassenzuordnung: 24 seed-basierte alte und neue Figuren
lieferten exakt gleiche Foundations, Namen, Lernfähigkeiten, Stats und den
vollständigen deterministischen Ereignislog eines Beispielgefechts gegen
den Tag v1.7.2. Die später ausdrücklich geänderten Lern-/Generierungsregeln
für neue UD-Fähigkeiten sind davon ausgenommen; bereits erlernte alte
Fähigkeiten werden berücksichtigt. Alte Kämpfe bleiben ohne Schleierbruch neutral.

### Nachtrag: Gear-Bindungen
Nach Einführung der zusätzlich gewünschten gelegentlichen Klassen-/Fraktions-
und Speziesbindungen wurde die einzige ausrüstungsabhängige Stichprobe
mit 12 identischen Seeds erneut ausgeführt. Ergebnis: 9 Siege, 2 Niederlagen,
1 Unentschieden für investierte Rang-4-Teams gegen Rang 6, Ø 25,17 Runden.
Die anderen 636 Versuche nutzten keine ausgerüsteten Zufallsdrops und sind
von der Änderung unberührt. Insgesamt wurden damit 660 Abschlussgefechte
(648 im Hauptaudit, weitere 12 zur Gear-Regression) protokolliert.
Die Ausgangswerte bleiben zum Vergleich im Bericht und im JSON erhalten.

## Grenzen

Die Auswertung ist ein reproduzierbarer, endlicher Test repräsentativer
Rosters und kein Nachweis mathematisch perfekter Balance in allen denkbaren
Builds, Gearsets, Langzeitverläufen oder Rang-/Levelkombinationen. Die Klasse
eines einzelnen Teams ist nicht dessen alleinige Stärke. Fraktionseffekte,
Synergien, Gegner und manuell gespielte Entscheidungen können andere
Ergebnisse erzeugen. Insbesondere sollten die verbleibenden Unterschiede
bei Jägern, Untoten, Engeln und Okkultisten bei großen echten Nutzerrosters
beobachtet werden; sie sind keine Garantie für einen Sieg oder eine Niederlage.
Echte GPU-Inferenz war nicht Teil dieser Kampfsimulationen.
