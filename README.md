# Worldbound RPG Engine 1.3.0 – Divine Ascension

Eine lokale, offline spielbare Collectible-RPG-Engine ohne Werbung, Echtgeldkäufe oder externe Spielserver.
Aus Underworld Dynasty 1.7.2 entstanden: ein gemeinsamer Spielkern, fünf vollständig installierte Welten,
separat verwaltete Profile und ein deklaratives, lokal editierbares Modulformat.

- **Legends of Olympus:** eine eigene mythische Welt mit 16 Abstammungen, 18 Klassen, 338 Fähigkeiten, 16 göttlichen Schutzpatronen und Divine Favor, sieben Kampagnenkapiteln / 35 Missionen, zwölf Bossen, sieben Raids und Artefakten.
- **Arcane Realms:** eigenständige High-Fantasy-Welt Eldervale, 16 Völker, 20 Klassen, 350 Fähigkeiten, 12 Kapitel und 36 Missionen, zwölf Dungeons, sieben Raids, Beschwörungen, magische Ressourcen, Handwerk und Verzauberungen.
- **Underworld Dynasty:** bewährte Urban-Noir-Welt, 12 Klassen, 200 Fähigkeiten, 8 Fraktionen, 7 Kapitel/23 Missionen.
- **Arena of Empires:** zwölf antike Nationen, 14 Klassen, neun Kampagnenkapitel, variable Ausrüstung mit Handbelegung, verzweigte Talentgraphen, Ruhm und ein eigenes Bronze-/Sandstein-Theme.
- **Modern Horror:** Vesperbridge und die Welt hinter dem Schleier, 8 Gruppierungen mit unterschiedlichen Spezies und Unterarten, 12 Klassen, 200 neue Fähigkeiten, 9 Kapitel/27 Missionen, eigene Dungeons, Raids, Endgame- und Belohnungsinhalte.
- Fähigkeiten besitzen abhängig von der Welt Klassen-, Fraktions-, Spezies-, Unterart- und/oder Herkunftsvoraussetzungen. In Underworld bleiben 45 allgemein zugänglich, 147 sind klassengebunden, 16 besitzen Fraktionsvoraussetzungen (8 überschneiden sich). Bereits gelernte Altfähigkeiten bleiben nutzbar.
- Ausrüstung kann gelegentlich Klassen-, Fraktions- bzw. Speziesvoraussetzungen besitzen; die meisten Drops bleiben offen. Die Voraussetzungen werden serverseitig geprüft und in der Oberfläche angezeigt.
- Spielsysteme: Rekrutierung, Progression/Sandbox, Ausrüstung und Sets, Team- und Fraktionssynergien, Talente, Mastery, Beziehungen, Kampagne, Arena, Survival, Training, Dungeons/Bosse, mehrstufige Raids, Tower, Bounties, Daily/Weekly Challenges, Expeditionen, Contracts, Achievements, Login-Rewards, Markt, Werkstatt, Auto-Battle, Auto-Farming, Statistiken und portables Profil-Backup.

## Start mit Docker (Linux/Windows mit Docker Compose)

ZIP in einen **eigenen Ordner** entpacken. Docker muss installiert und gestartet sein.

```bash
cp .env.example .env
docker compose up -d --build
```

Aufrufen: **http://localhost:61984**. Bei einer parallelen Underworld-Installation einen anderen freien Port in `.env` setzen (`UD_PORT`). Standardmäßig nur lokal gebunden. Keine Internetverbindung für das laufende Spiel erforderlich. Der erstmalige Build lädt Docker-Images und Paketabhängigkeiten, falls diese nicht bereits lokal vorliegen.

Registrierung: Spielwelt dauerhaft auswählen, Sandbox oder Progression wählen, Account erstellen.
Andere Spielwelt = neuer Account. Progression startet standardmäßig mit zehn Standard-Rekrutierungen; Sandbox bleibt frei. Die Oberfläche zeigt das gewählte Modul und dessen Darstellungsregeln an.

### Bestehende Underworld-Dynasty-Installation
**Nicht das alte Volume löschen.** Siehe [Migration](docs/MIGRATION.de.md). Am sichersten zunächst separater Start plus Profilexport/-import in ein neues passendes Underworld-Profil. Alternativ wird auf einer Kopie der bisherigen SQLite-Datenbank die bestehende Installation automatisch migriert; ein SQLite-Sicherungsstand wird vor der Schemaänderung erstellt. Die alte Welt und die IDs bleiben bestehen.

### Update von Worldbound 1.2.x

Vor dem Update Profil und Datenverzeichnis sichern. Das Update-Archiv in den vorhandenen Projektordner entpacken (keine eigenen Daten, generierten Bilder oder .env löschen); anschließend `docker compose up -d --build`. Die Datenbankmigration legt bei Bedarf automatisch eine SQLite-Kopie an. Details in [Update-Anleitung 1.3](docs/UPDATE-1.3.de.md) und [Migration](docs/MIGRATION.de.md).

## Optionaler automatischer Installer
Linux: `./install.sh`. Windows: `.\install.ps1` in PowerShell. Optionen für vollständige Installation mit GPU und ComfyUI, bereits vorhandene Modelle, externe ComfyUI-Instanz oder Mock. Python 3 auf dem Host und Docker werden vorausgesetzt; fehlende System- oder Treibervoraussetzungen werden erklärt, nicht ungefragt geändert. Modelle werden separat geladen und geprüft. Es gibt keine Modellgewichte in den Release-ZIPs.

