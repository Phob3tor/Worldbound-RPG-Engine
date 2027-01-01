"""Deterministic, bounded, abstract RPG combat. No real-world tactics or physical model."""
from . import duels,temporal,encounter_rules as encounter,operations as ops,processes as pflow,debate,team_support
import copy,random,math,time
from .rpg import stats,ability_compatible
from .faction_rules import faction_fields
from .groupings import group_fields,innate_passives
from .content import abilities,read,settings,DAMAGE
from .synergies import configure_battle,damage_combo
from .bosses import boss_damage,boss_after_damage,boss_turn,boss_heal_room,attach as attach_boss
from .raids import attach_stage
from .tower import attach as attach_tower
from .bounties import attach as attach_bounty
from . import combat_metrics as metrics
from .challenges import attach as attach_challenge
from .tactics import priority,ranked_actions
from . import combat_resources as resources,combat_summons as summons,combat_extended as extended,environment_hazards as hazards
from .individualization import aggregate_effects as individual_effects,healing_multiplier,damage_multiplier,regeneration_amount
BASIC={"id":"basic","name":"Basic Action","target":"enemy","category":"direct","ap":0,"cooldown":0,"accuracy":.96,"critical":True,"effects":[{"op":"damage","power":.85,"type":"melee"}]}
WAIT={"id":"wait","name":"Wait","target":"self","category":"buff","ap":0,"cooldown":0,"accuracy":1,"critical":False,"effects":[{"op":"ap","power":1}]}
def clamp(v,lo,hi):return max(lo,min(hi,v))
def log(s,kind,actor=None,target=None,**kw):
    event={"round":s["round"],"kind":kind,"actor":actor,"target":target,**kw}
    s["log"].append(event)
    if len(s["log"])>1500:s["log"]=s["log"][-1500:]
    s["last_events"].append(event)
    if kind=="heal" and target is not None:
        metrics.bump(get(s,target),"healing_received",max(0,kw.get("amount",0)))
    if s.get("operation"):ops.observe(s,kind,actor,target,kw)
    if s.get("team_support") and kind in ("damage","heal","down"):team_support.observe(s,kind,actor,target,kw,log)
    if kind=="finish" and s.get("processes"):pflow.finish(s)
    if kind=="finish" and s.get("debate"):debate.resolve(s,log)
def rng(s):
    # deterministic per action/event; no unsafe serialized Python RNG
    r=random.Random((s["seed"]<<20)^s["random_index"]);s["random_index"]+=1;return r
def get(s,id):return next((u for u in s["units"] if u["id"]==id),None)
def live(s,side=None):return [u for u in s["units"] if u["hp"]>0 and (side is None or u["side"]==side)]
def statuses():return {x["id"]:x for x in read("status_effects")}
def has(u,k,s=None):return any(e["id"]==k for e in (resources.active_statuses(s,u) if s is not None else u["effects"]))

def flag_effects(s,u,flag,legacy=None):
    """Match declared status semantics, including snapshots from older saves."""
    return [e for e in resources.active_statuses(s,u) if (legacy is not None and e["id"]==legacy) or s["statuses"].get(e["id"],{}).get(flag) is True]

def basic_type(s):return s.get("combat_rules",{}).get("basic_type","melee")

def pressure(s):
    """Late-battle, symmetric pressure configured by the module.
    Old snapshots and modules without rules have exactly neutral modifiers."""
    rule=s.get("combat_rules",{}).get("attrition")
    if not rule:return 1.,1.
    n=max(0,s["round"]-rule["start"]+1)
    return 1+min(rule["damage_cap"],n*rule["damage_per_round"]),1-min(rule["recovery_cap"],n*rule["recovery_per_round"])

def can_revive(s,u):return not u.get("summon") and not u.get("boss") and u.get("revive_count",0)<s.get("combat_rules",{}).get("revive_cap",1000000) and (not s.get("processes") or u.get("process_revive_block_until",0)<s["round"])

def mods(s,u):
    result=dict(u.get("synergy_mods",{}));st=s["statuses"]
    synergy=u.get("trait_effects",{}).get("team_synergy",0)
    if synergy and result:result={k:v*(1+synergy) for k,v in result.items()}
    for k,v in u.get("habitat_mods",{}).items():result[k]=result.get(k,0)+v
    if s.get("duel") or s.get("resource_pressure") or u.get("time_mods"):
        for source in (duels.mods(s,u),temporal.pressure_mods(s,u),u.get("time_mods",{})):
            for k,v in source.items():result[k]=result.get(k,0)+v
    # Leadership is a bounded living-team aura, not a summon or a new
    # relationship. Existing battle snapshots have no trait_effects fields.
    team_bonus=clamp(sum(m.get("trait_effects",{}).get("team_support",0) for m in live(s,u["side"]) if m is not u and not m.get("summon")),-.06,.06)
    if team_bonus:
        for k in ("attack","defense"):result[k]=result.get(k,0)+team_bonus
    for x in resources.active_statuses(s,u):
        for k,v in st.get(x["id"],{}).get("mods",{}).items():result[k]=result.get(k,0)+v*x["stacks"]
    for k,v in extended.form_mods(s,u).items():result[k]=result.get(k,0)+v
    if s.get("encounter"):
        for k,v in encounter.mods(s,u).items():result[k]=result.get(k,0)+v
    if s.get("operation"):
        for k,v in ops.mods(s,u).items():result[k]=result.get(k,0)+v
    if s.get("processes"):
        for k,v in pflow.mods(s,u).items():result[k]=result.get(k,0)+v
    if s.get("team_support"):
        for k,v in team_support.mods(s,u).items():result[k]=result.get(k,0)+v
    for p in resources.active_passives(u):
        if p["op"]=="passive_mod":result[p["stat"]]=result.get(p["stat"],0)+p["power"]
    result["attack"]=result.get("attack",0)+sum(p["power"] for mate in live(s,u["side"]) for p in resources.active_passives(mate) if p["op"]=="team_attack")
    return result
def typed_status_resistance(s,u,typ):
    """Optional data-driven temporary damage-type resistance. A status may
    adjust individual damage types, but cumulative shifts remain bounded and
    legacy snapshots lacking the field retain exactly their prior behavior."""
    return clamp(sum(s["statuses"].get(e["id"],{}).get("resistance_mods",{}).get(typ,0)*e.get("stacks",1) for e in resources.active_statuses(s,u)),-.30,.30)
def val(s,u,k):
    b=u["stats"].get(k,0);m=mods(s,u).get(k,0)
    if k in ("attack","defense","initiative","hp"):return max(1,b*(1+m))
    return b+m
