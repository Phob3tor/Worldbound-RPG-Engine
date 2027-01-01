# Wild Dominion – reproduzierbarer Balancing-Test

**10.000 tatsächlich ausgeführte, vollständige Engine-Kämpfe**. Hinzu kommen 57 tatsächliche Vergleichskämpfe zur Überprüfung der Beschleunigung (nicht in der geforderten Anzahl).
Seed: 1072027. 4766 unterschiedliche Ausgangsaufstellungen (ohne Kampfseed und Synergie-Umschalter), 6045 konkrete Charakterprototypen, 311 Tier-/Rassevarianten, 20 Klassen, 16 Tiergruppen und 6 Größenkategorien.
Laufzeit der eigentlichen Simulation: 334.3 Sekunden mit 5 Worker-Prozessen.

Die Simulation nutzt die unveränderte Kampflogik und tatsächliche KI (`hard`). Pro Aufstellung wird mit demselben Seed auf beiden Seiten gespiegelt. Die einzige Beschleunigung ist die kurzlebige Memoisierung reiner KI-Bewertungen und identischer initialer Kampfeinheiten. Der vollständige Kampfzustand wurde vorher in unbeschleunigten und beschleunigten Läufen verglichen; ausschließlich Zeitstempel wurden ausgeklammert. Kein analytisches Ersatzmodell und keine erfundenen Kampfergebnisse.
Die Aufstellungen mischen unterschiedliche Klassen, Taxa und Entwicklungsstufen. Gezielte Kontrollgruppen vergleichen möglichst dieselbe Tierart, Klasse, Stufe und Begleiter. Testprofile für einzelne Fähigkeiten nutzen nur tatsächlich erlernbare Fähigkeiten und legale Loadout-Slots. Ergebnisse sind eine reproduzierbare Stichprobe, keine universelle Meta-Rangliste. Gemischte Teamstatistiken enthalten Kompositions- und Stichprobeneinflüsse; der kontrollierte Fokus ist aussagekräftiger.

| Teamgröße | Kämpfe |
|---|---:|
| 1v1 | 3736 |
| 2v2 | 4068 |
| 3v3 | 1864 |
| 5v5 | 332 |

## Szenarien und Beendigung

| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |
|---|---:|---:|---:|---:|---:|---:|
| beagle | 300 | 158 | 52 | 90 | 67,67 % | 31.52 |
| flight | 600 | 283 | 308 | 9 | 47,92 % | 20.638 |
| matched_class | 1200 | 608 | 577 | 15 | 51,29 % | 19.962 |
| matched_group | 1200 | 556 | 606 | 38 | 47,92 % | 20.918 |
| random | 3400 | 1703 | 1645 | 52 | 50,85 % | 20.44 |
| rank | 600 | 76 | 524 | 0 | 12,67 % | 19.273 |
| size | 700 | 312 | 375 | 13 | 45,50 % | 20.749 |
| skill_probe | 600 | 268 | 295 | 37 | 47,75 % | 28.6 |
| synergy_off | 400 | 238 | 162 | 0 | 59,50 % | 21.543 |
| synergy_on | 400 | 238 | 156 | 6 | 60,25 % | 21.483 |
| venom | 600 | 268 | 326 | 6 | 45,17 % | 18.765 |
Durchschnitt 21.211 Runden; Median 20.0; 95. Perzentil 38; maximal 45; 266 Remis an der Rundengrenze. 708.763 tatsächliche ausgeführte Fertigkeits-/Basisaktionen. Jeder gezählte Kampf endete vollständig; HP, AP, Statusdauer, Stapel und Ressourcen wurden nach jedem Kampf auf zulässige Grenzen geprüft.

