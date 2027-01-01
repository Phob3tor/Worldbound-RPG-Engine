"""Visual identity is tested at the real graph input, never inferred from mock pixels."""
import asyncio
import copy
import io
from types import SimpleNamespace
from PIL import Image
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from ud.content import module_scope,read
from ud.compatibility import candidates
from ud.rpg import foundation,image_prompt_data,finalize,local_bio
from ud import flux,art_direction,enemy_portraits as ep,private_art,jobs,media
from ud.db import Account,Character,Job,Base,Entry
from ud.generation_settings import default_generation_settings
from ud.mock import schema
from ud.comfy import validate_graph
from ud.portrait_visual import redact_workflow,workflow_diagnostics,_pick_compatible


def base_for(faction,subtype=None,form=None,gender="female",seed=19):
    p=read("species")[faction];t=next((x for x in p["subtypes"] if x["id"]==subtype),p["subtypes"][0]);sid=t["id"]
    return foundation(seed,"custom",{"faction_id":faction,"subtype":sid,"form":form or t["forms"][0]["value"],"archetype":next(iter(candidates(faction,sid))),"gender":gender})


@pytest.mark.parametrize("module,faction,subtype,form,terms",[
    ("modern-horror","werewolves","moonbound","hybrid lupine form",("fur","wolf ears","canine muzzle")),
    ("modern-horror","vampires","feral","monstrous humanoid",("fangs","pallor","predatory")),
    ("modern-horror","undead","ghoul","gaunt humanoid",("gaunt","dead eyes","elongated")),
    ("modern-horror","undead","zombie","reanimated humanoid",("dead eyes","reanimated","skin")),
    ("modern-horror","spirits","poltergeist","floating silhouette",("translucent","contours","ectoplasm")),
    ("modern-horror","angels","radiant","winged celestial humanoid",("feather","celestial","luminous")),
    ("modern-horror","demons","cinderborn","horned humanoid",("horn","infernal","unnatural")),
    ("arcane-realms","orcs","steppe",None,("lower ivory tusks","wide heavy jaw","massive muscular")),
    ("arcane-realms","high_elves","starborn",None,("pointed ears","high cheekbones")),
    ("arcane-realms","undead","skeleton",None,("skelet","bone","eye socket")),
    ("arcane-realms","dragonkin","embercrest",None,("draconic muzzle","scale","reptilian")),
    ("arcane-realms","constructs","stone_guardian",None,("stone","rune heart","articulated")),
    ("legends-of-olympus","cyclopes",None,None,("exactly one large central","no second eyes")),
    ("legends-of-olympus","centaurs",None,None,("four-legged horse body","no human legs")),
    ("legends-of-olympus","gorgons",None,None,("living serpents","scalp hair")),
    ("legends-of-olympus","harpies",None,None,("feathered wings","bird talons")),
    ("legends-of-olympus","divine_automata",None,None,("bronze","axle joints","no organic skin")),
])
def test_species_identity_preserved_in_all_rendering_media(module,faction,subtype,form,terms):
    with module_scope(module):
        b=base_for(faction,subtype,form);before=copy.deepcopy(b)
        details=image_prompt_data(b)
        assert details["visual_definition"]["layers"] and details["subject"]["faction_id"]==faction
        assert details["content"]!=details["original_content"]
        for style in ("photorealistic","anime","western-comic","fantasy-illustration","oil-painting","3d-render","pixel-art"):
            settings=default_generation_settings();settings["art_direction"]={"global_style":style}
            _,p,g,_=jobs.graph_for(settings,b,"portrait")
            node,field=p["map"]["prompt"]
            msg=g[str(node)]["inputs"][field]
            assert msg==p["_effective"]["prompt"]
            assert all(x.lower() in msg.lower() for x in terms),(module,faction,style,msg)
            assert art_direction.BUILTINS[style]["prompt"] in msg
            assert not validate_graph(g,schema())
        assert b==before


def test_stale_human_traits_are_omitted_and_valid_absence_preserved():
    with module_scope("arcane-realms"):
        b=base_for("undead","skeleton");b.update(hair_color="unique human strawberry-blonde hair",skin="unique pink healthy living skin",hairstyle="unique perm")
        before=copy.deepcopy(b);v=image_prompt_data(b)
        assert all(x not in v["content"] for x in (b["hair_color"],b["skin"],b["hairstyle"]))
        assert b==before
        assert _pick_compatible({"wings":"none","seed":3},"wings",[{"value":"none","weight":1},{"value":"feathered wings","weight":2}]) is None


