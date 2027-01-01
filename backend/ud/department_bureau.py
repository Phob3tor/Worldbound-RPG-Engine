"""Optional internal office work orders and regulatory handbook.

Work orders are authored one-time milestones, not an idle reward loophole.
The established settlement wallet and assignments remain authoritative.
"""
from __future__ import annotations
import copy,hashlib
from collections import Counter
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select
from .auth import account
from .content import read
from .db import Account,Character,Entry,get_db,now
from .gear_rules import gear_lock,material_definitions,MATERIAL_CAP

router=APIRouter(prefix='/api/department-bureau')
KEY='department_bureau_state'
def cfg(data=None):return read('department_bureau',{}) if data is None else data.get('department_bureau',{})
def enabled():return cfg().get('enabled') is True
def require():
    if not enabled():raise HTTPException(404,'Department bureau is unavailable')
def rules(c=None):return {x['id']:x for x in (cfg() if c is None else c).get('work_orders',[])}
def need(ok,msg):
    if not ok:raise ValueError('Department bureau: '+msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def validate(data):
    c=cfg(data)
    if not c:return
    need(isinstance(c,dict) and set(c)=={'enabled','work_orders'} and type(c['enabled']) is bool,'invalid config')
    if not c['enabled']:return
    from .module_registry import keyed
    from .faction_rules import reputation_factions
    rooms={b['id']:b for b in data['settlement']['buildings']}
    depts=reputation_factions(data['factions'])
    materials={x['id'] for x in material_definitions(data.get('gear_rules',{}))}
    rows=keyed(c['work_orders'],'Work orders');need(1<=len(rows)<=100,'invalid order count')
    for o in rows.values():
        need(set(o)=={'id','name','description','room','department','level','workers','reward','reputation'},'unknown order fields')
        need(o['room'] in rooms and o['department'] in depts and isinstance(o['description'],str) and 1<=len(o['description'])<=1600,'invalid order reference')
        r=rooms[o['room']];need(integer(o['level'],1,r['max_level']) and integer(o['workers'],1,min(r['assignment_capacity'],(o['level']+1)//2)), 'impossible staffing requirement')
        rew=o['reward'];need(isinstance(rew,dict) and set(rew)=={'materials','training','promotion'} and all(integer(rew[k],0,100) for k in ('training','promotion')) and integer(o['reputation'],1,20),'invalid rewards')
        need(isinstance(rew['materials'],dict) and set(rew['materials'])<=materials and all(integer(v,1,100) for v in rew['materials'].values()),'invalid material reward')
def blank():return {'version':1,'completed':{}}
def validate_record(raw):
    need(enabled() and isinstance(raw,dict) and set(raw)==set(blank()) and raw['version']==1 and isinstance(raw['completed'],dict) and set(raw['completed'])<=set(rules()),'invalid work-order progress')
    need(all(integer(v,0,10**12) for v in raw['completed'].values()),'invalid completion time')
    return copy.deepcopy(raw)
def state(a):return validate_record(a.settings[KEY]) if KEY in a.settings else blank()
def merge_record(old,new):
    a=validate_record(old) if old else blank();b=validate_record(new)
    for k,v in b['completed'].items():a['completed'][k]=min(v,a['completed'].get(k,v))
    return validate_record(a)
def _staff(db,a,d,o):
    from .settlement import assigned_characters
    return assigned_characters(db,a,d['assignments'][o['room']])
def view(db,a):
    from . import settlement
    from .faction_rules import reputation_factions
    c=settlement.require();_,d=settlement.state(db,a,c,now());s=state(a)
    out=[];reputation=Counter()
    for id,o in rules().items():
        if id in s['completed']:reputation[o['department']]+=o['reputation']
        workers=_staff(db,a,d,o)
        out.append({**o,'complete':id in s['completed'],'completed_at':s['completed'].get(id),'ready':id not in s['completed'] and d['levels'][o['room']]>=o['level'] and len(workers)>=o['workers'],'room_level':d['levels'][o['room']],'staff':[{'id':w.id,'name':w.name} for w in workers]})
    return {'orders':out,'departments':[{'id':k,'name':v['name'],'reputation':reputation[k]} for k,v in reputation_factions().items()],'rooms':[{'id':b['id'],'name':b['name']} for b in c['buildings']]}
@router.get('')
def overview(db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:return view(db,a)
@router.post('/orders/{id}/complete')
def complete(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from . import settlement
    from .gear import _change_materials,materials_balance
    from .arena import lock
    require();o=rules().get(id)
    if not o:raise HTTPException(404,'Unknown work order')
    with lock,gear_lock:
        db.refresh(a);s=state(a)
        if id in s['completed']:return view(db,a)
        _,d=settlement.state(db,a,settlement.require(),now());staff=_staff(db,a,d,o)
        if d['levels'][o['room']]<o['level'] or len(staff)<o['workers']:raise HTTPException(409,'Work order requirements are not met')
        balance=materials_balance(db,a.id);r=o['reward']
        if any(balance.get(k,0)+v>MATERIAL_CAP for k,v in r['materials'].items()):raise HTTPException(409,'Make room in the material wallet first')
        _change_materials(db,a,r['materials']);a.training+=r['training'];a.points+=r['promotion']
        from .career_identity import record_service
        for worker in staff:
            st=copy.deepcopy(worker.state)
            if record_service(st,kind='work_order'):worker.state=st
        from .relationships import record_battle
        event_id='work_order:'+hashlib.sha256(id.encode()).hexdigest()[:32]
        record_battle(db,a,{'status':'complete','mode':'work_order','winner':'A','original_a':[{'id':w.id} for w in staff],'round':0,'background':o['room']},event_id)
        s['completed'][id]=int(now());a.settings={**a.settings,KEY:validate_record(s)}
        db.commit();return view(db,a)
@router.get('/handbook')
def handbook(db=Depends(get_db),a:Account=Depends(account)):
    """Actual catalogue and profile evidence; future policies unlock by played paths."""
    require();from . import compendium,operation_paths
    from .faction_rules import reputation_factions
    from .quests import _journal
    chars=list(db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False)))
    known=compendium.achievement_metrics(db,a,chars);progress=operation_paths.state(a)['records']
    wins=sum(r.get('wins',0)>0 for r in progress.values())
    def named(rows):
        if isinstance(rows,dict):
            return [{'id':k,'name':v.get('name',k.replace('_',' ').title()) if isinstance(v,dict) else str(v),**(v if isinstance(v,dict) else {})} for k,v in rows.items()]
        return [v for v in rows if isinstance(v,dict) and 'id' in v]
    battle_cfg=read('combat_rules',{})
    bureaucracy=battle_cfg.get('processes',{})
    forms=('_forms','forms','applications')
    sections={
        'departments':named(reputation_factions()),'classes':named(read('classes',[])),
        'characters':[{'id':c.id,'name':c.name,'portrait':c.portrait,'description':c.archetype.replace('_',' ').title()} for c in chars],
        'official_titles':named(read('career_identity',{}).get('career_stages',[])),
        'equipment':named(read('gear_rules',{}).get('sets',{}))+[{'id':x.id,'name':x.name,'description':x.data.get('description',''), 'portrait':x.data.get('image')} for x in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='gear'))],
        'regulations':named(battle_cfg.get('encounter',{}).get('rules',[]))+named(bureaucracy.get('workload_thresholds',[])),
        'forms':named(next((bureaucracy[x] for x in forms if x in bureaucracy),[])),
        'opponents':named(read('bosses',[])),
        'approvals':named(bureaucracy.get('jurisdictions',[])),
        'regions':[{'id':k,'name':k.replace('_',' ').title(),'description':str(v)[:450]} for k,v in read('prompts',{}).get('catalog',{}).get('scenes',{}).items()],
        'achievements':named(read('world_rules',{}).get('quests',{}).get('achievements',[]))+compendium.milestone_definitions(),
        'completed_challenges':[x for x in operation_paths.progress_for_archive(a) if x['progress']['wins']],
    }
    # Mechanics are revealed in tiers of unique successful route clear, never
    # hidden from active combat tooltips (the handbook is a separate collection).
    for key in ('regulations','forms','approvals'):
        for i,x in enumerate(sections[key]):
            if i>=4+2*wins:sections[key][i]={'id':x['id'],'name':'Undiscovered regulation','locked':True,'description':'Complete more unique administrative challenges.'}
    _,j=_journal(db,a.id);claimed=set(j.get('achievements_claimed',[]))
    for x in sections['achievements']:x['claimed']=x['id'] in claimed
    return {'sections':sections,'collection':known,'completed_challenges':wins,'work_orders':len(state(a)['completed'])}
