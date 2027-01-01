"""Independent actual Custom Game profile portability and isolation, against packaged runtime.
Mock only ComfyUI, never account/rules/queue/portable endpoints.
"""
from freedom_migration import *
from freedom_recruitment_migration import run_job
from ud.db import migrate,Session,Account,Job,Character
from ud.auth import attempts
import copy

def register_profile(c,name,mode,module='underworld-dynasty',rules=None):
    attempts.clear();payload={'username':name,'password':PASSWORD,'module_id':module,'game_mode':mode}
    if rules is not None:payload['custom_rules']=rules
    p=request(c,'POST','auth/register',json=payload).json();c.headers['X-UD-Profile']=p['id'];return p

def make_rules(c,module,rank,starter):
    r=request(c,'GET','custom-game/defaults?module_id='+module).json()['rules'];r=copy.deepcopy(r)
    row=r['recruitment']['rarity_probabilities']['standard'];r['recruitment']['rarity_probabilities']['standard']={k:100 if int(k)==rank else 0 for k in row}
    r['recruitment']['pity']['standard'].update(rank=rank,enabled=True,limit=3,reset_on_success=True)
    r['starter']['tokens']['standard']=starter;r['starter']['points']=starter*2;r['starter']['training']=starter*3;return r

def wallet(c):
    x=request(c,'GET','auth/me').json();return {k:x[k] for k in ('points','training','recruit_tokens','game_mode','module_id')}
def export(c):return request(c,'POST','portable/export',json={'kind':'profile'}).content
def import_profile(c,raw):return c.post('/api/portable/import',files={'file':('fixture.zip',raw,'application/zip')})
def actual_job(id,owner=None):
    with Session() as db:
        q=db.get(Job,id);assert q and (owner is None or q.owner==owner);return {'payload':copy.deepcopy(q.payload),'status':q.status,'result':copy.deepcopy(q.result)}

def check():
    migrate();a,b,sandbox,progression,foreign=(TestClient(app) for _ in range(5))
    r=make_rules(a,'underworld-dynasty',6,11);source=register_profile(a,'freedom-custom-source','custom',rules=r);aid=source['id']
    request(a,'PATCH','settings',json={'comfy_mode':'mock'});start=request(a,'GET','custom-game').json();assert start['rules']==r
    # Real reserved paid recruit, then rule change. Keep snapshot of old rolled rank/age/base.
    id=request(a,'POST','jobs',json={'token':'standard','count':1}).json()['ids'][0];old=actual_job(id,aid);assert old['payload']['base']['rank']==6 and old['payload']['paid_token']=='standard'
    with Session() as db:
        j=db.get(Job,id);buf=io.BytesIO();Image.new('RGB',(96,96),(55,68,72)).save(buf,format='JPEG');from ud.media import store_image
        mid=store_image(db,aid,buf.getvalue());j.result={'portrait':mid,'metadata':{'portrait':{'fixture':True}}};j.status='failed';j.step='failed';j.error='synthetic stopped after completed portrait';db.commit()
    saved=request(a,'POST','custom-game/presets',json={'name':'Legacy mythic Standard','rules':r}).json();preset=saved['presets'][0];preset_json=request(a,'GET','custom-game/presets/'+preset['id']+'/export').json()
    new=copy.deepcopy(r);new['recruitment']['rarity_probabilities']['standard']={k:100 if k=='1' else 0 for k in r['recruitment']['rarity_probabilities']['standard']};new['recruitment']['pity']['standard']['rank']=1
    updated=request(a,'PUT','custom-game',json={'revision':start['revision'],'rules':new}).json();assert updated['revision']==start['revision']+1
    assert actual_job(id,aid)['payload']['base']==old['payload']['base'];assert actual_job(id,aid)['payload']['custom_recruitment']==old['payload']['custom_recruitment'];before=wallet(a);raw=export(a)
    # Old modes remain locked; reject any Custom backup or rule mutation.
    sa=register_profile(sandbox,'freedom-legacy-sandbox','sandbox');pa=register_profile(progression,'freedom-legacy-progression','progression')
    for c in (sandbox,progression):
        w=wallet(c);assert c.get('/api/custom-game').status_code==403;assert c.put('/api/custom-game',json={'revision':1,'rules':new}).status_code==403
        result=import_profile(c,raw);assert result.status_code in (400,409,422),result.text;assert wallet(c)==w
        odds=request(c,'GET','pity').json();assert odds['tokens']['standard']['probabilities']=={str(i):p for i,p in enumerate([65,30,5,0,0,0],1)}
    foreign_rules=make_rules(foreign,'modern-horror',2,3);fa=register_profile(foreign,'freedom-foreign-custom','custom','modern-horror',foreign_rules)
    assert foreign.post('/api/custom-game/import',json={'preset':preset_json}).status_code in (400,409,422)
    assert import_profile(foreign,raw).status_code in (400,409,422)
    target_rules=make_rules(b,'underworld-dynasty',2,20);target=register_profile(b,'freedom-custom-target','custom',rules=target_rules);bid=target['id'];assert wallet(b)['recruit_tokens']['standard']==20
    assert request(b,'GET','custom-game').json()['rules']==target_rules
    imported_preset=request(b,'POST','custom-game/import',json={'preset':preset_json}).json();assert imported_preset['rules']==target_rules and imported_preset['presets'][0]['rules']==r
    assert imported_preset['presets'][0]['id']!=preset['id']
    assert request(a,'GET','custom-game').json()['rules']==new
    response=import_profile(b,raw);assert response.is_success,response.text
    assert wallet(b)==before;cfg=request(b,'GET','custom-game').json();assert cfg['rules']==new and cfg['revision']==updated['revision'] and cfg['presets']==updated['presets']
    # Pending paid recruit must retain originally rolled 6-star state despite
    # current Standard policy now rank1; source job and portrait stay isolated.
    entries=request(b,'GET','jobs').json()['jobs'];j=next(x for x in entries if x['payload'].get('paid_token')=='standard');jid=j['id'];assert jid!=id and j['status']=='cancelled';assert j['payload']['base']==old['payload']['base'];assert j['payload']['custom_recruitment']==old['payload']['custom_recruitment'];assert j['result']['portrait']!=mid
    assert b.get('/api/media/'+mid).status_code==404
    result=b.post('/api/jobs/'+jid+'/retry',json={});assert result.is_success,result.text;run_job(jid)
    completed=actual_job(jid,bid);assert completed['status']=='complete';assert completed['payload']['base']==old['payload']['base'];assert completed['payload']['custom_recruitment']==old['payload']['custom_recruitment'];assert wallet(b)==before
    with Session() as db:q=db.get(Character,jid);assert q.rank==6 and q.state['age']==old['payload']['base']['age'];assert db.query(Character).filter_by(owner=bid).count()==1
    assert actual_job(id,aid)['status']=='failed';assert wallet(a)==before
    duplicate=import_profile(b,raw);assert wallet(b)==before
    with Session() as db:assert db.query(Character).filter_by(owner=bid).count()==1
    print('PASS actual Custom Game full portable restore same module/mode, rule revisions and presets exact, starter replacement not additive, old Sandbox/Progression and cross-module checks, isolated and resumed historical paid rank/age/base/portrait without duplicate tokens or characters',flush=True)
if __name__=='__main__':check()
