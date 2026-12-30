import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL||'http://127.0.0.1:18082';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('daily-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.getByRole('heading',{name:'Headquarters',exact:true}).waitFor();
 // Fixture roster development uses the ordinary Sandbox editor; currency is won in actual battles.
 await page.evaluate(async()=>{
  const me=await (await fetch('/api/auth/me')).json();
  const headers={'X-UD-Profile':me.id,'Content-Type':'application/json'};
  const call=async(path,method='GET',body)=>{const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});if(!r.ok)throw Error(await r.text());return r.json()};
  await call('/settings','PATCH',{comfy_mode:'mock'});
  await call('/examples','POST');
  const roster=await call('/characters?sort=power&limit=5'),members=[];
  for(const char of roster.characters){members.push(char.id);await call('/characters/'+char.id,'PATCH',{rank:6,level:120})}
  const market=await call('/market'),offer=market.offers.find(o=>o.slot==='gear_basic');
  for(let i=0;i<8;i++){
   const current=await call('/auth/me');if(current.points>=offer.cost.promotion&&current.training>=offer.cost.training)break;
   const b=await call('/battles','POST',{members,mode:'arena',rank:4,level:35,size:3,control:'auto',difficulty:'hard'});
   const result=await call('/battles/'+b.id+'/move','POST',{auto:true,steps:1000,revision:0});
   if(result.winner!=='A')throw Error('Fixture did not win');
  }
 });
 await page.locator('nav').getByRole('button',{name:'Black market',exact:true}).click();
 await page.getByRole('heading',{name:'Black Market',exact:true}).waitFor();
 await page.locator('.daily-offer').first().waitFor();
 assert.equal(await page.locator('.daily-offer').count(),4);
 await page.getByText('Sandbox uses unlimited recruitment. Token offers are hidden here.').waitFor();
 const marketBefore=await page.evaluate(async()=>await (await fetch('/api/market')).json());
 const offer=marketBefore.offers[0];
 const buying=page.waitForResponse(r=>r.url().endsWith('/api/market/buy')&&r.ok());
 await page.locator('.daily-offer').first().getByRole('button',{name:'Buy offer'}).click();
 const receipt=await (await buying).json();
 assert.deepEqual(receipt.reward.gear.bonuses,offer.item.bonuses);
 await page.locator('.daily-offer').first().getByText('Sold out',{exact:true}).waitFor();
 await page.screenshot({path:'test-output/daily-market-browser.png'});
 await page.locator('nav').getByRole('button',{name:'Bounties',exact:true}).click();
 await page.getByRole('heading',{name:'Daily Bounties',exact:true}).waitFor();
 await page.locator('.daily-bounty-card').first().waitFor();
 assert.equal(await page.locator('.daily-bounty-card').count(),3);
 await page.locator('.daily-bounty-card').first().getByRole('button',{name:'Fight bounty'}).click();
 await page.getByRole('heading',{name:'Battle configuration'}).waitFor();
 const team=page.locator('.team-picker').first();
 await team.getByLabel('Sort',{exact:true}).selectOption('power');
 await team.locator('.member-picker[aria-busy="false"]').waitFor();
 await team.locator('.character-card').first().waitFor();
 for(let i=0;i<5;i++)await team.locator('.character-card').nth(i).click();
 const starting=page.waitForResponse(r=>r.url().endsWith('/api/battles')&&r.request().method()==='POST'&&r.ok());
 await page.getByRole('button',{name:'Start battle'}).click();
 const b=await (await starting).json();assert.equal(b.mode,'bounty');
 await page.locator('.battle-stage').waitFor();
 const moving=page.waitForResponse(r=>r.url().endsWith('/move')&&r.ok());
 await page.getByRole('button',{name:'Instant'}).click();
 const result=await (await moving).json();
 await page.getByText('BATTLE REPORT',{exact:true}).waitFor({timeout:30000});
 assert.equal(result.bounty_eligible,true);assert.equal(result.rewards.loot[0].set_id,'rivals_mark');
 assert.equal(result.rewards.first_clear,true);
 await page.getByRole('button',{name:'Back to bounties',exact:true}).click();
 await page.getByRole('button',{name:'Practice bounty',exact:true}).waitFor();
 await page.screenshot({path:'test-output/daily-bounties-browser.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: limited-stock market purchase, fixed stats, sold-out state, daily bounty teams, team selection/combat, first-clear exclusive loot and practice unlock, offline/no JS errors');
}catch(e){
 console.error(e,errors,external);
 await page.screenshot({path:'test-output/daily-market-browser-failure.png'});
 throw e;
}finally{await browser.close()}
