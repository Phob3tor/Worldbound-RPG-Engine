import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.WB_GEN_URL??'http://127.0.0.1:18097';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1500,height:1000}});
page.setDefaultTimeout(45000);
page.on('dialog',d=>d.accept());const errors=[];page.on('pageerror',e=>errors.push(e.message));
const control=page.locator('.generation-studio'),tab=name=>control.getByRole('tab',{name,exact:true});
const button=(name,scope=control)=>scope.getByRole('button',{name,exact:true});
const label=(name,scope=control)=>scope.getByLabel(name,{exact:true});
const api=(path,method='GET',body)=>page.evaluate(async({path,method,body})=>{const profile=(await (await fetch('/api/auth/me')).json()).id;const headers={'X-UD-Profile':profile};if(body!==undefined)headers['Content-Type']='application/json';const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});return {status:r.status,body:await r.json()}},{path,method,body});
const ok=async(...args)=>{const r=await api(...args);assert.ok(r.status<400,JSON.stringify(r));return r.body};
const waitFor=async(fn,test,timeout=90000)=>{let r;for(const end=Date.now()+timeout;Date.now()<end;){r=await fn();if(test(r))return r;await page.waitForTimeout(300)}throw new Error('Timed out: '+JSON.stringify(r).slice(0,600))};
try{
 await page.goto(url,{waitUntil:'networkidle'});await page.getByLabel('Username',{exact:true}).fill('wb-gen-studio');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByRole('button',{name:'Create account',exact:true}).click();await page.locator('nav').getByRole('button',{name:'Settings',exact:true}).click();
 await control.waitFor();
 await tab('Setup assistant').click();await label('Mode').selectOption('mock');await button('Save and test connection').click();await waitFor(()=>ok('/auth/me'),r=>r.settings.comfy_mode==='mock');
 await tab('Art Direction').click();await control.getByRole('listbox',{name:'Artstyle library'}).waitFor();assert.ok((await control.getByRole('option').count())>=22);
 await control.getByRole('listbox',{name:'Artstyle library'}).getByRole('option',{name:/Photorealistic/}).click();await button('Duplicate style').click();await label('Style name').fill('Browser test classical');await label('Artstyle prompt').fill('Detailed painted relief, bright studio lighting');await button('Save Art Direction').click();
 const saved=await waitFor(()=>ok('/art-direction'),r=>r.styles.some(s=>s.name==='Browser test classical'));const style=saved.styles.find(s=>s.name==='Browser test classical');
 await label('Global default artstyle').selectOption(style.id);await button('Save Art Direction').click();await waitFor(()=>ok('/art-direction'),r=>r.config.global_style===style.id);
 await button('Preview composed prompt').click();await control.locator('.gs-parts').waitFor();
 assert.match(await control.locator('.gs-prompt').first().innerText(),/Detailed painted relief/);
 await tab('LoRA Manager').click();await button('Discover LoRAs').click();await control.getByRole('button',{name:/Add LoRA/}).click();await label('Model filename').fill('example.safetensors');await label('Display name').fill('Test LoRA');await label('Enabled').uncheck();await button('Save LoRA configuration').click();
 await waitFor(()=>ok('/flux'),r=>r.loras.some(l=>l.display_name==='Test LoRA'));
 await tab('Advanced FLUX settings').click();await label('Sampling steps').first().fill('5');await button('Save FLUX settings').click();await waitFor(()=>ok('/flux'),r=>r.parameters.steps===5);
 await tab('FLUX test lab').click();await label('Prompt').fill('A brass compass on a gray background');await label('Seed').first().fill('22');await button('Preview workflow and prompt').click();await control.getByText('Prompt preview',{exact:true}).waitFor();await button('Generate test images (1)').click();const imgTest=await waitFor(()=>ok('/flux/tests'),r=>r.tests.some(j=>j.status==='complete'));assert.ok(imgTest.tests.find(j=>j.status==='complete').result.portrait);
 await tab('Advanced LLM settings').click();await label('Temperature').first().fill('0.2');await button('Save LLM settings').click();await waitFor(()=>ok('/llm'),r=>r.preferences.parameters.temperature===0.2);
 await tab('LLM test lab').click();await button('Preview assembled LLM prompt').click();await control.getByText('Prompt preview',{exact:true}).waitFor();await button('Generate test text').click();await control.getByText('Raw LLM response',{exact:true}).waitFor();await waitFor(()=>control.locator('.gs-subpanel').last().innerText(),s=>s.includes('Schema validation passed')||s.includes('Schema validation failed'));
 if(process.env.WB_TEST_PRIVATE==="1"){
 // Rerender just the private avatar and select its previous variant using the master UI.
 await ok('/profile/avatar','POST',{prompt:'A smiling traveler with a red scarf'});
 const oldAvatar=(await waitFor(()=>ok('/profile/avatar'),r=>!!r.avatar)).avatar;const owner=(await ok('/auth/me')).id;
 await tab('Art Direction').click();const master=control.locator('.gs-subpanel').filter({has:control.getByRole('heading',{name:'Regenerate module artwork',exact:true})});
 await master.getByLabel('Generated art and icons',{exact:true}).uncheck();await master.getByLabel('Enemy portraits',{exact:true}).uncheck();
 await master.getByRole('button',{name:'Estimate and regenerate module artwork',exact:true}).click();
 await waitFor(()=>ok('/art-direction/regenerate-all'),r=>r.plans?.private?.status==='complete'&&r.plans.private.complete===1);
 const current=(await ok('/profile/avatar')).avatar;assert.notEqual(current,oldAvatar);
 await control.getByText('Private image history',{exact:true}).click();const history=control.locator('details').filter({has:control.getByText('Private image history',{exact:true})});await history.getByLabel('Asset category',{exact:true}).selectOption('private_avatar');
 await history.getByRole('button',{name:'Use variant',exact:true}).waitFor();await history.getByRole('button',{name:'Use variant',exact:true}).click();
 await waitFor(()=>ok('/profile/avatar'),r=>r.avatar===oldAvatar);
 console.log('PASS private master restyling and variant restoration');}
 assert.deepEqual(errors,[]);await page.screenshot({path:'test-output/generation-studio-browser.png'});console.log('PASS Settings: setup mock, Art Direction CRUD and prompt assembly, LoRA configuration, FLUX settings and mock image generation, LLM settings and mock diagnostic result');
}finally{await browser.close()}
