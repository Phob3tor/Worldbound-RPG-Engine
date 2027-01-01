"""Read-only, owner-scoped gameplay previews and actual recruitment history."""
from __future__ import annotations

from fastapi import APIRouter,Depends,Query
from sqlalchemy import case,func,literal,or_,select

from .auth import account
from .content import ranks
from .db import Account,Character,Job,Media,get_db

router=APIRouter(prefix="/api")
RECRUIT_STATUSES=("queued","running","complete","failed","cancelled")
UNKNOWN="unknown"

# History includes queue-hidden jobs. Rank is the original rolled rank, not
# current rank after a recruit is promoted. Tests, regenerations and custom
# enemy portrait recruitment are not player draws.
_HISTORY_BASE=(
    Job.payload["test"].as_boolean().is_not(True),
    Job.payload["enemy"].as_boolean().is_not(True),
    or_(Job.payload["target"].as_string().is_(None),Job.payload["target"].as_string()==""),
    or_(Job.payload["generation"].as_string().is_(None),Job.payload["generation"].as_string()=="full"),
)
_RANK=Job.payload["base"]["rank"].as_integer()
_CLASS=Job.payload["base"]["archetype"].as_string()
_GENDER=Job.payload["base"]["gender"].as_string()
_TOKEN=func.coalesce(Job.payload["recruit_token"].as_string(),Job.payload["paid_token"].as_string(),literal(UNKNOWN))
_MODE=func.coalesce(Job.payload["settings"]["comfy_mode"].as_string(),literal(UNKNOWN))
_PITY=Job.payload["pity_guaranteed"].as_boolean()
_FIRST=func.coalesce(Job.result["identity"]["first_name"].as_string(),Job.payload["base"]["assigned_name"]["first_name"].as_string(),literal(""))
_LAST=func.coalesce(Job.result["identity"]["last_name"].as_string(),Job.payload["base"]["assigned_name"]["last_name"].as_string(),literal(""))
_NAME=func.trim(_FIRST+literal(" ")+_LAST)
_ALIAS=func.coalesce(Job.result["identity"]["alias"].as_string(),literal(""))


def _stats(db,conditions):
    totals={"draws":0,"completed":0,"pity_guaranteed":0,"paid":0,
            "statuses":dict.fromkeys(RECRUIT_STATUSES,0),"rarities":{str(i):0 for i in ranks()},
            "completed_rarities":{str(i):0 for i in ranks()},"unknown_rank":0}
    paid=case((Job.payload["paid_token"].as_string().is_not(None),1),else_=0)
    pity=case((_PITY==True,1),else_=0)
    for rank,status,n,paid_n,pity_n in db.execute(
        select(_RANK,Job.status,func.count(Job.id),func.sum(paid),func.sum(pity)).where(*conditions).group_by(_RANK,Job.status)
    ):
        totals["draws"]+=n;totals["paid"]+=paid_n or 0;totals["pity_guaranteed"]+=pity_n or 0
        totals["statuses"][status]=totals["statuses"].get(status,0)+n
        key=str(rank)
        if key in totals["rarities"]:totals["rarities"][key]+=n
        else:totals["unknown_rank"]+=n
        if status=="complete":
            totals["completed"]+=n
            if key in totals["completed_rarities"]:totals["completed_rarities"][key]+=n
    return totals


def _record(row,chars,media):
    d=row.payload;base=d.get("base") or {};result=row.result or {}
    identity=result.get("identity") or {};assigned=base.get("assigned_name") or {}
    name=" ".join(str(identity.get(k) or assigned.get(k) or "").strip() for k in ("first_name","last_name")).strip()
    cid=result.get("character") or (row.id if row.status=="complete" else None)
    c=chars.get(cid)
    target=base.get("rank")
    return {"id":row.id,"name":name or str(base.get("archetype") or UNKNOWN),"alias":str(identity.get("alias") or ""),
            "rank":target if type(target) is int and target in ranks() else None,
            "archetype":base.get("archetype") or UNKNOWN,"gender":base.get("gender") or UNKNOWN,
            "token":d.get("recruit_token") or d.get("paid_token") or UNKNOWN,
            "paid":bool(d.get("paid_token")),"pity_guaranteed":d.get("pity_guaranteed") is True,
            "mode":d.get("settings",{}).get("comfy_mode") or UNKNOWN,"status":row.status,
            "created":row.created,"updated":row.updated,
            "portrait":result.get("portrait") if result.get("portrait") in media else None,
            "character_id":c.id if c else None,"current_rank":c.rank if c else None,
            "character_state":("trash" if c.deleted else "archived" if c.archived else "active") if c else None,
            "queue_hidden":d.get("queue_hidden") is True,"error":str(row.error)[:500] if row.error else None,
            **({"custom_rules_revision":d["custom_recruitment"]["revision"],"custom_recruitment":d["custom_recruitment"]} if isinstance(d.get("custom_recruitment"),dict) else {})}


