# Worldbound RPG Engine 1.17.0 – Prüfbericht

**Release:** Please Stand By, Last Broadcast v1.0.0, Modul 19.  
**Testgegenstand:** lokaler Quellstand, deterministische Spielelogik,
Modulvalidator, SQLite-Migration und browserbasierte Benutzeroberfläche.

## Umfang

| Bereich | Konfiguration im Release |
|---|---:|
| Welten | 19 |
| Klassen (Last Broadcast) | 30 |
| Fähigkeiten | 540 |
| Talentbäume | 42 |
| Sender | 12 |
| Existenzformen / Unterarten | 14 / 84 |
| Traits | 84 |
| Sekundäre Ressourcen / Zustände | 6 / 42 |
| Kampagnenkapitel / Missionen | 10 / 50 |
| Benannte Gegner / Bosse / Raids | 160 / 16 / 8 |
| Studios / Produktionsgenres / Sendezeitfenster | 15 / 12 / 8 |
| Produktionsphasen / Ereignisvorlagen | 9 / 108 |
| VHS-Kategorien / Erhaltungsstufen | 10 / 6 |
| Kataloggegenstände / Sets / Handwerksrezepte | 96 / 59 / 36 |

## Prüfmethode

- Modulkatalog und sämtliche deklarativen Verweise validieren; auch das
  unabhängige Modul-Template prüfen.
- Begrenzte, deterministische Kampf- und Begegnungsregeln, Ressourcen,
  Signalstabilität, Programmwechsel und alternative Siegbedingungen
  ausführen; ausschließlich abgeschlossene simulierte Kämpfe zählen.
- Produktionslogik mit realen Engine-Aufrufen prüfen; Auswahl, Bewertungen,
  Archivrestaurierung und persistente Presets testen.
- Profilisolation, legitime Charakterkombinationen, namens- und
  sichtbare-Altersverteilungen, ursprüngliche fiktive Programme, Beziehungen,
  Portrait- und Identitätserhaltung prüfen.
- Automatisierte HTTP-Prüfung mit eigenständigem ComfyUI-Mock, Bildvarianten,
  Fehler-/Wiederholungsabläufe und lokale Chromium-Browserprüfung.
- Eingefrorene Auslieferung von 1.16.0 als Referenz für alte Profile,
  Moduldefinitionen, Workflowdateien, deterministische Vergleichskämpfe
  und Upgrade-Archive.

## Ergebnisse

- Modulvalidator: Last Broadcast gültig, alle deklarativen Referenzen
  aufgelöst. Die bisherige neutrale Modulvorlage lädt mit den neuen
  deaktivierten Definitionen.
- 1.000 reale Engine-Simulationen der Fernsehproduktionen: 9.000
  Entscheidungen, alle 108 Ereignisvorlagen, zwölf Genres und acht
  Publikumsprofile. 919 erfolgreiche Produktionen und 81 begrenzte
  Ergebnisse. 100 exakt reproduzierte serialisierte Durchläufe. Alle sechs
  Bewertungen innerhalb 0–100; Gesamtnoten 42–86, Durchschnitt 66,77.
  [Maschinenlesbarer Bericht](last-broadcast-production-simulations.json).
- Sieben spezialisierte Kampftests bestanden, darunter HP-freier
  Bewertungssieg, endliche Wiederholung, Signalgrenzen und Werbephase.
- Vorprüfung alter Module: 108 deterministisch erzeugte Profile samt
  Statistiken und Prompts, 54 vollständige Kämpfe über alle 18 Welten
  exakt identisch zur ausgelieferten 1.16.0.
- Erster Vite-Produktionsbuild einschließlich TypeScript-Prüfung erfolgreich.
- Zehn Deployment-Tests bestanden, insbesondere Versionstag-Übernahme
  nach Sicherung unveränderter privater Konfiguration.

- Alle 540 Fähigkeiten wurden einzeln an der realen Engine geprüft: 480
  aktive Ausführungen mit gültigen Kosten/Zielen und 60 passive Fähigkeiten.
  361 Zustandsereignisse, 21 Imitationen, 30 temporäre Formen, zehn
  Zusatzaktionen und drei begrenzte Beschwörungen. [Einzelprüfung](last-broadcast-ability-probes.json).
- 28 zusätzliche Programm-Stresstests mit jeweils 45 Runden: 7.924 Aktionen,
  140 Programmphasenwechsel, 520 Publikumsreaktionen, 252 Zusatzaktionen,
  1.253 temporäre Formen, 476 Imitationen und 56 begrenzte Beschwörungen.
  Ressourcen-, Runden- und Aktionsgrenzen blieben eingehalten.
  [Stressbericht](last-broadcast-programme-stress.json).
