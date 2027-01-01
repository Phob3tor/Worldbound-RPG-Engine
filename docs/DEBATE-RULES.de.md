# Optionale Debattenregeln (Engine 1.14)

Die Engine entscheidet **fiktionale Spielzustände**, nicht die Wahrheit einer
philosophischen Position, die Intelligenz eines Menschen oder die Qualität
einer realen Denkschule. Die Argumentstruktur ist eine bewusst vereinfachte
Abfolge vorab definierter Verbindungen. Keine LLM-Ausgabe beeinflusst diese
Entscheidungen.

## Konfiguration

`combat_rules.debate` weglassen oder als leeres Objekt setzen, um die
Debattenfunktion vollständig abzuschalten. Alte Welten verwenden unverändert
ihre gewöhnlichen Begegnungen. Wenn aktiv, zeigt die Oberfläche Resolve
statt HP, Argument Impact statt Damage und Concession statt Verletzung.
Intern werden bestehende begrenzte Ressourcen, Initiative, Resolve-Pool,
Auflösungs- und Belohnungslogik wiederverwendet.

Die drei getrennten positiven Ressourcen werden unter `combat_resources`
als reguläre Pools angelegt und allen Klassen zugewiesen. Maximal 20 pro
Teilnehmer. Teamziele verwenden den ganzzahligen Mittelwert lebender
Teilnehmer ohne Beschwörungen. Audience Influence ist dagegen ein separater
Teampool; Shared Understanding ein gemeinsamer, seitenübergreifender Pool.
Beide sind auf 4–20 konfigurierbar.

Beispiel für einen minimalen Ausschnitt von `combat_rules.debate`:
```json
{
  "evidence_resource": "evidence",
  "insight_resource": "insight",
  "coherence_resource": "coherence",
  "audience_max": 20,
  "shared_max": 20,
  "basic_argument": "deductive",
  "argument_types": [{
    "id": "deductive", "name": "Deductive Argument",
    "description": "A predefined game inference.",
    "stages": [
      {"id":"thesis","name":"Thesis"},
      {"id":"premise","name":"Premise"},
      {"id":"reason","name":"Reason","insight_cost":1},
      {"id":"evidence","name":"Evidence","evidence_cost":2},
      {"id":"conclusion","name":"Conclusion"}
    ],
    "coherence_required": 4,
    "effect": {"impact":12,"coherence":2,"insight":1}
  }],
  "fallacies":[{
    "id":"unsupported_assumption","name":"Unsupported Assumption",
    "description":"A claim has insufficient support.",
    "condition":"unsupported","status_id":"unsupported_assumption"
  }],
  "topics":[{
    "id":"knowledge","name":"What is knowledge?",
    "description":"An open question.",
    "argument_types":["deductive"]
  }]
}
```

Der Typ definiert 3–5 unterschiedliche Stufen, geordnet aus `thesis`,
`premise`, `reason`, `evidence`, `conclusion`. These und Schlussfolgerung
sind Pflicht. Stufenkosten für Evidence bzw. Insight betragen jeweils 0–3.
Eine Schlussfolgerung kann einen Coherence-Mindestwert verlangen. Optionaler
Auflösungseffekt: Resolve-Impact 0–20 % des gegnerischen Maximalwerts (nicht
im kooperativen Format), sowie je 0–3 Insight/Coherence für den Beitragenden.
Jede Seite hat maximal eine laufende Kette und acht fertige Ketten pro
Begegnung; bei Ablehnung der Verbindung bleibt die Stufe unverändert.

Die universellen Aktionen erlauben den Kettenaufbau unabhängig von der
Klasse; inhaltlich spezialisierte Fähigkeiten können optional zusätzlich
eine `debate_effect`-Definition besitzen:

- `contribute`: eine Stufen-ID; `argument_type` wählt bei der These den Typ.
- `examine`, `correct`, `connect`: boolesche Aktionen für Prüfung,
  Korrektur eines dokumentierten Fehlers bzw. Synthese bereits abgeschlossener
  Ketten beider Seiten.
- `evidence`, `insight`, `coherence`, `target_coherence`, `audience`:
  getrennte, begrenzte Deltas −3 bis +3.
- `shared`: 1–3 Punkte für gemeinsame Erkenntnis, insgesamt höchstens eine
  gewertete Zusammenarbeit pro Seite pro Runde (auch bei mehreren Akteuren).
