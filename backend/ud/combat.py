"""Deterministic, bounded, abstract RPG combat. No real-world tactics or physical model."""
import copy,random,math,time
from .rpg import stats,ability_compatible
from .faction_rules import faction_fields
from .groupings import group_fields
from .content import abilities,read,settings,DAMAGE
from .synergies import configure_battle,damage_combo
from .bosses import boss_damage,boss_after_damage,boss_turn,boss_heal_room,attach as attach_boss
from .raids import attach_stage
from .tower import attach as attach_tower
from .bounties import attach as attach_bounty
from . import combat_metrics as metrics
from .challenges import attach as attach_challenge
from .tactics import priority,ranked_actions
from . import combat_resources as resources,combat_summons as summons
BASIC={"id":"basic","name":"Basic Action","target":"enemy","category":"direct","ap":0,"cooldown":0,"accuracy":.96,"critical":True,"effects":[{"op":"damage","power":.85,"type":"melee"}]}
WAIT={"id":"wait","name":"Wait","target":"self","category":"buff","ap":0,"cooldown":0,"accuracy":1,"critical":False,"effects":[{"op":"ap","power":1}]}
def clamp(v,lo,hi):return max(lo,min(hi,v))
def log(s,kind,actor=None,target=None,**kw):
    event={"round":s["round"],"kind":kind,"actor":actor,"target":target,**kw}
    s["log"].append(event)
    if len(s["log"])>1500:s["log"]=s["log"][-1500:]
    s["last_events"].append(event)
def rng(s):
    # deterministic per action/event; no unsafe serialized Python RNG
    r=random.Random((s["seed"]<<20)^s["random_index"]);s["random_index"]+=1;return r
def get(s,id):return next((u for u in s["units"] if u["id"]==id),None)
def live(s,side=None):return [u for u in s["units"] if u["hp"]>0 and (side is None or u["side"]==side)]
def statuses():return {x["id"]:x for x in read("status_effects")}
def has(u,k):return any(e["id"]==k for e in u["effects"])

def flag_effects(s,u,flag,legacy=None):
    """Match declared status semantics, including snapshots from older saves."""
    return [e for e in u["effects"] if (legacy is not None and e["id"]==legacy) or s["statuses"].get(e["id"],{}).get(flag) is True]

def basic_type(s):return s.get("combat_rules",{}).get("basic_type","melee")

def pressure(s):
    """Late-battle, symmetric pressure configured by the module.
    Old snapshots and modules without rules have exactly neutral modifiers."""
    rule=s.get("combat_rules",{}).get("attrition")
    if not rule:return 1.,1.
    n=max(0,s["round"]-rule["start"]+1)
    return 1+min(rule["damage_cap"],n*rule["damage_per_round"]),1-min(rule["recovery_cap"],n*rule["recovery_per_round"])

def can_revive(s,u):return not u.get("summon") and not u.get("boss") and u.get("revive_count",0)<s.get("combat_rules",{}).get("revive_cap",1000000)

def mods(s,u):
    result=dict(u.get("synergy_mods",{}));st=s["statuses"]
    for x in u["effects"]:
        for k,v in st.get(x["id"],{}).get("mods",{}).items():result[k]=result.get(k,0)+v*x["stacks"]
    for p in u["passive_effects"]:
        if p["op"]=="passive_mod":result[p["stat"]]=result.get(p["stat"],0)+p["power"]
    result["attack"]=result.get("attack",0)+sum(p["power"] for mate in live(s,u["side"]) for p in mate["passive_effects"] if p["op"]=="team_attack")
    return result
def val(s,u,k):
    b=u["stats"].get(k,0);m=mods(s,u).get(k,0)
    if k in ("attack","defense","initiative","hp"):return max(1,b*(1+m))
    return b+m
