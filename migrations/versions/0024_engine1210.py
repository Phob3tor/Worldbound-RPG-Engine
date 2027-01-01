"""Fluid Experience: additive indexes for ordered owner-specific collections."""
from alembic import op
revision = "0024_engine1210"
down_revision = "0023_engine1200"
branch_labels = None
depends_on = None

def upgrade():
    # Measured 10k-character/50k-item profile: existing owner indexes still
    # needed a temporary sort for the first page. These order-aware indexes
    # use the same filter prefix and stable ordering, avoiding the temp sort.
    op.execute("CREATE INDEX IF NOT EXISTS ix_char_owner_status_recent ON characters(owner,enemy,deleted,archived,created DESC,id ASC)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_entry_owner_kind_recent ON entries(owner,kind,created DESC,id ASC)")
    # No row, saved preference, picture, or gameplay state is rewritten.

def downgrade():
    raise RuntimeError("Restore the pre-1.21.0 backup with the previous engine version")
