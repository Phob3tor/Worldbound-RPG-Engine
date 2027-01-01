"""Synthetic genuinely shipped 1.20 Custom save; exact 1.21 restore, no inference."""
from fluid_migration import *
from fluid_custom_portable import register_profile,make_rules,wallet,actual_job,export,import_profile
from fluid_recruitment_migration import run_job
from ud.db import Session,Job,migrate
from ud.auth import attempts
import copy
phase=os.environ['WB_UPGRADE_PHASE']
migrate()
c=TestClient(app)
if True:
 if phase=='before':
  rules=make_rules(c,'underworld-dynasty',6,11);a=register_profile(c,'migration-custom-mode','custom',rules=rules);aid=a['id']
  request(c,'PATCH','settings',json={'comfy_mode':'mock'})
  start=request(c,'GET','custom-game').json();job=request(c,'POST','jobs',json={'token':'standard','count':1}).json()['ids'][0];old=actual_job(job,aid);assert old['payload']['base']['rank']==6
  with Session() as db:
   j=db.get(Job,job);buf=io.BytesIO();Image.new('RGB',(96,96),(55,68,72)).save(buf,format='JPEG');from ud.media import store_image
   mid=store_image(db,aid,buf.getvalue());j.result={'portrait':mid,'metadata':{'portrait':{'fixture':True}}};j.status='failed';j.step='failed';j.error='synthetic stopped after completed portrait';db.commit()
  request(c,'POST','custom-game/presets',json={'name':'Legacy mythic Standard','rules':rules})
  new=copy.deepcopy(rules);new['recruitment']['rarity_probabilities']['standard']={k:100 if k=='1' else 0 for k in rules['recruitment']['rarity_probabilities']['standard']};new['recruitment']['pity']['standard']['rank']=1
  updated=request(c,'PUT','custom-game',json={'revision':start['revision'],'rules':new}).json()
  before={'id':aid,'wallet':wallet(c),'rules':updated,'job':job,'job_snapshot':actual_job(job,aid),'media':mid,'hash':sha(request(c,'GET','media/'+mid).content)}
  (DATA/'custom-mode-before.json').write_text(json.dumps(before));(DATA/'custom-mode-profile.zip').write_bytes(export(c));print('PASS genuine 1.20 Custom rank-6 failed paid job, rule revision changed to rank1, preset, wallet and partial JPEG saved')
 else:
  old=json.loads((DATA/'custom-mode-before.json').read_text());aid=old['id'];attempts.clear();a=request(c,'POST','auth/login',json={'username':'migration-custom-mode','password':PASSWORD}).json();assert a['id']==aid;c.headers['X-UD-Profile']=aid
  assert wallet(c)==old['wallet'];assert_preserved(old['rules'],request(c,'GET','custom-game').json());assert actual_job(old['job'],aid)==old['job_snapshot'];assert sha(request(c,'GET','media/'+old['media']).content)==old['hash']
  request(c,'POST','jobs/'+old['job']+'/retry',json={});run_job(old['job']);done=actual_job(old['job'],aid);assert done['status']=='complete' and done['payload']['base']==old['job_snapshot']['payload']['base'];assert wallet(c)==old['wallet'];char=request(c,'GET','characters/'+old['job']).json();assert char['rank']==6 and char['state']['age']==done['payload']['base']['age'];assert char['portrait']==old['media']
  target=TestClient(app);register_profile(target,'migration-custom-restored','custom',rules=make_rules(target,'underworld-dynasty',2,20));r=import_profile(target,(DATA/'custom-mode-profile.zip').read_bytes());assert r.is_success,r.text;assert wallet(target)==old['wallet'];assert_preserved(old['rules'],request(target,'GET','custom-game').json());assert target.get('/api/media/'+old['media']).status_code==404
  print('PASS 1.20→1.21 Custom mode actual saved rule revision/preset/wallet/old paid rank6 and JPEG; retry charged nothing, portable restore isolates profile')
