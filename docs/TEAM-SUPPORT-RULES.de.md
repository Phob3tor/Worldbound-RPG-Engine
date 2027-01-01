# Optionale Team-Unterstützung und Moral (Engine 1.15)

Die Werte sind rein fiktionale, abstrakte RPG-Mechanik; weder reale
psychologische Diagnosen noch Anleitungen zu militärischen, geheimdienstlichen
oder medizinischen Tätigkeiten. Eine vorübergehend geringe Moral ist keine
Bewertung menschlichen Mutes. Das System ist unabhängig von Nationalität,
Geschlecht und tatsächlichen historischen Organisationen.

## Modulkonfiguration

`combat_rules.team_support` weglassen oder leer lassen, um die neue Funktion
vollständig abzuschalten. Drei vorhandene individuelle positive
`combat_resources`-Pools für `morale_resource`, `resolve_resource` und
`focus_resource` anlegen und allen Klassen zuweisen. Die Werte einzelner
Pools bleiben auf maximal 20 beschränkt. Moral wird im UI zusätzlich als
0–100 % angezeigt. Die getrennten **Teamressourcen** Coordination und
Supplies werden nicht als individuelle Pools dupliziert.

Beispiel:
```json
{
  "morale_resource":"morale",
  "resolve_resource":"resolve",
  "focus_resource":"focus",
  "coordination_max":20,
  "coordination_start":2,
  "supplies_max":20,
  "supplies_start":8,
  "psychological_types":["psychological"],
  "morale_tiers":[
    {"id":"strained","name":"Strained","description":"Temporary state.",
     "at":0,"initiative":-0.06,"status_resistance":-0.04,"focus_regen_delta":-1},
    {"id":"steady","name":"Steady","description":"Neutral state.","at":45},
    {"id":"hopeful","name":"Hopeful","description":"Temporary support.",
     "at":65,"initiative":0.025,"status_resistance":0.025,"team_support":0.04}
  ],
  "diversity":[
    {"networks":2,"coordination_start":1},
    {"networks":3,"initiative":0.02},
    {"networks":4,"status_resistance":0.03},
    {"networks":5,"team_support":0.035}
  ]
}
```

Team Coordination/Supplies: Kapazität 4–20, Start 0..Kapazität.
Moralstufen: aufsteigend, mindestens zwei einschließlich Null. Modifikatoren:
Initiative ±10 %, Statusresistenz ±8 %, Erholungsunterstützung 0–10 %,
Focus-Regeneration ±1. Ein niedriger Wert begrenzt nur entsprechend
konfigurierte Fähigkeiten, nicht alle Aktionen. Unter 25 % Moral wird pro
natürlicher Runde ein Punkt automatisch wiederhergestellt.
Erfolgreiche Aktionen, tatsächliche Schäden, Hilfe und Niederlagen können
Moral ändern, maximal einmal pro Akteur und Ereignisart je Runde. Eine
tatsächliche Affinität >=25 zwischen Teammitgliedern gibt +1 Startmoral,
sofern keine explizite Missionsvorgabe gesetzt ist, nicht je Beziehung.

Psychologische Schadensarten aus `psychological_types` verwenden den
bestehenden abstrakten Effektstärkewert nur zur Berechnung eines auf 1–3
begrenzten Resolve-Abzugs und 1–3 Moral-Abzugs. Keine HP, Wunden, Schilde,
Lebensraub, physischen Gegenangriffe oder sonstige physische Schadenstatistik.
Ein ausdrücklich zusätzlicher regulärer Zustand kann weiterhin angewendet
werden, wenn der Treffer erfolgreich ausgelöst wurde.

Diversität verwendet nur die Anzahl **verschiedener Team-Fraktions-IDs**,
niemals die Identität/Nationalität selbst. Schwellen kumulieren bis zu
jeweils +3 Start-Coordination, +5 % Initiative, +6 % Statusresistenz und
+8 % Erholungsunterstützung. Traditionelle Einzelfraktions- und
Klassensynergien bleiben bestehen; kein Zwang zur Diversität.

## Fähigkeiten und Begrenzungen

Optionale `support_effect`-Metadaten:

- `coordination_cost`, `supplies_cost`: 1–6, werden atomar vor der
  Ausführung gezahlt, zusätzlich zu normalen Fähigkeitskosten.
