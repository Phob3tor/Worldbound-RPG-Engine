# ComfyUI workflow templates
The application reads each `*.api.json` from this bind-mounted directory per job. `*.ui.json` is an editable legacy 0.4 graph for the visual editor. The API form is the execution graph, not the editor representation. Re-export in API format after editing, and adjust workflow_profiles.json mappings to match IDs/fields. The live validator uses /object_info to check nodes, links and choices. Both JSON forms are independently provided; the visual templates have not been opened in a real ComfyUI editor on this development host.
- `flux_fp8`: ComfyUI core CheckpointLoaderSimple for all-in-one FLUX.1 Schnell FP8 checkpoint. 256x256, Euler/simple, 4 steps, cfg 1.0, single sample. Model defaults are filenames to replace with yours.
- `flux_gguf`: city96/ComfyUI-GGUF UnetLoaderGGUF and DualCLIPLoaderGGUF; separate VAE. Model paths: diffusion_models or unet, text_encoders or clip, vae. Quantized T5 optional: choose an installed compatible encoder.
- `*_lora`: optional LoraLoaderModelOnly with configurable filename/weight. Select non-LoRA graph if no LoRA installed.
- `local_gguf`: in-process GGUF text generation via the included ComfyUI custom node. No separate LLM server or HTTP call. CPU model caching by default, configurable GPU offload and optional VRAM persistence. The final output node returns UI text via /history/{prompt_id}.
Sources consulted 2026-12-29:
- [Official FLUX examples](https://comfyanonymous.github.io/ComfyUI_examples/flux/), including the bundled FP8 checkpoint graph and Schnell's 4-step guidance. Our graphs are independently authored adaptations of documented core-node topology.
- [Official ComfyUI HTTP/WS routes](https://docs.comfy.org/de/development/comfyui-server/comms_routes)
- [Official visual JSON schema](https://docs.comfy.org/specs/workflow_json)
- [Official WebSocket API example](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py)
- [ComfyUI-GGUF repository](https://github.com/city96/ComfyUI-GGUF) and [node signatures](https://github.com/city96/ComfyUI-GGUF/blob/main/nodes.py)
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) local Python API, no server.
- The included local GGUF generation and text output nodes are independently implemented; any alternate local STRING-producing node can be connected to UDTextOutput. No model checkpoints are bundled.
The exact contents of your installed models and node versions determine compatibility; validate and run the live integration on your own hardware. A 24 GB GPU may require fewer GPU layers / quantized encoders / shorter context; simultaneous residency is not guaranteed. No real inference was performed here.