def make_unit(c,side,index,formation,defs,resource_rules=None):
    st=copy.deepcopy(c["state"]);base=stats(st);passive=[]
    from .talents import bonuses as talent_bonuses
    talent=talent_bonuses(st)
    gained=[k.split(":",1)[1] for k,v in talent.items() if k.startswith("unlock_ability:") and v>=1 and k.split(":",1)[1] in defs and defs[k.split(":",1)[1]]["category"]=="passive"]
    for id in dict.fromkeys([*st.get("passives",[]),*gained]):
        if id in defs and ability_compatible(st,defs[id],allow_legacy=True):
            for e in defs[id]["effects"]:
                e=copy.deepcopy(e);e["power"]=e.get("power",0)*(1+.08*(min(defs[id].get("max_level",5),st.get("abilities",{}).get(id,1)+int(talent.get("ability_level:"+id,0)))-1));passive.append(e)
    from .gear_rules import equipment_passives
    passive.extend(equipment_passives(st))
    hp=round(base["hp"]*(1+sum(e["power"] for e in passive if e["op"]=="passive_mod" and e.get("stat")=="hp")))
    formation=formation if formation in ("front","mid","back") else "mid"
    if formation=="front":base["defense"]*=1.08
    if formation=="back":base["initiative"]*=1.05
    unit={"id":f"{side}{index}","character":c.get("id"),"name":c["name"],"archetype":st["archetype"],"ai_priority":priority(st),"portrait":c.get("portrait"),"portrait_key":c.get("portrait_key"),"gender":st.get("gender"),"appearance_seed":st.get("seed"),**faction_fields(st),**group_fields(st),"rank":st["rank"],"level":st["level"],"side":side,"formation":formation,"stats":base,"max_hp":hp,"hp":hp,"ap":3,"shield":round(hp*sum(e["power"] for e in passive if e["op"]=="opening_shield")*(1+base.get("shield_power",0))),"effects":[],"cooldowns":{},"abilities":[id for id in st.get("loadout",[]) if id in defs and ability_compatible(st,defs[id],allow_legacy=True)],"ability_levels":st.get("abilities",{}),"passive_effects":passive,"resistances":st.get("resistances",{}),"stun_guard":0,"survived":False,"record":{"damage":0,"taken":0,"healing":0,"kills":0,"crits":0,"effects":0,"uses":{}}}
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
    resources.assign(unit,st,read("combat_resources",{}) if resource_rules is None else resource_rules)
    return unit
def make_battle(a,b,seed,mode="arena",difficulty="normal",formations=None,control="A",max_rounds=None,initial=None,synergy_factions=None,synergy_enabled=True,synergy_rules=None,boss_setup=None,raid_setup=None,tower_setup=None,bounty_setup=None,relationship_pairs=None,builtin_factions_enabled=True,challenge_setup=None,scene_condition=None):
    if not (1<=len(a)<=5 and 1<=len(b)<=5):raise ValueError("Teams require 1–5 characters")
    defs=abilities();formations=formations or {}
    resource_rules=read("combat_resources",{});summon_rules=read("summons",{})
    if summon_rules:defs={**defs,**{a["id"]:a for t in summon_rules["templates"] for a in t.get("skills",[])}}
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
    for side,team in (("A",a),("B",b)):
        for i,c in enumerate(team):s["units"].append(make_unit(c,side,i,formations.get(side,{}).get(c.get("id"),"mid"),defs,resource_rules))
    if synergy_enabled:configure_battle(s,synergy_factions,synergy_rules,relationship_pairs,builtin_factions_enabled)
    summons.configure(s,summon_rules)
    used={id for u in s["units"] for id in u["abilities"]}
    if summon_rules:
        used.update(id for t in summon_rules["templates"] for id in t.get("abilities",[]))
        used.update(a["id"] for t in summon_rules["templates"] for a in t.get("skills",[]))
    s["abilities"]={k:v for k,v in s["abilities"].items() if k in used or k in ("basic","wait")}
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
        from .world_rules import attach_scene_condition
        attach_scene_condition(s,scene_condition)
    metrics.initialize_report(s,opening_shields)
    order(s);start_turn(s);return s
def order(s):
    s["order"]=[u["id"] for u in sorted(live(s),key=lambda u:(-val(s,u,"initiative"),u["id"]))];s["turn"]=0
