"""Optional bounded, declarative battle-only combo, mimic and form mechanics.

No new combat behavior is applied to an old snapshot without an explicit
version. Rules and skill definitions are snapshotted at battle creation. All
counter, combo and extra action execution is nonrecursive; character data is
never modified by the temporary abilities or forms here.
"""
from __future__ import annotations
import math,re,copy
ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
ADVANCED_OPS={"mimic","extra_action","shapeshift"}
COPYABLE_OPS={"damage","status","heal","shield","cleanse","dispel"}
REACTION_OPS={"counter","passive_reflect","survive","kill_ap"}
FORM_MODS={"attack","defense","initiative","accuracy","evasion","crit","crit_damage","status_accuracy","status_resistance","resistance","damage_taken","healing"}
COMBO_DAMAGE_CAP=.30


def require(ok,message):
    if not ok:raise ValueError("Extended combat: "+message)

def integer(v,lo,hi):return type(v) is int and lo<=v<=hi

def number(v,lo,hi):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi

def ids(v,allowed,limit=20,required=False):
    return isinstance(v,list) and (len(v)>0 or not required) and len(v)<=limit and all(isinstance(x,str) and x in allowed for x in v) and len(set(v))==len(v)

def copyable(a):
    return not a.get("encounter_effect") and not a.get("operation_effect") and not a.get("process_effect") and not a.get("debate_effect") and not a.get("support_effect") and a.get("copyable") is True and a.get("category")!="passive" and a.get("ability_type") not in ("ultimate","reaction") and bool(a.get("effects")) and all(e.get("op") in COPYABLE_OPS for e in a["effects"])


