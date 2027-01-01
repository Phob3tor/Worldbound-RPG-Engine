# Art Direction und Bildvarianten

[Artstyle-Regelmanager (1.18)](ARTSTYLE-RULES.de.md)

Unter **Settings → Art Direction** bestimmst du mit 22 mitgelieferten und eigenen Stilen die Darstellung deiner Bilder. Ein Stilwechsel löscht oder regeneriert nichts automatisch. Vorhandene Bilder bleiben sichtbar.

Die Reihenfolge der Stilwahl lautet: einzelner Auftrag → Profil/Modul/Bildkategorie → Profil/Bildkategorie → Profil/Modul → globaler Profilstil → Modulstandard. Das Modul liefert Inhalt, Epoche, Anatomie, Ausrüstung und Schauplatz; der Stil ergänzt das visuelle Medium. Du kannst modulbezogene Prompt-Ergänzungen mit $content, $module und $category bearbeiten. Der ursprüngliche Inhalt bleibt erhalten. Die vollständigen Modul-Promptvorlagen liegen weiterhin in prompts/prompts.json. Die Vorschau zeigt Promptbestandteile, LoRA-Trigger und erkennbare Workflow-Inkompatibilitäten. Vergleiche Stile im FLUX-Testlabor am selben Motiv und Seed.

Kanonische Bilder werden weiterhin gemeinsam im Modulordner assets/generated/ gespeichert, bei neuen konfigurierten Varianten getrennt nach passender Darstellung und Workflow-/Modellparametern. Alte, nicht getaggte Bilder bleiben als Rückwärtskompatibilität verfügbar. Generierte Bilder erhalten unveränderliche IDs; frühere Varianten lassen sich im Asset-Manager wieder auswählen. Manuell hochgeladene Bilder und nichtkanonische Inhalte bleiben profilgebunden. Ein Stilwechsel oder eine Neugenerierung eines anderen Profils überschreibt deine Auswahl nicht.

## Alle Bilder neu gestalten

In **Regenerate module artwork** kannst du modulbezogene Bilder/Icons, feste Gegner und private Charakterbilder/Ausrüstung/Avatar gemeinsam neu rendern. Standardmäßig sind nur bereits vorhandene Bilder ausgewählt; fehlende Bilder kannst du zusätzlich einschließen. Manuelle Uploads werden übersprungen. Vor dem bestätigten Auftrag wird die Zahl der betroffenen Bilder geschätzt; Zeit und zusätzlicher Speicherbedarf werden nur bei vorhandenen Messwerten angegeben. Die Schätzung ist kein GPU-Benchmark.

Der Auftrag ist ein gespeicherter Plan, der begrenzte Teilmengen in die serielle Warteschlange aufnimmt; er übersteht einen normalen Neustart. Pausieren/Fortsetzen/Abbrechen bezieht sich auf wartende Aufträge. Eine laufende ComfyUI-Anfrage kann noch fertig werden, um nicht versehentlich andere Anwendungen am gemeinsamen Backend zu unterbrechen. Erfolgreich erzeugte Bilder werden nicht erneut bearbeitet. Ein Bild wird erst nach erfolgreicher Neugenerierung aktiv; die bisherige Variante bleibt erhalten. Private Charakterattribute, Ausrüstungseffekte und Spielstände bleiben gleich. Beim Import eines vollständigen Backups wird unfertige Arbeit aus Sicherheitsgründen nicht automatisch gestartet.

Alte Modulbilder liegen weiterhin im Modulordner; Profilarchive enthalten die neuen Stileinstellungen und private Bilder. Die ausgewählte Darstellung von module-cover:cover ist ein generierbares Asset im angemeldeten Bereich; die statische Modulvorschau vor der Anmeldung bleibt verfügbar.

Die ausführliche englische technische Dokumentation einschließlich API und Grenzen: [ART-DIRECTION.md](ART-DIRECTION.md). Die automatisierte Prüfung nutzte die reale Engine-API mit getrenntem Comfy-Mock, keine echte GPU-Generierung.
