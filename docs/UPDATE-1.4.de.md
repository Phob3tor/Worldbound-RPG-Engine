# Worldbound 1.3.x → 1.4.0 – Galactic Dominion

1. **Sichern:** `docker compose stop`; das bisherige Docker-Volume nicht löschen. Datenbank, private Medien, den gesamten `modules/`-Ordner (inklusive `generated/`), eigene Workflows und `.env` sichern.
2. **Overlay:** `Worldbound-RPG-Engine-Update-v1.3.x-to-v1.4.0.zip` über den bestehenden Projektordner entpacken. Das Archiv enthält ausschließlich neue und geänderte Release-Dateien. Lokale Änderungen an Modul-Prompts zunächst vergleichen; das Overlay ersetzt die Standarddefinitionen mit denselben IDs.
3. **Starten:** `docker compose up -d --build` im bisherigen Ordner. Eigene ComfyUI-Verbindung, GPU-Modelle, Workflows und LoRAs müssen nicht neu eingerichtet werden. Falls `WB_ENGINE_VERSION=1.3.0` in der eigenen `.env` fest gesetzt ist, diesen Wert auf `1.4.0` aktualisieren (der ComfyUI-Image-Tag bleibt unverändert).
4. **Prüfen:** Anmeldung in einem vorhandenen Konto, Charaktere, Ausrüstung, gespeicherte Einstellungen, Bilder und offene Kämpfe kontrollieren. Neue Welt durch Registrierung mit Galactic Dominion auswählen. Die Zuordnung alter Konten ändert sich nicht.
5. **Bilder:** Korrigierte Promptdefinitionen wirken erst bei neuen, ausdrücklich gestarteten Generierungen. Keine automatische Löschung, keine vollständige Neugenerierung beim Start. In der Vorschau zuerst eine Spezies/Manifestation mit festem Seed vergleichen. Bei Neugenerierung bleibt das bisherige Bild bis zum erfolgreichen Abschluss sichtbar.
6. **Zeitabschätzung:** Neu gestartete und fortgesetzte Aufträge werden serverseitig beobachtet. Ohne ausreichend repräsentative Messungen steht zunächst „Calculating estimated time…“ statt eines erfundenen Zeitwertes.

Die Datenbankmigration sichert die vorherige SQLite-Datenbank. Rollback: die vorherige App-Version und die vorher gesicherten Daten **zusammen** wiederherstellen, nicht einen neuen Datenbankstand mit altem Code öffnen. Siehe [Migration](MIGRATION.de.md).

## Einzelne Module

Das Standalone-Archiv Galactic Dominion enthält einen Ordner `galactic-dominion/`, den du unter `modules/` kopieren kannst. Es benötigt Worldbound 1.4.x; bei 1.3.x zuerst das Engine-Update einspielen. Der Neustart des Game-Dienstes erkennt den Ordner. Das Archiv der aktualisierten Altmodule enthält dieselben alten IDs und die überarbeiteten Promptdefinitionen; es ersetzt keine generierten Assets.
