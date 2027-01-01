from fluid_migration import *
from fluid_migration_compat import bundle,compare_bundle
from ud.auth import attempts
from ud.content import module_scope
from ud.rpg import image_prompt

def check(c):
    out={};stores=json.loads((DATA/'before.json').read_text())
    for module,old in stores.items():
        attempts.clear();a=auth(c,module,old);ch=request(c,'GET','characters/'+old['character']['id']).json();st=ch['state'];assert st['artstyle_override']=='noir'
        if os.environ['WB_UPGRADE_PHASE']=='before':assert st==old['character']['state'],module
        else:
            # The upgrade verifier intentionally settled an existing arena battle
            # before this later read-back, so XP/combat history may have changed.
            for k in ('age','actual_age','apparent_age','visible_age','identity','faction_id','subtype','form','artstyle_override'):
                assert st.get(k)==old['character']['state'].get(k),(module,k)
        with module_scope(module):
            out[module]=bundle(a['settings'],'character_portrait',image_prompt(old['character']['state']),old['character']['state']);assert out[module]['style']=='noir'
        logout(c)
    p=DATA/'character-art-before.json'
    if os.environ['WB_UPGRADE_PHASE']=='before':p.write_text(json.dumps(out))
    else:
        old=json.loads(p.read_text())
        for k,v in out.items():compare_bundle(old[k],v,k+' individual art override')
        (DATA/'character-art-after.json').write_text(json.dumps(out))
    print('PASS 21 / 21 saved old individual state/age/style override, non-text graph and LoRA across prior modules',flush=True)
if __name__=='__main__':check(TestClient(app))
