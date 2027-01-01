"""Agent dossiers: authored fiction, independent demographic axes, cover safety."""
import copy,json,io
import pytest
from PIL import Image
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,_fiction_facts,stats,image_prompt_data
from ud.names import choose_name,name_text
from ud.identity_rules import choose_alias,costume_definition,with_costume
from ud.agent_identity import view,cover_view,legal_covers,assign,unlock,select_cover,validate_config,validate_state
from ud.groupings import validate_state as validate_groups
from ud.compatibility import state_class_allowed
from ud.portable import check_state

MODULE='midnight-society'
def test_midnight_all_cultures_and_professions_generation():
    rec=get_module(MODULE);assert rec and rec['valid'],rec.get('errors') if rec else None
    with module_scope(MODULE):
        groups={d['id']:d for d in read('groupings')};cultures=groups['cultural_origin']['members'];backgrounds=groups['professional_background']['members'];names=read('names')
        assert len(cultures)>=20 and len(backgrounds)>=20
        seen_names=set();seen_aliases=set();classes=set()
        for i,culture in enumerate(cultures):
            for j in range(3):
                background=backgrounds[(3*i+j)%len(backgrounds)];cls=background['classes'][j%len(background['classes'])]
                b=foundation(i*100+j+7,overrides={'rank':2,'archetype':cls,'groups':{'cultural_origin':culture['id'],'professional_background':background['id']},'gender':['female','male','nonbinary'][j]})
                assert b['groups']['cultural_origin']==culture['id'] and b['name_pool']==culture['name_pool']
                assert state_class_allowed(b);validate_groups(b);validate_state(b)
                pair=choose_name(b,seen_names);pool=names['pools'][b['name_pool']]
                assert pair['first_name'] in pool.get('first_'+b['gender'],pool['first'])
                assert pair['last_name'] in pool.get('last_'+b['gender'],pool['last'])
                b['assigned_name']=pair;b['assigned_alias']=choose_alias(b,seen_aliases)
                assert b['assigned_alias']
                local=local_bio(b);assert local['alias']==b['assigned_alias'] and local['first_name']==pair['first_name']
                facts=_fiction_facts(b);assert 'agent_dossier' in facts and 'ratings' not in facts['agent_dossier'] and 'fiction_rule' in facts['agent_dossier']
                assert b['agent_dossier']['cover_ids'] and cover_view(b)
                if j==0:check_state(finalize(b,local))
                classes.add(cls)
        assert len(seen_names)==len(seen_aliases)==60
        # Every authored class gets at least one valid background and specialty.
        for i,cl in enumerate(read('classes')):
            b=foundation(5000+i,overrides={'archetype':cl['id']})
            assert state_class_allowed(b);validate_groups(b);classes.add(cl['id'])
        assert len(classes)>=30

def test_demographics_never_change_combat_values_or_ratings():
    with module_scope(MODULE):
        opts={'rank':2,'archetype':'diplomat','faction_id':'meridian_bureau','groups':{'professional_background':'former_diplomat','specialization':'diplomatic_influence','loyalty_profile':'loyal_member'}}
        a=foundation(77,overrides={**opts,'gender':'female','groups':{**opts['groups'],'cultural_origin':'japanese'}})
        b=foundation(77,overrides={**opts,'gender':'male','groups':{**opts['groups'],'cultural_origin':'west_african','loyalty_profile':'double_agent'}})
        assert a['aptitude']==b['aptitude'] and a['growth']==b['growth'] and a['resistances']==b['resistances']
        assert a['agent_dossier']['ratings']==b['agent_dossier']['ratings']
        sa=finalize(a,local_bio(a));sb=finalize(b,local_bio(b));assert stats(sa)==stats(sb)
        assert a['name_pool']!=b['name_pool'] and a['groups']['loyalty_profile']!=b['groups']['loyalty_profile']
        patched=copy.deepcopy(get_module(MODULE)['data']);g=next(d for d in patched['groupings'] if d['id']=='cultural_origin')
        g['members'][0]['attribute_bonus']={'intelligence':1}
        with pytest.raises(ValueError):validate_config(patched)
    
