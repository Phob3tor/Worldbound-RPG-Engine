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
 await register('wb-arcane-augmentation','arcane-realms');
 await nav('Guild Hall').waitFor();
 const recipes=await ok('/crafting');
 const recipe=recipes.recipes.find(r=>r.result.kind==='gear'&&Object.keys(r.result.rarity_weights??{}).every(k=>Number(k)>=2));
 const plan=await ok('/crafting/preview','POST',{recipe:recipe.id,batch:1});
 assert.ok(plan.can_craft);
 const job=await ok('/crafting/start','POST',{recipe:recipe.id,batch:1,preview_token:plan.preview_token});
 await waitFor(()=>ok('/crafting'),r=>r.jobs.some(x=>x.id===job.id&&x.status==='ready'));
 await ok('/crafting/'+job.id+'/collect','POST',{});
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
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);console.log('PASS Arcane actual browser socket and enchant preview/application, extended asset manager.');
}catch(e){console.error(errors);await page.screenshot({path:'test-output/worldbound-arcane-augment-failure.png'}).catch(()=>{});throw e;}finally{await browser.close()}
