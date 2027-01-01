# Worldbound 1.10.0 – Testbericht

**Beyond the Last Horizon · Dead Man’s Frontier**  
Stand: 31.12.2026. Getestet mit der realen Python-Spielengine, SQLite,
lokaler FastAPI-Anwendung, gebautem React-Frontend und Chromium. Alle
Spielerprofile für automatisierte Tests sind isolierte Testdaten.

## Inhalte und definierte Systeme

| Testbereich | Nachweis |
|---|---|
| Modulvalidierung | Alle zwölf Module plus die neutrale Modulvorlage gültig; drei Registry-/Isolationsprüfungen erfolgreich |
| Charakterkern | 72 Unterarten und 144 Erscheinungsformen; gültige Spezies-/Fraktions-/Klassenkombinationen; Rangunabhängigkeit |
| Fähigkeiten | Alle 550 aktiven und passiven Fähigkeiten geprüft; fünf Ressourcen, 50 Zustände und sechs zeitlich begrenzte Beschwörungen |
| Gegner | 164 feste Kampagnengegner und 20 Boss-/Unterstützerpaare tatsächlich konstruiert |
| Ausrüstung | 133 Basistypen geprüft, 7 generierte und feste verfluchte Relikt-IDs; Restriktionen, Stats und Anatomie |
| Welt | 50 Missionen, 20 Bosse, 10 Raids, 40 Tower-Stufen, 12 Routen; 42 ausgelieferte SVGs syntaktisch gültig |
| Kampagnenbedingungen | 13 aufeinanderfolgende Missionen tatsächlich abgeschlossen; Duelle, Schutzbedingung, Teamminimum sowie dreistufige Welle mit wechselnden Tageszeiten; keine Belohnung vor Schluss |
| Duell | Echte 1v1-Züge, sechs Handlungen, vorbereitete Stances, gebundene Effekte, Speicherung und Wiederaufnahme; eigenständiges Übungsduell ohne Belohnung |
| Ressourcen & Zeit | Resolve/Dread, Wiederbelebungsgrenzen, Phasensnapshots, Schutz vor wiederholtem Kontrollstatus |
| Alle Spielformen | Kampagne, Arena, Survival, Boss, Raid, Tower, Bounty-Duell, Daily Boss, Weekly Duel, Training, Roster, Sandbox, eigenständiges Duell; Belohnungen und reale Settlement-Transaktionen |
| Expedition | Reguläre Fußroute und Pferde-/Crew-Expedition abgeschlossen und Belohnung abgeholt |
| Region | Chromium: Event aktiviert, zwei reale Siege am richtigen Ort, einmalige TP-/Rufbelohnung, Pakt- und Ortsentdeckung angezeigt; 430px ohne Überlauf; zusätzliche Browserprüfung der tatsächlichen Affiliationen, Bossentdeckungen und Wanted-Poster erfolgreich |
| Profile | Realer Upgrade-Test mit tatsächlichem ausgeliefertem **1.9.0-Archiv**, allen elf vorhandenen Weltprofilen, Export/Import, SQLite-Integrität und Vor-Migrationssicherung |
| Globales Bildsystem | HTTP: Operatorauthentifizierung, Mock-Verbindung, Pause/Fortsetzen, 12 öffentliche JPEG-Cover ohne Spielkonto, Missing-only-No-op, explizite selektive Ersetzung, Operatorzugriff nach Logout gesperrt; neues Profil sieht kanonisches Cover bei unveränderten eigenen Einstellungen. Tatsächlicher vollständiger Missing-only-Plan über 44.183 Ziele (12 Cover, 28.714 Gegner, 3.516 Hintergründe, 11.941 Icons) erstellt, ohne GPU-Lauf. |
| Biografie und Aussehen | Über HTTP an ComfyUI-Mock: alle zwölf Spezies rekrutiert, tatsächliche präzise Unterart- und Formprompts, Bildformat JPEG; menschlich dargestellter, transparenter männlicher Specter ohne falsche Anatomie; fünf weitere echte Mock-Aufträge für Pakt-/Reliktsymbole und Zeitphasen-/Steckbriefbilder. |
| Bindungen und Profile | Separater API-Test: echte Wallet-Kosten, Stufen 1–3, Paktwechsel/Auflösung, Abweisung falscher Profile und unzulässiger Level, persistente Sammlungen und portabler Export/Import; alle Prüfungen bestanden |
| Installer | 9 Tests bestanden, inkl. zufällig erzeugtem Operator-Schlüssel, Erhalt vorhandener Schlüssel und Konfiguration sowie keinem Klartext in Ausgabe |
| Frontend | Finaler TypeScript-Check und Vite-Produktionsbuild bestanden. Bundler weist auf große JS-Chunks hin (Performancehinweis, kein Buildfehler). |

## Durchführung

Im entpackten Projekt (Python-Umgebung mit `requirements.txt` installiert):

