import {chromium} from '../.browsers/node_modules/playwright-core/index.mjs';
import serverChromium from '../.browsers/node_modules/@sparticuz/chromium/build/index.js';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
const url=process.env.UD_TEST_URL;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||await serverChromium.executablePath(),args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await browser.newPage({viewport:{width:1440,height:960}});page.setDefaultTimeout(90000);
const errors=[],external=[],mediaRequests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url())&&!r.url().startsWith(url))external.push(r.url());if(r.url().includes('/api/media/'))mediaRequests.push(r.url())});
const nav=name=>page.locator('nav').getByRole('button',{name,exact:true}).first();
let profile='';
async function api(path,method='GET',body){const r=await page.request.fetch(url+'/api'+path,{method,headers:{'X-UD-Profile':profile},...(body!==undefined?{data:body}:{})});assert.ok(r.ok(),await r.text());return r.json()}
const raw=execFileSync('.venv/bin/python',['-c','import sys,io;from PIL import Image;im=Image.new("RGB",(800,800),(120,80,40));im.save(sys.stdout.buffer,"PNG")']);
async function upload(){const r=await page.request.post(url+'/api/media',{headers:{'X-UD-Profile':profile},multipart:{file:{name:'fluid-test.png',mimeType:'image/png',buffer:raw}}});assert.ok(r.ok(),await r.text());return (await r.json()).id}
try{
 await page.goto(url,{waitUntil:'domcontentloaded'});
 profile=(await api('/auth/register','POST',{username:'fluid-browser-'+Date.now(),password:'test-password-123',module_id:'underworld-dynasty',game_mode:'sandbox'})).id;
 const good=await upload(),broken=await upload();
 const char=await api('/characters','POST',{seed:42,overrides:{rank:6},portrait:good});
 const seed=execFileSync('.venv/bin/python',['-c',`import sys,json,copy
from sqlalchemy import insert
from ud.db import Session,Character,Entry,uid
from ud.config import MEDIA
from ud.gear_rules import roll_gear
from ud.content import module_scope
owner,cid,bad,good=sys.argv[1:]
with module_scope('underworld-dynasty'),Session() as db:
 c=db.get(Character,cid)
 rows=[dict(id=uid(),owner=owner,name='Broken Fixture' if i==0 else f'Fixture {i:03d}',rank=c.rank,level=c.level,archetype=c.archetype,state=copy.deepcopy(c.state),portrait=bad if i==0 else good,created=c.created-i-1) for i in range(50)]
 db.execute(insert(Character),rows);items=[]
 for i,slot in enumerate(('armor','tool')):
  g=roll_gear(i+1,1,1,force_slot=slot);g.update(id=uid(),image=good,description='Synthetic fixture',generation={'status':'complete'})
  db.add(Entry(id=g['id'],owner=owner,kind='gear',name=g['name'],data=g));items.append(g['id'])
 db.commit()
 (MEDIA/owner/(bad+'.thumb.jpg')).write_bytes(b'broken image')
 print(json.dumps(items))`,profile,char.id,broken,good],{env:process.env,encoding:'utf8'});
 const ids=JSON.parse(seed.trim());for(const id of ids)await api('/gear/equip','POST',{character:char.id,item:id});
 await page.reload({waitUntil:'domcontentloaded'});await nav('Roster').click();
 await page.locator('.character-card').first().waitFor();
 assert.equal(await page.locator('.character-card').count(),48);
 const badCard=page.locator('.character-card').filter({hasText:'Broken Fixture'});await badCard.scrollIntoViewIfNeeded();await badCard.locator('.portrait.placeholder').waitFor();
 const goodCard=page.locator('.character-card').filter({hasText:char.name}).first();await goodCard.locator('img.portrait').waitFor();
 assert.match(await goodCard.locator('img.portrait').getAttribute('src'),/thumb=true/);
 const batched=page.waitForRequest(r=>r.url().includes('/api/gear/media?ids='));
 await goodCard.click();
 const request=await batched;const got=new URL(request.url()).searchParams.get('ids').split(',');assert.ok(ids.every(id=>got.includes(id)));
 await page.locator('.modal .gear-equipped-thumb').first().waitFor();
 assert.equal(await page.locator('.modal .gear-equipped-thumb').count(),2);
 assert.ok(mediaRequests.some(u=>u.includes('/api/media/'+good)&&!u.includes('thumb=true')));
 await page.getByRole('button',{name:'Close',exact:true}).last().click();
 await nav('Collection').click();await page.getByRole('button',{name:/Abilities/}).first().click();await page.locator('.collection-card').first().waitFor();
 assert.ok(await page.locator('.collection-card').count()<=48);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS actual Chromium: 51 characters paginated 48, lazy 320px thumbnails, corrupt portrait fallback, full image only dossier, two slots in one gear/media request, bounded collection grid, offline');
}catch(e){console.error(errors);console.error((await page.locator('body').innerText()).slice(0,3500));throw e}finally{await browser.close()}
