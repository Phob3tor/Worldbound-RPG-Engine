# Individuelle Traits und Attributspotenzial – Worldbound 1.5

Worldbound würfelt zwei voneinander getrennte, dauerhafte Individualisierungen eines neu generierten Charakters. Die Engine besitzt 114 zweisprachige generische Traits. Module können weitere hinzufügen oder den jeweiligen Bereich ganz abschalten. Die Engine übernimmt nicht die Vorschläge eines LLM als Spielwerte.

## Bestehende Spielstände

Ein Charakter ohne `individualization_version` bleibt unverändert. Bei einem solchen Charakter zeigt das Dossier **C** für jedes Attribut und keine Traits an. Die Stärke, Ausrüstung, Erfahrungspunkte und Level eines vor dem Update existierenden Charakters bleiben unberührt. Es gibt keine automatische Nachberechnung oder Rechte-verändernde Migration.

Der Benutzer kann genau einen solchen Charakter im Charakterdossier ausdrücklich individualisieren. Die Bestätigung weist darauf hin, dass sich dadurch abgeleitete Kampfwerte und die Entwicklung ab sofort ändern können. Der Vorgang bleibt einmalig und speichert nur `individualization_version`, `traits`, `attribute_potential`, einen Zeitstempel sowie einen Historieneintrag. Identität, Progression, Ausrüstung, bisheriges Training und Portrait bleiben erhalten. Aktive Kämpfe, Auto-Farming und Expeditionen müssen zunächst beendet sein.

## Optionale Moduldatei

Die Datei `content/individualization.json` wird in der Manifest-Content-Map unter dem Schlüssel `individualization` eingetragen. Ohne Datei gelten die Standardregeln.

```json
{
  "traits_enabled": true,
  "potential_enabled": true,
  "include_biography": true,
  "trait_count_weights": {"0": 10, "1": 35, "2": 40, "3": 15},
  "kind_weights": {"positive": 45, "negative": 25, "mixed": 30},
  "potential_weights": {"F": 4, "E": 8, "D": 17, "C": 32, "B": 24, "A": 10, "S": 4, "SS": 1},
  "potential_multipliers": {"F": 0.84, "E": 0.90, "D": 0.96, "C": 1, "B": 1.04, "A": 1.08, "S": 1.14, "SS": 1.20},
  "exclude_traits": ["fragile"],
  "caps": {"hp": 0.08},
  "traits": [
    {
      "id": "expert_tracker",
      "name": "Expert Tracker",
      "name_de": "Erfahrener Spurenleser",
      "description": "Finds promising paths during travel.",
      "description_de": "Findet auf Reisen vielversprechende Wege.",
      "kind": "positive",
      "weight": 1,
      "effects": {"expedition_reward": 0.09, "attribute:perception": 0.02},
      "excludes": ["poor_sense_of_direction"]
    }
  ]
}
```

`classes`, `class_tags`, `species`, `subtypes` und `factions` sind optionale Listen der zulässigen Klassenschlüssel, Tags, Spezies-IDs, Unterarten oder Fraktions-IDs. Zusätzlich kann `groups` eine Map aus Gruppierungsdimensionen auf erlaubte Mitglieds-IDs enthalten (z. B. `{"power_origin":["cosmic"]}`); verschiedene Einschränkungsachsen müssen gleichzeitig passen. Ausschlüsse gelten in beiden Richtungen. Modul-IDs der Traits dürfen generische IDs nicht überschreiben. Das Modul kann generische Traits über `exclude_traits` deaktivieren und zusätzliche eigene Definitionen liefern. Ein Modul muss alle referenzierten IDs kennen; die Validierung lehnt unbekannte oder unzulässige Felder ab.

Die Anzahl kann von 0 bis maximal 4 konfiguriert werden. Die Auswahl erfolgt erst nach der Klassenzuweisung und nutzt einen eigenen stabil gehashten Seed-Bereich. Ein separater, attributbezogener Seed bestimmt die Potenzialstufen. Seltenheit und Geschlecht verändern die Potenzialwahrscheinlichkeiten nicht. Zulässige Trait-Pools können durch Klasse/Spezies absichtlich unterschiedlich sein. Die Auszahlung eines höheren Rekrutierungsrangs ändert die Chance auf eine bestimmte Potenzialstufe nicht.

## Potenzial und Wachstum

Für jedes tatsächliche Modul-Attribut wird eine Stufe F–SS bestimmt, unabhängig davon, ob ein Modul zusätzliche Attribute besitzt. `potential_multipliers` skaliert **ausschließlich** den auf das aktuelle Level zurückgehenden Wachstumsterm der bestehenden primären Attributformel:

```text
Primärattribut = (Grundwert + Aptitude + Rangbonus
                + (Level-1) × growth_scale × individuelles Growth × Potenzialmultiplikator
                + Training) × Talentmodifikator × Trait-Attributmodifikator
```

