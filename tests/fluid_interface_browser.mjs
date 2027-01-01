import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const url=process.env.WB_FLUID_INTERFACE_URL??'http://127.0.0.1:18237';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const results=[];
try {
 for(const world of ['underworld-dynasty','tides-of-fortune','modern-horror']){
  const page=await browser.newPage({viewport:{width:1600,height:1000}});page.setDefaultTimeout(45000);
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url,{waitUntil:'domcontentloaded'});
  const response=await page.evaluate(async world=>{const r=await fetch('/api/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'fluid-'+world,password:'test-password-123',module_id:world,game_mode:'progression',language:'en'})});return {status:r.status,text:await r.text()}},world);
  assert(response.status<400,response.text);
  await page.reload({waitUntil:'domcontentloaded'});await page.locator('.fluid-navigation').waitFor();
  await page.locator('.fluid-dashboard').waitFor();
  await page.getByRole('button',{name:'Global search',exact:true}).click();
  await page.locator('.fluid-search-dialog input').fill('Rewards Center');
  await page.locator('.fluid-search-hit').first().waitFor();
  await page.keyboard.press('Escape');
  await page.locator('.fluid-search-dialog').waitFor({state:'hidden'});
  await page.locator('nav').getByRole('button',{name:'Settings',exact:true}).click();
  await page.locator('.fluid-preferences').waitFor();
  const saved=page.waitForResponse(r=>r.url().includes('/api/ui/preferences')&&r.request().method()==='PATCH'&&r.request().postDataJSON().rosterView==='list');
  await page.locator('.fluid-preferences select').first().selectOption('list');
  assert((await saved).ok());
  await page.reload({waitUntil:'domcontentloaded'});
  await page.locator('.fluid-preferences').waitFor();
  await page.waitForFunction(()=>document.querySelector('.fluid-preferences select')?.value==='list');
  await page.getByRole('button',{name:'Collapse navigation',exact:true}).click();
  await page.locator('.fluid-nav-collapsed').waitFor();
  await page.getByRole('button',{name:'Expand navigation',exact:true}).click();
  await page.locator('.fluid-nav-collapsed').waitFor({state:'detached'});
  if(process.env.WB_FLUID_TEST_SOURCE_CSS==='1')await page.addStyleTag({content:readFileSync('frontend/src/Fluid.css','utf8')});
  for(const w of [2560,1366,900,560,390]){
   await page.setViewportSize({width:w,height:900});await page.waitForTimeout(200);
   const widths=await page.evaluate(()=>({window:innerWidth,body:document.documentElement.scrollWidth}));
   results.push({world,width:w,overflow:widths.body-widths.window});
   if(widths.body-widths.window>2){console.log(await page.evaluate(()=>Array.from(document.querySelectorAll('body *')).filter(x=>x.getBoundingClientRect().right>innerWidth+2&&getComputedStyle(x).position!=='fixed').slice(0,20).map(x=>[x.tagName,x.className?.baseVal??x.className,x.getBoundingClientRect().right])));}
   assert(widths.body-widths.window<=2,JSON.stringify({world,widths}));
  }
  await page.screenshot({path:'test-output/fluid-interface-'+world+'.png'});
  assert.deepEqual(errors,[]);
  await page.close();
 }
 console.log(JSON.stringify(results));console.log('PASS 3 themes, search dialog, navigation, display restoration, 15 viewport checks');
}finally{await browser.close()}
