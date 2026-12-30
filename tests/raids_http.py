"""Real HTTP raid: resume across server restart, final loot once, portable progress."""
import os,json,sys
from pathlib import Path
import httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18061")
state_file=Path(os.environ["UD_DATA"])/"raid-http-checkpoint.json"
def ok(response):
    response.raise_for_status()
    return response.json()
def profile(c,register=False,name="raid-http"):
    user=ok(c.post("/api/auth/"+("register" if register else "login"),json={"username":name,"password":"testing-password"}))
    c.headers["X-UD-Profile"]=user["id"]
    return user
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    if sys.argv[1]=="begin":
        a=profile(c,True)
        ok(c.patch("/api/settings",json={"comfy_mode":"mock"}))
        ok(c.post("/api/examples"))
        roster=ok(c.get("/api/characters?sort=power&limit=5"))["characters"]
        members=[]
        for char in roster:
            cid=char["id"];members.append(cid)
            ok(c.patch("/api/characters/"+cid,json={"rank":6,"level":90}))
        cat=ok(c.get("/api/raids"))["raids"]
        assert len(cat)==4 and [len(r["stages"]) for r in cat]==[3,3,4,4]
        assert [r["unlocked"] for r in cat]==[True,False,False,False]
        base={"members":members,"mode":"raid","raid_id":cat[0]["id"],"seed":11429,"control":"auto"}
        assert c.post("/api/battles",json={**base,"raid_id":"relay_labyrinth"}).status_code==409
        assert c.post("/api/battles",json={**base,"control":"both"}).status_code==422
        assert c.post("/api/battles",json={**base,"opponents":[members[-1]]}).status_code==422
        b=ok(c.post("/api/battles",json=base))
        assert b["raid_stage"]==1 and b["raid_total"]==3 and b["status"]=="active"
        move="/api/battles/"+b["id"]+"/move"
        assert c.post(move,json={"ability":"wait"}).status_code==422
        b=ok(c.post(move,json={"auto":True,"steps":1000,"revision":0}))
        assert b["raid_stage"]==2 and b["status"]=="active" and b["revision"]==1 and b["rewards"] is None
        assert len(b["raid"]["stage_results"])==1
        assert ok(c.get("/api/auth/me"))["points"]==a["points"]
        assert ok(c.get("/api/gear"))["items"]==[]
        assert not ok(c.get("/api/raids"))["raids"][1]["unlocked"]
        state_file.write_text(json.dumps({"id":b["id"],"base":base,"points":a["points"],"modifier":b["raid"]["modifier"],"stage_results":b["raid"]["stage_results"]}))
        print("PASS first stage clears without payout, checkpoint saved at active stage 2")
    else:
        cp=json.loads(state_file.read_text())
        profile(c)
        b=ok(c.get("/api/battles/"+cp["id"]))
        assert b["raid_stage"]==2 and b["revision"]==1 and b["raid"]["modifier"]==cp["modifier"]
        assert b["raid"]["stage_results"]==cp["stage_results"] and b["status"]=="active"
        move="/api/battles/"+b["id"]+"/move"
        assert c.post(move,json={"auto":True,"steps":1000,"revision":0}).status_code==409
        b=ok(c.post(move,json={"auto":True,"steps":1000,"revision":1}))
        assert b["raid_stage"]==3 and b["revision"]==2 and b["status"]=="active" and b["boss"]["phase"]==1
        assert b["boss"]["id"]=="glass_warden" and b["rewards"] is None
        assert ok(c.get("/api/auth/me"))["points"]==cp["points"] and ok(c.get("/api/gear"))["items"]==[]
        b=ok(c.post(move,json={"auto":True,"steps":1000,"revision":2}))
        assert b["status"]=="complete" and b["winner"]=="A" and b["raid"]["cleared_stages"]==3
        assert [e["phase"] for e in b["log"] if e["kind"]=="boss_phase"]==[1,2,3]
        assert b["rewards"]["first_clear"] and b["rewards"]["raid_stages"]==3
        assert len(b["rewards"]["loot"])==3 and b["rewards"]["loot"][0]["set_id"]=="museum_relics"
        after=ok(c.get("/api/auth/me"))["points"];assert after-cp["points"]==120
        assert ok(c.post(move,json={"auto":True,"steps":1000}))["rewards"]==b["rewards"]
        assert ok(c.get("/api/auth/me"))["points"]==after
        assert len(ok(c.get("/api/gear"))["items"])==3
        assert ok(c.get("/api/raids"))["raids"][1]["unlocked"] and not ok(c.get("/api/raids"))["raids"][2]["unlocked"]
        sim=ok(c.post("/api/simulate",json={**cp["base"],"count":2}))
        assert sim["rewards"] is False and sum(sim["wins"].values())==2
        assert len(ok(c.get("/api/gear"))["items"])==3
        # A separate account cannot see the battle or progress until a user-owned portable export is imported.
        portable=c.post("/api/portable/export",json={"kind":"profile"});portable.raise_for_status()
        with httpx.Client(base_url=URL,timeout=60,trust_env=False) as other:
            profile(other,True,"raid-other")
            assert not ok(other.get("/api/raids"))["raids"][1]["unlocked"]
            assert other.get("/api/battles/"+b["id"]).status_code==404
            imported=other.post("/api/portable/import",files={"file":("raid-profile.zip",portable.content,"application/zip")});imported.raise_for_status()
            assert ok(other.get("/api/raids"))["raids"][1]["unlocked"]
            assert len(ok(other.get("/api/gear"))["items"])==3
        print("PASS raid HTTP after real restart: stage 2 progress/seed restored, final boss 3 phases, rewards once, whole-raid sim read-only, portable progress and exclusive gear remap")
