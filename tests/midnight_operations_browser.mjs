import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_MIDNIGHT_OPS_URL??'http://127.0.0.1:18097';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(90000);const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>d.accept());
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';let me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true}).click();
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});
 await ok('/auth/register','POST',{username:'midnight-ops-'+Date.now(),password:'test-password-123',module_id:'midnight-society',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});
 const ids=[];for(const [i,archetype] of ['intelligence_analyst','diplomat','scientist'].entries()){const c=await ok('/characters','POST',{seed:32+i,overrides:{rank:6,archetype}});ids.push(c.id)}
 await nav('The Network');await page.locator('.team-picker-card button').first().click();
 const department=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:'Intelligence Desk',exact:true})});await department.getByRole('button',{name:'Assign selected agent'}).click();
 const n=await waitFor(()=>ok('/network'),x=>x.departments.some(d=>d.id==='intelligence_desk'&&d.agent));assert.ok(n.departments.find(d=>d.id==='intelligence_desk').assigned_id);
 await page.getByRole('button',{name:'Contacts',exact:true}).click();const contact=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:'Clara Vesper',exact:true})});await contact.getByRole('button',{name:'Brief contact'}).first().click();
 const trusted=await waitFor(()=>ok('/network'),x=>x.contacts.find(c=>c.id==='clara_vesper').trust===1);assert.equal(trusted.contacts.find(c=>c.id==='clara_vesper').trust,1);
 console.log('Network assignment and actual contact trust verified');
 await nav('Agent Operations');
 const paths=await ok('/operation-paths');const op=paths.operations.find(x=>x.id==='meridian_initial');const target=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:op.name,exact:true})});await target.getByRole('button',{name:'Open dossier'}).click();
 const members=page.locator('.team-picker').last().locator('.team-picker-card button');for(let i=0;i<3;i++)await members.nth(i).click();
 await page.getByRole('button',{name:'Begin operation',exact:true}).click();
 await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.active?.index===0);
 for(let i=0;i<2;i++){await page.locator('.agent-option').first().getByRole('button',{name:'Choose'}).click();await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.active?.index===i+1)}
 await page.getByRole('button',{name:'Begin tactical phase',exact:true}).click();await page.getByRole('button',{name:'Instant',exact:true}).waitFor();
 for(let i=0;i<5;i++){const btn=page.getByRole('button',{name:'Instant',exact:true});if(!await btn.count())break;const report=page.getByText('BATTLE REPORT',{exact:true});if(await report.count())break;const response=page.waitForResponse(r=>r.url().includes('/move')&&r.request().method()==='POST');await btn.click();await response;await page.waitForTimeout(800)}
 await page.getByText('BATTLE REPORT',{exact:true}).waitFor();await page.getByRole('button',{name:'Back to battle setup',exact:true}).click();
 await page.locator('.agent-option').first().getByRole('button',{name:'Choose'}).click();const cleared=await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.wins===1);assert.ok(cleared.operations.find(o=>o.id===op.id).progress.last.won);
 console.log('Operation: real battle and full route settlement verified');
 await nav('Classified Archive');await page.getByRole('button',{name:/Contacts \(/}).click();await page.getByLabel('Search archive',{exact:true}).fill('Clara');await page.getByRole('heading',{name:'Clara Vesper',exact:true}).waitFor();
 await page.reload({waitUntil:'domcontentloaded'});await nav('The Network');await page.getByRole('button',{name:'Contacts',exact:true}).click();await page.getByRole('heading',{name:'Clara Vesper',exact:true}).waitFor();assert.equal((await ok('/network')).contacts.find(c=>c.id==='clara_vesper').trust,1);
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+3),'mobile network horizontal overflow');
 assert.deepEqual(errors,[]);console.log('PASS real Chromium: network assignment, contact trust, actual multi-phase operation, archived contact search, persistence, mobile width');
} catch(e){console.error('Page errors:',errors);console.error((await page.locator('body').innerText()).slice(0,3500));throw e} finally{await browser.close()}
