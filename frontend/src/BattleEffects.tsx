import {getVfxPalette} from "./moduleConfig";
import React,{useEffect,useRef,useState} from 'react';
import {abilityName,t as tr} from './i18n';
import {planEffects,type Cue,type Playback} from './battleVfx';
import './BattleEffects.css';

type Point={x:number;y:number;r:number};
type Ctx=CanvasRenderingContext2D;
const TAU=Math.PI*2;
const mix=(a:number,b:number,t:number)=>a+(b-a)*t;
const limit=(n:number)=>Math.max(0,Math.min(1,n));
const random=(seed:number,i:number)=>{const x=Math.sin((seed%99991+1)*.177+i*78.233)*43758.5453;return x-Math.floor(x)};
function line(c:Ctx,a:number,b:number,x:number,y:number,width=2){c.lineWidth=width;c.beginPath();c.moveTo(a,b);c.lineTo(x,y);c.stroke()}
function circle(c:Ctx,x:number,y:number,r:number,fill=false){c.beginPath();c.arc(x,y,Math.max(0.1,r),0,TAU);fill?c.fill():c.stroke()}
function ellipse(c:Ctx,x:number,y:number,rx:number,ry:number,angle=0){c.beginPath();c.ellipse(x,y,Math.max(.1,rx),Math.max(.1,ry),angle,0,TAU);c.stroke()}
function polygon(c:Ctx,x:number,y:number,r:number,sides:number,angle=0){c.beginPath();for(let i=0;i<sides;i++){const a=i*TAU/sides+angle;const xx=x+Math.cos(a)*r,yy=y+Math.sin(a)*r;i===0?c.moveTo(xx,yy):c.lineTo(xx,yy)}c.closePath();c.stroke()}
function sparkle(c:Ctx,x:number,y:number,r:number){line(c,x-r,y,x+r,y);line(c,x,y-r,x,y+r)}
function lightning(c:Ctx,from:Point,to:Point,seed:number,t:number){
 const dx=to.x-from.x,dy=to.y-from.y,len=Math.hypot(dx,dy)||1;
 c.beginPath();c.moveTo(from.x,from.y);
 for(let i=1;i<10;i++){let p=i/10;const d=(random(seed+Math.floor(t*9),i)-.5)*22; c.lineTo(from.x+dx*p-dy/len*d,from.y+dy*p+dx/len*d)}
 c.lineTo(to.x,to.y);c.lineWidth=3;c.stroke();
}
function travel(c:Ctx,cue:Cue,from:Point,to:Point,p:number){
 if(from===to||Math.hypot(to.x-from.x,to.y-from.y)<10)return;
 const q=limit(p/.47),x=mix(from.x,to.x,q),y=mix(from.y,to.y,q);
 const angle=Math.atan2(to.y-from.y,to.x-from.x);
 c.globalAlpha=(1-p*.65);
 c.strokeStyle=cue.color;c.fillStyle=cue.color;c.shadowColor=cue.color;c.shadowBlur=9;
 const r=Math.max(2,to.r*.055);
 if(cue.kind==='ice'){
   c.save();c.translate(x,y);c.rotate(angle+Math.PI/2);polygon(c,0,0,r*(2+q),4);line(c,0,-r*4,0,r*3,2);c.restore();return;
 }
 if(cue.kind==='arcane'||cue.kind==='portal'||cue.kind==='vortex'){
   for(let j=0;j<3;j++){c.globalAlpha=(1-p)*(.8-j*.17);ellipse(c,x,y,r*(3+j),r*(1.6+j*.4),q*3+j*.9)}
   sparkle(c,x,y,r*1.6);return;
 }
 if(cue.kind==='vines'){
   c.beginPath();c.moveTo(from.x,from.y);for(let i=1;i<=12;i++){const t=i/12*q;const bend=Math.sin(t*17)*12;c.lineTo(mix(from.x,to.x,t)-Math.sin(angle)*bend,mix(from.y,to.y,t)+Math.cos(angle)*bend)}c.lineWidth=3;c.stroke();return;
 }
 if(cue.kind==='electric'){lightning(c,from,{x,y,r:to.r},cue.seed,p);return}
 if(cue.kind==='arrow'||cue.kind==='thrust'){
   const dx=Math.cos(angle),dy=Math.sin(angle),l=cue.kind==='arrow'?Math.max(18,to.r*.7):to.r*.9;
   line(c,x-dx*l,y-dy*l,x,y,2.4);line(c,x,y,x-dx*l*.25+dy*l*.13,y-dy*l*.25-dx*l*.13);line(c,x,y,x-dx*l*.25-dy*l*.13,y-dy*l*.25+dx*l*.13);
   if(cue.kind==='arrow')for(let i=1;i<=2;i++){const f=l*(.75+i*.09);line(c,x-dx*f,y-dy*f,x-dx*(f+l*.1)+dy*l*.12,y-dy*(f+l*.1)-dx*l*.12);}
   return;
 }
 if(cue.kind==='net'){const size=r*(2+q*7);c.save();c.translate(x,y);c.rotate(q*2);for(let i=-2;i<=2;i++){line(c,-size,i*size*.5,size,i*size*.5,1.3);line(c,i*size*.5,-size,i*size*.5,size,1.3)}c.restore();return;}
 if(cue.kind==='tracer'){
   for(let i=0;i<1+cue.variant;i++){
     const off=(i-cue.variant/2)*6,tail=Math.max(0,q-.29-i*.025);
     line(c,mix(from.x,to.x,tail)+Math.sin(angle)*off,mix(from.y,to.y,tail)-Math.cos(angle)*off,x+Math.sin(angle)*off,y-Math.cos(angle)*off,2.1);
   }return;
 }
 if(cue.kind==='wraith'||cue.kind==='rays'||cue.kind==='sigil'||cue.kind==='mind'||cue.kind==='focus'||cue.kind==='guard'||cue.kind==='heal'){
   const shift=Math.sin(q*Math.PI)*Math.min(48,to.r*.8);
   ellipse(c,x,y-shift,r*2+r*q*2,r*2,angle);sparkle(c,x,y-shift,r);return;
 }
 if(cue.kind==='slash'){
   c.lineWidth=3;c.beginPath();c.arc(x,y,r*3.5,angle-1.1,angle+1.1);c.stroke();return;
 }
 // Arcing explosive and flowing thermal / chemical particles.
 for(let i=0;i<8;i++){
   const h=Math.max(0,q-i*.035),spread=(random(cue.seed,i)-.5)*18;
   const arc=cue.kind==='blast'?Math.sin(h*Math.PI)*Math.min(55,to.r):0;
   c.globalAlpha=(1-i/9)*(1-p);
   circle(c,mix(from.x,to.x,h)+spread,mix(from.y,to.y,h)+spread*.6-arc,r*(1-i*.07),true);
 }
}
function impact(c:Ctx,cue:Cue,to:Point,p:number,small:boolean){
 const {x,y}=to, r=Math.min(92,Math.max(25,to.r))*(cue.area?1.12:1)*(small ? .58 : 1);
 const fade=Math.sin(Math.PI*limit(p))*.92, ease=1-Math.pow(1-limit(p),2);
 c.strokeStyle=cue.color;c.fillStyle=cue.color;c.shadowColor=cue.color;c.shadowBlur=10;c.globalAlpha=fade;c.lineWidth=cue.critical?3.5:2;
 switch(cue.kind){
   case 'ice':
     for(let i=0;i<8;i++){const a=i*TAU/8,rr=r*(.2+ease*.7);c.save();c.translate(x+Math.cos(a)*rr*.5,y+Math.sin(a)*rr*.5);c.rotate(a+Math.PI/2);c.beginPath();c.moveTo(0,-rr*.9);c.lineTo(rr*.13,0);c.lineTo(0,rr*.2);c.lineTo(-rr*.13,0);c.closePath();c.fill();c.restore()}ellipse(c,x,y,r*ease,r*.3*ease);break;
   case 'arcane':
     for(let i=0;i<3;i++){ellipse(c,x,y,r*(.28+ease*.62),r*(.15+ease*.3),p*4+i*TAU/3)}polygon(c,x,y,r*.43,6,p*3);break;
   case 'portal':case 'curse':
     ellipse(c,x,y+r*.25,r*(.44+ease*.47),r*.3);ellipse(c,x,y+r*.25,r*(.36+ease*.36),r*.22);
     for(let i=0;i<9;i++){let a=i*TAU/9+p;const px=x+Math.cos(a)*r*.64,py=y+Math.sin(a)*r*.35;polygon(c,px,py,r*.075,3,a);line(c,px,py-r*.3*ease,px,py)}circle(c,x,y,r*.2+ease*r*.45);break;
   case 'vines':
     for(let i=0;i<6;i++){let a=i*TAU/6;c.save();c.translate(x,y);c.rotate(a);c.beginPath();c.moveTo(0,0);c.bezierCurveTo(r*.4,r*.22,r*.32,-r*.12,r*(.55+ease*.35),0);c.stroke();ellipse(c,r*.45,r*.09,r*.12,r*.055,.7);c.restore()}break;
   case 'vortex':case 'wave':
     for(let i=0;i<5;i++){const r2=r*(.3+ease*.7)*(i+1)/5;c.globalAlpha=fade*(1-i*.1);c.beginPath();c.arc(x,y,r2,p*4+i*.5,p*4+i*.5+Math.PI*1.35);c.stroke()}break;
   case 'slash':
     for(let i=0;i<2+cue.variant;i++){
       const a=-1.1+i*.7+cue.variant*.21;const rr=r*(.48+i*.13);
       c.beginPath();c.arc(x,y,rr,a+ease*2.7,a+ease*2.7+1.25);c.stroke();
       line(c,x+Math.cos(a)*rr*.3,y+Math.sin(a)*rr*.3,x+Math.cos(a+ease)*rr,y+Math.sin(a+ease)*rr,3);
     }break;
   case 'thrust':case 'arrow':
     for(let i=0;i<4;i++){const a=i*TAU/4+cue.variant*.5;const len=r*(.25+ease*.58);line(c,x+Math.cos(a)*len*.27,y+Math.sin(a)*len*.27,x+Math.cos(a)*len,y+Math.sin(a)*len,2.2)}
     break;
   case 'dust':
     for(let i=0;i<9;i++){const a=i*TAU/9; c.globalAlpha=fade*.35;circle(c,x+Math.cos(a)*r*ease,y+Math.sin(a)*r*ease*.4,r*(.12+ease*.18),true)}
     break;
   case 'net':
     c.save();c.translate(x,y);c.rotate(.4);for(let i=-2;i<=2;i++){const d=r*i*.24;line(c,-r*.52,d,r*.52,d,1.4);line(c,d,-r*.52,d,r*.52,1.4)}c.restore();break;
   case 'sparks':
     for(let i=0;i<8;i++){const a=i*TAU/8+cue.variant*.2;const len=r*(.3+ease*.8);line(c,x+Math.cos(a)*len*.28,y+Math.sin(a)*len*.28,x+Math.cos(a)*len,y+Math.sin(a)*len,2.2)}circle(c,x,y,r*.2);break;
   case 'tracer':
     circle(c,x,y,r*(.1+ease*.83));line(c,x-r*.6,y,x+r*.6,y,1.5);line(c,x,y-r*.6,x,y+r*.6,1.5);break;
   case 'flame':
     for(let i=0;i<6;i++){const a=i*TAU/6+ease;const xx=x+Math.cos(a)*r*.35,yy=y+Math.sin(a)*r*.25;
       c.beginPath();c.moveTo(xx-r*.2,yy);c.quadraticCurveTo(xx-r*.28,yy-r*.3,xx+Math.sin(i+ease)*r*.17,yy-r*(.55+ease*.4));c.quadraticCurveTo(xx+r*.28,yy-r*.22,xx+r*.2,yy);c.fill()}
     break;
   case 'blood':
     // Abstract crimson energy, not gore.
     for(let i=0;i<5;i++){const a=i*TAU/5+ease*2;const rr=r*(.25+ease*.54);
       c.beginPath();c.arc(x+Math.cos(a)*rr*.3,y+Math.sin(a)*rr*.3,rr,a,a+1.6);c.stroke();
       circle(c,x+Math.cos(a)*rr,y+Math.sin(a)*rr,r*.065,true)
     }break;
   case 'shadow':
     for(let i=0;i<7;i++){const a=i*TAU/7+ease;const px=x+Math.cos(a)*r*.35,py=y+Math.sin(a)*r*.25;
       c.globalAlpha=fade*(.2+i*.055);circle(c,px,py-r*p*.4,r*(.2+ease*.27),true)
     }break;
   case 'wraith':
     for(let i=0;i<3;i++){c.globalAlpha=fade*(.7-i*.2);const off=r*.16*i;
       c.beginPath();c.moveTo(x-r*.55+off,y+r*.25);c.quadraticCurveTo(x-r*.42+off,y-r*.8,x+r*.02+off,y-r*.8);c.quadraticCurveTo(x+r*.50+off,y-r*.8,x+r*.52+off,y+r*.25);c.quadraticCurveTo(x,y+r*.55,x-r*.55+off,y+r*.25);c.stroke()
     }break;
   case 'sigil':
     circle(c,x,y,r*(.48+ease*.28));circle(c,x,y,r*(.35+ease*.17));polygon(c,x,y,r*.54,3,ease);polygon(c,x,y,r*.54,3,ease+Math.PI);
     for(let i=0;i<6;i++){const a=i*TAU/6;line(c,x+Math.cos(a)*r*.71,y+Math.sin(a)*r*.71,x+Math.cos(a)*r*.84,y+Math.sin(a)*r*.84)}break;
   case 'rays':
     for(let i=0;i<8;i++){const a=i*TAU/8;const rr=r*(.25+ease*.75);line(c,x+Math.cos(a)*rr*.23,y+Math.sin(a)*rr*.23,x+Math.cos(a)*rr,y+Math.sin(a)*rr,2.4)}
     circle(c,x,y,r*.45);sparkle(c,x,y,r*.19);break;
   case 'blast':
     for(let i=0;i<3;i++){c.globalAlpha=fade*(1-i*.22);circle(c,x,y,r*(.14+ease*(1.15-i*.24)))}
     polygon(c,x,y,r*(.22+ease*.7),8,p*2);break;
   case 'toxin':
     for(let i=0;i<9;i++){let a=TAU*i/9+ease;const rr=r*(.2+ease*.55);circle(c,x+Math.cos(a)*rr,y+Math.sin(a)*rr-r*p*.18,r*(.07+random(cue.seed,i)*.12));}
     break;
   case 'electric':
     polygon(c,x,y,r*(.4+ease*.6),6,p*1.6);
     for(let i=0;i<4;i++){const a=i*TAU/4+p*2;lightning(c,{x,y,r},{x:x+Math.cos(a)*r,y:y+Math.sin(a)*r,r},cue.seed+i,p)}
     break;
   case 'mind':
     for(let i=0;i<3;i++)ellipse(c,x,y,r*(.2+ease*.9+i*.12),r*(.14+ease*.55+i*.12),i*.8+ease);break;
   case 'focus':case 'drain':
     polygon(c,x,y,r*(.5+ease*.5),4,p*(cue.kind==='drain'?-2:2));
     for(let i=0;i<4;i++){let a=i*TAU/4;const rr=r*(.4+ease*.6);sparkle(c,x+Math.cos(a)*rr,y+Math.sin(a)*rr,r*.09)}break;
   case 'guard':
     c.lineWidth=3;polygon(c,x,y,r*(.62+ease*.25),6,Math.PI/6);polygon(c,x,y,r*(.48+ease*.19),6,Math.PI/6);
     c.globalAlpha=fade*.45;circle(c,x,y,r*(.65+ease*.45));break;
   case 'heal': case 'revive':
     ellipse(c,x,y,r*(.6+ease*.35),r*.33,p*Math.PI*2);
     c.lineWidth=5;line(c,x-r*.18,y,x+r*.18,y,5);line(c,x,y-r*.18,x,y+r*.18,5);
     if(cue.kind==='revive'){circle(c,x,y,r*(.22+ease*.95));polygon(c,x,y,r*.64,6,p*2)}
     break;
   case 'cleanse':
     circle(c,x,y,r*(.2+ease*.8));for(let i=0;i<4;i++){let a=i*Math.PI/2+ease; sparkle(c,x+Math.cos(a)*r*ease,y+Math.sin(a)*r*ease,r*.12)}break;
   case 'miss':
     c.lineWidth=2; c.setLineDash([6,5]);circle(c,x,y,r*(.45+ease*.4));c.setLineDash([]);break;
   case 'down':
     c.lineWidth=2;line(c,x-r*.35,y-r*.35,x+r*.35,y+r*.35,3);line(c,x+r*.35,y-r*.35,x-r*.35,y+r*.35,3);break;
 }
 // Stable per-ability particle pattern (no per-frame random jitter).
 c.shadowBlur=4;c.globalAlpha=fade*.88;
 if(!['miss','down'].includes(cue.kind))for(let i=0;i<cue.count*(small ? .4 : 1);i++){
   const a=random(cue.seed,i)*TAU+cue.variant*.45,d=(.25+random(cue.seed,i+61)*.9)*r*ease;
   const xx=x+Math.cos(a)*d, yy=y+Math.sin(a)*d-(cue.kind==='heal'||cue.kind==='flame'||cue.kind==='revive'?r*p*.35:0);
   const size=1.2+random(cue.seed,i+19)*2.8;
   if(cue.kind==='electric'||cue.kind==='tracer'||cue.kind==='slash')line(c,xx,yy,xx+Math.cos(a)*size*3,yy+Math.sin(a)*size*3,1.7);
   else if(cue.kind==='heal'||cue.kind==='cleanse'||cue.kind==='revive')sparkle(c,xx,yy,size);
   else circle(c,xx,yy,size*(1-p*.7),true)
 }
}

