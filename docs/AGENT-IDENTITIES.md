# Optional agent dossiers and cover identities (Engine 1.12)

The Midnight Society uses the existing grouping, name, relationship,
costume-gallery and battle systems. All people, organizations, roles and
resources are fictional original game content. Nothing in the dossier,
portrait prompt, or cover system teaches actual impersonation, surveillance,
infiltration, credentials forgery, sabotage or other operational methods.

## Module authoring

Add `agent_identity` and `identity_rules` content files to the module manifest.
The former is optional, so existing worlds retain their original roster,
identity, artwork and combat behavior. The latter uses the existing
`identity_rules.json` schema with optional `"kind":"agent"`; the ordinary
hero presentation is unchanged when omitted.

Configure four distinct authored `groupings.json` dimensions:

- **Cultural origin**: a naming tradition and language pool, not a race or
  ability score. The validator rejects class restrictions, innate passives,
  resistances, aptitude or growth bonuses on this dimension.
- **Professional background**: eligible classes and bounded trained bonuses.
- **Loyalty profile**: fictional narrative organization relationship, also
  prohibited from assigning intrinsic combat modifiers or class restrictions.
- **Specialization**: compatible professional specialties.

In a species-less module, each primary faction's `name_pool` can reference
a valid default pool. The cultural dimension's own `name_pool` overrides that
selection. See the existing strict name-policy validator. Midnight Society
ships 20 cultural traditions, 20 former professions, six loyalty profiles,
six specializations, and over 1,000 curated given/family name entries.
Its separate deterministic codename allocator checks owner-local
collisions and rejects reserved aliases. No ancestry, gender, loyalty
category or appearance affects intelligence, loyalty ratings, natural
combat ability or ethics.

### Dossier schema

```json
{
  "enabled": true,
  "culture_dimension": "cultural_origin",
  "profession_dimension": "professional_background",
  "loyalty_dimension": "loyalty_profile",
  "specialization_dimension": "specialization",
  "culture_languages": {"a_culture": ["English", "French"]},
  "additional_languages": ["English", "French", "Spanish"],
  "cover_names": ["Robin Vale", "Clara Arden"],
  "starting_cover": "hotel_guest",
  "clearances": [{"level": 1, "name": "Restricted"}, {"level": 5, "name": "Confidential"}],
  "rank_titles": ["Operative", "Senior Operative"],
  "covers": [
    {
      "id": "hotel_guest",
      "name": "Hotel Guest",
      "description": "A fictional role in an abstract RPG encounter.",
      "classes": [],
      "unlock_level": 1,
      "mods": {"status_resistance": 0.025},
      "intel_bonus": 0,
      "influence_bonus": 0,
      "exposure_delta": -2,
      "mission_types": ["social", "general"],
      "equipment_tags": ["personal_accessory"],
      "abilities": [],
      "preset": "cover_hotel_guest"
    }
  ]
}
```

This example is abbreviated; all cultural members must have matching language
lists, and rank titles must cover the module's actual rank count. Profiles
store only deterministic ratings, known fictional language tags, optional
fictional cover name, unlocked cover IDs and selected cover. The numerical
ratings (loyalty, discretion, determination, analysis) are independently
seeded narrative metadata and do not adjust combat. Rank and clearance derive
from rank and level. The LLM sees approved fictional biography facts and
language labels, never personal user contacts, private notes, actual
operational data, or values it can alter.

### Cover limits and mission compatibility

- Up to 40 cover definitions per enabled module, each with a unique ID and
  unique existing cosmetic preset.
- Starting cover is universally compatible and unlocks at level 1.
- Other covers use authored compatible class lists and level thresholds.
  Unlocking is an explicit action; it does not spend premium currency, remove
  a recruit, delete gear or overwrite another cover. A sandbox class/level edit
  can temporarily disable an already learned cover but does not erase it.
- Allowlisted combat stats only, maximum six per cover, each within ±8%.
  Intel and Influence starting bonus each 0–2, Exposure delta −8 to +8.
  The engagement engine additionally caps combined team bonuses and exposure
  effects. Mismatching a cover to a mission type removes its cover modifiers
  and can increase exposure slightly; this never forces a loss.
- Each cover may expose up to two existing nonpassive skill IDs, but only
  those allowed for the selected character's class, rank and level are
  granted in combat. All usual costs, cooldowns and server-validated rules
  apply. The selected in-battle cover's special actions are snapshotted;
  an authored switch-cover ability can change them for that fight only.
- Equipment tags are compatible/recommended categories from the module's
  equipment catalog, displayed alongside the cover. They do not silently
  equip or delete items.
- Alternate cover images are optional costume variants stored in the existing
  private media gallery. Battle may display the matching cover's image;
  absent imagery falls back to original portrait. Generation never replaces
  the primary portrait automatically, and cosmetic variants do not change
  statistics. Text-to-image identity retention is best effort; reference
  image conditioning is not assumed.

### Entry points

Existing authenticated API:

- `GET /api/content` provides `agent_identity` catalog (covers, clearances,
  rank titles); `GET /api/characters/{id}` provides `agent_dossier`.
- `POST /api/characters/{id}/cover/unlock` and
  `POST /api/characters/{id}/cover/select` accept
  `{"cover_id":"hotel_guest"}`. Only an active owned recruit not currently
  reserved by an encounter/expedition/farming can be changed. Invalid,
  incompatible, locked or foreign identities do not gain mechanical effects.
- `GET /api/characters?cover=hotel_guest` and existing grouping filters apply
  before pagination. The team picker also allows selecting an already
  unlocked compatible cover before starting a mission.
- Cover artwork uses `POST /api/characters/{id}/costumes/generate` with
  `{"preset":"cover_hotel_guest","seed_mode":"original"}`. The usual private
  gallery owns the media, job retry, upload, selection and backup semantics.
- Dossier contact lists request the actual owner-scoped network character
  endpoint. No contact is inferred from real-world data.

Portable validation checks profile structure, deterministic ratings against
the seed, known languages/names and valid cover IDs, rather than importing
arbitrary modifiers. Existing private costume gallery images are exported
and remapped through the existing portable media system. Saved battles
retain their initial mechanics and cover state.
