"""Optional superhero identity, costumes, power paths and dynamic encounters.

New persistence uses optional JSON fields/entries; existing rows are untouched.
The revision triggers the same consistent pre-upgrade SQLite backup.
"""
revision = "0009_engine160"
down_revision = "0008_engine150"
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    raise RuntimeError("Restore the pre-1.6 backup with the previous engine version")
