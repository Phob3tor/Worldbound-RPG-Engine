"""Neon combat through actual engine entry points, no real-world operational models."""
import copy,json
import pytest
from ud import combat,encounter_rules as rules,combat_resources as resources,operations,combat_extended as ext,synergies,implants
from ud.module_registry import get_module
from ud.content import module_scope,read,abilities,classes,ranks
from ud.rpg import foundation,finalize,local_bio,ability_available
from ud.compatibility import matrix

@pytest.fixture(scope='module')
def data():
    x=get_module('neon_divide');assert x and x['valid'],x and x.get('errors');return x['data']
@pytest.fixture
def scope(data):
    with module_scope('neon_divide',data):yield data

def recruit(cls,seed=1,rank=6,loadout=None,affiliation=None,body=None):
    raw=read('species');m=matrix();profiles=[]
    for fid,profile in m.items():
        if body and fid!=body:continue
        for sid,legal in profile['subtypes'].items():
            if cls not in legal:continue
            if affiliation:
                row=next(n for d in read('groupings') if d['id']=='affiliation' for n in d['members'] if n['id']==affiliation)
                if row.get('species') and raw[fid]['species'] not in row['species'] and fid not in row['species']:continue
            profiles.append((fid,sid))
    assert profiles,(cls,affiliation,body)
    f,sub=profiles[seed%len(profiles)]
    b=foundation(seed,'custom',{'archetype':cls,'rank':rank,'faction_id':f,'subtype':sub,**({'groups':{'affiliation':affiliation}} if affiliation else {})})
    b['level']=min(ranks()[rank]['max_level'],130);b=finalize(b,local_bio(b))
    if loadout:
        defs=abilities(); assert all(ability_available(b,defs[x],False) for x in loadout), (cls,loadout,b['groups'])
        b['loadout']=list(loadout); b['passives']=[];b['abilities']={id:1 for id in loadout}
    return {'id':str(seed)+cls,'name':cls,'state':b}
def battle(a,b,scene='neon_hub',**kw):
    return combat.make_battle(a,b,119,control='both',scene_condition={'scene':scene},synergy_rules=synergies.definitions(),**kw)

def test_catalogue_and_compatibility(scope):
    all_=abilities();assert len(all_)==540;assert len(classes())==30
    sig=lambda a:json.dumps({k:a.get(k) for k in ('target','effects','resource_costs','encounter_effect','operation_effect')},sort_keys=True)
    assert len({sig(a) for a in all_.values()})==540
    assert len(read('combat_resources')['definitions'])==7
    assert len(read('talents')['trees'])==42
    for cls in classes():
        owned=[a for a in all_.values() if a.get('classes')==[cls]]
        assert len(owned)==18
        assert all(set(a.get('resource_costs',{}))<=set(read('combat_resources')['classes'][cls]) for a in owned)
        assert len([a for a in owned if a.get('groups')])==1
        assert len([a for a in owned if a.get('category')=='passive'])==2
        assert len([a for a in owned if a.get('ability_type')=='ultimate'])==2

def test_zone_layers_cooling_and_caps(scope):
    a=recruit('chrome_brawler');b=recruit('neural_operative',2)
    s=battle([a],[b]);d=s['encounter']
    assert d['scene']=='neon_hub' and d['layer']==0 and d['layer_name']=='Neon Crossroads'
    for rnd in range(2,20):
        s['round']=rnd;before=d['layer'];rules.round_start(s,combat.log)
        assert before<=d['layer']<=d['layer_count']-1
        assert len(d['active_rules'])<=2 and 0<=d['stability']<=100 and all(v<=3 for v in d['activations'].values())
        if rnd==4:assert d['layer_name']=='Heat Haze' and rules.resource_regen(s,s['units'][0],'heat_headroom')==-1
        if rnd==7:assert d['layer_name']=='Cooling Interval' and rules.resource_regen(s,s['units'][0],'heat_headroom')==2
        clone=copy.deepcopy(d);rules.round_start(s,combat.log);assert d==clone
    assert len([h for h in d['history'] if h['kind']=='encounter_layer'])==6
    assert 'operation' not in s

def test_virtual_thresholds_venting_and_overclock_cost(scope):
    c=recruit('neural_operative',loadout=['neon_neural_operative_3','neon_neural_operative_6','neon_neural_operative_17'])
    s=battle([c],[recruit('street_samurai',2)])
    u=s['units'][0];u['ap']=5
    for p in u['resources'].values():p['current']=p['max']
    u['resources']['heat_headroom']['current']=3
    assert 'neon_neural_operative_3' in {a['id'] for a in combat.available(s,u)}
    s['order']=['A0','B0'];s['turn']=0;ext.begin_turn(s,u)
    combat.action(s,'neon_neural_operative_3','A0')
    assert u['resources']['heat_headroom']['current']==0
    assert combat.has(u,'overheated',s)
    assert 'neon_neural_operative_3' not in {a['id'] for a in combat.available(s,u)}
    shown=combat.public_state(s)['units'][0]['effects'];assert any(e['id']=='overheated' and e.get('threshold') for e in shown)
    resources.change(u,'heat_headroom',3)
    assert not combat.has(u,'overheated',s)
    u['resources']['neural_headroom']['current']=0
    assert combat.has(u,'neural_overload',s)
    assert 'neon_neural_operative_17' not in {a['id'] for a in combat.available(s,u)}
    assert 'basic' in {a['id'] for a in combat.available(s,u)}
    resources.change(u,'neural_headroom',4)
    assert not combat.has(u,'neural_overload',s)

