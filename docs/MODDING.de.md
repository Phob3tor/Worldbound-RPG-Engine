# Eigene Module erstellen

## 1. Ordner und Manifest
Ein vollständiges Datenmodul liegt unmittelbar in `modules/<modul-id>/`. Die Beispielvorlage
`module-template/lantern-frontier/` ist außerhalb des Katalogs abgelegt. Unter neuem Namen kopieren, ID und Name im Manifest ändern, alle JSON-Referenzen prüfen, Engine neu starten.
Die ID muss mit dem Ordnernamen übereinstimmen, z. B. `lantern-frontier`. IDs haben Kleinbuchstaben, Zahlen, Unterstriche/Bindestriche, beginnen mit einem Buchstaben und sind innerhalb ihrer Bibliothek eindeutig. Nicht mit Anzeigetexten vermischen.

```text
modules/lantern-frontier/
  manifest.json
  content/*.json
  names/names.json
  prompts/prompts.json
  config/theme.json
  locales/en.json
  locales/de.json
  assets/logo.svg
  assets/preview.svg
  assets/generated/       # automatisch; nicht von Hand bearbeiten
  workflows/              # optionale eigene ComfyUI-API-Graphs
```

`manifest.json`: `id,name,version,engine_versions,author,description,long_description,genre,preview,logo,languages,default_language,content,theme_file,mechanics,dependencies,license`.
`engine_versions` erlaubt exakte Versionen oder z. B. `["1.0.x"]`. Die Pfade in `content` bilden einen logischen Namen auf eine relative JSON-Datei innerhalb des Moduls ab, so dass Namenslisten auch unter `names/` liegen können. Pfadwerte dürfen weder absolut sein noch `..` oder Symlink-Ausbruch enthalten. Keine externen ausführbaren Abhängigkeiten.
Schemas in `docs/schemas/` dienen der Editor-Validierung; der Modullader prüft zusätzlich semantische Referenzen.

## 2. Stabile IDs und Inhalte
Nicht die ID eines bestehenden Gegenstands umbenennen, wenn nur die Anzeige geändert werden soll. Der Engine sind die Definitionen jeweils unter dem Manifest-Schlüssel bekannt:

| Schlüssel | Bedeutung |
|---|---|
| classes | Rollen, bevorzugte Basisattribute, Tags, Icon und optionaler Mastery-Typ |
| species | optionale Fraktions-/Spezies-Matrix, erlaubte Klassen, Unterarten, Erscheinungsformen, Traits, Resistenzbereiche, Namenspools |
| factions | Gruppierungen, Farbe, Thema, Set-ID, Boni, Reputationsstufen, Shop-Angebote, Assignment-Strategie |
| damage_types | eindeutige Schadens-IDs (auf die Effekte und Resistenzen referenzieren) |
| status_effects | Status-IDs, positive/negative Art, Modifikatoren, DOT/HOT, Stapelung, Kontrolle |
| abilities | Fähigkeiten, Kosten/AP, Ziel, Cooldown, Rang/Level, Gewicht, Klassen, Fraktionen, Effekte, Animation |
| rarity | 1–12 konfigurierbare Ränge, Gewicht, Maxlevel, Kosten, Name und Farbe |
| character_rules | optionale Primärattribute, abgeleitete Werte, Slot-Schwellen und Geschlechtergewichte |
| groupings | optionale zusätzliche Gruppierungsdimensionen mit eigenen Mitgliedern und Gewichtungen |
| fame | optionaler kosmetischer Ruhm |
| balancing | Start-/Wachstumsattribute, XP-Kurve, Training |
| appearance | gewichtete Listen `{value,weight}` für Erscheinung und Persönlichkeit |
| names | lokale Vor-, Nach-, Aliasnamen und optionale fraktionsspezifische Pools |
| equipment | feste Kataloggegenstände mit Slot, Rang, Kosten und Bonus |
| gear_rules | generierbare Basistypen, Affixe, Sets und Grenzen |
| talents / mastery | Rollenabhängige Talentbäume und Mastery |
| synergies | Rollen- und Fraktionskombinationen |
| campaign / bosses / raids | Kapitel, Missionen, feste Begegnungen und Bosse/mehrstufige Raids |
| world_rules | weitere Endgame-/Reward-Systeme, Standard-Szene |
| progression / market | Token-Ökonomie, Pity, Farmmarken, Shop-Bestände |
| combat_rules | optionale grundlegende Kampfkonfiguration, z. B. Basisschadenstyp |
| prompts / generation | modulspezifische KI-Templates und Workflow-Defaults |

Legacy-Module ohne `character_rules` behalten die neun ursprünglichen Attribute und Berechnungen. Neue Module definieren Attribute, Formeln, Ränge, Token und Materialien über die erweiterten Datenformate. Eingebaute Wallet-Rollen (Training, Promotion) bleiben aus Gründen der Save-Kompatibilität stabil; ihre Darstellung kann das Theme ändern. Die konkreten Formate und Grenzen beschreibt [ENGINE-1.1.de.md](ENGINE-1.1.de.md).

### Fraktionen, Spezies, Klassen
`factions.factions` ist ein Objekt der ID → Definition. `assignment:"seed"` bewahrt die Legacy-Deterministik (Reihenfolge der IDs nicht ändern), `"explicit"` speichert die Fraktion im Charakterzustand. Optionales `species`-Objekt keyed by faction ID mit `species, name_pool, allowed_classes, subtypes`; Unterart besitzt eigene stabile ID, gewichtete Forms, Traits, Appearance-Overrides und Resistenzen.
`classes` ist eine Liste mit `id,name,description,preferred,tags,icon`. `preferred` referenziert die Kernattribute. Tags helfen der gewichteten Fähigkeitenwahl. Erstelle für neue Klassen auch Talente und Mastery; alle Encounter- und Synergy-IDs müssen passen.

