# Underworld Dynasty – Funktions- und Teststand v1.5.0

## Spielbarer Kern
- Accounts mit Registrierung, Login, Logout, Argon2-Hashes, Profilbild, Anzeigename und individueller Sprache/Einstellungen. Isolierte Daten pro Profil.
- Prozedural generierte erwachsene Charaktere mit seedbasierten, gewichteten Merkmalen, sechs Rängen, zwölf Klassen und separaten Wachstumskurven. Keine Spielwerte aus dem Sprachmodell. Im Sandbox-Modus kann der Seed vorgegeben werden.
- Unbegrenzte kostenlose Rekrutierung im Sandbox-Modus, erspielbare Token im Progression-Modus. Maximal 200 je Auftrag und 1.000 offene Jobs pro Profil zur Ressourcenkontrolle, keine zeitgebundene Begrenzung oder Kaufoption. Persistente Queue, Modell-/Prompt-/Workflow-Metadaten, Wiederholungsfunktion; Bild und Text als getrennte, speicherbare Stufen.
- Roster: Suche, Filter, Sortierung, paginierte Karten, Detaildossier, Vergleich, Favoriten, Sperre, Archiv, Verkauf, Papierkorb, Wiederherstellung. Portrait-Upload/Regeneration, Identitäts- und Merkmalseditor. Separate Gegnerbibliothek.
- 9 primäre Attribute, abgeleitete Werte, Erfahrungspunkte, Levelcaps, Beförderung, 7 Schadenstypen mit individuellen Resistenzen, Training, Ausrüstung mit 12 Grundgegenständen. 200 Fähigkeiten (40 direkt, 20 Fläche, 25 DOT, 30 Kontrolle, 20 Buff, 20 Debuff, 20 Support, 25 passiv), 29 Statusdefinitionen.
- 1–5 Einheiten im Team, Formationen, manuelle Zielauswahl, KI, AP, Cooldowns, Status, passives Verhalten, Timeout/Draw-Regel, Battle Reports, Wiederaufnahme im Verlauf, 0,5–5-fache Wiedergabegeschwindigkeit, Einzelschritte und Sofort-Simulation. Grafische lokale Hintergründe (8 Original-SVGs), Portraits, HP/AP-Anzeige und Kampfprotokoll.
- 5 Kampagnenkapitel mit insgesamt 15 Missionen und Freischaltungsfortschritt, Arena, Survival, Roster Battle, Sandbox, eigens definierte Szenarien/Kapitel/Gegner sowie Familien und Fraktionen.
- Tatsächliche Statistiken über Roster, Kampfverlauf, Fähigkeitseinsatz und Generation; 30 beispielhafte Figuren für Sandbox-Profile, keine verdeckte Beispielgenerierung.
- Profilbezogene, validierte Content-Packs für Fähigkeiten, Klassen, Status, Seltenheit, Aussehen, Gegenstände, Namen, Kampagnen und Balancing mit JSON-Editor; Export, Import und Aktivierung. Eigene Workflows bleiben, wie gewünscht, einzelne externe JSON-Dateien.
- Portable ZIPs inklusive Manifest und SHA-256, remappte IDs und Medien, separate Workflow-Sicherung, Instanzbackup/Restore über CLI.

## Änderungen v1.5.0

