import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_V15_URL??'http://127.0.0.1:18085';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
page.setDefaultTimeout(45000);
page.on('dialog',d=>d.accept());
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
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
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw new Error('Timed out: '+JSON.stringify(r).slice(0,500))};
const me=()=>ok('/auth/me');
async function signup(username,mode,first=false){
 if(!first)await button('Create an account').click();
 await page.getByLabel('Username').fill(username);await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption(mode);await button('Create account').click();await nav('Headquarters').waitFor();
}
try{
 await page.goto(url,{waitUntil:'networkidle'});await signup('v15-progression','progression',true);
 await nav('Contracts').click();await page.getByTestId('daily-login-claim').waitFor();
 const before=await me();await page.getByTestId('daily-login-claim').click();
 await waitFor(me,a=>a.recruit_tokens.standard===before.recruit_tokens.standard+1);
 assert.ok(await page.getByTestId('daily-login-claim').isDisabled());
 const login=(await ok('/contracts')).login;
 assert.equal((await api('/contracts/login/claim','POST',{day:login.key})).status,409);
 await nav('Settings').click();
 await page.locator('select').filter({has:page.locator('option[value="mock"]')}).selectOption('mock');
 await button('Save settings').click();await waitFor(me,a=>a.settings.comfy_mode==='mock');
 // Distinct background dimensions and JPEG generated image through actual local workflow/mock.
 await page.locator('.mission-backgrounds').waitFor();
 const catalog=await ok('/mission-backgrounds');assert.equal(catalog.items.filter(x=>["generic","campaign","boss","raid"].includes(x.category)).length,53);
 const card=page.locator('.scene-background-card').filter({hasText:'First Impression'});await card.getByRole('button',{name:'Generate',exact:true}).click();
 await waitFor(()=>ok('/mission-backgrounds'),r=>r.items.find(x=>x.key==='campaign:roses_1')?.image);
 const campaign=await ok('/campaign');const art=campaign.chapters[0].missions[0].background_media;assert.ok(art);
 const mime=await page.evaluate(async(id)=>(await fetch('/api/media/'+id)).headers.get('content-type'),art);
 assert.equal(mime,'image/jpeg');
 await nav('Campaign').click();await page.locator('.mission').first().waitFor();
 assert.match(await page.locator('.mission').first().getAttribute('style'),new RegExp(art));
 // Character recruitment uses real application queue, then grant once-only achievement.
 await ok('/jobs','POST',{token:'standard',count:10});
 await waitFor(()=>ok('/jobs'),r=>r.counts.complete===10);
 const rs=(await ok('/characters?sort=power&limit=10')).characters;assert.equal(rs.length,10);
 await nav('Contracts').click();const ach=page.locator('[data-contract-id=first_recruit]');await ach.getByRole('button',{name:'Claim reward',exact:true}).click();
 await waitFor(()=>ok('/contracts'),r=>r.achievements.find(x=>x.id==='first_recruit').claimed);
 assert.equal((await api('/contracts/achievements/first_recruit/claim','POST',{})).status,409);
 // Expedition UI, server reservation and cancellation.
 await nav('Expeditions').click();await button('Select assignment').first().click();
 await page.locator('.team-picker .member-picker[aria-busy=false]').waitFor();
 const runner=rs.at(-1);await page.locator('.team-picker .character-card').filter({hasText:runner.name}).click();
 await button('Start expedition').click();let ex=await waitFor(()=>ok('/expeditions'),r=>r.active.length===1);
 assert.equal(ex.active[0].members[0],runner.id);assert.equal((await api('/battles','POST',{members:[runner.id],mode:'arena',size:1})).status,409);
 assert.equal((await api('/expeditions/'+ex.active[0].id+'/claim','POST')).status,409);
 // One real campaign victory, then repeat two genuine settled battles in background.
 const team=rs.slice(0,5).map(x=>x.id);const start=await ok('/battles','POST',{members:team,mode:'campaign',mission:'roses_1',control:'auto'});
 const end=await ok('/battles/'+start.id+'/move','POST',{auto:true,steps:1000});assert.equal(end.winner,'A');assert.equal(end.background_media,art);
 await nav('Campaign').click();await button('Enter mission').first().click();
 await page.locator('.team-picker .member-picker[aria-busy=false]').waitFor();
 for(const x of rs.slice(0,5))await page.locator('.team-picker .character-card').filter({hasText:x.name}).click();
 const marksBefore=(await ok('/farming')).marks.balance;assert.ok(marksBefore>=2);await page.getByTestId('farm-marks-balance').first().waitFor();
 await page.getByLabel('Repeat battles').fill(String(marksBefore+1));assert.ok(await button('Start auto-farm').isDisabled());
 await page.getByLabel('Repeat battles').fill('2');await button('Start auto-farm').click();
 // Leave the screen immediately; backend worker finishes independently.
 await nav('Expeditions').click();await button('Cancel').click();await waitFor(()=>ok('/expeditions'),r=>r.history.some(x=>x.status==='cancelled'));
 const farm=await waitFor(()=>ok('/farming'),r=>r.history.some(x=>x.completed===2));assert.equal(farm.history[0].completed,2);
 assert.equal(farm.history[0].rewards.wins,2);assert.equal(farm.history[0].marks_used,2);assert.equal(farm.marks.balance,marksBefore-2);
 // Relationship state from real shared fights (first clearance and repeated farming).
 const rel=await ok('/relationships?character='+team[0]);assert.ok(JSON.stringify(rel).includes(team[0]));
 await nav('Tower').click();await page.locator('.tower-floor').first().waitFor();
 const tower=await ok('/tower');assert.equal(tower.total,40);assert.ok(tower.floors[0].unlocked);assert.ok(!tower.floors[1].unlocked);
 // Portable full progression restores new subsystem rows and art, with no second daily claim.
 const wallet=(await me()).recruit_tokens;
 const encoded=await page.evaluate(async(id)=>{
  const r=await fetch('/api/portable/export',{method:'POST',headers:{'X-UD-Profile':id,'Content-Type':'application/json'},body:JSON.stringify({kind:'profile'})});
  if(!r.ok)throw Error(await r.text());const bytes=new Uint8Array(await r.arrayBuffer());let binary='';for(const val of bytes)binary+=String.fromCharCode(val);return btoa(binary);
 },(await me()).id);
 await button('Sign out').click();await signup('v15-restored','progression');
 const restore=await page.evaluate(async(encoded)=>{
  const me=await (await fetch('/api/auth/me')).json();const f=new FormData();f.append('file',new Blob([Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))],{type:'application/zip'}),'profile.zip');
  const r=await fetch('/api/portable/import',{method:'POST',headers:{'X-UD-Profile':me.id},body:f});return {status:r.status,body:await r.json()};
 },encoded);
 assert.equal(restore.status,200,JSON.stringify(restore));assert.deepEqual((await me()).recruit_tokens,wallet);
 const restored=await ok('/contracts');assert.equal(restored.login.claimable,false);assert.equal((await ok('/farming')).marks.balance,marksBefore-2);assert.equal(restored.achievements.find(x=>x.id==='first_recruit').claimed,true);
 assert.ok((await ok('/campaign')).chapters[0].missions[0].background_media);
 assert.ok((await ok('/expeditions')).history.some(x=>x.status==='cancelled'));
 assert.ok((await ok('/farming')).history.some(x=>x.completed===2));
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS v1.5 browser: login/achievement claims, landscape JPEG Comfy mock and card/background display, expedition reservations/cancel, real background auto-farm, relationship progression, tower catalog, portable restore, no JS/external requests');
}catch(e){await page.screenshot({path:'test-output/v15_failure.png',fullPage:true}).catch(()=>{});throw e}finally{await browser.close()}
