# Optionale Charakteridentitäten und Kostümvarianten (v1.6.0)

## Benutzung

In **Ascendant** enthält das Charakterdossier einen Abschnitt **Bürgerliche und übermenschliche Identität**. Bürgerlicher Name, Alias, Spezies, Kräfteursprung, Gesinnung und Organisation sind voneinander getrennt. Kräfteursprung, Gesinnung und Organisation verwenden die vorhandenen, unabhängig auswählbaren Gruppierungen des Moduls. Gemischte Teams bleiben möglich. Die erzählerischen Felder für Öffentlichkeit, Schwächen, Erzfeinde und besondere Ereignisse sind keine Kampfboni oder Spielwerte und können ausdrücklich bearbeitet werden.

Unter **Kostüm- und Portraitvarianten** können Spieler eine bestehende Vorlage (Original, bürgerlich, taktisch, gepanzert, klassisch, kosmisch, korrumpiert, ultimativ, individuell), eine eigene Beschreibung, einen optionalen Namen, den aktuellen oder einen neuen Seed und optional einen gespeicherten Artstyle wählen. Die neue Variante wird als eigenes, privates Bild generiert; das aktuell sichtbare Portrait bleibt unverändert. Bilder können auch manuell hochgeladen werden. Die Galerie ermöglicht Auswahl, Umbenennung, Favorisierung, Bildvorschau und Löschen inaktiver Varianten. Ein aktives Bild kann erst gelöscht werden, wenn ein anderes gewählt wurde. Die Aktion entfernt den Galerienachweis, nicht eine eventuell noch an anderer Stelle referenzierte Mediendatei.

Die Engine ersetzt bei der Kostümgenerierung nur die Kleidungshinweise im Portraitprompt. Gesichtsmerkmale, intrinsische Anatomie, Spezies, Körperbau, Manifestation, Alter und andere persönliche Erscheinungsmerkmale bleiben in der Beschreibung erhalten. Das Ergebnis ist weiterhin Text-zu-Bild: eine perfekte Gesichtsübereinstimmung ist nicht garantiert. Es werden keine neuen obligatorischen Referenzbildmodelle benötigt oder installiert. Vorhandene Text-zu-Bild-Workflows bleiben unverändert nutzbar.

Kostüme gewähren keine Kampfwerte. Die zugrunde liegende Charakteridentität, Level, Talentbäume, Erfahrung, Ränge, Traits, Potential, Ausrüstung und Fähigkeiten bleiben auch beim Wechsel des aktiven Portraits unverändert.

## Modulkonfiguration

Der optionale Eintrag `identity_rules` in der Manifest-Inhaltszuordnung verweist auf `content/identity_rules.json`. Ohne Datei oder bei `enabled: false` ist das System deaktiviert. Bestehende Module und Spielstände werden nicht migriert oder nachträglich mit neuen Aliasen versehen.

```json
{
  "enabled": true,
  "origin_group": "power_origin",
  "alignment_group": "alignment",
  "organization_group": "organization",
  "alias": {
    "prefixes": ["Rift", "Azure"],
    "suffixes": ["Weaver", "Signal"],
    "standalone": ["Prismwake"],
    "class_keywords": {"gravity_manipulator": ["Orbit", "Tidal"]},
    "origin_keywords": {"mutants": ["Flux", "Gene"]},
    "alignment_keywords": {"hero": ["Dawn", "Guard"]}
  },
  "costume": {
    "presets": [
      {"id":"original", "name":"Original Costume", "name_de":"Originalkostüm", "prompt":"Unique signature costume"},
      {"id":"custom", "name":"Custom Costume", "name_de":"Eigenes Kostüm", "prompt":"Use the requested clothing design"}
    ],
    "palettes": [["dark blue", "silver"]],
    "emblems": ["offset hexagons"],
    "styles": ["structured fabric panels"],
    "headwear": ["unmasked face"],
    "outerwear": ["no cape"],
    "class_hints": {},
    "origin_hints": {},
    "alignment_hints": {},
    "organization_hints": {}
  },
  "narrative": {
    "weaknesses": ["Avoids public attention"],
    "nemeses": ["The Hollow Surveyor"],
    "events": ["Protected an anonymous witness"],
    "alias_reasons": ["A promise made to an ally"]
  },
  "narrative_de": {
    "Avoids public attention": "Meidet öffentliche Aufmerksamkeit"
  }
}
```

Alle referenzierten Gruppierungs- und Klassen-IDs müssen im Modul existieren. Ursprünge und Gesinnungen können sich thematisch in Aliasbestandteilen und Kostümhinweisen widerspiegeln, ohne dass Gesinnung oder Zugehörigkeit daraus abgeleitet werden. Gruppierungsmitglieder können bereits über das generische `visual`-Schema besondere anatomische Hinweise definieren; deren Angaben werden im Prompt bewahrt. `original` und `custom` sind notwendige Vorlagen. Das Modul kann beliebig viele weitere Vorlagen bis zum Validierungslimit hinzufügen. Kostümwerte sind ausschließlich kosmetische Beschreibungstexte, keine auswertbaren Formeln oder Skripte.

Aliaszuweisung ist seed-deterministisch, nutzt bevorzugt Klassen-/Ursprungsbegriffe, prüft Profil- und Warteschlangenreservierungen und weicht bei Kollisionen deterministisch auf weitere Kombinationen aus. Das LLM erhält den festgelegten Alias und die unabhängigen Identitätsmerkmale nur als Kontext; es darf diese nicht umdefinieren. Beim Import eines Charakters in dasselbe Profil bleibt ein Alias erhalten, sofern er noch frei ist; andernfalls wird eine neue eindeutige Kombination zugewiesen. Bestehende Aliasnamen ohne Konflikt bleiben erhalten.

## Speicherung und API

`Character.state.identity_profile` enthält private narrative Angaben; `base_costume` beschreibt die ursprüngliche Kleidung; `assigned_alias` ist die deterministische Namensreservierung. Das aktive Bild bleibt `Character.portrait`; die schon vorhandenen `private_art_current`- und `private_art_history`-Datensätze tragen optional ein separates `costume`-Objekt. Die Bildreferenzen bleiben owner-lokal. Charakter-/Team-/Profil-Exporte enthalten die Varianten und ihre Medien, und der Import ordnet die Medien-IDs neu zu. Reguläre Portraitneugenerierung bewahrt die frühere Variante. Die Costume-Generierung verwendet den bestehenden seriellen Bildworker und ändert den aktiven Portraitverweis nicht automatisch.

- `GET /api/characters/{id}/costumes` – Identitätsdaten, Vorlagen, Varianten, aktives Bild, Warteschlange
- `POST .../costumes/generate` – kosmetische Variante mit `preset`, `prompt`, `name`, `seed_mode`, optional `seed`/`style_id`
- `POST .../costumes/upload` – bereits dem Profil gehörendes `media_id` als Variante übernehmen
- `POST .../costumes/{media_id}/select` – aktives Portrait auswählen
- `PATCH .../costumes/{media_id}` – Name/Favorit ändern
- `DELETE .../costumes/{media_id}` – inaktive Variante entfernen
- `POST .../costumes/jobs/{job_id}/retry` oder `/cancel` – fehlgeschlagene bzw. wartende Aufträge verwalten
- `PATCH /api/characters/{id}/identity-profile` – rein narrative Angaben bearbeiten

Die Galerie ist auf 64 Varianten je Charakter begrenzt. Generatorfehler lassen ältere Bilder unangetastet. Alle Endpunkte prüfen den Eigentümer; kein anderer Account kann private Kostüme auswählen oder löschen.
