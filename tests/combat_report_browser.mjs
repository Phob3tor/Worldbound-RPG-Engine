import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_REPORT_URL;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
page.setDefaultTimeout(40000);const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const a=await (await fetch('/api/auth/me')).json();const headers={'X-UD-Profile':a.id};if(body!==undefined)headers['Content-Type']='application/json';const response=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return {status:response.status,body:await response.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('report-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByLabel('Game mode').selectOption('sandbox');await button('Create account').click();await nav('Headquarters').waitFor();
 const team=[];for(let i=0;i<3;i++){const c=await ok('/characters','POST',{seed:2800+i,overrides:{rank:6,archetype:['marksman','medic','bodyguard'][i]}});team.push(await ok('/characters/'+c.id,'PATCH',{level:100}))}
 const start=await ok('/battles','POST',{mode:'survival',members:team.map(c=>c.id),size:2,rank:1,level:1,seed:12,control:'auto',difficulty:'hard',waves:3});
 let end=start;for(let i=0;i<3;i++)end=await ok(`/battles/${start.id}/move`,'POST',{auto:true,steps:1000,revision:end.revision??0});
 assert.equal(end.winner,'A');assert.equal(end.status,'complete');assert.equal(end.combat_report.stages.length,3);assert.ok(end.combat_report.summary.mvp.A);
 assert.equal(end.combat_report.summary.units.filter(u=>u.side==='A').length,3);
 assert.equal(end.combat_report.summary.units.filter(u=>u.side==='B').length,6);
 assert.deepEqual((await ok(`/battles/${start.id}`)).combat_report,end.combat_report);
 // Re-open the historical result through the actual Battle page rather than
 // rendering a fabricated client state or directly mounting the component.
 await nav('Battle').click();await button('View result').first().click();
 const report=page.getByRole('region',{name:'Detailed combat report'});await report.waitFor();
 await report.locator('[data-report-mvp="A"]').waitFor();
 assert.equal(await report.locator('[data-report-unit]').count(),3);
 const first=end.combat_report.summary.units.find(u=>u.side==='A');
 const row=report.locator(`[data-report-unit="${first.key}"]`);
 assert.equal((await row.locator('[data-metric="damage"]').innerText()).replace(/[^0-9]/g,''),String(first.values.damage));
 assert.equal((await row.locator('[data-metric="shield_absorbed"]').innerText()).replace(/[^0-9]/g,''),String(first.values.shield_absorbed));
 await page.getByLabel('Report team',{exact:true}).selectOption('B');assert.equal(await report.locator('[data-report-unit]').count(),6);
 await page.getByLabel('Report scope',{exact:true}).selectOption('2');assert.equal(await report.locator('[data-report-unit]').count(),2);
 await page.getByLabel('Report team',{exact:true}).selectOption('all');assert.equal(await report.locator('[data-report-unit]').count(),5);
 await button('Back to battle setup').click();await page.reload({waitUntil:'networkidle'});await nav('Battle').click();await button('View result').first().click();await page.getByRole('region',{name:'Detailed combat report'}).waitFor();
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS detailed combat report: actual 3-wave survival with exact API metrics, MVP, per-character table, stage/team filters, and persisted reload; no external requests or JS errors.');
}catch(e){await page.screenshot({path:'test-output/combat_report_failure.png',fullPage:true}).catch(()=>{});throw e}finally{await browser.close()}