def check_end(s):
    alive_a=any(not u.get("summon") for u in live(s,"A"));alive_b=any(not u.get("summon") for u in live(s,"B"))
    if not alive_a or not alive_b:
        if not alive_a:summons.remove_team(s,"A",log)
        if not alive_b:summons.remove_team(s,"B",log)
        s["winner"]="A" if alive_a else "B" if alive_b else "draw";s["status"]="complete";s["duration"]=round(time.time()-s["started_at"],3);log(s,"finish",winner=s["winner"]);return True
    return False
def active(s):
    if s["status"]!="active" or s["turn"]>=len(s["order"]):return None
    return get(s,s["order"][s["turn"]])
def damage_raw(s,source,target,amount,typ,crit=False,counter=False):
    if target["hp"]<=0:return 0
    if flag_effects(s,target,"invulnerability"):
        log(s,"immune",source["id"] if source else None,target["id"],status=flag_effects(s,target,"invulnerability")[0]["id"])
        return 0
    before=target["hp"];n=max(0,round(amount));absorb=min(n,target["shield"]);metrics.absorb_shield(s,target,source,absorb);target["shield"]-=absorb;n-=absorb
    if n>=target["hp"] and not target["survived"]:
        passive=next((x for x in target["passive_effects"] if x["op"]=="survive"),None)
        if passive:target["survived"]=True;n=max(0,target["hp"]-max(1,round(target["max_hp"]*passive["power"])))
    n=boss_damage(s,source,target,n)
    target["hp"]=max(0,target["hp"]-n);actual=before-target["hp"];target["record"]["taken"]+=actual
    if source:source["record"]["damage"]+=actual;source["record"]["crits"]+=int(crit)
    log(s,"damage",source["id"] if source else None,target["id"],amount=actual,absorbed=absorb,damage_type=typ,critical=crit,counter=counter)
    boss_after_damage(s,target)
    metrics.sync_shield(target,target if target.get("boss") else None)
    if target["hp"]<=0:
        log(s,"down",source["id"] if source else None,target["id"])
        if source and not target.get("summon"):source["record"]["kills"]+=1;source["ap"]=min(5,source["ap"]+sum(int(x["power"]) for x in source["passive_effects"] if x["op"]=="kill_ap"))
        summons.after_death(s,target,log)
    return actual
def heal_raw(s,source,target,amount):
    if target["hp"]<=0:return
    modifier=clamp(1+mods(s,target).get("healing",0),0,2)*(1+(source.get("stats",{}).get("healing_power",0) if source else 0))*pressure(s)[1];n=max(0,round(amount*modifier));actual=min(boss_heal_room(s,target),n);target["hp"]+=actual
    if source:source["record"]["healing"]+=actual
    log(s,"heal",source["id"] if source else None,target["id"],amount=actual)
def apply_status(s,source,target,e,scale=1):
    if target["hp"]<=0:return
    st=s["statuses"].get(e["status"])
    if not st:return
    neg=st["kind"]=="negative"
    if neg:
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
            if s["round"]>=s["round_limit"]:
                s["winner"]="draw";s["status"]="complete";s["duration"]=round(time.time()-s["started_at"],3);log(s,"finish",winner="draw");return
            s["round"]+=1;order(s)
        u=active(s)
        if u is None:return
        if u["hp"]<=0:s["turn"]+=1;continue
        for effect in list(u["effects"]):
            st=s["statuses"].get(effect["id"],{});source=get(s,effect["source"])
            if st.get("dot"):
                mult=1
                if st.get("damage_type"):
                    mult=1-clamp(u["resistances"].get(st["damage_type"],0)+val(s,u,"resistance"),-.6,.78)
                damage_raw(s,source,u,u["max_hp"]*st["dot"]*effect["stacks"]*mult,st.get("damage_type",effect["id"]))
            if st.get("hot"):heal_raw(s,source,u,u["max_hp"]*st["hot"]*effect["stacks"])
        for p in u["passive_effects"]:
            if p["op"]=="round_heal":heal_raw(s,u,u,u["max_hp"]*p["power"])
        if check_end(s):return
        if u["hp"]<=0:finish_turn(s,u);continue
        u["ap"]=int(clamp(u["ap"]+2+mods(s,u).get("ap",0),0,5))
        resources.regenerate(s,u,log)
        u["cooldowns"]={k:max(0,v-1) for k,v in u["cooldowns"].items()}
        stuns=flag_effects(s,u,"stun","stunned")
        if stuns:
            metrics.denied_turn(s,u,stuns[0])
            log(s,"skip",u["id"],status=stuns[0]["id"]);u["effects"]=[e for e in u["effects"] if e not in stuns];u["stun_guard"]=2;finish_turn(s,u);continue
        boss_turn(s,u,damage_raw,heal_raw)
        metrics.sync_shield(u,u if u.get("boss") else None)
        if check_end(s):return
        return
    s["status"]="complete";s["winner"]="draw";s["duration"]=round(time.time()-s["started_at"],3)