@router.get("/recruitment-history")
def recruitment_history(q:str="",rank:int|None=Query(None,ge=1,le=12),archetype:str="",gender:str="",token:str="",
                        status:str="",mode:str="",pity_only:bool=False,sort:str="recent",
                        page:int=Query(1,ge=1),limit:int=Query(48,ge=1,le=100),db=Depends(get_db),a:Account=Depends(account)):
    base=(Job.owner==a.id,*_HISTORY_BASE)
    conditions=list(base)
    if q.strip():conditions.append(or_(_NAME.icontains(q.strip()[:100],autoescape=True),_ALIAS.icontains(q.strip()[:100],autoescape=True)))
    if rank is not None:conditions.append(_RANK==rank)
    if archetype:conditions.append(_CLASS==archetype[:80])
    if gender:conditions.append(_GENDER==gender[:30])
    if token:conditions.append(_TOKEN==token[:40])
    if status:conditions.append(Job.status==status[:30])
    if mode:conditions.append(_MODE==mode[:30])
    if pity_only:conditions.append(_PITY==True)
    overall=_stats(db,base)
    filtered=_stats(db,conditions) if len(conditions)>len(base) else overall
    order={"recent":(Job.created.desc(),),"oldest":(Job.created.asc(),),
           "rank":(_RANK.desc(),Job.created.desc()),"rank_asc":(_RANK.asc(),Job.created.desc()),
           "name":(_NAME.collate("NOCASE").asc(),Job.created.desc())}.get(sort,(Job.created.desc(),))
    rows=db.scalars(select(Job).where(*conditions).order_by(*order,Job.id).offset((page-1)*limit).limit(limit)).all()
    ids={row.result.get("character") or row.id for row in rows if row.status=="complete"}
    portraits={row.result.get("portrait") for row in rows if row.result.get("portrait")}
    chars={c.id:c for c in db.scalars(select(Character).where(Character.owner==a.id,Character.id.in_(ids)))} if ids else {}
    media=set(db.scalars(select(Media.id).where(Media.owner==a.id,Media.id.in_(portraits)))) if portraits else set()
    facets={k:sorted(v for v in db.scalars(select(expr).where(*base).distinct()) if isinstance(v,str) and v)
            for k,expr in (("classes",_CLASS),("genders",_GENDER),("tokens",_TOKEN),("modes",_MODE))}
    return {"records":[_record(row,chars,media) for row in rows],"total":filtered["draws"],"page":page,"limit":limit,
            "overall":overall,"filtered":filtered,"facets":facets}

from .arena import Start

