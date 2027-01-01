import {execFileSync} from 'node:child_process';
import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_MUSEUM_URL??'http://127.0.0.1:18109';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1480,height:1000}});page.setDefaultTimeout(90000);const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.error('PAGE ERROR',e)});page.on('dialog',d=>d.accept());
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';let me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true}).first().click();
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try{
 await page.goto(url,{waitUntil:'domcontentloaded'});
 const reg=await ok('/auth/register','POST',{username:'museum-'+Date.now(),password:'test-password-123',module_id:'great_expedition',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});
 const c=await ok('/characters','POST',{seed:32,overrides:{rank:6,archetype:'archaeologist'}});
 // Isolated fixture calls actual discovery settlement callback and grants
 // ordinary materials; all player interactions below use browser/API.
 execFileSync('.venv/bin/python',['-c', "import sys; from ud.db import Session,Account; from ud.content import module_scope; from ud.discovery_museum import discover_artifact; from ud.gear import _change_materials; db=Session(); a=db.get(Account,sys.argv[1]);\nwith module_scope('great_expedition'):\n _change_materials(db,a,{'paper':10,'restoration_fiber':10}); discover_artifact(db,a,'browser-fixture','egypt',[sys.argv[2]],123,3); db.commit()",reg.id,c.id]);
 await nav('Museum');await page.locator('.museum-artifact').first().click();
 await page.locator('.museum-detail').getByRole('combobox').first().selectOption(c.id);
 await page.getByRole('button',{name:/Analyze and research/}).click();await waitFor(()=>ok('/museum'),x=>x.artifacts[0].research===34);
 await page.getByRole('button',{name:/Analyze and research/}).click();await waitFor(()=>ok('/museum'),x=>x.artifacts[0].research===68);
 await page.getByRole('button',{name:/Analyze and research/}).click();await waitFor(()=>ok('/museum'),x=>x.artifacts[0].research===100);
 await page.getByRole('button',{name:'Document',exact:true}).click();await waitFor(()=>ok('/museum'),x=>x.artifacts[0].documented);
 await page.getByRole('button',{name:'Exhibit',exact:true}).click();await waitFor(()=>ok('/museum'),x=>x.artifacts[0].displayed);
 await nav('Discovery Journal');await page.locator('.museum-event').first().waitFor();
 const j=await ok('/museum');assert.ok(j.journal.some(x=>x.event==='artifact_discovered'));assert.ok(j.journal.some(x=>x.event==='character_achievement'));
 await page.reload({waitUntil:'domcontentloaded'});await nav('Museum');await page.locator('.museum-artifact').first().click();assert.equal((await ok('/museum')).artifacts[0].research,100);
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);const w=await page.evaluate(()=>({w:innerWidth,s:document.documentElement.scrollWidth}));console.log('Mobile:',JSON.stringify(w));assert.ok(w.s<=w.w+3,'museum mobile width overflow');assert.deepEqual(errors,[]);
 console.log('PASS real Chromium: museum research, hidden property reveal, documentation, exhibition, journal, persisted reload, mobile width');
}finally{await browser.close()}