## Klassen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| guardian | 2906 | 1595 | 1095 | 216 | 58,60 % | 152 / 65,79 % |
| endurance_hunter | 2858 | 1585 | 1197 | 76 | 56,79 % | 170 / 63,53 % |
| juggernaut | 1334 | 713 | 594 | 27 | 54,46 % | 100 / 54,00 % |
| survivor | 3048 | 1522 | 1285 | 241 | 53,89 % | 166 / 67,47 % |
| territorial_defender | 1418 | 747 | 644 | 27 | 53,63 % | 94 / 53,72 % |
| ambusher | 1622 | 824 | 785 | 13 | 51,20 % | 102 / 59,80 % |
| berserker | 2228 | 1120 | 1080 | 28 | 50,90 % | 140 / 58,57 % |
| apex_predator | 1876 | 937 | 920 | 19 | 50,45 % | 136 / 46,32 % |
| aerial_hunter | 874 | 437 | 433 | 4 | 50,23 % | 66 / 50,00 % |
| burrower | 1118 | 536 | 532 | 50 | 50,18 % | 76 / 57,89 % |
| swarm_fighter | 1386 | 684 | 680 | 22 | 50,14 % | 92 / 51,09 % |
| opportunist | 3114 | 1508 | 1589 | 17 | 48,70 % | 184 / 46,47 % |
| alpha | 910 | 429 | 464 | 17 | 48,08 % | 74 / 47,97 % |
| scavenger | 1518 | 699 | 764 | 55 | 47,86 % | 96 / 55,21 % |
| pack_hunter | 1024 | 484 | 536 | 4 | 47,46 % | 78 / 41,03 % |
| disruptor | 2668 | 1242 | 1406 | 20 | 46,93 % | 188 / 39,36 % |
| constrictor | 592 | 269 | 311 | 12 | 46,45 % | 70 / 38,57 % |
| trickster | 3238 | 1403 | 1783 | 52 | 44,13 % | 184 / 31,52 % |
| venomous | 1248 | 535 | 697 | 16 | 43,51 % | 72 / 42,36 % |
| scout | 3268 | 1373 | 1847 | 48 | 42,75 % | 160 / 31,25 % |

## Tiergruppen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| birds_of_prey | 2364 | 1241 | 1065 | 58 | 53,72 % | 154 / 49,35 % |
| marsupials | 1898 | 992 | 868 | 38 | 53,27 % | 136 / 53,68 % |
| scaled_predators | 2484 | 1270 | 1167 | 47 | 52,07 % | 150 / 54,33 % |
| primates | 1820 | 913 | 842 | 65 | 51,95 % | 164 / 52,74 % |
| amphibians | 2012 | 1012 | 934 | 66 | 51,94 % | 152 / 44,08 % |
| other_birds | 2566 | 1313 | 1226 | 27 | 51,70 % | 150 / 56,00 % |
| arthropods | 3204 | 1563 | 1592 | 49 | 49,55 % | 144 / 50,35 % |
| small_mammals | 2568 | 1223 | 1250 | 95 | 49,47 % | 170 / 55,29 % |
| felids | 2524 | 1219 | 1256 | 49 | 49,27 % | 142 / 47,89 % |
| serpents | 3304 | 1591 | 1643 | 70 | 49,21 % | 158 / 44,62 % |
| canids | 4516 | 2125 | 2220 | 171 | 48,95 % | 138 / 52,17 % |
| herd_animals | 2256 | 1072 | 1141 | 43 | 48,47 % | 146 / 49,32 % |
| suids | 1472 | 698 | 756 | 18 | 48,03 % | 138 / 39,13 % |
| mustelids | 1936 | 919 | 1001 | 16 | 47,88 % | 160 / 60,31 % |
| bears | 1480 | 669 | 732 | 79 | 47,87 % | 142 / 45,77 % |
| giants | 1844 | 822 | 949 | 73 | 46,56 % | 156 / 43,27 % |

