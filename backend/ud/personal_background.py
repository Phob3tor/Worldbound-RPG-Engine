"""Optional authored pre-service identity and personal, fictional storytelling.

Purely narrative facts are deterministic, independent of nationality/gender.
Profession may provide bounded trained aptitude through ordinary group rules.
Story generation interprets recorded achievements; it never creates achievements.
"""
from __future__ import annotations
import copy,random,re,json,time,secrets,math
from .compatibility import _peek
from .groupings import group_fields
VERSION=1
LISTS={'conviction':'convictions','postwar_hope':'postwar_hopes','strength':'strengths','vulnerability':'vulnerabilities'}
STORY_KINDS=('life','epilogue')
MAX_STORY=3000
MAX_EVENTS=50
LANGS={'en':'English','de':'German','fr':'French','es':'Spanish','it':'Italian'}
MILESTONES={'first_mission','humanitarian_service','support_assignment','international_cooperation','campaign_completed','personal_milestone'}

def config(data=None):
    raw=data.get('personal_background',{}) if data is not None else _peek('personal_background',{})
    return raw if isinstance(raw,dict) and raw.get('enabled') is True else {}

def validate_config(data):
    raw=data.get('personal_background',{})
    if not raw:return
    from .module_registry import require
    allowed={'enabled','origin_dimension','profession_dimension','epilogue_mission','story_enabled','story_label','epilogue_label','story_context',*LISTS.values()}
    require(isinstance(raw,dict) and type(raw.get('enabled')) is bool and set(raw)<=allowed,'Invalid personal background')
    if not raw['enabled']:return
    conventional=data.get('species',{}) or data.get('intellectual_identity',{}).get('enabled') or data.get('dream_identity',{}).get('origin_dimension') or data.get('anatomy',{}).get('origin_from_habitat')
    require(not conventional,'Personal background requires independent human identity axes')
    dims={g['id']:g for g in data.get('groupings',[])}
    origin,profession=raw.get('origin_dimension'),raw.get('profession_dimension')
    require(isinstance(origin,str) and isinstance(profession,str) and origin in dims and profession in dims and origin!=profession,'Invalid personal background dimensions')
    names=data['names'];pools=names.get('pools',{})
    origin_members=dims[origin]['members']
    require({x['id'] for x in origin_members}<={x['value'] for x in data.get('appearance',{}).get('origin',[])},'Origin absent from appearance catalog')
    require(names.get('pool_policy')=='strict' and len({m.get('name_pool') for m in origin_members})==len(origin_members) and all(m.get('name_pool') in pools for m in origin_members),'Personal origin needs distinct strict cultural name pool')
    for m in origin_members:
        require(not any(m.get(k) for k in ('attribute_bonus','growth_bonus','resistances','passives','classes','species')),'Origin must be mechanically neutral')
    for rule in data.get('compatibility',{}).get('rules',[]):
        require('group:'+origin not in rule.get('when',{}),'Origin must not gate gameplay access')
    for trait in data.get('individualization',{}).get('traits',[]):
        require(origin not in trait.get('groups',{}),'Origin must not gate traits')
    for m in dims[profession]['members']:
        require(not m.get('classes') and not m.get('species'),'Profession must not gate class choice')
        require(not m.get('growth_bonus') and not m.get('resistances') and not m.get('passives') and sum(abs(x) for x in m.get('attribute_bonus',{}).values())<=1,'Pre-service profession bonus must be modest')
    for k in LISTS.values():
        values=raw.get(k);require(isinstance(values,list) and 2<=len(values)<=200 and all(isinstance(s,str) and 1<=len(s.strip())<=500 for s in values) and len(set(values))==len(values),'Invalid background facts: '+k)
    require(type(raw.get('story_enabled',False)) is bool,'Invalid background story flag')
    if raw.get('story_enabled'):
        require(data.get('chronicle',{}).get('enabled'),'Personal story requires chronicle')
        mission_ids={m['id'] for ch in data.get('campaign',[]) for m in ch.get('missions',[])}
        require(raw.get('epilogue_mission') in mission_ids,'Epilogue requires a configured campaign finale')
        for k in ('story_label','epilogue_label','story_context'):
            require(isinstance(raw.get(k),str) and 1<=len(raw[k])<=1200,'Invalid story template: '+k)

