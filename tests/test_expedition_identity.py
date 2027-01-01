"""Optional global human naming, fictional species and discovery chronicles."""
import asyncio,copy
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,_fiction_facts,stats,image_prompt_data
from ud.names import choose_name,name_text,validate_identity_name,name_mode
from ud.compatibility import candidates,state_class_allowed
from ud.groupings import validate_state as validate_groups
from ud.expedition_identity import view,validate_state,validate_config,record_journey,record_discovery
from ud.portable import check_state
MODULE='great_expedition'

def test_every_form_species_society_and_global_human_names():
    m=get_module(MODULE);assert m and m['valid'],m.get('errors') if m else None
    with module_scope(MODULE):
        species=read('species');assert len(species)==12
        used=set();count=0;names=read('names')
        for i,(sid,p) in enumerate(species.items()):
            for j,sub in enumerate(p['subtypes']):
                allowed=list(candidates(sid,sub['id']));assert allowed
                for f in sub['forms']:
                    b=foundation(i*100000+count+17,overrides={'faction_id':sid,'subtype':sub['id'],'form':f['value'],'rank':3,'archetype':allowed[count%len(allowed)]})
                    assert b['species']==p['species'];assert state_class_allowed(b);validate_groups(b);validate_state(b)
                    pair=choose_name(b,used);b['assigned_name']=pair;lore=local_bio(b);validate_identity_name(b,lore)
                    if sid!='humans':assert b['name_pool']==sid and not pair['last_name']
                    if p.get('gender_weights')=={'unspecified':1}:assert b['gender']=='unspecified'
                    assert _fiction_facts(b)['expedition_dossier']['fiction_rule'].startswith('Original fictional')
                    if j==0 and f is sub['forms'][0]:
                        st=finalize(b,lore);check_state(st)
                        prompt=image_prompt_data(st)['content'];assert prompt
                    count+=1
            print('Forms verified:',sid,count,flush=True)
        assert count==138
        origins=next(x for x in read('groupings') if x['id']=='origin_region')['members'];human=[x for x in origins if x.get('name_pool')]
        assert len(human)==33
        for i,r in enumerate(human):
            for gender in ('female','male','nonbinary'):
                s=foundation(5000+i,overrides={'faction_id':'humans','gender':gender,'groups':{'origin_region':r['id']}})
                assert s['origin']==r['id'] and s['name_pool']==r['name_pool'] and s['gender']==gender
                pair=choose_name(s,used);pool=names['pools'][s['name_pool']]
                assert pair['first_name'] in pool['first_'+gender]
                if name_mode(s)=='mononym':assert not pair['last_name']
                else:assert pair['last_name'] in pool.get('last_'+gender,pool['last'])
                validate_state(s);validate_groups(s)
        assert len(used)==count+33*3

def test_independent_human_cultures_and_no_legacy_effects():
    with module_scope(MODULE):
        base={'faction_id':'humans','archetype':'archaeologist','rank':2}
        shared={'expedition_society':'royal_antiquarian_society','pre_expedition_profession':'museum_assistant'}
        a=foundation(77,overrides={**base,'gender':'female','groups':{**shared,'origin_region':'japan'}})
        b=foundation(77,overrides={**base,'gender':'male','groups':{**shared,'origin_region':'egypt'}})
        assert a['origin']!=b['origin'] and a['name_pool']!=b['name_pool']
        for field in ('aptitude','growth','resistances','expedition_identity','attribute_potential','traits'):
            assert a[field]==b[field]
        st=finalize(a,local_bio(a));check_state(st)
        wrong=copy.deepcopy(st);wrong['origin']='egypt'
        with pytest.raises(ValueError):check_state(wrong)
        wrong=copy.deepcopy(st);wrong['expedition_identity']['mystery']='invented'
        with pytest.raises(ValueError):check_state(wrong)
        wrong=copy.deepcopy(st);wrong['name_pool']='egypt'
        with pytest.raises(ValueError):check_state(wrong)
        cfg=copy.deepcopy(get_module(MODULE)['data']);dims=next(x for x in cfg['groupings'] if x['id']=='origin_region');dims['members'][0]['attribute_bonus']={'intelligence':1}
        with pytest.raises(ValueError):validate_config(cfg)
    for mid in ('underworld-dynasty','the-dreaming','midnight-society','celestial-bureaucracy','the-grand-debate','embers_of_resistance'):
        if not get_module(mid):continue
        with module_scope(mid):
            s=foundation(19);assert view(s) is None and 'expedition_identity' not in s

