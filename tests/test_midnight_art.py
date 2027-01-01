"""Midnight Society: period content, bounded shared art, style precedence."""
import xml.etree.ElementTree as ET
from ud.content import module_scope,read,module_path
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data,local_bio,biography_prompt
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb,shared_assets as shared
from ud.identity_rules import with_costume,costume_definition

MID="midnight-society"

def test_period_appearance_style_and_costume_subject():
    with module_scope(MID):
        defaults=default_generation_settings()
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="classic-espionage-cinema"
        assert {"classic-espionage-cinema","1960s-technicolor-inspired","mid-century-poster-art","vintage-intelligence-dossier"}<=set(art.BUILTINS)
        for seed in range(10):
            base=foundation(seed,"custom",{"rank":1})
            info=image_prompt_data(base)
            prompt=info["content"]
            assert "1960s" in prompt and "1970s" in prompt and "No modern smartphones" in prompt
            assert "real actors" in prompt and "iconic spy-franchise likenesses" in prompt
            assert base["age"]>=18
            bio=local_bio(base);assert bio["biography"] and "Midnight Society" in biography_prompt(base)
            cover=costume_definition(base,"cover_diplomat")
            altered=image_prompt_data(with_costume(base,cover))["content"]
            assert cover["description"].rstrip(".") in altered
            assert "retain the exact facial features" in altered
            assert info["visual_definition"]["traits"]["skin"] in altered
            selected={**defaults,"art_direction":{"module_styles":{MID:"mid-century-poster-art"}}}
            composed=art.compose_prompt(art.image_settings(selected,"character_portrait"),"character_portrait",altered)
            assert composed["style_id"]=="mid-century-poster-art"
            assert "1960s" in composed["prompt"] and "no modern smartphones" in composed["prompt"].lower()
            assert "Classic 1960s–1970s international thriller cinema aesthetic" not in composed["prompt"]

def test_pool_profession_no_combinatorial_axes():
    with module_scope(MID):
        full=ga._catalog(MID)["enemy"];compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"};cp={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==2*len(cp)<=180
        assert all(len(k.split(":"))==4 for k in pool)
        assert all(k in full for k in compact)
        assert {k for k in full if k not in pool}=={k for k in compact if k not in cp}
        factions=list(read("factions")["factions"])
        for k,r in cp.items():
            seed=0
            while ep.stable_seed(seed)%ep.VARIANTS:seed+=1
            assert ep.pool_key(r["archetype"],r["gender"],seed,factions[0])==k
            assert ep.pool_key(r["archetype"],r["gender"],seed,factions[-1])==k
        print("Midnight enemy detailed/compact",len(full),len(compact),"reusable",len(pool),len(cp))

def test_contact_vehicle_and_scene_catalog():
    with module_scope(MID):
        p=module_path(MID)
        scenes=read("prompts")["catalog"]["scenes"]
        assert len(scenes)>=30 and read("generation")["shared_assets"]=={}
        for key in scenes:assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/preview.svg").getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/logo.svg").getroot().tag.endswith("svg")
        cat=ga._catalog(MID)["background"]
        for key in ["module-cover:cover","module-logo:logo","generic:network_office","generic:continental_express","faction:midnight_directorate","resource:intel"]:
            assert key in cat,key
            assert len(mb.prompt_for(cat[key]))>60
        contacts=read("agent_network")["contacts"];assert len(contacts)>=18
        for c in contacts:
            row=cat["contact:"+c["id"]];assert row["asset_type"]=="portrait" and shared.canonical_background(row)
            prompt=mb.prompt_for(row);assert c["name"] in prompt and "1960s" in prompt and "no real actor" in prompt
        types=read("world_rules")["expedition_vehicles"]["types"];assert len(types)>=10
        for v in types:
            row=cat["vehicle-type:"+v["id"]];assert row["asset_type"]=="background" and shared.canonical_background(row)
            prompt=mb.prompt_for(row);assert v["name"] in prompt and "no brand names" in prompt
        assert not shared.canonical_background({"category":"contact","spec":{"id":"fabricated"}})
        assert not shared.canonical_background({"category":"vehicle-type","spec":{"id":"fabricated"}})
        print("Midnight shared art targets",len(cat),"contacts",len(contacts),"vehicle types",len(types))
