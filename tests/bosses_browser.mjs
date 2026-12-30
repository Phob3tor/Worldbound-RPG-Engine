import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL||'http://127.0.0.1:18052';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('boss-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.getByRole('heading',{name:'Headquarters',exact:true}).waitFor();
 const account=await page.evaluate(async()=>{
  const me=await (await fetch('/api/auth/me')).json();
  const headers={'X-UD-Profile':me.id,'Content-Type':'application/json'};
  await fetch('/api/settings',{method:'PATCH',headers,body:JSON.stringify({comfy_mode:'mock'})});
  await fetch('/api/examples',{method:'POST',headers});
  const roster=await (await fetch('/api/characters?sort=power&limit=5')).json();
  for(const char of roster.characters){
   const response=await fetch('/api/characters/'+char.id,{method:'PATCH',headers,body:JSON.stringify({rank:6,level:90})});
   if(!response.ok)throw new Error(await response.text());
  }
  return me.id;
 });
 assert.ok(account);
 await page.locator('nav').getByRole('button',{name:'Dungeons',exact:true}).click();
 await page.getByRole('heading',{name:'Boss encounters',exact:true}).waitFor();
 await page.locator('.boss-card').first().waitFor();
 assert.equal(await page.locator('.boss-card').count(),4);
 assert.equal(await page.locator('.boss-tier').count(),12);
 assert.equal(await page.getByRole('button',{name:'Enter encounter',exact:true}).count(),1);
 await page.getByRole('button',{name:'Enter encounter',exact:true}).click();
 await page.getByRole('heading',{name:'Battle configuration'}).waitFor();
 assert.equal(await page.getByRole('heading',{name:'The Glass Warden',exact:true}).count(),1);
 const team=page.locator('.team-picker').first();
 await team.getByLabel('Sort',{exact:true}).selectOption('power');
 await team.locator('.character-card').first().waitFor();
 for(let i=0;i<5;i++)await team.locator('.character-card').nth(i).click();
 const starting=page.waitForResponse(r=>r.url().endsWith('/api/battles')&&r.request().method()==='POST'&&r.ok());
 await page.getByRole('button',{name:'Start battle'}).click();
 const battle=await (await starting).json();
 assert.equal(battle.mode,'boss');assert.equal(battle.boss.phase,1);
 await page.locator('.battle-stage').waitFor();
 await page.getByText('Crystal Sentinel',{exact:true}).first().waitFor();
 await page.getByText(/Barrier renewal/).first().waitFor();
 await page.getByRole('button',{name:'Instant'}).click();
 await page.getByText('BATTLE REPORT',{exact:true}).waitFor({timeout:30000});
 await page.getByRole('heading',{name:'Team A victorious',exact:true}).waitFor();
 assert.equal(await page.locator('.loot-result-card').count(),2);
 const loot=await page.evaluate(async()=>{const r=await fetch('/api/gear');return (await r.json()).items});
 assert.ok(loot.some(i=>i.set_id==='wardens_guard'));
 await page.getByRole('button',{name:'Back to boss encounters'}).click();
 await page.getByRole('heading',{name:'Boss encounters',exact:true}).waitFor();
 await page.waitForFunction(()=>document.querySelectorAll('.boss-tier button:not(:disabled)').length===3);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 await page.screenshot({path:'test-output/bosses-browser.png'});
 console.log('PASS real Chromium: dungeon catalog, locked tiers, team selection, boss banner + telegraph, instant win, two loot cards, unlocks, offline/no JS errors');
}catch(e){
 console.error(e,errors,external);
 await page.screenshot({path:'test-output/bosses-browser-failure.png'});
 throw e;
}finally{await browser.close()}
