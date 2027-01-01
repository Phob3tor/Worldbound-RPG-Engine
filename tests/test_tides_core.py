"""Tides module mechanics, deterministic cultural identity, and battle balance."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible,image_prompt,biography_prompt,restrict_generated_alias
from ud.names import choose_name,name_text,choose_alias,name_key
from ud.compatibility import matrix
from ud.combat import make_battle,simulate,action,valid_targets,available,active,estimate,typed_status_resistance
from ud import talent_graph
from ud.faction_rules import reputation_for,reputation_factions

@pytest.fixture(autouse=True)
def tides():
    r=get_module('tides-of-fortune')
    assert r and r['valid'],r.get('errors')
    with module_scope('tides-of-fortune',copy.deepcopy(r['data'])):yield

def recruit(i,cl=None,pid=None,rank=6,level=135,power=None,origin=None,subtype=None,form=None,gender=None):
    if not pid:pid=next(p for p,v in read('species').items() if cl in v['allowed_classes'])
    ov={'archetype':cl or read('species')[pid]['allowed_classes'][0],'faction_id':pid,'rank':rank}
    if power or origin:ov['groups']={**({'power':power} if power else {}),**({'origin':origin} if origin else {})}
    if subtype:ov['subtype']=subtype
    if form:ov['form']=form
    if gender:ov['gender']=gender
    b=foundation(i,'custom',ov);b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_new_module_scope_and_distinct_kits():
    assert len(classes())==18 and len(read('species'))==4
    assert len(abilities())==376
    assert len({(x['target'],json.dumps(x['effects'],sort_keys=True)) for x in abilities().values()})>=350
    assert len(read('damage_types'))==11 and len(read('status_effects'))>=40
    assert len(read('combat_resources')['definitions'])==8
    assert len(read('summons')['templates'])==9
    assert len(read('talents')['trees'])==22
    assert len(read('groupings')[0]['members'])==9 and len(read('groupings')[1]['members'])==12
    assert len(read('campaign'))==8 and sum(len(c['missions']) for c in read('campaign'))>=40
    assert len(read('bosses'))>=12 and len(read('raids'))>=5
    assert len(reputation_factions())==12
    assert read('generation')['artstyle']=='realistic-painting'
    assert all(len([a for a in abilities().values() if a.get('classes')==[cl]])==20 for cl in classes())
    de=get_module('tides-of-fortune')['locales']['de']
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())

def test_heritage_names_all_forms_compatible_culture_and_maritime_power_independent():
    profiles=read('species');m=matrix();pools=read('names')['pools'];used=set();count=0
    powers=[g for g in read('groupings')[1]['members']]
    origins=[g['id'] for g in read('groupings')[0]['members']]
    for pid,p in profiles.items():
        assert sorted(m[pid]['classes'])==sorted(p['allowed_classes'])
        for cl in classes():
            if cl not in p['allowed_classes']:
                with pytest.raises(ValueError):foundation(84,'custom',{'archetype':cl,'faction_id':pid})
        # Pick compatible shared class and vary all independent political powers
        # and physical lineages, without leaking a name from the wrong culture.
        for power in powers:
            cl=next(c for c in p['allowed_classes'] if c in power['classes'])
            for origin in origins:
                b=foundation(700+count,'custom',{'archetype':cl,'faction_id':pid,'groups':{'power':power['id'],'origin':origin},'gender':'female'})
                count+=1
                nm=choose_name(b,used);pool=pools[origin]
                assert nm['first_name'] in pool['first_female'] and nm['last_name'] in pool['last']
                assert b['name_pool']==origin and reputation_for(b)==power['id'] and b['species']==pid
                assert len(talent_graph.trees_for(read('talents'),b))==2
        for subtype in p['subtypes']:
            for f in subtype['forms']:
                b=foundation(1900+count,'custom',{'faction_id':pid,'subtype':subtype['id'],'form':f['value']})
                b['assigned_name']=choose_name(b,used);count+=1
                nm=b['assigned_name'];pool=pools[b['name_pool']]
                assert nm['first_name'] in pool.get('first_'+b['gender'],pool['first'])
                assert nm['last_name'] in pool['last']
                assert b['archetype'] in p['allowed_classes']
                prompt=image_prompt(b)
                assert p['visual']['anatomy'] in prompt and subtype['visual']['anatomy'] in prompt
                assert p['visual']['composition'] in prompt
                facts=biography_prompt(b,'de')
                assert p['species'] in facts and b['name_pool'] in facts
                # Local and live paths are forced to use the identical seeded
                # epithet from that culture; LLM-proposed aliases cannot win.
                epithet=choose_alias(b);assert epithet==choose_alias(b)
                assert epithet in pool['alias'] or epithet==''
                ident=local_bio(b);assert ident['alias']==epithet
                fake={**ident,'alias':'Made-Up Alias','biography':'Made-Up Alias sailed at dawn.'}
                assert restrict_generated_alias(b,fake)['alias']==epithet
                assert 'Made-Up Alias' not in restrict_generated_alias(b,fake)['biography']
                assert '"assigned_alias":' in facts
    assert count==456 and len(used)==456
    # Cultural origin has no effect on a fixed seed's class/species aptitude,
    # underlying growth, traits or resistances. Only name/appearance provenance.
    a=foundation(777,'custom',{'archetype':'captain','faction_id':'humans','groups':{'power':'freeport_alliance','origin':'brinewich'}})
    b=foundation(777,'custom',{'archetype':'captain','faction_id':'humans','groups':{'power':'freeport_alliance','origin':'iroko_coast'}})
    for k in ['aptitude','growth','resistances','traits','potential']:assert a.get(k)==b.get(k),k
    assert a['origin']!=b['origin'] and a['name_pool']!=b['name_pool']

def test_supernatural_and_human_draw_probabilities():
    from ud.faction_rules import faction_id_for_seed
    counts={x:0 for x in read('species')}
    for i in range(10000):counts[faction_id_for_seed(i)]+=1
    assert .86<=counts['humans']/10000<=.90
    assert all(counts[k]>0 for k in counts)
    assert counts['cursed_mariners']>counts['drowned']>counts['sea_wraiths']

def test_all_376_abilities_compatible_and_execute():
    profiles=read('species');defs=abilities()
    ally=recruit(101,'surgeon','humans')
    enemy=recruit(102,'marine','humans')
    for i,d in enumerate(defs.values()):
        if d.get('species'):pid=d['species'][0]
        elif d.get('classes'):pid=next(pid for pid,p in profiles.items() if d['classes'][0] in p['allowed_classes'])
        else:pid='humans'
        cl=(d.get('classes') or profiles[pid]['allowed_classes'])[0]
        power=d.get('groups',{}).get('power',[None])[0]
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
    for i in range(24):
        teams=[]
        for side in range(2):
            team=[]
            for j in range(3):
                if i<10:
                    cl=list(classes())[(i*6+side*3+j)%18]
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
    assert len(seen)==18 and len(pids)==4
    assert wins['draw']<len(rounds)//3
    print('Tides battle sanity:',len(rounds),'trials; round range',min(rounds),max(rounds),'winners',wins)

def test_drenched_typed_resistance_and_status_expiry():
    c=recruit(17,'navigator','humans');s=make_battle([c],[recruit(19,'marine','humans')],42)
    a=next(x for x in s['units'] if x['id']=='A0');b=next(x for x in s['units'] if x['id']=='B0')
    fire={'op':'damage','type':'fire','power':1};lightning={'op':'damage','type':'lightning','power':1}
    before_fire=estimate(s,a,b,fire,1);before_light=estimate(s,a,b,lightning,1)
    b['effects']=[{'id':'drenched','turns':2,'stacks':1,'source':a['id']}]
    assert typed_status_resistance(s,b,'fire')==pytest.approx(.15)
    assert typed_status_resistance(s,b,'lightning')==pytest.approx(-.15)
    assert estimate(s,a,b,fire,1)<before_fire and estimate(s,a,b,lightning,1)>before_light
    b['effects']=[];assert estimate(s,a,b,fire,1)==pytest.approx(before_fire)
