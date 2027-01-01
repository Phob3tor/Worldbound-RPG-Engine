import React,{useEffect,useState} from 'react';
import {Sparkles,Lock,CheckCircle2,BookOpen,RefreshCw,GitBranch} from 'lucide-react';
import {api} from './api';
import {t,getLanguage} from './i18n';
import './Awakening.css';

type Obj=Record<string,any>;
const local=(row:Obj|undefined,field:string)=>row?(getLanguage()==='de'&&row[field+'_de']?String(row[field+'_de']):t(String(row[field]??''))):'';
const num=(n:number)=>Number(n||0).toLocaleString(getLanguage()==='de'?'de-DE':undefined,{maximumFractionDigits:2});
function effectText(effect:Obj,content:any){
 const k=String(effect.stat??'');const [kind,id]=k.split(':');
 if(['unlock_ability','ability_level'].includes(kind)){
  const ability=(content.abilities??[]).find((x:Obj)=>x.id===id);
  return `${t(kind==='unlock_ability'?'Unlock for battle':'Ability potential')} ${t(ability?.name??id)}${kind==='ability_level'?` +${num(effect.amount)}`:''}`;
 }
 const label=id?`${t(kind.replaceAll('_',' '))} · ${t(id.replaceAll('_',' '))}`:t(effect.label??kind.replaceAll('_',' '));
 return `${label} +${num(Number(effect.amount)*100)}${effect.mode==='add'&& !['hp','attack','defense','initiative','healing_power','shield_power'].includes(kind)?' pp':'%'}`;
}
export function AwakeningPanel({c,content,update}:{c:any,content:any,update:(x:any)=>void}){
 const enabled=!!content?.awakening_enabled;
 const [data,D]=useState<Obj|null>(null),[busy,B]=useState(''),[error,E]=useState('');
 const key=c.id+'|'+c.rank+'|'+c.level+'|'+JSON.stringify(c.state?.talents??{});
 useEffect(()=>{let alive=true;if(enabled){D(null);E('');api('/characters/'+encodeURIComponent(c.id)+'/awakening').then(r=>{if(alive)D(r)}).catch(e=>{if(alive)E(String(e.message))})}return()=>{alive=false}},[enabled,key]);
 if(!enabled)return null;
 if(!data)return <section className="panel awakening-panel"><h2><Sparkles size={20}/> {t('Power Awakening')}</h2>{error?<p role="alert" className="error">{t(error)}</p>:<small>{t('Loading development paths…')}</small>}</section>;
 if(!data.enabled)return null;
 const choose=async(path:Obj,node:Obj,index:number)=>{
  if(busy||!node.can_allocate)return;
  if(index===0&&!confirm(t('Choose this exclusive development path? This spends existing talent points and excludes the other paths until a talent refund.')))return;
  B(node.id);E('');try{const next=await api('/characters/'+encodeURIComponent(c.id)+'/talents/allocate','POST',{id:node.id});update(next)}catch(e:any){E(String(e.message))}finally{B('')}
 };
 return <section className="panel awakening-panel" data-testid="awakening-panel"><div className="row spread"><h2><GitBranch size={21}/> {t('Power Awakening')}</h2><span className="badge">{data.remaining}/{data.points} {t('talent points available')}</span></div><p>{t('Discover compatible aspects of your power at normal rank and level milestones. These are existing talent nodes, not an additional progression currency.')}</p>
 <div className="awakening-stage-summary"><div><small>{t('Current awakening stage')}</small><strong>{local(data.stage,'name')}</strong><span>{local(data.stage,'description')}</span></div><div><small>{t('Highest milestone reached')}</small><strong>{local(data.eligible_stage,'name')}</strong><span>{t('Rank')} {data.eligible_stage?.rank}★ · {t('Level')} {data.eligible_stage?.level}</span></div></div>
 <ol className="awakening-stages">{(data.stages??[]).map((stage:Obj)=><li className={stage.attained?'attained':stage.reached?'available':'locked'} key={stage.id} title={local(stage,'description')}><span>{stage.attained?<CheckCircle2 size={16}/>:stage.reached?<Sparkles size={16}/>:<Lock size={16}/>}</span><b>{local(stage,'name')}</b><small>{stage.rank}★ · {t('Level')} {stage.level}</small></li>)}</ol>
 {error&&<p className="error" role="alert">{t(error)}</p>}
 <div className="awakening-paths">{(data.paths??[]).map((path:Obj)=><article key={path.id} className={'awakening-path '+(path.selected?'selected':'')} data-path={path.id}><header><div className="row spread"><h3>{local(path,'name')}</h3>{path.selected&&<span className="badge">{t('Selected path')}</span>}</div><p>{local(path,'description')}</p></header>
 <div className="awakening-nodes">{(path.nodes??[]).map((node:Obj,index:number)=><div className={'awakening-node '+(node.current?'learned':node.can_allocate?'available':'locked')} key={node.id} data-awakening-node={node.id}><div className="row spread"><b>{local(node,'name')}</b>{node.current?<CheckCircle2 size={17}/>:node.can_allocate?<Sparkles size={17}/>:<Lock size={17}/>}</div>{local(node,'description')&&<small>{local(node,'description')}</small>}<div className="row"><small>{node.rank}★ · {t('Level')} {node.level}</small><small>{node.cost} {t('talent points')}</small></div><div className="awakening-effects">{(node.effects??[]).map((effect:Obj,i:number)=><span className="badge" key={i}>{effectText(effect,content)}</span>)}</div>{!node.current&&!node.can_allocate&&node.reason&&<small className="muted">{t(String(node.reason))}</small>}{!node.current&&<button type="button" className={node.can_allocate?'':'secondary'} disabled={c.deleted||!!busy||!node.can_allocate} onClick={()=>choose(path,node,index)}>{t(index===0?'Choose path':'Advance awakening')}</button>}</div>)}</div></article>)}</div>
 <small className="muted">{t('Use the regular talent tree to refund paths where the module permits refunds. Your traits, potential and initial rarity are retained.')}</small></section>;
}

