# FLUX and LoRA configuration (Worldbound 1.3.0)

The advanced FLUX panel is opt-in. Existing profiles, model filenames, CFG,
assets and workflows continue to work. A profile stores `flux_config` in its
existing settings object, and the engine snapshots settings into persistent
generation jobs.

## Workflows

- `flux_gguf`: separate GGUF diffusion model, DualCLIPLoaderGGUF and VAE.
- `flux_fp8`: all-in-one checkpoint (CheckpointLoaderSimple, including
  text encoders and VAE).
- `flux_fp8_split`: standalone FP8 diffusion model via UNETLoader, separate
  DualCLIPLoader text encoders and VAE. Model precision is selectable through
  the loader's mapped `weight_dtype`; text-encoder precision is determined by
  the chosen encoder files unless the workflow provides a mapped dtype.
- Legacy `*_lora` profiles remain usable. The manager rewires the standard
  model/CLIP chain and removes any fixed placeholder LoRA when the list is empty.
- API JSON lives under `workflows/portrait/*.api.json`; the editor JSON is for
  manual ComfyUI inspection. Profiles in `workflows/workflow_profiles.json`
  map logical engine fields to `[node_id,input_name]` pairs. An optional
  `lora_chain: {"sampler":"7","encoder":"4"}` identifies model/conditioning
  anchors in a custom graph. Built-in KSampler/CLIPTextEncode graphs can derive
  these from the mapping automatically. No custom node code is installed when
  a profile references a node; it must already exist in ComfyUI.
- Explicit unsupported fields produce validation failures; the catalog reports
  supported field mappings and available dropdown options from `/object_info`.
  Unknown model filenames, missing nodes, invalid inputs or links and cycles
  are rejected before submission. A custom mapped graph is allowed, but
  tensor compatibility of arbitrary LoRA/model combinations still requires
  a real generation test. GGUF LoRA support is experimental upstream.

## Settings precedence and prompt assembly

Module-default settings + legacy profile settings < advanced global FLUX
parameters < asset category overrides < per-test override. Art Direction
resolves the selected style (and optional style workflow) before FLUX applies
explicit profile/category overrides. Templates preserve world content. Trigger
words for active LoRAs are appended once to the positive prompt; saved metadata
includes actual composed prompt, seed, original workflow SHA256 and effective
graph SHA256. A style does not automatically regenerate existing images.

The LoRA Manager accepts an ordered list with model strength, CLIP strength,
trigger words, optional scope by module, artstyle and category, and compatible
model family. An explicit `lora_ids` list (including empty) takes highest
priority, then a selected preset, then the most-specific matching scoped
preset, then enabled matching LoRAs. The order field controls chain order;
a nonzero CLIP strength selects LoraLoader, otherwise LoraLoaderModelOnly.
Selecting an incompatible declared family fails before submission. A
nonempty clip strength requires backend support for LoraLoader.

Classic CFG is the KSampler's cfg. FLUX Guidance is a separate conditioning
node; it is not another name for CFG. Negative prompts with the supplied
KSampler workflows require CFG > 1; Schnell generally works best at CFG 1.
For special workflows, explicitly map the negative prompt or guidance input
if the graph does not use a standard positive/negative conditioning path.

Width/height, steps, sampler, scheduler and denoise affect the actual graph.
Fixed seed applies the selected seed, character/asset seed preserves the
deterministic job seed, and random mode uses the seed sampled by the job
queue (not a fresh random seed on retry). The lab supports batches up to 8
and stores every result; regular single-asset jobs require batch size 1.
Output conversion supports JPEG (default quality 80), PNG and WebP; PNG/WebP
retain transparency when present. JPEG compression and quality affect encoded
files, thumbnails stay compact. Existing WebP media still migrates as before;
new explicitly chosen WebP is marked native and not accidentally converted
on upgrade. No large generated images or model files are included in releases.

## API and persistence

- GET/PATCH `/api/flux`: parameters, categories, loras, presets. PATCH merges
  scalar overrides; null removes an override, lists replace.
- GET `/api/flux/catalog`: installed nodes, model/LoRA filenames by loader input,
  sampler/scheduler choices and workflow capabilities. Offline fallback lists
  local workflow capabilities and connection error.
- POST `/api/flux/preview`: prompt, category, artstyle, optional seed,
  module_id and parameter overrides. Reports exact graph/hash/parameters and
  validation errors without running inference.
- POST `/api/flux/tests`: enqueue a persistent, owner-local test (no recruitment
  token or actual character). GET lists results and status. POST
  `/api/flux/tests/{id}/retry` retries failed test jobs. Images are ordinary
  owner-local media.
- Real image/LLM jobs share one serial worker. Large queues therefore do not
  spawn uncontrolled parallel VRAM-heavy inference. Interactive recruits have
  scheduling priority subject to background fairness. Parallel image execution
  is intentionally not exposed; ComfyUI offloading/VRAM modes are launch-time
  backend settings rather than fictitious per-request controls.
- Request timeout controls waiting for known ComfyUI prompt IDs. Retry count
  permits retrying idempotent API/image reads and explicit node errors; known
  timeouts resume the same prompt and ambiguous submissions need manual retry.
  Model release is optional and requests ComfyUI's `/free` only when its
  external queue reports idle; be aware this affects an externally shared
  server's GPU/model cache. Mock mode never claims GPU offload.

## Verification and official references

- Automated tests: `tests/test_flux_settings.py`; integration:
  `tests/run_flux_lab_http.sh` (game HTTP entrypoint with independent mock
  ComfyUI). Mock confirms graph routing and persisted output files, not
  actual FLUX inference, quantization or GPU memory consumption.
- Official ComfyUI documentation: https://docs.comfy.org/
- ComfyUI API server: https://github.com/Comfy-Org/ComfyUI/blob/master/server.py
  (object_info, system_stats, prompt, history, queue, free).
- GGUF loader and LoRA support:
  https://github.com/city96/ComfyUI-GGUF (LoRA loading experimental; built-in
  LoRA loader nodes can be used).
