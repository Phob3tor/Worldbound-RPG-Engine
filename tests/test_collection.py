"""Evidence-only collection persistence and owner-local opt-in defaults."""
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Entry,Battle,uid,now
from ud.gear_rules import roll_gear
from ud.collection_gallery import LOOT,DISCOVERY,sync_owner,gallery,loot,validate_loot
from ud.notifications import inbox,Preferences,preferences,Action,action

def test_empty_read_training_exclusion_and_legacy_discovery(tmp_path):
    e=create_engine("sqlite:///"+str(tmp_path/"local.sqlite"))
    Base.metadata.create_all(e)
    with sessionmaker(e,expire_on_commit=False)() as db:
        a=Account(username="a",password="x",display="A");b=Account(username="b",password="x",display="B")
        db.add_all([a,b]);db.commit()
        assert gallery(db=db,a=a)["history_count"]==0 and inbox(db=db,a=a)["total"]==0
        assert list(db.scalars(select(Entry)))==[]
        sample=roll_gear(123);sample.update(id=uid(),source={"mode":"campaign"})
        fake={"loot_awarded":[sample],"units":[{"side":"B","faction_id":"iron_harbor","record":{"uses":{"fake_ability":1}}}],"log":[{"kind":"ability","ability":"other_fake"}]}
        db.add(Battle(owner=a.id,mode="training",state=fake,status="complete"));db.commit()
        assert gallery(db=db,a=a)["history_count"]==0
        assert list(db.scalars(select(Entry)))==[]
        # Simulate a pre-v1.7 persisted battle and inventory; migration backfill
        # can recover the Battle loot even if the old item was already salvaged.
        db.info["collection_import"]=True
        db.add(Battle(owner=a.id,mode="campaign",state=fake,status="complete"));db.commit()
        db.info.pop("collection_import")
        sync_owner(db,a.id);db.commit()
        rows=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==LOOT)))
        assert len(rows)==1 and rows[0].data["evidence"]=="battle"
        assert rows[0].data["item_id"]==sample["id"]
        assert gallery(db=db,a=b)["history_count"]==0
        # Same original acquisition reimported with a remapped gear link remains
        # one historical record, while the actual item is now owned.
        item={**sample,"id":uid(),"collection_origin":sample["id"]}
        db.add(Entry(id=item["id"],owner=a.id,kind="gear",name=item["name"],data=item));db.commit()
        assert gallery(db=db,a=a)["history_count"]==1
        hist=loot(rarity=None,source="",set_id="",slot="",query="",page=1,limit=30,db=db,a=a)
        assert hist["items"][0]["owned"]
        # Explicit preference, then mark the actual local calendar event read.
        r=preferences(Preferences(rewards=True),db=db,a=a);nid=next(x["id"] for x in r["items"] if x["id"].startswith("reward:login:"))
        assert action(Action(action="read",ids=[nid]),db=db,a=a)["unread"]==r["unread"]-1
        assert inbox(db=db,a=b)["total"]==0
    e.dispose()
