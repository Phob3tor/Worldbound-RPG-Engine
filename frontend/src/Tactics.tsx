import {useState} from 'react';
import {api} from './api';
import {t as tr} from './i18n';

const priorities=[
 ['balanced','Balanced','Choose the most useful action for the current situation.'],
 ['healing','Healing first','Prioritize wounded allies and revives; attack when healing is unnecessary.'],
 ['damage','Damage first','Prioritize effective damage and finishing weakened opponents.'],
 ['control','Control first','Prioritize useful enemy debuffs, stuns and action-point disruption.'],
 ['protection','Protection first','Prioritize shields and defensive effects when they are useful.'],
 ['support','Support first','Prioritize useful buffs, cleanses and action-point support.'],
];
export function TacticsPanel({c,update}:{c:any,update:(c:any)=>void}){
 const saved=c.state.ai_priority||'balanced';
 const [choice,Choice]=useState(saved),[busy,Busy]=useState(false),[err,Err]=useState(''),[msg,Msg]=useState('');
 async function save(){Busy(true);Err('');Msg('');try{update(await api('/characters/'+c.id,'PATCH',{ai_priority:choice}));Msg(tr('Tactical priority saved.'))}catch(e:any){Err(e.message)}finally{Busy(false)}}
 return <div className="panel"><h2>{tr('Auto-battle tactics')}</h2><p>{tr('This preference changes how AI selects available abilities in new battles, auto-farming and raids. It never forces an unavailable or useless ability.')}</p><div className="form-grid"><label>{tr('Tactical priority')}<select aria-label={tr('Tactical priority')} value={choice} onChange={e=>{Choice(e.target.value);Msg('')}}>{priorities.map(([id,label])=><option key={id} value={id}>{tr(label)}</option>)}</select></label></div><p>{tr(priorities.find(p=>p[0]===choice)?.[2]||priorities[0][2])}</p><button disabled={busy||choice===saved||c.deleted} onClick={save}>{tr('Save tactical priority')}</button>{msg&&<p className="gold">{msg}</p>}{err&&<p className="error">{err}</p>}</div>
}
