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

## Worldbound 1.3.x → 1.4.0

Siehe [Update-Anleitung 1.4](UPDATE-1.4.de.md). Bestehende Module, Profile,
private Medien und geteilte Bildvarianten behalten ihre IDs. Die
Korrekturen zur Bildzusammensetzung gelten für neu angeforderte Bilder;
kein Charakter wird beim Update neu ausgewürfelt oder neu gerendert.

## Worldbound 1.4.x → 1.5.0

Siehe [Update-Anleitung 1.5](UPDATE-1.5.de.md). Der Marker
`0008_engine150` legt eine konsistente Vorab-Sicherung an, ohne einen
bestehenden Charakter oder Kampf neu zu würfeln. Fehlende Traits und
Attributspotenziale werden als neutral interpretiert; eine bewusste,
einmalige Individualisierung kann zukünftiges Wachstum und abgeleitete
Werte ändern. Neue Profile und Rekruten verwenden die Modul-Defaults.
Schiffe sind optionale, profilspezifische Expeditionseinträge; sie werden
mit den zugehörigen Medien und Crewreferenzen exportiert. Laufende
Expeditionen können bei einem frischen Progression-Restore ihre
kanonischen Zeit- und Belohnungs-Snapshots behalten. Sandbox-Merges
archivieren importierte laufende Expeditionen als abgebrochen.
Vorschau-Aufträge sind nicht Teil portabler Profile; angenommene
kanonische Bilder liegen im gemeinsamen Modulordner.

## Worldbound 1.5.x → 1.6.0

Siehe [Update-Anleitung 1.6](UPDATE-1.6.de.md). SQLite-Revision 0009 dient
der überprüfbaren Upgrade-Sicherung und schreibt keine Bestandsdaten um.
Neue Identitätsfelder, Kostüme, Awakening und Rivalitäten werden nur für
Module mit den entsprechenden Definitionen verwendet. Keine automatisch neu
generierten Bilder, keine Änderung an den bestehenden Modell- oder Workflows.

## Worldbound 1.6.x → 1.7.0

Siehe [Update 1.7](UPDATE-1.7.de.md). Marker `0010_engine170` erzeugt eine
SQLite-Vorabsicherung, ohne gespeicherte Charaktere umzuwürfeln. Optionale
Zufluchtseinträge verwenden die vorhandene Entry-Tabelle; Umweltbedingungen
sind moduldeklarativ. Ein aktiver Vorgang aus älteren Welten behält seinen
Kampfsnapshot. Neue Mechaniken werden nicht still in Altmodule eingeschaltet.
Private Bilder und gemeinsame Module-Assets bleiben erhalten.

## Worldbound 1.7.x → 1.8.0

Anatomie und Bestiarium sind optionale Modulkonfigurationen bestehender JSON-Zeilen. SQLite 0011 sichert die ältere Datenbank vor der Migration. Für vorhandene neun Welten sind keine Änderungen der gespeicherten Character-Facts notwendig. Port, globale Modelle, Workflows und erzeugte Bilder bleiben unverändert. Siehe [Update-Handbuch](UPDATE-1.8.de.md).

## Worldbound 1.8.x → 1.9.0

Optionale Evolutions-, Symbiose- und Koloniedaten nutzen das bestehende JSON-
und Entry-Modell; SQLite 0012 sichert den alten Stand und schreibt keine alten
Charakterwerte um. Vorhandene zehn Module behalten ihre Definitionen und
Modell-Workflows. Siehe [Update-Handbuch](UPDATE-1.9.de.md).

## Worldbound 1.9.x → 1.10.0

SQLite 0013 legt vor der Migration eine konsistente Sicherung an. Bestehende
Accounts, Charaktere, Medien, World-IDs und Einstellungen bleiben bestehen.
Die optionalen neuen Bindungs- und Regionaldaten sind JSON-Felder und
werden ausschließlich in Modulen mit aktivierten Systemen verwendet. Die
installationsweite Bildqueue besitzt einen getrennten Zustand; private
Profilarchive enthalten keine Operator-Zugangsdaten oder offenen Aufträge.
Siehe [Update-Handbuch](UPDATE-1.10.de.md).

