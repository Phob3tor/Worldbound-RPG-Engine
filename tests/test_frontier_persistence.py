"""Authenticated binding persistence, owned records and real profile archives."""
import uuid
from fastapi.testclient import TestClient
from ud.main import app
from ud.auth import attempts
from ud.db import Account,Session
from ud.content import module_scope

def test_binding_wallet_scope_and_portable():
    attempts.clear()
    with TestClient(app) as a,TestClient(app) as b:
        def call(client,method,path,**kw):
            r=client.request(method,'/api'+path,**kw);assert r.is_success,r.text;return r.json()
        def register(c):
            p=call(c,'POST','/auth/register',json={'username':'frontier-'+uuid.uuid4().hex[:12],'password':'frontier-test-long','module_id':'dead-mans-frontier','game_mode':'sandbox'})
            c.headers['X-UD-Profile']=p['id']
            with Session() as db:
                row=db.get(Account,p['id']);row.training=500;row.settings={**row.settings,'sandbox_free':False};db.commit()
            return p['id']
        source=register(a);register(b)
        ch=call(a,'POST','/characters',json={'seed':98122,'overrides':{'rank':6}})
        path='/characters/'+ch['id']
        bk=path+'/binding'
        assert a.post('/api'+bk,json={'id':'pale_watcher'}).status_code==409
        call(a,'PATCH',path,json={'level':30})
        assert b.get('/api'+bk).status_code==404
        assert b.post('/api'+bk,json={'id':'pale_watcher'}).status_code==404
        before=call(a,'GET',path)['stats']
        first=call(a,'POST',bk,json={'id':'pale_watcher'})
        assert first['cost']==8 and first['training']==492
        assert first['character']['frontier']['selected']['level']==1
        second=call(a,'POST',bk,json={'id':'pale_watcher'})
        assert second['cost']==18 and second['training']==474
        third=call(a,'POST',bk,json={'id':'pale_watcher'})
        assert third['cost']==35 and third['training']==439
        assert third['character']['stats']['defense']>before['defense']
        assert third['character']['stats']['initiative']<before['initiative']
        assert a.post('/api'+bk,json={'id':'pale_watcher'}).status_code==409
        assert a.patch('/api'+path,json={'level':1}).status_code==422
        switched=call(a,'POST',bk,json={'id':'hollow_moon'})
        assert switched['cost']==13 and switched['training']==426
        assert call(a,'GET','/characters?binding=hollow_moon')['total']==1
        data=call(a,'GET','/regional-progress')
        assert {'pale_watcher','hollow_moon'}<=set(data['progress']['known_bindings'])
        raw=a.post('/api/portable/export',json={'kind':'profile'})
        assert raw.is_success,raw.text
        call(b,'POST','/portable/import',files={'file':('profile.zip',raw.content,'application/zip')})
        bs=call(b,'GET','/characters?binding=hollow_moon')['characters']
        assert len(bs)==1 and bs[0]['id']!=ch['id']
        assert set(call(b,'GET','/regional-progress')['progress']['known_bindings'])==set(data['progress']['known_bindings'])
        assert len(data['affiliations'])==12 and data['known_factions']
        assert len(data['bosses'])==20
        wanted=call(a,'GET','/bounties')['bounties'][0]['wanted']
        assert wanted['opponents'] and wanted['opponents'][0]['name'] and wanted['opponents'][0]['species']
        released=call(a,'POST',bk,json={'id':None})
        assert released['cost']==5 and released['character']['frontier']['selected'] is None
