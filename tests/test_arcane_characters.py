"""Arcane Realms' authored compatibility, identity and actual engine mechanics."""
import copy,json
from collections import Counter
import pytest
from ud.content import module_scope,classes,abilities,DAMAGE,read,ranks
from ud.compatibility import matrix,allowed
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible
from ud.names import choose_name,name_text
from ud.combat import make_battle,simulate,action,valid_targets,available,active
from ud import talent_graph
from ud.synergies import resolve
@pytest.fixture(autouse=True)
def arcane():
    from ud.module_registry import get_module
    rec=get_module("arcane-realms");assert rec and rec["valid"], rec.get("errors") if rec else "missing module"
    with module_scope("arcane-realms",copy.deepcopy(rec["data"])):yield

def recruit(i,cl="warrior",people="humans",rank=6,level=80,gender=None,subtype=None):
    overrides={"archetype":cl,"faction_id":people,"rank":rank}
    if gender:overrides["gender"]=gender
    if subtype:overrides["subtype"]=subtype
    b=foundation(i,"custom",overrides);b["level"]=level
    st=finalize(b,local_bio(b))
    return {"id":str(i),"name":name_text(st["identity"]),"state":st}

def test_arcane_catalogs_are_varied_and_compatible():
    p=read("species"); c=classes(); a=abilities()
    assert len(p)==16 and len(c)==20 and len(a)==350 and len(DAMAGE)==14
    assert len({(x["target"],json.dumps(x["effects"],sort_keys=True)) for x in a.values()})>=320
    assert len(read("status_effects"))==42 and len(read("synergies"))==20
    assert {e["op"] for x in a.values() for e in x["effects"]}>={"summon","resource","drain_resource","transfer_resource","damage","heal","shield","revive","dispel","cleanse","passive_mod","passive_type"}
    assert all(x.get("icon_prompt") and x.get("animation") and x.get("description") for x in a.values())
    cfg=read("talents")
    assert len(cfg["trees"])==27 and len([t for t in cfg["trees"] if t["classes"]])==20
    m=matrix()
    assert set(m)==set(p)
    for people,profile in p.items():
        assert set(m[people]["classes"])==set(profile["allowed_classes"])
        assert min(m[people]["weights"].values())>=1 and max(m[people]["weights"].values())==4
        for cl in c:
            if cl not in profile["allowed_classes"]:
                with pytest.raises(ValueError):foundation(83,"custom",{"archetype":cl,"faction_id":people})
    for cls in c:
        assert len([x for x in a.values() if x.get("classes")==[cls]])==16
        assert any(t["classes"]==[cls] for t in cfg["trees"])

def test_strict_name_pools_gender_equal_and_weighted_generation():
    profiles=read("species");pools=read("names")["pools"]; used=set()
    assert set(profiles)==set(pools) and read("names")["pool_policy"]=="strict"
    for people,p in profiles.items():
        pool=pools[people]
        assert len(pool["first_female"])>=70 and len(pool["first_male"])>=70 and len(pool["last"])>=70
        assert pool["alias"] and p["portrait_hint"] and p["appearance"]
        rolls=Counter()
        for seed in range(32):
            b=foundation(seed,"custom",{"faction_id":people})
            rolls[b["archetype"]]+=1
            g=b["gender"];name=choose_name(b,used)
            assert name["first_name"] in pool["first_"+g] and name["last_name"] in pool["last"]
            assert b["archetype"] in p["allowed_classes"]
        cl=p["allowed_classes"][0]
        m=recruit(456,cl,people,4,36,"male")["state"]
        f=recruit(456,cl,people,4,36,"female")["state"]
        assert m["resistances"]==f["resistances"] and stats(m)==stats(f)
    assert len(used)==512
    # Subtypes own affinity and appearance; opposing subtype signatures denied.
    fire=recruit(42,"sorcerer","elementals",subtype="fire")["state"]
    cold=recruit(42,"sorcerer","elementals",subtype="frost")["state"]
    assert fire["body_material"]!=cold["body_material"]
    assert fire["resistances"]["fire"]>=.15 and fire["resistances"]["fire"]-cold["resistances"]["fire"]>=.30
    assert ability_compatible(fire,abilities()["ar_living_flame"])
    assert not ability_compatible(cold,abilities()["ar_living_flame"])
    for kind in ("undead","infernals","dark_elves"):
        state=recruit(42,profiles[kind]["allowed_classes"][0],kind)["state"]
        assert not allowed(state,"ability","ar_dawnstrike")

