# Dead Man’s Frontier – Balancing und Duell-Audit

Ausschließlich virtuelle RPG-Zahlen und serverseitige Spielregeln. Das taktische Duellsystem wird als abstrakte rundenbasierte Spielmechanik ausgewertet, nicht als reale Technik oder Anleitung. Alle Ergebnisse stammen aus vollständigen tatsächlichen Engine-Ausführungen. Keine interpolierten, geschätzten oder analytisch ermittelten Sieger.

**10.000 tatsächliche normale Kämpfe und 2.000 tatsächliche zusätzliche Duelle.**
Darüber hinaus 69 tatsächliche vollständige Zustandsvergleiche vorab, nicht in der Hauptzahl enthalten. Seed 1102027, 6043 legale Charakterprototypen; 72 Unterartenkombinationen; 26 Klassen. Paarungen wurden mit gleichem Seed tatsächlich gespiegelt. Kurzlebige Memoisierung ausschließlich reiner KI-Bewertungen und gleicher Startzustände, kontrolliert durch vollständige Gleichheitstests (Zeitstempel ausgenommen).

## Normale Kämpfe

10.000 abgeschlossene Kämpfe, 4.668 unterschiedliche Ausgangsaufstellungen; 766.272 ausgeführte Spielaktionen. 549.9 Sekunden mit 5 Worker-Prozessen. ∅ 22.612 Runden, Median 21.0, P95 42, max. 45; 391 Remis am konfigurierten Rundenlimit (3.91 %). Dies sind beendete, endliche Kämpfe, keine Endlosschleifen.
Teamgrößen: 1v1: 3456, 2v2: 4418, 3v3: 1840, 5v5: 286.
| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |
|---|---:|---:|---:|---:|---:|---:|
| control_stress | 200 | 86 | 98 | 16 | 47,00 % | 27.93 |
| curse | 900 | 406 | 408 | 86 | 49,89 % | 29.149 |
| dread | 700 | 268 | 371 | 61 | 42,64 % | 27.476 |
| matched_class | 1300 | 665 | 630 | 5 | 51,35 % | 18.729 |
| matched_group | 1300 | 596 | 664 | 40 | 47,38 % | 20.362 |
| pact | 900 | 428 | 357 | 115 | 53,94 % | 29.623 |
| phase | 1200 | 597 | 600 | 3 | 49,88 % | 19.402 |
| random | 2100 | 1049 | 1041 | 10 | 50,19 % | 19.624 |
| rank | 600 | 61 | 537 | 2 | 10,33 % | 18.59 |
| revival_extra | 300 | 169 | 104 | 27 | 60,83 % | 30.81 |
| skill_probe | 500 | 251 | 223 | 26 | 52,80 % | 25.39 |

### Klassenrollen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| gravekeeper | 1814 | 939 | 671 | 204 | 57,39 % | 110 / 71,82 % |
| blacksmith | 1268 | 684 | 505 | 79 | 57,06 % | 100 / 65,00 % |
| duelist | 1174 | 634 | 522 | 18 | 54,77 % | 108 / 49,07 % |
| gunslinger | 1126 | 611 | 507 | 8 | 54,62 % | 76 / 55,26 % |
| prospector | 1472 | 774 | 639 | 59 | 54,59 % | 78 / 52,56 % |
| revenant_knight | 1782 | 869 | 753 | 160 | 53,25 % | 100 / 65,00 % |
| outlaw | 1312 | 671 | 601 | 40 | 52,67 % | 92 / 55,43 % |
| railway_guard | 1368 | 613 | 547 | 208 | 52,41 % | 90 / 75,00 % |
| gambler | 1818 | 934 | 860 | 24 | 52,04 % | 92 / 41,30 % |
| sharpshooter | 1404 | 721 | 667 | 16 | 51,92 % | 78 / 69,23 % |
| drifter | 1602 | 758 | 702 | 142 | 51,75 % | 134 / 50,00 % |
| night_hunter | 1148 | 581 | 552 | 15 | 51,26 % | 110 / 59,09 % |
| bounty_hunter | 1302 | 643 | 632 | 27 | 50,42 % | 86 / 48,84 % |
| soul_collector | 1760 | 866 | 858 | 36 | 50,23 % | 122 / 38,52 % |
| alchemist | 1548 | 713 | 769 | 66 | 48,19 % | 108 / 53,70 % |
| saboteur | 1868 | 851 | 921 | 96 | 48,13 % | 102 / 48,04 % |
| occultist | 1452 | 657 | 750 | 45 | 46,80 % | 120 / 41,67 % |
| tracker | 1924 | 885 | 1015 | 24 | 46,62 % | 126 / 46,83 % |
| undertaker | 1738 | 755 | 873 | 110 | 46,61 % | 106 / 35,38 % |
| rift_walker | 1630 | 748 | 860 | 22 | 46,56 % | 134 / 45,52 % |
| hexbinder | 1832 | 841 | 967 | 24 | 46,56 % | 120 / 40,83 % |
| spirit_medium | 1498 | 661 | 767 | 70 | 46,46 % | 98 / 40,82 % |
| frontier_doctor | 1176 | 508 | 606 | 62 | 45,83 % | 60 / 46,67 % |
| preacher | 1156 | 493 | 614 | 49 | 44,77 % | 72 / 29,17 % |
| exorcist | 1188 | 509 | 635 | 44 | 44,70 % | 104 / 37,50 % |
| marshal | 1124 | 475 | 601 | 48 | 44,40 % | 74 / 43,24 % |