### Status und Fähigkeiten
Beispiel:
```json
{
 "id":"lunar_cut","name":"Lunar Cut","description":"A crescent-shaped strike.",
 "category":"direct","target":"enemy","rank":1,"level":1,"ap":1,"cooldown":1,
 "max_level":5,"accuracy":0.94,"critical":true,
 "effects":[{"op":"damage","power":1.05,"type":"silver"},{"op":"status","status":"bleeding","duration":2,"chance":0.30}],
 "classes":[],"factions":[],"tags":["silver"],"weight":1,
 "icon":"direct","animation":"silver","icon_prompt":"One centered silver crescent emblem"
}
```
`classes`, `factions`, `species`, `subtypes`, `origins` sind optionale Zugangsvoraussetzungen: leere Listen = keine entsprechende Einschränkung, gefüllte Listen = autoritativer Abgleich. Mehrere Arten von Voraussetzungen müssen gleichzeitig erfüllt sein. `origins` referenziert die Herkunftsbezeichnungen in `appearance.origin` und kann z. B. Nationen modellieren. Die IDs für Spezies/Unterart und Fraktion referenzieren das Modul. Klassen-, Fraktions- und Speziesregeln bestimmen sowohl automatische Rekrutierungsfähigkeiten als auch manuelles Lernen, Aufwerten und Ausrüsten. Ein Effektprogramm ist ein Array deklarativer Operationen, kein Script.
Engine-Funktionen: `damage,status,heal,shield,cleanse,dispel,revive,ap,drain_ap` sowie passive `passive_mod,passive_type,counter,survive,round_heal,opening_shield,kill_ap,team_attack,passive_reflect`. Status-DOT/HOT, Statuseffekt-Mods und Resistenz werden serverseitig berechnet. Schadenstyp muss im Modul existieren. `status` braucht eine bestehende ID, Dauer 1–6, Chance 0–1. `power` ist je Operation begrenzt, Heilung/Belebung/Schilde und Reflexion haben strengere Limits. Die Engine liefert Basic/Wait, reserviere deren IDs. Für neue Fähigkeiten nur Engine-Operationen verwenden; bei zusätzlichen unverstandenen Operationen wird das Modul deaktiviert.
`combat_rules` steuert beispielsweise Basisschadenstyp, Disarm-Typen und Wiederbelebungsgrenze. Teste eine große Stichprobe, bevor neue Effekte in Progression verwendet werden. Keine absoluten Resistenzimmunitäten gegen alle Angriffe. `grandfather_existing_abilities` und `ability_access_version` bewahren bekannte Fähigkeiten älterer Spielstände bei restriktiveren Regeln, ohne unzulässige neue Lernvorgänge zu erlauben.

### Ausrüstung
`equipment`-Eintrag: `id,name,slot,bonuses,cost,rank`. `gear_rules.slots` und `slot_labels` definieren Slot-IDs/Anzeige. Optional `slot_factions` schränkt Slots ein. `gear_rules.bases` ordnet Slot-IDs Basistypen `{id,name,visual,legacy_names?,factions?}` zu. Generierte Items speichern `base_id=slot:id`; Legacy-Namen bleiben per Alias gültig. `affixes` enthält Primär-/Sekundärpools, `bounds,stat_caps` begrenzen numerische Werte. `sets` definiert Name, Theme, 2er-/3er-Boni und optionale Herkunft. Fraktionssets in beiden Definitionsdateien müssen identisch sein. Boss-/Raid-/Tower-/Bounty-Sets referenzieren bestehende IDs.

Optionale Ausrüstungsvoraussetzungen werden in `equipment`, einem Basistyp oder Set als
`"requirements": {"classes":["exorcist"],"factions":["hunters"],"species":["human"],"subtypes":["sealkeeper"],"origins":["Vesperbridge"]}`
definiert. Jede angegebene Dimension muss zutreffen, innerhalb einer Liste genügt ein Treffer.
Leere oder unbekannte Listen sind ungültig. Für Slots kann `gear_rules.slot_requirements` die
gleichen Listen abbilden. Die ursprünglichen optionalen `factions`-Listen bleiben gültig.
Bei einem Basistyp steuert `binding_chance` (0–1, Standard 1), wie häufig das zusätzliche
`requirements`-Objekt beim Drop gilt; ein unabhängiger Seed hält alte Seltenheits- und
Affixwürfe unverändert. Set- und Slotbedingungen gelten unabhängig von diesem Wurf.
Die Engine berechnet die Voraussetzungen aus stabiler Basis-ID, Seed und dem aktiven Modul,
nicht aus dem generierten Beschreibungstext. Unzulässiges Anlegen oder Übertragen wird
serverseitig abgelehnt; etwa bei einem Klassenwechsel verbleibt der Gegenstand erhalten,
liefert aber bis zur passenden Zugehörigkeit weder Werte noch Setbonus. Alte Underworld-
Ausrüstung aus 1.7.2 besitzt keine neuen Basistyp-ID-Bindung; die bisherigen festen
Katalog-IDs wurden nicht nachträglich eingeschränkt.


### Kampagne, Bosse, Raids, Belohnungen
`campaign` ist eine Liste Kapitel mit `id,name,story,color,missions`. Missionen haben ID, Name, Story, Rang, Level, Gegneranzahl, Reward, Hintergrund, Schwierigkeit und optional deklarierte Encounter/Boss-Phasen. Feste Gegner erhalten Klasse, Name, Level, Appearance, optionale Fraktion/Unterart und Resistenzen. `bosses` definiert Boss-ID, Archetyp, Level/Rang, Minion-Klasse, Set-ID und Phasen mit absteigenden HP-Schwellen und unterstützten Mechaniken. `raids.stages` verweist auf Boss und vorhandene Modifikatoren. `world_rules`: Standardszene, Kampagnenfreischaltung, Boss-Tiers, Raid-Modifikatoren, Tower-Bands und Teamzusammenstellungen, Bounty-Tiers, Expeditionen, Daily/Weekly-Trials, rotierende Contracts/Achievements/Login-Rewards. Belohnungstabellen nutzen die eingebauten Wallet-Rollen und modulspezifisch definierten Material-IDs; Wahrscheinlichkeiten müssen innerhalb ihrer Grenzen bleiben.

### Progression
`rarity.weight`: Gewicht, nicht unabhängig voneinander interpretierte Prozentzahlen. `progression.drop_table` ist eine diskrete Tabelle in Basispunkten, d. h. 10.000 = 100 %. Summen dürfen 10.000 nicht überschreiten. `thresholds` und Tier-Namen bestimmen die Stufe, `starter` die Starttokens, `starter_points,starter_training` Startressourcen, `pity` Garantien, `farm_marks` tägliche Marken und Drops. Die Modi bleiben Sandbox und Progression. `market` steuert Bestände, Preise, Ausrüstungs-Ränge und Levels, Tokenbündel, Nachschub.

### Theme und lokale Übersetzungen
`config/theme.json` enthält `theme` mit Palette (hex-Farben), `font,headingFont,rarityColors,scenes,defaultScene,sceneImages,vfxPalette`, sowie `terminology: {en:{...},de:{...}}`. Szenenbilder müssen lokale Modulassets sein: `/api/modules/<id>/assets/<name>.svg`. Farben und Schriften erscheinen in den wiederverwendbaren Komponenten; keine eigenen JS-Dateien. `locales/en.json` und `locales/de.json` sind String-zu-String-Übersetzungstabellen; der Schlüssel ist der vorhandene englische Anzeigetext, nicht die interne ID. Fehlende optionale Texte fallen auf die Standardsprache zurück. Modifikationen dürfen keine URL auf fremde Hosts einschleusen.

