"""Fluid Experience transport, compatibility and error boundary regression."""
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy.exc import OperationalError,IntegrityError
from ud.main import app
from ud import __version__
from ud.module_registry import discover,compatible
from ud.art_direction import freeze_policy

def test_loader_keeps_all21_legacy_manifest_versions():
    assert __version__=="1.21.0"
    assert compatible(["1.20.x"])
    worlds=discover(force=True)
    assert len(worlds)==21
    assert all(r["valid"] for r in worlds.values())

def test_legacy_public_asset_revalidates_no_download():
    client=TestClient(app)
    path="/api/modules/underworld-dynasty/assets/logo.svg"
    a=client.get(path);assert a.status_code==200,a.text
    assert a.headers["cache-control"].startswith("public")
    etag=a.headers["etag"];assert etag
    b=client.get(path,headers={"If-None-Match":"W/"+etag});assert b.status_code==304 and not b.content
    c=client.get(path,headers={"If-None-Match":'"different"'});assert c.status_code==200 and c.content==a.content
    assert client.get("/api/modules/underworld-dynasty/assets/generated/fake.svg").status_code==404

def test_error_boundary_redacts_raw_database_and_invalid_input():
    probe=FastAPI(exception_handlers=app.exception_handlers)
    @probe.get("/database")
    def database():raise OperationalError("secret SQL","secret credentials",Exception("secret"))
    @probe.get("/conflict")
    def conflict():raise IntegrityError("secret SQL","secret credentials",Exception("secret"))
    @probe.get("/file")
    def file():raise OSError("secret/path")
    class Payload(BaseModel):
        tokens:int
    @probe.post("/validation")
    def validate(payload:Payload):return payload
    client=TestClient(probe)
    for endpoint,status in ("/database",503),("/conflict",409),("/file",503):
        r=client.get(endpoint);assert r.status_code==status and "secret" not in r.text and r.json()["detail"]
    r=client.post("/validation",json={"tokens":"secret-raw-password"})
    assert r.status_code==422 and "secret-raw-password" not in r.text
    assert r.json()["detail"][0]["loc"]==["body","tokens"]

def test_visual_preferences_not_copied_into_image_job_settings():
    settings={"fluid_interface":{"widgets":["roster"]},"custom_game":{"rule":"test"},"comfy_mode":"mock","portrait_model":"preserved"}
    frozen=freeze_policy(settings)
    assert "fluid_interface" not in frozen and "custom_game" not in frozen
    assert frozen["portrait_model"]=="preserved" and "fluid_interface" in settings
