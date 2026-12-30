import React,{useCallback,useEffect,useRef,useState} from 'react';
import {Repeat2,Square,Clock,Package,CheckCircle2,AlertTriangle,Ticket} from 'lucide-react';
import {api} from './api';
import {AssetIcon} from './AssetIcon';
import {t as tr} from './i18n';
import {rankTokens,tokenName} from './GameMode';
import {colors} from './Roster';
import './Farming.css';

type Summary={
 wins:number,losses:number,draws:number,rounds:number,promotion:number,training:number,xp:number,
 loot_count:number,loot_by_rarity:Record<string,number>,tokens:Record<string,number>,materials?:Record<string,number>
};
type Result={
 battle_id:string,winner:'A'|'B'|'draw',rounds:number,promotion:number,training:number,xp:number,
 loot:{id:string,name:string,rarity:number,slot:string}[],tokens:Record<string,number>,materials?:Record<string,number>,completed_at:number
};
type Farm={
 id:string,mission:string,mission_name:string,members:string[],member_names:string[],
 status:'queued'|'running'|'complete'|'stopped'|'cancelled'|'failed',count:number,completed:number,
 rewards:Summary,history:Result[],stop_reason?:string,error?:string,created:number,
 stop_on_loss:boolean,stop_on_loot:number,stop_on_token:number,difficulty:string,marks_reserved?:number,marks_used?:number,marks_refunded?:number,marks_cost_per_run?:number
};
export type FarmMarks={unlimited:boolean,balance:number|null,claimable:boolean,daily:number,cost_per_run?:number,day:string,resets_at:string,chances:number[]};
type FarmData={active:Farm|null,history:Farm[],cleared:boolean,max_runs:number,progression:boolean,marks:FarmMarks};
type Props={mission?:string,members?:string[],formation?:Record<string,string>,difficulty?:string,maxRounds?:number,refresh:()=>void};

const reasons:Record<string,string>={
 count:'Requested battles completed',loss:'Stopped after loss or draw',loot:'Desired gear rarity dropped',
 token:'Desired token tier dropped',cancelled:'Cancelled by player',restored:'Stopped on backup restoration',
 error:'Auto-farm failed',marks:'Stopped when reserved marks ran out'
};

