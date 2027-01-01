# Worldbound 1.3 – optional Docker installer

Worldbound and ComfyUI are separate services. Existing installations and external
ComfyUI remain supported. There is no separate mandatory llama.cpp server and
there is no automatic NVIDIA driver, Docker, firewall or OS modification.
**No AI model weights are distributed with Worldbound.**

## Prerequisites

- 64-bit Linux or Windows with Linux containers, Docker Engine (Linux) or Docker
  Desktop using WSL2 (Windows), Compose v2 with `up --wait`, and Python 3.10+
  on the host for the small standard-library-only installer. No host Python AI
  dependencies are required.
- GPU modes: NVIDIA GPU and compatible, current driver (the managed image uses
  PyTorch 2.8 with CUDA 12.8 wheels). On Linux install and configure the NVIDIA
  Container Toolkit separately. On Windows enable WSL2 and GPU support in Docker
  Desktop; update WSL and the NVIDIA driver manually if necessary.
- Allow enough disk space for Docker images/build cache (recommend 20–35 GiB
  additional, depends on local Docker storage), models and generated assets.
  16–32 GiB host RAM or more is advisable for model offloading.
- Docker daemon must be accessible to your user. The installer will not silently
  elevate privileges, alter group memberships, change execution policy or expose services.

## Linux commands

Open a terminal in the extracted complete release folder. To see the proposed
models, exact sizes, public source and license before doing anything:

```bash
bash install.sh --mode complete --hardware enthusiast --plan
```

Installation options (the default, with no arguments, is safe mock mode):

```bash
# A: Both services, pinned models and custom nodes (RTX 4090, 24 GB recommendation)
bash install.sh --mode complete --hardware enthusiast
# B: Engine + external ComfyUI already installed on the host
bash install.sh --mode external --external-url http://host.docker.internal:8188
# C: Both services, models already on a local disk; do not download model weights
bash install.sh --mode existing --hardware enthusiast --models-dir /path/to/ComfyUI/models
# D: Worldbound and deterministic mock, no GPU or AI models required
bash install.sh --mode mock
```

The installer shows the plan, verifies prerequisites, asks before downloading,
builds the selected services and runs a bounded integration test. `--yes`
is intended for non-interactive use after reviewing the plan and licenses.
`--no-test` skips post-install integration, explicitly leaving the configuration
unverified; run `bash test.sh` later. `--timeout 1800` increases the deployment
test window for slow machines. Failed model downloads use a resumable `.part`
file; rerun the same command. Existing matching files are SHA-256 verified and
skipped. A different file at the same path is never overwritten.

## Windows commands

Open PowerShell in the extracted folder. Docker Desktop must be running in Linux
container/WSL2 mode. No PowerShell execution-policy change should be made solely
for Worldbound. If scripts are blocked, run the underlying Python program directly.

```powershell
.\install.ps1 --mode complete --hardware enthusiast --plan
.\install.ps1 --mode complete --hardware enthusiast
.\install.ps1 --mode external --external-url http://host.docker.internal:8188
.\install.ps1 --mode existing --hardware enthusiast --models-dir "D:/ComfyUI/models"
.\install.ps1 --mode mock
# Equivalent without a script policy change:
py -3 deployment/manage.py install --mode mock
```

Use the official Docker/NVIDIA troubleshooting references below if the GPU
preflight fails. Do not install host CUDA Toolkit just to run these containers;
the PyTorch CUDA runtime is installed within the image.

## Hardware profiles and model choices

| Profile | GPU VRAM | FLUX Schnell | LLM | ComfyUI VRAM mode |
|---|---:|---|---|---|
| low | 8 GB | GGUF Q4_K_S | Qwen2.5 1.5B Q4_K_M | lowvram |
| medium | 12 GB | GGUF Q4_K_S | Qwen2.5 1.5B Q4_K_M | lowvram |
| high | 16 GB | GGUF Q6_K | Qwen2.5 1.5B Q4_K_M | normalvram |
| enthusiast | 24 GB | GGUF Q6_K | Qwen2.5 7B Q4_K_M | normalvram |
| workstation | ≥32 GB | FP8 combined checkpoint | Qwen2.5 7B Q6_K | normalvram |