## Größenklassen

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| tiny | 9272 | 4663 | 4426 | 183 | 51,28 % | 232 / 60,34 % |
| small | 10398 | 5095 | 4964 | 339 | 50,63 % | 232 / 56,25 % |
| large | 7424 | 3553 | 3642 | 229 | 49,40 % | 232 / 43,53 % |
| medium | 7442 | 3602 | 3757 | 83 | 48,96 % | 232 / 43,97 % |
| colossal | 1094 | 515 | 538 | 41 | 48,95 % | 240 / 48,54 % |
| huge | 2618 | 1214 | 1315 | 89 | 48,07 % | 232 / 47,41 % |

## Seltenheitsränge

| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 172 | 95 | 77 | 0 | 55,23 % | 172 / 55,23 % |
| 6 | 5940 | 2721 | 2393 | 826 | 52,76 % | 256 / 94,53 % |
| 3 | 10988 | 5446 | 5536 | 6 | 49,59 % | 256 / 32,42 % |
| 1 | 12956 | 6405 | 6551 | 0 | 49,44 % | 172 / 7,56 % |
| 4 | 8020 | 3897 | 3991 | 132 | 49,41 % | 172 / 51,74 % |
| 5 | 172 | 78 | 94 | 0 | 45,35 % | 172 / 45,35 % |
Score = (Siege + ½ Remis) / Auftritte. Rangvergleiche halten die Stufe innerhalb des niedrigeren Ranglimits konstant und verwenden dieselbe Grundidentität; unterschiedliche freigeschaltete Entwicklungsoptionen sind beabsichtigt.

## Mythischer Beagle gegen größere Tiere

Entwickelte Beagle-Profile: 24, maximal 3 tatsächlich kompatible aufgewertete Ausrüstungsteile und 20 tatsächliche belegte Talentränge.
| Vergleich | Kämpfe | Beagle-Siege | Gegner-Siege | Remis | Beagle-Score |
|---|---:|---:|---:|---:|---:|
| Mythisch vs. mythisch | 200 | 58 | 52 | 90 | 51,50 % |
| Mythisch vs. episch | 100 | 100 | 0 | 0 | 100,00 % |

| Größeres Gegnertaxon | Kämpfe | Beagle-Siege | Beagle-Score (alle Rangvergleiche) |
|---|---:|---:|---:|
| acinonyx_jubatus | 2 | 2 | 100,00 % |
| alces_alces | 2 | 2 | 100,00 % |
| boa_constrictor | 2 | 2 | 100,00 % |
| bubalus_bubalis | 2 | 2 | 100,00 % |
| casuarius_casuarius | 2 | 2 | 100,00 % |
| ceratotherium_simum | 24 | 12 | 62,50 % |
| choeropsis_liberiensis | 4 | 2 | 50,00 % |
| chrysocyon_brachyurus | 6 | 6 | 100,00 % |
| connochaetes_gnou | 4 | 4 | 100,00 % |
| crocodylus_porosus | 2 | 2 | 100,00 % |
| dicerorhinus_sumatrensis | 8 | 0 | 25,00 % |
| diceros_bicornis | 16 | 10 | 75,00 % |
| domestic_dog | 12 | 12 | 100,00 % |
| elephas_maximus | 8 | 2 | 50,00 % |
| equus_ferus | 4 | 4 | 100,00 % |
| equus_grevyi | 2 | 2 | 100,00 % |
| equus_quagga | 2 | 2 | 100,00 % |
| equus_zebra | 6 | 6 | 100,00 % |
| gorilla_beringei | 2 | 2 | 100,00 % |
| gorilla_gorilla | 4 | 4 | 100,00 % |
| helarctos_malayanus | 6 | 4 | 83,33 % |
| hippopotamus_amphibius | 10 | 4 | 60,00 % |
| hylochoerus_meinertzhageni | 2 | 2 | 100,00 % |
| loxodonta_africana | 4 | 0 | 0,00 % |
| loxodonta_cyclotis | 14 | 4 | 57,14 % |
| macropus_giganteus | 2 | 2 | 100,00 % |
| melursus_ursinus | 16 | 4 | 56,25 % |
| ophiophagus_hannah | 2 | 2 | 100,00 % |
| osphranter_rufus | 2 | 2 | 100,00 % |
| panthera_leo | 10 | 0 | 40,00 % |
| panthera_tigris | 2 | 2 | 100,00 % |
| rhinoceros_sondaicus | 14 | 6 | 57,14 % |
| rhinoceros_unicornis | 12 | 6 | 66,67 % |
| struthio_camelus | 2 | 2 | 100,00 % |
| tapirus_terrestris | 2 | 2 | 100,00 % |
| tragelaphus_strepsiceros | 4 | 4 | 100,00 % |
| tremarctos_ornatus | 4 | 4 | 100,00 % |
| ursus_americanus | 12 | 4 | 50,00 % |
| ursus_arctos | 46 | 14 | 52,17 % |
| ursus_maritimus | 8 | 2 | 50,00 % |
| ursus_thibetanus | 10 | 6 | 80,00 % |
| varanus_salvator | 2 | 2 | 100,00 % |

