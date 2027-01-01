"""Profile-local Custom Game configuration and immutable gameplay snapshots.

No module files, account modes, gameplay balances or existing queues are
modified by a rule edit, reset, preview or preset import.
"""
from __future__ import annotations
import copy
import json
import math
import re
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from .auth import account
from .content import active_module_id,module_scope,read,ranks
from .db import Account,get_db,uid,now
from .gear_rules import gear_lock
from .module_registry import valid_module
from .progression import TOKENS,token_definitions,is_custom,starter_tokens
from .recruitment import policy,PRECISION

router=APIRouter(prefix="/api/custom-game",tags=["Custom game"])
SCHEMA_VERSION=1
KEY="custom_game"
MAX_STARTER=1_000_000
MAX_PRESETS=40
MAX_RULE_BYTES=128*1024
MAX_RECORD_BYTES=2*1024*1024
RULE_KEYS={"recruitment","starter","rewards","difficulty","progression"}
ID=re.compile(r"^[0-9a-f]{32}$")

def need(condition,message):
    if not condition:raise ValueError(message)

def size(value,limit):
    try:return len(json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode())<=limit
    except (TypeError,ValueError,RecursionError):return False

def defaults():
    p=read("progression")
    table=copy.deepcopy(p["recruitment"]["rarity_probabilities"])
    pity={}
    for token,row in table.items():
        enabled=token in p.get("pity",{})
        default=p["pity"][token] if enabled else [1,max(int(k) for k,v in row.items() if v>0)]
        pity[token]={"enabled":enabled,"limit":default[0],"rank":default[1],"reset_on_success":True}
    from .custom_combat_rules import defaults as combat_defaults
    return {"recruitment":{"rarity_probabilities":table,"pity":pity},
            "starter":{"tokens":starter_tokens(),"points":p.get("starter_points",0),"training":p.get("starter_training",0)},
            **combat_defaults()}

def metadata():
    from .custom_combat_rules import metadata as combat_metadata
    return {"tokens":copy.deepcopy(token_definitions()),
            "ranks":[{"rank":n,"id":str(n),"name":v.get("name",str(n))} for n,v in sorted(ranks().items())],
            "probability_precision":PRECISION,"pity_limits":{"minimum":1,"maximum":10000},
            "starter_limits":{"tokens":MAX_STARTER,"points":MAX_STARTER,"training":MAX_STARTER},
            "preset_limits":{"count":MAX_PRESETS,"name":120},**combat_metadata()}

def validate_starter(value):
    need(isinstance(value,dict) and set(value)=={"tokens","points","training"},"Invalid starter rules")
    tokens=value["tokens"]
    need(isinstance(tokens,dict) and set(tokens)==set(TOKENS),"Starter token IDs must match the module")
    need(all(type(v) is int and 0<=v<=MAX_STARTER for v in tokens.values()),"Starter tokens must be whole numbers from 0 to 1000000")
    for k in ("points","training"):need(type(value[k]) is int and 0<=value[k]<=MAX_STARTER,"Starter "+k+" must be a whole number from 0 to 1000000")
    return {"tokens":{k:tokens[k] for k in TOKENS},"points":value["points"],"training":value["training"]}

def validate_rules(value):
    need(isinstance(value,dict) and set(value)==RULE_KEYS and size(value,MAX_RULE_BYTES),"Invalid, incomplete or oversized Custom Game rules")
    recruitment=value["recruitment"]
    need(isinstance(recruitment,dict) and set(recruitment)=={"rarity_probabilities","pity"},"Invalid recruitment rule fields")
    # Independent resolver validates exact decimal sums and positive pity
    # support in Custom mode without applying the module's normal token bands.
    policies=policy(custom_recruitment=recruitment)
    normalized={"rarity_probabilities":{k:v.chances() for k,v in policies.items()},
        "pity":{k:{"enabled":v.pity_enabled,"limit":v.pity_limit,"rank":v.pity_rank,"reset_on_success":v.pity_reset_on_success} for k,v in policies.items()}}
    from .custom_combat_rules import validate as validate_combat
    combat=validate_combat({k:value[k] for k in ("rewards","difficulty","progression")})
    need(set(combat)=={"rewards","difficulty","progression"},"Invalid combat rules")
    return {"recruitment":normalized,"starter":validate_starter(value["starter"]),**combat}

