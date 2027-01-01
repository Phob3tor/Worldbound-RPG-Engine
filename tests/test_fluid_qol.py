"""Owner-scoped profile features, actual canonical rewards and historical coverage."""
import copy
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Base,Battle,Character,get_db
from ud.auth import account
from ud.main import app
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio,stats

def test_fluid_qol_http():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(engine)
    with module_scope('underworld-dynasty'),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username='qol-owner',password='test',display='Qol owner',training=100)
        b=Account(username='qol-other',password='test',display='Qol other')
        db.add_all([a,b]);db.flush()
        def create(owner,seed):
            base=foundation(seed);state=finalize(base,local_bio(base));c=Character(owner=owner.id,name=f'Qol {seed}',archetype=state['archetype'],rank=state['rank'],level=state['level'],state=state);db.add(c);db.flush();return c
        c=create(a,131);d=create(a,132);e=create(b,133);db.commit()
        selected=[a]
        app.dependency_overrides[get_db]=lambda:db
        app.dependency_overrides[account]=lambda:selected[0]
        client=TestClient(app)
        def request(method,path,data=None,status=200):
            r=client.request(method,'/api'+path,json=data);assert r.status_code==status,r.text;return r.json()
        try:
            filt={'name':'Ready roster','scope':'roster','values':{'rank':'3','trainingReady':True,'groupFilters':{'lineage':'human'}}}
            f=request('POST','/qol/filters',filt);assert f['values']==filt['values']
            assert len(request('GET','/qol/filters?scope=roster'))==1
            invalid={**filt,'values':{'owner':b.id}};request('POST','/qol/filters',invalid,422)
            team={'name':'Test team','members':[c.id,d.id],'formation':{c.id:'front',d.id:'back'}}
            t=request('POST','/teams',team)
            request('PATCH','/teams/'+t['id']+'/favorite',{'favorite':True})
            request('PUT','/teams/'+t['id'],{**team,'description':'Edited'})
            duplicate=request('POST','/teams/'+t['id']+'/duplicate',{})
            assert duplicate['data']['members']==team['members'] and not duplicate['data']['favorite']
            teams=request('GET','/teams');assert teams[0]['id']==t['id'] and teams[0]['favorite']
            p=request('POST','/synergies/preview',{'ids':team['members'],'formation':team['formation']})
            assert p['power']==stats(c.state)['power']+stats(d.state)['power'] and p['members'][0]['formation']=='front'
            assert p['permanent_power_only']
            # No history is no evidence, not implicit zero healing or MVP.
            empty=request('GET','/qol/characters/'+c.id+'/statistics')
            assert empty['history']['retained_matches']==0 and empty['history']['mvp'] is None
            original=[{'id':c.id},{'id':d.id}]
            db.add(Battle(owner=a.id,mode='arena',status='complete',state={'original_a':original,'winner':'A'}))
            db.add(Battle(owner=b.id,mode='arena',status='complete',state={'original_a':original,'winner':'B'}))
            db.commit()
            history=request('GET','/qol/characters/'+c.id+'/statistics')
            assert history['history']['retained_matches']==1 and history['history']['wins']==1
            assert history['history']['healing_received'] is None and history['teammates'][0]['id']==d.id
            available=request('GET','/qol/rewards')
            login=next(x for x in available['ready'] if x['kind']=='login')
            body={'claims':[{'kind':login['kind'],'key':login['key']}]}
            result=request('POST','/qol/rewards/claim',body);assert result['results'][0]['status']=='claimed'
            result=request('POST','/qol/rewards/claim',body);assert result['results'][0]['status']=='unavailable'
            selected[0]=b
            assert request('GET','/qol/filters')==[]
            request('DELETE','/qol/filters/'+f['id'],status=404)
            request('PATCH','/teams/'+t['id']+'/favorite',{'favorite':False},404)
            request('GET','/qol/characters/'+c.id+'/statistics',status=404)
            request('POST','/synergies/preview',{'ids':[c.id]},404)
            selected[0]=a;request('DELETE','/qol/filters/'+f['id'])
        finally:app.dependency_overrides.clear()
    engine.dispose()

def test_filter_portable_profile_roundtrip():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(engine)
    with module_scope('underworld-dynasty'),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username='qol-export',password='test',display='Export')
        b=Account(username='qol-import',password='test',display='Import')
        db.add_all([a,b]);db.commit();selected=[a]
        app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:selected[0]
        client=TestClient(app)
        try:
            settings={'rosterView':'list','rosterDetails':False}
            r=client.patch('/api/ui/preferences',json=settings);assert r.status_code==200,r.text
            source={'name':'Rare gear','scope':'inventory','values':{'rarity':'3','equipped':'false','compatible':False}}
            r=client.post('/api/qol/filters',json=source);assert r.status_code==200,r.text
            r=client.post('/api/portable/export',json={'kind':'profile'});assert r.status_code==200,r.text
            archive=r.content;selected[0]=b
            r=client.post('/api/portable/import',files={'file':('profile.zip',archive,'application/zip')});assert r.status_code==200,r.text
            result=client.get('/api/qol/filters').json();assert len(result)==1
            assert result[0]['name']==source['name'] and result[0]['values']==source['values']
            assert client.get('/api/ui/preferences').json()['rosterView']=='list'
        finally:app.dependency_overrides.clear()
    engine.dispose()
