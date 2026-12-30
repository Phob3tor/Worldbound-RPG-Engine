# Worldbound 1.1: modulare Engine und Arena of Empires

## Analyse vor der Erweiterung

Die erste Worldbound-Version trennte Inhalte, Themes, Prompts und Assets schon
vom Programm. Sie enthielt aber kausal mit Underworld verbundene Annahmen:
sechs Charakterränge, neun Primärattribute, drei alte Ausrüstungsslots,
feste Talentpfade, ein primäres Fraktionsfeld und sechs Rekrutierungstoken.
Diese Annahmen waren in Validatoren, API, Benutzeroberfläche und
Kampfberechnung verteilt. 1.1 erweitert die Datenverträge und hält die alten
Formate als Adapter verfügbar. Profile sind unverändert an ihre Welt gebunden.

## Gruppierungen (Nation, Fraktion, Spezies, Gilde …)

Der bestehende `factions`-Katalog bildet die primäre Gruppierung. Sein
`label` bzw. `group_label` kann zum Beispiel Nation lauten. IDs bleiben
stabil; `assignment:"explicit"` plus optionale `weights` konfiguriert die
Verteilung. Speziesprofile können erlaubte Klassen, Unterarten, gewichtete
Formen, visuelle Merkmale und Namenspools hinterlegen. Zusätzliche unabhängige
Gruppierungsdimensionen werden als neue manifest content-Datei eingetragen:

```json
[
  {"id":"guild","name":"Guild","members":[
    {"id":"wayfinders","name":"Wayfinders","weight":2},
    {"id":"lamplight","name":"Lamplight","weight":1}
  ]}
]
```

Jedes Mitglied kann zusätzlich `classes`, `appearance` und `name_pool`
besitzen. Ein Charakter erhält pro Dimension ein Mitglied. Die Auswahl ist
seedbasiert reproduzierbar. Alte Spielstände ohne diese Zusatzfelder erhalten
einen deterministischen Standard. Fähigkeiten und Talentbedingungen können
etwa `"groups":{"guild":["wayfinders"]}` nutzen, Ausrüstung in
`requirements` den Schlüssel `group:guild`. Mehrere Bedingungen sind UND-
verknüpft; mehrere IDs einer Bedingung sind ODER-alternativ. Synergien erlauben
zusätzlich `"group_conditions":{"guild":{"same":2}}`, `distinct` und
`members:{"wayfinders":2}`. Charakter- und Team-API geben Labels und IDs aus.

Arena verwendet keine biologische Überlegenheit durch die Nation: Unterschiede
sind Herkunft, Namenskonvention, visuelle Merkmale, Traditionen, zulässige
Spezialfähigkeiten und kleine Team-/Set-Boni.

## Attribute, Werte, Ränge, Slots und Token

Die optionale Datei `character_rules` enthält `attributes` als Liste
`{id,name}`, `gender_weights`, `active_slots` / `passive_slots` als
Schwellen aus `rank,level,slots`, sowie `stats`.
Eine Formel verwendet `base`, `rank`, `level`, `terms` als
Attribut-Koeffizienten, `max_terms` als Liste aus `attributes,coefficient`,
`min`, `max` und `decimals`. Keine ausführbaren Ausdrücke. Beispiel:
`"attack":{"base":10,"terms":{"strength":1.5},"min":1,"decimals":0}`.
Die Kampfprotokollwerte hp, attack, defense, initiative, accuracy, evasion,
crit, crit_damage, status_accuracy, status_resistance und resistance sind
notwendig; weitere Werte können abgeleitet und angezeigt werden. Die Engine
kennt die vorhandenen begrenzten Effektoperationen, nicht beliebigen Code.

