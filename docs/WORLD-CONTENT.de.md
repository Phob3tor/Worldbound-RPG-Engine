# Worldbound: Weltinhalte und Spielphasen

Die Server-Engine nutzt vier zusammenhängende deklarative JSON-Dateien aus dem Modulmanifest. Beispiele finden sich in den vollständigen Modulen Underworld Dynasty und Modern Horror. Modul-IDs, Encounter-IDs, Phasen- und Belohnungsregeln bleiben für bestehende Profile stabil. Eine Änderung von IDs kann vorhandene Freischaltungen ungültig machen; Anzeigenamen und Beschreibungen dürfen dagegen geändert werden.

## Kampagne (`content/campaign.json`)

Ein Array aus Kapiteln; jedes Kapitel enthält `id`, `name`, `story`, `color`, optional `background` und eine Liste `missions`. Missions-IDs sind modulweit eindeutig. Missionen tragen `id`, `name`, `story`, `rank` (1–6), `level` (1–150), `size` (1–5 Gegner), `reward` (0–1000) und eine Hintergrund-ID aus `prompts.catalog.scenes`. Die Reihenfolge definiert die Freischaltung.

Ohne `encounter` erstellt die Engine Gegner reproduzierbar aus Mission, Rang und Level. Mit `encounter` enthält die Mission exakt `size` Objekte mit `name`, `archetype` (Klassen-ID), optional `faction_id`, `level`, `appearance` und optional `resistances` (Schadentyp-ID → Zahlenwert). Zusätzlich sind `difficulty` und `round_limit` erforderlich. Bei expliziter Spezies/Fraktion wird die Klassenkompatibilität validiert. Ein `boss`-Objekt macht den ersten Gegner zum Boss; es verwendet die unten definierten Phasenfelder.

## Dungeons und Bosse (`content/bosses.json`)

Die Dungeonliste besteht aus Bossbegegnungen. Objektfelder: `id`, `name`, `description`, `background`, `color`, `archetype`, `minion_archetype`, optional explizite `faction_id` und `minion_faction_id`, `rank`, `level`, optional `portrait_hint`, `set_id` und `set_name`. Bossstufen sind in Version 1.0 die stabilen Engine-IDs `street`, `elite`, `legendary`; ihre sichtbaren Namen, Stärkemultiplikatoren, Gegnerzahl und Belohnung sind in `world_rules.boss_tiers` festgelegt.

Bossphasen bestehen aus `hp_factor` und `attack_factor` der Begegnung sowie einem Array `phases`. Jede Phase enthält `name`, `description`, `telegraph`, `threshold` (HP-Anteil; erste Phase exakt 1.0; streng fallend), `mechanic`, `power` und je nach Mechanik `status`, `damage_type`, optional `theme` für die Animation. `entry_shield` sowie Multiplikatoren `attack`, `defense`, `initiative` sind optional.

| Mechanik | Bedeutung |
|---|---|
| shield | Schutzbarriere als Anteil maximaler LP |
| repair | Heilung, die keine bereits überwundene Phase zurücksetzt |
| strike | LP-basierter Einzelzielschaden |
| pulse | LP-basierter Flächenschaden |
| feedback | Flächenschaden und AP-Entzug |
| pulse_debuff | Flächenschaden und Status |
| drain | 1 AP Entzug |
| debuff | definierte Schwächung |
| purge | entfernt einen positiven Effekt je lebendem Herausforderer |

Alle Schadensmechaniken brauchen einen bekannten `damage_type`. Legacy-Phasen aus Underworld Dynasty nutzen die entsprechenden früheren Standardtypen. Das Limit für LP-basierte Macht beträgt 0.25, Werte für Heilung und Schilde werden ebenfalls geprüft. Pro Boss sind 1–5 Phasen möglich. Die Engine verarbeitet die Mechaniken serverseitig, der Modulordner enthält keinen ausführbaren Kampfcode. Eine Phasenschwelle begrenzt HP-Schaden; die nächste Phase beginnt automatisch, um einen sofortigen Durchlauf durch sämtliche Phasen zu verhindern.

## Raids (`content/raids.json`)

Ein Array mehrstufiger Begegnungen. Raids haben `id`, `name`, `description`, `background`, `color`, `set_id`, `set_name`, `reward` und 1–10 `stages`. Jede Stage umfasst `id`, `name`, `description`, `background`, Rang, Level, Größe, Schwierigkeit, Rundenlimit, `recovery` (Heilanteil zwischen Begegnungen, 0–0.30) und eine nichtleere Liste aus `modifiers`. Mindestens eine Stage referenziert einen realen `boss_id` mit `boss_tier`.

Die Engine wählt pro Stage einen deterministischen Modifier aus `world_rules.raid_modifiers`. Unterstützt werden Stat-Multiplikatoren, Anfangsschild, Status oder AP-Änderung für Team A/B. Route, Bosse, Bossstufen und Modifier werden als Snapshot gespeichert; ein Neustart unterbricht einen Raid nicht.

## Weitere Weltregeln (`content/world_rules.json`)

