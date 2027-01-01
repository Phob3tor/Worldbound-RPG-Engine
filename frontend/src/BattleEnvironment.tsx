import {useEffect,useState} from 'react';
import {AlertTriangle,ShieldCheck} from 'lucide-react';
import {api} from './api';
import {getModuleContent} from './moduleConfig';
import {t as tr} from './i18n';
import {AssetIcon} from './AssetIcon';
import './BattleEnvironment.css';

type Environment = {
 id:string;scene:string;label?:string;name:string;description:string;countermeasures:string;
 status?:string;duration?:number;interval?:number;resistance_type?:string;resource_penalty?:number;
 damage_modifiers?:Record<string,number>;environment_version?:number;
 team?:{character:string;name:string;protection:number}[];
};

function Protection({value}:{value:number}){
 return <span className={'badge '+(value>=.6?'env-protected':value>=.3?'env-partial':'env-exposed')} title={tr('Protection score; 60% avoids exposure, 30% shortens it.')}>
  {Math.round(value*100)}% · {tr(value>=.6?'Protected':value>=.3?'Reduced exposure':'Exposed')}
 </span>
}
export function EnvironmentCard({condition:c,liveUnits,title}:{condition:Environment;liveUnits?:any[];title?:string}){
 const safe=!c.status&&!Object.keys(c.damage_modifiers??{}).length;
 return <section className={'panel battle-environment '+(safe?'environment-safe':'environment-hazard')} data-testid={liveUnits?'battle-environment':'environment-preview'}>
  <div className="row spread"><span className="eyebrow">{tr(title??'Environmental conditions')}</span><span className="badge">{tr(safe?'Safe environment':'Both teams affected')}</span></div>
  <h3>{safe?<ShieldCheck size={20}/>:<AlertTriangle size={20}/>} {tr(c.name)} {c.label&&<small>· {tr(c.label)}</small>}</h3><div className="muted">{tr(c.scene.replaceAll('_',' '))}</div>
  <p>{tr(c.description)}</p>
  {c.status&&<div className="row"><span className="badge"><AssetIcon assetKey={'status:'+c.status} size={23}/>{tr(getModuleContent()?.statuses?.find((x:any)=>x.id===c.status)?.name??c.status.replaceAll('_',' '))} · {c.duration} {tr('turns')}</span><span className="badge">{tr('Exposure interval')}: {c.interval} {tr('rounds')}</span><span className="badge">{tr('Resistance')}: {tr(c.resistance_type??'')}</span></div>}
  {Object.entries(c.damage_modifiers??{}).map(([k,v])=><span className="badge" key={k}>{tr(k)} {v>0?'+':''}{Math.round(v*100)}% {tr('direct damage')}</span>)}
  <p className="environment-counters"><b>{tr('Countermeasures')}</b> · {tr(c.countermeasures)}</p>
  {!!c.team?.length&&<div className="environment-units"><small>{tr('Estimated team protection before temporary combat buffs')}</small>{c.team.map(u=><div key={u.character}><span>{u.name}</span><Protection value={u.protection}/></div>)}</div>}
  {!!liveUnits?.some(u=>u.environment_protection!==undefined)&&<div className="environment-units"><small>{tr('Protection at last exposure')}</small>{liveUnits.filter(u=>!u.summon_departed&&u.environment_protection!==undefined).map(u=><div key={u.id}><span>{u.side} · {u.name}</span><Protection value={u.environment_protection}/></div>)}</div>}
 </section>
}

export function EnvironmentPreview({mode,background,members,mission,bossId,bossTier,raidId,towerFloor,bountyId,challengeId,scenario,rivalryId}:{
 mode:string;background:string;members:string[];mission?:string;bossId?:string;bossTier?:string;raidId?:string;towerFloor?:number;bountyId?:string;challengeId?:string;scenario?:string;rivalryId?:string
}){
 const enabled=Boolean(getModuleContent()?.environment_enabled);
 const[conditions,Set]=useState<Environment[]>([]),[loading,Loading]=useState(false),[error,ErrorSet]=useState('');
 const key=members.join(',');
 useEffect(()=>{
  let current=true;
  Set([]);ErrorSet('');
  if(!enabled)return;
  const args:Record<string,string|number|undefined>={mode,background,members:key,mission,boss_id:bossId,boss_tier:bossTier,raid_id:raidId,tower_floor:towerFloor,bounty_id:bountyId,challenge_id:challengeId,scenario,rivalry_id:rivalryId};
  const query=new URLSearchParams();
  for(const [k,v] of Object.entries(args))if(v!==undefined&&v!=='')query.set(k,String(v));
  Loading(true);
  api('/battle-environment?'+query.toString()).then(x=>{if(current)Set(x.conditions??[])}).catch(e=>{if(current)ErrorSet(e.message)}).finally(()=>{if(current)Loading(false)});
  return()=>{current=false}
 },[enabled,mode,background,key,mission,bossId,bossTier,raidId,towerFloor,bountyId,challengeId,scenario,rivalryId]);
 if(!enabled)return null;
 if(loading)return <div className="panel" role="status">{tr('Checking environmental conditions…')}</div>;
 if(error)return <div className="panel muted">{tr('Environment preview unavailable')}: {error}</div>;
 if(!conditions.length)return null;
 return <div className="environment-stack">{conditions.map((c,i)=><EnvironmentCard key={c.scene+':'+i} condition={c} title={conditions.length>1?'Raid stage environment':undefined}/>)}</div>
}
