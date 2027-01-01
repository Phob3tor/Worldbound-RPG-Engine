"""Optional origin, education, fictional explorer motives and settled journal facts.

Primary species and secondary societies remain independent. Actual human
cultures never imply supernatural identity, appearance, morals or RPG ratings.
"""
from __future__ import annotations
import copy,random,hashlib
from .compatibility import _peek
from .groupings import group_fields
VERSION=1
DIMENSIONS={'origin':'origin_dimension','society':'society_dimension','nationality':'nationality_dimension','cultural_background':'culture_dimension','profession':'profession_dimension','education':'education_dimension'}
FACTS={'expedition_motivation':'motivations','conviction':'convictions','fear':'fears','hope':'hopes','mystery':'mysteries'}
EVENTS={'expedition_completed','expedition_discovery','expedition_hazard','research_milestone','restoration_milestone','region_discovered'}

def config(data=None):
    raw=data.get('expedition_identity',{}) if data is not None else _peek('expedition_identity',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}

def validate_config(data):
    raw=data.get('expedition_identity',{})
    if not raw:return
    from .module_registry import require
    fields={'enabled','story_enabled','story_label','story_context',*DIMENSIONS.values(),*FACTS.values()}
    require(isinstance(raw,dict) and type(raw.get('enabled')) is bool and set(raw)<=fields,'Invalid expedition identity')
    if not raw['enabled']:return
    dims={g['id']:g for g in data.get('groupings',[])};chosen=[raw.get(k) for k in DIMENSIONS.values()]
    require(all(isinstance(x,str) and x in dims for x in chosen) and len(set(chosen))==6,'Invalid expedition identity dimensions')
    require(not data.get('anatomy',{}).get('origin_from_habitat') and not data.get('personal_background',{}).get('enabled') and not data.get('dream_identity',{}).get('origin_dimension') and not data.get('intellectual_identity',{}).get('enabled'),'Conflicting canonical origin rules')
    names=data['names'];pools=names.get('pools',{})
    require(names.get('pool_policy')=='strict','Expedition identity requires strict names')
    # The origin/nationality/cultural axes never change appearance or
    # combat values. Species and society remain distinct authored axes.
    neutral=[raw[k] for k in ('origin_dimension','nationality_dimension','culture_dimension','profession_dimension','education_dimension')]
    for axis in neutral:
        for m in dims[axis]['members']:
            require(not any(m.get(k) for k in ('attribute_bonus','growth_bonus','resistances','passives','classes','appearance','visual')),'Expedition cultural background must be stat and appearance neutral')
    for rule in data.get('compatibility',{}).get('rules',[]):
        require(not any('group:'+key in rule.get('when',{}) for key in neutral),'Expedition cultural background must not gate gameplay access')
    cultural=[raw[k] for k in ('origin_dimension','nationality_dimension','culture_dimension')]
    for trait in data.get('individualization',{}).get('traits',[]):
        require(not any(key in trait.get('groups',{}) for key in cultural),'Expedition cultural background must not gate traits')
    origin=dims[raw['origin_dimension']]['members']
    require({x['id'] for x in origin}<={x['value'] for x in data.get('appearance',{}).get('origin',[])},'Expedition origin missing from appearance pool')
    human=[x for x in origin if x.get('name_pool')]
    require(human and len({x['name_pool'] for x in human})==len(human) and all(x['name_pool'] in pools for x in human),'Missing strict cultural name pool')
    for field in FACTS.values():
        v=raw.get(field);require(isinstance(v,list) and 2<=len(v)<=300 and len(set(v))==len(v) and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in v),'Invalid fictional expedition facts')
    require(type(raw.get('story_enabled',False)) is bool,'Invalid expedition report setting')
    if raw.get('story_enabled'):
        require(data.get('chronicle',{}).get('enabled'),'Travel report requires chronicle')
        require(all(isinstance(raw.get(k),str) and 1<=len(raw[k])<=1200 for k in ('story_label','story_context')),'Invalid travel report template')

def canonical_origin(state,cfg=None):
    cfg=config() if cfg is None else cfg
    return state.get('groups',{}).get(cfg.get('origin_dimension')) if cfg else None

def _facts(state,cfg):
    return {k:random.Random(str(state.get('seed',0))+':expedition-identity:v1:'+k).choice(cfg[v]) for k,v in FACTS.items()}

def assign(state):
    cfg=config()
    if not cfg or 'expedition_identity' in state:return False
    origin=canonical_origin(state,cfg)
    if origin is not None:state['origin']=origin
    state['expedition_identity']={'version':VERSION,**_facts(state,cfg)}
    return True

def validate_state(state):
    cfg=config();d=state.get('expedition_identity')
    if d is None:
        if cfg:raise ValueError('Missing expedition identity')
        return
    if not cfg or not isinstance(d,dict) or set(d)!={'version',*FACTS} or type(d.get('version')) is not int or d['version']!=VERSION or {k:d[k] for k in FACTS}!=_facts(state,cfg):raise ValueError('Invalid expedition identity')
    if any(not state.get('groups',{}).get(cfg[k]) for k in DIMENSIONS.values()):raise ValueError('Incomplete expedition groups')
    from .groupings import definitions
    dimension=next(g for g in definitions(readonly=True) if g['id']==cfg['origin_dimension'])
    group=next((x for x in dimension['members'] if x['id']==canonical_origin(state,cfg)),None)
    if not group or group['id']!=state.get('origin'):raise ValueError('Inconsistent expedition origin')
    profile=_peek('species',{}).get(state.get('faction_id'),{})
    subtype=next((x for x in profile.get('subtypes',[]) if x['id']==state.get('subtype')), {})
    expected=group.get('name_pool') or subtype.get('name_pool') or profile.get('name_pool')
    if not expected or state.get('name_pool')!=expected:raise ValueError('Inconsistent cultural or species name pool')
    if '_expedition_relationship_context' in state or '_expedition_discovery_context' in state:raise ValueError('Transient expedition context is not portable')