def finish_turn(s,u):
    summons.finish_turn(s,u,log)
    for e in u["effects"]:e["turns"]-=1
    u["effects"]=[e for e in u["effects"] if e["turns"]>0];u["stun_guard"]=max(0,u["stun_guard"]-1);s["turn"]+=1
def available(s,u):
    ids=["basic","wait",*u["abilities"]]
    result=[]
    for id in ids:
        a=s["abilities"].get(id)
        if not a or a["category"]=="passive" or u["cooldowns"].get(id,0)>0 or not resources.legal(u,a):continue
        if id=="basic" and u.get("summon"):
            a=copy.deepcopy(a);op=u.get("summon_basic_action","damage");a["effects"]=[{"op":op,"power":u["summon_basic_power"],"type":u["summon_basic_type"]}];a["animation"]=u["summon_animation"]
            if op!="damage":a.update(target="ally",category="support",name="Mend" if op=="heal" else "Protect")
        if flag_effects(s,u,"silence","silenced") and id not in ("basic","wait"):continue
        if flag_effects(s,u,"disarm","disarmed") and any(e["op"]=="damage" and e.get("type") in s.get("combat_rules",{}).get("disarm_types",("ballistic","explosive")) for e in a["effects"]):continue
        if any(e["op"]=="summon" and not summons.capacity(s,u,e["summon"]) for e in a["effects"]):continue
        result.append(a)
    return result
def valid_targets(s,u,a):
    target=a["target"];enemy="B" if u["side"]=="A" else "A";revive=any(e["op"]=="revive" for e in a["effects"])
    if target=="self":return [u]
    if target in ("ally","all_allies","random_allies"):return [t for t in s["units"] if t["side"]==u["side"] and (t["hp"]>0 or (revive and can_revive(s,t)))]
    return live(s,enemy)
def targets(s,u,a,target):
    pool=valid_targets(s,u,a)
    if not pool:raise ValueError("No targets available")
    if a["target"].startswith("all_"):return pool
    if a["target"].startswith("random_"):return rng(s).sample(pool,min(2,len(pool)))
    if a["target"]=="self":return [u]
    t=next((x for x in pool if x["id"]==target),None)
    if not t:raise ValueError("Invalid target")
    return [t]
