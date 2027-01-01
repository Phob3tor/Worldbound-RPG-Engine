# Configurable facilities and fictional regional progress

The optional regional campaign is a game economy, not a reconstruction of actual military operations, strategic maps or methods. The module depicts fictional composite communities; abstract task completion is never a count of persons, suffering or persecution. Humanitarian events are one-time milestones, not repeatable farming targets.

## Facilities

The existing settlement content/mechanics key provides the validated facility system. The module supplies 12 facilities, each with five upgrade levels, distinct preferred class lists, explicit upgrade costs, material output, bounded bonuses and staffing capacity. Six starter facilities are available immediately. Staff assignments use real owned, active adult characters; conflicting battle/farm/expedition assignments are excluded through shared availability rules. Offline collection is capped at 24 hours; there are no absence penalties. Medical, teaching, relief, coordination and other support classes can gain ordinary experience from actual regional milestones without fighting.

## Optional generic regional campaign

The new optional manifest key and mechanics flag are both regional_campaign. Disabled example:

    {"enabled":false,"name":"Regional Campaign","regions":[],
    "campaign_effect":{"presence":0,"support":0,"stability":0,"network":0,"pressure":-1},
    "humanitarian_effect":{"presence":0,"support":0,"stability":0,"network":0,"pressure":-1},
    "income_interval_hours":24}

Regions contain unique IDs, names, descriptions, unique known scene references, normalized positions in a purely symbolic region diagram (0.05–0.95), prerequisite region IDs and threshold, existing faction/reputation ID, task definitions, stable infrastructure material output and income/recruit thresholds. Up to 50 regions and 500 total support tasks; the validator checks the acyclic route and confirms that a **noncombat-only task path reaches every gate**.

Each task has a unique ID, descriptive text, facility ID, level, required number of assigned members, explicit material cost, authored prior task IDs, boolean humanitarian designation, a bounded metric delta, and capped rewards for training/promotion/XP/reputation. Each staff member receives the fixed experience award once per task. The first successful settlement can record a personal milestone and a relationship event, but does not increment combat wins or kill counters. The existing faction economy has an optional capped regional_awards counter to legitimately award faction reputation and faction credits without pretending that civilian progress was a combat victory or satisfying combat contracts.

Presence, civilian support, supply stability, and network strength grow from 0 to 100. Occupation pressure declines from 100 to 0. Liberation progress is the rounded average of the four positive metrics and the inverse of pressure. Actual campaign wins contribute once by canonical authored mission ID; retries, failure, custom sandbox missions and practice outcomes do not count. Canonical humanitarian campaign missions are additionally protected by the existing arena first-success/replay checks and never become farm targets.

At an authored infrastructure threshold, the player may collect a small material bundle at most once per 24-hour interval; no unlimited offline accumulation or repeat aid is required. At a separate threshold, a single standard recruitment token can be claimed in progression mode, enabling another recruit through the ordinary profile flow. Sandbox already has unrestricted recruitment and only records the permit receipt. There are no microtransactions.

## API and profile protection

- GET /api/regional-campaign: authorized account's regions, derived metrics, readiness, staff, available materials and task/collection/recruitment receipts.
- POST /api/regional-campaign/tasks/{id}/complete: checks actual owned active facility staff, unlock prerequisites, material cost and exactly-once completion; no arbitrary client-supplied metrics, character experience or wallet values.
- POST /api/regional-campaign/regions/{id}/collect: stable infrastructure reward subject to unlock and server time cap.
- POST /api/regional-campaign/regions/{id}/recruit: one-time standard recruit permit.
- Existing /api/settlement endpoints remain the source of truth for facility upgrades/assignment.

The portable account record stores only completion/collection receipts; metrics are derived from validated catalog entries. Imports merge completion IDs by union, never by summing numeric progress; collection timestamps stay monotonic. Faction regional grants use bounded evidence counters. Private region state is stripped from generation job snapshots and art plans. Older worlds without the config retain their existing economy and routes unchanged.