def make_unit(c,side,index,formation,defs,resource_rules=None):
    st=copy.deepcopy(c["state"]);base=stats(st);passive=[]
    academy=c.get("academy_effects") if read("combat_rules",{}).get("debate") else None
    if academy:
        for k,v in academy.get("mods",{}).items():
            if k in ("defense","initiative","attack","healing_power","precision") and type(v) in (float,int) and math.isfinite(v):
                if k in ("healing_power","precision"):base[k]=base.get(k,0)+clamp(v,0,.04)
                elif k in base:base[k]*=1+clamp(v,0,.04)
    # Optional researched artifact associations are server-owned snapshots;
    # do not mutate inventory, and never apply them to opt-out worlds.
    artifact=c.get("artifact_effects") if c.get("artifact_effects") and read("discovery_museum",{}).get("enabled") else None
    if isinstance(artifact,dict):
        mods=artifact.get("mods",{})
        if isinstance(mods,dict):
            for k,v in mods.items():
                if k in ("defense","initiative","precision") and type(v) in (float,int) and math.isfinite(v):
                    if k=="precision":base[k]=clamp(base.get(k,0)+clamp(v,-.04,.04),0,1)
                    elif k in base:base[k]*=1+clamp(v,-.04,.04)
    # Optional character modifications exist only in module-authorized snapshots.
    # Projection is recalculated from validated installed summaries. Old worlds
    # do not execute this branch, and battle actions never edit saved abilities.
    implant=None
    if read("implants",{}).get("enabled") and (st.get("implants") or st.get("organic_development")):
        from .implants import implant_effects
        implant=implant_effects(st)
        if isinstance(implant,dict):
            relative={"hp","attack","defense","initiative"}
            additive={"precision","healing_power","shield_power","status_accuracy","status_resistance","accuracy","evasion","crit","resistance"}
            for k,v in implant.get("mods",{}).items():
                if type(v) not in (int,float) or not math.isfinite(v):continue
                v=clamp(v,-.12,.12)
                if k in relative and k in base:base[k]*=1+v
                elif k in additive:base[k]=base.get(k,0)+v
            # Pure-organic recovery and initial protection are authored as
            # bounded passive effects; cannot create extra actions or allies.
            passive_totals={}
            for e in implant.get("passive_effects",[]):
                if not isinstance(e,dict) or set(e)!={"op","power"}:continue
                op=e["op"];v=e["power"]
                cap={"round_heal":.04,"opening_shield":.10}.get(op)
                if cap is None or type(v) not in (float,int) or not math.isfinite(v) or v<=0:continue
                passive_totals[op]=min(cap,passive_totals.get(op,0)+v)
            passive.extend({"op":op,"power":v} for op,v in passive_totals.items())
            for k,v in implant.get("resource_mods",{}).items():
                if type(v) is int and k in {r["id"] for r in (resource_rules or read("combat_resources",{})).get("definitions",[])}:
                    key="resource_max:"+k;base[key]=base.get(key,0)+clamp(v,-3,3)
    from .talents import bonuses as talent_bonuses
    talent=talent_bonuses(st)
    gained=[k.split(":",1)[1] for k,v in talent.items() if k.startswith("unlock_ability:") and v>=1 and k.split(":",1)[1] in defs and defs[k.split(":",1)[1]]["category"]=="passive"]
    native=set(innate_passives(st));ordinary=[*st.get("passives",[]),*gained]
    for id in dict.fromkeys([*ordinary,*sorted(native)]):
        if id in defs and defs[id]["category"]=="passive" and not (id.startswith("implant_") and read("implants",{}).get("enabled")):
            learned=id in ordinary and ability_compatible(st,defs[id],allow_legacy=True)
            if not learned and id not in native:continue
            level=min(defs[id].get("max_level",5),st.get("abilities",{}).get(id,1)+int(talent.get("ability_level:"+id,0))) if learned else 1
            for e in defs[id]["effects"]:
                e=copy.deepcopy(e);e["power"]=e.get("power",0)*(1+.08*(level-1));passive.append(e)
    from .gear_rules import equipment_passives
    passive.extend(equipment_passives(st))
    from .frontier_systems import binding_passives
    passive.extend(binding_passives(st))
    hp=round(base["hp"]*(1+sum(e["power"] for e in passive if e["op"]=="passive_mod" and e.get("stat")=="hp")))
    formation=formation if formation in ("front","mid","back") else "mid"
    if formation=="front":base["defense"]*=1.08
    if formation=="back":base["initiative"]*=1.05
    unit={"id":f"{side}{index}","character":c.get("id"),"name":c["name"],"archetype":st["archetype"],"ai_priority":priority(st),"portrait":c.get("portrait"),"portrait_key":c.get("portrait_key"),"gender":st.get("gender"),"appearance_seed":st.get("seed"),**faction_fields(st),**group_fields(st),"rank":st["rank"],"level":st["level"],"side":side,"formation":formation,"stats":base,"max_hp":hp,"hp":hp,"ap":3,"shield":round(hp*sum(e["power"] for e in passive if e["op"]=="opening_shield")*(1+base.get("shield_power",0))),"effects":[],"cooldowns":{},"abilities":[id for id in st.get("loadout",[]) if id in defs and ability_compatible(st,defs[id],allow_legacy=True)],"ability_levels":st.get("abilities",{}),"passive_effects":passive,"resistances":st.get("resistances",{}),"stun_guard":0,"survived":False,"record":{"damage":0,"taken":0,"healing":0,"kills":0,"crits":0,"effects":0,"uses":{}}}
    if isinstance(artifact,dict) and read("carnival_curiosities",{}).get("enabled"):
        mask=artifact.get("mask_ability")
        if isinstance(mask,str) and mask.startswith("mask_") and mask in defs and mask not in unit["abilities"]:
            unit["abilities"].append(mask)
            unit["ability_levels"][mask]=1
    if read("implants",{}).get("enabled"):
        # Never accept an implant-only ability merely because a saved learned
        # list named it. Only a verified currently installed component grants it.
        unit["abilities"]=[k for k in unit["abilities"] if not k.startswith("implant_")]
        if isinstance(implant,dict):
            granted=[k for k in implant.get("abilities",[]) if isinstance(k,str) and k.startswith("implant_") and k in defs and defs[k]["category"]!="passive"]
            granted=list(dict.fromkeys(granted))[:16]
            unit["implant_abilities"]=granted
            unit["abilities"].extend(granted)
            for k in granted:unit["ability_levels"][k]=1
            rids={r["id"] for r in (resource_rules or read("combat_resources",{})).get("definitions",[])}
            unit["implant_granted_resources"]=sorted(({r for k in granted for r in defs[k].get("resource_costs",{})}|set(implant.get("resource_mods",{})))&rids)
            unit["implant_modifiers"]={k:copy.deepcopy(v) for k,v in implant.get("ability_modifiers",{}).items() if k in unit["abilities"] and k not in granted and isinstance(v,dict)}
            unit["implant_summary"]={k:copy.deepcopy(implant[k]) for k in ("capacity_used","capacity","power_use","heat_load","tags","synergies","current_body_form","organic") if k in implant}
    if academy and isinstance(academy.get("mentor"),str):unit["debate_mentor"]=academy["mentor"]
    if isinstance(st.get("alternative_portraits"),dict) and st["alternative_portraits"]:
        allowed={f["id"] for f in read("combat_rules",{}).get("forms",[])}
        profile=read("species",{}).get(st.get("faction_id"),{})
        subtype=next((x for x in profile.get("subtypes",[]) if x["id"]==st.get("subtype")),{})
        mapping={x["value"]:x.get("combat_form") for x in subtype.get("forms",[]) if x.get("combat_form") in allowed}
        # Only exact authored appearance matches; a missing alternative
        # keeps the original character image rather than inventing a face.
        unit["alternative_portraits"]={mapping[k]:v for k,v in st["alternative_portraits"].items() if k in mapping and isinstance(v,str) and v}
        if read("carnival_identity",{}).get("enabled") and unit["alternative_portraits"].get("guest_form"):
            guest=unit["alternative_portraits"]["guest_form"]
            for form in ("mask_switch","veiled_switch"):
                if form in allowed:unit["alternative_portraits"].setdefault(form,guest)
        if read("broadcast_identity",{}).get("enabled") and unit["alternative_portraits"].get("guest_form"):
            guest=unit["alternative_portraits"]["guest_form"]
            # This authored alternative is a hand-painted representation of the
            # same subject. Never reinterpret it as unrelated human anatomy.
            if "cel_switch" in allowed:unit["alternative_portraits"].setdefault("cel_switch",guest)
            if "cartoon_monster_switch" in allowed and st.get("species") in ("practical_effect_monster","cartoon_creature","stop_motion_entity"):
                unit["alternative_portraits"].setdefault("cartoon_monster_switch",guest)
    from .anatomy import unit_facts
    anatomical=unit_facts(st)
    if anatomical:
        unit.update(anatomical)
        for k,v in anatomical["anatomy_damage_resistances"].items():unit["resistances"][k]=clamp(unit["resistances"].get(k,0)+v,-.5,.65)
    if st.get("patron_id"):unit["patron_id"]=st["patron_id"]
    if st.get("species"):
        unit.update({k:st[k] for k in ("species","subtype","form") if k in st})
        # Effective innate status affinity is authoritative module content,
        # not a mutable field from a portrait, biography, or imported save.
        unit["status_resistances"]=dict(read("species",{}).get(unit["faction_id"],{}).get("status_resistances",{}))
    for k,v in talent.items():
        kind,_,key=k.partition(":")
        if kind=="damage_resistance":unit["resistances"][key]=min(.65,unit["resistances"].get(key,0)+v)
        elif kind=="status_resistance" and key:
            sr=unit.setdefault("status_resistances",{});sr[key]=min(.65,sr.get(key,0)+v)
        elif kind=="damage_bonus":unit.setdefault("talent_damage",{})[key]=v
        elif k in ("opening_shield","round_heal","team_attack","kill_ap"):
            unit["passive_effects"].append({"op":k,"power":v})
            if k=="opening_shield":unit["shield"]=min(unit["max_hp"],unit["shield"]+round(unit["max_hp"]*v*(1+base.get("shield_power",0))))
        elif kind=="ability_level" and key in unit["abilities"] and key in defs:
            unit["ability_levels"][key]=min(defs[key].get("max_level",5),unit["ability_levels"].get(key,1)+int(v))
        elif kind=="cooldown" and key in defs:
            unit.setdefault("talent_cooldown",{})[key]=int(v)
        elif kind=="unlock_ability" and v>=1 and key in defs and defs[key]["category"]!="passive" and ability_compatible(st,defs[key],allow_legacy=True):
            if key not in unit["abilities"] and len(unit["abilities"])<8:unit["abilities"].append(key)
    from .gear_rules import equipment_resistances
    for key,value in equipment_resistances(st).items():unit["resistances"][key]=min(.65,unit["resistances"].get(key,0)+value)
    traits=individual_effects(st)
    for key,value in traits.items():
        if key.startswith("resistance:"):
            typ=key.split(":",1)[1];unit["resistances"][typ]=clamp(unit["resistances"].get(typ,0)+value,-.5,.65)
    conditional={k:v for k,v in traits.items() if k in ("team_synergy","team_support","resource_regen","low_hp_healing","low_hp_damage","last_ally_damage","support_healing")}
    if conditional:unit["trait_effects"]=conditional
    resources.assign(unit,st,read("combat_resources",{}) if resource_rules is None else resource_rules)
    if any(p.get("resource_condition") for p in unit["passive_effects"]):unit["resource_passive_conditions"]=True
    if st.get("agent_dossier") and read("combat_rules",{}).get("operations"):ops.cover_init(unit,st,defs,ability_compatible)
    return unit
