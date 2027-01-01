import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_TIDES_URL??'http://127.0.0.1:18127';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1600,height:1000}});page.setDefaultTimeout(45000);
const errors=[];page.on('pageerror',e=>errors.push(e.message));
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});
 const r=await page.evaluate(async()=>{const res=await fetch('/api/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'tides-theme',password:'test-password-123',module_id:'tides-of-fortune',game_mode:'progression',language:'en'})});return {status:res.status,body:await res.json()}});assert.ok(r.status<400,JSON.stringify(r));
 await page.reload({waitUntil:'domcontentloaded'});
 await page.locator('nav').waitFor();
 const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
 await nav('Letters of Marque').click();
 await page.locator('.contract-login-day').first().waitFor();
 const audit=async selectors=>page.evaluate(selectors=>{
  const rgb=s=>s.match(/rgba?\(([^)]+)\)/)?.[1].split(',').map(Number);
  const luminance=c=>c.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
  const contrast=(a,b)=>(Math.max(luminance(a),luminance(b))+.05)/(Math.min(luminance(a),luminance(b))+.05);
  function surface(el){for(let cur=el;cur;cur=cur.parentElement){let s=getComputedStyle(cur);let g=rgb(s.backgroundImage),b=rgb(s.backgroundColor);if(g&&(!g[3]||g[3]===1)&&s.backgroundImage.startsWith('linear-gradient'))return g;if(b&&(b.length===3||b[3]>.95))return b;}return rgb(getComputedStyle(document.documentElement).getPropertyValue('--wb-bg'))||[16,33,48];}
  return selectors.flatMap(sel=>Array.from(document.querySelectorAll(sel)).filter(el=>el.getBoundingClientRect().width>0&&el.getBoundingClientRect().height>0).map(el=>{let fg=rgb(getComputedStyle(el).color),bg=surface(el);return {sel,text:el.innerText?.trim().slice(0,100),fg,bg,ratio:Math.round(contrast(fg,bg)*100)/100};}));
 },selectors);
 const checks=await audit(['nav button:not(.active)','.app aside>button','.workspace header','.contract-hero p','.contract-login p','.contract-login small','.contract-login-day>b','.contract-card h3','.contract-card p','.contract-card>small','.contract-progress-label','.contract-reward','.contract-page button:not(:disabled)','.contract-page p','.contract-period>small']);
 console.log('Contract/navigation checks',checks.length,'min',Math.min(...checks.map(x=>x.ratio)));
 console.log(JSON.stringify(checks.filter(c=>c.ratio<4.5),null,2));
 assert(checks.length>=35);assert(checks.every(c=>c.ratio>=4.5),JSON.stringify(checks.filter(c=>c.ratio<4.5)));
 await page.screenshot({path:'test-output/tides-theme-contracts.png',fullPage:false});
 for(const name of ["Captain's Quarters","Sign the Articles","Crew Manifest","Voyages","Cargo Hold","Settings"]){
  await nav(name).click();await page.waitForTimeout(500);
  assert(await page.locator('main h1').first().isVisible(),name);
  const results=await audit(['main h1','main h2','main p','main label','main .muted']);
  console.log(name,results.length,'low contrast',JSON.stringify(results.filter(c=>c.ratio<4.5).slice(0,10)));
  assert(results.every(c=>c.ratio>=4.5),name+': '+JSON.stringify(results.filter(c=>c.ratio<4.5)));
 }
 await nav('Letters of Marque').click();await page.locator('.contract-login-day').first().waitFor();
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);
 await page.screenshot({path:'test-output/tides-theme-mobile.png',fullPage:false});
 assert.deepEqual(errors,[]);
 console.log('PASS Tides theme actual account and contract page on desktop/mobile');
}finally{await browser.close()}
