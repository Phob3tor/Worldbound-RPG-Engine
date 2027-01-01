"""Pure, bounded rules for generated RPG equipment. No model output affects stats."""
from collections import Counter
import math
import random
from threading import RLock
from .content import read,module_value

# One Uvicorn worker; generation and inventory code share this lock for JSON mutations.
gear_lock = RLock()
# Module-defined slot IDs are shared by inventory, presets, shop and portraits.
SLOTS = module_value("gear_rules","slots")
RARITIES = module_value("gear_rules","rarities")
SETS = module_value("gear_rules","sets")
BASES = module_value("gear_rules","bases")
AFFIXES = module_value("gear_rules","affixes")
BOUNDS = module_value("gear_rules","bounds")
STAT_CAPS = module_value("gear_rules","stat_caps")
PREFIX = module_value("gear_rules","prefix")

def slot_catalog(rules=None):
    rules=read("gear_rules") if rules is None else rules;names=rules.get("slot_labels",{})
    metadata=rules.get("slot_metadata",{})
    return [{"id":id_,"name":names.get(id_,id_.replace("_"," ").title()),
             "type":metadata.get(id_,{}).get("type",id_),"optional":metadata.get(id_,{}).get("optional",True),
             "requirements":rules.get("slot_requirements",{}).get(id_,{}),
             "excludes":rules.get("slot_exclusions",{}).get(id_,[])} for id_ in rules["slots"]]

def category_definitions(rules=None):
    rules=read("gear_rules") if rules is None else rules
    if rules.get("categories"):return rules["categories"]
    # Preserve pre-1.1 modules, where a slot also served as its item category.
    labels=rules.get("slot_labels",{})
    return {slot:{"id":slot,"name":labels.get(slot,slot.replace("_"," ").title()),
                  "description":"","icon":"package","slots":[slot]} for slot in rules["slots"]}

def category_catalog(rules=None):return list(category_definitions(rules).values())

def native_slot(item):
    return item.get("native_slot") or item.get("slot")

def equipped_anchor(item):
    return item.get("equipped_slot") or item.get("slot")

def _base_definition(item,rules):
    slot=native_slot(item);base_id=item.get("base_id")
    if item.get("generated") is True and base_id:
        return next((x for x in rules["bases"].get(slot,[]) if f"{slot}:{x['id']}"==base_id),{})
    if not item.get("generated"):
        return next((x for x in read("equipment",[]) if x.get("id")==item.get("id")),{})
    return {}

def _category(item,rules,base=None):
    base=_base_definition(item,rules) if base is None else base
    key=base.get("category") or native_slot(item)
    return category_definitions(rules).get(key,{"id":native_slot(item),"slots":[native_slot(item)]})

def allowed_slots(item,rules=None):
    rules=read("gear_rules") if rules is None else rules
    base=_base_definition(item,rules);category=_category(item,rules,base)
    slots=base.get("slots",category.get("slots",[native_slot(item)]))
    return [k for k in rules["slots"] if k in slots]

def occupied_slots(item,anchor=None,rules=None):
    rules=read("gear_rules") if rules is None else rules
    anchor=equipped_anchor(item) if anchor is None else anchor
    if anchor not in allowed_slots(item,rules):raise ValueError("Invalid equipment anchor")
    base=_base_definition(item,rules);category=_category(item,rules,base)
    # Anchor-specific extra slots represent two-handed equipment. An item exists
    # only at its anchor, so a two-handed item is counted once for stats and sets.
    occupies=base.get("occupies",category.get("occupies",{})).get(anchor,[])
    result={anchor,*occupies}
    # Exclusions can be declared one-way or symmetric; they never duplicate items.
    exclusions=rules.get("slot_exclusions",{})
    result.update(exclusions.get(anchor,[]))
    result.update(k for k,v in exclusions.items() if anchor in v)
    return [k for k in rules["slots"] if k in result]

def layout_view(item,anchor=None,rules=None):
    rules=read("gear_rules") if rules is None else rules
    category=_category(item,rules)
    slot=equipped_anchor(item) if anchor is None else anchor
    legal=allowed_slots(item,rules)
    return {"category":category["id"],"category_name":category.get("name",category["id"]),
            "allowed_slots":legal,"occupied_slots":occupied_slots(item,slot,rules) if slot in legal else [],
            "occupancy_by_slot":{k:occupied_slots(item,k,rules) for k in legal},"passive_effects":item_passives(item,rules)}