### Prompts, Namenslisten, Workflows
`prompts/prompts.json` enthält die String-Templates. Verwende `$name`-Platzhalter (Python string.Template), nicht ausführbaren Code. Die Vorlage enthält sämtliche erforderlichen Kategorien für Portraits, Biografien, lokale Fallback-Texte, Boss/Gegner, Profilbild, Items, Beziehungen, Icons und Hintergründe; `catalog` definiert die Szenen- und Asset-Promptdetails. Immer die vorhandenen Platzhalternamen pro Kategorie übernehmen. Centered-Komposition für kleine Items/Icons und gut sichtbarer neutralgrauer Hintergrund bleiben Standard.
`names` enthält `first,first_female,first_male,last,alias` und optional Pools; Namen werden vor der KI-Anfrage vergeben, bereits belegte Kombinationen pro Account ausgeschlossen.
`generation.json`: `defaults` (Modell-Dateinamen, Sampling/Bildgröße), `prompt_prefix,prompt_suffix,image_formats,shared_assets,workflow_profiles`. Optionale Workflow-Profile deklarieren API-JSON-Datei, Typ, Mapping der Engine-Parameter und Ausgabe. Relative Pfade, kein Serverwechsel durch ein Modul. Globale Workflows sind Fallback; nutze die bestehende Editor/API-Exportstruktur. Bestehende GPU-Modelle/Nodes erforderlich, KI-Mock für Tests.
Gemeinsame Modulebilder können als lokale Bundled-Assets unter `assets/` eingebunden werden. Automatisch erzeugte gemeinsame Bilder liegen in `assets/generated/`, private Accountspezifika im Datenvolume.

## 3. Installieren, aktualisieren, validieren
1. Modulordner in `modules/` kopieren. Modul-ID eindeutig, Manifest-ID = Ordnername.
2. Engine neu starten. Im Startbildschirm/Modulkatalog werden kompatible Module und Fehler angezeigt.
3. Neue Sandbox- und Progression-Testaccounts anlegen. Rekrutierung, Kampagne, Loot, Import/Export, Assets und alle freigeschalteten Modi prüfen.
4. Bei Update vorher Backup; bestehende IDs und Reihenfolge von Seed-Fraktionen nicht entfernen. Namen, Labels und Assets können verändert werden. Änderungen an Fähigkeiten wirken in neuen Kämpfen; laufende Kämpfe nutzen ihren gespeicherten Snapshot. Größere inkompatible Änderungen brauchen eine separate Hauptversion mit manueller Migration.
5. Ist ein Modul ungültig oder entfernt, wird ein Hinweis angezeigt; seine Accounts werden weder gelöscht noch einer anderen Welt zugeordnet.

CLI im Checkout (gleiche Python-Umgebung wie Backend):
```bash
PYTHONPATH=backend python scripts/validate_modules.py
```
Beispielvorlage installieren: `cp -r module-template/lantern-frontier modules/`, dann Neustart. Entferne den Ordner erst, wenn kein Account mehr davon abhängt; andernfalls bleiben seine Spielstände bewusst gesperrt.

## 4. Erweiterungen in Worldbound 1.1

Die vollständigen erweiterten Formate mit Beispielen stehen in [ENGINE-1.1.de.md](ENGINE-1.1.de.md) und [talent-graphs.md](talent-graphs.md). Die Slot-, Kategorie-, Item- und Werkstattformate sind in [EQUIPMENT.de.md](EQUIPMENT.de.md) ausführlich dokumentiert. Das Modul Lantern Frontier enthält einen kleinen, installierbaren Talentgraphen und eine zusätzliche Gruppierung. Arena of Empires zeigt die großen Varianten in echten Spielinhalten.

## Erweiterungen in Engine 1.2

[Kompatibilität, Handwerk, Sockel, Verzauberungen, Ressourcen und Beschwörungen](ENGINE-1.2.de.md). Neue Datenfelder sind optional. Die ausgelieferte Lantern-Frontier-Vorlage bleibt ein kleines validiertes, eigenständiges Beispiel. Verbindliche Schema- und Referenzprüfung: `python scripts/validate_modules.py`.

### Beispiel: dieselben Systeme als Science-Fiction-Modul

Ein vollständig fiktives Science-Fiction-Spiel kann die identischen JSON-Mechaniken neu benennen: Eine Werkstatt produziert einen `interface_chip` (Material), ein Sockeltyp `implant_interface` nimmt ihn auf und verleiht z. B. einen kleinen abstrakten Initiativebonus. Eine Verzauberungsdefinition `power_tuning` heißt in der Oberfläche „Kalibrierung“, besitzt eine maximale Stufe und verbraucht eine Währung sowie Materialien. Eine Ressourcen-ID `energy` wird nur den Klassen zugeordnet, die sie nutzen. Die Aktion `deploy_companion` nutzt `resource_costs: {"energy": 3}` und den Effekt `{"op":"summon","summon":"scout_companion","power":1}`; das referenzierte abstrakte Kampfbegleiter-Template besitzt eine feste Lebensdauer und Obergrenze. Weder das Setting noch Bezeichnungen, Lore, Portrait-Prompt, Material-ID, Einsatzbedingungen oder die Spielwerte müssen an mehreren Programmstellen fest verdrahtet werden. Es handelt sich ausschließlich um fiktive Spielzustände, nicht um reale technische Konstruktionsanleitungen.

Siehe [CRAFTING.de.md](CRAFTING.de.md), [combat-resources-summons.md](combat-resources-summons.md), [ENGINE-1.2.de.md](ENGINE-1.2.de.md) und die validierte Lantern-Frontier-Vorlage. Die Laufzeitvalidierung prüft zudem alle moduleigenen IDs und Querverweise.

## Engine 1.3: Langzeit-Affinitäten
Optionale `patrons`-Definition für Schutzpatrone, Orden oder andere Bindungen: Zuordnung, Gunstgrenzen, Schwellen, Kampfboni, optionale Fähigkeiten und Team-Synergien. Die mitgelieferte Laternenland-Vorlage demonstriert das Format. Siehe [Patrons](PATRONS.md) und [JSON-Schema](schemas/patrons.schema.json). Bestehende Welten können dieses Feld auslassen.


### Optionale Abstammungsboni (Engine 1.3)

Spezies und Unterarten dürfen `attribute_bonus` (Attribut: ganze Zahl -3 bis +3) und `growth_bonus` (Attribut: -0,10 bis +0,10) definieren. Bei neuen Rekruten werden beide Ebenen addiert, auf ±4 bzw. ±0,15 begrenzt und mit den vorhandenen Klassenpräferenzen verrechnet. Bereits generierte Charaktere bleiben unverändert.

## Worldbound 1.4: visuelle Spezies und unabhängige Reputation

