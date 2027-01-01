/** Real responsive browser on migrated synthetic pre-1.21 profiles. */
import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const url=process.env.WB_BROWSER_URL??'http://127.0.0.1:18718';
const fixtures=JSON.parse(fs.readFileSync(process.env.UD_DATA+'/before.json','utf8'));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const errors=[],external=[];
const worlds=process.env.WB_BROWSER_WORLDS?.split(',')??Object.keys(fixtures);
let logins=[],count=0;
try{
 for(const world of worlds){
  const old=fixtures[world],p=await browser.newPage({viewport:{width:1500,height:1000}});
  p.setDefaultTimeout(90000);p.on('pageerror',e=>errors.push({world,error:e.message}));
  p.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push({world,path:r.url()})});
  try{
   await p.goto(url,{waitUntil:'domcontentloaded'});
   const view=p.locator('.login form');
   await view.waitFor();
   await p.getByLabel('Username',{exact:true}).fill('upgrade-'+world);
   await p.getByLabel('Password',{exact:true}).fill('worldbound-upgrade-test-only');
   logins=logins.filter(t=>Date.now()-t<62000);
   // Honor production rate limits instead of bypassing or mutating web server state.
   if(logins.length>=14){await p.waitForTimeout(62000-(Date.now()-logins[0]));logins=logins.filter(t=>Date.now()-t<62000)}
   await p.getByRole('button',{name:'Sign in',exact:true}).click();
   logins.push(Date.now());
   await p.locator('nav').waitFor();
   const account=await p.evaluate(async()=>{const r=await fetch('/api/auth/me');return r.json()});
   assert.equal(account.module_id,world);
   const label=key=>account.module?.terminology?.en?.[key]??account.module?.locales?.en?.[key]??key;
   await p.locator('nav').getByRole('button',{name:label('Roster'),exact:true}).click();
   const name=old.character.name;
   const card=p.locator('.character-card').filter({hasText:name}).first();
   await card.waitFor();
   assert.equal(await card.count(),1,world);
   await card.locator('img').first().waitFor();
   await card.click();
   await p.locator('.modal').waitFor();
   assert.ok((await p.locator('.modal').innerText()).includes(name),world);
   assert.equal((await p.locator('nav').innerText()).includes('Cyberware'),world==='neon_divide',world);
   await p.locator('.modal').getByRole('button',{name:label('Close'),exact:true}).first().click();
   await p.locator('nav').getByRole('button',{name:label('Settings'),exact:true}).click();
   await p.getByTestId('art-rule-manager').waitFor();
   assert.equal(await p.getByTestId('custom-game-panel').count(),0,world+' legacy mode must not expose Custom Game editor');
   assert.ok(await p.getByTestId('art-rule-manager').isVisible(),world);
   const openSettings=await p.evaluate(async()=>{const r=await fetch('/api/auth/me');return (await r.json()).settings});
   for(const k of ['art_direction','flux_config','workflow_overrides','asset_variants'])
     assert.deepEqual(openSettings[k],account.settings[k],world+' visiting settings mutated saved '+k);
   await p.locator('nav').getByRole('button',{name:label('Recruit'),exact:true}).click();
   await p.getByTestId('selected-recruitment-odds').waitFor();
   const odds=await p.getByTestId('selected-recruitment-odds').locator('[data-rank]').evaluateAll(nodes=>Object.fromEntries(nodes.map(n=>[n.dataset.rank,Number(n.dataset.probability)])));
   assert.deepEqual(odds,{'1':65,'2':30,'3':5,'4':0,'5':0,'6':0},world+' Standard odds displayed');
   if(world==='tides-of-fortune'){
    await p.locator('nav').getByRole('button',{name:label('Contracts'),exact:true}).click();
    await p.locator('.contract-login-day').first().waitFor();
    await p.setViewportSize({width:390,height:844});await p.waitForTimeout(350);
    const dimensions=await p.evaluate(()=>({w:innerWidth,sw:document.documentElement.scrollWidth}));
    assert.ok(dimensions.sw<=dimensions.w+3,JSON.stringify(dimensions));
   }
   count+=1;console.log('PASS migrated browser sign-in, world theme, roster, portrait, dossier, art manager and new Standard odds '+world);
  }finally{await p.close()}
 }
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS '+count+' actual prior-world browser profiles; no JS exceptions or external requests');
}finally{await browser.close()}
