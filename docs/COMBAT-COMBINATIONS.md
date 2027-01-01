# Extended combat (optional module configuration)

The module combat rules may opt into declarative, bounded battle-only mechanics.
Existing modules without these rules and previously saved snapshots keep their
normal action execution. Definitions and state are captured when a battle
starts; changing content cannot alter an active battle.

## Status combos

Add `status_combos` and an optional `max_combo_chain` (1–3, default 1) to
`combat_rules.json`. Example (IDs must exist in the module):

```json
{
  "max_combo_chain": 2,
  "status_combos": [
    {
      "id": "conductive_discharge",
      "name": "Conductive discharge",
      "required_statuses": ["drenched"],
      "damage_types": ["electrical"],
      "require_partner": true,
      "bonus_damage": 0.20,
      "effects": [{"op":"status","status":"ionized","duration":1,"chance":0.8}],
      "consume_statuses": ["drenched"],
      "cooldown": 1,
      "max_per_turn": 1
    }
  ]
}
```

A trigger requires all listed statuses, a successful primary damage hit, and
any authored damage-type or ability-ID filters. If both filters are supplied,
both must match. Partner requirements must be fulfilled by another living
non-summon team member who sourced one of the required effects. The cooldown
is measured in subsequent natural turns of the triggering unit. Each rule can
trigger at most twice per natural turn and the global cap also applies across
multi-hit, area and extra actions. Consumed markers cannot trigger another
combo on that hit. Combined primary bonus is capped at +30% per hit.

Optional secondary effects: short status (1–2 turns); secondary damage (total
power ≤0.35); drain 1–2 AP; self-heal/shield (≤12% each and ≤18% combined).
Secondary damage does not recursively trigger combinations or counterattacks.
AI considers the current eligible triggers and caps estimated marginal
secondary utility for multi-target/multi-hit actions.

## Ability extensions

- **Mimic:** an active ability targeting one ally or enemy, effect
  `{"op":"mimic","power":1,"duration":2}`. Only equipped native abilities
  with `copyable:true` are eligible. The latest eligible action is selected,
  otherwise a stable sorted fallback. No copy of an ultimate, reaction,
  resource effect, summon, revival, transformation, another copy or extra
  action. Copies use a 1–3 AP cost instead of the original class-specific
  pools and no original resource gains. They are level 1, use normal
  cooldowns and expire after 1–3 subsequent natural turns.
- **Extra action:** `{"op":"extra_action","power":1,"to":"self"}`. One extra
  action per natural turn, no extra regen, automatic action gains, status
  ticks, cooldown advancement or combo reset. Normal costs, explicit
  ability-specific gains and legality remain. Full simulation has a larger finite action budget for opted-in
  modules; the module's round cap still terminates stalemates.
- **Shapeshift:** `{"op":"shapeshift","form":"beast","duration":2,"power":1,"to":"self"}`.
  Define `combat_rules.forms` with ID, name, optional modifiers
  (`attack`, `defense`, `initiative`, accuracy etc. bounded to ±0.25), at
  most four safe active ability IDs, and optional `replace_abilities:true`.
  HP and AP pool sizes cannot be modified by forms. Form-granted unlearned
  skills are level 1. Forms and copies do not modify the permanent roster,
  are cleared on defeat and do not survive into the next fight.
- **Power suppression:** negative status with `suppress_tags:["power"]`
  blocks tagged active abilities while leaving basic and wait available.
  Existing silence remains general suppression (basic/wait still legal).
  Standard martial/technology actions without suppressed tags remain usable.
- **Reaction and ultimate metadata:** passive definitions may declare
  `ability_type:"reaction"` with an existing reactive effect (counter,
  passive_reflect, survive, kill_ap). Active ultimates use
  `ability_type:"ultimate"`, resource costs and cooldown ≥3. Passive
  reactions still react when active powers are suppressed and cannot
  recursively trigger one another.

Combat logs expose combo name, consumed markers, copied skill, shape, expiry
and extra-action events. Public state exposes temporary forms/copies and
remaining duration; available skills include explicit copied metadata. All
mechanics remain server-authoritative and require no model inference.

## Ascendant stress-test tuning

A fixed-seed expert AI simulation of twelve 5v5 teams at maximum rank and
level, with varied legal class loadouts and a 60-round cap, yielded:

| Configuration | Side A | Side B | Capped draws |
|---|---:|---:|---:|
| Original recovery pressure | 3 | 3 | 6 |
| Revised Ascendant recovery pressure | 4 | 4 | 4 |

Only Ascendant's recovery pressure was adjusted: starting in round 12,
recovery reduction grows by 7.5% each round to a maximum reduction of 80%,
instead of 5% and 75%. Damage pressure (4.5% per round, capped at +85%) is
unchanged. All other worlds retain their original settings. This small
stress sample suggests fewer defensive stalemates without increasing damage
or creating a side advantage. It is not a universal win-rate measurement:
heavy defensive/healing compositions can still reach the round cap.