def test_every_ability_executes_or_passive_takes_effect():
    profiles=read("species");defs=abilities()
    pool={cl:recruit(100+i,cl) for i,cl in enumerate(classes())}
    enemy=recruit(311,"warrior","humans")
    ally=recruit(312,"priest","celestials")
    cache={}
    for d in defs.values():
        cl=(d.get("classes") or ["warrior"])[0]
        actor=copy.deepcopy(pool[cl])
        if not ability_compatible(actor["state"],d):
            people=d["factions"][0];cl=profiles[people]["allowed_classes"][0];sub=(d.get("subtypes") or [None])[0]
            key=(people,cl,sub)
            if key not in cache:cache[key]=recruit(1000+len(cache),cl,people,subtype=sub)
            actor=copy.deepcopy(cache[key])
        assert ability_compatible(actor["state"],d),d["id"]
        assert actor["state"]["rank"]>=d["rank"] and actor["state"]["level"]>=d["level"]
        actor["state"]["abilities"][d["id"]]=5
        passive=d["category"]=="passive"
        actor["state"]["loadout"]=[] if passive else [d["id"]]
        actor["state"]["passives"]=[d["id"]] if passive else []
        s=make_battle([actor,ally],[enemy],773,difficulty="hard")
        s["order"]=["A0",*[u["id"] for u in s["units"] if u["id"]!="A0"]];s["turn"]=0
        u=active(s);assert u["id"]=="A0";u["ap"]=5
        for p in u.get("resources",{}).values():p["current"]=p["max"]
        if passive:
            assert len(u["passive_effects"])==len(d["effects"])
            simulate(s,steps=4)
        else:
            legal=valid_targets(s,u,s["abilities"][d["id"]]);assert legal
            assert d["id"] in {x["id"] for x in available(s,u)},d["id"]
            action(s,d["id"],legal[0]["id"])
            if any(e["op"]=="summon" for e in d["effects"]):assert any(v.get("summon") for v in s["units"]),d["id"]
        assert all(0<=x["hp"]<=x["max_hp"] and 0<=x["ap"]<=5 and all(0<=p["current"]<=p["max"] for p in x.get("resources",{}).values()) for x in s["units"])

def test_class_talent_paths_and_synergy_real_data():
    cfg=read("talents")
    for cls in classes():
        st=recruit(537,cls)["state"]
        ts=talent_graph.trees_for(cfg,st); assert len(ts)==8
        tree=next(t for t in ts if t["classes"]==[cls]); nodes=tree["nodes"]
        # Follow the right branch's alternative mastery, with legal prereqs.
        ids={n["id"]:n for n in nodes}
        right=next(n for n in nodes if n["id"].endswith("mastery2"))
        req=right["requires"][0];ref=ids[req["id"]];r2=ref["requires"][0];branch=ids[r2["id"]];r3=branch["requires"][0]
        alloc={r3["id"]:r3["ranks"],r2["id"]:r2["ranks"],req["id"]:req["ranks"],right["id"]:1}
        st["talents"]=alloc
        assert talent_graph.alloc(cfg,st)==alloc
        effects=talent_graph.effects(cfg,st)
        assert any(k.startswith("unlock_ability:") and v>=1 for k,v in effects.items())
        assert any(k.startswith("resource_max:") and v>=1 for k,v in effects.items())
        plain=copy.deepcopy(st);plain["talents"]={}
        assert stats(st)["power"]>=stats(plain)["power"]
    team=[{"id":str(i),"archetype":cl,"faction_id":p} for i,(cl,p) in enumerate([("warrior","humans"),("priest","celestials"),("ranger","wood_elves"),("assassin","dark_elves"),("sorcerer","elementals")])]
    active_ids={x["id"] for x in resolve(team)["active"]}
    assert {"ar_iron_and_light","ar_hunter_and_shadow","ar_fellowship_of_four","ar_united_eldervale"}<=active_ids
