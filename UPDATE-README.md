# Update 1.20.x → 1.21.0 — Fluid Experience

**Keine zusätzliche Welt.** Die 21 vorhandenen Module bleiben erhalten. Für Neuinstallationen genügt das vollständige ZIP; für 1.20.x das Update-ZIP.

1. `docker compose down` (ohne `-v`).
2. Sichere Daten/Volumes, Modulordner einschließlich erzeugter Bilder, eigene Workflows/Prompts und `.env`. Alternativ zusätzlich die Profile exportieren.
3. Entpacke das Update-ZIP in den bestehenden Projektordner. Es enthält nur geänderte und neue Quellen, keine Spielstände.
4. Falls `WB_ENGINE_VERSION` explizit in `.env` gesetzt ist: `1.21.0` eintragen.
5. `docker compose up -d --build`, dann http://localhost:61984 öffnen.

Die DB-Migration fügt Indizes hinzu. Bilder und vorhandene Custom-Game-Regeln werden weder überschrieben noch automatisch neu generiert. Kein neues KI-Modell und kein neuer ComfyUI-Custom-Node notwendig. Technische Diagnose steht in den Settings sowie in Global Image Management zur Verfügung. Opt-in-Empfehlungen und Vorschauen ändern Ausrüstung erst nach Bestätigung. Bereinigung ist auf nachweislich alte temporäre Dateien beschränkt; bestehende Bilder und bewusst hochgeladene Dateien werden nicht automatisch gelöscht.

Rollback: Vorherige Engine **gemeinsam mit der vor dem Update erstellten Datensicherung** wiederherstellen (siehe [Migration](docs/MIGRATION.de.md)).

## ZIP-Dateirechte (Linux)

Falls bereits das ursprünglich veröffentlichte ZIP entpackt wurde, repariere bei einem Startfehler die Leserechte der Quellen im Projektordner:

```bash
chmod -R a+rX backend migrations scripts modules workflows
chmod a+r alembic.ini
docker compose up -d --build --force-recreate
```

Das korrigierte Archiv besitzt lesbare Dateirechte. Bestehende Datenvolumes bleiben unangetastet.
