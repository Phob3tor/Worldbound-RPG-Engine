# Department Headquarters, administrative challenges and handbook

These are optional, local systems for a module. Existing modules do not opt in automatically.

## Module authoring

- Reuse the standard `settlement` content key and `settlement` mechanics flag. Rooms use the usual bounded upgrade levels, staff capacity, explicit material/point costs, production rates, bonus caps, and prerequisites. Celestial Bureaucracy supplies 12 rooms × 5 levels; offline accrual is capped at 24 hours, no absence penalty. Room art uses the existing shared building assets.
- Optional `department_bureau` content and mechanics flag: `{"enabled":false,"work_orders":[]}` is the disabled form (absence also disables). A work order has an ID, name, description, room ID, department ID (existing reputation dimension), required room level and number of staff, office reputation (1–20), and reward `{"materials":{"material_id":2},"training":3,"promotion":1}`. All catalog references are validated. Capacity must be achievable at the required upgrade level. Up to 100 authored work orders. Work orders use actual active assigned recruits, confer a bounded service credit and a relationship event, award rewards once, and never require participation in paid or timed mechanics. Office reputation is a separate internal recognition score, calculated from completed work orders; ordinary department faction reputation from campaign and other eligible battles remains unchanged.
- The existing optional `operations` content and mechanics flags may now include `modes` (up to 12 explicit ID/name rows) and `process_routes:true` when `combat_rules.processes` is configured. Max 100 routes, each 2–8 stages. Per-route optional `team_max` 1–5, `escalation` 0–3 enemy levels per prior win (maximum +20, still capped at rank level), and `process_initial` object with workload 0–100, karma −10–10, approval 0–20. Existing operation defaults and prior state formats remain accepted.
- Stages may specify `rules` from the existing encounter regulation catalog, and `process_setup:{workload,karma,approval}` as a bounded minimum workload/karma adjustment/approval ceiling. Actual process state carries between phases. Use server-defined process objective kinds (applications executed, workload threshold, karma balance, approval threshold, appeals/audits, etc.) through existing `objectives`, `logic`, `allow_defeat` and `round_limit`. The current active objectives, not the handbook, always govern battle settlement. Administrative duel uses negotiation and caps the team at one. Endless Queue has finite waves per run and escalating difficulty on completed replays, not an infinite reward loop.
- The existing `compendium` mechanism records actual discoveries and achievement evidence. The bureau's handbook adds search/filter categories populated from the authored catalogs and actual profile state, including department, title, forms, regulation, equipment and regional entries. Additional regulations/forms/jurisdictions unlock by unique successful route clear. The mechanics are always visible in active encounters even if a handbook entry is locked.

## API

All endpoints require an authenticated account in a world opting into the corresponding feature.

- `GET /api/settlement`, existing assignment/upgrade/claim endpoints.
- `GET /api/department-bureau`: orders, readiness, staff, completion and office reputation.
- `POST /api/department-bureau/orders/{id}/complete`: checks actual room level and owned assigned staff, credits bounded materials/points and career/relationship credit once. Duplicate submissions return the existing completion without new reward.
- `GET /api/department-bureau/handbook`: current profile evidence and authored reference sections.
- `GET /api/operation-paths`, `POST /api/operation-paths/{id}/start|choose|battle|abandon`. Standard saved training battle rows run encounter phases, and only the path's first-clear reward is paid; no ordinary reward/progression duplicates.

Portable profiles retain the order completion and challenge records. Merging completed IDs is monotonic, not additive. Active route battle handles are not restored by a portable import. Account-specific state stays out of copied ComfyUI/LLM generation settings. No outside services are required.
