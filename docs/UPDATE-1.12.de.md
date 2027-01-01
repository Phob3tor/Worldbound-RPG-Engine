# Worldbound RPG Engine 1.12.0 – Secrets Never Sleep

Dieses Update baut auf Worldbound 1.11.0 einschließlich aller vorherigen
Hotfixes auf. Midnight Society ist die vierzehnte unabhängige Spielwelt.

## Bestehende Installation

1. Generierungsaufträge abschließen oder pausieren; `docker compose down`
   (niemals `-v`).
2. Datenvolume, Modulordner einschließlich `generated/`, eigene Workflows
   und `.env` sichern. Compose-Projektname und Volumes beibehalten.
3. `Worldbound-RPG-Engine-Update-v1.11.x-to-v1.12.0.zip` in das bestehende
   Projekt entpacken; eigene modifizierte Quelldateien vorher abgleichen.
4. Wenn `WB_ENGINE_VERSION` in `.env` festgesetzt ist, auf `1.12.0` ändern;
   `docker compose up -d --build`.

Port 61984 bleibt unverändert (sofern nicht in `.env` angepasst). Vor der
Migration erstellt die Engine eine konsistente SQLite-Sicherung. Revision
`0015_engine1120` schreibt keine alten Datenzeilen um. Für Rollback stets
die frühere Engine zusammen mit ihrer Sicherung verwenden.

## Modul einzeln installieren

Auf Engine 1.12.x den Ordner `midnight-society/` aus dem Einzelmodul-ZIP
nach `modules/` kopieren. Dienst neu starten und bei Profilerstellung
Midnight Society wählen. Die bisherigen dreizehn Welten können ohne das
neue Modul verwendet werden.

## Lokale KI und Art

Die enthaltenen Modell-/Workflow-Defaults und privaten Medien werden nicht
überschrieben. Keine Pflichtgenerierung, keine neuen Gewichte. Die globale
Bildverwaltung am Login verwendet den vorhandenen Operator-Schlüssel.
Compact reduziert Varianten. Eigene Identitätsporträts sind optional; ohne
Referenzworkflow ist exakte Gesichtsgleichheit nicht garantiert.

Siehe [Migration](MIGRATION.de.md) und [Testbericht](WORLDBOUND-1.12-TESTS.de.md).
