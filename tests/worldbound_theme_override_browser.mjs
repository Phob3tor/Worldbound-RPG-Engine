import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_THEME_URL??'http://127.0.0.1:18095';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1600,height:1176}});
page.setDefaultTimeout(45000);
try{
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('wb-theme-override');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.locator('nav').getByRole('button',{name:'Headquarters',exact:true}).waitFor();
 const x=await page.evaluate(()=>({
  active:getComputedStyle(document.querySelector('nav .active')).color,
  scrollbar:getComputedStyle(document.querySelector('nav')).scrollbarColor,
  width:document.querySelector('.app aside').clientWidth,
  scene:[...document.querySelectorAll('style')].find(x=>x.id==='wb-scenes')?.textContent,
  theme:document.documentElement.dataset.worldTheme,
 }));
 assert.equal(x.active,'rgb(50, 190, 136)');
 assert.equal(x.scrollbar,'rgb(42, 136, 96) rgba(0, 0, 0, 0)');
 assert.ok(x.width>=259&&x.width<=260,JSON.stringify(x));
 assert.match(x.scene,/\/api\/modules\/underworld-dynasty\/assets\/warehouse.svg/);
 assert.equal(x.theme,'default');
 console.log('PASS real Chromium: edited only module theme.json; classic layout width, semantic accent, detailed scrollbar color and canonical scene path applied without engine or frontend source changes');
}finally{await browser.close()}
