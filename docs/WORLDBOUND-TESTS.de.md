# Worldbound RPG Engine 1.0.0 – Testbericht

## Acht Entwicklungsphasen
1. Bestehende Version 1.7.2 analysiert, modulare Schnittstellen/Datentrennung entworfen.
2. Manifest-Discovery, semantisch geprüfte JSON-Inhalte, persistente Modulbindung, Kontext für HTTP-Requests und Worker realisiert.
3. Underworld-Definitionen und bisherige Spielregeln extrahiert; direkte Migration und Legacy-Regression getestet.
4. Modern Horror: Vesperbridge, acht Gruppierungen, zwölf Klassen, 200 eigenständige Fähigkeiten, 44 Statuseffekte, zehn Schadenstypen, sieben Spezies, 27 Unterarten, 33 Ausrüstungssets, 27 Kampagnenmissionen, 117 benannte Kampagnengegner, neun Boss-Dungeons, sechs Raids mit insgesamt 22 Stufen, 40 Turmetagen und fünf Expeditionsrouten. Eigene Tabellen für Ausrüstung, Belohnungen, Namen, Reputation und Herausforderungen.
5. KI-Prompts, Workflows und gemeinsame Modulassets modularisiert; lokale private Medien getrennt.
6. Modulauswahl, modulabhängige Themes/Terminologie, Übersetzungen, Szenen und Effektpalette umgesetzt.
7. Spielsysteme, isolierte Accounts, Import/Export, Browser, Migration, KI-Mock und Balancing geprüft.
8. Installations-/Migrations-/Modding-Dokumentation, JSON-Schemas, installierbare Vorlage und vollständiges Release.

## Automatisierte Regression

Der finale vollständige integrierte Lauf nach sämtlichen Erweiterungen: **171 Tests bestanden** (172 s; eine nicht blockierende Deprecation-Warnung aus Starlette). Einschließlich Vollbackup/Wiederherstellung, aktiven Sandbox-Content-Packs, Shared-Asset-Formaten, Fähigkeits- und Ausrüstungsbeschränkungen. Die Tests verwenden isolierte SQLite-Dateien und temporäre Modulverzeichnisse.

Abgedeckt sind u.a.:
- Manifest-Discovery, ungültige Dateipfade und Referenzen, fehlende/inkompatible Module, dauerhaft unveränderbares Account-Modul, Authentifizierung und isolierte Profile/Ressourcen, Profilimport/-export und Backups.
- Rekrutierung, Namenslisten, Status-/Schadenstypen, Resistenz, Talente, Rangaufstieg, Ausrüstung/Sets, Team-/Fraktionsboni, Kampagnen, Arena, Dungeons und Raids, XP, Inventar/Werkstatt, Reputation, Markt, Daily/Weekly Challenges, Expeditionen, Quests, Achievements, Login-Rewards, Auto-Battle und Auto-Farming, Fortschrittsökonomie und Sandbox.
- Alle 200 Modern-Horror-Fähigkeiten werden durch den realen Kampfcode ausgeführt. Eine dritte Beispielwelt (Lantern Frontier) wird rein aus Daten installiert; in ihr kann ein Account angelegt, ein Charakter erzeugt und ein Kampagnenkampf beendet werden.
- Underworld- und Modern-Horror-Profile können nicht untereinander importiert werden, selbst wenn sie demselben Benutzer gehören. Profile derselben Welt bleiben ebenfalls getrennt.

### Fähigkeiten und Fortschritt
- Underworld: 45 frei zugängliche, 147 klassengebundene, 16 fraktionsgebundene Fähigkeiten (davon 8 zugleich klassengebunden). Die Effektwerte wurden nicht geändert. Die 96 Kombinationen aus Klassen und Fraktionen verfügen über Startfähigkeiten. Unzulässiges Lernen und Anlegen ist serverseitig gesperrt. Bereits erlernte Fähigkeiten alter Spielstände bleiben nutzbar.
- Alle 175 aktiven Underworld-Fähigkeiten wurden mit kompatiblen Figuren ausgeführt; ihre visuellen Ereignisse entsprechen den tatsächlich betroffenen Zielen.
- Endgame-Stichprobe in Underworld: zufällig erlernte Fähigkeiten eines ausgebildeten fünfköpfigen Rang-6-Teams führten zu sieben Siegen und einem Unentschieden. Eine gezielte, reale klassengerechte Skill-Auswahl führte mit denselben Attributen zu acht Siegen in acht Elite-Missionen (9–21 Runden). Damit lohnt sich die Zusammenstellung, statt alle Fähigkeiten pauschal freizuschalten.

### Ausrüstung
In je 1.000 reproduzierbaren gewöhnlichen Gear-Drops hatten 96 Underworld-Items (64 Klasse, 32 Fraktion) und 174 Horror-Items (120 Fraktion, 34 Klasse, 20 Spezies) Bindungen. Spezialsets und Katalogartikel besitzen ggf. eigene Voraussetzungen. Der Roll der zusätzlichen Bindung verwendet einen separaten Seed; Seltenheits- und Affixwürfe bleiben unverändert. Die Validierung schließt unerfüllbare Kombinationen aus. Bestandsschutz: die alten Underworld-Katalogartikel bleiben unverändert, alte generierte Gegenstände ohne Basis-ID erhalten keine nachträgliche Prüfung der neuen Bindung.
Ein gezielter Chromium-Test bestätigt sichtbare Anforderungen, deaktiviertes Equip bei unpassenden Charakteren, serverseitiges 409 bei direktem API-Aufruf, erfolgreiches Anlegen beim kompatiblen Charakter und sichtbare Anforderungen in Ausrüstungsübersicht und Dossier. Sowohl generierte als auch feste Gegenstände wurden geprüft.

