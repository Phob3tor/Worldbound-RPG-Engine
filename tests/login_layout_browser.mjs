import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_LOGIN_LAYOUT_URL??'http://127.0.0.1:18097';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:2048,height:1011}});page.setDefaultTimeout(90000);
const errors=[];page.on('pageerror',e=>errors.push(e.message));
const rect=()=>page.locator('.login-art').evaluate(el=>({top:el.getBoundingClientRect().top,bottom:el.getBoundingClientRect().bottom,height:el.getBoundingClientRect().height,position:getComputedStyle(el).position,scroll:window.scrollY,view:innerHeight,maxScroll:document.documentElement.scrollHeight-innerHeight}));
const checkDesktop=async(width,height,label)=>{
 await page.setViewportSize({width,height});await page.evaluate(()=>window.scrollTo(0,0));await page.waitForTimeout(100);
 let r=await rect();console.log(label,'top',JSON.stringify(r));
 assert.ok(Math.abs(r.top)<2,'brand rail must start at y=0, got '+r.top);
 assert.ok(Math.abs(r.height-height)<2,'brand rail must fill viewport');
 if(r.maxScroll>10){
  for(const scroll of [r.maxScroll/2,r.maxScroll]){
   await page.evaluate(y=>window.scrollTo(0,y),scroll);await page.waitForTimeout(100);
   const v=await rect();console.log(label,'scroll',JSON.stringify(v));assert.ok(v.scroll>0);assert.ok(Math.abs(v.top)<2,'brand rail shifted on scroll');assert.ok(Math.abs(v.bottom-height)<2,'brand rail does not cover viewport');
  }
 }
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2),false,'horizontal overflow');
};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.locator('.login.registering .module-option').nth(11).waitFor();
 assert.equal(await page.locator('.login.registering .module-option').count(),12);
 await checkDesktop(2048,1011,'registration screenshot size');await checkDesktop(1280,720,'registration laptop');
 await page.evaluate(()=>window.scrollTo(0,0));await page.setViewportSize({width:430,height:900});await page.waitForTimeout(100);let r=await rect();assert.equal(r.position,'relative');assert.ok(r.height<900);assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2),false);await page.getByRole('button',{name:'Create account',exact:true}).scrollIntoViewIfNeeded();assert.ok(await page.getByRole('button',{name:'Create account',exact:true}).isVisible());
 await page.setViewportSize({width:2048,height:1011});await page.getByRole('button',{name:'Already have an account?',exact:true}).click();
 await page.locator('.login:not(.registering)').waitFor();
 await checkDesktop(2048,1011,'sign-in');
 await page.locator('.login-modules summary').click();await page.locator('.login-modules .module-overview-grid').waitFor();
 await checkDesktop(1280,720,'sign-in expanded modules');await page.evaluate(()=>window.scrollTo(0,0));await page.getByRole('button',{name:'Global image management',exact:true}).click();await page.getByTestId('global-art-manager').waitFor();await page.getByRole('button',{name:'Close',exact:true}).click();
 assert.deepEqual(errors,[]);console.log('PASS registration and sign-in desktop rail, scrolling, mobile layout and global artwork dialog');
}catch(e){await page.screenshot({path:'test-output/login-layout-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