- `coordination_delta`, `supplies_delta`, `morale_delta`,
  `target_morale_delta`, `resolve_delta`: −3 bis +3.
  Positive Supplies-Ergänzungen sind je Team auf vier erfolgreiche
  Aktionen pro Begegnung begrenzt. Kein automatischer Supplies-Nachschub.
  Coordination ist auf die Pool-Kapazität begrenzt.
- `morale_min`: 0–75 %, optionaler Filter für spezialisierte Fähigkeiten.
  Normale Grundaktionen und Unterstützungs-Grundaktionen bleiben möglich.
- `cooldown_relief: 1`: reduziert beim gewählten verbündeten Empfänger
  den höchsten geeigneten vorhandenen Cooldown um 1, nie den aktuell
  ausgeführten Skill und höchstens einmal pro Empfänger/Runde. Benötigt
  mindestens einen Coordination-Punkt.
- `affinity_morale: 1`: bei tatsächlich gespeichertem Affinitätswert ≥25
  mit einem anderen verbündeten Ziel gewährt der Effekt +1 Moral. Keine
  vom LLM erfundene Beziehung.
- `progress`: Schlüssel `aid`, `evacuation`, `withdrawal`, `protection`,
  `relay`, jeweils 1–3. Hier wird ausschließlich ein **abstrakter
  Dienstleistungs-Meilenstein** erfasst, kein Mensch gezählt. Pro Team,
  Art und natürlicher Runde wird höchstens eine Aktion gewertet; maximal
  acht Meilensteinpunkte in einer Begegnung. Keine Copy- oder
  Extra-Action-Schleifen.

## Missionskonfiguration

`conditions.team_support` (serverseitige Routen: `team_support_setup`):
```json
{"initial":{"A":{"morale":55,"coordination":4,"supplies":8}}}
```
Moral ist Prozent, die übrigen Werte sind absolute gemeinsame Poolpunkte.
Die bestehenden `conditions.operations.objectives` erlauben zusätzlich
`aid_delivered`, `evacuation_completed`, `withdrawal_completed`,
`protection_completed`, `relay_completed` (1–8), `morale_at_least`
(1–100), `supplies_at_least`, `coordination_at_least` (1..Poolmaximum).
Optional `rounds` für zeitbasierte Mindestdauer; `logic` any/all
des vorhandenen Systems verbindet mehrere Ziele.

Vollständig gewaltfreie humanitäre Kampagnenmissionen:
```json
{
  "humanitarian":true,
  "operations":{
    "negotiation":true,
    "allow_defeat":false,
    "logic":"all",
    "objectives":[
      {"id":"aid_goal","name":"Support arrangements","kind":"aid_delivered","target":3},
      {"id":"trust_goal","name":"Shared coordination","kind":"coordination_at_least","target":4}
    ]
  }
}
```
Eine Verhandlung nutzt den bestehenden begrenzten Protokollmodus:
eine Repräsentantenaktion pro Seite/Runde, keine HP-Änderungen.
Universelle abstrakte Serviceaktionen, Ressourcenvorbereitung und
Moralunterstützung stehen allen Klassen zur Verfügung; kein Schadensskill
wird in diesem Modus ausgeführt. Humanitäre Missionen haben genau einen
Abschnitt, eine einmalige Erfolgsbelohnung, keine Belohnung für fehlgeschlagene
Versuche und keinerlei Auto-Farming. Der Server prüft Start und Abrechnung,
auch wenn mehrere alte offene Begegnungen zum gleichen Ziel existieren.
Ein erneut aufgerufenes abgeschlossenes Ergebnis wird nicht neu vergütet.

## Prüfungen

- `PYTHONPATH=backend python -m pytest -q tests/test_team_support.py`
- `PYTHONPATH=backend python tests/embers_support_stress.py`
- `bash tests/run_embers_support_http.sh`
- `bash tests/run_embers_support_browser.sh`

Alle Simulationen und Integrationstests verwenden rein numerische
Spielzustände. Lokale GPU-Inferenz wird nicht für die Regelentscheidung
benötigt; Mock-Tests ersetzen keine reale Bildqualität oder Hardwareprüfung.