Zusätzlicher ausdrücklich auf Beagle und Jack Russell Terrier gegen Afrikanischen Buschelefanten gerichteter Test: 80 tatsächliche gespiegelte Duelle, jeweils Rang 6, Level 150, gleiche Klasse und auf beiden Seiten 3–3 echte kompatible, aufgewertete Ausrüstungsteile und 20–20 belegte Talentränge.
| Rasse | Kämpfe | Hunde-Siege | Elefanten-Siege | Remis | Hunde-Score |
|---|---:|---:|---:|---:|---:|
| beagle | 40 | 12 | 10 | 18 | 52,50 % |
| jack_russell | 40 | 16 | 8 | 16 | 60,00 % |
Die kleinen mythischen Charaktere sind damit nachweislich konkurrenzfähig, aber nicht automatisch überlegen. 34 Duelle erreichten das Rundenlimit und endeten als Remis. Das ist bei voll ausgebauten defensiven 1v1-Paarungen ein gezielter Balancing-Hinweis. Prüfsumme des Zusatztests: `a67189626da7fde9d9be6dd816c89f947f200b177270076686cd54a0afac12ed`.

## Gift, Luftkampf und Umgebung

Gift-Fokus gegen nicht giftorientierte Klassen: 600 Kämpfe, Score der Giftseite 45,17 %. Flugfähige gegen bodengebundene, klassenkompatible Gegner: 600 Kämpfe, Score der Flugseite 47,92 %. Beide sind kontrollierte Stichproben, keine Garantie für jede einzelne Fähigkeit.
Giftartige Schadenstypen zusammen: 201.274 tatsächlich abgezogene TP / 22.843.554 gesamter geloggter TP-Schaden (0,88 %); direkte Giftangriffe und periodischer Schaden sind dabei gemeinsam gezählt. Statusanwendungen und Resists sind vollständige Ereigniszähler, nicht aus abgeschnittenen Kampfprotokollen geschätzt.
- burrowed: 11 Anwendungen, 0 Widerstände.
- poisoned: 1.256 Anwendungen, 1.080 Widerstände.
- venomous: 1.264 Anwendungen, 777 Widerstände.
2998 tatsächliche Kämpfe mit ausgewählter Umgebung; 36 unterschiedliche Szenen.

Zusätzlicher gleichgroßer 1v1-Kontrolltest: 200 tatsächliche gespiegelte Kämpfe bei gleicher Klassen-/Rang-/Levelstufe; fliegend 114 Siege, 80 Niederlagen, 6 Remis, Score 58,50 %. Diese Versuche kommen **zusätzlich** zur 10.000er-Stichprobe hinzu. Sie kontrollieren Körpergröße, aber nicht sämtliche Unterschiede zwischen Taxa.
| Größe | Kämpfe | Flug-Siege | Gegner-Siege | Remis | Flug-Score |
|---|---:|---:|---:|---:|---:|
| medium | 68 | 36 | 28 | 4 | 55,88 % |
| small | 66 | 36 | 30 | 0 | 54,55 % |
| tiny | 66 | 42 | 22 | 2 | 65,15 % |
Der Zusatztest hatte 6 Remis an der Rundengrenze; seine Mechanikdatensatz-Prüfsumme ist `a67189626da7fde9d9be6dd816c89f947f200b177270076686cd54a0afac12ed`.

