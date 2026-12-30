import {useEffect,useState} from 'react';
import {api} from './api';
import {t as tr} from './i18n';
import {tokenName} from './GameMode';
export function PitySettings({account,refresh}:{account:any,refresh:()=>void}){
 const[data,D]=useState<any>(null),[err,E]=useState(''),[busy,B]=useState(false);
 useEffect(()=>{if(account.game_mode==='progression')api('/pity').then(D).catch(e=>E(e.message))},[account.id]);
 if(account.game_mode!=='progression')return null;
 async function toggle(){B(true);E('');try{D(await api('/pity','PATCH',{enabled:!data.enabled}));refresh()}catch(e:any){E(e.message)}finally{B(false)}}
 return <div className="panel"><h2>{tr('Recruitment protection')}</h2><p>{tr('Optional bad-luck protection for earned token draws. Each token tier has its own counter. Disabling protection pauses its counters; spending and retries are unchanged.')}</p><button disabled={busy||!data} className={data?.enabled?'secondary':''} onClick={toggle}>{tr(data?.enabled?'Disable protection':'Enable protection')}</button>{err&&<p className="error">{err}</p>}</div>
}
export function PityProgress({account,token}:{account:any,token:string}){
 const[data,D]=useState<any>(null);
 useEffect(()=>{if(account.game_mode==='progression')api('/pity').then(D).catch(()=>D(null))},[account.id,account.recruit_tokens,account.settings?.pity_enabled]);
 if(!data?.enabled||!data.rules[token])return null;
 const v=data.rules[token];return <div className="panel"><div className="row spread"><b>{tokenName(token)} · {tr('Recruitment protection')}</b><span className="badge">{v.misses}/{v.limit} · {v.rank}★+</span></div><div className="meter"><i style={{width:100*v.misses/v.limit+'%'}}/></div><p className="muted">{tr('Guaranteed within')} {v.until_guaranteed} {tr('draws')} · {v.rank}★{v.rank===6?'':'+'}</p></div>
}
