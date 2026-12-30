import {AssetIcon,useAssetMap} from './AssetIcon';
import {sceneArt} from './SceneArt';
import {useEffect,useState} from 'react';
import {Clock,MapPin,Check,Package} from 'lucide-react';
import {MemberPicker} from './MemberPicker';
import {api} from './api';
import {t as tr} from './i18n';
import {tokenName} from './GameMode';

function Duration({seconds}:{seconds:number}) {
 const s=Math.max(0,Math.ceil(seconds));
 return <>{Math.floor(s/3600)>0?Math.floor(s/3600)+'h ':''}{Math.floor(s%3600/60)}m {s%60}s</>;
}
function Rewards({reward}:{reward:any}) {
 return <div className="row"><span className="badge"><AssetIcon assetKey='currency:promotion' size={20}/>+{reward.promotion} {tr("PP")}</span><span className="badge"><AssetIcon assetKey='currency:training' size={20}/>+{reward.training} {tr("TP")}</span>{Object.entries(reward.materials??{}).filter(([,n])=>Number(n)>0).map(([k,n])=><span className="badge" key={k}><AssetIcon assetKey={'material:'+k} size={20}/>+{String(n)} {tr(k)}</span>)}{Object.entries(reward.tokens??{}).filter(([,n])=>Number(n)>0).map(([k,n])=><span className="badge gold" key={k}><AssetIcon assetKey={'token:'+k} size={20}/>+{String(n)} {tokenName(k)} {tr('token')}</span>)}</div>;
}
export function ExpeditionsPage({refresh}:{refresh:()=>void}) {
 const assets=useAssetMap();
 const [data,D]=useState<any>(null),[selected,S]=useState(''),[members,M]=useState<string[]>([]),[error,E]=useState(''),[busy,B]=useState(false),[elapsed,T]=useState(0),[names,N]=useState<Record<string,string>>({});
 const load=()=>api('/expeditions').then(d=>{D(d);T(0)}).catch(e=>E(e.message));
 useEffect(()=>{load();const poll=setInterval(load,10000),tick=setInterval(()=>T(x=>x+1),1000);return()=>{clearInterval(poll);clearInterval(tick)}},[]);
 const ids=(data?.active??[]).flatMap((e:any)=>e.members).join(',');
 useEffect(()=>{let mounted=true;Promise.all(ids.split(',').filter(Boolean).map((id:string)=>api('/characters/'+id).then(x=>[id,x.name]).catch(()=>[id,tr('Recruit')]))).then(rows=>{if(mounted)N(Object.fromEntries(rows))});return()=>{mounted=false}},[ids]);
 const route=data?.routes.find((r:any)=>r.id===selected);
 async function run(path:string,payload?:any){B(true);E('');try{await api('/expeditions'+path,'POST',payload);M([]);await load();refresh()}catch(e:any){E(e.message)}finally{B(false)}}
 if(!data)return <div className="panel">{error||tr('Loading…')}</div>;
 return <div className="grid"><section className="panel"><div className="eyebrow">{tr('IDLE ASSIGNMENTS')}</div><h2>{tr('Expeditions')}</h2><p>{tr('Send idle recruits on timed assignments. They cannot fight until the expedition is claimed or cancelled. Timers continue while you are offline.')}</p><span className="badge">{data.active.length}/{data.slots} {tr('Active expeditions')}</span></section>
 {data.active.map((e:any)=>{const remaining=Math.max(0,e.remaining-elapsed);return <section className="panel" key={e.id}><div className="row spread"><h2><Clock size={20}/> {tr(e.name)}</h2><span className="badge">{remaining===0?tr('Ready to claim'):<Duration seconds={remaining}/>}</span></div><p>{e.members.map((id:string,i:number)=>names[id]??e.member_names?.[i]??tr('Recruit')).join(' · ')}</p><div className="meter"><i style={{width:Math.max(0,Math.min(100,100*(1-remaining/(e.ends-e.started))))+'%'}}/></div><Rewards reward={e.reward}/><div className="row"><button disabled={busy||remaining>0} onClick={()=>run('/'+e.id+'/claim')}><Check size={18}/> {tr('Claim rewards')}</button><button className="danger" disabled={busy} onClick={()=>confirm(tr('Cancel this expedition without rewards?'))&&run('/'+e.id+'/cancel')}>{tr('Cancel')}</button></div></section>})}
 <section className="panel"><h2>{tr('Available assignments')}</h2><div className="grid two">{data.routes.map((r:any)=><section key={r.id} className={"panel expedition-card "+(r.background?"scene-"+r.background:"")} style={sceneArt(r.background_media??assets["expedition:"+r.id])}><div className="row spread"><h3><MapPin size={16}/> {tr(r.name)}</h3><span className="badge"><Duration seconds={r.seconds}/></span></div><p>{tr(r.description)}</p><p>{r.size} {tr('recruits')} · {r.rank}★+ · LV {r.level}+</p><Rewards reward={r.reward}/><button className={selected===r.id?'':'secondary'} disabled={data.active.length>=data.slots} onClick={()=>{S(r.id);M([])}}>{tr('Select assignment')}</button></section>)}</div></section>
 {route&&<section className={"panel "+(route.background?"scene-"+route.background:"")} style={sceneArt(route.background_media??assets["expedition:"+route.id])}><h2>{tr(route.name)}</h2><p>{tr('Choose eligible idle recruits')} · {route.rank}★+ · LV {route.level}+ ({members.length}/{route.size})</p><MemberPicker selected={members} onChange={m=>{if(m.length<=route.size)M(m)}} exclude={data.busy}/><button disabled={busy||members.length!==route.size||data.active.length>=data.slots} onClick={()=>run('',{route:route.id,members})}>{tr('Start expedition')}</button></section>}
 {error&&<p className="error">{error}</p>}
 <section className="panel"><h2><Package size={20}/> {tr('Expedition history')}</h2>{data.history.length===0?<p className="muted">{tr('No completed expeditions yet.')}</p>:data.history.map((e:any)=><div className="row spread history-row" key={e.id}><b>{tr(e.name)}</b><span>{new Date((e.closed??e.ends)*1000).toLocaleString()}</span><span className="badge">{tr(e.status)}</span>{e.status==='claimed'&&<Rewards reward={e.reward}/>}</div>)}</section></div>
}
