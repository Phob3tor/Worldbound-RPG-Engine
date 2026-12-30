import asyncio,copy,io
from pathlib import Path
from PIL import Image,ImageDraw
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Entry,Media
from ud import mission_backgrounds as mb,media
from ud.generation_settings import default_generation_settings
from ud.mock import schema


def test_landscape_cache_regeneration_and_portability(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'scene.db'}");Base.metadata.create_all(eng)
    sessions=sessionmaker(eng,expire_on_commit=False);monkeypatch.setattr(mb,"Session",sessions)
    folder=tmp_path/"media";folder.mkdir();monkeypatch.setattr(media,"MEDIA",folder)
    from ud import shared_assets as shared
    modfolder=tmp_path/"underworld-dynasty";modfolder.mkdir();(modfolder/"assets").mkdir()
    monkeypatch.setattr(shared,"module_path",lambda module_id=None:tmp_path/(module_id or "underworld-dynasty"))
    with sessions() as db:
        a=Account(username="a",password="test",display="A",settings=default_generation_settings())
        b=Account(username="b",password="test",display="B",settings=default_generation_settings())
        db.add_all([a,b]);db.flush();aid,bid=a.id,b.id;db.commit()
        items=mb.catalog(db,a);assert len(items)>=399
        assert set(mb.CATEGORIES)<={k.split(":")[0] for k in items}<=set(mb.ALL_CATEGORIES)
        assert sum(v["category"] in ("generic","campaign","boss","raid") for v in items.values())==53
        assert sum(v["category"]=="ability" for v in items.values())==202
        assert sum(v["category"]=="reward" for v in items.values())==77
        assert mb.preview(db,a)["missing"]==len(items)
        # Inspect actual configured FLUX text nodes for each icon category
        # (token, currency, material, class, ability, status and faction).
        for category in mb.ICON_CATEGORIES:
            item=next(v for v in items.values() if v["category"]==category)
            settings=mb._settings(a,768,256)
            _,_,graph,_=mb.graph_for(settings,{**item,"prompt":mb.prompt_for(item),"seed":42})
            text=graph["4"]["inputs"]["text"]
            assert all(x in text for x in ("UNDERWORLD ASSET ICON.","centered horizontally and vertically","exact center","uncropped","balanced opposing margins","empty breathing space","medium-gray","no lettering","bottom or edge"))
            assert graph["6"]["inputs"]["width"]==graph["6"]["inputs"]["height"]==256
        # Landscape and reward backgrounds should not acquire icon framing.
        for category in ("generic","campaign","boss","raid","reward"):
            text=mb.prompt_for(next(v for v in items.values() if v["category"]==category))
            assert "UNDERWORLD LOCATION BACKGROUND." in text and "centered horizontally and vertically" not in text
        key="campaign:roses_1"
        assert mb.queue(mb.QueueOptions(keys=[key],width=768),db,a)["added"]==1
        assert mb.queue(mb.QueueOptions(keys=[key],width=768),db,a)["added"]==0
        assert mb.background_for(db,a,key) is None
    class Fake:
        def __init__(self):self.graphs=[];self.fail=False
        async def objects(self):return schema()
        async def submit(self,g):self.graphs.append(g);return str(len(self.graphs))
        async def wait(self,pid,callback):
            if self.fail:raise ValueError("node execution error")
            return {"9":{"images":[{"filename":"fake.png"}]}}
        async def image(self,_):
            buf=io.BytesIO();Image.new("RGB",(768,432),(25,40,55)).save(buf,format="PNG");return buf.getvalue()
    fake=Fake();monkeypatch.setattr(mb,"_client",lambda s:fake)
    id=mb.claim_background();asyncio.run(mb.execute_background(id))
    with sessions() as db:
        a=db.get(Account,aid);b=db.get(Account,bid);first=mb.background_for(db,a,key)
        assert first and mb.background_for(db,b,key)==first and shared.is_shared_id(first)
        g=fake.graphs[0]
        assert g["6"]["inputs"]["width"]==768 and g["6"]["inputs"]["height"]==432
        assert "UNDERWORLD LOCATION BACKGROUND" in g["4"]["inputs"]["text"]
        assert not any(n["class_type"]=="UDLocalGGUF" for n in g.values())
        assert shared.shared_path(a.module_id,first).is_file()
        assert mb.queue(mb.QueueOptions(keys=[key],regenerate=True),db,a)["added"]==1
        assert mb.background_for(db,a,key)==first
    fake.fail=True;assert mb.claim_background()==id;asyncio.run(mb.execute_background(id))
    with sessions() as db:
        a=db.get(Account,aid);assert mb.background_for(db,a,key)==first
        assert mb.preview(db,a)["failed"]==1
        assert mb.queue(mb.QueueOptions(keys=[key],retry_failed=True),db,a)["added"]==1
    fake.fail=False;assert mb.claim_background()==id;asyncio.run(mb.execute_background(id))
    with sessions() as db:
        a=db.get(Account,aid);b=db.get(Account,bid);second=mb.background_for(db,a,key)
        assert second and second!=first and shared.shared_path(a.module_id,first) # old snapshots keep it
        assert len(list(db.scalars(select(Media))))==0
        e=db.get(Entry,id);out=mb.portable_background(e.data,{first,second})
        assert out["image"]==second and out["generation"]["status"]=="complete"
        assert "settings" not in out["generation"] and "prompt_id" not in out["generation"]
        out["spec"]["mission_id"]="new-mission";assert mb.remap_background_key(out)=="campaign:new-mission"
        icon_key="ability:close_quarters"
        assert mb.queue(mb.QueueOptions(keys=[icon_key],width=1024,icon_size=256),db,a)["added"]==1
        e=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==mb.KIND,Entry.name==icon_key))
        settings=e.data["generation"]["settings"]
        assert settings["width"]==settings["height"]==256
        _,p,graph,_=mb.graph_for(settings,e.data)
        assert p["kind"]=="portrait" and "UNDERWORLD ASSET ICON." in graph["4"]["inputs"]["text"]
        assert not any(n["class_type"]=="UDLocalGGUF" for n in graph.values())
        assert mb.asset_map(db,a)["assets"][key]==second
        assert mb.asset_map(db,b)["assets"][key]==second
        # A manual profile override stays private and cannot be overwritten by bulk generation.
        buf=io.BytesIO();Image.new("RGB",(128,128),(40,50,60)).save(buf,"PNG")
        private=media.store_image(db,b.id,buf.getvalue(),"manual.png");db.commit()
        mb.assign_image(mb.AssetImage(key=key,media_id=private),db,b)
        assert mb.asset_map(db,b)["assets"][key]==private and mb.asset_map(db,a)["assets"][key]==second
        assert mb.queue(mb.QueueOptions(keys=[key],regenerate=True),db,b)["added"]==0
        # Simulate an existing, unsubmitted queue item from v1.7.0.
        e.data={**e.data,"prompt":"UNDERWORLD ASSET ICON. Old framing."};db.commit()
        icon_id=e.id
        assert mb.claim_background()==icon_id
        db.refresh(e);assert "centered horizontally and vertically" in e.data["prompt"]
        # A remote prompt already submitted must resume as-is.
        e.data={**e.data,"prompt":"UNDERWORLD ASSET ICON. Old framing.","generation":{**e.data["generation"],"status":"queued","prompt_id":"already-submitted"}};db.commit()
        assert mb.claim_background()==icon_id
        db.refresh(e);assert e.data["prompt"]=="UNDERWORLD ASSET ICON. Old framing." and e.data["generation"]["prompt_id"]=="already-submitted"
        custom={"key":"faction:old-faction","category":"faction","label":"A","scene":"icon","description":"purple emblem",
                "spec":{"id":"old-faction"},"seed":5,"image":second,"generation":{"status":"complete","width":256,"height":256,"settings":{"secret":"private"}}}
        clean=mb.portable_background(custom,{second})
        assert clean["asset_type"]=="icon" and clean["generation"]["height"]==256 and "settings" not in clean["generation"]
        clean["spec"]["id"]="new-faction";assert mb.remap_background_key(clean)=="faction:new-faction"


