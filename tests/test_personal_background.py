"""Historically-inspired fictional background and bounded personal stories."""
import copy,asyncio
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,_fiction_facts,stats,image_prompt_data
from ud.names import choose_name,name_text,validate_identity_name
from ud.compatibility import candidates,state_class_allowed
from ud.groupings import validate_state as validate_groups
from ud.personal_background import view,validate_state,validate_config,record_milestone
from ud.portable import check_state
MODULE='embers_of_resistance'

def test_cultural_origins_networks_and_profession():
    m=get_module(MODULE);assert m and m['valid'],m.get('errors') if m else 'module missing'
    with module_scope(MODULE):
        regions=next(x for x in read('groupings') if x['id']=='origin_region')['members'];factions=list(read('factions')['factions'])
        assert len(regions)>=26 and len(factions)==12
        used=set();classes=set();names=read('names')
        for i,s in enumerate(factions):
            allowed=list(candidates(s));assert allowed
            for j,r in enumerate(regions):
                sex=('female','male')[(i+j)%2];cls=allowed[j%len(allowed)]
                b=foundation(i*100+j+17,overrides={'faction_id':s,'archetype':cls,'rank':2,'gender':sex,'groups':{'origin_region':r['id']}})
                assert b['gender']==sex and b['origin']==r['id'] and b['name_pool']==r['name_pool']
                assert state_class_allowed(b);validate_groups(b);validate_state(b)
                pair=choose_name(b,used);b['assigned_name']=pair;p=names['pools'][b['name_pool']]
                assert pair['first_name'] in p['first_'+sex] and pair['last_name'] in p.get('last_'+sex,p['last'])
                lore=local_bio(b);validate_identity_name(b,lore);f=_fiction_facts(b)['personal_dossier']
                assert f['origin']==r['name'] and f['conviction'] and f['postwar_hope'] and f['prewar_profession']
                assert 'Never prescribe' in f['fiction_rule']
                if j==0:
                    st=finalize(b,lore);check_state(st);assert 'no national phenotype stereotypes' in image_prompt_data(st)['content'].lower()
                classes.add(cls)
            print('Verified faction',s,flush=True)
        for i,c in enumerate(read('classes')):
            for sex in ('female','male'):
                st=foundation(5000+i,overrides={'archetype':c['id'],'gender':sex})
                assert st['archetype']==c['id'] and st['gender']==sex and state_class_allowed(st)
                classes.add(c['id'])
        assert len(used)==len(regions)*len(factions) and len(classes)>=30

def test_demographic_neutrality_and_recorded_milestones():
    with module_scope(MODULE):
        base={'faction_id':'french_resistance','archetype':'teacher','rank':2}
        a=foundation(77,overrides={**base,'gender':'female','groups':{'origin_region':'france','prewar_profession':'teacher'}})
        b=foundation(77,overrides={**base,'gender':'male','groups':{'origin_region':'germany','prewar_profession':'teacher'}})
        assert a['origin']!=b['origin'] and a['name_pool']!=b['name_pool']
        for field in ('aptitude','growth','resistances','personal_background','attribute_potential','traits'):
            assert a[field]==b[field]
        sa=finalize(a,local_bio(a));sb=finalize(b,local_bio(b));assert stats(sa)==stats(sb)
        assert record_milestone(sa,'humanitarian_service','task-1','A completed support assignment')
        assert not record_milestone(sa,'humanitarian_service','task-1','A completed support assignment')
        assert len([e for e in sa['history'] if e.get('event')=='humanitarian_service'])==1;check_state(sa)
        wrong=copy.deepcopy(sa);wrong['origin']='germany'
        with pytest.raises(ValueError):check_state(wrong)
        wrong=copy.deepcopy(sa);wrong['personal_background']['conviction']='invented'
        with pytest.raises(ValueError):check_state(wrong)
        wrong=copy.deepcopy(sa);wrong['name_pool']='germany'
        with pytest.raises(ValueError):check_state(wrong)
        cfg=copy.deepcopy(get_module(MODULE)['data']);cfg['groupings'][0]['members'][0]['attribute_bonus']={'intelligence':1}
        with pytest.raises(ValueError):validate_config(cfg)
        from ud.gear_generation import item_payload
        assert 'keepsake_context' in item_payload({'slot':'personal_keepsake','name':'Old letter'})
    for mid in ('underworld-dynasty','the-dreaming','midnight-society','celestial-bureaucracy','the-grand-debate'):
        if not get_module(mid):continue
        with module_scope(mid):
            b=foundation(19);before=copy.deepcopy(b);assert view(b) is None and not record_milestone(b,'humanitarian_service','a','A')
            assert b==before and 'personal_background' not in b

