"""Embers original period staging, affiliation reuse and canonical shared artwork."""
import xml.etree.ElementTree as ET
from ud.content import module_scope,read,module_path
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data,biography_prompt,local_bio
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb,shared_assets as shared
from ud.compatibility import matrix

MID="embers_of_resistance"

def test_network_visuals_style_and_background():
    with module_scope(MID):
        defaults=default_generation_settings()
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="1940s-colorized-historical-photography"
        for fid,network in read("factions")["factions"].items():
            b=foundation(413,"custom",{"rank":1,"faction_id":fid,"archetype":matrix()[fid]["classes"][0],"gender":"female"})
            info=image_prompt_data(b);prompt=info["content"]
            assert "1939–1945" in prompt and "extremist insignia" in prompt and "not an actual historical document" in prompt
            assert info["subject"]["species"]=="human" and b["gender"]=="female"
            assert read("generation")["network_visuals"][fid] in prompt,(fid,prompt)
            assert "personal_dossier" in biography_prompt(b) and local_bio(b)["biography"]
            c=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",prompt)
            assert "subtle analog film grain" in c["prompt"]
            explicit={**defaults,"art_direction":{"module_styles":{MID:"cinematic-antiquity"}}}
            alt=art.compose_prompt(art.image_settings(explicit,"character_portrait"),"character_portrait",prompt)
            assert "Cinematic antiquity" in alt["prompt"] and "subtle analog film grain" not in alt["prompt"]
            assert "1939–1945" in alt["prompt"]

def test_affiliation_compact_pool_class_independent():
    with module_scope(MID):
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"};cp={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert len(pool)==2*len(cp) and 24<=len(cp)<=36
        assert all(k.startswith("pool:affiliation:") for k in pool)
        assert {k for k in full if k not in pool}=={k for k in compact if k not in cp}
        for k,r in cp.items():
            f=r["faction_id"];seed=0
            while ep.stable_seed(seed)%ep.VARIANTS:seed+=1
            for cls in matrix()[f]["classes"]:
                assert ep.pool_key(cls,r["gender"],seed,f)==k
            saved={"key":k,"kind":"pool","label":r["label"],"spec":r,"seed":0,"generation":{}}
            portable=ep.portable_cache_data(saved,set(),set());assert portable["key"]==k and ep.remap_cache_key(portable)==k
        print("Embers enemy detailed/compact",len(full),len(compact),"reusable",len(pool),len(cp))

def test_canonical_mission_icons_buildings_and_scenes():
    with module_scope(MID):
        p=module_path(MID);scenes=read("prompts")["catalog"]["scenes"]
        assert len(scenes)>=30 and read("generation")["shared_assets"]=={}
        for key in scenes:assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/preview.svg").getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/logo.svg").getroot().tag.endswith("svg")
        cat=ga._catalog(MID)["background"]
        for key in ["module-cover:cover","module-logo:logo","generic:field_hospital","faction:german_anti_fascist_network","building:field_hospital"]:
            assert key in cat and len(mb.prompt_for(cat[key]))>=60,key
        for c in read("campaign"):
            for mission in c["missions"]:
                row=cat["mission-icon:"+mission["id"]]
                assert row["asset_type"]=="icon" and shared.canonical_background(row)
                assert "No depiction of actual mission route" in mb.prompt_for(row)
        assert not shared.canonical_background({"category":"mission-icon","spec":{"id":"fabricated"}})
        assert "No extremist" in mb.prompt_for(cat["faction:german_anti_fascist_network"])
        print("Embers shared non-enemy targets",len(cat))
