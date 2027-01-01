"""Public API settlement ownership, accrual, and profile restore."""
import io,uuid
from fastapi.testclient import TestClient
from ud.main import app
from ud.auth import attempts
from ud import settlement

def test_settlement_profile_roundtrip(monkeypatch):
    attempts.clear()
    clock=[settlement.now()]
    monkeypatch.setattr(settlement,"now",lambda:clock[0])
    def register(c,module):
        r=c.post("/api/auth/register",json={"username":"settle-"+uuid.uuid4().hex[:12],"password":"test-settlement-pw","game_mode":"sandbox","module_id":module})
        assert r.is_success,r.text
        c.headers["X-UD-Profile"]=r.json()["id"]
    def req(c,method,path,**kwargs):
        r=c.request(method,"/api/"+path,**kwargs)
        assert r.is_success,(method,path,r.text)
        return r
    with TestClient(app) as src, TestClient(app) as dst, TestClient(app) as old:
        register(src,"ashes-of-humanity")
        register(dst,"ashes-of-humanity")
        register(old,"underworld-dynasty")
        assert req(old,"GET","settlement").json()["enabled"] is False
        assert old.post("/api/settlement/claim",json={}).status_code==404
        s=req(src,"GET","settlement").json()
        assert len(s["buildings"])==14 and {"scrap","metal","components","electronics","fuel","water","food","medical_supplies","research_data","biomass","rare_alloys","energy_cells"}<=set(s["material_names"])
        b=next(x for x in s["buildings"] if x["assignment_capacity"]>0 and x["production"])
        c=req(src,"POST","characters",json={"seed":121,"overrides":{"rank":3}}).json()
        cid=c["id"]
        assert dst.post("/api/settlement/assign",json={"building":b["id"],"members":[cid]}).status_code==422
        req(src,"POST","settlement/assign",json={"building":b["id"],"members":[cid]})
        assert src.post("/api/battles",json={"mode":"arena","members":[cid],"rank":1,"level":1,"size":1}).status_code==409
        assert src.patch("/api/characters/"+cid,json={"archived":True}).status_code==409
        clock[0]+=9*3600
        # Export mid-production, fresh GET on recipient must not create persistent state.
        before=req(src,"GET","settlement").json()
        assert before["pending"]
        assert req(dst,"GET","settlement").json()["assigned_ids"]==[]
        raw=req(src,"POST","portable/export",json={"kind":"profile"}).content
        # Restore clock fixture simulates elapsed time; portable bounds refer to
        # the same server clock as settlement under normal production conditions.
        r=req(dst,"POST","portable/import",files={"file":("settlement.zip",raw,"application/zip")}).json()
        assert r["characters"]==1
        after=req(dst,"GET","settlement").json()
        assert after["assigned_ids"]==r["new_ids"] and cid not in after["assigned_ids"]
        assert after["pending"]==before["pending"]
        assert after["materials"]==before["materials"]
        claimed=req(dst,"POST","settlement/claim",json={}).json()
        assert claimed["last_action"]["claimed"]==after["pending"]
        second=req(dst,"POST","settlement/claim",json={}).json()
        assert second["last_action"]["claimed"]=={}
        assert req(src,"GET","settlement").json()["pending"]==before["pending"]
        assert dst.post("/api/portable/import",files={"file":("settlement.zip",raw,"application/zip")}).status_code==422
        req(src,"POST","settlement/assign",json={"building":b["id"],"members":[]})
        battle=req(src,"POST","battles",json={"mode":"arena","members":[cid],"rank":1,"level":1,"size":1}).json()
        assert battle["status"]=="active"
        assert src.post("/api/settlement/assign",json={"building":b["id"],"members":[cid]}).status_code==409
