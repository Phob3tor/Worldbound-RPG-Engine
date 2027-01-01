"""Backup restore preserves shared module files, private DB/media and reserved economy."""
import io,json,sqlite3,zipfile
from pathlib import Path
from PIL import Image
from ud import backup

def test_backup_and_restore_with_modules(tmp_path,monkeypatch):
    data=tmp_path/'data';data.mkdir();media=data/'media';media.mkdir()
    modules=tmp_path/'modules';root=modules/'modern-horror'/'assets'/'generated';root.mkdir(parents=True)
    Image.new('RGB',(16,16),'gray').save(root/'wb-test.jpg')
    (root/'index.json').write_text('{}');(media/'private.jpg').write_bytes(b'private fixture')
    monkeypatch.setattr(backup,'DATA',data);monkeypatch.setattr(backup,'MEDIA',media);monkeypatch.setattr(backup,'MODULES',modules)
    monkeypatch.setattr(backup,'CONTENT',tmp_path/'legacy');monkeypatch.setattr(backup,'WORKFLOWS',tmp_path/'workflows')
    path=data/'underworld.sqlite3'
    with sqlite3.connect(path) as db:
        db.executescript('''CREATE TABLE accounts(id TEXT,module_id TEXT);CREATE TABLE logins(token TEXT);CREATE TABLE jobs(status TEXT,step TEXT);CREATE TABLE entries(owner TEXT,kind TEXT,data TEXT);INSERT INTO accounts VALUES ('ud','underworld-dynasty'),('mh','modern-horror');INSERT INTO logins VALUES ('session');INSERT INTO jobs VALUES ('queued','waiting');''')
        db.execute('INSERT INTO entries VALUES (?,?,?)',('mh','farm_marks',json.dumps({'balance':2,'last_day':'2026-12-30'})))
        db.execute('INSERT INTO entries VALUES (?,?,?)',('mh','campaign_farm',json.dumps({'status':'running','marks_reserved':3,'marks_refunded':1})))
        db.execute('INSERT INTO entries VALUES (?,?,?)',('mh','asset_preview_plan',json.dumps({'status':'dispatching','remaining':['future-item'],'config':{'style_id':'anime'}})))
        db.execute('INSERT INTO entries VALUES (?,?,?)',('ud','asset_preview_plan',json.dumps({'status':'review','remaining':[]})))
        db.execute('INSERT INTO entries VALUES (?,?,?)',('mh','asset_preview_item',json.dumps({'status':'waiting'})))
        db.execute('INSERT INTO entries VALUES (?,?,?)',('ud','asset_preview_item',json.dumps({'status':'complete','decision':'accepted'})))
        db.commit()
    file=tmp_path/'snapshot.zip' ;backup.create(file);backup.verify(file)
    with zipfile.ZipFile(file) as z:
        assert 'modules/modern-horror/assets/generated/wb-test.jpg' in z.namelist()
        assert 'media/private.jpg' in z.namelist()
    # Original DB is never mutated to produce a backup.
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT count(*) FROM logins').fetchone()[0]==1
        assert json.loads(db.execute("SELECT data FROM entries WHERE kind='farm_marks'").fetchone()[0])['balance']==2
        assert json.loads(db.execute("SELECT data FROM entries WHERE kind='asset_preview_plan' AND owner='mh'").fetchone()[0])['status']=='dispatching'
    (media/'private.jpg').unlink()
    backup.restore(file,True)
    with sqlite3.connect(path) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert db.execute('SELECT module_id FROM accounts ORDER BY id').fetchall()==[('modern-horror',),('underworld-dynasty',)]
        assert db.execute('SELECT count(*) FROM logins').fetchone()[0]==0
        assert db.execute('SELECT status FROM jobs').fetchone()[0]=='cancelled'
        assert json.loads(db.execute("SELECT data FROM entries WHERE kind='farm_marks'").fetchone()[0])['balance']==5
        f=json.loads(db.execute("SELECT data FROM entries WHERE kind='campaign_farm'").fetchone()[0]);assert f['marks_reserved']==0 and f['marks_refunded']==4
        plan=json.loads(db.execute("SELECT data FROM entries WHERE kind='asset_preview_plan' AND owner='mh'").fetchone()[0]);assert plan['status']=='cancelled' and plan['remaining']==[]
        assert json.loads(db.execute("SELECT data FROM entries WHERE kind='asset_preview_plan' AND owner='ud'").fetchone()[0])['status']=='review'
        assert json.loads(db.execute("SELECT data FROM entries WHERE kind='asset_preview_item' AND owner='mh'").fetchone()[0])['status']=='cancelled'
        assert json.loads(db.execute("SELECT data FROM entries WHERE kind='asset_preview_item' AND owner='ud'").fetchone()[0])['decision']=='accepted'
    assert (media/'private.jpg').read_bytes()==b'private fixture'
    assert (data/'restored-config/modules/modern-horror/assets/generated/wb-test.jpg').read_bytes()==(root/'wb-test.jpg').read_bytes()
    assert list(data.glob('before-restore-*.zip'))
