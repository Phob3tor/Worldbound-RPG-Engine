# Optional Nemesis and dynamic crisis activities

Both are independently opt-in via `world_rules.nemesis.enabled` and
`world_rules.crises.enabled` in a module. Existing modules are not modified.
The Ascendant module contains 12 four-stage authored crisis templates.

## Play

Discover a rival in **Nemeses**, choose a team, then challenge. A rival is
saved in the account's own gallery with a seeded identity, initially
compatible abilities, portrait slot, stats, and encounter log.
A victory grants a stage reward and increases development (level, rank,
equipment, learned abilities and eventually supporting enemies). After the
configured last stage a rival is retired but remains in the gallery. Defeats
or draws record a result without advancement or reward. Damage adaptations
use real HP damage log events against the rival, not inferred elements.
A damage type must contribute at least 40% of retained damage to qualify;
resistance increases by 4.5 percentage points, capped at +18 points per
type, and never raises a resistance above 55% (existing higher native
resistances are unchanged). Final victories do not create an additional
adaptation. Actual encounters retain up to 100 chronology entries; the shared
combat log retains at most 1,500 events.

In **Crisis Events**, select a template or Random and start. Each run has a
stable seed that selects scenes, compatible opponent archetypes, levels
within the authored range (±2 subject to rank cap), and optional boss from
the configured stages. Individual stage battles use the original combat
engine, including actual boss phases. A defeat leaves that stage available
for retry. Cancel a run when no battle is active, or abandon an active battle
first. Every stage must be won; only the first full completion of each
template grants the configured XP, PP, TP, materials and (Progression only)
tokens. Repeats have no economy payout and do not award progression.
The first-clear ledger is independent of the run log. Recent runs are kept;
older finished runs are pruned on creation, without deleting their ledger.

Team membership is validated server-side; active rivalry battles cannot
share a recruit with another battle, expedition or farm. Normal module
activities continue using their existing rules. Closing browser does not
discard active battles. They can be resumed or abandoned. No mandatory
timer or rotating availability.

## AI art and narrative

Open the encounter detail's private art and lore panel. Queue an optional
portrait, crisis stage background or individual crisis boss portrait, using category `nemesis_portrait` or
`crisis_background` and configured FLUX style/workflow. Existing shared
opponent and location art is reused automatically when possible.
Alternatively upload your own image. Image/lore jobs use the persistent
local generation queue (private namespace, timing measured when supported).
No model output can change an encounter's mechanics, identity, rewards,
or stage progression. Narrative jobs return a validated description JSON
and can summarize recent factual history. An unsuccessful new generation
does not overwrite existing media. Uploaded/replaced art wins any race with
a queued generation. GPU execution depends on the configured local ComfyUI
instance; mock mode is suitable for testing only.

## Module authoring

`world_rules.nemesis`: enabled, max_rivals (1–24), max_stage (1–12), initial
rank/level, stage_levels (1–20), ally_count (0–4), valid background scene,
optional alias prefixes/suffixes (where cultural alias rules permit),
portrait_hint, story_hint, reward.
`world_rules.crises`: enabled, max_active (1–5), max_stages (2–8),
templates. Each template has a unique ID, name, description, reward and
2–8 stages. A stage defines unique ID, name, description, scene pool, rank,
level, size (1–5), difficulty, round_limit, and optional enemy_classes or
boss_ids with boss_tier (street/elite/legendary). Validators check authored
references, rank caps, and bounded reward fields. Rewards accept
promotion/training/xp, known materials and token types.

State is stored in existing profile Entry records (`nemesis`,
`crisis_run`, `crisis_progress`), not module files. AI art is private media.
Profile archives carry the ledger and validate/reference-remap art. On
import, active battle references are abandoned; a fresh profile keeps the
pending crisis stage and can restart it. Sandbox merges retain the greater
progress at a durable origin, cancel imported active runs, and union first
clears. Imports do not grant reward. Existing SQLite upgrades require no
extra schema.

The system intentionally does not generate arbitrary game rules from text,
simulate a separate open-world campaign, or require LLM output for playing.
Narrative detail is optional flavor, not a mechanical source of truth.
