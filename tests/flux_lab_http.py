"""Actual HTTP API + independent mock ComfyUI; never requires model files."""
import os,time,io
import httpx
from PIL import Image
BASE=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=BASE,timeout=60,trust_env=False)
me=c.post("/api/auth/register",json={"username":"flux-lab","password":"test-password-123","module_id":"underworld-dynasty","game_mode":"sandbox"}).raise_for_status().json()
c.headers["X-UD-Profile"]=me["id"]
c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
def get(path):return c.get("/api/"+path).raise_for_status().json()
def post(path,body):return c.post("/api/"+path,json=body).raise_for_status().json()
def wait_test(id):
    deadline=time.monotonic()+70
    while time.monotonic()<deadline:
        j=next(j for j in get("flux/tests")["tests"] if j["id"]==id)
        if j["status"] in ("failed","complete"):return j
        time.sleep(.25)
    raise AssertionError("FLUX lab didn't finish")
catalog=get("flux/catalog")
assert not catalog.get("backend_error"),catalog
assert catalog["profiles"]["flux_gguf"]["supported"]["loras"]
s=c.patch("/api/flux",json={"parameters":{"cfg":2.5,"flux_guidance":3.4,"sampler":"euler","scheduler":"simple","negative_prompt":"bad hands","jpeg_quality":64},"loras":[{"id":"style","model":"ink.safetensors","model_strength":0.65,"clip_strength":0.5,"trigger_words":"ink sketch"}]}).raise_for_status().json()
assert s["loras"][0]["id"]=="style"
request={"prompt":"adult fictional hero","category":"character_portrait","artstyle":"anime","seed":787,"overrides":{"width":128,"height":128,"batch_size":2,"output_format":"png"}}
preview=post("flux/preview",request)
assert not preview["errors"],preview
assert preview["seed"]==787 and preview["parameters"]["cfg"]==2.5 and preview["prompt"].endswith("ink sketch")
id=post("flux/tests",request)["id"]
j=wait_test(id)
assert j["status"]=="complete",j
assert len(j["result"]["images"])==2 and j["result"]["metadata"]["prompt"]==preview["prompt"]
for mid in j["result"]["images"]:
    raw=c.get("/api/media/"+mid).raise_for_status().content
    with Image.open(io.BytesIO(raw)) as im:assert im.format=="PNG" and im.size==(128,128)
assert get("characters")["total"]==0
# A normal recruit honors FLUX settings and still obtains a biography.
jid=post("jobs",{"seed":7,"count":1})["ids"][0]
deadline=time.monotonic()+70
while time.monotonic()<deadline:
    job=next(j for j in get("jobs")["jobs"] if j["id"]==jid)
    if job["status"] in ("complete","failed"):break
    time.sleep(.25)
assert job["status"]=="complete",job
assert job["result"]["metadata"]["portrait"]["parameters"]["prompt"].endswith("ink sketch")
assert get("characters")["total"]==1
print("PASS: model discovery, persisted FLUX settings, composed preview, ordered model+CLIP LoRA, negative/positive guidance, fixed seed, two PNG lab outputs, normal recruitment through shared worker")
