import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
page.setDefaultTimeout(75000);const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
try{
 const reg=await page.request.post(url+'/api/auth/register',{data:{username:'rivalries-browser',password:'integration-test-password',game_mode:'sandbox',module_id:'ascendant'}});assert.ok(reg.ok(),await reg.text());
 await page.goto(url,{waitUntil:'domcontentloaded'});await nav('Nemeses').waitFor();
 await nav('Nemeses').click();await page.getByRole('button',{name:'Discover rival',exact:true}).click();
 await page.locator('.rival-card').first().waitFor();await page.locator('.rival-detail').waitFor();
 await page.getByText('Private encounter art and lore',{exact:true}).click();
 await page.getByRole('button',{name:'Generate image',exact:true}).waitFor();
 console.log('Nav labels:',await page.locator('nav button').evaluateAll(bs=>bs.map(b=>b.getAttribute('aria-label'))));await page.locator('nav button').filter({hasText:/crisis|crises|krisen/i}).first().click();await page.getByRole('button',{name:'Start crisis',exact:true}).click();
 await page.locator('.rival-stages article').first().waitFor();assert.equal(await page.locator('.rival-stages article').count(),4);
 await page.getByRole('button',{name:'Start battle',exact:true}).waitFor();assert.ok(await page.getByRole('button',{name:'Start battle',exact:true}).isDisabled());
 await page.setViewportSize({width:480,height:900});await page.waitForTimeout(500);
 assert.equal(errors.length,0,errors.join('; '));assert.equal(external.length,0,external.join('; '));
 console.log('PASS Ascendant Nemeses and Crisis Events browser pages and local-only network');
}finally{await browser.close()}
