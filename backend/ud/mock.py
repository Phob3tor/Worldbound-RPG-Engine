"""Independent mock ComfyUI service. No AI inference; deterministic illustrations."""
import asyncio,io,json,random,uuid,os,hashlib,re
from fastapi import FastAPI,WebSocket,HTTPException
from contextlib import asynccontextmanager
from fastapi.responses import Response
from PIL import Image,ImageDraw
from .comfy import load_profiles,profile_graph
@asynccontextmanager
async def lifespan(app):
    # Prime module/workflow validation before reporting healthy. The first
    # object_info call otherwise may time out on large cold module sets.
    schema()
    yield
app=FastAPI(title="Underworld mock ComfyUI",lifespan=lifespan)
history={};images={};listeners={};running=set()
_llm_fault_seen=set()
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
def _text_language(user):
    value=user.casefold()
    for code,name in (("de","german"),("fr","french"),("es","spanish"),("it","italian"),("pt","portuguese"),("pl","polish"),("nl","dutch")):
        if "language: "+code in value or "in "+name in value:return code
    return "en"

def _neutral_mock_bio(f,l,base,user):
    name=(f+" "+l).strip();role=base.get("class_name") or base.get("archetype") or base.get("variant") or "—";origin=base.get("origin") or "—";species=base.get("species") or base.get("variant") or "—"
    code=_text_language(user)
    prose={"en":(f"{name} belongs to the fictional setting of {origin}. The assigned role of {role} shapes the next chapter without changing the existing identity.","An individual outlook.","Follow a personal aspiration."),"de":(f"{name} ist mit {origin} und der Rolle {role} verbunden. Die eigenen Ziele und die bestehende Identität prägen den nächsten Abschnitt.","Eine individuelle Haltung.","Ein eigenes Ziel verfolgen."),"fr":(f"{name} appartient au cadre fictif de {origin}. Le rôle de {role} oriente la suite sans changer son identité.","Une attitude singulière.","Poursuivre une aspiration personnelle."),"es":(f"{name} pertenece al entorno ficticio de {origin}. El papel de {role} orienta su historia sin cambiar su identidad.","Una actitud singular.","Perseguir una aspiración personal."),"it":(f"{name} appartiene all'ambiente fittizio di {origin}. Il ruolo di {role} orienta la storia senza alterarne l'identità.","Un atteggiamento singolare.","Seguire una propria aspirazione.")}
    story,personality,motive=prose.get(code,prose["en"])
    return {"first_name":f,"last_name":l,"alias":str(base.get("assigned_alias") or ""),"description":f"[MOCK] {name} · {species} · {role} · {origin}","personality":personality,"biography":"[MOCK] "+story,"motivation":motive,"quote":"","specialization_tags":[]}

