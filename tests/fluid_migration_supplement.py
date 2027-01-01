"""Additional state that was first introduced in v1.20, as well as pre-change recruitment records."""
from fluid_migration import *
from ud.auth import attempts
from ud.db import Account,Session,Character,Job
from ud.content import module_scope
from ud.media import store_image
from ud.rpg import foundation,local_bio
from ud import jobs,mock
import asyncio,copy
from unittest.mock import patch

def before_carnival(c):
    stores=json.loads((DATA/'before.json').read_text());old=stores['carnival_of_shadows'];attempts.clear();auth(c,'carnival_of_shadows',old)
    members=[]
    for i,cl in enumerate(('ringmaster','stage_technician','clown','stage_actor','illusionist','mask_weaver')):
        x=request(c,'POST','characters',json={'seed':11861+i,'overrides':{'rank':5,'archetype':cl,'faction_id':'humans'}}).json();members.append(x['id'])
    base={'region':'theatre','members':members[:4],'production':{'studio':'grand_circus_tent','slot':'paris','technical':[1]}}
    prep=request(c,'POST','carnival-performances/prepare',json=base).json()
    preset=request(c,'POST','carnival-performances/presets/save',json={'name':'Migration evening theatre',**base,'supplies':prep['recommended']}).json()
    def choose(b,route,opt):return request(c,'POST',route+'/'+b['id']+'/choose',json={'choice':opt['id'],'revision':b['revision']}).json()
    def complete(b,route):
        while b['status']=='active':
            options=[x for x in b['event']['choices'] if x['available']];opt=next((x for x in options if x['id'].startswith('showcase_')),None) or next((x for x in options if x['id'].startswith('specialist_')),None) or next(x for x in options if x.get('safe'))
            b=choose(b,route,opt)
        return b
    for _ in range(6):
        performance=complete(request(c,'POST','carnival-performances',json={**base,'supplies':prep['recommended']}).json(),'carnival-performances')
        if performance['status']=='complete':break
    assert performance['status']=='complete' and performance['reward']['artifact']['id']
    for _ in range(6):
        tour=complete(request(c,'POST','journeys',json={'region':'paris','members':members[4:]}).json(),'journeys')
        if tour['status']=='complete':break
    assert tour['status']=='complete' and tour['reward']['artifact']['id']
    from ud.discovery_museum import discover,roll
    from ud.gear import _change_materials
    with Session() as db,module_scope('carnival_of_shadows'):
        a=db.get(Account,old['account']);_change_materials(db,a,{'thread':30,'paint':30,'wood':30,'costume_materials':30})
        seed=next(i for i in range(1000) if roll(i,5,'paris','venetian_mask')['mask']['curse'])
        e=discover(db,a,origin='migration-wearable-mask',region='paris',participants=[members[0]],quality=5,category='venetian_mask',seed=seed);db.commit();maskid=e.id
    mask=request(c,'GET','museum/artifact/'+maskid).json()
    for _ in range(4):
        if mask['research']==100:break
        mask=request(c,'POST','museum/artifact/'+maskid+'/action',json={'action':'research','revision':mask['revision'],'member':members[5]}).json()
    mask=request(c,'POST','museum/artifact/'+maskid+'/action',json={'action':'bind','revision':mask['revision'],'member':members[0]}).json();assert mask['bound']==members[0]
    active=request(c,'POST','carnival-performances',json={**base,'members':members[1:4],'production':{**base['production'],'technical':[0]}}).json()
    active=choose(active,'carnival-performances',next(x for x in active['event']['choices'] if x.get('safe')))
    programme=next(x for x in request(c,'GET','museum').json()['artifacts'] if x.get('programme'))
    old['carnival']={'active':active,'performance':performance,'tour':tour,'mask':mask,'programme':programme,'preset':preset}
    logout(c)
    # Persist actual installation rules and opt-in per-account policy, without
    # replacing the older custom presets or LoRA/workflow assignments.
    attempts.clear();os.environ['WB_ART_REQUIRE_OPERATOR_KEY']='true';os.environ['WB_ART_OPERATOR_KEY']='migration-global-art-test-key';c.headers['X-WB-Art-Operator']='1';request(c,'POST','global-art/unlock',json={'key':'migration-global-art-test-key'})
    request(c,'PUT','global-art/rule-settings',json={'rule_mode':'global_exceptions','global_style':'anime','rules':[{'id':'shared-migration-override','module':'carnival_of_shadows','category':'reusable_opponent','style_id':'noir','priority':0}]})
    (DATA/'global-settings.json').write_text(json.dumps(request(c,'GET','global-art/settings').json()['settings']));
    (DATA/'global-rule-settings.json').write_text(json.dumps(request(c,'GET','global-art/rule-settings').json()))
    request(c,'POST','global-art/logout');c.headers.pop('X-WB-Art-Operator',None)
    for i,(module,prior) in enumerate(stores.items()):
        attempts.clear();auth(c,module,prior)
        config=request(c,'GET','art-direction/rule-settings').json()['config']
        desired={**config,'rule_mode':'global_exceptions','global_style':'anime','rules':[{'id':'migration-portrait','category':'character_portrait','style_id':'noir','priority':0}]}
        # Check both inheritance and resolved-rule pathways in existing profiles.
        if i%2==0:desired['rule_mode']='inherit_installation'
        request(c,'PUT','art-direction/rule-settings',json=desired)
        request(c,'PUT','art-direction/character-style/'+prior['character']['id'],json={'style_id':'noir'})
        prior['prefs']=request(c,'GET','auth/me').json()['settings'];prior['character']=request(c,'GET','characters/'+prior['character']['id']).json()
        (DATA/(module+'.zip')).write_bytes(request(c,'POST','portable/export',json={'kind':'profile'}).content);logout(c)
    (DATA/'before.json').write_text(json.dumps(stores));(DATA/'generation-before.json').write_text(json.dumps(generation_snapshot()))
    print('PASS baseline Carnival complete show/tour, active performance, bound curse mask, programme archive and preset; twenty opt-in saved art policies and installation rule policy',flush=True)
    from fluid_extra_state import prepare_extra
    prepare_extra(c)

