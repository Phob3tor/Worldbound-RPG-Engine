# Migration und Backups

## Empfehlung: Profile portabel übertragen

1. Im bisherigen Underworld Dynasty 1.7.2 anmelden und unter Management einen vollständigen **Profilexport** als ZIP erstellen. Den alten Container und seine Daten behalten.
2. Worldbound in neuem Ordner und mit separatem Compose-Projekt starten; bei parallelem Betrieb anderen freien Host-Port setzen.
3. Neuen Account mit **Underworld Dynasty** und dem bisherigen Modus (Sandbox oder Progression) anlegen. Ein Progression-Profil muss für den Restore neu und unbenutzt sein.
4. Vollständiges Profil-ZIP importieren. Kennwort und Benutzername des Zielaccounts werden nicht aus alten ZIPs übernommen. Fortschritt, Charaktere, Bilder, Inventar und mitgeführte Einstellungen werden restauriert; laufende exportierte Kämpfe werden nur als Historie übernommen, ausstehende portable Jobs nicht unmittelbar ausgeführt.
5. ComfyUI-Verbindung prüfen. Profilexporte enthalten keine Kennwörter, Sessions oder fremden Accountdaten. Live-Generierung nach einem Import bewusst erneut aktivieren.
6. Erst nach Prüfung des neuen Profils den alten Container außer Betrieb nehmen.

Alte Underworld-ZIPs ohne Modul-ID werden ausschließlich als `underworld-dynasty` interpretiert. Ein Modern-Horror-Account kann sie nicht übernehmen. Neue ZIPs tragen Modul-ID, Modul-/Engine-Version und Abhängigkeiten; die installierte Hauptversion muss passen. Der Import prüft IDs, Checksummen, Pfade, Referenzen, Balancing-Grenzen und das Wallet. Nicht kompatible Inhalte werden abgelehnt statt in eine andere Welt gemischt. Bei vollständigen Sandbox-Profilen mit aktivem Content-Pack in ein leeres Sandbox-Profil importieren; in befüllten Profilen muss das passende Pack bereits aktiv sein.

## Alternative: vollständige bestehende Datenbank (empfohlen auf Kopie)

Die DB-Datei bleibt absichtlich `underworld.sqlite3`, damit kein bestehender Datenbestand übersehen wird. Die bisherigen Compose-Namen/Datenvolume-Namen werden beibehalten, eine neue Installation in einem anderen Ordner verwendet allerdings einen anderen Compose-Projektnamen und damit ein anderes Volume.

Vor dem Wechsel alte Installation stoppen und **vollständiges Backup erstellen** (alter Container starten, Backup erstellen, wieder stoppen):

```bash
docker compose exec game python -m ud.backup create /data/underworld-before-worldbound.zip
docker compose cp game:/data/underworld-before-worldbound.zip ./underworld-before-worldbound.zip
docker compose stop
```

Wenn die neue Installation auf das gleiche Volume zeigt (nur bei geplantem Upgrade),
ordnet Alembic beim Start alle bestehenden Accounts einmalig der Modul-ID `underworld-dynasty` zu.
Vor dem Schema-Update erstellt SQLite über sein Backup-API eine konsistente Kopie
`/data/backups/before-worldbound-*.sqlite3`. Diese enthält auch die aktuell abgeschlossenen WAL-Transaktionen.
Die DB-Trigger verhindern nachträgliche Modulwechsel. Alle ursprünglich Account-gebundenen Zeilen bleiben mit unveränderter Owner-ID verknüpft;
aktive Kämpfe behalten ihren ursprünglichen Effekt-Snapshot. Die automatische Migration bearbeitet keine Medien oder bestehenden Modell-Dateien. Die neuen Klassen- und Fraktionsvoraussetzungen für Fähigkeiten gelten für neue Lernvorgänge; bereits gelernte Underworld-Fähigkeiten bleiben in vorhandenen Spielständen nutzbar. Neue Stufen einer nun unpassenden Alt-Fähigkeit können nicht mehr gelernt werden.

