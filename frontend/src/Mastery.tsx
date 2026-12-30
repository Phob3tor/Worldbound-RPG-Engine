import {useEffect,useState} from 'react';
import {api} from './api';
import {t as tr} from './i18n';
import {Field} from './Generation';
function MasteryView({m}:{m:any}){
 if(!m)return null;return <div className="mastery-view"><div className="row spread"><b>{tr(m.role)}</b><span className="badge gold">{tr('Mastery tier')} {m.tier}/4</span></div><div className="row"><span className="badge">{tr('Wins')}: {m.wins}{m.next?' / '+m.next.wins:''}</span><span className="badge">{tr('Role contributions')}: {m.contributions}{m.next?' / '+m.next.contributions:''}</span><span className="badge">+{m.bonus_percent}% {tr(m.stat)}</span></div>{m.next&&<><small>{tr('Wins')}</small><div className="meter"><i style={{width:Math.min(100,100*m.wins/m.next.wins)+'%'}}/></div><small>{tr('Role contributions')} ({tr(m.metric)})</small><div className="meter"><i style={{width:Math.min(100,100*m.contributions/m.next.contributions)+'%'}}/></div></>}</div>
}
export function MasteryPanel({c}:{c:any}){return c.mastery?<section className="panel"><h3>{tr('Character mastery')}</h3><MasteryView m={c.mastery}/></section>:null}
export function MasteryPage(){
 const[data,D]=useState<any>(null),[q,Q]=useState(''),[page,P]=useState(1),[err,E]=useState('');
 useEffect(()=>{let active=true;api('/mastery?q='+encodeURIComponent(q)+'&page='+page).then(x=>{if(active)D(x)}).catch(e=>{if(active)E(e.message)});return()=>{active=false}},[q,page]);
 return <div className="grid"><section className="panel"><h2>{tr('Character mastery')}</h2><p>{tr('Win real battles and contribute to your class role to unlock four permanent passive bonuses. Each mastery tier adds 2% to the class-specific stat. Practice, simulations and manual training do not count.')}</p><Field label="Search" value={q} onChange={v=>{Q(v);P(1)}}/></section>{err&&<p className="error">{err}</p>}<div className="grid">{data?.characters.map((c:any)=><section className="panel" key={c.id}><div className="row">{c.portrait&&<img className="small-portrait" src={'/api/media/'+c.portrait+'?thumb=true'} alt={c.name}/>}<div><h3>{c.name}</h3><span>{tr(c.mastery.class)}</span></div></div><MasteryView m={c.mastery}/></section>)}</div>{data&&!data.total&&<p className="muted">{tr('No characters here.')}</p>}{data&&<div className="row center"><button disabled={page<=1} onClick={()=>P(v=>v-1)}>{tr('Previous')}</button>{page}/{Math.max(1,Math.ceil(data.total/50))}<button disabled={page*50>=data.total} onClick={()=>P(v=>v+1)}>{tr('Next')}</button></div>}</div>
}
