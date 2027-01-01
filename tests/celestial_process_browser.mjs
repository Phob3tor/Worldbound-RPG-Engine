import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL??'http://127.0.0.1:18735';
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
const action=async(name)=>{const response=page.waitForResponse(r=>r.url().includes('/move')&&r.request().method()==='POST'&&r.ok());await page.locator('.battle-ability').filter({hasText:name}).first().click();return (await response).json()};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.getByLabel('Username').waitFor();
 if(await page.getByRole('button',{name:'Create an account',exact:true}).isVisible())await page.getByRole('button',{name:'Create an account',exact:true}).click();
 await page.locator('input[name=module_id][value="celestial-bureaucracy"]').check();
 await page.getByLabel('Username').fill('celestial-process-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await page.getByRole('button',{name:'Create account',exact:true}).click();await page.locator('nav').waitFor();
 let ids=[];for(const [i,cl] of ['clerk','stamp_master','process_optimizer','reaper'].entries()){
  const x=await ok('/characters','POST',{seed:991+i,overrides:{rank:4,archetype:cl}});ids.push(x.id);await ok('/characters/'+x.id,'PATCH',{level:35});
 }
 let b=await ok('/battles','POST',{members:ids.slice(0,3),opponents:[ids[3]],mode:'roster',control:'both'});
 while(b.active.startsWith('B'))b=await ok('/battles/'+b.id+'/move','POST',{ability:'wait',target:b.active,revision:b.revision??0});
 await nav('Interdepartmental Disputes').click();
 await page.locator('.history-row').filter({hasText:'roster'}).first().getByRole('button',{name:'Resume'}).click();
 const pane=page.getByTestId('process-banner');await pane.waitFor();
 assert.equal(await pane.locator('progress[aria-label="Team Paperwork"]').count(),2);
 assert.ok(await page.getByTestId('process-unit').count()>=3);
 b=await action('File basic application');await page.getByTestId('application-card').first().waitFor();
 assert.equal(b.processes.queue[0].state,'processing');await page.getByText('Closing Documentation',{exact:true}).first().waitFor();
 while(b.active.startsWith('B'))b=await action('Wait');
 b=await action('Expedite application');
 assert.ok(b.processes.queue[0].expedited>0);
 await page.screenshot({path:'test-output/celestial-application-browser.png'});
 await page.getByRole('button',{name:'Back to battle setup',exact:true}).click();
 let n=await ok('/battles','POST',{members:ids.slice(0,2),opponents:[ids[3]],mode:'negotiation',control:'both'});
 while(n.active.startsWith('B'))n=await ok('/battles/'+n.id+'/move','POST',{ability:'negotiation_argument',revision:n.revision??0});
 // Refresh the battle history via selecting another page then back.
 await nav('Personnel Records').click();await nav('Interdepartmental Disputes').click();
 await page.locator('.history-row').filter({hasText:'negotiation'}).first().getByRole('button',{name:'Resume'}).click();
 await page.getByTestId('operation-banner').waitFor();await page.getByTestId('process-banner').waitFor();
 assert.equal(await page.locator('.battle-stage .meter.hp').count(),0);
 n=await action('File basic application');assert.equal(n.processes.queue[0].state,'processing');
 await page.screenshot({path:'test-output/celestial-negotiation-process-browser.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: application panel, team/signed gauges, actual filing and expedite progress, resumed administrative negotiation with real pending form and no HP display; no JS errors or external requests.');
}catch(e){console.error(errors,external);await page.screenshot({path:'test-output/celestial-process-browser-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