def loadout_occupancy(equipment,rules=None):
    rules=read("gear_rules") if rules is None else rules
    out={}
    for anchor,item in equipment.items():
        if isinstance(item,dict) and anchor in allowed_slots(item,rules):
            for slot in occupied_slots(item,anchor,rules):out.setdefault(slot,anchor)
    return out

def valid_loadout(equipment,rules=None):
    if not isinstance(equipment,dict):return False
    rules=read("gear_rules") if rules is None else rules
    used=set();unique=set()
    for anchor,item in equipment.items():
        if not isinstance(item,dict) or anchor not in allowed_slots(item,rules):return False
        space=set(occupied_slots(item,anchor,rules))
        if used&space:return False
        used.update(space)
        if item.get("generated"):
            if not item.get("id") or item["id"] in unique:return False
            unique.add(item["id"])
    return True

def conflicting_anchors(equipment,item,anchor,rules=None):
    rules=read("gear_rules") if rules is None else rules
    space=set(occupied_slots(item,anchor,rules))
    return [k for k,x in equipment.items() if isinstance(x,dict) and k in allowed_slots(x,rules)
            and space.intersection(occupied_slots(x,k,rules))]

def eligible_equipment(state):
    if not state.get("equipment"):return {}
    rules=read("gear_rules");out={};used=set();ids=set()
    for anchor,item in state.get("equipment",{}).items():
        if not isinstance(item,dict) or anchor not in allowed_slots(item,rules):continue
        if state.get("rank",0)<item.get("rank",1) or state.get("level",0)<item.get("required_level",1):continue
        if not compatible_gear(item,state,slot=anchor,rules=rules):
            from .compatibility import legacy_ids
            if item.get("id") not in legacy_ids(state,"equipment") or not compatible_gear(item,state,slot=anchor,rules=rules,skip_compatibility=True):continue
        space=set(occupied_slots(item,anchor,rules))
        if used&space or (item.get("generated") and (not item.get("id") or item["id"] in ids)):continue
        used.update(space);out[anchor]=item
        if item.get("generated"):ids.add(item["id"])
    return out

def resolve_anchor(item,state,requested=None,rules=None):
    rules=read("gear_rules") if rules is None else rules
    legal=[slot for slot in allowed_slots(item,rules) if compatible_gear(item,state,slot,rules)]
    if requested is not None:
        if requested not in legal:raise ValueError("Slot/category or equipment requirements")
        return requested
    current=equipped_anchor(item)
    if current in legal and state.get("equipment",{}).get(current,{}).get("id")==item.get("id"):return current
    for slot in legal:
        if not conflicting_anchors(state.get("equipment",{}),item,slot,rules):return slot
    preferred=native_slot(item)
    if preferred in legal:return preferred
    if legal:return legal[0]
    raise ValueError("No compatible equipment slot")

MAX_UPGRADE=5
MAX_REROLLS=5
MATERIAL_CAP=1000000
_LEGACY_MATERIALS=("components","alloy","cores")
def material_definitions(rules=None):
    rules=read("gear_rules") if rules is None else rules
    return rules.get("material_definitions") or [{"id":k,"name":k.title()} for k in _LEGACY_MATERIALS]
class _MaterialKeys:
    def __iter__(self):return iter([x["id"] for x in material_definitions()])
    def __len__(self):return len(material_definitions())
    def __contains__(self,k):return k in [x["id"] for x in material_definitions()]
    def __getitem__(self,k):return list(self)[k]
MATERIAL_KEYS=_MaterialKeys()
def workshop_materials(action,legacy):
    rules=read("gear_rules");ids=[x["id"] for x in material_definitions(rules)]
    roles=rules.get("workshop_materials") or dict(zip(_LEGACY_MATERIALS,[ids[min(i,len(ids)-1)] for i in range(3)]))
    out=dict.fromkeys(ids,0)
    for k,n in legacy.items():out[roles[k]]+=n
    for k,n in rules.get("workshop_extra",{}).get(action,{}).items():out[k]+=n
    return out
INTEGER_STATS=("hp","attack","defense","initiative")

REQUIREMENT_FIELDS=("classes","factions","species","subtypes","origins","anatomies","sizes","movements","habitats","taxa")

def _requirements(definition,conditional=True):
    """The module supplies allow-lists; no generated text decides eligibility."""
    result={}
    if not definition:return result
    for field in REQUIREMENT_FIELDS:
        if definition.get(field):result[field]=set(definition[field])
    if conditional:
        for field,values in definition.get("requirements",{}).items():
            if (field in REQUIREMENT_FIELDS or field.startswith("group:")) and values:
                result[field]=result[field]&set(values) if field in result else set(values)
    return result

