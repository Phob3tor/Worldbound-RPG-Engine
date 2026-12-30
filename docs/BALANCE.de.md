# Underworld Dynasty 1.7.0 – Balance-Audit

## Methodik und Grenzen
24 deterministische Seeds je Begegnung und Version, abwechselnd auf den Seiten A/B, mit wirklichem Kampfsystem statt einer vereinfachten Wahrscheinlichkeitsrechnung. Vergleichsteams besitzen feste Rollen und zufällige, reproduzierbare Attribute, Passives und Loadouts. Investierte Teams benutzen legal gerollte Ausrüstung pro Slot mit zwei Aufwertungen und fünf Trainingspunkten in acht Attributen. Keine KI-Generierung, keine manuell erfundenen Affixwerte. Das ist eine Stichprobe, nicht der Nachweis eines optimalen Metagames über 200 Fähigkeiten oder jeder möglichen Kombination. Beide Teams wurden von der KI mit Hard-Einstellung gesteuert (in 1.7 die kompetente Spieler-KI bzw. Hard-Gegner-KI). Ein Draw wird keinem Team als Sieg zugerechnet.

Reproduktion: `PYTHONPATH=backend .venv/bin/python tests/balance_v17.py --samples 24 --output audit.json`. Die gleiche Datei aus 1.7 mit einem Checkout von `v1.6.0` und dessen `PYTHONPATH` ausführen. 144 Duelle je Version, 288 insgesamt. Kein Zustand eines echten Nutzerkontos wird angefasst.

| Szenario (linkes Team gegen rechtes Team) | v1.6 Siege links / rechts / Draw | v1.7 Siege links / rechts / Draw | Ø Runden v1.6 → v1.7 |
|---|---:|---:|---:|
| Gleichwertig, 4★ LV60, gleiche Rollen | 9 / 10 / 5 | 11 / 10 / 3 | 31,17 → 28,92 |
| 4★ LV60 vs 6★ LV60, nicht investiert | 1 / 20 / 3 | 2 / 21 / 1 | 24,21 → 21,96 |
| 4★ LV60, ausgerüstet + trainiert vs 6★ LV60, offensiv, ohne Ausrüstung | 17 / 5 / 2 | 17 / 5 / 2 | 24,08 → 24,58 |
| 4★ LV60, gemischte Rollen vs nur offensive Rollen | 17 / 4 / 3 | 17 / 5 / 2 | 27,62 → 23,83 |
| 4★ LV75 investiert vs 6★ LV150 ohne Ausrüstung | 0 / 21 / 3 | 2 / 21 / 1 | 25,29 → 27,04 |
| Fünf Starter-1★ LV1 vs zwei Starter-1★ LV1 | 24 / 0 / 0 | 24 / 0 / 0 | 6,71 → 6,83 |

Die Stichprobe spricht gegen ein pauschales Absenken der Seltenheitsboni. Investition und Zusammenstellung sind stark, während Rang und maximales Level weiterhin relevante Vorteile bleiben. Im selben Levelbereich gewinnen gute gemischte Teams, vor allem mit sinnvoller Ausrüstung, auch gegen höhere Ränge. Das Starter-Szenario zeigt, dass eine volle Fünfergruppe eine kleine frühe Gegnergruppe schlagen kann.

## Konkrete Änderungen

- Beste zulässige Fähigkeiten für eigene Auto-KI; Gegner-KI behält Schwierigkeitsstufen. Keine mehrfachen identischen Kandidaten bei Gruppenfähigkeiten. Erwartete Wirkung, tatsächlicher Zielbedarf und sechs wählbare Prioritäten.
- XP neuer Progression-Arena-/Campaign-/Survival-/Dungeon-Begegnungen skalieren mit Gegnerlevel, -rang, Teamgröße und begrenztem Rundenbonus. Gute schnelle Siege werden nicht durch endloses Hinhalten entwertet. Der Arena-/Survival-PP/TP-Bonus steigt mit Gegnerlevel, Teamgröße und KI-Stufe. Verlierer bekommen wie bisher einen begrenzten Anteil. Raiderträge sowie feste Tower-/Bounty-/Challenge-Erstabschlussbelohnungen und Sandbox bleiben unverändert. Aktive ältere Gefechte behalten ihre alten Regeln. Token-/Item-Seltenheits-Drop-Tabellen wurden nicht pauschal verändert.
- Neuer Farming-Markenkreislauf limitiert ausschließlich Hintergrund-Auto-Farming im Progression-Modus. Reguläre Auto/Instant-Kämpfe bleiben kostenlos und können Marken verdienen; Farming selbst erzeugt keine zufälligen Marken-Drops. Contracts/Achievements liefern finite Bonusmarken.
- Die zwei neuen Kapitel wurden mit einer repräsentativen Endgame-Gruppe über alle acht echten Gefechte überprüft, einschließlich Phasenwechseln und tatsächlicher Reward-/Unlock-Pfade. Lange Stalls zweier Begegnungen wurden durch leicht unterschiedliche Unterstützungsrollen und reduzierte Schild-/HP-Koeffizienten entschärft, nicht durch automatische Siege.

## Was weiterhin offen bleibt
Die konkreten individuellen Roster, Talente, Ausrüstungsrolls und Synergien eines Spielers können abweichen. PvP-optimierte Balance, langfristige telemetrische Spielerdaten und die tatsächliche Nutzung auf Patricks RTX 4090 sind nicht Teil dieses Tests.
