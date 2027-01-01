# Worldbound RPG Engine 1.14.0 – Testbericht

## Gegenstand

Geprüft wird das eigenständige Modul The Grand Debate v1.0.0 und die
Kompatibilität mit Worldbound 1.13.0. Alle Zahlen in diesem Bericht sind
aus den tatsächlich ausgeführten Prüfungen abgeleitet. Fiktive
Debattenregeln sind keine formal vollständige Logiksoftware und kein
Modell wahrer philosophischer Überzeugungen.

## Modul und Wirkungsweise

- 12 Schulen, 30 Klassen, 540 unterschiedliche Fähigkeitsnamen und
  mechanische Signaturen (469 mit Debatteneffekten; 167 mit
  Argumentationsbeiträgen); 10 Argumenttypen, 11 kontextabhängige
  Fehlschlussbedingungen, 20 Themen, vier begrenzte individuelle Ressourcen (Evidence, Insight, Coherence, Focus).
- 50 Missionen/10 Kapitel, 16 historisch inspirierte fiktive Orte, acht
  zusätzliche Prüfungsorte, 161 fest definierte Diskussionspartner,
  16 herausragende Gegner, acht mehrstufige Symposien, 40 Tower-Ebenen, zwölf
  Reisen, 16 wiederholbare Diskussionsszenarien; sieben Begegnungsformate.
- 10 Akademieräume, 20 Manuskriptvorlagen, sieben mehrstufige Routen, 12
  Ausrüstungsslots, 96 Gegenstände, 36 Rezepte, 42 Talentbäume, 24 Traits.
  Akademie-Publikationen und Mentoring nutzen gedeckelte Boni.
- 14 Herkunftsregionen, 18 Berufe, weitere unabhängige narrative Achsen;
  302 eindeutige Vornamen, jeweils 29 regionale Namenszusätze und 40
  fakultative Beinamen. Geschlecht und Herkunft sind keine Stärke- oder
  Intelligenzmodifikatoren.
- 64 redaktionell recherchierte Referenzeinträge, 37 Quellen aus Stanford
  Encyclopedia of Philosophy, Internet Encyclopedia of Philosophy und APA.
  Kein vom LLM generierter Text wird als verifiziertes historisches Wissen
  ausgegeben. Fiktive Schriften sind sichtbar als fiktional gekennzeichnet.
- Neun Artstyle-Presets, 32 lokale SVG-Dateien, 1.583 gemeinsame nicht-
  gegnerbezogene Bildziele. Kompakte Portraits: 72 → 36 wiederverwendbare
  Portraits; gesamter Gegnerpool 249 → 213. Keine automatische Bildersetzung.

## Tatsächliche Upgrade- und Datensicherheitsprüfung

Das Skript `tests/run_worldbound_1140_upgrade.sh` extrahiert die tatsächliche
1.13.0-Veröffentlichung und nutzt zwei getrennte Python-Prozesse auf
einer temporären Kopie des Datenverzeichnisses. Die **15 vorherigen Module**
wurden aus diesem Datenbestand migriert. Jedes Konto behielt ID,
Charakterzustand, Werte, Traits, Potential, angelegte Ausrüstung, aktive
Begegnung, Bildbytes, persönliche Einstellungen und Zugang. Alle 15
portablen Profilpakete ließen sich erneut importieren. Sonderprüfungen:
Kostümvarianten, Siedlungszuweisungen, Kolonien, Traumtagebuch, Agentennetzwerk
und die neue Verwaltungsarbeitsorder der Version 1.13 (mit Mitarbeiter).
Globale Art-Operator-Einstellungen und Welt-Ausnahmen blieben unverändert.
SQLite-`integrity_check` war vor und nach Revision 0017 erfolgreich.
Keine echte lokale Nutzerdatenbank wurde angetastet. Die 15 alten Modulordner und vorhandenen Workflows sind zudem Byte für Byte mit dem Originalarchiv identisch.

## Separat ausgeführte Funktionsprüfungen

