"""Optional per-character renown earned only from settled fights; cosmetic titles."""
from .content import read
def rules():return read("fame",{"enabled":False})
def view(state):
    cfg=rules()
    if not cfg.get("enabled"):return None
    points=min(cfg.get("maximum",1000000),max(0,int(state.get("fame",0))))
    tiers=cfg["tiers"];idx=max(i for i,t in enumerate(tiers) if points>=t["threshold"])
    return {"points":points,"tier":tiers[idx],"next_threshold":tiers[idx+1]["threshold"] if idx+1<len(tiers) else None}
def award(state,record,battle,win):
    cfg=rules()
    if not cfg.get("enabled"):return 0
    points=cfg.get("points",{})
    earned=points.get("win",6) if win else points.get("participation",1)
    if win:
        enemy=battle.get("enemy_params",{});earned+=min(points.get("difficulty_cap",5),max(0,enemy.get("rank",1)-state["rank"])*2)
        earned+=min(points.get("performance_cap",4),int(record.get("damage",0))//max(1,points.get("damage_divisor",500))+int(record.get("healing",0))//max(1,points.get("healing_divisor",350)))
        earned+=min(points.get("kill_cap",2),record.get("kills",0))
    from .custom_combat_rules import reward_scale
    earned=reward_scale(battle,earned,"module_resources")
    old=int(state.get("fame",0));state["fame"]=min(cfg.get("maximum",1000000),old+max(0,earned))
    return state["fame"]-old
def validate(data):
    from .module_registry import require,number,ID
    cfg=data.get("fame",{})
    require(isinstance(cfg,dict),"Invalid fame configuration")
    if not cfg.get("enabled"):return
    tiers=cfg.get("tiers");require(isinstance(tiers,list) and 1<=len(tiers)<=100,"Invalid fame tiers")
    ids=set();last=-1
    for t in tiers:
        require(ID.fullmatch(t["id"]) and t["id"] not in ids and isinstance(t.get("name"),str),"Invalid fame tier")
        ids.add(t["id"]);number(t["threshold"],0,1000000,"fame threshold");require(t["threshold"]>last,"Fame thresholds must increase");last=t["threshold"]
    require(tiers[0]["threshold"]==0,"Fame starts at zero")
    number(cfg.get("maximum",1000000),last,1000000,"fame maximum")
    for k,v in cfg.get("points",{}).items():number(v,0,10000,"fame rule "+k)
