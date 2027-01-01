import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import server from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.FLUID_QOL_URL;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await server.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:900}});page.setDefaultTimeout(75000);const errors=[];page.on('pageerror',e=>errors.push(e.message));
const nav=label=>page.locator('nav').getByRole('button',{name:label,exact:true});
try{
 await page.goto(url);await page.getByLabel('Username').fill('fluid-qol-browser');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByRole('button',{name:'Sign in',exact:true}).click();
 await nav('Roster').click();
 const saved=page.getByTestId('saved-filters-roster');await saved.waitFor();await saved.getByLabel('Filter name').fill('Browser filter');
 await saved.getByRole('button',{name:'Save filter',exact:true}).click();
 await saved.locator('option').filter({hasText:'Browser filter'}).waitFor({state:'attached'});await saved.getByRole('button',{name:'Apply filter',exact:true}).click();
 await page.locator('.character-card').first().click();const statistics=page.getByTestId('personal-character-statistics');await statistics.locator('summary').click();await statistics.getByText('Recorded lifetime totals',{exact:true}).waitFor();
 await statistics.getByText('Not recorded',{exact:true}).first().waitFor();
 await page.locator('.modal-back').getByRole('button',{name:'Close',exact:true}).first().click();
 await nav('Teams').click();await page.getByRole('button',{name:'Favorite team',exact:true}).click();await page.getByRole('button',{name:'Unfavorite team',exact:true}).waitFor();
 await page.getByRole('button',{name:'Duplicate team',exact:true}).click();await page.getByText('Qol browser squad (copy)',{exact:true}).waitFor();
 await page.getByRole('button',{name:'Edit',exact:true}).first().click();await page.getByText('Permanent stats and equipment',{exact:false}).first().waitFor();
 await nav('Rewards Center').click();const rewards=page.getByTestId('rewards-center');await rewards.waitFor();await rewards.getByRole('button',{name:'Claim all available rewards',exact:true}).click();await rewards.getByRole('status').waitFor();
 await page.setViewportSize({width:480,height:900});const size=await page.evaluate(()=>({vw:innerWidth,sw:document.documentElement.scrollWidth}));assert.ok(size.sw<=size.vw+2,JSON.stringify(size));
 assert.deepEqual(errors,[]);console.log('PASS profile login, saved filter, history with no invented metrics, favorited/duplicated team, real synergy preview and central reward claim; 480px no horizontal overflow');
}finally{await browser.close()}