### Spezies

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| ghouls | 3030 | 1496 | 1376 | 158 | 51,98 % | 0 / – |
| humans | 4092 | 2035 | 1909 | 148 | 51,54 % | 0 / – |
| revenants | 3418 | 1594 | 1494 | 330 | 51,46 % | 0 / – |
| skinshifters | 3738 | 1828 | 1724 | 186 | 51,39 % | 0 / – |
| specters | 2234 | 1090 | 1048 | 96 | 50,94 % | 0 / – |
| ashwalkers | 3224 | 1554 | 1560 | 110 | 49,91 % | 0 / – |
| hollowborn | 2584 | 1247 | 1267 | 70 | 49,61 % | 0 / – |
| bonebound | 2660 | 1251 | 1277 | 132 | 49,51 % | 0 / – |
| nightkin | 3268 | 1530 | 1579 | 159 | 49,25 % | 0 / – |
| vampires | 3392 | 1598 | 1649 | 145 | 49,25 % | 0 / – |
| cursed_ones | 4190 | 1939 | 2143 | 108 | 47,57 % | 0 / – |
| riftborn | 2654 | 1232 | 1368 | 54 | 47,44 % | 0 / – |

### Sekundäre Gruppenzugehörigkeiten

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| affiliation:blackrail_company | 2968 | 1521 | 1319 | 128 | 53,40 % | 0 / – |
| affiliation:undertakers_union | 3626 | 1826 | 1598 | 202 | 53,14 % | 0 / – |
| affiliation:unbound | 6560 | 3308 | 3008 | 244 | 52,29 % | 0 / – |
| affiliation:forgotten | 3084 | 1474 | 1410 | 200 | 51,04 % | 0 / – |
| affiliation:silver_covenant | 2362 | 1128 | 1107 | 127 | 50,44 % | 0 / – |
| affiliation:crimson_circle | 2036 | 998 | 1010 | 28 | 49,71 % | 0 / – |
| affiliation:hollow_church | 1702 | 762 | 787 | 153 | 49,27 % | 0 / – |
| affiliation:pale_court | 2708 | 1295 | 1355 | 58 | 48,89 % | 0 / – |
| affiliation:wandering_lanterns | 4684 | 2145 | 2310 | 229 | 48,24 % | 0 / – |
| affiliation:dustborn | 2676 | 1232 | 1343 | 101 | 47,93 % | 0 / – |
| affiliation:ashen_prospectors | 4762 | 2123 | 2443 | 196 | 46,64 % | 0 / – |
| affiliation:iron_deputies | 1316 | 582 | 704 | 30 | 45,36 % | 0 / – |

### Ränge

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| 5 | 362 | 195 | 155 | 12 | 55,52 % | 172 / 48,26 % |
| 6 | 9428 | 4111 | 3839 | 1478 | 51,44 % | 256 / 95,31 % |
| 4 | 11186 | 5450 | 5534 | 202 | 49,62 % | 172 / 50,58 % |
| 3 | 8080 | 3998 | 4078 | 4 | 49,50 % | 256 / 34,38 % |
| 1 | 9256 | 4559 | 4697 | 0 | 49,25 % | 172 / 9,88 % |
| 2 | 172 | 81 | 91 | 0 | 47,09 % | 172 / 47,09 % |
Score = (Siege + ½ Remis) / Auftritte. Gruppen-/Klassensummen enthalten gemischte Teamauftritte und sind nicht unabhängige Einzelkämpfe. Der kontrollierte Klassenvergleich hält dieselbe Grundidentität, Rang, Level und Begleiter so weit wie möglich gleich. Supportrollen sind einzeln nicht zwingend ebenso nützlich wie im Team.

## Normalkampf – zeitliche Umgebungszustände

| Zustand | Kämpfe | Links | Rechts | Remis | Score links |
|---|---:|---:|---:|---:|---:|
| black_sundown | 1308 | 601 | 647 | 60 | 48,24 % |
| blood_moon | 1194 | 529 | 593 | 72 | 47,32 % |
| dawn | 1272 | 589 | 651 | 32 | 47,56 % |
| daylight | 1254 | 547 | 661 | 46 | 45,45 % |
| dusk | 1290 | 592 | 674 | 24 | 46,82 % |
| full_moon | 1176 | 542 | 590 | 44 | 47,96 % |
| midnight | 1274 | 585 | 636 | 53 | 48,00 % |
| new_moon | 1232 | 591 | 581 | 60 | 50,41 % |
Höchste tatsächlich beobachtete absolute Zeitmodifikatoren: accuracy: 0.027, attack: 0.012, crit: 0.025, defense: 0.075, evasion: 0.020, initiative: 0.100, status_resistance: 0.045.
Höchste tatsächlich beobachtete absolute Zeit-Regenerationskorrekturen: dread: 1, focus: 1, resolve: 1, spirit: 1.
Gleiche Ausgangsaufstellungen und Seeds, mit tatsächlich geändertem Zeitpunkt erneut gespielt. Ein Wechsel des Ausgangs ist kein automatischer Beweis eines unausgeglichenen Bonus; beide Seiten erhalten ihre tatsächlich zulässigen Boni.
| Zustand A gegen B | Gepaarte Ergebnisse | Geänderter Ausgang |
|---|---:|---:|
| black_sundown vs midnight | 74 | 12 |
| blood_moon vs dusk | 74 | 8 |
| dawn vs new_moon | 76 | 6 |
| daylight vs full_moon | 76 | 11 |
| dusk vs blood_moon | 76 | 17 |
| full_moon vs daylight | 74 | 10 |
| midnight vs black_sundown | 76 | 18 |
| new_moon vs dawn | 74 | 10 |

