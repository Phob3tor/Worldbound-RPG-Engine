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
 await register('wb-arena','arena-of-empires');
 await nav('Ludus').waitFor();
 const arena=await ok('/content');
 assert.equal(arena.factions.length,12);assert.equal(arena.classes.length,14);
 assert.equal(arena.equipment_slots.length,10);
 assert.ok(arena.groupings.some(g=>g.id==='faction'&&g.members.length===12));
 const gladiator=await ok('/characters','POST',{overrides:{archetype:'murmillo',faction_id:'romans',rank:6,gender:'female'},seed:6619});
 assert.equal(gladiator.groups.faction,'romans');
 assert.ok(gladiator.fame&&gladiator.fame.points===0);
 await nav('Gladiators').click();
 await page.locator('.character-card').filter({hasText:gladiator.name}).click();
 await page.locator('[data-testid=fame-panel]').waitFor();
 await button('Talents',page.locator('.modal')).click();
 const graph=page.locator('[data-testid=talent-graph]');await graph.waitFor();
 assert.equal(await graph.getByRole('tab').count(),5);
 assert.ok(await graph.locator('[data-talent-id]').count()>5);
 await graph.getByRole('button',{name:'Zoom in'}).click();await graph.getByRole('button',{name:'Fit graph'}).click();
 const nodes=graph.locator('[data-talent-id].available');
 if(await nodes.count()){await nodes.first().click();await button('Unlock talent',graph).click();await graph.locator('[data-talent-id].learned').first().waitFor()}
 const node=graph.locator('[data-talent-id]').last();await node.click();
 await graph.locator('[data-testid=talent-node-detail]').waitFor();
 await page.screenshot({path:'test-output/worldbound-arena-talents.png'});
 await button('Close',page.locator('.modal')).click();await nav('Armory').click();
 await page.getByLabel('Equipment category').waitFor();assert.ok(await page.getByLabel('Equipment category').locator('option').count()>5);
 const archer=await ok('/characters','POST',{overrides:{archetype:'sagittarius',faction_id:'greeks',rank:6},seed:6620});
 const trainingBattle=await ok('/battles','POST',{members:[gladiator.id,archer.id],mode:'campaign',mission:'first_sand',control:'auto'});
 const result=await ok('/battles/'+trainingBattle.id+'/move','POST',{auto:true,steps:1000});assert.equal(result.winner,'A');
 await ok('/inventory/buy','POST',{item:'practice_bow'});
 await ok('/inventory/equip','POST',{character:archer.id,item:'practice_bow',slot:'main_hand'});
 await nav('Gladiators').click();await nav('Armory').click();
 await page.getByLabel('Equip character').selectOption(archer.id);
 await page.locator('[data-slot=off_hand] [data-occupied-slot=true]').waitFor();
 assert.equal(await page.locator('.gear-slots [data-slot]').count(),10);
 await button('Preview automatic equipment').click();
 await page.locator('.auto-equip-panel').getByRole('button',{name:'Apply automatic equipment'}).waitFor();
 await page.screenshot({path:'test-output/worldbound-arena-equipment.png'});

 await nav('Settings').click();await page.locator('.asset-manager').waitFor();
 const assets=(await ok('/mission-backgrounds')).items;
 assert.ok(assets.some(x=>x.key.startsWith('talent:')));assert.ok(assets.some(x=>x.key.startsWith('fame:')));
 await page.screenshot({path:'test-output/worldbound-arena-assets.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]); console.log('PASS Arena real browser: data-driven nations/classes/slots/fame, graph, generation categories.');
}catch(e){console.error(errors);await page.screenshot({path:'test-output/worldbound-arena-failure.png'}).catch(()=>{});throw e;}finally{await browser.close()}
