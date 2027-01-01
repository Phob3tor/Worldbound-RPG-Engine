# Ascendant · Age of Superhumans · v1.0.0

A standalone, original superhero and supervillain setting for **Worldbound RPG Engine v1.6.x**. This content pack requires no separate engine or network service. It uses Worldbound's optional local ComfyUI integration (FLUX for visuals and a local LLM for biographies); mock generation works without either model. Its characters, costumes and organizations are original and do not deliberately recreate any existing superhero franchise.

## Install

1. Upgrade to Worldbound v1.6.x if required.
2. Extract this folder under `modules/ascendant/` with `manifest.json` immediately inside the directory.
3. Restart the `game` service: `docker compose restart game`.
4. Create a **new profile** and select Ascendant. Existing profiles stay with their original module.
5. The module ships with original local SVG previews, location fallbacks and organizational emblem artwork. Optional generated art is local; existing portraits are not automatically regenerated. The existing preview gallery provides review before mass generation.

## Contents

| Content | Quantity |
|---|---:|
| Playable biological species | 7 |
| Independent power origins | 12 |
| Organizations | 10 |
| Alignments | 4 |
| Character classes | 24 |
| Playable abilities | 550 |
| Talent trees | 60 |
| Damage types / resources | 18 / 10 |
| Campaign chapters | 8 |
| Campaign missions | 40 |
| Authored mission enemy encounters | 158 |
| Threat Zone bosses | 15 |
| Megathreat raids | 8 |
| Infinity Protocol floors | 40 |
| Field Operations routes | 10 |
| Dynamic crisis templates | 12 (four stages each) |
| Expedition carriers / upgraded parts | 4 / 10 |
| Carrier crew roles / voyage events | 6 / 5 |
| Equipment bases / catalog items | 100 / 82 |
| Equipment sets | 62 |
| Crafting recipes | 54 |
| Socket components / modifications | 14 / 10 |
| Materials | 38 |
| Scene backgrounds with local fallbacks | 32 |
| Original organization emblem artwork | 10 |

## Independent superhuman identities

Biological species, origin of extraordinary powers, character class, alignment and organizational affiliation are separate. A human mutant can be a gravity manipulator, an alien humanlike being can use technology, and a synthetic being can be a heroic gadgeteer. Character aliases and costumes are independently assigned; the selected artstyle and optional custom prompts determine their imagery.

Ascendant uses the optional generic engine systems for power awakening, bounded combat interactions, traits and potential, alternate portraits, and persistent rival and crisis events. The original Western comic-book defaults retain individual anatomy: an energy entity needs a luminous nonhuman body, while a Vigilante needs a practical individualized human costume rather than an automatic cape. The Endless Machine, Forgotten Star and other non-playable giant entities use explicitly authored nonhuman compositions, not a generic recruit frame.

## Organization powers

The Aegis Initiative, Nightwatch, Horizon Institute, Ascendant Order, Obsidian Assembly, Project Chimera, Omega Directorate, Astral Covenant, Arcane Circle and Iron Syndicate have independent membership, reputation, symbols and distinct gear credentials. Their political goals do not define every member's moral alignment. The ten organization-exclusive equipment sets enforce organization membership; specialty items independently enforce class, origin or species restrictions.

## Campaign — World Chronicles

1. **The Awakening** — investigate the first unexplained energy wave in Meridian.
2. **City of Vigilantes** — independent investigators dispute a hidden civic record.
3. **Project Chimera** — recover testimony from an abandoned scientific initiative.
4. **War of the Ascendants** — maintain independent oversight as rival factions seek authority.
5. **Machine Rebellion** — defend the rights of autonomous artificial minds.
6. **The Broken Timeline** — preserve conflicting histories rather than force one version.
7. **Cosmic Reckoning** — investigate an ancient archive beyond Meridian's orbit.
8. **Age of Oblivion** — stop the Null Architect from imposing a single authorized memory of the world.

Reporter Mira Vale, researcher Solenne Rook, civic mediator Elias Venn and time traveler Nyra Cale guide the investigation through competing testimonies and fictional rival organizations.

## Dynamic City Crises

The module defines twelve replayable crisis categories, with four ordered stages and seeded scene/enemy choices. They include autonomous machines, containment emergencies, interstellar contact, scientific anomalies, mystical anomalies, organizational conflict, dimensional rifts and fractured timelines. Each culminates in a canonical authored Threat Zone boss. The system uses the existing bounded turn-based battle mechanics and the generic Nemesis/Crisis infrastructure; no separate action-game simulator or mandatory model generation is needed.

## Field expedition carriers

The existing optional expedition vehicle system supports the Command Van, Recovery Rover, Hover Carrier and Orbital Shuttle. Equip five separate carrier slots and assign personnel to six roles (field commander, navigator, medic, engineer, scout and researcher). Three of the ten Field Operations are vehicle-backed, with bounded success, duration and reward modifiers, and five seeded expedition events; the other seven retain normal independent expeditions. Vehicles remain excluded from tactical combat.

## Data layout

- `manifest.json`: module declaration and compatibility.
- `content/`: species, independent affiliations, identity, classes, abilities, campaign, combat, world, economy, equipment and optional crisis/rival rules.
- `names/`: deterministic naming and alias pools.
- `prompts/`: English scene and object descriptions independent of UI language.
- `locales/`: English/German localized module terms and authored content.
- `config/`: module theme, scene labels and fallback references.
- `assets/`: original SVG cover, logo, location backgrounds and organizational emblems.

No model weights, user content or existing generated imagery are bundled.
