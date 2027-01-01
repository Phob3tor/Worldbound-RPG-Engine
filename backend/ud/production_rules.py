"""Optional configurable fiction production overlay on the finite journey engine.
The server owns studio levels, allocations, scoring and the TV schedule.
No actual audio/video, clock-dependent time slots, ad networks or model decisions.
"""
import copy, random
from .content import read
from .expedition_journeys import integer, text, need, keyed, clamp

METRICS=('audience_appeal','technical_quality','genre_authenticity','entertainment_value','originality','signal_stability')
def cfg(data=None):
    raw=data.get('broadcast_production',{}) if data is not None else read('broadcast_production',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}
def validate(data):
    raw=data.get('broadcast_production',{})
    if not raw:return
    need(isinstance(raw,dict) and type(raw.get('enabled')) is bool,'invalid production config flag')
    c=cfg(data)
    if not c:return
    required={'enabled','genres','slots','audiences','technical_classes','titles','years','archive_unlocks'}
    need(required<=set(c)<=required|{'archive_categories'} and c['enabled'] is True,'invalid production config')
    j=data.get('expedition_journeys',{});regions={r['id'] for r in j.get('regions',[])}
    cs={x['id'] for x in data.get('classes',[])}
    studios={x['id'] for x in data.get('settlement',{}).get('buildings',[])}
    need(j.get('enabled') and data.get('discovery_museum',{}).get('enabled') and studios,'production systems unavailable')
    genres=keyed(c,'genres');slots=keyed(c,'slots');audiences=keyed(c,'audiences')
    need(len(genres)==len(c['genres']) and set(genres)==regions and 1<=len(genres)<=60,'unknown genre catalog')
    need(len(slots)==len(c['slots']) and 1<=len(slots)<=15 and len(audiences)==len(c['audiences']) and 1<=len(audiences)<=20,'invalid programme slots/audiences')
    for g in genres.values():
        need(set(g)=={'id','name','preferred_classes','studios','audience','label'} and text(g['name'],80) and text(g['label'],100) and bool(g['preferred_classes']) and set(g['preferred_classes'])<=cs and bool(g['studios']) and set(g['studios'])<=studios and g['audience'] in audiences,'invalid genre')
    for x in slots.values():need(set(x)=={'id','name','preferred_genres'} and text(x['name'],80) and set(x['preferred_genres'])<=regions,'invalid slot')
    for x in audiences.values():need(set(x)=={'id','name','preferred_classes','preferred_metrics'} and text(x['name'],80) and set(x['preferred_classes'])<=cs and 1<=len(x['preferred_metrics'])<=6 and set(x['preferred_metrics'])<=set(METRICS),'invalid audience')
    need(bool(c['technical_classes']) and set(c['technical_classes'])<=cs,'invalid technical classes')
    for k in ('prefixes','suffixes'):
        need(k in c['titles'] and 8<=len(c['titles'][k])<=100 and len(set(c['titles'][k]))==len(c['titles'][k]) and all(text(x,60) for x in c['titles'][k]),'invalid show title pool')
    pools=c.get('archive_categories',{})
    categories={x['id'] for x in data.get('discovery_museum',{}).get('categories',[])}
    need(isinstance(pools,dict) and set(pools)<=regions and all(type(v) is list and 1<=len(v)<=40 and set(v)<=categories for v in pools.values()),'invalid region archive categories')
    gates=c.get('archive_unlocks',{})
    need(isinstance(gates,dict) and set(gates)<=regions and all(type(v) is list and bool(v) and set(v)<=regions-{k} for k,v in gates.items()),'invalid archive unlocks')
    need(len(c['years'])==2 and all(integer(x,1950,1990) for x in c['years']) and c['years'][0]<=c['years'][1],'invalid programme era')

def choices(c,region,party,raw=None):
    """Client submits only studio ID, fictional programme slot and technical
    indices into the selected roster (portable, no dangling IDs)."""
    need(c and isinstance(region,str) and region in keyed(c,'genres'),'unknown production genre')
    g=keyed(c,'genres')[region]
    if raw is None:raw={'studio':g['studios'][0],'slot':next(iter(keyed(c,'slots'))),'technical':[]}
    need(isinstance(raw,dict) and set(raw)=={'studio','slot','technical'},'invalid production selection')
    need(isinstance(raw['studio'],str) and isinstance(raw['slot'],str) and raw['studio'] in g['studios'] and raw['slot'] in keyed(c,'slots'),'unknown studio or programme slot')
    tech=raw['technical']
    need(isinstance(tech,list) and len(tech)<len(party) and all(integer(i,0,len(party)-1) for i in tech) and len(set(tech))==len(tech),'assign a distinct technical crew and leave at least one performer')
    return {'studio':raw['studio'],'slot':raw['slot'],'technical':list(tech)}
def studio_levels(db,a):
    from . import settlement
    s=settlement.require();e=settlement.row_for(db,a)
    return copy.deepcopy(e.data['levels'] if e else {x['id']:x['initial_level'] for x in s['buildings']})
