import json
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from collections import Counter
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base, Account, Character, Job
from ud.generation_settings import default_generation_settings
from ud.content import read, pack_context
from ud.names import choose_name,name_key,name_text
from ud.rpg import foundation,biography_prompt,parse_bio,finalize,local_bio
from ud.jobs import Recruit, ClearQueue, recruit, clear_queue, jobs, retry
from ud.packs import validate

def test_names_and_model_precedence():
    n=read("names")
    assert len(n["first"])>=650 and len(n["last"])>=700
    assert len(n["first"])*len(n["last"])==489830
    assert validate({"names":n})
    used=set()
    for i in range(1000):
        b=foundation(i)
        pair=choose_name(b,used)
        assert pair["first_name"] in n.get("first_"+b["gender"], n["first"])
        assert pair["last_name"] in n["last"]
    assert len(used)==1000
    base=foundation(42);base["assigned_name"]={"first_name":"Élodie","last_name":"McCarthy"}
    prompt=biography_prompt(base)
    assert '"first_name": "Élodie"' in prompt and '"last_name": "McCarthy"' in prompt
    wrong={"first_name":"jasper","last_name":"grey","biography":"jasper grey grew up locally.","personality":"kind","motivation":"a new home","alias":"None"}
    result=parse_bio(json.dumps(wrong),base["assigned_name"])
    assert result["first_name"]=="Élodie" and result["last_name"]=="McCarthy"
    assert result["biography"]=="Élodie McCarthy grew up locally." and result["alias"]==""
    wrong.pop("first_name");wrong.pop("last_name")
    assert parse_bio(json.dumps(wrong),base["assigned_name"])["first_name"]=="Élodie"
    with pytest.raises(Exception):parse_bio('{"first_name":"Jasper"}',base["assigned_name"])

def test_custom_pool_exhaustion():
    t=pack_context.set({"names":{"first":["jane","Jane"],"last":["doe"],"alias":["Ghost"]}})
    try:
        b={"seed":100,"gender":"female"}
        assert choose_name(b)=={"first_name":"Jane","last_name":"Doe"}
        with pytest.raises(ValueError):choose_name(b,{name_key("JANE DOE")})
    finally:pack_context.reset(t)

def test_queue_reservations_clear_scope_and_stats(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'tests.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    Session=sessionmaker(engine,expire_on_commit=False)
    with Session() as db:
        a=Account(username="a",password="test",display="A",settings=default_generation_settings())
        b=Account(username="b",password="test",display="B",settings=default_generation_settings())
        db.add_all([a,b]);db.commit()
        a_id,b_id=a.id,b.id
        # A manually created name with different case is still reserved.
        base=foundation(123);pair=choose_name(base);st=finalize(base,local_bio({**base,"assigned_name":pair}))
        character=Character(owner=a.id,name=name_text(pair).lower(),rank=st["rank"],level=1,archetype=st["archetype"],state=st)
        db.add(character);db.commit();cid=character.id
    def enqueue(_):
        with Session() as db:return recruit(Recruit(count=20,seed=123),db,db.get(Account,a_id))["ids"]
    with ThreadPoolExecutor(max_workers=3) as pool:
        ids=[j for item in pool.map(enqueue,range(3)) for j in item]
    with Session() as db:
        a,b=db.get(Account,a_id),db.get(Account,b_id)
        rs=jobs(100,db,a)["jobs"]
        keys={name_key(name_text(j["payload"]["base"]["assigned_name"])) for j in rs}
        assert len(keys)==60 and name_key(name_text(pair)) not in keys
        other=recruit(Recruit(count=1,seed=123),db,b)["ids"][0]
        assert db.get(Job,other).payload["base"]["assigned_name"]==pair
        completed,running,failed=[db.get(Job,i) for i in ids[:3]]
        completed.status="complete";running.status="running";failed.status="failed";db.commit()
        assert clear_queue(ClearQueue(),db,a)=={"cleared":2,"cancelled":0}
        assert jobs(100,db,a)["counts"]=={"queued":57,"running":1}
        assert clear_queue(ClearQueue(include_waiting=True),db,a)=={"cleared":57,"cancelled":57}
        assert jobs(100,db,a)["counts"]=={"running":1}
        assert jobs(100,db,b)["counts"]=={"queued":1}
        assert db.get(Character,cid) and db.get(Job,ids[0]).status=="complete"
        assert db.get(Job,ids[1]).status=="running"
        with pytest.raises(HTTPException):retry(ids[2],{},db,a)
        regeneration=recruit(Recruit(target=cid,generation="bio"),db,a)["ids"][0]
        assert db.get(Job,regeneration).payload["base"]["assigned_name"]==pair
