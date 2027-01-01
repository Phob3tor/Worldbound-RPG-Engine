import os
from .content import read

DEFAULT_BIO_PROFILE = "local_gguf"

def default_generation_settings():
    """New profile defaults for Patrick's local RTX 4090 setup."""
    defaults = {
        "language": "en", "bio_language": "en", "bio_include_traits": True, "comfy_mode": "live",
        "comfy_url": "http://host.docker.internal:8188", "portrait_profile": "flux_gguf",
        "model": "flux1-schnell-Q6_K.gguf", "clip_l": "clip_l.safetensors",
        "t5": "t5xxl_fp8_e4m3fn.safetensors", "vae": "ae.safetensors",
        "width": 256, "height": 256, "steps": 4, "guidance": 1.0,
        "bio_profile": DEFAULT_BIO_PROFILE, "llm_model": "qwen2.5-3b-instruct-q4_k_m.gguf",
        "llm_context_size": 4096, "llm_gpu_layers": -1, "llm_keep_gpu_loaded": False,
        "temperature": 0.3, "max_tokens": 1024, "sandbox_free": False,
    }
    config=read("generation",{})
    supplied=config.get("defaults",{})
    if isinstance(supplied,dict):
        # Only known generation fields; module cannot redirect private hosts or set profile identity.
        defaults.update({k:v for k,v in supplied.items() if k in defaults and k not in ("comfy_url","comfy_mode","sandbox_free","language","bio_language")})
        for k in ("lora","lora_strength","workflow_overrides"):
            if k in supplied:defaults[k]=supplied[k]
    for field in ("comfy_mode","comfy_url","portrait_profile","model","bio_profile","llm_model","clip_l","t5","vae"):
        supplied=os.getenv("UD_DEFAULT_"+field.upper())
        if supplied:defaults[field]=supplied
    if defaults["comfy_mode"] not in ("mock","live"):defaults["comfy_mode"]="live"
    return defaults


def image_prompt_text(text):
    config=read("generation",{})
    return " ".join(x for x in (config.get("prompt_prefix",""),str(text),config.get("prompt_suffix","")) if x)


def normalize_generation_settings(settings):
    normalized = dict(settings)
    normalized.pop("llm_url", None)
    if normalized.get("bio_profile") == "llama_server":
        normalized["bio_profile"] = DEFAULT_BIO_PROFILE
        # The old field was a server alias, not a local GGUF filename.
        if not str(normalized.get("llm_model", "")).lower().endswith(".gguf"):
            normalized.pop("llm_model", None)
        overrides = normalized.get("workflow_overrides")
        if isinstance(overrides, dict):
            normalized["workflow_overrides"] = {k:v for k,v in overrides.items()
                                                if k != "llama_server"}
    return normalized