const rarityNames=['Common','Uncommon','Rare','Epic','Legendary','Mythic'];
function rarityLabel(n:number){return n+'★ '+tr(rarityNames[n-1]??'');}
function tokens(d:Record<string,number>){
 return Object.entries(d).filter(([,n])=>n>0).map(([k,n])=><span className="badge" key={k}>+{n} {tokenName(k)}</span>)
}
function materials(d?:Record<string,number>){
 return Object.entries(d??{}).filter(([,n])=>n>0).map(([k,n])=><span className="badge" key={k}><AssetIcon assetKey={'material:'+k} fallback="◆" size={20}/>+{n} {tr(k)}</span>)
}
function FarmSummary({farm,active=false,cancel,busy}:{farm:Farm,active?:boolean,cancel?:()=>void,busy?:boolean}){
 const r=farm.rewards,progress=Math.min(100,100*farm.completed/farm.count);
 return <article className={'farm-record '+(active?'farm-active':'')} data-farm-id={farm.id}>
  <header className="row spread"><div><small className="eyebrow">{tr(active?'ACTIVE AUTO-FARM':'AUTO-FARM REPORT')}</small><h3>{tr(farm.mission_name)}</h3></div><span className={'badge farm-status '+farm.status}>{tr(farm.status)}</span></header>
  <div className="farm-participants">{farm.member_names.join(' · ')}</div>
  <div className="row spread"><b>{farm.completed} / {farm.count} {tr('battles')}</b><span>{Math.floor(progress)}%</span></div>
  <div className="farm-progress" role="progressbar" aria-label={tr('Auto-farm progress')} aria-valuemin={0} aria-valuemax={farm.count} aria-valuenow={farm.completed}><i style={{width:progress+'%'}}/></div>
  <div className="farm-reward-grid">
   {[[r.wins,'Wins'],[r.losses,'Losses'],[r.draws,'Draws'],[r.promotion,'PP'],[r.training,'TP'],[r.xp,'XP per recruit'],[r.loot_count,'Equipment found']].map(([n,k])=><div key={String(k)}><small>{tr(String(k))}</small><b>{n}</b></div>)}
  </div>
  {(farm.marks_reserved||farm.marks_used||farm.marks_refunded)?<div className="row farm-mark-summary"><AssetIcon assetKey="currency:farm_marks" fallback={<Ticket size={17}/>} size={22}/><span>{tr('Marks spent')}: {farm.marks_used??0}</span><span>{tr('Reserved marks')}: {farm.marks_reserved??0}</span><span>{tr('Marks refunded')}: {farm.marks_refunded??0}</span></div>:null}
  {!!r.loot_count&&<div className="row farm-loot-summary" aria-label={tr('Loot by rarity')}>
    <Package size={17}/>{Object.entries(r.loot_by_rarity).filter(([,n])=>n>0).map(([rank,n])=><span className="badge" key={rank} style={{color:colors[Number(rank)]}}>{rarityLabel(Number(rank))}: {n}</span>)}
  </div>}
  {Object.values(r.tokens).some(n=>n>0)&&<div className="row farm-token-summary" aria-label={tr('Recruitment token rewards')}>{tokens(r.tokens)}</div>}
  {!!Object.keys(r.materials??{}).length&&<div className="row farm-token-summary" aria-label={tr("Materials")}>{materials(r.materials)}</div>}
  {farm.stop_reason&&<p className={farm.status==='failed'?'error':'muted'}>{farm.status==='failed'?<AlertTriangle size={16}/> :farm.status==='complete'?<CheckCircle2 size={16}/> :<Clock size={16}/>} {tr(reasons[farm.stop_reason]??farm.stop_reason)}{farm.error&&' · '+tr(farm.error)}</p>}
  {active&&<button type="button" className="danger" onClick={cancel} disabled={busy}><Square size={14}/> {tr('Cancel auto-farm')}</button>}
  {!!farm.history.length&&<details className="farm-details"><summary>{tr('Individual battle results')} ({farm.history.length})</summary>
   <div className="farm-results">
    {farm.history.map((run,i)=><div className="farm-result" key={run.battle_id}>
     <span className="badge">#{i+1} {tr(run.winner==='A'?'Victory':run.winner==='B'?'Defeat':'Draw')}</span>
     <small>{run.rounds} {tr('rounds')} · +{run.promotion} {tr("PP")} · +{run.training} {tr("TP")} · +{run.xp} XP</small>
     {run.loot.map(item=><span key={item.id} className="farm-loot-item" style={{color:colors[item.rarity]}}>{'★'.repeat(item.rarity)} {item.name}</span>)}
     {tokens(run.tokens)}
     {materials(run.materials)}
    </div>)}
   </div>
   <small>{tr('Complete reports remain in Battle history.')}</small>
  </details>}
 </article>
}

