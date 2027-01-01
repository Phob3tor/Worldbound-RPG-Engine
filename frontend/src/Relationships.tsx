import React,{useEffect,useState} from 'react';
import {HeartHandshake,Swords,Users,User,Sparkles,ChevronDown,ChevronUp,Plus} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import './Relationships.css';

type Member={id:string;name:string;archetype:string;portrait:string|null;deleted?:boolean;archived?:boolean};
type Chronicle={battle:string;mode:string;outcome:string;affinity:number;rounds:number;at:number;location:string;type:string;previous_type:string};
type Relation={id:string;members:string[];characters:Member[];type:string;type_label?:string;context?:string;context_name?:string;contexts?:{id:string;name:string}[];training?:number;training_enabled?:boolean;bonus?:Record<string,number>;affinity:number;together:number;wins:number;losses:number;draws:number;history:Chronicle[];lore:string;generated_story:string;generation?:{status?:string;mode?:string;error?:string}};
export type RelationPair={members:string[];names:string[];type:string;type_label?:string;affinity:number;together:number;bonus:Record<string,Record<string,number>>};
export type RelationPreview={pairs:RelationPair[];modifiers:Record<string,Record<string,number>>};
const outcomeNames:Record<string,string>={win:'Victory',loss:'Defeat',draw:'Draw'};
const statNames:Record<string,string>={attack:'Attack',defense:'Defense',initiative:'Initiative'};
const sign=(n:number)=>(n>0?'+':'')+n;
const percent=(n:number)=>Math.round(n*1000)/10;
const hasBonus=(pair:RelationPair)=>Object.values(pair.bonus).some(x=>Object.keys(x).length>0);
const TypeIcon=({type}:{type:string})=>type==='Friends'?<HeartHandshake size={16}/>:type==='Rivals'?<Swords size={16}/>:<Users size={16}/>;
function TypeBadge({type,label}:{type:string;label?:string}){return <span className={'relation-type '+type.toLowerCase()}><TypeIcon type={type}/>{tr(label??type)}</span>}
function Portrait({c}:{c:Member}){return c.portrait?<img className="relation-portrait" src={'/api/media/'+c.portrait+'?thumb=true'} alt={c.name} loading="lazy"/>:<div className="relation-portrait placeholder"><User size={25}/></div>}

