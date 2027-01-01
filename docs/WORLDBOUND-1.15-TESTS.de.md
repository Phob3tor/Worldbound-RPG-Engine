# Worldbound RPG Engine 1.15.0 – Prüfbericht

## Modul und Datenintegrität

Reale Registry-Prüfung aller 17 Module sowie der optionalen Modulvorlage nach der endgültigen Umbenennung auf `embers_of_resistance`: bestanden. Alle 1.186 Quelldateien der 16 bisherigen Module wurden zusätzlich bytegenau mit dem ausgelieferten 1.14.0-Komplettpaket verglichen; sie sind unverändert.

| Daten | Embers of Resistance | Gesamtengine |
|---|---:|---:|
| Klassen | 30 | 378 |
| Fähigkeiten | 540 | 7.274 |
| Kampagnenmissionen | 50 | 688 |
| Widerstandsnetzwerke | 12 | – |
| Ausrüstungsdefinitionen | 112 | – |
| Ausrüstungsslots | 14 | – |
| Traits | 84 | – |
| Talentbäume | 42 | – |
| Gewählte historische Herkunftspools | 26 | – |
| Vorkriegsberufe | 25 | – |
| Gebiete / Einrichtungen | 12 / 12 | – |
| Einmalige regionale Meilensteine | 72 | – |
| Kanonische Gegner und Beteiligte | 166 | – |
| Bosse / Raids / Expeditionen | 16 / 8 / 12 | – |
| Eingebettete SVGs | 32 | – |

## Gezielte Prüfungen

- 90 tatsächlich ausgeführte repräsentative Aktionsprüfungen, alle 30 Klassen; Prüfung der Rechte, Ressourcen, Status- und Wertegrenzen. Zwei Tests bestanden.
- 16 fokussierte synthetische Team-Support-Tests und 39 Regressionen der bisherigen Spezialmechaniken bestanden. Separater Stresstest: 100 reale Begegnungen, 15.827 Aktionen, elf identische Wiederholungen; 40/40 der gewaltfreien Zielbegegnungen ohne HP-Veränderung. Bei den 60 punktuell supportlastigen 5v5-Begegnungen 10 Siege für bunt zusammengesetzte Teams, 12 für Einzelfraktionsteams und 38 Unentschieden. Die hohe Unentschiedenquote bleibt eine gestalterische Grenze, keine perfekte Balancebehauptung. Zusätzlich 29/29 separat tatsächlich ausgelöste psychologische Fähigkeiten ohne HP- oder Schildverlust, mit begrenzten Moral-/Resolve-Effekten. Die HP-fokussierte Automatik wählte in dieser gemischten Stichprobe direkte psychologische Angriffe selten bzw. gar nicht; bei manuell ausgelösten Aktionen funktionierte der Effekt.
- Fünf Kampagnentests bestanden, darunter tatsächliche erste Abschlüsse und ein dreistufiges Raid-Ergebnis. Alle 35 einmaligen humanitären/dialogischen Kampagnenmissionen mit einem Rang-1-Referenzteam und realem Zielzustand getestet; alle Pflichtziele innerhalb des jeweiligen Zeitlimits, keine HP-Veränderung. Wiederholung und Auto-Farming serverseitig abgelehnt; doppelte Abrechnung auch bei vor Abschluss parallel erstelltem Kampf verhindert.
- Sechs Regionaltests im endgültigen Modul bestanden, einschließlich authentifizierter HTTP-Aufgaben, allein durch nicht kämpferische Beiträge möglicher Freischaltung, einmaliger Rekrutierungserlaubnis, Materialgrenzen, Ruf ohne fingierte Siege und portabler Profilwiederherstellung.
- Charakterhintergründe: 312 Kombinationen aus Netzwerk und Herkunft, 60 Klassen-/Geschlechtskombinationen; keine demografischen Attributsvorteile. Authentifizierte HTTP-Tests einschließlich privatem Dossier, einmaligen geschichtlichen Meilensteinen, kampagnengebundener hypothetischer Zukunft und portablem Import. Die erste fokussierte Suite bestand drei Tests.
- 19 gezielte Art-Tests, inklusive unveränderter Compact-Zahlen der bisherigen 16 Welten. Embers Gegner: 254 detailliert / 218 kompakt (wiederverwendbare 72 / 36), 1.526 geteilte Nicht-Gegner-Motive. Authentifizierte echte HTTP-Anfragen an einen lokalen ComfyUI-Mock: Installationscover, Gruppenporträt, Landschaft, Missions-/Fraktions-/Moralicons und zivile Krankenstation als JPEG; 128×128 und 512×288, zweitem Profil sichtbar. Privates Portrait und Dossier bei Rekrutierung bleiben nicht öffentlich.

