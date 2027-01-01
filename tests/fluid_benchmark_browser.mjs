/** Reproducible browser measurements on actual synthetic load profiles. */
import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import fs from 'node:fs';
import {performance} from 'node:perf_hooks';
const url=process.env.WB_BROWSER_URL??'http://127.0.0.1:18729';
const out=process.env.WB_BENCH_OUTPUT??'fluid-browser.json';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const report={profiles:{},description:'Click-to-first-result-visible via production UI; one run per profile/cache state, includes API requests and render. Placeholder JPEG.'};
try{
 for(const n of (process.env.WB_BENCH_SIZES??'50,500,5000,10000').split(',')){
 const p=await browser.newPage({viewport:{width:1500,height:1000}});p.setDefaultTimeout(180000);const errors=[];const network=[];p.on('pageerror',e=>errors.push(e.message));p.on('response',r=>{if(r.url().includes('/api/'))network.push({path:new URL(r.url()).pathname,status:r.status()})});
 try{
 await p.goto(url);await p.getByLabel('Username',{exact:true}).fill('fluidbench-'+n);await p.getByLabel('Password',{exact:true}).fill('synthetic-bench-password');await p.getByRole('button',{name:'Sign in',exact:true}).click();await p.locator('nav').waitFor();
 const d={};const snap=async(name,t)=>{await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));d[name]={ms:Math.round(performance.now()-t),dom_nodes:await p.locator('*').count(),cards:await p.locator('.character-card,.gear-card').count(),api_requests:network.length};};
 let t=performance.now();await p.locator('nav').getByRole('button',{name:'Roster',exact:true}).click();await p.locator('.character-card').first().waitFor();await snap('roster',t);
 t=performance.now();await p.locator('.character-card').first().click();await p.locator('.modal').waitFor();await snap('detail',t);await p.locator('.modal').getByRole('button',{name:'Close',exact:true}).first().click();
 t=performance.now();await p.getByLabel('Search',{exact:true}).fill('Alias 00000');await p.locator('.character-card').filter({hasText:'Bench 00000'}).waitFor();await snap('roster_search',t);
 t=performance.now();const inventory=p.locator('nav').getByRole('button',{name:/^(Inventory|Equipment|Gear)$/});await inventory.first().click();await p.locator('.gear-card').first().waitFor();await snap('inventory',t);
 t=performance.now();await p.getByLabel('Search equipment',{exact:true}).fill('Bench gear 00000');await p.locator('.gear-card').filter({hasText:'Bench gear 00000'}).waitFor();await snap('inventory_search',t);
 d.errors=errors;d.requests=network;report.profiles[n]=d;fs.writeFileSync(out,JSON.stringify(report,null,2));console.log('PASS browser',n,JSON.stringify(d));
 }finally{await p.close();}
 }
}finally{await browser.close()}
