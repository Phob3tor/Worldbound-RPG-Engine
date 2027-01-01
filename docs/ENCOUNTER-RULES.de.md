# Optionale Begegnungsregeln und Realitätsebenen

Seit Worldbound 1.11.0 kann jedes Modul zeitlich begrenzte, deklarative Kampfregeln mit einer gemeinsamen Begegnungsressource, individuellen Stabilitätswerten und verknüpften Begegnungsebenen definieren. Im Modul **The Dreaming** heißen sie Luzidität, Reality Stability und Dream Logic. Das Regelwerk ist fiktional; es trifft keine Aussagen über wirkliche Träume.

## Spielregeln

- AP und die bestehenden Sekundärressourcen bleiben maßgeblich. Eine Fähigkeit mit Zusatzwirkung auf die Begegnung muss einen AP- oder Ressourcenpreis haben; eine zusätzliche Aktion wiederholt die Zusatzwirkung nicht.
- Stabilität liegt zwischen 0 und 100. Sie ist global und pro normaler Einheit getrennt gespeichert. Klassen mit authorisierter Stabilitätspräferenz erhalten einen begrenzten, kontinuierlichen Defensiv- bzw. Initiativmodifikator.
- Automatische Regeln werden auf Grundlage von Runde, Stabilität, Ursprungsregion und/oder Ebene ausgelöst und normalerweise eine Runde vorher angekündigt. Regeln werden nicht durch frei formulierten LLM-Text interpretiert.
- Eine bis drei Regeln dürfen gleichzeitig aktiv sein. Die höhere Prioritätszahl gewinnt Konflikte bzw. konkurrierende Plätze. Bei gleichen Zahlen entscheidet die stabile Regel-ID. Jede Regel bleibt höchstens vier Runden aktiv und kann höchstens drei Mal pro Begegnung aktiviert werden. Nach einem Konter erfolgt keine automatische erneute Erzeugung derselben Regel.
- Eine Regel darf definierte Statuseffekte sperren oder entfernen, ausgewählte Werte verändern, Ressourcenregeneration beeinflussen, eine festgelegte Aktionsart mit einer kleinen Ressourcenmenge belohnen oder die nächste Initiativsortierung regulärer Teamkämpfe umkehren. Spezialisierte Duelle behalten ihre eigene deterministische Initiativlogik. Ein Echo kann aus direktem Schaden oder Heilung höchstens einmal pro normaler Aktion entstehen, ohne erneutes Echo. Bei Heilung werden Modifikatoren nicht erneut angewendet.
- Die Ebenen einer Region sind eine geordnete Liste von maximal sechs Stufen. Eintritt, nächste Ebene und False Awakening werden im Kampfprotokoll angekündigt. Der Wechsel wird durch eine bestimmte Runde, eine bestehende Bossphase oder den Sieg über die Gegner ausgelöst.
- False Awakening stellt nur einen vorhandenen normalen Gegner bzw. Boss in begrenzter Höhe wieder her und wechselt zur nächsten Ebene. Verbündetenfortschritt bleibt erhalten; der Kampf wird erst anschließend abgeschlossen. Es gibt keine zusätzliche Belohnung pro scheinbarem Sieg. Bei einem Boss bleibt die letzte bereits erreichte HP-Phase maßgeblich.
- Vorübergehende Kampfformen nutzen das bereits vorhandene Transformationssystem. Falls für dieselbe, explizit verknüpfte Erscheinungsform eines Charakters ein alternatives Bild gespeichert wurde, erscheint dieses Bild während des Effekts; sonst bleibt das normale Portrait. Andere Identitäten werden nicht ausgetauscht.

## Moduldefinition

Das System ist aus Sicht der Engine optional. Ohne `combat_rules.encounter` entsteht kein Begegnungsobjekt und werden die neuen Hooks nicht aktiviert. Der genaue Regelsatz wird beim Kampfbeginn in den Spielstand kopiert. Ein Modulupdate oder eine Änderung des Artstyles ändert keine bereits laufenden Regeln.

Beispielauszug aus `content/combat_rules.json`:

```json
{
  "encounter": {
    "stability_name": "Reality Stability",
    "initial_stability": 78,
    "round_delta": -3,
    "individual_initial": 70,
    "individual_round_delta": -1,
    "individual_initial_by_class": {"anchor": 80},
    "stability_affinity": {"anchor": "stable", "paradoxist": "unstable"},
    "max_active": 2,
    "max_layers": 6,
    "rules": [
      {
        "id": "time_reverses",
        "name": "Time Reverses",
        "description": "Slower entities act first in the next natural round.",
        "priority": 50,
        "duration": 2,
        "trigger": {"round": 3},
        "initiative_order": "reverse",
        "conflicts": ["gravity_lost"]
      },
      {
        "id": "gravity_lost",
        "name": "Gravity Lost",
        "description": "Unstable reality permits unusual movement.",
        "priority": 30,
        "duration": 2,
        "trigger": {"stability_max": 50},
        "mods": {"evasion": 0.05},
        "conflicts": ["time_reverses"]
      }
    ]
  }
}
```

