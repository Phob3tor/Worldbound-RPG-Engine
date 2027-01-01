import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL??'http://127.0.0.1:18753';
const world='embers_of_resistance';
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
const action=async(name)=>{const response=page.waitForResponse(r=>r.url().includes('/move')&&r.request().method()==='POST'&&r.ok()&&!!r.request().postDataJSON().ability);await page.locator('.battle-ability').filter({hasText:name}).first().click();return (await response).json()};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.getByLabel('Username').waitFor();
 if(await page.getByRole('button',{name:'Create an account',exact:true}).isVisible())await page.getByRole('button',{name:'Create an account',exact:true}).click();
 await page.locator('input[name=module_id][value="'+world+'"]').check();
 await page.getByLabel('Username').fill('embers-support-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await page.getByRole('button',{name:'Create account',exact:true}).click();await page.locator('nav').waitFor();
 let ids=[];for(const [i,cl] of ['field_medic','teacher','radio_operator','humanitarian'].entries()){
  const x=await ok('/characters','POST',{seed:991+i,overrides:{rank:3,archetype:cl}});ids.push(x.id);
 }
 let b=await ok('/battles','POST',{members:ids.slice(0,2),opponents:ids.slice(2),mode:'roster',control:'both'});
 while(b.active.startsWith('B'))b=await ok('/battles/'+b.id+'/move','POST',{ability:'wait',revision:b.revision??0});
 await nav('Tactical Exercises').click();await page.locator('.history-row').filter({hasText:'roster'}).first().getByRole('button',{name:'Resume'}).click();
 const pane=page.getByTestId('team-support-banner');await pane.waitFor();
 assert.equal(await pane.locator('.support-gauge.coordination progress').count(),2);assert.equal(await pane.locator('.support-gauge.supplies progress').count(),2);assert.equal(await page.getByTestId('morale-unit').count(),4);
 b=await action('Coordinate support');assert.ok(b.team_support.sides.A.coordination>=2);await pane.scrollIntoViewIfNeeded();await page.screenshot({path:'test-output/embers-morale-browser.png'});
 await page.getByRole('button',{name:/Back to .*setup/i}).click();
 await ok('/battles/'+b.id+'/abandon','POST',{});
 let d=await ok('/campaign');const m=d.chapters.flatMap(x=>x.missions).find(x=>x.unlocked&&x.conditions?.humanitarian);
 let n=await ok('/battles','POST',{members:ids.slice(0,2),mode:'campaign',mission:m.id,control:'A'});
 while(n.active.startsWith('B'))n=await ok('/battles/'+n.id+'/move','POST',{auto:true,steps:1,revision:n.revision??0});
 await nav('Personnel Archive').click();await nav('Tactical Exercises').click();
 await page.locator('.history-row').filter({hasText:'campaign'}).first().getByRole('button',{name:'Resume'}).click();
 await page.getByTestId('team-support-banner').getByText('One-time humanitarian contribution',{exact:true}).waitFor();await page.getByTestId('operation-banner').waitFor();
 assert.equal(await page.locator('.battle-stage .meter.hp').count(),0);
 n=await action('Ensure humanitarian support');assert.ok(n.team_support.sides.A.progress.aid>=1);
 await page.getByTestId('team-support-banner').scrollIntoViewIfNeeded();await page.screenshot({path:'test-output/embers-humanitarian-browser.png'});
 await page.getByRole('button',{name:'Instant',exact:true}).click();await page.locator('.victory').waitFor();
 await nav('Liberation Campaign').click();const missionCard=page.locator('.mission').filter({has:page.getByRole('heading',{name:m.name,exact:true})});
 await missionCard.getByRole('button',{name:'Contribution completed'}).waitFor();assert.equal(await missionCard.getByRole('button',{name:'Contribution completed'}).isDisabled(),true);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS actual Chromium: distinct shared pools and all four individual Morale gauges, real team coordination action, nonviolent humanitarian action and completion, no HP display, completed one-time mission disabled; zero JavaScript errors/external requests.');
}catch(e){console.error(errors,external);await page.screenshot({path:'test-output/embers-support-browser-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
