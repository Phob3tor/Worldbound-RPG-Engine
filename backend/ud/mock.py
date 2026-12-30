"""Independent mock ComfyUI service. No AI inference; deterministic illustrations."""
import asyncio,io,json,random,uuid
from fastapi import FastAPI,WebSocket,HTTPException
from fastapi.responses import Response
from PIL import Image,ImageDraw
from .comfy import load_profiles,profile_graph
app=FastAPI(title="Underworld mock ComfyUI")
history={};images={};listeners={};running=set()
def schema():
    types={}
    out={"UNETLoader":["MODEL"],"DualCLIPLoader":["CLIP"],"LoraLoader":["MODEL","CLIP"],"FluxGuidance":["CONDITIONING"],"CheckpointLoaderSimple":["MODEL","CLIP","VAE"],"UnetLoaderGGUF":["MODEL"],"DualCLIPLoaderGGUF":["CLIP"],"VAELoader":["VAE"],"LoraLoaderModelOnly":["MODEL"],"CLIPTextEncode":["CONDITIONING"],"ConditioningZeroOut":["CONDITIONING"],"EmptySD3LatentImage":["LATENT"],"KSampler":["LATENT"],"VAEDecode":["IMAGE"],"SaveImage":[],"UDLocalGGUF":["STRING"],"UDTextOutput":[],"UDLocalLLMAdvanced":["STRING","STRING"],"UDTextDiagnosticOutput":[]}
    for key in load_profiles():
        try:p,g,_=profile_graph(key)
        except Exception:continue
        for n in g.values():
            cl=n["class_type"];required={}
            for f,v in n["inputs"].items():
                if isinstance(v,list) and len(v)==2:typ=out[g[v[0]]["class_type"]][v[1]]
                elif isinstance(v,bool):typ="BOOLEAN"
                elif isinstance(v,int):typ="INT"
                elif isinstance(v,float):typ="FLOAT"
                else:typ="STRING"
                required[f]=[typ,{}]
            types[cl]={"input":{"required":required},"output":out[cl],"name":cl,"display_name":cl}
    types.setdefault("LoraLoader",{"input":{"required":{"model":["MODEL",{}],"clip":["CLIP",{}],"lora_name":["STRING",{}],"strength_model":["FLOAT",{}],"strength_clip":["FLOAT",{}]}},"output":["MODEL","CLIP"]})
    types.setdefault("FluxGuidance",{"input":{"required":{"conditioning":["CONDITIONING",{}],"guidance":["FLOAT",{}]}},"output":["CONDITIONING"]})
    return types
@app.get("/system_stats")
def stats():return {"system":{"mock":True,"comfyui_version":"MOCK - no inference"},"devices":[]}
@app.get("/object_info")
def info():return schema()
@app.get("/queue")
def queue():return {"queue_running":list(running),"queue_pending":[]}
@app.get("/history/{pid}")
def get_history(pid:str):return {pid:history[pid]} if pid in history else {}
@app.get("/view")
def view(filename:str,subfolder:str="",type:str="output"):
    if filename not in images:raise HTTPException(404)
    return Response(images[filename],media_type="image/png")
@app.websocket("/ws")
async def ws(sock:WebSocket,clientId:str=""):
    await sock.accept();listeners.setdefault(clientId,[]).append(sock)
    try:
        while True:await sock.receive_text()
    except Exception:pass
    finally:
        if sock in listeners.get(clientId,[]):listeners[clientId].remove(sock)
async def publish(cid,msg):
    for sock in list(listeners.get(cid,[])):
        try:await sock.send_json(msg)
        except Exception:pass
