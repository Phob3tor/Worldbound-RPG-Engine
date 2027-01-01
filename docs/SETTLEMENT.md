# Optional settlement / base management

A module may opt into compact base management by supplying a validated
`settlement` content file and the `settlement` mechanic. Ashes of Humanity
uses a **Survivor Refuge** with 14 buildings. Previous worlds are not
changed: they have no settlement record, no new upkeep and no discounts.
This is not a city-building simulation.

## Managing the refuge

The Command Center, Salvage Yard, Water Station and Greenhouse start
built at level 1. They produce supplies such as scrap, metal, components,
water and food. Other buildings unlock through actual prerequisite levels.
Every upgrade consumes existing shared workshop materials, with authored
base costs scaled by the square of the new building level. Higher levels
increase hourly output and available worker slots. The 14 facilities are:

| Building | Purpose |
| --- | --- |
| Command Center | Expansion prerequisites, research data, coordination |
| Workshop | Components, metal, shorter existing crafting orders |
| Infirmary | Medical supplies |
| Salvage Yard | Scrap, metal and components |
| Water Station | Water |
| Greenhouse | Food and biomass |
| Power Station | Electronics and energy cells |
| Research Lab | Research data, rare alloys and faster crafting |
| Barracks | Food and discounted existing attribute training |
| Garage | Fuel and components, shorter existing expeditions |
| Communications Tower | Optional advanced expedition unlocks and shorter trips |
| Storage Facility | Components and production bonus |
| Defense Perimeter | Abstract resource safeguarding, scrap and production bonus |
| Trading Post | Electronics, fuel, rare alloys and production bonus |

There are no mandatory survival needs, attacks, resource consumption,
degradation or loss while offline. No building is needed to play the
regular campaign; the two additional routes `technology_recovery` and
`contaminated_zone_survey` may require Communications Tower levels 2 and 3.

## Workers and actual effects

A worker must be an owned active, non-enemy recruit not assigned elsewhere
or fighting/farming/on expedition. Capacity increases from 1 to 3 with
building level where allowed. Releasing a worker immediately makes them
available for existing gameplay. Workers assigned to the base cannot be
put into active combat, farm or expedition until released. Vehicle crew
preassignment can be planned, but the same worker cannot depart on an
expedition while assigned to the base.

A bounded efficiency score uses class compatibility, relative level,
the relevant primary attribute, trait effects, individual potential grade,
and building level. Every worker contributes at least 0.25, at most 1.0.
The combined hourly-rate multiplier from workers is 1 + 0.30 × summed
efficiency (capped at +65%). Building production bonuses are capped at
+35%. Rates are snapshotted at each state mutation, so training a worker
does not retroactively improve elapsed production; claim/reassignment
updates the rate for subsequent time. Class preferences are bonuses, not
hard role gates, so lower-power recruits remain useful.

The Workshop and Research Lab reduce existing crafting durations up to
25%; Garage and Communications Tower reduce expedition durations up to
25%; Barracks reduces existing attribute training costs up to 20%.
Duration discounts use rounded-up seconds and are snapshotted at order
creation/departure; saved timers cannot be modified by future building
upgrades. Training costs are rounded up and never become free unless the
original cost was zero. Existing non-settlement worlds receive zero
discount. The Defense Perimeter affects production only, not fictional
combat rules or actual attacks. Optional routes validate the building
requirement again on the server when launched.

## Server time and resource economy

A single account Entry of kind `settlement` owns building levels, worker
IDs, rate snapshots, pending materials, last server timestamp and a bounded
history. Integer micro-units retain partial hours. Each mutation first
accumulates from the prior server-clock snapshot, never more than the
configured 24 hours per unobserved interval; per-material pending storage
also has an absolute authored maximum bound. Backwards clocks do not earn
extra time. The GET view projects pending production without creating or
updating an Entry. Claim transactions transfer only whole material units
to the existing workshop wallet and debit exactly the credited amount
under the same shared economy lock. Full wallet overflow remains pending.
Immediate repeated claims cannot credit the same time twice. Upgrading or
changing assignment settles past production before setting future rates.

The system uses existing workshop material IDs (Ashes includes scrap,
metal, components, electronics, fuel, water, food, medical supplies,
research data, biomass, rare alloys and energy cells). All are normal game
resources consumed by authored recipes/upgrades or earned through existing
activities; no parallel cash balance is created.

## Module authoring and API

A settlement file declares enabled, name, description, offline_cap_hours
(1–72), and 1–40 buildings. Each has a stable ID, name, English art_prompt,
description, initial/max level (max 10), preferred_classes, one valid
assignment attribute, max assignment_capacity (0–3), base production
per level (known material ID -> units per hour), cost maps (materials,
training, promotion), requirements and effects. A prerequisite formula
`{base:1,every:2}` means required level = base + floor((targetLevel−1)/every);
every=0 is constant. Validation rejects unknown classes, attributes,
materials, unreachable/cyclic upgrades, free upgrades and invalid route
requirements. Shared asset catalogue key `building:<id>` obtains a
module-shared image; no duplicate generation is needed per account.

`GET /api/settlement` returns the full overview; `POST /upgrade` accepts
`{building}`, `POST /assign` accepts `{building,members}` (replace the full
worker list), `POST /claim` accepts `{}` or `{building}`. Mutations
are atomic and return an updated overview including last_action.

Profile ZIP export takes a read-only pending-stock snapshot at export
time. Import validates level chains, rates/stock bounds, ownership and
unique worker membership, rejects conflicts with active expeditions, and
remaps IDs to the destination profile. Restore into a fresh profile only;
restore resets the clock to import time, so archived elapsed intervals
are not granted again. Shared building art remains module-local.
Legacy database migration needs no new table.

## Verification

Focused tests exercise actual SQLite transactions, capped offline time,
immediate repeat claims, backwards clocks, class/attribute work scores,
assignment conflicts, upgrade costs, discount bounds, export snapshot,
worker ID remapping and duplicate import rejection. Actual ComfyUI
building assets use the existing shared asset pipeline and are tested
separately in mock mode.
