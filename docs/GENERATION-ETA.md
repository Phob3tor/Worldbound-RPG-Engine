# Generation queue timing (Worldbound 1.4)

The existing serial background generation worker now records durations on the
server. A browser tab need not remain open. The queue is still the authoritative
source for which work is pending or complete; no parallel GPU workers are added.

## What is displayed

Queue dashboards show number of queued, running, complete, failed and paused
jobs, percentages and per-category progress; current asset/category, actual
image outputs and separate text/biography stages; elapsed, active and paused
time, recent average generation time, and where supported a throughput,
remaining duration, total estimate and estimated finishing time.

A recruitment job can contain an image stage and an LLM stage. A batch or master
regeneration may mix different image sizes, icons/backgrounds, portraits and
lore. The estimator groups work by category and configuration, and takes
undispatched master-plan targets into account. It is not simply number of
remaining portraits multiplied by the average of all past requests.

## How samples are compared

The timing fingerprint includes the phase (image or text), asset category,
ComfyUI mode, a hash of the server identity, selected model and precision,
workflow name and digest/mapping, configured dimensions, sampler, steps,
batch size and relevant LoRA chain. Text stages include the LLM settings
that affect runtime. Mock and live measurements never mix.

At least **three successful comparable samples** are required. The calculation
uses up to 24 samples, with recent measurements weighted more heavily and
extreme durations bounded to keep a single cold start from dominating.
The initial model-load time and retries are part of the observed work; failed
attempts are counted but do not become successful throughput samples.

Actual image outputs, rather than only requests, determine image counts.
The estimate covers pending comparable work in the serial queue. If any needed
category lacks sufficient matching measurements, the UI says that the
estimate is being calculated rather than inventing a number.

## Restarts and pause

The new `generation_timing` table stores cumulative checkpointed durations
and queue/batch metadata in the existing SQLite database. Monotonic time is
sampled during execution; interrupted requests retain committed elapsed effort.
Downtime does not count as active GPU time. An interrupted, resumed phase keeps observed work and output counts, but is marked partially observed and excluded from ETA training because ComfyUI may have continued while the game was offline. Phases that finished before interruption remain valid samples. Pauses are recorded separately;
there is no false completion clock while a relevant queue is paused. Failed
and cancelled work is reported as such, rather than silently counted as a
successful image.

## API and privacy

Authenticated `GET /api/generation/timing` exposes owner-scoped queue summaries
and category statistics. Timing records contain fingerprint hashes, phase and
time counters; not prompts, model output, server URL or API credentials.
A user's estimate reflects only that profile's recorded work and configuration.
This telemetry does not alter game stats, tokens or rewards.

The mock worker can validate queue accounting and recovery. Actual generation
speed depends on the target GPU, model cache, workflow and competing GPU use.
A real RTX 4090 estimate becomes useful only after actual live samples.
