# Worldbound 1.5.x → 1.6.0 – Ascendant: Age of Superhumans

1. **Sichern:** `docker compose stop`; bestehendes Docker-Volume nicht löschen. Datenbank, private Medien, den gesamten `modules/`-Ordner einschließlich `assets/generated/`, eigene Workflows und `.env` sichern.
2. **Overlay:** `Worldbound-RPG-Engine-Update-v1.5.x-to-v1.6.0.zip` über den bestehenden Projektordner entpacken. Es enthält nur geänderte und neue Release-Dateien. Lokal angepasste Moduldefinitionen vor dem Überschreiben vergleichen.
3. **Starten:** Falls in `.env` `WB_ENGINE_VERSION=1.5.0` gesetzt ist, aktualisiere ihn auf `1.6.0`. Dann `docker compose up -d --build` im bisherigen Projektordner. Port (`61984`, sofern nicht geändert), lokale Modelle und API-Workflows bleiben unverändert.
4. **Prüfen:** Bestehende Konten öffnen, Ausrüstung, gespeicherte Einstellungen, Bilder, Traits, Potenzial und offene Kämpfe kontrollieren. Bei neuen Konten Ascendant auswählen. Alte Konten bleiben an ihre Welt gebunden.
5. **Neue Systeme:** Nur Module mit den entsprechenden optionalen Daten aktivieren Identität, Kostümvarianten, Awakening, Rivalitäten, Krisen und kombinierte Kräfte. Charaktere anderer Module erhalten nicht ungefragt neue Eigenschaften.
6. **Bilder:** Das Update löst keine Generierung aus. Neue Kostümvarianten werden privat gespeichert und können ausdrücklich als Hauptportrait aktiviert werden. Die Modulbilder (Gegner, Szenen, Icons) bleiben gemeinsam nutzbar.

Die Alembic-Revision 0009 schreibt vorhandene Charakter-, Kampf- und Medienzeilen nicht um. Sie sorgt dafür, dass die Engine vor dem Upgrade einen konsistenten SQLite-Sicherungsstand anlegt. Bei Rollback die vorherige App-Version **zusammen mit** der vorher gesicherten Datenbank und den Moduldefinitionen wiederherstellen. Kein `docker compose down -v`. Siehe [Migration](MIGRATION.de.md).

## Einzelnes Modul

`Worldbound-Ascendant-v1.0.0.zip` enthält den Modulordner `ascendant/`. Nach Installation von Engine 1.6.x in `modules/` kopieren. Die App erkennt ihn beim Neustart anhand der Manifest-Datei. Das Paket der aktualisierten Altmodule enthält den Stand der sieben bisherigen Moduldefinitionen, aber keine privaten oder gemeinsam generierten Bilder.
