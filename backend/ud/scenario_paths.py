"""Optional bounded encounter paths and a private, account-scoped compendium.

Uses the ordinary battle engine, owner-scoped roster, assets and durable Battle
rows. Custom compositions are always training battles. Authored recurring paths
can award a unique, cosmetic journal memento once; never currency or items.
Notes are separate from relationship-generation context and no LLM sees them.
"""
from __future__ import annotations
import copy,hashlib,random,re
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field,StrictInt,ValidationError
from sqlalchemy import select
from .auth import account
from .content import read,ranks,max_level
from .db import Account,Battle,Character,Entry,Media,get_db,uid,now
from .gear_rules import gear_lock

router=APIRouter(prefix='/api/scenario-paths')
KEY='scenario_paths_state'
MAX_COMPOSITIONS=40; MAX_NOTES=80; MAX_VISITS=1000000; MAX_PHASES=5
ID=re.compile(r'^[a-zA-Z0-9_-]{1,100}$')
DIFFICULTIES=('easy','normal','hard','expert')
APPROACHES={'recognize':('Follow the familiar landmark',0),'observe':('Pause and observe',12),'contradiction':('Follow the contradiction',-12)}


def cfg(data=None):
    return read('scenario_paths',{}) if data is None else data.get('scenario_paths',{})


def enabled():return cfg().get('enabled') is True

def require_enabled():
    if not enabled():raise HTTPException(404,'Encounter paths are unavailable in this world')


def known(data=None):
    """Catalogs used for validation. No client-supplied rule logic."""
    get=lambda k,d:read(k,d) if data is None else data.get(k,d)
    scenes=get('prompts',{}).get('catalog',{}).get('scenes',{})
    enc=get('combat_rules',{}).get('encounter',{})
    rules=enc.get('rules',[])
    rule_rows=[{'id':k,**v} for k,v in rules.items()] if isinstance(rules,dict) else rules
    times=get('world_rules',{}).get('time_states',{}).get('states',{})
    time_rows=[{'id':k,**v} for k,v in times.items()] if isinstance(times,dict) else times
    layers=get('encounter_layers',{}) or enc.get('scene_layers',{})
    layer_catalog={scene:{row['id']:row for row in rows if isinstance(row,dict) and 'id' in row} for scene,rows in layers.items()}
    return {'scenes':scenes,'encounter_enabled':bool(enc),'rules':{x['id']:x for x in rule_rows},'times':{x['id']:x for x in time_rows},
            'layers':layer_catalog,
            'bosses':{x['id']:x for x in get('bosses',[])},'ranks':{r['rank']:r for r in get('rarity',[])},
            'forms':{x['id']:x for x in get('combat_rules',{}).get('forms',[])},
            'resources':{x['id']:x for x in get('combat_resources',{}).get('definitions',[])},
            'max_rules':max(1,min(4,int(enc.get('max_active',enc.get('max_active_rules',3)))))}


def check(cond,msg):
    if not cond:raise ValueError(msg)


def ident(v):return isinstance(v,str) and bool(ID.fullmatch(v))


def int_range(v,lo,hi):return type(v) is int and lo<=v<=hi


def validate(data):
    c=cfg(data)
    if not c:return
    check(isinstance(c,dict) and set(c)<={'enabled','regions','paths'},'Unknown encounter path definition')
    check(type(c.get('enabled')) is bool,'Invalid scenario paths switch')
    if not c['enabled']:return
    from .module_registry import keyed
    catalogs=known(data);regions=keyed(c['regions'],'Encounter regions');paths=keyed(c['paths'],'Recurring paths')
    check(len(regions)<=100 and len(paths)<=100,'Encounter paths exceed module cap')
    for r in regions.values():
        check(r['id'] in catalogs['scenes'],'Unknown scenario region scene')
        check(isinstance(r.get('description'),str) and 1<=len(r['description'])<=1600,'Missing region description')
    for p in paths.values():
        check(set(p)<={'id','name','description','home','scenes','rank','level','size','phases','stability','boss','rules','difficulty','memento'},'Unknown recurring path field')
        check(isinstance(p.get('description'),str) and 1<=len(p['description'])<=1600,'Missing path description')
        check(p.get('home') in catalogs['scenes'] and isinstance(p.get('scenes'),list) and 1<=len(p['scenes'])<=30 and set(p['scenes'])<=set(catalogs['scenes']),'Invalid recurring scene path')
        check(int_range(p.get('phases'),2,MAX_PHASES) and int_range(p.get('size'),1,5),'Invalid encounter phase or enemy count')
        check(type(p.get('rank')) is int and p['rank'] in catalogs['ranks'] and int_range(p.get('level'),1,catalogs['ranks'][p['rank']]['max_level']),'Invalid encounter rank or level')
        check(int_range(p.get('stability'),0,100) and p.get('difficulty','normal') in DIFFICULTIES,'Invalid path conditions')
        check(not p.get('boss') or p['boss'] in catalogs['bosses'],'Unknown recurring boss')
        check(not p.get('memento') or isinstance(p['memento'],str) and len(p['memento'])<=160,'Invalid memento')
        check(isinstance(p.get('rules',[]),list) and len(p.get('rules',[]))<=catalogs['max_rules'] and len(set(p.get('rules',[])))==len(p.get('rules',[])) and set(p.get('rules',[]))<=set(catalogs['rules']),'Unknown path rule')


