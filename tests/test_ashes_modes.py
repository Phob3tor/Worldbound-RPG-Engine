"""Actual Ashes rotating encounters, nemeses and settlement crises."""
import uuid
from fastapi.testclient import TestClient
from ud.main import app
from ud.auth import attempts

def test_ashes_rotating_and_rival_modes():
    attempts.clear()
    with TestClient(app) as c:
        def req(method,path,**kwargs):
            r=c.request(method,"/api/"+path,**kwargs)
            assert r.is_success,(method,path,r.text[:900])
            return r.json()
        def get(path):return req("GET",path)
        def post(path,b):return req("POST",path,json=b)
        a=post("auth/register",{"username":"ashes-modes-"+uuid.uuid4().hex[:8],"password":"ash-modes-test-pass","game_mode":"sandbox","module_id":"ashes-of-humanity"})
        c.headers["X-UD-Profile"]=a["id"]
        catalog=get("content")
        def recruit(seed,rank=6,faction=None,cls=None):
            options={"rank":rank}
            if faction:options["faction_id"]=faction
            if cls:options["archetype"]=cls
            x=post("characters",{"seed":seed,"overrides":options})
            req("PATCH","characters/"+x["id"],json={"level":x["max_level"]})
            return x["id"]
        team=[recruit(903+i) for i in range(5)]
        def finish(b):
            assert b.get("scene_condition",{}).get("environment_version")==1,b
            for _ in range(10):
                b=post("battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
                if b["status"]=="complete":
                    assert b["winner"] in ("A","B","draw")
                    return b
            raise AssertionError("Battle did not terminate")
        daily,weekly=get("challenges")["groups"]
        for x in daily["challenges"]:
            pre=get("battle-environment?mode=daily_boss&challenge_id="+x["id"])
            finish(post("battles",{"mode":"daily_boss","members":team,"control":"auto","challenge_id":x["id"]}))
        # Weekly challenge restrictions are authored and may rotate. Build an
        # eligible squad using the published max rank and featured lineage.
        for i,x in enumerate(weekly["challenges"]):
            r=x["restriction"];rank=r.get("max_rank",6);faction=r.get("faction_id")
            ids=[]
            for j in range(5):
                f=faction if faction and (r.get("only_faction") or j<r.get("min_faction",5)) else None
                if r.get("min_distinct_factions"):f=list(catalog["species"])[j%len(catalog["species"])]
                required=r.get("required_classes",[])
                cls=required[j] if j<len(required) else None
                if f is None:
                    f=next(k for k,v in catalog["species"].items() if cls is None or cls in v["allowed_classes"])
                allowed=[v for v in catalog["species"][f]["allowed_classes"] if v not in r.get("excluded_classes",[])]
                cls=cls or allowed[j%len(allowed)]
                ids.append(recruit(1100+i*10+j,rank,f,cls))
            finish(post("battles",{"mode":"weekly_challenge","members":ids,"control":"auto","challenge_id":x["id"]}))
        for x in get("bounties")["bounties"][:1]:
            finish(post("battles",{"mode":"bounty","members":team,"control":"auto","bounty_id":x["id"]}))
        rival=post("nemeses",{})
        b=post("nemeses/"+rival["id"]+"/challenge",{"members":team,"control":"auto"})
        finish(b)
        crises=get("crises");assert crises["enabled"] and len(crises["templates"])==10
        run=post("crises",{"template":crises["templates"][0]["id"]})
        for i in range(len(run["stages"])):
            result=finish(post("crises/"+run["id"]+"/challenge",{"members":team,"control":"auto"}))
            current=next(x for x in get("crises")["runs"] if x["id"]==run["id"])
            if result["winner"]!="A":break
            assert current["stage_index"]==i+1
        assert get("nemeses")["enabled"]
