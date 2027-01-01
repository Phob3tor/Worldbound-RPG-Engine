# Worldbound RPG Engine 1.8.0 – Testbericht

## Testumfang

Wild Dominion ist das zehnte Modul. Die Neuerungen (Anatomie, Größe, Bewegungsarten, Lebensräume, natürliche Anpassungen, Mononyme und Bestiarium) sind optional und datengetrieben. Die Prüfungen trennen pure Inhaltsvalidierung, Engine-Tests, echte lokale HTTP-Anfragen, Oberflächentests und echte KI-Inferenz. Simulationsfälle werden nur gezählt, wenn der serverseitige Kampfkern tatsächlich einen Kampf bis zum Abschluss verarbeitet hat.

## Verifizierte Inhalts-, API- und Integrationstests

- **Migration 1.7.0 → 1.8.0:** reale SQLite-Datenbank aus dem ausgelieferten 1.7.0-Archiv, mit neun verschiedenen alten Welten. Neun Profile samt Charakteren, privaten/geteilten Medien, Attributspotenzial, Einstellungen, Ausrüstung, aktiven Kämpfen und Ashes-Siedlungszuweisungen geprüft. Profile anschließend erneut exportiert/importiert. SQLite-Integrität und automatisches Migrationsbackup bestanden.
- **Rückwärtskompatibilität über HTTP:** alle neun bisherigen Weltmodule mit real laufendem Backend und HTTP-Mock für ComfyUI; registriert, generiert, gekämpft und Spielkataloge abgerufen. Persistentes Auto-Farming, Ashes-spezifische Siedlung sowie politische Zugehörigkeit in Galactic Dominion geprüft. Alle neun Durchläufe beendet.
- **Modulentwickler:** aktualisiertes, separates Lantern Frontier Template validiert; über tatsächliche TestClient-HTTP-Routen Figur angelegt, Anatomie und Bestiariums-Fortschritt geprüft, Profil exportiert.
- **Mononyme:** gezielte Tests zur optionalen Einzelname-Generierung, Bewahren der alten Namensregeln und Ausschöpfung eines benutzerdefinierten Namenspools bestanden.
- **Tierinhalt:** 16 Gruppen, 311 Varianten, 273 Taxa; reale Arten und Rassen, keine vom Spiel erfundenen Tierrassen. Die Datenprüfung überprüft die Struktur und Querreferenzen, nicht die vollständige zoologische Literatur zu jeder einzelnen Variante.
- **Ausrüstungs- und Weltinhalt:** 4.976 Kombinationen aus Variante und natürlichen Slots und 622 gezielt erzeugte Anpassungen gegen zugelassene Slots geprüft; 80 Basistypen. 16 Bossbegegnungen, 8 Raids, 158 Begegnungen sowie 12 Expeditionen strukturell validiert.

