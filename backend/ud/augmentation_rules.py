"""Pure module-defined item augments. Gear instance JSON is only references;
all effects and costs are resolved from the module, not from client text."""
from collections import Counter
import math
from .content import read

def config():
    cfg=read("crafting",{})
    return cfg if cfg.get("enabled",False) else {}

def socket_types():return config().get("socket_types",{})
def components():return config().get("components",{})
def enchantments():return config().get("enchantments",{})

def _item_matches(item,definition):
    from .gear_rules import native_slot,category_definitions,_category
    rules=read("gear_rules")
    cat=_category(item,rules).get("id")
    if definition.get("categories") and cat not in definition["categories"]:return False
    if definition.get("slots") and native_slot(item) not in definition["slots"]:return False
    if definition.get("sets") and item.get("set_id") not in definition["sets"]:return False
    rank=item.get("rarity",item.get("rank",1))
    return definition.get("min_rarity",1)<=rank<=definition.get("max_rarity",100)

def socket_layout(item,cfg=None):
    if not item.get("generated"):return []
    cfg=config() if cfg is None else cfg
    for rule in reversed(cfg.get("socket_rules",[])):
        if _item_matches(item,rule):return list(rule["types"])
    return []

def component_matches(item,index,id_,cfg=None):
    cfg=config() if cfg is None else cfg
    layout=socket_layout(item,cfg);d=cfg.get("components",{}).get(id_)
    return bool(d and type(index) is int and 0<=index<len(layout) and d["type"]==layout[index] and _item_matches(item,d))

def enchant_matches(item,id_,cfg=None):
    cfg=config() if cfg is None else cfg
    d=cfg.get("enchantments",{}).get(id_)
    return bool(item.get("generated") and d and _item_matches(item,d))

def wearer_matches(definition,state):
    if state is None:return True
    from .faction_rules import faction_for
    from .anatomy import gear_requirement_matches,SELECTORS
    for k,values in definition.get("requirements",{}).items():
        if k in SELECTORS:
            if not gear_requirement_matches(state,k,values):return False
            continue
        if k.startswith("group:"):
            from .groupings import groups_for
            actual=groups_for(state).get(k[6:])
        elif k=="factions":actual=faction_for(state)
        else:actual=state.get({"classes":"archetype","species":"species","subtypes":"subtype","origins":"origin"}.get(k,k))
        if actual not in values:return False
    return True

def active_definitions(item,state=None,cfg=None):
    cfg=config() if cfg is None else cfg
    for idx,id_ in (item.get("sockets",{}) if isinstance(item.get("sockets",{}),dict) else {}).items():
        try:i=int(idx)
        except (ValueError,TypeError):continue
        d=cfg.get("components",{}).get(id_)
        if d and component_matches(item,i,id_,cfg) and wearer_matches(d,state):yield d,1
    for id_,level in (item.get("enchantments",{}) if isinstance(item.get("enchantments",{}),dict) else {}).items():
        d=cfg.get("enchantments",{}).get(id_)
        if d and enchant_matches(item,id_,cfg) and wearer_matches(d,state) and type(level) is int and 1<=level<=d["max_level"]:yield d,level

def aggregate_bonuses(item,state=None):
    if not item.get("sockets") and not item.get("enchantments"):return {}
    cfg=config();out=Counter()
    for d,level in active_definitions(item,state,cfg):
        for k,v in d.get("bonuses",{}).items():out[k]+=v*level
    # Finite per-item budgets and hard caps remain even if many slots exist.
    caps=cfg.get("bonus_caps",{})
    def cap(k):
        if k.startswith("resource_"):return 2
        return {"hp":80,"attack":8,"defense":10,"initiative":6}.get(k,.06)
    return {k:round(min(v,caps.get(k,cap(k))),4) for k,v in out.items()}

def passive_effects(item,state=None):
    return [{**e,"power":e["power"]*level} for d,level in active_definitions(item,state) for e in d.get("passive_effects",[])]

def resistance_effects(item,state=None):
    out=Counter()
    for d,level in active_definitions(item,state):
        for k,v in d.get("resistances",{}).items():out[k]+=v*level
    return {k:min(.08,v) for k,v in out.items()}

