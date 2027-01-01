# Worldbound 1.15.x → 1.16.0 – Age of Discovery

1. Sichere dein Datenvolume, Modulordner (insbesondere `assets/generated`), deine `.env` und eigenen ComfyUI-Workflows. Bei installierten eigenen Moduländerungen prüfe die Änderungen vor dem Überlagern.
2. Stoppe den Container im bisherigen Projektordner mit `docker compose down` (niemals `-v`).
3. Entpacke das Update-ZIP in den bestehenden Projektordner. Die 17 ausgelieferten bisherigen Moduldefinitionen sowie bestehende ComfyUI-Workflows wurden nicht geändert. Generierte Bilder und private Spielstände sind nicht im ZIP enthalten.
4. Falls `WB_ENGINE_VERSION` in deiner lokalen `.env` gesetzt ist, ändere es auf `1.16.0`. Starte mit `docker compose up -d --build`.
5. Prüfe `http://localhost:61984`. Die neue Welt ist über „Create profile“ verfügbar; die bestehenden Konten bleiben ihren bisherigen Spielwelten zugeordnet.

Die Engine legt vor Revision 0019 ein konsistentes SQLite-Backup an.
Neue Reisen und Sammlungen sind rein optionale Datenverträge. Reale Modellinferenz
ist weiterhin mit deiner vorhandenen ComfyUI-Installation vorgesehen.
Eine Rückstufung erfolgt mit der vorherigen Sicherung und Version, nicht mit
einer automatischen destruktiven Datenbankmigration.

## Globale Bildverwaltung

Ab 1.16.0 ist Global Image Management standardmäßig direkt vor dem Login ohne Operator-Schlüssel freigegeben. Ein vorhandener Schlüssel allein sperrt die Verwaltung nicht mehr. Optionaler Schutz: `WB_ART_REQUIRE_OPERATOR_KEY=true` mit einem starken Schlüssel; nur vertrauenswürdige Personen sollten Zugriff auf eine offene Installation haben. Die privaten Spielprofile und ihre Bilder bleiben getrennt.
