import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_FARMING_URL??'http://127.0.0.1:18087';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:')&&r.url()!=='about:blank')external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{
 const profile=(await (await fetch('/api/auth/me')).json()).id;
 const headers={'X-UD-Profile':profile};
 if(body!==undefined)headers['Content-Type']='application/json';
 const response=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});
 return {status:response.status,body:await response.json()};
},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
const action=async(path,act,method='POST')=>{
 const pending=page.waitForResponse(r=>new URL(r.url()).pathname===('/api'+path)&&r.request().method()===method);
 await act();const r=await pending;if(!r.ok())throw Error(method+' '+path+' '+await r.text());return r.json();
};
const requestGet=async path=>{const r=await page.request.get(url+'/api'+path);assert.ok(r.ok(),await r.text());return r.json()};
const until=async(fn,test,timeout=60000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await new Promise(resolve=>setTimeout(resolve,300))}throw Error('Timed out: '+JSON.stringify(r).slice(0,800))};
const farmPanel=()=>page.locator('.farming-panel');
const selectTeam=async(roster)=>{
 const picker=page.locator('.team-picker').first();await picker.locator('.member-picker[aria-busy=false]').waitFor();
 for(const c of roster)await picker.locator('.character-card').filter({hasText:c.name}).click();
};
async function enterFirst(roster){
 await nav('Campaign').click();await button('Enter mission').first().click();await selectTeam(roster);
}
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('farming-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await button('Create account').click();await nav('Headquarters').waitFor();
 await nav('Settings').click();
 await page.locator('select').filter({has:page.locator('option[value="mock"]')}).selectOption('mock');
 await action('/settings',()=>button('Save settings').click(),'PATCH');
 const roster=[];
 for(const [i,archetype] of ['marksman','brawler','hacker'].entries()){
  const c=await ok('/characters','POST',{seed:100+i,overrides:{rank:6,archetype},
   identity:{first_name:'Farmer',last_name:archetype,biography:'Fixture biography.',personality:'Kind',motivation:'Test'}});
  roster.push(await ok('/characters/'+c.id,'PATCH',{level:100}));
 }
 await enterFirst(roster);
 await farmPanel().getByText('Clear this campaign mission once before auto-farming',{exact:true}).waitFor();
 assert.equal(await farmPanel().getByRole('button',{name:'Start auto-farm',exact:true}).count(),0);
 const fresh=await action('/battles',()=>button('Start battle').click());
 await action('/battles/'+fresh.id+'/move',()=>button('Instant').click());
 await page.getByRole('heading',{name:'Team A victorious',exact:true}).waitFor();
 await button('Back to battle setup').click();
 await farmPanel().getByLabel('Repeat battles',{exact:true}).fill('8');
 const before=await ok('/auth/me'),oldGear=(await ok('/gear')).total;
 const batch=await action('/farming',()=>button('Start auto-farm',farmPanel()).click());
 assert.equal(batch.count,8);assert.equal(batch.completed,0);
 // No app page remains open while the worker advances. A same-origin API read
 // through the browser context checks persistence, without driving any battle.
 await page.goto('about:blank');
 const finished=await until(()=>requestGet('/farming/'+batch.id),x=>x.status==='complete');
 assert.equal(finished.completed,8);assert.equal(finished.rewards.wins,8);
 assert.equal(finished.history.length,8);assert.equal(finished.rewards.loot_count,8);
 assert.equal((await requestGet('/gear')).total,oldGear+8);
 const after=await requestGet('/auth/me');
 assert.equal(after.points,before.points+finished.rewards.promotion);
 assert.equal(after.training,before.training+finished.rewards.training);
 const report=await requestGet('/battles/'+finished.history[0].battle_id);
 assert.equal(report.rewards.promotion,finished.history[0].promotion);
 assert.equal(report.farm_id,batch.id);
 await page.goto(url,{waitUntil:'networkidle'});
 await nav('Campaign').click();
 const restored=farmPanel().locator('[data-farm-result-id="'+batch.id+'"]');
 await restored.waitFor();await restored.locator('summary').first().click();
 await restored.getByText('8 / 8 battles',{exact:true}).waitFor();
 assert.equal((await ok('/gear')).total,oldGear+8);
 console.log('PASS first-clear unlock, eight real auto-farm battles while app page closed, persisted loot and reward totals, battle reports and map history');
 // Stop after a matching gear rarity.
 await button('Enter mission').first().click();await selectTeam(roster);
 await farmPanel().getByLabel('Repeat battles',{exact:true}).fill('10');
 await farmPanel().getByLabel('Stop on gear rarity',{exact:true}).selectOption('1');
 const lootBatch=await action('/farming',()=>button('Start auto-farm',farmPanel()).click());
 const lootStop=await until(()=>ok('/farming/'+lootBatch.id),x=>x.status==='stopped');
 assert.equal(lootStop.stop_reason,'loot');assert.equal(lootStop.completed,1);
 await farmPanel().locator('[data-farm-result-id="'+lootBatch.id+'"]').waitFor();
 // Explicit cancellation and reservation conflict while a longer farm runs.
 await farmPanel().getByLabel('Repeat battles',{exact:true}).fill('100');
 await farmPanel().getByLabel('Stop on gear rarity',{exact:true}).selectOption('0');
 const running=await action('/farming',()=>button('Start auto-farm',farmPanel()).click());
 assert.equal((await api('/battles','POST',{mode:'arena',members:[roster[0].id]})).status,409);
 assert.equal((await api('/expeditions','POST',{route:'courier',members:[roster[0].id]})).status,409);
 const active=farmPanel().locator('.farm-active[data-farm-id="'+running.id+'"]');
 page.once('dialog',d=>d.accept());
 const cancelled=await action('/farming/'+running.id+'/cancel',()=>button('Cancel auto-farm',active).click());
 assert.equal(cancelled.status,'cancelled');assert.ok(cancelled.completed<100);
 const snapshot=await ok('/farming/'+running.id);
 await page.reload({waitUntil:'networkidle'});
 await nav('Campaign').click();
 await farmPanel().locator('[data-farm-result-id="'+running.id+'"]').waitFor();
 assert.deepEqual(await ok('/farming/'+running.id),snapshot);
 console.log('PASS gear-rarity stop, battle/expedition reservations, user cancellation and no post-cancellation progress after reload');
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS no uncaught browser errors or external browser requests');
}catch(e){
 console.error(e,{errors,external});await page.screenshot({path:'test-output/farming-browser-failure.png',fullPage:true}).catch(()=>{});throw e;
}finally{await browser.close()}
