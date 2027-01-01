"""Fixed fictional endgame encounters; preserve all legacy mission definitions."""
from .gear_rules import equip_enemy
from .content import read,_disk_read,classes
from .rpg import foundation,finalize,local_bio,image_prompt

from .world_rules import rule

def elite_mission(mid):
    # Built-ins only, never infer authority from custom chapter content.
    canonical=next((m for c in _disk_read("campaign") for m in c["missions"] if m["id"]==mid and m.get("encounter")),None)
    if not canonical:return None
    active=next((m for c in read("campaign") for m in c["missions"] if m["id"]==mid),None)
    if active!=canonical or any(e["archetype"] not in classes() for e in canonical["encounter"]):return None
    return canonical

def opponents(m):
    seed=sum(ord(c)*97 for c in m["id"])+67
    rows=[]
    for i,e in enumerate(m["encounter"]):
        b=foundation((seed+7919*i)%2147483648,"custom",{"rank":m["rank"],"archetype":e["archetype"],**{k:e[k] for k in ("faction_id","gender","subtype","form","groups") if e.get(k)}})
        b["level"]=e["level"]
        b["resistances"].update(e.get("resistances",{}))
        st=finalize(b,local_bio(b));equip_enemy(st)
        if i==0 and m.get("boss"):st["passives"]=[]
        rows.append({"id":None,"name":e["name"],"state":st,"portrait":None})
    return rows

def portrait_prompt(m,index,row):
    e=m["encounter"][index]
    if e.get("portrait_subject_override") is True:return f"{e['name']}. {e['appearance']}. No text or lettering."
    return image_prompt(row["state"])+" Distinctive outfit: "+e["appearance"]+"."

def boss_setup(m):
    if not m.get("boss"):return None
    d={**m["boss"],"id":"campaign_"+m["id"],"name":m["encounter"][0]["name"],"color":"#b9a2c9",
       "set_id":None,"set_name":None}
    return d,{"id":"street","label":"Campaign"}

def unlocks(chapters,completed):
    """Legacy custom chapter starts retain their old prerequisite (neon_3)."""
    result={};previous=None;active=read("campaign");builtins={c["id"] for c in active}
    legacy=rule("legacy_campaign_anchor");expansion=rule("legacy_campaign_expansion")
    expanded=expansion and any(m["id"]==expansion and m.get("encounter") for ch in active for m in ch["missions"])
    has_legacy=any(m["id"]==legacy for ch in active for m in ch["missions"])
    custom_started=False
    for ch in chapters:
        if ch["id"] not in builtins and not custom_started:
            if expanded and has_legacy:previous=legacy
            custom_started=True
        for m in ch["missions"]:
            result[m["id"]]=m["id"] in completed or previous is None or previous in completed
            previous=m["id"]
    return result
