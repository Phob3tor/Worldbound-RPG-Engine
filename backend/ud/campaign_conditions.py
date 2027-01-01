"""Optional authored mission objectives, using the existing combat/wave state."""
import copy
from .combat_resources import require,integer

def validate_spec(v,classes,states,duel=False,elite=False):
    require(isinstance(v,dict) and set(v)<={"waves","min_team","max_team","required_classes","protect_index","survive_rounds","time_cycle","operations","processes","debate","team_support","humanitarian"},"Invalid mission conditions")
    waves=v.get("waves",1);minimum=v.get("min_team",1);maximum=v.get("max_team",5)
    require(integer(waves,1,3) and integer(minimum,1,5) and integer(maximum,minimum,5),"Invalid mission team or wave limit")
    req=v.get("required_classes",[]);require(isinstance(req,list) and len(req)<=maximum and len(set(req))==len(req) and set(req)<=classes,"Unknown required mission class")
    if "protect_index" in v:require(integer(v["protect_index"],0,maximum-1),"Invalid protected ally index")
    if "survive_rounds" in v:require(integer(v["survive_rounds"],3,30) and waves==1,"Invalid survival objective")
    if "time_cycle" in v:require(isinstance(v["time_cycle"],list) and len(v["time_cycle"])==waves and set(v["time_cycle"])<=states,"Invalid mission time cycle")
    require(not(duel and (waves>1 or minimum>1 or v.get("protect_index",0)>0)) and not(elite and waves>1),"Fixed boss/duel mission cannot have multiple waves")
    if "humanitarian" in v:require(type(v["humanitarian"]) is bool and (not v["humanitarian"] or (v.get("operations",{}).get("negotiation") is True and not v["operations"].get("allow_defeat",True) and waves==1)),"Humanitarian mission requires strict nonviolent single-stage interaction")
    if "team_support" in v:require(isinstance(v["team_support"],dict),"Invalid team support setup")
    if "debate" in v:require(isinstance(v["debate"],dict),"Invalid debate setup")
    if "processes" in v:require(isinstance(v["processes"],dict),"Invalid process setup")
    if "operations" in v:require(isinstance(v["operations"],dict) and not (duel and v["operations"].get("negotiation")),"Invalid operation objectives")
    return copy.deepcopy(v)

def validate(data):
    classes={x["id"] for x in data.get("classes",[])};states={x["id"] for x in data.get("world_rules",{}).get("time_states",{}).get("states",[])}
    for ch in data.get("campaign",[]):
        for m in ch.get("missions",[]):
            if "conditions" in m:validate_spec(m["conditions"],classes,states,m.get("duel",False),bool(m.get("encounter")))

def resolve(m,left):
    from .content import read
    classes={x["id"] for x in read("classes")};states={x["id"] for x in read("world_rules",{}).get("time_states",{}).get("states",[])}
    v=validate_spec(m.get("conditions",{}),classes,states,m.get("duel",False),bool(m.get("encounter")))
    require(v.get("min_team",1)<=len(left)<=v.get("max_team",5),"Mission team size requirement not met")
    require(set(v.get("required_classes",[]))<={x["state"]["archetype"] for x in left},"Mission required class missing")
    if "team_support" in v:
        from .team_support import validate_setup as validate_support
        v["team_support"]=validate_support(v["team_support"])
    if "debate" in v:
        from .debate import validate_setup as validate_debate
        v["debate"]=validate_debate(v["debate"])
    if "processes" in v:
        from .processes import validate_setup as validate_process
        v["processes"]=validate_process(v["processes"])
    if "operations" in v:
        from .operations import validate_setup
        v["operations"]=validate_setup(v["operations"],len(left),enemy_size=m.get("size",5),round_limit=m.get("round_limit",45))
    if "protect_index" in v:
        i=v["protect_index"];require(i<len(left),"Choose the protected ally")
        v["protect_character"]=left[i]["id"]
    return v

def knocked_out(s,u,log):
    cfg=s.get("mission_conditions")
    if cfg and u.get("character") and u["character"]==cfg.get("protect_character"):
        cfg["protected_failed"]=True
        log(s,"mission_objective",target=u["id"],objective="protect",completed=False)
