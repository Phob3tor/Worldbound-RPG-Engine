"""Optional configurable regional progression and civilian support.

This is an abstract fictional RPG economy, not a reconstruction, map of real
operations, or set of procedures. No person, casualty or persecution is a
countable resource. Every humanitarian/community completion is a one-time event.
"""
from __future__ import annotations
import copy,hashlib,math,re
from collections import Counter
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select
from .auth import account
from .db import Account,Character,get_db,now
from .content import read
from .gear_rules import gear_lock,material_definitions,MATERIAL_CAP

router=APIRouter(prefix='/api/regional-campaign')
KEY='regional_campaign_state'
METRICS=('presence','support','stability','network','pressure')
ID=re.compile(r'^[a-zA-Z0-9_-]{1,100}$')
def cfg(data=None):return read('regional_campaign',{}) if data is None else data.get('regional_campaign',{})
def enabled():return cfg().get('enabled') is True
def need(ok,msg):
    if not ok:raise ValueError('Regional campaign: '+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def ident(x):return isinstance(x,str) and bool(ID.fullmatch(x))
def txt(x,n):return isinstance(x,str) and 1<=len(x)<=n
def defs(c=None):return {x['id']:x for x in (cfg() if c is None else c).get('regions',[])}
def task_defs(c=None):return {x['id']:(r['id'],x) for r in defs(c).values() for x in r['tasks']}
def missions(data=None):
    raw=read('campaign',[]) if data is None else data.get('campaign',[])
    return {m['id']:m for ch in raw for m in ch.get('missions',[])}
def effect_ok(v):return isinstance(v,dict) and set(v)==set(METRICS) and all(integer(v[k],0,30) for k in METRICS[:-1]) and integer(v['pressure'],-30,0) and any(v.values())
def validate(data):
    from .module_registry import keyed
    from .faction_rules import reputation_factions
    c=cfg(data)
    if not c:return
    need(isinstance(c,dict) and set(c)=={'enabled','name','regions','campaign_effect','humanitarian_effect','income_interval_hours'} and type(c['enabled']) is bool,'invalid config')
    if not c['enabled']:return
    need(txt(c['name'],100) and integer(c['income_interval_hours'],12,168) and effect_ok(c['campaign_effect']) and effect_ok(c['humanitarian_effect']),'invalid progression constants')
    rooms={x['id']:x for x in data.get('settlement',{}).get('buildings',[])};materials={x['id'] for x in material_definitions(data.get('gear_rules',{}))};scenes=set(data.get('prompts',{}).get('catalog',{}).get('scenes',{}));factions=reputation_factions(data['factions'])
    rs=keyed(c['regions'],'Regional campaign regions');need(len(rs)<=50,'too many regions')
    seen=set();all_tasks=set();positions=set()
    for r in rs.values():
        need(set(r)=={'id','name','description','scenes','position','prerequisites','unlock_threshold','network','tasks','income','income_threshold','recruit_threshold'} and txt(r['description'],1200),'invalid region record')
        need(isinstance(r['position'],list) and len(r['position'])==2 and all(type(n) in (float,int) and math.isfinite(n) and .05<=n<=.95 for n in r['position']) and tuple(r['position']) not in positions,'invalid abstract map coordinates');positions.add(tuple(r['position']))
        need(isinstance(r['scenes'],list) and r['scenes'] and len(set(r['scenes']))==len(r['scenes']) and set(r['scenes'])<=scenes and not set(r['scenes'])&seen,'duplicate/unknown scene');seen.update(r['scenes'])
        need(isinstance(r['prerequisites'],list) and set(r['prerequisites'])<=set(rs) and r['id'] not in r['prerequisites'] and integer(r['unlock_threshold'],0,100) and r['network'] in factions,'invalid region access')
        need(integer(r['income_threshold'],1,100) and integer(r['recruit_threshold'],1,100) and isinstance(r['income'],dict) and set(r['income'])<=materials and all(integer(v,1,10) for v in r['income'].values()),'invalid stable income')
        tasks=keyed(r['tasks'],'Regional support tasks');need(len(tasks)<=20 and not all_tasks&set(tasks),'too many/duplicate regional tasks');all_tasks.update(tasks)
        for t in tasks.values():
            need(set(t)=={'id','name','description','facility','level','workers','cost','effect','humanitarian','reward','requires'} and txt(t['description'],1200) and effect_ok(t['effect']) and type(t['humanitarian']) is bool,'invalid task')
            need(t['facility'] in rooms and integer(t['level'],1,rooms[t['facility']]['max_level']) and integer(t['workers'],1,min(rooms[t['facility']]['assignment_capacity'],(t['level']+1)//2)),'impossible staffing')
            need(isinstance(t['cost'],dict) and set(t['cost'])<=materials and all(integer(n,1,100) for n in t['cost'].values()),'invalid task material costs')
            need(isinstance(t['reward'],dict) and set(t['reward'])=={'training','promotion','xp','reputation'} and all(integer(t['reward'][k],0,200 if k=='xp' else 20) for k in t['reward']) and t['reward']['reputation']<=10,'invalid reward')
            need(isinstance(t['requires'],list) and set(t['requires'])<=set(tasks) and t['id'] not in t['requires'],'invalid prerequisite task')
        reached=set()
        for _ in tasks:
            reached.update(k for k,t in tasks.items() if set(t['requires'])<=reached)
        need(len(reached)==len(tasks),'cyclic tasks')
        # Verify that a purely noncombat completion can reach all thresholds.
        m=initial_metrics()
        for t in tasks.values():apply_effect(m,t['effect'])
        need(liberation(m)>=max(r['income_threshold'],r['recruit_threshold'],max([x['unlock_threshold'] for x in rs.values() if r['id'] in x['prerequisites']]+[0])),'noncombat path cannot reach a gate')
    reached=set()
    for _ in rs:
        reached.update(k for k,r in rs.items() if set(r['prerequisites'])<=reached)
    need(reached==set(rs),'cyclic regions')
    need(len(all_tasks)<=500,'catalog cap')
def require():
    if not enabled():raise HTTPException(404,'Regional campaign unavailable')
def blank():return {'version':1,'tasks':{},'missions':{},'last_income':{},'recruit_claimed':[]}
def validate_record(raw):
    need(enabled() and isinstance(raw,dict) and set(raw)==set(blank()) and raw['version']==1,'invalid profile record')
    for key,allowed in (('tasks',set(task_defs())),('missions',set(missions())),('last_income',set(defs()))):
        m=raw[key];need(isinstance(m,dict) and set(m)<=allowed and all(integer(v,0,10**12) for v in m.values()),'invalid completion receipt')
    a=raw['recruit_claimed'];need(isinstance(a,list) and len(set(a))==len(a) and set(a)<=set(defs()),'invalid recruitment receipts')
    mmap=all_metrics(raw);rs=defs();ts=task_defs();
    for id in raw['tasks']:
        rid,t=ts[id];need(set(t['requires'])<=set(raw['tasks']) and unlocked(raw,rs[rid],mmap),'invalid task prerequisites')
    # Derived milestones cannot be claimed before authored thresholds.
    for id in set(raw['last_income'])|set(a):
        m=mmap[id];r=rs[id];need(unlocked(raw,r,mmap) and liberation(m)>=(r['income_threshold'] if id in raw['last_income'] else 0) and liberation(m)>=(r['recruit_threshold'] if id in a else 0),'invalid regional unlock claim')
    return copy.deepcopy(raw)
def state(a):return validate_record(a.settings[KEY]) if KEY in a.settings else blank()
def save(a,d):a.settings={**a.settings,KEY:validate_record(d)}
def merge_record(old,new):
    a=validate_record(old) if old else blank();b=validate_record(new)
    for k in ('tasks','missions'):
        for id,t in b[k].items():a[k][id]=min(t,a[k].get(id,t))
    for id,t in b['last_income'].items():a['last_income'][id]=max(t,a['last_income'].get(id,0))
    a['recruit_claimed']=sorted(set(a['recruit_claimed'])|set(b['recruit_claimed']))
    return validate_record(a)
def initial_metrics():return {'presence':0,'support':0,'stability':0,'network':0,'pressure':100}
def apply_effect(m,e):
    for k in METRICS:m[k]=max(0,min(100,m[k]+e[k]))
def liberation(m):return round((sum(m[k] for k in METRICS[:-1])+100-m['pressure'])/5)
def region_for_scene(scene):return next((r['id'] for r in defs().values() if scene in r['scenes']),None)
def all_metrics(d):
    c=cfg();regions=defs(c);m={id:initial_metrics() for id in regions}
    scenes={scene:id for id,r in regions.items() for scene in r['scenes']}
    for id,r in regions.items():
        for t in r['tasks']:
            if t['id'] in d['tasks']:apply_effect(m[id],t['effect'])
    table=missions()
    for k in d['missions']:
        row=table.get(k,{});id=scenes.get(row.get('background') or row.get('scene'))
        if id in m:apply_effect(m[id],c['humanitarian_effect'] if row.get('conditions',{}).get('humanitarian') else c['campaign_effect'])
    return m
def metrics(d,id):return all_metrics(d)[id]
def unlocked(d,r,mmap=None):
    if not r['prerequisites']:return True
    m=all_metrics(d) if mmap is None else mmap
    return all(liberation(m[k])>=r['unlock_threshold'] for k in r['prerequisites'])
def staff(db,a,d,t):
    from .settlement import assigned_characters
    return assigned_characters(db,a,d['assignments'][t['facility']])
def view(db,a):
    from . import settlement
    from .gear import materials_balance
    from .faction_rules import reputation_factions
    d=state(a);_,s=settlement.state(db,a,settlement.require(),now());balance=materials_balance(db,a.id);out=[];staff_cache={}
    for t in (t for r in defs().values() for t in r['tasks']):
        if t['facility'] not in staff_cache:staff_cache[t['facility']]=staff(db,a,s,t)
    mmap=all_metrics(d);scene_to_region={scene:id for id,r in defs().items() for scene in r['scenes']};table=missions();counts=Counter(scene_to_region.get(table[k].get('background') or table[k].get('scene')) for k in d['missions'] if k in table)
    for id,r in defs().items():
        m=mmap[id];lib=liberation(m);opened=unlocked(d,r,mmap);rows=[]
        for t in r['tasks']:
            workers=staff_cache[t['facility']];enough=s['levels'][t['facility']]>=t['level'] and len(workers)>=t['workers'];prereq=all(k in d['tasks'] for k in t['requires'])
            rows.append({**t,'complete':t['id'] in d['tasks'],'ready':bool(opened and enough and prereq and t['id'] not in d['tasks'] and all(balance.get(k,0)>=n for k,n in t['cost'].items())),'facility_level':s['levels'][t['facility']],'staff':[{'id':w.id,'name':w.name,'level':w.level} for w in workers],'prerequisites_met':prereq,'materials_available':{k:balance.get(k,0) for k in t['cost']}})
        last=d['last_income'].get(id,0);threshold=cfg()['income_interval_hours']*3600;ready=opened and lib>=r['income_threshold'] and (not last or now()-last>=threshold)
        out.append({**r,'network_name':reputation_factions()[r['network']]['name'],'metrics':{**m,'liberation':lib},'unlocked':opened,'tasks':rows,'income_ready':ready,'income_next':last+threshold if last else 0,'recruit_ready':opened and lib>=r['recruit_threshold'] and id not in d['recruit_claimed'],'recruit_claimed':id in d['recruit_claimed'],'mission_count':counts[id]})
    return {'name':cfg()['name'],'regions':out,'facilities':[{'id':x['id'],'name':x['name']} for x in settlement.require()['buildings']],'completed_tasks':len(d['tasks']),'completed_missions':len(d['missions']),'income_interval_hours':cfg()['income_interval_hours']}
@router.get('')
def overview(db=Depends(get_db),a:Account=Depends(account)):
    require();return view(db,a)
@router.post('/tasks/{id}/complete')
def complete(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require();found=task_defs().get(id)
    if not found:raise HTTPException(404,'Unknown regional support task')
    rid,t=found;r=defs()[rid]
    from . import settlement
    from .gear import materials_balance,_change_materials
    from .arena import lock
    from .rpg import add_xp
    from .relationships import record_battle
    with lock,gear_lock:
        db.refresh(a);d=state(a)
        if id in d['tasks']:return view(db,a)
        if not unlocked(d,r) or not all(k in d['tasks'] for k in t['requires']):raise HTTPException(409,'Complete preceding community milestones first')
        _,s=settlement.state(db,a,settlement.require(),now());workers=staff(db,a,s,t)
        if s['levels'][t['facility']]<t['level'] or len(workers)<t['workers']:raise HTTPException(409,'Assign staff to the required facility')
        balance=materials_balance(db,a.id)
        if any(balance.get(k,0)<n for k,n in t['cost'].items()):raise HTTPException(409,'Collect the required materials first')
        _change_materials(db,a,{k:-n for k,n in t['cost'].items()});rew=t['reward'];a.points+=rew['promotion'];a.training+=rew['training']
        event='regional:'+hashlib.sha256(id.encode()).hexdigest()[:32]
        from .personal_background import record_milestone
        for worker in workers:
            st=copy.deepcopy(worker.state);add_xp(st,rew['xp']);worker.level=st['level']
            record_milestone(st,'humanitarian_service' if t['humanitarian'] else 'support_assignment',event,t['name']);worker.state=st
        if len(workers)>1:record_battle(db,a,{'status':'complete','mode':'regional_support','winner':'A','original_a':[{'id':w.id} for w in workers],'round':0,'background':rid},event)
        from .factions import grant_regional_award
        grant_regional_award(db,a,r['network'],rew['reputation'])
        d['tasks'][id]=int(now());save(a,d);db.commit();return view(db,a)
@router.post('/regions/{id}/collect')
def collect(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .gear import materials_balance,_change_materials
    require();r=defs().get(id)
    if not r:raise HTTPException(404,'Unknown region')
    with gear_lock:
        db.refresh(a);d=state(a);clock=int(now());last=d['last_income'].get(id,0)
        if not unlocked(d,r) or liberation(metrics(d,id))<r['income_threshold']:raise HTTPException(409,'Regional infrastructure not yet stable')
        if last and clock-last<cfg()['income_interval_hours']*3600:raise HTTPException(409,'Regional resources have already been collected')
        balance=materials_balance(db,a.id)
        if any(balance.get(k,0)+n>MATERIAL_CAP for k,n in r['income'].items()):raise HTTPException(409,'Make room in the material wallet first')
        _change_materials(db,a,r['income']);d['last_income'][id]=clock;save(a,d);db.commit();return view(db,a)
@router.post('/regions/{id}/recruit')
def recruit(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require();r=defs().get(id)
    if not r:raise HTTPException(404,'Unknown region')
    with gear_lock:
        db.refresh(a);d=state(a)
        if id in d['recruit_claimed']:return view(db,a)
        if not unlocked(d,r) or liberation(metrics(d,id))<r['recruit_threshold']:raise HTTPException(409,'Regional recruitment not yet available')
        from .progression import balances,is_progression,TOKENS,CAP
        if is_progression(a):
            k=read('progression').get('starter_token',TOKENS[0]);b=balances(a);b[k]=min(CAP,b[k]+1);a.recruit_tokens=b
        # Sandbox already has unrestricted recruitment; retain unlock receipt.
        d['recruit_claimed']=sorted(set(d['recruit_claimed'])|{id});save(a,d);db.commit();return view(db,a)
def on_campaign_result(db,a,s,battle_id):
    """Called only by authoritative final arena settlement. No rewards on retry."""
    if not enabled() or s.get('mode')!='campaign' or s.get('winner')!='A' or s.get('status')!='complete' or s.get('humanitarian_repeat') or s.get('rewards',{}).get('practice'):return None
    id=s.get('mission');m=missions().get(id)
    if not m:return None
    rid=region_for_scene(m.get('background') or m.get('scene'))
    if not rid:return None
    d=state(a)
    if id in d['missions']:return None
    # Canonical campaign may be played before the separate regional node
    # opens. Record the single evidence now; later opening reveals progress.
    before=metrics(d,rid);d['missions'][id]=int(now());save(a,d);after=metrics(d,rid)
    humanitarian=bool(m.get('conditions',{}).get('humanitarian'))
    if humanitarian:
        from .personal_background import record_milestone
        ids=[x.get('id') for x in s.get('original_a',[]) if x.get('id')]
        for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids),Character.enemy==False,Character.deleted==False)):
            st=copy.deepcopy(c.state)
            if record_milestone(st,'humanitarian_service','regional_mission:'+id,m['name']):c.state=st
    return {'region':rid,'mission':id,'humanitarian':humanitarian,'before':{**before,'liberation':liberation(before)},'after':{**after,'liberation':liberation(after)}}
