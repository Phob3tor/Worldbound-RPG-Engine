"""Optional expedition and discovery collections, no rewrite of existing data."""
revision = "0019_engine1160"
down_revision = "0018_engine1150"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.16.0 backup with the previous engine version")
