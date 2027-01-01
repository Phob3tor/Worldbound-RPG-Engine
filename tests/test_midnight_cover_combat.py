"""Actual module cover switch: only unlocked, context-compatible identity."""
import copy,json
from ud.module_registry import get_module
from ud.content import module_scope
from ud import agent_identity as identity,combat
from ud.rpg import foundation,finalize,local_bio,ability_available

def test_real_cover_switch_preserves_recruit_and_portrait():
    m=get_module("midnight-society");assert m and m["valid"],m.get("errors") if m else None
    with module_scope("midnight-society",m["data"]):
        def recruit(seed,cl):
            x=foundation(seed,"custom",{"rank":4,"archetype":cl});x["level"]=35;return finalize(x,local_bio(x))
        st=recruit(717,"master_of_disguise")
        for cid in ("event_guest","luxury_traveler"):identity.unlock(st,cid)
        identity.select_cover(st,"hotel_guest")
        skill=next(a for a in m["data"]["abilities"] if a.get("operation_effect",{}).get("switch_cover") and "master_of_disguise" in a["classes"])
        assert ability_available(st,skill)
        st["loadout"]=[skill["id"]];st["abilities"][skill["id"]]=1
        next_cover=next(c for c in identity.legal_covers(st) if c["id"]=="event_guest")
        st["private_art_history"]=[{"id":"test-cover-image","costume":{"preset":next_cover["preset"]},"created":1}]
        saved=copy.deepcopy(st)
        a=[{"id":"cover-agent","name":"Original character","state":st,"portrait":"original-image"}]
        b=[{"id":"other","name":"Other character","state":recruit(718,"marksman")}]
        s=combat.make_battle(a,b,13,control="both",operation_setup={"mission_type":"social"})
        u=combat.get(s,"A0");s["order"]=["A0","B0"];s["turn"]=0;u["ap"]=5
        u["resources"]["influence"]["current"]=u["resources"]["influence"]["max"]
        assert u["cover_id"]=="hotel_guest";combat.action(s,skill["id"],"A0")
        assert u["cover_id"]=="event_guest" and u["operation_cover_switches"]==1
        assert combat.public_state(s)["units"][0]["portrait"]=="test-cover-image"
        assert u["portrait"]=="original-image" and st==saved
        q=json.loads(json.dumps(s));assert q["units"][0]["cover_id"]=="event_guest"
        assert combat.public_state(q)["units"][0]["portrait"]=="test-cover-image"
