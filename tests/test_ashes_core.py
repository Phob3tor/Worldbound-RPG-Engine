"""Ashes authored core: independent ancestry, names, actual mechanics, and balance."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible,image_prompt,biography_prompt
from ud.names import choose_name,name_text,choose_alias
from ud.compatibility import matrix
from ud.combat import make_battle,simulate,action,valid_targets,available,active,estimate,typed_status_resistance
from ud.faction_rules import reputation_for,reputation_factions

@pytest.fixture(autouse=True)
def ashes():
    r=get_module('ashes-of-humanity')
    assert r and r['valid'],r.get('errors')
    with module_scope('ashes-of-humanity',copy.deepcopy(r['data'])):yield

def recruit(i,cl=None,pid=None,rank=6,level=135,power=None,origin=None,subtype=None,form=None,gender=None):
    if not pid:pid=next(p for p,v in read('species').items() if cl in v['allowed_classes'])
    ov={'archetype':cl or read('species')[pid]['allowed_classes'][0],'faction_id':pid,'rank':rank}
    if power or origin:ov['groups']={**({'affiliation':power} if power else {}),**({'origin':origin} if origin else {})}
    if subtype:ov['subtype']=subtype
    if form:ov['form']=form
    if gender:ov['gender']=gender
    b=foundation(i,'custom',ov);b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_new_module_scope_and_distinct_kits():
    assert len(classes())==20 and len(read('species'))==8
    assert len(abilities())==380
    assert len({(x['target'],json.dumps(x['effects'],sort_keys=True)) for x in abilities().values()})==380
    assert len(read('damage_types'))==13 and len(read('status_effects'))==53
    assert len(read('combat_resources')['definitions'])==8
    assert len(read('summons')['templates'])==8
    assert len(read('talents')['trees'])==48
    assert len(read('awakening')['paths'])==40
    assert len(read('groupings')[0]['members'])==8 and len(read('groupings')[1]['members'])==12
    assert len(read('campaign'))==8 and sum(len(c['missions']) for c in read('campaign'))==40
    assert len(reputation_factions())==12
    assert all(len([a for a in abilities().values() if a.get('classes')==[cl]])==18 for cl in classes())
    assert all(len([a for a in abilities().values() if a.get('classes')==[cl] and a.get('ability_type')=='ultimate'])==2 for cl in classes())
    de=get_module('ashes-of-humanity')['locales']['de']
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())
    ts=read('individualization')['traits']
    assert {t['kind'] for t in ts}=={'positive','negative','mixed'}
    assert all(t['description_de'] and 'Rekrutierung' in t['description_de'] for t in ts)
    for p in read('species').values():assert any(v>0 for v in p['resistances'].values()) and any(v<0 for v in p['resistances'].values())

def test_ancestry_affiliation_origin_independence_and_all_forms():
    profiles=read('species');m=matrix();pools=read('names')['pools'];used=set();count=0
    powers=read('groupings')[1]['members'];origins=[g['id'] for g in read('groupings')[0]['members']]
    for pid,p in profiles.items():
        assert sorted(m[pid]['classes'])==sorted(p['allowed_classes'])
        for cl in classes():
            if cl not in p['allowed_classes']:
                with pytest.raises(ValueError):foundation(84,'custom',{'archetype':cl,'faction_id':pid})
        for power in powers:
            cl=next(c for c in p['allowed_classes'] if c in power['classes'])
            for origin in origins:
                b=foundation(700+count,'custom',{'archetype':cl,'faction_id':pid,'groups':{'affiliation':power['id'],'origin':origin},'gender':'female'})
                count+=1
                nm=choose_name(b,used);pool=pools[pid]
                assert nm['first_name'] in pool['first_female'] and nm['last_name'] in pool['last']
                assert b['name_pool']==pid and reputation_for(b)==power['id'] and b['species']==pid
                assert b['groups']['origin']==origin
        for subtype in p['subtypes']:
            for f in subtype['forms']:
                b=foundation(1900+count,'custom',{'faction_id':pid,'subtype':subtype['id'],'form':f['value']})
                b['assigned_name']=choose_name(b,used);count+=1
                nm=b['assigned_name'];pool=pools[b['name_pool']]
                assert nm['first_name'] in pool.get('first_'+b['gender'],pool['first'])
                assert nm['last_name'] in pool['last']
                prompt=image_prompt(b)
                assert p['visual']['anatomy'] in prompt and subtype['visual']['anatomy'] in prompt
                assert p['visual']['composition'] in prompt
                assert p['species'] in biography_prompt(b,'de')
                assert choose_alias(b)==choose_alias(b)
    assert count==830 and len(used)==830
    # Political affiliation cannot grant forbidden vocation.
    with pytest.raises(ValueError):foundation(772,'custom',{'archetype':'mutant_brawler','faction_id':'humans'})
    with pytest.raises(ValueError):foundation(772,'custom',{'archetype':'marauder','faction_id':'humans','groups':{'affiliation':'white_lanterns'}})

def test_all_380_abilities_compatible_and_execute():
    profiles=read('species');defs=abilities()
    ally=recruit(101,'combat_medic','humans')
    enemy=recruit(102,'sentinel','humans')
    for i,d in enumerate(defs.values()):
        if d.get('species'):pid=d['species'][0]
        elif d.get('classes'):pid=next(pid for pid,p in profiles.items() if d['classes'][0] in p['allowed_classes'])
        else:pid='humans'
        cl=(d.get('classes') or profiles[pid]['allowed_classes'])[0]
        power=d.get('groups',{}).get('affiliation',[None])[0]
        if power and not any(g['id']==power and cl in g['classes'] for g in read('groupings')[1]['members']):
            cl=next(c for c in profiles[pid]['allowed_classes'] if any(g['id']==power and c in g['classes'] for g in read('groupings')[1]['members']))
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
    for i in range(12):
        teams=[]
        for side in range(2):
            team=[]
            for j in range(3):
                if i<8:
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
    assert len(seen)==20 and len(pids)==8
    assert wins['A']+wins['B']>0 and abs(wins['A']-wins['B'])<=4
    print('Ashes battle sanity:',len(rounds),'trials; round range',min(rounds),max(rounds),'winners',wins)

def test_wet_typed_resistance_and_status_expiry():
    c=recruit(17,'tech_hunter','humans');s=make_battle([c],[recruit(19,'sentinel','humans')],42)
    a=next(x for x in s['units'] if x['id']=='A0');b=next(x for x in s['units'] if x['id']=='B0')
    fire={'op':'damage','type':'fire','power':1};lightning={'op':'damage','type':'electrical','power':1}
    before_fire=estimate(s,a,b,fire,1);before_light=estimate(s,a,b,lightning,1)
    b['effects']=[{'id':'wet','turns':2,'stacks':1,'source':a['id']}]
    assert typed_status_resistance(s,b,'fire')==pytest.approx(.12)
    assert typed_status_resistance(s,b,'electrical')==pytest.approx(-.12)
    assert estimate(s,a,b,fire,1)<before_fire and estimate(s,a,b,lightning,1)>before_light
    b['effects']=[];assert estimate(s,a,b,fire,1)==pytest.approx(before_fire)