def validate(data):
    rules=data.get("combat_rules",{});abilities={a["id"]:a for a in data.get("abilities",[])};statuses={x["id"]:x for x in data.get("status_effects",[])};types=set(data.get("damage_types",[]))
    raw=rules.get("status_combos",[])
    require(isinstance(raw,list) and len(raw)<=100,"invalid status combo list")
    require(integer(rules.get("max_combo_chain",1),1,3),"combo chain cap must be 1..3")
    seen=set()
    for r in raw:
        require(isinstance(r,dict) and set(r)<={"id","name","required_statuses","damage_types","abilities","require_partner","bonus_damage","effects","consume_statuses","cooldown","max_per_turn"},"unsupported combo configuration")
        rid=r.get("id");require(isinstance(rid,str) and ID.fullmatch(rid) and rid not in seen,"duplicate/invalid combo ID");seen.add(rid)
        require(isinstance(r.get("name"),str) and 0<len(r["name"])<=100,rid+" missing combo name")
        req=r.get("required_statuses",[]);require(ids(req,statuses,limit=5,required=True),rid+" invalid required statuses")
        enabled_types=r.get("damage_types",[]);enabled_abilities=r.get("abilities",[])
        require(ids(enabled_types,types,limit=20) and ids(enabled_abilities,abilities,limit=100) and (enabled_types or enabled_abilities),rid+" requires approved triggering types or abilities")
        require(all(abilities[id]["category"]!="passive" and any(e["op"]=="damage" for e in abilities[id]["effects"]) for id in enabled_abilities),rid+" combo ability must perform active damage")
        require(type(r.get("require_partner",False)) is bool,rid+" invalid partner flag")
        require(ids(r.get("consume_statuses",[]),set(req),limit=5),rid+" consumption must reference required statuses")
        require(number(r.get("bonus_damage",0),0,COMBO_DAMAGE_CAP),rid+" invalid damage bonus")
        require(integer(r.get("cooldown",0),0,6) and integer(r.get("max_per_turn",1),1,2),rid+" invalid cooldown/turn cap")
        effects=r.get("effects",[])
        require(isinstance(effects,list) and len(effects)<=3 and (effects or r.get("bonus_damage",0)>0),rid+" requires a bounded effect")
        for e in effects:
            require(isinstance(e,dict),rid+" invalid combo effect")
            op=e.get("op")
            if op=="status":require(set(e)<={"op","status","duration","chance","to"} and e.get("status") in statuses and integer(e.get("duration"),1,2) and number(e.get("chance",1),0,1) and e.get("to") in (None,"self"),rid+" invalid combo status")
            elif op=="damage":require(set(e)<={"op","power","type"} and e.get("type") in types and number(e.get("power"),0,.35),rid+" invalid secondary damage")
            elif op=="drain_ap":require(set(e)<={"op","power"} and integer(e.get("power"),1,2),rid+" invalid AP drain")
            elif op in ("heal","shield"):require(set(e)<={"op","power","to"} and e.get("to")=="self" and number(e.get("power"),0,.12),rid+" invalid self recovery")
            else:require(False,rid+" unsupported combo effect: "+str(op))
        require(sum(x.get("power",0) for x in effects if x["op"]=="damage")<=.350001,rid+" total secondary damage exceeds cap")
        require(sum(x.get("power",0) for x in effects if x["op"] in ("heal","shield"))<=.180001,rid+" total recovery exceeds cap")
    forms=rules.get("forms",[]);require(isinstance(forms,list) and len(forms)<=24,"invalid temporary forms")
    form_ids=set()
    for f in forms:
        require(isinstance(f,dict) and set(f)<={"id","name","mods","abilities","replace_abilities"},"invalid form configuration")
        id=f.get("id");require(isinstance(id,str) and ID.fullmatch(id) and id not in form_ids,"invalid/duplicate form ID");form_ids.add(id)
        require(isinstance(f.get("name"),str) and 0<len(f["name"])<=100,id+" invalid form name")
        mods=f.get("mods",{});require(isinstance(mods,dict) and len(mods)<=8 and all(k in FORM_MODS and number(v,-.25,.25) for k,v in mods.items()),id+" invalid form modifiers")
        form_skills=f.get("abilities",[]);require(ids(form_skills,abilities,limit=4),id+" unknown/excessive form skills")
        require(bool(mods or form_skills),id+" empty form")
        require(type(f.get("replace_abilities",False)) is bool and (not f.get("replace_abilities") or form_skills),id+" invalid skill replacement")
        for k in form_skills:
            a=abilities[k];require(a["category"]!="passive" and not any(e["op"] in ADVANCED_OPS|{"summon","revive"} for e in a["effects"]),id+" form skills cannot copy, transform, summon, revive or grant actions")
    for status in statuses.values():
        if "suppress_tags" in status:
            tags=status["suppress_tags"]
            require(status["kind"]=="negative" and isinstance(tags,list) and 1<=len(tags)<=20 and all(isinstance(t,str) and 0<len(t)<=80 for t in tags) and len(set(tags))==len(tags),status["id"]+" invalid suppressed ability tags")
    for a in abilities.values():
        id=a["id"];kind=a.get("ability_type")
        if kind is not None:
            require(kind in ("active","passive","reaction","ultimate"),id+" invalid authored ability type")
            require((kind in ("passive","reaction"))==(a["category"]=="passive"),id+" mismatched active/passive type")
            if kind=="reaction":require(any(e["op"] in REACTION_OPS for e in a["effects"]),id+" reaction has no reactive effect")
            if kind=="ultimate":require(bool(a.get("resource_costs")) and a["cooldown"]>=3,id+" ultimate needs resource costs and cooldown >=3")
        if "copyable" in a:
            require(type(a["copyable"]) is bool,id+" invalid copyable flag")
            if a["copyable"]:require(copyable(a),id+" only explicitly safe ordinary active skills can be copied")
        for e in a["effects"]:
            if "body_bonus" in e:
                b=e["body_bonus"]
                require(e["op"]=="heal" and isinstance(b,dict) and set(b)=={"forms","power"} and ids(b["forms"],set(data.get("species",{})),limit=20,required=True) and number(b["power"],0,.20),id+" invalid body-specific recovery bonus")
        advanced=[e for e in a["effects"] if e["op"] in ADVANCED_OPS]
        require(len(advanced)<=1,id+" at most one advanced effect per ability")
        for e in advanced:
            op=e["op"]
            if op=="mimic":
                require(a["target"] in ("enemy","ally") and set(e)<={"op","duration","power"} and integer(e.get("duration"),1,3) and integer(e.get("power",1),1,1),id+" invalid mimic effect")
            elif op=="extra_action":
                require(set(e)<={"op","power","to"} and integer(e.get("power"),1,1) and (e.get("to")=="self" or a["target"]=="self"),id+" invalid bounded extra action")
            elif op=="shapeshift":
                require(set(e)<={"op","form","duration","power","to"} and e.get("form") in form_ids and integer(e.get("duration"),1,3) and integer(e.get("power",1),1,1) and (e.get("to")=="self" or a["target"]=="self"),id+" invalid shapeshift effect")
    return True


