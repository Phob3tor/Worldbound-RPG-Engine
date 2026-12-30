"""Deployment integration through actual Worldbound HTTP endpoints in a disposable profile/DB.

Runs inside the game container, connects to internal/external ComfyUI exactly as
new accounts do. No permanent test accounts, no use of existing saved games.
"""
from __future__ import annotations
import argparse, io, json, os, secrets, socket, subprocess, sys, tempfile, time
from pathlib import Path
import httpx
from PIL import Image

def wait_ready(client, timeout=90):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            r=client.get("/api/health")
            if r.status_code==200 and r.json()["ok"]:return r.json()
        except (httpx.HTTPError,ValueError,KeyError):pass
        time.sleep(.5)
    raise RuntimeError("Worldbound did not become ready")

def request(c,method,path,**kwargs):
    r=c.request(method,path,**kwargs)
    if r.status_code>=400:
        raise RuntimeError(f"{path}: HTTP {r.status_code} {r.text[:1500]}")
    return r

def exercise(c,mode,timeout):
    print("Disposable Worldbound instance ready:",wait_ready(c),flush=True)
    profile=request(c,"POST","/api/auth/register",json={"username":"deployment-test-"+secrets.token_hex(4),
                    "password":secrets.token_urlsafe(24),"game_mode":"sandbox"}).json()
    c.headers["X-UD-Profile"]=profile["id"]
    requested={"comfy_mode":mode,"width":256,"height":256,"steps":4,
               "guidance":1.0,"llm_keep_gpu_loaded":False}
    request(c,"PATCH","/api/settings",json=requested)
    connect=request(c,"POST","/api/comfy/connect").json()
    stats=connect["stats"]
    actual_mock=bool(stats.get("system",{}).get("mock"))
    if (mode=="mock")!=actual_mock:
        raise RuntimeError("Backend mismatch: refusing to label mock output as live inference.")
    if not actual_mock:
        devices=stats.get("devices",[])
        if not any("cuda" in str(d.get("type","")).lower() or "cuda" in str(d.get("name","")).lower()
                   for d in devices):
            raise RuntimeError("Live ComfyUI reports no CUDA GPU; check NVIDIA container runtime or host hardware.")
    print("ComfyUI reachable; nodes:",len(connect["nodes"]),
          "; GPU devices:",stats.get("devices",[]),flush=True)
    checks=request(c,"POST","/api/comfy/validate").json()
    for kind in ("portrait","bio"):
        result=checks[kind]
        if result["errors"]:raise RuntimeError(f"{kind} workflow invalid: "+json.dumps(result["errors"]))
        print(f"{kind} workflow validated: {result['profile']}",flush=True)
    job_id=request(c,"POST","/api/jobs",json={"count":1,"token":"standard","seed":2912}).json()["ids"][0]
    end=time.monotonic()+timeout; last=None
    while time.monotonic()<end:
        jobs=request(c,"GET","/api/jobs").json()["jobs"]
        job=next(j for j in jobs if j["id"]==job_id)
        step=(job["status"],job.get("step"))
        if last!=step:print("Test recruitment:",*step,flush=True);last=step
        if job["status"] in ("failed","cancelled"):raise RuntimeError("Recruitment failed: "+str(job.get("error")))
        if job["status"]=="complete":break
        time.sleep(2)
    else:raise RuntimeError("Recruitment timed out; inspect ComfyUI logs and VRAM usage.")
    result=job["result"]
    if not (result.get("identity") and result.get("portrait")):raise RuntimeError("Missing structured biography or portrait")
    identity=result["identity"]
    for field in ("first_name","last_name","biography"):
        if not isinstance(identity.get(field),str) or not identity[field].strip():raise RuntimeError(f"Biography schema missing {field}")
    if not actual_mock and (result.get("bio_fallback") or result.get("fallback") or result.get("metadata",{}).get("bio",{}).get("fallback") or any("[MOCK]" in str(v) for v in identity.values())):
        raise RuntimeError("Biography was a fallback/mock rather than successful live model output")
    raw=request(c,"GET","/api/media/"+result["portrait"]).content
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        print("Worldbound received portrait:",im.size,im.format,flush=True)
    roster=request(c,"GET","/api/characters?limit=100").json()
    if not any(x["id"]==job_id for x in roster["characters"]) and roster.get("total")!=1:
        raise RuntimeError("Recruitment did not produce a character")
    print("Worldbound received validated biography and created complete character.",flush=True)
    print("MOCK INTEGRATION PASSED (NO AI / NO GPU INFERENCE)" if actual_mock else "LIVE INTEGRATION PASSED (GPU DEVICE + REAL COMFYUI IMAGE AND TEXT)",flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("mock","live"),required=True)
    parser.add_argument("--timeout",type=int,default=900)
    parser.add_argument("--health-url",default="http://127.0.0.1:8000")
    args=parser.parse_args()
    with httpx.Client(base_url=args.health_url,timeout=8,trust_env=False) as c:
        print("Main Worldbound instance:",wait_ready(c),flush=True)
    with tempfile.TemporaryDirectory(prefix="wb-install-test-") as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        env={**os.environ,"UD_DATA":str(Path(tmp)/"data"),"UD_SETUP_KEY":"",
             "UD_ALLOW_REGISTRATION":"true","UD_SECURE_COOKIE":"false","UD_ALLOW_CUSTOM_COMFY_HOSTS":"true"}
        log=Path(tmp)/"server.log"
        with log.open("w+",encoding="utf-8") as output:
            proc=subprocess.Popen([sys.executable,"-m","uvicorn","ud.main:app","--host","127.0.0.1","--port",str(port)],
                                  env=env,stdout=output,stderr=subprocess.STDOUT)
            try:
                with httpx.Client(base_url=f"http://127.0.0.1:{port}",timeout=30,trust_env=False) as c:
                    exercise(c,args.mode,args.timeout)
            except Exception:
                output.flush();output.seek(0)
                print(output.read()[-6000:],file=sys.stderr)
                raise
            finally:
                proc.terminate()
                try:proc.wait(15)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=="__main__":main()
