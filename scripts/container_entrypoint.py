"""Prepare the designated shared cache directories, then run as unprivileged game user."""
import os
from pathlib import Path
import stat
import sys

def prepare(root: Path):
    # Never follow links or change content, workflows or bundled artwork.
    if not root.is_dir():return
    for module in root.iterdir():
        if not module.is_dir() or module.is_symlink() or not (module/"manifest.json").is_file():continue
        assets=module/"assets"
        if assets.is_symlink():continue
        try:
            assets.mkdir(exist_ok=True)
            generated=assets/"generated"
            if generated.is_symlink():continue
            generated.mkdir(exist_ok=True)
            gid=assets.stat().st_gid
            for p in (generated,*generated.rglob("*")):
                if p.is_symlink() or not p.resolve().is_relative_to(generated.resolve()):continue
                if p.is_dir():
                    os.chown(p,10001,gid);os.chmod(p,0o2775)
                elif p.is_file():
                    os.chown(p,10001,gid);os.chmod(p,0o664)
        except OSError as exc:
            print(f"Warning: cannot prepare shared assets for {module.name}: {exc}",file=sys.stderr)

if os.geteuid()==0:
    prepare(Path(os.getenv("WB_MODULES","/app/modules")))
    os.setgroups([]);os.setgid(10001);os.setuid(10001)
os.umask(0o002)
os.execvp(sys.argv[1], sys.argv[1:])
