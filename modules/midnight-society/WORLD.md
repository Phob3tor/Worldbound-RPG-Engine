# Secrets Never Sleep — authored world and operations

Midnight Society is an original alternate-world 1960s–1970s thriller RPG.
All organisations, people, technology and operations are fictional.
Information, Influence, Exposure, cover, technical challenges, travel and
security are bounded game abstractions, not actionable real-world guidance.
No real people, famous character likenesses, commercial wagering or actual
surveillance/intrusion procedures are part of the authored world.

## The campaign

Ten linked chapters contain fifty missions and 161 authored opponent rows.
The campaign follows a disputed research exchange, a common funding record, an
international timetable, the arts sponsorship dispute, scientific oversight,
rival diplomatic positions and ultimately the Midnight Directorate's divided
board. It ends in an independent review rather than the eradication of a
particular identity or organisation.

Fourteen abstract goal types appear. Ordinary tactical victory remains a valid
alternative where indicated; eight negotiation encounters explicitly use
noncombat Influence/consensus and have a fixed turn cap. Protection, low Exposure,
survival, designated-leader, information collection, control, item confirmation
and technical score challenges give multiple approaches to victory. The main
campaign progresses linearly through its mission catalogue. Separate operation
paths allow preparation choices and later conditions to vary.

## Activities and travel

Sixteen primary locations plus eight Special Operations have distinct shared
background scenes and bounded encounter layers. The module supplies 16
individually named bosses (eight Special Operations and eight Critical Operation
leaders), eight three-stage raids, 40 Black File tower floors, twelve Classified
/ Counterintelligence / High Society / Black File paths, sixteen repeatable
disputed-file crises, twelve expedition routes, daily and weekly briefings,
login and achievement rewards.

Ten original or generic vehicles, seven crew roles and fifteen vehicle upgrades
use the pre-existing expedition fleet system. Eight routes use assigned crew and
a compatible vehicle; the remaining introductory routes use ordinary expeditions.
Travel rewards, risk, range/pace, mobility, crew capacity, reliability and
comfort/discretion are abstract bounded game values. There is no driving,
surveillance, technical-operation or vehicle-construction simulation.

The existing rival system advances a fictional rival's level, equipment, learned
abilities, adaptive resistance and allies over a bounded number of stages. An
optional evolutionary configuration also changes compatible fictional affiliation
and cover of the temporary rival copy deterministically. The original seed,
actual saved name, cultural background and identity are retained; player recruits
and equipment are never affected. The evolution is opt-in and disabled in earlier
worlds.

## localisation and artwork

All region, chapter and mission titles support English, German, French, Spanish
and Italian. Extended narrative uses the English fallback. The authored enemy
identities use preassigned compatible professions and cultural local-name pools.
The ordinary, detailed and compact shared-image workflow remains available;
individual cover portraits are optional.

## Reauthoring

Run `python scripts/author_midnight_world.py` from the project root (with backend
dependencies present). This reads the installed module's current class,
organisation, profession, name, rarity and equipment catalogs, writes this
module's own encounter content, and produces `.world-locales.json` for the
separate localization merge. There is no change to earlier world data.