def gear_requirements(item,rules=None,slot=None):
    rules=read("gear_rules") if rules is None else rules;slot=equipped_anchor(item) if slot is None else slot
    constraints=[]
    base=_base_definition(item,rules);category=_category(item,rules,base)
    spaces=occupied_slots(item,slot,rules) if slot in allowed_slots(item,rules) else [slot]
    for anchor in spaces:
        if anchor in rules.get("slot_factions",{}):constraints.append({"factions":set(rules["slot_factions"][anchor])})
        constraints.append(_requirements({"requirements":rules.get("slot_requirements",{}).get(anchor,{})}))
    constraints.append(_requirements(category))
    constraints.append(_requirements({"requirements":category.get("slot_requirements",{}).get(slot,{})}))
    if item.get("generated") is True:
        if base:
            chance=base.get("binding_chance",1)
            seed=item.get("seed",0);seed=seed if type(seed) is int else 0
            bound=random.Random(seed ^ 0xB17D06).random()<chance
            constraints.append(_requirements(base,conditional=bound))
        theme=rules["sets"].get(item.get("set_id"))
        constraints.append(_requirements(theme))
    else:constraints.append(_requirements(base))
    merged={}
    for constraint in constraints:
        for field,values in constraint.items():merged[field]=merged[field]&values if field in merged else values
    return {k:sorted(v) for k,v in merged.items()}

def gear_restrictions(item,rules=None):
    return gear_requirements(item,rules).get("factions")

def requirement_view(item,rules=None,slot=None):
    rules=read("gear_rules") if rules is None else rules
    requirements=gear_requirements(item,rules,slot)
    legal=allowed_slots(item,rules)
    return {"requirements":requirements,"allowed_factions":requirements.get("factions"),"allowed_classes":requirements.get("classes"),
            "requirements_by_slot":{k:gear_requirements(item,rules,k) for k in legal}}

def compatible_gear(item,state,slot=None,rules=None,skip_compatibility=False):
    from .faction_rules import faction_for
    rules=read("gear_rules") if rules is None else rules
    if slot is None:
        # Legacy callers asking generally about compatibility may use any anchor.
        return any(compatible_gear(item,state,k,rules,skip_compatibility) for k in allowed_slots(item,rules))
    if slot not in allowed_slots(item,rules):return False
    from .anatomy import gear_slot_allowed,gear_requirement_matches,SELECTORS,config as anatomy_config
    if anatomy_config():
        base_for_slots=_base_definition(item,rules);category_for_slots=_category(item,rules,base_for_slots)
        physical_slots=[slot,*base_for_slots.get("occupies",category_for_slots.get("occupies",{})).get(slot,[])]
        if not gear_slot_allowed(state,physical_slots):return False
    for field,allowed in gear_requirements(item,rules,slot).items():
        if field in SELECTORS:
            if not gear_requirement_matches(state,field,allowed):return False
            continue
        if field.startswith("group:"):
            from .groupings import groups_for
            value=groups_for(state).get(field[6:])
        else:value=faction_for(state) if field=="factions" else state.get({"classes":"archetype","species":"species","subtypes":"subtype","origins":"origin"}[field])
        if value not in allowed:return False
    if not skip_compatibility:
        from .compatibility import allowed as compatible
        base=_base_definition(item,rules);category=_category(item,rules,base)
        ids=[x for x in (item.get("id"),native_slot(item),item.get("base_id"),base.get("id"),category.get("id")) if x]
        if not compatible(state,"equipment",ids):return False
    return True

def item_passives(item,rules=None,state=None):
    rules=read("gear_rules") if rules is None else rules
    base=_base_definition(item,rules);category=_category(item,rules,base)
    from .augmentation_rules import passive_effects as augment_passives
    return [*category.get("passive_effects",[]),*base.get("passive_effects",[]),*(augment_passives(item,state) if item.get("sockets") or item.get("enchantments") else [])]

