# Modulvorlage: Lantern Frontier
Außerhalb von `modules/` wird sie nicht vom Spiel angeboten. Kopiere `lantern-frontier/` in das Modulverzeichnis und starte den Dienst neu. Es erscheinen fünf Beispielklassen, 18 Fähigkeiten, zwei Fraktionen, zwei Missionen, ein Boss und ein Raid; die restlichen Modi können mit den beispielhaften generischen Tabellen getestet werden.

**Einstieg:**
1. `manifest.json`: eigene Modul-ID, Autor, Name, Version, Genre, Texte, deklarative Dateizuordnung. Ordnername und ID müssen identisch sein.
2. `content/classes.json`, `abilities.json`, `talents.json`, `mastery.json`: ergänze eigene Rollen, Fähigkeiten und kontrollierte Spielregeln. Bestehende IDs nicht umbenennen.
3. `content/campaign.json`: zwei kleine Beispielmissionen; erstelle echte Kapitel und Begegnungen. Auch die Boss-, Raid- und Weltregel-Dateien sind vollständige Beispiele.
4. `content/gear_rules.json`, `equipment.json`, `factions.json`: Slots, Sets und Fraktionen. Viele Engine-Regelwerte sind als sichere Ausgangsbasis vorhanden, damit du nicht jede Belohnungstabelle neu erfinden musst.
5. `names/names.json`: kurze Vor- und Nachnamenslisten; erweitern, damit keine Duplikate entstehen.
6. `prompts/prompts.json` und `content/generation.json`: alle benötigten Platzhalter-Templates und Workflow-Konfig. Ersetze den Beispielstil durch deinen.
7. `config/theme.json`, `locales/`, `assets/`: Palette, übersetzbare Terminologie, Logo und Vorschau.
8. Nach jeder größeren Änderung den Validator ausführen (`PYTHONPATH=backend python scripts/validate_modules.py`).

JSON unterstützt keine Kommentare; dieses Dokument und `docs/MODDING.de.md` erläutern die Felder. Die Engine lädt ausschließlich deklarative Inhalte. Das beiliegende Skript `scripts/build_module_template.py` dient der Reproduzierbarkeit der Vorlage und wird nicht in der Engine ausgeführt. Eine wiederhergestellte Vorlage darf nicht über eine modifizierte eigene Kopie geschrieben werden.

Version 1.2: Die Vorlage demonstriert deklarative Kompatibilität, Fokus-Ressourcen, eine begrenzte Beschwörung, eine Handwerksstation, zwei Materialrezepte, einen Kristall-Sockel und eine Verzauberung. Optionale Manifest-Definitionen können entfernt bzw. deaktiviert werden, wenn auch abhängige Fähigkeiten/Rezepte entfernt werden. Siehe docs/ENGINE-1.2.de.md und docs/combat-resources-summons.md in der Engine.

Version 1.4: `species.json` demonstriert zwei kleine Abstammungen mit sichtbarer Anatomie, einer mechanischen Variante und einer formabhängigen Komposition. Die Bildbeschreibung hat Vorrang vor zufälligen menschlichen Merkmalen, während der Artstyle die Darstellung steuert. Optionale `gender_weights`, `visual`, `form_visuals` und `omit_traits` sind in `docs/PORTRAIT-PROMPTS.md` erläutert. Bestehende eigene Modulordner brauchen diese Felder nicht, um in der neuen Engine zu laufen.

### Optionale Mechaniken in 1.5

Das Mini-Modul demonstriert `content/individualization.json` mit einem
eigenen begrenzten Trait und den Standard-Potenzialstufen F–SS, sowie
`expedition_vehicles` in `content/world_rules.json` mit einem Wagen,
einer Rolle, einem Ausrüstungsteil und einer zusätzlichen Route.
Beides ist reine Modulkonfiguration: entferne die Fahrzeugsektion
**und** ihre Fahrzeugrouten, wenn dein Modul keine Fahrzeuge braucht.
Deaktiviere Traits oder Potenzial mit `traits_enabled: false` bzw.
`potential_enabled: false`. Entferne keine bereits verwendeten IDs in
einem veröffentlichten Modul. Die englischen und deutschen Texte des
eigenen Traits demonstrieren die Lokalisierung.

### Optionale Mechaniken in 1.6

