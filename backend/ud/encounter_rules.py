"""Finite declarative encounter rule/phase interpreter.

The complete approved configuration is snapshotted at battle creation. No
executable data, LLM decisions, filesystem reads mid-battle, or random draws.
All transitions take place at explicit round, boss or action checkpoints.
"""
from __future__ import annotations
import copy,math,re

ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
MODS={"initiative","accuracy","evasion","attack","defense","healing","status_accuracy","status_resistance","damage_taken"}
RULE_FIELDS={"id","name","description","duration","priority","conflicts","trigger","mods","resource_regen","clear_statuses","blocked_statuses","echo_damage","echo_heal","species","classes","affinity","min_affinity","action_resources","initiative_order","audience_delta"}
LAYER_FIELDS={"id","name","description","background","trigger_round","boss_phase","false_awakening","hp_fraction","stability","rules","clear_statuses","resource_delta","enemy_form","enemy_form_duration"}
EFFECT_FIELDS={"stability_delta","individual_delta","activate","counter","advance_layer","clear_statuses"}
def need(ok,msg):
    if not ok:raise ValueError("Encounter rules: "+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def number(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
def string(x,max_len=400):return isinstance(x,str) and 0<len(x)<=max_len
def ids(x,known,limit=32):
    return isinstance(x,list) and len(x)<=limit and all(isinstance(y,str) and y in known for y in x) and len(set(x))==len(x)
def bounded_map(v,known,lo,hi,integral=False):
    return isinstance(v,dict) and set(v)<=known and all((integer if integral else number)(x,lo,hi) for x in v.values())
def clamp(n,lo=0,hi=100):return max(lo,min(hi,n))

def validate(data):
    raw=data.get("combat_rules",{}).get("encounter",{})
    layers=data.get("encounter_layers",{}) or (raw.get("scene_layers",{}) if isinstance(raw,dict) else {})
    abilities=data.get("abilities",[])
    if not raw:
        need(not layers and not any("encounter_effect" in a for a in abilities),"rules must be enabled")
        return
    need(isinstance(raw,dict) and set(raw)<={"initial_stability","round_delta","max_active","max_layers","rules","scene_layers","stability_affinity","individual_initial","individual_round_delta","individual_initial_by_class","stability_name","default_scene","replace_active_on_layer","signal_resource","audience","group_stability_affinity"},"unsupported config")
    need(integer(raw.get("initial_stability",70),0,100) and integer(raw.get("round_delta",0),-10,10) and integer(raw.get("max_active",2),1,3) and integer(raw.get("max_layers",6),1,6),"invalid limits")
    need(string(raw.get("stability_name","Encounter Stability"),100),"invalid encounter gauge name")
    need(integer(raw.get("individual_initial",70),0,100) and integer(raw.get("individual_round_delta",0),-5,5),"invalid individual stability")
    classes={a["id"] for a in data.get("classes",[])}
    species={a.get("species",k) for k,a in data.get("species",{}).items()}|set(data.get("species",{}))
    statuses={a["id"] for a in data.get("status_effects",[])}
    resources={a["id"] for a in data.get("combat_resources",{}).get("definitions",[])}
    scenes=set(data.get("prompts",{}).get("catalog",{}).get("scenes",{}))
    from .groupings import known_group_requirements
    known_groups=known_group_requirements(data)
    need(type(raw.get("replace_active_on_layer",False)) is bool,"invalid layer replacement flag")
    if "default_scene" in raw:need(raw["default_scene"] in scenes,"unknown default programme scene")
    if "signal_resource" in raw:need(raw["signal_resource"] in resources,"unknown signal resource")
    audience=raw.get("audience")
    if audience is not None:
        need(isinstance(audience,dict) and set(audience)=={"resource","profiles","rule_profiles","default_profile"} and audience["resource"] in resources,"invalid audience configuration")
        rp=next(x for x in data["combat_resources"]["definitions"] if x["id"]==audience["resource"])
        need(rp.get("polarity","positive")=="positive","audience resource must be positive")
        profiles=audience["profiles"]
        need(isinstance(profiles,list) and 1<=len(profiles)<=20,"invalid audience profiles")
        seen_profiles=set()
        for profile in profiles:
            need(isinstance(profile,dict) and set(profile)=={"id","name","ops","classes"} and isinstance(profile["id"],str) and ID.fullmatch(profile["id"]) and profile["id"] not in seen_profiles and string(profile["name"],100),"invalid audience profile")
            seen_profiles.add(profile["id"])
            need(ids(profile["ops"],{"damage","heal","shield","status","cleanse","dispel","revive","ap","summon","mimic","shapeshift","extra_action","resource","drain_resource","transfer_resource"},8) and profile["ops"] and ids(profile["classes"],classes,32),"invalid audience preferences")
        need(audience["default_profile"] in seen_profiles and isinstance(audience["rule_profiles"],dict) and set(audience["rule_profiles"].values())<=seen_profiles,"unknown audience profile")

    group_affinity=raw.get("group_stability_affinity",{})
    need(isinstance(group_affinity,dict) and set(group_affinity)<={k[6:] for k in known_groups if k.startswith("group:")},"unknown stability group")
    for dim,values in group_affinity.items():
        need(isinstance(values,dict) and set(values)<=known_groups["group:"+dim] and all(x in ("stable","unstable") for x in values.values()),"invalid group stability affinity")
    affinity=raw.get("stability_affinity",{})
    need(isinstance(affinity,dict) and set(affinity)<=classes and all(v in ("stable","unstable") for v in affinity.values()),"invalid stability affinity")
    need(bounded_map(raw.get("individual_initial_by_class",{}),classes,0,100,True),"invalid class starting stability")
    rules=raw.get("rules",[])
    need(isinstance(rules,list) and 1<=len(rules)<=40 and all(isinstance(r,dict) for r in rules),"invalid rule catalogue")
    rule_ids={r.get("id") for r in rules}
    need(len(rules)==len(rule_ids) and all(isinstance(v,str) and ID.fullmatch(v) for v in rule_ids),"invalid/duplicate rule identifier")
    if audience is not None:need(set(audience["rule_profiles"])<=rule_ids,"unknown audience programme rule")
    for r in rules:
        rid=r["id"]
        need(set(r)<=RULE_FIELDS and string(r.get("name"),100) and string(r.get("description"),600),rid+" invalid text or fields")
        need(integer(r.get("duration"),1,4) and integer(r.get("priority",0),0,100),rid+" invalid duration/priority")
        need(ids(r.get("conflicts",[]),rule_ids-{rid}),rid+" unknown/self conflict")
        t=r.get("trigger",{})
        need(isinstance(t,dict) and set(t)<={"round","stability_max","stability_min","scene","phase"},rid+" unsupported trigger")
        for field in ("stability_min","stability_max"):
            if field in t:need(integer(t[field],0,100),rid+" invalid stability trigger")
        need(t.get("stability_min",0)<=t.get("stability_max",100),rid+" inverted stability trigger")
        if "round" in t:need(integer(t["round"],1,100),rid+" invalid round trigger")
        if "phase" in t:need(integer(t["phase"],1,6),rid+" invalid phase trigger")
        if "scene" in t:need(t["scene"] in scenes,rid+" unknown scene")
        need(bounded_map(r.get("mods",{}),MODS,-.15,.15) and bounded_map(r.get("resource_regen",{}),resources,-2,2,True),rid+" invalid modifiers")
        need(ids(r.get("clear_statuses",[]),statuses,8) and ids(r.get("blocked_statuses",[]),statuses,8),rid+" invalid status list")
        need(number(r.get("echo_damage",0),0,.20) and number(r.get("echo_heal",0),0,.20),rid+" invalid echo")
        need(ids(r.get("species",[]),species) and ids(r.get("classes",[]),classes),rid+" invalid scope")
        if "affinity" in r:
            a=r["affinity"]
            need(isinstance(a,dict) and set(a)=={"dimension","values"} and "group:"+str(a["dimension"]) in known_groups and ids(a["values"],known_groups.get("group:"+str(a["dimension"]),set())) and a["values"],rid+" invalid affinity")
        if "audience_delta" in r:need(audience is not None and integer(r["audience_delta"],-1,1),rid+" invalid audience modifier")
        if "initiative_order" in r:need(r["initiative_order"] in ("reverse","normal"),rid+" invalid initiative order")
        if "min_affinity" in r:need(integer(r["min_affinity"],0,100),rid+" invalid relationship requirement")
        actions=r.get("action_resources",[])
        need(isinstance(actions,list) and len(actions)<=4,rid+" invalid action resource list")
        for a in actions:
            need(isinstance(a,dict) and set(a)=={"resource","amount","ops"} and a["resource"] in resources and integer(a["amount"],1,2) and ids(a["ops"],{"damage","heal","shield","status","cleanse","dispel","revive","ap","summon","mimic","shapeshift"},8) and a["ops"],rid+" invalid action resource effect")
        need(bool(r.get("mods") or r.get("resource_regen") or r.get("clear_statuses") or r.get("blocked_statuses") or r.get("echo_damage") or r.get("echo_heal") or actions or r.get("initiative_order")),rid+" requires tangible effect")
    form_ids={f["id"] for f in data.get("combat_rules",{}).get("forms",[])}
    for profile in data.get("species",{}).values():
        for subtype in profile.get("subtypes",[]):
            mapping=[f["combat_form"] for f in subtype.get("forms",[]) if "combat_form" in f]
            need(len(mapping)==len(set(mapping)) and set(mapping)<=form_ids,"invalid or ambiguous combat appearance mapping")
    need(isinstance(layers,dict) and set(layers)<=scenes,"unknown encounter scene")
    for scene,rows in layers.items():
        need(isinstance(rows,list) and 1<=len(rows)<=raw.get("max_layers",6) and all(isinstance(x,dict) for x in rows),scene+" invalid layer count")
        identifiers=[row["id"] for row in rows if "id" in row]
        need(len(identifiers)==len(set(identifiers)),scene+" duplicate layer ID")
        for i,row in enumerate(rows):
            need(set(row)<=LAYER_FIELDS and string(row.get("name"),100) and row.get("background",scene) in scenes,scene+" invalid layer")
            if "id" in row:need(isinstance(row["id"],str) and ID.fullmatch(row["id"]),scene+" invalid layer identifier")
            if "description" in row:need(string(row["description"],600),scene+" invalid layer description")
            if "trigger_round" in row:need(integer(row["trigger_round"],1 if i==0 else 2,100),scene+" invalid round")
            if "boss_phase" in row:need(integer(row["boss_phase"],2,6),scene+" invalid boss phase")
            need(type(row.get("false_awakening",False)) is bool,scene+" invalid false awakening")
            triggers=int("trigger_round" in row)+int("boss_phase" in row)+int(bool(row.get("false_awakening")))
            if i==0:need(triggers==0 or row.get("trigger_round")==1,scene+" opening layer cannot have delayed trigger")
            else:need(triggers==1,scene+" exactly one transition trigger required")
            if "hp_fraction" in row:need(row.get("false_awakening") and number(row["hp_fraction"],.05,.40),scene+" invalid reprieve HP")
            if "stability" in row:need(integer(row["stability"],0,100),scene+" invalid initial stability")
            need(ids(row.get("rules",[]),rule_ids,raw.get("max_active",2)) and ids(row.get("clear_statuses",[]),statuses,8) and bounded_map(row.get("resource_delta",{}),resources,-3,3,True),scene+" invalid phase effects")
            if "enemy_form" in row:need(row["enemy_form"] in form_ids and integer(row.get("enemy_form_duration",2),1,3),scene+" invalid phase form")
            elif "enemy_form_duration" in row:need(False,scene+" form duration requires form")
            if row.get("false_awakening"):need(i>0,scene+" invalid opening false awakening")
    for a in abilities:
        if "encounter_effect" not in a:continue
        e=a["encounter_effect"];rid=a["id"]
        need(isinstance(e,dict) and bool(e) and set(e)<=EFFECT_FIELDS and a.get("category")!="passive",rid+" invalid encounter effect")
        need(a.get("ap",0)>0 or bool(a.get("resource_costs")),rid+" encounter effect requires resource cost")
        for field in ("stability_delta","individual_delta"):
            if field in e:need(integer(e[field],-20,20),rid+" invalid stability delta")
        for field in ("activate","counter"):
            if field in e:need(e[field] in rule_ids,rid+" unknown encounter rule")
        if "advance_layer" in e:need(type(e["advance_layer"]) is bool,rid+" invalid advance flag")
        need(ids(e.get("clear_statuses",[]),statuses,8),rid+" unknown cleanse status")

def setup(s,raw,layers,scene,override,log):
    if not raw:
        if override:raise ValueError("Encounter overrides unavailable in this module")
        return
    defs=copy.deepcopy({r["id"]:r for r in raw["rules"]})
    layers=layers or raw.get("scene_layers",{})
    override=override or {}
    need(isinstance(override,dict) and set(override)<={"stability","rules","scene","allowed_forms","resources","layer"},"invalid override")
    scene=override.get("scene",scene or raw.get("default_scene"))
    # Scene is verified by API/build; reject unknown scene override directly.
    if "scene" in override:
        from .content import read
        need(scene in read("prompts",{}).get("catalog",{}).get("scenes",{}),"unknown override scene")
    initial=override.get("stability",raw.get("initial_stability",70))
    cap=raw.get("max_active",2)
    need(integer(initial,0,100) and ids(override.get("rules",[]),defs,cap),"invalid override values")
    form_ids={f["id"] for f in s.get("combat_rules",{}).get("forms",[])}
    if "allowed_forms" in override:need(ids(override["allowed_forms"],form_ids,24),"unknown form override")
    from .content import read
    resource_ids={r["id"] for r in read("combat_resources",{}).get("definitions",[])}
    need(bounded_map(override.get("resources",{}),resource_ids,0,20,True),"invalid resource override")
    ls=copy.deepcopy(layers.get(scene,[]))
    if "layer" in override:
        index=next((i for i,row in enumerate(ls) if row.get("id")==override["layer"]),None)
        need(index is not None,"unknown initial layer")
        ls=ls[index:]
        for k in ("trigger_round","boss_phase","false_awakening","hp_fraction"):ls[0].pop(k,None)
    if not ls:ls=[{"name":"Opening reality","background":scene}]
    s["encounter"]={"version":1,"scene":scene,"stability":initial,"stability_name":raw.get("stability_name","Encounter Stability"),"max_active":cap,"layer":0,
                    "layer_count":len(ls),"layer_name":ls[0]["name"],"background":ls[0].get("background",scene),
                    "active_rules":[],"pending_rules":[],"history":[],
                    "definitions":defs,"layers":ls,"activations":{},"auto_seen":[],"last_round":1,
                    "round_delta":raw.get("round_delta",0),"individual_round_delta":raw.get("individual_round_delta",0),
                    "stability_affinity":copy.deepcopy(raw.get("stability_affinity",{}))}
    if raw.get("replace_active_on_layer"):s["encounter"]["replace_active_on_layer"]=True
    if "signal_resource" in raw:s["encounter"]["signal_resource"]=raw["signal_resource"]
    if "audience" in raw:
        s["encounter"]["audience"]=copy.deepcopy(raw["audience"])
        s["encounter"]["audience_marks"]={}
        if any("audience_delta" in r for r in raw["rules"]):s["encounter"]["audience_modifiers"]=True
    if "allowed_forms" in override:s["encounter"]["allowed_forms"]=list(override["allowed_forms"])
    has_affinity=any("min_affinity" in r for r in defs.values())
    for u in s["units"]:
        u["stability"]=raw.get("individual_initial_by_class",{}).get(u["archetype"],raw.get("individual_initial",70))
        u["stability_preference"]=next((values[u.get("groups",{}).get(dim)] for dim,values in raw.get("group_stability_affinity",{}).items() if u.get("groups",{}).get(dim) in values),raw.get("stability_affinity",{}).get(u["archetype"],"neutral"))
        if has_affinity:
            same_side={x.get("character") for x in s["units"] if x["side"]==u["side"] and x.get("character") is not None}
            u["encounter_familiarity"]=max((p["affinity"] for p in s.get("relationship_pairs",[]) if p.get("together",0)>=3 and u.get("character") in p["members"] and set(p["members"])<=same_side),default=-101)
    _enter(s,0,log,opening=True)
    s["encounter"]["stability"]=initial if "stability" in override else s["encounter"]["stability"]
    for u in s["units"]:
        for rid,value in override.get("resources",{}).items():
            pool=u.get("resources",{}).get(rid)
            if pool:pool["current"]=min(pool["max"],value)
    for rid in override.get("rules",[]):activate(s,rid,log)
    schedule(s,log,opening=True)
    _warn_layer(s,log)

def _event(s,log,kind,**kw):
    d=s["encounter"]
    log(s,kind,**kw)
    d["history"].append({"round":s["round"],"kind":kind,**kw})
    if len(d["history"])>120:d["history"]=d["history"][-120:]

def matches(u,r):
    if "min_affinity" in r and u.get("encounter_familiarity",-101)<r["min_affinity"]:return False
    if r.get("species") and u.get("species") not in r["species"] and u.get("faction_id") not in r["species"]:return False
    if r.get("classes") and u.get("archetype") not in r["classes"]:return False
    if r.get("affinity"):
        a=r["affinity"]
        if u.get("groups",{}).get(a["dimension"]) not in a["values"]:return False
    return True

def _active_defs(s,u=None):
    d=s.get("encounter")
    if not d:return []
    return [d["definitions"][r["id"]] for r in d["active_rules"] if u is None or matches(u,d["definitions"][r["id"]])]

def mods(s,u):
    d=s.get("encounter")
    if not d:return {}
    result={}
    affinity=u.get("stability_preference",d["stability_affinity"].get(u["archetype"]))
    if affinity not in ("stable","unstable"):affinity=None
    stability=(d["stability"]+u.get("stability",70))/2
    if affinity:
        pref=(stability-50)/50*(1 if affinity=="stable" else -1)
        result={"defense" if affinity=="stable" else "initiative":.10*pref}
    signal=d.get("signal_resource")
    if signal and signal in u.get("resources",{}):
        pool=u["resources"][signal];quality=pool["current"]/max(1,pool["max"])
        # Stable transmission assists precision and resistance; low stability
        # never deletes a character nor removes the fallback action.
        weak=(.5-quality)*.12 if quality<.5 else 0
        bonus=(quality-.5)*.10 if quality>.5 else 0
        if affinity=="unstable":
            result["initiative"]=result.get("initiative",0)+weak
        else:
            result["accuracy"]=result.get("accuracy",0)-weak
            result["status_resistance"]=result.get("status_resistance",0)+bonus-weak
    rating=d.get("audience",{}).get("resource")
    if rating and rating in u.get("resources",{}):
        pool=u["resources"][rating];enthusiasm=pool["current"]/max(1,pool["max"])
        if enthusiasm>=.6:result["attack"]=result.get("attack",0)+.05*enthusiasm
    for r in _active_defs(s,u):
        for k,v in r.get("mods",{}).items():result[k]=result.get(k,0)+v
    return {k:clamp(v,-.25,.25) for k,v in result.items()}

def reverse_initiative(s):
    r=sorted((r for r in _active_defs(s) if r.get("initiative_order")),key=lambda r:(-r.get("priority",0),r["id"]))
    return bool(r and r[0]["initiative_order"]=="reverse")

def resource_regen(s,u,id):
    return clamp(sum(r.get("resource_regen",{}).get(id,0) for r in _active_defs(s,u)),-2,2)

def blocked_status(s,u,id):return any(id in r.get("blocked_statuses",[]) for r in _active_defs(s,u))
def echo(s,u,op):return min(.20,sum(r.get("echo_"+op,0) for r in _active_defs(s,u)))

def clear_statuses(s,u,ids,log):
    for e in list(u["effects"]):
        if e["id"] in ids:
            u["effects"].remove(e)
            log(s,"encounter_clear",u["id"],u["id"],status=e["id"])

def _remove(s,rid,log,reason):
    d=s["encounter"]
    old=next((x for x in d["active_rules"] if x["id"]==rid),None)
    if not old:return False
    d["active_rules"].remove(old)
    _event(s,log,"encounter_rule_end",rule=rid,name=old["name"],reason=reason)
    return True

def activate(s,rid,log):
    d=s.get("encounter")
    if not d or rid not in d["definitions"] or d["activations"].get(rid,0)>=3:return False
    defs=d["definitions"];r=defs[rid]
    if any(x["id"]==rid for x in d["active_rules"]):return False
    def key(x):return (-defs[x]["priority"],x) if "priority" in defs[x] else (0,x)
    conflicts=[x["id"] for x in d["active_rules"] if x["id"] in r.get("conflicts",[]) or rid in defs[x["id"]].get("conflicts",[])]
    if any(key(x)<key(rid) for x in conflicts):
        _event(s,log,"encounter_rule_end",rule=rid,name=r["name"],reason="higher_priority_conflict")
        return False
    rest=[x["id"] for x in d["active_rules"] if x["id"] not in conflicts]
    if len(rest)>=d["max_active"]:
        lower=max(rest,key=key)
        if key(lower)<key(rid):return False
        conflicts.append(lower)
    for x in conflicts:_remove(s,x,log,"priority")
    d["activations"][rid]=d["activations"].get(rid,0)+1
    d["pending_rules"]=[x for x in d["pending_rules"] if x["id"]!=rid]
    d["active_rules"].append({"id":rid,"name":r["name"],"description":r["description"],"priority":r.get("priority",0),
                              "remaining":r["duration"],"end_round":s["round"]+r["duration"]})
    # Explicitly bounded and symmetric; no recursive status/ability calls.
    for u in s["units"]:
        if matches(u,r):clear_statuses(s,u,r.get("clear_statuses",[]),log)
    _event(s,log,"encounter_rule_start",rule=rid,name=r["name"],description=r["description"],duration=r["duration"])
    return True

def _triggered(s,t):
    d=s["encounter"]
    return bool(t) and s["round"]>=t.get("round",1) and t.get("stability_min",0)<=d["stability"]<=t.get("stability_max",100) and ("scene" not in t or d["scene"]==t["scene"]) and ("phase" not in t or (s.get("boss",{}).get("phase") or d["layer"]+1)>=t["phase"])

def schedule(s,log,opening=False):
    d=s.get("encounter")
    if not d:return
    for rid,r in sorted(d["definitions"].items(),key=lambda x:(-x[1].get("priority",0),x[0])):
        if rid in d["auto_seen"] or not _triggered(s,r.get("trigger",{})):continue
        d["auto_seen"].append(rid)
        if opening and r.get("trigger",{}).get("round")==1:
            activate(s,rid,log);continue
        if any(x["id"]==rid for x in d["active_rules"]):continue
        d["pending_rules"].append({"id":rid,"name":r["name"],"description":r["description"],"round":s["round"]+1})
        _event(s,log,"encounter_rule_warning",rule=rid,name=r["name"],description=r["description"],starts=s["round"]+1)

def change_stability(s,delta,log):
    d=s.get("encounter")
    if not d:return
    old=d["stability"];d["stability"]=clamp(old+delta)
    if d["stability"]!=old:_event(s,log,"encounter_stability",stability=d["stability"],delta=d["stability"]-old)

def _warn_layer(s,log):
    d=s["encounter"];i=d["layer"]+1
    if i>=len(d["layers"]):return
    row=d["layers"][i]
    _event(s,log,"encounter_layer_warning",name=row["name"] if not row.get("false_awakening") else "Unstable ending",next_layer=i+1,
           description=row.get("description","A further reality may follow."),trigger_round=row.get("trigger_round"),boss_phase=row.get("boss_phase"))

def _enter(s,i,log,opening=False):
    d=s["encounter"];row=d["layers"][i]
    d.update(layer=i,layer_name=row["name"],background=row.get("background",d["scene"]))
    if not opening and d.get("replace_active_on_layer"):
        # A monotone programme transition supersedes previous programme rules,
        # without recursively entering another phase or reapplying a turn.
        for rule in list(d["active_rules"]):_remove(s,rule["id"],log,"programme_changed")
    if "stability" in row:change_stability(s,row["stability"]-d["stability"],log)
    from . import combat_resources as resources
    for u in s["units"]:
        if u["hp"]<=0:continue
        clear_statuses(s,u,row.get("clear_statuses",[]),log)
        for rid,delta in row.get("resource_delta",{}).items():resources.event(s,u,u,rid,resources.change(u,rid,delta),log)
    for rid in row.get("rules",[]):activate(s,rid,log)
    if row.get("enemy_form") and ("allowed_forms" not in d or row["enemy_form"] in d["allowed_forms"]):
        from .combat_extended import shapeshift
        enemy=next((u for u in s["units"] if u["side"]=="B" and u["hp"]>0 and u.get("boss")),None) or next((u for u in s["units"] if u["side"]=="B" and u["hp"]>0 and not u.get("summon")),None)
        if enemy:shapeshift(s,enemy,{"form":row["enemy_form"],"duration":row.get("enemy_form_duration",2)},log)
    _event(s,log,"encounter_layer",layer=i+1,name=row["name"],description=row.get("description",""),background=d["background"])
    if not opening:_warn_layer(s,log)

def _next(s):
    d=s.get("encounter")
    if not d or d["layer"]+1>=len(d["layers"]):return None
    return d["layers"][d["layer"]+1]

def checkpoint(s,log):
    row=_next(s)
    if row and (("boss_phase" in row and s.get("boss",{}).get("phase",0)>=row["boss_phase"]) or ("trigger_round" in row and s["round"]>=row["trigger_round"])):
        _enter(s,s["encounter"]["layer"]+1,log)
    if s.get("encounter"):schedule(s,log)

def round_start(s,log):
    d=s.get("encounter")
    if not d or s["round"]<=d["last_round"]:return
    d["last_round"]=s["round"]
    for r in list(d["active_rules"]):
        r["remaining"]=max(0,r["end_round"]-s["round"])
        if not r["remaining"]:_remove(s,r["id"],log,"expired")
    for r in sorted(list(d["pending_rules"]),key=lambda x:(-d["definitions"][x["id"]].get("priority",0),x["id"])):
        if r["round"]<=s["round"] and r in d["pending_rules"]:
            d["pending_rules"].remove(r)
            activate(s,r["id"],log)
    change_stability(s,d["round_delta"],log)
    for u in s["units"]:
        if u["hp"]>0 and not u.get("summon"):u["stability"]=clamp(u.get("stability",70)+d["individual_round_delta"])
    checkpoint(s,log)

def false_awakening(s,log):
    """Only invoked after all opponents are down, before final rewards.
    Reuses one prior non-summoned enemy and advances monotone layer index."""
    row=_next(s)
    if not row or not row.get("false_awakening"):return False
    alive_a=any(u["side"]=="A" and u["hp"]>0 and not u.get("summon") for u in s["units"])
    enemies=[u for u in s["units"] if u["side"]=="B" and not u.get("summon")]
    if not alive_a or not enemies or any(u["hp"]>0 for u in enemies):return False
    u=next((x for x in enemies if x.get("boss")),enemies[0])
    fraction=row.get("hp_fraction",.30)
    boss=s.get("boss")
    if boss and boss.get("boss_unit")==u["id"]:
        fraction=min(fraction,boss["phases"][-1]["threshold"])
        boss.update(defeated=False,phase=len(boss["phases"]),countdown=2,telegraph=boss["phases"][-1]["telegraph"])
    # No HP from the old layer, no bonus rewards, no extra action.
    u.update(hp=max(1,round(u["max_hp"]*fraction)),shield=0,effects=[],cooldowns={},ap=2,stun_guard=1)
    u.pop("temporary_form",None);u.pop("temporary_copy",None)
    _event(s,log,"false_awakening",name=row["name"],target=u["id"])
    _enter(s,s["encounter"]["layer"]+1,log)
    return True

def action_resource_gain(s,u,a,log):
    from . import combat_resources as resources
    ops={e["op"] for e in a["effects"]}
    totals={}
    for rule in _active_defs(s,u):
        for row in rule.get("action_resources",[]):
            if ops.intersection(row["ops"]):totals[row["resource"]]=min(2,totals.get(row["resource"],0)+row["amount"])
    for rid,v in totals.items():resources.event(s,u,u,rid,resources.change(u,rid,v),log)

def ability(s,u,a,log):
    d=s.get("encounter");e=a.get("encounter_effect")
    if not d or u["hp"]<=0:return
    action_resource_gain(s,u,a,log)
    audience_gain(s,u,a,log)
    if not e:return
    if e.get("stability_delta"):change_stability(s,e["stability_delta"],log)
    if e.get("individual_delta"):u["stability"]=clamp(u.get("stability",70)+e["individual_delta"])
    if e.get("counter"):
        rid=e["counter"]
        if not _remove(s,rid,log,"countered"):
            d["pending_rules"]=[x for x in d["pending_rules"] if x["id"]!=rid]
        if rid not in d["auto_seen"]:d["auto_seen"].append(rid)
    if e.get("activate"):activate(s,e["activate"],log)
    clear_statuses(s,u,e.get("clear_statuses",[]),log)
    row=_next(s)
    if e.get("advance_layer") and row and "trigger_round" in row and s["round"]>=row["trigger_round"]-1:
        _enter(s,d["layer"]+1,log)
    schedule(s,log)

def audience_profile(s):
    d=s.get("encounter",{});cfg=d.get("audience")
    if not cfg:return None
    ids=cfg["rule_profiles"]
    active=sorted((r for r in d["active_rules"] if r["id"] in ids),key=lambda r:(-r["priority"],r["id"]))
    pid=ids[active[0]["id"]] if active else cfg["default_profile"]
    return next(x for x in cfg["profiles"] if x["id"]==pid)

def audience_delta(s,u,a):
    d=s.get("encounter",{});cfg=d.get("audience")
    if not cfg or u.get("summon") or u["hp"]<=0 or cfg["resource"] not in u.get("resources",{}):return 0
    if a["id"] in ("basic","wait"):return 0
    profile=audience_profile(s)
    if not profile:return 0
    marks=d["audience_marks"].get(u["id"],{})
    if marks.get("round")==s["round"]:return 0
    # Alternating a pair still cannot farm the same skill every round.
    # No extra actions count, recent per-actor uses tracked with finite keys,
    # and identical abilities used within the previous two rounds tire viewers.
    last=marks.get("recent",{}).get(a["id"],-100)
    if s["round"]-last<=2:return -1
    ops={x["op"] for x in a.get("effects",[])}
    if not ops or ops=={"ap"}:return 0
    modifier=clamp(sum(r.get("audience_delta",0) for r in _active_defs(s,u)),-1,1) if d.get("audience_modifiers") else 0
    if a["id"] in ("operation_rating_segment","operation_rating_interview","operation_rating_demonstration"):return max(0,1+int(bool(ops.intersection(profile["ops"])))+modifier)
    favored=bool(ops.intersection(profile["ops"]))
    cast=u.get("archetype") in profile["classes"]
    return clamp((2 if favored and cast else 1 if favored or cast else 0)+modifier,0,2)

def audience_gain(s,u,a,log):
    cfg=s.get("encounter",{}).get("audience")
    if not cfg or u.get("summon") or u["hp"]<=0 or a["id"] in ("basic","wait"):return
    marks=s["encounter"]["audience_marks"].setdefault(u["id"],{"recent":{}})
    if marks.get("round")==s["round"]:return
    delta=audience_delta(s,u,a)
    marks["round"]=s["round"]
    marks["recent"]={k:v for k,v in marks["recent"].items() if s["round"]-v<=2}
    marks["recent"][a["id"]]=s["round"]
    if delta:
        from . import combat_resources as resources
        value=resources.change(u,cfg["resource"],delta)
        resources.event(s,u,u,cfg["resource"],value,log)
        if value:_event(s,log,"audience_response",name=audience_profile(s)["name"],actor_id=u["id"],delta=value)

def team_rating(s,side):
    cfg=s.get("encounter",{}).get("audience")
    if not cfg:return 0
    us=[u for u in s["units"] if u["side"]==side and not u.get("summon")]
    ratios=[u["resources"][cfg["resource"]]["current"]/max(1,u["resources"][cfg["resource"]]["max"]) if u["hp"]>0 and cfg["resource"] in u.get("resources",{}) else 0 for u in us]
    return round(100*sum(ratios)/max(1,len(ratios)))

def ai_score(s,u,a):
    d=s.get("encounter");e=a.get("encounter_effect",{})
    if not d:return 0
    score=audience_delta(s,u,a)*1.0 if d.get("audience") else 0
    if not e:return score
    affinity=u.get("stability_preference",d["stability_affinity"].get(u["archetype"]))
    if affinity not in ("stable","unstable"):affinity=None
    delta=e.get("stability_delta",0)+e.get("individual_delta",0)*.5
    if affinity:score+=clamp(delta*(1 if affinity=="stable" else -1)*.25,-5,5)
    if e.get("counter") and any(x["id"]==e["counter"] for x in d["active_rules"]+d["pending_rules"]):score+=3
    if e.get("activate") and not any(x["id"]==e["activate"] for x in d["active_rules"]) and d["activations"].get(e["activate"],0)<3:score+=3
    return score

def public(s):
    d=s.get("encounter")
    if not d:return None
    out={k:copy.deepcopy(d[k]) for k in ("version","scene","stability","stability_name","max_active","layer","layer_count","layer_name","background","active_rules","pending_rules","history")}
    if d.get("audience"):
        profile=audience_profile(s)
        out["audience"]={"profile":copy.deepcopy(profile),"rating":{"A":team_rating(s,"A"),"B":team_rating(s,"B")}}
    return out