- Vier Identitätstests: alle 14 Formen, 30 Klassen, zwölf Gruppen und 84
  Traits; gewichtete demografische Verteilung, deterministische Herkunft,
  portable Dossiers, unveränderbare Herkunftsfakten und alternative Identität.
- Sieben Weltintegrationstests: 160 Gegner, 16 Bossbegegnungen, alle 25
  HP-freien Ziele, fünf Zuschauerquotenziele, zulässige Ausrüstung sowie
  ein kompletter Raid samt einmaliger Schlussbelohnung.
- Sechs Produktions- und Archivtests sowie 16 bestehende Reise-/Museumstests
  bestanden. HTTP-Integration mit gültigen Produktionen, wiederholter
  Belohnungsanfrage, Wiederherstellung, Archivsuche und exportierten/importierten
  Profilen bestanden. Lokale ComfyUI-Mockbilder und Lore; private Medien
  eines zweiten Kontos nicht zugänglich.
- Vier Art-Direction-Tests: 84 Unterarten, 14 alternative Darstellungsformen,
  12 Senderstile, Compact-Pool von 512 auf 344 Gegnerporträt-Ziele;
  1.615 kanonische zusätzliche Bildziele. Realer Chromium-Check: 333
  Navigations-/Vertragselemente mit Mindestkontrast 7,77, sechs weitere
  Ansichten mit Stichproben ohne Textkontrast unter 4,5; 390px mobil,
  CRT-Schalter persistent und pro Konto isoliert. HTTP-Mock bestätigt
  globale Cover ohne Schlüssel, geteilte JPEGs, privaten Rekruten,
  absichtlich fehlgeschlagenen Bildauftrag (bestehendes Bild erhalten)
  und erfolgreiche Wiederholung.
- Fünfsprachige Inhaltskataloge: alle 540 Fähigkeitsnamen und -beschreibungen,
  42 Zustandsnamen und -beschreibungen, 30 Klassen und 98 Form-/Unterartnamen
  sowie 96 Gegenstandsnamen sind lokalisiert. Eigennamen stehen bewusst
  teilweise unverändert; englische Fallbacks für nicht übersetzte Bezeichnungen
  sind weiterhin möglich. [Lokalisierungsübersicht](last-broadcast-localization.txt).

- Finales Balancing-Audit: 10.000 tatsächlich beendete Kämpfe mit 733.362
  ausgeführten Aktionen, 5.223 Siege Team A, 4.691 Team B, 86 Unentschieden
  am Rundenlimit (0,86 %), im Mittel 22,55 Runden. Getestet wurden 540
  generierte Profile über alle 30 Klassen, 14 Formen, sechs Seltenheitsstufen
  und 28 Szenen. 216.673 Publikumsreaktionen, 56.607 Programmereignisse,
  120.423 Regelstarts, 2.192 begrenzte Beschwörungen, 4.585 Imitationen,
  2.695 temporäre Formwechsel, 4.473 Zusatzaktionen. Kein Grenzverstoß.
  Die aggregierten Klassensiegquoten (34,3–68,4 %) zeigen erwartbare
  Rollenunterschiede; reine Supportteams sind schwächer als Offensivteams,
  gemischte Support-/Offensivteams liegen annähernd gleichauf mit gemischten
  Zufallsteams. Das ist keine Garantie für perfektes individuelles PvP-Balancing.
  [Vollständiger Bericht](last-broadcast-balance.json).
- Vorherige Version: 744/744 eindeutige historische Pytest-Fälle (151
  Testdateien, drei Testgruppen) bestanden auf einem eingefrorenen frühen
  1.17-Zwischenstand mit 18 Modulen. Spätere gezielte Zwischenstandsregression
  229/229 Fälle bestanden. Diese Prüfungen sind nicht als vollständig identische
  Wiederholung auf dem finalen Stand zu interpretieren.
- Migration aus dem tatsächlichen Update-Archiv für sämtliche 18 alten
  Welten erfolgreich; SQLite-Revisionsmarke 0020, konsistentes Backup 0019,
  alle 18 Profil-Rundreisen, Zugangsdaten, Einstellungen, Medien-Hashes,
  Ausrüstung, aktive Kämpfe und modulindividuelle Fortschritte erhalten.
  Installationsweite Art-Einstellungen, eigene Theme- und Workflowdateien
  blieben bytegleich. Die Prüfung umfasst synthetische, real erzeugte
  Test-Spielstände, nicht Patricks produktives Datenvolume.
