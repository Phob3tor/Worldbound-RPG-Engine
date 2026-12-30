"""Generate shipped workflow templates. Not used at runtime."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/"workflows"
def n(cls,**kw): return {"class_type":cls,"inputs":kw}
def write(path,payload):
    (root/path).write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n")
# Core FP8 checkpoint: loader exposes MODEL, CLIP, VAE.
profiles={}
for gg in (False,True):
 for lora in (False,True):
    name="flux_"+("gguf" if gg else "fp8")+("_lora" if lora else "")
    if gg:
        g={"1":n("UnetLoaderGGUF",unet_name="flux1-schnell-Q6_K.gguf"),"2":n("DualCLIPLoaderGGUF",clip_name1="clip_l.safetensors",clip_name2="t5xxl_fp8_e4m3fn.safetensors",type="flux"),"3":n("VAELoader",vae_name="ae.safetensors")}
        model=["1",0];clip=["2",0];vae=["3",0]
        map_={"model":["1","unet_name"],"clip_l":["2","clip_name1"],"t5":["2","clip_name2"],"vae":["3","vae_name"]}
    else:
        g={"1":n("CheckpointLoaderSimple",ckpt_name="flux1-schnell-fp8.safetensors")}
        model=["1",0];clip=["1",1];vae=["1",2]
        map_={"model":["1","ckpt_name"]}
    if lora:
        g["11"]=n("LoraLoaderModelOnly",model=model,lora_name="style.safetensors",strength_model=0.8)
        model=["11",0];map_.update(lora=["11","lora_name"],lora_strength=["11","strength_model"])
    g.update({"4":n("CLIPTextEncode",clip=clip,text="Editorial portrait of an adult fictional RPG character, contemporary streetwear, urban noir, face in focus"),"5":n("ConditioningZeroOut",conditioning=["4",0]),"6":n("EmptySD3LatentImage",width=256,height=256,batch_size=1),"7":n("KSampler",model=model,positive=["4",0],negative=["5",0],latent_image=["6",0],seed=12345,steps=4,cfg=1.0,sampler_name="euler",scheduler="simple",denoise=1.0),"8":n("VAEDecode",samples=["7",0],vae=vae),"9":n("SaveImage",images=["8",0],filename_prefix="Underworld/portrait")})
    map_.update(prompt=["4","text"],width=["6","width"],height=["6","height"],seed=["7","seed"],steps=["7","steps"],guidance=["7","cfg"])
    path=f"portrait/{name}.api.json";write(path,g)
    profiles[name]={"kind":"portrait","file":path,"map":map_,"output":{"node":"9","key":"images"}}
g={"1":n("UDLocalGGUF",model="qwen2.5-3b-instruct-q4_k_m.gguf",system_prompt="Return a single JSON object with the requested fields. Fictional adult RPG character, no real-world instructions.",user_prompt="Write an identity for a fictional adult strategist.",temperature=0.3,max_tokens=1024,context_size=4096,gpu_layers=-1,keep_gpu_loaded=False,seed=12345),"2":n("UDTextOutput",text=["1",0])}
write("biography/local_gguf.api.json",g)
profiles["local_gguf"]={"kind":"bio","file":"biography/local_gguf.api.json","map":{"llm_model":["1","model"],"system_prompt":["1","system_prompt"],"user_prompt":["1","user_prompt"],"temperature":["1","temperature"],"max_tokens":["1","max_tokens"],"llm_context_size":["1","context_size"],"llm_gpu_layers":["1","gpu_layers"],"llm_keep_gpu_loaded":["1","keep_gpu_loaded"],"seed":["1","seed"]},"output":{"node":"2","key":"text"}}
write("workflow_profiles.json",profiles)
# Legacy 0.4 visual editor format. Each node describes links and widgets explicitly.
outputs={"CheckpointLoaderSimple":["MODEL","CLIP","VAE"],"UnetLoaderGGUF":["MODEL"],"DualCLIPLoaderGGUF":["CLIP"],"VAELoader":["VAE"],"LoraLoaderModelOnly":["MODEL"],"CLIPTextEncode":["CONDITIONING"],"ConditioningZeroOut":["CONDITIONING"],"EmptySD3LatentImage":["LATENT"],"KSampler":["LATENT"],"VAEDecode":["IMAGE"],"SaveImage":[],"UDLocalGGUF":["STRING"],"UDTextOutput":[]}
def visual(g):
    ids=sorted(g,key=int);nodes={};links=[]
    for i,k in enumerate(ids):
        a=g[k];cl=a["class_type"];widgets=[];ins=[]
        for field,v in a["inputs"].items():
            if isinstance(v,list) and len(v)==2 and str(v[0]) in g:
                src=str(v[0]);typ=outputs[g[src]["class_type"]][v[1]]
                link=len(links)+1;links.append([link,int(src),v[1],int(k),len(ins),typ]);ins.append({"name":field,"type":typ,"link":link})
            else:
                widgets.append(v)
                if field=="seed": widgets.append("fixed")
        nodes[k]={"id":int(k),"type":cl,"pos":[(i%4)*350,(i//4)*340],"size":[320,280 if len(widgets)>4 else 180],"flags":{},"order":i,"mode":0,"inputs":ins,"outputs":[{"name":t,"type":t,"links":[],"slot_index":j} for j,t in enumerate(outputs[cl])],"properties":{"Node name for S&R":cl},"widgets_values":widgets}
    for l in links:nodes[str(l[1])]["outputs"][l[2]]["links"].append(l[0])
    return {"last_node_id":max(map(int,ids)),"last_link_id":len(links),"nodes":list(nodes.values()),"links":links,"groups":[],"config":{},"extra":{"ds":{"scale":0.8,"offset":[0,0]}},"version":0.4}
for p in profiles.values():
    path=p["file"];write(path.replace(".api.json",".ui.json"),visual(json.loads((root/path).read_text())))
