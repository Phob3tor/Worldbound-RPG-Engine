"""Frozen old-character combat semantics plus before/after prompt and graph contract.

New age/prompt generation intentionally changes; reused 1.20 states and all
non-text graph runtime inputs, LoRAs, mapped models and style decisions must not.
"""
import copy,hashlib,json,os
from pathlib import Path
from ud.module_registry import discover
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio,image_prompt,biography_prompt,stats
from ud.combat import make_battle,simulate
from ud.art_direction import compose_prompt,image_settings
from ud import flux
from ud.generation_settings import default_generation_settings
WORLDS=("underworld-dynasty","modern-horror","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier","the-dreaming","midnight-society","celestial-bureaucracy","the-grand-debate","embers_of_resistance","great_expedition","last_broadcast","carnival_of_shadows","neon_divide")
DATA=Path(os.environ['UD_DATA']);PHASE=os.environ['WB_UPGRADE_PHASE']
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def graph_signature(profile,graph):
    g=copy.deepcopy(graph)
    locations=[]
    for key,pair in profile.get('map',{}).items():
        if 'prompt' in key or key.startswith('positive_'):
            if isinstance(pair,(tuple,list)) and len(pair)==2:locations.append(pair)
    for node,field in locations:
        if node in g and field in g[node]['inputs'] and isinstance(g[node]['inputs'][field],str):g[node]['inputs'][field]='<prompt-text>'
    # Mask any literal text-encoder prompt not explicitly mapped, never models,
    # seeds, sampling, dimensions, node topology or LoRA strengths.
    for row in g.values():
        if row.get('class_type') in ('CLIPTextEncode','CLIPTextEncodeFlux'):
            for k,v in row.get('inputs',{}).items():
                if k in ('text','clip_l','t5xxl') and isinstance(v,str):row['inputs'][k]='<prompt-text>'
    return digest(g)
def bundle(values,cat,text,subject=None):
    cfg=image_settings(values,cat,subject=subject);p=compose_prompt(cfg,cat,text)
    name,profile,graph,_=flux.image_graph(cfg,p['prompt'],44,composed=True)
    return {'prompt':p['prompt'],'negative':p['negative_prompt'],'style':p['style_id'],'profile':name,'graph':graph_signature(profile,graph),'loras':digest(cfg.get('_loras',[]))}
def compare_bundle(old,new,desc):
    for k in ('style','profile','graph','loras'):assert new[k]==old[k],(desc,k,old[k],new[k])
    assert new['prompt']==old['prompt'] and new['negative']==old['negative'],desc

def snapshot(previous=None):
    found=discover();assert set(WORLDS)<=set(found) and all(found[m]['valid'] for m in WORLDS)
    out={};stores=json.loads((DATA/'before.json').read_text());global_input=json.loads((DATA/'global-settings.json').read_text())
    for i,world in enumerate(WORLDS):
        with module_scope(world):
            cc=[];fresh=[]
            for j in range(6):
                b=foundation(74210+i*41+j,'custom',{'rank':j+1});st=finalize(b,local_bio(b));st['level']=(1,5,10,20,30,40)[j]
                fresh.append({'seed':b['seed'],'age':st.get('age'),'actual_age':st.get('actual_age'),'apparent_age':st.get('apparent_age'),'rank':st['rank'],'class':st['archetype'],'species':st.get('faction_id'),'form':st.get('form'),'portrait_prompt':image_prompt(st),'biography_prompt':biography_prompt(st)})
                # Preserve all old state fields and simulate from the exact pre-upgrade
                # character states rather than regenerating their changed age weights.
                if previous is not None:st=copy.deepcopy(previous[world]['states'][j])
                cc.append(st)
            teams=[[{'id':f'{side}{j}','name':f'Fixture {side}{j}','state':st} for j,st in enumerate(cc[k:k+3])] for side,k in (('A',0),('B',3))]
            fights=[]
            for j in range(3):
                size=j+1;s=make_battle(teams[0][:size],teams[1][:size],9100+i*3+j,control='auto',max_rounds=12);simulate(s);assert s['status']=='complete',world
                fights.append({'winner':s['winner'],'round':s['round'],'random_index':s['random_index'],'units':[{k:u.get(k) for k in ('id','side','hp','shield','ap','max_hp','resources','effects','cooldowns')} for u in s['units']]})
            s=default_generation_settings();s['art_direction']={'global_style':'anime','module_styles':{world:'noir'},'category_styles':{'item':'oil-painting','boss_portrait':'fixture-preset'},'module_category_styles':{world:{'item':'pixel-art'}},'styles':[{'id':'fixture-preset','name':'Fixture personal ink study','prompt':'Original muted ink shading, precise authored silhouette, no lettering.','workflow_profile':'flux_gguf','favorite':True}]}
            s['flux_config']=flux.validate_config({'loras':[{'id':'style','model':'fixture-style.safetensors','model_strength':.65,'clip_strength':.4,'artstyles':['noir','pixel-art','fixture-preset']}]})
            legacy={cat:bundle(s,cat,text) for cat,text in (('character_portrait',image_prompt(cc[0])),('item','An original fictional item, centered on medium gray.'),('boss_portrait',image_prompt(cc[1])))}
            from ud import global_art
            shared=global_art._profile(world,global_input).settings
            global_graph=bundle(shared,'reusable_opponent',image_prompt(cc[0]))
            stored=bundle(stores[world]['prefs'],'character_portrait',image_prompt(cc[0]))
            out[world]={'states':cc,'stats':[stats(st) for st in cc],'battles':fights,'fresh_examples':fresh,'legacy_art':legacy,'global_shared_art':global_graph,'stored_profile_art':stored}
            if previous:
                old=previous[world];assert out[world]['stats']==old['stats'],world+' old character stats changed';assert fights==old['battles'],world+' old battle result changed'
                for cat,x in legacy.items():compare_bundle(old['legacy_art'][cat],x,world+'/'+cat)
                compare_bundle(old['global_shared_art'],global_graph,world+'/global');compare_bundle(old['stored_profile_art'],stored,world+'/profile')
            print('PASS frozen character/battle/graph fixture',world,flush=True)
    return out
if __name__=='__main__':
    from ud.art_direction import BUILTINS
    path=DATA/'compatibility-before.json';bp=DATA/'builtin-styles-before.json'
    old=json.loads(path.read_text()) if PHASE=='after' else None;values=snapshot(old)
    if PHASE=='before':path.write_text(json.dumps(values,ensure_ascii=False,indent=2));bp.write_text(json.dumps(BUILTINS,ensure_ascii=False,indent=2))
    else:
        previous=json.loads(bp.read_text());assert all(style in BUILTINS and all(BUILTINS[style].get(k)==v for k,v in data.items()) for style,data in previous.items()),'Old built-in artstyle properties changed'
        changed=sum(x['portrait_prompt']!=y['portrait_prompt'] or x['biography_prompt']!=y['biography_prompt'] for w in WORLDS for x,y in zip(old[w]['fresh_examples'],values[w]['fresh_examples']))
        assert changed == 0, f'Unexpected prompt/age changes in {changed} same-seed examples'
        assert all(old[w]['fresh_examples']==values[w]['fresh_examples'] for w in WORLDS)
        report={w:{'before':old[w]['fresh_examples'],'after':values[w]['fresh_examples']} for w in WORLDS};(DATA/'before-after-prompts.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
        print(f'PASS 126 frozen prior character stats, 63 actual complete combats, 105 non-text graph/LoRA/style contexts, {len(previous)} old builtins; intentional prompt changes {changed}/126 same-seed examples',flush=True)
