"""Synthetic, actual HTTP-in-process SQLite load benchmark; snapshot input DB per version.
Usage: run with PYTHONPATH=<release/backend>, UD_DATA=<fixture-dir>, WB_MODULES and
UD_WORKFLOWS pointing at matching release. `seed` creates four actual profiles,
`measure` uses the same rows. No model, network, GPU, Docker, or actual generated art.
"""
import argparse,copy,hashlib,json,os,resource,sqlite3,statistics,time
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import event,insert
from PIL import Image
from ud.db import Account,Character,Entry,Session,engine
from ud.main import app
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear
from ud.auth import attempts
DATA=Path(os.environ['UD_DATA']); SIZES=(50,500,5000,10000); PW='synthetic-bench-password'
def request(c,m,p,**kw):
 r=c.request(m,'/api/'+p,**kw);assert r.is_success,(p,r.status_code,r.text[:300]);return r

def seed(c):
 from io import BytesIO
 buf=BytesIO();Image.new('RGB',(96,96),(76,95,115)).save(buf,'JPEG')
 with module_scope('underworld-dynasty'):
  bases=[finalize(b,local_bio(b)) for i in range(120) for b in [foundation(91000+i,'custom',{'rank':1+i%6})]]
  gears=[roll_gear(92000+i,1+i%6,1+i%20,'normal') for i in range(120)]
 for n in SIZES:
  attempts.clear(); p=request(c,'POST','auth/register',json={'username':f'fluidbench-{n}','password':PW,'module_id':'underworld-dynasty','game_mode':'sandbox'}).json();owner=p['id'];c.headers['X-UD-Profile']=owner
  image=request(c,'POST','media',files={'file':('fixture.jpg',buf.getvalue(),'image/jpeg')}).json()['id']
  with Session() as db:
   for begin in range(0,n,500):
    rows=[]
    for i in range(begin,min(n,begin+500)):
     s=copy.deepcopy(bases[i%len(bases)]);name=f'Bench {i:05d} '+s['identity'].get('name','Character');s['name']=name;s['identity']['first_name']=f'Bench {i:05d}';s['identity']['alias']=f'Alias {i:05d}';cid=hashlib.md5(f'{n}-char-{i}'.encode()).hexdigest()
     rows.append(dict(id=cid,owner=owner,name=name,rank=s['rank'],level=s['level'],archetype=s['archetype'],state=s,portrait=image,favorite=i%11==0,archived=False,deleted=False,enemy=False,created=1700000000+i))
    db.execute(insert(Character),rows);db.commit()
   for begin in range(0,n*5,1000):
    rows=[]
    for i in range(begin,min(n*5,begin+1000)):
     item=copy.deepcopy(gears[i%len(gears)]);iid=hashlib.md5(f'{n}-gear-{i}'.encode()).hexdigest();name=f'Bench gear {i:05d} '+item['name'];item.update(id=iid,name=name,locked=i%13==0,favorite=i%17==0,image=image)
     rows.append(dict(id=iid,owner=owner,kind='gear',name=name,data=item,created=1700000000+i))
    db.execute(insert(Entry),rows);db.commit()
  request(c,'POST','auth/logout'); c.headers.pop('X-UD-Profile',None);print(f'Seeded {n} chars / {n*5} gear',flush=True)

