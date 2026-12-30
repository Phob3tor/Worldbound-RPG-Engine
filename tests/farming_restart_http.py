"""Actual Uvicorn restart during a campaign farm, with isolated SQLite + mock."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import httpx

ROOT=Path(__file__).resolve().parents[1]
GAME="http://127.0.0.1:18089"
MOCK="http://127.0.0.1:18189"
data=Path(tempfile.mkdtemp(prefix="ud-farm-restart-"))
env={**os.environ,"PYTHONPATH":str(ROOT/"backend"),"UD_DATA":str(data),"UD_MOCK_URL":MOCK}
processes=[];logs=[]
def start(module,port,name,health):
    log=(data/name).open("ab");logs.append(log)
    p=subprocess.Popen([sys.executable,"-m","uvicorn",module,"--host","127.0.0.1","--port",str(port)],
                        cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT);processes.append(p)
    with httpx.Client(trust_env=False,timeout=2) as c:
        for _ in range(120):
            try:
                if c.get(health).is_success:return p
            except httpx.HTTPError:pass
            if p.poll() is not None:break
            time.sleep(.25)
    raise RuntimeError(f"Service failed, see {data/name}")

def wait_for(fn,predicate,timeout=90):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        result=fn()
        if predicate(result):return result
        time.sleep(.12)
    raise RuntimeError(f"Timeout: {str(result)[:800]}")

try:
    start("ud.mock:app",18189,"mock.log",MOCK+"/system_stats")
    game=start("ud.main:app",18089,"game.log",GAME+"/api/health")
    with httpx.Client(base_url=GAME,trust_env=False,timeout=30) as c:
        def api(path,method="GET",body=None):
            return c.request(method,"/api"+path,json=body).raise_for_status().json()
        a=api("/auth/register","POST",{"username":"farm-restart","password":"restart-pass-123","game_mode":"sandbox"})
        c.headers["X-UD-Profile"]=a["id"]
        api("/settings","PATCH",{"comfy_mode":"mock"})
        members=[]
        for i,cl in enumerate(("brawler","marksman","hacker")):
            row=api("/characters","POST",{"seed":400+i,"overrides":{"rank":6,"archetype":cl}})
            api("/characters/"+row["id"],"PATCH",{"level":100})
            members.append(row["id"])
        first=api("/battles","POST",{"members":members,"mode":"campaign","mission":"roses_1","control":"auto"})
        cleared=api("/battles/"+first["id"]+"/move","POST",{"auto":True,"steps":1000})
        assert cleared["status"]=="complete" and cleared["winner"]=="A"
        before=api("/auth/me");gear=api("/gear")["total"]
        farm=api("/farming","POST",{"mission":"roses_1","members":members,"count":12})
        partial=wait_for(lambda:api("/farming/"+farm["id"]),lambda d:1<=d["completed"]<12)
        # Abrupt termination reproduces a container/process loss. SQLite WAL
        # must contain either the entire latest settlement or none of it.
        game.kill();game.wait(timeout=15)
        with sqlite3.connect(data/"underworld.sqlite3") as db:
            persisted=json.loads(db.execute("SELECT data FROM entries WHERE id=?",(farm["id"],)).fetchone()[0])
            assert partial["completed"]<=persisted["completed"]<12
            assert len(persisted["history"])==persisted["completed"]
        game=start("ud.main:app",18089,"game.log",GAME+"/api/health")
        recovered=wait_for(lambda:api("/farming/"+farm["id"]),lambda d:d["status"]=="complete")
        assert recovered["completed"]==12 and recovered["rewards"]["wins"]==12
        assert recovered["history"][:persisted["completed"]]==persisted["history"]
        assert len({r["battle_id"] for r in recovered["history"]})==12
        after=api("/auth/me")
        assert after["points"]==before["points"]+recovered["rewards"]["promotion"]
        assert after["training"]==before["training"]+recovered["rewards"]["training"]
        assert api("/gear")["total"]==gear+12
        for index,record in enumerate(recovered["history"],1):
            battle=api("/battles/"+record["battle_id"])
            assert battle["farm_id"]==farm["id"] and battle["farm_iteration"]==index
            assert battle["status"]=="complete" and battle["rewards"]["promotion"]==record["promotion"]
        time.sleep(.5)
        assert api("/farming/"+farm["id"])==recovered
        assert api("/gear")["total"]==gear+12
        print(f"PASS actual server crash/restart: {persisted['completed']}/12 committed before crash, resumed to 12/12; exactly-once history, loot, points and XP.")
except Exception:
    print("Failure logs:",data)
    for name in ("game.log","mock.log"):
        p=data/name
        if p.exists():print(name, "\n".join(p.read_text().splitlines()[-25:]))
    raise
finally:
    for p in processes:
        if p.poll() is None:
            p.terminate()
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:p.kill();p.wait()
    for log in logs:log.close()
