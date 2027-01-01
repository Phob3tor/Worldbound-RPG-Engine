"""Actual portrait/asset entry points for the 19th world's authored analogue media."""
import xml.etree.ElementTree as ET
import json
from ud.content import module_scope,read,module_path
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data,local_bio
from ud.compatibility import candidates
from ud.groupings import member_eligible
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb,shared_assets as shared
from ud.prompts import render

MID='last_broadcast'

def test_media_forms_default_network_override_and_guest():
    with module_scope(MID):
        defaults=default_generation_settings()
        rules=read("generation")["subject_visual_styles"]
        assert len(rules["forms"])==14 and len(rules["networks"])==12
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="analog-broadcast-80s"
        net=next(x for x in read("groupings") if x["id"]=="network")["members"]
        for fid,form in rules["forms"].items():
            sp=read("species")[fid];sub=sp["subtypes"][0]
            clazz=next(iter(candidates(fid,sub["id"])))
            network=next(x["id"] for x in net if member_eligible(x,clazz,fid,sp["species"]))
            b=foundation(117,"custom",{"rank":1,"faction_id":fid,"subtype":sub["id"],"form":sub["forms"][0]["value"],"archetype":clazz,"groups":{"network":network}})
            info=image_prompt_data(b)
            c=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",info["content"])
            assert "WB_VISUAL_CONTEXT" not in c["prompt"]
            assert sp["visual"]["anatomy"] in c["prompt"],fid
            assert form["required"] in c["prompt"],fid
            assert any(x["label"]=="Network default style" and "1980s" in x["text"] or x["label"]=="Network default style" for x in c["parts"]),fid
            assert any(x["label"]=="Existence form default medium" for x in c["parts"]),fid
            assert ("years old" in info["content"])==(fid in ("live_action_human","cel_animated_human") and (b.get("broadcast_identity",{}).get("visible_age",b.get("age")) is not None)),(fid,b.get("broadcast_identity"),info["content"])
            if form["protected"] and fid!="cel_animated_human":
                assert "skin" not in info["visual_definition"]["traits"],fid
            custom={**defaults,"art_direction":{"styles":[{"id":"my-painting","name":"My painting","prompt":"An oil painting. Turn into an ordinary human with human skin."}],"global_style":"my-painting"}}
            alt=art.compose_prompt(art.image_settings(custom,"character_portrait"),"character_portrait",info["content"])
            assert "oil painting" in alt["prompt"]
            assert form["required"] in alt["prompt"],fid
            assert not any(x["label"]=="Network default style" for x in alt["parts"])
            if form["protected"]:assert "Turn into an ordinary human" not in alt["prompt"],fid
            manual=art.compose_prompt(defaults,"character_portrait",info["content"],{"manual_prompt":"Portrait of an ordinary human with human skin.","style_id":"watercolor"})
            assert form["required"] in manual["prompt"] and sp["visual"]["anatomy"] in manual["prompt"],fid
            guest={**b,"form":sub["forms"][1]["value"]}
            g=art.compose_prompt(art.image_settings(custom,"character_portrait"),"character_portrait",image_prompt_data(guest)["content"])
            assert "guest illustration must depict" in g["prompt"] and "hand-inked cel outlines" in g["prompt"],fid
            assert local_bio(b)["biography"]
        print("PASS 14 original and 14 optional guest forms with network, user style and manual precedence")

def test_all_visual_subtypes_and_bounded_compact_shared_pool():
    with module_scope(MID):
        sp=read("species"); n=0
        for fid,profile in sp.items():
            for subtype in profile["subtypes"]:
                cl=next(iter(candidates(fid,subtype["id"])))
                b=foundation(7+n,"custom",{"rank":1,"faction_id":fid,"subtype":subtype["id"],"archetype":cl})
                p=art.compose_prompt(default_generation_settings(),"character_portrait",image_prompt_data(b)["content"])
                assert subtype["visual"]["details"] in p["prompt"]
                assert "WB_VISUAL_CONTEXT" not in p["prompt"]
                n+=1
        assert n>=80
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"}; small={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==ep.VARIANTS*len(small)<1500
        assert all(k.startswith("pool:identity:") for k in pool)
        assert set(full)-set(pool)==set(compact)-set(small)
        print("PASS",n,"subtypes and detailed/compact totals",len(full),len(compact),"reusable",len(pool),len(small))
        # Same exact generation path as the GUI and global manager.
        from types import SimpleNamespace
        a=SimpleNamespace(module_id=MID,settings=default_generation_settings(),id=None)
        for k,r in list(small.items())[::max(1,len(small)//14)]:
            data=ep._prepare(ga.DB,a,r)
            built=art.compose_prompt(art.image_settings(a.settings,"reusable_opponent"),"reusable_opponent",data["prompt"])
            assert "Immutable visual identity" in [x["label"] for x in built["parts"]]
            assert "WB_VISUAL_CONTEXT" not in built["prompt"]

def test_scene_icons_vhs_and_theme():
    with module_scope(MID):
        p=module_path(MID);cat=read("prompts")["catalog"];scenes=cat["scenes"]
        assert len(scenes)==28 and "hand-drawn" in scenes["cartoon_dimension"]
        assert "entirely hand-drawn animated" in scenes["cartoon_dimension"]
        assert "practical-effects" in scenes["midnight_frequency"]
        for key in (*scenes,"preview","logo"):
            assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        theme=json.loads((p/"config/theme.json").read_text())["theme"]
        assert theme["optionalCrt"]
        assert all(theme["sceneImages"][x].endswith(x+".svg") for x in scenes)
        cat=ga._catalog(MID)["background"]
        for key in ("module-cover:cover","module-logo:logo","generic:cartoon_dimension","generic:midnight_frequency","group:network:news_network","species:static_entity"):
            assert key in cat and len(mb.prompt_for(cat[key]))>=60,key
        for row in read("discovery_museum")["categories"]:
            item=cat["relic:"+row["id"]]
            assert item["asset_type"]=="icon" and shared.canonical_background(item)
        assert not any(k.startswith("artifact:") for k in cat)
        vhs=render("artifact_portrait",name="Fictional Orange Hour",category="Pilot Episode",material="analog tape",condition="Damaged",visual="original colorful geometric sleeve",region="Channel One",production_year=1986,genre="Science education")
        assert all(x in vhs for x in ("Fictional Orange Hour","Pilot Episode","Damaged","1986","Science education","uniform neutral medium gray"))
        print("PASS 30 original SVGs, all archive-category icons, shared asset total",len(cat))

def test_previous_world_style_pipeline_unchanged():
    with module_scope("great_expedition"):
        s=default_generation_settings()
        assert "subject_visual_styles" not in art.image_settings(s,"character_portrait")["_art_direction_snapshot"]
        c=art.compose_prompt(s,"character_portrait","Original fictional expedition character.")
        assert "subtle analog film grain" in c["prompt"]
        assert not any(x["label"]=="Immutable visual identity" for x in c["parts"])