def portrait(seed,width=256,height=256):
    r=random.Random(seed);width=max(64,min(width,1024));height=max(64,min(height,1024))
    im=Image.new("RGB",(256,256),(20,19,27));d=ImageDraw.Draw(im)
    palette=[(203,143,97),(105,165,164),(148,91,125),(130,145,192),(190,171,107)]
    color=r.choice(palette);skin=r.choice([(212,161,127),(161,105,73),(111,75,59),(232,190,154),(184,133,103)])
    for y in range(256):d.line((0,y,256,y),fill=tuple(int(c*(.28+y/420)) for c in color))
    for i in range(12):
        x=r.randrange(256);h=r.randrange(12,110);d.rectangle((x,256-h,x+r.randrange(8,28),256),fill=(26,24,33))
    d.ellipse((35,13,220,207),outline=color,width=3)
    coat=r.choice([(43,46,54),(63,36,49),(39,50,45),(34,31,42)])
    d.polygon([(32,256),(50,198),(100,168),(157,168),(208,198),(232,256)],fill=coat)
    d.rectangle((109,140,146,184),fill=skin)
    d.ellipse((78,46,178,164),fill=skin)
    hair=r.choice([(32,27,30),(78,45,34),(175,104,61),(171,164,151)])
    d.pieslice((71,25,185,126),180,360,fill=hair)
    d.polygon([(77,72),(90,32),(160,29),(181,75),(150,66),(109,85)],fill=hair)
    for x in (108,148):d.ellipse((x-6,99,x+6,107),fill=(19,20,23));d.line((x-9,94,x+8,92),fill=hair,width=3)
    d.line((124,108,119,128,131,129),fill=(115,71,57),width=2);d.arc((112,133,145,147),0,180,fill=(98,51,53),width=2)
    d.polygon([(94,185),(127,207),(103,239),(65,202)],fill=(23,24,30));d.polygon([(162,185),(127,207),(150,239),(191,202)],fill=(23,24,30))
    d.rectangle((0,235,256,256),fill=(17,17,23));d.text((8,240),"MOCK / NO AI INFERENCE",fill=(219,190,127))
    return im.resize((width,height),Image.Resampling.LANCZOS)
