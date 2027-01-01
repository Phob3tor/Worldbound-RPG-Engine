# Fluid Experience – Performance- und Funktionsbericht 1.21.0

Ausgangspunkt ist das tatsächlich ausgelieferte 1.20-Komplettpaket, nicht eine hypothetische ältere Fassung. Keine neue Welt, keine Balanceänderungen, keine neuen Modelle. Alle 21 Moduldefinitionen für Spiellogik, Alter, Prompts und Rekrutierung bleiben bytegleich. Vier vorhandene Themes erhielten ausschließlich kleine Kontrastkorrekturen.

## Bestandsaufnahme und Ergebnis

| Funktion | Vorheriger Zustand | Durchgeführte Änderung | Ergebnis |
|---|---|---|---|
| 1–2. Audit/Messung | Funktionen teilweise bereits vollständig | vorhandene Systeme verglichen, isolierte synthetische DBs und Referenztests | gezielte Erweiterungen, keine parallele Engine |
| 3. Bilder | Thumbnails, JPEGs und Laziness vorhanden; defekte Varianten/Cache begrenzt robust | bedarfsgerechte Originale, Fallbacks, autorisierte ETags/304, Thumbnail-Reparatur | Originale unverändert; defekte Bilder auf Testseite abgefangen |
| 4. SQL | Indexe vorhanden, Sortierung nach jüngsten Einträgen mit temporärer Sortiertabelle | zwei gezielte zusammengesetzte Indexe; gebündelte optionale Kartendaten | tatsächliche Query-Pläne ohne temporären Sortierschritt |
| 5. API | Roster paginiert, Gear-View materialisierte die gesamte Sammlung | SQL-Filter/Sortierung/Seiten, kompakte Auswahl, begrenzte exakte Berechnung, Loot-Projektion | gemessener Speicherbedarf bei normalen Gear-Seiten deutlich geringer |
| 6. Frontend | Listen unterschiedlich begrenzt, Mehrfachrequests möglich | 48er Fenster, bedarfsgerechte Medien, identische laufende GETs zusammengeführt | keine unbeschränkte Bildgalerie; keine veralteten gespeicherten API-Antworten |
| 7. Warteschlangen | durable 600er-Läufe, Wiederaufnahme/ETA bereits vorhanden | Einzeljobs seitenweise ansehen, sichere Retry-/Cancel-Pfade, Netzwerkpause und bekannte Prompt-IDs | vorhandene Reservierungen und abgeschlossene Arbeit behalten |
| 8–9. Auto-Equip | optionaler Algorithmus vorhanden | zwölf Strategien, Kompatibilität, gesperrte/favorisierte Items, standardmäßig keine Entnahme anderer Figuren | Vorschlag freiwillig, kein unbemerkter Equip-Wechsel |
| 10–11. Vorschau/Vergleich | Stats und Sets bereits vorhanden | direkte und vollständige Vorher-/Nachher-Anzeige, tatsächliche Stat-Neuberechnung, begrenzte Kandidatensuche | keine behauptete globale mathematische Optimalität; atomar anwenden |
| 12. Inventar | Filter/Batch vorhanden | seitenweises Auswählen, gesamte gefilterte Auswahl bis 150, explizite Vorschau, geschützte Items | serverseitig kontrollierte Stapelaktionen |
| 13. Gespeicherte Filter | Filter nicht komplett profilübergreifend speicherbar | profilgebundene benannte Filter, Roster/Team/Inventar | speichern, laden, umbenennen, löschen und exportieren |
| 14. Teamverwaltung | bestehende Presets | Favoriten, Kopieren, Beschreibung, Zustand und echte Teamauswahl | bestehende Teams bleiben nutzbar |
| 15. Synergie | vorhandene Kampfboni | echte Regeln, tatsächliche permanente Power und situative Effekte getrennt | keine erfundene Siegwahrscheinlichkeit |
| 16. Rewards | autoritative einzelne Claim-Endpunkte | Belohnungszentrale bündelt Ansprüche, Einzel-/Mehrfachabholung | bereits ausgezahlte Belohnung nicht erneut abholbar |
| 17. Persönliche Statistik | Lebenszeitwerte teilweise vorhanden | gespeicherte Kämpfe, Abdeckung, Fähigkeiten, Partner und Ergebnisse | unbekannte alte Metriken ausdrücklich nicht erfasst |
| 18. Darstellungsoptionen | uneinheitliche Ansichten | Profilpräferenzen für Roster/Inventory, Sidebar, Effekte, Log und Berichte | individuell ohne Spielregeländerung |
| 19. Navigation | lange flache Liste | Gruppen, einklappbar, Symbolmodus, letzte zugängliche Seite | profilbezogen und mobil nutzbar |
| 20. Suche | separate Bereichsfilter | globale profil-/modulgebundene Treffer mit Direktnavigation | kurze begrenzte Resultate, keine fremden Daten |
| 21. Dashboard | vorhandene HQ-Statistikansicht | an-/abwählbare verschiebbare Widgets, Detailstatistik bleibt | tatsächliche Bestände und Aktivitäten |
| 22. Kampfansicht | Auto-Tempo und Effekte vorhanden | separate visuelle Animation, Vollbild, Log, Berichtsdichte und Statusanzeige | keine Veränderung von Kampfregeln/Autoplay-Rewards |
| 23–24. Layout/Lesbarkeit | responsive Basis, einzelne geringe Kontraste | gemeinsame responsive Komponenten, vier minimale Theme-Anpassungen | 21 Farbrollen-Audits; nicht vollständige WCAG-Zertifizierung |
| 25–26. Diagnose/Bericht | Generation & Verbindung dezentral | global und profilbezogen, redigierter Export, API-/Speicher-/Queue-Werte | fehlende Messwerte als unbekannt, keine Geheimnisse |
| 27–28. Speicher/Reinigung | gemeinsame und private Assets vorhanden | Kategorisierung, Kapazität, konservative temp-Datei-Vorschau, verifizierte Bestätigung | keine automatische Löschung, keine Bilder/DB/Backups im Löschumfang |
| 29–30. Fehler/Logs | vorhandene Fehlermeldungen, verstreut | klare DB-/Datei-/Validierungsfehler, begrenzte technische Ereignisse, Logrotation | keine Rohprompts, Passwörter oder Zugriffsdaten im Bericht |
| 31–33. Tests | 1.20 Referenz | synthetische Lastprofile, fokussierte HTTP-Tests, Migration/Chromium | Messungen und Grenzen in Einzelberichten |
| 34. Auslieferung | bisherige Full-/Update-Struktur | vollständiges Paket, Overlay, vier Theme-Dateien, Modulvorlage/Doku/Deployment | keine produktiven Daten, keine externe Veröffentlichung |