def equipment_passives(state):
    """Server-only passives from eligible canonical items and reached set sizes.
    Multiple hand occupancy does not duplicate an item. Every independent
    effect sum is capped so a module with many slots cannot stack unbounded buffs."""
    if not state.get("equipment"):return []
    rules=read("gear_rules");eligible=eligible_equipment(state)
    effects=[e for item in eligible.values() for e in item_passives(item,rules,state)]
    counts=Counter(x.get("set_id") for x in eligible.values() if x.get("generated") and x.get("set_id"))
    for sid,count in counts.items():
        for threshold,rows in rules["sets"].get(sid,{}).get("passive_effects",{}).items():
            if count>=int(threshold):effects.extend(rows)
    out={}
    for e in effects:
        op=e["op"];key=(op,e.get("stat"),e.get("type"))
        cap={"opening_shield":.12,"round_heal":.03,"counter":.10,"passive_reflect":.08}.get(op,.08)
        if key not in out:out[key]={k:v for k,v in e.items() if k in ("op","stat","type")};out[key]["power"]=0
        out[key]["power"]=min(cap,out[key]["power"]+float(e["power"]))
    return list(out.values())

def effective_bonuses(item,state=None):
    """Affixes remain immutable workshop data. Socket/enchant bonuses are
    recomputed from module definitions and never stored as trusted totals."""
    from .augmentation_rules import aggregate_bonuses
    out=dict(item.get("bonuses",{}))
    for k,v in aggregate_bonuses(item,state).items():out[k]=out.get(k,0)+v
    return out

def equipment_resistances(state):
    from .augmentation_rules import resistance_effects
    if not state.get("equipment"):return {}
    out=Counter()
    for item in eligible_equipment(state).values():out.update(resistance_effects(item,state))
    return {k:min(.12,v) for k,v in out.items()}

def max_rank(rules=None):
    rules=read("gear_rules") if rules is None else rules
    return len(rules["rarities"])

def character_rank_cap():return len(read("rarity"))

def max_level():return max(x["max_level"] for x in read("rarity"))

def affix_count(rarity,rules=None):
    n=max_rank(rules)
    return 2 if rarity<=math.ceil(n/3) else 3 if rarity<=math.ceil(n*2/3) else 4

def affix_pools(item,rules):
    return _category(item,rules).get("affixes",rules["affixes"][native_slot(item)])

def item_affix_scale(item,rules):return _base_definition(item,rules).get("affix_scale",_category(item,rules).get("affix_scale",1))


def _affix_scale(rarity,level,primary):
    return (.65 + rarity*.26) * (1 + (level-1)/115) * (1 if primary else .7)

def _affix_value(stat,value,rules=None):
    rules=read("gear_rules") if rules is None else rules
    v=min(rules["stat_caps"][stat],value)
    return max(1,round(v)) if stat in INTEGER_STATS else round(v,3)

def affix_range(stat,rarity,level,primary,rules=None,multiplier=1):
    rules=read("gear_rules") if rules is None else rules
    scale=_affix_scale(rarity,level,primary)*multiplier
    return tuple(_affix_value(stat,n*scale,rules) for n in rules["bounds"][stat])

def affix_roll(rng,stat,rarity,level,primary,rules=None,multiplier=1):
    rules=read("gear_rules") if rules is None else rules
    return _affix_value(stat,rng.uniform(*rules["bounds"][stat])*_affix_scale(rarity,level,primary)*multiplier,rules)

def enhanced_value(stat,value,upgrade):
    # All affixes gain 10% of their unenhanced value per enhancement. Preserve
    # fractions for small flat stats rather than charging for a rounded non-change.
    return round(value*(1+upgrade*.1),2 if stat in INTEGER_STATS else 4) if upgrade else value

def enhanced_bonuses(base,upgrade):
    return {k:enhanced_value(k,v,upgrade) for k,v in base.items()}

def workshop_fields(item):
    """Lazy defaults for v1.2 saves; never mutate on reads."""
    base=dict(item.get("base_bonuses",item["bonuses"]))
    upgrade=int(item.get("upgrade_level",0));rerolls=int(item.get("reroll_count",0))
    return {"base_bonuses":base,"upgrade_level":upgrade,"reroll_count":rerolls,"workshop_revision":upgrade+rerolls}

def empty_materials():
    return dict.fromkeys(MATERIAL_KEYS,0)

def validate_materials(value):
    if not isinstance(value,dict) or not set(value)<=set(MATERIAL_KEYS) or any(type(v) is not int or not 0<=v<=MATERIAL_CAP for v in value.values()):
        raise ValueError("Invalid workshop materials")
    return {k:int(value.get(k,0)) for k in MATERIAL_KEYS}

