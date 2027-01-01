# Ashes of Humanity · v1.0.0

A standalone, original post-collapse world for **Worldbound RPG Engine v1.7.x**. It uses Worldbound's optional local ComfyUI integration (FLUX for visuals and a local LLM for biographies); mock generation works without either model. The setting is grounded in fictional biological change, recovery, technology and social conflict, not supernatural magic or real-world technical weapon simulation.

## Installation

1. Upgrade to Worldbound v1.7.x if necessary.
2. Extract this folder under `modules/ashes-of-humanity/` with `manifest.json` immediately inside the directory.
3. Restart the `game` service: `docker compose restart game`.
4. Create a **new profile** and select Ashes of Humanity. Existing profiles remain in their original module.
5. The module ships with original local SVG previews, location fallbacks and faction symbols. Optional generated art is local; existing portraits are not automatically regenerated. The existing preview gallery provides review before mass generation.

## Contents

| Content | Quantity |
|---|---:|
| Playable species / lineages | 8 |
| Independent factions / origins | 12 / 8 |
| Character classes | 20 |
| Playable abilities | 380 |
| Talent trees | 48 |
| Damage types / resources | 13 / 8 |
| Campaign chapters | 8 |
| Campaign missions | 40 |
| Authored mission enemy encounters | 158 |
| Restricted Zone bosses | 15 |
| Extinction Threat raids | 8 |
| Last Frontier tower floors | 40 |
| Settlement Emergency crisis templates | 10 (four stages each) |
| Survival buildings | 14 |
| Environmental conditions | 10 |
| Salvage Run routes | 12 |
| Expedition vehicles / upgrade parts | 10 / 16 |
| Expedition crew roles / events | 9 / 7 |
| Equipment bases / catalog items | 102 / 82 |
| Equipment sets | 65 |
| Crafting recipes | 54 |
| Socket components / modifications | 14 / 10 |
| Base resource types / upgrade materials | 12 / 24 |
| Scene backgrounds with local fallbacks | 36 |
| Original faction emblem artwork | 12 |

## Independent survivor identities

Biological species, origin, affiliation and character class are separate. Humans, Radborn, Mutants, Feral Strains, Bioengineered, Augmented, Synthetics and Sporebound can join the twelve Wasteland Powers where the class matrix allows. Mutations use existing character traits, individual attribute potential and optional progression paths; a normal battle does not force permanent negative mutations. Grounded appearance prompts distinguish visible genetic and mechanical changes rather than merely using different clothes or faces.

Gear uses the existing native random rolls, material costs, sockets, crafting, salvage and upgrades. The twelve faction-exclusive gear sets honor affiliation restrictions, and other specialty equipment can depend on class or species. The vast Spore Mother, Rust Colossus and other non-playable giant entities use explicitly authored nonhuman compositions.

## The Sanctuary

The optional base comprises fourteen upgradable facilities with assigned personnel and resource production. Its economy uses the twelve named resources: Scrap, Metal, Components, Electronics, Fuel, Water, Food, Medical Supplies, Research Data, Biomass, Rare Alloys and Energy Cells. These are obtainable through ordinary rewards, production and expeditions without a mandatory survival-depletion mechanic. The optional communications tower opens two late expedition routes; the other ten remain available independently of that building.

## Convoy expeditions

Ten vehicle types range from the Wasteland Buggy to the Mobile Command Vehicle. Vehicles use existing carrier management, eight upgrade slots, sixteen vehicle-specific parts and nine crew roles. Twelve distinct Salvage Run routes comprise one introductory foot expedition and eleven vehicle-backed journeys, each with relevant resource rewards and seeded expedition events. Fuel is a local material used for vehicle upgrades and obtainable by supply runs; this module does not charge a separate per-departure fuel fee. Vehicles do not participate in tactical combat.

## Campaign — Wasteland Chronicles

1. **The Last Shelter** — establish an independent refuge and protect a shared resource ledger.
2. **Roads of Dust** — negotiate contested passage between surviving settlements.
3. **Beneath the Ruins** — recover community records in underground cities.
4. **The Contaminated Lands** — discover altered ecosystems and viable communities.
5. **Echoes of the Old World** — study forgotten technology and independent archive rights.
6. **Project Helix** — uncover preserved research and individual testimony.
7. **The Machine Frontier** — protect independent synthetic identities.
8. **A World Reborn** — preserve shared knowledge and independence rather than rebuild exclusive control.

Archivist Amara Reed, organizer Daria Vale, navigator Riven Cale, White Lantern medic Lena Okafor and researcher Sera Mor recur throughout the story. Ten replayable settlement emergencies use four ordered stages and canonical boss finales. The generic Wasteland Rivals system remains optional.

## Data layout

- `manifest.json`: module declaration and compatibility.
- `content/`: species, independent affiliations, classes, abilities, campaign, combat, world, economy, equipment, hazards and optional settlement rules.
- `names/`: deterministic naming and alias pools.
- `prompts/`: English scene and object descriptions independent of UI language.
- `locales/`: English/German localized module terms and authored content.
- `config/`: module theme, scene labels and fallback references.
- `assets/`: original SVG cover, logo, location backgrounds and faction emblems.

No model weights, user content or existing generated imagery are bundled.
