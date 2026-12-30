from alembic import context
from sqlalchemy import engine_from_config,pool
from ud.db import Base
def online():
    e=engine_from_config(context.config.get_section(context.config.config_ini_section),prefix="sqlalchemy.",poolclass=pool.NullPool)
    with e.connect() as c:
        context.configure(connection=c,target_metadata=Base.metadata)
        with context.begin_transaction(): context.run_migrations()
if context.is_offline_mode():
    context.configure(url=context.config.get_main_option("sqlalchemy.url"),target_metadata=Base.metadata,literal_binds=True)
    with context.begin_transaction(): context.run_migrations()
else: online()