- `default_scene`: vorhandene generische Hintergrund-ID.
- `legacy_campaign_anchor` und `legacy_campaign_expansion`: nur für die alte Kompatibilitätsreihenfolge notwendig; neue Module verwenden `null`.
- `tower`: 40 Etagen in 8 Gruppen zu je fünf Stufen (v1.0-Protokoll), `bands` enthält pro Gruppe Name, Beschreibung, Rang, Anfangslevel, Levelschritt, Gegnerzahl, Schwierigkeit, Hintergrund. `compositions` enthält Listen aus bekannten Klassen-IDs. `milestone_tokens` ordnet jeder fünften Stufe eine Token-ID zu. `set_id` verweist auf ein gültiges Ausrüstungsset. Mit `scaling` definiert das Modul Startwerte, Wachstum oberer Etagen, Rundenlimits und die Koeffizienten von Trainings-, Promotion- und XP-Belohnungen sowie frühe und späte Gear-Anzahl. Etagen werden sequenziell freigeschaltet und die Erstbelohnung ist einmalig.
- `bounty`: tägliche Kopfgeld-Protokollstufen `street`, `veteran`, `legendary` mit Level-/Rangbereichen, Schwierigkeitsgrad, Gegnerzahl, Skalierung, Rundenlimit und Belohnungen. Namensbestandteile, Hintergründe und bevorzugte unterstützende Klassen sind deklarativ.
- `expeditions`: Routen mit eindeutigen IDs, Beschreibung, Mindestlevel und Mindest-Rang, Teamgröße (1–3), Dauer (60–604800 Sekunden), optionalem Hintergrund und Belohnung (Training, Promotion, Materialien, Token).
- `challenges`: modulspezifische Titel und Beschreibungen der wöchentlichen Beschränkungen. `daily` legt Rang, Level, Gegnergröße, Schwierigkeit, Rundenlimit, Resistenzgrenzen und die Belohnung des rotierenden Bosses fest. `weekly` definiert die beiden Prüfungen mit Rang, Level, Gegnergröße, Schwierigkeit und maximalem Rang bzw. erforderlicher Fraktionsgröße sowie gemeinsamen Belohnungen. Engine-Slots und auswählbare Regeln bleiben aktuell stabil.
- `quests`: Tagesgruppen und Wochengruppen; jede Gruppe erzeugt einen deterministischen Tages- bzw. Wochenauftrag aus der Liste und dem `rotation_salt`. Die Aufgaben verwenden stabile Engine-Metriken aus `world_validation.py`. Je Aufgabe: `id`, `name`, `metric`, `target`, `label`, `reward`. `achievements` fügt `category` hinzu. `login_rewards` durchläuft die Belohnungen in Reihenfolge. Belohnungsobjekte umfassen `training`, `promotion`, `farm_marks`, `tokens`, `materials` und optional `gear_specs`. Wird ein Modul aktualisiert, müssen IDs und Metriken bestehender Ansprüche beibehalten werden; der vergangene Kalender darf nicht erneut vergüten.

Die Modulprüfung `world_validation.validate_world` lehnt unbekannte Verweise, unpassende Fraktions-/Klassenkombinationen, ungültige Phasen, nicht unterstützte Mechaniken, ungültige Belohnungstabellen und Hintergrund-IDs ab. Die Prüfung kontrolliert Werte und Formate, ist aber keine Garantie für perfektes Balancing. Nutzt bei Änderungen die automatisierten Kampf-, Dungeon- und Raidsimulationen und prüft mehrere Ränge.

## Generierte Assets

Das Asset-System bietet für Kapitel (`chapter:<id>`), Missionen (`campaign:<id>`), Bosse (`boss:<id>`), Raids und deren Stages (`raid:<raid-id>:<stage-id>`), Expeditionen (`expedition:<id>`), Turmbereiche (`tower:<1–8>`) und generische Schauplätze eigene Schlüssel an; die API liefert `background_media` im aktiven Account zurück. Generierte Bilder werden nicht zwischen Welten geteilt. Fallbacks stammen aus dem Theme beziehungsweise den generischen Hintergrund-IDs des gleichen Moduls.

## Erweiterungen in Engine 1.1

`world_rules.challenges.weekly.rotations` kann je Quittungs-Slot (`limited`, `allegiance`) eine Liste alternativer Prüfungen enthalten. Jede Variante definiert Titel, Beschreibung und `restriction`; Rang, Level, Größe und Schwierigkeit können die normalen Slotwerte überschreiben. Der Kalender rotiert deterministisch. Unterstützte Einschränkungen sind:

- `max_rank`: Höchstrang
- `min_faction`: Mindestzahl einer Gruppierung; dazu `featured_faction: true` (periodisch ausgewählt) oder feste `faction_id`
- `only_faction: true`: alle Teammitglieder aus der ausgewählten Gruppierung
- `min_distinct_factions`: mindestens diese Anzahl verschiedener Gruppierungen
- `required_classes` / `excluded_classes`: Klassen-ID-Listen (alle erforderlichen müssen vertreten sein, keine ausgeschlossene darf enthalten sein)
- `excluded_gear_categories`: verbotene angelegte Kategorie-IDs, anhand der tatsächlichen serverseitig aufgelösten Ausrüstung geprüft.

