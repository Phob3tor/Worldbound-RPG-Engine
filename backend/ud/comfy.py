"""Comfy API adapter: editable workflow files, graph validation and execution.
All model names and node mappings are driven by on-disk profiles."""
import asyncio, copy, hashlib, json, time, uuid
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import httpx
import websockets
from .config import WORKFLOWS
from .content import read,module_path
from .generation_settings import image_prompt_text
class WorkflowError(ValueError): pass
def load_profiles():
    p=json.loads((WORKFLOWS/"workflow_profiles.json").read_text())
    if not isinstance(p,dict):raise WorkflowError("Workflow profiles must be an object")
    # Optional module workflows augment/replace globally installed profiles.
    extras=read("generation",{}).get("workflow_profiles",{})
    if not isinstance(extras,dict):raise WorkflowError("Module workflow profiles must be an object")
    for name,spec in extras.items():
        if not isinstance(spec,dict):raise WorkflowError("Invalid module workflow profile")
        # No executable module plugins. API graphs must remain in this module.
        p[name]={**spec,"module_file":True}
    return p
def profile_graph(name, overrides=None, params=None, *, composed=False):
    profiles=load_profiles()
    if name not in profiles:raise WorkflowError(f"Unknown profile: {name}")
    p=copy.deepcopy(profiles[name])
    if overrides:
        if not isinstance(overrides,dict):raise WorkflowError("Invalid mapping overrides")
        p["map"].update(overrides.get("map",{}));p["output"].update(overrides.get("output",{}))
        if "file" in overrides:
            p["file"]=overrides["file"]
            p["module_file"]=False # account overrides refer to the global workflows mount
    root=module_path() if p.get("module_file") else WORKFLOWS
    path=(root/p["file"]).resolve()
    if not path.is_relative_to(root) or path.suffix!=".json" or not path.is_file() or path.stat().st_size>2*1024*1024:raise WorkflowError("Invalid workflow path")
    if params and not composed and p.get("kind")=="portrait" and isinstance(params.get("prompt"),str):
        params={**params,"prompt":image_prompt_text(params["prompt"])}
    raw=path.read_bytes();g=json.loads(raw)
    if not isinstance(g,dict) or not g or len(g)>500 or any(not isinstance(n,dict) or not isinstance(n.get("class_type"),str) or not isinstance(n.get("inputs"),dict) for n in g.values()):raise WorkflowError("Expected ComfyUI API graph; export API JSON, not editor JSON")
    for field,location in p["map"].items():
        if not isinstance(location,list) or len(location)!=2:raise WorkflowError(f"Invalid mapping {field}")
        node,input_=map(str,location)
        if node not in g or input_ not in g[node]["inputs"]:raise WorkflowError(f"Mapping {field}: missing {node}.{input_}")
        if params and field in params and params[field] is not None and params[field]!="":g[node]["inputs"][input_]=params[field]
    out=p["output"]
    if str(out["node"]) not in g:raise WorkflowError("Output node does not exist")
    return p,g,hashlib.sha256(raw).hexdigest()
def validate_graph(graph,objects):
    errors=[]
    for nid,node in graph.items():
        name=node["class_type"];spec=objects.get(name)
        if not spec:errors.append(f"{nid}: missing node {name}");continue
        inputs=spec.get("input",{});required=inputs.get("required",{});optional=inputs.get("optional",{})
        for k in required:
            if k not in node["inputs"]:errors.append(f"{nid}: required input {k}")
        for k,v in node["inputs"].items():
            if k not in required and k not in optional:
                errors.append(f"{nid}: unknown input {k}");continue
            rule=(required.get(k) or optional.get(k) or [None])
            descriptor=rule[0];cfg=rule[1] if len(rule)>1 and isinstance(rule[1],dict) else {}
            if isinstance(v,list) and len(v)==2 and isinstance(v[0],str):
                if v[0] not in graph or not isinstance(v[1],int) or v[1]<0:
                    errors.append(f"{nid}.{k}: invalid link");continue
                origin=objects.get(graph[v[0]]["class_type"],{}).get("output",[])
                if v[1]>=len(origin):errors.append(f"{nid}.{k}: invalid output slot")
                elif isinstance(descriptor,str) and descriptor not in ("*","ANY") and origin[v[1]] not in (descriptor,"*","ANY"):errors.append(f"{nid}.{k}: type {origin[v[1]]} != {descriptor}")
            elif isinstance(descriptor,list) and v not in descriptor:errors.append(f"{nid}.{k}: unavailable value/model {v}")
            elif descriptor in ("INT","FLOAT"):
                if not isinstance(v,(int,float)) or (descriptor=="INT" and not isinstance(v,int)):errors.append(f"{nid}.{k}: expected {descriptor}")
                elif v<cfg.get("min",float("-inf")) or v>cfg.get("max",float("inf")):errors.append(f"{nid}.{k}: outside permitted range")
    # Cycle detection
    visited=set();active=set()
    def visit(k):
        if k in active:raise WorkflowError(f"Graph cycle at {k}")
        if k in visited:return
        active.add(k)
        for v in graph[k]["inputs"].values():
            if isinstance(v,list) and len(v)==2 and isinstance(v[0],str) and v[0] in graph:visit(v[0])
        active.remove(k);visited.add(k)
    try:
        for k in graph:visit(k)
    except WorkflowError as e:errors.append(str(e))
    return errors
