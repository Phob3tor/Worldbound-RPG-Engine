import {useState} from 'react';
import {t as tr} from './i18n';
import {api} from './api';

const label=(s:string)=>tr(s.replaceAll('_',' '));
const val=(s:any)=>s==null||s===''?'—':typeof s==='number'?s:tr(String(s));

/** Optional fictional career panel. No wall-clock waiting or rarity promotion. */
export function EmployeeDossier({c,content,onChange}:{c:any,content:any,onChange:(c:any)=>void}){
 const dossier=c?.employee_dossier;
 const [busy,B]=useState(false),[error,E]=useState(''),[msg,M]=useState('');
 if(!dossier)return null;
 const d=dossier,stages=content?.career_identity?.stages??[];
 const next=d.next_stage,current=stages[d.career_stage];
 const stageName=(x:any)=>tr(x?.name??'—');
 const progress=next?Math.max(0,Math.min(100,(d.service_points-(current?.required_service??0))/Math.max(1,next.required_service-(current?.required_service??0))*100)):100;
 const promote=async()=>{B(true);E('');M('');try{onChange(await api('/characters/'+encodeURIComponent(c.id)+'/career/promote','POST'));M(tr('Service promotion approved'))}catch(e:any){E(e.message)}finally{B(false)}};
 return <section className="panel" data-testid="employee-dossier">
  <h2>{tr('Employee dossier')}</h2>
  <div className="identity-facts-grid">
   <div><small>{tr('Employee number')}</small><b style={{overflowWrap:'anywhere'}}>{d.employee_number??'—'}</b></div>
   {[
    ['Department',d.department],['Service grade',d.service_grade],['Years of service',d.years_service],
    ['Jurisdiction',d.jurisdiction],['Security clearance',d.clearance],['Union Membership',d.union],
    ['Preferred Work Area',d.preferred_work],['Professional qualification',d.qualification]
   ].map(([k,v])=><div key={String(k)}><small>{tr(String(k))}</small><b>{val(v)}</b></div>)}
  </div>
  <div className="stat-grid">{[['efficiency','Administrative efficiency'],['compliance','Regulatory compliance'],['improvisation','Improvisation'],['experience','Bureaucratic experience']].map(([key,title])=><div key={key}><small>{tr(title)}</small><b>{d.ratings?.[key]??'—'} / 100</b></div>)}</div>
  <h3>{tr('Service career')}</h3>
  <div className="row spread"><span className="badge">{tr(d.service_grade)} · {Number(d.career_stage)+1}/{d.stage_count}</span><b>{d.service_points} {tr('Service points')}</b></div>
  <small className="muted">{tr('Service grades are independent of character rarity. No retirement timer or real-world waiting.')}</small>
  <div className="meter"><i style={{width:progress+'%'}}/></div>
  {next?<div className="row spread"><div><b>{tr('Next service grade')}: {stageName(next)}</b><p>{d.service_points} / {next.required_service} {tr('Service points')}</p><small>{tr('Professional qualification')}: {val(next.qualification)}</small></div>
   <button type="button" disabled={busy||!d.can_promote||c.enemy||c.archived||c.deleted} onClick={promote}>{tr('Approve promotion')}</button></div>:<p>{tr('Final career grade reached')}</p>}
  <div className="row">{Object.entries(d.attribute_bonus??{}).filter(([,v])=>Number(v)>0).map(([k,v])=><span className="badge" key={k}>{label(k)} +{Math.round(Number(v)*1000)/10}%</span>)}</div>
  {!!current?.uniform_detail&&<p><small>{tr('Uniform distinction')}: {val(current.uniform_detail)}. {tr('New grade details appear when a portrait is regenerated.')}</small></p>}
  <details><summary>{tr('Service ladder')}</summary><div className="grid">{stages.map((s:any,i:number)=><div className="row spread" key={s.id}><span>{i+1}. {stageName(s)}</span><span className="badge">{i===d.career_stage?tr('Current service grade'):i<d.career_stage?tr('Completed'):s.required_service+' '+tr('Service points')}</span></div>)}</div></details>
  {msg&&<p className="gold" role="status">{msg}</p>}{error&&<p className="error">{error}</p>}
 </section>
}