def bio(seed,user):
    r=random.Random(seed);base={};f=r.choice(["Alex","Sam","Noa","Mika","Robin","Drew","Jordan","Avery"]);l=r.choice(["Voss","Bennett","Moreau","Reyes","Mori","Okafor","Khan","Silva","Kovacs","Vale"])
    try:base=json.loads(user[user.index("{"):user.rindex("}")+1]);cl=base.get("archetype","specialist");origin=base.get("origin","Harbor District");f=base.get("first_name",f);l=base.get("last_name",l)
    except Exception:cl="specialist";origin="Harbor District"
    if locals().get("base",{}).get("subject_kind")=="fictional_microform":
        f=str(base.get("first_name","Echoform"));l=str(base.get("last_name",""))
        code=_text_language(user);phrases={"en":("A fictional specimen with distinctive optical shimmer in its imaginary microhabitat.","Fictional microform","Maintain balance in the imaginary habitat."),"de":("Ein schimmerndes fiktionales Exemplar mit charakteristischer Kontur in seiner imaginären Mikrowelt.","Fiktionale Mikroform","Das Gleichgewicht im fiktiven Lebensraum erhalten."),"fr":("Une forme imaginaire au contour distinct et au reflet singulier dans un milieu miniature.","Microforme fictive","Préserver l’équilibre du milieu imaginaire."),"es":("Una forma imaginaria de contorno distinto y brillo singular en un entorno diminuto.","Microforma ficticia","Mantener el equilibrio imaginario."),"it":("Una forma immaginaria dal contorno distinto e dal bagliore singolare in un ambiente minuscolo.","Microforma fittizia","Preservare l’equilibrio immaginario.")}
        story,persona,motive=phrases.get(code,phrases['en'])
        return {"first_name":f,"last_name":l,"alias":"","description":story,"personality":persona,"biography":story,"motivation":motive,"quote":"","specialization_tags":[]}
    if locals().get("base",{}).get("subject_kind")=="natural_animal":
        facts=base;f=str(facts.get("first_name","Echo"));l=str(facts.get("last_name",""))
        name=(f+" "+l).strip();animal=str(facts.get("variant") or facts.get("taxon_name") or "animal")
        if "language: de" in user.casefold():
            desc=f"[MOCK] {name}, {animal}, mit natürlichen Merkmalen."
            story=f"[MOCK] {name} erkundet vertraute Pfade und reagiert aufmerksam auf neue Sinneseindrücke."
            motive="Nahrung, Ruhe und sichere Wege finden."
        else:
            desc=f"[MOCK] {name}, {animal}, with its natural anatomical features."
            story=f"[MOCK] {name} explores familiar paths with alert awareness and learns from changing surroundings."
            motive="Find nourishment, rest and safe paths."
        code=_text_language(user)
        if code in ('fr','es','it'):
            desc=f"[MOCK] {name} · {animal}"
            story,motive={'fr':(f"[MOCK] {name} explore des chemins familiers et observe les changements de son milieu.","Trouver nourriture, repos et des passages sûrs."),'es':(f"[MOCK] {name} explora caminos conocidos y observa los cambios de su entorno.","Encontrar alimento, descanso y caminos seguros."),'it':(f"[MOCK] {name} esplora percorsi familiari e osserva i cambiamenti del proprio ambiente.","Trovare nutrimento, riposo e percorsi sicuri.")}[code]
        return {"first_name":f,"last_name":l,"alias":"","description":desc,"personality":str(facts.get("personality","observant")),
                "biography":story,"motivation":motive,"quote":"","specialization_tags":[]}
    if _text_language(user) in ("fr","es","it") and not any(base.get(k) for k in ("agent_dossier","employee_dossier","expedition_dossier","intellectual_dossier","personal_dossier")):
        return _neutral_mock_bio(f,l,base,user)
    if "Dead Man's Frontier" in user:
        facts=locals().get("base",{});name=(f+" "+l).strip();species=facts.get("species","human");sub=facts.get("subtype") or species
        occupation=facts.get("class_name",cl);de="language: de" in user.casefold()
        story=(f"[MOCK] {name} lebt als {occupation} in {origin} und kennt die staubigen Straßen der Hollow Territories. Die Figur verfolgt eigene Ziele und findet unerwartete Bekanntschaften am nächsten Bahnhof." if de else f"[MOCK] {name} lives as a {occupation} in {origin}, among the dusty roads of the Hollow Territories. Unexpected acquaintances and everyday ambitions shape the road ahead.")
        return {"first_name":f,"last_name":l,"alias":"","description":f"[MOCK] {name} · {species} · {sub} · {occupation} · {origin}","personality":str(facts.get("personality","thoughtful")),"biography":story,"motivation":str(facts.get("motivation","Find a quiet road.")),"quote":"There is always another road.","specialization_tags":[]}
    if "Arcane Realms" in user:
        facts=locals().get("base",{});name=f+" "+l;group=facts.get("group_name") or facts.get("faction_id") or ""
        subtype=facts.get("subtype_name") or facts.get("subtype") or "wanderer"
        is_de="language: de" in user.casefold()
        story=(f"[MOCK] {name} stammt aus {origin} ({group}, {subtype}). Im Aetherglass Accord verfolgt diese Figur ihre eigenen Ziele als {cl}, ohne ihre früheren Bindungen zu vergessen." if is_de else f"[MOCK] {name} came from {origin}, among the {group}, in the form of {subtype}. In Eldervale they follow their own ambition as a {cl}, carrying memories of the fractured realms and a promise to the Aetherglass Accord.")
        return {"first_name":f,"last_name":l,"alias":"","description":f"[MOCK] {name} · {origin} · {group} · {subtype} · {cl}",
                "personality":str(facts.get("personality","Quiet and determined")),"biography":story,
                "motivation":str(facts.get("motivation","Protect the fractured realms.")),"quote":"Every realm has a story yet to be told.","specialization_tags":["teamwork","focus"]}
    if (lore:=locals().get("base",{}).get("narrative_identity")):
        name=(f+" "+l).strip();groups=lore.get("groups",{});symbol=groups.get("primary_symbol","an unfinished shape");emotion=groups.get("emotion","wonder")
        dream=lore.get("origin_dream","an unknown dream");fragment=lore.get("memory_fragment","a fading memory")
        region=groups.get("origin_region","a distant dream region");is_de="language: de" in user.casefold()
        story=(f"[MOCK] {name} erschien in {region}, verbunden mit {dream}. Die Erinnerung an {fragment} begleitet die Gestalt. Ihr Symbol ist {symbol}; {emotion} lenkt ihre Entscheidungen." if is_de else f"[MOCK] {name} appeared in {region}, drawn from {dream}. The memory of {fragment} accompanies the entity. Its symbol is {symbol}, while {emotion} guides its choices.")
        return {"first_name":f,"last_name":l,"alias":"","description":f"[MOCK] {name} · {region} · {symbol}","personality":str(emotion),"biography":story,"motivation":"Find a meaningful path through the unfamiliar dream.","quote":"There is more than one way to wake.","specialization_tags":[]}
    if (expedition:=locals().get("base",{}).get("expedition_dossier")):
        name=(f+" "+l).strip();society=str(expedition.get("society") or "a fictional expedition society")
        profession=str(expedition.get("profession") or cl);origin=str(expedition.get("origin") or origin)
        language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold()),"en")
        scenes={
            "en":["asked a colleague to help preserve a mysterious fictional inscription","found inspiration in a quiet museum gallery","remembered a friend who shared a notebook during an imagined journey","learned to appreciate an unexpected question during a research discussion"],
            "de":["bat einen Kollegen, eine rätselhafte fiktive Inschrift zu bewahren","fand Inspiration in einer ruhigen Museumsgalerie","erinnerte sich an eine Freundin, die auf einer erfundenen Reise ein Notizbuch teilte","lernte in einem Forschungsgespräch eine unerwartete Frage zu schätzen"],
            "fr":["demanda à un collègue de préserver une inscription fictive","trouva l'inspiration dans une galerie calme","se souvint d'un ami qui partagea un carnet"],
            "es":["pidió a un colega preservar una inscripción ficticia","encontró inspiración en una galería tranquila","recordó a una amistad que compartió un cuaderno"],
            "it":["chiese a un collega di custodire un'iscrizione immaginaria","trovò ispirazione in una galleria tranquilla","ricordò un amico che condivise un taccuino"]}
        story=r.choice(scenes[language])
        return {"first_name":f,"last_name":l,"alias":str(base.get("assigned_alias") or ""),"description":f"[MOCK] {name} · {expedition.get('species',base.get('species',''))} · {profession} · {society}","personality":str(base.get("personality","thoughtful")),"biography":f"[MOCK] {name} ({origin}, {profession}, {society}) {story}.","motivation":str(expedition.get("motivation") or base.get("motivation","Learn with care.")),"quote":"A discovery is worth more when its story is respected.","specialization_tags":[]}
    if (personal:=locals().get("base",{}).get("personal_dossier")):
        name=(f+" "+l).strip();network=str(personal.get("network") or base.get("group_name") or "a fictional network")
        profession=str(personal.get("prewar_profession") or "a civilian occupation")
        hope=str(personal.get("postwar_hope") or "a peaceful future")
        language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold()),"en")
        scenes={
            "en":["remembered a neighbor who shared a warm coat on a cold morning","kept a cherished letter from a former colleague","helped a friend preserve a family memory","found reassurance in a quiet conversation with a colleague"],
            "de":["erinnerte sich an einen Nachbarn, der an einem kalten Morgen einen warmen Mantel teilte","bewahrte einen geschätzten Brief einer früheren Kollegin","half einem Freund, eine Familienerinnerung zu bewahren","fand Trost in einem ruhigen Gespräch"],
            "fr":["se souvint d'un voisin qui partagea un manteau chaud","garda une lettre chère d'un ancien collègue","aida un ami à préserver un souvenir familial"],
            "es":["recordó a un vecino que compartió un abrigo","conservó una carta de un antiguo colega","ayudó a una amistad a preservar un recuerdo familiar"],
            "it":["ricordò un vicino che condivise un cappotto caldo","custodì una lettera di un ex collega","aiutò un amico a custodire un ricordo familiare"]}
        story=r.choice(scenes[language])
        return {"first_name":f,"last_name":l,"alias":str(base.get("assigned_alias") or ""),"description":f"[MOCK] {name} · {origin} · {profession} · {network}","personality":str(base.get("personality","thoughtful")),"biography":f"[MOCK] {name} ({profession}, {network}) {story}. {hope}","motivation":str(base.get("motivation","Help others find a peaceful future.")),"quote":"We can still look after one another.","specialization_tags":[]}
    if (intellect:=locals().get("base",{}).get("intellectual_dossier")):
        name=(f+" "+l).strip();school=str(base.get("group_name") or base.get("faction_id") or "an invented school")
        language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold()),"en")
        scenes={
            "en":["asked a surprising question beneath an olive tree","shared a blank wax tablet with a new student","found an elegant example during a harbor walk","welcomed a rival to a quiet symposium"],
            "de":["stellte unter einem Olivenbaum eine überraschende Frage","teilte eine Wachstafel mit einer neuen Schülerin","fand bei einem Hafenspaziergang ein schönes Beispiel","lud einen Rivalen zu einem ruhigen Symposium ein"],
            "fr":["posa une question surprenante sous un olivier","partagea une tablette avec un nouvel élève","accueillit un rival lors d'un symposium"],
            "es":["hizo una pregunta sorprendente bajo un olivo","compartió una tablilla con un nuevo estudiante","acogió a un rival en un simposio"],
            "it":["pose una domanda sorprendente sotto un ulivo","condivise una tavoletta con un nuovo allievo","accolse un rivale a un simposio"]}
        story=r.choice(scenes[language])
        return {"first_name":f,"last_name":l,"alias":"","description":f"[MOCK] {name} · {school} · {origin} · {cl}","personality":str(base.get("personality","thoughtful")),"biography":f"[MOCK] {name} ({school}, {origin}) {story}.","motivation":str(base.get("motivation","Learn through peaceful discussion.")),"quote":"Let us ask a better question.","specialization_tags":[]}
    if (employee:=locals().get("base",{}).get("employee_dossier")):
        name=(f+" "+l).strip();department=str(employee.get("department") or "a fictional department")
        grade=str(employee.get("service_grade") or "employee")
        title=str(base.get("assigned_alias") or "")[:100]
        years=str(employee.get("years_service",0));work=str(employee.get("preferred_work") or "office work")
        language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold()),"en")
        scenes={
            "en":["earned an improbable promotion by making a meeting finish early","started a polite disagreement about the cold coffee urn","helped a colleague reorganize an absurdly tall archive","won unexpected praise for finding room for a desk plant","became the unofficial champion of shorter presentations","organized the first genuinely optional training seminar"],
            "de":["erhielt eine unwahrscheinliche Beförderung, weil eine Besprechung rechtzeitig endete","löste eine höfliche Debatte um die kalte Kaffeekanne aus","half einem Kollegen beim Sortieren eines absurd hohen Archivs","erhielt überraschendes Lob für eine gerettete Büropflanze","wurde zum inoffiziellen Fürsprecher kürzerer Präsentationen","organisierte das erste tatsächlich freiwillige Seminar"],
            "fr":["obtint une promotion improbable après une réunion terminée à temps","lança un débat courtois sur le café froid","aida à réorganiser des archives absurdement hautes","reçut des éloges pour une plante de bureau sauvée"],
            "es":["recibió un ascenso improbable por terminar una reunión a tiempo","inició un debate cortés sobre el café frío","ayudó a ordenar un archivo absurdamente alto","recibió elogios por salvar una planta de oficina"],
            "it":["ottenne una promozione improbabile per una riunione conclusa in tempo","aprì un dibattito cortese sul caffè freddo","aiutò a riordinare un archivio assurdamente alto","ricevette elogi per una pianta d'ufficio salvata"]
        }
        story=r.choice(scenes[language])
        lead={"en":f"[MOCK] {name} has served for {years} fictional years in {department} and {story}. Their preferred work is {work}.",
              "de":f"[MOCK] {name} arbeitet seit {years} fiktiven Jahren in {department} und {story}. Bevorzugtes Arbeitsgebiet: {work}.",
              "fr":f"[MOCK] {name} travaille depuis {years} années fictives dans {department} et {story}. Domaine préféré : {work}.",
              "es":f"[MOCK] {name} lleva {years} años ficticios en {department} y {story}. Su ámbito preferido es {work}.",
              "it":f"[MOCK] {name} lavora da {years} anni fittizi in {department} e {story}. Ambito preferito: {work}."}
        return {"first_name":f,"last_name":l,"alias":title,"description":f"[MOCK] {name} · {grade} · {department} · {work}","personality":str(base.get("personality","meticulous but friendly"))[:500],"biography":lead[language],"motivation":str(base.get("motivation","Make one workday pleasantly uneventful."))[:800],"quote":"We can discuss whether another discussion is needed.","specialization_tags":[]}
    if (dossier:=locals().get("base",{}).get("agent_dossier")):
        name=(f+" "+l).strip();codename=str(dossier.get("codename") or "")
        career=str(dossier.get("professional_background") or "an independent profession")
        culture=str(dossier.get("cultural_origin") or "an international background")
        loyalty=str(dossier.get("loyalty_profile") or "independent")
        languages=", ".join(str(x) for x in dossier.get("languages",[])[:5])
        descriptions={
            "de":f"[MOCK] {name} blickt auf eine fiktive berufliche Vergangenheit ({career}) zurück. In {origin} erinnern gemeinsame Abende mit Kollegen an frühere Entscheidungen. Verbindungen, persönliche Ziele und Vertrauen prägen den nächsten Lebensabschnitt.",
            "fr":f"[MOCK] {name} conserve le souvenir d'une carrière fictive ({career}). À {origin}, les conversations avec d'anciens collègues rappellent des choix personnels et une amitié durable.",
            "es":f"[MOCK] {name} recuerda una carrera ficticia ({career}). En {origin}, las conversaciones con antiguos colegas evocan decisiones pasadas y una amistad persistente.",
            "it":f"[MOCK] {name} ricorda una carriera fittizia ({career}). A {origin}, le conversazioni con vecchi colleghi ricordano scelte personali e legami duraturi.",
            "en":f"[MOCK] {name} remembers a fictional professional past ({career}). At {origin}, a quiet conversation with a former colleague recalls an old choice and an enduring friendship. Personal ambition and trust shape the next chapter."
        }
        language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold()),"en")
        return {"first_name":f,"last_name":l,"alias":codename,"description":f"[MOCK] {name} · {codename} · {career} · {culture} · {loyalty} · {languages}","personality":str(base.get("personality","thoughtfully observant")),"biography":descriptions[language],"motivation":str(base.get("motivation","Preserve a valued professional connection.")),"quote":"There is always another side to a story.","specialization_tags":[]}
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
    return _neutral_mock_bio(f,l,base,user)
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
    if "Modern Horror" in user:
        description=(f"[MOCK] {name}: Ein fiktives Relikt aus der Welt hinter dem Schleier. Sein geheimnisvoller Ursprung entfaltet sich im silbrigen Schimmer." if "in German" in user else f"[MOCK] {name} is a fictional relic from behind the Veil. Its {visual} appearance hints at the forgotten pacts of Vesperbridge.")
    if "historically inspired inventory" in user:
        description=(f"[MOCK] {name}: Ein fiktives Sammlerstück aus der antiken Arena. Seine Gestaltung erinnert an die Handwerkskultur einer erfahrenen Schule." if "in German" in user else f"[MOCK] {name} is a fictional collectible from an antique arena school. Its {visual} appearance reflects craftsmanship and a distinctive provenance.")
    if "Arcane Realms fantasy inventory" in user:
        description=(f"[MOCK] {name}: Ein fiktives Sammlerstück aus den Reichen Eldervales. Sein Aussehen erinnert an die Handwerkskultur des Aetherglass Accord." if "in German" in user else f"[MOCK] {name} is a fictional collectible from the realms of Eldervale. Its {visual} appearance hints at the craftsmanship of the Aetherglass Accord.")
    if "NATURAL ADAPTATION." in user:
        description=(f"[MOCK] {name}: eine symbolische natürliche Eigenschaft, keine austauschbare Ausrüstung. Das Motiv steht für die beobachtbare Anpassung eines Tieres." if "German" in user else f"[MOCK] {name} is represented by a symbolic nature emblem. This fictional adaptation describes a natural characteristic rather than a removable object.")
    if "Dead Man's Frontier" in user:description=f"[MOCK] {name}: an original fictional frontier collectible with weathered surfaces and an understated spectral glint."
    if "FICTIONAL MICROFORM." in user:description=f"[MOCK] {name}: a fictional optical adaptation glyph with soft luminous geometric accents."
    if "Dreaming artifact" in user:description=(f"[MOCK] {name}: ein fiktives Traumerinnerungsstück mit {visual} und einem Hauch Mondlicht." if "German" in user else f"[MOCK] {name}: an original fictional dream artifact. Its {visual} appearance recalls an imagined fragment of moonlit memory.")
    if "Midnight Society" in user:description=(f"[MOCK] {name}: ein fiktives Sammlerstück aus einer alternativen Welt der sechziger und siebziger Jahre. Sein Erscheinungsbild erinnert an elegante Arbeitsräume und frühere berufliche Verbindungen." if "German" in user else f"[MOCK] {name}: a fictional collectible from an alternate mid-century world. Its {visual} appearance recalls elegant offices and a former colleague's fond recollection.")
    if "Celestial Bureaucracy" in user:description=(f"[MOCK] {name}: ein fiktives Verwaltungsstück mit {visual}. Seine letzte Auszeichnung war ein erstaunlich kurzes Memo." if "German" in user else f"[MOCK] {name}: an original fictional office collectible with {visual} appearance. A rather short memo once praised its astonishing reliability.")
    if "The Grand Debate" in user:description=(f"[MOCK] {name}: ein fiktives Sammlerstück aus einer antiken Akademie. Seine Erscheinung ({visual}) erinnert an viele ruhige Studienstunden." if "German" in user else f"[MOCK] {name}: an original fictional academy collectible. Its {visual} appearance recalls many peaceful hours of study.")
    if "Embers of Resistance" in user:description=(f"[MOCK] {name}: ein fiktives Erinnerungsstück mit {visual}. Es erinnert an einen ruhigen Augenblick und an die Hoffnung auf Frieden." if "German" in user else f"[MOCK] {name}: an original fictional keepsake or supply item with {visual} appearance. It recalls a quiet moment and hope for peace.")
    if "Great Expedition" in user:description=(f"[MOCK] {name}: ein fiktives Expeditionssammlerstück mit {visual}. Es erinnert an einen ruhigen Augenblick gemeinsamer Forschung." if "German" in user else f"[MOCK] {name}: an original fictional expedition collectible with {visual} appearance. It recalls a quiet moment of shared inquiry.")
    return {"first_name":"Item","last_name":"Dossier","alias":"","description":description,
            "personality":"Inanimate","biography":"Fictional inventory item","motivation":"None",
            "quote":"","specialization_tags":[]}
