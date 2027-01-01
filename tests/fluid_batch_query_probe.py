"""Measure legacy per-row selection and final batched query on 100 actual items."""
from sqlalchemy import create_engine,event
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Entry,uid
from ud import gear
from ud.gear_rules import roll_gear
engine=create_engine('sqlite://');Base.metadata.create_all(engine)
with sessionmaker(engine,expire_on_commit=False)() as db:
    a=Account(username='batch',password='test',display='Batch');db.add(a);db.flush()
    ids=[]
    for i in range(100):
        d=roll_gear(i);id_=uid();d.update(id=id_);db.add(Entry(id=id_,owner=a.id,kind='gear',name=d['name'],data=d));ids.append(id_)
    db.commit();count=[0]
    def counter(*args):count[0]+=1
    event.listen(engine,'before_cursor_execute',counter)
    def old():
        rows=[]
        for id_ in ids:
            row=gear.gear_row(db,id_,a.id);db.refresh(row);rows.append(row)
        return gear._batch_preview(db,a,rows)
    db.expire_all();count[0]=0;before=old();old_sql=count[0]
    db.expire_all();count[0]=0;after=gear.batch_preview(gear.GearBatch(ids=ids,action='dismantle'),db,a);new_sql=count[0]
    assert before==after and len(after['eligible_items'])==100
    assert old_sql>=100 and new_sql<=6,(old_sql,new_sql)
    print(f'PASS identical 100-item batch preview, SQL statement count {old_sql} before → {new_sql} after')
