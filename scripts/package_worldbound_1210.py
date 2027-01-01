"""Package v1.21.0 against the original shipped v1.20.0 cumulative source archive.

No runtime data, generated art, model files, secrets or user saves are included.
The update overlay contains changed and added files only; any missing baseline
file aborts, because overlay archives cannot safely delete installed files.
"""
from pathlib import Path
import subprocess, zipfile, hashlib, sys, stat

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT.parent
OUT.mkdir(parents=True,exist_ok=True)
OLD=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/"Worldbound-RPG-Engine-v1.20.0.zip"
BAD_DIRS={".git",".venv","data","node_modules","dist","__pycache__",".browsers","test-output","generated",".env","models","deployment-data","backups",".cache",".pytest_cache"}
BAD_SUFFIX={".gguf",".safetensors",".ckpt",".pt",".pth",".bin",".sqlite3",".token",".part"}
def safe(rel):
    p=Path(rel)
    return (not p.is_absolute() and ".." not in p.parts and not set(p.parts)&BAD_DIRS
            and p.suffix.lower() not in BAD_SUFFIX and (ROOT/p).is_file()
            and not (ROOT/p).is_symlink())
def archive_member(name):
    info=zipfile.ZipInfo(name)
    info.create_system=3
    info.external_attr=(stat.S_IFREG | (0o755 if name.endswith(".sh") else 0o644)) << 16
    info.compress_type=zipfile.ZIP_DEFLATED
    return info
