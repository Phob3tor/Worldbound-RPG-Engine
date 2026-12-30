import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_COLLECTION_URL??'http://127.0.0.1:18095';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});page.setDefaultTimeout(45000);
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await(await fetch('/api/auth/me')).json()).id;const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return{status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw new Error('Timed out: '+JSON.stringify(r).slice(0,500))};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.getByLabel('Username').fill('v17-collection-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByLabel('Game mode').selectOption('sandbox');await button('Create account').click();await nav('Headquarters').waitFor();
 await button('Notifications').click();const panel=page.getByRole('dialog',{name:'Notifications'});await panel.waitFor();assert.equal(await panel.getByLabel('Claimable rewards').isChecked(),false);
 await panel.getByLabel('Claimable rewards').click();const reward=panel.locator('[data-notification-id^="reward:login:"]');await reward.waitFor();await reward.getByRole('button',{name:'Mark read'}).click();await reward.locator('button[aria-label="Mark read"]:disabled').waitFor();await reward.getByRole('button',{name:'Dismiss'}).click();await reward.waitFor({state:'detached'});await button('Close',panel).click();
 await nav('Collection').click();const gallery=page.locator('.collection-gallery');await gallery.waitFor();await gallery.locator('[data-collection-id]').first().waitFor();assert.equal(await gallery.locator('.collection-card.undiscovered').count(),18);
 await ok('/settings','PATCH',{comfy_mode:'mock'});await ok('/examples','POST',{});const rs=(await ok('/characters?sort=power&limit=5')).characters;const members=rs.map(r=>r.id);const start=await ok('/battles','POST',{mode:'arena',members,size:1,rank:1,level:1,seed:123,control:'auto'});const b=await ok('/battles/'+start.id+'/move','POST',{auto:true,steps:1000,revision:0});assert.equal(b.winner,'A');const item=b.rewards.loot[0];
 const gear=await waitFor(()=>ok('/gear/'+item.id),x=>x.generation.status==='complete');assert.ok(gear.image);await ok('/gear/'+item.id+'/dismantle','POST',{confirm:true,revision:0});
 await button('Refresh',gallery).click();await gallery.getByRole('button',{name:/Loot history/}).click();await gallery.getByLabel('Rarity').selectOption(String(item.rarity));await gallery.getByLabel('Source').selectOption('arena');
 const entry=gallery.locator('[data-loot-origin="'+item.id+'"]');await entry.waitFor();assert.equal(await entry.locator('img').count(),1);assert.match(await entry.innerText(),/Previously discovered/);await gallery.getByRole('button',{name:/Abilities/}).click();await gallery.getByLabel('Discovery state').selectOption('owned');await gallery.locator('.collection-card').first().waitFor();assert.ok(await gallery.locator('.collection-card').count()>0);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);console.log('PASS real Chromium: quiet notification opt-in/read/dismiss and collection navigation, undiscovered catalogue, actual generated salvage art, loot rarity/source filter and unlocked abilities, zero external requests');
}catch(e){await page.screenshot({path:'test-output/collection-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