Spezies, Unterspezies und Manifestationen können optionale `visual`-Blöcke
mit sichtbarer Anatomie, Detailmerkmalen, Kleidung, Komposition und
auszuschließenden menschlichen Merkmalen definieren. `form_visuals` ordnet
einem existierenden Formwert eine zusätzliche Definition zu. Die Felder
und Beispiele stehen unter [Species-aware portrait generation](PORTRAIT-PROMPTS.md)
und im [Species-Schema](schemas/species.schema.json). Bestehende eigene
1.3-Module ohne diese Felder werden weiterhin akzeptiert.

Die Primärfraktion ist weiterhin die stabile ID für Abstammungen oder
generelle Identitäten. In Welten wie Galactic Dominion kann eine zweite
Gruppierungsdimension für politische Zugehörigkeit genutzt werden. Um
stattdessen die vorhandene Reputation, Verträge und Fraktionsshops an
diese Dimension zu binden, setze in `factions.json`
`reputation_dimension` auf die definierte Gruppierungs-ID und
`reputation_factions` auf eine vollständige Zuordnung aller Mitglieder zu
Name, Beschreibung, Theme, Farbe, Bonus, `set_id` und `set_name`.
Die Set-IDs müssen in den Gear Rules vorhanden sein. Die Mitglieds-IDs
sind unabhängig von Primärfraktionen. Das Modul erhält keine zweite
Reputations- oder Währungslogik.

### Unabhängige politische Reputation in 1.4

Setzt ein Modul `factions.reputation_dimension` auf die ID einer vorhandenen sekundären Gruppierungsdimension, muss es für deren sämtliche Mitglieder korrespondierende Objekte in `factions.reputation_factions` definieren (Name, Beschreibung, Farbe, thematische Bonusstatistik, abgestufte Boni, gültige `set_id` und `set_name`). Die IDs dürfen nicht gleichzeitig primäre Abstammungs-IDs sein. Die Referenzen zeigen auf reale Sets in `gear_rules.sets`. Die Engine verwendet dann für Fraktionsreputation, die vorhandenen Verträge und Shops das gewählte Gruppenmerkmal, während Spezies, Klassenzugriff und primäre IDs unverändert bleiben. Gruppensynergien definiert das Modul über die bisherigen `group_conditions`; sie werden nicht durch die neue Reputationsreferenz automatisch dupliziert. Fehlen diese optionalen Felder, bleibt die alte Fraktionsmechanik aktiv. Beispiel: `government` in Galactic Dominion. Details zu den [Sci-Fi-Spielmechaniken](GALACTIC-GAMEPLAY.md).

## Optionale Individualisierung und Expeditionsmittel (1.5)

`content/individualization.json` kann im Manifest als
`individualization` registriert werden. Traits und Wachstumspotenzial
sind einzeln abschaltbar. Eigene Traits deklarieren IDs, deutsche und
englische Bezeichnungen, Polarität, Gewicht, feste begrenzte numerische
Effekte sowie optionale Ausschlüsse und Voraussetzungen. Die Engine
wertet keine beliebigen Skripte oder Formeln aus. Modulautoren können
die Gewichte der Grade F–SS und eine geordnete Wachstumskurve im Rahmen
.80–1.25 angeben (C muss 1 bleiben).

Das optionale `world_rules.expedition_vehicles` definiert Fahrzeugtypen,
Slots, Ausrüstung, Rollen, Attribute, Aufstieg, Kosten und
Zufallsereignisse. Routen können das Fahrzeug optional erfordern.
Die Engine prüft alle IDs und Schranken; gewöhnliche Expeditionen
bleiben unverändert. Fahrzeuge sind nicht Teil des Kampfsystems.
Das [Lantern-Frontier-Template](../module-template/lantern-frontier/)
enthält ein kleines vollständiges Beispiel. Siehe [Individualisierung](INDIVIDUALIZATION.de.md), [Expeditionsmittel](EXPEDITION-VEHICLES.de.md), [Vorschau](ASSET_PREVIEWS.de.md) und [Update 1.5](UPDATE-1.5.de.md). Die erläuternden [Individualisierungs-](schemas/individualization.schema.json) und [Fahrzeug-Schemas](schemas/expedition-vehicles.schema.json) ergänzen die verbindliche Python-Validierung.

## Worldbound 1.6: Identität, Kräfte und Ereignisse

Die zusätzlichen Systeme sind ausschließlich deklarativ und optional. Lege die
benötigten JSON-Dateien unter `content/` ab und verweise im Manifest darauf.
Alte Module brauchen keine Identitäts-, Awakening- oder Rivalitätsdefinitionen.

- `groupings`: Primäre biologische Fraktion und weitere unabhängige Dimensionen
  bleiben getrennt. Mitglieder können auf `classes` und `species` beschränkt sein;
  ein optionales `visual` beschreibt die Erscheinung konkreter Kräfte. Pro
  Attribut sind insgesamt höchstens ±2 Aptitude und ±0,06 Wachstum erlaubt.
  Typisierte Resistenzmodifikatoren werden auf ±0,25 begrenzt. Optionale
  angeborene `passives` müssen echte passive Fähigkeiten referenzieren.
- `identity_rules`: Unabhängige Gruppierungsachsen, lokale Alias-Pools,
  Kostümpresets und rein narrative Identitätsinformationen. Die LLM-Biografie
  kann die zugewiesene Identität nicht umbenennen.
- `awakening`: Verweist auf vorhandene Talentgraphen, keine zusätzliche
  Punktewährung. Stufen und Pfade dokumentieren die tatsächlichen Knoten.
- `chronicle`: Optionale Ereignischronik; LLM-Erzählungen werden ausdrücklich
  pro Event angefordert, nicht automatisch für jeden Kampf.
- Kontrollierte komplexe Fähigkeiten verwenden die zusätzlichen
  Effekt-Definitionen statt Scriptcode. Reaktionen, Kopieren und zusätzliche
  Aktionen sind begrenzt; ultimative Fähigkeiten erhalten eigene Sperren.
- `world_rules.nemesis` / `world_rules.crises`: Opt-in für persistente Rivalitäten und Krisen. Verwende
  die entsprechenden Mechanik-Tags im Manifest, damit die Navigation sie zeigt.

Siehe die Quellkonfiguration des Moduls [Ascendant](../modules/ascendant/README.md)
sowie [Update 1.6](UPDATE-1.6.de.md). Der Modulvalidator prüft alle
Referenzen, Grenzwerte und erlaubten Operationen; fremder Programmcode aus
einem Modul wird nicht ausgeführt.

Detaillierte Beispiele: [Identität und Kostüme](IDENTITY_COSTUMES.de.md), [Awakening und Chronik](AWAKENING-CHRONICLE.de.md), [Nemesis und Krisen](NEMESIS-CRISES.md), [Kombinierte Kampfeffekte](COMBAT-COMBINATIONS.md) und [Gruppierungs-Schema](schemas/groupings.schema.json).

## Optionale Mechaniken in 1.7

