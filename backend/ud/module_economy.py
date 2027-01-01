"""Validation for declarative gear, faction and progression data.

Runs in the manifest scanner before any module is exposed to registration.
No imports from runtime game/content code: no module-level context is needed.
"""
import math
import re

_ID=re.compile(r"^[a-z][a-z0-9_-]{1,79}$")
_TOKENS={"standard","elite","rare","epic","legendary","mythic"}
_MATERIALS={"components","alloy","cores"}
_FLAT={"hp","attack","defense","initiative"}
_FRACTION={"accuracy","evasion","crit","status_accuracy","status_resistance","resistance"}
_STATS=_FLAT|_FRACTION
_ALLEGIANCE_STATS=_STATS|{"healing","damage_taken","crit_damage"}

def need(condition,message):
    if not condition:raise ValueError(message)

def obj(value,label):
    need(isinstance(value,dict),label+": object required");return value

def arr(value,label,min_=1,max_=2000):
    need(isinstance(value,list) and min_<=len(value)<=max_,label+": invalid list size");return value

def text(value,label,max_=800):
    need(isinstance(value,str) and 0<len(value)<=max_,label+": invalid text");return value

def number(value,lo,hi,label,integer=False):
    need(type(value) in ((int,) if integer else (int,float)) and math.isfinite(value) and lo<=value<=hi,label+": number outside allowed range");return value

def id_(value,label):
    need(isinstance(value,str) and _ID.fullmatch(value) is not None,label+": invalid ID");return value

def unique_ids(values,label,max_=80):
    arr(values,label,1,max_)
    need(len(set(id_(v,label) for v in values))==len(values),label+": duplicate ID")
    return set(values)

def allowed_factions(values,known,label):
    if values is not None:
        need(unique_ids(values,label)<=known,label+": unknown faction")

def requirements(value,known,label):
    if value is None:return
    value=obj(value,label)
    need(set(value)<=known.keys(),label+": unknown requirement dimension")
    for field,values in value.items():
        arr(values,label+"/"+field,1,100)
        need(all(isinstance(x,str) and x in known[field] for x in values) and len(values)==len(set(values)),label+": invalid "+field+" requirement")

def bonuses(value,label,bounds=None,stats=None):
    value=obj(value,label);need(bool(value),label+": empty bonuses")
    for stat,n in value.items():
        need(stat in (stats or _STATS),label+": unknown gear stat "+stat)
        number(n,0,(bounds or {}).get(stat,280 if stat=="hp" else 45 if stat in _FLAT else .25),label+"/"+stat)

def materials(value,label,known=None):
    value=obj(value,label);need(set(value)<=(known or _MATERIALS),label+": incorrect material IDs")
    for k,n in value.items():number(n,0,10000,label+"/"+k,True)

def cost(value,label):
    value=obj(value,label);need(set(value)=={"training","promotion"},label+": incorrect currency IDs")
    for k,n in value.items():number(n,0,1_000_000,label+"/"+k,True)

