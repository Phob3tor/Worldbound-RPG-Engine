"""Bounded installation and owner diagnostics. Never export raw prompts, URLs,
credentials, private paths, request payloads, or cross-profile identifiers."""
from __future__ import annotations
import asyncio,collections,hashlib,hmac,json,logging,os,re,secrets,shutil,stat,time
from logging.handlers import RotatingFileHandler
from pathlib import Path
from threading import RLock
from fastapi import APIRouter,Depends,HTTPException,Request
from pydantic import BaseModel
from sqlalchemy import select,func,text
from . import __version__,global_art
from .auth import account
from .config import DATA,MEDIA,MODULES
from .db import Account,Entry,Job,GenerationTiming,Media,Character,Session,get_db
from .module_registry import discover
from .comfy import ComfyClient,load_profiles,profile_graph,validate_graph
from .content import module_scope

router=APIRouter()
START=time.monotonic();LOCK=RLock();EVENTS=collections.deque(maxlen=256);DURATIONS=collections.deque(maxlen=2048)
SCAN_TTL=30.0;SCAN_CACHE=None;SCAN_LOCK=RLock();SECRET=secrets.token_bytes(32)
TEMP_AGE=86400
TEMP_RE=re.compile(r'^\.(?:global-art|media|lore|index|approved|image)-[A-Za-z0-9_]{8,20}\.tmp$')
IMAGE_RE=re.compile(r'^(?:wb-)?([a-f0-9]{32})(?:\.thumb)?\.(?:jpg|jpeg|webp|png)$')
MAX_FILES=300000
_EVENT_LOG=None
def _record(event):
    global _EVENT_LOG
    EVENTS.append(event)
    # The optional diagnostic log records only fixed categories and numeric
    # status codes, rotated independently of the server access log.
    try:
        if _EVENT_LOG is None:
            log_dir=DATA/'logs'
            if log_dir.is_symlink():return
            log_dir.mkdir(exist_ok=True)
            file=log_dir/'diagnostics.log'
            if file.is_symlink():return
            _EVENT_LOG=RotatingFileHandler(file,maxBytes=256*1024,backupCount=2,encoding='utf-8')
        record=logging.LogRecord('worldbound.diagnostics',logging.ERROR if event['level']=='error' else logging.WARNING,'',0,json.dumps(event,separators=(',',':')),(),None)
        _EVENT_LOG.emit(record)
    except OSError:pass

def error_code(message):
    s=str(message or '').casefold()
    if any(v in s for v in ('timeout','timed out')):return 'timeout'
    if any(v in s for v in ('connect','unreachable','network','requesterror','httpstatuserror')):return 'connection'
    if any(v in s for v in ('json','schema','validation','invalid biography','complete biography')):return 'validation'
    if any(v in s for v in ('model','node','workflow','rejected')):return 'workflow'
    if any(v in s for v in ('disk','space','permission','file','image')):return 'storage'
    if any(v in s for v in ('interrupted','ambiguous','submitting')):return 'interrupted'
    return 'generation_failed'
async def observe_request(req,call):
    if not req.url.path.startswith('/api/'):return await call(req)
    start=time.monotonic();status=500
    try:
        res=await call(req);status=res.status_code;return res
    finally:
        elapsed=(time.monotonic()-start)*1000
        # Public diagnostics retain response status codes and timings only.
        # Neither raw URLs nor arbitrary exception messages are persisted.
        with LOCK:
            DURATIONS.append(elapsed)
            if status>=500:_record({'at':round(time.time()),'service':'api','level':'error','code':'server_error','status':status})
            elif status in (409,422,429):_record({'at':round(time.time()),'service':'api','level':'warning','code':'request_rejected','status':status})

def _usage():
    try:
        import resource
        r=resource.getrusage(resource.RUSAGE_SELF)
        peak=int(r.ru_maxrss*(1 if os.uname().sysname=='Darwin' else 1024))
        rss=None
        try:
            values=Path('/proc/self/status').read_text().splitlines()
            rss=next(int(s.split()[1])*1024 for s in values if s.startswith('VmRSS:'))
        except (OSError,ValueError,StopIteration):pass
        return {'rss_bytes':rss,'peak_rss_bytes':peak,'cpu_seconds':round(r.ru_utime+r.ru_stime,2)}
    except (ImportError,OSError,AttributeError):return {'rss_bytes':None,'peak_rss_bytes':None,'cpu_seconds':None}

def _stat(p):
    try:
        st=p.lstat()
        return st if stat.S_ISREG(st.st_mode) else None
    except OSError:return None

