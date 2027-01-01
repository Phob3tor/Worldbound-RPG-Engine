import React,{useState} from 'react';
import {Save,Users,Copy,Shield} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import './TeamPresets.css';

export type SavedTeam={
 id:string,name:string,power:number,favorite?:boolean,unavailable?:{id:string,name?:string,reason:string}[],
 data:{members:string[],formation:Record<string,string>,description?:string,strategy?:string,image?:string},
 characters:{id:string,name:string,archived?:boolean,deleted?:boolean,enemy?:boolean}[]
};
export type PresetOptions={
 teams:SavedTeam[],formation:Record<string,string>,onFormation:(formation:Record<string,string>)=>void,
 onLoad:(ids:string[],formation:Record<string,string>)=>void,onSaved:()=>void|Promise<void>,canSave?:boolean
};

const formationOptions=[['front','Front (+8% defense)'],['mid','Mid'],['back','Back (+5% initiative)']];
const normalizedFormation=(formation:Record<string,string>,members:string[])=>Object.fromEntries(members.map(id=>[id,['front','mid','back'].includes(formation?.[id])?formation[id]:'mid']));

function available(t:SavedTeam,exclude:string[]){
 const ids=t.data.members;
 return !t.unavailable?.length&&ids.length>=1&&ids.length<=5&&new Set(ids).size===ids.length&&!ids.some(id=>exclude.includes(id))&&t.characters.length===ids.length&&
  ids.every(id=>t.characters.some(c=>c.id===id&&!c.archived&&!c.deleted&&!c.enemy));
}
export function TeamPresets({selected,names,exclude,options}:{selected:string[],names:Record<string,string>,exclude:string[],options:PresetOptions}){
 const {teams,formation,onFormation,onLoad,onSaved,canSave=true}=options;
 const [loaded,L]=useState(''),[name,N]=useState(''),[busy,B]=useState(false),[err,E]=useState(''),[notice,Notice]=useState('');
 const current=teams.find(t=>t.id===loaded);
 const cleaned=name.trim();
 const duplicate=teams.some(t=>t.name.trim().toLocaleLowerCase()===cleaned.toLocaleLowerCase());
 const otherDuplicate=teams.some(t=>t.id!==loaded&&t.name.trim().toLocaleLowerCase()===cleaned.toLocaleLowerCase());
 const valid=canSave&&selected.length>0&&selected.length<=5&&!selected.some(id=>exclude.includes(id))&&cleaned.length>0&&cleaned.length<=100;
 function select(id:string){
  L(id);E('');Notice('');
  if(!id){N('');return}
  const t=teams.find(x=>x.id===id);
  if(!t||!available(t,exclude)){E(tr('Saved team members unavailable or overlap'));return}
  N(t.name);onLoad([...t.data.members],normalizedFormation(t.data.formation,t.data.members));Notice(tr('Team preset loaded'));
 }
 async function save(update:boolean){
  if(busy||!valid||update&&(!current||otherDuplicate)||!update&&duplicate)return;
  if(update&&!confirm(tr('Replace this team preset with the current selection?')))return;
  B(true);E('');Notice('');
  try{
   const previous=update?current?.data:undefined;
   const body={name:cleaned,members:selected,formation:normalizedFormation(formation,selected),
               description:previous?.description??'',strategy:previous?.strategy??'balanced',image:previous?.image||undefined};
   const row=await api('/teams'+(update?'/'+loaded:''),update?'PUT':'POST',body);
   L(row.id);N(row.name);onFormation(body.formation);Notice(tr(update?'Team preset updated':'Team preset saved'));
   await onSaved();
  }catch(e:any){E(String(e.message))}finally{B(false)}
 }
 return <div className="team-preset-panel">
  <div className="row spread"><strong><Users size={16}/> {tr('Team presets')}</strong><span className="badge">{teams.length} {tr('saved teams')}</span></div>
  <div className="team-preset-controls">
   <label>{tr('Load team preset')}<select aria-label={tr('Load team preset')} value={current?loaded:''} onChange={e=>select(e.target.value)} disabled={busy}>
    <option value="">{tr('Select a preset')}</option>
    {teams.map(t=><option key={t.id} value={t.id} disabled={!available(t,exclude)}>{t.favorite?"★ ":""}{t.name} · {t.data.members.length}/5 · {tr("Power")} {t.power}{!available(t,exclude)?' · '+tr('Unavailable'):''}</option>)}
   </select></label>
   {canSave&&<label>{tr('Preset name')}<input aria-label={tr('Preset name')} value={name} onChange={e=>N(e.target.value)} maxLength={100} disabled={busy}/></label>}
  </div>
  {canSave?<div className="row team-preset-actions"><button type="button" className="secondary" disabled={busy||!valid||duplicate} onClick={()=>save(false)}><Save size={15}/> {tr('Save team preset')}</button>
   {current&&<button type="button" className="secondary" disabled={busy||!valid||otherDuplicate} onClick={()=>save(true)}><Copy size={15}/> {tr('Update team preset')}</button>}
   {current&&<small>{tr('Loaded preset')}: {current.name}</small>}
  </div>:<small className="muted">{tr('Only your own roster recruits can be saved as team presets.')}</small>}
  {err&&<p role="alert" className="error">{tr(err)}</p>}
  {notice&&<p role="status" className="team-preset-notice gold">{notice}</p>}
  {!!selected.length&&<details className="team-preset-formations">
   <summary><Shield size={15}/> {tr('Team formation')}</summary>
   <div className="team-formation-grid">{selected.map((id,i)=><label key={id}>{names[id]||tr('Selected member')+' '+(i+1)}
    <select aria-label={tr('Formation for')+' '+(names[id]||(i+1))} value={formation?.[id]??'mid'} onChange={e=>onFormation({...formation,[id]:e.target.value})}>{formationOptions.map(([value,label])=><option key={value} value={value}>{tr(label)}</option>)}</select>
   </label>)}</div>
  </details>}
  <small className="muted">{tr('Presets are saved to this profile and can also be edited under Teams. Loading one replaces this team selection, including its formation.')}</small>
 </div>
}
