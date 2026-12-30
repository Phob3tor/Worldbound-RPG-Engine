from ud.content import read,ATTRS,pack_context,abilities
from ud.campaign_elites import elite_mission,opponents,boss_setup,unlocks,portrait_prompt
from ud.rpg import foundation,finalize,local_bio,ability_available
from ud.combat import make_battle,simulate
from ud import bosses

def test_expanded_campaign_preserves_legacy_unlocks():
    chapters=read("campaign")
    assert len(chapters)==7
    legacy=[m["id"] for ch in chapters[:5] for m in ch["missions"]]
    assert len(legacy)==15 and legacy[-1]=="neon_3"
    assert all(not elite_mission(mid) for mid in legacy)
    expanded=[m["id"] for ch in chapters[5:] for m in ch["missions"]]
    assert len(expanded)==len(set(expanded))==8
    custom={"id":"own","missions":[{"id":"own1"},{"id":"own2"}]}
    assert not unlocks(chapters+[custom],legacy[:-1])["ivory_1"]
    u=unlocks(chapters+[custom],legacy)
    assert u["ivory_1"] and u["own1"] and not u["ivory_2"] and not u["own2"]
    assert unlocks(chapters+[custom],legacy+["own1"])["own2"]

def test_elite_catalog_identity_and_balance():
    team=[]
    for i,cl in enumerate(["bodyguard","medic","marksman","hacker","brawler"]):
        b=foundation(5000+i,"custom",{"rank":6,"archetype":cl});b["level"]=150;b["training"]={a:25 for a in ATTRS}
        team.append({"id":str(i),"name":cl,"state":finalize(b,local_bio(b))})
    # Endgame readiness now includes a legal, deliberate skill build rather
    # than assuming every random recruitment roll can automatically clear it.
    # These are regular trainable level-150 skills, not debug overrides.
    builds={
        "marksman":["precision_shot_arc","precision_shot_breaker","precision_shot_finisher","calculated_strike"],
        "medic":["emergency_treatment","reinforced_guard","recovery_lock_network","recovery_lock_purge"],
        "brawler":["bleeding_cut_attrition","close_quarters_arc","defense_fracture_network","close_quarters_finisher"],
        "hacker":["system_override_breaker","system_override_momentum","fault_line_attrition","blind_spot_purge"],
    }
    defs=abilities()
    for c in team:
        st=c["state"];plan=builds.get(st["archetype"])
        if plan:
            assert all(ability_available(st,defs[id]) for id in plan)
            st["loadout"]=plan
            for id in plan:st["abilities"][id]=1
    all_names=set()
    for ch in read("campaign")[5:]:
        for m in ch["missions"]:
            rows=opponents(m)
            assert rows==opponents(m) and len(rows)==m["size"]
            for i,r in enumerate(rows):
                assert r["name"] not in all_names;all_names.add(r["name"])
                assert r["name"]==m["encounter"][i]["name"]
                assert m["encounter"][i]["appearance"] in portrait_prompt(m,i,r)
            s=make_battle(team,rows,sum(ord(c)*97 for c in m["id"]),"campaign",m["difficulty"],max_rounds=m["round_limit"],boss_setup=boss_setup(m))
            simulate(s,1000)
            assert s["winner"]=="A",(m["id"],s["winner"],s["round"])
            if m.get("boss"):
                assert s["boss"]["defeated"] and s["boss"]["phase"]==3
                assert not s.get("boss_id")
                assert any(x["kind"]=="boss_mechanic" for x in s["log"])
                assert sum(x["kind"]=="boss_phase" for x in s["log"])==3

def test_custom_pack_cannot_enable_fixed_boss_rules():
    custom={"id":"own_pack","missions":[{"id":"ivory_1","name":"Overridden","rank":1,"level":1,"size":1,"reward":1,"encounter":[{}],"boss":{}}]}
    token=pack_context.set({"campaign":[custom]})
    try:
        assert elite_mission("ivory_1") is None
        new={"id":"own_chapter","missions":[{"id":"own_mission"}]}
        assert unlocks([custom,new],["ivory_1"])["own_mission"]
    finally:pack_context.reset(token)
