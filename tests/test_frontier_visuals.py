"""Exact authored fictional Weird Western appearance, variants and art assets."""
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,image_prompt_data,biography_prompt
from ud import art_direction,flux,mission_backgrounds,mock
from ud.generation_settings import default_generation_settings
from ud.global_art import DB
from types import SimpleNamespace
@pytest.fixture(scope="module")
def world():
    rec=get_module("dead-mans-frontier");assert rec and rec["valid"],rec.get("errors") if rec else "missing Frontier"
    with module_scope("dead-mans-frontier",rec["data"]):yield rec["data"]

def test_all_144_frontier_manifestations(world):
    count=0
    for gid,profile in world["species"].items():
        for i,sub in enumerate(profile["subtypes"]):
            prompts=[]
            for form in sub["forms"]:
                state={"seed":1000+i,"faction_id":gid,"species":profile["species"],"subtype":sub["id"],"gender":"male","age":42,"form":form["value"],
                       "archetype":sub.get("allowed_classes",profile["allowed_classes"])[0],"skin":"deep warm-brown complexion","clothes":"weathered frontiersman coat"}
                data=image_prompt_data(state);text=data["content"]
                assert sub["name"] in text and sub["visual"]["anatomy"] in text
                assert form["value"] in text and "Hollow Territories" in text
                assert "Vesperbridge" not in text and "generic human" in text
                if gid=="specters":
                    assert "translucent" in text.lower() and "male presentation" in text and "deep warm-brown complexion" not in text
                if gid=="bonebound":assert "skeletal" in text.lower() and "deep warm-brown complexion" not in text
                prompts.append(text);count+=1
            assert len(set(prompts))==len(prompts)
    assert count==144

def test_frontier_style_bio_binding_and_shared_symbols(world):
    base=foundation(42,"custom",{"faction_id":"humans","subtype":world["species"]["humans"]["subtypes"][0]["id"],"rank":4})
    base["assigned_name"]={"first_name":"Ada","last_name":"Hawthorne"}
    text=image_prompt_data(base)["content"];settings=default_generation_settings()
    default=art_direction.compose_prompt(settings,"character_portrait",text);assert default["style_id"]=="cinematic-gothic-western"
    evolved={**base,"binding":{"id":"pale_watcher","level":1}}
    assert "faint pale ring of reflected light" in image_prompt_data(evolved)["content"] and "faint pale ring of reflected light" not in text
    assert "The Pale Watcher" in biography_prompt(evolved) and "The Pale Watcher" not in biography_prompt(base)
    assert "Hollow Territories" in mock.bio(42,biography_prompt(base))["biography"]
    for style in ("vintage-western-photo","gothic-oil-painting","dark-western-comic","cinematic-photorealism","antique-photo-portrait","stylized-horror-art","pulp-western-art"):
        assert art_direction.compose_prompt(settings,"character_portrait",text,{"style_id":style})["style_id"]==style
    settings["portrait_profile"]="flux_fp8_lora";settings["flux_config"]=flux.validate_config({"loras":[{"id":"style","model":"test-style.safetensors","trigger_words":"ink sketch","model_strength":.7}]})
    effective=art_direction.image_settings(settings,"character_portrait",overrides={"style_id":"dark-western-comic"})
    prompt=art_direction.compose_prompt(effective,"character_portrait",text)["prompt"]
    _,p,g,_=flux.image_graph(effective,prompt,base["seed"],composed=True)
    metadata=flux.graph_metadata(p,g,effective)
    assert "ink sketch" in metadata["prompt"] and "Hollow Territories" in metadata["prompt"]
    a=SimpleNamespace(id="installation-art",module_id="dead-mans-frontier",settings={},game_mode="progression")
    cat=mission_backgrounds.catalog(DB,a)
    assert len([r for r in cat.values() if r["category"]=="pact"])==6
    assert len([r for r in cat.values() if r["category"]=="relic"])==7
    scene_keys=["generic:mercys_end_"+state for state in ("dawn","dusk","black_sundown")]
    assert len({mission_backgrounds.prompt_for(cat[k]) for k in scene_keys})==3
    assert "no generated lettering" in mission_backgrounds.prompt_for(cat["generic:wanted_poster"])
