"""Effective combat telemetry is deterministic, exact and archive-safe."""
import copy,json
from ud import combat_metrics as metrics
from ud.arena import enemies,wave,_raid_battle
from ud.combat import make_battle,damage_raw,heal_raw,simulate,public_state
from ud.rpg import foundation,finalize,local_bio
from ud import raids


def char(seed,archetype,rank=6,level=90):
    b=foundation(seed,"custom",{"rank":rank,"archetype":archetype});b["level"]=level
    return {"id":f"fixture-{seed}","name":f"Fixture {seed}","state":finalize(b,local_bio(b)),"portrait":None}


def teams():
    return [char(75,"bodyguard"),char(77,"medic"),char(80,"marksman")],enemies(90,1,1,2)


def test_exact_shield_provider_credit_hp_overkill_and_overheal():
    left,right=teams();s=make_battle(left,right,123,synergy_enabled=False)
    target,medic,guard,enemy=s["units"][:4]
    target["passive_effects"]=[];target["shield"]=0;metrics.sync_shield(target)
    # Two real providers add layers; only effective (consumed) amounts count.
    target["shield"]=40;metrics.sync_shield(target,medic)
    target["shield"]+=30;metrics.sync_shield(target,guard)
    assert damage_raw(s,enemy,target,45,"melee")==0
    assert target["metrics"]["shield_absorbed"]==45
    assert enemy["metrics"]["shield_damage"]==45
    assert medic["metrics"]["shield_provided"]==40
    assert guard["metrics"]["shield_provided"]==5
    assert target["shield"]==25
    assert damage_raw(s,enemy,target,100,"melee")==75
    assert guard["metrics"]["shield_provided"]==30
    assert target["metrics"]["shield_absorbed"]==70
    assert target["shield_layers"]==[] and target["record"]["taken"]==75
    assert enemy["record"]["damage"]==75
    # Healing caps to missing HP, not the attempted amount.
    before=medic["record"]["healing"]
    heal_raw(s,medic,target,10000);heal_raw(s,medic,target,10000)
    assert medic["record"]["healing"]-before==75
    remaining=target["hp"]
    assert damage_raw(s,enemy,target,10000000,"melee")==remaining
    assert target["hp"]==0
    assert enemy["record"]["damage"]==75+remaining
    # Shield granted by encounter modifiers is not credited to a character.
    surviving=s["units"][2];surviving["shield"]=0;metrics.sync_shield(surviving)
    previous=surviving["metrics"]["shield_provided"]
    surviving["shield"]=13;metrics.sync_shield(surviving)
    damage_raw(s,enemy,surviving,13,"melee")
    assert surviving["metrics"]["shield_provided"]==previous


def test_simulate_step_by_step_and_json_reload_same_report():
    left,right=teams();base=make_battle(left,right,901,control="auto")
    instant=simulate(copy.deepcopy(base));step=copy.deepcopy(base)
    while step["status"]=="active":
        simulate(step,1);step=json.loads(json.dumps(step))
    one=public_state(instant)["combat_report"];two=public_state(step)["combat_report"]
    assert one==two
    assert one["complete_coverage"] and one["extended_available"]
    assert all("shield_layers" not in u and "metrics" not in u for u in public_state(step)["units"])
    # Exact conservation of damage to HP and to shields, across both sides.
    totals=one["summary"]["totals"]
    assert totals["A"]["damage"]==totals["B"]["taken"]
    assert totals["B"]["damage"]==totals["A"]["taken"]
    assert totals["A"]["shield_damage"]==totals["B"]["shield_absorbed"]
    assert totals["B"]["shield_damage"]==totals["A"]["shield_absorbed"]
    assert one["summary"]["mvp"]["A"]
    for unit in one["summary"]["units"]:
        v=unit["values"]
        assert unit["score"]==sum(v[k] for k in ("damage","healing","shield_provided","revive_hp","control_credit"))


def _survival():
    left,right=teams();s=make_battle(left,right,123,"survival","hard",control="auto")
    s.update({"reward_value":15,"mission":None,"background":"warehouse","background_media":None,"free_progress":False,"wave":1,"waves":3,"enemy_params":{"rank":1,"level":1,"size":2},"original_a":copy.deepcopy(left),"formations":{},"prior_records":{}})
    return s


def _complete(s):
    for _ in range(s["waves"]):
        simulate(s)
        nxt=wave(s)
        if nxt is s:break
        s=json.loads(json.dumps(nxt))
    return s


