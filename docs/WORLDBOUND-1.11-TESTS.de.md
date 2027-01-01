# Worldbound RPG Engine 1.11.0 — Testbericht

## geprüfter Umfang

The Dreaming (13. Modul), optionale Engine-Erweiterungen, Upgrade aus
Worldbound 1.10.0 inklusive der drei Hotfixes. Alle Testprofile und
Datenbanken waren isolierte Testdaten. Kein Zugriff auf produktive
Spielstände, keine Änderungen an den echten Profilen.

## Inhaltsvalidierung

Der abschließende Registry-Validator meldete alle 13 Welten als OK.
Er prüft deklarative Formate, eindeutige IDs,
Referenzen, Wertebereiche, Klassen-/Spezies-/Ausrüstungsrestriktionen,
bekannte Fähigkeiten, Status-, Ressourcen-, Regel- und Szenarioreferenzen.
The Dreaming enthält 30 Klassen, 592 Fähigkeiten, 16 Spezies,
112 Unterarten mit 224 visuellen Gestalten, 12 unabhängige Fraktionen,
50 Missionen in 10 Kapiteln, 16 Bosse und 8 Raids. Ein spezieller
Identitätstest konstruiert alle 224 Gestalten unter kompatiblen Klassen.
Die authored NPC-Tests bauen 158 Kampagnenidentitäten und die
Boss-/Minion-Identitäten aus echten Daten.

## Migration aus veröffentlichtem Quellstand

Aus dem ausgelieferten kumulativen Paket der vorherigen Version wurde
eine separate 1.10.0-Installation verwendet, nicht eine simulierte
Rückwärtsmigration aus aktuellem Code. Je ein Profil in allen zwölf
bisherigen Welten wurde angelegt und ausgestattet. Beim Upgrade wurden
verglichen: Benutzer- und Charakter-ID, vollständiger Charakterzustand,
Werte, Ausrüstung, gespeicherte Bilder (SHA-256), geteilte Modulgrafiken,
globale/artbezogene Einstellungen, Compact-Modus, aktive
Kampfsnapshots, Profilexport/-import; außerdem Kolonie und Siedlung in
den entsprechenden Welten. Alle zwölf Migrationen bestanden.
SQLite-Sicherung vor Migration und anschließende Integritätsprüfung
bestanden. Die alte Datenbank wurde nur in einem Testverzeichnis
migriert.

## Begegnungsmechaniken und Datenintegrität

Gesonderte Tests prüfen Regeldauer, Konfliktpriorität, deterministische
Replays, begrenzte Schichtenwechsel und Ressourcen, Echoeffekte,
Statusunterdrückung, Transformationsbeschränkungen, Spezialregeln und
einmalige Wiederbelebungs-/False-Awakening-Übergänge.
Zusätzliche echte Boss- und Schicht-Simulationen werden separat von
regulären Kämpfen gezählt. Der Boss-Audit nutzt bewusst ein starkes
Testteam zur Abdeckung später Bossphasen; dessen Siegquote ist keine
Balanceprognose.

Der Szenario-Test nutzt echte Kampfaktionen in The Dreaming, prüft
mehrere Recurring-Phasen, ein einmaliges Erinnerungsstück, keine
ökonomischen Belohnungen, frei konfigurierbare Ebenen und
Ressourcen/Transformationen, optionale Bossphasen. Der Journal-Test
prüft Besitzertrennung, private lokale Speicherung und ZIP-Export.
Private Notizen gehen nicht in KI-Prompts.

## Breite Regression

Vier Test-Shards umfassten zusammen 552 Testfälle (111, 160, 164 und
117). Die erste Runde startete bereits während der letzten Integration:
547 bestanden unmittelbar, fünf schlugen fehl. Alle fünf ursprünglich
fehlgeschlagenen Fälle bestanden danach in frisch gestarteten Prozessen
mit dem abgeschlossenen Quellstand. Betroffen waren die exakte
Arcane-Realms-Promptformulierung, die Kampagnen-False-Awakening-Integration,
die alte Chronik-No-op-Erwartung (The Dreaming aktiviert sie absichtlich)
und zwei Registry-/Account-Isolationsprüfungen. Kein Test zu den zwölf
alten Welten wurde durch Weglassen eines alten Moduls abgeschwächt. Die
12 alten Modulverzeichnisse entsprechen bytegenau dem kumulativen
1.10.0-All-Hotfixes-Paket. Die zwei neuen Kerninhalttests wurden separat
bestanden. Warnung in den Pytest-Protokollen: veralteter AnyIO-Alias in
der Starlette-Testbibliothek, kein Laufzeitfehler.

