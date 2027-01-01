"""Optional operation systems and identity/network states; no existing data rewrite."""
revision = '0015_engine1120'
down_revision = '0014_engine1110'
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    raise RuntimeError('Restore the pre-1.12.0 backup with the previous engine version')