def test_real_http_shared_discovery_travel_report_and_portable(monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.db import migrate,Session,Character,Job,Entry,Account
    from ud.auth import attempts
    from ud import mock,jobs
    from ud.personal_background import execute_story
    attempts.clear();migrate()
    class FakeComfy:
        timeout=30
        async def objects(self):return mock.schema()
        async def submit(self,g):
            await mock.execute('expedition-report-test','test',g);return 'expedition-report-test'
        async def wait(self,pid,callback):return mock.history[pid]['outputs']
    monkeypatch.setattr(jobs,'client',lambda s:FakeComfy())
    c=TestClient(app);foreign=TestClient(app)
    def ok(r):assert r.is_success,r.text;return r.json()
    try:
        for i,client in enumerate((c,foreign)):
            r=ok(client.post('/api/auth/register',json={'username':'expedition-identity-'+str(i),'password':'test-expedition-password','module_id':MODULE,'game_mode':'sandbox'}));client.headers['X-UD-Profile']=r['id']
        options={'seed':771,'overrides':{'archetype':'archaeologist','rank':2,'faction_id':'humans','groups':{'origin_region':'japan','expedition_society':'royal_antiquarian_society'}}}
        a=ok(c.post('/api/characters',json=options));b=ok(c.post('/api/characters',json=options));cid=a['id'];d=a['expedition_dossier'];path='/api/characters/'+cid+'/personal-story'
        assert a['name']!=b['name'] and d['origin']=='Japan'
        assert foreign.get(path).status_code==404
        assert foreign.get('/api/museum/character/'+cid).status_code==404
        assert not ok(c.get(path))['epilogue_supported']
        assert c.post(path+'/epilogue',json={}).status_code==404
        owner=c.headers['X-UD-Profile'];ok(c.patch('/api/settings',json={'comfy_mode':'mock'}))
        with module_scope(MODULE),Session() as db:
            ac=db.get(Account,owner)
            changes=record_journey(db,ac,'fictional-test-journey',[cid,b['id']],'fictional region',True,['Noted a fictional object'],['Weather challenge'],['Read an invented archive'])
            assert len(changes)==1 and changes[0]['affinity']==5
            assert not record_journey(db,ac,'fictional-test-journey',[cid,b['id']],'fictional region',True)
            assert set(record_discovery(db,ac,'fictional-restoration',[cid,b['id']],'restoration_milestone','Completed invented-object research','fictional region'))=={cid,b['id']}
            db.commit()
            ch=db.get(Character,cid)
            assert len([e for e in ch.state['history'] if e.get('event')=='expedition_completed'])==1
        regeneration=ok(c.post('/api/jobs',json={'target':cid,'generation':'bio'}))['ids'][0]
        with Session() as db:
            base=db.get(Job,regeneration).payload['base']
            assert any(x['kind']=='expedition_completed' for x in base['_expedition_discovery_context'])
        with module_scope(MODULE):
            facts=_fiction_facts(base)['expedition_dossier'];assert facts['recorded_discoveries'] and facts['existing_relationships']
        assert '_expedition_discovery_context' not in ok(c.get('/api/characters/'+cid))['state']
        report=ok(c.post(path+'/life',json={'language':'en'}));jid=report['jobs']['life']['id']
        with Session() as db:
            payload=db.get(Job,jid).payload;assert payload['context']['story_type']=='travel_report'
            assert any(e['kind']=='expedition_completed' for e in payload['context']['recorded_events'])
        with module_scope(MODULE):asyncio.run(execute_story(jid,owner,payload,{}))
        after=ok(c.get(path));assert after['stories']['life']['mode']=='mock' and after['stories']['life']['text'].startswith('[MOCK]')
        assert ok(c.patch('/api/characters/'+cid,json={'appearance':{'origin':'egypt'}}))['origin']=='japan'
        exported=c.post('/api/portable/export',json={'kind':'characters','ids':[cid]});assert exported.is_success,exported.text
        ok(c.post('/api/portable/import',files={'file':('explorer.zip',exported.content,'application/zip')}))
        imported=next(x for x in ok(c.get('/api/characters'))['characters'] if x['id'] not in (cid,b['id']))
        imp=ok(c.get('/api/characters/'+imported['id']));assert imp['expedition_dossier']==d
        assert ok(c.get('/api/characters/'+imported['id']+'/personal-story'))['stories']==after['stories']
    finally:
        c.close();foreign.close()
