"""Optional module-authored fictional personnel identity and service career.

A career is independent of rarity and grants bounded authored attribute bonuses.
Only real settled battle records, existing mastery/level progression and explicit
settled work orders contribute; no timers, LLM decisions, or inferred ethics.
"""
from __future__ import annotations
import copy,random,re,math
from .compatibility import _peek
from .groupings import group_fields
VERSION=1
RATINGS=("efficiency","compliance","improvisation","experience")
SERVICE_KINDS=("work_order","assignment")
CAP=1_000_000
_ID=re.compile(r"^[a-z][a-z0-9_-]{1,63}$")
_PREFIX=re.compile(r"^[A-Z][A-Z0-9]{1,7}$")

def config(data=None):
    raw=data.get("career_identity",{}) if data is not None else _peek("career_identity",{})
    return raw if isinstance(raw,dict) and raw.get("enabled") is True else {}

def validate_config(data):
    raw=data.get("career_identity",{})
    if not raw:return
    from .module_registry import require,number
    from .groupings import definitions
    from .character_rules import attribute_ids
    fields={"enabled","department_dimension","union_dimension","jurisdiction_dimension","work_dimension","number_prefix","career_stages","service_weights","history_limit","career_bonus_cap"}
    require(isinstance(raw,dict) and set(raw)<=fields and type(raw.get("enabled")) is bool,"Invalid career identity")
    if not raw["enabled"]:return
    groups={d["id"]:d for d in definitions(data)}
    dims=[raw.get(k) for k in ("department_dimension","union_dimension","jurisdiction_dimension","work_dimension")]
    require(all(isinstance(x,str) and x in groups for x in dims) and len(set(dims))==4,"Invalid career grouping dimensions")
    require(isinstance(raw.get("number_prefix"),str) and _PREFIX.fullmatch(raw["number_prefix"]),"Invalid employee number prefix")
    weights=raw.get("service_weights",{})
    require(isinstance(weights,dict) and set(weights)=={"level","battle","win","mastery_tier",*SERVICE_KINDS} and all(type(x) is int and 0<=x<=20 for x in weights.values()) and weights["battle"]>0,"Invalid career service weights")
    cap=raw.get("career_bonus_cap",.05);number(cap,0,.06,"career bonus cap")
    require(type(raw.get("history_limit")) is int and 1<=raw["history_limit"]<=100,"Invalid career record limit")
    stages=raw.get("career_stages")
    require(isinstance(stages,list) and 2<=len(stages)<=40,"Invalid career stages")
    attrs=set(attribute_ids(data));ids=set();prev=-1
    for stage in stages:
        require(isinstance(stage,dict) and set(stage)=={"id","name","required_service","clearance","attribute_bonus","qualification","uniform_detail"} and isinstance(stage["id"],str) and _ID.fullmatch(stage["id"]) and stage["id"] not in ids,"Invalid career stage")
        ids.add(stage["id"]);need=stage["required_service"]
        require(type(need) is int and prev<need<=CAP,"Career service thresholds must strictly increase");prev=need
        for key in ("name","clearance","qualification","uniform_detail"):require(isinstance(stage[key],str) and 1<=len(stage[key])<=200,"Invalid career title/detail")
        bonus=stage["attribute_bonus"];require(isinstance(bonus,dict) and len(bonus)<=6 and set(bonus)<=attrs,"Invalid career attribute")
        for value in bonus.values():number(value,0,cap,"career attribute bonus")
    require(stages[0]["required_service"]==0 and not any(stages[0]["attribute_bonus"].values()),"Starting career stage must be free and neutral")

def _rng(state,domain):return random.Random(str(state.get("seed",0))+":personnel:v1:"+domain)

def assign(state):
    cfg=config()
    if not cfg or "employee_dossier" in state:return False
    age=state.get("actual_age",state.get("age",18))
    maximum=max(0,min(10000,int(age)-18));years=_rng(state,"years-service").randint(0,maximum)
    scores={k:_rng(state,"rating:"+k).randint(30,90) for k in RATINGS}
    state["employee_dossier"]={"version":VERSION,"employee_number":None,"years_service":years,"ratings":scores,"career_stage":0,
            "service":{k:0 for k in SERVICE_KINDS},"career_history":[]}
    return True

def number_for(entity_id):
    cfg=config()
    if not cfg:return None
    if not isinstance(entity_id,str) or not re.fullmatch(r"[a-fA-F0-9]{32}",entity_id):raise ValueError("Invalid employee identity")
    # Full immutable persisted UUID guarantees uniqueness without lossy hashing,
    # seed collisions, a mutable sequence counter, or personal identifiers.
    return cfg["number_prefix"]+"-"+entity_id.upper()

def bind_number(state,entity_id,*,replace=False):
    cfg=config()
    if not cfg:return False
    assign(state)
    dossier=state["employee_dossier"];old=dossier.get("employee_number");actual=number_for(entity_id)
    if old==actual:return False
    if old and not replace:raise ValueError("Employee number already assigned")
    dossier["employee_number"]=actual
    # A portable clone receives a fresh identity. Preserve prose, but replace
    # an exact old reference to its code if a prior model wrote it literally.
    if old and replace and isinstance(state.get("identity"),dict):
        for k in ("description","biography","motivation","personality","quote"):
            if isinstance(state["identity"].get(k),str):state["identity"][k]=state["identity"][k].replace(old,actual)
    return True

def service_points(state):
    cfg=config()
    if not cfg:return 0
    d=state.get("employee_dossier",{});combat=state.get("combat",{})
    from .mastery import view as mastery_view
    values={"level":max(0,int(state.get("level",1))-1),"battle":combat.get("battles",0),"win":combat.get("wins",0),"mastery_tier":mastery_view(state)["tier"],
            **{k:d.get("service",{}).get(k,0) for k in SERVICE_KINDS}}
    return min(CAP,max(0,sum(int(values[k])*w for k,w in cfg["service_weights"].items())))