## Gemessene Resultate

- 10.000 Charaktere / 50.000 Gegenstände, direkte warme SQL-Abfrage der jüngsten 48 IDs: Roster **30,23 → 0,06 ms**, Inventar **101,77 → 0,06 ms**; die IDs sind gleich. Das ist nur SQL, keine vollständige Seitenladezeit. Reproduzierbar mit `tests/fluid_index_bench.py` und `docs/fluid-index-evidence.json`.
- 2.500 Charaktere / 12.000 Items, instrumentierte Endpunktmessung (Median aus drei Durchläufen): Inventar zuletzt hinzugefügt **6.554 → 3.384 ms**, Python-Spitzenallokation **110,64 → 0,79 MiB**; gefiltert **9.351 → 4.307 ms**, **110,64 → 0,68 MiB**. Roster Standard war in dieser verrauschten Messung nicht schneller (2.309 → 2.778 ms); Power-Sortierung ebenfalls langsamer (19.138 → 39.376 ms), jedoch mit deutlich weniger Heap (32,49 → 4,30 MiB). Das ist ausdrücklich keine Garantie für reale UI-Zeiten.
- Authentifizierte 304-Antworten mit Besitzerprüfung, beschädigte Thumbnails werden aus unveränderten Originalen repariert; defekte Originale fallen im UI auf Platzhalter zurück.
- Ein breiter Profilbestand braucht für exakte Power-/Synergie-Werte weiterhin tatsächliche Berechnungen. Es wurde bewusst kein veralteter Power-Cache eingeführt. Große dauerhafte globale KI-Pläne behalten ihre vollständigen atomaren Checkpoints; eine Journal-Migration wurde nicht riskiert.

