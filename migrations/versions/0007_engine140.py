"""Persist server-side cumulative generation timing, without modifying saved content."""
from alembic import op
import sqlalchemy as sa

revision="0007_engine140"
down_revision="0006_engine130"
branch_labels=None
depends_on=None

def upgrade():
    # The first revision creates current metadata on a fresh instance.
    if sa.inspect(op.get_bind()).has_table("generation_timing"):return
    op.create_table("generation_timing",
        sa.Column("id",sa.String(32),primary_key=True),
        sa.Column("owner",sa.String(32),sa.ForeignKey("accounts.id",ondelete="CASCADE"),nullable=False),
        sa.Column("resource",sa.String(32),nullable=False),
        sa.Column("namespace",sa.String(30),nullable=False),
        sa.Column("batch",sa.String(32),nullable=False),
        sa.Column("status",sa.String(20),nullable=False),
        sa.Column("created",sa.Float(),nullable=False),
        sa.Column("updated",sa.Float(),nullable=False),
        sa.Column("finished",sa.Float(),nullable=True),
        sa.Column("data",sa.JSON(),nullable=False))
    op.create_index("ix_generation_timing_owner","generation_timing",["owner"])
    op.create_index("ix_generation_timing_resource","generation_timing",["resource"])
    op.create_index("ix_generation_timing_owner_updated","generation_timing",["owner","updated"])

def downgrade():
    raise RuntimeError("Restore a pre-1.4 database backup to downgrade")
