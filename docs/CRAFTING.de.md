# Crafting, Sockel und Verzauberungen (1.2.0)

Werkstätten, Rezepte und Materialien sind Modul-Inhalte, nicht Eigenschaften eines Settings, die im Programmcode fest vorgegeben werden. Alle vier mitgelieferten Module besitzen eigene Rezepte und Begriffe. Die technische Identität bestehender Ressourcen (`components`, `alloy`, `cores`) bleibt erhalten; der bisherige Werkstattfortschritt kann unverändert geladen werden. Neue Materialien beginnen bei null.

## Ablauf

- Unter Crafting nach Kategorie/Werkstatt filtern, Rezept und Stückzahl auswählen, Kosten und mögliche Resultate prüfen. Die Werkbank zeigt verfügbare und fehlende Materialien sowie objektive Freischaltbedingungen an.
- Ein Auftrag reserviert die vollständigen Kosten beim Start. Zeitgesteuerte Aufträge laufen auch dann weiter, wenn das Spiel geschlossen ist; nach Ablauf abholen. Vor Ablauf abbrechen, um die reservierten Kosten zurückzubekommen. Abholung/Abbruch sind serverseitig wiederholbar, ohne doppelte Belohnung oder Erstattung. Favoriten werden pro Profil gespeichert.
- Sandbox spart die Ressourcenkosten; daraus kostenlos gefertigte Ausrüstung gewährt keine regulären Zerlege-Erträge. Im Progressionsmodus erhält man zusätzliche modulabhängige Materialien u. a. aus siegreichen Kämpfen und expliziten Quest-/Challenge-Belohnungen.
- Ausrüstung kann je nach Kategorie und Seltenheit unterschiedliche Sockel besitzen. Nur passende Komponenten sind einsetzbar; ein Verzauberungslimit und maximaler Ausbau gelten pro Gegenstand. Einsetzen, Austausch, Entfernung und Aufwertung zeigen vorher Kosten, Rückgaben und Stat-Differenzen. Charaktergebundene Effekte wirken nur bei kompatiblen Trägern. Gesperrte bzw. geschützte Gegenstände können nicht versehentlich verändert/zerlegt werden.
- Zulässige passive Effekte, Resistenzen und Ressourcenboni wirken im Kampf, soweit das Modul diese Statistik definiert. Boni sind begrenzt; der Spielserver berechnet sie aus den Moduldefinitionen. Ein gespeicherter Gegenstand kann keine beliebigen selbst definierten Bonuswerte in das System einschleusen.

## Modulautoren

`content/crafting.json` ist ein optionaler Eintrag in `manifest.json`. `enabled: false` deaktiviert die Crafting- und Augmentierungsmechanik. Die Konfiguration enthält:

- `stations`, `categories`, `recipes`: Dictionaries mit stabilen IDs, Anzeigenamen, Beschreibung und Bildprompt (`icon_prompt`, für Werkstätten optional `background_prompt`). Rezepte referenzieren Station/Kategorie; `cost` enthält Training, Promotion sowie einen Material-ID-Mengen-Map, `duration` Sekunden pro Stück, `unlocks` Mindestlevel/Rank bzw. Kampagnenmissionen, `requirements` optionale Handwerker-Kompatibilität. `result.kind` ist `material`, `catalog` oder `gear`. Gear-Ergebnisse erlauben feste Basistypen oder Listen von Basistypen und gewichtete Seltenheiten; optional `set_id`.
- `socket_types`: Typ-ID, Einsetz-/Entfernungskosten, Rückgabe- und Entfernbarkeitsregeln. `socket_rules` definiert anhand von Seltenheit, Kategorie, Slot oder Set die geordnete Liste der Sockeltypen eines Gegenstands. `components` referenziert Sockeltyp und Material-ID sowie Boni, optionale passive Effekte und Resistenzen.
- `enchantments`: Kosten pro Ausbaustufe, Maximallevel, Boni und Kompatibilität, optionale Entfernungskosten/Rückgabe. `enchant_limit` und `bonus_caps` begrenzen Ausbau. Komponenten und Verzauberungen dürfen reguläre Gruppenanforderungen und Kategorie-/Slot-/Set-/Seltenheitsgrenzen verwenden.
- `combat_materials`: gewichtete Material-Drop-Tabellen nach Rang; `salvage`: Schutz, Rückgabe/Verlust eingesetzter Komponenten und Verzauberungen, zusätzlich zu den herkömmlichen Zerlegeregeln der `gear_rules`.
- Material-IDs werden in `gear_rules.material_definitions` deklariert. Konversionsrezepte müssen azyklisch sein. Zerlege-Erträge selbst gefertigter Ausrüstung sind auf maximal einen Teil der Herstellungskosten begrenzt; kostenlose Sandbox- und bezahlte Progressionserzeugung lassen sich nicht für kostenlose Materialschleifen verwenden.

Bildgenerierung verwendet normale moduldefinierte Bildkatalog-Keys: `craft-station:<id>`, `recipe:<id>`, `socket:<id>`, `component:<id>`, `enchantment:<id>`; Gegenstands- und Materialbildgeneration bleibt im bestehenden ComfyUI-System. Keine externe Generierung ist erforderlich.

Aufträge, Favoriten, installierte Komponenten, Verzauberungsstufen und Erstattungsledger werden im Profil persistiert sowie im portablen Export berücksichtigt. Definitionen werden durch die Modulvalidierung überprüft. Bei nachträglich geänderten Rezeptdefinitionen wird die automatische Ausgabe blockiert und ein laufender Auftrag kann erstattet werden.
