"""Great Expedition original interwar art, exact supernatural morphology, compact assets."""
import xml.etree.ElementTree as ET
from ud.content import module_scope,read,module_path
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data,biography_prompt,local_bio
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb,shared_assets as shared
from ud.compatibility import candidates
from ud.prompts import render

MID="great_expedition"

def test_all_species_morphology_style_and_dossier():
    with module_scope(MID):
        defaults=default_generation_settings()
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="1930s-pulp-adventure-cinematography"
        assert {"interwar-expedition-photography","vintage-adventure-oil-painting","art-deco-travel-illustration","museum-catalog-photography","archival-sepia-study","expedition-watercolor","antique-natural-history-engraving","supernatural-pulp-illustration"}<=set(art.BUILTINS)
        morphologies={}
        for sid,sp in read("species",{}).items():
            sub=sp["subtypes"][0];form=sub["forms"][0]["value"];cls=next(iter(candidates(sid,sub["id"])))
            gender="unspecified" if sp.get("portrait_pool_genderless") else "female"
            b=foundation(413,"custom",{"rank":1,"faction_id":sid,"subtype":sub["id"],"form":form,"archetype":cls,"gender":gender})
            info=image_prompt_data(b);prompt=info["content"]
            assert sp["visual"]["anatomy"].split(";")[0] in prompt,(sid,prompt)
            assert prompt.find(sp["visual"]["anatomy"].split(";")[0])<prompt.find(read("generation")["character_context"])
            assert info["subject"]["species"]==sp["species"]
            assert "real cultures" in prompt and "modern objects" in prompt
            if sp["visual"].get("nonhumanoid") or sid=="mummies":
                assert not {"hair_color","skin","clothes"}&set(info["visual_definition"]["traits"]),sid
            if sp.get("portrait_pool_genderless"):assert b["gender"]=="unspecified"
            assert "expedition_dossier" in biography_prompt(b) and local_bio(b)["biography"]
            c=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",prompt)
            assert "subtle analog film grain" in c["prompt"]
            explicit={**defaults,"art_direction":{"module_styles":{MID:"expedition-watercolor"}}}
            alt=art.compose_prompt(art.image_settings(explicit,"character_portrait"),"character_portrait",prompt)
            assert "watercolor field-study" in alt["prompt"] and "subtle analog film grain" not in alt["prompt"]
            assert sp["visual"]["anatomy"].split(";")[0] in alt["prompt"]
            morphologies[sid]=tuple(info["visual_definition"]["resolved"]["anatomy"])
        assert len(morphologies)==12 and len(set(morphologies.values()))==12

def test_identity_compact_pool_and_portable_genderless():
    with module_scope(MID):
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"};cp={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==2*len(cp)<1000
        assert all(k.startswith("pool:identity:") for k in pool)
        assert {k for k in full if k not in pool}=={k for k in compact if k not in cp}
        for k,r in cp.items():
            f=r["faction_id"]
            if read("species")[f].get("portrait_pool_genderless"):assert r["gender"]=="unspecified"
        # Test sampled distinct form keys for all legal representative roles and no class multiplication.
        for k,r in list(cp.items())[::max(1,len(cp)//12)]:
            seed=0
            while ep.stable_seed(seed)%ep.VARIANTS:seed+=1
            for cls in candidates(r["faction_id"],r["subtype"]):
                assert ep.pool_key(cls,r["gender"],seed,r["faction_id"],r["subtype"],r["form"])==k
            saved={"key":k,"kind":"pool","label":r["label"],"spec":r,"seed":0,"generation":{}}
            portable=ep.portable_cache_data(saved,set(),set());assert portable["key"]==k and ep.remap_cache_key(portable)==k
        print("Great Expedition enemy detailed/compact",len(full),len(compact),"reusable",len(pool),len(cp))

def test_canonical_region_artifact_categories_vehicle_types_and_scenes():
    with module_scope(MID):
        p=module_path(MID);scenes=read("prompts")["catalog"]["scenes"]
        assert len(scenes)==30 and read("generation")["shared_assets"]=={}
        for key in scenes:assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/preview.svg").getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/logo.svg").getroot().tag.endswith("svg")
        cat=ga._catalog(MID)["background"]
        for key in ["module-cover:cover","module-logo:logo","generic:egypt","generic:historic_museum","group:expedition_society:royal_antiquarian_society","species:stone_guardians"]:
            assert key in cat and len(mb.prompt_for(cat[key]))>=60,key
        for r in read("discovery_museum")["categories"]:
            row=cat["relic:"+r["id"]];assert row["asset_type"]=="icon" and shared.canonical_background(row)
        vehicles=read("world_rules")["expedition_vehicles"]["types"]
        assert len(vehicles)==7
        for v in vehicles:
            row=cat["vehicle-type:"+v["id"]];assert row["asset_type"]=="background" and shared.canonical_background(row)
            assert "complete civilian expedition vehicle" in mb.prompt_for(row)
        assert not shared.canonical_background({"category":"vehicle-type","spec":{"id":"fabricated"}})
        prompt=render("artifact_portrait",name="Fictional Tablet",category="Tablet",material="Bronze",condition="Weathered",visual="invented shapes",region="Fictional Amber Valley")
        assert all(x in prompt for x in ("Fictional Tablet","Tablet","Bronze","Weathered","invented shapes","Fictional Amber Valley","neutral medium-gray") if x!="neutral medium-gray")
        assert "uniform medium-gray" in prompt and "No actual historical artifact" in prompt
        # The global catalog contains one reusable category icon per type, not every possible discovered object.
        assert len([k for k in cat if k.startswith("relic:")])==len(read("discovery_museum")["categories"])
        assert not any(k.startswith("artifact:") for k in cat)
        print("Great Expedition shared non-enemy targets",len(cat))

def test_all_138_form_layer_morphologies_preserved():
    from ud.portrait_visual import visual_details
    with module_scope(MID):
        count=0;identities=set();species=read('species')
        for fid,profile in species.items():
            for sub in profile['subtypes']:
                cls=profile['allowed_classes'][0]
                for f in sub['forms']:
                    b={'seed':12,'faction_id':fid,'species':profile['species'],'subtype':sub['id'],'form':f['value'],'archetype':cls,'age':45,'gender':'unspecified' if profile.get('portrait_pool_genderless') else 'female','skin':'a distractor human complexion','hair_color':'distractor human hair','clothes':'a distractor modern coat'}
                    result=visual_details(b);resolved=result['resolved'];expected=sub['form_visuals'][f['value']]['anatomy']
                    assert expected in resolved['anatomy'],(fid,sub['id'],f['value'])
                    if profile['visual'].get('nonhumanoid') or fid=='mummies':assert not {'skin','hair_color','clothes'} & set(result['traits'])
                    identities.add((fid,sub['id'],f['value']));count+=1
        assert count==len(identities)==138
        print('All 138 authored visual manifestation layers resolved')
