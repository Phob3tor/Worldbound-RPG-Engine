# Testbericht – Worldbound RPG Engine 1.4.0

## Prüfungen der Release-Version

| Bereich | Ergebnis |
| --- | --- |
| Modulvalidierung | Alle 6 Modulordner strikt validiert. |
| Backend-Regression | 346 unterschiedliche pytest-Testfälle (einschließlich neuer Tests für Spezies, Workflow-Mapping, Warteschlangenzeiten und Galactic Dominion). |
| Spezies der Altmodule | 52 Spezies/Nationen, 150 Subtypen, 165 gültige Kombinationen; englische, sichtbare Merkmale bleiben bei verschiedenen Styles erhalten. |
| Galactic Dominion | 16 Spezies, 48 Unterarten, 96 Formen, 20 Klassen, 12 politische Mächte; 288 deterministische Identitätskombinationen. Alle 388 Fähigkeiten technisch ausgeführt; alle 388 Ziel-/Effektdefinitionen sind unterschiedlich. |
| Balancing-Stichprobe | 48 gespiegelte KI-Kämpfe, über alle 20 Klassen und 16 Spezies; 23 Siege pro Seite, 2 Unentschieden. Kämpfe endeten in 18–45 Runden, mit begrenzten HP/AP/Ressourcen/Wiederbelebungen. |
| Release-Migration 1.3 → 1.4 | Echte vorherige Release-Dateien, je ein Konto aus allen fünf Welten; Datenbankintegrität, Backup, aktive Kämpfe, Ausrüstung, persistierte Einstellungen, private und gemeinsam genutzte Bilder und Profil-Export/Import geprüft. |
| HTTP-Integration | Rekrutierung und Spielmodi aller sechs Welten; zwei nichtmenschliche Galactic-Rekruten; Gruppenreputation, Kampagne, Boss, Raid, Tower, Survival, Training, Auto-Farming, Verträge, Kataloge und Markt. |
| Queue/ETA | Tatsächlicher Mock-HTTP-Service, getrennte Messreihen für fünf Rekruten und fünf Icons, Drei-Bilder-Batch, Pause/Fortsetzen, Fehler und unbekannte Schätzung bei zu wenig Daten. |
| Diagnose-Oberfläche | Chromium: konkrete Werwolf-Form, feste Seeds, alter/neuer Prompt, API-Workflow-Export, persistente private und Boss-Portrait-Neugenerierung. |
| Modulübergreifende Oberfläche | Chromium: Modulauswahl, vier unveränderliche Profilzuordnungen, Galactic Spezies/Macht-Trennung, 40 Missionen, Arena, Horror, Assets, deutsche Labels und Profiltrennung; keine externen Requests. |
| Portrait-HTTP | Tatsächlich gemappter Hybrid-Prompt mit Legacy-Vergleich, festem Seed, persistenter privater und gemeinsamer gefilterter Neugenerierung; Identität, Fähigkeiten, Ausrüstung und alte Variante erhalten. |
| Generation Studio | Chromium: Style-/LoRA- und LLM-Einstellungen, Testlabor und vorhandene Generierungsfunktionen. |

Die Tests prüfen den Code, konkrete Prompt-/Workflow-Eingaben und die Datenwege bis zu einer lokalen **Mock-ComfyUI**-HTTP-Schnittstelle. Mock-JPEGs und Mock-Biografien sind keine KI-generierten Testbilder. Es wurde weder ein realer FLUX-/LLM-GPU-Lauf noch die Docker-Installation auf Windows durchgeführt. Die Produktion des Frontends wurde gebaut. Docker ist in der Entwicklungsumgebung nicht verfügbar; die Backend- und Browserintegration läuft direkt in einer isolierten Testumgebung.

Die Balancing-Stichprobe garantiert nicht die mathematische Ausgewogenheit aller möglichen Teams. Sie prüft insbesondere endliche Kämpfe, Ausführbarkeit der neuen Mechaniken und Ressourcenobergrenzen. Die visuelle Qualität der neuen Prompts lässt sich erst mit den ausgewählten Modellen, Styles und LoRAs auf der Ziel-GPU beurteilen.

## Reproduzieren

Vom entpackten Engine-Root aus, eine virtuelle Umgebung `.venv` anlegen und aktivieren (die Shell-Testskripte verwenden `.venv/bin/python`), Python-Abhängigkeiten gemäß `requirements.txt` sowie `pytest`, `httpx`, Node/npm und Playwright/Chromium für Browserprüfungen installieren. Die Testskripte erzeugen grundsätzlich isolierte Testdaten und verwenden lokale Mock-Dienste; keine echte Modellgenerierung und keine Modelle erforderlich. Für einzelne pytest-Runs einen separaten Daten-/Modulordner verwenden, niemals den produktiven Docker-Datenpfad.

```bash
PYTHONPATH=backend python scripts/validate_modules.py
# Temporäre Kopie der Module statt produktiver Pfade:
tmp=$(mktemp -d)
cp -a modules "$tmp/modules"
mkdir "$tmp/data"
UD_DATA="$tmp/data" WB_MODULES="$tmp/modules" PYTHONPATH=backend python -m pytest -q tests
cd frontend && npm ci && npm run build && cd ..
# Die Browser-Skripte importieren diese Testabhängigkeiten lokal:
mkdir -p .browsers
(cd .browsers && npm install playwright-core@1.52.0 @sparticuz/chromium@137.0.1)
bash tests/run_worldbound_140_http.sh
bash tests/run_generation_timing_http.sh
bash tests/run_generation_studio_browser.sh
bash tests/run_generation_diagnostics_browser.sh
bash tests/run_worldbound_browser.sh
```

Für die historische Upgrade-Prüfung benötigt `tests/run_worldbound_140_upgrade.sh` zusätzlich das vorherige vollständige Release-Archiv `Worldbound-RPG-Engine-v1.3.0.zip` (siehe Skript). Sie initialisiert reale 1.3-Daten vor dem Start des 1.4-Codes, statt lediglich eine neue 1.4-Datenbank zu prüfen.

## Prüfung auf dem Zielrechner

1. Upgrade gemäß [Update-Anleitung](UPDATE-1.4.de.md), Daten vorher sichern.
2. Mit dem eigenen ComfyUI im FLUX-Testlabor für Engel, Geist, Werwolf-Hybrid, Ork, Zyklop, Threxian und Synthari denselben Seed und dieselben Modelldateien verwenden; Legacy-/neuen Prompt vergleichen.
3. Mit mehreren Styles und optional einer LoRA überprüfen, dass die sichtbare Anatomie erhalten bleibt.
4. Einzelnes vorhandenes Portrait erfolgreich neu generieren; vorheriges Bild und alle anderen Charakterdaten kontrollieren.
5. Erst danach eine größere Gruppe zur Generierung einreihen und die tatsächliche, konfigurationsabhängige Zeitschätzung beobachten.
