"""Shared roster query behavior for the battle picker."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Base, Account, Character
from ud.roster import roster
from ud.rpg import foundation, finalize, local_bio, stats
import pytest


@pytest.fixture
def roster_data(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path/'picker.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine)() as db:
        a = Account(username="picker", password="test", display="Picker")
        other = Account(username="other", password="test", display="Other")
        db.add_all([a, other])
        db.flush()
        active = []
        def add(i, owner=None, **flags):
            rank = i % 6 + 1
            base = foundation(i, overrides={"rank": rank, "gender": "female" if i % 2 == 0 else "male",
                                           "archetype": "medic" if i % 3 == 0 else "hacker"})
            state = finalize(base, local_bio(base))
            state["level"] = (i * 3) % 18 + 1
            state["identity"]["alias"] = "Special alias" if i % 5 == 0 else ""
            c = Character(owner=owner or a.id, name=f"Recruit {i:03}", rank=rank, level=state["level"],
                          archetype=state["archetype"], state=state, created=float(i), favorite=i%4==0, **flags)
            db.add(c)
            return c
        for i in range(72):
            active.append(add(i))
        extra_enemy = add(100, enemy=True)
        extra_archived = add(101, archived=True)
        extra_deleted = add(102, deleted=True)
        extra_other = add(103, owner=other.id)
        # A genuinely trained recruit must move to the top of a power sort,
        # regardless of rank and regardless of its original roster page.
        trained = active[0]
        trained.state["training"]["strength"] = 100
        trained.state["training"]["vitality"] = 100
        db.commit()
        yield db, a, active, extra_enemy, extra_archived, extra_deleted, extra_other
    engine.dispose()


def query(db, a, **kwargs):
    return roster(db=db, a=a, page=kwargs.pop("page", 1), limit=kwargs.pop("limit", 20), **kwargs)


def test_picker_power_is_globally_sorted_before_paging(roster_data):
    db, a, active, *_ = roster_data
    for sort, sign in (("power", -1), ("power_asc", 1)):
        expected = [c.id for c in sorted(active, key=lambda x:(sign*stats(x.state)["power"],x.id))]
        seen = []
        for page in range(1, 5):
            result = query(db, a, sort=sort, page=page)
            assert result["total"] == 72
            seen += [c["id"] for c in result["characters"]]
        assert seen == expected
        assert len(set(seen)) == 72
    assert query(db, a, sort="power")["characters"][0]["id"] == active[0].id


def test_picker_combines_filters_counts_exclusions_and_owner(roster_data):
    db, a, active, enemy, archived, deleted, other = roster_data
    # i=0, 60 have rank 1, female, medic, favorites and the alias.
    expected = [c for c in active if c.rank==1 and c.favorite and c.archetype=="medic"
                and c.state["gender"]=="female" and c.state["identity"]["alias"]=="Special alias"]
    assert len(expected) == 2
    filtered = query(db, a, q="Special alias", rank=1, archetype="medic", gender="female",
                     favorite=True, exclude=expected[0].id, sort="name", limit=1)
    assert filtered["total"] == 1
    assert filtered["characters"][0]["id"] == expected[1].id
    assert not query(db, a, q="Special alias", rank=1, archetype="medic", gender="female",
                     favorite=True, exclude=",".join(c.id for c in expected))["characters"]
    assert query(db, a, enemy=True)["characters"][0]["id"] == enemy.id
    assert query(db, a, archived=True)["characters"][0]["id"] == archived.id
    assert query(db, a, trash=True)["characters"][0]["id"] == deleted.id
    assert not query(db, a, q=other.name)["characters"]


def test_picker_sort_directions_are_stable_across_pages(roster_data):
    db, a, active, *_ = roster_data
    excluded = {c.id for c in active[:5]}
    for sort, field, sign in (("recent","created",-1),("oldest","created",1),
                             ("rank","rank",-1),("rank_asc","rank",1),
                             ("level","level",-1),("level_asc","level",1)):
        expected = [c.id for c in sorted((c for c in active if c.id not in excluded),
                                       key=lambda c:(sign*getattr(c,field),c.id))]
        first=query(db,a,sort=sort,exclude=",".join(excluded),limit=40)
        second=query(db,a,sort=sort,exclude=",".join(excluded),limit=40,page=2)
        assert first["total"]==second["total"]==67
        assert [x["id"] for x in first["characters"]+second["characters"]]==expected
    for sort, reverse in (("name",False),("name_desc",True)):
        expected=sorted((c for c in active if c.id not in excluded),key=lambda c:c.name,reverse=reverse)
        r=query(db,a,sort=sort,exclude=",".join(excluded),limit=100)
        assert [x["id"] for x in r["characters"]]==[c.id for c in expected]
