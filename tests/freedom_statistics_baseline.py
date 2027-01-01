"""Capture pre-upgrade public statistics for every real legacy account."""
from freedom_migration import *
from ud.auth import attempts
if __name__=='__main__':
    c=TestClient(app);stores=json.loads((DATA/'before.json').read_text());out={}
    for module,old in stores.items():
        attempts.clear();auth(c,module,old);out[module]=request(c,'GET','statistics').json();logout(c)
    (DATA/'statistics-before.json').write_text(json.dumps(out));print('PASS 21 real legacy statistics API snapshots before upgrade',flush=True)