def bio(seed,user):
    r=random.Random(seed);f=r.choice(["Alex","Sam","Noa","Mika","Robin","Drew","Jordan","Avery"]);l=r.choice(["Voss","Bennett","Moreau","Reyes","Mori","Okafor","Khan","Silva","Kovacs","Vale"])
    try:base=json.loads(user[user.index("{"):user.rindex("}")+1]);cl=base.get("archetype","specialist");origin=base.get("origin","Harbor District");f=base.get("first_name",f);l=base.get("last_name",l)
    except Exception:cl="specialist";origin="Harbor District"
    if "Arcane Realms" in user:
        facts=locals().get("base",{});name=f+" "+l;group=facts.get("group_name") or facts.get("faction_id") or ""
        subtype=facts.get("subtype_name") or facts.get("subtype") or "wanderer"
        is_de="language: de" in user.casefold()
        story=(f"[MOCK] {name} stammt aus {origin} ({group}, {subtype}). Im Aetherglass Accord verfolgt diese Figur ihre eigenen Ziele als {cl}, ohne ihre früheren Bindungen zu vergessen." if is_de else f"[MOCK] {name} came from {origin}, among the {group}, in the form of {subtype}. In Eldervale they follow their own ambition as a {cl}, carrying memories of the fractured realms and a promise to the Aetherglass Accord.")
        return {"first_name":f,"last_name":l,"alias":"","description":f"[MOCK] {name} · {origin} · {group} · {subtype} · {cl}",
                "personality":str(facts.get("personality","Quiet and determined")),"biography":story,
                "motivation":str(facts.get("motivation","Protect the fractured realms.")),"quote":"Every realm has a story yet to be told.","specialization_tags":["teamwork","focus"]}
    if locals().get("base",{}).get("naming_convention"):
        facts=base;name=f+" "+l;group=facts.get("group_name") or facts.get("faction_id") or ""
        is_de="language: de" in user.casefold()
        story=(f"[MOCK] {name} stammt aus {origin} ({group}). Als {cl} verfolgt diese Figur ihre eigenen Ziele und verbindet ihre Erfahrungen mit dem Alltag der Gemeinschaft." if is_de else f"[MOCK] {name} comes from {origin}, among the {group}. Their experience as a {cl} shaped an individual ambition and a determination to earn the respect of fellow competitors.")
        return {"first_name":f,"last_name":l,"alias":"","description":f"[MOCK] {name} · {origin} · {group} · {cl}",
                "personality":str(facts.get("personality","Quiet and determined")),"biography":story,
                "motivation":str(facts.get("motivation","Earn recognition through perseverance.")),"quote":"Perseverance brings honor.","specialization_tags":["teamwork","focus"]}
    if "Modern Horror" in user:
        facts=locals().get("base",{})
        species=str(facts.get("species","human"));faction=str(facts.get("faction_id","a hidden faction"))
        name=f+" "+l;is_de="Language: de" in user or "language: de" in user
        desc=f"[MOCK] {name}, {species} {cl}, belongs to {faction} in {origin}."
        story=f"[MOCK] {name} has learned to live behind the Veil in {origin}. Their life as a {species} {cl} of {faction} is a balancing act between a hidden past and an uncertain future."
        if is_de:
            desc=f"[MOCK] {name}, {species} {cl}, gehört zu {faction} in {origin}."
            story=f"[MOCK] {name} lebt hinter dem Schleier in {origin}. Als {species} {cl} von {faction} bewahrt diese Figur ein Geheimnis aus ihrer Vergangenheit."
        return {"first_name":f,"last_name":l,"alias":"","description":desc,"personality":str(facts.get("personality","Quiet and determined")),
                "biography":story,"motivation":str(facts.get("motivation","Protect the sanctuary.")),"quote":"Not every shadow is an enemy.","specialization_tags":["teamwork","focus"]}
    return {"first_name":f,"last_name":l,"alias":r.choice(["Echo","Slate","Velvet","Cinder","Quiet","Atlas"]),"description":f"A fictional adult {cl} from {origin}.","personality":r.choice(["Wry and loyal","Quiet and determined","Patient and curious"]),"biography":f"{f} grew up in {origin} and became known for a steady temperament. Now a {cl}, they value their chosen family and a second chance.","motivation":"Build a lasting home for the people they trust.","quote":"Every day is another chance.","specialization_tags":["teamwork","focus"]}
def mock_gear_art(seed,prompt,width=256,height=256):
    """Distinguishable deterministic mock asset; no generative inference."""
    r=random.Random(seed);width=max(64,min(width,1024));height=max(64,min(height,1024))
    im=Image.new("RGB",(256,256),(128,128,128));d=ImageDraw.Draw(im)
    color=r.choice([(209,171,108),(109,167,174),(169,101,142),(143,155,200),(173,178,124)])
    d.ellipse((47,195,209,221),fill=(16,14,22))
    if "Item type armor" in prompt:
        d.polygon([(90,53),(166,53),(205,89),(185,129),(164,116),(166,202),(90,202),(92,116),(71,129),(51,89)],fill=color,outline=(224,213,181),width=2)
        d.line((128,65,128,199),fill=(47,39,49),width=7)
        for x in (94,134):d.rounded_rectangle((x,124,x+28,157),radius=4,outline=(65,54,67),width=2)
    elif "Item type tool" in prompt:
        d.rounded_rectangle((49,79,207,181),radius=15,fill=color,outline=(230,218,190),width=3)
        d.rounded_rectangle((101,61,155,91),radius=8,outline=color,width=9)
        d.line((52,111,203,111),fill=(41,39,48),width=6)
        for x in (81,173):d.rectangle((x,102,x+10,126),fill=(236,225,199))
    else:
        d.ellipse((75,49,181,155),outline=color,width=10)
        d.polygon([(128,113),(171,150),(128,206),(85,150)],fill=color,outline=(234,220,182),width=3)
        d.ellipse((108,143,148,183),outline=(53,43,59),width=3)
    d.rectangle((0,235,256,256),fill=(17,17,23));d.text((8,240),"MOCK / NO AI INFERENCE",fill=(219,190,127))
    return im.resize((width,height),Image.Resampling.LANCZOS)