def mock_catalog_description(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(facts.get("label") or facts.get("name") or "Catalog item");desc=str(facts.get("description",""))[:300]
    except Exception:name="Catalog item";desc="A fictional catalog entry."
    text=(f"[MOCK] {name}: Ein fiktiver Katalogeintrag. {desc} Seine Herkunft spiegelt die tradierte Handwerkskunst dieser Spielwelt wider." if "in German" in user else f"[MOCK] {name} is an original fictional catalog entry. {desc} Its provenance recalls the traditions of this game world.")
    if "NATURAL WORLD." in user:
        text=(f"[MOCK] {name}: {desc} Ein symbolischer Eintrag der natürlichen Lebenswelt." if "German" in user else f"[MOCK] {name}: {desc} A symbolic entry in a fictional natural habitat.")
    if "Dead Man's Frontier" in user:text=f"[MOCK] {name}: an original Gothic Western catalog entry, associated with the fictional roads of the Hollow Territories."
    if "FICTIONAL MICROFORM." in user:text=f"[MOCK] {name}: an imaginary optical motif within a fictional miniature habitat."
    if "The Dreaming" in user:text=(f"[MOCK] {name}: ein fiktiver Katalogeintrag aus einer imaginierten Traumregion. {desc}" if "German" in user else f"[MOCK] {name}: an original fictional impression from a remembered dream region. {desc}")
    if "Midnight Society" in user:text=(f"[MOCK] {name}: ein fiktiver Katalogeintrag eines zeittypischen Agentendossiers. {desc}" if "German" in user else f"[MOCK] {name}: an original fictional mid-century dossier entry. {desc}")
    if "Celestial Bureaucracy" in user:text=(f"[MOCK] {name}: ein fiktiver Verwaltungskatalogeintrag. {desc} Bemerkenswert: Er brauchte nur eine Besprechung." if "German" in user else f"[MOCK] {name}: an original fictional administrative catalog entry. {desc} Remarkably, its description required only one meeting.")
    if "The Grand Debate" in user:text=(f"[MOCK] {name}: fiktiver Katalogeintrag einer antiken Akademie. {desc}" if "German" in user else f"[MOCK] {name}: an original fictional scholarly catalog entry. {desc}")
    if "Embers of Resistance" in user:text=(f"[MOCK] {name}: fiktiver Katalogeintrag aus einer historisch inspirierten europäischen Gemeinschaft. {desc}" if "German" in user else f"[MOCK] {name}: an original fictional European community catalog entry. {desc}")
    if "Great Expedition" in user:text=(f"[MOCK] {name}: fiktiver Katalogeintrag einer Expeditionsgesellschaft. {desc}" if "German" in user else f"[MOCK] {name}: an original fictional expedition museum catalog entry. {desc}")
    return {"first_name":"Item","last_name":"Dossier","alias":"","description":text,"personality":"Inanimate","biography":"Fictional catalog entry","motivation":"None","quote":"","specialization_tags":[]}

def mock_artifact_description(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(facts.get("name","Fictional object"))[:160]
        material=str(facts.get("material","the assigned material"))[:150];condition=str(facts.get("condition","the assigned condition"))[:150]
    except Exception:name="Fictional object";material="the assigned material";condition="the assigned condition"
    language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold() or "in "+{"de":"german","fr":"french","es":"spanish","it":"italian"}[k] in user.casefold()),"en")
    description={"en":f"[MOCK] {name}: an original fictional museum object of {material}, in {condition} condition. Further qualities remain unknown.",
                 "de":f"[MOCK] {name}: ein fiktives Museumsobjekt aus {material}, im Zustand {condition}. Weitere Eigenschaften bleiben unbekannt.",
                 "fr":f"[MOCK] {name} : objet muséal fictif en {material}, état {condition}. Les autres propriétés restent inconnues.",
                 "es":f"[MOCK] {name}: objeto de museo ficticio de {material}, estado {condition}. Las demás propiedades permanecen desconocidas.",
                 "it":f"[MOCK] {name}: oggetto museale immaginario di {material}, condizione {condition}. Altre proprietà rimangono sconosciute."}[language]
    return {"description":description}