- 75 echte zusätzliche Debatten (50 gespiegelte Support/Offense-Begegnungen,
  25 kooperative Symposien mit vollständiger gemeinsamer Erkenntnis),
  7.487 Fähigkeitenaktionen, 821 abgeschlossene Ketten, sechs exakte
  deterministische Wiederholungen.
- 60 gespiegelte 3v3-Begegnungen mit gezielt ausgewähltem Stoischen Lehrer,
  skeptischem Prüfer und Stoischem Logiker: 24 Siege für das gemischte
  Team, 35 Siege für offensivere Teams, ein Unentschieden. 8.093 Aktionen,
  960 Ketten, drei deterministische Replays. Der Lehrer leistete sowohl
  Argumentdruck als auch Wiederherstellung.
- 45 tatsächliche alternative Zielbegegnungen (je fünf pro neun Zieltypen)
  erfolgreich; 437 Aktionen, 25 Ketten, fünf echte identifizierte und
  fünf korrigierte Fehlschlüsse, neun deterministische Replays.
- 19 fokussierte Debatten-Tests bestätigen u.a. korrekt bezahlte Ketten,
  alle elf Fehlschlussprädikate, Einmaligkeit von Prüfungen,
  Korrekturen und getrennte Publikums-/Logikwerte; kooperative Auflösung
  verändert HP nicht.
- 19 Art- und Portrait-Tests einschließlich aller 16 Module.
  FastAPI/ComfyUI-Mock über HTTP generierte und speicherte tatsächliche
  JPEGs in 128 × 128 bzw. 512 × 288 Pixeln; ein zweiter Account konnte
  geteilte Medien nutzen, aber private Portraits nicht lesen.
- Academy-Tests für reale Arbeitszuweisung, Mentorbeziehungen,
  Manuskriptfortschritt, portable Daten, Forschung und Fiktion-Trennung,
  Privateinstellungen, Zielrouten und gemeinsames Symposium.
- Szenarioprüfung umfasst alle festen Diskussionspartner, 40 Tower-Ebenen,
  Boss-/Raid-Konstruktoren und die ersten fünf realen Kampagnenmissionen
  inklusive einer vollständigen Argumentationskette und kooperativen
  Lösung. Stufenbelohnungen werden nicht doppelt vergeben.
- Kerninhalte: 90 repräsentative Aktionen aller 30 Klassen, vollständige
  mechanische Signaturen, keine direkt unbedingten Fehlschluss-Status.
- Intellektuelle Identität: 168 Schule/Herkunft-Kombinationen und 90
  Klassen/Geschlecht-Kombinationen, unveränderte Spielwerte bei
  demografischem Wechsel, kanonische Regionen, eigentümergebundener Zugriff,
  sichere Biografieregenerierung und portable Daten.

Details und Quellen: [Debattenregeln](DEBATE-RULES.de.md),
[Akademie](SCHOLARLY-ACADEMY.de.md),
[Identitäten](INTELLECTUAL-IDENTITIES.md),
[Art Direction](GRAND-DEBATE-ART.de.md). JSON-Berichte der
spezifischen Simulationen liegen neben diesem Bericht.

## Browser-, HTTP- und Hardwaregrenzen

Tatsächliche Chromium-Prüfungen mit gebautem Frontend und lokalem
FastAPI-Server:

1. Intellektuelles Dossier: zwei gleiche Generierungsseeds lieferten
   getrennte Namen, tatsächliche Akademie- und Mentorzuweisung erschien
   im Dossier; Herkunftsfilter funktionierte.
2. Debatten: die Benutzeroberfläche führte eine reale Argumentationskette
   aus, einschließlich eines ungestützten Schlusses, dessen Prüfung und
   Korrektur. Audience Influence und Shared Understanding waren getrennt.
   Resolve-Terminologie, 1:1-Dialog und gewaltfreie Animation überprüft;
   keine JavaScript-Fehler, keine externen Requests im finalen Lauf.
