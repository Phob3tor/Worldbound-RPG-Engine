"""Optional, fictional discovery museum. Authoritative receipts and immutable seed
facts are separate from replaceable presentation. No external archaeology claims."""
from __future__ import annotations
import asyncio, copy, hashlib, json, random, re
from collections import Counter
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select,func
from sqlalchemy.orm import object_session
from .auth import account
from .db import Account,Character,Entry,Session,get_db,now,uid
from .content import read,module_scope
from .gear_rules import gear_lock,material_definitions

router=APIRouter(prefix='/api/museum')
KIND='discovery_artifact'
JOURNAL='discovery_event'
PROFILE='museum_profile'
KINDS=(KIND,JOURNAL,PROFILE)
EVENTS={'expedition_completed','region_discovered','artifact_discovered','inscription_deciphered','phenomenon','species_encountered','character_achievement','hazard_overcome','collection_completed'}
PROVENANCE={'digital_record','replica','loan','field_archive'}
STATS={'precision','defense','initiative'}
MAX_EVENTS=2000
def cfg(data=None):return read('discovery_museum',{}) if data is None else data.get('discovery_museum',{})
def enabled():return cfg().get('enabled') is True
def need(ok,msg):
    if not ok:raise ValueError('Museum: '+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def text(x,n=200):return isinstance(x,str) and 1<=len(x)<=n
def ids(key,c=None):return {x['id']:x for x in (cfg() if c is None else c)[key]}
def require():
    if not enabled():raise HTTPException(404,'Museum unavailable')
def validate(data):
    c=cfg(data)
    if not c:return
    need(type(c.get('enabled')) is bool,'invalid enabled')
    if not c['enabled']:return
    keys={'enabled','departments','categories','regions','conditions','epithets','adjectives','properties','research_cost','restore_cost','upgrade_cost','specialists','symbols','max_artifacts'}
    need(set(c)==keys,'invalid configuration')
    from .module_registry import keyed
    departments=keyed(c['departments'],'Museum departments');categories=keyed(c['categories'],'Artifact categories');properties=keyed(c['properties'],'Artifact properties')
    need(1<=len(departments)<=40 and 1<=len(categories)<=100 and 1<=len(properties)<=40,'invalid catalog size')
    for d in departments.values():need(text(d.get('name')),'invalid department')
    for x in categories.values():
        need(x.get('department') in departments and text(x.get('name')) and text(x.get('visual'),600) and isinstance(x.get('materials'),list) and 1<=len(x['materials'])<=20 and all(text(v,80) for v in x['materials']),'invalid category')
    for x in properties.values():
        need(text(x.get('name')) and isinstance(x.get('mods'),dict) and set(x['mods'])<=STATS and all(type(v) in (float,int) and -.04<=v<=.04 for v in x['mods'].values()) and isinstance(x.get('drawback'),str) and len(x['drawback'])<=200,'invalid property')
    need('historical' in properties and not properties['historical']['mods'],'historical must be neutral')
    for k,lo,hi in [('regions',1,50),('conditions',6,6),('epithets',5,200),('adjectives',5,100),('symbols',4,20),('specialists',1,100)]:
        v=c[k];need(isinstance(v,list) and lo<=len(v)<=hi and all(text(x,100) for x in v) and len(set(v))==len(v),'invalid '+k)
    classes={x['id'] for x in data.get('classes',[])}
    need(set(c['specialists'])<=classes,'unknown research class')
    journey_regions={x['id'] for x in data.get('expedition_journeys',{}).get('regions',[])}
    if journey_regions:need(journey_regions<=set(c['regions']),'journey region missing from museum catalog')
    mats={x['id'] for x in material_definitions(data.get('gear_rules',{}))}
    for k in ('research_cost','restore_cost','upgrade_cost'):need(isinstance(c[k],dict) and bool(c[k]) and set(c[k])<=mats and all(integer(v,1,20) for v in c[k].values()),'invalid material cost')
    need(integer(c['max_artifacts'],10,1000),'artifact limit')
def rows(db,a,kind=KIND):
    return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind).order_by(Entry.created,Entry.id)))
def found(db,a,kind,origin):
    return db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==kind,Entry.data['origin'].as_string()==origin))
def owned(db,a,id,kind=KIND):
    e=db.get(Entry,id)
    if not e or e.kind!=kind or e.owner!=a.id:raise HTTPException(404,'Discovery not found')
    return e
def people(db,a,participants,active=False):
    if not participants:return []
    q=select(Character).where(Character.owner==a.id,Character.id.in_(participants),Character.enemy==False)
    if active:q=q.where(Character.deleted==False,Character.archived==False)
    by={x.id:x for x in db.scalars(q)}
    return [by[x] for x in dict.fromkeys(participants) if x in by][:5]