These are starting recommendations, not guaranteed compatibility or speed.
Transformers expands GGUF LLM weights into operational FP16/bfloat16 weights,
so a 7B model can consume ~14 GiB before KV cache and working memory. Selecting
a lower GGUF quantization reduces disk use, not necessarily execution VRAM.
Use shorter context, smaller models, offload and serial generation when VRAM is
tight. By default recruitment releases GPU-loaded text weights between tasks.
FLUX and text generation are serialized through the engine.

Choose an alternative bundled variant using `--flux flux-q4|flux-q6|flux-fp8`
and `--llm qwen-1.5b|qwen-7b-q4|qwen-7b-q6`. Example:
`bash install.sh --mode complete --hardware high --llm qwen-7b-q4 --plan`.
The FP8 combined checkpoint includes its text encoders/autoencoder and uses
the existing `flux_fp8` workflow. The GGUF workflow uses the separate files
listed below. The LLM model is stored independently in `models/llm`.

The default model directory is `deployment-data/models`, bind-mounted in
ComfyUI. Existing models are recognized without moving/copying them when using
`--models-dir`. For a custom existing model basename use `--model-name` and
`--llm-name`; image profile and required loaders still follow the selected
variant. Existing-mode custom filenames are intentionally not constrained to
the download catalogue. The API workflow validator checks actual model
availability and node/input compatibility after launch.

```
models/
  unet/ or diffusion_models/    # FLUX GGUF
  checkpoints/                  # combined FP8 checkpoint
  clip/ or text_encoders/       # CLIP-L and T5
  vae/                          # ae.safetensors
  llm/                          # single-file GGUF or compatible native model folder
  loras/                        # optional local LoRAs, not installed or uploaded
```

FLUX Dev and other manually supplied models/workflows can be used via existing
mode/Settings; review their licenses and any gating requirements separately.
The installer downloads only the public models in its manifest. It never accepts
gated terms, obtains credentials or attempts authenticated downloads. No tokens
are required for the bundled models. The managed ComfyUI image runs offline
with respect to Hugging Face model fetching after the explicit download stage.

## Runtime and diagnosis

