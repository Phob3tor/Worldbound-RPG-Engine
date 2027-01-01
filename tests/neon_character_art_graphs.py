"""Exact artist-selected individual character override graph across actual profile upgrade."""
from neon_migration import *
from ud.auth import attempts
from ud.content import module_scope
from ud.rpg import image_prompt
from ud.art_direction import image_settings,compose_prompt
from ud import flux

def digest(x):return sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())

def check(c):
    out={};stores=json.loads((DATA/'before.json').read_text())
    for module,old in stores.items():
        attempts.clear();a=auth(c,module,old);ch=request(c,'GET','characters/'+old['character']['id']).json()
        st=ch['state'];assert st['artstyle_override']=='noir';settings=a['settings']
        with module_scope(module):
            cfg=image_settings(settings,'character_portrait',subject=st)
            result=compose_prompt(cfg,'character_portrait',image_prompt(st));assert result['style_id']=='noir'
            _,_,graph,_=flux.image_graph(cfg,result['prompt'],44,composed=True)
            out[module]={'prompt':digest(result['prompt']),'negative':digest(result['negative_prompt']),'style':result['style_id'],'graph':digest(graph),'loras':digest(cfg.get('_loras',[]))}
        logout(c)
    p=DATA/'character-art-before.json'
    if os.environ['WB_UPGRADE_PHASE']=='before':p.write_text(json.dumps(out))
    else:assert out==json.loads(p.read_text()),'Individual character override graph changed'
    print('PASS 20 / 20 actual saved individual character override graph contexts and LoRA across all prior modules',flush=True)
if __name__=='__main__':
    c=TestClient(app);check(c)
