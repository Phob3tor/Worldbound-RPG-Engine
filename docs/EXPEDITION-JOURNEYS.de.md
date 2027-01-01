# Globale Expeditionen – optionale Engine-Erweiterung (1.16)

Interaktive Expeditionen sind von den herkömmlichen zeitgesteuerten Feldaufträgen getrennt. Das Modul Great Expedition liefert 12 fiktive Regionalabenteuer, einen schematischen Kartenbildschirm, 9 Etappen und 126 eigenständige Ereignisvorlagen. Kein LLM entscheidet über Regeln, Erfolg, Rätselantworten oder Belohnungen. Die Darstellung verwendet reale Regionsnamen ausschließlich als erzählerischen Rahmen; Orte, Phänomene, Kreaturen und Entdeckungen sind erfunden. Dokumentation, digitale Exponate und Repliken ersetzen die Aneignung realer Kulturgüter.

## Modder-Vertrag

Optionale Datei `content/expedition_journeys.json`. Ohne Datei oder mit `{"enabled":false}` werden weder Navigation, Regeln noch API für dieses Modul angeboten. Keine Anpassung älterer Module nötig.

- `resources`: 2–12 Objekte mit eindeutiger ID, Name und Obergrenze (1–20).
- `stages`: 2–12 geordnete Etappen mit ID und Name.
- `regions`: 1–60 Regionen mit eindeutiger ID, Name, Beschreibung, vorhandener Szenen-ID, Kartenkoordinaten als abstrakte Prozentwerte 0–100, Umwelt, bis zu fünf rein spielbezogenen Bedingungen, Fortschrittsziel 1 bis Etappenanzahl ×4, Voraussetzungen, empfohlenen Vorräten, optionalen gültigen Anpassungsmerkmalen/-spezies und Belohnungen (PP, TP, XP jeweils max. 500). Abhängigkeiten müssen azyklisch sein.
- `events`: bis zu 600 eindeutige Vorlagen, jede mit Etappen-ID, Regionsliste (leer = global), Gewicht 1–20, Name, Beschreibung und 2–6 Optionen. Jede Region muss pro Etappe mindestens ein erreichbares Ereignis haben.
- Entscheidungen: `cost` (0–5 pro Ressource), `chance` (5–100), optionale `requires_classes`, `classes`, `traits` gegen bestehende Moduldaten; `success` und `failure` definieren begrenzte Fortschritts-, Erkenntnis-, Ermüdungs- und Ressourcenänderungen. Eine garantiert verfügbare, kostenlose, klassenunabhängige Option mit Chance 100 ist verpflichtend; sie verhindert Ressourcen-Sackgassen, garantiert aber keinen Expeditionserfolg. Entdeckungseinträge besitzen einen zugelassenen Typ und ein begrenztes Label.
- Optionales `puzzle`: Frage, Hinweis, passende Klassen; genau eine korrekte Antwort unter mindestens zwei Antwortoptionen. Antwortkennzeichen werden nicht an den Client übertragen. Die Beispielrätsel verwenden rein erfundene alternierende geometrische Folgen, keine historischen Übersetzungen.
- `vehicle_environment`: fahrzeugspezifische Umweltlisten; Fahrzeugtypen müssen in den vorhandenen Moduldefinitionen liegen. Fahrzeugwerte sind abstrakte Spielboni, keine technischen Spezifikationen.
- Begrenzungen: Basisbudget 4–60, je Gruppenmitglied 0–5 zusätzlich, höchstens fünf Mitglieder, drei gleichzeitig aktive Expeditionen, 20 Vorbereitungsvorlagen, 500 Gesamtberichte. Great Expedition nutzt 12 Vorlagen, 500 Berichte und max. 80 Gesamtbudget. Regionsvoraussetzungen werden erst bei erfolgreicher Abrechnung freigeschaltet.

Die Engine speichert einen serverseitig gewählten Seed, eingefrorene Gruppendaten, Ressourcen, Route und bisherige Entscheidungen. Professionen, Merkmale, Ausrüstung, Stufen/Ränge, Fahrzeug und Umwelt können Chancen und Kapazität begrenzen bzw. verbessern. Alle Werte bleiben beschränkt und die Etappen werden vorwärts durchlaufen: keine unendliche Schleife. Eine unzureichend vorbereitete Expedition kann scheitern, ohne den Charakter oder die vorhandene Sammlung zu verlieren.

## API und Speicherung

