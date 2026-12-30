# Variable Ausrüstung in Worldbound 1.1

Die Engine speichert Ausrüstung unter der konkreten Slot-ID; die alten IDs `armor`, `tool`, `accessory` bleiben voll gültig. Ein Modul kann 1–32 Slot-IDs mit eigenen Namen definieren. Mehrere Slot-IDs dürfen dieselbe **Slotart** aus `slot_metadata.type` besitzen (beispielsweise `ring_left`, `ring_right` beide als `ring`). Über `slot_metadata.optional` und `slot_requirements` lassen sich optionale beziehungsweise Klassen- und Gruppierungs-Bedingungen ausdrücken. Ausrüstung ist grundsätzlich optional; der Mechanikkern verlangt keine vollständige Kleidung.

## Kategorien und konkrete Slotbelegung

`content/gear_rules.json`:

```json
{
  "slots": ["main_hand", "off_hand", "ring_left", "ring_right"],
  "slot_labels": {
    "main_hand": "Main Hand",
    "off_hand": "Off Hand",
    "ring_left": "Left Ring",
    "ring_right": "Right Ring"
  },
  "slot_metadata": {
    "main_hand": {"type": "hand", "optional": true},
    "off_hand": {"type": "hand", "optional": true},
    "ring_left": {"type": "ring", "optional": true},
    "ring_right": {"type": "ring", "optional": true}
  },
  "categories": {
    "short_sword": {
      "id": "short_sword",
      "name": "Short Sword",
      "description": "A one-handed sporting implement.",
      "icon": "target",
      "icon_prompt": "Centered antique sword emblem",
      "prompt": "Full isolated ancient sword object",
      "slots": ["main_hand", "off_hand"],
      "slot_requirements": {"off_hand": {"classes": ["duelist"]}}
    },
    "long_bow": {
      "id": "long_bow",
      "name": "Long Bow",
      "description": "Consumes both hands.",
      "slots": ["main_hand"],
      "occupies": {"main_hand": ["off_hand"]},
      "requirements": {"classes": ["archer"]},
      "affix_scale": 1.5
    },
    "ring": {
      "id": "ring",
      "name": "Ring",
      "slots": ["ring_left", "ring_right"]
    }
  }
}
```

Der Ausschnitt erläutert nur die neuen Felder, nicht das vollständige Pflichtgerüst. `gear_rules.bases` bleibt ein Objekt pro **nativer Drop-Slot**. Jeder Basistyp besitzt eine stabile `id`, `name`, `visual` und optional `category`. Kategorien können die Basis-Affix-Pools durch eigene `affixes` ersetzen, die Wahrscheinlichkeitsskala `affix_scale` (0,2–2) festlegen, `rarities` und `sets` auf gültige IDs beschränken sowie eigene Visualisierungsprompts anbieten. Der konkrete Basistyp (auch ein fester Kataloggegenstand) kann `slots` auf eine Teilmenge und `occupies` auf eine andere Belegung verfeinern. Beispielsweise kann ein langer Speer beide Hände beanspruchen, ein kurzer Speer derselben Kategorie dagegen nur die Haupthand. `slot_exclusions` definiert gegenseitig ausschließende Slots.

Voraussetzungen sind deklarative Listen unter `requirements`: `classes`, `factions`, `species`, `subtypes`, `origins` sowie `group:<dimension>`. Alle angegebenen Dimensionen müssen zutreffen; innerhalb einer Dimension genügt ein passender Wert. Eine alternative Slotbelegung kann zusätzliche Regeln besitzen. `binding_chance` steuert beim generierten Basistyp, wie häufig seine zusätzlichen Voraussetzungen auf einen gewürfelten Gegenstand angewendet werden. Die Regeln gelten serverseitig, auch wenn ein Client das Feld manipuliert.

Die Instanz enthält ihren ursprünglichen `slot`, bei angelegten Items außerdem `equipped_slot`. Im Charakter wird nur **ein** Snapshot am Anker gespeichert; bei einer anderen als der nativen Belegung enthält er `native_slot`. `occupied_slots` und `occupancy_by_slot` beschreiben belegte Slots. Ein zweihändiges Item wird deshalb für Stats und Set-Boni genau einmal gezählt. Anlegen einer inkompatiblen Kombination ersetzt die kollidierenden Gegenstände sicher durch Rückgabe an das eigene Inventar. Leere Slots und vorhandene unpassende Gegenstände sind möglich; letztere liefern keine Kampfvorteile, solange die Voraussetzungen nicht erfüllt sind. Bestehende 1.0.x-Instanzen benötigen keine Datenbank-Neuanlage.