## Regulärer Balance-Audit — abgeschlossen

10.000 tatsächliche abgeschlossene Kämpfe (5.000 gespiegelte Paare)
mit 896 gültigen Charakterprofilen, allen 30 Klassen, allen 112
Unterarten, 35 Szenen, vier Rangstufen und Teamgrößen 1–5.
Seed 1112027; 854.970 ausgeführte Fähigkeiten, durchschnittlich 22,60
Runden. 5.137 Siege für A, 4.763 für B, 100 Remis (99 am Rundenlimit).
Alle 10.000 Kämpfe terminiert; keine ungültigen HP-, Ressourcen- oder
Stabilitätswerte. Zusätzlich 16.340 Ebenenwechsel, 620 False Awakenings,
3.545 Gestaltwechsel und 6.768 Beschwörungen. Die reine Cache-Optimierung
war im deterministischen Zustandsvergleich identisch. Laufzeit 907 s
mit sieben Workern. Die vollständigen Kennzahlen und Prüfsummen stehen in
[`the-dreaming-balance.json`](the-dreaming-balance.json).

**Interpretation:** Die 1 gegen 1 bis 5 gegen 5 gemischte Stichprobe ist
kein kontrollierter Einzelklassenvergleich. 30 Klassen waren vertreten;
26 lagen zwischen 40 und 60 % Teilnahme-Siegen. Vier Ausreißer:
Awakener 36,71 % (1.542 Teilnahmen), Lucid Architect 38,83 % (1.612),
Reality Anchor 62,36 % (1.084) und Sleepwalker Knight 73,72 % (312).
Die letzte Gruppe ist vergleichsweise klein; Klassen, Rollen, Form,
Teamgröße und Rang sind miteinander korreliert. Das sind konkrete
Ansatzpunkte für spätere kontrollierte Paarvergleiche, kein Nachweis
perfekten Balancings. Bewusst keine ungeprüfte Änderung nach dem Audit.

## Reproduzieren

```bash
export PYTHONPATH=backend UD_DATA="$(mktemp -d)"
python scripts/validate_modules.py
pytest -q tests
python tests/balance_dreaming.py --pairs 5000 --workers 7
python tests/dreaming_encounter_stress.py --count 300
python tests/dreaming_boss_stress.py
```

Der 5.000-Paare-Audit führt pro Paar zwei echte Engine-Kämpfe mit
gespiegelten Teams aus. Keine Hochrechnung aus einer kleineren Stichprobe.
Nur erfolgreich abgeschlossene Kämpfe werden gezählt. Der
Audit beschleunigt reine Berechnungen durch einen kurzlebigen
KI-Entscheidungs-Cache und kopiert identische initiale Unit-Snapshots
statt sie wiederholt zu berechnen; vollständige Zustandsvergleiche
prüfen diese Optimierung. Die Engine selbst ist nicht vereinfacht.
Rohdaten, Seed, Kennzahlen nach Klassen, Szenen, Teamgrößen und Rängen
werden als JSON gespeichert.

Der Upgrade-Runner erwartet das veröffentlichte 1.10.0-All-Hotfixes-ZIP.
Der abschließende TypeScript-/Vite-Produktionsbuild war erfolgreich.
Browser-Tests benötigen einen Playwright-kompatiblen Chromium-Build und
ein lokales Frontend-Build; die vorhandenen Runner starten lokale
Uvicorn-Dienste und den ComfyUI-Mock.

## Bewusste Grenzen

- In dieser Entwicklungsumgebung gibt es keinen Docker-Daemon und keine
  RTX-GPU. Es wurden weder ein reales Docker-Image auf Windows/Linux
  gebaut noch FLUX oder ein echtes lokales LLM ausgeführt. Mock-Tests
  prüfen die Graphen, Text- und Bildverarbeitung, Queue, Speicherung,
  Einstellungen und Wiederverwendung; sie beweisen keine visuelle
  Qualität oder VRAM-Kompatibilität echter Modelle.
- Neue Kernbegriffe und UI-Texte unterstützen Englisch, Deutsch,
  Französisch, Spanisch und Italienisch. Umfangreiche nicht übersetzte
  Erzähleinträge und Fähigkeiten verwenden bewusst Englisch-Fallback.
