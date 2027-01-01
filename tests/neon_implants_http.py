"""Actual profile, implant CRUD/compatibility, mock art, battle snapshot, portable continuation."""
import io,time,os,httpx,copy
from PIL import Image
from contextlib import contextmanager
BASE=os.environ.get('UD_TEST_URL','http://127.0.0.1:18157')
def ok(r):
    assert r.is_success,(r.status_code,r.text[:3000]);return r.json()
@contextmanager
def client(name,module='neon_divide'):
    c=httpx.Client(base_url=BASE,timeout=180,trust_env=False)
    me=ok(c.post('/api/auth/register',json={'username':name+str(time.time_ns()),'password':'test-neon-password','game_mode':'sandbox','module_id':module}))
    c.headers['X-UD-Profile']=me['id']
    try:yield c
    finally:c.close()
def get(c,p):return ok(c.get('/api/'+p))
def post(c,p,b):return ok(c.post('/api/'+p,json=b))
def wait(fn,pred,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=fn()
        if pred(v):return v
        time.sleep(.5)
    raise AssertionError(str(v)[:4000])
def create(c,cl,form,seed,portrait=None):
    return post(c,'characters',{'seed':seed,'overrides':{'rank':5,'archetype':cl,'faction_id':form},**({'portrait':portrait} if portrait else {})})
with client('neon-cyber') as c:
    ok(c.patch('/api/settings',json={'comfy_mode':'mock'}))
    b=io.BytesIO();Image.new('RGB',(192,192),(70,90,120)).save(b,'JPEG')
    mid=ok(c.post('/api/media',files={'file':('portrait.jpg',b.getvalue(),'image/jpeg')}))['id']
    h=create(c,'implant_engineer','humans',11980,mid);cid=h['id'];d=create(c,'signal_hacker','digital_entities',11991)
    assert h['state']['neon_identity']['orig_body_form']=='humans'
    catalog=get(c,'implants');assert len(catalog['categories'])==14
    def acquire(category):
        for i in range(10):
            x=post(c,'implants/acquire',{'category':category})
            if x['facts']['ability']:return x
        raise AssertionError('No component with gift')
    optic=acquire('optical_implants');heart=acquire('synthetic_organs');limb=acquire('cybernetic_limbs');sensor=acquire('sensor_packages')
    # Internal part is never visible; incompatible digital/organic slots fail.
    bad=post(c,'implants/preview',{'character':d['id'],'items':{'left_arm':limb['id']}});assert not bad['allowed']
    req={'character':cid,'items':{'left_eye':optic['id'],'heart':heart['id'],'left_arm':limb['id']}}
    preview=post(c,'implants/preview',req);assert preview['allowed'],preview
    assert len(preview['after']['visible'])==2 and all('heart' not in x.lower() for x in preview['after']['visible'])
    actual=post(c,'implants/apply',req);assert actual==preview['after'] and actual['current_body_form']=='lightly_augmented_humans'
    data=get(c,'characters/'+cid);assert data['implant_effects']==actual and all(x not in data['state']['abilities'] for x in actual['abilities'])
    assert h['state']['neon_identity']==data['state']['neon_identity']
    assert any(v.get('event')=='neon_body_modification' for v in data['state']['history'])
    def latest(id):return next(x for x in get(c,'implants')['items'] if x['id']==id)
    def action(x,what):return post(c,'implants/item/'+x['id']+'/action',{'action':what,'revision':x['revision']})
    x=latest(optic['id']);locked=action(x,'locked');assert locked['locked']
    assert c.post('/api/implants/apply',json={'character':cid,'items':{}}).status_code==409
    assert c.post('/api/implants/item/'+optic['id']+'/action',json={'action':'sell','revision':locked['revision']}).status_code==409
    x=action(locked,'locked');x=action(x,'upgrade');assert x['level']==2
    x=action(x,'repair');assert x['condition']==100
    preset=post(c,'implants/presets',{'name':'Sapphire build',**req});assert preset['items']==req['items']
    # Real battle snapshot contains temporary gifts and cannot change while active.
    battle=post(c,'battles',{'members':[cid],'mode':'arena','control':'auto','size':1,'rank':1,'level':1,'seed':123456,'max_rounds':8})
    unit=next(u for u in battle['units'] if u.get('character')==cid)
    assert optic['facts']['ability'] in unit['implant_abilities']
    assert c.post('/api/implants/apply',json={'character':cid,'items':{}}).status_code==409
    r=battle
    for _ in range(30):
        if r['status']=='complete':break
        r=post(c,'battles/'+r['id']+'/move',{'auto':True,'steps':100,'revision':r.get('revision',0)})
    assert r['status']=='complete'
    assert latest(optic['id'])['condition']==99
    # Image/lore jobs remain optional and retain seed/facts.
    q=post(c,'implants/item/'+optic['id']+'/generate',{})
    q=wait(lambda:latest(optic['id']),lambda x:x['generation']['status'] in ('complete','failed'))
    assert q['generation']['status']=='complete' and q['image'] and q['description'],q
    media=c.get('/api/media/'+q['image']);assert media.is_success and Image.open(io.BytesIO(media.content)).format=='JPEG'
    portrait=get(c,'implants/portrait/'+cid);assert portrait['current']==mid and len(portrait['visible'])==2
    q=post(c,'implants/portrait/'+cid,{})
    q=wait(lambda:get(c,'implants/portrait/'+cid),lambda x:x['status'] in ('complete','failed'))
    assert q['status']=='complete' and q['candidate'] and q['current']==mid,q
    # Original remains on candidate generation, optional acceptance archives previous.
    assert get(c,'characters/'+cid)['portrait']==mid
    candidate=q['candidate'];post(c,'implants/portrait/'+cid+'/accept',{'job':q['job']})
    saved=get(c,'characters/'+cid);assert saved['portrait']==candidate and any(v['id']==mid for v in saved['state']['private_art_history'])
    payload=c.post('/api/portable/export',json={'kind':'profile'}).raise_for_status().content
    with client('neon-cyber-copy') as other:
        assert other.get('/api/media/'+media.headers.get('x-media-id',q['candidate'])).status_code==404
        ok(other.post('/api/portable/import',files={'file':('neon.zip',payload,'application/zip')}))
        restored=get(other,'implants');person=next(x for x in restored['characters'] if x['name']==h['name'])
        assert person['id']!=cid and len(person['installed'])==3 and person['effects']['abilities']==saved['implant_effects']['abilities']
        assert all(v['id'] not in req['items'].values() for v in person['installed'].values())
        p=restored['presets'][0];assert p['character']==person['id'] and p['items']=={slot:x['id'] for slot,x in person['installed'].items()}
        post(other,'implants/apply',{'character':person['id'],'items':{}})
        assert not get(other,'characters/'+person['id'])['implant_effects']['abilities']
    post(c,'implants/apply',{'character':cid,'items':{}})
    post(c,'implants/organic',{'character':cid,'path':'reflex_training'})
    assert get(c,'characters/'+cid)['implant_effects']['organic']=={'reflex_training':1}
    y=latest(sensor['id']);y=action(y,'archive');assert y['archived'];y=action(y,'archive');y=action(y,'favorite');assert y['favorite'];y=action(y,'favorite');assert action(y,'sell')['sold']
with client('old-cyber','underworld-dynasty') as old:assert old.get('/api/implants').status_code==404
print('PASS actual HTTP implant acquisition, fit/slots/capacity, build preview, lock and swap, wear and temporary gifts, organic paths, archive/sale, optional image/lore, portrait candidate preserving previous, profile isolation, portable remap and prior world disabled.')