def canonical_origin(state,cfg=None):
    cfg=config() if cfg is None else cfg
    return state.get('groups',{}).get(cfg.get('origin_dimension')) if cfg else None

def _assigned_facts(state,cfg):
    return {k:random.Random(str(state.get('seed',0))+':personal-background:v1:'+k).choice(cfg[v]) for k,v in LISTS.items()}

def assign(state):
    cfg=config()
    if not cfg or 'personal_background' in state:return False
    origin=canonical_origin(state,cfg)
    if origin is not None:state['origin']=origin
    state['personal_background']={'version':VERSION,**_assigned_facts(state,cfg)}
    return True

def record_milestone(state,kind,event_id,label):
    """Call only from an already authorized, one-time, settled game event."""
    if not config():return False
    if kind not in MILESTONES or not isinstance(event_id,str) or not event_id or len(event_id)>180 or not isinstance(label,str) or not label.strip():raise ValueError('Invalid personal milestone')
    from .chronicle import record,_event_id
    key=_event_id(state,kind,event_id)
    if any(isinstance(h,dict) and h.get('id')==key for h in state.get('history',[])):return False
    return bool(record(state,kind,key=event_id,details={'label':label[:200]}))

def validate_state(state):
    cfg=config();d=state.get('personal_background')
    if '_personal_relationship_context' in state:raise ValueError('Transient personal context is not portable')
    if d is None:
        if cfg:raise ValueError('Missing personal background')
        if 'personal_stories' in state:
            from .expedition_identity import config as expedition_config
            if not expedition_config().get('story_enabled'):raise ValueError('Unconfigured personal story')
            validate_stories(state['personal_stories'],allowed=('life',))
        return
    if not cfg or not isinstance(d,dict) or set(d)!={'version',*LISTS} or type(d.get('version')) is not int or d['version']!=VERSION or {k:d[k] for k in LISTS}!=_assigned_facts(state,cfg):raise ValueError('Invalid personal background')
    origin=canonical_origin(state,cfg)
    if not origin or state.get('origin')!=origin or not state.get('groups',{}).get(cfg['profession_dimension']):raise ValueError('Invalid personal provenance')
    from .groupings import definitions
    dimension=next(x for x in definitions(readonly=True) if x['id']==cfg['origin_dimension'])
    expected=next((x.get('name_pool') for x in dimension['members'] if x['id']==origin),None)
    if not expected or expected!=state.get('name_pool'):raise ValueError('Invalid cultural name pool')
    validate_stories(state.get('personal_stories',{}))

def validate_stories(stories,allowed=STORY_KINDS):
    if not isinstance(stories,dict) or set(stories)-set(allowed):raise ValueError('Invalid personal story map')
    for kind,row in stories.items():
        if not isinstance(row,dict) or set(row)!={'text','language','mode','at','source_count'} or not isinstance(row['text'],str) or not 1<=len(row['text'])<=MAX_STORY or row['language'] not in LANGS or row['mode'] not in ('mock','live','template') or type(row['at']) not in (int,float) or not math.isfinite(row['at']) or not 0<=row['at']<=1e12 or type(row['source_count']) is not int or not 0<=row['source_count']<=MAX_EVENTS:raise ValueError('Invalid personal story record')

def view(state,detail=True):
    cfg=config()
    if not cfg:return None
    d=state.get('personal_background',{});labels=group_fields(state)['group_labels']
    out={'origin':labels.get(cfg['origin_dimension']),'prewar_profession':labels.get(cfg['profession_dimension']),'network':labels.get('faction')}
    if detail:out.update({k:d.get(k) for k in LISTS},story_enabled=bool(cfg.get('story_enabled')),story_label=cfg.get('story_label'),epilogue_label=cfg.get('epilogue_label'))
    return out