- Produktion und Archiv im echten Chromium: Programmplan, Preset,
  technische Rollen, neun Stufen einschließlich Reload/Fortsetzen,
  Bewertungsanzeigen, VHS-Recherche und Archivchronik; keine JS-Fehler
  und keine horizontale Überbreite bei 390 px.

- Abschließender gezielter Test des endgültigen Backends: 124/124
  bestehende Regressionstests (63 + 61) bestanden. Die Modulkatalog- und
  Opt-in-Prüfungen beider letzten Welten sowie die Discovery-Prüfung mit
  fehlerhaftem Beispielmodul bestanden. Der isolierte Wiederholungstest für
  Kontentrennung, Modulimport und Entfernen von Modulen bestand ebenfalls;
  das aktive Sandbox-Contentpack ließ sich wiederherstellen. Der frühere
  parallele Prüflauf während der Integration war nicht vollständig grün;
  die betroffenen Registry-Fälle wurden isoliert erfolgreich wiederholt.
- Kampfbrowser: tatsächlicher Programmwechsel nach sechs HP-freien Aktionen,
  Werbeblock, Zuschauerprofil und bevorzugte Rollen, Teamquoten und individuelle
  Ressourcengrenzen. Bei 390 px liegen Ressourcenbalken innerhalb der Karten,
  keine externe HTTP-Anfrage/JS-Fehlermeldung. Finaler TypeScript-/Vite-Build
  erfolgreich; bekannte Warnung zur Größe einzelner Bundles, kein Fehler.

- Abschließender Chromium-Smoke-Test des letzten Produktionsbuilds:
  Weltauswahl, Neuregistrierung, zwei generierte Charaktere mit Originaldossier,
  Fernsehproduktion, VHS-Archiv, Chronik und Settings, auch 390 px ohne
  horizontale Überbreite. Keine JS-Fehler und keine externen HTTP-Anfragen.
  Die zuvor gefundene mobile Überbreite in den Settings wurde modulspezifisch
  behoben und erneut mit demselben Test geprüft.

- Alle 18 migrierten Altprofile im echten Chromium gegen den installierten
  archivierten Backendstand geprüft: Anmeldung, Welt-Theme, Roster, erhaltene
  Portraits und Dossiers erfolgreich. Tides-Verträge zusätzlich bei 390 px
  ohne Überbreite. Keine JavaScript-Ausnahmen oder externen Requests; beim
  Neustart blieb genau eine konsistente Vorupgrade-Sicherung bestehen.
  [Rückwärtskompatibilität im Detail](broadcast-regression-results.md).
- Paketprüfung: die ausgelieferte 1.16.0 plus Update-Overlay rekonstruiert
  das vollständige neue Quellpaket exakt. Alle 19 Manifeste enthalten;
  alte Moduldateien bytegleich bis auf den gewünschten Tides-Theme-Fix,
  vorherige Workflowdateien unverändert. Generierte/private Daten und
  Modelle sind von den Quellarchiven ausgeschlossen. Das verwaltete
  Overlay wurde in temporären Installationen mit offiziellen sowie
  modifizierten Theme- und Workflowdateien überprüft.

## Grenzen

Auf der Entwicklungsumgebung gibt es kein für dieses Spiel überprüftes
reales NVIDIA-/FLUX-/lokales LLM-Backend. ComfyUI-Tests prüfen die
tatsächliche API, Promptzusammensetzung, Warteschlange und Bildverwaltung
mit einer Mock-Gegenstelle, nicht die Qualität realer generativer Bilder.
Docker-Neuaufbau auf Patricks Hardware ist nicht als erfolgreich getestet
auszugeben. Die Vite-Produktionsversion und der lokal gestartete Backend-
Server dienen als Grundlage der Browserprüfungen.

Es werden ausschließlich original fiktive Fernsehsendungen, Figuren und
Sammlungsobjekte modelliert. Keine tatsächlichen Fernsehmitschnitte,
Musikstücke, Markenlogos oder externe Werbung werden erzeugt.

## Einzeldokumente

- [Kampf und Programmregeln](LAST-BROADCAST-COMBAT.de.md)
- [Weltkatalog](LAST-BROADCAST-WORLD.de.md)
- [Art Direction und Stilprioritäten](LAST-BROADCAST-ART.de.md)
- [Produktion und Archiv](LAST-BROADCAST-PRODUCTIONS.md)
- [Regression und Migration](broadcast-regression-results.md)
- [Update 1.17](UPDATE-1.17.de.md)
