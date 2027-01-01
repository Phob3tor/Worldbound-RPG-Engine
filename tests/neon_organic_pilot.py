"""Small actual same-profile organic vs installed pilot, 16 paired outcomes."""
import copy,collections
from ud import combat,implants,synergies
from ud.content import module_scope
from ud.module_registry import get_module
from test_neon_combat import recruit,valid_build
r=get_module('neon_divide');assert r['valid'],r.get('errors')
with module_scope('neon_divide',r['data']):
    for cls in ('street_samurai','urban_mercenary','bodyguard','neural_operative'):
        counts=collections.Counter()
        for n in range(2):
            a=recruit(cls,7000+n,body='humans');organic=copy.deepcopy(a);organic['id']+='-org'
            paths=('reflex_training','advanced_conditioning','tactical_experience','organic_specialization') if n==0 else ('advanced_conditioning','biological_adaptation','tactical_experience','mental_discipline')
            organic['state']['organic_development']={x:3 for x in paths}
            augmented=copy.deepcopy(a);augmented['id']+='-aug';augmented['state']=valid_build(augmented['state'],count=6)
            implants.validate_state(organic['state'])
            for parity,(a,b) in enumerate(((augmented,organic),(organic,augmented))):
                s=combat.make_battle([a],[b],119000+n,control='auto',max_rounds=45,scene_condition={'scene':'neon_hub'},synergy_rules=synergies.definitions())
                combat.simulate(s);counts['draw' if s['winner']=='draw' else ('implants' if s['winner']==('A' if parity==0 else 'B') else 'organic')]+=1
        print(cls,dict(counts),flush=True)
