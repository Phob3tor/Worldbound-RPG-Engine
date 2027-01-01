"""Actual deterministic RPG engine audit. 5,000 mirrored matchups = 10,000 fights.
No inferred results: count only completed engine states; separate optional phase stress.
"""
from __future__ import annotations
import argparse, collections, copy, hashlib, json, multiprocessing as mp, random, time
from pathlib import Path
from ud import combat, synergies
from ud.content import module_scope, ranks, classes, abilities
from ud.compatibility import candidates, state_class_allowed
from ud.rpg import foundation, finalize, local_bio, ability_available, slots
from ud.module_registry import get_module
from ud.world_rules import scene_condition
import balance_wild as opt
WORLD='the-dreaming'
SEED=1112027
DATA={};POOL={};SCENES=[];SYNERGIES=[]
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,default=str,separators=(',',':')).encode()).hexdigest()
def stable_battle(s):
    return {k:v for k,v in s.items() if k not in ('started_at','duration')}
def init_pool():
    global DATA,POOL,SCENES,SYNERGIES
    rec=get_module(WORLD);assert rec and rec['valid'],rec.get('errors') if rec else WORLD
    DATA=rec['data']
    with module_scope(WORLD,DATA):
        SCENES=list(DATA['prompts']['catalog']['scenes'])
        SYNERGIES=synergies.definitions()
        rows=[(f,s['id'],sorted(candidates(f,s['id'],data=DATA))) for f,p in DATA['species'].items() for s in p['subtypes']]
        rnd=random.Random(SEED);assert all(c for f,s,c in rows)
        for tier,(rank,level) in enumerate([(1,5),(3,25),(4,50),(6,85)]):
            for i,(f,sub,allowed) in enumerate(rows):
                for v in range(2):
                    cl=allowed[(i+v+tier*2)%len(allowed)]
                    seed=rnd.randrange(1,2**30)
                    state=foundation(seed,'custom',{'faction_id':f,'subtype':sub,'archetype':cl,'rank':rank})
                    state['level']=min(level,ranks()[rank]['max_level'])
                    state=finalize(state,local_bio(state))
                    assert state_class_allowed(state) and state['loadout'],(f,sub,cl)
                    assert all(ability_available(state,abilities()[x],False) for x in state['loadout']+state['passives'])
                    # Exercise mid/high level character skills. Every equipped action
                    # passes actual class, rank, level and species gates.
                    legal=[a for a in abilities().values() if a.get('category')!='passive' and not a.get('summon_only') and ability_available(state,a,False)]
                    if legal and rank>=3:
                        selected=rnd.sample(legal,k=min(slots(state)[0],len(legal)))
                        state['loadout']=[a['id'] for a in selected]
                        for a in selected:state['abilities'][a['id']]=1
                    POOL.setdefault(tier,[]).append({'id':f'{tier}:{i}:{v}','name':f'{sub} {cl}','state':state})
        print('Legal profiles:',sum(map(len,POOL.values())), 'subtypes:',len(rows),'classes:',len({c['state']['archetype'] for v in POOL.values() for c in v}),flush=True)
def simulate_one(left,right,seed,scene,difficulty):
    counters=collections.Counter()
    raw=combat.log
    def log(s,kind,actor=None,target=None,**kw):
        counters[kind]+=1
        return raw(s,kind,actor,target,**kw)
    combat.log=log
    try:
        s=combat.make_battle(left,right,seed,control='auto',difficulty=difficulty,max_rounds=45,scene_condition=scene_condition(scene),synergy_rules=SYNERGIES)
        combat.simulate(s)
        assert s['status']=='complete',(seed,s['round'],s['status'])
        assert s['winner'] in ('A','B','draw'),(seed,s['winner'])
        assert s['round']<=s['round_limit']+1,(seed,s['round'])
        for u in s['units']:
            assert 0<=u['hp']<=u['max_hp']
            assert all(0<=v['current']<=v['max']<=20 for v in u.get('resources',{}).values())
            if 'stability' in u:assert 0<=u['stability']<=100
        e=s.get('encounter')
        if e:
            assert 0<=e['stability']<=100
            assert len(e.get('active_rules',[]))<=e.get('max_active',3)
        return s,counters
    finally:combat.log=raw
