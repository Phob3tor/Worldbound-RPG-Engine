"""Optional versioned demographic rules; existing saved ages are never re-rolled.

The authoritative age roll is after final class/form selection and uses an
independent deterministic RNG. Human-visible years and chronology are distinct;
for nonhuman forms the legacy numeric fields are only a save compatibility
contract and not rendered as human age.
"""
from __future__ import annotations
import math,random
from .compatibility import _peek
VERSION=1
MODES={'humanlike','nonhuman','material'}
def config(data=None):
    value=data.get('age_distribution',{}) if data is not None else _peek('age_distribution',{})
    return value if isinstance(value,dict) and value.get('version')==VERSION else {}

def validate(data):
    raw=data.get('age_distribution')
    if raw is None:return
    from .module_registry import require
    require(isinstance(raw,dict) and set(raw)<={'version','default','classes','species','subtypes'} and raw.get('version')==VERSION,'Invalid age distribution')
    def bands(rows):
        require(isinstance(rows,list) and 1<=len(rows)<=30,'Invalid visible age bands')
        prev=17;total=0
        for row in rows:
            require(isinstance(row,dict) and set(row)=={'min','max','weight'},'Invalid age band')
            lo,hi,w=row['min'],row['max'],row['weight'];require(type(lo) is int and type(hi) is int and prev<lo<=hi<=100 and type(w) in (float,int) and math.isfinite(w) and 0<=w<=100000,'Invalid age band bounds')
            prev=hi;total+=w
        require(total>0,'Age band weights must be positive')
    bands(raw.get('default'));classes={x['id'] for x in data.get('classes',[])};profiles=data.get('species',{});subtypes={s['id']:(p,s) for p in profiles.values() for s in p.get('subtypes',[])}
    cmap=raw.get('classes',{});require(isinstance(cmap,dict) and set(cmap)<=classes,'Unknown age class')
    for value in cmap.values():bands(value)
    for key,known in (('species',profiles),('subtypes',subtypes)):
        mapping=raw.get(key,{})
        require(isinstance(mapping,dict) and set(mapping)<=set(known),'Unknown age '+key+' identity')
        for id,value in mapping.items():
            require(isinstance(value,dict) and set(value)<={'bands','mode','actual_min','actual_max'},'Invalid age identity rule')
            if 'mode' in value:require(value['mode'] in MODES,'Invalid age model')
            if 'bands' in value:bands(value['bands'])
            if 'actual_min' in value or 'actual_max' in value:
                profile=known[id][0] if key=='subtypes' else known[id];cap=profile.get('actual_age_max',100)
                low,high=value.get('actual_min',18),value.get('actual_max',cap)
                require(type(low) is int and type(high) is int and 18<=low<=high<=cap,'Invalid actual age range')

def _morphology(state):
    profiles=_peek('species',{});p=profiles.get(state.get('faction_id'),{})
    if not p:p=next((x for x in profiles.values() if x.get('species')==state.get('species')), {})
    sub=next((x for x in p.get('subtypes',[]) if x.get('id')==state.get('subtype')), {})
    v={**p.get('visual',{}),**sub.get('visual',{}),**p.get('form_visuals',{}).get(state.get('form'),{}),**sub.get('form_visuals',{}).get(state.get('form'),{})}
    return p,sub,v

def resolve(state,policy=None):
    c=config() if policy is None else policy;p,s,v=_morphology(state)
    nonbio=s.get('nonbiological',p.get('nonbiological',False)) or s.get('biological',p.get('biological',True)) is False
    mode='material' if nonbio else 'nonhuman' if v.get('nonhumanoid') or v.get('genderless') else 'humanlike'
    kind=_peek('prompts',{}).get('subject_kind')
    if kind=='natural_animal':mode='nonhuman'
    if kind=='fictional_microform':mode='material' if nonbio else 'nonhuman'
    rule={**c.get('species',{}).get(state.get('faction_id'),{}),**c.get('subtypes',{}).get(state.get('subtype'),{})}
    chosen_mode=rule.get('mode',mode)
    if v.get('nonhumanoid') or v.get('genderless'):
        chosen_mode='material' if nonbio else 'nonhuman'
    return {'mode':chosen_mode,'bands':rule.get('bands') or c.get('classes',{}).get(state.get('archetype')) or c.get('default',[]),'actual_min':rule.get('actual_min',18),'actual_max':rule.get('actual_max',p.get('actual_age_max',100)),'profile_cap':p.get('actual_age_max',100),'configured':bool(c)}

def assign(state,overrides=None):
    c=config()
    if not c:return False
    r=resolve(state,c);rng=random.Random(str(state.get('seed',0))+':character-age:v1')
    if r['mode']=='humanlike':
        if not (overrides or {}).get('age'):
            band=rng.choices(r['bands'],weights=[x['weight'] for x in r['bands']])[0];state['age']=rng.randint(band['min'],band['max'])
        age=state['age'];cap=r['profile_cap']
        # Preserve the compact legacy age contract while permitting configured
        # chronology in longer-lived species. Ordinary humans are same age.
        if 'actual_age' in state:
            hi=max(age,min(cap,r['actual_max']));lo=max(age,min(hi,r['actual_min']))
            state['actual_age']=rng.randint(lo,hi) if r['actual_max']>100 else age
    return True

def visible_age(state):
    for key in ('neon_identity','carnival_identity','broadcast_identity'):
        d=state.get(key)
        if isinstance(d,dict) and 'visible_age' in d:return d['visible_age']
    r=resolve(state)
    if r['mode']!='humanlike':return None
    a=state.get('age');return a if type(a) is int and 18<=a<=100 else None

def metadata(state):
    r=resolve(state);visible=visible_age(state);actual=None;stage=None;actual_label='Actual age'
    # Do not present technical placeholder years from non-biological/taxon saves.
    if visible is not None:actual=state.get('actual_age',visible)
    for key in ('neon_identity','carnival_identity','broadcast_identity'):
        d=state.get(key)
        if isinstance(d,dict):
            actual=d.get('actual_age',d.get('existence_years',actual));stage=d.get('development_stage') or d.get('material_condition') or d.get('visual_stage')
            if actual is None:actual=d.get('existence_years')
            if key=='broadcast_identity':actual_label='Years in the signal'
            elif visible is None and d.get('existence_years') is not None:actual_label='Years of existence'
    if visible is None and _peek('prompts',{}).get('subject_kind')=='natural_animal':
        from .anatomy import facts
        f=facts(state);actual=f.get('animal_age_years');stage=f.get('age_phase_name') or f.get('age_phase')
    if visible is None and not stage:stage=state.get('age_phase_name') or state.get('age_phase') or ('Established material form' if r['mode']=='material' else 'Mature species form')
    return {'visible_age':visible,'actual_age':actual,'age_model':r['mode'],'age_stage':stage,'actual_age_label':actual_label,'configured':r['configured']}
