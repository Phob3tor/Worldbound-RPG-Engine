import React,{useState,useEffect,useRef} from 'react';
import {Image} from 'lucide-react';
import {api} from './api';
import {t} from './i18n';
import {GenerationTelemetry} from './GenerationTelemetry';
import {getModuleContent,getSecondaryGroups} from './moduleConfig';
import './GenerationStudio.css';

type Selection={ids:string[]}|{species:string}|{faction:string}|{all:true};
function SeedChoice({value,onChange}:{value:string,onChange:(v:string)=>void}){return <label>{t('Regeneration seed')}<select aria-label={t('Regeneration seed')} value={value} onChange={e=>onChange(e.target.value)}><option value="original">{t('Keep original seed')}</option><option value="new">{t('Use a new seed')}</option></select></label>}
async function queue(selection:Selection,seed:string,missing:boolean,replace:boolean){return api('/art-direction/private/portraits','POST',{...selection,seed_mode:seed,include_missing:missing,replace_manual:replace})}
const resultText=(r:any)=>`${t('Accepted into plan')}: ${r.added??r.ids?.length??0}${r.dispatched!=null?' · '+t('Queued')+': '+r.dispatched:''} · ${t('Skipped')}: ${r.skipped??0} · ${t('Waiting for queue capacity')}: ${r.remaining??0}`;
export function PortraitBulkControls({ids,species,faction,enemy=false}:{ids:string[],species:string,faction:string,enemy?:boolean}){
 const [seed,S]=useState('original'),[missing,M]=useState(false),[manual,Manual]=useState(false),[busy,B]=useState(false),[result,R]=useState(''),[err,E]=useState(''),[open,Open]=useState(false),[targetSpecies,Species]=useState(species),[targetFaction,Faction]=useState(faction);
 useEffect(()=>Species(species),[species]);useEffect(()=>Faction(faction),[faction]);
 const content=getModuleContent()??{},speciesChoices=[...new Set<string>(Object.values(content.species??{}).map((x:any)=>x.species))].filter(Boolean);
 const factionChoices=[...new Map<string,string>([...(content.factions??[]).map((x:any)=>[String(x.id),x.name??x.id] as [string,string]),...getSecondaryGroups(content).flatMap((g:any)=>(g.members??[]).map((m:any)=>[String(m.id),g.name+' · '+m.name] as [string,string]))]).entries()];
 const run=async(selection:Selection,label:string)=>{
  const warning=t('Regenerate these portraits? All character data stays unchanged. Existing pictures stay visible until generation succeeds.');
  if(!confirm(warning+'\n'+label+(manual?'\n'+t('Manual uploads will also be eligible for replacement.'):'')))return;
  B(true);E('');R('');try{R(resultText(await queue(selection,seed,missing,manual)))}catch(e:any){E(e.message)}finally{B(false)}
 };
 return <details className="gs-subpanel" onToggle={e=>Open(e.currentTarget.open)}><summary><Image size={16}/> {t('Regenerate character portraits')}</summary><p>{t('Regenerate selected character portraits or target an entire species, faction or module. Other character data and progress are preserved. Manual images are protected unless explicitly included.')}</p>
 <div className="gs-portrait-controls"><SeedChoice value={seed} onChange={S}/><label className="gs-check"><input type="checkbox" checked={missing} onChange={e=>M(e.target.checked)}/> {t('Also generate missing images')}</label><label className="gs-check"><input type="checkbox" checked={manual} onChange={e=>Manual(e.target.checked)}/> {t('Include manual uploads')}</label></div>
 {!enemy&&<div className="form-grid">{speciesChoices.length>0&&<label>{t('Species to regenerate')}<select aria-label={t('Species to regenerate')} value={targetSpecies} onChange={e=>Species(e.target.value)}><option value="">{t('Choose a species')}</option>{speciesChoices.map(v=><option key={v} value={v}>{t(v)}</option>)}</select></label>}{factionChoices.length>0&&<label>{t('Faction to regenerate')}<select aria-label={t('Faction to regenerate')} value={targetFaction} onChange={e=>Faction(e.target.value)}><option value="">{t('Choose a faction')}</option>{factionChoices.map(([id,name])=><option key={id} value={id}>{t(name)}</option>)}</select></label>}</div>}<div className="row"><button className="secondary" disabled={busy||!ids.length} onClick={()=>run({ids},`${t('Selected')}: ${ids.length}`)}>{t('Regenerate selected portraits')} ({ids.length})</button>{!enemy&&<><button className="secondary" disabled={busy||!targetSpecies} onClick={()=>run({species:targetSpecies},`${t('Species')}: ${t(targetSpecies)}`)}>{t('Regenerate species')}{targetSpecies?' · '+t(targetSpecies):''}</button><button className="secondary" disabled={busy||!targetFaction} onClick={()=>run({faction:targetFaction},`${t('Faction')}: ${t(targetFaction)}`)}>{t('Regenerate faction')}{targetFaction?' · '+t(targetFaction):''}</button><button className="danger" disabled={busy} onClick={()=>run({all:true},t('All character portraits'))}>{t('Regenerate all character portraits')}</button></>}</div>
 <small className="muted">{t('Large portrait requests continue automatically as queue capacity becomes available. Pause, resume or cancel the plan in Generation Studio.')}</small>{result&&<p role="status" className="gold">{result}</p>}{err&&<p className="error" role="alert">{err}</p>}{open&&<GenerationTelemetry namespace="master" title="Regeneration plan progress" compact/>}
 </details>;
}
export function PortraitSingleControls({id,portrait,onUpdated}:{id:string,portrait?:string,onUpdated?:(character:any)=>void}){
 const [seed,S]=useState('original'),[busy,B]=useState(false),[result,R]=useState(''),[err,E]=useState(''),[pending,Pending]=useState(false);
 const latest=useRef(onUpdated);latest.current=onUpdated;
 useEffect(()=>{if(!pending)return;let active=true,loading=false,checks=0;const load=async()=>{if(loading)return;if(++checks>300){Pending(false);return}loading=true;try{const c=await api('/characters/'+encodeURIComponent(id));if(active&&c.portrait&&c.portrait!==portrait){Pending(false);R(t('Portrait updated'));latest.current?.(c)}}catch{}finally{loading=false}};const i=window.setInterval(load,2000);load();return()=>{active=false;window.clearInterval(i)}},[id,portrait,pending]);
 const run=async()=>{if(!confirm(t('Regenerate this private portrait? The previous image stays until replacement is ready.')+'\n'+t('This explicitly permits replacing the current image, including a manual upload.')))return;B(true);E('');R('');try{const r=await queue({ids:[id]},seed,true,true);R(resultText(r));Pending(!!(r.added??r.ids?.length))}catch(e:any){E(e.message)}finally{B(false)}};
 return <div className="gs-subpanel"><div className="gs-portrait-controls"><SeedChoice value={seed} onChange={S}/><button className="secondary" disabled={busy} onClick={run}><Image size={15}/> {t(portrait?'Regenerate portrait':'Generate portrait')}</button></div>{result&&<small className="gold" role="status">{result}</small>}{err&&<small className="error" role="alert">{err}</small>}</div>;
}
