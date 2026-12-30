"""Portable profiles maintain pending craft records and generated outputs."""
from fastapi.testclient import TestClient
from ud.main import app
from ud.auth import attempts
from ud.db import Session,Entry,Account
from sqlalchemy import select

def test_arcane_craft_portable_and_scope():
    attempts.clear()
    with TestClient(app) as c:
        def new(name):
            r=c.post('/api/auth/register',json={'username':name,'password':'craft-backup-password','module_id':'arcane-realms','game_mode':'sandbox'}).raise_for_status().json()
            c.headers['X-UD-Profile']=r['id'];return r
        a=new('arcane-craft-portable-src')
        cat=c.get('/api/crafting').raise_for_status().json()
        recipe=next(r for r in cat['recipes'] if r['result']['kind']=='gear' and r.get('duration',0)==0)
        timed=next(r for r in cat['recipes'] if r.get('duration',0)>0)
        def start(r,batch=1):
            req={'recipe':r['id'],'batch':batch}
            p=c.post('/api/crafting/preview',json=req).raise_for_status().json();assert p['can_craft']
            return c.post('/api/crafting/start',json={**req,'preview_token':p['preview_token']}).raise_for_status().json()
        first=start(recipe);done=c.post('/api/crafting/'+first['id']+'/collect').raise_for_status().json()
        assert done['status']=='complete' and done['result']['gear']
        assert c.post('/api/crafting/'+first['id']+'/collect').raise_for_status().json()['result']==done['result']
        pending=start(timed,3);assert pending['status']=='queued'
        c.post('/api/crafting/favorite',json={'recipe':timed['id'],'favorite':True}).raise_for_status()
        data=c.post('/api/portable/export',json={'kind':'profile'}).raise_for_status().content
        c.post('/api/auth/logout').raise_for_status();new('arcane-craft-portable-dst')
        assert c.post('/api/crafting/'+pending['id']+'/collect').status_code==404
        r=c.post('/api/portable/import',files={'file':('backup.zip',data,'application/zip')})
        assert r.is_success,r.text
        out=c.get('/api/crafting').raise_for_status().json()
        assert timed['id'] in out['favorites']
        complete=next(j for j in out['jobs'] if j['recipe_id']==recipe['id'])
        queued=next(j for j in out['jobs'] if j['recipe_id']==timed['id'])
        assert complete['status']=='complete' and queued['status'] in ('queued','ready')
        assert complete['id']!=first['id'] and queued['id']!=pending['id']
        assert complete['result']['gear']!=done['result']['gear']
        assert c.get('/api/gear').raise_for_status().json()['total']==1
        assert c.post('/api/portable/import',files={'file':('backup.zip',data,'application/zip')}).status_code==422
