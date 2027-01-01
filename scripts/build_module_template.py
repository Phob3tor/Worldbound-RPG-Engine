"""Regenerate the small, standalone modding template from the declared module format.

This developer script is not used by the engine. The resulting data module has
its own class/ability/mission IDs, no registration in Python or React.
"""
from pathlib import Path
import copy,json,shutil

ROOT=Path(__file__).resolve().parents[1]
src=ROOT/"modules/underworld-dynasty"
out=ROOT/"module-template/lantern-frontier"
out.mkdir(parents=True,exist_ok=True)
manifest=json.loads((src/"manifest.json").read_text())
data={k:json.loads((src/p).read_text()) for k,p in manifest["content"].items()}
# Replace core class IDs by five example roles throughout every reference.
mapping={"brawler":"wanderer","enforcer":"wanderer","bodyguard":"keeper","marksman":"scout",
         "infiltrator":"scout","saboteur":"scout","hacker":"sage","technician":"sage",
         "medic":"mender","strategist":"sage","negotiator":"mender","mastermind":"sage"}
selected={"brawler":"Wanderer","bodyguard":"Keeper","marksman":"Scout","hacker":"Sage","medic":"Mender"}
def replace(x):
    if isinstance(x,str):return mapping.get(x,x)
    if isinstance(x,list):return [replace(v) for v in x]
    if isinstance(x,dict):return {mapping.get(k,k):replace(v) for k,v in x.items()}
    return x