def validate_url(url):
    p=urlsplit(url)
    if p.scheme not in ("http","https") or not p.hostname or p.username or p.password or p.query or p.fragment:raise WorkflowError("Use an http(s) ComfyUI base URL, without credentials or query")
    return url.rstrip("/")
class ComfyClient:
    def __init__(self,url,timeout=600):
        self.url=validate_url(url);self.timeout=timeout;self.client_id=uuid.uuid4().hex
    async def get(self,path,params=None):
        async with httpx.AsyncClient(base_url=self.url,timeout=15,trust_env=False) as c:
            r=await c.get(path,params=params);r.raise_for_status();return r.json()
    async def objects(self):return await self.get("/object_info")
    async def connection(self):
        stats=await self.get("/system_stats");o=await self.objects()
        models={}
        for name,spec in o.items():
            for field,rule in spec.get("input",{}).get("required",{}).items():
                if isinstance(rule,list) and rule and isinstance(rule[0],list) and ("name" in field or "model" in field):models[f"{name}.{field}"]=rule[0]
        return {"stats":stats,"nodes":sorted(o),"models":models}
    async def submit(self,graph):
        # Do not silently repeat ambiguous POSTs; the server might already have accepted.
        async with httpx.AsyncClient(base_url=self.url,timeout=25,trust_env=False) as c:
            r=await c.post("/prompt",json={"prompt":graph,"client_id":self.client_id})
            if r.status_code>=400:raise WorkflowError(f"ComfyUI rejected prompt: {r.text[:1500]}")
            data=r.json()
            if data.get("node_errors"):raise WorkflowError(str(data["node_errors"])[:1500])
            from .generation_timing import submitted
            submitted()
            return str(data["prompt_id"])
    async def wait(self,prompt_id,progress=None):
        deadline=time.monotonic()+self.timeout
        def emit(s):
            if progress:progress(s)
        async def watch():
            p=urlsplit(self.url);ws=urlunsplit(("wss" if p.scheme=="https" else "ws",p.netloc,p.path.rstrip("/")+"/ws","clientId="+self.client_id,""))
            try:
                async with websockets.connect(ws,open_timeout=5,proxy=None) as conn:
                    async for msg in conn:
                        if not isinstance(msg,str):continue
                        data=json.loads(msg);d=data.get("data",{})
                        if d.get("prompt_id") not in (None,prompt_id):continue
                        if data.get("type")=="progress":emit(f"sampling {d.get('value',0)}/{d.get('max',0)}")
                        elif data.get("type")=="executing":emit(f"node {d.get('node')}")
            except asyncio.CancelledError:raise
            except Exception:pass # history remains authoritative if WS disconnected
        task=asyncio.create_task(watch())
        try:
            from .generation_timing import heartbeat,observed_output
            while time.monotonic()<deadline:
                heartbeat()
                try:h=await self.get("/history/"+prompt_id)
                except (httpx.RequestError,httpx.HTTPStatusError):await asyncio.sleep(2);continue
                if prompt_id in h:
                    v=h[prompt_id];status=v.get("status",{})
                    if status.get("status_str")=="error" or any(x[0]=="execution_error" for x in status.get("messages",[]) if isinstance(x,list)):raise WorkflowError("ComfyUI node execution error: "+str(status)[:1500])
                    if v.get("outputs") is not None and (status.get("completed",True) or status.get("status_str")=="success"):
                        observed_output(prompt_id,v["outputs"])
                        return v["outputs"]
                await asyncio.sleep(.8)
            raise WorkflowError("Timed out waiting for ComfyUI; retry will resume known prompt ID")
        finally:task.cancel();await asyncio.gather(task,return_exceptions=True)
    async def image(self,desc):
        params={k:desc[k] for k in ("filename","subfolder","type") if k in desc}
        async with httpx.AsyncClient(base_url=self.url,timeout=30,trust_env=False) as c:
            async with c.stream("GET","/view",params=params) as r:
                r.raise_for_status();buf=bytearray()
                async for chunk in r.aiter_bytes():
                    buf.extend(chunk)
                    if len(buf)>24*1024*1024:raise WorkflowError("ComfyUI image exceeds 24 MiB")
                return bytes(buf)
def extract_output(outputs,p):
    spec=p["output"];out=outputs.get(str(spec["node"]),{}).get(spec["key"])
    if out is None:raise WorkflowError(f"Output {spec['node']}.{spec['key']} missing in /history")
    if isinstance(out,list):
        if not out:raise WorkflowError("Output empty")
        return out[0] if p["kind"]=="portrait" else "\n".join(map(str,out))
    return out
