import React,{useEffect,useState} from 'react';
import {Package,Shield,Wrench} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import './EquipmentThumb.css';

/** Equipment snapshots contain mechanics, not media. Always read live owned
 * item metadata so regeneration can swap media IDs without changing a loadout. */
export function EquipmentThumb({item,slot}:{item:any,slot:string}){
 const id=item?.generated===true?item.id:null;
 const [result,R]=useState<{id:string|null,image:string|null}>({id:null,image:null});
 useEffect(()=>{let active=true,inflight=false;R({id,image:null});if(!id)return;
  async function load(){if(inflight)return;inflight=true;try{const x=await api('/gear/'+encodeURIComponent(id));if(active)R({id,image:x.image||null})}catch{if(active)R({id,image:null})}finally{inflight=false}}
  load();const timer=window.setInterval(load,3500);return()=>{active=false;window.clearInterval(timer)}
 },[id]);
 const image=result.id===id?result.image:null;
 return image?<img className="gear-equipped-thumb" data-equipped-gear-id={id} src={'/api/media/'+encodeURIComponent(image)+'?thumb=true'} loading="lazy" alt={item?.name||tr(slot)}/>:<div className="gear-equipped-thumb-placeholder" title={item?.name||tr('Empty')}>{slot==='armor'?<Shield size={23}/>:slot==='tool'?<Wrench size={23}/>:<Package size={23}/>}</div>
}
