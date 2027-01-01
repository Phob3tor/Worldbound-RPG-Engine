# Worldbound 1.6.0 – Testbericht

## Upgrade aus 1.5.0

Die Testmigration verwendet das veröffentlichte 1.5.0-Archiv, nicht eine
künstlich umbenannte neue Datenbank. Sie legt in allen sieben bisherigen
Welten Charaktere, Ausrüstung, Medien, Traits, Attribute-Potenzial, eigene
Einstellungen und einen offenen Kampf an. Nach dem Wechsel zur 1.6.0
prüft sie die Daten und führt einen Profil-Export/-Import aus.
Der SQLite-Integritätscheck und die Pre-Upgrade-Datenbankkopie waren erfolgreich.

```bash
bash tests/run_worldbound_160_upgrade.sh ../Worldbound-RPG-Engine-v1.5.0.zip
PYTHONPATH=backend python scripts/validate_modules.py
cd frontend && npm ci && npm run build
```

## Automatisierte Regression

Die vier getrennten Läufe der Hauptsuite bestanden mit 70, 100, 130 und 99
Tests (399 insgesamt). Hinzu kamen jeweils vier eigenständige Tests für den
finalen Ascendant-Kern einschließlich Stresstest und Awakening/Chronik, also
407 bestandene Testfälle. Der abschließende gezielte Gruppierungs-Test (2/2)
wiederholt die bereits gezählten Tests mit der finalen Auswahlvalidierung.
Die Pytest-Warnung betrifft eine veraltete Starlette/AnyIO-Testclient-Schnittstelle.

## Technische Integration aller acht Welten

Der HTTP-Test startet die lokale Engine mit einer isolierten Datenbank und
simuliert ComfyUI. Alle acht Module wurden erkannt und über die jeweiligen
Spieloberflächen-APIs angesteuert. Er prüft unter anderem die Erzeugung eines
Charakters, die jeweiligen Kampfmodi, Kataloge, Ausrüstung, Expeditionen,
persistentes Auto-Farming und Profiltrennung.

```bash
bash tests/run_worldbound_160_http.sh
bash tests/run_worldbound_160_regressions.sh
bash tests/run_ascendant_browser.sh
```

Der Produktions-Build (TypeScript + Vite) war erfolgreich. Alle acht
Moduldefinitionen haben die strikte Registry-Validierung bestanden. In realem
Chromium wurden Alias, Kostümgenerierung (Mock-ComfyUI über HTTP), Bildauswahl,
Umbenennung, Favorisierung, Upload, Entfernen inaktiver Varianten sowie der
unveränderte mechanische Charakterzustand geprüft. Die Nemesis- und Krisenseiten
wurden ebenfalls mit echten Browseraktionen getestet, ohne externe Requests.
Der kombinierte Ascendant-Browsertest hat zudem Awakening, Charakterchronik,
Rivalenentdeckung, Krisenstart und das mobile Layout durchlaufen. Der separate
Legacy-Browsertest (vier Welten) war vollständig erfolgreich, einschließlich
Modulwahl, Arena-Talentgraph, Ausrüstungsrestriktionen, deutscher Lokalisierung,
Galactic-Spezies-/Politiktrennung, gemeinsam nutzbarer Bilder und Kontentrennung.

Ascendant besitzt außerdem eigenständige Tests für 550 Fähigkeiten,
Organisations- und Ursprungsboni, Kostümvarianten, Awakening/Chronik,
Rivalen/Krisen, Portabilität und die Welt-/Wirtschaftsinhalte.

Besonders mächtige Kombinationen sind durch Aktions- und Reaktionsgrenzen,
Ressourcenobergrenzen und die maximale Kampfdauer begrenzt. In einem
reproduzierbaren Maximalstufen-Stresstest mit zwölf identischen Seeds reduzierte
die ausschließlich für Ascendant geltende stärkere Heilungsabschwächung die
Unentschieden von sechs auf vier. Beide Seiten gewannen jeweils vier Kämpfe;
Schadensmultiplikatoren wurden dabei nicht erhöht. Eine zusätzliche Serie aus 36 gespiegelten Kämpfen mit Rang-5-Charakteren auf Stufe 85 endete nach 26–45 Runden (12 Siege je Seite, 12 Unentschieden; vorher 18 Unentschieden). Alle 24 Klassen und sieben biologischen Gruppen waren vertreten. Weitere defensive Patts
sind möglich (siehe `COMBAT-COMBINATIONS.md`). Das ist keine Garantie für
perfektes Balancing aller 550 Kräfte.

## Wichtige Grenze

Die Entwicklungsumgebung besitzt weder einen echten Docker-Daemon noch eine
RTX 4090. Die lokale API, SQLite, Browser und der deterministische ComfyUI-Mock
prüfen die Software-Integration. Sie prüfen keine realen Modellgewichte,
VRAM-Auslastung, Bildqualität oder CUDA-Treiber. Es gab keinen automatischen
Modell-Download oder Austausch deiner alten Workflows.
