# Last Broadcast: productions, programme plan and VHS archive

This optional module system uses the existing finite journey, settlement,
relationship, character history, collection, image and profile-export systems.
No video, actual television episodes, music, advertising or external media
are generated or fetched. All broadcast titles, events, programme facts and
collections are fictional.

## Play

Open **Television Productions**. Choose one of twelve programme formats, a
fictional schedule slot and an available studio. Facilities are built and
upgraded in the existing settlement (Broadcast Station). The Production
Office is an available general-purpose fallback; genre-specific studios add
a bounded technical/authenticity benefit. Higher studio levels improve
technical quality and signal stability.

Select up to five distinct owned characters. At least one must remain a
performer; a separate subset of the selected party can be assigned as the
technical crew. Genre-appropriate performers, audience preferences, technical
specialists and authored traits influence outcomes. Characters assigned to
settlement work, a battle, another production or another incompatible activity
cannot simultaneously work on this production.

The nine phases are genre development, casting, technical assignments, studio
setup, preparation, recording, an unexpected event, airing and evaluation.
Every phase has at least one guaranteed, no-cost, modest choice. The server
determines availability, success and bounded progress from the immutable
fictional event, team, production supplies and seed; the interface shows the
actual chance and costs when available. Resources are abstract allocations for
one production, never real procedures or ingredients.

Completed shows have six deterministic 0–100 ratings (audience appeal,
technical quality, genre authenticity, entertainment value, originality and
signal stability), plus an average and a short authored review. Titles and
years come from original combinatorial pools. The local model cannot change
ratings, cost, progress, programme facts or outcomes. Shared appearances
contribute to the existing relationship and character chronology systems.

The programme plan is a collection of reusable presets grouped into eight
fictional slots (morning, daytime, afternoon, evening, prime time, late,
midnight and overnight). Slots provide genre preferences but never require
playing at an actual hour. Select any saved programme to restore its cast,
technical assignments, studio, slot and production resource allocation. An
interactive first clear unlocks bounded automation for that genre. Active
productions can be resumed on restart or cancelled without losing characters.

## VHS archive

Successful productions document a recovered original recording. The same
collection engine creates seeded facts, including title, genre, original year
(1975–1989), category, provenance, rarity, condition and research value. The recording also retains the source programme title linked to its production receipt.
The ten categories include VHS cassettes, lost episodes, pilot episodes,
archive footage, commercials, documentary programmes, aircheck recordings,
test patterns, interviews and special productions.

Under **VHS Archive**, research and restore recordings using existing workshop
materials and optional specialists. Fully researched recordings can be
catalogued and exhibited (five archive collections, each with five department
levels). Restoring an object never destroys it. Certain completed
restorations can alternatively unlock Lost Channel (from Cartoon Dimension,
Commercial City or Midnight Frequency) and Static Void (from Science
Laboratory or Music District); ordinary campaign-style prerequisites remain
available.

Generate a cover and short description using the existing durable ComfyUI
collection job. It uses an authored original tape-cover prompt containing
only the assigned facts and forbids existing artwork, real actors and logos.
Generation is optional; the ordinary archive remains usable without live AI.
A failed image/lore request preserves both the recording's facts and previous
completed media; manual retry resumes only the unfinished stage where
possible. Covers are compressed JPEG by default through the existing
generation settings.

## Module authoring

- content/broadcast_production.json: genre/region IDs (corresponding 1:1 with
  interactive journey regions), permissible studios (validated against
  settlement IDs), genre classes, 8 audience/slot profiles, title pools,
  production year range, genre-specific weighted archive category lists, and optional restoration unlock sources.
- content/expedition_journeys.json: 12 regions, 9 stages, 108 authored
  region/stage events, bounded supplies, per-choice costs and class/trait
  conditions. The shared validator verifies all references, legal caps and
  guaranteed fallback decisions.
- content/discovery_museum.json: 5 departments, 10 recording types, 6
  conditions and material costs.
- Prompts artifact_portrait, artifact_lore_system, artifact_lore_user
  govern individual cover/lore generation; production_year and genre
  are additional validated placeholders only on the enabled TV overlay.

Existing journey endpoints retain their meaning for older modules.
GET /api/journeys returns optional production metadata including
authoritative studio levels only when the production overlay is enabled.
POST /api/journeys, /api/journeys/prepare and /api/journeys/presets/save
accept the optional production object:
{"studio":"news_studio","slot":"morning","technical":[1]}.
Technical indices refer to the caller's selected ordered roster and are
validated to be distinct and to leave a performer. Studio levels and all
production outcomes are server-controlled. Seed and itinerary remain
private. Complete receipts are idempotent and active revisions reject stale
decisions. Saved and active data use the existing bounded profile archive
with deterministic replay validation and character ID remapping; no
schema migration or real-clock timer is required.

This overlay is gated by the module configuration and never touches other
worlds' records. The TV-specific visual and gameplay content is original.
