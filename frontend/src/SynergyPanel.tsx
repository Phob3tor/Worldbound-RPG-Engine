import {AllegiancePreview,AllegianceBadges,type Allegiance} from './Factions';
import {RelationshipPreview,RelationshipBadges,type RelationPreview} from './Relationships';
import React,{useEffect,useState} from 'react';
import {Network,CheckCircle2,ChevronDown,ChevronUp} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import './SynergyPanel.css';

type Rule={id:string;name:string;description:string;faction?:string;member_ids?:string[]};
type Result={active:Rule[];inactive:Rule[];modifiers:Record<string,Record<string,number>>;members?:{id:string;name:string;archetype:string}[];distinct_classes:number;relationships?:RelationPreview;allegiances?:Allegiance[]};
const statNames:Record<string,string>={attack:'Attack',defense:'Defense',initiative:'Initiative',status_accuracy:'Status accuracy'};
const signed=(n:number)=>'+'+Math.round(n*1000)/10;

/** Matches the server's real, capped battle modifier calculation. */
export function SynergyPanel({ids}:{ids:string[]}){
 const key=ids.join(',');
 const [result,R]=useState<{key:string;data:Result}|null>(null);
 const [error,E]=useState('');
 const [expanded,X]=useState(false);
 const [retry,Retry]=useState(0);
 useEffect(()=>{
  let live=true;
  E('');
  const timer=window.setTimeout(()=>{
   api('/synergies/preview','POST',{ids:key?key.split(','):[]})
    .then(data=>{if(live)R({key,data})})
    .catch(e=>{if(live)E(String(e.message))});
  },120);
  return()=>{live=false;window.clearTimeout(timer)};
 },[key,retry]);
 const data=result?.key===key?result.data:null;
 return <div className="synergy-panel">
  <div className="row spread"><h4><Network size={16}/> {tr('Team synergies')}</h4>{data&&<span className="badge">{data.active.length} / {data.active.length+data.inactive.length} {tr('active synergies')}</span>}</div>
  {error?<div className="row"><small className="error">{error}</small><button className="secondary" type="button" onClick={()=>Retry(x=>x+1)}>{tr('Retry')}</button></div>:!data?<small>{tr('Calculating synergies…')}</small>:
   <>
    {data.active.length===0&&<small>{tr('Combine different classes or teammates from a common faction to unlock bonuses.')}</small>}
    {data.active.length>0&&<div className="synergy-grid">{data.active.map(s=><div className="synergy-card" key={s.id}><strong><CheckCircle2 size={15}/> {tr(s.name)}</strong>{s.faction&&<small>{tr(s.faction)}</small>}<span>{tr(s.description)}</span></div>)}</div>}
    <AllegiancePreview data={data.allegiances}/>
    <RelationshipPreview data={data.relationships}/>
    {data.members?.some(m=>Object.keys(data.modifiers[m.id]??{}).length>0)&&<div className="synergy-modifiers">{data.members.map(m=>{
      const mods=data.modifiers[m.id]??{};
      if(!Object.keys(mods).length)return null;
      return <div key={m.id}><b>{m.name}</b> {Object.entries(mods).map(([k,v])=><span className="badge" key={k}>{signed(v)}{k==='status_accuracy'?' pp':'%'} {tr(statNames[k]??k)}</span>)}</div>
    })}</div>}
    <button className="synergy-toggle secondary" type="button" onClick={()=>X(!expanded)} aria-expanded={expanded}>{expanded?<ChevronUp size={14}/>:<ChevronDown size={14}/>} {tr('Available team combinations')}</button>
    {expanded&&<div className="synergy-grid inactive">{data.inactive.length?data.inactive.map(s=><div className="synergy-card" key={s.id}><strong>{tr(s.name)}</strong><span>{tr(s.description)}</span></div>):<small>{tr('All synergies unlocked')}</small>}</div>}
    <small className="synergy-note">{tr('Bonuses lock at battle or wave start; only the strongest shared faction counts.')}</small>
   </>}
 </div>
}
export function BattleSynergies({synergies}:{synergies?:Record<string,Result>}){
 const has=(t?:Result)=>!!(t?.active.length||t?.allegiances?.length||t?.relationships?.pairs.some(p=>Object.values(p.bonus).some(x=>Object.keys(x).length>0)));
 if(!synergies||!Object.values(synergies).some(has))return null;
 return <div className="synergy-combat" aria-label={tr('Team synergies')}>{['A','B'].map(side=>has(synergies[side])&&<div key={side} className="synergy-combat-group"><b>{side}</b>{synergies[side].active.map(s=><span className="badge" key={s.id} title={tr(s.description)}><Network size={12}/>{tr(s.name)}{s.faction?' · '+tr(s.faction):''}</span>)}<AllegianceBadges data={synergies[side].allegiances}/><RelationshipBadges data={synergies[side].relationships}/></div>)}</div>
}
