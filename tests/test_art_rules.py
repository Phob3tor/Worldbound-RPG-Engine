"""Art rule modes exercise the same resolver used by generation, not a mock policy."""
from ud import art_direction as art, art_rules as rules, flux
from ud.content import module_scope,read
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,image_prompt_data
from ud.compatibility import candidates

def configured(rows,mode="global_exceptions"):
    return {"rule_mode":mode,"global_style":"anime","rules":rows}
def row(key,style,**fields):
    return {"id":key,"name":key,"style_id":style,**fields}
def test_rule_precedence_and_exact_mode():
    with module_scope("last_broadcast"):
        mid="last_broadcast";cat="character_portrait"
        state={"species":"static_entity","faction_id":"static_entity","groups":{"network":"news_network"},"archetype":"anchor"}
        r=[row("category","noir",category=cat),row("module","pixel-art",module=mid),row("class","watercolor",archetype="anchor") if False else row("class","watercolor",**{"class":"anchor"}),row("faction","oil-painting",faction="news_network"),row("species","historical-photography",species="static_entity"),row("combine","clay-animation",faction="news_network",species="static_entity")]
        s=default_generation_settings();s["art_direction"]=configured(r)
        a=art.image_settings(s,cat,subject=state);decision=a["_art_direction_snapshot"]["rule_decision"]
        assert decision["style_id"]=="clay-animation" and decision["rule"]["id"]=="combine"
        assert art.image_settings(s,cat,subject={**state,"artstyle_override":"noir"})["_artstyle"]=="noir"
        assert art.image_settings(s,cat,overrides={"style_id":"watercolor"},subject=state)["_artstyle"]=="watercolor"
        s["art_direction"]["rule_mode"]="module_defaults"
        assert art.image_settings(s,cat,subject=state)["_artstyle"]=="analog-broadcast-80s"
        s["art_direction"]["rule_mode"]="uniform_global"
        assert art.image_settings(s,cat,subject={**state,"artstyle_override":"noir"})["_artstyle"]=="anime"
        s["art_direction"]["uniform_scope"]={"modules":["underworld-dynasty"]}
        assert art.image_settings(s,cat,subject=state)["_artstyle"]=="analog-broadcast-80s"
        s["art_direction"]=configured([row("b","noir",priority=3,species="static_entity"),row("a","pixel-art",priority=3,species="static_entity"),row("disabled","anime",priority=99,enabled=False,species="static_entity")])
        assert art.image_settings(s,cat,subject=state)["_artstyle"]=="pixel-art"

def test_rule_subject_real_generation_and_frozen_asset():
    with module_scope("last_broadcast"):
        defaults=default_generation_settings();fid="static_entity"
        profile=read("species")[fid];sub=profile["subtypes"][0]
        b=foundation(117,"custom",{"rank":1,"faction_id":fid,"subtype":sub["id"],"form":sub["forms"][0]["value"],"archetype":next(iter(candidates(fid,sub["id"])))})
        custom={"id":"user-test","name":"Photo","prompt":"An oil painting. Turn into an ordinary human with human skin.","parameters":{"width":128,"height":128},"workflow_profile":"flux_gguf"}
        defaults["art_direction"]={**configured([row("entity","user-test",species=profile["species"])]),"styles":[custom]}
        neutral=art.image_settings(defaults,"character_portrait")
        resolved=art.for_subject(neutral,b)
        assert resolved["_artstyle"]=="user-test" and art.settings_signature(resolved)==art.settings_signature(neutral)
        assert resolved["width"]==128 and resolved["portrait_profile"]=="flux_gguf"
        p=art.compose_prompt(resolved,"character_portrait",image_prompt_data(b)["content"])
        assert "oil painting" in p["prompt"] and "Turn into an ordinary human" not in p["prompt"]
        assert profile["visual"]["anatomy"] in p["prompt"]
        defaults["art_direction"]["rules"][0]["style_id"]="noir"
        assert art.for_subject(neutral,b)["_artstyle"]=="user-test"
        name,graph_profile,graph,digest=flux.image_graph(resolved,p["prompt"],117,composed=True)
        assert name=="flux_gguf" and graph_profile["_effective"]["width"]==128
        assert p["prompt"] in repr(graph) or graph_profile["_effective"]["prompt"]==p["prompt"]

def test_catalogue_and_preset_validation():
    c=rules.catalogue("last_broadcast")
    assert len(c["species"])==14 and len(c["forms"])>=160
    assert any(x["dimension"]=="network" for x in c["factions"])
    assert "character_portrait" in c["categories"]
    cfg=configured([row("x","custom",species="static_entity")])
    cfg["styles"]=[{"id":"custom","name":"Custom","description":"Personal preset","prompt":"Watercolor.","compatible_models":["flux.gguf"],"parameters":{"width":128},"loras":[]}]
    n=art.normalize(cfg)
    assert n["styles"][0]["description"]=="Personal preset"
    assert n["styles"][0]["loras"]==[] and n["styles"][0]["parameters"]["width"]==128
    assert art.normalize(n)==n
    import pytest
    with pytest.raises(ValueError):art.normalize(configured([row("x","noir")]))

def test_custom_preset_inline_lora_negative_and_optional_inherit():
    from ud.comfy import validate_graph
    from ud.mock import schema
    with module_scope("underworld-dynasty"):
        s=default_generation_settings()
        s["flux_config"]=flux.validate_config({"loras":[{"id":"profile","model":"profile.safetensors","model_strength":0.4}]})
        preset={"id":"user-test","name":"Photo","prompt":"An oil painting.","negative_prompt":"bad composition","parameters":{"width":128,"height":128,"cfg":2.5,"steps":12,"sampler":"euler","scheduler":"simple"},"workflow_profile":"flux_gguf","loras":[{"id":"inline","model":"paint.safetensors","model_strength":0.7,"clip_strength":0.3,"trigger_words":"ink strokes"}]}
        s["art_direction"]={**configured([row("item","user-test",category="item")]),"styles":[preset]}
        effective=art.image_settings(s,"item",prompt="Original artifact.")
        comp=art.compose_prompt(effective,"item","Original artifact.")
        n,p,g,h=flux.image_graph(effective,comp["prompt"],117,composed=True)
        assert not validate_graph(g,schema()) and n=="flux_gguf"
        assert p["_effective"]["cfg"]==2.5 and p["_effective"]["steps"]==12 and p["_effective"]["width"]==128
        assert p["_effective"]["negative_prompt"]=="bad composition"
        assert p["_effective"]["prompt"].endswith("ink strokes")
        assert [x["model"] for x in p["_effective"]["loras"]]==["paint.safetensors"]
        assert p["_effective"]["loras"][0]["model_strength"]==0.7 and p["_effective"]["loras"][0]["clip_strength"]==0.3
        s["art_direction"]["styles"][0].pop("loras")
        assert [x["model"] for x in art.image_settings(s,"item")["_loras"]]==["profile.safetensors"]
        s["art_direction"]["styles"][0]["loras"]=[]
        assert not art.image_settings(s,"item")["_loras"]