def loot_preview(db,a,s):
    """Reward probabilities conditional on winning this precise encounter.

    Ordinary token odds and the shared loot planner are authoritative; tower
    and daily bounty payouts are deterministic first-victory rewards instead.
    The preview never calls settle/grant/roll or writes progress.
    """
    import math
    from . import arena,bosses,raids
    from .gear import loot_plan
    from .gear_rules import rarity_odds,regular_set_chance,SETS,max_rank as gear_max_rank
    from .progression import is_progression,drop_odds,REWARDED_MODES
    mode=s["mode"];progression=is_progression(a)
    special_mode=mode in ("tower","bounty","daily_boss","weekly_challenge")
    special_key="challenge" if mode in ("daily_boss","weekly_challenge") else mode
    first_clear=False
    if mode=="campaign" and s.get("mission"):
        first_clear=s["mission"] not in arena.progress(db,a)[1]
    elif mode=="boss":
        first_clear=bosses.key(s["boss_id"],s["boss_tier"]) not in bosses.progress(db,a.id)[1]
    elif mode=="raid":
        first_clear=s["raid_id"] not in raids.progress(db,a.id)[1]
    elif special_mode:
        first_clear=s.get(special_key,{}).get("first_attempt") is True
    from .custom_combat_rules import reward_config,token_odds,reward_scale,optional_chance
    custom=reward_config(s)
    plan=loot_plan(s,preview=True)
    rolls=[]
    if plan:
        for index,roll in enumerate(plan["rolls"],1):
            set_id=roll["set_id"]
            rolls.append({"index":index,**roll,"set_name":SETS.get(set_id,{}).get("name"),
                          "set_chance":1.0 if set_id else regular_set_chance(),
                          "rarity":({int(k):v/100 for k,v in plan["custom_rarity"].items()} if plan.get("custom_rarity") else rarity_odds(plan["rank"],plan["difficulty"],bool(set_id)))})
    loot={**(plan or {"count":0}),"rolls":rolls,
          "at_least":{str(rank):max(0.0,min(1.0,1-math.prod(1-(plan.get("custom_chance",10000)/10000)*sum(prob for rarity,prob in roll["rarity"].items() if rarity>=rank)
                                           for roll in rolls))) for rank in range(1,gear_max_rank()+1)}}
    odds=token_odds(s,drop_odds(s)) if progression and mode in REWARDED_MODES and not special_mode else None
    guaranteed={}
    if progression and first_clear:
        if special_mode:guaranteed=dict(s.get(special_key,{}).get("reward",{}).get("tokens",{}))
        elif mode in ("campaign","boss","raid"):
            from .content import read
            from .progression import TOKENS
            cfg=read("progression");n=cfg.get("first_clear_standard",1)
            if n:guaranteed={cfg.get("starter_token",TOKENS[0]):n}
    if custom is not None:
        if special_mode and first_clear and custom["token_chances"] is not None and (mode!="tower" or s["tower_floor"]%5==0):
            odds=token_odds(s,{"chances":dict.fromkeys(custom["token_chances"],0),"none":10000,"tier":1,"label":"Custom"});guaranteed={}
        guaranteed={k:reward_scale(s,v,"token_amount") for k,v in guaranteed.items()}
    from .farm_marks import reward_chance
    preview_s={**s,"tower_eligible":first_clear,"bounty_eligible":first_clear,"challenge_eligible":first_clear}
    mark_chance=reward_chance(preview_s) if progression else 0
    if mark_chance:mark_chance=optional_chance(s,"farm_mark_chance",mark_chance)
    return {"mode":mode,"progression":progression,"conditional_on_victory":True,"farm_marks_chance":mark_chance,
            "first_clear":first_clear,"first_victory_only":special_mode,**({"farm_marks_amount":reward_scale(s,1,"farm_marks")} if custom is not None else {}),
            "tokens":{"odds":odds,"guaranteed":guaranteed},"loot":loot}

@router.post("/battles/loot-odds")
def preview_loot(b:Start,db=Depends(get_db),a:Account=Depends(account)):
    from .arena import build,lock
    from .gear_rules import gear_lock
    with lock,gear_lock:
        db.refresh(a)
        return loot_preview(db,a,build(db,a,b))

# Fluid Experience: profile-only convenience records and read-only reports.
from copy import deepcopy
from collections import Counter
from fastapi import HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import exists
from .db import Entry,Battle,now
from .gear_rules import gear_lock

FILTER_KIND='saved_filter'
FILTER_LIMIT=60
FILTER_FIELDS={
 'roster':set('q rank cls gender trait potential species faction groupFilters anatomyFilters sort compatibleOnly view filter binding standingAxis standingMin cover careerStage equipmentState trainingReady'.split()),
 'picker':set('q rank archetype gender faction species cover careerStage groups anatomy compatibleOnly favorite sort'.split()),
 'inventory':set('query slot category rarity equipped sort favorite locked setId generation minimum cursed compatible'.split()),
}
MAP_FIELDS={'groupFilters','anatomyFilters','groups','anatomy'}
BOOLEAN_FIELDS={'compatibleOnly','favorite','locked','archived','equippedOnly','unequippedOnly','trainingReady','generated'}

