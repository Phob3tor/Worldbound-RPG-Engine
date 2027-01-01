"""Actual HTTP API + separate Comfy mock. No fake sample injection."""
import os,time
import httpx
BASE=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=BASE,timeout=90,trust_env=False)

def call(method,path,body=None):
    r=c.request(method,"/api/"+path,json=body)
    assert r.is_success,(method,path,r.status_code,r.text[:2000])
    return r.json()

def get(path):return call("GET",path)
def post(path,body):return call("POST",path,body)
def timing(ns):return get("generation/timing?namespace="+ns)

def wait(ns,ok,timeout=180):
    stop=time.monotonic()+timeout
    seen=[]
    while time.monotonic()<stop:
        v=timing(ns);seen.append(v)
        if ok(v):return v,seen
        time.sleep(.25)
    raise AssertionError(str(seen[-1])[:4000])

me=post("auth/register",{"username":"timing-http","password":"timing-http-test","game_mode":"sandbox","module_id":"underworld-dynasty"})
c.headers["X-UD-Profile"]=me["id"]
call("PATCH","settings",{"comfy_mode":"mock"})
assert timing("all")["total"]==0
post("jobs",{"count":5,"seed":44,"token":"standard"})
v,seen=wait("recruit",lambda r:r["complete"]==5 and r["text_completed"]==5)
assert v["produced_images"]==5 and v["sample_count"]>=3 and v["percent"]==100
assert any(r["estimating"] and r["remaining"] and r["estimated_remaining_seconds"] is None for r in seen),seen[0]
assert any(r["remaining"] and not r["estimating"] and r["estimated_remaining_seconds"] is not None for r in seen),seen[-1]
assert {k["category"] for k in v["categories"]}=={"character_portrait","biography"}

# Category/size-isolated background timings, not borrowed recruitment data.
assets=get("mission-backgrounds")["items"]
keys=[i["key"] for i in assets if i["category"]=="class" and i["status"]=="missing"][:5]
assert len(keys)==5
base={"keys":keys,"width":512,"icon_size":128}
assert post("art-direction/estimate",{"namespace":"background",**base})["estimated_seconds"] is None
assert post("mission-backgrounds/queue",base)["added"]==5
v,seen=wait("background",lambda r:r["complete"]==5 and r["produced_images"]==5)
assert v["sample_count"]>=3 and v["history"]
same=post("art-direction/estimate",{"namespace":"background",**base,"regenerate":True})
different=post("art-direction/estimate",{"namespace":"background",**base,"icon_size":256,"regenerate":True})
assert same["estimated_seconds"] is not None and same["sample_count"]>=3
assert different["estimated_seconds"] is None and different["sample_count"]==0

# Pause/cancel a real queue. At most an already-running image may finish.
assert post("mission-backgrounds/queue",{**base,"regenerate":True})["added"]==5
post("art-direction/queue-control",{"namespace":"background","action":"pause"})
v,seen=wait("background",lambda r:r["paused"]>=3)
assert v["estimated_completion_at"] is None
time.sleep(1.05)
assert timing("background")["paused_seconds"]>=1
post("art-direction/queue-control",{"namespace":"background","action":"resume"})
v,_=wait("background",lambda r:r["complete"]==5 and r["produced_images"]==5)
assert v["paused_seconds"]>=1

# Count real multi-image batch return, not just one job.
post("flux/tests",{"category":"character_portrait","prompt":"Fictional portrait","seed":44,"overrides":{"batch_size":3}})
v,_=wait("lab",lambda r:r["complete"]==1 and r["produced_images"]==3)
assert v["produced_images"]==3

# Failed generation + automatic retry must not count as a successful sample.
post("mission-backgrounds/queue",{**base,"keys":keys[:1],"regenerate":True,"prompt_overrides":{"manual_prompt":"MOCK_FAIL"}})
v,_=wait("background",lambda r:r["failed"]==1)
assert v["complete"]==0 and v["remaining"]==0 and v["retry_attempts"]>=1
assert v["produced_images"]==0
print("PASS server-side timing: recruitment phase progress, comparable sample threshold, actual background timing, resolution-isolated preflight, persisted pause/resume, true multi-image batch counts and failed retries")
