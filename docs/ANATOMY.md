# Generic anatomy, taxonomy and natural adaptations

Worldbound can optionally describe an animal or other non-humanoid as an
authored body rather than a reskinned humanoid. A module adds an
`anatomy.json` content key with `enabled: true` and registers that key
in its manifest. Modules without it retain their existing character,
combat, gear, and generation behavior. Wild Dominion uses the system
for its 16 animal groups and 300+ real variants.

## Authoritative taxonomy

Every species profile subtype carries:

- `taxon_id`: stable species-level key; breeds and subspecies of the
  same species share this ID and its `taxon_name`.
- `taxon_name`, `scientific_name`, `variant_kind`: species,
  subspecies, or breed. Existing subtype ID/name remains the precise
  variant, and the original group profile remains the larger animal group.
- `anatomy_id`, `size_id`, `movement_ids`, `habitat_ids`, `natural_slots`.
- Optional `allowed_classes` (intersection with the group and anatomy
  restrictions). Optional `lifespan_years` is a curated [min,max] range.

All facts are chosen explicitly by the engine before the LLM runs.
A stable seed chooses young adult/adult/mature life phase; a numerical
animal age is shown only when the author supplied a lifespan range. The
older numeric age and height are internal compatibility fields, not animal
biological facts. Names, traits, class, rank, potential and appearance
variation continue using the existing seeded domains. Rarity is independent
of anatomy and species. The same animal variant can appear at any rarity.

The persisted state contains canonical IDs and presentation fields.
Registry validation rejects unknown IDs, inconsistent taxonomy names,
invalid compatible movement or slots, and variants with no legal class.
The portable profile validator rejects forged mechanical anatomy fields,
class, learned abilities or equipment not allowed by the actual variant.
Legacy opt-in profiles lacking anatomy metadata can have it initialized
from the module definition; existing display labels are refreshed
authoritatively. The LLM or imported identity text cannot change anatomy.

## Configuration

Sections in `anatomy.json` are ID-keyed maps:

- `types`: name, allowed_movements, allowed_slots, optional
  allowed_classes, allowed_abilities/denied_abilities, bounded modifiers,
  optional damage_resistances and status_immunities (up to three named
  negative statuses). A variant's natural slots are always a subset.
- `sizes`: name and bounded modifiers. Optional damage_resistances.
- `movements`: name, modifiers, optional ground_mitigation (0–25%),
  optional withdraw_status referencing an existing positive status.
- `habitats`: name, distinct scene_ids, matched_modifiers, and optional
  movement_bonuses (movement ID -> modifiers). One scene belongs to at most
  one habitat.
- `class_requirements`: optional rules keyed class ID with allowed
  anatomies, sizes, movements, habitats, or taxa.

Modifier caps: initiative ±16%, defense ±12%, evasion ±6 percentage
points, accuracy ±4, status resistance ±10, ordinary resistance ±5.
Size and movement modifiers affect ordinary derived stats and power;
environmental bonuses have half those caps and are snapshotted for the
battle. Damage resistance adjustment is at most ±12 percentage points
combined; immunity requires explicit authored status IDs, never blanket
invulnerability. Anatomy is not a rank or HP hierarchy.

## Gameplay mechanics

Tiny/small animals have modest initiative/evasion advantages; huge
animals have modest defense and standfast (status resistance) bonuses.
No animal is stronger merely for being large. Habitat affinity and
movement advantages apply equally to both sides, only in the authored
scene. Every animal remains playable outside its normal habitat.
Survival and raid stages carry/resolve the respective environment
snapshot; existing battle save data remains usable.

A `grounded: true` damaging ability deals reduced damage to creatures
with configured aerial mitigation (Wild Dominion: 22%); grounded negative
status effects also reduce their application chance. Ordinary non-grounded
attacks work normally. A self-target positive status `burrowed` of
duration 2 can be applied only by a matching movement. A directly targeted
burrowed animal is temporarily hidden when visible enemy targets remain.
AoE, random-target and `movement_counter: true` abilities can still hit;
if all enemies are burrowed or only one remains, direct attacks can also
reach them. The effect expires through normal turn duration and can be
dispelled normally. No unit becomes permanently unattackable.

Abilities can declare top-level `anatomies`, `sizes`, `movements`,
`habitats`, or `taxa` allowlists. Multi-valued attributes use any match;
different fields use intersection. These restrictions apply to learning,
loadout and combat use even when otherwise grandfathered.

Natural adaptations are ordinary equipment entries whose category/anchor
must be physically present on the wearer's authored variant. Specific
requirements use the above plural IDs inside the established
`requirements` mapping. The server validates every equip, recommendation,
enemy-generated loadout and imported equipped state; ordinary targeted
fight loot is rolled for compatible participating animals, falling back
to a generic compatible adaptation if a themed set has no viable piece.
Market/crafting inventory can carry adaptations for other valid variants,
but no physically incompatible equip is allowed. No real surgical
procedure, detached part or wearable human item is implied.

## Synergies and API

A synergy may include `anatomy_conditions`: keys anatomy, size, movement,
habitat, taxon, trait, with optional `same`, `distinct` and `members`
counts. A shared movement/habitat counts each animal at most once.
Diversity requires separate individuals to fill separate values; a
single animal with multiple movements cannot satisfy a two-creature
diversity condition. Trait synergies use active eligible traits.
Existing synergy caps, role groups, status-combo and faction rules still
apply. Team preview and battle use the same matcher.

`GET /api/content` provides the anatomy definitions and existing species
profiles. Character summaries and detail return resolved anatomy,
taxonomy, size, movement, habitat and natural slot fields. Roster queries
accept optional `subtype`, `taxon`, `anatomy`, `size`, `movement`,
`habitat` and `variant_kind` parameters (combined before paging). Unknown
IDs are rejected. The separate species compendium uses the authoritative
taxon and subtype provenance.

## Verification scope

Focused automated tests verify variant lookup, filtered class/ability
eligibility, anatomy-matched gear generation, forged state rejection,
bounded size modifiers, habitat bonuses, grounded damage, burrowed target
fallback/counter, and anatomical team synergy diversity. Whole-module
data, actual HTTP flows, rendering and broader balance are covered by
separate integration tests. No real animals are involved.

## Fictional forms (1.9)

Modules may declare `variant_kind: "form"` as an alternative to real species,
subspecies or domestic breeds. These are authored game collection identities;
a non-taxonomic descriptive placeholder can be supplied for `scientific_name`.
The engine does not infer a real species, organism or process from an ID.
Optional variant `envelope_type` and `energy_economy` strings are authoritative
descriptive metadata only and are bounded to 200 characters. They are returned
by the canonical anatomy facts API, not interpreted as mechanics.

Optional `age_phases` maps the existing stable phase IDs `young_adult`,
`adult`, and `mature` to module-specific display labels; canonical facts
then include `age_phase_name`. Legacy identities keep their original phase
IDs and technical save fields. Optional `origin_from_habitat` selects a
canonical origin from the form's declared habitats and must have matching
appearance-origin options. Modules which do not opt in retain the existing
behavior. Microcosmos uses these mechanisms solely to describe imagined art
forms and dimensionless RPG meters, not real organisms or experimental data.
