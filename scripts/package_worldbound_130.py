"""Reproducibly package the full release, overlay, module and modding template.

Run from source checkout after verification; never includes local runtime or
generated data. The overlay contains changed and new source files relative to
the 1.2.0 baseline, with paths relative to the installed project root.
"""
from pathlib import Path
import subprocess,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode().splitlines()
def safe(rel):
    p=Path(rel)
    return not p.is_absolute() and '..' not in p.parts and not set(p.parts)&{'.git','.venv','data','node_modules','dist','__pycache__','.browsers','test-output','generated','.env','models','deployment-data','backups','.cache'} and p.suffix.lower() not in {'.gguf','.safetensors','.ckpt','.pt','.pth','.bin','.sqlite3','.token','.part'} and (ROOT/p).is_file()
def write(name,paths,prefix='',extras=None):
    target=OUT/name
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for path in sorted(set(paths)):
            if not safe(path):raise RuntimeError('Unexpected archive member: '+path)
            archive.write(ROOT/path,prefix+path)
        for key,value in (extras or {}).items():archive.writestr(key,value)
    with zipfile.ZipFile(target) as f:assert f.testzip() is None
    print(name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
all_files=sorted(set(git('ls-files','--cached','--others','--exclude-standard')))
all_files=[p for p in all_files if safe(p)]
assert 'modules/legends-of-olympus/manifest.json' in all_files
assert 'deployment/manage.py' in all_files
update=set(git('diff','--name-only','worldbound-v1.2.0'))|set(git('ls-files','--others','--exclude-standard'))
removed=sorted(p for p in update if not (ROOT/p).exists())
if removed:raise RuntimeError('Explicit removal plan required: '+repr(removed))
update=sorted(p for p in update if safe(p))
write('Worldbound-RPG-Engine-v1.3.0.zip',all_files,'Worldbound-RPG-Engine-v1.3.0/')
write('Worldbound-RPG-Engine-Update-v1.2.x-to-v1.3.0.zip',update,extras={'UPDATE-README.md':(ROOT/'docs/UPDATE-1.3.de.md').read_text().replace('(MIGRATION.de.md)','(docs/MIGRATION.de.md)').replace('(INSTALLATION.de.md)','(docs/INSTALLATION.de.md)')})
for archive_name,base in [('Worldbound-Legends-of-Olympus-v1.0.0.zip','modules/legends-of-olympus/'),('Worldbound-Module-Template-v1.3.0.zip','module-template/lantern-frontier/')]:
    target=OUT/archive_name
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in all_files:
            if p.startswith(base):z.write(ROOT/p,base.split('/')[1]+'/'+p[len(base):])
        z.writestr('README-INSTALL.md','Copy the contained module folder into the engine modules directory. Worldbound RPG Engine 1.3.x required. Restart the game service. The template is an example, not a full campaign.\n')
    with zipfile.ZipFile(target) as f:assert f.testzip() is None
    print(archive_name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())

module_paths=[p for p in all_files if p.startswith(("modules/underworld-dynasty/","modules/modern-horror/","modules/arena-of-empires/","modules/arcane-realms/"))]
write("Worldbound-Updated-Modules-v1.3.0.zip",module_paths,extras={"README-INSTALL.md":"Overlay only into Worldbound 1.3; keep shared generated assets and personal changes. Restart service.\n"})
write("Worldbound-Documentation-v1.3.0.zip",[p for p in all_files if p.startswith('docs/')]+['README.md','CHANGELOG.md','CONTRIBUTING.md','module-template/README.de.md'])

deployment_paths=[p for p in all_files if p.startswith(("deployment/","docs/DEPLOYMENT","docs/INSTALLATION","docs/COMFYUI")) or p in ("docker-compose.yml","Dockerfile",".env.example","requirements.txt","README.md","CHANGELOG.md") or p.startswith("comfy_custom_nodes/") or p.startswith("workflows/") or p.split("/")[0] in ("install.sh","install.ps1","start.sh","start.ps1","stop.sh","stop.ps1","update.sh","update.ps1","backup.sh","backup.ps1","restore.sh","restore.ps1","diagnose.sh","diagnose.ps1","doctor.sh","doctor.ps1","test.sh","test.ps1") or p in ("scripts/deployment_integration.py","tests/test_deployment.py")]
write("Worldbound-Deployment-v1.3.0.zip",deployment_paths,extras={"README-DEPLOYMENT.md":"Overlay in Worldbound Engine 1.3.0; the complete engine release already contains these files. No models included. See docs.\n"})
