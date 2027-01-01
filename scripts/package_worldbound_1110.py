"""Package v1.11.0 against the original shipped v1.10.0 (without hotfixes) source archive.

No runtime data, generated art, model files, secrets or user saves are included.
The update overlay contains changed and added files only; any missing baseline
file aborts, because overlay archives cannot safely delete installed files.
"""
from pathlib import Path
import subprocess, zipfile, hashlib, sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent
OLD=Path(sys.argv[1]) if len(sys.argv)>1 else OUT/"Worldbound-RPG-Engine-v1.10.0.zip"
BAD_DIRS={".git",".venv","data","node_modules","dist","__pycache__",".browsers","test-output","generated",".env","models","deployment-data","backups",".cache",".pytest_cache"}
BAD_SUFFIX={".gguf",".safetensors",".ckpt",".pt",".pth",".bin",".sqlite3",".token",".part"}
def safe(rel):
    p=Path(rel)
    return (not p.is_absolute() and ".." not in p.parts and not set(p.parts)&BAD_DIRS
            and p.suffix.lower() not in BAD_SUFFIX and (ROOT/p).is_file()
            and not (ROOT/p).is_symlink())
def report(target):
    with zipfile.ZipFile(target) as f:
        assert f.testzip() is None
        assert all(not set(Path(n).parts)&BAD_DIRS for n in f.namelist())
        assert len(f.namelist())==len(set(f.namelist()))
    print(target.name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
def write(name,paths,prefix="",extras=None,strip=""):
    target=OUT/name
    with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for path in sorted(set(paths)):
            if not safe(path):raise RuntimeError("Unexpected archive member: "+path)
            if strip and not path.startswith(strip):raise RuntimeError("Wrong path prefix: "+path)
            z.write(ROOT/path,prefix+path[len(strip):])
        for key,value in (extras or {}).items():z.writestr(key,value)
    report(target)
all_files=sorted(set(subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard"],cwd=ROOT).decode().splitlines()))
all_files=[p for p in all_files if safe(p)]
with zipfile.ZipFile(OLD) as z:
    prefix="Worldbound-RPG-Engine-v1.10.0/"
    baseline={p[len(prefix):]:z.read(p) for p in z.namelist() if p.startswith(prefix) and not p.endswith("/")}
    assert len(baseline)>700,"Wrong baseline"
    removed=sorted(set(baseline)-set(all_files))
    if removed:raise RuntimeError("Explicit removal plan required: "+repr(removed))
    updated=[p for p in all_files if p not in baseline or (ROOT/p).read_bytes()!=baseline[p]]
assert "modules/the-dreaming/manifest.json" in all_files
assert "deployment/manage.py" in all_files
write("Worldbound-RPG-Engine-v1.11.0.zip",all_files,"Worldbound-RPG-Engine-v1.11.0/")
write("Worldbound-RPG-Engine-Update-v1.10.x-to-v1.11.0.zip",updated,extras={"UPDATE-README.md":(ROOT/"docs/UPDATE-1.11.de.md").read_text().replace("(MIGRATION.de.md)","(docs/MIGRATION.de.md)")})
for archive,base in [("Worldbound-The-Dreaming-v1.0.0.zip","modules/the-dreaming/"),("Worldbound-Module-Template-v1.11.0.zip","module-template/lantern-frontier/")]:
    write(archive,[p for p in all_files if p.startswith(base)],prefix=base.split("/")[1]+"/",strip=base,extras={"README-INSTALL.md":"Copy the contained module folder into the engine modules directory. Worldbound RPG Engine 1.11.x required. Restart the game service. Existing accounts remain unchanged.\n",**({"README.de.md":(ROOT/"module-template/README.de.md").read_text()} if base.startswith("module-template/") else {})})
old_modules=[p for p in updated if p.startswith("modules/") and not p.startswith("modules/the-dreaming/")]
# Include complete current source definitions of the twelve existing modules,
# not generated assets. This file complements the engine update.
old_modules=[p for p in all_files if p.startswith("modules/") and not p.startswith("modules/the-dreaming/")]
write("Worldbound-Updated-Modules-v1.11.0.zip",old_modules,extras={"README-INSTALL.md":"Overlay only into Worldbound 1.11. Keep shared generated assets and personal changes. Back up your modules, review locally edited definitions, then restart service.\n"})
write("Worldbound-Documentation-v1.11.0.zip",[p for p in all_files if p.startswith("docs/")]+["README.md","CHANGELOG.md","CONTRIBUTING.md","module-template/README.de.md"])
# The only intended deployment edits are engine-version metadata. Include an
# optional standalone overlay without touching Comfy's CUDA image version.
deployment=[p for p in all_files if p.startswith(("deployment/","docs/DEPLOYMENT","docs/INSTALLATION","docs/COMFYUI")) or p in ("docker-compose.yml","Dockerfile",".env.example","requirements.txt","README.md","CHANGELOG.md") or p.startswith(("comfy_custom_nodes/","workflows/")) or p in ("install.sh","install.ps1","start.sh","start.ps1","stop.sh","stop.ps1","update.sh","update.ps1","backup.sh","backup.ps1","restore.sh","restore.ps1","doctor.sh","doctor.ps1","test.sh","test.ps1","scripts/deployment_integration.py","tests/test_deployment.py")]
write("Worldbound-Deployment-v1.11.0.zip",deployment,extras={"README-DEPLOYMENT.md":"Engine version updated and all 1.10 hotfixes included; no CUDA model changes. For an existing managed installation use the engine update, retaining .env and your models. If WB_ENGINE_VERSION is pinned in .env, change it to 1.11.0.\n"})
# Verify overlay reconstructs the exact complete source package.
with zipfile.ZipFile(OUT/"Worldbound-RPG-Engine-Update-v1.10.x-to-v1.11.0.zip") as overlay, zipfile.ZipFile(OUT/"Worldbound-RPG-Engine-v1.11.0.zip") as full:
    combined={**baseline,**{n:overlay.read(n) for n in overlay.namelist() if n!="UPDATE-README.md"}}
    pfx="Worldbound-RPG-Engine-v1.11.0/"
    target={n[len(pfx):]:full.read(n) for n in full.namelist()}
    if combined!=target:raise RuntimeError("Update overlay is not identical to full ZIP")
    hotfix=OUT/"Worldbound-RPG-Engine-v1.10.0-All-Hotfixes.zip"
    if hotfix.is_file():
        with zipfile.ZipFile(hotfix) as h:
            prev={n[len(prefix):]:h.read(n) for n in h.namelist() if n.startswith(prefix) and not n.endswith("/")}
        assert {**prev,**{n:overlay.read(n) for n in overlay.namelist() if n!="UPDATE-README.md"}}==target, "Hotfix overlay mismatch"
        print("PASS cumulative 1.10 hotfix overlay reconstructs full source")
    assert len([n for n in target if n.startswith("modules/") and n.endswith("/manifest.json")])==13
    for name in target:
        if name.startswith("workflows/") and name in baseline:assert target[name]==baseline[name],name+" changed unexpectedly"
print("PASS overlay reconstruction, thirteen modules, unchanged existing workflows")
print("Update source files:",len(updated),"Full source files:",len(all_files))
