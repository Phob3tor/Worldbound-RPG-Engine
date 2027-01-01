# Generische Antrags- und Verwaltungsprozesse

Seit Worldbound 1.13.0 unterstützt die Engine optional verzögerte, mehrstufige Aktionen mit Bearbeitungszuständen, Kosten, Unterschriften, Zuständigkeiten und begrenzten Eingriffen. Celestial Bureaucracy nutzt diese Funktionen für fiktionale Anträge, Paperwork, Approval und Karma Balance. Die Mechaniken haben keinerlei Aussage über tatsächliche Religionen, Moral, Arbeitsverhältnisse oder Behörden.

## Ressourcen

Die individuellen Ressourcen verwenden das bereits vorhandene `combat_resources`-System. Paperwork ist ein negativer Pool; der Prozentwert berechnet sich aus Füllstand und Maximum. Karma ist im Kampf die vorzeichenbehaftete Differenz zwischen dem aktuellen Poolwert und dessen Mittelpunkt. Eine Definition mit Maximum 20, Start 10 bedeutet −10 bis +10. Die ausgewählte Karma-Affinität einer Klasse kann positive, negative oder ausgeglichene Werte moderat belohnen. Keine Richtung ist allgemein überlegen.

Optional besitzt jedes Team einen separaten Paperwork-Wert von 0 bis 100. Die wirksame Stufe wird aus dem höheren individuellen oder gemeinsamen Wert berechnet. Jede Stufe zeigt ihren Effekt und die nächste Schwelle. Selbst bei 100 % gelten:
- höchstens −15 % Initiative aus der Stufe;
- höchstens +1 AP für ausgewählte Spezialaktionen;
- höchstens −1 reguläre Approval-Regeneration;
- höchstens eine zusätzliche Antragsbearbeitungsrunde aus der Stufe, innerhalb der festgelegten Verzögerungsgrenze.
- Erleichterungsaktionen und gewöhnliche Basisaktionen bleiben ohne diesen Aufschlag zugänglich.

Red Tape kann zusätzlich einen begrenzten Aufschlag für Anträge auslösen. Keine automatische Niederlage, kein permanenter Stun. Die vorhandenen passiven, talent- und ausrüstungsbedingten Ressourcenstarts bleiben erhalten, wenn keine expliziten Szenarioanfangswerte definiert sind.

## Modulkonfiguration

Optionaler Ausschnitt `content/combat_rules.json` (Ressourcen/Status/Klassen bereits im jeweiligen Modul definieren):

```json
{
  "processes": {
    "approval_resource": "approval",
    "workload_resource": "paperwork",
    "karma_resource": "karma",
    "initial_workload": 0,
    "initial_karma": 0,
    "karma_max": 10,
    "team_workload_enabled": true,
    "round_workload_delta": 0,
    "max_active_per_team": 3,
    "max_active_per_owner": 1,
    "max_total_per_team": 12,
    "jurisdictions": [
      {"id":"miracles","name":"Miracles","description":"Fictional authorization scope."}
    ],
    "class_jurisdictions":{"miracle_administrator":["miracles"]},
    "karma_affinity":{"miracle_administrator":"balanced"},
    "red_tape_statuses":["red_tape"],
    "workload_thresholds":[
      {"id":"manageable","name":"Manageable Workload","at":0,"description":"No penalty","initiative":0,"ap_penalty":0,"regen_penalty":0,"delay_penalty":0},
      {"id":"critical","name":"Critical Overload","at":100,"description":"Bounded overhead","initiative":-0.12,"ap_penalty":1,"regen_penalty":1,"delay_penalty":1}
    ],
    "applications":[
      {
        "id":"routine_form",
        "name":"Routine Authorization",
        "description":"A finite staged form.",
        "jurisdiction":"miracles",
        "target":"self",
        "stages":[
          {"id":"submitted","name":"Submitted","rounds":1},
          {"id":"review","name":"Under Review","rounds":2},
          {"id":"approved","name":"Approved","rounds":1}
        ],
        "approval_cost":1,
        "signatures":1,
        "max_delay":2,
        "priority":5,
        "owner_down":"cancel",
        "effects":[{"op":"resource","resource":"approval","power":2},{"op":"workload","power":-12}]
      }
    ],
    "basic_application":"routine_form",
    "negotiation_application":"routine_form"
  }
}
```