def origin_key(origin):
    need(text(origin,300),'invalid source receipt')
    return hashlib.sha256(origin.encode()).hexdigest()
def record_event(db,a,*,origin,kind,region,participants,label):
    if not enabled():return None
    need(kind in EVENTS and region in cfg()['regions'] and text(label,300),'invalid journal event')
    key=origin_key(kind+':'+origin);old=found(db,a,JOURNAL,key)
    if old:return old
    # Bounded global ledger, never recycle an old receipt.
    if db.scalar(select(func.count()).select_from(Entry).where(Entry.owner==a.id,Entry.kind==JOURNAL))>=MAX_EVENTS:return None
    members=[x.id for x in people(db,a,participants)]
    d={'version':1,'origin':key,'event':kind,'region':region,'participants':members,'label':label,'date':int(now())}
    e=Entry(owner=a.id,kind=JOURNAL,name=kind,data=d);db.add(e);db.flush()
    return e
def roll(seed,quality,region,category=None):
    c=cfg();r=random.Random(seed);cats=ids('categories',c)
    from . import production_rules
    production=production_rules.cfg()
    from . import carnival_curiosities as carnival
    circus=carnival.cfg()
    pool=[cats[k] for k in production.get('archive_categories',{}).get(region,[]) if k in cats] or [v for k,v in cats.items() if not circus or k!=circus['programme_category']]
    cat=cats[category] if category in cats else r.choice(pool)
    material=r.choice(cat['materials']);condition=r.randrange(6);rarity=max(1,min(6,r.randint(1,6)+(quality-3)//2));research_value=r.randint(25,95)
    prop=r.choice(c['properties'])['id'] if r.random()<.58 else 'historical'
    name=f"{material.title()} {cat['name']} of the {r.choice(c['epithets'])} · {r.choice(c['adjectives'])}"
    age=r.choice(['Undetermined','Recent expedition era','Imagined centuries old','Imagined ancient origin'])
    result={'category':cat['id'],'department':cat['department'],'name':name,'region':region,'material':material,'original_condition':condition,'rarity':rarity,'research_value':research_value,'property':prop,'age':age}
    if production:
        g=next(x for x in production['genres'] if x['id']==region)
        year=r.randint(*production['years'])
        # All titles are generated from authored, fictional word pools; no real show catalogue.
        title=r.choice(production['titles']['prefixes'])+' '+r.choice(production['titles']['suffixes'])
        result.update(name=f"{title} · {cat['name']} ({year})",age=str(year),production_year=year,genre=g['name'],source_programme=production_rules.title_for(production,region,seed)[0])
    if circus:
        mask=carnival.mask_roll(seed,cat['id'],rarity,material)
        if mask:result.update(mask=mask,name=f"{cat['name']} of {mask['epithet']} · {mask['origin']}",property='historical',age='Original theatrical artifact')
    return result
def record_broadcast_archive(db,a,origin,participants,facts,stage):
    if not facts.get('production_year'):return
    from .chronicle import record
    for ch in people(db,a,participants):
        if not ch.deleted:
            st=copy.deepcopy(ch.state)
            record(st,'broadcast_archive_recovery',key=str(origin)[:100]+':'+stage,
                   details={'label':facts['name'] if stage=='restored' else 'Recovered programme','region':facts['region'],'production_year':facts['production_year'],'stage':stage})
            ch.state=st
def discover(db,a,*,origin,region,participants,quality=1,category=None,seed=None,provenance='digital_record',programme=None):
    require();need(region in cfg()['regions'] and integer(quality,1,6),'invalid discovery parameters')
    key=origin_key(origin);old=found(db,a,KIND,key)
    if old:return old
    if db.scalar(select(func.count()).select_from(Entry).where(Entry.owner==a.id,Entry.kind==KIND))>=cfg()['max_artifacts']:return None
    members=[x.id for x in people(db,a,participants)]
    seed=int(seed if seed is not None else int(key[:12],16))%2147483648
    if provenance not in PROVENANCE:provenance='digital_record'
    facts=roll(seed,quality,region,category)
    if provenance=='field_archive' and facts['category'] not in ('memorabilia','mineral','fossil','shell'):provenance='digital_record'
    d={'version':1,'origin':key,'seed':seed,'quality':quality,'facts':facts,'provenance':provenance,'participants':members,'date':int(now()),'condition':facts['original_condition'],'research':0,'documented':False,'displayed':False,'puzzle_solved':False,'bound':None,'revision':0,'image':None,'description':None,'generation':{'status':'idle'}}
    from . import carnival_curiosities as carnival
    if programme is not None:
        need(carnival.cfg() and facts['category']==carnival.cfg()['programme_category'],'programme record unavailable')
        d['programme']=carnival.validate_programme(programme);d.update(research=100,documented=True,condition=5)
    title=d['programme']['title'] if d.get('programme') else ('Unidentified recording' if facts.get('production_year') else 'Unidentified Artifact')
    e=Entry(owner=a.id,kind=KIND,name=title,data=d);db.add(e);db.flush()
    record_event(db,a,origin=origin,kind='artifact_discovered',region=region,participants=members,label='An original fictional recording was recovered.' if facts.get('production_year') else 'An original fictional discovery was documented.')
    from .expedition_identity import record_discovery
    record_discovery(db,a,key,members,'expedition_discovery','An original fictional discovery was documented.',region)
    record_broadcast_archive(db,a,key,members,facts,'recovered')
    if carnival.cfg() and not programme:
        from .carnival_identity import record_curiosity
        record_curiosity(db,a,key,members,facts['name'],region)
    return e
def discover_artifact(db,a,journey_id,region_id,member_ids,seed,quality,provenance='digital_record'):
    e=discover(db,a,origin='journey:'+journey_id,region=region_id,participants=member_ids,quality=quality,seed=seed,provenance=provenance)
    from . import production_rules
    title='Unidentified recording' if production_rules.cfg() else 'Unidentified Artifact'
    return {'id':e.id,'category':e.data['facts']['category'],'name':title} if e else {'id':None,'category':None,'name':'Archive capacity reached; discovery documented in history' if production_rules.cfg() else 'Museum capacity reached; discovery documented in expedition history'}
def profile(db,a):
    e=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==PROFILE))
    return e,copy.deepcopy(e.data) if e else {'version':1,'levels':{k:1 for k in ids('departments')},'milestones':[]}
