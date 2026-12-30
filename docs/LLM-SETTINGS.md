# Local LLM settings (Worldbound 1.3)

The original ComfyUI `local_gguf` workflow still runs unchanged with the old
`UDLocalGGUF` and `UDTextOutput` node types. Update the project's
`comfy_custom_nodes/underworld_text` folder in your **ComfyUI** custom_nodes
location, restart ComfyUI, and select `local_transformers` to use the new
advanced node and raw-response/metrics output. No extra inference server is
required. The complete Docker installer already supplies the custom node.

## Model choice

- GGUF: put a compatible local instruct model in `ComfyUI/models/llm/` (or an
  extra model path mapped to `underworld_llm`). The discovery button reads the
  configured node's model choices from ComfyUI `/object_info`.
- Native model: a local directory containing `config.json`, tokenizer files and
  Safetensors files in `ComfyUI/models/llm/`. Select `directory/config.json`.
- On a fresh automated deployment, `UD_DEFAULT_BIO_PROFILE=local_transformers`
  and `UD_DEFAULT_LLM_MODEL=<exact filename>` select the installation's chosen
  model. Existing settings are preserved. Qwen2.5 7B Instruct GGUF Q4_K_M is a
  suitable starting point for the larger hardware profiles, not an assurance of
  fitting into VRAM. A lower-parameter model or CPU mode may be necessary.
- The backend runs PyTorch/Transformers, whose GGUF loading may dequantize to
  full FP16 GPU (or FP32 CPU) weights. Disk size ≠ VRAM. No remote model code or
  network downloads occur at inference. Avoid simultaneous FLUX and LLM model
  residency on a 24GB card; the engine's worker runs jobs serially, LLM weights
  move back to CPU by default after inference, and ComfyUI's image model cache
  is cleared before a GPU text run. Disable model caching to unload the
  CPU model as well (trades memory for a slower next run).

## Settings, precedence and compatibility

The active account's original generation settings are inherited; an active
LLM preset overrides them, and individual advanced parameters override the
preset. Temporary lab overrides have the highest priority and never alter
recruitment, profile data, or default settings. A custom model name is allowed
only if the selected workflow's actual node recognizes it. The profile export
includes LLM settings, local templates and presets without any account token or
endpoint URL. The workflow map controls which fields are actually used.

The advanced node supports temperature, top-p/k, min-p, repetition penalty,
context/max tokens, seed, CPU threads, KV cache, all-GPU or CPU placement,
optional stop strings, and model caching. Partial GPU layers and batch sizes
larger than one are explicitly unavailable on this backend. Offloaded KV cache
requires GPU mode and a compatible Transformers/model version; disabled cache
slows inference. `cpu_threads=0` leaves PyTorch's thread pool unchanged. Stochastic
sampling knobs are only passed to sampled decoding (`temperature > 0`).

Use the LLM Prompt Editor to edit a module's narrative templates, duplicate
or save custom templates, and preview the exact submitted text. `$facts`,
`$language`, `$module` and `$name` are the permitted placeholders. The module's
original constraints are preserved for customized built-in prompts, and fixed
facts are appended if omitted. Imported templates contain text, never code.
Biographies, gear, relationship stories and catalog descriptions pass through
this editor's corresponding template. Enemy/faction/personality/motivation/NPC
text templates are also available for test and worldbuilding purposes; they do
not create new gameplay objects or grant powers.

## JSON validation, retries and lab

The game accepts one complete JSON object, validates its expected fields, and
retains deterministic names. It never gives the LLM control over stats, class,
rarity, gear or abilities. In the case of malformed/truncated JSON it retries
up to the configured count with a new seed, optionally increasing the token
budget if truncated. Enable fallback to use local template text when all
schema-validation attempts fail. An already completed portrait is preserved.
Network/node failures remain failed jobs so they can be inspected and retried;
a lost response to an ambiguous external submission is not silently repeated.

The LLM Test Lab runs one bounded request through the same shared generation
worker; it returns raw workflow output, parsed/validated JSON (or the specific
validation error), prompt, profile, effective parameters, model and elapsed
request time. The advanced node additionally reports actual inference tokens,
prompt tokens, inference throughput and finish reason when available. Legacy
nodes may have normalized text before sending it, and do not provide token
telemetry. Mock results are clearly marked; there is no AI inference in mock
mode. Failed tests can be repeated or used to refine a preset.

## Workflow development and sources

`workflows/biography/local_transformers.api.json` is the exported API graph;
`local_transformers.ui.json` is the editable UI graph. `workflow_profiles.json`
connects logical settings keys to node ID and input field; replace this mapping
when importing custom workflows. The output node must provide `text`; optional
`metrics` (JSON with tokens/seconds etc.) is recognized. New workflow files do
not cause automatic custom-node installation. The existing graph validator
checks node inputs, types, models and links against `/object_info`.

Official documentation consulted:
- https://huggingface.co/docs/transformers/main/en/main_classes/text_generation
- https://huggingface.co/docs/transformers/main/en/gguf
- https://huggingface.co/docs/transformers/main/en/quantization/gguf

Custom `personality` and `motivation` directions additionally enrich their
respective fields in a recruitment biography, without extra inference or
allowing a separate response to overwrite the fixed facts. The lab can also
run them independently to test wording.