def report(target):
    with zipfile.ZipFile(target) as f:
        assert f.testzip() is None
        assert all(stat.S_IMODE(i.external_attr >> 16) == (0o755 if i.filename.endswith(".sh") else 0o644) for i in f.infolist())
        assert all(not set(Path(n).parts)&BAD_DIRS for n in f.namelist())
        assert len(f.namelist())==len(set(f.namelist()))
    print(target.name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
def write(name,paths,prefix="",extras=None,strip=""):
    target=OUT/name
    with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for path in sorted(set(paths)):
            if not safe(path):raise RuntimeError("Unexpected archive member: "+path)
            if strip and not path.startswith(strip):raise RuntimeError("Wrong path prefix: "+path)
            z.writestr(archive_member(prefix+path[len(strip):]), source[path], compresslevel=9)
        for key,value in (extras or {}).items():z.writestr(archive_member(key),value,compresslevel=9)
    report(target)
all_files=sorted(set(subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard"],cwd=ROOT).decode().splitlines()))
all_files=[p for p in all_files if safe(p)]
# Freeze byte content once, so every archive uses the exact same source snapshot.
source={p:(ROOT/p).read_bytes() for p in all_files}
with zipfile.ZipFile(OLD) as z:
    prefix="Worldbound-RPG-Engine-v1.20.0/"
    baseline={p[len(prefix):]:z.read(p) for p in z.namelist() if p.startswith(prefix) and not p.endswith("/")}
    assert len(baseline)>700,"Wrong baseline"
    removed=sorted(set(baseline)-set(all_files))
    if removed:raise RuntimeError("Explicit removal plan required: "+repr(removed))
    updated=[p for p in all_files if p not in baseline or source[p]!=baseline[p]]
assert "modules/neon_divide/manifest.json" in all_files
assert "deployment/manage.py" in all_files
write("Worldbound-RPG-Engine-v1.21.0.zip",all_files,"Worldbound-RPG-Engine-v1.21.0/")
write("Worldbound-RPG-Engine-Update-v1.20.x-to-v1.21.0.zip",updated,extras={"UPDATE-README.md":(ROOT/"docs/UPDATE-1.21.de.md").read_text().replace("(MIGRATION.de.md)","(docs/MIGRATION.de.md)")})
for archive,base in [("Worldbound-Module-Template-v1.21.0.zip","module-template/lantern-frontier/")]:
    write(archive,[p for p in all_files if p.startswith(base)],prefix=base.split("/")[1]+"/",strip=base,extras={"README-INSTALL.md":"Copy the contained module folder into the engine modules directory. Worldbound RPG Engine 1.21.x required. Restart the game service. Existing accounts remain unchanged.\n",**({"README.de.md":(ROOT/"module-template/README.de.md").read_text()} if base.startswith("module-template/") else {})})
# Include only changed prior-world source files (never generated assets).
old_modules=[p for p in updated if p.startswith("modules/")]
write("Worldbound-Updated-Modules-v1.21.0.zip",old_modules,extras={"README-INSTALL.md":"This is a source-only overlay for four official world themes. Only contrast corrections, no gameplay or prompt changes. Apply together with engine 1.21.0; existing generated artwork stays unchanged. Full source is in the Complete ZIP.\n"})
write("Worldbound-Documentation-v1.21.0.zip",[p for p in all_files if p.startswith("docs/")]+["README.md","CHANGELOG.md","CONTRIBUTING.md","module-template/README.de.md"])
# Deployment version metadata and the previous-module checksum manifest are updated. Include an
# optional standalone overlay without touching Comfy's CUDA image version.
deployment=[p for p in all_files if p.startswith(("deployment/","docs/DEPLOYMENT","docs/INSTALLATION","docs/COMFYUI")) or p in ("docker-compose.yml","Dockerfile",".env.example","requirements.txt","README.md","CHANGELOG.md") or p.startswith(("comfy_custom_nodes/","workflows/")) or p in ("install.sh","install.ps1","start.sh","start.ps1","stop.sh","stop.ps1","update.sh","update.ps1","backup.sh","backup.ps1","restore.sh","restore.ps1","doctor.sh","doctor.ps1","test.sh","test.ps1","scripts/deployment_integration.py","tests/test_deployment.py")]
write("Worldbound-Deployment-v1.21.0.zip",deployment,extras={"README-DEPLOYMENT.md":"Engine version and migration metadata updated; no CUDA model or custom node changes. For an existing managed installation use the engine update, retaining .env and your models. If WB_ENGINE_VERSION is pinned in .env, change it to 1.21.0.\n"})
# Verify overlay reconstructs the exact complete source package.
with zipfile.ZipFile(OUT/"Worldbound-RPG-Engine-Update-v1.20.x-to-v1.21.0.zip") as overlay, zipfile.ZipFile(OUT/"Worldbound-RPG-Engine-v1.21.0.zip") as full:
    combined={**baseline,**{n:overlay.read(n) for n in overlay.namelist() if n!="UPDATE-README.md"}}
    pfx="Worldbound-RPG-Engine-v1.21.0/"
    target={n[len(pfx):]:full.read(n) for n in full.namelist()}
    if combined!=target:raise RuntimeError("Update overlay is not identical to full ZIP")
    # All previous worlds retain their gameplay data. Only explicitly audited UI theme contrast documents may have changed.
    legacy_modules=[n for n in baseline if n.startswith("modules/")]
    altered=[n for n in legacy_modules if target.get(n)!=baseline[n]]
    allowed={"config/theme.json"}
    unexpected=[n for n in altered if "/".join(n.split("/")[2:]) not in allowed]
    if unexpected:raise RuntimeError("Unexpected edits to prior modules: "+repr(unexpected))
    added=[n for n in target if n.startswith("modules/") and n not in baseline]
    if added:raise RuntimeError("Unexpected new module files: "+repr(added))
    print("PASS 21 unchanged world gameplay definitions; deliberately revised contrast-only themes:",len(altered),"new module source files:",len(added))
    assert len([n for n in target if n.startswith("modules/") and n.endswith("/manifest.json") ])==21
    for name in target:
        if name.startswith("workflows/") and name in baseline:assert target[name]==baseline[name],name+" changed unexpectedly"
print("PASS overlay reconstruction, twenty-one modules, unchanged existing workflows")
print("Update source files:",len(updated),"Full source files:",len(all_files))
