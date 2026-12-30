import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_EXPANSION_URL??'http://127.0.0.1:18068';
const executablePath=process.env.CHROMIUM || await serverChromium.executablePath();
const browser=await chromium.launch({executablePath,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
try {
 await page.goto(url,{waitUntil:'networkidle'});
 await page.evaluate(async()=>{
  const r=await fetch('/api/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'expansion-browser',password:'test-password-123'})});
  if(!r.ok)throw new Error(await r.text());
 });
 await page.reload({waitUntil:'networkidle'});
 await nav('Headquarters').waitFor();
 const fixture=await page.evaluate(async()=>{
  const profile=(await (await fetch('/api/auth/me')).json()).id;
  const headers={'Content-Type':'application/json','X-UD-Profile':profile};
  async function mutate(path,method,body) {
   const r=await fetch('/api'+path,{method,headers,body:JSON.stringify(body)});
   if(!r.ok)throw new Error(await r.text());return r.json();
  }
  await mutate('/settings','PATCH',{comfy_mode:'mock'});
  const created=[];
  for(const [i,archetype] of ['marksman','hacker','bodyguard','brawler','medic'].entries()){
   const identity={first_name:'Boss',last_name:archetype,biography:'Fixture biography.',personality:'Kind',motivation:'Test'};
   const c=await mutate('/characters','POST',{seed:100+i,overrides:{archetype,rank:6},identity});
   created.push(await mutate('/characters/'+c.id,'PATCH',{level:100}));
  }
  return created;
 });
 await nav('Dungeons').click();
 await page.locator('.boss-card').first().waitFor();
 assert.equal(await page.locator('.boss-card').count(),4);
 assert.equal(await page.locator('.boss-tier button:not(:disabled)').count(),1);
 await page.getByRole('button',{name:'Enter encounter'}).first().click();
 await page.locator('.team-picker .character-card').first().waitFor();
 for(const c of fixture)await page.locator('.team-picker .character-card').filter({hasText:c.name}).click();
 await page.locator('.synergy-panel').first().waitFor();
 await page.getByRole('button',{name:'Start battle'}).click();
 await page.locator('.boss-combat-banner').waitFor();
 await page.getByRole('button',{name:'Instant'}).click();
 await page.getByText('Team A victorious',{exact:true}).waitFor({timeout:30000});
 await page.locator('.loot-result-card').first().waitFor();
 assert.equal(await page.locator('.loot-result-card').count(),2);
 await page.locator('.loot-result-card img').first().waitFor({timeout:45000});
 await nav('Inventory').click();
 await page.locator('.gear-card').first().waitFor();
 assert.equal(await page.locator('.gear-card').count(),2);
 await page.locator('.gear-card img').first().waitFor({timeout:30000});
 await page.locator('.gear-card').filter({hasText:'[MOCK]'}).first().waitFor({timeout:30000});
 await page.getByLabel('Equip character',{exact:true}).selectOption(fixture[0].id);
 const card=page.locator('.gear-card').first();
 await card.getByRole('button',{name:'Equip',exact:true}).click();
 await card.locator('.gear-owner').waitFor();
 await card.getByRole('button',{name:'Unequip',exact:true}).click();
 await card.getByRole('button',{name:'Equip',exact:true}).waitFor();
 await nav('Dungeons').click();
 await page.locator('.boss-card').first().waitFor();
 assert.equal(await page.locator('.boss-tier button:not(:disabled)').count(),3);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: 4 bosses/12 tiers, boss fight, two items, background artwork and text, inventory, unlocks, no JS errors or external requests.');
}catch(e){console.error(errors,external);await page.screenshot({path:'test-output/expansion-error.png',fullPage:true});throw e}finally{await browser.close()}
