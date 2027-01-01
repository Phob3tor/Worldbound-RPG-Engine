"""Authored, finite multi-phase RPG operations using normal saved battles.

Noncombat choices are bounded abstract statistics, never real-world procedures.
Only the authoritative engine resolves tactical/negotiation phases. Progress and
first-clear payouts use account-scoped transactions and ordinary battle rows.
"""
from __future__ import annotations
import copy,hashlib,random,re
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Battle,get_db,now,uid
from .content import read,ranks,classes
from .gear_rules import gear_lock

router=APIRouter(prefix='/api/operation-paths')
KEY='operation_paths_state';MODES=('classified','counterintelligence','high_society','black_file');TYPES=('briefing','preparation','exploration','social','analysis','tactical','negotiation','debriefing')
BATTLE_TYPES={'tactical','negotiation'};FOCI=('intel','influence','exposure','protection');MAX_STAGES=8;MAX_VISITS=1000000;ID=re.compile(r'^[a-zA-Z0-9_-]{1,100}$')
FOCUS_TAGS={'intel':{'technical','pressure','analysis','support'},'influence':{'social','diplomatic','support'},'exposure':{'disruptive','precision','controller'},'protection':{'tank','healer','impact','defense'}}
FALLBACK=[{'id':'intel','name':'Resolve the abstract information challenge','description':'The party accumulates a bounded game information score.','focus':'intel'},
 {'id':'influence','name':'Reach a fictional agreement','description':'The party accumulates a bounded game influence score.','focus':'influence'},
 {'id':'exposure','name':'Reduce the attention meter','description':'The party lowers its abstract attention score.','focus':'exposure'},
 {'id':'protection','name':'Prepare a defensive bonus','description':'The party receives a temporary game protection credit.','focus':'protection'}]

def cfg(data=None):return read('operations',{}) if data is None else data.get('operations',{})
def enabled():return cfg().get('enabled') is True
def mode_defs(c=None):return (cfg() if c is None else c).get('modes') or [{'id':k,'name':v} for k,v in zip(MODES,('Classified Operations','Counterintelligence','High Society','The Black File'))]
def process_enabled(c=None):return bool((cfg() if c is None else c).get('process_routes'))
def debate_enabled(c=None):return bool((cfg() if c is None else c).get('debate_routes'))
def require_enabled():
    if not enabled():raise HTTPException(404,'Operations unavailable in this world')