### Browser-Integration
Der Vite-Produktionsbuild und reale Chromium-Tests sind gelungen: Modulauswahl, zwei getrennte Accounts, Rekrutierung, Kampagne, geteilte Module-Bilder, deutsche Horror-Oberfläche, Theme-Override, Sidebar-Layout und Fähigkeitenkatalog. Die Testseiten erzeugten keine externen Browseranfragen und keine JavaScript-Fehler. Ein Underworld-Infiltrator kann z. B. weder System Override noch Field Medic erlernen.

### Balancing Modern Horror
Der Abschlusslauf mit **648 automatisiert ausgetragenen Gefechten** und die Ergebnisse für Klassen, Fraktionen, Starter und investierte Charaktere sind in [HORROR-BALANCE.de.md](HORROR-BALANCE.de.md) dokumentiert. Zusätzlich wurden die 12 ausrüstungsabhängigen Begegnungen nach der neuen Gear-Bindung wiederholt (9 Siege / 2 Niederlagen / 1 Unentschieden). Insgesamt 660 Abschlussgefechte. Das Rohresultat liegt als JSON vor. Keine Stichprobe kann vollständige Gleichwertigkeit aller Kombinationen garantieren.

### Tatsächliche Migration
`tests/run_worldbound_upgrade.sh` startet das echte v1.7.2-Backend aus dem früheren Source-Tag, erstellt eine SQLite-Datenbank mit Sandbox- und Progression-Profil, Bilddateien, Rekrutierung, Einstellungen, Login-Belohnung und einem noch aktiven Kampf, und startet anschließend Worldbound gegen genau diese Datei. Die Profile behalten IDs, Passwörter, Figuren, Medien, Modell-Settings, Pity/Wallet, laufenden Kampf und alte Fortschrittsdaten. Vor dem Schema-Update entsteht eine geprüfte SQLite-Sicherung. Der alte Kampf lässt sich beenden und korrekt belohnen. Resultat: PASS, auch nach Einführung der Fähigkeits- und Ausrüstungsvoraussetzungen. Zusätzlich wurde ein tatsächlich von v1.7.2 exportiertes Profil-ZIP erfolgreich mitsamt Charakteren und JPEGs importiert. Ein Import in Modern Horror wird abgelehnt.

### ComfyUI – HTTP-Mock, keine GPU-Inferenz
- Tatsächliche HTTP-Verbindung zu einer separat gestarteten Mock-ComfyUI. Verschiedene Modul-Prompts, Portrait- und Biografie-Generator, feste Gegner, Profilbilder, Items und Beziehungen. JPEG-/Thumbnail-Ausgabe, zusätzliche transparente Formate, deduplizierte generationsübergreifende Modulbilder und Zugriffsschutz getestet.
- In zwei Accounts derselben Welt sind gemeinsame Gegnerportraits, Icons und Hintergründe sofort zugänglich. Ein fremdes Modul bekommt bei gleicher Shared-ID HTTP 404. Eigene Uploads bleiben privat und werden nicht bei Sammelgenerierung ersetzt. Alte Kampf-Snapshots behalten Bild-IDs nach ausdrücklicher Neugenerierung. Legacy-Medien- und Portable-HTTP-Tests bestanden.
- **Nicht** getestet: reale FLUX/Qwen-Inferenz, Qualität/Prompttreue generierter Modellbilder und GPU-Performance. Die lokale RTX-4090-Umgebung des Nutzers ist nicht Teil dieser Testumgebung.

### Performance-Stichprobe
Im Entwicklungsprozess: beide Moduldefinitionen geladen und validiert in ca. 0,19 s. Pro Modul 1.000 simulierte Charaktere erzeugt und in SQLite geschrieben (keine KI-Aufrufe): Underworld ca. 15,6 s, Modern Horror ca. 20,9 s. Auslesen einer indizierten Seite mit 50 Roster-Einträgen: ca. 28 ms / 17 ms (reine SQL-Stichprobe, keine Netzwerk-/Renderzeit). Diese Werte sind keine Garantie für andere Hardware. Die APIs begrenzen Pagination, Bilddateien und Archive. Die Module werden pro Prozess validiert/cached.

## Installation / Prüfgrenzen
Die Compose-YAML-Struktur und Bind-Mounts sind syntaktisch überprüft. Python-Backend, Datenbankmigration und Vite-Frontend sind lokal ausführbar. In der Testumgebung ist keine Docker-Engine verfügbar; deshalb ist der erste tatsächliche Docker-Image-Build auf dem Zielrechner noch zu prüfen. Gleiches gilt für reale ComfyUI-Inferenz. Das Release enthält keine Benutzerprofile, Spielstände, Geheimnisse, lokal generierte Shared-Assets oder Modellgewichte.

## Reproduzieren
```bash
# in einer Python-Umgebung mit requirements.txt und den installierten Frontend-Abhängigkeiten
PYTHONPATH=backend python scripts/validate_modules.py
# Falls gewünscht in leeren UD_DATA/WB_MODULES-Testordnern mit Kopie der mitgelieferten Module:
PYTHONPATH=backend python -m pytest -q tests
(cd frontend && npm ci && npm run build)
# HTTP-/Browser-Skripte (venv und Chromium gemäß bestehendem Test-Setup)
bash tests/run_worldbound_generation_http.sh
bash tests/run_worldbound_browser.sh
bash tests/run_worldbound_gear_requirements_browser.sh
# Echte Legacy-Migration benötigt den alten v1.7.2 Git-Tag im Source-Checkout
bash tests/run_worldbound_upgrade.sh
```
