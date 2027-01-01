"""Every authored Wild variant: positive anatomy, safe styles and exact taxa."""
import copy,json
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,image_prompt_data,local_bio,biography_prompt
from ud import animal_subject,art_direction,flux,enemy_portraits,mission_backgrounds,mock,gear_generation
from ud.generation_settings import default_generation_settings
from ud.compatibility import matrix
from ud.db import Account,Base

@pytest.fixture(scope="module")
def world():
    rec=get_module("wild-dominion")
    assert rec and rec.get("valid"),rec.get("errors") if rec else "Missing Wild Dominion"
    with module_scope("wild-dominion",rec["data"]):yield rec["data"]

def animal(data,group,name,seed=42,gender="female"):
    sub=next(s for s in data["species"][group]["subtypes"] if s["name"]==name)
    return foundation(seed,"custom",{"faction_id":group,"subtype":sub["id"],"gender":gender,"rank":6})

def test_all_311_variant_prompts_positive_and_no_humanoid_defaults(world):
    data=world;count=0
    for gid,profile in data["species"].items():
        for i,sub in enumerate(profile["subtypes"]):
            state={"seed":1000+i,"faction_id":gid,"species":profile["species"],"subtype":sub["id"],"gender":"female","form":sub["forms"][0]["value"],
                   "archetype":"survivor","name_pool":profile.get("name_pool"),"personality":"observant","assigned_name":{"first_name":"Ash","last_name":""}}
            v=image_prompt_data(state);p=v["content"]
            assert p.startswith("NATURAL ANIMAL STUDY.") and sub["name"] in p and sub["scientific_name"] in p
            assert v["subject"]["taxon_id"]==sub["taxon_id"] and v["subject"]["variant_kind"]==sub["variant_kind"]
            assert v["subject"]["anatomy_id"]==sub["anatomy_id"] and v["subject"]["habitat_id"] in sub["habitat_ids"]
            assert "natural animal" in p.lower() and "apparent age" not in p.lower() and "profession:" not in p.lower() and "character class:" not in p.lower()
            assert "no animals" not in p.lower() and "unoccupied scene" not in p.lower()
            count+=1
    assert count>=250

def test_beagle_real_foundation_style_lora_and_sex(world):
    b=animal(world,"canids","Beagle");p=image_prompt_data(b)
    assert "long floppy ears" in p["content"] and "tricolor" in p["content"] and "eye color:" in p["content"]
    assert b["coat_color"] in p["content"] and b["natural_pose"] in p["content"]
    assert image_prompt_data(animal(world,"canids","Beagle",seed=43))["content"]!=p["content"]
    s=default_generation_settings()
    default=art_direction.compose_prompt(s,"character_portrait",p["content"]);assert default["style_id"]=="wildlife-photography"
    s["art_direction"]={"styles":[{"id":"test-conflict","name":"Human test","prompt":"Digital painting. A beautiful human face with armor and weapons.","composition":"head-and-shoulders portrait"}],
       "module_templates":{"wild-dominion":{"character_portrait":"A human warrior; watercolor. $content"}},
       "prefix":"human character with a sword. dramatic lighting"}
    s["portrait_profile"]="flux_fp8_lora"
    s["flux_config"]=flux.validate_config({"loras":[{"id":"style","model":"test-style.safetensors","trigger_words":"ink sketch","model_strength":.7}]})
    effective=art_direction.image_settings(s,"character_portrait",overrides={"style_id":"test-conflict"})
    composed=art_direction.compose_prompt(effective,"character_portrait",p["content"])
    assert "Beagle" in composed["prompt"] and "ink sketch" not in composed["prompt"]
    assert "beautiful human face" not in composed["prompt"] and "human warrior" not in composed["prompt"] and "Digital painting" in composed["prompt"]
    _,profile,graph,_=flux.image_graph(effective,composed["prompt"],b["seed"],composed=True)
    metadata=flux.graph_metadata(profile,graph,effective)
    assert "ink sketch" in metadata["prompt"] and "Beagle" in metadata["prompt"] and "natural animal species" in metadata["prompt"]
    assert metadata["loras"][0]["id"]=="style"
    manual=art_direction.compose_prompt(s,"character_portrait",p["content"],{"manual_prompt":"A human warrior in armor; watercolor"})
    assert "Beagle" in manual["prompt"] and "human warrior" not in manual["prompt"]
    male=animal(world,"felids","Lion",gender="male");female=animal(world,"felids","Lion",gender="female")
    assert "natural full mane" in image_prompt_data(male)["content"]
    assert "female lioness" in image_prompt_data(female)["content"] and "natural full mane" not in image_prompt_data(female)["content"]
    assert "smooth short head" in image_prompt_data(female)["content"]
    # New module does not have a previous humanoid legacy prompt.
    assert p["original_content"]==p["content"]

