"""Supplemental 200 matched-size/class actual-engine flight comparisons."""
import collections,copy,json,time
from pathlib import Path
from ud.content import module_scope,classes
from ud.module_registry import get_module
from ud.world_rules import scene_condition
from ud.synergies import definitions
import balance_wild as b
def run():
    data=copy.deepcopy(get_module(b.WORLD)['data']);b.DATA=data
    with module_scope(b.WORLD,data):
        b.CLASS=classes();b.RULES=definitions()
        p=b.Plan(data,b.SEED+41);fly=[r for r in p.rows if b.isflight(r)];ground=[r for r in p.rows if not b.isflight(r)]
        sizes=sorted(set(r['size'] for r in fly)&set(r['size'] for r in ground))
        for i in range(100):
            size=sizes[i%len(sizes)]
            a,c,cls=p.shared_class_pair([r for r in fly if r['size']==size],[r for r in ground if r['size']==size])
            rank,level=p.tiers[i%4];left=p.create(a,cls,rank,level,i%5);right=p.create(c,cls,rank,level,i%5)
            common=sorted(set(a['habitat'])&set(c['habitat']))
            scene=None
            if common and i%4==0:scene=p.r.choice(data['anatomy']['habitats'][p.r.choice(common)]['scene_ids'])
            p.add('flight_size_matched',(left,),(right,),scene,tag=size+':'+cls)
        b.CONDITIONS={s:scene_condition(s) for s in p.scenes}
        b.audit_equivalence(p.pairs,n=4)
        b.optimize(True)
        start=time.monotonic();all_=collections.Counter();by_size=collections.defaultdict(collections.Counter);by_class=collections.defaultdict(collections.Counter);rounds=[];cap_draws=0
        for row in p.pairs:
            for r in b.worker(row):
                all_[r['winner']]+=1;size,cls=row[-1].split(':',1)
                by_size[size][r['winner']]+=1;by_class[cls][r['winner']]+=1;rounds.append(r['round']);cap_draws+=int(r['round_limit_draw'])
        out={'actual_battles':sum(all_.values()),'seed':b.SEED+41,'outcomes':all_,'size':by_size,'classes':by_class,'round_limit_draws':cap_draws,'mean_rounds':sum(rounds)/len(rounds),'mechanics_sha256':b.mechanic_hash(data),'content_sha256':b.digest(data),'elapsed':time.monotonic()-start}
        assert out['actual_battles']==200
        Path('docs/wild-dominion-flight-control.json').write_text(json.dumps(out,indent=2)+'\n')
        print(out,flush=True)
if __name__=='__main__':run()
