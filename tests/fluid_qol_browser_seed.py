"""Disposable synthetic test profile, never user's saved database."""
import json,os
from ud.db import migrate,Session,Account,Character,Entry
from ud.auth import ph
from ud.rpg import foundation,finalize,local_bio
assert 'fluid-qol' in os.environ['UD_DATA']
migrate()
with Session() as db:
    a=Account(username='fluid-qol-browser',password=ph.hash('test-password-123'),display='Qol browser',training=100)
    db.add(a);db.flush();ids=[]
    for seed in (211,212):
        base=foundation(seed);state=finalize(base,local_bio(base));c=Character(owner=a.id,name=f'Qol Recruit {seed}',archetype=state['archetype'],rank=state['rank'],level=state['level'],state=state);db.add(c);db.flush();ids.append(c.id)
    db.add(Entry(owner=a.id,kind='team',name='Qol browser squad',data={'name':'Qol browser squad','members':ids,'formation':{ids[0]:'front',ids[1]:'back'},'description':'Browser team','strategy':'balanced','image':None}))
    db.commit();print(json.dumps({'ids':ids}))
