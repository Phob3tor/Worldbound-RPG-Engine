import {useEffect,useState} from 'react';
import {api} from './api';
import {t as tr,getLanguage} from './i18n';
import {tokenName} from './GameMode';
import './RecruitmentOdds.css';

type Protection={enabled?:boolean,reset_on_success?:boolean,limit:number,rank:number,misses:number,until_guaranteed:number};
type TokenOdds={id:string,name:string,min_rank:number,max_rank:number,probabilities:Record<string,number>,next_probabilities:Record<string,number>,protection_active:boolean,pity:Protection|null,always_guaranteed:boolean};
type Policy={enabled:boolean,rules:Record<string,Protection>,tokens:Record<string,TokenOdds>,module_rules:string[]};
const percentage=(x:number)=>new Intl.NumberFormat(getLanguage(),{maximumFractionDigits:9,minimumFractionDigits:0}).format(x)+'%';
const rankLabel=(n:number)=>n+'★';

export function PitySettings({account,refresh}:{account:any,refresh:()=>void}){
 const[data,D]=useState<Policy|null>(null),[err,E]=useState(''),[busy,B]=useState(false);
 const earned=['progression','custom'].includes(account.game_mode);
 useEffect(()=>{if(earned)api('/pity').then(D).catch(e=>E(e.message))},[account.id,earned,account.settings?.custom_game?.revision]);
 if(!earned)return null;
 async function toggle(){if(!data)return;B(true);E('');try{D(await api('/pity','PATCH',{enabled:!data.enabled}));refresh()}catch(e:any){E(e.message)}finally{B(false)}}
 return <div className="panel"><h2>{tr('Recruitment protection')}</h2><p>{tr('Optional bad-luck protection for earned token draws. Each token tier has its own counter. Disabling protection pauses its counters; spending and retries are unchanged.')}</p><p className="muted">{tr('Protection never grants a rarity above the selected token’s allowed range.')}</p>{account.game_mode==='custom'&&<p className="muted">{tr('This switch pauses all configured Custom pity rules without changing them.')}</p>}<button disabled={busy||!data} className={data?.enabled?'secondary':''} onClick={toggle}>{tr(data?.enabled?'Disable protection':'Enable protection')}</button>{err&&<p className="error">{err}</p>}</div>
}
function ProtectionStatus({selected,progression}:{selected:TokenOdds,progression:boolean}){
 const v=selected.pity;
 if(selected.always_guaranteed)return <p className="badge">{tr('Always guaranteed')}: {rankLabel(selected.max_rank)}</p>;
 if(!v)return <p className="muted">{tr('No pity rule configured for this token.')}</p>;
 return <div className="recruit-protection">
  <div className="row spread"><b>{tr('Recruitment protection')}</b><span className="badge">{tr(selected.protection_active?'Active':v.enabled===false?'Disabled for this token':progression?'Paused':'Inactive in Sandbox')}</span></div>
  {selected.protection_active?<><div className="row spread"><span>{tr(v.reset_on_success===false?'Draws in guarantee interval':'Consecutive misses')}: {v.misses}/{v.limit}</span><b>{tr('Guaranteed within')} {v.until_guaranteed} {tr('draws')} · {rankLabel(v.rank)}{v.rank<selected.max_rank?'+' : ''}</b></div><div className="meter" role="progressbar" aria-label={tr('Recruitment protection')} aria-valuemin={0} aria-valuemax={v.limit} aria-valuenow={v.misses}><i style={{width:100*v.misses/v.limit+'%'}}/></div></>:<p className="muted">{tr('Configured guarantee')}: {rankLabel(v.rank)}{v.rank<selected.max_rank?'+' : ''} · {v.limit} {tr('draws')}</p>}
 {v.reset_on_success===false&&<p className="muted">{tr('Natural successes do not reset this guarantee interval.')}</p>}
 </div>
}
export function PityProgress({account,token}:{account:any,token:string}){
 const[data,D]=useState<Policy|null>(null),[error,E]=useState('');
 const progression=['progression','custom'].includes(account.game_mode);
 useEffect(()=>{let alive=true;api('/pity').then(x=>{if(alive){D(x);E('')}}).catch(e=>{if(alive)E(e.message)});return()=>{alive=false}},[account.id,account.recruit_tokens,account.settings?.pity_enabled,account.settings?.custom_game?.revision,account.settings?.custom_rules_revision,account.settings?.custom_game]);
 if(error)return <section className="recruit-odds panel" data-testid="recruitment-probabilities"><h3>{tr('Character rarity probabilities')}</h3><p className="error" role="alert">{tr('Recruitment configuration unavailable')}: {error}</p></section>;
 if(!data)return <section className="recruit-odds panel"><h3>{tr('Character rarity probabilities')}</h3><p>{tr('Loading…')}</p></section>;
 const selected=data.tokens?.[token],all=Object.values(data.tokens??{});
 const ranks=Array.from(new Set(all.flatMap(x=>Object.keys(x.probabilities).map(Number)))).sort((a,b)=>a-b);
 const differs=selected&&Object.keys(selected.probabilities).some(k=>selected.probabilities[k]!==selected.next_probabilities[k]);
 return <section className="recruit-odds panel" data-testid="recruitment-probabilities">
  <div className="row spread"><h3>{tr('Character rarity probabilities')}</h3>{selected&&<span className="badge">{tokenName(token)}</span>}</div>
  {selected?<><div className="row"><span className="badge">{tr('Minimum rarity')}: {rankLabel(selected.min_rank)}</span><span className="badge">{tr('Maximum rarity')}: {rankLabel(selected.max_rank)}</span></div>
  <div className="recruit-odds-ranks" data-testid="selected-recruitment-odds">{ranks.map(rank=>{const base=selected.probabilities[String(rank)]??0,next=selected.next_probabilities[String(rank)]??0;return <article key={rank} className={'recruit-odds-rank '+(!base?'recruit-odds-zero':'')} data-rank={rank} data-probability={base} data-next-probability={next}><b>{rankLabel(rank)}</b><strong>{percentage(base)}</strong>{differs&&<small>{tr('Next draw')}: {percentage(next)}</small>}</article>})}</div>
  {differs&&<p className="gold">{tr('The next earned draw is protected. The base probabilities are unchanged.')}</p>}
  <ProtectionStatus selected={selected} progression={progression}/></>:<p className="muted">{tr('Free-form Sandbox recruitment is separate from ranked token probabilities.')}</p>}
  <details><summary>{tr('All token rarity probabilities')}</summary><div className="table-scroll recruit-odds-table"><table><thead><tr><th>{tr('Token')}</th>{ranks.map(rank=><th key={rank}>{rankLabel(rank)}</th>)}<th>{tr('Minimum rarity')}</th><th>{tr('Maximum rarity')}</th></tr></thead><tbody>{all.map(row=><tr key={row.id} data-token={row.id}><th scope="row">{tokenName(row.id)}</th>{ranks.map(rank=><td key={rank}>{percentage(row.probabilities[String(rank)]??0)}</td>)}<td>{rankLabel(row.min_rank)}</td><td>{rankLabel(row.max_rank)}</td></tr>)}</tbody></table></div></details>
  {data.module_rules?.length>0?<><h4>{tr('Module recruitment rules')}</h4><ul>{data.module_rules.map((s,i)=><li key={i}>{tr(s)}</li>)}</ul></>:<p className="muted">{tr('No additional module recruitment rules.')}</p>}
  <p className="muted">{tr('These probabilities determine the recruited character’s original rarity, not the chance of earning a token in combat.')}</p>
 </section>
}
