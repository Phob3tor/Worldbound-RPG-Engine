"""Optional superhero identity and cosmetic portrait variants; no real inference."""
import asyncio,copy,io
from PIL import Image
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
import pytest
from ud.db import Base,Account,Character,Media,Job
from ud import identity_rules as ident,costumes,media,jobs,private_art
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio,restrict_generated_alias,image_prompt_data,_fiction_facts,stats
from ud.generation_settings import default_generation_settings
from ud.names import choose_alias,name_key


def test_identity_aliases_are_optional_independent_and_deterministic():
    with module_scope('underworld-dynasty'):
        base=foundation(42,'custom');assert not ident.enabled();assert 'identity_profile' not in base and 'base_costume' not in base
    with module_scope('ascendant'):
        assert ident.enabled();used=set();first=[]
        for seed in range(100):
            b=foundation(seed,'custom');alias=ident.choose_alias(b,used);assert alias;first.append(alias)
            b['assigned_alias']=alias;s=finalize(b,local_bio(b));v=ident.view(s)
            assert v['alias']==alias and v['origin_id'] and v['alignment_id'] and v['organization_id']
            assert v['alignment_id'] in {'hero','antihero','neutral','villain'}
            assert restrict_generated_alias(s,{**s['identity'],'alias':'Invented by model'})['alias']==alias
            assert len(v['costume']['palette'])>=2 and v['costume']['emblem']
            assert 'thematic_identity' in _fiction_facts(s);ident.validate_state(s)
        assert len(set(map(name_key,first)))==100
        b=foundation(7,'custom');assert choose_alias(b)==choose_alias(foundation(7,'custom'))
        assert not ident.allowed_alias('Spider-Man')
        before=finalize(b,local_bio(b));descriptor=ident.costume_definition(before,'custom','a removable satin coat with a triangular silver emblem')
        after=ident.with_costume(before,descriptor);p=image_prompt_data(after)['content']
        text=p.casefold()
        assert 'triangular silver emblem' in text and 'costume' in text
        # The optimized prompt now explicitly says same identity and retains
        # original anatomy, species and age instead of the old literal phrase.
        assert 'same individual' in text or ('same identity' in text and 'original individual anatomy' in text and 'species, age and identity' in text)
        assert stats(after)==stats(before) and before['identity']==after['identity']


def test_generated_manual_costumes_owner_scoped_and_stats_unchanged(tmp_path,monkeypatch):
    eng=create_engine('sqlite:///'+str(tmp_path/'db'));Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(costumes,'Session',sessions);monkeypatch.setattr(jobs,'Session',sessions)
    (tmp_path/'media').mkdir();monkeypatch.setattr(media,'MEDIA',tmp_path/'media')
    buf=io.BytesIO();Image.new('RGB',(64,64),'navy').save(buf,'PNG');raw=buf.getvalue()
    async def wait(*args,**kwargs):return {}
    async def download(*args,**kwargs):return raw
    async def release(*args,**kwargs):pass
    monkeypatch.setattr(costumes,'image_client',lambda s:object());monkeypatch.setattr(costumes,'wait_image',wait);monkeypatch.setattr(costumes,'download_image',download);monkeypatch.setattr(costumes,'release_after_image',release);monkeypatch.setattr(costumes,'extract_output',lambda *a:None)
    with module_scope('ascendant'),sessions() as db:
        a=Account(username='costumer',display='A',password='x',module_id='ascendant',settings=default_generation_settings());other=Account(username='other',display='B',password='x',module_id='ascendant',settings=default_generation_settings());db.add_all([a,other]);db.flush()
        base=foundation(22,'custom');ident.allocate_alias(db,a.id,base);state=finalize(base,local_bio(base));old=media.store_image(db,a.id,raw);manual=media.store_image(db,a.id,raw);foreign=media.store_image(db,other.id,raw)
        row=Character(owner=a.id,name=state['identity']['first_name']+' '+state['identity']['last_name'],rank=state['rank'],archetype=state['archetype'],level=state['level'],state=state,portrait=old);db.add(row);db.commit();cid,aid,bid=row.id,a.id,other.id;baseline=stats(state)
        request=costumes.Generate(preset='tactical',name='Field Variant',prompt='silver layered shoulder panels',seed_mode='new',seed=17)
        reply=costumes.generate(cid,request,db,a);assert reply['active']==old
        j=db.scalar(select(Job).where(Job.owner==a.id,Job.payload['costume_art'].as_boolean().is_(True)));jid=j.id;assert 'silver layered shoulder panels' in str(j.payload['graph'])
        assert j.payload['costume']['name']=='Field Variant' and j.payload['base']['seed']==17
        with pytest.raises(HTTPException) as exc:costumes.list_costumes(cid,db,other)
        assert exc.value.status_code==404
    with module_scope('ascendant'):asyncio.run(jobs.execute_job(jid))
    with module_scope('ascendant'),sessions() as db:
        a=db.get(Account,aid);other=db.get(Account,bid);row=db.get(Character,cid);j=db.get(Job,jid)
        assert j.status=='complete',j.error;generated=j.result['portrait'];assert row.portrait==old and generated!=old
        data=costumes.list_costumes(cid,db,a);assert {v['id'] for v in data['variants']}=={old,generated}
        costumes.edit_variant(cid,generated,costumes.EditCostume(name='Storm field suit',favorite=True),db,a)
        data=costumes.select_variant(cid,generated,db,a);assert row.portrait==generated and data['identity']['costume']['name']=='Storm field suit';assert data['identity']['costume']['favorite'] is True
        assert row.state['identity']==state['identity'] and stats(row.state)==baseline
        assert 'silver layered shoulder panels' in image_prompt_data(row.state)['content']
        with pytest.raises(HTTPException) as exc:costumes.upload(cid,costumes.Upload(media_id=foreign),db,a)
        assert exc.value.status_code==404
        data=costumes.upload(cid,costumes.Upload(media_id=manual,name='Civilian snapshot',preset='civilian'),db,a);assert data['active']==generated
        costumes.select_variant(cid,manual,db,a);assert row.portrait==manual and stats(row.state)==baseline
        with pytest.raises(HTTPException) as exc:costumes.delete_variant(cid,manual,db,a)
        assert exc.value.status_code==409
        data=costumes.select_variant(cid,old,db,a);assert row.portrait==old and len(data['variants'])==3
        costumes.delete_variant(cid,manual,db,a);assert len(costumes.list_costumes(cid,db,a)['variants'])==2
        assert db.get(Media,manual) is not None # do not delete references elsewhere
        assert stats(row.state)==baseline;ident.validate_state(row.state)
        # Ordinary regeneration keeps the active costume metadata too.
        new=media.store_image(db,a.id,raw);private_art._apply(row,'private_character',{'id':new,'metadata':{},'created':1});db.commit()
        assert ident.active_costume(row.state)['preset']=='original';assert stats(row.state)==baseline


