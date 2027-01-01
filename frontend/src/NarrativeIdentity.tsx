import {useEffect,useRef,useState} from 'react';
import {t} from './i18n';
import {AssetIcon} from './AssetIcon';
import {getGroupings} from './moduleConfig';
import {api} from './api';

function AlternativePortrait({c,onChange}:{c:any,onChange?:(value:any)=>void}){
 const alternate=c.narrative_identity?.alternative_form;
 const stored=c.state?.alternative_portraits?.[alternate];
 const media=typeof stored==='string'?stored:stored?.id??stored?.portrait;
 const [job,Job]=useState(''),[busy,Busy]=useState(false),[error,ErrorMessage]=useState(''),[message,Message]=useState('');
 const latest=useRef(onChange);latest.current=onChange;
 useEffect(()=>{
  if(!job)return;let active=true,loading=false,checks=0;
  const poll=async()=>{
   if(loading||!active)return;
   if(++checks>300){if(active){Job('');Message(t('Check recruitment queue for progress.'))}return}
   loading=true;
   try{
    const result=await api('/art-direction/private/alternative-portrait/'+encodeURIComponent(c.id));
    if(!active)return;
    if(['failed','cancelled'].includes(result.status)){Job('');ErrorMessage(result.error??t('Generation cancelled'));return;}
    if(result.status==='complete'){
     const detail=await api('/characters/'+encodeURIComponent(c.id));
     if(!active)return;
     Job('');latest.current?.(detail);Message(t('Portrait updated'));
    }
   }catch{/* temporary connection failure; retry bounded */}
   finally{loading=false}
  };
  const timer=window.setInterval(poll,2000);poll();return()=>{active=false;window.clearInterval(timer)}
 },[job,c.id,alternate,media]);
 if(!alternate)return null;
 const run=async()=>{
  Busy(true);ErrorMessage('');Message('');
  try{
   const r=await api('/art-direction/private/alternative-portrait/'+encodeURIComponent(c.id),'POST',{replace:!!media});
   if(r.status==='complete'){latest.current?.(await api('/characters/'+encodeURIComponent(c.id)));Message(t('Portrait updated'))}else if(r.id)Job(r.id);else Message(t('Check recruitment queue for progress.'));
  }catch(e:any){ErrorMessage(e.message)}finally{Busy(false)}
 };
 return <div className="grid" data-testid="alternate-portrait"><h3>{t('Alternative form portrait')}</h3>
  {media&&<img className="small-portrait" src={'/api/media/'+encodeURIComponent(media)+'?thumb=true'} alt={t(alternate)}/>}
  <button type="button" className="secondary" disabled={busy||!!job} onClick={run}>{t(media?'Regenerate alternative portrait':'Generate alternative portrait')}</button>
  <small className="muted">{t('Primary portrait stays unchanged.')}</small>
  {job&&<small role="status">{t('Queued')}</small>}{message&&<small role="status">{message}</small>}{error&&<p className="error">{error}</p>}
 </div>
}