export function BattleEffects({playback,enabled}:{playback:Playback|null;enabled:boolean}){
 const ref=useRef<HTMLCanvasElement>(null);
 const [caption,Caption]=useState('');
 const [staticLabels,StaticLabels]=useState('');
 useEffect(()=>{
   Caption('');StaticLabels('');
   const canvas=ref.current,stage=canvas?.parentElement;
   if(!canvas||!stage||!playback)return;
   const ctx=canvas.getContext('2d'); if(!ctx)return;
   const cues=planEffects(playback.events,tr,getVfxPalette());
   const action=playback.events.find(x=>x.kind==='ability');
   const duration=Math.max(140,920/playback.speed);
   const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
   const special=playback.events.find(x=>x.kind==='boss_phase'||x.kind==='boss_mechanic'||x.kind==='synergy');
   const title=[action?.name?abilityName(action.name):'',special?.name?tr(special.name):''].filter(Boolean).join(' · ');
   Caption(title);
   if(!enabled||reduced){
     const result=cues.filter(c=>c.label).slice(0,5).map(c=>c.label).join(' · ');
     StaticLabels(result);
     const timer=window.setTimeout(()=>{Caption('');StaticLabels('')},duration);
     return()=>clearTimeout(timer);
   }
   let raf=0;let start:number|undefined;let w=0,h=0;
   const animations:Animation[]=[];
   const cards=new Map<string,HTMLElement>();
   stage.querySelectorAll<HTMLElement>('[data-combat-unit]').forEach(el=>cards.set(el.dataset.combatUnit!,el));
   const actor=action?.actor?cards.get(action.actor):undefined;
   if(actor?.animate)animations.push(actor.animate([
     {transform:'scale(1)'},{transform:'scale(1.075)',filter:'brightness(1.18)'},{transform:'scale(1)'}
   ],{duration:duration*.4,easing:'ease-in-out'}));
   for(const cue of cues.filter(c=>c.label&&c.label.startsWith('−')).slice(0,8)){
     const art=cards.get(cue.to);if(art?.animate)animations.push(art.animate([
       {transform:'translateX(0)'},{transform:'translateX(3px)',filter:'brightness(1.3)'},{transform:'translateX(-2px)'},{transform:'translateX(0)'}
     ],{delay:duration*cue.start,duration:Math.min(170,duration*.3),easing:'ease-out'}));
   }
   const frame=(now:number)=>{
     if(start===undefined)start=now;
     const progress=limit((now-start)/duration), rect=canvas.getBoundingClientRect();
     const dpr=Math.min(2,window.devicePixelRatio||1);
     if(w!==rect.width||h!==rect.height){w=rect.width;h=rect.height;canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)}
     ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
     const loc=new Map<string,Point>();cards.forEach((v,k)=>{const b=v.getBoundingClientRect();loc.set(k,{x:b.left+b.width/2-rect.left,y:b.top+b.height/2-rect.top,r:Math.min(b.width,b.height)/2})});
     for(const cue of cues){
       const to=loc.get(cue.to);if(!to||progress<cue.start||progress>cue.end)continue;
       const p=limit((progress-cue.start)/(cue.end-cue.start)),from=cue.from?loc.get(cue.from):undefined;
       ctx.save();
       if(from&&p<.47)travel(ctx,cue,from,cue.missed?{...to,y:to.y-to.r*.95}:to,p);
       if(!cue.missed&&(p>.2||!cue.primary||!from||from===to))impact(ctx,cue,to,limit((p-(cue.primary ? .23 : 0))/(cue.primary ? .77 : 1)),!cue.primary);
       ctx.restore();
     }
     // Labels above particles, staggered by confirmed outcome and anchored to each portrait.
     const rows=new Map<string,number>();
     for(const cue of cues.filter(c=>c.label)){
       const to=loc.get(cue.to),row=rows.get(cue.to)||0;rows.set(cue.to,row+1);
       if(!to||progress<cue.start||progress>cue.end)continue;
       const p=limit((progress-cue.start)/(cue.end-cue.start)),size=Math.max(11,Math.min(21,to.r*.34))*(cue.critical?1.15:1);
       ctx.save();ctx.globalAlpha=Math.min(1,p*8,(1-p)*4);ctx.font='800 '+size+'px system-ui, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';ctx.lineWidth=4;ctx.strokeStyle='#120e18';ctx.fillStyle=cue.label!.startsWith('−')?'#ffb2b7':cue.color;
       const y=Math.max(11,to.y-to.r*.35-p*to.r*.63+row*(size+2)),x=Math.min(w-25,Math.max(25,to.x));
       ctx.strokeText(cue.label!,x,y,Math.max(44,to.r*2.5));ctx.fillText(cue.label!,x,y,Math.max(44,to.r*2.5));ctx.restore();
     }
     if(progress<1)raf=requestAnimationFrame(frame);else{ctx.clearRect(0,0,w,h);Caption('')}
   };
   raf=requestAnimationFrame(frame);
   return()=>{cancelAnimationFrame(raf);animations.forEach(a=>a.cancel());ctx.clearRect(0,0,canvas.width,canvas.height)};
 },[playback,enabled]);
 return <>
   <canvas ref={ref} className="battle-vfx" aria-hidden="true" data-playing={caption&&enabled?'true':'false'}/>
   <div className={'battle-vfx-caption '+(caption||staticLabels?'visible':'')} role="status" aria-live="polite">
     {caption&&<strong>{caption}</strong>}{staticLabels&&<small>{staticLabels}</small>}
   </div>
 </>;
}
