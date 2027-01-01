# Species-aware portrait generation (1.4)

This is a declarative, optional extension, not a second portrait generator. It
keeps the existing image workflow, style profiles, LoRAs and account settings.
It does not rewrite a character's identity, progression or previously rendered
portrait. The engine is not an anatomy classifier: FLUX can still disregard
parts of even a well-formed prompt.

## Why this change?

Earlier portraits mixed global human appearance randomizers with a weak
late species label. A close head-and-shoulders framing could also hide
the identifying features of a winged or many-limbed creature. Species
identity now has explicit fields and an appropriate composition, before
the selected artstyle.

## Example

In `content/species.json`, under the existing primary affiliation key:

```json
{
  "species": "clockwork_guardian",
  "name": "Clockwork guardian",
  "allowed_classes": ["keeper", "sage"],
  "name_pool": "human",
  "nonbiological": true,
  "gender_weights": {"male": 48, "female": 48, "nonbinary": 4},
  "visual": {
    "anatomy": "Brass mechanical head, riveted plates, mechanical lens eyes.",
    "composition": "Centered portrait with the complete head and upper chassis.",
    "nonhumanoid": true,
    "genderless": true,
    "omit_traits": ["skin", "hairstyle", "hair_color"]
  },
  "subtypes": [{
    "id": "lantern_construct",
    "name": "Lantern construct",
    "weight": 1,
    "traits": "Clockwork body",
    "forms": [{"value": "open chassis", "weight": 1}],
    "form_visuals": {
      "open chassis": {"details": "Exposed gears under glowing lantern glass."}
    }
  }]
}
```

The form key must exactly match a declared manifestation's value. A visual
block can be attached to a species, a subtype, or a specific form. Its text
fields are `anatomy`, `details`, `composition`, `clothing`, `accessories`,
`environment`, `lighting` and `age_group`. The rendering layer merges
relevant anatomy/details and uses the most specific composition. It unions
`omit_traits` and filters ordinary appearance traits that conflict with
the species. `nonhumanoid` and `genderless` affect depiction, not stats.
`gender_weights` controls the ordinary random demographic choice for new
recruits; existing explicit overrides and stored states remain valid.
Authored appearance overrides must use keys from the module's appearance
definition. Avoid assigning hair, ordinary skin, or human eye anatomy to
a construct unless those are intentional traits of its particular form.

The versioned [species schema](schemas/species.schema.json) is a useful editing
reference. Run the server's strict module validator before distributing a module.

## Subject and style

Use neutral module prompt templates, e.g.:

```text
Portrait of $subject, class $archetype. $supernatural.
$traits. Fictional sci-fi setting, no lettering.
```

Write subject definitions in English even if the display name is translated.
Do not include unnecessary human body or facial instructions in a style
profile. Put art medium, color grading, tone, lighting or brushwork in the
style profile. LoRA trigger phrases are added separately; user-defined
styles and LoRAs can still affect results. Character portraits default to
256×256, but composition should preserve enough anatomy in that frame
(upper body, wider view, or full body as required).

The same subject composer is used for generated characters, portrait
regenerations and compatible reusable opponents. Existing art variants
remain selectable. Keep boss descriptions specific and visibly identifiable.

## Debugging

In **Settings → Generation Studio → FLUX test lab**, use Portrait subject to select a species, subtype, form and class,
inspect the resulting subject, style and LoRA segments, compare the legacy
and improved prompt, and use an explicit seed. Copy the full prompt or export
the mapped API workflow to inspect the actual ComfyUI node inputs. Credentials
and recognized sensitive workflow fields are redacted; do not put secrets
in a prompt. Test workflow output in real ComfyUI to judge visual success;
mock generation tests confirm data flow, not image quality.

Use **Roster → Regenerate character portraits** for selected, species, faction or all-roster targets; open the character dossier’s Edit panel for a single portrait. **Settings → Enemy portraits → Browse** offers selected and filtered reusable opponent/boss regeneration. Long plans are resumable from the Art Direction plan controls.

Select just the affected character or group of portraits rather than modifying
every asset. New images become active only on successful generation.
Use the preserved seed for like-for-like comparison where known; a new seed
can produce a different visual interpretation. Character facts, biography,
stats, and equipped gear do not change as a consequence of a portrait job.

Optional reusable opponent-pool flags: `portrait_pool_forms: true` enables subtype/form-specific deterministic pool keys with a legacy-key fallback. `portrait_pool_genderless: true` opts a genderless species into one canonical neutral presentation pool. `portrait_pool_legacy: false` omits redundant generic pool entries for a new world using subtype pools. The existing gender enum and old pool keys are retained unless a module explicitly opts in; neutral presentation does not change mechanical identity.
