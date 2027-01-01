"""Optional, immutable fictional backstage dossiers and settled shared history."""
from __future__ import annotations
import copy,random
from .compatibility import _peek
VERSION=1
FACT_LISTS=('professions','material_professions','performance_styles','techniques','secrets','audience_relationships','fears','motivations','prop_connections','material_conditions','stage_prefixes','stage_suffixes')
BIO_FIELDS=('original_profession','former_troupe','stage_identity','performance_style','stage_technique','secret','audience_relationship','fear','supernatural_origin','prop_connection','personal_motivation','material_condition')
def config(data=None):
    raw=data.get('carnival_identity',{}) if data is not None else _peek('carnival_identity',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}

def validate_config(data):
    raw=data.get('carnival_identity',{})
    if not raw:return
    from .module_registry import require
    allowed={'enabled','year','troupe_dimension','origin_dimension','human_forms','long_lived','older_classes','younger_classes','species_origins',*FACT_LISTS}
    require(isinstance(raw,dict) and set(raw)<=allowed and type(raw.get('enabled')) is bool,'Invalid carnival identity')
    if not raw['enabled']:return
    require(type(raw.get('year')) is int and 1700<=raw['year']<=1950,'Invalid fictional theatre period')
    dims={x['id']:x for x in data.get('groupings',[])}
    td,od=raw.get('troupe_dimension'),raw.get('origin_dimension')
    require(td in dims and od in dims and td!=od,'Missing independent troupe and origin dimensions')
    species=set(data.get('species',{}));cls={x['id'] for x in data['classes']}
    require(isinstance(raw.get('human_forms'),list) and set(raw['human_forms'])<=species and bool(raw['human_forms']),'Unknown carnival visible-age form')
    require(isinstance(raw.get('long_lived'),list) and set(raw['long_lived'])<=set(raw['human_forms']),'Invalid carnival longevity forms')
    require(set(raw.get('older_classes',[]))<=cls and set(raw.get('younger_classes',[]))<=cls and not set(raw.get('older_classes',[]))&set(raw.get('younger_classes',[])),'Invalid carnival demographic profiles')
    require(isinstance(raw.get('species_origins'),dict) and set(raw['species_origins'])==species and all(isinstance(s,str) and 1<=len(s)<=800 for s in raw['species_origins'].values()),'Invalid fictional origin definitions')
    for k in FACT_LISTS:
        rows=raw.get(k);require(isinstance(rows,list) and 2<=len(rows)<=300 and len(set(rows))==len(rows) and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in rows),'Invalid carnival lore pool: '+k)
    require(data.get('names',{}).get('pool_policy')=='strict','Carnival name pools must be authoritative')

def _rng(state,domain):return random.Random(str(state.get('seed',0))+':carnival-identity:v1:'+domain)
def _weighted_age(state,cfg):
    if state['species'] not in cfg['human_forms']:return state['age']
    r=_rng(state,'visible-age');agebands=[(18,24),(25,40),(41,55),(56,73)]
    weights=[8,70,17,5]
    if state['archetype'] in cfg['older_classes']:weights=[3,52,32,13]
    elif state['archetype'] in cfg['younger_classes']:weights=[18,74,7,1]
    lo,hi=r.choices(agebands,weights)[0];return r.randint(lo,hi)

def _facts(state,cfg,role):
    from .groupings import group_fields,member_eligible
    groups=group_fields(state);troupe=groups['groups'][cfg['troupe_dimension']]
    dim=next(x for x in _peek('groupings',[]) if x['id']==cfg['troupe_dimension'])
    others=[m['name'] for m in dim['members'] if m['id']!=troupe and member_eligible(m,role,state.get('faction_id'),state.get('species'))]
    former=_rng(state,'former-troupe').choice(['Independent troupe',groups['group_labels'][cfg['troupe_dimension']],*others])
    human=state.get('species') in cfg['human_forms']
    prof='professions' if human else 'material_professions'
    # Actual source fields do not change with persona or current costume.
    stage=_rng(state,'stage-name')
    created=cfg['year']-_rng(state,'manufacture-year').randint(1,180) if not human else None
    d={'version':VERSION,'original_role':role,'original_profession':_rng(state,'profession').choice(cfg[prof]),'former_troupe':former,
       'stage_identity':'The '+stage.choice(cfg['stage_prefixes'])+' '+stage.choice(cfg['stage_suffixes']),'home_origin':groups['group_labels'][cfg['origin_dimension']],
       'performance_style':_rng(state,'performance').choice(cfg['performance_styles']),'stage_technique':_rng(state,'technique').choice(cfg['techniques']),
       'secret':_rng(state,'secret').choice(cfg['secrets']),'audience_relationship':_rng(state,'audience').choice(cfg['audience_relationships']),
       'fear':_rng(state,'fear').choice(cfg['fears']),'supernatural_origin':cfg['species_origins'][state['species']],
       'prop_connection':_rng(state,'prop').choice(cfg['prop_connections']),'personal_motivation':_rng(state,'motivation').choice(cfg['motivations']),
       'visible_age':state['age'] if human else None,'actual_age':state['actual_age'] if human else None,
       'fabrication_year':created,'material_condition':_rng(state,'material').choice(cfg['material_conditions']) if not human else None}
    return d