def test_reusable_manifestation_and_boss_have_real_graph_anatomy(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'pool.db'}");Base.metadata.create_all(engine)
    with module_scope("modern-horror"),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="pool",password="x",display="pool",module_id="modern-horror",settings=default_generation_settings());db.add(a);db.commit()
        cl=next(iter(candidates("werewolves","moonbound")))
        key=ep.pool_key(cl,"female",43,"werewolves","moonbound","hybrid lupine form")
        old_key=ep.pool_key(cl,"female",43,"werewolves","moonbound")
        assert key!=old_key
        catalog=ep.catalog(db,a);assert key in catalog and old_key in catalog
        spec=catalog[key];prepared=ep._prepare(db,a,spec,diagnostic=True)
        assert prepared["diagnostic"]["subject"]["form"]=="hybrid lupine form"
        _,p,g,_=ep.graph_for(ep._settings(a),prepared)
        n,i=p["map"]["prompt"];text=g[n]["inputs"][i]
        assert "canine muzzle" in text.lower() and "WORLDBOUND ENEMY PORTRAIT" in text
        assert ep._fill({old_key:"old-image"},cl,"female",43,None,"werewolves","moonbound","hybrid lupine form")== (key,"old-image")
        assert ep._fill({key:"new-image",old_key:"old-image"},cl,"female",43,None,"werewolves","moonbound","hybrid lupine form")== (key,"new-image")
        restored=ep.portable_cache_data({**prepared,"spec":spec},set(),set())
        assert restored["key"]==key and restored["spec"]["form"]==spec["form"]
        boss=next(x for x in catalog.values() if x["kind"]=="boss" and x.get("faction_id")=="werewolves")
        data=ep._prepare(db,a,boss,diagnostic=True);_,p,g,_=ep.graph_for(ep._settings(a,"boss_portrait"),data)
        n,i=p["map"]["prompt"];assert "lupine" in g[n]["inputs"][i].lower()


def test_fixed_seed_preview_and_legacy_comparison_real_workflow_mapping(tmp_path):
    with module_scope("modern-horror"):
        settings=default_generation_settings();settings["flux_config"]={"loras":[{"id":"l","model":"illustration.safetensors","enabled":True,"trigger_words":"test ink mark","model_strength":.7,"clip_strength":0}]}
        a=SimpleNamespace(module_id="modern-horror",settings=settings)
        req=flux.TestRequest(subject={"faction_id":"werewolves","subtype":"moonbound","form":"hybrid lupine form","archetype":next(iter(candidates("werewolves","moonbound"))),"gender":"female"},seed=47,artstyle="anime")
        s,actual,seed,info=flux.lab_context(a,req,None);_,p,g,_=flux.image_graph(s,actual["prompt"],seed,composed=True,lab=True)
        diag=flux.lab_diagnostics(s,actual,seed,info,p,g)
        n,k=p["map"]["prompt"];assert g[n]["inputs"][k]==p["_effective"]["prompt"]
        assert diag["workflow"][n]["inputs"][k]==p["_effective"]["prompt"]
        assert diag["seed"]==47 and diag["original_prompt"]!=p["_effective"]["prompt"]
        assert p["_effective"]["prompt"].endswith("test ink mark") and diag["original_prompt"].endswith("test ink mark")
        assert any(x["label"]=="LoRA trigger words" for x in diag["parts"])
        assert any(x["parameter"]=="prompt" and x["value"]==p["_effective"]["prompt"] for x in diag["workflow_inputs"])
        old=req.model_copy(update={"legacy_prompt":True});s0,actual0,seed0,info0=flux.lab_context(a,old,None);_,p0,g0,_=flux.image_graph(s0,actual0["prompt"],seed0,composed=True,lab=True)
        assert p0["_effective"]["prompt"]==diag["original_prompt"] and p0["_effective"]["seed"]==47
        g["100"]={"class_type":"Example","inputs":{"apiToken":"privateTOKEN","password":"privatePW","custom_header":"Bearer abcd1234example","text":"harmless"}}
        safe=workflow_diagnostics(p,g)
        assert safe["workflow_redacted"] and "privateTOKEN" not in repr(safe) and "privatePW" not in repr(safe) and "abcd1234example" not in repr(safe)
        assert g["100"]["inputs"]["apiToken"]=="privateTOKEN" and safe["workflow"]["100"]["inputs"]["text"]=="harmless"


