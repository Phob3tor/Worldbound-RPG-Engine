"""Optional seeded theatre masks, separate wearable association and programmes.
No model determines stats, active skills, constraints or record identities.
"""
import copy,random
from fastapi import HTTPException
from sqlalchemy import select
from .content import read
from .db import Entry
from .discovery_museum import need,integer,text

def cfg(data=None):
    raw=data.get('carnival_curiosities',{}) if data is not None else read('carnival_curiosities',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}
def validate(data):
    c=cfg(data)
    if not c:return
    need(set(c)=={'enabled','masks','origins','epithets','curse_chance','programme_category'},'invalid carnival cabinet')
    categories={a['id'] for a in data.get('discovery_museum',{}).get('categories',[])}
    species=set(data.get('species',{}));damage=set(data.get('damage_types',[]))
    need(data.get('discovery_museum',{}).get('enabled') and 1<=len(c['masks'])<=30 and set(c['masks'])<=categories and c['programme_category'] in categories-set(c['masks']),'invalid carnival categories')
    need(type(c['curse_chance']) in (float,int) and 0<=c['curse_chance']<=.5,'invalid curse chance')
    for k in ('origins','epithets'):need(5<=len(c[k])<=100 and len(set(c[k]))==len(c[k]) and all(text(x,100) for x in c[k]),'invalid authored mask facts')
    seen=set()
    for k,v in c['masks'].items():
        need(set(v)=={'species','shape','active','stat'} and bool(v['species']) and set(v['species'])<=species and text(v['shape'],300) and v['stat'] in ('precision','initiative','defense'),'invalid mask requirements')
        a=v['active'];need(set(a)=={'id','name','category','target','ap','cooldown','rank','level','accuracy','weight','max_level','classes','effects','description','animation'} and a['id'].startswith('mask_') and a['id'] not in seen and text(a['name'],120) and a['category'] in ('direct','support') and a['target'] in ('self','ally','enemy') and integer(a['ap'],2,3) and integer(a['cooldown'],3,6) and a['rank']==a['level']==a['max_level']==1 and a['classes']==[] and .7<=a['accuracy']<=1 and a['weight']==1 and text(a['description']) and text(a['animation'],80),'invalid mask ability')
        seen.add(a['id']);need(len(a['effects'])==1,'one bounded effect per mask')
        e=a['effects'][0];op=e.get('op')
        need((op=='damage' and a['category']=='direct' and a['target']=='enemy' and set(e)=={'op','power','type'} and e['type'] in damage and .4<=e['power']<=1) or (op in ('heal','shield') and a['category']=='support' and a['target'] in ('self','ally') and set(e)=={'op','power'} and .05<=e['power']<=.25),'invalid mask effect')
    need(not seen & {x['id'] for x in data.get('abilities',[])},'mask skills must be equipment-only')
def mask_ability_defs():
    return {v['active']['id']:copy.deepcopy(v['active']) for v in cfg().get('masks',{}).values()}
def mask_roll(seed,category,rarity,material):
    c=cfg();v=c.get('masks',{}).get(category)
    if not v:return None
    r=random.Random((int(seed)<<4)^0xC48)
    curse=r.random()<c['curse_chance'] or category=='cursed_mask'
    stat=v['stat'];mods={stat:round(.012+rarity*.004,3)}
    if curse:mods[next(k for k in ('precision','initiative','defense') if k!=stat)]=-.02
    return {'origin':r.choice(c['origins']),'epithet':r.choice(c['epithets']),'shape':v['shape'],'material':material,'species':v['species'],'ability':v['active']['id'],'ability_name':v['active']['name'],'mods':mods,'curse':curse}
def slot(facts):
    if facts.get('mask'):return 'mask'
    if cfg() and facts.get('category')==cfg()['programme_category']:return None
    return 'relic'
def compatible(facts,state):
    mask=facts.get('mask')
    return not mask or state.get('faction_id') in mask['species']
def ordinary_mask(state):
    return bool(state.get('equipment',{}).get('mask'))
def bound_mask(db,owner,cid):
    if not cfg():return None
    return next((e for e in db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind=='discovery_artifact',Entry.data['bound'].as_string()==cid)) if e.data.get('facts',{}).get('mask')),None)
def assert_normal_mask_available(db,a,cid,slot):
    if slot=='mask' and bound_mask(db,a.id,cid):raise HTTPException(409,'Mask slot already occupied')
def bind_guard(db,a,e,member):
    f=e.data['facts']
    if not compatible(f,member.state):raise HTTPException(409,'Incompatible mask anatomy')
    if f.get('mask') and ordinary_mask(member.state):raise HTTPException(409,'Mask slot already occupied')
def mask_mods(data):
    mask=data['facts'].get('mask')
    if not mask:return {}
    return {k:v for k,v in mask['mods'].items() if v>=0 or not data.get('puzzle_solved')}
def programme_snapshot(s):
    """Deterministic actual performance output; private roster IDs stay in
    the existing artifact participant field and never enter art prompts."""
    p=s['performance'];r=s['performance_ratings']
    return {'title':p['title'],'city':p['slot'],'date':int(s['closed']),
            'cast':[x['name'] for x in s['party']],
            'attractions':[x['event_name'] for x in s['history'] if x['stage'] in (4,5,7)],
            'events':[x['event_name']+' — '+x['choice_name'] for x in s['history'] if x['stage'] in (6,8)],
            'rating':r['overall'],'ratings':copy.deepcopy(r['scores']),'reaction':r['review']}
def validate_programme(x):
    need(isinstance(x,dict) and set(x)=={'title','city','date','cast','attractions','events','rating','ratings','reaction'},'invalid programme record')
    from .carnival_performances import METRICS
    need(text(x['title'],200) and text(x['city'],100) and integer(x['date'],0,10**12) and integer(x['rating'],0,100) and text(x['reaction'],300),'invalid programme facts')
    for k,n in [('cast',5),('attractions',3),('events',2)]:
        need(isinstance(x[k],list) and 1<=len(x[k])<=n and all(text(y,250) for y in x[k]),'invalid programme history')
    need(set(x['ratings'])==set(METRICS) and all(integer(v,0,100) for v in x['ratings'].values()) and x['rating']==round(sum(x['ratings'].values())/len(METRICS)),'invalid programme rating')
    return copy.deepcopy(x)