def validate_economy(data):
    g=obj(data["gear_rules"],"gear rules")
    slots=unique_ids(g["slots"],"equipment slots",32)
    need(isinstance(g.get("slot_labels"),dict) and set(g["slot_labels"])==slots,"Missing equipment slot label")
    for k,n in g["slot_labels"].items():text(n,"Slot "+k,80)
    gear_ranks=len(arr(g["rarities"],"Gear rarities",1,40))
    for k in ("rarities","prefix"):
        arr(g[k],k,gear_ranks,gear_ranks)
        for value in g[k]:text(value,k,80)
    material_ids=_MATERIALS
    if "material_definitions" in g:
        rows=arr(g["material_definitions"],"Material definitions",1,40)
        material_ids=unique_ids([x["id"] for x in rows],"Material IDs",40)
        for row in rows:text(row["name"],"Material name",100)
    if "workshop_materials" in g:
        roles=obj(g["workshop_materials"],"Workshop material roles")
        need(set(roles)==_MATERIALS and set(roles.values())<=material_ids,"Invalid workshop material role IDs")
    for action,values in obj(g.get("workshop_extra",{}),"Extra workshop resources").items():
        need(action in ("salvage","upgrade","reroll"),"Unknown workshop action")
        materials(values,"Workshop extras",material_ids)
    metadata=obj(g.get("slot_metadata",{}),"Equipment slot metadata")
    need(set(metadata)<=slots,"Unknown slot metadata")
    for slot,row in metadata.items():
        text(row.get("type",slot),slot+" type",80)
        need(type(row.get("optional",True)) is bool,slot+": invalid optional flag")
    exclusions=obj(g.get("slot_exclusions",{}),"Slot exclusions")
    for slot,targets in exclusions.items():
        need(slot in slots and set(unique_ids(targets,slot+" excluded slots",32))<=slots-{slot},slot+": invalid slot exclusions")
    category_map=g.get("categories") or {slot:{"id":slot,"name":g["slot_labels"][slot],"slots":[slot]} for slot in slots}
    category_ids=unique_ids(list(category_map),"Equipment category IDs",200)
    def slot_options(row,default,label):
        values=row.get("slots",default)
        need(unique_ids(values,label+" slots",32)<=set(default),label+": unknown or incompatible slot")
        occupies=obj(row.get("occupies",{}),label+" occupies")
        for anchor,extras in occupies.items():
            need(anchor in values,label+": unknown occupied anchor")
            need(isinstance(extras,list) and len(extras)==len(set(extras)) and set(extras)<=slots-{anchor},label+": invalid occupied slots")
        return values
    for id,row in category_map.items():
        need(row.get("id")==id,id+": category ID mismatch")
        text(row["name"],id+" category name",100)
        for field in ("description","icon","icon_prompt","prompt"):
            if field in row and row[field]:text(row[field],id+" "+field,1200)
        slot_options(row,list(slots),id)
        number(row.get("affix_scale",1),.2,2,id+" affix strength")
        if "rarities" in row:
            arr(row["rarities"],id+" rarities",1,gear_ranks)
            need(len(set(row["rarities"]))==len(row["rarities"]),id+": duplicate rarity")
            for n in row["rarities"]:number(n,1,gear_ranks,id+" rarity",True)
    if "enemy_equipment" in g:
        cfg=obj(g["enemy_equipment"],"Enemy equipment")
        number(cfg.get("min_rank",1),1,len(data["rarity"]),"Enemy gear rank",True)
        number(cfg.get("min_level",1),1,max(x["max_level"] for x in data["rarity"]),"Enemy gear level",True)
        number(cfg.get("max_items",4),0,len(slots),"Enemy gear size",True)
        number(cfg.get("base_items",1),0,cfg.get("max_items",4),"Enemy gear base size",True)
        number(cfg.get("levels_per_item",35),1,1000,"Enemy gear level step",True)
    faction=obj(data["factions"],"faction rules")
    fs=obj(faction["factions"],"factions")
    fids=unique_ids(list(fs),"faction IDs",100)
    species=data.get("species",{})
    known={"factions":fids,"classes":{x["id"] for x in data["classes"]},
           "species":{v["species"] for v in species.values()},
           "subtypes":{x["id"] for v in species.values() for x in v.get("subtypes",[])},
           "origins":{x["value"] for x in data["appearance"].get("origin",[])}}
    from .groupings import known_group_requirements,definitions as grouping_definitions
    known.update(known_group_requirements(data))
    from .anatomy import known_requirements as anatomy_requirements
    known.update(anatomy_requirements(data))
    for profile in species.values():
        for source in [profile,*profile.get("subtypes",[])]:
            known["origins"].update(v["value"] for v in source.get("appearance",{}).get("origin",[]))
    group_defs={d["id"]:d["members"] for d in grouping_definitions(data)}
    def check_passives(rows,label):
        if rows is None:return
        arr(rows,label,0,8)
        for e in rows:
            op=e.get("op")
            need(op in ("passive_mod","passive_type","opening_shield","round_heal","counter","passive_reflect"),label+": unsupported gear passive")
            number(e.get("power"),0,.06,label+" power")
            if op=="passive_mod":need(e.get("stat") in _ALLEGIANCE_STATS,label+": unsupported passive stat")
            if op=="passive_type":need(e.get("type") in data["damage_types"],label+": unknown passive damage type")
    def check_restrictions(row,label):
        requirements(row.get("requirements"),known,label)
        for field in known:
            if row.get(field) is not None:requirements({field:row[field]},known,label)
        for field,allowed in row.get("requirements",{}).items():
            if row.get(field):need(bool(set(row[field])&set(allowed)),label+": mutually exclusive requirements")

    for id,cat in category_map.items():
        check_restrictions(cat,id+" category restrictions")
        check_passives(cat.get("passive_effects"),id+" category passive effects")
        for anchor,values in obj(cat.get("slot_requirements",{}),id+" anchor requirements").items():
            need(anchor in cat["slots"],id+": invalid anchor restriction")
            requirements(values,known,id+"/"+anchor)
    need(faction["assignment"] in ("seed","explicit"),"Unknown faction assignment")
    for k,v in fs.items():
        need(v.get("id")==k,"Faction ID mismatch "+k)
        for t in ("name","description","theme","color","set_id","set_name"):text(v[t],k+"/"+t)
        need(re.fullmatch(r"#[a-fA-F0-9]{6}",v["color"]) is not None,k+": invalid faction color")
        need(v.get("bonus_stat") in _ALLEGIANCE_STATS,k+": unknown faction bonus stat")
        a=number(v.get("bonus_two",.03),0,.05,k+": duo bonus")
        number(v.get("bonus_three",.05),a,.08,k+": trio bonus")
        for field in ("bonus_four","bonus_five"):number(v.get(field,v.get("bonus_three",.05)),0,.12,k+" "+field)
    rep_axis=faction.get("reputation_dimension")
    rep_factions=faction.get("reputation_factions")
    if rep_axis is not None or rep_factions is not None:
        need(isinstance(rep_axis,str) and rep_axis!="faction" and rep_axis in group_defs,"Unknown reputation grouping dimension")
        need(isinstance(rep_factions,dict) and set(rep_factions)=={m["id"] for m in group_defs[rep_axis]},"Reputation factions must match grouping members")
        need(not (set(rep_factions)&fids),"Reputation IDs must be independent of primary faction IDs")
        for k,v in rep_factions.items():
            need(isinstance(v,dict) and v.get("id")==k,"Reputation faction ID mismatch "+k)
            for t in ("name","description","theme","color","set_id","set_name"):text(v[t],k+"/"+t)
            need(re.fullmatch(r"#[a-fA-F0-9]{6}",v["color"]) is not None,k+": invalid reputation color")
            need(v.get("bonus_stat") in _ALLEGIANCE_STATS,k+": unknown reputation bonus stat")
            a=number(v.get("bonus_two",.03),0,.05,k+": duo bonus")
            number(v.get("bonus_three",.05),a,.08,k+": trio bonus")
            for field in ("bonus_four","bonus_five"):number(v.get(field,v.get("bonus_three",.05)),0,.12,k+" "+field)
    for slot,values in obj(g.get("slot_factions",{}),"Restricted slots").items():
        need(slot in slots,"Unknown restricted slot");allowed_factions(values,fids,slot)
    for slot,values in obj(g.get("slot_requirements",{}),"Restricted slots").items():
        need(slot in slots,"Unknown restricted slot");requirements(values,known,slot+" slot requirements")
    maps=("bases","affixes")
    for m in maps:need(set(obj(g[m],m))==slots,m+": invalid slot coverage")
    for slot,rows in g["bases"].items():
        arr(rows,slot+" gear bases",1,500)
        seen=set();names=set()
        for row in rows:
            obj(row,slot+" base")
            key=id_(row["id"],slot+" base")
            need(key not in seen,slot+": duplicate base ID "+key);seen.add(key)
            n=text(row["name"],key,100)
            need(n not in names,slot+": duplicate base name "+n);names.add(n)
            text(row["visual"],key+" visual",350)
            for alias in arr(row.get("legacy_names",[]),key+" legacy names",0,20):text(alias,key,100)
            check_restrictions(row,key+" restrictions")
            check_passives(row.get("passive_effects"),key+" base passive effects")
            category=category_map.get(row.get("category",slot))
            need(category is not None,key+": unknown category")
            allowed=slot_options(row,category["slots"],key)
            need(slot in allowed,key+": native slot not allowed")
            number(row.get("affix_scale",1),.2,2,key+" affix scale")
            if "binding_chance" in row:number(row["binding_chance"],0,1,key+" binding probability")
    caps=obj(g["stat_caps"],"Gear caps");bounds=obj(g["bounds"],"Gear roll bounds")
    available_stats=_STATS|set(data.get("character_rules",{}).get("stats",{}))
    need(bool(caps) and set(caps)==set(bounds) and set(caps)<=available_stats,"Gear stats unsupported or incomplete")
    for stat,cap in caps.items():
        number(cap,.001,280 if stat in _FLAT else .25,stat+" cap")
        lo,hi=arr(bounds[stat],stat+" bounds",2,2)
        number(lo,.001,cap,stat+" minimum");number(hi,lo,cap,stat+" maximum")
    for slot,affix in [*g["affixes"].items(),*((id,row["affixes"]) for id,row in category_map.items() if "affixes" in row)]:
        prim,secondary=arr(affix,slot+" affix pools",2,2)
        need(set(arr(prim,slot+" primary",1,40))<=caps.keys() and len(prim)==len(set(prim)),slot+": invalid primary affixes")
        need(set(arr(secondary,slot+" secondary",4,40))<=caps.keys() and len(secondary)==len(set(secondary)),slot+": invalid secondary affixes")
    number(g["regular_set_chance"],0,1,"Gear set probability")
    weights=arr(g["rarity_weights"],"Gear weights",gear_ranks,gear_ranks)
    for n in weights:number(n,.001,10000,"Gear rarity weight")
    sets=obj(g["sets"],"Gear sets");sids=unique_ids(list(sets),"Gear set IDs",500)
    need(any(not v.get("boss_only") for v in sets.values()),"At least one regular gear set required")
    for k,row in sets.items():
        text(row["name"],k+" name",100);text(row["theme"],k+" theme",180)
        check_restrictions(row,k+" restrictions")
        if "faction_id" in row:need(row["faction_id"] in fids,k+": unknown faction set owner")
        b=obj(row["bonuses"],k+" bonuses")
        need(bool(b) and all(t.isdecimal() and 1<=int(t)<=len(slots) for t in b),k+": impossible set threshold")
        for val in b.values():bonuses(val,k+" set bonus",stats=available_stats)
        for threshold,rows in obj(row.get("passive_effects",{}),k+" set passives").items():
            need(threshold in b,k+": passive threshold missing set bonus")
            check_passives(rows,k+" set passives")
    for id,cat in category_map.items():
        if "sets" in cat:
            arr(cat["sets"],id+" allowed sets",0,500)
            need(len(set(cat["sets"]))==len(cat["sets"]) and set(cat["sets"])<=sids,id+": unknown or duplicate gear set")
    roll_categories={row.get("category",slot) for slot,rows in g["bases"].items() for row in rows}
    for rank in range(1,gear_ranks+1):
        possible=[category_map[id] for id in roll_categories if rank in category_map[id].get("rarities",range(1,gear_ranks+1))]
        need(bool(possible),"No generated equipment category for rarity "+str(rank))
        for sid in sids:need(any(sid in cat.get("sets",sids) for cat in possible),sid+": no compatible base for gear rarity "+str(rank))
    # All generated base/set combinations are possible from some encounter or
    # free roll. Reject declarative combinations no recruit could ever equip,
    # including crossed class/faction/species/subtype filters. Deduplicate
    # signatures so large modules don't repeat identical checks.
    def resolved(row,conditional=True):
        out={k:set(row[k]) for k in known if row.get(k)}
        if conditional:
            for k,values in row.get("requirements",{}).items():
                out[k]=out[k]&set(values) if k in out else set(values)
        return out
    def merge(*parts):
        out={}
        for part in parts:
            for k,values in part.items():out[k]=out[k]&values if k in out else set(values)
        return out
    def feasible(filters):
        if any(not v for v in filters.values()):return False
        possible_classes=set(filters.get("classes",known["classes"]))
        possible_factions=set(filters.get("factions",fids))&set(filters.get("group:faction",fids))
        if not possible_classes or not possible_factions:return False
        for axis,members in group_defs.items():
            if axis=="faction":continue
            allowed=filters.get("group:"+axis)
            if allowed is not None:
                viable=[m for m in members if m["id"] in allowed]
                class_options={c for m in viable for c in m.get("classes",known["classes"])}
                possible_classes&=class_options
        if not possible_classes:return False
        if not species:return True
        for faction_id,profile in species.items():
            if faction_id not in possible_factions:continue
            if profile["species"] not in filters.get("species",known["species"]):continue
            if not set(profile.get("allowed_classes",known["classes"]))&possible_classes:continue
            for subtype in profile.get("subtypes",[]):
                if subtype["id"] not in filters.get("subtypes",known["subtypes"]):continue
                origin_raw=subtype.get("appearance",{}).get("origin") or profile.get("appearance",{}).get("origin")
                origins={x["value"] for x in origin_raw if x["weight"]>0} if origin_raw else known["origins"]
                if "origins" in filters and not filters["origins"]&origins:continue
                return True
        return False
    checked={}
    def possible(filters):
        signature=tuple(sorted((k,tuple(sorted(v))) for k,v in filters.items()))
        if signature not in checked:checked[signature]=feasible(filters)
        return checked[signature]
    def slot_filters(anchor,row,cat):
        occupied={anchor,*row.get("occupies",cat.get("occupies",{})).get(anchor,[]),*exclusions.get(anchor,[])}
        occupied.update(k for k,v in exclusions.items() if anchor in v)
        constraints=[]
        for slot in occupied:
            constraints.append({"factions":set(g["slot_factions"][slot])} if slot in g.get("slot_factions",{}) else {})
            constraints.append(resolved({"requirements":g.get("slot_requirements",{}).get(slot,{})}))
        constraints.append(resolved({"requirements":cat.get("slot_requirements",{}).get(anchor,{})}))
        return merge(*constraints)
    set_constraints={name:resolved(row) for name,row in sets.items()}
    for slot,items in g["bases"].items():
        for row in items:
            cat=category_map[row.get("category",slot)]
            anchors=row.get("slots",cat["slots"])
            variants=[resolved(row,conditional=False)]
            if row.get("binding_chance",1)>0:variants.append(resolved(row))
            if row.get("binding_chance",1)>=1:variants=variants[-1:]
            for base_filters in variants:
                def fits(extra):
                    return any(possible(merge(slot_filters(anchor,row,cat),resolved(cat),base_filters,extra)) for anchor in anchors)
                need(fits({}),slot+"/"+row["id"]+": no eligible recruit")
                for sid,filters in set_constraints.items():
                    if sid in cat.get("sets",sids):need(fits(filters),slot+"/"+row["id"]+"/"+sid+": no eligible recruit for equipment requirements")
    for row in data["equipment"]:
        slot=row["slot"];cat=category_map.get(row.get("category",slot))
        need(cat is not None,row["id"]+": unknown equipment category")
        anchors=slot_options(row,cat["slots"],row["id"])
        need(slot in anchors,row["id"]+": invalid native slot")
        need(any(possible(merge(slot_filters(anchor,row,cat),resolved(cat),resolved(row))) for anchor in anchors),row["id"]+": no eligible recruit")

    faction_sets=obj(faction["sets"],"Faction sets")
    for f in fs.values():
        sid=f["set_id"]
        need(sid in sids and faction_sets.get(sid)==sets[sid] and sets[sid].get("faction_id")==f["id"],f["id"]+": missing or mismatched faction set")
    need(set(faction_sets)=={f["set_id"] for f in fs.values()},"Orphan faction set")
    for f in (rep_factions or {}).values():
        need(f["set_id"] in sids,f["id"]+": unknown reputation shop set")
    for k in ("tower_set","bounty_set"):
        need(g[k] in sids,k+": unknown gear set")
    for req,defs in (("boss_sets","bosses"),("raid_sets","raids")):
        mapping=obj(g[req],req)
        existing={v["id"]:v for v in data[defs]}
        need(set(mapping)<=existing.keys() and set(mapping.values())<=sids,req+": unknown encounter or gear set")
        for id,val in existing.items():
            set_id=val.get("set_id") or mapping.get(id)
            need(set_id in sids,defs+"/"+id+": missing reward set")
    tiers=arr(faction["tiers"],"Faction tiers",2,20)
    thresholds=[]
    for threshold,label in tiers:
        thresholds.append(number(threshold,0,1_000_000,"Faction tier threshold",True));text(label,"Tier label",100)
    need(thresholds[0]==0 and sorted(set(thresholds))==thresholds,"Faction tiers must increase from zero")
    seen=set()
    for tier,cost_,rank,level in arr(faction["gear_tiers"],"Faction shop tiers",1,19):
        number(tier,1,len(tiers)-1,"Faction shop tier",True);need(tier not in seen,"Duplicate faction shop tier");seen.add(tier)
        number(cost_,1,1_000_000,"Faction shop cost",True);number(rank,1,len(data["rarity"]),"Faction shop rank",True);number(level,1,max(x["max_level"] for x in data["rarity"]),"Faction shop level",True)
    contracts=obj(faction["contracts"],"Faction contracts");need(set(contracts)=={"daily","weekly"},"Faction contracts need daily and weekly definitions")
    for k,row in contracts.items():
        number(row["target"],1,1000,k+" target",True);number(row["reputation"],0,1000,k+" reputation",True);number(row["credits"],0,1000,k+" credits",True)
    sup=obj(faction["shop_supplies"],"Faction supply shop")
    need(sup.get("kind")=="materials" and sup.get("id")=="supplies","Invalid faction supplies")
    text(sup["name"],"Faction supplies");number(sup["tier"],0,len(tiers)-1,"Supply tier",True);number(sup["cost"],1,1_000_000,"Supply cost",True);materials(sup["materials"],"Faction supplies",material_ids)
    for row in arr(data["equipment"],"Equipment catalog"):
        need(row["slot"] in slots,"Unknown legacy equipment slot")
        bonuses(row["bonuses"],row["id"]+" bonus",stats=available_stats)
        check_restrictions(row,row["id"]+" restrictions")
        check_passives(row.get("passive_effects"),row["id"]+" passive effects")
    progression=obj(data["progression"],"Progression")
    rank_cap=len(data["rarity"]);level_cap=max(x["max_level"] for x in data["rarity"])
    token_defs=progression.get("token_definitions")
    token_ids=_TOKENS
    if token_defs is not None:
        token_defs=arr(token_defs,"Token definitions",1,40)
        token_ids=unique_ids([x["id"] for x in token_defs],"Token IDs",40)
        for t in token_defs:
            text(t["name"],"Token name",100);number(t["min_rank"],1,rank_cap,"Token min rank",True)
        need(progression.get("starter_token",token_defs[0]["id"]) in token_ids,"Unknown starter token")
        need(not token_ids&{"male","female","class","custom"},"Token ID reserved for sandbox generation")
    for k in ("starter","first_clear_standard","starter_points","starter_training"):number(progression.get(k,0),0,100000,k,True)
    table=arr(progression["drop_table"],"Drop tiers",1,40)
    for row in table:
        arr(row,"Drop row",len(token_ids),len(token_ids))
        for n in row:number(n,0,10000,"Drop basis points",True)
        need(sum(row)<=10000,"Exclusive token drop probabilities exceed 100%")
    th=arr(progression["thresholds"],"Drop score thresholds",len(table)-1,len(table)-1)
    need(sorted(set(th))==th,"Drop score thresholds not strictly increasing")
    for v in th:number(v,1,10000,"Drop score threshold",True)
    for v in arr(progression["tier_names"],"Drop tier labels",len(table),len(table)):text(v,"Tier label",100)
    from .recruitment import validate as validate_recruitment
    validate_recruitment(data)
    for token,row in obj(progression["pity"],"Pity").items():
        need(token in token_ids,"Unknown pity token")
        n,rank=arr(row,"Pity rule",2,2);number(n,1,10000,"Pity threshold",True);number(rank,1,rank_cap,"Pity rank",True)
    marks=obj(progression["farm_marks"],"Farm marks")
    number(marks["daily"],0,1000,"Daily marks",True)
    number(marks.get("cost_per_run",1),1,10,"Farm mark cost per run",True)
    for v in arr(marks["chances"],"Mark chance tiers",len(table),len(table)):number(v,0,10000,"Mark chance",True)
    m=obj(data["market"],"Market")
    stock=obj(m["stock"],"Market stock")
    for k,v in stock.items():id_(k,"Market slot ID");number(v,1,1000,k+" stock",True)
    bounds=obj(m["gear_bounds"],"Market gear bounds")
    bundles=obj(m["token_bundles"],"Market token bundles")
    need(set(stock)==set(bounds)|set(bundles)|{"supplies"} and not set(bounds)&set(bundles),"Market slots and offers mismatch")
    for k,row in bounds.items():
        rank,level,difficulty=arr(row,k,3,3)
        a,b=arr(rank,k+" ranks",2,2);number(a,1,rank_cap,k+" min rank",True);number(b,a,rank_cap,k+" max rank",True)
        a,b=arr(level,k+" levels",2,2);number(a,1,level_cap,k+" min level",True);number(b,a,level_cap,k+" max level",True)
        need(difficulty in ("easy","normal","hard","expert"),k+": invalid difficulty")
    prices=obj(m["token_prices"],"Token prices");need(set(prices)==token_ids,"Market prices missing token IDs")
    for k,row in prices.items():cost(row,k+" price")
    for k,row in bundles.items():
        tokens=arr(row["tokens"],k+" token types",1,len(token_ids));need(set(tokens)<=token_ids and len(tokens)==len(set(tokens)),k+": invalid token types")
        weights=arr(row["weights"],k+" token weights",len(tokens),len(tokens))
        for w in weights:number(w,0,10000,k+" token weight")
        need(sum(weights)>0,k+": all token weights zero");number(row["amount"],1,1000,k+" bundle size",True)
    supplies=obj(m["supplies"],"Market supplies");need(supplies.get("kind")=="materials","Invalid market supply kind")
    text(supplies["name"],"Market supply name");text(supplies["description"],"Market supply description")
    materials(supplies["materials"],"Market supply materials",material_ids);cost(supplies["cost"],"Market supply cost")
    return True