def _safe_temp(p):
    return TEMP_RE.fullmatch(p.name) is not None

def _walk(root):
    if not root.is_dir() or root.is_symlink():return
    for folder,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[d for d in dirs if not (Path(folder)/d).is_symlink()]
        for name in files:
            p=Path(folder)/name
            st=_stat(p)
            if st is not None:yield p,st

def _shared_types(root):
    import json
    p=root/'assets'/'generated'/'index.json'
    try:
        st=_stat(p)
        if st is None or st.st_size>64*1024*1024:return {}
        data=json.loads(p.read_text())
        result={}
        for key,row in data.items():
            ident=row.get('id') if isinstance(row,dict) else None
            if not isinstance(ident,str):continue
            base=key.split('|',1)[0].split(':',1)[0]
            category={'enemy':'enemy_portraits','background':'backgrounds'}.get(base,'icons')
            if base=='background':
                key2=key.split('|',1)[-1].split(':',1)[0]
                from .mission_backgrounds import ICON_TYPES
                if key2 in ICON_TYPES:category='icons'
            result[ident]=category
        return result
    except (OSError,ValueError,AttributeError,TypeError):return {}

def scan_storage(force=False):
    global SCAN_CACHE
    with SCAN_LOCK:
        if not force and SCAN_CACHE and time.monotonic()-SCAN_CACHE[0]<SCAN_TTL:return SCAN_CACHE[1]
        totals=collections.defaultdict(lambda:{'files':0,'bytes':0})
        private_types={};private_modules={};private_by_module=collections.defaultdict(lambda:collections.defaultdict(lambda:{'files':0,'bytes':0}))
        try:
            with Session() as db:
                for owner,mid in db.execute(select(Account.id,Account.module_id)):
                    private_modules[owner]=mid
                for ident,filename in db.execute(select(Media.id,Media.filename).limit(MAX_FILES)):
                    name=filename.casefold()
                    private_types[ident]=('equipment_images' if name.startswith(('gear-','implant-','artifact-')) else 'enemy_portraits' if name.startswith('enemy-') else 'backgrounds' if name.startswith('location-') else 'icons' if name.startswith('icon-') else 'profile_images' if name.startswith('profile-avatar') else 'character_portraits' if name=='portrait.jpg' else 'other_private_media')
                for ident in db.scalars(select(Character.portrait).where(Character.portrait.is_not(None)).limit(MAX_FILES)):
                    if ident in private_types:private_types[ident]='character_portraits'
                for ident in db.scalars(select(Account.settings['avatar'].as_string())):
                    if ident in private_types:private_types[ident]='profile_images'
        except Exception:private_types={}
        modules={};seen=set();count=0;complete=True
        def add(cat,st):
            totals[cat]['files']+=1;totals[cat]['bytes']+=st.st_size
        def once(st):
            nonlocal count,complete
            key=(st.st_dev,st.st_ino)
            if key in seen:return False
            if count>=MAX_FILES:complete=False;return False
            seen.add(key);count+=1;return True
        private_bytes=0
        for p,st in _walk(DATA):
            if p.is_relative_to(MODULES):continue
            if not once(st):
                if not complete:break
                continue
            rel=p.relative_to(DATA);parts=rel.parts
            if _safe_temp(p) or p.name.endswith('.tmp'):cat='temporary'
            elif p.name.endswith(('.sqlite3','.sqlite3-wal','.sqlite3-shm','.db','.sqlite')):cat='databases'
            elif p.name.endswith(('.log','.log.1','.log.2')) or 'logs' in parts:cat='logs'
            elif 'cache' in parts or 'caches' in parts:cat='caches'
            elif parts[0]=='media':cat=private_types.get(p.name.split('.')[0],'other_private_media')
            elif parts[0]=='backups':cat='backups'
            else:cat='other_data'
            add(cat,st)
            if parts[0]=='media' and cat!='temporary':
                private_bytes+=st.st_size
                if len(parts)>2 and parts[1] in private_modules:
                    item=private_by_module[private_modules[parts[1]]][cat];item['files']+=1;item['bytes']+=st.st_size
        for mid,rec in discover().items():
            root=MODULES/mid;types=_shared_types(root);row={'bytes':0,'generated_bytes':0,'files':0,'categories':collections.defaultdict(lambda:{'files':0,'bytes':0})}
            for p,st in _walk(root):
                if not once(st):
                    if not complete:break
                    continue
                row['bytes']+=st.st_size;row['files']+=1
                rel=p.relative_to(root)
                if rel.parts[:2]!=('assets','generated'):continue
                row['generated_bytes']+=st.st_size
                stem=p.name.split('.')[0]
                cat='temporary' if _safe_temp(p) or p.name.endswith('.tmp') else types.get(stem,'other_generated')
                row['categories'][cat]['bytes']+=st.st_size;row['categories'][cat]['files']+=1;add(cat,st)
            row['private_media_bytes']=sum(x['bytes'] for x in private_by_module[mid].values())
            for k,v in private_by_module[mid].items():
                row['categories'][k]['bytes']+=v['bytes'];row['categories'][k]['files']+=v['files']
            row['categories']=dict(row['categories']);modules[mid]=row
        try:
            d=shutil.disk_usage(DATA);disk={'total_bytes':d.total,'used_bytes':d.used,'free_bytes':d.free}
        except OSError:disk={'total_bytes':None,'used_bytes':None,'free_bytes':None}
        result={'disk':disk,'categories':dict(totals),'modules':modules,'files_scanned':count,'complete':complete,'scanned_at':time.time(),
                'generated_bytes':sum(r['generated_bytes'] for r in modules.values())+private_bytes}
        SCAN_CACHE=(time.monotonic(),result);return result