Die Vorlage umfasst eine optionale visuelle Guild-Beschreibung, eine
faktenbasierte `chronicle` (LLM-Texte bewusst aus), eine kleine Rivalität
und eine zweistufige Krise in `world_rules.json`. Identitätsregeln und
Awakening bleiben in diesem neutralen Beispiel deaktiviert. Umfangreiche
funktionierende Konfigurationen dafür befinden sich im Modul Ascendant.
Entferne optionale Navigationstags, wenn du die entsprechenden
Mechaniken nicht verwenden möchtest. Bestehende eigene Modulordner
benötigen keine dieser Mechaniken für die Kompatibilität.

### Optionale Mechaniken in 1.7

`content/settlement.json` demonstriert eine eigene Basis mit stündlicher Materialproduktion und Rekrutenzuweisung. `content/hazards.json` weist einem Schauplatz eine neutrale Umweltbedingung zu. Beide Dateien können zusammen mit dem entsprechenden Manifest-Verweis weggelassen werden, wenn ein Modul die Mechaniken nicht benötigt.

### Optionale Mechaniken in 1.8

`content/anatomy.json` definiert zwei beispielhafte Körperformen, eine Größe, eine Bewegungsart und einen Lebensraum. Die Unterarten in `content/species.json` erhalten stabile Taxon-IDs, Variantenart, Körperform, Bewegungsarten, Lebensräume und zulässige Ausrüstungsslots. `content/compendium.json` demonstriert eine Entdeckungsbelohnung. Es handelt sich nicht um fest eingebaute Engine-Typen: eigene IDs sind möglich. Die Wild-Dominion-Definitionen zeigen viele nicht-humanoide Varianten und mononyme Namen. Entferne beide optionalen Manifest-Verweise und Navigationstags, wenn dein Modul sie nicht benötigt. Siehe `docs/ANATOMY.de.md` und die zugehörigen JSON-Schemata.

## Optionale Entwicklung, Symbiosen und persistente Gruppen (1.9)

Die Vorlage enthält `content/development.json` als kleines funktionsfähiges Beispiel.
Entwicklungspfade bestehen aus stabilen Knoten-IDs, Rang-, Level- und TP-Kosten,
Voraussetzungen (nur ältere Knoten) und begrenzten Boni. Kompatible gemeinsame
Einsätze schalten gestaffelte Symbiose-Boni frei. Persistente Gruppen besitzen
Mitglieder, eine Spezialisierung, ein optionales generiertes Symbol, Stufen und
Forschung. Die drei Teilsysteme sind einzeln per `enabled` deaktivierbar.
Alle Einstellungen sind modulspezifisch; kein Modul muss diese Systeme nutzen.

### Optionale Mechaniken in 1.10

Die Vorlage enthält deklarative, deaktivierte `frontier_systems.json`,
`world_rules.duels` und `world_rules.time_states`, sowie eine Mission mit
neutraler optionaler Teamgrößenbedingung. Die Modding-Dokumentation erklärt
die Aktivierung, gültige Grenzen, Pakt-/Relikt-/Rufdefinitionen, Zeitbilder und
Missionsziele. Für ein vollständiges aktives Referenzbeispiel siehe die
ausgelieferte Welt Dead Man's Frontier. Keine bestehende Welt muss erweitert
oder geändert werden, um weiterhin zu laden.

### Optionale Mechaniken in 1.11

Die bisherige Vorlage funktioniert unverändert ohne Traummechaniken. Für
neue Welten sind narrative Identitäten (individuelle Namenskonventionen,
Manifestationen, zusätzliche Gruppen), endliche Begegnungsregeln und
Szenario-Pfade optional. Vollständige deklarative Beispiele sind im
mitgelieferten Modul `the-dreaming` enthalten; siehe
`docs/NARRATIVE-IDENTITY.md` sowie die Abschnitte zu Engine 1.11 in
`docs/MODDING.de.md`. Keine Python-Dateien im Modul werden ausgeführt.

### Optionale Mechaniken in 1.12

Drei neue deaktivierte Beispieldefinitionen (`agent_identity.json`,
`agent_network.json`, `operations.json`) dokumentieren die optionale
Aktivierung. Das Modul Midnight Society zeigt die vollständige Verbindung von
Identitäten, begrenzten Intel-/Influence-/Exposure-Ressourcen, alternativen
Missionszielen, Verhandlungen, mehrstufigen Operationspfaden und Kontakten.
Aktiviere keine dieser Dateien isoliert ohne vollständige Referenzen;
ergänze dann die erforderlichen Manifest-Mechaniken und prüfe mit dem
Modulvalidator. Siehe Engine 1.12 in `docs/MODDING.de.md`.

### Optionale Mechaniken in 1.13

