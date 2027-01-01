"""Optional anatomy, taxonomy and compendium (existing JSON records).

No data-destructive migration is necessary; pre-upgrade backup remains mandatory.
"""
revision = "0011_engine180"
down_revision = "0010_engine170"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.8 backup with the previous engine version")
