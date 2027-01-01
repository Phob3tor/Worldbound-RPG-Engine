"""Generic compendium evidence, actual Wild Dominion API, stable portability."""
import copy
import pytest
from ud import compendium
from ud.content import module_scope

def test_record_validation_and_stable_merge():
    origin="specimen:"+("a"*32);record={"version":1,"specimens":{origin:{"variant_id":"beagle","rank":2,"level":4,"abilities":["a","a"]}}}
    clean=compendium.validate_record(record);assert clean["specimens"][origin]["abilities"]==["a"]
    improved=copy.deepcopy(clean);improved["specimens"][origin].update(rank=5,level=9,abilities=["b"])
    both=compendium.merge(clean,improved);assert len(both["specimens"])==1
    assert both["specimens"][origin]=={"variant_id":"beagle","rank":5,"level":9,"abilities":["a","b"]}
    conflict=copy.deepcopy(improved);conflict["specimens"][origin]["variant_id"]="wolf"
    assert compendium.merge(both,conflict)==both
    for bad in [{"version":1,"specimens":{"invalid":record["specimens"][origin]}},{"version":2,"specimens":{}}]:
        with pytest.raises(ValueError):compendium.validate_record(bad)
    with module_scope("underworld-dynasty"):assert not compendium.enabled() and not compendium.milestone_definitions()

def test_wild_compendium_discovery_history_achievement_and_portable():
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.auth import attempts
    from ud.module_registry import get_module
    m=get_module("wild-dominion")
    assert m and m["valid"],m.get("errors") if m else "Wild module missing"
    attempts.clear()
    def ok(r):assert r.is_success,r.text[:1000];return r.json()
    with TestClient(app) as c:
        def register(name,module="wild-dominion"):
            a=ok(c.post("/api/auth/register",json={"username":name,"password":"test-compendium-password","module_id":module,"game_mode":"sandbox"}));c.headers["X-UD-Profile"]=a["id"];return a
        register("wild-compendium-source")
        catalog=ok(c.get("/api/content"));rows=[(g,v) for g,p in catalog["species"].items() for v in p["subtypes"]]
        assert len(rows)>=250
        g,v=next((g,v) for g,v in rows if v["name"].casefold()=="beagle");tid=v["taxon_id"]
        cls=catalog["compatibility_matrix"][g]["subtypes"][v["id"]][0]
        def create(name,seed,g,v,rank=2):
            cl=catalog["compatibility_matrix"][g]["subtypes"][v["id"]][0]
            return ok(c.post("/api/characters",json={"seed":seed,"overrides":{"faction_id":g,"subtype":v["id"],"archetype":cl,"rank":rank},"identity":{"first_name":name,"last_name":"","alias":"","personality":"Curious","biography":"A fictional individual.","motivation":"Explore and survive.","specialization_tags":[]}}))
        one=create("Moss",1811,g,v);two=create("Flint",1812,g,v)
        assert one["name"]=="Moss" and one["taxon_id"]==tid and one["subtype"]==v["id"]
        assert compendium.valid_origin(one["state"]["compendium_origin"])
        assert one["state"]["compendium_origin"]!=two["state"]["compendium_origin"]
        known=set(one["state"]["abilities"])
        p=ok(c.get("/api/compendium",params={"taxon":tid,"q":"Beagle"}))
        assert p["total"]==1 and p["items"][0]["recruited"]==2
        variant=next(x for x in p["items"][0]["variants"] if x["id"]==v["id"])
        assert variant["owned"]==2 and variant["discovered"] and cls in {x["id"] for x in variant["classes"]}
        assert known-{"basic","wait"}<={x["id"] for x in variant["known_abilities"]}
        assert p["completion"]["taxa"]["discovered"]==1 and p["completion"]["variants"]["discovered"]==1
        assert ok(c.get("/api/compendium",params={"status":"undiscovered"}))["total"]>0
        assert c.get("/api/compendium",params={"anatomy":"nonexistent"}).status_code==422
        new=ok(c.patch("/api/characters/"+one["id"],json={"rank":3,"level":5}));assert new["rank"]==3 and new["level"]==5
        ok(c.post("/api/characters/"+one["id"]+"/remove",json={"confirm":True}));ok(c.post("/api/characters/"+one["id"]+"/purge",json={"confirm":True}))
        p=ok(c.get("/api/compendium",params={"taxon":tid,"q":"Beagle"}));variant=p["items"][0]["variants"][0]
        assert variant["recruited"]==2 and variant["owned"]==1 and variant["highest_rank"]==3 and variant["highest_level"]==5
        seen={tid}
        for g,v in rows:
            if v["taxon_id"] in seen:continue
            seen.add(v["taxon_id"]);create("Sample"+str(len(seen)),1900+len(seen),g,v)
            if len(seen)==5:break
        assert len(seen)==5
        p=ok(c.get("/api/compendium"));assert p["completion"]["taxa"]["discovered"]==5
        milestone=next(x for x in p["milestones"] if x["id"]=="compendium_first_tracks")
        assert milestone["claimable"];ok(c.post("/api/contracts/achievements/"+milestone["id"]+"/claim"));assert c.post("/api/contracts/achievements/"+milestone["id"]+"/claim").status_code==409
        profile=c.post("/api/portable/export",json={"kind":"profile"});assert profile.is_success,profile.text[:800]
        single=c.post("/api/portable/export",json={"kind":"characters","ids":[two["id"]]});assert single.is_success
        register("wild-compendium-receiver")
        assert ok(c.get("/api/compendium"))["completion"]["taxa"]["discovered"]==0
        ok(c.post("/api/portable/import",files={"file":("animal.zip",single.content,"application/zip")}))
        assert ok(c.get("/api/compendium",params={"taxon":tid}))["items"][0]["recruited"]==1
        ok(c.post("/api/portable/import",files={"file":("profile.zip",profile.content,"application/zip")}))
        q=ok(c.get("/api/compendium",params={"taxon":tid,"q":"Beagle"}));assert q["items"][0]["recruited"]==2 and q["items"][0]["highest_level"]==5
        assert q["completion"]["taxa"]["discovered"]==5
        assert next(x for x in q["milestones"] if x["id"]=="compendium_first_tracks")["claimed"]
        register("legacy-compendium-disabled","underworld-dynasty")
        assert ok(c.get("/api/compendium"))["enabled"] is False
