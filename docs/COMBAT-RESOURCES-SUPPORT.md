# Optional combat resources and temporary support units

The engine treats secondary resources as **abstract RPG counters**, not scientific quantities. Modules declare their own IDs, labels, limits and effects. The Microcosmos setting is entirely fictional; these rules do not model living systems, real organisms, or experimental processes.

## Resource rules

The optional `combat_resources` content file provides definitions (unique IDs, names, colours, max 1–20, start 0–max, regeneration and action gain 0–5), default/class/group assignments, and optional additions:

* `regen_timing: "round"` on a definition regenerates once at the beginning of each round after the first. The default `"turn"` retains existing per-turn regeneration.
* `ap_mode: "both"` pays both ordinary AP and explicit secondary-resource costs; the legacy mode `"replace"` retains existing substitution behavior. Legality is checked before paying any cost.
* `habitat_regen` maps authoritative scene habitat IDs to resource-to-integer adjustments (-2 to +2). Only units that match the active scene's habitat receive this adjustment.
* `resource_condition` on a supported passive or status definition accepts `{resource, min, max?}`. A live pool determines whether it is active; a dormant status still expires normally. HP/opening-shield stat initialization is deliberately not conditional. A status may additionally use `resource_upkeep: {resource, amount, timing}` (positive statuses only; 1–5 points, turn/round timing). It expires on an unpaid checkpoint instead of charging partially.
* Resource effects are bounded gains, reductions, or transfers. Transfers require both actual pools, cannot transfer to self, and conserve the exact points moved, even at capacity. No gameplay action creates persistent resource state.
* Evolution capacity applies bounded modifiers to the pool max (rounded, capped 20). Regeneration uses fractional carry across actual ticks instead of rounding every small bonus away; each enhanced tick is capped at five points.

Resource deltas are logged by `resource` events. Upkeep also emits `resource_upkeep` or `resource_status_expired`, without reporting an additional change. Round and upkeep checkpoints, active values, and rules are stored in the battle snapshot, so resume/replay does not recreate spent counters.

## Temporary support rules

The optional `summons` definitions declare battle-local templates. A template can use either turn-based (default) or round-based lifetime; a top-level lifetime supplies the default. In round mode a token spawned in round 1 with duration 2 acts in rounds 2 and 3, then expires before round 4. All tokens first act in the next round, never immediately on spawn. The engine allows optional initiative placement immediately after their living creator, AI targeting preference, actual resource pools and narrowly validated support abilities.

Caps are independently enforced per side, per creator, and across the full battle (side and optional creator total). Each template supplies bounded stat factors and explicit behavior on creator defeat. Temporary units have no roster ID, progression, gear or reward eligibility; they cannot create other temporary units or revive. Newly extended templates cannot copy, transform or repeat actions to circumvent limits. Owner removal or lifetime expiry removes the token safely from future turn order. No real-world replication is simulated.

These features are opt-in. Older battle snapshots and modules without new flags retain existing per-turn regeneration, optional AP substitution and turn-based summon behavior.

## Verification

`PYTHONPATH=backend python -m pytest -q tests/test_resource_extensions.py tests/test_extended_combat.py` covers cost legality, conserved transfer and caps, conditional passives/statuses, upkeep and repeated checkpoints, habitat gating, fractional evolution regeneration, invalid definitions, support caps and real battle action/round integration. The broader regression suite verifies legacy modules.