def _check_multistage(s):
    report=public_state(s)["combat_report"]
    assert report["stage_count"]==s["waves"] and report["complete_coverage"]
    assert len(report["stages"])==s["waves"]
    assert list(x["stage"] for x in report["stages"])==list(range(1,s["waves"]+1))
    assert report["total_rounds"]==sum(x["rounds"] for x in report["stages"])
    for side in ('A','B'):
        for k in ('damage','taken','healing','shield_absorbed','shield_provided','actions'):
            assert report["summary"]["totals"][side][k]==sum(st["totals"][side][k] for st in report["stages"])
    # Every opposing slot is scoped to its own wave, not falsely merged as B0.
    b=[u for u in report["summary"]["units"] if u["side"]=="B"]
    assert len(b)==sum(len([u for u in st["units"] if u["side"]=="B"]) for st in report["stages"])
    assert len({u["key"] for u in b})==len(b)
    a=[u for u in report["summary"]["units"] if u["side"]=="A"]
    assert len(a)==len(s["original_a"])


def test_survival_and_raid_report_totals_include_every_stage():
    survival=_complete(_survival());assert survival["winner"]=="A";_check_multistage(survival)
    route=raids.definitions()[0];left,_=teams()
    raid=_raid_battle(raids.selection(route,0,1249),left,{},"auto",{})
    raid=_complete(raid);assert raid["winner"]=="A";_check_multistage(raid)


def test_legacy_report_unknowns_and_missing_earlier_waves():
    s=_survival();s["wave"]=2
    for u in s["units"]:u.pop("metrics");u.pop("shield_layers")
    s.pop("report_version");s.pop("report_stages")
    simulate(s)
    report=public_state(s)["combat_report"]
    assert not report["complete_coverage"] and not report["extended_available"]
    assert report["summary"]["mvp"]=={"A":None,"B":None}
    for u in report["summary"]["units"]:
        assert u["values"]["shield_absorbed"] is None and u["score"] is None
        assert u["values"]["damage"]>=0
    # Resume a legacy wave into a new one: keep known current values, avoid
    # guessing old extended counters, but preserve telemetry for new stage.
    nxt=wave(s);assert nxt is not s
    simulate(nxt)
    report=public_state(nxt)["combat_report"]
    assert len(report["stages"])==2 and report["stages"][0]["stage"]==2 and report["stages"][1]["stage"]==3
    assert all(u["values"]["shield_absorbed"] is None for u in report["stages"][0]["units"])
    assert all(u["values"]["shield_absorbed"] is not None for u in report["stages"][1]["units"])
    assert report["summary"]["mvp"]=={"A":None,"B":None}


def test_real_shield_and_revive_action_and_denied_turn_accounting():
    from ud.combat import action,start_turn
    left,right=teams()
    left[0]["state"]["loadout"]=["reinforced_guard","reinforced_guard_recovery"]
    s=make_battle(left,right,182,synergy_enabled=False)
    guard,target=s["units"][:2]
    # Put target one point below shield cap before the actual skill. Set up
    # deterministic active actor; action() resolves the real content definition.
    target["shield"]=target["max_hp"]-1;metrics.sync_shield(target)
    old=guard["metrics"]["shield_granted"]
    s["order"]=[guard["id"],target["id"],*([u["id"] for u in s["units"][2:]])];s["turn"]=0;guard["ap"]=5
    action(s,"reinforced_guard",target["id"])
    assert target["shield"]==target["max_hp"]
    assert guard["metrics"]["shield_granted"]==old+1
    shield_event=next(e for e in s["log"] if e["kind"]=="shield")
    assert shield_event["amount"]==1
    damage_raw(s,s["units"][-1],target,target["shield"],"melee")
    assert guard["metrics"]["shield_provided"]==1
    # The recovery skill cleanses the actual debuff and revives the ally.
    target["hp"]=0;target["effects"]=[{"id":"stunned","source":s["units"][-1]["id"],"stacks":1,"turns":2}]
    guard["ap"]=5;s["turn"]=0;guard["cooldowns"]={}
    action(s,"reinforced_guard_recovery",target["id"])
    assert guard["metrics"]["revives"]==1 and guard["metrics"]["revive_hp"]==target["hp"]>0
    assert guard["metrics"]["cleanses"]==1
    enemy=s["units"][-1];enemy["effects"]=[{"id":"stunned","source":guard["id"],"stacks":1,"turns":2}]
    s["order"]=[enemy["id"],guard["id"]];s["turn"]=0
    start_turn(s)
    assert guard["metrics"]["turns_denied"]==1
    assert guard["metrics"]["control_credit"]==round(enemy["max_hp"]*.1)
