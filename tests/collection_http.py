"""Real owner-scoped API and portable collection/notification persistence."""
import os,time,httpx,io,zipfile,json,sqlite3
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18094")
@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=60,trust_env=False) as c:
        me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","game_mode":"sandbox"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=me["id"]
        c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
        yield c
def get(c,p):return c.get("/api"+p).raise_for_status().json()
def post(c,p,json=None):return c.post("/api"+p,json=json).raise_for_status().json()
def wait(f,pred):
    until=time.monotonic()+120
    while time.monotonic()<until:
        x=f()
        if pred(x):return x
        time.sleep(.3)
    raise AssertionError(str(x)[:500])
with client("collection-http") as c:
    empty=get(c,"/collection")
    assert empty["history_count"]==0 and all(x["discovered"]==0 for x in empty["completion"].values())
    assert get(c,"/notifications")=={"preferences":{"recruits":False,"expeditions":False,"rewards":False},"items":[],"unread":0,"total":0}
    c.patch("/api/notifications/preferences",json={"recruits":True,"rewards":True,"expeditions":True}).raise_for_status()
    ins=get(c,"/notifications");login=next(n for n in ins["items"] if n["id"].startswith("reward:login:"))
    marked=post(c,"/notifications/action",{"action":"read","ids":[login["id"]]})
    assert next(n for n in marked["items"] if n["id"]==login["id"])["read"]
    assert not any(n["id"]==login["id"] for n in post(c,"/notifications/action",{"action":"dismiss","ids":[login["id"]]})["items"])
    post(c,"/examples");ms=[x["id"] for x in get(c,"/characters?sort=power&limit=5")["characters"]]
    g=get(c,"/collection");assert g["completion"]["abilities"]["discovered"]>0 and g["completion"]["factions"]["owned"]>0
    d=post(c,"/battles",{"mode":"arena","members":ms,"size":1,"rank":1,"level":1,"seed":471,"control":"auto"})
    b=post(c,"/battles/"+d["id"]+"/move",{"auto":True,"steps":1000,"revision":0});assert b["winner"]=="A"
    items=b["rewards"]["loot"];assert items
    item=items[0];iid=item["id"]
    row=get(c,"/collection/loot?rarity="+str(item["rarity"])+"&source=arena")["items"]
    assert any(x["item_id"]==iid and x["evidence"]=="recorded" and x["owned"] for x in row)
    actual=wait(lambda:get(c,"/gear/"+iid),lambda x:x["generation"]["status"]=="complete")
    assert actual["image"]
    post(c,"/gear/"+iid+"/dismantle",{"confirm":True,"revision":0})
    hist=get(c,"/collection/loot");saved=next(x for x in hist["items"] if x["item_id"]==iid)
    assert not saved["owned"] and saved["image"]==actual["image"]
    assert c.get("/api/media/"+saved["image"]).is_success
    assert any(x["discovered"] for x in get(c,"/collection")["types"])
    job=post(c,"/jobs",{"token":"standard","count":1})
    n=wait(lambda:get(c,"/notifications"),lambda x:any(n["category"]=="recruits" for n in x["items"]))
    recruiter=next(x for x in n["items"] if x["category"]=="recruits")
    post(c,"/notifications/action",{"action":"read","ids":[recruiter["id"]]})
    # Start using the real expedition API, then simulate an elapsed deadline
    # only in the isolated test database (no developer timer cheats in app).
    e=post(c,"/expeditions",{"route":"courier","members":[ms[0]]})
    with sqlite3.connect(os.path.join(os.environ["UD_DATA"],"underworld.sqlite3")) as sq:
        sq.execute("UPDATE entries SET data=json_set(data,'$.ends',?,'$.started',?) WHERE id=? AND kind='expedition'",(time.time()-1,time.time()-901,e["id"]));sq.commit()
    assert any(x["category"]=="expeditions" for x in get(c,"/notifications")["items"])
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        data=json.loads(z.read("data.json"))
        assert any(e["kind"]=="collection_loot" and e["data"]["item_id"]==iid for e in data["entries"])
        assert any(e["kind"]=="notification_state" for e in data["entries"])
    with client("collection-other") as other:
        assert get(other,"/collection")["history_count"]==0
        assert get(other,"/notifications")["total"]==0
        assert c.get("/api/media/"+saved["image"]).is_success and other.get("/api/media/"+saved["image"]).status_code==404
        r=other.post("/api/portable/import",files={"file":("collection.zip",archive,"application/zip")});assert r.is_success,r.text
        new=get(other,"/collection/loot")
        old=next(x for x in new["items"] if x["origin"]==saved["origin"])
        assert not old["owned"] and old["image"]!=saved["image"] and len(new["items"])==len(hist["items"])
        assert other.get("/api/media/"+old["image"]).is_success
        assert get(other,"/collection")["completion"]["abilities"]["discovered"]>=g["completion"]["abilities"]["discovered"]
        notifs=get(other,"/notifications")
        assert notifs["preferences"]=={"recruits":True,"expeditions":True,"rewards":True}
        assert not any(x["id"]==login["id"] for x in notifs["items"])
        assert any(x["category"]=="recruits" and x["read"] for x in notifs["items"])
    print("PASS actual HTTP loot acquisition, generated salvage art retention, collection evidence and owner isolation, notification preferences/read/dismiss and real recruitment/expedition, portable history/media/notification remap")
