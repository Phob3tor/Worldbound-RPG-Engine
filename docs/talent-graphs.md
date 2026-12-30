# Declarative talent graphs

A module can use the legacy per-class compact talent definition, or the new graph
format in its `talents` content file. Legacy IDs, levels, point formula and saves
stay unchanged. Graphs are data, not scripts; no module code is executed.

A graph definition has `format: "graph"`, an optional `enabled` flag, a
`points` object and `trees`. Point sources derive from the character's
server-side progression: `level`, `rank` (promotion), or combat achievement
milestones (`achievement` with metric `wins`, `battles` or `kills`). Each source
has inclusive `start` and `end`, `every` and `amount`. Global `cap` limits the
sum. Set `refund_enabled` and `refund_cost` (training points) to configure
single-node and full-tree refunds.

Each tree has a unique ID, name, optional description/icon/background prompts,
optional point cap, and a node array. Optional `classes`, `groups` (a list of
primary group IDs, or a map of dimension to allowed group IDs),
`individual_seeds`, `gear_slots`, `gear_categories` restrict access or activation.
Gear-dependent allocated talents stay invested, but their effects aren't
applied until suitable gear is equipped again.

Each node has a unique global ID, name, description, x/y `position`, rank cap,
point `cost` per rank, minimum character `level` and `rank`, optional
conditions (as above), and `requires` (list of `{id,ranks}` prerequisites).
Prerequisites connect nodes in a tree; cycles, missing nodes, impossible rank
requirements and duplicate IDs are rejected on module load. Nodes with the
same optional `exclusive_group` cannot be invested in simultaneously.
This supports independent branches, paths and connected DAGs. A refund may
not break the prerequisites of other allocated nodes.

Each effect contains `stat`, `label`, `mode` (relative, fraction, add),
and `amount` per purchased rank. Supported bounded effect keys:

- Base stats: hp, attack, defense, initiative, accuracy, evasion, crit,
  crit_damage, status_accuracy, status_resistance, resistance,
  healing_power, shield_power. HP/attack/defense/initiative are fractional
  multipliers, other values are additive.
- `attribute:<attribute-id>`: fractional bonus to a configured primary attribute.
- `damage_bonus:<damage-type>`, `damage_resistance:<damage-type>`,
  `status_resistance:<status-id>`: typed damage and affinity adjustments.
- opening_shield, round_heal, team_attack: fractional combat passives.
- kill_ap: integer AP on defeat, capped at one extra AP from talents.
- `cooldown:<ability-id>`, `ability_level:<ability-id>`,
  `unlock_ability:<ability-id>`: bounded integer modifiers. Unlocks add
  compatible abilities to the encounter snapshot while allocated (not to
  the persistent learned-ability set). A refund does not affect a currently
  active encounter's existing snapshot.

IDs in references must be defined in the same module. Per-effect and aggregate
caps are validated by the engine. Non-stat effects receive no arbitrary
formulas, expressions or executable hooks.

The Arena of Empires module uses 4 universal trees, 14 class specialization
trees, and two mutually exclusive capstones per tree. A character sees the
4 universal trees plus its own class tree. The server, and not the visual
graph, enforces all costs, conditions, points and prerequisites.

## API

`GET /api/characters/{id}/talents` exposes graph trees with nodes, arbitrary
coordinates, prerequisite edges, rank/point counters, unlock reasons, stat
preview and refund availability. The existing `/allocate` and `/reset`
endpoints remain; graph modules also support `POST /refund` with `{"id":
"node_id"}`. All mutation requests are owner-scoped and serialized; training
point charges are committed together with the allocation. Portable profiles
store only local node IDs and ranks and validate all allocations on import.