def prepare(db,a,region,party,raw=None):
    c=cfg();levels=studio_levels(db,a);p=choices(c,region,party,raw)
    if raw is None and not levels.get(p['studio']):
        p['studio']=next((i for i in keyed(c,'genres')[region]['studios'] if levels.get(i,0)>0),p['studio'])
    from fastapi import HTTPException
    lv=levels.get(p['studio'],0)
    if not lv:raise HTTPException(409,'Build this television studio before beginning this production')
    return {**p,'studio_level':lv}
def title_for(c,region,seed):
    rng=random.Random((seed<<9)^0xB17)
    name=rng.choice(c['titles']['prefixes'])+' '+rng.choice(c['titles']['suffixes'])
    g=keyed(c,'genres')[region]
    return (f"{name}: {g['label']}",rng.randint(*c['years']))
def initial(c,region,party,seed,p):
    selection=choices(c,region,party,{k:p[k] for k in ('studio','slot','technical')} if p else None)
    if p is None:p={**selection,'studio_level':1}
    need(set(p)=={'studio','slot','technical','studio_level'} and integer(p['studio_level'],1,10),'invalid studio level')
    show,year=title_for(c,region,seed)
    g=keyed(c,'genres')[region]
    return {**selection,'studio_level':p['studio_level'],'title':show,'year':year,'audience':g['audience']}
def ratings(s):
    c=cfg();p=s.get('production')
    if not c or not p:return None
    genre=keyed(c,'genres')[s['region']];profile=keyed(c,'audiences')[p['audience']]
    slot=keyed(c,'slots')[p['slot']]
    cast=[x for i,x in enumerate(s['party']) if i not in p['technical']]
    crew=[x for i,x in enumerate(s['party']) if i in p['technical']]
    match=sum(x['class'] in genre['preferred_classes'] for x in cast)/max(1,len(cast))
    technical=sum(x['class'] in c['technical_classes'] for x in crew)
    studio_bonus=5 if p['studio']==genre['studios'][0] and p['studio']!='production_office' else 0
    fan=sum(x['class'] in profile['preferred_classes'] for x in cast)/max(1,len(cast))
    versatile=len(set(x['class'] for x in s['party']))
    traits=len(set(t for x in s['party'] for t in x['traits']))
    # Authored trait mechanics matter in production, not just trait count.
    definitions={x['id']:x.get('effects',{}) for x in read('individualization',{}).get('traits',[])}
    def trait_bonus(keys):
        total=sum(sum(definitions.get(t,{}).get(k,0) for k in keys) for x in s['party'] for t in x['traits'])
        return clamp(total*70/max(1,len(s['party'])),-7,7)
    performer_bonus=trait_bonus(('expedition_reward','team_support','team_synergy'))
    quality_bonus=trait_bonus(('resource_regen','resistance:signal','resistance:interference'))
    N=max(1,len(s['stages']));completed=len(s['history'])
    good=sum(h['success'] for h in s['history'])/N
    distinct=len(set(h['choice'].split('_',1)[0] for h in s['history']))
    effort=sum(sum(h['cost'].values()) for h in s['history'])
    progress=min(1,s['progress']/(4*N));insight=min(1,s['insight']/(3*N));fatigue=s['fatigue']
    popular=8 if s['region'] in slot['preferred_genres'] else 0
    values=[24+27*progress+16*fan+popular+20*good+performer_bonus,
            20+7*technical+4*p['studio_level']+33*good+12*insight-fatigue+studio_bonus+quality_bonus,
            26+35*match+18*good+10*insight+studio_bonus,
            25+26*progress+20*good+4*min(4,versatile)+popular/2+performer_bonus,
            20+9*distinct+4*min(6,versatile)+min(8,traits)+13*insight,
            24+4*p['studio_level']+8*technical+24*good+13*insight-2*fatigue+quality_bonus]
    # The audience's own preferences matter. No bonus from repeated button use.
    scores={k:round(clamp(v+(5 if k in profile['preferred_metrics'] else 0),0,100)) for k,v in zip(METRICS,values)}
    overall=round(sum(scores.values())/len(scores))
    review=('An unexpected cult classic.' if overall>=85 else 'Viewers request another episode.' if overall>=65 else 'A charming production, with a few technical difficulties.' if overall>=45 else 'The test signal was more entertaining.')
    return {'scores':scores,'overall':overall,'review':review,'completed_stages':completed,'production_year':p['year'],'title':p['title'],'audience':p['audience']}

def replay_selection(c,region,party,seed,p):
    need(isinstance(p,dict),'missing production snapshot')
    original=initial(c,region,party,seed,{k:p.get(k) for k in ('studio','slot','technical','studio_level')})
    need(original==p,'changed production facts')
    return original
def on_complete(db,a,e,s):
    if not cfg():return
    from .broadcast_identity import record_production
    r=ratings(s)
    record_production(db,a,e.id,s['members'],r['title'],r['overall'],s['region'])

def archive_unlocked(db,a,region):
    required=cfg().get('archive_unlocks',{}).get(region)
    if not required:return False
    from .discovery_museum import rows
    return any(e.data['research']==100 and e.data['condition']==5 and e.data['facts']['region'] in required for e in rows(db,a))