class StrictModel(BaseModel):
    model_config=ConfigDict(extra='forbid')


class Compose(StrictModel):
    name:str=Field(min_length=1,max_length=100)
    scene:str=Field(max_length=100)
    layer:str|None=None
    stability:int=Field(default=75,ge=0,le=100,strict=True)
    rules:list[str]=Field(default_factory=list,max_length=4)
    phases:int=Field(default=1,ge=1,le=MAX_PHASES,strict=True)
    alternate_scenes:list[str]=Field(default_factory=list,max_length=MAX_PHASES-1)
    rank:int=Field(default=1,ge=1,le=12,strict=True)
    level:int=Field(default=1,ge=1,le=1000,strict=True)
    size:int=Field(default=2,ge=1,le=5,strict=True)
    difficulty:str='normal'
    boss:str|None=None
    seed:int=Field(default=1,ge=0,le=2147483647,strict=True)
    opponents:list[str]=Field(default_factory=list,max_length=5)
    background_media:str|None=None
    allowed_forms:list[str]|None=Field(default=None,max_length=24)
    resources:dict[str,StrictInt]=Field(default_factory=dict)


def clean_compose(payload):
    """Canonical portable composition; validate references again before play."""
    try:d=Compose.model_validate(payload).model_dump()
    except ValidationError as e:raise ValueError('Invalid composition fields') from e
    c=known();d['name']=d['name'].strip()
    check(d['name'] and d['scene'] in c['scenes'] and set(d['alternate_scenes'])<=set(c['scenes']),'Unknown scene or missing title')
    check(len(d['alternate_scenes'])<=d['phases']-1,'Too many scenes for phase count')
    check(d['rank'] in c['ranks'] and d['level']<=c['ranks'][d['rank']]['max_level'],'Invalid rank or level')
    check(d['difficulty'] in DIFFICULTIES and (not d['boss'] or d['boss'] in c['bosses']),'Invalid difficulty or boss')
    check(d['layer'] is None or d['layer'] in c['times'] or d['layer'] in c['layers'].get(d['scene'],{}),'Unknown encounter layer')
    check(len(d['rules'])<=c['max_rules'] and len(d['rules'])==len(set(d['rules'])) and set(d['rules'])<=set(c['rules']),'Unknown or duplicate rule')
    check(len(d['opponents'])==len(set(d['opponents'])) and all(ident(v) for v in d['opponents']),'Invalid custom opponents')
    check(not d['background_media'] or ident(d['background_media']),'Invalid background image')
    check(d['allowed_forms'] is None or len(d['allowed_forms'])==len(set(d['allowed_forms'])) and set(d['allowed_forms'])<=set(c['forms']),'Unknown transformation form')
    check(c['encounter_enabled'] or (d['allowed_forms'] is None and not d['resources'] and not d['rules']),'Encounter overrides unavailable in this module')
    check(len(d['resources'])<=12 and set(d['resources'])<=set(c['resources']) and all(int_range(v,0,20) for v in d['resources'].values()),'Invalid initial resources')
    return d


def blank():return {'version':1,'compositions':{},'recurring':{},'notes':{}}