def _preset_name(value):
    need(isinstance(value,str) and 1<=len(value.strip())<=120,"Preset name must be 1–120 characters")
    return value.strip()

def make_record(rules=None):
    value=validate_rules(defaults() if rules is None else rules)
    return {"module_id":active_module_id(),"schema_version":SCHEMA_VERSION,"revision":1,"rules":value,
            "initial_grant":copy.deepcopy(value["starter"]),"presets":[]}

def validate_record(value):
    need(isinstance(value,dict) and set(value)=={"module_id","schema_version","revision","rules","initial_grant","presets"} and size(value,MAX_RECORD_BYTES),"Invalid Custom Game profile configuration")
    need(value["module_id"]==active_module_id(),"Custom Game rules belong to a different module")
    need(type(value["schema_version"]) is int and value["schema_version"]==SCHEMA_VERSION,"Incompatible Custom Game schema version")
    need(type(value["revision"]) is int and 1<=value["revision"]<=2**31-1,"Invalid Custom Game revision")
    presets=value["presets"]
    need(isinstance(presets,list) and len(presets)<=MAX_PRESETS,"Too many Custom Game presets")
    out=[];ids=set()
    for p in presets:
        need(isinstance(p,dict) and set(p)=={"id","name","created","rules"},"Invalid Custom preset")
        need(isinstance(p["id"],str) and ID.fullmatch(p["id"]) and p["id"] not in ids,"Invalid or duplicate Custom preset ID")
        need(type(p["created"]) in (int,float) and math.isfinite(p["created"]) and p["created"]>=0,"Invalid preset creation time")
        ids.add(p["id"]);out.append({"id":p["id"],"name":_preset_name(p["name"]),"created":p["created"],"rules":validate_rules(p["rules"])})
    return {"module_id":value["module_id"],"schema_version":SCHEMA_VERSION,"revision":value["revision"],
            "rules":validate_rules(value["rules"]),"initial_grant":validate_starter(value["initial_grant"]),"presets":out}

def effective_rules(a):
    if not is_custom(a):return None
    raw=(a.settings or {}).get(KEY)
    need(isinstance(raw,dict) and raw.get("module_id")==active_module_id() and raw.get("schema_version")==SCHEMA_VERSION,"Custom Game configuration unavailable or incompatible")
    return validate_rules(raw.get("rules"))

def snapshot(a):
    rules=effective_rules(a)
    if rules is None:return None
    rev=a.settings[KEY].get("revision")
    need(type(rev) is int and rev>=1,"Invalid Custom Game revision")
    return {"revision":rev,"rules":rules}

def initial_grant(a):
    return validate_starter(a.settings[KEY]["initial_grant"]) if is_custom(a) else None

def _record(a):
    if not is_custom(a):raise HTTPException(403,"Custom Game rules are available only in Custom Game profiles")
    return validate_record((a.settings or {}).get(KEY))

def _view(record):
    return {"module_id":active_module_id(),"schema_version":SCHEMA_VERSION,"revision":record["revision"],
            "rules":record["rules"],"defaults":defaults(),"metadata":metadata(),"presets":record["presets"]}

def _registration_view():
    d=defaults()
    return {"module_id":active_module_id(),"schema_version":SCHEMA_VERSION,"revision":0,"rules":d,"defaults":d,"metadata":metadata(),"presets":[]}

def _sync_counts(a,rules):
    from .pity import counters
    policies=policy(custom_recruitment=rules["recruitment"])
    return counters(a,policies)

