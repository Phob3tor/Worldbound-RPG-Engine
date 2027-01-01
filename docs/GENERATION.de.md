# Modulspezifische KI-Generierung und gemeinsame Weltgrafiken

Worldbound nutzt die bewährte lokale ComfyUI-Anbindung. Die Serverlogik erzeugt
weiterhin alle Kampfeigenschaften, Gegenstandswerte, Belohnungen und Namen
deterministisch oder nach den konfigurierten Zufallsregeln. Das LLM verfasst
ausschließlich beschreibende Texte. Die bisherigen FLUX-FP8-/GGUF-Workflows sowie
der lokale LLM-Workflow bleiben nutzbar. Es ist kein zusätzlicher llama.cpp-Server
und kein neues Modell erforderlich.

## Promptvorlagen

Das Modulmanifest verweist den Inhaltsschlüssel `prompts` auf
`prompts/prompts.json`. Die Vorlagen verwenden einfache Platzhalter nach
`string.Template`-Syntax: `$name` oder `${name}`. Ein tatsächliches
Dollarzeichen wird als `$$` geschrieben. Es wird kein Python, JavaScript,
HTML-Templatecode oder Ausdruck ausgeführt. Fehlende/ungültige Pflichtvorlagen
werden bei der Modulvalidierung beanstandet.

| Vorlage | Erlaubte Platzhalter |
|---|---|
| `character_portrait` | `gender age traits archetype supernatural` |
| `biography_system` | keine |
| `biography_user` | `language facts` |
| `local_bio` (description, biography, motivation, quote) | `name archetype origin species faction subtype motivation` |
| `avatar_default` | keine |
| `profile_portrait` | `subject` |
| `enemy_prefix` | `portrait` |
| `enemy_fallback` | `name archetype` |
| `boss_portrait` | `label hint archetype description` |
| `boss_hints` | Wörterbuch, Boss-ID bzw. `default` |
| `item_portrait` | `name slot visual rarity set` |
| `item_system` | keine |
| `item_user` | `language facts` |
| `relationship_system` | keine |
| `relationship_user` | `language facts` |
| `icon` | `category label description` |
| `location_background` | `category label scene description` |
| `reward_background` | `label description` |

Im Wörterbuch `catalog` werden Szenerien, individuelle Beschreibungen für
Token, Währungen, Materialien, Shops und Reward-Header hinterlegt. Klassen,
Fähigkeiten und Statuseffekte dürfen zusätzlich einen eigenen Schlüssel
`icon_prompt` enthalten. Diese Beschreibung wird in die allgemeine, zentrierte
Icon-Kompositionsvorlage eingebettet. Für individuelle Bossgesichter ist
`portrait_hint` vorgesehen; Kampagnengegner nutzen ihre feste Erscheinung.

In Modern Horror stammen Spezies, Fraktion, Unterart, Erscheinungsform,
übernatürliche Merkmale, Moral und Motivationen aus Modulregeln. Diese Fakten
werden explizit in die Biografie mitgegeben. Namen bleiben verbindlich und
werden bei der LLM-Ausgabe serverseitig kontrolliert, so wie im bisherigen Spiel.

## Optionale Workflow-Konfiguration

`content/generation.json` enthält für jedes Modul:

- `defaults`: Optionale Werte für neue Profile (z.B. Modell, LoRA,
  Bildgröße, Steps, Guidance, LLM-Modelldatei). Bestehende Kontoeinstellungen
  bleiben erhalten. Verbindungs-URL und Mock/Live-Modus werden nicht durch
  Modulinhalte umgestellt.
- `workflow_profiles`: Optionale ComfyUI-Profile zusätzlich zu den bisherigen
  globalen externen Workflow-Dateien. Die API-JSON-Datei wird relativ zum
  Modulverzeichnis angegeben; sie darf dieses nicht verlassen.
- `prompt_prefix`, `prompt_suffix`: Zusätzliche Stilhinweise für sämtliche
  Bild-Workflows.
- `image_formats`: JPEG bleibt Standard. Für gemeinsam generierte Icons und
  Hintergründe können Module `png` oder `webp` anfordern; vorhandene
  Transparenz wird dann erhalten.
