import {getProfile} from "./api";
import {applyBroadcastDisplay} from "./broadcastDisplay";
// Display configuration is data-only. IDs remain the authoritative API values.
export type ModuleInfo = {
 id:string;name:string;version:string;genre?:string;author?:string;description?:string;long_description?:string;
 preview?:string;logo?:string;engine_versions?:string|string[];languages?:string[];default_language?:string;
 theme?:Record<string,any>;terminology?:Record<string,any>;locales?:Record<string,any>;
 mechanics?:string[]|Record<string,any>;counts?:Record<string,number>;valid?:boolean;errors?:string[];assets?:unknown;license?:string;
};
const defaultRarity=['','#a5a8b0','#5fc68d','#59a8ec','#b17cec','#e8ba6e','#ec638c'];
const defaultTokens:[string,string][]=[['standard','Standard'],['elite','Elite (2★+)'],['rare','Rare (3★+)'],['epic','Epic (4★+)'],['legendary','Legendary (5★+)'],['mythic','Mythic (6★)']];
export const tokenOptions:[string,string][]=[...defaultTokens];
const defaultRanks=Array.from({length:6},(_,i)=>({rank:i+1,name:['Common','Uncommon','Rare','Epic','Legendary','Mythic'][i],max_level:[20,40,60,90,120,150][i]}));
const defaultScenes=['warehouse','garage','nightclub','factory','office','courtyard','penthouse','harbor'];
const defaultSlots=['armor','tool','accessory'];
export const rarityColors=[...defaultRarity];
let current:ModuleInfo|null=null;
let content:Record<string,any>|null=null;
let activeColorTokens=new Map<string,string>();
const paletteKeys:Record<string,string>={background:'--wb-bg',text:'--wb-text',accent:'--wb-accent',secondary:'--wb-secondary',panel:'--wb-panel',border:'--wb-border',sidebar:'--wb-sidebar',header:'--wb-header',buttonStart:'--wb-button-start',buttonEnd:'--wb-button-end',buttonText:'--wb-button-text',muted:'--wb-muted'};
const validColor=(v:any):v is string=>typeof v==='string'&&/^#(?:[\da-f]{3}|[\da-f]{4}|[\da-f]{6}|[\da-f]{8})$/i.test(v);
const validFont=(v:any):v is string=>typeof v==='string'&&v.length<180&&/^[\w\s,'"\-]+$/.test(v);
export function safeAsset(value:unknown):string|undefined {
 return typeof value==='string'&&value.startsWith('/')&&!value.startsWith('//')&&!/[\s"'<>()\\]/.test(value)?value:undefined;
}
export function setModule(m:ModuleInfo|null) {
 if(current?.id!==m?.id){content=null;tokenOptions.splice(0,tokenOptions.length,...defaultTokens)}
 current=m;
 const root=document.documentElement;
 root.dataset.module=m?.id??'';
 if(root.dataset.module==='')delete root.dataset.module;
 const theme=m?.theme??{};
 applyBroadcastDisplay(m?.id,getProfile(),theme.optionalCrt===true);
 root.dataset.worldTheme=Object.keys(theme).length&&theme.stylePreset!=='classic'?'custom':'default';
 if(theme.stylePreset==='archive')root.dataset.themePreset='archive';else delete root.dataset.themePreset;
 for(const [key,css] of Object.entries(paletteKeys)){ const value=theme[key];root.style.removeProperty(css);if(validColor(value))root.style.setProperty(css,value)}
 for(const [key,css] of [['font','--wb-font'],['headingFont','--wb-heading']]){root.style.removeProperty(css);if(validFont(theme[key]))root.style.setProperty(css,theme[key])}
 const nextTokens=new Map<string,string>();
 for(const [key,value] of Object.entries(theme.colors??{})){
  if(/^c(?:[0-9a-f]{3}|[0-9a-f]{4}|[0-9a-f]{6}|[0-9a-f]{8})$/i.test(key)&&validColor(value)){
   const prop='--wb-color-'+key.toLowerCase();nextTokens.set(prop,value);
   if(activeColorTokens.get(prop)!==value)root.style.setProperty(prop,value);
  }
 }
 for(const key of activeColorTokens.keys())if(!nextTokens.has(key))root.style.removeProperty(key);
 activeColorTokens=nextTokens;
 const geometry:Record<string,[string,number,number]>={sidebarWidth:['--wb-sidebar-width',180,360],compactSidebarWidth:['--wb-compact-sidebar-width',54,100],navRowHeight:['--wb-nav-row',32,56],navGap:['--wb-nav-gap',0,12]};
 for(const [key,[prop,min,max]] of Object.entries(geometry)){root.style.removeProperty(prop);const n=theme.layout?.[key];if(typeof n==='number'&&Number.isFinite(n)&&n>=min&&n<=max)root.style.setProperty(prop,n+'px')}

 rarityColors.splice(0,rarityColors.length,...defaultRarity);
 const configuredRarities=Array.isArray(theme.rarityColors)?theme.rarityColors.length:Math.max(0,...Object.keys(theme.rarityColors??{}).map(Number).filter(Number.isFinite));
 for(let i=1;i<=Math.max(defaultRarity.length-1,configuredRarities);i++){
  const color=Array.isArray(theme.rarityColors)?theme.rarityColors[i-1]:theme.rarityColors?.[i];
  if(validColor(color))rarityColors[i]=color;
 }
 document.title=m?.name?m.name+' · Worldbound RPG Engine':'Worldbound RPG Engine';
 let styles=document.getElementById('wb-scenes') as HTMLStyleElement|null;
 if(!styles){styles=document.createElement('style');styles.id='wb-scenes';document.head.appendChild(styles)}
 const hero=safeAsset(theme.heroImage);
 root.style.removeProperty('--wb-world-hero');
 if(hero&&m&&hero.startsWith('/api/modules/'+m.id+'/assets/'))root.style.setProperty('--wb-world-hero','linear-gradient(90deg,rgba(18,12,10,.88),rgba(18,12,10,.44)),url("'+hero+'")');
 styles.textContent=Object.entries(theme.sceneImages??{}).map(([id,path])=>{
  const url=safeAsset(path);return /^[a-z0-9_-]+$/i.test(id)&&url?'.scene-'+id+'{background-image:linear-gradient(180deg,var(--wb-color-c0b091233,#0b091233),var(--wb-color-c0b091299,#0b091299)),url("'+url+'");background-size:cover;background-position:center}':'';
 }).join('\n');
}
export const getModule=()=>current;
export function themeColor(value:string){const color=current?.theme?.colors?.['c'+value.slice(1).toLowerCase()];return validColor(color)?color:value}
export const setModuleContent=(c:any)=>{
 content=c;
 const definitions=Array.isArray(c?.token_definitions)&&c.token_definitions.length?c.token_definitions.map((t:any)=>[String(t.id),String(t.name??t.label??t.id)] as [string,string]):defaultTokens;
 tokenOptions.splice(0,tokenOptions.length,...definitions);
 if(Array.isArray(c?.ranks)){
  const theme=current?.theme??{};
  for(const r of c.ranks){const k=Number(r.rank),v=Array.isArray(theme.rarityColors)?theme.rarityColors[k-1]:theme.rarityColors?.[k];
   if(Number.isInteger(k)&&k>0&&k<=100)rarityColors[k]=validColor(v)?v:validColor(r.color)?r.color:rarityColors[k]??defaultRarity[(k-1)%(defaultRarity.length-1)+1];
  }
 }
};
export const getModuleContent=()=>content;
export const getClasses=()=>content?.classes??[];
export const getRanks=(c:any=content)=>Array.isArray(c?.ranks)&&c.ranks.length?c.ranks:defaultRanks;
export const getMaxRank=(c:any=content)=>Math.max(1,...getRanks(c).map((r:any)=>Number(r.rank)||1));
export const getMaxLevel=(c:any=content)=>Math.max(1,...getRanks(c).map((r:any)=>Number(r.max_level)||1));
export const getRankInfo=(rank:number,c:any=content)=>getRanks(c).find((r:any)=>r.rank===rank);
export const getGroupings=(c:any=content)=>Array.isArray(c?.groupings)?c.groupings:(c?.factions?.length?[{id:'faction',name:'Faction',members:c.factions,primary:true}]:[]);
export const getSecondaryGroups=(c:any=content)=>getGroupings(c).filter((g:any)=>!g.primary&&g.id!=='faction'&&(g.id!=='species'||!Object.keys(c?.species??{}).length));
export function getGroupMember(dimension:string,id:string,c:any=content){const g=getGroupings(c).find((x:any)=>x.id===dimension);return g?.members?.find((x:any)=>x.id===id)}
export const getEquipmentCategories=(raw?:any)=>Array.isArray(raw)?raw:content?.equipment_categories??[];
export const getStatDefinitions=()=>content?.character_rules?.stats??content?.character_rules?.combat_stats??[];
export function getSceneOptions():[string,string][]{
 const raw=content?.scenes??current?.theme?.scenes??defaultScenes;
 if(Array.isArray(raw))return raw.map(x=>typeof x==='string'?[x,x]:[x.id,x.name??x.label??x.id]);
 return Object.entries(raw).map(([id,v]:[string,any])=>[id,typeof v==='string'?v:v.name??v.label??id]);
}
export const getDefaultScene=()=>content?.default_scene??current?.theme?.defaultScene??getSceneOptions()[0]?.[0]??defaultScenes[0];
export function getSlots(value?:any):string[]{
 const raw=value??content?.equipment_slots??current?.theme?.equipmentSlots??defaultSlots;
 return Array.isArray(raw)?raw.map(x=>typeof x==='string'?x:x.id):defaultSlots;
}
const dict=(container:any,lang:string):Record<string,string>=>{
 if(!container||typeof container!=='object')return {};
 const localized=container[lang]??container.en;
 return localized&&typeof localized==='object'?localized:container;
};
const folded=new WeakMap<object,Record<string,string>>();
function lookup(map:Record<string,string>,key:string):string|undefined{
 const direct=map[key]??map[key.charAt(0).toUpperCase()+key.slice(1)];
 if(typeof direct==='string')return direct;
 let index=folded.get(map);
 if(!index){index=Object.fromEntries(Object.entries(map).filter(([,v])=>typeof v==='string').map(([k,v])=>[k.toLocaleLowerCase(),v]));folded.set(map,index)}
 return index[key.toLocaleLowerCase()];
}
export function moduleTranslationFor(m:ModuleInfo|null,key:string,lang:string):string|undefined{
 if(!m)return;
 // Explicit local terminology wins; preserve unchanged IDs beneath the label.
 const term=dict(m.terminology,lang),locale=dict(m.locales,lang);
 const result=lookup(term,key)??lookup(locale,key);
 return typeof result==='string'?result:undefined;
}
export function moduleTranslation(key:string,lang:string){
 const direct=moduleTranslationFor(current,key,lang);if(direct!==undefined)return direct;
 const statDefs=getStatDefinitions();
 const raw=[...(content?.equipment_slots??[]),...(content?.equipment_categories??[]),...(content?.classes??[]),...(content?.factions??[]),...getGroupings().flatMap((g:any)=>g.members??[]),...(content?.character_rules?.attributes??[]),...(Array.isArray(statDefs)?statDefs:Object.entries(statDefs).map(([id,v]:[string,any])=>({id,name:typeof v==='string'?v:v?.name??id})))].find((o:any)=>typeof o==='object'&&o.id===key);
 if(raw?.name&&typeof raw.name==='string'&&raw.name.toLowerCase()!==key)return moduleTranslationFor(current,raw.name,lang)??raw.name;
}
export function getVfxPalette():import('./battleVfx').VfxPalette {
 return current?.theme?.vfxPalette??{};
}
