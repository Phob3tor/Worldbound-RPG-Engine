import os,time,httpx
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:8000")
with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
 r=c.post("/api/auth/register",json={"username":"mock-test","password":"testing-password"});r.raise_for_status();id=r.json()["id"];c.headers["X-UD-Profile"]=id
 assert r.json()["settings"]["comfy_mode"]=="live"
 assert r.json()["settings"]["model"]=="flux1-schnell-Q6_K.gguf"
 assert r.json()["settings"]["llm_gpu_layers"]==-1
 c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
 r=c.post("/api/comfy/connect");r.raise_for_status();assert r.json()["stats"]["system"]["mock"]
 r=c.post("/api/comfy/validate");r.raise_for_status();assert all(not x["errors"] for x in r.json().values()),r.json()
 r=c.post("/api/jobs",json={"count":2,"token":"mythic","seed":44});r.raise_for_status();ids=r.json()["ids"]
 for i in range(60):
  time.sleep(.5);j=c.get("/api/jobs").json();results=[x for x in j["jobs"] if x["id"] in ids]
  if all(x["status"] in ("complete","failed") for x in results):break
 print([(x["status"],x["error"],x["result"].keys()) for x in results]);assert all(x["status"]=="complete" for x in results)
 for x in results:
  assert x["payload"]["base"]["rank"]==6
  assert all(x["result"]["identity"][k]==v for k,v in x["payload"]["base"]["assigned_name"].items())
  assert c.get("/api/media/"+x["result"]["portrait"]).status_code==200
 print("HTTP mock ComfyUI + validation + portrait + schema + batch finished")
 # Failed biography can be retried after correcting settings; completed portrait remains.
 c.patch("/api/settings",json={"llm_model":"MOCK_FAIL"}).raise_for_status()
 jid=c.post("/api/jobs",json={"seed":123}).json()["ids"][0]
 def wait_job(jid):
  for _ in range(100):
   time.sleep(.25)
   job=next(j for j in c.get("/api/jobs").json()["jobs"] if j["id"]==jid)
   if job["status"] in ("failed","complete"):return job
  raise AssertionError("Job did not finish")
 failed=wait_job(jid);assert failed["status"]=="failed" and failed["result"].get("portrait"),failed
 c.patch("/api/settings",json={"llm_model":"qwen2.5-3b-instruct-q4_k_m.gguf"}).raise_for_status()
 c.post("/api/jobs/"+jid+"/retry",json={"use_current_settings":True}).raise_for_status()
 fixed=wait_job(jid);assert fixed["status"]=="complete" and fixed["result"]["portrait"]==failed["result"]["portrait"],fixed
 print("PASS failed biography, preserved portrait, retry with corrected configuration")
 # Profile, teams, reward idempotence, backup and content pack.
 c.post("/api/examples").raise_for_status()
 chars=c.get("/api/characters?limit=100").json()["characters"];assert len(chars)==33
 members=[x["id"] for x in chars[:3]]
 team=c.post("/api/teams",json={"name":"Test team","members":members}).json()
 assert len(c.get("/api/teams").json()[0]["characters"])==3
 def battle(body):
  b=c.post("/api/battles",json=body);b.raise_for_status();b=b.json()
  for _ in range(12):
   b=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000});b.raise_for_status();b=b.json()
   if b["status"]=="complete":return b
  raise AssertionError("Battle did not complete")
 balance=c.get("/api/auth/me").json()["points"]
 b=battle({"members":members,"opponents":[chars[4]["id"]],"mode":"roster","seed":44})
 assert c.get("/api/auth/me").json()["points"]==balance
 b=battle({"members":members,"mode":"arena","size":1,"seed":44})
 after=c.get("/api/auth/me").json()["points"]
 c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000}).raise_for_status()
 assert c.get("/api/auth/me").json()["points"]==after
 sim=c.post("/api/simulate",json={"members":members,"size":1,"count":25,"seed":22}).json();assert sim["count"]==25 and sum(sim["wins"].values())==25
 camp=c.get("/api/campaign").json();assert sum(len(ch["missions"]) for ch in camp["chapters"])==23
 assert c.post("/api/battles",json={"members":members,"mode":"campaign","mission":camp["chapters"][0]["missions"][1]["id"]}).status_code==409
 pack=c.post("/api/packs",json={"name":"My pack","content":{"balancing":c.get("/api/packs/defaults").json()["balancing"]}});pack.raise_for_status()
 c.post("/api/packs/"+pack.json()["id"]+"/activate").raise_for_status()
 export=c.post("/api/portable/export",json={"kind":"profile"});export.raise_for_status()
 with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as other:
  r=other.post("/api/auth/register",json={"username":"second-user","password":"testing-password"});r.raise_for_status();other.headers["X-UD-Profile"]=r.json()["id"]
  assert other.get("/api/characters/"+members[0]).status_code==404
  assert other.get("/api/packs").json()==[]
  def import_():return other.post("/api/portable/import",files={"file":("profile.zip",export.content,"application/zip")})
  imported=import_();imported.raise_for_status();assert imported.json()["characters"]==33
  assert import_().status_code==422
  assert other.get("/api/teams").json()[0]["data"]["members"]!=members
  assert not other.get("/api/packs").json()[0]["active"]
  assert other.get("/api/statistics").status_code==200
 print("PASS teams, actual battles, once-only rewards, campaign lock, simulations, profile isolation, content packs, portable ZIP")
 before=c.get("/api/statistics").json()
 assert c.post("/api/jobs/clear",json={}).json()["cleared"]==3
 assert c.get("/api/jobs").json()=={"jobs":[],"counts":{}}
 assert c.get("/api/statistics").json()==before
 assert c.get("/api/characters?limit=100").json()["total"]==33
 print("PASS cleared recruitment history without deleting characters, images or generation statistics")
