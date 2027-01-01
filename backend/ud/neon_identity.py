"""Optional original cyberpunk identity, separated from installed body changes."""
from __future__ import annotations
import copy,random
from .compatibility import _peek
VERSION=1
FACT_LISTS=('professions','artificial_professions','social_backgrounds','technology_attitudes','modification_motives','convictions','ai_attitudes','goals','identity_views','conditions','development_stages')
BIO_FIELDS=('original_profession','former_affiliation','home_district','social_background','technology_attitude','modification_motivation','personal_conviction','ai_attitude','personal_goal','identity_perspective','visible_age','actual_age','manufacture_year','physical_condition','development_stage','original_body_form','current_body_form','existence_years')
def config(data=None):
    raw=data.get('neon_identity',{}) if data is not None else _peek('neon_identity',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}

def validate_config(data):
    raw=data.get('neon_identity',{})
    if not raw:return
    from .module_registry import require
    require(isinstance(raw,dict) and set(raw)<={'enabled','year','affiliation_dimension','origin_dimension','visible_forms','long_lived','older_classes','younger_classes','species_origins',*FACT_LISTS} and type(raw.get('enabled')) is bool,'Invalid Neon identity')
    if not raw['enabled']:return
    require(type(raw.get('year')) is int and 2050<=raw['year']<=3000,'Invalid fictional city period')
    dims={x['id']:x for x in data.get('groupings',[])};ad,od=raw.get('affiliation_dimension'),raw.get('origin_dimension');require(ad in dims and od in dims and ad!=od,'Missing independent Neon groupings')
    species=set(data.get('species',{}));cls={x['id'] for x in data['classes']}
    require(isinstance(raw.get('visible_forms'),list) and set(raw['visible_forms'])<=species and bool(raw['visible_forms']),'Unknown Neon visible-age form')
    require(isinstance(raw.get('long_lived'),list) and set(raw['long_lived'])<=set(raw['visible_forms']),'Unknown Neon age form')
    require(set(raw.get('older_classes',[]))<=cls and set(raw.get('younger_classes',[]))<=cls and not set(raw.get('older_classes',[]))&set(raw.get('younger_classes',[])),'Invalid Neon demographic classes')
    require(isinstance(raw.get('species_origins'),dict) and set(raw['species_origins'])==species,'Missing Neon body profiles')
    for key in FACT_LISTS:
        rows=raw.get(key);require(isinstance(rows,list) and 2<=len(rows)<=300 and len(set(rows))==len(rows) and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in rows),'Invalid Neon lore pool: '+key)
    require(data.get('names',{}).get('pool_policy')=='strict','Neon name pools must be authoritative')

def _rng(state,domain):return random.Random(str(state.get('seed',0))+':neon-identity:v1:'+domain)
def visually_aged(state,cfg):
    return state.get('species') in cfg['visible_forms'] and not (state.get('species') in ('transferred_minds','androids') and state.get('subtype','').endswith(('floating_vessel','faceted_vessel','crawler_android','orbital_android')))
def _weighted_age(state,cfg):
    r=_rng(state,'visible-age');bands=[(18,24),(25,40),(41,55),(56,73)];weights=[8,70,17,5]
    if state['archetype'] in cfg['older_classes']:weights=[3,55,30,12]
    elif state['archetype'] in cfg['younger_classes']:weights=[16,76,7,1]
    lo,hi=r.choices(bands,weights)[0];return r.randint(lo,hi)
