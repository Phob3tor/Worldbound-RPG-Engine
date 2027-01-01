import {useEffect,useState} from 'react';
import {t as tr} from './i18n';
import {api} from './api';

export function IntellectualDossier({c,content}:{c:any,content:any}){
 const dossier=c?.intellectual_dossier;
 const [academy,A]=useState<any>(null),[error,E]=useState('');
 useEffect(()=>{
  A(null);E('');
  let live=true;
  if(dossier&&!c.enemy&&!c.deleted){api('/academy/character/'+encodeURIComponent(c.id)).then(x=>{if(live)A(x)}).catch(e=>{if(live)E(String(e.message))});}
  return()=>{live=false};
 },[c.id,c.enemy,c.deleted,!!dossier]);
 if(!dossier)return null;
 const fields=[
  ['Philosophical school',dossier.school],['Origin region',dossier.origin],
  ['Professional background',dossier.professional_background],['Philosophical interest',dossier.interest],
  ['Preferred discussion method',dossier.discussion_method],['Intellectual specialization',dossier.specialization],
  ['Prior academy affiliation',dossier.academy_affiliation]
 ];
 const list=(items:any[],empty:string)=><div className="row">{items?.length?items.map((p:any)=><span className="badge" key={p.id}>{p.name??tr(p.title)}</span>):<small className="muted">{tr(empty)}</small>}</div>;
 return <section className="panel" data-testid="intellectual-dossier">
  <h2>{tr('Intellectual profile')}</h2>
  <div className="identity-facts-grid">{fields.map(([title,value])=><div key={String(title)}><small>{tr(String(title))}</small><b>{value?tr(String(value)):'—'}</b></div>)}</div>
  <h3>{tr('Personal convictions')}</h3>
  <small className="muted">{tr("Character's fictional convictions, not established historical doctrine.")}</small>
  <ul>{(dossier.convictions??[]).map((text:string)=><li key={text}>{tr(text)}</li>)}</ul>
  <small className="muted">{tr('Fictional RPG attributes do not measure actual intelligence or philosophical merit.')}</small>
  {academy&&<div className="grid">
   <h3>{tr('Academy relationships')}</h3>
   <div><small>{tr('Mentors')}</small>{list(academy.mentors,'No mentors yet.')}</div>
   <div><small>{tr('Students')}</small>{list(academy.students,'No students yet.')}</div>
   <div><small>{tr('Published treatises')}</small>{list(academy.publications,'No publications yet.')}</div>
   <div><small>{tr('Current academy assignment')}</small><p>{academy.assigned_room?tr(academy.assigned_room.replaceAll('_',' ').replace(/\b\w/g,(x:string)=>x.toUpperCase())):tr('Not assigned')}</p></div>
  </div>}
  {error&&<small className="muted">{error}</small>}
 </section>
}
