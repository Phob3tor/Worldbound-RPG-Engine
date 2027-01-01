"""Carnival actual engine, data gates, deterministic replay and ratings."""
import copy,json,random
import pytest
from ud import combat,encounter_rules as rules,combat_resources as resources,operations,combat_extended as ext,synergies
from ud.module_registry import get_module
from ud.content import module_scope,read,abilities,classes,ranks
from ud.rpg import foundation,finalize,local_bio,ability_available
from ud.compatibility import matrix

@pytest.fixture(scope='module')
def data():
    x=get_module('carnival_of_shadows');assert x and x['valid'],x and x.get('errors')
    return x['data']

@pytest.fixture
def scope(data):
    with module_scope('carnival_of_shadows',data):yield data

def recruit(cls,seed=1,rank=6,loadout=None,troupe=None):
    raw=read('species'); m=matrix()
    profiles=[]
    for fid,profile in m.items():
        for sid,legal in profile['subtypes'].items():
            if cls not in legal:continue
            if troupe:
                row=next(n for d in read('groupings') if d['id']=='troupe' for n in d['members'] if n['id']==troupe)
                if row.get('species') and raw[fid]['species'] not in row['species'] and fid not in row['species']:continue
            profiles.append((fid,sid))
    assert profiles,(cls,troupe)
    f,sub=profiles[seed%len(profiles)]
    b=foundation(seed,'custom',{'archetype':cls,'rank':rank,'faction_id':f,'subtype':sub,**({'groups':{'troupe':troupe}} if troupe else {})})
    b['level']=min(ranks()[rank]['max_level'],130);b=finalize(b,local_bio(b))
    if loadout:
        defs=abilities(); assert all(ability_available(b,defs[x],False) for x in loadout), (cls,loadout,b['groups'])
        b['loadout']=list(loadout); b['passives']=[]
        b['abilities']={id:1 for id in loadout}
    return {'id':str(seed)+cls,'name':cls,'state':b}

def battle(a,b,scene='carnival_grounds',**kw):
    return combat.make_battle(a,b,117,control='both',scene_condition={'scene':scene},synergy_rules=synergies.definitions(),**kw)

def test_catalogue_540_distinct_and_access(scope):
    all_=abilities(); assert len(all_)==540; assert len(classes())==30
    sig=lambda a:json.dumps({k:a.get(k) for k in ('target','effects','resource_costs','encounter_effect','operation_effect')},sort_keys=True)
    assert len({sig(a) for a in all_.values()})==540
    assert len(read('combat_resources')['definitions'])==7
    assert len(read('talents')['trees'])==42
    for cls in classes():
        owned=[a for a in all_.values() if a.get('classes')==[cls]]
        assert len(owned)==18
        assert all(set(a.get('resource_costs',{}))<=set(read('combat_resources')['classes'][cls]) for a in owned)
        assert len([a for a in owned if a.get('groups')])==1
        assert any(a['category']=='passive' for a in owned)
        assert len([a for a in owned if a.get('ability_type')=='ultimate'])==2

def test_programme_phases_advert_and_default_scene(scope):
    a=recruit('illusionist');b=recruit('shadow_performer',2)
    s=battle([a],[b]); d=s['encounter']
    assert d['scene']=='carnival_grounds' and d['layer']==0
    assert d['layer_name']=='Center Stage'
    for u in s['units']:
        resources.change(u,'focus',-5)
        u['effects']=[{'id':'silenced','turns':2,'stacks':1,'source':u['id']}]
    for rnd in range(2,20):
        s['round']=rnd;before=d['layer'];rules.round_start(s,combat.log)
        assert before<=d['layer']<=d['layer_count']-1
        assert len(d['active_rules'])<=2 and 0<=d['stability']<=100
        assert all(v<=3 for v in d['activations'].values())
        if rnd==4:
            assert d['layer_name']=='Silent Audience'
            assert any(r.get('audience_delta')==-1 for r in rules._active_defs(s,s['units'][0]))
        if rnd==6:assert all(r.get('audience_delta',0)==0 for r in rules._active_defs(s,s['units'][0])) or d['layer_name']=='Silent Audience'
        clone=copy.deepcopy(d);rules.round_start(s,combat.log);assert d==clone
    assert len([h for h in d['history'] if h['kind']=='encounter_layer'])==6
    assert rules.public(s)['audience']['profile']['id']
    assert 'operation' not in s

