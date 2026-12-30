"""Additional independent mixed-team comparisons of stubborn balance outliers."""
import argparse,copy,json,random
from collections import Counter,defaultdict
from ud.content import module_scope,read
from ud.module_registry import get_module
from balance_arcane import create,fight

def run():
    rng=random.Random(338123)
    profiles=read('species'); p=list(profiles)
    people=defaultdict(Counter); classes=defaultdict(Counter);rounds=[]
    def report(tbl,a,b,res,round_):
        rounds.append(round_)
        tbl[a]["wins" if res=="left" else "losses" if res=="right" else "draws"]+=1
        tbl[b]["wins" if res=="right" else "losses" if res=="left" else "draws"]+=1
    for i,(a,b) in enumerate([(a,b) for a in ('necromancer','summoner') for b in ('paladin','warlock','monk','berserker','ranger','runemaster')]):
        common=[n for n in p if {a,b}<=set(profiles[n]['allowed_classes'])];group=rng.choice(common)
        others=rng.sample(sorted(set(profiles[group]['allowed_classes'])-{a,b}),2);seed=380000+i*47
        left=[create(seed+13*j,c,group) for j,c in enumerate([a,*others])]
        right=[create(seed+13*j,c,group) for j,c in enumerate([b,*others])]
        for swap in (False,True):report(classes,a,b,*fight(left,right,512000+i,swap))
    print("New class pairs:",json.dumps(classes),flush=True)
    for i,q in enumerate(['humans','orcs','dwarves','dark_elves','high_elves','undead','fae','constructs']):
        common=sorted(set(profiles['goblins']['allowed_classes'])&set(profiles[q]['allowed_classes']));cs=rng.sample(common,3);seed=482000+i*41
        a=[create(seed+13*j,c,'goblins') for j,c in enumerate(cs)];b=[create(seed+13*j,c,q) for j,c in enumerate(cs)]
        for swap in (False,True):report(people,'goblins',q,*fight(a,b,692000+i,swap))
    print("New people pairs:",json.dumps(people),flush=True)
    return dict(trials=len(rounds),classes=classes,people=people,mean_rounds=round(sum(rounds)/len(rounds),2),seed=338123)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='docs/arcane-balance-broad.json');a=p.parse_args()
    rec=get_module('arcane-realms');assert rec['valid']
    with module_scope('arcane-realms',copy.deepcopy(rec['data'])):r=run()
    with open(a.output,'w') as f:json.dump(r,f,indent=2);f.write('\n')
