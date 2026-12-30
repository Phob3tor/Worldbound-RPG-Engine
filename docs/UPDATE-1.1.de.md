# Update von Worldbound RPG Engine 1.0.x auf 1.1.0

Dieses Overlay gehört in den **bereits vorhandenen Worldbound-Projektordner**,
in dem `docker-compose.yml` liegt. Eine Neuinstallation verwendet stattdessen
das vollständige Archiv. Die bestehende Portnummer und ComfyUI-Konfiguration
bleiben bestehen.

1. In der alten App über Settings/Backups die gewünschten Profile exportieren.
   Wartende KI-Jobs abschließen oder anhalten. Den vollständigen Projektordner
   einschließlich selbst angepasster Module, Workflows und Shared Assets sichern.
   Ein vollständiges Datenbank-/Volume-Backup ist zusätzlich empfehlenswert.
2. Im alten Projektordner `docker compose stop` ausführen.
3. Das Update-ZIP dort entpacken und die vorhandenen Programmdateien ersetzen.
   **Nicht** den Ordner `modules`, `assets/generated`, das Docker-Volume oder die
   Benutzerdatei `.env` löschen. Eigene Anpassungen an gelieferten Dateien
   zuvor sichern; bei Bedarf anhand des Backups zusammenführen. Neue
   Drittmodule, die nicht Teil des Overlays sind, bleiben bestehen.
4. `docker compose up -d --build` ausführen.
5. Die bisherigen Accounts funktionieren weiterhin in ihrer bisherigen Welt.
   Für Arena of Empires bei der Registrierung ein neues Profil mit diesem
   Modul wählen (Sandbox oder Progression).

Bei der ersten Datenbanköffnung erstellt die Engine vor Alembic-Migration
`0004_engine110` eine konsistente SQLite-Backup-Datei im Daten-Volume.
Für einen Rollback nicht mit 1.0 auf neue 1.1-Spielstände zugreifen, sondern
Programmdateien und den alten Datensicherungsstand wiederherstellen.
Das Update führt keinen Import fremder Spielstände durch und löscht keine
generierten Bilder.

Siehe [Migration](MIGRATION.de.md) und [Installation](INSTALLATION.de.md).
