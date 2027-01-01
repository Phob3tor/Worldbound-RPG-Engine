"""Optional factual character chronicle backed by the existing state.history.

Gameplay records special events only. Narrative text is generated strictly on
explicit request via the existing durable local ComfyUI text worker. Event
identity, timestamps and mechanical facts never depend on an LLM.
"""
from __future__ import annotations
import asyncio,copy,hashlib,json,math,os,re,secrets,time
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .auth import account
from .db import Account,Character,Job,Session,get_db,now,uid
from .gear_rules import gear_lock
from .content import read,current_pack,active_module_id

router=APIRouter(prefix='/api/characters')
KINDS={
 'recruited':('First recruitment','Erste Rekrutierung'),
 'first_victory':('First victory','Erster Kampfsieg'),
 'rank_advanced':('Rank advancement','Rangaufstieg'),
 'awakening':('Power Awakening','Erwachen der Kräfte'),
 'nemesis_defeated':('Nemesis defeated','Erzfeind besiegt'),
 'chapter_completed':('Campaign chapter completed','Kampagnenkapitel abgeschlossen'),
 'personal_challenge':('Personal challenge completed','Persönliche Herausforderung abgeschlossen'),
 'costume_unlocked':('Costume unlocked','Kostüm freigeschaltet'),
 'ability_mastered':('Ability mastered','Fähigkeit gemeistert'),
 'class_mastery':('Class mastery milestone','Klassenmeisterschaft erreicht'),
 'crisis_resolved':('City crisis resolved','Stadtkrise bewältigt'),
 'first_mission':('First successful mission','Erste erfolgreiche Mission'),
 'humanitarian_service':('Humanitarian service','Humanitärer Dienst'),
 'support_assignment':('Support assignment completed','Unterstützungsaufgabe abgeschlossen'),
 'international_cooperation':('International cooperation','Internationale Zusammenarbeit'),
 'campaign_completed':('Campaign completed','Kampagne abgeschlossen'),
 'personal_milestone':('Personal milestone','Persönlicher Meilenstein'),
 'expedition_completed':('Expedition completed','Expedition abgeschlossen'),
 'expedition_discovery':('Expedition discovery','Expeditionsentdeckung'),
 'expedition_hazard':('Environmental challenge overcome','Umweltgefahr überwunden'),
 'research_milestone':('Research milestone','Forschungsmeilenstein'),
 'restoration_milestone':('Restoration milestone','Restaurierungsmeilenstein'),
 'region_discovered':('Discovered region','Entdeckte Region'),
 'broadcast_production':('Broadcast production completed','Fernsehproduktion abgeschlossen'),
 'broadcast_shared_airing':('Shared broadcast appearance','Gemeinsamer Fernsehauftritt'),
 'broadcast_archive_recovery':('Recovered programme','Wiederhergestellte Sendung'),
 'carnival_performance':('Carnival performance completed','Zirkusvorstellung abgeschlossen'),
 'carnival_shared_stage':('Shared stage appearance','Gemeinsamer Bühnenauftritt'),
 'carnival_tour':('Carnival tour completed','Zirkustournee abgeschlossen'),
 'carnival_curiosity':('Discovered curiosity','Kuriosität entdeckt'),
 'neon_body_modification':('Body modification','Körpermodifikation')}
ALIASES={'crisis_completed':'crisis_resolved','city_crisis_resolved':'crisis_resolved','first_recruitment':'recruited','power_awakening':'awakening','promotion':'rank_advanced'}
MAX_EVENTS=256;MAX_PENDING=6;MAX_LORE=1200
LANGS={'en':'English','de':'German','fr':'French','es':'Spanish','it':'Italian'}
ID=re.compile(r'^chron_[a-f0-9]{24}$')
DETAIL_KEY=re.compile(r'^[a-z][a-z0-9_]{0,59}$')
_DEFAULT_AT=object()

def cfg():return read('chronicle',{})
def enabled():return bool(cfg().get('enabled',False))
def lore_enabled():return enabled() and bool(cfg().get('llm_enabled',True))
def _allowed(kind):
    c=cfg();return bool(c.get('enabled',False) and kind in c.get('events',list(KINDS)))
def validate(data):
    raw=data.get('chronicle',{})
    if not isinstance(raw,dict) or set(raw)-{'enabled','llm_enabled','events'}:raise ValueError('Invalid chronicle configuration')
    for key in ('enabled','llm_enabled'):
        if key in raw and type(raw[key]) is not bool:raise ValueError('Invalid chronicle flag')
    if 'events' in raw:
        values=raw['events']
        if not isinstance(values,list) or len(values)>len(KINDS) or any(not isinstance(x,str) or x not in KINDS for x in values) or len(values)!=len(set(values)):raise ValueError('Invalid chronicle event list')
    return raw

