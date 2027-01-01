import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_ACADEMY_URL??'http://127.0.0.1:18099';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(90000);const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.error('PAGE ERROR',e)});page.on('dialog',d=>d.accept());page.on('console',m=>{if(m.type()==='error')console.error('CONSOLE',m.text())});page.on('requestfailed',r=>console.error('REQUEST FAILED',r.url(),r.failure()));
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';let me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true}).first().click();
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});
 const resume=process.env.WB_ACADEMY_RESUME_USER;
 if(resume){await ok('/auth/login','POST',{username:resume,password:'test-password-123'});await page.reload({waitUntil:'domcontentloaded'});assert.ok((await ok('/academy')).works.find(w=>w.id==='treatise_good_life').record);console.log('Resumed persistent manuscript authoring from earlier browser run')}else{
 await ok('/auth/register','POST',{username:'academy-'+Date.now(),password:'test-password-123',module_id:'the-grand-debate',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});
 const ids=[];for(const [i,archetype] of ['logician','rhetorician','scholar'].entries()){const c=await ok('/characters','POST',{seed:32+i,overrides:{rank:6,archetype}});ids.push(c.id)}
 await ok('/settlement/assign','POST',{building:'library',members:[ids[2]]});
 await page.locator('nav').getByRole('button',{name:/Scholarly Works/i}).first().click();
 await page.getByLabel('Author',{exact:true}).selectOption(ids[2]);
 const work=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:'Concerning the Good Life',exact:true})});
 await work.getByRole('button',{name:'Begin manuscript',exact:true}).click();
 await waitFor(()=>ok('/academy'),x=>x.works.find(w=>w.id==='treatise_good_life').record?.authors[0]===ids[2]);
 console.log('Manuscript: actual assigned scholar and persistent author');
 await ok('/settlement/assign','POST',{building:'library',members:[]});}
 await page.locator('nav').getByRole('button',{name:/^(Agent Operations|Debate Formats)$/i}).click();
 await page.getByRole('button',{name:'Public Debate',exact:true}).click();
 const op=(await ok('/operation-paths')).operations.find(x=>x.id==='public_freedom');
 const target=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:op.name,exact:true})});await target.getByRole('button',{name:resume?'Continue operation':'Open dossier'}).click();
 if(!resume){const members=page.locator('.team-picker').last().locator('.team-picker-card button');for(let i=0;i<3;i++){const btn=members.nth(i);if(await btn.isEnabled())await btn.click()}
 await page.getByRole('button',{name:'Begin operation',exact:true}).click();
 await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.active?.index===0);
 await page.locator('.agent-option').nth(1).getByRole('button',{name:'Choose'}).click();await waitFor(()=>ok('/operation-paths'),x=>x.operations.find(o=>o.id===op.id).progress.active?.index===1);
 }
 await page.getByRole('button',{name:resume?'Resume encounter':'Begin debate',exact:true}).click();await page.getByRole('button',{name:'Instant',exact:true}).waitFor();
 for(let i=0;i<7;i++){const btn=page.getByRole('button',{name:'Instant',exact:true});if(!await btn.count())break;const report=page.getByText(/(?:BATTLE|DEBATE) REPORT/,{exact:true});if(await report.count())break;const response=page.waitForResponse(r=>r.url().includes('/move')&&r.request().method()==='POST');await btn.click();await response;await page.waitForTimeout(800)}
 await page.getByText(/^(BATTLE|DEBATE) REPORT$/).waitFor();await page.getByRole('button',{name:/Back to (battle|debate) setup/i}).click();
 console.log('Public debate actual objective resolved');
 await page.locator('nav').getByRole('button',{name:'Compendium of Wisdom',exact:true}).click();
 await page.getByLabel('Search archive',{exact:true}).fill('Stoicism');await page.getByRole('heading',{name:'Stoicism',exact:true}).waitFor();
 const card=page.locator('.agent-file').filter({has:page.getByRole('heading',{name:'Stoicism',exact:true})});await card.locator('summary').click();assert.ok((await card.locator('a').getAttribute('href')).includes('plato.stanford.edu'));
 await page.getByRole('button',{name:'Fictional game archive',exact:true}).click();await page.getByRole('button',{name:'Game schools',exact:true}).waitFor();
 await page.reload({waitUntil:'domcontentloaded'});await page.locator('nav').getByRole('button',{name:/Scholarly Works/i}).first().click();await page.getByRole('button',{name:'Drafts',exact:true}).click();await page.getByRole('heading',{name:'Concerning the Good Life',exact:true}).waitFor();
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+3),'mobile academy horizontal overflow');
 assert.deepEqual(errors,[]);console.log('PASS real Chromium: manuscript authorship, actual debate, cited Wisdom reference and separate fiction, reload persistence, mobile layout');
} catch(e){console.error('Page errors:',errors);console.error((await page.locator('body').innerText()).slice(0,3500));throw e} finally{await browser.close()}
