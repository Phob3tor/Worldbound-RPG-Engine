# Worldbound Engine 1.19 — recruitment rarity and pity

All 21 bundled worlds start with the following **new-draw** distributions.
These are character rarity probabilities, not combat token-drop chances.

| Internal token ID | 1★ | 2★ | 3★ | 4★ | 5★ | 6★ | Guaranteed by |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Standard | 65% | 30% | 5% | 0% | 0% | 0% | 30 draws: 3★ |
| Elite | 0% | 65% | 30% | 5% | 0% | 0% | 25 draws: 4★ |
| Rare | 0% | 0% | 80% | 20% | 0% | 0% | 20 draws: 4★ |
| Epic | 0% | 0% | 0% | 85% | 15% | 0% | 15 draws: 5★ |
| Legendary | 0% | 0% | 0% | 0% | 90% | 10% | 12 draws: 6★ |
| Mythic | 0% | 0% | 0% | 0% | 0% | 100% | Already 6★ |

Display labels remain module-specific (Contracts, Sigils, Casting Tickets,
Credentials, etc.). They do not determine the rarity tier. Combat rewards,
starter tokens, resource balances and prices retain their own configurations.

The Recruit page displays the selected token's actual base probabilities,
minimum and maximum rarity, current protection status and counter, the
guaranteed rarity, the true next-draw probabilities when protection is due,
and a full expandable table. Progression retains independently counted,
optional bad-luck protection; disabling it pauses all counters, including
natural successes while paused. A result at or above the guaranteed rank
resets only that token's counter.

Sandbox retains unlimited free recruitment through the same ranked token
probabilities (no paid pity). Explicit Custom, gender and class Sandbox
tools remain separate, as do authored enemy generation and test views.
Select Custom to force a desired rarity; a genuine Standard token request
cannot manually override its rarity.

## Module authoring

Every module's `content/progression.json` now owns
`recruitment.rarity_probabilities` (numeric percentage rows) and its
existing `pity` configuration (`[threshold, target_rank]`).
All current modules provide six ranks and six token IDs. Author every module
rank as a key in every row, including zeros. All rows must contain at least
one positive value and sum to **exactly 100**. The validator accepts JSON
numbers with up to nine fractional decimal places, not strings, negative
values, non-finite numbers or unknown ranks/IDs.

The six canonical ID bands are binding. A different module distribution may
change percentage values inside those bands; extra explicitly authored token
types and ranks can provide their own valid rows. Pity thresholds are
module-local (1 through 10,000), but targets must be positively weighted
legal ranks. Deterministic rows require no pity rule. Optional
`recruitment.notes` provides up to 20 short explanatory messages without
altering probabilities.

The common engine resolver compiles fixed-point integer weights and samples
an unbiased integer ticket. Forbidden zero-weight ranks cannot be selected
even at exact interval boundaries. Invalid or missing configurations prevent
module recruitment with a diagnostic instead of silently falling back to
other rarity weights. Display names have no influence on the resolver.
The separate validated policy interface prepares future profile-controlled
rules; version 1.19 does not yet introduce Custom Game Mode.

## Migration

Existing characters, ranks, original rarities, traits, potential, equipment,
inventories, currencies, progress, profiles and recruitment history remain
unchanged. Old 4–6-star Standard recruits retain their original high ranks.
Existing paid and unfinished generation requests already contain their
resolved candidate and token reservation; neither restart nor retry rolls
again, spends a second token or increments pity a second time.

The five existing pity thresholds and miss counters are retained. The
Standard guarantee changes from 5★ to 3★; Elite and Rare guarantees change
from 5★ to 4★. For instance, an old Standard counter at 29/30 now guarantees
a 3★ result on the next new draw. No stored history or character is modified.

## Verification

Run the exact rank resolver audit with:

```bash
PYTHONPATH=backend python tests/audit_recruitment_119.py
```

It performs 100,000 actual integer-ticket draws for each token in each of
21 module definitions — **12.6 million** total, excluding inference — and
validates each distribution with a conservative six-standard-deviation
tolerance, zero forbidden outcomes and all 105 deterministic pity
sequences. The aggregated measured Standard distribution was
64.9944% / 30.0210% / 4.9846%, with **zero** 4★, 5★ or 6★ across 2.1
million Standard rolls. All 2.1 million Mythic rolls yielded exactly 6★.

Detailed per-module counts are included in `docs/recruitment-119-audit.json`. A separate `tests/audit_recruitment_seeded_119.py` audit ran 600,000 independent per-request seed draws through the exact shared resolver (100,000 per token, distributed across all 21 module policies); there were zero forbidden outcomes. See `docs/recruitment-119-seeded-audit.json`.

`tests/test_recruitment_119.py` exercises interval edges, decimal
configuration, authored future tokens, all protection modes and unchanged
non-rarity fields at identical seed and rank. `tests/run_recruitment_119_http.sh`
starts isolated module copies and a separate mock ComfyUI instance to verify
paid single and batch draws, injected generation failure, retry of the
unchanged base, unchanged balances and counters, ownership, history,
Sandbox bands and rejection of malformed module data. The browser test
verifies the live data-driven rarity table and protection states. The mock
does not run real FLUX/LLM GPU inference.

A comparison against the actual shipped 1.18.0 complete archive
(`tests/run_recruitment_rng_comparison.sh`) examined 480 real seeded
natural recruitment states (4 seeds × 6 tokens × 20 previous worlds).
180 samples changed rank; every complete state was exactly equal after
removing only `rank` and `original_rank`. The real Chromium test
also used a deliberately different authored 64.5/30.5/5-percent test
world to verify that the displayed percentages are data-driven, including
the guaranteed next draw, paused protection, Sandbox and 390px mobile
layout without external network access.
