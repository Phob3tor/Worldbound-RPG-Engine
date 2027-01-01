"""Profile import/export preserves new personal settings and native media."""
import io,json
from PIL import Image
from fastapi.testclient import TestClient
from ud.main import app
from ud.auth import attempts
from ud.db import Account,Session
from ud.media import store_image
from ud.portable import unpack
def test_generation_preferences_and_native_media_roundtrip():
    attempts.clear()
    with TestClient(app) as a,TestClient(app) as b:
        def register(c,name):
            r=c.post('/api/auth/register',json={'username':name,'password':'generation-test-long','module_id':'underworld-dynasty'})
            assert r.is_success,r.text
            p=r.json();c.headers['X-UD-Profile']=p['id'];return p['id']
        owner=register(a,'gen-portable-source')
        register(b,'gen-portable-target')
        with Session() as db:
            acc=db.get(Account,owner)
            buf=io.BytesIO();Image.new('RGBA',(64,64),(10,20,30,120)).save(buf,format='PNG')
            mid=store_image(db,owner,buf.getvalue(),format='png')
            acc.settings={**acc.settings,'avatar':mid,'private_api_token':'SENSITIVE-DO-NOT-EXPORT',
                'art_direction':{'global_style':'anime','positive_prompt':'soft lamp'},
                'flux_config':{'parameters':{'width':128,'height':128,'output_format':'png'},
                 'loras':[{'id':'ink','model':'ink.safetensors','display_name':'Ink','model_strength':.7}]},
                'llm':{'parameters':{'temperature':.4,'top_p':.8},'active_preset':'balanced'}}
            db.commit()
        raw=a.post('/api/portable/export',json={'kind':'profile'})
        assert raw.is_success,raw.text
        manifest,files=unpack(raw.content);data=json.loads(files['data.json'])
        prefs=data['profile']['settings']
        assert 'private_api_token' not in prefs and b'SENSITIVE-DO-NOT-EXPORT' not in files['data.json']
        assert prefs['flux_config']['parameters']['output_format']=='png'
        assert data['media'][0]['format']=='png'
        r=b.post('/api/portable/import',files={'file':('profile.zip',raw.content,'application/zip')})
        assert r.is_success,r.text
        s=b.get('/api/auth/me').json()['settings']
        assert s['flux_config']['parameters']['width']==128 and s['llm']['active_preset']=='balanced'
        assert s['art_direction']['positive_prompt']=='soft lamp'
        assert s['avatar']!=mid
        image=b.get('/api/media/'+s['avatar'])
        assert image.status_code==200 and image.headers['content-type']=='image/png'
        assert a.get('/api/media/'+s['avatar']).status_code==404


def test_portable_feature_gates_continue_across_engine_versions():
    from ud.portable import _engine_at_least
    for version in ('1.3.0', '1.8.0', '1.9.0', '1.10.0', '1.11.0', '1.12.0', '1.13.0', '1.14.0', '2.0.0'):
        assert _engine_at_least({'engine_version': version}, 1, 3)
    assert not _engine_at_least({'engine_version': '1.2.9'}, 1, 3)
    assert not _engine_at_least({}, 1, 3)
    assert not _engine_at_least({'engine_version': 'invalid'}, 1, 3)
