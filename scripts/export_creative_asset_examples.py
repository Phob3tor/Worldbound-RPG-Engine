"""Export representative final mapped local FLUX prompt strings per bundled world."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Base
from ud import module_registry,mission_backgrounds as mb,gear_generation as gg,flux,art_direction as ad
from ud.generation_settings import default_generation_settings
from ud.gear_rules import roll_gear
from ud.content import module_scope
root=ROOT/'modules'
records={}
for p in sorted(root.iterdir()):
    if not (p/'manifest.json').exists():continue
    m=module_registry.manifest_record(p);assert m['valid'],(p.name,m['errors']);records[p.name]=m
old=module_registry._catalog;module_registry._catalog=records
eng=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(eng)
doc=["# Creative Freedom: final equipment, icon and background prompts","Generated from the actual mapped local FLUX API graphs with seed 4321, the bundled workflow and setting defaults. These are **textual graph inspections**, not images from live GPU inference. No new or old assets are rendered, overwritten or queued.","Each world has the same equipment/icon frame but retains its own physical subject, silhouette, period, materials and scene. The six recruitment badge ranks use one visual family with distinct numbered inset marks and restrained colour changes."]
out={}
try:
    with sessionmaker(eng)() as db:
        for mid,m in records.items():
            with module_scope(mid):
                settings=default_generation_settings()
                a=Account(username='example-'+mid,password='fixture',display='Art fixture',module_id=mid,settings=settings);db.add(a);db.commit()
                cat=mb.catalog(db,a)
                gear=roll_gear(4321,4,20,'normal',force_rarity=4);name,p,g,_=gg.graph_for(settings,gear,'portrait')
                row={"equipment":{"workflow":name,"seed":4321,"item":gear['name'],"prompt":flux.graph_metadata(p,g,settings)['prompt']}}
                for category,spec in [('common_token',cat['token:standard']),('mythic_token',cat['token:mythic']),('ability',next(x for x in cat.values() if x['category']=='ability')),('campaign',next(x for x in cat.values() if x['category']=='campaign'))]:
                    s=mb._settings(a,768,256 if spec['asset_type']=='icon' else None,ad.background_category(spec))
                    name,p,g,_=mb.graph_for(s,{**spec,'prompt':mb.prompt_for(spec),'seed':4321})
                    row[category]={'workflow':name,'seed':4321,'key':spec['key'],'prompt':flux.graph_metadata(p,g,s)['prompt']}
                out[mid]=row
                doc.append("\n## "+json.loads((root/mid/'manifest.json').read_text())['name'])
                for category,v in row.items():
                    doc.extend([f"\n**{category.replace('_',' ').title()}** (workflow {v['workflow']}, seed {v['seed']})","",v['prompt'],""])
    (ROOT/'docs/CREATIVE-ASSET-EXAMPLES.md').write_text('\n'.join(doc)+'\n')
    (ROOT/'docs/creative-asset-examples.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(f"Exported {len(out)} modules, {sum(len(x) for x in out.values())} actual prompt graph examples.")
finally:module_registry._catalog=old;eng.dispose()
