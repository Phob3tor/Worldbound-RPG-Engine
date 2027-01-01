# Worldbound 1.7.x → 1.8.0 – Call of the Wild

1. `docker compose stop` und Datenbank, private Medien, den gesamten `modules/`-Ordner einschließlich erzeugter Assets, `.env` und eigene Workflows sichern. Datenvolumes nicht löschen.
2. `Worldbound-RPG-Engine-Update-v1.7.x-to-v1.8.0.zip` über den **bestehenden** Projektordner entpacken; lokal angepasste Definitionen vergleichen. Das Update enthält nur neue und geänderte Dateien.
3. Falls `.env` `WB_ENGINE_VERSION=1.7.0` enthält, auf `1.8.0` setzen und `docker compose up -d --build` ausführen. Modelle, Workflows und Port 61984 bleiben unverändert, sofern lokal nicht überschrieben.
4. Konten behalten ihre Welt. Erstelle ein neues Konto für Wild Dominion. Anatomie, Bestiarium und Lebensräume sind optional pro Modul.
5. SQLite-Revision 0011 schreibt bestehende Charakter-, Kampf- und Medienzeilen nicht um. Vor dem Versionswechsel wird ein konsistentes SQLite-Backup angelegt; ein Rollback benötigt die vorherige App-Version **und** die gesicherte Datenbank sowie vorherige Definitionen. Kein `docker compose down -v`.

Das Einzelmodul `Worldbound-Wild-Dominion-v1.0.0.zip` enthält `wild-dominion/`. Engine 1.8.x vorausgesetzt, in `modules/` kopieren und den Dienst neu starten. Die übrigen Modularchive enthalten keine privaten oder gemeinsam generierten Bilder. Die Engine generiert beim Upgrade nicht automatisch neue Assets.

Die GitHub-Repository-Beschreibung (unter 100 Zeichen):

`Modular self-hosted RPG engine with 10 worlds, local AI art, tactical combat and creature anatomy.`
