import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_BROWSER_URL??'http://127.0.0.1:18125';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});
page.setDefaultTimeout(45000);
const errors=[];page.on('pageerror',e=>errors.push(e.message));
const button=name=>page.getByRole('button',{name,exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{
 const profile=(await (await fetch('/api/auth/me')).json()).id;
 const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';
 const response=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});
 return {status:response.status,body:await response.json()};
},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
try{
 await page.goto(url);await page.getByLabel('Username').waitFor();
 if(await button('Create an account').isVisible())await button('Create an account').click();
 await page.locator('input[name=module_id][value="ashes-of-humanity"]').check();
 await page.getByLabel('Username').fill('ashes-hazards-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await button('Create account').click();
 await page.locator('nav').waitFor();
 const content=await ok('/content');assert.equal(content.environment_enabled,true);
 const char=await ok('/characters','POST',{seed:1271,overrides:{rank:6,faction_id:'radborn'}});
 // Arena and Battle are labels in the shared navigation; allow module terms.
 const nav=page.locator('nav button');
 const labels=await nav.allTextContents();
 const index=labels.findIndex(x=>/arena|battle|skirmish/i.test(x)&&!/training/i.test(x));
 assert.ok(index>=0,labels.join(', '));await nav.nth(index).click();
 const mode=page.getByLabel('Mode',{exact:true});await mode.selectOption('arena');
 await page.getByLabel('Background',{exact:true}).selectOption('irradiated_quarry');
 const preview=page.locator('[data-testid=environment-preview]');await preview.filter({hasText:'Radiation Zone'}).waitFor();
 await page.locator('.team-picker').first().locator('.team-picker-card').filter({hasText:char.name}).click();
 await preview.locator('.environment-units').waitFor();assert.ok((await preview.textContent()).includes(char.name));
 await page.screenshot({path:'test-output/ashes-environment-preview.png'});
 await button('Start battle').click();
 const live=page.locator('[data-testid=battle-environment]');await live.filter({hasText:'Radiation Zone'}).waitFor();
 assert.ok(await live.locator('.environment-units').count());
 await page.screenshot({path:'test-output/ashes-environment-battle.png'});
 assert.equal(errors.length,0,errors.join('\n'));
 console.log('PASS Ashes browser: selecting scene and team updates preview; same hazard rendered during real battle.');
}finally{await browser.close()}
