"""Persistent opt-in RPG progress; no biological simulation or real-world data."""
import copy
from fastapi.testclient import TestClient
from ud.main import app
from ud.content import module_scope
from ud.auth import attempts
from ud.db import Session,Account,Character,Entry
from ud.rpg import foundation,finalize,local_bio,stats
from ud import development as D
from ud.relationships import resolve_relationships,record_battle,relations_for
from ud.module_registry import get_module
import pytest

def req(c,method,path,**kwargs):
    r=c.request(method,"/api/"+path,**kwargs)
    assert r.is_success,(method,path,r.status_code,r.text[:1000])
    return r
def register(c,name,module="microcosmos"):
    attempts.clear()
    a=req(c,"POST","auth/register",json={"username":name,"password":"development-test-password","module_id":module,"game_mode":"sandbox"}).json()
    c.headers["X-UD-Profile"]=a["id"]
    return a
def make(c,seed):
    char=req(c,"POST","characters",json={"seed":seed,"overrides":{"rank":4}}).json()
    return req(c,"PATCH","characters/"+char["id"],json={"level":30}).json()
def test_evolution_paths_and_immutable_limits():
    with module_scope("microcosmos"):
        b=foundation(854,"custom",{"rank":4});b.update(level=30)
        b=finalize(b,local_bio(b));before=stats(b)
        paths=D._paths(b);assert paths and len(D.cfg()["evolution"]["paths"])==7
        first=paths[0];node=first["nodes"][0];last=first["nodes"][-1]
        with pytest.raises(ValueError):D.unlock_state(b,last["id"])
        D.unlock_state(b,node["id"]);after=stats(b)
        assert any(after[k]>before[k] for k in D.STATS)
        with pytest.raises(ValueError):D.unlock_state(b,node["id"])
        for n in first["nodes"][1:]:D.unlock_state(b,n["id"])
        assert max(D.bonuses(b).values())<=D.MAX_BONUS
        D.validate_state(b)
        tamper=copy.deepcopy(b);tamper["evolution"]["nodes"]=["fake"]
        with pytest.raises(ValueError):D.validate_state(tamper)
        tamper=copy.deepcopy(b);tamper["level"]=1
        D.reconcile(tamper);assert "evolution" not in tamper
    with module_scope("underworld-dynasty"):
        assert not D.enabled()
        with pytest.raises(ValueError):D.validate_state(b)
