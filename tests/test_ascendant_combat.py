"""Integration with every authored Ascendant combat ability and real class resources."""
import copy,random
import pytest
from ud import combat,combat_extended as ext
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible

@pytest.fixture(scope="module")
def world():
    rec=get_module("ascendant")
    assert rec and rec.get("valid"),rec.get("errors") if rec else "Ascendant missing"
    data=rec["data"]
    with module_scope("ascendant",data):
        defs={a["id"]:a for a in data["abilities"]}
        states={}
        for i,cl in enumerate(data["classes"]):
            cid=cl["id"]
            b=foundation(500+i,overrides={"archetype":cid,"rank":6})
            b["level"]=max(x["max_level"] for x in data["rarity"])
            st=finalize(b,local_bio(b));assert st["archetype"]==cid;states[cid]=st
        yield data,defs,states

def char(st,id):
    return {"id":id,"name":id,"state":st}

def clone(s):
    # The battle engine reads these immutable, snapshotted large dictionaries.
    # Clone all changing state for each independent action test.
    return {k:v if k in ("abilities","statuses","combat_rules","synergy_rules","summon_rules") else copy.deepcopy(v) for k,v in s.items()}

def test_every_ascendant_ability_executes(world):
    data,defs,states=world
    assert len(defs)>=550 and ext.validate(data)
    copy_skill=next(a for a in defs.values() if ext.copyable(a) and a["target"]=="enemy")
    donor=copy.deepcopy(states[copy_skill["classes"][0]])
    donor["loadout"]=[copy_skill["id"]];donor["abilities"][copy_skill["id"]]=1
    bases={}
    for cl,st in states.items():
        bases[cl]=combat.make_battle([char(st,"actor"),char(donor,"friend")],[char(donor,"enemy")],731,control="both")
        assert set(data["combat_resources"]["classes"][cl]) <= set(combat.get(bases[cl],"A0")["resources"])
    attempted=set()
    for i,a in enumerate(defs.values()):
        try:
            if a["category"]=="passive":
                st=next((x for x in states.values() if ability_compatible(x,a)),None)
                if st is None:
                    # Innate group passives need the appropriate saved identity.
                    overrides={"rank":6,"groups":{k:v[0] for k,v in a.get("groups",{}).items()}}
                    if a.get("classes"):overrides["archetype"]=a["classes"][0]
                    b=foundation(9000+i,overrides=overrides);b["level"]=120
                    st=finalize(b,local_bio(b))
                assert ability_compatible(st,a)
                st=copy.deepcopy(st);st["passives"]=[a["id"]];st["abilities"][a["id"]]=1
                u=combat.make_unit(char(st,"passive"),"A",0,"mid",defs)
                assert a["effects"][0]["op"] in {e["op"] for e in u["passive_effects"]}
                attempted.add(a["id"]);continue
            cl=next((k for k,st in states.items() if ability_compatible(st,a)),None)
            assert cl,"no compatible representative class"
            s=clone(bases[cl]);s["order"]=["A0","B0","A1"];s["turn"]=0
            s["abilities"]={**s["abilities"],a["id"]:a}
            u=combat.active(s);u["abilities"]=[a["id"]];u["ability_levels"][a["id"]]=1
            u["cooldowns"]={};u["effects"]=[];u["ap"]=5
            for actor in s["units"]:
                actor["hp"]=max(1,actor["max_hp"]//2)
                for pool in actor.get("resources",{}).values():pool["current"]=pool["max"]
            # Revive requires a real defeated ally; mimic requires another
            # unit with a safe native skill, not a copied/custom stand-in.
            if any(e["op"]=="revive" for e in a["effects"]):combat.get(s,"A1")["hp"]=0
            assert a["id"] in {x["id"] for x in combat.available(s,u)}
            targets=combat.valid_targets(s,u,a);assert targets
            target=next((t for t in targets if t["id"]!="A0"),targets[0])
            combat.action(s,a["id"],target["id"])
            assert u["record"]["uses"].get(a["id"])==1
            assert all(0<=p["current"]<=p["max"] for actor in s["units"] for p in actor.get("resources",{}).values())
            attempted.add(a["id"])
        except Exception as e:
            raise AssertionError(f"Failed actual ability {a['id']}: {e}") from e
    assert attempted==set(defs)

def test_ascendant_bounded_random_team_ai(world):
    data,defs,states=world;r=random.Random(8391);classes=list(states)
    fight_classes=[["speedster","mimic","shapeshifter","time_manipulator","power_nullifier"]]
    fight_classes += [r.sample(classes,5) for _ in range(11)]
    wins={"A":0,"B":0,"draw":0}
    for i,selected in enumerate(fight_classes):
        opponent=r.sample(classes,5)
        def team(chosen,label):
            out=[]
            for j,cl in enumerate(chosen):
                st=copy.deepcopy(states[cl])
                eligible=[a for a in defs.values() if a["category"]!="passive" and ability_compatible(st,a)]
                advanced=[a for a in eligible if any(e["op"] in ext.ADVANCED_OPS for e in a["effects"])]
                selected=(advanced[:2]+r.sample([a for a in eligible if a not in advanced], min(5,len(eligible)-len(advanced))))[:7]
                st["loadout"]=[a["id"] for a in selected];st["abilities"].update({a["id"]:1 for a in selected})
                out.append(char(st,f"{label}{j}"))
            return out
        s=combat.make_battle(team(selected,"a"),team(opponent,"b"),440+i,difficulty="expert",max_rounds=60)
        combat.simulate(s,1000)
        assert s["status"]=="complete" and s["round"]<=60
        wins[s["winner"]]+=1
        for u in s["units"]:
            assert u.get("combo_chain_used",0)<=3
            assert all(0<=p["current"]<=p["max"] for p in u.get("resources",{}).values())
    assert sum(wins.values())==12
    print("Ascendant seeded random teams:",wins)
