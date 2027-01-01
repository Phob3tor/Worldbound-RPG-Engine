"""Optional academy, mentorship, fictional publication and checked wisdom reference.

All manuscripts are clearly fictional. Sources are static authored reference
records; neither the LLM nor player content can amend them.
"""
from __future__ import annotations
import copy,hashlib,re
from collections import Counter
from urllib.parse import urlparse
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select
from sqlalchemy.orm import object_session
from .auth import account
from .db import Account,Character,Entry,Battle,get_db,now
from .content import read
from .gear_rules import gear_lock,material_definitions

router=APIRouter(prefix='/api/academy')
KEY='scholarly_academy_state'
ID=re.compile(r'^[a-zA-Z0-9_-]{1,100}$')
STATS={'defense','initiative','attack','healing_power','precision'}
CATS={'schools','argument_types','fallacies','concepts'}
def cfg(data=None):return read('scholarly_academy',{}) if data is None else data.get('scholarly_academy',{})
def enabled():return cfg().get('enabled') is True
def need(ok,msg):
    if not ok:raise ValueError('Academy: '+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def ident(x):return isinstance(x,str) and bool(ID.fullmatch(x))
def txt(x,n):return isinstance(x,str) and 1<=len(x)<=n
def defs(c=None):return {x['id']:x for x in (cfg() if c is None else c).get('works',[])}
def wisdom(data=None):return read('wisdom_reference',{}) if data is None else data.get('wisdom_reference',{})
def topic_ids(data=None):
    raw=(read('combat_rules',{}) if data is None else data.get('combat_rules',{})).get('debate',{})
    topics=raw.get('topics',[])
    return set(topics) if isinstance(topics,dict) else {x['id'] for x in topics}
def validate(data):
    from .module_registry import keyed
    from .faction_rules import reputation_factions
    c=cfg(data);w=wisdom(data)
    if c:
        need(isinstance(c,dict) and set(c)=={'enabled','mentor_cap','mentoring_bonus','publish_cap','works'} and type(c['enabled']) is bool,'invalid config')
        if c['enabled']:
            need(integer(c['mentor_cap'],1,4) and integer(c['mentoring_bonus'],1,1) and type(c['publish_cap']) in (int,float) and 0<=c['publish_cap']<=.06,'invalid bonus limits')
            works=keyed(c['works'],'Academic works');rooms={x['id']:x for x in data.get('settlement',{}).get('buildings',[])};materials={x['id'] for x in material_definitions(data.get('gear_rules',{}))}
            need(len(works)<=100,'too many works')
            for x in works.values():
                need(set(x)=={'id','name','title','topic','room','level','description','material','passive'} and x['name']==x['title'] and txt(x['description'],1200),'invalid manuscript definition')
                need(x['topic'] in topic_ids(data) and x['room'] in rooms and integer(x['level'],1,rooms[x['room']]['max_level']) and x['material'] in materials and x['passive'] in STATS,'invalid manuscript reference')
    if w:
        need(isinstance(w,dict) and set(w)=={'enabled','reviewed_on','sources','entries'} and type(w['enabled']) is bool,'invalid reference config')
        if w['enabled']:
            need(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',w['reviewed_on'])),'invalid date')
            sources=keyed(w['sources'],'Wisdom sources');entries=keyed(w['entries'],'Wisdom entries')
            need(len(sources)<=150 and len(entries)<=500,'reference limits')
            for x in sources.values():
                u=urlparse(x.get('url',''));need(set(x)=={'id','name','publisher','url'} and u.scheme=='https' and u.hostname in ('plato.stanford.edu','iep.utm.edu','dictionary.apa.org','www.apa.org') and not u.username and not u.password and txt(x['publisher'],100),'unknown source publisher')
            for x in entries.values():
                need(set(x)=={'id','name','category','description','sources','type'} and x['type']=='reference' and x['category'] in CATS and txt(x['description'],1000) and isinstance(x['sources'],list) and 1<=len(x['sources'])<=5 and set(x['sources'])<=set(sources),'invalid cited entry')
def require():
    if not enabled():raise HTTPException(404,'Academy unavailable')
def blank():return {'version':1,'mentorships':{},'works':{}}
def validate_record(raw):
    need(enabled() and isinstance(raw,dict) and set(raw)==set(blank()) and raw['version']==1,'invalid profile record')
    mentors=raw['mentorships'];works=raw['works'];need(isinstance(mentors,dict) and len(mentors)<=5000 and isinstance(works,dict) and set(works)<=set(defs()),'invalid collection')
    counts=Counter(mentors.values());need(all(ident(k) and ident(v) and k!=v and v not in mentors for k,v in mentors.items()) and all(v<=cfg()['mentor_cap'] for v in counts.values()),'invalid mentorship graph')
    for id,r in works.items():
        need(isinstance(r,dict) and set(r)=={'authors','progress','revisions','rarity','school','published_day','published_at'} and isinstance(r['authors'],list) and 1<=len(r['authors'])<=2 and len(set(r['authors']))==len(r['authors']) and all(ident(v) for v in r['authors']),'invalid authors')
        need(integer(r['progress'],0,100) and integer(r['revisions'],0,4) and integer(r['rarity'],1,6) and min(100,25*r['revisions'])<=r['progress']<=min(100,34*r['revisions']),'invalid development')
        from .faction_rules import reputation_factions
        need(r['school'] in reputation_factions(),'unknown school')
        done=r['progress']==100
        need((done and integer(r['published_day'],1,10000000) and integer(r['published_at'],0,10**12)) or (not done and r['published_day'] is None and r['published_at'] is None),'publication date mismatch')
    return copy.deepcopy(raw)
def state(a):return validate_record(a.settings[KEY]) if KEY in a.settings else blank()
def save(a,d):a.settings={**a.settings,KEY:validate_record(d)}
def merge_record(old,new):
    a=validate_record(old) if old else blank();b=validate_record(new)
    for id,r in b['works'].items():
        if id not in a['works']:a['works'][id]=r
        elif a['works'][id]['authors']==r['authors'] and r['progress']>a['works'][id]['progress']:a['works'][id]=r
    for student,mentor in b['mentorships'].items():
        if student in a['mentorships'] or student in a['mentorships'].values() or mentor in a['mentorships'] or list(a['mentorships'].values()).count(mentor)>=cfg()['mentor_cap']:continue
        a['mentorships'][student]=mentor
    return validate_record(a)
def chars(db,a,ids=None):
    q=select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False,Character.archived==False)
    if ids is not None:q=q.where(Character.id.in_(ids))
    return {c.id:c for c in db.scalars(q)}
def member(db,a,id):
    c=chars(db,a,[id]).get(id)
    if not c:raise HTTPException(404,'Choose an owned active scholar')
    return c
def _effects(d,cid,cap,works,levels):
    bonus={}
    for id,r in d['works'].items():
        if r['progress']==100 and cid in r['authors']:
            stat=works[id]['passive'];bonus[stat]=round(min(cap,bonus.get(stat,0)+.004*r['rarity']),6)
    total=sum(bonus.values())
    if total>cap:bonus={k:round(v*cap/total,6) for k,v in bonus.items()}
    mentor=d['mentorships'].get(cid)
    if mentor:mentor=mentor if cid in levels and mentor in levels and levels[mentor]>=levels[cid]+3 else None
    return {'mods':bonus,'mentor':mentor}
def effects(db,a,cid):
    if not enabled():return {}
    d=state(a);mentor=d['mentorships'].get(cid)
    levels={c.id:c.level for c in chars(db,a,[cid,mentor]).values()} if mentor else {}
    return _effects(d,cid,cfg()['publish_cap'],defs(),levels)
def snapshot(c):
    if not enabled() or c.enemy or c.deleted or not c.owner:return None
    db=object_session(c)
    if not db:return None
    a=db.get(Account,c.owner)
    return effects(db,a,c.id) if a else None
def snapshots(db,a,rows):
    if not enabled():return {}
    eligible=[c for c in rows if not(c.enemy or c.deleted) and c.owner==a.id]
    if not eligible:return {}
    d=state(a);cap=cfg()['publish_cap'];works=defs()
    mentor_ids={d['mentorships'][c.id] for c in eligible if c.id in d['mentorships']}
    ids=mentor_ids|{c.id for c in eligible if c.id in d['mentorships']}
    levels=dict(db.execute(select(Character.id,Character.level).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False,Character.archived==False,Character.id.in_(ids))).all()) if ids else {}
    return {c.id:_effects(d,c.id,cap,works,levels) for c in eligible}
