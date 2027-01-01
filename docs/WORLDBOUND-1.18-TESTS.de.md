# Worldbound RPG Engine 1.18.0 – Testbericht

## Umfang und Prüfprinzip

Behind the Curtain führt mit Carnival of Shadows das 20. Modul ein. Die
globale Artstyle-Verwaltung ist eine gemeinsame, optionale Engine-Erweiterung.
Die unveränderte Auslieferung der 19 vorherigen Module ist eine eigenständige
Release-Bedingung. Datenmigrationen, Produktionstests, Simulationen,
Prompt-Tests und Browserprüfungen werden getrennt berichtet. Alte Tests werden
nicht als neue Kampf- oder Vorstellungssimulationen gezählt.

## Modulbestand und direkte Validierung

- 30 Klassen, 540 Fähigkeiten, 14 Existenzformen, 84 Unterarten und 168 auswählbare visuelle Erscheinungsformen.
- 12 Ensembles, 84 individuelle Traits; 7 Kampfressourcen, 42 Statuseffekte.
- 50 Missionen in 10 Kapiteln, 166 entworfene Gegner, 16 Bossbegegnungen,
  8 Raids, 16 Einrichtungen und 164 katalogisierte Ausrüstungsgegenstände.
- 12 Tourneeziele mit 108 Ereignissen, neun Aufführungsarten mit neun
  Phasen und sieben getrennten Bewertungsdimensionen.
- 23 Sammlungskategorien einschließlich zehn Maskenkategorien, zwölf
  sonstigen Kuriositätenkategorien und Programmheften.
- 33 Szenen plus Vorschaugrafik und Logo: 35 originale SVG-Fallbacks.
- Kompakte Bildpools und modulweit wiederverwendbare JPEG-Assets sind weiterhin getrennt von persönlichen Bildern.

Die Inhaltsvalidierung der 20 registrierten Module und drei gezielte
Carnival-Katalog-, Form- und Asset-Tests waren erfolgreich. Alle 84 visuellen
Unterarten wurden über den tatsächlichen Charakter- und Promptpfad geprüft.
Der wiederverwendbare Gegnerpool umfasst im Modul 312 detaillierte bzw. 156
kompakte Ziele (hinzu kommen individuelle Kampagnengegner und Bossbilder).

## Simulationen der Grand Performances und Tourneen

1.000 tatsächliche simulierte Vorstellungen (9.000 Entscheidungen):
921 vollständig erfolgreiche, 79 eingeschränkte Ergebnisse; alle 81
Ereignisvorlagen, neun Aufführungsarten und acht Publikumsprofile wurden
erreicht. 100 serialisierte Zustände wurden deterministisch nachgerechnet.
Die sieben Bewertungsdimensionen bewegten sich zwischen 22 und 100,
der Gesamtscore zwischen 39 und 85 (Mittelwert 62,08).

300 zusätzliche Tourneeverläufe (2.700 tatsächliche Entscheidungen):
274 vollständig erfolgreiche, 26 eingeschränkte Ergebnisse, alle 108
Ereignisvorlagen und 12 Städte erreicht, 30 deterministische Replays.
Kein blockierter Ablauf. Die Simulationen verwendeten tatsächlich generierte
legale Profile und die regulären Zustandsübergänge.
Details: [Maschinenlesbarer Simulationsbericht](carnival-performance-simulations.json).

## Grenzen der Testumgebung

Echte Inferenz von FLUX und dem lokalen LLM auf Patricks RTX 4090 ist in
dieser Umgebung nicht verfügbar. ComfyUI-Mock-Tests prüfen die vollständige
HTTP-Schnittstelle, Workflow-Graphen, Promptaufbereitung, Dateiverarbeitung,
Fehlschläge, Wiederholungen und persistente Speicherung; die visuellen
Resultate echter Modellinferenz und VRAM-Auslastung sind damit nicht
bewiesen. Docker-Start auf dem Nutzerrechner ist separat zu prüfen.

