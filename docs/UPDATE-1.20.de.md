# Update 1.19.x → 1.20.0 — Creative Freedom

**Keine neue Welt.** Die 21 vorhandenen Module bleiben erhalten. Für Neuinstallationen genügt das vollständige ZIP. Für eine vorhandene 1.19.x-Installation das Update-ZIP verwenden.

1. Beende die Anwendung: `docker compose down` (ohne `-v`).
2. Sichere Daten/Volumes, Modulordner mit generierten Assets, eigene Prompts/Workflows, lokale `.env` und gegebenenfalls Profilexporte.
3. Entpacke die Dateien des Update-ZIP in den bestehenden Projektordner. Die ZIP enthält nur neue und geänderte Quelldateien. Falls du die offiziellen Modul-Promptdaten manuell editiert hast: Vergleiche deine Änderungen zuerst und übernimm sie gezielt. Der vorhandene verwaltete Updater bewahrt geänderte lokale Dateien und legt das neue Original zum Vergleich im Backup ab.
4. Falls `WB_ENGINE_VERSION` in deiner `.env` explizit gesetzt ist, ändere es auf `1.20.0`.
5. Falls der lokale ComfyUI-Custom-Node `underworld_text` installiert ist, sichere dort eigene Änderungen und aktualisiere ihn aus `comfy_custom_nodes/underworld_text`. Starte ComfyUI danach neu. Keine neuen Modellgewichte erforderlich.
6. `docker compose up -d --build`; öffne http://localhost:61984.

**Modi bleiben dauerhaft an das Profil gebunden.** Für Custom Game ein neues Profil im gewünschten Modul anlegen. Die Regeln gelten nur für dieses Konto; Reset bedeutet Regelreset, nicht Spielstand-Reset. Bestehende Bilder werden nicht neu generiert. Neue Bilder erhalten versionsbezogene Metadaten; die gezielte Neugenerierung ist freiwillig.

Tabellen- und Alterserweiterungen benötigen keine Änderungen an den Spielern. Die Revision markiert lediglich die neue Engineversion. Bei Rollback die vorherige Engine **gemeinsam mit der vor dem Update erstellten Datensicherung** wiederherstellen (siehe [Migration](MIGRATION.de.md)).