export function NarrativeIdentity({c,onChange}:{c:any,onChange?:(value:any)=>void}) {
 const n=c?.narrative_identity;
 const neon=c?.neon_dossier;
 if(neon){
  const fields:[string,any][]=[['Original body form',neon.original_body_form],['Current body form',neon.current_body_form],['Original profession',neon.original_profession],['Home district',neon.home_district],['Social background',neon.social_background],['Technology attitude',neon.technology_attitude],['Modification motivation',neon.modification_motivation],['Personal conviction',neon.personal_conviction],['Relationship to AI',neon.ai_attitude],['Former affiliation',neon.former_affiliation],['Personal goal',neon.personal_goal],['Identity perspective',neon.identity_perspective],['Visible age',neon.visible_age],['Actual age',neon.actual_age],['Manufacture year',neon.manufacture_year],['Years of existence',neon.existence_years],['Physical condition',neon.physical_condition],['Development stage',neon.development_stage]];
  return <section className="panel" data-testid="neon-identity"><h2>{t('Neon identity')}</h2><div className="grid">{fields.filter(([,v])=>v!=null).map(([k,v])=><div key={k} className="row spread"><span className="muted">{t(k)}</span><b style={{maxWidth:'100%',overflowWrap:'anywhere'}}>{t(String(v))}</b></div>)}</div>{!!neon.installed_visible_modifications?.length&&<><h3>{t('Installed visible modifications')}</h3><ul>{neon.installed_visible_modifications.map((x:string)=><li key={x}>{t(x)}</li>)}</ul></>}{c.implant_effects&&<div className="grid"><div className="row spread"><span>{t('Capacity used')}</span><b>{c.implant_effects.capacity_used} / {c.implant_effects.capacity}</b></div>{!!Object.values(c.state?.implants??{}).length&&<><h3>{t('Installed implants')}</h3><ul>{Object.entries(c.state?.implants??{}).map(([slot,x]:any)=><li key={slot}>{t(x.facts?.name??slot)} · {t(slot.replaceAll('_',' '))}</li>)}</ul></>}{!!c.implant_effects.abilities?.length&&<><h3>{t('Implant-granted abilities')}</h3><ul>{c.implant_effects.abilities.map((id:string)=><li key={id}>{t(id.replaceAll('_',' '))}</li>)}</ul></>}</div>}</section>
 }
 if(!n)return null;
 const broadcast=c?.broadcast_dossier;
 if(broadcast){
  const age=(x:any)=>x==null?t('Not biological'):String(x);
  const fields:[string,any][]=[['Original programme',broadcast.program_title],['Programme genre',t(broadcast.genre)],['Original role',t(broadcast.original_role)],['Production year',broadcast.production_year],['Broadcast period',String(broadcast.production_year)+'–'+String(broadcast.airing_end)],['Former television network',t(broadcast.former_network)],['Years in the signal',broadcast.existence_years],['Depicted age',age(broadcast.depicted_age)],['Visible age',age(broadcast.visible_age)],['Visual development stage',t(broadcast.visual_stage)],['Audience recognition',t(broadcast.familiarity)],['Broadcast memory',t(broadcast.memory)],['Personal broadcast motivation',t(broadcast.broadcast_motivation)],['Relationship to original programme',t(broadcast.relationship_to_program)],['Awareness of fictional existence',t(broadcast.awareness)],['Original broadcast appearance',t(n.form)],['Alternative guest illustration',n.alternative_form?t(n.alternative_form):t('No alternative form')]];
  return <section className="panel" data-testid="broadcast-identity"><h2>{t('Broadcast identity')}</h2><div className="grid">{fields.map(([k,v])=><div key={k} className="row spread"><span className="muted">{t(k)}</span><b style={{maxWidth:'100%',overflowWrap:'anywhere'}}>{v}</b></div>)}</div>{!c.deleted&&<AlternativePortrait c={c} onChange={onChange}/>}</section>
 }
 const carnival=c?.carnival_dossier;
 if(carnival){
  const age=(x:any)=>x==null?t('Not biological'):String(x);
  const fields:[string,any][]=[['Stage identity',carnival.stage_identity],['Original profession',t(carnival.original_profession)],['Original role',t(carnival.original_role)],['Former troupe',t(carnival.former_troupe)],['Home origin',t(carnival.home_origin)],['Performance style',t(carnival.performance_style)],['Stage technique',t(carnival.stage_technique)],['Personal secret',t(carnival.secret)],['Audience relationship',t(carnival.audience_relationship)],['Personal fear',t(carnival.fear)],['Supernatural origin',t(carnival.supernatural_origin)],['Prop connection',t(carnival.prop_connection)],['Personal motivation',t(carnival.personal_motivation)],['Visible age',age(carnival.visible_age)],['Actual age',age(carnival.actual_age)],...(carnival.fabrication_year!=null?([['Manufacturing period',String(carnival.fabrication_year)],['Material condition',t(carnival.material_condition)]] as [string,any][]):[]),['Original stage form',t(n.form)],['Alternative backstage guise',n.alternative_form?t(n.alternative_form):t('No alternative form')]];
  return <section className="panel" data-testid="carnival-identity"><h2>{t('Carnival identity')}</h2><div className="grid">{fields.map(([k,v])=><div key={k} className="row spread"><span className="muted">{t(k)}</span><b style={{maxWidth:'100%',overflowWrap:'anywhere'}}>{v}</b></div>)}</div>{!c.deleted&&<AlternativePortrait c={c} onChange={onChange}/>}</section>
 }
 const fields=[['Dream name',n.dream_name],['Origin dream',n.origin_dream],['Memory fragment',n.memory_fragment],['Primary form',n.form],['Alternative form',n.alternative_form??t('No alternative form')],['Starting reality stability',n.stability==null?null:String(n.stability)+' / 100'],['Stability preference',n.stability_preference]];
 return <section className="panel" data-testid="narrative-identity"><h2>{t('Dream identity')}</h2><div className="grid">
  {fields.filter(([,v])=>v).map(([k,v])=><div key={k} className="row spread"><span className="muted">{t(k)}</span><b>{t(String(v).replaceAll('_',' '))}</b></div>)}
  {getGroupings().filter((d:any)=>!d.primary&&n.groups?.[d.id]).map((d:any)=><div className="row spread" key={d.id}><span className="muted">{t(d.name)}</span><span className="badge"><AssetIcon assetKey={'group:'+d.id+':'+c.groups?.[d.id]} size={20}/>{t(n.groups[d.id])}</span></div>)}
 </div>{!c.deleted&&<AlternativePortrait c={c} onChange={onChange}/>}</section>
}