Raritäten kommen weiterhin in `rarity` mit aufsteigenden, lückenlosen Rank-IDs,
Wahrscheinlichkeitsgewicht, Levelgrenze, Farbe, Namen und Promotionskosten.
1–12 Ränge, bis Level 1000 werden validiert. Anpassungen müssen mit den
referenzierenden Missionen, Items und Belohnungen konsistent sein.
In `progression` kann `token_definitions` eine eigene Liste
`{id,name,min_rank}` bereitstellen. `starter_token`, Pity-Regeln, Zeilen der
Drop-Matrix und Marktpreise müssen dieselben Token-IDs/-spalten verwenden.
Drop-Matrixwerte sind exklusive Basispunkte, höchstens 10.000 pro Zeile.
Schwellen und Labels müssen zur Anzahl der Drop-Tiers passen.
Charakterränge, Item-Raritäten und Drop-Tiers sind verschiedene Konzepte.

## Ausrüstung und Talentbäume

Die Datei `gear_rules.json` definiert die Slots, Kategorien und Basisitems,
Affix-Pools, Set-Boni und Kompatibilitätsregeln. Ein Gegenstand mit zwei
belegten Slots wird unter genau einem Ankerslot gespeichert: zusätzliche
Slots sind belegt, nicht zusätzliche Items. Das schützt vor doppelten
Set-Boni oder Stat-Boni. Anforderungen gelten bei Ausrüstung, Autoselektion,
Presets, Import und Kampf-Statistik. Deckungsgleiche Sets zählen einzelne
Items. Arena demonstriert zehn Slots mit Haupt- und Nebenhand sowie
mehreren Schmuckplätzen. Keine Bindung an konkrete nationale IDs im Python-
oder React-Code. Siehe Moduldaten für vollständige Beispiele.

Graph-Talente werden mit Datenpositionen, Kanten, Voraussetzungen,
Punktquellen, Klassenzugriff, Ausschlussgruppen, Refunds und validierten
Effektoperationen konfiguriert. Das Legacy-Format darf unverändert bleiben.
Vollständiges Schema: [Talentgraphen](talent-graphs.md).

## Namensgebung und Generation

`names/names.json` kann `pools` mit `first`, `last` und optional
geschlechtsspezifischen `first_female`, `first_male`, `last_female`,
`last_male`, und `alias` besitzen. `pool_policy:"strict"` verhindert
jeden Rückfall auf einen anderen Pool, auch wenn dieser voll ist.
Dann muss die jeweilige Liste erweitert werden. Vornamen/Nachnamen werden
lokal ausgewählt, an das LLM übergeben und serverseitig wieder eingesetzt.
Beinamen sind optional; in einem strikten Pool nur kuratierte Einträge.

Modulweite Bilder landen unter `modules/<id>/assets/generated/`, private
Portraits/Inventargegenstände im jeweiligen Profil. Neue Kategorien können
über die Prompts und die Asset-Verwaltung erkannt werden. Die bestehende
Workflow- und LoRA-Konfiguration bleibt erhalten. Arena verwendet ein
historisch inspiriertes fiktives Setting, keine Rekonstruktion einer
einzelnen historischen Epoche. Portraits werden beim Nutzer erzeugt, nicht
als vorgerenderte echte Modellbilder ausgeliefert.

## Ruhm

`fame.json` kann das System mit `enabled:true` einschalten. Ein aufsteigender
`tiers`-Katalog startet bei Schwelle null; `maximum` und `points` begrenzen
die Belohnung. Es gibt keinen Kampfwertbonus. Ruhm entsteht aus serverseitig
abgerechneten Kämpfen (nicht Training) und ist Teil des Charakterzustands.

## Bewusste Grenzen

Die Engine ist ein datengetriebenes rundenbasiertes RPG, kein
beliebiges Plug-in-Laufzeitsystem für ausführbaren Modulcode. Währungen für
eingebaute Mechaniken (Promotion, Training, Fraktionsguthaben, Farm-Marken)
haben stabile Rollen und können thematisch benannt werden; neue
Ausgabe- oder Erwerbsmechaniken brauchen Engine-Unterstützung.
Kampfformeln und Effekte sind begrenzte deklarative Operationen. Die Module
definieren Inhalte und aktivierte vorhandene Modi, keine beliebigen neuen
Kampfprotokolle. Schutzgrenzen für Definitionen, Bildformate und Importgröße
verhindern ungültige oder übergroße Daten. IDs in bestehenden Saves sollen
nicht umbenannt oder entfernt werden.