def salvage_yield(item):
    from .augmentation_rules import config as crafting_config,salvage_adjustment
    r,l=item["rarity"],item["level"]
    base={"training":max(1,r*2+l//10),"promotion":0,"materials":workshop_materials("salvage",{"components":1+r*2+l//15,"alloy":max(0,r-2),"cores":max(0,r-4)})}
    cfg=crafting_config();salvage=cfg.get("salvage",{})
    cat=_category(item,read("gear_rules")).get("id")
    mult=salvage.get("category_multipliers",{}).get(cat,1)*(1+item.get("upgrade_level",0)*salvage.get("upgrade_bonus",0))
    base["training"]=math.floor(base["training"]*salvage.get("training_multiplier",1)*mult)
    base["materials"]={k:math.floor(v*salvage.get("material_multiplier",1)*mult) for k,v in base["materials"].items()}
    for k,v in salvage.get("category_materials",{}).get(cat,{}).items():base["materials"][k]+=v
    # Crafted outputs return at most half the paid input per output. Never
    # create a different material by repeatedly crafting and salvaging.
    origin=item.get("craft_source")
    if origin:
        recipe=cfg.get("recipes",{}).get(origin.get("recipe"),{})
        amount=max(1,recipe.get("result",{}).get("amount",1))
        cost=recipe.get("cost",{}) if not origin.get("sandbox") else {}
        base["training"]=min(base["training"],int(cost.get("training",0)/(2*amount)))
        base["materials"]={k:min(v,int(cost.get("materials",{}).get(k,0)/(2*amount))) for k,v in base["materials"].items()}
    refund=salvage_adjustment(item) if not (origin and origin.get("sandbox")) else {"training":0,"promotion":0,"materials":{}}
    base["training"]+=refund["training"];base["promotion"]+=refund["promotion"]
    for k,v in refund["materials"].items():base["materials"][k]=base["materials"].get(k,0)+v
    # Preserve the old response shape when no promotion refund.
    if not base["promotion"]:base.pop("promotion")
    return base

def upgrade_cost(item,next_level):
    r,l=item["rarity"],item["level"]
    return {"training":4+r*2+l//10+2*next_level,"materials":workshop_materials("upgrade",{
        "components":1+r+next_level,"alloy":max(0,r-2) if next_level>=2 else 0,
        "cores":max(0,r-4) if next_level>=3 else 0})}

def reroll_cost(item,next_roll):
    r,l=item["rarity"],item["level"]
    return {"training":3+r*2+l//15+2*next_roll,"materials":workshop_materials("reroll",{
        "components":1+r+next_roll,"alloy":max(0,r-2),"cores":max(0,r-4) if next_roll>=2 else 0})}

def reroll_options(item,affix):
    w=workshop_fields(item);base=w["base_bonuses"];keys=list(base)
    if affix not in base:raise ValueError("Unknown affix")
    primary=keys[0]==affix;rules=read("gear_rules")
    pool=affix_pools(item,rules)[0 if primary else 1]
    result=[]
    for stat in pool:
        if stat!=affix and stat in base:continue
        lo,hi=affix_range(stat,item["rarity"],item["level"],primary,rules,item_affix_scale(item,rules))
        result.append({"stat":stat,"min":enhanced_value(stat,lo,w["upgrade_level"]),"max":enhanced_value(stat,hi,w["upgrade_level"])})
    if not result:raise ValueError("No compatible affixes")
    return result

def reroll_affix(item,affix,rng):
    w=workshop_fields(item);base=w["base_bonuses"];keys=list(base)
    choices=reroll_options(item,affix)
    stat=rng.choice(choices)["stat"]
    rules=read("gear_rules");value=affix_roll(rng,stat,item["rarity"],item["level"],keys[0]==affix,rules,item_affix_scale(item,rules))
    # Preserve the affix's original position (primary versus secondary).
    out={stat if k==affix else k:value if k==affix else base[k] for k in keys}
    return out,stat


# Keep the constant for older external clients; canonical gameplay uses module config.
REGULAR_SET_CHANCE=.72
def regular_set_chance():return read("gear_rules")["regular_set_chance"]

def rarity_weights(enemy_rank,difficulty,boss=False,rules=None):
    """The actual weighted roll, including unreachable rarities as zero."""
    rules=read("gear_rules") if rules is None else rules
    n=max_rank(rules);char_cap=character_rank_cap();level=max(1,min(n,1+round((max(1,min(char_cap,int(enemy_rank)))-1)*(n-1)/max(1,char_cap-1))))
    bonus = {"easy": -.3, "normal": 0, "hard": .4, "expert": .8}.get(difficulty,0)
    # A harder opponent raises both the upper rarity and weight, not a straight rarity guarantee.
    weights = [max(.02, v * (1 + max(-.4,(level-1+bonus)*.35*(i-1)))) for i,v in enumerate(rules["rarity_weights"])]
    upper = min(n,level+2+(1 if boss else 0))
    lower = max(1, min(max(1,n-1),level+1)) if boss else 1
    return {i:weights[i-1] if lower<=i<=upper else 0 for i in range(1,n+1)}

