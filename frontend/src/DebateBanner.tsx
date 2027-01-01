import React from 'react';
import {BookOpen, Feather, Lightbulb, MessageCircle, ScrollText, BookCheck} from 'lucide-react';
import {t as tr} from './i18n';
import {AssetIcon} from './AssetIcon';
import type {Playback} from './battleVfx';
import './DebateBanner.css';

export const debateFormat=(v:string)=>tr(({dialogue:'Philosophical Dialogue',public:'Public Debate',symposium:'The Symposium',logical:'Logical Challenge',duel:'Dialectical Duel',assembly:'The Assembly',examination:'The Great Examination'} as Record<string,string>)[v]??v);
export const debateEvent=(x:any)=>tr(({damage:'Argument impact',heal:'Composure restored',down:'Concession',revive:'Reconsidered position',miss:'Argument unpersuasive',immune:'Position maintained',resist:'Objection resisted',shield:'Intellectual protection',skip:'Pause for reflection',ability:'Contribution',finish:'Debate resolution',debate_open:'Opening question',debate_resource:'Intellectual resource',debate_audience:'Audience influence',debate_shared:'Shared understanding',debate_contribution:'Argument contribution',debate_completed:'Argument completed',debate_flaw:'Unresolved connection',debate_identified:'Flaw identified',debate_corrected:'Correction acknowledged',debate_review:'Connection examined',summon:'Visiting scholar',summon_depart:'Scholar departed'} as Record<string,string>)[x.kind]??x.kind.replaceAll('_',' '));
export const debateDuelName=(id:string)=>({duel_focus:'Prepare a reason',duel_wait:'Attend to the exchange',duel_feint:'Question a position',duel_guard:'Maintain composure',duel_recover:'Reconsider',duel_dispel:'Challenge preparation'} as Record<string,string>)[id]??id;
export const debateDuelDescription=(id:string)=>({duel_focus:'Prepare a bounded clarity and argument-strength bonus for the next argument.',duel_wait:'Restore one action point and neutralize the other side’s prepared question.',duel_feint:'Challenge the opposing prepared position and improve argumentative clarity.',duel_guard:'Reduce the next received argument impact.',duel_recover:'Restore composure or clear an eligible temporary hindrance.',duel_dispel:'Remove a prepared stance and one eligible positive condition.'} as Record<string,string>)[id]??'Choose a method of inquiry.';
function Gauge({name,value,max}:{name:string,value:number,max:number}){return <div className="debate-gauge"><small>{tr(name)} <b>{value}/{max}</b></small><progress aria-label={tr(name)} value={value} max={Math.max(1,max)}/></div>;}
export function DebateBanner({battle:s}:{battle:any}){
 const d=s.debate;if(!d)return null;
 return <section className="panel debate-banner" data-testid="debate-banner">
  <div className="row spread"><h2><BookOpen size={24}/> {debateFormat(d.format)}</h2><span className="badge">{d.cooperative?tr('Joint inquiry'):tr('Exchange of positions')}</span></div>
  <h3><AssetIcon assetKey={'topic:'+d.topic.id} size={36}/> {tr(d.topic.name)}</h3><p>{tr(d.topic.description)}</p><p className="muted">{tr('The rules validate fictional argument connections, not the truth of a philosophical position. Popularity is not proof.')}</p>
  <Gauge name="Shared Understanding" value={d.shared} max={d.shared_max}/><small>{tr('Contributions from both sides')}: A {d.contributions.A} · B {d.contributions.B}</small>
  <div className="grid two">{['A','B'].map(id=>{const r=d.sides[id],q=r.chain,a=d.argument_types.find((x:any)=>x.id===q?.type),p=d.team_pools[id];
   return <article className="debate-side" key={id}><h3>{tr('Team '+id)}</h3>
    <Gauge name="Audience Influence" value={r.audience} max={d.audience_max}/>
    <div className="row"><span className="badge">{tr('Evidence')}: {p.evidence}</span><span className="badge">{tr('Insight')}: {p.insight}</span><span className="badge">{tr('Coherence')}: {p.coherence}</span></div>
    <div className="row"><span className="badge"><BookCheck size={14}/> {tr('Completed arguments')}: {r.completed}/8</span><span className="badge">{tr('Flaws identified')}: {r.identified}</span><span className="badge">{tr('Corrections made')}: {r.corrected}</span></div>
    {q&&a?<div className="debate-chain" data-testid="argument-chain"><b><AssetIcon assetKey={'argument:'+a.id} size={30}/> {tr(a.name)}</b><p className="muted">{tr(a.description)}</p>
     <ol>{a.stages.map((z:any,i:number)=>{const part=q.parts[i],u=s.units.find((v:any)=>v.id===part?.actor);return <li key={z.id} className={part?'complete':i===q.stage?'current':''}>{part?'✓ ':i===q.stage?'› ':''}{tr(z.name)}{u&&<small> · {u.name}</small>}{!part&&!!z.evidence_cost&&<small> · {z.evidence_cost} {tr('Evidence')}</small>}{!part&&!!z.insight_cost&&<small> · {z.insight_cost} {tr('Insight')}</small>}</li>})}</ol>
     {q.flaw&&<div className="debate-flaw" title={tr(q.flaw.description)}><AssetIcon assetKey={'fallacy:'+q.flaw.id} size={28}/><b>{tr(q.flaw.name)}</b><p>{tr(q.flaw.description)}</p><small>{tr(q.identified?'Identified — correction required':'A recorded connection needs examination and correction.')}</small></div>}
     </div>:<p className="muted">{tr('No active argument — state a thesis to begin.')}</p>}
    {!!r.history.length&&<details><summary>{tr('Completed arguments')}</summary>{r.history.map((h:any,i:number)=><p key={i}>{tr(d.argument_types.find((x:any)=>x.id===h.type)?.name??h.type)} · {h.parts.map((z:any)=>s.units.find((u:any)=>u.id===z.actor)?.name??z.actor).join(' → ')}</p>)}</details>}
   </article>})}</div>
  {d.resolution&&<div className="badge gold" role="status">{tr(d.resolution==='shared_understanding'?'Shared resolution for both sides':d.resolution==='concession'?'Position conceded':'Question remains open')}</div>}
 </section>
}
export function DebateCost({ability:a,battle:s}:{ability:any,battle:any}){const e=a.debate_effect,d=s.debate;if(!e||!d)return null;const u=s.units.find((x:any)=>x.id===s.active),q=d.sides[u?.side]?.chain,arg=d.argument_types.find((x:any)=>x.id===(q?.type??e.argument_type)),stage=arg?.stages?.[q?.stage??0];return <div className="row">{e.contribute&&<span className="badge">{tr(e.contribute)}</span>}{stage&&e.contribute===stage.id&&!e.flaw&&<>{!!stage.evidence_cost&&<small>−{stage.evidence_cost} {tr('Evidence')}</small>}{!!stage.insight_cost&&<small>−{stage.insight_cost} {tr('Insight')}</small>}</>}{e.examine&&<span className="badge">{tr('Examine connection')}</span>}{e.correct&&<span className="badge">{tr('Correct connection')}</span>}{e.shared&&<span className="badge">+{e.shared} {tr('Shared Understanding')}</span>}{e.audience&&<span className="badge">{e.audience>0?'+':''}{e.audience} {tr('Audience Influence')}</span>}{e.flaw&&<span className="badge">{tr('Possible flawed connection')}</span>}</div>}
export function DebateEffects({playback,enabled}:{playback:Playback|null,enabled:boolean}){
 if(!playback||!enabled)return null;const e=[...playback.events].reverse().find(x=>['debate_completed','debate_shared','debate_corrected','debate_contribution','debate_identified','ability','down','heal','damage'].includes(x.kind));
 if(!e)return null;const Icon=e.kind==='debate_shared'?Lightbulb:e.kind==='debate_completed'?BookCheck:e.kind==='debate_contribution'?ScrollText:e.kind==='debate_corrected'?Feather:MessageCircle;
 return <div key={playback.id} data-testid="debate-effects" className="debate-effects" aria-hidden="true"><Icon size={34}/><span>{e.kind==='ability'?tr(e.name??'Contribution'):debateEvent(e)}</span></div>;
}