## Normalkampf – Pakte und Relikte

**Pakte** – gleiche Grundidentität; bei Relikten gleiches Ausrüstungs-/Seltenheitsbudget und echte alternative reguläre Ausrüstung, bei Pakten derselbe Charakter mit gültig ausgewählter Bindung vs. ohne Bindung.
| ID | Kämpfe | Links | Rechts | Remis | Score links |
|---|---:|---:|---:|---:|---:|
| ashen_judge | 150 | 65 | 60 | 25 | 51,67 % |
| forgotten_choir | 150 | 88 | 58 | 4 | 60,00 % |
| hollow_moon | 150 | 57 | 60 | 33 | 49,00 % |
| long_silence | 150 | 64 | 44 | 42 | 56,67 % |
| midnight_passenger | 150 | 80 | 65 | 5 | 55,00 % |
| pale_watcher | 150 | 74 | 70 | 6 | 51,33 % |
**Verfluchte Ausrüstung** – gleiche Grundidentität; bei Relikten gleiches Ausrüstungs-/Seltenheitsbudget und echte alternative reguläre Ausrüstung, bei Pakten derselbe Charakter mit gültig ausgewählter Bindung vs. ohne Bindung.
| ID | Kämpfe | Links | Rechts | Remis | Score links |
|---|---:|---:|---:|---:|---:|
| ashen_spurs | 128 | 66 | 52 | 10 | 55,47 % |
| borrowed_hour | 128 | 60 | 61 | 7 | 49,61 % |
| coffin_nail_pendant | 130 | 42 | 64 | 24 | 41,54 % |
| hollow_coin | 128 | 55 | 65 | 8 | 46,09 % |
| midnight_pocket_watch | 128 | 58 | 64 | 6 | 47,66 % |
| mourning_lantern | 130 | 65 | 49 | 16 | 56,15 % |
| widows_ring | 128 | 60 | 53 | 15 | 52,73 % |

## Normalkampf – Beendigung, Kontrolle und Ressourcen

Tatsächliche Kontroll-Skip-Ereignisse: 0; höchste Folge ohne normale Aktion eines Spielers: 0; tatsächliche Extra-Aktionsereignisse: 0; Wiederbelebungen: 89. Höchste beobachtete Anzahl regulär geloggter Aktionen eines Spielers in einer Runde: 1. Ressourcen-, Lebenspunkte-, Aktionspunkte-, Status-/Stapel- und Wiederbelebungsgrenzen geprüft.
**Abstrakte Spielressourcen:** dread: Maximum 10; Änderungen 135.925, resolve: Maximum 10; Änderungen 270.871.
Höchste kombinierte Teamsynergie-Modifikatoren: accuracy: +0.043, attack: +0.045, crit: +0.030, defense: +0.030, evasion: +0.043, healing: +0.023, initiative: +0.048, resistance: +0.042, status_accuracy: +0.066, status_resistance: +0.045.
433 aktive und 117 passive Fähigkeiten. 433 aktive Skills in legalen Start-Loadouts, 423 tatsächlich ausgewählt. Nie gewählt trotz mindestens 20 Auftritten: 1. 
- Stable Care (`dm_frontier_doctor_stable_care`), 132 Loadout-Auftritte.
Nicht ausgewählte Skills sind ein Hinweis auf die untersuchte KI-/Kampfsituation, kein automatischer Beweis für Nutzlosigkeit. Passive Skills werden nicht als aktive KI-Wahl gezählt.

## Eigenständige taktische Duelle

2.000 abgeschlossene Kämpfe, 953 unterschiedliche Ausgangsaufstellungen; 76.958 ausgeführte Spielaktionen. 80.1 Sekunden mit 5 Worker-Prozessen. ∅ 19.511 Runden, Median 17.0, P95 39, max. 45; 45 Remis am konfigurierten Rundenlimit (2.25 %). Dies sind beendete, endliche Kämpfe, keine Endlosschleifen.
Teamgrößen: 1v1: 2000.
| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |
|---|---:|---:|---:|---:|---:|---:|
| duel_class | 500 | 260 | 238 | 2 | 52,20 % | 17.33 |
| duel_curse | 200 | 86 | 100 | 14 | 46,50 % | 26.695 |
| duel_identical | 300 | 149 | 149 | 2 | 50,00 % | 18.047 |
| duel_pact | 200 | 99 | 84 | 17 | 53,75 % | 25.965 |
| duel_random | 800 | 370 | 420 | 10 | 46,88 % | 18.012 |

