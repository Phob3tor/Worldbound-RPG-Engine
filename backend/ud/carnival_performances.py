"""Optional staged performance activity: independent cast reservations, receipts
and settings while reusing the existing authored-event transition engine.
"""
from __future__ import annotations
import copy,random,secrets,math
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Entry,get_db,now,uid
from .content import read
from .gear_rules import gear_lock
from . import expedition_journeys as j
router=APIRouter(prefix='/api/carnival-performances')
KIND='carnival_performance';PRESET='carnival_performance_preset'
METRICS=('entertainment_value','technical_precision','originality','audience_appeal','dramatic_coherence','visual_presentation','team_coordination')
def cfg(data=None):
    raw=data.get('carnival_performances',{}) if data is not None else read('carnival_performances',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}
def jc():return cfg()['journey']
def require():
    if not cfg():raise HTTPException(404,'Grand performances unavailable')
def validate(data):
    c=cfg(data)
    if not c:return
    j.need(set(c)=={'enabled','journey','genres','slots','audiences','technical_classes','titles'},'invalid performance config')
    j.validate({**data,'expedition_journeys':c['journey']})
    regions=set(j.keyed(c['journey'],'regions'));genres=j.keyed(c,'genres');slots=j.keyed(c,'slots');audiences=j.keyed(c,'audiences')
    cs={x['id'] for x in data.get('classes',[])};studios={x['id'] for x in data.get('settlement',{}).get('buildings',[])}
    cities={r['id'] for r in data.get('expedition_journeys',{}).get('regions',[])}
    j.need(set(genres)==regions and len(genres)==len(c['genres']) and 1<=len(genres)<=30 and set(slots)==cities and len(slots)==len(c['slots']) and 1<=len(slots)<=40,'invalid show genres/cities')
    j.need(len(audiences)==len(c['audiences']) and 1<=len(audiences)<=20 and set(c['technical_classes'])<=cs and c['technical_classes'],'invalid audience or technical cast')
    for g in genres.values():j.need(set(g)=={'id','name','label','preferred_classes','studios'} and j.text(g['name'],100) and j.text(g['label'],100) and g['preferred_classes'] and set(g['preferred_classes'])<=cs and g['studios'] and set(g['studios'])<=studios,'invalid genre')
    for x in slots.values():j.need(set(x)=={'id','name','audience','preferred_genres'} and j.text(x['name'],100) and x['audience'] in audiences and set(x['preferred_genres'])<=regions,'invalid city preferences')
    for x in audiences.values():j.need(set(x)=={'id','name','preferred_classes','preferred_metric'} and j.text(x['name'],100) and set(x['preferred_classes'])<=cs and x['preferred_metric'] in METRICS,'invalid audience')
    for k in ('prefixes','suffixes'):j.need(8<=len(c['titles'][k])<=100 and len(set(c['titles'][k]))==len(c['titles'][k]) and all(j.text(v,80) for v in c['titles'][k]),'invalid show title pool')
def choose_plan(region,party,raw):
    c=cfg();g=j.keyed(c,'genres')[region]
    if raw is None:raw={'studio':g['studios'][0],'slot':next(iter(j.keyed(c,'slots'))),'technical':[]}
    j.need(isinstance(raw,dict) and set(raw)=={'studio','slot','technical'},'invalid performance selection')
    j.need(isinstance(raw['studio'],str) and raw['studio'] in g['studios'] and isinstance(raw['slot'],str) and raw['slot'] in j.keyed(c,'slots'),'unknown performance venue')
    t=raw['technical'];j.need(isinstance(t,list) and len(t)<len(party) and all(j.integer(i,0,len(party)-1) for i in t) and len(set(t))==len(t),'choose distinct technical artists with at least one performer')
    return copy.deepcopy(raw)
def levels(db,a):
    from . import settlement
    conf=settlement.require();e=settlement.row_for(db,a)
    return copy.deepcopy(e.data['levels'] if e else {x['id']:x['initial_level'] for x in conf['buildings']})
def prepare_plan(db,a,region,party,raw):
    p=choose_plan(region,party,raw);lv=levels(db,a)
    if raw is None and not lv.get(p['studio']):p['studio']=next((i for i in j.keyed(cfg(),'genres')[region]['studios'] if lv.get(i,0)>0),p['studio'])
    if not lv.get(p['studio']):raise HTTPException(409,'Build this performance stage first')
    return {**p,'studio_level':lv[p['studio']]}
