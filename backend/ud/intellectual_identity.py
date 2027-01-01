"""Optional module-authored fictional intellectual identity, with no RPG bonuses.

Groups supply the immutable educational context; deterministic convictions
are fictional personal statements, never quotes or verified historic doctrine.
Mentoring/publications belong to account-owned academy records, not this state.
"""
from __future__ import annotations
import random
from .compatibility import _peek
from .groupings import group_fields
VERSION=1
DIMENSION_KEYS=('origin_dimension','occupation_dimension','interest_dimension','method_dimension','specialization_dimension','academy_dimension')
LABEL_KEYS=('origin','professional_background','interest','discussion_method','specialization','academy_affiliation')

def config(data=None):
    raw=data.get('intellectual_identity',{}) if data is not None else _peek('intellectual_identity',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}

def validate_config(data):
    raw=data.get('intellectual_identity',{})
    if not raw:return
    from .module_registry import require
    require(isinstance(raw,dict) and type(raw.get('enabled')) is bool and set(raw)<={'enabled','convictions',*DIMENSION_KEYS},'Invalid intellectual identity')
    if not raw['enabled']:return
    require(not data.get('species') and not data.get('anatomy',{}).get('origin_from_habitat') and not data.get('dream_identity',{}).get('origin_dimension'),'Intellectual profile requires independent human identity axes')
    dims={g['id']:g for g in data.get('groupings',[])}
    chosen=[raw.get(k) for k in DIMENSION_KEYS]
    require(all(isinstance(x,str) and x in dims for x in chosen) and len(set(chosen))==6,'Invalid intellectual grouping dimensions')
    for axis in chosen:
        # Professional context, school-independent interests, geography and
        # narrative preferences must not determine intellectual stats or access.
        for m in dims[axis]['members']:
            require(not any(m.get(k) for k in ('attribute_bonus','growth_bonus','resistances','passives','classes','species')),'Intellectual profile dimensions must be mechanically neutral')
    origins=dims[raw['origin_dimension']]['members']
    require({m['id'] for m in origins}<={x['value'] for x in data.get('appearance',{}).get('origin',[])},'Origin region absent from appearance catalog')
    names=data['names'];pools=names.get('pools',{})
    require(names.get('pool_policy')=='strict' and all(m.get('name_pool') in pools for m in origins),'Intellectual origins need strict local name pools')
    require(len({m['name_pool'] for m in origins})==len(origins),'Intellectual origins need distinct local name pools')
    # No class/ability/equipment gating by the narrative fields. School
    # compatibility continues to be legal as the independent primary faction.
    for rule in data.get('compatibility',{}).get('rules',[]):
        require(not any(k in ('group:'+x for x in chosen) for k in rule.get('when',{})),'Intellectual profile cannot gate access')
    c=raw.get('convictions')
    require(isinstance(c,list) and 2<=len(c)<=200 and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in c) and len(set(c))==len(c),'Invalid fictional convictions')

def canonical_origin(state,cfg=None):
    cfg=config() if cfg is None else cfg
    return state.get('groups',{}).get(cfg.get('origin_dimension')) if cfg else None

def _convictions(state,cfg):
    return random.Random(str(state.get('seed',0))+':intellectual:v1').sample(cfg['convictions'],2)

def assign(state):
    cfg=config()
    if not cfg or 'intellectual_dossier' in state:return False
    origin=canonical_origin(state,cfg)
    if origin is not None:state['origin']=origin
    state['intellectual_dossier']={'version':VERSION,'convictions':_convictions(state,cfg)}
    return True

