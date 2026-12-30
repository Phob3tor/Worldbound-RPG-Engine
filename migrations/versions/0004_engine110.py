"""Engine 1.1.0: mark compatibility with variable content and talent graphs.

Legacy save JSON requires no rewriting. Existing character fields and account
module bindings remain immutable; new optional fields default on read.
"""
revision="0004_engine110"
down_revision="0003_modules"
branch_labels=None
depends_on=None

def upgrade():
    pass

def downgrade():
    from alembic import op
    n=op.get_bind().exec_driver_sql("SELECT count(*) FROM accounts WHERE module_id NOT IN ('underworld-dynasty','modern-horror')").scalar()
    if n:raise RuntimeError("Cannot downgrade database containing new module accounts")
