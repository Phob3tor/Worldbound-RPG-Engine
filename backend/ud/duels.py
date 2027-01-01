"""Optional tactical one-on-one battles using the same persisted combat engine."""
import copy
from .combat_resources import require,integer
from .content import read

STAGES=["preparation","observation","decision","resolution","recovery"]
ACTIONS={
    "duel_focus":("Focus","self",1,"Prepare a bounded accuracy and attack bonus for the next offensive action."),
    "duel_wait":("Observe","self",0,"Restore one AP and neutralize an opposing feint; no direct damage."),
    "duel_feint":("Feint","enemy",1,"Remove the opponent's guard; prepare an accuracy bonus."),
    "duel_guard":("Guard","self",1,"Reduce the next incoming damaging action."),
    "duel_recover":("Recover resolve","self",1,"Restore resolve and reduce dread, or clear a negative effect when those pools are absent."),
    "duel_dispel":("Neutralize","enemy",2,"Remove the opponent's prepared stance and one positive status."),
}
def rules():return read("world_rules",{}).get("duels",{})
def enabled():return rules().get("enabled") is True
def validate(data):
    from .campaign_conditions import validate as validate_conditions
    validate_conditions(data)
    raw=data.get("world_rules",{}).get("duels",{})
    require(isinstance(raw,dict) and type(raw.get("enabled",False)) is bool,"Invalid duel rules")
    if not raw.get("enabled"):return
    for field in ("bounty_slots","weekly_slots"):
        require(isinstance(raw.get(field,[]),list) and len(raw.get(field,[]))<=10 and all(isinstance(v,str) and v for v in raw.get(field,[])),"Invalid duel encounter slots")
    require(set(raw.get("bounty_slots",[]))<={"street","veteran","legendary"} and set(raw.get("weekly_slots",[]))<={"limited","allegiance"},"Unknown duel reward slot")
    for b in data.get("bosses",[]):
        require(type(b.get("duel",False)) is bool and isinstance(b.get("duel_tiers",[]),list) and set(b.get("duel_tiers",[]))<={"street","elite","legendary"},"Invalid boss duel flag")
    def compatible_restriction(r):
        return r.get("min_faction",0)<=1 and r.get("min_distinct_factions",0)<=1 and len(r.get("required_classes",[]))<=1
    weekly=data.get("world_rules",{}).get("challenges",{}).get("weekly",{})
    for slot in raw.get("weekly_slots",[]):
        require(compatible_restriction(weekly.get(slot,{}).get("restriction",{})) and all(compatible_restriction(v.get("restriction",{})) for v in weekly.get("rotations",{}).get(slot,[])),"Duel weekly restriction requires multiple participants")
    for ch in data.get("campaign",[]):
        for mission in ch.get("missions",[]):
            if mission.get("duel"):require(mission.get("size")==1,"Duel campaign encounter must contain one opponent")

def setup(s,log):
    require(enabled(),"Duel mode is not enabled")
    require(len(s["units"])==2 and {u["side"] for u in s["units"]}=={"A","B"},"Duel requires exactly one participant per side")
    s["duel"]={"enabled":True,"phase":"preparation","round":1,"stages":list(STAGES),"stances":{u["id"]:{"focus":0,"guard":0,"feint":0} for u in s["units"]},"last_resolution":None}
    for id,(name,target,ap,desc) in ACTIONS.items():
        s["abilities"][id]={"id":id,"name":name,"description":desc,"category":"support","target":target,"ap":ap,"cooldown":1,"accuracy":1.,"critical":False,"effects":[],"animation":"focus","duel_action":True}
    phase(s,"preparation",log)
def phase(s,value,log,actor=None):
    if not s.get("duel"):return
    d=s["duel"];d.update(phase=value,round=s["round"])
    log(s,"duel_phase",actor,phase=value)
def observe(s,u,log):
    if not s.get("duel"):return
    phase(s,"observation",log,u["id"]);phase(s,"decision",log,u["id"])
