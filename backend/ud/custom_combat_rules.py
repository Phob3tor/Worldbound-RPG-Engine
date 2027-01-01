"""Optional profile-local RPG difficulty and rewards.

Never changes module content. Snapshots contain normalized data, not callbacks
or mutable account references. All chance draws are server-owned and bounded.
"""
import copy,math,secrets
from decimal import Decimal
from .content import read
from .progression import TOKENS,CAP,balances,is_progression

ACTIVITIES=("arena","campaign","raid","survival","boss","tower","bounty","daily_boss","weekly_challenge","scenario_path","operation_path","nemesis","crisis")
REWARD_DEFAULT={"token_chances":None,"token_amount":1,"loot_chance":None,"loot_amount":1,"loot_rarity_weights":None,"material_chance":None,"material_amount":1,"xp":1,"points":1,"training":1,"farm_mark_chance":None,"farm_marks":1,"reputation":1,"faction_credits":1,"module_resources":1,"special_chance":None}
DIFFICULTY_DEFAULT={"preset":"module","enemy_hp":1,"enemy_damage":1,"enemy_defense":1,"enemy_initiative":1,"enemy_healing":1,"enemy_regen":1,"boss_scale":1,"campaign_scale":1,"reward_multiplier":1}
PROGRESSION_DEFAULT={"daily_farm_marks":None,"relationship_points":None,"training_cost":1,"gear_cost":1}
DIFFICULTY_FIELDS=tuple(k for k in DIFFICULTY_DEFAULT if k!="preset")
PRESETS={
 "module":{},"normal":{},
 "story":{"enemy_hp":.65,"enemy_damage":.55,"enemy_defense":.7,"enemy_initiative":.8,"enemy_healing":.65,"enemy_regen":.75,"boss_scale":.8,"campaign_scale":.9},
 "easy":{"enemy_hp":.8,"enemy_damage":.8,"enemy_defense":.85,"enemy_initiative":.9,"enemy_healing":.85,"enemy_regen":.9,"boss_scale":.9},
 "hard":{"enemy_hp":1.25,"enemy_damage":1.2,"enemy_defense":1.15,"enemy_initiative":1.1,"enemy_healing":1.15,"enemy_regen":1.2,"boss_scale":1.1},
 "nightmare":{"enemy_hp":1.6,"enemy_damage":1.5,"enemy_defense":1.3,"enemy_initiative":1.2,"enemy_healing":1.25,"enemy_regen":1.4,"boss_scale":1.25,"campaign_scale":1.15},
}
REWARD_MULTIPLIERS={"material_amount","xp","points","training","reputation","faction_credits","module_resources"}
REWARD_INTS={"token_amount","loot_amount","farm_marks"}
PERCENT_FIELDS={"loot_chance","material_chance","farm_mark_chance","special_chance"}

def need(ok,msg):
    if not ok:raise ValueError("Custom combat: "+msg)
def number(v,lo,hi):
    return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
def integer(v,lo,hi):
    return type(v) is int and lo<=v<=hi
def percent(v):
    need(number(v,0,100),"percentage must be 0–100")
    d=Decimal(str(v))*100;need(d==d.to_integral_value(),"use at most two decimal places")
    return int(d)
def rarity_keys():
    from .gear_rules import max_rank
    return [str(i) for i in range(1,max_rank()+1)]
def percentages(v,keys,exact):
    need(isinstance(v,dict) and set(v)==set(keys),"percentage table must match this module's complete IDs")
    bp={k:percent(v[k]) for k in keys};total=sum(bp.values())
    need(total==10000 if exact else total<=10000,"percentage table must sum to 100" if exact else "exclusive token outcomes must sum to at most 100")
    return {k:x/100 for k,x in bp.items()}
def reward_fields(v,full):
    need(isinstance(v,dict) and set(v)<=set(REWARD_DEFAULT),"unknown reward field")
    z=copy.deepcopy(REWARD_DEFAULT) if full else {}
    for k,x in v.items():
        if k in REWARD_MULTIPLIERS:need(number(x,0,10),k+" multiplier outside 0–10")
        elif k in REWARD_INTS:need(integer(x,0,10),k+" quantity multiplier must be 0–10 integer")
        elif k in PERCENT_FIELDS:x=None if x is None else percent(x)/100
        elif k=="token_chances":x=None if x is None else percentages(x,list(TOKENS),False)
        elif k=="loot_rarity_weights":x=None if x is None else percentages(x,rarity_keys(),True)
        z[k]=copy.deepcopy(x)
    return z
def defaults():
    return {"rewards":{"default":copy.deepcopy(REWARD_DEFAULT),"activities":{}},"difficulty":copy.deepcopy(DIFFICULTY_DEFAULT),"progression":copy.deepcopy(PROGRESSION_DEFAULT)}