| Schlüssel | Begrenzung |
|---|---|
| `max_active_per_team` | 1–3 |
| `max_active_per_owner` | 1–2 |
| `max_total_per_team` | bis 12 Einreichungen pro Begegnung, inklusive erledigter oder abgelehnter |
| `stages` | 1–5 eindeutige Stufen, je 1–3 Runden, Gesamtdauer bis 8 |
| `approval_cost` | 0–5 zusätzlich zum normalen Fähigkeitspreis |
| `signatures` | 0–2 |
| `max_delay` | 0–3 zusätzliche Bearbeitungsrunden, gesamter Antrag zusammen |
| `priority` | 0–10; höhere Priorität, dann Deadline und stabile ID |
| `owner_down` | `cancel` oder `continue` |
| `target` | self, ally, enemy, all_allies, all_enemies |
| `effects` | maximal vier vordefinierte, begrenzte Effekte |

Erlaubte Abschlusseffekte: Schaden (max. 1,8 Einzelziel / 0,85 mehrere Ziele), Heilung/Schutz (kombiniert maximal 0,60), Wiederbelebung (maximal 0,25 und unterliegt bestehenden Wiederbelebungslimits), Status (1–3 Runden), Ressourcen (−3 bis +3), Reinigung/Aufhebung (ein bis zwei Effekte), Paperwork (−20 bis +20 Prozentpunkte) und Karma (−3 bis +3). Ein Abschluss kann keine weiteren Anträge, Beschwörungen, Extra-Aktionen, Kopierschleifen oder beliebigen Ausführungscode erzeugen.

Die beiden optionalen Basic-/Consultation-Anträge verweisen auf eine vorhandene Selbstziel-Definition. Der Verhandlungsantrag darf ausschließlich Ressourcen, Paperwork oder Karma verändern.

## Fähigkeitseffekte

Aktive Fähigkeiten haben optional ein deklaratives `process_effect`-Objekt. Normale AP-/Ressourcenkosten gelten weiterhin. Bei `submit` wird der Typ-spezifische Approval-Preis atomar zusätzlich geprüft und bezahlt; der Client zeigt den tatsächlich verfügbaren Mehrpreis einschließlich Red Tape.

```json
"process_effect": {
  "submit": "routine_form",
  "workload_delta": 5,
  "jurisdiction": "miracles"
}
```

Unterstützte Schlüssel:
- `submit`: lokaler Antrag mit demselben Zieltyp wie die Fähigkeit;
- `expedite`: 1–2; insgesamt höchstens zwei beschleunigte Runden je Antrag, mit begrenztem Zuständigkeitsvorteil. Eine Zwischenstufe mit nur einer verbleibenden Runde kann sofort sichtbar zur nächsten Stufe wechseln. Der Abschluss des letzten Schritts erfolgt stets am nächsten natürlichen Rundentakt, nie rekursiv in derselben Aktion.
- `delay`: 1–2, begrenzt durch den Antragstyp und eine feste Deadline;
- `sign`: 1–2, überschüssige Unterschriften wirken nicht;
- `appeal`: bool; einmal je gegnerischem Antrag oder einmal lokale Statusprüfung je Mitarbeiter; lokale Prüfung kann einen Punkt Approval erstatten;
- `audit`: bool; maximal ein Audit je Ziel innerhalb zweier Runden, entfernt höchstens einen geeigneten Vorteil und bis zu zwei Approval; überprüft einen geeigneten Antrag einmal;
- `workload_delta`, `target_workload_delta`: −20 bis +20 Prozentpunkte; bei mehreren Zielen Teamänderung höchstens einmal je Team;
- `karma_delta`, `target_karma_delta`, `approval_delta`: −3 bis +3;
- `karma_transfer`: 1–3, überträgt tatsächlich vorhandene signed Karma zwischen Verbündeten; keine Erzeugung durch Übertragung;
- `karma_balance`: bool, bewegt eigenen signed Karma maximal zwei Punkte Richtung null;
- `jurisdiction`: bekannte Modul-ID.

