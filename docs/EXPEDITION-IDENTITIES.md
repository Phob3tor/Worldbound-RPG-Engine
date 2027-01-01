# Optional expedition identities and personal travel reports

An engine module may omit `expedition_identity` or set `{"enabled":false}`; its existing behavior and saves are unchanged. Enabled modules supply six independent authored grouping dimensions: expedition society, home origin, nationality or affiliation, cultural background, prior profession, education. The primary faction axis is reserved for anatomical species and subtype, while the separate society is used for reputation and team membership. Human origins use strict local name pools, fictional nonhuman origins use species-specific fictional names. Nationality/affiliation is abstracted for the alternate setting rather than a precise period passport. Origin, nationality and cultural background are always stat- and appearance-neutral; learned professions and education can gate ordinary trained traits but not class eligibility. No real human community is equated with an invented creature.

Example manifest content `content/expedition_identity.json`:

```json
{
 "enabled":true,
 "origin_dimension":"origin_region",
 "society_dimension":"expedition_society",
 "nationality_dimension":"nationality",
 "culture_dimension":"cultural_background",
 "profession_dimension":"pre_expedition_profession",
 "education_dimension":"education_background",
 "motivations":["Listen respectfully.","Share knowledge."],
 "convictions":["Discovery entails responsibility.","Curiosity matters more than prestige."],
 "fears":["Forgetting a question","Disappointing companions"],
 "hopes":["Write a journal.","Teach companions."],
 "mysteries":["An invented map fragment","No personal mystery recorded"],
 "story_enabled":true,
 "story_label":"Personal travel report",
 "story_context":"Original fictional pulp adventure. Every supernatural species, relic and lost civilization is invented. Respect real cultures. No instructions involving real-world artifacts."
}
```

All six grouping IDs must be distinct and present. Origin IDs must also exist in the appearance catalog. Human regional members may declare distinct strict name pools, and fictional species use ordinary species name-pool references. Each narrative list requires 2–300 unique strings of 1–500 characters. Five deterministic RNG domains select fictional motive, conviction, fear, hope and possible mystery; no discoveries, mechanical stats, powers, historic claims or relationships are invented by this state. Portable validation protects the immutable facts and canonical origin/name-pool association. The appearance editor cannot contradict the saved region. Local biography placeholders are `expedition_motivation`, `conviction`, `fear`, `hope`, `mystery`, `profession`, `education`, `society`, `nationality`, `cultural_background`. Biography regeneration can include the last twenty actual expedition milestones and bounded owned relationship facts, never fictional prior discoveries or private notes. The same background is available in portrait prompts, alongside optional `generation.society_visuals`; exact anatomy and morphology take precedence.

The expedition dossier exposes actual museum journal records for the selected owned character and allows a strictly fictional travel report. The existing `GET /api/characters/{id}/personal-story` and `POST /api/characters/{id}/personal-story/life` routes serve the report; no epilogue path or campaign gate is exposed. The existing local ComfyUI durable worker generates text on explicit request from up to fifty recorded events, background and bounded relationship context. No real artifact instructions, no invented achievements, no private notes, no automatic model requests on discovery. Failed retries retain older text. The report is stored separately from factual event records, with a fictional-interpretation label, and transfers through character-only import as prose, not actual new progress.

Trusted final settlement handlers call `record_journey(db,a,journey_id,members,region,success,discoveries=(),hazards=(),research=())` once after a successful expedition. It records a personal completion and bounded supplied observed event labels, and records one actual shared relationship outing using the existing relationship ledger. No extra rewards or model calls. Stable event IDs deduplicate repeated submissions; the caller commits these mutations atomically with settlement. Museum and research handlers use `record_discovery(db,a,event_id,participants,kind,label,region='')` with kinds `expedition_discovery`, `expedition_hazard`, `research_milestone`, `restoration_milestone` or `region_discovered` after real authored achievements. The relationship narrative reads only matching shared factual records, not generated lore. Global journal remains authoritative for profile discovery details.

## Cultural and historical scope

All persons are original fictional characters. The 33 human origin pools provide culturally coherent personal and family names in the engine's internationally rendered display order. Some pools use patronymic personal names rather than implying modern hereditary surnames (Ethiopian and Tamil context), and Java supports mononyms or complete personal name compounds. Chinese, Korean, Japanese and Vietnamese names retain distinct local name forms; transliteration is simplified for Latin-script UI, not a reconstruction of official legal documents. Origins such as West Africa (Yoruba background), Bengal or the Swahili coast identify one selected naming context, never claim to exhaust entire regions. The alternative setting abstracts historical nationality, migration, naming legislation and education access; visual skin, body and attire are independent from region. Nonhuman names are invented descriptive forms and never names of real peoples or religions.

Period checks and reference resources:
- [U.S. Social Security Administration, 1900s given names](https://www.ssa.gov/oact/babynames/decades/names1900s.html).
- [INSEE, French name records since 1900](https://www.insee.fr/fr/statistiques/8595130).
- [Meiji Yasuda, Japanese historical male names from 1912](https://www.meijiyasuda.co.jp/enjoy/ranking/year_men/boy.html) and [female names](https://www.meijiyasuda.co.jp/enjoy/ranking/year_men/girl.html).
- [IBGE, Brazilian names by birth period](https://www.ibge.gov.br/estatisticas/sociais/populacao/22827-censo-demografico-2022.html?edicao=44913&t=destaques).

The hand-authored local lists are period-inspired, not name-frequency reconstructions or historical person records. All lost civilizations, supernatural species, sites, artifacts and mysteries are explicitly fictional. No operational guidance about authentic archaeological objects is supplied.