def stance(s,u):return s.get("duel",{}).get("stances",{}).get(u["id"],{})
def mods(s,u):
    d=stance(s,u)
    if not d:return {}
    stats=u.get("stats",{});acc=max(0,min(1,stats.get("accuracy",.8)));defense=max(0,stats.get("defense",0));initiative=max(0,stats.get("initiative",0));evasion=max(0,min(.3,stats.get("evasion",0)))
    return {"accuracy":min(.16,(.05+.06*acc)*d["focus"]+(.05+.1*evasion)*d["feint"]),"attack":(.08+.04*initiative/(100+initiative))*d["focus"],"damage_taken":-(.10+.08*defense/(100+defense))*d["guard"]}
def legal(s,u,a):
    if not s.get("duel"):return True
    if any(e.get("op") in ("summon","revive","extra_action") for e in a.get("effects",[])):return False
    if a["id"]=="duel_focus" and stance(s,u).get("focus"):return False
    if a["id"]=="duel_guard" and stance(s,u).get("guard"):return False
    if a["id"]=="duel_feint" and stance(s,u).get("feint"):return False
    return True
def resolve(s,u,t,id,log):
    from .combat_resources import change,event
    d=stance(s,u);other=stance(s,t)
    if id=="duel_focus":d["focus"]=1
    elif id=="duel_guard":d["guard"]=1
    elif id=="duel_feint":other["guard"]=0;d["feint"]=1
    elif id=="duel_wait":
        u["ap"]=min(5,u["ap"]+1)
        for opponent in s["units"]:
            if opponent["side"]!=u["side"]:stance(s,opponent)["feint"]=0
    elif id=="duel_recover":
        pressure=s.get("resource_pressure",{})
        if pressure:
            for k,delta in (("resolve",2),("dread",-3)):
                r=pressure[k];event(s,u,u,r,change(u,r,delta),log)
        else:
            neg=next((x for x in u["effects"] if s["statuses"].get(x["id"],{}).get("kind")=="negative"),None)
            if neg:u["effects"].remove(neg)
    elif id=="duel_dispel":
        for k in other:other[k]=0
        pos=next((x for x in t["effects"] if s["statuses"].get(x["id"],{}).get("kind")=="positive"),None)
        if pos:t["effects"].remove(pos)
    log(s,"duel_tactic",u["id"],t["id"],action=id,stance=copy.deepcopy(d),opponent_stance=copy.deepcopy(other))
def finish(s,u,ts,a,log):
    if not s.get("duel"):return
    if any(e.get("op")=="damage" for e in a["effects"]):
        d=stance(s,u);d["focus"]=d["feint"]=0
        for t in ts:
            if t["side"]!=u["side"]:stance(s,t)["guard"]=0
    s["duel"]["last_resolution"]={"actor":u["id"],"targets":[t["id"] for t in ts],"ability":a["id"],"round":s["round"]}
    phase(s,"recovery",log,u["id"])
def score(s,u,a,t,scale):
    if not s.get("duel") or a["id"] not in ACTIONS:return None
    d=stance(s,u);other=stance(s,t);id=a["id"]
    if s["round"]>s["round_limit"]-2:return -100
    if id=="duel_focus":return scale*.18
    if id=="duel_guard":return scale*.12
    if id=="duel_feint":return scale*(.32 if other.get("guard") else .10)
    if id=="duel_wait":
        enemy=next((x for x in s["units"] if x["side"]!=u["side"]),None)
        return scale*.10 if enemy and stance(s,enemy).get("feint") else scale*.05 if u["ap"]<=1 else -10.
    if id=="duel_recover":
        p=s.get("resource_pressure",{});pools=u.get("resources",{})
        if p:
            dre=pools.get(p["dread"],{});res=pools.get(p["resolve"],{})
            return scale*(.45*dre.get("current",0)/max(1,dre.get("max",1))+.15*(1-res.get("current",0)/max(1,res.get("max",1))))
        return scale*.12 if any(s["statuses"].get(x["id"],{}).get("kind")=="negative" for x in u["effects"]) else -10.
    if id=="duel_dispel":return scale*.20*sum(other.values())
    return -100.