## Sets und passive Effekte

`gear_rules.sets.<id>.bonuses` kann beliebige erreichbare Stückzahlen definieren, etwa `"2"`, `"4"` und `"6"`. Die Engine aktiviert alle erreichten Schwellen. Pro Anker wird höchstens ein Gegenstand gezählt. Optionales `passive_effects` am Set bildet dieselben Schwellen auf Effektlisten ab. Kategorien sowie konkrete feste/generierte Basistypen können ebenfalls eine `passive_effects`-Liste angeben.

Unterstützte deklarative Ausrüstungspassiva: `passive_mod` (bekannter Stat), `passive_type` (bekannter Schadenstyp), `opening_shield`, `round_heal`, `counter`, `passive_reflect`. Jede einzelne Stärke ist auf 0,06 begrenzt; die Engine deckelt zusätzlich die Summe gleicher Ausrüstungspassiva pro Charakter (z.B. Runde-Heilung 0,03, Eröffnungsschild 0,12, allgemeine passive Boni 0,08). Andere Waffen- oder Zaubermechaniken benötigen eine deklarativ unterstützte Operation; keine Python-Ausdrücke.

Underworld Dynasty und Modern Horror verwenden ihre bisherigen drei Slotarten und Stufenwerte ohne neue Passiva. Arena verteilt den bisherigen Ausrüstungs-Statetat auf zehn Slots, skaliert echte zweihändige Gegenstände moderat und nutzt 41 thematische Sets. Ausrüstungsraritäten sind unabhängig von der Anzahl Charakterränge: `rarities`, `prefix` und `rarity_weights` besitzen dieselbe Länge; die Gegenstands-Rangvoraussetzung wird an die Charakter-Rangskala angepasst.

## Werkstattressourcen

Optional `gear_rules.material_definitions` als Liste stabiler IDs, Namen und Icon-Prompts (1–40). Fehlt die Liste, gelten die gewohnten `components`, `alloy`, `cores`. `workshop_materials` bildet diese drei bewährten Kostenrollen auf definierte IDs ab; mehrere Rollen dürfen dieselbe ID verwenden. `workshop_extra` ergänzt pro `salvage`, `upgrade` oder `reroll` feste Mengen weiterer Material-IDs. Markt-, Fraktions- und Belohnungstabellen nutzen die tatsächlichen Material-IDs. Neue leere Wallet-Einträge werden mit Null ergänzt, unbekannte IDs abgelehnt. Arena verwendet dieselben technischen IDs wie bisher, mit antikem Branding.

## Automatische Ausrüstung und Presets

`POST /api/gear/auto-equip` mit `{"character": "...", "confirm": false}` erstellt eine unverbindliche Vorschau. Die Engine sucht eine begrenzte Menge guter Kandidaten je Slot, berücksichtigt Set-Boni, kompatible Alternativanker, Inventarmengen und die echte Statberechnung. Sie nimmt niemals Gegenstände anderer Rekruten. `confirm: true` und unveränderter `preview_token` wenden die gesamte neue Belegung atomar an. Das ist eine deterministische, begrenzte Suche, keine mathematische Garantie über alle Kombinationen beliebig großer Inventare.

Presets speichern konkrete Anker samt Inventarreferenzen; blockierte Slots werden abgeleitet, nicht doppelt gespeichert. Anlegen eines Presets ist transaktional und benötigt eine unveränderte Vorschau sowie explizite Zustimmung zu etwaigen Übertragungen von anderen eigenen Rekruten.

`gear_rules.enemy_equipment` kann optional für temporäre Gegner aktiv sein. Die Begrenzung besteht aus `min_rank`, `min_level`, `base_items`, `max_items` und `levels_per_item`. Gegner erhalten ausschließlich regelkonforme Snapshots; sie erzeugen keine Inventargegenstände im Konto. Arena verwendet maximal vier solcher Gegenstände ab Rang 3 und Level 22. Frühere Module bleiben unverändert.

## Tests

`pytest tests/test_variable_equipment.py` prüft Kategorien, variable Slotarten, zwei Hände, Mehrfachslots, Klassenanforderungen, Set-Schwellen, Material-IDs, Presets, Übertragung, Werkstatt und Auto-Ausrüstung. Die älteren Tests für drei Slots und portable Profile bleiben erhalten.
