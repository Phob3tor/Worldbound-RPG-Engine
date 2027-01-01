"""Actual paired same-profile implant vs trained organic comparisons.
Fixture components use the real deterministic roll/compatibility/capacity interpreter;
no account rows, no rewards and no inference.
"""
import copy,json,collections
from pathlib import Path
from ud import combat,implants,synergies
from ud.content import module_scope
from ud.module_registry import get_module
from test_neon_combat import recruit,valid_build

def run():
    rec=get_module('neon_divide');assert rec['valid'],rec.get('errors')
    report={'fights':0,'actions':0,'implants':0,'organic':0,'draw':0,'implant_ability_uses':0,'by_class':{},'configurations':[]}
    with module_scope('neon_divide',rec['data']):
        for cls in ('street_samurai','urban_mercenary','bodyguard','neural_operative','cybernetic_surgeon','biotechnician','implant_engineer','corporate_negotiator'):
            counters=collections.Counter()
            for n in range(6):
                a=recruit(cls,7000+n,body='humans');organic=copy.deepcopy(a);organic['id']+='-organic'
                path_ids={x['id'] for x in implants.cfg()['organic_paths']}
                chosen=('reflex_training','mental_discipline','tactical_experience','advanced_conditioning') if n%2==0 else ('advanced_conditioning','biological_adaptation','enhanced_recovery','organic_specialization')
                assert set(chosen)<=path_ids
                organic['state']['organic_development']={x:3 for x in chosen}
                augmented=copy.deepcopy(a);augmented['id']+='-augmented';augmented['state']=valid_build(augmented['state'],count=6)
                m=implants.implant_effects(augmented['state']);o=implants.implant_effects(organic['state'])
                assert m['capacity_used']<=m['capacity'] and m['abilities'] and not o['abilities']
                report['configurations'].append({'class':cls,'sample':n,'installed':len(implants.active(augmented['state'])),'capacity':m['capacity'],'used':m['capacity_used'],'implant_active':m['abilities'],'organic_training':o['organic']})
                before_a=copy.deepcopy(augmented['state']);before_b=copy.deepcopy(organic['state'])
                for parity,(a,b) in enumerate(((augmented,organic),(organic,augmented))):
                    s=combat.make_battle([a],[b],119000+n,control='auto',max_rounds=45,scene_condition={'scene':'neon_hub'},synergy_rules=synergies.definitions())
                    combat.simulate(s);assert s['status']=='complete'
                    winner='draw' if s['winner']=='draw' else ('implants' if s['winner']==('A' if parity==0 else 'B') else 'organic')
                    report[winner]+=1;counters[winner]+=1;report['fights']+=1
                    for u in s['units']:
                        uses=u.get('record',{}).get('uses',{});report['actions']+=sum(uses.values());report['implant_ability_uses']+=sum(v for k,v in uses.items() if k.startswith('implant_'))
                        assert all(0<=p['current']<=p['max']<=20 for p in u.get('resources',{}).values())
                    assert augmented['state']==before_a and organic['state']==before_b
            report['by_class'][cls]=dict(counters);print(cls,dict(counters),flush=True)
    assert report['fights']==96 and report['implant_ability_uses']>0
    Path('docs/neon-implant-matchups.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print({k:v for k,v in report.items() if k!='configurations'},flush=True)
if __name__=='__main__':run()
