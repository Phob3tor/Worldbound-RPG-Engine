import React,{useEffect,useState} from 'react';
import {Clock,RefreshCw} from 'lucide-react';
import {api} from './api';
import {t} from './i18n';
import './GenerationStudio.css';

type Stats = {category?:string,total:number,complete:number,failed:number,queued:number,running:number,paused:number,cancelled:number,remaining:number,percent:number,average_seconds:number|null,estimated_remaining_seconds:number|null,sample_count:number,successful_percent?:number};
type Timing = Stats & {namespace:string,elapsed_seconds:number|null,active_seconds:number|null,paused_seconds:number|null,estimated_total_seconds:number|null,estimated_completion_at:number|null,images_per_minute:number|null,estimating:boolean,current:{label?:string,category?:string,phase?:string,step?:string}|null,categories:Stats[],produced_images:number,text_completed:number,history?:{category:string,sample_count:number,average_seconds:number|null,images_per_minute:number|null,mode?:string,configuration_id?:string,width?:number,height?:number,steps?:number,batch_size?:number,profile?:string}[],contending_tasks?:number,queued_ahead_seconds?:number|null};
type Namespace='all'|'enemy'|'background'|'gear'|'recruit'|'master'|'private'|'preview';
const duration=(value:number|null|undefined)=>{
 if(value==null||!Number.isFinite(value)||value<0)return '—';
 const s=Math.floor(value);if(s<60)return `${s} s`;
 const m=Math.floor(s/60);return m<60?`${m} min ${s%60} s`:`${Math.floor(m/60)} h ${m%60} min`;
};
const number=(n:number|null|undefined,digits=1)=>n!=null&&Number.isFinite(n)?Number(n).toLocaleString(undefined,{maximumFractionDigits:digits}):'—';
const categoryLabel=(category:string|undefined)=>category?t(category.replaceAll('_',' ').replaceAll('-',' ').replace(/^./,x=>x.toUpperCase())):t('Unknown');
function Progress({item,label}:{item:Stats,label:string}){
 const percent=Math.max(0,Math.min(100,Number(item.percent)||0));
 return <><div className="row spread"><b>{label}</b><span>{Math.max(0,(item.total??0)-(item.remaining??0))}/{item.total??0} {t('processed')} · {number(percent,1)}%</span></div><div className="meter" role="progressbar" aria-label={label} aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100}><i style={{width:percent+'%'}}/></div></>;
}
export function GenerationTelemetry({namespace='all',title='Generation progress',compact=false}:{namespace?:Namespace,title?:string,compact?:boolean}){
 const [data,D]=useState<Timing|null>(null),[error,E]=useState(''),[revision,R]=useState(0);
 useEffect(()=>{let active=true,pending=false;
  const load=async()=>{if(pending)return;pending=true;try{const r=await api('/generation/timing?namespace='+encodeURIComponent(namespace));if(active){D(r);E('')}}catch(e:any){if(active)E(e.message)}finally{pending=false}};
  load();const timer=window.setInterval(load,3000);return()=>{active=false;window.clearInterval(timer)};
 },[namespace,revision]);
 if(compact&&!data?.total&&!error)return null;
 const value=data;
 return <section className={'gs-subpanel gs-telemetry '+(compact?'gs-telemetry-compact':'')} data-testid={'generation-timing-'+namespace}>
 <div className="row spread"><h3><Clock size={16}/> {t(title)}</h3><button className="secondary" aria-label={t('Refresh generation progress')} onClick={()=>R(v=>v+1)}><RefreshCw size={15}/></button></div>
 {error&&<p className="muted" role="status">{t('Generation progress unavailable')}: {error}</p>}
 {!value?<p className="muted">{t('Loading…')}</p>:value.total===0?<p className="muted">{t('No generation tasks yet.')}</p>:<>
 <Progress item={value} label={t('Overall progress')}/><div className="row gs-telemetry-badges">{(['complete','queued','running','paused','failed','cancelled','remaining'] as const).map(key=><span className={'badge '+(key==='failed'&&value.failed?'error':'')} key={key}>{t(key)}: {value[key]??0}{key==='complete'&&value.successful_percent!=null?' · '+number(value.successful_percent,1)+'%':''}</span>)}</div>
 {value.current?<div className="gs-current-task"><small>{t('Generating now')}</small><strong>{value.current.label??categoryLabel(value.current.category)}</strong><span>{[categoryLabel(value.current.category),value.current.phase&&categoryLabel(value.current.phase),value.current.step].filter(Boolean).join(' · ')}</span></div>:null}
 <div className="gs-telemetry-grid">{[
  ['Elapsed time',duration(value.elapsed_seconds)],['Active generation time',duration(value.active_seconds)],['Paused time',duration(value.paused_seconds)],['Average time per image',value.average_seconds!=null?number(value.average_seconds,1)+' s':'—'],['Estimated remaining time',value.estimating&&value.remaining>0?t('Calculating estimated time…'):duration(value.estimated_remaining_seconds)],['Estimated total duration',duration(value.estimated_total_seconds)],['Expected completion',value.estimated_completion_at!=null?new Date(value.estimated_completion_at*1000).toLocaleString(undefined,{dateStyle:'short',timeStyle:'short'}):'—'],['Images per minute',number(value.images_per_minute)],['Images generated',number(value.produced_images,0)],['Text generations completed',number(value.text_completed,0)],['Historical samples',number(value.sample_count,0)],...(value.contending_tasks?[['Tasks ahead',number(value.contending_tasks,0)],['Estimated queue delay',duration(value.queued_ahead_seconds)]]:[]),
 ].map(([label,v])=><div key={label}><small>{t(String(label))}</small><b>{v}</b></div>)}</div>
 {value.estimating&&value.remaining>0&&<p className="muted">{t('Estimates need measured generations with comparable settings. Pauses and failed attempts are tracked separately.')}</p>}
 {(value.history?.length??0)>0&&<details><summary>{t('Historical generation speed')} ({value.history?.length})</summary><div className="gs-telemetry-category-list">{value.history?.map((row,i)=><div className="gs-telemetry-category" key={row.category+i}><b>{categoryLabel(row.category)}</b><small>{[row.mode?.toUpperCase(),row.profile,row.width&&row.height?row.width+' × '+row.height:null,row.steps!=null?t('Steps')+': '+row.steps:null,row.batch_size!=null?t('Batch size')+': '+row.batch_size:null].filter(Boolean).join(' · ')}</small><small>{t('Historical samples')}: {row.sample_count} · {t('Average time')}: {row.average_seconds==null?'—':number(row.average_seconds)+' s'}{row.images_per_minute!=null?' · '+t('Images per minute')+': '+number(row.images_per_minute):''}</small></div>)}</div></details>}<details><summary>{t('Progress by asset category')} ({value.categories?.length??0})</summary><div className="gs-telemetry-category-list">{(value.categories??[]).map((cat,i)=><div className="gs-telemetry-category" key={(cat.category??'')+i}><Progress item={cat} label={categoryLabel(cat.category)}/><small>{t('queued')}: {cat.queued} · {t('running')}: {cat.running} · {t('paused')}: {cat.paused} · {t('failed')}: {cat.failed} · {t('remaining')}: {cat.remaining}</small><small>{t('Average time')}: {cat.average_seconds==null?'—':number(cat.average_seconds)+' s'} · {t('Estimated remaining time')}: {duration(cat.estimated_remaining_seconds)}</small></div>)}</div></details>
 </>}
 </section>;
}