def validate(value):
    need(isinstance(value,dict),"rules object required")
    r=value.get("rewards",{});d=value.get("difficulty",{});p=value.get("progression",{})
    need(isinstance(r,dict) and set(r)<={"default","activities"},"invalid reward sections")
    act=r.get("activities",{})
    need(isinstance(act,dict) and set(act)<=set(ACTIVITIES),"unknown activity override")
    rewards={"default":reward_fields(r.get("default",{}),True),"activities":{k:reward_fields(v,False) for k,v in act.items()}}
    need(isinstance(d,dict) and set(d)<=set(DIFFICULTY_DEFAULT),"unknown difficulty field")
    diff={**DIFFICULTY_DEFAULT,**d}
    preset=diff["preset"];need(isinstance(preset,str) and preset in {*PRESETS,"custom"},"unknown difficulty preset")
    for k in DIFFICULTY_FIELDS:
        lo,hi=(0,10) if k=="reward_multiplier" else (0,3) if k=="enemy_regen" else (.25,3)
        need(number(diff[k],lo,hi),k+" outside safe range")
    if preset!="custom":diff={**diff,**{k:PRESETS[preset].get(k,1) for k in DIFFICULTY_FIELDS if k!="reward_multiplier"}}
    need(isinstance(p,dict) and set(p)<=set(PROGRESSION_DEFAULT),"unknown progression field")
    progression={**PROGRESSION_DEFAULT,**copy.deepcopy(p)}
    daily=progression["daily_farm_marks"];need(daily is None or integer(daily,0,100),"daily marks outside 0–100")
    rel=progression["relationship_points"]
    need(rel is None or isinstance(rel,dict) and set(rel)=={"win","loss","draw"} and all(integer(x,-100,100) for x in rel.values()),"invalid relationship points")
    for k in ("training_cost","gear_cost"):need(number(progression[k],0,10),k+" multiplier outside 0–10")
    return {"rewards":rewards,"difficulty":diff,"progression":progression}
def metadata():
    return {"activities":list(ACTIVITIES),"gear_rarities":rarity_keys(),"token_ids":list(TOKENS),
            "difficulty_presets":{k:{**DIFFICULTY_DEFAULT,**v,"preset":k} for k,v in PRESETS.items()},
            "features":{"materials":bool(read("crafting",{}).get("enabled") or read("gear_rules",{}).get("materials")),"special":bool(read("implants",{}).get("enabled")),"module_resources":bool(read("fame",{}).get("enabled") or read("patrons",{}).get("enabled") or read("frontier_systems",{}).get("enabled"))}}
def snapshot(a):
    # Only the combat subset is persisted on a battle or farming receipt.
    from .custom_game import snapshot as account_snapshot
    s=account_snapshot(a)
    if s is None:return None
    return {"revision":s["revision"],"rules":validate(s["rules"])}
def validate_snapshot(s):
    if s is None:return None
    need(isinstance(s,dict) and set(s)=={"revision","rules"} and integer(s["revision"],0,CAP),"invalid battle rules snapshot")
    return {"revision":s["revision"],"rules":validate(s["rules"])}
def activity(s):
    if s.get("custom_activity"):return s["custom_activity"]
    if s.get("operation_path"):return "operation_path"
    if s.get("scenario_path"):return "scenario_path"
    return s.get("mode")
def battle_rules(s):
    x=s.get("custom_game_rules")
    return x.get("rules") if isinstance(x,dict) else None
def reward_config(s):
    v=battle_rules(s)
    if not v:return None
    r=v["rewards"]
    return {**r["default"],**r["activities"].get(activity(s),{})}
def difficulty_config(s):
    v=battle_rules(s);return v["difficulty"] if v else None
def progression_config(s):
    v=battle_rules(s);return v["progression"] if v else None
def account_progression(a):
    from .custom_game import effective_rules
    v=effective_rules(a)
    return v["progression"] if v else None
def account_cost(a,k,value):
    p=account_progression(a)
    return scale(value,p[k]) if p else value
def scale(value,mult,cap=CAP):
    # Avoid unbounded additions and fractional currency. Exact zero/one are meaningful.
    return max(0,min(cap,round(value*mult)))
def reward_scale(s,value,k):
    r=reward_config(s);d=difficulty_config(s)
    if r is None:return value
    return scale(value,r[k]*d["reward_multiplier"])
def scale_reward_amounts(s,rewards):
    if reward_config(s) is None:return rewards
    out=dict(rewards)
    for k,setting in (("promotion","points"),("training","training"),("xp","xp")):
        if k in out:out[k]=reward_scale(s,out[k],setting)
    return out
def optional_chance(s,k,default_bp):
    r=reward_config(s)
    return default_bp if r is None or r[k] is None else percent(r[k])