### Klassenrollen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| gravekeeper | 142 | 95 | 39 | 8 | 69,72 % | 44 / 79,55 % |
| revenant_knight | 166 | 102 | 42 | 22 | 68,07 % | 40 / 82,50 % |
| gunslinger | 144 | 98 | 46 | 0 | 68,06 % | 30 / 53,33 % |
| duelist | 148 | 100 | 48 | 0 | 67,57 % | 44 / 59,09 % |
| blacksmith | 136 | 81 | 43 | 12 | 63,97 % | 32 / 75,00 % |
| drifter | 162 | 98 | 62 | 2 | 61,11 % | 44 / 59,09 % |
| outlaw | 164 | 98 | 62 | 4 | 60,98 % | 40 / 75,00 % |
| prospector | 188 | 107 | 79 | 2 | 57,45 % | 40 / 60,00 % |
| sharpshooter | 144 | 81 | 63 | 0 | 56,25 % | 30 / 56,67 % |
| railway_guard | 134 | 62 | 46 | 26 | 55,97 % | 26 / 92,31 % |
| undertaker | 144 | 74 | 70 | 0 | 51,39 % | 38 / 42,11 % |
| night_hunter | 136 | 66 | 68 | 2 | 49,26 % | 46 / 65,22 % |
| occultist | 154 | 75 | 79 | 0 | 48,70 % | 38 / 55,26 % |
| soul_collector | 128 | 62 | 66 | 0 | 48,44 % | 32 / 43,75 % |
| bounty_hunter | 118 | 57 | 61 | 0 | 48,31 % | 44 / 34,09 % |
| saboteur | 208 | 92 | 108 | 8 | 46,15 % | 38 / 47,37 % |
| preacher | 120 | 53 | 67 | 0 | 44,17 % | 26 / 19,23 % |
| gambler | 190 | 80 | 110 | 0 | 42,11 % | 36 / 27,78 % |
| tracker | 182 | 76 | 106 | 0 | 41,76 % | 52 / 42,31 % |
| frontier_doctor | 146 | 59 | 87 | 0 | 40,41 % | 24 / 62,50 % |
| rift_walker | 160 | 62 | 98 | 0 | 38,75 % | 36 / 27,78 % |
| alchemist | 128 | 49 | 79 | 0 | 38,28 % | 46 / 36,96 % |
| spirit_medium | 180 | 64 | 114 | 2 | 36,11 % | 42 / 30,95 % |
| hexbinder | 176 | 62 | 114 | 0 | 35,23 % | 48 / 12,50 % |
| marshal | 138 | 48 | 90 | 0 | 34,78 % | 32 / 37,50 % |
| exorcist | 164 | 54 | 108 | 2 | 33,54 % | 52 / 40,38 % |

### Spezies

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| skinshifters | 380 | 202 | 176 | 2 | 53,42 % | 0 / – |
| ghouls | 316 | 163 | 143 | 10 | 53,16 % | 0 / – |
| nightkin | 268 | 134 | 122 | 12 | 52,24 % | 0 / – |
| ashwalkers | 340 | 170 | 158 | 12 | 51,76 % | 0 / – |
| bonebound | 298 | 146 | 136 | 16 | 51,68 % | 0 / – |
| humans | 516 | 261 | 255 | 0 | 50,58 % | 0 / – |
| vampires | 336 | 164 | 164 | 8 | 50,00 % | 0 / – |
| revenants | 362 | 167 | 171 | 24 | 49,45 % | 0 / – |
| specters | 198 | 92 | 102 | 4 | 47,47 % | 0 / – |
| riftborn | 348 | 164 | 182 | 2 | 47,41 % | 0 / – |
| cursed_ones | 398 | 186 | 212 | 0 | 46,73 % | 0 / – |
| hollowborn | 240 | 106 | 134 | 0 | 44,17 % | 0 / – |

### Sekundäre Gruppenzugehörigkeiten

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| affiliation:blackrail_company | 370 | 222 | 136 | 12 | 61,62 % | 0 / – |
| affiliation:unbound | 634 | 335 | 285 | 14 | 53,94 % | 0 / – |
| affiliation:hollow_church | 188 | 90 | 82 | 16 | 52,13 % | 0 / – |
| affiliation:undertakers_union | 362 | 182 | 170 | 10 | 51,66 % | 0 / – |
| affiliation:crimson_circle | 224 | 110 | 114 | 0 | 49,11 % | 0 / – |
| affiliation:pale_court | 344 | 167 | 175 | 2 | 48,84 % | 0 / – |
| affiliation:wandering_lanterns | 404 | 184 | 206 | 14 | 47,28 % | 0 / – |
| affiliation:forgotten | 302 | 138 | 156 | 8 | 47,02 % | 0 / – |
| affiliation:silver_covenant | 250 | 116 | 132 | 2 | 46,80 % | 0 / – |
| affiliation:iron_deputies | 156 | 72 | 84 | 0 | 46,15 % | 0 / – |
| affiliation:dustborn | 258 | 118 | 140 | 0 | 45,74 % | 0 / – |
| affiliation:ashen_prospectors | 508 | 221 | 275 | 12 | 44,69 % | 0 / – |

### Ränge

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| 3 | 872 | 436 | 436 | 0 | 50,00 % | 0 / – |
| 1 | 1236 | 618 | 618 | 0 | 50,00 % | 0 / – |
| 4 | 1104 | 552 | 552 | 0 | 50,00 % | 0 / – |
| 6 | 788 | 349 | 349 | 90 | 50,00 % | 0 / – |
Score = (Siege + ½ Remis) / Auftritte. Gruppen-/Klassensummen enthalten gemischte Teamauftritte und sind nicht unabhängige Einzelkämpfe. Der kontrollierte Klassenvergleich hält dieselbe Grundidentität, Rang, Level und Begleiter so weit wie möglich gleich. Supportrollen sind einzeln nicht zwingend ebenso nützlich wie im Team.

## Duell – zeitliche Umgebungszustände

