"""Optional RPG development in existing JSON records; no destructive migration."""
revision = "0012_engine190"
down_revision = "0011_engine180"
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.9 backup with the previous engine version")