- `shared_assets` (optional): Wörterbuch von stabilen Asset-Schlüsseln zu
  relativen Bildpfaden unter `assets/` des Moduls.

Ein eigenes Profil entspricht dem vorhandenen Workflow-Profil-Schema. Beispiel:

```json
{
  "defaults": { "portrait_profile": "custom_flux", "width": 256, "height": 256 },
  "workflow_profiles": {
    "custom_flux": {
      "file": "workflows/portrait.api.json",
      "kind": "portrait",
      "map": {
        "prompt": ["4", "text"],
        "seed": ["7", "seed"]
      },
      "output": { "node": "9", "key": "images" }
    }
  },
  "prompt_prefix": "Original illustrated dark fantasy style.",
  "prompt_suffix": "No lettering."
}
```

Die konkreten Node-IDs und Eingaben müssen natürlich zum exportierten
ComfyUI-API-Graph passen. Die Engine prüft Graphstruktur, Mappings,
Node-Verfügbarkeit, Links und Modellwerte vor dem Einreichen des Prompts.
UI-Workflow-Dateien sind weiterhin zum manuellen Austausch geeignet, für den
Server jedoch bitte API-JSON verwenden. Globale Profile und benutzerspezifische
Mapping-Overrides bleiben verfügbar.

## Gemeinsame und persönliche Bilder

Alle **kanonischen** Modul-Icons, Kampagnen-, Missions-, Shop-, Dungeon-,
Raid-, Reward-, Expeditions-, Turm- und sonstigen Schauplatzhintergründe sowie
definierten Gegner-/Boss-/Pool-Portraits werden beim Generieren in
`modules/<modul-id>/assets/generated/` gespeichert. Der kleine
`index.json` ordnet stabile Asset-Schlüssel den tatsächlichen Bildern zu.
Originaldatei und Thumbnail werden atomar geschrieben; bei expliziter
Neugenerierung erhält das neue Bild eine neue ID. Ältere Kämpfe können ihr
vorheriges Bild weiter anzeigen. Alle Accounts **desselben** Moduls greifen auf
diesen Bestand zu, ohne erneut generieren zu müssen. Parallele Aufträge für
denselben Schlüssel werden dedupliziert. Ein anderes Modul erhält keinen
Zugriff auf diese Dateien über die Medien-API.

Generierte individuelle Charakterportraits, Itembilder, persönliche Profilbilder
und eigene, account-spezifische Inhalte (manuell erstellte Gegner/Fraktionen/
Kampagnen, aktive Sandbox-Content-Packs) werden weiterhin ausschließlich in den
privaten Accountdaten gespeichert. Eigene Bild-Uploads im Asset-Manager ersetzen
nur die Ansicht dieses Profils; sie veröffentlichen keine Dateien an andere
Accounts. Sammel-Neugenerierung überspringt persönliche Bilder. Eine explizite
Ersetzung ist möglich und sollte die Wirkung bei Modulbildern beachten.

Alte Underworld-Dynasty-Installationen enthalten möglicherweise bereits
account-lokale, generierte Weltbilder. Diese werden nicht ungefragt in die
Modulbibliothek kopiert, weil alte Content-Packs und benutzerdefinierte Inhalte
nicht sicher von kanonischen Bildern unterschieden werden können. Ihre Dateien
und Verweise bleiben erhalten und gelten als persönliche Overrides. Neue
kanonische Generierungen nutzen den gemeinsamen Modulbestand.

Bilder der gemeinsamen Bibliothek werden im Vollbackup über den Modulordner
gesichert. Ein reiner Profilexport speichert private Bilder und Modulreferenzen,
nicht die gesamte Weltgrafiksammlung. Beim Wechsel auf einen anderen Rechner
den Modulordner inklusive `assets/generated/` mit übertragen oder die fehlenden
Grafiken einmal neu generieren. Generierte Dateien sollten nicht in ein
öffentliches Git-Repository oder Release-Archiv übernommen werden.

Die Code- und Mock-Tests überprüfen die tatsächlichen Graph-Inputs, JSON-Ausgaben,
JPEG-Bilder, Shared-Caches, Kontoisolation, Fehlerzustände und Uploadschutz.
Die Entwicklungsumgebung verfügt nicht über dieselbe RTX-4090/
ComfyUI-Modellinstallation. Die Tests simulieren Inferenz ausdrücklich;
sie belegen keine echte Modellqualität oder GPU-Leistung.

