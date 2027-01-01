import React,{useState} from 'react';
import {Sparkles,TrendingUp,TrendingDown,Info} from 'lucide-react';
import {api} from './api';
import {t,getLanguage} from './i18n';
import {getModuleContent} from './moduleConfig';
import './Individualization.css';

type Obj=Record<string,any>;
const defaults=['F','E','D','C','B','A','S','SS'];
const colors:Record<string,string>={F:'#9ca3af',E:'#b6b9c3',D:'#9fc4b0',C:'#79c8c0',B:'#7abcf0',A:'#c398f5',S:'#f0c873',SS:'#f58c9f'};
const local=(item:Obj,field:string)=>getLanguage()==='de'&&item[field+'_de']?String(item[field+'_de']):t(String(item[field]??item.id??''));
export const traitName=(item:Obj)=>local(item,'name');
const catalog=(content?:any)=>content?.individualization??getModuleContent()?.individualization??{};
const gradeList=(cfg:Obj):Obj[]=>Array.isArray(cfg.potential_grades)?cfg.potential_grades:defaults.map(id=>({id}));
export const potentialOptions=(content:any)=>gradeList(catalog(content)).map(g=>[String(g.id),String(g.id)] as [string,string]);
const adjective=(v:any)=>String(v??'').replaceAll('_',' ').replaceAll(':',' · ');
function gradeInfo(id:string,cfg:Obj){return gradeList(cfg).find(g=>g.id===id)??{id}}
export function GradeBadge({grade,config,label}:{grade?:string|null,config?:Obj,label?:string}){
 if(!grade)return <span className="potential-empty">—</span>;
 const info=gradeInfo(grade,config??catalog()),color=typeof info.color==='string'&&/^#[a-f0-9]{6}$/i.test(info.color)?info.color:colors[grade]??'#a9b3c2';
 const ratio=typeof info.multiplier==='number'?` · ${t('Growth multiplier')}: ×${info.multiplier.toLocaleString(undefined,{maximumFractionDigits:2})}`:'';
 return <span className="potential-grade" data-grade={grade} style={{'--grade-color':color} as React.CSSProperties} title={`${label??t('Development potential')}: ${grade}${ratio}`} aria-label={`${label??t('Development potential')}: ${grade}${ratio}`}>{grade}</span>;
}
const traits=(i:Obj)=>Array.isArray(i.traits)?i.traits:[];
const activeTraits=(i:Obj)=>traits(i).filter(x=>x.active!==false);
const attributeName=(id:string)=>{const def=(getModuleContent()?.character_rules?.attributes??[]).find((x:Obj)=>x.id===id);return def?.name?local(def,'name'):t(id.replaceAll('_',' '))};
function effectLabel(key:string,cfg:Obj){const def=cfg.effect_labels?.[key],lang=getLanguage();return def?.[lang]??def?.en??(key.startsWith('attribute:')?attributeName(key.slice(10)):t(adjective(key)))}
function effects(values:Obj,cfg:Obj){return Object.entries(values??{}).filter(([,v])=>typeof v==='number'&&v!==0).map(([key,v])=>({key,label:effectLabel(key,cfg),value:Number(v),unit:cfg.effect_labels?.[key]?.unit==='points'?' '+t('percentage points short'):'%',points:cfg.effect_labels?.[key]?.unit==='points'}))}
function EffectTags({values,config}:{values:Obj,config:Obj}){return <div className="individual-effects">{effects(values,config).map(e=><span key={e.key} className={'individual-effect '+(e.value>0?'positive':'negative')}><span>{e.label}</span><b title={e.points?t('Percentage points'):undefined}>{e.value>0?'+':''}{(e.value*100).toLocaleString(getLanguage()==='de'?'de-DE':undefined,{maximumFractionDigits:1})}{e.unit}</b></span>)}</div>}
export function IndividualizationMini({c}:{c:any}){const i=c.individualization;if(!i||!i.potential_enabled&&!i.traits_enabled)return null;return <span className="individual-mini" data-testid="character-potential-summary">{i.potential_enabled&&<span>{t('Potential')} <GradeBadge grade={i.average_grade} label={t('Average potential')}/></span>}{i.traits_enabled&&activeTraits(i).length>0&&<span title={activeTraits(i).map(traitName).join(', ')}>{activeTraits(i).length} {t('Traits')}</span>}</span>}
export function IndividualizationPanel({c,content,onChange}:{c:any,content:any,onChange:(v:any)=>void}){
 const cfg=catalog(content),i=c.individualization;
 const [busy,B]=useState(false),[error,E]=useState('');
 if(!i||!i.potential_enabled&&!i.traits_enabled)return null;
 const init=async()=>{if(!confirm(t('Individualize this existing character once? Traits and potential will be assigned permanently. Current derived combat stats and future growth may change; level, XP, equipment and progress remain unchanged.')))return;B(true);E('');try{onChange(await api('/characters/'+encodeURIComponent(c.id)+'/individualize','POST',{confirm:true}))}catch(e:any){E(e.message)}finally{B(false)}};
 return <section className="panel individualization-panel" data-testid="individualization-panel"><div className="row spread"><h2><Sparkles size={20}/> {t('Traits and development potential')}</h2>{i.potential_enabled&&<GradeBadge grade={i.average_grade} config={cfg}/>}</div>
 {!i.initialized&&<div className="individual-legacy"><p>{t('Existing character: neutral potential and no newly assigned traits. Combat values remain unchanged unless you individualize once.')}</p>{i.eligible&&!c.deleted&&!c.enemy&&<button disabled={busy} onClick={init}>{t('Individualize character once')}</button>}{error&&<p className="error" role="alert">{error}</p>}</div>}
 {i.potential_enabled&&<><h3>{t('Attribute development potential')}</h3><div className="individual-potential-grid">{Object.entries(i.potential??{}).map(([key,grade])=><div key={key} className="individual-attribute"><span>{attributeName(key)}</span><GradeBadge grade={String(grade)} config={cfg} label={attributeName(key)}/></div>)}</div><div className="individual-summary"><div><small>{t('Average potential')}</small><GradeBadge grade={i.average_grade} config={cfg} label={t('Average potential')}/></div><div><small><TrendingUp size={15}/> {t('Strongest attributes')}</small><b>{(i.strongest??[]).map(attributeName).join(', ')||'—'}</b></div><div><small><TrendingDown size={15}/> {t('Weakest attributes')}</small><b>{(i.weakest??[]).map(attributeName).join(', ')||'—'}</b></div><div><small>{t('Expected specialization')}</small><b>{Array.isArray(i.specialization)?i.specialization.map(attributeName).join(' · ')||'—':(getLanguage()==='de'&&i.specialization_de?t(String(i.specialization_de)):t(adjective(i.specialization)))||'—'}</b></div></div><p className="muted individual-hint"><Info size={15}/> {t('Grades modify attribute growth, not rarity. Promotion preserves the same potential grades.')}</p></>}
 {i.traits_enabled&&<><h3>{t('Active personal traits')} <span className="badge">{activeTraits(i).length}/{traits(i).length}</span></h3>{!traits(i).length?<p className="muted">{t('No personal traits assigned.')}</p>:<div className="individual-traits">{traits(i).map((trait:Obj)=><article key={trait.id} className={'individual-trait '+(trait.kind??'mixed')+(trait.active===false?' inactive':'')}><div className="row spread"><b>{traitName(trait)}</b><span className="badge">{t(trait.kind==='positive'?'Positive trait':trait.kind==='negative'?'Negative trait':'Mixed trait')}{trait.active===false?' · '+t('Inactive trait'):''}</span></div><p>{local(trait,'description')}</p>{trait.active===false?<small className="muted">{t('Trait retained but currently incompatible; effects are not applied.')}</small>:<EffectTags values={trait.effects??{}} config={cfg}/>}</article>)}</div>}{Object.keys(i.aggregate_effects??{}).length>0&&<div className="individual-total"><h4>{t('Combined trait effects')}</h4><EffectTags values={i.aggregate_effects} config={cfg}/></div>}</>}
 </section>;
}
export function IndividualizationComparison({characters,content}:{characters:any[],content:any}){
 if(!characters.some(c=>c.individualization?.potential_enabled||c.individualization?.traits_enabled))return null;
 const cfg=catalog(content),keys=Array.from(new Set<string>(characters.flatMap(c=>Object.keys(c.individualization?.potential??{}))));
 return <div className="table-scroll individual-comparison" data-testid="individualization-comparison"><h3>{t('Traits and potential comparison')}</h3><table><thead><tr><th>{t('Attribute')}</th>{characters.map(c=><th key={c.id}>{c.name}</th>)}</tr></thead><tbody>
 {keys.length>0&&<><tr><td>{t('Average potential')}</td>{characters.map(c=><td key={c.id}><GradeBadge grade={c.individualization?.average_grade} config={cfg}/></td>)}</tr>{keys.map(key=><tr key={key}><td>{attributeName(key)}</td>{characters.map(c=><td key={c.id}><GradeBadge grade={c.individualization?.potential?.[key]} config={cfg} label={attributeName(key)}/></td>)}</tr>)}{(['strongest','weakest','specialization'] as const).map((field,index)=><tr key={field}><td>{t(['Strongest attributes','Weakest attributes','Expected specialization'][index])}</td>{characters.map(c=><td key={c.id}>{(c.individualization?.[field]??[]).map(attributeName).join(', ')||'—'}</td>)}</tr>)}</>}
 {characters.some(c=>c.individualization?.traits_enabled)&&<><tr><td>{t('Active personal traits')}</td>{characters.map(c=><td key={c.id}><div className="comparison-traits">{traits(c.individualization??{}).map((v:Obj)=><span className={'comparison-trait '+v.kind+(v.active===false?' inactive':'')} key={v.id} title={local(v,'description')}>{traitName(v)}{v.active===false?' ('+t('Inactive trait')+')':''}</span>)}{traits(c.individualization??{}).length===0&&'—'}</div></td>)}</tr><tr><td>{t('Combined trait effects')}</td>{characters.map(c=><td key={c.id}><EffectTags values={c.individualization?.aggregate_effects??{}} config={cfg}/></td>)}</tr></>}
 </tbody></table></div>;
}
