"""Model-independent FLUX settings and graph regression tests."""
import io
import pytest
from PIL import Image
from ud import flux
from ud.art_direction import image_settings,compose_prompt
from ud.comfy import validate_graph
from ud.mock import schema
from ud.generation_settings import default_generation_settings

@pytest.mark.parametrize("profile,model",[("flux_gguf","local-alternative.gguf"),("flux_fp8","alternate-fp8.safetensors"),("flux_fp8_split","split-fp8.safetensors")])
def test_dynamic_chain_cfg_guidance_and_clip(profile,model):
    s=default_generation_settings()
    s.update(portrait_profile=profile,model=model)
    s["flux_config"]=flux.validate_config({"parameters":{"cfg":2.5,"flux_guidance":3.5,"negative_prompt":"bad hands","steps":12,"sampler":"euler","scheduler":"simple","denoise":0.95},"loras":[
        {"id":"two","model":"armor.safetensors","model_strength":0.6,"clip_strength":0.4,"order":2},
        {"id":"one","model":"style.safetensors","model_strength":0.8,"trigger_words":"ink sketch","order":1,"artstyles":["anime"]},
        {"id":"off","model":"never.safetensors","enabled":False}]})
    effective=image_settings(s,"character_portrait",overrides={"style_id":"anime"})
    actual=compose_prompt(effective,"character_portrait","an adult fictional character")
    _,p,g,h=flux.image_graph(effective,actual["prompt"],77,composed=True)
    assert not validate_graph(g,schema())
    m=flux.graph_metadata(p,g,effective)
    assert m["seed"]==77 and m["parameters"]["cfg"]==2.5 and m["parameters"]["flux_guidance"]==3.5
    assert "anime" in m["prompt"] and m["prompt"].endswith("ink sketch")
    assert [x["id"] for x in m["loras"]]==["one","two"]
    sampler=next(n for n in g.values() if n["class_type"]=="KSampler")
    lora2=g[sampler["inputs"]["model"][0]]
    assert lora2["class_type"]=="LoraLoader" and lora2["inputs"]["strength_clip"]==0.4
    lora1=g[lora2["inputs"]["model"][0]]
    assert lora1["inputs"]["lora_name"]=="style.safetensors"
    assert g[sampler["inputs"]["positive"][0]]["class_type"]=="FluxGuidance"
    assert g[sampler["inputs"]["negative"][0]]["inputs"]["text"]=="bad hands"

def test_no_lora_selected_bypasses_legacy_placeholder():
    s=default_generation_settings();s["portrait_profile"]="flux_fp8_lora";s["flux_config"]=flux.validate_config({"loras":[]})
    e=flux.image_settings(s,"item")
    _,_,g,_=flux.image_graph(e,"artifact",1)
    assert not any(n["class_type"].startswith("LoraLoader") for n in g.values())
    assert not validate_graph(g,schema())

def test_legacy_defaults_and_fixed_seed_category_overrides():
    s=default_generation_settings();e=flux.image_settings(s,"item")
    _,p,g,h=flux.image_graph(e,"item",99)
    assert p["_effective"]["cfg"]==s["guidance"] and p["_effective"]["seed"]==99
    s["flux_config"]=flux.validate_config({"parameters":{"width":512,"seed_mode":"fixed","seed":44},"categories":{"item":{"width":128,"height":128},"character_portrait":{"width":384}}})
    e=flux.image_settings(s,"item")
    _,p,g,h=flux.image_graph(e,"item",99)
    assert (p["_effective"]["width"],p["_effective"]["height"],p["_effective"]["seed"])==(128,128,44)
    e=flux.image_settings(s,"item",overrides={"width":256})
    assert e["width"]==256