def test_audience_variety_suppresses_repetition_and_summons(scope):
    c=recruit('mirror_illusionist',rank=6)
    s=battle([c],[recruit('ringmaster',2)],'mirror_realm')
    u=s['units'][0];a=abilities()['carnival_mirror_illusionist_11'] # genre shift
    assert rules.audience_profile(s)['id']=='mystery_enthusiasts'
    initial=rules.team_rating(s,'A')
    assert rules.audience_delta(s,u,a)>0
    rules.audience_gain(s,u,a,combat.log)
    high=rules.team_rating(s,'A');assert high>initial
    rules.audience_gain(s,u,a,combat.log);assert rules.team_rating(s,'A')==high
    s['round']+=1;assert rules.audience_delta(s,u,a)==-1
    rules.audience_gain(s,u,a,combat.log);assert rules.team_rating(s,'A')<high
    assert rules.audience_delta(s,{**u,'summon':True},a)==0
    for n in range(30):
        s['round']+=1;rules.audience_gain(s,u,a,combat.log)
        assert 0<=rules.team_rating(s,'A')<=100
        assert len(s['encounter']['audience_marks'][u['id']]['recent'])<=3
    assert 'audience_marks' not in rules.public(s)

def test_signal_effect_and_ultimate_lock(scope):
    c=recruit('acrobat',loadout=['carnival_acrobat_17'])
    s=battle([c],[recruit('shadow_performer',2)])
    u=s['units'][0];u['ap']=5
    for pool in u['resources'].values():pool['current']=pool['max']
    assert 'carnival_acrobat_17' in {a['id'] for a in combat.available(s,u)}
    u['resources']['suspense']['current']=0
    assert 'carnival_acrobat_17' not in {a['id'] for a in combat.available(s,u)}
    u['resources']['suspense']['current']=u['resources']['suspense']['max']
    before=rules.mods(s,u).get('accuracy',0)
    u['resources']['stage_presence']['current']=0
    assert 'carnival_acrobat_17' not in {a['id'] for a in combat.available(s,u)}
    assert 'basic' in {a['id'] for a in combat.available(s,u)}
    assert rules.mods(s,u).get('accuracy',0)<before
    assert u['hp']>0

def test_tactical_rating_objective_reachable_by_actual_actions(scope):
    a=[recruit('comedian',1,1),recruit('ringmaster',2,1)]
    b=[recruit('costume_designer',3,1),recruit('costume_designer',4,1)]
    o={'mission_type':'social','logic':'all','allow_defeat':False,'objectives':[{'id':'rating','name':'Audience rating','kind':'rating_at_least','target':42,'rounds':2}]}
    s=battle(a,b,'grand_circus_tent',operation_setup=o,max_rounds=15)
    for _ in range(100):
        if s['status']!='active':break
        u=combat.active(s)
        ids={x['id']:x for x in combat.available(s,u)}
        if u['side']=='A':
            possible=[v for k,v in ids.items() if k.startswith('operation_rating_')]
            if possible:
                choice=max(possible,key=lambda x:rules.audience_delta(s,u,x))
                combat.action(s,choice['id'],u['id'])
            else:combat.action(s,'wait',u['id'])
        else:combat.action(s,'wait',u['id'])
    assert s['winner']=='A' and s['operation']['objectives'][0]['complete'],s['operation']
    assert all(u['hp']==u['max_hp'] for u in s['units'])
    assert s['operation']['reason']=='objective_completed'

