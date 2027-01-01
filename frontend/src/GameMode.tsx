import {tokenOptions,getMaxRank} from "./moduleConfig";
import {AssetIcon} from './AssetIcon';
import {createContext,useContext} from 'react';
import {t as tr} from './i18n';
export const GameModeContext=createContext('sandbox');
export function useProgression(){return ['progression','custom'].includes(useContext(GameModeContext))}
export const rankTokens=tokenOptions;
export const tokenName=(id:string)=>tr(rankTokens.find(([k])=>k===id)?.[1]??id);
export function TokenOdds({odds}:{odds:any}){
 if(!odds)return null;
 return <section className="panel"><div className="row spread"><h3>{tr("Recruitment token drop chances")}</h3><span className="badge">{tr("Challenge tier")} {odds.tier}/{odds.total_tiers??getMaxRank()} · {tr(odds.label)}</span></div><div className="row">{Object.keys(odds.chances??{}).map(id=>[id,rankTokens.find(([k])=>k===id)?.[1]??id]).map(([id,n])=><span className="badge" key={id}><AssetIcon assetKey={'token:'+id} size={20}/>{tr(n)}: {Number(odds.chances[id]??0)/100}%</span>)}<span className="badge">{tr("No token")}: {odds.none/100}%</span></div><p className="muted">{tr(odds.custom?"One exclusive token roll per eligible victory. Quantity and first-clear grants follow your active Custom rules.":"One roll per victory. First campaign, dungeon and raid clears also grant a Standard token.")}{odds.quantity_multiplier!=null&&" · ×"+odds.quantity_multiplier}</p></section>
}
