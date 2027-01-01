# Carnival of Shadows – Kampfsystem

Der Kampf benutzt die bestehende Worldbound-Engine mit ausschließlich optionalen, datengetriebenen Erweiterungen. Das Modul stellt 540 Klassenfähigkeiten bereit (18 pro Klasse), darunter aktive, passive, reaktive und zwei Abschlussfähigkeiten pro Klasse. 30 Berufssignaturen haben eigens entworfene Aktionen. 42 Talentbäume (30 Klassen und 12 Gesellschaften) bieten Wahlmöglichkeiten, nicht ausschließlich Schadenswerte. Ein optionaler besonderer Skill je Klasse setzt außerdem eine kompatible Gesellschaft voraus.

## Ressourcen

| Ressource | Funktion |
|---|---|
| Ausdauer (Stamina) | Regenerierende Energie für körperliche und akrobatische Klassen. |
| Fokus (Focus) | Regeneriert pro Runde; erlaubt präzise, technische oder unterstützende Aktionen. |
| Applaus (Applause) | Wird durch unterschiedliche tatsächliche Aktionen aufgebaut. Die Vorlieben des aktiven Publikums und die Künstlerklasse beeinflussen den Zuwachs. |
| Spannung (Suspense) | Wird durch normale Aktionen und Vorbereitung aufgebaut. Finale verbrauchen Spannung und Applaus, sodass beide Ressourcen taktisch unterschiedlich sind. |
| Bühnenpräsenz (Stage Presence) | Regeneriert pro Runde; komplexe Aktionen verbrauchen sie. Geringe Präsenz mindert Präzision und Resistenz, deaktiviert aber niemals die Basisaktion. |
| Arkane Energie (Arcane Energy) | Für übernatürliche Klassen und ausgewählte Existenzformen. |
| Mechanische Energie (Mechanical Energy) | Für technische und mechanische Klassen sowie Automaten. |

Pools starten und regenerieren mit festen Daten, haben absolute Obergrenzen und ersetzen nicht die Aktionspunkte. Kein LLM entscheidet über ihre Werte. Alle Figuren besitzen Fokus, Applaus, Spannung und Bühnenpräsenz; zusätzliche Pools werden durch Klasse oder Existenzform gewährt. Eine wiederholte identische Fähigkeit innerhalb zweier Spielrunden kostet Applaus, Zusatzaktionen und Beschwörungen erzeugen keinen normalen Publikumszuwachs. In der Stille ist der positive Zuwachs um eins verringert.

## Bühne und Zuschauer

Acht Publikumstypen haben unterschiedliche Vorlieben für Künstler und Effektarten. Die Bühne wechselt in 29 Szenen zu sechs endlichen, bei Runden 1, 4, 6, 10, 14 und 18 beginnenden Phasen. Zwölf Bühnenzustände haben eine Grundregel für beide Teams und eine zweite, kleinere Regel für genrekompetente Akteure. Maximal zwei Regeln gleichzeitig, bis zu vier Runden je Aktivierung, höchstens drei Aktivierungen je Regel. Bühne, aktive Regeln, Publikumsprofil und die individuellen Ressourcen stehen direkt im Kampf-Interface. Die gemeinsame Publikumsanzeige ist der Durchschnitt der ursprünglichen Kämpfer, nicht ein zusätzlicher unendlicher Pool.

## Illusionen, Masken und Status

Die acht Schadensarten sind Physical, Arcane, Illusion, Shadow, Spectral, Mechanical, Psychic und Radiant. 42 Statusdefinitionen enthalten echte Modifikatoren, kurze Zustände oder begrenzte reaktive Effekte. Kontrollfähigkeiten benutzen Abklingzeiten und die existierende Stun-Resistenz. Sechs Teamkombinationen reagieren auf vorherige Statusanwendungen, verbrauchen das auslösende Statusmerkmal und können nicht rekursiv ausgelöst werden.

Sechs temporäre Beschwörungsvorlagen (Spiegelbild, Marionette, Uhrwerkassistent, Schattenfigur, lebende Maske und Laternengeist) haben zwei Runden Lebensdauer, maximal drei gleichzeitige pro Seite, eine pro Besitzer sowie insgesamt höchstens acht pro Seite und zwei pro Besitzer. Sie verschwinden beim Tod des Besitzers und besitzen ihre eigenen begrenzten Effekte. Sie sind keine rekrutierbaren Figuren. Mimic kann ausschließlich zuvor zugelassene einfache Aktionen kopieren (keine Beschwörung, keine weitere Kopie, keine Zusatzaktion, kein Ultimate). Formwechsel dauern zwei Runden und ändern nur begrenzte Spielwerte sowie vorhandene passende Darstellungen. Persönlich generierte Portraits werden dabei nicht durch fremde Gesichter ersetzt. Zusätzliche Maskenfähigkeiten stehen ausschließlich über eine serverseitig gebundene Kabinett-Maske bereit; sie werden nicht dauerhaft erlernt.

