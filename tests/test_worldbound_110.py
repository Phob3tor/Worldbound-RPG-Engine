"""Engine scaling, national naming and fame regression tests."""
import copy,json,shutil
from pathlib import Path
import pytest
from ud import content,module_registry as registry
from ud.rpg import foundation,finalize,local_bio,stats
from ud.names import choose_name
from ud import fame
from ud.progression import token_definitions,starter_tokens,drop_odds
ROOT=Path(__file__).resolve().parents[1]

def clone_module(root,id,nations,classes):
    p=root/id
    shutil.copytree(ROOT/'module-template/lantern-frontier',p)
    m=json.loads((p/'manifest.json').read_text());m.update(id=id,name=id)
    data={k:json.loads((p/v).read_text()) for k,v in m['content'].items()}
    # Scale the same optional-species-free fixture as 1.1. The updated 1.4
    # template now includes an illustrative two-species catalogue whose coverage
    # is intentionally fixed; dedicated tests exercise species-aware templates.
    m['content'].pop('species',None);data.pop('species',None)
    # The 1.8 example also opts into species-dependent anatomy and a
    # compendium. This deliberately species-free scale fixture opts out of both.
    for key in ('anatomy','compendium'):
        m['content'].pop(key,None);data.pop(key,None)
    m['mechanics']=[x for x in m.get('mechanics',[]) if x not in ('anatomy','compendium')]
    fac=data['factions'];g=data['gear_rules']
    for i in range(len(fac['factions']),nations):
        f=copy.deepcopy(next(iter(fac['factions'].values())));fid=f'nation_{i}';sid=f'set_{i}'
        old=copy.deepcopy(fac['sets'][f['set_id']]);old.update(name=f'Set {i}',faction_id=fid)
        f.update(id=fid,name=f'Nation {i}',set_id=sid,set_name=old['name'])
        fac['factions'][fid]=f;fac['sets'][sid]=old;g['sets'][sid]=copy.deepcopy(old)
    for i in range(len(data['classes']),classes):
        c=copy.deepcopy(data['classes'][0]);cid=f'class_{i}';c.update(id=cid,name=f'Class {i}');data['classes'].append(c)
        data['mastery'][cid]=[c['name'],'damage','attack']
    data['groupings']=[{'id':'guild','name':'Guild','members':[{'id':'guild_a','name':'Guild A'},{'id':'guild_b','name':'Guild B'}]}, {'id':'origin_group','name':'Origin','members':[{'id':f'origin_{i}','name':f'Origin {i}'} for i in range(25)]}]
    data['synergies']=[x for x in data['synergies'] if not x.get('group_conditions')]
    data['synergies'].append({'id':'guild_bonus','name':'Guild bonus','description':'Shared guild training','group_conditions':{'guild':{'same':2}},'effects':[{'type':'stat','stat':'attack','power':.02}]})
    m['content']['groupings']='content/groupings.json'
    if classes<=5:
        data['talents']={'format':'graph','enabled':False,'points':{'cap':0,'sources':[]},'trees':[]}
        data['compatibility']['rules']=[r for r in data['compatibility']['rules'] if r['target']!='talent']
    if classes>5:
        r=copy.deepcopy(data['rarity'][-1]);r.update(rank=7,name='Exalted',max_level=180,weight=.25);data['rarity'].append(r)
        pgr=data['progression'];ids=['standard','elite','rare','epic','legendary','mythic','exalted']
        pgr['token_definitions']=[{'id':k,'name':k.title(),'min_rank':i+1} for i,k in enumerate(ids)]
        probabilities=pgr['recruitment']['rarity_probabilities']
        for row in probabilities.values():row['7']=0
        probabilities['exalted']={str(i):100 if i==7 else 0 for i in range(1,8)}
        for row in pgr['drop_table']:row.append(1)
        data['market']['token_prices']['exalted']={'promotion':500,'training':400}
        data['prompts']['catalog']['token_art']['exalted']=['Exalted token','An engraved stone medallion']
    for k,path in m['content'].items():(p/path).write_text(json.dumps(data[k]))
    (p/'manifest.json').write_text(json.dumps(m))
    return p

def test_real_modules_scale(tmp_path,monkeypatch):
    libs=tmp_path/'modules';libs.mkdir()
    clone_module(libs,'small-world',3,5);clone_module(libs,'large-world',25,50)
    with monkeypatch.context() as mp:
        mp.setattr(registry,'MODULES',libs);mp.setattr(content,'MODULES',libs);records=registry.discover(force=True)
        for id,expected in [('small-world',(3,5)),('large-world',(25,50))]:
            rec=records[id];assert rec['valid'],rec['errors']
            assert (rec['counts']['factions'],rec['counts']['classes'])==expected
            with content.module_scope(id):
                from ud.groupings import groups_for
                from ud.combat import make_battle
                from ud.synergies import definitions
                cls='class_49' if id=='large-world' else 'keeper'
                rank=7 if id=='large-world' else 2
                b=foundation(42,'custom',{'rank':rank,'archetype':cls,'groups':{'guild':'guild_a','origin_group':'origin_24'}})
                b=finalize(b,local_bio(b))
                assert groups_for(b)['origin_group']=='origin_24' and stats(b)['hp']>0
                assert len(token_definitions())==(7 if id=='large-world' else 6)
                assert sum(starter_tokens().values())==10
                odds=drop_odds({"mode":"arena","enemy_params":{"rank":rank,"level":1,"size":1},"difficulty":"normal"})
                assert odds.get("total_tiers",len(content.ranks()))==len(content.read("progression")["drop_table"])
                from ud.talents import view
                talents=view(b,stats)
                assert talents['format']=='graph'
                assert len(talents['trees'])==(1 if id=='large-world' else 0)
                c={'id':'one','state':b,'name':'One'}
                d={'id':'two','state':copy.deepcopy(b),'name':'Two'}
                e={'id':'three','state':copy.deepcopy(b),'name':'Three'}
                s=make_battle([c,d],[e],72,synergy_rules=definitions())
                assert 'guild_bonus' in [x['id'] for x in s['synergies']['A']['active']]
                assert s['units'][0]['groups']['guild']=='guild_a'
    registry.discover(force=True)

def test_arena_cultural_names_and_fame():
    with content.module_scope('arena-of-empires'):
        names=content.read('names');assert names['pool_policy']=='strict'
        pools=names['pools'];assert len(pools)>=12
        used=set()
        for nation in content.read('factions')['factions']:
            for gender in ('female','male'):
                for seed in range(30):
                    b=foundation(seed,'custom',{'faction_id':nation,'gender':gender,'archetype':'murmillo','rank':1})
                    pool=pools[b['name_pool']];n=choose_name(b,used)
                    assert n['first_name'] in pool.get('first_'+gender,pool['first'])
                    assert n['last_name'] in pool.get('last_'+gender,pool['last'])
                    assert b['faction_id']==nation
                    if nation=='gauls':assert n['first_name']!='Gaius' and n['last_name']!='Flavius'
        b=foundation(4,'custom',{'rank':1})
        original=fame.view(b);assert original['points']==0
        gain=fame.award(b,{'damage':5000,'healing':3000,'kills':5},{'enemy_params':{'rank':6}},True)
        assert 0<gain<=30 and fame.view(b)['points']==gain
        assert 'fame' not in stats(b) # cosmetic only
