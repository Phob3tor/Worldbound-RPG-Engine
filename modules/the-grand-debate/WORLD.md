# The Pursuit of Wisdom — authored world and encounters

The Grand Debate is an imagined version of ancient Greek philosophical culture,
not an archaeological reconstruction or an account of historical debates.
The scholars named in its campaign, dialogues and examinations are original
fictional characters. They are not meant to quote or impersonate actual ancient
philosophers. The educational reference catalogue is separate from the story and
abstract mechanics. A successful game resolution cannot establish that an actual
philosophical doctrine is true, or measure a person's real intelligence.

## Campaign

Ten linked chapters contain fifty missions and 161 distinct fixed opponent names.
The fictional academy is founded by Thaleia Meles and hosted by friends including
Diodoros Soter and Kallista Neris. Menon Aster returns as a respectful rival,
whose willingness to revise and share a question matters as much as his skill
in debate. The group begins with definitions and simple structured examples,
visits public forums, examines knowledge and observation, participates in the
civic assembly, discusses friendship and the good life, and finally attends the
Great Symposium. It records agreements and open questions rather than announcing
a historically correct conclusion.

All twenty philosophical topic identifiers occur in the campaign. Nine missions
use a cooperative symposium to reach a shared understanding with meaningful
contributions from both sides. Five other missions require a complete authored
argument chain rather than a conventional Resolve outcome. Other gatherings
feature audience, Evidence, Insight, Coherence, correction, fallacy-identification,
position-maintenance and speaker-participation goals, and two use a friendly
one-on-one dialectical format. The main campaign follows a linear sequence;
additional scholarly paths offer their own preparation and choices.

## Peaceful examinations and endgame

Sixteen principal locales and eight Philosophical Challenge settings have
distinct shared art scenes and bounded rule layers. There are sixteen leading
fictional scholars (eight Challenge examiners and eight Grand Symposium
speakers) and eight three-stage symposium routes. All 24 location scenes carry a validated default debate topic; authored campaign/path topic overrides take precedence. Formal raid stages are noncooperative symposium assessments with distinct topics, while designated cooperative symposia require contributions from both sides. HP thresholds and mechanics
inside the generic engine represent **Resolve and argument impact**, and phase
telegraphs refer to public examples, qualification, composure, reviewing support,
or knowledge rather than injury. In the nonviolent presentation, a concession
means withdrawing or revising a position, not harm to a person.

The Ascension of Reason is a finite 40-discussion tower with eight bands, no real
waiting requirement. Twelve Scholarly Journeys, sixteen recurring new-question
routes, daily/weekly academic assignments, login Distinctions and rotating
independent encounters use the established progression/reward systems. The
existing internal counter identifiers (such as damage or kills) are preserved for
portable progress/compatibility, with authored UI labels using argument impact,
concessions and composure. Private recruiting portraits and optional shared
image-pool assets preserve the distinct original humans and study backgrounds.

## Languages and reauthoring

Region, chapter, theme and mission titles support English, German, French,
Spanish and Italian. Extended narrative uses the documented English fallback.
The educational reference content and historical source attributions are
maintained separately; no game world dialogue is attributed to a real ancient
person.

Run `python scripts/author_debate_world.py` from the project root (with backend
dependencies installed) to regenerate just this module's world JSON. It reads
the authored current school, class, local name, rarity and gear catalogues and
writes its own campaign, speaker, symposium, world rule and encounter-layer files
plus the temporary language overlay. It never writes earlier worlds or stored
player data.
