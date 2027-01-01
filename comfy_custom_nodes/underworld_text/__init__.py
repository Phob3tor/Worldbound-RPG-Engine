"""Local GGUF or Safetensors via PyTorch/Transformers inside ComfyUI. No llama.cpp, downloads or server."""
from pathlib import Path
from threading import RLock
import os
import json
import time
import folder_paths

MODEL_CATEGORY = "underworld_llm"
folder_paths.add_model_folder_path(MODEL_CATEGORY, os.path.join(folder_paths.models_dir, "llm"))
# Keep extra_model_paths.yaml entries. Native folders are listed via config.json.
paths, extensions = folder_paths.folder_names_and_paths[MODEL_CATEGORY]
folder_paths.folder_names_and_paths[MODEL_CATEGORY] = (paths, set(extensions) | {".gguf", ".json"})
_lock = RLock()
_cached_model = None
_cached_key = None

def _model_choices():
    choices = []
    for name in folder_paths.get_filename_list(MODEL_CATEGORY):
        if name.lower().endswith(".gguf"):
            choices.append(name)
        elif Path(name).name == "config.json" and Path(name).parent != Path("."):
            try:
                config = Path(folder_paths.get_full_path_or_raise(MODEL_CATEGORY, name))
                if any(config.parent.glob("*.safetensors")):
                    choices.append(name)
            except (OSError, ValueError, FileNotFoundError):
                continue
    return sorted(set(choices))

def _close_cached():
    global _cached_model, _cached_key
    _cached_model = _cached_key = None
    import gc
    gc.collect()


def _cleanup_gpu(torch):
    import gc
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def _move_to_cpu(model, torch):
    try:
        model.to("cpu")
    except Exception:
        _close_cached()
        raise
    finally:
        _cleanup_gpu(torch)