def mock_gear_description(user):
    try:
        item=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(item.get("name","Gear"));visual=str(item.get("visual","urban noir item"))
    except (ValueError,TypeError):
        name,visual="Gear","urban noir item"
    # Explicit test text, so a player cannot mistake it for AI inference.
    if "in German" in user:description=f"[MOCK] {name}: Ein fiktives Sammlerstück aus der Unterwelt. Dunkle Silhouetten und geheimnisvolle Geschichten prägen seinen Ruf."
    elif "in French" in user:description=f"[MOCK] {name} : un objet fictif de la pègre. Son apparence évoque les secrets et les ombres de la ville."
    elif "in Spanish" in user:description=f"[MOCK] {name}: un objeto ficticio de los bajos fondos. Su aspecto recuerda los secretos y sombras de la ciudad."
    elif "in Italian" in user:description=f"[MOCK] {name}: un oggetto immaginario della malavita. Il suo aspetto evoca i segreti e le ombre della città."
    else:description=f"[MOCK] {name} is a fictional inventory object from the city's shadowed streets. Its {visual} appearance carries traces of old stories and hidden loyalties."
    if "WORLDBOUND_GEAR_DESCRIPTION" in user:
        description=(f"[MOCK] {name}: Ein fiktives Relikt aus der Welt hinter dem Schleier. Sein geheimnisvoller Ursprung entfaltet sich im silbrigen Schimmer." if "in German" in user else f"[MOCK] {name} is a fictional relic from behind the Veil. Its {visual} appearance hints at the forgotten pacts of Vesperbridge.")
    if "historically inspired inventory" in user:
        description=(f"[MOCK] {name}: Ein fiktives Sammlerstück aus der antiken Arena. Seine Gestaltung erinnert an die Handwerkskultur einer erfahrenen Schule." if "in German" in user else f"[MOCK] {name} is a fictional collectible from an antique arena school. Its {visual} appearance reflects craftsmanship and a distinctive provenance.")
    if "Arcane Realms fantasy inventory" in user:
        description=(f"[MOCK] {name}: Ein fiktives Sammlerstück aus den Reichen Eldervales. Sein Aussehen erinnert an die Handwerkskultur des Aetherglass Accord." if "in German" in user else f"[MOCK] {name} is a fictional collectible from the realms of Eldervale. Its {visual} appearance hints at the craftsmanship of the Aetherglass Accord.")
    return {"first_name":"Item","last_name":"Dossier","alias":"","description":description,
            "personality":"Inanimate","biography":"Fictional inventory item","motivation":"None",
            "quote":"","specialization_tags":[]}
def mock_catalog_description(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(facts.get("label") or facts.get("name") or "Catalog item");desc=str(facts.get("description",""))[:300]
    except Exception:name="Catalog item";desc="A fictional catalog entry."
    text=(f"[MOCK] {name}: Ein fiktiver Katalogeintrag. {desc} Seine Herkunft spiegelt die tradierte Handwerkskunst dieser Spielwelt wider." if "in German" in user else f"[MOCK] {name} is an original fictional catalog entry. {desc} Its provenance recalls the traditions of this game world.")
    return {"first_name":"Item","last_name":"Dossier","alias":"","description":text,"personality":"Inanimate","biography":"Fictional catalog entry","motivation":"None","quote":"","specialization_tags":[]}

def mock_relationship_story(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1])
        names=facts.get("names",["Recruit A","Recruit B"])
        first,second=[str(x)[:100] for x in names][:2]
        text=f"{first} and {second} have stood together through {int(facts.get('together',0))} fictional encounters. Their shared history gives each new challenge the weight of an unfinished story."
    except Exception:text="Two fictional recruits are building a shared history, one encounter at a time."
    return {"first_name":"Shared","last_name":"History","alias":"","description":text,"personality":"Fictional relationship",
            "biography":"Fictional shared history","motivation":"Develop their story","quote":"","specialization_tags":[]}
