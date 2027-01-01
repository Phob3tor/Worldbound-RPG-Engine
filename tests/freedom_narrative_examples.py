"""Capture actual before/after LLM prompts from same original 1.19 seeded state/workflow.
No external network, no inference, no player state. Synthetic representative subjects only.
"""
import argparse,copy,json,os,subprocess,sys,tempfile
from pathlib import Path
from ud.module_registry import discover,get_module
from ud.content import module_scope
from ud.rpg import foundation
from ud.names import choose_name
from ud.jobs import settings_params,graph_for
from ud.generation_settings import default_generation_settings

def capture():
    examples={}
    for module,rec in sorted(discover().items()):
        assert rec['valid'],(module,rec['errors']);data=rec['data']
        with module_scope(module,data):
            profiles=data.get('species',{});picks=[None] if not profiles else list(profiles)[:1]
            # Include specifically authored challenging forms; for natural worlds
            # choose several distinct body architectures.
            add=[id for id,p in profiles.items() if p.get('nonbiological') or p.get('biological') is False or any(t in id for t in ('mummy','statue','puppet','machine','digital','holographic','automata','spirit','specter','elemental','living','construct','drone','bird','reptile','insect','arachnid','avian','cell','cluster','colony','micro'))]
            for id in add[:4]:
                if id not in picks:picks.append(id)
            if module in ('wild-dominion','microcosmos'):
                for id in list(profiles)[-3:]:
                    if id not in picks:picks.append(id)
            rows=[]
            for i,fid in enumerate(picks):
                opts={'rank':1};seed=12000+i
                if fid:opts['faction_id']=fid
                st=foundation(seed,'custom',opts);st['assigned_name']=choose_name(st)
                settings=default_generation_settings();settings['bio_language']='de'
                params=settings_params(settings,st,'bio');name,p,g,h=graph_for(settings,st,'bio')
                rows.append({'seed':seed,'faction':fid,'state':st,'profile':name,'graph_hash':h,'model':params.get('llm_model'),'system':params['system_prompt'],'user':params['user_prompt']})
            examples[module]=rows
    return examples

def compare(baseline,out):
    root=Path(baseline).resolve();env={**os.environ,'PYTHONPATH':str(root/'backend'),'WB_MODULES':str(root/'modules'),'UD_DATA':tempfile.mkdtemp(prefix='freedom-old-text-')}
    raw=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--capture'],cwd=root,env=env,capture_output=True,text=True,check=True).stdout
    prior=json.loads(raw);result={};total_before=total_after=0;count=0
    for module,rows in sorted(prior.items()):
        rec=get_module(module);assert rec['valid'],(module,rec['errors'])
        with module_scope(module,rec['data']):
            samples=[]
            for row in rows:
                st=copy.deepcopy(row['state']);settings=default_generation_settings();settings['bio_language']='de'
                params=settings_params(settings,st,'bio');name,p,g,h=graph_for(settings,st,'bio')
                assert name==row['profile'] and params.get('llm_model')==row['model'],(module,name,row['profile'])
                before_count=len(row['system'])+len(row['user']);after_count=len(params['system_prompt'])+len(params['user_prompt'])
                total_before+=before_count;total_after+=after_count;count+=1
                samples.append({'seed':row['seed'],'form':row['faction'],'name':st['assigned_name'],'profile':name,'graph_hash_before':row['graph_hash'],'graph_hash_after':h,'model':row['model'],'prompt_chars_before':before_count,'prompt_chars_after':after_count,'before':{'system':row['system'],'user':row['user']},'after':{'system':params['system_prompt'],'user':params['user_prompt']}})
            result[module]=samples
    report={'note':'Synthetic 1.19 original states and identical seed and configured workflow/model compared to 1.20 text prompts. String lengths are not model tokenizer counts. No LLM/FLUX inference or visual judgment.', 'modules':len(result),'subjects':count,'prompt_chars_before':total_before,'prompt_chars_after':total_after,'examples':result}
    Path(out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in report.items() if k!='examples'})

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--capture',action='store_true');p.add_argument('--baseline');p.add_argument('--out',default='docs/freedom-narrative-examples.json');a=p.parse_args()
 if a.capture:print(json.dumps(capture(),ensure_ascii=False))
 else:compare(a.baseline,a.out)
