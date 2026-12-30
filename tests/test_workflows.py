import json,shutil
import pytest
import ud.comfy as comfy
from ud.rpg import parse_bio

def test_workflow_profiles_and_replacement(tmp_path,monkeypatch):
    shutil.copytree(comfy.WORKFLOWS,tmp_path/"workflows");root=tmp_path/"workflows"
    monkeypatch.setattr(comfy,"WORKFLOWS",root)
    for name in comfy.load_profiles():
        p,g,h=comfy.profile_graph(name,params={"seed":42,"prompt":"test portrait"})
        for key,value in (("seed",42),("prompt","test portrait")):
            if key in p["map"]:
                node,field=p["map"][key];assert g[node]["inputs"][field]==value
        assert len(h)==64
    p,g,h=comfy.profile_graph("flux_fp8")
    new=root/"portrait"/"replaced.api.json";new.write_text(json.dumps(g,indent=2))
    p2,g2,h2=comfy.profile_graph("flux_fp8",{"file":"portrait/replaced.api.json"},{"seed":999})
    assert h!=h2 and g2[p2["map"]["seed"][0]]["inputs"]["seed"]==999
    assert json.loads(new.read_text())==g
    new.write_text('{"nodes":[]}')
    with pytest.raises(comfy.WorkflowError):comfy.profile_graph("flux_fp8",{"file":"portrait/replaced.api.json"})
    new.write_text("{bad")
    with pytest.raises(ValueError):comfy.profile_graph("flux_fp8",{"file":"portrait/replaced.api.json"})
    with pytest.raises(comfy.WorkflowError):comfy.profile_graph("flux_fp8",{"map":{"seed":["9999","seed"]}})
def test_biography_validation():
    with pytest.raises(ValueError):parse_bio('{"first_name":"Missing fields"}')
    assert parse_bio('{"first_name":"A","last_name":"B","personality":"quiet","biography":"Fictional adult.","motivation":"a new home"}')["first_name"]=="A"
