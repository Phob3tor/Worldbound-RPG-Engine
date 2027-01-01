import io
from PIL import Image
import pytest
from sqlalchemy import create_engine,insert,select,event
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,uid
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear,item_power,compatible_gear
from ud.gear import list_gear,gear_media
from ud.roster import roster
from ud.collection_gallery import gallery,loot,LOOT
from ud import media,shared_assets

def make_request(etag):
    return Request({"type":"http","headers":[(b"if-none-match",etag.encode())]})

@pytest.fixture
def local(tmp_path):
    e=create_engine("sqlite:///"+str(tmp_path/"fluid.db"));Base.metadata.create_all(e)
    with sessionmaker(e,expire_on_commit=False)() as db:
        a=Account(username="a",password="x",display="A");b=Account(username="b",password="x",display="B");db.add_all([a,b]);db.flush()
        f=foundation(42,overrides={"rank":6});state=finalize(f,local_bio(f));state["level"]=60
        c=Character(owner=a.id,name="Hero",rank=6,level=60,archetype=state["archetype"],state=state);other=Character(owner=b.id,name="Other",rank=6,level=60,archetype=c.archetype,state=state)
        db.add_all([c,other]);db.commit()
        yield db,a,b,c,other
    e.dispose()

def test_exact_paged_inventory_semantics_and_compact_roster(local):
    db,a,b,c,other=local
    pool=[roll_gear(i,i%6+1,i%40+1) for i in range(24)]
    items=[]
    for i in range(210):
        g=dict(pool[i%24]);g.update(id=uid(),favorite=i%3==0,locked=i%5==0,equipped_to=c.id if i%7==0 else None,generation={"status":"queued" if i%11==0 else "complete"})
        items.append(dict(id=g["id"],owner=a.id,kind="gear",name=g["name"],data=g,created=i+1))
    db.execute(insert(Entry),items)
    foreign=dict(items[0]);foreign.update(id=uid(),owner=b.id);db.execute(insert(Entry),[foreign]);db.commit()
    eligible=[r for r in items if r["data"]["favorite"] and not r["data"]["equipped_to"]]
    pending=sum(r["data"]["generation"]["status"]=="queued" for r in items)
    for order,key in (("recent",lambda r:(-r["created"],r["id"])),("rarity",lambda r:(-r["data"]["rarity"],-r["data"]["level"],r["id"])),("power",lambda r:(-item_power(r["data"]),r["id"])),("name",lambda r:(r["name"].casefold(),r["id"]))):
        expected=sorted(eligible,key=key)
        result=list_gear(favorite="yes",equipped="no",sort=order,page=2,limit=9,db=db,a=a,select_all=True)
        assert [x["id"] for x in result["items"]]==[r["id"] for r in expected[9:18]]
        assert result["total"]==len(expected) and result["pending"]==pending and result["selection_ids"]==[x["id"] for x in expected]
    all_=list_gear(page=1,limit=10,db=db,a=a,select_all=True)
    assert all_["total"]==210 and all_["selection_truncated"] and len(all_["selection_ids"])==150
    result=list_gear(db=db,a=a,page=1,limit=150,compatible_character=c.id)
    expected=[r for r in items if r["data"]["rank"]<=c.rank and r["data"].get("required_level",1)<=c.level and compatible_gear(r["data"],c.state)]
    assert result["total"]==len(expected)
    with pytest.raises(HTTPException):list_gear(db=db,a=a,page=1,limit=10,compatible_character=other.id)
    assert list(gear_media(ids=items[0]["id"]+","+foreign["id"],db=db,a=a)["images"])==[items[0]["id"]]
    compact=roster(db=db,a=a,page=1,limit=48,standing_min=0,view="compact")
    assert compact["total"]==1 and compact["characters"][0]["id"]==c.id and "stats" not in compact["characters"][0] and "state" not in compact["characters"][0]

