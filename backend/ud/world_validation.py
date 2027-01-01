"""Pure data validation for module-specific campaign and activity definitions.

This module deliberately imports no game runtime or database. The registry calls
it during discovery. It raises a labelled ValueError rather than allowing an
invalid module to reach encounter construction or grant arbitrary rewards.
"""
import math,re

_ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
_TOKENS={"standard","elite","rare","epic","legendary","mythic"}
_MATERIALS={"components","alloy","cores"}
_DIFFICULTIES={"easy","normal","hard","expert"}
_BOSS_OPS={"shield","repair","strike","pulse","feedback","pulse_debuff","drain","debuff","purge","summon","resource_drain"}
_BOSS_TIERS=("street","elite","legendary")
_BOUNTY_TIERS=("street","veteran","legendary")
_CONTRACT_METRICS={"wins","arena","campaign","survival","boss","raid","tower","hard","kills","damage","healing","uses","loot"}
_ACHIEVEMENT_METRICS=_CONTRACT_METRICS|{"roster","max_rank","classes","generated","campaign_clear","boss_clear","raid_clear","tower_floor","expedition_claims","training_total","promotions","max_level","talent_max","gear_upgrade","set_pieces"}

def need(cond,msg):
    if not cond:raise ValueError("World rules: "+msg)

def number(x,lo,hi,label,integer=False):
    need(type(x) is int if integer else type(x) in (int,float),label+" must be numeric")
    need(math.isfinite(x) and lo<=x<=hi,label+f" must be {lo}–{hi}")

def objects(rows,label,limit=500):
    need(isinstance(rows,list) and 1<=len(rows)<=limit,label+" must be nonempty array")
    result={}
    for x in rows:
        need(isinstance(x,dict),label+" invalid object")
        k=x.get("id")
        need(isinstance(k,str) and _ID.fullmatch(k) and k not in result,label+" invalid/duplicate ID "+str(k))
        need(isinstance(x.get("name"),str) and 1<=len(x["name"])<=200,label+" missing/invalid name "+k)
        result[k]=x
    return result

def nonempty(x,label,limit=2000):
    need(isinstance(x,str) and 0<len(x)<=limit,label+" must be nonempty text")

def validate_world(data):
    """Validate all world content relationships; return counts for diagnostics."""
    try:
        return _validate_world(data)
    except (KeyError,TypeError,IndexError) as e:
        raise ValueError(f"World rules: Missing/invalid field: {e}") from e