def validate_saved_filter(data):
    if not isinstance(data,dict) or set(data)!={'version','scope','values'} or data.get('version')!=1:raise ValueError('Invalid saved filter record')
    scope=data['scope'];values=data['values']
    if not isinstance(scope,str) or scope not in FILTER_FIELDS or not isinstance(values,dict) or not set(values)<=FILTER_FIELDS[scope]:raise ValueError('Invalid saved filter fields')
    clean={}
    for key,value in values.items():
        if key in MAP_FIELDS:
            if not isinstance(value,dict) or len(value)>20 or any(not isinstance(k,str) or not 1<=len(k)<=80 or not isinstance(v,str) or len(v)>150 for k,v in value.items()):raise ValueError('Invalid saved filter mapping')
            clean[key]=dict(value)
        elif key in BOOLEAN_FIELDS and scope!='inventory' or scope=='inventory' and key=='compatible':
            if type(value) is not bool:raise ValueError('Invalid saved filter flag')
            clean[key]=value
        elif isinstance(value,str) and len(value)<=150:clean[key]=value
        elif type(value) is int and 0<=value<=100000:clean[key]=value
        elif value is None:clean[key]=None
        else:raise ValueError('Invalid saved filter value')
    return {'version':1,'scope':scope,'values':clean}

class FilterWrite(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    scope:str=Field(max_length=20)
    values:dict=Field(default_factory=dict)

def _filter_view(e):return {'id':e.id,'name':e.name,**e.data}
def _filter_row(db,a,id):
    e=db.get(Entry,id)
    if not e or e.owner!=a.id or e.kind!=FILTER_KIND:raise HTTPException(404,'Saved filter not found')
    return e

def _filter_data(b):
    if not b.name.strip():raise HTTPException(422,'Filter name is required')
    try:return validate_saved_filter({'version':1,'scope':b.scope,'values':b.values})
    except ValueError as exc:raise HTTPException(422,str(exc))

@router.get('/qol/filters')
def saved_filters(scope:str='',db=Depends(get_db),a:Account=Depends(account)):
    if scope and scope not in FILTER_FIELDS:raise HTTPException(422,'Unknown filter scope')
    return [_filter_view(e) for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==FILTER_KIND).order_by(Entry.name,Entry.id)) if not scope or e.data.get('scope')==scope]

@router.post('/qol/filters')
def create_saved_filter(b:FilterWrite,db=Depends(get_db),a:Account=Depends(account)):
    data=_filter_data(b)
    with gear_lock:
        count=db.scalar(select(func.count()).select_from(Entry).where(Entry.owner==a.id,Entry.kind==FILTER_KIND))
        if count>=FILTER_LIMIT:raise HTTPException(409,'Saved filter limit reached')
        e=Entry(owner=a.id,kind=FILTER_KIND,name=b.name.strip(),data=data);db.add(e);db.commit();return _filter_view(e)

@router.put('/qol/filters/{id}')
def edit_saved_filter(id:str,b:FilterWrite,db=Depends(get_db),a:Account=Depends(account)):
    data=_filter_data(b)
    with gear_lock:
        e=_filter_row(db,a,id);e.name=b.name.strip();e.data=data;db.commit();return _filter_view(e)

@router.delete('/qol/filters/{id}')
def delete_saved_filter(id:str,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:db.delete(_filter_row(db,a,id));db.commit();return {'ok':True}


def _reward_entries(db,a):
    """Project only actually claimable canonical records, not invented rewards."""
    from . import quests,factions,expeditions,farm_marks
    from .faction_rules import reputation_factions
    ready=[];q=quests.view(db,a)
    login=q['login']
    if login['claimable']:
        reward=next(x['reward'] for x in login['cycle'] if x['step']==login['next_step'])
        ready.append({'kind':'login','key':login['key'],'label':'Daily login reward','reward':reward})
    for period in ('daily','weekly'):
        for task in q[period]['tasks']:
            if task['claimable']:ready.append({'kind':'contract','key':period+':'+q[period]['key']+':'+task['id'],'period':period,'period_key':q[period]['key'],'id':task['id'],'label':task.get('name',task['id']),'reward':task['reward']})
    for task in q['achievements']:
        if task['claimable']:ready.append({'kind':'achievement','key':task['id'],'id':task['id'],'label':task.get('name',task['id']),'reward':task['reward']})
    _,progress=factions._get(db,a.id)
    for fid,info in reputation_factions().items():
        for period in factions.CONTRACTS:
            task=factions._contract_view(progress['factions'][fid],period)
            if task['claimable']:ready.append({'kind':'faction','key':fid+':'+period+':'+task['key'],'faction':fid,'period':period,'period_key':task['key'],'label':info['name']+' · '+period,'reward':{'reputation':task['reputation'],'faction_credits':task['credits']}})
    for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==expeditions.KIND,Entry.data['status'].as_string()=='active')):
        d=expeditions.view(e,now())
        if d['ready']:ready.append({'kind':'expedition','key':e.id,'id':e.id,'label':e.name,'reward':d['reward'],'estimated':bool(d.get('vehicle_snapshot'))})
    from . import settlement
    cfg=settlement.configuration()
    if cfg:
        from .gear import materials_balance
        with gear_lock:
            _,state=settlement.state(db,a,cfg,now());pending=settlement.aggregate(state,'pending',settlement.SCALE);balance=materials_balance(db,a.id)
            claimable={k:min(int(v),max(0,settlement.MATERIAL_CAP-balance.get(k,0))) for k,v in pending.items() if isinstance(v,(int,float)) and int(v)>0}
            claimable={k:v for k,v in claimable.items() if v>0}
            if claimable:ready.append({'kind':'settlement','key':f"materials:{state.get('last_claim') or 0}",'label':cfg.get('name','Settlement'),'reward':{'materials':claimable}})
    marks=q.get('marks') or farm_marks.view(db,a)
    if marks['claimable']:ready.append({'kind':'marks','key':marks['day'],'label':'Daily auto-farm marks','reward':{'farm_marks':marks['daily']}})
    return ready

