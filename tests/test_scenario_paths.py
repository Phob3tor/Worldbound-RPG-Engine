"""Encounter-path integration, owner isolation, journal and portable settings."""
import copy,json
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Battle
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud import scenario_paths as paths,arena,combat
from ud.portable import safe_settings
from ud.relationship_lore import _settings as llm_settings

@pytest.fixture
def world(monkeypatch):
    data=copy.deepcopy(get_module('underworld-dynasty')['data']);scenes=list(data['prompts']['catalog']['scenes'])[:3]
    data['combat_rules']={**data.get('combat_rules',{}),'encounter':{'max_active':2,'rules':[{'id':'one_rule','name':'One rule','description':'Bounded effect','duration':2,'priority':1,'mods':{'initiative':.1}}]}}
    data['encounter_layers']={scenes[0]:[{'id':'surface','name':'Surface','background':scenes[0]},{'id':'deep','name':'Deep','background':scenes[1],'trigger_round':2,'stability':40}]}
    data['scenario_paths']={'enabled':True,'regions':[{'id':x,'name':x,'description':'A fictional room.'} for x in scenes],
      'paths':[{'id':'returning','name':'Returning room','description':'A familiar beginning.','home':scenes[0],'scenes':scenes,'rank':1,'level':1,'size':1,'phases':3,'stability':75,'rules':['one_rule'],'memento':'Recovered key'}]}
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows)
    monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None)
    import ud.enemy_portraits as ep
    monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);session=sessionmaker(eng,expire_on_commit=False)
    with module_scope('underworld-dynasty',data),session() as db:
        a=Account(username='owner',password='fake',display='Owner',settings={},game_mode='progression',points=11,training=22,recruit_tokens={'standard':10})
        other=Account(username='other',password='fake',display='Other',settings={},game_mode='progression',points=33,training=44,recruit_tokens={'standard':9});db.add_all([a,other]);db.flush()
        for acc in (a,other):
            b=foundation(42,overrides={'archetype':'brawler','rank':5});b['level']=20;st=finalize(b,local_bio(b));ch=Character(owner=acc.id,name='Anchor',rank=5,level=20,archetype='brawler',state=st);db.add(ch);db.flush()
            if acc is a:mine=ch
            else:theirs=ch
        db.commit()
        yield data,db,a,other,mine,theirs,scenes
    eng.dispose()


def test_configuration_and_plan_reproducibility(world):
    data,db,a,other,mine,theirs,scenes=world;paths.validate(data)
    p=data['scenario_paths']['paths'][0];one=paths.path_plan(p,1);same=paths.path_plan(p,1);two=paths.path_plan(p,2)
    assert one==same and one['seed']!=two['seed'] and one['stages'][0]['scene']==two['stages'][0]['scene']
    assert one['stages']!=two['stages'] and len(one['stages'])==3
    bad=copy.deepcopy(data);bad['scenario_paths']['paths'][0]['phases']=100
    with pytest.raises(ValueError):paths.validate(bad)
    bad=copy.deepcopy(data);bad['scenario_paths']['paths'][0]['rules']=['arbitrary_code']
    with pytest.raises(ValueError):paths.validate(bad)


def test_saved_compositions_owner_scope_and_no_reward(world):
    _,db,a,other,mine,theirs,scenes=world
    draft=paths.Compose(name='My Dream',scene=scenes[0],phases=2,alternate_scenes=[scenes[1]],rules=['one_rule'],stability=95,size=1,seed=313)
    c=paths.store_composition(draft,None,db,a)
    assert paths.catalog(db,other)['compositions']==[]
    with pytest.raises(HTTPException):paths.start_composition(c['id'],paths.Run(members=[theirs.id]),db,other)
    with pytest.raises(HTTPException):paths.start_composition(c['id'],paths.Run(members=[theirs.id]),db,a)
    with pytest.raises(HTTPException):paths.store_composition(paths.Compose(name='Invalid',scene=scenes[0],opponents=[theirs.id]),None,db,a)
    with pytest.raises(HTTPException):paths.store_composition(paths.Compose(name='Invalid',scene=scenes[0],rules=['custom-code']),None,db,a)
    result=paths.start_composition(c['id'],paths.Run(members=[mine.id]),db,a);row=db.get(Battle,result['id'])
    assert row.state['mode']=='training' and row.state['encounter']['stability']==95 and row.state['scenario_path']['stages'][1]['scene']==scenes[1]
    # Use authoritative move, force a completed phase state only to isolate transition and settlement logic.
    s=copy.deepcopy(row.state);s.update(status='complete',winner='A');row.state=s;db.commit()
    result=arena.move(row.id,arena.Move(auto=True,steps=1),db,a)
    assert result['status']=='active' and result['wave']==2 and result['background']==scenes[1] and row.status=='active'
    assert paths.journal(db,a)['shared_memories']==0 and (a.points,a.training,a.recruit_tokens)==(11,22,{'standard':10})
    s=copy.deepcopy(row.state);s.update(status='complete',winner='A');row.state=s;db.commit();result=arena.move(row.id,arena.Move(auto=True),db,a)
    assert row.status=='complete' and result['rewards']=={'promotion':0,'training':0,'xp':0,'tokens':{},'loot':[],'practice':True}
    again=arena.move(row.id,arena.Move(auto=True),db,a);assert again['rewards']==result['rewards']
    assert (a.points,a.training,a.recruit_tokens)==(11,22,{'standard':10})
    assert len(result['scenario_path']['stage_results'])==2
    assert paths.journal(db,a)['regions'] and not paths.journal(db,other)['regions']