## Kontinuierliche Generierung

Bestehende Warteschlangenlimits bleiben erhalten. Persistenter Gesamtauftrag, drei automatische Chargen in einem deterministischen Dispatcher-Test (1.205 Hintergrund-/Icon-Ziele: 600 + 600 + 5; 365 Gegnerporträts: 180 + 180 + 5). Nach simuliertem Prozessabbruch zwischen Child-Job-Commit und Cursor-Commit wurden bereits angelegte Jobs erkannt, nicht doppelt beauftragt. Pause/Fortsetzen und Abbruch geprüft, ein absichtlich fehlgeschlagenes Ziel blieb terminal und führte nicht zu Endlosschleifen. Zusätzlich echte Kataloge und normaler Worker mit kleinem Cap: fünf Hintergrund-/Icon- und fünf Gegnerbilder über jeweils drei Chargen an einen gemockten ComfyUI-Ausführungspfad, ohne Browser und mit JPEG-Prüfung. Sechs Tests bestanden; zusätzliche vier bestehende Art-Tests bestanden. Reale GPU-Leistung, CUDA und Docker-Start auf Patricks Hardware sind nicht Bestandteil dieser Mock-Prüfungen.

## Vollständige Regression

706 eindeutige automatisierte Testfälle in vier getrennten Shards (156 + 179 + 171 + 200), keine übersprungenen Tests. Drei Shards vollständig bestanden; im vierten musste eine ältere Testfixture `test_chronicle_dedup_validation_and_legacy_noop` die neue optional chronikfähige Welt berücksichtigen. Nach Anpassung ausschließlich der Fixture wurde genau dieser zuvor fehlgeschlagene Test erneut erfolgreich ausgeführt. Damit haben alle 706 Fälle einen bestandenen Lauf. Die gemeinsame Warnung betrifft die veraltete AnyIO-BlockingPortal-Aliasverwendung in Starlette.

Die finalen Katalog- und Engine-Hashes entsprechen exakt den für die 10.000 Simulationen verwendeten Quellen. Verpackungsskript: `scripts/package_worldbound_1150.py`; prüft alle sieben ZIPs, Rekonstruktion des Gesamtpakets per Update-Overlay, unveränderte bisherige Module und Workflows. ZIPs enthalten keine Nutzerdaten, KI-Modelle oder erzeugten Laufzeitbilder.

## Upgrade, Frontend

Die ausgelieferte 1.14.0-ZIP wurde separat entpackt und mit 16 Profilen der 16 tatsächlichen Vorgängermodule befüllt. 1.15.0 migrierte genau diese Datenbank inklusive gesichertem Stand und vorbestehenden Spielzuständen. Alle 16 Module bestanden jeweils Login, Profildaten und portablen Rundlauf; einschließlich alter aktiver Schlachten, Konto- und Generator-Konfiguration, gemeinsam genutzter und privater Medien sowie spezifischer Midnight-/Celestial-/Grand-Debate-Datensätze. Installationsweite Einstellungen, per-Welt-Overrides, Revisionsmarke 0018, Sicherung und SQLite-Integrität bestanden.

TypeScript `tsc --noEmit` und Produktions-Build (`vite build`) erfolgreich. Chromium auf finalem Modul-ID `embers_of_resistance`: Regionalansicht, echter nichtkämpferischer Beitrag, Sperre benachbarter Region, persistente Fortschritte nach Reload, Mobile 390px ohne horizontalen Überlauf und ohne JavaScript-Fehler bestanden.