## Lokale KI
Wie bisher: externe ComfyUI-Installation auf dem Haupt-PC, z. B. RTX 4090, erreichbar über `http://host.docker.internal:8188`. In ComfyUI-Portzugriff nur für dein lokales vertrauenswürdiges Netz freigeben. Die Engine nutzt weiterhin die extern editierbaren Workflow-JSONs und den vorhandenen optionalen Custom Node `comfy_custom_nodes/underworld_text`. GPU-Modelle liegen entweder in deiner externen ComfyUI-Installation oder im optionalen, separaten ComfyUI-Docker-Container.

Bei einer herkömmlichen Installation bleiben Patricks bewährte Live-Defaults erhalten: FLUX Schnell Q6_K / FP8-T5, 256 × 256, 4 Steps, CFG 1, Qwen2.5 3B; vorhandene Profile behalten ihre Einstellungen. In Settings Verbindung prüfen und Testgenerierung starten. Bei Bedarf `Mock` wählen (keine echte KI-Inferenz, nützlich für Offline-Tests ohne GPU). Aktuelle GGUF-, Safetensors- und FP8-Workflows bleiben erhalten; ein LLM-Server ist nicht erforderlich.

Managed installations recommend the quantized Qwen2.5 7B model for suitable GPUs (e.g. the 24 GB profile). Art Direction offers per-world defaults and custom style/category overrides, LoRA chains/presets, workflow-based FLUX parameters and LLM presets/prompt templates; the labs preview and test exact configurations. The worker serializes expensive generation. Shared variants are retained; legacy images and manual uploads are not erased by style changes. In Art Direction, **Regenerate all** optionally includes reusable module images and personal roster portraits, equipment and the profile avatar. A persistent plan gradually fills the queue and activates new variants only on success. Existing manually uploaded images are skipped by default.

Shared Assets: automatisch generierte **weltweite Icons, feste Gegnerportraits und Schauplatzbilder** im jeweiligen Modulordner; eigene Charaktere, Inventargegenstände, Profilbilder und benutzerspezifische Uploads bleiben im Profil. Eigene Bild-Uploads haben Vorrang. Kleine Bildgrößen und JPEG-Komprimierung bleiben erhalten. Vollständiges Backup des Modulordners mitnehmen, wenn generierte Modulbilder zwischen Rechnern übertragen werden sollen.

## Dokumentation
- [Installation in English](docs/INSTALLATION.en.md)
- [Update 1.3](docs/UPDATE-1.3.de.md)
- [Release-/Testbericht 1.3](docs/WORLDBOUND-1.3-TESTS.de.md)
- [Generische Schutzpatrone und Gunst](docs/PATRONS.md)
- [LLM-Einstellungen](docs/LLM-SETTINGS.de.md) / [English](docs/LLM-SETTINGS.md)
- [Art Direction und Bildvarianten](docs/ART-DIRECTION.de.md) / [English](docs/ART-DIRECTION.md)
- [FLUX und LoRA](docs/FLUX-LORA.md)
- [Automatische Installation und Diagnose](docs/DEPLOYMENT.de.md) / [English](docs/DEPLOYMENT.en.md)
- [Third-party components and licenses](docs/THIRD-PARTY.md)
- [Contributing](CONTRIBUTING.md)
- [Installation](docs/INSTALLATION.de.md)
- [Migration und Backups](docs/MIGRATION.de.md)
- [Neue modulare Systeme 1.2.0](docs/ENGINE-1.2.de.md)
- [Crafting, Sockel und Verzauberungen](docs/CRAFTING.de.md)
- [Arcane Realms: Völker, Klassen, Fähigkeiten und Talente](docs/ARCANE-CHARACTERS.de.md)
- [Arcane Realms: Balancing und Stichproben](docs/ARCANE-BALANCE.de.md)
- [Ressourcen und Beschwörungen](docs/combat-resources-summons.md)
- [Release-/Testbericht 1.2](docs/WORLDBOUND-1.2-TESTS.de.md)
- [Neue modulare Systeme 1.1.0](docs/ENGINE-1.1.de.md)
- [Ausrüstung, Kategorien und Werkstatt](docs/EQUIPMENT.de.md)
- [Talentgraphen und Effektdefinitionen](docs/talent-graphs.md)
- [Modding-Handbuch](docs/MODDING.de.md)
- [Engine-Architektur](docs/WORLDBOUND-ARCHITECTURE.de.md)
- [Modul-Weltinhalte](docs/WORLD-CONTENT.de.md)
- [Modern-Horror-Kampfregeln](docs/HORROR-COMBAT.de.md) und [Balance-Audit](docs/HORROR-BALANCE.de.md)
- [Theme-Format](docs/THEMES.md)
- [KI-Generierung und gemeinsame Assets](docs/GENERATION.de.md)
- [Release-/Testbericht 1.1](docs/WORLDBOUND-1.1-TESTS.de.md)
- [Namenskonventionen und historische Gestaltung](docs/ARENA-CHARACTERS.de.md) sowie [Arena-Balancebericht](docs/ARENA-BALANCE.de.md)
- [Release-/Testbericht 1.0](docs/WORLDBOUND-TESTS.de.md)
- [Vorherige Underworld-Anleitung mit allen bestehenden Systemen](docs/UNDERWORLD-1.7.2.de.md)
- [Changelog](CHANGELOG.md)

`module-template/` enthält eine kommentierte, installierbare Vorlage. Sie wird außerhalb von `modules/` nicht erkannt. Der Modulkatalog akzeptiert nur validierte, kompatible Datenmodule; unbekannte Effektoperationen werden abgelehnt. Neue Module per Hostordner hinzufügen und Dienst neu starten, ohne Image-Neubau.

Die Engine simuliert ein vollständig fiktives Rollenspiel. Die KI erzeugt Darstellung und erzählerische Inhalte, nicht frei erfundene Spielregeln oder numerische Kampfeffekte.
