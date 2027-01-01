"""Grand Debate original classical antique art; school reuse and canonical shared categories."""
import xml.etree.ElementTree as ET
from ud.content import module_scope,read,module_path
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data,biography_prompt
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb,shared_assets as shared
from ud.compatibility import matrix

MID="the-grand-debate"

def test_school_visuals_and_style_override():
    with module_scope(MID):
        defaults=default_generation_settings()
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="renaissance-inspired-oil-painting"
        assert {"classical-academic-painting","renaissance-fresco-inspired","ancient-greek-vase-painting","classical-marble-sculpture","charcoal-portrait","antique-engraving","historical-digital-illustration","cinematic-antiquity"}<=set(art.BUILTINS)
        for fid,school in read("factions")["factions"].items():
            b=foundation(413,"custom",{"rank":1,"faction_id":fid,"archetype":matrix()[fid]["classes"][0],"gender":"female"})
            info=image_prompt_data(b);prompt=info["content"]
            assert "classical Greek" in prompt and "modern objects" in prompt and "weapon" in prompt
            assert info["subject"]["species"]=="human" and b["gender"]=="female"
            assert read("generation")["school_visuals"][fid] in prompt,(fid,prompt)
            assert "intellectual_dossier" in biography_prompt(b)
            c=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",prompt)
            assert "visible brushwork" in c["prompt"]
            explicit={**defaults,"art_direction":{"module_styles":{MID:"ancient-greek-vase-painting"}}}
            alt=art.compose_prompt(art.image_settings(explicit,"character_portrait"),"character_portrait",prompt)
            assert "pottery-inspired" in alt["prompt"] and "visible brushwork" not in alt["prompt"]
            assert "classical Greek" in alt["prompt"]

def test_school_compact_pool_class_independent():
    with module_scope(MID):
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"};cp={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert len(pool)==72 and len(cp)==36
        assert all(k.startswith("pool:school:") for k in pool)
        assert {k for k in full if k not in pool}=={k for k in compact if k not in cp}
        for k,r in cp.items():
            f=r["faction_id"];seed=0
            while ep.stable_seed(seed)%ep.VARIANTS:seed+=1
            for cls in matrix()[f]["classes"]:
                assert ep.pool_key(cls,r["gender"],seed,f)==k
            saved={"key":k,"kind":"pool","label":r["label"],"spec":r,"seed":0,"generation":{}}
            portable=ep.portable_cache_data(saved,set(),set());assert portable["key"]==k and ep.remap_cache_key(portable)==k
        print("Debate enemy detailed/compact",len(full),len(compact),"reusable",len(pool),len(cp))

def test_canonical_arguments_fallacies_topics_treatises():
    with module_scope(MID):
        p=module_path(MID);scenes=read("prompts")["catalog"]["scenes"]
        assert len(scenes)>=30 and read("generation")["shared_assets"]=={}
        for key in scenes:assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/preview.svg").getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/logo.svg").getroot().tag.endswith("svg")
        cat=ga._catalog(MID)["background"]
        for key in ["module-cover:cover","module-logo:logo","generic:marble_academy","faction:stoics","building:library"]:
            assert key in cat and len(mb.prompt_for(cat[key]))>=60,key
        debate=read("combat_rules")["debate"]
        for category,field in [("argument","argument_types"),("fallacy","fallacies"),("topic","topics")]:
            for r in debate[field]:
                row=cat[category+":"+r["id"]];assert row["asset_type"]=="icon" and shared.canonical_background(row)
                assert "No literal injury, weapons, blood" in mb.prompt_for(row)
            assert not shared.canonical_background({"category":category,"spec":{"id":"fabricated"}})
        for r in read("scholarly_academy")["works"]:
            row=cat["treatise:"+r["id"]];assert row["asset_type"]=="icon" and shared.canonical_background(row)
        assert not shared.canonical_background({"category":"treatise","spec":{"id":"fabricated"}})
        print("Debate shared non-enemy targets",len(cat))