def record_service(state,kind="assignment",amount=1):
    if not config():return False
    if kind not in SERVICE_KINDS or type(amount) is not int or not 1<=amount<=20:raise ValueError("Invalid settled career service credit")
    assign(state);d=state["employee_dossier"];d["service"][kind]=min(CAP,d["service"].get(kind,0)+amount);return True

def stage_definition(state):
    cfg=config()
    if not cfg:return None
    i=state.get("employee_dossier",{}).get("career_stage",0)
    if type(i) is not int or not 0<=i<len(cfg["career_stages"]):i=0
    return cfg["career_stages"][i]

def promote(state):
    cfg=config()
    if not cfg:raise ValueError("Career system disabled")
    assign(state);d=state["employee_dossier"];old=d["career_stage"]
    if old>=len(cfg["career_stages"])-1:raise ValueError("Final career stage reached")
    next_stage=cfg["career_stages"][old+1];score=service_points(state)
    if score<next_stage["required_service"]:raise ValueError("Insufficient earned career service")
    d["career_stage"]=old+1
    d["career_history"]=(d["career_history"]+[{"stage":old+1,"service":score}])[-cfg["history_limit"]:]
    return next_stage["id"]

def primary_bonuses(state):
    row=stage_definition(state)
    return row.get("attribute_bonus",{}) if row else {}

def validate_state(state):
    d=state.get("employee_dossier")
    if d is None:return
    cfg=config()
    if not cfg or not isinstance(d,dict) or set(d)!={"version","employee_number","years_service","ratings","career_stage","service","career_history"} or type(d.get("version")) is not int or d["version"]!=VERSION:raise ValueError("Invalid employee dossier")
    val=d["employee_number"]
    if val is not None and (not isinstance(val,str) or not re.fullmatch(re.escape(cfg["number_prefix"])+r"-[A-F0-9]{32}",val)):raise ValueError("Invalid employee number")
    years=d["years_service"]
    if type(years) is not int or not 0<=years<=10000:raise ValueError("Invalid service duration")
    expected={k:_rng(state,"rating:"+k).randint(30,90) for k in RATINGS}
    if not isinstance(d["ratings"],dict) or d["ratings"]!=expected or any(type(v) is not int for v in d["ratings"].values()):raise ValueError("Invalid employee ratings")
    stage=d["career_stage"];stages=cfg["career_stages"]
    if type(stage) is not int or not 0<=stage<len(stages):raise ValueError("Invalid career stage")
    service=d["service"]
    if not isinstance(service,dict) or set(service)!=set(SERVICE_KINDS) or any(type(n) is not int or not 0<=n<=CAP for n in service.values()):raise ValueError("Invalid earned service")
    history=d["career_history"]
    if not isinstance(history,list) or len(history)!=min(stage,cfg["history_limit"]):raise ValueError("Invalid career history")
    expected_stages=list(range(stage-len(history)+1,stage+1))
    for rec,i in zip(history,expected_stages):
        if not isinstance(rec,dict) or set(rec)!={"stage","service"} or type(rec["stage"]) is not int or rec["stage"]!=i or type(rec["service"]) is not int or not stages[i]["required_service"]<=rec["service"]<=CAP:raise ValueError("Invalid promotion record")

def view(state,detail=True,entity_id=None):
    cfg=config()
    if not cfg:return None
    d=state.get("employee_dossier",{});row=stage_definition(state);index=d.get("career_stage",0)
    fields=group_fields(state);labels=fields["group_labels"]
    code=d.get("employee_number")
    if not code and entity_id:code=number_for(entity_id)
    result={"initialized":bool(d),"employee_number":code,"years_service":d.get("years_service"),"service_grade":row["name"],"career_stage":index,"department":labels.get(cfg["department_dimension"]),"union":labels.get(cfg["union_dimension"]),
            "jurisdiction":labels.get(cfg["jurisdiction_dimension"]),"preferred_work":labels.get(cfg["work_dimension"]),"clearance":row["clearance"],"qualification":row["qualification"]}
    if detail:
        score=service_points(state);next_row=cfg["career_stages"][index+1] if index+1<len(cfg["career_stages"]) else None
        result.update(ratings=copy.deepcopy(d.get("ratings",{})),service_points=score,service=copy.deepcopy(d.get("service",{})),can_promote=bool(next_row and score>=next_row["required_service"]),
                      next_stage=copy.deepcopy(next_row),stage_count=len(cfg["career_stages"]),attribute_bonus=dict(row["attribute_bonus"]),history=copy.deepcopy(d.get("career_history",[])))
    return result

def bio_facts(state):
    row=view(state,False)
    if not row:return {}
    return {"employee_dossier":{**{k:v for k,v in row.items() if k not in ("initialized","career_stage")},"fiction_rule":"Original fictional supernatural workplace satire; preserve species, name, department, union, jurisdiction and career title as given. Years of service are fictional. Do not copy the numeric employee identifier verbatim into prose. Tell a varied, coherent humorous workplace incident or aspiration, without ridiculing actual religions or people. Do not assign new statistics, abilities, permissions or promotions."}}

def visual_hint(state):
    row=stage_definition(state)
    if not row:return ""
    return f"Fictional employee duty grade: {row['name']}. {row['uniform_detail']}; adapt emblem or adornment to actual morphology, no text or employee number in artwork."

def catalog():
    cfg=config()
    if not cfg:return {"enabled":False}
    return {"enabled":True,"stages":copy.deepcopy(cfg["career_stages"]),"service_weights":copy.deepcopy(cfg["service_weights"])}