def configured(rules,defs,statuses):
    return bool(rules.get("status_combos") or rules.get("forms") or any(s.get("suppress_tags") for s in statuses.values()) or any(a.get("copyable") or a.get("ability_type") or any(e.get("op") in ADVANCED_OPS for e in a.get("effects",[])) for a in defs.values()))

def enabled(s):return s.get("extended_combat_version")==1

def form_abilities(rules):return {id for f in rules.get("forms",[]) for id in f.get("abilities",[])}

def form(s,u):
    if not enabled(s):return None
    id=(u.get("temporary_form") or {}).get("id")
    return next((f for f in s.get("combat_rules",{}).get("forms",[]) if f["id"]==id),None)

def form_mods(s,u):
    f=form(s,u);return f.get("mods",{}) if f else {}

def skill_ids(s,u):
    base=list(u.get("abilities",[]))
    if not enabled(s):return base
    f=form(s,u)
    if f:
        if f.get("replace_abilities"):base=[]
        base.extend(f.get("abilities",[]))
    copied=u.get("temporary_copy") or {}
    if copied.get("turns",0)>0 and copied.get("id") in s["abilities"]:base.append(copied["id"])
    return list(dict.fromkeys(base))

def copied_skill(s,u,id):
    c=u.get("temporary_copy") or {}
    if not enabled(s) or c.get("id")!=id or c.get("turns",0)<=0 or id in u.get("abilities",[]):return None
    a=s["abilities"].get(id,{})
    if not copyable(a):return None
    out=copy.deepcopy(a);cost=a.get("resource_costs",{}) or {}
    # Copied technique uses a bounded AP cost instead of inventing missing
    # class-specific resource bars; cannot provide the source class's gains.
    out["ap"]=max(1,min(3,max(a.get("ap",0),max(cost.values(),default=1))))
    out.pop("resource_costs",None);out.pop("resource_gains",None)
    out.update(copied=True,copy_source=c.get("source"),copy_turns=c["turns"],ability_type="active")
    return out

def ability_level(s,u,id):
    if copied_skill(s,u,id) is not None:return 1
    f=form(s,u)
    if f and id in f.get("abilities",[]) and id not in u.get("abilities",[]):return 1
    return u.get("ability_levels",{}).get(id,1)

def suppressed(s,u,a):
    if not enabled(s) or a.get("id") in ("basic","wait"):return False
    from .combat_resources import active_statuses
    tags=set(a.get("tags",[]));return any(tags.intersection(s["statuses"].get(x["id"],{}).get("suppress_tags",[])) for x in active_statuses(s,u))


def begin_turn(s,u):
    if not enabled(s):return
    u["extended_turn"]=u.get("extended_turn",0)+1
    u["combo_counts"]={};u["combo_chain_used"]=0;u["extra_action_used"]=False;u["in_extra_action"]=False

def finish_turn(s,u,log):
    if not enabled(s):return
    for key,event in (("temporary_copy","mimic_expired"),("temporary_form","form_expired")):
        v=u.get(key)
        if not v:continue
        v["turns"]-=1
        if v["turns"]<=0:
            u.pop(key,None);log(s,event,u["id"],name=v.get("name",v.get("id")))
    u["in_extra_action"]=False

