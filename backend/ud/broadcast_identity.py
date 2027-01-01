"""Optional deterministic screen identity for original fictional broadcasts.

Only opt-in modules receive these facts. Production history, mechanics, names,
and program identity are authoritative game data, independent of LLM prose.
"""
from __future__ import annotations
import copy,random
from .compatibility import _peek
VERSION=1
FACT_LISTS=('memories','motivations','relationships','awareness','visual_stages','familiarity')
BIO_FIELDS=('program_title','genre','production_year','former_network','broadcast_motivation','visual_stage')
def config(data=None):
    raw=data.get('broadcast_identity',{}) if data is not None else _peek('broadcast_identity',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}

def validate_config(data):
    raw=data.get('broadcast_identity',{})
    if not raw:return
    from .module_registry import require
    allowed={'enabled','year_start','year_end','network_dimension','programs','human_forms','older_classes','younger_classes',*FACT_LISTS}
    require(isinstance(raw,dict) and set(raw)<=allowed and type(raw.get('enabled')) is bool,'Invalid broadcast identity')
    if not raw['enabled']:return
    first,last=raw.get('year_start'),raw.get('year_end')
    require(type(first) is int and type(last) is int and 1900<=first<=last<=2100 and last-first<=30,'Invalid fictional broadcast years')
    dims={x['id']:x for x in data.get('groupings',[])}
    dim=raw.get('network_dimension')
    require(dim in dims,'Missing broadcast network dimension')
    networks={x['id'] for x in dims[dim]['members']}
    programs=raw.get('programs')
    require(isinstance(programs,dict) and set(programs)==networks,'Program title catalogue must cover each network')
    def string_list(rows):
        return isinstance(rows,list) and 2<=len(rows)<=300 and len(set(rows))==len(rows) and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in rows)
    for row in programs.values():
        require(isinstance(row,dict) and set(row)=={'genre','prefixes','suffixes'} and isinstance(row['genre'],str) and 1<=len(row['genre'])<=100,'Invalid original program genre')
        for k in ('prefixes','suffixes'):
            require(string_list(row[k]) and max(map(len,row[k]))<=100,'Invalid title fragments')
    for k in FACT_LISTS:require(string_list(raw.get(k)), 'Invalid broadcast lore pool: '+k)
    require(set(raw.get('human_forms',[]))<=set(data.get('species',{})) and bool(raw.get('human_forms')),'Unknown visible-age form')
    cls={x['id'] for x in data['classes']}
    require(set(raw.get('older_classes',[]))<=cls and set(raw.get('younger_classes',[]))<=cls and not set(raw.get('older_classes',[]))&set(raw.get('younger_classes',[])),'Invalid broadcast demographic profiles')

def _rng(state,domain):return random.Random(str(state.get('seed',0))+':broadcast-identity:v1:'+domain)
def _weighted_age(state,cfg):
    if state['species'] not in cfg['human_forms']:return state['age']
    r=_rng(state,'visible-age');agebands=[(18,24),(25,40),(41,55),(56,73)]
    weights=[8,70,17,5]
    if state['archetype'] in cfg['older_classes']:weights=[3,52,32,13]
    elif state['archetype'] in cfg['younger_classes']:weights=[18,74,7,1]
    lo,hi=r.choices(agebands,weights)[0];return r.randint(lo,hi)

def _facts(state,cfg,role):
    from .groupings import group_fields
    groups=group_fields(state);network=groups['groups'][cfg['network_dimension']]
    program=cfg['programs'][network]
    r=_rng(state,'program')
    start=r.randint(cfg['year_start'],cfg['year_end'])
    end=min(cfg['year_end'],start+r.randint(0,5))
    # Title choice is local, original authored fragments; always catalog-bound.
    title=r.choice(program['prefixes'])+' — '+r.choice(program['suffixes'])
    human=state.get('species') in cfg['human_forms']
    depicted=max(18,min(100,state['age']+_rng(state,'depicted-age').randint(-5,5))) if human else None
    return {'version':VERSION,'program_title':title,'genre':program['genre'],'production_year':start,'airing_end':end,
            'former_network':groups['group_labels'][cfg['network_dimension']], 'original_role':role,
            'visible_age':state['age'] if human else None,'depicted_age':depicted,
            'existence_years':max(0,cfg['year_end']-start),
            'visual_stage':_rng(state,'visual-stage').choice(cfg['visual_stages']),
            'familiarity':_rng(state,'familiarity').choice(cfg['familiarity']),
            'memory':_rng(state,'memory').choice(cfg['memories']),
            'broadcast_motivation':_rng(state,'motivation').choice(cfg['motivations']),
            'relationship_to_program':_rng(state,'relationship').choice(cfg['relationships']),
            'awareness':_rng(state,'awareness').choice(cfg['awareness'])}

