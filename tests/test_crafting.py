"""Server-authoritative crafting and augmentation integration."""
import copy
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Entry,Base,uid
from ud.content import module_scope
from ud import crafting,augmentation
from ud.gear_rules import roll_gear,validate_gear,effective_bonuses,salvage_yield
from ud.gear import _change_materials,materials_balance
from ud.module_registry import discover
from ud.crafting_validation import validate_crafting

@pytest.fixture
def workshop(tmp_path):
    with module_scope('underworld-dynasty'):
        engine=create_engine(f'sqlite:///{tmp_path}/workshop.sqlite')
        Base.metadata.create_all(engine)
        with sessionmaker(engine,expire_on_commit=False)() as db:
            a=Account(username='craft',password='x',display='Craft',game_mode='progression',training=1000,points=1000)
            db.add(a);db.flush();_change_materials(db,a,{k:100 for k in materials_balance(db,a.id)});db.commit()
            yield db,a
        engine.dispose()

def queue(db,a,id,batch=1):
    p=crafting.preview(crafting.CraftRequest(recipe=id,batch=batch),db,a)
    assert p['can_craft'],p
    return crafting.start(crafting.CraftStart(recipe=id,batch=batch,preview_token=p['preview_token']),db,a)

def test_timed_queue_cancel_collect_and_favorites(workshop,monkeypatch):
    db,a=workshop;monkeypatch.setattr(crafting,'now',lambda:100.)
    before=crafting.balance(db,a);id='craft_calibration_chip'
    job=queue(db,a,id,2);assert job['due_at']==110
    with pytest.raises(HTTPException):crafting.collect(job['id'],db,a)
    assert crafting.cancel(job['id'],db,a)['status']=='cancelled';crafting.cancel(job['id'],db,a)
    assert crafting.balance(db,a)==before
    job=queue(db,a,id,2);monkeypatch.setattr(crafting,'now',lambda:111.)
    result=crafting.collect(job['id'],db,a);assert result['status']=='complete';assert result==crafting.collect(job['id'],db,a)
    assert materials_balance(db,a.id)['calibration_chip']==before['materials']['calibration_chip']+2
    crafting.favorite(crafting.Favorite(recipe=id,favorite=True),db,a)
    assert id in crafting.catalog(db,a)['favorites']
    assert crafting.validate_job(db.get(Entry,job['id']).data)

def test_augment_preview_confirmation_and_stale(workshop):
    db,a=workshop
    item=roll_gear(12,force_slot='armor',force_rarity=6,allow_set=False)
    item.update(id=uid(),source={'mode':'campaign'})
    row=Entry(id=item['id'],owner=a.id,kind='gear',name=item['name'],data=item);db.add(row);db.commit()
    before=copy.deepcopy(row.data);wallet=crafting.balance(db,a)
    req=augmentation.SocketChange(index=0,component='calibration_chip',revision=0)
    p=augmentation.socket(row.id,req,db,a);assert p['can_apply'];assert row.data==before;assert crafting.balance(db,a)==wallet
    augmentation.socket(row.id,req.model_copy(update={'confirm':True}),db,a)
    assert row.data['sockets']['0']=='calibration_chip';assert effective_bonuses(row.data)!=effective_bonuses(before)
    assert validate_gear(row.data,row.id)
    with pytest.raises(HTTPException):augmentation.socket(row.id,req,db,a)
    p=augmentation.enchant(row.id,augmentation.EnchantChange(enchantment='precision_tuning',revision=1),db,a)
    assert p['can_apply'];augmentation.enchant(row.id,augmentation.EnchantChange(enchantment='precision_tuning',revision=1,confirm=True),db,a)
    assert row.data['enchantments']['precision_tuning']==1;assert validate_gear(row.data,row.id)
    augmentation.socket(row.id,augmentation.SocketChange(index=0,component=None,revision=2,confirm=True),db,a)
    assert not row.data['sockets']

