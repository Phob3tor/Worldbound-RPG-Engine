"""Stable built-in affiliations and themed gear, independent of custom families."""
from .content import read,module_value

# The insertion order of faction IDs in a module is part of its save contract.
FACTIONS=module_value("factions","factions")
FACTION_SETS=module_value("factions","sets")
TIERS=module_value("factions","tiers")
GEAR_TIERS=module_value("factions","gear_tiers")
CONTRACTS=module_value("factions","contracts")

class _FactionIDs:
    def __iter__(self):return iter(FACTIONS)
    def __len__(self):return len(FACTIONS)
    def __getitem__(self,key):return tuple(FACTIONS)[key]
    def __contains__(self,key):return key in FACTIONS
    def index(self,key):return tuple(FACTIONS).index(key)
FACTION_IDS=_FactionIDs()

def faction_id_for_seed(seed,config=None):
    # Existing v1.x characters keep their identity/seed and are assigned lazily.
    # This same formula is used by SQLite roster filtering and portable import.
    if type(seed) is not int:seed=0
    config=read("factions") if config is None else config
    ids=list(config["factions"]);weights=config.get("weights")
    if weights:
        import random
        return random.Random(seed ^ 0xFA7C).choices(ids,[weights.get(k,1) for k in ids])[0]
    return ids[seed % len(ids)]

def faction_for(state,config=None):
    config=read("factions") if config is None else config
    factions=config["factions"]
    if config.get("assignment")=="explicit" and state.get("faction_id") in factions and (not config.get("legacy_seed_assignment") or state.get("compatibility_version") or state.get("side")):return state["faction_id"]
    seed=state.get("seed",0);seed=seed if type(seed) is int else 0
    return faction_id_for_seed(seed,config)

def faction_fields(state):
    config=read("factions");id=faction_for(state,config);f=config["factions"][id]
    out={"faction_id":id,"faction_name":f["name"],"faction_color":f["color"]}
    if read("groupings",[]) or config.get("group_label") or config.get("label"):
        from .groupings import group_fields
        out.update(group_fields(state))
    return out

def reputation_factions(config=None):
    """The existing economy can follow an optional independent grouping axis.

    Primary faction IDs remain the ancestry/compatibility contract; no save
    conversion is necessary for modules that do not opt in.
    """
    config=read("factions") if config is None else config
    return config.get("reputation_factions",config["factions"])

def reputation_for(state):
    config=read("factions")
    axis=config.get("reputation_dimension")
    if not axis:return faction_for(state,config)
    from .groupings import groups_for
    return groups_for(state).get(axis)

def reputation_icon(id):
    axis=read("factions").get("reputation_dimension")
    return "group:"+axis+":"+id if axis else "faction:"+id

def tier_for(rep):
    index=max(i for i,(threshold,_) in enumerate(TIERS) if rep>=threshold)
    return {"index":index,"name":TIERS[index][1],"threshold":TIERS[index][0],
            "next_threshold":TIERS[index+1][0] if index+1<len(TIERS) else None}

def shop_offers(faction_id):
    f=reputation_factions()[faction_id]
    result=[dict(read("factions")["shop_supplies"])]
    from .gear_rules import SLOTS
    for tier,cost,rank,level in GEAR_TIERS:
        for slot in SLOTS:
            result.append({"id":f"{slot}_{tier}","kind":"gear","name":f["set_name"],"tier":tier,"cost":cost,"slot":slot,
                           "rank":rank,"level":level,"set_id":f["set_id"]})
    return result

def attach_allegiances(team,units):
    """Same-faction recruits gain their thematic passive stat at battle start."""
    factions=read("factions")["factions"];groups={}
    for u in units:
        id=u.get("faction_id")
        if id in factions:groups.setdefault(id,[]).append(u)
    active=[]
    for id,group in groups.items():
        if len(group)<2:continue
        f=factions[id];value=f.get("bonus_three",.05) if len(group)>=3 else f.get("bonus_two",.03);stat=f["bonus_stat"]
        if len(group)>=4:value=f.get("bonus_four",value)
        if len(group)>=5:value=f.get("bonus_five",value)
        if f.get("bonus_thresholds"):value=max((v for k,v in f["bonus_thresholds"].items() if len(group)>=int(k)),default=0)
        for u in group:
            mod=team["modifiers"][u["id"]];mod[stat]=round(mod.get(stat,0)+value,6)
        active.append({"id":id,"name":f["name"],"color":f["color"],"stat":stat,"power":value,
                       "members":[u["id"] for u in group],"names":[u.get("name","") for u in group]})
    if active:team["allegiances"]=active
