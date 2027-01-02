<div align="center">

# Worldbound RPG Engine

**Build your roster. Master your world. Make it your own.**

A self-hosted, modular collectible RPG engine featuring tactical turn-based combat, deep character progression, twenty-one distinct game worlds, and optional local AI-powered artwork and storytelling.

**Version 1.21.0 · Fluid Experience**

## DISCLAIMER: THIS APP WAS COMPLETELY WRITTEN BY AI

[Features](#features) · [Game Worlds](#game-worlds) · [Getting Started](#getting-started) · [Local AI](#local-ai-with-comfyui) · [Modding](#create-your-own-world) · [Documentation](#documentation)

</div>

---

[Deutsche Kurzfassung](docs/README.de.md)

## Fluid Experience (1.21)

All 21 existing worlds, saved games, authored content and model workflows remain compatible. This release focuses on large collections and practical play: paginated inventory and loot, safer thumbnail lifecycle, bounded statistics, saved filters and teams, optional equipment recommendations and comparison, a rewards center, global search, configurable navigation and dashboard, battle presentation preferences, and redacted technical diagnostics. No new world or balance changes.

Read the [update guide](docs/UPDATE-1.21.de.md), [performance and verification report](docs/FLUID-TESTBERICHT.de.md), and the [diagnostics guide](docs/FLUID-DIAGNOSTICS.de.md). Equipment recommendations are opt-in and must be confirmed; the installation never automatically removes existing images or gear.

## Creative Freedom (1.20)

Choose **Sandbox**, **Progression**, or **Custom Game** when creating a profile. Custom Game retains the earned economy while exposing profile-local recruitment probabilities, per-token pity, starting resources, activity-specific reward rules and bounded difficulty controls. Preview and validate rules, store named presets, exchange JSON, or restore module defaults without deleting progress. Existing profiles keep their original modes; already accepted draws and battles keep their snapshots.

The twenty-one worlds retain their content and mechanics. Local image generation now prioritizes authored identity, anatomy, visible age and setting before render treatment; local text generation is grounded in the saved subject and game facts. The Prompt Inspector shows the composed prompt, legacy comparison, actual mapped workflow values, and previous prompt when recorded. Targeted regeneration remains an explicit operation, including scope and prompt-version filters. The update does not replace existing or manually uploaded artwork.

See the [Custom Game guide (German)](docs/CUSTOM-GAME.de.md), [Prompt and age guide](docs/CREATIVE-FREEDOM.de.md), [Update guide](docs/UPDATE-1.20.de.md), [Test report (German)](docs/CREATIVE-FREEDOM-TESTBERICHT.de.md), [World-by-world prompt audit](docs/CREATIVE-ASSET-AUDIT.de.md), and [Prompt examples](docs/CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.md).

## Overview

Worldbound RPG Engine is a browser-based collectible role-playing game framework designed for players who enjoy building powerful teams, experimenting with character synergies, collecting equipment, and progressing through challenging encounters.

Originally developed as **Underworld Dynasty**, the project grew into a reusable, data-driven engine. The rules, content, visual identity, names, and generation prompts of each setting are defined in separate world modules. This allows different genres to share one combat and progression system without forcing them to share the same characters, character classes, lore, or economy.

Worldbound runs on your own machine. There are no mandatory cloud AI services, advertisements, real-money purchases, or external game servers. The optional ComfyUI integration generates character portraits, biographies, equipment illustrations, enemy portraits, icons and environments using models hosted on your own hardware.

You can also play without a GPU using the deterministic mock generation mode. It is intended for testing and gameplay with placeholder artwork and text.

## Features

### Character collection and progression

- Recruit unique characters across multiple rarity ranks with module-defined recruitment tokens and probabilities.
- Choose between **Progression**, **Sandbox** and **Custom Game** when creating an account.
- Build a roster with distinct classes, factions, nations, species, or other setting-specific affiliations.
- Discover class- and faction-restricted abilities and equipment; experiment with compatible builds.
- Level up characters, train attributes, improve skills, unlock talents, advance mastery, and promote characters.
- Use branching talent graphs with prerequisites, multiple trees, exclusive choices and bounded bonuses.
- Explore character relationships, backgrounds, appearance, biographies and personal artwork.
- Filter and sort the roster and battle-selection list; organize favorite, locked and archived characters.
- Inspect available training and promotion points directly in a character's detail view, with balances updating after upgrades.

### Tactical combat

- Turn-based battles with action points, initiative, target selection and configurable AI tactics.
- Build teams around distinct roles, complementary abilities and faction synergies.
- Module-defined damage types, resistances, buffs, debuffs and status effects.
- Optional secondary combat resources, resource costs and recovery.
- Summoned units with independent actions, durations and limits.
- Multi-stage boss and raid encounters, encounter-specific rules, and combat reports.
- Animated visual effects for abilities and combat events.
- Manual combat, Auto-Battle and resource-limited Auto-Farming in Progression and Custom Game modes.

Game outcomes, rewards, statistics and character progression are calculated by the engine on the server. AI-generated biographies do not determine combat statistics, rarity, ability eligibility or loot.

### Campaigns and endgame

| Mode | Purpose |
| --- | --- |
| Campaign | Advance through authored chapters, encounters and story missions. |
| Arena | Test different team builds against opposing squads. |
| Survival | Face successive encounters and manage attrition. |
| Training | Experiment with characters and mechanics without ordinary progression rewards. |
| Dungeons | Challenge themed encounters and bosses for specialized rewards. |
| Raids | Face multi-stage encounters with demanding team compositions. |
| Tower | Progress through increasingly challenging floors. |
| Bounties and challenges | Complete targeted, daily and weekly objectives. |
| Expeditions | Send characters on timed assignments for rewards. |

Availability, encounter definitions, objectives and reward tables depend on the selected world.

### Equipment, crafting and economy

- Variable equipment slots, item categories, rarities, sets and randomized properties.
- Equipment restrictions based on class, faction, ancestry or other module-defined criteria.
- Slot occupancy rules, including two-handed equipment where applicable.
- Materials, crafting recipes, workshops, crafting queues and item dismantling.
- Equipment sockets, socket components, enchantments and upgrade systems.
- Inventory management and equipment comparisons.
- Progression rewards from battles, contracts, achievements, login rewards and expeditions.
- Market and token economy, with reward and drop rates controlled by the active module.

**Progression** provides a traditional collectible RPG experience: the standard starting reward is ten Standard recruitment tokens; further tokens and resources must be earned. **Sandbox** removes many resource restrictions so players can explore builds, test content and experiment freely.

**Custom Game** retains the earned economy while letting each player configure their own probabilities, payout rules, pity and difficulty. All three modes use virtual in-game rewards only. There are no purchases, paid pulls or cash-out mechanics.

### Local AI generation

- Character portraits and biographies
- Equipment artwork and descriptions
- Enemy and boss portraits
- Mission, dungeon, raid and environmental backgrounds
- Token, currency, ability, class, faction and other icons
- Module covers and personal profile pictures
- Per-world art direction, configurable FLUX workflows, LoRA management and an expanded local LLM configuration
- Persistent generation queues and non-destructive image variants

AI integration is optional. See [Local AI with ComfyUI](#local-ai-with-comfyui).

## Game Worlds

Worldbound 1.21.0 includes twenty-one distinct, playable modules. Each world defines its own identity, visual theme, roster, naming conventions, content and gameplay variations.

| World | Setting | Classes | Abilities | Campaign missions |
| --- | --- | ---: | ---: | ---: |
| [Underworld Dynasty](modules/underworld-dynasty/) | Urban noir and criminal syndicates | 12 | 200 | 23 |
| [Modern Horror](modules/modern-horror/) | Supernatural horror and the world beyond the veil | 12 | 200 | 27 |
| [Arena of Empires](modules/arena-of-empires/) | Ancient civilizations and historical-inspired conflict | 14 | 244 | 27 |
| [Arcane Realms](modules/arcane-realms/) | High fantasy, magic and mythical creatures | 20 | 350 | 36 |
| [Legends of Olympus](modules/legends-of-olympus/) | Greek mythology and sword-and-sandal adventure | 18 | 338 | 35 |
| [Galactic Dominion](modules/galactic-dominion/) | Original space opera and futuristic character combat | 20 | 388 | 40 |
| [Tides of Fortune](modules/tides-of-fortune/) | Original maritime adventure, pirates, crews and ships | 18 | 376 | 40 |
| [Ascendant: Age of Superhumans](modules/ascendant/) | Superhuman origins, powers, rivalries and city crises | 24 | 550 | 40 |
| [Ashes of Humanity](modules/ashes-of-humanity/) | Post-apocalyptic survival, settlements and environmental hazards | 20 | 380 | 40 |
| [Wild Dominion](modules/wild-dominion/) | Natural animal anatomy, wildlife exploration, instincts and adaptations | 20 | 442 | 40 |
| [Microcosmos](modules/microcosmos/) | Fictional microscopic ecosystems, evolution, colonies and symbiosis | 24 | 504 | 40 |
| [Dead Man’s Frontier](modules/dead-mans-frontier/) | Original supernatural Gothic-Western frontier | 26 | 550 | 50 |
| [The Dreaming](modules/the-dreaming/) | Surrealism, dreams and psychological fantasy | 30 | 592 | 50 |
| [Midnight Society](modules/midnight-society/) | Original cinematic retro espionage RPG | 30 | 540 | 50 |
| [Celestial Bureaucracy](modules/celestial-bureaucracy/) | Original supernatural administrative satire | 30 | 540 | 50 |
| [The Grand Debate](modules/the-grand-debate/) | Peaceful ancient Greek philosophical debate | 30 | 540 | 50 |
| [Embers of Resistance](modules/embers_of_resistance/) | Fictional European resistance and humanitarian cooperation, 1939–1945 | 30 | 540 | 50 |
| [Great Expedition](modules/great_expedition/) | Original interwar pulp adventure and fictional supernatural archaeology | 30 | 540 | 50 |
| [Last Broadcast](modules/last_broadcast/) | Original analog television universe and genre-shifting casts | 30 | 540 | 50 |
| [Carnival of Shadows](modules/carnival_of_shadows/) | Victorian gothic circus, illusion and theatrical journeys | 30 | 540 | 50 |
| [Neon Divide](modules/neon_divide/) | Original cyberpunk city, cyberware and digital consciousness | 30 | 540 | 50 |
| **Total** | **21 worlds** | 498 | 9,434 | 888 |

These are authored content definitions included in the release, rather than a count of individual possible AI-generated characters.

### Neon Divide

<img src="modules/neon_divide/assets/preview.svg" alt="Neon Divide original future city artwork" width="640">

Build a team of fictional organic, cybernetic, synthetic and digital individuals in an original neon megacity. Twelve independent affiliations and distinct body architectures unlock compatible roles, equipment and reversible cyberware. Installed external components inform portraits; hidden components remain hidden. Capacity, wear, resource costs and organic alternatives are game rules, not real technical or medical models. The module introduces 30 classes, 540 authored class abilities and 50 missions across ten chapters.

Global recruitment has exact module-defined probabilities, rarity ceilings and capped pity. Existing characters and previously paid jobs retain their rank. See [Neon Divide](modules/neon_divide/README.md), [update guide](docs/UPDATE-1.19.de.md) and [test report](docs/WORLDBOUND-1.19-TESTS.de.md).

### Carnival of Shadows

<img src="modules/carnival_of_shadows/assets/preview.svg" alt="Carnival of Shadows original theatrical artwork" width="640">

The twentieth world is an original, supernatural carnival in an alternate Europe around 1900. Its independent troupes, species, and classes range from joyful comedians and acrobats to mirror illusionists, living masks, and clockwork artists. Manage a troupe's stage facilities, participate in nine-stage Grand Performances with seven distinct ratings, travel on Grand Tours, and curate masks, curiosities and programmes created from completed performances.

Version 1.18.0 also adds installation-wide and profile-scoped art direction rules, with deterministic selectors, previews and explicit regeneration controls. The original module settings and generated assets remain the default unless an operator deliberately changes the applicable rules.

See [Carnival of Shadows](modules/carnival_of_shadows/README.md), [Artstyle Rule Manager](docs/ARTSTYLE-RULES.md), [performances and cabinet](docs/CARNIVAL-PERFORMANCES-CABINET.md), [update guide](docs/UPDATE-1.18.de.md), and [test report](docs/WORLDBOUND-1.18-TESTS.de.md).

### Last Broadcast: Please Stand By

<img src="modules/last_broadcast/assets/preview.svg" alt="Last Broadcast original retro television module artwork" width="640">

The nineteenth world is an original 1980s analog television universe. Build a broadcast station and recruit live-action presenters, cartoon characters, stop-motion creatures, puppets, mascots, and signal entities. The show's changing programme formats and bounded signal and audience resources shape turn-based encounters. Cast and crew can take part in entirely fictional television productions; collect and restore lost programmes and VHS artifacts in an optional archive.

The setting has original fictional channels, programmes, titles, identities and logos. The local LLM generates flavor text, never authoritative rewards or scores. No actual television recordings, external advertising, purchases, or music are generated. Portrait prompts respect the character's form (hand-drawn animation, practical effects, textile puppetry, and so forth) as well as compatible art direction. See [Last Broadcast](modules/last_broadcast/README.md) for mechanics, [visual identity and art direction](docs/LAST-BROADCAST-ART.de.md), [update guide](docs/UPDATE-1.17.de.md), [test report](docs/WORLDBOUND-1.17-TESTS.de.md), and [modding](docs/MODDING.de.md) for configuration.

### Great Expedition: Age of Discovery

<img src="modules/great_expedition/assets/preview.svg" alt="Great Expedition original pulp-adventure artwork" width="640">

The eighteenth world follows a fictional expedition society between 1920 and 1939. Recruit researchers, explorers and supernatural beings, traverse an illustrated world map, prepare supplies, resolve branching expedition events and document discoveries. Twelve regions feature 126 event templates across nine stages, with supply preparation, optional vehicles and first-clear automation. The world includes 30 classes, 540 abilities, 12 societies, 12 species and 72 subtypes. Each artifact has independently determined rarity, preservation, research progress and provenance; a museum can hold documented discoveries, replicas and loans without removing heritage from its home. Optional local LLM and ComfyUI jobs supply fictional descriptions and individual artwork for objects actually discovered.

The supernatural civilizations, inscriptions and exceptional finds are fictional. Real cultures are not treated as monster populations. The game uses bounded deterministic rules for supplies, progression and rewards; narrative AI does not choose game outcomes.

### Embers of Resistance

<img src="modules/embers_of_resistance/assets/preview.svg" alt="Embers of Resistance fictional module artwork" width="640">

The seventeenth world is a fictional network of resistance communities in Europe during 1939–1945. Medical care, mutual aid, morale, trust, and cooperation across borders are central, alongside abstract turn-based encounters. Complete nonviolent humanitarian assignments, develop facilities and advance a fictional regional campaign. Characters have independent regional origins, professions, organizations and personal histories. The setting is historical inspiration, not a reconstruction or operational guide. The resistance opposes Nazi rule and occupation, not a population or nationality. Generated artwork depicts fictional adults and is not archival evidence.

**Engine-wide continuous asset generation:** ordinary bulk generation for missing or selected enemy portraits, backgrounds, icons and eligible descriptions is stored as a persistent plan. The worker dispatches bounded waves (up to 180 portrait or 600 background/icon jobs, subject to the configured lower queue limit), then automatically dispatches the next wave. Close the browser while generation continues; pause, resume or cancel in the corresponding Settings panel. Failed jobs are reported rather than retried indefinitely. The engine and ComfyUI must remain running.

### The Grand Debate: The Pursuit of Wisdom

<img src="modules/the-grand-debate/assets/preview.svg" alt="The Grand Debate module artwork" width="640">

The sixteenth world is a fictional ancient Greek intellectual community. Your team of philosophers studies, debates and teaches instead of using physical violence. Twelve historically inspired schools cooperate or disagree across authored questions. Arguments use structured premises and evidence, independently tracked insight, coherence and audience influence. Shared understanding can be a successful conclusion for both sides.

The game uses finite, deterministic rules for evaluating its fictional arguments; an LLM never decides philosophical truth, validity, rewards or outcomes. The scholarly reference separates historical context, sources and uncertainties from invented game lore. Academy development, mentoring and treatises extend progression. All new rules are optional for other modules.

### Celestial Bureaucracy: Pending Approval

<img src="modules/celestial-bureaucracy/assets/preview.svg" alt="Celestial Bureaucracy module artwork" width="640">

Eternity requires proper documentation. Build a department in a wholly
fictional supernatural administration, staffed by independent species,
clerks, auditors and unlikely colleagues. A contradictory apocalypse
authorization drives ten chapters and fifty missions. Bureaucracy is a
gameplay mechanic, not a usability requirement: workload, approvals,
bounded application processes, jurisdiction, countermeasures and alternative
objectives provide tactical choices beyond HP damage. Career progression is
separate from character rarity, and shared module assets keep image generation
manageable.

### Midnight Society: Secrets Never Sleep

<img src="modules/midnight-society/assets/preview.svg" alt="Midnight Society module artwork" width="640">

Enter a fictional alternate 1960s–1970s world of international intrigue:
30 professions, 540 abilities, 12 original organizations, 15 equipment slots,
120 authored equipment types, 42 talent trees, 16 locations and 50 campaign
missions. Sixteen bosses, eight raids, 12 classified operation paths, 40 tower
floors, 12 expeditions and 16 recurring crises complement tactical battles.

Agent dossiers combine professional backgrounds, cultural naming, optional
cover identities and loyalty profiles. Bounded Intelligence, Exposure and
Influence pools support alternative objectives and negotiations, while
persistent operations carry preparation and information across phases.
The Network provides contacts, departments and relationships, and the Classified
Archive records fictional discoveries. Support specialists have meaningful
objectives beyond damage. The module uses abstract game values only; it is not
a simulation of real-world intelligence operations.

Retro thriller visuals have a module-specific art default and nine style
presets. The compact enemy-portrait mode avoids multiplying professions by
every possible affiliation, cover and location. Shared scene, contact,
vehicle and icon assets are reusable across accounts; personal portraits
and dossiers remain private.

### The Dreaming: Beyond the Waking World

Walk through an original fictional dream reality of impossible rooms, memories,
mirrors and emotions. Character classes and independent dream circles coexist with
distinct existence forms, symbols and memory fragments. Optional server-authored
encounter rules, lucidity, reality stability and dream layers alter tactical
choices without changing the controls or inventing mechanics through an LLM.
Recurring encounters, a constrained composer and a Dream Journal extend the
existing systems. All dream concepts are fictional game mechanics, not claims
about actual dreams or psychological health.

Visual identity emphasizes anatomy over human portrait conventions. Cinematic
Surrealism is a module default, not a change to an existing global style override.
The shared portrait pool offers Compact and Detailed modes and never automatically
erases previously generated images.

### Dead Man’s Frontier: Beyond the Last Horizon

<img src="modules/dead-mans-frontier/assets/preview.svg" alt="Dead Man’s Frontier module artwork" width="640">

Enter the fictional Hollow Territories: 12 supernatural species with 72 subtypes and 144 selectable visual forms, 12 independent allegiances, 26 professions and 550 authored abilities. Explore 10 chapters/50 missions, 20 bosses, 10 raids, 40 tower floors, 12 expedition routes, 10 regions and 20 regional events. Tactical one-on-one duels run real combat phases; Resolve and Dread, eight temporal states, six reversible three-level pacts, seven cursed relics with signed modifiers and five independent reputation axes are opt-in reusable systems. Regional discoveries, wanted notices and the Book of the Unnatural preserve a record of the world.

### Installation-wide image management

Open **Global image management** on the login screen, no profile or key is required by default, and configure the local ComfyUI endpoint and assets. Choose all worlds or any subset and world covers, opponents, backgrounds and/or icons. Missing-only is the default; replacing existing shared art requires explicit confirmation. World previews display generated art when available, otherwise the shipped SVG. Choose Compact or Detailed reusable portrait pools per world. The inventory previews existing, missing and required targets; no need to batch-generate every asset. Jobs persist, support pause/resume/cancel and retry, and report actual completion and estimated remaining time. No account creation is necessary. Optional protection: set `WB_ART_REQUIRE_OPERATOR_KEY=true` and a strong `WB_ART_OPERATOR_KEY` in the host .env, then recreate the service. In default open mode, anyone who can reach the application can manage shared art; use a trusted local network. Personal character, item and profile images are not affected.

See [global image management](docs/GLOBAL-IMAGE-MANAGEMENT.de.md) and [duels and temporal combat](docs/DUELS-TEMPORAL-COMBAT.md).

### Microcosmos: Invisible Frontiers

Explore an original, fictional microscopic world with 16 biological-inspired groups and 256 authored forms. Build teams with distinct morphologies, secondary resource budgets, bounded temporary support units, class-specific abilities and natural adaptation slots. Discover forms in a persistent microscopic compendium, invest earned training points in branching evolution, nurture compatible symbioses through shared battles and develop persistent colonies. Seven evolution paths and six colony specializations are opt-in reusable engine definitions. Each world retains its own names, colors, lore and shared artwork; one default and eight additional microscopic art styles are available with local ComfyUI. No real pathogen, medical, cultivation or experimental simulation is included.

See [Microcosmos visuals](docs/MICROCOSMOS-VISUALS.md) and [development and collections](docs/DEVELOPMENT_COLLECTION.de.md).

### Underworld Dynasty

<img src="modules/underworld-dynasty/assets/preview.svg" alt="Underworld Dynasty module artwork" width="640">

The original setting that started the Worldbound project. Recruit specialists from eight factions, build a crew with complementary roles, and navigate an urban-noir campaign through criminal organizations, backstreets and dangerous contracts.

- 12 classes and 200 abilities
- 8 factions
- 7 campaign chapters with 23 missions
- The original progression, recruitment and equipment experience

### Modern Horror

<img src="modules/modern-horror/assets/preview.svg" alt="Modern Horror module artwork" width="640">

Explore Vesperbridge and the strange world behind the veil. Bring together characters from different supernatural groupings, species and subtypes as you face paranormal threats.

- 12 classes, 200 abilities and 8 groupings
- 9 campaign chapters with 27 missions
- 9 bosses and 6 raids
- Horror-specific enemies, abilities, lore, visual identity and encounter rules

### Arena of Empires

<img src="modules/arena-of-empires/assets/preview.svg" alt="Arena of Empires module artwork" width="640">

Assemble champions from twelve ancient nations, with culturally appropriate name pools, distinct equipment rules and a bronze-and-sandstone aesthetic. A historical-inspired setting, not a historically exact simulation.

- 14 classes, 244 abilities and 12 nations
- 9 campaign chapters with 27 missions
- 9 bosses and 6 raids
- Fame, branching talent graphs and variable equipment slots

### Arcane Realms

<img src="modules/arcane-realms/assets/preview.svg" alt="Arcane Realms module artwork" width="640">

Enter Eldervale, a high-fantasy world built around magical cultures, distinct ancestries, elaborate talent builds, summons and powerful enchanted equipment.

- 16 peoples and 20 classes
- 350 abilities, 42 status effects and 14 damage types
- 12 campaign chapters with 36 missions
- 12 dungeon bosses, 7 raids and 40 tower floors
- Secondary magical resources, summons, crafting, socketing and enchantments

### Legends of Olympus

<img src="modules/legends-of-olympus/assets/preview.svg" alt="Legends of Olympus module artwork" width="640">

The fifth world, introduced in version 1.3.0. Recruit mortal and mythic champions, explore the Aegean and the underworld, and seek the favor of divine patrons in an original adventure inspired by Greek mythology.

- 16 ancestries, 18 classes and 338 active/passive abilities
- 16 divine patrons with persistent Divine Favor progression
- 45 status effects, 12 damage types, 6 combat resources and 14 summons
- 34 talent trees
- 7 campaign chapters, 35 missions and 133 named enemies
- 12 dungeon bosses, 7 raids, 40 tower floors and 7 expeditions
- 12 equipment slots, 78 gear base types, 70 catalog items, 57 equipment sets, 38 materials and 54 recipes

The patron system is an optional engine mechanic. Future modules can use the same structure for gods, mentors, guilds, orders or other forms of long-term affinity, without introducing Greek-specific rules into the engine itself.

See the [Olympus module guide](modules/legends-of-olympus/README.md) and [patron system documentation](docs/PATRONS.md).

### Galactic Dominion

<img src="modules/galactic-dominion/assets/preview.svg" alt="Galactic Dominion module artwork" width="640">

An original space-opera setting set among frontier colonies, megacorporations, independent star systems, ancient technologies and extraterrestrial civilizations. Species and political affiliation are separate, allowing diverse teams to serve a common Galactic Power. A technological take on Worldbound’s tactical **character** combat, not a spaceship combat simulator.

- 16 species, 48 subspecies, 96 forms and 12 independent Galactic Powers
- 20 classes, 388 active/passive abilities, 46 statuses, 12 damage types and eight combat resources
- 8 chapters, 40 missions and 158 authored enemy encounters
- 15 bosses, 8 raids, 40 tower floors and 7 expeditions
- 36 talent trees, 100 gear bases, 80 catalog items, 73 gear sets, 38 materials and 54 recipes

The module uses eight resource concepts including ammunition, heat capacity, reactor power, tactical focus and psionic charge; shields, abstract fictional system interference, drones and cybernetic equipment are expressed through the engine’s existing declarative mechanics. Alien and artificial characters have deterministic, culturally consistent local naming and species-specific visual definitions.

See the [Galactic Dominion guide](modules/galactic-dominion/README.md) and [mechanical design notes](docs/GALACTIC-GAMEPLAY.md).

### Tides of Fortune

<img src="modules/tides-of-fortune/assets/preview.svg" alt="Tides of Fortune module artwork" width="640">

An original maritime adventure inspired by the Golden Age of Sail, with independent crews, free ports, privateers, rival colonial powers, storm-torn islands and supernatural legends. Origin, species and political allegiance are independent; local deterministic names and epithets preserve the identity of each person.

- 12 maritime powers, four playable species, and culture-sensitive local name pools
- 18 classes, 376 distinct abilities, eight interconnected campaign chapters and 40 missions
- Own ships, loadouts, specialized crew assignments, vehicle progress and extended expeditions
- The existing character-combat engine, with ship progression affecting voyages rather than introducing a separate naval combat simulation
- Maritime visual identity, English and German localization, and anatomy-specific prompts for the drowned and sea wraiths

See the [Tides of Fortune guide](modules/tides-of-fortune/README.md).

### Ascendant: Age of Superhumans

<img src="modules/ascendant/assets/preview.svg" alt="Ascendant module artwork" width="640">

An original superhuman setting: protect cities, challenge extraordinary opponents, uncover the source of each character's powers and develop an individual identity. Independent origin, alignment and organization memberships coexist with biological species. Character names and aliases are assigned from local data, while optional local AI expands biographies and costume artwork.

- Distinct power classes, typed damage and status interactions
- Power Awakening through the shared talent graph
- Persistent nemeses, changing rivalries and multi-stage urban crises
- Cosmetic portrait variants with independently selectable style and costume

See the [Ascendant guide](modules/ascendant/README.md).

### Ashes of Humanity

<img src="modules/ashes-of-humanity/assets/preview.svg" alt="Ashes of Humanity module artwork" width="640">

Build a future from the remains of a fallen civilization. Survivors, independent political communities, altered biological lineages and synthetic beings coexist in a grounded world of ruined cities, overgrown forests, research facilities and weathered settlements. Twelve political factions pursue competing visions of rebuilding rather than a simplistic division into heroes and monsters. It includes 20 classes, 380 abilities, 8 chapters and 40 missions, 15 bosses, 8 raids, 10 settlement crises and 12 expedition routes.

- Independent lineages, backgrounds, affiliations and class compatibility
- Environmental conditions revealed before encounters, with bounded symmetric effects and countermeasures
- Optional settlement with buildings, resource production, character duties and shared building artwork
- Vehicles, convoy and salvage expeditions, mutations expressed through traits and existing awakening/talent mechanics
- Campaign, endgame, persistent rivals and settlement emergencies, with local FLUX and LLM integration

See the [Ashes of Humanity guide](modules/ashes-of-humanity/README.md).

### Wild Dominion

<img src="modules/wild-dominion/assets/preview.svg" alt="Wild Dominion module artwork" width="640">

Discover fictional individual animals inspired by real species, subspecies and domestic breeds. Anatomy, size, movement, preferred habitats and natural adaptation slots are declared by module data. Wildlife portraits and biographies receive species-first anatomical facts before the selected art style. Combat is abstract and non-graphic; unconscious animals are not depicted as killed. The optional bestiary tracks discoveries, specimen counts, highest rank and level, and the known skills of a species.

- 16 animal groups, 20 distinct combat classes, at least 250 authentic real-world variants, and 40 missions.
- Progression and Sandbox, six rarity ranks independent of species and size.
- Natural adaptations, instinct talent trees and traits; no clothing, conventional weapons, magic or human characters.
- Habitat effects, movement interactions and bounded physical-size modifiers; no permanent immunity through movement.
- Wildlife photography default, with existing style and LoRA profiles, shared world art, individual recruit art and local LLM biographies.

See [Wild Dominion](modules/wild-dominion/README.md), [modular anatomy](docs/ANATOMY.de.md) and [the balance report](docs/WILD-DOMINION-BALANCE.de.md).

## Optional settlements and environmental conditions (1.7)

The 1.7 engine adds opt-in, data-driven settlement and encounter conditions. Each module can define its own facilities, prerequisites, production and assignments using the existing materials wallet. Server-controlled production is capped; claiming it updates the stored production state atomically. No hunger, inactivity punishment or forced permanent mutations. Assigned characters cannot simultaneously be sent on expeditions, auto-farms or active battles. Conditions appear before battle and affect both teams. Previous modules do not opt into these new systems automatically. See [settlement management](docs/SETTLEMENT.md), [environmental hazards](docs/ENVIRONMENT-HAZARDS.md) and [building artwork](docs/SETTLEMENT-ART.de.md) for the module configuration and runtime behavior.

## Individualization and expedition vehicles (1.5)

- New recruits can possess positive, negative or mixed personal traits, with controlled probabilities, compatibility rules, mutually exclusive traits and bounded bonuses. Modules can add their own traits or disable the feature.
- Attribute-specific potential grades F–SS are seeded and retained through level-ups and promotion. Level, class, rank, lineage, equipment and talents still matter. Existing characters are not rerolled or changed on update. Individualization of an older character requires an explicit one-time action.
- Expeditions can optionally use customizable vehicles or vessels, with their own equipment, levels and crew assignments. Existing non-vehicle expeditions continue to work. A profile cannot use the same recruit on conflicting active duties.
- Before generating many assets, preview selected representative portraits, scenes, equipment and icons, inspect their prompts and seeds, then explicitly confirm continuation. The existing direct batch generation remains available. Compatible approved shared previews can be reused instead of rendering them again.

## Getting Started

### Requirements

| Requirement | Game only | Local AI |
| --- | --- | --- |
| Host OS | Linux or Windows with Linux containers | Linux or Windows with Linux containers |
| Docker and Compose v2 | Required | Required for managed deployment |
| Python 3.10+ on host | Only for installer scripts | Required for installer scripts |
| NVIDIA GPU | Not required | Recommended for live generation; required by the managed GPU deployment |
| Internet access | Initial build/dependency download | Initial model and dependency downloads |
| AI model files | Not required in Mock mode | Required for selected workflows |

For Windows, use Docker Desktop with WSL2 and Linux containers. For the managed GPU deployment, configure a compatible NVIDIA driver and Docker's GPU support before launching the installer. On Linux, NVIDIA Container Toolkit must already be configured.

### Option 1: Standard Docker installation

Download or clone the repository contents, then open a terminal in the project root (the directory containing `docker-compose.yml`).

**Linux**

```bash
cp .env.example .env
docker compose up -d --build
```

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
docker compose up -d --build
```

> **Linux archive permission repair:** If you extracted the original 1.21.0 ZIP and the container starts but the browser reports `ERR_CONNECTION_REFUSED`, the ZIP may have assigned owner-only permissions to source files. From the project root, run `chmod -R a+rX backend migrations scripts modules workflows`, then `chmod a+r alembic.ini` and `docker compose up -d --build --force-recreate`. The corrected archives use ordinary readable source file permissions. No volume removal is necessary.

Open the application at:

**[http://localhost:61984](http://localhost:61984)**

1. Select the world you wish to play.
2. Register a local account with a username and password.
3. Choose Progression or Sandbox mode.
4. Open Settings and configure Mock or Live ComfyUI generation.
5. Recruit your first characters and assemble a team.

Each account belongs to a single world. To try another world, create a separate account for it. Profiles and their progression are stored independently.

The initial Docker build downloads base images and dependencies. Once installed, the game can operate offline. Live AI generation also stays local when all required models and dependencies are available.

### Option 2: Automated installer

Worldbound includes deployment utilities for both Linux and Windows. The installer supports four modes:

| Mode | Description |
| --- | --- |
| `mock` | Engine and deterministic mock generation; no models or GPU required. |
| `external` | Engine connected to a separately installed ComfyUI instance. |
| `existing` | Engine and managed ComfyUI container using an existing model directory. |
| `complete` | Engine, managed ComfyUI and the selected downloadable model set. |

Review the proposed download sizes, model sources, licenses and hardware profile before downloading anything.

**Linux**

```bash
# Preview a complete installation before making changes.
bash install.sh --mode complete --hardware enthusiast --plan

# Install with local AI for a suitable 24 GB GPU.
bash install.sh --mode complete --hardware enthusiast

# Alternatively, connect to an existing ComfyUI server.
bash install.sh --mode external --external-url http://host.docker.internal:8188

# Or use existing model files with managed ComfyUI.
bash install.sh --mode existing --hardware enthusiast --models-dir /path/to/ComfyUI/models

# Alternatively, install without AI models.
bash install.sh --mode mock
```

**Windows PowerShell**

```powershell
.\install.ps1 --mode complete --hardware enthusiast --plan
.\install.ps1 --mode complete --hardware enthusiast
# Alternatively:
.\install.ps1 --mode mock
```

The Python entry point `deployment/manage.py` is available if script execution is restricted; there is no need to change Windows execution policy just for this project.

The installer creates the selected Docker configuration, checks prerequisites, verifies model downloads against the recorded file size and SHA-256 checksum, and runs an integration test. It does not silently install drivers, elevate privileges, change the firewall or expose ComfyUI to the internet.

See the [full deployment guide](docs/DEPLOYMENT.en.md) for all modes, hardware profiles, model variants, troubleshooting and recovery commands.

> [!NOTE]
> The managed CUDA Docker installation and Windows script execution still require verification on real target hardware. The released installation scripts and integration paths were tested with a separate mock backend; no real GPU inference was run in the development environment.

### Configuration

The most relevant options in `.env` are:

| Variable | Default | Description |
| --- | --- | --- |
| `UD_PORT` | `61984` | Host port for the game. |
| `UD_BIND` | `127.0.0.1` | Bind address; loopback by default. |
| `UD_SETUP_KEY` | Empty | Optional setup key. |
| `UD_ALLOW_REGISTRATION` | `true` | Allow account registration. |
| `UD_SECURE_COOKIE` | `false` | Enable secure cookies when using HTTPS. |
| `UD_ALLOW_CUSTOM_COMFY_HOSTS` | `true` | Permit custom ComfyUI host configurations. |

The default setup is designed for local or trusted private use. Do not expose the database, ComfyUI, or the game directly to an untrusted public network. If you choose a different bind address, review your firewall, access controls, registration settings and HTTPS configuration. The optional GPU service is separate from the game service.

## Local AI with ComfyUI

Worldbound does not depend on a hosted LLM API or a separate llama.cpp server. Image and text generation are performed through ComfyUI workflows. The browser communicates with the game engine; the engine manages generation jobs and receives their outputs from ComfyUI.

### Connect an existing ComfyUI installation

If ComfyUI runs on the same host as Docker, the engine can ordinarily reach it at:

```text
http://host.docker.internal:8188
```

On Linux, start ComfyUI with a listen address accessible to the Docker host gateway, and restrict access to your trusted local network. The game's Compose file includes the host-gateway mapping. Do not expose the ComfyUI endpoint publicly.

For the optional bundled text node, copy the folder `comfy_custom_nodes/underworld_text` into your ComfyUI `custom_nodes/` directory, install its documented dependencies in the **ComfyUI Python environment**, and restart ComfyUI. The managed installation handles this configuration.

In Settings, set generation to Live, choose compatible workflows and local model files, test the connection, and generate a sample image and biography before starting a large batch.

### Image generation

Built-in FLUX workflow profiles include:

- GGUF diffusion models with separate text encoders and VAE.
- FP8 all-in-one checkpoints.
- FP8 split diffusion workflows with separate encoders.
- Custom mapped API graphs and existing compatible LoRA workflow profiles.

FLUX GGUF diffusion files belong under `ComfyUI/models/unet/`; text encoders and VAEs use the corresponding model directories. Exact model files and supported loaders depend on the selected workflow.

The image laboratory exposes model selection, sampler, scheduler, step count, CFG, FLUX guidance where supported, denoise, image dimensions, seed handling, format and other mapped workflow parameters.

The **LoRA Manager** supports ordered LoRA chains, model and CLIP strength, trigger words, presets and optional scopes for specific worlds, styles or asset categories. Compatibility depends on the selected model, loader and installed custom nodes; always test a LoRA chain before generating an entire asset library.

### Art Direction

Customize how the same world is rendered without changing its gameplay or narrative identity.

- **22 built-in art styles**, including photographic, painted, graphic novel, anime, pixel art and historical-inspired media.
- Custom style profiles with editing, duplication, favorites and import/export.
- Defaults for each world, with account, asset category and job-level overrides.
- Separate module content prompts and visual style instructions.
- Prompt previews and test generations before submitting large queues.
- Non-destructive style switching and a persistent batch regeneration plan.
- Image history that allows previous variants to be selected again.

Worldbound maintains centered-object prompt instructions for suitable icons and items, although the actual composition is determined by the image model. JPEG compression is available to keep storage use low; PNG and WebP are supported for suitable use cases.

Changing the selected style does not immediately overwrite existing images. Regeneration produces new variants, activating them only after a successful result. Existing manual uploads are skipped by the master regeneration plan. You can pause, resume or cancel waiting work; an active request may finish.

### Local text generation

The optional Transformers-based ComfyUI node supports compatible GGUF models and native local Safetensors model directories. The latter can avoid the GGUF weight-dequantization step.

The LLM configuration includes prompt templates, presets, generation settings, context length, maximum tokens, temperature, sampling controls, structured output validation and bounded retry options. The text laboratory provides a way to test prompts and inspect model responses without recruiting a character.

Character names are selected by the engine from curated, module-specific name pools. The local LLM receives the assigned identity and game facts and expands them into narrative content.

### Workflow and GPU considerations

- Model weights are not included in the repository or release archives.
- The installer offers several hardware profiles, including 8, 12, 16, 24 and 32+ GB VRAM starting points. These are recommendations, not guaranteed compatibility or performance.
- Transformers may dequantize GGUF text model weights to FP16/BF16; a smaller GGUF file does not necessarily mean lower inference VRAM.
- Image and text jobs are serialized by the engine to avoid uncontrolled GPU concurrency.
- Workflows must reference installed, compatible model files and nodes. Edit API workflows in `workflows/`, then update the corresponding logical mappings where necessary.
- Keep older images and backups before extensive style experiments. Generated variants require additional storage.

**Further reading:** [Deployment](docs/DEPLOYMENT.en.md) · [Art Direction](docs/ART-DIRECTION.md) · [FLUX and LoRA](docs/FLUX-LORA.md) · [Local LLM](docs/LLM-SETTINGS.md)

## Architecture

Worldbound uses a conventional web application architecture rather than a 3D game engine. The frontend renders the UI, character visuals and combat effects; the server controls game rules and persistent state.

```mermaid
flowchart TD
    Player["Browser / Player"] --> UI["React + TypeScript frontend"]
    UI --> API["FastAPI game backend"]
    API --> DB[("SQLite: accounts, characters, battles, inventory")]
    API --> Modules["Declarative world modules"]
    API --> Queue["Persistent generation worker"]
    Queue --> Comfy["Local ComfyUI or Mock"]
    Comfy --> Queue
    Queue --> Private["Account-specific media"]
    Queue --> Shared["Shared module artwork"]
```

### Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Lucide, Recharts |
| Backend | Python 3.12 in the game container, FastAPI, Uvicorn, Pydantic |
| Persistence | SQLite, SQLAlchemy, Alembic migrations |
| Authentication | Local accounts with Argon2-based password hashing |
| Asset processing | Pillow, local file storage, image encoding and thumbnails |
| AI integration | ComfyUI API workflows, optional local Transformers custom node |
| Distribution | Docker Compose, optional Linux and Windows deployment scripts |

### Repository layout

```text
worldbound-rpg-engine/
├── backend/                  # API, combat, progression, modules and queues
├── frontend/                 # React / TypeScript web application
├── modules/                  # Seven installed world modules
├── module-template/          # Example module for new worlds
├── workflows/                # ComfyUI API/editor graphs and mappings
├── comfy_custom_nodes/       # Optional local text generation node
├── deployment/               # Installer, GPU image and model catalog
├── migrations/               # Database migrations
├── scripts/                  # Validation and development utilities
├── tests/                    # Automated and integration tests
├── docs/                     # Documentation, schemas and test reports
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── README.md
```

World modules are validated when the engine starts. Changes to a module's theme, classes, abilities, names, lore and other supported definitions do not require new Python or JavaScript code. The module format is declarative; it does not execute arbitrary plugin code provided by a module.

## Create Your Own World

One of Worldbound's central design goals is to allow radically different settings without maintaining separate codebases.

The included [Lantern Frontier template](module-template/lantern-frontier/) demonstrates the module structure. It is an example, not a complete campaign. Start by copying the template into a new directory within `modules/`.

A module can define:

| Category | Examples |
| --- | --- |
| Metadata and theme | Module ID, title, version, cover, colors, theme and localization |
| Characters | Classes, factions, ancestries, appearance and culturally appropriate names |
| Mechanics | Attributes, rarity, individualization, damage types, statuses, abilities, talent graphs, resources, summons and patron affinities |
| Progression | Level rules, tokens, drop tables, character eligibility and team synergies |
| Equipment | Slots, item bases, sets, crafting, materials, sockets and enchantments |
| Encounters | Campaigns, opponents, bosses, raids, tower floors, expeditions and optional vehicles |
| Generation | World-specific text/image prompts, style defaults and workflow settings |

The manifest references supported JSON content, local assets, name lists and prompts. Keep identifiers stable: changing an existing class, ability, equipment or mission ID can break compatibility with older saves.

Validate installed modules using the project's Python environment:

```bash
PYTHONPATH=backend python scripts/validate_modules.py
```

After adding a valid module folder, restart the game service:

```bash
docker compose restart game
```

A new world does not require rebuilding the application image when it uses already-supported declarative mechanics. New executable mechanics, unsupported effect types, or arbitrary new rule systems require engine development.

Read the [modding guide](docs/MODDING.de.md), [module template documentation](module-template/README.de.md), and [JSON schemas](docs/schemas/) for implementation details.

## Data, Privacy and Backups

Worldbound stores accounts, characters, progression, inventory and player configuration locally. Shared and private artwork use different storage locations:

| Location | Contents |
| --- | --- |
| Docker volume `underworld-data` | Persistent database, accounts, private media, saves and profile settings |
| `modules/<module-id>/assets/generated/` | Shared generated module artwork, such as reusable icons, opponents and backgrounds |
| `modules/` | World definitions, authored assets, custom modules and shared media |
| `workflows/` | ComfyUI workflow definitions and logical input mappings |
| `.env` | Local deployment configuration |
| Configured ComfyUI model directory | AI model weights, downloaded separately |

Private character portraits, individual equipment images, profile avatars and user uploads remain account-specific. Reusable world images can be shared across accounts in the same module. Variant selection and visual preferences remain profile-specific.

Portable profile exports can transfer supported player data between compatible installations. They do not replace a full instance backup of the database, modules, workflows and shared artwork.

### Updating from Worldbound 1.20.x

1. Stop the game service and back up your existing database/volume, module folders, workflows and `.env`.
2. Apply the 1.21.0 update files to the existing project directory, reviewing any personally modified module or workflow definitions.
3. If pinned in your local `.env`, change `WB_ENGINE_VERSION` to `1.21.0`. Start the new engine using `docker compose up -d --build`.
4. Verify your existing accounts, rosters and game progress before generating new assets.

The database migration creates a consistent SQLite backup before the new database revision. Existing world IDs, accounts and settings are preserved by the normal upgrade path.

> [!WARNING]
> Do not run `docker compose down -v` as part of a routine update. The `-v` flag removes named volumes and can permanently delete saved game data. For rollback, restore the previous application version **and** the corresponding pre-update backup together.

See [Migration and backups](docs/MIGRATION.de.md) and the [1.21 update guide](docs/UPDATE-1.21.de.md).

## Portrait diagnostics and generation timing (1.4)

- Species, subspecies, manifestation and visible anatomical details are composed before rendering style; hair, skin and other random features incompatible with the anatomy are suppressed. Framing can include wings, entire heads or full bodies when needed.
- The FLUX lab lets you choose a species, form or existing character, compare legacy and updated prompts using the same fixed seed, inspect all prompt segments and mapped workflow inputs, and export a redacted API workflow.
- Regenerate one portrait, a selection, a species/faction group or an entire roster; reusable opponent and boss portraits have targeted generation. Keep the known original seed or select a new one. Old images remain active until a successful replacement; character identity, equipment and progression are not recreated.
- Queue timing is measured in the server and persists across browser closures and interrupted runs. Image and LLM stages are separate. Comparable successful measurements include category, configuration and server. Estimates remain unknown until there are enough matching samples.
- Existing images are not automatically regenerated by upgrading.

Read [portrait composition and troubleshooting](docs/PORTRAIT-PROMPTS.md) and [generation ETA](docs/GENERATION-ETA.md). Prompt tests verify the text and workflow passed to ComfyUI, not the anatomy produced by a real generative model.

## Development and Testing

Install development dependencies and use an isolated temporary database rather than your production save.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest

export UD_DATA="$(mktemp -d)"
export PYTHONPATH=backend
python scripts/validate_modules.py
pytest -q tests
```

Build the frontend:

```bash
cd frontend
npm ci
npm run build
```

The 1.12.0 audit completed **10,000 actual regular battles with 1,101,241 ability activations**, plus 300 dedicated operation encounters and fourteen direct objective-mechanic probes. All thirteen previous-world upgrade/portable round trips passed. See [the 1.12 balance data](docs/midnight-society-balance.json) for the mirrored role, rank and scenario strata and documented remaining balance differences.

The 1.11.0 balance audit completed 10,000 actual regular battles with 854,970 ability activations, plus 300 dedicated rule/layer stress battles and 32 authored boss fights. The resulting statistics expose class and matchup differences rather than claiming perfect balance. The release also contains dedicated migration, HTTP and Chromium integration tests. See [the 1.11.0 test report](docs/WORLDBOUND-1.11-TESTS.de.md) for the earlier Dreaming audit, and [the 1.12.0 test report](docs/WORLDBOUND-1.12-TESTS.de.md) for the Midnight release results.

### Release validation

See the dedicated release test report for the regression matrix, migration
checks against the shipped 1.13.0 archive covering all fifteen prior worlds, HTTP flows, browser tests, and the
limits of mocked ComfyUI generation.

The test report distinguishes engine functionality from genuine CUDA inference. Real GPU compatibility, actual image output quality, model combinations and the managed Windows installation remain target-machine validation tasks.

## Documentation

- [Embers of Resistance module](modules/embers_of_resistance/README.md)
- [1.17 update guide (German)](docs/UPDATE-1.17.de.md)
- [1.17 verification report (German)](docs/WORLDBOUND-1.17-TESTS.de.md)
- [1.16 update guide (German)](docs/UPDATE-1.16.de.md)
- [1.16 verification report (German)](docs/WORLDBOUND-1.16-TESTS.de.md)
- [Discovery museum (German)](docs/DISCOVERY-MUSEUM.de.md)
- [Great Expedition art direction (German)](docs/GREAT-EXPEDITION-ART.de.md)
- [Expedition journeys](docs/EXPEDITION-JOURNEYS.de.md)
- [Expedition identities](docs/EXPEDITION-IDENTITIES.md)
- [1.15 update guide (German)](docs/UPDATE-1.15.de.md)
- [1.15 verification report (German)](docs/WORLDBOUND-1.15-TESTS.de.md)
- [The Grand Debate module](modules/the-grand-debate/README.md)
- [1.14 upgrade guide (German)](docs/UPDATE-1.14.de.md)
- [1.14 verification report (German)](docs/WORLDBOUND-1.14-TESTS.de.md)
- [Optional debate rules (German)](docs/DEBATE-RULES.de.md)
- [Intellectual identities](docs/INTELLECTUAL-IDENTITIES.md)
- [Scholarly academy and historical reference (German)](docs/SCHOLARLY-ACADEMY.de.md)
- [Grand Debate art direction (German)](docs/GRAND-DEBATE-ART.de.md)
- [Celestial Bureaucracy module](modules/celestial-bureaucracy/README.md)
- [1.13 upgrade guide (German)](docs/UPDATE-1.13.de.md)
- [1.13 verification report (German)](docs/WORLDBOUND-1.13-TESTS.de.md)
- [Career identities](docs/CAREER-IDENTITIES.md)
- [Optional application processes (German)](docs/PROCESS-RULES.de.md)
- [Department bureau (German)](docs/DEPARTMENT-BUREAU.de.md)
- [Celestial artwork and asset plans (German)](docs/CELESTIAL-ART.de.md)
- [Midnight Society module](modules/midnight-society/README.md)
- [Midnight Society art direction (German)](docs/MIDNIGHT-ART.de.md)
- [Agent identity module authoring](docs/AGENT-IDENTITIES.md)
- [Operation combat rules (German)](docs/OPERATION-RULES.de.md)
- [Operation paths and contact networks (German)](docs/OPERATIONS-NETWORK.de.md)
- [1.12 update guide (German)](docs/UPDATE-1.12.de.md)

- [1.11 update guide (German)](docs/UPDATE-1.11.de.md)
- [Optional encounter rules (German)](docs/ENCOUNTER-RULES.de.md)
- [Narrative identity and resonance](docs/NARRATIVE-IDENTITY.md)
- [Scenario paths, composer and private journal (German)](docs/SCENARIO-PATHS.de.md)
- [The Dreaming module](modules/the-dreaming/README.md)
- [The Dreaming art direction (German)](docs/DREAMING-ART.de.md)

| Guide | Description |
| --- | --- |
| [Installation (EN)](docs/INSTALLATION.en.md) / [DE](docs/INSTALLATION.de.md) | Standard local deployment |
| [Deployment (EN)](docs/DEPLOYMENT.en.md) / [DE](docs/DEPLOYMENT.de.md) | Automated installer, hardware profiles, models and diagnostics |
| [Species-aware portrait composition](docs/PORTRAIT-PROMPTS.md) | Visual definitions, prompt diagnostics and regeneration |
| [Generation ETA](docs/GENERATION-ETA.md) | Measurement, grouping and estimation |
| [Galactic Dominion mechanics](docs/GALACTIC-GAMEPLAY.md) | Species, government affiliation, damage types, statuses and resources |
| [Traits and potential (DE)](docs/INDIVIDUALIZATION.de.md) | Individual growth, caps, rules and profile choices |
| [Expedition vehicles (DE)](docs/EXPEDITION-VEHICLES.de.md) | Crew, vehicle upgrades, voyages, route requirements |
| [Asset previews (DE)](docs/ASSET_PREVIEWS.de.md) | Confirmed review, variants, reuse and measured ETA |
| [Update 1.7 (DE)](docs/UPDATE-1.7.de.md) | Safe overlay update from 1.6.x |
| [Settlement management](docs/SETTLEMENT.md) | Optional base, roles, production and restore |
| [Environmental hazards](docs/ENVIRONMENT-HAZARDS.md) | Symmetric battle conditions and counterplay |
| [Building art (DE)](docs/SETTLEMENT-ART.de.md) | Shared module art and previews |
| [Extended combat](docs/COMBAT-COMBINATIONS.md) | Status interactions, copy and extra-action rules |
| [Nemesis and crises](docs/NEMESIS-CRISES.md) | Persistent rivalries, repeatable multi-stage events |
| [Identity and costumes (DE)](docs/IDENTITY_COSTUMES.de.md) | Civilian identity and portrait variants |
| [Awakening and chronicle (DE)](docs/AWAKENING-CHRONICLE.de.md) | Optional development paths and event history |
| [Update 1.4 (DE)](docs/UPDATE-1.4.de.md) | Previous overlay update from 1.3.x |
| [Art Direction (EN)](docs/ART-DIRECTION.md) / [DE](docs/ART-DIRECTION.de.md) | Styles, image variants and batch regeneration |
| [FLUX and LoRA](docs/FLUX-LORA.md) | Image workflows, configuration and presets |
| [Local LLM (EN)](docs/LLM-SETTINGS.md) / [DE](docs/LLM-SETTINGS.de.md) | Text inference, prompts, validation and retry behavior |
| [Update 1.16 (DE)](docs/UPDATE-1.16.de.md) | Safe overlay from 1.15.x; optional discovery and research |
| [Update 1.15 (DE)](docs/UPDATE-1.15.de.md) | Safe overlay from 1.14.x; continuous asset generation |
| [Update 1.14 (DE)](docs/UPDATE-1.14.de.md) | Safe overlay from 1.13.x; previous hotfixes included |
| [Update 1.13 (DE)](docs/UPDATE-1.13.de.md) | Safe overlay from 1.12.x; previous hotfixes included |
| [Update 1.12 (DE)](docs/UPDATE-1.12.de.md) | Previous overlay from 1.11.x |
| [Portrait pools (DE)](docs/PORTRAIT-POOL.de.md) | Compact/Detailed image reuse |
| [Modding (DE)](docs/MODDING.de.md) | Authoring and validating game worlds |
| [Equipment and crafting (DE)](docs/CRAFTING.de.md) | Crafting, sockets and enchantments |
| [Resources and summons](docs/combat-resources-summons.md) | Optional combat mechanics |
| [Talent graphs](docs/talent-graphs.md) | Talent prerequisites and effect definitions |
| [Patrons](docs/PATRONS.md) | Generic long-term character affinities |
| [Engine architecture (DE)](docs/WORLDBOUND-ARCHITECTURE.de.md) | Data flow and module isolation |
| [Migration (DE)](docs/MIGRATION.de.md) | Save compatibility and backup guidance |
| [Test report (DE)](docs/WORLDBOUND-1.19-TESTS.de.md) | Release verification and known limitations |
| [Changelog](CHANGELOG.md) | Version history |
| [Third-party components](docs/THIRD-PARTY.md) | Dependency and model licensing notes |

## Project Status

**Current release: 1.21.0 — Fluid Experience**

The project began with a single urban-noir collectible RPG and now includes a common engine for twenty-one distinct settings. Version 1.21.0 focuses on large collections, usability and diagnosis. Version 1.20.0 introduced Custom Game rules and a substantial revision of the local AI prompt pipeline across the existing 21 worlds. Version 1.19.0 introduced Neon Divide, reversible cyberware and data-driven recruitment odds across all 21 worlds. Version 1.18.0 introduced Carnival of Shadows and an installation/profile rule manager for Art Direction. Version 1.17.0 introduced Last Broadcast, an original fictional analog television universe. Version 1.16.0 introduced Great Expedition, a fictional interwar adventure with research, branching journeys and discovery collections. Version 1.15.0 introduces Embers of Resistance, a historically inspired fictional European resistance network in 1939–1945. Version 1.14.0 introduces peaceful, structured philosophical encounters in The Grand Debate. Version 1.13.0 introduced Celestial Bureaucracy, an original supernatural satire with bounded administrative processes and career development. Version 1.12.0 introduced Midnight Society, an original alternate-world retro thriller where information, team support and preparation matter. Version 1.11.0 introduced The Dreaming and optional bounded encounter rules. Version 1.10.0 added Dead Man’s Frontier and installation-wide generation, including generated world previews. Version 1.9.0 introduced Microcosmos, a fictional microform RPG with optional secondary-resource capacities and regeneration, temporary supporting units, branching evolution, participation-based symbiosis, persistent colonies and a microscopic compendium. The setting is an abstract game, not a medical or biological simulator. Wild Dominion and its optional taxonomy, modular anatomy, movement, habitat and persistent species compendium remain supported. Settlements and environmental conditions from 1.7 remain supported. Previous identity, awakening, nemesis, crises, traits, growth potential, expedition vehicles, shared asset previews and local deployment remain supported.

Worldbound is under active development. Balance, generated output quality and compatibility with new models or custom nodes can vary. The focus is on local ownership, thematic variety, modding, meaningful character progression and compatibility across updates.

## Contributing

Feedback, reproducible bug reports, balance observations, documentation improvements and ideas for new worlds are welcome.

When reporting a problem, include the engine/module version, your deployment mode, steps to reproduce it, and relevant error messages. If the problem concerns AI generation, also include the workflow profile and relevant model and node versions.

Please do not publish account credentials, private saves, environment secrets or personal generation prompts. See [CONTRIBUTING.md](CONTRIBUTING.md) for development and validation guidelines.

## License and Third-Party Content

The project owner has not yet selected a public license for Worldbound's original code and authored content. Until a license is provided, do not assume public repository access grants permission to redistribute, modify or sublicense that content.

Third-party libraries, tools, ComfyUI nodes, model weights and LoRAs retain their own licenses. Model weights are not redistributed with Worldbound. Review the applicable licenses and original model cards before downloading or redistributing any third-party model or asset.

See [Third-party components and licenses](docs/THIRD-PARTY.md).

---

<div align="center">

**Worldbound RPG Engine**

Twenty-one worlds. One engine. Your adventure.

</div>

### Worldbound 1.19 reference

- [Neon Divide](modules/neon_divide/README.md)
- [Implant and anatomy system (DE)](docs/IMPLANTS.de.md)
- [Recruitment probabilities, legal rarity intervals and pity](docs/RECRUITMENT-119.md)
- [Update guide (DE)](docs/UPDATE-1.19.de.md)
- [Validation report (DE)](docs/WORLDBOUND-1.19-TESTS.de.md)
