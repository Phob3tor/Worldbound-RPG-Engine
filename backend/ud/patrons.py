"""Optional, module-defined long-term character affinities. No client-controlled progress."""
from .content import read
import random

FLAT={"accuracy","evasion","crit","crit_damage","status_accuracy","status_resistance","resistance"}
MULT={"hp","attack","defense","initiative"}
CAPS={"accuracy":.99,"evasion":.45,"crit":.70,"crit_damage":2.5,"status_accuracy":.99,"status_resistance":.80,"resistance":.60}
def rules():return read("patrons",{"enabled":False})
def assign(state,overrides=None):
    cfg=rules()
    if not cfg.get("enabled"):return
    rows=cfg["patrons"]
    allowed={p["id"]:p for p in rows}
    explicit=(overrides or {}).get("patron_id")
    if explicit and explicit not in allowed:raise ValueError("Unknown patron")
    state["patron_id"]=explicit or random.Random(state["seed"]^0xA7E338).choice(rows)["id"]
    state["favor"]=0
def patron(state,cfg=None):
    cfg=rules() if cfg is None else cfg
    if not cfg.get("enabled"):return None
    return next((p for p in cfg["patrons"] if p["id"]==state.get("patron_id")),None)
def view(state):
    cfg=rules();p=patron(state,cfg)
    if not p:return None
    favor=max(0,min(cfg.get("max_favor",1000),int(state.get("favor",0))))
    tiers=cfg["tiers"];index=max(i for i,t in enumerate(tiers) if t["threshold"]<=favor)
    tier=tiers[index]
    return {"id":p["id"],"name":p["name"],"description":p["description"],"label":cfg.get("label","Patron"),
            "progress_label":cfg.get("progress_label","Favor"),"favor":favor,"max_favor":cfg.get("max_favor",1000),
            "tier":index+1,"tier_name":tier.get("name"),"next_threshold":tiers[index+1]["threshold"] if index+1<len(tiers) else None,
            "bonuses":{k:round(v*tier["multiplier"],4) for k,v in p.get("bonuses",{}).items()},
            "ability_id":p.get("ability_id"),"ability_threshold":p.get("ability_threshold",150),
            "ability_unlocked":bool(p.get("ability_id") in state.get("abilities",{}))}
def apply(stats,state):
    v=view(state)
    if not v:return
    for key,bonus in v["bonuses"].items():
        if key in MULT:stats[key]=round(stats[key]*(1+bonus))
        elif key in FLAT and key in stats:stats[key]=round(max(0,min(CAPS[key],stats[key]+bonus)),3)
def permits(state,ability):
    if ability.get("patrons") and state.get("patron_id") not in ability["patrons"]:return False
    return int(state.get("favor",0))>=ability.get("min_favor",0)
def unlock(state):
    p=patron(state)
    if not p or state.get("favor",0)<p.get("ability_threshold",150):return
    from .content import abilities
    from .rpg import ability_available
    id=p.get("ability_id")
    if id in abilities() and ability_available(state,abilities()[id]):
        state.setdefault("abilities",{}).setdefault(id,1)
def grant(state,amount):
    cfg=rules()
    if not cfg.get("enabled") or amount<=0:return 0
    if not patron(state,cfg):assign(state)
    old=int(state.get("favor",0));state["favor"]=min(cfg.get("max_favor",1000),old+max(0,int(amount)))
    unlock(state)
    return state["favor"]-old