def check(ok,msg):
    if not ok:raise ValueError(msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def string(x,n):return isinstance(x,str) and 1<=len(x)<=n
def ident(v):return isinstance(v,str) and bool(ID.fullmatch(v))
def definitions(c=None):return {x['id']:x for x in (cfg() if c is None else c).get('operations',[])}

def validate(data):
    c=cfg(data)
    if not c:return
    from .module_registry import keyed
    check(isinstance(c,dict) and set(c)<={'enabled','locations','operations','modes','process_routes','debate_routes'},'Unknown operation path fields')
    check(type(c.get('enabled')) is bool,'Invalid operation switch')
    if not c['enabled']:return
    from . import operations as combat_ops
    scenes=set(data.get('prompts',{}).get('catalog',{}).get('scenes',{}));ranks_= {x['rank']:x for x in data.get('rarity',[])}
    boss={x['id'] for x in data.get('bosses',[])};class_ids={x['id'] for x in data.get('classes',[])};professions={m['id'] for g in data.get('groupings',[]) if g['id']=='professional_background' for m in g['members']}
    network=data.get('agent_network',{});contacts={x['id'] for x in network.get('contacts',[])}
    locations=keyed(c['locations'],'Operation locations');ops=keyed(c['operations'],'Operations')
    modes=keyed(mode_defs(c),'Operation modes');check(1<=len(modes)<=12 and all(set(x)=={'id','name'} for x in modes.values()),'Invalid operation modes')
    check(type(c.get('process_routes',False)) is bool and (not process_enabled(c) or bool(data.get('combat_rules',{}).get('processes'))),'Invalid process capabilities')
    check(type(c.get('debate_routes',False)) is bool and (not debate_enabled(c) or bool(data.get('combat_rules',{}).get('debate'))) and not (debate_enabled(c) and process_enabled(c)),'Invalid debate capabilities')
    check(len(locations)<=100 and len(ops)<=100,'Operation catalog too large')
    for r in locations.values():check(r['id'] in scenes and string(r.get('description'),1600),'Invalid operation location')
    for o in ops.values():
        check(set(o)<={'id','name','description','mode','scene','rank','level','size','stages','reward','unlock','contact','difficulty','team_max','escalation','process_initial'},'Unknown operation fields')
        check(o['mode'] in modes and o['scene'] in scenes and string(o.get('description'),1600) and o.get('difficulty','normal') in ('easy','normal','hard','expert'),'Invalid operation metadata')
        check(type(o['rank']) is int and o['rank'] in ranks_ and integer(o['level'],1,ranks_[o['rank']]['max_level']) and integer(o['size'],1,5),'Invalid opponent parameters')
        check(integer(o.get('team_max',5),1,5) and integer(o.get('escalation',0),0,3),'Invalid team limit or escalation')
        if 'process_initial' in o:
            check(process_enabled(c) and check_process(o['process_initial']),'Invalid initial administration')
            from . import processes
            processes.validate_setup({'initial':{'A':o['process_initial']}},data['combat_rules']['processes'])
        check(not o.get('unlock') or o['unlock'] in ops and o['unlock']!=o['id'],'Invalid operation unlock')
        if o.get('contact'):
            x=o['contact'];check(isinstance(x,dict) and set(x)=={'id','trust'} and x['id'] in contacts and integer(x['trust'],1,network.get('trust_cap',5)),'Invalid contact gate')
        reward=o.get('reward');check(isinstance(reward,dict) and set(reward)=={'promotion','training'} and all(integer(v,0,500) for v in reward.values()),'Invalid operation reward')
        stages=o['stages'];check(isinstance(stages,list) and 2<=len(stages)<=MAX_STAGES and any(x.get('type') in BATTLE_TYPES for x in stages),'Operations require bounded phases and at least one encounter')
        for s in stages:
            check(set(s)<={'type','name','description','scene','boss','objectives','objective','logic','allow_defeat','choices','rank','level','size','round_limit','process_setup','rules','debate_setup'},'Unknown operation stage fields')
            check(s.get('type') in TYPES and s.get('scene') in scenes and string(s.get('name'),160) and string(s.get('description'),1600),'Invalid operation stage')
            check(not s.get('boss') or s['boss'] in boss and s['type']=='tactical','Invalid operation boss')
            rank=s.get('rank',o['rank']);check(rank in ranks_ and integer(s.get('level',o['level']),1,ranks_[rank]['max_level']) and integer(s.get('size',o['size']),1,5) and integer(s.get('round_limit',40),1,100),'Invalid stage opponent parameters')
            if 'debate_setup' in s:
                check(debate_enabled(c) and s['type']=='tactical','Invalid debate phase')
                from . import debate
                debate.validate_setup(s['debate_setup'],data.get('combat_rules',{}).get('debate',{}))
            elif debate_enabled(c) and s['type'] in BATTLE_TYPES:raise ValueError('Debate route requires authored debate setup')
            if 'rules' in s:check(s['type'] in BATTLE_TYPES and isinstance(s['rules'],list) and len(set(s['rules']))==len(s['rules']) and len(s['rules'])<=data.get('combat_rules',{}).get('encounter',{}).get('max_active',3) and set(s['rules'])<={x['id'] for x in data.get('combat_rules',{}).get('encounter',{}).get('rules',[])},'Invalid phase regulation')
            if 'process_setup' in s:
                check(process_enabled(c) and s['type'] in BATTLE_TYPES and check_process(s['process_setup']),'Invalid phase administration')
                from . import processes
                processes.validate_setup({'initial':{'A':s['process_setup']}},data['combat_rules']['processes'])
            if s['type'] in BATTLE_TYPES:
                setup=setup_for(s,{'intel':0,'influence':0,'exposure':0,'support':0},data.get('combat_rules',{}).get('operations',{}))
                # The combat agent validates the actual authored objectives too.
                combat_ops.validate_setup(setup,o.get('team_max',5),config=data.get('combat_rules',{}).get('operations',{}),enemy_size=s.get('size',o['size']),round_limit=s.get('round_limit',40),process_config=data.get('combat_rules',{}).get('processes',{}),debate_config=data.get('combat_rules',{}).get('debate',{}))
            else:
                choices=keyed(s.get('choices') or FALLBACK,'Operation choices');check(len(choices)<=6,'Too many phase options')
                for x in choices.values():
                    check(set(x)<={'id','name','description','focus','classes','professions'} and x.get('focus') in FOCI and string(x.get('description'),1600),'Invalid phase option')
                    check(set(x.get('classes',[]))<=class_ids and set(x.get('professions',[]))<=professions,'Unknown choice expertise')
        seen=set();cur=o
        while cur.get('unlock'):
            check(cur['id'] not in seen,'Cyclic operation progression');seen.add(cur['id']);cur=ops[cur['unlock']]

def blank():return {'version':1,'records':{}}
def empty_progress():return {'visits':0,'wins':0,'best_stage':0,'active':None,'last':None}
def check_process(p):return isinstance(p,dict) and set(p)=={'workload','karma','approval'} and integer(p['workload'],0,100) and integer(p['karma'],-10,10) and integer(p['approval'],0,20)
def check_pools(p):return isinstance(p,dict) and (not process_enabled() and not debate_enabled() and set(p)=={'intel','influence','exposure','support'} or process_enabled() and set(p)=={'intel','influence','exposure','support','process'} and check_process(p['process']) or debate_enabled() and set(p)=={'intel','influence','exposure','support','debate'} and isinstance(p['debate'],dict) and set(p['debate'])=={'audience','shared'} and all(integer(v,0,20) for v in p['debate'].values())) and integer(p['intel'],0,20) and integer(p['influence'],0,20) and integer(p['exposure'],0,100) and integer(p['support'],0,6)
def validate_history(h,count):
    check(isinstance(h,list) and len(h)<=count,'Invalid operation history')
    for i,x in enumerate(h):check(isinstance(x,dict) and set(x)=={'stage','name','type','choice','success','pools'} and x['stage']==i and string(x['name'],160) and x['type'] in TYPES and string(x['choice'],160) and type(x['success']) is bool and check_pools(x['pools']),'Invalid operation result')

def validate_record(raw):
    check(enabled() and isinstance(raw,dict) and set(raw)==set(blank()) and raw['version']==1 and isinstance(raw['records'],dict) and set(raw['records'])<=set(definitions()),'Invalid operation progress')
    for id,p in raw['records'].items():
        n=len(definitions()[id]['stages']);check(isinstance(p,dict) and set(p)==set(empty_progress()) and integer(p['visits'],0,MAX_VISITS) and integer(p['wins'],0,p['visits']) and integer(p['best_stage'],0,n),'Invalid route progress')
        if p['active'] is not None:
            a=p['active'];check(isinstance(a,dict) and set(a)-{'custom_game_rules'}=={'visit','seed','index','revision','members','control','pools','battle','history'},'Invalid active route')
            check(integer(a['visit'],1,p['visits']) and integer(a['seed'],0,2147483647) and integer(a['index'],0,n-1) and integer(a['revision'],0,1000) and check_pools(a['pools']) and (a['battle'] is None or ident(a['battle'])),'Invalid route snapshot')
            check(a['control'] in ('A','auto') and isinstance(a['members'],list) and 1<=len(a['members'])<=definitions()[id].get('team_max',5) and len(set(a['members']))==len(a['members']) and all(ident(v) for v in a['members']),'Invalid route team')
            if 'custom_game_rules' in a:
                from .custom_combat_rules import validate_snapshot
                validate_snapshot(a['custom_game_rules'])
            validate_history(a['history'],n);check(len(a['history'])==a['index'],'Incomplete phase history')
        if p['last'] is not None:
            l=p['last'];check(isinstance(l,dict) and set(l)-{'custom_game_rules'}=={'visit','won','history','reward','at'} and integer(l['visit'],1,p['visits']) and type(l['won']) is bool and integer(l['at'],0,10**12) and isinstance(l['reward'],dict) and set(l['reward'])=={'promotion','training'} and all(integer(v,0,50000 if l.get('custom_game_rules') else 500) for v in l['reward'].values()),'Invalid final route record');validate_history(l['history'],n)
            if 'custom_game_rules' in l:
                from .custom_combat_rules import validate_snapshot
                validate_snapshot(l['custom_game_rules'])
    return copy.deepcopy(raw)

def state(a):return validate_record(a.settings[KEY]) if KEY in a.settings else blank()
def save(a,d):a.settings={**a.settings,KEY:validate_record(d)}

def merge_record(old,new):
    old=validate_record(old) if old else blank();new=validate_record(new)
    for id,p in new['records'].items():
        dst=old['records'].setdefault(id,empty_progress())
        for k in ('visits','wins','best_stage'):dst[k]=max(dst[k],p[k])
        if p['last'] and (not dst['last'] or p['last']['at']>dst['last']['at']):dst['last']=p['last']
        # Portable imports intentionally do not restore active battles.
    return validate_record(old)

def seed_for(id,visit):return int.from_bytes(hashlib.sha256(f'{id}:{visit}'.encode()).digest()[:4],'big')%2147483648

def start_pools(o=None):
    p={'intel':2,'influence':2,'exposure':10,'support':0}
    if debate_enabled():p['debate']={'audience':2,'shared':0}
    if process_enabled():p['process']=copy.deepcopy((o or {}).get('process_initial',{'workload':20,'karma':0,'approval':10}))
    return p
def setup_for(stage,pools,config=None):
    config=read('combat_rules',{}).get('operations',{}) if config is None else config
    objectives=stage.get('objectives') or ([stage['objective']] if stage.get('objective') else [])
    kinds={x.get('kind') for x in objectives};mission='negotiation' if stage['type']=='negotiation' else 'protection' if 'protect' in kinds else 'technical' if 'solve_technical' in kinds else 'information' if kinds.intersection({'intel_at_least','link_information','reveal_information'}) else 'reconnaissance' if 'exposure_at_most' in kinds else 'combat'
    return {'objectives':copy.deepcopy(objectives),'logic':stage.get('logic','any'),'allow_defeat':stage.get('allow_defeat',True),'negotiation':stage['type']=='negotiation','mission_type':mission,
      'initial':{'A':{k:min(pools[k],100 if k=='exposure' else config.get('team_'+k+'_max',20)) for k in ('intel','influence','exposure')}}}

def unlock_reason(o,r,a):
    if o.get('unlock') and not r['records'].get(o['unlock'],{}).get('wins'):return 'Complete the preceding operation'
    if o.get('contact'):
        from .agent_network import trust
        p=o['contact']
        if trust(a,p['id'])<p['trust']:return 'More contact trust required'
    return ''

def progress_for_archive(a):
    if not enabled():return []
    r=state(a);return [{'id':id,'name':o['name'],'mode':o['mode'],'progress':{k:v for k,v in r['records'].get(id,empty_progress()).items() if k!='active'}} for id,o in definitions().items()]

def view(db,a):
    r=state(a);ops=[]
    for id,o in definitions().items():
        p=r['records'].get(id,empty_progress());reason=unlock_reason(o,r,a);active=p['active']
        if active and active['battle']:
            b=db.get(Battle,active['battle'])
            if not b or b.owner!=a.id or b.status!='active':active={**active,'battle':None}
        p={**p,'active':active}
        ops.append({**o,'progress':p,'unlocked':not reason,'unlock_reason':reason})
    unavailable=[]
    if process_enabled() or debate_enabled():
        from .settlement import busy_members,activity_busy
        unavailable=sorted(busy_members(db,a)|activity_busy(db,a))
    return {'operations':ops,'locations':cfg()['locations'],'modes':[x['id'] for x in mode_defs()],'mode_definitions':mode_defs(),'process_routes':process_enabled(),'debate_routes':debate_enabled(),'unavailable_members':unavailable}

@router.get('')
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    require_enabled();return view(db,a)

class Strict(BaseModel):model_config=ConfigDict(extra='forbid')
class Start(Strict):members:list[str]=Field(min_length=1,max_length=5);control:str='A'

def team_rows(db,a,ids):
    from .roster import own
    from .expeditions import assert_available
    from .farming import assert_available as farm_available
    assert_available(db,a,ids);farm_available(db,a,ids)
    rows=[own(db,id,a.id) for id in ids]
    if any(v.archived or v.enemy for v in rows):raise HTTPException(422,'Choose active roster members')
    return rows

def get_active(a,id):
    o=definitions().get(id)
    if not o:raise HTTPException(404,'Unknown operation')
    r=state(a);p=r['records'].get(id)
    if not p or not p['active']:raise HTTPException(409,'Start an operation first')
    return o,r,p,p['active']

@router.post('/{id}/start')
def start(id:str,b:Start,db=Depends(get_db),a:Account=Depends(account)):
    from . import arena
    require_enabled();o=definitions().get(id)
    if not o:raise HTTPException(404,'Unknown operation')
    if len(b.members)>o.get('team_max',5) or len(set(b.members))!=len(b.members) or b.control not in ('A','auto'):raise HTTPException(422,'Invalid operation team')
    with arena.lock,gear_lock:
        db.refresh(a);r=state(a);p=r['records'].setdefault(id,empty_progress())
        if p['active']:return view(db,a)
        if (process_enabled() or debate_enabled()) and any(x['active'] for k,x in r['records'].items() if k!=id):raise HTTPException(409,'Finish or abandon the active administrative challenge first')
        reason=unlock_reason(o,r,a)
        if reason:raise HTTPException(403,reason)
        team_rows(db,a,b.members)
        if any(x.get('kind')=='protect' and x.get('index',0)>=len(b.members) for st in o['stages'] for x in (st.get('objectives') or ([st['objective']] if st.get('objective') else []))):raise HTTPException(422,'Choose enough agents for protected-member objectives')
        if p['visits']>=MAX_VISITS:raise HTTPException(409,'Visit limit reached')
        p['visits']+=1;p['active']={'visit':p['visits'],'seed':seed_for(id,p['visits']),'index':0,'revision':0,'members':b.members,'control':b.control,'pools':start_pools(o),'battle':None,'history':[]}
        from .custom_combat_rules import snapshot
        snap=snapshot(a)
        if snap:p['active']['custom_game_rules']=snap
        save(a,r);db.commit();return view(db,a)

def expertise(rows,choice):
    from .agent_network import professional_matches
    members=classes();focus=choice['focus'];tags=FOCUS_TAGS[focus];count=0
    for row in rows:
        cl=members[row.archetype];p=row.state.get('groups',{}).get('professional_background')
        if row.archetype in choice.get('classes',[]) or p in choice.get('professions',[]) or set(cl.get('tags',[]))&tags or professional_matches(row,focus):count+=1
    return min(2,count)

def choose_effect(pools,focus,bonus,extra=0):
    gain=2+bonus+extra
    p=copy.deepcopy(pools)
    if focus=='intel':p['intel']=min(20,p['intel']+gain);p['exposure']=min(100,p['exposure']+1)
    elif focus=='influence':p['influence']=min(20,p['influence']+gain)
    elif focus=='exposure':p['exposure']=max(0,p['exposure']-gain*2)
    elif focus=='protection':p['support']=min(6,p['support']+gain)
    if 'process' in p:
        proc=p['process']
        if focus=='influence':proc['approval']=min(20,proc['approval']+gain)
        elif focus=='exposure':proc['workload']=max(0,proc['workload']-gain*4)
        elif focus=='intel':proc['workload']=min(100,proc['workload']+1);proc['approval']=min(20,proc['approval']+1)
        elif focus=='protection':proc['karma']+=(1 if proc['karma']<0 else -1 if proc['karma']>0 else 0)
    if 'debate' in p:
        if focus=='influence':p['debate']['audience']=min(20,p['debate']['audience']+gain)
        if focus in ('protection','intel'):p['debate']['shared']=min(20,p['debate']['shared']+1)
    return p

def finish(db,a,r,p,o,won):
    run=p['active'];reward={'training':0,'promotion':0}
    if won:
        first=p['wins']==0;p['wins']=min(p['visits'],p['wins']+1)
        if first:
            from .custom_combat_rules import scale_reward_amounts
            reward=scale_reward_amounts({'mode':'operation_path','custom_game_rules':run.get('custom_game_rules')},copy.deepcopy(o['reward']))
            if run.get('custom_game_rules'):
                for k,field in (('promotion','points'),('training','training')):
                    before=getattr(a,field);actual=min(reward[k],max(0,10_000_000-before));setattr(a,field,before+actual);reward[k]=actual
            else:a.points+=reward['promotion'];a.training+=reward['training']
            # Completed authored teamwork contributes one bounded relationship
            # event on first clear. Never grant affinity for each phase or replay.
            from .relationships import record_battle
            event_id='operation:'+hashlib.sha256((o['id']+':'+str(run['visit'])).encode()).hexdigest()[:32]
            record_battle(db,a,{'status':'complete','mode':'operation','winner':'A','original_a':[{'id':v} for v in run['members']],'round':len(run['history']),'background':o['scene'],'custom_game_rules':run.get('custom_game_rules')},event_id)
            if process_enabled():
                from .career_identity import record_service
                for member in team_rows(db,a,run['members']):
                    st=copy.deepcopy(member.state)
                    if record_service(st,kind='assignment'):member.state=st
    p['last']={'visit':run['visit'],'won':bool(won),'history':copy.deepcopy(run['history']),'reward':reward,'at':int(now()),**({'custom_game_rules':run['custom_game_rules']} if run.get('custom_game_rules') else {})};p['active']=None
    save(a,r);return reward

def advance(db,a,r,p,o,choice,success):
    run=p['active'];stage=o['stages'][run['index']]
    run['history'].append({'stage':run['index'],'name':stage['name'],'type':stage['type'],'choice':choice,'success':bool(success),'pools':copy.deepcopy(run['pools'])})
    run['battle']=None;run['index']+=1;run['revision']+=1
    if success:p['best_stage']=max(p['best_stage'],run['index'])
    if not success or run['index']>=len(o['stages']):return finish(db,a,r,p,o,success and run['index']==len(o['stages']))
    save(a,r);return {'training':0,'promotion':0}

class Choice(Strict):revision:int=Field(ge=0,le=1000,strict=True);choice:str=Field(max_length=100);network:int=Field(default=0,ge=0,le=2,strict=True)
@router.post('/{id}/choose')
def choose(id:str,b:Choice,db=Depends(get_db),a:Account=Depends(account)):
    from . import arena,agent_network
    require_enabled()
    with arena.lock,gear_lock:
        db.refresh(a);o,r,p,run=get_active(a,id);stage=o['stages'][run['index']]
        if run['revision']!=b.revision:raise HTTPException(409,'Operation updated; reload')
        if stage['type'] in BATTLE_TYPES:raise HTTPException(422,'This phase is a battle')
        option=next((x for x in stage.get('choices',[]) or FALLBACK if x['id']==b.choice),None)
        if not option:raise HTTPException(422,'Choose an authored abstract option')
        rows=team_rows(db,a,run['members']);bonus=min(3,expertise(rows,option)+agent_network.loyalty_bonus(a,rows,option['focus']))
        if b.network:
            if stage['type']!='preparation':raise HTTPException(422,'Network credits are used only during preparation')
            resource='support' if option['focus'] in ('protection','exposure') else option['focus']
            agent_network.spend_preparation(db,a,resource,b.network)
        run['pools']=choose_effect(run['pools'],option['focus'],bonus,b.network)
        advance(db,a,r,p,o,option['name'],True);db.commit();return view(db,a)

class Phase(Strict):revision:int=Field(ge=0,le=1000,strict=True)
@router.post('/{id}/battle')
def begin_battle(id:str,b:Phase,db=Depends(get_db),a:Account=Depends(account)):
    from . import arena,bosses
    from .combat import make_battle
    from .roster import display
    from .synergies import factions_for
    from .relationships import relations_for
    from .world_rules import scene_condition
    require_enabled()
    with arena.lock,gear_lock:
        db.refresh(a);o,r,p,run=get_active(a,id);stage=o['stages'][run['index']]
        if stage['type'] not in BATTLE_TYPES:raise HTTPException(422,'Resolve the abstract phase first')
        if run['battle']:
            existing=db.get(Battle,run['battle'])
            if existing and existing.owner==a.id and existing.status=='active':return arena.battle_view(existing,db,a)
        if b.revision!=run['revision']:raise HTTPException(409,'Operation updated; reload')
        left=[display(x) for x in team_rows(db,a,run['members'])];seed=(run['seed']+7919*run['index'])%2147483648
        rank=stage.get('rank',o['rank']);level=min(ranks()[rank]['max_level'],stage.get('level',o['level'])+(2 if run['pools']['exposure']>=75 else 0)+min(20,o.get('escalation',0)*p['wins']));size=stage.get('size',o['size'])
        boss=stage.get('boss');boss_setup=None
        if boss:
            definition=next(x for x in bosses.definitions() if x['id']==boss);tier={'id':'street','label':'Operation boss','rank':rank,'level':level,'size':size};boss_setup=(definition,tier);right=bosses.opponents(definition,tier,seed)
        else:right=arena.enemies(seed+67,rank,level,size)
        right=arena._enemy_portraits(db,a,right,'boss:'+boss if boss else None)
        # Preparation guard consumed once, not a permanent stat mutation.
        initial=None;support=run['pools']['support']
        if support>=2 and stage['type']=='tactical':
            available={x['id'] for x in read('status_effects',[])};status=next((s for s in ('guarded','fortified','shielded') if s in available),None)
            if status:initial={f'A{i}':{'statuses':[status]} for i in range(len(left))};run['pools']['support']-=2
        setup=setup_for(stage,run['pools'])
        process_setup=None
        if process_enabled():
            proc=copy.deepcopy(run['pools']['process']);authored=stage.get('process_setup')
            if authored:
                proc['workload']=max(proc['workload'],authored['workload']);proc['karma']=max(-10,min(10,proc['karma']+authored['karma']));proc['approval']=min(proc['approval'],authored['approval'])
            proc['approval']//=max(1,len(left))
            karma_cap=read('combat_rules',{}).get('processes',{}).get('karma_max',10);proc['karma']=max(-karma_cap,min(karma_cap,proc['karma']))
            process_setup={'initial':{'A':proc}}
        debate_setup=None
        if debate_enabled():
            debate_setup=copy.deepcopy(stage['debate_setup']);pool=run['pools']['debate']
            initial_debate=debate_setup.setdefault('initial',{});initial_debate.setdefault('A',{})['audience']=min(20,max(initial_debate.get('A',{}).get('audience',0),pool['audience']))
            if debate_setup.get('cooperative'):initial_debate['shared']=min(20,pool['shared'])
        try:s=make_battle(left,right,seed,'training',o.get('difficulty','normal'),{},run['control'],stage.get('round_limit',40),initial=initial,synergy_factions=factions_for(db,a.id),relationship_pairs=relations_for(db,a.id,run['members']),boss_setup=boss_setup,scene_condition=scene_condition(stage['scene']),operation_setup=setup,custom_snapshot=run.get('custom_game_rules'),encounter_setup={'rules':stage.get('rules',[]),'scene':stage['scene']} if process_enabled() or debate_enabled() else ({'rules':stage['rules']} if stage.get('rules') else None),**({'process_setup':process_setup} if process_setup is not None else {}),**({'debate_setup':debate_setup} if debate_setup is not None else {}))
        except ValueError as e:raise HTTPException(422,str(e)) from e
        s.update({'operation_path':{'id':id,'name':o['name'],'visit':run['visit'],'stage':run['index'],'total':len(o['stages']),'stage_name':stage['name'],'type':stage['type']},
           'reward_value':0,'mission':None,'free_progress':False,'background':stage['scene'],'background_media':arena.scene_media(db,a,None,stage['scene']),'wave':1,'waves':1,'enemy_params':{'rank':rank,'level':level,'size':size},'original_a':left,'formations':{},'prior_records':{}})
        row=Battle(owner=a.id,mode='training',state=s);db.add(row);db.flush();run['battle']=row.id;save(a,r);db.commit();return arena.battle_view(row,db,a)


def settle(db,a,row,s):
    if s['status']!='complete' or row.status=='complete':return
    marker=s['operation_path'];r=state(a);p=r['records'].get(marker['id']);reward={'training':0,'promotion':0}
    if p and p['active'] and p['active']['battle']==row.id and p['active']['index']==marker['stage'] and p['active']['visit']==marker['visit']:
        run=p['active'];o=definitions()[marker['id']];pools=s.get('operation',{}).get('sides',{}).get('A',{})
        for k,cap in (('intel',20),('influence',20),('exposure',100)):
            if type(pools.get(k)) is int:run['pools'][k]=max(0,min(cap,pools[k]))
        if process_enabled() and 'process' in run['pools']:
            process=s.get('processes',{}).get('sides',{}).get('A',{});units=[u for u in s.get('units',[]) if u.get('side')=='A' and not u.get('summoned')]
            from . import processes
            run['pools']['process']['workload']=max(0,min(100,round(processes.team_workload(s,'A'))))
            run['pools']['process']['karma']=max(-10,min(10,round(processes.team_karma(s,'A'))))
            run['pools']['process']['approval']=max(0,min(20,round(processes.team_approval(s,'A'))))
        if debate_enabled() and 'debate' in run['pools']:
            debate=s.get('debate',{});side=debate.get('sides',{}).get('A',{})
            if type(side.get('audience')) is int:run['pools']['debate']['audience']=max(0,min(20,side['audience']))
            if type(debate.get('shared')) is int:run['pools']['debate']['shared']=max(0,min(20,debate['shared']))
        reward=advance(db,a,r,p,o,'Encounter complete',s.get('winner')=='A')
    s['rewards']={**reward,'xp':0,'tokens':{},'loot':[],'practice':True,'operation_result':True};row.status='complete'

@router.post('/{id}/abandon')
def abandon(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from . import arena
    require_enabled()
    with arena.lock,gear_lock:
        db.refresh(a);o,r,p,run=get_active(a,id)
        if run['battle']:
            row=db.get(Battle,run['battle'])
            if row and row.owner==a.id and row.status=='active':
                row.status='abandoned';st=copy.deepcopy(row.state);st['status']='abandoned'
                if st.get('processes'):
                    from .processes import finish as finish_processes
                    finish_processes(st)
                row.state=st
        finish(db,a,r,p,o,False);db.commit();return view(db,a)
