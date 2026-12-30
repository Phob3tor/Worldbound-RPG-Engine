"""Visual cues use resolved targets; they must never change combat arithmetic."""
import copy
from ud.combat import make_battle, action, active, available, valid_targets, public_state
from ud.content import abilities,classes,read
from ud.rpg import foundation, finalize, local_bio


def recruit(seed,archetype=None,level=1,faction=None):
    base=foundation(seed,"custom",{"rank":6,**({"archetype":archetype} if archetype else {}),**({"faction_id":faction} if faction else {})})
    base["level"]=level
    state=finalize(base,local_bio(base))
    return {"name":state["identity"]["first_name"],"state":state}


def test_all_active_abilities_emit_actual_visual_targets():
    defs=abilities()
    ids=[k for k,v in defs.items() if v["category"]!="passive"]
    assert len(ids)==175
    for aid in ids:
        # Equip the tested skill on valid classes/allegiances (rather than
        # bypassing newly enforced game rules in a random character fixture).
        ab=defs[aid]
        from ud.compatibility import candidates
        from ud.rpg import ability_compatible
        factions=list(read("factions")["factions"]);roles=ab.get("classes") or list(classes())
        role,required=next((r,f) for f in (ab.get("factions") or factions) for r in roles if r in candidates(f) and ability_compatible({"archetype":r,"faction_id":f,"compatibility_version":1},ab))
        offset=factions.index(required)
        team=[recruit(n*len(factions)+offset,role,ab["level"],required) for n in range(1,4)]
        opposition=[recruit(n*len(factions)+offset,role,ab["level"],required) for n in range(4,7)]
        for c in team+opposition:
            c["state"]["loadout"]=[aid]
            c["state"]["abilities"][aid]=1
        s=make_battle(team,opposition,123,control="both")
        u=active(s)
        u["ap"]=5
        a=next(x for x in available(s,u) if x["id"]==aid)
        pool=valid_targets(s,u,a)
        target=pool[0]["id"]
        # Ensure healing/revival/etc may have a meaningful target.
        action(s,aid,target)
        events=public_state(s)["last_events"]
        cast=events[0]
        assert cast["kind"]=="ability" and cast["ability"]==aid and cast["actor"]==u["id"]
        assert cast["category"]==defs[aid]["category"] and isinstance(cast["theme"],str)
        assert cast["targets"] and set(cast["targets"])<=set(t["id"] for t in pool)
        if a["target"].startswith("all_"):
            assert set(cast["targets"])==set(t["id"] for t in pool)
        elif a["target"].startswith("random_"):
            assert len(cast["targets"])==min(2,len(pool))
        else:
            assert cast["targets"]==[target]
        assert all(e.get("amount",0)>=0 for e in events)


def test_old_battle_snapshot_can_be_resumed_and_emit_new_cues():
    s=make_battle([recruit(1)],[recruit(2)],42)
    # Older archive entries have no targets/category metadata.
    s["log"]=[{"kind":"ability","actor":"A0","ability":"basic","name":"Basic Action","round":1}]
    s["last_events"]=copy.deepcopy(s["log"])
    u=active(s)
    target=next(t["id"] for t in s["units"] if t["side"]!=u["side"])
    action(s,"basic",target)
    assert s["last_events"][0]["targets"]==[target]
    assert s["log"][0]["ability"]=="basic"
