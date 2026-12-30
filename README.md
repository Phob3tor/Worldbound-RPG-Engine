<div align="center">

# Worldbound RPG Engine

**Build your roster. Master your world. Make it your own.**

A self-hosted, modular collectible RPG engine featuring tactical turn-based combat, deep character progression, five distinct game worlds, and optional local AI-powered artwork and storytelling.

**Version 1.3.0 · Divine Ascension**

[Features](#features) · [Game Worlds](#game-worlds) · [Getting Started](#getting-started) · [Local AI](#local-ai-with-comfyui) · [Modding](#create-your-own-world) · [Documentation](#documentation)

</div>

![Worldbound – World Selection](docs/world-selection.png)

---

## Overview

Worldbound RPG Engine is a browser-based collectible role-playing game framework designed for players who enjoy building powerful teams, experimenting with character synergies, collecting equipment, and progressing through challenging encounters.

Originally developed as **Underworld Dynasty**, the project grew into a reusable, data-driven engine. The rules, content, visual identity, names, and generation prompts of each setting are defined in separate world modules. This allows different genres to share one combat and progression system without forcing them to share the same characters, character classes, lore, or economy.

Worldbound runs on your own machine. There are no mandatory cloud AI services, advertisements, real-money purchases, or external game servers. The optional ComfyUI integration generates character portraits, biographies, equipment illustrations, enemy portraits, icons and environments using models hosted on your own hardware.

You can also play without a GPU using the deterministic mock generation mode. It is intended for testing and gameplay with placeholder artwork and text.

## Features

### Character collection and progression

- Recruit unique characters across multiple rarity ranks with module-defined recruitment tokens and probabilities.
- Choose between **Progression** and **Sandbox** when creating an account.
- Build a roster with distinct classes, factions, nations, species, or other setting-specific affiliations.
- Discover class- and faction-restricted abilities and equipment; experiment with compatible builds.
- Level up characters, train attributes, improve skills, unlock talents, advance mastery, and promote characters.
- Use branching talent graphs with prerequisites, multiple trees, exclusive choices and bounded bonuses.
- Explore character relationships, backgrounds, appearance, biographies and personal artwork.
- Filter and sort the roster and battle-selection list; organize favorite, locked and archived characters.
- Inspect available training and promotion points directly in a character's detail view, with balances updating after upgrades.

### Tactical combat

- Turn-based battles with action points, initiative, target selection and configurable AI tactics.
- Build teams around distinct roles, complementary abilities and faction synergies.
- Module-defined damage types, resistances, buffs, debuffs and status effects.
- Optional secondary combat resources, resource costs and recovery.
- Summoned units with independent actions, durations and limits.
- Multi-stage boss and raid encounters, encounter-specific rules, and combat reports.
- Animated visual effects for abilities and combat events.
- Manual combat, Auto-Battle and resource-limited Auto-Farming in Progression mode.

Game outcomes, rewards, statistics and character progression are calculated by the engine on the server. AI-generated biographies do not determine combat statistics, rarity, ability eligibility or loot.

### Campaigns and endgame

| Mode | Purpose |
| --- | --- |
| Campaign | Advance through authored chapters, encounters and story missions. |
| Arena | Test different team builds against opposing squads. |
| Survival | Face successive encounters and manage attrition. |
| Training | Experiment with characters and mechanics without ordinary progression rewards. |
| Dungeons | Challenge themed encounters and bosses for specialized rewards. |
| Raids | Face multi-stage encounters with demanding team compositions. |
| Tower | Progress through increasingly challenging floors. |
| Bounties and challenges | Complete targeted, daily and weekly objectives. |
| Expeditions | Send characters on timed assignments for rewards. |

Availability, encounter definitions, objectives and reward tables depend on the selected world.

### Equipment, crafting and economy

- Variable equipment slots, item categories, rarities, sets and randomized properties.
- Equipment restrictions based on class, faction, ancestry or other module-defined criteria.
- Slot occupancy rules, including two-handed equipment where applicable.
- Materials, crafting recipes, workshops, crafting queues and item dismantling.
- Equipment sockets, socket components, enchantments and upgrade systems.
- Inventory management and equipment comparisons.
- Progression rewards from battles, contracts, achievements, login rewards and expeditions.
- Market and token economy, with reward and drop rates controlled by the active module.

**Progression** provides a traditional collectible RPG experience: the standard starting reward is ten Standard recruitment tokens; further tokens and resources must be earned. **Sandbox** removes many resource restrictions so players can explore builds, test content and experiment freely.

Both modes use virtual in-game rewards only. There are no purchases, paid pulls or cash-out mechanics.

### Local AI generation

- Character portraits and biographies
- Equipment artwork and descriptions
- Enemy and boss portraits
- Mission, dungeon, raid and environmental backgrounds
- Token, currency, ability, class, faction and other icons
- Module covers and personal profile pictures
- Per-world art direction, configurable FLUX workflows, LoRA management and an expanded local LLM configuration
- Persistent generation queues and non-destructive image variants

AI integration is optional. See [Local AI with ComfyUI](#local-ai-with-comfyui).

## Game Worlds

Worldbound 1.3.0 includes five distinct, playable modules. Each world defines its own identity, visual theme, roster, naming conventions, content and gameplay variations.

| World | Setting | Classes | Abilities | Campaign missions |
| --- | --- | ---: | ---: | ---: |
| [Underworld Dynasty](modules/underworld-dynasty/) | Urban noir and criminal syndicates | 12 | 200 | 23 |
| [Modern Horror](modules/modern-horror/) | Supernatural horror and the world beyond the veil | 12 | 200 | 27 |
| [Arena of Empires](modules/arena-of-empires/) | Ancient civilizations and historical-inspired conflict | 14 | 244 | 27 |
| [Arcane Realms](modules/arcane-realms/) | High fantasy, magic and mythical creatures | 20 | 350 | 36 |
| [Legends of Olympus](modules/legends-of-olympus/) | Greek mythology and sword-and-sandal adventure | 18 | 338 | 35 |
| **Total** | **5 worlds** | **76** | **1,332** | **148** |

These are authored content definitions included in the release, rather than a count of individual possible AI-generated characters.

### Underworld Dynasty

<img src="modules/underworld-dynasty/assets/preview.svg" alt="Underworld Dynasty module artwork" width="640">

The original setting that started the Worldbound project. Recruit specialists from eight factions, build a crew with complementary roles, and navigate an urban-noir campaign through criminal organizations, backstreets and dangerous contracts.

- 12 classes and 200 abilities
- 8 factions
- 7 campaign chapters with 23 missions
- The original progression, recruitment and equipment experience

### Modern Horror

<img src="modules/modern-horror/assets/preview.svg" alt="Modern Horror module artwork" width="640">

Explore Vesperbridge and the strange world behind the veil. Bring together characters from different supernatural groupings, species and subtypes as you face paranormal threats.

- 12 classes, 200 abilities and 8 groupings
- 9 campaign chapters with 27 missions
- 9 bosses and 6 raids
- Horror-specific enemies, abilities, lore, visual identity and encounter rules

### Arena of Empires

<img src="modules/arena-of-empires/assets/preview.svg" alt="Arena of Empires module artwork" width="640">

Assemble champions from twelve ancient nations, with culturally appropriate name pools, distinct equipment rules and a bronze-and-sandstone aesthetic. A historical-inspired setting, not a historically exact simulation.

- 14 classes, 244 abilities and 12 nations
- 9 campaign chapters with 27 missions
- 9 bosses and 6 raids
- Fame, branching talent graphs and variable equipment slots

### Arcane Realms

<img src="modules/arcane-realms/assets/preview.svg" alt="Arcane Realms module artwork" width="640">

Enter Eldervale, a high-fantasy world built around magical cultures, distinct ancestries, elaborate talent builds, summons and powerful enchanted equipment.

- 16 peoples and 20 classes
- 350 abilities, 42 status effects and 14 damage types
- 12 campaign chapters with 36 missions
- 12 dungeon bosses, 7 raids and 40 tower floors
- Secondary magical resources, summons, crafting, socketing and enchantments

### Legends of Olympus

<img src="modules/legends-of-olympus/assets/preview.svg" alt="Legends of Olympus module artwork" width="640">

The fifth world, introduced in version 1.3.0. Recruit mortal and mythic champions, explore the Aegean and the underworld, and seek the favor of divine patrons in an original adventure inspired by Greek mythology.

- 16 ancestries, 18 classes and 338 active/passive abilities
- 16 divine patrons with persistent Divine Favor progression
- 45 status effects, 12 damage types, 6 combat resources and 14 summons
- 34 talent trees
- 7 campaign chapters, 35 missions and 133 named enemies
- 12 dungeon bosses, 7 raids, 40 tower floors and 7 expeditions
- 12 equipment slots, 78 gear base types, 70 catalog items, 57 equipment sets, 38 materials and 54 recipes

The patron system is an optional engine mechanic. Future modules can use the same structure for gods, mentors, guilds, orders or other forms of long-term affinity, without introducing Greek-specific rules into the engine itself.

See the [Olympus module guide](modules/legends-of-olympus/README.md) and [patron system documentation](docs/PATRONS.md).

## Getting Started

### Requirements

| Requirement | Game only | Local AI |
| --- | --- | --- |
| Host OS | Linux or Windows with Linux containers | Linux or Windows with Linux containers |
| Docker and Compose v2 | Required | Required for managed deployment |
| Python 3.10+ on host | Only for installer scripts | Required for installer scripts |
| NVIDIA GPU | Not required | Recommended for live generation; required by the managed GPU deployment |
| Internet access | Initial build/dependency download | Initial model and dependency downloads |
| AI model files | Not required in Mock mode | Required for selected workflows |

For Windows, use Docker Desktop with WSL2 and Linux containers. For the managed GPU deployment, configure a compatible NVIDIA driver and Docker's GPU support before launching the installer. On Linux, NVIDIA Container Toolkit must already be configured.

### Option 1: Standard Docker installation

Download or clone the repository contents, then open a terminal in the project root (the directory containing `docker-compose.yml`).

**Linux**

```bash
cp .env.example .env
docker compose up -d --build
```

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
docker compose up -d --build
```

Open the application at:

**[http://localhost:61984](http://localhost:61984)**

1. Select the world you wish to play.
2. Register a local account with a username and password.
3. Choose Progression or Sandbox mode.
4. Open Settings and configure Mock or Live ComfyUI generation.
5. Recruit your first characters and assemble a team.

Each account belongs to a single world. To try another world, create a separate account for it. Profiles and their progression are stored independently.

The initial Docker build downloads base images and dependencies. Once installed, the game can operate offline. Live AI generation also stays local when all required models and dependencies are available.

### Option 2: Automated installer

Version 1.3.0 includes deployment utilities for both Linux and Windows. The installer supports four modes:

| Mode | Description |
| --- | --- |
| `mock` | Engine and deterministic mock generation; no models or GPU required. |
| `external` | Engine connected to a separately installed ComfyUI instance. |
| `existing` | Engine and managed ComfyUI container using an existing model directory. |
| `complete` | Engine, managed ComfyUI and the selected downloadable model set. |

Review the proposed download sizes, model sources, licenses and hardware profile before downloading anything.

**Linux**

```bash
# Preview a complete installation before making changes.
bash install.sh --mode complete --hardware enthusiast --plan

# Install with local AI for a suitable 24 GB GPU.
bash install.sh --mode complete --hardware enthusiast

# Alternatively, connect to an existing ComfyUI server.
bash install.sh --mode external --external-url http://host.docker.internal:8188

# Or use existing model files with managed ComfyUI.
bash install.sh --mode existing --hardware enthusiast --models-dir /path/to/ComfyUI/models

# Alternatively, install without AI models.
bash install.sh --mode mock
```

**Windows PowerShell**

```powershell
.\install.ps1 --mode complete --hardware enthusiast --plan
.\install.ps1 --mode complete --hardware enthusiast
# Alternatively:
.\install.ps1 --mode mock
```

The Python entry point `deployment/manage.py` is available if script execution is restricted; there is no need to change Windows execution policy just for this project.

The installer creates the selected Docker configuration, checks prerequisites, verifies model downloads against the recorded file size and SHA-256 checksum, and runs an integration test. It does not silently install drivers, elevate privileges, change the firewall or expose ComfyUI to the internet.

See the [full deployment guide](docs/DEPLOYMENT.en.md) for all modes, hardware profiles, model variants, troubleshooting and recovery commands.

> [!NOTE]
> The managed CUDA Docker installation and Windows script execution still require verification on real target hardware. The released installation scripts and integration paths were tested with a separate mock backend; no real GPU inference was run in the development environment.

### Configuration

The most relevant options in `.env` are:

| Variable | Default | Description |
| --- | --- | --- |
| `UD_PORT` | `61984` | Host port for the game. |
| `UD_BIND` | `127.0.0.1` | Bind address; loopback by default. |
| `UD_SETUP_KEY` | Empty | Optional setup key. |
| `UD_ALLOW_REGISTRATION` | `true` | Allow account registration. |
| `UD_SECURE_COOKIE` | `false` | Enable secure cookies when using HTTPS. |
| `UD_ALLOW_CUSTOM_COMFY_HOSTS` | `true` | Permit custom ComfyUI host configurations. |

The default setup is designed for local or trusted private use. Do not expose the database, ComfyUI, or the game directly to an untrusted public network. If you choose a different bind address, review your firewall, access controls, registration settings and HTTPS configuration. The optional GPU service is separate from the game service.

## Local AI with ComfyUI

Worldbound does not depend on a hosted LLM API or a separate llama.cpp server. Image and text generation are performed through ComfyUI workflows. The browser communicates with the game engine; the engine manages generation jobs and receives their outputs from ComfyUI.

### Connect an existing ComfyUI installation

If ComfyUI runs on the same host as Docker, the engine can ordinarily reach it at:

```text
http://host.docker.internal:8188
```

On Linux, start ComfyUI with a listen address accessible to the Docker host gateway, and restrict access to your trusted local network. The game's Compose file includes the host-gateway mapping. Do not expose the ComfyUI endpoint publicly.

For the optional bundled text node, copy the folder `comfy_custom_nodes/underworld_text` into your ComfyUI `custom_nodes/` directory, install its documented dependencies in the **ComfyUI Python environment**, and restart ComfyUI. The managed installation handles this configuration.

In Settings, set generation to Live, choose compatible workflows and local model files, test the connection, and generate a sample image and biography before starting a large batch.

### Image generation

Built-in FLUX workflow profiles include:

- GGUF diffusion models with separate text encoders and VAE.
- FP8 all-in-one checkpoints.
- FP8 split diffusion workflows with separate encoders.
- Custom mapped API graphs and existing compatible LoRA workflow profiles.

FLUX GGUF diffusion files belong under `ComfyUI/models/unet/`; text encoders and VAEs use the corresponding model directories. Exact model files and supported loaders depend on the selected workflow.

The image laboratory exposes model selection, sampler, scheduler, step count, CFG, FLUX guidance where supported, denoise, image dimensions, seed handling, format and other mapped workflow parameters.

The **LoRA Manager** supports ordered LoRA chains, model and CLIP strength, trigger words, presets and optional scopes for specific worlds, styles or asset categories. Compatibility depends on the selected model, loader and installed custom nodes; always test a LoRA chain before generating an entire asset library.

### Art Direction

Customize how the same world is rendered without changing its gameplay or narrative identity.

- **22 built-in art styles**, including photographic, painted, graphic novel, anime, pixel art and historical-inspired media.
- Custom style profiles with editing, duplication, favorites and import/export.
- Defaults for each world, with account, asset category and job-level overrides.
- Separate module content prompts and visual style instructions.
- Prompt previews and test generations before submitting large queues.
- Non-destructive style switching and a persistent batch regeneration plan.
- Image history that allows previous variants to be selected again.

Worldbound maintains centered-object prompt instructions for suitable icons and items, although the actual composition is determined by the image model. JPEG compression is available to keep storage use low; PNG and WebP are supported for suitable use cases.

Changing the selected style does not immediately overwrite existing images. Regeneration produces new variants, activating them only after a successful result. Existing manual uploads are skipped by the master regeneration plan. You can pause, resume or cancel waiting work; an active request may finish.

### Local text generation

The optional Transformers-based ComfyUI node supports compatible GGUF models and native local Safetensors model directories. The latter can avoid the GGUF weight-dequantization step.

The LLM configuration includes prompt templates, presets, generation settings, context length, maximum tokens, temperature, sampling controls, structured output validation and bounded retry options. The text laboratory provides a way to test prompts and inspect model responses without recruiting a character.

Character names are selected by the engine from curated, module-specific name pools. The local LLM receives the assigned identity and game facts and expands them into narrative content.

### Workflow and GPU considerations

- Model weights are not included in the repository or release archives.
- The installer offers several hardware profiles, including 8, 12, 16, 24 and 32+ GB VRAM starting points. These are recommendations, not guaranteed compatibility or performance.
- Transformers may dequantize GGUF text model weights to FP16/BF16; a smaller GGUF file does not necessarily mean lower inference VRAM.
- Image and text jobs are serialized by the engine to avoid uncontrolled GPU concurrency.
- Workflows must reference installed, compatible model files and nodes. Edit API workflows in `workflows/`, then update the corresponding logical mappings where necessary.
- Keep older images and backups before extensive style experiments. Generated variants require additional storage.

**Further reading:** [Deployment](docs/DEPLOYMENT.en.md) · [Art Direction](docs/ART-DIRECTION.md) · [FLUX and LoRA](docs/FLUX-LORA.md) · [Local LLM](docs/LLM-SETTINGS.md)

## Architecture

Worldbound uses a conventional web application architecture rather than a 3D game engine. The frontend renders the UI, character visuals and combat effects; the server controls game rules and persistent state.

```mermaid
flowchart TD
    Player["Browser / Player"] --> UI["React + TypeScript frontend"]
    UI --> API["FastAPI game backend"]
    API --> DB[("SQLite: accounts, characters, battles, inventory")]
    API --> Modules["Declarative world modules"]
    API --> Queue["Persistent generation worker"]
    Queue --> Comfy["Local ComfyUI or Mock"]
    Comfy --> Queue
    Queue --> Private["Account-specific media"]
    Queue --> Shared["Shared module artwork"]
```

### Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Lucide, Recharts |
| Backend | Python 3.12 in the game container, FastAPI, Uvicorn, Pydantic |
| Persistence | SQLite, SQLAlchemy, Alembic migrations |
| Authentication | Local accounts with Argon2-based password hashing |
| Asset processing | Pillow, local file storage, image encoding and thumbnails |
| AI integration | ComfyUI API workflows, optional local Transformers custom node |
| Distribution | Docker Compose, optional Linux and Windows deployment scripts |

### Repository layout

```text
worldbound-rpg-engine/
├── backend/                  # API, combat, progression, modules and queues
├── frontend/                 # React / TypeScript web application
├── modules/                  # Five installed world modules
├── module-template/          # Example module for new worlds
├── workflows/                # ComfyUI API/editor graphs and mappings
├── comfy_custom_nodes/       # Optional local text generation node
├── deployment/               # Installer, GPU image and model catalog
├── migrations/               # Database migrations
├── scripts/                  # Validation and development utilities
├── tests/                    # Automated and integration tests
├── docs/                     # Documentation, schemas and test reports
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── README.md
```

World modules are validated when the engine starts. Changes to a module's theme, classes, abilities, names, lore and other supported definitions do not require new Python or JavaScript code. The module format is declarative; it does not execute arbitrary plugin code provided by a module.

## Create Your Own World

One of Worldbound's central design goals is to allow radically different settings without maintaining separate codebases.

The included [Lantern Frontier template](module-template/lantern-frontier/) demonstrates the module structure. It is an example, not a complete campaign. Start by copying the template into a new directory within `modules/`.

A module can define:

| Category | Examples |
| --- | --- |
| Metadata and theme | Module ID, title, version, cover, colors, theme and localization |
| Characters | Classes, factions, ancestries, appearance and culturally appropriate names |
| Mechanics | Attributes, rarity, damage types, statuses, abilities, talent graphs, resources, summons and patron affinities |
| Progression | Level rules, tokens, drop tables, character eligibility and team synergies |
| Equipment | Slots, item bases, sets, crafting, materials, sockets and enchantments |
| Encounters | Campaigns, opponents, bosses, raids, tower floors and expeditions |
| Generation | World-specific text/image prompts, style defaults and workflow settings |

The manifest references supported JSON content, local assets, name lists and prompts. Keep identifiers stable: changing an existing class, ability, equipment or mission ID can break compatibility with older saves.

Validate installed modules using the project's Python environment:

```bash
PYTHONPATH=backend python scripts/validate_modules.py
```

After adding a valid module folder, restart the game service:

```bash
docker compose restart game
```

A new world does not require rebuilding the application image when it uses already-supported declarative mechanics. New executable mechanics, unsupported effect types, or arbitrary new rule systems require engine development.

Read the [modding guide](docs/MODDING.de.md), [module template documentation](module-template/README.de.md), and [JSON schemas](docs/schemas/) for implementation details.

## Data, Privacy and Backups

Worldbound stores accounts, characters, progression, inventory and player configuration locally. Shared and private artwork use different storage locations:

| Location | Contents |
| --- | --- |
| Docker volume `underworld-data` | Persistent database, accounts, private media, saves and profile settings |
| `modules/<module-id>/assets/generated/` | Shared generated module artwork, such as reusable icons, opponents and backgrounds |
| `modules/` | World definitions, authored assets, custom modules and shared media |
| `workflows/` | ComfyUI workflow definitions and logical input mappings |
| `.env` | Local deployment configuration |
| Configured ComfyUI model directory | AI model weights, downloaded separately |

Private character portraits, individual equipment images, profile avatars and user uploads remain account-specific. Reusable world images can be shared across accounts in the same module. Variant selection and visual preferences remain profile-specific.

Portable profile exports can transfer supported player data between compatible installations. They do not replace a full instance backup of the database, modules, workflows and shared artwork.

### Updating from Worldbound 1.2.x

1. Stop the game service and back up your existing database/volume, module folders, workflows and `.env`.
2. Apply the 1.3.0 update files to the existing project directory, reviewing any personally modified module or workflow definitions.
3. Start the new engine using `docker compose up -d --build`.
4. Verify your existing accounts, rosters and game progress before generating new assets.

The database migration creates a consistent SQLite backup before the schema change. Existing world IDs, accounts and settings are preserved by the normal upgrade path.

> [!WARNING]
> Do not run `docker compose down -v` as part of a routine update. The `-v` flag removes named volumes and can permanently delete saved game data. For rollback, restore the previous application version **and** the corresponding pre-update backup together.

See [Migration and backups](docs/MIGRATION.de.md) and the [1.3 update guide](docs/UPDATE-1.3.de.md).

## Development and Testing

Install development dependencies and use an isolated temporary database rather than your production save.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest

export UD_DATA="$(mktemp -d)"
export PYTHONPATH=backend
python scripts/validate_modules.py
pytest -q tests
```

Build the frontend:

```bash
cd frontend
npm ci
npm run build
```

The release also contains dedicated migration, HTTP and Chromium integration tests. See [the 1.3.0 test report](docs/WORLDBOUND-1.3-TESTS.de.md) for prerequisites, test commands and limitations.

### Release validation

- All five world modules passed strict content validation.
- 266 successful automated test results were recorded across the regression groups and final rerun.
- Production TypeScript/Vite build succeeded.
- Existing saves from the four previous worlds were migrated from the actual 1.2.0 baseline.
- Real browser tests covered representative settings and roster flows, including the live training-point balance.
- Local HTTP integration with a deterministic ComfyUI mock verified recruitment, asset generation, style variants and generation settings.

The test report distinguishes engine functionality from genuine CUDA inference. Real GPU compatibility, actual image output quality, model combinations and the managed Windows installation remain target-machine validation tasks.

## Documentation

| Guide | Description |
| --- | --- |
| [Installation (EN)](docs/INSTALLATION.en.md) / [DE](docs/INSTALLATION.de.md) | Standard local deployment |
| [Deployment (EN)](docs/DEPLOYMENT.en.md) / [DE](docs/DEPLOYMENT.de.md) | Automated installer, hardware profiles, models and diagnostics |
| [Art Direction (EN)](docs/ART-DIRECTION.md) / [DE](docs/ART-DIRECTION.de.md) | Styles, image variants and batch regeneration |
| [FLUX and LoRA](docs/FLUX-LORA.md) | Image workflows, configuration and presets |
| [Local LLM (EN)](docs/LLM-SETTINGS.md) / [DE](docs/LLM-SETTINGS.de.md) | Text inference, prompts, validation and retry behavior |
| [Modding (DE)](docs/MODDING.de.md) | Authoring and validating game worlds |
| [Equipment and crafting (DE)](docs/CRAFTING.de.md) | Crafting, sockets and enchantments |
| [Resources and summons](docs/combat-resources-summons.md) | Optional combat mechanics |
| [Talent graphs](docs/talent-graphs.md) | Talent prerequisites and effect definitions |
| [Patrons](docs/PATRONS.md) | Generic long-term character affinities |
| [Engine architecture (DE)](docs/WORLDBOUND-ARCHITECTURE.de.md) | Data flow and module isolation |
| [Migration (DE)](docs/MIGRATION.de.md) | Save compatibility and backup guidance |
| [Test report (DE)](docs/WORLDBOUND-1.3-TESTS.de.md) | Release verification and known limitations |
| [Changelog](CHANGELOG.md) | Version history |
| [Third-party components](docs/THIRD-PARTY.md) | Dependency and model licensing notes |

## Project Status

**Current release: 1.3.0 — Divine Ascension**

The project began with a single urban-noir collectible RPG and now includes a common engine for five genres. Version 1.3.0 adds Legends of Olympus, generic patron mechanics, a more complete local AI generation studio, and optional automated Docker deployment.

Worldbound is under active development. Balance, generated output quality and compatibility with new models or custom nodes can vary. The focus is on local ownership, thematic variety, modding, meaningful character progression and compatibility across updates.

## Contributing

Feedback, reproducible bug reports, balance observations, documentation improvements and ideas for new worlds are welcome.

When reporting a problem, include the engine/module version, your deployment mode, steps to reproduce it, and relevant error messages. If the problem concerns AI generation, also include the workflow profile and relevant model and node versions.

Please do not publish account credentials, private saves, environment secrets or personal generation prompts. See [CONTRIBUTING.md](CONTRIBUTING.md) for development and validation guidelines.

## License and Third-Party Content

The project owner has not yet selected a public license for Worldbound's original code and authored content. Until a license is provided, do not assume public repository access grants permission to redistribute, modify or sublicense that content.

Third-party libraries, tools, ComfyUI nodes, model weights and LoRAs retain their own licenses. Model weights are not redistributed with Worldbound. Review the applicable licenses and original model cards before downloading or redistributing any third-party model or asset.

See [Third-party components and licenses](docs/THIRD-PARTY.md).

---

<div align="center">

**Worldbound RPG Engine**

Five worlds. One engine. Your adventure.

</div>