## 1.10.x → 1.11.0
Die Revision `0014_engine1110` benötigt keine neue Datentabelle.
Die normale Initialisierung legt vor dem Upgrade eine konsistente
SQLite-Sicherung an. Neue Traumregeln, Identitäten und Szenario-Pfade
werden nur in Modulen aktiviert, die ihre deklarative Konfiguration
bereitstellen. Profile der zwölf bisherigen Welten behalten IDs,
Fortschritt, Bilder, Style-Einstellungen und Portrait-Pool-Modus.
Private Traumtagebuchnotizen werden nur im eigenen lokalen Profil
gespeichert und sind Teil seines portablen Backups, nicht seiner KI-Prompts.
Siehe [Update 1.11](UPDATE-1.11.de.md).

## 1.11.x → 1.12.0
Revision `0015_engine1120`: konsistente SQLite-Sicherung vor Upgrade, keine
Umschreibung bestehender JSON-Zeilen. Neue Operations-, Identitäts- und
Netzwerkzustände sind optional. Bestehende Traumtagebücher, Kompositionen,
Profile, gemeinsame Assets und sämtliche KI-Einstellungen bleiben erhalten.
Siehe [Update 1.12](UPDATE-1.12.de.md).

## 1.12.x → 1.13.0

Revision `0016_engine1130` folgt auf `0015_engine1120`. Die deklarativen
Prozess-, Ressourcen- und Karrierefunktionen verwenden vorhandene
profilgetrennte Strukturen; keine Altdaten werden umgeschrieben. Die bisherigen
14 Welten behalten ihre Moduldefinitionen. Vor dem Upgrade wird eine geprüfte
SQLite-Sicherung erzeugt. Eine vollständige manuelle Sicherung muss zusätzlich
Medien, generierte Modulassets, Konfiguration und eigene Workflows enthalten.
Siehe [Update 1.13](UPDATE-1.13.de.md). Downgrade nur über das zugehörige
vorherige Release und dessen Backup, nicht durch Herabsetzen der Revisionsnummer.

### 1.14.0 (The Pursuit of Wisdom)

Revision `0017_engine1140` folgt auf `0016_engine1130`. Die neue Welt ist optional; keine bisherigen Charakterwerte, Medien oder KI-Einstellungen werden automatisch ersetzt. Vor der Revisionsänderung sichert die Engine die SQLite-Datenbank. Siehe [Update 1.14](UPDATE-1.14.de.md).


### 1.15.0 (Embers of Resistance)

Revision `0018_engine1150` folgt auf `0017_engine1140`. Das Upgrade
sichert vor Änderung der Revisionsmarke die bestehende Datenbank; die
bisherigen Moduldateien und Workflows werden nicht ersetzt. Neue optionale
Widerstandssysteme speichern ausschließlich modul- und profilgebundene
Daten. Siehe [Update 1.15](UPDATE-1.15.de.md).


### 1.16.0 (Age of Discovery)

Die neue Revision 0019 übernimmt die vorhandenen Tabellen ohne Umschreiben
der Charaktere, Kämpfe oder Medien. Vor jeder Migration einer bestehenden
Installation legt die Engine eine konsistente SQLite-Online-Sicherung an.
Bestehende 17 Welten bleiben unverändert. Interaktive Expeditionen,
Museumssammlungen, Fundstücke und Entdeckungsjournal werden nur bei aktiver
Modulkonfiguration verwendet. Sichere insbesondere das persistente Datenvolume,
die generierten Modul-Assets sowie deine eigenen Einstellungen und Workflows.
Bei Portablereimporten sind zusätzliche Sammlungszustände profilgebunden;
stelle sie in einem neuen Profil wieder her, um Doppelabrechnung zu vermeiden.


### 1.17.0 (Please Stand By)

Revision 0020 erweitert die Revisionsmarke ohne Neuschreibung vorhandener Tabellen.
Last Broadcast nutzt neue, explizit aktivierte Inhaltsverträge; bestehende Konten behalten ihre jeweilige Modul-ID.
Vor einer Aktualisierung immer Datenvolume, eigene Workflows, .env und Modul-Assets sichern.
Der zuvor ausgelieferte Tides-of-Fortune-Kontrastpatch wird im Update mitgeführt.