- 45 feste generierbare Bildkulissen (8 generische Szenen, 15 Missionen, 4 Bosse, 4 Raid-Cover, 14 Raid-Etappen); getrennte Landschaftsauflösung, persistente Fairness-Queue, Fehlertoleranz und Ersetzung erst nach erfolgreicher Generierung.
- JPEG-Bilder inklusive Thumbnail, sichere adaptive Migration vorhandener WebP-Dateien unter unveränderten Medien-IDs, weiterhin kompatible Legacy-Portable-ZIPs; Settings → graue Item-Illustrationen gesammelt erneuern oder im Inventar einzeln.
- Auto-Farming für abgeschlossene Kampagnenmissionen: 1–100 echte serverseitig wiederholte Kämpfe, atomare Einzelverbuchung, Stop-Bedingungen, Ergebnisverlauf, automatische Fortsetzung nach einem Neustart; 1 Serie pro Profil, Kampfteilnehmer reserviert.
- Endgame Tower mit 40 Etagen in 8 Schwierigkeitsspektren, feste Gegner, 8 Meilensteine, exklusiver Set-Loot, garantierte Meilenstein-Token im Progression-Modus. Kein erneuter Gewinn aus wiederholten Etagen.
- Rotierende Daily/Weekly Contracts, 42 Achievements, wiederkehrende siebenstufige Daily-Login-Belohnung, jeweils atomare Claim-Transaktion, UTC-Zeitfenster; Sandbox-Tokenbelohnungen werden zu TP.
- Freundschaft/Rivalität: echte gemeinsam abgeschlossene Kämpfe, kleine gedeckelte Synergien, gemeinsamer Verlauf und editierbare bzw. separat LLM-generierbare Geschichte.
- Expeditions: 5 Aufträge (15 min, 45 min, 2 h, 6 h, 12 h), bis zu 3 parallel, feste Anforderungen und belohnungsberechtigte Timer, keine doppelte Abholung, keine parallele Kampf-/Expeditionsteilnahme; Offline-Zeit zählt mit.
- Profiltransfer speichert neue Fortschritte, Medien und Claim-Status. Auto-Farm-Import überträgt nur bereits erzielte Ergebnisse und stoppt aktive importierte Serien; direkte Neustarts derselben Installation setzen sie fort. Keine neuen Modellnamen oder Custom-Nodes; bisherige Live-Einstellungen bleiben unverändert.

## Änderungen v1.4.0
- Zwei dauerhafte profilbezogene Spielmodi: Sandbox (alter Funktionsumfang) und Progression (10 Standard-Starttoken, sechs erspielbare Tokenarten).
- Serverautoritatives Tokenwallet und atomare Abbuchung, sichere Retry-Funktion, sechs nach Kampfparametern berechnete Dropstufen, garantierte Standard-Erstabschluss-Belohnung, Anzeige vor und nach Gefechten.
- Progression schützt die normale Spielökonomie vor Sandbox-Editoren, Manipulation der gegnerischen KI-Seite, Beispielroster, Content-Packs und fremden Charakterimports.
- Neue Datenbankmigration übernimmt bestehende Accounts als Sandbox; portable Progression-Backups stellen Tokenbestand und Roster in einem leeren Progression-Profil wieder her.

## Änderungen v1.3.0
- 144 Talente in 36 klassenspezifischen Zweigen, levelabhängige Talentpunkte, Voraussetzungen, Vorschau, bestätigter Reset und validierter Export/Import. Nicht ausgegebene Punkte verändern alte Werte nicht.
- Beuteaufwertung +0 bis +5, jeweils +10 % der Basisaffixe, bis zu fünf gezielte Affix-Neuwürfe pro Gegenstand, Material- und Trainingspunktkosten, serverseitig kontrollierte Werte und atomare Aktualisierung der ausgerüsteten Boni. Zerlegen liefert Materialien; generierte Bilder und Beschreibungen bleiben gleich.
- Vier Raid-Routen mit 14 Etappen, reproduzierbaren Modifikatoren, gespeichertem Fortschritt, Wiederaufnahme und Bossmechaniken, drei Beutestücken nach vollständigem Sieg (eines aus dem exklusiven Raid-Set).
- Separater persistenter Gegnerporträt-Katalog, 137 geplante Basisbilder plus eigene gespeicherte Gegner: 61 Kampagnencharaktere, vier Bosse, 72 zufällige Varianten. Lokale ComfyUI-Generierung per explizitem Settings-Button, Fortschritt, Fehlerwiederholung und Abbruch wartender Jobs. Ein gemeinsamer GPU-Worker für Rekrutierung, Gegenstände und Gegnerporträts.

## Änderungen v1.2.1
- Zufallsgeschlecht: 49 % weiblich, 49 % männlich, 2 % nichtbinär. Explizite Auswahl, bestehende Charaktere und gespeicherte Aufträge bleiben erhalten.

## Änderungen v1.2.0
- Einzigartige Beuteinstanzen mit serverseitig bestimmten Attributen, sechs Seltenheiten, drei Slots, 10 Sets (davon vier boss-exklusiv) und gestaffelten 2-/3-Teile-Boni. Anlegen, Übertragen, Ablegen, Zerlegen, Inventarfilter und Suchfunktion.
- Lokale persistente Bild- und Textgenerierung in derselben ComfyUI-GPU-Warteschlange wie Rekrutierungen. Item-Illustration und Beschreibung getrennt abarbeitbar, Fehlerstatus und Wiederholung; bereits erstellte Bilder, Name, Werte und Ausrüstung bleiben erhalten.
- Sieben Klassen-/Fraktionssynergien, Vorschau, begrenzte serverseitige Modifikatoren; dynamischer Bonus auf koordinierte Treffer.
- Vier Bosse, zwölf freischaltbare Herausforderungen, jeweils drei HP-Phasen mit angekündigten Mechaniken und exklusiver Beute. Idempotente Kampfbelohnung; Boss-Fortschritt und neue Ausrüstung im portablen Profil und Instanzbackup.