def test_jpeg_media_atomic_legacy_conversion(tmp_path,monkeypatch):
    folder=tmp_path/"media";folder.mkdir();monkeypatch.setattr(media,"MEDIA",folder)
    owner=folder/"owner";owner.mkdir()
    legacy="a"*32;bad="b"*32
    # Existing detailed legacy WebP image and thumbnail.
    im=Image.new("RGB",(512,288),(24,38,52));d=ImageDraw.Draw(im)
    for i in range(0,512,7):d.line((i,0,511-i,287),fill=(i%255,160,103),width=2)
    im.save(owner/(legacy+".webp"),"WEBP",quality=86)
    thumb=im.copy();thumb.thumbnail((320,320));thumb.save(owner/(legacy+".thumb.webp"),"WEBP",quality=80)
    before=sum(p.stat().st_size for p in owner.glob("*.webp"))
    # Corrupted previous attempt must be repaired from intact legacy source.
    (owner/(legacy+".jpg")).write_bytes(b"partial")
    result=media.convert_legacy_media()
    assert result["converted"]==1 and result["failed"]==0
    assert result["before_bytes"]==before and result["after_bytes"]>0
    assert not list(owner.glob("*.webp"))
    # Unmanaged files are not destructively touched.
    im.save(owner/"personal.webp","WEBP");assert media.convert_legacy_media()["converted"]==0 and (owner/"personal.webp").exists()
    for name,size in ((legacy+".jpg",(512,288)),(legacy+".thumb.jpg",(320,180))):
        with Image.open(owner/name) as restored:assert restored.format=="JPEG" and restored.size==size
    print("legacy fixture:",before,"WebP bytes →",result["after_bytes"],"JPEG bytes")
    assert media.convert_legacy_media()["converted"]==0
    (owner/(bad+".webp")).write_bytes(b"invalid")
    assert media.convert_legacy_media()["failed"]==1 and (owner/(bad+".webp")).exists()
    assert media.media_path("owner",legacy,True).name==legacy+".thumb.jpg"
    # New media storage is actually JPEG, not format/extension mismatch.
    eng=create_engine(f"sqlite:///{tmp_path/'actual.db'}");Base.metadata.create_all(eng)
    with sessionmaker(eng)() as db:
        a=Account(username="test",password="test",display="Test",settings={});db.add(a);db.flush()
        buf=io.BytesIO();im.save(buf,format="PNG")
        mid=media.store_image(db,a.id,buf.getvalue(),"legacy-input.png");db.commit()
        path=media.media_path(a.id,mid)
        with Image.open(path) as actual:assert actual.format=="JPEG"
        assert path.suffix==".jpg" and media.read_media_bytes(a.id,mid)[0]==".jpg"