def context(db,a,ids,kind):
    from .relationships import _find,initial_pair,relationship_contexts,KIND,pair_key
    if kind not in {x['id'] for x in relationship_contexts()}:return
    row=_find(db,a.id,*ids)
    if row:
        if not row.data.get('context'):row.data={**row.data,'context':kind}
    else:db.add(Entry(owner=a.id,kind=KIND,name=pair_key(*ids),data={**initial_pair(*ids),'context':kind}))
def public_view(db,a,cid):
    require();member(db,a,cid);d=state(a);rows=chars(db,a)
    def person(id):return {'id':id,'name':rows[id].name} if id in rows else None
    from .settlement import row_for
    e=row_for(db,a);assigned=next((k for k,ids in e.data['assignments'].items() if cid in ids),None) if e else None
    return {'mentors':[person(d['mentorships'][cid])] if cid in d['mentorships'] and d['mentorships'][cid] in rows else [],'students':[person(k) for k,v in d['mentorships'].items() if v==cid and k in rows],'publications':[{'id':k,'title':defs()[k]['title'],'progress':v['progress'],'rarity':v['rarity'],'published_day':v['published_day']} for k,v in d['works'].items() if cid in v['authors'] and v['progress']==100],'assigned_room':assigned,**effects(db,a,cid)}
