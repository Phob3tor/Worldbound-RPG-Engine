import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_BUREAU_URL??'http://127.0.0.1:18098';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(35000);const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.error('PAGE ERROR',e)});page.on('dialog',d=>d.accept());page.on('console',m=>{if(m.type()==='error')console.error('CONSOLE',m.text())});page.on('requestfailed',r=>console.error('REQUEST FAILED',r.url(),r.failure()));
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';let me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true}).first().click();
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});await page.waitForTimeout(1000);console.log('Initial browser body:',(await page.locator('body').innerText()).slice(0,200));
 await ok('/auth/register','POST',{username:'bureau-'+Date.now(),password:'test-password-123',module_id:'celestial-bureaucracy',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});
 const ids=[];for(const [i,archetype] of ['reaper','stamp_master','auditor','clerk'].entries()){const c=await ok('/characters','POST',{seed:32+i,overrides:{rank:6,archetype}});ids.push(c.id)}
 await ok('/settlement/assign','POST',{building:'reception',members:[ids[3]]});
 await page.locator('nav').getByRole('button',{name:/^(Internal Work Orders|Work Orders)$/i}).first().click();const order=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:'First Stamp · Reception',exact:true})});await order.getByRole('button',{name:'Complete work order'}).click();
 const completed=await waitFor(()=>ok('/department-bureau'),x=>x.orders.find(o=>o.id==='reception_intro').complete);
 assert.ok(completed.orders.find(o=>o.id==='reception_intro').complete);
 console.log('Work order: actual assigned recruit and one-time completion');await ok('/settlement/assign','POST',{building:'reception',members:[]});
 await page.locator('nav').getByRole('button',{name:/^(Agent Operations|Administrative Challenges)$/i}).click();
 await page.getByRole('button',{name:'Interdepartmental War',exact:true}).click();
 const op=(await ok('/operation-paths')).operations.find(x=>x.id==='war_boardroom');
 const target=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:op.name,exact:true})});await target.getByRole('button',{name:'Open dossier'}).click();
 const members=page.locator('.team-picker').last().locator('.team-picker-card button');for(let i=0;i<3;i++){const btn=members.nth(i);if(await btn.isEnabled())await btn.click()}
 await page.getByRole('button',{name:'Begin operation',exact:true}).click();
 await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.active?.index===0);
 await page.locator('.agent-option').nth(1).getByRole('button',{name:'Choose'}).click();await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.active?.index===1);
 await page.getByRole('button',{name:'Begin tactical phase',exact:true}).click();await page.getByRole('button',{name:'Instant',exact:true}).waitFor();
 for(let i=0;i<7;i++){const btn=page.getByRole('button',{name:'Instant',exact:true});if(!await btn.count())break;const report=page.getByText('BATTLE REPORT',{exact:true});if(await report.count())break;const response=page.waitForResponse(r=>r.url().includes('/move')&&r.request().method()==='POST');await btn.click();await response;await page.waitForTimeout(800)}
 await page.getByText('BATTLE REPORT',{exact:true}).waitFor();await page.getByRole('button',{name:'Back to battle setup',exact:true}).click();
 const result=await ok('/operation-paths');assert.ok(result.operations.find(o=>o.id===op.id).progress.active?.index===2||result.operations.find(o=>o.id===op.id).progress.last);
 console.log('Administrative phase actually resolved');
 await page.locator('nav').getByRole('button',{name:/^(Bestiary|The Complete Regulatory Handbook)$/i}).click();await page.getByRole('button',{name:/Forms \(/}).click();await page.getByRole('heading',{name:'Miraculous Restoration',exact:true}).waitFor();
 await page.getByRole('button',{name:/Classes \(/}).click();await page.locator('input[type=search]').fill('Auditor');await page.getByRole('heading',{name:'Auditor',exact:true}).waitFor();
 await page.reload({waitUntil:'domcontentloaded'});await page.locator('nav').getByRole('button',{name:/^(Internal Work Orders|Work Orders)$/i}).first().click();await page.getByRole('button',{name:'Completed',exact:true}).click();await page.getByRole('heading',{name:'First Stamp · Reception',exact:true}).waitFor();
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+3),'mobile bureau horizontal overflow');
 assert.deepEqual(errors,[]);console.log('PASS real Chromium: work orders, actual administrative battle, Handbook search, persisted reload and mobile layout');
} catch(e){console.error('Page errors:',errors);console.error((await page.locator('body').innerText()).slice(0,3500));throw e} finally{await browser.close()}