## Vertiefende Berichte

- [Performance / Bildverwaltung](FLUID-PERFORMANCE.de.md)
- [Ausrüstung](FLUID-EQUIPMENT.de.md)
- [Komfortfunktionen](FLUID-QOL.de.md)
- [Navigation / Darstellung](FLUID-INTERFACE.de.md)
- [Technische Diagnose](FLUID-DIAGNOSTICS.de.md)
- [Unabhängige Regression und Stresstest](FLUID-REGRESSION.de.md)

Keine Messung mit Patricks echten 4090-Modellen, kein echter Docker-Start in dieser isolierten Entwicklungsumgebung. Die künstlichen Testbilder und die ComfyUI-Mocks prüfen Transport, Bildverwaltung und Zustandsübergänge, nicht Qualität oder Geschwindigkeit echter KI-Berechnungen. GitHub-Veröffentlichung erfolgt getrennt nach Nutzertest.

### Statistik-Endpunkt (separater Direktaufruf)

Gleiche synthetische DB, pro Größe jeweils ein Durchlauf. Sämtliche zurückgegebenen Statistikobjekte bei 50, 500, 5.000 und 10.000 Figuren wurden exakt verglichen. `docs/fluid-statistics-benchmark.json` enthält Laufzeit, gesamte Prozess-RSS-Spitze und Ergebnis-Hashes; `tests/fluid_statistics_bench.py` reproduziert die Messung. Der Prozess umfasst auch Modul-/Python-Initialisierung, nicht nur den Statistikaufruf. Die RAM-Einsparung bei großen Sammlungen ist das Hauptziel, nicht garantierte schnellere Berechnungen.

| Figuren | Dauer 1.20 → 1.21 | Prozess-RSS-Spitze 1.20 → 1.21 (MiB) | Inhalt |
|---:|---:|---:|---|
| 50 | 0,14 → 0,05 s | 296,3 → 296,2 | exakt |
| 500 | 0,84 → 1,02 s | 305,1 → 300,8 | exakt |
| 5.000 | 15,92 → 16,11 s | 374,7 → 299,6 | exakt |
| 10.000 | 19,07 → 29,37 s | 454,4 → 301,1 | exakt |

Der große Statistikaufruf reduzierte die gemessene Prozessspitze um etwa 153 MiB, benötigte hier jedoch länger. Ein Geschwindigkeitsgewinn wird ausdrücklich nicht behauptet. Die konkurrierende CI-Last schwankte während der Messung.

Ein zusätzlicher direkter, kontrollierter Test der Stapelvorschau mit 100 konkreten Gegenständen ergab **202 → 3 SQL-Anweisungen** bei identischem vollständigem Ergebnis (`tests/fluid_batch_query_probe.py`). Vier bestehende Batch-/Schutztests bestanden erneut. Die unabhängige erste Gesamtmessung wurde noch vor dieser letzten N+1-Korrektur gestartet; deren Batch-Werte dürfen nicht als Finalmessung der neuen Abfrage interpretiert werden.

### Build und fokussierte Prüfungen

