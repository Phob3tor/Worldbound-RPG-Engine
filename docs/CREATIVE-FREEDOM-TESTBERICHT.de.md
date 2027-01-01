# Worldbound RPG Engine 1.20.0 – Creative Freedom: Testbericht

**Stand:** 1. Januar 2027 · Engine 1.20.0 · 21 bestehende Welten · keine neue Welt · Port 61984.

## Abnahmeumfang

Dieses Update betrifft die profilgebundenen Custom-Regeln und die Generierung. Es ist **kein** globales Balancing-Update. Verbindliche Charakterwerte, Kampfregeln, Kampagnen, Fähigkeiten, Ausrüstung, Moduleinstellungen und bestehende Bilder werden grundsätzlich beibehalten; nur ausdrücklich gewählte Custom-Regeln ändern die künftigen Spielabläufe eines Custom-Profils. Alle Tests wurden mit temporären, synthetischen Konten, Datenbanken, Bildern und Workflows durchgeführt.

## 1. Custom Game und Persistenz

- 13 fokussierte Custom-Game-Tests: Validierung (auch Dezimalwerte und 0/100), Regelrevisionen, Modi, Pity, einmalige Starterressourcen, Import/Export und Isolation.
- **12.600.000 tatsächliche, deterministisch gesäte Rangwürfe**, 100.000 je Tokenart und Modul, sechs Tokenarten in 21 Modulen. Null- und Hundert-Prozent-Grenzen exakt, gemischte Verteilungen innerhalb sechs Standardabweichungen; die periodischen Pity-Grenzen wurden gesondert geprüft.
- 10 fokussierte Custom-Kampf- und Belohnungstests; weitere 32 gezielte Legacy-Tests. Aktive Kämpfe, Raid-Stufen und Farming-Serien behalten die ursprüngliche Regelrevision; nichtbelohnende Übungen bleiben nichtbelohnend. Einmalige Auszahlungen, konfigurierbare bedingte Chancen, Mengen, Multiplikatoren, Kosten und Fortschritt geprüft.
- Tatsächliche HTTP-Integration: 100 % Standard → Rang 6, nach bezahltem und gescheitertem Auftrag Änderung auf Rang 1, anschließende Wiederholung mit ursprünglichem Rang, Seed und Fakten; keine doppelte Abbuchung. Ungültige Regeln abgewiesen, Reset ohne erneute Startprämie und ohne Löschen des Spielstands.
- Tatsächliche Chromium-Prüfungen: Registrierung mit Custom-Regeln, Änderungen erst nach explizitem Speichern, Vorschau, Dezimalwerte, effektive Pity-/Token-Chancen, vollständiger Preset-Import/-Export, Regelreset ohne Verlust von Ressourcen, Profil- und Regelrevision, schmale mobile Ansicht ohne horizontales Überlaufen. Die Benutzeroberfläche verwendet die tatsächlichen Serverantworten; externe Netzverbindungen wurden nicht benötigt.
- Separater portabler Custom-Profil-Test über HTTP: Export/Import erhält historische Aufträge und Regeln, ersetzt die Starterzuteilung des Zielprofils, verhindert Duplikate und lehnt wechselnde Modi oder Welten ab.

**Reproduzierbarkeit:** `tests/audit_custom_game_120.py`, [statistische Rohdaten](custom-recruitment-120-audit.json), `tests/test_custom_game_120.py`, `tests/test_custom_combat.py`, `tests/run_custom_game_120_http.sh`, `tests/run_custom_game_recruitment_browser.sh`, `tests/run_creative_freedom_browser.sh`, `tests/freedom_custom_portable.py`. Siehe auch [Custom Game](CUSTOM-GAME.de.md) und [Kampfregeln](CUSTOM-COMBAT.de.md).

## 2. Bildgenerierung und Alter