def estimate(s,u,t,e,level):
    power=e.get("power",1)*(1+.08*(level-1))
    if e["op"]=="heal":return t["max_hp"]*power*(1+u["stats"].get("healing_power",0))*pressure(s)[1]
    if e["op"]=="shield":return min(max(0,t["max_hp"]-t["shield"]),t["max_hp"]*power*(1+u["stats"].get("shield_power",0))*pressure(s)[1])
    if flag_effects(s,t,"invulnerability"):return 0
    typ=e.get("type",basic_type(s));attack=val(s,u,"attack");defense=val(s,t,"defense")*(1-e.get("pierce",0))
    damage=attack*power*(1+u.get("talent_damage",{}).get(typ,0))*(100/(100+max(0,defense)))*(1-clamp(t["resistances"].get(typ,0)+val(s,t,"resistance"),-.6,.78))
    damage*=clamp(1+mods(s,t).get("damage_taken",0),.35,2)
    damage*=1+sum(x["power"] for x in u["passive_effects"] if x["op"]=="passive_type" and x["type"]==typ)
    if t["hp"]<t["max_hp"]*.30:damage*=1+e.get("execute",0)
    damage*=1+e.get("hurt_bonus",0)*(1-u["hp"]/u["max_hp"])
    condition=e.get("status_bonus",{})
    if condition and has(t,condition.get("status")):damage*=1+condition.get("power",0)
    return max(1,damage*damage_combo(s,u,t,e)[0]*pressure(s)[0])
def action(s,aid,target=None):
    if s["status"]!="active":raise ValueError("Battle finished")
    u=active(s);a=next((x for x in available(s,u) if x["id"]==aid),None)
    if not a:raise ValueError("Ability unavailable")
    ts=targets(s,u,a,target);s["last_events"]=[];resources.spend(s,u,a,log);u["cooldowns"][aid]=max(0,a["cooldown"]-u.get("talent_cooldown",{}).get(aid,0))+1
    u["record"]["uses"][aid]=u["record"]["uses"].get(aid,0)+1
    # Compact visual metadata for the resolved action. No prediction or new RNG calls.
    tags=a.get("tags")
    fallback_theme=next((t for t in tags if isinstance(t,str)),"focus") if isinstance(tags,list) else "focus"
    theme=a.get("animation") or next((e.get("type",basic_type(s)) for e in a["effects"] if e["op"]=="damage"),fallback_theme)
    log(s,"ability",u["id"],ability=aid,name=a["name"],targets=[t["id"] for t in ts],category=a["category"],theme=theme)
    level=u["ability_levels"].get(aid,1);scale=1+.08*(level-1)
    once=set()
    for t in ts:
        landed=True;countered=False
        for i,e in enumerate(a["effects"]):
            op=e["op"];to=u if e.get("to")=="self" else t
            if op=="damage":
                if to["hp"]<=0:continue
                chance=clamp(a.get("accuracy",.95)*val(s,u,"accuracy")-val(s,to,"evasion")+.12,.20,.99)
                if rng(s).random()>chance:metrics.bump(u,"misses");log(s,"miss",u["id"],to["id"]);landed=False;continue
                crit=a.get("critical",True) and rng(s).random()<clamp(val(s,u,"crit")+e.get("crit_bonus",0),0,.8)
                amount=estimate(s,u,to,e,level)*rng(s).uniform(.9,1.1)*(val(s,u,"crit_damage") if crit else 1)
                for proc in damage_combo(s,u,to,e)[1]:log(s,"synergy",u["id"],to["id"],**proc)
                actual=damage_raw(s,u,to,amount,e.get("type",basic_type(s)),crit)
                # Lifesteal uses HP actually removed (not shield absorption or
                # theoretical damage). Reflection is bounded and non-recursive.
                if e.get("lifesteal") and actual and to["side"]!=u["side"]:
                    heal_raw(s,u,u,actual*clamp(e["lifesteal"],0,.45))
                if to["hp"]>0 and u["hp"]>0 and to["side"]!=u["side"]:
                    reflect=sum(x["power"] for x in to["passive_effects"] if x["op"]=="passive_reflect")+sum(s["statuses"].get(x["id"],{}).get("reflect",0) for x in to["effects"])
                    if actual and reflect:damage_raw(s,to,u,actual*clamp(reflect,0,.25),e.get("type",basic_type(s)),counter=True)
                    if not countered and u["hp"]>0:
                        c=sum(x["power"] for x in to["passive_effects"] if x["op"]=="counter") + (.40 if flag_effects(s,to,"counter","counterattack") else 0)
                        if c>0 and rng(s).random()<clamp(c,0,.8):damage_raw(s,to,u,val(s,to,"attack")*.55,basic_type(s),counter=True);countered=True
            elif op=="status":
                if landed or to is u:apply_status(s,u,to,e,scale)
            elif op=="heal":heal_raw(s,u,to,to["max_hp"]*e["power"]*scale)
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
            elif op in ("resource","drain_resource","transfer_resource") and (landed or to is u):
                if to is not u or i not in once:
                    resources.apply(s,u,to,e,log)
                    if to is u:once.add(i)
            elif op=="ap" or (op=="drain_ap" and landed):
                before=to["ap"]
                to["ap"]=int(clamp(before+e["power"]*(1 if op=="ap" else -1),0,5))
                if to["ap"]!=before:log(s,"ap",u["id"],to["id"],amount=abs(to["ap"]-before),delta=to["ap"]-before)
        if u["hp"]<=0:break
    resources.gain_action(s,u,a,log)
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
                        d=estimate(s,u,to,e,u["ability_levels"].get(a["id"],1));score+=min(d,to["hp"])+ (25 if d>=to["hp"] else 0)
                    elif op=="heal":score+=min(to["max_hp"]-to["hp"],to["max_hp"]*e["power"]*(1+u["stats"].get("healing_power",0)))*.85
                    elif op=="revive" and to["hp"]<=0:score+=to["max_hp"]*.55
                    elif op=="shield":score+=min(to["max_hp"]*.3,to["max_hp"]-to["shield"])*e["power"]*(1+u["stats"].get("shield_power",0))
                    elif op=="status" and not has(to,e["status"]):score+=18 if e["status"]=="stunned" else 10
                    elif op in ("cleanse","dispel"):score+=8*len(to["effects"])
                    elif op=="ap":score+=3
                    elif op in ("resource","drain_resource","transfer_resource"):score+=resources.effect_score(u,to,e)
                    elif op=="summon":score+=min(e["power"],summons.capacity(s,u,e["summon"]))*max(10,u["stats"]["attack"])
            if a["id"]=="wait":score-=15
            score-=resources.action_cost_score(u,a)
            if a["target"].startswith("random_"):score*=1.6
            pool.append((score,a["id"],t["id"]))
    if not pool:return action(s,"wait",u["id"])
    pool.sort(reverse=True);difficulty=s["difficulty"];r=rng(s)
    top=pool[0] if difficulty in ("hard","expert") else r.choice(pool[:min(len(pool),3 if difficulty=="normal" else 6)])
    return action(s,top[1],top[2])