const date=(v:any)=>typeof v==='number'&&Number.isFinite(v)?new Date(v*1000).toLocaleString(undefined,{dateStyle:'medium',timeStyle:'short'}):t('Date not recorded');
export function CharacterChroniclePanel({c,content}:{c:any,content:any}){
 const enabled=!!content?.chronicle_enabled;
 const [data,D]=useState<Obj|null>(null),[busy,B]=useState(''),[error,E]=useState(''),[revision,R]=useState(0);
 const key=c.id+'|'+JSON.stringify(c.state?.history?.slice(-4)??[])+'|'+c.state?.combat?.wins;
 const pending=!!data?.events?.some((x:Obj)=>['queued','running'].includes(x.generation?.status));
 useEffect(()=>{if(!enabled)return;let alive=true,loading=false;const load=async()=>{if(loading)return;loading=true;try{const next=await api('/characters/'+encodeURIComponent(c.id)+'/chronicle');if(alive){D(next);E('')}}catch(e:any){if(alive)E(String(e.message))}finally{loading=false}};load();const timer=pending?window.setInterval(load,1800):null;return()=>{alive=false;if(timer!==null)window.clearInterval(timer)}},[enabled,key,pending,revision]);
 if(!enabled)return null;
 const generate=async(event:Obj)=>{
  if(busy)return;B(event.id);E('');try{const next=await api('/characters/'+encodeURIComponent(c.id)+'/chronicle/'+encodeURIComponent(event.id)+'/lore','POST',{});D(next)}catch(e:any){E(String(e.message))}finally{B('')}
 };
 return <section className="panel chronicle-panel" data-testid="character-chronicle"><div className="row spread"><h2><BookOpen size={20}/> {t('Character chronicle')}</h2><button className="secondary" aria-label={t('Refresh chronicle')} onClick={()=>R(x=>x+1)}><RefreshCw size={15}/> {t('Refresh')}</button></div><p>{t('Only actual special milestones appear here. Generate local narrative text only when you want it; ordinary battles never trigger automatic LLM requests.')}</p>{error&&<p className="error" role="alert">{t(error)}</p>}
 {!data?<p className="muted">{t('Loading chronicle…')}</p>:!(data.events??[]).length?<p className="muted">{t('No documented events yet.')}</p>:<ol className="chronicle-timeline">{(data.events??[]).map((event:Obj)=>{const running=['queued','running'].includes(event.generation?.status);return <li key={event.id} className="chronicle-event" data-chronicle-event={event.event}><div className="row spread"><h3>{local(event,'name')}</h3><span className="muted">{date(event.at)}</span></div><p>{local(event,'summary')}</p>{event.lore&&<div className="chronicle-lore"><p>{event.lore.text}</p><small className="muted">{t(event.lore.mode==='mock'?'Mock test — no AI inference':event.lore.mode==='template'?'Fallback narrative':'Generated locally')} · {String(event.lore.language??'').toUpperCase()}</small></div>}{event.generation?.status==='failed'&&<small className="error" role="alert">{event.generation.error||t('Text generation failed')}</small>}{data.llm_enabled&&!c.enemy&&!c.deleted&&<button className="secondary" type="button" disabled={!!busy||running} onClick={()=>generate(event)}>{t(running?(event.generation.status==='queued'?'Text queued':'Generating text…'):event.lore?'Regenerate story':'Generate story')}</button>}</li>})}</ol>}
 </section>;
}
