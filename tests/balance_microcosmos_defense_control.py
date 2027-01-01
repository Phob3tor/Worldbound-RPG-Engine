"""Additional controlled defensive-vs-mixed mirror audit for end-of-round draws.

Only abstract RPG class roles, game points and actual complete engine fights.
No real biological interpretation or optimization.
"""
import collections,copy,json,random,time
from pathlib import Path
from ud.content import module_scope,classes
from ud.module_registry import get_module
from ud.synergies import definitions
from ud import combat
import balance_wild as b
import balance_microcosmos as m
SEED=m.SEED+81
def controlled_pair(plan,tier_,n,mode,rng):
    pool=list(dict.fromkeys(plan.profile_by_tier[tier_]))
    by=collections.defaultdict(list)
    for i in pool:by[b.META[i]['class']].append(i)
    possible=[c for c,ids in by.items() if len(ids)>=2]
    role=lambda c:b.CLASS[c].get('role','')
    defensive=[c for c in possible if role(c) in ('tank','healer')]
    damage=[c for c in possible if role(c)=='damage']
    support=[c for c in possible if role(c) in ('support','controller','debuffer')]
    assert defensive and damage
    if mode=='defensive':
        chosen=rng.sample(defensive,n) if len(defensive)>=n else rng.choices(defensive,k=n)
    elif n==1:chosen=[rng.choice(damage)]
    else:
        chosen=[rng.choice(defensive),rng.choice(damage)]
        if n>2:chosen.append(rng.choice(support or possible))
        chosen+=rng.sample([c for c in possible if c not in chosen],n-len(chosen))
    L=[];R=[]
    for c in chosen:
        options=[i for i in by[c] if i not in L and i not in R] or by[c]
        a,z=rng.sample(options,2) if len(options)>=2 else rng.sample(by[c],2)
        L.append(a);R.append(z)
    return L,R
def run():
    data=copy.deepcopy(get_module(m.WORLD)['data']);b.WORLD_ID=m.WORLD;b.SEED=SEED;b.DATA=data
    b.MECHANIC_FIELDS=tuple(dict.fromkeys((*b.MECHANIC_FIELDS,'development')))
    b.ENGINE_FILES=tuple(dict.fromkeys((*b.ENGINE_FILES,'development','relationships')))
    with module_scope(m.WORLD,data):
        b.CLASS=classes();b.RULES=definitions()
        plan=m.Plan(data,SEED);plan.prebuild();rng=random.Random(SEED)
        b.CONDITIONS={};b.build_battle=m.build_battle
        for size in (1,3,5):
            for t in (plan.tiers[2],plan.tiers[3]):
                for mode in ('defensive','mixed'):
                    for i in range(5):
                        L,R=controlled_pair(plan,t,size,mode,rng)
                        plan.add('defense_control',L,R,None,True,tag=f'{mode}:{size}v{size}:rank{t[0]}:level{t[1]}')
        reps=[plan.pairs[0],plan.pairs[-1]]
        b.audit_equivalence(reps,n=2);b.optimize(True);m.instrument(True)
        start=time.monotonic();details=collections.defaultdict(collections.Counter)
        all_=collections.Counter();rounds=collections.defaultdict(list)
        cap_damage=[];cap_recovery=[]
        for row in plan.pairs:
            for swap in (False,True):
                s=m.build_battle(row,swap,True);combat.simulate(s)
                assert s['status']=='complete' and s['round']<=s['round_limit']
                m.check_summon_bounds(s)
                w=s['winner'];assert w in ('A','B','draw')
                out='draw' if w=='draw' else ('left' if (w=='A')!=swap else 'right')
                tag=row[-1];details[tag][out]+=1;all_[out]+=1;rounds[tag].append(s['round'])
                if w=='draw' and s['round']>=s['round_limit']:
                    details[tag]['round_limit_draw']+=1;damage,recovery=combat.pressure(s)
                    cap_damage.append(damage);cap_recovery.append(recovery)
        n=sum(all_.values());assert n==120
        result={'actual_battles':n,'seed':SEED,'outcomes':all_,'strata':details,'mean_rounds':{k:sum(v)/len(v) for k,v in rounds.items()},
                 'cap_draws':len(cap_damage),'pressure_damage_range':[min(cap_damage),max(cap_damage)] if cap_damage else [],
                 'pressure_recovery_range':[min(cap_recovery),max(cap_recovery)] if cap_recovery else [],
                 'mechanics_sha256':b.mechanic_hash(data),'content_sha256':b.digest(data),'engine_sha256':b.engine_hash(),'elapsed':time.monotonic()-start}
        Path('docs/microcosmos-defense-control.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result,flush=True)
if __name__=='__main__':run()
