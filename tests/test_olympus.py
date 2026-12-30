"""Legends of Olympus authored content and executable mythic mechanics."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible,image_prompt
from ud.names import choose_name,name_text
from ud.compatibility import matrix
from ud.combat import make_battle,simulate,action,valid_targets,available,active
from ud import talent_graph,patrons

@pytest.fixture(autouse=True)
def olympus():
    r=get_module('legends-of-olympus'); assert r and r['valid'],r.get('errors')
    with module_scope('legends-of-olympus',copy.deepcopy(r['data'])):yield

def recruit(i,cl=None,pid=None,rank=6,level=80,patron=None):
    if not pid:pid=next(p for p,v in read('species').items() if cl in v['allowed_classes'])
    b=foundation(i,'custom',{'archetype':cl or read('species')[pid]['allowed_classes'][0],'faction_id':pid,'rank':rank})
    b['level']=level
    st=finalize(b,local_bio(b))
    if patron: st['patron_id']=patron;st['favor']=150
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_olympus_content():
    assert len(classes())==18 and len(abilities())>=300 and len(read('species'))==16
    assert len({(x['target'],json.dumps(x['effects'],sort_keys=True)) for x in abilities().values()})>=300
    assert sum(len(c['missions']) for c in read('campaign'))==35
    assert len(read('patrons')['patrons'])==16 and len(read('bosses'))==12
    assert len(read('raids'))==7 and len(read('summons')['templates'])==14
    assert len(read('talents')['trees'])==34
    assert len(read('damage_types'))==12
    assert {'petrified','charmed','drowning'}<={s['id'] for s in read('status_effects')}
    assert 'sword-and-sandal'==read('generation')['artstyle']

def test_olympus_compatibility_and_strict_names():
    people=read('species'); m=matrix(); pools=read('names')['pools']; used=set()
    for pid,p in people.items():
        assert sorted(m[pid]['classes'])==sorted(p['allowed_classes'])
        for cl in classes():
            if cl not in p['allowed_classes']:
                with pytest.raises(ValueError):foundation(83,'custom',{'archetype':cl,'faction_id':pid})
        pool=pools[pid]
        for seed in range(24):
            b=foundation(seed,'custom',{'faction_id':pid}); nm=choose_name(b,used)
            assert nm['first_name'] in pool['first_'+b['gender']]
            assert nm['last_name'] in pool['last']
            assert b['archetype'] in p['allowed_classes']
        s=recruit(92,pid=pid)['state']
        assert len(talent_graph.trees_for(read('talents'),s))==2
        assert p['portrait_hint'] in image_prompt(s)
    assert len(used)==384

def test_patrons_independent_and_unlock():
    for patron in read('patrons')['patrons']:
        s=recruit(427,cl='hoplite',pid='mortals')['state'];s['patron_id']=patron['id'];s['favor']=0
        base=stats(s);aid=patron['ability_id']
        assert not ability_compatible(s,abilities()[aid])
        patrons.grant(s,150);assert s['favor']==150 and aid in s['abilities']
        assert ability_compatible(s,abilities()[aid])
        assert patrons.view(s)['tier']==3
        assert stats(s)['power']>=base['power']
        patrons.grant(s,100000);assert s['favor']==1000

def test_all_olympus_abilities_execute():
    people=read('species');defs=abilities()
    ally=recruit(101,'priest','mortals');enemy=recruit(102,'hoplite','mortals')
    for i,d in enumerate(defs.values()):
        cl=d['classes'][0]
        if d.get('factions'):
            pid=d['factions'][0]
        else:pid=next(p for p,v in people.items() if cl in v['allowed_classes'])
        c=recruit(200+i,cl,pid,patron=(d.get('patrons') or [None])[0]); st=c['state']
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

def test_seeded_olympus_battle_sanity():
    rng=random.Random(222719);people=read('species');rounds=[];wins={'A':0,'B':0,'draw':0}
    # All peoples and classes participate in mixed legal teams; mirror orientations.
    for i in range(24):
        teams=[]
        for side in range(2):
            team=[]
            for j in range(3):
                pid=list(people)[(i*5+side*7+j)%len(people)];cl=rng.choice(people[pid]['allowed_classes'])
                team.append(recruit(4000+i*10+side*4+j,cl,pid,rank=4,level=40))
            teams.append(team)
        for a,b in (teams,teams[::-1]):
            s=simulate(make_battle(a,b,5000+i,control='ai',difficulty='hard'))
            assert s['status']=='complete' and s['round']<=s['round_limit']
            rounds.append(s['round']);wins[s['winner']]+=1
            for u in s['units']:
                assert 0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and u.get('revive_count',0)<=1
                assert all(0<=p['current']<=p['max'] for p in u.get('resources',{}).values())
    print('Olympus battle sanity:',len(rounds),'trials; round range',min(rounds),max(rounds),'winners',wins)

def test_ancestral_attribute_bonuses_and_localization():
    people=read('species');a=foundation(341,'custom',{'archetype':'hoplite','faction_id':'mortals','subtype':people['mortals']['subtypes'][0]['id']})
    b=foundation(341,'custom',{'archetype':'hoplite','faction_id':'divine_automata','subtype':people['divine_automata']['subtypes'][0]['id']})
    assert a['aptitude']['dexterity']==b['aptitude']['dexterity']+2
    assert b['aptitude']['vitality']==a['aptitude']['vitality']+2
    assert a['growth']['dexterity']-b['growth']['dexterity']==pytest.approx(.045)
    assert b['growth']['vitality']-a['growth']['vitality']==pytest.approx(.045)
    rec=get_module('legends-of-olympus')
    en=rec['locales']['en'];de=rec['locales']['de']
    assert isinstance(en,dict)
    for k in ('Mortals','Divine Automata','Hoplite','Divine Favor','Patron','Petrified','Bronze Votive'):
        assert de[k] and de[k]!=k
    assert all(a['description'] in de for a in abilities().values())
    assert rec['terminology']['en']['Headquarters']=='Pilgrim Sanctuary'
    assert rec['terminology']['de']['Headquarters']=='Heiligtum'

def test_petrification_uses_shared_control_guard():
    from ud.combat import apply_status
    left=recruit(301,'enchantress','gorgons');right=recruit(302,'hoplite','mortals')
    s=make_battle([left],[right],101)
    actor,target=s['units'][0],s['units'][1]
    d={'op':'status','status':'petrified','duration':1,'chance':1.}
    assert s['statuses']['petrified']['stun'] is True
    target['stun_guard']=1
    for _ in range(10):apply_status(s,actor,target,d)
    assert not any(e['id']=='petrified' for e in target['effects'])
    target['stun_guard']=0
    target['effects']=[{'id':'stunned','turns':1,'stacks':1,'source':actor['id']}]
    for _ in range(10):apply_status(s,actor,target,d)
    assert not any(e['id']=='petrified' for e in target['effects'])
