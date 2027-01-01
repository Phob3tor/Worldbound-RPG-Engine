"""Optional application processes and career data; existing JSON state unchanged."""
revision = '0016_engine1130'
down_revision = '0015_engine1120'
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError('Restore the pre-1.13.0 backup with the previous engine version')