- `settlement`: deklarative Gebäude und Stufen, vorhandene Material-IDs,
  Kosten/Produktion/Voraussetzungen und Zuweisungsvorteile. Das Modul erhält
  nur dann die Zufluchtsansicht, wenn es diese Mechanik aktiviert.
- `hazards`: deklarative Umweltbedingungen und Zuordnung zu Schauplätzen.
  Bestehende `world_rules` bleiben ohne dieses Opt-in unverändert.
- Gebäudebilder nutzen die bestehende Asset-Vorschau und gemeinsame
  Modulbilder, nicht einen neuen Generierungsdienst.

Das Beispiel [Ashes of Humanity](../modules/ashes-of-humanity/README.md)
zeigt die Kombination mit Traits, Awakening, Fahrzeugen und Rivalitäten.
Siehe [Update 1.7](UPDATE-1.7.de.md), [Basissystem](SETTLEMENT.md), [Umweltbedingungen](ENVIRONMENT-HAZARDS.md), [Gebäudebilder](SETTLEMENT-ART.de.md) und die JSON-Schemata [settlement](schemas/settlement.schema.json) und [hazards](schemas/environment-hazards.schema.json).

## 1.8 – Taxonomie, Körperformen, Bewegungsarten und Kompendium

Die neuen Dateien `content/anatomy.json` und `content/compendium.json` sind optionale Manifest-Inhalte. Die Engine erzwingt sie in älteren Modulen nicht. Kennzeichne mögliche Speziesvarianten stabil anhand der Taxon-, Art-, Unterart- oder Rassen-IDs. Regeln gelten für Rekrutierung, Fähigkeiten, Ausrüstung, Profile und Kampfszenen. Eine kompakte vollständige Beispielkonfiguration besitzt Lantern Frontier, eine umfangreiche Tierkonfiguration Wild Dominion. Siehe [Anatomiedokumentation](ANATOMY.de.md), [Anatomieschema](schemas/anatomy.schema.json), [Spezies-Schema](schemas/species.schema.json) und [Kompendiumschema](schemas/compendium.schema.json).

## 1.9: Entwicklung, Sekundärressourcen, Unterstützungseinheiten und persistente Gruppen

Die neuen Systeme bleiben **optional**. Keine hartkodierte Modul-ID wird für
die Aktivierung verwendet. Für ein unabhängiges Modul kann die Manifest-Definition
`content.development = "content/development.json"` ergänzt werden. Die
Lantern-Frontier-Vorlage enthält ein validiertes minimales Beispiel für alle drei
Teilsysteme.

- `evolution.enabled`: Jeder `paths[]`-Eintrag besitzt `id`, `name`,
  Beschreibung, optional `groups` (Fraktions-ID) / `classes` (Klassen-ID),
  sowie geordnete `nodes[]`. Knoten definieren `requires` als Liste früher
  definierter Knoten, `level`, `rank`, `cost` (TP), `bonuses` und
  `visual_hint`. Die erste Wahl bestimmt den Pfad. Pro Wert wird der Gesamtbonus
  auf 12 % begrenzt; optionale `resource_modifiers` (capacity/regeneration)
  werden auf 15 % begrenzt. Porträts werden nicht automatisch überschrieben.
- `symbiosis.enabled`: `rules[]` mit kompatiblen Selektoren `left` und
  `right`, aufsteigenden `thresholds` für gemeinsame abgeschlossene Einsätze,
  `max_level` und begrenzten `bonuses`. Aktiv nur, wenn beide Figuren im
  selben Team stehen. Der zusätzliche gemeinsame Bonus pro Wert bleibt
  zusammen mit Kolonieeffekten auf 6 % begrenzt.
- `colonies.enabled`: Grenzen `max_colonies`, `max_members`, `max_level`,
  `specializations[]` mit `bonus` und `production`, `research[]` mit
  Kosten, Mindeststufe und Boni. Autoren können dieselbe Struktur z. B. als
  Gilde, Crew oder Kooperative benennen. Profile speichern nur eigenen Fortschritt;
  gemeinsame Symbolbilder können über `colony_art` erzeugt werden. Tägliche
  freiwillige Abholung hat keinen Streak und keine Offline-Strafe.
- `names.sexless: true` und `name_mode: "mononym"` erlauben nichtmenschliche
  Designationen; die Anwendung blendet menschliche Demografie aus und behält
  interne technische Kompatibilitätsfelder. Anatomieformen, Bewegungen und Habitate
  bleiben maßgeblich; die LLM-Ausgabe ist rein beschreibend.
- Für Ressourcen und temporäre Einheiten siehe [Combat Resources and Support](COMBAT-RESOURCES-SUPPORT.md).
  Alle Pools, Übertragungen, Erzeugungsraten und Support-Lebenszeiten werden
  serverseitig kontrolliert. Vermeide konkrete biologische oder medizinische
  Parameter; Microcosmos ist ausdrücklich fiktionales RPG-Design.
- Für Mutation- und Kolonie-Symbole, Mikromorphologie und FLUX-Prompts siehe
  [Microcosmos Visuals](MICROCOSMOS-VISUALS.md).
- Bestehende Profile und Module benötigen keine Datenumwandlung.
  `scripts/validate_modules.py` prüft die Definitionen vor dem Start;
  zusätzliche Module werden durch die Manifest-Erkennung gefunden.

Schema: [development.schema.json](schemas/development.schema.json). Der Python-Validator prüft zusätzlich modulübergreifende Referenzintegrität und Reihenfolge der Voraussetzungen.

## Optionale Systeme ab Engine 1.10

Alle Funktionen sind unabhängig von der thematischen Welt. Die Beispielvorlage
enthält standardmäßig deaktivierte `world_rules.duels`, `world_rules.time_states`
und eine optionale Manifest-Zuordnung für `content/frontier_systems.json`.

```json
{"duels":{"enabled":true,"bounty_slots":[],"weekly_slots":[]},
 "time_states":{"enabled":true,"states":[{"id":"dawn","name":"Dawn","mods":{"accuracy":0.02}},{"id":"night","name":"Night","mods":{"initiative":-0.02}}],"scene_states":{}}}
```

Duelle haben exakt einen Charakter je Seite; Beschwörungen, zusätzliche Aktionen
und Wiederbelebungen als Fähigkeiten sind darin deaktiviert. Standalone-Duelle
sind Training ohne Belohnung. Autorisierte feste Missionen/Bosse/Bounties können
`duel: true` setzen, sofern Gegnergröße und Gruppenvoraussetzungen passen.
Zeitphasen sind serverseitig kontrolliert, im Kampf gespeichert und begrenzt;
optional können Ressourcenregeneration und Speziesmodifikatoren definiert werden.
Für alternative Hintergrundbilder einen Szenenprompt mit dem Schlüssel
`<scene>_<time_state_id>` ergänzen. Die Engine verwendet vorhandenes
generiertes Variantenbild vor gewöhnlichem Szenenbild und lässt explizite
eigene Hintergrundbilder unverändert.

