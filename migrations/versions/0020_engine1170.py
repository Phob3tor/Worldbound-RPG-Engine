"""Optional broadcast systems use existing collections; preserve all game records."""
revision = "0020_engine1170"
down_revision = "0019_engine1160"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.17.0 backup with the previous engine version")
