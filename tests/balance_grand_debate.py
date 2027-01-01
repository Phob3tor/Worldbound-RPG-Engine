"""Actual deterministic RPG engine audit. 5,000 mirrored matchups = 10,000 fights.
No inferred results: count only completed engine states; separate optional phase stress.
"""
from __future__ import annotations
import argparse, collections, copy, hashlib, json, multiprocessing as mp, random, time
from pathlib import Path
from ud import combat, synergies
from ud.content import module_scope, ranks, classes, abilities
from ud.compatibility import matrix, state_class_allowed
from ud.rpg import foundation, finalize, local_bio, ability_available, slots
from ud.module_registry import get_module
from ud.world_rules import scene_condition
import balance_wild as opt
WORLD='the-grand-debate'
SEED=1142027
DATA={};POOL={};SCENES=[];SYNERGIES=[]
# Roles are authored class IDs, not inferred personality/demographics.
SUPPORT={'ethicist','historian','mediator','teacher','mentor','scholar','poet','archivist','political_philosopher','contemplative','interdisciplinary_scholar','skeptic','dialectician','questioner'}
OFFENSE={'logician','rhetorician','mathematician','geometer','metaphysician','orator','free_thinker','analogy_master'}

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,default=str,separators=(',',':')).encode()).hexdigest()
def stable_battle(s):
    return {k:v for k,v in s.items() if k not in ('started_at','duration')}
def init_pool(profiles_per_class):
    global DATA,POOL,SCENES,SYNERGIES
    rec=get_module(WORLD);assert rec and rec['valid'],rec.get('errors') if rec else WORLD
    DATA=rec['data']
    with module_scope(WORLD,DATA):
        SCENES=list(DATA['prompts']['catalog']['scenes'])
        SYNERGIES=synergies.definitions()
        class_ids=sorted(classes());factions=sorted(DATA['factions']['factions']);ability_defs=abilities();rank_defs=ranks();print('Catalog loaded', flush=True)
        compat=matrix(DATA)
        by_class={cl:[(f,sub) for f in factions for sub,legal in (compat[f]['subtypes'] or {None:compat[f]['classes']}).items() if cl in legal] for cl in class_ids}
        rnd=random.Random(SEED);assert all(by_class.values());print('Compatibility matrix resolved', flush=True)
        assert len(set(class_ids)&SUPPORT)>=10 and len(set(class_ids)&OFFENSE)>=5,(class_ids,SUPPORT,OFFENSE)
        for tier,(rank,level) in enumerate([(1,5),(3,25),(4,50),(6,130)]):
            for i,cl in enumerate(class_ids):
                allowed=by_class[cl]
                for v in range(profiles_per_class):
                    fid,sub=allowed[(i*89+v*37+tier*17)%len(allowed)]
                    seed=rnd.randrange(1,2**30)
                    state=foundation(seed,'custom',{'faction_id':fid,'archetype':cl,'rank':rank, **({'subtype':sub} if sub else {})})
                    state['level']=min(level,rank_defs[rank]['max_level'])
                    state=finalize(state,local_bio(state))
                    assert state_class_allowed(state) and state['loadout'],(fid,cl)
                    assert all(ability_available(state,ability_defs[x],False) for x in state['loadout']+state['passives'])
                    legal=[a for a in ability_defs.values() if (not a.get('classes') or cl in a['classes']) and a.get('category')!='passive' and not a.get('summon_only') and ability_available(state,a,False)]
                    if legal and rank>=3:
                        selected=rnd.sample(legal,k=min(slots(state)[0],len(legal)))
                        state['loadout']=[a['id'] for a in selected]
                        for a in selected:state['abilities'][a['id']]=1
                    POOL.setdefault(tier,[]).append({'id':f'{tier}:{i}:{v}','name':f'{fid} {cl}','state':state})
            print('Tier',tier,'profiles:',len(POOL[tier]),flush=True)
        print('Legal profiles:',sum(map(len,POOL.values())), 'factions:',len({c['state']['faction_id'] for v in POOL.values() for c in v}),'classes:',len(class_ids),flush=True)