def pick_copy(s,u,t):
    if not enabled(s) or u is t or t["hp"]<=0:return None
    # Only native, explicitly copyable equipped skills. Do not copy a copy,
    # form-granted skill, passive, ultimate, or an ability the actor owns.
    allowed=[id for id in t.get("abilities",[]) if id not in u.get("abilities",[]) and copyable(s["abilities"].get(id,{}))]
    if not allowed:return None
    last=t.get("last_ability")
    return last if last in allowed else sorted(allowed)[0]

def mimic(s,u,t,e,log):
    if u["hp"]<=0:return False
    id=pick_copy(s,u,t)
    if not id:return False
    a=s["abilities"][id];duration=min(3,max(1,int(e["duration"])))
    u["temporary_copy"]={"id":id,"source":t["id"],"turns":duration+1,"name":a["name"]}
    log(s,"mimic",u["id"],t["id"],ability=id,name=a["name"],duration=duration);return True

def shapeshift(s,u,e,log):
    if not enabled(s) or u["hp"]<=0:return False
    f=next((x for x in s.get("combat_rules",{}).get("forms",[]) if x["id"]==e.get("form")),None)
    if not f:return False
    duration=min(3,max(1,int(e["duration"])))
    u["temporary_form"]={"id":f["id"],"name":f["name"],"turns":duration+1}
    log(s,"shapeshift",u["id"],u["id"],form=f["id"],name=f["name"],duration=duration);return True

def can_extra(s,u):return enabled(s) and not u.get("extra_action_used") and not u.get("in_extra_action") and u["hp"]>0

def grant_extra(s,u,name,log):
    if not can_extra(s,u):return False
    u["extra_action_used"]=True;u["in_extra_action"]=True
    log(s,"extra_action",u["id"],u["id"],name=name);return True


def matches(s,u,t,e,aid=None):
    """Pure preview of currently eligible nonrecursive combination triggers.
    At most three per natural turn, aggregate bonus <=30% per primary hit.
    """
    if not enabled(s) or e.get("op")!="damage" or u["side"]==t["side"] or t["hp"]<=0 or u["hp"]<=0 or not t.get("effects"):return []
    from .combat_resources import active_statuses
    if any(s["statuses"].get(x["id"],{}).get("invulnerability") for x in active_statuses(s,t)):return []
    rules=s.get("combat_rules",{});room=rules.get("max_combo_chain",1)-u.get("combo_chain_used",0)
    if room<=0 or not rules.get("status_combos"):return []
    present={x["id"]:x for x in active_statuses(s,t)};units={x["id"]:x for x in s["units"]};turn=u.get("extended_turn",1)
    typ=e.get("type",rules.get("basic_type","melee"));result=[];total=0.
    for r in rules.get("status_combos",[]):
        id=r["id"]
        if u.get("combo_counts",{}).get(id,0)>=r.get("max_per_turn",1) or u.get("combo_cooldowns",{}).get(id,0)>turn:continue
        if r.get("damage_types") and typ not in r["damage_types"]:continue
        if r.get("abilities") and aid not in r["abilities"]:continue
        req=r["required_statuses"]
        if any(k not in present for k in req):continue
        if r.get("require_partner"):
            partner=[units.get(present[k].get("source")) for k in req]
            if not any(x and x["id"]!=u["id"] and x["side"]==u["side"] and x["hp"]>0 and not x.get("summon") for x in partner):continue
        bonus=min(r.get("bonus_damage",0),max(0,COMBO_DAMAGE_CAP-total))
        if not bonus and not r.get("effects"):continue
        result.append((r,bonus));total+=bonus
        # Match the consumed markers as if prior selected rules already
        # removed them. No two combos can spend one marker on the same hit.
        for key in r.get("consume_statuses",[]):present.pop(key,None)
        if len(result)>=room:break
    return result

