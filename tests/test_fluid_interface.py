"""Actual registered fluid interface endpoints, large roster isolation and preferences."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,insert
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Base,Character,Entry,get_db
from ud.auth import account
from ud.main import app
from ud.content import module_scope
from time import perf_counter

def test_fluid_interface_http():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool);Base.metadata.create_all(engine)
    with module_scope("underworld-dynasty"),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="fluid-interface",password="test",display="Interface owner",game_mode="sandbox")
        b=Account(username="fluid-interface-other",password="test",display="Other owner",game_mode="sandbox")
        db.add_all([a,b]);db.flush()
        db.execute(insert(Character),[{"owner":a.id,"name":f"FluidTest {i:05}","rank":1,"archetype":"brawler","state":{},"favorite":i==3} for i in range(10000)])
        db.execute(insert(Character),[{"owner":b.id,"name":"OtherSecretToken","rank":1,"archetype":"brawler","state":{}},
            {"owner":a.id,"name":"ArchivedSecretToken","rank":1,"archetype":"brawler","state":{},"archived":True}])
        db.execute(insert(Entry),[{"owner":a.id,"kind":"gear","name":f"FluidGear {i:05}","data":{"slot":"weapon","rarity":1}} for i in range(20000)])
        db.add(Entry(owner=b.id,kind="gear",name="OtherSecretGear",data={}))
        db.add(Entry(owner=a.id,kind="chapter",name="Custom challenge",data={"missions":[{"id":"fluid-mission","name":"SecretTestMission","story":"Owner scene"}]}))
        db.commit()
        selected=[a]
        app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:selected[0]
        client=TestClient(app)
        def request(method,path,data=None,status=200):
            r=client.request(method,"/api"+path,json=data);assert r.status_code==status,r.text;return r.json()
        def search(q,limit=8):return {g["category"]:g for g in request("GET",f"/search?q={q}&limit={limit}")["groups"]}
        try:
            assert request("GET","/ui/preferences")["rosterView"]=="medium"
            p=request("PATCH","/ui/preferences",{"rosterView":"list","widgets":["campaign","favorites"],"page":"Roster","animationSpeed":3})
            assert p["widgets"]==["campaign","favorites"] and p["animationSpeed"]==3
            assert request("PATCH","/ui/preferences",{"navCollapsed":True})["rosterView"]=="list"
            for bad in [{"widgets":["campaign","campaign"]},{"page":"not-a-page"},{"rosterView":"unknown"},{"navCollapsed":"true"},{"unknown":1}]:
                request("PATCH","/ui/preferences",bad,422)
            assert request("GET","/ui/preferences")["navCollapsed"]
            assert search("FluidTest")["characters"]["more"]
            start=perf_counter();matches=search("FluidTest",3);ms=(perf_counter()-start)*1000
            assert len(matches["characters"]["results"])==3
            assert len(search("FluidGear",4)["equipment"]["results"])==4
            assert not search("OtherSecretToken") and not search("OtherSecretGear") and not search("ArchivedSecretToken")
            assert search("SecretTestMission")["missions"]["results"][0]["id"]=="fluid-mission"
            assert search("Rewards Center")["areas"]["results"][0]["page"]=="Rewards Center"
            assert search("brawler")["classes"]["results"]
            d=request("GET","/ui/dashboard?widgets=favorites,campaign")
            assert set(d)=={"favorites","campaign"} and len(d["favorites"])==1
            assert d["favorites"][0]["name"]=="FluidTest 00003"
            all_widgets=request("GET","/ui/dashboard")
            assert isinstance(all_widgets["daily"],list) and "resources" in all_widgets
            request("GET","/ui/dashboard?widgets=invalid",status=422)
            selected[0]=b
            assert request("GET","/ui/preferences")["rosterView"]=="medium"
            assert not search("FluidTest") and not search("FluidGear") and not search("SecretTestMission")
            assert search("OtherSecretToken")["characters"]["results"]
            print(f"10k character + 20k gear owner search, warm capped result: {ms:.1f} ms")
        finally:app.dependency_overrides.clear()
