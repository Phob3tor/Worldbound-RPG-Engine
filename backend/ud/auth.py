import hashlib,secrets,time,re
from collections import defaultdict,deque
from fastapi import APIRouter,Depends,HTTPException,Request,Response
from pydantic import BaseModel,Field
from sqlalchemy import select,func,delete
from sqlalchemy.orm import Session as DB
from sqlalchemy.exc import IntegrityError
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from .db import Account,Login,get_db,now
from .config import flag
from .content import module_scope,read
from .module_registry import DEFAULT_MODULE,valid_module,public_module
from .progression import balances,starter_tokens,MODES,catalog
from typing import Literal
from .generation_settings import normalize_generation_settings, default_generation_settings
import os
router=APIRouter(prefix="/api/auth")
ph=PasswordHasher(time_cost=2,memory_cost=32768,parallelism=2)
COOKIE="ud_session"
attempts=defaultdict(deque)
def digest(t): return hashlib.sha256(t.encode()).hexdigest()
def account(req:Request,db:DB=Depends(get_db)):
    t=req.cookies.get(COOKIE)
    l=db.get(Login,digest(t)) if t else None
    if not l or l.expires<now(): raise HTTPException(401,"Sign in required")
    a=db.get(Account,l.owner)
    if a is None: raise HTTPException(401,"Sign in required")
    if req.method not in ("GET","HEAD","OPTIONS") and req.headers.get("x-ud-profile")!=a.id:
        raise HTTPException(403,"Profile changed; reload")
    if not valid_module(a.module_id) and req.url.path not in ("/api/auth/me","/api/auth/logout"):
        raise HTTPException(409,"Required module unavailable: "+a.module_id)
    return a
def public(a):
    with module_scope(a.module_id):
        # Even a missing module's owner can sign in, see the status, and sign out.
        settings=normalize_generation_settings(a.settings) if valid_module(a.module_id) else a.settings
        tokens=balances(a) if valid_module(a.module_id) else (a.recruit_tokens or {})
        return {"id":a.id,"username":a.username,"display":a.display,"settings":settings,"points":a.points,"training":a.training,"game_mode":a.game_mode or "sandbox","recruit_tokens":tokens,"module_id":a.module_id,"module":public_module(a.module_id)}
def issue(db,a,res):
    t=secrets.token_urlsafe(32);db.add(Login(token=digest(t),owner=a.id,expires=now()+30*86400));db.commit()
    res.set_cookie(COOKIE,t,httponly=True,samesite="strict",secure=flag("UD_SECURE_COOKIE"),max_age=30*86400)
    return public(a)
class Credentials(BaseModel):
    username:str=Field(min_length=3,max_length=64)
    password:str=Field(min_length=8,max_length=200)
    setup_key:str=""
class Registration(Credentials):
    game_mode:Literal["sandbox","progression","custom"]="sandbox" # legacy API clients retain their old mode
    custom_rules:dict|None=None
    module_id:str=Field(default=DEFAULT_MODULE,min_length=2,max_length=80)
    language:Literal["en","de","fr","es","it"]="en"
@router.get("/status")
def status(db:DB=Depends(get_db)):
    return {"first":db.scalar(select(func.count(Account.id)))==0,"registration":flag("UD_ALLOW_REGISTRATION",True),"setup_key":bool(os.getenv("UD_SETUP_KEY"))}
def rate(req):
    ip=req.client.host if req.client else "local"
    q=attempts[ip]; tm=time.monotonic()
    while q and tm-q[0]>60:q.popleft()
    if len(q)>=15:raise HTTPException(429,"Try again later")
    q.append(tm)
@router.post("/register")
def register(c:Registration,req:Request,res:Response,db:DB=Depends(get_db)):
    rate(req);first=db.scalar(select(func.count(Account.id)))==0
    if not first and not flag("UD_ALLOW_REGISTRATION",True):raise HTTPException(403,"Registration disabled")
    key=os.getenv("UD_SETUP_KEY","")
    if key and not secrets.compare_digest(key,c.setup_key):raise HTTPException(403,"Invalid setup key")
    name=c.username.strip().casefold()
    if not re.fullmatch(r"[\w.-]{3,64}",name):raise HTTPException(422,"Use letters, numbers, dot, dash or underscore")
    if not valid_module(c.module_id):raise HTTPException(422,"Module unavailable: "+c.module_id)
    if c.game_mode!="custom" and c.custom_rules is not None:raise HTTPException(422,"Custom Game rules require Custom Game mode")
    with module_scope(c.module_id):
        settings={**default_generation_settings(),"language":c.language}
        points=read("progression")["starter_points"];training=read("progression")["starter_training"]
        wallet=starter_tokens() if c.game_mode=="progression" else {}
        if c.game_mode=="custom":
            from .custom_game import make_record
            try:record=make_record(c.custom_rules)
            except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc)[:800])
            settings["custom_game"]=record;starter=record["initial_grant"]
            points=starter["points"];training=starter["training"];wallet=starter["tokens"]
        a=Account(username=name,password=ph.hash(c.password),display=c.username.strip(),settings=settings,module_id=c.module_id,game_mode=c.game_mode,points=points,training=training,recruit_tokens=wallet)
    db.add(a)
    try:db.flush()
    except IntegrityError:raise HTTPException(409,"Username already exists")
    return issue(db,a,res)
@router.post("/login")
def login(c:Credentials,req:Request,res:Response,db:DB=Depends(get_db)):
    rate(req);a=db.scalar(select(Account).where(Account.username==c.username.strip().casefold()))
    try:
        if not a or not ph.verify(a.password,c.password):raise ValueError()
    except (ValueError,VerificationError):raise HTTPException(401,"Invalid username or password")
    return issue(db,a,res)
@router.post("/logout")
def logout(req:Request,res:Response,db:DB=Depends(get_db),a:Account=Depends(account)):
    t=req.cookies.get(COOKIE)
    if t:db.execute(delete(Login).where(Login.token==digest(t)));db.commit()
    res.delete_cookie(COOKIE);return {"ok":True}
@router.get("/me")
def me(a:Account=Depends(account)):return public(a)

@router.get("/token-odds")
def token_odds(a:Account=Depends(account)):
    return catalog(a)