def _save(a,record,db,*,rules_changed=False):
    record=validate_record(record)
    settings={**(a.settings or {}),KEY:record}
    # Changing a threshold never creates currency or rerolls. Retain/clamp
    # previous counters, including disabled rows whose counters are paused.
    if rules_changed:settings["pity_counts"]=_sync_counts(a,record["rules"])
    a.settings=settings
    db.commit()

class Preview(BaseModel):
    model_config=ConfigDict(extra="forbid")
    rules:dict

class RegistrationPreview(Preview):
    module_id:str=Field(min_length=2,max_length=80)

class Update(Preview):
    revision:int=Field(strict=True,ge=1)

class Reset(BaseModel):
    model_config=ConfigDict(extra="forbid")
    revision:int=Field(strict=True,ge=1)

class Preset(Preview):
    name:str=Field(min_length=1,max_length=120)

class ImportPreset(BaseModel):
    model_config=ConfigDict(extra="forbid")
    preset:dict

def _preview(value,old=None):
    rules=validate_rules(value)
    return {"valid":True,"rules":rules,"changed":[k for k in sorted(RULE_KEYS) if old is not None and old.get(k)!=rules[k]],
            "warnings":["Starting resources are granted only at account creation.","Existing battles and recruitment jobs keep their accepted rule snapshots."]}

def _bad(exc):
    return HTTPException(422,str(exc)[:800])

@router.get("/defaults")
def registration_defaults(module_id:str=Query(min_length=2,max_length=80)):
    if not valid_module(module_id):raise HTTPException(422,"Module unavailable")
    try:
        with module_scope(module_id):return _registration_view()
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.post("/preview-registration")
def registration_preview(value:RegistrationPreview):
    if not valid_module(value.module_id):raise HTTPException(422,"Module unavailable")
    try:
        with module_scope(value.module_id):return _preview(value.rules,defaults())
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.get("")
def get(a:Account=Depends(account)):
    try:return _view(_record(a))
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.post("/preview")
def preview(value:Preview,a:Account=Depends(account)):
    try:return _preview(value.rules,_record(a)["rules"])
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

def _changed(a,record,rules,revision,db):
    if record["revision"]!=revision:raise HTTPException(409,"Custom Game rules changed; reload before saving")
    new=validate_rules(rules)
    if new!=record["rules"]:
        need(revision<2**31-1,"Custom Game revision limit reached")
        record={**record,"revision":revision+1,"rules":new}
        _save(a,record,db,rules_changed=True)
    return _view(record)

@router.put("")
def update(value:Update,db=Depends(get_db),a:Account=Depends(account)):
    try:
        with gear_lock:
            db.refresh(a)
            return _changed(a,_record(a),value.rules,value.revision,db)
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.post("/reset")
def reset(value:Reset,db=Depends(get_db),a:Account=Depends(account)):
    try:
        with gear_lock:
            db.refresh(a)
            return _changed(a,_record(a),defaults(),value.revision,db)
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

def _add_preset(a,record,name,rules,db):
    need(len(record["presets"])<MAX_PRESETS,"Custom Game preset limit reached")
    p={"id":uid(),"name":_preset_name(name),"created":now(),"rules":validate_rules(rules)}
    record={**record,"presets":[*record["presets"],p]}
    _save(a,record,db)
    return _view(record)

@router.post("/presets")
def save_preset(value:Preset,db=Depends(get_db),a:Account=Depends(account)):
    try:
        with gear_lock:
            db.refresh(a)
            return _add_preset(a,_record(a),value.name,value.rules,db)
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.delete("/presets/{preset_id}")
def delete_preset(preset_id:str,db=Depends(get_db),a:Account=Depends(account)):
    try:
        with gear_lock:
            db.refresh(a)
            r=_record(a);ps=[p for p in r["presets"] if p["id"]!=preset_id]
            if len(ps)==len(r["presets"]):raise HTTPException(404,"Preset unavailable")
            r={**r,"presets":ps};_save(a,r,db)
            return _view(r)
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.get("/presets/{preset_id}/export")
def export_preset(preset_id:str,a:Account=Depends(account)):
    try:
        r=_record(a);p=next((x for x in r["presets"] if x["id"]==preset_id),None)
        if p is None:raise HTTPException(404,"Preset unavailable")
        return {"schema_version":SCHEMA_VERSION,"module_id":active_module_id(),"name":p["name"],"rules":p["rules"]}
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

