"""Optional bindings, standing, duels and installation art; no table mutation."""
revision = '0013_engine1100'
down_revision = '0012_engine190'
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError('Restore the pre-1.10.0 backup with the previous engine version')
