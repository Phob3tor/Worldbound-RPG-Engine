"""Fictional microforms: all authored morphologies, exact prompts and shared art."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,image_prompt_data,local_bio,biography_prompt
from ud import micro_subject,art_direction,flux,enemy_portraits,mission_backgrounds,mock,gear_generation,llm_management
from ud.generation_settings import default_generation_settings
from ud.db import Account,Base

@pytest.fixture(scope="module")
def world():
    rec=get_module("microcosmos")
    assert rec and rec.get("valid"),rec.get("errors") if rec else "Missing Microcosmos"
    with module_scope("microcosmos",rec["data"]):yield rec["data"]

def specimen(data,gid=None,seed=42):
    gid=gid or next(iter(data["species"]))
    sub=data["species"][gid]["subtypes"][0]
    return foundation(seed,"custom",{"faction_id":gid,"subtype":sub["id"],"rank":3})

def test_all_morphologies(world):
    count=0
    for gid,profile in world["species"].items():
        for i,sub in enumerate(profile["subtypes"]):
            for form in sub["forms"]:
                state={"seed":1000+i,"faction_id":gid,"species":profile["species"],"subtype":sub["id"],"gender":"nonbinary","form":form["value"],
                       "assigned_name":{"first_name":"Echoform","last_name":""}}
                raw=image_prompt_data(state);prompt=raw["content"]
                assert prompt.startswith(micro_subject.MARKER) and sub["name"].casefold() not in prompt.casefold() and sub["visual"]["anatomy"] in prompt
                assert raw["subject"]["taxon_id"]==sub["taxon_id"] and raw["subject"]["habitat_id"] in sub["habitat_ids"]
                assert "faceless" in prompt.lower() and "apparent age" not in prompt.lower() and "human occupation" not in prompt.lower()
                assert "natural optical tint" in prompt and "no organism portraits" not in prompt.lower() and "space for the interface" not in prompt.lower()
                assert "gender" not in raw["subject"] and "age" not in raw["subject"]
                count+=1
    assert len(world["species"])==16 and count>=240

def test_style_lora_and_local_identity(world):
    b=specimen(world);p=image_prompt_data(b);f=micro_subject.facts(b)
    assert f["last_name"]=="" and all(k not in f for k in ("gender","age","height","rank","class","scientific_name"))
    s=default_generation_settings()
    default=art_direction.compose_prompt(s,"character_portrait",p["content"])
    assert default["style_id"]=="color-microscopy"
    s["art_direction"]={"styles":[{"id":"test-conflict","name":"Human test","prompt":"Digital painting. A beautiful human face with armor and weapons.","composition":"head-and-shoulders portrait"}],
       "module_templates":{"microcosmos":{"character_portrait":"A human warrior; watercolor. $content"}},
       "prefix":"human character with a sword. dramatic lighting"}
    s["portrait_profile"]="flux_fp8_lora"
    s["flux_config"]=flux.validate_config({"loras":[{"id":"style","model":"test-style.safetensors","trigger_words":"ink sketch","model_strength":.7}]})
    effective=art_direction.image_settings(s,"character_portrait",overrides={"style_id":"test-conflict"})
    composed=art_direction.compose_prompt(effective,"character_portrait",p["content"])
    assert f["variant"].casefold() not in composed["prompt"].casefold() and f["visible_morphology"] in composed["prompt"] and "Digital painting" in composed["prompt"]
    assert "beautiful human face" not in composed["prompt"] and "human warrior" not in composed["prompt"]
    _,profile,graph,_=flux.image_graph(effective,composed["prompt"],b["seed"],composed=True)
    metadata=flux.graph_metadata(profile,graph,effective)
    assert "ink sketch" in metadata["prompt"] and f["visible_morphology"] in metadata["prompt"] and "fictional microform shape" in metadata["prompt"]
    assert metadata["loras"][0]["id"]=="style"
    path=world["development"]["evolution"]["paths"][0];node=path["nodes"][0]
    evolved={**b,"evolution":{"path":path["id"],"nodes":[node["id"]]}}
    assert "marks the evolved game form" in image_prompt_data(evolved)["content"] and "marks the evolved game form" not in p["content"]
    assert f["visible_morphology"] in image_prompt_data(evolved)["content"]
    assert "evolution" not in b or b["evolution"].get("nodes",[])==[]
    output=micro_subject.validate_identity(b,mock.bio(42,biography_prompt(b)))
    assert output["last_name"]=="" and f["variant"] in output["description"] and output["specialization_tags"]==[]
    with pytest.raises(ValueError):micro_subject.validate_identity(b,{**output,"biography":"A humanoid warrior with eyes."})
    with pytest.raises(ValueError):micro_subject.validate_identity(b,{**output,"biography":"A laboratory cultivation protocol."})
    with pytest.raises(ValueError):llm_management.description_result({"description":"A laboratory cultivation protocol for an imaginary specimen."})
    for lang in ("en","de","fr","es","pt","it","pl","nl"):assert local_bio(b,lang)["last_name"]==""

def test_reusable_exact_morphology_and_assets(world,tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'micro.db'}");Base.metadata.create_all(engine)
    with sessionmaker(engine)() as db:
        a=Account(username="micro-tests",password="test",display="Micro",module_id="microcosmos",settings=default_generation_settings());db.add(a);db.commit()
        pool=enemy_portraits.catalog(db,a);rows=[v for v in pool.values() if v["kind"]=="pool"]
        assert rows and len(rows)<=5000
        row=rows[0];seed=42
        kwargs={"faction_id":row["faction_id"],"subtype_id":row["subtype"],"form":row["form"]}
        key=enemy_portraits.pool_key(row["archetype"],row["gender"],seed,**kwargs)
        assert key.startswith("pool:microform:") and key in pool and key==enemy_portraits.pool_key("other-role",row["gender"],seed,**kwargs)
        restored=enemy_portraits.portable_cache_data({"key":key,"kind":"pool","spec":pool[key],"label":pool[key]["label"]},set(),set())
        assert restored["key"]==key
        prepared=enemy_portraits._prepare(db,a,pool[key],diagnostic=True)
        assert prepared["diagnostic"]["subject"]["subtype"]==row["subtype"] and micro_subject.MARKER in prepared["prompt"]
        assert enemy_portraits._fill({"pool:microform:fake":"wrong"},"other-role",row["gender"],seed,**kwargs)[1] is None
        cat=mission_backgrounds.catalog(db,a)
        for category in ("mutation","colony","adaptation","habitat","module-logo","token","ability","status","class","faction","raid","boss","campaign","resource"):
            item=next(x for x in cat.values() if x["category"]==category)
            prompt=mission_backgrounds.prompt_for(item)
            assert prompt and "WORLDBOUND" in prompt