## Änderungen v1.1.0
- Lokale prozedurale Canvas-Effekte aus serverseitig aufgelösten Aktionen mit eindeutigen Zielen. 175 aktive Fähigkeiten mit variierenden Rezepten (kein 200-Sprites-Paket); passive Folgen wie Konter und Heilung ebenfalls visualisiert. Geschwindigkeitsabhängige Wiedergabe, abschaltbar, reduzierte Bewegung, keine Effekte bei Instant.
- Globale, seitenübergreifende Teamfilter und Sortierung; ausgewählte Charaktere bleiben als entfernbare Vorschau stehen. Kein Datenbank-Schemawechsel, keine ComfyUI-Änderung.
- Bereits gespeicherte Kämpfe bleiben fortsetzbar; vergangene Aktionen werden beim Öffnen nicht nachgespielt.

## Änderungen v1.0.3

- Namensvergabe aus lokalen Listen vor LLM-Inferenz, kollisionsgeprüft pro Profil; Biografieneuerstellung behält den Namen.
- Queue kann erledigte Aufträge ausblenden und wartende abbrechen; laufende ComfyUI-Aufträge bleiben unberührt, Statistiken bleiben vorhanden.
- Live-Standardwerte und ComfyUI-Node aus v1.0.2 unverändert.

## Änderungen v1.0.2
- Neue Profile übernehmen Patricks Live-Konfiguration; bestehende Profile bleiben unverändert.
- Native Safetensors und GGUF über die vorhandene PyTorch-Umgebung; kein llama.cpp. JSON-Fehler werden an die bestehende Retry-Logik weitergeleitet, ohne das Modell zu verwerfen.

## Änderungen v1.0.1
- Biografien werden von der mitgelieferten `UDLocalGGUF`-Node direkt innerhalb des ComfyUI-Prozesses erzeugt. Die App hat keine LLM-Server-URL mehr. Lokal wählbare GGUF-Datei, Kontextgröße, GPU-Layer und optionale VRAM-Residency; CPU-Caching standardmäßig aktiv.
- Die alte Standardkonfiguration wird bei Zugriff auf das neue lokale Profil normalisiert, inklusive Legacy-Job und portabler Einstellungen. Vorhandene Charakterdaten und Portraits bleiben unverändert. Unfertige alte Biografien können neu generiert werden.
- Neue Node- und Workflow-Vertragstests nutzen einen simulierten `folder_paths`- und Inferenzadapter, prüfen echte Node-Signaturen, JSON-Übergabe, Cache- und Freigabe-Verhalten, Modellfehler, GPU-Build-Prüfung sowie die Migration. Keine echte Modellinferenz.
- Alle 11 pytest-Tests, TypeScript/Vite, der HTTP/WebSocket-Mock inklusive Retry und Backup/Restore sowie Chromium-E2E inklusive der neuen LLM-Einstellungen und Graph-Validierung bestanden.

