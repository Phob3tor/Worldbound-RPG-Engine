"""Actual finite authored engine simulations for performances and city tours."""
import collections,json,random,time,argparse
from pathlib import Path
from ud import carnival_performances as p,expedition_journeys as j
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ranks
WORLD='carnival_of_shadows';SEED=1182027
def run(show_count,tour_count,output):
    started=time.monotonic();rec=get_module(WORLD);assert rec and rec['valid'],rec and rec.get('errors');data=rec['data'];rng=random.Random(SEED)
    with module_scope(WORLD,data):
        pool=[]
        for rank,lv in ((2,18),(5,75)):
            for cl in data['classes']:
                seed=rng.randrange(1,2**30);s=foundation(seed,'custom',{'rank':rank,'archetype':cl['id']});s['level']=min(lv,ranks()[rank]['max_level']);s=finalize(s,local_bio(s))
                pool.append(j.profile_snapshot({'id':str(seed),'name':s['identity']['first_name'],'state':s}))
        print('Actual legal profiles',len(pool),flush=True)
        report={}
        for kind,n,c in [('performances',show_count,p.jc()),('tours',tour_count,j.cfg())]:
            counts=collections.Counter();events=collections.Counter();choices=collections.Counter();metrics=collections.defaultdict(list);audiences=collections.Counter();regions=collections.Counter()
            for i in range(n):
                reg=c['regions'][i%len(c['regions'])];party=rng.sample(pool,1+i%5);seed=rng.randrange(1,2**30);prep=j.recommendation(c,reg,party)
                if i%11==0:prep={k:0 for k in prep};counts['empty_supplies']+=1
                elif i%3==0:prep={k:rng.randrange(v+1) for k,v in prep.items()}
                if kind=='performances':
                    g=j.keyed(p.cfg(),'genres')[reg['id']];slot=rng.choice(p.cfg()['slots'])['id'];tech=[x for x,v in enumerate(party[:-1]) if v['class'] in p.cfg()['technical_classes']]
                    plan={'studio':rng.choice(g['studios']),'slot':slot,'technical':tech,'studio_level':1+i%5}
                    s=p.initial(reg['id'],party,prep,seed,plan)
                else:s=j.initial(c,reg,party,prep,seed)
                replay=json.loads(json.dumps(s)) if i%10==0 else None
                for step in range(len(c['stages'])):
                    e=j.event(s);events[e['id']]+=1;opts=j.available(s)
                    assert len([a for a in opts if a.get('safe')])==1
                    if i%13==0:j.resolve(s,next(a['id'] for a in opts if a.get('safe')))
                    elif i%7==0:j.resolve(s,rng.choice(opts)['id'])
                    else:j.auto_step(s)
                    h=s['history'][-1];choices[h['choice']]+=1;counts['decisions']+=1;counts['safe_choices']+=h['choice'].startswith('safe_');counts['specialist_choices']+=h['choice'].startswith('specialist_');counts['discoveries']+=bool(h['discovery'])
                    assert all(0<=v<=s['resource_max'][k] for k,v in s['supplies'].items()) and sum(s['supplies'].values())<=s['capacity']
                    assert s['revision']==step+1 and s['stage']==step+1 and 0<=s['fatigue']<=12 and 0<=s['progress']<=36 and 0<=s['insight']<=27
                assert s['status'] in ('complete','failed') and not j.available(s)
                if replay:
                    for h in s['history']:j.resolve(replay,h['choice'])
                    assert replay==s;counts['exact_serialized_replays']+=1
                if kind=='performances':
                    r=p.ratings(s);assert set(r['scores'])==set(p.METRICS) and all(0<=v<=100 for v in r['scores'].values())
                    if replay:assert p.ratings(replay)==r
                    audiences[r['audience']]+=1
                    for k,v in {**r['scores'],'overall':r['overall']}.items():metrics[k].append(v)
                counts[s['status']]+=1;counts['terminal']+=1;regions[reg['id']]+=1
                if i%100==99:print(kind,i+1,dict(counts),flush=True)
            report[kind]={**counts,'events':len(events),'event_counts':dict(events),'choice_counts':dict(choices),'regions':dict(regions),'audiences':dict(audiences),'metrics':{k:{'min':min(v),'max':max(v),'mean':round(sum(v)/len(v),2)} for k,v in metrics.items()}}
    result={**report,'profiles':len(pool),'seed':SEED,'seconds':round(time.monotonic()-started,2)}
    Path(output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print({k:{a:b for a,b in v.items() if a not in ('event_counts','choice_counts')} if isinstance(v,dict) else v for k,v in result.items()},flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--performances',type=int,default=1000);a.add_argument('--tours',type=int,default=300);a.add_argument('--output',default='docs/carnival-performance-simulations.json');x=a.parse_args();run(x.performances,x.tours,x.output)
