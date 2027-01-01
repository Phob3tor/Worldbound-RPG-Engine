import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
const url=process.env.UD_TEST_URL??'http://127.0.0.1:18786';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});page.setDefaultTimeout(90000);
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url())&&!r.url().startsWith(url))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true}).first();
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await (await fetch('/api/auth/me')).json()).id;const h={'X-UD-Profile':profile};if(body!==undefined)h['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return [r.status,await r.json()]},{path,method,body});
const ok=async(...args)=>{const [s,r]=await api(...args);assert.ok(s<400,JSON.stringify(r));return r};
const signup=async(mode,first=false)=>{
 if(!first)await button('Create an account').click();
 await page.locator('input[name=module_id][value="decimal-recruitment"]').check();
 await page.getByLabel('Username',{exact:true}).fill('recruit-browser-'+Date.now());
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption(mode);
 await button('Create account').click();await page.locator('nav').waitFor();
};
const assertRank=async(panel,rank,expected,next=expected)=>{
 const card=panel.getByTestId('selected-recruitment-odds').locator('[data-rank="'+rank+'"]');
 await card.waitFor();assert.equal(Number(await card.getAttribute('data-probability')),expected);
 assert.equal(Number(await card.getAttribute('data-next-probability')),next);
};
try{
 await page.goto(url,{waitUntil:'domcontentloaded'});
 await signup('progression',true);
 await nav('Recruit').click();
 const panel=page.getByTestId('recruitment-probabilities');await panel.waitFor();
 const actual=await ok('/pity');assert.equal(actual.tokens.standard.probabilities['1'],64.5);
 await assertRank(panel,1,64.5);await assertRank(panel,2,30.5);await assertRank(panel,3,5);
 for(const rank of [4,5,6])await assertRank(panel,rank,0);
 assert.ok((await panel.innerText()).includes('64.5%'));
 assert.ok((await panel.innerText()).includes('Maximum rarity: 3★'));
 assert.ok((await panel.innerText()).includes('Guaranteed within 30 draws'));
 await panel.getByText('All token rarity probabilities',{exact:true}).click();
 const table=panel.locator('table');await table.waitFor();
 assert.equal(await table.locator('tbody tr').count(),6);
 await page.locator('.token-grid button').nth(5).click();
 await assertRank(panel,6,100);assert.ok((await panel.innerText()).includes('Always guaranteed'));
 // Isolated fixture only: move an earned token counter to the guarantee
 // boundary, then reopen the real UI. No probability formula in test UI.
 const profile=(await ok('/auth/me')).id;
 execFileSync('.venv/bin/python',['-c','import sys;from ud.db import Session,Account;\nwith Session() as db:\n a=db.get(Account,sys.argv[1]);a.settings={**a.settings,"pity_counts":{"standard":29}};db.commit()',profile],{env:process.env});
 await page.reload({waitUntil:'domcontentloaded'});await nav('Recruit').click();
 await assertRank(panel,1,64.5,0);await assertRank(panel,3,5,100);
 assert.ok((await panel.innerText()).includes('The next earned draw is protected.'));
 await nav('Settings').click();
 await button('Disable protection').click();
 await button('Enable protection').waitFor();
 await nav('Recruit').click();
 await assertRank(panel,1,64.5);
 assert.ok((await panel.innerText()).includes('Paused'));
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+3));
 await page.screenshot({path:'test-output/recruitment-119-mobile.png'});
 await page.setViewportSize({width:1440,height:1000});
 await button('Sign out').click();await signup('sandbox');
 await nav('Recruit').click();
 await assertRank(panel,1,64.5);assert.ok((await panel.innerText()).includes('Inactive in Sandbox'));
 await page.locator('.token-grid button').nth(9).click();
 assert.ok((await panel.innerText()).includes('Free-form Sandbox recruitment is separate'));
 await page.screenshot({path:'test-output/recruitment-119-sandbox.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: dynamic decimal variant, exact min/max and all six rows, guaranteed next-rank display, paused protection, Sandbox separation, mobile width and offline operation');
}catch(e){console.error(errors);console.error((await page.locator('body').innerText()).slice(0,5000));throw e}finally{await browser.close()}