Anträge sind nie kopierbar. Ein passender Zuständigkeitsbonus ist begrenzt; es gibt keine absolute Zuständigkeits-Immunität. Eine optionale negative Statusdefinition mit `prevents_revive:true` blockiert die Wiederbelebung eines damit kampfunfähig gewordenen Ziels höchstens bis zum Ablauf der nächsten Runde. Auch eine kampfunfähige Figur ohne eigene Züge wird nicht permanent gesperrt.

Temporäre Unterstützungseinheiten verwenden das bestehende Summon-System. Eine dafür deklarierte summon-only-Fähigkeit darf Paperwork bearbeiten, Unterschriften liefern, beschleunigen oder Approval bereitstellen. Sie darf selbst weder neue Prozesse einreichen noch weiteren Ausschuss erzeugen oder rekursive Prozessketten auslösen. Die tatsächlichen Komitees im Modul verwenden die bestehenden begrenzten Unterstützungs- und Angriffseffekte; die optionale Prozessunterstützung ist ein generischer Modding-Hook.

## Begrenzte Zustände

Jeder Antrag hat eine feste ID, Besitzer und ursprüngliche Ziel-IDs. Bearbeitungsstufe und Restdauer werden gespeichert. Die Deadline liegt höchstens 13 natürliche Runden nach der Einreichung: acht Basisrunden, drei maximale Verzögerungsrunden, zwei Runden Signaturfrist. Signaturmangel führt nach der Deadline zur Ablehnung. Ein ausgeführter, abgelehnter oder abgebrochener Antrag wird nie wieder geöffnet. Bei Kampfunfähigkeit kann ein Antrag je nach Definition fortgesetzt oder aufgehoben werden. Ohne zulässiges Ziel wird er aufgehoben. Endet der Kampf früher, erhalten sämtliche noch offenen Prozesse den terminalen Zustand Cancelled.

Das vollständige Schema, die Zustände und das Ereignisprotokoll sind Teil des deterministischen Kampf-Snapshots. Es gibt keine tatsächlichen Wartezeiten oder LLM-Entscheidungen.

## Alternative Missionsziele und Verhandlungen

Das vorhandene Operations-System aus 1.12.0 unterstützt zusätzlich:
- `applications_executed` – 1–12 tatsächlich ausgeführte Anträge;
- `workload_at_most` – 0–100 Teamworkload nach `rounds`;
- `approvals_at_least` – 1–20 gedeckelte Summe der individuellen Approval-Pools;
- `appeals_resolved`, `audits_completed` – 1–8 echte Prüfungen;
- `karma_balanced` – maximaler absoluter mittlerer Karma-Wert nach `rounds`.

Die Ziele gehören in `conditions.operations.objectives` einer kanonischen Mission. Die bereits vorhandene Logik any/all und alternative gewöhnliche Kampfentscheidung bleiben unverändert. `conditions.processes.initial` kann pro Team die Werte `workload` (0–100), `karma` (−10 bis +10) und `approval` (0–20) festlegen; individuelle Pools werden auf ihre zulässige Kapazität begrenzt. Interne mehrstufige Operationspfade können dieselben Anfangswerte aus ihrem sicheren serverseitigen Zustand übertragen.

Die Aktivierung einer vorhandenen Verhandlungsbegegnung ermöglicht optional administrative Einreichung, Unterschrift, Beschleunigung, Prüfung und Paperwork-Erleichterung als ohnehin begrenzte Vertreteraktion. Anträge werden im normalen Rundentakt weiterbearbeitet. In einer reinen Verhandlung verändern Abschlusseffekte keine HP. Standalone-Übungen geben keine Belohnungen. Reguläre Missionen verwenden dieselbe autoritative und idempotente Abschlussauswertung wie andere Operations-Begegnungen.

Tests: `tests/test_processes.py`, `tests/celestial_process_stress.py`. Alte Module ohne `combat_rules.processes` erhalten keine neuen Ressourcen, Aktionen, Zustände oder Kampfeffekte.
