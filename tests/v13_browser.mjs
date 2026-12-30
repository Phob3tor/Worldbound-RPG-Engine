import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';

const url=process.env.UD_V13_URL??'http://127.0.0.1:18083';
const browser=await chromium.launch({
 executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),
 args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'],
});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
page.setDefaultTimeout(30000);
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{
 const profile=(await (await fetch('/api/auth/me')).json()).id;
 const headers={'X-UD-Profile':profile};
 if(body!==undefined)headers['Content-Type']='application/json';
 const response=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});
 if(!response.ok)throw new Error(method+' '+path+' '+response.status+': '+await response.text());
 return response.json();
},{path,method,body});
const action=async(path,act,method='POST')=>{
 const pending=page.waitForResponse(r=>new URL(r.url()).pathname===('/api'+path)&&r.request().method()===method,{timeout:120000});
 await act();
 const response=await pending;
 if(!response.ok())throw new Error(method+' '+path+' failed: '+await response.text());
 return response.json();
};
const getDetail=id=>api('/characters/'+id);
const getGear=id=>api('/gear/'+id);
const account=()=>api('/auth/me');
const waitFor=async(fn,test,timeout=30000)=>{
 const deadline=Date.now()+timeout;
 let value;
 do {value=await fn();if(test(value))return value;await page.waitForTimeout(300)} while(Date.now()<deadline);
 throw new Error('Timed out waiting for condition; last result: '+JSON.stringify(value).slice(0,1000));
};
const openRoster=async(c)=>{
 await nav('Roster').click();
 await page.locator('.character-card').filter({hasText:c.name}).click();
 await page.getByText('PERSONNEL DOSSIER',{exact:true}).waitFor();
};
const selectTeam=async(fixture)=>{
 const team=page.locator('.team-picker').first();
 await team.locator('.member-picker[aria-busy=false]').waitFor();
 for(const c of fixture)await team.locator('.character-card').filter({hasText:c.name}).click();
 assert.equal(await team.locator('.team-picker-chip').count(),fixture.length);
};
async function setup(){
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('v13-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await button('Create account').click();
 await nav('Headquarters').waitFor();
 await nav('Settings').click();
 await page.locator('select').filter({has:page.locator('option[value="mock"]')}).selectOption('mock');
 // Enable the local mock service through the same Settings UI the user uses.
 await action('/settings',()=>button('Save settings').click(),'PATCH');
 await page.getByText('MOCK — NO AI INFERENCE',{exact:true}).waitFor();
 const fixture=[];
 for(const [i,archetype] of ['marksman','hacker','bodyguard','brawler','medic'].entries()){
  const identity={first_name:'Raid',last_name:archetype,biography:'Fixture biography.',personality:'Kind',motivation:'Test'};
  const c=await api('/characters','POST',{seed:100+i,overrides:{archetype,rank:6},identity});
  fixture.push(await api('/characters/'+c.id,'PATCH',{level:150,aptitude:Object.fromEntries(['strength','vitality','agility','dexterity','intelligence','perception','charisma','endurance','willpower'].map(k=>[k,30]))}));
 }
 return fixture;
}

try {
 const fixture=await setup();
 console.log('PASS mock-mode settings + five fully developed browser fixtures');
 // Feature workflows are intentionally through visible controls, and validated
 // with read-only API requests to distinguish persisted state from rendered UI.
 // TALENTS
 const talentRecruit=await api('/characters','POST',{
  seed:909,overrides:{archetype:'medic',rank:1},
  identity:{first_name:'Talent',last_name:'Medic',biography:'Fixture biography.',personality:'Kind',motivation:'Test'}
 });
 await openRoster(talentRecruit);
 await button('Talents').click();
 await page.getByRole('heading',{name:'Talent tree',exact:true}).waitFor();
 const talent=page.locator('[data-talent-id="medic_restoration_1"]');
 await talent.waitFor();
 const allocated=await action('/characters/'+talentRecruit.id+'/talents/allocate',()=>button('Unlock talent',talent).click());
 assert.equal(allocated.stats.healing_power,.025);
 assert.equal(allocated.talents.remaining,0);
 assert.equal(allocated.talents.allocations.medic_restoration_1,1);
 const persistedTalent=await getDetail(talentRecruit.id);
 assert.equal(persistedTalent.stats.healing_power,.025);
 // The unlocked node and stat survive a browser reload.
 await page.reload({waitUntil:'networkidle'});
 await openRoster(talentRecruit);
 await button('Talents').click();
 await talent.waitFor();
 assert.equal((await getDetail(talentRecruit.id)).stats.healing_power,.025);
 await page.locator('[data-talent-id="medic_restoration_1"].learned').waitFor();
 assert.equal(await talent.getByRole('button',{name:'Upgrade talent',exact:true}).isEnabled(),false);
 assert.equal((await api('/characters/'+talentRecruit.id+'/talents')).remaining,0);
 page.once('dialog',d=>d.accept());
 const resetTalent=await action('/characters/'+talentRecruit.id+'/talents/reset',()=>button('Reset talents').click());
 assert.equal(resetTalent.stats.healing_power??0,0);
 assert.equal(resetTalent.talents.remaining,1);
 await button('Unlock talent',talent).waitFor();
 await button('Close').click();
 console.log('PASS talent unlock and authoritative healing stat, reload persistence, reset/refund');
 // RAIDS
 const beforeRaid=await api('/raids');
 assert.ok(beforeRaid.raids.length>=3);
 const firstRaid=beforeRaid.raids[0];
 assert.equal(firstRaid.id,'fractured_museum');
 assert.equal(firstRaid.unlocked,true);
 await nav('Raids').click();
 await page.getByRole('heading',{name:'Raid expeditions',exact:true}).waitFor();
 await button('Enter raid').first().click();
 await selectTeam(fixture);
 const preRaidAccount=await account(),preRaidGear=await api('/gear');
 const createdRaid=await action('/battles',()=>button('Start battle').click());
 assert.equal(createdRaid.mode,'raid');
 assert.equal(createdRaid.raid?.stage??createdRaid.raid_stage,1);
 const raidPath='/battles/'+createdRaid.id;
 const raidStage=s=>s.raid?.stage??s.raid_stage;
 const instant=async()=>{
  const moving=page.waitForResponse(r=>new URL(r.url()).pathname===('/api'+raidPath+'/move')&&r.request().method()==='POST'&&r.request().postDataJSON()?.steps===1000);
  await button('Instant').click();
  const r=await moving;if(!r.ok())throw new Error('Raid move failed: '+await r.text());
  return r.json();
 };
 await page.locator('.raid-combat-banner').waitFor();
 const stage2=await instant();
 assert.equal(stage2.id,createdRaid.id);
 assert.equal(stage2.status,'active');
 assert.equal(raidStage(stage2),2);
 assert.equal((await api('/gear')).total,preRaidGear.total);
 assert.equal((await account()).training,preRaidAccount.training);
 // Interrupted raid must resume at the same stage, not reroll or reset.
 await page.reload({waitUntil:'networkidle'});
 await nav('Raids').click();
 await button('Enter raid').first().click();
 await button('Resume').click();
 await page.locator('.raid-combat-banner').getByText('Stage 2/3',{exact:true}).waitFor();
 const resumed=await api(raidPath);
 assert.equal(resumed.id,createdRaid.id);
 assert.equal(raidStage(resumed),2);
 const stage3=await instant();
 assert.equal(stage3.status,'active');assert.equal(raidStage(stage3),3);
 assert.equal((await api('/gear')).total,preRaidGear.total);
 const conquered=await instant();
 assert.equal(conquered.status,'complete');assert.equal(conquered.winner,'A');
 assert.equal(conquered.rewards.loot.length,3);
 assert.equal(conquered.rewards.loot[0].set_id,'museum_relics');
 await page.getByRole('heading',{name:'Team A victorious',exact:true}).waitFor();
 assert.equal(await page.locator('.loot-result-card').count(),3);
 const settledGear=await api('/gear'),settledAccount=await account();
 assert.equal(settledGear.total,preRaidGear.total+3);
 assert.ok(settledAccount.training>preRaidAccount.training);
 assert.ok((await api('/raids')).raids[1].unlocked);
 // Reload and revisit the report without granting loot or resources again.
 await page.reload({waitUntil:'networkidle'});
 await nav('Raids').click();
 await button('Enter raid').first().click();
 await button('View result').click();
 await page.getByRole('heading',{name:'Team A victorious',exact:true}).waitFor();
 assert.equal((await api('/gear')).total,settledGear.total);
 assert.equal((await account()).training,settledAccount.training);
 console.log('PASS three-stage raid, stage-2 resume after reload, final loot/unlock exactly once');
 // EQUIPMENT
 const gallery=await waitFor(()=>api('/gear'),d=>d.items.length===3&&d.items.every(x=>x.generation?.status==='complete'),120000);
 const target=[...gallery.items].sort((a,b)=>a.rarity-b.rarity||a.level-b.level)[0];
 const salvage=gallery.items.filter(x=>x.id!==target.id);
 assert.ok(gallery.items.every(x=>x.image&&x.description.includes('[MOCK]')));
 await nav('Inventory').click();
 const gearCard=id=>page.locator('[data-gear-id="'+id+'"]');
 await gearCard(target.id).locator('img').waitFor();
 for(const item of salvage){
  const c=gearCard(item.id);
  await c.locator('img').waitFor();
  page.once('dialog',d=>d.accept());
  const dismantled=await action('/gear/'+item.id+'/dismantle',()=>button('Dismantle',c).click());
  assert.equal(dismantled.ok,true);assert.ok(dismantled.materials.components>0);
  await c.waitFor({state:'detached'});
 }
 assert.equal((await api('/gear')).total,1);
 // Improve actual equipped stats, not only the inventory card.
 await page.getByLabel('Equip character',{exact:true}).selectOption(fixture[0].id);
 const equipped=await action('/gear/equip',()=>button('Equip',gearCard(target.id)).click());
 assert.equal(equipped.state.equipment[target.slot].id,target.id);
 await gearCard(target.id).locator('.gear-owner').waitFor();
 await button('Equipment workshop',gearCard(target.id)).click();
 const workshopPath='/gear/'+target.id+'/workshop';
 const starting=await api(workshopPath);
 assert.equal(starting.preview.revision,0);
 assert.equal(starting.preview.upgrade.affordable,true);
 const upgraded=await action('/gear/'+target.id+'/upgrade',()=>button('Enhance +1').click());
 assert.equal(upgraded.item.upgrade_level,1);
 assert.equal(upgraded.preview.revision,1);
 assert.deepEqual(upgraded.item.bonuses,starting.preview.upgrade.next_bonuses);
 assert.deepEqual((await getDetail(fixture[0].id)).state.equipment[target.slot].bonuses,upgraded.item.bonuses);
 for(const [k,v] of Object.entries(starting.preview.upgrade.cost.materials))assert.equal(upgraded.preview.balance.materials[k],starting.preview.balance.materials[k]-v);
 assert.equal(upgraded.preview.balance.training,starting.preview.balance.training-starting.preview.upgrade.cost.training);
 // Reroll one allowed affix, preserving every unrelated affix and the same art.
 assert.equal(upgraded.preview.reroll.affordable,true);
 const chosen=upgraded.preview.reroll.options[0].affix;
 await page.getByLabel('Affix to reroll',{exact:true}).selectOption(chosen);
 page.once('dialog',d=>d.accept());
 const rerolled=await action('/gear/'+target.id+'/reroll',()=>button('Reroll affix').click());
 assert.equal(rerolled.item.reroll_count,1);
 assert.equal(rerolled.item.upgrade_level,1);
 assert.equal(rerolled.preview.revision,2);
 assert.equal(rerolled.item.image,target.image);
 for(const [k,v] of Object.entries(upgraded.item.bonuses))if(k!==chosen)assert.equal(rerolled.item.bonuses[k],v);
 assert.deepEqual((await getDetail(fixture[0].id)).state.equipment[target.slot].bonuses,rerolled.item.bonuses);
 await page.reload({waitUntil:'networkidle'});
 await nav('Inventory').click();
 await gearCard(target.id).locator('.gear-owner').waitFor();
 await button('Equipment workshop',gearCard(target.id)).click();
 const restoredWorkshop=await api(workshopPath);
 assert.equal(restoredWorkshop.preview.revision,2);
 assert.deepEqual(restoredWorkshop.item.bonuses,rerolled.item.bonuses);
 assert.deepEqual(restoredWorkshop.preview.balance,rerolled.preview.balance);
 await button('Close workshop').click();
 console.log('PASS loot artwork/lore via mock, two dismantles, equip, enhance, affix reroll, resource accounting, persisted workshop and equipped stats');
 // ENEMY PORTRAITS
 const activeRosterCount=(await api('/characters')).total;
 const customEnemy=await api('/characters','POST',{
  seed:909,enemy:true,overrides:{archetype:'enforcer',rank:1},
  identity:{first_name:'Portrait',last_name:'Enemy',biography:'Fixture biography.',personality:'Kind',motivation:'Test'}
 });
 assert.equal(customEnemy.portrait,null);
 await nav('Settings').click();
 await page.getByRole('heading',{name:'Enemy portraits',exact:true}).waitFor();
 const beforePortraits=await api('/enemy-portraits');
 assert.equal(beforePortraits.categories.custom.missing,1);
 const recruitQueueCount=(await api('/jobs')).jobs.length;
 page.once('dialog',d=>d.accept()); // Approve the new estimated bulk-generation size.
 const queued=await action('/enemy-portraits/queue',()=>button('Generate all missing enemy portraits').click());
 assert.ok(queued.added>0);
 const enemyWithArt=await waitFor(()=>getDetail(customEnemy.id),c=>!!c.portrait,120000);
 // The full library is large. Confirm cancellation of jobs which have not
 // begun, then use the already generated custom portrait in a real fight.
 const cancel=button('Cancel waiting portraits');
 await cancel.waitFor();
 page.once('dialog',d=>d.accept());
 const cancelled=await action('/enemy-portraits/cancel',()=>cancel.click());
 assert.ok(cancelled.cancelled>0);assert.equal(cancelled.queued,0);
 assert.equal((await api('/characters')).total,activeRosterCount);
 assert.equal((await api('/jobs')).jobs.length,recruitQueueCount);
 await page.reload({waitUntil:'networkidle'});
 await nav('Settings').click();
 await page.getByRole('heading',{name:'Enemy portraits',exact:true}).waitFor();
 assert.equal((await getDetail(customEnemy.id)).portrait,enemyWithArt.portrait);
 assert.equal((await api('/enemy-portraits')).categories.custom.ready,1);
 await nav('Arena').click();
 await selectTeam([fixture[0]]);
 await page.getByLabel('Use saved enemy library').check();
 const opponentPicker=page.locator('.team-picker').nth(1);
 await opponentPicker.locator('.character-card').filter({hasText:customEnemy.name}).click();
 const enemyBattle=await action('/battles',()=>button('Start battle').click());
 assert.equal(enemyBattle.units.find(x=>x.side==='B').portrait,enemyWithArt.portrait);
 const portrait=page.locator('.side-B .fighter-art img');
 await portrait.waitFor();
 await page.waitForFunction(()=>{const p=document.querySelector('.side-B .fighter-art img');return p?.complete&&p.naturalWidth>0});
 assert.ok((await portrait.getAttribute('src')).includes(enemyWithArt.portrait));
 await page.reload({waitUntil:'networkidle'});
 await nav('Arena').click();
 await button('Resume').click();
 await portrait.waitFor();
 assert.ok((await portrait.getAttribute('src')).includes(enemyWithArt.portrait));
 console.log('PASS manual enemy portrait generation and cancellation via Settings, no added recruits, real cached battle portrait survives reload');
 assert.deepEqual(errors,[]);
 assert.deepEqual(external,[]);
 console.log('PASS offline requests and no uncaught browser errors');
} catch(e) {
 console.error(e,{errors,external});
 await page.screenshot({path:'test-output/v13-browser-failure.png',fullPage:true}).catch(()=>{});
 throw e;
} finally {await browser.close()}
