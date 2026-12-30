"""Modern Horror's authored data and new bounded engine operations."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,DAMAGE,read,ranks
from ud.rpg import foundation,finalize,local_bio,compatible_class,ability_compatible,stats,learn_abilities
from ud.names import choose_name,name_key,name_text
from ud.combat import make_battle,simulate,action,estimate,apply_status,valid_targets,available,damage_raw,flag_effects,check_end
from ud.synergies import definitions,resolve

@pytest.fixture(autouse=True)
def horror():
    with module_scope("modern-horror"):yield

def recruit(i,cl="executioner",faction="hunters",rank=6,level=80):
    b=foundation(i,"custom",{"archetype":cl,"faction_id":faction,"rank":rank})
    b["level"]=level
    st=finalize(b,local_bio(b))
    return {"id":f"{i}","name":name_text(st["identity"]),"state":st}

def start(a,b,companions=None):
    s=make_battle([a,*(companions or [])],b,72,difficulty="hard")
    s["order"]=["A0",*[u["id"] for u in s["units"] if u["id"]!="A0"]];s["turn"]=0
    s["units"][0]["ap"]=5
    return s

def find_state(s,id):
    return next(u for u in s["units"] if u["id"]==id)

def test_authored_catalog_has_distinct_definitions_and_legal_starter_roles():
    assert len(classes())==12 and len(abilities())==200
    assert len(read("species"))==8 and len(DAMAGE)==10
    assert len(read("status_effects"))>=40
    assert len({json.dumps(x["effects"],sort_keys=True) for x in abilities().values()})>=175
    status_ids={x["id"] for x in read("status_effects")}
    for cl in classes():
        for faction in read("species"):
            if not compatible_class(faction,cl):continue
            base=foundation(42,"custom",{"archetype":cl,"faction_id":faction,"rank":1})
            state=finalize(base,local_bio(base))
            assert state["loadout"] and state["passives"]
            assert all(ability_compatible(state,abilities()[x],True) for x in state["loadout"]+state["passives"])
    for a in abilities().values():
        assert a["animation"] and a["icon_prompt"] and a["description"] and a["effects"]
        for e in a["effects"]:
            if e["op"] in ("damage","passive_type"):assert e["type"] in DAMAGE
            if e["op"]=="status":assert e["status"] in status_ids
            if e.get("status_bonus"):assert e["status_bonus"]["status"] in status_ids

def test_species_constraints_naming_and_graded_resistances():
    defs=read("species");seen=set();pools=set();forms=set()
    for i in range(160):
        b=foundation(i)
        assert b["faction_id"] in defs and compatible_class(b["faction_id"],b["archetype"])
        profile=defs[b["faction_id"]];sub=next(x for x in profile["subtypes"] if x["id"]==b["subtype"])
        assert b["species"]==profile["species"] and b["form"] in {x["value"] for x in sub["forms"]}
        assert set(b["resistances"])==set(DAMAGE)
        assert all(-.5<=x<=.65 for x in b["resistances"].values())
        assert b["actual_age"]>=b["age"]>=18
        if b["species"]=="human":assert b["actual_age"]==b["age"]
        if b["faction_id"] not in ("demons",):assert b["horns"]=="none"
        if b["faction_id"] not in ("angels",):assert b["wings"]=="none"
        if b["faction_id"]=="werewolves":forms.add(b["form"])
        pools.add(b["name_pool"])
        n=choose_name(b,seen);assert name_text(n)!=name_text(n).lower()
    assert len(seen)==160 and len(pools)>=4 and len(forms)==3
    with pytest.raises(ValueError):foundation(1,"custom",{"faction_id":"hunters","archetype":"bloodmancer"})
    with pytest.raises(ValueError):foundation(1,"custom",{"faction_id":"werewolves","subtype":"courtborn"})
    with pytest.raises(ValueError):foundation(1,"custom",{"faction_id":"hunters","horns":"long horns"})
    with pytest.raises(ValueError):foundation(1,"custom",{"faction_id":"werewolves","subtype":"duskkin","form":"fully transformed wolf-like humanoid"})
    a=[foundation(i,"custom",{"faction_id":"werewolves"})["resistances"]["silver"] for i in range(80)]
    b=[foundation(i,"custom",{"faction_id":"hunters"})["resistances"]["silver"] for i in range(80)]
    assert sum(a)/80+0.18 < sum(b)/80
    assert foundation(4,"custom",{"faction_id":"undead"})["status_resistances"]["bleeding"]==.55

def test_lifesteal_reflect_and_conditional_damage_apply_to_snapshot():
    a=recruit(24,"bloodmancer","vampires")
    a["state"]["loadout"]=["mh_feast_on_echoes"];a["state"]["passives"]=[]
    b=recruit(25,"guardian","hunters");b["state"]["passives"]=[]
    s=start(a,[b]);u,t=s["units"]
    e=s["abilities"]["mh_feast_on_echoes"]["effects"][0]
    normal=estimate(s,u,t,e,1)
    t["effects"]=[{"id":"bleeding","turns":2,"stacks":1,"source":"A0"},{"id":"mirror_ward","turns":2,"stacks":1,"source":"B0"}]
    marked=estimate(s,u,t,e,1)
    # Mirror Ward reduces damage, but conditional bleeding bonus still applies.
    assert marked>normal
    u["hp"]=u["max_hp"]//2;u["stats"]["accuracy"]=1;t["stats"]["evasion"]=0
    s["seed"]=1;s["random_index"]=0
    action(s,"mh_feast_on_echoes","B0")
    log=s["log"]
    hit=next(x for x in log if x["kind"]=="damage" and x["actor"]=="A0")
    healed=next(x for x in log if x["kind"]=="heal" and x["actor"]=="A0")
    reflected=next(x for x in log if x["kind"]=="damage" and x["actor"]=="B0" and x["counter"])
    assert hit["amount"]>0 and healed["amount"]>0 and reflected["amount"]>0
    assert healed["amount"]<=round(hit["amount"]*.45)+1
    assert reflected["amount"]<=round(hit["amount"]*.25)+1

def test_stun_forms_share_guard_and_revives_are_once_per_unit():
    a=recruit(10,"channeler","angels")
    a["state"]["loadout"]=["mh_angelic_intervention","mh_remembered_dawn"];a["state"]["passives"]=[]
    ally=recruit(11,"guardian","hunters")
    b=recruit(12,"occultist","demons")
    s=start(a,[b],[ally]);u=find_state(s,"A0");t=find_state(s,"B0");dead=find_state(s,"A1")
    t["effects"]=[{"id":"possessed","turns":1,"stacks":1,"source":"A0"}]
    assert flag_effects(s,t,"stun","stunned")
    apply_status(s,u,t,{"status":"stunned","duration":1,"chance":1})
    assert not any(e["id"]=="stunned" for e in t["effects"])
    dead["hp"]=0
    revive=s["abilities"]["mh_angelic_intervention"]
    assert dead in valid_targets(s,u,revive)
    action(s,revive["id"],dead["id"])
    assert dead["hp"]>0 and dead["revive_count"]==1
    dead["hp"]=0
    assert dead not in valid_targets(s,u,s["abilities"]["mh_remembered_dawn"])
    assert dead["hp"]==0

def test_veilwalk_and_mixed_faction_synergy():
    a=recruit(10,"warden","angels");a["state"]["loadout"]=["mh_veil_s_closed_gate"]
    b=recruit(12,"occultist","demons")
    s=start(a,[b]);u,t=s["units"]
    assert s["abilities"]["basic"]["effects"][0]["type"]=="physical"
    action(s,"mh_veil_s_closed_gate","A0")
    # Ends after the next caster turn, does not vanish at end of cast.
    assert flag_effects(s,u,"invulnerability")
    before=u["hp"];assert damage_raw(s,t,u,50,"unholy")==0 and u["hp"]==before
    info=resolve([{"id":"a","archetype":"warden","faction_id":"angels"},{"id":"b","archetype":"occultist","faction_id":"demons"}])
    assert "mh_contrary_heaven" in {x["id"] for x in info["active"]}
    assert info["modifiers"]["a"]["status_accuracy"]==.03
    vampire={"id":"v","archetype":"reaper","faction_id":"vampires"}
    assert "mh_blood_chorus" not in {x["id"] for x in resolve([vampire])["active"]}
    assert "mh_blood_chorus" in {x["id"] for x in resolve([vampire,{"id":"v2","archetype":"reaper","faction_id":"vampires"}])["active"]}

def test_every_ability_executes_without_unsafe_or_unbounded_effect():
    # Build one representative fully qualified character per class, then
    # directly try each ability with an appropriate legal target. Every active
    # and passive definition is interpreted by the same live battle engine.
    cr={cl:recruit(100+i,cl,next(f for f in read("species") if compatible_class(f,cl))) for i,cl in enumerate(classes())}
    enemy=recruit(400)
    friend=recruit(500,"guardian","hunters")
    for a in abilities().values():
        cl=(a.get("classes") or ["executioner"])[0]
        actor=copy.deepcopy(cr[cl])
        if not ability_compatible(actor["state"],a):actor=recruit(700+int(a["rank"]),cl,a["factions"][0])
        actor["state"]["abilities"][a["id"]]=5
        passive=a["category"]=="passive"
        actor["state"]["loadout"]=[] if passive else [a["id"]]
        actor["state"]["passives"]=[a["id"]] if passive else []
        s=start(actor,[enemy],[friend]);u=find_state(s,"A0")
        if passive:
            assert len(u["passive_effects"])==len(a["effects"]);simulate(s,steps=4)
        else:
            legal=valid_targets(s,u,s["abilities"][a["id"]]);assert legal
            assert a["id"] in {x["id"] for x in available(s,u)}
            action(s,a["id"],legal[0]["id"])
        assert all(0<=x["hp"]<=x["max_hp"] and 0<=x["ap"]<=5 for x in s["units"])

def test_horror_profile_character_api_constraints():
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.auth import attempts
    from uuid import uuid4
    attempts.clear()
    with TestClient(app) as c:
        profile=c.post("/api/auth/register",json={"username":"horror-"+uuid4().hex[:12],"password":"generated-test-pw","game_mode":"sandbox","module_id":"modern-horror"}).json()
        assert profile["module_id"]=="modern-horror"
        c.headers["X-UD-Profile"]=profile["id"]
        catalog=c.get("/api/content").json()
        assert catalog["species"]["undead"]["species"]=="undead"
        assert catalog["default_scene"] in {x["id"] for x in catalog["scenes"]}
        assert len(catalog["equipment_slots"])>=3
        r=c.post("/api/characters",json={"seed":6006,"overrides":{"faction_id":"werewolves","subtype":"moonbound","form":"hybrid lupine form","archetype":"nightstalker","rank":4}})
        assert r.is_success,r.text[:300]
        row=r.json()
        assert row["species"]=="werewolf" and row["state"]["fangs"]!="none"
        assert c.get("/api/characters",params={"species":"werewolf","faction":"werewolves"}).json()["total"]==1
        assert c.get("/api/characters",params={"species":"human"}).json()["total"]==0
        assert c.post("/api/characters",json={"overrides":{"faction_id":"werewolves","archetype":"exorcist"}}).status_code==422
        assert c.patch("/api/characters/"+row["id"],json={"archetype":"exorcist"}).status_code==422
        assert c.patch("/api/characters/"+row["id"],json={"appearance":{"wings":"radiant wings"}}).status_code==422
        assert c.post("/api/characters/"+row["id"]+"/learn",json={"ability":"mh_angelic_intervention"}).status_code==422
    attempts.clear()

def test_reward_roll_table_and_xp_curve_are_authoritative():
    from types import SimpleNamespace
    from collections import Counter
    from ud.progression import catalog,grant,starter_tokens
    from ud.rpg import add_xp,promote,xp_needed
    assert starter_tokens()["standard"]==10
    tiers=catalog()
    for tier in (tiers[0],tiers[-1]):
        a=SimpleNamespace(recruit_tokens=starter_tokens())
        actual=Counter()
        for roll in range(10000):actual.update(grant(a,tier,roll=roll))
        assert dict(actual)=={k:n for k,n in tier["chances"].items() if n}
    assert tiers[-1]["chances"]["legendary"]>tiers[0]["chances"]["legendary"]>0
    assert tiers[-1]["chances"]["mythic"]>tiers[0]["chances"]["mythic"]>0
    b=foundation(42,"custom",{"rank":1});b=finalize(b,local_bio(b))
    add_xp(b,xp_needed(1)-1);assert b["level"]==1
    add_xp(b,1);assert b["level"]==2
    add_xp(b,10**9);assert b["level"]==ranks()[1]["max_level"]
    promote(b);assert b["rank"]==2 and b["original_rank"]==1
    assert b["level"]<ranks()[2]["max_level"]

def test_late_fight_pressure_is_snapshotted_and_legacy_neutral():
    from ud.combat import pressure,public_state
    a=recruit(24);b=recruit(25)
    s=start(a,[b]);assert pressure(s)==(1.,1.)
    s["round"]=35;d,r=pressure(s)
    assert d>1 and 0<r<1 and public_state(s)["pressure"]["damage_multiplier"]>1
    with module_scope("underworld-dynasty"):
        assert pressure(s)==(d,r) # active battle retains original module rules
        x=foundation(21);state=finalize(x,local_bio(x));row={"name":"test","state":state}
        legacy=make_battle([row],[row],1);legacy["round"]=35
        assert pressure(legacy)==(1.,1.) and "pressure" not in public_state(legacy)
