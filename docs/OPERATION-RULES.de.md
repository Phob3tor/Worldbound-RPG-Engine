# Generische Informations-, Verhandlungs- und Operationsregeln

Seit Worldbound 1.12.0 kann ein Modul optionale, streng abstrakte Informationen, Aufmerksamkeit und Verhandlungen in vorhandenen Begegnungen verwenden. Das System enthält ausschließlich fiktive RPG-Mechaniken und ist keine Anleitung zu realer Überwachung, Eindringen, Sabotage oder Geheimdiensttätigkeit.

## Konfiguration

`content/combat_rules.json` erhält optional dieses Feld (Ressourcen-IDs müssen zuvor in `combat_resources.json` definiert sein):

```json
{
  "operations": {
    "intel_resource": "intel",
    "influence_resource": "influence",
    "team_intel_max": 20,
    "team_intel_start": 0,
    "team_influence_max": 20,
    "team_influence_start": 0,
    "exposure_start": 0,
    "offensive_exposure": 1,
    "exposure_thresholds": [
      {"id":"unknown","name":"Unknown","at":0,"description":"No penalty","mods":{},"opponent_intel":0},
      {"id":"observed","name":"Observed","at":20,"description":"One opposing Intel","mods":{},"opponent_intel":1},
      {"id":"identified","name":"Identified","at":60,"description":"Bounded defensive penalty","mods":{"defense":-0.05},"opponent_intel":2}
    ],
    "negotiation":{"enabled":true,"round_limit":10,"goal":14}
  }
}
```

- Individuelle Intel-/Influence-Ressourcen verwenden die vorhandenen Ressourcenpools. Die optionalen zusätzlichen Team-Pools reichen von 0 bis maximal 20. Exposure reicht pro Team und pro Figur von 0 bis 100.
- Exposure-Stufen: zwei bis sechs aufsteigende Definitionen, erste bei 0. Die nächste Stufe zeigt die konkrete Folge. Modifikatoren sind auf defensive/Präzisionswerte im Bereich −0,12 bis 0 beschränkt. Ein Anstieg kann je Stufe einmal bis zu drei gegnerische Intel und optional einen kleinen Schutzbonus (`reinforcement_shield`, 0–0,12) auslösen. Mehrmaliges Überqueren derselben Schwelle erzeugt keine weiteren Ressourcen.
- Zusätzliche Intel können vorhandene gegnerische Fähigkeitskosten erschwinglich machen. Hohe Exposure beendet keinen Kampf automatisch.
- Die Team-Aktionsbibliothek enthält abstrakte Analyse, Einfluss, Exposure-Reduktion und drei Freigaben bereits vorhandener Gegnerinformationen. Missionsgebundene Aktionen zum Sichern, Verbinden und Lösen sind nur bei geeigneten Zielen verfügbar.
- Freigegebene Informationen stammen unmittelbar aus der bestehenden Gegnerdefinition oder dem persistenten Kampfzustand: tatsächliche Widerstände, passive Effekte, angekündigte Bossreaktion oder aktuell vorbereitete Aktionen. Letztere sind **keine Vorhersage** der nächsten KI-Entscheidung. Die öffentlichen Kampfdaten halten unbekannte Gegnerdetails zurück.
- Die optionale aktive Deckidentität definiert begrenzte Modifikatoren und kompatible Fähigkeitsreferenzen; auf unpassender Missionsart entfallen diese Zusatzeffekte. Maximal drei temporäre Wechsel pro normalem Kampf; keine dauerhafte Änderung. Explizit generierte alternative Bilder können während des Wechsels dargestellt werden.

## Fähigkeiten

Aktive Fähigkeiten können bei regulären AP-/Sekundärressourcenkosten oder ausdrücklichen Teamressourcenkosten zusätzlich folgendes Objekt besitzen:

```json
"operation_effect": {
  "team_intel_delta": 2,
  "team_influence_delta": 1,
  "exposure_delta": -6,
  "objective_progress": {"links": 1}
}
```

| Schlüssel | Bedeutung und Begrenzung |
|---|---|
| `team_intel_delta`, `team_influence_delta` | −5 bis +5, auf Poolgröße begrenzt |
| `team_intel_cost`, `team_influence_cost` | 1–8, muss vorhanden sein; vor Ausführung bezahlt |
| `exposure_delta` | −15 bis +15; gilt für Team und aktive Figur |
| `reveal` | `resistances`, `passives`, `intent`; tatsächliche Intel-Kosten Pflicht |
| `objective_progress` | `item`, `technical`, `links` je 1–3 |
| `negotiation_power` | 1–3, Vorteil im Verhandlungsprotokoll auf einen zusätzlichen Überzeugungspunkt begrenzt |
| `retarget` | bool, begrenzte KI-Zielprioritätsänderung (−15 %, höchstens nächste Runde) |
| `switch_cover` | bool, nächste freigeschaltete kompatible Identität |

