"""LLM management, structured diagnostic results and queue contract tests."""
import asyncio, json,copy
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Job,uid
from ud import llm_management as lm, mock, jobs
from ud.generation_settings import default_generation_settings
from ud.comfy import validate_graph,profile_graph
from ud.rpg import foundation
from ud.names import choose_name


def test_preferences_presets_and_workflow_parameters():
    settings=default_generation_settings()
    settings['llm']={'active_preset':'balanced','parameters':{'bio_profile':'local_transformers','top_p':0.82,'stop_sequences':['END'],'seed':12,'max_retries':4,'request_timeout':88,'llm_keep_gpu_loaded':False},'presets':[]}
    preview=lm._preview(settings,lm.LabRequest(parameters={'temperature':0.9,'top_p':0.7}))
    assert preview['profile']=='local_transformers';p=preview['parameters']
    assert p['temperature']==0.9 and p['top_p']==0.7 and p['seed']==12 and json.loads(p['stop_sequences'])==['END']
    assert preview['engine_parameters']['request_timeout']==88 and lm.retry_count(settings)==5
    profile,graph,_=profile_graph(preview['profile'],params=p)
    assert graph['1']['inputs']['top_p']==0.7 and validate_graph(graph,mock.schema())==[]
    assert lm._preview({},lm.LabRequest(parameters={'top_p':0.5}))['unsupported']==['top_p']
    assert lm.sanitize_preferences(settings['llm'])['parameters']['request_timeout']==88
    with pytest.raises(ValueError):lm.sanitize_preferences({'parameters':{'request_timeout':1}})
    with pytest.raises(ValueError):lm.sanitize_preferences({'templates':{'biography':{'user':'$invalid','system':'text'}}})
    with pytest.raises(ValueError):lm.sanitize_preferences({'parameters':{'api_key':'secret'}})


def test_template_preserves_context_and_facts_retry_policy():
    s=default_generation_settings();s['llm']={'parameters':{'bio_profile':'local_transformers','max_tokens':512,'increase_tokens':True},'templates':{'biography':{'system':'Write vivid mystery prose.','user':'Describe $name.'},'personality':{'system':'Avoid stereotypes.','user':'Describe a personal quirk of $name.'}}}
    base=foundation(42);base['assigned_name']=choose_name(base)
    name,p,g,h=jobs.graph_for(s,base,'bio',1,True)
    inp=g['1']['inputs'];assert name=='local_transformers' and inp['max_tokens']==768
    assert 'Personal narrative direction: Write vivid mystery prose.' in inp['system_prompt']
    assert 'Fixed fictional facts:' in inp['user_prompt'] and base['assigned_name']['first_name'] in inp['user_prompt']
    assert 'Additional narrative direction for the personality field' in inp['user_prompt'] and 'Describe a personal quirk of '+base['assigned_name']['first_name'] in inp['user_prompt']
    assert lm.likely_truncated('{"first_name":"John"') and lm.likely_truncated('garbage',{'finish_reason':'length'})
    assert not lm.likely_truncated('{"description":"valid but too short"}')
    with pytest.raises(ValueError):lm.decode_object('{"a":2}{"b":3}')
    with pytest.raises(ValueError):lm.decode_object('{"a":2')
    obj=lm.biography_result('prefix ```json\n{"first_name":"Someone","last_name":"Else","personality":"Patient","biography":"Someone Else kept a promise.","motivation":"Keep hope alive"}\n```',base['assigned_name'])
    assert obj['first_name']==base['assigned_name']['first_name'] and 'Someone Else' not in obj['biography']


def test_text_lab_uses_durable_job_mock_workflow(tmp_path,monkeypatch):
    eng=create_engine(f'sqlite:///{tmp_path/"llm.sqlite"}')
    Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(jobs,'Session',sessions);monkeypatch.setattr(lm,'Session',sessions)
    class MockClient:
        async def objects(self):return mock.schema()
        async def submit(self,g):
            self.prompt=uid();await mock.execute(self.prompt,'test',g);return self.prompt
        async def wait(self,pid,callback=None):return mock.history[pid]['outputs']
    monkeypatch.setattr(lm,'llm_client',lambda s,overrides=None:MockClient())
    with sessions() as db:
        settings=default_generation_settings();settings.update(comfy_mode='mock');settings['llm']={'parameters':{'bio_profile':'local_transformers'}}
        a=Account(username='text-lab',password='fake',display='Lab',settings=settings);b=Account(username='other',password='fake',display='Other',settings=default_generation_settings());db.add_all([a,b]);db.commit()
        r=lm.test(lm.LabRequest(),db,a);id=r['id'];assert r['status']=='queued'
        j=db.get(Job,id);assert j.payload['llm_lab'] and j.payload['queue_hidden']
        asyncio.run(jobs.execute_job(id));db.expire_all()
        result=lm.get_test(id,db,a);assert result['status']=='complete' and result['result']['valid']
        assert '[MOCK]' in result['result']['raw'] or result['result']['metrics']['backend']=='mock'
        assert result['result']['mode']=='mock' and result['result']['tokens'] is None
        assert lm.list_tests(db,a)['tests'][0]['id']==id and lm.list_tests(db,b)['tests']==[]
        with pytest.raises(Exception):lm.get_test(id,db,b)
    eng.dispose()
