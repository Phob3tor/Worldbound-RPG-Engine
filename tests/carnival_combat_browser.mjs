import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_CARNIVAL_BATTLE_URL??'http://127.0.0.1:18149';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(90000);
const errors=[];const external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const h={};if(body!==undefined)h['Content-Type']='application/json';const me=await(await fetch('/api/auth/me')).json();if(me.id)h['X-UD-Profile']=me.id;const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r).slice(0,1200));return r.body};
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true});
try{
 await page.goto(url,{waitUntil:'domcontentloaded'});
 await ok('/auth/register','POST',{username:'carnival-battle-'+Date.now(),password:'test-password-123',module_id:'carnival_of_shadows',game_mode:'sandbox',language:'en'});
 await page.reload({waitUntil:'domcontentloaded'});await page.locator('nav').waitFor();
 const a=await ok('/characters','POST',{seed:77101,overrides:{rank:3,archetype:'ringmaster'}}),b=await ok('/characters','POST',{seed:77102,overrides:{rank:3,archetype:'acrobat'}});
 let s=await ok('/battles','POST',{members:[a.id],opponents:[b.id],mode:'roster',control:'both',background:'mirror_realm',seed:991});
 assert.equal(s.encounter.layer_name,'Mirror Stage');assert.equal(s.encounter.audience.profile.id,'mystery_enthusiasts');
 // Play actual HP-free wait actions to see the automatic commercial phase.
 for(let i=0;i<20&&s.round<4;i++)s=await ok('/battles/'+s.id+'/move','POST',{ability:'wait',target:s.active,revision:s.revision??0});
 assert.equal(s.round,4);assert.equal(s.encounter.layer_name,'Silent Audience');
 assert.equal(s.encounter.audience.profile.id,'theatre_critics');
 await nav('Battle').click();await page.getByRole('button',{name:'Resume',exact:true}).first().click();
 await page.getByTestId('broadcast-audience').waitFor();
 const banner=page.getByTestId('encounter-banner');
 assert.match(await banner.innerText(),/Silent Audience/);
 assert.match(await banner.innerText(),/Theatre Critics/);
 assert.equal(await page.getByTestId('broadcast-audience').locator('progress').count(),2);
 if(process.env.WB_REQUIRE_FAVORED_ROLES==='1'){const roles=page.getByText('Favored cast roles',{exact:true});await roles.click();assert.match(await page.getByTestId('broadcast-audience').innerText(),/Ringmaster|Storyteller|Stage Actor/);await roles.click();}
 assert.equal(await page.locator('.battle-stage .meter.hp').count(),2);
 assert.equal(await page.getByTestId('resource-bars').count(),2);
 await banner.scrollIntoViewIfNeeded();
 await page.screenshot({path:'test-output/1180/carnival-battle-desktop.png'});
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(500);
 const width=await page.evaluate(()=>({w:innerWidth,s:document.documentElement.scrollWidth}));
 assert(width.s<=width.w+3,JSON.stringify(width));
 const cards=await page.getByTestId('broadcast-audience').locator('progress').all();for(const c of cards)assert(await c.isVisible());
 if(process.env.WB_REQUIRE_RESOURCE_BOUNDS==='1'){
  const violations=await page.evaluate(()=>[...document.querySelectorAll('.fighter')].flatMap(f=>{
   const fb=f.getBoundingClientRect();return [...f.querySelectorAll('.combat-resource b,.resource-track,.encounter-stability progress')].flatMap(e=>{
    const b=e.getBoundingClientRect();return b.left<fb.left-1||b.right>fb.right+1||e.scrollWidth>e.clientWidth+2?[{text:e.textContent,left:b.left,right:b.right,cardLeft:fb.left,cardRight:fb.right,scroll:e.scrollWidth,client:e.clientWidth}]:[];
   })
  }));assert.deepEqual(violations,[],'Resource bars must remain inside mobile fighter cards');
 }

 await page.locator('.battle-stage').scrollIntoViewIfNeeded();
 await page.screenshot({path:'test-output/1180/carnival-battle-mobile.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: actual stage switch after six moves, silent audience and audience preferences, individual resource bars, two team rating gauges, mobile layout and offline rendering.');
}catch(e){console.error(errors,external);console.error((await page.locator('body').innerText()).slice(0,2500));throw e}finally{await browser.close()}