def valid_build(state,count=2):
    plan={};used=0;c=implants.cfg()
    for i in range(300):
        cat=list(c['categories'])[i%len(c['categories'])]
        seed=22223+i;quality=6;f=implants.roll(seed,quality,cat)
        slots=[k for k in implants.architecture(state) if k not in plan and implants.compatible(state,f,k)]
        if slots and f['ability'] and used+f['capacity']<=implants.capacity(state):
            plan[slots[0]]={'id':f'item-{i}','seed':seed,'quality':quality,'facts':f,'level':3,'condition':100};used+=f['capacity']
            if len(plan)>=count:break
    assert plan
    state['implants']=plan;assert implants.active(state)==plan
    return state

def test_installed_abilities_and_organic_progression_actual(scope):
    a=recruit('street_samurai',body='humans');b=recruit('street_samurai',2,body='humans')
    baseline=battle([a],[b]);plain=copy.deepcopy(a)
    a['state']=valid_build(a['state']);original=copy.deepcopy(a['state'])
    projection=implants.implant_effects(a['state']);assert projection['abilities']
    s=battle([a],[b]);u=s['units'][0]
    assert set(projection['abilities'])==set(u['implant_abilities'])
    assert not set(u['implant_abilities'])&set(abilities())
    assert a['state']==original
    s['order']=['A0','B0'];s['turn']=0;u['ap']=5;u['effects']=[]
    for p in u['resources'].values():p['current']=p['max']
    ext.begin_turn(s,u)
    available={x['id']:x for x in combat.available(s,u)}
    id=next(k for k in u['implant_abilities'] if k in available)
    assert available[id]['implant_granted']
    combat.action(s,id,combat.valid_targets(s,u,available[id])[0]['id'])
    assert u['record']['uses'].get(id)==1
    assert a['state']==original
    s2=battle([plain],[b]);assert not s2['units'][0].get('implant_abilities') and id not in s2['abilities']
    organ=copy.deepcopy(plain);organ['state']['organic_development']={x['id']:3 for x in implants.cfg()['organic_paths'][:4]}
    o=battle([organ],[b]);assert o['units'][0]['stats']!=baseline['units'][0]['stats']
    assert not o['units'][0].get('implant_abilities')
    assert any(e['op']=='round_heal' for e in o['units'][0]['passive_effects']) and o['units'][0]['shield']>0
    # Thermal threshold suppresses authoritative implant acts while ordinary fallback remains.
    if 'heat_headroom' in u['resources']:
        u['resources']['heat_headroom']['current']=0;u['cooldowns']={};u['ap']=5
        assert all(not x.get('implant_granted') for x in combat.available(s,u))
        assert 'basic' in {x['id'] for x in combat.available(s,u)}

def test_bounded_adjusted_ability_and_body_recovery(scope):
    a=abilities()['neon_street_samurai_1'];base=copy.deepcopy(a)
    z=combat.implant_adjusted_ability({'implant_modifiers':{a['id']:{'power_bonus':.12,'costs':{'stamina':-1}}}},a)
    assert z['implant_modified'] and z['resource_costs']['stamina']==1 and z['effects'][0]['power']>a['effects'][0]['power']
    assert a==base
    e=next(x for x in abilities()['neon_cybernetic_surgeon_3']['effects'] if x['op']=='heal')
    assert combat.body_heal_factor({'faction_id':'androids'},e)==1.15
    assert combat.body_heal_factor({'faction_id':'humans'},e)==1
    assert combat.body_heal_factor({'faction_id':'humans','implant_summary':{'current_body_form':'cyborgs'}},e)==1.15

def test_actual_hp_free_technical_objective(scope):
    a=[recruit('systems_technician',1,1),recruit('digital_analyst',2,1)]
    b=[recruit('corporate_negotiator',3,1),recruit('synthetic_philosopher',4,1)]
    o={'mission_type':'social','logic':'all','allow_defeat':False,'objectives':[{'id':'technical','name':'Abstract challenge','kind':'solve_technical','target':4}]}
    s=battle(a,b,'signal_district',operation_setup=o,max_rounds=15)
    for _ in range(100):
        if s['status']!='active':break
        u=combat.active(s);ids={x['id']:x for x in combat.available(s,u)}
        if u['side']=='A' and 'operation_technical' in ids:combat.action(s,'operation_technical',u['id'])
        else:combat.action(s,'wait',u['id'])
    assert s['winner']=='A' and s['operation']['objectives'][0]['complete'],s['operation']
    assert all(u['hp']==u['max_hp'] for u in s['units'])

def test_actual_simulation_replay_and_caps(scope):
    a=[recruit('drone_commander',1,loadout=['neon_drone_commander_2','neon_drone_commander_1','neon_drone_commander_12']),recruit('street_samurai',3)]
    b=[recruit('signal_disruptor',2),recruit('cybernetic_surgeon',4)]
    s=battle(a,b,'virtual_simulation_room',max_rounds=45);clone=json.loads(json.dumps(s))
    for obj in (s,clone):combat.simulate(obj)
    assert s['status']==clone['status']=='complete'
    for k in ('winner','units','encounter','log','random_index'):assert s[k]==clone[k]
    assert all(0<=u['hp']<=u['max_hp'] for u in s['units'])
    assert all(0<=p['current']<=p['max']<=20 for u in s['units'] for p in u.get('resources',{}).values())
    assert all(x<=s['summon_rules']['max_total_per_team'] for x in s['summon_totals'].values());assert s['round']<=46
    assert not any(u.get('summon') and u.get('character') for u in s['units'])

def test_invalid_thresholds_rejected(scope):
    bad=copy.deepcopy(scope);bad['combat_resources']['threshold_statuses'][0]['max']=50
    with pytest.raises(ValueError):resources.validate_resources(bad)
    bad=copy.deepcopy(scope);bad['combat_resources']['threshold_statuses'][0]['status']='stunned'
    with pytest.raises(ValueError):resources.validate_resources(bad)