def simulate_one(left,right,seed,scene,difficulty):
    counters=collections.Counter()
    raw=combat.log
    def log(s,kind,actor=None,target=None,**kw):
        counters[kind]+=1
        return raw(s,kind,actor,target,**kw)
    combat.log=log
    try:
        topics=DATA['combat_rules']['debate']['topics'];topic=topics[seed%len(topics)]['id']
        s=combat.make_battle(left,right,seed,control='auto',difficulty=difficulty,max_rounds=45,scene_condition=scene_condition(scene),synergy_rules=SYNERGIES,debate_setup={'topic':topic,'format':'public','cooperative':False})
        combat.simulate(s)
        assert s['status']=='complete',(seed,s['round'],s['status'])
        assert s['winner'] in ('A','B','draw'),(seed,s['winner'])
        assert s['round']<=s['round_limit']+1,(seed,s['round'])
        for u in s['units']:
            assert 0<=u['hp']<=u['max_hp']
            assert all(0<=v['current']<=v['max']<=20 for v in u.get('resources',{}).values())
            if 'stability' in u:assert 0<=u['stability']<=100
        from ud import debate
        q=s.get('debate');assert q is not None, 'Debate state missing'
        cfg=q['config'];assert 0<=q['shared']<=cfg.get('shared_max',20)
        assert q['resolution'] in ('shared_understanding','concession','unresolved')
        for side in ('A','B'):
            row=q['sides'][side]
            assert 0<=row['audience']<=cfg.get('audience_max',20)
            assert 0<=row['completed']<=8 and len(row['history'])==row['completed']
            assert 0<=row['identified']<=8 and 0<=row['corrected']<=8
            assert 0<=q['contributions'][side]<=cfg.get('shared_max',20)
            for chain in row['history']:
                stages=[x['id'] for x in debate.definition(s,chain)['stages']]
                assert [x['stage'] for x in chain['parts']]==stages
                assert not chain.get('flaw')
            if row['chain']:
                chain=row['chain'];stages=[x['id'] for x in debate.definition(s,chain)['stages']]
                assert [x['stage'] for x in chain['parts']]==stages[:chain['stage']]
        counters['resolution_'+q['resolution']]+=1
        e=s.get('encounter')
        if e:
            assert 0<=e['stability']<=100
            assert len(e.get('active_rules',[]))<=e.get('max_active',3)
        return s,counters
    finally:combat.log=raw
def worker(i):
    rnd=random.Random(SEED+i*7919);tier=i%4
    # Explicit support-heavy vs offensive paired cases are a separate stratum.
    mix='random'
    size=rnd.choices([1,2,3,4,5],[.60,.25,.10,.03,.02])[0]
    if i%20==0:
        mix='stoic_skeptic_teacher';size=3
        choose=lambda fn: [c for c in POOL[tier] if fn(c['state'])]
        left=[rnd.choice(choose(lambda c:c['faction_id']=='stoics')),rnd.choice(choose(lambda c:c['faction_id']=='skeptics')),rnd.choice(choose(lambda c:c['archetype']=='teacher'))]
        # Distinct recruited IDs (one character cannot occupy two slots).
        if len({c['id'] for c in left})<3:left=rnd.sample(choose(lambda c:c['archetype'] in SUPPORT),3)
        right=rnd.sample(choose(lambda c:c['archetype'] in OFFENSE),size)
    elif i%10==0:
        mix='support_vs_offense';size=rnd.choice([3,4,5])
        support=[c for c in POOL[tier] if c['state']['archetype'] in SUPPORT]
        offense=[c for c in POOL[tier] if c['state']['archetype'] in OFFENSE]
        left=rnd.sample(support,size);right=rnd.sample(offense,size)
    elif i%10==1:
        mix='support_plus_offense';size=rnd.choice([3,4,5])
        support=[c for c in POOL[tier] if c['state']['archetype'] in SUPPORT]
        offense=[c for c in POOL[tier] if c['state']['archetype'] in OFFENSE]
        left=rnd.sample(support,size-1)+rnd.sample(offense,1);right=rnd.sample(POOL[tier],size)
    else:left=rnd.sample(POOL[tier],size);right=rnd.sample(POOL[tier],size)
    scene=SCENES[i%len(SCENES)];difficulty=('normal','hard','expert','normal')[i%4];seed=rnd.randrange(1,2**30)
    outcomes=[]
    with module_scope(WORLD,DATA):
        for parity,(a,b) in enumerate([(left,right),(right,left)]):
            s,counters=simulate_one(a,b,seed,scene,difficulty)
            actions=sum(sum(u.get('record',{}).get('uses',{}).values()) for u in s['units'])
            # count the server's actual action log event if phase snapshots are present.
            actions=max(actions,counters.get('action',0))
            outcomes.append({'winner':s['winner'],'mix':mix,'left_win':s['winner']==('A' if parity==0 else 'B'),'rounds':s['round'],'cap_draw':s['winner']=='draw' and s['round']>=s['round_limit'],'actions':actions,'counters':dict(counters),'scene':scene,'size':size,'tier':tier,'classes_A':[c['state']['archetype'] for c in a],'classes_B':[c['state']['archetype'] for c in b]})
    return outcomes
