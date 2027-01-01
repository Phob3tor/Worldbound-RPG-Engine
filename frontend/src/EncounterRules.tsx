import React from 'react';
import { AlertTriangle, Layers, Sparkles } from 'lucide-react';
import {t} from './i18n';
import {getModuleContent} from './moduleConfig';
import './EncounterRules.css';

const safeNumber=(v:unknown)=>typeof v==='number'&&Number.isFinite(v)?Math.max(0,Math.min(100,v)):null;
export function StabilityMeter({value,label='Reality Stability'}:{value:unknown,label?:string}){
 const n=safeNumber(value);
 if(n===null)return null;
 return <div className="encounter-stability" data-testid="stability-meter">
  <span>{t(label)} <b>{Math.round(n)} / 100</b></span>
  <progress max={100} value={n} aria-label={t(label)}/>
 </div>
}
export function EncounterBanner({battle:s}:{battle:any}){
 const e=s.encounter,p=s.scenario_path;
 const circus=e?.stability_name==="Stage Stability";
 if(!e&&!p)return null;
 const layer=Number(e?.layer??0),count=Number(e?.layer_count??1);
 const pathIndex=Number(p?.index??0),pathCount=Number(p?.stages?.length??1);
 const current=e?.layer_name??p?.stages?.[pathIndex]?.name??p?.stages?.[pathIndex]?.scene;
 const active=Array.isArray(e?.active_rules)?e.active_rules:[];
 const pending=Array.isArray(e?.pending_rules)?e.pending_rules:[];
 const history=Array.isArray(e?.history)?e.history:[];
 const warning=[...history].reverse().find((h:any)=>h.kind==='encounter_layer_warning'&&h.next_layer===layer+2);
 return <section className="panel encounter-banner" data-testid="encounter-banner">
  <div className="row spread">
   <h2><Layers size={21}/>{t(p?.name??(e?.audience?(circus?'Stage rules':'Programme rules'):'Encounter rules'))}</h2>
   <div className='row'>{p&&<span className='badge'>{t('Phase')} {pathIndex+1}/{pathCount}</span>}{e&&<span className="badge">{t(e?.audience?(circus?'Stage':'Programme'):'Layer')} {layer+1}/{count}</span>}</div>
  </div>
  {current&&<h3>{t(String(current).replaceAll('_',' '))}</h3>}
  {count>1&&<div className="encounter-layers" aria-label={t('Encounter layers')}>{Array.from({length:Math.min(count,12)},(_,i)=><i key={i} className={i===layer?'current':i<layer?'cleared':''}/>)}</div>}
  {p?.kind==='composition'&&<small>{t('Practice encounter — no progression rewards.')}</small>}
  {(layer>0||pathIndex>0)&&<p role="status">{t('A new encounter layer has begun. Progress in previous layers is retained.')}</p>}
  {warning&&<div className='encounter-warning' role='status'><b><AlertTriangle size={17}/> {t(warning.name??'Upcoming layer')}</b><p>{t(warning.description??'')}</p>{warning.trigger_round!=null&&<small>{t('Round')} {warning.trigger_round}</small>}</div>}
  {e&&<StabilityMeter value={e.stability} label={e.stability_name??"Reality Stability"}/>}
  {e?.audience&&<section className="encounter-audience" data-testid="broadcast-audience">
   <h3>{t('Audience profile')}: {t(e.audience.profile?.name??'Unknown')}</h3>
   <div className="encounter-audience-grid">{(['A','B'] as const).map(side=><StabilityMeter key={side} value={e.audience.rating?.[side]} label={'Team '+side+(circus?' · Applause':' · Audience rating')}/>)}</div>
   <div className="row">{(e.audience.profile?.ops??[]).map((op:string)=><span className="badge" key={op}>{t(op.replaceAll('_',' '))}</span>)}</div>
   <details><summary>{t('Favored cast roles')}</summary><div className="row">{(e.audience.profile?.classes??[]).map((id:string)=><span className="badge" key={id}>{t(getModuleContent()?.classes?.find((x:any)=>x.id===id)?.name??id.replaceAll('_',' '))}</span>)}</div></details>
   <small>{t(circus?'Varied performances favored by this audience raise applause. Repeating the same ability within two rounds reduces impact; extra actions do not add applause.':'Varied performances favored by this audience raise ratings. Repeating the same ability within two rounds reduces impact; extra actions do not add ratings.')}</small>
  </section>}
  {e&&<div className="encounter-rules">
   <h3><Sparkles size={18}/>{t('Active rules')} ({active.length}/{e.max_active??3})</h3>
   {active.length?active.map((r:any)=><article key={r.id}><b>{t(r.name??r.id)}</b><span className="badge">{r.remaining??'–'} {t('rounds')}</span><p>{t(r.description??'')}</p></article>):<small>{t('No active encounter rules')}</small>}
   {pending.length>0&&<div className="encounter-warning" role="status"><h3><AlertTriangle size={18}/>{t('Upcoming rules')}</h3>{pending.map((r:any,i:number)=><p key={r.id??i}><b>{t(r.name??r.id)}</b> · {t('Round')} {r.round}: {t(r.description??'')}</p>)}</div>}
  </div>}
  {history.length>0&&<details><summary>{t('Encounter history')}</summary>{history.slice(-12).reverse().map((h:any,i:number)=><p key={i}>{t('Round')} {h.round} · {t(h.kind??'')} · {t(h.name??'')}</p>)}</details>}
 </section>
}