def milestone(state,old_level):
    n=max(0,state["level"]//10-old_level//10)
    return grant(state,n*rules().get("points",{}).get("level_milestone",0))
def expedition(state):
    return grant(state,rules().get("points",{}).get("expedition",0))
def award(state,battle,win):
    cfg=rules()
    if not win or not cfg.get("enabled"):return 0
    if not patron(state,cfg):assign(state)
    mode=battle.get("mode")
    if mode=="training":return 0
    points=cfg.get("points",{})
    modekey="challenge" if mode in ("daily_boss","weekly_challenge","tower","bounty") else mode
    earned=points.get(modekey,points.get("win",6))
    from .custom_combat_rules import reward_scale
    return grant(state,reward_scale(battle,earned,"module_resources"))
def attach_synergies(team,units):
    from .synergies import STAT_CAPS
    cfg=rules()
    if not cfg.get("enabled"):return
    for p in cfg["patrons"]:
        bonus=p.get("synergy")
        if not bonus:continue
        members=[u for u in units if u.get("patron_id")==p["id"]]
        if len(members)<bonus.get("min_members",2):continue
        stat=bonus["stat"];actual={}
        for u in members:
            mods=team["modifiers"][u["id"]];previous=mods.get(stat,0)
            gain=min(bonus["power"],max(0,STAT_CAPS[stat]-previous))
            if gain:mods[stat]=round(previous+gain,6);actual[u["id"]]=round(gain,6)
        team["active"].append({"id":"patron_"+p["id"],"name":p["name"]+" communion","description":"Shared patron blessing","member_ids":[u["id"] for u in members],"faction":None,"effects":[{"type":"stat","stat":stat,"power":bonus["power"],"classes":[],"actual":actual}]})
def validate_state(state):
    cfg=rules()
    if "patron_id" not in state and "favor" not in state:return
    if not patron(state,cfg) or type(state.get("favor")) is not int or not 0<=state["favor"]<=cfg.get("max_favor",1000):
        raise ValueError("Invalid patron affinity or favor")
def validate(data):
    from .module_registry import require,number,keyed
    cfg=data.get("patrons",{})
    require(isinstance(cfg,dict),"Invalid patron configuration")
    if not cfg.get("enabled"):
        require(not any(a.get("patrons") or a.get("min_favor") for a in data.get("abilities",[])),"Patron restriction without enabled patron system")
        return
    rows=keyed(cfg["patrons"],"patrons");maximum=cfg.get("max_favor",1000);number(maximum,1,1000000,"favor maximum")
    require(type(maximum) is int,"Favor maximum must be integer")
    tiers=cfg.get("tiers")
    require(isinstance(tiers,list) and tiers and tiers[0]["threshold"]==0 and len(tiers)<=100,"Invalid favor tiers")
    last=-1
    for t in tiers:
        number(t["threshold"],0,maximum,"favor threshold")
        require(type(t["threshold"]) is int and t["threshold"]>last,"Favor thresholds must increase");last=t["threshold"]
        number(t["multiplier"],0,2,"favor multiplier")
    abilities={a["id"]:a for a in data["abilities"]}
    for p in rows.values():
        require(isinstance(p.get("description"),str),"Patron description missing")
        for k,v in p.get("bonuses",{}).items():
            require(k in MULT|FLAT,"Unknown patron bonus "+k);number(v,0,.15,"patron bonus")
        if p.get("synergy"):
            bonus=p["synergy"]
            require(bonus.get("stat") in {"attack","defense","initiative","status_accuracy","status_resistance","healing","crit","accuracy","evasion","resistance"},"Unknown patron synergy stat")
            number(bonus.get("power"),.001,.05,"patron synergy bonus")
            require(type(bonus.get("min_members",2)) is int and 2<=bonus.get("min_members",2)<=5,"Invalid patron synergy requirement")
        if p.get("ability_id"):
            require(p["ability_id"] in abilities,"Unknown patron ability")
            number(p.get("ability_threshold",150),0,maximum,"patron ability threshold")
    for a in abilities.values():
        require(set(a.get("patrons",[]))<=rows.keys(),"Unknown ability patron")
        number(a.get("min_favor",0),0,maximum,"minimum ability favor")
    for v in cfg.get("points",{}).values():
        number(v,0,10000,"favor award");require(type(v) is int,"Favor award must be integer")