def ai(s):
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
    for _ in range(min(1000,steps)):
        if s["status"]!="active":break
        ai(s)
    return s
def public_state(s):
    # don't transmit entire 200-item content library with every turn
    z={k:v for k,v in s.items() if k not in ("abilities","statuses","synergy_rules","synergy_factions","relationship_pairs","report_stages","summon_rules")}
    u=active(s);z["active"]=u["id"] if u else None;z["available"]=[]
    if u:
        for a in available(s,u):
            valid=valid_targets(s,u,a)
            z["available"].append({**a,"targets":[t["id"] for t in valid],"preview":{t["id"]:round(sum(estimate(s,u,t,e,u["ability_levels"].get(a["id"],1)) for e in a["effects"] if e["op"] in ("damage","heal","shield"))) for t in valid}})
    # Ledger internals are saved server-side, never sent to the browser.
    z["units"]=[{k:v for k,v in unit.items() if k not in ("metrics","shield_layers")} for unit in s["units"]]
    if s.get("summon_rules"):
        rule=s["summon_rules"]
        z["summon_limits"]={k:rule[k] for k in ("max_per_team","max_per_owner","max_total_per_team")}
        z["summon_limits"]["active"]={side:sum(bool(u.get("summon")) for u in live(s,side)) for side in ("A","B")}
    if s.get("combat_rules",{}).get("attrition"):
        d,r=pressure(s);z["pressure"]={"damage_multiplier":round(d,3),"recovery_multiplier":round(r,3)}
    if s["status"]!="active":z["combat_report"]=metrics.report(s)
    return z