## Gezielte Funktionsprüfungen

- Identität: 4 automatisierte Tests bestanden. Repräsentation aller 14
  Spezies, 84 Varianten, 30 Klassen und 12 Ensembles, 84 Trait-Vektoren,
  kulturelle Namenspools, Gewichtung des biologischen Alters, Materialzustand
  nichtbiologischer Formen, portable Validierung.
- Kampf: 9 gezielte Tests bestanden, darunter Applaus-Ziel ohne HP-Änderung,
  Publikumseinflüsse, Suspense-/Stage-Presence-Grenzen, begrenzte
  maskengebundene Aktivfähigkeiten und reproduzierbare Zustandsserialisierung.
- Aufführungen: 5 Carnival-Tests und 6 bisherige Last-Broadcast-Tests bestanden; zusätzliche isolierte HTTP-Tests
  bestanden. Die API hat tatsächlich unabhängige Tourneen/Aufführungen,
  gegenseitige Besetzungsreservierungen, sieben Bewertungen, Programmhefte
  mit tatsächlichen Ergebnissen, Maskenkompatibilität, Fluchunterdrückung,
  Profilisolation, JPEG-/Lore-Mock und portable Remappings durchlaufen.
- Maskenslot: tatsächlicher HTTP-/Servicepfad für generierte und
  katalogisierte Gegenstände, Vergleich, Preset-Vorschau, Auto-Ausrüstung
  und Bindung/Entbindung überprüft; Doppelbelegung abgewiesen.
- Regelmanager: 4 neue Resolver-, Katalog- und Workflowtests und 14 bestehende
  Art Direction-/Global-Art-/Last-Broadcast-Tests bestanden. Separater
  HTTP-Mock bestätigt Benutzerregeln, Uniformmodus, Vorschau, negative
  Prompts und LoRA-/Workflowauflösung, installationsweite Testbilder
  (JPEG speichern/verwerfen), Profilgrenzen sowie gezielte Regeneration
  nach bestätigter exakter Schätzung mit Erhalt des alten Bildes.
  Siehe [Artstyle-Regelmanager](ARTSTYLE-RULES.de.md).
- Welt: 7 Haupttests sowie gesonderte Boss- und Maskentests bestanden.
  166 entworfene Gegner, 16 Boss-/Begleiter-Paare und 168 gezielte
  Ausrüstungsziehungen über echte Konstruktoren. Alle 26 HP-freien Missionen
  und fünf Applaus-Missionen mit Rang-1-Teams, 40 Turmebenen und ein
  vollständiger dreistufiger Raid mit korrekter Auszahlung geprüft.
  Regionale Aufgaben, Einrichtungszuweisung, wiederholte Quittung und
  Freischaltung der nächsten Stadt über HTTP durchgeführt.
  Siehe [Weltmechaniken](CARNIVAL-WORLD.de.md).
- Zusätzlicher tatsächlicher ComfyUI-HTTP-Mock: Gegnerzielzahl 494 → 338
  nach Umschaltung auf kompakte Pools. Modulvorschau, Logo, Marionettenportrait,
  Spiegelhalle, Masken- und Ensembleicon als JPEG gespeichert und von zweitem
  Profil abgerufen. Rekrutierung durch vollständigen Text-/Bild-Mock, privates
  Portrait für fremdes Profil verweigert, bewusst erzeugter Fehler mit Erhalt
  des bisherigen Bildes und anschließender erfolgreicher Wiederholung.

## Zusätzliche Kampf- und Browsertests

