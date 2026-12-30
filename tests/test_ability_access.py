"""Class/allegiance access in existing and newly added worlds, including old Underworld saves."""
from copy import deepcopy
import pytest
from fastapi.testclient import TestClient
from ud.content import module_scope,abilities,classes,read
from ud.rpg import foundation,finalize,local_bio,ability_compatible,ability_available,learn_abilities
from ud.faction_rules import faction_for
from ud.main import app
from ud.auth import attempts
from ud.db import Session,Character,Account

def test_underworld_availability_and_grandfathering():
    with module_scope('underworld-dynasty'):
        defs=abilities()
        assert 45==sum(not x.get('classes') and not x.get('factions') for x in defs.values())
        assert 147==sum(bool(x.get('classes')) for x in defs.values())
        assert 16==sum(bool(x.get('factions')) for x in defs.values())
        for cls in classes():
            for i,faction in enumerate(read('factions')['factions']):
                b=foundation(i,'custom',{'rank':1,'archetype':cls});s=finalize(b,local_bio(b))
                from ud.compatibility import candidates
                assert cls in candidates(faction_for(s))
                if cls in candidates(faction):assert faction_for(s)==faction
                assert s['loadout'] and s['passives']
                assert all(ability_available(s,defs[id]) for id in s['loadout']+s['passives'])
                assert any(ability_compatible(s,x) and not x.get('classes') and not x.get('factions') for x in defs.values())
        b=foundation(0,'custom',{'rank':3,'archetype':'infiltrator'});s=finalize(b,local_bio(b))
        assert not ability_compatible(s,defs['system_override'])
        assert not ability_compatible(s,defs['field_medic'])
        assert ability_compatible(s,defs['system_override_reversal']) # Velvet Circuit signature, available to this faction.
        t=deepcopy(s);t['faction_id']='iron_harbor'
        assert not ability_compatible(t,defs['system_override_reversal'])
        # A real old save has no version marker; previously learned ability remains usable,
        # but the same ability is no longer available for new training.
        s.pop('ability_access_version');s.pop('legacy_ability_access');s['abilities']['system_override']=1;s['loadout']=['system_override']
        assert ability_compatible(s,defs['system_override'],allow_legacy=True)
        assert not ability_compatible(s,defs['system_override'])
        learn_abilities(s)
        assert 'system_override' in s['loadout'] and 'system_override' in s['legacy_ability_access']
        assert not ability_compatible(s,defs['field_medic'],allow_legacy=True)

def test_species_subtype_origin_requirements():
    with module_scope('modern-horror'):
        b=foundation(2,'custom',{'archetype':'executioner','faction_id':'hunters','rank':3})
        ability={'id':'example','classes':['executioner'],'factions':['hunters'],'species':[b['species']],'subtypes':[b['subtype']],'origins':[b['origin']]}
        assert ability_compatible(b,ability)
        for key in ('classes','factions','species','subtypes','origins'):
            assert not ability_compatible(b,{**ability,key:['impossible']})

def test_underworld_api_rejects_wrong_role_and_faction():
    attempts.clear()
    with TestClient(app) as c:
        auth=c.post('/api/auth/register',json={'username':'ability-eligibility','password':'test-password','game_mode':'sandbox','module_id':'underworld-dynasty'}).raise_for_status().json();c.headers['X-UD-Profile']=auth['id']
        x=c.post('/api/characters',json={'seed':1,'overrides':{'rank':3,'archetype':'infiltrator'}}).raise_for_status().json()
        # Training funds intentionally fixture-funded; denials must be requirements (422), not funds (409).
        with Session() as db:
            a=db.get(Account,auth['id']);a.training=100;db.commit()
        assert 'system_override' not in x['eligible_abilities'] and 'system_override_reversal' not in x['eligible_abilities']
        assert c.post('/api/characters/'+x['id']+'/learn',json={'ability':'system_override'}).status_code==422
        assert c.post('/api/characters/'+x['id']+'/learn',json={'ability':'system_override_reversal'}).status_code==422
        assert c.post('/api/characters/'+x['id']+'/learn',json={'ability':'close_quarters'}).is_success
        assert c.patch('/api/characters/'+x['id'],json={'loadout':['system_override']}).status_code==422