def _validate_world(data):
    rules=data["world_rules"]
    rank_cap=len(data["rarity"]);level_cap=max(x["max_level"] for x in data["rarity"])
    token_ids={t["id"] for t in data["progression"].get("token_definitions",[])} or _TOKENS
    material_ids={t["id"] for t in data["gear_rules"].get("material_definitions",[])} or _MATERIALS
    classes={x["id"] for x in data["classes"]};status={x["id"] for x in data["status_effects"]}
    damage=set(data["damage_types"]);factions=data["factions"]["factions"]
    summon_ids={t["id"] for t in data.get("summons",{}).get("templates",[])}
    resource_ids={t["id"] for t in data.get("combat_resources",{}).get("definitions",[])}
    species=data.get("species",{})
    sets=data["gear_rules"]["sets"];caps={x["rank"]:x["max_level"] for x in data["rarity"]}
    scenes=data["prompts"]["catalog"]["scenes"]
    def scene(k,label):need(k in scenes,label+" references unknown scene: "+str(k))
    def clazz(k,f,label,subtype=None,form=None,groups=None):
        need(k in classes,label+" references unknown class: "+str(k))
        if groups is not None:
            from .groupings import definitions as group_defs
            ds={x["id"]:x for x in group_defs(data)}
            need(isinstance(groups,dict) and set(groups)<=set(ds),label+" unknown authored group")
            need("faction" not in groups or groups["faction"]==f,label+" inconsistent primary group")
            for dim,val in groups.items():need(any(m["id"]==val and (not m.get("classes") or k in m["classes"]) for m in ds[dim]["members"]),label+" invalid authored group member/class")
        if f is not None:
            need(f in factions,label+" references unknown faction: "+str(f))
            if f in species:
                p=species[f];need(k in p.get("allowed_classes",classes),label+" incompatible faction/class: "+str(f)+" / "+k)
                candidates=[t for t in p.get("subtypes",[]) if subtype is None or t["id"]==subtype]
                need(bool(candidates),label+" unknown subgroup subtype")
                if form is not None:candidates=[t for t in candidates if form in {v["value"] for v in t["forms"]}]
                need(bool(candidates),label+" unknown subgroup form")
                if data.get("compatibility",{}).get("rules"):
                    from .compatibility import candidates as allowed_classes
                    need(any(k in allowed_classes(f,t["id"],data=data,groups=groups) for t in candidates),label+" incompatible authored subtype/class")
            else:need(subtype is None and form is None,label+" subtype/form requires a species")
        else:need(subtype is None and form is None,label+" subtype/form requires a faction")
    def gear_set(k,label):
        need(isinstance(k,str) and k in sets,label+" references unknown gear set: "+str(k))
    def phases(p,label,owner=None):
        number(p["hp_factor"],.5,4,label+" HP factor");number(p["attack_factor"],.5,2,label+" attack factor")
        rows=p["phases"];need(isinstance(rows,list) and 1<=len(rows)<=5,label+" requires 1–5 phases")
        threshold=1.1
        for x in rows:
            nonempty(x["name"],label+" phase name")
            nonempty(x["description"],label+" phase description");nonempty(x["telegraph"],label+" phase telegraph")
            number(x["threshold"],.05,1,label+" phase threshold");need(x["threshold"]<threshold,label+" phase thresholds must strictly descend")
            threshold=x["threshold"];op=x["mechanic"];need(op in _BOSS_OPS,label+" unsupported phase effect "+str(op))
            limit=3 if op in ("debuff","summon") else 1 if op in ("drain","purge") else 5 if op=="resource_drain" else .25
            number(x["power"],1 if op in ("summon","resource_drain") else 0,limit,label+" phase power",integer=op in ("summon","resource_drain"))
            if op=="summon":
                need(x.get("summon") in summon_ids,label+" unknown phase summon template")
                # A signature boss summons a declared, compatible creature, not
                # a template that would silently fail due to access rules.
                cfg=data.get("compatibility",{})
                if owner and cfg.get("rules"):
                    from .compatibility import evaluate,candidates
                    cl=owner.get("archetype")
                    identities=[]
                    for f in [owner["faction_id"]] if owner.get("faction_id") else list(factions):
                        profile=species.get(f,{})
                        for sub in [owner["subtype"]] if owner.get("subtype") else ([t["id"] for t in profile.get("subtypes",[])] or [None]):
                            if cl not in candidates(f,sub,data=data,groups=owner.get("groups")):continue
                            identities.append({"faction":f,"group:faction":f,"species":profile.get("species"),"subtype":sub,"class":cl,**{"group:"+k:v for k,v in owner.get("groups",{}).items()}})
                    need(bool(identities) and all(evaluate(facts,"summon",x["summon"],cfg) for facts in identities),label+" boss not compatible with summon "+x["summon"])
            if op=="resource_drain":need(x.get("resource") in resource_ids,label+" unknown phase resource")
            if op in ("debuff","pulse_debuff"):need(x.get("status") in status,label+" unknown phase status")
            if x.get("damage_type") is not None:need(x["damage_type"] in damage,label+" unknown phase damage type")
            elif op in ("strike","pulse","feedback","pulse_debuff"):
                legacy="technology" if op=="feedback" else "psychological" if op=="pulse_debuff" else "explosive"
                need(legacy in damage,label+" requires an explicit phase damage_type")
            for key in ("defense","attack","initiative"):number(x.get(key,1),.5,2,label+" phase "+key)
            number(x.get("entry_shield",0),0,.3,label+" entry shield")
        need(rows[0]["threshold"]==1,label+" first phase threshold must be 1")
    def power_params(x,label):
        number(x["rank"],1,rank_cap,label+" rank",True)
        number(x["level"],1,level_cap,label+" level",True)
        number(x["size"],1,5,label+" size",True)
    def rewards(x,label,quest=True):
        if not isinstance(x,dict):raise ValueError("World rules: Invalid reward: "+label)
        for k in ("promotion","training","farm_marks"):
            number(x.get(k,0),0,100000,label+" "+k,True)
        for key,allowed in (("materials",material_ids),("tokens",token_ids)):
            vals=x.get(key,{})
            need(isinstance(vals,dict) and vals.keys()<=allowed,label+" invalid "+key)
            for k,v in vals.items():number(v,0,100000,label+" "+k,True)
        if quest:
            spec=x.get("gear_specs",[])
            need(isinstance(spec,list) and len(spec)<=10,label+" invalid gear specs")
            for item in spec:
                number(item["rank"],1,rank_cap,label+" gear rank",True);number(item["level"],1,level_cap,label+" gear level",True)

    scene(rules["default_scene"],"default scene")
    conditions=rules.get("scene_conditions",{})
    need(isinstance(conditions,dict) and len(conditions)<=len(scenes),"invalid scene conditions")
    for bg,c in conditions.items():
        scene(bg,"scene condition");nonempty(c["name"],bg+" condition name");nonempty(c["description"],bg+" condition description")
        need(isinstance(c,dict) and c.keys()=={"name","description","status","duration"} and c["status"] in status,bg+" invalid scene condition")
        number(c["duration"],1,3,bg+" condition duration",True)
    enabled=rules.get("enabled_modes")
    if enabled is not None:
        need(isinstance(enabled,list) and len(set(enabled))==len(enabled) and set(enabled)<={"arena","roster","sandbox","training","campaign","survival","scenario","boss","raid","tower","bounty","daily_boss","weekly_challenge"},"unknown enabled mode")
    chapter_rows=objects(data["campaign"],"chapters")
    mission_ids=set();enemy_count=0
    for ch in chapter_rows.values():
        if "background" in ch:scene(ch["background"],ch["id"])
        for mid,m in objects(ch["missions"],ch["id"]+" missions").items():
            need(mid not in mission_ids,"duplicate mission ID "+mid);mission_ids.add(mid)
            power_params(m,mid);number(m["reward"],0,1000,mid+" reward",True)
            scene(m.get("background",rules["default_scene"]),mid)
            if "encounter" in m:
                need(isinstance(m["encounter"],list) and len(m["encounter"])==m["size"],mid+" encounter size mismatch")
                need(m.get("difficulty") in _DIFFICULTIES,mid+" invalid encounter difficulty")
                number(m.get("round_limit"),1,100,mid+" round limit",True)
                for e in m["encounter"]:
                    nonempty(e["name"],mid+" enemy name");nonempty(e["appearance"],mid+" enemy appearance")
                    if "portrait_subject_override" in e:need(type(e["portrait_subject_override"]) is bool,mid+" invalid portrait subject override")
                    clazz(e["archetype"],e.get("faction_id"),mid,e.get("subtype"),e.get("form"),e.get("groups"))
                    if "gender" in e:need(e["gender"] in ("female","male","nonbinary"),mid+" unknown authored gender")
                    number(e["level"],1,caps[m["rank"]],mid+" enemy level",True)
                    need(set(e.get("resistances",{}))<=damage,mid+" unknown enemy resistance type")
                    for v in e.get("resistances",{}).values():number(v,-.75,.85,mid+" enemy resistance")
                    enemy_count+=1
            if "boss" in m:
                need(bool(m.get("encounter")),mid+" boss needs an encounter")
                phases(m["boss"],mid,m["encounter"][0])
    for k in ("legacy_campaign_anchor","legacy_campaign_expansion"):
        need(rules.get(k) is None or rules[k] in mission_ids,"invalid "+k)

    boss_defs=objects(data["bosses"],"bosses")
    for bid,b in boss_defs.items():
        scene(b["background"],bid);clazz(b["archetype"],b.get("faction_id"),bid,b.get("subtype"),b.get("form"),b.get("groups"));clazz(b["minion_archetype"],b.get("minion_faction_id"),bid,b.get("minion_subtype"),b.get("minion_form"),b.get("minion_groups"))
        number(b["rank"],1,rank_cap,bid+" rank",True);number(b["level"],1,caps[b["rank"]],bid+" level",True)
        gear_set(b["set_id"],bid);nonempty(b["set_name"],bid+" set name")
        if "portrait_subject_override" in b:
            need(type(b["portrait_subject_override"]) is bool,bid+" invalid portrait subject override")
            if b["portrait_subject_override"]:nonempty(b.get("portrait_hint"),bid+" explicit creature appearance required")
        need(set(b.get("resistances",{}))<=damage,bid+" unknown boss resistance type")
        for v in b.get("resistances",{}).values():number(v,-.75,.85,bid+" boss resistance")
        phases(b,bid,b)
    tier=rules["boss_tiers"];need(tuple(tier)==_BOSS_TIERS,"boss tiers must be "+str(_BOSS_TIERS)+" in order")
    for id,t in tier.items():
        nonempty(t["label"],id+" tier label")
        for k,lo,hi in (("rank_bonus",0,rank_cap-1),("level_bonus",0,level_cap),("minions",0,4),("reward",0,1000)):
            number(t[k],lo,hi,id+" "+k,True)
        number(t["hp"],.5,2,id+" tier HP");number(t["attack"],.5,2,id+" tier attack")

    mods=rules["raid_modifiers"];need(isinstance(mods,dict) and mods,"raid modifiers required")
    for id,m in mods.items():
        need(bool(_ID.fullmatch(id)),id+" invalid modifier ID")
        nonempty(m["name"],id+" name");nonempty(m["description"],id+" description");need(m["side"] in ("A","B"),id+" unknown side")
        effect=set(m)&{"stat","shield","status","ap"};need(len(effect)==1,id+" requires exactly one modifier effect")
        if "stat" in m:need(m["stat"] in ("defense","attack","initiative"),id+" unsupported stat");number(m["factor"],.5,1.5,id+" factor")
        if "shield" in m:number(m["shield"],0,.3,id+" shield")
        if "status" in m:need(m["status"] in status,id+" unknown status")
        if "ap" in m:number(m["ap"],-3,3,id+" AP",True)
    raid_defs=objects(data["raids"],"raids")
    for id,r in raid_defs.items():
        scene(r["background"],id);gear_set(r["set_id"],id);number(r["reward"],0,1000,id+" reward",True)
        stages=objects(r["stages"],id+" stages",10)
        need(any(s.get("boss_id") for s in stages.values()),id+" requires a boss stage")
        for sid,s in stages.items():
            power_params(s,id+" "+sid);scene(s["background"],sid)
            number(s["round_limit"],1,100,sid+" round limit",True);number(s["recovery"],0,.3,sid+" recovery")
            need(s["difficulty"] in _DIFFICULTIES,sid+" invalid difficulty")
            need(isinstance(s["modifiers"],list) and s["modifiers"] and set(s["modifiers"])<=mods.keys(),sid+" unknown/missing raid modifiers")
            if s.get("boss_id"):
                need(s["boss_id"] in boss_defs,sid+" unknown boss")
                need(s.get("boss_tier") in tier,sid+" unknown boss tier")

    tower=rules["tower"];need(tower["total"]==40,"v1.0 tower must have 40 floors")
    gear_set(tower["set_id"],"tower")
    need(len(tower["bands"])==8,"tower must have eight five-floor bands")
    for i,b in enumerate(tower["bands"]):
        need(isinstance(b,list) and len(b)==8,"invalid tower band")
        name,desc,rank,start,step,size,diff,bg=b;nonempty(name,"tower band name");nonempty(desc,"tower band description")
        power_params(dict(rank=rank,level=start,size=size),"tower band")
        number(step,0,30,"tower level step",True);need(diff in _DIFFICULTIES,"invalid tower difficulty");scene(bg,"tower band")
    need(isinstance(tower["compositions"],list) and tower["compositions"],"tower compositions required")
    for row in tower["compositions"]:
        need(isinstance(row,list) and 1<=len(row)<=100 and set(row)<=classes,"invalid tower composition")
    need(set(tower["milestone_tokens"])=={str(f) for f in range(5,41,5)} and set(tower["milestone_tokens"].values())<=token_ids,"invalid tower milestone reward table")

    scale=tower["scaling"]
    for k in ("after_floor","late_after","gear_after_floor"):number(scale[k],0,40,"tower "+k,True)
    number(scale["step"],0,.1,"tower scale step")
    need(1+(40-scale["after_floor"])*scale["step"]<=2.5,"tower scaling exceeds allowed multiplier")
    for k in ("round_limit","late_round_limit"):number(scale[k],1,100,"tower "+k,True)
    for k in ("promotion_base","promotion_per_floor","milestone_bonus","milestone_per_floor","training_bonus","xp_base","xp_per_floor","milestone_xp"):
        number(scale[k],0,10000,"tower "+k,True)
    for k in ("early_gear_count","late_gear_count"):number(scale[k],0,10,"tower "+k,True)

    bounty=rules["bounty"];gear_set(bounty["set_id"],"bounty")
    need(tuple(bounty["tiers"])==_BOUNTY_TIERS,"invalid bounty tiers")
    for id,b in bounty["tiers"].items():
        nonempty(b["label"],id+" bounty label");nonempty(b["description"],id+" bounty description")
        for k,lo,hi in (("rank",1,rank_cap),("level",1,level_cap)):
            need(len(b[k])==2 and b[k][0]<=b[k][1],id+" invalid bounty "+k+" range")
            for v in b[k]:number(v,lo,hi,id+" bounty "+k,True)
        number(b["size"],1,5,id+" bounty size",True)
        number(b["multiplier"],1,1.4,id+" bounty multiplier");number(b["round_limit"],1,100,id+" bounty round limit",True)
        need(b["difficulty"] in _DIFFICULTIES and b["token"] in token_ids,id+" invalid difficulty/token")
        for k in ("promotion","training","xp"):number(b[k],0,100000,id+" bounty "+k,True)
        number(b["gear_count"],0,10,id+" bounty gear_count",True)
    for k in ("adjectives","nouns"):
        need(isinstance(bounty[k],list) and bounty[k],"bounty "+k+" required")
        for n in bounty[k]:nonempty(n,"bounty name element",50)
    need(isinstance(bounty["lead_classes"],list) and bounty["lead_classes"] and set(bounty["lead_classes"])<=classes,"unknown bounty lead class")
    need(isinstance(bounty["backgrounds"],list) and bounty["backgrounds"],"bounty backgrounds required")
    for b in bounty["backgrounds"]:scene(b,"bounty")

    for id,r in objects(rules["expeditions"],"expedition routes",100).items():
        power_params(r,id);need(r["size"]<=3,id+" expedition size exceeds 3")
        number(r["seconds"],60,604800,id+" expedition duration",True)
        rewards(r["reward"],id,False);scene(r.get("background",rules["default_scene"]),id)
    for key in ("limited_name","limited_description","allegiance_name","allegiance_description"):
        nonempty(rules["challenges"][key],"challenge "+key)
    def trial_reward(reward,label):
        rewards(reward,label,False)
        number(reward["xp"],0,100000,label+" XP",True)
        number(reward["gear_count"],0,10,label+" gear count",True)
    daily=rules["challenges"]["daily"]
    power_params(daily,"daily boss");need(daily["difficulty"] in _DIFFICULTIES,"daily boss difficulty")
    number(daily["round_limit"],1,100,"daily boss round limit",True)
    number(daily["strong_resistance"],0,.85,"daily strong resistance");number(daily["weak_resistance"],-.75,0,"daily weak resistance")
    need(len(damage)>=2,"rotating daily boss requires at least two damage types")
    trial_reward(daily["reward"],"daily boss")
    weekly=rules["challenges"]["weekly"]
    for slot in ("limited","allegiance"):
        x=weekly[slot];power_params(x,slot);need(x["difficulty"] in _DIFFICULTIES,slot+" weekly difficulty")
        if slot=="limited":number(x["restriction"]["max_rank"],1,rank_cap,"weekly max rank",True)
        else:number(x["restriction"]["min_faction"],1,5,"weekly allegiance count",True)
    number(weekly["round_limit"],1,100,"weekly round limit",True)
    trial_reward(weekly["reward"],"weekly")
    rotations=weekly.get("rotations",{})
    need(isinstance(rotations,dict) and rotations.keys()<={"limited","allegiance"},"invalid weekly rotation slots")
    gear_categories=data["gear_rules"].get("categories",{}) or {k:{} for k in data["gear_rules"]["slots"]}
    for slot,variants in rotations.items():
        need(isinstance(variants,list) and 1<=len(variants)<=30,"empty/oversized weekly rotation")
        for i,v in enumerate(variants):
            label=f"weekly {slot} variant {i+1}"
            nonempty(v["name"],label+" name");nonempty(v["description"],label+" description")
            merged={**weekly[slot],**v}
            power_params(merged,label);need(merged["difficulty"] in _DIFFICULTIES,label+" difficulty")
            r=v["restriction"]
            need(isinstance(r,dict) and bool(r) and r.keys()<={"max_rank","min_faction","featured_faction","faction_id","only_faction","min_distinct_factions","excluded_classes","required_classes","excluded_gear_categories"},label+" restriction keys")
            if "max_rank" in r:number(r["max_rank"],1,rank_cap,label+" max rank",True)
            if "min_faction" in r:number(r["min_faction"],1,5,label+" min grouping count",True)
            if "min_distinct_factions" in r:number(r["min_distinct_factions"],1,min(5,len(factions)),label+" mixed grouping count",True)
            for k in ("featured_faction","only_faction"):
                if k in r:need(type(r[k]) is bool,label+" invalid boolean "+k)
            if "faction_id" in r:need(r["faction_id"] in factions,label+" unknown grouping")
            if "min_faction" in r or r.get("only_faction"):need(r.get("featured_faction") or r.get("faction_id") in factions,label+" requires featured or fixed grouping")
            if r.get("only_faction"):need(r.get("min_distinct_factions",1)==1,label+" contradictory grouping rules")
            for k,allowed in (("excluded_classes",classes),("required_classes",classes),("excluded_gear_categories",gear_categories)):
                if k in r:need(isinstance(r[k],list) and r[k] and len(set(r[k]))==len(r[k]) and set(r[k])<=set(allowed),label+" invalid "+k)
            need(not set(r.get("excluded_classes",[]))&set(r.get("required_classes",[])),label+" contradictory class rules")
            need(len(r.get("required_classes",[]))<=5 and len(r.get("excluded_classes",[]))<len(classes),label+" impossible class rules")
    relation=rules.get("relationships",{})
    if relation:
        types={"Friends","Rivals","Teammates","Acquaintances"}
        need(isinstance(relation,dict) and relation.keys()<={"labels","contexts","bonuses","training_routes"},"invalid relationship rules")
        need(isinstance(relation.get("labels",{}),dict) and relation.get("labels",{}).keys()<=types,"unknown relationship label")
        for label in relation.get("labels",{}).values():nonempty(label,"relationship label",80)
        if "contexts" in relation:objects(relation["contexts"],"relationship contexts",30)
        if "training_routes" in relation:need(isinstance(relation["training_routes"],list) and set(relation["training_routes"])<={x["id"] for x in rules["expeditions"]},"unknown relationship training route")
        for k,bonus in relation.get("bonuses",{}).items():
            need(k in types and isinstance(bonus,dict) and bonus.keys()<={"defense","initiative","attack","accuracy","status_accuracy","status_resistance","healing"}, "unknown relationship bonus")
            for stat,val in bonus.items():number(val,0,.06,"relationship "+stat)
    q=rules["quests"];nonempty(q["rotation_salt"],"contract rotation salt",120)
    ids=set()
    for period in ("daily_groups","weekly_groups"):
        need(isinstance(q[period],list) and 1<=len(q[period])<=20,period+" invalid groups")
        for group in q[period]:
            for id,t in objects(group,period,50).items():
                need(id not in ids,period+" reused task ID "+id);ids.add(id)
                need(t["metric"] in _CONTRACT_METRICS,id+" unknown contract metric")
                number(t["target"],1,1_000_000_000,id+" target",True);nonempty(t["label"],id+" label");rewards(t["reward"],id)
    for id,t in objects(q["achievements"],"achievements",500).items():
        need(id not in ids,"reused achievement ID "+id);ids.add(id)
        need(t["metric"] in _ACHIEVEMENT_METRICS,id+" unknown achievement metric")
        number(t["target"],1,1_000_000_000,id+" target",True);nonempty(t["label"],id+" label");nonempty(t["category"],id+" category")
        rewards(t["reward"],id)
    need(isinstance(q["login_rewards"],list) and 1<=len(q["login_rewards"])<=31,"invalid login rotation")
    for i,r in enumerate(q["login_rewards"]):rewards(r,"login "+str(i+1))
    return {"bosses":len(boss_defs),"raids":len(raid_defs),"authored_enemies":enemy_count,"expeditions":len(rules["expeditions"])}
