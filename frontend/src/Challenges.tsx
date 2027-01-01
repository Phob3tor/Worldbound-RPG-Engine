import React,{useEffect,useState} from 'react';
import {ArrowLeft,CheckCircle2,Crown,RefreshCw,Shield,Swords,CalendarDays} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import {AssetIcon} from './AssetIcon';
import {DailyReset,DailyReward} from './Market';
import {BattlePage} from './Battle';
import './DailyMarket.css';

type Challenge={id:string;mode:'daily_boss'|'weekly_challenge';period:string;slot:string;name:string;description:string;rank:number;level:number;size:number;difficulty:string;archetypes:string[];background:string;background_media?:string;cleared:boolean;set_name:string;reward:{promotion:number;training:number;xp:number;gear_count:number;tokens:Record<string,number>};restriction:{max_rank?:number;faction_id?:string;faction_name?:string;min_faction?:number;only_faction?:string|boolean;min_distinct_factions?:number;excluded_classes?:string[];required_classes?:string[];excluded_gear_categories?:string[]};resistances:Record<string,number>};
type Group={mode:Challenge['mode'];period:string;expires:number;challenges:Challenge[];completed:number};
type Catalog={server_time:number;groups:Group[]};
function details(c:Challenge){
 return <><div className="row daily-item-meta"><span className="badge">{c.rank}★ · LV {c.level}</span><span>{c.size} {tr("opponents")}</span><span>{tr(c.difficulty)}</span></div>
 <div className="daily-rival-team">{c.archetypes.map((cl,i)=><span className="badge" key={cl+'-'+i}><AssetIcon assetKey={'class:'+cl} size={24} fallback={<Shield size={15}/>}/>{tr(cl)}</span>)}</div>
 {Object.keys(c.resistances).length>0&&<div className="row daily-item-meta"><b>{tr("Boss resistances")}</b>{Object.entries(c.resistances).map(([k,v])=><span className="badge" key={k}>{tr(k)} {v>0?'+':''}{Math.round(v*100)}%</span>)}</div>}
 {c.restriction.max_rank&&<p><b>{tr("Team requirement")}:</b> {tr('Maximum rank')}: {c.restriction.max_rank}★</p>}
 {c.restriction.min_faction&&<p><b>{tr("Team requirement")}:</b> {tr('Minimum members of featured faction')}: {c.restriction.min_faction}: <AssetIcon assetKey={'faction:'+c.restriction.faction_id} size={24} fallback={<Shield size={15}/>}/> {tr(c.restriction.faction_name||'')}</p>}
 {c.restriction.only_faction&&<p><b>{tr('Only featured faction')}:</b> {tr(c.restriction.faction_name||String(c.restriction.only_faction))}</p>}
 {c.restriction.min_distinct_factions&&<p><b>{tr('Minimum distinct factions')}:</b> {c.restriction.min_distinct_factions}</p>}
 {c.restriction.required_classes?.length&&<p><b>{tr('Required classes')}:</b> {c.restriction.required_classes.map(tr).join(', ')}</p>}
 {c.restriction.excluded_classes?.length&&<p><b>{tr('Excluded classes')}:</b> {c.restriction.excluded_classes.map(tr).join(', ')}</p>}
 {c.restriction.excluded_gear_categories?.length&&<p><b>{tr('Excluded equipment categories')}:</b> {c.restriction.excluded_gear_categories.map(tr).join(', ')}</p>}</>
}
function scene(c:Challenge):React.CSSProperties|undefined{
 return c.background_media?{backgroundImage:'linear-gradient(#17101d88,#17101dd9),url(/api/media/'+encodeURIComponent(c.background_media)+')'}:undefined
}
export function ChallengesPage({refresh}:{refresh:()=>void}){
 const[data,D]=useState<Catalog|null>(null),[selected,S]=useState<Challenge|null>(null),[loading,L]=useState(true),[error,E]=useState('');
 async function load(){try{D(await api('/challenges'));E('')}catch(e:any){E(String(e.message??e))}finally{L(false)}}
 useEffect(()=>{load()},[]);
 function clear(){S(null);load()}
 function onRefresh(){refresh();load()}
 if(selected){
  const current=data?.groups.find(g=>g.mode===selected.mode),active=current?.challenges.find(x=>x.id===selected.id);
  return <div className="grid">
   <button className="secondary daily-back" onClick={clear}><ArrowLeft size={17}/> {tr("Back to challenges")}</button>
   <section className={'panel daily-bounty-intro scene-'+selected.background} style={scene(selected)}>
    <div className="eyebrow">{tr(selected.mode==='daily_boss'?"Daily Boss":"Weekly Challenges")} · {selected.period} UTC</div><h2>{tr(selected.name)}</h2><p>{tr(selected.description)}</p>{details(selected)}
    {selected.cleared||active?.cleared?<p className="muted">{tr("Practice replay: no points, XP, gear or tokens.")}</p>:<DailyReward reward={selected.reward} setName={selected.set_name}/>}
    {current&&current.period!==selected.period&&<p className="muted">{tr("This challenge has rotated; refresh challenges")}</p>}
   </section>
   <BattlePage key={selected.id} defaultMode={selected.mode} challengeId={selected.id} authoredDuel={!!(selected as any).duel} refresh={onRefresh}/>
  </div>
 }
 return <div className="grid daily-screen">
  <section className="panel daily-header"><div className="row spread"><div className="daily-heading"><CalendarDays size={31}/><div><h2>{tr("Rotating Challenges")}</h2><p>{tr("Defeat the changing daily boss and complete restricted weekly trials.")}</p></div></div><button className="secondary" onClick={load}><RefreshCw size={17}/> {tr("Refresh")}</button></div><p className="muted">{tr("Rewards are first-clear only. Already-started fights can finish after the UTC reset.")}</p></section>
  {loading&&<p>{tr("Loading…")}</p>}{error&&<p className="error" role="alert">{error}</p>}
  {data?.groups.map(g=><React.Fragment key={g.mode}><section className="panel daily-header"><div className="row spread"><h2>{tr(g.mode==="daily_boss"?"Daily Boss":"Weekly Challenges")}</h2><DailyReset day={g.period} serverTime={data.server_time} expires={g.expires} onReset={load}/><span className="badge">{g.completed}/{g.challenges.length} {tr("Cleared")}</span></div></section>
   {g.challenges.map(c=><section className="panel daily-bounty-card" key={c.id}>
    <header className={'daily-bounty-art scene-'+c.background} style={scene(c)}><div className="daily-offer-icon"><Crown size={32}/></div><div><h2>{tr(c.name)}</h2><p>{tr(c.description)}</p></div>{c.cleared&&<span className="daily-cleared"><CheckCircle2 size={18}/> {tr("Cleared")}</span>}</header>
    <div className="daily-bounty-body">{details(c)}<DailyReward reward={c.reward} setName={c.set_name}/><button className={c.cleared?'secondary':''} onClick={()=>S(c)}><Swords size={18}/> {tr(c.cleared?"Practice challenge":"Fight challenge")}</button></div>
   </section>)}</React.Fragment>)}
 </div>
}