- Alle 540 Fähigkeiten wurden separat durch den echten Engine-Pfad geprüft
  (480 aktive ausgeführt, 60 passive instanziiert). 29 unterschiedliche
  Bühnenzustände wurden zusätzlich über fortlaufende Kämpfe gestresst:
  8.207 Aktionen, 145 Bühnenwechsel, 477 Regelstarts, 522 Publikumsreaktionen,
  261 begrenzte Zusatzaktionen, 1.263 Transformationen, 455 kopierte Aktionen
  und 58 zeitlich begrenzte Beschwörungen. Details:
  [Fähigkeitsproben](carnival-ability-probes.json),
  [Bühnen-Stresstest](carnival-stage-stress.json),
  [Kampfmechaniken](CARNIVAL-COMBAT.de.md).
- Chromium: tatsächlicher Kampf mit wechselnder Bühne und Publikumszustand,
  zwei Teamressourcen, charakterbezogenen Anzeigen und Mobilansicht (390px).
  Grand Performances: Besetzung, Technikpersonal, gespeicherte Vorlage,
  neun Phasen mit Reload/Fortsetzung, sieben Bewertungsanzeigen, echtes
  Programmheft im Cabinet, unabhängiger Tourneestart; Mobilansicht (390px),
  keine JavaScript-Fehler. Artstyle-Verwaltung: dynamische Modul- und
  Speziesauswahl, Voranmeldung, Speicherung der Regeln, Vorschau, Testbild
  speichern/verwerfen, getrennte Profileinstellungen, Mobilansicht (430px),
  keine externen Requests oder Seitenfehler.
- TypeScript-Prüfung und vollständiger Vite-Produktionsbuild erfolgreich;
  die nicht blockierende Vite-Warnung zu einem großen JavaScript-Bundle ist
  dokumentiert.

## Rückwärtskompatibilität und Paketierung

- 1.426 Modulquelldateien der 19 vorherigen Welten und alle 16 bisherigen
  Workflowdateien sind byteidentisch mit dem veröffentlichten 1.17.0-Paket.
  Alle 99 bisherigen eingebauten Stile sind unverändert; 13 neue Stile
  wurden ergänzt.
- Vergleich der tatsächlich installierten 1.17.0- und 1.18.0-Backends:
  114 ältere Profilzustände samt Werten und Charakter-/Biografieprompts,
  57 tatsächliche Kämpfe und 95 alte Prompt-/Negativprompt-/Stil-/LoRA-/
  Workflow-Kontexte exakt gleich.
- Unabhängig geprüft: das Update-Overlay rekonstruiert das vollständige
  Archiv exakt. Der verwaltete Installations- und Updatepfad erhält
  geänderte Themes, eigene Workflows, globale Art-Einstellungen, .env,
  private Datenbank und Bilder, geteilte Bilder und Modelldateien.
- Ausführlicher [Regressionstestbericht](carnival-regression-results.md).

## 10.000 reguläre Kampfsimulationen

Der abschließende Lauf nutzte den eingefrorenen Carnival-Katalog und den
regulären Engine-Kampfpfad mit tatsächlich erzeugten, legalen Charakteren.
10.000 Kämpfe wurden vollständig abgeschlossen (687.070 ausgeführte
Fähigkeiten, 540 Charakterprofile, sechs Stufen, Teamgrößen eins bis fünf
und unterschiedliche Kombinationen aus Spezies, Unterstützung und Angriff).
5.286 Siege für Team A, 4.669 für Team B, 45 Unentschieden am Rundenlimit
(0,45 %), mittlere Dauer 21,40 Runden. 56.270 Bühnenwechsel,
230.850 Publikumsreaktionen, 3.795 Beschwörungen, 2.588 Transformationen,
5.549 Mimic-Ereignisse und 3.886 Zusatzaktionen.
Der Lauf zeigt auch erwartbare Rollenunterschiede: im gemischten Stichproben-
design gewinnen offensive Rollen häufiger als reine Unterstützer. Ergebnisse
sind kein Nachweis perfekten Gleichgewichts; die spätere Qualitätsphase
sollte Klassen- und Team-Synergien gezielt nachkalibrieren.
[Maschinenlesbarer Kampfbericht](carnival-balance.json).

