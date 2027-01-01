"""Owner-scoped preview gallery, exact graph reuse, safe full-generation gate."""
import asyncio,copy,io
from PIL import Image
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.content import module_scope
from ud.db import Base,Account,Character,Entry,Job,Media
from ud.generation_settings import default_generation_settings
from ud import asset_previews as preview,flux,media,jobs,mission_backgrounds as mb,enemy_portraits as ep,shared_assets,art_direction,generation_timing


def test_preview_selection_persistent_dispatch_review_and_exact_reuse(tmp_path,monkeypatch):
    engine=create_engine(f"sqlite:///{tmp_path/'preview.db'}");Base.metadata.create_all(engine);sessions=sessionmaker(engine,expire_on_commit=False)
    for mod in (preview,flux,jobs):monkeypatch.setattr(mod,"Session",sessions)
    import ud.db as db_module
    monkeypatch.setattr(db_module,"Session",sessions)
    mediapath=tmp_path/"media";mediapath.mkdir();monkeypatch.setattr(media,"MEDIA",mediapath)
    world=tmp_path/"underworld-dynasty";world.mkdir();(world/"assets").mkdir()
    monkeypatch.setattr(shared_assets,"module_path",lambda module_id=None:tmp_path/(module_id or "underworld-dynasty"))
    buf=io.BytesIO();Image.new("RGB",(128,128),(40,80,120)).save(buf,"PNG");raw=buf.getvalue()
    observed=[]
    async def wait(_,graph,*args,**kwargs):
        observed.append(copy.deepcopy(graph));return {"9":{"images":[{"filename":"mock.png"}]}}
    async def download(*args,**kwargs):return raw
    async def release(*args,**kwargs):return False
    monkeypatch.setattr(flux,"image_client",lambda s:object());monkeypatch.setattr(flux,"wait_image",wait);monkeypatch.setattr(flux,"download_image",download);monkeypatch.setattr(flux,"release_after_image",release)
    counts=preview.Counts(character_per_species=1,enemy=1,boss=0,background=0,equipment=1,ability=1,token=2,faction=0)
    with module_scope("underworld-dynasty"),sessions() as db:
        settings={**default_generation_settings(),"comfy_mode":"mock","flux_config":{"parameters":{"queue_limit":2}}}
        a=Account(username="owner",password="x",display="Owner",settings=settings);b=Account(username="other",password="x",display="Other",settings={**settings,"asset_queue_sizes":{"width":512,"icon_size":128}})
        db.add_all([a,b]);db.commit();aid,bid=a.id,b.id
        g=preview.start(preview.Start(counts=counts,seed=123,icon_size=128,background_width=512),db,a)
        assert g["plan"]["counts"]["total"]==6 and g["plan"]["counts"]["waiting"]==6 and g["plan"]["status"]=="dispatching"
        assert g["defaults"]["token"]==1 and g["plan"]["config"]["counts"]["token"]==2 and all(i.get("prompt") for i in g["items"])
        assert any(i["key"] and i["key"].startswith("token:") for i in g["items"])
        assert not preview.gallery(None,db,b)["plan"]
        with pytest.raises(HTTPException):preview.confirm(preview.Confirm(confirm=True),db,a)
        with pytest.raises(HTTPException):preview.confirm(preview.Confirm(confirm=False),db,a)
        with pytest.raises(HTTPException) as exc:preview.decide(g["items"][0]["id"],preview.Decision(decision="accepted"),db,b)
        assert exc.value.status_code==404
        assert not mb._cache(db,a.id) and not ep._cache(db,a.id) and not shared_assets.shared_records("background","underworld-dynasty")
        eta=generation_timing.timing("preview",db,a);assert eta["total"]==6 and eta["remaining"]==6 and eta["estimating"]
        preview.control(preview.Control(action="pause"),db,a)
        pid=g["plan"]["id"]
    preview.fill_preview_plan()
    with sessions() as db:assert not list(db.scalars(select(Job)))
    with module_scope("underworld-dynasty"),sessions() as db:
        a=db.get(Account,aid);preview.control(preview.Control(action="resume"),db,a)
    # Two queue slots: restart-safe pending items stay in persisted plan.
    preview.fill_preview_plan();preview.fill_preview_plan();preview.fill_preview_plan()
    with sessions() as db:
        assert len(list(db.scalars(select(Job))))==2 and len(db.get(Entry,pid).data["remaining"])==4
    for _ in range(10):
        preview.fill_preview_plan()
        with sessions() as db:
            jids=[j.id for j in db.scalars(select(Job).where(Job.status=="queued"))]
        for jid in jids:asyncio.run(jobs.execute_job(jid))
        if not jids:
            with sessions() as db:
                if db.get(Entry,pid).data["status"]=="review":break
    with module_scope("underworld-dynasty"),sessions() as db:
        a=db.get(Account,aid);g=preview.gallery(None,db,a);assert g["plan"]["status"]=="review",g["plan"]
        assert g["plan"]["counts"]["complete"]==6 and not mb._cache(db,aid) and not ep._cache(db,aid)
        assert not list(db.scalars(select(Character)))
        tokens=[i for i in g["items"] if i["kind"]=="token"];assert len(tokens)==2
        t1,t2=tokens;ability=next(i for i in g["items"] if i["kind"]=="ability")
        first_bytes=media.read_media_bytes(aid,t1["image"])[1]
        other=db.get(Account,bid)
        with pytest.raises(HTTPException) as ex:media.get_image(t1["image"],False,db,other)
        assert ex.value.status_code==404
        assert media.get_image(t1["image"],False,db,a)
        # Reject the ability, accept one token; try a different style on the other.
        preview.decide(t1["id"],preview.Decision(decision="accepted"),db,a)
        preview.decide(ability["id"],preview.Decision(decision="rejected"),db,a)
        g=preview.regenerate(t2["id"],preview.Variant(seed_mode="original",style_id="anime"),db,a)
        current=next(i for i in g["items"] if i["id"]==t2["id"])
        assert current["seed"]==t2["seed"] and current["decision"]=="pending" and current["variants"][0]["image"]==t2["image"]
    preview.fill_preview_plan()
    with sessions() as db:j=db.scalar(select(Job).where(Job.status=="queued"));jid=j.id
    asyncio.run(jobs.execute_job(jid));preview.fill_preview_plan()
    with module_scope("underworld-dynasty"),sessions() as db:
        a=db.get(Account,aid);b=db.get(Account,bid);g=preview.gallery(None,db,a)
        current=next(i for i in g["items"] if i["id"]==t2["id"]);assert current["style_id"]=="anime" and current["status"]=="complete" and current["seed"]==t2["seed"]
        preview.decide(t2["id"],preview.Decision(decision="accepted"),db,a)
        assert not shared_assets.shared_records("background","underworld-dynasty") and not mb._cache(db,aid)
        result=preview.confirm(preview.Confirm(confirm=True,include_enemies=False),db,a)
        assert result["reused"]==1 and result["skipped"]==1, result["reasons"]
        assert any("configuration changed" in r.get("reason","") for r in result["reasons"])
        assert result["gallery"]["plan"]["status"]=="confirmed" and result["planned"]["background"]>0
        row=mb._cache(db,aid)[t1["key"]];shared=row.data["image"]
        assert shared.startswith("wb-") and shared_assets.shared_path("underworld-dynasty",shared).read_bytes()==first_bytes
        assert mb.background_map(db,b).get(t1["key"])==shared and t2["key"] not in mb.background_map(db,b)
        full=db.get(Entry,result["plans"]["background"])
        assert full.data["regenerate"] is False and t1["key"] not in full.data["remaining"] and t2["key"] in full.data["remaining"] and ability["key"] in full.data["remaining"]
        assert result["rejected_new_seed_candidates"]==1
        assert full.data["settings"]["_preview_rejected_seeds"]["background"][ability["key"]]!=ability["seed"]
        # A regular queue batch spawned by the confirmed plan actually consumes
        # the new per-key seed, not the rejected deterministic preview seed.
        queued=mb.queue_impl(mb.QueueOptions(keys=[ability["key"]],width=512,icon_size=128),db,a,plan_settings=full.data["settings"],batch_id=full.id,summary=True)
        assert queued["added"]==1
        row=mb._cache(db,aid)[ability["key"]];_,p,_,_=mb.graph_for(row.data["generation"]["settings"],row.data)
        assert p["_effective"]["seed"]!=ability["seed"] and p["_effective"]["seed"]==full.data["settings"]["_preview_rejected_seeds"]["background"][ability["key"]]
        with pytest.raises(HTTPException) as ex:media.get_image(t1["image"],False,db,b)
        assert ex.value.status_code==404
        assert media.get_image(shared,False,db,b)
        result2=preview.confirm(preview.Confirm(confirm=True,include_enemies=False),db,a);assert result2["plans"]==result["plans"]