def socket_view(item):
    cfg=config();layout=socket_layout(item,cfg)
    return [{"index":i,"type":kind,"name":cfg["socket_types"][kind]["name"],
             "component":cfg.get("components",{}).get(item.get("sockets",{}).get(str(i)))} for i,kind in enumerate(layout)]

def enchant_view(item):
    cfg=config()
    return [{**d,"level":level} for id_,level in item.get("enchantments",{}).items() if (d:=cfg.get("enchantments",{}).get(id_))]

def validate_augments(item):
    sockets=item.get("sockets",{});ench=item.get("enchantments",{});rev=item.get("augment_revision",0)
    if type(rev) is not int or not 0<=rev<=1_000_000_000:raise ValueError("Invalid augmentation revision")
    if not isinstance(sockets,dict) or not isinstance(ench,dict) or len(sockets)>8 or len(ench)>4:raise ValueError("Invalid item augments")
    cfg=config()
    if not cfg:
        if sockets or ench:raise ValueError("Item has augments but the module does not define them")
        return item
    for k,id_ in sockets.items():
        if not isinstance(k,str) or not k.isdecimal() or str(int(k))!=k or not isinstance(id_,str) or not component_matches(item,int(k),id_,cfg):
            raise ValueError("Invalid socket component or index")
    if len(ench)>cfg.get("enchant_limit",1):raise ValueError("Too many enchantments")
    for id_,level in ench.items():
        if not enchant_matches(item,id_,cfg) or type(level) is not int or not 1<=level<=cfg["enchantments"][id_]["max_level"]:raise ValueError("Invalid enchantment")
    paid=item.get("enchant_paid",{})
    if not isinstance(paid,dict) or set(paid)-set(ench):raise ValueError("Invalid enchantment payment ledger")
    from .gear_rules import material_definitions
    known={x["id"] for x in material_definitions()}
    for id_,cost in paid.items():
        if not isinstance(cost,dict) or set(cost)-{"training","promotion","materials"} or type(cost.get("training",0)) is not int or type(cost.get("promotion",0)) is not int:raise ValueError("Invalid enchantment payment")
        if not 0<=cost.get("training",0)<=1000000 or not 0<=cost.get("promotion",0)<=1000000:raise ValueError("Invalid enchantment payment")
        mat=cost.get("materials",{})
        if not isinstance(mat,dict) or set(mat)-known or any(type(n) is not int or not 0<=n<=1000000 for n in mat.values()):raise ValueError("Invalid enchantment payment")
        # A supplied ledger cannot claim more than the recipe would have cost.
        definition=cfg["enchantments"][id_];base=definition["cost"]
        factor=ench[id_]*(ench[id_]+1)//2
        if cost.get("training",0)>base.get("training",0)*factor or cost.get("promotion",0)>base.get("promotion",0)*factor or any(n>base.get("materials",{}).get(k,0)*factor for k,n in mat.items()):
            raise ValueError("Impossible enchantment payment")
    return item

def salvage_block(item):
    cfg=config();rules=cfg.get("salvage",{})
    from .gear_rules import _category
    cat=_category(item,read("gear_rules")).get("id")
    if cat in rules.get("protected_categories",[]) or item.get("set_id") in rules.get("protected_sets",[]) or item.get("base_id") in rules.get("protected_bases",[]):return "This item is protected by module rules"
    if item.get("sockets") and rules.get("sockets","destroy")=="block":return "Remove socket components first"
    if item.get("enchantments") and rules.get("enchantments","destroy")=="block":return "Remove enchantments first"
    return None

def salvage_adjustment(item):
    cfg=config();rules=cfg.get("salvage",{})
    returned=Counter();training=promotion=0
    if rules.get("sockets")=="return":
        for d in item.get("sockets",{}).values():
            component=cfg.get("components",{}).get(d)
            if component:returned[component["material_id"]]+=1
    if rules.get("enchantments")=="refund":
        fraction=rules.get("enchant_refund",.25)
        for cost in item.get("enchant_paid",{}).values():
            training+=math.floor(cost.get("training",0)*fraction)
            promotion+=math.floor(cost.get("promotion",0)*fraction)
            for k,n in cost.get("materials",{}).items():returned[k]+=math.floor(n*fraction)
    return {"training":training,"promotion":promotion,"materials":dict(returned)}
