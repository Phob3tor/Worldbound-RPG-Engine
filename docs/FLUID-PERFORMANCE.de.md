# Fluid Experience – Performance und Bildverwaltung

## Bestandsaufnahme (1.20 → 1.21)

| Bereich | Bestand / Engpass | Maßnahme |
|---|---|---|
| Roster | SQL-Pagination und zahlreiche Filter bereits vorhanden. Abgeleitete Sortierung (Power/Potenzial) lud alle vollständigen ORM-Objekte in den Arbeitsspeicher. | SQL-Pagination beibehalten, berechnete Filter und Sortierung stapelweise auswerten. Nur benötigte Seiten-/Sortierfenster behalten. Vollständige, aktuell berechnete Werte bleiben maßgeblich. |
| Charakterauswahl | Vollständige Karten für einfache Dropdowns; Charakterdetails erst bei Auswahl geladen. | Optionaler `view=compact`-Modus für Auswahlfelder (ID, Name, Rang, Level, Klasse, Bild-ID und Grundstatus), ohne Charakterzustand für gewöhnliche SQL-Sortierungen zu laden. Alte Antworten unverändert. |
| Inventar | API paginierte die Antwort, lud aber alle Gear- und sämtliche Character-Datensätze vorher; Suche und komplexe Sortierung berechneten alles in Python. | Eindeutige Filter, Zählung und normale Sortierung in SQLite. Namen ausschließlich als ID/Name-Projektion bzw. die tatsächlich benötigten ausgerüsteten Charaktere; Unicode-Suche, kompatible Slots sowie dynamische Ausrüstungskraft weiter mit der autoritativen Logik. Auswahl aller gefilterten Ergebnisse auf 150 begrenzt. |
| Akademie / Museum | Optionale Karteninformationen konnten je Charakter zusätzliche SQL-Abfragen erzeugen. | Mentor-Level und gebundene Artefakte pro bereits geladener Seite zusammenfassen. Kein persistenter Cache; aktuelle Daten bei jeder Abfrage. |
| Sammlung | Loot-Historie paginiert, jedoch vollständiges Lesen & erneutes Backfill auch bei weiteren Seiten; Katalogkarten vollständig im DOM. | SQL-Pagination und Projektion der aktuellen Gear-IDs. Idempotenter Legacy-Backfill einmal pro Owner und Prozess (max. 1.024 Merker, nur Status). Synchronisations-Hook erfasst aktuelle Transaktionen; Import führt weiterhin expliziten Backfill aus. Keine gecachten Profilantworten. Katalog 48 Karten/Seite, Loot 24/Seite. Übersicht aggregiert projizierte Typ-/Set-/Bildfelder und Fähigkeits-/Fraktionsdaten statt vollständiger Zustände. |
| Bilder | Bereits JPEG-Kompression, echte 320px-Thumbnails und Lazy Load vorhanden; Ausrüstungs-Slots pollten jeweils die vollständigen Gear-Daten; defekte Bilder sowie fehlende Shared-Thumbnails waren nicht robust. | Originale erhalten. Fehlende abgeleitete Shared-Thumbnails lokal aus vorhandener Bilddatei erstellen, ohne Originale/Sidecars zu überschreiben. Authentifizierte ETags, 304 bei unveränderten Bildern, No-Sniff. Gefundene defekte Bilder ergeben einen 404 und stabilen UI-Fallback. |
| Ausrüstungsbilder | Viele einzelne Status-/Metadaten-Requests für belegte Slots. | Ein Owner-gebundener Batch für sichtbare Slot-Bildreferenzen (max. 100 IDs), Zusammenfassen parallel montierter Komponenten, keine Hintergrund-Tab-Abfragen. Nur Bildreferenzen, nicht der gesamte Gegenstandsdatensatz. |
| Asset-Karte | Bereits zentrale gemeinsame Zuordnung sowie Browser-Caching. | Hintergrund-Tab beim Polling überspringen, bei Sichtbarkeit aktualisieren; vorhandene 5s Sichtbarkeits-Abfrage beibehalten, damit generierte Assets wie gewohnt sichtbar werden. |

Die bestehende Komprimierungsqualität, hochauflösende Dossieransicht, Medien-IDs,
manuelle Bilddateien und Berechtigungen bleiben unverändert. Neue Sidecars sind
reine Anzeigeableitungen. Kein automatischer Neu-Render und keine Qualitäts-
Herabsetzung vorhandener Vollbilder. Browser dürfen Bytes speichern, müssen aber
die Besitzer-/Modulberechtigung bei Wiederverwendung einer privaten URL prüfen.
ETags unterscheiden Besitzer, Modul, Dateivariante und Dateizeitstempel; der
Server prüft Eigentum **vor** einer 304-Antwort. Die interne begrenzte
Dateiverifikations-Memo enthält ausschließlich Dateistat-Identitäten, keine
Profilobjekte.

