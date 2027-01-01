"""Integrated content boundaries and exact authored art for module twenty-one."""
import xml.etree.ElementTree as ET
import json
from ud.content import module_scope,read,module_path
from ud.module_registry import discover,compatible
from ud.rpg import foundation,image_prompt_data,local_bio,finalize
from ud.compatibility import candidates
from ud.groupings import member_eligible
from ud.generation_settings import default_generation_settings
from ud import art_direction as art,global_art as ga,enemy_portraits as ep,mission_backgrounds as mb
from ud.prompts import render
MID='neon_divide'
FORMS=set('humans lightly_augmented_humans cyborgs full_conversion_cyborgs androids synthetic_organisms bioengineered_humans clones transferred_minds digital_entities holographic_beings autonomous_machines'.split())
TRoupes=set('megacorporations street_syndicates ghost_network chrome_legion organic_resistance synthetic_collective black_market_federation neon_nomads biotech_consortium corporate_security underground_clinics digital_ascendants'.split())

def test_neon_catalog_and_opt_in_boundaries():
    found=discover(force=True)
    assert len(found)==21 and all(x['valid'] for x in found.values()),{k:v['errors'] for k,v in found.items() if not v['valid']}
    assert compatible(['1.18.x']) and compatible(['1.19.x'])
    d=found[MID]['data']
    assert set(d['species'])==FORMS
    assert len(d['classes'])==30 and len(d['abilities'])==540
    assert len(d['abilities'])==len({x['id'] for x in d['abilities']})
    assert sum(len(s['subtypes']) for s in d['species'].values())==72
    assert {n['id'] for g in d['groupings'] if g['id']=='affiliation' for n in g['members']}==TRoupes
    assert len(d['campaign'])==10 and sum(len(x['missions']) for x in d['campaign'])==50
    assert len(d['settlement']['buildings'])>=14
    assert len(d['implants']['categories'])==14
    for mid in found:
        with module_scope(mid):
            assert bool(read('neon_identity',{}).get('enabled'))==(mid==MID)
            assert bool(read('implants',{}).get('enabled'))==(mid==MID)

def test_neon_all_forms_and_media_payload():
    with module_scope(MID):
        defaults=default_generation_settings()
        rules=read("generation")["subject_visual_styles"]
        assert set(rules["forms"])==FORMS and set(rules["networks"])==TRoupes
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="cinematic-cyberpunk-photography"
        factions=next(x for x in read("groupings") if x["id"]=="affiliation")["members"]
        n=0
        for fid,profile in read("species").items():
            for subtype in profile["subtypes"]:
                clazz=next(iter(candidates(fid,subtype["id"])))
                affiliation=next(x["id"] for x in factions if member_eligible(x,clazz,fid,profile["species"]))
                b=foundation(9180+n,"custom",{"rank":2,"faction_id":fid,"subtype":subtype["id"],"archetype":clazz,"groups":{"affiliation":affiliation}})
                info=image_prompt_data(b)
                built=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",info["content"])
                assert "WB_VISUAL_CONTEXT" not in built["prompt"]
                assert profile["visual"]["anatomy"] in built["prompt"],fid
                assert subtype["visual"]["details"] in built["prompt"],subtype["id"]
                assert "Existence form default medium" in [x["label"] for x in built["parts"]]
                b=finalize(b,local_bio(b));assert b["faction_id"]==fid
                manual=art.compose_prompt(defaults,"character_portrait",info["content"],{"manual_prompt":"A different ordinary human with extra cybernetic implants. An oil painting.","style_id":"watercolor"})
                assert profile["visual"]["anatomy"] in manual["prompt"],fid
                n+=1
        assert n==72
        print("PASS",n,"authored body subtypes and style overrides")

def test_neon_scene_assets_and_shared_pool():
    with module_scope(MID):
        p=module_path(MID);cat=read("prompts")["catalog"];scenes=cat["scenes"]
        assert len(scenes)>=27
        for key in (*scenes,"preview","logo"):
            assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        theme=json.loads((p/"config/theme.json").read_text())["theme"]
        assert all(theme["sceneImages"][x].endswith(x+".svg") for x in scenes)
        cat=ga._catalog(MID)["background"]
        for key in ("module-cover:cover","module-logo:logo","generic:glass_district","generic:synthetic_gardens","group:affiliation:ghost_network","species:androids"):
            assert key in cat and len(mb.prompt_for(cat[key]))>=60,key
        for kind in read("implants")["categories"]:
            item=cat["implant:"+kind]
            assert item["asset_type"]=="icon" and "gray" in mb.prompt_for(item).lower()
        assert sum(k.startswith("implant:") for k in cat)==14
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"}; small={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==ep.VARIANTS*len(small)<3500
        assert set(full)-set(pool)==set(compact)-set(small)
        print("PASS",len(scenes)+2,"original SVG files; reusable detailed/compact",len(pool),len(small),"14 canonical implant icons")