def measure(c,output,repeat):
 counts={'sql':0,'sql_ms':0};start={}
 @event.listens_for(engine,'before_cursor_execute')
 def before(conn,cursor,stmt,params,context,executemany):counts['sql']+=1;context._bench_t=time.perf_counter()
 @event.listens_for(engine,'after_cursor_execute')
 def after(conn,cursor,stmt,params,context,executemany):counts['sql_ms']+=(time.perf_counter()-context._bench_t)*1000
 result={'profiles':{},'conditions':{'repetitions':repeat,'warmup':'one preceding list call','clock':'perf_counter testclient HTTP serialization/route/SQL inclusive','RSS':'ru_maxrss process-wide high-water mark, KiB (Linux)','sql_ms':'cursor.execute only; not fetch/ORM/serialization','assets':'one 96px synthetic JPEG per profile','background_workers':os.getenv('WB_BENCH_ISOLATE')!='1','loadavg_start':os.getloadavg()}}
 for n in [int(x) for x in os.getenv('WB_BENCH_SIZES',','.join(map(str,SIZES))).split(',')]:
  attempts.clear();p=request(c,'POST','auth/login',json={'username':f'fluidbench-{n}','password':PW}).json();owner=p['id'];c.headers['X-UD-Profile']=owner
  cid=hashlib.md5(f'{n}-char-0'.encode()).hexdigest();iid=hashlib.md5(f'{n}-gear-0'.encode()).hexdigest();selected=[hashlib.md5(f'{n}-gear-{i}'.encode()).hexdigest() for i in range(min(n*5,100))]
  request(c,'GET','characters?limit=1');request(c,'GET','gear?limit=1')
  ops=[('roster_first','GET','characters?limit=48',None),('roster_deep','GET',f'characters?limit=48&page={(n-1)//48+1}',None),('roster_search','GET','characters?limit=48&q=Alias%2000&rank=3&sort=name',None),('roster_power','GET','characters?limit=48&sort=power',None),('character_detail','GET',f'characters/{cid}',None),('inventory_first','GET','gear?limit=48',None),('inventory_deep','GET',f'gear?limit=48&page={(n*5-1)//48+1}',None),('inventory_search','GET','gear?limit=48&query=Bench%20gear%2000&rarity=3&sort=power',None),('inventory_power','GET','gear?limit=48&sort=power',None),('gear_detail','GET',f'gear/{iid}',None),('batch_preview_100','POST','gear/batch-preview',{'ids':selected,'action':'dismantle'})]
  if os.getenv('WB_BENCH_COMPACT')=='1':ops.append(('roster_compact','GET','characters?limit=48&view=compact',None))
  result['profiles'][str(n)]={}
  for name,method,path,body in ops:
   if os.getenv('WB_BENCH_OPS') and name not in os.getenv('WB_BENCH_OPS').split(','):continue
   samples=[]
   for i in range(repeat):
    counts.update(sql=0,sql_ms=0);t=time.perf_counter();r=request(c,method,path,**({'json':body} if body else {}));elapsed=(time.perf_counter()-t)*1000
    d=r.json(); ids=[x['id'] for x in d.get('characters',d.get('items',[]))];samples.append({'ms':round(elapsed,2),'sql':counts['sql'],'sql_ms':round(counts['sql_ms'],2),'bytes':len(r.content),'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'total':d.get('total'),'ids_sha':hashlib.sha256('|'.join(ids).encode()).hexdigest()});
   result['profiles'][str(n)][name]={'samples':samples,'median_ms':statistics.median(s['ms'] for s in samples)}
   print(n,name,result['profiles'][str(n)][name]['median_ms'],samples[-1]['sql'],samples[-1]['bytes'],flush=True)
   output.write_text(json.dumps(result,indent=2))
  request(c,'POST','auth/logout');c.headers.pop('X-UD-Profile',None)
 with sqlite3.connect(DATA/'underworld.sqlite3') as db:
  result['db']={'bytes':(DATA/'underworld.sqlite3').stat().st_size,'page_count':db.execute('pragma page_count').fetchone()[0],'page_size':db.execute('pragma page_size').fetchone()[0],'integrity':db.execute('pragma integrity_check').fetchone()[0],'indexes':db.execute("select name from sqlite_master where type='index' and tbl_name in ('characters','entries') order by name").fetchall()};output.write_text(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('phase',choices=['seed','measure']);p.add_argument('--output',type=Path,default=Path('fluid-bench.json'));p.add_argument('--repeat',type=int,default=3);args=p.parse_args()
 if args.phase=='measure' and os.getenv('WB_BENCH_ISOLATE')=='1':
  from ud.db import migrate
  from ud.module_registry import discover
  migrate();discover(force=True)
  # Explicitly avoid periodic queue/background jobs for isolated SQL and route
  # cost; production middleware/auth/route/database remain untouched.
  measure(TestClient(app),args.output,args.repeat)
 else:
  with TestClient(app) as c:
   seed(c) if args.phase=='seed' else measure(c,args.output,args.repeat)