## Neu in Engine 1.1: Arena of Empires und erweiterte Asset-Kataloge

Das dritte Modul definiert eine klar antike Bildsprache: sandsteinfarbene
Architektur, Bronze-/Eisenobjekte, antike Kleidung und naturalistische,
stilisiert gezeichnete erwachsene Charaktere. Die Charakterprompts nutzen
die konkrete gewichtete Herkunft, individuelle Erscheinung, Klasse, Frisur,
Rüstung, Kopfbedeckung, Schmuck, Gesichtsausdruck und Persönlichkeit.
Historische Inspiration ist keine starre ethnische Zuordnung. Es werden
keine modernen oder magischen Erscheinungsmerkmale angefordert.

Für Module mit streng ausgewählten regionalen Namen kann `names.pool_policy`
auf `strict` gesetzt werden. Das serverseitige Namenspaar aus dem ausgewählten
Pool bleibt verbindlich. Die LLM-Biografie erhält den Namen und die
`naming_convention` (z.B. Patronym oder regionaler Beiname statt eines modernen
Familiennamens). Erfundene oder nicht im kulturellen Alias-Pool enthaltene
KI-Aliasnamen werden verworfen. Auch die lokale Biografie ohne LLM nutzt bei
strikter Konfiguration nur ihren eigenen Alias-Pool.

Optionale Schlüssel in `prompts/prompts.json`:

- `identity_context`: zusätzlicher textlicher Identitätskontext. Unterstützte
  Platzhalter: `$group_name`, `$group_label`, `$origin`, `$traits`.
  Der bisherige Einsetzpunkt `$supernatural` der Portraitvorlage bleibt aus
  Kompatibilitätsgründen bestehen, dient aber nun als allgemeiner Platzhalter
  für Identität, Gruppierungen, Herkunft und ggf. Speziesmerkmale.
- `portrait_traits`: Liste der Felder aus der generierten Charaktererscheinung,
  die im Portraitprompt berücksichtigt werden sollen.
- `item_portrait`: zusätzlich `$category` und `$category_prompt`; modulspezifische
  Gegenstandskategorien können eine eigene Beschreibung und einen eigenen
  Bildhinweis in `gear_rules.json` definieren.
- `catalog.additional_categories`: optionale Liste zusätzlicher Asset-Kataloge.
  Deklarierte graphbasierte Talentbäume, Kategorien, Gruppierungsdimensionen
  und aktivierte Ruhmsysteme liefern darüber hinaus automatisch passende
  Asset-Typen. Alte kompakte Kataloge bleiben gültig.

| Asset-Typ | Stabiler Schlüssel |
|---|---|
| Nation/primäre Gruppierung | `faction:<id>` |
| Zusätzliche Gruppierung | `group:<dimension_id>:<member_id>` |
| Schadenstyp | `damage:<id>` |
| Gegenstandskategorie | `category:<id>` |
| Talentbaum-Icon | `talent-tree:<tree_id>` |
| Talentknoten-Icon | `talent:<node_id>` |
| Talentbaum-Hintergrund | `talent-background:<tree_id>` |
| Achievement-Icon | `achievement:<id>` |
| Ruhmstufen-Icon | `fame:<id>` |
| Spielmodus-Kulisse | `scene-mode:<id>` |
| Challenge-Kulisse | `challenge:<id>` |

Die Kataloge `damage_art` bestehen aus ID → `[Anzeigename, Bildbeschreibung]`,
`mode_art` und `challenge_art` aus ID →
`[Anzeigename, Szenen-ID, Bildbeschreibung]`. Allgemeine Textvorlagen wie
`damage_description`, `category_description`, `talent_description`,
`talent_tree_description`, `achievement_description`, `fame_description`
und `group_description` akzeptieren `$name` und `$description`.
Eigene `icon_prompt`-Felder in Inhaltsdefinitionen haben Vorrang. Mit `catalog.shop_scenes` lassen sich Shop-IDs individuellen Szenen zuordnen; `catalog.talent_scene` ist der Standard für Talentbaum-Hintergründe.

