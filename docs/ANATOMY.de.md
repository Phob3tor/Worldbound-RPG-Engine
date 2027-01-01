# Modulare Anatomie, Taxonomie, Lebensräume und Kompendium (1.8)

## Aktivierung (optional)

Ergänze Manifest `content` um `"anatomy": "content/anatomy.json"` und optional `"compendium": "content/compendium.json"`. `enabled: true` aktiviert das jeweilige System, eine fehlende Datei beziehungsweise `enabled: false` behält das frühere Verhalten. Eigene IDs sind möglich, keine Engine-Änderung für neue Körperformen. IDs veröffentlichter Varianten, Klassen, Fähigkeiten und Ausrüstungsslots dürfen nicht nachträglich umbenannt werden, solange Spielstände sie referenzieren.

## Taxonomie

Die bestehenden Speziesprofile gruppieren Varianten anhand der primären Modulgruppe. Jede konkrete Variante in `subtypes` bekommt die Felder `taxon_id` (stabile biologische Art-ID), `taxon_name`, `variant_kind` (`species`, `subspecies`, `breed`), `scientific_name`, `anatomy_id`, `size_id`, `movement_ids`, `habitat_ids`, `natural_slots`, gegebenenfalls `allowed_classes` und `lifespan_years: [min,max]`. Mehrere Rassen einer Art teilen sich die Taxon-ID; sie besitzen weiterhin jeweils eine eigene Varianten-ID. Beispiel: Beagle und Labrador Retriever können beide die Taxon-ID des Haushundes verwenden, aber unterschiedliche reale Merkmale als Varianten definieren. Fiktive Kreaturentypen in anderen Modulen können eigene Taxon-IDs verwenden. Altersphase wird aus dem Seed bestimmt, nicht vom LLM; technische Legacy-Alterswerte dienen nur intern der Spielmechanik.

## `anatomy.json`

- `types`: frei definierbare Körperformen; `allowed_movements`, `allowed_slots`, optional `allowed_classes`, `allowed_abilities`, `denied_abilities`, `status_immunities`, `modifiers`, `damage_resistances`.
- `sizes`: eigene Größenklassen mit kleinen `modifiers` und ggf. Widerständen. Die Größe bestimmt nicht den Seltenheitsrang und ist kein globaler Angriffs- oder HP-Multiplikator.
- `movements`: mehrere Bewegungsarten pro Individuum. Optional begrenzte `ground_mitigation` (bis 25 %) gegen explizit bodengebundene Fähigkeiten, `withdraw_status` als zeitbegrenzter Rückzug. Flächenangriffe, ausdrücklich konfigurierte Gegenfähigkeiten und der Fall ohne sichtbares Ziel umgehen die Zielprioritätsregel.
- `habitats`: `scene_ids` der bereits registrierten Bild-/Kampfszenen, optionale `matched_modifiers` und `movement_bonuses` für konfigurierte Bewegungsarten. Beide Seiten erhalten dieselben Regeln. Ein Lebensraum kann mehreren Szenen zugeordnet sein, nicht jedoch eine Szene zu mehreren Habitat-IDs.
- `class_requirements`: Auswahlbedingungen `anatomies`, `sizes`, `movements`, `habitats`, `taxa` intersect mit vorhandenen Klassen-, Gruppen- und Variantenregeln. Dieselben Selektoren stehen Fähigkeiten und geeigneten Ausrüstungsanforderungen zur Verfügung. Größen-/Bewegungsmodifikatoren wirken bewusst moderat und sind serverseitig gekappt.

Das konkrete Beispiel `module-template/lantern-frontier/content/anatomy.json` enthält zwei Körperformen ohne Auswirkungen auf alte Module. `modules/wild-dominion/content/anatomy.json` demonstriert eine komplexe Nutzung.

## Anpassungen und Kompatibilität

Das bekannte Ausrüstungssystem bleibt erhalten; ein Modul definiert eigene Slots in `gear_rules.json`. Die Schnittmenge aus Körperform und konkreter Variante begrenzt, welche Slots genutzt werden dürfen. Katalogdrops, generierte Basen, Sets, Ausrüstung und Profilimport müssen die Kompatibilitätsregeln respektieren. Natürliche Anpassungen in Wild Dominion werden als abstrakte Fähigkeiten/Eigenschaften beschrieben, nicht als Gegenstände, die ein Tier trägt.

## Kompendium

`compendium.json` enthält `enabled`, `name`, optional `description` und Entdeckungs-`achievements`. Die Metriken `compendium_taxa`, `compendium_variants` und `compendium_groups` zählen entdeckte, unterschiedliche IDs. Das Backend erfasst Nicht-Gegner-Rekruten pro Profil, mit stabiler specimen-ID, höchsten Rängen/Leveln und bekannten Fähigkeiten; Entdeckungen bleiben bei Archivierung/Löschung erhalten. Profil-ZIP erhält den Datensatz; wiederholte Imports derselben Abstammung erhöhen nicht den historischen Zähler. Keine Ansicht gibt fremde Profile preis.

## Namen und Prompts

`names.name_mode: "mononym"` erlaubt individuelle Einzelnamen. Verwende weiterhin `first`, `last` und `alias` für Schema-Kompatibilität; `last` wird im Mononym-Modus nicht ausgewählt. Die Engine reserviert Namen unabhängig vom LLM und normalisiert Anzeige ohne überzählige Leerzeichen. Portrait- und Biografiedefinitionen sollten anatomische Fakten und reale Erscheinungsformen als positive, vorrangige Beschreibung verwenden. Humanoide Module behalten ihre vorhandenen Prompts; globale FLUX/LLM-Konfigurationen werden nicht überschrieben.

Für die tatsächlichen Bounds und Kreuzreferenzprüfungen siehe `backend/ud/anatomy.py`, `backend/ud/compendium.py`, `scripts/validate_modules.py` und die Schemata. Die Python-Registry ist bei mehreren Datenquellen autoritativ; ein JSON-Schema allein ersetzt nicht die Modulvalidierung.

Für natürliche Tierdarstellungen kann das Modul `subject_kind: "natural_animal"` in der Promptkonfiguration aktivieren. `catalog.habitat_art` beschreibt optionale Bilder `[label, scene, description]`, `generation.module_logo_prompt` den generierbaren Modul-Logo-Prompt und `generation.catalog_equipment_icons: true` Zusatzicons für Kataloganpassungen. Alle drei Asset-Arten nutzen die gemeinsame Modul-Pipeline; persönliche Einstellungen und bereits generierte Varianten bleiben erhalten.
