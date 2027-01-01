# Worldbound RPG Engine 1.13.0 – Testbericht
**Celestial Bureaucracy · Pending Approval · 31.12.2026**

## Umfang und Reproduzierbarkeit

Alle automatisierten Prüfungen verwenden den echten Python-Kampfmotor bzw. die lokale FastAPI-Anwendung; die Bild-/LLM-Endpunkte verwenden ausdrücklich gekennzeichnete HTTP-Mocks. Das Balancing-Skript `tests/balance_celestial.py` führt gepaarte Spiele mit vertauschten Seiten, festen Seeds, rechtmäßig rekrutierten Charakteren und legalen Loadouts durch. Der unveränderte und der auf rein temporäre, zustandsfreie Berechnungen beschränkte Cache-Pfad werden vor dem Langlauf auf exakte Ergebnisgleichheit geprüft.

Die Geschäftsdaten stammen ausschließlich aus künstlichen Testprofilen. Der Eintragstest, automatisierte Kämpfe, HTTP-Verifikation, Migration und kompakte Asset-Kataloge sind getrennte Testbereiche. Ein Testprofil ist keine Simulation einer echten Verwaltungsbehörde oder realer Religionen.

## Inhaltsvalidierung und Einzelprüfungen

| Bereich | Ergebnis |
|---|---|
| Kerninhalte/30 Klassen | 2 Tests bestanden; 540 verschiedene Fähigkeiten/Signaturen; alle 12 Antragstypen, 413 Prozessfähigkeiten; 90 repräsentative Aktionen |
| Existenzformen/Karriere | 4 Tests bestanden; alle 168 Gestalten aus 14 Spezies/84 Unterarten; Namen, Kompatibilität, Dienstnummern, Karriere und portable Trennung |
| Kampagne/Endgame | 5 Tests bestanden; 165 feste Gegner, acht Raids, 40 Tower-Ebenen; neun aufeinanderfolgende echte Kampagnenmissionen, HP-freie Verhandlung, Duell, erste Belohnung, zeitbegrenzte Printer-Summons |
| Genehmigungsprozess | 56 fokussierte Tests bestanden (12 neue, 44 bestehende): Stage-/Unterschrift-/Fristenlogik, Approval-Kosten, Red-Tape-Sperrgrenze, Karma, begrenzte Einsprüche, Audits, Revive-Sperre, Siegziel, Replay |
| Department Bureau | 6 Tests bestanden: zwei echte taktische Phasen, echtes HTTP-Duell mit Antragsziel, Arbeitsaufträge, Beziehung/Karriere, portable Daten und Trennung; Abbruch storniert offene Anträge |
| Art | 3 neue Tests und 16 fokussierte Regressionstests bestanden; kanonische Portrait-/Icon-Schlüssel, anatomische Formen, Modulart |
| Deployment | 9 Tests bestanden (Installer/Compose-Konfiguration und Mock-Betrieb) |

Die Art-Prüfung verwendete den tatsächlich konfigurierten API-Workflow über eine lokale HTTP-Mock-Instanz: Operator-Cover, geschlechtsloses Dokumentwesen, geteiltes JPEG, Szene, Logo, Formular, Siegel, Zuständigkeit, Ressource und Abteilungsraum wurden über zwei unabhängige Accounts geprüft. Die formatgeprüfte Mock-Biografie und das Mock-Portrait eines lebenden Dokuments wurden tatsächlich durch die Rekrutierungswarteschlange gespeichert. Ein Fremdzugriff auf private Portraits wurde abgelehnt. Alle fünfzehn Module wurden hinsichtlich kanonischer Compact-Schlüssel getestet; die bisherigen 14 Pläne blieben unverändert.

Celestial: 853 detaillierte zu 517 kompakte Gegnermotive (672 zu 336 wiederverwendbare Gegner); zusätzlich 1.569 kanonische Nicht-Gegner-Bildziele, unabhängig von Account oder Kampfzustand. Die 32 eingebauten SVGs sind lokale Fallbacks (30 Szenen, Logo und Banner), keine echten FLUX-Renderings.