def _event_id(state,kind,key):
    # Stable even after profile export/import rewrites character IDs.
    return 'chron_'+hashlib.sha256(f'{state.get("seed",0)}|{kind}|{key}'.encode()).hexdigest()[:24]

def _details(raw):
    out={}
    if not isinstance(raw,dict):return out
    for k,v in list(raw.items())[:12]:
        if not isinstance(k,str) or not DETAIL_KEY.fullmatch(k):continue
        if isinstance(v,str):out[k]=v[:200]
        elif type(v) is bool:out[k]=v
        elif type(v) is int and -1_000_000_000<=v<=1_000_000_000:out[k]=v
        elif v is None:continue
    return out

def _event(state,kind,key,details,at):
    key=str(key)[:180]
    if at is not None and (type(at) not in (int,float) or not math.isfinite(at) or not 0<=at<=1e12):at=None
    return {'type':'chronicle','event':kind,'id':_event_id(state,kind,key),'key':key,'details':_details(details or {}),'at':at}

def record(state,kind,*,key='first',details=None,at=_DEFAULT_AT):
    """Record at most one special event per actual durable identity. Returns
    event or None if disabled/capped. Never calls a model or modifies stats.
    """
    kind=ALIASES.get(kind,kind)
    if kind not in KINDS or not _allowed(kind):return None
    events=state.setdefault('history',[])
    if not isinstance(events,list):return None
    event=_event(state,kind,key,details,time.time() if at is _DEFAULT_AT else at)
    existing=[h for h in events if isinstance(h,dict) and h.get('type')=='chronicle']
    old=next((x for x in existing if x.get('id')==event['id']),None)
    if old:return old
    if len(existing)>=MAX_EVENTS:return None
    events.append(event);return event

def validate_state(state):
    """Only new chronicle records receive these constraints. Old unrelated
    history entries are never altered or retroactively interpreted as lore.
    """
    raw=state.get('history',[])
    if not isinstance(raw,list):raise ValueError('Invalid character history')
    events=[h for h in raw if isinstance(h,dict) and h.get('type')=='chronicle'];seen=set()
    if len(events)>MAX_EVENTS:raise ValueError('Too many chronicle events')
    for e in events:
        if set(e)-{'type','event','id','key','details','at','lore'}:raise ValueError('Unknown chronicle event field')
        if e.get('event') not in KINDS or not isinstance(e.get('id'),str) or not ID.fullmatch(e['id']) or e['id'] in seen:raise ValueError('Invalid chronicle event identity')
        seen.add(e['id'])
        if not isinstance(e.get('key'),str) or len(e['key'])>180 or not isinstance(e.get('details'),dict) or _details(e['details'])!=e['details']:raise ValueError('Invalid chronicle event facts')
        if e['id']!=_event_id(state,e['event'],e['key']):raise ValueError('Chronicle event identity does not match facts')
        at=e.get('at')
        if at is not None and (type(at) not in (int,float) or not math.isfinite(at) or not 0<=at<=1e12):raise ValueError('Invalid chronicle event date')
        lore=e.get('lore')
        if lore is not None:
            if not isinstance(lore,dict) or set(lore)!={'text','language','mode','at'} or not isinstance(lore['text'],str) or not 1<=len(lore['text'])<=MAX_LORE or lore['language'] not in LANGS or lore['mode'] not in ('mock','live','template') or type(lore['at']) not in (int,float) or not math.isfinite(lore['at']) or not 0<=lore['at']<=1e12:raise ValueError('Invalid chronicle lore')


def chapter_completion(db,a,battle):
    if not _allowed('chapter_completed') or battle.get('winner')!='A' or not battle.get('mission'):return None
    from .arena import progress,mission_list
    _,completed=progress(db,a);done=set(completed);mid=battle['mission']
    if mid in done:return None
    for chapter in mission_list(db,a):
        ids={m['id'] for m in chapter.get('missions',[])}
        if mid in ids and ids<=done|{mid}:return {'id':chapter['id'],'name':chapter['name']}
    return None