def validate_state(state):
    cfg=config();d=state.get('intellectual_dossier')
    if '_intellectual_academy_context' in state:raise ValueError('Academy context is not portable character state')
    if d is None:
        if cfg:raise ValueError('Missing intellectual profile')
        return
    if not cfg or not isinstance(d,dict) or set(d)!={'version','convictions'} or type(d.get('version')) is not int or d['version']!=VERSION or d.get('convictions')!=_convictions(state,cfg):raise ValueError('Invalid intellectual profile')
    from .groupings import definitions
    grp=state.get('groups',{})
    if any(not grp.get(cfg[k]) for k in DIMENSION_KEYS):raise ValueError('Incomplete intellectual grouping')
    canonical=canonical_origin(state,cfg)
    if canonical!=state.get('origin'):raise ValueError('Origin differs from intellectual profile')
    dim=next(d for d in definitions(readonly=True) if d['id']==cfg['origin_dimension'])
    expected=next((m.get('name_pool') for m in dim['members'] if m['id']==canonical),None)
    if expected!=state.get('name_pool'):raise ValueError('Cultural name pool differs from origin')

def view(state,detail=True):
    cfg=config()
    if not cfg:return None
    d=state.get('intellectual_dossier',{})
    labels=group_fields(state)['group_labels']
    result={'school':labels.get('faction'),**{label:labels.get(cfg[key]) for label,key in zip(LABEL_KEYS,DIMENSION_KEYS)}}
    if detail:result['convictions']=list(d.get('convictions',[]))
    return result

def local_facts(state):
    data=view(state)
    if not data:return {}
    return {**data,'conviction':data['convictions'][0] if data['convictions'] else '', 'second_conviction':data['convictions'][1] if data['convictions'] else ''}

def academy_snapshot(db,account,target):
    # This snapshot is attached ONLY to an owner-checked regeneration job,
    # never the roster state. Personal writing, notes, IDs and mechanics are
    # excluded; generated fiction can refer only to actual in-game records.
    if not config() or target.owner!=account.id or target.enemy or target.archived or target.deleted:return {}
    from .scholarly_academy import enabled,public_view
    if not enabled():return {}
    d=public_view(db,account,target.id)
    data={'mentors':[x['name'][:160] for x in d['mentors'][:10]],'students':[x['name'][:160] for x in d['students'][:10]],'publications':[x['title'][:200] for x in d['publications'][:20]],'current_assignment':d.get('assigned_room')}
    from sqlalchemy import select
    from .db import Entry,Character
    from .relationships import KIND,relationship_context,relationship_label
    related=[]
    q=select(Entry).where(Entry.owner==account.id,Entry.kind==KIND,Entry.name.contains(target.id)).limit(50)
    for row in db.scalars(q):
        members=row.data.get('members',[])
        if target.id not in members or len(members)!=2:continue
        other=next((x for x in members if x!=target.id),None);c=db.get(Character,other) if other else None
        if not c or c.owner!=account.id or c.enemy or c.deleted or c.archived:continue
        related.append({'name':c.name[:160],'relationship':relationship_label(row.data),'context':relationship_context(row.data)})
        if len(related)>=10:break
    data['relationships']=related
    return data

def bio_facts(state):
    data=view(state)
    if not data:return {}
    if state.get('_intellectual_academy_context'):data['existing_academic_records']=state['_intellectual_academy_context']
    return {'intellectual_dossier':{**data,'fiction_rule':'This is an original adult fictional scholar in an inclusive, fictionalized Ancient Greece where schools from different centuries coexist. Preserve assigned personal name, origin, school, occupation, interests and convictions. Never claim these beliefs are verified historical doctrine or invent quotations from real historical philosophers. No physical violence, gender or origin-based stereotypes, or claims of innate intellectual worth. Describe a distinctive formative inquiry or debate anecdote and a personal philosophical motivation. Refer only to existing academic records for publications, mentors, students and relationships; do not invent any. Do not invent game mechanics, statistics, ranks or actual historical facts.'}}

def visual_hint(state):
    if not config():return ''
    from .faction_rules import faction_for
    hints=_peek('generation',{}).get('school_visuals',{})
    motif=hints.get(faction_for(state),'')
    profession=view(state,False).get('professional_background')
    return '; '.join(x for x in (motif,f'Optional period-appropriate study prop suggesting the profession: {profession}' if profession else '', 'Original adult fictional scholar; school and geographical background do not imply physical or intellectual stereotypes') if x)

def catalog():return {'enabled':bool(config())}