## Finale Theme-Prüfung

Der finale Produktionsbuild wurde mit einem tatsächlichen registrierten
Carnival-Konto in Chromium geprüft, einschließlich Vertragsseite, Grand
Performances, Grand Tours, Cabinet und Settings. Die sichtbaren Texte dieser
Ansichten unterschritten den Kontrastgrenzwert im Test nicht. Der zunächst
festgestellte schmale Settings-Überlauf wurde korrigiert und die finale
Prüfung der schmalen Darstellung bestanden.

## Altmodul-Regression und echte Upgrade-Daten

Die vollständige vorherige Testsammlung (157 Testdateien, 775 Fälle)
wurde mit den 19 ausgelieferten Altmodulkatalogen auf einem eingefrorenen
frühen 1.18-Backend geprüft: 774 bestanden unmittelbar. Ein historischer
Chroniktest verwendete eine unvollständige, fest codierte Liste opt-in
fähiger Module und scheiterte deshalb bereits unverändert auf dem
ausgelieferten 1.17-Backend bei Last Broadcast. Die Testlogik wurde auf
die tatsächlichen Moduldeklarationen umgestellt, nicht die Spielmechanik;
der korrigierte Test bestand auf dem finalen, aus dem Archiv installierten
1.18-Backend mit allen 20 Modulen.

Auf dem echten Update-Archiv wurden alle 19 synthetischen 1.17-Spielstände
einschließlich laufender Begegnungen, aktiver und abgeschlossener
modulspezifischer Mechaniken, Ausrüstung, gespeicherter Stile, eigener
Workflows, LoRAs, Galerie und geteilten Bildern migriert und als portable
Profile importiert. SQLite-Integrität und Revisionsbackup wurden bestätigt.
Zusätzlich zu den 95 älteren Graph-Kontexten stimmten 38 direkt nach
Migration aus gespeicherten Account- und Installationseinstellungen
erzeugte Prompt-/Negativprompt-/Stil-ID-/Workflow-Graphkonfigurationen
exakt mit 1.17 überein. Kein bestehender generierter Bildinhalt, keine
Jobanzahl und keine individuelle Workflowdatei wurde dabei verändert.

Der 10.000-Kämpfe-Lauf stimmt mit dem finalen Mechanikkatalog überein:
Nach dem Start waren lediglich vier übersetzbare Rangbezeichnungen
umbenannt worden. Rücksetzen dieser reinen Anzeige-Labels im Speicher
rekonstruiert exakt den aufgezeichneten Katalog- und Datei-Hash.

Alle 19 migrierten Referenzprofile wurden zusätzlich per Chromium auf
einem integrierten 1.18-Zwischenstand einzeln angemeldet. Roster, alte
Portraits, Dossiers, jeweiliges Theme und neue Artstyle-Verwaltung
funktionierten. Ein zusätzliches 390px-Tides-Layout zeigte keinen
Horizontalüberlauf. Keine Seitenfehler, keine externen Requests; bloßes
Aufrufen der neuen Verwaltung veränderte keine Bildbytes und erzeugte
keine Aufträge. Auf dem finalen archivierten Backend mit allen 20 Modulen
bestanden zusätzlich alle 56 gezielt wiederholten Alt-Artstyle-, Bulk-,
Kompaktpool-, Identitäts- und Last-Broadcast-Bildtests.
Weitere 92 fokussierte Alt-Gameplay-Tests bestanden auf demselben
finalen archivierten Backend (148/148 gezielte Wiederholungen in 22 Dateien
insgesamt: 92 Gameplay, 56 Art). Alle 775 historischen Fälle sind damit
nach der ausschließlich testseitigen Chronik-Korrektur erfolgreich
aufgelöst. Die ausführliche Dokumentation unterscheidet den eingefrorenen
frühen Vollsuite-Stand und die tatsächlichen finalen Archivprüfungen.