### 1.18.0 (Behind the Curtain)

Revision 0021 ergänzt die Revisionsmarke ohne Neuschreibung vorhandener Tabellen.
Carnival of Shadows aktiviert neue, optionale Inhaltsverträge für die Bühne, Identität, Tourneen und Kuriositäten.
Artstyle-Regeln werden als zusätzliche Konfiguration gespeichert. Bisherige Einstellungen bleiben ohne ausdrückliche Umstellung wirksam.
Sichere weiterhin Datenvolume, Modul-Assets, eigene Konfiguration und ComfyUI-Workflows vor der Aktualisierung.

### 1.19.0 (Neon Divide)

Revision `0022_engine1190` fügt die neue Versionsmarke zu bestehenden SQLite-/PostgreSQL-Installationen hinzu. Die neue optionale Cyberware verwendet vorhandene kontobezogene Charakter- und Eintragsdaten; unveränderte Profile erhalten keine fiktiven Implantate. Bestehende Spielstände, zuvor gezogene hochrangige Charaktere, Potential, Traits, Token, Pity-Zähler, bezahlte Aufträge, Kampfsnapshots, Workflow-Dateien und Bilder werden nicht zurückgesetzt. Die neuen Rekrutierungsregeln gelten für zukünftige echte Ziehungen. Bereits ausgewürfelte Aufträge einschließlich fehlgeschlagener Aufträge behalten ihre Basis und werden beim Retry nicht erneut berechnet oder bezahlt.

Alle 20 bisherigen offiziellen `content/progression.json`-Dateien enthalten nun die neue Tabelle aus 1.19. Der verwaltete Deployment-Updater ersetzt unveränderte offizielle Dateien; bei individuell geänderten sechs-stufigen Konfigurationen mit denselben Token-IDs bewahrt er übrige Felder, übernimmt die neue Tabelle und begrenzt vorhandene Pity-Ziele. Alte und neue Dateien liegen getrennt im Backup. Bei eigenen zusätzlichen Token-IDs müssen Modulentwickler eine gültige Tabelle manuell verfassen. Vor einem manuellen Overlay eigene Dateien sichern. Siehe [Update](UPDATE-1.19.de.md) und [Rekrutierung](RECRUITMENT-119.de.md).


### 1.20.0 (Creative Freedom)

Revision `0023_engine1200` ist eine additive Versionsmarke. Bestehende Sandbox-/Progression-Profile werden nicht konvertiert. Regeln und Presets werden nur für Custom-Profile in versioniertem Profil-JSON gespeichert. Alte Charaktere, Alter, Jobs, Spielstände und Bilder bleiben unverändert. Neu generierte Bilder erhalten die Prompt-Version 1.20; vorhandene Bilder ohne Versionsfeld gelten im Filter als Legacy/Unbekannt. Keine automatische Bildgenerierung. Für ein manuelles Overlay vorher persönliche Modul-/Promptdateien und Daten sichern; der verwaltete Updater bewahrt lokal modifizierte Dateien und legt die neue offizielle Fassung in der Backup-Historie ab. Die neuen optionalen Alters-/Kontextfelder werden bei lokalen Manifest-/Generierungsdateien lediglich ergänzt. Siehe [Update](UPDATE-1.20.de.md).


### 1.21.0 (Fluid Experience)

Revision `0024_engine1210` ergänzt zwei gemessene SQLite-Indizes für zuletzt hinzugefügte Charaktere und Besitzeinträge. Keine Umschreibung von Charakteren, Ausrüstung, Moduldefinitionen oder Bildern. Neue optionale UI-Einstellungen und gespeicherte Filter sind profilbezogen. Die Sammlung kann ihre bereits vorhandenen Belege einmalig nachtragen; dies vergibt keine zusätzlichen Belohnungen. Vor Aktualisierung den Datenbestand sichern. Siehe [Update](UPDATE-1.21.de.md).