- `flaw`: ID einer der folgenden fest implementierten Bedingungen:
  `unsupported`, `circular`, `contradiction`, `generalization`,
  `false_choice`, `misrepresentation`, `equivocation`, `irrelevant`,
  `popularity`, `personal`, `confirmation`.

Die Spielbedingungen modellieren ausdrücklich ausgewählte fehlerhafte
Verbindungen: etwa eine Schlussfolgerung ohne Evidenzstufe, ein als eigener
Grund eingesetzter noch nicht etablierter Schluss, eine zweite im Spiel als
widersprüchlich deklarierte Prämisse oder eine Ersetzung der früher
festgelegten These. Die UI beschreibt vor der Wahl, welche Verbindung
versucht wird. Die bloße Verwendung des Namens eines Fehlschlusses entsteht
nicht als Status. Erst die Engine prüft den vorliegenden Kettenzustand und
markiert die fehlerhafte Verbindung. Die andere Seite kann diese genau
einmal identifizieren und dabei den optionalen, kurzzeitigen Status auslösen.
Eine eigene Korrektur entfernt den dokumentierten Fehler und ermöglicht
die Fortsetzung. Keine Fallacy-Status-ID darf in normalen Fähigkeits-Effekten
direkt angewendet werden. Fallacy-Status darf weder dauerhafte
Aktionsunterdrückung noch Resolve-Verlust über Zeit verursachen.
Copy/Extra-Action-Schleifen können die Ketten nicht vervielfachen.

## Begegnungsformate und Ziele

Eine Kampagnenmission kann unter `conditions.debate` Thema, Format,
kooperative Ausrichtung und Anfangswerte festlegen. Andere serverseitig
autorisierte Routen verwenden `debate_setup` mit identischem Schema.

```json
{
  "topic":"knowledge",
  "format":"symposium",
  "cooperative":true,
  "initial":{"A":{"audience":2},"B":{"audience":1},"shared":0}
}
```

Optional `scene_defaults` im Debattenregelwerk weist bekannten Scene-IDs
Thema und/oder Format sowie kooperative Ausrichtung zu. Explizite Missions-
und Routeneinstellungen überschreiben diese Defaults. Formaler Raid
(Standard: Symposium) bleibt standardmäßig kompetitiv; Boss/Tower: Examination.

Formate: `dialogue`, `public`, `symposium`, `logical`, `duel`,
`assembly`, `examination`. Die vorhandenen Missionsregeln bestimmen
Teilnehmerzahl und Rundengrenzen. Standalone-Dialogue ist eine echte
1-gegen-1-Übungsbegegnung ohne Fortschrittsbelohnung, ebenso das
vorhandene Dialectical Duel. Mehrphasige Symposien verwenden die
bestehenden Raids-/Operation-Mechaniken.

Optionale Ziele verwenden die bereits vorhandenen `conditions.operations`
(`logic`: any/all, `allow_defeat`: bool, `objectives`: Liste):
`arguments_completed` (1–8), `evidence_at_least`, `insight_at_least`,
`coherence_at_least`, `fallacies_identified` (1–8),
`corrections_made` (1–8), `audience_at_least`,
`shared_understanding`, `position_held` (1–30 Runden).
Der Zielwert einer Ressource sollte unter deren tatsächlichem Pool-Maximum
liegen. Ein gemeinsames Erkenntnisziel verlangt tatsächliche Beiträge
beider Seiten. Der gemeinsame Abschluss wird sichtbar als
`shared_understanding` bewertet, intern aber als einmaliger A-Abschluss
abgerechnet, damit keine doppelten Fortschrittsbelohnungen entstehen.
Die andere Seite wird nicht als verletzt oder unterlegen dargestellt;
die offene philosophische Frage kann offen bleiben.

## Prüfung und Grenzen

- `PYTHONPATH=backend:tests python -m pytest -q tests/test_debate.py`
- `PYTHONPATH=backend python tests/debate_complex_stress.py --count 25`
- `PYTHONPATH=backend python tests/debate_mixed_balance.py`
- `PYTHONPATH=backend python tests/debate_objectives_stress.py`
- `bash tests/run_debate_http.sh`
- `bash tests/run_debate_browser.sh`

Reguläre API-, Browser- und Simulationsprüfungen laufen vollständig lokal
ohne LLM oder GPU. LLM-Illustrationen und tatsächliche Flux/ComfyUI-Bildqualität
sind von der Regelentscheidung unabhängig. Dies ist keine formale
Logiksoftware: Es werden fest definierte Verbindungsbedingungen geprüft,
nicht beliebige natürlichsprachliche Aussagen bewiesen oder widerlegt.
