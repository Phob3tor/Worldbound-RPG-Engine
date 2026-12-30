"""Optional affinity, art direction and generation settings in existing JSON columns."""
revision="0006_engine130"
down_revision="0005_engine120"
branch_labels=None
depends_on=None
def upgrade():
    pass
def downgrade():
    raise RuntimeError("Restore a pre-1.3 database backup to downgrade")
