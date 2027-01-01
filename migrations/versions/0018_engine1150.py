"""Optional resistance systems; preserve every existing record."""
revision = "0018_engine1150"
down_revision = "0017_engine1140"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.15.0 backup with the previous engine version")
