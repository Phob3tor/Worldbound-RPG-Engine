"""Reproducible, representative balance audit, not a proof of universal balance.
Run from a release checkout: PYTHONPATH=backend python tests/balance_v17.py --samples 24.
Use the same script and number of trials with a v1.6 archive for comparison.
"""
import argparse,json,statistics
from collections import Counter
from ud.rpg import foundation,finalize,local_bio,learn_abilities,stats
from ud.gear_rules import roll_gear,equipment_snapshot,SLOTS,enhanced_bonuses
from ud.combat import make_battle,simulate

MIXED=('brawler','bodyguard','marksman','medic','mastermind')
OFFENSE=('brawler','enforcer','marksman','infiltrator','saboteur')

def team(seed,rank,level,roles=MIXED,gear=False,training=0):
    out=[]
    for i,cl in enumerate(roles):
        x=foundation(seed+i,'custom',{'rank':rank,'archetype':cl});x['level']=level
        x=finalize(x,local_bio(x));learn_abilities(x)
        if training:
            for k in ('strength','dexterity','intelligence','vitality','endurance','agility','perception','willpower'):
                x['training'][k]=training
        if gear:
            for j,slot in enumerate(SLOTS):
                # Choose a legitimate rolled item usable at that level/rank, with
                # two legal enhancements. Never insert custom stats.
                for offset in range(100):
                    item=roll_gear(seed*100+i*1000+j*101+offset,rank,level,'normal',force_slot=slot)
                    if item['rank']<=rank and item['rarity']>=3:break
                assert item['rank']<=rank
                item['id']=f'{seed}-{i}-{j}';item['upgrade_level']=2
                item['bonuses']=enhanced_bonuses(item['base_bonuses'],2)
                x['equipment'][slot]=equipment_snapshot(item)
        out.append({'id':f'{seed}-{i}','name':cl,'state':x})
    return out

def trial(a,b,seed,swap=False):
    # Mirror sides to neutralize ties, initiative-ID bias and asymmetric AI.
    left,right=(b,a) if swap else (a,b)
    form={side:{c['id']:('front' if c['state']['archetype']=='bodyguard' else 'back' if c['state']['archetype']=='medic' else 'mid') for c in t} for side,t in [('A',left),('B',right)]}
    s=make_battle(left,right,seed,difficulty='hard',formations=form,control='ai')
    simulate(s)
    assert s['status']=='complete' and all(0<=u['hp']<=u['max_hp'] for u in s['units'])
    win=s['winner'];return ('draw' if win=='draw' else 'left' if (win=='A')!=swap else 'right',s['round'])

def audit(samples):
    scenarios=[
        ('equal_rank_equal_roles',4,60,MIXED,False,0,4,60,MIXED,False,0),
        ('rank4_vs_rank6_same_level',4,60,MIXED,False,0,6,60,MIXED,False,0),
        ('rank4_invested_vs_rank6_uninvested',4,60,MIXED,True,5,6,60,OFFENSE,False,0),
        ('balanced_vs_offense_only',4,60,MIXED,False,0,4,60,OFFENSE,False,0),
        ('rank4_cap_vs_rank6_cap',4,75,MIXED,True,5,6,150,MIXED,False,0),
        ('starter_5_vs_small_early_team',1,1,MIXED,False,0,1,1,OFFENSE[:2],False,0),
    ]
    result={}
    for label,ar,al,ac,ag,at,br,bl,bc,bg,bt in scenarios:
        outcomes=Counter();rounds=[];powers=[]
        for n in range(samples):
            a=team(101000+n*32,ar,al,ac,ag,at);b=team(503000+n*32,br,bl,bc,bg,bt)
            powers.append((sum(stats(c['state'])['power'] for c in a),sum(stats(c['state'])['power'] for c in b)))
            outcome,r=trial(a,b,808000+n,n%2==1);outcomes[outcome]+=1;rounds.append(r)
        result[label]={'trials':samples,'left_wins':outcomes['left'],'right_wins':outcomes['right'],'draws':outcomes['draw'],'mean_rounds':round(statistics.mean(rounds),2),'mean_power':[round(statistics.mean(p[i] for p in powers),1) for i in range(2)]}
        print(label,result[label],flush=True)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=24);p.add_argument('--output');args=p.parse_args();r=audit(args.samples)
    if args.output:open(args.output,'w').write(json.dumps(r,indent=2)+'\n')
