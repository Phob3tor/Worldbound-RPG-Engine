import asyncio, copy, io
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from ud.db import Base, Account, Character, Entry, Media, uid
from ud import enemy_portraits as ep, media
from ud.generation_settings import default_generation_settings
from ud.mock import schema
from ud.rpg import foundation,finalize,local_bio


def test_catalog_is_bounded_and_only_canonical_portraits_are_shared(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'portrait.db'}")
    Base.metadata.create_all(eng);session=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(ep,"Session",session)
    folder=tmp_path/"media";folder.mkdir();monkeypatch.setattr(media,"MEDIA",folder)
    from ud import shared_assets as shared
    modfolder=tmp_path/"underworld-dynasty";modfolder.mkdir();(modfolder/"assets").mkdir()
    monkeypatch.setattr(shared,"module_path",lambda module_id=None:tmp_path/(module_id or "underworld-dynasty"))
    with session() as db:
        a=Account(username="a",password="test",display="A",settings=default_generation_settings())
        b=Account(username="b",password="test",display="B",settings=default_generation_settings())
        db.add_all([a,b]);db.flush();aid,bid=a.id,b.id
        base=foundation(42,"custom",{"rank":2,"archetype":"hacker","gender":"female"})
        st=finalize(base,local_bio(base));c=Character(owner=a.id,name="Saved foe",rank=2,level=1,archetype="hacker",state=st,enemy=True)
        db.add(c);db.commit();cid=c.id
        planned=ep.catalog(db,a);assert next(iter(planned))=="custom:"+cid
        counts=ep.preview(db,a)
        assert counts["missing"]==counts["total"] and counts["categories"]["pool"]["total"]==len(ep.classes())*3*ep.VARIANTS
        assert counts["categories"]["boss"]["total"]==4 and counts["categories"]["campaign"]["total"]>=45
        queued=ep.queue(ep.QueueOptions(),db,a);assert queued["added"]==min(counts["total"],ep.MAX_PENDING)
        assert ep.queue(ep.QueueOptions(),db,a)["added"]==0
        assert ep.preview(db,b)["ready"]==0 and ep.preview(db,b)["queued"]==queued["added"]-1
    class Fake:
        def __init__(self):self.submissions=[];self.fail=False;self.graphs={}
        async def objects(self):return schema()
        async def submit(self,g):
            self.submissions.append(g);pid="p"+str(len(self.submissions));self.graphs[pid]=g;return pid
        async def wait(self,pid,callback):
            if self.fail:raise ValueError("node execution error")
            return {"9":{"images":[{"filename":"fake.png"}]}}
        async def image(self,_):
            buf=io.BytesIO();Image.new("RGB",(64,64),(30,40,50)).save(buf,format="PNG");return buf.getvalue()
    fake=Fake();monkeypatch.setattr(ep,"_client",lambda s:fake)
    id=ep.claim_enemy_portrait()
    with session() as db:assert db.get(Entry,id).data["key"]=="custom:"+cid
    asyncio.run(ep.execute_enemy_portrait(id))
    with session() as db:
        a=db.get(Account,aid);b=db.get(Account,bid);c=db.get(Character,cid)
        assert c.portrait and c.state==st
        assert db.get(Entry,id).data["image"]==c.portrait
        assert ep.preview(db,a)["ready"]==1 and ep.preview(db,b)["ready"]==0
        assert "UNDERWORLD ENEMY PORTRAIT" in fake.submissions[0]["4"]["inputs"]["text"]
        assert not any(n["class_type"]=="UDLocalGGUF" for n in fake.submissions[0].values())
        # Explicitly cancel all but a fixed portrait and pool entry.
        ep.cancel(db,a)
        wanted=["campaign:roses_1:0",ep.pool_key("hacker","female",42)]
        entries=ep._cache(db,a.id)
        for k in wanted:
            row=entries[k];d=copy.deepcopy(row.data);d["generation"]["status"]="queued";row.data=d
        db.commit()
    for _ in wanted:
        asyncio.run(ep.execute_enemy_portrait(ep.claim_enemy_portrait()))
    with session() as db:
        a=db.get(Account,aid);b=db.get(Account,bid)
        raw={"id":None,"name":"Rival","state":st,"portrait":None};before=copy.deepcopy(raw["state"])
        x=ep.apply_enemy_portraits(db,a,[copy.deepcopy(raw)])[0]
        y=ep.apply_enemy_portraits(db,b,[copy.deepcopy(raw)])[0]
        assert x["portrait"] and y["portrait"]==x["portrait"] and shared.is_shared_id(x["portrait"])
        assert x["state"]==before
        assert ep.apply_enemy_portraits(db,a,[copy.deepcopy(raw)])[0]["portrait"]==x["portrait"]
        fixed=ep.apply_enemy_portraits(db,a,[copy.deepcopy(raw)],fixed_key="campaign:roses_1")[0]
        assert fixed["portrait"] and fixed["portrait"]!=x["portrait"]
        snap={"mode":"campaign","mission":"roses_1","units":[{"id":"B0","side":"B","archetype":"hacker","hp":30,"portrait":None}]}
        ep.apply_snapshot_portraits(db,a,snap);assert snap["units"][0]["portrait"]==fixed["portrait"] and snap["units"][0]["hp"]==30
        # A supplied portrait is never replaced, even with a cache hit.
        raw["portrait"]="user-supplied"
        assert ep.apply_enemy_portraits(db,a,[raw],fixed_key="campaign:roses_1")[0]["portrait"]=="user-supplied"