Weiterer tatsächlicher Chromium-Test (lokaler Mock-Server): Queue-Limit 1, Auswahl mehrerer Token-Icons, Navigation aus den Settings, automatische Fertigstellung über mehrere Chargen. Anschließende Gegner-Bulk-Generierung zeigte gesamten Vorrat, Pause, Resume und Abbruch der ausstehenden Ziele. Keine externen Anfragen und keine JavaScript-Fehler. Der Screenshot dient dem Entwicklernachweis und ist nicht im Source-ZIP enthalten.

Persönliches Dossier auf der finalen Produktions-UI: Namens-/Herkunftsfilter, tatsächlicher persistenter lokaler Mock-Auftrag für die Lebensgeschichte, vor Finale eingeschränkter Epilog, Archivgestaltung und 480px-Mobilansicht ohne JavaScript-Fehler. Finaler authentifizierter HTTP-/Mock-Test für Story, Epilog und portable Wiederherstellung bestanden.

Kampfoberfläche: tatsächlicher Produktions-Chromium-Test der separaten Teamressourcen, vier Moralstufen-Anzeigen, echte Koordinationsaktion, HP-freie humanitäre Aktion und Abschluss, nach Abschluss gesperrte Einmalmission; keine externen Requests oder JavaScript-Fehler.

## 10.000 tatsächliche Balancing-Simulationen

Reproduzierbares Script `tests/balance_embers.py`, Seed 1152027, 540 legal generierte Figuren über 30 Klassen, zwölf Netzwerke und sechs Ränge. 5.000 Paarungen jeweils mit getauschten Teamseiten, verschiedene Gruppengrößen (1–5), Rollen, Netzwerkzusammensetzungen, Szenen und Schwierigkeit. Die Engine selbst führte alle Begegnungen bis zum Ergebnis aus. Optimierung ausschließlich durch unveränderte Cache-Berechnung und exakte Initialzustände; Vergleich kompletter deterministischer Spielzustände bestanden. Kein hochgerechnetes Ergebnis oder Ersatzmodell.

| Metrik | Ergebnis |
|---|---:|
| Abgeschlossene Begegnungen | 10.000 |
| Spielaktionen | 1.105.638 |
| Team A / Team B Siege | 4.859 / 4.247 |
| Unentschieden am Rundenlimit | 894 (8,94 %) |
| Mittlere Rundenzahl | 27,92 |
| Team-Unterstützungsressourcen geändert | 266.114 |
| Unterstützungsmeilensteine | 182.570 |
| Cooldown-Unterstützung | 2.579 |
| Laufzeit (6 Workers) | 2.104,48 s |

Die Prüfung kontrolliert HP-, persönliche und gemeinsame Ressourcen-, Einsatz- und Rundengrenzen. Sie zeigt echte Unterschiede im Rollenprofil: Unterstützung ohne offensive Rollen unterlag häufiger (107 zu 320 Siegen, 73 Unentschieden); Unterstützung plus Offensive gegen zufällige Teams 346 zu 332 Siege, 322 Unentschieden. Internationale gegen Einzelfraktionsteams 188 zu 204 Siege, 108 Unentschieden; kein überlegener Netzwerkmix. In der Gesamtprobe besteht ein Seitenvorteil für Team A und es gibt spürbare Klassenunterschiede. Der Test umfasst bewusst auch Einzelkämpfe, in denen strategische Heil- und Koordinationsklassen nicht dieselbe Stärke wie offensive Rollen haben. Es ist eine belegte Funktions- und Balancing-Stichprobe, keine Garantie perfekter Gleichheit oder unendlicher Spielbalance. Direkter psychologischer Einsatz obliegt vor allem dem Spieler; separate Tests decken die Effekte ab.

Vollständige Zähler nach Klassen, Szenen, Rängen, Teamgröße und Zusammensetzung: `docs/embers-balance.json`. Separater Support-Stresstest: `docs/embers-support-stress.json`; psychologische Einzeleffekte: `docs/embers-psychological-probes.json`.

