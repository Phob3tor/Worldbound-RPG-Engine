# Arena of Empires – Balance-Test

## Methodik und Grenzen

Die Auswertung benutzt den tatsächlichen serverseitigen Worldbound-
Kampfsimulator, keine vereinfachte theoretische Schadensformel. Alle
Gefechte müssen innerhalb des Rundenlimits enden; LP, AP und
Wiederbelebungen werden auf gültige Grenzen geprüft. Die Arena-Regeln
enthalten symmetrische, endliche Ausdauer-/Wiederherstellungsmechanismen
für langdauernde Gefechte. Wiederbelebung bedeutet im antiken Setting
die einmalige Rückkehr eines ausgeschiedenen Teilnehmers in den fiktiven
Wettkampf, nicht Magie.

```bash
PYTHONPATH=backend python tests/balance_arena.py --samples 1 --output arena-audit.json
PYTHONPATH=backend python tests/balance_arena.py --samples 1 --nation-retest --output arena-school-audit.json
PYTHONPATH=backend python tests/balance_arena.py --samples 1 --class-retest --output arena-role-audit.json
PYTHONPATH=backend python tests/balance_arena.py --samples 1 --nation-retest --nation-focus gauls --output arena-gaul-audit.json
```

Der dokumentierte Testumfang umfasst **586 automatisierte Gefechte** inklusive gezielter Wiederholungen.

Der vollständige **Vorab-Audit** umfasste 362 Gefechte:
132 Nationengefechte (66 Paare × beide Seiten), 182
gemischte Klassengefechte (91 Paare × beide Seiten) und 48
Rang-/Ausrüstungs-/Talent- sowie frühe Progressionsgefechte.

- Die beiden gegnerischen Nationenteams enthalten jeweils dieselben
  drei Klassen, Rang 4 und Level 40. Dieselben individuellen Seed-Werte
  stellen exakt gleiche Grundaptitüden, Wachstum und Resistenzen sicher.
  Unterschiede können von erlernten Nationsfähigkeiten und Schulsynergien
  stammen. Das vermeidet einen unbeabsichtigten biologischen Herkunftsbonus.
- Beim Rollenvergleich unterscheiden sich zwei Dreierteams nur durch
  die Fokusklasse. Die beiden Begleitklassen, Fraktion, Rang und Level
  stimmen überein. Alle Seeds werden auf den Seiten A/B gespiegelt,
  damit ID-/Initiative-Gleichstände nicht systematisch eine Seite bevorzugen.
  Das ist ein gemischter Teamvergleich, **keine Mono-Klassen-Paarung**.
- Die übrigen Fälle verwenden fünf Gladiatoren in gemischten oder
  offensiven Teams und eine kleine frühe Gegnergruppe. Ausrüstung wird
  tatsächlich serverseitig gewürfelt, auf Kompatibilität, Rang, Level,
  Slotüberschneidungen und Mehrfachbelegung geprüft und jeweils legal
  zweimal verbessert. Investierte Figuren erhalten fünf zusätzliche
  Trainingspunkte je Attribut. Talente werden tatsächlich über zulässige
  Graph-Knoten, Voraussetzungen und Punktebudget erworben; keine Werte
  werden erfunden.

Nach dem Vorab-Audit wurden moderate Konfigurationsanpassungen vorgenommen
und gezielte gepaarte Stichproben mit identischen ursprünglichen Seeds
wiederholt. Die veröffentlichten Moduldefinitionen entsprechen dem
angepassten Stand. Eine Wiederholung aller Befehle mit dem Release prüft
diesen aktuellen Stand, nicht automatisch die eingefrorenen Vorabdaten.

## Nationen (Sieg / Niederlage / Unentschieden)

