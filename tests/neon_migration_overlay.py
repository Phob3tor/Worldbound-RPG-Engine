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
    old=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/"Worldbound-RPG-Engine-v1.18.0.zip"
    full=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT.parent/"Worldbound-RPG-Engine-v1.19.0.zip"
    update=Path(sys.argv[3]) if len(sys.argv)>3 else ROOT.parent/"Worldbound-RPG-Engine-Update-v1.18.x-to-v1.19.0.zip"
    before=members(old,"Worldbound-RPG-Engine-v1.18.0/")
    after=members(full,"Worldbound-RPG-Engine-v1.19.0/")
    changed=members(update)
    combined={**before,**{k:v for k,v in changed.items() if k!="UPDATE-README.md"}}
    assert combined==after,"Release overlay reconstructs different source tree"
    changed_modules=[]
    for p in set(before)&set(after):
        if p.startswith("modules/") and before[p]!=after[p]:
            assert p.endswith('/content/progression.json'),p
            old_config=json.loads(before[p]);new=json.loads(after[p]);changed_modules.append(p)
            assert set(old_config)<=set(new) and {k:v for k,v in old_config.items() if k!='pity'}=={k:v for k,v in new.items() if k not in ('pity','recruitment')},p
            expected={'standard':[65,30,5,0,0,0],'elite':[0,65,30,5,0,0],'rare':[0,0,80,20,0,0],'epic':[0,0,0,85,15,0],'legendary':[0,0,0,0,90,10],'mythic':[0,0,0,0,0,100]}
            assert new['recruitment']['rarity_probabilities']=={k:{str(i+1):v for i,v in enumerate(xs)} for k,xs in expected.items()},p
            assert all(new['pity'][k][0]==v[0] and new['pity'][k][1]==min(v[1],max(i+1 for i,w in enumerate(expected[k]) if w)) for k,v in old_config['pity'].items()),p
        if p.startswith("workflows/"):assert before[p]==after[p],p
    assert len(changed_modules)==20,changed_modules
    assert len([p for p in after if p.startswith('modules/') and p.endswith('/manifest.json')])==21
    assert not any(set(Path(p).parts)&{"generated","data","backups","models",".env",".git","node_modules"} for p in after)
    assert not any(p.endswith((".sqlite3",".gguf",".safetensors")) for p in after)
    spec=importlib.util.spec_from_file_location('deployment_test',ROOT/'deployment/manage.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    tide_theme="modules/tides-of-fortune/config/theme.json"
    assert before[tide_theme]==after[tide_theme],"Previous Tides module unexpectedly changed"
    mapping=json.loads(after["deployment/previous-modules.json"])["sha256"]
    assert mapping[tide_theme]==sha(before[tide_theme])
    # Three actual installer overlays: official Tides default (unchanged),
    # custom Tides config (remains active), and a full release over an
    # installation with custom settings as well (all active custom files remain).
    for release,custom_tide in ((update,False),(update,True),(full,True)):
        with tempfile.TemporaryDirectory(prefix="wb-119-overlay-") as temp:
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
                if rel!=progression:assert (root/rel).read_bytes()==data,rel
            merged=json.loads((root/progression).read_bytes());official=json.loads(after[progression]);expected=custom_progression.copy();expected['recruitment']=official['recruitment'];expected['pity']={k:[v[0],official['pity'][k][1]] for k,v in custom_progression['pity'].items()}
            assert merged==expected,'Customized reward/threshold progression did not merge official 1.19 probabilities'
            backup_files=[p for p in (root/'backups/preserved-config'/progression).parent.glob('progression.json.*') if p.is_file()]
            assert any(p.read_bytes()==fixture[progression] for p in backup_files) and any(p.read_bytes()==after[progression] for p in backup_files),'Custom progression backup or official upstream missing' 
            for rel,data in after.items():
                if rel not in fixture:assert (root/rel).read_bytes()==data,rel
            assert (root/tide_theme).read_bytes()==(fixture[tide_theme] if custom_tide else after[tide_theme])
            if release==full:
                archived=[p for p in (root/'backups').rglob('*') if p.is_file()]
                assert any(p.read_bytes()==after[theme] for p in archived),"Upstream custom theme not retained"
            print("PASS actual overlay",release.name,"custom Tides" if custom_tide else "official Tides prior theme unchanged")
    print("PASS exact overlay reconstruction, twenty-one manifests, unchanged workflows and all old module source bytes except 20 authorized recruitment/pity JSON files")
    print("PASS managed update and full installer overlay preserved custom theme, modified + custom graph, .env, local DB/media, generated art and cached model bytes; existing global art preferences retained; customized old reward table, starter values and pity threshold preserved with official new recruitment merged")
    print("Full archive members",len(after),"update archive members",len(changed))
    for p in (old,full,update):print(p.name,p.stat().st_size,sha(p.read_bytes()))
