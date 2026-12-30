# Worldbound 1.2.x → 1.3.0
1. Bestehende Installation und Spielstände sichern. `docker compose stop`; das alte Docker-Volume **nicht** entfernen. Zusätzlich `modules`, `workflows` und `.env` sichern.
2. Update-Archiv über dem bestehenden Projektordner entpacken. Es enthält keine Datenbank, Modelle, eigenen LoRAs oder generierten Bilder. Bei lokal geänderten Modul-/Workflow-Definitionen zuerst die Unterschiede prüfen.
3. `docker compose up -d --build` im bisherigen Ordner starten. Bestehende ComfyUI-Installation und Profil-Einstellungen können weiterverwendet werden. Optional steht der neue Installer zur Verfügung.
4. Anmeldung und frühere Charaktere prüfen, erst danach neue Grafikvarianten erzeugen. Das neue Modul mit separatem Account nutzen.
5. Die Engine migriert die SQLite-Datenbank beim Start und erstellt vor dem Update ein konsistentes Backup. Für ein Rollback die vorherige Version und die vor dem Update gesicherten Daten **zusammen** wiederherstellen (nicht das neue Schema mit altem Code öffnen).