def test_persistent_targeted_regeneration_seed_and_atomic_failure(tmp_path,monkeypatch):
    engine=create_engine(f"sqlite:///{tmp_path/'private.db'}");Base.metadata.create_all(engine);sessions=sessionmaker(engine,expire_on_commit=False)
    monkeypatch.setattr(private_art,"Session",sessions);monkeypatch.setattr(jobs,"Session",sessions)
    import ud.db as dbmodule
    monkeypatch.setattr(dbmodule,"Session",sessions)
    folder=tmp_path/"media";folder.mkdir();monkeypatch.setattr(media,"MEDIA",folder)
    buf=io.BytesIO();Image.new("RGB",(64,64),"red").save(buf,"PNG");raw=buf.getvalue()
    seen=[]
    async def wait(_,graph,*args,**kwargs):
        seen.append(copy.deepcopy(graph));raise RuntimeError("Intentional mock failure")
    async def okay(_,graph,*args,**kwargs):seen.append(copy.deepcopy(graph));return {}
    async def download(*args,**kwargs):return raw
    async def release(*args,**kwargs):pass
    monkeypatch.setattr(private_art,"image_client",lambda s:object());monkeypatch.setattr(private_art,"wait_image",wait)
    monkeypatch.setattr(private_art,"download_image",download);monkeypatch.setattr(private_art,"release_after_image",release);monkeypatch.setattr(private_art,"extract_output",lambda *args:None)
    with module_scope("modern-horror"),sessions() as db:
        a=Account(username="owner",password="x",display="owner",module_id="modern-horror",settings=default_generation_settings());b=Account(username="outside",password="x",display="outside",module_id="modern-horror",settings=default_generation_settings());db.add_all([a,b]);db.flush();ids=[];old={};states={}
        for i in range(8):
            state=base_for("werewolves" if i<7 else "vampires",seed=100+i);state=finalize(state,local_bio(state))
            mid=media.store_image(db,a.id,raw);state["private_art_current"]={"id":mid,"metadata":{"seed":900+i},"manual":False};state["private_art_manual"]=False
            c=Character(owner=a.id,name=f"Character {i}",rank=state["rank"],level=state["level"],archetype=state["archetype"],state=state,portrait=mid);db.add(c);db.flush();ids.append(c.id);old[c.id]=mid;states[c.id]=copy.deepcopy(state)
        outsider=Character(owner=b.id,name="Outside",rank=states[ids[0]]["rank"],archetype=states[ids[0]]["archetype"],state=states[ids[0]]);db.add(outsider);db.commit()
        result=private_art.queue_portraits(private_art.PortraitSelection(species="werewolf",seed_mode="original"),db,a)
        assert result["added"]==7 and result["dispatched"]==5 and result["remaining"]==2
        for i,jid in enumerate(result["ids"]):
            j=db.get(Job,jid);assert j.payload["settings"]["_portrait_seed_override"]==900+i and j.payload["base"]["seed"]==100+i
        failed_id=result["ids"][0];success_id=result["ids"][1];aid=a.id
    asyncio.run(jobs.execute_job(failed_id))
    with sessions() as db:
        assert db.get(Job,failed_id).status=="failed"
        assert db.get(Character,ids[0]).state==states[ids[0]] and db.get(Character,ids[0]).portrait==old[ids[0]]
    monkeypatch.setattr(private_art,"wait_image",okay)
    asyncio.run(jobs.execute_job(success_id))
    with sessions() as db:
        c=db.get(Character,ids[1]);j=db.get(Job,success_id);assert j.status=="complete",j.error
        assert c.portrait!=old[c.id] and c.state["private_art_current"]["metadata"]["seed"]==901
        assert c.state["private_art_history"][0]["id"]==old[c.id]
        assert all(c.state[k]==before for k,before in states[c.id].items() if not k.startswith("private_art_"))
        assert db.get(Character,ids[7]).portrait==old[ids[7]]
    art_direction.fill_private_plan()
    with sessions() as db:
        plan=db.get(Entry,result["selection_id"]);assert len(plan.data["remaining"])==1
        j=next(j for j in db.scalars(select(Job).where(Job.owner==aid)) if j.payload.get("target")==ids[5]);assert j.payload["settings"]["_portrait_seed_override"]==905