def token_odds(s,base):
    r=reward_config(s)
    if not r or base is None:return base
    quantity=reward_scale(s,1,"token_amount")
    if r["token_chances"] is None:return {**base,"quantity_multiplier":quantity,"custom":True}
    chances={k:percent(v) for k,v in r["token_chances"].items()}
    return {**base,"chances":chances,"none":10000-sum(chances.values()),"custom":True,"quantity_multiplier":quantity}
def grant_tokens(a,s,base_odds=None,first_clear=False,fixed=None,roll=None):
    """Eligible settlement only. One exclusive random outcome, fixed first-clear
    reward independent. Fixed milestones retain module guarantee unless explicitly overridden."""
    r=reward_config(s)
    if r is None:raise ValueError("No frozen custom rules")
    if not is_progression(a):return {}
    wanted={}
    if fixed is not None and r["token_chances"] is None:wanted.update(fixed)
    elif base_odds is not None or (fixed is not None and r["token_chances"] is not None):
        odds=token_odds(s,base_odds or {"chances":dict.fromkeys(TOKENS,0),"none":10000})
        roll=secrets.randbelow(10000) if roll is None else roll
        for k,chance in odds["chances"].items():
            if roll<chance:wanted[k]=wanted.get(k,0)+1;break
            roll-=chance
    # Round each independently accrued reward, not their combined total.
    wanted={k:reward_scale(s,n,"token_amount") for k,n in wanted.items()}
    if first_clear:
        p=read("progression");n=p.get("first_clear_standard",1);k=p.get("starter_token",TOKENS[0])
        if n:wanted[k]=wanted.get(k,0)+reward_scale(s,n,"token_amount")
    wallet=balances(a);result={}
    for k,n in wanted.items():
        if k not in wallet:continue
        actual=min(CAP-wallet[k],n)
        if actual:wallet[k]+=actual;result[k]=actual
    a.recruit_tokens=wallet
    return result
def abstract_encounter(rules,conditions,operation,mode):
    # Keep authored objective comparisons, cooperation systems and abstract
    # workload/resolve loops intact; no generic HP reinterpretation.
    return bool(rules.get("debate") or rules.get("processes") or rules.get("team_support") or mode=="negotiation" or (conditions or {}).get("humanitarian") or (operation or {}).get("negotiation") or (operation and operation.get("allow_defeat") is False and (operation.get("mission_type") in ("social","negotiation","technical","information","reconnaissance") or any(o.get("kind") in ("convince","rating_at_least","solve_technical","link_information") for o in operation.get("objectives",[])))))
def configure_difficulty(s,snap,boss_setup=None,mission_conditions=None,operation_setup=None):
    if snap is None:return
    s["custom_game_rules"]=copy.deepcopy(snap)
    d=difficulty_config(s)
    c=s.get("combat_rules",{})
    op=operation_setup if operation_setup is not None else (mission_conditions or {}).get("operations",{})
    abstract=abstract_encounter(c,mission_conditions,op,s.get("mode"))
    s["custom_game_difficulty_applied"]={"abstract":abstract,"preset":d["preset"]}
    for u in s["units"]:
        if u["side"]!="B":continue
        campaign=d["campaign_scale"] if s.get("mode")=="campaign" and not abstract else 1
        boss=d["boss_scale"] if boss_setup and u["id"]=="B0" and not abstract else 1
        def product(k):return max(.125,min(6,d[k]*campaign*boss)) if not abstract else 1
        hp=product("enemy_hp");damage=product("enemy_damage");defense=product("enemy_defense")
        initiative=max(.25,min(3,d["enemy_initiative"]))
        heal=1 if abstract else d["enemy_healing"]
        # Positive pool regeneration only; resources with inverse burden
        # semantics retain their existing handling and caps.
        if (hp,damage,defense,initiative)!=(1,1,1,1):
            u["max_hp"]=max(1,round(u["max_hp"]*hp));u["hp"]=u["max_hp"];u["shield"]=min(u["max_hp"],max(0,round(u["shield"]*hp)))
            u["stats"]["hp"]=u["max_hp"]
            for k,f in (("attack",damage),("defense",defense),("initiative",initiative)):
                if f!=1:u["stats"][k]=max(1,round(u["stats"][k]*f))
        u["custom_enemy_factors"]={"damage":damage,"healing":heal,"regen":d["enemy_regen"]}
def enemy_factor(s,u,key):
    if not u or u.get("side")!="B" or not battle_rules(s):return 1
    if u.get("custom_enemy_factors"):return u["custom_enemy_factors"].get(key,1)
    # Summon inherits its owner's already-scaled attack/HP; only independent
    # recovery/regen/percentage effects consult the frozen factor.
    owner=next((x for x in s.get("units",[]) if x.get("id")==u.get("owner_unit")),None)
    return owner.get("custom_enemy_factors",{}).get(key,1) if owner else 1
