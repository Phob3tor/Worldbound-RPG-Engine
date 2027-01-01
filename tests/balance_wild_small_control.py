"""Supplemental 80 actual developed mythic dog-vs-elephant mirrored battles."""
import collections,copy,json,time
from pathlib import Path
from ud.content import module_scope,classes,ranks
from ud.module_registry import get_module
from ud.synergies import definitions
import balance_wild as b
def run():
    data=copy.deepcopy(get_module(b.WORLD)['data']);b.DATA=data
    with module_scope(b.WORLD,data):
        b.CLASS=classes();b.RULES=definitions()
        p=b.Plan(data,b.SEED+43);ele=next(r for r in p.rows if 'african_bush_elephant' in r['subtype'])
        rank=6;level=ranks()[6]['max_level']
        for breed in ('beagle','jack_russell'):
            dog=next(r for r in p.rows if breed in r['subtype']);common=sorted(set(dog['classes'])&set(ele['classes']))
            assert common
            for i in range(20):
                cls=common[i%len(common)]
                a=p.create(dog,cls,rank,level,i%3,True);c=p.create(ele,cls,rank,level,i%3,True)
                p.add('developed_dog_vs_elephant',(a,),(c,),tag=breed+':'+cls)
        b.audit_equivalence(p.pairs,n=4);b.optimize(True)
        start=time.monotonic();scores=collections.defaultdict(collections.Counter);per_class=collections.defaultdict(collections.Counter);rounds=[];cap_draws=0
        for row in p.pairs:
            for r in b.worker(row):
                breed,cls=row[-1].split(':',1)
                scores[breed][r['winner']]+=1;per_class[row[-1]][r['winner']]+=1
                rounds.append(r['round']);cap_draws+=int(r['round_limit_draw'])
        out={'actual_battles':sum(sum(v.values()) for v in scores.values()),'seed':b.SEED+43,'level':level,'outcomes':scores,'per_class':per_class,
             'round_limit_draws':cap_draws,'mean_rounds':sum(rounds)/len(rounds),'mechanics_sha256':b.mechanic_hash(data),'content_sha256':b.digest(data),
             'gear_count_range':[min(m['gear_count'] for m in b.META),max(m['gear_count'] for m in b.META)],
             'talent_ranks_range':[min(m['talent_ranks'] for m in b.META),max(m['talent_ranks'] for m in b.META)],'elapsed':time.monotonic()-start}
        assert out['actual_battles']==80
        Path('docs/wild-dominion-small-control.json').write_text(json.dumps(out,indent=2)+'\n')
        print(out,flush=True)
if __name__=='__main__':run()
