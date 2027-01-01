import {moduleTranslation,getModule} from './moduleConfig';
import raw from './translations.tsv?raw';
let lang=localStorage.getItem('ud-language')||'en';
const dictionaries:Record<string,string[]>={};
for(const line of raw.split('\n')){const [key,...values]=line.split('\t');if(values.length===4)dictionaries[key]=values}
const lookup=Object.keys(dictionaries).sort((a,b)=>b.length-a.length);
export const getLanguage=()=>lang;
export function setLanguage(value:string){lang=['en','de','fr','es','it'].includes(value)?value:'en';localStorage.setItem('ud-language',lang);document.documentElement.lang=lang}
export function t(value:string):string{if(!value)return value;const override=moduleTranslation(value,lang);const i=['de','fr','es','it'].indexOf(lang),languages=getModule()?.languages;if(override!==undefined){if(i>=0&&Array.isArray(languages)&&!languages.includes(lang))return dictionaries[override]?.[i]??dictionaries[override.charAt(0).toUpperCase()+override.slice(1)]?.[i]??override;return override}if(i<0)return value;return dictionaries[value]?.[i]??dictionaries[value.charAt(0).toUpperCase()+value.slice(1)]?.[i]??value}
export function abilityName(value:string):string{
 const direct=t(value);if(direct!==value)return direct;if(lang==="en")return value;
 for(const k of lookup){if(value.startsWith(k+' ')){return t(k)+' '+abilityName(value.slice(k.length+1))}}
 return value;
}
