# Optional battle environment hazards (v1.7)

A world can declare `hazards` in its manifest content map. An environment is
resolved from the battle scene, not from an arbitrary client hazard choice.
Campaign, boss, raid stages, tower, bounty, rotating challenges, nemeses and crises use their
authored scenes; ordinary arena, training, scenario and survival use the
selected/saved scene. The environment is captured in the current battle
snapshot and retained across survival waves. Older worlds without `hazards`
continue using their previous scene behavior.

```json
{
  "definitions": {
    "storm": {
      "name": "Storm",
      "description": "Reduced accuracy while exposed.",
      "countermeasures": "Resistance, scouts and cleansing.",
      "status": "dust_blind",
      "duration": 2,
      "interval": 4,
      "resistance_type": "physical",
      "class_protection": {"scout": 0.35},
      "species_protection": {"synthetics": 0.15},
      "resource_penalty": 1,
      "damage_modifiers": {"electrical": 0.15, "fire": -0.15}
    }
  },
  "scenes": {"dust_road": "storm"}
}
```

All referenced IDs must exist in the module. Optional safe conditions may
contain only name, description and countermeasures; omitting the status
causes no periodic exposure. Status exposure is applied deterministically at
opening and every 3–8 rounds, before initiative selection; duration is 1–2
natural turns. Participants receive the same hazard rules, with independent
mitigation based on their individual state. An existing attacker-owned status
is not replaced or stacked with environmental exposure. Environmental status
damage has no character source and awards no character kill.

**Counterplay:** the protection score combines relevant damage
resistance (including equipment, ancestry and traits), general resistance,
typed resistance from active statuses, relevant status resistance, half
general status resistance, and optional authored class/species protection
(up to 0.5 each). Vulnerabilities reduce the score; it is clamped to 0–100%. At 60% or higher the exposure
is prevented; at 30% or higher it is shortened to one natural turn.
Temporary immunity prevents exposure; ordinary cleanse removes applied
negative statuses until the next scheduled pulse. An in-battle pulse never
stacks with itself. No additional actions, random sampling, permanent
mutation, character injury or real-world physical model is introduced.

Resource penalty, where configured, reduces natural AP and each available
resource's normal regeneration by at most one point while its environment
status is active. It cannot grant other resources or prevent standard
actions. Authored direct damage-type multipliers are limited to ±15%
and apply equally to both sides. Ashes uses them for Flooded Ruins only.

The Battle Setup screen previews conditions and estimated selected-team
protection before starting; fixed raid stages show each stage's condition.
The in-battle panel shows the condition, countermeasures, and unit
protection at the most recent pulse. The preview is read-only and ignores
client background selection for fixed encounters. Changing cosmetic
background artwork does not change the resolved condition.

Ashes of Humanity includes ten conditions across 36 scene IDs: Radiation
Zone, Dust Storm, Toxic Atmosphere, Extreme Heat, Extreme Cold, Spore
Infestation, Electromagnetic Storm, Flooded Ruins, Darkness, and Safe Zone.
