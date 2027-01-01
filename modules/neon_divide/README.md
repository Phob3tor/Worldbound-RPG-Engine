# Neon Divide · v1.0.0

> Humanity is no longer defined by flesh.

An original fictional future megacity, with distinct organic, synthetic and digital inhabitants. Requires Worldbound RPG Engine 1.19.x. No externally hosted AI is required: portraits and lore can be generated with the existing local ComfyUI integration or its local mock.

## Start playing

Select Neon Divide at the world selector and create a Sandbox or Progression profile. Progression begins with ten Common Credentials. Recruit compatible characters, choose a team, enter City Chronicles and earn district reputation, materials and equipment. Explore District Operations and the optional scenario paths (Cyberware Trials, Virtual Arena, Synthetic Challenges, Body Choice Trial, Implant Research Projects, Community Simulation and Null Journey). Manage the Underground Network's facilities and contracts. The fiction focuses on identity, cooperation and choices about technology rather than presuming technological modification is mandatory or superior.

## Body identity and cyberware

Twelve body forms, 72 authored subtypes and twelve independent affiliations. Original body identity is stable; an installed loadout can change the current classification and visible appearance, not the underlying identity. Physical component layouts and compatible slots are authored per body rather than assuming every character is humanoid. The Cyberware tab has independent inventory, compatible slots, a preview and confirmed apply action, capacities, costs, synergies, condition, presets, organic development, and optional individual images or descriptions. Equipped components may unlock temporary availability of individual active effects; removing them removes their grant. Art generation uses only the actual visible installed components and preserves private portrait history. Internal parts remain concealed; a candidate portrait is accepted separately by the player. Original portraits remain available until acceptance. Visual consistency depends on the selected local model/workflow.

## Content

- 30 professions, 540 authored class abilities, 9 abstract damage types, seven secondary resource pools.
- 12 affiliations, 84 distinct traits and 72 selectable body subtypes, name pools and independent biography facts.
- Ten campaign chapters with 50 missions, 166 distinct opponents, 16 bosses, 8 raids, optional scenario paths, settlement facilities and district progression.
- 14 component categories, unique deterministic procedural implant facts, finite anatomical slot/load budgets, ordinary wearable gear separate from cyberware.
- Dark, high-contrast cyberpunk interface, original SVG fallback imagery and separate shared image targets for districts, facilities, foes, tokens, icons and component-category icons. Individual implant art is generated only when requested.

All combat, cyberware, digital challenges, biological adaptations and technical components are fictional, bounded RPG abstractions. They are not real-world instructions, descriptions of medical procedures, or actual computer-network operations.

## Modding

`manifest.json` points to module-local content, names, prompts, visual theme and locale files. See the parent engine's `docs/IMPLANTS.de.md`, `docs/RECRUITMENT-119.md` and `docs/MODDING.de.md`. Do not change published IDs when adding content. `content/implants.json` is the canonical active reference for optional anatomically configurable components; generated private item art belongs to the account, while reusable category images are shared. Always validate before installing new module files.
