"""Additional true-engine tests of finite rule/phase transitions and replay."""
from __future__ import annotations
import argparse,collections,copy,json,random,time
from pathlib import Path
from ud import combat,encounter_rules as er
from ud.content import module_scope
from ud.world_rules import scene_condition
import balance_dreaming as audit

def replay(state):
    s=json.loads(json.dumps(state))
    for _ in range(10):
        if s['status']=='active':combat.ai(s)
    q=json.loads(json.dumps(s))
    combat.simulate(s);combat.simulate(q)
    assert audit.digest(audit.stable_battle(s))==audit.digest(audit.stable_battle(q))
    return s

def stress_pool():
    # The independent ordinary benchmark already builds every subtype/tier.
    # This targeted run uses two legal, distinct variants of each existence
    # form per tested tier; keeps the same real engine and mechanic coverage.
    from ud.module_registry import get_module
    from ud.rpg import foundation,finalize,local_bio,ability_available,slots
    from ud.compatibility import candidates,state_class_allowed
    from ud.content import ranks,abilities
    from ud import synergies
    rec=get_module(audit.WORLD)
    assert rec and rec["valid"],rec.get("errors") if rec else audit.WORLD
    audit.DATA=rec["data"]
    rng=random.Random(audit.SEED+77)
    with module_scope(audit.WORLD,audit.DATA):
        audit.SYNERGIES=synergies.definitions()
        for tier,(rank,level) in enumerate([(1,5),(3,25),(4,50)]):
            for fid,profile in audit.DATA["species"].items():
                for v in range(2):
                    sub=profile["subtypes"][(tier*2+v)%len(profile["subtypes"])]["id"]
                    choices=sorted(candidates(fid,sub,data=audit.DATA))
                    class_id=choices[(tier+v)%len(choices)]
                    seed=rng.randrange(1,2**30)
                    state=foundation(seed,"custom",{"rank":rank,"archetype":class_id,"faction_id":fid,"subtype":sub})
                    state["level"]=min(level,ranks()[rank]["max_level"])
                    state=finalize(state,local_bio(state))
                    assert state_class_allowed(state) and state["loadout"]
                    legal=[a for a in abilities().values() if a.get("category")!="passive" and not a.get("summon_only") and ability_available(state,a,False)]
                    if rank>=3:
                        selected=rng.sample(legal,k=min(slots(state)[0],len(legal)))
                        state["loadout"]=[a["id"] for a in selected]
                        for a in selected:state["abilities"][a["id"]]=1
                    audit.POOL.setdefault(tier,[]).append({"id":f"{tier}:{fid}:{v}","name":f"{sub} {class_id}","state":state})
        print("Stress legal profiles:",sum(map(len,audit.POOL.values())),flush=True)
def run(n,output):
    stress_pool()
    audit.start_worker()
    rng=random.Random(audit.SEED+77);counts=collections.Counter();t=time.monotonic()
    with module_scope(audit.WORLD,audit.DATA):
        raw=audit.DATA['combat_rules']['encounter'];all_rules=[r['id'] for r in raw['rules']]
        layers=audit.DATA.get('encounter_layers',{});scenes=[k for k,v in layers.items() if len(v)>1]
        assert scenes and len(all_rules)>=10
        for i in range(n):
            scene=scenes[i%len(scenes)];seed=rng.randrange(1,2**30)
            # Uneven teams allow stage transitions to be exercised, even on hard.
            left=rng.sample(audit.POOL[2 if i%2 else 1],2);right=rng.sample(audit.POOL[1 if i%2 else 0],1)
            setup={'scene':scene,'stability':i%101,'rules':rng.sample(all_rules,k=raw.get('max_active',2))}
            s=combat.make_battle(left,right,seed,control='auto',difficulty='hard',max_rounds=45,scene_condition=scene_condition(scene),encounter_setup=setup)
            assert s['encounter']['stability']==setup['stability']
            if i%8==0:finished=replay(s);counts['serialized_replays']+=1
            else:finished=combat.simulate(s)
            e=finished['encounter'];assert finished['status']=='complete'
            assert finished['round']<=finished['round_limit']+1
            assert e['layer']<e['layer_count']<=raw.get('max_layers',6)
            assert 0<=e['stability']<=100 and len(e['active_rules'])<=e['max_active']
            assert all(v<=3 for v in e['activations'].values())
            for rule in e['active_rules']:
                assert 1<=rule['remaining']<=4
                for other in e['active_rules']:
                    assert other['id'] not in e['definitions'][rule['id']].get('conflicts',[])
            for u in finished['units']:
                assert 0<=u['hp']<=u['max_hp']
                assert all(0<=v['current']<=v['max']<=20 for v in u.get('resources',{}).values())
            counts['fights']+=1;counts['layer_advances']+=e['layer'];counts['rule_activations']+=sum(e['activations'].values())
            counts['false_awakenings_logged']+=sum(x['kind']=='false_awakening' for x in e['history'])
            counts['rounds']+=finished['round'];counts['winner_'+finished['winner']]+=1
            if (i+1)%50==0:print(dict(counts),flush=True)
        for rid in all_rules:
            scene=scenes[0]
            s=combat.make_battle(audit.POOL[1][:1],audit.POOL[1][1:2],rng.randrange(1,2**30),encounter_setup={'scene':scene,'stability':1,'rules':[rid]})
            er.activate(s,rid,combat.log)
            for x in all_rules:er.activate(s,x,combat.log)
            assert len(s['encounter']['active_rules'])<=raw['max_active']
            for r in s['encounter']['active_rules']:
                for q in s['encounter']['active_rules']:
                    assert q['id'] not in s['encounter']['definitions'][r['id']].get('conflicts',[])
            for t_ in range(2,8):s['round']=t_;er.round_start(s,combat.log)
            assert all(x['remaining']>0 for x in s['encounter']['active_rules'])
            counts['direct_rule_conflict_stress']+=1
    d={**counts,'seed':audit.SEED+77,'profiles':sum(map(len,audit.POOL.values())),'seconds':round(time.monotonic()-t,2)}
    Path(output).write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(d)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--count',type=int,default=300);p.add_argument('--output',default='docs/the-dreaming-encounter-stress.json');a=p.parse_args();run(a.count,a.output)
