import {sceneArt} from './SceneArt';
import React,{useEffect,useState} from 'react';
import {ArrowLeft,CheckCircle2,LockKeyhole,Route,Shield,Swords,Package,HeartPulse,ArrowDown} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import {BattlePage} from './Battle';
import './Raids.css';

type Modifier={id:string;name:string;description:string};
type Stage={id:string;name:string;description:string;background:string;background_media?:string;rank:number;level:number;size:number;difficulty:string;round_limit:number;recovery:number;modifiers:Modifier[];boss_id?:string};
type Raid={id:string;name:string;description:string;background:string;background_media?:string;color:string;set_name:string;reward:number;unlocked:boolean;cleared:boolean;stages:Stage[]};

export function RaidsPage({refresh}:{refresh:()=>void}){
 const [raids,R]=useState<Raid[]>([]),[loading,L]=useState(true),[error,E]=useState(''),[selection,S]=useState('');
 async function load(){try{const data=await api('/raids');R(data.raids);E('')}catch(e:any){E(String(e.message??e))}finally{L(false)}}
 useEffect(()=>{load()},[]);
 function clear(){S('');load()}
 function onRefresh(){refresh();load()}
 const selected=raids.find(r=>r.id===selection);
 if(selected)return <div className="grid">
  <button className="secondary raid-back" onClick={clear}><ArrowLeft size={17}/> {tr("Back to raids")}</button>
  <div className={'panel raid-intro scene-'+selected.background} style={{'--raid-color':selected.color,...sceneArt(selected.background_media)} as React.CSSProperties}>
   <small className="eyebrow">{tr("RAID EXPEDITION")} · {selected.stages.length} {tr("stages")}</small>
   <h2>{tr(selected.name)}</h2><p>{tr(selected.description)}</p>
   <div className="row raid-badges"><span className="badge">{selected.reward} {tr("PP")}</span><span className="badge">{tr("Exclusive set")}: {tr(selected.set_name)}</span></div>
   <p>{tr("Survivors carry health into the next stage; defeated members remain out. Stage recovery is listed below. Rewards are granted only after clearing the whole route.")}</p>
  </div>
  <BattlePage key={selection} defaultMode="raid" raidId={selection} refresh={onRefresh}/>
 </div>;
 return <div className="grid raid-catalog">
  <section className="panel raid-header"><div className="row"><Route size={28}/><div><h2>{tr("Raid expeditions")}</h2><p>{tr("Four multi-stage routes culminate in phased bosses. A seeded modifier changes each encounter, and your team must endure the whole expedition.")}</p></div></div>
   <div className="raid-rules"><span><HeartPulse size={17}/>{tr("Health carries between stages")}</span><span><Shield size={17}/>{tr("AP, cooldowns and statuses reset")}</span><span><Package size={17}/>{tr("Three gear rewards on final victory")}</span></div>
   <p>{tr("Defeated members cannot return between stages. Finish a route to unlock the next raid.")}</p>
  </section>
  {loading&&<p>{tr("Loading…")}</p>}
  {error&&<div className="panel"><p className="error">{error}</p><button className="secondary" onClick={load}>{tr("Retry")}</button></div>}
  {raids.map((r,index)=><section className="panel raid-card" key={r.id} style={{'--raid-color':r.color} as React.CSSProperties}>
   <header className={'raid-card-art scene-'+r.background} style={sceneArt(r.background_media)}><div className="raid-card-icon"><Route strokeWidth={1.5} size={38}/></div><div><div className="eyebrow">{tr("EXPEDITION")} {String(index+1).padStart(2,'0')}</div><h2>{tr(r.name)}</h2><p>{tr(r.description)}</p></div>{r.cleared?<span className="raid-cleared"><CheckCircle2 size={17}/> {tr("Cleared")}</span>:!r.unlocked?<LockKeyhole size={21}/>:null}</header>
   <div className="raid-path" aria-label={tr("Raid stages")}>
    {r.stages.map((s,i)=><div className="raid-stage-card" style={sceneArt(s.background_media)} key={s.id}>
     {i>0&&<div className="raid-link" aria-hidden="true"><ArrowDown size={17}/></div>}
     <div className="raid-stage-number">{tr("STAGE")} {i+1}/{r.stages.length}{s.boss_id&&<span className="badge">{tr("Final boss")}</span>}</div>
     <h3>{tr(s.name)}</h3><p>{tr(s.description)}</p>
     <div className="row raid-stage-meta"><span>{s.rank}★ · LV {s.level}</span><span>{s.size} {tr("opponents")}</span><span>{tr(s.difficulty)}</span></div>
     {i>0&&<div className="raid-recovery"><HeartPulse size={15}/> +{Math.round(s.recovery*100)}% {tr("HP recovery")}</div>}
     <div className="raid-modifiers"><small>{tr("One seeded modifier")}</small>{s.modifiers.map(m=><div key={m.id} title={tr(m.description)}><strong>{tr(m.name)}</strong><small>{tr(m.description)}</small></div>)}</div>
    </div>)}
   </div>
   <div className="raid-footer"><div className="raid-reward"><Package size={20}/><div><strong>{tr("Exclusive set")}: {tr(r.set_name)}</strong><small>{r.reward} {tr("PP")} · {tr("Three gear rewards, including exclusive set equipment")}</small></div></div>
    <button disabled={!r.unlocked} onClick={()=>S(r.id)}>{r.unlocked?<Swords size={17}/>:<LockKeyhole size={17}/>} {tr(r.unlocked?"Enter raid":"Locked")}</button></div>
  </section>)}
 </div>
}
