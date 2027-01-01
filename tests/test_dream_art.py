"""Dream-world visual identities and optional bounded art policy."""
from pathlib import Path
import xml.etree.ElementTree as ET
from ud.content import module_scope,read,module_path
from ud.rpg import foundation,image_prompt_data,local_bio,biography_prompt
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb
from ud.generation_settings import default_generation_settings
from ud.compatibility import matrix

MID="the-dreaming"

def test_visuals_all_species_and_style_override():
    with module_scope(MID):
        defaults=default_generation_settings()
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="cinematic-surrealism"
        assert {"cinematic-surrealism","liminal-space-photography","watercolor-reverie","experimental-collage"}<=set(art.BUILTINS)
        anatomy={}
        for sid,sp in read("species",{}).items():
            sub=sp["subtypes"][0]
            cls=matrix()[sid]["subtypes"][sub["id"]][0]
            base=foundation(2345,"custom",{"rank":1,"faction_id":sid,"subtype":sub["id"],"archetype":cls,"gender":"nonbinary","form":sub["forms"][0]["value"]})
            info=image_prompt_data(base)
            prompt=info["content"]
            anatomy[sid]=info["visual_definition"]["resolved"]["anatomy"]
            assert sp["visual"]["anatomy"].split(";")[0] in prompt,(sid,prompt)
            assert "generic human" in prompt
            assert info["subject"]["species"]==sp["species"]
            if sp["visual"].get("nonhumanoid"):
                assert "hair_color" not in info["visual_definition"]["traits"],sid
                assert "complete nonhuman morphology" in prompt,sid
            composed=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",prompt)
            if sid in read("generation")["species_rendering"]:
                assert any(p["label"]=="Species rendering medium" for p in composed["parts"]),sid
                explicit={**defaults,"art_direction":{"module_styles":{MID:"cinematic-surrealism"}}}
                uniform=art.compose_prompt(art.image_settings(explicit,"character_portrait"),"character_portrait",prompt)
                assert not any(p["label"]=="Species rendering medium" for p in uniform["parts"]),sid
                assert "generic human" in uniform["prompt"]
            assert local_bio(base)["biography"] and "fictional" in biography_prompt(base).lower()
        assert len(anatomy)==16 and len({tuple(x) for x in anatomy.values()})==16

def test_portrait_pool_bounded_and_authoritative():
    with module_scope(MID):
        full=ga._catalog(MID)["enemy"]
        compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"}
        cp={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==2*len(cp)<1500
        assert all(k.startswith("pool:identity:") for k in pool)
        assert all(k in full for k in compact)
        assert len({ep._pool_group(k) for k in cp})==len(cp)
        for k,row in list(cp.items())[::max(1,len(cp)//32)]:
            candidates=matrix()[row["faction_id"]]["subtypes"][row["subtype"]]
            for cls in candidates[:2]:
                seed=0
                while ep.stable_seed(seed)%ep.VARIANTS:seed+=1
                assert ep.pool_key(cls,row["gender"],seed,row["faction_id"],row["subtype"],row["form"])==k
            assert ep.remap_cache_key({"spec":row.copy(),"kind":"pool","key":k})==k
        assert len(full)-len(compact)==len(cp)
        print("Dream enemy detailed/compact",len(full),len(compact),"reusable",len(pool),len(cp))

def test_scene_assets_and_catalog():
    with module_scope(MID):
        p=module_path(MID)
        generation=read("generation")
        # Scene SVGs are theme fallbacks, not counted as generated raster art.
        assert generation["shared_assets"]=={}
        for key in read("prompts")["catalog"]["scenes"]:
            assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/preview.svg").getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/logo.svg").getroot().tag.endswith("svg")
        catalog=ga._catalog(MID)["background"]
        for key in ["module-cover:cover","module-logo:logo","generic:surface_dream","generic:inverted_sea","generic:nightmare_depths","species:living_symbols"]:
            assert key in catalog,key
            prompt=mb.prompt_for(catalog[key])
            assert len(prompt)>80 and "Gothic Western" not in prompt
        assert any(k.startswith("group:emotion:") for k in catalog)
        assert any(k.startswith("group:primary_symbol:") for k in catalog)
        assert "uniform medium gray" in read("prompts")["item_portrait"]
        print("Dream art catalog shared targets",len(catalog))