def plan_facts(region,party,seed,p):
    c=cfg()
    j.need(isinstance(p,dict) and set(p)=={'studio','slot','technical','studio_level'} and j.integer(p['studio_level'],1,10),'invalid performance stage')
    plan=choose_plan(region,party,{k:p[k] for k in ('studio','slot','technical')});r=random.Random((seed<<9)^0xC180)
    title=r.choice(c['titles']['prefixes'])+' '+r.choice(c['titles']['suffixes'])+': '+j.keyed(c,'genres')[region]['label']
    return {**plan,'studio_level':p['studio_level'],'title':title,'audience':j.keyed(c,'slots')[plan['slot']]['audience'],'year':1900}
def initial(region,party,supplies,seed,plan):
    r=j.keyed(jc(),'regions')[region]
    s=j.initial(jc(),r,party,supplies,seed)
    s['performance']=plan_facts(region,party,seed,plan)
    return s
def ratings(s):
    p=s['performance'];c=cfg();g=j.keyed(c,'genres')[s['region']];city=j.keyed(c,'slots')[p['slot']];a=j.keyed(c,'audiences')[p['audience']]
    cast=[x for i,x in enumerate(s['party']) if i not in p['technical']];crew=[x for i,x in enumerate(s['party']) if i in p['technical']]
    match=sum(x['class'] in g['preferred_classes'] for x in cast)/max(1,len(cast))
    technical=sum(x['class'] in c['technical_classes'] for x in crew)
    fan=sum(x['class'] in a['preferred_classes'] for x in cast)/max(1,len(cast))
    variety=len(set(x['class'] for x in s['party']))
    traits={t for x in s['party'] for t in x['traits']};distinct=len({h['choice'].split('_',1)[0] for h in s['history']})
    N=max(1,len(s['stages']));good=sum(h['success'] for h in s['history'])/N
    progress=min(1,s['progress']/(4*N));insight=min(1,s['insight']/(3*N));fatigue=s['fatigue'];studio=p['studio_level']
    audience=8 if s['region'] in city['preferred_genres'] else 0
    specialist=5 if p['studio']==g['studios'][0] and p['studio']!='administration_office' else 0
    defs={x['id']:x.get('effects',{}) for x in read('individualization',{}).get('traits',[])}
    creative=j.clamp(sum(defs.get(t,{}).get('expedition_reward',0)+defs.get(t,{}).get('team_support',0) for t in traits)*55,-6,6)
    values=[24+28*progress+18*good+12*fan+audience+creative,20+8*technical+4*studio+30*good+10*insight-fatigue+specialist,
            18+9*distinct+4*min(5,variety)+min(8,len(traits))+12*insight,20+25*progress+20*fan+16*good+audience+creative,
            26+30*match+18*good+10*insight,22+7*technical+4*studio+22*good+15*match+specialist,25+8*min(4,variety)+10*technical+24*good-2*fatigue]
    scores={k:round(j.clamp(v+(5 if k==a['preferred_metric'] else 0),0,100)) for k,v in zip(METRICS,values)}
    overall=round(sum(scores.values())/len(scores))
    review='A legendary evening of theatre.' if overall>=85 else 'Aficionados applaud another performance.' if overall>=65 else 'A charming but modest performance.'
    return {'scores':scores,'overall':overall,'review':review,'completed_stages':len(s['history']),'audience':p['audience'],'title':p['title']}
def rows(db,a,kind=KIND):return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind).order_by(Entry.created.desc(),Entry.id)))
def busy_members(db,a):
    return {id for e in rows(db,a) if e.data.get('status')=='active' for id in e.data['members']} if cfg() else set()
def owned(db,a,id,kind=KIND):
    e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=kind:raise HTTPException(404,'Performance not found')
    return e
def view(e):
    v=j.view(e);v['production']=v.pop('performance');v['ratings']=copy.deepcopy(v.get('performance_ratings')) or ratings(e.data);return v
