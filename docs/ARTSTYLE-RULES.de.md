# Worldbound – Bildstil-Regelverwaltung (Engine 1.18)

Die Regelverwaltung steht in den Profil-Einstellungen und vor der Anmeldung
in der globalen Bildverwaltung zur Verfügung. Sie liest alle verfügbaren
Module und deren Fraktionen/Zugehörigkeiten, Spezies, Unterarten, Gestalten
und Klassen aus den installierten Moduldaten. Es gibt keine fest codierte
Modulliste. Die bisherigen Bildstil- und FLUX-Einstellungen bleiben erhalten.

## Betriebsmodus

- **Bestehende bisherige Einstellungen:** Die unveränderte bisherige
  Bildstilauflösung ohne neue Regeln. Bestehende Profile bleiben in diesem
  Modus, bis eine neue Auswahl gespeichert wird.
- **Modulstandardwerte:** Modul- und gestaltabhängige Standardstile (inklusive
  Last Broadcasts ursprünglicher Medien und Carnival of Shadows' viktorianischem
  Standard). Einzelne Charakterstil-Ausnahmen sind möglich.
- **Globaler Stil mit Ausnahmen:** Globaler Benutzerstandard, zusätzliche
  Modul-/Fraktions-/Spezies-/Gestalt-/Klassen-/Kategoriefilter. Eine Regel
  mit Stil „Modulstandard“ behält die ursprüngliche Darstellung des betreffenden
  Moduls, z. B. Last Broadcast, während Modern Horror Ölgemälde erhält.
- **Einheitlicher globaler Stil:** Der ausgewählte Stil gilt für alle im
  Geltungsbereich ausgewählten Module und Bildkategorien, auch wenn lokale
  oder individuelle Stilregeln existieren. Nicht ausgewählte Kategorien bzw.
  Module behalten ihre Modulstandards. Eine leere Auswahl umfasst alle.
- **Installationsregeln übernehmen:** Ein Profil kann den installationsweiten
  Stil ausdrücklich für seine zukünftigen Aufträge übernehmen. Persönliche
  Einstellungen bleiben gespeichert und sind wieder nutzbar, wenn der
  Modus gewechselt wird.

## Deterministische Rangfolge

Ein expliziter Stil in einem einzelnen Test-/Generierungsauftrag wird bewusst
berücksichtigt. Im einheitlichen Modus gilt der globale Stil in seinem
Geltungsbereich. Ansonsten wird die erste passende Ebene in folgender
Reihenfolge ausgewählt:

1. Charakterbezogener Stil.
2. Kombinierte Motivfilter (mindestens zwei von Spezies, Unterart, Gestalt,
   Fraktion, Klasse).
3. Spezies-, Unterart- oder Gestaltfilter.
4. Fraktions-/Zugehörigkeitsfilter.
5. Klassenfilter.
6. Modulfilter, danach einzelner Bildkategoriefilter.
7. Bisherige kompatible modul-/kategoriebezogene Benutzereinstellungen.
8. Globaler Benutzerstandard im Ausnahmen-Modus, dann eingebauter Modulstandard.

Bei Gleichrang haben mehr kombinierte Motivfilter, ein genauerer Modul-/
Kategoriefilter, eine höhere numerische Priorität (-1000 bis 1000), danach die
lexikografisch kleinere stabile Regel-ID Vorrang. Deaktivierte Regeln werden
ignoriert. Regel-ID und Name sind verschieden. Die Wahl des Stils verändert
keine Spielwerte oder Identitätsfelder. Bei geänderten Regeln behalten bereits
angenommene Generierungsjobs ihre auftragsbezogene Einstellungskopie.

## Presets

Eigene Presets lassen sich hinzufügen, bearbeiten, als JSON exportieren und
importieren. Positive Stilbeschreibung ist Pflicht. Beschreibung, negativer
Prompt, akzeptierte Modelldateinamen, installiertes Workflow-Profil,
Bildabmessungen, Steps, Sampler, Scheduler, CFG/FLUX Guidance und LoRA-Kette
sind optional. Nicht gesetzte Parameter erben die bisherigen Werte. Eine
explizit leere LoRA-Kette deaktiviert die geerbte Kette für dieses Preset;
„LoRA-Kette des Profils übernehmen“ lässt sie unangetastet. Presets können
relative Modelldateinamen und installierte Workflow-IDs enthalten, aber keine
fremden Hostpfade, Zugangsdaten oder ausführbaren Skripte. Ein negativer
Prompt bzw. spezieller Samplingparameter funktioniert nur mit einem
Workflow, der ihn tatsächlich unterstützt. Nicht kompatible Modelle,
unbekannte Workflowprofile und unpassende Knotenkonfigurationen führen bei
der Vorschau/Generierung zu einer Fehlermeldung statt einem stillen Ersatz.