def test_invalid_and_unsupported_settings_fail_clearly():
    with pytest.raises(ValueError):flux.validate_config({"loras":[{"id":"test","model":"../../bad.safetensors"}]})
    with pytest.raises(ValueError):flux.validate_config({"presets":[{"id":"bad","name":"Broken","lora_ids":["none"]}]})
    s=default_generation_settings();s["flux_config"]=flux.validate_config({"parameters":{"model_precision":"fp8_e4m3fn"}})
    with pytest.raises(flux.WorkflowError,match="model_precision"):flux.image_graph(flux.image_settings(s,"item"),"item",1)
    s["flux_config"]=flux.validate_config({"parameters":{"negative_prompt":"artifact"}})
    with pytest.raises(flux.WorkflowError,match="CFG"):flux.image_graph(flux.image_settings(s,"item"),"item",1)
    s["flux_config"]=flux.validate_config({"parameters":{"batch_size":2}})
    with pytest.raises(flux.WorkflowError,match="Batch size"):flux.image_graph(flux.image_settings(s,"item"),"item",1)
    assert flux.image_graph(flux.image_settings(s,"item"),"item",1,lab=True)[1]["_effective"]["batch_size"]==2

def test_presets_scopes_and_explicit_empty_selection():
    s=default_generation_settings();s["flux_config"]=flux.validate_config({"loras":[{"id":"style","model":"style.safetensors"},{"id":"armor","model":"armor.safetensors","categories":["equipment"]}],"presets":[{"id":"armor","name":"Armor","categories":["equipment"],"lora_ids":["armor"]}]})
    assert [x["id"] for x in flux.image_settings(s,"equipment")["_loras"]]==["armor"]
    assert [x["id"] for x in flux.image_settings(s,"character_portrait")["_loras"]]==["style"]
    assert flux.image_settings(s,"equipment",overrides={"lora_ids":[]})["_loras"]==[]

def test_image_retries_definitive_node_error_and_persists_transitions():
    import asyncio
    class Backend:
        submissions=0
        async def objects(self):return schema()
        async def submit(self,g):
            self.submissions+=1;return f"pid-{self.submissions}"
        async def wait(self,pid,progress):
            if pid=="pid-1":raise flux.WorkflowError("ComfyUI node execution error: test")
            return {"success":pid}
    b=Backend();s=flux.image_settings(default_generation_settings(),"item")
    _,_,g,_=flux.image_graph(s,"item",1)
    state={};changes=[]
    output=asyncio.run(flux.wait_image(b,g,s,state,persist=lambda patch,step:changes.append((dict(patch),step))))
    assert output=={"success":"pid-2"} and b.submissions==2
    assert changes[0][0]["portrait_prompt_id_submitting"] is True
    assert changes[1][0]["portrait_prompt_id"]=="pid-1"
    assert changes[2][0]["portrait_prompt_id_retries"]==1
    assert state["portrait_prompt_id"]=="pid-2"
    assert not state["portrait_prompt_id_submitting"]

def test_image_known_timeout_does_not_duplicate_submission_and_ambiguous_request_requires_manual_retry():
    import asyncio
    class Backend:
        submissions=0
        async def objects(self):return schema()
        async def submit(self,g):
            self.submissions+=1;return "new"
        async def wait(self,pid,progress):raise flux.WorkflowError("Timed out waiting for ComfyUI; retry will resume known prompt ID")
    b=Backend();s=flux.image_settings(default_generation_settings(),"item")
    _,_,g,_=flux.image_graph(s,"item",1)
    state={"portrait_prompt_id":"previous"}
    with pytest.raises(flux.WorkflowError,match="Timed out"):
        asyncio.run(flux.wait_image(b,g,s,state))
    assert b.submissions==0 and state["portrait_prompt_id"]=="previous"
    with pytest.raises(flux.WorkflowError,match="retry manually"):
        asyncio.run(flux.wait_image(b,g,s,{"portrait_prompt_id_submitting":True}))
    assert b.submissions==0

def test_lab_manual_prompt_overrides_composition():
    from types import SimpleNamespace
    owner=SimpleNamespace(settings=default_generation_settings())
    request=flux.TestRequest(prompt="subject that must not appear",manual_prompt="A single blue amphora.",artstyle="anime",seed=99)
    resolved,prompt,seed=flux.lab_settings(owner,request)
    assert prompt=="A single blue amphora."
    assert seed==99
    assert "anime" == resolved["_artstyle"]
