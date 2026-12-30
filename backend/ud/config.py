import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.getenv("UD_DATA",str(ROOT/"data"))).resolve()
WORKFLOWS = Path(os.getenv("UD_WORKFLOWS",str(ROOT/"workflows"))).resolve()
CONTENT = Path(os.getenv("UD_CONTENT",str(ROOT/"content"))).resolve()
MODULES = Path(os.getenv("WB_MODULES",str(ROOT/"modules"))).resolve()
STATIC = Path(os.getenv("UD_STATIC",str(ROOT/"frontend/dist"))).resolve()
DATA.mkdir(parents=True,exist_ok=True)
MEDIA=DATA/"media"
MEDIA.mkdir(exist_ok=True)
def flag(key, default=False):
    return os.getenv(key, str(default)).lower() in ("true","1","yes")
