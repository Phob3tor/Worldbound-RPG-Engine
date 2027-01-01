import React,{useEffect,useState} from 'react';
import {Tv} from 'lucide-react';
import {getModule} from './moduleConfig';
import {t} from './i18n';
import {readBroadcastDisplay,saveBroadcastDisplay} from './broadcastDisplay';
import './BroadcastCRT.css';

export function BroadcastCRT({account}:{account:any}){
 const module=account.module_id||getModule()?.id||'';
 const available=account.module?.theme?.optionalCrt===true||getModule()?.theme?.optionalCrt===true;
 const [enabled,Enabled]=useState(()=>readBroadcastDisplay(module,account.id));
 useEffect(()=>Enabled(readBroadcastDisplay(module,account.id)),[module,account.id]);
 if(!available)return null;
 return <section className="panel" aria-labelledby="broadcast-display-title"><h2 id="broadcast-display-title" className="row"><Tv size={20}/>{t('Retro broadcast display')}</h2>
 <label className="broadcast-crt-toggle"><input type="checkbox" checked={enabled} onChange={event=>{Enabled(event.target.checked);saveBroadcastDisplay(module,account.id,event.target.checked)}}/>{t('Subtle CRT frame accents')}</label>
 <p className="muted">{t('Optional static frame highlights around headers and artwork. Text, controls, layout and accessibility remain unchanged. No flicker, scan lines or animation.')}</p>
 </section>
}