Missionen können ein optionales `conditions`-Objekt besitzen, z. B.:

```json
{"waves":3,"min_team":2,"max_team":5,"required_classes":["keeper"],
 "protect_index":0,"time_cycle":["dawn","night","dawn"]}
```

Nur gültige Klassen und Phasen verwenden; `protect_index` zählt ab Null.
`survive_rounds` (3–30) ist nur bei Einzelwellen möglich. Gegner und Belohnungen
werden weiterhin autoritativ vom Server verarbeitet. Die vollständige Beschreibung
und weitere Beispiele stehen in [Duels & Temporal Combat](DUELS-TEMPORAL-COMBAT.md).

`frontier_systems.json` kann `{"enabled":false}` enthalten oder ganz fehlen.
Für ein aktives System sind `bindings`, `standing`, `regions`, `events`,
`curses`, `rival_transitions` deklarative Kataloge. Das Manifest enthält
dann die Mechanik `frontier_systems` für die Oberfläche. Als ausführbares
Beispiel dient [Dead Man’s Frontier](../modules/dead-mans-frontier/content/frontier_systems.json).
Pakte enthalten drei Training-Kosten, einen Mindestlevel und -rang, visuelles
Merkmal, einen kleinen exklusiven Passiveffekt und positive/negative
`modifiers`. Effekte werden mit der Paktstufe skaliert; `phase_modifiers`
und `phase_regen` gelten nur in bezeichneten Zeitphasen. Wechsel/Auflösung
kosten begrenzte TP und verändern keinen Charakter dauerhaft. Relikte werden
über eindeutige Base-ID in `gear_rules.bases` identifiziert, keine UI-Namensheuristik.
Rufachsen sind 0–100; Regionen referenzieren gültige Szenen und eine Rufachse.
Events haben Rufvoraussetzung, Zahl an Siegen und einmalige Belohnung.
`discovery_group` kann eine unabhängige Gruppierungsdimension benennen und
`region.affiliation` einen gültigen Mitgliedsschlüssel. Neue Module müssen
keine dieser Funktionen aktivieren. Vor Freigabe den strikten Modulvalidator
und reale Kampftests ausführen.

Die globale Bildverwaltung benutzt Modul-Promptdaten und Artstyle-Defaults.
Weltcover sind generierbare kanonische Vorschauen mit Original-SVG als Fallback;
private Daten werden nicht als globale Generation verwendet. Siehe
[Globale Bildverwaltung](GLOBAL-IMAGE-MANAGEMENT.de.md).

## Engine 1.11 – Optionale Traummechaniken

The Dreaming zeigt eine vollständige Implementierung. Nur Module mit
entsprechenden Definitionen aktivieren die zusätzlichen Systeme.

- `combat_rules.encounter`: initiale und individuelle Stabilität 0–100,
  maximal 1–3 aktive Regeln, maximal 6 Begegnungsebenen. Jede Regel hat ID,
  sichtbaren Namen, Beschreibung, Priorität, Dauer (1–4 Runden), optionale
  Konflikte/Trigger und begrenzte numerische Effekte. Konflikte werden
  deterministisch über Priorität und ID aufgelöst. Regeln dürfen weder
  beliebigen Code noch unbeschränkte rekursive Effekte enthalten.
- `encounter_layers.json`: pro katalogisierter Szene eine Liste mit
  Anfangsebene und höchstens fünf Folgeebenen; Übergänge per festgelegter
  Runde, Bossphase oder einmaligem False Awakening. Hintergrund, Status-
  und Ressourcenänderungen sind validierte Katalogreferenzen.
- `abilities[].encounter_effect`: begrenzte Stabilitätsänderung,
  Aktivierung/Konter einer bekannten Regel oder begrenzter Ebenenwechsel.
  Jede Fähigkeit bleibt an Kosten, Klassen- und sonstige Freigaben gebunden.
- `scenario_paths.json`: optionale Regionen und wiederkehrende Pfade mit
  1–5 äußeren Phasen, festen Seeds bzw. je Besuch abgeleiteten Seeds.
  Eigene Kompositionen sind Trainingsszenarien ohne Spielfortschrittsbelohnung.
  Begegnungszustand wird beim Start validiert und vollständig gespeichert.
- `dream_identity.json`, `groupings.json`, `species.json`: zusätzliche
  Identitätsachsen, kulturelle Einzelnamen, visuelle Erscheinungsformen
  und Gruppen-Synergien. Siehe [Narrative Identity](NARRATIVE-IDENTITY.md).
- `generation.reusable_portrait_policy: "identity"`: rein visuelle
  Identität statt zusätzlicher Varianten für jede Klasse; Detailmodus
  zwei Varianten und Compact eine. Nicht setzen, wenn alte Pool-Keys
  unverändert bleiben sollen.

Der Modulvalidator prüft alle Referenzen, Wertebereiche und Limits beim
Laden. Eine LLM-generierte Beschreibung kann niemals Spielregeln definieren.

## Engine 1.12 – Optionale Identitäts- und Operationssysteme

Midnight Society demonstriert die folgenden generischen, unabhängig aktivierbaren
Mechaniken. Sie bleiben in der neutralen Lantern-Frontier-Vorlage deaktiviert.
Alte Module brauchen keine zusätzlichen Dateien oder Manifest-Einträge.

- `agent_identity.json` definiert berufliche Hintergründe, kulturelle
  Namensdimensionen, Sprachen, Dossierfelder und überprüfte Deckrollen. Deckrollen
  sind explizite, reversible Charakteroptionen mit begrenzten Modifikatoren.
  Herkunft, Name, Sprachen und erzählerische Loyalität verleihen keine
  intrinsische Kampfstärke. Freigaben müssen zu den Klassen und Ausrüstung passen.
- `combat_rules.operations` schaltet die optionalen Informations-/Einflusspools,
  Exposure-Schwellen und Verhandlungen ein. Hierfür müssen die referenzierten
  Ressourcen in `combat_resources.json` definiert sein. `abilities[].operation_effect`
  kombiniert reguläre Kosten mit validierten begrenzten Pooländerungen,
  Informationsfreischaltung und Missionsfortschritt.
- `campaign[].missions[].conditions.operations` definiert optionale Ziele und
  Sieglogik. Sie sind von der Engine geprüfte deklarative Spielwerte; keine
  generierten oder externen Programmskripte.
- `operations.json` mit `enabled`, `locations` und `operations` enthält
  deterministische Pfade aus höchstens acht vorbereitenden, sozialen, taktischen
  oder abschließenden Phasen. Die Felder `scene`, `boss`, `unlock` und `contact`
  referenzieren existierende Definitionen; die Belohnung ist begrenzt und
  Erstabschluss wird atomar abgeglichen.
