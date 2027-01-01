from sqlalchemy import create_engine, event, String, Integer, Text, ForeignKey, JSON, Float, Boolean, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from .config import DATA, ROOT
import time, uuid
def uid(): return uuid.uuid4().hex
def now(): return time.time()
engine=create_engine(f"sqlite:///{DATA/'underworld.sqlite3'}",connect_args={"check_same_thread":False,"timeout":30})
@event.listens_for(engine,"connect")
def pragmas(conn, _):
    c=conn.cursor()
    for stmt in ("PRAGMA journal_mode=WAL","PRAGMA foreign_keys=ON","PRAGMA busy_timeout=30000"): c.execute(stmt)
    c.close()
Session=sessionmaker(engine,expire_on_commit=False)
class Base(DeclarativeBase): pass
class Account(Base):
    __tablename__="accounts"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    module_id:Mapped[str]=mapped_column(String(80),nullable=False,index=True,default="underworld-dynasty",server_default="underworld-dynasty")
    username:Mapped[str]=mapped_column(String(80),unique=True,index=True)
    password:Mapped[str]=mapped_column(Text)
    display:Mapped[str]=mapped_column(String(100))
    settings:Mapped[dict]=mapped_column(JSON,default=dict)
    game_mode:Mapped[str]=mapped_column(String(20),default="sandbox",server_default="sandbox")
    recruit_tokens:Mapped[dict]=mapped_column(JSON,default=dict,server_default="{}")
    points:Mapped[int]=mapped_column(Integer,default=0)
    training:Mapped[int]=mapped_column(Integer,default=0)
    created:Mapped[float]=mapped_column(Float,default=now)
class Login(Base):
    __tablename__="logins"
    token:Mapped[str]=mapped_column(String(64),primary_key=True)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    expires:Mapped[float]=mapped_column(Float)
class Character(Base):
    __tablename__="characters"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    name:Mapped[str]=mapped_column(String(200),index=True)
    rank:Mapped[int]=mapped_column(Integer,index=True)
    level:Mapped[int]=mapped_column(Integer,index=True,default=1)
    archetype:Mapped[str]=mapped_column(String(80),index=True)
    state:Mapped[dict]=mapped_column(JSON)
    portrait:Mapped[str|None]=mapped_column(String(64),nullable=True)
    favorite:Mapped[bool]=mapped_column(Boolean,default=False)
    archived:Mapped[bool]=mapped_column(Boolean,default=False)
    deleted:Mapped[bool]=mapped_column(Boolean,default=False)
    enemy:Mapped[bool]=mapped_column(Boolean,default=False)
    created:Mapped[float]=mapped_column(Float,default=now)
    __table_args__=(Index("ix_char_owner_status","owner","enemy","deleted","archived"),)
class Job(Base):
    __tablename__="jobs"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    status:Mapped[str]=mapped_column(String(30),default="queued",index=True)
    step:Mapped[str]=mapped_column(String(100),default="waiting")
    payload:Mapped[dict]=mapped_column(JSON)
    result:Mapped[dict]=mapped_column(JSON,default=dict)
    error:Mapped[str|None]=mapped_column(Text,nullable=True)
    created:Mapped[float]=mapped_column(Float,default=now)
    updated:Mapped[float]=mapped_column(Float,default=now)
class GenerationTiming(Base):
    """Server-only generation telemetry; never stores prompts or service credentials."""
    __tablename__="generation_timing"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    resource:Mapped[str]=mapped_column(String(32),index=True)
    namespace:Mapped[str]=mapped_column(String(30))
    batch:Mapped[str]=mapped_column(String(32))
    status:Mapped[str]=mapped_column(String(20),default="running")
    created:Mapped[float]=mapped_column(Float,default=now)
    updated:Mapped[float]=mapped_column(Float,default=now)
    finished:Mapped[float|None]=mapped_column(Float,nullable=True)
    data:Mapped[dict]=mapped_column(JSON,default=dict)
    __table_args__=(Index("ix_generation_timing_owner_updated","owner","updated"),)
