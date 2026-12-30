"""Modular graph/prompt contracts and safe shared media storage."""
import asyncio,copy,io,json
from pathlib import Path
from PIL import Image
import pytest
from ud.content import module_scope
from ud import comfy,mock,shared_assets,gear_generation,generation_settings
from ud.generation_settings import default_generation_settings
from ud.jobs import graph_for
from ud.rpg import foundation,image_prompt,biography_prompt,biography_system_prompt
from ud.profile_avatar import avatar_graph
from ud.relationship_lore import _graph as relationship_graph


@pytest.mark.parametrize("module,style",[("underworld-dynasty","urban noir"),("modern-horror","Modern Horror")])
def test_module_portrait_item_relationship_graphs(module,style):
    with module_scope(module):
        s=default_generation_settings();base=foundation(500,"standard")
        base["assigned_name"]={"first_name":"Selene","last_name":"Vale"}
        p,g,h=graph_for(s,base,"portrait")[1:]
        text=g["4"]["inputs"]["text"]
        assert style in text
        p,g,h=graph_for(s,base,"bio")[1:]
        assert "Selene" in g["1"]["inputs"]["user_prompt"]
        assert g["1"]["inputs"]["system_prompt"]==biography_system_prompt()
        assert mock.schema()["UDLocalGGUF"]["output"]==["STRING"]
        assert not comfy.validate_graph(g,mock.schema())
        item={"seed":100,"name":"Fictional Midnight Relic","slot":"tool","rarity":4,"visual":"engraved silver and amethyst relic"}
        _,p,g,h=gear_generation.graph_for(s,item,"portrait")
        assert "centered horizontally and vertically" in g["4"]["inputs"]["text"] and "medium-gray" in g["4"]["inputs"]["text"]
        assert style in g["4"]["inputs"]["text"]
        _,p,g,h=gear_generation.graph_for(s,item,"bio")
        assert style in g["1"]["inputs"]["system_prompt"]
        asyncio.run(mock.execute("gear-"+module,"test",g))
        output=mock.history["gear-"+module]["outputs"]
        desc=gear_generation.parse_description(comfy.extract_output(output,p))
        assert item["name"] in desc and "[MOCK]" in desc
        if module=="modern-horror":assert "Veil" in desc
        p,g=relationship_graph(s,{"names":["Selene Vale","Alistair Cross"],"together":3},100)
        assert style in g["1"]["inputs"]["system_prompt"]
        asyncio.run(mock.execute("rel-"+module,"test",g))
        desc=gear_generation.parse_description(comfy.extract_output(mock.history["rel-"+module]["outputs"],p))
        assert "Selene Vale" in desc
        p,g,h=avatar_graph(s,{"subject":"","base":{"seed":100}})
        assert ("Urban-noir" if module=="underworld-dynasty" else "Modern Horror") in g["4"]["inputs"]["text"]
        assert g["6"]["inputs"]["width"]==g["6"]["inputs"]["height"]


def test_optional_module_workflow_and_generation_defaults(tmp_path,monkeypatch):
    # Existing global profiles are still present. An optional module API graph
    # requires no changes to engine code and may vary model/LoRA/resolution.
    global_profiles=json.loads((comfy.WORKFLOWS/"workflow_profiles.json").read_text())
    spec=copy.deepcopy(global_profiles["flux_gguf"])
    source=comfy.WORKFLOWS/spec["file"]
    f=tmp_path/"workflows";f.mkdir();(f/"portrait.json").write_bytes(source.read_bytes())
    spec["file"]="workflows/portrait.json"
    cfg={"defaults":{"model":"custom-model.gguf","width":384,"comfy_url":"http://should-not-override:1234"},
         "workflow_profiles":{"custom_portrait":spec},"prompt_prefix":"Custom world style.","prompt_suffix":"End world style."}
    monkeypatch.setattr(comfy,"read",lambda key,default=None:cfg if key=="generation" else default)
    monkeypatch.setattr(generation_settings,"read",lambda key,default=None:cfg if key=="generation" else default)
    monkeypatch.setattr(comfy,"module_path",lambda:tmp_path)
    defaults=default_generation_settings()
    assert defaults["model"]=="custom-model.gguf" and defaults["width"]==384
    assert defaults["comfy_url"]=="http://host.docker.internal:8188"
    profile,g,digest=comfy.profile_graph("custom_portrait",params={"prompt":"A hero","seed":1})
    assert g["4"]["inputs"]["text"]=="Custom world style. A hero End world style."
    assert "flux_fp8" in comfy.load_profiles()
    spec["file"]="../outside.json"
    with pytest.raises(comfy.WorkflowError):comfy.profile_graph("custom_portrait")


def test_optional_alpha_shared_storage_and_invalid_index(tmp_path,monkeypatch):
    for module in ("underworld-dynasty","modern-horror"):
        (tmp_path/module/"assets").mkdir(parents=True)
    monkeypatch.setattr(shared_assets,"module_path",lambda module_id=None:tmp_path/(module_id or "underworld-dynasty"))
    with module_scope("modern-horror"):
        buf=io.BytesIO();Image.new("RGBA",(64,64),(10,20,30,0)).save(buf,"PNG")
        mid=shared_assets.store_shared("modern-horror","background","ability:test-icon",buf.getvalue(),
                         {"format":"png","settings":{"comfy_url":"PRIVATE","width":64},"seed":3,"prompt":"test"})
        actual=shared_assets.shared_path("modern-horror",mid)
        assert actual.suffix==".png" and shared_assets.shared_path("underworld-dynasty",mid) is None
        with Image.open(actual) as im:assert im.mode=="RGBA" and im.getpixel((0,0))[3]==0
        record=shared_assets.shared_records("background")["ability:test-icon"]
        assert record["id"]==mid and "comfy_url" not in record["settings"]
        folder=actual.parent
        (folder/"index.json").write_text("corrupted")
        with pytest.raises(ValueError):shared_assets.store_shared("modern-horror","background","ability:test-icon",buf.getvalue(),{"format":"png"})
        assert (folder/"index.json").read_text()=="corrupted" and actual.is_file()