def start_worker():
    # Pure per-AI-decision cache and deep-copied exact initial unit snapshots.
    combat.ranked_actions=opt.cached_ranked
    combat.make_unit=opt.cached_unit
def run(args):
    init_pool(args.profiles_per_class)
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
    count=collections.Counter();events=collections.Counter();by_class=collections.defaultdict(collections.Counter);by_scene=collections.defaultdict(collections.Counter);by_tier=collections.defaultdict(collections.Counter);by_size=collections.defaultdict(collections.Counter);by_mix=collections.defaultdict(collections.Counter);rounds=[]
    with mp.get_context('fork').Pool(args.workers,initializer=start_worker) as p:
        for i,results in enumerate(p.imap_unordered(worker,range(args.pairs),chunksize=12),1):
            for row in results:
                w=row['winner'];count['fights']+=1;count[w]+=1;count['actions']+=row['actions'];count['cap_draw']+=row['cap_draw'];rounds.append(row['rounds']);events.update(row['counters'])
                by_mix[row['mix']]['draw' if w=='draw' else 'left_win' if row['left_win'] else 'right_win']+=1;by_scene[row['scene']][w]+=1;by_size[str(row['size'])][w]+=1;by_tier[str(row['tier'])][w]+=1
                for side in ('A','B'):
                    for c in row['classes_'+side]:by_class[c]['win' if w==side else 'draw' if w=='draw' else 'loss']+=1
            if i%250==0:print(f'{count["fights"]} actual completed fights, {count["actions"]} actions ({time.monotonic()-t:.1f}s)',flush=True)
    assert count['fights']==args.pairs*2
    report={'seed':SEED,'catalog_hash':digest(DATA),'engine_hash':digest({'base':opt.engine_hash(),'encounter_rules':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/encounter_rules.py').read_bytes()).hexdigest(),'debate':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/debate.py').read_bytes()).hexdigest()}),'profiles':sum(map(len,POOL.values())),'round_limit':45,'actual':dict(count),'mean_rounds':sum(rounds)/len(rounds),'events':dict(events),'by_class':dict(by_class),'by_scene':dict(by_scene),'by_size':dict(by_size),'by_tier':dict(by_tier),'by_mix':dict(by_mix),'seconds':round(time.monotonic()-t,2),'worker_count':args.workers,'deterministic_cache_equivalence':True}
    Path(args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('by_class','by_scene','by_size','by_tier','events')},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--profiles-per-class',type=int,default=4);p.add_argument('--pairs',type=int,default=5000);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',default='docs/grand-debate-balance.json');run(p.parse_args())