## Ehrliche Grenzen
- **Live-Inferenz und Docker-Deployment nicht real ausgeführt:** Entwicklungsrechner ohne Docker-Engine und ohne deine ComfyUI-Modelle/GPU. Produktionsfrontend und Python-Backend wurden zusammen in echter Chromium-Instanz mit einem separaten, als solchen erkennbaren HTTP/WebSocket-Mock ausgeführt. Die ComfyUI-Vorlagen basieren auf den recherchierten Node-Signaturen. Dateinamen, konkrete Versionen, visuelles Editor-Layout, Custom Node Installation, LoRA-Kompatibilität und gleichzeitiger VRAM-Bedarf müssen auf deinem System geprüft werden. Der Mock leitet einen Teil der Node-Schemata aus den Vorlagen ab; er beweist keine echte Modellkompatibilität. Dafür steht der getrennte Live-Test bereit.
- Die Oberfläche unterstützt EN/DE/FR/ES/IT über eine lokale zentrale Übersetzungstabelle mit mehreren hundert Einträgen; generierte Texte können separat eingestellt werden. Die Lokalisierung ist **nicht lückenlos**: einige dynamische Namen, Beschreibungen, Items, Fehlermeldungen, Kampagneninhalte, Editorfelder und Kampfprotokolle verbleiben auf Englisch. Mock-Biografien sind Englisch.
- 200 ausführbare Fähigkeiten, aber nicht 200 unabhängige Engine-Mechanismen. Sie setzen sich aus gemeinsamen, variierbaren Effekten zusammen. Hard und Expert nutzen derzeit dieselbe stärkste Heuristik; Formation hat einfache positionsbezogene Boni. Teamstrategie ist als Team-Metadatum gespeichert; keine ausgefeilte taktische Planung oder separater Synergiebonus für jedes Klassenpaar. Kampfbilder sind 2D-Portraits, keine voll animierten Figuren oder 3D-Szenen; die Kampagne ist bewusst kompakt.
- Modding: Validierter JSON-Editor statt vollständigem visuellen No-Code-Grapheneditor. Neue Effekte können die vorhandenen Engine-Operationen kombinieren; neue programmatische Operationen erfordern Code. Kern-IDs sind nicht löschbar, Grundattribute/Schadenstypen sind Engine-Konstanten. Eigene Content-Packs müssen aktiv sein, um zusätzliche Klassen/Skilldefinitionen zu nutzen.
- Profilexporte schließen Passwort-Hashes, Sitzungen und Server-URLs aus; importierte Packs bleiben inaktiv, laufende Kämpfe werden beim Import als abgebrochen markiert. Große Exporte (>100 MiB ZIP bzw. >256 MiB entpackt) über CLI-Instanzbackup durchführen. Keine serverübergreifende Online-Synchronisierung.
- Ein aktiver Comfy-Job wird nicht durch Abbruch in der App auf dem möglicherweise gemeinsam genutzten ComfyUI-Server unterbrochen; wartende Jobs können abgebrochen werden. Ein bekannter Prompt wird beim Timeout wieder abgefragt statt blind erneut abgesendet. Wenn ComfyUI seine History verloren hat oder ein Parameter korrigiert wurde, explizit „Retry with current settings“ nutzen; fertiges Portrait bleibt dabei erhalten. Eine Änderung aktiver Packs betrifft zukünftige Jobs, vorhandene Profile sollten nach Änderungen auf Kompatibilität geprüft werden.
- Kein Lasttest mit hunderten parallelen Nutzern; SQLite ist für lokale Einzelnutzer bzw. eine kleine Gruppe gedacht. Die 1.000 Kämpfe sind ein Engine-Benchmark, kein Nachweis perfekter Fairness aller Kombinationen. Keine öffentlichen Server empfohlen.