def clear_regions(db,a):return {e.data['region'] for e in rows(db,a) if e.data['status']=='complete'}
def finish(db,a,e,s):
    if s['reward'] is not None or s['status']=='active':return
    s['closed']=now();s['performance_ratings']=ratings(s)
    if s['status']!='complete':s['reward']={'promotion':0,'training':0,'xp':0,'artifact':None};return
    from .rpg import add_xp
    from . import discovery_museum as museum,carnival_curiosities as cabinet,carnival_identity
    first=s['region'] not in clear_regions(db,a);r={k:min(500,round(v*(1 if first else .6))) for k,v in s['region_snapshot']['reward'].items()}
    db.refresh(a);a.points+=r['promotion'];a.training+=r['training']
    for id in s['members']:
        ch=db.get(Character,id)
        if ch and ch.owner==a.id and not ch.deleted:
            st=copy.deepcopy(ch.state);add_xp(st,r['xp']);ch.state=st;ch.level=st['level']
    p=s['performance'];score=s['performance_ratings']['overall'];quality=max(1,min(6,1+score//20))
    programme=cabinet.programme_snapshot(s)
    artifact=museum.discover(db,a,origin='performance:'+e.id,region=p['slot'],participants=s['members'],quality=quality,category='programme',seed=s['seed'],programme=programme)
    r['artifact']={'id':artifact.id if artifact else None,'category':'programme' if artifact else None,'name':programme['title'] if artifact else 'Cabinet capacity reached; performance preserved in history'}
    r['first_clear']=first;s['reward']=r
    carnival_identity.record_performance(db,a,e.id,s['members'],p['title'],score,s['region'])
class Start(BaseModel):
    model_config=ConfigDict(extra='forbid')
    region:str=Field(max_length=100);members:list[str]=Field(min_length=1,max_length=5);supplies:dict[str,int]|None=None;production:dict|None=None;auto:bool=False
class Preset(BaseModel):
    model_config=ConfigDict(extra='forbid')
    name:str=Field(min_length=1,max_length=100);region:str=Field(max_length=100);members:list[str]=Field(min_length=1,max_length=5);supplies:dict[str,int];production:dict|None=None
class Choice(BaseModel):
    model_config=ConfigDict(extra='forbid')
    choice:str=Field(max_length=100);revision:int=Field(ge=0,le=12)
@router.get('')
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    require();c=jc();rs=rows(db,a);cleared=clear_regions(db,a);pr={}
    for e in rs:
        d=e.data;r=pr.setdefault(d['region'],{'completed':0,'attempts':0,'best_progress':0,'discoveries':0})
        if d['status'] in ('complete','failed'):r['attempts']+=1;r['best_progress']=max(r['best_progress'],d['progress'])
        if d['status']=='complete':r['completed']+=1;r['discoveries']+=len(d['discoveries'])
    return {'production':{**{k:v for k,v in cfg().items() if k!='journey'},'studio_levels':levels(db,a)},'resources':c['resources'],'stages':c['stages'],'regions':[{**r,'unlocked':True,'auto_unlocked':r['id'] in cleared,'progress':pr.get(r['id'],{'completed':0,'attempts':0,'best_progress':0,'discoveries':0})} for r in c['regions']],
            'active':[view(e) for e in rs if e.data['status']=='active'],'history':[view(e) for e in rs if e.data['status']!='active'],'presets':[{'id':e.id,**e.data} for e in rows(db,a,PRESET)],'max_active':c['max_active'],'max_team':c['max_team'],'base_capacity':c['base_capacity'],'per_member_capacity':c['per_member_capacity'],'history_limit':c['max_history'],'history_count':len(rs)}
@router.post('/prepare')
def prepare(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    require();c=jc();r=j.keyed(c,'regions').get(b.region)
    if not r:raise HTTPException(404,'Unknown performance genre')
    try:
        party=j.roster_for(db,a,b.members,c);prepare_plan(db,a,b.region,party,b.production)
        return {'capacity':j.capacity(c,party),'recommended':j.recommendation(c,r,party),'party':party}
    except ValueError as ex:raise HTTPException(422,str(ex))
@router.post('')
def start(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    require();c=jc();r=j.keyed(c,'regions').get(b.region)
    if not r:raise HTTPException(404,'Unknown performance genre')
    with j.lock(),gear_lock:
        try:
            if len(rows(db,a))>=c['max_history']:raise HTTPException(409,'Performance archive full')
            if sum(e.data['status']=='active' for e in rows(db,a))>=c['max_active']:raise HTTPException(409,'Performance slots occupied')
            if b.auto and b.region not in clear_regions(db,a):raise HTTPException(409,'Complete this genre interactively before automation')
            party=j.roster_for(db,a,b.members,c);plan=prepare_plan(db,a,b.region,party,b.production)
            prep=j.supplies(c,b.supplies if b.supplies is not None else j.recommendation(c,r,party),j.capacity(c,party))
            s=initial(b.region,party,prep,secrets.randbelow(2**31),plan);s['started']=now();e=Entry(id=uid(),owner=a.id,kind=KIND,name=s['performance']['title'],data=copy.deepcopy(s));db.add(e);db.flush()
            if b.auto:
                for _ in s['stages']:j.auto_step(s)
                finish(db,a,e,s)
            e.data=s;db.commit();return view(e)
        except ValueError as ex:db.rollback();raise HTTPException(422,str(ex))
@router.get('/{id}')
def detail(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require();return view(owned(db,a,id))
@router.post('/{id}/choose')
def choose(id:str,b:Choice,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with j.lock(),gear_lock:
        e=owned(db,a,id);db.refresh(e);s=copy.deepcopy(e.data)
        if s['status']!='active':return view(e)
        if s['revision']!=b.revision:raise HTTPException(409,'Performance changed; reload')
        try:j.resolve(s,b.choice);finish(db,a,e,s);e.data=s;db.commit();return view(e)
        except ValueError as ex:db.rollback();raise HTTPException(422,str(ex))
@router.post('/{id}/cancel')
def cancel(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with j.lock(),gear_lock:
        e=owned(db,a,id);db.refresh(e);s=copy.deepcopy(e.data)
        if s['status']!='active':return view(e)
        s['status']='cancelled';s['revision']+=1;finish(db,a,e,s);e.data=s;db.commit();return view(e)
@router.post('/presets/save')
def preset(b:Preset,db=Depends(get_db),a:Account=Depends(account)):
    require();c=jc();r=j.keyed(c,'regions').get(b.region)
    if not r:raise HTTPException(404,'Unknown performance genre')
    with j.lock(),gear_lock:
        try:
            from .roster import own
            if len(rows(db,a,PRESET))>=c['max_presets']:raise HTTPException(409,'Preset limit reached')
            j.need(len(set(b.members))==len(b.members),'duplicate cast member')
            party=[j.profile_snapshot(own(db,id,a.id)) for id in b.members]
            d=b.model_dump();d['production']=choose_plan(b.region,party,b.production);d['supplies']=j.supplies(c,d['supplies'],j.capacity(c,party))
            e=Entry(owner=a.id,kind=PRESET,name=b.name,data=d);db.add(e);db.commit();return {'id':e.id,**d}
        except ValueError as ex:db.rollback();raise HTTPException(422,str(ex))
@router.delete('/presets/{id}')
def delete_preset(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with j.lock(),gear_lock:
        e=owned(db,a,id,PRESET);db.delete(e);db.commit();return {'deleted':id}
@router.post('/history/prune')
def prune(db=Depends(get_db),a:Account=Depends(account)):
    require()
    # Programmes keep their source receipt indefinitely. Preserve success
    # records with actual collected programmes, plus first clears/latest 100.
    with j.lock(),gear_lock:
        terminal=[e for e in rows(db,a) if e.data['status']!='active'];first={}
        for e in reversed(terminal):
            if e.data['status']=='complete':first.setdefault(e.data['region'],e.id)
        keep={e.id for e in terminal[:100]}|set(first.values())|{e.id for e in terminal if ((e.data.get('reward') or {}).get('artifact') or {}).get('id')}
        removed=0
        for e in terminal:
            if e.id not in keep:db.delete(e);removed+=1
        db.commit();return {'removed':removed,'retained':len(terminal)-removed}
def portable_data(kind,d,character_ids):
    require();c=jc()
    if kind==PRESET:
        j.need(set(d)=={'name','region','members','supplies','production'} and j.text(d['name'],100),'invalid performance preset')
        members=d['members'];j.need(isinstance(members,list) and 1<=len(members)<=5 and len(set(members))==len(members) and set(members)<=character_ids and d['region'] in j.keyed(c,'regions'),'invalid preset cast')
        choose_plan(d['region'],members,d['production']);j.supplies(c,d['supplies'],j.capacity(c,members));return copy.deepcopy(d)
    j.need(kind==KIND and isinstance(d.get('performance'),dict),'invalid performance record')
    clean={k:v for k,v in d.items() if k not in ('performance','performance_ratings')}
    s=j.portable_data(j.KIND,clean,character_ids,config_override=c)
    old=d['performance'];plan={k:old.get(k) for k in ('studio','slot','technical','studio_level')}
    s['performance']=plan_facts(s['region'],s['party'],s['seed'],plan)
    j.need(s['performance']==old,'altered performance plan')
    if s['status']!='active':
        s['performance_ratings']=ratings(s);j.need(s['performance_ratings']==d.get('performance_ratings'),'altered performance rating')
    else:j.need('performance_ratings' not in d,'active performance with final score')
    return s