def validate_record(raw):
    check(enabled() and isinstance(raw,dict) and set(raw)==set(blank()) and raw['version']==1,'Invalid encounter path record')
    out=blank()
    rows=raw['compositions'];check(isinstance(rows,dict) and len(rows)<=MAX_COMPOSITIONS,'Too many compositions')
    for key,v in rows.items():
        check(ident(key),'Invalid saved composition ID');out['compositions'][key]=clean_compose(v)
    rows=raw['notes'];check(isinstance(rows,dict) and len(rows)<=MAX_NOTES,'Too many private notes')
    for key,v in rows.items():
        check(ident(key) and isinstance(v,dict) and set(v)=={'title','text','updated'} and isinstance(v['title'],str) and 1<=len(v['title'])<=120 and isinstance(v['text'],str) and 1<=len(v['text'])<=3000 and type(v['updated']) in (int,float) and 0<=v['updated']<=10**12,'Invalid journal note')
        out['notes'][key]=copy.deepcopy(v)
    paths={p['id'] for p in cfg()['paths']};rows=raw['recurring'];check(isinstance(rows,dict) and set(rows)<=paths,'Unknown recurring paths')
    for key,v in rows.items():
        check(isinstance(v,dict) and set(v)=={'visits','wins','best_phase','active'} and int_range(v['visits'],0,MAX_VISITS) and int_range(v['wins'],0,v['visits']) and int_range(v['best_phase'],0,MAX_PHASES) and (v['active'] is None or ident(v['active'])),'Invalid recurring progress')
        out['recurring'][key]=copy.deepcopy(v)
    return out


def state(a):return validate_record(a.settings[KEY]) if KEY in a.settings else blank()


def save(a,d):a.settings={**a.settings,KEY:validate_record(d)}


def merge_record(old,new):
    """Import keeps existing notes and paths on ID collision; never imports live run handles."""
    s=validate_record(old) if old else blank();n=validate_record(new)
    for field,cap in (('notes',MAX_NOTES),('compositions',MAX_COMPOSITIONS)):
        for id,v in n[field].items():
            if id not in s[field] and len(s[field])<cap:s[field][id]=v
    for id,v in n['recurring'].items():
        old=s['recurring'].get(id,{'visits':0,'wins':0,'best_phase':0,'active':None})
        s['recurring'][id]={k:max(old[k],v[k]) for k in ('visits','wins','best_phase')}
        s['recurring'][id]['active']=old['active']
    return validate_record(s)


def seed_for(path,visit):
    return int.from_bytes(hashlib.sha256(f'{path}:{visit}'.encode()).digest()[:4],'big')%2147483648


def path_plan(path,visit,approach='recognize'):
    """Familiar opening, bounded seeded alterations to later rooms and foes."""
    check(approach in APPROACHES,'Unknown encounter approach')
    c=known();seed=seed_for(path['id'] if approach=='recognize' else path['id']+':'+approach,visit);rng=random.Random(seed)
    stability_offset=APPROACHES[approach][1]
    rules=sorted(c['rules']);stages=[]
    for i in range(path['phases']):
        rs=list(path.get('rules',[]))
        if rules and len(rs)<c['max_rules'] and i>0:
            candidate=rng.choice(rules)
            if candidate not in rs:rs.append(candidate)
        level=min(c['ranks'][path['rank']]['max_level'],path['level']+rng.randrange(0,1+i*2))
        stages.append({'scene':path['home'] if i==0 else rng.choice(path['scenes']),'rank':path['rank'],'level':level,
                       'size':path['size'] if i==0 else max(1,min(5,path['size']+rng.choice([-1,0,1]))),'rules':rs,
                       'stability':max(0,min(100,path['stability']+stability_offset-i*8+rng.randint(-6,6))),
                       'boss':path.get('boss') if i==path['phases']-1 else None,'layer':None})
    return {'kind':'recurring','id':path['id'],'name':path['name'],'description':path['description'],'visit':visit,'approach':approach,'seed':seed,'difficulty':path.get('difficulty','normal'),'index':0,'stages':stages,'stage_results':[],
            'memento':path.get('memento') or path['name']+' · Memory recovered'}