## Synergien: kontrollierter Ein-/Ausschaltversuch

Dieselben spezialisierten vs. gemischten Teams: 400 Kämpfe mit, 400 ohne Synergien. Spezialisten-Score mit Synergien 60,25 %, ohne 59,50 %; Differenz +0.75 Prozentpunkte.
Maximal beobachtete auf eine einzelne Einheit angewandte Synergiemodifikatoren: accuracy +0.076, attack +0.023, crit +0.073, defense +0.091, evasion +0.068, healing +0.023, initiative +0.091, resistance +0.068, status_accuracy +0.050, status_resistance +0.068.
Maximal einzelner protokollierter Schadensbonus aus einer direkten Team-Synergie: 0.000. Aktivierungen und konkrete Synergieprocs sind getrennt gezählt. Die datengetriebenen Status-Kombinationen laufen zusätzlich über die allgemeine Kombomechanik; in den tatsächlichen Kämpfen wurden 3.357 solche Kombos ausgelöst. Diese Mechanik bleibt in beiden Synergie-Testarmen aktiv.
| Synergie | Aktive Teamzustände | Komboprocs |
|---|---:|---:|
| wd_aerial | 450 | 0 |
| wd_burrow | 794 | 0 |
| wd_diverse | 2658 | 0 |
| wd_habitat | 5694 | 0 |
| wd_mixed_move | 3412 | 0 |
| wd_pair_0 | 28 | 0 |
| wd_pair_1 | 152 | 0 |
| wd_pair_2 | 122 | 0 |
| wd_pair_3 | 78 | 0 |
| wd_pair_4 | 136 | 0 |
| wd_pair_5 | 278 | 0 |
| wd_pair_6 | 58 | 0 |
| wd_pair_7 | 150 | 0 |
| wd_pair_8 | 110 | 0 |
| wd_pair_9 | 128 | 0 |
| wd_size | 1816 | 0 |
| wd_swim | 766 | 0 |

## Fähigkeitsbibliothek und Nutzungsabdeckung

351 aktive und 91 passive Fähigkeiten. 351 aktive Fähigkeiten erschienen in tatsächlichen Kampfloadouts, 343 wurden mindestens einmal ausgeführt. Basisschlag: 409.090 Aktionen; Warten: 0 Aktionen.
Nie ausgeführt trotz mindestens 20 Loadout-Auftritten: 6. Seltener exponiert und nicht verwendet: 2. Nicht in dieser Stichprobe erschienen: 0.
| Fähigkeit | Loadout-Auftritte | Einsätze |
|---|---:|---:|
| Scent Trail (`wd_taxon_scent_trail`) | 1244 | 0 |
| Hidden Stillness (`wd_ambusher_hidden_stillness`) | 140 | 0 |
| Silent Focus (`wd_apex_predator_silent_focus`) | 42 | 0 |
| Group Awareness (`wd_scout_group_awareness`) | 32 | 0 |
| Aerial Coordination (`wd_aerial_hunter_aerial_coordination`) | 30 | 0 |
| Intense Focus (`wd_berserker_intense_focus`) | 22 | 0 |
Ein nie gewählter Skill ist ein Prüfhinweis für die KI-Gewichtung oder die getestete Situation, nicht automatisch für menschliche Spieler nutzlos. Passive Fähigkeiten werden nicht als KI-Auswahl gewertet.
Für alle gezielten aktiven Fähigkeitsproben konnte eine legale Figur gefunden werden.

## Reproduzierbarkeit und Grenzen