def record_settled_battle(state,battle,battle_id,win,chapter=None,previous_mastery=None):
    """Called exactly once per real rewarded settlement, never practice or
    simulations; the caller has already updated progression counters.
    """
    if not enabled() or not win or battle.get('mode')=='training':return
    from .personal_background import config as personal_config,record_milestone
    bg=personal_config()
    if bg and battle.get('mission'):
        mission=str(battle['mission'])
        title=next((m.get('name',mission) for ch in read('campaign',[]) for m in ch.get('missions',[]) if m['id']==mission),mission)
        record_milestone(state,'first_mission','first',title)
        networks={x.get('faction_id') for x in battle.get('original_a',[]) if x.get('faction_id')}
        if len(networks)>1:record_milestone(state,'international_cooperation','first','Successful shared campaign mission')
        if mission==bg.get('epilogue_mission'):record_milestone(state,'campaign_completed','first',title)
    if state.get('combat',{}).get('wins')==1:
        record(state,'first_victory',details={'mode':battle.get('mode','battle'),'battle':str(battle_id)})
    if chapter:
        record(state,'chapter_completed',key=chapter['id'],details={'chapter':chapter['name'],'mission':str(battle.get('mission',''))})
    if battle.get('mode') in ('daily_boss','weekly_challenge','bounty'):
        ch=battle.get('challenge',{});bounty=battle.get('bounty',{})
        challenge_id=ch.get('id') or battle.get('bounty_slot') or battle.get('challenge_id') or battle.get('mode')
        day=ch.get('period') or ch.get('day') or battle.get('bounty_day') or ''
        record(state,'personal_challenge',key=f'{battle["mode"]}:{challenge_id}:{day}',details={'challenge':str(ch.get('name') or bounty.get('name') or challenge_id),'mode':battle['mode']})
    if previous_mastery is not None:
        from .mastery import view
        current=view(state)
        if current['tier']>previous_mastery:
            record(state,'class_mastery',key=f'{state["archetype"]}:{current["tier"]}',details={'class':state['archetype'],'tier':current['tier']})


def _summary(e,lang):
    d=e['details'];kind=e['event'];de=lang=='de'
    if kind=='recruited':return ('Wurde als Rang '+str(d.get('rank','?'))+' rekrutiert.' if de else 'Recruited at rank '+str(d.get('rank','?'))+'.')
    if kind=='rank_advanced':return ('Erreichte Rang ' if de else 'Reached rank ')+str(d.get('rank','?'))+'.'
    if kind=='awakening':return f'{d.get("stage_de" if de else "stage","")} · {d.get("path_de" if de else "path","")}'
    if kind=='chapter_completed':return (('Kapitel abgeschlossen: ' if de else 'Chapter completed: ')+str(d.get('chapter',''))).strip()
    if kind=='nemesis_defeated':return (('Erzfeind besiegt: ' if de else 'Nemesis defeated: ')+str(d.get('nemesis',''))).strip()
    if kind=='personal_challenge':return (('Herausforderung: ' if de else 'Challenge: ')+str(d.get('challenge',''))).strip()
    if kind=='costume_unlocked':return (('Kostüm: ' if de else 'Costume: ')+str(d.get('costume',''))).strip()
    if kind=='ability_mastered':return (('Fähigkeit: ' if de else 'Ability: ')+str(d.get('ability',''))).strip()
    if kind=='class_mastery':return (('Klassenmeisterschaft: Stufe ' if de else 'Class mastery: tier ')+str(d.get('tier','?'))).strip()
    if kind=='crisis_resolved':return (('Krise: ' if de else 'Crisis: ')+str(d.get('crisis',d.get('name','')))).strip()
    if kind=='neon_body_modification':
        forms=read('species',{})
        old=forms.get(d.get('previous_form'),{}).get('name',str(d.get('previous_form','?')))
        new=forms.get(d.get('current_form'),{}).get('name',str(d.get('current_form','?')))
        return ('Körperkonfiguration geändert' if de else 'Body configuration changed')+' · '+old+' → '+new+' · '+str(d.get('installed',0))+(' installiert' if de else ' installed')
    if kind=='first_victory' and d.get('mode'):return (('Erster Sieg im Modus ' if de else 'First win in mode ')+str(d['mode'])).strip()
    if kind in ('first_mission','humanitarian_service','support_assignment','international_cooperation','campaign_completed','personal_milestone','expedition_completed','expedition_discovery','expedition_hazard','research_milestone','restoration_milestone','region_discovered','broadcast_production','broadcast_shared_airing','broadcast_archive_recovery','carnival_performance','carnival_shared_stage','carnival_tour','carnival_curiosity','neon_body_modification') and d.get('label'):return str(d['label'])+(' · '+str(d['region']) if d.get('region') else '')
    return KINDS[kind][1 if de else 0]