| Nation | Vorab-Audit, 22 Gefechte | Retest bei angepassten Schulen, je 22 Gefechte |
| --- | ---: | ---: |
| Römer | 8 / 10 / 4 | — |
| Griechen | 9 / 7 / 6 | — |
| Germanische Stämme | 16 / 6 / 0 | 11 / 7 / 4 |
| Gallier | 2 / 11 / 9 | 8 / 6 / 8 (letzter Retest) |
| Thraker | 11 / 9 / 2 | — |
| Numidier | 9 / 11 / 2 | — |
| Ägypter | 8 / 6 / 8 | — |
| Nubier | 7 / 8 / 7 | — |
| Parther | 7 / 11 / 4 | — |
| Iberer | 12 / 3 / 7 | 8 / 6 / 8 |
| Britannier | 6 / 8 / 8 | — |
| Sarmaten | 8 / 13 / 1 | 13 / 9 / 0 |

Die 76 wiederholten Gefechte der vier angepassten Schulen zeigten,
dass rohe Angriffserhöhungen der Germanischen Stämme und Iberer im
Vorab-Audit einen deutlichen Vorteil erzeugten. Diese Lern-/Team-Boni
wurden abgesenkt, der defensive Schulbonus der Sarmaten verbessert und
die kritische Trefferchance der Gallier angehoben. Die Gallier blieben
anschließend mit 3/11/8 noch schwach; ein kleiner zusätzlicher erlernter
Tempo-Bonus bei zwei gallischen Schulkameraden entspricht ihrer
Spezialisierung auf bewegliche schnelle Wettkampfrhythmen. Der letzte
Gaulier-Retest mit allen elf Gegen-Nationen (22 Gefechte) ergab 8/6/8.

Diese Änderungen betreffen ausschließlich deklarative, im Wettkampf
erlernte **Schul- und Formationseffekte**. Weder Geschlechtsverteilung
noch körperliche Grundwerte, individuelle Resistenzen und optische
Herkunftswahrscheinlichkeiten wurden für den Balance-Ausgleich verändert.

## Rollen im gemischten Team

| Fokusklasse | Vorab-Audit S / N / U (je 26) | Retest der angepassten Rollen (je 26) |
| --- | ---: | ---: |
| Murmillo | 18 / 5 / 3 | 18 / 5 / 3 |
| Thraex | 12 / 10 / 4 | — |
| Retiarius | 6 / 20 / 0 | 5 / 20 / 1 |
| Secutor | 9 / 6 / 11 | — |
| Hoplomachus | 13 / 10 / 3 | — |
| Dimachaerus | 7 / 14 / 5 | 10 / 11 / 5 |
| Provocator | 21 / 4 / 1 | 19 / 4 / 3 |
| Sagittarius | 10 / 14 / 2 | — |
| Scissor | 14 / 9 / 3 | — |
| Bestiarius | 5 / 14 / 7 | 8 / 8 / 10 |
| Tactician | 6 / 13 / 7 | 8 / 11 / 7 |
| Medicus | 9 / 8 / 9 | — |
| Pugilist | 11 / 12 / 3 | — |
| Skirmisher | 12 / 14 / 0 | — |

Murmillo und Provocator kombinierten im Vorab-Audit zu große
Deckungs-/Kontereffizienz mit wettbewerbsfähigem Schaden. Ihre
Deckungsmultiplikatoren wurden leicht reduziert, ohne die Tankrolle
zu entfernen. Der gezielte Klassen-Retest wiederholte 126 Paarungen. Kontroll- und Unterstützungsrollen Retiarius und
Tactician erhielten moderate Schadens-/Konzentrationsverbesserungen,
der Bestiarius eine kleine Ausdauer-/Schadenskorrektur und der
Dimachaerus eine Anpassung seiner Mehrfachaktionen. Die Rollen
behalten ihre unterschiedlichen Kampfaufgaben. In dieser kleinen
Wiederholungsstichprobe verbessern sich Dimachaerus (7→10 Siege),
Bestiarius (5→8) und Tactician (6→8). Provocator fällt von 21 auf
19 Siege, Murmillo bleibt bei 18; Retiarius bleibt mit 5 Siegen
gegen 20 Niederlagen ein unterlegener Fokus im zufällig gemischten
Testteam. Seine Kontrolle kann bei bewusst passender Klassenpaarung
anders wirken. Diese verbleibenden Unterschiede werden ausdrücklich
nicht als perfekte Rollenbalance dargestellt. Eine weitere
Überanpassung an denselben Grundseed wurde vermieden.

