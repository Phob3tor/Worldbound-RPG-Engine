"""Optional settlement, environmental conditions and building assets.

Persistent values use existing Entry/JSON records. No existing row is rewritten;
SQLite pre-upgrade backup remains mandatory.
"""
revision = "0010_engine170"
down_revision = "0009_engine160"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.7 backup with the previous engine version")
