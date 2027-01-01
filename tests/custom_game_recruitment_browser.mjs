import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_TEST_URL;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});page.setDefaultTimeout(90000);
const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url())&&!r.url().startsWith(url))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true}).first();
const api=async(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await (await fetch('/api/auth/me')).json()).id;const h={'X-UD-Profile':profile||''};if(body!==undefined)h['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers:h,body:body===undefined?undefined:JSON.stringify(body)});return [r.status,await r.json()]},{path,method,body});
const ok=async(...args)=>{const [s,r]=await api(...args);assert.ok(s<400,JSON.stringify(r));return r};
try{
 await page.goto(url,{waitUntil:'domcontentloaded'});
 const d=await ok('/custom-game/defaults?module_id=underworld-dynasty');
 const rules=d.rules;rules.recruitment.rarity_probabilities.standard={'1':95.25,'2':0,'3':0,'4':0,'5':0,'6':4.75};
 rules.recruitment.pity.standard={enabled:true,limit:1,rank:6,reset_on_success:false};
 rules.starter.tokens.standard=3;
 await ok('/auth/register','POST',{username:'custom-browser-'+Date.now(),password:'test-password-123',module_id:'underworld-dynasty',game_mode:'custom',custom_rules:rules});
 await ok('/settings','PATCH',{comfy_mode:'mock',width:128,height:128});
 await page.reload({waitUntil:'domcontentloaded'});await nav('Recruit').click();
 const panel=page.getByTestId('recruitment-probabilities');const a=panel.locator('[data-rank="1"]'),b=panel.locator('[data-rank="6"]');await a.waitFor();await b.waitFor();
 assert.equal(Number(await a.getAttribute('data-probability')),95.25);assert.equal(Number(await b.getAttribute('data-probability')),4.75);assert.equal(Number(await a.getAttribute('data-next-probability')),0);assert.equal(Number(await b.getAttribute('data-next-probability')),100);
 assert.ok((await panel.innerText()).includes('Natural successes do not reset this guarantee interval.'));
 assert.ok((await panel.innerText()).includes('The next earned draw is protected.'));
 assert.equal(await page.locator('.token-grid button').count(),6);
 await page.getByRole('button',{name:/Recruit\s+1/}).click();
 await page.locator('[data-recruit-job-id]').first().waitFor();
 const id=await page.locator('[data-recruit-job-id]').first().getAttribute('data-recruit-job-id');
 assert.ok((await page.locator('[data-recruit-job-id]').first().innerText()).includes('Custom rules revision: 1'));
 assert.ok((await page.locator('[data-recruit-job-id]').first().innerText()).includes('Pity guaranteed'));
 for(let i=0;i<200;i++){const j=(await ok('/jobs')).jobs.find(j=>j.id===id);if(j.status==='complete')break;if(j.status==='failed')throw Error(j.error);await page.waitForTimeout(250);}
 assert.equal((await ok('/jobs')).jobs.find(j=>j.id===id).status,'complete');
 assert.equal((await ok('/auth/me')).recruit_tokens.standard,2);
 await ok('/pity','PATCH',{enabled:false});await page.reload({waitUntil:'domcontentloaded'});await nav('Recruit').click();await a.waitFor();assert.equal(Number(await a.getAttribute('data-next-probability')),95.25);assert.ok((await panel.innerText()).includes('Paused'));
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+3));
 await page.screenshot({path:'test-output/custom-recruitment-120-mobile.png'});
 await page.setViewportSize({width:1440,height:1000});await nav('Workshop').click();await page.getByText('An earned-mode wallet and roster can be restored only as a full profile into a new empty account in the same game mode and module.').waitFor();
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS real Chromium: Custom decimal ranks and effective pity, earned-only token picker, real mock recruit immutable revision, protection pause, restore wording, narrow viewport and offline operation');
}catch(e){console.error(errors);console.error((await page.locator('body').innerText()).slice(0,6000));throw e}finally{await browser.close()}
