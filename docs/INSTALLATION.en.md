# Local installation
Requires Docker Engine with Compose (Linux) or Docker Desktop with WSL2 (Windows). Extract the complete release to its own directory. Keep the same directory and Docker volume name when upgrading.
- Game only: copy `.env.example` to `.env`, run `docker compose up -d --build`, open http://localhost:61984. Use existing ComfyUI or Mock via Settings.
- Managed local AI: use the deployment scripts and follow their check output. Read the deployment documentation. GPU drivers and Docker GPU support must already be configured; the installer does not silently alter host drivers or security settings.
- For external ComfyUI on the host use `http://host.docker.internal:8188`. Keep access local/trusted. Install compatible custom nodes and model files in your existing environment as documented.
- After installation you may play without network access (local models required for live generation). Models and dependencies require an initial download.
- Back up your game volume, module folders and custom workflows before upgrading; do not use `docker compose down -v` unless deliberately deleting saved data.

## Upgrade from 1.7.x to 1.8.0

Stop the service, back up the original data volume and module/generated art
folders, overlay the update archive into the existing project directory and
retain your `.env` and workflows. Change a pinned `WB_ENGINE_VERSION=1.7.0`
to `1.8.0` and run `docker compose up -d --build`. The module is optional:
copy `wild-dominion/` into `modules/` on engine 1.8.x and restart the game.
No account reset or ComfyUI model replacement is required. See the [detailed
upgrade guide](UPDATE-1.8.de.md).

## Upgrade from 1.11.x to 1.12.0

Stop the game with `docker compose down` without `-v`, back up the data volume,
module folders (including generated art), custom workflows and .env. Extract the
update archive into the existing project directory, reviewing local source edits.
If pinned, set `WB_ENGINE_VERSION=1.12.0` in .env and run
`docker compose up -d --build`. Existing profiles and pictures are retained.
Install the standalone Midnight Society module by copying its folder into `modules/`
on the 1.14.x engine. No new ComfyUI model or mandatory GPU job is required.
See [upgrade guide](UPDATE-1.12.de.md).

## Upgrade from 1.15.x to 1.16.0

Back up profiles, SQLite data, local configuration, custom definitions and
generated assets. Run `docker compose down` (never `-v`), extract
the update ZIP over the existing project, review any locally modified source
files, and set a pinned `WB_ENGINE_VERSION` to `1.16.0`. Run
`docker compose up -d --build` and open the existing URL (default
http://localhost:61984). All previous accounts, worlds, models and custom
workflows remain in place. Select Embers of Resistance when creating a
separate account. See [the detailed upgrade guide](UPDATE-1.16.de.md).
