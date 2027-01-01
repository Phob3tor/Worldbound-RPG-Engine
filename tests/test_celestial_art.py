"""Celestial art: authored anatomy, genderless reuse, canonical bureaucracy icons."""
import xml.etree.ElementTree as ET
from ud.content import module_scope,read,module_path
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data,local_bio,biography_prompt
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb,shared_assets as shared
from ud.compatibility import matrix

MID="celestial-bureaucracy"

def test_anatomy_species_identity_styles_and_title():
    with module_scope(MID):
        defaults=default_generation_settings()
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="cinematic-bureaucratic-fantasy"
        assert {"cinematic-bureaucratic-fantasy","gothic-office-photography","satirical-comic-illustration","celestial-renaissance-painting"}<=set(art.BUILTINS)
        morphologies={}
        for sid,sp in read("species",{}).items():
            sub=sp["subtypes"][0];form=sub["forms"][0]["value"];cls=matrix()[sid]["subtypes"][sub["id"]][0]
            gender="unspecified" if sp.get("portrait_pool_genderless") else "female"
            b=foundation(413,"custom",{"rank":1,"faction_id":sid,"subtype":sub["id"],"form":form,"archetype":cls,"gender":gender})
            info=image_prompt_data(b);prompt=info["content"]
            assert sp["visual"]["anatomy"].split(";")[0] in prompt,(sid,prompt)
            assert info["subject"]["species"]==sp["species"]
            assert "no text or employee number in artwork" in prompt
            assert "readable forms or border" in prompt
            if sp["visual"].get("nonhumanoid"):
                assert "hair_color" not in info["visual_definition"]["traits"],sid
                assert "pulled-back square composition" in prompt
                assert b["gender"]=="unspecified"
            bio=local_bio(b);assert bio["biography"] and "employee_dossier" in biography_prompt(b)
            s=art.image_settings(defaults,"character_portrait")
            c=art.compose_prompt(s,"character_portrait",prompt)
            if sid in read("generation")["species_rendering"]:
                assert any(x["label"]=="Species rendering medium" for x in c["parts"])
                explicit={**defaults,"art_direction":{"module_styles":{MID:"cinematic-bureaucratic-fantasy"}}}
                uniform=art.compose_prompt(art.image_settings(explicit,"character_portrait"),"character_portrait",prompt)
                assert not any(x["label"]=="Species rendering medium" for x in uniform["parts"])
            morphologies[sid]=tuple(info["visual_definition"]["resolved"]["anatomy"])
        assert len(morphologies)>=14 and len(set(morphologies.values()))==len(morphologies)

def test_identity_compact_pool_and_genderless_portable():
    with module_scope(MID):
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"};cp={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==2*len(cp)<1000
        assert all(k.startswith("pool:identity:") for k in pool)
        assert all(k in full for k in compact)
        assert {k for k in full if k not in pool}=={k for k in compact if k not in cp}
        for k,r in cp.items():
            if r["faction_id"] in {"living_documents","living_seals","paper_golems","inkborn","regulatory_entities","celestial_constructs","soul_constructs"}:
                assert r["gender"]=="unspecified" and ":unspecified:" in k
        sample=next((k,r) for k,r in cp.items() if r["faction_id"]=="living_documents")
        k,r=sample
        saved={"key":k,"kind":"pool","label":r["label"],"spec":r,"seed":0,"generation":{}}
        portable=ep.portable_cache_data(saved,set(),set());assert portable["key"]==k and ep.remap_cache_key(portable)==k
        for cls in matrix()[r["faction_id"]]["subtypes"][r["subtype"]]:
            seed=0
            while ep.stable_seed(seed)%ep.VARIANTS:seed+=1
            assert ep.pool_key(cls,"unspecified",seed,r["faction_id"],r["subtype"],r["form"])==k
        print("Celestial enemy detailed/compact",len(full),len(compact),"reusable",len(pool),len(cp))

def test_canonical_forms_seals_jurisdictions_buildings_and_scenes():
    with module_scope(MID):
        p=module_path(MID);scenes=read("prompts")["catalog"]["scenes"]
        assert len(scenes)>=30 and read("generation")["shared_assets"]=={}
        for key in scenes:assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/preview.svg").getroot().tag.endswith("svg")
        assert ET.parse(p/"assets/logo.svg").getroot().tag.endswith("svg")
        cat=ga._catalog(MID)["background"]
        for key in ["module-cover:cover","module-logo:logo","generic:infinite_archive","generic:department_404","resource:approval","group:department:independent_auditors","species:living_documents"]:
            assert key in cat,key
            assert len(mb.prompt_for(cat[key]))>=60
        departments=[x for k,x in cat.items() if k.startswith("group:department:")]
        assert len(departments)==12 and len({x["description"] for x in departments})==12
        processes=read("combat_rules")["processes"]
        forms=processes["applications"];juris=processes["jurisdictions"]
        assert len(forms)>=12 and len(juris)>=10
        for r in forms:
            row=cat["form:"+r["id"]];assert row["asset_type"]=="icon" and shared.canonical_background(row)
            prompt=mb.prompt_for(row);assert r["name"] in prompt and "blank parchment" in prompt and "no readable words" in prompt
        assert len({cat["form:"+r["id"]]["description"] for r in forms})==len(forms)
        for r in juris:assert shared.canonical_background(cat["jurisdiction:"+r["id"]])
        seals=[x for x in cat.values() if x["category"]=="seal"];assert len(seals)==12 and all(shared.canonical_background(x) for x in seals)
        buildings=[x for x in cat.values() if x["category"]=="building"];assert len(buildings)==12 and all(shared.canonical_background(x) for x in buildings)
        for category in ("form","jurisdiction","seal","building"):assert not shared.canonical_background({"category":category,"spec":{"id":"fabricated"}})
        print("Celestial shared art targets",len(cat),"forms",len(forms),"jurisdictions",len(juris),"seals",len(seals),"buildings",len(buildings))
