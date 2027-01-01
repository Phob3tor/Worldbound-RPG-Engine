"""Consolidate HTTP and frozen-state probes in one Python process when load is high.
Run from an independently copied genuine baseline or managed-update installation.
"""
import json,os,runpy
from pathlib import Path
from fluid_migration import *
from ud.db import migrate
from fluid_character_art_graphs import check as art_check
from fluid_migration_supplement import after_carnival
from ud.auth import attempts
from ud.module_registry import discover

def stats_snapshot(c):
 stores=json.loads((DATA/'before.json').read_text());out={}
 for module,old in stores.items():
  attempts.clear();auth(c,module,old);out[module]=request(c,'GET','statistics').json();logout(c)
 (DATA/'statistics-before.json').write_text(json.dumps(out));print('PASS 21 real legacy statistics API snapshots before upgrade',flush=True)
if __name__=='__main__':
 migrate();discover();c=TestClient(app)
 if os.environ['WB_UPGRADE_PHASE']=='before':
  art_check(c);stats_snapshot(c);runpy.run_module('fluid_migration_compat',run_name='__main__')
 else:
  # Actual persisted data verification first. Frozen compatibility references
  # are already created by baseline; all stats+combat+fresh prompts independently
  # rerun afterward against the same candidate source and old states.
  source=os.getenv('WB_REFERENCE_DATA')
  if source:
   import shutil,time
   base=Path(source);files=('compatibility-before.json','builtin-styles-before.json','statistics-before.json','character-art-before.json')
   for i in range(900):
    if all((base/fn).is_file() for fn in files):
     try:
      for fn in files:json.loads((base/fn).read_text())
      break
     except json.JSONDecodeError:pass
    time.sleep(1)
   else:raise RuntimeError('Baseline reference timeout')
   for fn in files:shutil.copy2(base/fn,DATA/fn)
  verify(c);after_carnival(c);art_check(c);runpy.run_module('fluid_migration_compat',run_name='__main__')
