"""Presentation generation uses the same local profiles, without altering loot rolls."""
import asyncio
import copy
import io
import json
import pytest
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base, Account, Entry, Media, uid
from ud.generation_settings import default_generation_settings
from ud.mock import schema
from ud import gear_generation as gg, media as media_module


def new_gear(owner,**overrides):
    id=uid()
    data={"id":id,"generated":True,"name":"Nightwatch Metro Coat","slot":"armor","rank":2,
          "rarity":4,"level":11,"required_level":8,"bonuses":{"hp":18,"defense":3},"set_id":"nightwatch",
          "visual":"a midnight blue vintage metro coat","image":None,"description":"A deterministic placeholder item.",
          "seed":1802,"equipped_to":None,"generation":{"status":"queued"}}
    data.update(overrides)
    return Entry(id=id,owner=owner,kind="gear",name=data["name"],data=data)


@pytest.fixture
def isolated(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'gear-generation.sqlite'}")
    Base.metadata.create_all(eng)
    sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(gg,"Session",sessions)
    folder=tmp_path/"media";folder.mkdir()
    monkeypatch.setattr(media_module,"MEDIA",folder)
    with sessions() as db:
        a=Account(username="gear-a",password="test",display="A",settings=default_generation_settings())
        b=Account(username="gear-b",password="test",display="B",settings=default_generation_settings())
        db.add_all([a,b]);db.flush()
        item=new_gear(a.id)
        db.add(item);db.commit()
        yield sessions,a.id,b.id,item.id
    eng.dispose()


def test_graph_and_description_use_existing_models_and_item_only():
    item=new_gear("test").data
    settings=default_generation_settings()
    settings.update(height=512,bio_language="de")
    name,p,image_graph,_=gg.graph_for(settings,item,"portrait")
    assert name=="flux_gguf"
    text=image_graph["4"]["inputs"]["text"]
    assert item["name"] in text and "no people" in text and "inventory icon" in text
    assert all(x in text for x in ("centered horizontally and vertically","exact center","uncropped","balanced opposing margins","empty breathing space","medium-gray","no lettering","no extra objects"))
    assert image_graph["6"]["inputs"]["height"]==image_graph["6"]["inputs"]["width"]==256
    assert image_graph["1"]["inputs"]["unet_name"]==settings["model"]
    _,_,bio_graph,_=gg.graph_for(settings,item,"bio",1)
    inp=bio_graph["1"]["inputs"]
    assert "German" in inp["user_prompt"] and "Item: " in inp["user_prompt"]
    assert inp["model"]==settings["llm_model"] and inp["seed"]==item["seed"]+1
    assert gg.parse_description('text ```json\n{"description":"This coat has a storied past and elegant design."}\n```').startswith("This coat")
    for malformed in ('{"description":"incomplete', '{"description":2}', '{"description":" "}', 'not JSON'):
        with pytest.raises(Exception):gg.parse_description(malformed)


class Fake:
    def __init__(self,sessions,id):
        self.sessions=sessions;self.id=id
        self.submissions=[];self.graphs={};self.fail=True
        self.objects_count=0
    async def objects(self):
        self.objects_count+=1
        return schema()
    async def submit(self,graph):
        id=str(len(self.submissions)+1)
        self.submissions.append(graph)
        self.graphs[id]=graph
        return id
    async def wait(self,pid,progress):
        graph=self.graphs[pid]
        progress("sampling")
        # Simulate the gear's equipped_to being updated while GPU is busy.
        with gg.gear_lock,self.sessions() as db:
            row=db.get(Entry,self.id)
            row.data={**row.data,"equipped_to":"simulated-character-1"}
            db.commit()
        if any(v["class_type"]=="SaveImage" for v in graph.values()):
            return {"9":{"images":[{"filename":"fake.png"}]}}
        if self.fail:
            return {"2":{"text":['{"description": incomplete']}}
        return {"2":{"text":[json.dumps({"description":"The Nightwatch Metro Coat is woven from dark cloth and carries a mysterious past."})]}}
    async def image(self,_):
        buf=io.BytesIO();Image.new("RGB",(256,256),(13,15,20)).save(buf,format="PNG")
        return buf.getvalue()


def test_gpu_queue_preserves_item_and_finished_image_on_retry(isolated,monkeypatch):
    sessions,a_id,b_id,id=isolated
    fake=Fake(sessions,id)
    monkeypatch.setattr(gg,"_client",lambda settings:fake)
    assert gg.claim_gear()==id
    assert not gg.claim_gear()
    asyncio.run(gg.execute_gear(id))
    with sessions() as db:
        item=db.get(Entry,id)
        assert item.data["generation"]["status"]=="failed"
        assert item.data["generation"]["error"]
        assert item.data["equipped_to"]=="simulated-character-1"
        assert item.data["bonuses"]=={"hp":18,"defense":3}
        mid=item.data["image"];assert db.get(Media,mid)
        assert len(fake.submissions)==4 # image, then malformed JSON x3
        with pytest.raises(HTTPException) as e:
            gg.retry(id,None,db,db.get(Account,b_id))
        assert e.value.status_code==404
        acc=db.get(Account,a_id);acc.settings={**acc.settings,"bio_language":"de"};db.commit()
        assert gg.retry(id,None,db,acc)["status"]=="queued"
    fake.fail=False
    assert gg.claim_gear()==id
    asyncio.run(gg.execute_gear(id))
    with sessions() as db:
        item=db.get(Entry,id)
        assert item.data["generation"]["status"]=="complete"
        assert item.data["generation"]["description_generated"]
        assert item.data["image"]==mid and item.data["description"].startswith("The Nightwatch")
        assert item.data["name"]=="Nightwatch Metro Coat"
        assert item.data["bonuses"]=={"hp":18,"defense":3} and item.data["equipped_to"]=="simulated-character-1"
        assert len(list(db.scalars(select(Media))))==1
        assert len(fake.submissions)==5
        assert "German" in fake.submissions[-1]["1"]["inputs"]["user_prompt"]
        with pytest.raises(HTTPException) as e:
            gg.retry(id,None,db,db.get(Account,a_id))
        assert e.value.status_code==409