def test_dual_encoder_receives_same_final_species_prompt(monkeypatch):
    with module_scope("modern-horror"):
        settings=default_generation_settings();b=base_for("werewolves","moonbound","hybrid lupine form")
        from ud.comfy import profile_graph
        def dual(*args,**kwargs):
            p,g,digest=profile_graph(*args,**kwargs)
            n,k=p["map"]["prompt"];node=g[n];node["class_type"]="CLIPTextEncodeFlux"
            node["inputs"].pop(k);node["inputs"].update(clip_l="a normal human portrait",t5xxl="old contradictory human face",guidance=3.5)
            p["map"]["prompt"]=[n,"clip_l"]
            return p,g,digest
        monkeypatch.setattr(flux,"profile_graph",dual)
        _,p,g,_=jobs.graph_for(settings,b,"portrait")
        n,k=p["map"]["prompt"]
        assert g[n]["inputs"]["clip_l"]==g[n]["inputs"]["t5xxl"]==p["_effective"]["prompt"]
        assert "canine muzzle" in g[n]["inputs"]["t5xxl"].lower()
        assert not any("contradictory human face" in str(x) for x in g.values())


def test_targeted_enemy_original_seed_and_new_seed_keep_identity(tmp_path,monkeypatch):
    engine=create_engine(f"sqlite:///{tmp_path/'seed.db'}");Base.metadata.create_all(engine)
    with module_scope("modern-horror"),sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="seed",password="x",display="seed",module_id="modern-horror",settings=default_generation_settings());db.add(a);db.commit()
        cl=next(iter(candidates("werewolves","moonbound")));key=ep.pool_key(cl,"female",43,"werewolves","moonbound","hybrid lupine form")
        spec=ep.catalog(db,a)[key]
        e=Entry(owner=a.id,kind=ep.KIND,name=key,data={**ep._prepare(db,a,spec),"generation":{"status":"complete","metadata":{"seed":777}}})
        db.add(e);db.commit()
        result=ep.queue_impl(ep.QueueOptions(keys=[key],regenerate=True,seed_mode="original"),db,a,summary=True)
        assert result["added"]==1
        data=copy.deepcopy(e.data);s=data["generation"]["settings"]
        _,p,g,_=ep.graph_for(s,data);assert p["_effective"]["seed"]==777
        original_prompt=p["_effective"]["prompt"]
        data["generation"]["status"]="complete";data["generation"]["metadata"]={"seed":777};e.data=data;db.commit()
        result=ep.queue_impl(ep.QueueOptions(keys=[key],regenerate=True,seed_mode="new"),db,a,summary=True)
        assert result["added"]==1
        data=e.data;_,p,g,_=ep.graph_for(data["generation"]["settings"],data)
        assert p["_effective"]["seed"]!=777 and p["_effective"]["prompt"]==original_prompt
        assert data["spec"]["form"]=="hybrid lupine form"


def test_galactic_species_anatomy_all_variants_and_representative_styles():
    with module_scope("galactic-dominion"):
        profiles=read("species");assert len(profiles)>=16
        distinct={}
        for fid,profile in profiles.items():
            for sub in profile["subtypes"]:
                for form in sub["forms"]:
                    b=base_for(fid,sub["id"],form["value"])
                    d=image_prompt_data(b);raw=d["content"]
                    # Confirm the complete selected species anatomy and form
                    # definition are used, not only an abstract species label.
                    assert profile["visual"]["anatomy"].rstrip(". ") in raw
                    assert any(text.rstrip(". ") in raw for k in ("anatomy","details") if (text:=sub["visual"].get(k)))
                    assert d["subject"]["form"]==form["value"]
                    distinct[fid,sub["id"],form["value"]]=raw
        assert len(set(distinct.values()))==len(distinct)
        for fid,profile in profiles.items():
            if profile.get("portrait_pool_genderless"):
                sub=profile["subtypes"][0]["id"];cl=next(iter(candidates(fid,sub)))
                assert len({ep.pool_key(cl,g,71,fid,sub) for g in ("female","male","nonbinary")})==1
        for fid,terms in {"threxians":("chitin exoskeleton","compound eyes","mandibular"),"synthari":("articulated metal jaw","mechanical neck pistons","optical sensors"),"morvani":("facial tentacles","chromatophore"),"kharvok":("armored crocodilian snout","slit-pupil","scales")}.items():
            b=base_for(fid)
            for style in ("photorealistic","anime","western-comic","fantasy-illustration","oil-painting","3d-render","pixel-art"):
                settings=default_generation_settings();settings["art_direction"]={"global_style":style}
                _,p,g,_=jobs.graph_for(settings,b,"portrait");n,i=p["map"]["prompt"];prompt=g[n]["inputs"][i]
                assert all(x.lower() in prompt.lower() for x in terms),(fid,style,prompt)
                assert not validate_graph(g,schema())