def _direct_files(root):
    if not root.is_dir() or root.is_symlink():return
    try:
        for p in root.iterdir():
            st=_stat(p)
            if st is not None:yield p,st
    except OSError:return

def _tmp_rows():
    # Allowlist the randomized names generated by atomic writes; no actual
    # images, thumbnails, indexes, backups, user logs or unknown .tmp files.
    roots=[DATA,MEDIA]
    for mid in discover():
        module=MODULES/mid
        if not any(x.is_symlink() for x in (module,module/'assets',module/'assets'/'generated')):roots.append(module/'assets'/'generated')
    rows=[];cutoff=time.time()-TEMP_AGE
    for root in roots:
        if root==MEDIA:
            try:folders=[p for p in root.iterdir() if re.fullmatch('[a-f0-9]{32}',p.name) and not p.is_symlink() and p.is_dir()]
            except OSError:folders=[]
        else:folders=[root]
        for folder in folders:
            for p,st in _direct_files(folder):
                if not _safe_temp(p) or st.st_mtime>=cutoff or st.st_nlink!=1:continue
                rows.append((p,st))
    return sorted(rows,key=lambda x:str(x[0]))

def _cleanup_summary(rows):
    by=collections.defaultdict(lambda:{'files':0,'bytes':0})
    for p,st in rows:
        key=p.name.split('-')[0].lstrip('.');by[key]['files']+=1;by[key]['bytes']+=st.st_size
    stamp='\n'.join(f'{p}|{s.st_dev}|{s.st_ino}|{s.st_size}|{s.st_mtime_ns}' for p,s in rows)
    token=hmac.new(SECRET,stamp.encode(),hashlib.sha256).hexdigest()
    return {'files':len(rows),'bytes':sum(s.st_size for _,s in rows),'types':dict(by),'token':token,'policy':'stale_atomic_temporary_only','minimum_age_seconds':TEMP_AGE}
@router.get('/api/global-art/diagnostics/cleanup')
def cleanup_preview(_=Depends(global_art.authorized)):
    return _cleanup_summary(_tmp_rows())

class Cleanup(BaseModel):
    token:str
    confirm:bool=False
@router.post('/api/global-art/diagnostics/cleanup')
def cleanup(c:Cleanup,_=Depends(global_art.authorized)):
    from .media import media_lock
    from .shared_assets import LOCK as shared_lock
    from .gear_rules import gear_lock
    global SCAN_CACHE
    if not c.confirm:raise HTTPException(422,'Confirm the exact preview first')
    # Match the order of ordinary atomic image persistence.
    with gear_lock,shared_lock,global_art.LOCK,media_lock:
        rows=_tmp_rows();summary=_cleanup_summary(rows)
        if not hmac.compare_digest(c.token,summary['token']):raise HTTPException(409,'Cleanup preview changed; refresh it')
        removed=freed=0
        for p,old in rows:
            st=_stat(p)
            if st is None or (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)!=(old.st_dev,old.st_ino,old.st_size,old.st_mtime_ns):continue
            try:p.unlink();removed+=1;freed+=st.st_size
            except OSError:continue
    with SCAN_LOCK:SCAN_CACHE=None
    return {'removed':removed,'bytes':freed,'skipped':len(rows)-removed}

