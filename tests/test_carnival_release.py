"""Integrated content boundaries and exact authored art for module twenty."""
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
MID='carnival_of_shadows'
FORMS=set('humans vampires specters living_marionettes automata shadowborn mirrorborn living_masks dreamlings revenants illusionborn candle_spirits porcelain_folk cursed_ones'.split())
CLASSES=set('ringmaster clown harlequin jester comedian mime storyteller stage_actor acrobat trapeze_artist tightrope_walker contortionist strongman escape_artist juggler stunt_performer illusionist mirror_illusionist shadow_performer hypnotist mentalist fortune_teller spirit_medium mask_weaver puppeteer marionette_performer clockwork_artisan prop_master costume_designer stage_technician'.split())
TRoupes=set('crimson_carnival velvet_masquerade hollow_marionettes midnight_menagerie order_of_the_painted_smile silver_acrobats candlelight_theatre house_of_mirrors clockwork_circus whispering_oracle black_lantern_company wandering_performers'.split())

def test_carnival_catalog_and_opt_in_boundaries():
    found=discover(force=True)
    assert len(found)==21 and all(x['valid'] for x in found.values()),{k:v['errors'] for k,v in found.items() if not v['valid']}
    assert compatible(['1.17.x']) and compatible(['1.18.x'])
    rec=found[MID];d=rec['data']
    assert rec['version']=='1.0.0' and set(rec['languages'])=={'en','de','fr','es','it'}
    assert set(d['species'])==FORMS
    assert {x['id'] for x in d['classes']}==CLASSES
    assert len(d['abilities'])>=500
    assert len(d['abilities'])==len({x['id'] for x in d['abilities']})
    assert sum(len(s['subtypes']) for s in d['species'].values())>=84
    assert {n['id'] for g in d['groupings'] if g['id']=='troupe' for n in g['members']}==TRoupes
    assert len(d['campaign'])==10 and sum(len(x['missions']) for x in d['campaign'])==50
    assert len(d['settlement']['buildings'])>=16
    assert len(d['expedition_journeys']['regions'])>=12 and len(d['expedition_journeys']['events'])>=100
    assert len(d['carnival_curiosities']['masks'])==10
    for mid in found:
        with module_scope(mid):
            assert bool(read('carnival_identity',{}).get('enabled'))==(mid==MID)
            assert bool(read('carnival_performances',{}).get('enabled'))==(mid==MID)
            assert bool(read('carnival_curiosities',{}).get('enabled'))==(mid==MID)

def test_carnival_all_forms_and_media_payload():
    with module_scope(MID):
        defaults=default_generation_settings()
        rules=read("generation")["subject_visual_styles"]
        assert set(rules["forms"])==FORMS and set(rules["networks"])==TRoupes
        assert art.resolve_style(defaults,"character_portrait")[0]["id"]=="victorian-gothic-circus"
        troupes=next(x for x in read("groupings") if x["id"]=="troupe")["members"]
        n=0
        for fid,profile in read("species").items():
            for subtype in profile["subtypes"]:
                clazz=next(iter(candidates(fid,subtype["id"])))
                troupe=next(x["id"] for x in troupes if member_eligible(x,clazz,fid,profile["species"]))
                b=foundation(9180+n,"custom",{"rank":2,"faction_id":fid,"subtype":subtype["id"],"archetype":clazz,"groups":{"troupe":troupe}})
                info=image_prompt_data(b)
                built=art.compose_prompt(art.image_settings(defaults,"character_portrait"),"character_portrait",info["content"])
                assert "WB_VISUAL_CONTEXT" not in built["prompt"]
                assert profile["visual"]["anatomy"] in built["prompt"],fid
                assert subtype["visual"]["details"] in built["prompt"],subtype["id"]
                assert rules["forms"][fid]["required"] in built["prompt"],fid
                assert "Existence form default medium" in [x["label"] for x in built["parts"]]
                b=finalize(b,local_bio(b))
                assert b["faction_id"]==fid
                if n%6==0:
                    manual=art.compose_prompt(defaults,"character_portrait",info["content"],{"manual_prompt":"A modern ordinary human with human skin. An oil painting.","style_id":"watercolor"})
                    assert rules["forms"][fid]["required"] in manual["prompt"] and profile["visual"]["anatomy"] in manual["prompt"],fid
                n+=1
        assert n>=84
        print("PASS",n,"subtypes and authored immutable visual identity")

def test_scene_assets_and_shared_pool():
    with module_scope(MID):
        p=module_path(MID);cat=read("prompts")["catalog"];scenes=cat["scenes"]
        assert len(scenes)>=33
        for key in (*scenes,"preview","logo"):
            assert ET.parse(p/"assets"/(key+".svg")).getroot().tag.endswith("svg")
        theme=json.loads((p/"config/theme.json").read_text())["theme"]
        assert all(theme["sceneImages"][x].endswith(x+".svg") for x in scenes)
        cat=ga._catalog(MID)["background"]
        for key in ("module-cover:cover","module-logo:logo","generic:historic_hotel","generic:snowy_town","group:troupe:crimson_carnival","species:automata"):
            assert key in cat and len(mb.prompt_for(cat[key]))>=60,key
        for row in read("discovery_museum")["categories"]:
            item=cat["relic:"+row["id"]]
            assert item["asset_type"]=="icon"
            assert "gray" in mb.prompt_for(item).lower()
        assert not any(k.startswith("artifact:") for k in cat)
        full=ga._catalog(MID)["enemy"]; compact=ga._selected_catalog(MID,{"enemy_pool_mode":"compact"})["enemy"]
        pool={k:v for k,v in full.items() if v["kind"]=="pool"}; small={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert 0<len(pool)==ep.VARIANTS*len(small)<3500
        assert set(full)-set(pool)==set(compact)-set(small)
        print("PASS",len(scenes)+2,"original SVG files; reusable detailed/compact",len(pool),len(small))
