import {useState} from 'react';
import {Activity,RefreshCw,Download,HardDrive,AlertTriangle} from 'lucide-react';
import {t} from './i18n';
import {api} from './api';
import './Diagnostics.css';

const bytes=(v:any)=>v==null?'—':new Intl.NumberFormat(undefined,{maximumFractionDigits:2}).format(v/1048576)+' MiB';
const val=(v:any,unit='')=>v==null?'—':String(v)+unit;
const human=(v:string)=>t(String(v).replaceAll('_',' '));
const status=(v:any)=>v==null?t('Not measured'):v?t('Available'):t('Unavailable');
async function installation(path='',method='GET',body?:unknown){
 const r=await fetch('/api/global-art/diagnostics'+path,{method,headers:{'X-WB-Art-Operator':'1',...(body?{'Content-Type':'application/json'}:{})},credentials:'same-origin',cache:'no-store',body:body?JSON.stringify(body):undefined});
 if(!r.ok)throw Error(t('Diagnostic request failed')+' ('+r.status+')');return r.json();
}
export function Diagnostics({profile=false}:{profile?:boolean}){
 const [data,Data]=useState<any>(null),[busy,Busy]=useState(false),[error,ErrorText]=useState(''),[preview,Preview]=useState<any>(null),[module,Module]=useState('all'),[result,Result]=useState<any>(null);
 async function run(fn:()=>Promise<any>){Busy(true);ErrorText('');try{await fn()}catch(e:any){ErrorText(e.message)}finally{Busy(false)}}
 async function load(probe=false){await run(async()=>Data(profile?await api('/diagnostics/profile'+(probe?'?probe=true':'')):await installation(probe?'?probe=true':'')))}
 function report(){if(!data)return;const safe={...data};if(safe.llm)safe.llm={...safe.llm,model:undefined};if(safe.recent_failures)safe.recent_failures=safe.recent_failures.map(({id,...rest}:any)=>rest);const blob=new Blob([JSON.stringify(safe,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='worldbound-diagnostics.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)}
 const storage=data?.storage,categories=module==='all'?storage?.categories:storage?.modules?.[module]?.categories;
 return <section className="panel wb-diagnostics" data-testid="diagnostics"><div className="row spread"><h2><Activity size={20}/> {t(profile?'Profile generation diagnostics':'Installation diagnostics')}</h2><div className="row"><button className="secondary" disabled={busy} onClick={()=>load()}><RefreshCw size={16}/> {t('Refresh diagnostics')}</button><button className="secondary" disabled={busy} onClick={()=>load(true)}>{t('Probe AI services')}</button><button className="secondary" disabled={!data||busy} onClick={report}><Download size={16}/> {t('Export redacted diagnostic report')}</button></div></div>
 <p className="muted">{t('Unknown values are shown as a dash. Connection checks do not start generations. No private prompts, credentials or URLs enter the report.')}</p>
 {error&&<p role="alert" className="error">{error}</p>}{busy&&<p role="status">{t('Loading…')}</p>}{data&&<>
 <div className="diag-grid"><Metric label="Engine version" value={data.version}/>{!profile&&<><Metric label="Database revision" value={data.schema}/><Metric label="Profiles" value={data.profiles}/><Metric label="Installed modules" value={data.modules?.length}/><Metric label="Uptime" value={val(data.uptime_seconds,' s')}/><Metric label="RAM used" value={bytes(data.resources?.rss_bytes)}/><Metric label="Peak RAM" value={bytes(data.resources?.peak_rss_bytes)}/><Metric label="CPU time" value={val(data.resources?.cpu_seconds,' s')}/><Metric label="Mean API duration" value={val(data.api?.mean_ms,' ms')}/><Metric label="Measured requests" value={data.api?.samples}/></>}
 <Metric label="ComfyUI reachable" value={status(data.comfy?.reachable)}/><Metric label="Remote pending" value={data.comfy?.remote_pending}/><Metric label="Remote running" value={data.comfy?.remote_running}/><Metric label="Available nodes" value={data.comfy?.nodes_available}/>
 {profile&&<><Metric label="LLM workflow" value={status(data.llm?.workflow_valid)}/><Metric label="Configured LLM model" value={data.llm?.model}/><Metric label="Mean image generation" value={val(data.timing?.image?.average_seconds,' s')}/><Metric label="Mean text response" value={val(data.timing?.text?.average_seconds,' s')}/><Metric label="Image failures" value={data.timing?.image?.failure_rate==null?'—':Math.round(data.timing.image.failure_rate*100)+'%'}/><Metric label="Text failures" value={data.timing?.text?.failure_rate==null?'—':Math.round(data.timing.text.failure_rate*100)+'%'}/><Metric label="Pending text phases" value={data.pending_phases?.text}/><Metric label="Running text phases" value={data.running_phases?.text}/></>}</div>
 {!!data.comfy?.workflows?.length&&<div>{data.comfy.workflows.map((w:any,i:number)=><p key={i}>{t(w.kind==='bio'?'Text workflow':'Image workflow')}: {status(w.valid)} · {t('Issues')}: {val(w.issue_count)}</p>)}</div>}
 {(data.global_queue||data.counts)&&<><h3>{t('Generation queue')}</h3><div className="diag-grid">{Object.entries(data.global_queue?.counts??data.counts).map(([k,v])=><Metric key={k} label={human(k)} value={v}/>)}
 {data.global_queue&&<><Metric label="Mean image generation" value={val(data.global_queue.average_seconds,' s')}/><Metric label="Estimated remaining time" value={val(data.global_queue.eta_seconds,' s')}/></>}</div></>}
 {!!(data.api?.events?.length||data.recent_failures?.length)&&<details><summary>{t('Recent diagnostic events')}</summary><ul>{(data.recent_failures??data.api.events).map((e:any,i:number)=><li key={i}>{new Date(e.at*1000).toLocaleString()} · {human(e.service)} · {human(e.level)} · {human(e.code)} {e.id?'· '+e.id:''}</li>)}</ul></details>}
 {storage&&<><h3><HardDrive size={19}/> {t('Storage analysis')}</h3><div className="diag-grid"><Metric label="Disk capacity" value={bytes(storage.disk?.total_bytes)}/><Metric label="Disk used" value={bytes(storage.disk?.used_bytes)}/><Metric label="Disk free" value={bytes(storage.disk?.free_bytes)}/><Metric label="Generated assets" value={bytes(storage.generated_bytes)}/></div>{!storage.complete&&<p role="status">{t('File scan was incomplete')}</p>}<label>{t('Filter by world')}<select value={module} onChange={e=>Module(e.target.value)}><option value="all">{t('All worlds')}</option>{Object.keys(storage.modules??{}).map(k=><option key={k}>{k}</option>)}</select></label>
 <div className="diag-grid">{Object.entries(categories??{}).map(([k,v]:[string,any])=><Metric key={k} label={human(k)} value={bytes(v.bytes)+' · '+v.files+' '+t('Files')}/>)}</div>
 {module==='all'?<details><summary>{t('Module folder sizes')}</summary><div className="diag-grid">{Object.entries(storage.modules??{}).map(([k,v]:[string,any])=><Metric key={k} label={k} value={bytes(v.bytes)}/>)}</div></details>:<Metric label="Module folder size" value={bytes(storage.modules?.[module]?.bytes)}/>}
 <h3>{t('Safe temporary cleanup')}</h3><p className="muted">{t('Only stale temporary files from interrupted atomic writes are eligible. No original images, shared variants, database or backups are removed.')}</p>
 <button className="secondary" disabled={busy} onClick={()=>run(async()=>{Preview(await installation('/cleanup'));Result(null)})}>{t('Preview cleanup')}</button>
 {preview&&<><p>{preview.files} {t('Files')} · {bytes(preview.bytes)}</p><ul>{Object.entries(preview.types??{}).map(([k,v]:[string,any])=><li key={k}>{k}: {v.files} · {bytes(v.bytes)}</li>)}</ul><button className="danger" disabled={busy||!preview.files} onClick={()=>{if(confirm(t('Delete only the temporary files listed in this preview?')))void run(async()=>{Result(await installation('/cleanup','POST',{token:preview.token,confirm:true}));Preview(null);Data(await installation())})}}><AlertTriangle size={16}/> {t('Confirm temporary cleanup')}</button></>}
 {result&&<p role="status">{t('Removed')}: {result.removed} · {bytes(result.bytes)}</p>}</>}
 </>}
 </section>
}
function Metric({label,value}:{label:string,value:any}){return <div className="diag-metric"><small>{t(label)}</small><strong>{value==null?'—':String(value)}</strong></div>}
