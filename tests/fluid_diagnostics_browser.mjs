import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import server from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.FLUID_DIAG_URL;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await server.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true});page.setDefaultTimeout(180000);let errors=[];page.on('pageerror',e=>errors.push(e.message));
try{
 await page.goto(url);await page.getByRole('button',{name:'Global image management',exact:true}).click();
 const panel=page.getByTestId('diagnostics');await panel.getByRole('button',{name:'Refresh diagnostics'}).click();await panel.getByText('Installed modules',{exact:true}).waitFor();await panel.getByRole('button',{name:'Probe AI services'}).click();
 await panel.getByText('ComfyUI reachable',{exact:true}).waitFor();await panel.getByText('Available',{exact:true}).first().waitFor();
 const dlPromise=page.waitForEvent('download');await panel.getByRole('button',{name:'Export redacted diagnostic report'}).click();const dl=await dlPromise;assert.equal(dl.suggestedFilename(),'worldbound-diagnostics.json');
 await panel.getByRole('button',{name:'Preview cleanup'}).click();await panel.getByRole('button',{name:'Confirm temporary cleanup'}).waitFor();assert.equal(await panel.getByRole('button',{name:'Confirm temporary cleanup'}).isEnabled(),false);
 await page.setViewportSize({width:430,height:900});await page.waitForTimeout(300);assert.equal(await page.locator('.global-art-dialog').evaluate(el=>el.scrollWidth>el.clientWidth+3),false);await page.screenshot({path:'test-output/1210/diag-mobile.png'});
 await page.setViewportSize({width:1440,height:900});await page.getByRole('button',{name:'Close',exact:true}).click();
 const reg=await page.evaluate(async()=>{let r=await fetch('/api/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'diag-browser-profile',password:'not-a-real-secret-1',module_id:'underworld-dynasty'})});const a=await r.json();if(!r.ok)throw Error(JSON.stringify(a));r=await fetch('/api/settings',{method:'PATCH',headers:{'Content-Type':'application/json','X-UD-Profile':a.id},body:JSON.stringify({comfy_mode:'mock'})});if(!r.ok)throw Error(await r.text());return a.id});assert.ok(reg);
 await page.reload();await page.getByRole('button',{name:'Settings',exact:true}).first().click();const profile=page.getByTestId('diagnostics');await profile.getByRole('button',{name:'Probe AI services'}).click();await profile.getByText('Configured LLM model',{exact:true}).waitFor();await profile.getByText('Available',{exact:true}).first().waitFor();
 const dl2p=page.waitForEvent('download');await profile.getByRole('button',{name:'Export redacted diagnostic report'}).click();const dl2=await dl2p;const fs=await import('node:fs/promises');const exported=JSON.parse(await fs.readFile(await dl2.path(),'utf8'));assert.ok(!('model' in exported.llm));assert.ok(!JSON.stringify(exported).includes('not-a-real-secret-1'));await page.screenshot({path:'test-output/1210/diag-profile.png'});
 assert.deepEqual(errors,[]);console.log('PASS actual mobile/desktop installation and authenticated profile diagnostics, mock AI GET probe, JSON redacted exports, zero-file cleanup preview.');
}finally{await browser.close()}