export function FarmingPanel({mission,members=[],formation={},difficulty='normal',maxRounds=45,refresh}:Props){
 const [data,D]=useState<FarmData|null>(null),[busy,B]=useState(false),[err,E]=useState('');
 const [count,C]=useState(10),[stopLoss,L]=useState(true),[stopLoot,SL]=useState(0),[stopToken,ST]=useState(0);
 const sequence=useRef(0),refreshRef=useRef(refresh),seen=useRef<string|null>(null);
 refreshRef.current=refresh;
 const load=useCallback(async()=>{
  const n=++sequence.current;
  try{
   const next:FarmData=await api('/farming'+(mission?'?mission='+encodeURIComponent(mission):''));
   if(n!==sequence.current)return;
   D(next);
   const latest=next.active??next.history[0];
   const signature=latest?latest.id+':'+latest.completed+':'+latest.status:'';
   if(seen.current!==null&&signature!==seen.current)refreshRef.current();
   seen.current=signature;
  }catch(e:any){if(n===sequence.current)E(String(e.message))}
 },[mission]);
 useEffect(()=>{
  let alive=true,timer:number|undefined;
  D(null);E('');
  async function poll(){await load();if(alive)timer=window.setTimeout(poll,1200)}
  poll();
  return()=>{alive=false;sequence.current++;if(timer!==undefined)window.clearTimeout(timer)};
 },[load]);
 async function start(){
  if(!data?.cleared||data.active||!members.length||!mission||busy)return;
  B(true);E('');
  try{
   const payload={mission,members,formation:Object.fromEntries(Object.entries(formation).filter(([id])=>members.includes(id))),
    difficulty,max_rounds:maxRounds??45,count,stop_on_loss:stopLoss,stop_on_loot:stopLoot,stop_on_token:data.progression?stopToken:0};
   const row:Farm=await api('/farming','POST',payload);
   D(d=>d?{...d,active:row}:d);await load();
  }catch(e:any){E(String(e.message))}finally{B(false)}
 }
 async function cancel(id:string){
  if(busy||!confirm(tr('Cancel this auto-farm after the current battle? Completed rewards are retained.')))return;
  B(true);E('');
  try{await api('/farming/'+id+'/cancel','POST');await load()}catch(e:any){E(String(e.message))}finally{B(false)}
 }
 const markCost=data?.marks.cost_per_run??1;
 const max= data?.marks.unlimited ? data.max_runs : Math.min(data?.max_runs??100,Math.floor((data?.marks.balance??0)/markCost));
 const valid=Number.isInteger(count)&&count>=1&&count<=max;
 async function claimMarks(){if(busy)return;B(true);E('');try{await api('/farming/marks/claim','POST');await load();refresh()}catch(e:any){E(String(e.message))}finally{B(false)}}
 const initialCountSet=useRef(false);
 useEffect(()=>{if(data&&!initialCountSet.current){initialCountSet.current=true;if(data.progression)C(Math.max(1,Math.min(5,Math.floor((data.marks.balance??0)/(data.marks.cost_per_run??1)))))}},[data]);
 return <section className="panel farming-panel">
  <div className="row spread"><h2><Repeat2 size={22}/> {tr('Campaign auto-farming')}</h2>{data?.active&&<span className="badge">{tr('Running in background')}</span>}</div>
  <p>{tr('Repeat a cleared campaign mission with your team. The server plays each real battle and awards its normal rewards even if you leave this page or close the browser.')}</p>
  {!data&&<p className="muted">{tr('Loading…')}</p>}
  {err&&<p className="error" role="alert">{tr(err)}</p>}
  {data&&<FarmMarkBalance marks={data.marks} claim={claimMarks} busy={busy}/>}
  {data?.active&&<FarmSummary farm={data.active} active cancel={()=>cancel(data.active!.id)} busy={busy}/>}
  {data&&!mission&&<p className="muted">{tr('Open a cleared mission, choose your team and start auto-farming there.')}</p>}
  {data&&mission&&!data.cleared&&<p className="muted">{tr('Clear this campaign mission once before auto-farming')}</p>}
  {data&&mission&&data.cleared&&<>
   <div className="farm-controls">
    <label>{tr('Repeat battles')}<input type="number" aria-label={tr('Repeat battles')} min={1} max={Math.max(1,max)} value={count} disabled={busy||!!data.active} onChange={e=>C(Number(e.target.value))}/></label>
    <label>{tr('Stop on gear rarity')}<select aria-label={tr('Stop on gear rarity')} value={stopLoot} disabled={busy||!!data.active} onChange={e=>SL(Number(e.target.value))}><option value={0}>{tr('Never')}</option>{rarityNames.map((_,i)=><option value={i+1} key={i}>{rarityLabel(i+1)}+</option>)}</select></label>
    {data.progression&&<label>{tr('Stop on token tier')}<select aria-label={tr('Stop on token tier')} value={stopToken} disabled={busy||!!data.active} onChange={e=>ST(Number(e.target.value))}><option value={0}>{tr('Never')}</option>{rankTokens.map(([id,n],i)=><option value={i+1} key={id}>{tr(n)}+</option>)}</select></label>}
    <label className="farm-stop-loss"><input type="checkbox" checked={stopLoss} disabled={busy||!!data.active} onChange={e=>L(e.target.checked)}/>{tr('Stop on loss or draw')}</label>
   </div>
   <div className="row"><button type="button" disabled={busy||!!data.active||!members.length||!valid} onClick={start}><Repeat2 size={17}/> {tr('Start auto-farm')}</button><span className="muted">{members.length}/5 {tr('recruits selected')} · {tr('Maximum')} {max} {tr('battles')}</span></div>
   {data.progression&&<p className="farm-mark-cost">{tr('Marks required')}: {(count||0)*markCost} · {tr('Available marks')}: {data.marks.balance}{!valid&&<span className="error"> · {tr('Not enough auto-farm marks')}</span>}</p>}
   <small className="farm-note">{tr('One auto-farm per profile. Its recruits cannot enter other battles or expeditions until the farm finishes or is cancelled. Each battle starts with their current stats and full health.')}</small>
  </>}
  {!!data?.history.length&&<div className="farm-history"><h3>{tr('Auto-farm history')}</h3>
   {data.history.map(farm=><details key={farm.id} className="farm-history-item" data-farm-result-id={farm.id}>
    <summary><b>{tr(farm.mission_name)}</b><span>{farm.completed}/{farm.count} · {tr(farm.status)}</span><span>{farm.rewards.loot_count} {tr('items')} · +{farm.rewards.training} {tr("TP")}</span></summary>
    <FarmSummary farm={farm}/>
   </details>)}
  </div>}
 </section>
}