Neue Installationen können alte Backups laden:
```bash
docker compose up -d --build
docker compose stop game
# Backup in den Container-Datenträger kopieren, anschließend offline restore:
docker compose run --rm -v "$(pwd):/restore:ro" game python -m ud.backup restore /restore/underworld-before-worldbound.zip --confirm-offline
docker compose up -d
```
Achtung: Restore ersetzt den Datenbestand; es wird vorher ein weiteres Backup angelegt.
Mit der alten Version erzeugte eigene Inhalte unter `content/` und `workflows/` liegen nach Restore als manuelle Kopien in `/data/restored-config/`.
Engine-Module sind ab jetzt maßgeblich; individuelle alte JSON-Änderungen an Inhalten nach einem Schema-/Referenzvergleich in das Underworld-Modul übertragen. Unveränderte mitgelieferte Legacy-Daten sind bereits im Modul enthalten. Keinen kompletten alten Modulordner unbesehen über eine neuere Modulversion kopieren.

## Komplette Worldbound-Sicherung

```bash
docker compose exec game python -m ud.backup create /data/worldbound-backup.zip
docker compose cp game:/data/worldbound-backup.zip ./worldbound-backup.zip
docker compose exec game python -m ud.backup verify /data/worldbound-backup.zip
```

Die Sicherung enthält SQLite (ohne Sessions, wartende Anfragen werden gestoppt), private Medien, Workflows und installierte Module einschließlich ihrer gemeinsamen generierten Assets. Beim Offline-Restore werden Module und Workflows zur manuellen Übernahme in die Hostordner unter `restored-config/` entpackt. Sichere diese Ordner zusätzlich direkt; sie liegen ohnehin auf deinem Host. Für einen reinen Profilexport wird die Moduldatei nicht dupliziert, gemeinsame Weltbilder installierst du separat im Modulordner.

Ein nicht installiertes/inkompatibles Modul deaktiviert den Zugriff auf dessen Spielprofile, löscht aber keine Daten; ein wieder installiertes kompatibles Modul stellt diesen Zugriff wieder her.
Downgrade auf Underworld 1.x nur durch Restore der alten Sicherung in eine separate alte Installation, niemals durch Start der alten Engine mit einer neuen Mehrmodul-Datenbank.

## Worldbound 1.0.x → 1.1.0

Alembic markiert das neue Format mit `0004_engine110`. Die vorhandenen JSON-Talent-, Item-, Profil- und Kampfzustände werden nicht umgeschrieben. Legacy-Talentbäume nutzen weiterhin ihren ursprünglichen Adapter, die bestehenden Ausrüstungsslots ihre alte Definition. Optional neue Felder werden beim Lesen ergänzt. Beim Upgrade einer vorhandenen SQLite-Datenbank legt die Engine zunächst per SQLite-Backup-API eine konsistente Kopie in `data/backups/before-worldbound-*.sqlite3` an. Bei einer Rückkehr zu 1.0.x immer den vollständigen alten Backup-Stand einschließlich der damals gültigen Modulordner wiederherstellen, nicht einen neuen Arena-Spielstand im alten Code öffnen.

## Worldbound 1.2.0

Vor dem neuen Alembic-Revisionsmarker `0005_engine120` wird wieder eine konsistente SQLite-Sicherung erstellt. Die vorhandenen JSON-Zustände bleiben bei direkter Migration unverändert. Core-ID- und Werkstattmaterial-ID-Verträge der bisherigen Welten bleiben stabil; neue Materialien ergänzen den alten Vorrat mit Nullwerten. Vorhandene Charaktere, die unter einer neuen Klasse/Völker-Regel nicht mehr rekrutierbar wären, erhalten bei einer späteren Bearbeitung/Export eine Bestandskennung. Noch nicht erlernte Fähigkeiten und neue Ausrüstungs-/Klassenwahlen verwenden aktuelle Einschränkungen.

Portable 1.2-Profile enthalten neue Fassungen, Verzauberungen, hergestellte Gegenstände und ihre Herkunft, ausstehende/abgeschlossene Aufträge und Favoriten. Aufträge können in ein frisches, leeres passendes Profil ohne erneute Abbuchung übernommen werden; beim Sandbox-Zusammenführen wird ein importierter ausstehender Auftrag nicht erneut ausgeführt. Beim portablen Import werden wie zuvor aktive Kampf-Snapshots als abgebrochen archiviert, damit Belohnungen nicht erneut eingelöst werden; die direkte SQLite-Migration setzt laufende Kämpfe dagegen fort. Vollständige Modulordner separat sichern, damit gemeinsam generierte Bilder und Beschreibungen erhalten bleiben.
