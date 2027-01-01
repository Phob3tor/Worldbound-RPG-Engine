# Worldbound 1.7.0 – Testbericht

## Migration aus 1.6.0

Das reproduzierbare Upgrade-Skript verwendet das tatsächlich ausgelieferte
1.6.0-Archiv. Es legt in acht Welten Charaktere, Ausrüstung, Traits, Potenzial,
Portraits, geteilte Bilder, individuelle Einstellungen und offene Kämpfe an;
im Superheldenmodul auch eine private Kostümvariante. Nach dem Wechsel zur 1.7.0
prüft es die vorhandenen Daten und einen Profil-Export/-Import.

```bash
bash tests/run_worldbound_170_upgrade.sh ../Worldbound-RPG-Engine-v1.6.0.zip
PYTHONPATH=backend python scripts/validate_modules.py
bash tests/run_worldbound_170_regressions.sh
bash tests/run_worldbound_170_http.sh
cd frontend && npm ci && npm run build
```

## Verifizierte Einzelprüfungen

- 429 verschiedene automatisierte Pytest-Prüfungen erfolgreich (419 in vier
  Regressions-Shards bzw. gezieltem Wiederholungstest, zusätzlich 5 Ashes-Kern-,
  4 Weltdaten- und 1 erweiterten Spielmodus-Test). Eine alte Testannahme zur
  ausschließlichen Chronicle/Awakening-Aktivierung in Ascendant wurde an das
  neue optionale Ashes-Modul angepasst und erfolgreich erneut geprüft.
- Lokale HTTP-End-to-End-Prüfung aller neun Welten, einschließlich Rekrutierung
  per ComfyUI-Mock, Kampagne, Arena, Boss, Raid, Tower, Survival, Training,
  Kataloge und persistentem Auto-Farming erfolgreich.
- Chromium: Weltwahl/Profiltrennung und vier bestehende Welten im Browser,
  Ashes-Zuflucht mit Ressourcengutschrift, Ausbau, Arbeiterzuordnung,
  Gebäude-Generierung, privatem Upload, Vorschau/Freigabe und Umweltanzeigen.
  Kompakte mobile Ansicht (430 px) ohne horizontalen Überlauf, keine
  JavaScript-Fehler; gemessener Kontrast der Zuflucht-Navigation 7,85:1,
  Fließtext 9,47:1. Keine externen Browseranfragen.

- Modul-Registry: neun Welten strikt validiert. Ashes: 380 Fähigkeiten,
  20 Klassen, 40 Missionen, 15 Bosse, 8 Raids, 158 benannte Gegner,
  12 Expeditionen, 14 Gebäude, 10 Umweltbedingungen / 36 Schauplätze.
- Modultemplate: separat erkannt und strikt validiert, einschließlich Beispielgebäude
  und Beispielumweltbedingung.
- Echte Migration aus dem 1.6.0-ZIP: acht Profile einschließlich aktivem Kampf,
  Ausrüstung, Traits, Potenzial, geteiltem JPEG, individuellen Einstellungen
  und privater Kostümvariante erhalten; ZIP-Import in acht frische Profile;
  SQLite-Backup und Integrität erfolgreich geprüft.
- Zuflucht: tatsächliche lokale HTTP-API mit 14 Gebäuden, 100 simulierten
  Offline-Stunden mit 24h-Kappung, zwei gleichzeitigen Claims ohne doppelte
  Belohnung, Ressourcen-/Ausbaukosten, Assignment-Locks, Crafting- und
  Expeditionszeit, Gebäudevoraussetzungen und kompletter Profilrückspielung.
- Building-Art: drei gezielte Tests mit tatsächlichem HTTP-Mock, JPEG,
  Pilotbild-Freigabe, gemeinsamem Modulbild, privatem Override/Upload,
  Auftrags-Deduplikation und Profiltrennung.
- Kerninhalte: alle 380 Fähigkeiten bzw. Passive tatsächlich ausgeführt;
  830 deterministische Identitäts-/Form-/Namenskombinationen überprüft.
  24 gespiegelte Kämpfe mit allen 20 Klassen und 8 Spezies endeten nach
  19–36 Runden (11 Siege A, 13 Siege B, keine Unentschieden); HP, AP,
  Ressourcen und Wiederbelebungen blieben begrenzt. Keine Aussage über
  perfektes Balancing aller möglichen Roster-Kombinationen.
- 4 Tests der tatsächlichen Ashes-Weltdaten: Kampagne/Endgame, Fahrzeuge,
  Gebäude-Gates, Materialquellen, 102 Ausrüstungsbasen, Fraktionsrestriktionen,
  fest definierte Gegner und besondere nichtmenschliche Portraitkompositionen.
  Alle 50 SVG-Dateien lassen sich XML-konform öffnen.
- Zusätzlicher tatsächlicher Ashes-API-Test: Daily Boss, beide Weekly
  Challenges (mit den veröffentlichten wechselnden Teamrestriktionen),
  Bounty Hunt, Nemesis und eine mehrstufige Siedlungskrise; alle Kämpfe
  terminiert und Umwelt-Snapshots vorhanden.
- 4 Umwelt-Unit-Tests, tatsächliche HTTP-Kämpfe (Arena, Kampagne,
  Survival-Wellen), Prüfung von Gegenmaßnahmen und autoritativen Szenen,
  Chromium-Vorschau plus Anzeige im Kampf erfolgreich. Die neue Funktion
  bleibt in alten Welten abgeschaltet.
- TypeScript und Vite-Produktionsbuild erfolgreich. Die Lesbarkeit der
  Ashes-Palette wurde zusätzlich korrigiert: ursprüngliche Textfarb-Tokens
  werden direkt dem neuen Farbschema zugeordnet, nicht erneut aus einem
  bereits umgefärbten Modul abgeleitet.

## Wichtige Grenze

Die Entwicklungsumgebung besitzt weder einen echten Docker-Daemon noch eine
RTX 4090. Die lokale API, SQLite, Browser und der deterministische HTTP-ComfyUI-Mock
prüfen die Software-Integration; keine realen Modellgewichte, CUDA-Treiber,
VRAM-Auslastung oder modellspezifische Bildqualität. Das Update tauscht keine
bestehenden Modellgewichte oder persönlichen API-Workflows aus.
