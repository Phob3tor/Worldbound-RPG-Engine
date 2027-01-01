import {useEffect,useRef,useState} from 'react';
import {t as tr} from './i18n';
import {api} from './api';
import {AssetIcon} from './AssetIcon';

const text=(v:any)=>v==null||v===''?'—':tr(String(v));
const label=(v:string)=>tr(v.replaceAll('_',' '));
const signed=(n:number)=>n>=0?'+'+n:String(n);

export function AgentDossier({c,content,onChange}:{c:any,content:any,onChange:(c:any)=>void}){
 const dossier=c?.agent_dossier;
 const [busy,B]=useState(false),[error,E]=useState(''),[msg,M]=useState(''),[pending,P]=useState<string[]>([]),[contacts,C]=useState<any[]>([]);
 const changeRef=useRef(onChange);changeRef.current=onChange;
 const card=useRef(c);card.current=c;
 useEffect(()=>{if(!dossier||c.enemy)return;let active=true;api('/network/character/'+encodeURIComponent(c.id)).then(x=>{if(active)C(Array.isArray(x.contacts)?x.contacts:[])}).catch(()=>{});return()=>{active=false}},[c.id,!!dossier]);
 useEffect(()=>{
  if(!pending.length)return;let active=true,loading=false,checks=0;
  async function poll(){
   if(loading||!active)return;if(++checks>240){P([]);return}loading=true;
   try{
    const r=await api('/characters/'+encodeURIComponent(c.id)+'/costumes');
    const fresh=await api('/characters/'+encodeURIComponent(c.id));
    if(!active)return;
    const remaining=pending.filter(p=>r.jobs?.some((j:any)=>j.preset===p&&['queued','running','paused'].includes(j.status)));
    if(remaining.length!==pending.length){P(remaining);changeRef.current(fresh)}
   }catch{/* retry on temporary connection */}
   finally{loading=false}
  }
  const timer=window.setInterval(poll,2500);poll();return()=>{active=false;window.clearInterval(timer)}
 },[pending.join(','),c.id]);
 if(!dossier)return null;
 const mutate=async(action:string,id:string)=>{
  B(true);E('');M('');try{onChange(await api('/characters/'+encodeURIComponent(c.id)+'/cover/'+action,'POST',{cover_id:id}));M(tr(action==='unlock'?'Cover unlocked':'Cover selected'))}catch(e:any){E(e.message)}finally{B(false)}
 };
 const image=async(cover:any)=>{
  B(true);E('');M('');
  try{
   await api('/characters/'+encodeURIComponent(c.id)+'/costumes/generate','POST',{preset:cover.preset,seed_mode:'original'});
   P(v=>[...new Set([...v,cover.preset])]);M(tr('Costume generation queued'));
  }catch(e:any){E(e.message)}finally{B(false)}
 };
 const d=dossier,disabled=c.enemy||c.deleted||c.archived;
 const facts=[['Codename',d.codename],['Cover name',d.cover_name],['Cultural Origin',d.cultural_origin],['Professional Background',d.professional_background],['Loyalty Profile',d.loyalty_profile],['Specialization',d.specialization],['Agent rank',d.rank],['Security clearance',d.clearance],['Known languages',(d.languages??[]).map((x:string)=>tr(x)).join(' · ')],['Active cover',d.active_cover_name],['Fame',c.fame?.points]];
 return <section className="panel" data-testid="agent-dossier">
  <h2>{tr('Agent dossier')}</h2>
  <div className="identity-facts-grid">{facts.map(([k,v])=><div key={k}><small>{tr(k)}</small><b>{text(v)}</b></div>)}</div>
  <div className="stat-grid">{[['loyalty','Loyalty'],['discretion','Discretion'],['determination','Determination'],['analysis','Analytical ability']].map(([key,title])=><div key={key}><small>{tr(title)}</small><b>{d.ratings?.[key]??'—'} / 100</b></div>)}</div>
  <h3>{tr('Known contacts')}</h3>
  {contacts.length?<div className="grid">{contacts.map((x:any)=><div className="row spread" key={x.id}><b>{x.name}</b><span>{tr(x.region??'')} · {tr(x.specialty??'')} · {tr('Trust')}: {x.trust}</span></div>)}</div>:<p className="muted">{tr('No contacts assigned yet.')}</p>}
  <h2>{tr('Cover identities')}</h2><p>{tr('Choose a cover before the encounter; portraits are optional.')}</p><small className="muted">{tr('Cover selection affects only fictional RPG bonuses.')}</small>
  <div className="grid two agent-cover-grid">
   {(d.covers??[]).map((cover:any)=>{
    const active=d.active_cover===cover.id;
    return <article className="panel" key={cover.id} data-cover-id={cover.id}>
     <div className="row spread"><h3>{tr(cover.name)}</h3>{active&&<span className="badge">{tr('Cover active')}</span>}</div>
     {cover.portrait&&<img className="small-portrait" src={'/api/media/'+encodeURIComponent(cover.portrait)+'?thumb=true'} alt={tr(cover.name)} loading="lazy"/>}
     <div className="row">{Object.entries(cover.mods??{}).map(([k,v])=><span className="badge" key={k}>{label(k)} {signed(Math.round(Number(v)*100))}%</span>)}</div>
     <p><small>{tr('Starting Intel')}: {signed(cover.intel_bonus??0)} · {tr('Starting Influence')}: {signed(cover.influence_bonus??0)} · {tr('Exposure change')}: {signed(cover.exposure_delta??0)}</small></p>
     <div><small>{tr('Cover-compatible mission types')}</small><div className="row">{cover.mission_types.map((x:string)=><span className="badge" key={x}>{label(x)}</span>)}</div></div>
     <div><small>{tr('Cover equipment categories')}</small><div className="row">{cover.equipment_tags.map((x:string)=><span key={x} className="badge">{label(x)}</span>)}</div></div>
     <small>{tr('Cover actions')}: {(cover.abilities??[]).map((id:string)=>tr(content.abilities?.find((a:any)=>a.id===id)?.name??id)).join(' · ')||tr('No special actions')}</small>
     {!cover.eligible&&<p className="muted">{tr('Unlocks at level')} {cover.unlock_level} · {tr('Requires compatible class')}</p>}
     <div className="row">
      {cover.unlocked?<button type="button" className={active?'secondary':''} disabled={disabled||busy||active||!cover.eligible} onClick={()=>mutate('select',cover.id)}>{tr(active?'Cover active':'Select cover')}</button>:<button type="button" disabled={disabled||busy||!cover.eligible} onClick={()=>mutate('unlock',cover.id)}>{tr('Unlock cover')}</button>}
      {cover.unlocked&&<button type="button" className="secondary" disabled={disabled||busy||pending.includes(cover.preset)} onClick={()=>image(cover)}>{tr(pending.includes(cover.preset)?'Queued':'Generate cover portrait')}</button>}
     </div>
    </article>
   })}
  </div>
  {msg&&<p className="gold" role="status">{msg}</p>}{error&&<p className="error">{error}</p>}
 </section>
}

export function CoverSelectionCompact({c,onChange}:{c:any,onChange:(c:any)=>void}){
 const d=c?.agent_dossier;
 const [busy,B]=useState(false),[error,E]=useState('');
 const choices=(d?.covers??[]).filter((x:any)=>x.eligible&&x.unlocked);
 if(!choices.length)return null;
 return <div><label>{tr('Active cover')} · {c.name}<select aria-label={tr('Active cover')+' · '+c.name} value={d.active_cover??''} disabled={busy} onChange={async e=>{B(true);E('');try{onChange(await api('/characters/'+encodeURIComponent(c.id)+'/cover/select','POST',{cover_id:e.target.value}))}catch(err:any){E(err.message)}finally{B(false)}}}>{choices.map((x:any)=><option value={x.id} key={x.id}>{tr(x.name)}</option>)}</select></label>{error&&<small className="error">{error}</small>}</div>
}
