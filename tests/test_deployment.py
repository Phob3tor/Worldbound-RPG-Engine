"""Portable installer tests: no model download, Docker, credentials or GPU required."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile
import pytest

SPEC=importlib.util.spec_from_file_location("wb_deploy",Path(__file__).resolve().parents[1]/"deployment/manage.py")
deploy=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(deploy)

def model(data=b"0123456789"):
    return {"repo":"test/public","revision":"a"*40,"file":"sample.gguf","target":"llm/sample.gguf",
            "bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"license":"Apache-2.0"}

def test_catalogue_and_hardware():
    assert set(deploy.HARDWARE)=={"low","medium","high","enthusiast","workstation"}
    for m in deploy.MODELS.values():
        assert m["bytes"]>10**8 and len(m["sha256"])==64 and len(m["revision"])==40
        assert m["license"]=="Apache-2.0"
    flux,llm,specs=deploy.compute_models("enthusiast")
    assert flux=="flux-q6" and llm=="qwen-7b-q4"
    assert {i for i,_ in specs}=={"flux-q6","qwen-7b-q4","clip","t5","vae"}
    assert len(deploy.compute_models("workstation")[2])==2

def test_install_plan_no_mutation(tmp_path,monkeypatch):
    monkeypatch.setattr(deploy,"ENV",tmp_path/".env")
    monkeypatch.setattr(deploy,"gpu_vram",lambda:None)
    args=deploy.parser().parse_args(["install","--plan","--mode","complete","--hardware","enthusiast"])
    deploy.install(args)
    assert not deploy.ENV.exists()

def test_env_preserves_unknown_and_secrets(tmp_path,monkeypatch):
    env=tmp_path/".env"
    env.write_text("# user comment\nUD_SETUP_KEY='private'\nUD_PORT=9999 # local\nCUSTOM=stay\n")
    monkeypatch.setattr(deploy,"ENV",env)
    deploy.write_env({"UD_PORT":"12345","WB_MODELS_DIR":"D:/Some Models"})
    text=env.read_text()
    assert "# user comment" in text and "UD_SETUP_KEY='private'" in text and "CUSTOM=stay" in text
    assert deploy.load_env()["WB_MODELS_DIR"]=="D:/Some Models"
    assert deploy.load_env()["UD_PORT"]=="12345"

class MockResponse(io.BytesIO):
    def __init__(self,data,status,headers):
        super().__init__(data);self.status=status;self.headers=headers

def test_resume_and_skip_verified_download(tmp_path,monkeypatch):
    m=model();part=tmp_path/"llm/sample.gguf.part";part.parent.mkdir();part.write_bytes(b"0123")
    requests=[]
    def urlopen(req,timeout):
        requests.append(req)
        assert req.get_header("Range")=="bytes=4-"
        assert "https://huggingface.co/test/public/resolve/" in req.full_url
        return MockResponse(b"456789",206,{"Content-Range":"bytes 4-9/10"})
    monkeypatch.setattr(deploy.urllib.request,"urlopen",urlopen)
    deploy.download_model(tmp_path,m)
    assert (tmp_path/"llm/sample.gguf").read_bytes()==b"0123456789"
    assert not part.exists()
    deploy.download_model(tmp_path,m)
    assert len(requests)==1

def test_download_does_not_replace_user_model(tmp_path):
    p=tmp_path/"llm/sample.gguf";p.parent.mkdir();p.write_bytes(b"custom")
    with pytest.raises(deploy.DeploymentError,match="Existing model differs"):
        deploy.download_model(tmp_path,model())
    assert p.read_bytes()==b"custom"

def test_download_hash_failure_not_published(tmp_path,monkeypatch):
    monkeypatch.setattr(deploy.urllib.request,"urlopen",lambda *a,**k:MockResponse(b"abcdefghij",200,{}))
    with pytest.raises(deploy.DeploymentError,match="SHA256"):
        deploy.download_model(tmp_path,model(),retries=1)
    assert not (tmp_path/"llm/sample.gguf").exists()
    assert list((tmp_path/"llm").glob("*.failed-*"))

def test_refuse_archive_escape(tmp_path):
    p=tmp_path/"bad.zip"
    with zipfile.ZipFile(p,"w") as z:z.writestr("../escaped.txt","bad")
    with zipfile.ZipFile(p) as z:
        with pytest.raises(deploy.DeploymentError):deploy.zip_entries(z)

def test_update_keeps_custom_workflow_mapping(tmp_path,monkeypatch):
    monkeypatch.setattr(deploy,"ROOT",tmp_path)
    w=tmp_path/"workflows";w.mkdir()
    original=b'{"node":"original"}';custom=b'{"node":"custom"}';old_manifest={"old":{"file":"old.api.json","map":{"x":"custom"}}}
    (w/"old.api.json").write_bytes(custom)
    (w/"workflow_profiles.json").write_text(json.dumps(old_manifest))
    baseline={"sha256":{"workflows/old.api.json":hashlib.sha256(original).hexdigest(),
                        "workflows/workflow_profiles.json":hashlib.sha256(b"default").hexdigest()}}
    archive=tmp_path/"update.zip"
    with zipfile.ZipFile(archive,"w") as z:
        z.writestr("deployment/previous-workflows.json",json.dumps(baseline))
        z.writestr("workflows/old.api.json",b'{"node":"upstream"}')
        z.writestr("workflows/workflow_profiles.json",json.dumps({"old":{"file":"old.api.json"},"new":{"file":"new.api.json"}}))
        z.writestr("workflows/new.api.json","{}")
        z.writestr(".env","do not overwrite")
        z.writestr("modules/old/assets/generated/portrait.jpg","never overwrite")
    deploy.overlay_release(archive)
    assert (w/"old.api.json").read_bytes()==custom
    assert list(w.glob("old.api.upstream-*.json"))
    merged=json.loads((w/"workflow_profiles.json").read_text())
    assert merged["old"]==old_manifest["old"] and "new" in merged
    assert not (tmp_path/".env").exists() and not (tmp_path/"modules/old/assets/generated/portrait.jpg").exists()

def test_installation_art_operator_key_generated_and_preserved(tmp_path,monkeypatch,capsys):
    env=tmp_path/".env"
    monkeypatch.setattr(deploy,"ENV",env)
    monkeypatch.setattr(deploy,"preflight",lambda *a,**kw:None)
    monkeypatch.setattr(deploy,"compose",lambda *a,**kw:None)
    monkeypatch.setattr(deploy,"gpu_vram",lambda:None)
    args=deploy.parser().parse_args(["install","--mode","mock","--yes","--no-test","--models-dir",str(tmp_path/"models")])
    deploy.install(args)
    assert not deploy.load_env().get("WB_ART_OPERATOR_KEY")
    deploy.write_env({"WB_ART_REQUIRE_OPERATOR_KEY":"true"})
    deploy.install(args)
    key=deploy.load_env()["WB_ART_OPERATOR_KEY"]
    assert len(key)>=24 and key not in capsys.readouterr().out
    deploy.install(args)
    assert deploy.load_env()["WB_ART_OPERATOR_KEY"]==key
    assert key not in capsys.readouterr().out
    deploy.write_env({"WB_ART_OPERATOR_KEY":"","UD_SETUP_KEY":"a-private-strong-setup-key"})
    deploy.install(args)
    assert deploy.load_env()["WB_ART_OPERATOR_KEY"]==""

def test_pinned_engine_version_updates_after_backup(tmp_path,monkeypatch):
    monkeypatch.setattr(deploy,"ROOT",tmp_path)
    monkeypatch.setattr(deploy,"ENV",tmp_path/".env")
    (tmp_path/".env").write_text("WB_ENGINE_VERSION=1.16.0\nCUSTOM=stay\n")
    src=tmp_path/"backend/ud/__init__.py"
    src.parent.mkdir(parents=True)
    src.write_text('__version__ = "1.17.0"\n')
    events=[]
    monkeypatch.setattr(deploy,"backup",lambda restart:events.append(("backup",deploy.load_env()["WB_ENGINE_VERSION"])))
    monkeypatch.setattr(deploy,"compose",lambda *a,**k:events.append(("build",deploy.load_env()["WB_ENGINE_VERSION"])))
    args=deploy.parser().parse_args(["update","--yes"])
    deploy.update(args)
    assert events==[("backup","1.16.0"),("build","1.17.0")]
    assert deploy.load_env()["CUSTOM"]=="stay"