## Reproduzierbare Tests

Die drei separaten Testarten sind:
- `PYTHONPATH=backend .venv/bin/python -m pytest tests/test_carnival_combat.py` – fokussierte tatsächliche Kampf- und Zielprüfungen, Replay und ungültige Daten.
- `PYTHONPATH=backend .venv/bin/python tests/probe_carnival_abilities.py` – alle Klassenfähigkeiten.
- `PYTHONPATH=backend .venv/bin/python tests/stress_carnival_stages.py` – sechs Bühnenphasen je Szene; künstlich erhöhte Lebenspunkte ausschließlich in isolierten Stresstests.
- `PYTHONPATH=backend .venv/bin/python tests/balance_carnival.py` – 10.000 vollständige normale serverseitige Kämpfe; die Auswertung trennt Klassen, Rollenstrata, Ränge, Gruppengröße und Szene.

Die Testausgaben sind von Simulationen einer GPU-Bildgenerierung unabhängig. Keine zusätzlichen Abhängigkeiten oder externen Dienste werden für Kampfregeln benötigt.

## Gemessene Ergebnisse (eingefrorener Stand)

- **10.000 vollständige normale serverseitige Kämpfe**, 687.070 tatsächlich ausgeführte Fähigkeiten, 540 legal generierte Figuren über 30 Klassen, 14 Existenzformen und sechs Ränge. Durchschnitt 21,40 Runden; 5.286 Siege A, 4.669 Siege B und 45 Unentschieden am Rundenlimit (0,45 %).
- 56.270 Bühnenwechsel, 117.070 Regelaktivierungen, 230.850 Publikumsreaktionen, 3.795 Beschwörungen, 5.549 Kopiereffekte, 2.588 Formwechsel und 3.886 begrenzte Zusatzaktionen. Die sechs Szenengefahren wurden 47.548-mal tatsächlich angewandt.
- In den 8.000 gespiegelten zufälligen Kämpfen: 4.094 Siege der ursprünglichen linken Gruppe, 3.898 der ursprünglichen rechten, acht Unentschieden. Gemischte Spezies gegen einheitliche Spezies: 244:256. Unterstützungsreiche Teams mit einem offensiven Kämpfer gegen Zufallsteams: 434:531 mit 35 Unentschieden; rein unterstützende gegen offensive Teams: 144:354 mit zwei Unentschieden. Einzelklassen lagen in dieser spezifischen Stichprobe bei 35,19 % (Storyteller) bis 70,76 % (Juggler) beobachteten Siegen. Das ist eine Rollen- und Stichprobenabhängigkeit, keine Behauptung perfekt gleicher Spielstärke. Unterstützende Rollen sind bewusst auch für Vorstellungen und technische Aufgaben wertvoll.
- **540/540 Klassenfähigkeiten** geprüft: 480 tatsächliche aktive Aktionen, 60 tatsächlich instanziierte passive/reaktive Definitionen, 378 Statusanwendungen, 30 Formwechsel, 26 Kopiereffekte, sechs tatsächlich aktivierte Beschwörungsvorlagen.
- **29/29 Szenen** im 45-Runden-Stresstest: 8.207 tatsächliche Aktionen, 145 monotone Bühnenwechsel, 477 Regelstarts, 522 Publikumsreaktionen, 261 Zusatzaktionen, 1.263 Formwechsel, 455 Kopiereffekte und 58 zeitlich begrenzte Beschwörungen.
- Neun fokussierte Backend-Tests und echte Chromium-Prüfung bestanden, einschließlich HP-unabhängiger Applausziele, Maskenfähigkeiten ohne gespeicherten Loadout-Eingriff, exakter serialisierter Wiederholung, Stille-Regel, responsive Ressourcenanzeigen und Offline-Rendering.

Die vollständigen maschinenlesbaren Berichte: `carnival-balance.json`, `carnival-ability-probes.json`, `carnival-stage-stress.json`. Die Partieaudit-Zahlen zählen nur den abgeschlossenen finalen Lauf; vorbereitende Pilotversuche sind nicht enthalten.

**Reproduzierbarkeit der Daten:** Der simulierte Katalog hat SHA-256 `a665ebb555368e641fcc248009b68773d64aebfd97cd0cb70a94f99304723950`, der endgültige registrierte Katalog `ed3c9676ae503f27177c486085c2e24a51bd47408b5f7d3518c49b966767b34a`. Die Differenz ist nachgewiesen ausschließlich `progression.tier_names` (vier Anzeigenamen); die Rücksetzung dieser Namen im Arbeitsspeicher rekonstruiert den getesteten Katalog-Hash **exakt** und den vor dem Start erfassten Datei-Hash ebenfalls exakt. Alle anderen vor Beginn erfassten kampfrelevanten Dateien und Engine-Quelltexte blieben byteidentisch. Die numerischen Progressionsregeln, Ressourcen und Fähigkeiten änderten sich nicht.