def make_battle(a,b,seed,mode="arena",difficulty="normal",formations=None,control="A",max_rounds=None,initial=None,synergy_factions=None,synergy_enabled=True,synergy_rules=None,boss_setup=None,raid_setup=None,tower_setup=None,bounty_setup=None,relationship_pairs=None,builtin_factions_enabled=True,challenge_setup=None,scene_condition=None,duel=False,time_state=None,mission_conditions=None,encounter_setup=None,operation_setup=None,process_setup=None,debate_setup=None,team_support_setup=None,custom_snapshot=None):
    if duel and (len(a)!=1 or len(b)!=1 or not duels.enabled()):raise ValueError("Duel requires an enabled module and exactly one participant per side")
    if not (1<=len(a)<=5 and 1<=len(b)<=5):raise ValueError("Teams require 1–5 characters")
    defs=abilities();formations=formations or {}
    resource_rules=read("combat_resources",{});summon_rules=read("summons",{})
    if summon_rules:defs={**defs,**{a["id"]:a for t in summon_rules["templates"] for a in t.get("skills",[])}}
    if read("carnival_curiosities",{}).get("enabled"):
        requested={c.get("artifact_effects",{}).get("mask_ability") for c in [*a,*b] if isinstance(c.get("artifact_effects"),dict) and isinstance(c["artifact_effects"].get("mask_ability"),str)}
        if requested:
            from .carnival_curiosities import mask_ability_defs
            defs={**defs,**{k:v for k,v in mask_ability_defs().items() if k in requested and k not in defs}}
    if read("implants",{}).get("enabled") and any(c.get("state",{}).get("implants") for c in [*a,*b]):
        from .implants import ability_defs
        defs={**defs,**{k:v for k,v in ability_defs().items() if k not in defs}}
    rules=read("combat_rules",{})
    if "basic_type" not in rules and "melee" not in DAMAGE:
        # A newly installed world with an entirely different damage vocabulary
        # can omit optional combat rules; its first damage type is a safe default.
        rules={**rules,"basic_type":next(iter(DAMAGE))}
    basic=copy.deepcopy(BASIC)
    if rules:
        basic["name"]=rules.get("basic_name",basic["name"])
        basic["effects"][0]["type"]=rules.get("basic_type","melee")
    s={"seed":int(seed),"random_index":0,"tactics_version":1,"round":1,"round_limit":min(100,max(1,int(max_rounds or settings()["max_rounds"]))),"turn":0,"order":[],"units":[],"abilities":{**defs,"basic":basic,"wait":WAIT},"statuses":statuses(),"mode":mode,"difficulty":difficulty,"control":control,"winner":None,"status":"active","log":[],"last_events":[],"started_at":time.time(),"rewards":None}
    if rules:s["combat_rules"]=copy.deepcopy(rules)
    if mission_conditions:s["mission_conditions"]=copy.deepcopy(mission_conditions)
    if any(st.get("resource_condition") for st in s["statuses"].values()):s["resource_status_conditions"]=True
    if any(st.get("resource_upkeep",{}).get("timing","turn")=="turn" for st in s["statuses"].values() if st.get("resource_upkeep")):s["resource_turn_upkeep"]=True
    if any(r.get("regen_timing")=="round" for r in resource_rules.get("definitions",[])) or any(st.get("resource_upkeep",{}).get("timing")=="round" for st in s["statuses"].values()):s["resource_round_hooks"]=True
    if any(t.get("lifetime",summon_rules.get("lifetime"))=="rounds" for t in summon_rules.get("templates",[])):s["summon_round_hooks"]=True
    if extended.configured(rules,defs,s["statuses"]):
        s["extended_combat_version"]=1
        s["abilities"]["basic"]={**s["abilities"]["basic"],"ability_type":"standard"}
        s["abilities"]["wait"]={**s["abilities"]["wait"],"ability_type":"standard"}
    for side,team in (("A",a),("B",b)):
        for i,c in enumerate(team):s["units"].append(make_unit(c,side,i,formations.get(side,{}).get(c.get("id"),"mid"),defs,resource_rules))
    if custom_snapshot is not None:
        from .custom_combat_rules import configure_difficulty
        configure_difficulty(s,custom_snapshot,boss_setup,mission_conditions,operation_setup)
    from .anatomy import config as anatomy_config
    anatomy_cfg=anatomy_config()
    if anatomy_cfg:s["anatomy_withdraw_statuses"]=[v["withdraw_status"] for v in anatomy_cfg["movements"].values() if v.get("withdraw_status")]
    if synergy_enabled:configure_battle(s,synergy_factions,synergy_rules,relationship_pairs,builtin_factions_enabled)
    summons.configure(s,summon_rules)
    used={id for u in s["units"] for id in u["abilities"]}
    if rules.get("operations"):
        for u in s["units"]:used.update(ops.cover_abilities(u))
    if extended.enabled(s):used.update(extended.form_abilities(rules))
    if summon_rules:
        used.update(id for t in summon_rules["templates"] for id in t.get("abilities",[]))
        used.update(a["id"] for t in summon_rules["templates"] for a in t.get("skills",[]))
    s["abilities"]={k:v for k,v in s["abilities"].items() if k in used or k in ("basic","wait")}
    if duel:duels.setup(s,log)
    if initial:
        for id,changes in initial.items():
            u=get(s,id)
            if not u:continue
            u["hp"]=round(u["max_hp"]*clamp(float(changes.get("hp_fraction",1)),.01,1));u["ap"]=clamp(int(changes.get("ap",3)),0,5)
            for effect in changes.get("statuses",[])[:5]:
                if effect in s["statuses"]:u["effects"].append({"id":effect,"turns":2,"stacks":1,"source":u["id"]})
    opening_shields={u["id"]:u["shield"] for u in s["units"]}
    if raid_setup:attach_stage(s,*raid_setup)
    if boss_setup:attach_boss(s,*boss_setup)
    if tower_setup:attach_tower(s,tower_setup)
    if bounty_setup:attach_bounty(s,bounty_setup)
    if challenge_setup:attach_challenge(s,challenge_setup)
    if scene_condition:
        from .anatomy import attach_habitat
        attach_habitat(s,scene_condition)
        from .world_rules import attach_scene_condition
        attach_scene_condition(s,scene_condition)
    temporal.setup(s,(scene_condition or {}).get("scene"),time_state,log,{f"{side}{i}":c["state"] for side,team in (("A",a),("B",b)) for i,c in enumerate(team)})
    resources.configure_environment(s,resource_rules)
    if rules.get("encounter") or encounter_setup:
        encounter.setup(s,rules.get("encounter",{}),read("encounter_layers",{}),(scene_condition or {}).get("scene"),encounter_setup,log)
    configured_process=process_setup if process_setup is not None else (mission_conditions or {}).get("processes",{})
    if rules.get("processes") or configured_process:pflow.setup(s,rules.get("processes",{}),configured_process,log)
    configured_debate=debate_setup if debate_setup is not None else (mission_conditions or {}).get("debate",{})
    if rules.get("debate") or configured_debate:debate.setup(s,rules.get("debate",{}),configured_debate,log,(scene_condition or {}).get("scene"))
    configured_support=team_support_setup if team_support_setup is not None else (mission_conditions or {}).get("team_support",{})
    if rules.get("team_support") or configured_support:team_support.setup(s,rules.get("team_support",{}),configured_support,log)
    configured_operation=operation_setup if operation_setup is not None else (mission_conditions or {}).get("operations",{})
    op_config=rules.get("operations",{})
    if (op_config and not op_config.get("opt_in",False)) or configured_operation or mode=="negotiation":
        if mode=="negotiation" and not s.get("debate"):configured_operation={**configured_operation,"negotiation":True}
        if duel and configured_operation.get("negotiation"):raise ValueError("Negotiation cannot run the tactical duel protocol")
        ops.setup(s,rules.get("operations",{}),configured_operation,log)
    metrics.initialize_report(s,opening_shields)
    if ops.negotiation(s):ops.negotiation_order(s);return s
    order(s);start_turn(s);return s