## Anatomie und Medium

Die Motivbeschreibung bleibt Grundlage des Bildes; die neue Regel wählt
lediglich dessen Darstellung. Strukturierte Portraits erhalten die
kanonische Spezies/Unterart/Gestalt, Kleidung, sichtbare Materialien und
Kontext. Für natürliche Tiere/Mikroformen sowie Last Broadcast und Carnival
of Shadows werden widersprüchliche typische Vermenschlichungsformulierungen
in Stilzusätzen gefiltert und eine ausdrückliche anatomische Priorität
angefügt. Ein fotorealistisches Bild darf z. B. eine Marionette wie einen
fotografierten Holzgegenstand darstellen; sie soll kein Mensch werden.
Eine freie textliche Bildanweisung kann nicht mathematisch garantieren,
dass ein beliebiges externes KI-Modell jede Form korrekt abbildet. Darum
die genaue Vorschau und einen einzelnen Test verwenden; falsche Modelle
oder ungeeignete LoRAs gegebenenfalls ändern.

## Vorschau und Bildtest

Die Vorschau verwendet die gleiche Prompt-, Regel-, LoRA- und Workflowauflösung
wie die eigentliche Bildgenerierung. Sie zeigt den angewendeten Stil, die
verantwortliche Regel, Workflow, aktive LoRA-Gewichte, zusammengesetzten
positiven Prompt und optionalen negativen Prompt. Beispielmotive aus jedem
installierten Modul benötigen keine Rekrutierung. Angemeldete Spieler
können eigene Charaktere auswählen und deren individuellen Stil speichern.
Ein Testauftrag erzeugt genau *ein* Bild, beansprucht weder Rekrutierungstoken
noch Spielressourcen und läuft über die vorhandene serielle ComfyUI-Warteschlange.
Tests der Installation sind unabhängig von Profilen gespeichert und werden
nicht zu kanonischen Modulbildern. Speichern behält das Testbild zum Download;
Verwerfen entfernt die Testdatei, beim Profil jedoch nur, falls sie nicht
bereits anderweitig verwendet wird.

## Bestehende Bilder und gemeinsame Assets

Das Speichern eines Stils startet keinen Auftrag und ersetzt keine Bilder.
Profilbezogene Regeländerungen behalten sichtbare bisherige Varianten.
Private Bilder, manuelle Uploads und individuelle Profile bleiben unabhängig.
Gemeinsame kanonische Modulbilder unterliegen der installationsweiten
Bildverwaltung; deren explizite Erzeugungsaufträge können fehlende Bilder
ergänzen oder nach Bestätigung vorhandene gemeinsam verwendete Bilder
ersetzen. Profile mit eigenen Stilen erzeugen separate gemeinsame
Varianten für eine konkrete Konfiguration, ohne den kanonischen Bildstand
anderer Profile zu überschreiben.

In der gezielten Neugenerierung des Profils lassen sich einzelne oder mehrere
Charaktere, Fraktion/Zugehörigkeit, Spezies, Bildkategorien oder das ganze Modul
auswählen. Die Standardauswahl enthält nur generierte vorhandene Bilder und
überspringt manuell hochgeladene Bilder. „Fehlende Bilder einbeziehen“ ist
optional. Eine Vorab-Berechnung der genauen Trefferzahl und, sofern genügend
Messwerte vorhanden sind, der geschätzten Restdauer ist verpflichtend; die
Bestätigung ist an die konkreten Bild-IDs und Einstellungen gebunden. Auch die
globale Bildverwaltung zeigt Trefferzahl und Zeit vor der bestätigten Queue.
Die vorhandene persistente Warteschlange setzt umfangreiche Aufträge nach
einem Batch fort.

## Verifikation und Grenze

Automatisierte Resolver-/Workflow-/Katalogtests und HTTP-Integration mit
separatem ComfyUI-Mock überprüfen Modulstandards, Rangfolge, Uniformmodus,
Katalogauswahl, eingefrorene Regel-Snapshots, echte Prompt- und Graphauflösung,
unabhängige Installations-/Profileinstellungen, Einzeltest speichern/verwerfen,
Besitzschutz, bestätigte selektive Neugenerierung und Erhalt des alten Bildes.
Mock-Tests führen keine echte FLUX-Inferenz auf einer RTX 4090 aus; dafür
den vorhandenen Live-Modus mit dem lokalen ComfyUI verwenden.
