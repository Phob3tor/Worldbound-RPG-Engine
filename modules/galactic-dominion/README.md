# Galactic Dominion · v1.0.0

A standalone, original far-future space-opera setting for **Worldbound RPG Engine v1.4.x**. This content pack requires no separate engine or network service. It uses Worldbound's optional local ComfyUI integration (with FLUX for visuals and a local LLM for biographies); mock generation works without either model. No real-world weapons, computing procedures or real-world political systems are simulated.

## Install

1. Stop or restart the existing Worldbound service as described in the engine's update guide. Upgrade to Worldbound v1.4.x if necessary.
2. Extract this folder under `modules/galactic-dominion/` with `manifest.json` immediately inside the directory.
3. Restart the `game` service: `docker compose restart game`.
4. Create a **new profile** and select Galactic Dominion. Existing profiles remain in their original module.
5. The module ships with original local SVG previews and scene fallbacks. Optional generated images are local and module-scoped for shared assets; existing portraits are only replaced on request and successful generation.

## Contents

| Content | Quantity |
|---|---:|
| Playable species / lineages | 16 |
| Political powers (separate affiliation axis) | 12 |
| Character classes | 20 |
| Distinct playable abilities | 388 |
| Damage types | 12 |
| Battle resources | 8 |
| Campaign chapters | 8 |
| Campaign missions | 40 |
| Authored mission enemy encounters | 158 |
| Black Site bosses | 15 |
| Sector Threat raids | 8 |
| Infinite Frontier floors | 40 |
| Deep Space Missions | 7 |
| Gear bases | 100 |
| Catalog equipment | 80 |
| Equipment sets | 73 |
| Crafting recipes | 54 |
| Socket components | 14 |
| Equipment modifications | 10 |
| Materials | 38 |
| Scene backgrounds with local fallbacks | 30 |

## A galaxy of independent powers

Species are biological, synthetic or exotic lineages with their own anatomy, traits, resistances, class eligibility, variants and local name pools. Political affiliation is independent: a Synthari can be an individual member of the Terran Union or an independent Frontier Alliance operative rather than automatically belonging to the Synaptic Collective.

The underlying combat uses bounded energy barriers, resource costs and recovery, effects such as EMP disruption and overheating, and limited summons (support drones, shield generators, symbionts and other fictional units). Cybernetic implants use normal native equipment slots, randomly generated affixes, sockets, set pieces and crafting. Not every class can use every item or ability. Political credentials require their corresponding government affiliation.

**Hero portraits:** FLUX receives concrete morphology, variant and form descriptions, not only race names. E.g. Threxians need chitin, compound eyes and mandibles; Synthari require visible articulated machine parts; Morvani require recognizably cephalopoid anatomy. Style profiles determine how the subject is rendered. The default is cinematic science-fiction illustration.

## Campaign — The Unbound Horizon

1. **Frontier Signals** — a stranded colony and an impossible repeating message.
2. **Neon Divide** — corporate claimants and a disappeared archive beneath an arcology.
3. **Ghosts of the Belt** — recover the records of a lost asteroid expedition.
4. **The Helix Incident** — a sealed laboratory and an awakened symbiotic organism.
5. **Synthetic Rebellion** — the rights of independent machine minds.
6. **Beyond the Rift** — venture toward the uncharted cosmic distortion.
7. **The Forgotten Empire** — explore the fractured ancient Calyx megastructure.
8. **Galactic Collapse** — determine whether the recovered archive becomes a tool of control or a shared, independent record.

Recurring Archivist Nera Sol and Helix negotiator Ilyra Sen guide a story involving the rival political powers, independent machine minds and ancient alien technology. The campaign culminates in confrontations with unique visual bosses, including the Null Engine, a geometric ancient synthetic construct.

## Data layout

- `manifest.json` declares engine compatibility, and every content path.
- `content/` contains classes, species, affiliation, campaign, combat, world, gear, economy, talent and progression data.
- `names/` contains local naming pools. Names are chosen deterministically by the engine before biography generation.
- `prompts/` keeps English scene and object descriptions independent of UI language.
- `locales/` provides English/German localized module terms and authored content.
- `config/` supplies module theme, scene labels and fallback references.
- `assets/` contains original SVG cover, logo and visual backgrounds.

The module is independent of real-world IP and does not adapt an existing science-fiction franchise. No model weights or generated user content are included.