def order(s):
    if s.get("duel"):
        # Seeded tie-break only for opt-in single-participant duels. No shared RNG consumption.
        first=random.Random((s["seed"]<<9)^s["round"]^0xD0E1).choice(("A","B"))
        s["order"]=sorted([u["id"] for u in live(s)],key=lambda id:(-val(s,get(s,id),"initiative"),get(s,id)["side"]!=first))
    else:
        reverse=encounter.reverse_initiative(s) if s.get("encounter") else False
        s["order"]=summons.order_ids(s,sorted(live(s),key=lambda u:((1 if reverse else -1)*val(s,u,"initiative"),u["id"])))
    s["turn"]=0
def check_end(s):
    if s.get("mission_conditions",{}).get("protected_failed"):
        s.update(winner="B",status="complete",duration=round(time.time()-s["started_at"],3));log(s,"finish",winner="B");return True
    alive_a=any(not u.get("summon") for u in live(s,"A"));alive_b=any(not u.get("summon") for u in live(s,"B"))
    if alive_a and not alive_b and s.get("encounter") and encounter.false_awakening(s,log):return False
    if s.get("debate") and alive_a and alive_b and debate.check_end(s,log):return True
    if s.get("operation") and ops.check_end(s,alive_a,alive_b,log):return True
    if not alive_a or not alive_b:
        if not alive_a:summons.remove_team(s,"A",log)
        if not alive_b:summons.remove_team(s,"B",log)
        s["winner"]="A" if alive_a else "B" if alive_b else "draw";s["status"]="complete";s["duration"]=round(time.time()-s["started_at"],3);log(s,"finish",winner=s["winner"]);
        if s.get("duel"):s["duel"]["phase"]="complete"
        return True
    return False
def active(s):
    if s["status"]!="active" or s["turn"]>=len(s["order"]):return None
    return get(s,s["order"][s["turn"]])
def damage_raw(s,source,target,amount,typ,crit=False,counter=False):
    if target["hp"]<=0:return 0
    if s.get("team_support") and team_support.psychological(s,typ):return team_support.impact(s,source,target,amount,log)
    if flag_effects(s,target,"invulnerability"):
        log(s,"immune",source["id"] if source else None,target["id"],status=flag_effects(s,target,"invulnerability")[0]["id"])
        return 0
    before=target["hp"];n=max(0,round(amount));absorb=min(n,target["shield"]);metrics.absorb_shield(s,target,source,absorb);target["shield"]-=absorb;n-=absorb
    if n>=target["hp"] and not target["survived"]:
        passive=next((x for x in resources.active_passives(target) if x["op"]=="survive"),None)
        if passive:target["survived"]=True;n=max(0,target["hp"]-max(1,round(target["max_hp"]*passive["power"])))
    n=boss_damage(s,source,target,n)
    target["hp"]=max(0,target["hp"]-n);actual=before-target["hp"];target["record"]["taken"]+=actual
    if source:source["record"]["damage"]+=actual;source["record"]["crits"]+=int(crit)
    log(s,"damage",source["id"] if source else None,target["id"],amount=actual,absorbed=absorb,damage_type=typ,critical=crit,counter=counter)
    previous_phase=s.get("boss",{}).get("phase") if s.get("encounter") and target.get("boss") else None
    boss_after_damage(s,target)
    if previous_phase is not None and s["boss"]["phase"]!=previous_phase:encounter.checkpoint(s,log)
    metrics.sync_shield(target,target if target.get("boss") else None)
    if target["hp"]<=0:
        if s.get("processes"):pflow.on_down(s,target)
        if extended.enabled(s):
            target.pop("temporary_form",None);target.pop("temporary_copy",None);target["in_extra_action"]=False
        log(s,"down",source["id"] if source else None,target["id"])
        if s.get("mission_conditions"):
            from .campaign_conditions import knocked_out
            knocked_out(s,target,log)
        if source and not target.get("summon"):source["record"]["kills"]+=1;source["ap"]=min(5,source["ap"]+sum(int(x["power"]) for x in resources.active_passives(source) if x["op"]=="kill_ap"))
        summons.after_death(s,target,log)
    return actual
def heal_raw(s,source,target,amount):
    if target["hp"]<=0:return
    modifier=clamp(1+mods(s,target).get("healing",0),0,2)*(1+(source.get("stats",{}).get("healing_power",0) if source else 0))*pressure(s)[1]*healing_multiplier(source,target)
    if s.get("custom_game_rules"):
        from .custom_combat_rules import enemy_factor
        modifier*=enemy_factor(s,source,"healing")
    n=max(0,round(amount*modifier));actual=min(boss_heal_room(s,target),n);target["hp"]+=actual
    if source:source["record"]["healing"]+=actual
    log(s,"heal",source["id"] if source else None,target["id"],amount=actual)
