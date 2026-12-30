"""Bounded declarative attributes, derived combat stats and recruitment demographics.

The battle protocol requires the core combat keys, but formulae and additional
display/gear stats are data. No executable expressions are evaluated.
"""
import math
LEGACY_ATTRS=("strength","vitality","agility","dexterity","intelligence","perception","charisma","endurance","willpower")
CORE_STATS={"hp","attack","defense","initiative","accuracy","evasion","crit","crit_damage","status_accuracy","status_resistance","resistance"}
DEFAULT_GENDER={"female":49,"male":49,"nonbinary":2}
def attribute_ids(data=None):
    if data is None:
        from .content import read
        cfg=read("character_rules",{})
    else:cfg=data.get("character_rules",{})
    return tuple(x["id"] for x in cfg.get("attributes",[])) or LEGACY_ATTRS

def validate(data):
    from .module_registry import require,number,ID
    cfg=data.get("character_rules",{});require(isinstance(cfg,dict),"Invalid character rules")
    attrs=cfg.get("attributes",[])
    if attrs:
        require(isinstance(attrs,list) and 1<=len(attrs)<=40,"Invalid attribute count")
        ids=attribute_ids(data);require(len(set(ids))==len(ids) and all(ID.fullmatch(x) for x in ids),"Invalid attribute IDs")
        require(all(isinstance(x.get("name"),str) and x["name"] for x in attrs),"Missing attribute names")
    form=cfg.get("stats")
    if form is not None:
        require(isinstance(form,dict) and CORE_STATS<=set(form) and len(form)<=40,"Derived formula core stats missing")
        for k,r in form.items():
            require(ID.fullmatch(k) and isinstance(r,dict),"Invalid stat formula")
            for field in ("base","level","rank","min","max"):number(r.get(field,0),-100000,100000,"stat "+field)
            if "min" in r and "max" in r:require(r["min"]<=r["max"],"Invalid stat clamp")
            for attr,coef in r.get("terms",{}).items():require(attr in attribute_ids(data),"Unknown formula attribute");number(coef,-100,100,"stat coefficient")
            for x in r.get("max_terms",[]):
                require(isinstance(x.get("attributes"),list) and x["attributes"] and set(x["attributes"])<=set(attribute_ids(data)),"Unknown max formula attribute")
                number(x.get("coefficient"),-100,100,"stat coefficient")
            require(type(r.get("decimals",3)) is int and 0<=r.get("decimals",3)<=6,"Invalid stat rounding")
    elif not set(LEGACY_ATTRS)<=set(attribute_ids(data)):require(False,"Custom attribute IDs require explicit core formulas")
    gender=cfg.get("gender_weights",DEFAULT_GENDER)
    require(isinstance(gender,dict) and 1<=len(gender)<=12 and all(isinstance(k,str) and k for k in gender),"Invalid gender distribution")
    for v in gender.values():number(v,0,1000,"gender weight")
    require(sum(gender.values())>0,"No positive gender weights")
    for key in ("active_slots","passive_slots"):
        if key in cfg:
            rows=cfg[key];require(isinstance(rows,list) and 1<=len(rows)<=20,"Invalid slot thresholds")
            for row in rows:
                number(row.get("rank",1),1,len(data["rarity"]),"slot rank");number(row.get("level",1),1,max(x["max_level"] for x in data["rarity"]),"slot level");number(row["slots"],1,10,"slot count")

def derive(p,level,rank,cfg):
    if not cfg.get("stats"):return None
    s={}
    for k,r in cfg["stats"].items():
        v=r.get("base",0)+r.get("level",0)*level+r.get("rank",0)*rank
        v+=sum(p[a]*c for a,c in r.get("terms",{}).items())
        v+=sum(max(p[a] for a in x["attributes"])*x["coefficient"] for x in r.get("max_terms",[]))
        v=max(r.get("min",-1e6),min(r.get("max",1e6),v));s[k]=round(v,r.get("decimals",3))
    return s