def test_costume_portable_alias_collision_roundtrip():
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud.auth import attempts
    from ud.portable import unpack
    attempts.clear();png=io.BytesIO();Image.new('RGB',(64,64),'silver').save(png,'PNG');raw=png.getvalue()
    def ok(r):assert r.is_success,r.text;return r.json()
    with TestClient(app) as c:
        account=ok(c.post('/api/auth/register',json={'username':'ascendant-costume-roundtrip','password':'costume-test-password','module_id':'ascendant','game_mode':'sandbox'}));c.headers['X-UD-Profile']=account['id']
        mid=ok(c.post('/api/media',files={'file':('portrait.png',raw,'image/png')}))['id'];one=ok(c.post('/api/characters',json={'seed':771,'portrait':mid}));two=ok(c.post('/api/characters',json={'seed':771}));assert one['alias']!=two['alias']
        second=ok(c.post('/api/media',files={'file':('costume.png',raw,'image/png')}))['id'];gallery=ok(c.post(f'/api/characters/{one["id"]}/costumes/upload',json={'media_id':second,'name':'Night suit','preset':'tactical','prompt':'matte dark cloth'}));assert gallery['active']==mid
        gallery=ok(c.post(f'/api/characters/{one["id"]}/costumes/{second}/select'));assert gallery['active']==second
        ok(c.patch(f'/api/characters/{one["id"]}/costumes/{second}',json={'favorite':True}))
        before=ok(c.get(f'/api/characters/{one["id"]}'));export=c.post('/api/portable/export',json={'kind':'characters','ids':[one['id']]});assert export.is_success,export.text
        m,files=unpack(export.content);assert len([k for k in files if k.startswith('media/')])==2
        imported=ok(c.post('/api/portable/import',files={'file':('character.zip',export.content,'application/zip')}));ids=imported.get('new_ids') or imported.get('ids') or imported.get('characters');assert ids,imported
        if isinstance(ids,int):rows=ok(c.get('/api/characters?limit=150'))['characters'];new=next(x for x in rows if x['id'] not in {one['id'],two['id']})
        else:new=ok(c.get('/api/characters/'+ids[0]))
        assert new['alias'] not in {one['alias'],two['alias']};after=ok(c.get('/api/characters/'+new['id']));assert before['stats']==after['stats']
        g=ok(c.get('/api/characters/'+new['id']+'/costumes'));assert len(g['variants'])==2 and g['active'] not in {mid,second}
        active=next(v for v in g['variants'] if v['id']==g['active']);assert active['costume']['name']=='Night suit' and active['costume']['favorite']
        assert c.get('/api/media/'+g['active']).status_code==200