def compose_plan(id,d):
    return {'kind':'composition','id':id,'name':d['name'],'index':0,'seed':d['seed'],'difficulty':d['difficulty'],'stage_results':[],
            'stages':[{'scene':([d['scene']]+d['alternate_scenes'])[i] if i<=len(d['alternate_scenes']) else d['scene'],
              'rank':d['rank'],'level':d['level'],'size':d['size'],'stability':d['stability'],'rules':d['rules'],'layer':d['layer'] if i==0 else None,
              'boss':d['boss'] if i==d['phases']-1 else None} for i in range(d['phases'])],
            'opponents':d['opponents'],'background_media':d['background_media'],'allowed_forms':d['allowed_forms'],'resources':d['resources']}


def _reference_check(db,a,d):
    from .roster import own
    for id in d.get('opponents',[]):
        c=own(db,id,a.id)
        if c.archived:raise HTTPException(422,'Choose available opponents')
    if d.get('background_media'):
        m=db.get(Media,d['background_media'])
        if not m or m.owner!=a.id:raise HTTPException(422,'Invalid background image')


def _stage_state(db,a,plan,left,right=None,control='A',surviving=None,previous=None):
    from . import arena,bosses
    from .combat import make_battle
    from .synergies import factions_for
    from .relationships import relations_for
    from .world_rules import scene_condition
    from .combat_metrics import carry_stages
    p=plan['stages'][plan['index']];seed=(plan['seed']+7919*plan['index'])%2147483648
    boss=p.get('boss');boss_setup=None
    if boss:
        definition=known()['bosses'][boss];tier={'id':'street','label':'Encounter boss','rank':p['rank'],'level':p['level'],'size':p['size']}
        boss_setup=(definition,tier);right=bosses.opponents(definition,tier,seed)
    elif not right:right=arena.enemies(seed+67,p['rank'],p['level'],p['size'])
    right=arena._enemy_portraits(db,a,right,'boss:'+boss if boss else None)
    initial=None
    if surviving:
        initial={f'A{i}':{'hp_fraction':min(1,max(.01,(surviving[c['id']]['hp']+.12*surviving[c['id']]['max_hp'])/max(1,surviving[c['id']]['max_hp'])))} for i,c in enumerate(left)}
    times=known()['times'];layer=p.get('layer')
    setup={'stability':p['stability'],'rules':p['rules'],'scene':p['scene']}
    if layer in known()['layers'].get(p['scene'],{}):setup['layer']=layer
    if plan.get('allowed_forms') is not None:setup['allowed_forms']=plan['allowed_forms']
    if plan.get('resources'):setup['resources']=plan['resources']
    from .custom_combat_rules import snapshot
    snap=previous.get('custom_game_rules') if previous else snapshot(a)
    s=make_battle(left,right,seed,'training',plan['difficulty'],{},control,45,initial=initial,
        synergy_factions=previous.get('synergy_factions',{}) if previous else factions_for(db,a.id),
        synergy_rules=previous.get('synergy_rules') if previous else None,
        relationship_pairs=previous.get('relationship_pairs',[]) if previous else relations_for(db,a.id,[v.get('id') for v in left+right]),
        builtin_factions_enabled=previous.get('builtin_factions_version')==1 if previous else True,boss_setup=boss_setup,
        scene_condition=scene_condition(p['scene']) or {'scene':p['scene']},time_state=layer if layer in times else None,encounter_setup=setup if known()['encounter_enabled'] else None,custom_snapshot=snap)
    s.update({'scenario_path':copy.deepcopy(plan),'reward_value':0,'free_progress':False,'mission':None,'background':p['scene'],
        'background_media':plan.get('background_media') or arena.scene_media(db,a,None,p['scene']),
        'wave':plan['index']+1,'waves':len(plan['stages']),'enemy_params':{'rank':p['rank'],'level':p['level'],'size':p['size']},
        'original_a':copy.deepcopy(previous['original_a'] if previous else left),'scenario_opponents':copy.deepcopy(right if plan.get('opponents') and not boss else previous.get('scenario_opponents',[]) if previous else []),'formations':{},'prior_records':arena._prior_records(previous) if previous else {}})
    if plan.get('background_media'):s['custom_background']=True
    if previous:
        s['log'].insert(0,{'kind':'encounter_phase','name':'A new layer opens · the previous phase was real','round':1,'wave':s['wave']})
        carry_stages(previous,s)
    return s


class Run(StrictModel):
    members:list[str]=Field(min_length=1,max_length=5)
    control:str='A'
    approach:str='recognize'


