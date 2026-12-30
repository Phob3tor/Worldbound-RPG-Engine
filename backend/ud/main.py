from contextlib import asynccontextmanager
import asyncio
from threading import Event
from . import __version__
from .jobs import router as jobs,worker
from .profile_avatar import router as profile_avatar
from .media import router as media,convert_legacy_media
from .roster import router as roster
from .inventory import router as inventory
from .arena import router as arena
from .entries import router as entries
from .packs import router as packs,request_scope
from .portable import router as portable
from .analytics import router as analytics
from .gear import router as gear
from .crafting import router as crafting
from .augmentation import router as augmentation
from .gear_generation import router as gear_generation
from .enemy_portraits import router as enemy_portraits
from .mission_backgrounds import router as mission_backgrounds
from .synergies import router as synergies
from .content import module_scope
from .module_registry import discover,public_module,valid_module,DEFAULT_MODULE,safe_path,get_module
from .expeditions import router as expeditions
from .quests import router as quests
from .relationships import router as relationships
from .farming import router as farming, worker as farming_worker
from .mastery import router as mastery
from .pity import router as pity
from .market import router as market
from .bounties import router as bounties
from .equipment_presets import router as equipment_presets
from .factions import router as factions
from .qol import router as qol
from .challenges import router as challenges
from . import collection_gallery, notifications, art_direction, flux, llm_management
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import JSONResponse,FileResponse
from fastapi.staticfiles import StaticFiles
from urllib.parse import urlsplit
from .auth import router as auth
from .config import STATIC
from .db import migrate
@asynccontextmanager
async def lifespan(app):
    migrate()
    discover(force=True)
    task=asyncio.create_task(worker())
    migration_stop=Event()
    migration=asyncio.create_task(asyncio.to_thread(convert_legacy_media,migration_stop))
    farm_task=asyncio.create_task(farming_worker())
    try:yield
    finally:
        migration_stop.set();task.cancel();farm_task.cancel();await asyncio.gather(task,farm_task,migration,return_exceptions=True)
app=FastAPI(title="Worldbound RPG Engine",version=__version__,lifespan=lifespan)
@app.middleware("http")
async def origin(req:Request,call):
    if req.method not in ("GET","HEAD","OPTIONS"):
        source=req.headers.get("origin")
        if source and urlsplit(source).netloc!=req.headers.get("host"):
            return JSONResponse({"detail":"Cross-origin mutation blocked"},403)
    module,pack=request_scope(req) if req.url.path.startswith("/api/") else (DEFAULT_MODULE,{})
    with module_scope(module,pack):
        res=await call(req)
    res.headers["X-Content-Type-Options"]="nosniff"
    res.headers["Referrer-Policy"]="same-origin"
    return res
app.include_router(auth)
app.include_router(jobs)
app.include_router(profile_avatar)
app.include_router(media)
app.include_router(roster)
app.include_router(inventory)
app.include_router(arena)
app.include_router(entries)
app.include_router(packs)
app.include_router(portable)
app.include_router(analytics)
app.include_router(gear)
app.include_router(crafting)
app.include_router(augmentation)
app.include_router(gear_generation)
app.include_router(enemy_portraits)
app.include_router(mission_backgrounds)
app.include_router(synergies)
app.include_router(expeditions)
app.include_router(quests)
app.include_router(relationships)
app.include_router(farming)
app.include_router(mastery)
app.include_router(pity)
app.include_router(market)
app.include_router(bounties)
app.include_router(equipment_presets)
app.include_router(factions)
app.include_router(qol)
app.include_router(challenges)
app.include_router(collection_gallery.router)
app.include_router(notifications.router)
app.include_router(art_direction.router)
from .private_art import router as private_art
app.include_router(private_art)
app.include_router(flux.router)
app.include_router(llm_management.router)
@app.get("/api/modules")
def modules():return {"engine_version":__version__,"default_module":DEFAULT_MODULE,"modules":[public_module(id) for id in discover()]}
@app.get("/api/modules/{module_id}/assets/{path:path}")
def module_asset(module_id:str,path:str):
    rec=get_module(module_id)
    if not rec or not rec.get("valid"):raise HTTPException(404,"Module unavailable")
    try:
        if path.split("/")[0]=="generated":raise ValueError("Use authenticated media API")
        f=safe_path(rec["root"]/"assets",path,{".svg",".png",".jpg",".jpeg",".webp",".woff",".woff2"})
        if f.is_relative_to((rec["root"]/"assets"/"generated").resolve()):raise ValueError("Use authenticated media API")
        # SVGs are only displayed as images; never grant script privileges to module assets.
        headers={"X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; sandbox"}
        return FileResponse(f,headers=headers)
    except ValueError:raise HTTPException(404,"Asset not found")
@app.get("/api/health")
def health():return {"ok":True,"version":__version__}
if (STATIC/"scenes").is_dir():app.mount("/scenes",StaticFiles(directory=STATIC/"scenes"),name="scenes")
if (STATIC/"assets").is_dir():app.mount("/assets",StaticFiles(directory=STATIC/"assets"),name="assets")
@app.get("/{path:path}")
def spa(path:str):
    if path.startswith("api/"):raise HTTPException(404,"Unknown API")
    if (STATIC/"index.html").exists():return FileResponse(STATIC/"index.html")
    return JSONResponse({"detail":"Frontend not built"},404)