`GET /api/journeys` liefert die Regionskarte, Freigaben, laufende Expeditionen, Vorgaben und Berichte. `POST /api/journeys/prepare` berechnet die Empfehlung; `POST /api/journeys` startet eine Reise mit validierten eigenen Gruppenmitgliedern. Für Regionen mit vorherigem Erfolg kann `auto:true` gewählt werden, dann wird die vollständige Route einmalig serverseitig durchlaufen. `POST /api/journeys/{id}/choose` nimmt nur eine zulässige Options-ID und die aktuelle Revisionsnummer entgegen, nicht Ressourcenänderungen oder Ergebnisse. `POST /api/journeys/{id}/cancel` beendet ohne Preis. Weitere Routen: Details, Vorbereitungsvorgaben und freiwilliges Bereinigen der Berichte.

Owner-scoped Entry-Einträge sichern aktive und abgeschlossene Reisen. Eine aktive Zuordnung blockiert zusätzliche Verwendung der beteiligten Charaktere/Fahrzeuge. Abrechnung unter denselben Sperren wie Kampf und Ausrüstung verhindert doppelte Preise und Doppelnutzung. Wiederholte Anfragen für die bereits abgeschlossene Reise lesen nur den vorhandenen Beleg. Museum/Chronik verwenden stabile Ereignis-IDs; volles Museum blockiert den Abschluss nicht. Statt eines zusätzlichen Exponats dokumentiert das Reisetagebuch den Kapazitätshinweis.

Die maximale Berichtskapazität zählt aktive UND terminale Einträge. Neue Reisen können bei vollem Archiv erst nach explizitem Bereinigen gestartet werden. Bereinigung bewahrt aktive Reisen, jeweils die erste erfolgreiche Regionalreise und die 100 jüngsten terminalen Berichte; Museum, Entdeckungstagebuch und persönliche Chronik werden nicht gelöscht. Die angezeigten Versuchsstatistiken berücksichtigen die verbleibenden Berichte.

Portable Profile exportieren aktive und abgeschlossene Reisen samt Vorbereitungsvorgaben. Beim Import in ein frisches passendes Profil werden IDs von Figuren, Fahrzeugen, Vorlagen und Museumsbelegen remapped, Seed/Etappen/Entscheidungen deterministisch geprüft, fremde aktive Zuordnungen oder nicht autorisierte Referenzen abgewiesen. Ein erneuter Import in ein bereits bespieltes Profil wird nicht für das Duplizieren von Belohnungen genutzt.

## Prüfungen

- `PYTHONPATH=backend .venv/bin/python -m pytest -q tests/test_expedition_journeys.py`: neun gezielte Tests, inklusive Ausfallsicherheit, Ressourcengrenzen, symbolischen Rätseln, Fahrzeug-/Klassenbonus, Reproduzierbarkeit und Berichtserhalt.
- `PYTHONPATH=backend .venv/bin/python tests/great_expedition_simulations.py`: 1.000 automatisierte Durchläufe mit 60 tatsächlich zulässigen Figurenvarianten; 9.000 Entscheidungen, 898 Erfolge / 102 begrenzte Fehlschläge (91 bewusst ohne Vorräte), 100 exakte serialisierte Replays, alle 126 Ereignisse und 1.000 Rätsel. Kein Deadlock, kein negativer Vorrat, max. Fortschritt 36, max. Ermüdung 5. Vollständiger Simulationsbericht: `docs/great-expedition-journey-simulations.json`.
- `bash tests/run_great_journeys_http.sh`: echte HTTP-API mit isolierter SQLite-Datenbank. Freischaltung, einmalige Abrechnung, Museumseintrag, Mitgliedersperre, veraltete Revision, Isolation, tatsächlicher Export/Import mit aktiver und abgeschlossener Reise sowie Vorlage inklusive umgeschriebenem Exponat und fortsetzbarem Schritt.
- Weltkarte, Texte und lokale Bilder nutzen das bestehende Frontend. Keine echten LLM-/GPU-Generierungen für diese Regelprüfungen notwendig.

Lokalisierung: sämtliche Ereignistitel, Gebietsseiten, Optionen, Rätselhinweise und -fragen sind Englisch, Deutsch, Spanisch, Französisch und Italienisch hinterlegt. Die 126 vollständigen individuellen Ereignisbeschreibungen liegen Englisch und Deutsch vor; Spanisch, Französisch, Italienisch verwenden dafür die englische Textfassung. Fiktive Kartenmarker sind keine realen archäologischen Koordinaten.
