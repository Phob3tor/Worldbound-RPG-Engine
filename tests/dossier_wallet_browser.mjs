import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_BROWSER_URL??'http://127.0.0.1:18097';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});
page.setDefaultTimeout(45000);
page.on('dialog',d=>d.accept());
const errors=[];page.on('pageerror',e=>errors.push(e.message));
const button=(name,scope=page)=>scope.getByRole('button',{name,exact:true});
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.locator('.module-card-grid').waitFor();
 if(await button('Create an account').isVisible())await button('Create an account').click();
 await page.locator('input[name=module_id][value="underworld-dynasty"]').check();
 await page.getByLabel('Username').fill('dossier-wallet-tester');await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');await button('Create account').click();await page.locator('nav').waitFor();
 const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await(await fetch('/api/auth/me')).json()).id;const res=await fetch('/api'+path,{method,headers:{'X-UD-Profile':profile,'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});return res.json()},{path,method,body});
 const c=await api('/characters','POST',{seed:991,overrides:{rank:6}});
 await api('/characters/'+c.id,'PATCH',{level:100});
 const fight=await api('/battles','POST',{members:[c.id],mode:'arena',size:1,rank:1,level:1,control:'auto',seed:991});
 const result=await api('/battles/'+fight.id+'/move','POST',{auto:true,steps:1000});assert.equal(result.winner,'A');
 const account=await api('/auth/me');assert.ok(account.training>=5);
 await page.reload({waitUntil:'networkidle'});
 await page.locator('nav').getByRole('button',{name:'Roster',exact:true}).click();
 await page.locator('.character-card').filter({hasText:c.name}).click();
 const modal=page.locator('.modal'),tp=modal.getByTestId('dossier-training-points');
 await tp.waitFor();assert.equal(Number(await tp.locator('b').innerText()),account.training);
 for(const tab of ['Abilities','Talents','Progression']){await button(tab,modal).click();assert.ok(await tp.isVisible())}
 await button('Train +1 (5 TP)',modal).click();
 const start=Date.now();while(Number(await tp.locator('b').innerText())===account.training&&Date.now()-start<10000)await page.waitForTimeout(100);
 const after=await api('/auth/me');assert.ok(after.training<account.training);assert.equal(Number(await tp.locator('b').innerText()),after.training);
 assert.deepEqual(errors,[]);
 console.log('PASS dossier wallet: visible on abilities/talents/progression, updates from authoritative TP after attribute training');
}catch(e){await page.screenshot({path:'test-output/dossier-wallet-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