def after_carnival(c):
    old=json.loads((DATA/'before.json').read_text())['carnival_of_shadows'];x=old['carnival'];attempts.clear();auth(c,'carnival_of_shadows',old)
    def verify_data(remap=False):
        v=request(c,'GET','carnival-performances').json();active=v['active'][0]
        for k in ('production','ratings','history','revision'):assert active[k]==x['active'][k],k
        assert (active['id']!=x['active']['id'])==remap
        assert any(p['status']=='complete' and p['production']==x['performance']['production'] and p['ratings']==x['performance']['ratings'] for p in v['history'])
        assert any(q['production']==x['preset']['production'] for q in v['presets'])
        assert any(p['history']==x['tour']['history'] and p['status']=='complete' for p in request(c,'GET','journeys').json()['history'])
        arts=request(c,'GET','museum').json()['artifacts'];p=next(i for i in arts if i.get('programme'));mask=next(i for i in arts if i.get('bound') and i.get('mask'))
        assert p['programme']==x['programme']['programme'] and mask['mask']==x['mask']['mask'];assert (mask['bound']!=x['mask']['bound'])==remap
        assert request(c,'GET','characters/'+mask['bound']).json()['artifact_effects']['mask_ability']==mask['mask']['ability']
    verify_data();logout(c)
    # Base migration creates a new import target of this exact name.
    attempts.clear();a=request(c,'POST','auth/login',json={'username':'restored-carnival_of_shadows','password':PASSWORD}).json();c.headers['X-UD-Profile']=a['id'];verify_data(True);logout(c)
    attempts.clear();os.environ['WB_ART_REQUIRE_OPERATOR_KEY']='true';os.environ['WB_ART_OPERATOR_KEY']='migration-global-art-test-key';c.headers['X-WB-Art-Operator']='1';request(c,'POST','global-art/unlock',json={'key':'migration-global-art-test-key'})
    g=request(c,'GET','global-art/rule-settings').json();expected=json.loads((DATA/'global-rule-settings.json').read_text());assert_preserved(expected['config'],g['config'],'global rule editor policy')
    request(c,'POST','global-art/logout');c.headers.pop('X-WB-Art-Operator',None)
    print('PASS Carnival active performance, stage history, completed show/tour, programme archive, bound cursed mask and preset preserved including portable remap',flush=True)

if __name__=='__main__':
    from ud.db import migrate
    migrate();c=TestClient(app)
    {'before':before_carnival,'after':after_carnival}[os.environ['WB_UPGRADE_PHASE']](c)