- `agent_network.json` definiert ein optionales Netzwerk mit Abteilungen,
  Kontakten, Loyalitätsoptionen, Zeitintervall, Guthabengrenze und Cooldown.
  Eingesetzte Charaktere und Fortschritt gehören ausschließlich ihrem Profil.
- `generation.reusable_portrait_policy: "profession"` ist eine alternative
  Poolstrategie für menschliche Charaktere ohne kombinatorische Vervielfachung
  nach Organisation, Deckidentität oder Herkunft. Sie wird nicht automatisch
  auf bestehende Module angewandt. Siehe [Midnight-Art](MIDNIGHT-ART.de.md).

Für vollständige validierte Beispiele und zugelassene Werte siehe die
mitgelieferten JSON-Dateien sowie die Modul- und Mechanikdokumentation.
Die zusätzlichen Navigationseinträge benötigen die entsprechenden
Manifest-Mechaniken. Alle Informationen sind fiktive abstrakte Spielwerte.

Ausführliche Referenzen: [Operationsregeln](OPERATION-RULES.de.md),
[mehrstufige Operationen und Netzwerk](OPERATIONS-NETWORK.de.md).

## Engine 1.13 – Optionale Aktionsprozesse und Karrieren

Celestial Bureaucracy ist eine vollständig fiktive Referenzwelt. Für
Forschung, Ritualvorbereitung, technische Abläufe oder andere Settings
lassen sich dieselben optionalen Mechaniken neu konfigurieren. Alte
Module werden nicht automatisch um Verwaltungsmechaniken erweitert.

- `combat_rules.processes` beschreibt Prozessressourcen, Antragstypen, begrenzte
  Zuständigkeiten und Verzögerungsgrenzen. Kosten und Effekte sind ausschließlich
  servervalidierte Spielwerte. Ein Prozess hat einen endlichen Lebenszyklus,
  auch wenn der Antragsteller ausfällt.
- `career_identity.json` definiert berufliche Identität und unabhängige
  Karrierestufen. Die Engine bindet individuelle Kennnummern an persistierte
  Charakter-IDs. Keine Alters-, Geschlechts- oder moralischen Wertungen in der
  fiktionalen Ressourcenmechanik.
- `department_bureau.json` definiert optionale, einmalig abgleichbare
  Arbeitsaufträge für das vorhandene Basissystem. Belohnung, Mitarbeiterbezug
  und Fortschritt verbleiben im Profil. Die neutrale Vorlage enthält dafür
  `{"enabled": false, "work_orders": []}`.
- `operations.json` kann zusätzliche Modi, mehrstufige Prozessziele und
  definierte Startbedingungen enthalten. Vorhandene Operationsmodi sind
  weiterhin unverändert verfügbar.
- `generation.reusable_portrait_policy: "identity"` behält Spezies, Unterart
  und tatsächliche Gestalt bei, ohne nach Klasse, Abteilung und Dienstgrad
  sämtliche Kombinationen zu rendern.

Die neuen Mechaniken sind rein deklarativ. LLM-Biografien dürfen weder
Beförderungen auslösen noch Ressourcen, Fähigkeiten oder Regeltypen erfinden.
Ein neues Modul benötigt keine Änderung an den bestehenden Spielweltordnern.

Die optionale Fähigkeitseigenschaft `process_effect` ist zusätzlich im
[Ability-Schema](schemas/abilities.schema.json) dokumentiert. Die
semantische Prüfung (bekannte Katalogreferenzen, Kosten, maximale
Verfahrensdauer, Slot- und Klassenkompatibilität) übernimmt immer der
Modulvalidator, nicht das JSON-Schema allein.

## Optionale Debatten und intellektuelle Entwicklung (1.14)

The Grand Debate zeigt eine nicht-gewaltsame Variante des Begegnungskerns.
Interne HP bleiben kompatibel mit älteren Speicherständen; im Modul wird der
Wert als Resolve bezeichnet. Ein explizites `combat_rules.debate` aktiviert
die unabhängigen Ressourcen Evidence, Insight und Coherence (über die
normalen Ressourcen-Definitionen), Argumentationsketten, fallacy conditions,
Publikumseinfluss und Shared Understanding. Ohne diesen Eintrag werden keine
Debattenzustände, universellen Debattenaktionen oder Sonderziele angelegt.

- `argument_types`: eindeutige ID, Name, Beschreibung, sortierte
  Stufen (thesis, premise, reason, evidence, conclusion, mindestens drei),
  optionale Evidenz-/Erkenntniskosten und begrenzte Abschlusswirkung.
- `fallacies`: geschlossene Liste serverseitig geprüfter Bedingungen;
  das bloße Benennen eines Fehlschlusses beweist ihn nicht. Fehlschlüsse
  können keine permanente Blockierung auslösen.
- `topics`: erlaubte Argumenttypen für jedes Thema. Szenario-Konfiguration
  `debate` legt Thema, Format, Kooperationsmodus und Startwerte fest.
- `debate_effect` für Fähigkeiten: deklarative Beiträge, Prüfen, Korrigieren,
  Verknüpfen, Publikumseinfluss und Ressourcenänderungen. Die Engine prüft
  Stufenreihenfolge und Kosten. Alle Fortschritte sind gedeckelt.
- Formate: dialogue, public, symposium, logical, duel, assembly, examination.
  Missionsziele können abgeschlossene Argumente, Evidenz, kohärente
  Schlussfolgerungen, Erkenntnis, identifizierte/akzeptierte Fehler,
  Publikumseinfluss, gemeinsame Erkenntnis oder gehaltene Positionen prüfen.
- Der LLM-Output ist nur zusätzliche fiktionale Darstellung: Er ist niemals
  Autorität für Wahrheitsurteile, Gültigkeit, Spielwerte oder Belohnungen.

Die optionalen intellektuellen Identitäten, Akademieentwicklung, Mentoring,
gemeinsame Werke und historischen Referenzen sind am neuen Modul demonstriert.
Bevölkerungsmerkmale und historische Herkunft sind nicht mit tatsächlicher
Intelligenz gleichzusetzen; Datenregeln definieren nur Spielkompatibilitäten.
Das historische Kompendium hält redaktionelle Quellen und fiktive Werke
getrennt. Neue Module können dieselben Mechaniken anpassen oder weglassen.
Siehe die [Moduldokumentation](../modules/the-grand-debate/README.md).

## Optionale Teamunterstützung, Herkunft und regionale Kampagnen (1.15)

