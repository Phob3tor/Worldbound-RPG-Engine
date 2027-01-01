# Worldbound 1.6.x → 1.7.0 – Ashes of Humanity

1. `docker compose stop` und Datenbank, private Medien, den gesamten `modules/`-Ordner einschließlich erzeugter Assets, `.env` und eigene Workflows sichern. Nicht das Volume löschen.
2. `Worldbound-RPG-Engine-Update-v1.6.x-to-v1.7.0.zip` über den **bestehenden** Projektordner entpacken; bei lokal angepassten Definitionen die Änderungen vergleichen. Das Update enthält nur neue und geänderte Dateien.
3. Falls `.env` `WB_ENGINE_VERSION=1.6.0` enthält, auf `1.7.0` setzen und `docker compose up -d --build` ausführen. Modelle, Workflows und Port 61984 (falls unverändert) bleiben erhalten.
4. Konten behalten ihre Welt. Erstelle ein neues Konto für Ashes of Humanity. Nur Module mit entsprechenden optionalen Daten verwenden Umweltgefahren oder Zufluchtsverwaltung.
5. SQLite-Revision 0010 schreibt bestehende Charakter-, Kampf- und Medienzeilen nicht um. Vor dem Versionswechsel wird ein konsistentes SQLite-Backup angelegt; ein Rollback benötigt die vorherige App-Version **und** die gesicherte Datenbank sowie vorherige Definitionen. Kein `docker compose down -v`.

Das Einzelmodul `Worldbound-Ashes-of-Humanity-v1.0.0.zip` enthält den Modulordner `ashes-of-humanity/`. Engine 1.7.x vorausgesetzt, in `modules/` kopieren und den Dienst neu starten. Die übrigen Modularchive enthalten keine privaten oder gemeinsam generierten Bilder. Die Engine generiert beim Upgrade nicht automatisch neue Assets.
