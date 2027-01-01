"""Introduce optional individualization, vehicles and asset previews.

All new persistent state is stored as optional JSON in existing tables.
No old Character, Entry, Media, Account or Battle row is rewritten.
This explicit revision ensures a pre-upgrade SQLite backup is made.
"""
revision = "0008_engine150"
down_revision = "0007_engine140"
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    raise RuntimeError("Restore the pre-1.5 backup with the previous engine version")
