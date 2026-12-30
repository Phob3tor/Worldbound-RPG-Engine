# Local installation
Requires Docker Engine with Compose (Linux) or Docker Desktop with WSL2 (Windows). Extract the complete release to its own directory. Keep the same directory and Docker volume name when upgrading.
- Game only: copy `.env.example` to `.env`, run `docker compose up -d --build`, open http://localhost:61984. Use existing ComfyUI or Mock via Settings.
- Managed local AI: use the deployment scripts and follow their check output. Read the deployment documentation. GPU drivers and Docker GPU support must already be configured; the installer does not silently alter host drivers or security settings.
- For external ComfyUI on the host use `http://host.docker.internal:8188`. Keep access local/trusted. Install compatible custom nodes and model files in your existing environment as documented.
- After installation you may play without network access (local models required for live generation). Models and dependencies require an initial download.
- Back up your game volume, module folders and custom workflows before upgrading; do not use `docker compose down -v` unless deliberately deleting saved data.
