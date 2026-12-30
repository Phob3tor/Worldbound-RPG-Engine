# Optional long-term affinities (engine 1.3)
Modules may include a `patrons` content key pointing to a JSON file (see the schema and Lantern Frontier template). An affinity is orthogonal to species, faction, class, rank and in-battle resources. It can represent gods, mentors, guilds, orders or other loyalties.

`enabled` enables deterministic seeded assignment at character formation, or a valid explicit custom-character override (`patron_id`). It assigns zero favor. Older worlds without this definition do not assign patrons or change existing stats. No LLM output can determine affinity or favor.

- `max_favor`: cap, `points`: integer victory awards keyed by encounter mode; `win` is the fallback.
- `tiers`: increasing thresholds starting at zero and bounded bonus multipliers.
- `patrons`: stable `id`, name, description, stat bonuses. HP/attack/defense/initiative are relative; critical chance, accuracy, evasion and resistance modifiers are additive and capped.
- Optional `ability_id` and `ability_threshold` unlock an existing ability at the defined favor level subject to rank/class/other requirements. Abilities may also use `patrons` and `min_favor` requirements; these are checked at learning and combat use.
- Optional `synergy` specifies stat, power (max .05), minimum members (2–5). Bonuses apply only to matching team members, respecting existing synergy caps.
- Favor is awarded at authoritative battle settlement only on wins, never on training, stage previews or individual intermediate raid fights. Repeat first-clear-only mode restrictions are preserved. Favor is part of character JSON and portable exports, not a combat energy bar; import validates IDs and caps.

The actual module validator additionally checks IDs, ability references, threshold ordering and safe modifier ranges. See `docs/schemas/patrons.schema.json`.

Optional `points.expedition` awards favor to the actual members when a completed expedition is claimed atomically; optional `points.level_milestone` grants favor for each ten levels gained by ordinary XP progression. Both default to zero. Manual training never grants these rewards.
