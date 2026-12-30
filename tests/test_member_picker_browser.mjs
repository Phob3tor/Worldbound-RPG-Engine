import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
const url=process.env.UD_PICKER_URL??'http://127.0.0.1:18042';
const executablePath=process.env.CHROMIUM || await serverChromium.executablePath();
const browser=await chromium.launch({executablePath,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[],external=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(!r.url().startsWith(url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))external.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true});
const cards=picker=>picker.locator('.member-picker .character-card');
const cardNames=picker=>cards(picker).locator('.card-text b').allTextContents();
const ready=async(picker,count)=>{
 await picker.locator('.member-picker[aria-busy=false]').waitFor();
 await picker.getByText(count+' matching characters',{exact:true}).waitFor();
};
const nameAt=i=>'Recruit Agent'+String(i).padStart(3,'0');
try {
 await page.goto(url,{waitUntil:'networkidle'});
 await page.getByLabel('Username').fill('picker-browser');
 await page.getByLabel('Password',{exact:true}).fill('test-password-123');
 await page.getByLabel('Game mode').selectOption('sandbox');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await nav('Headquarters').waitFor();
 const fixture=await page.evaluate(async()=>{
  const profile=(await (await fetch('/api/auth/me')).json()).id;
  const headers={'Content-Type':'application/json','X-UD-Profile':profile};
  async function mutate(path,method,body) {
   const r=await fetch('/api'+path,{method,headers,body:JSON.stringify(body)});
   if(!r.ok)throw new Error(await r.text());return r.json();
  }
  const created=[];
  for(let i=0;i<60;i++){
   const identity={first_name:'Recruit',last_name:'Agent'+String(i).padStart(3,'0'),alias:i===0?'Unique Alias':'',biography:'Fixture biography.',personality:'Kind',motivation:'Test'};
   const overrides={archetype:i%3===0?'medic':'hacker',gender:i%2===0?'female':'male',rank:i%6+1};
   let c=await mutate('/characters','POST',{seed:i,overrides,identity});
   if(i%4===0)c=await mutate('/characters/'+c.id,'PATCH',{favorite:true});
   created.push(c);
  }
  for(let i=0;i<3;i++)await mutate('/characters','POST',{seed:100+i,identity:{first_name:'Enemy',last_name:'Agent'+i,biography:'Fixture biography.',personality:'Kind',motivation:'Test'},enemy:true});
  return created;
 });
 assert.equal(fixture.length,60);
 await nav('Arena').click();
 const a=page.locator('.team-picker').first(), b=page.locator('.team-picker').nth(1);
 await ready(a,60);await ready(b,60);
 assert.equal(await cards(a).count(),48);
 // Globally sorted by power, independently calculated from fixture results.
 await a.getByLabel('Sort',{exact:true}).selectOption('power');
 const expected=[...fixture].sort((x,y)=>y.stats.power-x.stats.power||x.id.localeCompare(y.id));
 await a.locator('.member-picker[aria-busy=false]').waitFor();
 assert.deepEqual(await cardNames(a),expected.slice(0,48).map(c=>c.name));
 const selected=expected[0].name;
 await cards(a).filter({hasText:selected}).click();
 await a.locator('.team-picker-chip').getByText(selected,{exact:true}).waitFor();
 await ready(b,59);
 await a.getByRole('button',{name:'Next page',exact:true}).click();
 await a.getByText('Page 2/2',{exact:true}).waitFor();
 await ready(a,60);
 assert.deepEqual(await cardNames(a),expected.slice(48).map(c=>c.name));
 assert.equal(await a.locator('.team-picker-chip').getByText(selected,{exact:true}).count(),1);
 await a.getByLabel('Search',{exact:true}).fill('does not exist');
 await a.getByText('No matching characters.',{exact:true}).waitFor();
 assert.equal(await a.locator('.team-picker-chip').getByText(selected,{exact:true}).count(),1);
 await a.getByRole('button',{name:'Remove from team: '+selected,exact:true}).click();
 await a.getByRole('heading',{name:'Team A (0/5)',exact:true}).waitFor();
 await ready(b,60);
 // Combining all filters, including alias search.
 await a.getByRole('button',{name:'Clear filters'}).click();
 await a.getByLabel('Search',{exact:true}).fill('Unique Alias');
 await a.getByLabel('Rank',{exact:true}).selectOption('1');
 await a.getByLabel('Class',{exact:true}).selectOption('medic');
 await a.getByLabel('Gender',{exact:true}).selectOption('female');
 await a.getByLabel('Favorites only',{exact:true}).check();
 await ready(a,1);
 assert.deepEqual(await cardNames(a),[nameAt(0)]);
 await cards(a).click();
 await b.getByLabel('Search',{exact:true}).fill(nameAt(0));
 await b.getByText('No matching characters.',{exact:true}).waitFor();
 await page.getByLabel('Use saved enemy library').check();
 await b.getByRole('button',{name:'Clear filters'}).click();
 await ready(b,3);
 assert.deepEqual(new Set(await cardNames(b)),new Set(['Enemy Agent0','Enemy Agent1','Enemy Agent2']));
 // Start a real battle with the filtered selection.
 await page.getByRole('button',{name:'Start battle',exact:true}).click();
 await page.locator('.battle-stage').waitFor();
 assert.equal(await page.locator('.side-A .fighter b').allTextContents().then(x=>x[0]),nameAt(0));
 await page.getByRole('button',{name:'Instant'}).click();
 await page.getByText('BATTLE REPORT',{exact:true}).waitFor({timeout:30000});
 // Same picker in saved-team editor.
 await nav('Teams').click();
 const team=page.locator('.team-picker');
 await ready(team,60);
 await page.getByLabel('Team name').fill('Picker team');
 await team.getByLabel('Search',{exact:true}).fill(nameAt(0));
 await ready(team,1);
 await cards(team).click();
 await team.getByLabel('Search',{exact:true}).fill(nameAt(1));
 await ready(team,1);
 await cards(team).click();
 await page.getByRole('button',{name:'Save team',exact:true}).click();
 await page.getByText('Picker team',{exact:true}).waitFor();
 await page.getByRole('button',{name:'Edit',exact:true}).click();
 await team.locator('.team-picker-chip').getByText(nameAt(0),{exact:true}).waitFor();
 await team.locator('.team-picker-chip').getByText(nameAt(1),{exact:true}).waitFor();
 // The campaign flow is another user-facing entry point.
 await nav('Campaign').click();
 await page.getByRole('button',{name:'Enter mission',exact:true}).first().click();
 await ready(page.locator('.team-picker'),60);
 // Offline localization of the picker itself.
 await nav('Settings').click();
 await page.getByLabel('Interface language').selectOption('de');
 await page.getByRole('button',{name:'Save settings',exact:true}).click();
 await nav('Einstellungen').waitFor();
 await nav('Arena').click();
 const de=page.locator('.team-picker').first();
 await de.getByLabel('Sortierung',{exact:true}).waitFor();
 await de.getByText('Kampfkraft (absteigend)',{exact:true}).waitFor({state:'attached'});
 await de.getByLabel('Nur Favoriten',{exact:true}).waitFor();
 assert.deepEqual(errors,[]);
 assert.deepEqual(external,[]);
 console.log('PASS real Chromium: arena team search, combined filters, global power order over two pages, preserved selection, deselection while hidden, opposing-team exclusion, enemy library, battle, saved teams, campaign, German UI; no page errors or external requests');
} catch(e) {
 console.error({errors,external});throw e;
} finally {await browser.close()}