def local_facts(state):
    d=view(state)
    return {k:v for k,v in (d or {}).items() if isinstance(v,str)}

def relationship_snapshot(db,account,target):
    # Only explicit fictional relation labels and character names; private notes
    # and user-written correspondence must never be supplied to generation.
    from .expedition_identity import config as expedition_config
    if (not config() and not expedition_config()) or target.owner!=account.id or target.enemy or target.archived or target.deleted:return []
    from sqlalchemy import select
    from .db import Entry,Character
    from .relationships import KIND,relationship_context,relationship_label
    related=[]
    q=select(Entry).where(Entry.owner==account.id,Entry.kind==KIND,Entry.name.contains(target.id)).limit(50)
    for row in db.scalars(q):
        members=row.data.get('members',[])
        if target.id not in members or len(members)!=2:continue
        other=next((x for x in members if x!=target.id),None);c=db.get(Character,other) if other else None
        if not c or c.owner!=account.id or c.enemy or c.deleted or c.archived:continue
        related.append({'name':c.name[:160],'relationship':relationship_label(row.data),'context':relationship_context(row.data)})
        if len(related)>=10:break
    return related

def bio_facts(state):
    d=view(state)
    if not d:return {}
    if state.get('_personal_relationship_context'):d['existing_relationships']=state['_personal_relationship_context']
    return {'personal_dossier':{**d,'fiction_rule':config().get('story_context','Original fictional adult character.')+' Preserve the assigned name, age, origin, affiliation, former occupation, personality and authoritative facts. Include the given personal conviction, strengths, vulnerabilities and hope. Do not invent personal relationships, real crimes or actual historical testimony. Never prescribe covert or military actions, infer ethnic/national characteristics, or alter RPG mechanics.'}}

def visual_hint(state):
    if not config():return ''
    from .faction_rules import faction_for
    motif=_peek('generation',{}).get('network_visuals',{}).get(faction_for(state),'')
    profession=view(state,False).get('prewar_profession')
    return '; '.join(x for x in (motif,f'An optional period civilian personal detail suggesting their pre-service profession: {profession}' if profession else '', 'Original adult fictional person; no national phenotype stereotypes, extremist iconography, graphic injury, or real historical individual likeness') if x)

def catalog():return {'enabled':bool(config()),'story_enabled':bool(config().get('story_enabled'))}

# Optional account-scoped storytelling endpoints use the existing durable local
# generation worker. All story text is explicitly fictional and never parsed
# into gameplay state or used as evidence for further events.
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Job,Session,get_db,now,uid
from .content import active_module_id,current_pack
from .gear_rules import gear_lock
router=APIRouter(prefix='/api/characters')

def story_config():
    from .expedition_identity import config as expedition_config
    return config() or expedition_config()

def story_enabled():return bool(story_config().get('story_enabled'))

def epilogue_unlocked(db,a):
    from .arena import progress
    return story_enabled() and config().get('epilogue_mission') in set(progress(db,a)[1])

def story_view(db,a,c):
    if not story_enabled():return {'enabled':False}
    latest={}
    for job in db.scalars(select(Job).where(Job.owner==a.id,Job.payload['personal_story'].as_boolean()==True,Job.payload['character_id'].as_string()==c.id).order_by(Job.created.desc()).limit(20)):
        kind=job.payload.get('story_kind')
        if kind in STORY_KINDS and kind not in latest:latest[kind]={'id':job.id,'status':job.status,'step':job.step,'error':str(job.error or '')[:500]}
    return {'enabled':True,'epilogue_supported':bool(config().get('epilogue_mission')),'epilogue_unlocked':epilogue_unlocked(db,a),'stories':copy.deepcopy(c.state.get('personal_stories',{})),'jobs':latest}