def test_preview_rejects_bad_counts_and_manual_configuration(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'preview2.db'}");Base.metadata.create_all(engine)
    with module_scope("underworld-dynasty"),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="a",password="x",display="A",settings=default_generation_settings());db.add(a);db.commit()
        zero=preview.Counts(**{k:0 for k in preview.GROUPS})
        with pytest.raises(HTTPException):preview.start(preview.Start(counts=zero),db,a)
        with pytest.raises(HTTPException):preview.start(preview.Start(overrides=flux.Params(batch_size=2)),db,a)
        assert not list(db.scalars(select(Entry).where(Entry.kind==preview.PLAN_KIND)))


@pytest.mark.parametrize("module",("underworld-dynasty","modern-horror","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune"))
def test_representative_preview_uses_real_prompts_in_all_worlds(tmp_path,module):
    from ud.content import read
    engine=create_engine(f"sqlite:///{tmp_path/'allworlds.db'}");Base.metadata.create_all(engine)
    with module_scope(module),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="world",password="x",display="World",module_id=module,settings=default_generation_settings());db.add(a);db.commit()
        counts=preview.Counts(**{k:1 for k in preview.GROUPS})
        g=preview.start(preview.Start(counts=counts,seed=89,background_width=512,icon_size=128),db,a)
        n=len({p.get("species",k) for k,p in read("species",{}).items()}) or 1
        assert g["plan"]["counts"]["total"]==n+7
        assert len({i["species"] for i in g["items"] if i["kind"]=="character"})==n
        plan=db.get(Entry,g["plan"]["id"])
        for item in preview._items(db,a,plan):
            d=item.data;render=d["render"];p=render["profile"];node,field=p["map"]["prompt"]
            assert render["graph"][str(node)]["inputs"][field]==p["_effective"]["prompt"]
            assert len(p["_effective"]["prompt"])>30 and render["configuration_id"]
        assert not mb._cache(db,a.id) and not ep._cache(db,a.id) and not list(db.scalars(select(Character)))
