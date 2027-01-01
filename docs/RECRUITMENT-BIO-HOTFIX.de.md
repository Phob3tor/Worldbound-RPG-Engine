# Worldbound 1.10.0 – Recruitment biography hotfix

The successful LLM response failed during engine processing with:
`LLM output did not match biography schema: name 'read' is not defined`

The module content reader was not imported by the recruitment worker. This update adds that import. No changes to ComfyUI, models, workflows, data schema or game balance are needed.

1. Extract the ZIP into the existing Worldbound RPG Engine project folder.
2. Pause any running global image generation if applicable, then run `docker compose up -d --build game`.
3. Click **Retry** on failed recruitments. Do not clear the recruitment queue or create new draws just to retry. Completed portrait stages are retained, the assigned character identity and original rank are preserved, and no new recruitment token is spent. Pending jobs resume with the corrected engine.

## Regression
Two actual worker/database tests passed (Dead Man's Frontier and Underworld Dynasty), with a simulated persisted failed recruitment and existing portrait, mock ComfyUI text output, profile token balance, preserved assigned name and rank, and exactly one finalized character. The engine's live path was exercised with a mock ComfyUI transport; real GPU inference remains on the user's own machine. Python compilation also passed.