def test_all_module_recipes_and_sets_validate():
    packs=discover(force=True)
    for id,p in packs.items():
        assert p['valid'],(id,p.get('errors'))
        validate_crafting(p['data'])
    p=copy.deepcopy(packs['arcane-realms']['data']);assert len(p['gear_rules']['sets'])>=20
    r=next(x for x in p['crafting']['recipes'].values() if x['result']['kind']=='material')
    r['cost']['materials'][r['result']['material_id']]=1
    with pytest.raises(ValueError):validate_crafting(p)

def test_arcane_augmented_equipped_profile_roundtrip(tmp_path):
    import asyncio,io
    from fastapi import UploadFile
    from ud import portable
    from ud.db import Character
    from ud.rpg import foundation,finalize,local_bio,stats
    from ud.gear import GearEquip,equip
    with module_scope('arcane-realms'):
        engine=create_engine(f'sqlite:///{tmp_path}/arc.sqlite');Base.metadata.create_all(engine)
        with sessionmaker(engine,expire_on_commit=False)() as db:
            a=Account(username='ar1',password='x',display='Arc',module_id='arcane-realms',game_mode='sandbox',training=200)
            b=Account(username='ar2',password='x',display='Arc2',module_id='arcane-realms',game_mode='sandbox');db.add_all([a,b]);db.flush()
            f=foundation(42,'custom',{'rank':6,'faction_id':'humans','archetype':'warrior'});s=finalize(f,local_bio(f));s['level']=100
            c=Character(owner=a.id,name='Arcane Artisan',rank=6,level=100,archetype='warrior',state=s);db.add(c)
            item=roll_gear(47,force_base='body_armor:leather_jerkin',force_rarity=6,allow_set=False)
            item.update(id=uid(),source={'mode':'campaign'});row=Entry(id=item['id'],owner=a.id,kind='gear',name=item['name'],data=item);db.add(row);db.commit()
            equip(GearEquip(character=c.id,item=row.id,slot='body_armor'),db,a)
            before=stats(c.state)
            augmentation.socket(row.id,augmentation.SocketChange(index=0,component='ruby_shard',revision=0,confirm=True),db,a)
            augmentation.enchant(row.id,augmentation.EnchantChange(enchantment='blessing_vitality',revision=1,confirm=True),db,a)
            power=stats(c.state);assert power!=before
            with pytest.raises(HTTPException):augmentation.socket(row.id,augmentation.SocketChange(index=0,component=None,revision=2,confirm=True),db,b)
            with pytest.raises(HTTPException):augmentation.socket(row.id,augmentation.SocketChange(index=0,component=None,revision=0,confirm=True),db,a)
            payload=portable.export(portable.Export(kind='profile'),db,a)
            out=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(payload.body),filename='profile.zip'),db,b))
            c2=db.get(Character,out['new_ids'][0]);row2=db.get(Entry,c2.state['equipment']['body_armor']['id'])
            assert row2.id!=row.id;assert row2.data['equipped_to']==c2.id
            for key in ('sockets','enchantments','enchant_paid','augment_revision'):
                assert row2.data[key]==row.data[key]
            assert stats(c2.state)==power
        engine.dispose()

def test_crafted_salvage_caps_and_sandbox_no_refund(workshop):
    db,a=workshop
    from ud.db import Character
    from ud.rpg import foundation,finalize,local_bio
    f=foundation(42);s=finalize(f,local_bio(f));db.add(Character(owner=a.id,name='Artisan',rank=s['rank'],level=s['level'],archetype=s['archetype'],state=s));db.commit()
    j=queue(db,a,'craft_armor_0',2);result=crafting.collect(j['id'],db,a)
    for id in result['result']['gear']:
        row=db.get(Entry,id);assert row.data['craft_source']=={'recipe':'craft_armor_0','sandbox':False}
        assert validate_gear(row.data,id)
        g={**row.data,'upgrade_level':8};value=salvage_yield(g)
        assert value['training']<=4 and value['materials']['components']<=3
        assert all(n==0 for k,n in value['materials'].items() if k!='components')
        g['craft_source']['sandbox']=True
        value=salvage_yield(g);assert value['training']==0 and not any(value['materials'].values())
