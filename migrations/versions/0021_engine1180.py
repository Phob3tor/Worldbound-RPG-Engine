"""Optional Carnival and style preferences retain existing account data."""
revision = "0021_engine1180"
down_revision = "0020_engine1170"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.18.0 backup with the previous engine version")
