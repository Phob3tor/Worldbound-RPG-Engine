"""Per-character tactical preferences. All targets and legal skills come from the combat engine."""
PRIORITIES=("balanced","healing","damage","control","protection","support")
WEIGHTS={
    "balanced":(1.,.85,1.,1.,1.),
    "healing":(.65,2.2,1.,1.25,1.),
    "damage":(2.2,.65,.65,.65,.7),
    "control":(.8,.85,2.4,.85,1.),
    "protection":(.75,1.1,1.,2.3,1.),
    "support":(.8,1.1,1.2,1.15,2.25),
}

def validate_priority(value):
    if not isinstance(value,str) or value not in PRIORITIES:
        raise ValueError("Invalid auto-battle priority")
    return value

def priority(state):
    value=state.get("ai_priority","balanced")
    return value if isinstance(value,str) and value in PRIORITIES else "balanced"

def ranked_actions(s,u,available,valid_targets,estimate,val,mods,has):
    """Utility of an actual legal move, not a category override.

    Score useful damage, missing HP, distinct status effects, defensive room
    and resource needs separately. Group actions count each actual recipient;
    random targets use expected utility, not an imaginary best target.
    """
    import math
    from .combat import flag_effects,pressure,typed_status_resistance
    from . import combat_resources as resources,combat_summons as summons,combat_extended as extended,duels
    wd,wh,wc,wp,ws=WEIGHTS[priority(u)]
    scale=max(15,val(s,u,"attack"))
    candidates=[]
    for a in available(s,u):
        legal=valid_targets(s,u,a)
        if not legal:continue
        aid=a["id"];level=extended.ability_level(s,u,aid)
        level_scale=1+.08*(level-1)
        def combo_factor(targets):
            if not extended.enabled(s):return 1.
            # Expected allocation, not imaginary full bonuses on every AoE hit.
            # Actual combat consumes markers and tracks exact per-turn limits.
            room=max(0,s.get("combat_rules",{}).get("max_combo_chain",1)-u.get("combo_chain_used",0))
            wanted=sum(len(extended.matches(s,u,u if e.get("to")=="self" else t,e,aid)) for t in targets for e in a["effects"] if e["op"]=="damage")
            return min(1.,room/max(1,wanted)) if wanted else 1.
        def utility(t,factor=1.):
            custom=duels.score(s,u,a,t,scale)
            if custom is not None:return custom
            damage=heal=control=protect=support=0.
            for e in a["effects"]:
                to=u if e.get("to")=="self" else t
                op=e["op"];alive=to["hp"]>0
                fraction=to["hp"]/max(1,to["max_hp"])
                enemy=to["side"]!=u["side"]
                if op=="damage" and alive and enemy:
                    if s.get("team_support"):
                        from . import team_support
                        if team_support.psychological(s,e.get("type")):
                            control+=scale*.12*(team_support.morale(s,to)/100.0);continue
                    if extended.enabled(s):
                        d=estimate(s,u,to,e,level,aid,include_extended=False)
                        d*=1+(extended.multiplier(s,u,to,e,aid)-1)*factor
                    else:d=estimate(s,u,to,e,level,aid)
                    chance=max(.20,min(.99,a.get("accuracy",.95)*val(s,u,"accuracy")-val(s,to,"evasion")+.12))
                    crit=max(0,min(.8,val(s,u,"crit")+e.get("crit_bonus",0))) if a.get("critical",True) else 0
                    d*=1+crit*(val(s,u,"crit_damage")-1)
                    hp=to["hp"]+to["shield"]
                    damage+=chance*(min(d,hp)+(.30*scale if d>=hp else 0))
                    cd,cc,ch,cp=extended.combo_ai(s,u,to,e,aid,scale)
                    damage+=chance*cd*factor;control+=chance*cc*factor;heal+=chance*ch*factor;protect+=chance*cp*factor
                    if e.get("lifesteal"):
                        missing=max(0,u["max_hp"]-u["hp"])
                        heal+=chance*min(missing,max(0,min(d,to["hp"])-to["shield"])*e["lifesteal"]*pressure(s)[1])
                elif op=="heal" and alive and not enemy:
                    usable=max(0,to["max_hp"]-to["hp"])
                    estimate_heal=estimate(s,u,to,e,level)*max(0,min(2,1+mods(s,to).get("healing",0)))
                    heal+=min(usable,estimate_heal)*(1+.7*(1-fraction))
                elif op=="revive" and not alive and not enemy:
                    heal+=to["max_hp"]*max(.35,e.get("power",.35))*1.6
                elif op=="shield" and alive and not enemy:
                    room=max(0,to["max_hp"]-to["shield"])
                    protect+=min(room,to["max_hp"]*e.get("power",0)*level_scale*(1+u["stats"].get("shield_power",0))*pressure(s)[1])*(.4+.45*(1-fraction))
                elif op=="status" and alive:
                    key=e.get("status");st=s["statuses"].get(key,{})
                    if not st:continue
                    neg=st.get("kind")=="negative"
                    if neg!=enemy:continue
                    stun=key=="stunned" or st.get("stun") is True
                    if neg and (flag_effects(s,to,"immunity","temporary_immunity") or (stun and (to["stun_guard"] or flag_effects(s,to,"stun","stunned")))):continue
                    old=next((x for x in to["effects"] if x["id"]==key),None)
                    if old and old.get("stacks",1)>=st.get("stack",1) and old.get("turns",0)>=e.get("duration",1):continue
                    useful=1. if old is None else .25
                    if st.get("resource_condition") and not resources.condition_met(to,st["resource_condition"]):useful*=.25
                    upkeep=st.get("resource_upkeep")
                    if upkeep and to.get("resources",{}).get(upkeep["resource"],{}).get("current",0)<upkeep["amount"]:useful*=.35
                    resist=to.get("status_resistances",{}).get(key,0)
                    chance=max(.05,min(.97,(e.get("chance",1)*val(s,u,"status_accuracy")*(1-val(s,to,"status_resistance"))+.12)*(1-resist))) if neg else 1.
                    base=scale*useful*chance*(.42 if stun else .19)
                    if s.get("combat_rules",{}).get("effect_aware_ai"):
                        # Value the expected useful damage/healing of periodic
                        # statuses instead of treating every status as a flat
                        # debuff. Bounded by current need and attack scale;
                        # repeated stacks already present are less useful.
                        horizon=min(3,e.get("duration",1))
                        if neg and st.get("dot"):
                            resistance=max(-.6,min(.78,to["resistances"].get(st.get("damage_type"),0)+val(s,to,"resistance")+typed_status_resistance(s,to,st.get("damage_type"))))
                            future=to["max_hp"]*st["dot"]*horizon*(1-resistance)*chance*useful*.55
                            damage+=min(future,scale*.65,to["hp"]+to["shield"])
                        elif not neg and st.get("hot"):
                            future=to["max_hp"]*st["hot"]*horizon*useful*.6*pressure(s)[1]
                            heal+=min(future,max(0,to["max_hp"]-to["hp"]))
                        if neg:
                            penalty=sum(abs(v) if k!="ap" else .18*abs(v) for k,v in st.get("mods",{}).items())
                            base+=scale*useful*chance*min(.18,penalty*.20)
                    if neg:control+=base
                    elif st.get("invulnerability"):protect+=base*1.6
                    elif key in ("shielded","fortified","protected","temporary_immunity","counterattack"):protect+=base
                    else:support+=base
                elif op in ("cleanse","dispel") and alive:
                    neg=op=="cleanse"
                    if neg==enemy:continue
                    matched=sum(s["statuses"].get(x["id"],{}).get("kind")==("negative" if neg else "positive") for x in to["effects"])
                    n=min(matched,max(0,int(e.get("power",0))))
                    if neg:support+=n*scale*.20
                    else:control+=n*scale*.20
                elif op=="ap" and alive and not enemy:
                    # Actor already spends the skill's AP before gaining any.
                    ap=max(0,to["ap"]-(resources.ap_cost(u,a) if to is u else 0))
                    support+=min(max(0,5-ap),e.get("power",0))*scale*.08
                elif op=="drain_ap" and alive and enemy:
                    control+=min(to["ap"],e.get("power",0))*scale*.12
                elif op in ("resource","drain_resource","transfer_resource") and alive:
                    utility_value=resources.effect_score(u,to,e)*scale*.04
                    if op=="resource" or (op=="transfer_resource" and e.get("direction")=="give"):support+=utility_value
                    else:control+=utility_value
                elif op in extended.ADVANCED_OPS:
                    support+=extended.mechanic_ai(s,u,t,e,scale)
                elif op=="summon":
                    template=summons.template(s,e["summon"]);room=summons.capacity(s,u,e["summon"])
                    if room and template:
                        support+=scale*min(room,e["power"])*min(3,template["duration"])*template["stats"]["attack"]*.85
            return damage*wd+heal*wh+control*wc+protect*wp+support*ws
        if a["target"].startswith(("all_","random_")):
            factor=combo_factor(legal);score=sum(utility(t,factor) for t in legal)
            if a["target"].startswith("random_"):score*=min(2,len(legal))/len(legal)
            rows=[(score,legal[0])]
        else:rows=[(utility(t,combo_factor([t])),t) for t in legal]
        for score,t in rows:
            if a["target"]=="enemy" and t["side"]!=u["side"]:score*=summons.target_factor(t)
            if s.get("encounter"):
                from .encounter_rules import ai_score
                score+=ai_score(s,u,a)
            if s.get("operation"):
                from . import operations
                score+=operations.ai_score(s,u,a,scale,t)
                if a["target"]=="enemy" and t["side"]!=u["side"]:score*=operations.target_factor(s,t)
            if s.get("processes"):
                from .processes import ai_score as process_score
                score+=process_score(s,u,a,scale,t)
            if s.get("debate"):
                from .debate import ai_score as debate_score
                score+=debate_score(s,u,a,scale,t)
            if s.get("team_support"):
                from .team_support import ai_score as support_score
                score+=support_score(s,u,a,scale,t)
            if aid=="wait":score-=scale*.5
            score-=resources.action_cost_score(u,a)*scale*.0125
            candidates.append((score,aid,t["id"]))
    return sorted(candidates,reverse=True)
