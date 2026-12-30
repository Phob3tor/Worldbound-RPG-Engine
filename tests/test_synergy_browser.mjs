import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_SYNERGY_URL??'http://127.0.0.1:18068';
const executablePath=process.env.CHROMIUM || await serverChromium.executablePath();
const browser=await chromium.launch({executablePath,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
try {
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('synergy-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await nav('Headquarters').waitFor();
 const fixture=await page.evaluate(async()=>{
  const profile=(await (await fetch('/api/auth/me')).json()).id;
  const headers={'Content-Type':'application/json','X-UD-Profile':profile};
  async function mutate(path,method,body) {
   const r=await fetch('/api'+path,{method,headers,body:JSON.stringify(body)});
   if(!r.ok)throw new Error(await r.text());return r.json();
  }
  const created=[];
  for(const [i,archetype] of ['marksman','hacker','technician','medic'].entries()){
   const identity={first_name:'Synergy',last_name:archetype,biography:'Fixture biography.',personality:'Kind',motivation:'Test'};
   created.push(await mutate('/characters','POST',{seed:100+i,overrides:{archetype,rank:5},identity}));
  }
  await mutate('/entries/faction','POST',{name:'Browser faction',data:{members:created.slice(0,3).map(c=>c.id)}});
  return created;
 });
 await nav('Teams').click();
 const picker=page.locator('.team-picker').first();
 await picker.locator('.character-card').first().waitFor();
 const panel=page.locator('.synergy-panel').first();
 for(const c of fixture.slice(0,3))await picker.locator('.character-card').filter({hasText:c.name}).click();
 await panel.getByText('3 / 7 active synergies',{exact:true}).waitFor();
 for(const title of ['Digital precision','Signal network','Family bonds'])await panel.getByText(title,{exact:true}).waitFor();
 await panel.getByText('Browser faction',{exact:true}).waitFor();
 await picker.locator('.team-picker-chip').filter({hasText:fixture[2].name}).getByRole('button').click();
 await panel.getByText('1 / 7 active synergies',{exact:true}).waitFor();
 assert.equal(await panel.locator('.synergy-card:not(.inactive .synergy-card)').count(),1);
 await picker.locator('.character-card').filter({hasText:fixture[2].name}).click();
 await panel.getByText('3 / 7 active synergies',{exact:true}).waitFor();
 await page.getByLabel('Team name').fill('Synergy test team');
 await page.getByRole('button',{name:'Save team',exact:true}).click();
 await page.getByText('Synergy test team',{exact:true}).waitFor();
 await nav('Arena').click();
 const battlePicker=page.locator('.team-picker').first();
 await battlePicker.locator('.character-card').first().waitFor();
 for(const c of fixture.slice(0,3))await battlePicker.locator('.character-card').filter({hasText:c.name}).click();
 await page.locator('.synergy-panel').first().getByText('3 / 7 active synergies',{exact:true}).waitFor();
 await page.getByLabel('Player controls').selectOption('both');
 const starting=page.waitForResponse(r=>r.url().endsWith('/api/battles')&&r.request().method()==='POST'&&r.ok());
 await page.getByRole('button',{name:'Start battle'}).click();
 const result=await (await starting).json();
 assert.deepEqual(result.synergies.A.active.map(s=>s.id).sort(),['digital_precision','family_bonds','signal_network']);
 const marksman=result.units.find(u=>u.character===fixture[0].id);
 const hacker=result.units.find(u=>u.character===fixture[1].id);
 assert.deepEqual(marksman.synergy_mods,{attack:.03,defense:.03});
 assert.deepEqual(hacker.synergy_mods,{status_accuracy:.05,attack:.03,defense:.03});
 for(const title of ['Digital precision','Signal network','Family bonds'])await page.locator('.synergy-combat').getByText(title,{exact:false}).first().waitFor();
 await page.getByRole('button',{name:'Back to battle setup'}).click();
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium synergies preview, enable/disable, persistent team, faction, actual battle modifiers and combat badge; no JS errors or online requests');
}catch(e){console.error(errors,external);throw e}finally{await browser.close()}