- **Wild-Core:** 311 reale Figurengenerierungen, 6.220 Varianten-Klassen-Kombinationen, 442 tatsächliche Fähigkeits-/Passiv-Ausführungen, 2.056 lokal definierte Mononyme. 442 eindeutige mechanische Signaturen beziehungsweise 439 qualitativ unterschiedliche Strukturen, 48 Zustände und 36 Instinktbäume.
- **Rang:** gepaarte Seed-Tests für Beagle, Löwe, Elefant und Igel prüfen exakt identische Rangziehungen über 120 Seeds; beide Extremränge sind für diese Taxa möglich. Der reale HTTP-Test hat einen Beagle von Rang 1 über fünf Aufwertungen auf Rang 6 entwickelt. Rank, Taxon, Anatomie, individuelle Merkmale und Potenzial bleiben konsistent.
- **Wild-HTTP:** 16 Gruppen erzeugt, sieben Kampfmodi (Arena, Kampagne, Boss, Raid, Tower, Survival, Training) beendet, persistentes Auto-Farming, einmalig abholbare Bestiariumsbelohnung, Erhalt des historischen Fundes nach endgültigem Löschen, ZIP-Profiltransfer, Kontentrennung und zehn Startmarken im Progression-Modus geprüft.
- **Anatomie:** tatsächlicher HTTP-Test für Rangunabhängigkeit, Klassen- und Bewegungsfilter, persistente Habitat-Kampf-Snapshots, kontrollierte Flug-/Rückzugsmechanik, kompatiblen Loot und ZIP-Restaurierung. Alle 311 Varianten entsprechen ihren erlaubten Klassen. Nach der präziseren Slotzuordnung für Primaten und Schweine erneut 5/5 Weltinhaltstests bestanden (4.976 Slotkombinationen und 622 gezielte Anpassungswürfe).
- **Bildgenerierung:** alle 311 Varianten liefern arttypische positive Prompts, mit 20 dimorphen Varianten und Stil/LoRA-Komposition. Über einen separat laufenden HTTP-ComfyUI-Mock tatsächlich 16 Gruppen rekrutiert (32 Text-/Bildphasen), JPEG 256×256 geprüft, Beagle Anime- und Boss-Preview sowie acht gemeinsame Assets (Lebensraum, Logo, Anpassung, Token-, Fähigkeits-, Status-, Klassen- und Tiergruppen-Icons) abgeschlossen. 21 kombinierte Bild-/Altmodul-Tests bestanden. Keine Mock-Bilder werden als echte KI-Kunst mitgeliefert.
- **Bestiarium:** 2/2 API-Tests bestanden, Entdeckungsfortschritt, bekannte Fähigkeiten, archivierte Exemplare, Übertragung an ein zweites Profil und Deduplizierung der Exemplare.
- **Chromium, Wild Dominion:** echte Browserprüfung der Mononym-Erstellung, anatomischer Charakteransicht, legaler Slots, Mock-Porträt, Roster- und Beagle-Filter, Bestiariumsuche/filter, Fähigkeiten, Belohnung, Collection Gallery-Verknüpfung; mobiler Viewport 430px ohne Überlauf, deutsche und französische UI-Fallbacks. Keine Browser-Seitenfehler. Produktionsbuild (TypeScript + Vite) bestanden; Vite meldet lediglich einen größeren JS-Chunk.
- **Chromium, Altmodule:** Browser-Multimodul-Test mit Original, Modern Horror, Arena of Empires und Galactic Dominion bestanden: zehn Modulkarten, getrennte Konten, alte UI-Texte, Klassen-/Fähigkeitsgrenzen, Abbildungen und gemeinsame Vorschauen, kein externer Request und keine JavaScript-Fehler. Der erste Lauf erhielt unter hoher paralleler Testlast ein Mock-Timeout beim Klassenicon; der Wiederholungslauf nach Ende der Simulation bestand ohne Produktcodeänderung.
- **Paket-Vorprüfung:** alle sieben Archive entpackbar/CRC-geprüft und vollständige Rekonstruktion des neuen Komplettpakets durch das Update-Overlay gegen die tatsächlich ausgelieferte 1.7.0-Version. Die vorhandenen Workflow-Dateien bleiben byte-identisch.

## Kampfsimulation: Ergebnis

**10.000 vollständige Engine-Kämpfe**, 4.766 verschiedene Aufstellungen, 6.045 konkrete Charakterprototypen, 708.763 Aktionen. 3.736 × 1v1, 4.068 × 2v2, 1.864 × 3v3, 332 × 5v5. 334,3 s reine Simulation, fünf Prozesse, zusätzliche 194,1 s Vorbereitung. Alle Kämpfe beendeten sich; 266 Remis (2,66 %) an der regulären 45-Runden-Grenze. 343 der 351 aktiven Skills wurden durch die KI eingesetzt, alle 351 waren tatsächlich in Loadouts; acht selten/nie ausgewählte Fertigkeiten werden im Bericht identifiziert. 91 passive Fähigkeiten wurden nicht als eigene aktive Aktionen gezählt.

- Mythischer Beagle gegen gleichrangige größere Tiere: 58 Siege, 52 Niederlagen, 90 Remis (200 Kämpfe, Score 51,5 %). Gegen epische größere Tiere: 100 Siege aus 100.
- Zusatzkontrolle mit gleichrangigem, gleichklassigem und voll entwickeltem Afrikanischem Buschelefanten: Beagle 12/40 Siege, 10 Niederlagen, 18 Remis; Jack Russell Terrier 16/40 Siege, 8 Niederlagen, 16 Remis.
- Flugseite 47,92 % Score bei 600 kontrollierten Kämpfen; in 200 zusätzlichen gleichgroßen, gleichklassigen Flug-/Bodenvergleichskämpfen 58,5 %. Giftseite 45,17 % in 600 Vergleichskämpfen. Kein Indiz für systematisch unfaire Flug- oder Giftmechanik in dieser Stichprobe.
- Kontrollierte Synergien erhöhen den Spezialistenteam-Score um 0,75 Prozentpunkte (400 Kämpfe je Arm); ein einzelner beobachteter Stat-Modifikator lag maximal bei 0,091.
- Die kontrollierten Klassenwerte sind nicht vollständig ausgeglichen: Survivor/Guardian/Endurance Hunter schneiden am stärksten, Scout/Trickster am schwächsten ab. Lategame-Ausdauerduelle haben deutlich mehr Remis; zusätzliche gleichklassige Teamkontrollen und KI-Gewichtungen für Support-Fertigkeiten sind sinnvolle Folgetests. Keine pauschalen Balance-Änderungen ohne neue Messungen.
- 57 Vergleichskämpfe bestätigten vollständige Zustandsäquivalenz zwischen unverändertem Kampfkern und kurzlebig memoisiertem Simulationsharness; nur Zeitstempel ausgeklammert. Vorab 200 separate Rauchtest-Kämpfe sowie 280 zusätzliche Kontrollen (200 Flug/Boden; 80 Hund/Elefant) sind nicht in den geforderten 10.000 enthalten.
- Zwei während der eingefrorenen Hauptsimulation präzisierte Metadaten (natürliche Herkunft, Klauen/Haut-Slots bei Primaten/Schweinen) wurden auf 30 konkreten Varianten separat gegen den Snapshot getestet: gleiches Rank-/Klassen-/Talentprofil, identische Kampfstats und identische initiale Kampfeinheiten bis auf die beiden Metadatenfelder; alle drei in der Simulation verwendeten Anpassungsslots unverändert kompatibel. Keine nachträglichen Kampfwertänderungen.