new=replace(data)
def dedup_roles(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k in ("classes","allowed_classes","lead_classes") and isinstance(v,list) and all(isinstance(x,str) for x in v):obj[k]=list(dict.fromkeys(v))
            else:dedup_roles(v)
    elif isinstance(obj,list):
        for v in obj:dedup_roles(v)
dedup_roles(new)
new["classes"]=[]
for c in data["classes"]:
    if c["id"] in selected:new["classes"].append({**c,"id":mapping[c["id"]],"name":selected[c["id"]],"description":"Example frontier role; adjust this definition and its talents."})
new["talents"]={mapping[k]:v for k,v in data["talents"].items() if k in selected}
new["mastery"]={
 "wanderer":["Wanderer","damage","attack"],"keeper":["Keeper","taken","defense"],
 "scout":["Scout","crits","attack"],"sage":["Sage","uses","initiative"],"mender":["Mender","healing","hp"]
}
# Small general-purpose library: preserve existing bounded effects while
# giving each example a new stable ID and neutral name.
pool=data["abilities"]; chosen=[];seen=set()
for rank in range(1,7):
    for category in ("direct","support","passive"):
        a=next((x for x in pool if x["rank"]==rank and x["category"]==category and x["level"]==1 and x["id"] not in seen),None)
        if a is None:a=next((x for x in pool if x["rank"]<=rank and x["category"]==category and x["id"] not in seen),None)
        if not a:continue
        seen.add(a["id"]);a=copy.deepcopy(a);a.update(id=f"frontier_{category}_{rank}",name=f"Lantern {category.title()} {rank}",classes=[],factions=[],rank=rank,level=1,icon_prompt="A single centered brass lantern symbol");chosen.append(a)
new["abilities"]=chosen
new["combat_rules"]={"basic_type":"melee","enforce_ability_classes":True}
new["synergies"]=[{"id":"lantern_pair","name":"Lantern pair","description":"A keeper protects a wanderer.","groups":[["keeper"],["wanderer"]],"effects":[{"type":"stat","stat":"defense","power":.04,"classes":["keeper"]}]}]
# Two factions; keep all generic equipment sets except removed faction sets.
f=new["factions"];f["factions"]={k:v for k,v in list(f["factions"].items())[:2]}
for k,v in f["factions"].items():
    v.update(name="Lamplighters" if k=="velvet_circuit" else "Bridgekeepers",description="An example alliance on the lantern frontier.")
f["sets"]={k:v for k,v in f["sets"].items() if k in {x["set_id"] for x in f["factions"].values()}}
g=new["gear_rules"];g["sets"]={k:v for k,v in g["sets"].items() if not v.get("faction_only") or k in f["sets"]}
new["bosses"]=[new["bosses"][0]]
new["bosses"][0].update(id="frontier_warden",name="Lantern Warden",description="An ancient guardian tests the keepers of the frontier.")
new["raids"]=[new["raids"][0]]
new["raids"][0].update(id="lantern_vault",name="Lantern Vault",description="A short sample dungeon route.")
for stage in new["raids"][0]["stages"]:
    if stage.get("boss_id"):stage["boss_id"]="frontier_warden"
g["boss_sets"]={"frontier_warden":new["bosses"][0]["set_id"]}
g["raid_sets"]={"lantern_vault":new["raids"][0]["set_id"]}
for slot,rows in g["bases"].items():g["bases"][slot]=rows[:3]
new["equipment"]=new["equipment"][:3]
new["campaign"]=[{"id":"lantern_chapter","name":"The Lantern Frontier","story":"The road between two lantern towns needs guardians.","color":"#77b6c8","missions":[
 {"id":"lantern_first","name":"First light","story":"Escort a caravan between the lantern stations.","rank":1,"level":1,"size":1,"reward":8,"background":"warehouse"},
 {"id":"lantern_second","name":"The watchtower","story":"Win the trial at the border tower.","rank":2,"level":5,"size":2,"reward":14,"background":"courtyard"}]}]
w=new["world_rules"];w["legacy_campaign_anchor"]=None;w["legacy_campaign_expansion"]=None
w["quests"]["rotation_salt"]="lantern-frontier"
w["expeditions"]=w["expeditions"][:2]
w["bounty"]["lead_classes"]=list(mapping.values())
w["bounty"]["lead_classes"]=list(dict.fromkeys(w["bounty"]["lead_classes"]))
# Avoid impossible class-count achievement in reduced starter module.
for x in w["quests"]["achievements"]:
    if x.get("metric")=="classes":x["target"]=min(5,x["target"])
new["names"]={"first":["Ada","Lian","Oren","Mira","Tavi","Selene"],"first_female":["Ada","Mira","Selene"],"first_male":["Lian","Oren","Tavi"],"last":["Lantern","Reed","Ash","Vale","Pearl","Cairn"],"alias":["Pathfinder","Beacon","Sentinel"]}
new["appearance"]["origin"]=[{"value":"Lantern Frontier","weight":1}]
new["appearance"]["clothes"]=[{"value":"weathered traveler coat","weight":1},{"value":"padded keeper vest","weight":1}]
# Template intentionally uses generic prompt style and the complete required key
# structure (the author can refine one category at a time).
for k in ("character_portrait","enemy_fallback","boss_portrait","profile_portrait","location_background","reward_background"):
    new["prompts"][k]=new["prompts"][k].replace("Contemporary urban noir","Illustrated lantern frontier adventure").replace("underworld","frontier").replace("Underworld Dynasty","Lantern Frontier")
new["prompts"]["avatar_default"]="A fictional adult traveler in a lantern-lit frontier village."
new["prompts"]["catalog"]["scenes"]={k:"an original lantern-lit frontier environment, "+k for k in new["prompts"]["catalog"]["scenes"]}
new["generation"]["prompt_prefix"]="Original fictional lantern frontier adventure, muted teal and brass."
new["generation"]["artstyle"]="fantasy-illustration"
# 1.1 declarative sample: a second affiliation and branching graph.
new["groupings"]=[{"id":"guild","name":"Guild","members":[{"id":"wayfinders","name":"Wayfinders","weight":1},{"id":"lamplight","name":"Lamplight Guild","weight":1}]}]
new["synergies"].append({"id":"guild_pair","name":"Guild partnership","description":"Two members of the same guild share training.","group_conditions":{"guild":{"same":2}},"effects":[{"type":"stat","stat":"initiative","power":.03}]})
def talent_node(id,name,x,y,stat,requires=None,exclusive=None):
    n={"id":id,"name":name,"description":name+" training.","position":{"x":x,"y":y},"cap":1,"cost":1,"level":1,"rank":1,"requires":requires or [],"effects":[{"stat":stat,"label":stat.title(),"mode":"relative","amount":.02}]}
    if exclusive:n["exclusive_group"]=exclusive
    return n
new["talents"]={"format":"graph","enabled":True,"points":{"cap":12,"refund_enabled":True,"refund_cost":2,"sources":[{"source":"level","start":1,"end":150,"every":5,"amount":1}]},"trees":[{"id":"frontier_training","name":"Frontier training","description":"A small connected graph; add more trees as needed.","nodes":[talent_node("frontier_root","Foundation",240,40,"hp"),talent_node("frontier_guard","Guard",120,180,"defense",[{"id":"frontier_root","ranks":1}],"frontier_path"),talent_node("frontier_strike","Strike",360,180,"attack",[{"id":"frontier_root","ranks":1}],"frontier_path")]}]}
# 1.2 compatibility and optional feature scaffolding. Keep this sample deliberately small.
new["compatibility"]={"version":1,"rules":[{"target":"class","when":{"faction":["velvet_circuit"]},"weights":{"scout":2.0}},{"target":"talent","when":{"class":["keeper"]},"allow":["frontier_training"]}]}
# A complete small station and material recipe, without a conversion cycle.
def sample_row(id,name):return {"id":id,"name":name,"description":name+" for lantern travelers.","icon_prompt":"A centered brass lantern emblem."}
new["crafting"]={"enabled":True,"stations":{"lantern_forge":sample_row("lantern_forge","Lantern forge")},"categories":{"lantern_smithing":sample_row("lantern_smithing","Smithing")},"recipes":{"frontier_alloy":{**sample_row("frontier_alloy","Refine alloy"),"station":"lantern_forge","category":"lantern_smithing","cost":{"training":2,"materials":{"components":4}},"result":{"kind":"material","material_id":"alloy","amount":1},"duration":5}},"max_queue":4}

# Demonstrate a single socket, craftable component and capped enchant.
new["gear_rules"]["material_definitions"]=[x for x in new["gear_rules"].get("material_definitions",[]) if x["id"] in ("components","alloy","cores")]
new["gear_rules"]["material_definitions"].append({**sample_row("lantern_crystal","Lantern crystal")})
new["crafting"]["recipes"]["frontier_crystal"]={**sample_row("frontier_crystal","Cut lantern crystal"),"station":"lantern_forge","category":"lantern_smithing","cost":{"training":2,"materials":{"alloy":2}},"result":{"kind":"material","material_id":"lantern_crystal","amount":1},"duration":5}
new["crafting"]["socket_types"]={"lantern_socket":{**sample_row("lantern_socket","Lantern socket"),"removable":True,"return_component":True,"install_cost":{"training":1},"remove_cost":{"training":1}}}
new["crafting"]["socket_rules"]=[{"min_rarity":2,"types":["lantern_socket"]}]
new["crafting"]["components"]={"bright_crystal":{**sample_row("bright_crystal","Bright crystal"),"type":"lantern_socket","material_id":"lantern_crystal","rarity":2,"bonuses":{"accuracy":.006}}}
new["crafting"]["enchantments"]={"lantern_blessing":{**sample_row("lantern_blessing","Lantern blessing"),"rarity":2,"bonuses":{"hp":4},"max_level":2,"removable":True,"remove_cost":{"training":1},"cost":{"training":5,"materials":{"alloy":1}}}}
new["crafting"]["enchant_limit"]=1
new["crafting"]["bonus_caps"]={"hp":12,"accuracy":.02}
new["crafting"]["salvage"]={"sockets":"return","enchantments":"destroy"}
new["combat_resources"]={"definitions":[{"id":"focus","name":"Focus","color":"#7ad3cf","max":5,"start":3,"regen":1,"action_gain":0}],"default":[],"classes":{"sage":["focus"]}}
new["summons"]={"max_per_team":1,"max_per_owner":1,"max_total_per_team":4,"templates":[{"id":"lantern_wisp","name":"Lantern Wisp","archetype":"sage","duration":2,"owner_death":"remove","stats":{"hp":0.4,"attack":0.4,"defense":0.4,"initiative":0.8},"damage_type":"melee","basic_action":"damage","basic_power":0.7,"abilities":[],"animation":"melee"}]}
new["abilities"].append({"id":"frontier_call_wisp","name":"Call Lantern Wisp","description":"A temporary lantern companion.","category":"support","target":"self","rank":2,"level":1,"classes":["sage"],"ap":0,"resource_costs":{"focus":3},"cooldown":4,"effects":[{"op":"summon","summon":"lantern_wisp","power":1}],"weight":1,"accuracy":1,"max_level":1,"icon_prompt":"A centered ethereal lantern","animation":"melee"})
manifest["mechanics"]=list(dict.fromkeys([x for x in manifest["mechanics"] if x not in ("sockets","enchanting")]+["crafting","sockets","enchanting","battle_resources","summoning"]))
new["patrons"]={"enabled":True,"label":"Guiding lantern","progress_label":"Trust","max_favor":1000,"points":{"win":6,"campaign":8},"tiers":[{"threshold":0,"multiplier":.25},{"threshold":50,"multiplier":.5},{"threshold":150,"multiplier":1}],"patrons":[{"id":"north_star","name":"North Star","description":"Steady hands guide the keepers.","bonuses":{"accuracy":.02,"defense":.04},"synergy":{"stat":"defense","power":.02,"min_members":2}},{"id":"morning_flame","name":"Morning Flame","description":"Bright beacons favor wanderers.","bonuses":{"attack":.04,"initiative":.02},"synergy":{"stat":"initiative","power":.02,"min_members":2}}]}
manifest["mechanics"].append("patrons")
# 1.4 demonstration: species/family keys cover the existing primary affiliations.
# The same neutral style can depict a human or a clockwork lamp guardian.
class_ids=[c["id"] for c in new["classes"]]
new["species"]={
 "velvet_circuit":{"species":"human","name":"Human traveler","allowed_classes":class_ids,"name_pool":"human",
   "visual":{"anatomy":"ordinary human facial structure","composition":"centered face and upper torso, adult traveler"},
   "subtypes":[{"id":"frontier_human","name":"Frontier human","weight":1,"traits":"human traveler","forms":[{"value":"natural","weight":1}]}]},
 "iron_harbor":{"species":"clockwork_guardian","name":"Clockwork guardian","allowed_classes":class_ids,"name_pool":"human","nonbiological":True,
   "gender_weights":{"male":48,"female":48,"nonbinary":4},
   "visual":{"anatomy":"brass mechanical head, riveted plates, glass lantern lens instead of human eyes, visible gear joints","composition":"centered head and mechanical upper torso","genderless":True,"nonhumanoid":True,"omit_traits":["skin","hair_color","hair_texture","hair_length","hairstyle","face","eye_shape","eye_color"]},
   "subtypes":[{"id":"lantern_construct","name":"Lantern construct","weight":1,"traits":"clockwork body","forms":[{"value":"closed chassis","weight":1},{"value":"open chassis","weight":1}],
   "form_visuals":{"closed chassis":{"details":"closed brass protective casing"},"open chassis":{"details":"exposed clockwork gears under glowing lantern glass"}}}]}
}
new["prompts"]["character_portrait"]="Portrait of $subject, class $archetype. $supernatural. $traits. Lantern-lit frontier setting, original RPG character, no lettering."
# 1.5: optional individual growth, one module-local trait and a vehicle route.
new["individualization"]={"traits_enabled":True,"potential_enabled":True,"traits":[{"id":"lantern_watcher","name":"Lantern Watcher","name_de":"Laternenwächter","description":"Alert near the watch fires.","description_de":"Wachsam an den Wachtfeuern.","kind":"positive","weight":1,"effects":{"initiative":.03,"accuracy":.015}}]}
w["expedition_vehicles"]={"enabled":True,"name":"Caravans","singular":"Caravan","max_level":10,"max_owned":3,"starter_type":"lantern_cart","types":[{"id":"lantern_cart","name":"Lantern Cart","description":"A practical frontier wagon.","portrait_prompt":"A lantern-lit frontier travel wagon","quality":1,"stats":{"durability":20,"speed":25,"maneuver":20,"cargo":25,"crew":3,"armament":0}}],"slots":[{"id":"wheel","name":"Wheels"}],"equipment":[{"id":"sturdy_wheel","name":"Sturdy wheels","slot":"wheel","description":"Reinforced wagon wheels.","cost":{"materials":{"components":4}},"bonuses":{"durability":5}}],"roles":[{"id":"guide","name":"Guide","attributes":["perception"],"benefit":"duration","weight":.05}],"events":[{"id":"clear_road","name":"Clear road","description":"The frontier road is clear.","kind":"bonus","reward_bonus":.05}]}
sample_route=copy.deepcopy(w["expeditions"][0])
sample_route.update(id="lantern_cart_route",name="Lantern Cart Route",size=1,vehicle={"required_roles":["guide"],"min_vehicle_level":1,"min_quality":1,"success_chance":.95,"events":["clear_road"],"xp":25,"member_xp":10})
w["expeditions"].append(sample_route)
# 1.6 optional examples: ordinary guild bonuses, factual history and
# independently enabled, data-defined rival encounters. Full identity and
# awakening configurations are demonstrated in Ascendant rather than adding
# unrelated superhero concepts to this neutral frontier.
new["groupings"][0]["members"][0].update(visual="brass guild insignia and a weathered traveling mantle",attribute_bonus={"strength":1})
new["identity_rules"]={"enabled":False}
new["awakening"]={"enabled":False}
new["chronicle"]={"enabled":True,"llm_enabled":False,"events":["recruited","first_victory","rank_advanced"]}
sample_scene=next(iter(new["prompts"]["catalog"]["scenes"]))
w["nemesis"]={"enabled":True,"max_rivals":2,"max_stage":2,"rank":1,"level":1,"stage_levels":2,"ally_count":0,"background":sample_scene,"alias_prefixes":["Lantern","Dust"],"alias_suffixes":["Rook","Watcher"],"reward":{"training":1,"xp":25}}
w["crises"]={"enabled":True,"max_active":1,"max_stages":2,"templates":[{"id":"lantern_alarm","name":"Lantern alarm","description":"Find and help the missing watch party.","reward":{"training":1,"xp":30},"stages":[{"id":"lantern_search","name":"Search the road","description":"Clear the dangerous route.","scenes":[sample_scene],"rank":1,"level":1,"size":1,"difficulty":"easy"},{"id":"lantern_rescue","name":"Rescue the watch","description":"Secure the retreat.","scenes":[sample_scene],"rank":1,"level":2,"size":1,"difficulty":"normal"}]}]}
manifest["mechanics"]+=["chronicle","nemesis","crises"]
# 1.7 optional hazards and compact base, both independent of older modules.
new["hazards"]={"definitions":{"quiet_road":{"name":"Quiet road","description":"No additional exposure.","countermeasures":"None required."}},"scenes":{sample_scene:"quiet_road"}}
new["settlement"]={"enabled":True,"name":"Lantern station","description":"Optional frontier rest stop producing workshop supplies.","offline_cap_hours":24,"buildings":[{"id":"workshop","name":"Lantern workshop","description":"Repair lanterns and gather components.","art_prompt":"An empty lantern-lit frontier workshop, practical wooden benches, simple tools","max_level":3,"initial_level":1,"assignment_capacity":1,"preferred_classes":["sage"],"attribute":"intelligence","production":{"components":1},"cost":{"materials":{"components":5}},"effects":{"craft_duration":.02},"requirements":{}}]}
new["prompts"]["building_art"]="Wide cinematic scene of $label. $description. Empty foreground, no figures, text or logos."
manifest["mechanics"]+=["settlement"]
# 1.8 generic optional anatomy taxonomy: non-animal worlds can define their
# own body plans and species. The sample preserves the existing traveler's gear.
for faction,profile in new["species"].items():
    for variant in profile["subtypes"]:
        variant.update(taxon_id=profile["species"],taxon_name=profile["name"],
            variant_kind="species",scientific_name="Homo sapiens" if profile["species"]=="human" else "Fictional clockwork construct",
            anatomy_id="humanoid" if profile["species"]=="human" else "construct",
            size_id="medium",movement_ids=["walk"],habitat_ids=["frontier"],natural_slots=list(new["gear_rules"]["slots"]))
new["anatomy"]={"enabled":True,"types":{k:{"name":n,"allowed_movements":["walk"],"allowed_slots":list(new["gear_rules"]["slots"])} for k,n in (("humanoid","Humanoid"),("construct","Clockwork body"))},
    "sizes":{"medium":{"name":"Medium","modifiers":{}}},"movements":{"walk":{"name":"Walk"}},
    "habitats":{"frontier":{"name":"Frontier","scene_ids":[sample_scene],"matched_modifiers":{"initiative":.02}}}}
new["compendium"]={"enabled":True,"name":"Traveler compendium","description":"Optional species discovery example.","achievements":[{"id":"compendium_first_traveler","name":"First traveler","metric":"compendium_taxa","target":1,"label":"Discovered species","category":"Compendium","reward":{"training":1,"promotion":1,"tokens":{},"materials":{},"gear_specs":[],"farm_marks":0}}]}
# 1.9 optional development sample, independent of microscopic setting.
new["development"]={"enabled":True,"evolution":{"enabled":True,"paths":[{"id":"frontier_path","name":"Frontier training","description":"Example branching growth.","nodes":[{"id":"frontier_init","name":"Initiation","description":"First adaptation.","requires":[],"level":2,"rank":1,"cost":2,"bonuses":{"hp":.02},"visual_hint":"Subtle lantern motif"},{"id":"frontier_guard","name":"Guard","description":"Protective adaptation.","requires":["frontier_init"],"level":4,"rank":1,"cost":3,"bonuses":{"defense":.02},"visual_hint":"Lantern emblem"},{"id":"frontier_swift","name":"Swift","description":"Mobility adaptation.","requires":["frontier_init"],"level":4,"rank":1,"cost":3,"bonuses":{"initiative":.02},"visual_hint":"Wind motif"}]}]},"symbiosis":{"enabled":True,"rules":[{"id":"frontier_link","name":"Shared journey","description":"Cooperative practice.","left":{"classes":["keeper"]},"right":{"classes":["mender","scout"]},"thresholds":[3,8,15],"max_level":3,"bonuses":{"defense":.03}}]},"colonies":{"enabled":True,"max_colonies":3,"max_members":5,"max_level":5,"specializations":[{"id":"frontier_company","name":"Travel company","description":"Persistent cooperative group.","production":10,"bonus":{"hp":.025}}],"research":[{"id":"frontier_craft","name":"Trail practice","description":"Modest cooperative improvement.","cost":12,"min_level":1,"bonuses":{"defense":.01}}]}}
manifest["mechanics"]+=["development","evolution","symbiosis","colonies"]
manifest["mechanics"]+=["anatomy","compendium"]
# 1.10 optional mechanics: disabled by default, safe examples in the modding guide.
new["frontier_systems"]={"enabled":False}
new["world_rules"]["duels"]={"enabled":False}
new["world_rules"]["time_states"]={"enabled":False}
new["campaign"][0]["missions"][0]["conditions"]={"min_team":1,"max_team":5}
# 1.12 optional fictional identity, agency network and operation paths.
# These features intentionally remain disabled in the generic example.
for key in ("agent_identity", "agent_network", "operations"):
    new[key] = {"enabled": False}
new["department_bureau"]={"enabled":False,"work_orders":[]}
new["career_identity"]={"enabled":False}
# 1.14: opt-in academic profile and works; generic template remains non-debate.
new.update({'intellectual_identity': {'enabled': False}, 'scholarly_academy': {'enabled': False, 'mentor_cap': 1, 'mentoring_bonus': 1, 'publish_cap': 0, 'works': []}, 'wisdom_reference': {'enabled': False, 'reviewed_on': '', 'sources': [], 'entries': []}})
# 1.15: personal history and regional campaign remain optional, disabled here.
new['personal_background']={'enabled':False}
new['regional_campaign']={'enabled':False,'name':'Regional campaign','regions':[],'campaign_effect':{},'humanitarian_effect':{},'income_interval_hours':24}
# 1.16: journeys, museum and expedition background are explicitly opt-in.
for optional in ("expedition_journeys","discovery_museum","expedition_identity"):
    new[optional]={"enabled":False}
new["broadcast_production"]={"enabled":False}
new["broadcast_identity"]={"enabled":False}
for optional in ("carnival_identity","carnival_performances","carnival_curiosities","implants","neon_identity"):
    new[optional]={"enabled":False}
new["age_distribution"]={"version":1,"default":[{"min":18,"max":24,"weight":12},{"min":25,"max":40,"weight":65},{"min":41,"max":60,"weight":20},{"min":61,"max":80,"weight":3}],"classes":{},"species":{},"subtypes":{}}
new["generation"]["character_context"]="A fictional lantern-lit frontier settlement, with practical weathered clothing and modest equipment suited to the authored role."
manifest.update(engine_versions=["1.21.x"],version="1.21.0",languages=["en","de"],id="lantern-frontier",name="Lantern Frontier (example)",author="Module template",genre="Frontier adventure",description="Small example data module with independent class and mission IDs.",long_description="A compact demonstration module; extend its JSON definitions to design your own world.")
manifest["content"]={}
for k,v in new.items():
    path=("prompts/prompts.json" if k=="prompts" else "names/names.json" if k=="names" else f"content/{k}.json")
    p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n")
    manifest["content"][k]=path
(out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
for d in ("config","locales","assets"): (out/d).mkdir(exist_ok=True)
(out/"config/theme.json").write_text(json.dumps({"theme":{"background":"#101b25","accent":"#7ad3cf","panel":"#1d303c","secondary":"#be975b"},"terminology":{"en":{"Headquarters":"Lantern station"},"de":{"Headquarters":"Laternenstation"}}},indent=2))
for lang in ("de","en"):(out/"locales"/f"{lang}.json").write_text(json.dumps({"Lantern Frontier":"Laternenland","First light":"Erstes Licht","The watchtower":"Der Wachturm"} if lang=="de" else {},indent=2))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360"><rect fill="#101b25" width="640" height="360"/><path d="M0 300L150 90 300 290 470 110 640 310V360H0Z" fill="#28474f"/><path fill="#d2a65a" d="M290 90h60v160h-60z"/><path d="M280 85h80M280 255h80M320 45v40" stroke="#f9dea1" stroke-width="12"/><circle cx="320" cy="170" r="20" fill="#ffefba"/></svg>'
for name in ("logo","preview"):(out/"assets"/f"{name}.svg").write_text(svg)