## Rang, Ausrüstung, Kombinationen

| Vorab-Szenario (je 8 Gefechte) | S links / S rechts / U | Ø Runden |
| --- | ---: | ---: |
| Rang 4 LV50 gegen Rang 4 LV50, gemischt | 5 / 3 / 0 | 32.50 |
| Uninvestierter Rang 4 LV50 gegen uninvestierten Rang 6 LV50 | 0 / 8 / 0 | 18.62 |
| Rang 4 LV50 mit legaler Ausrüstung und Training gegen Rang 6 LV50 | 3 / 5 / 0 | 30.50 |
| Rang 4 LV50 mit Gear/Training/Talenten gegen Rang 6 LV50 ohne Investition | 7 / 0 / 1 | 29.75 |
| Identische Rang-4-Roster: erworbene Talente gegen ohne Talente | 7 / 0 / 1 | 30.75 |
| Fünf 1★ LV1 Starter gegen zwei einfache 1★ LV1 Gegner | 8 / 0 / 0 | 6.12 |

Der Rangvorteil bleibt relevant: ein uninvestiertes 4-Sterne-Team
verliert in dieser Stichprobe gegen das 6-Sterne-Team. Mit passender
Ausrüstung, Training und legal erworbenen, komplementären Talenten
kann ein entwickeltes 4-Sterne-Team den Unterschied überwinden. Die
zehn Ausrüstungsslots und Talentgraphen haben also eine nachweisbare
Auswirkung auf die Kämpfe. Die Talente sind deutlich wirksam; ihr
langfristiger Einfluss soll mit unterschiedlichen Builds beobachtet
werden. Die frühe fünfköpfige Anfängergruppe konnte die kleinen
ersten Gegnergruppen zuverlässig schlagen.

## Weitere Prüfungen

Alle 244 Fähigkeiten (aktive und passive) wurden in gültigen echten
Kampfzuständen einzeln ausgeführt. Die Testgruppe überprüft zusätzlich
12 Nationen × 14 Klassen × 2 Geschlechter, passende Startfähigkeiten,
480 strikt kulturgebundene einmalige Namen, identische
seed-basierte Kampfgrundwerte unterschiedlicher Herkunft und
Geschlechter, die Nations-Bonusschwellen zwei bis fünf Mitglieder,
gemischte Nationenteams sowie die echten 10.000 möglichen
Drop-Ergebniswerte im niedrigsten und höchsten Reward-Tier.
Die XP-Kurve und automatische Beförderungsgrenzen werden geprüft.

### Einschränkung

Pro direktem Klassen-/Nationenpaar wurde im Vorab-Audit ein Grundseed
mit beiden Orientierungen getestet. Das ist eine systematische
Abdeckung aller Paare, aber noch keine große statistische Stichprobe
jedes Matchups. Unentschieden zählen nicht als Sieg. Andere
Zusammenstellungen, Ausrüstungs-/Talentpfade, Gegnerstärke,
manuelle Entscheidungen und Synergien können Resultate verändern.
Insbesondere sind individuelle Matchups und defensive Stalls bei
größeren Roster-Stichproben weiterhin sinnvolle Beobachtungspunkte;
kein Team erhält einen garantierten Sieg. Aus den Auditwerten kann
keine mathematisch perfekte Balance in allen möglichen Builds
abgeleitet werden. Echte Bild-/Text-GPU-Inferenz ist nicht Teil dieses
deterministischen Gameplay-Audits.