@router.post("/import")
def import_preset(value:ImportPreset,db=Depends(get_db),a:Account=Depends(account)):
    try:
        with gear_lock:
            db.refresh(a)
            r=_record(a);p=value.preset
            need(isinstance(p,dict) and set(p)=={"schema_version","module_id","name","rules"},"Invalid Custom Game preset")
            need(type(p["schema_version"]) is int and p["schema_version"]==SCHEMA_VERSION,"Incompatible Custom Game preset schema")
            need(p["module_id"]==active_module_id(),"Preset belongs to another module")
            return _add_preset(a,r,p["name"],p["rules"],db)
    except (ValueError,KeyError,TypeError) as e:raise _bad(e)

def validate_recruitment_snapshot(payload,*,required=False):
    """Validate a portable paid candidate's frozen policy, not today's rules."""
    snap=payload.get("custom_recruitment")
    if snap is None:
        need(not required,"Paid Custom recruit missing frozen rarity policy")
        return
    need(isinstance(snap,dict) and set(snap)=={"revision","schema_version","rule","probabilities","starter_grant","token","protection_active","misses_before","misses_after","rank","pity_guaranteed"},"Invalid frozen Custom recruitment")
    need(type(snap["schema_version"]) is int and snap["schema_version"]==SCHEMA_VERSION,"Incompatible frozen Custom recruitment schema")
    need(type(snap["revision"]) is int and 1<=snap["revision"]<=2**31-1,"Invalid frozen recruitment revision")
    token=snap["token"];base=payload.get("base",{})
    need(token in TOKENS and token==payload.get("paid_token")==payload.get("recruit_token"),"Frozen recruit token mismatch")
    need(snap["starter_grant"] is False and type(snap["protection_active"]) is bool and type(snap["pity_guaranteed"]) is bool,"Invalid frozen recruitment flags")
    need(type(snap["rank"]) is int and snap["rank"]==base.get("rank")==base.get("original_rank"),"Frozen recruit rank mismatch")
    need(snap["pity_guaranteed"] is payload.get("pity_guaranteed"),"Frozen recruit pity mismatch")
    # Validate that the historical row is legal under the same Custom rules
    # compiler even if the current profile's policy was subsequently changed.
    r=defaults()["recruitment"];r["rarity_probabilities"][token]=snap["probabilities"];r["pity"][token]=snap["rule"]
    selected=policy(custom_recruitment=r)[token]
    need(selected.allowed(snap["rank"]),"Frozen recruit rarity excluded by its saved policy")
    need(all(type(snap[key]) is int and 0<=snap[key]<selected.pity_limit for key in ("misses_before","misses_after")),"Invalid frozen pity counter")
    if snap["pity_guaranteed"]:
        need(snap["protection_active"] and selected.pity_enabled and snap["rank"]==selected.pity_rank and snap["misses_before"]==selected.pity_limit-1,"Invalid frozen guarantee")
    if snap["protection_active"]:
        need(selected.pity_enabled,"Invalid frozen protection status")
        reset=(snap["rank"]>=selected.pity_rank and selected.pity_reset_on_success) or snap["misses_before"]>=selected.pity_limit-1
        expected=0 if reset else min(selected.pity_limit-1,snap["misses_before"]+1)
        need(snap["misses_after"]==expected,"Invalid frozen pity accounting")
    else:need(snap["misses_after"]==snap["misses_before"],"Frozen paused counter changed")
    return snap