Die Zusatzwirkung wird bei normaler Aktion einmal angewendet, nicht pro AoE-Ziel und nicht rekursiv. Solche Fähigkeiten dürfen nicht als kopierbar markiert werden. Gewöhnliche individuelle Ressourcen-/Status-/Schadenseffekte bleiben unverändert.

## Alternative Missionsziele

Eine kanonische Kampagnenmission kann unter `conditions.operations` ein serverseitig validiertes Objekt enthalten:

```json
{
  "objectives": [
    {"id":"collect_intel","name":"Collect Intelligence","kind":"intel_at_least","target":6},
    {"id":"stay_discreet","name":"Limited Exposure","kind":"exposure_at_most","target":40,"rounds":3}
  ],
  "logic":"any",
  "allow_defeat":true,
  "mission_type":"information"
}
```

`logic` ist `any` oder `all`. `allow_defeat` ermöglicht die gewöhnliche Gegnerniederlage als alternative Lösung; bei `false` führt eine reine Gegnerniederlage ohne das Ziel nicht zu einem Missionssieg. Das gesamte eigene Team kampfunfähig zu verlieren führt ebenfalls nicht zum alternativen Sieg. Ziele auf Basis der gehaltenen Ressourcen oder Exposure werden dynamisch ausgewertet; die erfolgreiche Missionsauswertung erfolgt über den normalen abgeschlossenen Kampf und nicht über einzelne Aktionen. Bestehende Belohnungs- und Einmaligkeitsprüfungen bleiben zuständig.

| Art | `target` bzw. Zusatz |
|---|---|
| `intel_at_least` | aktuelle Team-Intel-Menge |
| `influence_at_least` | aktuelle Team-Influence-Menge |
| `exposure_at_most` | maximaler Wert 0–100 nach `rounds` abgeschlossenen Runden |
| `survive` | abgeschlossene Runden, 1–30 |
| `protect` | `index` der eigenen Figur, Runden, niemals kampfunfähig geworden |
| `assessment` | abgeschlossene Runden bei Exposure ≤ `limit` (Standard 30) |
| `secure_item` | tatsächlicher Missionsgegenstand-Fortschritt |
| `solve_technical` | abstrakter technischer Fortschritt |
| `link_information` | abstrahierte Informationsverbindungen |
| `neutralize_effects` | tatsächlich entfernte Effekte |
| `leader_defeated` | `target:1`, gegnerischer `index` (Standard 0) |
| `convince` | Überzeugung in Verhandlung bzw. sonst Team-Einfluss |
| `reveal_information` | tatsächlich unterschiedliche freigegebene Informationsfelder je Gegner |
| `precision_control` | tatsächlich erfolgreich applizierte negative Status-Effekte |

Bis zu acht Ziele je Begegnung; Mengen üblicherweise 1–20. Zeitziele dürfen das Rundenlimit nicht überschreiten. Verhandlungen dürfen weder Kampf-Schadensziele noch feindliche Infofreigaben voraussetzen. Zugeständnis-Fortschritt ist auf die Anzahl der Vertreter und Runden begrenzt; technische und Verknüpfungsziele dürfen das Rundenlimit nicht überschreiten. Verfügbare Missionsarten für Deckidentitätskompatibilität: general, social, negotiation, information, reconnaissance, technical, travel, protection, combat.

## Verhandlungen und Phasen

In einer kanonischen Mission aktiviert `negotiation:true` in den Operationsbedingungen das separate Verhandlungsprotokoll. Die eigenständige Auswahl `negotiation` in der Arena ist eine Übungsbegegnung ohne Belohnungen. Eine Verhandlung verändert keine HP, Ausrüstung, permanente Loyalität oder andere Langzeitdaten.

Pro Runde agiert genau ein wechselnder Vertreter beider Teams. Die Reihenfolge wechselt deterministisch; der Punktestand wird pro voller Runde ausgewertet. Sieben festgelegte abstrakte Aktionen (Argument, Information, Vertrauen, Zugeständnis, Widerspruch, Vermittlung, Entschlossenheit) nutzen Teamressourcen und Überzeugung. Rundenlimit 6–12, Ziel 8–20 und Überzeugung maximal 20. Einzelne Figuren können einmal ein Zugeständnis anbieten. Bei Ablauf wird ein Ergebnis bestimmt; ein unerfülltes zwingendes Missionsziel wird nicht als Sieg gewertet.

Mehrstufige Operationspfade können intern `make_battle(..., operation_setup={...})` mit begrenzten anfänglichen Teamwerten verwenden; solche Werte stammen aus dem kanonischen Phasenzustand bzw. vorbereiteten Auswahlmöglichkeiten, nicht aus frei angegebenen clientseitigen Belohnungsdaten. Deckidentitätsboni bleiben begrenzt. Alte Module ohne `combat_rules.operations` erzeugen kein Operationsobjekt; ihre bestehenden Kampfprotokolle bleiben unverändert.

Tests: `tests/test_operations.py`, `tests/midnight_operation_stress.py` (echte Verhandlungen, alternative Ziele, supportorientierte Teams, Grenzen, Replay).
