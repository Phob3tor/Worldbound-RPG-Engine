# Contributing to Worldbound
Worldbound is designed for local play and declarative, replaceable modules. The final project license is to be chosen by the author before public release.

- Do not commit save data, credentials, downloaded models, custom private LoRAs or generated artwork.
- Maintain backward-compatible stable IDs and use module JSON rather than hard-coded world rules. Validate installed modules with `PYTHONPATH=backend python scripts/validate_modules.py`.
- Add automated tests for server-authoritative game changes, migrations, authentication, and generation workflow behavior; run with a temporary `UD_DATA` directory.
- Build the frontend using `cd frontend && npm ci && npm run build`.
- Verify new generation workflows with the mock backend and, on suitable authorized hardware, with ComfyUI. Distinguish real GPU checks from mock checks in your report.
- Keep third-party licenses and sources in documentation, and do not redistribute gated models.
- Report security issues privately to the maintainer, not with live credentials or private saves in an issue.