def test_development_api_colony_roundtrip_and_account_isolation():
    with TestClient(app) as c,TestClient(app) as other,TestClient(app) as legacy:
        account=register(c,"micro-development-a")
        register(other,"micro-development-b")
        register(legacy,"micro-development-old","underworld-dynasty")
        assert req(legacy,"GET","development").json()=={"enabled":False}
        assert req(c,"GET","content").json()["sexless"] is True
        chars=[make(c,i+90) for i in range(3)];ids=[x["id"] for x in chars]
        char=chars[0];assert char["gender"]=="unspecified"
        with Session() as db:
            row=db.get(Account,account["id"]);row.training=100;row.settings={**row.settings,"sandbox_free":False};db.commit()
        path=req(c,"GET",f"characters/{ids[0]}/evolution").json()["paths"][0]
        node=path["nodes"][0]
        before=req(c,"GET","auth/me").json()["training"]
        res=req(c,"POST",f"characters/{ids[0]}/evolution",json={"node_id":node["id"]}).json()
        assert res["nodes"]==[node["id"]] and res["training"]==before-node["cost"]
        assert c.post(f"/api/characters/{ids[0]}/evolution",json={"node_id":node["id"]}).status_code==409
        assert other.get(f"/api/characters/{ids[0]}/evolution").status_code==404
        spec=req(c,"GET","colonies").json()["specializations"][0]["id"]
        payload={"name":"Test collective","members":ids[:2],"specialization":spec}
        v=req(c,"POST","colonies",json=payload).json()["colonies"][0];col=v["id"]
        assert other.patch("/api/colonies/"+col,json={"name":"Wrong"}).status_code==404
        assert c.post("/api/colonies",json={**payload,"members":ids[1:]}).status_code==409
        assert c.post("/api/colonies",json={**payload,"members":[ids[0],make(other,201)["id"]]}).status_code==422
        first=req(c,"POST",f"colonies/{col}/collect",json={}).json()["colonies"][0]
        assert first["resources"]>0 and not first["can_collect"]
        assert c.post(f"/api/colonies/{col}/collect",json={}).status_code==409
        # Public battle settlement hook receives only validated completing battle snapshots.
        with module_scope("microcosmos"),Session() as db:
            a=db.get(Account,account["id"])
            snapshot={"mode":"campaign","status":"complete","winner":"A","round":4,"original_a":[{"id":x} for x in ids[:2]]}
            for i in range(15):record_battle(db,a,snapshot,f"test-complete-{i}");db.commit()
            record_battle(db,a,snapshot,"test-complete-14");db.commit()
            pairs=relations_for(db,a.id,ids[:2]);assert pairs[0]["together"]==15 and pairs[0]["colony_bonus"]
            col_entry=db.get(Entry,col);assert col_entry.data["stats"]["battles"]==15
            units=[{"id":f"A{i}","character":x,"name":str(i),**{k:db.get(Character,x).state[k] for k in ("archetype","faction_id")}} for i,x in enumerate(ids[:2])]
            r=resolve_relationships(units,pairs)
            assert all(max(m.values(),default=0)<=.06 for m in r["modifiers"].values())
        v=req(c,"POST",f"colonies/{col}/upgrade",json={}).json()["colonies"][0];assert v["level"]==2
        research=req(c,"GET","development").json()["colonies"]["research"][0]["id"]
        if v["resources"]>=15:
            v=req(c,"POST",f"colonies/{col}/research",json={"research_id":research}).json()["colonies"][0];assert research in v["research"]
        arc=req(c,"POST","portable/export",json={"kind":"profile"}).content
        with TestClient(app) as dst:
            register(dst,"micro-development-restore")
            imported=req(dst,"POST","portable/import",files={"file":("profile.zip",arc,"application/zip")}).json()
            assert imported["characters"]==3
            cv=req(dst,"GET","colonies").json()["colonies"][0]
            assert cv["name"]==v["name"] and cv["level"]==v["level"] and cv["resources"]==v["resources"] and cv["research"]==v["research"]
            assert not set(cv["members"])&set(ids)
            roster=req(dst,"GET","characters").json()["characters"]
            restored=next(x for x in roster if x["name"]==char["name"])
            ev=req(dst,"GET",f"characters/{restored['id']}/evolution").json()
            assert ev["nodes"]==[node["id"]]
        req(c,"DELETE","colonies/"+col)
        assert req(c,"GET","colonies").json()["colonies"]==[]
def test_development_validator_rejects_bad_graph_and_caps():
    data=copy.deepcopy(get_module("microcosmos")["data"])
    first=data["development"]["evolution"]["paths"][0]["nodes"][0]
    first["requires"]=[first["id"]]
    with pytest.raises(ValueError):D.validate(data)
    first["requires"]=[];first["bonuses"]={"hp":999}
    with pytest.raises(ValueError):D.validate(data)

def test_symbiosis_participation_is_mutual_and_capped():
    with module_scope("microcosmos"):
        units=[{"id":"A0","character":"a","name":"Lumen","faction_id":"microalgae","archetype":"phototroph"},
               {"id":"A1","character":"b","name":"Mosaic","faction_id":"colonial_organisms","archetype":"symbiont"}]
        rule=D.symbiosis_rule(*units);assert rule
        def snapshot(n):return resolve_relationships(units,[{"members":["a","b"],"affinity":n,"together":n}])
        assert snapshot(0)["modifiers"]=={"A0":{},"A1":{}}
        low=snapshot(3)["modifiers"];high=snapshot(15)["modifiers"]
        assert low["A0"]==low["A1"] and high["A0"]==high["A1"]
        assert 0<low["A0"]["attack"]<high["A0"]["attack"]<=.04
        assert resolve_relationships(units[:1],[{"members":["a","b"],"affinity":100,"together":15}])["modifiers"]=={"A0":{}}

def test_hp_symbiosis_is_applied_to_actual_max_hp():
    from ud.combat import make_battle
    with module_scope("microcosmos"):
        a=foundation(918,"custom",{"rank":4,"faction_id":"immune_cells"})
        b=foundation(919,"custom",{"rank":4,"faction_id":"amoeboids"})
        a=finalize(a,local_bio(a));b=finalize(b,local_bio(b))
        team=[{"id":"a","name":"A","state":a},{"id":"b","name":"B","state":b}]
        enemy=[{"id":"c","name":"C","state":copy.deepcopy(a)}]
        plain=make_battle(team,enemy,42)
        linked=make_battle(team,enemy,42,relationship_pairs=[{"members":["a","b"],"together":15,"affinity":75}])
        assert all(linked["units"][i]["max_hp"]>plain["units"][i]["max_hp"] for i in (0,1))
        assert linked["units"][2]["max_hp"]==plain["units"][2]["max_hp"]