| Zustand | Kämpfe | Links | Rechts | Remis | Score links |
|---|---:|---:|---:|---:|---:|
| black_sundown | 252 | 115 | 125 | 12 | 48,02 % |
| blood_moon | 236 | 110 | 116 | 10 | 48,73 % |
| dawn | 288 | 154 | 132 | 2 | 53,82 % |
| daylight | 244 | 122 | 120 | 2 | 50,41 % |
| dusk | 244 | 109 | 132 | 3 | 45,29 % |
| full_moon | 240 | 121 | 117 | 2 | 50,83 % |
| midnight | 270 | 132 | 128 | 10 | 50,74 % |
| new_moon | 226 | 101 | 121 | 4 | 45,58 % |
Höchste tatsächlich beobachtete absolute Zeitmodifikatoren: accuracy: 0.027, attack: 0.012, crit: 0.025, defense: 0.045, evasion: 0.020, initiative: 0.070, status_resistance: 0.045.
Höchste tatsächlich beobachtete absolute Zeit-Regenerationskorrekturen: dread: 1, focus: 1, resolve: 1, spirit: 1.

## Duell – Pakte und Relikte

**Pakte** – gleiche Grundidentität; bei Relikten gleiches Ausrüstungs-/Seltenheitsbudget und echte alternative reguläre Ausrüstung, bei Pakten derselbe Charakter mit gültig ausgewählter Bindung vs. ohne Bindung.
| ID | Kämpfe | Links | Rechts | Remis | Score links |
|---|---:|---:|---:|---:|---:|
| ashen_judge | 34 | 10 | 14 | 10 | 44,12 % |
| forgotten_choir | 34 | 25 | 9 | 0 | 73,53 % |
| hollow_moon | 34 | 13 | 19 | 2 | 41,18 % |
| long_silence | 32 | 15 | 12 | 5 | 54,69 % |
| midnight_passenger | 32 | 20 | 12 | 0 | 62,50 % |
| pale_watcher | 34 | 16 | 18 | 0 | 47,06 % |
**Verfluchte Ausrüstung** – gleiche Grundidentität; bei Relikten gleiches Ausrüstungs-/Seltenheitsbudget und echte alternative reguläre Ausrüstung, bei Pakten derselbe Charakter mit gültig ausgewählter Bindung vs. ohne Bindung.
| ID | Kämpfe | Links | Rechts | Remis | Score links |
|---|---:|---:|---:|---:|---:|
| ashen_spurs | 28 | 19 | 9 | 0 | 67,86 % |
| borrowed_hour | 28 | 12 | 16 | 0 | 42,86 % |
| coffin_nail_pendant | 30 | 10 | 16 | 4 | 40,00 % |
| hollow_coin | 28 | 11 | 15 | 2 | 42,86 % |
| midnight_pocket_watch | 28 | 14 | 14 | 0 | 50,00 % |
| mourning_lantern | 30 | 10 | 16 | 4 | 40,00 % |
| widows_ring | 28 | 10 | 14 | 4 | 42,86 % |

## Duell – Beendigung, Kontrolle und Ressourcen

Tatsächliche Kontroll-Skip-Ereignisse: 0; höchste Folge ohne normale Aktion eines Spielers: 0; tatsächliche Extra-Aktionsereignisse: 0; Wiederbelebungen: 0. Höchste beobachtete Anzahl regulär geloggter Aktionen eines Spielers in einer Runde: 1. Ressourcen-, Lebenspunkte-, Aktionspunkte-, Status-/Stapel- und Wiederbelebungsgrenzen geprüft.
**Abstrakte Spielressourcen:** dread: Maximum 10; Änderungen 17.079, resolve: Maximum 10; Änderungen 25.501.
Höchste kombinierte Teamsynergie-Modifikatoren: .
Absolute Seitenbilanz: A: 980, B: 975, draw: 45.
Identischer Charakter auf beiden Seiten, unabhängig gespiegelt: A: 158, B: 140, draw: 2.
Tatsächliche taktische Duellereignisse: duel_phase: 309832, duel_tactic: 1287, phase:decision: 76958, phase:observation: 76958, phase:preparation: 2000, phase:recovery: 76958, phase:resolution: 76958, tactic:duel_recover: 1287.
Die Duelle wurden im echten eigenständigen Duellmodus erstellt und mit regulären Autoritätsfunktionen durchgeführt; normale 1v1-Kämpfe zählen nicht als Duelle.
433 aktive und 117 passive Fähigkeiten. 343 aktive Skills in legalen Start-Loadouts, 301 tatsächlich ausgewählt. Nie gewählt trotz mindestens 20 Auftritten: 11. 
- Railway Echo (`dm_spirit_medium_railway_echo`), 72 Loadout-Auftritte.
- Hollow Echo (`dm_soul_collector_hollow_echo`), 60 Loadout-Auftritte.
- Grave Sentinel (`dm_soul_collector_grave_sentinel`), 50 Loadout-Auftritte.
- Shared Focus (`dm_tracker_shared_focus`), 36 Loadout-Auftritte.
- Shared Reserve (`dm_marshal_shared_reserve`), 34 Loadout-Auftritte.
- Lantern Echo (`dm_spirit_medium_lantern_echo`), 34 Loadout-Auftritte.
- Recovery Circle (`dm_frontier_doctor_recovery_circle`), 30 Loadout-Auftritte.
- Spirit Companion (`dm_spirit_medium_spirit_companion`), 30 Loadout-Auftritte.
- Common Relief (`dm_frontier_doctor_common_relief`), 28 Loadout-Auftritte.
- Ashen Guardian (`dm_soul_collector_ashen_guardian`), 26 Loadout-Auftritte.
- Dust Remembered (`dm_undertaker_dust_remembered`), 22 Loadout-Auftritte.
Nicht ausgewählte Skills sind ein Hinweis auf die untersuchte KI-/Kampfsituation, kein automatischer Beweis für Nutzlosigkeit. Passive Skills werden nicht als aktive KI-Wahl gezählt.