- Alle 21 Module besitzen explizite Altersverteilungen. Tatsächliches Alter, sichtbare Altersgruppe, Lebensphase und nichtmenschliche/materialbasierte Erscheinung werden getrennt behandelt. Vorhandene Charaktere und gespeicherte Altersangaben wurden nicht neu ausgewürfelt.
- 128 fokussierte Portrait-/Graph-/Kompatibilitätsprüfungen im integrierten Entwicklungsstand bestanden. Spezies, Klasse, Form, sichtbare Anatomie, individuelle Merkmale und LoRA-/Stilpräferenzen geprüft; insbesondere nichtmenschliche Tier-, Mikro-, Geist-, Konstrukt-, Medien- und Digitalformen, explizite negative Workflow-Eingänge sowie LoRA-Mapping. Sieben zusätzlich erkannte Legacy-Portraitregressionen wurden korrigiert und erneut erfolgreich geprüft; der abschließende gezielte Lauf bestand 27 Fälle.
- 28 abschließende Assettests bestanden: tatsächliche vollständig zusammengesetzte Workflow-Inputs aller 21 Welten, 512 einzigartige Präsentationen der 256 Microcosmos-Formen, drei spezielle Artefakt-Workflows sowie die Arena-, Embers- und Grand-Debate-Regressionen. Inhalt, Materialien, Komposition, Epoche und kulturelle Erscheinung geprüft; keine Spielwirkung durch die Texte.
- 40 repräsentative Charakter-Graph-Beispiele und 105 tatsächliche Item-/Icon-/Szenen-/Portrait-Graph-Beispiele exportiert, ergänzt durch eine Modulmatrix.
- 22 gezielte zusätzliche Tests für Deployment, Art Rules, private und globale Kunst bestanden. HTTP-Integration der Art Rules: exakte Auswahl der Bildziele, Filter nach bestehender Prompt-Version und Subtyp, installierte vs. profilgebundene Regel, Vorschau und Bestätigung, manuelle Bilder und ursprüngliche Varianten geschützt. Der Prompt Inspector im realen Browser zeigt die tatsächlichen Workflowwerte an.
- Vorherige und neue Prompt-Versionen sind unterscheidbar. Bei fehlender alter Metadatenlage wird nicht behauptet, den ursprünglich verwendeten Prompt zu kennen; ein rekonstruierter Legacy-Vergleich wird als solcher behandelt. Im Update wird keine Bulk-Generierung automatisch gestartet.

**Belege:** [Portraitarchitektur](CREATIVE-FREEDOM-PORTRAITS.md), [Portraitbeispiele](CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.md) ([JSON](CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.json)), [Modulmatrix](CREATIVE-ASSET-AUDIT.de.md), [Assetbeispiele](CREATIVE-ASSET-EXAMPLES.md) ([JSON](creative-asset-examples.json)); `tests/test_creative_freedom_identity.py`, `tests/test_creative_asset_prompts.py`, `tests/art_rules_http.py`.

## 3. Lokale narrative KI

- 20 abschließende fokussierte Tests für alle 21 Weltkontexte, JSON-Schemata, die vorhandene LLM-Integration und Beziehungen bestanden.
- 71 gleiche synthetische Ausgangszustände, gleiche Workflows/Modelle: insgesamt 331.331 → 295.929 Zeichen (−10,69 %, **keine Tokenmessung**); verbindliche Kontextdaten erhalten, redundante visuelle Angaben reduziert. Keine Behauptung, dass allein die kürzere Länge bessere Modellantworten garantiert.
- Tatsächliche HTTP-Integration mit separat laufendem ComfyUI-Mock: erstes beschädigtes JSON, Wiederholungsversuch, französischer Fallback, fehlgeschlagene italienische Regeneration ohne Verlust der bisherigen Biografie, Beziehungen und Chronik aus dokumentierten Spielereignissen; nichtmenschliche Formen. Der Custom Node akzeptiert auch das reine Beschreibungsschema.
- Verbindliche Spielwerte, Auszahlungen und auf Serverregeln beruhende Identität dürfen nicht von einer LLM-Antwort überschrieben werden.

Details: [Narrative Architektur](CREATIVE-FREEDOM-NARRATIVE.de.md), [71 Vorher-Nachher-Beispiele](freedom-narrative-examples.json).

## 4. Regression und tatsächliches Upgrade

