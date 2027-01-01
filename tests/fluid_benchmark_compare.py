"""Check stable SQL/list semantics and produce a human-readable measured comparison."""
import json,sys
from pathlib import Path
b,a=[json.loads(Path(x).read_text()) for x in sys.argv[1:3]]
print('| Größe | Anfrage | Vorher ms | Danach ms | Faktor | SQL vorher→danach | Bytes vorher→danach |')
print('|---:|---|---:|---:|---:|---|---|')
for n in b['profiles']:
 for op,x in b['profiles'][n].items():
  y=a['profiles'][n][op];ox=x['samples'][-1];oy=y['samples'][-1]
  assert (ox['total'],ox['ids_sha'])==(oy['total'],oy['ids_sha']),(n,op,ox,oy)
  print(f"| {n} | `{op}` | {x['median_ms']:.1f} | {y['median_ms']:.1f} | {x['median_ms']/max(.01,y['median_ms']):.2f}× | {ox['sql']}→{oy['sql']} | {ox['bytes']}→{oy['bytes']} |")
print('\nProcess RSS high-water mark:',max(s['rss_kib'] for p in b['profiles'].values() for o in p.values() for s in o['samples'])/1024,'→',max(s['rss_kib'] for p in a['profiles'].values() for o in p.values() for s in o['samples'])/1024,'MiB')
print('Database:',b['db'],'→',a['db'])
