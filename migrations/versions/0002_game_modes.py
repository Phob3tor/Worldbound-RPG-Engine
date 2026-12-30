"""Preserve existing profiles as Sandbox; add persistent token wallets."""
from alembic import op
from sqlalchemy import inspect, Column, String, JSON
revision="0002_game_modes"
down_revision="0001"
branch_labels=None
depends_on=None

def upgrade():
    # 0001 uses current metadata, so a new database may already have the columns.
    columns={c["name"] for c in inspect(op.get_bind()).get_columns("accounts")}
    if "game_mode" not in columns:
        op.add_column("accounts",Column("game_mode",String(20),nullable=False,server_default="sandbox"))
    if "recruit_tokens" not in columns:
        op.add_column("accounts",Column("recruit_tokens",JSON,nullable=False,server_default="{}"))

def downgrade():
    op.drop_column("accounts","recruit_tokens")
    op.drop_column("accounts","game_mode")
