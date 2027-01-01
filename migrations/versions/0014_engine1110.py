"""Optional encounter rules and account-local scenario paths: existing JSON tables unchanged."""
revision = '0014_engine1110'
down_revision = '0013_engine1100'
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError('Restore the pre-1.11.0 backup with the previous engine version')
