"""Arena prompt data, strict name pools, art and LLM graphs."""
import asyncio,json,re
from ud.content import module_scope,read,ranks
from ud import comfy,mock,gear_generation
from ud.rpg import foundation,image_prompt,biography_prompt,local_bio,restrict_generated_alias
from ud.names import choose_name
from ud.generation_settings import default_generation_settings
from ud.gear_rules import roll_gear,category_definitions
from ud.jobs import graph_for


def test_arena_cultural_names_and_portrait_traits():
    with module_scope("arena-of-empires"):
        names=read("names");factions=read("factions")["factions"]
        assert names["pool_policy"]=="strict"
        for nation in factions:
            for gender in ("female","male"):
                base=foundation(500,"custom",{"archetype":"pugilist","faction_id":nation,"gender":gender})
                assigned=choose_name(base);base["assigned_name"]=assigned
                pair=names["pools"][nation]
                assert base["name_pool"]==nation
                assert assigned["first_name"] in pair["first_"+gender] and assigned["last_name"] in pair["last_"+gender]
                person=local_bio(base)
                assert person["first_name"]==assigned["first_name"] and person["last_name"]==assigned["last_name"]
                assert not person["alias"] or person["alias"] in pair["alias"]
                assert restrict_generated_alias(base,{**person,"alias":"unrelated modern name"})["alias"]==""
                text=image_prompt(base)
                assert factions[nation]["name"] in text and "Arena of Empires" in text
                assert "supernatural traits:" not in text
                for field in ("skin","hair_color","eye_color","hairstyle","clothes","armor_style","headwear"):
                    if base.get(field) not in (None,"","none"):assert base[field] in text
                facts=json.loads(biography_prompt(base,"en").split("Character: ",1)[1])
                assert facts["group_name"]==factions[nation]["name"] and facts["naming_convention"]


def test_arena_equipment_prompts_from_declared_categories():
    with module_scope("arena-of-empires"):
        settings=default_generation_settings()
        for seed in range(12):
            item=roll_gear(seed,enemy_rank=2,level=22)
            category=category_definitions()[item["category"]]
            _,profile,graph,_=gear_generation.graph_for(settings,item,"portrait")
            prompt=graph["4"]["inputs"]["text"]
            assert "Arena of Empires" in prompt and "medium-gray" in prompt
            assert "centered horizontally and vertically" in prompt and item["name"] in prompt
            assert category["prompt"] in prompt
            assert graph["6"]["inputs"]["width"]==graph["6"]["inputs"]["height"]
            assert not comfy.validate_graph(graph,mock.schema())
            _,profile,graph,_=gear_generation.graph_for(settings,item,"bio")
            assert "Arena of Empires" in graph["1"]["inputs"]["system_prompt"]
            data=json.loads(graph["1"]["inputs"]["user_prompt"].split("Item: ",1)[1])
            assert data["category"]==category["name"]
        asyncio.run(mock.execute("arena-item-test","test",graph))
        description=gear_generation.parse_description(comfy.extract_output(mock.history["arena-item-test"]["outputs"],profile))
        assert "[MOCK]" in description and "antique arena school" in description and item["name"] in description


def test_arena_prompt_schema_rejects_unknown_placeholders_and_scenes():
    import copy,pytest
    from ud.module_registry import get_module,validate_content
    raw=copy.deepcopy(get_module("arena-of-empires")["data"])
    raw["prompts"]["identity_context"]="Invalid $unknown variable"
    with pytest.raises(ValueError,match="identity context"):
        validate_content(raw)
    raw=copy.deepcopy(get_module("arena-of-empires")["data"])
    raw["prompts"]["catalog"]["mode_art"]["ludus"][1]="unknown-location"
    with pytest.raises(ValueError,match="Unknown extended scene"):
        validate_content(raw)