@router.get('/qol/rewards')
def rewards_center(db=Depends(get_db),a:Account=Depends(account)):
    ready=_reward_entries(db,a)
    # Other systems settle directly on completing their actions; never grant
    # those automatically a second time from this aggregate screen.
    return {'ready':ready,'count':len(ready),'available_categories':['login','contract','achievement','faction','expedition','marks','settlement'],'automatic_rewards':['Battle completion','Module-specific milestones and completed operations']}

class RewardChoice(BaseModel):
    kind:str=Field(max_length=25)
    key:str=Field(max_length=200)
class RewardClaim(BaseModel):
    claims:list[RewardChoice]=Field(min_length=1,max_length=100)

@router.post('/qol/rewards/claim')
def claim_center(b:RewardClaim,db=Depends(get_db),a:Account=Depends(account)):
    """Use each source's existing lock, claim/period validation and idempotent wallet.

    This is deliberately not a replacement settlement engine. Independent claims
    may succeed or expire separately; return the exact status of each request.
    """
    from . import quests,factions,expeditions,farming,settlement
    choices=[(x.kind,x.key) for x in b.claims]
    if len(set(choices))!=len(choices):raise HTTPException(422,'Duplicate reward selection')
    # Snapshot ready set outside lock; canonical claim handlers revalidate all
    # actual source keys and current balances inside their own established lock.
    ready={(r['kind'],r['key']):r for r in _reward_entries(db,a)};result=[]
    for choice in choices:
        row=ready.get(choice)
        if not row:
            result.append({'kind':choice[0],'key':choice[1],'status':'unavailable'});continue
        try:
            kind=row['kind']
            if kind=='login':value=quests.claim_login(quests.LoginClaim(day=row['key']),db,a)
            elif kind=='contract':value=quests.claim_contract(quests.ContractClaim(period=row['period'],period_key=row['period_key'],id=row['id']),db,a)
            elif kind=='achievement':value=quests.claim_achievement(row['id'],db,a)
            elif kind=='faction':value=factions.claim_contract(row['faction'],factions.ClaimContract(period=row['period'],key=row['period_key']),db,a)
            elif kind=='expedition':value=expeditions.claim(row['id'],db,a)
            elif kind=='settlement':
                with gear_lock:
                    _,current=settlement.state(db,a,settlement.require(),now())
                    if f"materials:{current.get('last_claim') or 0}"!=row['key']:raise HTTPException(409,'Materials already claimed')
                    value=settlement.claim(settlement.Claim(),db,a)
            else:
                from . import farm_marks
                with gear_lock:
                    db.refresh(a);current=farm_marks.view(db,a)
                    if not current['claimable'] or current['day']!=row['key']:raise HTTPException(409,'Daily allowance expired or already claimed')
                    value=farming.claim_marks(db,a)
            result.append({'kind':kind,'key':row['key'],'status':'claimed','result':value})
        except HTTPException as exc:
            db.rollback();result.append({'kind':choice[0],'key':choice[1],'status':'unavailable','error':str(exc.detail)[:180]})
    return {'results':result,**rewards_center(db,a)}


