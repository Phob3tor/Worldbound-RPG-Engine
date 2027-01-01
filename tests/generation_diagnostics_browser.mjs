import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const url=process.env.WB_DIAG_URL??'http://127.0.0.1:18087';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000},acceptDownloads:true});
page.setDefaultTimeout(45000);page.on('dialog',d=>d.accept());const errors=[];page.on('pageerror',e=>errors.push(e.message));
const control=page.locator('.generation-studio'),tab=name=>control.getByRole('tab',{name,exact:true});
const label=(name,scope=control)=>scope.getByLabel(name,{exact:true});
const button=(name,scope=control)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await (await fetch('/api/auth/me')).json()).id;const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(500)}throw Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try {
 await page.goto(url,{waitUntil:'networkidle'});await page.locator('.module-card-grid').waitFor();await page.locator('input[name=module_id][value="modern-horror"]').check();
 await page.getByLabel('Username',{exact:true}).fill('wb-diagnostics');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByLabel('Game mode').selectOption('sandbox');await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.locator('nav').getByRole('button',{name:'Settings',exact:true}).click();await control.waitFor();await tab('Setup assistant').click();await label('Mode').selectOption('mock');await button('Save and test connection').click();await waitFor(()=>ok('/auth/me'),r=>r.settings.comfy_mode==='mock');
 await tab('FLUX test lab').click();await label('Portrait subject').selectOption('structured');await control.locator('.gs-subject-box select').first().selectOption('werewolves');await label('Subtype').selectOption('moonbound');await label('Manifestation').selectOption('hybrid lupine form');await label('Seed').fill('13');await label('Compare original and updated prompts').check();
 await button('Preview workflow and prompt').click();const diagnostic=control.getByTestId('prompt-diagnostics');await diagnostic.waitFor();assert.match(await diagnostic.innerText(),/fur|lupine|wolf/i);assert.ok(await diagnostic.locator('.gs-prompt').count()>=2);
 const download=page.waitForEvent('download');await button('Export resolved API workflow',diagnostic).click();const exported=await download;const graph=JSON.parse(await fs.readFile(await exported.path(),'utf8'));assert.match(JSON.stringify(graph),/fur|lupine|wolf/i);assert.doesNotMatch(JSON.stringify(graph),/host\.docker\.internal/);
 await button('Generate test images (2)').click();const tests=await waitFor(()=>ok('/flux/tests'),r=>r.tests.filter(j=>j.status==='complete').length>=2);assert.equal(new Set(tests.tests.map(j=>j.payload.request.seed)).size,1);assert.ok(tests.tests.some(j=>j.payload.request.legacy_prompt===true));
 await page.getByTestId('generation-timing-all').waitFor();
 const created=await ok('/characters','POST',{overrides:{faction_id:'werewolves',subtype:'moonbound',form:'hybrid lupine form',rank:1},seed:425});const c=await ok('/characters/'+created.id);const me=await ok('/auth/me');const rosterLabel=me.module?.terminology?.en?.Roster??me.module?.locales?.en?.Roster??'Roster';
 await page.locator('nav').getByRole('button',{name:rosterLabel,exact:true}).click();await page.locator('.character-card').filter({hasText:c.name}).click();const modal=page.locator('.modal');await button('Edit',modal).click();await modal.getByLabel('Regeneration seed',{exact:true}).selectOption('original');await button('Generate portrait',modal).click();
 const after=await waitFor(()=>ok('/characters/'+c.id),r=>!!r.portrait);for(const field of ['name','level','rank','archetype','species','subtype','form'])assert.equal(after[field],c[field],field);for(const key of ['identity','equipment','abilities','xp','loadout'])assert.deepEqual(after.state[key],c.state[key],key);
 const timing=await ok('/generation/timing?namespace=all');assert.ok(timing.total>=1);assert.ok(timing.produced_images>=0);assert.ok(Array.isArray(timing.categories));
 await button('Close',modal).click();
 // The shared boss plan survives queue limits and honors the same seed.
 const enemies=await ok('/enemy-portraits'),boss=enemies.items.find(i=>i.kind==='boss'&&!i.image);assert.ok(boss);
 await ok('/enemy-portraits/queue','POST',{keys:[boss.key]});const old=(await waitFor(()=>ok('/enemy-portraits'),r=>r.items.find(i=>i.key===boss.key)?.status==='complete')).items.find(i=>i.key===boss.key);
 await page.locator('nav').getByRole('button',{name:'Settings',exact:true}).click();const enemyPanel=page.locator('.enemy-portraits');await enemyPanel.waitFor();await enemyPanel.getByText('Browse enemy portraits',{exact:false}).click();await enemyPanel.getByLabel('Regeneration seed',{exact:true}).selectOption('original');await enemyPanel.getByLabel('Asset category',{exact:true}).selectOption('boss');await enemyPanel.getByLabel('Search assets',{exact:true}).fill(boss.key);const card=enemyPanel.locator('.scene-background-card').filter({hasText:boss.label});await card.first().getByRole('checkbox').check();await enemyPanel.getByRole('button',{name:/Regenerate selected portraits/}).click();
 const newer=(await waitFor(()=>ok('/enemy-portraits'),r=>r.items.find(i=>i.key===boss.key)?.image!==old.image&&r.items.find(i=>i.key===boss.key)?.status==='complete')).items.find(i=>i.key===boss.key);assert.equal(newer.seed,old.seed);const progress=enemyPanel.getByTestId('generation-timing-enemy');await progress.getByRole('progressbar',{name:'Overall progress'}).waitFor();await progress.getByText('Progress by asset category',{exact:false}).click();await progress.getByRole('progressbar',{name:'Boss portrait',exact:true}).waitFor();
 assert.deepEqual(errors,[]);await page.screenshot({path:'test-output/generation-diagnostics-browser.png'});console.log('PASS structured FLUX diagnostics, export, original/updated fixed-seed tests, portrait-only character preservation, generation timing and shared boss regeneration plan');
} finally {await browser.close()}
