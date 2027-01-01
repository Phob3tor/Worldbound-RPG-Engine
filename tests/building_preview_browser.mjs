import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_BUILDING_URL??'http://127.0.0.1:18697';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});page.setDefaultTimeout(45000);
page.on('dialog',d=>d.accept());const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await (await fetch('/api/auth/me')).json()).id;const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(500)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.locator('.module-card-grid').waitFor();
 await page.locator('input[name=module_id][value="ashes-of-humanity"]').check();
 await page.getByLabel('Username',{exact:true}).fill('wb-building-preview');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.locator('nav').waitFor();
 assert.equal((await ok('/auth/me')).module_id,'ashes-of-humanity');
 await ok('/settings','PATCH',{comfy_mode:'mock'});
 await page.locator('nav').getByRole('button',{name:'Settings',exact:true}).click();
 const studio=page.locator('.generation-studio');await studio.getByRole('tab',{name:'Asset preview gallery',exact:true}).click();
 const gallery=studio.getByTestId('asset-preview-gallery');await gallery.waitFor();
 // Module-local terminology can rename the faction label; count inputs are ordered by category.
 const grid=gallery.locator('.preview-count-grid input[type=number]');
 await waitFor(()=>grid.count(),n=>n===9);
 for(const field of await grid.all())await field.fill('0');
 assert.match(await grid.last().getAttribute('aria-label'),/building/i);await grid.last().fill('1');await gallery.getByLabel('Optional fixed seed',{exact:true}).fill('29');
 await gallery.getByRole('button',{name:'Generate preview sample',exact:true}).click();
 const state=await waitFor(()=>ok('/asset-previews'),r=>r.items?.length===1&&r.items[0].status==='complete');
 const sample=state.items[0];assert.equal(sample.kind,'building');assert.ok(sample.key.startsWith('building:'));assert.match(sample.prompt,/SETTLEMENT BUILDING/);assert.ok(sample.image);
 const regular=await ok('/mission-backgrounds/buildings');assert.ok(!regular.assets[sample.key],'A preview must remain private until confirmed');
 const card=gallery.locator('[data-preview-id="'+sample.id+'"]');
 await card.getByRole('button',{name:'Approve preview',exact:true}).click();
 await waitFor(()=>ok('/asset-previews'),r=>r.items[0].decision==='accepted');
 await page.screenshot({path:'test-output/170/building-preview-gallery.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS Ashes Chromium: building count, real queue mock, private review, approval, no network requests.');
}finally{await browser.close()}