def apply_status(s,source,target,e,scale=1):
    if target["hp"]<=0:return
    st=s["statuses"].get(e["status"])
    if not st:return
    if s.get("encounter") and encounter.blocked_status(s,target,e["status"]):
        log(s,"immune",source["id"],target["id"],status=e["status"]);return
    neg=st["kind"]=="negative"
    if s.get("anatomy_withdraw_statuses") and e["status"] in s["anatomy_withdraw_statuses"] and e["status"] not in target.get("withdraw_statuses",[]):return
    if neg:
        if e["status"] in target.get("anatomy_status_immunities",[]):log(s,"immune",source["id"],target["id"],status=e["status"]);return
        stun=(e["status"]=="stunned" or st.get("stun") is True)
        if flag_effects(s,target,"immunity","temporary_immunity") or (stun and (target["stun_guard"]>0 or flag_effects(s,target,"stun","stunned"))):log(s,"immune",source["id"],target["id"],status=e["status"]);return
        species_resistance=target.get("status_resistances",{}).get(e["status"],0)
        chance=clamp((e.get("chance",1)*val(s,source,"status_accuracy")*(1-val(s,target,"status_resistance"))+.12)*(1-species_resistance),.05,.97)
        if rng(s).random()>chance:log(s,"resist",source["id"],target["id"],status=e["status"]);return
    existing=next((x for x in target["effects"] if x["id"]==e["status"]),None)
    dur=min(6,max(1,int(e["duration"])))
    if existing:existing["turns"]=max(existing["turns"],dur);existing["stacks"]=min(st.get("stack",1),existing["stacks"]+1);existing["source"]=source["id"]
    else:target["effects"].append({"id":e["status"],"turns":dur,"stacks":1,"source":source["id"]})
    source["record"]["effects"]+=1;log(s,"status",source["id"],target["id"],status=e["status"],duration=dur,status_kind=st["kind"])
def start_turn(s):
    # Iterative, bounded skip handling; no recursive call for counter/passives.
    for _ in range(1200):
        if check_end(s):return
        if s["turn"]>=len(s["order"]):
            if s.get("debate"):debate.round_end(s)
            if s.get("operation") and ops.complete_round(s,log):return
            if s["round"]>=s["round_limit"]:
                if s.get("operation") and ops.round_limit(s,log):return
                survival=s.get("mission_conditions",{}).get("survive_rounds")
                s["winner"]="A" if survival and s["round"]>=survival else "draw";s["status"]="complete";s["duration"]=round(time.time()-s["started_at"],3);log(s,"finish",winner=s["winner"]);
                if survival:log(s,"mission_objective",objective="survive",completed=s["winner"]=="A")
                if s.get("duel"):s["duel"]["phase"]="complete"
                return
            s["round"]+=1
            if s.get("encounter"):encounter.round_start(s,log)
            if s.get("processes"):
                pflow.round_start(s,log)
                if check_end(s):return
            if s.get("team_support"):team_support.round_start(s,log)
            if s.get("summon_round_hooks"):summons.advance_round(s,log)
            hazards.expose_all(s,log)
            if s.get("resource_round_hooks"):resources.round_start(s,log)
            order(s)
        u=active(s)
        if u is None:return
        if u["hp"]<=0:s["turn"]+=1;continue
        extended.begin_turn(s,u)
        hazards.expose(s,u,log)
        if s.get("resource_turn_upkeep"):resources.upkeep(s,u,log,"turn")
        for effect in list(resources.active_statuses(s,u)):
            st=s["statuses"].get(effect["id"],{});source=get(s,effect["source"])
            if st.get("dot"):
                mult=1
                if st.get("damage_type"):
                    mult=1-clamp(u["resistances"].get(st["damage_type"],0)+val(s,u,"resistance")+typed_status_resistance(s,u,st["damage_type"]),-.6,.78)
                if s.get("custom_game_rules"):
                    from .custom_combat_rules import enemy_factor
                    mult*=enemy_factor(s,source,"damage")
                damage_raw(s,source,u,u["max_hp"]*st["dot"]*effect["stacks"]*mult,st.get("damage_type",effect["id"]))
            if st.get("hot"):heal_raw(s,source,u,u["max_hp"]*st["hot"]*effect["stacks"])
        for p in resources.active_passives(u):
            if p["op"]=="round_heal":heal_raw(s,u,u,u["max_hp"]*p["power"])
        if check_end(s):return
        if u["hp"]<=0:finish_turn(s,u);continue
        u["ap"]=int(clamp(u["ap"]+regeneration_amount(u,"ap",2+mods(s,u).get("ap",0)-hazards.resource_penalty(s,u)),0,5))
        resources.regenerate(s,u,log)
        u["cooldowns"]={k:max(0,v-1) for k,v in u["cooldowns"].items()}
        stuns=flag_effects(s,u,"stun","stunned")
        if stuns:
            metrics.denied_turn(s,u,stuns[0])
            log(s,"skip",u["id"],status=stuns[0]["id"]);u["effects"]=[e for e in u["effects"] if e not in stuns];u["stun_guard"]=2;finish_turn(s,u);continue
        boss_turn(s,u,damage_raw,heal_raw)
        metrics.sync_shield(u,u if u.get("boss") else None)
        if check_end(s):return
        if s.get("duel"):duels.observe(s,u,log)
        return
    s["status"]="complete";s["winner"]="draw";s["duration"]=round(time.time()-s["started_at"],3)
def finish_turn(s,u):
    summons.finish_turn(s,u,log);extended.finish_turn(s,u,log)
    for e in u["effects"]:e["turns"]-=1
    u["effects"]=[e for e in u["effects"] if e["turns"]>0];u["stun_guard"]=max(0,u["stun_guard"]-1);s["turn"]+=1
def implant_adjusted_ability(u,a):
    aid=a["id"];granted=aid in u.get("implant_abilities",[])
    change=u.get("implant_modifiers",{}).get(aid)
    if not granted and not change:return a
    z=copy.deepcopy(a)
    if granted:
        z["implant_granted"]=True
        z["tags"]=list(dict.fromkeys([*z.get("tags",[]),"implant_active"]))
    if isinstance(change,dict):
        bonus=change.get("power_bonus",0)
        if type(bonus) in (float,int) and math.isfinite(bonus):
            for e in z["effects"]:
                if e["op"] in ("heal","shield","damage"):e["power"]=min(.75 if e["op"] in ("heal","shield") else 5,e["power"]*(1+clamp(bonus,-.12,.12)))
        costs=z.get("resource_costs")
        if isinstance(costs,dict):
            for k,v in change.get("costs",{}).items():
                if k in costs and type(v) is int:costs[k]=max(1,min(20,costs[k]+clamp(v,-1,1)))
        if type(change.get("cooldown_delta")) is int:z["cooldown"]=max(1,z["cooldown"]+clamp(change["cooldown_delta"],-1,1))
        if u.get("implant_summary",{}).get("organic") and not u.get("implant_summary",{}).get("capacity_used"):z["organic_modified"]=True
        else:z["implant_modified"]=True
    return z