@router.get('/qol/characters/{id}/statistics')
def individual_statistics(id:str,db=Depends(get_db),a:Account=Depends(account)):
    """Actual lifetime counters and explicitly covered retained battle evidence.

    Portable exports/old snapshots may omit historical battle rows. Never infer
    a loss or draw from an unknown non-win, nor reconstruct missing heal logs.
    Scan only this owner's matching completed battles, capped to recent 1000.
    """
    from .combat_metrics import report
    c=db.get(Character,id)
    if not c or c.owner!=a.id:raise HTTPException(404,'Character not found')
    lifetime=c.state.get('combat',{});known={k:lifetime.get(k) for k in ('battles','wins','damage','taken','healing','kills','crits','effects')};known['win_rate']=round(100*known['wins']/known['battles'],2) if isinstance(known['wins'],int) and known['battles'] else None
    known['uses']=dict(Counter(lifetime.get('uses',{})).most_common(20))
    # JSON membership filter prevents loading other teams' heavy combat logs.
    participants=func.json_each(Battle.state,'$.original_a').table_valued('key','value').alias('participants')
    contains=exists(select(1).select_from(participants).where(func.json_extract(participants.c.value,'$.id')==id))
    base=(Battle.owner==a.id,Battle.status=='complete',contains)
    total=db.scalar(select(func.count(Battle.id)).where(*base)) or 0
    evidence={'retained_matches':total,'examined':0,'history_limit':1000,'complete_history':total<=1000,'wins':0,'losses':0,'draws':0,'other':0,'shield_absorbed':0,'healing_received':0,'mvp':0,'shared_wins':0}
    coverage={'shield_absorbed':0,'healing_received':0,'mvp':0};friends=Counter();shared=Counter();names={};modes=Counter()
    for row in db.scalars(select(Battle).where(*base).order_by(Battle.created.desc(),Battle.id).limit(1000)).yield_per(32):
        s=row.state;evidence['examined']+=1;modes[row.mode]+=1
        winner=s.get('winner');out='wins' if winner=='A' else 'losses' if winner=='B' else 'draws' if winner=='draw' else 'other';evidence[out]+=1
        ids=set(x.get('id') for x in s.get('original_a',[]) if isinstance(x,dict));ids.discard(None);ids.discard(id)
        for friend in ids:friends[friend]+=1
        if winner=='A' and ids:
            evidence['shared_wins']+=1
            for friend in ids:shared[friend]+=1
        try:
            r=report(s);summ=r['summary'];u=next((x for x in summ['units'] if x.get('side')=='A' and x.get('character')==id),None)
            if not u or not r.get('complete_coverage'):continue
            for k in ('shield_absorbed','healing_received'):
                v=u['values'].get(k)
                if type(v) in (float,int):evidence[k]+=v;coverage[k]+=1
            # A null MVP is valid for complete telemetry and zero impact; a
            # missing score or missing stage is unknown and not counted.
            if all(x.get('score') is not None for x in summ['units'] if x.get('side')=='A'):
                coverage['mvp']+=1;evidence['mvp']+=int(summ.get('mvp',{}).get('A')==u.get('key'))
        except (ValueError,TypeError,KeyError,StopIteration):continue
    for k,n in coverage.items():
        if not n:evidence[k]=None
    pair_members=func.json_each(Entry.data,'$.members').table_valued('key','value').alias('pair_members')
    pairs={}
    for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='relationship',exists(select(1).select_from(pair_members).where(pair_members.c.value==id)))):
        d=e.data;partner=next((x for x in d.get('members',[]) if x!=id),None)
        if partner:pairs[partner]={'recorded_shared_outings':d.get('together',0),'recorded_shared_wins':d.get('wins',0),'recorded_shared_training':d.get('training',0)}
    top=sorted(set(friends)|set(pairs),key=lambda i:(-max(friends[i],pairs.get(i,{}).get('recorded_shared_outings',0)),i))[:10]
    if top:names={cid:name for cid,name in db.execute(select(Character.id,Character.name).where(Character.owner==a.id,Character.id.in_(top)))}
    teammates=[{'id':i,'name':names[i],'matches':friends[i],'shared_wins':shared[i],**pairs.get(i,{})} for i in top if i in names]
    return {'character_id':id,'lifetime':known,'history':evidence,'coverage':coverage,'teammates':teammates,'modes':dict(modes),'debate':bool(__import__('ud.content',fromlist=['read']).read('combat_rules',{}).get('debate'))}
