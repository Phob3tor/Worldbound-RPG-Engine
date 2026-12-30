# Legends of Olympus 1.0.0 — Divine Ascension

Install by copying the entire `legends-of-olympus` directory into Worldbound RPG Engine 1.3.x's modules directory and restarting the application. This is data-only module content; no executable code, external dependencies, model files or internet URLs are required. Select the module when creating a profile. Its profiles, generated assets and progression are separate from other modules.

## Setting and mechanics

The Olympian Covenant holds together the mortal poleis, mythic peoples and divine realms of the Aegean. A broken seal leads champions from the Oracle of Delphi through Crete, forgotten islands, the sea, the Underworld and the awakening of the Titans to Olympus. Names, campaigns and visual descriptions are original mythic reinterpretations.

- 16 playable ancestries, each with explicit appearance, resistances, class eligibility, weighted aptitude/growth and lineage-specific names and passive talents.
- 18 class disciplines: Hoplite, Myrmidon, Amazon Champion, Spartan Vanguard, Hunter, Pankratiast, Oracle, Priest, Divine Champion, Titan Warrior, Stormcaller, Pyromancer, Tidecaller, Soulbinder, Beastmaster, Enchantress, Divine Smith and Trickster.
- 338 active/passive abilities, including original conditional damage chains, support, mitigation, life drain, resource manipulation, summoning, AP changes, control and protected resurrection. Class-restricted and ancestry-restricted signature abilities coexist with patron-specific rites.
- 45 statuses. Petrified uses the same bounded stun guard as other hard control; stacks, resources and revival limits remain engine-controlled.
- 16 gods independently assigned from class or ancestry. Divine Favor is long-term progression, earned from victorious battles, expeditions and genuine ten-level milestones; training does not grant favor. Five progressive thresholds unlock stronger passive blessings and, once rank/level and 150 favor requirements are met, patron-specific abilities. A team with at least two champions of the same patron can share a bounded communion bonus.
- 12 damage types, six combat resources, 14 summon templates; summon capacity and durations are bounded.
- 34 graph talent trees (18 class and 16 ancestry), 12 equipment slots, 33 categories, 78 base types, 70 catalog items, 57 gear sets, 38 materials, 54 crafting recipes, 14 socket components and 10 enchantments. The Aegis of Athena, Trident of the Abyss, Golden Fleece, Bow of Artemis, Titan's Heart and Wings of Icarus are myth-themed gear; mechanics derive from config.
- Seven chapters with 35 authored missions (133 named encounters), 12 dungeon bosses including Hydra, Medusa, Minotaur, Talos, Cerberus, Cronus and Typhon; seven raid routes, forty tower floors and seven expeditions, daily/weekly rewards, contracts, bounties, arena, training, survival, sandbox and progression remain engine-driven.
- Crown and creature portraits are generated with the supplied mythic morphology, not inferred stereotypically; no image model or copyrighted film still is included. Each of the 26 local scene fallbacks plus the module cover and logo is a handcrafted programmatic SVG. The default generation style is Classic Sword and Sandal Cinema (`sword-and-sandal`); user overrides affect visual style, not the Greek subject.
- Names are chosen from local per-ancestry lists with gender-specific given-name pools and place/patronymic bynames. The smallest pools contain 86 feminine names, 90 masculine names and 87 bynames. Characters are adults; ancestry/class does not impose moral alignment. The LLM supplies biography and motivates the assigned identity/patron but cannot determine rank, class, name or mechanical attributes.

English content is the authored default; German localization includes key module terms, all ancestry and class names, setting/place names, patron/progression labels, token names and mechanical ability descriptions. Some authored flavor prose and ability titles remain English when no separate German translation is supplied, using the normal locale fallback.

## Validation

Regenerate authored content deterministically from the source checkout with `python scripts/author_olympus.py`. Use the engine's strict module validator rather than editing runtime source code. Additions must keep stable IDs and reference existing content.

Observed results during development: strict manifest validation passed; 5-test module suite passed (338 ability definitions exercised, 384 name rolls, 48 simulated battles, round range 13–45; 24 A wins and 24 B wins, no draws); additional ancestry/localization and shared petrification guard tests passed separately; HTTP mock smoke passed all six tested combat modes. Named technique refinements were made after the full suite run and strict validation was rerun.

Tests in the full engine source:
- `PYTHONPATH=backend .venv/bin/python -m pytest -q -s tests/test_olympus.py` validates content references, names, affinities, ancestry attribute bonuses and localization, all 338 executable skill/passive definitions, and 48 seeded mixed-team AI battles.
- `tests/run_olympus_http.sh` exercises the actual HTTP service with temporary data and separate ComfyUI mock. It registers a module profile, generates a Cyclops JPEG and biography, checks patron assignment, and completes arena, campaign, dungeon, raid, tower and survival battles.
- GPU/real ComfyUI rendering and long-term competitive balance remain target-system tests. The seeded battle sanity audit is not a statistical guarantee of perfect class or campaign balance.

The module is independent of historical Arena of Empires: creative reimaginings of divine beings and mythology are intentional. Existing modules' records and assets are not modified by the module.