def available(s,u):
    if ops.negotiation(s):return ops.negotiation_available(s,u)
    special={a["id"]:a for a in ops.action_defs(s,u)} if s.get("operation") else {}
    if s.get("processes"):special.update({a["id"]:a for a in pflow.action_defs(s,u)})
    if s.get("debate"):special.update({a["id"]:a for a in debate.action_defs(s,u)})
    if s.get("team_support"):special.update({a["id"]:a for a in team_support.action_defs(s,u)})
    ids=["basic","wait",*extended.skill_ids(s,u),*special]
    if s.get("duel"):ids.extend(duels.ACTIONS)
    result=[]
    for id in ids:
        a=extended.copied_skill(s,u,id) or s["abilities"].get(id) or special.get(id)
        if not a or a["category"]=="passive" or u["cooldowns"].get(id,0)>0:continue
        if u.get("implant_abilities") or u.get("implant_modifiers"):a=implant_adjusted_ability(u,a)
        if s.get("processes"):
            if not pflow.legal(s,u,a):continue
            a=pflow.adjust_ability(s,u,a)
        if s.get("debate") and not debate.legal(s,u,a):continue
        if s.get("team_support") and not team_support.legal(s,u,a):continue
        if not resources.legal(u,a):continue
        if s.get("operation") and not ops.legal(s,u,a):continue
        if id=="basic" and u.get("summon"):
            a=copy.deepcopy(a);op=u.get("summon_basic_action","damage");a["effects"]=[{"op":op,"power":u["summon_basic_power"],"type":u["summon_basic_type"]}];a["animation"]=u["summon_animation"]
            if op!="damage":a.update(target="ally",category="support",name="Mend" if op=="heal" else "Protect")
        if not duels.legal(s,u,a):continue
        if (flag_effects(s,u,"silence","silenced") and id not in ("basic","wait") and not a.get("duel_action")) or (not a.get("duel_action") and extended.suppressed(s,u,a)):continue
        if any(e["op"]=="extra_action" for e in a["effects"]) and not extended.can_extra(s,u):continue
        if flag_effects(s,u,"disarm","disarmed") and any(e["op"]=="damage" and e.get("type") in s.get("combat_rules",{}).get("disarm_types",("ballistic","explosive")) for e in a["effects"]):continue
        if s.get("encounter") and "allowed_forms" in s["encounter"] and any(e["op"]=="shapeshift" and e.get("form") not in s["encounter"]["allowed_forms"] for e in a["effects"]):continue
        if any(e["op"]=="summon" and not summons.capacity(s,u,e["summon"]) for e in a["effects"]):continue
        result.append(a)
    return result
def valid_targets(s,u,a):
    target=a["target"];enemy="B" if u["side"]=="A" else "A";revive=any(e["op"]=="revive" for e in a["effects"]) or (s.get("processes") and pflow.target_dead(s,a))
    if target=="self":pool=[u]
    elif target in ("ally","all_allies","random_allies"):pool=[t for t in s["units"] if t["side"]==u["side"] and (t["hp"]>0 or (revive and can_revive(s,t)))]
    else:pool=live(s,enemy)
    if extended.enabled(s) and any(e["op"]=="mimic" for e in a["effects"]):pool=[t for t in pool if extended.pick_copy(s,u,t)]
    from .anatomy import target_filter
    return target_filter(pool,a,enemy=target not in ("self","ally","all_allies","random_allies"),s=s)
def targets(s,u,a,target):
    pool=valid_targets(s,u,a)
    if not pool:raise ValueError("No targets available")
    if a["target"].startswith("all_"):return pool
    if a["target"].startswith("random_"):return rng(s).sample(pool,min(2,len(pool)))
    if a["target"]=="self":return [u]
    t=next((x for x in pool if x["id"]==target),None)
    if not t:raise ValueError("Invalid target")
    return [t]
def body_heal_factor(t,e):
    raw=e.get("body_bonus")
    if not raw:return 1.
    form=t.get("implant_summary",{}).get("current_body_form") or t.get("faction_id")
    return 1+clamp(raw.get("power",0),0,.20) if form in raw.get("forms",[]) else 1.

def estimate(s,u,t,e,level,aid=None,include_extended=True):
    power=e.get("power",1)*(1+.08*(level-1))
    if e["op"]=="heal":
        factor=1
        if s.get("custom_game_rules"):
            from .custom_combat_rules import enemy_factor
            factor=enemy_factor(s,u,"healing")
        return t["max_hp"]*power*body_heal_factor(t,e)*(1+u["stats"].get("healing_power",0))*pressure(s)[1]*healing_multiplier(u,t)*factor
    if e["op"]=="shield":return min(max(0,t["max_hp"]-t["shield"]),t["max_hp"]*power*(1+u["stats"].get("shield_power",0))*pressure(s)[1])
    if flag_effects(s,t,"invulnerability"):return 0
    typ=e.get("type",basic_type(s));attack=val(s,u,"attack");defense=val(s,t,"defense")*(1-e.get("pierce",0))
    damage=attack*power*(1+u.get("talent_damage",{}).get(typ,0))*(100/(100+max(0,defense)))*(1-clamp(t["resistances"].get(typ,0)+val(s,t,"resistance")+typed_status_resistance(s,t,typ),-.6,.78))
    damage*=clamp(1+mods(s,t).get("damage_taken",0),.35,2)
    damage*=1+sum(x["power"] for x in resources.active_passives(u) if x["op"]=="passive_type" and x["type"]==typ)
    if t["hp"]<t["max_hp"]*.30:damage*=1+e.get("execute",0)
    damage*=1+e.get("hurt_bonus",0)*(1-u["hp"]/u["max_hp"])
    condition=e.get("status_bonus",{})
    if condition and has(t,condition.get("status"),s):damage*=1+condition.get("power",0)
    combo=damage_combo(s,u,t,e)[0];synergy=u.get("trait_effects",{}).get("team_synergy",0)
    if synergy:combo=1+(combo-1)*(1+synergy)
    ext=extended.multiplier(s,u,t,e,aid) if include_extended else 1
    from .anatomy import ground_factor
    ground=ground_factor(t,s["abilities"].get(aid))
    return max(1,damage*combo*ext*pressure(s)[0]*damage_multiplier(u,live(s,u["side"]))*hazards.damage_multiplier(s,typ)*ground)
