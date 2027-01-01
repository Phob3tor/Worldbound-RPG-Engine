# Optional personal backgrounds and fictional personal stories

A module may omit `personal_background` or use `{"enabled":false}`; this introduces no new required fields or mechanics in existing worlds. Enabled modules supply two independent grouping dimensions: cultural origin and pre-service profession. Every origin must exist in the appearance catalog and use a distinct strict local name pool; the primary faction remains separate. Origin cannot gate classes, abilities or traits and cannot grant stat, growth, passive or resistance effects. Profession can provide at most one authored aptitude point as a trained skill, and optional explicitly authored trait/ability eligibility may use profession independently. Neither origin nor gender implies talent, loyalty, politics, phenotype or moral character.

Example optional content:

```json
{
 "enabled":true,
 "origin_dimension":"origin_region",
 "profession_dimension":"prewar_profession",
 "convictions":["People deserve dignity.","Trust is earned."],
 "postwar_hopes":["Reopen a bookshop.","Resume studies."],
 "strengths":["Patient listener","Dependable colleague"],
 "vulnerabilities":["Finds it hard to ask for help","Misses ordinary routines"],
 "story_enabled":true,
 "epilogue_mission":"a_future_together",
 "story_label":"Personal life story",
 "epilogue_label":"Possible postwar epilogue",
 "story_context":"Original fictional adult character, historically inspired. No tactical procedures, real historical testimony, or invented atrocities."
}
```

All four narrative lists require 2–200 unique strings, each at most 500 characters. Independent deterministic RNG domains select immutable facts once during foundation; the state stores a version and the exact selected strings. Portable validation rejects altered facts, noncanonical origin/pool, and transient relationship prompts. The origin editor keeps the group-authoritative identity. Local biography placeholders are `prewar_profession`, `network`, `conviction`, `postwar_hope`, `strength`, and `vulnerability`. Optional portrait cues use `generation.network_visuals` and the profession as an ordinary period prop, not phenotype or learned combat skill.

The personal file includes fictional beliefs, strengths, vulnerabilities, future hopes and affiliation. Biography regeneration receives a bounded owner-scoped snapshot of actual relationship names and labels, never private journal entries, notes, identifiers or correspondence. Character-only imports don't transfer relationships from another profile. Keepsakes use descriptive, non-magical, explicitly invented item lore; item text cannot invent or change gameplay effects or claim actual owner history.

The existing chronicle records actual settled events. Modules may opt in to six additional kinds: `first_mission`, `humanitarian_service`, `support_assignment`, `international_cooperation`, `campaign_completed`, `personal_milestone`. Trusted settlement handlers may call `record_milestone(state,kind,event_id,label)` after an actual event and persist state in that transaction; stable IDs prevent duplicate entries. No model creates chronicle records.

Owner-only routes:
- `GET /api/characters/{id}/personal-story` reads existing story, queue status and epilogue unlock.
- `POST /api/characters/{id}/personal-story/life` requests a new fictional account from existing facts.
- `POST /api/characters/{id}/personal-story/epilogue` requires the authored final mission to be completed on that account; the result is a hypothetical future, not guaranteed history.
- Optional `{"language":"de"}` chooses one of five installed languages. The default is biography language.

Stories use the existing durable local ComfyUI text worker, bounded records (50), capped generated text (3000 characters), retries and optional template fallback. Explicit requests only; no automatic LLM calls during settlement. Previous narrative remains available if a retry fails. Saved prose is separate from events, validated in portable import and never reinterpreted as factual progress.

## Historical name and occupation references
The local pools are hand-curated, period-inspired personal names and surname forms combined independently into **fictional people**, not extracted individual resistance biographies, exact frequency models, or claims of historical accuracy for every name. Name and origin are independent of organizational membership. Linguistic spellings, diacritics and historically plausible gendered surname forms are retained where appropriate. Sources consulted for period checks and conventions:
- [INSEE, French first-name records from 1900](https://www.insee.fr/fr/statistiques/8595130), [French family-name data](https://www.insee.fr/fr/statistiques/3536630).
- [Statistics Norway, names back to 1880](https://www.ssb.no/en/befolkning/navn/statistikk/navn).
- [Meertens Institute (KNAW), Dutch historical name database](https://meertens.knaw.nl/meertens-collectie/nederlandse-voornamen-databank/).
- [Polish State Archive, Kalisz, historical personal names and occupations](https://www.kalisz.ap.gov.pl/wystawy-on-line/nadaje-ci-imie).
- [U.S. National Archives, 1940 census and employment context](https://www.archives.gov/publications/prologue/2012/spring/1940.html).

No real records are reproduced as character dossiers. Every belief, hope, trait vignette and generated recollection is original game fiction. The module distinguishes human dignity and fictional network membership from nationality; no dehumanization, operational guidance or entertainment based on historical suffering.
