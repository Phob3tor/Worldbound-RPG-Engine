"""Reproducibly package the full release, overlay, module and modding template.

Run from source checkout after verification; never includes local runtime or
generated data. The overlay contains changed and new source files relative to
the 1.0.0 baseline, with paths relative to the installed project root.
"""
from pathlib import Path
import subprocess,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode().splitlines()
def safe(rel):
    p=Path(rel)
    return not p.is_absolute() and '..' not in p.parts and not set(p.parts)&{'.git','.venv','data','node_modules','dist','__pycache__','.browsers','test-output','generated','.env'} and (ROOT/p).is_file()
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
update=set(git('diff','--name-only','worldbound-v1.0.0'))|set(git('ls-files','--others','--exclude-standard'))
removed=sorted(p for p in update if not (ROOT/p).exists())
if removed:raise RuntimeError('Explicit removal plan required: '+repr(removed))
update=sorted(p for p in update if safe(p))
write('Worldbound-RPG-Engine-v1.1.0.zip',all_files,'Worldbound-RPG-Engine-v1.1.0/')
write('Worldbound-RPG-Engine-Update-v1.0.x-to-v1.1.0.zip',update,extras={'UPDATE-README.md':(ROOT/'docs/UPDATE-1.1.de.md').read_text()})
for archive_name,base in [('Worldbound-Arena-of-Empires-v1.0.0.zip','modules/arena-of-empires/'),('Worldbound-Module-Template-v1.1.0.zip','module-template/lantern-frontier/')]:
    target=OUT/archive_name
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in all_files:
            if p.startswith(base):z.write(ROOT/p,base.split('/')[1]+'/'+p[len(base):])
        z.writestr('README-INSTALL.md','Copy the contained module folder into the engine modules directory. Worldbound RPG Engine 1.1.x required. Restart the game service. The template is an example, not a full campaign.\n')
    with zipfile.ZipFile(target) as f:assert f.testzip() is None
    print(archive_name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