def events_for(c):
    """Project only facts that are already stored (creation time, first win
    count, promotion records). Older records without dates show unknown date;
    merely opening the dossier never mutates the character or spends resources.
    """
    if not enabled():return []
    state=c.state;out={};history=state.get('history',[])
    for h in history:
        if isinstance(h,dict) and h.get('type')=='chronicle' and h.get('event') in KINDS and _allowed(h['event']):out[h['id']]=copy.deepcopy(h)
    def add(kind,key,details,at=None):
        if not _allowed(kind):return
        e=_event(state,kind,key,details,at);out.setdefault(e['id'],e)
    add('recruited','first',{'rank':state.get('original_rank',c.rank)},c.created)
    if state.get('combat',{}).get('wins',0)>0:add('first_victory','first',{})
    from .awakening import milestone_for
    for h in history:
        if not isinstance(h,dict):continue
        if h.get('type')=='promotion' and type(h.get('to')) is int:
            add('rank_advanced',f'rank:{h["to"]}',{'rank':h['to']},h.get('at'))
        if h.get('type')=='talent' and isinstance(h.get('id'),str):
            info=milestone_for(h['id'])
            if info:add('awakening',h['id'],info,h.get('at'))
    # Stable oldest-to-newest chronology; events with unknown timestamp remain
    # marked unknown at the bottom, not given an invented date.
    rows=sorted(out.values(),key=lambda x:(x['at'] is None,x['at'] or 0,x['id']))
    return [{**e,'name':KINDS[e['event']][0],'name_de':KINDS[e['event']][1],'summary':_summary(e,'en'),'summary_de':_summary(e,'de')} for e in rows]


def view(db,a,c):
    if not enabled():return {'enabled':False,'llm_enabled':False,'events':[]}
    events=events_for(c);latest={}
    jobs=db.scalars(select(Job).where(Job.owner==a.id,Job.payload['chronicle_lore'].as_boolean()==True,Job.payload['character_id'].as_string()==c.id).order_by(Job.created.desc()).limit(MAX_EVENTS*2))
    for j in jobs:
        id=j.payload.get('event_id')
        if id not in latest:latest[id]={'id':j.id,'status':j.status,'step':j.step,'error':str(j.error or '')[:800]}
    for e in events:
        if e['id'] in latest:e['generation']=latest[e['id']]
    return {'enabled':True,'llm_enabled':lore_enabled(),'events':events}

