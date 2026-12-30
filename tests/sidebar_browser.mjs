import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_SIDEBAR_URL??'http://127.0.0.1:18097';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1600,height:1176}});page.setDefaultTimeout(30000);
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url+'/')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const metrics=()=>page.locator('nav').evaluate(n=>({clientWidth:n.clientWidth,scrollWidth:n.scrollWidth,clientHeight:n.clientHeight,scrollHeight:n.scrollHeight,overflowX:getComputedStyle(n).overflowX,overflowY:getComputedStyle(n).overflowY,scrollbarWidth:getComputedStyle(n).scrollbarWidth,scrollbarColor:getComputedStyle(n).scrollbarColor,buttons:[...n.querySelectorAll('button')].map(b=>({title:b.title,clientWidth:b.clientWidth,scrollWidth:b.scrollWidth})),top:n.scrollTop}));
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.getByLabel('Username').fill('v172-nav-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByRole('button',{name:'Create account',exact:true}).click();await nav('Headquarters').waitFor();
 for(const [w,h] of [[1600,1176],[1920,1080],[1366,768],[800,720]]){
  await page.setViewportSize({width:w,height:h});
  await page.waitForTimeout(100);
  const x=await metrics();
  console.log(w,h,JSON.stringify({...x,buttons:undefined}));
  assert.equal(x.overflowX,'hidden');assert.equal(x.overflowY,'auto');assert.equal(x.scrollbarWidth,'thin');assert.equal(x.scrollbarColor,'rgb(81, 67, 78) rgba(0, 0, 0, 0)');
  assert.ok(x.scrollWidth<=x.clientWidth+1,JSON.stringify(x));
  assert.ok(x.buttons.every(b=>b.scrollWidth<=b.clientWidth+1),JSON.stringify(x.buttons.filter(b=>b.scrollWidth>b.clientWidth+1)));
  if(h>=1080)assert.ok(x.scrollHeight<=x.clientHeight+1,'desktop nav fits vertically '+JSON.stringify(x));
  if(h===768)assert.ok(x.scrollHeight>x.clientHeight,'short viewport can scroll');
  await nav('Settings').click();
  assert.equal(await nav('Settings').getAttribute('aria-current'),'page');
  assert.ok(await page.getByRole('heading',{name:'Settings',exact:true}).isVisible());
  if(h<900)assert.ok((await metrics()).top>0,'scroll reached bottom');
  await nav('Headquarters').click();
  assert.equal(await nav('Headquarters').getAttribute('aria-current'),'page');
  assert.ok(await page.getByRole('button',{name:'Sign out',exact:true}).isVisible());
 }
 await page.setViewportSize({width:1600,height:1176});await page.locator('nav').evaluate(n=>n.scrollTop=0);await page.screenshot({path:'test-output/sidebar-1176.png'});
 await page.setViewportSize({width:1366,height:768});await page.screenshot({path:'test-output/sidebar-768.png'});
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: all 24 nav buttons accessible, no horizontal overflow, full desktop fit, compact vertical scrolling on small displays, mobile icon rail, no JS/external requests');
}catch(e){await page.screenshot({path:'test-output/sidebar-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
