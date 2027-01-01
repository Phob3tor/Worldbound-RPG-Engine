# Worldbound Engine 1.20 — Custom Game

Custom Game is a new permanent profile mode, alongside the unchanged Sandbox
and Progression modes. Module and mode remain permanently bound to the
profile. The custom gameplay configuration is profile-local, editable after
creation, and never modifies a module's original definitions.

Custom Game retains an earned-token economy and ordinary gameplay
constraints; it does not implicitly grant unrestricted Sandbox tools or
change existing profiles into Custom Game.

## Recruitment and pity

The installed module's actual 1.19 character rarity distributions are the
starting defaults. Custom Game permits arbitrary probabilities over every
rank defined in the selected module: Standard may be 100% rank six, Mythic
may be 100% rank one, or any legal decimal distribution may be chosen.
Each token row must contain exactly the module's actual rank IDs and sum
to exactly 100 percent, including zero-probability ranks. The resolver
compiles decimal percentages (up to nine decimal places) into unbiased
integer tickets. Invalid configurations cannot be saved, and committed
draws cannot be influenced by labels or AI responses.

Pity is individually configurable for each token, with enabled status,
threshold (1–10,000), guaranteed minimum rank, and optional reset on natural
success. **An active guaranteed target must have positive configured
probability.** A naturally higher result remains untouched. When reset on
success is disabled, successful draws before the threshold still count
toward the periodic guarantee. Reaching the interval consumes it and starts
a new one. It deliberately does not grant perpetual pity after one
threshold. Disabled rules or the global protection pause preserve counters;
if a lower threshold is subsequently configured counters are clamped to
its valid range.

The Recruit page displays actual profile probabilities, minimum/maximum
rarity, current protection, and the next-draw distribution if a guarantee
is due. Custom recruitment history displays its frozen rule revision.

## Profile rules and presets

The Custom Game rule editor validates input locally, confirms it through a
server-side preview, and saves an explicit revision. A stale revision
conflicts rather than overwriting a newer edit. Reset restores module
defaults, not progress, characters, inventory or existing balances. Active
jobs and battles keep their original accepted rule snapshots.

During registration, starter balances for every module token, progression
points and training points can be configured from 0 to 1,000,000 whole units.
The grant occurs exactly once. Subsequent edits and resets do not grant
additional starter resources.

The existing profile settings JSON owns schema version 1, revision,
validated active rules, immutable initial resource grant, and up to 40
named presets. Preset exports are JSON containing a module identifier,
schema version, name and complete rules, without credentials or sessions.
Import verifies module/schema compatibility and all rule values, and stores
a preset without silently applying it. Load, preview and save to activate.

Custom difficulty, reward and activity settings reuse the ordinary battle
engine; they are independent from character recruitment percentages.

## Accepted draws, persistence and portability

A ranked draw is resolved and paid for at acceptance, recording its
candidate base, exact probability row, pity rule, revision, effective
protection flag, and counter values before/after. Changing a rule after
acceptance, restarting, retrying a failed image/biography, or regenerating
a portrait cannot re-roll its rank, re-spend a token, or count pity again.
Existing Sandbox and Progression profiles remain unchanged, including
earlier high-rank recruits.

Full Custom Game profile backups restore only into a new empty account of
the **same game mode and module**. The saved token wallet and points replace
the destination's initial grants: they are never added to those grants.
The backup includes active rules, revision, presets and pity counters, and
validates each historical paid Custom recruit against its own frozen
probabilities instead of the current rule. Unfinished imported jobs retain
their candidate and can retry. A JSON rule preset is not a full profile
backup and does not transfer resources or characters.

## API/schema

The public registration-defaults endpoint
`GET /api/custom-game/defaults?module_id=<id>` returns dynamic token/rank
metadata, schema version, defaults and field limits.
`POST /api/custom-game/preview-registration` validates the complete rule
object and module. Register with `game_mode: "custom"` and optional
`custom_rules` containing the complete rule object.

The authenticated endpoints under `/api/custom-game` provide current
rules, `/preview`, revision-checked save/reset, named presets and JSON
import/export. Rule keys are:

- `recruitment.rarity_probabilities[token][rank]`: percentage;
- `recruitment.pity[token]`: `enabled`, `limit`, `rank`, `reset_on_success`;
- `starter`: `tokens`, `points`, `training`;
- `rewards`, `difficulty`, `progression`: battle/economy settings.

Custom Game uses module-defined token/rank IDs and the same exact
integer-ticket resolver as ordinary ranked recruitment; it does not impose
the canonical six token bands in its own validated profile policy.

## QA evidence

The 13 focused unit tests cover Custom rules, previous 1.19 token tables
and pity behavior, decimal validation, exact extremes, future extra tokens
and ranks, immutability and periodic/paused pity. The reproducible Custom
audit performed **12.6 million actual integer-ticket draws** — 100,000 per
token for every one of the 21 module schemas — on deliberately noncanonical
rows including 100% Standard rank six, 100% Rare rank one and decimal
weights. Every result stayed within its allowed support and agreed with
the configured distribution at a conservative six-standard-deviation
tolerance. The periodic pity intervals were also exercised deterministically.
Full counts are in `docs/custom-recruitment-120-audit.json`.

The isolated real HTTP integration test with separate ComfyUI mock
verified public registration preview, invalid input rejection, one-time
starter grants and permanent mode binding, presets, revision conflicts,
and real accepted paid draws. A revision-1 6★ Standard draw was made to
fail during mock inference, the active profile was changed to 100% rank
one at revision 2, and retry completed the original 6★ draw with no extra
token spend or pity change. New revision-2 draws used rank one. A custom
decimal/pity policy and reset then verified validation and unchanged
balances. Normal Progression remained unaffected and denied access to
the Custom rule API. Real FLUX/LLM GPU inference is not established by
mock tests.

A separate Chromium test verified exact decimal rarity cards and protected
next-draw odds, periodic pity wording, earned-token selection, an actual
mock-generation draw with the original Custom revision in recruitment
history, paused protection, portable-restore mode wording and a
390-pixel mobile viewport without external requests or JavaScript errors.
