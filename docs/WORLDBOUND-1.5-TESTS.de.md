# Worldbound RPG Engine 1.5.0 – Release- und Testbericht
**31. Dezember 2026 • Tides of Fortune 1.0.0**

## Umfang

Sieben unabhängige, deklarative Welten; insgesamt 114 Klassen, 2.096
Fähigkeiten und 228 Kampagnenmissionen. Tides ergänzt 4 Spezies, 12
Unterarten, 24 Erscheinungsformen, 9 Herkunftskulturen, 12 politische
Seemächte, 18 Klassen, 376 Fähigkeiten, 45 Statuseffekte, 11 Schadensarten,
8 Kampfressourcen, 9 Beschwörungsvorlagen, 22 Talentbäume, 8 Kapitel,
40 Missionen mit 158 benannten Gegnern, 15 Bosse, 8 Raids, 40 Turmebenen,
80 Kataloggegenstände, 100 Ausrüstungsbasen, 61 Sets und 54 Rezepte.
8 Schiffstypen, 9 Crewrollen, 9 Schiffsausrüstungsslots, 18 Schiffsteile,
12 Seereisen und 8 Routenereignisse. 32 verschiedene maritime SVG-Szenen
plus Logo und Cover. EN/DE für Modultexte und neue Oberflächen.

## Automatisierte Regression

| Bereich | Ergebnis |
|---|---:|
| Automatiksuite der Engine 1.4 (vier isolierte SQLite-Testgruppen und Modulkatalog) | 346/346 |
| Trait/Attributspotenzial (alle sieben Welten) | 10/10 |
| Expeditionsmittel einschließlich Altrouten | 3/3 |
| Asset-Vorschau, Auswahl und Graphen aller sieben Welten | 9/9 |
| Tides Kernsystem, Fähigkeiten, Identität, Effekte und Balance | 6/6 |
| Tides Weltinhalte und Ausrüstung | 4/4 |
| Zusätzlicher Kraken-/Leviathan-Graph-Test | 1/1 |
| **Summe unterschiedlicher automatisierter Testfälle** | **379** |

Zwei bestehende Tests für *exakt isolierte* Fraktions- bzw.
Beziehungs-Multiplikatoren haben zunächst mit zufällig neu zugewiesenen
Traits zusätzliche legitime Effekte gemessen. Die Fixtures wurden
explizit auf den neutralen Altdatenzustand gesetzt und beide vollständigen
Testdateien erneut erfolgreich ausgeführt (je 5 Tests). Das ursprüngliche
Verhalten ist unverändert. Das Zusammenspiel mit den neuen Trait-Boni
wird separat geprüft. Der Backup-Test wurde um den Schutz vor automatischer
Vorschau nach Restore erweitert und erneut erfolgreich ausgeführt.

## Migration und Profiltrennung

- Die tatsächlich ausgelieferte 1.4.0-ZIP wurde als alter Code gestartet.
  Sechs Profile (je ursprüngliche Welt) wurden mit je einer hochgestuften
  Figur, in der echten alten API erworbener und angelegter Ausrüstung,
  Favoritenmarkierung, Bild, gemeinsamen Weltbildern, Einstellungen und
  laufendem Kampf angelegt. Datenbank auf gleichen Datenpfad mit der neuen
  Engine migriert, Einstellungen und Charakterzustände exakt verglichen;
  alle sechs laufenden Kämpfe ließen sich abschließen.
- Alle sechs alten Profile wurden über portable ZIP in neue passende
  Profile importiert, inklusive Bilddateien und Ausrüstung. Automatische
  Vorab-Sicherung und SQLite `integrity_check` erfolgreich.
- Zusätzlich 72 alte, mit tatsächlichem 1.4-Code generierte Charakterzustände
  über Ränge/Level der sechs alten Welten verglichen: **72/72** exakte
  Übereinstimmung der Stat-Dictionaries, keine implizite Individualisierung.
- Alte Charaktere können ausschließlich nach ausdrücklicher einmaliger
  Bestätigung individualisiert werden. Fremde Profil-IDs werden abgelehnt,
  Fortschritt wird dabei nicht zurückgesetzt.
- Schiffsprofile im generischen Lantern-Frontier-Template und in Tides:
  echtes HTTP mit Mock-ComfyUI, erzeugtes Bild und erfasste Laufzeit;
  eigener manueller Upload hat Vorrang. Fremde Crew/Medien, doppelte
  Zuweisung und aktive Kampagnen-/Expeditionslocks geprüft. Laufende
  Progression-Expedition aus ZIP in neues Profil importiert: Crew-,
  Fahrzeug- und Bild-IDs neu zugeordnet, Timer exakt erhalten, Belohnung
  und XP nur einmal einlösbar.
- Vorschau: private Medien anderer Profile nicht erreichbar; keine
  Massengenerierung ohne explizites Confirm. Ein exakt passendes
  akzeptiertes kanonisches JPEG wird ohne zweite Kompression übernommen.
  Normale vorhandene Bilder und eigene Uploads geschützt. Falsche
  Konfiguration oder abgelehntes Bild wird nicht direkt aktiviert.
  Vollständiges Backup beendet offene Vorschaupläne in der Sicherung,
  nicht im Original.
 
## Balancing-Stichproben

- **56** automatisierte Kämpfe (28 Paare identischer Ausgangsfiguren/Seeds,
  Trait/Potenzial gegenüber neutral) über alle sieben Module: in 3/28
  Paaren anderes Ergebnis. Alle Kämpfe innerhalb des gesetzten
  20-Runden-Limits, HP/AP innerhalb der Grenzen. In dieser Stichprobe
  auf Level 18 Leistungswert-Verhältnis 0,9866–1,0116.