def _json_text(content):
    # Transformers doesn't constrain decoding to a JSON grammar. Recover only
    # an actually parsable object; the game still validates its full schema.
    import json
    required = {"first_name", "last_name", "personality", "biography", "motivation"}
    def unique_pairs(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON field")
            out[key] = value
        return out

    for i, char in enumerate(content):
        if char != "{":
            continue
        try:
            obj, end = json.JSONDecoder(object_pairs_hook=unique_pairs).raw_decode(content[i:])
            if content[i+end:].strip() not in ("", "```"):
                continue
        except ValueError:
            continue
        if not isinstance(obj, dict):
            continue
        # Accept harmless variants in key casing/spelling; do not invent fields.
        canonical = {"firstname": "first_name", "lastname": "last_name", "alias": "alias",
                     "description": "description", "personality": "personality", "biography": "biography",
                     "bio": "biography", "motivation": "motivation", "quote": "quote",
                     "specializationtags": "specialization_tags"}
        normalized = {}
        for k, v in obj.items():
            folded = "".join(c for c in k.lower() if c.isalnum())
            name = canonical.get(folded, k)
            if name not in normalized or k == name:
                normalized[name] = v
        # Empty last_name is valid for authored mononym/title pools. The
        # server applies the recruit's exact assigned naming schema.
        if required.issubset(normalized) and all(isinstance(normalized[k], str) and (k == "last_name" or normalized[k].strip()) for k in required):
            return json.dumps(normalized, ensure_ascii=False)
        # Short flavor tasks (items, programmes, chronicles) use a description
        # object. If a biography-shaped object is present, malformed required
        # biography fields still fail; the engine independently validates.
        if not required.intersection(normalized) and isinstance(normalized.get("description"), str) and normalized["description"].strip():
            return json.dumps(normalized, ensure_ascii=False)
    raise RuntimeError("Local LLM did not generate a complete biography JSON object; retry or increase Maximum tokens.")


class UDLocalGGUF:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "model": (_model_choices() or ["<install GGUF or Safetensors folder in models/llm>"],),
            "system_prompt": ("STRING", {"multiline": True}),
            "user_prompt": ("STRING", {"multiline": True}),
            "temperature": ("FLOAT", {"default": 0.65, "min": 0.0, "max": 2.0, "step": 0.05}),
            "max_tokens": ("INT", {"default": 650, "min": 32, "max": 4096}),
            "context_size": ("INT", {"default": 4096, "min": 1024, "max": 32768, "step": 256}),
            "gpu_layers": ("INT", {"default": 0, "min": -1, "max": 256}),
            "keep_gpu_loaded": ("BOOLEAN", {"default": False}),
            "seed": ("INT", {"default": 12345, "min": 0, "max": 2147483647, "control_after_generate": True}),
        }}
    RETURN_TYPES = ("STRING",)
    FUNCTION = "generate"
    CATEGORY = "Underworld Dynasty"

    def generate(self, model, system_prompt, user_prompt, temperature, max_tokens,
                 context_size, gpu_layers, keep_gpu_loaded, seed):
        return self._generate(model,system_prompt,user_prompt,temperature,max_tokens,context_size,gpu_layers,keep_gpu_loaded,seed)

    def _generate(self, model, system_prompt, user_prompt, temperature, max_tokens,
                 context_size, gpu_layers, keep_gpu_loaded, seed, *, advanced=False,
                 top_p=0.9, top_k=40, min_p=0.0, repeat_penalty=1.05,
                 cpu_threads=0, kv_cache="default", stop_sequences="[]", cache_model=True):
        if model not in _model_choices():
            raise ValueError(f"Local LLM model not found in ComfyUI models/llm: {model}")
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForCausalLM
        except ImportError as exc:
            raise RuntimeError("The ComfyUI environment needs PyTorch and Transformers; see HOTFIX.de.md.") from exc
        if gpu_layers not in (0, -1):
            raise ValueError("PyTorch backend supports GPU layers -1 (all) or 0 (CPU); partial offload is not supported.")
        use_gpu = gpu_layers == -1
        if use_gpu and not torch.cuda.is_available():
            raise RuntimeError("PyTorch cannot access CUDA. Check ComfyUI's existing PyTorch/CUDA installation.")
        path = Path(folder_paths.get_full_path_or_raise(MODEL_CATEGORY, model))
        if max_tokens >= context_size:
            raise ValueError("Maximum tokens must be smaller than context size")
        is_gguf = path.suffix.lower() == ".gguf"
        if is_gguf:
            try:
                import gguf
                import accelerate
            except ImportError as exc:
                raise RuntimeError("GGUF loading requires gguf and accelerate in the ComfyUI environment.") from exc
        # Native models use their saved dtype on CUDA; GGUF is decoded to FP16.
        dtype = (torch.float16 if is_gguf else "auto") if use_gpu else torch.float32
        files = [path] if is_gguf else sorted(p for p in path.parent.iterdir() if p.is_file() and p.suffix in {".json", ".safetensors", ".model", ".txt"})
        stamps = tuple((str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in files)
        key = (str(path), stamps, str(dtype))
        global _cached_model, _cached_key
        with _lock:
            if _cached_key != key or _cached_model is None:
                _close_cached()
                _cleanup_gpu(torch)
                kwargs = dict(local_files_only=True, trust_remote_code=False)
                if is_gguf:
                    kwargs["gguf_file"] = path.name
                tokenizer = AutoTokenizer.from_pretrained(str(path.parent), **kwargs)
                model_kwargs = dict(kwargs)
                if not is_gguf:
                    model_kwargs["use_safetensors"] = True
                llm = AutoModelForCausalLM.from_pretrained(str(path.parent), torch_dtype=dtype, **model_kwargs)
                llm.eval()
                _cached_model, _cached_key = (tokenizer, llm), key
            tokenizer, llm = _cached_model
            device = torch.device("cuda", torch.cuda.current_device()) if use_gpu else torch.device("cpu")
            schema_instruction = (
                '\nOutput exactly one JSON object. Use these exact lowercase keys, no Markdown, no explanation. '
                'Required values are nonempty strings. Keep each field concise. '
                'Format: {"first_name":"given name","last_name":"family name or empty for a title-only identity","alias":"nickname or empty",'
                '"description":"short description","personality":"personality traits",'
                '"biography":"two to four sentences","motivation":"motivation",'
                '"quote":"short quote","specialization_tags":["short tag"]}. '
                'Replace the sample values with original details about this character.'
            )
            if advanced:
                schema_instruction = ""
            messages = [{"role": "system", "content": system_prompt + schema_instruction},
                        {"role": "user", "content": user_prompt}]
            # Some GGUF tokenizers omit the original chat template. Qwen2.5
            # uses this ChatML format; don't silently guess for other models.
            if getattr(tokenizer, "chat_template", None):
                prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            elif getattr(llm.config, "model_type", None) == "qwen2":
                prompt = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages) + "<|im_start|>assistant\n"
            else:
                raise RuntimeError("Tokenizer has no chat template; use a compatible Qwen2.5-Instruct model.")
            encoded = tokenizer(prompt, return_tensors="pt", add_special_tokens=False)
            input_length = encoded["input_ids"].shape[-1]
            if input_length + max_tokens > context_size:
                raise ValueError("Prompt plus Maximum tokens exceeds the configured context size")
            if use_gpu:
                try:
                    import comfy.model_management as mm
                    mm.unload_all_models()
                    mm.soft_empty_cache()
                except ImportError:
                    pass
            inputs = generated = None
            previous_threads = None
            try:
                if advanced and cpu_threads:
                    previous_threads = torch.get_num_threads()
                    torch.set_num_threads(cpu_threads)
                llm.to(device)
                inputs = {k: v.to(device) for k, v in encoded.items()}
                options = {"max_new_tokens": int(max_tokens), "do_sample": temperature > 0,
                           "pad_token_id": tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id}
                if getattr(llm.config, "model_type", None) == "qwen2" and hasattr(tokenizer, "convert_tokens_to_ids"):
                    stop = tokenizer.convert_tokens_to_ids("<|im_end|>")
                    if isinstance(stop, int) and stop != getattr(tokenizer, "unk_token_id", None):
                        eos = tokenizer.eos_token_id
                        options["eos_token_id"] = sorted({i for i in [stop, eos] if isinstance(i, int)})
                if temperature > 0:
                    options["temperature"] = float(temperature)
                if advanced:
                    if temperature > 0:
                        options.update(top_p=float(top_p),top_k=int(top_k))
                        if min_p>0:options["min_p"]=float(min_p)
                    options["repetition_penalty"]=float(repeat_penalty)
                    if kv_cache=="disabled":options["use_cache"]=False
                    elif kv_cache in ("dynamic","offloaded"):options["cache_implementation"]=kv_cache
                    elif kv_cache!="default":raise ValueError("Invalid KV cache mode")
                    if not use_gpu and kv_cache=="offloaded":raise ValueError("Offloaded KV cache requires GPU mode")
                    try:stops=json.loads(stop_sequences)
                    except ValueError:raise ValueError("Stop sequences must be a JSON string array") from None
                    if not isinstance(stops,list) or len(stops)>16 or any(not isinstance(x,str) or not 1<=len(x)<=120 for x in stops):
                        raise ValueError("Invalid stop sequences")
                    if stops:
                        options["stop_strings"]=stops;options["tokenizer"]=tokenizer
                    if getattr(llm,"generation_config",None) is not None:
                        for key in ("min_p","cache_implementation","stop_strings"):
                            if key in options and not hasattr(llm.generation_config,key):
                                raise ValueError(f"Installed Transformers does not support {key}")
                started=time.monotonic()
                with torch.random.fork_rng(devices=[device.index] if use_gpu else []):
                    torch.manual_seed(int(seed))
                    with torch.inference_mode():
                        generated = llm.generate(**inputs, **options)
                elapsed=max(time.monotonic()-started,1e-6)
                tokens=generated[0,input_length:].tolist()
                content = tokenizer.decode(tokens, skip_special_tokens=True)
                if advanced:
                    return (content,json.dumps({"backend":"transformers","tokens":len(tokens),"prompt_tokens":input_length,
                            "seconds":round(elapsed,4),"tokens_per_second":round(len(tokens)/elapsed,2),
                            "finish_reason":"length" if len(tokens)>=max_tokens else "stop"}))
                try:
                    return (_json_text(content),)
                except RuntimeError:
                    # No cache eviction for invalid text: return it to the game so
                    # its existing three-attempt schema validation can run.
                    print("Underworld Dynasty: invalid biography JSON (raw output):", repr(content[:4000]), flush=True)
                    return (content,)
            except Exception:
                # A partially failed device transfer could leave a broken cache.
                _close_cached()
                raise
            finally:
                del inputs, generated
                if previous_threads is not None:torch.set_num_threads(previous_threads)
                if use_gpu and (not keep_gpu_loaded or not cache_model or _cached_model is None):
                    _move_to_cpu(llm, torch)
                if advanced and not cache_model:
                    _close_cached()
                    del llm
                    _cleanup_gpu(torch)