## Reguläres Kampfbalance-Audit: 10.000/10.000 abgeschlossen

- 5.000 gespiegelte Begegnungspaare mit 360 tatsächlich erzeugten, legalen Profilen über alle 30 Klassen, 14 Spezies, vier Rang-/Levelstufen und Teamgrößen 1–5. Feste Seeds, reale KI-Zugwahl und regulärer Kampfmotor; 45-Runden-Grenze.
- **910.745 tatsächliche Fähigkeitsaktionen**, durchschnittlich 23,19 Runden. 5.157 Siege Seite A, 4.433 Siege Seite B, 410 Rundengrenzen-Unentschieden (4,1 %). Keine abgebrochene oder ungültig abgeschlossene Simulation. Laufzeit nach Profilgenerierung 1.332,56 s.
- 25.713 eingereichte Anträge: 13.928 ausgeführt, 8.033 abgelehnt, 3.752 storniert. 7.861 Beschleunigungen, 15.026 Verzögerungen, 7.874 Unterschriften, 4.435 Audits, 1.735 Einsprüche und 2.683 Beschwörungen. In jedem abgeschlossenen Zustand: keine offenen Anträge, eindeutige Antrags-IDs, stimmige Endzustandsbilanz, gültige Fristen, begrenzte Ressourcen und HP.
- Auf den 8.000 zufälligen gespiegelten Kampfseiten lagen die zwei Teamrollen bei 3.898 zu 3.918 Siegen (184 Draws). Das sichtbare A/B-Gefälle folgt unter anderem aus der asymmetrischen Zugauswahl bei normaler Schwierigkeit; der spiegelbildliche Mix prüft beide Seiten.
- Reine supportlastige Teams gegen offensive Teams: 418 Siege, 581 Niederlagen, ein Draw. Supportlastig mit einem offensiven Mitglied gegen zufällige Teams: 415 Siege, 360 Niederlagen, 225 Draws. Das bestätigt einen echten Teamzusammenstellungs-Tradeoff.
- Auditor 46,8 % beobachtete Siegrate einschließlich Draws; Underpaid Intern 63,5 %, Bureaucratic Summoner 62,2 %, Office Technician 58,9 %, Clerk 33,5 %, Forms Specialist 33,2 %, Senior Bureaucrat 33,1 %. Das sind beobachtete Teamteilnahmequoten, keine kausalen Einzelbewertungen. Die niedrigen reinen Supportquoten und hohen Rang-6-Draws (397/2.500) sind Ansatzpunkte für späteres Feintuning; deshalb keine Behauptung perfekt gleich starker Klassen.
- Die Support-Startgruppe hat zusätzlich neun echte Kampagnenmissionen abgeschlossen, inklusive des Underpaid-Intern-Duells und einer schadensfreien Verhandlung. Die administrativen Ziele können nicht allein anhand der regulären HP-Kampfsiegquote beurteilt werden.

Vollständige Rohdaten samt Hashes, Szenen-, Rang-, Teamgrößen-, Klassen- und Ereignisverteilungen: [celestial-bureaucracy-balance.json](celestial-bureaucracy-balance.json).

## Zusätzliche Prozess- und Verhandlungsprüfung

