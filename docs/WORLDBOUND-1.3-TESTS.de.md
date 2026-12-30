# Worldbound RPG Engine 1.3.0 – Divine Ascension
## Abnahme und Testbericht
Stand: 30.12.2026. Entwicklung vom bisherigen Worldbound 1.2.0 ausgehend,
ohne Änderung der vier ursprünglichen Modul-IDs oder der vorhandenen
Spielstandsdaten. Die SQLite-Migration 0006 legt zunächst ein konsistentes
Backup des alten SQLite-Standes an. Keine Nutzer-Spielstände oder externen
Modelle befinden sich in den Release-Archiven.

## Neue Welt
Legends of Olympus: 16 Abstammungen, 16 unabhängige Schutzpatrone, 18 Klassen,
338 aktive/passive Fähigkeiten, 45 Statuseffekte, 12 Schadensarten, sechs
Kampfressourcen, 14 Beschwörungen, 34 Talentbäume, 35 Missionen in sieben
Kapiteln, 133 benannte Gegner, zwölf Dungeonbosse, sieben Raids, 40 Turmebenen
und sieben Expeditionen. Dazu 12 Ausrüstungsslots, 33 Kategorien, 78 Basistypen,
70 Kataloggegenstände, 57 Sets, 38 Materialien, 54 Rezepte, 14 Komponenten
und zehn Verzauberungen. Die kleinsten kulturellen Namenspools haben
86 weibliche, 90 männliche Vornamen und 87 Beinamen. 28 lokale SVG-Assets
sind Fallbacks; fotorealistische/illustrative Bilder kommen aus ComfyUI.

Die Modulprüfung und ausführbaren Tests prüfen alle Fähigkeitstypen, 384
Namensrolls, 48 gemischte AI-Kämpfe (13–45 Runden, 24 Siege pro Seite
bei gespiegelt angeordneten Teams, keine Draws) sowie die Grenzen von AP,
Ressourcen und Lebenspunkten. Keine statistische Garantie perfekter Balance.
Englisch ist die Quellsprache; deutsche Schlüsselbegriffe, Gattungen,
Klassen und mechanische Fähigkeitsbeschreibungen sind lokalisiert, mit
englischem Fallback insbesondere für bestimmte Lore-Texte.

## Integration
- Regression: 266 erfolgreiche pytest-Tests in sechs Testgruppen bzw. im
  abschließenden Wiederholungslauf; zusätzlich gezielte Modultests, HTTP- und
  Chromium-Integration. Produktionsbuild mit TypeScript erfolgreich.
- Migration: vier frühere Modul-Spielstände aus der echten 1.2.0-Basis
  erfolgreich nach 1.3.0 übernommen: Login, vorhandene Figuren, Werte,
  laufende Kämpfe, portable Profile und SQLite-Sicherungsintegrität.
- Separater HTTP-Mock-ComfyUI: neue Olympus-Rekrutierung mit JPEG und
  Biografie; erfolgreiche Arena-, Kampagnen-, Dungeon-, Raid-, Tower- und
  Survivalabläufe.
- Art Direction: 22 integrierte Stile, kategorie-/modulbezogene Einstellungen,
  persistenter Masterplan, Render-Varianten ohne Löschung des alten Bildes,
  Schutz manueller Uploads, Trennung von Modulen und einzelnen Profilen.
  HTTP-Test einschließlich Restyling eines privaten Charakters und Wiederwahl
  seiner bisherigen Grafik. Separate Tests für private Ausrüstung und Avatar.
- FLUX: Modell- und Node-Erkennung, LoRA-Ketten, tatsächlich an gemappte
  Nodes gesendete Parameter, zwei PNG-Laborausgaben und normale Rekrutierung;
  begrenzte Retry-Regeln.
- LLM: erweiterte Settings/Presets/Templates, striktes JSON, Textlabor,
  vollständige Charaktergenerierung mit Mock-ComfyUI und Telemetrie der
  tatsächlich gelieferten Werte.
- Chromium: Settings-Setup, Stilprofil erstellen/ändern/zuordnen, Promptvorschau,
  LoRA-Konfiguration, Testbild und LLM-Diagnose in der realen Anwendung.
- Roster: Chromium prüft den permanent sichtbaren TP-/PP-Kontostand in der
  Charakteransicht beim Wechsel zwischen Fähigkeiten, Talenten und Progression;
  ein echter Trainingsvorgang reduziert den angezeigten TP-Kontostand entsprechend
  der API-Antwort.
- Installer: Unit-Tests, Bash-Syntax, Compose-YAML-Struktur und vollständige
  HTTP-Mock-Rekrutierung. SHA-256 und Dateilänge werden vor Nutzung von
  heruntergeladenen Modellen überprüft, ohne vorhandene fremde Modelle zu
  überschreiben.

## Nicht verifiziert
Die Entwicklungsumgebung verfügt nicht über Docker Engine, NVIDIA-GPU
oder Windows PowerShell. Der reale Docker-Build der ComfyUI-Instanz, CUDA-
Inferenz, konkrete LoRA-Kompatibilität und Windows-Skriptausführung sind
daher **nicht** live verifiziert. Die Installer enthalten Diagnose- und
Integrationstests für die Zielhardware. Vor einer großen Bildregeneration
erst ein Einzelbild mit den gewählten Einstellungen prüfen. Ein erneuter
Render ist keine Garantie für exakt identische Gesichter oder Posen.

## Reproduzieren
Nach Installation der Entwicklungsabhängigkeiten:
```bash
PYTHONPATH=backend python scripts/validate_modules.py
PYTHONPATH=backend pytest -q tests
bash tests/run_worldbound_130_upgrade.sh
bash tests/run_olympus_http.sh
bash tests/run_art_direction_http.sh
bash tests/run_flux_lab_http.sh
bash tests/run_generation_studio_browser.sh
bash tests/run_dossier_wallet_browser.sh
```
Browser-Skripte setzen die vorhandene lokale Chromium-/Playwright-Testumgebung
voraus. Alle Tests nutzen temporäre Spielstände. Der integrierte Mock
erzeugt deterministische Testdaten, keine echte KI-Grafik.
