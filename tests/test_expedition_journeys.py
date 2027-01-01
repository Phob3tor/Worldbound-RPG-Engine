"""Finite choices, safe fallback, symbolic puzzles, resources and replay."""
import copy,json,random
from pathlib import Path
import pytest
from ud import expedition_journeys as j

@pytest.fixture(scope="module")
def cfg():
    return json.loads(Path("modules/great_expedition/content/expedition_journeys.json").read_text())
def party(*classes):
    return [{"id":f"char{i}","name":f"Member {i}","class":cl,"rank":3,"level":30,"traits":["great_trait_born_explorer"] if i==0 else [],"species":"humans","gear":2} for i,cl in enumerate(classes or ("archaeologist","linguist","quartermaster"))]
def begin(c,r=None,seed=77,team=None,prep=None,vehicle=None):
    r=r or c["regions"][0];team=team or party()
    if prep is None:prep=j.recommendation(c,r,team,vehicle)
    return j.initial(c,r,team,j.supplies(c,prep,j.capacity(c,team,vehicle)),seed,vehicle)
def assert_bounds(s):
    assert 0<=s["fatigue"]<=12 and 0<=s["insight"]<=len(s["stages"])*3 and 0<=s["progress"]<=len(s["stages"])*4
    assert 0<=s["stage"]<=len(s["stages"]) and s["revision"]==s["stage"] and len(s["history"])==s["stage"]
    assert sum(s["supplies"].values())<=s["capacity"] and all(0<=v<=s["resource_max"][k] for k,v in s["supplies"].items())
def test_unique_and_complete_catalog(cfg):
    assert len(cfg["regions"])==12 and len(cfg["stages"])==9 and len(cfg["events"])>=100
    assert len({x["id"] for x in cfg["events"]})==len(cfg["events"])
    assert len({x["description"] for x in cfg["events"]})==len(cfg["events"])
    for reg in cfg["regions"]:
        for stage in cfg["stages"]:
            assert any(e["stage"]==stage["id"] and (not e["regions"] or reg["id"] in e["regions"]) for e in cfg["events"])
    assert all(sum(x.get("safe",False) for x in e["choices"])==1 for e in cfg["events"])
def test_empty_resources_always_advance(cfg):
    s=begin(cfg,prep={})
    for i in range(9):
        safe=next(x for x in j.available(s) if x.get("safe"));j.resolve(s,safe["id"]);assert_bounds(s)
    assert s["status"]=="failed" and s["stage"]==9 and not s["reward"]
    with pytest.raises(ValueError):j.resolve(s,"careful")
def test_bad_preparation_rejected(cfg):
    with pytest.raises(ValueError):j.supplies(cfg,{"water":-1},30)
    with pytest.raises(ValueError):j.supplies(cfg,{"fake":1},30)
    with pytest.raises(ValueError):j.supplies(cfg,{r["id"]:10 for r in cfg["resources"]},28)
def test_class_and_trait_influence(cfg):
    a=begin(cfg,team=party("teacher"));b=begin(cfg,team=party("quartermaster","expedition_leader"))
    event=j.event(a);assert event==j.event(b)
    specialist=next(x for x in event["choices"] if x["id"]=="specialist")
    assert not j.legal(a,specialist) and j.legal(b,specialist)
    normal=next(x for x in event["choices"] if x["id"]=="document")
    assert j.chance(b,normal)>=j.chance(a,normal)
def test_vehicle_capacity_and_compatibility(cfg):
    team=party("mechanic","navigator");r=cfg["regions"][0]
    v={"id":"v1","name":"Fictional Automobile","type":"expedition_automobile","capacity":8,"efficiency":2,"reliability":90,"compatible":True}
    assert j.capacity(cfg,team,v)==j.capacity(cfg,team)+8
    s=begin(cfg,team=team,vehicle=v);j.resolve(s,"careful")
    a=next(x for x in j.available(s) if x["id"]=="document");assert j.bonus(s,a)>0
    before=copy.deepcopy(s["supplies"]);j.resolve(s,a["id"]);assert sum(before.values())-sum(s["supplies"].values())<=sum(a["cost"].values())
def test_symbolic_puzzle_correct_wrong_and_no_leak(cfg):
    s=begin(cfg)
    for i in range(4):j.resolve(s,"careful")
    e=j.event(s);assert e["puzzle"];assert len([a for a in e["choices"] if a.get("answer")])==1
    t=json.loads(json.dumps(s));good=next(a["id"] for a in e["choices"] if a.get("answer"));bad=next(a["id"] for a in e["choices"] if "answer" in a and not a["answer"])
    j.resolve(s,good);j.resolve(t,bad);assert s["progress"]>t["progress"] and s["discoveries"][-1]["kind"]=="inscription_deciphered"
    class E:pass
    row=E();row.id="probe";row.data=begin(cfg)
    for i in range(4):j.resolve(row.data,"careful")
    v=j.view(row);assert "seed" not in v and "itinerary" not in v and all("answer" not in x and "success" not in x for x in v["event"]["choices"])
def test_actual_deterministic_replay(cfg):
    s=begin(cfg);t=json.loads(json.dumps(s))
    for i in range(9):j.auto_step(s);assert_bounds(s)
    for h in s["history"]:j.resolve(t,h["choice"])
    assert s==t and s["status"] in ("complete","failed")
def test_no_illegal_choice_changes_state(cfg):
    s=begin(cfg,prep={});before=copy.deepcopy(s)
    with pytest.raises(ValueError):j.resolve(s,"specialist")
    assert before==s

def test_prune_preserves_first_completion_active_latest(monkeypatch):
    from types import SimpleNamespace
    class DB:
        def __init__(self):self.deleted=[];self.committed=False
        def delete(self,r):self.deleted.append(r.id)
        def commit(self):self.committed=True
    entries=[SimpleNamespace(id=f"recent{i}",data={"status":"complete","region":"egypt"}) for i in range(120)]
    entries.extend([SimpleNamespace(id="oldest",data={"status":"complete","region":"egypt"}),SimpleNamespace(id="first_andes",data={"status":"complete","region":"andes"}),SimpleNamespace(id="active",data={"status":"active","region":"egypt"})])
    monkeypatch.setattr(j,"require_enabled",lambda:None)
    monkeypatch.setattr(j,"rows",lambda db,a:entries)
    db=DB();result=j.prune_history(db,object())
    assert result=={"removed":20,"retained":102}
    assert db.committed and not ({"active","oldest","first_andes","recent99"}&set(db.deleted))