def view(db,a):
    from . import settlement
    d=state(a);rows=chars(db,a);_,s=settlement.state(db,a,settlement.require(),now());out=[]
    for id,w in defs().items():
        r=d['works'].get(id)
        out.append({**w,'record':r,'room_level':s['levels'][w['room']],'staff':s['assignments'][w['room']],'ready':bool(r and r['progress']<100 and set(r['authors'])<=set(s['assignments'][w['room']]) and set(r['authors'])<=set(rows) and s['levels'][w['room']]>=w['level'])})
    return {'works':out,'mentorships':d['mentorships'],'members':[{'id':c.id,'name':c.name,'level':c.level,'rank':c.rank,'school':c.state.get('faction_id'),'portrait':c.portrait} for c in rows.values()],'mentor_cap':cfg()['mentor_cap'],'mentoring_bonus':cfg()['mentoring_bonus'],'publish_cap':cfg()['publish_cap'],'rooms':[{'id':b['id'],'name':b['name']} for b in settlement.require()['buildings']]}
@router.get('')
def overview(db=Depends(get_db),a:Account=Depends(account)):
    require();return view(db,a)
@router.get('/character/{id}')
def character(id:str,db=Depends(get_db),a:Account=Depends(account)):return public_view(db,a,id)
class Strict(BaseModel):model_config=ConfigDict(extra='forbid')
class Mentorship(Strict):mentor:str|None=None
@router.put('/mentorship/{student}')
def mentor(student:str,b:Mentorship,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        db.refresh(a);s=state(a);pupil=member(db,a,student)
        if not b.mentor:s['mentorships'].pop(student,None)
        else:
            teacher=member(db,a,b.mentor)
            if teacher.id==student or teacher.level<pupil.level+3:raise HTTPException(422,'Mentor must be at least three levels more experienced')
            m=s['mentorships'];m.pop(student,None)
            if student in m.values() or teacher.id in m or list(m.values()).count(teacher.id)>=cfg()['mentor_cap']:raise HTTPException(409,'Mentorship capacity or circular relationship')
            m[student]=teacher.id
            context(db,a,[student,teacher.id],'mentor_student')
        save(a,s);db.commit();return view(db,a)
class Manuscript(Strict):authors:list[str]=Field(min_length=1,max_length=2)
@router.post('/works/{id}/begin')
def begin(id:str,b:Manuscript,db=Depends(get_db),a:Account=Depends(account)):
    require();w=defs().get(id)
    if not w:raise HTTPException(404,'Unknown fictional manuscript')
    with gear_lock:
        db.refresh(a);d=state(a)
        if id in d['works']:
            if d['works'][id]['authors']!=b.authors:raise HTTPException(409,'Manuscript already assigned to other authors')
            return view(db,a)
        if len(set(b.authors))!=len(b.authors):raise HTTPException(422,'Authors must differ')
        authors=[member(db,a,k) for k in b.authors]
        from .faction_rules import reputation_for
        school=reputation_for(authors[0].state);rarity=max(1,min(6,round(sum(c.rank for c in authors)/len(authors))))
        d['works'][id]={'authors':b.authors,'progress':0,'revisions':0,'rarity':rarity,'school':school,'published_day':None,'published_at':None}
        save(a,d);db.commit();return view(db,a)
class Develop(Strict):revision:int=Field(ge=0,le=10,strict=True)
@router.post('/works/{id}/develop')
def develop(id:str,b:Develop,db=Depends(get_db),a:Account=Depends(account)):
    from . import settlement
    from .gear import materials_balance,_change_materials
    from .arena import lock
    require();w=defs().get(id)
    if not w:raise HTTPException(404,'Unknown fictional manuscript')
    with lock,gear_lock:
        db.refresh(a);d=state(a);r=d['works'].get(id)
        if not r:raise HTTPException(409,'Begin this manuscript first')
        if r['progress']==100:return view(db,a)
        if r['revisions']!=b.revision:raise HTTPException(409,'Manuscript updated; reload')
        _,s=settlement.state(db,a,settlement.require(),now());staff=set(s['assignments'][w['room']]);authors=[member(db,a,k) for k in r['authors']]
        if not set(r['authors'])<=staff or s['levels'][w['room']]<w['level']:raise HTTPException(409,'Assign the authors to the required academy room')
        if materials_balance(db,a.id).get(w['material'],0)<2:raise HTTPException(409,'Collect study materials first')
        _change_materials(db,a,{w['material']:-2})
        r['revisions']+=1;r['progress']=min(100,r['progress']+25+(5 if len(authors)==2 else 0)+min(5,s['levels'][w['room']]-1))
        if r['progress']==100:
            r['published_at']=int(now());r['published_day']=max(1,int((now()-a.created)//86400)+1)
            if len(authors)==2:
                from .relationships import record_battle
                event_id='publication:'+hashlib.sha256(id.encode()).hexdigest()[:32]
                record_battle(db,a,{'status':'complete','mode':'publication','winner':'A','original_a':[{'id':x.id} for x in authors],'round':0,'background':w['room']},event_id)
                db.flush();context(db,a,r['authors'],'co_authors')
        save(a,d);db.commit();return view(db,a)
@router.get('/wisdom')
def compendium(db=Depends(get_db),a:Account=Depends(account)):
    require();from .faction_rules import reputation_factions
    from . import operation_paths,settlement
    w=wisdom();r=state(a);routes=operation_paths.state(a)['records'];discovered={id for id in db.scalars(select(Battle.state['debate']['topic']['id'].as_string()).where(Battle.owner==a.id,Battle.status=='complete').distinct()) if id in topic_ids()}
    for id,p in routes.items():
        if p['wins']:
            for st in operation_paths.definitions()[id]['stages']:
                if st.get('debate_setup'):discovered.add(st['debate_setup']['topic'])
    # Authored topics remain visible in game; discovered ones are labelled.
    raw=read('combat_rules',{}).get('debate',{}).get('topics',[])
    topics=[{'id':id,**v} for id,v in raw.items()] if isinstance(raw,dict) else raw
    return {'reference':w,'fictional':{'schools':[{'id':id,**x} for id,x in reputation_factions().items()],'classes':read('classes',[]),'characters':[{'id':c.id,'name':c.name,'portrait':c.portrait,'description':c.archetype} for c in chars(db,a).values()],'topics':[{**t,'discovered':t['id'] in discovered} for t in topics],'works':[{**defs()[id],**v} for id,v in r['works'].items() if v['progress']==100],'academies':settlement.require()['buildings'],'regions':[{'id':k,'name':k.replace('_',' ').title(),'description':'Fictionalized setting inspired by ancient Greece.'} for k in read('prompts',{}).get('catalog',{}).get('scenes',{})]},'progress':{'publications':sum(x['progress']==100 for x in r['works'].values()),'total_publications':len(defs()),'topics':len(discovered),'total_topics':len(topics),'reference':len(w.get('entries',[]))}}