## Tests und reproduzierbare Checks
In der Entwicklungsumgebung ausgeführt:
- v1.3.0: 64 pytest-Tests bestanden. Reale HTTP-Tests mit lokalem ComfyUI-Mock: Gegnerporträts, Ausrüstungswerkstatt, Raid-Neustart/Resume und portable ZIPs. Reale Chromium-End-to-End-Prüfung aller vier Erweiterungen ohne externe Seitenaufrufe und ohne JavaScript-Fehler. Upgrade einer v1.2.0-Datenbank inkl. Login, Originalcharakteren, Einstellungen und laufendem Gefecht erfolgreich. Live-GPU-Inferenz und Docker-Neubau sind weiterhin nur auf dem Zielrechner vollständig prüfbar.
- v1.2.1: 45 pytest-Tests bestanden. 10.000 zufällige Seeds ergaben 4.980 weibliche, 4.822 männliche und 198 nichtbinäre Charaktere; explizite Auswahl geprüft. Vollständiger HTTP-Mock-Integrationstest inkl. Backup/Restore bestanden.
- v1.2.0: 44 pytest-Tests bestanden, einschließlich 1.500 deterministischer Item-Rolls, Ausrüstungstransfers, Setboni, Profilarchiv/Medien, Boss-Phasengrenzen, Synergien und Wiederaufnahme von Generationsaufträgen.
- Separate HTTP-Tests: Boss-Freischaltung, einmalige Loot-Vergabe, ComfyUI-Mock-Bild und fehlerhafte Beschreibung, Retry mit unverändertem Bild und Werten, Profilisolation.
- Reale Chromium-Tests: Team-Synergien mit Vorschau und tatsächlichen Kampfmodifikatoren, Dungeon-Katalog, Boss-Sieg und Loot, Item-Bild und Beschreibung, An-/Ablegen, Freischaltung, bestehende Kampfeffekte und ursprünglicher Spielablauf; keine externen Runtime-Anfragen und keine JavaScript-Fehler.
- Beide realen vorherigen SQLite-Datenbankstände (v1.0.3 und v1.1.0) wurden mit dem neuen Backend weiterverwendet; Login, Roster, Einstellungen und laufende Kämpfe blieben erhalten. Neue Ausrüstung und Synergien funktionierten anschließend. Instanzbackup und Offline-Restore erneut bestanden.
- TypeScript-Prüfung und Vite-Production-Build.
- 8 ursprüngliche pytest-Tests (plus 3 neue LLM-Tests): Seed, Rangverteilung, Beförderung bis Rang 6, 200 Skill-/29 Statusdefinitionen, deterministische Kämpfe, Resistenzgrenzen, XP-Cap, Workflow-Parameter, Dateiaustausch und fehlerhafte Graphen/Biografievalidierung.
- Unabhängiger Mock-Server: HTTP /object_info, /prompt, /history, /view und WebSocket, 2 Mythic-Rekruten; erzwungener LLM-Fehler, portrait-erhaltender Retry nach Konfigurationskorrektur. Teams, echte Kämpfe, Belohnung nur einmal, Kampagnen-Sperre, 25 Simulationen, getrennte Accounts, Content-Pack, portables Profil mit 33 Charakteren und Medien, ID-Remapping, Duplikatverweigerung, Statistiken.
- Instanzbackup-Prüfung und Restore in separates Datenverzeichnis mit 2 Accounts/66 Charakteren und ohne aktive Sitzungen.
- Echter Chromium-End-to-End-Test: Registrierung, Beispielimport, Roster/Dossier/Fähigkeiten, Token → Mock-Rekrut → Arena → Battle Report, Sprachwechsel, Reload und keine externen Browseranfragen.
- Benchmark: 1.000 Charakter-Seeds, 1.000 echte deterministische Simulationen. Gemessene Seltenheiten 462/284/136/74/34/10; eine feste (ungleiche) Teamkombination erzielte im Schnitt 10,94 Runden. Das Ergebnis ist ein Diagnosepunkt, keine allgemeine Balanceaussage.