def test_actual_simulation_replay_and_caps(scope):
    a=[recruit('puppeteer',1,loadout=['carnival_puppeteer_2','carnival_puppeteer_1','carnival_puppeteer_12']),recruit('acrobat',3)]
    b=[recruit('shadow_performer',2),recruit('spirit_medium',4)]
    s=battle(a,b,'mirror_realm',max_rounds=45);clone=json.loads(json.dumps(s))
    for obj in (s,clone):combat.simulate(obj)
    assert s['status']==clone['status']=='complete'
    for k in ('winner','units','encounter','log','random_index'):assert s[k]==clone[k]
    assert all(0<=u['hp']<=u['max_hp'] for u in s['units'])
    assert all(0<=p['current']<=p['max']<=20 for u in s['units'] for p in u.get('resources',{}).values())
    assert all(x<=s['summon_rules']['max_total_per_team'] for x in s['summon_totals'].values())
    assert s['round']<=46
    assert not any(u.get('summon') and u.get('character') for u in s['units'])

def test_invalid_audience_configs_rejected(scope):
    bad=copy.deepcopy(scope)
    bad['combat_rules']['encounter']['audience']['profiles'][0]['ops']=['arbitrary']
    with pytest.raises(ValueError):rules.validate(bad)
    bad=copy.deepcopy(scope);bad['combat_rules']['encounter']['signal_resource']='invalid'
    with pytest.raises(ValueError):rules.validate(bad)
    with pytest.raises(ValueError):operations.validate_setup({'negotiation':True,'objectives':[{'id':'rating','name':'Rating','kind':'rating_at_least','target':45}]},2,scope['combat_rules']['operations'])

def test_specialist_species_and_mask_snapshot(scope):
    from ud.carnival_curiosities import mask_ability_defs
    # Resource assignment is a property of existence form as well as profession.
    p=foundation(991,'custom',{'archetype':'ringmaster','rank':3,'faction_id':'automata'})
    a={'id':'clockwork-ringmaster','name':'Clockwork Ringmaster','state':finalize(p,local_bio(p))}
    b=recruit('ringmaster',12)
    defs=mask_ability_defs()
    maskid=next(iter(defs))
    original=copy.deepcopy(a['state'])
    s=battle([{**a,'artifact_effects':{'mods':{},'mask_ability':maskid}}],[b])
    assert 'mechanical_energy' in s['units'][0]['resources']
    assert maskid in s['units'][0]['abilities'] and maskid not in s['units'][1]['abilities']
    assert maskid in s['abilities'] and maskid not in abilities()
    assert a['state']==original
    assert defs[maskid]['effects']==s['abilities'][maskid]['effects']
    s['order']=['A0','B0'];s['turn']=0;u=s['units'][0];u['ap']=5;u['effects']=[]
    ext.begin_turn(s,u)
    adef=s['abilities'][maskid]
    assert maskid in {x['id'] for x in combat.available(s,u)}
    combat.action(s,maskid,combat.valid_targets(s,u,adef)[0]['id'])
    assert u['record']['uses'].get(maskid)==1
    s2=battle([a],[b]);assert maskid not in s2['units'][0]['abilities'] and maskid not in s2['abilities']
    s3=battle([{**a,'artifact_effects':{'mods':{},'mask_ability':'mask_forged'}}],[b])
    assert 'mask_forged' not in s3['units'][0]['abilities'] and 'mask_forged' not in s3['abilities']

def test_silent_stage_mechanically_reduces_positive_applause(scope):
    a=recruit('ringmaster');s=battle([a],[recruit('acrobat',2)])
    u=s['units'][0];standard=abilities()['carnival_ringmaster_1']
    assert rules.audience_delta(s,u,standard)==2
    for rnd in range(2,5):
        s['round']=rnd;rules.round_start(s,combat.log)
    assert rules.audience_profile(s)['id']=='theatre_critics'
    # Ringmaster and a technical act both match this audience, but silence
    # reduces the maximum from two to one.
    adef=abilities()['carnival_ringmaster_16']
    assert rules.audience_delta(s,u,adef)==1
    config=copy.deepcopy(scope)
    config['combat_rules']['encounter']['rules'][0]['audience_delta']=-10
    with pytest.raises(ValueError):rules.validate(config)