Die neue Welt Celestial Bureaucracy zeigt endliche, mehrstufige
Aktionsprozesse, Ressourcen mit positiver und negativer Richtung,
Zuständigkeiten, Karriere- und Arbeitsauftragsdaten. Die neutrale Vorlage
aktiviert nichts davon automatisch. Die Dateien `career_identity.json`
und `department_bureau.json` enthalten deaktivierte Beispiele; die
Prozessregeln werden nur bei expliziter Modulkonfiguration aktiviert.
Vollständige Beispiele und validierte Wertebereiche stehen in der Engine-
und Modding-Dokumentation und den Daten von `celestial-bureaucracy`.

### Optionale Mechaniken in 1.14

Die Beispielwelt enthält deaktivierte Definitionen `intellectual_identity`,
`scholarly_academy` und `wisdom_reference`. Debatten werden ausschließlich
durch vollständig definierte `combat_rules.debate` aktiviert; die neutrale
Vorlage enthält bewusst keine Debattenregeln oder neuen Spielzustände.
Verwende die geprüften Definitionen aus `the-grand-debate` und die
Modding-Dokumentation als Referenz für eigene Welten.

### Optionale Mechaniken in 1.15

`personal_background` und `regional_campaign` sind in der Vorlage deaktiviert.
Teamunterstützung wird nur über eine vollständig definierte
`combat_rules.team_support`-Konfiguration aktiviert; ohne diese bleiben alte
Kämpfe unverändert. Das vollständige Modul `embers_of_resistance` und der
Modding-Leitfaden dokumentieren die neuen Datenverträge.


### Optionale Mechaniken in 1.16

Interaktive Expeditionen (`expedition_journeys`), Fundstücksammlung und
Museum (`discovery_museum`) sowie individuelle Expeditionsvorgeschichten
(`expedition_identity`) sind rein optional. Sie bleiben im neutralen
Beispiel deaktiviert. Verwende die vollständigen Deklarationen aus
`great_expedition` und die aktuelle Modding-Dokumentation als Referenz.

### Optionale Mechaniken in 1.17

Die Vorlage enthält deaktivierte Definitionen `broadcast_identity` und
`broadcast_production`. Die neuen Stilregeln
`generation.subject_visual_styles` und dynamischen Programmregeln werden
nur bei vollständiger, gültiger Konfiguration aktiviert.
Ein aktives Beispiel mit unabhängigen Darstellungsformen und zwölf
Sendern befindet sich in `modules/last_broadcast`.
Die bisherigen Moduldefinitionen funktionieren ohne diese Erweiterungen.

### Optionale Mechaniken in 1.18

Die neutralen Inhaltsdateien `carnival_identity`, `carnival_performances`
und `carnival_curiosities` sind deaktiviert. Das Modul
`carnival_of_shadows` demonstriert eine eigene Bühne mit Aufführungen, Tourneen,
Maskenausrüstung und Kuriositäten. Darstellungsregeln referenzieren nur
vorhandene Modul-IDs; die generische Artstyle-Regelverwaltung benötigt keine
speziellen hartkodierten Dropdown-Werte.

### Optionale Mechaniken in 1.19

Die neutrale Datei `content/implants.json` enthält `{"enabled": false}`.
Der Mechanik-Schlüssel `implants` gehört nur dann in `mechanics`, wenn
die Erweiterung mit vollständigen Slot-, Körperform-, Kategorie-, Fähigkeits-
und Kapazitätsdefinitionen aktiviert wird. Eine vollständige Referenz
ist das Modul `neon_divide`. Siehe `docs/IMPLANTS.de.md` im Hauptprojekt.

### Creative Freedom (1.20)

Die Vorlage enthält `content/age_distribution.json` (optionale versionierte Altersregeln) und einen eigenständigen `generation.character_context` für die visuelle Welt. Altersbereiche, Klassen- und Speziesregeln dürfen nur tatsächliche Modul-IDs referenzieren. Eigene Rekrutierungsränge und Token-IDs benötigen vollständige gültige Modulwahrscheinlichkeiten; Custom Game bezieht Grundwerte und UI dynamisch daraus. Keine zusätzlichen Python-/React-Definitionen nötig. Vorhandene eigene Module ohne Altersdatei bleiben kompatibel; niemals ein bestehendes Modul durch die Vorlage ersetzen. Siehe die Engine-Dokumentation zu Custom Game und Creative Freedom.


Das Template unterstützt Engine 1.21.x; bestehende Welten behalten ihre Modulversion.