function RelationCard({r,character,onUpdate}:{r:Relation;character:string;onUpdate:(r:Relation)=>void}){
 const other=r.characters.find(c=>c.id!==character);
 const [draft,D]=useState(r.lore),[context,C]=useState(r.context??''),[busy,B]=useState(false),[error,E]=useState(''),[show,X]=useState(false);
 const status=r.generation?.status??'idle',generating=status==='queued'||status==='running';
 useEffect(()=>{D(r.lore);C(r.context??'')},[r.id,r.lore,r.context]);
 if(!other)return null;
 async function save(){
  if(busy)return;B(true);E('');
  try{onUpdate(await api('/relationships/'+r.id,'PATCH',{lore:draft,...(r.contexts?.length?{context}:{})}))}catch(e:any){E(String(e.message))}finally{B(false)}
 }
 async function generate(){
  if(busy||generating)return;B(true);E('');
  try{onUpdate(await api('/relationships/'+r.id+'/generate','POST'))}catch(e:any){E(String(e.message))}finally{B(false)}
 }
 return <article className="relation-card" data-relationship-id={r.id}>
  <header className="relation-header"><Portrait c={other}/><div><h3>{other.name}</h3><small>{tr(other.archetype)} {other.archived?' · '+tr('Archived'):other.deleted?' · '+tr('Trash'):''}</small><TypeBadge type={r.type} label={r.type_label}/></div><div className="relation-score"><strong>{sign(r.affinity)}</strong><small>{tr('Affinity')}</small></div></header>
  <div className="relation-meter" aria-label={tr('Affinity')+' '+r.affinity}><i style={{left:r.affinity<0?50+r.affinity/2+'%':'50%',width:Math.abs(r.affinity)/2+'%',background:r.affinity<0?'#d58183':'#8bcba5'}}/></div>
  <div className="row relation-record"><span className="badge">{Math.max(0,r.together-(r.training??0))} {tr('shared battles')}</span>{r.training_enabled&&<span className="badge">{r.training??0} {tr('shared training journeys')}</span>}<span className="badge">{r.wins} {tr('wins')}</span><span className="badge">{r.losses} {tr('losses')}</span><span className="badge">{r.draws} {tr('draws')}</span></div>
  <p className="relation-bonus">{r.bonus&&Object.keys(r.bonus).length?Object.entries(r.bonus).map(([k,v])=>sign(percent(v))+'% '+tr(statNames[k]??k)).join(' · '):r.type==='Friends'?tr('Friends gain 3% defense and 2% initiative when fighting together.'):r.type==='Rivals'?tr('Rivals gain 3% attack when fighting together.'):tr('Three shared completed battles and affinity ±15 unlock a relationship combat bonus.')}</p>
  {Boolean(r.contexts?.length)&&<label>{tr('Relationship context')}<select value={context} onChange={e=>C(e.target.value)}><option value=''>{tr('None')}</option>{r.contexts?.map(x=><option key={x.id} value={x.id}>{tr(x.name)}</option>)}</select></label>}<h4>{tr('Shared lore')}</h4><textarea aria-label={tr('Shared lore')+' '+other.name} rows={4} maxLength={6000} value={draft} onChange={e=>D(e.target.value)} placeholder={tr('Write their shared backstory…')}/>
  <div className="row"><button className="secondary" disabled={busy||draft===r.lore&&context===(r.context??'')} onClick={save}>{tr('Save shared lore')}</button><button className="secondary" disabled={busy||generating} onClick={generate}><Sparkles size={15}/>{r.generated_story?tr('Regenerate shared story'):tr('Generate shared story')}</button>{generating&&<span className="badge">{tr(status)}</span>}{status==='failed'&&<small className="error">{r.generation?.error??tr('Generation failed')}</small>}</div>
  {r.generated_story&&<blockquote className="relation-story"><small>{r.generation?.mode==='mock'?tr('Mock story · no AI inference'):tr('Generated shared story')}</small><p>{r.generated_story}</p></blockquote>}
  {error&&<p className="error" role="alert">{tr(error)}</p>}
  {r.history.length>0&&<><h4>{tr('Shared chronicle')}</h4><div className="relation-history">{[...r.history].reverse().slice(0,show?25:4).map(e=><div key={e.battle} className="relation-event"><span>{new Date(e.at*1000).toLocaleDateString()}</span><strong>{tr(outcomeNames[e.outcome]??e.outcome)}</strong><span>{tr(e.mode)} · {e.rounds} {tr('rounds')}</span><span>{tr('Affinity')} {sign(e.affinity)}</span>{e.type!==e.previous_type&&e.type&&<TypeBadge type={e.type}/>}</div>)}</div>{r.history.length>4&&<button className="secondary" onClick={()=>X(!show)}>{show?<ChevronUp size={14}/>:<ChevronDown size={14}/>} {tr(show?'Show less':'Show full chronicle')}</button>}</>}
 </article>
}