- Zusätzlich **48** gespiegelte Tides-Kämpfe, alle Klassen und Spezies
  repräsentiert: 23 Siege Seite A, 23 Seite B, 2 Unentschieden; 12–45
  Runden. HP, AP, Klassenressourcen und Wiederbelebungen begrenzt.
- Alle 376 Tides-Fähigkeitsdefinitionen (360 Klassenfähigkeiten und
  16 weitere Fähigkeiten) mit echten Engine-Effekten geprüft; dazu
  Drenched-Schadensresistenzen für Feuer/Blitz und Ablauf des Effekts.
- 456 kulturell/visuell verschiedene Charakterproben; 10.000
  Spezies-Ziehungsseeds (ca. 88 % Menschen); alle 100 Gear-Basen
  erzeugt und validiert, zwölf politische Siegel-/Set-Bindungen geprüft.
- Die Stichproben zeigen technische Ausführbarkeit und begrenzte Effekte.
  Sie sind keine mathematische Garantie für objektiv perfekte Spielbalance
  aller denkbaren Set-, Klassen-, Trait-, Level- und Team-Kombinationen.

## HTTP und Browser

- Reale HTTP-Tests für alle sieben Module: Profilanlage, Kampfmodi (Kampagne, Boss/Trial, Raid, Tower, Survival und Training), Aufstieg, Kataloge,
  Ausrüstung, Crafting, Expeditionen, Hintergrund-/Gegnerbilder und
  persistentes Auto-Farming. Alle sieben Modulabläufe bestanden.
- Produktiver Chromium-Browser: 7 Weltkarten, Registrierung und unveränderliche
  Modulzuordnung, vier Welten mit thematischen Oberflächen, Klassenzugriff,
  Talentbaum, Ausrüstung, Gruppenfilter, gemeinsame Assets und private Roster,
  deutsche UI, Kampagnen, keine JavaScript-Fehler oder externen Requests.
- Zusätzlicher Chromium-Test für Individualisierung und Vorschau-Galerie:
  Trait-Filter, Potenzial-Sortierung, Dossier und Vergleich, Biografie-Option,
  isolierte Preview-Aufträge, Bewertung, Seed-Varianten und Wiederherstellung,
  explizite Bestätigung und Übernahme eines passenden Bossbildes bestanden.
- Expeditionsmittel im Tides-Desktopbrowser: Schiff erstellen, Kapitän per
  MemberPicker zuweisen, Mock-Portrait rendern, Route und Risiko wählen,
  gemessene Prognose, Abfahrt und aktive Mannschaftssperre bestanden.
- TypeScript-Prüfung und Vite-Produktionsbuild bestanden. Der Build weist auf
  ein größeres JS-Bundle hin; das ist eine Größenwarnung, kein Buildfehler.

Die Entwicklungsdauer einschließlich Integrationsprüfungen und Paketierung
betrug ungefähr 20–25 Minuten (parallele Entwicklungs- und Testphasen).

## Reproduzierbare Befehle

Im entpackten Quellcode, in einer separaten Testinstallation mit Python
3.12, den in `requirements.txt` deklarierten Abhängigkeiten und gebautem
Frontend:

```bash
PYTHONPATH=backend python -m pytest -q
bash tests/run_worldbound_150_upgrade.sh /pfad/Worldbound-RPG-Engine-v1.4.0.zip
bash tests/run_worldbound_150_http.sh
bash tests/run_worldbound_browser.sh
bash tests/run_individualization_preview_browser.sh
bash tests/run_expedition_vehicles_http.sh
bash tests/run_expedition_vehicles_browser.sh
```

Die Shell-Runner der Entwicklungsumgebung erwarten `.venv/bin/python`,
Node.js und für Browser-Tests Playwright/Chromium. Isolierte temporäre
Datenbanken und Modulkopien nutzen; Tests niemals gegen die eigene
Produktionsdatenbank ausführen. Für regressionsreiche Läufe können die
Tests auf mehrere isolierte Prozesse verteilt werden.

## Grenzen und Zielmaschinenprüfung

- Die Linux-Entwicklungsumgebung führte echte Backend-/Frontend-Prozesse,
  SQLite-Migrationen, API- und Browserprüfungen durch, **nicht** Docker
  selbst. Die Compose-/Deployment-Konfiguration und Docker-/GPU-Installer
  wurden durch bereits existierende automatisierte Tests geprüft, aber der
  erste echte Docker-Start auf Patricks Rechner bleibt eine Zielprüfung.
- ComfyUI-Aufträge gingen an einen lokalen technisch kompatiblen **Mock**.
  Die tatsächlichen Workflow-Inputs, Modell-/LoRA-Konfiguration, Prompts,
  Seed, Dateiformate und Grenzen wurden geprüft. Keine echte FLUX- oder
  LLM-Inferenz auf CUDA; visuelle Qualität insbesondere der übernatürlichen
  Körperformen, ein echter Schiffsbilder-Workflow und reale ETA sind auf
  der RTX 4090 zu prüfen. Mock-Laufzeiten werden nicht für Live-ETA benutzt.
- Schiffe sind bewusst Expeditionsmittel, keine eigene Seeschlacht-Engine.
  Private Schiffsportraits bleiben profilbezogen. Zufallssamples für
  Rekruten/Ausrüstung sind Demonstrationsmotive; nur exakt passende
  kanonische Beispiele werden reguläre geteilte Modulbilder.
- Das komplette Paket enthält keine Modellgewichte, privaten Daten,
  generierten privaten oder gemeinsamen Bilder und keine Zugangsdaten.
  Alle sieben Modulquellordner und das Deployment sind enthalten.
  Es gibt keine Werbung, Echtgeldwährungen oder erforderliche Cloud-KI.
