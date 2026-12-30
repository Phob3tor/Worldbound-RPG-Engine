import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_BROWSER_URL??'http://127.0.0.1:18096';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});
page.setDefaultTimeout(45000);
page.on('dialog',d=>d.accept());
const errors=[],external=[];
page.on('pageerror',e=>{errors.push(e.message);console.error(e.stack??e.message)});
page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{
 const profile=(await (await fetch('/api/auth/me')).json()).id;
 const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';
 const response=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});
 return {status:response.status,body:await response.json()};
},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw new Error('Timed out: '+JSON.stringify(r).slice(0,600))};
async function register(username,moduleId){
 await page.getByLabel('Username').waitFor();
 if(await button('Create an account').isVisible())await button('Create an account').click();
 await page.locator('.module-card-grid').waitFor();
 await page.locator('input[name=module_id][value="'+moduleId+'"]').check();
 await page.getByLabel('Username').fill(username);await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await button('Create account').click();
 await page.locator('nav').waitFor();
}

try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.locator('.module-card-grid').waitFor();
 assert.equal(await page.locator('.module-option').count(),4);
 await register('wb-arcane','arcane-realms');
 await nav('Guild Hall').waitFor();
 const content=await ok('/content');
 assert.equal(content.factions.length,16);assert.equal(content.classes.length,20);
 assert.ok(content.abilities.length>=300);assert.equal(Object.keys(content.compatibility_matrix).length,16);
 assert.equal(await page.locator('html').getAttribute('data-world-theme'),'custom');
 await page.screenshot({path:'test-output/worldbound-arcane-home.png'});
 await nav('Adventurers').click();await button('Create character').click();
 const editor=page.locator('.modal');
 const restricted=Object.entries(content.compatibility_matrix).find(([id,m])=>m.classes.length<20);
 await editor.getByLabel('Race',{exact:true}).selectOption(restricted[0]);
 assert.equal(await editor.getByLabel('Class',{exact:true}).locator('option').count(),restricted[1].classes.length);
 await button('Close',editor).click();
 const faction=Object.entries(content.compatibility_matrix).find(([id,m])=>m.classes.includes('summoner'))[0];
 let summoner;
 const summonIds=new Set(content.abilities.filter(a=>a.effects.some(e=>e.op==='summon')).map(a=>a.id));
 for(let i=0;i<12;i++){
  const c=await ok('/characters','POST',{overrides:{archetype:'summoner',faction_id:faction,rank:6,level:20},seed:8200+i});
  if(c.state.loadout.some(id=>summonIds.has(id))){summoner=c;break}
 }
 assert.ok(summoner,'A sandbox summoner with at least one summoning ability was generated');
 await nav('Guild Hall').click();await nav('Adventurers').click();
 await page.locator('.character-card').filter({hasText:summoner.name}).click();
 await page.locator('[data-testid=resource-profile]').waitFor();
 await button('Talents',page.locator('.modal')).click();
 const graph=page.locator('[data-testid=talent-graph]');await graph.waitFor();
 assert.ok(await graph.getByRole('tab').count()>=3);
 await graph.getByRole('button',{name:'Zoom in'}).click();await graph.getByRole('button',{name:'Fit graph'}).click();
 const eligible=graph.locator('[data-talent-id].available');
 if(await eligible.count()){await eligible.first().click();await button('Unlock talent',graph).click();await graph.locator('[data-talent-id].learned').first().waitFor()}
 await button('Close',page.locator('.modal')).click();
 // An active scenario is resumed through the visible UI; A has ample time to summon.
 const battle=await ok('/battles','POST',{members:[summoner.id],mode:'sandbox',control:'A',rank:1,level:1,size:2,seed:90123});
 await nav('Battle').click();await button('Resume').first().click();await page.locator('[data-testid=resource-bars]').first().waitFor();
 let b=await ok('/battles/'+battle.id);
 for(let i=0;i<8&&b.active!=='A0'&&b.status==='active';i++)b=await ok('/battles/'+battle.id+'/move','POST',{steps:1,auto:true,revision:b.revision??0});
 // Refresh the battle view after server-driven initial actions if needed.
 if(b.active==='A0'){
  const available=b.available.find(a=>summonIds.has(a.id));
  if(available){b=await ok('/battles/'+battle.id+'/move','POST',{ability:available.id,target:available.targets?.[0],revision:b.revision??0});assert.ok(b.units.some(u=>u.summon))}
 }
 await button('Back to battle setup').click();await button('Resume').first().click();await page.locator('[data-testid=resource-bars]').first().waitFor();
 if(b.units.some(u=>u.summon&&!u.summon_departed)){await page.locator('.summoned').first().waitFor();await page.screenshot({path:'test-output/worldbound-arcane-battle.png'})}
 await nav('Crafting Hall').click();const craft=page.locator('[data-testid=crafting-page]');await craft.waitFor();
 const recipes=await ok('/crafting');assert.equal(recipes.enabled,true);assert.ok(recipes.recipes.length>=10);
 // An instant generated-gear recipe starts and collects through the ordinary UI.
 const recipe=recipes.recipes.find(r=>r.result.kind==='gear'&&Object.keys(r.result.rarity_weights??{}).every(k=>Number(k)>=2))??recipes.recipes.find(r=>r.result.kind==='gear');
 assert.ok(recipe,'Module provides equipment crafting');
 const card=craft.locator('[data-recipe-id="'+recipe.id+'"]');await card.locator('.craft-recipe-select').click();
 await craft.getByLabel('Batch quantity').fill('2');
 await card.getByRole('button',{name:/Favorite recipe/}).click();
 await waitFor(()=>ok('/crafting'),r=>r.favorites.includes(recipe.id));
 await button('Preview crafting order',craft).click();await craft.locator('[data-testid=craft-preview]').waitFor();
 assert.ok(await button('Start crafting',craft).isEnabled());await button('Start crafting',craft).click();
 const job=await waitFor(()=>ok('/crafting'),r=>r.jobs.some(j=>j.recipe_id===recipe.id&&j.status==='ready'),Math.max(90000,(recipe.duration??0)*1000+10000));
 const readyJob=job.jobs.find(j=>j.recipe_id===recipe.id&&j.status==='ready');const jobCard=craft.locator('[data-craft-job="'+readyJob.id+'"]');await button('Collect',jobCard).click();
 await waitFor(()=>ok('/crafting'),r=>r.jobs.some(j=>j.id===readyJob.id&&j.status==='complete'));
 await page.screenshot({path:'test-output/worldbound-arcane-crafting.png'});
 const loot=await ok('/gear');const crafted=loot.items.find(i=>i.socket_slots?.length)??loot.items[0];assert.ok(crafted&&crafted.socket_slots?.length,'A recipe with rarity >=2 guarantees a socketed item');
 await nav('Vault').click();const gear=page.locator('[data-gear-id="'+crafted.id+'"]');await button('Forge',gear).click();
 const panel=page.locator('[data-testid=augmentation-panel]');await panel.waitFor();
 const augment=await ok('/gear/'+crafted.id+'/augmentation');
 const socket=augment.sockets.find(s=>s.candidates.some(c=>c.compatible&&c.affordable));
 assert.ok(socket,'Sandbox permits a socket component');
 if(socket){
  const pair=socket.candidates.find(c=>c.compatible&&c.affordable);
  await panel.getByLabel('Compatible socket components').selectOption(pair.id);await button('Preview socket change',panel).click();await panel.locator('[data-testid=augmentation-preview]').waitFor();await button('Apply modification',panel).click();
  await waitFor(()=>ok('/gear/'+crafted.id+'/augmentation'),x=>x.sockets.some(s=>s.component?.id===pair.id));
 }
 const enchant=augment.enchantments.find(e=>e.compatible&&e.affordable);
 assert.ok(enchant,'Crafted item has compatible enchantment options');
 if(enchant){await panel.getByLabel('Compare enchantments').selectOption(enchant.id);await button('Preview enchantment',panel).click();await panel.locator('[data-testid=augmentation-preview]').waitFor();await button('Apply modification',panel).click();await waitFor(()=>ok('/gear/'+crafted.id+'/augmentation'),x=>x.item.enchantments.some(e=>e.id===enchant.id))}
 await page.screenshot({path:'test-output/worldbound-arcane-augmentation.png'});
 await page.getByLabel('Close workshop').click();await nav('Settings').click();await page.locator('.asset-manager').waitFor();
 const art=(await ok('/mission-backgrounds')).items;
 for(const prefix of ['recipe:','resource:','summon:','enchantment:','component:','craft-station:'])assert.ok(art.some(x=>x.key.startsWith(prefix)),prefix);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS Arcane browser: theme, 16 races/20 classes, compatibility, resource profile, graph, battle resource bars, batch crafting, favorites, sockets and enchantments, asset types.');
}catch(e){console.error(errors);await page.screenshot({path:'test-output/worldbound-arcane-failure.png'}).catch(()=>{});throw e;}finally{await browser.close()}