def _start(db,a,plan,body):
    from . import arena
    from .roster import own,display
    from .expeditions import assert_available as expedition_available
    from .farming import assert_available as farm_available
    if body.approach not in APPROACHES or (plan['kind']=='composition' and body.approach!='recognize'):raise HTTPException(422,'Unknown encounter approach')
    if len(set(body.members))!=len(body.members) or body.control not in ('A','auto'):raise HTTPException(422,'Choose an active Team A and valid control')
    opponents=plan.get('opponents',[])
    if set(body.members)&set(opponents):raise HTTPException(422,'A character cannot occupy both teams')
    expedition_available(db,a,body.members+opponents);farm_available(db,a,body.members+opponents)
    left=[own(db,id,a.id) for id in body.members]
    if any(v.archived or v.enemy for v in left):raise HTTPException(422,'Choose active roster members')
    _reference_check(db,a,plan)
    right=[display(own(db,id,a.id)) for id in opponents] or None
    try:s=_stage_state(db,a,plan,[display(c) for c in left],right,body.control)
    except ValueError as e:raise HTTPException(422,str(e)) from e
    row=Battle(owner=a.id,mode='training',state=s);db.add(row);db.flush();return row


def advance(db,a,s):
    """One transition per completed intermediate victory; no settlement until final phase."""
    if not s.get('scenario_path') or s['status']!='complete':return s
    p=copy.deepcopy(s['scenario_path']);index=p['index']
    history=s.get('encounter',{}).get('history',[]);actual_rules=sorted({e['rule'] for e in history if e.get('kind')=='encounter_rule_start' and e.get('rule')});actual_scenes=sorted({e['background'] for e in history if e.get('kind')=='encounter_layer' and e.get('background')})
    p['stage_results'].append({'phase':index+1,'scene':p['stages'][index]['scene'],'winner':s['winner'],'rounds':s['round'],'rules':actual_rules,'scenes':actual_scenes})
    s['scenario_path']=p
    if p['kind']=='recurring':
        r=state(a);progress=r['recurring'].get(p['id'])
        if progress and progress['visits']==p['visit']:
            progress['best_phase']=max(progress['best_phase'],sum(x['winner']=='A' for x in p['stage_results']));save(a,r)
    if s['winner']!='A' or index+1>=len(p['stages']):return s
    survivors={u['character']:u for u in s['units'] if u['side']=='A' and u.get('character') and u['hp']>0}
    left=[c for c in s['original_a'] if c['id'] in survivors]
    if not left:return s
    p['index']+=1
    return _stage_state(db,a,p,left,s.get('scenario_opponents') or None,s['control'],survivors,s)


def settle(db,a,row,s):
    """Training early-exit; profile progress is independent from wallet rewards."""
    if s['status']!='complete' or row.status=='complete':return
    p=s['scenario_path'];won=s['winner']=='A' and p['index']+1==len(p['stages'])
    result={'promotion':0,'training':0,'xp':0,'tokens':{},'loot':[],'practice':True}
    if p['kind']=='recurring':
        record=state(a);progress=record['recurring'].get(p['id'])
        if progress and progress['active']==row.id:
            progress['active']=None;progress['best_phase']=max(progress['best_phase'],sum(r['winner']=='A' for r in p['stage_results']))
            if won:
                first=progress['wins']==0;progress['wins']=min(progress['visits'],progress['wins']+1)
                if first:result['scenario_memento']=p['memento']
            save(a,record)
    row.status='complete';s['rewards']=result


@router.get('')
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();r=state(a);c=known()
    paths=[]
    for p in cfg()['paths']:
        progress=r['recurring'].get(p['id'],{'visits':0,'wins':0,'best_phase':0,'active':None})
        active=db.get(Battle,progress['active']) if progress['active'] else None
        if not active or active.owner!=a.id or active.status!='active':progress={**progress,'active':None}
        paths.append({**p,'progress':progress,'memento':p.get('memento') or p['name']+' · Memory recovered'})
    return {'regions':cfg()['regions'],'paths':paths,'encounter_enabled':c['encounter_enabled'],'approaches':[{'id':k,'name':v[0],'stability_change':v[1]} for k,v in APPROACHES.items()],'compositions':[{'id':id,**v} for id,v in r['compositions'].items()],
            'rules':[{'id':id,'name':v.get('name',id),'description':v.get('description','')} for id,v in c['rules'].items()],
            'layers_by_scene':{scene:[{'id':id,'name':v.get('name',id)} for id,v in rows.items()] for scene,rows in c['layers'].items()},
            'time_states':[{'id':id,'name':v.get('name',id)} for id,v in c['times'].items()],
            'bosses':[{'id':id,'name':v['name']} for id,v in c['bosses'].items()],'forms':[{'id':id,'name':v.get('name',id)} for id,v in c['forms'].items()],
            'resources':[{'id':id,'name':v.get('name',id)} for id,v in c['resources'].items()],'max_rules':c['max_rules'],'rank_limits':{k:v['max_level'] for k,v in c['ranks'].items()}}