export function RelationshipPanel({c}:{c:any}){
 const [rows,R]=useState<Relation[]>([]),[loaded,L]=useState(false),[error,E]=useState(''),[query,Q]=useState(''),[page,P]=useState(1),[candidates,C]=useState<{characters:Member[];total:number;limit:number}>({characters:[],total:0,limit:18}),[open,O]=useState(false),[busy,B]=useState(false);
 const refresh=async()=>{try{R(await api('/relationships?character='+encodeURIComponent(c.id)));L(true)}catch(e:any){E(String(e.message));L(true)}};
 useEffect(()=>{R([]);L(false);refresh()},[c.id]);
 const pending=rows.some(r=>['queued','running'].includes(r.generation?.status??''));
 useEffect(()=>{if(!pending)return;const timer=window.setInterval(refresh,1400);return()=>window.clearInterval(timer)},[pending,c.id]);
 useEffect(()=>{
  if(!open)return;
  let live=true;const timer=window.setTimeout(()=>api('/characters?'+new URLSearchParams({q:query,page:String(page),limit:'18',enemy:'false',exclude:c.id})).then(x=>{if(live)C(x)}).catch(e=>{if(live)E(String(e.message))}),130);
  return()=>{live=false;window.clearTimeout(timer)};
 },[open,query,page,c.id]);
 const merge=(r:Relation)=>R(old=>[...old.filter(x=>x.id!==r.id),r].sort((a,b)=>b.together-a.together||Math.abs(b.affinity)-Math.abs(a.affinity)||a.id.localeCompare(b.id)));
 async function add(id:string){
  if(busy)return;B(true);E('');
  try{merge(await api('/relationships','POST',{members:[c.id,id]}));O(false)}catch(e:any){E(String(e.message))}finally{B(false)}
 }
 const existing=new Set(rows.flatMap(r=>r.members));
 return <div className="panel relation-panel">
  <div className="row spread"><h2><HeartHandshake size={22}/> {tr('Relationships')}</h2><button className="secondary" disabled={c.deleted||c.archived} onClick={()=>O(!open)}><Plus size={16}/>{tr('Add relationship')}</button></div>
  <p>{tr('Relationships grow through completed Arena, Campaign, Survival, Dungeon and Raid battles, plus first Tower clears. Wins add 5 affinity, losses subtract 4, draws add 1. Practice battles and simulations do not change affinity.')}</p>
  <small>{tr('Affinity is bounded between -100 and +100. Bonuses only apply to teammates in a new battle and are capped at 6% per relationship stat.')}</small>
  {error&&<p className="error">{tr(error)}</p>}
  {open&&<div className="relation-picker"><label>{tr('Search characters')}<input value={query} placeholder={tr('Search')} onChange={e=>{Q(e.target.value);P(1)}}/></label><div className="relation-candidates">{candidates.characters.map(m=><button type="button" className="secondary" key={m.id} disabled={busy||existing.has(m.id)} onClick={()=>add(m.id)}><Portrait c={m}/><span><b>{m.name}</b><small>{tr(m.archetype)} {existing.has(m.id)?' · '+tr('Already connected'):''}</small></span></button>)}</div><div className="row"><button disabled={page<=1} className="secondary" onClick={()=>P(v=>v-1)}>‹</button><span>{page} / {Math.max(1,Math.ceil(candidates.total/candidates.limit))}</span><button disabled={page*candidates.limit>=candidates.total} className="secondary" onClick={()=>P(v=>v+1)}>›</button></div></div>}
  {!loaded?<small>{tr('Loading relationships…')}</small>:rows.length===0?<p className="muted">{tr('No relationships yet. Fight alongside other recruits or start a shared backstory.')}</p>:<div className="relation-grid">{rows.map(r=><RelationCard key={r.id} r={r} character={c.id} onUpdate={merge}/>)}</div>}
 </div>
}

export function RelationshipPreview({data}:{data?:RelationPreview}){
 if(!data?.pairs?.length)return null;
 return <div className="relationship-preview"><h4>{tr('Shared bonds')}</h4><div className="relationship-pairs">{data.pairs.map(p=><div key={p.members.join(':')} className="relationship-pair"><TypeBadge type={p.type} label={p.type_label}/><strong>{p.names.join(' & ')}</strong><small>{tr('Affinity')} {sign(p.affinity)} · {p.together} {tr('shared battles')}</small>{hasBonus(p)&&<div className="row">{p.members.map((id,i)=>Object.entries(p.bonus[id]??{}).map(([k,v])=><span className="badge" key={id+k}>{p.names[i]} +{percent(v)}% {tr(statNames[k]??k)}</span>))}</div>}</div>)}</div></div>
}

export function RelationshipBadges({data}:{data?:RelationPreview}){
 return <>{data?.pairs?.filter(hasBonus).map(p=><span className="badge relationship-battle-badge" key={p.members.join(':')} title={p.names.join(' & ')}><TypeIcon type={p.type}/>{tr(p.type_label??p.type)} · {p.names.join(' & ')}</span>)}</>
}
type Change={members:string[];names:string[];affinity:number;delta:number;type:string;previous_type:string;together:number};
export function RelationshipChanges({changes}:{changes?:Change[]}){
 if(!changes?.length)return null;
 return <div className="panel relation-results"><h3>{tr('Shared bonds developed')}</h3>{changes.map(c=><div key={c.members.join(':')} className="row"><strong>{c.names.join(' & ')}</strong><span className="badge">{tr('Affinity')} {sign(c.delta)} → {sign(c.affinity)}</span><TypeBadge type={c.type}/>{c.type!==c.previous_type&&<small>{tr('Relationship changed')}</small>}</div>)}</div>
}
