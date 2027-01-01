"""Declarative, active-module encounter/reward rules shared by every account."""
from .content import read
from collections.abc import Mapping, Sequence

def rule(*path):
    value=read("world_rules")
    for key in path:value=value[key]
    return value

def default_scene():
    return rule("default_scene")

class RuleMap(Mapping):
    """Lazy read-only mapping for historic API imports."""
    def __init__(self,*path):self.path=path
    def __getitem__(self,k):return rule(*self.path)[k]
    def __iter__(self):return iter(rule(*self.path))
    def __len__(self):return len(rule(*self.path))

class RuleList(Sequence):
    """Lazy read-only sequence for historic API imports."""
    def __init__(self,*path):self.path=path
    def __getitem__(self,i):return rule(*self.path)[i]
    def __iter__(self):return iter(rule(*self.path))
    def __len__(self):return len(rule(*self.path))


def scene_condition(scene,legacy=True):
    """Snapshot an optional opening environment effect for an authoritative scene."""
    from .environment_hazards import condition as environment_condition
    from .anatomy import habitat_condition
    habitat=habitat_condition(scene)
    hazard=environment_condition(scene)
    if hazard:return {**hazard,**(habitat or {})}
    condition=read("world_rules",{}).get("scene_conditions",{}).get(scene) if legacy else None
    if condition:return dict(condition,scene=scene,**{k:v for k,v in (habitat or {}).items() if k!="scene"})
    if read("world_rules",{}).get("time_states",{}).get("enabled") or read("combat_rules",{}).get("encounter"):return habitat or {"scene":scene}
    return habitat

def attach_scene_condition(state,condition):
    """Apply one symmetric, bounded status before initiative and the first action.
    No extra random draw, hidden multiplier or fame-based advantage.
    """
    if not condition:return state
    if condition.get("environment_version")==1:
        from .environment_hazards import attach
        from .combat import log
        return attach(state,condition,log)
    import copy
    status=condition.get("status")
    if status not in state["statuses"]:return state
    state["scene_condition"]=copy.deepcopy(condition)
    for u in state["units"]:
        existing=next((x for x in u["effects"] if x["id"]==status),None)
        if existing:existing["turns"]=max(existing["turns"],condition["duration"])
        else:u["effects"].append({"id":status,"turns":condition["duration"],"stacks":1,"source":u["id"]})
    e={"kind":"scene_condition","round":1,"name":condition["name"],"description":condition["description"],"status":status,
       "targets":[u["id"] for u in state["units"]]}
    state["log"].append(e);state["last_events"].append(e)
    return state
