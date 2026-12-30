"""Pure module validation for crafting, socket and enchantment definitions.
No module-scoped read during discovery; use passed static module data."""
from .module_economy import need,obj,arr,text,number,unique_ids,requirements
from .groupings import known_group_requirements

def validate_crafting(data):
    cfg=data.get("crafting")
    if cfg is None:return
    need(isinstance(cfg,dict) and type(cfg.get("enabled")) is bool,"Invalid crafting configuration")
    if not cfg["enabled"]:return
    g=data["gear_rules"];material_ids={x["id"] for x in g.get("material_definitions",[])} or {"components","alloy","cores"}
    rank_count=len(g["rarities"]);max_class_rank=len(data["rarity"])
    max_level=max(x["max_level"] for x in data["rarity"])
    slots=set(g["slots"]);cats=g.get("categories") or {k:{"id":k,"slots":[k]} for k in slots}
    base_defs={f"{slot}:{x['id']}":cats[x.get("category",slot)] for slot,items in g["bases"].items() for x in items}
    sets=set(g["sets"]);catalog={x["id"] for x in data["equipment"]}
    factions=set(data["factions"]["factions"]);species=data.get("species",{})
    known={"classes":{x["id"] for x in data["classes"]},"factions":factions,
           "species":{v["species"] for v in species.values()},"subtypes":{x["id"] for v in species.values() for x in v.get("subtypes",[])},
           "origins":{x["value"] for x in data["appearance"].get("origin",[])},**known_group_requirements(data)}
    for profile in species.values():
        for source in [profile,*profile.get("subtypes",[])]:
            known["origins"].update(v["value"] for v in source.get("appearance",{}).get("origin",[]))
    resource_ids={x["id"] for x in data.get("combat_resources",{}).get("definitions",[])}
    flat={"hp","attack","defense","initiative"}
    combat_stats=flat|{"accuracy","evasion","crit","crit_damage","status_accuracy","status_resistance","resistance","healing_power","shield_power"}
    combat_stats|=set(data.get("character_rules",{}).get("stats",{}))
    combat_stats|={f"{prefix}:{id_}" for prefix in ("resource_max","resource_start","resource_regen") for id_ in resource_ids}
    dmg=set(data["damage_types"])
    def table(key,max_=300):
        rows=obj(cfg.get(key,{}),key)
        if rows:unique_ids(list(rows),key,max_)
        for id_,row in rows.items():
            need(isinstance(row,dict) and row.get("id")==id_,key+"/"+id_+": invalid ID")
            text(row["name"],id_+" name",100);text(row["description"],id_+" description",800)
            text(row.get("icon_prompt","a centered icon"),id_+" icon prompt",600)
        return rows
    def cost(row,label,allow_free=True):
        row=obj(row,label);need(set(row)<={"training","promotion","materials"},label+": unknown cost kind")
        for key in ("training","promotion"):number(row.get(key,0),0,100000,label+" currency",True)
        mats=obj(row.get("materials",{}),label+" materials")
        need(set(mats)<=material_ids,label+": unknown materials")
        for k,v in mats.items():number(v,0,100000,label+"/"+k,True)
        if not allow_free:need(row.get("training",0)+row.get("promotion",0)+sum(mats.values())>0,label+": crafting cost cannot be free")
    def bounds(row,label):
        for key,allowed in (("categories",set(cats)),("slots",slots),("sets",sets)):
            if key in row:
                arr(row[key],label+"/"+key,1,500);need(len(row[key])==len(set(row[key])) and set(row[key])<=allowed,label+": unknown or duplicate "+key)
        low=row.get("min_rarity",1);high=row.get("max_rarity",rank_count)
        number(low,1,rank_count,label+" min rarity",True);number(high,low,rank_count,label+" max rarity",True)
        requirements(row.get("requirements"),known,label+" requirements")
    def effects(row,label):
        for k,v in obj(row.get("bonuses",{}),label+" bonuses").items():
            need(k in combat_stats,label+": unknown bonus stat "+k)
            if k.startswith("resource_"):number(v,0,1,label+" resource bonus",True)
            else:number(v,0,40 if k=="hp" else 4 if k in flat else .04,label+" stat bonus")
        for k,v in obj(row.get("resistances",{}),label+" resistances").items():
            need(k in dmg,label+": unknown damage type");number(v,0,.06,label+" resistance")
        for e in arr(row.get("passive_effects",[]),label+" passives",0,6):
            op=e.get("op");need(op in ("passive_mod","passive_type","opening_shield","round_heal","counter","passive_reflect"),label+": unsupported augment passive")
            number(e.get("power"),0,.04,label+" passive power")
            if op=="passive_mod":need(e.get("stat") in combat_stats|{"healing","damage_taken"},label+": unknown passive stat")
            if op=="passive_type":need(e.get("type") in dmg,label+": unknown passive damage type")
        need(bool(row.get("bonuses") or row.get("passive_effects") or row.get("resistances")),label+": augment has no effect")
    stations=table("stations",40);categories=table("categories",80);recipes=table("recipes",500)
    need(bool(stations and categories and recipes),"Crafting requires stations, categories and recipes")
    for d in stations.values():
        if "background_prompt" in d:text(d["background_prompt"],d["id"]+" station backdrop",800)
    missions={m["id"] for ch in data.get("campaign",[]) for m in ch.get("missions",[])}
    edges={}
    for id_,row in recipes.items():
        need(row.get("station") in stations and row.get("category") in categories,id_+": unknown station/category")
        cost(row["cost"],id_+" crafting cost",False);number(row.get("duration",0),0,86400,id_+" duration",True)
        requirements(row.get("requirements"),known,id_+" artisan requirements")
        unlocks=obj(row.get("unlocks",{}),id_+" unlocks");need(set(unlocks)<={"min_rank","min_level","campaign"},id_+": unknown unlock")
        number(unlocks.get("min_rank",1),1,max_class_rank,id_+" unlock rank",True)
        number(unlocks.get("min_level",1),1,max_level,id_+" unlock level",True)
        need(isinstance(unlocks.get("campaign",[]),list) and set(unlocks.get("campaign",[]))<=missions,id_+": unknown unlock mission")
        result=obj(row["result"],id_+" result")
        amount=number(result.get("amount",1),1,10,id_+" result quantity",True)
        kind=result.get("kind")
        if kind=="gear":
            options=arr(result.get("base_ids"),id_+" result bases",1,500)
            need(set(options)<=set(base_defs) and len(set(options))==len(options),id_+": unknown or duplicate gear base")
            rar=obj(result.get("rarity_weights"),id_+" result rarity weights")
            need(bool(rar),id_+": missing gear rarity weight")
            for k,n in rar.items():
                need(isinstance(k,str) and k.isdecimal() and str(int(k))==k,id_+": invalid rarity key")
                number(int(k),1,rank_count,id_+" rarity",True);number(n,.001,10000,id_+" weight")
                need(any(int(k) in base_defs[x].get("rarities",range(1,rank_count+1)) and (not result.get("set_id") or result["set_id"] in base_defs[x].get("sets",sets)) for x in options),id_+": no legal base for rarity/set")
            number(result.get("level",1),1,max_level,id_+" gear level",True)
            if result.get("set_id") is not None:need(result["set_id"] in sets,id_+": unknown crafted set")
        elif kind=="material":
            target=result.get("material_id");need(target in material_ids,id_+": unknown material result")
            consumed=[k for k,v in row["cost"].get("materials",{}).items() if v>0]
            need(target not in consumed,id_+": direct material reproduction")
            for k in consumed:edges.setdefault(k,set()).add(target)
        elif kind=="catalog":need(result.get("item_id") in catalog,id_+": unknown catalog result")
        else:raise ValueError(id_+": unknown recipe result")
    # Directed acyclic material conversion: never allow a closed material
    # recipe loop, even if a future module author changes quantity ratios.
    visiting=set();done=set()
    def visit(k):
        need(k not in visiting,"Crafting material conversion cycle")
        if k in done:return
        visiting.add(k)
        for t in edges.get(k,()):visit(t)
        visiting.remove(k);done.add(k)
    for k in material_ids:visit(k)
    types=table("socket_types",30);components=table("components",200)
    for id_,row in types.items():
        for k in ("removable","return_component"):need(type(row.get(k,True)) is bool,id_+": invalid socket removal policy")
        cost(row.get("remove_cost",{}),id_+" removal");cost(row.get("install_cost",{}),id_+" installation")
    seen=set()
    for id_,row in components.items():
        need(row.get("type") in types,id_+": unknown socket type")
        mat=row.get("material_id");need(mat in material_ids and mat not in seen,id_+": unknown or repeated component material")
        seen.add(mat);number(row["rarity"],1,rank_count,id_+" rarity",True);bounds(row,id_);effects(row,id_)
    for rule in arr(cfg.get("socket_rules",[]),"Socket rules",0,100):
        bounds(rule,"Socket rule")
        values=arr(rule["types"],"Socket types for rule",0,8)
        need(set(values)<=set(types),"Unknown socket type in slot layout")
    enchants=table("enchantments",200)
    number(cfg.get("enchant_limit",1),0,4,"Maximum enchantments",True)
    for id_,row in enchants.items():
        number(row["rarity"],1,rank_count,id_+" rarity",True)
        number(row["max_level"],1,5,id_+" max level",True);bounds(row,id_);effects(row,id_)
        cost(row["cost"],id_+" enchant cost",False);cost(row.get("remove_cost",{}),id_+" remove cost")
        need(type(row.get("removable",True)) is bool,id_+": invalid removal flag")
        number(row.get("remove_refund",0),0,.5,id_+" removal refund")
    for k,v in obj(cfg.get("bonus_caps",{}),"Augment bonus caps").items():
        need(k in combat_stats,"Unknown augment cap stat");number(v,0,80 if k=="hp" else 12 if k in flat else 2 if k.startswith("resource_") else .08,"Augment cap")
    salvage=obj(cfg.get("salvage",{}),"Salvage rules")
    need(salvage.get("sockets","destroy") in ("destroy","return","block"),"Invalid socket salvage policy")
    need(salvage.get("enchantments","destroy") in ("destroy","refund","block"),"Invalid enchant salvage policy")
    number(salvage.get("enchant_refund",.25),0,.5,"Enchant salvage refund")
    for k,v in (("protected_categories",set(cats)),("protected_sets",sets),("protected_bases",set(base_defs))):
        values=salvage.get(k,[]);need(isinstance(values,list) and set(values)<=v,"Unknown salvage protection reference")
    for k in ("training_multiplier","material_multiplier"):number(salvage.get(k,1),0,3,"Salvage multiplier")
    number(salvage.get("upgrade_bonus",0),0,.1,"Salvage enhancement bonus")
    for k,v in salvage.get("category_multipliers",{}).items():
        need(k in cats,"Unknown salvage category");number(v,0,3,"Salvage category multiplier")
    for k,v in salvage.get("category_materials",{}).items():
        need(k in cats,"Unknown salvage material category")
        cost({"materials":v},"Salvage category materials")
    table_=arr(cfg.get("combat_materials",[]),"Combat material drops",0,40);seen_ranks=set()
    for row in table_:
        n=number(row.get("min_rank",1),1,max_class_rank,"Material rank gate",True)
        need(n not in seen_ranks,"Duplicate material reward gate");seen_ranks.add(n)
        number(row.get("rolls",1),1,8,"Material reward rolls",True);number(row.get("chance",1),0,1,"Material drop chance")
        lo,hi=arr(row["amount"],"Material drop amount",2,2);number(lo,1,50,"Minimum amount",True);number(hi,lo,50,"Maximum amount",True)
        weights=obj(row["weights"],"Material drop weights");need(bool(weights) and set(weights)<=material_ids,"Unknown dropped material")
        for v in weights.values():number(v,.001,10000,"Material drop weight")
    modes=cfg.get("combat_modes",["arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge"])
    need(isinstance(modes,list) and set(modes)<={"arena","campaign","survival","boss","raid","tower","bounty","daily_boss","weekly_challenge"},"Invalid crafting reward modes")
    number(cfg.get("max_queue",8),1,20,"Crafting queue cap",True)
    return True