300 abgeschlossene tatsächliche Begegnungen, unabhängig von der großen regulären Kampfserie: 100 komplexe 3v3-Verwaltungskämpfe (64 A-Siege, 26 B-Siege, 10 Unentschieden), 100 strikte alternative Prozessziele (99 erreicht; eine Niederlage beim Einspruchziel), 100 HP-freie Verwaltungsduelle (50 Antragssiege, 50 Überzeugungssiege). 15.991 tatsächliche Aktionen in 3.567 Runden; 30 exakte deterministische Wiederholungen nach JSON-Speicherung. 1.791 Anträge wurden eingereicht: 731 ausgeführt, 575 abgelehnt, 485 storniert. Beobachtet: 45 Einsprüche, 34 Audits, 197 Beschleunigungen, 327 Verzögerungen, 310 unterschriebene Formulare; maximal drei gleichzeitig aktive Anträge je Team, zwei Verzögerungen und zwei Beschleunigungen. Alle Pool- und Fristgrenzen wurden nach jeder Aktion geprüft. Zusätzlich wurden alle zwölf einzelnen Antragstypen, verzögerte Wiederbelebung und ein echter zeitbegrenzter Ausschuss samt nichtrekursiver, kontrollierter Support-/Unterschriftprobe ausgeführt. Details: [Prozessregeln](PROCESS-RULES.de.md) und [Rohdaten](celestial-process-stress.json).

## Browser- und HTTP-Integration

- Echte lokale API: Approval wird belastet, Zwischenstufen bleiben gespeichert, Anträge beschleunigen und abschließen, beim Abbruch werden offene Formulare storniert, Verhandlungen ohne HP und Übungsmission ohne ökonomische Folgen. Doppelte Abrechnung ausgeschlossen.
- Chromium: echter Celestial-Account, Einreichen/Beschleunigen im Antrags-Panel, signierte Karma- und Teampools, persistierte Stufe, Verhandlung ohne HP-Anzeige; keine JS-Fehler, keine externen Requests.
- Chromium: tatsächliche zwei Rekrutierungen mit identischem Seed erhielten verschiedene Namen und Dienstnummern; Personnel Records, dienstliche Beförderung per POST, unveränderte Seltenheit und Filter. Keine JS-Fehler.
- Chromium: interner Arbeitsauftrag und tatsächlicher Abschluss, echte Verwaltungsbattle via Instant, Regelhandbuch/Formsuche, erneutes Laden mit gespeichertem Fortschritt und 390px mobile Breite ohne Overflow; keine JS-Fehler. Der Workflow wurde nach den Nav-/Picker-Korrekturen nochmals gegen den Finalbuild erfolgreich ausgeführt.

## Upgrade bestehender Welten

Der Ausgangspunkt ist die tatsächliche, kumulative Auslieferung von Version 1.12.0, nicht eine neu erzeugte Version-1.13-Datenbank. `tests/run_worldbound_1130_upgrade.sh` extrahiert das Archiv, erzeugt real gespeicherte Spielzustände und führt die Aktualisierung auf Revision 0016 durch. Die SQLite-Sicherung wird geöffnet, Integrität geprüft; reale portable Export-/Import-Rundläufe wurden durchgeführt.

**14/14 Upgrade-Rundläufe erfolgreich:** Underworld Dynasty, Modern Horror, Arena of Empires, Arcane Realms, Legends of Olympus, Galactic Dominion, Tides of Fortune, Ascendant, Ashes of Humanity, Wild Dominion, Microcosmos, Dead Man's Frontier, The Dreaming und Midnight Society. Geprüft wurden Accounts, Charaktere, Ausrüstung, Einstellungen und Medien, laufender Kampf, globaler/per-world Art-Override sowie modulbezogene Daten wie Traumtagebuch/Traumkomposition und Midnight-Netzwerk/Agentendossiers/aktive Operation. Vorhandene Hotfixes und Workflow-Konfiguration bleiben erhalten.

## Vollständige Regression und Veröffentlichung

