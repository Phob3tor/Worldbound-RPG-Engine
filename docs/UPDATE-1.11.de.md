# Worldbound RPG Engine 1.11.0 – Beyond the Waking World

Dieses Update basiert auf 1.10.0 inklusive Login-, Rekrutierungs- und
Compact-Portrait-Hotfix. Es ergänzt The Dreaming als eigenständige 13. Welt.
Bestehende Accounts sind weiterhin fest ihrer bisherigen Welt zugeordnet.

## Bestehende Installation

1. Vor dem Update Generierungsaufträge abschließen oder anhalten. Den
   Spielcontainer stoppen: `docker compose down` (niemals `-v`).
2. Persistentes Datenvolume, Modulordner einschließlich `generated/`, eigene
   Workflows und `.env` sichern. Die vorhandenen Compose-Projektnamen beibehalten.
3. Das Archiv `Worldbound-RPG-Engine-Update-v1.10.x-to-v1.11.0.zip` in den
   bisherigen Projektordner entpacken; lokal geänderte Definitionen abgleichen.
   Die Update-Dateien ersetzen nur mitgelieferte Quelldateien, keine
   generierten Bilder, Modelle, persönlichen Daten oder lokalen Einstellungen.
4. Falls `WB_ENGINE_VERSION` in deiner .env festgesetzt ist, auf `1.11.0`
   ändern. Dann `docker compose up -d --build` starten.

Weiterhin Port 61984 (sofern nicht in .env geändert). Vor dem Upgrade
erzeugt die Engine eine konsistente SQLite-Sicherung. Revision
`0014_engine1110` verändert bestehende JSON-Zeilen nicht. Alte Spielstände
und gemeinsame Assets bleiben erhalten. Nicht mit älterer Engine auf die
neue Datenbank zugreifen; für Rollback die Sicherung wiederherstellen.
Siehe [Migration](MIGRATION.de.md).

## Modul einzeln installieren

Auf Engine 1.11.x den Ordner `the-dreaming/` aus
`Worldbound-The-Dreaming-v1.0.0.zip` nach `modules/` kopieren. Der neue
Ordner enthält nur Moduldefinitionen, SVG-Fallbacks und Promptvorlagen.
Dienst neu starten. The Dreaming bei neuer Profilerstellung auswählen.
Die zwölf anderen Welten funktionieren ohne das neue Modul.

## KI-Assets

Keine neue ComfyUI-Version, neuen Modellgewichte oder Pflichtgenerierung.
Der globale Bildmanager bleibt direkt am Login erreichbar und nutzt den
bestehenden Operator-Schlüssel. Wähle Compact für den Gegner-Pool, um
Varianten zu sparen. Vor Ersetzung von Assets ist weiterhin eine
ausdrückliche Bestätigung erforderlich. Kein automatischer Stilwechsel.

Wenn du die ComfyUI-Custom-Nodes bereits manuell installiert hast, kopiere
auch den aktualisierten Ordner `comfy_custom_nodes/underworld_text` in
deinen ComfyUI-`custom_nodes/`-Ordner und starte ComfyUI neu. Die
aktualisierte Textvalidierung unterstützt Traumwesen mit einem
Einzelnamen ohne erfundenen Nachnamen. Eigene Modell- und Workflowpfade
bleiben unverändert.