@router.get('/{id}/chronicle')
def character_view(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own
    return view(db,a,own(db,id,a.id,True))

class LoreRequest(BaseModel):
    language:str|None=Field(default=None,max_length=8)

@router.post('/{id}/chronicle/{event_id}/lore')
def request_lore(id:str,event_id:str,b:LoreRequest,db=Depends(get_db),a:Account=Depends(account)):
    from .roster import own
    if not lore_enabled():raise HTTPException(409,'Chronicle storytelling disabled for this module')
    if not ID.fullmatch(event_id):raise HTTPException(404,'Unknown chronicle event')
    from .jobs import queue_lock
    with queue_lock,gear_lock:
        c=own(db,id,a.id);db.refresh(c)
        if c.enemy:raise HTTPException(409,'Only owned recruits can receive chronicle lore')
        found=next((e for e in events_for(c) if e['id']==event_id),None)
        if not found:raise HTTPException(404,'Chronicle event not found')
        existing=list(db.scalars(select(Job).where(Job.owner==a.id,Job.payload['chronicle_lore'].as_boolean()==True,Job.status.in_(['queued','running']))))
        if any(j.payload.get('character_id')==id and j.payload.get('event_id')==event_id for j in existing):raise HTTPException(409,'Story already queued')
        if len(existing)>=MAX_PENDING:raise HTTPException(409,'Chronicle text queue is full')
        lang=b.language or a.settings.get('bio_language','en')
        if lang not in LANGS:raise HTTPException(422,'Unknown narrative language')
        state=copy.deepcopy(c.state)
        # Persist an actually documented projected event only on explicit lore
        # request, so the resulting narration has a stable event destination.
        event=record(state,found['event'],key=found['key'],details=found['details'],at=found['at'])
        if not event:raise HTTPException(409,'Chronicle has reached its event limit')
        c.state=state
        from .narrative_text import member_context,compact_facts
        context=compact_facts({'name':c.name,'class':c.archetype,'event':found['name'],'facts':found['details'],'observed_summary':found['summary_de' if lang=='de' else 'summary'],'participant':member_context(c.state)},6500)
        settings=copy.deepcopy(a.settings);settings['bio_language']=lang
        job=Job(id=uid(),owner=a.id,status='queued',payload={'chronicle_lore':True,'queue_hidden':True,'test':True,'generation':'bio','module_id':active_module_id(),'content_pack':current_pack(),
               'settings':settings,'seed':secrets.randbelow(2147483648),'character_id':id,'event_id':event_id,'context':context,'language':lang},result={})
        db.add(job);db.commit();return view(db,a,c)


def _graph(settings,context,seed,lang,attempt=0,truncated=False):
    from . import llm_management as llm
    from .comfy import profile_graph,WorkflowError
    system='''Write a short fictional RPG chronicle entry for the one documented character event below. Use only its supplied identity and facts. You may add atmosphere, feelings or evocative language, but do not invent additional events, opponents, powers, traits, stats or achievements. Return one complete JSON object with the description string containing 1–3 short sentences, and no instructions, Markdown or numerical game rules. For compatibility with the local biography workflow include first_name Chronicle, last_name Entry, alias empty string, personality Narrative, biography Fictional chronicle, motivation None, quote empty string, specialization_tags empty list.'''
    prompt=f'WORLDBOUND_CHRONICLE. Write the event description in {LANGS[lang]}. Return JSON only. Event: '+json.dumps(context,ensure_ascii=False)
    params=llm.llm_params(settings,system,prompt,seed,token_cap=512,attempt=attempt,truncated=truncated)
    name=llm.profile_name(settings);p,g,_=profile_graph(name,settings.get('workflow_overrides',{}).get(name),params)
    if p['kind']!='bio':raise WorkflowError('Wrong chronicle text workflow')
    return p,g


async def execute_job(id,owner,payload,result):
    from .jobs import update,client
    from .comfy import WorkflowError,extract_output,validate_graph
    from .gear_generation import parse_description
    from . import llm_management as llm
    from .generation_timing import begin_phase
    if not lore_enabled():raise WorkflowError('Chronicle storytelling disabled')
    settings=payload['settings'];lang=payload['language'];context=payload['context'];cl=client(settings);cl.timeout=llm.timeout(settings)
    begin_phase('text',settings)
    pid=result.get('chronicle_prompt_id')
    if result.get('chronicle_submitting') and not pid:raise WorkflowError('Chronicle interrupted during submission; generate again to retry safely')
    mode=settings.get('comfy_mode','mock')
    first=int(result.get('chronicle_attempt',0));attempts=llm.retry_count(settings)
    text=None
    for attempt in range(first,attempts):
        profile,graph_object=_graph(settings,context,payload['seed'],lang,attempt,result.get('chronicle_truncated',False))
        if not pid:
            errors=validate_graph(graph_object,await cl.objects())
            if errors:raise WorkflowError('; '.join(errors)[:800])
            result.update(chronicle_submitting=True,chronicle_attempt=attempt);update(id,step='chronicle: submitting',result=result)
            pid=await cl.submit(graph_object)
            result.update(chronicle_submitting=False,chronicle_prompt_id=pid);update(id,step='chronicle: submitted',result=result)
        outputs=await cl.wait(pid,lambda step:update(id,step='chronicle: '+step,result=result));raw=extract_output(outputs,profile)
        try:text=parse_description(raw)[:MAX_LORE].strip();break
        except WorkflowError:
            result.update(chronicle_prompt_id=None,chronicle_attempt=attempt+1,chronicle_truncated=llm.likely_truncated(raw,llm.extract_metrics(outputs,profile)))
            pid=None;update(id,step='chronicle: retry text',result=result)
            if attempt==attempts-1 and not llm.fallback_enabled(settings):raise
    if not text:
        if not llm.fallback_enabled(settings):raise WorkflowError('Chronicle text generation failed')
        from .narrative_text import fallback_description
        text=fallback_description(lang,context["name"],"event",observed=context["observed_summary"])[:MAX_LORE];mode='template'
    with gear_lock,Session() as db:
        c=db.get(Character,payload['character_id']);j=db.get(Job,id)
        if not c or c.owner!=owner or c.deleted or not j or j.owner!=owner:raise WorkflowError('Chronicle target no longer available')
        state=copy.deepcopy(c.state);event=next((e for e in state.get('history',[]) if isinstance(e,dict) and e.get('type')=='chronicle' and e.get('id')==payload['event_id']),None)
        if not event:raise WorkflowError('Chronicle event no longer available')
        event['lore']={'text':text,'language':lang,'mode':mode,'at':now()};c.state=state
        j.result={**result,'chronicle_text':text,'mode':mode};j.status='complete';j.step='complete';j.updated=now();j.error=None;db.commit()
