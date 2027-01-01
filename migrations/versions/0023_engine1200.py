"""Profile-local Custom Game configuration and optional composition metadata."""
revision = "0023_engine1200"
down_revision = "0022_engine1190"
branch_labels = None
depends_on = None

def upgrade():
    # Versioned JSON defaults exist only on newly registered Custom profiles.
    pass

def downgrade():
    raise RuntimeError("Restore the pre-1.20.0 backup with the previous engine version")
