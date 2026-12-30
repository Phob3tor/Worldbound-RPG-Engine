import React,{useEffect,useState} from 'react';
import {ArrowLeft,ArrowUp,CheckCircle2,LockKeyhole,Package,Shield,Swords,Trophy,Layers} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import {tokenName} from './GameMode';
import {BattlePage} from './Battle';
import './Tower.css';

type Reward={promotion:number;training:number;xp:number;tokens:Record<string,number>;gear_count:number};
type Floor={floor:number;total:number;name:string;description:string;band:number;rank:number;level:number;size:number;difficulty:string;background:string;background_media?:string;milestone:boolean;multiplier:number;set_name?:string;reward:Reward;unlocked:boolean;cleared:boolean};
type Catalog={floors:Floor[];highest_floor:number;total:number};

function RewardLine({floor}:{floor:Floor}){
 const r=floor.reward;
 return <div className="tower-reward">
   <small>{r.promotion} {tr("PP")} · {r.training} {tr("TP")} · {r.xp} XP</small>
   {floor.milestone&&<span className="tower-milestone-reward"><Package size={14}/> {r.gear_count} {tr("gear rewards")} · {tr(floor.set_name??'')}</span>}
   {Object.entries(r.tokens).map(([id,count])=><span className="tower-milestone-reward" key={id}><Trophy size={14}/> {count}× {tokenName(id)}</span>)}
 </div>
}
function scene(floor:Floor):React.CSSProperties|undefined{
 return floor.background_media?{backgroundImage:'linear-gradient(#15101b92,#15101bd9),url(/api/media/'+encodeURIComponent(floor.background_media)+')'}:undefined
}

export function TowerPage({refresh}:{refresh:()=>void}){
 const[data,D]=useState<Catalog|null>(null),[selection,S]=useState<number|null>(null),[loading,L]=useState(true),[error,E]=useState('');
 async function load(){try{const catalog=await api('/tower');D(catalog);E('')}catch(e:any){E(String(e.message??e))}finally{L(false)}}
 useEffect(()=>{load()},[]);
 function clear(){S(null);load()}
 function onRefresh(){refresh();load()}
 const selected=data?.floors.find(f=>f.floor===selection);
 if(selected)return <div className="grid">
  <button className="secondary tower-back" onClick={clear}><ArrowLeft size={17}/> {tr("Back to tower")}</button>
  <section className={'panel tower-intro scene-'+selected.background} style={scene(selected)}>
   <div className="row spread"><span className="eyebrow">{tr("TOWER FLOOR")} {selected.floor}/{selected.total}</span>{selected.milestone&&<span className="badge tower-gold"><Trophy size={14}/> {tr("Milestone")}</span>}</div>
   <h2>{tr(selected.name)}</h2><p>{tr(selected.description)}</p>
   <div className="row tower-meta"><span className="badge">{selected.rank}★ · LV {selected.level}</span><span className="badge">{selected.size} {tr("opponents")}</span><span className="badge">{tr(selected.difficulty)}</span>{selected.multiplier>1&&<span className="badge">+{Math.round(100*(selected.multiplier-1))}% {tr("enemy strength")}</span>}</div>
   {selected.cleared?<p className="tower-muted">{tr("Practice replay: no points, XP, gear or tokens.")}</p>:<><p>{tr("First-clear rewards")}</p><RewardLine floor={selected}/></>}
  </section>
  <BattlePage key={'tower-'+selected.floor} defaultMode="tower" towerFloor={selected.floor} refresh={onRefresh}/>
 </div>;
 return <div className="grid tower-catalog">
  <section className="panel tower-header">
   <div className="row tower-heading"><div className="tower-emblem"><Layers size={31}/></div><div><h2>{tr("Endgame Tower")}</h2><p>{tr("Climb forty increasingly difficult floors. Each first victory opens the next floor, and every fifth floor grants a milestone reward.")}</p></div></div>
   {data&&<div className="tower-progress"><div className="row spread"><strong>{tr("Highest floor cleared")}</strong><span>{data.highest_floor}/{data.total}</span></div><div className="tower-progress-track"><i style={{width:100*data.highest_floor/data.total+'%'}}/></div>
     {data.highest_floor<data.total?<button onClick={()=>S(data.highest_floor+1)}><ArrowUp size={17}/> {tr("Challenge next floor")} · {data.highest_floor+1}</button>:<span className="tower-cleared"><Trophy size={18}/> {tr("Tower completed")}</span>}
   </div>}
   <p className="tower-muted">{tr("Each floor is a separate battle. Previously cleared floors can be played again for practice, but rewards are never repeated.")}</p>
  </section>
  {loading&&<p>{tr("Loading…")}</p>}
  {error&&<div className="panel"><p className="error">{error}</p><button className="secondary" onClick={load}>{tr("Retry")}</button></div>}
  {data&&Array.from({length:Math.ceil(data.total/5)},(_,i)=>data.floors.filter(f=>f.band===i+1)).filter(fs=>fs.length).map(fs=><section className="panel tower-band" key={fs[0].band}>
   <header className={'tower-band-art scene-'+fs[0].background} style={scene(fs[0])}>
    <Shield size={29}/><div><small className="eyebrow">{tr("FLOORS")} {fs[0].floor}–{fs[fs.length-1].floor}</small><h3>{tr(fs[0].name)}</h3><p>{tr(fs[0].description)}</p></div><span className="badge">{fs.filter(f=>f.cleared).length}/{fs.length} {tr("Cleared")}</span>
   </header>
   <div className="tower-floors">
    {fs.map(f=><div key={f.floor} className={'tower-floor '+(f.milestone?'milestone ':'')+(f.cleared?'cleared ':'')+(!f.unlocked?'locked':'')}>
      <div className="row spread tower-floor-title"><strong>{tr("Floor")} {f.floor}</strong>{f.cleared?<CheckCircle2 size={17}/>:!f.unlocked?<LockKeyhole size={15}/>:f.milestone?<Trophy size={17}/>:<ArrowUp size={17}/>}</div>
      {f.milestone&&<span className="tower-milestone-label">{tr("Milestone")}</span>}
      <div className="tower-floor-meta"><span>{f.rank}★ · LV {f.level}</span><span>{f.size} {tr("opponents")}</span>{f.multiplier>1&&<span>+{Math.round((f.multiplier-1)*100)}% {tr("enemy strength")}</span>}</div>
      <RewardLine floor={f}/>
      <button disabled={!f.unlocked} className={f.cleared?'secondary':''} onClick={()=>S(f.floor)}>{f.unlocked?<Swords size={16}/>:<LockKeyhole size={15}/>} {tr(!f.unlocked?"Locked":f.cleared?"Practice floor":"Climb floor")}</button>
    </div>)}
   </div>
  </section>)}
 </div>
}