Komplexe Filter und dynamische Kampf-/Ausrüstungswerte werden bewusst nicht
durch veraltete berechnete DB-Spalten ersetzt. Die Sortierung über eine sehr
große Sammlung muss weiterhin jeden passenden Charakter bzw. Gegenstand
authentisch bewerten; die Optimierung reduziert hierbei vor allem den
Speicherbedarf. Gewöhnliche SQL-Such-/Filterpfade profitieren deutlich
stärker. Der bestehende Profil-Modus und alle Spielregeln bleiben unberührt.

## API-Kompatibilität

- `GET /api/characters`: unverändert, optional `view=compact`.
- `GET /api/gear`: unverändert, optional `compatible_character=<id>` und
  `select_all=true`, letzteres ergänzt `selection_ids` (max. 150) und
  `selection_truncated`.
- `GET /api/gear/media?ids=id1,id2`: ausschließlich eigene Gear-Bildreferenzen.
- `GET /api/collection/loot`: unveränderte Filter, Sortierung, Quellenliste
  und aktuelle Besitzinformation.
- `GET /api/media/<id>?thumb=true`: gleiche stabile Medien-ID/URL, bedingter
  GET nach Authentifizierung; 404 bei nicht zugänglicher oder defekter Datei.

## Reproduzierbare lokale Vergleichsmessung

`PYTHONPATH=backend .venv/bin/python tests/fluid_list_benchmark.py`
verwendet 2.500 synthetische Figuren und 12.000 Ausrüstungsgegenstände in einer
isolierten SQLite-Datenbank. Drei Wiederholungen pro Route; Median der
Endpunktfunktionen inklusive SQL, ORM und Darstellung sowie Arbeitsspeicher-
Spitze per Python-`tracemalloc`. Dieses Instrument erhöht CPU-Laufzeiten;
Werte sind keine absoluten Angaben für Patrick's Rechner oder uninstrumentierte
HTTP-Latenzen. Der ergänzende unabhängige HTTP-/Chromium-Lasttest ist
separat dokumentiert. Keine ComfyUI-/GPU- oder Docker-Messung hier.

Die neuen automatisierten Prüfungen vergleichen gefilterte Seiten,
Sortierungen, volle und kompakte Antworten, kompatible Ausrüstung, Besitzer-
Isolation, ETag/304, unveränderte Originale beim Thumbnail-Nachbau, defekte
Dateien und lebende Sammlungsmutationen. Dazu gehören die bestehenden
Werkstatt-, Member-Picker-, Sammlungs- und Asset-Preview-Regressionen.

| Endpunkt | Timing vor → nach (Median, ms) | Python-Spitze vor → nach (MiB) |
|---|---:|---:|
| Gear, neueste 48 | 6.553,7 → 3.383,8 | 110,64 → 0,79 |
| Gear, gefilterte Rangliste | 9.351,4 → 4.306,5 | 110,64 → 0,68 |
| Roster, neueste 48 | 2.308,6 → 2.778,2 | 0,93 → 0,94 |
| Roster, Power-Sortierung | 19.137,9 → 39.375,6 | 32,49 → 4,30 |

Die gemessenen Datensatzanzahlen blieben bei allen vier Fällen gleich.
Das Inventar benötigt bei diesen Standardfenstern deutlich weniger
Python-Arbeitsspeicher (über 99 % weniger in dieser synthetischen Messung),
obwohl SQL jetzt mehrere kleine gezielte Abfragen statt weniger riesiger
ORM-Abfragen verwendet. Für die Power-Sortierung war der gemessene
Speicherbedarf ebenfalls deutlich geringer, aber die zweite **instrumentierte
Laufzeit war höher**. Da parallel viele Release-Prüfungen liefen, ist dies
keine kontrollierte CPU-Zeitstudie; ein Geschwindigkeitsgewinn für diese
Sortierung wird nicht behauptet. Die vollständige Vergleichsdatei ist
`docs/fluid-list-benchmark.json`.

Verifikation: 17 bestehende gezielte Backend-Regressionen, 3 neue Tests der
Listen-/Medienpfade sowie 22 Tests von Akademie, Museum und Carnival-Modul
bestanden.

Zusätzliche echte HTTP-Prüfung: Thumbnail liefert 200, identischer authentifizierter
ETag liefert 304, ein fremdes Profil erhält trotz identischem ETag 404.
Kompakter Roster und Besitzerfilter des Gear-Medienbatches wurden am tatsächlichen
FastAPI-Einstieg geprüft. Chromium mit 51 Figuren bestätigte die 48er-Seite,
Lazy-Thumbnails, Platzhalter nach einem absichtlich beschädigten Thumbnail,
Vollbild erst im Dossier sowie genau einen gruppierten Slot-Medienrequest für
zwei ausgerüstete Gegenstände. Sammlungsansicht blieb auf maximal 48 Karten;
keine externen Anfragen und keine JavaScript-Fehler.
