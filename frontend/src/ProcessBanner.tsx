import React from 'react';
import { AlertTriangle, FileClock, FileCheck2, ScrollText, Stamp } from 'lucide-react';
import {AssetIcon} from './AssetIcon';
import {t as tr} from './i18n';
import './ProcessBanner.css';
const name=(x:unknown)=>tr(String(x??'').replaceAll('_',' '));
const signed=(n:any)=>Number(n)>0?'+'+String(n):String(n??0);
const num=(n:any,lo:number,hi:number)=>Math.max(lo,Math.min(hi,Number.isFinite(Number(n))?Number(n):0));
function Meter({label,value,max=100,kind='workload',signedValue=false}:{label:string;value:any;max?:number;kind?:string;signedValue?:boolean}){
 const v=num(value,signedValue?-max:0,max);
 return <div className={'process-meter '+kind}><span>{tr(label)} <b>{signedValue?signed(v):v}{kind==='workload'?'%':signedValue?'':('/'+max)}</b></span>
 <progress aria-label={tr(label)} max={signedValue?2*max:max} value={signedValue?v+max:v}/></div>
}
export function ProcessUnit({unit:u,processes:p}:{unit:any;processes:any}){
 if(u.workload==null)return null;
 return <div className="process-unit" data-testid="process-unit">
  <Meter label="Paperwork" value={u.workload}/>
  <Meter label="Karma Balance" value={u.karma} max={p?.karma_max??10} kind="karma" signedValue/>
  <small>{tr('Approval')}: {u.approval??0}</small>
  {!!u.jurisdictions?.length&&<div className="row">{u.jurisdictions.map((j:string)=><span className="badge" key={j}><AssetIcon assetKey={'jurisdiction:'+j} size={16}/> {name(j)}</span>)}</div>}
 </div>
}
export function ProcessCost({ability:a,processes:p}:{ability:any;processes:any}){
 const e=a.process_effect;if(!e)return null;
 const app=p?.catalog?.find((x:any)=>x.id===e.submit);
 return <div className="process-cost">
 {app&&<div className="process-application-cost"><AssetIcon assetKey={'form:'+app.id} size={24}/><div><b>{tr(app.name)}</b><small>{tr('Additional Approval cost')} {a.process_approval_cost??app.approval_cost??0} · {tr('Base rounds')} {app.stages?.reduce((n:number,s:any)=>n+Number(s.rounds??0),0)} · {tr('Required signatures')} {app.signatures??0}</small></div></div>}
 {a.process_ap_penalty>0&&<span className="badge">{tr('Workload penalty')} +{a.process_ap_penalty} AP</span>}
 {e.expedite&&<span>{tr('Expedite')} +{e.expedite}</span>}{e.delay&&<span>{tr('Delay')} +{e.delay}</span>}
 {e.sign&&<span>{tr('Signature')} +{e.sign}</span>}{e.appeal&&<span>{tr('Appeal')}</span>}{e.audit&&<span>{tr('Audit')}</span>}
 {e.workload_delta!==undefined&&<span>{tr('Paperwork')} {signed(e.workload_delta)}%</span>}
 {e.target_workload_delta!==undefined&&<span>{tr('Target paperwork')} {signed(e.target_workload_delta)}%</span>}
 {e.approval_delta!==undefined&&<span>{tr('Approval')} {signed(e.approval_delta)}</span>}
 {e.karma_delta!==undefined&&<span>{tr('Karma Balance')} {signed(e.karma_delta)}</span>}
 {e.target_karma_delta!==undefined&&<span>{tr('Target karma')} {signed(e.target_karma_delta)}</span>}
 {e.karma_transfer&&<span>{tr('Transfer Karma')} {e.karma_transfer}</span>}
 {e.jurisdiction&&<span><AssetIcon assetKey={'jurisdiction:'+e.jurisdiction} size={17}/> {name(e.jurisdiction)}</span>}
 </div>
}
function ApplicationCard({app:a,units,round}:{app:any;units:any[];round:number}){
 const active=a.state==='processing'||a.state==='pending_signature';
 const seal=a.state==='executed'?'executed':a.state==='rejected'?'rejected':a.state==='cancelled'?'cancelled':a.state==='pending_signature'?'pending':'review';
 return <article className={'process-form '+a.state} data-testid="application-card">
  <div className="row spread"><b><AssetIcon assetKey={'form:'+a.type} size={34}/> {tr(a.name)}</b><span className="badge"><AssetIcon assetKey={'seal:'+seal} size={22}/> {tr(a.state==='processing'?'Under Review':name(a.state))}</span></div>
  <small>{tr('Applicant')}: {units.find(u=>u.id===a.owner)?.name??a.owner} · {tr('Team '+a.side)} · {name(a.jurisdiction)}</small>
  <div className="process-stages" aria-label={tr('Application stages')}>{Array.from({length:Math.min(8,a.stage_count??1)},(_,i)=><i key={i} className={a.state==='executed'||i<a.stage?'complete':i===a.stage&&active?'current':''}/>)}</div>
  <p>{tr(a.stage_name)} · {tr('Stage')} {Math.min(a.stage_count??1,(a.stage??0)+1)}/{a.stage_count}</p>
  {active&&<div className="row"><span className="badge">{tr('Remaining rounds')} {a.remaining}</span><span className="badge">{tr('Deadline')} R{a.deadline} ({Math.max(0,a.deadline-round)} {tr('rounds')})</span><span className="badge">{tr('Signatures')} {a.signatures}/{a.required_signatures}</span><span className="badge">{tr('Delay')} {a.delay}/{a.max_delay}</span><span className="badge">{tr('Expedited')} {a.expedited}/2</span></div>}
  {a.appealed&&<span className="badge"><AssetIcon assetKey="seal:appealed" size={18}/>{tr('Appealed')}</span>}{a.reason&&<small>{name(a.reason)}</small>}
 </article>
}
export function ProcessBanner({battle:s}:{battle:any}){
 const p=s.processes;if(!p)return null;
 const active=p.queue.filter((x:any)=>['processing','pending_signature'].includes(x.state));
 const resolved=p.queue.filter((x:any)=>!['processing','pending_signature'].includes(x.state));
 return <section className="panel process-banner" data-testid="process-banner">
  <div className="row spread"><h2><FileClock size={23}/> {tr('Application processing')}</h2><span className="badge">{tr('Maximum pending per team')} {p.max_active_per_team}</span></div>
  <div className="process-team-grid">{(['A','B'] as const).map(id=>{const r=p.sides[id];return <article key={id}><h3>{tr('Team '+id)}</h3>
   <Meter label="Team Paperwork" value={r.workload}/><Meter label="Karma Balance" value={r.karma} max={p.karma_max} kind="karma" signedValue/>
   <div className="row"><span className="badge"><AssetIcon assetKey="resource:approval" size={18}/> {tr('Team Approval total')} {r.approval}/20</span><span className="badge">{tr('Applications executed')} {r.executed}</span><span className="badge">{tr('Submitted')} {r.submitted}/{p.max_total_per_team}</span><span className="badge">{tr('Audits')} {r.audits} · {tr('Appeals')} {r.appeals}</span></div>
   <b>{tr(r.tier?.name??'')}</b><p>{tr(r.tier?.description??'')}</p>
   {r.next_tier?<div className="process-warning"><AlertTriangle size={17}/><div><b>{tr('Next workload tier')} {tr(r.next_tier.name)} ({r.next_tier.at}%)</b><p>{tr(r.next_tier.description)}</p></div></div>:<small>{tr('Basic actions and paperwork relief remain available.')}</small>}
  </article>})}</div>
  <h3><ScrollText size={20}/> {tr('Pending applications')} ({active.length})</h3>
  {active.length?<div className="process-form-grid">{active.map((a:any)=><ApplicationCard key={a.id} app={a} units={s.units} round={s.round}/>)}</div>:<p className="muted">{tr('No applications currently pending.')}</p>}
  {resolved.length>0&&<details><summary><FileCheck2 size={17}/> {tr('Resolved applications')} ({resolved.length})</summary><div className="process-form-grid">{resolved.slice().reverse().map((a:any)=><ApplicationCard key={a.id} app={a} units={s.units} round={s.round}/>)}</div></details>}
  {p.history?.length>0&&<details><summary><Stamp size={17}/> {tr('Processing history')}</summary>{p.history.slice(-12).reverse().map((h:any,i:number)=><p key={i}>R{h.round} · {name(h.kind)} · {tr(h.name??'')} {h.stage&&'· '+tr(h.stage)}</p>)}</details>}
 </section>
}