def mock_location_art(seed,prompt,width=768,height=432):
    """No inference: deterministic wide location preview, marked MOCK."""
    r=random.Random(seed);width=max(64,min(width,1536));height=max(64,min(height,1536))
    im=Image.new("RGB",(768,432),(25,23,36));d=ImageDraw.Draw(im)
    palette=[(117,160,174),(188,103,141),(177,134,85),(118,124,186),(110,158,132)]
    hue=r.choice(palette)
    for y in range(432):
        f=.23+.17*y/432
        d.line((0,y,768,y),fill=tuple(int(c*f) for c in hue))
    horizon=r.randrange(220,291)
    # Layered architecture, lit windows and a simple vanishing perspective.
    for i in range(16):
        x=i*56-25;h=r.randrange(65,185);w=r.randrange(45,76);top=horizon-h
        d.rectangle((x,top,x+w,horizon),fill=(27,25,39),outline=(49,43,59))
        for wx in range(x+8,x+w-5,14):
            for wy in range(top+9,horizon-6,21):
                if r.random()<.42:d.rectangle((wx,wy,wx+5,wy+8),fill=tuple(int(c*.65) for c in hue))
    d.polygon([(0,432),(0,horizon+42),(288,horizon),(480,horizon),(768,horizon+42),(768,432)],fill=(36,31,43))
    for x in range(-400,1250,145):d.line((384,horizon,x,432),fill=(65,57,72),width=2)
    for i in range(6):
        yy=horizon+int((432-horizon)*(i/6)**2)
        d.line((0,yy,768,yy),fill=(54,48,62),width=1)
    # Strong distinct frame accents according to the supplied location.
    accent=tuple(min(255,int(c*1.1)) for c in hue)
    if "nightclub" in prompt.lower():
        d.rectangle((48,78,720,92),fill=accent);d.rectangle((75,113,693,120),fill=(95,60,101))
    elif "warehouse" in prompt.lower() or "factory" in prompt.lower():
        for x in range(45,730,108):d.line((x,25,x,316),fill=(61,57,64),width=11)
        d.line((0,62,768,62),fill=(74,68,70),width=9)
    else:
        d.rectangle((22,20,746,322),outline=(71,64,76),width=6)
        for x in (132,636):d.line((x,20,x,322),fill=(61,53,70),width=6)
    d.rectangle((0,404,768,432),fill=(17,17,23));d.text((12,412),"MOCK LOCATION / NO AI INFERENCE",fill=(219,190,127))
    return im.resize((width,height),Image.Resampling.LANCZOS)
def mock_asset_icon(seed,prompt,width=256,height=256):
    """Deterministic placeholder emblem, clearly marked; no AI inference."""
    import math
    r=random.Random(seed)
    color=r.choice([(193,148,72),(98,162,183),(162,93,191),(79,160,119),(182,84,108),(199,199,210)])
    im=Image.new("RGB",(256,256),(128,128,128));d=ImageDraw.Draw(im)
    d.ellipse((26,20,230,224),fill=(34,30,44),outline=color,width=7)
    d.ellipse((45,39,211,205),outline=(196,185,173),width=2)
    category=next((k for k in ("token","currency","material","class","ability","status","faction") if f"RPG {k} icon" in prompt),"")
    sides={"token":10,"currency":4,"material":6,"class":5,"ability":8,"status":3,"faction":7}.get(category,6)
    pts=[]
    for i in range(sides*2):
        angle=i*math.pi/sides-math.pi/2
        radius=(69 if i%2==0 else 37+r.randint(0,10))
        pts.append((128+radius*math.cos(angle),122+radius*math.sin(angle)))
    d.polygon(pts,fill=color,outline=(224,220,210),width=2)
    d.ellipse((105,99,151,145),fill=(42,40,52),outline=(230,220,200),width=3)
    d.rectangle((0,235,256,256),fill=(20,18,23));d.text((8,240),"MOCK / NO AI INFERENCE",fill=(219,190,127))
    return im.resize((max(64,min(width,1024)),max(64,min(height,1024))),Image.Resampling.LANCZOS)