Regelfelder (alle referenzierten IDs müssen lokal im Modul existieren):

| Feld | Grenzen |
|---|---|
| `id, name, description` | eindeutige ID, Name bis 100 und Beschreibung bis 600 Zeichen |
| `duration, priority` | 1–4 Runden, 0–100 |
| `conflicts` | Liste anderer Regel-IDs; Konflikte gelten in beiden Richtungen |
| `trigger` | optionale UND-Bedingungen `round` (1–100), `phase` (1–6), `scene`, `stability_min`, `stability_max`; leer bedeutet nur explizite Aktivierung |
| `mods` | bekannte Kampfwerte, ±0,15 je Regel, kumulativ ±0,25 |
| `resource_regen` | Ressourcen-IDs, ±2 |
| `action_resources` | bis zu vier Einträge `{resource,amount,ops}`, Betrag 1–2, maximal +2 je Pool pro normaler Aktion |
| `echo_damage, echo_heal` | 0–0,20, keine rekursive Folge |
| `clear_statuses, blocked_statuses` | je höchstens acht bekannte Status-IDs |
| `species, classes` | optionale Einheitenfilter |
| `affinity` | optional `{dimension,values:[...]} ` aus bestehenden Gruppen |
| `min_affinity` | 0–100, echte gleichseitige Beziehung mit mindestens drei gemeinsamen Erlebnissen |
| `initiative_order` | `reverse` oder `normal`; Änderung beim nächsten natürlichen Rundenbeginn |

Die optionale Datei `content/encounter_layers.json` muss in der Manifest-Inhaltskarte als `encounter_layers` aufgeführt sein. Szenen und Hintergründe müssen in der vorhandenen Prompt-/Szenenbibliothek bekannt sein. Beispiel:

```json
{
  "hall": [
    {"id": "surface", "name": "Surface Dream", "background": "hall"},
    {
      "id": "deep",
      "name": "Deep Dream",
      "background": "mirror_hall",
      "trigger_round": 3,
      "stability": 50,
      "rules": ["gravity_lost"]
    },
    {
      "id": "false_ending",
      "name": "False Awakening",
      "background": "hall",
      "false_awakening": true,
      "hp_fraction": 0.25,
      "enemy_form": "reflection_form",
      "enemy_form_duration": 2,
      "clear_statuses": ["confused"],
      "resource_delta": {"lucidity": 1}
    }
  ]
}
```

Die erste Zeile beschreibt die Eröffnungsstufe ohne späteren Trigger. Weitere Zeilen müssen genau einen Trigger festlegen: `trigger_round`, `boss_phase` oder `false_awakening:true`. False Awakening bringt höchstens 40 % HP zurück. Ein optionaler `enemy_form` verweist auf eine vorhandene temporäre Kampfform und gilt 1–3 normale Züge. Ressourcenänderungen pro Ebene sind auf ±3 begrenzt.

Aktive Fähigkeiten können zusätzlich ein authorisiertes Objekt `encounter_effect` enthalten, beispielsweise:

```json
"encounter_effect": {
  "stability_delta": 12,
  "individual_delta": 8,
  "counter": "time_reverses",
  "clear_statuses": ["confused"]
}
```

Alternativ sind `activate` (bekannte Regel-ID) und `advance_layer` verfügbar. Letzteres darf nur einen unmittelbar bevorstehenden zeitgesteuerten Wechsel um eine Runde vorziehen, keine Bossphasen oder False-Awakening-Schritte überspringen. Kopierfähigkeiten können keine Begegnungszusatzwirkungen kopieren.

Für ein präzises alternatives Portrait kann die lokale `species`-Definition innerhalb der bestehenden Unterart-`forms`-Liste optional jeder Erscheinungsform eine eindeutige `combat_form`-ID geben. Ohne diese Beziehung können abstrakte Kampfformen weiterhin ihre Effekte haben, lösen aber keinen Bildwechsel aus.

## Grenzen und Überprüfung

Das System verändert keine beliebigen Engine-Anweisungen. Es ist kein Skript-Interpreter. Es generiert keine zusätzlichen Bilder automatisch und verlangt keine neuen Datenbanktabellen. Alte Spielstände ohne Begegnungsobjekt ändern ihr Verhalten nicht. Der JSON-Snapshot reproduziert Spielereignisse und Kampfergebnisse für denselben Startzustand, Seed und dieselben Aktionen; ausschließlich reale Laufzeit-/Zeitstempelwerte können abweichen.

Testdatei: `tests/test_encounter_rules.py` (Konflikte, Ablauf, Warnungen, Synchronisierung, Stabilitätsgrenzen, Reverse Initiative, False Awakening, Bossphasen, Ressourceneffekte, Ebenenauswahl, Bildwiederherstellung und Legacy-Replay).
