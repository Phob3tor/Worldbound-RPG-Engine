"""Art direction regression checks, independent of GPU or external services."""
from copy import deepcopy
import io
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Entry,Base
from ud.content import module_scope
from ud import art_direction as art,shared_assets as shared
from ud.generation_settings import default_generation_settings
from ud.mission_backgrounds import KIND

def test_style_precedence_and_workflow_fingerprint():
    with module_scope("underworld-dynasty"):
        s=default_generation_settings()
        s["art_direction"]={"global_style":"anime","module_styles":{"underworld-dynasty":"noir"},
            "category_styles":{"item":"oil-painting"},"module_category_styles":{"underworld-dynasty":{"item":"pixel-art"}},
            "module_templates":{"underworld-dynasty":{"item":"$content. Additional visual layers."}}}
        x=art.image_settings(s,"item")
        p=art.compose_prompt(x,"item","Underworld Dynasty dagger, centered on medium-gray backdrop.")
        assert p["style_id"]=="pixel-art" and "medium-gray" in p["prompt"] and "Additional visual layers" in p["prompt"]
        assert art.compose_prompt(s,"item","blade",{"style_id":"watercolor"})["style_id"]=="watercolor"
        assert art.compose_prompt(s,"character_portrait","adult")["style_id"]=="noir"
        fp=art.settings_signature(x)
        assert art.settings_signature({**x,"width":512})!=fp
        assert art.settings_signature({**x,"comfy_url":"http://private:1234","request_timeout":12})==fp
        y={**x,"_loras":[{"id":"one","model":"a","model_strength":0.8,"display_name":"private name"}]}
        z={**x,"_loras":[{"id":"two","model":"a","model_strength":0.8,"display_name":"other label"}]}
        assert art.settings_signature(y)==art.settings_signature(z)!=fp

def test_shared_variant_history_and_secret_fields(tmp_path,monkeypatch):
    folder=tmp_path/"underworld-dynasty";folder.mkdir();(folder/"assets").mkdir()
    monkeypatch.setattr(shared,"module_path",lambda module_id=None:folder)
    with module_scope("underworld-dynasty"):
        buf=io.BytesIO();Image.new("RGB",(64,64),(30,40,50)).save(buf,format="PNG")
        raw=buf.getvalue();key="class:brawler"
        a=shared.store_shared("underworld-dynasty","background",key,raw,{"prompt":"legacy","settings":{"comfy_url":"secret","api_token":"secret"}})
        b=shared.store_shared("underworld-dynasty","background",key,raw,{"prompt":"new","signature":"new-signature","style_id":"anime","family":"configured","settings":{"width":64,"comfy_url":"secret"}})
        variants=shared.shared_variants("background",key)
        assert {r["id"] for r in variants}=={a,b}
        assert shared.find_variant("background",key,"new-signature")["id"]==b
        assert shared.find_variant("background",key,None,allow_legacy=True)["id"]==a
        assert all("secret" not in repr(r["settings"]) for r in variants)
        assert shared.shared_path("underworld-dynasty",a).exists()
        assert shared.shared_path("underworld-dynasty",b).exists()

def test_persistent_plan_pause_resume_cancel_is_owner_local(tmp_path):
    e=create_engine(f"sqlite:///{tmp_path/'art.db'}");Base.metadata.create_all(e)
    with sessionmaker(e,expire_on_commit=False)() as db,module_scope("underworld-dynasty"):
        a=Account(username="a",display="A",password="test",settings={});b=Account(username="b",display="B",password="test",settings={})
        db.add_all([a,b]);db.flush()
        entries=[]
        for owner in (a.id,b.id):
            row=Entry(owner=owner,kind=KIND,name="class:brawler",data={"key":"class:brawler","generation":{"status":"queued"}})
            db.add(row);entries.append(row)
        plan=Entry(owner=a.id,kind=art.PLAN_KIND,name="background",data={"status":"dispatching","remaining":["token:standard"],"total":1})
        db.add(plan);db.commit()
        assert art.queue_control(art.QueueControl(namespace="background",action="pause"),db,a)["changed"]==1
        db.refresh(plan);assert plan.data["status"]=="paused" and entries[0].data["generation"]["status"]=="paused" and entries[1].data["generation"]["status"]=="queued"
        art.queue_control(art.QueueControl(namespace="background",action="resume"),db,a);db.refresh(plan)
        assert plan.data["status"]=="dispatching" and entries[0].data["generation"]["status"]=="queued"
        art.queue_control(art.QueueControl(namespace="background",action="cancel"),db,a);db.refresh(plan)
        assert plan.data["status"]=="cancelled" and plan.data["remaining"]==[] and plan.data["cancelled_remaining"]==1
        assert entries[0].data["generation"]["status"]=="cancelled" and entries[1].data["generation"]["status"]=="queued"

def test_portable_art_filters_unrelated_fields():
    value={"art_direction":{"global_style":"anime","api_key":"secret","styles":[]},"asset_variants":{"background":{"class:brawler":"wb-"+"a"*32,"bad":"../secret"}},"comfy_url":"secret","asset_queue_sizes":{"width":512,"icon_size":128}}
    result=art.portable_art_settings(value)
    assert result["art_direction"]["global_style"]=="anime" and "secret" not in repr(result)
    assert result["asset_variants"]=={"background":{"class:brawler":"wb-"+"a"*32}}
    assert result["asset_queue_sizes"]=={"width":512,"icon_size":128}
