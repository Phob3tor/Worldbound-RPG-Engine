# Worldbound 1.16.x → 1.17.0 – Please Stand By

1. Sichere das vorhandene Datenvolume, die Modulordner (insbesondere `assets/generated` und eigene Änderungen), die `.env` und eigenen ComfyUI-Workflows.
2. Stoppe den Container im bisherigen Projektordner mit `docker compose down` (niemals `-v`).
3. Entpacke das Update-ZIP direkt in den bestehenden Projektordner. Der bereits ausgelieferte Lesbarkeits-Hotfix für Tides of Fortune ist enthalten; bei einer eigenen Theme-Datei prüfe den Konflikt vor dem Überschreiben. Keine anderen alten Moduldefinitionen sollen ersetzt werden. Das Update enthält keine generierten Bilder, privaten Spielstände, Geheimnisse oder Modelle.
4. Falls `WB_ENGINE_VERSION` in deiner lokalen `.env` gesetzt ist, ändere es auf `1.17.0`. Starte mit `docker compose up -d --build`.
5. Öffne `http://localhost:61984`. Last Broadcast steht beim Erstellen eines neuen Profils zur Auswahl; deine bisherigen Konten bleiben ihren jeweiligen Welten zugeordnet.

Revision 0020 ist eine neue, nicht-destruktive SQLite-Revisionsmarke. Die Engine erstellt vor dem Update einer vorhandenen Datenbank eine konsistente Sicherung. Bestehende Daten, Medien, ComfyUI-Konfiguration und Einstellungen werden nicht automatisch neu aufgebaut. Eine Rückstufung erfolgt mit der vorherigen Sicherung und Version.

## Verwaltete Installation und eigene Modulkonfiguration

Bei einer Installation mit dem Worldbound-Installer empfiehlt sich der verwaltete Update-Befehl. **Wichtig:** Für den ersten Wechsel von 1.16.x muss vor dem Aufruf die neue `deployment/manage.py` aus dem Update-ZIP in den bisherigen Projektordner übernommen werden (vorher die alte Datei sichern). Andernfalls läuft noch der ältere Updater. Danach `./update.sh --release /pfad/zum/Update.zip` bzw. unter Windows `./update.ps1 --release C:/Pfad/Update.zip`. Der neue Release enthält Prüfsummen der ausgelieferten 1.16.0-Moduldateien. Der verwaltete Updater unterscheidet offizielle Originaldateien und lokal abgeänderte Dateien: Originale erhalten notwendige Updates; eigene Dateien bleiben aktiv, die neue offizielle Variante wird unter `backups/preserved-config/` zur manuellen Prüfung abgelegt. Auch eigene Workflows bleiben erhalten. Bei manueller ZIP-Überlagerung gelten die vorher genannten Sicherungs- und Konflikthinweise.

## Global Image Management

Die globale Bildverwaltung vor dem Login bleibt standardmäßig frei zugänglich. Ein optionaler Schutz ist weiterhin mit `WB_ART_REQUIRE_OPERATOR_KEY=true` und einem geeigneten Schlüssel möglich. Bei offenem Zugriff sollte der Server nur im vertrauenswürdigen lokalen Netz erreichbar sein.

## Neue Welt

Last Broadcast ist ein vollständig fiktives analoges Fernsehuniversum. Die visuellen Vorgaben berücksichtigen unterschiedliche Produktionsformen (z. B. Cel-Animation, praktische Effekte, Puppen und analoge Studiophotographie). Einzelne Bilder werden mit der bestehenden ComfyUI-Integration erstellt; es gibt keine echten Sendungen, Werbeeinblendungen oder Musikgenerierung.