def test_media_private_conditional_and_rebuild_missing_thumb(local,tmp_path,monkeypatch):
    db,a,b,c,other=local
    folder=tmp_path/"media";folder.mkdir();monkeypatch.setattr(media,"MEDIA",folder)
    buf=io.BytesIO();Image.new("RGB",(900,600),(33,99,77)).save(buf,"PNG")
    mid=media.store_image(db,a.id,buf.getvalue(),"manual.png",format="png");db.commit()
    source=folder/a.id/(mid+".png");original=source.read_bytes()
    thumb=folder/a.id/(mid+".thumb.jpg");thumb.unlink()
    response=media.get_image(mid,True,db,a)
    assert thumb.is_file() and source.read_bytes()==original and Image.open(thumb).size==(320,213)
    etag=response.headers["etag"];assert "no-cache" in response.headers["cache-control"]
    assert media.get_image(mid,True,db,a,make_request(etag)).status_code==304
    with pytest.raises(HTTPException) as e:media.get_image(mid,True,db,b,make_request(etag))
    assert e.value.status_code==404
    thumb.write_bytes(b"corrupt")
    with pytest.raises(HTTPException) as e:media.get_image(mid,True,db,a,make_request(etag))
    assert e.value.status_code==404 and source.read_bytes()==original
    # Shared generated media get a missing sidecar, never modify the full image.
    world=tmp_path/"world";world.mkdir();(world/"assets").mkdir()
    monkeypatch.setattr(shared_assets,"module_path",lambda module_id=None:world)
    shared=shared_assets.store_shared(a.module_id,"background","fixture",buf.getvalue(),{})
    f=shared_assets.shared_path(a.module_id,shared,False);small=shared_assets.shared_path(a.module_id,shared,True);small.unlink();raw=f.read_bytes()
    sr=media.get_image(shared,True,db,a);assert f.read_bytes()==raw and sr.path!=f
    assert media.get_image(shared,True,db,b,make_request(sr.headers["etag"])).status_code==200
    transparent=io.BytesIO();Image.new("RGBA",(600,600),(1,2,3,80)).save(transparent,"PNG")
    native=shared_assets.store_shared(a.module_id,"background","native-transparent",transparent.getvalue(),{"format":"png"})
    full=shared_assets.shared_path(a.module_id,native,False);small=shared_assets.shared_path(a.module_id,native,True);small.unlink();original=full.read_bytes()
    r=media.get_image(native,True,db,a)
    with Image.open(r.path) as derived:assert derived.mode=="RGBA" and derived.size==(320,320) and derived.getpixel((0,0))[3]==80
    assert full.read_bytes()==original

def test_collection_window_and_live_mutations(local):
    db,a,b,c,other=local
    assert gallery(db=db,a=a)["history_count"]==0
    for i in range(4):
        g=roll_gear(i);g.update(id=uid(),source={"mode":"campaign"});db.add(Entry(id=g["id"],owner=a.id,kind="gear",name=g["name"],data=g,created=i+1))
    db.commit()
    first=loot(rarity=None,page=1,limit=2,db=db,a=a);second=loot(rarity=None,page=2,limit=2,db=db,a=a)
    assert first["total"]==4 and second["total"]==4 and {r["origin"] for r in first["items"]}.isdisjoint({r["origin"] for r in second["items"]})
    assert loot(rarity=None,page=1,limit=2,db=db,a=b)["total"]==0
    assert gallery(db=db,a=a)["history_count"]==4

def test_actual_http_asset_authorization_and_compact_view(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.db import get_db
    from ud import packs
    engine=create_engine("sqlite:///"+str(tmp_path/"http.db"),connect_args={"check_same_thread":False});Base.metadata.create_all(engine)
    sessions=sessionmaker(engine,expire_on_commit=False)
    monkeypatch.setattr(packs,"Session",sessions)
    folder=tmp_path/"http-media";folder.mkdir();monkeypatch.setattr(media,"MEDIA",folder)
    def override():
        with sessions() as db:yield db
    app.dependency_overrides[get_db]=override
    try:
        a=TestClient(app);b=TestClient(app)
        for i,c in enumerate((a,b)):
            r=c.post("/api/auth/register",json={"username":f"fluid-media-{i}","password":"test-password-123","game_mode":"sandbox","module_id":"underworld-dynasty"})
            assert r.status_code==200,r.text;c.headers["X-UD-Profile"]=r.json()["id"]
        img=io.BytesIO();Image.new("RGB",(800,600),(12,34,56)).save(img,"PNG")
        r=a.post("/api/media",files={"file":("test.png",img.getvalue(),"image/png")});assert r.status_code==200,r.text
        id=r.json()["id"];url=f"/api/media/{id}?thumb=true"
        r=a.get(url);assert r.status_code==200 and Image.open(io.BytesIO(r.content)).size==(320,240)
        tag=r.headers["etag"];assert a.get(url,headers={"If-None-Match":tag}).status_code==304
        assert b.get(url,headers={"If-None-Match":tag}).status_code==404
        assert a.get(f"/api/media/{id}").status_code==200
        assert a.get("/api/characters?view=compact").json()["total"]==0
        assert a.get("/api/gear/media",params={"ids":"unowned"}).json()=={"images":{}}
    finally:
        app.dependency_overrides.clear();engine.dispose()