def test_recurring_progress_resumes_and_memento_is_once(world):
    _,db,a,_,mine,_,_=world
    body=paths.Run(members=[mine.id],control='auto')
    first=paths.start_recurring('returning',body,db,a);again=paths.start_recurring('returning',body,db,a)
    assert first['id']==again['id'] and paths.state(a)['recurring']['returning']['visits']==1
    row=db.get(Battle,first['id'])
    for i in range(3):
        s=copy.deepcopy(row.state);s.update(status='complete',winner='A');row.state=s;db.commit();result=arena.move(row.id,arena.Move(auto=True),db,a)
        assert paths.state(a)['recurring']['returning']['best_phase']==i+1
    assert result['rewards']['scenario_memento']=='Recovered key'
    assert paths.state(a)['recurring']['returning']=={'visits':1,'wins':1,'best_phase':3,'active':None}
    second=paths.start_recurring('returning',body,db,a);assert second['id']!=first['id'] and second['scenario_path']['seed']!=first['scenario_path']['seed']
    row=db.get(Battle,second['id'])
    for _ in range(3):
        s=copy.deepcopy(row.state);s.update(status='complete',winner='A');row.state=s;db.commit();result=arena.move(row.id,arena.Move(auto=True),db,a)
    assert 'scenario_memento' not in result['rewards'] and paths.state(a)['recurring']['returning']['wins']==2
    assert (a.points,a.training)==(11,22)
    assert paths.journal(db,a)['recurring'][0]['memento']=='Recovered key'


def test_private_notes_and_portable_state(world):
    _,db,a,other,mine,_,scenes=world
    note=paths.note(paths.Note(title='private',text='SECRET-DREAM-TEXT'),None,db,a)
    assert not paths.journal(db,other)['notes']
    with pytest.raises(HTTPException):paths.remove_note(note['id'],db,other)
    assert 'SECRET-DREAM-TEXT' not in json.dumps(llm_settings(a))
    from ud.db import Job,Entry
    from ud.art_direction import image_settings
    settings={**a.settings,'comfy_mode':'mock'}
    job=Job(owner=a.id,payload={'settings':settings},result={});plan=Entry(owner=a.id,kind='art_generation_plan',name='mock plan',data={'settings':settings});db.add_all([job,plan]);db.commit()
    assert paths.KEY in a.settings and paths.KEY in settings
    assert paths.KEY not in job.payload['settings'] and paths.KEY not in plan.data['settings']
    assert paths.KEY not in image_settings(settings,'character_portrait')
    job.payload={'settings':settings};db.commit();assert paths.KEY not in db.get(Job,job.id).payload['settings']
    c=paths.store_composition(paths.Compose(name='dream',scene=scenes[0]),None,db,a)
    persisted=safe_settings(a.settings)[paths.KEY]
    assert persisted['notes'][note['id']]['text']=='SECRET-DREAM-TEXT' and c['id'] in persisted['compositions']
    restored=paths.merge_record(None,persisted);assert restored==persisted
    paths.note(paths.Note(title='private',text='changed'),note['id'],db,a)
    assert paths.journal(db,a)['notes'][0]['text']=='changed'
    paths.remove_note(note['id'],db,a);assert not paths.journal(db,a)['notes']


