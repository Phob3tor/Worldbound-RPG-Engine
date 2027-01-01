"""Probe every authored abstract psychological effect via actual engine actions."""
from pathlib import Path
import collections,json
from ud import combat,team_support as ts
from ud.content import module_scope,abilities
from ud.module_registry import get_module
from ud.rpg import ability_available,slots
from embers_support_stress import character,SEED
r=get_module("embers_of_resistance");assert r["valid"],r["errors"]
d=r["data"];seen={};count=collections.Counter()
with module_scope("embers_of_resistance",d):
    target=character(SEED+500,"guardian",6,100)
    variants=[a for a in abilities().values() if any(e.get("type")=="psychological" and e["op"]=="damage" for e in a["effects"])]
    for i,a in enumerate(variants):
        assert all(e.get("type")=="psychological" for e in a["effects"] if e["op"]=="damage"),a["id"]
        c=character(SEED+1000+i,a["classes"][0],6,100)
        st=c["state"];assert ability_available(st,a,False),(a["id"],st["archetype"])
        st["loadout"]=list(dict.fromkeys([a["id"],*st["loadout"]]))[:slots(st)[0]];st["abilities"][a["id"]]=1
        for attempt in range(10):
            s=combat.make_battle([c],[target],SEED+3000+i*10+attempt,control="both",operation_setup={"initial":{"A":{"intel":20,"influence":20}}},team_support_setup={"initial":{"A":{"morale":100,"coordination":20,"supplies":20},"B":{"morale":100,"coordination":20,"supplies":20}}})
            x,y=s["units"];s["order"]=["A0","B0"];s["turn"]=0;x["ap"]=5
            for u in (x,y):
                for v in u["resources"].values():v["current"]=v["max"]
            hp=y["hp"];sh=y["shield"];before=(ts.value(s,y,"resolve"),ts.value(s,y,"morale"))
            assert a["id"] in {k["id"] for k in combat.available(s,x)},(a["id"],x["resources"])
            combat.action(s,a["id"],"B0");events=[e for e in s["log"] if e["kind"]=="psychological_impact"]
            if not events:continue
            assert y["hp"]==hp and y["record"]["taken"]==0 and y["shield"]==sh,(a["id"],events,y["hp"],hp)
            assert all(e["resolve"]<=3 and e["morale"]<=3 for e in events)
            assert ts.value(s,y,"resolve")<before[0] or ts.value(s,y,"morale")<before[1],(a["id"],events)
            seen[a["id"]]=len(events);count["actual_events"]+=len(events);break
        else:raise AssertionError(a["id"]+" never landed in ten seeded probes")
assert len(seen)==len(variants)
report={"abilities":len(seen),"actual_events":count["actual_events"],"all_no_hp":True,"probed":seen}
Path("docs/embers-psychological-probes.json").write_text(json.dumps(report,indent=2)+"\n")
print(report,flush=True)