def save_profile(db,a,e,d):
    if e:e.data=d
    else:db.add(Entry(owner=a.id,kind=PROFILE,name='Museum',data=d))
def clue_region(db,a,region):
    return any(e.data['puzzle_solved'] and e.data['facts']['region']==region for e in rows(db,a))
has_clue=clue_region
def puzzle(d):
    r=random.Random(d['seed']+97);symbols=cfg()['symbols'];answer=r.sample(symbols,3)
    options=r.sample(symbols,len(symbols))
    # Explicit fictional arrangement. Clue is a positional pattern, not translation.
    return {'options':options,'clues':[f'{i+1}: {s}' for i,s in enumerate(answer)],'answer':answer}
def public(e):
    d=e.data;f=d['facts'];n=d['research'];cat=ids('categories')[f['category']]
    g=d.get('generation',{});out={'id':e.id,'name':f['name'] if n>=25 else 'Unidentified Artifact','category':cat['name'],'category_id':cat['id'],'department':cat['department'],'region':f['region'],'material':f['material'],'condition':d['condition'],'rarity':f['rarity'],'research_value':f['research_value'],'research':n,'date':d['date'],'participants':d['participants'],'provenance':d['provenance'],'age':f['age'] if n>=25 else None,'documented':d['documented'],'displayed':d['displayed'],'puzzle_solved':d['puzzle_solved'],'bound':d['bound'],'revision':d['revision'],'image':d['image'],'description':d['description'] if n>=25 else None,'generation':{k:g.get(k) for k in ('status','step','error')},'property':ids('properties')[f['property']] if n>=100 else None,'clue':f['property']=='linked_discovery' and n>=100,'puzzle':None}
    if f.get('production_year'):
        out.update(name=f['name'] if n>=25 else 'Unidentified recording',production_year=f['production_year'],genre=f['genre'],source_programme=f['source_programme'])
    from . import carnival_curiosities as carnival
    if carnival.cfg():
        if d.get('programme'):out.update(name=d['programme']['title'],programme=copy.deepcopy(d['programme']))
        if f.get('mask') and n>=25:out.update(mask={**f['mask'],'effective_mods':carnival.mask_mods(d),'curse_active':bool(f['mask']['curse'] and not d['puzzle_solved'])})
        if f['property']=='curiosity_curse' and out.get('property') and d['puzzle_solved']:
            out['property']={**out['property'],'mods':{k:v for k,v in out['property']['mods'].items() if v>=0},'drawback':'Curse dormant'}
    if n>=50 and not d['puzzle_solved'] and not d.get('programme'):out['puzzle']={k:v for k,v in puzzle(d).items() if k!='answer'}
    return out