**620 eindeutige Tests erfolgreich** (fünf isolierte Shards: 124 + 130 + 118 + 122 + 126). Im ersten breiten Lauf bestanden 615 Tests, fünf schlugen fehl. Alle fünf wurden korrigiert und im frisch initialisierten Endstand erfolgreich wiederholt:
- Drei ältere Member-Picker-Tests riefen den Python-Handler direkt auf. Der neue Karrierefilter verwendet nun einen realen Default `None` mit annotierter FastAPI-Validierung, sodass auch direkte alte Aufrufe unverändert funktionieren. Die drei Tests und die vier Celestial-Identitäts-/HTTP-Tests bestanden im Wiederholungslauf.
- Der Chronicle-Legacy-Test ignorierte die bereits neu deklarierte Celestial-Chronik. Die neue Welt wurde in die Liste der Chronik-fähigen Module aufgenommen; der Legacy-No-Op-Test für die dafür vorgesehenen vorherigen Welten bestand erneut.
- Der Registry-API-Test erwartete 15 gültige Einträge **einschließlich** separat installierter Vorlage. Heute sind es 15 reguläre Welten plus Vorlage (=16). Der Test mit tatsächlicher Registrierung, Isolation, fremdem Import, Template-Kampf und fehlendem Modul bestand anschließend.

Zusätzliche separate Release-Prüfung mit einem realen Kampf in jeder der 14 bestehenden Welten: keine neuen Antragszustände, alle Kämpfe abgeschlossen. Der ergänzte Abbruchtest (offene Anträge werden storniert) und die finalen Browser-Prüfungen bestanden. Produktionsbuild mit TypeScript und Vite erfolgreich; lediglich bekannte Chunk-Größen- und Paketwarnungen. Frische Registry-Validierung 15/15, separate Modulvorlage gültig. Gesamtumfang: 318 Klassen, 6.194 Fähigkeiten und 588 Missionen.

Das Update-Archiv wurde durch exakten Vergleich mit dem ursprünglichen 1.12.0-Archiv geprüft: das Overlay rekonstruiert das vollständige neue Quellpaket bytegenau, alle vierzehn bisherigen Quelldefinitionen und alle bestehenden Workflows sind byteidentisch. ZIP-Integritätsprüfungen erfolgreich; kein Runtime-Datenverzeichnis, keine Accounts, persönlichen Medien, generierten Bilder, Secrets oder Modellgewichte in den Paketen.

## Ausführung

```bash
PYTHONPATH=backend python scripts/validate_modules.py
PYTHONPATH=backend python tests/balance_celestial.py --pairs 5000 --profiles-per-class 3 --workers 7
WB_TEST_SHARDS=5 bash tests/run_worldbound_1130_regressions.sh
bash tests/run_worldbound_1130_upgrade.sh
cd frontend && npm run build
```

Der Upgrade-Test erwartet das ursprüngliche 1.12.0-Komplettpaket neben dem Entwicklungsprojekt. Die Regression verwendet getrennte temporäre Verzeichnisse; für Test-Bibliotheken und Entwicklungsumgebung sind die vorhandenen Projektanleitungen maßgeblich.

## Grenzen

- Kein echter GPU-Zugriff in dieser Entwicklungsumgebung: tatsächliche FLUX-/LLM-Inferenz, LoRA-Wirkung, visuelle Qualität insbesondere der abstrakten Existenzformen, Laufzeiten und VRAM-Bedarf müssen auf der Zielhardware geprüft werden.
- Ein lauffähiger Docker-Daemon war nicht verfügbar. Installer/Compose-Konfigurationen und lokale API-/Browser-Integration sind keine echte Docker-Installation. Bestehende eigene ComfyUI-Workflows und Modelfiles werden nicht überschrieben.
- Die fiktionalen Zuständigkeiten und Karma-Werte sind ausschließlich Spielmechanik. Das System modelliert keine tatsächlichen Religionen.
- Fünf Sprachoberflächen und zentrale Labels sind vorhanden; nicht übersetzter umfangreicher Originalinhalt besitzt englischen Fallback.
- Kampfsimulationen überprüfen Hunderte Kombinationen und Invarianten, können aber kein mathematisch perfektes Balancing aller möglichen Roster garantieren. Die Ergebnisse pro Klasse, Mix und Teamgröße im JSON-Bericht bleiben zur weiteren Feinabstimmung sichtbar.