## Reproduzierbarkeit und Grenzen

`PYTHONPATH=backend python tests/balance_frontier.py --workers 5`
`PYTHONPATH=backend python tests/render_frontier_balance.py`
Inhalts-SHA-256: `9b901b3973485f0f02e8de8250eaa4955d7cae3b4c1f7aa4071f7679342baa0b`. Mechanik-SHA-256: `3c756cb8510dac253c03ddab6f9b212dc6441c84cc872bb07bcdb2b26a33793a`. Engine-SHA-256: `5fadbe431e5060ea96ec4e54a20d3c955260d1fe42a085dbe41af0d9ac9a5782`. Nach dem Lauf: `db983505ce3a8e6cc3c7db6d7fb8e12cc7d8f2284cabc5f251d6ab63a4db17df`.
Maschinenlesbarer Bericht: `docs/dead-mans-frontier-balance.json`. Darin stehen weitere Rang-/Level-/Teamgrößen-Strata, Fähigkeiten, Statusereignisse und exakte Phasenübergangszahlen. Die Spiel-KI wurde verwendet, keine lokale FLUX-/LLM-Inferenz; Hardware-/Bildtests sind getrennt.

## Zusammenfassung und gezielte weitere Balancing-Prüfungen

**Alle 12.000 geforderten Kämpfe wurden vollständig durch die installierte autoritative RPG-Engine beendet.** 10.000 normale Kämpfe (4.668 verschiedene Ausgangsaufstellungen) und 2.000 eigenständige Duelle (953 unterschiedliche Ausgangsaufstellungen) führten zusammen 843.230 tatsächliche Spielaktionen aus. Hinzu kamen 69 vollständige, separat ausgeführte Cache-Gleichheitsprüfungen. Kein simulierter Kampf blieb hängen, keine geprüfte Ressourcen-, Status-, Wiederbelebungs-, Hilfseinheiten- oder Aktionsgrenze wurde überschritten. Sämtliche 12.000 Zeitphasen wurden durch die echte `time_state`-Option angefordert und im tatsächlichen Spielzustand bestätigt.