def assign(state,overrides=None):
    cfg=config()
    if not cfg or 'carnival_identity' in state:return False
    human=state.get('species') in cfg['human_forms']
    from .age_distribution import config as age_config
    if human and not age_config():
        if not (overrides or {}).get('age'):state['age']=_weighted_age(state,cfg)
        if state['species'] in cfg['long_lived']:
            r=_rng(state,'actual-age')
            # Visible age remains the engine's adult cosmetic age. Actual
            # chronology is independently bounded and never used by image prompts.
            upper=500 if state['species']=='vampires' else 350
            state['actual_age']=max(state['age'],r.randint(70,upper))
        else:state['actual_age']=state['age']
    state['carnival_identity']=_facts(state,cfg,state['archetype'])
    return True

def refresh_age(state):
    cfg=config();d=state.get('carnival_identity')
    if cfg and d:
        e=_facts(state,cfg,d['original_role'])
        for k in ('visible_age','actual_age'):d[k]=e[k]

def validate_state(state):
    cfg=config();d=state.get('carnival_identity')
    if not cfg:
        if d is not None:raise ValueError('Carnival dossier belongs to another world')
        return
    classes={x['id'] for x in _peek('classes',[])}
    if not isinstance(d,dict) or d.get('original_role') not in classes or d!=_facts(state,cfg,d['original_role']):
        raise ValueError('Invalid original carnival facts')
    from .groupings import group_fields
    g=group_fields(state);origin=g['groups'][cfg['origin_dimension']]
    dims=next(x for x in _peek('groupings',[]) if x['id']==cfg['origin_dimension'])
    member=next(x for x in dims['members'] if x['id']==origin)
    expected=member.get('name_pool',state.get('species'))
    if state.get('origin')!=origin or state.get('name_pool')!=expected:raise ValueError('Invalid carnival cultural origin')

def view(state,detail=True):
    cfg=config()
    if not cfg or not state.get('carnival_identity'):return None
    d=copy.deepcopy(state['carnival_identity'])
    from .content import classes
    d['original_role']=classes().get(d['original_role'],{}).get('name',d['original_role'])
    if detail:return d
    return {k:d[k] for k in ('stage_identity','former_troupe','performance_style','home_origin','visible_age','actual_age','fabrication_year','material_condition')}

def catalog():return {'enabled':bool(config())}
def local_facts(state):return {k:str(v) for k,v in (view(state) or {}).items() if v is not None}
def bio_facts(state):
    d=view(state)
    if not d:return {}
    return {'carnival_dossier':{**d,'fiction_rule':'Preserve the exact assigned identity, species, age distinctions, former troupe, cultural name convention and individual backstage facts. Every person, troupe, enchantment, performance and prop is fictional. Ordinary humans need not be cursed. Include joyful and ordinary characters as well as mysterious figures. Do not equate any real culture with supernatural identity, write real performer identities, change game stats, imply that a merely remembered prop is actually owned, or invent undocumented feats.'}}

def _record(db,a,event,mode,id_,members,title,rating=0,genre=''):
    """Only call after actual successful settled stage, tour or discovery."""
    if not config():return []
    from sqlalchemy import select
    from .db import Character
    from .chronicle import record,_event_id
    from .relationships import record_battle
    ids=list(dict.fromkeys(x for x in members if isinstance(x,str)))[:12]
    if not ids:return []
    key='carnival:'+event+':'+str(id_)[:100];changed=[]
    valid=list(db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids),Character.enemy==False,Character.deleted==False)))
    for c in valid:
        st=copy.deepcopy(c.state)
        if any(isinstance(h,dict) and h.get('id')==_event_id(st,event,key) for h in st.get('history',[])):continue
        row=record(st,event,key=key,details={'label':str(title)[:180],'rating':max(0,min(100,int(rating))),'region':str(genre)[:80]})
        if mode=='carnival_performance' and len(valid)>1:record(st,'carnival_shared_stage',key=key,details={'label':str(title)[:180],'members':len(valid)})
        if row:c.state=st;changed.append(c.id)
    if changed and mode:
        record_battle(db,a,{'mode':mode,'status':'complete','winner':'A','original_a':[{'id':c.id} for c in valid],'background':str(genre)[:80],'round':0},key)
    return changed

def record_performance(db,a,performance_id,members,title,rating,genre):
    return _record(db,a,'carnival_performance','carnival_performance',performance_id,members,title,rating,genre)
def record_tour(db,a,tour_id,members,title,rating,genre):
    return _record(db,a,'carnival_tour','carnival_tour',tour_id,members,title,rating,genre)
def record_curiosity(db,a,artifact_id,members,title,region):
    return _record(db,a,'carnival_curiosity',None,artifact_id,members,title,0,region)