Vollständiger Detailbericht: [Wild Dominion Balancing](WILD-DOMINION-BALANCE.de.md) sowie [maschinenlesbare Messwerte](wild-dominion-balance.json).

## Regressionen der Python-Suite

Die drei separaten Testinstanzen führten insgesamt 444 Fälle aus (116 + 159 + 167 zunächst bestanden, zwei Fehler in einem Legacy-Template-Skalierungstest). Der erste Fehler entstand, weil dieser **absichtlich speziesfreie** 1.1-Testfixture seit 1.8 das opt-in Anatomie-Beispiel mitkopierte, aber die benötigten Speziesprofile entfernte. Der zweite war ein kaskadierender Registry-Cachefehler aus diesem Test. Der Testfixture deaktiviert nun, wie vorgesehen, auch die beiden speziesabhängigen Systeme. Beide betreffenden Tests wurden in neuer Testinstanz erneut ausgeführt und bestanden (2/2). Die eigentliche Skalierungsprüfung mit 5 bzw. 50 Klassen blieb unverändert. Damit sind sämtliche 444 Fälle nach Fehlerbehebung bestanden. Die neue Wild-Core- und Bildsuite sowie die zusätzliche Snapshot-Gleichheitsprüfung wurden separat auf aktuellen Definitionen erneut ausgeführt und bestanden (8/8 in 52,97 Sekunden). **Damit 452 unterschiedliche Pytest-Fälle bestanden**, einschließlich der zwei gezielt korrigierten Testfixtures. Die separaten HTTP-, Chromium-, Upgrade- und Kampfsimulationen werden nicht als Pytest-Fälle doppelt gezählt. Alle zehn Module wurden nach den letzten Änderungen noch einmal strikt validiert (10/10).

## Reproduzierbarkeit

Alle Befehle im Engine-Hauptordner; für die Tests muss die Projekt-Python-Umgebung eingerichtet sein. Niemals eine produktive Datenbank als Testumgebung verwenden.

```bash
PYTHONPATH=backend UD_DATA="$(mktemp -d)" .venv/bin/python scripts/validate_modules.py
WB_TEST_SHARDS=3 bash tests/run_worldbound_180_regressions.sh
bash tests/run_worldbound_180_upgrade.sh
bash tests/run_worldbound_170_http.sh
bash tests/run_worldbound_180_http.sh
```

Der Upgrade-Test setzt das original ausgelieferte 1.7.0-Archiv voraus. HTTP-Tests verwenden ausschließlich temporäre Testdaten. Die Simulation und ihre Methodik werden in `WILD-DOMINION-BALANCE.de.md` dokumentiert.

## Testgrenzen

In der Entwicklungsumgebung war keine Docker Engine und keine RTX-GPU für FLUX oder ein lokales LLM verfügbar. Die HTTP-Kommunikation, das Datenformat, Promptzusammensetzung und Speicherung von JPEG-Testbildern werden mit einem separaten ComfyUI-Mock geprüft. Das ist keine Aussage zur tatsächlichen Bildqualität, VRAM-Auslastung, Modell-Kompatibilität oder Qualität echter LLM-Biografien. Ein abschließender Start per Docker Compose und Test mit eigener 4090/ComfyUI-Installation sind beim Anwender erforderlich. Der unveränderte Standardport ist 61984.