export function FarmMarkBalance({marks,claim,busy}:{marks:FarmMarks,claim?:()=>void,busy?:boolean}){
 if(marks.unlimited)return <p className="muted"><AssetIcon assetKey="currency:farm_marks" fallback={<Ticket size={17}/>} size={22}/> {tr('Sandbox: auto-farming is unlimited.')}</p>;
 return <div className="farm-mark-balance" data-testid="farm-marks-balance">
  <div className="row spread"><h3><AssetIcon assetKey="currency:farm_marks" fallback={<Ticket size={25}/>} size={28}/> {tr('Auto-farm marks')}</h3><strong>{marks.balance?.toLocaleString()} {tr('Available marks')}</strong></div>
  <p>{marks.daily===5?tr('Five free marks each UTC day. Unused marks are retained. Contracts, achievements and normal victories can earn more.'):<> {marks.daily} {tr('free marks each UTC day. Unused marks are retained. Contracts, achievements and normal victories can earn more.')}</>}</p>
  <p>{(marks.cost_per_run??1)===1?tr('One mark per auto-farmed battle. Requested marks are reserved; unused marks are returned if a farm stops or is cancelled.'):<> {marks.cost_per_run} {tr('marks per auto-farmed battle. Requested marks are reserved; unused marks are returned if a farm stops or is cancelled.')}</>}</p>
  <small>{tr('Normal victory drop chance')}: {marks.chances[0]/100}–{marks.chances[marks.chances.length-1]/100}% · {tr('Next UTC reset')}: {marks.resets_at.slice(0,16).replace('T',' ')} UTC</small>
  {claim&&<button className="secondary" disabled={busy||!marks.claimable} onClick={claim}>{marks.claimable?(marks.daily===5?tr('Collect 5 daily marks'):tr('Collect daily marks')+' ('+marks.daily+')'):tr('Daily marks collected')}</button>}
 </div>
}