Ausführung aus dem Projektordner:
`PYTHONPATH=backend python tests/balance_wild.py --workers 4`

Vollständiger Moduldatensatz SHA-256: `057e0e981d1fdbb3d370bb007615948acd5ea2e4b2b967d264b128c55f43b6b9`.
Mechanikdatensatz SHA-256: `06dfce51000c13cafd06882613ceb16cfc545c79051bf365fde2fe00524e76df`.
Engine-Mechanikquellen SHA-256: `c8273af615e2bcd9cdaf9a5c7a4a60da559c33eb9135384f0aa420399cd2abb2`.
Mechanikquellen nach dem Lauf SHA-256: `b5f51a014c09443263272dfafb7d0312e948c6944437f4c9c88dad12ebda98cc`. Der Hauptlauf verwendete den eingefrorenen Ausgangsstand; etwaige Änderungen werden im Release-Testbericht getrennt geprüft.

Die maschinenlesbaren Messwerte stehen in `docs/wild-dominion-balance.json`, einschließlich aller Taxa, Rassevarianten, Bewegungstypen, Fähigkeiten und kontrollierten Vergleiche. Diese Simulation ist ein abstraktes Spielmodell, keine zoologische Kampfvorhersage. Lokale GPU-Inferenz und FLUX-Bildqualität sind nicht Bestandteil dieser Kampfsimulation.

## Bewertung und konkrete Empfehlungen

**Kein kritischer mechanischer Blocker für diese Veröffentlichung.** Alle 10.000 Hauptkämpfe endeten vollständig; 266 davon erreichten die feste Grenze von 45 Runden (2,66 %). Das sind **endliche Remis, keine Endlosschleifen**. Die zusätzlichen Duelle voll ausgebauter mythischer Charaktere zeigen allerdings eine deutlich höhere Remisrate: im Haupt-Beagle-Vergleich gegen ebenfalls mythische große Tiere 90 von 200, im gezielten Hund-gegen-Elefant-Vergleich 34 von 80. Das sollte bei einem späteren Feinschliff der späten Progression priorisiert werden, ohne frühe Heilungs- und Schutzrollen pauschal abzuwerten.

1. **Defensive Ausdauerklassen versus aktive Taktikrollen:** Survivor erzielt in den kontrollierten Fokusvergleichen 67,47 % (166 Auftritte), Guardian 65,79 % (152) und Endurance Hunter 63,53 % (170). Scout erreicht 31,25 % (160), Trickster 31,52 % (184). Das ist ein relevantes Ungleichgewicht in der gemischten Stichprobe. Survivor besitzt bewusst viele Heilungs-/Schildfertigkeiten und keine direkten eigenen Angriffs-Skills; Guardian verfügt über neun Schild- und fünf Heileffekte in seiner Klassenbibliothek. Scout und Trickster investieren zahlreiche Aktionen in Aufklärung, Kontrolle und Ressourcenhilfe. Die 1v1-Anteile können Support-Rollen systematisch unterschätzen. **Empfehlung:** zuerst getrennte, gleichstufige 3v3/5v5-Fokusvergleiche mit identischen Begleitern und Messung von Zugverhinderung, Ressourcentransfer und Schutzleistung. Wenn Scout/Trickster dort ebenfalls klar zurückliegen, zuerst ihre situative KI-Nutzenbewertung verbessern. Erst danach eine kleine einzelne Änderung erwägen, z. B. 5–10 % mehr Schaden bei ausgewählten schwachen direkten Aktionen oder etwas stärkere sinnvolle Markierungs-/Kontrollanwendungen, nicht beides gleichzeitig. Keine pauschale Halbierung der Tankheilung.

