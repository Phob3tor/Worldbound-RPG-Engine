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
WORLD='neon_divide'
SEED=1192027
DATA={};POOL={};SCENES=[];SYNERGIES=[]
# Roles are authored class IDs, not inferred personality/demographics.
SUPPORT={'digital_analyst','cybernetic_surgeon','implant_engineer','biotechnician','field_medic','robotics_engineer','systems_technician','augmentation_specialist','corporate_negotiator','information_broker','underground_journalist','bioadaptation_specialist','synthetic_philosopher','network_guardian','security_specialist'}
OFFENSE={'street_samurai','urban_mercenary','corporate_enforcer','chrome_brawler','tactical_marksman','bodyguard','drone_commander','neural_operative','signal_hacker','cyber_intelligence_specialist','virtual_duelist','synthetic_controller','signal_disruptor','drone_engineer','urban_nomad'}

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,default=str,separators=(',',':')).encode()).hexdigest()
def stable_battle(s):
    return {k:v for k,v in s.items() if k not in ('started_at','duration')}
def init_pool(profiles_per_class):
    global DATA,POOL,SCENES,SYNERGIES
    rec=get_module(WORLD);assert rec and rec['valid'],rec.get('errors') if rec else WORLD
    DATA=rec['data']
    with module_scope(WORLD,DATA):
        SCENES=list(DATA['encounter_layers'])
        SYNERGIES=synergies.definitions()
        class_ids=sorted(classes());factions=sorted(DATA['factions']['factions']);ability_defs=abilities();rank_defs=ranks();print('Catalog loaded', flush=True)
        compat=matrix(DATA)
        by_class={cl:[(f,sub) for f in factions for sub,legal in (compat[f]['subtypes'] or {None:compat[f]['classes']}).items() if cl in legal] for cl in class_ids}
        rnd=random.Random(SEED);assert all(by_class.values());print('Compatibility matrix resolved', flush=True)
        assert len(set(class_ids)&SUPPORT)>=10 and len(set(class_ids)&OFFENSE)>=5,(class_ids,SUPPORT,OFFENSE)
        for tier,(rank,level) in enumerate([(1,5),(2,20),(3,35),(4,55),(5,85),(6,130)]):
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
                    if v==1 and rank>=2:
                        from ud import implants
                        # Use actual roll/compatibility/slot/capacity interpreter. Select one
                        # bounded installed component from a deterministic candidate stream.
                        cfg=implants.cfg();st=state;plan={};used=0;limit=implants.capacity(st)
                        for k in range(120):
                            if len(plan)>=min(3,rank):break
                            category=list(cfg['categories'])[k%len(cfg['categories'])]
                            item_seed=seed*131+k;quality=min(rank+1,6);f=implants.roll(item_seed,quality,category)
                            if used+f['capacity']>limit:continue
                            available_slots=[x for x in implants.architecture(st) if x not in plan and implants.compatible(st,f,x)]
                            if available_slots:
                                iid=f'audit-{tier}-{i}-{k}';plan[available_slots[0]]=dict(id=iid,seed=item_seed,quality=quality,facts=f,level=min(3,rank),condition=100)
                                used+=f['capacity']
                        if plan:st['implants']=plan;assert implants.active(st)==plan
                    elif v==2 and rank>=2 and state['faction_id'] in ('humans','bioengineered_humans','clones'):
                        from ud import implants
                        state['organic_development']={x['id']:min(3,rank//2) for x in implants.cfg()['organic_paths'][:3]}
                    POOL.setdefault(tier,[]).append({'id':f'{tier}:{i}:{v}','name':f'{fid} {cl}','state':state})
            print('Tier',tier,'profiles:',len(POOL[tier]),flush=True)
        print('Legal profiles:',sum(map(len,POOL.values())), 'factions:',len({c['state']['faction_id'] for v in POOL.values() for c in v}),'classes:',len(class_ids),flush=True)
def simulate_one(left,right,seed,scene,difficulty):
    counters=collections.Counter()
    raw=combat.log
    def log(s,kind,actor=None,target=None,**kw):
        counters[kind]+=1
        if kind=='ability' and str(kw.get('ability','')).startswith('implant_'):counters['implant_ability_use']+=1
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
            assert all(0<=v['current']<=v['max']<=100 for v in u.get('resources',{}).values())
            if 'stability' in u:assert 0<=u['stability']<=100
        # Team support pools must remain bounded, and both sides own independent records.
        q=s.get('team_support')
        if q:assert q['sides']['A'] is not q['sides']['B']
        for side in q['sides'].values() if q else []:
            assert 0<=side['coordination']<=q['config']['coordination_max']
            assert 0<=side['supplies']<=q['config']['supplies_max']
            assert 0<=side['diversity']<=5
            assert all(v>=0 for v in side['progress'].values())
        e=s.get('encounter')
        if e:
            assert 0<=e['stability']<=100
            assert all(len(m['recent'])<=3 for m in e.get('audience_marks',{}).values())
            assert all(v<=3 for v in e['activations'].values())
            assert e['layer']<e['layer_count']<=6
            assert len(e.get('active_rules',[]))<=e.get('max_active',3)
        return s,counters
    finally:combat.log=raw
def worker(i):
    rnd=random.Random(SEED+i*7919);tier=i%6
    # Explicit support-heavy vs offensive paired cases are a separate stratum.
    mix='random'
    size=rnd.choices([1,2,3,4,5],[.73,.19,.055,.02,.005])[0]
    if i%20==0:
        mix='mixed_species_vs_single';size=3
        factions=collections.defaultdict(list)
        for c in POOL[tier]:factions[c['state']['faction_id']].append(c)
        fids=rnd.sample(sorted(factions),size)
        left=[rnd.choice(factions[f]) for f in fids]
        eligible=[v for v in factions.values() if len(v)>=size]
        right=rnd.sample(rnd.choice(eligible),size) if eligible else rnd.sample(POOL[tier],size)
    elif i%10==0:
        mix='support_vs_offense';size=rnd.choice([2,3,4])
        support=[c for c in POOL[tier] if c['state']['archetype'] in SUPPORT]
        offense=[c for c in POOL[tier] if c['state']['archetype'] in OFFENSE]
        left=rnd.sample(support,size);right=rnd.sample(offense,size)
    elif i%10==1:
        mix='support_plus_offense';size=rnd.choice([2,3,4])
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
            outcomes.append({'winner':s['winner'],'mix':mix,'left_win':s['winner']==('A' if parity==0 else 'B'),'rounds':s['round'],'cap_draw':s['winner']=='draw' and s['round']>=s['round_limit'],'actions':actions,'counters':dict(counters),'scene':scene,'size':size,'tier':tier,'classes_A':[c['state']['archetype'] for c in a],'classes_B':[c['state']['archetype'] for c in b],'builds_A':['implanted' if c['state'].get('implants') else 'organic_training' if c['state'].get('organic_development') else 'baseline' for c in a],'builds_B':['implanted' if c['state'].get('implants') else 'organic_training' if c['state'].get('organic_development') else 'baseline' for c in b]})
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
    count=collections.Counter();events=collections.Counter();by_class=collections.defaultdict(collections.Counter);by_build=collections.defaultdict(collections.Counter);by_scene=collections.defaultdict(collections.Counter);by_tier=collections.defaultdict(collections.Counter);by_size=collections.defaultdict(collections.Counter);by_mix=collections.defaultdict(collections.Counter);rounds=[]
    with mp.get_context('fork').Pool(args.workers,initializer=start_worker) as p:
        for i,results in enumerate(p.imap_unordered(worker,range(args.pairs),chunksize=12),1):
            for row in results:
                w=row['winner'];count['fights']+=1;count[w]+=1;count['actions']+=row['actions'];count['cap_draw']+=row['cap_draw'];rounds.append(row['rounds']);events.update(row['counters'])
                by_mix[row['mix']]['draw' if w=='draw' else 'left_win' if row['left_win'] else 'right_win']+=1;by_scene[row['scene']][w]+=1;by_size[str(row['size'])][w]+=1;by_tier[str(row['tier'])][w]+=1
                for side in ('A','B'):
                    for c in row['classes_'+side]:by_class[c]['win' if w==side else 'draw' if w=='draw' else 'loss']+=1
                    for c in row['builds_'+side]:by_build[c]['win' if w==side else 'draw' if w=='draw' else 'loss']+=1
            if i%250==0:print(f'{count["fights"]} actual completed fights, {count["actions"]} actions ({time.monotonic()-t:.1f}s)',flush=True)
    assert count['fights']==args.pairs*2
    report={'seed':SEED,'catalog_hash':digest({'base':opt.mechanic_hash(DATA),**{k:DATA.get(k) for k in ('encounter_layers','neon_identity','equipment','implants')}}),'engine_hash':digest({'base':opt.engine_hash(),'implants':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/implants.py').read_bytes()).hexdigest(),'encounter_rules':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/encounter_rules.py').read_bytes()).hexdigest(),'combat_resources':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/combat_resources.py').read_bytes()).hexdigest(),'team_support':hashlib.sha256((Path(__file__).resolve().parents[1]/'backend/ud/team_support.py').read_bytes()).hexdigest()}),'profiles':sum(map(len,POOL.values())),'implanted_profiles':sum(bool(c['state'].get('implants')) for v in POOL.values() for c in v),'organic_trained_profiles':sum(bool(c['state'].get('organic_development')) for v in POOL.values() for c in v),'round_limit':45,'actual':dict(count),'mean_rounds':sum(rounds)/len(rounds),'events':dict(events),'by_class':dict(by_class),'by_build':dict(by_build),'by_scene':dict(by_scene),'by_size':dict(by_size),'by_tier':dict(by_tier),'by_mix':dict(by_mix),'seconds':round(time.monotonic()-t,2),'worker_count':args.workers,'deterministic_cache_equivalence':True}
    Path(args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('by_class','by_scene','by_size','by_tier','events')},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--profiles-per-class',type=int,default=3);p.add_argument('--pairs',type=int,default=5000);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',default='docs/neon-balance.json');run(p.parse_args())
