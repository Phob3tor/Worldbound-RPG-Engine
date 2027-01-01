"""Optional generic supernatural bindings, signed relic modifiers and regional standing.
All definitions are module data; no setting-specific IDs in mechanics. State is
account scoped, bounded, and changed only on authoritative actions/settlements.
"""
from __future__ import annotations
import copy,math
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Entry,get_db
from .gear_rules import gear_lock
from .progression import CAP,is_progression
router=APIRouter(prefix='/api')
STATS={'hp','attack','defense','initiative','accuracy','evasion','status_resistance','resistance','crit','status_accuracy'}
FLAT={'accuracy','evasion','status_resistance','resistance','crit','status_accuracy'}
PASSIVES={'opening_shield':.08,'round_heal':.02,'counter':.06,'passive_reflect':.04}
MAX_LEVEL=3; STANDING_CAP=100; HISTORY_CAP=120

def cfg(data=None):
    if data is not None:return data.get('frontier_systems',{})
    from .compatibility import _peek
    return _peek('frontier_systems',{})
def enabled():return cfg().get('enabled') is True
def catalog():return copy.deepcopy(cfg()) if enabled() else {'enabled':False}
def check(ok,msg):
    if not ok:raise ValueError(msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def validmod(d,cap=.08):
    check(isinstance(d,dict) and set(d)<=STATS and all(type(v) in (float,int) and math.isfinite(v) and -cap<=v<=cap for v in d.values()),'Invalid signed modifier')
def _index(key,c=None):return {x['id']:x for x in (cfg() if c is None else c).get(key,[])}
def validate(data):
    c=cfg(data)
    if not c:return
    from .module_registry import keyed
    check(type(c.get('enabled')) is bool,'Invalid frontier systems flag')
    if not c['enabled']:return
    check(set(c)<={'enabled','bindings','standing','regions','events','curses','rival_transitions','discovery_group'},'Unknown frontier systems field')
    phasecfg=data.get('world_rules',{}).get('time_states',{})
    phases={x['id'] for x in phasecfg.get('states',[]) if isinstance(x,dict)} if isinstance(phasecfg,dict) else set()
    # Time definitions can be keyed by IDs instead of an array.
    raw=phasecfg.get('states',{}) if isinstance(phasecfg,dict) else {}
    if isinstance(raw,dict):phases=set(raw)
    resources=data.get('combat_resources',{}).get('definitions',[])
    res=set(resources) if isinstance(resources,dict) else {x['id'] for x in resources if isinstance(x,dict)}
    def phase_effects(d):
        pm=d.get('phase_modifiers',{});rm=d.get('phase_regen',{})
        check(isinstance(pm,dict) and isinstance(rm,dict),'Invalid conditional effects')
        if phases:check((set(pm)|set(rm))<=phases,'Unknown conditional time phase')
        for v in pm.values():validmod(v,.08)
        for v in rm.values():
            check(isinstance(v,dict) and (not res or set(v)<=res) and all(integer(n,-1,1) for n in v.values()),'Invalid conditional resource regeneration')
    def described(d):check(isinstance(d.get('description'),str) and 1<=len(d['description'])<=1200,'Missing lore description')
    for p in keyed(c['bindings'],'Bindings').values():
        described(p);check(integer(p.get('min_rank'),1,12) and integer(p.get('min_level'),1,200),'Invalid binding gate')
        check(isinstance(p.get('costs'),list) and len(p['costs'])==MAX_LEVEL and all(integer(x,1,1000) for x in p['costs']),'Invalid binding costs')
        check(isinstance(p.get('visual'),str) and len(p['visual'])<=400,'Invalid binding visual')
        validmod(p['modifiers'],.055);phase_effects(p)
        check(any(n<0 for n in p['modifiers'].values()) or any(n<0 for m in p.get('phase_modifiers',{}).values() for n in m.values()) or any(n<0 for m in p.get('phase_regen',{}).values() for n in m.values()),'Binding needs a tradeoff')
        pas=p.get('passive',{});check(set(pas)=={'op','power'} and pas['op'] in PASSIVES and type(pas['power']) in (int,float) and 0<pas['power']<=PASSIVES[pas['op']],'Invalid binding passive')
    axes=keyed(c['standing'],'Standing axes');check(len(axes)<=12,'Too many standing axes')
    for a in axes.values():described(a)
    group=c.get('discovery_group');members={m['id'] for g in data.get('groupings',[]) if g['id']==group for m in g['members']}
    if group:check(bool(members),'Unknown discovery grouping')
    regions=keyed(c['regions'],'Regions');scenes=set(data.get('prompts',{}).get('catalog',{}).get('scenes',{}))
    for r in regions.values():
        if r.get('affiliation'):check(r['affiliation'] in members,'Unknown regional affiliation')
        described(r);check(r.get('scene') in scenes,'Unknown region scene');check(isinstance(r.get('scenes'),list) and set(r['scenes'])<=scenes,'Unknown region scenes')
        check(r.get('axis') in axes and integer(r.get('offer_threshold',0),0,100),'Unknown region standing')
    for e in keyed(c['events'],'Regional events').values():
        described(e);check(e.get('region') in regions and e.get('axis') in axes,'Unknown event region/axis')
        check(integer(e.get('required'),0,100) and integer(e.get('wins'),1,8) and integer(e.get('standing'),1,15) and integer(e.get('reward'),1,1000),'Invalid event gate or reward')
    curses=c.get('curses',{});check(isinstance(curses,dict) and len(curses)<=200,'Invalid cursed relic catalog')
    bases=[r.get("id") for rows in data.get("gear_rules",{}).get("bases",{}).values() for r in rows]
    check(all(bases.count(id)==1 for id in curses),"Cursed base IDs must exist and be unique")
    for b in curses.values():
        check(isinstance(b.get('name'),str) and b['name'],'Invalid relic name');described(b);validmod(b['modifiers'],.08);phase_effects(b)
        check(any(n>0 for n in b['modifiers'].values()) or b.get('phase_modifiers'),'Relic needs a benefit')
        check(any(n<0 for n in b['modifiers'].values()) or any(n<0 for m in b.get('phase_modifiers',{}).values() for n in m.values()) or any(n<0 for m in b.get('phase_regen',{}).values() for n in m.values()),'Relic needs a drawback')
    trans=c.get('rival_transitions',[]);check(isinstance(trans,list) and len(trans)<=12,'Invalid rival transitions')
    for t in trans:
        check(integer(t.get('stage'),2,12) and isinstance(t.get('label'),str) and 1<=len(t['label'])<=160 and isinstance(t.get('visual'),str) and len(t['visual'])<=400,'Invalid rival transition')

def binding_def(s):
    b=s.get('binding')
    return _index('bindings').get(b.get('id')) if enabled() and isinstance(b,dict) else None
def validate_state(s):
    if 'binding' in s:
        b=s['binding'];p=binding_def(s)
        check(p and set(b)=={'id','level'} and integer(b['level'],1,MAX_LEVEL),'Invalid binding')
        check(s['rank']>=p['min_rank'] and s['level']>=p['min_level'],'Binding gate unmet')
    if 'standing' in s:validate_standing(s['standing'])
def validate_standing(d):
    check(enabled() and isinstance(d,dict) and set(d)<=set(_index('standing')) and all(integer(v,0,STANDING_CAP) for v in d.values()),'Invalid standing')
    return dict(d)
def _merge(out,mods,scale=1,cap=.14):
    for k,v in mods.items():out[k]=max(-cap,min(cap,out.get(k,0)+v*scale))
def curse_id(item):
    if not isinstance(item,dict):return None
    return str(item.get('base_id') or item.get('id') or '').split(':')[-1]
def curse_for(item):
    if not enabled():return None
    return cfg().get('curses',{}).get(curse_id(item))
def curse_view(item):
    c=curse_for(item)
    return {**copy.deepcopy(c),"id":curse_id(item)} if c else None
def _curses(s):
    if not enabled() or not s.get('equipment'):return []
    from .gear_rules import eligible_equipment
    return [c for i in eligible_equipment(s).values() if (c:=curse_for(i))]
def static_modifiers(s):
    if not enabled():return {}
    out={};p=binding_def(s)
    if p:_merge(out,p['modifiers'],s['binding']['level']/MAX_LEVEL)
    for c in _curses(s):_merge(out,c['modifiers'])
    return out
def combat_modifiers(s,phase):
    if not enabled():return {}
    out={};p=binding_def(s)
    if p:_merge(out,p.get('phase_modifiers',{}).get(phase,{}),s['binding']['level']/MAX_LEVEL, .10)
    for c in _curses(s):_merge(out,c.get('phase_modifiers',{}).get(phase,{}),1,.10)
    return out
def resource_adjustments(s,phase):
    if not enabled():return {}
    p=binding_def(s);out={}
    for d in ([p] if p and s['binding']['level']>=2 else [])+_curses(s):
        for k,v in d.get('phase_regen',{}).get(phase,{}).items():out[k]=max(-1,min(1,out.get(k,0)+v))
    return out
def apply_stats(stats,s,level=None,rank=None):
    if not enabled():return
    for k,v in static_modifiers({**s,'level':level or s['level'],'rank':rank or s['rank']}).items():
        if k not in stats:continue
        stats[k]=round(max(.01,min(.98,stats[k]+v)),3) if k in FLAT else max(1,round(stats[k]*(1+v)))
def binding_passives(s):
    p=binding_def(s)
    if not p:return []
    e=p['passive'];return [{**e,'power':round(e['power']*s['binding']['level']/MAX_LEVEL,4)}]
def binding_visual(s):
    p=binding_def(s);return p.get('visual','') if p else ''
def binding_view(s):
    if not enabled():return None
    return {'selected':copy.deepcopy(s.get('binding')),'standing':s.get('standing',{}),'modifiers':static_modifiers(s),'visual':binding_visual(s)}
def change_binding(s,id):
    """Returns a server-authoritative training cost, changes only on valid input."""
    check(enabled(),'Bindings unavailable')
    p=_index('bindings').get(id);cur=s.get('binding',{})
    if id is None:
        check(bool(cur),'No binding selected');s.pop('binding');return 5
    check(p is not None and s['rank']>=p['min_rank'] and s['level']>=p['min_level'],'Binding requirements unmet')
    level=cur.get('level',0)+1 if cur.get('id')==id else 1
    check(level<=MAX_LEVEL,'Maximum binding level reached')
    cost=p['costs'][level-1]+(5 if cur and cur.get('id')!=id else 0)
    s['binding']={'id':id,'level':level};validate_state(s);return cost

def affiliations():
    from .groupings import definitions
    group=cfg().get('discovery_group')
    return [{k:m[k] for k in ('id','name','description') if k in m} for d in definitions() if d['id']==group for m in d['members']]
def discovered_group(state):
    from .groupings import groups_for
    return groups_for(state).get(cfg().get('discovery_group'))
def boss_catalog():
    from .content import read
    return [{k:b[k] for k in ('id','name','description','background')} for b in read('bosses',[])]
def blank():return {'version':1,'standing':{},'completed':[],'visited':[],'known_bindings':[],'known_relics':[],'known_factions':[],'known_bosses':[],'active':None,'encounters':[]}
def validate_progress(p):
    check(enabled() and isinstance(p,dict) and set(p)<=set(blank()) and set(blank())-set(p)<={'known_bosses','known_factions'} and p.get('version')==1,'Invalid regional progress')
    p={**blank(),**p}
    validate_standing(p['standing']);indices={'completed':set(_index('events')),'visited':set(_index('regions')),'known_bindings':set(_index('bindings')),'known_relics':set(cfg().get('curses',{})),'known_factions':{m['id'] for m in affiliations()},'known_bosses':{b['id'] for b in boss_catalog()}}
    for k,ids in indices.items():
        check(isinstance(p[k],list) and all(isinstance(v,str) for v in p[k]) and len(set(p[k]))==len(p[k]) and set(p[k])<=ids,'Invalid regional list '+k)
    check(isinstance(p['encounters'],list) and len(p['encounters'])<=HISTORY_CAP and all(isinstance(v,str) and 1<=len(v)<=100 for v in p['encounters']),'Invalid encounter history')
    if p['active'] is not None:
        a=p['active'];check(isinstance(a,dict) and set(a)=={'id','wins'} and a['id'] in indices['completed'] and a['id'] not in p['completed'] and integer(a['wins'],0,_index('events')[a['id']]['wins']-1),'Invalid active event')
    return copy.deepcopy(p)
def progress(a):
    if not enabled():return blank()
    p=a.settings.get('frontier_progress');return validate_progress(p) if p else blank()
def save(a,p):a.settings={**a.settings,'frontier_progress':validate_progress(p)}
def merge_progress(old,new):
    a=validate_progress(old) if old else blank();b=validate_progress(new) if new else blank()
    for k in ('completed','visited','known_bindings','known_relics','known_factions','known_bosses'):a[k]=sorted(set(a[k])|set(b[k]))
    for k,v in b['standing'].items():a['standing'][k]=max(a['standing'].get(k,0),v)
    if a['active'] is None:a['active']=b['active']
    if a['active'] and a['active']['id'] in a['completed']:a['active']=None
    a['encounters']=list(dict.fromkeys(a['encounters']+b['encounters']))[-HISTORY_CAP:]
    return validate_progress(a)
def _inc(d,axis,n):d[axis]=min(STANDING_CAP,max(0,d.get(axis,0)+n))
def _unique(d,k,v):
    if v not in d[k]:d[k].append(v)
def record_relic(a,item):
    if not curse_for(item):return
    p=progress(a);_unique(p,"known_relics",curse_id(item));save(a,p)
def record_character(a,state):
    if not enabled():return
    group=discovered_group(state)
    if group:
        p=progress(a);_unique(p,'known_factions',group);save(a,p)
def visit_region(a,scene):
    if not enabled():return
    p=progress(a)
    for r in cfg()['regions']:
        if scene==r['scene'] or scene in r['scenes']:
            _unique(p,'visited',r['id']);_inc(p['standing'],r['axis'],1)
            if r.get('affiliation'):_unique(p,'known_factions',r['affiliation'])
    save(a,p)
def record_battle(db,a,s,row_id):
    if not enabled() or s.get('mode') in ('training','sandbox') or s.get('winner')!='A':return
    p=progress(a);bid=str(row_id)
    if bid in p['encounters']:return
    p['encounters']=(p['encounters']+[bid])[-HISTORY_CAP:];axes=_index('standing');regions=_index('regions')
    scene=s.get('background') or s.get('scene') or s.get('background_id');regions_here=[x for x in regions.values() if scene==x['scene'] or scene in x['scenes']]
    gained={}
    for r in regions_here:
        _unique(p,'visited',r['id']);gained[r['axis']]=max(1,gained.get(r['axis'],0))
        if r.get('affiliation'):_unique(p,'known_factions',r['affiliation'])
    # Optional data-driven ordinary activity standing routes.
    for axis,d in axes.items():
        if s.get('mode') in d.get('modes',[]):gained[axis]=max(1,gained.get(axis,0))
    aevent=p['active']
    if aevent:
        e=_index('events')[aevent['id']]
        if any(r['id']==e['region'] for r in regions_here):
            aevent['wins']+=1
            if aevent['wins']>=e['wins']:
                _unique(p,'completed',e['id']);p['active']=None
                gained[e['axis']]=gained.get(e['axis'],0)+e['standing']
                from .custom_combat_rules import reward_scale
                n=reward_scale(s,e['reward'],'training');before=a.training
                a.training=min(CAP,a.training+n);s.setdefault('rewards',{})['regional_event']={'id':e['id'],'training':a.training-before if s.get('custom_game_rules') else e['reward']}
    from .custom_combat_rules import reward_scale
    gained={k:reward_scale(s,v,'module_resources') for k,v in gained.items()}
    for k,v in gained.items():_inc(p['standing'],k,v)
    if s.get('boss_id') in {b['id'] for b in boss_catalog()}:_unique(p,'known_bosses',s['boss_id'])
    for unit in s.get('original_a',[]):
        cid=unit.get('id');char=db.get(Character,cid) if cid else None
        if not char or char.owner!=a.id or char.enemy:continue
        state=copy.deepcopy(char.state);d=state.get('standing',{})
        for k,v in gained.items():_inc(d,k,v)
        state['standing']=d;char.state=state
        if (group:=discovered_group(state)):_unique(p,'known_factions',group)
        if state.get('binding'):_unique(p,'known_bindings',state['binding']['id'])
        for item in state.get('equipment',{}).values():
            if curse_for(item):_unique(p,'known_relics',curse_id(item))
    save(a,p)
def market_discount(a):
    if not enabled():return 0
    p=progress(a)
    return .08 if any(p['standing'].get(r['axis'],0)>=r.get('offer_threshold',101) for r in _index('regions').values()) else 0

def _own(db,a,id):
    c=db.get(Character,id)
    if not c or c.owner!=a.id or c.deleted or c.enemy:raise HTTPException(404,'Character not found')
    return c
class BindRequest(BaseModel):id:str|None=None
@router.get('/characters/{id}/binding')
def get_binding(id:str,db=Depends(get_db),a:Account=Depends(account)):
    if not enabled():raise HTTPException(404,'Bindings unavailable')
    c=_own(db,a,id)
    return {'binding':binding_view(c.state),'definitions':cfg()['bindings'],'training':a.training}
@router.post('/characters/{id}/binding')
def bind(id:str,b:BindRequest,db=Depends(get_db),a:Account=Depends(account)):
    if not enabled():raise HTTPException(404,'Bindings unavailable')
    with gear_lock:
        db.refresh(a);c=_own(db,a,id);s=copy.deepcopy(c.state)
        try:cost=change_binding(s,b.id)
        except ValueError as ex:raise HTTPException(409,str(ex))
        if not is_progression(a) and a.settings.get('sandbox_free'):cost=0
        if cost>a.training:raise HTTPException(409,'Not enough training points')
        a.training-=cost;c.state=s;p=progress(a)
        if b.id:_unique(p,'known_bindings',b.id)
        save(a,p);db.commit()
        from .roster import display
        return {'character':display(c),'training':a.training,'cost':cost}
@router.get('/regional-progress')
def regional(db=Depends(get_db),a:Account=Depends(account)):
    if not enabled():raise HTTPException(404,'Regional system unavailable')
    p=progress(a);gear=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='gear')))
    known=set(p['known_relics'])|{curse_id(r.data) for r in gear if curse_for(r.data)}
    chars=db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False))
    factions=set(p['known_factions'])|{discovered_group(c.state) for c in chars}
    from .bosses import progress as boss_progress
    _,completed=boss_progress(db,a.id)
    bosses=set(p['known_bosses'])|{x.split(':')[0] for x in completed}
    return {'progress':p,'definitions':catalog(),'known_relics':sorted(x for x in known if x),'market_discount':market_discount(a),
            'affiliations':affiliations(),'known_factions':sorted(x for x in factions if x),
            'bosses':boss_catalog(),'known_bosses':sorted(bosses)}
class EventRequest(BaseModel):id:str|None=None
@router.post('/regional-progress/event')
def select_event(b:EventRequest,db=Depends(get_db),a:Account=Depends(account)):
    if not enabled():raise HTTPException(404,'Regional system unavailable')
    with gear_lock:
        db.refresh(a);p=progress(a)
        if b.id is None:p['active']=None
        else:
            e=_index('events').get(b.id)
            if not e or b.id in p['completed'] or p['standing'].get(e['axis'],0)<e['required']:raise HTTPException(409,'Event unavailable, completed or standing too low')
            if p['active'] and p['active']['id']==b.id:return {'progress':p}
            p['active']={'id':b.id,'wins':0}
        save(a,p);db.commit();return {'progress':p}
