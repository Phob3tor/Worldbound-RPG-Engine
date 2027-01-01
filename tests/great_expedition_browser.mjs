import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_EXPEDITION_URL??'http://127.0.0.1:18116';
const authored=JSON.parse(fs.readFileSync('modules/great_expedition/content/expedition_journeys.json','utf8'));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(90000);
const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.error('PAGE ERROR',e)});page.on('dialog',d=>d.accept());
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';let me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1000));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true}).first().click();
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try {
 await page.goto(url,{waitUntil:'domcontentloaded'});
 const account=await ok('/auth/register','POST',{username:'expedition-'+Date.now(),password:'test-password-123',module_id:'great_expedition',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});
 const team=[];
 for (const [i,archetype] of ['archaeologist','linguist','cartographer','expedition_medic','wilderness_guide'].entries()) team.push(await ok('/characters','POST',{seed:490+i,overrides:{rank:6,archetype,faction_id:'humans'}}));
 await nav('Global Expeditions');await page.getByTestId('expedition-world-map').waitFor();
 assert.equal(await page.locator('.journey-map-marker').count(),12);
 for(const ch of team) await page.locator('.team-picker .character-card').filter({hasText:ch.name}).click();
 await page.getByRole('button',{name:'Recommend supplies',exact:true}).click();
 await page.getByRole('button',{name:'Begin interactive expedition',exact:true}).click();
 await page.getByTestId('journey-event').waitFor();
 let j=(await ok('/journeys')).active[0];assert.equal(j.members.length,5);assert.equal(j.stage,0);assert(!j.itinerary&&!j.seed);
 let firstChoice=j.event.choices.find(x=>x.available&&!x.safe)||j.event.choices.find(x=>x.safe);
 await page.getByTestId('journey-choice-'+firstChoice.id).click();
 j=await waitFor(()=>ok('/journeys/'+j.id),r=>r.stage===1);
 assert.equal(j.history.length,1);console.log('PASS actual UI preparation, team selection, stage transition');
 await page.reload({waitUntil:'domcontentloaded'});await nav('Global Expeditions');await page.getByTestId('expedition-world-map').waitFor();
 // Resume persistent active journey by real UI.
 const resume=page.getByRole('button',{name:/resume/i}).first();await resume.click();await page.getByTestId('journey-event').waitFor();
 for(let attempt=0;attempt<4;attempt++){
   while(j.status==='active'){
     const e=authored.events.find(x=>x.id===j.event.id);
     const opts=j.event.choices.filter(x=>x.available);
     const score=a=>{const c=e.choices.find(x=>x.id===a.id);return c.answer===true?10:c.answer===false?-10:(a.chance||100)/100*c.success.progress+(1-(a.chance||100)/100)*c.failure.progress-.1*Object.values(c.cost||{}).reduce((x,y)=>x+y,0)};
     opts.sort((a,b)=>score(b)-score(a));const rev=j.revision;
     await page.getByTestId('journey-choice-'+opts[0].id).click();
     j=await waitFor(()=>ok('/journeys/'+j.id),r=>r.revision>rev);
   }
   assert.equal(j.history.length,9);await page.getByTestId('journey-reward').waitFor();
   if(j.status==='complete')break;
   // Fixture retry through API only; navigation then resumes actual stage UI.
   await page.getByRole('button',{name:'Return to expedition map',exact:true}).click();await page.getByTestId('expedition-world-map').waitFor();
   j=await ok('/journeys','POST',{region:'egypt',members:team.map(c=>c.id)});
   await page.reload({waitUntil:'domcontentloaded'});await nav('Global Expeditions');await page.getByRole('button',{name:/resume/i}).first().click();
 }
 assert.equal(j.status,'complete');assert(j.reward.artifact.id);assert.equal(j.history.length,9);
 await nav('Museum');await page.locator('.museum-gallery .museum-artifact').first().click();
 await page.getByRole('heading',{name:'Unidentified Artifact',exact:true}).waitFor();
 const museum=await ok('/museum');assert.equal(museum.artifacts.length,1);assert.equal(museum.artifacts[0].research,0);
 // Grant only the authored research cost in this disposable test account.
 execFileSync('.venv/bin/python',['-c',"import sys;from ud.db import Session,Account;from ud.content import module_scope,read;from ud.gear import _change_materials;db=Session();ctx=module_scope('great_expedition');ctx.__enter__();_change_materials(db,db.get(Account,sys.argv[1]),read('discovery_museum')['research_cost']);db.commit();db.close();ctx.__exit__(None,None,None)",account.id]);
 await page.getByRole('button',{name:'Analyze and research',exact:false}).first().click();
 await waitFor(()=>ok('/museum'),r=>r.artifacts[0].research>0);
 console.log('PASS actual UI artifact receipt, museum gallery, research');
 await nav('Discovery Journal');await page.getByText('Expedition Completed',{exact:true}).filter({visible:true}).first().waitFor();
 await page.screenshot({path:process.env.WB_EXPEDITION_SCREENSHOT||'/tmp/worldbound-1160-journal.png'});
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(500);
 const width=await page.evaluate(()=>({w:innerWidth,s:document.documentElement.scrollWidth}));
 assert(width.s<=width.w+3,JSON.stringify(width));
 await nav('Global Expeditions');await page.getByTestId('expedition-world-map').waitFor();await page.waitForTimeout(300);
 const mapWidth=await page.evaluate(()=>({w:innerWidth,s:document.documentElement.scrollWidth}));assert(mapWidth.s<=mapWidth.w+3,JSON.stringify(mapWidth));
 assert.deepEqual(errors,[]);
 console.log('PASS real Chromium: stored stage, nine phases, artifact discovery & research, journal and responsive layout');
} catch(e){console.error(errors);console.error((await page.locator('body').innerText()).slice(0,3500));throw e} finally{await browser.close()}