def action(s,aid,target=None):
    if s["status"]!="active":raise ValueError("Battle finished")
    u=active(s)
    if ops.negotiation(s):return ops.negotiation_action(s,u,aid,log)
    a=next((x for x in available(s,u) if x["id"]==aid),None)
    if not a:raise ValueError("Ability unavailable")
    ts=targets(s,u,a,target);s["last_events"]=[]
    if s.get("duel"):duels.phase(s,"resolution",log,u["id"])
    if s.get("operation"):ops.spend(s,u,a,log)
    if s.get("processes"):pflow.spend(s,u,a,log)
    if s.get("team_support"):team_support.spend(s,u,a,log)
    resources.spend(s,u,a,log);u["cooldowns"][aid]=max(0,a["cooldown"]-u.get("talent_cooldown",{}).get(aid,0))+1
    u["record"]["uses"][aid]=u["record"]["uses"].get(aid,0)+1
    if extended.enabled(s):u["last_ability"]=aid
    in_extra=bool(extended.enabled(s) and u.get("in_extra_action"));wants_extra=False
    # Compact visual metadata for the resolved action. No prediction or new RNG calls.
    tags=a.get("tags")
    fallback_theme=next((t for t in tags if isinstance(t,str)),"focus") if isinstance(tags,list) else "focus"
    theme=a.get("animation") or next((e.get("type",basic_type(s)) for e in a["effects"] if e["op"]=="damage"),fallback_theme)
    log(s,"ability",u["id"],ability=aid,name=a["name"],targets=[t["id"] for t in ts],category=a["category"],theme=theme)
    if a.get("duel_action"):duels.resolve(s,u,ts[0],aid,log)
    level=extended.ability_level(s,u,aid);scale=1+.08*(level-1)
    once=set();echo_used=False
    for t in ts:
        landed=True;countered=False
        for i,e in enumerate(a["effects"]):
            op=e["op"];to=u if e.get("to")=="self" else t
            if op=="damage":
                if to["hp"]<=0:continue
                chance=clamp(a.get("accuracy",.95)*val(s,u,"accuracy")-val(s,to,"evasion")+.12,.20,.99)
                if rng(s).random()>chance:metrics.bump(u,"misses");log(s,"miss",u["id"],to["id"]);landed=False;continue
                crit=a.get("critical",True) and rng(s).random()<clamp(val(s,u,"crit")+e.get("crit_bonus",0),0,.8)
                matched=extended.matches(s,u,to,e,aid)
                amount=estimate(s,u,to,e,level,aid)*rng(s).uniform(.9,1.1)*(val(s,u,"crit_damage") if crit else 1)
                for proc in damage_combo(s,u,to,e)[1]:log(s,"synergy",u["id"],to["id"],**proc)
                actual=damage_raw(s,u,to,amount,e.get("type",basic_type(s)),crit)
                if s.get("team_support") and team_support.psychological(s,e.get("type",basic_type(s))):continue
                from .anatomy import ground_factor
                if actual and ground_factor(to,a)<1:log(s,"anatomy_mitigation",u["id"],to["id"],mitigation=round(1-ground_factor(to,a),3),ability=aid)
                extended.apply_combos(s,u,to,matched,damage_raw,heal_raw,apply_status,estimate,val,pressure,log,metrics)
                if s.get("encounter") and actual and to["hp"]>0 and not echo_used and not in_extra:
                    fraction=encounter.echo(s,u,"damage")
                    if fraction:
                        echo_used=True;log(s,"encounter_echo",u["id"],to["id"],amount=round(actual*fraction))
                        damage_raw(s,u,to,actual*fraction,e.get("type",basic_type(s)))
                # Lifesteal uses HP actually removed (not shield absorption or
                # theoretical damage). Reflection is bounded and non-recursive.
                if e.get("lifesteal") and actual and to["side"]!=u["side"]:
                    heal_raw(s,u,u,actual*clamp(e["lifesteal"],0,.45))
                if to["hp"]>0 and u["hp"]>0 and to["side"]!=u["side"]:
                    reflect=sum(x["power"] for x in resources.active_passives(to) if x["op"]=="passive_reflect")+sum(s["statuses"].get(x["id"],{}).get("reflect",0) for x in resources.active_statuses(s,to))
                    if actual and reflect:damage_raw(s,to,u,actual*clamp(reflect,0,.25),e.get("type",basic_type(s)),counter=True)
                    if not countered and u["hp"]>0:
                        c=sum(x["power"] for x in resources.active_passives(to) if x["op"]=="counter") + (.40 if flag_effects(s,to,"counter","counterattack") else 0)
                        if c>0 and rng(s).random()<clamp(c,0,.8):damage_raw(s,to,u,val(s,to,"attack")*.55,basic_type(s),counter=True);countered=True
            elif op=="status":
                if landed or to is u:
                    from .anatomy import ground_factor
                    factor=ground_factor(to,a) if to["side"]!=u["side"] else 1
                    apply_status(s,u,to,{**e,"chance":e.get("chance",1)*factor} if factor<1 else e,scale)
            elif op=="heal":
                before=to["hp"];heal_raw(s,u,to,to["max_hp"]*e["power"]*scale*body_heal_factor(to,e))
                if s.get("encounter") and to["hp"]>before and not echo_used and not in_extra:
                    fraction=encounter.echo(s,u,"heal")
                    if fraction:
                        # The primary heal already includes every modifier.
                        # Echo that actual result once, without reapplying a
                        # healing multiplier or violating boss phase ceilings.
                        echo_used=True
                        actual=min(boss_heal_room(s,to),round((to["hp"]-before)*fraction))
                        if actual>0:
                            to["hp"]+=actual;u["record"]["healing"]+=actual
                            log(s,"encounter_echo",u["id"],to["id"],amount=actual)
                            log(s,"heal",u["id"],to["id"],amount=actual)
            elif op=="shield" and to["hp"]>0:
                metrics.sync_shield(to);before=to["shield"]
                n=round(to["max_hp"]*e["power"]*scale*(1+u["stats"].get("shield_power",0))*pressure(s)[1]);to["shield"]=min(to["max_hp"],to["shield"]+n)
                metrics.sync_shield(to,u);log(s,"shield",u["id"],to["id"],amount=max(0,to["shield"]-before))
            elif op in ("cleanse","dispel"):
                kind="negative" if op=="cleanse" else "positive";amount=int(e["power"]);keep=[]
                for x in to["effects"]:
                    if amount>0 and s["statuses"].get(x["id"],{}).get("kind")==kind:amount-=1;metrics.bump(u,"cleanses" if op=="cleanse" else "dispels");log(s,op,u["id"],to["id"],status=x["id"])
                    else:keep.append(x)
                to["effects"]=keep
            elif op=="revive" and to["hp"]<=0 and can_revive(s,to):
                if s.get("combat_rules",{}).get("revive_cap") is not None:to["revive_count"]=to.get("revive_count",0)+1
                to["hp"]=max(1,round(to["max_hp"]*e["power"]));to["effects"]=[];metrics.bump(u,"revives");metrics.bump(u,"revive_hp",to["hp"]);log(s,"revive",u["id"],to["id"],amount=to["hp"])
            elif op=="summon" and u["hp"]>0:
                if i not in once:summons.summon_units(s,u,e["summon"],e["power"],log);once.add(i)
            elif op=="mimic" and landed and i not in once:
                extended.mimic(s,u,t,e,log);once.add(i)
            elif op=="shapeshift" and i not in once:
                extended.shapeshift(s,u,e,log);once.add(i)
            elif op=="extra_action" and i not in once:
                wants_extra=extended.can_extra(s,u);once.add(i)
            elif op in ("resource","drain_resource","transfer_resource") and (landed or to is u):
                if to is not u or i not in once:
                    resources.apply(s,u,to,e,log)
                    if to is u:once.add(i)
            elif op=="ap" or (op=="drain_ap" and landed):
                before=to["ap"]
                to["ap"]=int(clamp(before+e["power"]*(1 if op=="ap" else -1),0,5))
                if to["ap"]!=before:log(s,"ap",u["id"],to["id"],amount=abs(to["ap"]-before),delta=to["ap"]-before)
        if u["hp"]<=0:break
    # Extra actions use normal costs and cooldowns, but never regenerate a
    # second round's resource gain, tick effects, or reset the action cap.
    resources.gain_action(s,u,a,log,automatic=not in_extra)
    if s.get("encounter") and not in_extra:encounter.ability(s,u,a,log)
    if s.get("operation") and not in_extra:ops.apply(s,u,a,ts,log)
    if s.get("processes") and not in_extra:pflow.apply(s,u,a,ts,log)
    if s.get("debate") and not in_extra:debate.apply(s,u,a,ts,log)
    if s.get("team_support") and not in_extra:team_support.apply(s,u,a,ts,log)
    if s.get("duel"):duels.finish(s,u,ts,a,log)
    if wants_extra and u["hp"]>0:
        if check_end(s):return s
        if extended.grant_extra(s,u,a["name"],log):return s
    finish_turn(s,u);start_turn(s);return s