def view(db,a):
    from .gear import materials_balance
    e,p=profile(db,a);art=[public(e) for e in rows(db,a)];count=Counter(x['department'] for x in art if x['displayed'])
    # List all real owned choices (not limited to a discovery's five participants).
    mem=list(db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False,Character.archived==False)))
    from . import production_rules
    from . import carnival_curiosities as carnival
    return {**({'archive_mode':'broadcast'} if production_rules.cfg() else {'archive_mode':'carnival'} if carnival.cfg() else {}),'artifacts':art,'departments':[{**v,'level':p['levels'][k],'displayed':count[k],'capacity':p['levels'][k]*10} for k,v in ids('departments').items()],'milestones':p['milestones'],'journal':[{'id':e.id,**e.data} for e in reversed(rows(db,a,JOURNAL))],'members':[{'id':x.id,'name':x.name,'class':x.archetype,'specialist':x.archetype in cfg()['specialists'],**({'species':x.state.get('faction_id'),'ordinary_mask':carnival.ordinary_mask(x.state)} if carnival.cfg() else {})} for x in mem],'materials':materials_balance(db,a.id),'costs':{k:cfg()[k] for k in ('research_cost','restore_cost','upgrade_cost')},'conditions':cfg()['conditions']}
@router.get('')
def overview(db=Depends(get_db),a:Account=Depends(account)):
    require();return view(db,a)
