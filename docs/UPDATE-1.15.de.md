# Worldbound RPG Engine 1.15.0 – Embers of Resistance

Dieses kumulative Update setzt auf Worldbound 1.14.x einschließlich aller
bisherigen Hotfixes auf. Embers of Resistance ist die siebzehnte eigenständige
Spielwelt. Die 16 bisherigen Module bleiben kompatibel; die neuen Mechaniken
sind optional und werden nur durch entsprechende Moduldefinitionen aktiviert.

## Bestehende Installation

1. Profile und Datenverzeichnis sichern (inklusive `.env`, Modulordner mit
   generierten Assets und eigener Workflows). SQL-Datenbank möglichst über
   die integrierte Backup-Funktion sichern.
2. Projektordner im Terminal öffnen und `docker compose down` ausführen.
   **Kein `-v` und keine Volumes löschen.**
3. `Worldbound-RPG-Engine-Update-v1.14.x-to-v1.15.0.zip` in den vorhandenen
   Projektordner entpacken; eigene modifizierte Quelldateien vorher vergleichen.
4. Nur falls `WB_ENGINE_VERSION` in `.env` gepinnt ist, auf `1.15.0` ändern.
   Alle bestehenden CUDA-, ComfyUI-, Operator- und Modell-Einstellungen behalten.
5. `docker compose up -d --build` ausführen und
   http://localhost:61984 öffnen (oder den eigenen konfigurierten Port).

Revision 0018 erstellt vor einer Änderung der SQLite-Revisionsmarke ein
konsistentes geprüftes Backup. Neue optionale Daten werden in vorhandenen
JSON-Strukturen gespeichert. Es gibt keine automatische Umschreibung von
Charakteren, Konten oder Medien. Siehe [Migration](MIGRATION.de.md).

Nach dem Start den Login der bestehenden Profile prüfen; für die neue Welt
einen separaten Account anlegen. Das eigenständige Modul-ZIP kann alternativ
in `modules/` einer kompatiblen 1.15.x-Installation installiert werden.

## Neuinstallation

Komplettpaket separat entpacken, `cp .env.example .env` (Windows entsprechend
kopieren), dann `docker compose up -d --build`. Die vorhandenen Installer
`install.sh` / `install.ps1` unterstützen Mock, externe und verwaltete
ComfyUI-Instanzen. GPU-Modellgewichte sind nicht Bestandteil der ZIPs.

## Automatische Bild-Generierung über mehrere Chargen

Die Schaltflächen für Bulk-Aufträge halten alle ausgewählten generierbaren Motive in einem persistenten Plan fest. Der serverseitige Worker startet weitere Chargen, sobald die vorherigen abgeschlossen sind. Pro Charge bleiben maximal 180 Gegnerporträts bzw. 600 Hintergründe/Icons (oder das kleinere konfigurierte Warteschlangenlimit) aktiv. Browserfenster dürfen geschlossen werden, Engine und ComfyUI müssen weiterlaufen. Auftrag, Restmenge und Fehler sind sichtbar; Pause, Fortsetzen und Abbrechen wirken auch auf noch nicht eingeplante Motive. Fehlgeschlagene Motive können separat erneut beauftragt werden.