def _queue_counts(db,owner=None):
    query=select(Job.status,func.count(Job.id)).group_by(Job.status)
    if owner:query=query.where(Job.owner==owner)
    counts=dict(db.execute(query).all())
    q=select(Entry.data['generation']['status'].as_string(),func.count(Entry.id)).where(Entry.kind.in_(('gear','enemy_portrait','mission_background','relationship','discovery_artifact','implant'))).group_by(Entry.data['generation']['status'].as_string())
    if owner:q=q.where(Entry.owner==owner)
    for status,n in db.execute(q):
        if status in ('queued','running','complete','failed','cancelled','paused'):counts[status]=counts.get(status,0)+n
    return {k:int(counts.get(k,0)) for k in ('queued','running','complete','failed','cancelled','paused')}

def _timing(db,owner):
    q=select(GenerationTiming).where(GenerationTiming.owner==owner).order_by(GenerationTiming.updated.desc()).limit(500)
    stats={k:{'seconds':0.,'outputs':0,'failed':0,'complete':0,'running':0} for k in ('image','text')}
    for row in db.scalars(q):
        for phase in row.data.get('phases',{}).values():
            key=phase.get('phase')
            if key not in stats:continue
            v=stats[key];status=phase.get('status')
            if status in ('failed','complete','running'):v[status]+=1
            if status=='complete' and not phase.get('partial_observation') and phase.get('outputs',0)>0:
                v['outputs']+=phase['outputs'];v['seconds']+=phase.get('seconds',0)
    return {k:{'samples':v['outputs'],'average_seconds':round(v['seconds']/v['outputs'],2) if v['outputs'] else None,'failure_rate':round(v['failed']/(v['failed']+v['complete']),4) if v['failed']+v['complete'] else None,'running_observations':v['running']} for k,v in stats.items()}

def _model_display(value):
    # A model filename, never a path, URL, credentials or arbitrary setting.
    if not isinstance(value,str):return None
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_. +()-]{0,160}\.(?:gguf|safetensors|ckpt|pt|bin|json)',value.split('/')[-1],re.I):return None
    parts=value.split('/')
    if len(parts)==2 and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_. +()-]{0,160}',parts[0]):return value
    return parts[-1]

async def _probe(cfg,profile=False):
    out={'reachable':None,'nodes_available':None,'remote_pending':None,'remote_running':None,'workflows':[]}
    try:
        if profile:
            from .jobs import client
            cl=client(cfg)
        else:
            c=global_art._connections().get(cfg.get('connection'))
            if not c:return out
            cl=ComfyClient(c[1])
        async with asyncio.timeout(8):
            await cl.get('/system_stats');out['reachable']=True
            try:
                q=await cl.get('/queue');out['remote_pending']=len(q['queue_pending']) if isinstance(q.get('queue_pending'),list) else None;out['remote_running']=len(q['queue_running']) if isinstance(q.get('queue_running'),list) else None
            except Exception:pass
            try:
                objs=await cl.objects();out['nodes_available']=len(objs)
                names=[cfg.get('portrait_profile')]
                if profile:
                    from .llm_management import profile_name
                    names.append(profile_name(cfg))
                for name in names:
                    try:
                        p,g,_=profile_graph(name,cfg.get('workflow_overrides',{}).get(name),cfg)
                        errors=validate_graph(g,objs)
                        out['workflows'].append({'kind':p.get('kind'),'configured':True,'valid':not errors,'issue_count':len(errors)})
                    except Exception:out['workflows'].append({'configured':False,'valid':False,'issue_count':None})
            except Exception:pass
    except Exception:out['reachable']=False if out['reachable'] is None else out['reachable']
    return out

@router.get('/api/global-art/diagnostics')
async def installation(probe:bool=False,_=Depends(global_art.authorized),db=Depends(get_db)):
    with LOCK:
        durations=list(DURATIONS);events=list(EVENTS)[-30:]
    with global_art.LOCK:
        state=global_art._state();cfg=dict(state['settings']);plan=global_art._public_plan(state.get('plan'))
    storage=await asyncio.to_thread(scan_storage)
    modules=[{'id':k,'valid':v.get('valid') is True} for k,v in discover().items()]
    try:revision=db.execute(text('SELECT version_num FROM alembic_version')).scalar()
    except Exception:revision=None
    return {'version':__version__,'schema':revision,'modules':modules,'profiles':db.scalar(select(func.count(Account.id))),'uptime_seconds':round(time.monotonic()-START),
            'resources':_usage(),'api':{'mean_ms':round(sum(durations)/len(durations),2) if durations else None,'samples':len(durations),'events':events},
            'storage':storage,'global_queue':{k:plan.get(k) for k in ('status','total','completed','skipped','failed','remaining','average_seconds','eta_seconds','counts')} if plan else None,
            'queue_totals':None,'comfy':await _probe(cfg) if probe else {'reachable':None},'llm':{'reachable':None,'model':None},'installation_connection':cfg.get('connection') if cfg.get('connection') in ('external','managed','local','mock','configured') else None}