- Reguläre Simulationsstatistiken sind eine reproduzierbare Stichprobe,
  keine Garantie absoluter Gleichheit jeder Klasse, Ausrüstung oder
  späteren zufallsgenerierten Teamkombination.
- Keine automatische Neugenerierung bestehender Bilder. Kompositionen
  bleiben Training, nicht eine neue Quelle für zusätzliche Ressourcen.
  Moderne Spezialduelle behalten ihre eigene taktische Zugreihenfolge.

## Zusätzliche bestandene Testfälle

- 13 gezielte Regel-Unit-Tests inklusive Heilungsecho (tatsächlicher
  Anteil begrenzt, kein doppelter Heilungsmultiplikator) und optionalem
  Formwechsel-Portrait.
- 300 tatsächliche zusätzliche Schicht-/Regel-Stresstests mit 96 legalen
  Charakterprofilen: 2.780 Runden, 267 Ebenenwechsel, 2.706
  Regelaktivierungen, 48 False Awakenings, 38 serialisierte
  deterministische Replay-Vergleiche, 12 direkte Konflikt-/Ablaufproben.
- 32 echte Bosskämpfe: 80 natürliche Bossphasenwechsel, 35 zusätzliche
  Ebenenwechsel, 10 tatsächliche False Awakenings, 16
  Replay-Vergleiche; separate Grenzfallproben decken 56 Boss-Schwellen
  über alle 16 Bosse und sämtliche vier False-Awakening-Szenen ab.
- 224 Identitätsformen, eindeutige Titel/Einzelnamen, 16 repräsentative
  vollständige Importzustände; sechs Identitäts-Tests, acht vorherige
  Identitätsregressionen und ein Custom-Node-Einzelnamen-Test bestanden.
- Fünf Weltlogiktests: 158 authentische Gegner, Boss-/Minion-Identitäten,
  alle 40 Tower-Ebenen, Raid-/Bounty-Konstruktoren, Kampagnensieg mit
  persistenter Erstbelohnung und echter begrenzter False-Awakening-Kampf.
- Zwei Kerninhalttests prüfen auch repräsentative 90 Aktionen/Passives
  für alle 30 Klassen, erlaubte Ressourcen/Attribute und 106 Fähigkeiten
  mit expliziter Begegnungswirkung.
- Sechs Szenariopfade-Tests sowie eine ergänzende Datenschutzprüfung
  (lokaler Accountinhalt bleibt bestehen, Generation-Snapshots enthalten
  die privaten Notizen nicht). Chromium auf dem finalen Frontend-Build:
  Composer erstellt ein zweiphasiges Szenario, wählt eine tiefere Ebene
  mit abweichendem SVG, gewinnt beide Phasen ohne Belohnungsänderung.
  Recurring Dreams speichert die gewählte Variante und setzt aktive Kämpfe
  fort. Private Journalnotiz bleibt nach Reload erhalten. Kein Seitenfehler,
  bei 390 px Breite kein horizontaler Überlauf.
- Drei neue Art-Tests, neun bestehende Art-Unit-Tests und gezielte
  Arcane-Realms-Regressionsprüfung. Echter HTTP-Aufruf an Mock-ComfyUI:
  Modulcover, gemeinsam genutzte Gegner-/Szenen-/Logo-/Symbol-JPEGs,
  nicht-humanoide Rekrutierung mit LLM-Mock, privates Alternativportrait
  und portabler Import mit remappter Bild-ID; fremder Zugriff abgewiesen.
  The Dreaming Detail: 902 Gegnerbilder; Compact: 538 (728 → 364
  wiederverwendbare Portraits). 1.695 weitere gemeinsame Art-Ziele.
- Der Chromium-Regressionslauf für Dead Man's Frontier bestätigt die
  globale Compact-Auswahl (8.051 → 419 Portraits), Auftragsgeneration
  mit Mock-ComfyUI und Abbrechen, persönliche Einstellungen nach Reload,
  geteiltes JPEG und verlustfreien Wechsel zurück zum Detailpool.
- Paketprüfung: v1.10.0 sowie v1.10.0-All-Hotfixes plus Update ergeben
  dieselben vollständigen Quelldateien wie das Vollpaket. Keine alten
  Workflow-Dateien verändert, keine privaten Daten oder generierten
  Bilder in den Archiven.