2. **Endgame-Duelle:** Der allgemeine Remisanteil ist klein, aber die voll entwickelten gleichrangigen Duelle bleiben öfter an der Rundengrenze hängen. Wenn kürzere Duelle gewünscht werden, wäre ein enger zusätzlicher spätrundenbezogener Druck ab etwa Runde 30 sinnvoll, z. B. stärkere Abnahme der Heilungs-/Schildwirkung ausschließlich in dieser Schlussphase. Die bereits aktive Attrition beginnt bei Runde 10; ein globaler Frühspiel-Nerf wäre durch diese Daten nicht gerechtfertigt. Nach einer Änderung dieselben 80 direkten Hund-Elefant-Paarungen sowie gleichrangige defensive Teamkämpfe erneut ausführen und den vollständigen Balancing-Lauf mit identischem Seed wiederholen.

3. **KI-Fähigkeitswahl:** Alle 351 aktiven Skills waren in legalen Loadouts vertreten, 343 tatsächlich gewählt. Scent Trail war bei 1.244 Loadout-Auftritten ohne einen einzigen Einsatz: 2 AP für zwei Markierungsstatus, aber kein unmittelbarer Schaden. Die nächste sinnvolle Maßnahme ist ein kontextabhängiger KI-Nutzenbonus für einen frischen Jagdmarker, wenn ein lebender passende Kombofertigkeiten tragender Verbündeter daraus tatsächlich profitieren kann; bereits aufliegende Marker, Solo-Situationen ohne Partner und nutzlose Ziele bleiben niedrig bewertet. Erst wenn das nicht reicht, testweise AP-Kosten von 2 auf 1 **oder** einen kleinen direkten Schadensanteil hinzufügen. Hidden Stillness (140) ist Rückzug/Feigned Death plus Reinigung; in 1v1 ist verminderte Zielpriorität naturgemäß weniger wertvoll. Silent Focus (42) und Intense Focus (22) sollten in der KI nur dann stärker bewertet werden, wenn Reinigung, fehlende Ressource oder frische Buffs tatsächlich einen Nutzen erzeugen. Group Awareness (32) und Aerial Coordination (30) transferieren Ressourcen; hier sollte die KI die konkret fehlenden Ressourcen eines Verbündeten und die damit freigeschaltete nächste Fertigkeit stärker berücksichtigen. Earth Ripple und Crushing Grip waren jeweils nur zweimal im Loadout; das ist keine ausreichende Evidenz für einen Buff. Die Anzeige allein belegt nicht, dass die manuell einsetzbaren Fähigkeiten nutzlos sind.

4. **Größen, Tiergruppen, Gift, Luft und Synergien:** Kleine und winzige Tiere sind im kontrollierten Vergleich mit 56,25 % bzw. 60,34 % nicht benachteiligt. Die Tiergruppen reichen von 39,13 % (Suids) bis 60,31 % (Mustelids), ohne eine Gruppe mit einem extremen Vorsprung. Giftseite 45,17 %; der tatsächlich geloggte Giftschaden beträgt weniger als 1 % des gesamten TP-Schadens, daher besteht aktuell kein Anlass für einen generellen Gift-Nerf. Flugseite 47,92 % in der Hauptstichprobe bzw. 58,50 % im zusätzlichen gleichgroßen, klassenkontrollierten Test. Die getestete Bodenmitigation schützt nur vor entsprechend markierten Bodenfertigkeiten, während normale Aktionen und Gegenmaßnahmen erreichbar bleiben. Spezialisierte Teams erreichen mit Synergien 60,25 % statt 59,50 % mit exakt gleichen Aufstellungen und Seeds ohne die Teamsynergien; +0,75 Prozentpunkte. Maximal gemessener Einzelmodifikator 9,1 %. Keine globale Synergieabschwächung erforderlich.

5. **Konkretes Ziel für kleine Tiere erreicht:** Im direkten finalen Level-150-Vergleich mit gleicher Klasse und beidseitig drei kompatiblen, aufgewerteten Ausrüstungsteilen und 20 Talenträngen gewann der Beagle 12 von 40 Duellen gegen den Afrikanischen Buschelefanten (10 Niederlagen, 18 Remis; Score 52,50 %). Der Jack Russell Terrier gewann 16 von 40 (8 Niederlagen, 16 Remis; Score 60,00 %). Größe allein war keine automatische Rangordnung der Stärke. Die hohe Remisrate beider voll entwickelter Hunde ist als separater Ausdauerhinweis dokumentiert.

