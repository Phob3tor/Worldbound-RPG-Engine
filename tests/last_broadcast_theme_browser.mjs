import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_BROADCAST_THEME_URL??'http://127.0.0.1:18139';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1600,height:1000}});page.setDefaultTimeout(90000);
const errors=[];page.on('pageerror',e=>errors.push(e.message));
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
async function register(name){
 const r=await page.evaluate(async(name)=>{const res=await fetch('/api/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:name,password:'theme-test-password-123',module_id:'last_broadcast',game_mode:'progression',language:'en'})});return {status:res.status,body:await res.json()}},name);
 assert.ok(r.status<400,JSON.stringify(r));await page.reload({waitUntil:'domcontentloaded'});await page.locator('nav').waitFor();
}
const audit=async selectors=>page.evaluate(selectors=>{
 const rgb=s=>s.match(/rgba?\(([^)]+)\)/)?.[1].split(',').map(Number);
 const luminance=c=>c.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
 const contrast=(a,b)=>(Math.max(luminance(a),luminance(b))+.05)/(Math.min(luminance(a),luminance(b))+.05);
 function surface(el){for(let cur=el;cur;cur=cur.parentElement){let s=getComputedStyle(cur);let g=rgb(s.backgroundImage),b=rgb(s.backgroundColor);if(g&&(!g[3]||g[3]===1)&&s.backgroundImage.startsWith('linear-gradient'))return g;if(b&&(b.length===3||b[3]>.95))return b;}return [16,26,43];}
 return selectors.flatMap(sel=>Array.from(document.querySelectorAll(sel)).filter(el=>el.getBoundingClientRect().width>0&&el.getBoundingClientRect().height>0).map(el=>{let fg=rgb(getComputedStyle(el).color),bg=surface(el);return {sel,text:el.innerText?.trim().slice(0,100),fg,bg,ratio:Math.round(contrast(fg,bg)*100)/100};}));
},selectors);
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});
 await register('broadcast-theme-a');
 assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),null);
 await nav('Production Contracts').click();
 await page.locator('.contract-login-day').first().waitFor();
 const checks=await audit(['nav button:not(.active)','.app aside>button','.workspace header','.contract-hero p','.contract-login p','.contract-login small','.contract-login-day>b','.contract-card h3','.contract-card p','.contract-card>small','.contract-progress-label','.contract-reward','.contract-page button:not(:disabled)','.contract-page p','.contract-period>small']);
 console.log('Contract/navigation checks',checks.length,'min',Math.min(...checks.map(x=>x.ratio)));
 assert(checks.length>=35);assert(checks.every(c=>c.ratio>=4.5),JSON.stringify(checks.filter(c=>c.ratio<4.5)));
 await page.screenshot({path:'test-output/last-broadcast-theme-contracts.png',fullPage:false});
 for(const name of ["Broadcast Station","Casting Call","Cast Archive","Broadcast Schedule","Props Department","Settings"]){
  await nav(name).click();await page.waitForTimeout(500);
  assert(await page.locator('main h1').first().isVisible(),name);
  const results=await audit(['main h1','main h2','main p','main label','main .muted']);
  console.log(name,results.length,'low contrast',JSON.stringify(results.filter(c=>c.ratio<4.5).slice(0,10)));
  assert(results.every(c=>c.ratio>=4.5),name+': '+JSON.stringify(results.filter(c=>c.ratio<4.5).slice(0,10)));
 }
 const toggle=page.getByRole('checkbox',{name:'Subtle CRT frame accents'});
 await toggle.waitFor();assert(!await toggle.isChecked());
 await toggle.check();assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),'on');
 await nav('Production Contracts').click();
 assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),'on');
 const after=await audit(['nav button:not(.active)','.contract-hero p','.contract-login-day>b','.contract-card h3','.contract-card p','.contract-reward']);
 assert(after.every(c=>c.ratio>=4.5));
 await page.reload({waitUntil:'domcontentloaded'});await page.locator('nav').waitFor();
 assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),'on');
 await nav('Settings').click();assert(await toggle.isChecked());
 await toggle.uncheck();assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),null);
 await toggle.check();
 await page.getByRole('button',{name:'Sign out',exact:true}).click();
 await page.getByLabel('Username').waitFor();
 assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),null);
 await register('broadcast-theme-b');
 assert.equal(await page.locator('html').getAttribute('data-crt-bezel'),null);
 await nav('Production Contracts').click();await page.locator('.contract-login-day').first().waitFor();
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);
 await page.screenshot({path:'test-output/last-broadcast-theme-mobile.png',fullPage:false});
 let width=await page.evaluate(()=>({w:innerWidth,s:document.documentElement.scrollWidth}));
 assert(width.s<=width.w+3,JSON.stringify(width));
 assert.deepEqual(errors,[]);
 console.log('PASS actual account contract page and six views, default-off account-scoped static CRT toggle, reload/two-account isolation and narrow viewport.');
} finally {await browser.close()}