def test_recovery_resumes_known_prompt_and_never_automatically_repeats_ambiguous_submission(isolated,monkeypatch):
    sessions,a_id,b_id,id=isolated
    with sessions() as db:
        e=db.get(Entry,id)
        e.data={**e.data,"generation":{"status":"running","portrait_prompt_id":"previous-id","settings":default_generation_settings()}}
        uncertain=new_gear(a_id,generation={"status":"running","submitting":True})
        db.add(uncertain)
        db.commit()
        uncertain_id=uncertain.id
    gg.resume_gear_jobs()
    with sessions() as db:
        assert db.get(Entry,id).data["generation"]["status"]=="queued"
        assert db.get(Entry,id).data["generation"]["portrait_prompt_id"]=="previous-id"
        assert db.get(Entry,uncertain_id).data["generation"]["status"]=="failed"
    fake=Fake(sessions,id);fake.fail=False
    _,_,graph,_=gg.graph_for(default_generation_settings(),new_gear(a_id).data,"portrait")
    fake.graphs["previous-id"]=graph
    monkeypatch.setattr(gg,"_client",lambda settings:fake)
    assert gg.claim_gear()==id
    asyncio.run(gg.execute_gear(id))
    assert len(fake.submissions)==1 # only bio, previous prompt resumed
    with sessions() as db:
        assert db.get(Entry,id).data["generation"]["status"]=="complete"
        assert db.get(Entry,id).data["image"]
        assert db.get(Entry,id).data["generation"]["portrait_style"]==gg.LEGACY_PORTRAIT_STYLE


def test_explicit_gray_art_refresh_keeps_old_image_and_lore(isolated,monkeypatch):
    sessions,a_id,b_id,id=isolated
    fake=Fake(sessions,id);fake.fail=False
    monkeypatch.setattr(gg,"_client",lambda settings:fake)
    assert gg.claim_gear()==id;asyncio.run(gg.execute_gear(id))
    with sessions() as db:
        a=db.get(Account,a_id);item=db.get(Entry,id)
        before=copy.deepcopy(item.data)
        assert before["image"] and before["generation"]["portrait_style"]==gg.PORTRAIT_STYLE
        # A previous gray-background prompt is also eligible for explicit refresh.
        d=copy.deepcopy(before);d["generation"]["portrait_style"]=gg.LEGACY_PORTRAIT_STYLE;item.data=d;db.commit()
        assert gg.art_refresh_status(db,a)["missing"]==1
        assert gg.regenerate_images(gg.ArtRefresh(),db,a)["added"]==1
        db.refresh(item);assert item.data["image"]==before["image"]
        assert gg.regenerate_images(gg.ArtRefresh(),db,a)["added"]==0
        with pytest.raises(HTTPException):gg.regenerate_images(gg.ArtRefresh(ids=[id]),db,db.get(Account,b_id))
    # A failed new portrait must retain the original image, not clear it.
    good_image=fake.image
    async def bad_image(_):raise ValueError("node execution error")
    fake.image=bad_image
    assert gg.claim_gear()==id;asyncio.run(gg.execute_gear(id))
    with sessions() as db:
        a=db.get(Account,a_id);item=db.get(Entry,id)
        assert item.data["image"]==before["image"] and item.data["description"]==before["description"]
        assert item.data["generation"]["status"]=="failed"
        gg.retry(id,None,db,a)
    fake.image=good_image
    assert gg.claim_gear()==id;asyncio.run(gg.execute_gear(id))
    with sessions() as db:
        item=db.get(Entry,id);a=db.get(Account,a_id)
        assert item.data["image"]!=before["image"] and item.data["generation"]["portrait_style"]==gg.PORTRAIT_STYLE
        assert item.data["description"]==before["description"] and item.data["bonuses"]==before["bonuses"]
        assert item.data["equipped_to"]==before["equipped_to"]
        assert db.get(Media,before["image"]) # previous image references remain valid
        assert gg.regenerate_images(gg.ArtRefresh(),db,a)["added"]==0
        assert len(fake.submissions)==4 # prior full portrait + lore, then two art-only requests
        assert "medium-gray" in fake.submissions[-1]["4"]["inputs"]["text"]
        assert not any(n["class_type"]=="UDLocalGGUF" for n in fake.submissions[-1].values())
