"""Engine 1.2.0: optional modular systems persist in character/entry/battle JSON."""
revision="0005_engine120"
down_revision="0004_engine110"
branch_labels=None
depends_on=None
def upgrade():
    # Legacy character access is recognized by the absence of the version marker;
    # snapshots are frozen before the first subsequent mutation.
    pass
def downgrade():
    raise RuntimeError("Restore a pre-1.2 database backup to downgrade")
