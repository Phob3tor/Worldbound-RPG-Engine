import React,{useEffect,useMemo,useRef,useState} from 'react';
import {CheckCircle2,Lock,Sparkles,ZoomIn,ZoomOut,Move,RotateCcw,Maximize2} from 'lucide-react';
import {AssetIcon,useAssetMap} from './AssetIcon';
import {sceneArt} from './SceneArt';
import {t as tr} from './i18n';
import './TalentGraph.css';

type Requirement={id:string;ranks:number;name?:string};
type Effect={stat:string;label?:string;mode:string;amount:number};
export type GraphNode={id:string;name:string;description?:string;position?:{x:number,y:number};level:number;rank:number;cap:number;cost?:number;requires?:Requirement[];effects?:Effect[];current:number;can_allocate:boolean;reason?:string;preview?:Record<string,{before:number;after:number}>;can_refund?:boolean;refund_reason?:string;exclusive_group?:string};
export type GraphTree={id:string;name:string;description?:string;nodes:GraphNode[];edges?:{from:string;to:string;ranks?:number}[];spent:number;cap?:number;scope?:string};
const n=(x:number)=>String(Math.round(x*100)/100);
const effectText=(e:Effect,ranks=1)=>{const count=e.mode==='flat'||e.stat==='kill_ap'||/^(cooldown|ability_level|unlock_ability):/.test(e.stat);return '+'+n(e.amount*ranks*(count?1:100))+(count?'':e.mode==='add'?' pp':'%')};
const statText=(k:string,v:number)=>['hp','attack','defense','initiative','power','max_hp'].includes(k)?n(v):n(v*100)+'%';
const box={w:174,h:94};
function position(tree:GraphTree){
 const rows=tree.nodes.map((node,i)=>({node,x:Number.isFinite(node.position?.x)?node.position!.x:(i%4)*220,y:Number.isFinite(node.position?.y)?node.position!.y:Math.floor(i/4)*150}));
 const minX=Math.min(0,...rows.map(v=>v.x))-24,minY=Math.min(0,...rows.map(v=>v.y))-24;
 const expanded=rows.map(v=>({...v,x:v.x-minX,y:v.y-minY}));
 return {rows:expanded,w:Math.max(300,...expanded.map(v=>v.x+box.w+24)),h:Math.max(240,...expanded.map(v=>v.y+box.h+24))};
}
export function TalentGraph({trees,c,busy,mutate,refundCost,refundEnabled}:{trees:GraphTree[];c:any;busy:boolean;mutate:(path:string,body:any)=>void;refundCost?:number;refundEnabled?:boolean}){
 const assets=useAssetMap(),[treeId,TreeId]=useState(trees[0]?.id??''),tree=trees.find(t=>t.id===treeId)??trees[0];
 const [nodeId,NodeId]=useState(''),[zoom,Z]=useState(1),[pan,Pan]=useState({x:0,y:0});
 const viewport=useRef<HTMLDivElement>(null),drag=useRef<{id:number,x:number,y:number,px:number,py:number}|null>(null);
 const layout=useMemo(()=>tree?position(tree):{rows:[],w:300,h:240},[tree]);
 const selected=tree?.nodes.find(x=>x.id===nodeId)??tree?.nodes.find(x=>x.can_allocate)??tree?.nodes[0];
 const fit=()=>{const el=viewport.current;if(!el)return;const s=Math.max(.35,Math.min(1,(el.clientWidth-24)/layout.w,(el.clientHeight-24)/layout.h));Z(s);Pan({x:Math.max(12,(el.clientWidth-layout.w*s)/2),y:Math.max(12,(el.clientHeight-layout.h*s)/2)})};
 useEffect(()=>{NodeId('');const id=requestAnimationFrame(fit);return()=>cancelAnimationFrame(id)},[tree?.id,layout.w,layout.h]);
 useEffect(()=>{const el=viewport.current;if(!el)return;const wheel=(e:WheelEvent)=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();Z(v=>Math.max(.35,Math.min(2,v*(e.deltaY>0?.9:1.1))))};el.addEventListener('wheel',wheel,{passive:false});return()=>el.removeEventListener('wheel',wheel)},[]);
 if(!tree)return <p className="muted">{tr("No talent tree is configured for this custom class.")}</p>;
 const indexed=Object.fromEntries(layout.rows.map(v=>[v.node.id,v]));
 const edges=tree.edges??tree.nodes.flatMap(v=>(v.requires??[]).map(r=>({from:r.id,to:v.id,ranks:r.ranks})));
 const zoomBy=(factor:number)=>Z(v=>Math.max(.35,Math.min(2,v*factor)));
 return <section className="talent-graph-container" data-testid="talent-graph">
  <div className="talent-tree-chooser" role="tablist" aria-label={tr("Talent specializations")}>{trees.map(t=><button key={t.id} role="tab" aria-selected={t.id===tree.id} className={t.id===tree.id?'':'secondary'} onClick={()=>TreeId(t.id)}><AssetIcon assetKey={'talent-tree:'+t.id} size={30} fallback={<Sparkles size={20}/>}/><span><b>{tr(t.name)}</b><small>{t.spent}{t.cap?'/'+t.cap:''} {tr("points spent")}</small></span></button>)}</div>
  <div className="talent-graph-heading row spread"><div><h3><AssetIcon assetKey={'talent-tree:'+tree.id} size={34}/>{tr(tree.name)}</h3><p>{tr(tree.description??'')}</p>{tree.scope&&<span className="badge">{tr(tree.scope)}</span>}</div><div className="row talent-graph-tools">
   <button className="secondary" type="button" onClick={()=>zoomBy(1/1.2)} title={tr("Zoom out")} aria-label={tr("Zoom out")}><ZoomOut size={18}/></button><span className="badge">{Math.round(zoom*100)}%</span><button className="secondary" type="button" onClick={()=>zoomBy(1.2)} aria-label={tr("Zoom in")}><ZoomIn size={18}/></button><button className="secondary" type="button" onClick={fit}><Maximize2 size={16}/> {tr("Fit graph")}</button>
  </div></div>
  <div className="talent-graph-layout"><div><div className="talent-graph-viewport" ref={viewport} style={sceneArt(assets['talent-background:'+tree.id])} aria-label={tr("Talent graph")}
   onPointerDown={e=>{if((e.target as HTMLElement).closest('button'))return;drag.current={id:e.pointerId,x:e.clientX,y:e.clientY,px:pan.x,py:pan.y};e.currentTarget.setPointerCapture(e.pointerId)}}
   onPointerMove={e=>{const d=drag.current;if(d?.id===e.pointerId)Pan({x:d.px+e.clientX-d.x,y:d.py+e.clientY-d.y})}}
   onPointerUp={()=>{drag.current=null}} onPointerCancel={()=>{drag.current=null}}>
   <div className="talent-graph-world" style={{width:layout.w,height:layout.h,transform:'translate('+pan.x+'px,'+pan.y+'px) scale('+zoom+')'}}>
    <svg className="talent-graph-edges" width={layout.w} height={layout.h} aria-hidden="true">{edges.map((e,i)=>{const a=indexed[e.from],b=indexed[e.to];if(!a||!b)return null;const ready=a.node.current>=(e.ranks??1),ax=a.x+box.w/2,ay=a.y+box.h/2,bx=b.x+box.w/2,by=b.y+box.h/2,my=(ay+by)/2;return <path key={i} className={ready?'edge-active':'edge-locked'} d={`M${ax} ${ay} Q${ax} ${my},${(ax+bx)/2} ${my} T${bx} ${by}`}/>})}</svg>
    {layout.rows.map(({node,x,y})=><button key={node.id} type="button" data-talent-id={node.id} aria-pressed={selected?.id===node.id} title={tr(node.name)+' · '+(node.reason?tr(node.reason):tr(node.description??''))} className={'talent-graph-node '+(node.current?'learned ':'')+(node.can_allocate?'available ':'')+(selected?.id===node.id?'selected ':'')} style={{left:x,top:y,width:box.w,height:box.h}} onClick={()=>NodeId(node.id)}>
     <AssetIcon assetKey={'talent:'+node.id} size={30} fallback={node.current===node.cap?<CheckCircle2 size={23}/>:node.can_allocate||node.current?<Sparkles size={23}/>:<Lock size={23}/>}/><b>{tr(node.name)}</b><small>{node.current}/{node.cap} · {node.cost??1} {tr("point cost")}</small>
    </button>)}
   </div>
  </div><small className="talent-graph-hint"><Move size={14}/> {tr("Drag the empty graph to pan. Use zoom controls or Ctrl+wheel. Select a node for details.")}</small></div>
  {selected&&<aside className="talent-graph-detail" data-testid="talent-node-detail"><h3><AssetIcon assetKey={'talent:'+selected.id} size={40}/>{tr(selected.name)}</h3><p>{tr(selected.description??'')}</p><span className="badge">{selected.current}/{selected.cap} · {selected.cost??1} {tr("point cost")}</span><p>{tr("Required level")} {selected.level} · {tr("Rank")} {selected.rank}★</p>
   {!!selected.requires?.length&&<div className="talent-prerequisites"><b>{tr("Requires")}</b>{selected.requires.map(r=><span key={r.id}>{tr(r.name??r.id)} · {indexed[r.id]?.node.current??0}/{r.ranks}</span>)}</div>}
   {selected.exclusive_group&&<p className="muted">{tr("Exclusive specialization path")}</p>}
   <div className="talent-effects">{(selected.effects??[]).map((e,i)=><span key={i}><b>{effectText(e)}</b> {tr(e.label??e.stat)} {tr("per rank")}</span>)}</div>
   {selected.can_allocate&&Object.keys(selected.preview??{}).length>0&&<div className="talent-preview"><small>{tr("Next rank preview")}</small>{Object.entries(selected.preview??{}).map(([k,v])=><span key={k}>{tr(k)} <b>{statText(k,v.before)} → {statText(k,v.after)}</b></span>)}</div>}
   {!selected.can_allocate&&selected.reason&&<p className="talent-locked">{tr(selected.reason)}</p>}
   <button disabled={busy||c.deleted||!selected.can_allocate} onClick={()=>mutate('allocate',{id:selected.id})}>{tr(selected.current===selected.cap?'Mastered':selected.current?'Upgrade talent':'Unlock talent')}</button>
   {refundEnabled!==false&&selected.current>0&&<><button className="secondary" disabled={busy||c.deleted||!selected.can_refund} onClick={()=>confirm(tr('Refund one talent rank?')+(refundCost?' ('+refundCost+' '+tr('TP')+')':''))&&mutate('refund',{id:selected.id})}><RotateCcw size={15}/> {tr("Refund talent rank")}{refundCost?' · '+refundCost+' '+tr('TP'):''}</button>{!selected.can_refund&&selected.refund_reason&&<small className="muted">{tr(selected.refund_reason)}</small>}</>}
  </aside>}
  </div>
 </section>;
}