def test_real_http_personal_story_mock_and_portable(monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.db import migrate,Session,Character,Job,Entry
    from ud.auth import attempts
    from ud import mock,jobs
    from ud.personal_background import execute_story
    attempts.clear();migrate()
    class FakeComfy:
        timeout=30
        async def objects(self):return mock.schema()
        async def submit(self,g):
            await mock.execute('personal-story-test','test',g);return 'personal-story-test'
        async def wait(self,pid,callback):return mock.history[pid]['outputs']
    monkeypatch.setattr(jobs,'client',lambda s:FakeComfy())
    c=TestClient(app);foreign=TestClient(app)
    def ok(r):assert r.is_success,r.text;return r.json()
    try:
        for i,client in enumerate((c,foreign)):
            r=ok(client.post('/api/auth/register',json={'username':'embers-personal-'+str(i),'password':'test-embers-password','module_id':MODULE,'game_mode':'sandbox'}));client.headers['X-UD-Profile']=r['id']
        options={'seed':771,'overrides':{'archetype':'teacher','rank':2,'faction_id':'french_resistance','groups':{'origin_region':'france','prewar_profession':'teacher'}}}
        a=ok(c.post('/api/characters',json=options));b=ok(c.post('/api/characters',json=options));cid=a['id'];d=a['personal_dossier'];path='/api/characters/'+cid+'/personal-story'
        assert a['name']!=b['name'] and d['origin']=='France'
        assert foreign.get(path).status_code==404
        assert foreign.post(path+'/life',json={}).status_code==404
        assert not ok(c.get(path))['epilogue_unlocked']
        assert c.post(path+'/epilogue',json={}).status_code==409
        owner=c.headers['X-UD-Profile']
        ok(c.patch('/api/settings',json={'comfy_mode':'mock'}))
        with module_scope(MODULE),Session() as db:
            row=db.get(Character,cid);s=copy.deepcopy(row.state)
            record_milestone(s,'humanitarian_service','task-1','A completed support assignment');row.state=s;db.commit()
        life=ok(c.post(path+'/life',json={'language':'en'}));jid=life['jobs']['life']['id']
        assert c.post(path+'/life',json={}).status_code==409
        with Session() as db:
            payload=db.get(Job,jid).payload;assert any(e['kind']=='humanitarian_service' for e in payload['context']['recorded_events'])
        with module_scope(MODULE):asyncio.run(execute_story(jid,owner,payload,{}))
        after=ok(c.get(path));assert after['stories']['life']['mode']=='mock' and after['stories']['life']['text'].startswith('[MOCK]')
        with Session() as db:
            db.add(Entry(owner=owner,kind='progress',name='campaign',data={'completed':['a_future_together']}));db.commit()
        assert ok(c.get(path))['epilogue_unlocked']
        epilogue=ok(c.post(path+'/epilogue',json={'language':'en'}));eid=epilogue['jobs']['epilogue']['id']
        with Session() as db:payload=db.get(Job,eid).payload
        with module_scope(MODULE):asyncio.run(execute_story(eid,owner,payload,{}))
        after=ok(c.get(path));assert after['stories']['epilogue']['mode']=='mock' and '[MOCK]' in after['stories']['epilogue']['text']
        assert 'possible' in after['stories']['epilogue']['text'].lower() or 'hypothetical' in after['stories']['epilogue']['text'].lower()
        assert ok(c.patch('/api/characters/'+cid,json={'appearance':{'origin':'germany'}}))['origin']=='france'
        exported=c.post('/api/portable/export',json={'kind':'characters','ids':[cid]});assert exported.is_success,exported.text
        ok(c.post('/api/portable/import',files={'file':('personal.zip',exported.content,'application/zip')}))
        imported=next(x for x in ok(c.get('/api/characters'))['characters'] if x['id'] not in (cid,b['id']))
        imp=ok(c.get('/api/characters/'+imported['id']));assert imp['personal_dossier']==d
        assert ok(c.get('/api/characters/'+imported['id']+'/personal-story'))['stories']==after['stories']
    finally:
        c.close();foreign.close()
