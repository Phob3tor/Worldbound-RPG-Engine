"""Galactic Dominion module authoring, visual identity and combat regression."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible,image_prompt,biography_prompt
from ud.names import choose_name,name_text,name_key
from ud.compatibility import matrix
from ud.combat import make_battle,simulate,action,valid_targets,available,active
from ud import talent_graph
from ud.faction_rules import reputation_for,reputation_factions

@pytest.fixture(autouse=True)
def galactic():
    r=get_module('galactic-dominion')
    assert r and r['valid'],r.get('errors')
    with module_scope('galactic-dominion',copy.deepcopy(r['data'])):yield

def recruit(i,cl=None,pid=None,rank=6,level=120,power=None,subtype=None,form=None,gender=None):
    if not pid:pid=next(p for p,v in read('species').items() if cl in v['allowed_classes'])
    ov={'archetype':cl or read('species')[pid]['allowed_classes'][0],'faction_id':pid,'rank':rank}
    if power:ov['groups']={'government':power}
    if subtype:ov['subtype']=subtype
    if form:ov['form']=form
    if gender:ov['gender']=gender
    b=foundation(i,'custom',ov);b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_new_module_scope_and_distinct_kits():
    assert len(classes())==20 and len(read('species'))==16
    assert len(abilities())>=350
    assert len({(x['target'],json.dumps(x['effects'],sort_keys=True)) for x in abilities().values()})>=350
    assert len(read('damage_types'))==12 and len(read('status_effects'))>=40
    assert len(read('combat_resources')['definitions'])==8
    assert len(read('summons')['templates'])==10
    assert len(read('talents')['trees'])==36
    assert len(read('groupings')[0]['members'])==12
    assert len(read('campaign'))==8 and sum(len(c['missions']) for c in read('campaign'))>=40
    assert len(read('bosses'))>=12 and len(read('raids'))>=8
    assert len(reputation_factions())==12
    assert read('generation')['artstyle']=='realistic-painting'
    assert all(len([a for a in abilities().values() if a.get('classes')==[cl]])>=18 for cl in classes())
    de=get_module('galactic-dominion')['locales']['de']
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())

def test_heritage_names_all_forms_compatible_and_politically_independent():
    profiles=read('species'); m=matrix(); pools=read('names')['pools']; used=set();count=0
    powers=[g['id'] for g in read('groupings')[0]['members']]
    for pid,p in profiles.items():
        assert sorted(m[pid]['classes'])==sorted(p['allowed_classes'])
        for cl in classes():
            if cl not in p['allowed_classes']:
                with pytest.raises(ValueError):foundation(84,'custom',{'archetype':cl,'faction_id':pid})
        # Same species and class can hold any political membership, even an
        # android in the union or a human in the collective.
        for power in powers:
            cl=p['allowed_classes'][0]
            c=recruit(700+count,cl,pid,rank=2,level=22,power=power);count+=1
            s=c['state'];assert reputation_for(s)==power
            assert s['species']==pid and s['groups']['government']==power
            assert len(talent_graph.trees_for(read('talents'),s))==2
        for subtype in p['subtypes']:
            for f in subtype['forms']:
                b=foundation(890+count,'custom',{'faction_id':pid,'subtype':subtype['id'],'form':f['value']})
                b['assigned_name']=choose_name(b,used);count+=1
                nm=b['assigned_name'];pool=pools[pid]
                assert nm['first_name'] in pool.get('first_'+b['gender'],pool['first'])
                assert nm['last_name'] in pool['last']
                assert nm==choose_name(b) or name_key(name_text(nm)) in used
                assert b['archetype'] in p['allowed_classes']
                prompt=image_prompt(b)
                assert p['visual']['anatomy'] in prompt and subtype['visual']['anatomy'] in prompt
                assert p['visual']['composition'] in prompt
                facts=biography_prompt(b,'de')
                assert p['species'] in facts and b['name_pool'] in facts
                if p['visual']['genderless']:
                    assert 'male with apparent age' not in prompt and 'female with apparent age' not in prompt
    assert len(used)==96
    assert count==288

def test_all_388_abilities_are_compatible_and_execute():
    profiles=read('species');defs=abilities()
    ally=recruit(101,'combat_medic','terrans')
    enemy=recruit(102,'vanguard','gravari')
    for i,d in enumerate(defs.values()):
        if d.get('species'):pid=d['species'][0]
        elif d.get('classes'):pid=next(pid for pid,p in profiles.items() if d['classes'][0] in p['allowed_classes'])
        else:pid='terrans'
        cl=(d.get('classes') or profiles[pid]['allowed_classes'])[0]
        power=d.get('groups',{}).get('government',[None])[0]
        c=recruit(300+i,cl,pid,power=power);st=c['state']
        assert ability_compatible(st,d),d['id']
        st['abilities'][d['id']]=5
        passive=d['category']=='passive';st['loadout']=[] if passive else [d['id']];st['passives']=[d['id']] if passive else []
        s=make_battle([c,ally],[enemy],773,difficulty='hard')
        s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0';u['ap']=5
        for p in u.get('resources',{}).values():p['current']=p['max']
        if passive:
            assert len(u['passive_effects'])>=len(d['effects'])
            simulate(s,steps=4)
        else:
            legal=valid_targets(s,u,s['abilities'][d['id']]);assert legal,d['id']
            assert d['id'] in {x['id'] for x in available(s,u)},d['id']
            action(s,d['id'],legal[0]['id'])
            if any(e['op']=='summon' for e in d['effects']):assert any(v.get('summon') for v in s['units']),d['id']
        assert all(0<=x['hp']<=x['max_hp'] and 0<=x['ap']<=5 and all(0<=p['current']<=p['max'] for p in x.get('resources',{}).values()) for x in s['units'])

def test_seeded_mirror_combat_sanity_all_classes_and_lineages():
    rng=random.Random(222719);people=read('species');rounds=[];wins={'A':0,'B':0,'draw':0};seen=set();pids=set()
    # Deterministic cycle through all twenty classes and all sixteen lineages.
    for i in range(24):
        teams=[]
        for side in range(2):
            team=[]
            for j in range(3):
                if i<10:
                    cl=list(classes())[(i*6+side*3+j)%20]
                    options=[pid for pid,p in people.items() if cl in p['allowed_classes']]
                    pid=options[(i+j+side)%len(options)]
                else:
                    pid=list(people)[(i*5+side*7+j)%len(people)];cl=rng.choice(people[pid]['allowed_classes'])
                seen.add(cl);pids.add(pid)
                team.append(recruit(4000+i*10+side*4+j,cl,pid,rank=4,level=40))
            teams.append(team)
        for a,b in (teams,teams[::-1]):
            s=simulate(make_battle(a,b,5000+i,control='ai',difficulty='hard'))
            assert s['status']=='complete' and s['round']<=s['round_limit']
            rounds.append(s['round']);wins[s['winner']]+=1
            for u in s['units']:
                assert 0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and u.get('revive_count',0)<=1
                assert all(0<=p['current']<=p['max'] for p in u.get('resources',{}).values())
    assert len(seen)==20 and len(pids)==16
    assert wins['draw']<len(rounds)//3
    print('Galactic battle sanity:',len(rounds),'trials; round range',min(rounds),max(rounds),'winners',wins)

def test_heat_headroom_cost_and_cooling_in_battle():
    from ud.combat_resources import legal,spend,regenerate
    c=recruit(17,'heavy_gunner','terrans');s=make_battle([c],[recruit(19,'vanguard','gravari')],42)
    u=next(x for x in s['units'] if x['id']=='A0')
    h=u['resources']['heat'];costly=next(a for a in abilities().values() if a.get('classes')==['heavy_gunner'] and 'heat' in a.get('resource_costs',{}))
    h['current']=0;assert not legal(u,costly)
    h['current']=h['max'];u['resources']['ammunition']['current']=10
    before=h['current'];events=[]
    spend(s,u,costly,lambda *a,**kw:events.append(kw));assert h['current']==before-costly['resource_costs']['heat']
    regenerate(s,u,lambda *a,**kw:None);assert h['current']>before-costly['resource_costs']['heat']
