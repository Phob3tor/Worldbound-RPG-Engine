"""Arcane prompt correctness, morphology, lore and asset definitions."""
import asyncio,copy,json,io
import pytest
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.content import module_scope,read
from ud.rpg import foundation,image_prompt,biography_prompt,local_bio
from ud.names import choose_name
from ud.compatibility import candidates
from ud import mock,comfy,gear_generation,mission_backgrounds as mb,shared_assets
from ud.generation_settings import default_generation_settings
from ud.gear_rules import roll_gear
from ud.db import Account,Base
from ud.enemy_portraits import catalog as enemy_catalog,pool_key


def test_all_arcane_peoples_and_distinct_construct_elemental_portraits():
    with module_scope("arcane-realms"):
        species=read("species");names=read("names");assert len(species)==16
        distinct={}
        for fid,profile in species.items():
            for subtype in profile["subtypes"]:
                sid=subtype["id"];allowed=candidates(fid,sid);assert allowed
                base=foundation(802,"custom",{"faction_id":fid,"subtype":sid,"archetype":next(iter(allowed)),"gender":"female"})
                base["assigned_name"]=choose_name(base);pair=base["assigned_name"];bio=local_bio(base)
                assert pair["first_name"]==bio["first_name"] and pair["last_name"]==bio["last_name"]
                assert base["faction_id"]==fid and base["subtype"]==sid
                text=image_prompt(base)
                assert "Arcane Realms" in text and profile["name"] in text
                assert subtype["portrait_hint"] in text and profile["portrait_hint"] in text
                if profile.get("biological") is False:
                    assert "apparent age" not in text and "years old" not in text and profile["visual"]["anatomy"].rstrip(".") in text
                    facts=json.loads(biography_prompt(base,"en").split("Character: ",1)[1])
                    assert facts["nonbiological"] and "gender" not in facts and facts["identity_presentation"]=="female"
                    assert "hair_color" not in facts and facts["subtype"]==sid
                    distinct[fid,sid]=text
        assert distinct["elementals","fire"]!=distinct["elementals","water"]
        assert distinct["constructs","stone_guardian"]!=distinct["constructs","metal_golem"]
        assert pool_key("sorcerer","female",1,"elementals","fire")!=pool_key("sorcerer","female",1,"elementals","water")


def test_arcane_gear_and_catalog_lore_graph_with_mock_outputs(tmp_path):
    with module_scope("arcane-realms"):
        settings=default_generation_settings()
        item=roll_gear(44,enemy_rank=2,level=22)
        _,p,g,h=gear_generation.graph_for(settings,item,"portrait")
        assert "Arcane Realms" in g["4"]["inputs"]["text"] and "medium-gray" in g["4"]["inputs"]["text"]
        _,p,g,h=gear_generation.graph_for(settings,item,"bio")
        assert "Arcane Realms" in g["1"]["inputs"]["system_prompt"]
        asyncio.run(mock.execute("arcane-gear","test",g))
        desc=gear_generation.parse_description(comfy.extract_output(mock.history["arcane-gear"]["outputs"],p));assert "Eldervale" in desc
        eng=create_engine(f"sqlite:///{tmp_path/'catalog.db'}");Base.metadata.create_all(eng)
        with sessionmaker(eng)() as db:
            a=Account(username="a",password="test",display="A",settings=settings,module_id="arcane-realms")
            db.add(a);db.commit();assets=mb.catalog(db,a);foes=enemy_catalog(db,a)
            for category in ("item-set","craft-station","craft-category","recipe","socket","component","enchantment","resource","summon","material"):
                found=next(x for x in assets.values() if x["category"]==category)
                prompt=mb.prompt_for(found)
                assert "Arcane Realms" in prompt
                if category!="summon":assert "centered horizontally and vertically" in prompt and "medium-gray" in prompt
                else:assert found["asset_type"]=="portrait"
                data={**found,"seed":44,"generation":{"lore_language":"de"}}
                name,p,g,h=mb.lore_graph(settings,data)
                assert "Arcane Realms" in g["1"]["inputs"]["system_prompt"] and found["label"] in g["1"]["inputs"]["user_prompt"]
                asyncio.run(mock.execute("arcane-lore-"+category,"test",g))
                text=gear_generation.parse_description(comfy.extract_output(mock.history["arcane-lore-"+category]["outputs"],p))
                assert "[MOCK]" in text and found["label"] in text and "Katalogeintrag" in text
            assert any(":elementals:fire:" in k for k in foes) and any(":elementals:water:" in k for k in foes)


def test_lore_index_language_isolation_and_corruption(tmp_path,monkeypatch):
    for module in ("underworld-dynasty","modern-horror"):
        (tmp_path/module/"assets").mkdir(parents=True)
    monkeypatch.setattr(shared_assets,"module_path",lambda module_id=None:tmp_path/(module_id or "underworld-dynasty"))
    with module_scope("underworld-dynasty"):
        key="material:components"
        shared_assets.store_shared_lore("underworld-dynasty",key,"en","A fictional material from an urban workshop.","mock")
        shared_assets.store_shared_lore("underworld-dynasty",key,"de","Ein fiktives Material einer Werkstatt.","mock")
        assert "urban workshop" in shared_assets.shared_lore("underworld-dynasty","en")[key]["description"]
        assert "Werkstatt" in shared_assets.shared_lore("underworld-dynasty","de")[key]["description"]
        assert shared_assets.shared_lore("modern-horror","en")=={}
        f=tmp_path/"underworld-dynasty/assets/generated/lore.json"
        f.write_text("corrupted")
        with pytest.raises(ValueError):shared_assets.store_shared_lore("underworld-dynasty",key,"en","New description should fail.","mock")
        assert f.read_text()=="corrupted"