def multiplier(s,u,t,e,aid=None):return 1+sum(bonus for _,bonus in matches(s,u,t,e,aid))


def apply_combos(s,u,t,matched,damage_raw,heal_raw,apply_status,estimate,val,pressure,log,metrics):
    """Consume and resolve only previously matched primary-hit triggers. No
    nested calls to action() or combination matching for secondary damage.
    """
    if not matched:return
    for rule,bonus in matched:
        id=rule["id"];u["combo_chain_used"]=u.get("combo_chain_used",0)+1
        counts=u.setdefault("combo_counts",{});counts[id]=counts.get(id,0)+1
        if rule.get("cooldown",0):u.setdefault("combo_cooldowns",{})[id]=u.get("extended_turn",1)+rule["cooldown"]+1
        consumed=[k for k in rule.get("consume_statuses",[]) if any(x["id"]==k for x in t.get("effects",[]))]
        if consumed:t["effects"]=[x for x in t["effects"] if x["id"] not in consumed]
        log(s,"combo",u["id"],t["id"],combo=id,name=rule["name"],bonus=round(bonus,4),consumed=consumed)
        for e in rule.get("effects",[]):
            if u["hp"]<=0:break
            to=u if e.get("to")=="self" else t
            if to["hp"]<=0:continue
            op=e["op"]
            if op=="damage":
                amount=estimate(s,u,to,e,1,include_extended=False)
                damage_raw(s,u,to,amount,e["type"])
            elif op=="status":apply_status(s,u,to,e)
            elif op=="drain_ap":
                before=to["ap"];to["ap"]=max(0,before-int(e["power"]))
                if before!=to["ap"]:log(s,"ap",u["id"],to["id"],amount=before-to["ap"],delta=to["ap"]-before)
            elif op=="heal":heal_raw(s,u,u,u["max_hp"]*e["power"])
            elif op=="shield":
                metrics.sync_shield(u);before=u["shield"]
                n=round(u["max_hp"]*e["power"]*(1+u["stats"].get("shield_power",0))*pressure(s)[1]);u["shield"]=min(u["max_hp"],u["shield"]+max(0,n))
                metrics.sync_shield(u,u);log(s,"shield",u["id"],u["id"],amount=max(0,u["shield"]-before))


def combo_ai(s,u,t,e,aid,scale):
    """Expected bounded extra utility beyond primary damage multiplier."""
    damage=control=heal=protect=0.
    for rule,_ in matches(s,u,t,e,aid):
        for x in rule.get("effects",[]):
            op=x["op"]
            if op=="damage":damage+=min(t["hp"]+t["shield"],scale*x["power"]*.65)
            elif op=="status":
                recipient=u if x.get("to")=="self" else t
                if not any(old["id"]==x["status"] for old in recipient.get("effects",[])):control+=scale*.12*x.get("chance",1)
            elif op=="drain_ap":control+=scale*.08*min(t["ap"],x["power"])
            elif op=="heal":heal+=min(u["max_hp"]-u["hp"],u["max_hp"]*x["power"])
            elif op=="shield":protect+=min(u["max_hp"]-u["shield"],u["max_hp"]*x["power"])*.5
    return damage,control,heal,protect

def mechanic_ai(s,u,t,e,scale):
    op=e["op"]
    if op=="extra_action" and can_extra(s,u):return scale*.45
    if op=="mimic":
        id=pick_copy(s,u,t)
        if id:
            active=u.get("temporary_copy") or {}
            return scale*(.06 if active.get("id")==id and active.get("turns",0)>1 else .28)
    if op=="shapeshift":
        f=next((x for x in s.get("combat_rules",{}).get("forms",[]) if x["id"]==e.get("form")),None)
        if f:
            active=form(s,u)
            return scale*(.04 if active and active["id"]==f["id"] else min(.40,.16+sum(max(0,v) for v in f.get("mods",{}).values())*.35+.025*len(f.get("abilities",[]))))
    return 0.