def test_portable_cache_remap_and_recovery(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'recovery.db'}");Base.metadata.create_all(eng);sessions=sessionmaker(eng)
    monkeypatch.setattr(ep,"Session",sessions)
    old="old-char";key=f"custom:{old}"
    raw={"key":key,"kind":"custom","label":"A","spec":{"character_id":old},"image":"old-image","generation":{"status":"running","prompt_id":"private","settings":{"comfy_url":"private"}}}
    out=ep.portable_cache_data(raw,{old},{"old-image"})
    assert out["generation"]=={"status":"complete","step":"imported"} and out["image"]=="old-image"
    out["spec"]["character_id"]="new-char";assert ep.remap_cache_key(out)=="custom:new-char"
    raw["image"]=None;assert ep.portable_cache_data(raw,{old},set())["generation"]["status"]=="cancelled"
    with sessions() as db:
        a=Account(username="a",password="test",display="A",settings={});db.add(a);db.flush()
        known=Entry(owner=a.id,kind=ep.KIND,name="known",data={"generation":{"status":"running","prompt_id":"known"}})
        uncertain=Entry(owner=a.id,kind=ep.KIND,name="uncertain",data={"generation":{"status":"running","submitting":True}})
        db.add_all([known,uncertain]);db.commit();k,u=known.id,uncertain.id
    ep.resume_enemy_portraits()
    with sessions() as db:
        assert db.get(Entry,k).data["generation"]["status"]=="queued"
        assert db.get(Entry,k).data["generation"]["prompt_id"]=="known"
        assert db.get(Entry,u).data["generation"]["status"]=="failed"


def test_full_backup_cancels_only_unfinished_enemy_cache(tmp_path,monkeypatch):
    import sqlite3,zipfile,json
    from ud import backup
    dbpath=tmp_path/"underworld.sqlite3"
    eng=create_engine(f"sqlite:///{dbpath}");Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    with sessions() as db:
        a=Account(username="backup",password="test",display="Backup",settings={});db.add(a);db.flush()
        for kind,name,status in ((ep.KIND,"ready","complete"),(ep.KIND,"waiting","queued"),(ep.KIND,"running","running"),("gear","gear","running")):
            db.add(Entry(owner=a.id,kind=kind,name=name,data={"image":"saved" if name=="ready" else None,"generation":{"status":status,"prompt_id":"private","settings":{"comfy_url":"private"}}}))
        db.commit()
    eng.dispose()
    monkeypatch.setattr(backup,"DATA",tmp_path)
    for name in ("MEDIA","WORKFLOWS","CONTENT"):
        path=tmp_path/name.lower();path.mkdir();monkeypatch.setattr(backup,name,path)
    out=tmp_path/"full.zip";backup.create(out)
    with zipfile.ZipFile(out) as z:
        restored=tmp_path/"restored";restored.write_bytes(z.read("underworld.sqlite3"))
    with sqlite3.connect(restored) as c:
        data={name:json.loads(d) for name,d in c.execute("SELECT name,data FROM entries")}
    assert data["ready"]["image"]=="saved" and data["ready"]["generation"]["status"]=="complete"
    for name in ("waiting","running"):
        g=data[name]["generation"];assert g["status"]=="cancelled" and "settings" not in g and "prompt_id" not in g
    assert data["gear"]["generation"]["status"]=="running"
