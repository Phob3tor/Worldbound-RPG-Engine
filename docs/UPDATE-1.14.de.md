# Worldbound RPG Engine 1.14.0 – The Pursuit of Wisdom

Dieses kumulative Update setzt auf Worldbound 1.13.x einschließlich aller
bisherigen Hotfixes auf. The Grand Debate ist die sechzehnte eigenständige
Spielwelt. Die 15 bisherigen Module bleiben kompatibel; die neuen Mechaniken
sind optional und werden nur durch entsprechende Moduldefinitionen aktiviert.

## Bestehende Installation

1. Profile und Datenverzeichnis sichern (inklusive `.env`, Modulordner mit
   generierten Assets und eigener Workflows). SQL-Datenbank möglichst über
   die integrierte Backup-Funktion sichern.
2. Projektordner im Terminal öffnen und `docker compose down` ausführen.
   **Kein `-v` und keine Volumes löschen.**
3. `Worldbound-RPG-Engine-Update-v1.13.x-to-v1.14.0.zip` in den vorhandenen
   Projektordner entpacken; eigene modifizierte Quelldateien vorher vergleichen.
4. Nur falls `WB_ENGINE_VERSION` in `.env` gepinnt ist, auf `1.14.0` ändern.
   Alle bestehenden CUDA-, ComfyUI-, Operator- und Modell-Einstellungen behalten.
5. `docker compose up -d --build` ausführen und
   http://localhost:61984 öffnen (oder den eigenen konfigurierten Port).

Revision 0017 erstellt vor einer Änderung der SQLite-Revisionsmarke ein
konsistentes geprüftes Backup. Neue optionale Daten werden in vorhandenen
JSON-Strukturen gespeichert. Es gibt keine automatische Umschreibung von
Charakteren, Konten oder Medien. Siehe [Migration](MIGRATION.de.md).

Nach dem Start den Login der bestehenden Profile prüfen; für die neue Welt
einen separaten Account anlegen. Das eigenständige Modul-ZIP kann alternativ
in `modules/` einer kompatiblen 1.14.x-Installation installiert werden.

## Neuinstallation

Komplettpaket separat entpacken, `cp .env.example .env` (Windows entsprechend
kopieren), dann `docker compose up -d --build`. Die vorhandenen Installer
`install.sh` / `install.ps1` unterstützen Mock, externe und verwaltete
ComfyUI-Instanzen. GPU-Modellgewichte sind nicht Bestandteil der ZIPs.