@router.post('/compositions')
@router.put('/compositions/{id}')
def store_composition(body:Compose,id:str|None=None,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with gear_lock:
        db.refresh(a);r=state(a)
        if id is not None and id not in r['compositions']:raise HTTPException(404,'Composition not found')
        if id is None and len(r['compositions'])>=MAX_COMPOSITIONS:raise HTTPException(409,'Composition limit reached')
        try:d=clean_compose(body.model_dump())
        except ValueError as e:raise HTTPException(422,str(e)) from e
        _reference_check(db,a,d);key=id or uid();r['compositions'][key]=d;save(a,r);db.commit();return {'id':key,**d}


@router.delete('/compositions/{id}')
def delete_composition(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with gear_lock:
        db.refresh(a);r=state(a)
        if id not in r['compositions']:raise HTTPException(404,'Composition not found')
        del r['compositions'][id];save(a,r);db.commit();return {'ok':True}


@router.post('/compositions/{id}/start')
def start_composition(id:str,body:Run,db=Depends(get_db),a:Account=Depends(account)):
    from . import arena
    require_enabled()
    with arena.lock,gear_lock:
        db.refresh(a);d=state(a)['compositions'].get(id)
        if not d:raise HTTPException(404,'Composition not found')
        row=_start(db,a,compose_plan(id,d),body);db.commit();return arena.battle_view(row,db,a)


@router.post('/recurring/{id}/start')
def start_recurring(id:str,body:Run,db=Depends(get_db),a:Account=Depends(account)):
    from . import arena
    require_enabled();path=next((x for x in cfg()['paths'] if x['id']==id),None)
    if not path:raise HTTPException(404,'Recurring path not found')
    with arena.lock,gear_lock:
        db.refresh(a);r=state(a);p=r['recurring'].setdefault(id,{'visits':0,'wins':0,'best_phase':0,'active':None})
        current=db.get(Battle,p['active']) if p['active'] else None
        if current and current.owner==a.id and current.status=='active':return arena.battle_view(current,db,a)
        if p['visits']>=MAX_VISITS:raise HTTPException(409,'Visit limit reached')
        if body.approach not in APPROACHES:raise HTTPException(422,'Unknown encounter approach')
        row=_start(db,a,path_plan(path,p['visits']+1,body.approach),body);p['visits']+=1;p['active']=row.id;save(a,r);db.commit();return arena.battle_view(row,db,a)


class Note(StrictModel):
    title:str=Field(min_length=1,max_length=120)
    text:str=Field(min_length=1,max_length=3000)


@router.post('/journal/notes')
@router.put('/journal/notes/{id}')
def note(body:Note,id:str|None=None,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with gear_lock:
        db.refresh(a);r=state(a)
        if id is not None and id not in r['notes']:raise HTTPException(404,'Journal note not found')
        if id is None and len(r['notes'])>=MAX_NOTES:raise HTTPException(409,'Private note limit reached')
        if not body.title.strip() or not body.text.strip():raise HTTPException(422,'Note must not be blank')
        key=id or uid();d={'title':body.title.strip(),'text':body.text.strip(),'updated':now()};r['notes'][key]=d
        save(a,r);db.commit();return {'id':key,**d}


@router.delete('/journal/notes/{id}')
def remove_note(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with gear_lock:
        db.refresh(a);r=state(a)
        if id not in r['notes']:raise HTTPException(404,'Journal note not found')
        del r['notes'][id];save(a,r);db.commit();return {'ok':True}


@router.get('/journal')
def journal(db=Depends(get_db),a:Account=Depends(account)):
    """Local authored notes + compendium from owned records, no AI requests."""
    require_enabled();r=state(a)
    from .groupings import definitions,groups_for
    from itertools import combinations
    memory_pairs={};owned_names={}
    dims=definitions();found={d['id']:set() for d in dims};chars=[];species=set();subtypes=set();forms=set();regions=set();rules=set();foes=set();events=[]
    for ch in db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False).order_by(Character.created.desc())):
        s=ch.state;owned_names[ch.id]=ch.name
        for key,value in groups_for(s).items():
            if key in found and value:found[key].add(value)
        for key,collection in [('species',species),('subtype',subtypes),('form',forms)]:
            if isinstance(s.get(key),str):collection.add(s[key])
        if len(chars)<100:
            identity=s.get('identity',{});chars.append({'id':ch.id,'name':ch.name,'archetype':ch.archetype,'portrait':ch.portrait,'biography':identity.get('biography',s.get('biography','')),'archived':ch.archived})
    for b in db.scalars(select(Battle).where(Battle.owner==a.id,Battle.status=='complete').order_by(Battle.created.desc()).limit(1000)):
        s=b.state
        if s.get('background'):regions.add(s['background'])
        for e in [*s.get('log',[]),*s.get('encounter',{}).get('history',[])]:
            if e.get('kind') in ('rule_start','encounter_rule','dream_rule','rule_activate','encounter_rule_start') and e.get('rule'):rules.add(e['rule'])
            if e.get('kind')=='encounter_layer' and e.get('background'):regions.add(e['background'])
        enc=s.get('encounter',{});active=enc.get('active_rules',[])
        for x in active:
            if isinstance(x,dict) and x.get('id'):rules.add(x['id'])
            elif isinstance(x,str):rules.add(x)
        p=s.get('scenario_path',{})
        # Authored recurring journeys become cosmetic shared memories without
        # increasing relationship affinity or awarding any gameplay benefit.
        if p.get('kind')=='recurring':
            ids=sorted({x.get('id') for x in s.get('original_a',[]) if x.get('id') in owned_names})
            for left,right in combinations(ids,2):
                key=(p['id'],left,right)
                if len(memory_pairs)>=50 and key not in memory_pairs:continue
                memory=memory_pairs.setdefault(key,{'path':p['id'],'name':p['name'],'members':[left,right],'names':[owned_names[left],owned_names[right]],'latest_visit':p.get('visit',1),'outcome':s['winner'],'count':0})
                memory['count']+=1
        for st in p.get('stage_results',[]):
            regions.add(st['scene']);regions.update(st.get('scenes',[]));rules.update(st.get('rules',[]))
        if s.get('winner')=='A' and s.get('boss_id'):foes.add(s['boss_id'])
        if len(events)<35:events.append({'id':b.id,'name':p.get('name') or s.get('boss',{}).get('name') or s.get('mission') or s['mode'],'outcome':s['winner'],'scene':s.get('background'),'phases':s.get('wave',1)})
    for d in dims:
        if d['id'] in ('origin_region','preferred_region'):regions.update(found[d['id']])
    relics=[]
    for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='gear').limit(3000)):
        name=e.data.get('name') or e.name
        if name and name not in relics:relics.append(name)
    relations=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='relationship').order_by(Entry.created.desc()).limit(100)))
    return {'notes':[{'id':id,**v} for id,v in sorted(r['notes'].items(),key=lambda x:-x[1]['updated'])],
      'regions':[v for v in cfg()['regions'] if v['id'] in regions],
      'dimensions':[{'id':d['id'],'name':d['name'],'found':[v for v in d['members'] if v['id'] in found[d['id']]],'total':len(d['members'])} for d in dims],
      'species':sorted(species),'subtypes':sorted(subtypes),'forms':sorted(forms),'rules':sorted(rules),'defeated_bosses':sorted(foes),
      'artifacts':relics[:250],'events':events,'characters':chars,
      'recurring':[{'id':x['id'],'name':x['name'],'progress':r['recurring'].get(x['id'],{'visits':0,'wins':0,'best_phase':0,'active':None}),
        'memento':(x.get('memento') or x['name']+' · Memory recovered') if r['recurring'].get(x['id'],{}).get('wins',0) else None} for x in cfg()['paths']],
      'shared_dream_memories':list(memory_pairs.values()),'shared_memories':len(relations)+len(memory_pairs)}
