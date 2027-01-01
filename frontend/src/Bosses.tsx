import {sceneArt} from './SceneArt';
import React,{useEffect,useState} from 'react';
import {ArrowLeft,CheckCircle2,LockKeyhole,Shield,Swords,Package} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import {BattlePage} from './Battle';
import './Bosses.css';

type Phase={name:string;threshold:number;description:string;telegraph:string};
type Tier={id:string;label:string;rank:number;level:number;size:number;reward:number;unlocked:boolean;cleared:boolean};
type Boss={id:string;name:string;description:string;background:string;background_media?:string;color:string;set_name:string;phases:Phase[];tiers:Tier[]};
export function BossesPage({refresh}:{refresh:()=>void}){
 const [bosses,B]=useState<Boss[]>([]),[loading,L]=useState(true),[error,E]=useState(''),[selection,S]=useState<{id:string;tier:string}|null>(null);
 async function load(){try{const data=await api('/bosses');B(data.bosses);E('')}catch(e:any){E(String(e.message??e))}finally{L(false)}}
 useEffect(()=>{load()},[]);
 function clear(){S(null);load()}
 function onRefresh(){refresh();load()}
 const boss=bosses.find(b=>b.id===selection?.id),tier=boss?.tiers.find(t=>t.id===selection?.tier);
 if(selection&&boss&&tier)return <div className="grid">
  <button className="secondary boss-back" onClick={clear}><ArrowLeft size={17}/> {tr("Back to boss encounters")}</button>
  <div className={'panel boss-intro scene-'+boss.background} style={{'--boss-color':boss.color,...sceneArt(boss.background_media)} as React.CSSProperties}>
   <small className="eyebrow">{tr("BOSS ENCOUNTER")} · {tr(tier.label)}</small>
   <h2>{tr(boss.name)}</h2>
   <p>{tr(boss.description)}</p>
   <div className="row boss-meta"><span className="badge">{tier.rank}★ · LV {tier.level}</span><span className="badge">{tier.size} {tr("opponents")}</span><span className="badge">{tr("Exclusive set")}: {tr(boss.set_name)}</span></div>
  </div>
  <BattlePage key={selection.id+':'+selection.tier} defaultMode="boss" bossId={selection.id} bossTier={selection.tier} authoredDuel={!!(tier as any).duel} refresh={onRefresh}/>
 </div>;
 return <div className="grid boss-catalog">
  <section className="panel boss-catalog-header"><div className="row"><Shield size={26}/><div><h2>{tr("Boss encounters")}</h2><p>{tr("Confront four guardians in three difficulty tiers. Break their phases, read the telegraphs and collect exclusive equipment.")}</p></div></div><p className="boss-hint">{tr("Win Street to unlock the next encounter. Win each tier to unlock its higher difficulty.")}</p></section>
  {loading&&<p>{tr("Loading…")}</p>}
  {error&&<div className="panel"><p className="error">{error}</p><button className="secondary" onClick={load}>{tr("Retry")}</button></div>}
  {bosses.map((b,index)=><section className="panel boss-card" key={b.id} style={{'--boss-color':b.color} as React.CSSProperties}>
   <header className={'boss-card-art scene-'+b.background} style={sceneArt(b.background_media)}><div className="boss-card-icon"><Shield size={38} strokeWidth={1.3}/></div><div><div className="eyebrow">{tr("ENCOUNTER")} {String(index+1).padStart(2,'0')}</div><h2>{tr(b.name)}</h2><p>{tr(b.description)}</p></div></header>
   <div className="boss-phases" aria-label={tr("Boss phases")}>
    {b.phases.map((p,i)=><div className="boss-phase-card" key={p.name}><small>{tr("PHASE")} {i+1} · {Math.round(p.threshold*100)}% HP</small><strong>{tr(p.name)}</strong><p>{tr(p.description)}</p><span className="boss-telegraph">{tr(p.telegraph)}</span></div>)}
   </div>
   <div className="boss-reward"><Package size={20}/><div><strong>{tr("Exclusive set")}: {tr(b.set_name)}</strong><small>{tr("Win to receive equipment. Higher tiers award rarer loot.")}</small></div></div>
   <div className="boss-tiers">
    {b.tiers.map(tier=><div key={tier.id} className={'boss-tier '+(!tier.unlocked?'locked':'')}><div className="row spread"><strong>{tr(tier.label)}</strong>{tier.cleared?<span className="boss-clear"><CheckCircle2 size={15}/> {tr("Cleared")}</span>:!tier.unlocked?<LockKeyhole size={15}/>:null}</div><small>{tr("Recommended")}: {tier.rank}★ · LV {tier.level}</small><small>{tier.size} {tr("opponents")} · {tier.reward} {tr("PP")} {tr("base reward")}</small><button disabled={!tier.unlocked} onClick={()=>S({id:b.id,tier:tier.id})}>{tier.unlocked?<Swords size={16}/>:<LockKeyhole size={16}/>} {tier.unlocked?tr("Enter encounter"):tr("Locked")}</button></div>)}
   </div>
  </section>)}
 </div>
}
