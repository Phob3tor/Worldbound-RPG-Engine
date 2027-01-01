import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL??'http://127.0.0.1:18725';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(120000);
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{
 const profile=(await(await fetch('/api/auth/me')).json()).id;
 const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';
 const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()};
},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').waitFor();
 if(await page.getByRole('button',{name:'Create an account',exact:true}).isVisible())await page.getByRole('button',{name:'Create an account',exact:true}).click();
 await page.locator('input[name=module_id][value="midnight-society"]').check();
 await page.getByLabel('Username').fill('midnight-operation-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await page.getByRole('button',{name:'Create account',exact:true}).click();await page.locator('nav').waitFor();
 let ids=[];for(const [i,cl] of ['intelligence_analyst','diplomat','marksman'].entries()){
  const x=await ok('/characters','POST',{seed:991+i,overrides:{rank:4,archetype:cl}});ids.push(x.id);await ok('/characters/'+x.id,'PATCH',{level:35});
 }
 await nav('Tactical Assessment').click();
 await page.getByLabel('Mode',{exact:true}).selectOption('negotiation');
 const picker=page.locator('.team-picker').first();await picker.locator('.character-card').first().waitFor();
 await picker.locator('.character-card').first().click();await picker.locator('.character-card').nth(1).click();
 const starting=page.waitForResponse(r=>r.url().endsWith('/api/battles')&&r.request().method()==='POST'&&r.ok());
 await page.getByRole('button',{name:'Start battle',exact:true}).click();const b=await(await starting).json();
 assert.equal(b.mode,'negotiation');assert.ok(b.operation.negotiation);
 const banner=page.getByTestId('operation-banner');await banner.waitFor();assert.equal(await page.locator('.battle-stage .meter.hp').count(),0);
 assert.equal(await banner.locator('progress[aria-label="Persuasion"]').count(),2);
 await page.getByRole('button',{name:'Instant',exact:true}).click();await page.getByText('BATTLE REPORT',{exact:true}).waitFor();
 await page.screenshot({path:'test-output/midnight-negotiation-browser.png'});
 // Reach an actual paid reveal via real server API, then resume this battle
 // through the browser's normal history entry and view the dossier.
 let r=await ok('/battles','POST',{members:[ids[0]],opponents:[ids[2]],mode:'roster',control:'both'});
 while(r.active.startsWith('B'))r=await ok('/battles/'+r.id+'/move','POST',{ability:'wait',target:r.active,revision:r.revision??0});
 r=await ok('/battles/'+r.id+'/move','POST',{ability:'operation_analyze',revision:r.revision??0});
 while(r.active.startsWith('B'))r=await ok('/battles/'+r.id+'/move','POST',{ability:'wait',target:r.active,revision:r.revision??0});
 r=await ok('/battles/'+r.id+'/move','POST',{ability:'operation_reveal_resistance',target:'B0',revision:r.revision??0});
 assert.ok(r.operation.sides.A.revealed.B0.resistances);
 await page.getByRole('button',{name:'Back to battle setup',exact:true}).click();
 // History first is latest created battle.
 await page.locator('.history-row').filter({hasText:'roster'}).first().getByRole('button',{name:'Resume'}).click();
 await page.getByTestId('operation-banner').waitFor();
 await page.getByText('Verified enemy information',{exact:true}).first().click();
 await page.getByText('Revealed resistances',{exact:true}).waitFor();
 await page.screenshot({path:'test-output/midnight-intel-browser.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: negotiation mode selector and no HP display, team gauges and real result; resumed paid Intel reveal displays actual resistance fields; no JS errors or external requests.');
}catch(e){console.error(errors,external);await page.screenshot({path:'test-output/midnight-combat-browser-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
