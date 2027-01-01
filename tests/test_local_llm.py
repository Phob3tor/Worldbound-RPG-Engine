"""Contract tests for shipped ComfyUI node using stubbed folder registry and inference.
These tests do not load a model or claim real ComfyUI/GPU inference."""
import importlib.util
import sys
import types
from pathlib import Path
import pytest
from ud.comfy import profile_graph, validate_graph, extract_output
from ud.generation_settings import normalize_generation_settings
from ud.jobs import graph_for
from ud.rpg import foundation, parse_bio

@pytest.fixture
def local_node(tmp_path, monkeypatch):
    folder = types.ModuleType("folder_paths")
    folder.models_dir = str(tmp_path)
    folder.folder_names_and_paths = {}
    folder.add_model_folder_path = lambda cat, path: folder.folder_names_and_paths.update({cat:([path],set())})
    name = "qwen2.5-3b-instruct-q4_k_m.gguf"
    file = tmp_path / name
    file.write_bytes(b"stub, not a model")
    native = tmp_path / "Qwen2.5-3B-Instruct"
    native.mkdir()
    (native / "config.json").write_text('{}')
    (native / "model.safetensors").write_bytes(b"stub weights")
    folder.get_filename_list = lambda cat:[name,"not_a_model.txt","Qwen2.5-3B-Instruct/config.json"]
    folder.get_full_path_or_raise = lambda cat, selected:str(tmp_path / selected)
    monkeypatch.setitem(sys.modules,"folder_paths",folder)
    instances = []
    calls = []
    fake_torch = types.ModuleType("torch")
    from contextlib import nullcontext
    class Device:
        def __init__(self, kind, index=None): self.type, self.index = kind, index
        def __str__(self): return self.type
    class Tensor:
        shape = (1, 50)
        def to(self, device): return self
        def __getitem__(self, key): return self
        def tolist(self): return [42]
    fake_torch.device = Device
    fake_torch.float16, fake_torch.float32 = "float16", "float32"
    fake_torch.cuda = types.SimpleNamespace(is_available=lambda:True,current_device=lambda:0,empty_cache=lambda:None)
    fake_torch.random = types.SimpleNamespace(fork_rng=lambda **kw:nullcontext())
    fake_torch.inference_mode = nullcontext
    fake_torch.manual_seed = lambda seed:calls.append({"seed":seed})
    monkeypatch.setitem(sys.modules,"torch",fake_torch)
    monkeypatch.setitem(sys.modules,"gguf",types.ModuleType("gguf"))
    monkeypatch.setitem(sys.modules,"accelerate",types.ModuleType("accelerate"))
    fake_transformers = types.ModuleType("transformers")
    class Tokenizer:
        chat_template = "stub"
        pad_token_id = None
        eos_token_id = 1
        @classmethod
        def from_pretrained(cls, directory, **kw):
            assert kw["local_files_only"] and not kw["trust_remote_code"]
            assert kw.get("gguf_file") in (name, None)
            return cls()
        def apply_chat_template(self, messages, **kw):
            calls.append({"messages":messages});return "chat prompt"
        def __call__(self, prompt, **kw): return {"input_ids":Tensor(),"attention_mask":Tensor()}
        def decode(self, tokens, **kw):
            return 'Here is JSON: ```json\n{"first_name":"Ada","last_name":"Voss","personality":"quiet","biography":"A fictional adult.","motivation":"a place to call home"}\n```'
    class Model:
        def __init__(self, kw):
            self.kw=kw;self.moves=[];instances.append(self)
            self.config=types.SimpleNamespace(model_type="qwen2")
        @classmethod
        def from_pretrained(cls, directory, **kw): return cls(kw)
        def eval(self): return self
        def to(self, device): self.moves.append(str(device));return self
        def generate(self, **kw): calls.append(kw);return Tensor()
    fake_transformers.AutoTokenizer=Tokenizer
    fake_transformers.AutoModelForCausalLM=Model
    monkeypatch.setitem(sys.modules,"transformers",fake_transformers)
    spec=importlib.util.spec_from_file_location("underworld_text_test",Path(__file__).resolve().parents[1]/"comfy_custom_nodes/underworld_text/__init__.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    yield mod,instances,calls,name
    mod._close_cached()

def test_real_node_signature_matches_shipped_graph(local_node):
    mod,instances,calls,model=local_node
    p,g,_=profile_graph("local_gguf",params={"llm_model":model,"llm_context_size":4096,"llm_gpu_layers":0,"seed":44,"user_prompt":"fictional test"})
    objects={name:{"input":cls.INPUT_TYPES(),"output":list(cls.RETURN_TYPES)} for name,cls in mod.NODE_CLASS_MAPPINGS.items()}
    assert validate_graph(g,objects)==[]
    output=mod.UDLocalGGUF().generate(**g["1"]["inputs"])
    response=mod.UDTextOutput().output(output[0])["ui"]
    assert parse_bio(extract_output({"2":response},p))["first_name"]=="Ada"
    assert instances[0].kw["torch_dtype"]=="float32" and instances[0].kw["local_files_only"]
    assert calls[1]["seed"]==44
    assert calls[0]["messages"][1]["content"]=="fictional test"
    assert calls[2]["max_new_tokens"]==1024

def test_title_only_biography_can_cross_comfy_boundary(local_node):
    mod,_,_,_=local_node
    text='{"first_name":"The Last Passenger","last_name":"","personality":"quiet","biography":"A fictional dream entity.","motivation":"Find a door."}'
    import json
    parsed=json.loads(mod._json_text(text))
    assert parsed["first_name"]=="The Last Passenger" and parsed["last_name"]==""
    with pytest.raises(RuntimeError):
        mod._json_text(text.replace('"personality":"quiet"','"personality":""'))

def test_cache_cpu_gpu_and_bad_model(local_node):
    mod,instances,calls,model=local_node
    _,g,_=profile_graph("local_gguf",params={"llm_gpu_layers":0});kw=g["1"]["inputs"]
    node=mod.UDLocalGGUF()
    node.generate(**kw)
    node.generate(**{**kw,"seed":2345})
    assert len(instances)==1 and instances[0].moves==["cpu","cpu"]
    with pytest.raises(ValueError,match="partial"):
        node.generate(**{**kw,"gpu_layers":20})
    node.generate(**{**kw,"gpu_layers":-1})
    assert len(instances)==2 and instances[-1].moves==["cuda","cpu"]
    node.generate(**{**kw,"gpu_layers":-1,"keep_gpu_loaded":True})
    node.generate(**{**kw,"gpu_layers":-1,"keep_gpu_loaded":True,"seed":987})
    assert len(instances)==2 and instances[-1].moves[-2:]==["cuda","cuda"]
    node.generate(**kw);assert len(instances)==3
    with pytest.raises(ValueError,match="not found"):
        node.generate(**{**kw,"model":"bad.gguf"})
    with pytest.raises(ValueError,match="smaller"):
        node.generate(**{**kw,"context_size":1024,"max_tokens":1024})
    sys.modules["torch"].cuda.is_available=lambda:False
    with pytest.raises(RuntimeError,match="cannot access CUDA"):
        node.generate(**{**kw,"gpu_layers":-1})
    with pytest.raises(RuntimeError,match="complete biography JSON"):
        mod._json_text('{"first_name":"broken"}')

def test_native_safetensors_and_invalid_output_keeps_cache(local_node, monkeypatch):
    mod,instances,calls,_=local_node
    native="Qwen2.5-3B-Instruct/config.json"
    p,g,_=profile_graph("local_gguf",params={"llm_model":native,"llm_gpu_layers":-1})
    objects={name:{"input":cls.INPUT_TYPES(),"output":list(cls.RETURN_TYPES)} for name,cls in mod.NODE_CLASS_MAPPINGS.items()}
    assert validate_graph(g,objects)==[]
    node=mod.UDLocalGGUF()
    kw=g["1"]["inputs"]
    assert parse_bio(node.generate(**kw)[0])["first_name"]=="Ada"
    assert instances[-1].kw["use_safetensors"] is True
    assert "gguf_file" not in instances[-1].kw and instances[-1].kw["torch_dtype"]=="auto"
    assert "exact lowercase keys" in calls[0]["messages"][0]["content"]
    tokenizer=mod._cached_model[0]
    monkeypatch.setattr(tokenizer,"decode",lambda *args,**kwargs:'{"first_name":"Incomplete"}')
    response=node.generate(**{**kw,"seed":123})[0]
    assert response=='{"first_name":"Incomplete"}'
    assert len(instances)==1 and mod._cached_model is not None
    with pytest.raises(Exception): parse_bio(response)

def test_legacy_profile_and_parameter_migration():
    old={"bio_profile":"llama_server","llm_url":"http://127.0.0.1:8080","llm_model":"qwen2.5-7b","portrait_profile":"flux_gguf","temperature":0.4,"workflow_overrides":{"llama_server":{"map":{}},"flux_gguf":{"map":{}}}}
    s=normalize_generation_settings(old)
    assert s["bio_profile"]=="local_gguf" and "llm_url" not in s and "llm_model" not in s
    assert s["workflow_overrides"]=={"flux_gguf":{"map":{}}}
    assert old["bio_profile"]=="llama_server"
    name,p,g,_=graph_for(old,foundation(4),"bio")
    assert name=="local_gguf" and g["1"]["class_type"]=="UDLocalGGUF"
    assert g["1"]["inputs"]["temperature"]==0.4
    assert g["1"]["inputs"]["model"].endswith(".gguf")
    _,_,g,_=graph_for({"bio_profile":"local_gguf","llm_gpu_layers":-1,"llm_keep_gpu_loaded":True,"llm_context_size":8192,"llm_model":"chosen.gguf"},foundation(4),"bio")
    assert g["1"]["inputs"]["model"]=="chosen.gguf" and g["1"]["inputs"]["gpu_layers"]==-1
    assert g["1"]["inputs"]["keep_gpu_loaded"] is True and g["1"]["inputs"]["context_size"]==8192

def test_advanced_node_moves_parameters_and_returns_raw_metrics(local_node):
    import json
    mod,instances,calls,model=local_node
    p,g,_=profile_graph("local_transformers",params={"llm_model":model,"temperature":0.7,"top_p":0.71,"top_k":19,"min_p":0.05,"repeat_penalty":1.2,"llm_gpu_layers":0,"stop_sequences":'["END"]',"kv_cache":"disabled","cache_model":False})
    objects={name:{"input":cls.INPUT_TYPES(),"output":list(cls.RETURN_TYPES)} for name,cls in mod.NODE_CLASS_MAPPINGS.items()}
    assert validate_graph(g,objects)==[]
    raw,metrics=mod.UDLocalLLMAdvanced().generate(**g["1"]["inputs"])
    opts=calls[-1];assert opts["top_p"]==0.71 and opts["top_k"]==19 and opts["min_p"]==0.05 and opts["repetition_penalty"]==1.2
    assert opts["stop_strings"]==["END"] and opts["use_cache"] is False
    assert raw.startswith("Here is JSON") and json.loads(metrics)["tokens"]==1
    assert mod._cached_model is None
    response=mod.UDTextDiagnosticOutput().output(raw,metrics)["ui"]
    assert extract_output({"2":response},p)==raw

def test_legacy_node_description_contract_and_duplicate_keys(local_node):
    mod,_,_,_=local_node
    import json
    assert json.loads(mod._json_text('{"description":"An original fictional device."}')) == {"description":"An original fictional device."}
    with pytest.raises(RuntimeError):
        mod._json_text('{"description":"one","description":"two"}')
