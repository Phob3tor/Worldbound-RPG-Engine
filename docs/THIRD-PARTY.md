# Third-party components
Worldbound engine code and authored content are delivered privately to the author; the author chooses the final public project license. Third-party components retain their own licenses. Do not copy model weights, downloaded LoRAs or private save files into a source release.

## Runtime
- Python (PSF), [Python license](https://docs.python.org/3/license.html)
- FastAPI (MIT), Starlette (BSD-3-Clause), Uvicorn (BSD-3-Clause), Pydantic (MIT), SQLAlchemy and Alembic (MIT), Argon2-cffi (MIT), HTTPX (BSD-3-Clause), websockets (BSD-3-Clause), Pillow (HPND).
- SQLite: public domain.
- React (MIT), Vite (MIT), TypeScript (Apache-2.0), Lucide (ISC), Recharts (MIT). Consult `requirements.txt` and `frontend/package-lock.json` for installed versions and each distribution's license.
- Node.js (MIT and third-party notices), official Python and Node container base images retain their licenses.

## Optional AI components
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI), GPL-3.0; [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF), GPL-3.0; separately containerized, not bundled model weights.
- PyTorch (BSD-3-Clause), Transformers and Accelerate (Apache-2.0); consult pinned container requirements.
- NVIDIA CUDA runtime and NVIDIA container tooling have their own licensing and conditions.
- The model catalog records exact download repository revisions, hashes, sizes and reported model licenses; review deployment documentation and original model cards before publication. User-provided or gated models are not redistributed or downloaded without proper authorization.