- `combat_rules.team_support` verbindet drei individuelle positive Ressourcen (Moral, Fokus, Entschlossenheit) mit begrenzten gemeinsamen Ressourcen. `support_effect` an aktiven Fähigkeiten kann Kosten, Fortschritt, Moral und Unterstützungsboni definieren. Ohne Konfiguration bleibt der bisherige Kampf unverändert. Siehe [Team-Support-Vertrag](TEAM-SUPPORT-RULES.de.md).
- `personal_background` ergänzt voneinander unabhängige Herkunft und Berufsgeschichte, die nicht automatisch die Zugehörigkeit zu einer Fraktion bestimmen; die Namenspools folgen der Herkunft. Der generische Modul-Template-Eintrag deaktiviert diese Option.
- `regional_campaign` definiert eine abstrakte Kartenansicht mit einmaligen Aufgaben, Voraussetzungen und begrenzten, serverseitig verbuchten Belohnungen. Die Option kann ohne Änderung an den bisherigen Kampagnen deaktiviert bleiben. Embers ist ein vollständiges Beispiel, kein reales geografisches oder militärisches Modell.
- `generation` kann modulweit eigene bildliche Kategorien, Stilvorgaben und eindeutige Schlüssel für Kanon-Assets definieren. Normale Bulk-Aufträge werden persistiert und in begrenzten Chargen abgearbeitet; die Worker prüfen die Kanon-Zuordnung vor dem Generieren.


## Engine 1.16: Entdeckungsreisen und Museum

Opt-in in der Manifest-Content-Map: `expedition_journeys`, `discovery_museum` und `expedition_identity`. Die Vorlage liefert deaktivierte Definitionen; die entsprechenden Seiten erscheinen nur mit aktiviertem Mechanikmerkmal. Bereits existierende Module können die Schlüssel auslassen.

- `expedition_journeys.json`: `resources`, `stages`, `regions`, `events`, Kapazitätsgrenzen, Regionsabhängigkeiten und optionale `vehicle_environment`. Jede Stufe muss für jede Region mindestens ein erreichbares Ereignis besitzen. Genau eine kostenlose sichere Entscheidung ist obligatorisch; alle Ressourcen, Fortschritts- und Wahrscheinlichkeitswerte sind begrenzt. Die Engine prüft alle Klassen-, Trait-, Spezies- und Szenenreferenzen.
- `discovery_museum.json`: Sammlungen, Kategorien, fiktive Eigenschaftsprofile, Kosten, Forscherrollen, Restaurierung und Freischaltungen. Das Spiel erzeugt ein kanonisches Fundstück erst bei der Entdeckung. Die Darstellung ist davon unabhängig; ein fehlgeschlagenes Generierungsjob entfernt kein Objekt. Die Journal- und Inventarkapazität ist begrenzt. Bei erreichtem Inventarlimit bleibt die Reise abschließbar.
- `expedition_identity.json`: eigenständige Dossier- und personenbezogene Reisefakten; persönliche Geschichten beruhen auf gespeicherten Spielereignissen. Biografische und visuelle Fakten sowie private Medien bleiben profillokal.
- API: `/api/journeys`, `/api/journeys/prepare`, `/api/journeys/{id}/choose`, `/api/journeys/{id}/cancel`, `/api/museum`. Alle Fortschrittsentscheidungen und Belohnungen sind serverseitig. Aktive Reisen reservieren die ausgewählten Charaktere und Fahrzeuge; abgeschlossene Reisen liefern idempotente Quittungen. Export/Import vollständiger Profile validiert kanonische Zustände erneut.
- Bestehende `world_rules.expedition_vehicles`, `settlement`, `hazards`, `encounter_layers` können unabhängig konfiguriert werden. Artstyle-/LoRA/Workflow-Auswahl bleibt profilorientiert; gemeinsame Kategorieicons, Regionsbilder und Gegnerportraits werden nicht mit allen prozeduralen Fundstückkombinationen multipliziert.

Vollständige Beispiele und Feldvalidierung: `modules/great_expedition/`, `backend/ud/expedition_journeys.py`, `backend/ud/discovery_museum.py` und `backend/ud/expedition_identity.py`. Siehe [Museum](DISCOVERY-MUSEUM.de.md), [Art Direction](GREAT-EXPEDITION-ART.de.md), [Fahrzeuge](EXPEDITION-VEHICLES.de.md) und [Update](UPDATE-1.16.de.md).

## Engine 1.17 – modulinterne Medienidentität und TV-Produktionen

`generation.subject_visual_styles` erlaubt sender-/gruppenspezifische
Stilstandards und unveränderliche Darstellungsanforderungen je Existenzform.
Siehe [Last Broadcast Art Direction](LAST-BROADCAST-ART.de.md). Die
Definitionsdateien befinden sich in `modules/last_broadcast`. Das
optionale `broadcast_production`-System baut auf den bereits vorhandenen
mehrstufigen Aufgaben und dem Sammlungssystem auf; neue Module können es
über ein Manifest und die dazugehörigen Konfigurationsdateien ausdrücklich
aktivieren. Ohne Aktivierung bleiben die bisherigen Regeln maßgeblich.

## 1.18 – Carnival und Artstyle-Regeln

Alle neuen Mechaniken sind optional und werden anhand der Modulkonfiguration
erkannt. Das Modul `carnival_of_shadows` enthält die vollständigen Beispiele für
`carnival_identity`, `carnival_performances` und `carnival_curiosities`.
`generation.subject_visual_styles` kann die natürliche Visualisierung mit
`renderer: "carnival"` wählen. Die hinterlegten Formmerkmale sind von der gewählten
künstlerischen Darstellung zu unterscheiden. Neue Module müssen keine eigenen
Artstyle-Menüs implementieren: der globale Regelmanager lädt ihre vorhandenen
Spezies, Formen, Fraktionen, Klassen und Asset-Kategorien.

## Engine 1.19: Optionale Cyberware und verbindliche Token-Wahrscheinlichkeiten

Die optionale `implants`-Mechanik verwendet eigene stabile anatomische Slots, Körperformen, Kategorien, Kapazitätsgrenzen, Tags, organische Entwicklungspfade und kurzlebige Fähigkeitseffekte. Das vollständige Referenzmodul Neon Divide zeigt, wie `content/implants.json`, Arten/Unterarten, Klassen, Ressourcen und sichtbare Modifikationen zusammenwirken. Siehe [Implantate](IMPLANTS.de.md). Bereits ausgelieferte Welten müssen das neue System nicht aktivieren.

Jedes Modul muss in `content/progression.json` den Abschnitt `recruitment.rarity_probabilities` ausfüllen. Alle Token- und Rang-IDs müssen exakt übereinstimmen, jede Zeile muss 100 % ergeben und Pity-Ziele müssen innerhalb der zulässigen positiven Ränge liegen. Keine stillen Fallbacks bei ungültigen Dateien. Die Standardverteilung, Schema und Erweiterungspunkte stehen in [Rekrutierung](RECRUITMENT-119.de.md). Die künftige profilbezogene Custom-Game-Konfiguration ist vorbereitet, wird aber noch nicht angeboten.
