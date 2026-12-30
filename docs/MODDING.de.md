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
