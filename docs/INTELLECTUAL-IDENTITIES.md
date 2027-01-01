# Optional intellectual identities

A module can omit `intellectual_identity` or set `{"enabled":false}`; other worlds have no new state or UI. The enabled catalog links six distinct grouping dimensions to region, profession, philosophical interest, preferred method, specialization and prior academy. The primary faction is the independent philosophical school. The engine rejects class/species restrictions, passive/stat/aptitude/resistance modifiers and compatibility access rules attached to any of these six narrative dimensions. Generation uses the authored groups and strict regional name pools, never the text model for names. Local Greek-inspired personal names combine with geography or neutral household patronymics rather than modern surnames. All characters are original fiction, not a reconstruction of actual historical people.

Example optional config:

```json
{
  "enabled": true,
  "origin_dimension": "origin_region",
  "occupation_dimension": "professional_background",
  "interest_dimension": "interest",
  "method_dimension": "discussion_method",
  "specialization_dimension": "specialization",
  "academy_dimension": "academy_affiliation",
  "convictions": [
    "A claim should remain open to revision.",
    "Understanding grows through patient questions."
  ]
}
```

All six dimensions must exist, region IDs must also exist in appearance origin options, and each regional member requires a distinct strict local name pool. Authored convictions are unique 1–500 character strings (2–200 entries). Two are sampled deterministically from the character seed. They are fictional individual beliefs, not historical quotations or statements of proven philosophical doctrine. The state stores only its schema version and those two convictions. Portable import validates exact deterministic selections, canonical region, name-pool association and all group memberships. The appearance editor cannot contradict the assigned canonical region. No demographic or intellectual-profile effects are applied to stats, rarity or eligibility.

The dossier displays local beliefs and biography, region, profession, school, interests, method, specialization and background academy. Current mentors, students, publications and academy assignments are separate account-owned records fetched from `GET /api/academy/character/{id}`; these cannot be invented by generation or copied into another account through character-only state. School and profession contribute optional portrait composition cues only. LLM biographies receive only fictional character facts; biography regeneration additionally receives a bounded owner-checked snapshot of actual mentor/student/publication/relationship names and contexts, never private notes, game IDs or mechanics. This ephemeral job context is rejected as portable character state and not copied into the roster. Text must not claim historical authenticity, invent historical quotations, add gameplay attributes or claim actual intellectual merit.