async def execute(pid,cid,g):
    running.add(pid)
    try:
        await asyncio.sleep(.12)
        for i in range(1,5):
            await publish(cid,{"type":"progress","data":{"prompt_id":pid,"value":i,"max":4}});await asyncio.sleep(.08)
        if any("MOCK_FAIL" in str(n["inputs"]) for n in g.values()):raise ValueError("Requested mock failure")
        outputs={};seed=next((x["inputs"]["seed"] for x in g.values() if "seed" in x["inputs"]),0)
        for nid,n in g.items():
            if n["class_type"]=="SaveImage":
                wh=next((x["inputs"] for x in g.values() if "width" in x["inputs"]),{})
                prompt=next((x["inputs"].get("text","") for x in g.values() if any(marker in str(x["inputs"].get("text","")) for marker in ("UNDERWORLD GEAR ITEM.","UNDERWORLD LOCATION BACKGROUND.","UNDERWORLD ASSET ICON.","WORLDBOUND GEAR ITEM.","WORLDBOUND LOCATION BACKGROUND.","WORLDBOUND ASSET ICON."))),"")
                if "UNDERWORLD ASSET ICON." in prompt or "WORLDBOUND ASSET ICON." in prompt:im=mock_asset_icon(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif "UNDERWORLD LOCATION BACKGROUND." in prompt or "WORLDBOUND LOCATION BACKGROUND." in prompt:im=mock_location_art(seed,prompt,wh.get("width",768),wh.get("height",432))
                elif prompt:im=mock_gear_art(seed,prompt,wh.get("width",256),wh.get("height",256))
                else:im=portrait(seed,wh.get("width",256),wh.get("height",256))
                output=[]
                for i in range(max(1,min(8,int(wh.get("batch_size",1))))):
                    if i:im=portrait(seed+i,wh.get("width",256),wh.get("height",256))
                    b=io.BytesIO();im.save(b,format="PNG");fn=pid+("" if i==0 else f"-{i}")+".png";images[fn]=b.getvalue();output.append({"filename":fn,"subfolder":"","type":"output"})
                outputs[nid]={"images":output}
            elif n["class_type"] in ("UDTextOutput","UDTextDiagnosticOutput"):
                user=next((x["inputs"].get("user_prompt","") for x in g.values() if x["class_type"] in ("UDLocalGGUF","UDLocalLLMAdvanced")),"")
                outputs[nid]={"text":[json.dumps(mock_catalog_description(user) if "WORLDBOUND_ASSET_DESCRIPTION" in user else mock_relationship_story(user) if "UNDERWORLD_RELATIONSHIP_STORY" in user or "WORLDBOUND_RELATIONSHIP_STORY" in user else mock_gear_description(user) if "UNDERWORLD_GEAR_DESCRIPTION" in user or "WORLDBOUND_GEAR_DESCRIPTION" in user else bio(seed,user))]}
                if n["class_type"]=="UDTextDiagnosticOutput":outputs[nid]["metrics"]=[json.dumps({"backend":"mock","finish_reason":"stop"})]
        history[pid]={"outputs":outputs,"status":{"completed":True,"status_str":"success"}}
    except Exception as e:history[pid]={"outputs":{},"status":{"completed":True,"status_str":"error","messages":[["execution_error",str(e)]]}}
    finally:
        running.discard(pid)
        await publish(cid,{"type":"executing","data":{"prompt_id":pid,"node":None}})
        while len(history)>300:
            old=next(iter(history));history.pop(old);images.pop(old+".png",None)
@app.post("/prompt")
async def prompt(body:dict):
    g=body.get("prompt")
    if not isinstance(g,dict):raise HTTPException(400,"Missing prompt")
    pid=str(uuid.uuid4());asyncio.create_task(execute(pid,body.get("client_id",""),g))
    return {"prompt_id":pid,"number":len(running),"node_errors":{}}
