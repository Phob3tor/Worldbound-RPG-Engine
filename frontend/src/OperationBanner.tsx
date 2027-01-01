import React from 'react';
import { AlertTriangle, BriefcaseBusiness, Eye, Handshake, Info } from 'lucide-react';
import {t as tr} from './i18n';
import './OperationBanner.css';

const label=(v:unknown)=>tr(String(v??'').replaceAll('_',' '));
const bounded=(n:any,max:number)=>Math.max(0,Math.min(max,Number.isFinite(Number(n))?Number(n):0));
function Meter({name,value,max=100,kind='intel'}:{name:string,value:any,max?:number,kind?:string}){
 const num=bounded(value,max);
 return <div className={'operation-meter '+kind}><span>{tr(name)} <b>{num}/{max}</b></span><progress aria-label={tr(name)} max={Math.max(1,max)} value={num}/></div>
}
export function OperationUnit({unit:u}:{unit:any}){
 if(u.exposure==null&&!u.cover_name)return null;
 return <div className="operation-unit">{u.exposure!=null&&<Meter name="Exposure" value={u.exposure} kind="exposure"/>}
 {u.cover_name&&<small>{tr(u.cover_name)} {u.cover_mismatch&&<span className="badge">{tr('Cover not suited to this mission')}</span>}</small>}</div>
}
export function OperationCost({ability:a}:{ability:any}){
 const e=a.operation_effect;
 if(!e&&!a.negotiation_points)return null;
 return <div className="operation-cost">
  {a.negotiation_points!=null&&<span className="badge">{tr('Persuasion')} +{a.negotiation_points}</span>}
  {e?.team_intel_cost>0&&<span className="badge">{tr('Team Intel')} −{e.team_intel_cost}</span>}
  {e?.team_influence_cost>0&&<span className="badge">{tr('Team Influence')} −{e.team_influence_cost}</span>}
  {e?.team_intel_delta!==undefined&&<span>{tr('Team Intel')} {e.team_intel_delta>=0?'+':''}{e.team_intel_delta}</span>}
  {e?.team_influence_delta!==undefined&&<span>{tr('Team Influence')} {e.team_influence_delta>=0?'+':''}{e.team_influence_delta}</span>}
  {e?.exposure_delta!==undefined&&<span>{tr('Exposure')} {e.exposure_delta>=0?'+':''}{e.exposure_delta}</span>}
  {e?.reveal&&<span>{tr('Reveal')}: {label(e.reveal)}</span>}
  {e?.switch_cover&&<span>{tr('Switch active cover')}</span>}
  {Object.entries(e?.objective_progress??{}).map(([k,v])=><span key={k}>{label(k)} +{String(v)}</span>)}
 </div>
}
function IntelFacts({facts,units}:{facts:any;units:any[]}){
 const rows=Object.entries(facts??{});
 if(!rows.length)return <p className="muted">{tr('No enemy information revealed yet.')}</p>;
 return <div className="operation-intel-facts">{rows.map(([id,raw])=>{const f=raw as any;return <article key={id}><b><Eye size={16}/> {units.find(u=>u.id===id)?.name??id}</b>
 {f.resistances&&<div><h4>{tr('Revealed resistances')}</h4>{Object.entries(f.resistances.damage??{}).map(([k,v])=><span className="badge" key={k}>{label(k)} {Math.round(Number(v)*100)}%</span>)}{Object.entries(f.resistances.status??{}).map(([k,v])=><span className="badge" key={'s'+k}>{label(k)} {Math.round(Number(v)*100)}%</span>)}</div>}
 {f.intent&&<div><h4>{tr('Revealed prepared actions')}</h4>{f.intent.announced?<p>{tr(f.intent.announced)} · {tr('Countdown')} {f.intent.countdown}</p>:<><p>{tr('Available actions, not a prediction of the next choice.')}</p>{f.intent.prepared?.map((a:any)=><span className="badge" key={a.id}>{tr(a.name)}</span>)}</>}</div>}
 {f.passives&&<div><h4>{tr('Revealed passive effects')}</h4>{f.passives.length?f.passives.map((p:any,i:number)=><span className="badge" key={i}>{label(p.op)} {label(p.stat??p.type)} {p.power??''}</span>):<small>{tr('No passive effects')}</small>}</div>}
 </article>})}</div>
}
export function OperationBanner({battle:s}:{battle:any}){
 const o=s.operation;
 if(!o)return null;
 const n=o.negotiation;
 return <section className="panel operation-banner" data-testid="operation-banner">
  <div className="row spread"><h2>{n?<Handshake size={23}/>:<BriefcaseBusiness size={23}/>} {tr(s.debate?'Debate objectives':n?'Negotiation':'Operation intelligence')}</h2><span className="badge">{tr('Mission type')}: {label(o.mission_type)}</span></div>
  {n&&<p>{tr('Persuasion instead of hit points. Each team has one representative turn per round.')}</p>}
  {!s.debate&&<div className="operation-team-grid">{(['A','B'] as const).map(id=>{const r=o.sides[id];return <article key={id}>
   <h3>{tr('Team '+id)}</h3>
   {n&&<Meter name="Persuasion" value={n.scores[id]} max={Math.max(n.goal,n.scores[id])} kind="persuasion"/>}
   {!s.debate&&o.intel_max>0&&<Meter name="Team Intel" value={r.intel} max={o.intel_max}/>}
   {!s.debate&&o.influence_max>0&&<Meter name="Team Influence" value={r.influence} max={o.influence_max} kind="influence"/>}
   {!s.processes&&!s.debate&&<><Meter name="Exposure" value={r.exposure} kind="exposure"/>
   <span className="badge">{tr(r.tier?.name??'Unknown')}</span><p>{tr(r.tier?.description??'')}</p>
   {r.next_tier?<div className="operation-next"><AlertTriangle size={17}/><div><b>{tr('Next exposure tier')}: {tr(r.next_tier.name)} ({r.next_tier.at})</b><p>{tr(r.next_tier.description)}</p></div></div>:<small>{tr('Maximum exposure tier reached; defeat is not automatic.')}</small>}</>}
   {!s.debate&&'revealed' in r&&<details><summary><Info size={15}/> {tr('Verified enemy information')}</summary><IntelFacts facts={r.revealed} units={s.units}/></details>}
  </article>})}</div>}
  {!!o.objectives?.length&&<div className="operation-objectives"><h3>{tr('Alternative mission objectives')}</h3>
   <p>{tr(o.logic==='all'?'Complete all objectives':'Complete any objective')}{o.allow_defeat?' · '+tr(s.debate?'Resolution by concession also allowed':'Ordinary combat victory also allowed'):''}</p>
   {o.objectives.map((x:any)=><div className={'operation-goal '+(x.complete?'complete':'')} key={x.id}><b>{x.complete?'✓ ':''}{tr(x.name)}</b><span>{label(x.kind)}: {x.progress} {['exposure_at_most','workload_at_most','karma_balanced'].includes(x.kind)?'≤':'/'} {x.target}{x.rounds?' · '+tr('Rounds')+' '+o.completed_rounds+'/'+x.rounds:''}</span></div>)}
  </div>}
  {o.reason&&<span className="badge gold" role="status">{label(o.reason)}</span>}
 </section>
}