- Finaler `npm run build`: TypeScript ohne Fehler und Vite-Produktionsbundle erfolgreich; der bestehende große Anwendungs-Chunk bleibt ein möglicher Ansatzpunkt für späteres Code-Splitting. Die Warnung betrifft die Bundlegröße und ist kein Build-Fehler.
- 29 gezielte Backend-Regressionen für Core/Deployment, Custom Game und Custom Combat bestanden; zusätzlich getrennte Fachtests für Inventar/Auto-Equip aller 21 Welten, Medien/ETag, Loot-Galerie, UI-Präferenzen, Diagnose, Besitzerisolation, gespeicherte Filter, Teams, Rewards und Profilexport. Die Einzelberichte nennen ihre jeweiligen Prüfungen; überlappende Wiederholungsläufe sind nicht als unabhängige Gesamt-Testzahl summiert.
- `tests/fluid_api_client.mjs`: laufende identische GET-Anfragen werden pro Konto zusammengeführt; Schreibzugriffe und Profilwechsel trennen die Epochen. Keine persistente Antwortcache-Übernahme.
- Modulvorlage `lantern-frontier` unter 1.21 erfolgreich als eigenes Modul geladen.
- Preview-Overlay unabhängig geprüft: tatsächliche 1.20-Referenz vollständig rekonstruierbar, nur vier Theme-Dateien in den 21 Modulordnern geändert. Drei verwaltete Testupdates bewahrten angepasste Moduldateien, DB, `.env`, private und gemeinsame Medien sowie Workflows und Modellcache bytegleich. Die vollständige Migrationsprüfung der separaten Legacy-Profile wird im Regressionsbericht aufgeführt.

- Finaler Produktions-Chromium: 15 Layoutprüfungen in Underworld Dynasty, Tides of Fortune und Modern Horror (2560, 1366, 900, 560 und 390 px), alle ohne horizontale Seitenüberbreite. Suche, Navigation und gespeicherte Präferenzen verifiziert. Equipment-Browser prüfte vor/nach expliziter Übernahme, abgewählte Slots, Schutz gesperrter Items, tatsächliche Sortierung/Kompatibilität und Vergleich; 480px ohne Überlauf. Keine JS-Seitenfehler. Diagnose und QoL wurden jeweils in eigenen tatsächlichen Browser-Flows geprüft.
- Tatsächlich angewandtes, verwaltetes 1.20→1.21-Update auf isolierter Kopie: **21/21** in 1.20 angelegte Modulprofile migriert, einschließlich **21/21** portable Profil-Roundtrips, früherer Kampagnensiege, bestehender Teams, Beziehungen, Ausrüstung, Laufzeitdaten, Bilder, Custom-Game-/Progression-Rekrutierungen, Pity und Einstellungen. 42 echte profil-/modulgebundene Prompt-/LoRA-/Workflow-Graphen identisch; SQLite-Schema 0023→0024 und Integrität erfolgreich überprüft. Keine realen Spielstände verwendet.
- Unabhängiger HTTP-Lasttest: 25.000 Items erste Seite 26,57→2,79 s (Median 3); 50.000 Items 28,87→1,40 s (alter Einzelwert, neuer Median 3; konkurrierende CI-Last). Bei 50.000 Items Suche 16,69→2,17 s. Identische IDs und Trefferzahl. Prozess-RSS-Höchststand 938,5→372,8 MiB im synthetischen Test. Die DB wächst durch die zusätzlichen Indizes um 7,9 MB (4,2 %). Exakte Power-Sortierung bei 10.000 Charakteren 47,2 s im aktuellen Test; kein vergleichbarer früherer 10k-Power-Wert. Unabhängiger alter Browser-Lauf für Zeiten abgebrochen, daher keine behauptete Verbesserung in Browser-Millisekunden. Details und sämtliche Messpunkte: [Regression](FLUID-REGRESSION.de.md), `docs/fluid-benchmark-results.json`.
- Abschließender Vergleich identischer Seeds und Figuren aus der tatsächlich ausgelieferten 1.20-Referenz: **126** eingefrorene Charakter-Statistikzustände, **63** tatsächlich vollständig absolvierte Kämpfe, **105** nicht-textuelle Graph-/LoRA-/Stil-Kontexte und **113** bisherige Builtins unverändert; **0 von 126** gleich gesäten Promptbeispielen absichtlich verändert. Alle 21 individuellen Artstyle- und Alters-/Identitätszustände erhalten. Carnival-Sonderzustände einschließlich gebundener Fluchmaske, laufender Vorstellung, abgeschlossener Tour sowie Programmarchiv/Preset erfolgreich migriert und exportiert. Diese gezielte Regression ersetzt bewusst ein erneutes millionenfaches Balancing.
