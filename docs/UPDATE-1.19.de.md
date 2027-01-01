# Worldbound 1.18.x → 1.19.0 – Neon Divide

1. Sichere das Datenvolume, die Modulordner (insbesondere `assets/generated`), deine `.env` und eigenen ComfyUI-Workflows sowie LoRAs.
2. Stoppe den bisherigen Dienst mit `docker compose down` (niemals `-v`).
3. Entpacke die Update-ZIP über das bestehende Projekt. Bei einer Neuinstallation genügt die vollständige Engine-ZIP.
4. Falls `WB_ENGINE_VERSION` in deiner lokalen `.env` fest eingetragen ist, ändere sie auf `1.19.0`.
5. Starte mit `docker compose up -d --build` und öffne http://localhost:61984.

Alle bestehenden 20 Module behalten ihre Modul-ID und eigenen Ordner. Das neue Modul **Neon Divide** ist unabhängig von Altprofilen.
Der neue Artstyle-Regelmanager steht installationsweit im Global Image Management und profilbezogen in den Einstellungen zur Verfügung. Beim Speichern von Regeln werden keine vorhandenen Bilder verändert. Nutze zunächst die Prompt-Vorschau, dann bei Bedarf die Testgenerierung oder die gezielte Neugenerierung.
Unterschiedliche Profileinstellungen sollten gemeinsame Modulbilder nicht unbeabsichtigt ersetzen. Die persönliche Art Direction und die Regeln für gemeinsame Assets werden separat verwaltet.

Die Engine führt beim Start eine neue Revisionsmarke ein. Alte Daten werden nicht pauschal umgeschrieben oder gelöscht. Für den Umzug auf ein anderes System gibt es weiterhin den Profil-Export. Siehe auch [Migration](MIGRATION.de.md).

Die Rekrutierungstabellen der zwanzig bisherigen offiziellen Module werden absichtlich aktualisiert. Bereits rekrutierte Charaktere aller Seltenheiten bleiben erhalten; bereits bezahlte Aufträge behalten ihre ursprüngliche Auslosung, auch bei Wiederholung nach einem Fehler. Eigene progression.json-Dateien vor einem manuellen Overlay sichern und die neuen Tabellen gezielt übernehmen; der verwaltete Updater übernimmt bei unveränderten Token-IDs nur die neuen Rekrutierungsdaten und legalen Pity-Zielränge und bewahrt sonstige Anpassungen.
