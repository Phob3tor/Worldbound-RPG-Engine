"""Isolated real HTTP checks for mastery and optional pity, including profile migration."""
import os,time,httpx
from ud.db import Account,Session
url=os.environ["UD_TEST_URL"]
with httpx.Client(base_url=url,trust_env=False,timeout=60) as c:
    def f(path,method="GET",body=None):
        r=c.request(method,"/api"+path,json=body)
        assert r.is_success,(r.status_code,r.text)
        return r.json()
    def register(user,mode):
        a=f("/auth/register","POST",{"username":user,"password":"v16-test-password","game_mode":mode})
        c.headers["X-UD-Profile"]=a["id"]
        f("/settings","PATCH",{"comfy_mode":"mock"})
        return a
    def wait(fn,cond):
        for _ in range(160):
            v=fn()
            if cond(v):return v
            time.sleep(.25)
        raise AssertionError(str(v)[:500])
    p=register("v16-pity","progression")
    assert f("/pity")["enabled"]
    assert f("/pity","PATCH",{"enabled":False})["enabled"] is False
    assert f("/pity","PATCH",{"enabled":True})["enabled"] is True
    # Controlled database fixture on this disposable server sets 29 prior misses.
    with Session() as db:
        a=db.get(Account,p["id"]);a.settings={**a.settings,"pity_counts":{"standard":29}};db.commit()
    assert f("/pity")["rules"]["standard"]["until_guaranteed"]==1
    paid=f("/jobs","POST",{"token":"standard","count":1})["ids"][0]
    j=wait(lambda:f("/jobs"),lambda x:x["counts"].get("complete")==1)["jobs"][0]
    assert j["id"]==paid and j["payload"]["base"]["rank"]>=5
    assert f("/auth/me")["recruit_tokens"]["standard"]==9 and f("/pity")["rules"]["standard"]["misses"]==0
    assert c.post("/api/jobs/"+paid+"/retry",json={}).status_code==409
    f("/settings","PATCH",{"llm_model":"test-qwen.gguf"})
    assert f("/pity")["rules"]["standard"]["misses"]==0
    backup=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    f("/auth/logout","POST")
    register("v16-pity-restored","progression")
    r=c.post("/api/portable/import",files={"file":("profile.zip",backup,"application/zip")});assert r.is_success,r.text
    assert f("/auth/me")["recruit_tokens"]["standard"]==9 and f("/pity")["enabled"]
    assert f("/characters")["total"]==1
    f("/auth/logout","POST")
    a=register("v16-mastery","sandbox")
    assert not f("/pity")["enabled"]
    # Strong controlled sandbox fixture: action contributions and wins counted
    # from actual settlement, not manually edited stats or synthetic records.
    team=[]
    for i,cls in enumerate(("brawler","enforcer","marksman","infiltrator","mastermind")):
        x=f("/characters","POST",{"seed":1298+i,"overrides":{"rank":6,"archetype":cls}})
        f("/characters/"+x["id"],"PATCH",{"level":100})
        team.append(x["id"])
    initial=f("/mastery")
    assert all(x["mastery"]["wins"]==0 for x in initial["characters"])
    for i in range(6):
        b=f("/battles","POST",{"mode":"arena","members":team,"size":2,"rank":2,"level":10,"seed":i+1,"control":"auto"})
        e=f("/battles/"+b["id"]+"/move","POST",{"auto":True,"steps":1000})
        assert e["winner"]=="A"
        duplicate=f("/battles/"+b["id"]+"/move","POST",{"auto":True,"steps":1000});assert duplicate["status"]=="complete"
    m=f("/mastery")
    assert all(x["mastery"]["wins"]==6 for x in m["characters"]),m
    assert any(x["mastery"]["tier"]>=1 for x in m["characters"]),m
    assert f("/characters/"+team[0])["mastery"]["wins"]==6
    print("PASS actual HTTP: earned pity draws, protected retry, settings persistence, portable restore, real mastery progression + repeated settlement idempotence")
