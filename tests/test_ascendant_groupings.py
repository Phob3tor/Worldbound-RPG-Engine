"""Orthogonal identity axes, origin modifiers and visual anatomy."""
from copy import deepcopy
import pytest
from ud.content import module_scope,read,abilities,ATTRS,DAMAGE
from ud.module_registry import get_module,validate_content
from ud.groupings import definitions,selected_members,innate_passives,member_eligible,validate_state
from ud.compatibility import matrix,state_class_allowed
from ud.rpg import foundation,finalize,local_bio,stats
from ud.combat import make_unit
from ud.portrait_visual import visual_details

def test_independent_origin_axes_every_origin_and_biology():
    with module_scope('ascendant'):
        species=read('species');groups={d['id']:d for d in definitions()}
        origins=groups['power_origin']['members']
        assert len(origins)==12 and len(species)==7 and len(groups['alignment']['members'])==4
        assert len(groups['organization']['members'])>=10
        assert len(read('classes'))==24 and len(abilities())>=500
        seen_classes=set();seen_species=set()
        for i,origin in enumerate(origins):
            # One valid explicit biology/class combination per origin.
            options=[(f,c) for f,p in species.items() for c in p['allowed_classes'] if member_eligible(origin,c,f,p['species'])]
            assert options,origin['id'];f,c=options[i%len(options)]
            opts={'rank':3,'faction_id':f,'archetype':c,'groups':{'power_origin':origin['id'],'alignment':'antihero','organization':'aegis_initiative'}}
            b=foundation(i+200,'custom',opts)
            assert b['groups']['power_origin']==origin['id'] and b['groups']['alignment']=='antihero'
            assert b['species']==species[f]['species'] and b['groups']['organization']=='aegis_initiative'
            assert state_class_allowed(b);validate_state(b)
            assert origin['id'] in [g['id'] for g in selected_members(b)]
            assert innate_passives(b)==origin.get('passives',[])
            details=visual_details(b)
            assert any(origin['visual'] in v for v in details['resolved']['details'])
            assert details['traits'].get('power_manifestation') in [x['value'] for x in origin['appearance']['power_manifestation']]
            seen_species.add(b['faction_id']);seen_classes.add(c)
            st=finalize(b,local_bio(b));u=make_unit({'name':'Hero','state':st},'A',0,'mid',abilities())
            assert all(e['op'] in {v['op'] for v in u['passive_effects']} for pid in innate_passives(st) for e in abilities()[pid]['effects'])
        for i,cl in enumerate(read('classes')):
            f=next(f for f,p in species.items() if cl['id'] in p['allowed_classes']);b=foundation(i,'custom',{'rank':1,'faction_id':f,'archetype':cl['id']});seen_classes.add(b['archetype']);validate_state(b)
        for i,f in enumerate(species):
            b=foundation(i,'custom',{'rank':1,'faction_id':f});seen_species.add(b['faction_id']);validate_state(b)
        assert seen_species==set(species)
        assert len(seen_classes)==24

def test_origin_bonus_snapshot_and_invalid_configs():
    with module_scope('ascendant'):
        dim=next(d for d in definitions() if d['id']=='power_origin')
        origin=next(m for m in dim['members'] if m['id']=='mutants')
        opts={'rank':3,'faction_id':'humans','archetype':'titan','groups':{'power_origin':'mutants'}}
        state=foundation(184,'custom',opts)
        allowed=[x['value'] for x in origin['appearance']['power_manifestation']]
        assert foundation(184,'custom',{**opts,'power_manifestation':''})['power_manifestation'] in allowed
        assert foundation(184,'custom',{**opts,'power_manifestation':allowed[0]})['power_manifestation']==allowed[0]
        with pytest.raises(ValueError,match='Appearance is not compatible'):
            foundation(184,'custom',{**opts,'power_manifestation':'unknown incompatible form'})
        modified=deepcopy(read('groupings'))
        for d in modified:
            for m in d['members']:
                for k in ('attribute_bonus','growth_bonus','resistances'):
                    m.pop(k,None)
        with module_scope('ascendant',{'groupings':modified}):
            neutral=foundation(184,'custom',opts)
        for k,v in origin.get('attribute_bonus',{}).items():assert state['aptitude'][k]-neutral['aptitude'][k]==v
        for k,v in origin.get('growth_bonus',{}).items():assert state['growth'][k]-neutral['growth'][k]==pytest.approx(v,abs=.0011)
        for k,v in origin.get('resistances',{}).items():assert state['resistances'][k]-neutral['resistances'][k]==pytest.approx(v,abs=.0011)
        invalid=deepcopy(state);invalid['groups']['power_origin']='artificial_lifeforms'
        with pytest.raises(ValueError):validate_state(invalid)
        data=get_module('ascendant')['data']
        for field,val in (('attribute_bonus',{next(iter(ATTRS)):3}),('growth_bonus',{next(iter(ATTRS)):.2}),('resistances',{next(iter(DAMAGE)):1}),('species',['unknown']),('passives',['absent'])):
            d=deepcopy(data);d['groupings'][0]['members'][0][field]=val
            with pytest.raises(ValueError):validate_content(d)
