# Optional narrative identities and group resonance (1.11)

These additions are declarative and backward-compatible. Existing modules need
no new configuration; their names, group choices, save states and combat
calculations remain intact. The new fields are used in The Dreaming to represent
a fictional origin, emotions, symbols and memory. They are **not** interpretations
of real dreams, diagnoses or claims about a player.

## Identity groups and distinct values

The existing `groupings.json` catalog supports up to 12 separate dimensions,
each with at most 100 authored members. Supply dimensions in dependency order.
A dimension may now reference up to five preceding dimensions using
`distinct_from`, which excludes previously chosen IDs from its eligible pool.
For example (abbreviated):

```json
[
  {"id":"primary_symbol","name":"Primary symbol","members":[
    {"id":"door","name":"Door","weight":1},
    {"id":"key","name":"Key","weight":1}]},
  {"id":"secondary_symbol","name":"Secondary symbol","distinct_from":["primary_symbol"],"members":[
    {"id":"door","name":"Door","weight":1},
    {"id":"key","name":"Key","weight":1}]}
]
```

Include enough positively weighted and compatible members that all valid
characters can satisfy all exclusions. Existing optional bounded attribute,
growth and resistance bonuses and one innate passive per member remain
supported. Groupings work with the existing class/species restrictions and
reputation system. A grouping can represent a faction independent of a
primary species axis; the module's `factions.reputation_dimension` identifies
the affiliation whose reputation and shop are used.

## Group pair resonance

Use the existing `synergies.json` with an optional `group_pairs` condition
to require two *different* teammates showing compatible identity members.
Each member can be in any listed dimension. A single recruit bearing both
symbols does not activate the team's resonance by themselves.

```json
{
  "id":"opened_threshold",
  "name":"Opened Threshold",
  "description":"Door and Key empower a coordinated passage.",
  "group_pairs":[
    {"dimensions":["primary_symbol","secondary_symbol"],"members":["door","key"]}
  ],
  "effects":[{"type":"stat","stat":"initiative","power":0.03}]
}
```

A rule may include at most five pairs; each pair may list one to four
dimensions and exactly two different known member IDs. All declared
conditions must be satisfied, and existing synergy stat caps and
snapshot behavior apply. This is also suitable for emotion or affiliation
pairs. It is not a script language and does not execute player- or
LLM-supplied code.

## Name pools

A name pool may now set `name_mode` to `"mononym"` or `"pair"` independently
of the module's default. With a strict naming policy, each species profile
must reference a valid name pool; an optional subtype-level `name_pool`
overrides the parent pool. Names may be poetic titles in mononym pools.
Continue to supply nonempty first/last lists for validation, even though
the family-name list is not used for mononyms:

```json
{
  "name_mode":"pair",
  "pool_policy":"strict",
  "alias_policy":"deterministic",
  "first":["Evelyn"],"last":["Vale"],"alias":["Reverie"],
  "pools":{
    "ordinary":{"first":["Evelyn","Aster"],"last":["Nevermore","Glass"],"alias":["Reverie"]},
    "titles":{"name_mode":"mononym","first":["The Last Passenger","One More Morning","Echo-17"],"last":["Unused"],"alias":["Elsewhere"]}
  }
}
```

The existing offline name allocator uses seeded generation and collision
checking; the LLM receives the assigned identity and cannot substitute its
own name. Existing one-name modules remain supported.

## Narrative profile

Reference an optional `dream_identity.json` in the manifest content mapping:

```json
{
  "enabled":true,
  "origin_dreams":["The last train before dawn","An endless rainlit courtyard"],
  "memory_fragments":["A photograph fading at its edges","A melody without a title"]
}
```

Both arrays contain 1–1,000 unique nonempty strings, each at most 500
characters. Optionally add `"origin_dimension":"origin_region"` to make the
saved origin match an authored secondary grouping. Every member ID must occur
in the existing appearance origin list and anatomy-based origin must be off;
this avoids separate origin labels contradicting each other. A separate seed domain chooses a fictional origin and fragment
once at character creation and stores them in `state.narrative_identity`.
If the subtype offers another authored appearance, the seed may assign
one alternative form (about 65% after the two lore choices); this remains
the same character, not a second recruit. This metadata alone does not
grant a combat transformation, change the primary image, or trigger image
generation. The dossier offers a separate opt-in generation action; the
portrait is stored against the alternate form and backed up without replacing
the primary image. A combat form is determined by the existing authored combat
mechanics and their own ability access/cost rules. An authored subtype form
may declare a `combat_form` reference to an existing temporary form; the
battle presents the optional exact alternate portrait while transformed,
then returns to the primary portrait. Missing portraits retain the primary
image. There is no Cartesian
product of backgrounds, classes, symbols or forms for art generation.

The dossier exposes the profile and all group labels. Roster and battle
team selection can filter the configured dimensions, primary form and
alternate form (including no alternate). Import validation checks every
stored profile field against the approved module lists and subtype forms.
A legacy save without the field is not silently assigned new facts.

When the feature is enabled, local biography templates may use
`${origin_dream}`, `${memory_fragment}`, or names of authored group dimensions
as placeholders. The LLM receives only the fictional structured character
facts plus the normal existing biography inputs, never the numerical
stability resource or user-authored private journal notes. Journal notes
are handled separately; no note is read by this profile builder. The
model is directed to elaborate lore rather than create rules, new
statistics, abilities or changes to authored identities.

## Validation

Tests cover deterministic assignment, multiple name schemas, compatibility
and group exclusivity, pair-based synergy and cap behavior, invalid import
rejection and unchanged legacy behavior. Real FLUX/LLM inference is not
required to verify these deterministic features.
