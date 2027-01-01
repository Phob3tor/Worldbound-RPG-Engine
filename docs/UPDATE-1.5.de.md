# Worldbound 1.4.x → 1.5.0 – Tides of Fortune

1. **Sichern:** `docker compose stop`; bestehendes Docker-Volume nicht löschen. Datenbank, private Medien, den gesamten `modules/`-Ordner einschließlich `assets/generated/`, eigene Workflows und `.env` sichern.
2. **Overlay:** `Worldbound-RPG-Engine-Update-v1.4.x-to-v1.5.0.zip` über den bestehenden Projektordner entpacken. Es enthält nur geänderte und neue Release-Dateien. Lokal angepasste Moduldefinitionen vor dem Überschreiben vergleichen.
3. **Starten:** Falls in `.env` `WB_ENGINE_VERSION=1.4.0` fest gesetzt ist, aktualisiere ihn auf `1.5.0`. Dann `docker compose up -d --build` im bisherigen Projektordner. Der ComfyUI-Image-Tag, die Modellinstallation, API-Workflows und der Port (`61984`, sofern nicht geändert) bleiben bestehen.
4. **Prüfen:** Bestehende Konten öffnen, Ausrüstung, gespeicherte Einstellungen, Bilder und offene Kämpfe kontrollieren. Bei neuen Konten Tides of Fortune auswählen. Die Zuordnung alter Konten ändert sich nicht.
5. **Charaktere:** Bestehende Charaktere behalten ihre bisherigen Werte, Traits und Entwicklungspotenzial werden nicht automatisch nachgetragen. Neue Rekruten bekommen die konfigurierten Eigenschaften. Eine bewusste Individualisierung vorhandener Charaktere ist separat und einmalig möglich. Module können beide Mechaniken abschalten.
6. **Schiffe:** Tides of Fortune bietet in den Expeditionen das eigene Schiff mit Ausrüstung und Mannschaftsrollen. Alte Module nutzen ihre gewohnten Expeditionen und benötigen kein Fahrzeug.
7. **Bilder:** Die optionale Vorschau erlaubt eine kleine Auswahl vor einem großen Auftrag. Eine Vorschau startet keine Massengenerierung; die Entscheidung liegt bei dir. Alte Bilder bleiben aktiv, bis ein neuer Auftrag ausdrücklich ausgeführt und erfolgreich abgeschlossen wurde.

Die Alembic-Revision 0008 schreibt bestehende Charakter-/Kampf-/Medienzeilen nicht um. Sie sorgt dafür, dass die Engine vor dem Upgrade einen konsistenten SQLite-Sicherungsstand anlegt. Bei Rollback die vorherige App-Version **zusammen mit** der vorher gesicherten Datenbank und den Moduldefinitionen wiederherstellen. Kein `docker compose down -v`. Siehe [Migration](MIGRATION.de.md).

## Einzelne Modules

`Worldbound-Tides-of-Fortune-v1.0.0.zip` enthält den Modulordner `tides-of-fortune/`. Nach Installation von Engine 1.5.x in `modules/` kopieren. Die App erkennt ihn beim Neustart anhand der Manifest-Datei. Das Paket der aktualisierten Altmodule enthält neue, optionale Trait-Definitionen und die Versionskompatibilität, keine privaten oder gemeinsam generierten Bilder.