def test_layer_start_is_actual_and_bounded(world):
    _,db,a,_,mine,_,scenes=world
    d=paths.Compose(name='deep',scene=scenes[0],layer='deep',size=1)
    row=paths.store_composition(d,None,db,a);s=paths.start_composition(row['id'],paths.Run(members=[mine.id]),db,a)
    assert s['encounter']['layer_name']=='Deep' and s['encounter']['background']==scenes[1]
    with pytest.raises(HTTPException):paths.store_composition(paths.Compose(name='bad layer',scene=scenes[1],layer='deep'),None,db,a)


def test_real_dreaming_recurring_and_composer(monkeypatch):
    """The shipped content, not the synthetic fixture: real actions through move."""
    from ud.module_registry import discover
    from ud.content import ranks,classes
    from ud import enemy_portraits as ep
    from ud.portable import _export,Export,unpack
    module=discover(force=True)['the-dreaming']
    assert module['valid'],module['errors']
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows)
    monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None)
    monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);session=sessionmaker(eng,expire_on_commit=False)
    with module_scope('the-dreaming'), session() as db:
        a=Account(username='dream-real',password='fake',display='Dreamer',module_id='the-dreaming',settings={},game_mode='progression',points=11,training=22,recruit_tokens={'standard':10});db.add(a);db.flush();ids=[]
        for i in range(3):
            b=foundation(192+i,'custom',{'rank':max(ranks()),'archetype':list(classes())[i]});b['level']=ranks()[b['rank']]['max_level'];st=finalize(b,local_bio(b));ch=Character(owner=a.id,name=f'Dream {i}',rank=b['rank'],level=b['level'],archetype=b['archetype'],state=st);db.add(ch);db.flush();ids.append(ch.id)
        db.commit()
        cat=paths.catalog(db,a);assert len(cat['paths'])>=9 and len(cat['regions'])>=16 and cat['layers_by_scene']['lucid_gardens']
        first=paths.start_recurring(cat['paths'][0]['id'],paths.Run(members=ids,control='auto',approach='observe'),db,a)
        row=db.get(Battle,first['id']);v=first
        for _ in range(10):
            if v['status']!='active':break
            v=arena.move(row.id,arena.Move(auto=True,steps=1000),db,a)
        assert v['status']=='complete' and v['winner']=='A', (v['winner'],v['wave'],v['round'])
        assert v['wave']==v['waves'] and len(v['scenario_path']['stage_results'])==v['waves'] and v['rewards']['scenario_memento']
        assert (a.points,a.training,a.recruit_tokens)==(11,22,{'standard':10})
        layer=cat['layers_by_scene']['lucid_gardens'][-1]
        draft=paths.Compose(name='real replay',scene='lucid_gardens',layer=layer['id'],stability=77,rules=[cat['rules'][0]['id']],rank=1,level=1,size=1,phases=2,seed=101,allowed_forms=[],resources={'lucidity':2})
        saved=paths.store_composition(draft,None,db,a);run=paths.start_composition(saved['id'],paths.Run(members=ids,control='auto'),db,a)
        assert run['encounter']['layer_name']==layer['name'] and run['encounter']['stability']==77
        assert run['encounter']['allowed_forms']==[] if 'allowed_forms' in run['encounter'] else db.get(Battle,run['id']).state['encounter']['allowed_forms']==[]
        # Optional authored final boss really enters its phase mechanics, but never settles ordinary boss loot/clears.
        draft=paths.Compose(name='boss practice',scene='lucid_gardens',rank=1,level=1,size=1,phases=1,seed=222,boss=cat['bosses'][0]['id'])
        boss_comp=paths.store_composition(draft,None,db,a);br=paths.start_composition(boss_comp['id'],paths.Run(members=ids,control='auto'),db,a)
        assert br['boss']['id']==cat['bosses'][0]['id']
        for _ in range(10):
            if br['status']!='active':break
            br=arena.move(br['id'],arena.Move(auto=True,steps=1000),db,a)
        assert br['status']=='complete' and br['winner']=='A' and sum(e['kind']=='boss_phase' for e in br['log'])>=2
        assert br['rewards']['loot']==[] and br['rewards']['training']==0 and (a.points,a.training)==(11,22)
        paths.note(paths.Note(title='private',text='unsent'),None,db,a)
        _,files=unpack(_export(Export(),db,a).body);portable=json.loads(files['data.json'])['profile']['settings'][paths.KEY]
        assert portable['notes'] and portable['compositions'] and portable['recurring'][cat['paths'][0]['id']]['wins']==1
        assert paths.merge_record(None,portable)['recurring'][cat['paths'][0]['id']]['active'] is None
    eng.dispose()