Die unabhängige Regression verwendet die tatsächlich ausgelieferte v1.19.0-Source-ZIP, nicht eine rückdatierte Kopie neuer Dateien. 199 gezielte Regressionen auf dem gepackten Kandidaten (75 Spiel-/Progressionsfälle und 124 Bild-/LLM-/Portraitfälle) bestanden; eine veraltete reine Wortlaut-Assertion wurde semantisch angepasst und erfolgreich einzeln wiederholt. Alle **21/21** SQLite-Migrationen und portablen Profile bestanden. Es handelt sich um reale synthetische alte Spielstände einschließlich bezahlter Aufträge, tatsächlich gewonnener Kampagnenkämpfe, Teams, Inventar, Ausrüstung, Beziehungen, eigener gespeicherter LLM-/Artstyle-/LoRA- und Workflowpräferenzen; Datenbank-Backup und Integrität sowie 42 tatsächlich gespeicherte Profil-/Shared-Art-Graphkontexte geprüft. Als unabhängiger Vergleich werden 126 vorhandene Figuren, 63 tatsächlich simulierte Gefechte und 105 nichttextuelle ComfyUI-Graph-Eingänge mit identischen alten Zuständen verglichen. 113 mitgelieferte Artstyles sind unverändert. Diese Werte wurden nach den letzten semantischen Korrekturen am final eingefrorenen Runtime-Quellstand erneut exakt bestätigt. Kein Eingriff in das globale Balancing.

**21/21** weitere tatsächliche Chromium-Prüfungen auf migrierten Accounts: Anmeldung, Weltthema, Roster, vorhandenes Portrait, Dossier, Art Manager und die unveränderte Standard-Verteilung 65/30/5/0/0/0 %. Keine JavaScript-Ausnahme und keine externen Requests; alte Bilddatei-Hashes und Anzahl der Generation-Jobs blieben nach allen Besuchen unverändert. Tides of Fortune zusätzlich im 390px-Viewport geprüft.

Der vollständige Installer und das Update wurden als echte Archive auf temporäre Kopien einer Installation angewandt. Eigene Theme- und Workflowdateien, modifizierte Progressionsdaten, manuell bearbeitete Prompts, lokale `.env`, Spielstands- und Bilddateien sowie Modellcache werden beim verwalteten Update erhalten. In angepassten Manifesten und Generierungsdefinitionen werden nur fehlende neue optionale Felder ergänzt. Die ursprüngliche Fassung und Upstream-Datei stehen bei Konflikten im Backup zur Verfügung. Beim manuellen Entpacken zuvor selbst bearbeitete Quelldateien sichern und vergleichen.

Details: [unabhängiger Migrationsbericht](creative-freedom-regression-results.md), [126 echte Promptvergleiche](creative-freedom-before-after-prompts.json), [Update](UPDATE-1.20.de.md).

## 5. Grenzen und Zielsystem-Abnahme

- Produktionsbuild mit TypeScript und Vite erfolgreich. Der bereits bekannte Hinweis auf große JS-Chunks ist kein Buildfehler; eine größere Performance-Überarbeitung folgt in einem separaten Update.
- Das neue modulare Template wurde vom echten Modul-Registry-Loader erkannt.
- Der vollständige über viele alte Versionen gewachsene pytest-Monolith wurde aus Ressourcen- und Laufzeitgründen nicht bis zum Ende durchgeführt. Die Gesamtsuite umfasst 915 gesammelte Fälle. Ein vorläufiger Lauf vor den letzten Korrekturen enthielt eine fehlgeschlagene Assertion im Arena-Ausrüstungsprompt; diese wurde im gezielten Asset-Regressionslauf erfolgreich erneut geprüft. Gezielte Tests, erneute Prüfung erkannter Regressionen, unabhängige Migrationsläufe und tatsächliche Browserintegrationen bilden die ausgewiesene Abnahme. Die oben genannten Testzahlen überlappen teilweise und werden absichtlich nicht zu einer Gesamtzahl addiert.
- **Keine reale FLUX- oder LLM-GPU-Inferenz und kein Docker-Daemon auf Patricks Rechner wurden hier getestet.** Lokale Browser, tatsächliche HTTP-Backends und ComfyUI-Mock belegen Schnittstellen, Struktur, Auswahl und Datenintegrität, nicht die visuelle Qualität echter FLUX-Bilder. Auf der RTX 4090 empfiehlt sich zunächst eine Handvoll Testportraits (Vampir, Geist, nichtmenschliches Tier, Mikroform, TV-Puppe, sichtbares Cyberware-Implantat), ein Item, ein Token und ein Hintergrund. Erst danach beliebige ausgewählte bestehende Bilder freiwillig neu generieren.
- Vor dem Upgrade: Daten/Volumes, eigene Moduldateien und Workflows sichern. Keine Löschoption `docker compose down -v` verwenden. Bei installiertem lokalem `underworld_text`-Custom-Node dessen aktualisierte Version übernehmen und ComfyUI neu starten.
