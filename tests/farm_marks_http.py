"""Actual HTTP marks allowance, reservation, settlement, cancel and portable restore.
Strong recruits are seeded into an isolated fixture; all economy actions use HTTP.
"""
import io,json,os,time,zipfile
import httpx
from sqlalchemy import select
from ud.db import Account,Character,Entry,Session
from ud.rpg import foundation,finalize,local_bio

BASE=os.environ["UD_TEST_URL"]
with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
    def get(path):return c.get("/api"+path).raise_for_status().json()
    def post(path,body=None):return c.post("/api"+path,json=body).raise_for_status().json()
    def register(user):
        a=post("/auth/register",{"username":user,"password":"test-password-123","game_mode":"progression"})
        c.headers["X-UD-Profile"]=a["id"]
        c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
        return a["id"]
    aid=register("marks-http")
    assert get("/farming")["marks"]["balance"]==5
    with Session() as db:
        assert db.scalar(select(Entry).where(Entry.owner==aid,Entry.kind=="farm_marks")) is None
        members=[]
        for i,cl in enumerate(("brawler","marksman","medic")):
            b=foundation(5000+i,overrides={"archetype":cl,"rank":6});b["level"]=100
            s=finalize(b,local_bio(b))
            row=Character(owner=aid,name=f"Fixture {cl}",rank=s["rank"],level=s["level"],archetype=cl,state=s)
            db.add(row);db.flush();members.append(row.id)
        db.commit()
    assert post("/farming/marks/claim")["balance"]==5
    assert post("/farming/marks/claim")["balance"]==5
    campaign={"mode":"campaign","mission":"roses_1","members":members,"control":"auto"}
    b=post("/battles",campaign)
    b=post("/battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
    assert b["status"]=="complete" and b["winner"]=="A"
    before=get("/farming")["marks"]["balance"]
    assert before==5+b["rewards"].get("farm_marks",0)
    post("/battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
    assert get("/farming")["marks"]["balance"]==before
    ach=post("/contracts/achievements/wins_1/claim")
    assert ach["reward"]["farm_marks"]==3
    assert get("/farming")["marks"]["balance"]==before+3
    all_claim=post("/contracts/claim-all")
    assert all_claim["reward"]["farm_marks"]>0
    before=get("/farming")["marks"]["balance"]
    assert post("/contracts/claim-all")["reward"]["farm_marks"]==0
    assert get("/farming")["marks"]["balance"]==before
    payload={"mission":"roses_1","members":members,"count":before+1}
    assert c.post("/api/farming",json=payload).status_code==409
    farm=post("/farming",{**payload,"count":before})
    assert farm["marks_reserved"]==before
    # Export during active reservation, with any in-flight result atomically captured.
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    snapshot=json.loads(zipfile.ZipFile(io.BytesIO(archive)).read("data.json"))
    fr=next(x["data"] for x in snapshot["entries"] if x["kind"]=="campaign_farm")
    wallet=next(x["data"] for x in snapshot["entries"] if x["kind"]=="farm_marks")
    assert wallet["balance"]==before-fr["marks_used"]
    current=post("/farming/"+farm["id"]+"/cancel")
    assert current["marks_reserved"]==0
    assert current["marks_used"]+current["marks_refunded"]==before
    assert get("/farming")["marks"]["balance"]==before-current["marks_used"]
    assert post("/farming/"+farm["id"]+"/cancel")==current
    for run in current["history"]:
        assert not get("/battles/"+run["battle_id"])["rewards"].get("farm_marks")
    # Read-only balance does not make an otherwise empty target unimportable.
    fresh=register("marks-http-restore")
    assert get("/farming")["marks"]["balance"]==5
    c.post("/api/portable/import",files={"file":("profile.zip",archive,"application/zip")}).raise_for_status()
    restored=get("/farming")
    assert restored["active"] is None
    assert restored["marks"]["balance"]==wallet["balance"]
    assert post("/farming/marks/claim")["balance"]==wallet["balance"]
    assert restored["history"][0]["marks_reserved"]==0
    assert restored["history"][0]["marks_used"]==fr["marks_used"]
print("PASS actual HTTP: daily claim once, normal combat marked drops only, claim-all contract and achievement marks, reservation cost, cancellation exact refund, active export restored inactive with same-day marks preserved")
