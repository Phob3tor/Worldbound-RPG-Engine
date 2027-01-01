"""Last Broadcast actual engine, data gates, deterministic replay and ratings."""
import copy,json,random
import pytest
from ud import combat,encounter_rules as rules,combat_resources as resources,operations,combat_extended as ext,synergies
from ud.module_registry import get_module
from ud.content import module_scope,read,abilities,classes,ranks
from ud.rpg import foundation,finalize,local_bio,ability_available
from ud.compatibility import matrix

@pytest.fixture(scope='module')
def data():
    x=get_module('last_broadcast');assert x and x['valid'],x and x.get('errors')
    return x['data']

@pytest.fixture
def scope(data):
    with module_scope('last_broadcast',data):yield data

def recruit(cls,seed=1,rank=6,loadout=None,network=None):
    raw=read('species'); m=matrix()
    profiles=[]
    for fid,profile in m.items():
        for sid,legal in profile['subtypes'].items():
            if cls not in legal:continue
            if network:
                row=next(n for d in read('groupings') if d['id']=='network' for n in d['members'] if n['id']==network)
                if row.get('species') and raw[fid]['species'] not in row['species'] and fid not in row['species']:continue
            profiles.append((fid,sid))
    assert profiles,(cls,network)
    f,sub=profiles[seed%len(profiles)]
    b=foundation(seed,'custom',{'archetype':cls,'rank':rank,'faction_id':f,'subtype':sub,**({'groups':{'network':network}} if network else {})})
    b['level']=min(ranks()[rank]['max_level'],130);b=finalize(b,local_bio(b))
    if loadout:
        defs=abilities(); assert all(ability_available(b,defs[x],False) for x in loadout), (cls,loadout,b['groups'])
        b['loadout']=list(loadout); b['passives']=[]
        b['abilities']={id:1 for id in loadout}
    return {'id':str(seed)+cls,'name':cls,'state':b}

def battle(a,b,scene='broadcast_station',**kw):
    return combat.make_battle(a,b,117,control='both',scene_condition={'scene':scene},synergy_rules=synergies.definitions(),**kw)

def test_catalogue_540_distinct_and_access(scope):
    all_=abilities(); assert len(all_)==540; assert len(classes())==30
    sig=lambda a:json.dumps({k:a.get(k) for k in ('target','effects','resource_costs','encounter_effect','operation_effect')},sort_keys=True)
    assert len({sig(a) for a in all_.values()})==540
    assert len(read('combat_resources')['definitions'])==6
    assert len(read('talents')['trees'])==42
    for cls in classes():
        owned=[a for a in all_.values() if a.get('classes')==[cls]]
        assert len(owned)==18
        assert all(set(a.get('resource_costs',{}))<=set(read('combat_resources')['classes'][cls]) for a in owned)
        assert len([a for a in owned if a.get('groups')])==1
        assert any(a['category']=='passive' for a in owned)
        assert len([a for a in owned if a.get('ability_type')=='ultimate'])==2

def test_programme_phases_advert_and_default_scene(scope):
    a=recruit('weather_presenter');b=recruit('static_weaver',2)
    s=battle([a],[b]); d=s['encounter']
    assert d['scene']=='broadcast_station' and d['layer']==0
    assert d['layer_name']=='Morning News'
    for u in s['units']:
        resources.change(u,'focus',-5)
        u['effects']=[{'id':'silenced','turns':2,'stacks':1,'source':u['id']}]
    for rnd in range(2,20):
        s['round']=rnd;before=d['layer'];rules.round_start(s,combat.log)
        assert before<=d['layer']<=d['layer_count']-1
        assert len(d['active_rules'])<=2 and 0<=d['stability']<=100
        assert all(v<=3 for v in d['activations'].values())
        if rnd==4:
            assert d['layer_name']=='Commercial Block'
            assert rules.blocked_status(s,s['units'][0],'silenced')
            assert rules.resource_regen(s,s['units'][0],'focus')==1
        if rnd==6:assert not rules.blocked_status(s,s['units'][0],'silenced') or d['layer_name']=='Commercial Block'
        clone=copy.deepcopy(d);rules.round_start(s,combat.log);assert d==clone
    assert len([h for h in d['history'] if h['kind']=='encounter_layer'])==6
    assert rules.public(s)['audience']['profile']['id']
    assert 'operation' not in s

def test_audience_variety_suppresses_repetition_and_summons(scope):
    c=recruit('cartoon_hero',rank=6)
    s=battle([c],[recruit('news_anchor',2)],'cartoon_dimension')
    u=s['units'][0];a=abilities()['broadcast_cartoon_hero_12'] # genre shift
    assert rules.audience_profile(s)['id']=='cartoon_fans'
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
    c=recruit('action_hero',loadout=['broadcast_action_hero_17'])
    s=battle([c],[recruit('static_weaver',2)])
    u=s['units'][0];u['ap']=5
    for pool in u['resources'].values():pool['current']=pool['max']
    assert 'broadcast_action_hero_17' in {a['id'] for a in combat.available(s,u)}
    before=rules.mods(s,u).get('accuracy',0)
    u['resources']['signal_strength']['current']=0
    assert 'broadcast_action_hero_17' not in {a['id'] for a in combat.available(s,u)}
    assert 'basic' in {a['id'] for a in combat.available(s,u)}
    assert rules.mods(s,u).get('accuracy',0)<before
    assert u['hp']>0

def test_tactical_rating_objective_reachable_by_actual_actions(scope):
    a=[recruit('game_show_host',1,1),recruit('commercial_presenter',2,1)]
    b=[recruit('cartoon_sidekick',3,1),recruit('cartoon_sidekick',4,1)]
    o={'mission_type':'social','logic':'all','allow_defeat':False,'objectives':[{'id':'rating','name':'Audience rating','kind':'rating_at_least','target':42,'rounds':2}]}
    s=battle(a,b,'commercial_city',operation_setup=o,max_rounds=15)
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
    a=[recruit('cartoon_inventor',1,loadout=['broadcast_cartoon_inventor_2','broadcast_cartoon_inventor_1','broadcast_cartoon_inventor_12']),recruit('action_hero',3)]
    b=[recruit('static_weaver',2),recruit('talk_show_host',4)]
    s=battle(a,b,'cartoon_dimension',max_rounds=45);clone=json.loads(json.dumps(s))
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