3. Akademie: Manuskript einem realen Gelehrten zugeordnet, Fortschritt
   gespeichert, Sitzung wiederaufgenommen, eine öffentliche Debatte
   tatsächlich abgeschlossen, geprüfte Stoizismus-Quelle und getrenntes
   fiktionales Archiv angezeigt. Die Mobilprüfung bei 390 px deckte ein
   Überlaufen durch lange Namensfelder auf; die korrigierten Styles wurden
   mit exakt 390 px Scrollbreite ohne Überlauf geprüft. Der danach erneut
   komplett gebaute Produktionsstand bestand den gesamten Browserablauf
   vom frischen Account bis zur mobilen Ansicht ohne CSS-Injektion.

Im ersten Build fiel die optionale Ressourcenanzeige bei einer
Argumentstufe ohne Kosten auf; der Zugriff wurde abgesichert und die
Debatten-Browserprüfung im korrigierten Produktionsbuild bestanden.

Die ComfyUI-Integration wurde mit dem tatsächlichen HTTP-Auftragssystem
und dem deterministischen Mock-Modus (weder echte FLUX- noch echte
LLM-Inferenz) geprüft. Das ist kein Test der realen Bildqualität.
**Nicht ausgeführt:** echte CUDA/RTX-4090-Inferenz, GPU-Modellwechsel
und vollständiger Docker-/Windows-Installer-Start auf Patricks Hardware.
Konfiguration, bestehende Workflows, Docker-Dateien und Installer
sind kumulativ enthalten. Vor einer produktiven Aktualisierung sollten
eigene Profile und der Datenordner gesichert werden.

## 10.000 tatsächliche automatisierte Debatten

Der reproduzierbare Test `tests/balance_grand_debate.py` lief mit Seed
1142027, 360 echten aus den Moduldaten erzeugten Charakterprofilen
(30 Klassen × drei Profile × vier Entwicklungsstufen). 5.000 zufällige
bzw. gezielt zusammengesetzte Begegnungen wurden jeweils gespiegelt.
Es wurde keine Siegchance geschätzt: jede Begegnung durchlief die
Kampf- und Debatten-Schleife bis zum terminalen Zustand. Die Testversion
mit reinem Berechnungscache für AI-Scores und initiale Einheiten wurde
gegen ungecachte Ergebnisse auf exakte Deterministik geprüft.

| Ergebnis | Anzahl |
|---|---:|
| Abgeschlossene Begegnungen | 10.000 |
| Ausgeführte Fähigkeitsaktionen | 1.071.347 |
| Vollständige Argumentationsketten | 140.044 |
| Geprüfte Teilbeiträge | 712.192 |
| Siege A / B | 4.857 / 4.809 |
| Unentschieden (Rundenlimit) | 334 |
| Durchschnittliche Rundenzahl | 30,22 |
| Fehler an Ressourcen-, Ketten- oder Zustandsgrenzen | 0 |

45 Runden als festes Testlimit: alle 10.000 Encounter endeten.
Beide Seiten hatten eine nahezu gleiche Gesamtsiegquote, aber Klassen
und Teamkombinationen unterscheiden sich deutlich. Es gab 520k+ tatsächliche
Debatten-Ressourcenänderungen, die Validierung prüfte alle individuellen
Ressourcenobergrenzen, die getrennten Audience-/Shared-Limits und jede
abgeschlossene Kette auf ihre geordnete Stufenfolge.

| Teamstratum (gespiegelte Fälle) | Erstes Team | Zweites Team | Remis |
|---|---:|---:|---:|
| Zufällige Teams | 3.815 | 3.963 | 222 |
| Zufällige Stoiker/Skeptiker/Lehrer-Zusammenstellung | 135 | 365 | 0 |
| Unterstützung plus offensiver Charakter gegen zufällige Teams | 440 | 448 | 112 |
| Überwiegend Unterstützung gegen reine Offensive | 83 | 417 | 0 |