def legacy_ai(s):
    u=active(s);pool=[]
    if not u:return
    for a in available(s,u):
        for t in valid_targets(s,u,a):
            targets_ = valid_targets(s,u,a) if a["target"].startswith("all_") else [t]
            score=0
            for to in targets_:
                for e in a["effects"]:
                    op=e["op"]
                    if op=="damage":
                        d=estimate(s,u,to,e,extended.ability_level(s,u,a["id"]),a["id"]);score+=min(d,to["hp"])+ (25 if d>=to["hp"] else 0)
                    elif op=="heal":score+=min(to["max_hp"]-to["hp"],to["max_hp"]*e["power"]*(1+u["stats"].get("healing_power",0)))*.85
                    elif op=="revive" and to["hp"]<=0:score+=to["max_hp"]*.55
                    elif op=="shield":score+=min(to["max_hp"]*.3,to["max_hp"]-to["shield"])*e["power"]*(1+u["stats"].get("shield_power",0))
                    elif op=="status" and not has(to,e["status"],s):score+=18 if e["status"]=="stunned" else 10
                    elif op in ("cleanse","dispel"):score+=8*len(to["effects"])
                    elif op=="ap":score+=3
                    elif op in ("resource","drain_resource","transfer_resource"):score+=resources.effect_score(u,to,e)
                    elif op=="summon":score+=min(e["power"],summons.capacity(s,u,e["summon"]))*max(10,u["stats"]["attack"])
                    elif op in extended.ADVANCED_OPS:score+=extended.mechanic_ai(s,u,to,e,max(15,val(s,u,"attack")))
            if a["target"]=="enemy" and t["side"]!=u["side"]:score*=summons.target_factor(t)
            if a["id"]=="wait":score-=15
            score-=resources.action_cost_score(u,a)
            if a["target"].startswith("random_"):score*=1.6
            pool.append((score,a["id"],t["id"]))
    if not pool:return action(s,"wait",u["id"])
    pool.sort(reverse=True);difficulty=s["difficulty"];r=rng(s)
    top=pool[0] if difficulty in ("hard","expert") else r.choice(pool[:min(len(pool),3 if difficulty=="normal" else 6)])
    return action(s,top[1],top[2])
def ai(s):
    if ops.negotiation(s):
        u=active(s)
        return ops.negotiation_ai(s,u,log) if u else s
    if s.get("tactics_version")!=1:return legacy_ai(s)
    u=active(s)
    if not u:return
    pool=ranked_actions(s,u,available,valid_targets,estimate,val,mods,has)
    if not pool:return action(s,"wait",u["id"])
    difficulty=s["difficulty"];r=rng(s)
    # Difficulty varies choice among genuinely useful moves, not illegal
    # targets or zero-value skills. Hard/expert use the best available move.
    best=pool[0][0]
    band=.83 if difficulty=="normal" else .60
    viable=[p for p in pool if p[0]>0 and p[0]>=best*band]
    top=pool[0] if u["side"]=="A" or difficulty in ("hard","expert") or not viable else r.choice(viable[:3 if difficulty=="normal" else 6])
    return action(s,top[1],top[2])

def simulate(s,steps=1000):
    limit=min(1000,steps)
    if (extended.enabled(s) or s.get("summon_round_hooks")) and steps>=1000:
        # Auto-farming/full simulation requests use 1000 as the full-battle
        # sentinel. One bounded extra action per natural turn plus capped
        # simultaneous summons requires a slightly larger finite action budget.
        # Small browser auto-step requests retain their exact action count.
        units=10+2*max(0,min(5,int(s.get("summon_rules",{}).get("max_per_team",0))))
        limit=max(limit,min(4000,2*units*max(1,min(100,s.get("round_limit",100)))))
    for _ in range(limit):
        if s["status"]!="active":break
        ai(s)
    return s
def public_state(s):
    # don't transmit entire 200-item content library with every turn
    z={k:v for k,v in s.items() if k not in ("abilities","statuses","synergy_rules","synergy_factions","relationship_pairs","report_stages","summon_rules","summon_resource_rules")}
    if s.get("team_support"):
        z["team_support"]=team_support.public(s)
        z["combat_rules"]={k:v for k,v in z.get("combat_rules",{}).items() if k!="team_support"}
    if s.get("debate"):
        z["debate"]=debate.public(s)
        z["combat_rules"]={k:v for k,v in z.get("combat_rules",{}).items() if k!="debate"}
    if s.get("processes"):
        z["processes"]=pflow.public(s)
        z["combat_rules"]={k:v for k,v in z.get("combat_rules",{}).items() if k!="processes"}
    if s.get("operation"):
        z["operation"]=ops.public(s)
        z["combat_rules"]={k:v for k,v in z.get("combat_rules",{}).items() if k!="operations"}
    if s.get("encounter"):
        z["encounter"]=encounter.public(s)
        z["combat_rules"]={k:v for k,v in z.get("combat_rules",{}).items() if k!="encounter"}
    u=active(s);z["active"]=u["id"] if u else None;z["available"]=[]
    if u and not(s.get("operation") and s.get("control")!="both" and u["side"]!=("B" if s.get("control")=="B" else "A")):
        for a in available(s,u):
            valid=valid_targets(s,u,a)
            view={**a,"targets":[t["id"] for t in valid],"preview":{t["id"]:round(sum(estimate(s,u,t,e,extended.ability_level(s,u,a["id"]),a["id"]) for e in a["effects"] if e["op"] in ("damage","heal","shield"))) for t in valid}}
            if s.get("team_support") and any(e["op"]=="damage" and team_support.psychological(s,e.get("type")) for e in a["effects"]):
                view["psychological_impact"]=True
                view["preview"]={t["id"]:round(sum(estimate(s,u,t,e,extended.ability_level(s,u,a["id"]),a["id"]) for e in a["effects"] if e["op"] in ("damage","heal","shield") and not (e["op"]=="damage" and team_support.psychological(s,e.get("type"))))) for t in valid}
            if s.get("processes") and a.get("process_effect",{}).get("submit"):view["process_approval_cost"]=pflow.proc_cost(s,u,a)
            z["available"].append(view)
    # Ledger internals are saved server-side, never sent to the browser.
    z["units"]=[{k:v for k,v in unit.items() if k not in ("metrics","shield_layers","alternative_portraits")} for unit in s["units"]]
    for view,unit in zip(z["units"],s["units"]):
        if s.get("team_support"):team_support.public_unit(s,unit,view)
        if s.get("processes"):pflow.public_unit(s,unit,view)
        if s.get("operation") and unit.get("cover_portrait"):view["portrait"]=unit["cover_portrait"]
        form=(unit.get("temporary_form") or {}).get("id")
        if form and form in unit.get("alternative_portraits",{}):
            view["portrait"]=unit["alternative_portraits"][form]
    if s.get("resource_status_conditions") or s.get("resource_turn_upkeep") or s.get("resource_round_hooks"):
        for view,unit in zip(z["units"],s["units"]):
            decorated=[]
            visible=list(unit["effects"])
            if unit.get("resource_thresholds"):
                present={e["id"] for e in visible}
                visible.extend(e for e in resources.threshold_statuses(unit) if e["id"] not in present)
            for e in visible:
                st=s["statuses"].get(e["id"],{});meta={k:st[k] for k in ("resource_condition","resource_upkeep") if k in st}
                decorated.append({**e,**meta,"resource_active":resources.status_active(s,unit,e)} if meta else e)
            view["effects"]=decorated
    if s.get("operation"):ops.redact_units(s,z["units"])
    if s.get("summon_rules"):
        rule=s["summon_rules"]
        z["summon_limits"]={k:rule[k] for k in ("max_per_team","max_per_owner","max_total_per_team")}
        if "max_total_per_owner" in rule:z["summon_limits"]["max_total_per_owner"]=rule["max_total_per_owner"]
        z["summon_limits"]["active"]={side:sum(bool(u.get("summon")) for u in live(s,side)) for side in ("A","B")}
    if s.get("combat_rules",{}).get("attrition"):
        d,r=pressure(s);z["pressure"]={"damage_multiplier":round(d,3),"recovery_multiplier":round(r,3)}
    if s["status"]!="active":
        z["combat_report"]=metrics.report(s)
        if s.get("duel"):z["duel"]={**s["duel"],"phase":"complete"}
    return z
