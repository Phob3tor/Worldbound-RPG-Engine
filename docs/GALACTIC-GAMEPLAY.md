# Galactic Dominion — mechanical design and authoring notes

This module is an original space-opera setting built on the existing Worldbound character-combat engine. It does not simulate spacecraft or real-world weapons, computer intrusion, or engineering. The AI generates fictional presentation, not mechanical values. All abilities use validated data operations.

## Species and political affiliation

The primary affiliation axis is the character’s species (`faction_id` for backwards-compatible storage); the independent `government` grouping identifies a Galactic Power. The 16 species have 48 subspecies and 96 manifestations. A species/class compatibility matrix governs recruits, equipment and skills. Political affiliation does not force a human or alien origin: characters of unrelated species may belong to the same power. Names come from local species-specific pools before the biography is generated. Fully artificial and nonbiological species have their own presentation and identity conventions.

Galactic Dominion sets `factions.reputation_dimension` to `government` and defines the corresponding IDs in `factions.reputation_factions`. This reuses the established win settlement, credits, contracts, shop and portable profile mechanisms; it creates no separate per-account reputation system. In other modules, omitting this field retains the primary faction behavior. Group synergy bonuses are separately declared in `synergies.json` and remain bounded. Faction-set IDs and the independent political-set IDs must not collide. Political equipment may declare `group:government` restrictions through the existing compatibility expressions.

## Combat

There are 20 classes and 388 skill definitions (300 active and 88 passive), 46 statuses, 12 damage types, eight optional resource pools and ten summon templates. The ordinary action-point economy remains authoritative. Resources are capped and regenerate; many abilities consume a specific resource and have cooldowns. Active and passive slots, class and grouping gates, condition checks and bounded resistance modifiers remain enforced. The engine’s attrition and round limits constrain extreme defensive combinations. AI chooses through the same validated action interface.

### Damage types

All are fictional mechanics in `content/damage_types.json`; the module defines its own resistances, not absolute immunities. Types can interact with status resistance, damage-over-time, ability tags and damage passives.

| Type | Theme |
| --- | --- |
| Kinetic | Physical impacts and Structural Leak |
| Energy | Projected force, shields and interference |
| Plasma | High-output energy bursts |
| Thermal | Heat and Thermal Burn |
| Cryogenic | Frozen, Cryogenic Lock and slow initiative |
| Electrical | Shock, EMP Disruption, Ionized and system interference |
| Radiation | Radiation Sickness; sustained damage and reduced recovery |
| Chemical | Toxin Exposure and Corroded defenses |
| Biological | Organic attacks and symbionts; mechanical resistance |
| Psionic | Mental influence and suppression |
| Gravitational | Gravity Distortion and initiative manipulation |
| Void | Exotic spatial effects and reactor instability |

### Resource pools

| Pool | Mechanical interpretation |
| --- | --- |
| Stamina | Physical effort |
| Energy | Portable energy reserve |
| Ammunition | Limited fictional munitions reserve |
| Heat headroom | Remaining safe heat capacity, **inverse heat**: hot moves cost headroom; cooling or regeneration restores it. A zero value prevents use of moves requiring headroom. |
| Psionic Charge | Focus for mental abilities |
| Nanite Capacity | Limited repair and modification capacity |
| Tactical Focus | Command and precision capacity |
| Reactor Power | Power for shields, devices and drones |

A unit receives the pools declared for its class, not all eight. Different classes spend and recover them differently. Any future module can define equivalent pools without changing the combat engine. Shield skills absorb damage through the existing barrier mechanic; defensive resistances are ordinary bounded combat modifiers rather than a separate shield hit-point simulator. Hacked is abstract combat disarm/accuracy interference, not real-world hacking. Cloaked boosts evasion rather than making an actor unselectable. Shield Break weakens defense and damage mitigation; relevant abilities can remove positive statuses. This keeps the mechanics within the existing engine instead of introducing a parallel technology system.

### Status effects

The following 15 module-specific statuses complement 31 themed core statuses. Exact durations, stacks, application odds and modifiers are defined by the status/ability data, can be inspected in the game and may change with balance patches.

| Status | Effect |
| --- | --- |
| Overheated | Reduced attack and accuracy, thermal damage over time |
| Shield Break | Reduced defense and increased damage taken |
| EMP Disruption | Reduced initiative/status accuracy, electrical damage over time |
| Hacked | Reduced accuracy and disruption of disarm-sensitive damage types |
| Radiation Sickness | Damage over time and reduced healing |
| Cryogenic Lock | Reduced initiative and control |
| Ionized | Increased damage taken, reduced evasion and electrical damage over time |
| Corroded | Reduced defense and damage over time |
| Nanite Repair | Regeneration plus healing bonus |
| Target Locked | Reduced evasion, increased damage taken |
| Cloaked | Raised evasion |
| Psionic Suppression | Reduced status accuracy and attack |
| Gravity Distortion | Reduced initiative and defense |
| Reactor Instability | Reduced defense and damage over time |
| Overcharged | Increased attack and status accuracy |

## Equipment and progression

The twelve-slot loadout includes optics, neural and cyber implants, core interface and stealth mantle. Gear generation, class/species/group requirements, random rarity and attributes, set bonuses, fabrication, salvage, sockets and modifications use the same validated data system as the other settings. The release includes 100 base types, 80 catalog entries, 73 gear sets, 38 materials, 54 recipes, 14 socket components, 10 enchantments and 36 talent trees.

The campaign has eight chapters and 40 missions, with authored enemies. Black Sites (bosses), Sector Threats (multi-stage raids), the 40-floor Infinite Frontier, bounty hunts, arena, survival, expeditions, rotating challenges, operations, daily rewards, achievements, sandbox and progression are configured through the standard world data. Scope and balance are configuration, not executable scripts in a module.

## Portraits and assets

Galactic Dominion uses a realistic cinematic illustration default and neutral grey object backgrounds. Name, anatomy, manifestation, political context and class are separated from rendering style. Its 30 scene concepts include frontier colonies, industrial cities, mines, alien worlds, labs, abandoned vessels and ancient megastructures. Shared generated backgrounds, enemy images and icons reside in `modules/galactic-dominion/assets/generated/`; private character and equipment images remain in their account. Real model output is not included in the release. See [portrait composition](PORTRAIT-PROMPTS.md) and [modding](MODDING.de.md).
