"""A playable archetype cannot leak humanoid anatomy into authored sea monsters."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Base
from ud.content import module_scope
from ud import enemy_portraits as ep
from ud.art_direction import BUILTINS
from ud.generation_settings import default_generation_settings
from ud.comfy import validate_graph
from ud.mock import schema

def test_authored_creature_prompts_stay_distinct(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'tides.db'}")
    Base.metadata.create_all(engine)
    with module_scope("tides-of-fortune"),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="monster",password="x",display="monster",module_id="tides-of-fortune",settings=default_generation_settings())
        db.add(a);db.commit()
        catalog=ep.catalog(db,a)
        monsters=[x for x in catalog.values() if x["kind"]=="boss" and x.get("portrait_subject_override")]
        assert any("kraken" in x["label"].lower() for x in monsters)
        assert any("leviathan" in x["label"].lower() for x in monsters)
        for spec in monsters:
            data=ep._prepare(db,a,spec,diagnostic=True)
            assert spec["portrait_hint"].rstrip(".") in data["prompt"]
            assert data["diagnostic"]["subject"] is None
            assert data["diagnostic"]["subject_parts"][0]["label"]=="Authored creature anatomy and composition"
            for style in ("oil-painting","western-comic"):
                a.settings={**a.settings,"art_direction":{"global_style":style}}
                _,p,g,_=ep.graph_for(ep._settings(a,"boss_portrait"),data)
                node,field=p["map"]["prompt"]
                prompt=g[node]["inputs"][field]
                assert spec["portrait_hint"].rstrip(".") in prompt and BUILTINS[style]["prompt"] in prompt
                assert not validate_graph(g,schema())
        for spec in [x for x in catalog.values() if x["kind"]=="boss" and not x.get("portrait_subject_override")][:1]:
            data=ep._prepare(db,a,spec,diagnostic=True)
            assert "Authored creature anatomy and composition" not in [x["label"] for x in data["diagnostic"]["subject_parts"]]
