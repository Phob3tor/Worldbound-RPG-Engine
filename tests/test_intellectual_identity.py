"""Grand Debate original fictional scholars and narrative-only identities."""
import copy
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,_fiction_facts,stats,image_prompt_data
from ud.names import choose_name,name_text,validate_identity_name
from ud.compatibility import candidates,state_class_allowed
from ud.groupings import validate_state as validate_groups
from ud.intellectual_identity import view,validate_state,validate_config
from ud.portable import check_state
MODULE='the-grand-debate'

def test_school_region_gender_access_and_cultural_names():
    mod=get_module(MODULE);assert mod and mod['valid'],mod.get('errors') if mod else 'module missing'
    with module_scope(MODULE):
        regions=next(x for x in read('groupings') if x['id']=='origin_region')['members'];school=list(read('factions')['factions'])
        assert len(regions)==14 and len(school)==12
        used=set();classes=set()
        for i,s in enumerate(school):
            allowed=list(candidates(s));assert allowed
            for j,r in enumerate(regions):
                sex=('female','male','nonbinary')[(i+j)%3]
                cls=allowed[j%len(allowed)]
                b=foundation(i*100+j+17,overrides={'faction_id':s,'archetype':cls,'rank':2,'gender':sex,'groups':{'origin_region':r['id']}})
                assert b['gender']==sex and b['origin']==r['id'] and b['name_pool']==r['name_pool']
                assert state_class_allowed(b);validate_groups(b);validate_state(b)
                pair=choose_name(b,used);b['assigned_name']=pair
                pool=read('names')['pools'][b['name_pool']]
                assert pair['first_name'] in pool['first_'+sex] and pair['last_name'] in pool['last']
                lore=local_bio(b);validate_identity_name(b,lore);f=_fiction_facts(b)['intellectual_dossier']
                assert f['origin']==r['name'] and len(f['convictions'])==2 and 'gender' not in f
                assert 'Never claim' in f['fiction_rule']
                if j==0:check_state(finalize(b,lore))
                classes.add(cls)
            print('Verified school',s,flush=True)
        for i,c in enumerate(read('classes')):
            for sex in ('female','male','nonbinary'):
                st=foundation(5000+i,overrides={'archetype':c['id'],'gender':sex})
                assert st['archetype']==c['id'] and st['gender']==sex and state_class_allowed(st)
                classes.add(c['id'])
        assert len(used)==168 and len(classes)>=30

def test_demographic_neutrality_and_portable_invariants():
    with module_scope(MODULE):
        base={'faction_id':'stoics','archetype':'logician','rank':2}
        a=foundation(77,overrides={**base,'gender':'female','groups':{'origin_region':'athens'}})
        b=foundation(77,overrides={**base,'gender':'male','groups':{'origin_region':'sparta'}})
        c=foundation(77,overrides={**base,'gender':'nonbinary','groups':{'origin_region':'cyrene'}})
        assert a['origin']!=b['origin'] and a['name_pool']!=b['name_pool']
        for field in ('aptitude','growth','resistances','intellectual_dossier'):
            assert a[field]==b[field]==c[field]
        sa=finalize(a,local_bio(a));sb=finalize(b,local_bio(b));sc=finalize(c,local_bio(c))
        assert stats(sa)==stats(sb)==stats(sc);check_state(sa)
        wrong=copy.deepcopy(sa);wrong['origin']='sparta'
        with pytest.raises(ValueError):check_state(wrong)
        wrong=copy.deepcopy(sa);wrong['intellectual_dossier']['convictions']=['invented']
        with pytest.raises(ValueError):check_state(wrong)
        wrong=copy.deepcopy(sa);wrong['name_pool']='sparta'
        with pytest.raises(ValueError):check_state(wrong)
        cfg=copy.deepcopy(get_module(MODULE)['data']);cfg['groupings'][0]['members'][0]['attribute_bonus']={'intelligence':1}
        with pytest.raises(ValueError):validate_config(cfg)
    for mid in ('underworld-dynasty','the-dreaming','midnight-society','celestial-bureaucracy'):
        if not get_module(mid):continue
        with module_scope(mid):
            b=foundation(19);assert view(b) is None and 'intellectual_dossier' not in b

def test_intellectual_http_owner_and_portable():
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.db import migrate
    from ud.auth import attempts
    attempts.clear();migrate()
    c=TestClient(app);foreign=TestClient(app)
    def ok(r):assert r.is_success,r.text;return r.json()
    try:
        for i,client in enumerate((c,foreign)):
            r=ok(client.post('/api/auth/register',json={'username':'debate-test-'+str(i),'password':'test-debate-password','module_id':MODULE,'game_mode':'sandbox'}));client.headers['X-UD-Profile']=r['id']
        options={'seed':771,'overrides':{'archetype':'logician','rank':2,'faction_id':'stoics','groups':{'origin_region':'athens'}}}
        a=ok(c.post('/api/characters',json=options));b=ok(c.post('/api/characters',json=options))
        cid=a['id'];d=a['intellectual_dossier']
        assert a['name']!=b['name'] and d['origin']=='Athens'
        assert foreign.get('/api/characters/'+cid).status_code==404
        assert foreign.get('/api/academy/character/'+cid).status_code==404
        assert ok(c.get('/api/academy/character/'+cid))['publications']==[]
        ok(c.patch('/api/characters/'+b['id'],json={'level':5}))
        ok(c.put('/api/academy/mentorship/'+cid,json={'mentor':b['id']}))
        assert ok(c.get('/api/academy/character/'+cid))['mentors'][0]['name']==b['name']
        job=ok(c.post('/api/jobs',json={'target':cid,'generation':'bio'}))['ids'][0]
        jobs=ok(c.get('/api/jobs'))['jobs']
        payload=next(x['payload'] for x in jobs if x['id']==job)
        snapshot=payload['base']['_intellectual_academy_context']
        assert snapshot['mentors']==[b['name']] and snapshot['publications']==[]
        with module_scope(MODULE):
            facts=_fiction_facts(payload['base'])['intellectual_dossier']
            assert facts['existing_academic_records']['mentors']==[b['name']]
        assert '_intellectual_academy_context' not in ok(c.get('/api/characters/'+cid))['state']
        assert ok(c.patch('/api/characters/'+cid,json={'appearance':{'origin':'sparta'}}))['origin']=='athens'
        assert ok(c.get('/api/characters?groups=%7B%22origin_region%22%3A%22athens%22%7D'))['total']==2
        exported=c.post('/api/portable/export',json={'kind':'characters','ids':[cid]});assert exported.is_success,exported.text
        ok(c.post('/api/portable/import',files={'file':('scholar.zip',exported.content,'application/zip')}))
        imported=next(x for x in ok(c.get('/api/characters'))['characters'] if x['id'] not in (cid,b['id']))
        after=ok(c.get('/api/characters/'+imported['id']));assert after['intellectual_dossier']==d
    finally:
        c.close();foreign.close()