def _facts(state,cfg,role):
    from .groupings import group_fields,member_eligible
    groups=group_fields(state);aff=groups['groups'][cfg['affiliation_dimension']];dim=next(x for x in _peek('groupings',[]) if x['id']==cfg['affiliation_dimension'])
    others=[m['name'] for m in dim['members'] if m['id']!=aff and member_eligible(m,role,state.get('faction_id'),state.get('species'))]
    visible=visually_aged(state,cfg);artificial=state['species'] in ('androids','synthetic_organisms','transferred_minds','digital_entities','holographic_beings','autonomous_machines')
    d={'version':VERSION,'orig_body_form':state['faction_id'],'orig_subtype':state['subtype'],'original_role':role,'former_affiliation':_rng(state,'former').choice(['Independent civilian',groups['group_labels'][cfg['affiliation_dimension']],*others]),'home_district':groups['group_labels'][cfg['origin_dimension']], 'original_profession':_rng(state,'profession').choice(cfg['artificial_professions' if artificial else 'professions']), 'visible_age':state['age'] if visible else None,'actual_age':state['actual_age'] if visible else None,'manufacture_year':cfg['year']-(state['actual_age'] if visible else _rng(state,'manufacture-year').randint(1,180)) if artificial else None,'physical_condition':_rng(state,'condition').choice(cfg['conditions']) if artificial else None,'development_stage':_rng(state,'development').choice(cfg['development_stages']) if artificial else None}
    if artificial:d['existence_years']=cfg['year']-d['manufacture_year']
    for dst,src in (('social_background','social_backgrounds'),('technology_attitude','technology_attitudes'),('modification_motivation','modification_motives'),('personal_conviction','convictions'),('ai_attitude','ai_attitudes'),('personal_goal','goals'),('identity_perspective','identity_views')):d[dst]=_rng(state,dst).choice(cfg[src])
    return d

def assign(state,overrides=None):
    cfg=config()
    if not cfg or 'neon_identity' in state:return False
    from .age_distribution import config as age_config
    if visually_aged(state,cfg) and not age_config():
        if not (overrides or {}).get('age'):state['age']=_weighted_age(state,cfg)
        state['actual_age']=max(state['age'],_rng(state,'actual-age').randint(45,180)) if state['species'] in cfg['long_lived'] else state['age']
    state['origin']=state['groups'][cfg['origin_dimension']]
    state['neon_identity']=_facts(state,cfg,state['archetype']);return True

def refresh_age(state):
    cfg=config();d=state.get('neon_identity')
    if cfg and d:
        e=_facts(state,cfg,d['original_role'])
        for k in ('visible_age','actual_age','manufacture_year','existence_years'):
            if k in e:d[k]=e[k]

def validate_state(state):
    cfg=config();d=state.get('neon_identity')
    if not cfg:
        if d is not None:raise ValueError('Neon dossier belongs to another world')
        return
    classes={x['id'] for x in _peek('classes',[])}
    if not isinstance(d,dict) or d.get('original_role') not in classes or d!=_facts(state,cfg,d['original_role']):raise ValueError('Invalid original Neon identity')
    if state.get('name_pool')!=state['species'] or state.get('origin')!=state.get('groups',{}).get(cfg['origin_dimension']):raise ValueError('Invalid Neon identity name pool')

def view(state,detail=True):
    if not config() or not state.get('neon_identity'):return None
    d=copy.deepcopy(state['neon_identity']);from .content import classes
    from .implants import current_body_form,visible_fragments
    forms=_peek('species',{});current=current_body_form(state) or d['orig_body_form'];d['current_body_form']=forms.get(current,{}).get('name',current);d['current_body_form_id']=current;d['original_body_form']=forms[d['orig_body_form']]['name'];d['original_role']=classes().get(d['original_role'],{}).get('name',d['original_role']);d['installed_visible_modifications']=visible_fragments(state)
    # All actual installed implants, including non-visible components, may be
    # described by the biography but never appear in the visible prompt.
    from .implants import active
    d['installed_modifications']=[{'slot':k,'category':v['facts']['category'],'organic':v['facts']['organic']} for k,v in active(state).items()]
    if not detail:return {k:d[k] for k in ('original_body_form','current_body_form','visible_age','actual_age','home_district')}
    return d

def local_facts(state):return {k:str(v) for k,v in (view(state) or {}).items() if v is not None}
def bio_facts(state):
    d=view(state)
    if not d:return {}
    return {'neon_dossier':{**d,'fiction_rule':'Preserve original identity and actual current installed modifications; only those modifications can be mentioned. Do not invent implants, undocumented exploits, game achievements or personal injuries. Organic people may reject all technological alterations; artificial forms have distinctive ordinary personalities. Include ordinary, warm, hopeful, humorous, pragmatic and skeptical lives, not only tragedy. All organizations and technology are fictional; no real-world technical guidance.'}}