- **Kampflänge:** Die normalen Kämpfe endeten im Mittel nach 22,612 und die Duelle nach 19,511 Runden. Das absolute Maximum betrug in beiden Modi 45 Runden. 391 normale Kämpfe (3,91 %) und 45 Duelle (2,25 %) endeten regelkonform als Remis am Rundenlimit. Diese 436 regulären endlichen Abschlüsse sind keine Endlosschleifen. Der gemischte Zufallskontrollarm (2.100 normale Kämpfe) hatte lediglich 10 Remis (0,48 %). Ein größerer Anteil entfällt auf bewusst hochstufige Vergleichsarme, zum Beispiel Pakte (115/900) und verfluchte Relikte (86/900). Eine generelle Erhöhung des Kampfdrucks ist daher nicht angezeigt; für einen späteren Patch wären gezielte defensive Spiegelaufstellungen im Endgame sinnvoll.
- **Normale Klassenrollen:** Im kontrollierten Vergleich mit gleicher Grundidentität, Rang, Level und gegebenenfalls gleichen Begleitern liegen `railway_guard` (75,00 %, n=90), `gravekeeper` (71,82 %, n=110) und `sharpshooter` (69,23 %, n=78) vorn. `preacher` (29,17 %, n=72), `undertaker` (35,38 %, n=106) und `exorcist` (37,50 %, n=104) zeigen schwächere Ergebnisse. Diese Arme enthalten vorwiegend 1v1/2v2 sowie einige 3v3. Die gesamte normale Stichprobe enthält 3.456 1v1, 4.418 2v2, 1.840 3v3 und 286 5v5; sie enthält **keine separate kontrollierte 4v4-Stichprobe**. Die ermittelten Werte sind deshalb nicht als maßgeblicher Klassenvergleich für ausgewogene 4v4- oder 5v5-Gruppen zu verstehen. Supportrollen können im gemischten Team wesentlich stärker sein als im Einzelkampf. Vor pauschalen Änderungen empfiehlt sich ein echter 4v4/5v5-Rollentest mit identischer Begleitergruppe; kein gemessener niedriger Einzelkampfwert belegt eine nutzlose Klasse.
- **Eigenständige Duelle:** Die kontrollierten reinen 1v1-Duelle weisen erwartungsgemäß deutlich größere Unterschiede auf: `railway_guard` 92,31 % (n=26), `revenant_knight` 82,50 % (n=40), `gravekeeper` 79,55 % (n=44) gegenüber `hexbinder` 12,50 % (n=48), `preacher` 19,23 % (n=26), `rift_walker` und `gambler` je 27,78 % (n=36). Diese kleinen Stichproben sind Hinweise für eine spätere **duellspezifische** Balanceprüfung. Sie rechtfertigen keine globalen Änderungen an der Team-Klassenbalance.
- **Seitenfairness:** Über alle 2.000 Duelle gewann Seite A 980, B 975 und 45 endeten remis (Score A 50,125 %). Die separate identische Grundfigur-Stichprobe (300 echte Duelle / 150 gespiegelte Seeds) ergab A158, B140 und 2 Remis (Score A 53,00 %). Vor dem gezählten Lauf wurde die zuvor deterministische A-Bevorzugung bei einem vollständigen Initiativegleichstand durch einen reproduzierbaren, ausschließlich im Duell verwendeten Seed-/Rundenentscheid ersetzt. Der gezielte Test bestätigt identisch reproduzierbare Entscheidungen für beide Seiten. Kein auffälliger globaler Seitenbias in dieser Stichprobe; Ergebnisse derselben gespiegelten Seeds sind nicht als unabhängige Beobachtungen zu interpretieren.
- **Taktische Duellaktionen:** 309.832 tatsächliche Phasenereignisse belegen die separate Zustandsmaschine (2.000 Vorbereitung, je 76.958 Beobachtung, Entscheidung, Auflösung und Erholung). Die KI wählte 1.287 taktische Aktionen, sämtlich `duel_recover`. Die anderen fünf taktischen Optionen existieren und ihre konkreten Effekte wurden separat tatsächlich aufgerufen und geprüft. In dieser automatisierten Stichprobe wurden sie **nicht** von der KI gewählt; dies ist ein konkreter Ansatzpunkt für eine spätere bessere KI-Bewertung, insbesondere Guard, Focus, Feint und Neutralize. Die Funktion ist nicht ausschließlich visuell, aber die automatisierte KI nutzt sie derzeit nicht vollständig. Keine KI-Verhaltensänderung nach dem gezählten Lauf.
- **Resolve/Dread:** Beide abstrakten Werte erreichten ihr erlaubtes Maximum 10, bei 270.871 Resolve- und 135.925 Dread-Änderungen in normalen Kämpfen und weiteren 25.501 bzw. 17.079 im Duell. Die tatsächlich gesetzten Zeitmodifikatoren betrugen höchstens 0,10 in normalen Kämpfen und 0,07 in Duellen, Ressourcenregeneration höchstens ±1. Die 700 tatsächlichen gezielten Dread-Loadoutvergleiche ergaben 42,64 % Score für die Seite mit der gezielt bereitgestellten Fähigkeit, kein Hinweis auf eine zu starke allgemeine Dread-Strategie. Kein direkt ausgerüsteter Skill legte in dieser Bibliothek den vorhandenen Status `stunned` an; daher beobachtete die große Stichprobe null Stun-Skips. Ein zusätzlicher **echter Status-/Turn-Funktionstest** prüfte den ausgelösten übersprungenen Spielzug und die danach gesperrte wiederholte Betäubung. Das ist keine Aussage darüber, dass alle denkbaren zukünftigen Mod-Kombinationen harmlos sind.
- **Wiederbelebung und Aktionenzahl:** Normalkämpfe erzeugten 89 tatsächliche Wiederbelebungen und 2.693 temporäre Hilfseinheiten (2.604 Abgänge vor Kampfabschluss). Die Begrenzung auf eine Wiederbelebung pro Ziel und die konfigurierten Hilfseinheitenlimits (3 gleichzeitig je Team, 1 je Erzeuger; 9 kumulativ je Team, 3 je Erzeuger) wurden bei echter Erzeugung/Entfernung und am Kampfende geprüft. Höchstens eine regulär geloggte Aktion pro Figur/Runde in beiden gemessenen Modi; im Duell wurden keine Wiederbelebungen, Hilfseinheiten oder Zusatzaktionen erzeugt. Normalkämpfe erzeugten in dieser Stichprobe keine zusätzlichen Aktionsereignisse. Die Revive-Fähigkeit wurde separat über die reale Aktionsfunktion ausgeführt und ein zweiter Versuch für dasselbe Ziel ausgeschlossen.
- **Pakte:** Normale Paarungen bei gleicher Figur mit/ohne gebundene Kraft ergaben 53,94 % Score links (900 Kämpfe). `forgotten_choir` fällt positiv auf (60,00 % bei 150 normalen Kämpfen; 73,53 % bei 34 Duellen). Der entsprechende Duellarm ist sehr klein; zuerst einen kontrollierten Vergleich gleicher Punktinvestitionen und stärker nach Rollen geschichteter Teams ausführen, bevor die Paktwerte geändert werden. Alle sechs Pakte wurden bei echten Stufen-, Rang-, Wechsel- und Kostenregeln über die serverseitige Zustandsfunktion geprüft. Der Duellarm insgesamt war mit 53,75 % (200 Kämpfe) moderat.
- **Verfluchte Ausrüstung:** 900 normale Kämpfe im Paarvergleich bei identischer Figur und tatsächlich gerollten Gegenständen desselben Slots und derselben Seltenheit ergaben 49,89 % Score für die verfluchte Ausrüstung. Auffällig schwächer ist `coffin_nail_pendant` (41,54 %, n=130); `mourning_lantern` (56,15 %, n=130) und `ashen_spurs` (55,47 %, n=128) liegen leicht darüber. In Duellen (200 Vergleiche, Gesamtscore 46,50 %) fällt `ashen_spurs` auf (67,86 %, n=28); dieser kleine Teilvergleich ist kein ausreichend stabiler Nachweis für eine globale Änderung. Die tatsächlichen Vor- **und** Nachteile sind in den Zustandseffekten geprüft. Für die neu erzeugten Relikte wurde vor dem Lauf die kanonische Slot-ID-Suche korrigiert.
- **Zeitphasen:** 600 tatsächlich gepaarte, identische Ausgangsaufstellungen und Seeds mit zwei unterschiedlichen Phasen ergaben 92 geänderte Resultate (15,33 %). Das System verändert echte Spielausgänge, ohne dass dabei ein genereller Seitenvorteil nachweisbar wäre. Die beobachteten maximalen Modifikatoren liegen innerhalb der konfigurierten Grenzen. Eine einzelne Spezies sollte nicht pauschal aufgrund eines kleinen Zeitphasen-Subsets verstärkt werden; die detaillierten Auftrittsdaten `by_phase_species` sind im JSON enthalten. Kontrollierte Speziesvergleiche ohne isolierte Zeitphasen zeigen als stärkere Spielgruppen `specters` (64,11 %, n=248) und `skinshifters` (61,46 %, n=192), schwächere `vampires` (42,23 %, n=206) und `cursed_ones` (42,36 %, n=242); bei diesen Werten wirken kompatible Klassen und verfügbare Loadouts mit.
- **Fähigkeiten:** 433 aktive und 117 passive Einträge; alle 433 aktiven erschienen legal in normalen Loadouts, 423 wurden tatsächlich ausgewählt. `Stable Care` wurde trotz 132 Loadout-Auftritten von der KI nicht gewählt. Die anderen neun ausbleibenden Skills hatten weniger als 20 Auftritte, daher keine belastbare Aussage. `Stable Care` bietet zwei positive Statuseffekte; eine spätere gezielte Überprüfung ihrer Nutzenbewertung bei geschwächten Teammitgliedern wäre sinnvoll. Im Duell erschienen 343 aktive Skills und 301 wurden gewählt. Die geringere Abdeckung entspricht den legalen Duellregeln und dem kleineren Stichprobenumfang; der Hauptlauf dagegen deckt sämtliche aktiven Fähigkeiten ab.