Zum lokalen Wiederholen ohne Docker (Python 3.11+ / Node 22, Internet bei der erstmaligen Installation):
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest
(cd frontend && npm ci && npm run build)
PYTHONPATH=backend .venv/bin/python -m pytest -q
node tests/battle_vfx.mjs
bash tests/run_mock.sh
PYTHONPATH=backend .venv/bin/python tests/benchmark.py
mkdir -p .browsers
(cd .browsers && npm install playwright-core@1.52.0 @sparticuz/chromium@137.0.1)
bash tests/run_browser.sh
bash tests/run_vfx_browser.sh
```
Für ein eigenes Chromium: `CHROMIUM=/pfad/zu/chromium bash tests/run_browser.sh`. Tests verwenden temporäre Datenverzeichnisse und Ports 18000/18188. Docker und Live-Workflow: siehe README und COMFYUI.de.md.
- v1.4.0: 69 pytest-Tests bestanden. Reale Chromium-Tests mit lokalem ComfyUI-Mock: neue Progression-Registrierung mit zehn Startertoken, exakte Abbuchung und API-Sperren, Kampagnensieg mit Tokenbelohnung, unveränderte Wallet bei wiederholtem Settlement, separate Sandbox sowie portabler Progression-Import. Der vollständige v1.3.0-Browserregressionstest für Talente, Ausrüstungswerkstatt, Raids und Gegnerporträts ist ebenfalls bestanden. Produktionsbuild und tatsächliche SQLite-Upgrades von v1.2.0 sowie v1.3.0 erfolgreich. Keine Prüfung des Docker-Builds oder der Live-Inferenz auf Patricks RTX 4090 in der Entwicklungsumgebung.
- v1.5.0: 92 pytest-Tests bestanden. Reale HTTP- und Chromium-Tests mit lokalem ComfyUI-Mock: Login- und Achievement-Claims ohne Doppelbelohnung, Contracts durch echte Kämpfe, Hintergrundkatalog und JPEG-Erzeugung, Tower, Beziehungen, Expeditionen und Auto-Farming (auch nach Prozessneustart). Portabler Profiltransfer und tatsächliches Upgrade eines v1.4.0-Datenstands inklusive laufendem Gefecht, Wallet, Medien-IDs und JPEG-Migration erfolgreich. Browser-Regressionen für v1.3.0 und v1.4.0 sowie TypeScript/Vite-Produktionsbuild bestanden. Keine reale Docker-/GPU-Inferenzprüfung.
- v1.6.0: 114 pytest-Tests und TypeScript/Vite-Produktionsbuild bestanden. 388 generierbare Assets mit getrennten Auflösungen und JPEG-Vorschauen; Stadtfraktionen samt wirksamer Synergie, Ruf, Aufträgen und exklusiven Sets; täglich rotierende Märkte und Kopfgelder; Meisterschaft und optionale transaktionale Rekrutierungsgarantie; Team-/Ausrüstungs-Presets, Stapelaktionen, Historie, tatsächliche Beutevorschau und direkte Ausrüstung im Dossier mit Bild. Reale HTTP-Tests (einschließlich Mock-ComfyUI, Eigentümerisolation, Profiltransfer und Belohnungs-Idempotenz), Chromium-Tests für Assets, Ausrüstung, Fraktionen, Meisterschaft und Tagesaktivitäten sowie unveränderte v1.5-Browserregression erfolgreich. Tatsächlicher Upgrade-Test von v1.5.0 erhält Konten, Wallets, Bilder, Einstellungen, Login-Claims und laufende Gefechte. Die Live-Inferenz auf Patricks RTX 4090 und Docker-Deployment sind lokal zu prüfen.
- v1.7.0: 134 pytest-Tests bestanden. 288 deterministische Balance-Duelle (144 je Version), siehe [Balance-Audit](BALANCE.de.md). Alle acht neuen Kampagnengefechte mit tatsächlichen Freischaltungen gespielt; 399 generierbare Assets. Reale HTTP-Tests für Farming-Marken, Tages-/Wochenprüfungen, Sammlung, Loot-Historie und Kampagne; Chromium-Tests für Herausforderungen, Trainingsarena, individuelle KI, Kampfreports, Sammlung/Benachrichtigungen sowie vollständige v1.5-/v1.6-Browserregression ohne externe Anfragen oder JS-Fehler. Upgrade eines realen v1.6.0-SQLite-Datenstands einschließlich bestehender Accounts, laufender Kämpfe, Wallet, Medien, Einstellungen und neuer täglicher Marken bestanden. TypeScript/Vite-Produktionsbuild bestanden. Live-ComfyUI/RTX 4090 und Docker-Neubau sind weiterhin auf dem Zielrechner zu prüfen; der Backend-/Browser-Test verwendet den lokalen ComfyUI-Mock.
- v1.7.1: 136 pytest-Tests und TypeScript/Vite-Produktionsbuild bestanden. Zentrierte FLUX-Prompts für sämtliche Ausrüstungs- und sieben Icon-Kategorien geprüft, einschließlich legacy/queued prompt handling. Tatsächlicher Chromium-Test mit lokalem ComfyUI-HTTP-Mock: Avatar aus benutzerdefiniertem Prompt generiert, automatisch neben dem Namen sichtbar, Regenerierung auch nach Navigation, Reload, JPEG, keine Token-/Rosteränderungen, Profilisolation und portabler Restore mit neuer Medien-ID; keine JavaScript-Fehler oder externen Anfragen. Live-Inferenz auf Patricks GPU weiterhin nicht geprüft; FLUX kann weiterhin vom gewünschten Bildaufbau abweichen.
- v1.7.2: TypeScript/Vite-Produktionsbuild und echter Chromium-Navigationstest bei 1600×1176, 1920×1080, 1366×768 und 800×720 bestanden. Alle Navigationsziele erreichbar, kein horizontaler Überlauf, vollständiges Menü ohne vertikales Scrollen bei den getesteten Desktop-Höhen, schmaler thematisierter vertikaler Scrollbereich bei kleineren Viewports. Keine externen Anfragen oder JS-Fehler. Nur Sidebar/Frontend-Layout geändert, kein Datenbank- oder Gameplay-Umbau.
