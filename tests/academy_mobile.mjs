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
 await ok('/auth/login','POST',{username:process.env.WB_ACADEMY_RESUME_USER,password:'test-password-123'});await page.reload({waitUntil:'domcontentloaded'});
 await page.locator('nav').getByRole('button',{name:/Scholarly Works/i}).first().click();
 await page.getByRole('button',{name:'Drafts',exact:true}).click();
 await page.getByRole('heading',{name:'Concerning the Good Life',exact:true}).waitFor();
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);
 const details=()=>page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',right:Math.round(e.getBoundingClientRect().right),w:e.getBoundingClientRect().width})).filter(x=>x.right>innerWidth+3&&x.w>0).slice(0,20)}));
 console.log('Before:',JSON.stringify(await details()));
 await page.evaluate(()=>document.querySelector('.agent-hub')?.classList.add('scholarly-academy'));await page.addStyleTag({path:'frontend/src/ScholarlyAcademy.css'});await page.waitForTimeout(300);
 const after=await details();console.log('After:',JSON.stringify(after));assert.ok(after.scroll<=after.width+3,'mobile academy horizontal overflow');
 assert.deepEqual(errors,[]);console.log('PASS mobile CSS verification on actual existing draft');
} finally {await browser.close()}
