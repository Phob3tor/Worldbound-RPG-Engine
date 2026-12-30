import React,{useState} from 'react';
import {AssetIcon} from './AssetIcon';
import {t as tr} from './i18n';
import './BattleReport.css';

type Values=Record<string,number|null>;
type Unit={key:string;name:string;archetype:string;side:string;rank:number;level:number;hp:number;max_hp:number;stages:number[];score:number|null;summon?:boolean;summon_id?:string;values:Values};
type Scope={units:Unit[];totals:Record<string,Values>;mvp:Record<string,string|null>};
type Stage=Scope&{stage:number;name?:string;rounds:number;winner:string|null;status:string};
type Report={stage_count:number;total_rounds:number;complete_coverage:boolean;extended_available:boolean;summary:Scope;stages:Stage[]};
const number=(n?:number|null)=>n==null?'—':Math.round(n).toLocaleString();
const contribution=[['damage','HP damage dealt','damage'],['healing','HP restored','healing'],['shield_provided','Shield protection supplied','shield'],['revive_hp','Revived HP','revive'],['control_credit','Control credit','control']] as const;
const columns=[['damage','HP damage dealt'],['taken','HP damage taken'],['healing','HP restored'],['shield_absorbed','Shield damage absorbed'],['shield_provided','Shield protection supplied'],['shield_damage','Damage to shields'],['shield_granted','Shield granted'],['kills','KO'],['crits','Critical'],['actions','Actions'],['effects','Effects'],['misses','Misses'],['cleanses','Cleanses'],['dispels','Dispels'],['revives','Revives'],['revive_hp','Revived HP'],['turns_denied','Enemy turns denied'],['score','MVP score']] as const;
const team=(side:string)=>tr(side==='A'?'Team A':'Team B');
function UnitLabel({u,staged}:{u:Unit;staged:boolean}){return <span className="report-unit-label"><AssetIcon assetKey={u.summon?'summon:'+u.summon_id:'class:'+u.archetype} size={27}/><span><b>{u.name}</b><small>{u.summon?tr('Summon'):tr(u.archetype)} · {u.rank}★ · LV {u.level}{staged&&u.side==='B'&&` · ${tr('Stage')} ${u.stages.join(', ')}`}</small></span></span>}
function TeamTotals({scope,side}:{scope:Scope;side:string}){const totals=scope.totals[side]||{};const mvp=scope.units.find(u=>u.key===scope.mvp[side]);return <div className={'report-team-card report-team-'+side}><h3>{team(side)}</h3><div className="report-team-values">{[['damage','HP damage dealt'],['taken','HP damage taken'],['healing','HP restored'],['shield_absorbed','Shield damage absorbed']].map(([key,label])=><div key={key}><small>{tr(label)}</small><b>{number(totals[key])}</b></div>)}</div><div className="report-mvp"><small>{tr('Most valuable player')}</small>{mvp?<><b data-report-mvp={side}>{mvp.name} · {number(mvp.score)}</b><small>{tr('MVP score')}</small></>:<span>{tr('No MVP available')}</span>}</div></div>}

/** Full persisted combat statistics; older reports still show known core values. */
export function BattleReport({report}:{report?:Report}){
 const[stage,SetStage]=useState('all'),[side,SetSide]=useState('A');
 if(!report)return <p className="muted">{tr('Combat report unavailable.')}</p>;
 const selected=report.stages.find(x=>String(x.stage)===stage);
 const scope=selected||report.summary;const rows=scope.units.filter(u=>side==='all'||u.side===side);
 const partial=!selected&&!report.complete_coverage;const unknown=scope.units.some(u=>u.values.shield_absorbed==null);
 const max=Math.max(1,...rows.map(u=>contribution.reduce((a,[k])=>a+(u.values[k]??0),0)));
 return <section className="combat-report" aria-label={tr('Detailed combat report')}>
  <div className="row spread"><h2>{tr('Detailed combat report')}</h2><span className="badge">{selected?.rounds??report.total_rounds} {tr('Recorded rounds')}</span></div>
  <div className="row report-selectors"><label>{tr('Report scope')}<select aria-label={tr('Report scope')} value={stage} onChange={e=>SetStage(e.target.value)}><option value="all">{tr('Whole battle')}</option>{report.stages.map(r=><option key={r.stage} value={r.stage}>{tr('Stage')} {r.stage}{r.name?' · '+tr(r.name):''}</option>)}</select></label><label>{tr('Report team')}<select aria-label={tr('Report team')} value={side} onChange={e=>SetSide(e.target.value)}><option value="A">{team('A')}</option><option value="B">{team('B')}</option><option value="all">{tr('Both teams')}</option></select></label></div>
  {partial&&<p className="report-notice">{tr('Earlier stages were not recorded by this version. Totals cover recorded stages only.')}</p>}
  {unknown&&<p className="report-notice">{tr('Extended metrics were not tracked in this older battle. Unknown values are shown as —.')}</p>}
  {!selected&&report.stage_count>1&&<div className="report-stages">{report.stages.map(r=><button type="button" className="secondary" key={r.stage} onClick={()=>SetStage(String(r.stage))}><b>{tr('Stage')} {r.stage} {r.name&&'· '+tr(r.name)}</b><small>{r.rounds} {tr('Recorded rounds')} · {r.winner==='draw'?tr('Draw'):r.winner?team(r.winner):tr('Unfinished')}</small></button>)}</div>}
  <div className="report-team-totals"><TeamTotals scope={scope} side="A"/><TeamTotals scope={scope} side="B"/></div>
  <p className="muted report-formula">{tr('MVP score = HP damage dealt + HP restored + absorbed shields supplied + revived HP + 10% of target max HP for each enemy turn denied. Ties follow participant order.')}</p>
  <p className="muted report-formula">{tr('Only actual HP restored or removed counts. Shield protection is credited to its provider only when consumed; encounter modifiers grant no MVP credit. Inter-stage recovery is not healing.')}</p>
  <h3>{tr('Effective contribution')}</h3>
  <div className="report-legend">{contribution.map(([k,label,cls])=><span key={k}><i className={'report-color '+cls}/>{tr(label)}</span>)}</div>
  <div className="report-bars">{rows.map(u=><div className="report-bar-row" key={u.key}><UnitLabel u={u} staged={!selected&&report.stage_count>1}/><div className="report-bar-track" title={contribution.map(([k,l])=>`${tr(l)}: ${number(u.values[k])}`).join(' · ')}>{contribution.map(([k,label,cls])=>!!u.values[k]&&<i key={k} className={'report-color '+cls} style={{width:100*(u.values[k]??0)/max+'%'}} aria-label={`${tr(label)}: ${number(u.values[k])}`}/>)}</div><strong>{number(u.score)}</strong></div>)}</div>
  <details className="report-details" open><summary>{tr('Per-character statistics')}</summary><div className="report-table-wrap"><table className="report-table"><thead><tr><th>{tr('Character')}</th><th>{tr('Team')}</th>{columns.map(([key,label])=><th key={key}>{tr(label)}</th>)}</tr></thead><tbody>{rows.map(u=><tr key={u.key} data-report-unit={u.key}><th scope="row"><UnitLabel u={u} staged={!selected&&report.stage_count>1}/></th><td>{team(u.side)}</td>{columns.map(([key])=><td key={key} data-metric={key}>{number(key==='score'?u.score:u.values[key])}</td>)}</tr>)}</tbody></table></div></details>
 </section>
}
