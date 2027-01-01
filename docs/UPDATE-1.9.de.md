# Worldbound RPG Engine 1.9.0 – Invisible Frontiers

Vorhandene Installationen 1.8.x: erst den Container anhalten, vollständiges
Backup von Profilen und Datenträgern (inklusive selbst erzeugter Modulassets)
erstellen, anschließend den Inhalt des Update-ZIP über das vorhandene
Projektverzeichnis legen. Lokal geänderte Definitionen vor dem Überschreiben
abgleichen. Nicht die persönlichen Daten, `.env` oder Modelle löschen.

```sh
docker compose down
# Backup der persistenten Daten und der Module erstellen (siehe Migration).
# Update-Dateien in das Projektverzeichnis kopieren.
# Falls WB_ENGINE_VERSION explizit in .env gesetzt ist, auf 1.9.0 ändern.
docker compose up -d --build
```

Der Dienst bleibt standardmäßig auf Port 61984. SQLite-Revision
`0012_engine190` übernimmt bestehende JSON-Zeilen unverändert und nutzt
die vorhandene Vor-Migrationssicherung. Neue Felder sind optional.
Microcosmos ist ein zusätzliches Modul und wird beim Anlegen eines neuen
Profils gewählt. Alte Profile sind weiter ihrer ursprünglichen Welt zugeordnet.

Für eine frische Installation das vollständige Paket entpacken und nach README
starten. Kein zusätzliches Modell und kein neuer ComfyUI-Workflow erforderlich.
Die vorhandene Art-Direction- und GPU-Konfiguration bleibt bestehen.
Niemals ein neues Datenformat mit einer älteren Engine öffnen; bei Rückkehr
zur älteren Version die Sicherung aus der vorherigen Version wiederherstellen.
Siehe [Migration](MIGRATION.de.md).
