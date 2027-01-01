"""Optional fictional RPG contact and staff network, with finite offline accrual.

Uses the same owner-scoped Character/Entry/profile stores, availability checks
and mutation lock as expeditions/development. No real contacts are imported and
no player loses characters, equipment, loyalty or progress by being absent.
"""
from __future__ import annotations
import copy,math,re,time
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Entry,Battle,get_db,now
from .content import read
from .gear_rules import gear_lock

router=APIRouter(prefix='/api/network')
KEY='agent_network_state';RESOURCES=('intel','influence','support');ID=re.compile(r'^[a-zA-Z0-9_-]{1,100}$');MAX_MEMBER_LINKS=40

def cfg(data=None):return read('agent_network',{}) if data is None else data.get('agent_network',{})
def enabled():return cfg().get('enabled') is True
def require_enabled():
    if not enabled():raise HTTPException(404,'Network unavailable in this world')
def check(ok,msg):
    if not ok:raise ValueError(msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def string(x,n):return isinstance(x,str) and 1<=len(x)<=n
def ident(v):return isinstance(v,str) and bool(ID.fullmatch(v))
def definitions(key,c=None):return {x['id']:x for x in (cfg() if c is None else c).get(key,[])}

def validate(data):
    c=cfg(data)
    if not c:return
    from .module_registry import keyed
    check(isinstance(c,dict) and set(c)<={'enabled','interval','bank_cap','trust_cap','contact_cooldown','departments','contacts','loyalty_choices'},'Unknown network fields')
    check(type(c.get('enabled')) is bool,'Invalid network switch')
    if not c['enabled']:return
    check(integer(c.get('interval'),900,86400) and integer(c.get('bank_cap'),5,100) and integer(c.get('trust_cap'),1,10) and integer(c.get('contact_cooldown'),900,604800),'Invalid network caps')
    classes={x['id'] for x in data.get('classes',[])};groups={m['id'] for g in data.get('groupings',[]) if g['id']=='professional_background' for m in g['members']}
    scenes=set(data.get('prompts',{}).get('catalog',{}).get('scenes',{}))
    depts=keyed(c['departments'],'Network departments');contacts=keyed(c['contacts'],'Network contacts');loyalty=keyed(c['loyalty_choices'],'Loyalty choices')
    check(len(depts)<=20 and len(contacts)<=100 and len(loyalty)<=10,'Network catalog exceeds cap')
    for d in depts.values():
        check(set(d)<={'id','name','description','resource','classes','professions'} and string(d.get('description'),1600) and d.get('resource') in RESOURCES,'Invalid department')
        check(isinstance(d.get('classes',[]),list) and set(d.get('classes',[]))<=classes and isinstance(d.get('professions',[]),list) and set(d.get('professions',[]))<=groups,'Invalid department expertise')
    for d in contacts.values():
        check(set(d)<={'id','name','description','region','specialty','portrait_prompt','offers'} and d.get('region') in scenes and string(d.get('description'),1600) and string(d.get('specialty'),160) and string(d.get('portrait_prompt'),2500),'Invalid contact')
        offers=keyed(d['offers'],'Contact offers');check(1<=len(offers)<=8 and any(x['trust']==0 for x in offers.values()),'Contact needs an opening offer')
        for o in offers.values():check(set(o)=={'id','name','trust','resource'} and integer(o['trust'],0,c['trust_cap']) and o['resource'] in RESOURCES,'Invalid contact offer')
    for d in loyalty.values():check(set(d)<={'id','name','description','focus'} and string(d['description'],1600) and d.get('focus','intel') in ('intel','influence','exposure','protection'),'Invalid loyalty choice')

def blank(at=None):return {'version':1,'assignments':{},'bank':{x:0 for x in RESOURCES},'accrued_at':int(now() if at is None else at),'contacts':{},'loyalty':{}}

def validate_record(raw):
    c=cfg();check(enabled() and isinstance(raw,dict) and set(raw)==set(blank(0)) and raw['version']==1,'Invalid network state')
    check(integer(raw['accrued_at'],0,10**12),'Invalid accumulation clock')
    b=raw['bank'];check(isinstance(b,dict) and set(b)==set(RESOURCES) and all(integer(v,0,c['bank_cap']) for v in b.values()),'Invalid network bank')
    a=raw['assignments'];check(isinstance(a,dict) and set(a)<=set(definitions('departments',c)) and all(ident(v) for v in a.values()) and len(set(a.values()))==len(a),'Invalid network assignment')
    contacts=raw['contacts'];check(isinstance(contacts,dict) and set(contacts)<=set(definitions('contacts',c)),'Invalid contact records')
    for v in contacts.values():
        check(isinstance(v,dict) and set(v)=={'trust','last_at','members','completed'} and integer(v['trust'],0,c['trust_cap']) and integer(v['last_at'],0,10**12) and integer(v['completed'],0,1000000),'Invalid contact trust')
        ids=v['members'];check(isinstance(ids,list) and len(ids)<=MAX_MEMBER_LINKS and len(set(ids))==len(ids) and all(ident(x) for x in ids),'Invalid contact agents')
    loyalty=raw['loyalty'];check(isinstance(loyalty,dict) and len(loyalty)<=5000,'Too many loyalty decisions')
    for key,v in loyalty.items():check(ident(key) and isinstance(v,dict) and set(v)=={'choice','at'} and v['choice'] in definitions('loyalty_choices',c) and integer(v['at'],0,10**12),'Invalid loyalty decision')
    return copy.deepcopy(raw)

def state(a,at=None):return validate_record(a.settings[KEY]) if KEY in a.settings else blank(at)
def save(a,d):a.settings={**a.settings,KEY:validate_record(d)}

def merge_record(old,new):
    old=validate_record(old) if old else blank(0);incoming=validate_record(new)
    # Never add balances or backdate an accumulation clock on import.
    old['accrued_at']=max(old['accrued_at'],incoming['accrued_at']);old['bank']={k:max(old['bank'][k],incoming['bank'][k]) for k in RESOURCES}
    used=set(old['assignments'].values())
    for k,v in incoming['assignments'].items():
        if k not in old['assignments'] and v not in used:old['assignments'][k]=v;used.add(v)
    for id,n in incoming['contacts'].items():
        if id not in old['contacts']:old['contacts'][id]=n;continue
        o=old['contacts'][id];o.update({k:max(o[k],n[k]) for k in ('trust','last_at','completed')});o['members']=list(dict.fromkeys(o['members']+n['members']))[:MAX_MEMBER_LINKS]
    for id,n in incoming['loyalty'].items():
        if id not in old['loyalty'] or old['loyalty'][id]['at']<n['at']:old['loyalty'][id]=n
    return validate_record(old)

def active_rows(db,a,ids=None):
    stmt=select(Character).where(Character.owner==a.id,Character.enemy==False,Character.archived==False,Character.deleted==False)
    if ids is not None:stmt=stmt.where(Character.id.in_(ids))
    return {c.id:c for c in db.scalars(stmt)}

def matching(row,dept):
    # Moderate expertise bonus. Origins, sex/gender and appearance are never read.
    profession=row.state.get('groups',{}).get('professional_background')
    return row.archetype in dept.get('classes',[]) or profession in dept.get('professions',[])

def accrue(db,a,d,at=None):
    """Clock-derived, bounded passive accumulation; no background tasks needed."""
    c=cfg();t=int(now() if at is None else at);last=d['accrued_at']
    if t<last:return d
    # No stockpiling unlimited time credit. Every elapsed interval is consumed,
    # even at cap or with an empty staff roster; partial interval retained.
    elapsed=(t-last)//c['interval'];d['accrued_at']=last+elapsed*c['interval']
    if not elapsed:return d
    workers=active_rows(db,a,list(d['assignments'].values()));depts=definitions('departments',c)
    for key,cid in d['assignments'].items():
        if cid not in workers:continue
        dept=depts[key];unit=2 if matching(workers[cid],dept) else 1
        resource=dept['resource'];d['bank'][resource]=min(c['bank_cap'],d['bank'][resource]+unit*min(elapsed,c['bank_cap']))
    return d

def trust(a,id):return state(a)['contacts'].get(id,{}).get('trust',0) if enabled() else 0

def professional_matches(row,focus):
    if not enabled():return False
    profession=row.state.get('groups',{}).get('professional_background');resource='support' if focus in ('protection','exposure') else focus
    return any(d['resource']==resource and profession in d.get('professions',[]) for d in definitions('departments').values())

def loyalty_bonus(a,rows,focus):
    if not enabled():return 0
    choices=definitions('loyalty_choices');d=state(a)['loyalty']
    return int(any(choices.get(d.get(row.id,{}).get('choice'),{}).get('focus')==focus for row in rows))

def spend_preparation(db,a,resource,value):
    if not value:return
    require_enabled();d=accrue(db,a,state(a));check(resource in RESOURCES and integer(value,1,3),'Invalid network preparation')
    if d['bank'][resource]<value:raise HTTPException(409,'Not enough network credits')
    d['bank'][resource]-=value;save(a,d)

def contact_view(c,d,at):
    p=d['contacts'].get(c['id'],{'trust':0,'last_at':0,'members':[],'completed':0});unlock=[]
    for offer in c['offers']:
        unlock.append({**offer,'available':p['trust']>=offer['trust'] and (not p['last_at'] or at-p['last_at']>=cfg()['contact_cooldown'])})
    return {**{k:c[k] for k in ('id','name','description','region','specialty')},**p,'offers':unlock,'next_at':p['last_at']+cfg()['contact_cooldown'] if p['last_at'] else 0}

def view(db,a,at=None):
    t=int(now() if at is None else at);d=accrue(db,a,state(a,t),t);c=cfg();rows=active_rows(db,a,list(d['assignments'].values()))
    return {'bank':d['bank'],'bank_cap':c['bank_cap'],'interval':c['interval'],'next_at':d['accrued_at']+c['interval'],
        'departments':[{**v,'agent':{'id':rows[d['assignments'][k]].id,'name':rows[d['assignments'][k]].name,'portrait':rows[d['assignments'][k]].portrait,'expertise':matching(rows[d['assignments'][k]],v)} if d['assignments'].get(k) in rows else None,'assigned_id':d['assignments'].get(k),'rate':(2 if matching(rows[d['assignments'][k]],v) else 1) if d['assignments'].get(k) in rows else 0} for k,v in definitions('departments',c).items()],
        'contacts':[contact_view(v,d,t) for v in c['contacts']],'trust_cap':c['trust_cap'],'loyalty_choices':c['loyalty_choices'],'loyalty':d['loyalty']}

@router.get('')
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    with gear_lock:
        db.refresh(a);d=accrue(db,a,state(a));save(a,d);db.commit();return view(db,a)

class Strict(BaseModel):model_config=ConfigDict(extra='forbid')
class Assignment(Strict):member:str|None=None

@router.put('/departments/{id}')
def assign(id:str,b:Assignment,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();depts=definitions('departments')
    if id not in depts:raise HTTPException(404,'Department unavailable')
    with gear_lock:
        db.refresh(a);d=accrue(db,a,state(a))
        if b.member is not None:
            if b.member not in active_rows(db,a,[b.member]):raise HTTPException(422,'Choose an available recruit')
            if b.member in d['assignments'].values() and d['assignments'].get(id)!=b.member:raise HTTPException(409,'Agent already has a network assignment')
            from .expeditions import assert_available
            from .farming import assert_available as farm_available
            assert_available(db,a,[b.member]);farm_available(db,a,[b.member])
            if d['assignments'].get(id)!=b.member:d['accrued_at']=int(now())
            d['assignments'][id]=b.member
        elif id in d['assignments']:
            del d['assignments'][id];d['accrued_at']=int(now())
        save(a,d);db.commit();return view(db,a)

class Brief(Strict):member:str;offer:str=Field(max_length=100)
@router.post('/contacts/{id}/brief')
def brief(id:str,b:Brief,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();contact=definitions('contacts').get(id)
    if not contact:raise HTTPException(404,'Unknown fictional contact')
    with gear_lock:
        db.refresh(a);t=int(now());d=accrue(db,a,state(a,t),t)
        if b.member not in active_rows(db,a,[b.member]):raise HTTPException(422,'Choose an available recruit')
        from .expeditions import assert_available
        from .farming import assert_available as farm_available
        assert_available(db,a,[b.member]);farm_available(db,a,[b.member])
        rec=d['contacts'].setdefault(id,{'trust':0,'last_at':0,'members':[],'completed':0})
        offer=next((x for x in contact['offers'] if x['id']==b.offer),None)
        if not offer or rec['trust']<offer['trust']:raise HTTPException(403,'More fictional trust is required')
        if rec['last_at'] and t-rec['last_at']<cfg()['contact_cooldown']:raise HTTPException(409,'This contact is resting; no penalty')
        rec['last_at']=t;rec['trust']=min(cfg()['trust_cap'],rec['trust']+1);rec['completed']=min(1000000,rec['completed']+1)
        if b.member not in rec['members']:rec['members']=([*rec['members'],b.member])[-MAX_MEMBER_LINKS:]
        # Authored bounded reward; no free currency/character equipment. Useful in the next operation.
        resource=offer['resource'];d['bank'][resource]=min(cfg()['bank_cap'],d['bank'][resource]+2)
        save(a,d);db.commit();return view(db,a)

class Loyalty(Strict):choice:str=Field(max_length=100)
@router.put('/loyalty/{id}')
def loyalty(id:str,b:Loyalty,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled()
    if b.choice not in definitions('loyalty_choices'):raise HTTPException(422,'Unknown narrative decision')
    with gear_lock:
        db.refresh(a)
        if id not in active_rows(db,a,[id]):raise HTTPException(404,'Choose an owned active agent')
        d=accrue(db,a,state(a));d['loyalty'][id]={'choice':b.choice,'at':int(now())};save(a,d);db.commit();return view(db,a)

@router.get('/character/{id}')
def agent_links(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();row=db.get(Character,id)
    if not row or row.owner!=a.id or row.enemy:raise HTTPException(404,'Agent not found')
    d=state(a);depts=definitions('departments');contacts=definitions('contacts')
    return {'assignments':[{'id':k,'name':depts[k]['name']} for k,v in d['assignments'].items() if v==id],
      'contacts':[{**{k:contacts[c][k] for k in ('id','name','region','specialty')},'trust':r['trust']} for c,r in d['contacts'].items() if id in r['members']],
      'loyalty_decision':definitions('loyalty_choices').get(d['loyalty'].get(id,{}).get('choice'))}

@router.get('/archive')
def archive(db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();d=state(a);from .groupings import group_fields
    chars=[];abilities=set();identities=set();regions=set();artifacts=[];vehicles=[];relations=0;events=[];bosses=set()
    for ch in db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False).order_by(Character.created.desc()).limit(500)):
        st=ch.state;fields=group_fields(st);abilities.update(st.get('abilities',{}).keys());regions.add(fields.get('groups',{}).get('origin_region',''))
        dossier=st.get('agent_dossier',{});known=dossier.get('cover_ids',dossier.get('unlocked_identities',[]));identities.update(v for v in known if isinstance(v,str))
        chars.append({'id':ch.id,'name':ch.name,'portrait':ch.portrait,'archetype':ch.archetype,'rank':ch.rank,'level':ch.level,'groups':fields.get('group_labels',{}),'archived':ch.archived,'codename':st.get('identity',{}).get('alias','')})
    for e in db.scalars(select(Entry).where(Entry.owner==a.id).limit(3000)):
        if e.kind=='gear':artifacts.append({'id':e.id,'name':e.name,'image':e.data.get('image')})
        elif e.kind=='expedition_vehicle':vehicles.append({'id':e.id,'name':e.name,'image':e.data.get('image')})
        elif e.kind=='relationship':relations+=1
    for b in db.scalars(select(Battle).where(Battle.owner==a.id,Battle.status=='complete').order_by(Battle.created.desc()).limit(250)):
        st=b.state;regions.add(st.get('background',''))
        if st.get('boss_id'):bosses.add(st['boss_id'])
        if len(events)<40:events.append({'id':b.id,'name':st.get('operation_path',{}).get('name') or st.get('boss',{}).get('name') or st.get('mission') or b.mode,'outcome':st.get('winner'),'scene':st.get('background')})
    from .operation_paths import progress_for_archive
    known_contacts=[contact_view(c,d,int(now())) for c in cfg()['contacts'] if c['id'] in d['contacts']]
    names={x['id']:x for x in read('abilities',[])};boss_names={x['id']:x for x in read('bosses',[])};covers={x['id']:x for x in read('combat_rules',{}).get('forms',[])};location_names={x['id']:x for x in read('operations',{}).get('locations',[])}
    def named(id,catalog):
        v=catalog.get(id,{})
        return {'id':id,'name':v.get('name',id.replace('_',' ').title())}
    return {'characters':chars,'organizations':read('factions',{}).get('reputation_factions') or list(read('factions',{}).get('factions',{}).values()),'known_antagonists':[named(id,boss_names) for id in sorted(bosses)],'identities':[named(id,covers) for id in sorted(identities)],'gadgets':artifacts[:250],'vehicles':vehicles[:100],
      'contacts':known_contacts,'locations':[named(id,location_names) for id in sorted(x for x in regions if x)],'operations':progress_for_archive(a),'abilities':[named(id,names) for id in sorted(abilities)],'shared_chronicle':events,'relationships':relations}
