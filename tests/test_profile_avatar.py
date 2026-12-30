"""Profile generation is isolated from gameplay and preserves previous art."""
import asyncio
import io
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
import pytest
from ud.db import Base, Account, Job, Media, Character
from ud import profile_avatar as av, jobs, media
from ud.generation_settings import default_generation_settings
from ud.progression import starter_tokens
from ud.mock import schema

@pytest.fixture
def local(tmp_path,monkeypatch):
    eng=create_engine("sqlite:///"+str(tmp_path/"avatar.sqlite"))
    Base.metadata.create_all(eng)
    sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(av,"Session",sessions)
    monkeypatch.setattr(jobs,"Session",sessions)
    folder=tmp_path/"media";folder.mkdir()
    monkeypatch.setattr(media,"MEDIA",folder)
    with sessions() as db:
        a=Account(username="avatar_a",password="x",display="A",game_mode="progression",recruit_tokens=starter_tokens(),settings=default_generation_settings())
        b=Account(username="avatar_b",password="x",display="B",settings=default_generation_settings())
        db.add_all([a,b]);db.commit()
        yield sessions,a.id,b.id
    eng.dispose()

class Fake:
    def __init__(self):
        self.submissions=[];self.fail=False;self.waits=[];self.on_image=None
    async def objects(self): return schema()
    async def submit(self,g):
        self.submissions.append(g);return "prompt-id"
    async def wait(self,pid,callback):
        self.waits.append(pid)
        if self.fail:raise RuntimeError("intentional failure")
        return {"9":{"images":[{"filename":"avatar.png","subfolder":"","type":"output"}]}}
    async def image(self, _):
        if self.on_image:self.on_image()
        out=io.BytesIO();Image.new("RGB",(256,256),(110,70,100)).save(out,"PNG");return out.getvalue()

def test_avatar_graph_centered_square_and_custom_prompt():
    settings=default_generation_settings()
    settings.update(height=512,width=128)
    profile,g,digest=av.avatar_graph(settings,{"subject":"A silver-haired woman in a black coat.","base":{"seed":123}})
    assert profile["kind"]=="portrait"
    assert "silver-haired woman" in g["4"]["inputs"]["text"]
    assert "centered horizontally and vertically" in g["4"]["inputs"]["text"]
    assert g["6"]["inputs"]["width"]==g["6"]["inputs"]["height"]==128
    assert g["1"]["inputs"]["unet_name"]==settings["model"]

def test_queue_owner_failure_resume_and_race(local,monkeypatch):
    sessions,owner,other=local
    fake=Fake();monkeypatch.setattr(av,"client",lambda _s:fake)
    # Exact output adapter is covered in the real HTTP mock/browser test.
    monkeypatch.setattr(av,"extract_output",lambda outputs,profile:outputs)
    def queue(prompt=""):
        with sessions() as db:
            return av.queue_avatar(av.AvatarRequest(prompt=prompt),db,db.get(Account,owner))["job"]["id"]
    def execute(id):
        with sessions() as db:
            j=db.get(Job,id);j.status="running";db.commit()
        asyncio.run(jobs.execute_job(id))
    id=queue("A mysterious woman.")
    with sessions() as db:
        assert av.get_avatar(db,db.get(Account,other))=={"avatar":None,"job":None}
        with pytest.raises(HTTPException) as exc:av.queue_avatar(av.AvatarRequest(),db,db.get(Account,owner))
        assert exc.value.status_code==409
        assert jobs.jobs(100,db,db.get(Account,owner))["jobs"]==[]
    execute(id)
    with sessions() as db:
        a=db.get(Account,owner);first=a.settings["avatar"]
        assert db.get(Job,id).result["applied"] is True
        assert db.get(Media,first).owner==owner
        assert a.recruit_tokens==starter_tokens() and not list(db.scalars(select(Character)))
        assert media.media_path(owner,first).suffix==".jpg"
    id=queue();fake.fail=True;execute(id)
    with sessions() as db:
        assert db.get(Account,owner).settings["avatar"]==first
        assert db.get(Job,id).status=="failed"
        assert db.get(Job,id).result["portrait_prompt_id"]=="prompt-id"
    fake.fail=False
    submissions=len(fake.submissions)
    execute(id)
    assert len(fake.submissions)==submissions
    with sessions() as db:
        assert db.get(Account,owner).settings["avatar"]!=first
    id=queue()
    def manual():
        with sessions() as db:
            a=db.get(Account,owner);a.settings={**a.settings,"avatar":first};db.commit()
    fake.on_image=manual;execute(id)
    with sessions() as db:
        assert db.get(Account,owner).settings["avatar"]==first
        assert db.get(Job,id).result["applied"] is False
    id=queue()
    with sessions() as db:
        assert av.cancel_avatar(db,db.get(Account,owner))["job"]["status"]=="cancelled"
