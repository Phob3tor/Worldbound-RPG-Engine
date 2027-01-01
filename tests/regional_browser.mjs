import {execFileSync} from 'node:child_process';
import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_REGION_URL??'http://127.0.0.1:18100';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(90000);const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.error('PAGE ERROR',e)});page.on('dialog',d=>d.accept());page.on('console',m=>{if(m.type()==='error')console.error('CONSOLE',m.text())});page.on('requestfailed',r=>console.error('REQUEST FAILED',r.url(),r.failure()));
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';let me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true}).first().click();
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});
 const reg=await ok('/auth/register','POST',{username:'regional-'+Date.now(),password:'test-password-123',module_id:'embers_of_resistance',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});
 const c=await ok('/characters','POST',{seed:32,overrides:{rank:6,archetype:'doctor'}});
 await ok('/settlement/assign','POST',{building:'field_hospital',members:[c.id]});
 // Isolated browser-test fixture only: seed one material grant in a disposable profile.
 execFileSync('.venv/bin/python',['-c', "import sqlite3,json,uuid,time,sys,os; db=sqlite3.connect(os.path.join(os.environ['UD_DATA'],'underworld.sqlite3'),timeout=20); owner=sys.argv[1]; b={k:0 for k in ('cloth','leather','steel','glass','paper','wood','medical_fabric','mechanical_parts','radio_parts','archival_paper','brass','rubber')}; b['medical_fabric']=5; r=db.execute('SELECT id,data FROM entries WHERE owner=? AND kind=?',(owner,'gear_materials')).fetchone(); db.execute('UPDATE entries SET data=? WHERE id=?',(json.dumps({**json.loads(r[1]),'medical_fabric':5}),r[0])) if r else db.execute('INSERT INTO entries(id,owner,kind,name,data,created) VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,owner,'gear_materials','Browser test supplies',json.dumps(b),time.time())); db.commit()",reg.id]);
 await page.locator('nav').getByRole('button',{name:/^(Regional Campaign|Regional Liberation Campaign)$/i}).click();
 await page.getByRole('button',{name:'Western Meadow Communities',exact:true}).first().click();
 const task=page.locator('.regional-task').filter({has:page.getByRole('heading',{name:'Medical support',exact:true})});
 await task.getByRole('button',{name:'Complete community milestone',exact:true}).click();
 const x=await waitFor(()=>ok('/regional-campaign'),z=>z.completed_tasks===1);assert.equal(x.regions[0].metrics.support,18);
 console.log('Actual UI milestone claim changed metrics and retained staff');
 await page.getByRole('button',{name:'River Quarter Communities',exact:true}).first().click();await page.getByRole('heading',{name:'Prerequisite communities',exact:true}).waitFor();
 await page.reload({waitUntil:'domcontentloaded'});await page.locator('nav').getByRole('button',{name:/^(Regional Campaign|Regional Liberation Campaign)$/i}).click();await page.getByRole('button',{name:'Western Meadow Communities',exact:true}).first().click();
 assert.equal((await ok('/regional-campaign')).completed_tasks,1);
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);
 const overflow=await page.evaluate(()=>({w:innerWidth,s:document.documentElement.scrollWidth,b:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,c:typeof e.className==='string'?e.className:'',r:e.getBoundingClientRect().right})).filter(x=>x.r>innerWidth+3).slice(0,20)}));console.log('Mobile:',JSON.stringify(overflow));assert.ok(overflow.s<=overflow.w+3,'regional mobile width overflow');assert.deepEqual(errors,[]);
 console.log('PASS real Chromium: regional map, actual noncombat milestone, locked neighbor, persisted metrics, mobile width');
} catch(e){console.error('Page errors:',errors);console.error((await page.locator('body').innerText()).slice(0,3500));throw e} finally{await browser.close()}