```bash
PYTHONPATH=backend python scripts/validate_modules.py
# Dieselben isolierten pytest-Shards; .venv erwartet:
WB_TEST_SHARDS=3 tests/run_worldbound_1100_regressions.sh
# Upgrade aus dem tatsächlichen v1.9.0-Release-Archiv:
tests/run_worldbound_1100_upgrade.sh
# 10.000 vollständige reguläre Kämpfe und 2.000 zusätzliche Duelle:
PYTHONPATH=backend python tests/balance_frontier.py --workers 5
python tests/render_frontier_balance.py
```

Die Quellarchive enthalten die Testskripte; Laufzeitdaten, individuelle
Bilder, Modelle, Passwörter, lokale Konfigurationen und temporäre Testdaten
sind ausgeschlossen.

## Grenzen der Verifikation

Die Entwicklungsumgebung besitzt weder einen nutzbaren Docker-Daemon noch
eine RTX 4090 mit einem laufenden nativen ComfyUI. Die Tests verwenden echte
lokale Backend-/Frontend-Prozesse und eine ComfyUI-HTTP-Mockimplementierung,
nicht reale KI-Inferenz. Erste Überprüfung auf Zielhardware: Backup und
Update, Registrierung/Testprofil, Verbindung über `http://host.docker.internal:8188`
oder den konfigurierten Dienst, ein Weltcover, ein Gegnerporträt, ein kurzer
Biografieauftrag, ein zeitphasenspezifischer Hintergrund; erst dann größere
Queues. Der vorhandene GPU-/Modellpfad und die bestehenden Workflow-Dateien
bleiben kompatibel; es wird kein neues großes Modell vorausgesetzt.

Die 12.000 simulierten Kämpfe sind ein technisches Balancing-Sampling der
definierten Rollen, Stufen und Ressourcen, kein mathematischer Beweis optimaler
Ausgeglichenheit für alle Kombinationen. Zufallsverteilungen, seltene
Interaktionen und der reale Eindruck über längere Progression müssen weiter
beobachtet werden. Die fiktionalen Regionen und die Kampflogik sind eine
Spielabstraktion, kein realistischer historischer Kampf- oder Waffen-Simulator.

## Abschließende Ergebnisse

### Tatsächliche Balancing-Simulation

- 10.000 reguläre Kämpfe: 766.272 tatsächliche Aktionen, 4.668 verschiedene Aufstellungen, 3.456 Einzelkämpfe, 4.418 2v2-, 1.840 3v3- und 286 5v5-Kämpfe. Durchschnitt 22,61 Runden; 391 endliche Remis (3,91 %) am Limit von 45 Runden.
- 2.000 zusätzliche taktische Duelle: 76.958 Aktionen, durchschnittlich 19,51 Runden; 45 endliche Remis (2,25 %); 980 Siege links, 975 rechts, Score links 50,125 %. Insgesamt **843.230 ausgeführte Spielaktionen**.
- Null verletzte geprüfte Invarianten: begrenzte Ressourcen, Kampf- und Wiederbelebungsgrenzen, maximal eine protokollierte Aktion pro Einheit und Runde. 69 vollständige, zusätzliche Vergleichskämpfe zur Überprüfung identischer Zustände mit bzw. ohne reine Bewertungs-Memoisierung.
- Ausrüstung mit Fluch erreichte im kontrollierten Vergleich 49,89 % Score, Paktträger gegen Vergleichscharaktere ohne Pakt 53,94 %. Einzelduell-Ausreißer und die derzeit eingeschränkte KI-Auswahl taktischer Optionen sind im Detailbericht ausdrücklich dokumentiert; sie sind kein Beweis für Schwächen oder Überlegenheit derselben Rollen als Teammitglieder.

[Ausführlicher Balancing-Bericht](DEAD-MANS-FRONTIER-BALANCE.de.md) und [maschinell auswertbare Rohdaten](dead-mans-frontier-balance.json).

### Modulübergreifende Regressionstests

**503 unterschiedliche pytest-Prüfungen erfolgreich (502 im vollständigen 3-Shard-Lauf, eine veraltete Testannahme gezielt korrigiert und erfolgreich wiederholt).** Die drei Shards: 173 bestanden; 152 bestanden; 177 bestanden und eine fehlgeschlagene Altannahme. Die alte Chronikprüfung nahm fälschlich an, dass außer Ascendant und Ashes of Humanity alle anderen Module die Chronik deaktiviert hätten. Die neue Welt aktiviert dieses bestehende System ausdrücklich; die Altprüfung wurde auf reine Legacy-Module eingeschränkt und bestand die gezielte Wiederholung. Die drei Registry-/Isolationsprüfungen der neuen zwölf-Welten-Registry bestanden zusätzlich im separaten Wiederholungslauf. Die einzige gemeinsame Warnung in den Shards betrifft eine veraltete AnyIO-Typalias-Verwendung im Starlette-Testclient, kein Testfehler.

Die abschließenden HTTP-, Chromium-, Installer-, Migrations-, Packaging- und Audit-Ergebnisse sind oben separat ausgewiesen. Die vollständige Regression dauerte rund 20 Minuten bei gleichzeitig laufenden Simulationen.