def rarity_odds(enemy_rank,difficulty,boss=False):
    """Normalized probabilities (0–1) from the very same roll weights."""
    weights=rarity_weights(enemy_rank,difficulty,boss)
    total=sum(weights.values())
    return {key:value/total for key,value in weights.items()}

def _roll_rarity(rng, enemy_rank, difficulty, boss,rules=None):
    # Filter zeroes to preserve the original seeded choices and order exactly.
    weights={k:v for k,v in rarity_weights(enemy_rank,difficulty,boss,rules).items() if v}
    return rng.choices(list(weights),weights=list(weights.values()),k=1)[0]

def roll_gear(seed, enemy_rank=1, level=1, difficulty="normal", boss_set=None, force_slot=None, force_base=None, force_rarity=None, allow_set=True,wearers=None):
    rng = random.Random(seed);rules=read("gear_rules");slots_=rules["slots"];sets=rules["sets"]
    level = max(1,min(max_level(),int(level)))
    rarity = _roll_rarity(rng,enemy_rank,difficulty,bool(boss_set),rules) if force_rarity is None else force_rarity
    if type(rarity) is not int or not 1<=rarity<=max_rank(rules):raise ValueError("Invalid generated gear rarity")
    categories=category_definitions(rules)
    from .anatomy import config as anatomy_config
    targeted=bool(wearers and anatomy_config())
    def permitted(slot,row,set_id):
        if not targeted:return True
        test={"generated":True,"slot":slot,"base_id":f"{slot}:{row['id']}","seed":int(seed),"set_id":set_id}
        return any(compatible_gear(test,st,rules=rules) for st in wearers)
    def possible(slot):
        return [row for row in rules["bases"][slot]
                if (force_base is None or force_base==f"{slot}:{row['id']}") and rarity in categories.get(row.get("category",slot),{}).get("rarities",range(1,max_rank(rules)+1))
                and (boss_set not in sets or boss_set in categories.get(row.get("category",slot),{}).get("sets",sets))
                and permitted(slot,row,boss_set if boss_set in sets else None)]
    eligible=[slot for slot in slots_ if possible(slot)]
    # For modules using category rank/set restrictions, skip slots with no
    # candidate. In legacy modules the slot/base random order is identical.
    if not eligible:raise ValueError("No equipment base for rank or set")
    slot = force_slot if force_slot in eligible else rng.choice(eligible)
    base_record=rng.choice(possible(slot));base,visual=base_record["name"],base_record["visual"]
    category=categories[base_record.get("category",slot)]
    reg=[k for k,v in sets.items() if not v.get("boss_only") and k in category.get("sets",sets) and permitted(slot,base_record,k)]
    set_id = boss_set if boss_set in sets else (rng.choice(reg) if allow_set and rng.random()<rules["regular_set_chance"] and reg else None)
    if set_id:
        theme=sets[set_id]
        name=f"{theme['name']} {base}"
        visual=f"{visual}; {theme['theme']}"
    else:
        name=f"{rules['prefix'][rarity-1]} {base}"
    primary, secondary=category.get("affixes",rules["affixes"][slot])
    stat = rng.choice(primary)
    amount=affix_count(rarity,rules)
    keys = [stat,*rng.sample([key for key in secondary if key!=stat],amount-1)]
    bonuses={k:affix_roll(rng,k,rarity,level,i==0,rules,base_record.get("affix_scale",category.get("affix_scale",1))) for i,k in enumerate(keys)}
    item={
        "generated": True, "seed": int(seed), "name": name, "visual": visual, "slot": slot, "base_id":f"{slot}:{base_record['id']}",
        "rarity": rarity,"rank":max(1,min(character_rank_cap(),round((rarity-1)*character_rank_cap()/max_rank(rules)))), "level": level,"required_level": max(1,level-4),
        "set_id": set_id,"set_name": sets[set_id]["name"] if set_id else None,"bonuses": bonuses,"base_bonuses":dict(bonuses),"upgrade_level":0,"reroll_count":0,"workshop_revision":0,"image":None,
        "description": f"{name}, a {rules['rarities'][rarity-1].lower()} fictional RPG {rules.get('slot_labels',{}).get(slot,slot).lower()} piece. Item illustration and lore pending.",
        "equipped_to":None,"generation":{"status":"queued"},
    }
    return {**item,**layout_view(item,rules=rules),**requirement_view(item,rules)}