def mock_travel_report(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(facts.get("name","Fictional explorer"))[:160];summary=str(facts.get("observed_summary","No recorded expeditions."))[:400]
    except Exception:name="Fictional explorer";summary="No recorded expeditions."
    language=next((k for k in ("de","fr","es","it") if "language: "+k in user.casefold() or "write in "+{"de":"german","fr":"french","es":"spanish","it":"italian"}[k] in user.casefold()),"en")
    text={"en":f"[MOCK] {name} · Fictional recorded expeditions: {summary}. Reflective travel report only; no actual historical claims or additional achievements.",
          "de":f"[MOCK] {name} · Aufgezeichnete fiktive Expeditionen: {summary}. Nur ein erzählerischer Reisebericht, keine historischen Behauptungen oder zusätzlichen Erfolge.",
          "fr":f"[MOCK] {name} · Expéditions fictives enregistrées : {summary}. Récit de voyage uniquement, sans affirmation historique ni réussite supplémentaire.",
          "es":f"[MOCK] {name} · Expediciones ficticias registradas: {summary}. Solo relato de viaje, sin afirmaciones históricas ni logros nuevos.",
          "it":f"[MOCK] {name} · Spedizioni immaginarie registrate: {summary}. Solo racconto di viaggio, senza affermazioni storiche né nuovi risultati."}[language]
    return {"first_name":"Travel","last_name":"Report","alias":"","description":text,"personality":"Narrative","biography":"Fictional travel report","motivation":"None","quote":"","specialization_tags":[]}
def mock_personal_story(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(facts.get("name","Fictional character"))[:160]
        background=facts.get("background",{});summary=str(facts.get("observed_summary","No recorded events."))[:400]
        hope=str(background.get("postwar_hope","a peaceful civilian future"))[:300] if isinstance(background,dict) else "a peaceful civilian future"
    except Exception:name="Fictional character";summary="No recorded events.";hope="a peaceful civilian future"
    if "WORLDBOUND_PERSONAL_STORY epilogue" in user:
        text=f"[MOCK] Hypothetical fictional future, not a recorded outcome: {name} might find a peaceful civilian life. Their stated hope: {hope}. The future remains unwritten."
    else:text=f"[MOCK] {name} · Recorded game events: {summary}. Fictional reflection: these memories may shape a hope for peaceful civilian life."
    return {"first_name":"Life","last_name":"Story","alias":"","description":text,"personality":"Narrative","biography":"Fictional personal story","motivation":"None","quote":"","specialization_tags":[]}
def mock_chronicle_story(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);name=str(facts.get("name","Recruit"))[:160];summary=str(facts.get("observed_summary",facts.get("event","Recorded event")))[:400]
    except Exception:name="Recruit";summary="Recorded fictional event."
    text=f"[MOCK] {name} · {summary}"
    return {"first_name":"Chronicle","last_name":"Entry","alias":"","description":text,"personality":"Narrative","biography":"Fictional chronicle","motivation":"None","quote":"","specialization_tags":[]}

def mock_relationship_story(user):
    try:
        facts=json.loads(user[user.index("{"):user.rindex("}")+1]);first,second=[str(x)[:200] for x in facts.get("names",["Recruit A","Recruit B"])][:2]
    except Exception:facts={};first,second="Recruit A","Recruit B"
    from .narrative_text import fallback_description
    code=_text_language(user)
    if "FICTIONAL MICROFORM." in user or "Microcosmos" in user:
        text={"en":f"{first} and {second} remain distinct imagined optical forms in a symbolic miniature world.","de":f"{first} und {second} bleiben eigenständige imaginäre Formen einer symbolischen Mikrowelt.","fr":f"{first} et {second} restent des formes imaginaires distinctes dans un monde miniature symbolique.","es":f"{first} y {second} siguen siendo formas imaginarias distintas en un mundo diminuto simbólico.","it":f"{first} e {second} restano forme immaginarie distinte in un mondo in miniatura simbolico."}.get(code,f"{first} and {second} share a fictional symbolic milieu.")
    else:text=fallback_description(code,first,"relationship",second)
    return {"first_name":"Shared","last_name":"History","alias":"","description":"[MOCK] "+text,"personality":"Fictional relationship","biography":"Fictional shared history","motivation":"Develop their story","quote":"","specialization_tags":[]}
def mock_location_art(seed,prompt,width=768,height=432):
    """No inference: deterministic wide location preview, marked MOCK."""
    r=random.Random(seed);width=max(64,min(width,1536));height=max(64,min(height,1536))
    if "imaginary microscopic" in prompt.lower():
        im=Image.new("RGB",(768,432),(7,17,32));d=ImageDraw.Draw(im)
        palette=((25,91,97),(40,120,125),(70,75,160),(37,150,125),(95,63,149))
        for i in range(32):
            x=r.randint(-100,850);y=r.randint(-90,470);size=r.randint(25,160);col=r.choice(palette)
            d.ellipse((x-size,y-size,x+size,y+size),outline=col,width=r.randint(2,7))
        for i in range(9):
            y=r.randint(0,400);d.arc((-100,y-100,880,y+160),15,170,fill=r.choice(palette),width=5)
        d.rectangle((0,404,768,432),fill=(8,18,28));d.text((12,412),"MOCK MICROHABITAT / NO AI INFERENCE",fill=(219,190,127))
        return im.resize((width,height),Image.Resampling.LANCZOS)
    if "natural wilderness" in prompt.lower():
        im=Image.new("RGB",(768,432),(99,137,129));d=ImageDraw.Draw(im)
        for i,col in enumerate(((101,130,103),(77,110,85),(49,83,63))):
            points=[(x,140+i*46+r.randint(-28,28)) for x in range(-20,790,42)]
            d.polygon([*points,(768,432),(0,432)],fill=col)
        for i in range(13):
            x=r.randrange(0,768);y=r.randrange(222,350);h=r.randrange(40,105)
            d.line((x,y,x,y-h),fill=(59,67,44),width=5)
            d.polygon([(x,y-h-25),(x-h//3,y-h+30),(x+h//3,y-h+30)],fill=(44,86,56))
        d.rectangle((0,404,768,432),fill=(17,28,21));d.text((12,412),"MOCK HABITAT / NO AI INFERENCE",fill=(219,190,127))
        return im.resize((width,height),Image.Resampling.LANCZOS)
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
    if "WORLDBOUND SETTLEMENT BUILDING." in prompt:
        # Distinct centered facility placeholder instead of a character face.
        d.rectangle((224,135,544,330),fill=(59,62,64),outline=(125,133,130),width=4)
        d.polygon([(196,140),(384,66),(572,140)],fill=(36,40,44),outline=(145,144,122))
        d.rectangle((340,235,428,330),fill=(22,26,29),outline=(119,131,129),width=3)
        for x in (267,450):d.rectangle((x,179,x+52,225),fill=accent,outline=(25,28,30),width=4)
    elif "nightclub" in prompt.lower():
        d.rectangle((48,78,720,92),fill=accent);d.rectangle((75,113,693,120),fill=(95,60,101))
    elif "warehouse" in prompt.lower() or "factory" in prompt.lower():
        for x in range(45,730,108):d.line((x,25,x,316),fill=(61,57,64),width=11)
        d.line((0,62,768,62),fill=(74,68,70),width=9)
    else:
        d.rectangle((22,20,746,322),outline=(71,64,76),width=6)
        for x in (132,636):d.line((x,20,x,322),fill=(61,53,70),width=6)
    d.rectangle((0,404,768,432),fill=(17,17,23));d.text((12,412),"MOCK BUILDING / NO AI INFERENCE" if "WORLDBOUND SETTLEMENT BUILDING." in prompt else "MOCK LOCATION / NO AI INFERENCE",fill=(219,190,127))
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
def mock_animal_art(seed,prompt,width=256,height=256):
    """Schematic non-inference placeholder, never a real generated animal."""
    r=random.Random(seed);im=Image.new("RGB",(256,256),(35,53,43));d=ImageDraw.Draw(im)
    for i in range(10):
        y=25+i*21;d.line((0,y,256,y+8),fill=(43+i,61+i,42+i),width=10)
    c=r.choice([(188,161,108),(184,178,142),(138,151,117),(176,150,129)])
    q=prompt.casefold()
    if "serpentine natural body plan" in q or "serpentine" in q:
        d.arc((35,100,150,210),0,330,fill=c,width=26);d.arc((100,55,225,172),140,450,fill=c,width=24);d.ellipse((170,60,205,88),fill=c)
    elif "avian" in q:
        d.ellipse((98,89,158,168),fill=c);d.polygon([(128,113),(28,72),(45,140),(114,157)],fill=c)
        d.polygon([(128,113),(228,72),(211,140),(142,157)],fill=c);d.ellipse((117,64,146,101),fill=c);d.polygon([(146,77),(158,83),(146,91)],fill=c)
    elif any(x in q for x in ("insectoid","arachnid","multi legged","multi-legged")):
        d.ellipse((93,78,163,188),fill=c)
        for i in range(4):
            y=98+i*21;d.line((110,y,72,y-16,40,y+12),fill=c,width=7);d.line((146,y,184,y-16,216,y+12),fill=c,width=7)
    else:
        d.ellipse((52,92,181,164),fill=c);d.ellipse((157,66,201,127),fill=c);d.polygon([(172,70),(182,48),(193,70)],fill=c)
        for x in (74,104,149,169):d.line((x,145,x-3,194),fill=c,width=12)
        d.arc((23,76,83,145),85,290,fill=c,width=11)
    d.rectangle((0,235,256,256),fill=(17,28,21));d.text((8,240),"MOCK ANIMAL / NO INFERENCE",fill=(219,190,127))
    return im.resize((max(64,min(width,1024)),max(64,min(height,1024))),Image.Resampling.LANCZOS)
def mock_micro_art(seed,prompt,width=256,height=256):
    """Purely schematic art for HTTP plumbing, not microscopy or AI output."""
    import math
    r=random.Random(seed);im=Image.new("RGB",(256,256),(6,20,30));d=ImageDraw.Draw(im)
    col=r.choice(((30,195,170),(120,125,240),(85,190,115),(215,150,60)))
    form=prompt.lower()
    if any(w in form for w in ("lattice","diatom","silica","faceted","angular")):
        d.polygon([(128+int(90*math.cos(i*math.pi/3)),125+int(80*math.sin(i*math.pi/3))) for i in range(6)],fill=col,outline=(180,244,240),width=4)
    elif any(w in form for w in ("phage","particle","capsid","bacteriophage")):
        d.polygon([(128,30),(175,60),(175,114),(128,142),(81,114),(81,60)],fill=col,outline=(180,244,240),width=3)
        d.line((128,142,128,199),fill=col,width=13)
        for x in (65,100,156,191):d.line((128,189,x,211),fill=col,width=4)
    elif any(w in form for w in ("colonial","collective","cluster","colony")):
        for i in range(9):
            x=128+int(58*math.cos(i*math.pi/4));y=125+int(58*math.sin(i*math.pi/4))
            d.ellipse((x-28,y-28,x+28,y+28),fill=col,outline=(180,244,240),width=2)
    elif any(w in form for w in ("spiral","coil","curved")):
        pts=[(128+int((15+i*.45)*math.cos(i*.12)),125+int((15+i*.45)*math.sin(i*.12))) for i in range(150)]
        d.line(pts,fill=col,width=15)
    else:
        d.ellipse((45,46,211,198),fill=col,outline=(180,244,240),width=4)
        for i in range(14):
            x=r.randint(79,177);y=r.randint(80,162)
            d.ellipse((x-4,y-4,x+4,y+4),fill=(150,230,220))
    d.rectangle((0,235,256,256),fill=(8,18,28));d.text((8,240),"MOCK MICRO / NO INFERENCE",fill=(219,190,127))
    return im.resize((max(64,min(width,1024)),max(64,min(height,1024))),Image.Resampling.LANCZOS)
def mock_dream_entity(seed,prompt,width=256,height=256):
    """Marked geometric placeholder for a fully nonhuman dream subject."""
    r=random.Random(seed);im=Image.new("RGB",(256,256),(20,21,44));d=ImageDraw.Draw(im)
    label=prompt.lower();accent=r.choice([(159,164,217),(122,196,209),(205,155,190),(227,207,167)])
    light=(224,232,244)
    d.ellipse((26,22,230,218),outline=accent,width=2)
    for _ in range(32):
        x=r.randrange(30,226);y=r.randrange(24,216);radius=r.randrange(1,3)
        d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=accent)
    if "one distinct living symbols" in label:
        # Recognizable floating key or ring, never a face/body.
        if "key" in label:
            d.ellipse((89,47,157,115),outline=light,width=11)
            d.rounded_rectangle((118,102,134,193),radius=6,fill=light)
            d.rectangle((128,155,158,168),fill=accent);d.rectangle((128,181,149,193),fill=accent)
        else:
            d.polygon([(128,46),(194,115),(128,192),(62,115)],outline=light,width=9)
            d.ellipse((96,89,160,153),outline=accent,width=7)
    elif "one distinct cloudborn" in label:
        for x,y,z in [(75,95,38),(120,72,48),(167,110,37),(110,146,52),(149,163,31)]:
            d.ellipse((x-z,y-z,x+z,y+z),fill=accent,outline=light,width=2)
    elif "one distinct mirrorborn" in label or "one distinct fractured" in label or "one distinct paperfolk" in label:
        for j in range(11):
            x=r.randint(55,185);y=r.randint(45,180)
            d.polygon([(x,y-18),(x+31,y+4),(x+3,y+29),(x-22,y+3)],fill=accent if j%2 else light,outline=(75,91,130))
    elif "one distinct astral forms" in label:
        stars=[(128,39),(83,80),(175,87),(128,127),(63,171),(181,179),(125,201)]
        d.line(stars,fill=accent,width=2)
        for x,y in stars:d.ellipse((x-6,y-6,x+6,y+6),fill=light)
    else:
        d.polygon([(127,43),(187,76),(179,153),(127,201),(72,154),(60,88)],fill=accent)
        d.polygon([(127,62),(165,94),(151,157),(127,181),(101,154),(89,92)],fill=(45,39,75))
        d.ellipse((101,93,155,147),outline=light,width=5)
    d.rectangle((0,235,256,256),fill=(17,17,23));d.text((8,240),"MOCK DREAM / NO INFERENCE",fill=(219,190,127))
    return im.resize((max(64,min(width,1024)),max(64,min(height,1024))),Image.Resampling.LANCZOS)
def mock_bureau_entity(seed,prompt,width=256,height=256):
    """Marked geometric mock asset, never a generic face for an office object."""
    r=random.Random(seed);im=Image.new("RGB",(256,256),(36,39,42));d=ImageDraw.Draw(im)
    label=prompt.lower();paper=(232,216,178);gold=(202,169,112);red=(119,60,67);green=(87,108,93)
    d.ellipse((25,19,231,221),outline=gold,width=2)
    for _ in range(12):
        x=r.randrange(40,215);y=r.randrange(40,190)
        d.rounded_rectangle((x,y,x+13,y+20),radius=2,outline=green,width=1)
    if "one distinct living documents" in label:
        d.polygon([(61,56),(157,39),(199,77),(185,195),(74,212)],fill=paper,outline=gold,width=3)
        d.polygon([(157,39),(149,77),(199,77)],fill=gold)
        d.line([(86,110),(160,96)],fill=green,width=3)
        d.line([(89,127),(150,115)],fill=green,width=3)
        d.ellipse((134,143,171,180),fill=red,outline=gold,width=2)
    elif "one distinct living seals" in label:
        d.ellipse((67,65,191,189),fill=red,outline=gold,width=10)
        d.ellipse((83,81,175,173),outline=paper,width=2)
        d.line([(102,128),(122,149),(156,106)],fill=paper,width=11)
    elif "one distinct inkborn" in label:
        for i in range(11):
            x=r.randint(70,167);y=r.randint(64,171);rad=r.randint(10,26)
            d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=red if i%4==0 else (41,50,59),outline=gold if i%3==0 else green)
    elif "one distinct paper golems" in label:
        for x,y,w,h in [(88,65,79,51),(72,120,112,60),(51,113,27,84),(181,113,27,84),(90,177,30,37),(145,177,30,37)]:
            d.polygon([(x,y),(x+w-7,y+6),(x+w,y+h),(x+8,y+h-5)],fill=paper,outline=gold,width=2)
            d.line([(x+7,y+8),(x+w-4,y+h-5)],fill=green,width=2)
    else:
        for i in range(8):
            x=r.randint(55,175);y=r.randint(53,173)
            d.polygon([(x,y-12),(x+26,y),(x+14,y+32),(x-17,y+27)],fill=gold if i%2 else paper,outline=green,width=2)
    d.rectangle((0,235,256,256),fill=(17,17,23));d.text((8,240),"MOCK OFFICE / NO INFERENCE",fill=paper)
    return im.resize((max(64,min(width,1024)),max(64,min(height,1024))),Image.Resampling.LANCZOS)
def mock_expedition_entity(seed,prompt,width=256,height=256):
    """Distinct symbolic mock silhouettes; not image model inference."""
    import math
    label=prompt.casefold();r=random.Random(seed)
    im=Image.new("RGB",(256,256),(112,104,89));d=ImageDraw.Draw(im)
    d.rectangle((15,18,241,233),outline=(170,146,101),width=3)
    teal=(111,189,175);sand=(196,168,113);stone=(136,137,126);dark=(66,76,71);ivory=(220,205,170)
    if "one distinct mummies" in label:
        d.ellipse((87,50,169,132),fill=ivory,outline=sand,width=3)
        d.rounded_rectangle((76,122,180,216),radius=18,fill=ivory,outline=sand,width=3)
        for y in range(58,218,14):d.line((85 if y<130 else 78,y,171 if y<130 else 177,y+8),fill=sand,width=4)
        d.ellipse((106,84,118,92),fill=teal);d.ellipse((138,84,150,92),fill=teal)
    elif any("one distinct "+k in label for k in ("stone guardians","living statues")):
        mat=(154,125,85) if "living statues" in label else stone
        d.polygon([(90,57),(166,57),(176,106),(154,132),(102,132),(80,106)],fill=mat,outline=ivory,width=3)
        d.polygon([(70,130),(186,130),(205,216),(51,216)],fill=mat,outline=ivory,width=3)
        for y in (135,160,190):d.line((72,y,184,y+14),fill=dark,width=3)
        d.line((128,132,128,216),fill=teal,width=4);d.ellipse((104,86,118,94),fill=teal);d.ellipse((138,86,152,94),fill=teal)
    elif "one distinct serpent kin" in label:
        d.arc((52,108,205,217),15,340,fill=teal,width=26)
        d.arc((93,134,176,207),0,330,fill=sand,width=18)
        d.line((172,160,151,87),fill=teal,width=30);d.ellipse((119,43,173,100),fill=teal,outline=ivory,width=4)
        d.ellipse((132,63,142,72),fill=dark);d.ellipse((156,63,166,72),fill=dark)
    elif "one distinct sandborn" in label:
        for i in range(140):
            y=r.randint(42,219);x=128+int(35*math.sin(y/23))+r.randint(-45,45)
            d.ellipse((x,y,x+r.randint(2,7),y+4),fill=r.choice([sand,ivory,(159,127,81)]))
        d.ellipse((116,105,143,134),fill=teal)
    elif any("one distinct "+k in label for k in ("spectral ancients","elemental guardians")):
        for j in range(12):
            x=128+int(37*math.sin(j/2));y=45+j*14
            d.ellipse((x-34,y-12,x+34,y+19),outline=teal if j%2 else ivory,width=4)
        d.ellipse((97,68,159,128),outline=ivory,width=3);d.ellipse((114,85,122,92),fill=teal);d.ellipse((134,85,142,92),fill=teal)
    else:
        d.ellipse((89,47,167,134),fill=stone,outline=ivory,width=3)
        d.rounded_rectangle((70,130,186,218),radius=22,fill=dark,outline=sand,width=3)
        d.line((127,57,115,91,136,108,125,144,143,173),fill=teal,width=4)
        d.ellipse((103,85,116,94),fill=teal);d.ellipse((140,85,153,94),fill=teal)
    d.rectangle((0,235,256,256),fill=dark);d.text((8,240),"MOCK EXPEDITION / NO INFERENCE",fill=ivory)
    return im.resize((max(64,min(width,1024)),max(64,min(height,1024))),Image.Resampling.LANCZOS)
def mock_expedition_vehicle(seed,prompt,width=768,height=432):
    """Simple complete original vehicle silhouette, clearly marked mock."""
    label=prompt.casefold();r=random.Random(seed)
    im=Image.new("RGB",(768,432),(151,148,128));d=ImageDraw.Draw(im)
    d.rectangle((0,285,768,432),fill=(103,117,107))
    brass=(175,146,91);teal=(86,134,126);dark=(66,76,71);ivory=(220,205,170)
    if any(k in label for k in ("riverboat","vessel","boat")):
        d.polygon([(128,260),(649,260),(592,330),(194,330)],fill=teal,outline=dark,width=4)
        d.rectangle((268,173,520,260),fill=ivory,outline=dark,width=4);d.rectangle((250,155,538,180),fill=brass)
        for x in range(290,500,50):d.rectangle((x,195,x+28,230),fill=dark)
        d.rectangle((355,105,391,161),fill=brass);d.arc((100,319,680,355),0,180,fill=ivory,width=3)
    elif any(k in label for k in ("aircraft","airplane","aeroplane","plane")):
        d.polygon([(130,260),(295,210),(565,226),(650,253),(578,273),(295,275)],fill=teal,outline=dark,width=4)
        d.polygon([(300,228),(414,115),(468,122),(419,234)],fill=brass,outline=dark,width=3)
        d.polygon([(540,230),(581,167),(614,172),(590,235)],fill=ivory,outline=dark,width=3)
        d.ellipse((185,284,254,353),fill=dark);d.ellipse((505,284,574,353),fill=dark)
    else:
        d.rounded_rectangle((132,218,636,309),radius=18,fill=teal,outline=dark,width=4)
        d.polygon([(208,218),(238,143),(410,143),(458,218)],fill=brass,outline=dark,width=4)
        d.rectangle((254,157,399,210),fill=ivory)
        for x in (185,524):d.ellipse((x,268,x+88,356),fill=dark,outline=ivory,width=3)
    d.rectangle((0,404,768,432),fill=dark);d.text((12,412),"MOCK EXPEDITION VEHICLE / NO INFERENCE",fill=ivory)
    return im.resize((max(64,min(width,1536)),max(64,min(height,1536))),Image.Resampling.LANCZOS)
def mock_broadcast_figure(seed,prompt,width=256,height=256):
    """Static schematic placeholders for TV forms; not actual AI inference."""
    label=prompt.casefold().replace("figure is an ","figure is a ");r=random.Random(seed)
    im=Image.new("RGB",(256,256),(24,38,61));d=ImageDraw.Draw(im)
    cyan=(119,228,242);pink=(234,151,210);amber=(255,202,130);ivory=(233,243,250);dark=(18,29,47)
    color=r.choice((cyan,pink,amber,(141,220,181)))
    d.rounded_rectangle((14,16,242,231),radius=23,outline=color,width=3)
    if "figure is a live action human" in label and "guest illustration must depict" not in label:
        return portrait(seed,width,height)
    if "figure is a living puppet" in label:
        d.ellipse((63,56,193,166),fill=color,outline=ivory,width=4)
        d.ellipse((94,80,113,102),fill=dark);d.ellipse((144,80,163,102),fill=dark)
        d.arc((91,91,165,144),10,170,fill=dark,width=6)
        d.rounded_rectangle((73,159,183,221),radius=14,fill=pink,outline=ivory,width=4)
        for i in range(10):d.line((71+i*12,155,79+i*12,165),fill=dark,width=3)
        d.line((128,60,128,80),fill=ivory,width=3)
    elif any("figure is a "+v in label for v in ("animated robot","retro mechanical being")):
        d.rounded_rectangle((77,45,179,128),radius=8,fill=(107,150,175),outline=color,width=4)
        d.rectangle((95,66,119,90),fill=amber);d.rectangle((137,66,161,90),fill=cyan)
        d.rounded_rectangle((65,127,190,204),radius=7,fill=color,outline=ivory,width=4)
        d.rectangle((97,148,157,177),fill=dark);d.line((103,162,150,162),fill=pink,width=4)
        d.line((65,140,38,178),fill=color,width=14);d.line((190,140,221,178),fill=color,width=14)
        d.line((95,205,94,219),fill=ivory,width=14);d.line((158,205,159,219),fill=ivory,width=14)
    elif "figure is a cartoon creature" in label:
        d.polygon([(76,90),(63,43),(106,69),(148,60),(187,35),(183,90),(217,157),(191,198),(63,198),(41,155)],fill=color,outline=dark,width=5)
        d.ellipse((83,100,115,130),fill=ivory,outline=dark,width=3);d.ellipse((141,100,173,130),fill=ivory,outline=dark,width=3)
        d.ellipse((96,108,104,121),fill=dark);d.ellipse((154,108,162,121),fill=dark)
        d.arc((92,130,165,175),20,160,fill=dark,width=4)
    elif "figure is a animated object" in label:
        if "clock" in label:
            d.ellipse((53,47,203,197),fill=color,outline=ivory,width=5);d.ellipse((66,60,190,184),fill=dark,outline=ivory,width=3)
            d.line((128,122,128,79),fill=amber,width=6);d.line((128,122,162,143),fill=pink,width=6)
        elif "tape reel" in label:
            d.rounded_rectangle((44,83,212,190),radius=9,fill=color,outline=ivory,width=5)
            d.ellipse((66,101,119,154),fill=dark);d.ellipse((136,101,189,154),fill=dark)
            d.rectangle((84,166,172,181),fill=pink)
        else:
            d.rounded_rectangle((65,70,191,191),radius=24,fill=color,outline=dark,width=5);d.ellipse((90,107,105,125),fill=dark);d.ellipse((150,107,165,125),fill=dark)
            d.arc((105,115,151,157),5,170,fill=dark,width=4)
        d.line((82,185,69,219),fill=color,width=9);d.line((174,185,187,219),fill=color,width=9)
    elif any("figure is a "+v in label for v in ("static entity","signal fragment","spectral broadcast")):
        for i,y in enumerate(range(47,218,8)):
            x=128+r.randint(-25,25);w=r.randint(30,75)
            d.rectangle((x-w,y,x+w,y+5),fill=(color if i%4 else pink) if i%3 else ivory)
        if "spectral broadcast" in label:
            d.ellipse((87,52,170,132),outline=cyan,width=5);d.arc((54,98,200,215),195,340,fill=cyan,width=5)
    elif "figure is a test pattern entity" in label:
        d.polygon([(128,30),(213,127),(128,222),(43,127)],fill=dark,outline=ivory,width=4)
        for i,c in enumerate((cyan,pink,amber,(155,213,167),ivory)):d.rectangle((67+i*25,78,88+i*25,176),fill=c)
        d.line((43,127,213,127),fill=dark,width=8)
    elif any("figure is a "+v in label for v in ("stop motion entity","practical effect monster","costume mascot")):
        d.ellipse((62,49,194,163),fill=color,outline=ivory,width=4)
        d.polygon([(65,91),(40,49),(102,78),(154,77),(216,49),(192,91)],fill=color,outline=ivory,width=3)
        d.ellipse((89,89,116,117),fill=dark);d.ellipse((140,89,167,117),fill=dark)
        d.ellipse((100,127,156,150),fill=pink,outline=dark,width=3)
        d.rounded_rectangle((58,150,198,219),radius=22,fill=amber,outline=ivory,width=4)
        for i in range(10):
            x=r.randint(74,180);y=r.randint(159,205);d.ellipse((x,y,x+7,y+5),fill=(212,148,100))
    else:
        d.polygon([(91,51),(165,51),(180,93),(155,137),(101,137),(76,93)],fill=color,outline=dark,width=5)
        d.polygon([(80,135),(176,135),(204,219),(52,219)],fill=pink,outline=dark,width=5)
        d.ellipse((98,83,113,101),fill=dark);d.ellipse((143,83,158,101),fill=dark)
        d.line((112,116,145,116),fill=dark,width=4);d.polygon([(73,72),(105,39),(158,39),(183,70)],fill=amber,outline=dark,width=3)
    d.rectangle((0,235,256,256),fill=dark);d.text((8,240),"MOCK TV / NO INFERENCE",fill=ivory)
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
                prompt=next((x["inputs"].get("text","") for x in g.values() if any(marker in str(x["inputs"].get("text","")) for marker in ("UNDERWORLD GEAR ITEM.","UNDERWORLD LOCATION BACKGROUND.","UNDERWORLD ASSET ICON.","WORLDBOUND GEAR ITEM.","WORLDBOUND ARTIFACT PORTRAIT.","WORLDBOUND VEHICLE PORTRAIT.","WORLDBOUND LOCATION BACKGROUND.","WORLDBOUND SETTLEMENT BUILDING.","WORLDBOUND ASSET ICON.","NATURAL ANIMAL STUDY.","FICTIONAL MICROFORM STUDY."))),"")
                if not prompt:
                    prompt=next((x["inputs"].get("text","") for x in g.values() if "complete nonhuman morphology" in str(x["inputs"].get("text","")).lower() and "original fictional dream reality" in str(x["inputs"].get("text","")).lower()),"")
                if not prompt:
                    prompt=next((x["inputs"].get("text","") for x in g.values() if "original fictional adult or mature supernatural administrative employee" in str(x["inputs"].get("text","")).lower() and "pulled-back square composition" in str(x["inputs"].get("text","")).lower()),"")
                if not prompt:
                    prompt=next((x["inputs"].get("text","") for x in g.values() if "original fictional adult expedition character" in str(x["inputs"].get("text","")).lower() and any("one distinct "+sp in str(x["inputs"].get("text","")).lower() for sp in ("mummies","revenants","immortals","stone guardians","living statues","spectral ancients","sandborn","serpent kin","cursed ones","elemental guardians","lost descendants"))),"")
                if not prompt:
                    prompt=next((x["inputs"].get("text","") for x in g.values() if "this original fictional television figure is " in str(x["inputs"].get("text","")).lower()),"")
                broadcast_figure="this original fictional television figure is " in prompt.lower()
                expedition_nonhuman="original fictional adult expedition character" in prompt.lower() and any("one distinct "+sp in prompt.lower() for sp in ("mummies","revenants","immortals","stone guardians","living statues","spectral ancients","sandborn","serpent kin","cursed ones","elemental guardians","lost descendants"))
                bureau_nonhuman="original fictional adult or mature supernatural administrative employee" in prompt.lower() and "pulled-back square composition" in prompt.lower()
                dream_nonhuman="complete nonhuman morphology" in prompt.lower() and "original fictional dream reality" in prompt.lower()
                if broadcast_figure:im=mock_broadcast_figure(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif expedition_nonhuman:im=mock_expedition_entity(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif bureau_nonhuman:im=mock_bureau_entity(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif dream_nonhuman:im=mock_dream_entity(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif "WORLDBOUND VEHICLE PORTRAIT." in prompt:im=mock_expedition_vehicle(seed,prompt,wh.get("width",768),wh.get("height",432))
                elif "FICTIONAL MICROFORM STUDY." in prompt:im=mock_micro_art(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif "NATURAL ANIMAL STUDY." in prompt:im=mock_animal_art(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif "UNDERWORLD ASSET ICON." in prompt or "WORLDBOUND ASSET ICON." in prompt:im=mock_asset_icon(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif "UNDERWORLD LOCATION BACKGROUND." in prompt or "WORLDBOUND LOCATION BACKGROUND." in prompt:im=mock_location_art(seed,prompt,wh.get("width",768),wh.get("height",432))
                elif "abstract natural adaptation symbol" in prompt.lower():im=mock_asset_icon(seed,prompt,wh.get("width",256),wh.get("height",256))
                elif prompt:im=mock_gear_art(seed,prompt,wh.get("width",256),wh.get("height",256))
                else:im=portrait(seed,wh.get("width",256),wh.get("height",256))
                output=[]
                for i in range(max(1,min(8,int(wh.get("batch_size",1))))):
                    if i and broadcast_figure:im=mock_broadcast_figure(seed+i,prompt,wh.get("width",256),wh.get("height",256))
                    elif i and expedition_nonhuman:im=mock_expedition_entity(seed+i,prompt,wh.get("width",256),wh.get("height",256))
                    elif i and bureau_nonhuman:im=mock_bureau_entity(seed+i,prompt,wh.get("width",256),wh.get("height",256))
                    elif i and dream_nonhuman:im=mock_dream_entity(seed+i,prompt,wh.get("width",256),wh.get("height",256))
                    elif i and "WORLDBOUND VEHICLE PORTRAIT." in prompt:im=mock_expedition_vehicle(seed+i,prompt,wh.get("width",768),wh.get("height",432))
                    elif i and "FICTIONAL MICROFORM STUDY." in prompt:im=mock_micro_art(seed+i,prompt,wh.get("width",256),wh.get("height",256))
                    elif i:im=mock_animal_art(seed+i,prompt,wh.get("width",256),wh.get("height",256)) if "NATURAL ANIMAL STUDY." in prompt else portrait(seed+i,wh.get("width",256),wh.get("height",256))
                    b=io.BytesIO();im.save(b,format="PNG");fn=pid+("" if i==0 else f"-{i}")+".png";images[fn]=b.getvalue();output.append({"filename":fn,"subfolder":"","type":"output"})
                outputs[nid]={"images":output}
            elif n["class_type"] in ("UDTextOutput","UDTextDiagnosticOutput"):
                user=next((x["inputs"].get("user_prompt","") for x in g.values() if x["class_type"] in ("UDLocalGGUF","UDLocalLLMAdvanced")),"")
                outputs[nid]={"text":[json.dumps(mock_artifact_description(user) if "WORLDBOUND_ARTIFACT_DESCRIPTION" in user else mock_travel_report(user) if "WORLDBOUND_TRAVEL_REPORT" in user else mock_personal_story(user) if "WORLDBOUND_PERSONAL_STORY" in user else mock_chronicle_story(user) if "WORLDBOUND_CHRONICLE" in user else mock_catalog_description(user) if "WORLDBOUND_ASSET_DESCRIPTION" in user else mock_relationship_story(user) if "UNDERWORLD_RELATIONSHIP_STORY" in user or "WORLDBOUND_RELATIONSHIP_STORY" in user else mock_gear_description(user) if "UNDERWORLD_GEAR_DESCRIPTION" in user or "WORLDBOUND_GEAR_DESCRIPTION" in user else bio(seed,user))]}
                fault=os.getenv("UD_MOCK_LLM_FAULT","")
                signature=hashlib.sha256(user.encode()).hexdigest()
                if fault=="always" or fault=="once" and signature not in _llm_fault_seen:
                    if len(_llm_fault_seen)>=2048:_llm_fault_seen.clear()
                    _llm_fault_seen.add(signature);outputs[nid]["text"]=['{"description":"incomplete']
                if n["class_type"]=="UDTextDiagnosticOutput":outputs[nid]["metrics"]=[json.dumps({"backend":"mock","finish_reason":"length" if outputs[nid]["text"]==['{"description":"incomplete'] else "stop"})]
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
