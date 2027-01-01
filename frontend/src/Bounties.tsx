import React,{useEffect,useState} from 'react';
import {ArrowLeft,CheckCircle2,RefreshCw,Shield,Swords,Target} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import {AssetIcon} from './AssetIcon';
import {DailyReset,DailyReward} from './Market';
import {BattlePage} from './Battle';
import './DailyMarket.css';
import './WantedPoster.css';

type WantedOpponent={id?:string;name:string;alias?:string;portrait?:string;archetype?:string;faction?:string;species?:string;abilities?:any[];weaknesses?:any};
type Wanted={poster_media?:string;opponents?:WantedOpponent[]};
type Bounty={wanted?:Wanted;poster_media?:string;opponents?:WantedOpponent[];id:string;day:string;slot:string;tier:string;name:string;description:string;rank:number;level:number;size:number;difficulty:string;multiplier:number;archetypes:string[];background:string;background_media?:string;cleared:boolean;set_name:string;reward:{promotion:number;training:number;xp:number;gear_count:number;tokens:Record<string,number>}};
type Catalog={day:string;expires:number;server_time:number;completed:number;bounties:Bounty[]};
function scene(b:Bounty):React.CSSProperties|undefined{
 return b.background_media?{backgroundImage:'linear-gradient(#17101d88,#17101dd9),url(/api/media/'+encodeURIComponent(b.background_media)+')'}:undefined
}
function RivalTeam({b}:{b:Bounty}){
 return <><div className="row daily-item-meta"><span className="badge">{b.rank}★ · LV {b.level}</span><span>{b.size} {tr("opponents")}</span><span>{tr(b.difficulty)}</span><span>+{Math.round((b.multiplier-1)*100)}% {tr("enemy strength")}</span></div><div className="daily-rival-team">{b.archetypes.map((cl,i)=><span className="badge" key={cl+'-'+i}><AssetIcon assetKey={'class:'+cl} size={24} fallback={<Shield size={15}/>}/>{tr(cl)}</span>)}</div></>
}
function names(values:any):string[]{return Array.isArray(values)?values.map(v=>typeof v==='string'?tr(v):tr(v.name??v.type??v.id??'Unknown')+(typeof v.value==='number'?' '+Math.round(v.value*1000)/10+'%':'')):values&&typeof values==='object'?Object.entries(values).map(([k,v])=>tr(k)+(typeof v==='number'?' '+Math.round(v*1000)/10+'%':'')):[]}
export function WantedPoster({b}:{b:Bounty}){
 if(!b.wanted)return null;const wanted=b.wanted,opponents=wanted.opponents??b.opponents??[],poster=wanted.poster_media??b.poster_media;
 return <article className="wanted-poster" data-testid="wanted-poster" style={poster?{'--poster-art':`url('/api/media/${encodeURIComponent(poster)}')`} as React.CSSProperties:undefined}>
  <div className="wanted-heading"><div className="wanted-ornament">✶ ✶ ✶</div><h2>{tr('WANTED')}</h2><strong>{tr(b.name)}</strong><small>{tr(b.tier)} · {b.day} UTC</small></div>
  <div className="wanted-opponents">{opponents.map((o,i)=><div className="wanted-opponent" key={o.id??o.name+'-'+i}><div className="wanted-portrait">{o.portrait?<img src={'/api/media/'+encodeURIComponent(o.portrait)+'?thumb=true'} alt={o.name} loading="lazy"/>:<Target size={44}/>}</div><div><h3>{o.name}</h3>{o.alias&&<p className="wanted-alias">“{o.alias}”</p>}<p>{[o.archetype,o.species,o.faction].filter(Boolean).map(x=>tr(String(x))).join(' · ')}</p>{names(o.abilities).length>0&&<p><b>{tr('Known abilities')}: </b>{names(o.abilities).join(' · ')}</p>}{names(o.weaknesses).length>0&&<p><b>{tr('Known weaknesses')}: </b>{names(o.weaknesses).join(' · ')}</p>}</div></div>)}</div>
  <div className="wanted-rewards"><b>{tr('Bounty reward')}</b><span>{b.reward.training>0?`${b.reward.training} ${tr('TP')}`:''}{b.reward.promotion>0?' · '+b.reward.promotion+' '+tr('PP'):''}{b.reward.xp>0?' · '+b.reward.xp+' XP':''}</span>{b.cleared&&<strong>{tr('Cleared')}</strong>}</div>
 </article>
}
export function BountiesPage({refresh}:{refresh:()=>void}){
 const[data,D]=useState<Catalog|null>(null),[selected,S]=useState<Bounty|null>(null),[loading,L]=useState(true),[error,E]=useState('');
 async function load(){try{D(await api('/bounties'));E('')}catch(e:any){E(String(e.message??e))}finally{L(false)}}
 useEffect(()=>{load()},[]);
 function clear(){S(null);load()}
 function onRefresh(){refresh();load()}
 if(selected)return <div className="grid">
  <button className="secondary daily-back" onClick={clear}><ArrowLeft size={17}/> {tr("Back to bounties")}</button>
  <section className={'panel daily-bounty-intro scene-'+selected.background} style={scene(selected)}>
   <div className="eyebrow">{tr("DAILY BOUNTY")} · {tr(selected.tier)} · {selected.day} UTC</div><h2>{selected.name}</h2><p>{tr(selected.description)}</p><WantedPoster b={selected}/><RivalTeam b={selected}/>
   {(selected.cleared||data?.bounties.find(b=>b.id===selected.id)?.cleared)?<p className="muted">{tr("Practice replay: no points, XP, gear or tokens.")}</p>:<DailyReward reward={selected.reward} setName={selected.set_name}/>}
   {data&&selected.day!==data.day&&<p className="muted">{tr("This bounty rotated out. A battle already started can still finish; return to the catalog for new challenges.")}</p>}
  </section>
  <BattlePage key={selected.id} defaultMode="bounty" bountyId={selected.id} authoredDuel={!!(selected as any).duel} refresh={onRefresh}/>
 </div>;
 return <div className="grid daily-screen">
  <section className="panel daily-header"><div className="row spread"><div className="daily-heading"><Target size={31}/><div><h2>{tr("Daily Bounties")}</h2><p>{tr("Three deterministic rival teams rotate every day. Defeat each team once for the day's rewards, or replay cleared fights for practice.")}</p></div></div><button className="secondary" onClick={load}><RefreshCw size={17}/> {tr("Refresh")}</button></div>{data&&<div className="row spread"><DailyReset day={data.day} serverTime={data.server_time} expires={data.expires} onReset={load}/><span className="badge">{data.completed}/{data.bounties.length} {tr("Cleared")}</span></div>}<p className="muted">{tr("Rewards are first-clear only. Already-started fights can finish after the UTC reset.")}</p></section>
  {loading&&<p>{tr("Loading…")}</p>}{error&&<p className="error" role="alert">{error}</p>}
  {data?.bounties.map(b=><section className="panel daily-bounty-card" key={b.id}>
   <header className={'daily-bounty-art scene-'+b.background} style={scene(b)}><div className="daily-offer-icon"><Target size={32}/></div><div><div className="eyebrow">{tr(b.tier)} · {tr("DAILY BOUNTY")}</div><h2>{b.name}</h2><p>{tr(b.description)}</p></div>{b.cleared&&<span className="daily-cleared"><CheckCircle2 size={18}/> {tr("Cleared")}</span>}</header>
   <div className="daily-bounty-body"><WantedPoster b={b}/><RivalTeam b={b}/><DailyReward reward={b.reward} setName={b.set_name}/><button className={b.cleared?'secondary':''} onClick={()=>S(b)}><Swords size={18}/> {tr(b.cleared?"Practice bounty":"Fight bounty")}</button></div>
  </section>)}
 </div>
}