def assign(state,overrides=None):
    cfg=config()
    if not cfg or 'broadcast_identity' in state:return False
    if not (overrides or {}).get('age') and state.get('species') in cfg['human_forms']:
        state['age']=_weighted_age(state,cfg)
        state['actual_age']=state['age'] # core biological invariant for legacy state
    state['broadcast_identity']=_facts(state,cfg,state['archetype'])
    return True

def refresh_age(state):
    """Update visible-age presentation after an explicit cosmetic edit."""
    cfg=config();d=state.get('broadcast_identity')
    if not cfg or not d:return
    expected=_facts(state,cfg,d['original_role'])
    for k in ('visible_age','depicted_age'):d[k]=expected[k]

def validate_state(state):
    cfg=config();d=state.get('broadcast_identity')
    if not cfg:
        if d is not None:raise ValueError('Broadcast dossier belongs to another world')
        return
    classes={x['id'] for x in _peek('classes',[])}
    if not isinstance(d,dict) or d.get('original_role') not in classes or d!=_facts(state,cfg,d['original_role']):
        raise ValueError('Invalid original broadcast facts')

def view(state,detail=True):
    cfg=config()
    if not cfg or not state.get('broadcast_identity'):return None
    d=copy.deepcopy(state['broadcast_identity'])
    from .content import classes
    d['original_role']=classes().get(d['original_role'],{}).get('name',d['original_role'])
    if detail:return d
    return {k:d[k] for k in ('program_title','genre','production_year','former_network','visible_age','visual_stage')}

def catalog():return {'enabled':bool(config())}
def local_facts(state):return {k:str(v) for k,v in (view(state) or {}).items() if v is not None}
def bio_facts(state):
    d=view(state)
    if not d:return {}
    return {'broadcast_dossier':{**d,'fiction_rule':'Preserve the exact assigned original program title, original role, year, broadcast period, former fictional network, and listed presentation facts. The character is entirely fictional: never identify them as an actual actor, program, real commercial, existing brand or character. The program dossier is authoritative. The LLM only provides personality and prose, never modifies game values. Do not invent television credits or substitute a different program title.'}}

def record_production(db,a,production_id,members,title,rating,genre):
    """Record successful, settled production in the caller's transaction only.
    Ownership is checked and duplicate event IDs are ignored by known systems.
    """
    if not config():return []
    from sqlalchemy import select
    from .db import Character
    from .chronicle import record,_event_id
    from .relationships import record_battle
    ids=list(dict.fromkeys(x for x in members if isinstance(x,str)))[:12]
    if not ids:return []
    key='broadcast:'+str(production_id)[:100];changed=[]
    valid=list(db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids),Character.enemy==False,Character.deleted==False)))
    for c in valid:
        st=copy.deepcopy(c.state)
        if any(isinstance(h,dict) and h.get('id')==_event_id(st,'broadcast_production',key) for h in st.get('history',[])):continue
        row=record(st,'broadcast_production',key=key,details={'label':str(title)[:180],'rating':max(0,min(100,int(rating))),'region':str(genre)[:80]})
        if len(valid)>1:record(st,'broadcast_shared_airing',key=key,details={'label':str(title)[:180],'members':len(valid)})
        if row:c.state=st;changed.append(c.id)
    if changed:
        record_battle(db,a,{'mode':'broadcast_production','status':'complete','winner':'A','original_a':[{'id':c.id} for c in valid],'background':str(genre)[:80],'round':0},key)
    return changed
