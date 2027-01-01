import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_CARNIVAL_URL??'http://127.0.0.1:18118';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(90000);
const errors=[];const external=[];let profileId='';page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url())&&!r.url().startsWith(url))external.push(r.url())});page.on('dialog',d=>d.accept());
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body,profileId})=>{const h=profileId?{'X-UD-Profile':profileId}:{};if(body!==undefined)h['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body,profileId});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
try{
 await page.goto(url,{waitUntil:'domcontentloaded'});
 await page.locator('.module-card-grid').waitFor();
 await page.locator('input[name=module_id][value="carnival_of_shadows"]').check();
 await page.getByLabel('Username',{exact:true}).fill('wb-carnival-'+Date.now());
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.locator('nav').waitFor();
 const a=await ok('/auth/me');profileId=a.id;assert.equal(a.module_id,'carnival_of_shadows');
 const label=k=>a.module?.terminology?.en?.[k]??a.module?.locales?.en?.[k]??k;
 const nav=async k=>{await page.locator('nav').getByRole('button',{name:label(k),exact:true}).first().click();await page.waitForTimeout(500)};
 const d=await ok('/content');assert.equal(d.classes.length,30);
 const c=await ok('/characters','POST',{seed:771,overrides:{archetype:'ringmaster',rank:4,faction_id:'humans'}});
 const other=await ok('/characters','POST',{seed:772,overrides:{archetype:'marionette_performer',rank:3,faction_id:'living_marionettes'}});
 assert.notEqual(c.name,other.name);
 await nav('Roster');await page.locator('.character-card').filter({hasText:c.name}).click();
 await page.locator('.modal').waitFor();
 assert.ok((await page.locator('.modal').innerText()).includes(c.name));
 await page.getByTestId('carnival-identity').waitFor();
 assert.ok((await page.getByTestId('carnival-identity').innerText()).includes(c.carnival_dossier.stage_identity));
 await page.locator('.modal').getByRole('button',{name:'Close',exact:true}).first().click();
 await nav('Grand Performances');await page.waitForTimeout(500);
 await nav('Global Expeditions');await page.waitForTimeout(500);
 await nav('Museum');await page.waitForTimeout(500);
 await nav('Discovery Journal');await page.waitForTimeout(500);
 await nav('Settings');await page.getByTestId('art-rule-manager').waitFor();
 await page.setViewportSize({width:390,height:844});
 for(const k of ['Roster','Grand Performances','Global Expeditions','Museum','Discovery Journal','Settings']){
   await nav(k);const w=await page.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth}));
   if(w.document>w.viewport+3){ console.error('Overflow',k,await page.evaluate(()=>[...document.querySelectorAll('main *')].map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',right:Math.round(e.getBoundingClientRect().right),scroll:e.scrollWidth,width:e.clientWidth,text:e.textContent?.trim().slice(0,55)})).filter(e=>e.right>innerWidth+3).slice(0,20))); }
   assert.ok(w.document<=w.viewport+3,k+': '+JSON.stringify(w));
 }
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: world selection, original roster, performances, grand tours, cabinet, journal, settings and mobile layout; no external HTTP requests');
} catch(e){console.error(errors);console.error((await page.locator('body').innerText()).slice(0,4500));throw e} finally{await browser.close()}