**Balancingbefund:** Komplementäre defensive und offensive Rollen sind
konkurrenzfähig; im separaten, gezielt aufgebauten Team aus stoischem Lehrer,
Skeptiker und stoischem Logiker waren es 40 % Siege gegen starke aggressive
Teams. Unkuratierte rein defensive Teams verlieren hingegen oft. Die
aggregierten Klassensiegquoten reichen von 29,5 % (Mediator) bis 72,8 %
(Analogy Master), insbesondere wegen vieler 1:1-Begegnungen. Das ist kein
perfektes Balancing; Support- und Mentorklassen bleiben in Mehrpersonen-
und kooperativen Begegnungen wirksam. Die 45 strikten Alternativziele
und 30 kooperativen Testauflösungen wurden separat erfolgreich absolviert.
Fehlschlüsse wurden im Standardwettstreit von der Auto-KI vermieden;
ihre Entstehung, Identifikation und Begrenzung wurden in gezielten
echten Aktionen separat geprüft. Sämtliche Zahlen sind in
`docs/grand-debate-balance.json`,
`docs/debate-complex-stress.json`, `docs/debate-mixed-balance.json`
und `docs/debate-objectives-stress.json` enthalten.

Die 10.000 Begegnungen wurden mit explizitem Thema, Format und
Kooperationsparameter ausgeführt. Während der langen Ausführung hinzugefügt
wurden ausschließlich Defaults für Szenen ohne diese Angaben (24
Szenen-Zuordnungen), keine Regel-, Effekt- oder KI-Mathematik. Separate
Tests bestätigten, dass explizite Einstellungen unverändert Vorrang
haben, und ein realer dreistufiger Symposium-Lauf prüfte die neuen Defaults.
Der Katalog-Hash im Bericht dokumentiert die für den Lauf geladene Version.
Der Laufzeitwert von rund 27,8 Minuten ist abhängig von parallel laufenden
Regressionstests und nicht als Benchmark der Spielhardware gedacht.

## Gesamte Regression und Freigabe

Die vier isolierten Vollsuite-Shards deckten 633 unterschiedliche Tests
aus 133 Dateien ab (188, 175, 135, 135). In einem früh gestarteten
Shard fielen zwei Modulregistrierungstests auf, da er noch den
Engine-Code vor den optionalen Szenen-Defaults geladen hatte, während
sein Registry-Test die zwischenzeitlich aktualisierten Moduldateien
kopierte. Die zwei Fälle wurden im finalen Engine-/Datenstand zusammen
mit allen neuen Mechaniken erneut ausgeführt und bestanden. Der finale
Zusatzlauf umfasste 38 Tests (einschließlich sechs überlappender
Registry-/Identitätstests), davon 32 zusätzliche Fälle aus vier Dateien.

**665 eindeutige Testfälle erfolgreich** (633 + 32, überlappende
Wiederholungen nicht erneut gezählt). Kein ungelöster Testfehler.
Ergänzende unabhängige HTTP-/Chromium- und Simulationsläufe sind oben
getrennt aufgeführt. Die Starlette/AnyIO-Deprecation-Warnung sowie die
Vite-Bundlegrößenwarnung blockierten keinen Test und keinen Build.

Reproduktion (Linux, Projektordner, installierte Testabhängigkeiten):
```bash
bash tests/run_worldbound_1140_regressions.sh
bash tests/run_worldbound_1140_upgrade.sh ../Worldbound-RPG-Engine-v1.13.0.zip
PYTHONPATH=backend .venv/bin/python tests/balance_grand_debate.py --pairs 5000 --profiles-per-class 3 --workers 6
```

Die sieben Auslieferungsarchive enthalten ausschließlich Projektquellen
und Dokumentation. Das Update-Overlay wird beim Packaging gegen das
ursprüngliche 1.13.0-Archiv auf bytegenaue Rekonstruktion des
Komplettpakets geprüft; alle 15 bisherigen Modulordner und bestehenden
ComfyUI-Workflows bleiben unverändert.