## Release-Abgleich und zusätzliche verifizierte Tests

Der eingefrorene Ausgangsstand des Hauptlaufs wurde nach dem Start ausschließlich durch zwei nicht kampfmechanische Korrekturen an Wild ergänzt: ein reproduzierbarer Herkunftslebensraum aus den kanonischen Habitaten (Anzeige/Biografie/Porträt) sowie die fachlich korrekte Zuordnung von Haut statt Krallen bei 26 Schweineartigen-/Primatenvarianten. Der Audit nutzt für ausgerüstete Profile ausschließlich die universellen legalen Slots Muskeln, Sinne und Widerstandsfähigkeit, nicht Krallen oder Haut.

Der separate automatisierte Abgleich in `tests/test_wild_dominion_balance.py::test_post_snapshot_origin_and_natural_slot_corrections_noncombat` bestand **für alle 26 betroffenen Varianten sowie Beagle, Adler, Maulwurf und Afrikanischen Buschelefanten**: identische abgeleitete Stats, Rang, Klasse, Traits, Potenzial, erlernte und ausgerüstete Fähigkeiten, passive Effekte, vollständig identische initiale Kampfeinheit abgesehen ausschließlich von den zwei beschreibenden Feldern natural_slots und origin_habitat_id sowie identische Eignung der drei Audit-Ausrüstungsslots. Keine Kampflogik liest origin_habitat_id. Somit ändern diese beiden Korrekturen keinen der getesteten Kampfeingänge. Der gleichgroße Flug- und der direkte Hunde-Elefanten-Zusatztest liefen bereits auf diesem finalen korrigierten Stand (Content SHA-256 `e39d23c2312a438357dfe244ed624b3127e6b7059f8c0f8388af5cde8169d50a`, Mechanikdatensatz SHA-256 `a67189626da7fde9d9be6dd816c89f947f200b177270076686cd54a0afac12ed`).

Die vier gezielten Haupttests in `tests/test_wild_dominion_balance.py` bestanden ebenfalls: Erzeugung **aller 311 Varianten aus allen 16 Tiergruppen** und tatsächliche legal kompatible Loadouts; Erzeugbarkeit aller 20 Klassen und anatomische Klassenausschlüsse; 256 paarweise identische Standard-Token-Seltenheitswürfe für Beagle und Löwe sowie Aufwertung eines gewöhnlichen Hundes bis Mythic ohne Verlust der unveränderlichen Eigenschaften; tatsächliche Flug-/Bodenmitigation, lokale Habitatboni, auflösbare Rückzugs-Zielmechanik sowie passende und unzulässige natürliche Ausrüstung und Fähigkeiten. Die extra Nachprüfung der beiden Metadatenkorrekturen macht fünf erfolgreiche gezielte Tests.

Hauptsimulation: 10.000 Kämpfe; vorab 200 separate Rauchtest-Kämpfe; zusätzliche kontrollierte Simulationen: 200 gleichgroße Flug-/Bodenvergleiche sowie 80 voll entwickelte Hund-Elefant-Duelle. Die vollständigen Gleichheitsprüfungen der Memoisierung zählen jeweils nicht zu den geforderten 10.000 Hauptkämpfen. Alle Zahlen bezeichnen tatsächlich durchlaufene Engine-Kämpfe; Haupt- und Zusatzdatensätze bleiben getrennt. Es wurden bewusst keine kampfmechanischen Werte nach Messung des Hauptlaufs verändert. Die genannten Empfehlungen sind Ansatzpunkte für einen späteren Balance-Patch, keine stillen Änderungen an dieser Veröffentlichung.
