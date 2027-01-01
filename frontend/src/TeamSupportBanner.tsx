import React from 'react';
import {Handshake,Heart,Package,Users,Info} from 'lucide-react';
import {t as tr} from './i18n';
import './TeamSupportBanner.css';

function Gauge({name,value,max,style}:{name:string,value:number,max:number,style:string}){return <div className={'support-gauge '+style}><small>{tr(name)} <b>{value}/{max}</b></small><progress aria-label={tr(name)} value={value} max={Math.max(1,max)}/></div>;}
const milestoneLabel=(k:string)=>tr(({aid:'Humanitarian support',evacuation:'Safety arrangements',withdrawal:'Disengagement agreement',protection:'Protective support',relay:'Information reconciliation'} as Record<string,string>)[k]??k);
export function TeamSupportBanner({battle:s}:{battle:any}){
 const d=s.team_support;if(!d)return null;
 return <section className="panel team-support-banner" data-testid="team-support-banner">
  <div className="row spread"><h2><Handshake size={23}/> {tr('Morale and shared support')}</h2>{s.mission_conditions?.humanitarian&&<span className="badge gold">{tr('One-time humanitarian contribution')}</span>}</div>
  <p className="muted">{tr('Morale is a temporary state, not a judgment of courage. Coordination and Supplies are separate finite team resources.')}</p>
  {s.mission_conditions?.humanitarian&&<p>{tr('Progress represents service milestones and trust, never a count of people. This mission cannot be repeated for rewards after successful completion.')}</p>}
  <div className="grid two">{['A','B'].map(id=>{const r=d.sides[id];return <article key={id} className="support-team" data-testid={'team-support-'+id}>
    <h3>{tr('Team '+id)}</h3><Gauge style="morale" name="Team Morale" value={r.morale} max={100}/><Gauge style="coordination" name="Coordination" value={r.coordination} max={d.coordination_max}/><Gauge style="supplies" name="Supplies" value={r.supplies} max={d.supplies_max}/>
    <div className="row"><span className="badge"><Users size={15}/> {tr('Distinct networks')}: {r.diversity}</span><span className="badge"><Package size={15}/> {tr('Supply replenishments')}: {r.supply_replenishments}/4</span></div>
    {!!r.diversity_thresholds.length&&<div className="support-diversity"><strong>{tr('International collaboration')}</strong><small>{tr('Active diversity thresholds')}: {r.diversity_thresholds.join(' · ')}</small><div className="row">{['initiative','status_resistance','team_support'].map(k=>r.diversity_mods?.[k]>0&&<span key={k} className="badge">{tr(k.replaceAll('_',' '))} +{Math.round(r.diversity_mods[k]*100)}%</span>)}</div></div>}
    {!!Object.values(r.progress??{}).some(v=>Number(v)>0)&&<details open><summary>{tr('Service milestones')}</summary>{Object.entries(r.progress).filter(([,v])=>Number(v)>0).map(([k,v])=><p key={k}>{milestoneLabel(k)}: {String(v)}</p>)}</details>}
   </article>})}</div>
 </section>
}
export function TeamSupportUnit({unit:u}:{unit:any}){
 if(u.morale_percent==null||!u.morale_tier)return null;const t=u.morale_tier;
 return <div className="support-unit" data-testid="morale-unit"><Gauge style="morale" name="Morale" value={u.morale_percent} max={100}/><span className="badge" title={tr(t.description??'')}><Heart size={12}/> {tr(t.name)}</span><small>{t.initiative?tr('Initiative')+' '+(t.initiative>0?'+':'')+Math.round(t.initiative*100)+'% ':''}{t.status_resistance?tr('Status resistance')+' '+(t.status_resistance>0?'+':'')+Math.round(t.status_resistance*100)+'% ':''}{t.focus_regen_delta?tr('Focus regeneration')+' '+(t.focus_regen_delta>0?'+':'')+t.focus_regen_delta:''}</small></div>
}
export function TeamSupportCost({ability:a}:{ability:any}){
 const e=a.support_effect;if(!e&&!a.psychological_impact)return null;
 return <div className="row support-cost">{e?.coordination_cost&&<span className="badge">−{e.coordination_cost} {tr('Coordination')}</span>}{e?.supplies_cost&&<span className="badge">−{e.supplies_cost} {tr('Supplies')}</span>}{e?.morale_min&&<span className="badge">{tr('Minimum Morale')}: {e.morale_min}%</span>}{e?.coordination_delta&&<small>{tr('Coordination')} {e.coordination_delta>0?'+':''}{e.coordination_delta}</small>}{e?.supplies_delta&&<small>{tr('Supplies')} {e.supplies_delta>0?'+':''}{e.supplies_delta}</small>}{e?.morale_delta&&<small>{tr('Morale')} {e.morale_delta>0?'+':''}{e.morale_delta}</small>}{e?.target_morale_delta&&<small>{tr('Target Morale')} {e.target_morale_delta>0?'+':''}{e.target_morale_delta}</small>}{e?.cooldown_relief&&<span className="badge">{tr('Bounded cooldown support')}</span>}{e?.affinity_morale&&<span className="badge">{tr('Affinity support')}</span>}{Object.entries(e?.progress??{}).map(([k,v])=><small key={k}>{milestoneLabel(k)} +{String(v)}</small>)}{a.psychological_impact&&<span className="badge" title={tr('Psychological impact affects Resolve and Morale rather than health.')}>{tr('Psychological impact')}</span>}</div>
}