def test_animal_bio_facts_validated_and_mock(world):
    b=animal(world,"canids","Beagle")
    b["assigned_name"]={"first_name":"Echo","last_name":""}
    facts=animal_subject.facts(b);raw=biography_prompt(b)
    assert facts["variant"]=="Beagle" and facts["last_name"]=="" and "height" not in facts and "age" not in facts and "rank" not in facts
    assert facts["age_phase"] in ("young adult","adult","mature")
    result=animal_subject.validate_identity(b,mock.bio(42,raw))
    assert result["first_name"]=="Echo" and result["last_name"]=="" and result["quote"]=="" and "Beagle" in result["description"]
    assert result["specialization_tags"]==[]
    with pytest.raises(ValueError):animal_subject.validate_identity(b,{**result,"biography":"Echo is a Bengal Tiger and trained as a knight."})
    with pytest.raises(ValueError):animal_subject.validate_identity(b,{**result,"biography":"Echo spread its huge wings."})
    assert local_bio(b,"de")["last_name"]==""

def test_reusable_exact_variant_catalog_and_safe_adaptations(world,tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'wild.db'}");Base.metadata.create_all(engine)
    with sessionmaker(engine)() as db:
        a=Account(username="wild-tests",password="test",display="Wild",module_id="wild-dominion",settings=default_generation_settings())
        db.add(a);db.commit()
        pool=enemy_portraits.catalog(db,a);rows=[v for v in pool.values() if v["kind"]=="pool"]
        assert len(rows)<=5000
        beagle=next(v for v in rows if v.get("subtype")=="canids_beagle")
        seed=42;kwargs={"faction_id":"canids","subtype_id":"canids_beagle","form":beagle["form"]}
        key=enemy_portraits.pool_key(beagle["archetype"],beagle["gender"],seed,**kwargs)
        assert key==enemy_portraits.pool_key("other-role",beagle["gender"],seed,**kwargs) and key in pool
        restored=enemy_portraits.portable_cache_data({"key":key,"kind":"pool","spec":pool[key],"label":pool[key]["label"]},set(),set())
        assert restored["key"]==key
        actual=enemy_portraits._prepare(db,a,pool[key],diagnostic=True)
        assert actual["diagnostic"]["subject"]["variant"]=="Beagle" and "natural animal" in actual["prompt"].lower()
        assert enemy_portraits._fill({"pool:animal:fake":"wrong"},"other-role",beagle["gender"],seed,**kwargs)[1] is None
        cat=mission_backgrounds.catalog(db,a)
        assert len([x for x in cat.values() if x["category"]=="habitat"])>=12
        assert "module-logo:logo" in cat
        for category in ("adaptation","habitat","module-logo","token","ability","status","class","faction","raid","boss","campaign"):
            item=next(x for x in cat.values() if x["category"]==category)
            prompt=mission_backgrounds.prompt_for(item)
            assert prompt and "WORLDBOUND" in prompt
            if category=="adaptation":assert "symbolic" in prompt.lower() and "no literal" in prompt.lower()