class Entry(Base):
    __tablename__="entries"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    kind:Mapped[str]=mapped_column(String(30),index=True)
    name:Mapped[str]=mapped_column(String(200))
    data:Mapped[dict]=mapped_column(JSON)
    created:Mapped[float]=mapped_column(Float,default=now)
    __table_args__=(Index("ix_entry_owner_kind","owner","kind"),)
class Media(Base):
    __tablename__="media"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    filename:Mapped[str]=mapped_column(String(160))
    width:Mapped[int]=mapped_column(Integer)
    height:Mapped[int]=mapped_column(Integer)
    created:Mapped[float]=mapped_column(Float,default=now)
class Battle(Base):
    __tablename__="battles"
    id:Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    owner:Mapped[str]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    state:Mapped[dict]=mapped_column(JSON)
    mode:Mapped[str]=mapped_column(String(30),index=True)
    status:Mapped[str]=mapped_column(String(20),default="active",index=True)
    created:Mapped[float]=mapped_column(Float,default=now)
    updated:Mapped[float]=mapped_column(Float,default=now)
@event.listens_for(Job.payload,"set",retval=True)
@event.listens_for(Entry.data,"set",retval=True)
def _exclude_private_journal_from_generation_snapshot(target,value,old,initiator):
    """Keep private journal and encounter configs solely in the owning Account.

    Generation jobs and batch plans historically store a copy of account
    settings. Strip the new optional feature state at this persistence
    boundary, so deleting a note cannot leave copies in generated job payloads.
    Old worlds and all actual generation options remain untouched.
    """
    if not isinstance(value,dict):return value
    settings=value.get("settings")
    private_fields={"scenario_paths_state","operation_paths_state","agent_network_state","department_bureau_state","scholarly_academy_state","regional_campaign_state","fluid_interface"}
    if isinstance(settings,dict) and private_fields.intersection(settings):
        return {**value,"settings":{k:v for k,v in settings.items() if k not in private_fields}}
    return value

def migrate():
    from alembic import command
    from alembic.config import Config
    cfg=Config(str(ROOT/"alembic.ini")); cfg.set_main_option("script_location",str(ROOT/"migrations")); cfg.set_main_option("sqlalchemy.url",str(engine.url))
    # SQLite's online backup API also captures committed WAL frames. Create the
    # exact pre-upgrade DB before Alembic touches the existing installation.
    path=DATA/"underworld.sqlite3"
    if path.exists() and path.stat().st_size:
        import sqlite3,os
        from contextlib import closing
        with closing(sqlite3.connect(path)) as src:
            tables={r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            revision=src.execute("SELECT version_num FROM alembic_version").fetchone() if "alembic_version" in tables else None
            if "accounts" in tables and (not revision or revision[0]!="0024_engine1210"):
                folder=DATA/"backups";folder.mkdir(exist_ok=True)
                dest=folder/("before-worldbound-"+time.strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:8]+".sqlite3")
                temporary=dest.with_suffix(".tmp")
                try:
                    with closing(sqlite3.connect(temporary)) as target:
                        src.backup(target)
                        target.commit()
                        # Make the backup a self-contained database before renaming.
                        if target.execute("PRAGMA journal_mode=DELETE").fetchone()[0].lower()!="delete":raise RuntimeError("Pre-migration backup must not depend on WAL sidecars")
                        if target.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise RuntimeError("Pre-migration backup failed integrity check")
                    os.chmod(temporary,0o600);os.replace(temporary,dest)
                finally:
                    temporary.unlink(missing_ok=True)
                    for suffix in ("-wal","-shm","-journal"):temporary.with_name(temporary.name+suffix).unlink(missing_ok=True)
    command.upgrade(cfg,"head")
def get_db():
    with Session() as db:
        try: yield db
        except BaseException: db.rollback(); raise
