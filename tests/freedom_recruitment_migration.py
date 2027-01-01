"""Genuine v1.19 earned Standard draws, including a failed portrait-complete job and an outstanding draw, upgraded in a separate disposable database."""
from freedom_migration import *
from ud.db import migrate,Session,Account,Job,Character,uid
from ud.content import module_scope
from ud import jobs,mock
from ud.auth import attempts
from ud.rpg import foundation
from unittest.mock import patch
import asyncio,copy

class MockComfy:
    async def objects(self):return mock.schema()
    async def submit(self,g):
        pid=uid();await mock.execute(pid,'migration',g);return pid
    async def wait(self,pid,callback=None):return mock.history[pid]['outputs']
def run_job(id):
    with patch.object(jobs,'client',lambda s:MockComfy()):asyncio.run(jobs.execute_job(id))
def state(c,aid):
    with Session() as db:
        a=db.get(Account,aid)
        return {'account':aid,'tokens':a.recruit_tokens,'pity':a.settings.get('pity_counts',{}),'jobs':{j.id:{'payload':j.payload,'status':j.status,'result':j.result} for j in db.query(Job).filter_by(owner=aid)},'characters':{x.id:{'rank':x.rank,'state':x.state,'portrait':x.portrait} for x in db.query(Character).filter_by(owner=aid)}}
def login(c):
    attempts.clear();a=request(c,'POST','auth/login',json={'username':'old-earned-recruits-120','password':PASSWORD}).json();c.headers['X-UD-Profile']=a['id'];return a

def before(c):
    a=request(c,'POST','auth/register',json={'username':'old-earned-recruits-120','password':PASSWORD,'module_id':'underworld-dynasty','game_mode':'progression'}).json();aid=a['id'];c.headers['X-UD-Profile']=aid
    request(c,'PATCH','settings',json={'comfy_mode':'mock'})
    with module_scope('underworld-dynasty'):
        seeds={}
        for i in range(5000):
            v=foundation(i,'standard')['rank'];seeds.setdefault(v,i)
            if {1,2,3}<=set(seeds):break
    assert {1,2,3}<=set(seeds),seeds
    with Session() as db:
        a=db.get(Account,aid);a.recruit_tokens={**a.recruit_tokens,"mythic":2};db.commit()
    ids=[]
    for token,rank in [("standard",3),("mythic",6),("standard",2),("standard",1),("standard",1)]:
        with patch.object(jobs.secrets,'randbelow',lambda n:seeds.get(rank,123)):id=request(c,'POST','jobs',json={'token':token,'count':1}).json()['ids'][0]
        ids.append(id)
        with Session() as db:assert db.get(Job,id).payload['base']['rank']==rank
        with Session() as db:
            j=db.get(Job,id);buf=io.BytesIO();Image.new('RGB',(96,96),(61,75,90)).save(buf,format='JPEG')
            from ud.media import store_image
            mid=store_image(db,aid,buf.getvalue());j.result={'portrait':mid,'metadata':{'portrait':{'fixture':True}}};db.commit()
            if len(ids)==4:j.status='failed';j.step='failed';j.error='synthetic stopped after portrait';db.commit()
        if len(ids)<=3:
            run_job(id)
            with Session() as db:assert db.get(Job,id).status=='complete',db.get(Job,id).error
    before=state(c,aid);before['history']=request(c,'GET','recruitment-history').json();before['ids']=ids
    assert set(x['rank'] for x in before['characters'].values())=={2,3,6} and before['tokens']['standard']==6 and before['tokens']['mythic']==1
    assert set(j['payload']['paid_token'] for j in before['jobs'].values())=={'standard','mythic'}
    assert before['jobs'][ids[3]]['status']=='failed' and before['jobs'][ids[4]]['status']=='queued'
    (DATA/'recruitment-before.json').write_text(json.dumps(before));print('PASS genuine 1.19 progression Standard/Mythic draws at 2/3/6 stars, five token spends and old pity/history, partial failed and queued jobs',flush=True)
def after(c):
    a=login(c);o=json.loads((DATA/'recruitment-before.json').read_text());aid=a['id'];saved=state(c,aid)
    assert saved['tokens']==o['tokens'] and saved['pity']==o['pity'];assert saved['characters']==o['characters'];assert saved['jobs']==o['jobs'];assert request(c,'GET','recruitment-history').json()==o['history']
    # Retry already paid failed job; keep exact original seed/rank/potential/name and portrait.
    id=o['ids'][3]
    with Session() as db:jobs._retry(id,{},db,db.get(Account,aid))
    run_job(id);run_job(o['ids'][4]);current=state(c,aid)
    for id in o['ids'][3:]:
        row=current['jobs'][id];old=o['jobs'][id];assert row['status']=='complete',row
        assert row['payload']['base']==old['payload']['base'];assert row['result']['portrait']==old['result']['portrait'];assert current['characters'][id]['rank']==old['payload']['base']['rank']
        for field in ('age','actual_age','apparent_age'):
            if field in old['payload']['base']:assert current['characters'][id]['state'].get(field)==old['payload']['base'][field],field
    assert current['tokens']==o['tokens'] and current['pity']==o['pity'];assert len(current['characters'])==5
    for id in o['ids'][:3]:assert current['characters'][id]==o['characters'][id]
    print('PASS 1.20 upgrade retained exact 2/3/6-star old Standard/Mythic characters, five token spends, raw pity and full historical records; failed/queued paid jobs complete once with unchanged bases and portraits',flush=True)
if __name__=='__main__':
    migrate();c=TestClient(app);{'before':before,'after':after}[os.environ['WB_UPGRADE_PHASE']](c)