### Technische Zusatztests

Zehn fokussierte tatsächliche Tests in `tests/test_frontier_balance.py` bestanden: Erzeugen sämtlicher 72 Varianten sowie 26 Klassen und aller zwölf unabhängigen Zugehörigkeiten, Rangunabhängigkeit und Promotion, sechs Bindungen/Wechsel/Gates/Statistiken, sieben kanonisch gerollte verfluchte Relikte, alle acht Zeitphasen und begrenzte fiktionale Resolve-/Dread-Ressourcen, Duellaktionen mit JSON-Wiederherstellung, faire deterministische Gleichstandsauflösung, echte einmalige Wiederbelebung und Duellausschluss, tatsächliche Stun-Sperre nach übersprungenem Zug und unabhängige begrenzte Rufachsen. Die übrigen Kampagnen-, Deployment-, Persistenz- und Modultests sind Bestandteil der getrennten Release-Regression.

Die Gesamtmessung dauerte 630,4 Sekunden reine Kampfausführung mit fünf Prozessen (549,88 Sekunden normale Kämpfe, 80,06 Sekunden Duelle); die zusätzliche legale Charakter-Vorbereitung dauerte 177,5 Sekunden unter paralleler Regressionslast. Zwei abgebrochene **Vorbereitungsversuche** wegen einer falschen Testannahme (keine direkt ausgerüstete Stun-Fähigkeit) und einer kurzzeitigen Schema-Schreibüberschneidung lieferten keine gezählten Kämpfe. Der abgeschlossene Hauptlauf umfasst den geprüften vollständigen Endstand der generischen Kampf-, Duell-, Ausrüstungs- und Zeitmechanik. Das vertrauenslokale optionale JSON-Profilcheckpoint verhindert lediglich erneutes Erzeugen exakt gleicher autoritativer Startprofile; Ergebnisse werden nie gespeichert oder wiederverwendet, sondern vollständig erneut gespielt.

### Abgleich mit dem ausgelieferten Modul

Ein abschließender direkter Registry-Test des ausgelieferten Moduls war gültig. Der finale Mechanikdatensatz-SHA-256 stimmt **exakt** mit dem eingefrorenen Hauptlauf überein: `3c756cb8510dac253c03ddab6f9b212dc6441c84cc872bb07bcdb2b26a33793a`. Der abschließende Inhalts-SHA-256 lautet `3115b4f301db06c154fa84e43adc5e5223e706ed1e2da9f0ab885fd1f5f15e5d`; der Unterschied betrifft später abgeschlossene Kampagnen-/Katalog-/Darstellungsdaten außerhalb des generischen Kampftests. Der finale Engine-SHA-256 `db983505ce3a8e6cc3c7db6d7fb8e12cc7d8f2284cabc5f251d6ab63a4db17df` entspricht exakt dem dokumentierten Quellstand am Testende. Die zeitgleich hinzugekommenen regionalen Entdeckungs-/Anzeige- und Kampagnen-Metadaten ändern nach Prüfung des zuständigen Engine-/Modul-Teams weder die eingefrorenen Stats und Phasen noch die generischen Kampf-/Duellentscheidungen. Die gesonderten Kampagnen- und UI-Funktionen wurden in den Release-Regressionsprüfungen ausgeführt. Keine Balancing-Änderung nach den 12.000 gezählten Kämpfen vorgenommen.
