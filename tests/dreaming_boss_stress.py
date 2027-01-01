"""Actual authored boss/False Awakening stress with replay (no synthetic outcome).
Forced threshold probes separately verify every layer even if a real team
loses before reaching it. The game is fictional and all values abstract.
"""
from __future__ import annotations
import argparse,collections,copy,json,random,time
from pathlib import Path
from ud import combat,bosses,encounter_rules as rules
from ud.content import module_scope,ranks
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud.world_rules import scene_condition

def character(seed,rank=6,level=None):
    state=foundation(seed,"custom",{"rank":rank})
    state["level"]=min(ranks()[rank]["max_level"],level or ranks()[rank]["max_level"])
    state=finalize(state,local_bio(state))
    return {"id":f"stress-{seed}","name":state["identity"]["first_name"],"state":state,"portrait":None}

def tier_for(b,t,data):
    r=data["world_rules"]["boss_tiers"][t]
    duel=bool(b.get("duel") or t in b.get("duel_tiers",[]))
    rank=min(max(ranks()),b["rank"]+r["rank_bonus"])
    return {"id":t,"label":r["label"],"rank":rank,
            "level":min(ranks()[rank]["max_level"],b["level"]+r["level_bonus"]),
            "size":1 if duel else 1+r["minions"],"duel":duel}

def invariants(s):
    d=s["encounter"]
    assert s["round"]<=s["round_limit"] and d["layer"]<d["layer_count"]<=6 and 0<=d["stability"]<=100
    ids=[r["id"] for r in d["active_rules"]]
    assert len(set(ids))==len(ids)<=d["max_active"] and all(n<=3 for n in d["activations"].values())
    assert all(not set(d["definitions"][k].get("conflicts",[])).intersection(ids) for k in ids)
    for u in s["units"]:
        assert 0<=u["hp"]<=u["max_hp"] and 0<=u.get("stability",70)<=100
        assert all(0<=p["current"]<=p["max"]<=20 for p in u.get("resources",{}).values())

def replay(s):
    q=json.loads(json.dumps(s));combat.simulate(s);combat.simulate(q)
    # Wall-clock timing does not belong to deterministic state.
    for obj in (s,q):
        obj.pop("duration",None);obj.pop("started_at",None)
    assert s==q
    return s

def run(output,repeat):
    started=time.monotonic();module=get_module("the-dreaming")
    assert module and module["valid"],module.get("errors") if module else "module absent"
    d=module["data"];counts=collections.Counter();rng=random.Random(314159)
    with module_scope("the-dreaming",d):
        pool=[character(3000+i) for i in range(24)]
        for b in d["bosses"]:
            for i in range(repeat):
                t="street" if i%2==0 else "elite"
                tier=tier_for(b,t,d);seed=rng.randrange(1,2**30)
                left=rng.sample(pool,1 if tier["duel"] else 5)
                right=bosses.opponents(b,tier,seed)
                s=combat.make_battle(left,right,seed,mode="boss",control="auto",difficulty="hard",
                    max_rounds=65,boss_setup=(b,tier),scene_condition=scene_condition(b["background"]),duel=tier["duel"])
                original=copy.deepcopy(s)
                if i==0:replay(s);counts["serialized_replays"]+=1
                else:combat.simulate(s)
                invariants(s);assert s["status"]=="complete",(b["id"],s["round"])
                counts["real_boss_fights"]+=1;counts["winner_"+s["winner"]]+=1
                counts["natural_boss_phases"]+=max(0,s["boss"]["phase"]-1)
                counts["natural_layer_advances"]+=s["encounter"]["layer"]
                counts["natural_false_awakenings"]+=sum(x["kind"]=="false_awakening" for x in s["encounter"]["history"])
                # Forced probe of this authored boss's floor/phase boundaries:
                # do not count as simulation or a won battle.
                if i:continue
                q=original;boss=combat.get(q,"B0");hero=combat.get(q,"A0")
                for phase in range(len(b["phases"])):
                    boss["shield"]=0;boss["effects"]=[]
                    combat.damage_raw(q,hero,boss,boss["max_hp"]*10,combat.basic_type(q))
                    assert q["boss"]["phase"]==min(phase+2,len(b["phases"])),(b["id"],phase,q["boss"])
                    counts["forced_phase_thresholds"]+=1
                assert boss["hp"]==0 and q["boss"]["defeated"],b["id"]
                invariants(q);counts["forced_boss_checks"]+=1
            print(b["id"],dict(counts),flush=True)
        for scene,layers in d["encounter_layers"].items():
            if not any(x.get("false_awakening") for x in layers):continue
            s=combat.make_battle(pool[:1],pool[1:2],rng.randrange(1,2**30),mode="arena",control="auto",
                                 difficulty="hard",scene_condition=scene_condition(scene))
            # Resolve the authored earlier round transitions without modifying
            # the serialized sequence or definitions. Then kill the foe.
            for i,row in enumerate(layers[1:],1):
                if row.get("trigger_round"):
                    s["round"]=row["trigger_round"];rules.round_start(s,combat.log)
                    assert s["encounter"]["layer"]==i
                    continue
                if row.get("false_awakening"):
                    enemy=combat.get(s,"B0");enemy["hp"]=0
                    assert not combat.check_end(s),scene
                    assert s["encounter"]["layer"]==i and enemy["hp"]>0
                    counts["forced_false_awakening_checks"]+=1
            combat.get(s,"B0")["hp"]=0
            assert combat.check_end(s) and s["winner"]=="A"
            assert len([x for x in s["encounter"]["history"] if x["kind"]=="false_awakening"])==sum(bool(x.get("false_awakening")) for x in layers)
            invariants(s)
    out={**counts,"seed":314159,"seconds":round(time.monotonic()-started,2)}
    Path(output).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(out,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--repeat",type=int,default=2);p.add_argument("--output",default="docs/the-dreaming-boss-stress.json")
    a=p.parse_args();run(a.output,a.repeat)
