# Worldbound Artstyle Rule Manager (Engine 1.18)

The rule manager is available in profile Settings and, independently, in the
pre-login Global Image Management screen. Selectors are loaded from installed
module metadata, not frontend module-specific lists. All existing presets,
legacy style preferences, LoRA selections and registered workflows remain
available.

## Modes and scope

| Mode | Future generations |
| --- | --- |
| Existing legacy settings | Preserve the previous resolver exactly. This is the upgrade default. |
| Module Defaults | Use each world's authored media, including subject-specific defaults; allow individual character choices. |
| Global Style with Exceptions | Choose a global style, then override it with matching module, affiliation, species, subtype, representation, class and category rules. |
| Uniform Global Style | Apply one style to the selected modules and image categories, deliberately suppressing ordinary local and individual rules within that scope. Outside it, use module defaults. Empty scope selections mean all. |
| Inherit installation artstyle policy | Explicitly opt a profile into the separate installation policy; its saved personal settings remain available when switching back. |

Use the special **Module default** in an exception rule to preserve a world's
original media under a global policy. For example, set global Photography,
add a Last Broadcast → Module default exception, and a Modern Horror →
Oil Painting exception. Module defaults are still faction-/form-sensitive.

## Deterministic precedence

An explicitly selected individual generation/test request takes precedence.
Within Uniform Global Style's active scope, the uniform selection applies
instead of ordinary rules. Otherwise the first matching layer is:

1. Individual character override;
2. Combined subject selectors (at least two of species, subtype, form,
   affiliation or class);
3. Species/subtype/form;
4. Faction or affiliation;
5. Class;
6. Module, followed by asset category;
7. Existing compatible module/category assignments;
8. Global default in Exceptions mode, then authored module default.

Equal levels use more subject conditions, then greater module/category
specificity, higher user-controlled numeric priority (-1000 through 1000),
and the stable lexicographically ascending rule ID. Disabled rules cannot
match. Rule names are display labels and do not determine precedence.

The rule manager changes *how* a visual subject is depicted, not its
game identity. Structured portraits retain their actual species, subtype,
manifestation, anatomy, clothing and features. Natural-animal, microform,
Last Broadcast and Carnival prompts also reject common contradictory humanizing
clauses in user style additions and assert the exact authored anatomy.
A realistic photograph may depict the original puppet as a puppet.
This is a prompt/graph contract, not a guarantee of how every external
model or LoRA will render a picture. Use a single test and adjust unsuitable
models or style guidance before queuing large batches.

## Custom presets

Create, edit, import and export artstyle JSON. Each preset can contain a name,
description, positive style prompt, optional negative prompt, compatible model
filenames, installed ComfyUI workflow profile, dimensions, steps, CFG/FLUX
Guidance, sampler, scheduler and optional LoRA chain with weights and triggers.
A prompt-only preset leaves existing FLUX settings in place. An unspecified
LoRA chain inherits the normal profile chain; an explicitly empty chain
selects no LoRAs. The independent generation configuration remains available.
Use relative model filenames and installed workflow IDs. Incompatible
models, parameters or graphs fail validation instead of silently substituting
a different model or workflow. Negative conditioning is available only if
the selected workflow supports it.

## Preview and single test

Choose a module and subject in the preview, including optional affiliation,
species, subtype, visual form and class. Signed-in players can select their
own saved character and save an individual character style. The preview
shows the actual selected style, responsible rule, active workflow, active
LoRAs/weights, composed positive prompt and optional negative prompt. It
runs the same composition and graph resolver as generation.

Generate one test image through the existing serial ComfyUI worker without
recruiting a character or spending any game resource. Test jobs are separate
from recruitment. Installation tests use only public module examples,
persist independently of any game profile, and never write canonical module
assets. Save a test for later download or explicitly discard it. Profile test
images are owner-scoped; an image already attached elsewhere in the profile
is not deleted when the test record is discarded.

## Existing pictures and regeneration

Saving a rule never queues a generation job. Existing images, previous
versions and manually uploaded art remain unchanged. The installation policy
determines canonical shared artwork generated by Global Image Management.
Profile-specific preferences create separate artwork variants instead of
overwriting other players' existing shared assets. Private portraits and
profile avatars remain scoped to their owners.

Targeted profile regeneration supports one character, selected characters,
all matching affiliation/species characters, selected asset categories or
an entire module. It defaults to generated existing images, excludes manual
uploads, and optionally includes missing assets. Both the targeted and
global manager show the count before confirmation; ETA is based on existing
timing samples when available. The confirmation token binds the exact
target set, current source pictures and generation settings. Durable queue
plans continue through the existing batch mechanism. Pending jobs use a
snapshot of their accepted configuration rather than live rule edits.

## Validation

Automated rule and graph tests and isolated HTTP tests with a separate
mock ComfyUI service exercise modes, precedence, typed metadata, frozen
snapshots, exact single-image generation, test save/discard, installation
versus profile scope, owner isolation, selective regeneration and preserving
the previous portrait. Mock generation does not establish real FLUX/GPU
inference performance or output quality. Use a configured local ComfyUI in
Live mode for that validation.
