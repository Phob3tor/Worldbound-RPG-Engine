"""Verify final package overlay exactness and user-owned assets with real installer.
No Docker, network, GPU or model downloads. All files are disposable fixtures.
"""
import hashlib,importlib.util,json,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(value):return hashlib.sha256(value).hexdigest()
def members(path,prefix=""):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        files={i.filename[len(prefix):]:z.read(i) for i in z.infolist() if not i.is_dir()}
        assert len(files)==sum(not i.is_dir() for i in z.infolist()),path
        if prefix:assert all(i.filename.startswith(prefix) for i in z.infolist() if not i.is_dir()),path
        return files
if __name__=="__main__":
    old=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/"Worldbound-RPG-Engine-v1.19.0.zip"
    full=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT.parent/"Worldbound-RPG-Engine-v1.20.0.zip"
    update=Path(sys.argv[3]) if len(sys.argv)>3 else ROOT.parent/"Worldbound-RPG-Engine-Update-v1.19.x-to-v1.20.0.zip"
    before=members(old,"Worldbound-RPG-Engine-v1.19.0/")
    after=members(full,"Worldbound-RPG-Engine-v1.20.0/")
    changed=members(update)
    combined={**before,**{k:v for k,v in changed.items() if k!="UPDATE-README.md"}}
    assert combined==after,"Release overlay reconstructs different source tree"
    changed_modules=[];age_files=[]
    def strip_visual(value,module):
        if isinstance(value,list):return [strip_visual(v,module) for v in value]
        if not isinstance(value,dict):return value
        ignore={'visual','form_visuals'}
        if module=='microcosmos':ignore|={'portrait_hint','traits'}
        out={}
        for k,v in value.items():
            if k in ignore:continue
            if module=='microcosmos' and k=='appearance':
                # Preserve all option weights/shape and non-descriptive fields;
                # only appearance strings may be rewritten for morphology.
                def maskstrings(x):
                    if isinstance(x,str):return '<appearance-text>'
                    if isinstance(x,list):return [maskstrings(y) for y in x]
                    if isinstance(x,dict):return {a:maskstrings(b) for a,b in x.items()}
                    return x
                out[k]=maskstrings(v)
            else:out[k]=strip_visual(v,module)
        return out
    for p in set(before)&set(after):
        if p.startswith("modules/") and before[p]!=after[p]:
            module=p.split('/')[1];suffix='/'.join(p.split('/')[2:]);old_config=json.loads(before[p]);new=json.loads(after[p]);changed_modules.append(p)
            if suffix=='manifest.json':
                ages=new.get('content',{}).get('age_distribution');assert isinstance(ages,str) and ages.endswith('age_distribution.json'),p
                new['content'].pop('age_distribution');
                # Explicit 1.20 engine compatibility marker is the only other manifest change.
                assert new['engine_versions']==[*old_config['engine_versions'],'1.20.x'],p
                new['engine_versions']=old_config['engine_versions']
                assert new==old_config,p
            elif suffix=='content/generation.json':
                assert 'character_context' in new,p;new.pop('character_context');assert new==old_config,p
            elif suffix=='content/species.json' and module in ('modern-horror','arcane-realms','microcosmos'):
                assert strip_visual(new,module)==strip_visual(old_config,module),p
            elif suffix=='prompts/prompts.json':
                allowed={'biography_system','biography_user','item_portrait','item_system','item_user','relationship_system','relationship_user','icon','reward_background','location_background','asset_lore_system','asset_lore_user','artifact_lore_system','artifact_lore_user','artifact_portrait','catalog'}
                if module=='microcosmos':allowed.add('group_visuals')
                assert set(old_config)==set(new) and {k:v for k,v in old_config.items() if k not in allowed}=={k:v for k,v in new.items() if k not in allowed},p
                def text_structure(x):
                    if isinstance(x,str):return '<text>'
                    if isinstance(x,list):return [text_structure(y) for y in x]
                    if isinstance(x,dict):return {k:text_structure(v) for k,v in x.items()}
                    return x
                assert text_structure(old_config)==text_structure(new),p+' prompt catalog keys/numeric values changed'
                catalog_allowed={'token_art','scenes'} if module=='microcosmos' else {'token_art'}
                assert {k:v for k,v in old_config['catalog'].items() if k not in catalog_allowed}=={k:v for k,v in new['catalog'].items() if k not in catalog_allowed},p
            else:raise AssertionError('Unexpected existing module gameplay/content change: '+p)
        if p.startswith("workflows/"):assert before[p]==after[p],p
    for p in set(after)-set(before):
        if p.startswith('modules/'):
            assert p.endswith('/content/age_distribution.json'),p;age_files.append(p)
    assert len(age_files)==21,age_files
    print('PASS only authorized visual/age module field changes, all progression/class/ability/equipment and other gameplay files unchanged',len(changed_modules),'modified',len(age_files),'added')
    assert len([p for p in after if p.startswith('modules/') and p.endswith('/manifest.json')])==21
    assert not any(set(Path(p).parts)&{"generated","data","backups","models",".env",".git","node_modules"} for p in after)
    assert not any(p.endswith((".sqlite3",".gguf",".safetensors")) for p in after)
    updater=ROOT/'deployment/manage.py'
    if full.parent.name=='release-1200-final':
        assert after['deployment/manage.py']==updater.read_bytes(),'Final archive updater differs from independently tested loader'
        print('PASS final archived installer byte-identical to independently executed updater')
    spec=importlib.util.spec_from_file_location('deployment_test',updater);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    tide_theme="modules/tides-of-fortune/config/theme.json"
    assert before[tide_theme]==after[tide_theme],"Previous Tides module unexpectedly changed"
    mapping=json.loads(after["deployment/previous-modules.json"])["sha256"]
    assert mapping[tide_theme]==sha(before[tide_theme])
    # Three actual installer overlays: official Tides default (unchanged),
    # custom Tides config (remains active), and a full release over an
    # installation with custom settings as well (all active custom files remain).
    for release,custom_tide in ((update,False),(update,True),(full,True)):
        with tempfile.TemporaryDirectory(prefix="wb-120-overlay-") as temp:
            temp=Path(temp);root=temp/"installation";root.mkdir()
            for rel,data in before.items():
                dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
            # Custom module config in an unrelated shipped world, and modified
            # shipped graph are actual JSON; other file bytes are synthetic.
            theme="modules/underworld-dynasty/config/theme.json"
            d=json.loads((root/theme).read_bytes());d["theme"]["accent"]="#e6c46a"
            workflow="workflows/portrait/flux_gguf.api.json"
            g=json.loads((root/workflow).read_bytes());next(iter(g.values())).setdefault("_meta",{})["title"]="Fixture customization"
            fixture={
                theme:json.dumps(d).encode(),
                workflow:json.dumps(g).encode(),
                "workflows/portrait/custom-user.api.json":json.dumps(g).encode(),
                ".env":b"# synthetic private fixture\nUD_PORT=9999\nCUSTOM=preserve\n",
                "data/underworld.sqlite3":b"synthetic state must not be overwritten",
                "data/media/local-user.jpg":b"synthetic private media",
                "data/global-art.json":b'{"settings":{"styles":{"last_broadcast":"western-comic"},"flux_config":{"loras":[{"id":"local-style","model":"fixture.safetensors"}]}}}',
                "modules/tides-of-fortune/assets/generated/example.jpg":b"synthetic shared art",
                "deployment-data/models/llm/fixture.gguf":b"synthetic model cache",
            }
            manifestfile="modules/underworld-dynasty/manifest.json"
            generationfile="modules/underworld-dynasty/content/generation.json"
            custom_manifest=json.loads(before[manifestfile]);custom_manifest['description']+=' Local customized description.';fixture[manifestfile]=json.dumps(custom_manifest).encode()
            custom_generation=json.loads(before[generationfile]);custom_generation['prompt_prefix']='Local handmade visual instruction.';fixture[generationfile]=json.dumps(custom_generation).encode()
            promptfile="modules/underworld-dynasty/prompts/prompts.json"
            custom_prompt=json.loads(before[promptfile]);custom_prompt['biography_system']+=' Original locally authored prompt must remain intact.'
            fixture[promptfile]=json.dumps(custom_prompt).encode()
            progression="modules/underworld-dynasty/content/progression.json"
            custom_progression=json.loads(before[progression]);custom_progression['starter']=12;custom_progression['drop_table'][0][0]+=73;custom_progression['pity']['standard'][0]=42
            fixture[progression]=json.dumps(custom_progression).encode()
            if custom_tide:
                tide=json.loads(before[tide_theme]);tide['theme']['accent']='#aa8866'
                fixture[tide_theme]=json.dumps(tide).encode()
            for rel,data in fixture.items():
                p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
            m.ROOT=root;m.overlay_release(release)
            for rel,data in fixture.items():
                if rel not in (manifestfile,generationfile):assert (root/rel).read_bytes()==data,rel
            merged_manifest=json.loads((root/manifestfile).read_bytes());expected_manifest=json.loads(fixture[manifestfile]);expected_manifest['content']['age_distribution']=json.loads(after[manifestfile])['content']['age_distribution'];expected_manifest['engine_versions']=[*expected_manifest['engine_versions'],'1.20.x'];assert merged_manifest==expected_manifest
            merged_generation=json.loads((root/generationfile).read_bytes());expected_generation=json.loads(fixture[generationfile]);expected_generation['character_context']=json.loads(after[generationfile])['character_context'];assert merged_generation==expected_generation
            for rel in (manifestfile,generationfile,promptfile):
                backups=[p for p in (root/'backups/preserved-config'/rel).parent.glob(Path(rel).name+'.*') if p.is_file()]
                assert any(p.read_bytes()==fixture[rel] for p in backups) and any(p.read_bytes()==after[rel] for p in backups),rel+' missing original/upstream backup'

            for rel,data in after.items():
                if rel not in fixture:assert (root/rel).read_bytes()==data,rel
            assert (root/tide_theme).read_bytes()==(fixture[tide_theme] if custom_tide else after[tide_theme])
            if release==full:
                archived=[p for p in (root/'backups').rglob('*') if p.is_file()]
                assert any(p.read_bytes()==after[theme] for p in archived),"Upstream custom theme not retained"
                assert any(p.read_bytes()==after[promptfile] for p in archived),"Upstream module prompt not retained"
            print("PASS actual overlay",release.name,"custom Tides" if custom_tide else "official Tides prior theme unchanged")
    print("PASS exact overlay reconstruction, twenty-one manifests, unchanged workflows and unchanged gameplay source except authorized visual/age JSON fields")
    print("PASS managed update and full installer overlay preserved custom theme, modified + custom graph, .env, local DB/media, generated art and cached model bytes; existing global art preferences retained; customized old reward table, starter values and pity threshold retained byte-identically; manually authored prompt file retained exactly; custom manifest/generation fields preserved with additive age/context")
    print("Full archive members",len(after),"update archive members",len(changed))
    for p in (old,full,update):print(p.name,p.stat().st_size,sha(p.read_bytes()))
