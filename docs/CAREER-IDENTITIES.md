# Optional personnel careers
A module may omit `career_identity` entirely or declare `{"enabled":false}`; existing worlds retain their ordinary roster, stat and progression behavior.

The Celestial Bureaucracy module uses four independent grouping dimensions for department, union, jurisdiction and preferred work. Its fictional employee dossier records tenure, four deterministic ratings (30–90), an employee number and a service career independent of character rarity. Employee numbers are the module's validated uppercase prefix plus the full persisted game UUID; recruitment and manual creation assign them server-side. A portable import clones the number using the newly allocated UUID. The original character and its number are unchanged.

Example `content/career_identity.json` (register as optional manifest content):
```json
{
  "enabled": true,
  "department_dimension": "department",
  "union_dimension": "union",
  "jurisdiction_dimension": "jurisdiction",
  "work_dimension": "workplace_specialty",
  "number_prefix": "EMP",
  "history_limit": 30,
  "career_bonus_cap": 0.05,
  "service_weights": {"level":2,"battle":1,"win":1,"mastery_tier":3,"work_order":4,"assignment":2},
  "career_stages": [
    {"id":"temporary","name":"Temporary Employee","required_service":0,"clearance":"Visitor","attribute_bonus":{},"qualification":"Basic filing","uniform_detail":"Simple unmarked identification seal"},
    {"id":"appointed","name":"Appointed Employee","required_service":5,"clearance":"Office access","attribute_bonus":{"intelligence":0.004},"qualification":"Independent filing","uniform_detail":"Small stamped office emblem"}
  ]
}
```
All four grouping IDs must exist and be distinct. Two to forty unique, increasing stages are supported; the first must start at zero and provide zero attribute bonus. The per-primary-attribute stage bonus is capped by the authored cap (maximum 6%); a stage can affect at most six registered attributes. Ratings are fictional narrative traits independent of species, union and rarity; no inferred real-world demographic effects. 

Celestial uses twelve stages through Eternal Administrator and a cumulative threshold of 260 service points. The score is 2×(level−1) + settled battles + wins + 3×mastery tier + 4×work orders + 2×assignments. Active, owned, non-archived personnel can claim a single eligible step using `POST /api/characters/{id}/career/promote`; no automatic promotion, wall-clock timers or retirement pressure. A trusted settlement handler may call `record_service(state, "work_order"|"assignment", amount=1)` once per completed activity, then persist the state atomically alongside the settlement. Ordinary combat counters are already included; do not double-count wins. Service and history are bounded and validated during portable import. 

The character dossier includes its current stage, qualification, clearance, service progress and ladder, four ratings and grouping labels. The roster and team picker expose the service stage filter; roster search includes employee code. Existing class/level/ability/equipment rules remain authoritative. Promotion attire is a textual prompt cue on optional future portrait regeneration, not an automatic overwrite or a promise of exact identity consistency. Portrait prompts never require readable employee codes. Biography prompts add the fictional personnel context but explicitly instruct the text model not to copy numeric codes into prose and not to change stats, careers or permissions. No real religious claims are intended.

The species/anatomy data supports paired personal names and strict local administrative mononyms. New genderless profiles may declare `portrait_pool_genderless:true` and `gender_weights:{"unspecified":1}`; a gender-specific recruitment token then excludes that profile rather than gendering an inanimate personification. The species data defines actual morphology, native equipment slots, locomotion, and concrete visual materials, so a living seal or document is not a human clerk by default.