Die bekannten älteren Regeln bleiben bei fehlender Rotation bestehen. Die bereits bestehenden Quittungs-Slots sind absichtlich stabil: eine Moduländerung mitten in der Woche ermöglicht keine zweite Vergütung desselben Slots.

`world_rules.scene_conditions` (optional) ordnet Hintergrund-IDs genau einen Anfangsstatus zu: `name`, `description`, `status` (gültige Status-ID) und `duration` (1–3 Züge). Der Effekt gilt symmetrisch für beide Teams in fest vorgegebenen Begegnungen der Kampagne, Bossprüfungen, Championship-Stages, Turmetagen, täglichen Gegnern und wöchentlichen Prüfungen. Frei gewählte Szenen in normalen/sandbox/Trainingskämpfen bleiben rein visuell. Die Statusdefinition wird als Kampf-Snapshot gespeichert. Beispiele in Arena of Empires: eingeschränkte Präzision im Sandsturm, erschwertes Gleichgewicht bei Regen, kurzes Erschöpfungsgefühl in der Wüstenarena und Ansporn durch das Publikum in der Kaiserloge. Ruhm vergrößert keinen dieser Boni.

`world_rules.relationships` (optional) steuert `labels` der stabilen Affinitätstypen, `bonuses` als deklarative Bonuskarten und `contexts` mit frei auswählbaren Lore-Kontexten (IDs und Namen, etwa Trainingspartner, Mentor und Schüler oder ehemalige Gegner). Die Kontextauswahl hat bewusst keinen Einfluss auf Kampfwerte. Echte absolvierte gemeinsame zeitgesteuerte Trainingsreisen können über `training_routes` (Expeditions-IDs) Beziehungen entwickeln: einmal pro abgeschlossener/abgeholter Reise +1 Affinität, eigene Chronikereignisse und Trainingseintragszähler. Die bisherigen Obergrenzen gelten; Trainingskämpfe und Simulationen ohne Belohnung sind weiterhin nicht ausnutzbar. Vorhandene Underworld- und Horror-Profile verwenden die alten Namen und Regeln.

Gegnerteams verwenden, falls in `gear_rules.enemy_equipment` aktiviert, begrenzte kanonische Ausrüstungssnapshots; es entstehen keine Gegenstände im Inventar des Spielers. Klassen-, Gruppierungs-, Slot- und Kategorieanforderungen werden serverseitig durchgesetzt. Gegnerteams aus Modulen mit wenigen Klassen dürfen Klassennamen wiederholen, wenn das Poolangebot ausgeschöpft ist.

## Erweiterungen in Engine 1.2

Bosse können optional `faction_id`, `gender`, `subtype`, `form` und entsprechende `minion_…`-Felder deklarieren. Kampagnengegner nutzen dieselben Felder. Bei expliziter Unterart muss diese zum Volk gehören; Klassenkompatibilität und mögliche Form werden serverseitig geprüft. Optionale Boss-`resistances` ordnen gültige Schadensarten begrenzten Multiplikatoren zu (−0.75 bis +0.85). Die Werte sind wie bei gewöhnlichen Gegnern Snapshot-Werte, nicht LLM-Ergebnisse.

Zusätzliche Bossphasen-Mechaniken:
- `"mechanic": "summon", "summon": "<summons.templates-ID>", "power": 1` ruft beim regulären Phasenimpuls eine definierte Beschwörung. Die allgemeinen Obergrenzen pro Beschwörer und Team sowie das Kompatibilitätssystem gelten. Die Modulvalidierung prüft die Vorlage und dass sie zum möglichen Bossprofil passt. Wird das Limit erreicht, entsteht keine neue Einheit.
- `"mechanic": "resource_drain", "resource": "<combat_resources.definitions-ID>", "power": 2` entzieht lebenden Herausforderern, die über diese Ressource verfügen, einen begrenzten Betrag (1–5). Die normalen Regeln für Aktionstempo und Ressourcengrenzen gelten.

Raids speichern weiterhin ihre Boss-, Phasen-, Stufen- und Modifierdefinitionen. Temporäre Beschwörungen bleiben auf den jeweiligen Kampf beschränkt; sie werden weder dem Roster noch den überlebenden Raid-Teilnehmern zugeschlagen. Beispiel: Arcane Realms' Lich ruft einen Skelettwächter, der Elementarherrscher einen Sturmgeist, der Himmlische Wächter einen Lichtgeist. Arena und Underworld haben keine solchen Phasen.

Weltbelohnungen können vorhandene Material-IDs aus den Moduldefinitionen referenzieren. Quest-, Tageslogin-, Expeditions- und besondere Erstbelohnungen (Daily Boss und Weekly Challenges) können dadurch Handwerksmaterialien, Runenmaterialien und andere deklarierte Werkstoffe bereitstellen, zusätzlich zu den allgemeinen zufälligen Kampfdrops. Rechte und Währungsbuchungen verbleiben bei der Engine.
