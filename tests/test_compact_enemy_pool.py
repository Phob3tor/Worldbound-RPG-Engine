"""Both portrait pools are subsets of the original keys, preserving identities."""
from types import SimpleNamespace
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud import enemy_portraits as ep, global_art as ga, shared_assets as shared
from ud.content import module_scope
from ud.module_registry import discover
from ud.db import Account, Base, Entry
from ud.portable import safe_settings


def test_all_eighteen_worlds_and_fallbacks():
    found=discover()
    # Check every installed module, including future additions; never silently skip invalid modules.
    assert len(found)>=18 and all(v.get("valid") for v in found.values())
    worlds=list(found)
    for mid in worlds:
        full=ga._catalog(mid)["enemy"]; compact=ga._selected_catalog(mid,{"enemy_pool_mode":"compact"})["enemy"]
        originals={k:v for k,v in full.items() if v["kind"]=="pool"}
        subset={k:v for k,v in compact.items() if v["kind"]=="pool"}
        assert len(subset)<len(originals),mid
        assert {k:v for k,v in full.items() if v["kind"]!="pool"}=={k:v for k,v in compact.items() if v["kind"]!="pool"}
        assert all(full[k]==v for k,v in compact.items())
        groups={ep._pool_group(k):k for k in subset}
        assert len(groups)==len(subset)
        assert set(groups)=={ep._pool_group(k) for k in originals}
        assert all(v["variant"]==0 for v in subset.values())
        with module_scope(mid):
            cache={k:"image:"+k for k in subset}
            lookup=ep._compact_lookup(cache)
            # Sample real runtime appearance lookups across every world. All
            # detailed identities were exhaustively checked above by key.
            for k,v in list(originals.items())[::max(1,len(originals)//60)]:
                seed=v["variant"]
                while ep.stable_seed(seed)%ep.VARIANTS!=v["variant"]:seed+=1
                key,mid_=ep._fill(cache,v["archetype"],v["gender"],seed,None,v.get("faction_id"),v.get("subtype"),v.get("form"),lookup)
                assert key==k,(mid,key,k)
                assert mid_=="image:"+groups[ep._pool_group(k)],(mid,k,mid_)
        if mid=="dead-mans-frontier":
            assert len(originals)==7848 and len(subset)==216
        print(mid,len(originals),len(subset))
        assert ga._selected_catalog(mid,{"enemy_pool_mode":"compact","enemy_pool_overrides":{mid:"detailed"}})["enemy"]==full


def test_profile_switch_persists_and_does_not_remove_entries(tmp_path,monkeypatch):
    eng=create_engine("sqlite://");Base.metadata.create_all(eng)
    session=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(shared,"visible_shared",lambda *a,**k:{})
    monkeypatch.setattr(ep,"visible_shared",lambda *a,**k:{})
    monkeypatch.setattr(ep,"shared_bytes",lambda *a,**k:0)
    with session() as db, module_scope("underworld-dynasty"):
        a=Account(username="profile",password="test",display="Profile",settings={})
        db.add(a);db.flush()
        full=ep.catalog(db,a);compact=ep.compact_catalog(full)
        key=next(k for k in full if k not in compact)
        entry=Entry(owner=a.id,kind=ep.KIND,name=key,data={"key":key,"image":None,"generation":{"status":"queued"}})
        db.add(entry);db.commit()
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as e:ep.set_pool_mode(ep.PoolMode(mode="compact"),db,a)
        assert e.value.status_code==409
        ep.cancel(db,a)
        view=ep.set_pool_mode(ep.PoolMode(mode="compact"),db,a)
        assert view["pool_mode"]=="compact" and view["total"]==len(compact)
        assert db.get(Entry,entry.id) and db.get(Entry,entry.id).data["generation"]["status"]=="cancelled"
        assert safe_settings(a.settings)["enemy_pool_mode"]=="compact"
        assert ep.set_pool_mode(ep.PoolMode(mode="detailed"),db,a)["total"]==len(full)
        assert db.get(Entry,entry.id)


def test_global_plan_compact_and_detailed_counts(monkeypatch):
    monkeypatch.setattr(ga,"_save",lambda:None)
    monkeypatch.setattr(ga,"shared_records",lambda *a,**k:{})
    state={"settings":{"enemy_pool_mode":"compact","enemy_pool_overrides":{"underworld-dynasty":"detailed"}},"plan":None}
    monkeypatch.setattr(ga,"_state",lambda:state)
    result=ga.start(ga.Start(module_ids=["dead-mans-frontier","underworld-dynasty"],categories=["enemy"]),_=True)["plan"]
    assert result["worlds"]["dead-mans-frontier"]["total"]==419
    assert result["worlds"]["underworld-dynasty"]["total"]==174
    assert result["total"]==593
    assert all(x["key"] in ga._catalog(x["module_id"])["enemy"] for x in state["plan"]["items"])
