"""Optional debate and scholarly records; no existing state rewrites."""
revision = "0017_engine1140"
down_revision = "0016_engine1130"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.14.0 backup with the previous engine version")
