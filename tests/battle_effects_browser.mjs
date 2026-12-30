import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL||'http://127.0.0.1:18000';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const pixels=()=>page.locator('canvas.battle-vfx').evaluate(el=>{
 const data=el.getContext('2d').getImageData(0,0,el.width,el.height).data;
 let count=0;for(let i=3;i<data.length;i+=4)if(data[i]>25)count++;return count;
});
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('vfx-test');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.getByRole('heading',{name:'Headquarters',exact:true}).waitFor();
 await page.getByRole('button',{name:'Import example roster'}).click();
 await page.waitForFunction(()=>document.querySelector('.metric')?.textContent?.includes('30'));
 await page.locator('nav').getByRole('button',{name:'Arena',exact:true}).click();
 const team=page.locator('.team-picker').first();
 await team.locator('.character-card').first().waitFor();
 for(let i=0;i<3;i++)await team.locator('.character-card').nth(i).click();
 await page.getByLabel('Player controls').selectOption('both');
 const starting=page.waitForResponse(r=>r.url().endsWith('/api/battles')&&r.request().method()==='POST'&&r.ok());
 await page.getByRole('button',{name:'Start battle'}).click();
 const battle=await (await starting).json();
 await page.locator('.battle-stage').waitFor();
 assert.equal(await pixels(),0);
 await page.getByLabel('Battle speed').selectOption('0.5');
 const active=battle.units.find(u=>u.id===battle.active),victim=battle.units.find(u=>u.side!==active.side);
 await page.locator('[data-combat-unit="'+victim.id+'"]').click();
 const moving=page.waitForResponse(r=>r.url().endsWith('/move')&&r.ok());
 await page.locator('.battle-ability b').filter({hasText:/^Basic Action$/}).click();
 const result=await (await moving).json();
 assert.equal(result.last_events[0].targets[0],victim.id);
 await page.waitForFunction(()=>{const el=document.querySelector('canvas.battle-vfx');const d=el.getContext('2d').getImageData(0,0,el.width,el.height).data;return d.some((v,i)=>i%4===3&&v>50)});
 assert.ok(await pixels()>100);
 await page.screenshot({path:'test-output/battle-effects-active.png'});
 await page.waitForTimeout(2100);assert.equal(await pixels(),0);
 // A historical/resumed battle must not replay the previous action.
 await page.getByRole('button',{name:'Back to battle setup'}).click();
 await page.getByRole('button',{name:'Resume',exact:true}).first().click();
 await page.locator('.battle-stage').waitFor();assert.equal(await pixels(),0);
 // Toggle disabled: static textual result remains; no canvas motion.
 await page.getByLabel('Battle effects').uncheck();
 await page.getByLabel('Battle speed').selectOption('0.5');
 const staticMove=page.waitForResponse(r=>r.url().endsWith('/move')&&r.ok());
 await page.getByRole('button',{name:'Step',exact:true}).click();await staticMove;
 await page.locator('.battle-vfx-caption.visible').waitFor();assert.equal(await pixels(),0);
 await page.getByLabel('Battle effects').check();
 // System reduced-motion also avoids animated canvas but still provides captions.
 await page.emulateMedia({reducedMotion:'reduce'});
 const reducedMove=page.waitForResponse(r=>r.url().endsWith('/move')&&r.ok());
 await page.getByRole('button',{name:'Step',exact:true}).click();await reducedMove;
 await page.locator('.battle-vfx-caption.visible').waitFor();
 assert.equal(await page.locator('canvas.battle-vfx').evaluate(el=>getComputedStyle(el).display),'none');
 await page.emulateMedia({reducedMotion:'no-preference'});
 await page.getByLabel('Battle speed').selectOption('5');
 const fastMove=page.waitForResponse(r=>r.url().endsWith('/move')&&r.ok());
 await page.getByRole('button',{name:'Step',exact:true}).click();await fastMove;
 await page.waitForTimeout(400);assert.equal(await pixels(),0);
 await page.getByRole('button',{name:'Instant'}).click();await page.getByText('BATTLE REPORT').waitFor({timeout:30000});
 assert.equal(await pixels(),0);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: actual manual hit, canvas pixels, clear, resume without replay, disabled animation, reduced motion, 5× and Instant, no external requests or JS errors');
}catch(e){console.error(e,errors,external);await page.screenshot({path:'test-output/battle-effects-failure.png'});throw e}finally{await browser.close()}
