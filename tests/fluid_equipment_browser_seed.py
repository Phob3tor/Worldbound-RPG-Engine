"""Isolated browser fixture. Run with UD_DATA set to a disposable directory."""
import os,json
from ud.db import migrate,Session,Account,Character,Entry,uid
from ud.auth import ph
from ud.content import ranks
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear,compatible_gear
from ud import gear
assert os.environ.get('UD_DATA') and 'fluid-equip' in os.environ['UD_DATA']
migrate()
with Session() as db:
    a=Account(username='fluid-equip-browser',password=ph.hash('test-password-123'),display='Equipment browser',game_mode='sandbox')
    db.add(a);db.flush()
    base=foundation(555,overrides={'archetype':'brawler','rank':6});base['level']=ranks()[6]['max_level'];st=finalize(base,local_bio(base))
    c=Character(owner=a.id,name='Equipment Recruit',archetype=st['archetype'],state=st,rank=st['rank'],level=st['level'])
    db.add(c);db.flush()
    locked_id=None
    for i in range(25):
        d=roll_gear(333+i*131,enemy_rank=1 if i==0 else 6,level=1 if i==0 else c.level,force_rarity=1 if i==0 else None)
        if not compatible_gear(d,st):continue
        id_=uid();d.update(id=id_);r=Entry(id=id_,owner=a.id,kind='gear',name=d['name'],data=d)
        db.add(r);db.flush()
        if locked_id is None:
            gear.equip(gear.GearEquip(character=c.id,item=id_),db,a);gear.flags(id_,gear.GearFlags(locked=True),db,a);locked_id=id_
    db.commit();print(json.dumps({'character':c.id,'locked':locked_id}))