def test_reversible_cover_unlock_eligibility_and_trusted_art():
    with module_scope(MODULE):
        b=foundation(77,overrides={'rank':3,'archetype':'diplomat'});state=finalize(b,local_bio(b))
        initial=copy.deepcopy(state['agent_dossier']);assert initial['active_cover']=='hotel_guest' and not assign(state)
        before=stats(state)
        with pytest.raises(ValueError):unlock(state,'scientific_advisor')
        with pytest.raises(ValueError):unlock(state,'luxury_traveler')
        unlock(state,'diplomat');select_cover(state,'diplomat')
        cover=cover_view(state);assert cover['id']=='diplomat' and cover['intel_bonus']<=2
        assert 'midnight_diplomat_velvet_reception' in cover['abilities']
        assert all(abs(n)<=.08 for n in cover['mods'].values())
        assert stats(state)==before # persistent character base stats unaffected
        original=copy.deepcopy(state);costume=costume_definition(state,cover['preset'])
        assert 'period' in costume['description'] and 'no powers' in costume['description']
        prompt=image_prompt_data(with_costume(state,costume))['content'];assert 'physical identity' in prompt.lower() or 'same' in prompt.lower()
        state['private_art_history']=[{'id':'alternate-media','costume':costume,'created':1}]
        assert cover_view(state)['portrait']=='alternate-media'
        select_cover(state,'hotel_guest');assert cover_view(state)['portrait'] is None
        select_cover(state,'diplomat');check_state(state)
        # Import cannot inject invalid cover IDs/modifiers or personal stats.
        forged=copy.deepcopy(state);forged['agent_dossier']['cover_ids'].append('invented')
        with pytest.raises(ValueError):check_state(forged)
        forged=copy.deepcopy(state);forged['agent_dossier']['ratings']['loyalty']=100
        with pytest.raises(ValueError):check_state(forged)
        assert state['identity']==original['identity'] and state['agent_dossier']['ratings']==original['agent_dossier']['ratings']

def test_legacy_modules_have_no_agent_identity():
    for mid in ('underworld-dynasty','ascendant','the-dreaming'):
        with module_scope(mid):
            b=foundation(19);assert view(b) is None and cover_view(b) is None and legal_covers(b)==[] and 'agent_dossier' not in b

def test_cover_api_and_portable_roundtrip():
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.auth import attempts
    from ud.portable import unpack
    attempts.clear()
    png=io.BytesIO();Image.new('RGB',(64,64),'navy').save(png,'PNG');raw=png.getvalue()
    def ok(r):assert r.is_success,r.text;return r.json()
    # These synchronous API calls need the actual database schema, but not
    # background generation workers or a second global module discovery.
    from ud.db import migrate
    migrate()
    c=TestClient(app);foreign=TestClient(app)
    try:
        def register(client,name):
            r=ok(client.post('/api/auth/register',json={'username':name,'password':'midnight-test-password','module_id':MODULE,'game_mode':'sandbox'}));client.headers['X-UD-Profile']=r['id'];return r
        register(c,'midnight-dossier-owner');register(foreign,'midnight-dossier-other')
        one=ok(c.post('/api/characters',json={'seed':771,'overrides':{'archetype':'diplomat','rank':2}}));cid=one['id']
        assert c.get('/api/content').json()['agent_identity']['enabled']
        assert foreign.post(f'/api/characters/{cid}/cover/select',json={'cover_id':'hotel_guest'}).status_code==404
        assert c.post(f'/api/characters/{cid}/cover/unlock',json={'cover_id':'scientific_advisor'}).status_code==422
        ok(c.post(f'/api/characters/{cid}/cover/unlock',json={'cover_id':'diplomat'}))
        changed=ok(c.post(f'/api/characters/{cid}/cover/select',json={'cover_id':'diplomat'}))
        assert changed['agent_dossier']['active_cover']=='diplomat'
        filtered=ok(c.get('/api/characters?cover=diplomat'));assert [x['id'] for x in filtered['characters']]==[cid]
        mid=ok(c.post('/api/media',files={'file':('fixture.png',raw,'image/png')}))['id']
        gallery=ok(c.post(f'/api/characters/{cid}/costumes/upload',json={'media_id':mid,'name':'Diplomatic reception','preset':'cover_diplomat','prompt':'period civilian clothing'}))
        assert gallery['active'] is None
        before=ok(c.get(f'/api/characters/{cid}'));assert next(x for x in before['agent_dossier']['covers'] if x['id']=='diplomat')['portrait']==mid
        exported=c.post('/api/portable/export',json={'kind':'characters','ids':[cid]});assert exported.is_success,exported.text
        _,files=unpack(exported.content);assert len([k for k in files if k.startswith('media/')])==1
        imported=ok(c.post('/api/portable/import',files={'file':('agent.zip',exported.content,'application/zip')}))
        rows=ok(c.get('/api/characters?cover=diplomat'))['characters'];after=next(x for x in rows if x['id']!=cid)
        after=ok(c.get('/api/characters/'+after['id']))
        assert after['state']['agent_dossier']==before['state']['agent_dossier'] and after['alias']!=before['alias']
        new_image=next(x for x in after['agent_dossier']['covers'] if x['id']=='diplomat')['portrait']
        assert new_image and new_image!=mid and c.get('/api/media/'+new_image).status_code==200
        assert foreign.get('/api/media/'+new_image).status_code==404
    finally:
        c.close();foreign.close()
