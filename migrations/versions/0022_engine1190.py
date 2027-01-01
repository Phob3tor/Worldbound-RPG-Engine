"""Opt-in Neon body modification and future recruitment configuration."""
revision = "0022_engine1190"
down_revision = "0021_engine1180"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.19.0 backup with the previous engine version")
