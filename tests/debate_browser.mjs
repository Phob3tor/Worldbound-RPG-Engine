import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL??'http://127.0.0.1:18743';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(180000);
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
 await page.locator('input[name=module_id][value="the-grand-debate"]').check();
 await page.getByLabel('Username').fill('grand-debate-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await page.getByRole('button',{name:'Create account',exact:true}).click();await page.locator('nav').waitFor();
 let ids=[];for(const [i,cl] of ['logician','teacher','skeptic','orator'].entries()){
  const x=await ok('/characters','POST',{seed:991+i,overrides:{rank:4,archetype:cl}});ids.push(x.id);
 }
 let b=await ok('/battles','POST',{members:ids.slice(0,2),opponents:ids.slice(2),mode:'roster',control:'both'});
 while(b.active.startsWith('B'))b=await ok('/battles/'+b.id+'/move','POST',{ability:'wait',revision:b.revision??0});
 await nav('The Agora').click();
 await page.locator('.history-row').filter({hasText:'roster'}).first().getByRole('button',{name:'Resume'}).click();
 const pane=page.getByTestId('debate-banner');await pane.waitFor();
 assert.equal(await pane.locator('progress[aria-label="Audience Influence"]').count(),2);
 assert.equal(await pane.locator('progress[aria-label="Shared Understanding"]').count(),1);
 assert.ok(await page.locator('.battle-stage').getByText(/Resolve/).count()>=3);
 b=await action('State thesis:');assert.ok(b.debate.sides.A.chain);
 await page.getByTestId('argument-chain').first().waitFor();
 while(b.active.startsWith('B'))b=await action('Wait');
 b=await action('Conclude without evidence');assert.equal(b.debate.sides.A.chain.flaw.id,'unsupported_assumption');
 await page.locator('.debate-flaw').getByText('Unsupported Assumption',{exact:true}).waitFor();
 while(b.active.startsWith('A'))b=await action('Wait');
 b=await action('Examine argument');assert.equal(b.debate.sides.B.identified,1);
 assert.equal(await page.locator('.battle-stage canvas').count(),0);
 await page.screenshot({path:'test-output/grand-debate-flaw-browser.png'});
 while(b.active.startsWith('B'))b=await action('Wait');
 b=await action('Acknowledge correction');assert.equal(b.debate.sides.A.corrected,1);
 assert.equal(await page.locator('.debate-flaw').count(),0);await page.screenshot({path:'test-output/grand-debate-chain-browser.png'});
 await page.getByRole('button',{name:/Back to .*setup/i}).click();
 let d=await ok('/battles','POST',{members:ids.slice(0,1),opponents:ids.slice(2,3),mode:'negotiation',control:'both'});
 await nav('Circle of Thinkers').click();await nav('The Agora').click();
 await page.locator('.history-row').filter({hasText:'negotiation'}).first().getByRole('button',{name:'Resume'}).click();
 await page.getByTestId('debate-banner').getByText('Philosophical Dialogue',{exact:true}).waitFor();
 assert.equal(await page.locator('.fighter').count(),2);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS actual Chromium: separate shared and audience gauges, Resolve terminology, real chain actions, actual deterministic unsupported claim identified and corrected, no violent canvas, 1v1 Philosophical Dialogue, zero JS errors/external requests.');
}catch(e){console.error(errors,external);await page.screenshot({path:'test-output/grand-debate-browser-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
