"""Regression for a completed portrait followed by a failed biography in 1.10.0."""
import asyncio
import copy
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from ud.db import Base, Account, Character, Job, Media, uid
from ud import jobs, mock
from ud.content import module_scope
from ud.generation_settings import default_generation_settings

@pytest.mark.parametrize('module', ['dead-mans-frontier', 'underworld-dynasty'])
def test_completed_portrait_bio_retry_preserves_recruit_and_wallet(module,tmp_path,monkeypatch):
    eng=create_engine(f'sqlite:///{tmp_path/"recruit.sqlite"}')
    Base.metadata.create_all(eng)
    sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(jobs,'Session',sessions)
    class MockClient:
        async def objects(self):return mock.schema()
        async def submit(self,g):
            pid=uid();await mock.execute(pid,'recruit-regression',g);return pid
        async def wait(self,pid,callback=None):return mock.history[pid]['outputs']
    monkeypatch.setattr(jobs,'client',lambda s:MockClient())
    with module_scope(module),sessions() as db:
        settings=default_generation_settings()
        settings.update(comfy_mode='live')
        settings['llm']={'parameters':{'fallback':False,'max_retries':0}}
        a=Account(username='retry-test',password='fake',display='Retry',module_id=module,game_mode='progression',recruit_tokens={'standard':10},settings=settings)
        db.add(a);db.commit()
        job_id=jobs._recruit(jobs.Recruit(count=1,token='standard'),db,a)['ids'][0]
        j=db.get(Job,job_id)
        before=copy.deepcopy(j.payload['base']);balance=copy.deepcopy(a.recruit_tokens)
        image=Media(owner=a.id,filename='persisted-test-portrait.jpeg',width=256,height=256)
        db.add(image);db.flush();image_id=image.id
        # Simulate the already stored portrait and failed biography seen by the user.
        j.result={'portrait':image_id,'metadata':{'portrait':{'test':True}}}
        j.status='failed';j.step='failed';j.error="LLM output did not match biography schema: name 'read' is not defined"
        db.commit()
        assert jobs._retry(job_id,{},db,a)['status']=='queued'
        asyncio.run(jobs.execute_job(job_id))
        db.expire_all();j=db.get(Job,job_id);a=db.get(Account,a.id)
        assert j.status=='complete',j.error
        assert j.result['portrait']==image_id and j.result['identity']
        assert j.payload['base']==before
        assert a.recruit_tokens==balance
        c=db.get(Character,job_id)
        assert c and c.portrait==image_id
        assert c.state['identity']['first_name']==before['assigned_name']['first_name']
        assert c.state['rank']==before['rank']
        assert len(list(db.scalars(select(Character))))==1
        if module=='dead-mans-frontier':
            assert not c.state['identity'].get('specialization_tags')
    eng.dispose()