def view(state,detail=True):
    cfg=config()
    if not cfg:return None
    d=state.get('expedition_identity',{});g=group_fields(state);labels=g['group_labels']
    out={k:labels.get(cfg[v]) for k,v in DIMENSIONS.items()};out['species']=labels.get('faction')
    if detail:out.update({k:d.get(k) for k in FACTS},story_enabled=bool(cfg.get('story_enabled')),story_label=cfg.get('story_label'))
    return out

def local_facts(state):
    return {k:v for k,v in (view(state) or {}).items() if isinstance(v,str)}

def biography_snapshot(target):
    if not config() or target.enemy or target.deleted:return []
    from .chronicle import events_for
    return [{'kind':e['event'],'summary':e['summary']} for e in events_for(target) if e['event'] in EVENTS][-20:]

def bio_facts(state):
    d=view(state)
    if not d:return {}
    if state.get('_expedition_relationship_context'):d['existing_relationships']=state['_expedition_relationship_context']
    if state.get('_expedition_discovery_context'):d['recorded_discoveries']=state['_expedition_discovery_context']
    return {'expedition_dossier':{**d,'motivation':d.get('expedition_motivation'),'fiction_rule':config().get('story_context','Original fictional explorer.')+' Preserve assigned name, age, origin, nationality or affiliation, independent cultural background, class, species, society, profession, education and authored motives. The possible mystery is explicitly imagined, not an actual discovered artifact. Never convert ordinary human cultures into fictional creatures, invent relationships or prior discoveries, claim real historical discoveries, or alter RPG mechanics. Refer to actual recorded discoveries only if supplied.'}}

def visual_hint(state):
    if not config():return ''
    v=view(state,False)
    hints=_peek('generation',{}).get('society_visuals',{})
    motif=hints.get(state.get('groups',{}).get(config()['society_dimension']),'')
    profile=_peek('species',{}).get(state.get('faction_id'),{})
    nonhuman=state.get('species')!='humans'
    context='Fictional nonhuman identity; follow exact authored anatomy and material; no real culture, costume or ethnicity used to depict a creature' if nonhuman else 'Original adult fictional explorer; geographical origin and cultural background do not determine phenotype'
    return '; '.join(x for x in (motif,context,'Optional period professional prop: '+str(v.get('profession')) if not nonhuman and v.get('profession') else '') if x)

def catalog():return {'enabled':bool(config()),'story_enabled':bool(config().get('story_enabled'))}

def _event_key(event_id):
    return 'explore:'+hashlib.sha256(str(event_id).encode()).hexdigest()[:40]

def record_discovery(db,a,event_id,participants,kind,label,region=''):
    """Only trusted, completed discovery/research work may invoke this; no model.
    Persist existing chronicle events in caller's transaction, do not commit.
    """
    if not config():return []
    if kind not in EVENTS or not isinstance(label,str) or not label.strip():raise ValueError('Invalid expedition milestone')
    from sqlalchemy import select
    from .db import Character
    from .chronicle import record,_event_id
    ids=list(dict.fromkeys(x for x in participants if isinstance(x,str)))[:12]
    if not ids:return []
    key=_event_key(event_id);written=[]
    for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids),Character.enemy==False,Character.deleted==False)):
        st=copy.deepcopy(c.state)
        if any(isinstance(h,dict) and h.get('id')==_event_id(st,kind,key) for h in st.get('history',[])):continue
        row=record(st,kind,key=key,details={'label':label[:200],'region':str(region)[:100]})
        if row:c.state=st;written.append(c.id)
    return written

def record_journey(db,a,journey_id,members,region,success,discoveries=(),hazards=(),research=()):
    """Atomic final settlement hook: actual team, no story, no reward/grind.
    Caller must invoke once and persist settlement in the same transaction.
    """
    if not config() or not success:return []
    from .relationships import record_battle
    ids=list(dict.fromkeys(x for x in members if isinstance(x,str)))[:12]
    key=_event_key(journey_id)
    changed=record_discovery(db,a,journey_id,ids,'expedition_completed','Expedition completed',region)
    # Keep one observed event category per settled label; no claims about real
    # material finds and no LLM facts are accepted.
    for field,kind,values in (('discovery','expedition_discovery',discoveries),('hazard','expedition_hazard',hazards),('research','research_milestone',research)):
        for i,label in enumerate(list(dict.fromkeys(v for v in values if isinstance(v,str) and v.strip()))[:10]):
            record_discovery(db,a,f'{journey_id}:{field}:{i}',ids,kind,label,region)
    if changed:
        return record_battle(db,a,{'status':'complete','mode':'expedition_journey','winner':'A','original_a':[{'id':i} for i in changed],'background':str(region),'round':0},key)
    return []
