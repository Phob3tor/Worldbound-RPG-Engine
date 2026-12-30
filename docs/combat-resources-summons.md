# Modular combat resources and summons

Worldbound's older modules continue to use their existing 0–5 AP economy.
Both new data files are optional; no conversion of existing characters,
active battles, inventory or accounts is required.

## Parallel resources

The optional content key `combat_resources` contains:

- `definitions`: resource IDs, names, descriptions, hex colors,
  `max` (1–20), `start` (0–max), `regen` (0–5 per turn),
  `action_gain` (0–5 after each resolved action), and optional icon prompts.
- `classes`: class ID → array of resource IDs.
- `default`: pool list for classes without an explicit assignment.
- `groups`: grouping dimension → group member ID → additional resource IDs.
  Duplicate pool IDs are merged; this supports class-specific and race-specific
  combinations without requiring code.

The engine snapshots a unit's resource pools at battle start. Talents and
eligible equipment can provide bounded flat `resource_max:<id>`,
`resource_start:<id>`, and `resource_regen:<id>` bonuses, only for pools
that the character actually possesses. The final max/regen are clamped to
20/5, and current value is always between zero and max.

An active ability with no `resource_costs` field uses legacy AP. An explicit
nonempty map replaces its AP cost: e.g. `{"mana": 2, "focus": 1}`. All costs
must be payable before any are deducted. The optional `resource_gains`
map restores pools once after an action. Other effect definitions:

```json
{"op":"resource","resource":"mana","power":2}
{"op":"drain_resource","resource":"focus","power":1}
{"op":"transfer_resource","resource":"mana","power":2}
```

These apply to the actual resolved unit. A transfer defaults to stealing the target resource back to the actor; set
`direction: "give"` to send resources from the actor to the target. A transfer removes only the amount
that exists and fits in the actor's matching pool; missing pools do not grant
new pools. Resource effects never create negative balances. Group-targeted
self resource effects execute only once per action. AI evaluates availability,
cost, useful gain/drain and summon room before choosing an action.

## Summon templates

The optional content key `summons` contains `max_per_team` (1–5),
`max_per_owner`, `max_total_per_team` (up to 40 for the whole encounter)
and a `templates` list. A template declares:

- Unique ID, name, optional description, portrait hint, animation theme;
- Existing class ID (`archetype`), duration in its own turns (1–8);
- `owner_death`: remove or persist;
- Bounded stat factors `hp`, `attack`, `defense`, `initiative`, relative
  to owner stats. Summons never inherit owner gear, talents or passives;
- `damage_type`, optional `basic_action` (damage/heal/shield),
  `basic_power`, optional active ability IDs, inline summon-only `skills`, and AI priority.
  Inline skills have their own bounded AP costs and effects; they are not
  part of the recruitable ability catalog.

A skill with target `self` may include:

```json
{"op":"summon","summon":"skeletal_guard","power":1}
```

The general compatibility definitions may further allow or deny template
IDs based on class, race or grouping. Legal template IDs are snapshotted
on the owner at battle initialization. A template's optional active
abilities cannot summon or revive, nor require unavailable resource pools.

A summon joins the owner's team, receives its own initiative slot from the
next round, can attack/heal/shield, be targeted, and can be affected by
ordinary statuses and area abilities. It expires after its declared number
of turns, including skipped turns. A defeated or departed summon cannot be
revived. If its owner falls, the template's owner-death rule applies; once
the original team is defeated its remaining summons also leave.

A summoned unit has no character ID, never joins a roster, never receives
loot or recruitment tokens, and doesn't persist between encounters or
waves. Defeating summons does not grant normal kill credit or kill-AP
bonuses. Per-team lifetime caps prevent unlimited respawn loops. The battle
record keeps departed summons with their own damage/healing history, and
marks them as departed rather than recycling IDs.

Boss phases may use `mechanic: "summon"` with `summon` and integer `power`,
or `mechanic: "resource_drain"` with a resource ID and integer drain power.
They share identical capacity and resource clamps.

## Public battle representation

Units keep the legacy `ap`. A configured unit additionally exposes a
`resources` map of `{id,name,color,current,max,regen,action_gain}` values.
Available ability definitions expose declared costs and gains.

Summoned units have `summon: true`, `summon_id`, `owner_unit`,
`duration_remaining`, `summon_departed`, and the visual asset key
`summon:<id>`. History events are `resource` (resource, delta, amount),
`summon` (template ID, unit ID, duration), and `summon_depart` (reason).
No network service or model is required for mechanics. Images are optional
local assets and never determine battle outcomes.

Arcane Realms defines twelve resources across its twenty classes and
sixteen peoples, and sixteen temporary creature templates, including
elementals, spirits, guardians, constructs, drakes, wolves and healing
totems.
