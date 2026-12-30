"""Request/task-local module content and optional user sandbox overrides."""
import json
from contextlib import contextmanager
from contextvars import ContextVar
from .config import CONTENT, MODULES
from .module_registry import DEFAULT_MODULE, content_for

from .character_rules import attribute_ids
class _AttributeIDs:
    def __iter__(self):return iter(attribute_ids())
    def __contains__(self,key):return key in attribute_ids()
    def __len__(self):return len(attribute_ids())
    def __getitem__(self,key):return attribute_ids()[key]
ATTRS=_AttributeIDs()
_DEFAULT_DAMAGE=("melee","ballistic","fire","explosive","chemical","technology","psychological")
module_context=ContextVar("active_module",default=DEFAULT_MODULE)
pack_context=ContextVar("content_pack",default={})
def active_module_id():return module_context.get()
def module_path(module_id=None):return MODULES/(module_id or active_module_id())
def current_pack():return pack_context.get()
@contextmanager
def module_scope(module_id,pack=None):
    token=module_context.set(module_id)
    pt=pack_context.set({} if pack is None else pack)
    try:yield
    finally:
        pack_context.reset(pt)
        module_context.reset(token)

def _disk_read(name,default=None):
    try:return content_for(active_module_id(),name)
    except KeyError:
        # Legacy fixture/recovery support only when no module is installed.
        # A non-default module never silently inherits another world's data.
        if active_module_id()==DEFAULT_MODULE and not (module_path()/ "manifest.json").exists():
            f=CONTENT/(name+".json")
            if f.is_file():
                if f.stat().st_size>8*1024*1024:raise ValueError("Content file too large")
                return json.loads(f.read_text())
        if default is not None:return default
        raise

def read(name,default=None):
    if name in pack_context.get():return pack_context.get()[name]
    return _disk_read(name,default)

class ModuleValue:
    """Compatibility facade for imported constants; resolve in the active context."""
    def __init__(self,name,key=None,fallback=None):self.name=name;self.key=key;self.fallback=fallback
    def resolve(self):
        value=read(self.name,self.fallback)
        return value if self.key is None else value[self.key]
    def __getitem__(self,k):return self.resolve()[k]
    def __iter__(self):return iter(self.resolve())
    def __len__(self):return len(self.resolve())
    def __contains__(self,k):return k in self.resolve()
    def __bool__(self):return bool(self.resolve())
    def __repr__(self):return repr(self.resolve())
    def __eq__(self,v):return self.resolve()==v
    def get(self,*a):return self.resolve().get(*a)
    def items(self):return self.resolve().items()
    def keys(self):return self.resolve().keys()
    def values(self):return self.resolve().values()
    def index(self,*a):return self.resolve().index(*a)
    def __add__(self,v):return self.resolve()+v
    def __radd__(self,v):return v+self.resolve()
    def __copy__(self):return self.resolve()
    def __deepcopy__(self,memo):return self.resolve()

def module_value(name,key=None):return ModuleValue(name,key)
DAMAGE=ModuleValue("damage_types",fallback=_DEFAULT_DAMAGE)
def ranks():return {int(r["rank"]):r for r in read("rarity")}
def classes():return {c["id"]:c for c in read("classes")}
def abilities():return {a["id"]:a for a in read("abilities",[])}
def settings():return read("balancing")

def max_rank():return max(ranks())
def max_level():return max(x["max_level"] for x in ranks().values())