@router.get('/artifact/{id}')
def detail(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require();return public(owned(db,a,id))
class Action(BaseModel):
    model_config=ConfigDict(extra='forbid')
    revision:int=Field(ge=0,le=1000000000,strict=True)
    action:str
    member:str|None=None
    sequence:list[str]=Field(default_factory=list,max_length=3)
    provenance:str|None=None
def charge(db,a,cost):
    from .gear import _change_materials
    _change_materials(db,a,{k:-v for k,v in cost.items()})
@router.post('/artifact/{id}/action')
def action(id:str,b:Action,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        db.refresh(a);e=owned(db,a,id);db.refresh(e);d=copy.deepcopy(e.data);f=d['facts'];member=None
        if d['revision']!=b.revision:raise HTTPException(409,'Discovery changed; reload')
        if b.member:
            mem=people(db,a,[b.member],True)
            if not mem:raise HTTPException(404,'Choose an owned active specialist')
            member=mem[0]
            if b.action in ('research','restore','solve') or (read('carnival_curiosities',{}).get('enabled') and b.action in ('bind','unbind')):
                from .expeditions import busy_members
                if member.id in busy_members(db,a):raise HTTPException(409,'Specialist currently assigned elsewhere')
        if b.action=='research':
            if d['research']>=100:raise HTTPException(409,'Research complete')
            charge(db,a,cfg()['research_cost']);d['research']=min(100,d['research']+(34 if member and member.archetype in cfg()['specialists'] else 25))
        elif b.action=='restore':
            if d['condition']>=5:raise HTTPException(409,'Restoration complete')
            charge(db,a,cfg()['restore_cost']);from . import production_rules,carnival_curiosities
            specialist=member and member.archetype in (cfg()['specialists'] if production_rules.cfg() or carnival_curiosities.cfg() else ('archaeologist','relic_researcher','mechanic'))
            d['condition']=min(5,d['condition']+(2 if specialist else 1))
        elif b.action=='document':
            if d['research']<25 or d['documented']:raise HTTPException(409,'Identification required or already documented')
            d['documented']=True
        elif b.action=='solve':
            if d['research']<50 or d['puzzle_solved']:raise HTTPException(409,'Inscription unavailable')
            if b.sequence!=puzzle(d)['answer']:raise HTTPException(422,'The fictional symbol sequence does not match the clues')
            d['puzzle_solved']=True;d['research']=min(100,d['research']+25)
            record_event(db,a,origin=d['origin'],kind='inscription_deciphered',region=f['region'],participants=[member.id] if member else d['participants'],label='A fictional inscription was deciphered.')
        elif b.action=='display':
            if not d['documented'] or d['displayed']:raise HTTPException(409,'Documentation required or already exhibited')
            pe,p=profile(db,a);capacity=p['levels'][f['department']]*10
            if sum(x.data['displayed'] and x.data['facts']['department']==f['department'] for x in rows(db,a))>=capacity:raise HTTPException(409,'Department display capacity reached')
            d['displayed']=True
        elif b.action=='archive':
            if not d['displayed']:raise HTTPException(409,'Not exhibited')
            d['displayed']=False
        elif b.action=='bind':
            from . import carnival_curiosities as carnival
            if not member or d['research']!=100 or (not ids('properties')[f['property']]['mods'] and not (carnival.cfg() and f.get('mask'))):raise HTTPException(422,'Fully researched artifact and owned active character required')
            if carnival.cfg():
                carnival.bind_guard(db,a,e,member)
                if any(x.id!=e.id and x.data['bound']==member.id and carnival.slot(x.data['facts'])==carnival.slot(f) for x in rows(db,a)):raise HTTPException(409,'Mask slot already occupied' if f.get('mask') else 'Character already has an artifact association')
            elif any(x.id!=e.id and x.data['bound']==member.id for x in rows(db,a)):raise HTTPException(409,'Character already has an artifact association')
            d['bound']=member.id
        elif b.action=='unbind':
            if read('carnival_curiosities',{}).get('enabled'):
                from .expeditions import busy_members
                if d.get('bound') in busy_members(db,a):raise HTTPException(409,'Specialist currently assigned elsewhere')
            if not d['bound']:raise HTTPException(409,'No association')
            d['bound']=None
        elif b.action=='provenance':
            if b.provenance not in ('digital_record','replica','loan'):raise HTTPException(422,'Choose digital record, replica or documented loan')
            d['provenance']=b.provenance
        else:raise HTTPException(422,'Unknown museum action')
        # Exactly one chronicle event when a genuine research or condition milestone
        # is crossed; no battle wins, XP multiplication or repeated action rewards.
        from .expedition_identity import record_discovery
        involved=[member.id] if member else d['participants']
        if e.data['research']<100 and d['research']==100:
            record_discovery(db,a,d['origin']+':research',involved,'research_milestone',f['name'],f['region'])
            record_event(db,a,origin=d['origin']+':research',kind='character_achievement',region=f['region'],participants=involved,label='Recording research completed.' if f.get('production_year') else 'Artifact research completed.')
            if f['property']!='historical':record_event(db,a,origin=d['origin']+':property',kind='phenomenon',region=f['region'],participants=involved,label=ids('properties')[f['property']]['name'])
        if e.data['condition']<5 and d['condition']==5:
            record_discovery(db,a,d['origin']+':restoration',involved,'restoration_milestone',f['name'],f['region'])
            record_event(db,a,origin=d['origin']+':restoration',kind='character_achievement',region=f['region'],participants=involved,label='Recording restoration completed.' if f.get('production_year') else 'Artifact restoration completed.')
            record_broadcast_archive(db,a,d['origin'],involved,f,'restored')
            if read('carnival_curiosities',{}).get('enabled') and not d.get('programme'):
                from .carnival_identity import record_curiosity
                record_curiosity(db,a,d['origin']+':restored',involved,f['name'],f['region'])
        d['revision']+=1;e.data=d;e.name=d['programme']['title'] if d.get('programme') else f['name'] if d['research']>=25 else ('Unidentified recording' if f.get('production_year') else 'Unidentified Artifact');db.commit();return public(e)
@router.post('/departments/{id}/upgrade')
def upgrade(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        db.refresh(a);e,p=profile(db,a)
        if id not in p['levels']:raise HTTPException(404,'Unknown department')
        if p['levels'][id]>=5:raise HTTPException(409,'Department already at maximum level')
        charge(db,a,{k:v*p['levels'][id] for k,v in cfg()['upgrade_cost'].items()});p['levels'][id]+=1;save_profile(db,a,e,p);db.commit();return view(db,a)
@router.post('/departments/{id}/milestone')
def milestone(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        db.refresh(a);e,p=profile(db,a)
        if id not in p['levels']:raise HTTPException(404,'Unknown department')
        if id in p['milestones']:return view(db,a)
        art=[x for x in rows(db,a) if x.data['displayed'] and x.data['research']==100 and x.data['facts']['department']==id]
        if len(art)<3:raise HTTPException(409,'Exhibit three fully researched discoveries')
        p['milestones'].append(id);save_profile(db,a,e,p);a.training+=3
        first=art[0].data;record_event(db,a,origin='department:'+id,kind='collection_completed',region=first['facts']['region'],participants=first['participants'],label=ids('departments')[id]['name']+' collection completed.')
        db.commit();return view(db,a)
def _bound_effects(c,artifacts):
    from . import carnival_curiosities as carnival
    if carnival.cfg():
        combined={};ability=None
        for e in artifacts:
            d=e.data;f=d['facts']
            if d['research']!=100 or not carnival.compatible(f,c.state):continue
            if f.get('mask') and not carnival.ordinary_mask(c.state):mods=carnival.mask_mods(d);ability=f['mask']['ability']
            elif f.get('mask'):continue
            else:mods={k:v for k,v in ids('properties')[f['property']]['mods'].items() if not d.get('puzzle_solved') or v>=0}
            for k,v in mods.items():combined[k]=max(-.04,min(.04,combined.get(k,0)+v))
        return {**({'mask_ability':ability} if ability else {}),'mods':combined} if combined or ability else None
    e=next(iter(artifacts),None)
    if not e or e.data['research']!=100:return None
    return {'mods':copy.deepcopy(ids('properties')[e.data['facts']['property']]['mods'])}

def snapshot(c):
    if not enabled() or c.enemy or c.deleted or c.archived:return None
    db=object_session(c)
    if not db:return None
    return _bound_effects(c,db.scalars(select(Entry).where(Entry.owner==c.owner,Entry.kind==KIND,Entry.data['bound'].as_string()==c.id)))

def snapshots(db,a,chars):
    """Single owner-local query for the current page; no persistent cache."""
    if not enabled():return {}
    eligible=[c for c in chars if not(c.enemy or c.deleted or c.archived) and c.owner==a.id]
    if not eligible:return {}
    grouped={}
    for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==KIND,Entry.data['bound'].as_string().in_([c.id for c in eligible]))):
        grouped.setdefault(e.data['bound'],[]).append(e)
    return {c.id:_bound_effects(c,grouped.get(c.id,())) for c in eligible}

# Owner-scoped archive validation. Imported records require fresh account;
# receipts cannot be merged to repeat milestone or discovery rewards.
def portable_export(kind,data,included_media):
    d=copy.deepcopy(data)
    if kind==KIND:
        if d.get('image') not in included_media:d['image']=None
        g=d.get('generation',{})
        d['generation']={'status':'complete' if d['image'] and d['description'] else 'idle'}
    return d
def portable_record(kind,data,character_ids,media_ids):
    require();d=copy.deepcopy(data);need(isinstance(d,dict) and d.get('version')==1,'invalid archive version')
    if kind==PROFILE:
        need(set(d)=={'version','levels','milestones'} and set(d['levels'])==set(ids('departments')) and all(integer(v,1,5) for v in d['levels'].values()) and isinstance(d['milestones'],list) and len(d['milestones'])==len(set(d['milestones'])) and set(d['milestones'])<=set(d['levels']),'invalid museum profile')
        return d
    need(text(d.get('origin'),64) and bool(re.fullmatch('[a-f0-9]{64}',d['origin'])) and integer(d.get('date'),0,10**12),'invalid receipt')
    members=d.get('participants');need(isinstance(members,list) and len(members)<=5 and len(set(members))==len(members) and set(members)<=character_ids,'invalid participants')
    if kind==JOURNAL:
        need(set(d)=={'version','origin','event','region','participants','label','date'} and d['event'] in EVENTS and d['region'] in cfg()['regions'] and text(d['label'],300),'invalid journal record')
        return d
    from . import carnival_curiosities as carnival
    keys={'version','origin','seed','quality','facts','provenance','participants','date','condition','research','documented','displayed','puzzle_solved','bound','revision','image','description','generation'}
    need(kind==KIND and (set(d)==keys or carnival.cfg() and set(d)==keys|{'programme'}),'invalid artifact record')
    f=d['facts'];need(isinstance(f,dict) and f.get('region') in cfg()['regions'] and f.get('category') in ids('categories') and integer(d['seed'],0,2147483647) and integer(d['quality'],1,6),'invalid seeded facts')
    need(f in (roll(d['seed'],d['quality'],f['region']),roll(d['seed'],d['quality'],f['region'],f['category'])),'altered discovery facts')
    if d.get('programme'):
        need(carnival.cfg() and f['category']==carnival.cfg()['programme_category'] and d['research']==100 and d['documented'] and d['condition']==5,'invalid performance programme')
        carnival.validate_programme(d['programme'])
    elif carnival.cfg():need(f['category']!=carnival.cfg()['programme_category'],'missing performance programme')
    need(d['provenance'] in PROVENANCE and (d['provenance']!='field_archive' or f['category'] in ('memorabilia','mineral','fossil','shell')) and integer(d['condition'],f['original_condition'],5) and integer(d['research'],0,100) and integer(d['revision'],0,1000000000),'invalid research')
    need(all(type(d[k]) is bool for k in ('documented','displayed','puzzle_solved')) and (not d['documented'] or d['research']>=25) and (not d['displayed'] or d['documented']) and (not d['puzzle_solved'] or d['research']>=75),'invalid research dependencies')
    need(d['bound'] is None or d['bound'] in character_ids and d['research']==100 and (bool(ids('properties')[f['property']]['mods']) or carnival.cfg() and bool(f.get('mask'))),'invalid association')
    need(d['image'] is None or d['image'] in media_ids,'invalid image reference')
    need(d['description'] is None or text(d['description'],1200),'invalid lore')
    need(d['generation'] in ({'status':'idle'},{'status':'complete'}),'invalid portable generation state')
    return d
def remap_record(kind,data,ids,media):
    d=copy.deepcopy(data)
    if kind in (KIND,JOURNAL):d['participants']=[ids[x] for x in d['participants']]
    if kind==KIND:
        d['bound']=ids[d['bound']] if d['bound'] else None
        d['image']=media[d['image']] if d['image'] else None
    return d
def validate_archive(records):
    # records is iterable (kind,data) validated individually
    entries=list(records);arts=[d for k,d in entries if k==KIND];journals=[d for k,d in entries if k==JOURNAL];profiles=[d for k,d in entries if k==PROFILE]
    need(len(arts)<=cfg()['max_artifacts'] and len(journals)<=MAX_EVENTS and len(profiles)<=1,'archive capacity')
    for records in (arts,journals):need(len({d['origin'] for d in records})==len(records),'duplicate origin')
    from . import carnival_curiosities as carnival
    bound=[(d['bound'],carnival.slot(d['facts'])) if carnival.cfg() else d['bound'] for d in arts if d['bound']];need(len(bound)==len(set(bound)),'duplicate artifact association')
    levels=profiles[0]['levels'] if profiles else {k:1 for k in ids('departments')}
    counts=Counter(d['facts']['department'] for d in arts if d['displayed']);need(all(n<=levels[k]*10 for k,n in counts.items()),'display capacity')
    if profiles:
        for id in profiles[0]['milestones']:
            need(sum(d['facts']['department']==id and d['research']==100 and d['documented'] for d in arts)>=3,'unsupported collection milestone')

# Deferred per-discovery presentation; only bounded module facts leave the app.
class Generate(BaseModel):
    model_config=ConfigDict(extra='forbid')
    replace:bool=False
@router.post('/artifact/{id}/generate')
def generate(id:str,b:Generate=Generate(),db=Depends(get_db),a:Account=Depends(account)):
    from .gear_generation import _settings
    require()
    with gear_lock:
        db.refresh(a);e=owned(db,a,id);db.refresh(e);d=copy.deepcopy(e.data);g=d['generation']
        if g.get('status') in ('queued','running'):return public(e)
        if sum(x.data['generation'].get('status') in ('queued','running') for x in rows(db,a))>=30:raise HTTPException(409,'Artifact generation queue full')
        retry=g.get('status')=='failed'
        if not retry and not b.replace and d['image'] and d['description']:return public(e)
        d['generation']={'status':'queued','step':'waiting','settings':_settings(a),'replace':bool(g.get('replace')) if retry else b.replace}
        if retry:
            # Retry unfinished phases only, with current settings. Existing old
            # presentation must not suppress a failed explicit replacement.
            for k in ('image_done','lore_done'):
                if g.get(k):d['generation'][k]=True
        e.data=d;db.commit();return public(e)
@router.post('/artifact/{id}/cancel-generation')
def cancel_generation(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        e=owned(db,a,id);db.refresh(e);d=copy.deepcopy(e.data)
        if d['generation'].get('status')!='queued':raise HTTPException(409,'Only waiting artifact jobs can be canceled')
        d['generation']={'status':'complete' if d['image'] and d['description'] else 'idle'};e.data=d;db.commit();return public(e)
def _update(id,patch,fields=None):
    with gear_lock,Session() as db:
        e=db.get(Entry,id)
        if not e or e.kind!=KIND:return False
        d=copy.deepcopy(e.data);d['generation'].update(patch);d.update(fields or {});e.data=d;db.commit();return True
def resume_jobs():
    with gear_lock,Session() as db:
        for e in db.scalars(select(Entry).where(Entry.kind==KIND,Entry.data['generation']['status'].as_string()=='running')):
            d=copy.deepcopy(e.data);g=d['generation']
            if g.get('portrait_prompt_id_submitting') or g.get('bio_submitting'):g.update(status='failed',step='failed',error='Generation interrupted; retry manually')
            else:g.update(status='queued',step='resuming')
            e.data=d
        db.commit()
def claim_job():
    with gear_lock,Session() as db:
        e=db.scalar(select(Entry).where(Entry.kind==KIND,Entry.data['generation']['status'].as_string()=='queued').order_by(Entry.created,Entry.id).limit(1))
        if not e:return None
        d=copy.deepcopy(e.data);d['generation'].update(status='running',step='starting');e.data=d;db.commit();return e.id
async def execute_job(id):
    from .art_direction import image_settings,compose_prompt
    from .flux import image_graph,image_client,wait_image,download_image,release_after_image
    from .comfy import profile_graph,extract_output,validate_graph,WorkflowError
    from .gear_generation import _client
    from .media import store_image
    from .prompts import render
    from . import llm_management as llm
    with Session() as db:
        e=db.get(Entry,id)
        if not e or e.kind!=KIND:return
        a=db.get(Account,e.owner)
        if not a:return
        module=a.module_id;owner=a.id;d=copy.deepcopy(e.data)
    try:
        with module_scope(module):
            require();g=d['generation'];s=g['settings'];f=d['facts'];cat=ids('categories')[f['category']]
            facts={'name':f['name'],'category':cat['name'],'material':f['material'],'condition':cfg()['conditions'][d['condition']],'visual':cat['visual'],'region':f['region']}
            if f.get('production_year'):facts.update(production_year=f['production_year'],genre=f['genre'])
            if d.get('programme'):facts.update(name=d['programme']['title'],visual=cat['visual']+'. Original painted scene inspired by '+d['programme']['city']+' and '+', '.join(d['programme']['attractions']))
            if f.get('mask'):facts['visual']=f['mask']['shape']+'. Artistic origin: '+f['mask']['origin']
            seed=d['seed']
            if (not d['image'] or g.get('replace')) and not g.get('image_done'):
                # Existing configured equipment square sizing/format, dedicated artifact prompt.
                settings=image_settings({**s,'height':s.get('width',256)},'equipment')
                prompt=render('artifact_portrait',**facts)
                actual=compose_prompt(settings,'equipment',prompt);settings['negative_prompt']=actual['negative_prompt'] or settings.get('negative_prompt','')
                _,p,graph,_=image_graph(settings,actual['prompt'],seed,composed=True)
                client=image_client(settings)
                output=await wait_image(client,graph,settings,g,persist=lambda patch,step:_update(id,{**patch,'step':'image: '+step}))
                image=await download_image(client,extract_output(output,p),settings)
                with gear_lock,Session() as db:
                    e=db.get(Entry,id)
                    if not e or e.owner!=owner:return
                    updated=copy.deepcopy(e.data);updated['image']=store_image(db,owner,image,'artifact-'+id+'.jpg',quality=settings.get('jpeg_quality',80),format=settings.get('output_format','jpeg'),compression=settings.get('image_compression',True));updated['generation'].update(image_done=True,step='image complete');e.data=updated;db.commit()
                await release_after_image(client,settings)
            if (not d['description'] or g.get('replace')) and not g.get('lore_done'):
                language={'en':'English','de':'German','es':'Spanish','fr':'French','it':'Italian'}.get(s.get('bio_language'),'English')
                user=render('artifact_lore_user',language=language,facts=json.dumps(facts,ensure_ascii=False));system=render('artifact_lore_system')
                from .generation_timing import begin_phase
                begin_phase('text',s)
                cl=_client(s);cl.timeout=llm.timeout(s)
                for attempt in range(llm.retry_count(s)):
                    params=llm.llm_params(s,system,user,seed,attempt=attempt,token_cap=512,truncated=g.get("bio_truncated",False))
                    name=llm.profile_name(s);p,graph,digest=profile_graph(name,s.get('workflow_overrides',{}).get(name),params)
                    pid=g.get('bio_prompt_id')
                    if not pid:
                        errors=validate_graph(graph,await cl.objects())
                        if errors:raise WorkflowError('; '.join(errors))
                        _update(id,{'bio_submitting':True,'step':'lore submitting'})
                        pid=await cl.submit(graph);_update(id,{'bio_submitting':False,'bio_prompt_id':pid,'step':'lore submitted'})
                    outputs=await cl.wait(pid);raw=extract_output(outputs,p)
                    try:desc=llm.description_result(raw)[:1200]
                    except (ValueError,TypeError):
                        g['bio_prompt_id']=None;g['bio_truncated']=llm.likely_truncated(raw,llm.extract_metrics(outputs,p));_update(id,{'bio_prompt_id':None,'bio_truncated':g['bio_truncated']})
                        if attempt==llm.retry_count(s)-1:
                            if not llm.fallback_enabled(s):raise WorkflowError('Artifact lore JSON invalid; existing discovery preserved')
                            from .narrative_text import fallback_description
                            desc=fallback_description(s.get('bio_language','en'),facts['name']);_update(id,{'bio_fallback':True})
                        else:continue
                    _update(id,{'lore_done':True},{'description':desc});break
            _update(id,{'status':'complete','step':'complete','settings':None,'error':None})
    except asyncio.CancelledError:raise
    except Exception as exc:_update(id,{'status':'failed','step':'failed','error':str(exc)[:300]})

@router.get('/character/{id}')
def character(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    if not people(db,a,[id]):raise HTTPException(404,'Character not found')
    return {'journal':[{'id':e.id,**e.data} for e in reversed(rows(db,a,JOURNAL)) if id in e.data['participants']],'artifacts':[public(e) for e in rows(db,a) if id in e.data['participants'] or id==e.data['bound']]}
