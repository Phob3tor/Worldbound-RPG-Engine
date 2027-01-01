# Natural-animal visual and narrative generation (v1.8)

A module can declare `prompts.subject_kind: "natural_animal"`. This selects
a generic natural-animal renderer instead of the legacy humanoid template.
Existing modules keep their previous prompt paths and settings. The module
must author an anatomy/taxon catalog, named variants, natural appearance
pools and positive anatomical descriptions. The optional module authoring
script `scripts/author_wild_visuals.py` reproduces Wild Dominion's 311
variant appearance pools after the core and world author scripts.

## Exact subject identity

The saved subtype selects the authoritative taxon, scientific name,
species/subspecies/breed, body plan, size, natural movement and habitats.
The life phase and selected natural habitat are used instead of technical
human years/height fields. Each portrait prompt starts with the exact
animal identity and its specific physical morphology, followed by
compatible individual markings, coat/plumage/scales/skin, natural eyes,
body condition, posture, framing and habitat. Irrelevant humanoid traits,
occupation, clothing and equipment are not injected. The stored mechanical
class is not a visual profession.

Optional `prompts.sex_anatomy` maps exact authored subtype IDs to three
bounded positive anatomical strings, with keys `male`, `female` and
`unspecified`. It allows visibly dimorphic species such as lions, mallards
and moose to retain the correct physical form rather than mixing male and
female features in one prompt. The selected natural-animal rendering is
the only native prompt for new Wild Dominion recruits; there is no
historical humanoid portrait to reconstruct as a legacy alternative.

## Art Direction, workflow settings and shared art

Five new optional rendering styles complement existing digital painting,
comic, 3D and other styles: Wildlife Photography (module default),
Cinematic Nature Photography, Naturalistic Illustration, Documentary
Photography, and Wildlife Comic Illustration. Default icons use
Naturalistic Illustration. Existing account settings, model filenames,
workflow profiles and LoRA chains are not rewritten. In natural-animal
modules, saved custom style/template additions are applied as rendering
guidance, not as replacements for the exact subject. Obvious contradictory
human-subject clauses are excluded from render guidance; an explicit
manual addition still preserves the authored animal. LoRA trigger words
remain in the actual workflow and a final anatomy reminder follows them.
A strongly conflicting LoRA can still produce imperfect output: inspect
the actual graph and generated image using the FLUX test lab.

Reusable portraits omit the combat class from their visual cache identity:
`pool:animal:{sex}:{group}:{subtype}:f-{form_hash}:{variant}`. Two visual
variants are planned for each exact taxon/phenotype/sex combination. The
catalog stores a legal class only to construct the normal RPG state.
Missing images may use the other seed variant of that exact key, never a
different breed or form. The existing campaign/boss-specific keys and
private character portraits remain distinct. Shared images, accepted
preview reuse, exact configuration fingerprints, ETA and selected
regeneration retain the existing asset-manager workflow. Asset generation
is optional; no other module's images are regenerated.

Optional prompt catalog `habitat_art` declares reusable habitat illustrations
as a dictionary of `[label, scene_id, description]`; selected scene IDs
must exist. `generation.module_logo_prompt` creates a square logo emblem,
and `generation.catalog_equipment_icons: true` creates symbolic catalog
adaptation icons. Wild Dominion supplies habitat illustrations, a cover
and logo, all core status/class/ability/token/group/resource assets and
safe abstract natural adaptation emblems. Equipment portrait prompts treat
adaptations as symbolic natural characteristics, not unattached anatomical
parts, surgical objects, weapons or clothing.

## Local text generation

Animal biographies receive only authorized taxon/anatomical/appearance,
habitat, life phase, fixed personality/traits and assigned name facts.
No apparent human numerical age, profession, political affiliation or
mechanical rank/stat data is requested. The engine retains the existing
name and fixed personality, generates its own factual description, clears
invented speech/alias/gameplay specialization, and asks the LLM only for
natural behavior and fictional experiences. The validation path rejects
obvious incompatible animal identity/anatomy or inappropriate human
concepts, retries structured output and optionally falls back to local
naturalistic prose. This is conservative lexical validation, not a
guarantee that a language model understands all biology or every language.
English fallback descriptions preserve detailed authored anatomical
features; localized fallbacks preserve the exact taxon/scientific identity
and local-language narrative. The user's global model and inference
preferences remain untouched.

## Testing and hardware limits

The mock produces a labeled procedural animal silhouette, habitat
placeholder or symbolic emblem (not a real generated animal). Its job
metadata and exact submitted prompt can prove that the correct subtype,
breed, style, workflow and seed traveled through the engine; it cannot
prove FLUX visual fidelity, anatomy consistency or real LLM fluency.
Representative live RTX 4090 generation, especially small arthropods,
birds, snakes, dimorphic species, unusual coat patterns and LoRA-heavy
styles, remains the appropriate hardware validation. No real user's pet
identity or image is used.
