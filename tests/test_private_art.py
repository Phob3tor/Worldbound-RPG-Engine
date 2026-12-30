"""Restyling retains facts, protects manual overrides and scopes old media to its owner."""
import asyncio,io,copy
from PIL import Image
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Character,Media,Job,Entry
from ud import private_art as art,media,jobs
from ud.rpg import foundation,finalize,local_bio
from ud.generation_settings import default_generation_settings
from ud.content import module_scope

def test_personal_restye_and_manual_protection(tmp_path,monkeypatch):
    eng=create_engine("sqlite:///"+str(tmp_path/"db"));Base.metadata.create_all(eng)
    sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(art,"Session",sessions);monkeypatch.setattr(jobs,"Session",sessions)
    (tmp_path/"media").mkdir();monkeypatch.setattr(media,"MEDIA",tmp_path/"media")
    buf=io.BytesIO();Image.new("RGB",(64,64),"red").save(buf,"PNG");raw=buf.getvalue()
    class Fake:
        pass
    async def wait(*args,**kwargs):return {}
    async def download(*args,**kwargs):return raw
    async def release(*args,**kwargs):pass
    monkeypatch.setattr(art,"image_client",lambda s:Fake())
    monkeypatch.setattr(art,"wait_image",wait);monkeypatch.setattr(art,"download_image",download);monkeypatch.setattr(art,"release_after_image",release)
    monkeypatch.setattr(art,"extract_output",lambda *a:None)
    with module_scope("underworld-dynasty"),sessions() as db:
        a=Account(username="a",display="A",password="x",settings=default_generation_settings())
        b=Account(username="b",display="B",password="x",settings=default_generation_settings())
        db.add_all([a,b]);db.flush()
        old=media.store_image(db,a.id,raw);manual=media.store_image(db,a.id,raw)
        base=foundation(42,"standard");state=finalize(base,local_bio(base))
        c=Character(owner=a.id,name="A",rank=state["rank"],archetype=state["archetype"],state=state,portrait=old)
        m=Character(owner=a.id,name="M",rank=state["rank"],archetype=state["archetype"],state={**state,"private_art_manual":True},portrait=manual)
        db.add_all([c,m]);db.flush()
        db.add(Job(owner=a.id,status="complete",payload={},result={"portrait":old}))
        db.commit()
        targets=art.private_targets(db,a)
        assert [x["key"] for x in targets]==[c.id]
        assert art.private_targets(db,b)==[]
        t=targets[0];assert art.queue_private_target(db,a,t,a.settings,"one")=="queued";db.commit()
        j=art._job(db,a,t,"one")
        art.private_control(db,a,"one","pause");assert j.status=="paused"
        art.private_control(db,a,"one","resume");assert j.status=="queued";db.commit()
        jid=j.id;cid=c.id;aid=a.id;bid=b.id
        assert art.private_target_status(db,a,t,"one")=="queued"
    with module_scope("underworld-dynasty"):
        asyncio.run(jobs.execute_job(jid))
    with sessions() as db:
        c=db.get(Character,cid);a=db.get(Account,aid);b=db.get(Account,bid);j=db.get(Job,jid)
        assert j.status=="complete",j.error
        assert c.portrait!=old and c.state["identity"]==state["identity"]
        assert c.state["private_art_history"][0]["id"]==old
        assert art._entity(db,b,"private_character",cid) is None
        art.choose_variant("private_character",cid,art.SelectVariant(id=old),db,a)
        assert c.portrait==old and art._variants(db,a,c,"private_character")["variants"]

def test_private_equipment_avatar_plan(tmp_path,monkeypatch):
    eng=create_engine("sqlite:///"+str(tmp_path/"db"));Base.metadata.create_all(eng)
    sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(art,"Session",sessions);monkeypatch.setattr(jobs,"Session",sessions)
    (tmp_path/"media").mkdir();monkeypatch.setattr(media,"MEDIA",tmp_path/"media")
    buf=io.BytesIO();Image.new("RGB",(64,64),"gray").save(buf,"PNG");raw=buf.getvalue()
    async def wait(*args,**kwargs):return {}
    async def download(*args,**kwargs):return raw
    async def release(*args,**kwargs):pass
    monkeypatch.setattr(art,"image_client",lambda s:object())
    monkeypatch.setattr(art,"wait_image",wait);monkeypatch.setattr(art,"download_image",download);monkeypatch.setattr(art,"release_after_image",release)
    monkeypatch.setattr(art,"extract_output",lambda *a:None)
    from ud.gear_rules import roll_gear
    from ud.db import uid
    with module_scope("underworld-dynasty"),sessions() as db:
        a=Account(username="a",display="A",password="x",settings=default_generation_settings());db.add(a);db.flush()
        avatar=media.store_image(db,a.id,raw);old=media.store_image(db,a.id,raw)
        a.settings={**a.settings,"avatar":avatar,"private_art_current":{"id":avatar,"subject":"Black coat with silver hair","metadata":{"seed":99}}}
        gear=roll_gear(999);gid=uid();gear.update(id=gid,image=old,generation={"status":"complete","portrait_style":"gray-centered-v2"})
        e=Entry(id=gid,owner=a.id,kind="gear",name=gear["name"],data=gear);db.add(e);db.commit()
        targets=art.private_targets(db,a);assert {t["kind"] for t in targets}=={"private_gear","private_avatar"}
        ids=[]
        for t in targets:
            assert art.queue_private_target(db,a,t,a.settings,"all")=="queued";db.commit()
            ids.append(art._job(db,a,t,"all").id)
        aid=a.id
    for jid in ids:
        with module_scope("underworld-dynasty"):asyncio.run(jobs.execute_job(jid))
    with sessions() as db:
        assert all(db.get(Job,jid).status=="complete" for jid in ids),[db.get(Job,jid).error for jid in ids]
        a=db.get(Account,aid);e=db.get(Entry,gid)
        assert e.data["image"]!=old and e.data["bonuses"]==gear["bonuses"] and e.data["description"]==gear["description"]
        assert a.settings["avatar"]!=avatar and a.settings["private_art_current"]["subject"]=="Black coat with silver hair"
        assert a.settings["private_art_history"][0]["id"]==avatar
        assert e.data["private_art_history"][0]["id"]==old
