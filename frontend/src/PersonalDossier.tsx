import {useEffect,useState} from 'react';
import {t as tr} from './i18n';
import {api} from './api';

export function PersonalDossier({c,content}:{c:any,content:any}){
 const expedition=!!c?.expedition_dossier;
 const dossier=c?.personal_dossier??c?.expedition_dossier;
 const [journal,J]=useState<any>(null);
 const [story,S]=useState<any>(null),[error,E]=useState(''),[busy,B]=useState('');
 const path='/characters/'+encodeURIComponent(c.id)+'/personal-story';
 const eligible=!!dossier?.story_enabled&&!c.enemy&&!c.deleted;
 const pendingAny=Object.values(story?.jobs??{}).some((j:any)=>['queued','running'].includes(j.status));
 useEffect(()=>{
  let live=true;
  S(null);J(null);E('');
  if(expedition&&!c.enemy&&!c.deleted)api('/museum/character/'+encodeURIComponent(c.id)).then(next=>{if(live)J(next)}).catch(()=>{});
  if(eligible)api(path).then(next=>{if(live)S(next)}).catch(e=>{if(live)E(String(e.message))});
  return()=>{live=false};
 },[c.id,eligible,expedition]);
 useEffect(()=>{
  if(!eligible||!pendingAny)return;
  let live=true;
  const timer=setInterval(()=>api(path).then(next=>{if(live)S(next)}).catch(e=>{if(live)E(String(e.message))}),1500);
  return()=>{live=false;clearInterval(timer)};
 },[c.id,eligible,pendingAny]);
 const request=async(kind:string)=>{
  B(kind);E('');
  try{S(await api(path+'/'+kind,'POST',{}))}
  catch(e:any){E(String(e.message))}finally{B('')}
 };
 if(!dossier)return null;
 const fields=expedition?[
  ['Expedition society',dossier.society],['Species',dossier.species],['Home origin',dossier.origin],
  ['Nationality or affiliation',dossier.nationality],['Cultural background',dossier.cultural_background],
  ['Previous profession',dossier.profession],['Education background',dossier.education],
  ['Expedition motivation',dossier.expedition_motivation],['Personal conviction',dossier.conviction],
  ['Personal fear',dossier.fear],['Personal hope',dossier.hope],['Possible fictional mystery',dossier.mystery]
 ]:[
  ['Resistance network',dossier.network],['Home origin',dossier.origin],['Prewar profession',dossier.prewar_profession],
  ['Personal conviction',dossier.conviction],['Hope for the postwar years',dossier.postwar_hope],
  ['Personal strength',dossier.strength],['Personal vulnerability',dossier.vulnerability]
 ];
 const renderStory=(kind:string,label:string,button:string,locked:boolean)=>{
  const row=story?.stories?.[kind],j=story?.jobs?.[kind];
  const pending=['queued','running'].includes(j?.status);
  return <section className="panel" key={kind}>
   <h3>{tr(label)}</h3>
   <small className="muted">{tr(kind==='epilogue'?'This imagined future is not a recorded or guaranteed event.':'Fictional interpretation of recorded facts; not historical testimony.')}</small>
   {locked?<p className="muted">{tr('Complete the main campaign to unlock a possible epilogue.')}</p>:<button type="button" className="secondary" disabled={!!busy||pending} onClick={()=>request(kind)}>{tr(button)}</button>}
   {pending&&<span className="badge" role="status">{tr(j.status)}</span>}
   {j?.status==='failed'&&<small className="error">{tr(j.error)}</small>}
   {row&&<div><p style={{whiteSpace:'pre-wrap'}}>{row.text}</p><small className="muted">{tr('Recorded facts')}: {row.source_count} · {tr(row.mode)}</small></div>}
  </section>
 };
 return <section className="panel" data-testid={expedition?"expedition-dossier":"personal-dossier"}>
  <h2>{tr(expedition?'Explorer dossier':'Personal file')}</h2>
  <small className="muted">{tr(expedition?'Original fictional character and mysteries, not historical testimony.':'Original fictional character, not a historical person or testimony.')}</small>
  <div className="identity-facts-grid">{fields.map(([title,value])=><div key={String(title)}><small>{tr(String(title))}</small><b>{value?tr(String(value)):'—'}</b></div>)}</div>
  {eligible&&story?.enabled&&<div className="grid">
   {renderStory('life',dossier.story_label??(expedition?'Personal travel report':'Personal life story'),expedition?'Generate travel report':'Generate life story',false)}
   {!expedition&&renderStory('epilogue',dossier.epilogue_label??'Possible postwar epilogue','Generate epilogue',!story.epilogue_unlocked)}
  </div>}
  {expedition&&journal?.journal?.length>0&&<details><summary>{tr("Discovery Journal")} · {journal.journal.length}</summary><div className="grid">{journal.journal.slice(0,20).map((e:any)=><div className="row spread" key={e.id}><b>{tr(e.label)}</b><small>{tr(e.region??"")}</small></div>)}</div></details>}
  {error&&<small className="error">{tr(error)}</small>}
 </section>
}
