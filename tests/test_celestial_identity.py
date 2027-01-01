"""Optional employee dossiers and bounded service progression."""
import copy
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,_fiction_facts,stats,image_prompt_data
from ud.names import choose_name,name_text,validate_identity_name
from ud.compatibility import candidates,state_class_allowed
from ud.groupings import validate_state as validate_groups
from ud.career_identity import view,bind_number,record_service,promote,validate_state,primary_bonuses,service_points
from ud.portable import check_state
MODULE='celestial-bureaucracy'

def test_celestial_all_forms_and_names():
    module=get_module(MODULE);assert module and module['valid'],module.get('errors') if module else 'module missing'
    with module_scope(MODULE):
        species=read('species');assert len(species)==14
        named=set();classes=set();count=0
        for i,(species_id,profile) in enumerate(species.items()):
            for j,subtype in enumerate(profile['subtypes']):
                allowed=list(candidates(species_id,subtype['id']));assert allowed
                for f in subtype['forms']:
                    b=foundation(i*100000+count+19,overrides={'faction_id':species_id,'subtype':subtype['id'],'form':f['value'],'rank':3,'archetype':allowed[count%len(allowed)]})
                    assert b['species']==profile['species'];assert state_class_allowed(b);validate_state(b);validate_groups(b)
                    pair=choose_name(b,named);b['assigned_name']=pair
                    bind_number(b,f'{count+1:032x}')
                    lore=local_bio(b);validate_identity_name(b,lore)
                    assert _fiction_facts(b)['employee_dossier']['employee_number']==b['employee_dossier']['employee_number']
                    assert view(b)['department'] and view(b)['union'] and view(b)['jurisdiction']
                    if profile.get('gender_weights')=={'unspecified':1}:assert b['gender']=='unspecified'
                    if j==0 and f is subtype['forms'][0]:
                        st=finalize(b,lore);check_state(st)
                        prompt=image_prompt_data(st)['content'];assert b['employee_dossier']['employee_number'] not in prompt
                    classes.add(b['archetype']);count+=1
            print('Forms verified:',species_id,count,flush=True)
        assert count==168 and len(named)==168

def test_independent_service_progression():
    with module_scope(MODULE):
        opt={'archetype':'clerk','faction_id':'angels'}
        a=foundation(42,overrides={**opt,'rank':1});b=foundation(42,overrides={**opt,'rank':6})
        bind_number(a,'1'*32);bind_number(b,'2'*32)
        assert view(a)['career_stage']==view(b)['career_stage']==0
        assert view(a)['employee_number']!=view(b)['employee_number']
        st=finalize(a,local_bio(a));before=stats(st)
        assert not view(st)['can_promote']
        with pytest.raises(ValueError):promote(st)
        record_service(st,'work_order');record_service(st,'assignment')
        assert service_points(st)==6 and view(st)['can_promote'];promote(st)
        assert st['rank']==1 and view(st)['career_stage']==1 and not view(st)['can_promote']
        assert all(0<=v<=.06 for v in primary_bonuses(st).values());check_state(st)
        altered=copy.deepcopy(st);altered['employee_dossier']['career_stage']=11
        with pytest.raises(ValueError):check_state(altered)
        old=view(st)['employee_number'];bind_number(st,'3'*32,replace=True);assert view(st)['employee_number']!=old
        check_state(st)

def test_legacy_career_disabled():
    for mid in ('underworld-dynasty','the-dreaming','midnight-society'):
        if not get_module(mid):continue
        with module_scope(mid):
            st=foundation(42);assert 'employee_dossier' not in st and view(st) is None and not record_service(st)

def test_career_api_and_portable():
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.db import migrate
    from ud.auth import attempts
    attempts.clear();migrate()
    c=TestClient(app);foreign=TestClient(app)
    def ok(r):assert r.is_success,r.text;return r.json()
    try:
        for i,client in enumerate((c,foreign)):
            r=ok(client.post('/api/auth/register',json={'username':'celestial-test-'+str(i),'password':'test-celestial-password','module_id':MODULE,'game_mode':'sandbox'}));client.headers['X-UD-Profile']=r['id']
        options={'seed':771,'overrides':{'archetype':'clerk','rank':2,'faction_id':'angels'}}
        a=ok(c.post('/api/characters',json=options));b=ok(c.post('/api/characters',json=options))
        cid=a['id'];d=a['employee_dossier']
        assert d['employee_number']!=b['employee_dossier']['employee_number'] and a['name']!=b['name']
        assert foreign.post(f'/api/characters/{cid}/career/promote').status_code==404
        assert c.post(f'/api/characters/{cid}/career/promote').status_code==422
        ok(c.patch(f'/api/characters/{cid}',json={'level':4}))
        changed=ok(c.post(f'/api/characters/{cid}/career/promote'))
        assert changed['employee_dossier']['career_stage']==1 and changed['rank']==2
        filtered=ok(c.get('/api/characters?career_stage=1'))['characters'];assert [x['id'] for x in filtered]==[cid]
        assert ok(c.get('/api/characters?q='+d['employee_number']))['total']==1
        exported=c.post('/api/portable/export',json={'kind':'characters','ids':[cid]});assert exported.is_success,exported.text
        ok(c.post('/api/portable/import',files={'file':('employee.zip',exported.content,'application/zip')}))
        after=next(x for x in ok(c.get('/api/characters?career_stage=1'))['characters'] if x['id']!=cid)
        assert after['employee_dossier']['career_stage']==1 and after['employee_dossier']['employee_number']!=d['employee_number']
    finally:
        c.close();foreign.close()
