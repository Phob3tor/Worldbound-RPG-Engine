import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL||'http://127.0.0.1:18072';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
async function chooseTeam(){
 const team=page.locator('.team-picker').first();
 await team.getByLabel('Sort',{exact:true}).selectOption('power');
 await team.locator('.member-picker[aria-busy="false"]').waitFor();
 await team.locator('.character-card').first().waitFor();
 for(let i=0;i<5;i++)await team.locator('.character-card').nth(i).click();
 const starting=page.waitForResponse(r=>r.url().endsWith('/api/battles')&&r.request().method()==='POST'&&r.ok());
 await page.getByRole('button',{name:'Start battle'}).click();
 const b=await (await starting).json();
 assert.equal(b.mode,'tower');
 await page.locator('.battle-stage').waitFor();
 return b;
}
async function win(){
 const moving=page.waitForResponse(r=>r.url().endsWith('/move')&&r.ok());
 await page.getByRole('button',{name:'Instant'}).click();
 const result=await (await moving).json();
 await page.getByText('BATTLE REPORT',{exact:true}).waitFor({timeout:30000});
 await page.getByRole('heading',{name:'Team A victorious',exact:true}).waitFor();
 return result;
}
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('tower-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.getByRole('heading',{name:'Headquarters',exact:true}).waitFor();
 await page.evaluate(async()=>{
  const me=await (await fetch('/api/auth/me')).json();
  const headers={'X-UD-Profile':me.id,'Content-Type':'application/json'};
  await fetch('/api/settings',{method:'PATCH',headers,body:JSON.stringify({comfy_mode:'mock'})});
  const sample=await fetch('/api/examples',{method:'POST',headers});if(!sample.ok)throw Error(await sample.text());
  const roster=await (await fetch('/api/characters?sort=power&limit=5')).json();
  for(const char of roster.characters){
   const response=await fetch('/api/characters/'+char.id,{method:'PATCH',headers,body:JSON.stringify({rank:6,level:90})});
   if(!response.ok)throw new Error(await response.text());
  }
 });
 await page.locator('nav').getByRole('button',{name:'Tower',exact:true}).click();
 await page.getByRole('heading',{name:'Endgame Tower',exact:true}).waitFor();
 await page.locator('.tower-floor').first().waitFor();
 assert.equal(await page.locator('.tower-floor').count(),40);
 assert.equal(await page.locator('.tower-band').count(),8);
 assert.equal(await page.getByRole('button',{name:'Climb floor',exact:true}).count(),1);
 assert.equal(await page.locator('.tower-floor.locked').count(),39);
 await page.getByRole('button',{name:'Climb floor',exact:true}).click();
 await page.getByRole('heading',{name:'Battle configuration'}).waitFor();
 const b=await chooseTeam();
 assert.equal(b.tower_floor,1);assert.equal(b.tower.first_attempt,true);
 await page.getByRole('heading',{name:/Floor 1\/40/}).waitFor();
 const r=await win();assert.equal(r.tower_eligible,true);assert.equal(r.rewards.first_clear,true);
 await page.getByRole('button',{name:'Back to tower',exact:true}).click();
 await page.getByRole('button',{name:'Practice floor',exact:true}).waitFor();
 assert.equal(await page.getByRole('button',{name:'Climb floor',exact:true}).count(),1);
 assert.equal(await page.locator('.tower-floor.locked').count(),38);
 await page.getByRole('button',{name:'Practice floor',exact:true}).click();
 await page.getByText('Practice replay: no points, XP, gear or tokens.').waitFor();
 const replay=await chooseTeam();assert.equal(replay.tower.first_attempt,false);
 const rr=await win();
 assert.equal(rr.tower_eligible,false);assert.equal(rr.rewards.practice,true);
 assert.equal(rr.rewards.promotion,0);assert.equal(rr.rewards.xp,0);assert.deepEqual(rr.rewards.loot,[]);
 await page.getByRole('button',{name:'Back to tower',exact:true}).click();
 await page.getByRole('heading',{name:'Endgame Tower',exact:true}).waitFor();
 await page.getByRole('button',{name:'Practice floor',exact:true}).waitFor();
 await page.screenshot({path:'test-output/tower-browser.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: tower catalog 40 floors, locked gates, team selection, first-clear victory, next floor unlock and rewardless replay, no external requests or JS errors');
}catch(e){
 console.error(e,errors,external);
 await page.screenshot({path:'test-output/tower-browser-failure.png'});
 throw e;
}finally{await browser.close()}