@router.get('/{id}/personal-story')
def get_story(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own
    c=own(db,id,a.id,True)
    if c.enemy:raise HTTPException(404,'Personal story only available for owned recruits')
    return story_view(db,a,c)

class StoryRequest(BaseModel):
    language:str|None=Field(default=None,max_length=8)

@router.post('/{id}/personal-story/{kind}')
def request_story(id:str,kind:str,b:StoryRequest,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own
    from .jobs import queue_lock
    from .chronicle import events_for
    if not story_enabled():raise HTTPException(409,'Personal story disabled for this module')
    if kind not in STORY_KINDS or (kind=='epilogue' and not config().get('epilogue_mission')):raise HTTPException(404,'Unknown story kind')
    with queue_lock,gear_lock:
        c=own(db,id,a.id);db.refresh(c)
        if c.enemy:raise HTTPException(404,'Personal story only available for owned recruits')
        if kind=='epilogue' and not epilogue_unlocked(db,a):raise HTTPException(409,'Complete the main campaign to unlock a possible epilogue.')
        outstanding=list(db.scalars(select(Job).where(Job.owner==a.id,Job.payload['personal_story'].as_boolean()==True,Job.status.in_(['queued','running']))))
        if any(j.payload.get('character_id')==id and j.payload.get('story_kind')==kind for j in outstanding):raise HTTPException(409,'Story already queued')
        if len(outstanding)>=6:raise HTTPException(409,'Personal story queue is full')
        lang=b.language or a.settings.get('bio_language','en')
        if lang not in LANGS:raise HTTPException(422,'Unknown narrative language')
        events=events_for(c)
        # Exclude lore and wall-clock date; only stored event summaries and
        # actual factual labels are supplied. Choose recent bounded records.
        facts=[{'kind':e['event'],'label':e['name'],'summary':e['summary']} for e in events[-MAX_EVENTS:]]
        from .expedition_identity import local_facts as expedition_facts
        travel=not config()
        context={'name':c.name,'age':c.state.get('age'),'class':c.archetype,'background':expedition_facts(c.state) if travel else local_facts(c.state),'story_type':'travel_report' if travel else 'personal_story',
                 'relationships':relationship_snapshot(db,a,c),'recorded_events':facts,'campaign_completed':epilogue_unlocked(db,a),
                 'fiction_context':story_config().get('story_context'),'observed_summary':'; '.join(e['summary'] for e in facts[-12:])}
        settings=copy.deepcopy(a.settings);settings['bio_language']=lang
        j=Job(id=uid(),owner=a.id,status='queued',payload={'personal_story':True,'queue_hidden':True,'test':True,'generation':'bio','module_id':active_module_id(),'content_pack':current_pack(),
            'settings':settings,'seed':secrets.randbelow(2147483648),'character_id':id,'story_kind':kind,'context':context,'language':lang},result={})
        db.add(j);db.commit();return story_view(db,a,c)

def _story_graph(settings,context,seed,lang,kind,attempt=0,truncated=False):
    from . import llm_management as llm
    from .comfy import profile_graph,WorkflowError
    travel=context.get('story_type')=='travel_report'
    system=('Write a considerate fictional RPG personal '+('travel report' if travel else 'possible future epilogue' if kind=='epilogue' else 'life story')+'. '
            'Use only supplied identity, background, actual game milestones and relationships; do not turn interpretations into facts. '
            +('The imagined future is explicitly hypothetical and must not guarantee events, outcomes or survival. ' if kind=='epilogue' else 'Do not invent additional events, injuries, deaths, rescue outcomes, or achievements. ')
            +'No tactical military intelligence, operational methods or real historical testimony. Keep human dignity central. Return one complete JSON object, description string 3–6 short sentences, no instructions, Markdown or game rules. For compatibility include first_name Chronicle, last_name Story, alias empty string, personality Narrative, biography Fictional interpretation, motivation None, quote empty string, specialization_tags empty list.')
    marker='WORLDBOUND_TRAVEL_REPORT' if travel else 'WORLDBOUND_PERSONAL_STORY'
    from .narrative_text import json_facts
    prompt=f'{marker} {kind}. Write in {LANGS[lang]}. Return JSON only. Facts: '+json_facts(context,10000)
    params=llm.llm_params(settings,system,prompt,seed,token_cap=1000,attempt=attempt,truncated=truncated)
    name=llm.profile_name(settings);p,g,_=profile_graph(name,settings.get('workflow_overrides',{}).get(name),params)
    if p['kind']!='bio':raise WorkflowError('Wrong personal story text workflow')
    return p,g

async def execute_story(id,owner,payload,result):
    from .jobs import update,client
    from .comfy import WorkflowError,extract_output,validate_graph
    from . import llm_management as llm
    from .generation_timing import begin_phase
    if not story_enabled():raise WorkflowError('Personal storytelling disabled')
    settings=payload['settings'];lang=payload['language'];context=payload['context'];kind=payload['story_kind'];cl=client(settings);cl.timeout=llm.timeout(settings)
    begin_phase('text',settings)
    pid=result.get('story_prompt_id')
    if result.get('story_submitting') and not pid:raise WorkflowError('Story interrupted during submission; retry safely')
    mode=settings.get('comfy_mode','mock');first=int(result.get('story_attempt',0));attempts=llm.retry_count(settings);text=None
    for attempt in range(first,attempts):
        profile,graph_object=_story_graph(settings,context,payload['seed'],lang,kind,attempt,result.get('story_truncated',False))
        if not pid:
            errors=validate_graph(graph_object,await cl.objects())
            if errors:raise WorkflowError('; '.join(errors)[:800])
            result.update(story_submitting=True,story_attempt=attempt);update(id,step='personal story: submitting',result=result)
            pid=await cl.submit(graph_object)
            result.update(story_submitting=False,story_prompt_id=pid);update(id,step='personal story: submitted',result=result)
        outputs=await cl.wait(pid,lambda step:update(id,step='personal story: '+step,result=result));raw=extract_output(outputs,profile)
        try:
            description=llm.decode_object(raw).get('description')
            if not isinstance(description,str):raise ValueError('Missing personal story description')
            candidate=' '.join(description.split())
            if not 28<=len(candidate)<=MAX_STORY:raise ValueError('Personal story description length out of bounds')
            text=candidate;break
        except (ValueError,TypeError):
            result.update(story_prompt_id=None,story_attempt=attempt+1,story_truncated=llm.likely_truncated(raw,llm.extract_metrics(outputs,profile)))
            pid=None;update(id,step='personal story: retry text',result=result)
            if attempt==attempts-1 and not llm.fallback_enabled(settings):raise
    if not text:
        if not llm.fallback_enabled(settings):raise WorkflowError('Personal story text generation failed')
        from .narrative_text import fallback_description
        text=fallback_description(lang,context['name'],'event',observed=context.get('observed_summary'))[:MAX_STORY];mode='template'
        if kind=='epilogue':text={'en':'A possible future, not a recorded fact. ','de':'Eine mögliche Zukunft, keine dokumentierte Tatsache. ','fr':'Un avenir possible, pas un fait enregistré. ','es':'Un futuro posible, no un hecho registrado. ','it':'Un futuro possibile, non un fatto registrato. '}.get(lang,'A possible future. ')+text
    with gear_lock,Session() as db:
        c=db.get(Character,payload['character_id']);j=db.get(Job,id);a=db.get(Account,owner)
        if not c or c.owner!=owner or c.deleted or c.enemy or not j or j.owner!=owner or not a:raise WorkflowError('Personal story target no longer available')
        if kind=='epilogue' and not epilogue_unlocked(db,a):raise WorkflowError('Campaign epilogue no longer unlocked')
        st=copy.deepcopy(c.state);st.setdefault('personal_stories',{})[kind]={'text':text,'language':lang,'mode':mode,'at':now(),'source_count':len(context['recorded_events'])}
        c.state=st;j.result={**result,'story_text':text,'mode':mode};j.status='complete';j.step='complete';j.updated=now();j.error=None;db.commit()
