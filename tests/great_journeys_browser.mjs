import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL??'http://127.0.0.1:18763';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});page.setDefaultTimeout(180000);
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await(await fetch('/api/auth/me')).json()).id;const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.getByLabel('Username').waitFor();
 if(await page.getByRole('button',{name:'Create an account',exact:true}).isVisible())await page.getByRole('button',{name:'Create an account',exact:true}).click();
 await page.locator('input[name=module_id][value="great_expedition"]').check();
 await page.getByLabel('Username').fill('great-journey-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();await page.locator('nav').waitFor();
 const ids=[];for(const [i,cl] of ['archaeologist','linguist','quartermaster','expedition_leader','navigator'].entries())ids.push((await ok('/characters','POST',{seed:991+i,overrides:{rank:5,archetype:cl}})).id);
 let j=await ok('/journeys','POST',{region:'egypt',members:ids});
 await page.locator('nav').getByRole('button',{name:'Global Expeditions',exact:true}).click();
 const map=page.getByTestId('expedition-world-map');await map.waitFor();assert.equal(await map.locator('button').count(),12);
 await page.getByRole('button',{name:/Resume expedition/}).click();await page.getByTestId('journey-event').waitFor();
 await page.screenshot({path:'test-output/great-journey-map-detail.png'});
 for(let i=0;i<9;i++){
   let c=j.event.choices.find(x=>x.id==='specialist'&&x.available)||j.event.choices.find(x=>x.id==='document'&&x.available)||j.event.choices.find(x=>x.safe);
   if(j.event.puzzle){const term=j.event.puzzle.question.split(': ')[1].split(', ')[1];const answer=term[0].toUpperCase()+term.slice(1);c=j.event.choices.find(x=>x.name===answer);assert.ok(c);await page.screenshot({path:'test-output/great-journey-puzzle.png'});}
   const response=page.waitForResponse(r=>r.url().includes('/choose')&&r.request().method()==='POST'&&r.ok());
   await page.getByTestId('journey-choice-'+c.id).click();j=await (await response).json();assert.equal(j.stage,i+1);
 }
 await page.getByTestId('journey-reward').waitFor();await page.screenshot({path:'test-output/great-journey-terminal.png'});
 await page.getByRole('button',{name:'Return to expedition map'}).click();await page.getByTestId('expedition-world-map').waitFor();
 await page.getByRole('button',{name:/Open journal/}).first().waitFor();
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: world map with 12 markers, resume persistent journey, nine actual UI decisions incl symbolic puzzle, terminal receipt/history; zero JavaScript errors/external requests.');
}catch(e){console.error(errors,external);await page.screenshot({path:'test-output/great-journey-browser-failure.png'}).catch(()=>{});throw e}finally{await browser.close()}