def equip_enemy(state,seed=None):
    """Optional bounded enemy gear. No inventory ownership, external model or
    account rows; the battle receives ordinary canonical equipment snapshots."""
    rules=read("gear_rules");cfg=rules.get("enemy_equipment")
    if not cfg or state.get("rank",0)<cfg.get("min_rank",1) or state.get("level",0)<cfg.get("min_level",1):return state
    rng=random.Random((state.get("seed",0) if seed is None else seed)^0xE91A)
    eq=state.setdefault("equipment",{})
    limit=min(cfg.get("max_items",4),cfg.get("base_items",1)+max(0,state["level"]-cfg.get("min_level",1))//max(1,cfg.get("levels_per_item",35)))
    from .anatomy import gear_slot_allowed
    candidates=[slot for slot in rules["slots"] if gear_slot_allowed(state,[slot])];rng.shuffle(candidates)
    for native in candidates:
        if len(eq)>=limit:break
        for i in range(8):
            seed_=rng.randrange(2**31)
            try:item=roll_gear(seed_,state["rank"],state["level"],"normal",force_slot=native,wearers=[state])
            except ValueError:continue
            if item["rank"]>state["rank"] or item["required_level"]>state["level"]:continue
            anchors=[k for k in allowed_slots(item,rules) if compatible_gear(item,state,k,rules) and not conflicting_anchors(eq,item,k,rules)]
            if not anchors:continue
            anchor=native if native in anchors else anchors[0]
            item["id"]=f"enemy-gear-{seed_:x}-{anchor}"
            eq[anchor]=equipment_snapshot(item,anchor);break
    return state


def equipment_snapshot(item,slot=None):
    """Character JSON receives one canonical snapshot at the selected anchor."""
    slot=equipped_anchor(item) if slot is None else slot
    common={**{k:item[k] for k in ("id","generated","name","rank","rarity","level","required_level","set_id","bonuses")},
            "slot":slot,"upgrade_level":item.get("upgrade_level",0),"workshop_revision":workshop_fields(item)["workshop_revision"],
            **({"base_id":item["base_id"],"seed":item.get("seed",0)} if item.get("base_id") else {})}
    if native_slot(item)!=slot:common["native_slot"]=native_slot(item)
    for k in ("sockets","enchantments","augment_revision"):
        if k in item:common[k]=item[k].copy() if isinstance(item[k],dict) else item[k]
    from .frontier_systems import curse_view
    curse=curse_view(item)
    return {**common,**layout_view(item,slot),**requirement_view(item,slot=slot),**({"curse":curse} if curse else {})}

def legacy_snapshot(item,slot=None):
    slot=native_slot(item) if slot is None else slot
    return {**item,"slot":slot,**({"native_slot":native_slot(item)} if native_slot(item)!=slot else {}),
            **layout_view(item,slot),**requirement_view(item,slot=slot)}

def active_set_bonuses(equipment):
    if not equipment:return []
    sets=read("gear_rules")["sets"]
    counts=Counter(x.get("set_id") for x in equipment.values() if isinstance(x,dict) and x.get("generated") is True and x.get("set_id") in sets)
    result=[]
    for sid,count in counts.items():
        data=sets[sid]
        for threshold,bonuses in data["bonuses"].items():
            if count>=int(threshold):result.append({"id":sid,"name":data["name"],"pieces":int(threshold),"bonuses":bonuses})
    return result

def item_power(item):
    b=effective_bonuses(item)
    # Comparison for sorting only: value in same units as character power.
    return round(b.get("hp",0)/8+b.get("attack",0)*2+b.get("defense",0)*1.5+b.get("initiative",0)+100*b.get("crit",0)+70*sum(b.get(k,0) for k in ("accuracy","evasion","status_accuracy","status_resistance","resistance")),2)

def validate_gear(data, id_):
    """Validate/sanitize portable Entry records. Never trust externally supplied numeric bonuses."""
    if not isinstance(data,dict) or data.get("id")!=id_ or data.get("generated") is not True:raise ValueError("Invalid generated gear")
    for key,limit in (("name",200),("visual",480),("description",1600)):
        if not isinstance(data.get(key),str) or not 1<=len(data[key])<=limit:raise ValueError("Invalid gear text")
    rules=read("gear_rules");caps=rules["stat_caps"]
    if data.get("native_slot") not in (None,data.get("slot")):raise ValueError("Invalid native gear slot")
    if data.get("slot") not in rules["slots"] or type(data.get("rarity")) is not int or not 1<=data["rarity"]<=max_rank(rules):raise ValueError("Invalid gear rarity/slot")
    for key,cap in (("rank",character_rank_cap()),("level",max_level()),("required_level",max_level())):
        if type(data.get(key)) is not int or not 1<=data[key]<=cap:raise ValueError("Invalid gear level/rank")
    if data.get("set_id") is not None and data["set_id"] not in rules["sets"]:raise ValueError("Invalid gear set")
    if data.get("base_id") is not None and data["base_id"] not in {f"{data['slot']}:{x['id']}" for x in rules["bases"][data["slot"]]}:raise ValueError("Invalid gear base ID")
    if type(data.get("seed")) is not int or not 0<=data["seed"]<2**31:raise ValueError("Invalid gear seed")
    category=_category(data,rules)
    if data["rarity"] not in category.get("rarities",range(1,max_rank(rules)+1)) or (data.get("set_id") and data["set_id"] not in category.get("sets",rules["sets"])):raise ValueError("Invalid gear category/rarity/set")
    supplied=data.get("requirements")
    if supplied is not None and (not isinstance(supplied,dict) or any((k not in REQUIREMENT_FIELDS and not k.startswith("group:")) or not isinstance(v,list) or any(not isinstance(x,str) for x in v) for k,v in supplied.items())):
        raise ValueError("Invalid gear requirements")
    b=data.get("bonuses")
    wkeys={"base_bonuses","upgrade_level","reroll_count","workshop_revision"}
    workshop=bool(wkeys.intersection(data))
    if workshop and not wkeys<=set(data):raise ValueError("Incomplete workshop fields")
    if not isinstance(b,dict) or not 1<=len(b)<=4 or any(k not in caps or type(v) not in (int,float) or not math.isfinite(v) or not 0<v<=caps[k]*(1.5 if workshop else 1) for k,v in b.items()):raise ValueError("Invalid gear bonuses")
    if workshop:
        u,r,rev=data["upgrade_level"],data["reroll_count"],data["workshop_revision"]
        if type(u) is not int or type(r) is not int or type(rev) is not int or not 0<=u<=MAX_UPGRADE or not 0<=r<=MAX_REROLLS or rev!=u+r:raise ValueError("Invalid workshop levels")
        base=data["base_bonuses"];rarity=data["rarity"];level=data["level"];slot=data["slot"]
        expected_count=affix_count(rarity,rules)
        if not isinstance(base,dict) or len(base)!=expected_count or list(base)!=list(b):raise ValueError("Invalid workshop affixes")
        for i,(stat,value) in enumerate(base.items()):
            if stat not in affix_pools(data,rules)[0 if i==0 else 1] or type(value) not in (int,float) or not math.isfinite(value):raise ValueError("Invalid workshop affix")
            lo,hi=affix_range(stat,rarity,level,i==0,rules,item_affix_scale(data,rules))
            if not lo<=value<=hi:raise ValueError("Workshop affix outside roll range")
            if stat in INTEGER_STATS and value!=round(value):raise ValueError("Invalid flat base affix")
            if stat not in INTEGER_STATS and value!=round(value,3):raise ValueError("Invalid fractional base affix")
        if enhanced_bonuses(base,u)!=b:raise ValueError("Invalid enhanced bonuses")
    for flag in ("favorite","locked"):
        if flag in data and type(data[flag]) is not bool:raise ValueError("Invalid gear protection flag")
    if data.get("equipped_slot") is not None:
        if not data.get("equipped_to") or data["equipped_slot"] not in allowed_slots(data,rules):raise ValueError("Invalid equipped anchor")
    for field in ("image","equipped_to"):
        v=data.get(field)
        if v is not None and (not isinstance(v,str) or not 1<=len(v)<=100):raise ValueError("Invalid gear link")
    from .augmentation_rules import validate_augments
    validate_augments(data)
    if "craft_source" in data:
        origin=data["craft_source"]
        if not isinstance(origin,dict) or set(origin)!={"recipe","sandbox"} or type(origin["sandbox"]) is not bool or not isinstance(origin["recipe"],str):raise ValueError("Invalid crafted gear lineage")
    return data
