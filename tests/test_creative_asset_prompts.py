"""Actual mapped FLUX graphs and all bundled visual subject catalogs."""
from pathlib import Path
import re, json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account
from ud import module_registry,mission_backgrounds as mb,gear_generation as gg,flux,art_direction as ad
from ud.content import module_scope
from ud.generation_settings import default_generation_settings
from ud.gear_rules import roll_gear
import pytest

MODULES=sorted(p.name for p in (Path(__file__).resolve().parents[1]/'modules').iterdir() if (p/'manifest.json').exists())
assert len(MODULES)==21

@pytest.mark.parametrize('mid',MODULES)
def test_module_real_asset_graphs(mid):
    p=Path(__file__).resolve().parents[1]/'modules'/mid;m=module_registry.manifest_record(p);assert m['valid'],m['errors']
    old=module_registry._catalog;module_registry._catalog={**(old or {}),mid:m}
    eng=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(eng)
    try:
        with module_scope(mid),sessionmaker(eng)() as db:
            settings=default_generation_settings();a=Account(username='asset-fixture-'+mid,password='test',display='Art fixture',module_id=mid,settings=settings);db.add(a);db.commit()
            from ud.asset_prompt_quality import enabled
            data=m['data'];assert len(data['generation']['character_context'])>70 and enabled()
            cat=mb.catalog(db,a);assert len(cat)>100 and all(k==row['key'] for k,row in cat.items())
            gear=roll_gear(4321,4,20,'normal',force_rarity=4)
            _,prof,graph,_=gg.graph_for(settings,gear,'portrait')
            text=flux.graph_metadata(prof,graph,settings)['prompt']
            assert 'centered horizontally and vertically' in text and re.search(r'medium[- ]gray',text,re.I) and 'uncropped' in text and 'no extra objects' in text
            # The actual selected gear must remain the subject instead of a
            # generic category's list of plausible alternatives.
            assert gear['name'] in text
            assert not re.search(r'\.\s+\.',text)
            # Distinct six recruitment badges keep all original shared IDs.
            from ud.progression import token_definitions
            tokens=token_definitions()
            prompts=[]
            for tok in tokens:
                key='token:'+tok['id'];assert key in cat
                row=cat[key];p=mb.prompt_for(row)
                s=mb._settings(a,768,256,ad.background_category(row))
                _,profile,g,_=mb.graph_for(s,{**row,'prompt':p,'seed':42})
                actual=flux.graph_metadata(profile,g,s)['prompt']
                assert ('same silhouette and core design' in actual and 'medium-gray' in actual and f"{tok['min_rank']} small, plainly visible recessed mark" in actual),mid
                prompts.append(actual)
            assert len(set(prompts))==len(tokens)
            for category in ('ability','class','status','faction','species','material','currency','rarity','talent','achievement','resource'):
                row=next((x for x in cat.values() if x['category']==category),None)
                if row is None:continue
                s=mb._settings(a,768,256,ad.background_category(row))
                _,prof,g,_=mb.graph_for(s,{**row,'prompt':mb.prompt_for(row),'seed':43})
                actual=flux.graph_metadata(prof,g,s)['prompt']
                assert 'centered horizontally and vertically' in actual and 'medium-gray' in actual and 'no lettering' in actual
                assert not re.search(r'\.\s+\.',actual)
            for category in ('generic','campaign','boss','raid','reward','expedition'):
                rows=[x for x in cat.values() if x['category']==category][:2]
                for row in rows:
                    s=mb._settings(a,768,None,ad.background_category(row))
                    _,prof,g,_=mb.graph_for(s,{**row,'prompt':mb.prompt_for(row),'seed':44})
                    actual=flux.graph_metadata(prof,g,s)['prompt']
                    assert 'LOCATION BACKGROUND' in actual and 'centered horizontally and vertically' not in actual and ('foreground' in actual or 'interface' in actual)
                if len(rows)>1:assert mb.prompt_for(rows[0])!=mb.prompt_for(rows[1])
            # An explicit manual non-portrait override still owns its subject.
            s=ad.image_settings(settings,'equipment',overrides={'manual_prompt':'One original cyan cup with a quiet plain background.'})
            result=ad.compose_prompt(s,'equipment','default subject')
            assert result['prompt']=='One original cyan cup with a quiet plain background.'
    finally:module_registry._catalog=old;eng.dispose()

def test_microcosmos_all_512_manifestations_no_metaphor_names():
    m=module_registry.manifest_record(Path(__file__).resolve().parents[1]/'modules/microcosmos');assert m['valid'],m['errors']
    from ud.rpg import image_prompt_data
    from ud.micro_subject import MARKER
    with module_scope('microcosmos',m['data']):
        subjects=set();prompts=set()
        for gid,profile in m['data']['species'].items():
            for i,sub in enumerate(profile['subtypes']):
                assert sub['visual']['anatomy'] not in subjects;subjects.add(sub['visual']['anatomy'])
                for form in sub['forms']:
                    b={'seed':900+i,'faction_id':gid,'species':profile['species'],'subtype':sub['id'],'form':form['value'],'gender':'nonbinary','assigned_name':{'first_name':'Moss Mosaic','last_name':''}}
                    text=image_prompt_data(b)['content'];assert text.startswith(MARKER)
                    assert sub['name'].casefold() not in text.casefold() and 'Moss Mosaic' not in text and sub['visual']['anatomy'] in text
                    assert 'space for the interface' not in text and 'apparent age' not in text
                    prompts.add(text)
        assert len(subjects)==256 and len(prompts)==512

@pytest.mark.parametrize('mid',['great_expedition','last_broadcast','carnival_of_shadows'])
def test_exact_artifact_graph_visual_only(mid):
    from ud.prompts import render
    m=module_registry.manifest_record(Path(__file__).resolve().parents[1]/'modules'/mid);assert m['valid'],m['errors']
    old=module_registry._catalog;module_registry._catalog={**(old or {}),mid:m}
    try:
        with module_scope(mid):
            raw=render('artifact_portrait',name='Original Fixture Collectible',category='Fixture Curio',material='Ceramic',condition='Weathered',visual='An intact smooth rounded ceramic object with subtle pale ornament',region='Imaginary region',genre='Imagined programme',production_year='1986')
            settings=ad.image_settings(default_generation_settings(),'equipment')
            composed=ad.compose_prompt(settings,'equipment',raw)
            _,p,g,_=flux.image_graph(settings,composed['prompt'],4321,composed=True)
            actual=flux.graph_metadata(p,g,settings)['prompt']
            for text in ('Original Fixture Collectible','Ceramic','Weathered','centered horizontally and vertically','balanced margins'):assert text in actual
            assert re.search(r'medium[- ]gray',actual,re.I)
    finally:module_registry._catalog=old