Open [http://localhost:61984](http://localhost:61984) (or the configured `UD_PORT`).
The installer writes default model/mode settings into `.env` for newly created
profiles; existing account settings and characters are not overwritten. Use
Settings to reconfigure an existing account to managed `http://comfy:8188`
if desired. The ComfyUI and mock service ports are not published to the host;
Worldbound reaches them on the Compose project network. Standalone external
ComfyUI on the host must listen on a Docker-reachable address; do not expose it
to the public internet.

```bash
bash start.sh
bash stop.sh
bash doctor.sh
bash test.sh
docker compose logs -f game comfy
```

Windows: `.\start.ps1`, `.\stop.ps1`, `.\doctor.ps1`, `.\test.ps1`,
or use `py -3 deployment/manage.py <command>`.

The integration test first checks the main game's health. A scratch game process
with an isolated disposable SQLite DB creates a sandbox profile, validates the
image and text graphs against the actual ComfyUI node API, recruits a complete
character, reads back the stored portrait, verifies the structured biography
and checks its roster entry. All scratch account data is removed afterwards.
The real managed installation additionally tests `torch.cuda.is_available()`
inside the ComfyUI container. Mock output is clearly marked and cannot be
reported as live output. The live test may leave ordinary output images in
ComfyUI's output volume (not game saves). Integration failures return nonzero.

## Persistent data, backups and updates

The original Compose service names, project name and named `underworld-data`
volume are preserved. Source-directory bind mounts retain module assets and
workflows; ComfyUI models use your selected local path and ComfyUI output/user
data have separate named volumes. Do not use `docker compose down -v`.

```bash
bash backup.sh
bash update.sh --release /path/to/Worldbound-RPG-Engine-Update-v1.2.x-to-v1.3.0.zip
# rebuild after manually extracting a newer source release:
bash update.sh
bash restore.sh backups/worldbound-YYYYMMDDTHHMMSSZ.zip
# choose pre-update image as well as data snapshot:
bash restore.sh backups/worldbound-YYYYMMDDTHHMMSSZ.zip --rollback-image
```

The same commands have PowerShell wrappers (`.\backup.ps1`, etc.). Run them
from the same project folder and with the same Compose project name.
A backup pauses the game to capture consistent SQLite/media data, copies
module folders (including generated variants) and workflow files, and records
a non-secret deployment configuration and a tagged local game image when
available. It does NOT bundle model weights, downloaded LoRAs, external ComfyUI
private data or Docker caches. Treat backups as private: they contain game data
and password hashes. Keep your `.env` secrets separately.
Update overlays do not erase local models, the data volume, generated assets,
or files absent from the update archive. Customized workflow graphs and
their mappings stay at their original paths; the incoming upstream copy is
saved next to each changed graph. Previous module/config files are archived
in `backups/preserved-config/` for manual merging. Restore makes a safety snapshot
before replacing the data and backed-up files. Never restore an untrusted ZIP.
The rollback image must still exist locally; remove neither it nor its backup.
A rollback reuses the saved image, but current source mounts remain in the
project; restore the matching older module/workflow contents via the backup.

## Version and source provenance

The managed image pins ComfyUI v0.3.74 (commit
`90b3995ec842335e44d70e0521ff6ff6c3ff9aaa`), ComfyUI-GGUF (commit
`02dac863ee1b65852d39ce6b9180bf5d9bc8a636`, contemporaneous with that ComfyUI
release), Python 3.12.12, PyTorch 2.8.0 cu128, torchvision 0.23.0,
torchaudio 2.8.0, Transformers 4.57.1, tokenizers 0.22.1, GGUF 0.17.1 and
Accelerate 1.10.1. ComfyUI's own requirements specify additional transitive
dependencies; this is a version-pinned compatibility baseline, not a fully
digest-locked reproducible image. The custom Worldbound text/output node is
copied from this release. No arbitrary imported workflow can install nodes.
CPU builds, AMD/ROCm, and Apple Silicon managed inference are not supported;
use mock or an independently supported external ComfyUI backend.

The exact public model repositories, immutable revisions, filenames, byte
sizes, license identifiers and SHA-256 hashes are in
[`deployment/models.json`](../deployment/models.json).
All bundled variants list Apache-2.0 in their model metadata.
Sources:

- [Docker Desktop Windows GPU](https://docs.docker.com/desktop/features/gpu/)
- [Docker Engine GPU access](https://docs.docker.com/engine/containers/gpu/)
- [Docker Compose GPU reservations](https://docs.docker.com/compose/how-tos/gpu-support/)
- [NVIDIA Container Toolkit official instructions](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
- [ComfyUI pinned source](https://github.com/Comfy-Org/ComfyUI/tree/90b3995ec842335e44d70e0521ff6ff6c3ff9aaa) (GPL-3.0)
- [ComfyUI-GGUF pinned source](https://github.com/city96/ComfyUI-GGUF/tree/02dac863ee1b65852d39ce6b9180bf5d9bc8a636) (Apache-2.0)
- [PyTorch previous official binaries](https://pytorch.org/get-started/previous-versions/)
- [FLUX Schnell original](https://huggingface.co/black-forest-labs/FLUX.1-schnell), [GGUF conversion](https://huggingface.co/city96/FLUX.1-schnell-gguf), [Comfy-Org FP8](https://huggingface.co/Comfy-Org/Flux-1-Schnell)
- [Text encoders](https://huggingface.co/comfyanonymous/flux_text_encoders)
- [Public Comfy-Org package containing FLUX.1 autoencoder](https://huggingface.co/Comfy-Org/Lumina_Image_2.0_Repackaged)
- [Qwen2.5 1.5B official](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF), [Qwen2.5 7B official model](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct), [single-file 7B GGUF conversion](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF)

The installer does not grant licenses for Worldbound itself. Before publishing
container images or weights, review applicable upstream licenses and
redistribution requirements independently. The source ZIP contains none of
these large model files.

**Engine 1.12.0:** For an upgrade pin `WB_ENGINE_VERSION=1.12.0`, retain the existing ComfyUI, model and operator configuration. See [upgrade guide](UPDATE-1.12.de.md).

**Engine 1.16.0:** Preserve existing model, CUDA, ComfyUI and operator
configuration; change any pinned engine version to 1.16.0. See
[upgrade guide](UPDATE-1.16.de.md).