Modulbezogene Gegnerpools berücksichtigen die zugehörigen Herkunfts-/Speziesprofile,
kompatiblen Klassen und die konfigurierten Geschlechtergewichte. Gerade bei
zahlreichen Gruppen steigt die Anzahl der möglichen Kombinationen. Deshalb
bleibt die GPU-Warteschlange bewusst begrenzt; nach Abschluss eines Batches
kann der nächste begonnen werden. Kanonische neue Grafiken sind weiterhin
modulweit gemeinsam nutzbar und müssen nicht je Account neu generiert werden.
Die vorhandene optionale FLUX-LoRA-Konfiguration, kleine Auflösungen und
JPEG-Komprimierung bleiben unverändert.

### Verifikation 1.1

`tests/run_arena_generation_http.sh` startet eine unabhängige lokale
Mock-ComfyUI-Instanz und den echten Spielserver mit isolierter Kopie aller
Module. Der Test prüft unter anderem die kulturell strikt zugeordneten Namen
und generierten Charakter-JSON-Daten, die modulspezifischen Graph-Inputs,
erweiterte Asset-Kategorien, gemeinsam genutzte JPEG-Dateien,
nationenspezifische Gegnerportraits und private Charakterbilder.
Die Mock-Instanz führt ausdrücklich **keine KI-Inferenz** aus; das tatsächliche
Aussehen und die LLM-Textqualität auf der RTX 4090 hängen weiterhin vom
lokalen Modell, LoRA und den gewählten ComfyUI-Einstellungen ab.

## Erweiterungen in Worldbound 1.2 / Arcane Realms

Die Porträtvorlage `character_portrait` akzeptiert zusätzlich `$subject`.
Dieses Feld beschreibt die Person bzw. die nichtbiologische Erscheinung.
Herkunftsprofile können `biological: false`, `portrait_hint`, und
`portrait_pool_subtypes: true` definieren. Dadurch bekommen beispielsweise
Elementare und Konstrukte keine erzwungene menschliche Haut-, Haar- oder
Altersbeschreibung. Subtypen und Klassen können eigene `portrait_hint`-
Angaben haben. Gegnerpools unterscheiden bei solchen Profilen die Subtypen
im stabilen Asset-Schlüssel. Kanonische Beschwörungen verwenden ihre eigene
Porträtvorlage `summon_portrait` (`$label`, `$description`).

| Asset-Typ | Schlüssel |
|---|---|
| Ausrüstungsset | `item-set:<id>` |
| Handwerksstation | `craft-station:<id>` |
| Stationskulisse | `craft-station-background:<id>` |
| Rezeptkategorie | `craft-category:<id>` |
| Rezept | `recipe:<id>` |
| Sockeltyp | `socket:<id>` |
| Sockelkomponente | `component:<id>` |
| Verzauberung | `enchantment:<id>` |
| Kampfressource | `resource:<id>` |
| Beschwörung | `summon:<id>` |

Die optionale Textgenerierung für Katalogobjekte verwendet denselben lokalen
ComfyUI-LLM-Workflow wie die Gegenstandsbeschreibung. Die Einstellungen für
Modelle, GPU, LoRAs und Sprache werden weiter berücksichtigt und nicht durch
ein Modul hart überschrieben. `asset_lore_system` und `asset_lore_user`
(`$language`, `$facts`) beschreiben den Auftrag, ohne die vom Modul definierten
Spielmechaniken oder Werte zu verändern. Die kanonischen Beschreibungen werden
sprachabhängig in `assets/generated/lore.json` im jeweiligen Modul gespeichert;
private Inhalte bleiben im Account. Die API `POST /api/mission-backgrounds/queue`
akzeptiert `include_lore: true` für Bild und Text sowie `lore_only: true` nur
für Text. Diese Optionen sind nur für dafür definierte Asset-Typen aktiv.
Eine Beschreibung kann ohne Neugenerierung des vorhandenen Bildes ergänzt
werden. Ein Textfehler verwirft ein bereits erfolgreich generiertes Bild nicht.
Die Asset-Übersicht zeigt Bild- und Textstatus getrennt.

Alle kanonischen Hintergründe, Icons, Gegner- und Beschwörungsporträts sowie
Katalogtexte sind innerhalb des jeweiligen Moduls geteilt; Charakter-,
Gegenstands- und Profilbilder eines Accounts bleiben privat. JPEG und neutrale
graue, zentrierte Icon-Hintergründe bleiben Standard. Bei Sicherungen sollten
die generierten Moduldateien und die Accountdaten gesichert werden.

