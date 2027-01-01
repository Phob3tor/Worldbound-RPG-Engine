> Historischer Hinweis: Seit Worldbound 1.16.0 ist Global Image Management standardmäßig offen. Der hier beschriebene Operator-Schutz ist seither optional (siehe GLOBAL-IMAGE-MANAGEMENT.de.md).

# Worldbound RPG Engine 1.10.0 – Beyond the Last Horizon

Vorhandene Installationen 1.9.x: erst den Container anhalten, vollständiges
Backup von Profilen und Datenträgern (inklusive selbst erzeugter Modulassets)
erstellen, anschließend den Inhalt des Update-ZIP über das vorhandene
Projektverzeichnis legen. Lokal geänderte Definitionen vor dem Überschreiben
abgleichen. Nicht die persönlichen Daten, `.env` oder Modelle löschen.

```sh
docker compose down
# Backup der persistenten Daten und der Module erstellen (siehe Migration).
# Update-Dateien in das Projektverzeichnis kopieren.
# Falls WB_ENGINE_VERSION explizit in .env gesetzt ist, auf 1.10.0 ändern.
docker compose up -d --build
```

Der Dienst bleibt standardmäßig auf Port 61984. SQLite-Revision
`0013_engine1100` übernimmt bestehende JSON-Zeilen unverändert und nutzt
die vorhandene Vor-Migrationssicherung. Neue Felder sind optional.
Dead Man’s Frontier ist ein zusätzliches Modul und wird beim Anlegen eines neuen
Profils gewählt. Alte Profile sind weiter ihrer ursprünglichen Welt zugeordnet.

Für eine frische Installation das vollständige Paket entpacken und nach README
starten. Kein zusätzliches Modell und kein neuer ComfyUI-Workflow erforderlich.
Die vorhandene Art-Direction- und GPU-Konfiguration bleibt bestehen.
Niemals ein neues Datenformat mit einer älteren Engine öffnen; bei Rückkehr
zur älteren Version die Sicherung aus der vorherigen Version wiederherstellen.
Siehe [Migration](MIGRATION.de.md).

Die neue installationsweite Bildverwaltung ist ohne Spieleraccount nutzbar. Setze einen
eigenen geheimen `WB_ART_OPERATOR_KEY` (mindestens 12 Zeichen) in `.env` und starte
den Dienst erneut. Ein starker vorhandener Setup-Schlüssel wird als Fallback akzeptiert.
Kein privater Bildeintrag wird bei globaler Generierung geändert. Standardmäßig werden
nur fehlende gemeinsame Bilder erzeugt. Siehe [Bildverwaltung](GLOBAL-IMAGE-MANAGEMENT.de.md).
