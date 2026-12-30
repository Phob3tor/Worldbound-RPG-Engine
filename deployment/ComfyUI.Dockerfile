# CUDA wheels ship their own runtime: no host CUDA compiler/llama-cpp wheel required.
FROM python:3.12.12-slim-bookworm
ARG COMFY_COMMIT=90b3995ec842335e44d70e0521ff6ff6c3ff9aaa
ARG GGUF_COMMIT=02dac863ee1b65852d39ce6b9180bf5d9bc8a636
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates libgl1 libglib2.0-0 libgomp1 && rm -rf /var/lib/apt/lists/*
RUN git init /opt/ComfyUI && cd /opt/ComfyUI && git remote add origin https://github.com/Comfy-Org/ComfyUI.git && git fetch --depth 1 origin "$COMFY_COMMIT" && git checkout --detach FETCH_HEAD && test "$(git rev-parse HEAD)" = "$COMFY_COMMIT" \
 && git init custom_nodes/ComfyUI-GGUF && cd custom_nodes/ComfyUI-GGUF && git remote add origin https://github.com/city96/ComfyUI-GGUF.git && git fetch --depth 1 origin "$GGUF_COMMIT" && git checkout --detach FETCH_HEAD && test "$(git rev-parse HEAD)" = "$GGUF_COMMIT"
WORKDIR /opt/ComfyUI
COPY deployment/comfy-constraints.txt /tmp/wb-constraints.txt
RUN pip install --no-cache-dir torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 \
 && pip install --no-cache-dir -c /tmp/wb-constraints.txt -r requirements.txt -r custom_nodes/ComfyUI-GGUF/requirements.txt
COPY comfy_custom_nodes/underworld_text custom_nodes/underworld_text
RUN pip install --no-cache-dir -c /tmp/wb-constraints.txt -r custom_nodes/underworld_text/requirements.txt && pip check
EXPOSE 8188
ENTRYPOINT ["python","main.py","--listen","0.0.0.0","--port","8188"]
