"""Bind every existing account permanently to the original module."""
from alembic import op
from sqlalchemy import inspect, Column, String
revision="0003_modules"
down_revision="0002_game_modes"
branch_labels=None
depends_on=None

def upgrade():
    columns={c["name"] for c in inspect(op.get_bind()).get_columns("accounts")}
    if "module_id" not in columns:
        op.add_column("accounts",Column("module_id",String(80),nullable=False,server_default="underworld-dynasty"))
    if not any(i["name"]=="ix_accounts_module_id" for i in inspect(op.get_bind()).get_indexes("accounts")):
        op.create_index("ix_accounts_module_id","accounts",["module_id"])
    # All account-owned tables inherit the immutable module binding through owner.
    op.execute("""CREATE TRIGGER IF NOT EXISTS accounts_module_immutable
        BEFORE UPDATE OF module_id ON accounts
        WHEN OLD.module_id <> NEW.module_id
        BEGIN SELECT RAISE(ABORT,'Account module is immutable'); END""")

def downgrade():
    # Downgrading a DB with other worlds would expose those saves to the old engine.
    count=op.get_bind().exec_driver_sql("SELECT count(*) FROM accounts WHERE module_id <> 'underworld-dynasty'").scalar()
    if count:raise RuntimeError("Cannot downgrade database containing non-Underworld accounts")
    op.execute("DROP TRIGGER IF EXISTS accounts_module_immutable")
    op.drop_index("ix_accounts_module_id",table_name="accounts")
    op.drop_column("accounts","module_id")
