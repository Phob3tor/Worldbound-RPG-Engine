#!/usr/bin/env python3
"""Worldbound cross-platform installer; runs on the host using only Python stdlib + Docker CLI."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import secrets
import socket
import stat
import subprocess as sp
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "deployment/models.json").read_text(encoding="utf-8"))
ENV = ROOT / ".env"
GIB = 1024**3
MODEL_ROOT = "./deployment-data/models"
MODELS = CATALOG["models"]
HARDWARE = CATALOG["hardware"]
SAFE_ENV = ("WB_DEPLOY_MODE", "WB_MODELS_DIR", "WB_COMFY_VRAM_MODE", "WB_ENGINE_VERSION",
            "WB_COMFY_IMAGE_VERSION", "COMPOSE_PROFILES", "UD_PORT", "UD_BIND",
            "UD_DEFAULT_COMFY_MODE", "UD_DEFAULT_COMFY_URL", "UD_DEFAULT_PORTRAIT_PROFILE",
            "UD_DEFAULT_MODEL", "UD_DEFAULT_LLM_MODEL", "UD_DEFAULT_BIO_PROFILE")
OFFICIAL = "https://docs.docker.com/desktop/features/gpu/"
NVIDIA = "https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html"

class DeploymentError(RuntimeError): pass

def fail(msg):
    raise DeploymentError(msg)

def load_env():
    values = {}
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8-sig").splitlines():
            match = re.match(r'^\s*(?:export\s+)?([A-Za-z_][\w]*)\s*=\s*(.*)$', line)
            if match:
                key, raw = match.groups()
                value = raw.strip()
                if value.startswith('"') and value.endswith('"'):
                    try: value = json.loads(value)
                    except ValueError: value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"): value = value[1:-1]
                else: value = re.split(r"\s+#", value, 1)[0].strip()
                values[key] = value
    return values

def write_env(changes):
    # Existing unknown keys, comments and secrets remain untouched.
    if not ENV.exists():
        ENV.write_text((ROOT / ".env.example").read_text(encoding="utf-8"), encoding="utf-8")
    lines = ENV.read_text(encoding="utf-8-sig").splitlines()
    remaining = dict(changes)
    new = []
    for line in lines:
        match = re.match(r'^\s*(?:export\s+)?([A-Za-z_][\w]*)\s*=', line)
        if match and match[1] in changes:
            if match[1] in remaining:
                new.append(f"{match[1]}={json.dumps(str(remaining.pop(match[1])), ensure_ascii=False)}")
        else: new.append(line)
    new.extend(f"{k}={json.dumps(str(v),ensure_ascii=False)}" for k,v in remaining.items())
    temp = ENV.with_name(".env.worldbound.tmp")
    temp.write_text("\n".join(new) + "\n", encoding="utf-8")
    if os.name != "nt": temp.chmod(0o600)
    temp.replace(ENV)

def run(args, *, check=True, **kw):
    try:
        return sp.run([str(x) for x in args], cwd=ROOT, check=check, **kw)
    except FileNotFoundError as e:
        fail(f"{e.filename} is not available. Install the prerequisite first.")
    except sp.CalledProcessError as e:
        fail(f"Command failed ({e.returncode}): {' '.join(map(str,args))}")

def compose(*args, check=True, **kw):
    return run(["docker", "compose", *args], check=check, **kw)

def capture(args):
    p=run(args, check=False, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode==0 else None

def compute_models(hardware, flux=None, llm=None):
    spec=HARDWARE[hardware]
    flux=flux or spec["flux"]
    llm=llm or spec["llm"]
    ids=[flux, llm] if flux=="flux-fp8" else [flux,"clip","t5","vae",llm]
    return flux,llm,[(i,MODELS[i]) for i in ids]

def sha256(path):
    digest=hashlib.sha256()
    with path.open("rb") as f:
        for buf in iter(lambda:f.read(4*1024*1024),b""): digest.update(buf)
    return digest.hexdigest()

def verified(path,spec):
    return path.is_file() and path.stat().st_size==spec["bytes"] and sha256(path)==spec["sha256"]

def safe_target(root,target):
    root=root.resolve()
    result=(root/target).resolve()
    if not result.is_relative_to(root): fail("Model/archive target escapes the designated root")
    return result

def download_model(root,spec,retries=4):
    dest=safe_target(root,spec["target"])
    dest.parent.mkdir(parents=True,exist_ok=True)
    # Never overwrite existing user models or trust same filename without verification.
    if dest.exists():
        if not verified(dest,spec): fail(f"Existing model differs from pinned release: {dest}. Move it aside or use existing-model mode.")
        print(f"Verified existing: {dest.name}"); return
    part=dest.with_name(dest.name+".part")
    if part.is_symlink(): fail(f"Refusing symlink {part}")
    if part.exists() and part.stat().st_size>spec["bytes"]: fail(f"Invalid partial file: {part}")
    url=f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{urllib.parse.quote(spec['file'])}"
    # All catalogue entries are independently public, with published redistribution/use licenses.
    # We do not send credentials, accept licence agreements automatically, or bypass authentication.
    for attempt in range(retries):
        try:
            offset=part.stat().st_size if part.exists() else 0
            if offset<spec["bytes"]:
                headers={"User-Agent":"Worldbound-Installer/1.3","Accept-Encoding":"identity"}
                if offset: headers["Range"]=f"bytes={offset}-"
                with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=120) as r:
                    status=getattr(r,"status",200)
                    if offset and status==206:
                        if not r.headers.get("Content-Range","").startswith(f"bytes {offset}-"):
                            fail(f"Server returned wrong Range for {dest.name}")
                        mode="ab"
                    elif status==200: mode="wb";offset=0
                    else: fail(f"Unexpected download response {status}")
                    print(f"Download {dest.name}: {offset/1e9:.2f} / {spec['bytes']/1e9:.2f} GB",flush=True)
                    last=offset
                    with part.open(mode) as f:
                        while chunk:=r.read(4*1024*1024):
                            offset+=len(chunk)
                            if offset>spec["bytes"]: fail(f"Unexpected file size for {dest.name}")
                            f.write(chunk)
                            if offset-last>=256*1024*1024:
                                print(f"  {offset/spec['bytes']:.0%}",flush=True);last=offset
            if part.stat().st_size != spec["bytes"]: raise IOError("Interrupted or incomplete download")
            if sha256(part)!=spec["sha256"]:
                bad=part.with_name(part.name+".failed-"+str(int(time.time())))
                part.replace(bad)
                raise IOError(f"SHA256 mismatch, kept {bad.name} for diagnosis")
            part.replace(dest);print(f"Verified SHA256: {dest.name}",flush=True);return
        except urllib.error.HTTPError as e:
            if e.code in (401,403): fail(f"Access denied for {spec['repo']}; review upstream terms and download manually. No authentication bypass.")
            if attempt+1==retries: fail(f"Download failed: {e}")
        except (OSError,urllib.error.URLError) as e:
            if attempt+1==retries: fail(f"Download failed: {e}")
        time.sleep(2**attempt)
    fail("Download retries exhausted")

def available_path(path):
    path=path.resolve()
    while not path.exists(): path=path.parent
    return path

def ram_gib():
    try:
        if os.name=="nt":
            p=capture(["powershell","-NoProfile","-Command","(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"])
            return int(p)/GIB if p else None
        return os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")/GIB
    except (ValueError,OSError,AttributeError): return None

def gpu_vram():
    if not shutil.which("nvidia-smi"): return None
    data=capture(["nvidia-smi","--query-gpu=name,memory.total,driver_version","--format=csv,noheader,nounits"])
    if not data:return None
    result=[]
    for line in data.splitlines():
        try:
            name,memory,driver=line.rsplit(",",2)
            result.append((name.strip(),float(memory)/1024,driver.strip()))
        except ValueError: continue
    return result

def hardware_recommend(gpus):
    if not gpus:return "enthusiast"
    mem=max(g[1] for g in gpus)
    # GPU vendors advertise decimal/nominal capacity, reported usable VRAM is slightly lower.
    return max((k for k,v in HARDWARE.items() if mem>=v["vram_gib"]-1),key=lambda k:HARDWARE[k]["vram_gib"],default="low")

def preflight(mode, models_root, specs=(), gpu_probe=True):
    print(f"OS: {platform.platform()} / {platform.machine()}")
    if platform.system() not in ("Linux","Windows"):fail("Managed installer supports Linux and Windows only.")
    if not shutil.which("docker"):fail("Install Docker Engine + Compose v2 (Linux) or Docker Desktop with WSL2 (Windows).")
    run(["docker","compose","version"])
    if capture(["docker","info","--format","{{.OSType}}"])!="linux":
        fail("Docker daemon not reachable or not using Linux containers.")
    ram=ram_gib();print(f"RAM: {ram:.1f} GiB" if ram is not None else "RAM: unavailable")
    if ram and ram<16 and mode in ("complete","existing"):print("WARNING: 16–32 GiB host RAM or more is recommended for offloading.")
    env=load_env(); port=int(os.environ.get("UD_PORT",env.get("UD_PORT","61984")))
    own_game=capture(["docker","compose","ps","-q","game"])
    with socket.socket() as sock:
        sock.settimeout(.3)
        if sock.connect_ex(("127.0.0.1",port))==0 and not own_game:fail(f"Port {port} is already occupied. Set UD_PORT in .env to a free port.")
    print("Port:",port,"(existing game)" if own_game else "(available)")
    if env.get("WB_DEPLOY_MODE") or own_game:print("Existing Worldbound installation detected; accounts/volumes are preserved.")
    root=available_path(models_root)
    free=shutil.disk_usage(root).free
    need=sum(max(0,s["bytes"]-((models_root/s["target"]).stat().st_size if (models_root/s["target"]).exists() else 0)-((models_root/(s["target"]+".part")).stat().st_size if (models_root/(s["target"]+".part")).exists() else 0)) for _,s in specs)
    print(f"Model filesystem: {free/GIB:.1f} GiB free; downloads need up to {need/GIB:.1f} GiB")
    if free<need+GIB:fail("Insufficient model disk space.")
    docker_free=shutil.disk_usage(ROOT).free
    print(f"Project filesystem: {docker_free/GIB:.1f} GiB available. Also check Docker's own storage (image build may need 20–35 GiB).")
    gpus=gpu_vram()
    if mode in ("complete","existing"):
        if gpus:
            for name,mem,driver in gpus:print(f"NVIDIA GPU: {name}, {mem:.1f} GiB VRAM, driver {driver}")
        else:print("Host nvidia-smi unavailable; testing passthrough directly.")
        if gpu_probe:
            p=run(["docker","run","--rm","--gpus","all","ubuntu:22.04","nvidia-smi"],check=False)
            if p.returncode:fail("GPU not available inside Docker. Windows: WSL2 + up-to-date NVIDIA driver/Docker Desktop "+OFFICIAL+"; Linux: NVIDIA Container Toolkit "+NVIDIA)
    if mode=="complete":
        try:
            req=urllib.request.Request("https://huggingface.co/api/models/city96/FLUX.1-schnell-gguf",headers={"User-Agent":"Worldbound-Installer/1.3"})
            with urllib.request.urlopen(req,timeout=12) as res: print("Model repository reachable:",res.status)
        except (OSError,urllib.error.URLError) as e:
            if need>0:fail(f"Internet/model repository unavailable: {e}")
            print("Model repository unavailable; existing files will still be verified.")
    print("Preflight passed. No drivers or host settings were changed.")

def selected_path(root, filename, folders):
    if not filename or "\\" in filename or "/" in filename or filename in (".",".."):
        fail("Model names must be a basename in the selected ComfyUI model directory")
    for folder in folders:
        path=safe_target(root,folder+"/"+filename)
        if path.is_file() or (folder=="llm" and path.is_dir()):return path
    fail(f"Existing model {filename} not found in {', '.join(folders)} under {root}")

def plan_install(a):
    hardware=a.hardware or hardware_recommend(gpu_vram())
    flux,llm,specs=compute_models(hardware,a.flux,a.llm)
    model_name=a.model_name or Path(MODELS[flux]["target"]).name
    llm_name=a.llm_name or Path(MODELS[llm]["target"]).name
    print("Install mode:",a.mode,"; hardware recommendation:",hardware)
    print("Model directory:",a.models_dir)
    print("Image model:",model_name,"; LLM:",llm_name)
    if a.mode=="complete":
        for i,s in specs:
            print(f"  {s['target']}  {s['bytes']/1e9:.2f} GB  [{s['license']}]  https://huggingface.co/{s['repo']}")
        print(f"Maximum download: {sum(s['bytes'] for _,s in specs)/1e9:.2f} GB (already verified files skipped)")
    return hardware,flux,llm,specs,model_name,llm_name

def confirm(message,yes):
    if not yes and input(message+" [y/N]: ").strip().lower() not in ("y","yes","j","ja"):fail("Cancelled.")

def install(a):
    hardware,flux,llm,specs,model_name,llm_name=plan_install(a)
    if a.plan:return
    if a.mode=="complete" and (a.model_name or a.llm_name):fail("Use --flux and --llm for complete downloads; custom filenames require existing-model mode.")
    if a.mode=="external":
        parsed=urllib.parse.urlsplit(a.external_url)
        if parsed.scheme not in ("http","https") or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            fail("External ComfyUI URL must be an http(s) URL without credentials or query/fragment.")
        if parsed.hostname in ("localhost","127.0.0.1","::1"):fail("Use host.docker.internal rather than localhost for a ComfyUI server on your host.")
    root=Path(a.models_dir).expanduser().resolve()
    preflight(a.mode,root,specs if a.mode=="complete" else ())
    if a.mode=="existing":
        selected_path(root,model_name,["checkpoints"] if flux=="flux-fp8" else ["unet","diffusion_models"])
        selected_path(root,llm_name,["llm"])
        if flux!="flux-fp8":
            selected_path(root,"clip_l.safetensors",["clip","text_encoders"])
            selected_path(root,"t5xxl_fp8_e4m3fn.safetensors",["clip","text_encoders"])
            selected_path(root,"ae.safetensors",["vae"])
    confirm("Proceed with Docker installation and (if selected) publicly licensed model downloads?",a.yes)
    if a.mode=="complete":
        for _,s in specs:download_model(root,s)
    managed=a.mode in ("complete","existing")
    changes={"WB_DEPLOY_MODE":a.mode,"COMPOSE_PROFILES":"comfy" if managed else "",
             "WB_MODELS_DIR":root.as_posix(),"WB_COMFY_VRAM_MODE":HARDWARE[hardware]["flag"],
             "WB_ENGINE_VERSION":"1.21.0","UD_DEFAULT_COMFY_MODE":"mock" if a.mode=="mock" else "live",
             "UD_DEFAULT_COMFY_URL":"http://comfy:8188" if managed else a.external_url,
             "UD_DEFAULT_PORTRAIT_PROFILE":"flux_fp8" if flux=="flux-fp8" else "flux_gguf",
             "UD_DEFAULT_MODEL":model_name,"UD_DEFAULT_LLM_MODEL":llm_name,
             "UD_DEFAULT_BIO_PROFILE":"local_transformers" if managed else "local_gguf"}
    if not managed:
        # External and mock installation do not change user's established model names.
        for key in ("UD_DEFAULT_PORTRAIT_PROFILE","UD_DEFAULT_MODEL","UD_DEFAULT_LLM_MODEL","UD_DEFAULT_BIO_PROFILE"):
            changes.pop(key,None)
    env=load_env()
    if env.get("WB_ART_REQUIRE_OPERATOR_KEY","false").strip().lower() in ("1","true","yes","on") and len(env.get("WB_ART_OPERATOR_KEY") or env.get("UD_SETUP_KEY") or "")<12:
        changes["WB_ART_OPERATOR_KEY"]=secrets.token_urlsafe(24)
        print("Installation-wide image operator key saved in .env (WB_ART_OPERATOR_KEY).")
    write_env(changes)
    compose("up","-d","--build","--wait","--wait-timeout","600")
    if not a.no_test: integration(a.mode,a.timeout)
    print(f"Open http://localhost:{load_env().get('UD_PORT','61984')}. New defaults apply to new accounts. Existing accounts keep their settings.")

def integration(mode=None,timeout=900):
    mode=mode or load_env().get("WB_DEPLOY_MODE","external")
    if mode in ("complete","existing"):
        compose("exec","-T","comfy","python","-c","import torch; assert torch.cuda.is_available(), 'CUDA unavailable'; print(torch.cuda.get_device_name(0), torch.version.cuda)")
    compose("exec","-T","game","python","/app/scripts/deployment_integration.py","--mode",("mock" if mode=="mock" else "live"),"--timeout",str(timeout))

def archive_files(z,root,folder):
    for p in (root/folder).rglob("*"):
        if p.is_file():
            if p.is_symlink():fail(f"Cannot safely archive symlink {p}")
            z.write(p,p.relative_to(root).as_posix())

def timestamp():return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def backup(destination=None, restart=True):
    stamp=timestamp()
    destination=Path(destination or ROOT/"backups"/f"worldbound-{stamp}.zip").resolve()
    destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.exists():fail(f"Backup already exists: {destination}")
    running=bool(capture(["docker","compose","ps","-q","--status","running","game"]))
    image=capture(["docker","compose","images","-q","game"])
    rollback_tag=""
    if image:
        rollback_tag=f"worldbound-rpg-engine:rollback-{stamp.lower()}"
        run(["docker","image","tag",image,rollback_tag])
    print("Stopping game briefly for a consistent SQLite/media snapshot.")
    compose("stop","game")
    try:
        with tempfile.TemporaryDirectory(prefix="wb-backup-") as tmp:
            snapshot=Path(tmp)/"data.tar.gz"
            with snapshot.open("wb") as target:
                compose("run","--rm","-T","--no-deps","--entrypoint","tar","game","-czf","-","-C","/data",".",stdout=target)
            if not snapshot.stat().st_size:fail("Empty database archive")
            partial=destination.with_suffix(".zip.tmp")
            try:
                meta={"format":1,"created":stamp,"rollback_image":rollback_tag,"deployment_settings":{k:v for k,v in load_env().items() if k in SAFE_ENV}}
                with zipfile.ZipFile(partial,"x",compression=zipfile.ZIP_DEFLATED) as z:
                    z.write(snapshot,"data.tar.gz",compress_type=zipfile.ZIP_STORED)
                    z.writestr("backup.json",json.dumps(meta,indent=2))
                    archive_files(z,ROOT,"modules");archive_files(z,ROOT,"workflows")
                with zipfile.ZipFile(partial) as z:
                    if z.testzip():fail("Backup ZIP is corrupt.")
                if os.name!="nt":partial.chmod(0o600)
                partial.replace(destination)
            finally:partial.unlink(missing_ok=True)
    finally:
        if running and restart:compose("start","game")
    print("Private backup:",destination,"; models excluded, rollback image:",rollback_tag or "unavailable")
    return destination

def zip_entries(z):
    result=[]
    for member in z.infolist():
        name=PurePosixPath(member.filename)
        if member.is_dir():continue
        if name.is_absolute() or "\\" in member.filename or any(p in ("..",".","") for p in name.parts) or ":" in member.filename or stat.S_ISLNK(member.external_attr>>16):
            fail(f"Unsafe archive member: {member.filename}")
        result.append((name,member))
    if len({str(n) for n,_ in result})!=len(result):fail("Duplicate archive members.")
    return result

def overlay_release(release):
    # Preserve user model/runtime folders; archive all old files before any overwrite.
    with zipfile.ZipFile(release) as z:
        entries=zip_entries(z)
        prefix=entries[0][0].parts[0] if entries and entries[0][0].parts[0].startswith("Worldbound-RPG-Engine-v") else None
        normalized=[]
        for n,m in entries:
            if prefix:
                if n.parts[0]!=prefix:fail("Mixed ZIP roots")
                n=PurePosixPath(*n.parts[1:])
            if not n.parts or set(n.parts)&{".env",".git","data","backups","deployment-data","generated","node_modules",".venv","__pycache__"}:continue
            if n.suffix.lower() in (".gguf",".safetensors",".zip"):continue
            safe_target(ROOT,str(n)) # validate all paths before writing
            normalized.append((str(n),m))
        baseline={}
        for rel,m in normalized:
            if rel=="deployment/previous-workflows.json":
                baseline=json.loads(z.read(m)).get("sha256",{})
        if not baseline:
            prior=ROOT/"deployment/previous-workflows.json"
            if prior.exists():baseline=json.loads(prior.read_text()).get("sha256",{})
        # Release 1.17 carries the checksums of the previously shipped module
        # definitions. Keep customized active definitions, and retain the new
        # official versions separately for manual comparison. Only apply an
        # official update automatically when the file is unchanged locally.
        module_baseline=None
        for rel,m in normalized:
            if rel=="deployment/previous-modules.json":
                module_baseline=json.loads(z.read(m)).get("sha256",{})
        preserved=set()
        stamp=timestamp()
        for rel,m in normalized:
            n=PurePosixPath(rel)
            if rel=="workflows/workflow_profiles.json":continue # merge after custom graphs
            path=safe_target(ROOT,rel)
            if path.exists() and n.parts[0] in ("workflows","modules"):
                current=path.read_bytes();incoming=z.read(m)
                if current!=incoming:
                    history=ROOT/"backups"/"preserved-config"/rel
                    history=history.with_name(history.name+"."+stamp)
                    history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(current)
                    if n.parts[0]=="modules" and module_baseline is not None and hashlib.sha256(current).hexdigest()!=module_baseline.get(rel):
                        upstream=ROOT/"backups"/"preserved-config"/rel
                        upstream=upstream.with_name(upstream.name+".upstream-"+stamp)
                        upstream.parent.mkdir(parents=True,exist_ok=True)
                        upstream.write_bytes(incoming)
                        if hashlib.sha256(incoming).hexdigest()==module_baseline.get(rel):
                            print("Unchanged upstream; custom module file kept:",path);continue
                        # Creative Freedom adds optional age/context data, never overwriting
                        # user-authored prompts, anatomy definitions or generated assets.
                        if rel.endswith("/manifest.json") or rel.endswith("/content/generation.json"):
                            try:
                                local=json.loads(current);official=json.loads(incoming);added=False
                                if not isinstance(local,dict) or not isinstance(official,dict):raise ValueError("Invalid module definition")
                                if rel.endswith("/manifest.json"):
                                    if "age_distribution" not in local.get("content",{}) and "age_distribution" in official.get("content",{}):
                                        local.setdefault("content",{})["age_distribution"]=official["content"]["age_distribution"];added=True
                                    engines=local.get("engine_versions")
                                    if not isinstance(engines,list) or not all(isinstance(v,str) for v in engines):raise ValueError("Invalid module compatibility list")
                                    if "1.20.x" in official.get("engine_versions",[]) and "1.20.x" not in engines:
                                        local["engine_versions"]=[*engines,"1.20.x"];added=True
                                elif "character_context" not in local and "character_context" in official:
                                    local["character_context"]=official["character_context"];added=True
                                if added:
                                    path.write_text(json.dumps(local,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
                                    print("Custom module definition retained; optional new fields merged:",path)
                                else:print("Existing custom module definition retained unchanged:",path)
                                continue
                            except (ValueError,TypeError,KeyError,AttributeError):
                                print("Custom module needs manual comparison:",upstream)
                        # 1.19 revises official recruitment for every existing module. Migrate
                        # just those fields on locally edited six-tier progression definitions;
                        # keep all other custom rewards and preserve both source versions.
                        if rel.endswith("/content/progression.json") and hashlib.sha256(incoming).hexdigest()!=module_baseline.get(rel):
                            try:
                                local=json.loads(current);official=json.loads(incoming)
                                table=official["recruitment"]["rarity_probabilities"]
                                token_rows=local.get("token_definitions")
                                if token_rows is not None and {row["id"] for row in token_rows}!=set(table):
                                    raise ValueError("custom token IDs need an authored probability migration")
                                pity=local.get("pity",{})
                                if not isinstance(pity,dict):raise ValueError("invalid local pity")
                                local["recruitment"]={**local.get("recruitment",{}),"rarity_probabilities":table}
                                local["pity"]={key:[rule[0],official["pity"][key][1]] for key,rule in pity.items() if key in official["pity"]}
                                path.write_text(json.dumps(local,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
                                print("Custom progression retained; official recruitment migrated:",path);continue
                            except (ValueError,TypeError,KeyError,AttributeError):
                                print("Custom recruitment needs manual comparison with upstream:",upstream)
                        print("Custom module file kept:",path,"; upstream version:",upstream);continue
                    # Keep customized graph files at their original path so existing profile
                    # mapping continues to work. Official incoming copy remains available.
                    if n.parts[0]=="workflows" and hashlib.sha256(current).hexdigest()!=baseline.get(rel):
                        upstream=path.with_name(path.stem+".upstream-"+stamp+path.suffix)
                        upstream.write_bytes(incoming);preserved.add(rel)
                        print("Custom workflow kept:",path,"; upstream version:",upstream);continue
            path.parent.mkdir(parents=True,exist_ok=True)
            with z.open(m) as src,path.open("wb") as dst:shutil.copyfileobj(src,dst)
        for rel,m in normalized:
            if rel!="workflows/workflow_profiles.json":continue
            path=safe_target(ROOT,rel);incoming=z.read(m)
            if path.exists():
                current=path.read_bytes()
                if current!=incoming:
                    history=ROOT/"backups"/"preserved-config"/rel
                    history=history.with_name(history.name+"."+stamp)
                    history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(current)
                    old=json.loads(current);new=json.loads(incoming)
                    custom_manifest=hashlib.sha256(current).hexdigest()!=baseline.get(rel)
                    for key,profile in old.items():
                        graph="workflows/"+str(profile.get("file",""))
                        if key not in new or graph in preserved or (custom_manifest and new[key]!=profile):
                            new[key]=profile
                    incoming=(json.dumps(new,indent=2)+"\n").encode()
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(incoming)


def update(a):
    confirm("Create private backup and rebuild using "+(str(a.release) if a.release else "the current source tree")+"?",a.yes)
    backup(restart=False)
    if a.release:overlay_release(a.release)
    # Update a pinned image tag only after the prior installation was backed up.
    # Read the installed source release rather than guessing from the ZIP name.
    version=re.search(r'^__version__\s*=\s*["\'](\d+\.\d+\.\d+)["\']', (ROOT/"backend/ud/__init__.py").read_text(encoding="utf-8"),re.M)
    if version and "WB_ENGINE_VERSION" in load_env():
        write_env({"WB_ENGINE_VERSION":version[1]})
    # Existing model cache and named volumes are not removed.
    compose("up","-d","--build","--wait","--wait-timeout","600")
    print("Update complete; prior source workflow files and rollback metadata are in backups/.")

def restore(a):
    source=Path(a.archive).resolve()
    confirm("Restore backup (overwrites current DB/media and backed-up module/workflow files; first creates a safety backup)?",a.yes)
    with zipfile.ZipFile(source) as z:
        entries=zip_entries(z)
        info=json.loads(z.read("backup.json"))
        if info.get("format")!=1 or "data.tar.gz" not in z.namelist():fail("Not a Worldbound backup.")
        if z.testzip():fail("Corrupt backup.")
        rollback_tag=info.get("rollback_image","")
        if a.rollback_image:
            if not re.fullmatch(r"worldbound-rpg-engine:rollback-[0-9tz]+",rollback_tag):fail("No valid local rollback image recorded.")
            run(["docker","image","inspect",rollback_tag],stdout=sp.DEVNULL)
        import tarfile
        with tempfile.TemporaryDirectory() as temp:
            data=Path(temp)/"data.tar.gz"
            with z.open("data.tar.gz") as src,data.open("wb") as dst:shutil.copyfileobj(src,dst)
            with tarfile.open(data) as t:
                for m in t.getmembers():
                    parts=PurePosixPath(m.name)
                    if parts.is_absolute() or ".." in parts.parts or not (m.isfile() or m.isdir()):fail("Unsafe database archive member.")
            backup(restart=False)
            # Replace backed-up files and DB/media; unrelated modules are not removed.
            for n,m in entries:
                if n.parts[0] not in ("modules","workflows"):continue
                dest=safe_target(ROOT,str(n));dest.parent.mkdir(parents=True,exist_ok=True)
                with z.open(m) as src,dest.open("wb") as dst:shutil.copyfileobj(src,dst)
            with data.open("rb") as src:
                code="import tarfile,sys,shutil,pathlib;p=pathlib.Path('/data');[(shutil.rmtree(x) if x.is_dir() and not x.is_symlink() else x.unlink()) for x in p.iterdir()];tarfile.open(fileobj=sys.stdin.buffer,mode='r|gz').extractall(p,filter='data');"
                # root is required to maintain volume ownership (tar preserves numeric uid using explicit filter below).
                compose("run","--rm","-T","--no-deps","--entrypoint","python","game","-c",code+"import os;[(os.chown(x,10001,10001)) for x in [p,*p.rglob('*')]]",stdin=src)
            write_env({k:v for k,v in info.get("deployment_settings",{}).items() if k in SAFE_ENV})
            if a.rollback_image:
                # Use existing tagged image without rebuilding it from updated source.
                version=rollback_tag.split(":",1)[1]
                write_env({"WB_ENGINE_VERSION":version})
                compose("up","-d","--no-build","--wait","--wait-timeout","600")
            else:compose("up","-d","--no-build","--wait","--wait-timeout","600")
    print("Restore complete. Models were not altered.")

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest="action",required=True)
    i=commands.add_parser("install")
    i.add_argument("--mode",choices=("complete","external","existing","mock"),default="mock")
    i.add_argument("--hardware",choices=HARDWARE)
    i.add_argument("--flux",choices=("flux-q4","flux-q6","flux-fp8"))
    i.add_argument("--llm",choices=("qwen-1.5b","qwen-7b-q4","qwen-7b-q6"))
    i.add_argument("--model-name",help="Existing-model mode only; custom image file basename")
    i.add_argument("--llm-name",help="Existing-model mode only; custom LLM basename or local model folder")
    i.add_argument("--models-dir",default=MODEL_ROOT)
    i.add_argument("--external-url",default="http://host.docker.internal:8188")
    i.add_argument("--yes",action="store_true");i.add_argument("--plan",action="store_true");i.add_argument("--no-test",action="store_true")
    i.add_argument("--timeout",type=int,default=900)
    commands.add_parser("start");commands.add_parser("stop")
    b=commands.add_parser("backup");b.add_argument("--destination")
    u=commands.add_parser("update");u.add_argument("--release");u.add_argument("--yes",action="store_true")
    r=commands.add_parser("restore");r.add_argument("archive");r.add_argument("--yes",action="store_true");r.add_argument("--rollback-image",action="store_true")
    d=commands.add_parser("doctor");d.add_argument("--mode",choices=("complete","existing","external","mock"),default=None)
    t=commands.add_parser("test");t.add_argument("--timeout",type=int,default=900)
    return p

def main():
    a=parser().parse_args()
    if a.action=="install":install(a)
    elif a.action=="start":compose("up","-d","--wait","--wait-timeout","600")
    elif a.action=="stop":compose("stop")
    elif a.action=="backup":backup(a.destination)
    elif a.action=="update":update(a)
    elif a.action=="restore":restore(a)
    elif a.action=="doctor":preflight(a.mode or load_env().get("WB_DEPLOY_MODE","external"),Path(load_env().get("WB_MODELS_DIR",MODEL_ROOT)))
    elif a.action=="test":integration(timeout=a.timeout)

if __name__=="__main__":
    try:main()
    except (DeploymentError,ValueError,OSError,zipfile.BadZipFile) as exc:print("Worldbound:",exc,file=sys.stderr);sys.exit(1)
    except KeyboardInterrupt:print("\nInterrupted. Model downloads can resume with the same command.",file=sys.stderr);sys.exit(130)