`tests/run_arcane_generation_http.sh` prüft die vier Welten über einen echten
HTTP-Spielserver und einen unabhängigen Mock-ComfyUI-Dienst, einschließlich
neuer Katalogarten und geteilter textlicher Beschreibungen. Es ist kein
GPU-Inferenztest; individuelle LoRA-Bilder und Stil müssen lokal geprüft werden.

## Art Direction ab 1.3.0
Jedes Modul hat einen voreingestellten Stil (`generation.artstyle`). Die
Originalmodule verwenden Graphic Novel (Underworld), Horror Illustration
(Modern Horror), Realistic Digital Painting (Arena of Empires) und Fantasy
Illustration (Arcane Realms); Legends of Olympus verwendet Classic Sword and
Sandal Cinema. Der Stil ist getrennt von den Modul- und Motivprompts.

In Settings → Art Direction stehen 22 mitgelieferte Stile und eigene
Stilprofile bereit. Die wirksame Reihenfolge ist: Job-Override, Modul-Kategorie,
Kategorie, Modul, globaler Stil, Modul-Default. Stilprompts, Komposition,
Zusätze und Workflowprofil können geändert werden. Die Vorschau zeigt die
zusammengesetzten Promptbestandteile. Technische Modellparameter und LoRA-Ketten
werden in FLUX Settings konfiguriert; siehe [FLUX/LoRA](FLUX-LORA.md).

### Gesamten Bildbestand neu rendern
1. Stil auswählen und speichern. Der bisher sichtbare Bestand bleibt aktiv.
2. **Regenerate all** in Art Direction öffnen, gewünschte Bildfamilien wählen
   (Modul-Icons/Hintergründe, feste Gegner, private Portraits/Items/Avatar).
3. Optional auch noch fehlende Bilder erzeugen. Manuelle Uploads werden im
   Gesamtplan ausgelassen; einzelne Varianten können ausdrücklich ausgewählt werden.
4. Plan starten. Die Einstellungen werden eingefroren und der Plan füllt
   schrittweise die begrenzten Warteschlangen, auch nach einem Neustart.
   Pausieren/Fortsetzen/Abbrechen beeinflusst wartende Jobs; bereits in
   ComfyUI laufende Bilder dürfen sauber fertig werden.
5. Neue Bilder werden erst nach erfolgreicher Generierung aktiviert.
   Frühere Varianten können über die Variantenauswahl wieder verwendet werden.
   Persönliche Medien bleiben owner-lokal, Modulvarianten werden weiterhin
   nur innerhalb derselben Welt geteilt.

Eine Stiländerung hält die aus Modul, Charakter und Gegenstand stammenden
Fakten weitgehend konstant, ist jedoch eine neue KI-Generierung, keine
garantiert identische Komposition oder Gesichtsreproduktion. Kompatible
Stil-LoRAs und gleiche Seeds können die Konsistenz verbessern. Die bisherigen
Varianten bleiben auf der Festplatte; sehr große Bestände benötigen
entsprechend Zeit und Speicher. Eine exakte Schätzung ist ohne genügend
eigene Messwerte nicht möglich.

## Worldbound 1.4 – Speziesmerkmale und Laufzeit

[Portrait-Prompt-Architektur](PORTRAIT-PROMPTS.md) beschreibt die
modularen Anatomie-, Manifestations- und Kompositionsdefinitionen,
die finale Vorschau, die Diagnose der Workflow-Nodes und den Vergleich
mit früheren Prompts. Korrigierte Prompts lösen keine automatische
Neugenerierung aus. [Generierungszeit und Queue](GENERATION-ETA.md)
erklärt die serverseitigen Messungen und die Anzeige verbleibender Zeit.

## Optionale Asset-Vorschau in 1.5

Siehe [Asset-Vorschau-Galerie](ASSET_PREVIEWS.de.md) für repräsentative Beispiele, Varianten, Prompts, Seed, LoRA und ausdrücklich bestätigte Wiederverwendung. Die bestehende direkte Generierung bleibt verfügbar.