Die Potenzialkurve ist monoton, C muss exakt 1.0 sein, der zulässige globale Bereich ist 0.80–1.25. Neben der Kurve bleiben die bisherigen Klassen-/Speziesmerkmale, Level, aktueller Rang, Talente und Ausrüstung wirksam. Niedrige ursprünglich gezogene Ränge können gute Potenziale besitzen, müssen aber weiterhin die bisherigen Aufstiegsanforderungen erfüllen. Stufen und Traits bleiben bei Beförderungen unverändert.

## Effekte und harte Obergrenzen

Werte sind Dezimalbruchteile. `0.05` bedeutet +5 %, bei Trefferchance/Statusresistenz +5 Prozentpunkte. Alle aktiven Traitwerte eines Schlüssels werden addiert und an der globalen Grenze gesättigt; ein Modul darf seine Grenzen in `caps` senken, nicht erhöhen.

| Effektschlüssel | Wirkung | Maximale kumulative Abweichung |
|---|---|---:|
| `hp`, `attack`, `defense`, `initiative` | Relative Änderung der abgeleiteten Werte | ±10 % |
| `attribute:<id>` | Relative Änderung des jeweiligen Primärattributs | ±6 % |
| `accuracy`, `evasion`, `crit`, `status_accuracy`, `status_resistance`, `resistance` | Additive Wahrscheinlichkeitspunkte | ±5 PP |
| `crit_damage` | Additiver Krit-Multiplikator | ±10 PP |
| `resistance:<damage_id>` | Additive Resistenz des angegebenen Modultyps | ±12 PP |
| `xp`, `expedition_reward` | Erfahrung bzw. Expeditionspunkte und Materialien; keine Tokenvermehrung | ±15 % |
| `team_synergy` | Verstärkt/abschwächt eigene bestehende Team-Synergieeffekte | ±8 % |
| `team_support` | Lebende Verbündete erhalten Angriff/Verteidigung; gesamtes Team gedeckelt | ±6 % |
| `resource_regen` | AP und moduldefinierte Ressourcen, mit Bruchteilspeicher über mehrere Runden | ±25 % |
| `low_hp_healing`, `low_hp_damage` | Erhaltene Heilung bzw. direkter Schaden bei unter 35 % LP | ±12 % |
| `last_ally_damage` | Direkter Schaden als letzter lebender Rekrut im Team, ohne Beschwörungen | ±12 % |
| `support_healing` | An andere lebende Verbündete gegebene Heilung | ±12 % |

Die beiden bedingten Schadenseffekte zusammen sind zusätzlich auf ±15 % beschränkt. Effekte werden beim Start eines Kampfes als Teil des vorhandenen Kampf-Snapshots eingefroren; bereits laufende alte Kämpfe bekommen keine neuen Effekte. Eine im Sandbox-Editor geänderte Klasse kann vorhandene klassengebundene Traits vorübergehend inaktiv machen, würfelt sie aber nicht neu aus. Eine Modul-Deaktivierung schaltet Wirkungen ab, ohne IDs oder Stufen aus dem Spielstand zu entfernen.

## LLM und API

- Biografie-Prompts bekommen nur die bereits ausgewählten, unveränderlichen Trait-IDs und zweisprachigen Erzählbeschreibungen, keine numerischen Werte. Die Engine ignoriert vom LLM eingeschleuste Trait-/Potenzialfelder. `include_biography: false` unterbindet die Übergabe der Eigenschaften für das gesamte Modul. Im Profil kann außerdem die Checkbox für die Erwähnung der Traits in den Biografie-Einstellungen (`bio_include_traits: false`) deaktiviert werden.
- `GET /api/content` liefert `individualization` mit Katalog, Effektbeschriftungen, Stufenfarben, Wahrscheinlichkeiten und Caps.
- `GET /api/characters` und das Charakterdossier liefern `individualization` mit aktiven/inaktiven Traits, Potenzial je Attribut, Durchschnitt, Stärken/Schwächen und Spezialisierung. Filter `trait=<trait-id>`, `potential_min=<grade>` und `sort=potential|potential_asc` werden vor der Pagination auf die zugänglichen Charaktere angewandt.
- `POST /api/characters/{id}/individualize` mit `{"confirm":true}` individualisiert einen bislang neutralen eigenen Rekruten einmalig. Die Authentifizierung und Profiltrennung bleiben dieselben wie für sämtliche Charakter-Änderungen.
- Export und Import erhalten Trait-IDs und Potenzialstufen; die Validierung akzeptiert neutrale alte Zustände und lehnt unbekannte IDs, unzulässige Grade und widersprüchliche Trait-Listen ab.

Automatisierte Tests prüfen u. a. stabile Seeds, Modulrestriktionen, Potenzialkurven, Grenzen, Level/Beförderungen, Neutralität alter Daten, API-Filter, die ausdrücklich bestätigte Migration und repräsentative automatisierte Kämpfe. Diese Tests bestätigen technische Wirkung und Begrenzung, nicht perfekte Balance jeder denkbaren Charakterkombination.
