"""Non-mock smoke test on Patrick's actual ComfyUI. Requires explicit URL."""
import argparse,asyncio,json
from pathlib import Path
from PIL import Image
import io
from ud.comfy import ComfyClient,profile_graph,validate_graph,extract_output
from ud.rpg import foundation,image_prompt,biography_prompt,biography_system_prompt,parse_bio
from ud.names import choose_name
async def run(a):
 c=ComfyClient(a.url,timeout=a.timeout);connection=await c.connection()
 if connection.get("stats",{}).get("system",{}).get("mock"):raise SystemExit("REFUSED: this is a mock server, not a live test")
 print("Available nodes:",len(connection["nodes"]));b=foundation(a.seed);b["assigned_name"]=choose_name(b)
 params=json.loads(a.params);params.update(prompt=image_prompt(b),user_prompt=biography_prompt(b,a.language),system_prompt=biography_system_prompt(),seed=a.seed,width=256,height=256,steps=4,guidance=1)
 for profile in (a.portrait,a.bio):
  if not profile:continue
  p,g,h=profile_graph(profile,params=params);errors=validate_graph(g,await c.objects())
  if errors:raise SystemExit("\n".join(errors))
  print("Graph valid",profile,h,flush=True)
  if a.validate_only:continue
  id=await c.submit(g);print("Prompt",id,flush=True)
  out=extract_output(await c.wait(id,print),p)
  if p["kind"]=="portrait":
   raw=await c.image(out);im=Image.open(io.BytesIO(raw));im.load();print("Portrait",im.size,im.format)
   if a.output:im.convert("RGB").save(Path(a.output)/"live-portrait.webp","WEBP")
  else:
   bio=parse_bio(out,b["assigned_name"]);print(json.dumps(bio,ensure_ascii=False,indent=2))
   if a.output:(Path(a.output)/"live-bio.json").write_text(json.dumps(bio,ensure_ascii=False,indent=2))
 print("LIVE VALIDATION" if a.validate_only else "LIVE INTEGRATION PASSED")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--url",required=True);p.add_argument("--portrait",default="flux_fp8");p.add_argument("--bio",default="local_gguf");p.add_argument("--params",default="{}");p.add_argument("--seed",type=int,default=128);p.add_argument("--language",default="de");p.add_argument("--timeout",type=int,default=600);p.add_argument("--validate-only",action="store_true");p.add_argument("--output");a=p.parse_args()
 if a.output:Path(a.output).mkdir(parents=True,exist_ok=True)
 asyncio.run(run(a))