def worker(i):
    rnd=random.Random(SEED+i*7919);tier=i%4
    size=rnd.choices([1,2,3,4,5],[.32,.37,.22,.07,.02])[0]
    left=rnd.sample(POOL[tier],size);right=rnd.sample(POOL[tier],size)
    scene=SCENES[i%len(SCENES)];difficulty=('normal','hard','expert','normal')[i%4];seed=rnd.randrange(1,2**30)
    outcomes=[]
    with module_scope(WORLD,DATA):
        for a,b in [(left,right),(right,left)]:
            s,counters=simulate_one(a,b,seed,scene,difficulty)
            actions=sum(sum(u.get('record',{}).get('uses',{}).values()) for u in s['units'])
            # count the server's actual action log event if phase snapshots are present.
            actions=max(actions,counters.get('action',0))
            outcomes.append({'winner':s['winner'],'rounds':s['round'],'cap_draw':s['winner']=='draw' and s['round']>=s['round_limit'],'actions':actions,'counters':dict(counters),'scene':scene,'size':size,'tier':tier,'classes_A':[c['state']['archetype'] for c in a],'classes_B':[c['state']['archetype'] for c in b]})
    return outcomes
def start_worker():
    # Pure per-AI-decision cache and deep-copied exact initial unit snapshots.
    combat.ranked_actions=opt.cached_ranked
    combat.make_unit=opt.cached_unit
def run(args):
    init_pool()
    t=time.monotonic()
    # Check that optimization and serialized reload reproduce actual state
    # (wall-clock fields intentionally excluded).
    with module_scope(WORLD,DATA):
        left,right=POOL[1][:2],POOL[1][2:4]
        s,_=simulate_one(left,right,SEED,SCENES[0],'hard')
        start_worker()
        q,_=simulate_one(left,right,SEED,SCENES[0],'hard')
        assert digest(stable_battle(s))==digest(stable_battle(q))
        q2,_=simulate_one(left,right,SEED,SCENES[0],'hard')
        assert digest(stable_battle(q))==digest(stable_battle(q2))
        combat.ranked_actions=opt._RAW_RANKED
        combat.make_unit=opt._RAW_UNIT
        opt._UNIT_CACHE.clear()
    count=collections.Counter();events=collections.Counter();by_class=collections.defaultdict(collections.Counter);by_scene=collections.defaultdict(collections.Counter);by_tier=collections.defaultdict(collections.Counter);by_size=collections.defaultdict(collections.Counter);rounds=[]
    with mp.get_context('fork').Pool(args.workers,initializer=start_worker) as p:
        for i,results in enumerate(p.imap_unordered(worker,range(args.pairs),chunksize=12),1):
            for row in results:
                w=row['winner'];count['fights']+=1;count[w]+=1;count['actions']+=row['actions'];count['cap_draw']+=row['cap_draw'];rounds.append(row['rounds']);events.update(row['counters'])
                by_scene[row['scene']][w]+=1;by_size[str(row['size'])][w]+=1;by_tier[str(row['tier'])][w]+=1
                for side in ('A','B'):
                    for c in row['classes_'+side]:by_class[c]['win' if w==side else 'draw' if w=='draw' else 'loss']+=1
            if i%250==0:print(f'{count["fights"]} actual completed fights, {count["actions"]} actions ({time.monotonic()-t:.1f}s)',flush=True)
    assert count['fights']==args.pairs*2
    report={'seed':SEED,'catalog_hash':digest(DATA),'engine_hash':digest({'base':opt.engine_hash(),'encounter_rules':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/encounter_rules.py').read_bytes()).hexdigest()}),'profiles':sum(map(len,POOL.values())),'round_limit':45,'actual':dict(count),'mean_rounds':sum(rounds)/len(rounds),'events':dict(events),'by_class':dict(by_class),'by_scene':dict(by_scene),'by_size':dict(by_size),'by_tier':dict(by_tier),'seconds':round(time.monotonic()-t,2),'worker_count':args.workers,'deterministic_cache_equivalence':True}
    Path(args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('by_class','by_scene','by_size','by_tier','events')},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--pairs',type=int,default=5000);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',default='docs/the-dreaming-balance.json');run(p.parse_args())