class UDLocalLLMAdvanced(UDLocalGGUF):
    @classmethod
    def INPUT_TYPES(cls):
        types=super().INPUT_TYPES()
        types["required"].update({
            "top_p":("FLOAT",{"default":0.9,"min":0.01,"max":1.0,"step":0.01}),
            "top_k":("INT",{"default":40,"min":0,"max":200}),
            "min_p":("FLOAT",{"default":0.0,"min":0.0,"max":1.0,"step":0.01}),
            "repeat_penalty":("FLOAT",{"default":1.05,"min":0.5,"max":2.0,"step":0.05}),
            "cpu_threads":("INT",{"default":0,"min":0,"max":128}),
            "kv_cache":(["default","dynamic","offloaded","disabled"],),
            "stop_sequences":("STRING",{"default":"[]","multiline":True}),
            "cache_model":("BOOLEAN",{"default":True}),
        })
        return types
    RETURN_TYPES=("STRING","STRING")
    RETURN_NAMES=("raw_text","metrics_json")
    def generate(self, model, system_prompt, user_prompt, temperature, max_tokens, context_size,
                 gpu_layers, keep_gpu_loaded, seed, top_p=0.9, top_k=40, min_p=0.0,
                 repeat_penalty=1.05, cpu_threads=0, kv_cache="default", stop_sequences="[]", cache_model=True):
        return self._generate(model,system_prompt,user_prompt,temperature,max_tokens,context_size,
                              gpu_layers,keep_gpu_loaded,seed,advanced=True,top_p=top_p,top_k=top_k,
                              min_p=min_p,repeat_penalty=repeat_penalty,cpu_threads=cpu_threads,
                              kv_cache=kv_cache,stop_sequences=stop_sequences,cache_model=cache_model)


class UDTextOutput:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"text": ("STRING", {"forceInput": True})}}
    RETURN_TYPES = ()
    FUNCTION = "output"
    OUTPUT_NODE = True
    CATEGORY = "Underworld Dynasty"
    def output(self, text):
        return {"ui": {"text": [str(text)]}}

class UDTextDiagnosticOutput(UDTextOutput):
    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"text":("STRING",{"forceInput":True}),"metrics":("STRING",{"forceInput":True})}}
    def output(self,text,metrics):
        return {"ui":{"text":[str(text)],"metrics":[str(metrics)]}}


NODE_CLASS_MAPPINGS = {"UDLocalGGUF": UDLocalGGUF, "UDTextOutput": UDTextOutput,
                       "UDLocalLLMAdvanced":UDLocalLLMAdvanced,"UDTextDiagnosticOutput":UDTextDiagnosticOutput}
NODE_DISPLAY_NAME_MAPPINGS = {"UDLocalGGUF": "UD Local LLM (PyTorch / GGUF or Safetensors)", "UDTextOutput": "UD API text output",
                              "UDLocalLLMAdvanced":"Worldbound Advanced Local LLM","UDTextDiagnosticOutput":"Worldbound Text and Metrics"}
