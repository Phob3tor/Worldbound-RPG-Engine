"""One thousand deterministic genuine production-engine runs. Uses real
recruited character snapshots and no model, external service, or mock ratings.
Database receipt, profile isolation, and UI tests run separately."""
import argparse,collections,copy,json,random,time
from pathlib import Path
from ud import expedition_journeys as j,production_rules as p
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ranks
SEED=1172027;WORLD='last_broadcast'
def run(n,output):
    started=time.monotonic();rec=get_module(WORLD);assert rec and rec['valid'],rec and rec.get('errors');data=rec['data']
    rng=random.Random(SEED);c=data['expedition_journeys'];counts=collections.Counter();region_stats=collections.defaultdict(collections.Counter);events=collections.Counter();choices=collections.Counter();metrics=collections.defaultdict(list);audiences=collections.Counter()
    with module_scope(WORLD,data):
        pool=[]
        for rank,lv in ((2,18),(5,75)):
            for cl in data['classes']:
                seed=rng.randrange(1,2**30);s=foundation(seed,'custom',{'rank':rank,'archetype':cl['id']});s['level']=min(lv,ranks()[rank]['max_level']);s=finalize(s,local_bio(s))
                pool.append(j.profile_snapshot({'id':str(seed),'name':s['identity']['first_name'],'state':s}))
        print('Actual legal profiles',len(pool),flush=True)
        for i in range(n):
            reg=c['regions'][i%len(c['regions'])];party=rng.sample(pool,1+i%5);seed=rng.randrange(1,2**30)
            g=p.keyed(p.cfg(),'genres')[reg['id']];slot=rng.choice(p.cfg()['slots'])['id'];tech=[x for x,v in enumerate(party[:-1]) if v['class'] in p.cfg()['technical_classes']]
            plan={'studio':rng.choice(g['studios']),'slot':slot,'technical':tech,'studio_level':1+i%5}
            prep=j.recommendation(c,reg,party)
            if i%11==0:prep={k:0 for k in prep};counts['empty_preparation']+=1
            elif i%3==0:prep={k:rng.randrange(v+1) for k,v in prep.items()}
            s=j.initial(c,reg,party,prep,seed,production=plan);t=json.loads(json.dumps(s)) if i%10==0 else None
            for step in range(len(c['stages'])):
                e=j.event(s);events[e['id']]+=1
                assert len([a for a in j.available(s) if a.get('safe')])==1
                if i%13==0:j.resolve(s,next(a['id'] for a in j.available(s) if a.get('safe')))
                elif i%7==0:j.resolve(s,rng.choice(j.available(s))['id'])
                else:j.auto_step(s)
                h=s['history'][-1];choices[h['choice']]+=1;counts['choices']+=1
                counts['safe_choices']+=h['choice'].startswith('safe_');counts['specialist_choices']+=h['choice'].startswith('specialist_')
                counts['discovery_events']+=bool(h['discovery'])
                assert all(0<=v<=s['resource_max'][k] for k,v in s['supplies'].items()) and sum(s['supplies'].values())<=s['capacity']
                assert 0<=s['fatigue']<=12 and 0<=s['progress']<=36 and 0<=s['insight']<=27
                assert s['revision']==step+1 and s['stage']==step+1
            assert s['status'] in ('complete','failed') and not j.available(s)
            r=p.ratings(s);assert set(r['scores'])==set(p.METRICS) and all(0<=v<=100 for v in r['scores'].values())
            audiences[r['audience']]+=1
            for k,v in {**r['scores'],'overall':r['overall']}.items():metrics[k].append(v)
            if t:
                for h in s['history']:j.resolve(t,h['choice'])
                assert t==s and p.ratings(t)==r;counts['exact_serialized_replays']+=1
            counts['terminal']+=1;counts[s['status']]+=1;region_stats[reg['id']][s['status']]+=1
            if i%100==99:print(i+1,dict(counts),flush=True)
    report={**counts,'profiles':len(pool),'distinct_events':len(events),'event_counts':dict(events),'choice_counts':dict(choices),'regions':{k:dict(v) for k,v in region_stats.items()},'audiences':dict(audiences),'metrics':{k:{'min':min(v),'max':max(v),'mean':round(sum(v)/len(v),2)} for k,v in metrics.items()},'seed':SEED,'seconds':round(time.monotonic()-started,2)}
    Path(output).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print({k:v for k,v in report.items() if k not in ('event_counts','choice_counts','regions')},flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--count',type=int,default=1000);a.add_argument('--output',default='docs/last-broadcast-production-simulations.json');p1=a.parse_args();run(p1.count,p1.output)