@router.get('/api/diagnostics/profile')
async def profile_diagnostics(probe:bool=False,db=Depends(get_db),a:Account=Depends(account)):
    from .llm_management import profile_name,resolved_parameters
    from .generation_settings import normalize_generation_settings
    s=normalize_generation_settings(a.settings);timing=_timing(db,a.id)
    rows=db.scalars(select(Job).where(Job.owner==a.id,Job.status=='failed').order_by(Job.updated.desc()).limit(30)).all()
    failures=[{'id':j.id,'at':j.updated,'code':error_code(j.error),'level':'error','service':'generation','module':a.module_id} for j in rows]
    pending={'text':0,'image':0};running={'text':0,'image':0}
    # Avoid expensive graph fingerprint work in this summary; classify task by
    # actual persisted job category and known phase completion.
    for j in db.scalars(select(Job).where(Job.owner==a.id,Job.status.in_(('queued','running'))).limit(5000)):
        p=j.payload or {};r=j.result or {}
        text_only=any(p.get(k) for k in ('llm_lab','chronicle_lore','personal_story')) or (p.get('rivalry_art') and p.get('phase')!='image')
        image_only=any(p.get(k) for k in ('profile_avatar','private_art_kind','asset_preview','vehicle_art','flux_test','costume_art')) or (p.get('rivalry_art') and p.get('phase')=='image')
        needs_text=not image_only and (text_only or p.get('generation','full') in ('full','bio')) and not r.get('identity')
        needs_image=not text_only and (image_only or p.get('generation','full') in ('full','portrait')) and not r.get('portrait')
        current='text' if needs_text and ('bio' in j.step or 'text' in j.step or 'lore' in j.step or not needs_image) else 'image' if needs_image else None
        for key,needed in (('text',needs_text),('image',needs_image)):
            if needed:(running if j.status=='running' and key==current else pending)[key]+=1
    entry_kinds=('gear','enemy_portrait','mission_background','relationship','discovery_artifact','implant')
    for e in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind.in_(entry_kinds),Entry.data['generation']['status'].as_string().in_(('queued','running','failed'))).limit(5000)):
        g=e.data.get('generation',{});state=g.get('status')
        if state=='failed':
            if len(failures)<30:failures.append({'id':e.id,'at':g.get('updated',e.created),'code':error_code(g.get('error')),'level':'error','service':'generation','module':a.module_id})
            continue
        if e.kind=='relationship':needs_text=True;needs_image=False
        elif e.kind=='enemy_portrait':needs_text=False;needs_image=True
        elif e.kind=='mission_background':needs_text=g.get('task') in ('lore','both') and g.get('lore_status')!='complete';needs_image=g.get('task','image') in ('image','both') and not g.get('image_done')
        else:needs_text=not g.get('portrait_only') and not (g.get('lore_done') or g.get('description_generated'));needs_image=not g.get('image_done') and (not e.data.get('image') or g.get('replace') or g.get('regenerate_portrait'))
        current='text' if needs_text and (not needs_image or 'lore' in str(g.get('step','')) or 'text' in str(g.get('step',''))) else 'image' if needs_image else None
        for key,needed in (('text',needs_text),('image',needs_image)):
            if needed:(running if state=='running' and key==current else pending)[key]+=1
    try:
        q=await _probe(s,True) if probe else {'reachable':None}
    except Exception:q={'reachable':False}
    model=_model_display(resolved_parameters(s).get('llm_model'))
    bio=next((v for v in q.get('workflows',[]) if v.get('kind')=='bio'),None)
    failures.sort(key=lambda x:x['at'] or 0,reverse=True)
    return {'version':__version__,'module':a.module_id,'counts':_queue_counts(db,a.id),'timing':timing,'pending_phases':pending,'running_phases':running,'recent_failures':failures,'comfy':q,'llm':{'reachable':q.get('reachable') if bio and bio.get('valid') is True else None,'workflow_valid':bio.get('valid') if bio else None,'model':model},'report_note':'Only owner-scoped redacted categories and identifiers; no raw request, prompts, paths or credentials.'}
